import argparse
import json
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _av8d_common as C
import probe_media
import spatial_meta


def load_cues(path, duration):
    try:
        raw = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        raise C.Av8dError("cannot read cues: %s" % exc)
    if not isinstance(raw, list):
        raise C.Av8dError("cues.json must be a list")
    cues = []
    for i, item in enumerate(raw):
        try:
            t = float(item["t"])
            file = Path(item["file"])
        except (KeyError, TypeError, ValueError):
            raise C.Av8dError("cue %d needs numeric 't' and 'file'" % i)
        if not file.is_absolute():
            file = Path(path).resolve().parent / file
        if not file.is_file():
            raise C.Av8dError("cue %d file not found: %s" % (i, file))
        if t < 0 or t >= duration:
            raise C.Av8dError("cue %d: t=%.3f is outside the video (0..%.3f)" % (i, t, duration))
        cues.append({"t": t, "file": file, "gain_db": float(item.get("gain_db", 0)), "fade_out": float(item.get("fade_out", 0))})
    return cues


def media_duration(ffprobe, path):
    data, err = probe_media.ffprobe_json(ffprobe, path)
    if data is None:
        raise C.Av8dError("cannot probe %s: %s" % (path, err))
    value = probe_media._float(data.get("format", {}).get("duration"))
    if not value:
        raise C.Av8dError("cannot determine duration of %s" % path)
    return value, data


def layout_for(channels):
    return "mono" if channels == 1 else "stereo"


def build_mix(cues, cue_durations, has_audio, sr, layout, duck_db):
    fmt = "aformat=sample_rates=%d:channel_layouts=%s" % (sr, layout)
    parts = []
    base_in = "0:a:0" if has_audio else "1:a:0"
    base = "[%s]%s" % (base_in, fmt)
    if cues and duck_db:
        windows = "+".join("between(t,%.3f,%.3f)" % (c["t"], c["t"] + d) for c, d in zip(cues, cue_durations))
        base += ",volume=%gdB:enable='%s'" % (duck_db, windows)
    parts.append(base + "[base]")
    first = 1 if has_audio else 2
    labels = ["[base]"]
    for i, (cue, dur) in enumerate(zip(cues, cue_durations)):
        chain = "[%d:a:0]%s,volume=%gdB" % (first + i, fmt, cue["gain_db"])
        fade = min(cue["fade_out"], dur)
        if fade > 0:
            chain += ",afade=t=out:st=%.3f:d=%.3f" % (dur - fade, fade)
        chain += ",adelay=delays=%d:all=1[c%d]" % (round(cue["t"] * 1000), i)
        parts.append(chain)
        labels.append("[c%d]" % i)
    parts.append("%samix=inputs=%d:normalize=0:duration=first:dropout_transition=0[mix]" % ("".join(labels), len(labels)))
    return ";".join(parts)


def extract_json(text):
    start, end = text.rfind("{"), text.rfind("}")
    if start < 0 or end < start:
        raise C.Av8dError("could not read loudnorm measurement")
    return json.loads(text[start:end + 1])


def render_wav(ffmpeg, args, dst):
    code, _, err = C.run([ffmpeg, "-hide_banner", "-nostats", "-v", "error", "-y", *args, "-map", "[o]",
                          "-c:a", "pcm_f32le", dst], timeout=1800)
    if code != 0 or not Path(dst).is_file():
        raise C.Av8dError("audio render failed: %s" % (err.strip().splitlines() or [""])[-1])


