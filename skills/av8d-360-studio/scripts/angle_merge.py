"""Merge AI-regenerated segments back into one clip and lay the full original audio over it.

  angle_merge.py <segments.json> <out.mp4> [--keep-original 2,5] [--size 1920x1080]

- segments.json comes from angle_cut.py; fill each segment's "generated" path (empty = keep the original picture).
- Each segment takes the generated clip's [use_from, use_from + (end - start)]; a clip that is too short
  has its last frame frozen to make up the difference.
- Video is scaled/cropped to the source resolution (or --size). Audio is always the whole original track,
  so lips and actions stay in sync.
- Also writes <out>_check.jpg: one middle frame per segment, original on top, result below.
"""
import argparse
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _av8d_common as C


def info(ffprobe, p):
    code, out, err = C.run([ffprobe, "-v", "error", "-select_streams", "v:0", "-show_entries",
                            "stream=width,height,r_frame_rate:format=duration", "-of", "json", str(p)], timeout=60)
    try:
        d = json.loads(out)
        s = d["streams"][0]
        n, m = s["r_frame_rate"].split("/")
        return s["width"], s["height"], float(n) / float(m), float(d["format"]["duration"])
    except (ValueError, KeyError, IndexError, ZeroDivisionError):
        raise C.Av8dError("cannot probe %s: %s" % (p, err.strip()))


def ff(ffmpeg, *args, cwd=None):
    import subprocess
    proc = subprocess.run([str(ffmpeg), "-v", "error", "-y"] + [str(x) for x in args], cwd=cwd,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=1800)
    if proc.returncode != 0:
        raise C.Av8dError("ffmpeg failed: %s" % proc.stderr.decode("utf-8", "replace").strip()[-400:])


def main():
    ap = argparse.ArgumentParser(description="Merge regenerated segments and lay the original audio back.")
    ap.add_argument("segjson")
    ap.add_argument("out")
    ap.add_argument("--keep-original", default="", help="comma-separated segment numbers that keep the original picture")
    ap.add_argument("--size", help="WxH, default = source resolution")
    C.add_tool_args(ap)
    a = ap.parse_args()
    if not Path(a.segjson).is_file():
        raise C.Av8dError("segments.json not found: %s" % a.segjson)
    ffmpeg = C.find_ffmpeg(a.ffmpeg)
    ffprobe = C.find_ffprobe(a.ffprobe, ffmpeg)
    sj = json.loads(Path(a.segjson).read_text(encoding="utf-8"))
    src = sj["source"]
    C.ensure_distinct(src, a.out)
    W, H, fps, total = info(ffprobe, src)
    if a.size:
        W, H = map(int, a.size.split("x"))
    fps = round(fps, 3)
    keep = {int(x) for x in a.keep_original.split(",") if x.strip()}
    tmp = Path(tempfile.mkdtemp(prefix="angle_merge_"))
    parts, notes = [], []
    for s in sj["segments"]:
        need = s["end"] - s["start"]
        f = tmp / ("p%02d.mp4" % s["seg"])
        gen = s.get("generated")
        fill = "scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,setsar=1,fps=%s,format=yuv420p" % (W, H, W, H, fps)
        if gen and s["seg"] not in keep:
            if not Path(gen).is_file():
                raise C.Av8dError("generated file not found for segment %d: %s" % (s["seg"], gen))
            gw, gh, gf, gd = info(ffprobe, gen)
            off = s.get("use_from", 0.0)
            pad = max(0.0, need - (gd - off))
            vf = "%s,tpad=stop_mode=clone:stop_duration=%.3f" % (fill, pad + 0.1) if pad > 0 else fill
            ff(ffmpeg, "-ss", "%.3f" % off, "-i", gen, "-vf", vf, "-t", "%.3f" % need,
               "-an", "-c:v", "libx264", "-crf", "17", "-preset", "medium", f)
            tag = "generated" + (" (%.2fs short, last frame frozen)" % pad if pad > 0 else "")
        else:
            ff(ffmpeg, "-ss", "%.3f" % s["start"], "-t", "%.3f" % need, "-i", src,
               "-vf", fill, "-an", "-c:v", "libx264", "-crf", "17", "-preset", "medium", f)
            tag = "original"
        parts.append(f)
        notes.append({"seg": s["seg"], "source": tag})
        if not a.json:
            print("seg %s %.2f-%.2f uses %s" % (s["seg"], s["start"], s["end"], tag))
    (tmp / "list.txt").write_text("".join("file '%s'\n" % p.name for p in parts), encoding="utf-8")
    ff(ffmpeg, "-f", "concat", "-safe", "0", "-i", "list.txt", "-c", "copy", "v.mp4", cwd=tmp)
    out = Path(a.out).resolve()
    ff(ffmpeg, "-i", tmp / "v.mp4", "-i", src, "-map", "0:v", "-map", "1:a?",
       "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-t", "%.3f" % total, "-movflags", "+faststart", out)
    mids = [(s["start"] + s["end"]) / 2 for s in sj["segments"]]
    sel = "+".join("between(t\\,%.2f\\,%.2f)" % (m - 0.02, m + 0.02) for m in mids)
    n = len(mids)
    for name, p in (("a", src), ("b", str(out))):
        ff(ffmpeg, "-i", p, "-vf", "select='%s',scale=320:-2,tile=%dx1" % (sel, n), "-frames:v", "1", "-fps_mode", "vfr",
           tmp / (name + ".jpg"))
    check = out.with_name(out.stem + "_check.jpg")
    ff(ffmpeg, "-i", tmp / "a.jpg", "-i", tmp / "b.jpg", "-filter_complex", "vstack", check)
    if a.json:
        C.emit_json({"ok": True, "out": str(out), "duration": total, "check": str(check), "segments": notes})
    else:
        print("done %s (%.2fs, audio = original), check sheet %s" % (out, total, check))


if __name__ == "__main__":
    C.main_guard(main)
