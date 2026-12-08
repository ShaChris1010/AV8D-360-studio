"""Cut a fixed-camera clip into 4-6.5 s segments for AI camera-angle regeneration (Seedance etc.).

  suggest <src> [--min 4 --max 6.5]
      Pick cut points inside silences (end of a sentence) within a 4-6.5 s window, so that each
      upload (segment + 0.5 s tail) stays under 7 s. Prints the plan; the last line is the cut list.
  cut <src> <outdir> <cut1,cut2,...>
      Writes seg01.mp4 ... and segments.json. A last segment shorter than 4 s is extended backwards
      (overlapping the previous one); use_from records where to start using it when merging.
      Every segment gets 0.5 s of tail when the source allows.

Segments are re-encoded (all-intra friendly, exact cuts) and keep the original audio for checking;
the audio is not used by the generator. Feed segments.json to angle_merge.py after filling in the
"generated" field of each segment.
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _av8d_common as C

MIN_SEG = 4.0


def dur(ffprobe, p):
    code, out, err = C.run([ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], timeout=60)
    try:
        return float(out.strip())
    except ValueError:
        raise C.Av8dError("cannot read duration of %s: %s" % (p, err.strip()))


def silences(ffmpeg, p, noise="-32dB", d=0.25):
    _, _, err = C.run([ffmpeg, "-hide_banner", "-i", p, "-af", "silencedetect=n=%s:d=%s" % (noise, d), "-f", "null", "-"], timeout=600)
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    return list(zip(st, en))


def suggest(total, mids, lo, hi):
    cuts, pos = [], 0.0
    while total - pos > hi:
        cand = []
        for a, b in mids:
            lo_w, hi_w = max(a, pos + lo), min(b - 0.2, pos + hi)
            if lo_w <= hi_w:
                cand.append((hi_w, b - a))
        c = max(cand, key=lambda x: (round(x[1], 1), x[0]))[0] if cand else pos + hi
        cuts.append(round(c, 2))
        pos = c
    return cuts


def main():
    ap = argparse.ArgumentParser(description="Cut a fixed-camera clip into 4-6.5 s segments (suggest / cut).")
    ap.add_argument("mode", choices=["suggest", "cut"])
    ap.add_argument("src")
    ap.add_argument("outdir", nargs="?")
    ap.add_argument("cuts", nargs="?")
    ap.add_argument("--min", type=float, default=4.0)
    ap.add_argument("--max", type=float, default=6.5)
    ap.add_argument("--tail", type=float, default=0.5)
    C.add_tool_args(ap)
    a = ap.parse_args()
    if not Path(a.src).is_file():
        raise C.Av8dError("input not found: %s" % a.src)
    ffmpeg = C.find_ffmpeg(a.ffmpeg)
    ffprobe = C.find_ffprobe(a.ffprobe, ffmpeg)
    total = dur(ffprobe, a.src)
    if a.mode == "suggest":
        mids = silences(ffmpeg, a.src)
        cuts = suggest(total, mids, a.min, a.max)
        bounds = [0.0] + cuts + [total]
        if a.json:
            C.emit_json({"ok": True, "duration": total, "silences": len(mids), "cuts": cuts,
                         "segments": [{"start": s, "end": e} for s, e in zip(bounds, bounds[1:])]})
            return
        print("source %.2fs, %d silences" % (total, len(mids)))
        for i, (s, e) in enumerate(zip(bounds, bounds[1:]), 1):
            flag = " (under 4 s; cut will overlap the previous segment)" if e - s < MIN_SEG else ""
            print("  seg %d  %.2f-%.2f (%.2fs)%s" % (i, s, e, e - s, flag))
        print("cuts:", ",".join("%s" % c for c in cuts))
        return
    if not a.outdir:
        raise C.Av8dError("cut needs <outdir> and <cuts>")
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    cuts = [float(x) for x in a.cuts.split(",") if x.strip()] if a.cuts else []
    bounds = [0.0] + sorted(cuts) + [total]
    segs = []
    for i, (s, e) in enumerate(zip(bounds, bounds[1:]), 1):
        cs, use_from = s, 0.0
        if e - s < MIN_SEG:
            cs = max(0.0, e - MIN_SEG)
            use_from = round(s - cs, 3)
        ce = min(total, e + a.tail)
        f = out / ("seg%02d.mp4" % i)
        code, _, err = C.run([ffmpeg, "-v", "error", "-y", "-ss", "%.3f" % cs, "-t", "%.3f" % (ce - cs), "-i", a.src,
                              "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p",
                              "-c:a", "aac", "-b:a", "192k", f], timeout=600)
        if code != 0:
            raise C.Av8dError("ffmpeg failed on segment %d: %s" % (i, err.strip()[-300:]))
        segs.append({"seg": i, "file": str(f), "start": round(s, 3), "end": round(e, 3), "clip_start": round(cs, 3),
                     "clip_end": round(ce, 3), "use_from": use_from, "generated": ""})
        if not a.json:
            print("seg%02d: source %.2f-%.2f, upload file %.2f-%.2f (%.2fs)" % (i, s, e, cs, ce, ce - cs)
                  + (", use from %.2fs when merging" % use_from if use_from else ""))
    table = out / "segments.json"
    table.write_text(json.dumps({"source": str(Path(a.src).resolve()), "duration": total, "segments": segs},
                                ensure_ascii=False, indent=2), encoding="utf-8")
    if a.json:
        C.emit_json({"ok": True, "segments_json": str(table), "segments": segs})
    else:
        print("segment table %s; fill each segment's generated path, then run angle_merge.py" % table)


if __name__ == "__main__":
    C.main_guard(main)