def measure_loudness(ffmpeg, path):
    code, _, err = C.run([ffmpeg, "-nostats", "-i", path, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"], timeout=600)
    summary = err[err.rfind("Summary:"):] if "Summary:" in err else ""
    integrated = re.search(r"I:\s+(-?[\d.]+)\s+LUFS", summary)
    peak = re.search(r"Peak:\s+(-?[\d.]+|-inf)\s+dBFS", summary)
    lra = re.search(r"LRA:\s+(-?[\d.]+)\s+LU", summary)
    if code != 0 or not integrated or not peak:
        raise C.Av8dError("loudness measurement failed")
    return {"integrated": float(integrated.group(1)), "true_peak": float(peak.group(1)),
            "lra": float(lra.group(1)) if lra else None}


QUIET_CUE_PEAK_DB = -20.0


def volume_stats(ffmpeg, path, start=None, length=None):
    cmd = [ffmpeg, "-hide_banner", "-nostats"]
    if start is not None:
        cmd += ["-ss", "%.3f" % start, "-t", "%.3f" % length]
    cmd += ["-i", path, "-vn", "-map", "0:a:0", "-af", "volumedetect", "-f", "null", "-"]
    code, _, err = C.run(cmd, timeout=600)
    mean = re.search(r"mean_volume:\s+(-?[\d.]+|-inf)\s+dB", err)
    peak = re.search(r"max_volume:\s+(-?[\d.]+|-inf)\s+dB", err)
    if code != 0 or not mean or not peak:
        return None
    return {"mean": max(float(mean.group(1)), -120.0), "peak": max(float(peak.group(1)), -120.0)}


def cue_levels(ffmpeg, src, cues, cue_durations, duration, has_audio, duck_db):
    rows, warnings = [], []
    for i, (cue, dur) in enumerate(zip(cues, cue_durations)):
        row = {"t": cue["t"], "file": cue["file"].name, "gain_db": cue["gain_db"],
               "peak_db": None, "mean_db": None, "bed_mean_db": None}
        own = volume_stats(ffmpeg, cue["file"])
        if own:
            row["peak_db"] = round(own["peak"] + cue["gain_db"], 1)
            row["mean_db"] = round(own["mean"] + cue["gain_db"], 1)
        bed = volume_stats(ffmpeg, src, cue["t"], max(min(dur, duration - cue["t"]), 0.05)) if has_audio else None
        if bed:
            row["bed_mean_db"] = round(bed["mean"] + duck_db, 1)
        rows.append(row)
        if row["peak_db"] is None:
            warnings.append("cue %d (%s): level could not be measured" % (i, row["file"]))
        elif row["peak_db"] < QUIET_CUE_PEAK_DB:
            warnings.append("cue %d (%s) peaks at %.1f dBFS after gain_db and is probably inaudible; "
                            "normalize the file to about -1 dBFS or raise gain_db" % (i, row["file"], row["peak_db"]))
        elif row["bed_mean_db"] is not None and row["mean_db"] < row["bed_mean_db"]:
            warnings.append("cue %d (%s) averages %.1f dB, below the audio under it (%.1f dB after ducking); it may be masked"
                            % (i, row["file"], row["mean_db"], row["bed_mean_db"]))
    return rows, warnings


def main():
    ap = argparse.ArgumentParser(description="Mix sound-effect cues into a video, duck the original audio and loudness-normalize.")
    ap.add_argument("--video", required=True)
    ap.add_argument("--cues", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--music-duck-db", type=float, default=-8.0)
    ap.add_argument("--target-lufs", type=float, default=-14.0)
    ap.add_argument("--true-peak", type=float, default=-1.5)
    ap.add_argument("--audio-bitrate", default="192k")
    C.add_tool_args(ap)
    args = ap.parse_args()

    src, out = Path(args.video), Path(args.out)
    if not src.is_file():
        raise C.Av8dError("video not found: %s" % src)
    C.ensure_distinct(src, out)
    ffmpeg = C.find_ffmpeg(args.ffmpeg)
    ffprobe = C.find_ffprobe(args.ffprobe, ffmpeg)
    duration, vdata = media_duration(ffprobe, src)
    cues = load_cues(args.cues, duration)
    cue_durations = [media_duration(ffprobe, c["file"])[0] for c in cues]

    astreams = [s for s in vdata.get("streams", []) if s.get("codec_type") == "audio"]
    has_audio = bool(astreams)
    sr = int(astreams[0].get("sample_rate") or 48000) if has_audio else 48000
    in_channels = int(astreams[0].get("channels") or 2) if has_audio else 2
    layout = layout_for(in_channels)
    warnings = []
    if in_channels > 2:
        warnings.append("source audio has %d channels (spatial/ambisonic?); output is a stereo mix" % in_channels)
    levels, level_warnings = cue_levels(ffmpeg, src, cues, cue_durations, duration, has_audio, args.music_duck_db)
    warnings += level_warnings
    mix = build_mix(cues, cue_durations, has_audio, sr, layout, args.music_duck_db)

    inputs = ["-i", src]
    if not has_audio:
        inputs += ["-f", "lavfi", "-t", "%.3f" % duration, "-i", "anullsrc=r=%d:cl=%s" % (sr, layout)]
    for c in cues:
        inputs += ["-i", c["file"]]

    ln = "I=%g:TP=%g:LRA=11" % (args.target_lufs, args.true_peak - 0.5)
    code, _, err = C.run([ffmpeg, "-hide_banner", "-nostats", *inputs, "-filter_complex",
                          "%s;[mix]loudnorm=%s:print_format=json[o]" % (mix, ln), "-map", "[o]", "-f", "null", "-"], timeout=900)
    if code != 0:
        raise C.Av8dError("loudnorm measurement pass failed: %s" % (err.strip().splitlines() or [""])[-1])
    m = extract_json(err)
    second = ("loudnorm=%s:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true,aresample=%d"
              % (ln, m["input_i"], m["input_tp"], m["input_lra"], m["input_thresh"], m["target_offset"], sr))
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="av8d_audio_") as tmp:
        base_wav = Path(tmp) / "mix.wav"
        render_wav(ffmpeg, [*inputs, "-filter_complex", "%s;[mix]%s[o]" % (mix, second)], base_wav)
        # quiet, peaky camera audio pushes loudnorm into dynamic mode, which can land 1-2 LU short;
        # correct on the encoded AAC (encoding adds inter-sample peaks) with gain + oversampled limiter
        cur_wav, gain, ceiling = base_wav, 0.0, args.true_peak - 1.0
        for i in range(5):
            aac = Path(tmp) / ("a%d.m4a" % i)
            code, _, err = C.run([ffmpeg, "-hide_banner", "-nostats", "-v", "error", "-y", "-i", cur_wav,
                                  "-c:a", "aac", "-b:a", args.audio_bitrate, "-ar", str(sr), aac], timeout=1800)
            if code != 0 or not aac.is_file():
                raise C.Av8dError("audio encode failed: %s" % (err.strip().splitlines() or [""])[-1])
            level = measure_loudness(ffmpeg, aac)
            over = level["true_peak"] - args.true_peak
            if level["integrated"] <= -60 or (abs(level["integrated"] - args.target_lufs) <= 0.5 and over <= 0):
                break
            gain += args.target_lufs - level["integrated"]
            if over > 0:
                ceiling = max(ceiling - over - 0.2, -20.0)
            cur_wav = Path(tmp) / ("g%d.wav" % i)
            render_wav(ffmpeg, ["-i", base_wav, "-filter_complex",
                                "[0:a]volume=%.2fdB,aresample=%d,alimiter=limit=%.4f:level=false:latency=true,aresample=%d[o]"
                                % (gain, sr * 4, 10 ** (ceiling / 20.0), sr)], cur_wav)
        code, _, err = C.run([ffmpeg, "-hide_banner", "-nostats", "-v", "error", "-y", "-i", src, "-i", aac,
                              "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "copy", "-strict", "unofficial",
                              "-movflags", "+faststart", "-shortest", out], timeout=1800)
    if code != 0 or not out.is_file():
        raise C.Av8dError("render failed: %s" % (err.strip().splitlines() or [""])[-1])

    meta = spatial_meta.ensure_like(src, out)
    measured = measure_loudness(ffmpeg, out)
    within = abs(measured["integrated"] - args.target_lufs) <= 1.0 and measured["true_peak"] <= args.true_peak
    result = {"ok": within, "out": str(out), "target_lufs": args.target_lufs, "true_peak_limit": args.true_peak,
              "measured": measured, "cues": len(cues), "cue_levels": levels, "had_audio": has_audio, "spatial_meta": meta,
              "warnings": warnings}
    if args.json:
        C.emit_json(result)
    else:
        for w in warnings:
            print("warning: " + w, file=sys.stderr)
        print("%s: I=%.1f LUFS, true peak=%.1f dBFS -> %s" % (out, measured["integrated"], measured["true_peak"], "OK" if within else "OUT OF TARGET"))
    return C.EXIT_OK if within else C.EXIT_CHECK_FAILED


if __name__ == "__main__":
    C.main_guard(main)
