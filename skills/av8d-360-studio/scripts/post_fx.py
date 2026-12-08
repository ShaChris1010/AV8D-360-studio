import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _av8d_common as C
import probe_media
import spatial_meta

REVERSE_WARN_SECONDS = 30.0
UNSET = (None, "", "unknown", "unspecified", "reserved")


def source_info(ffprobe, path):
    data, err = probe_media.ffprobe_json(ffprobe, path)
    if data is None:
        raise C.Av8dError("cannot probe %s: %s" % (path, err))
    streams = data.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video" and not s.get("disposition", {}).get("attached_pic")), None)
    if video is None:
        raise C.Av8dError("input has no video stream")
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    duration = probe_media._float(video.get("duration")) or probe_media._float(data.get("format", {}).get("duration"))
    if not duration:
        raise C.Av8dError("cannot determine duration")
    return video, audio, duration


def encoder_args(video, crf, preset, ffmpeg):
    depth = probe_media.bit_depth_of(video) or 8
    hevc = video.get("codec_name") in ("hevc", "h265")
    codec = "libx265" if hevc else "libx264"
    code, out, _ = C.run([ffmpeg, "-hide_banner", "-encoders"], timeout=30)
    if code != 0 or codec not in out:
        raise C.Av8dError("this ffmpeg has no %s encoder; install a full ffmpeg build" % codec)
    pix = video.get("pix_fmt") or "yuv420p"
    if depth >= 10:
        pix = pix if "10" in pix else "yuv420p10le"
        profile = "main10" if hevc else "high10"
    else:
        profile = None
    args = ["-c:v", codec, "-crf", str(crf), "-preset", preset, "-pix_fmt", pix]
    if profile:
        args += ["-profile:v", profile]
    if hevc:
        args += ["-tag:v", "hvc1"]
    return args, depth, codec


def color_filter_and_args(video):
    pairs = (("color_primaries", "color_primaries"), ("color_transfer", "color_trc"), ("color_space", "colorspace"))
    opts = {}
    for key, name in pairs:
        if video.get(key) not in UNSET:
            opts[name] = video[key]
    if not opts:
        return None, []
    flt = "setparams=" + ":".join("%s=%s" % kv for kv in opts.items())
    flags = []
    for name, value in opts.items():
        flags += ["-%s" % name, value]
    return flt, flags


def frame_rate(video):
    rate = video.get("r_frame_rate") or video.get("avg_frame_rate") or "25/1"
    num, _, den = rate.partition("/")
    try:
        return rate, float(num) / float(den or 1)
    except (ValueError, ZeroDivisionError):
        raise C.Av8dError("cannot read frame rate")


def render(ffmpeg, src, out, graph, audio_labels, video, audio, enc, color_flt, color_flags, rate, extra=None):
    vf_tail = ["fps=%s" % rate]
    if color_flt:
        vf_tail.append(color_flt)
    vgraph = "%s;[vcat]%s[vout]" % (graph, ",".join(vf_tail))
    cmd = [ffmpeg, "-hide_banner", "-nostats", "-v", "error", "-y", "-i", src, "-filter_complex", vgraph,
           "-map", "[vout]", *enc, *color_flags]
    if audio is not None:
        sr = int(audio.get("sample_rate") or 48000)
        cmd += ["-map", "[aout]", "-c:a", "aac", "-b:a", "192k", "-ar", str(sr), "-ac", str(audio.get("channels") or 2)]
    cmd += ["-strict", "unofficial", "-movflags", "+faststart", out]
    code, _, err = C.run(cmd, timeout=3600)
    if code != 0 or not Path(out).is_file():
        tail = (err.strip().splitlines() or ["ffmpeg failed"])[-1]
        raise C.Av8dError("encode failed (%s); a 10-bit capable x264/x265 build may be required" % tail)


def build_reverse(start, end, duration, has_audio, sr, layout):
    segs = []
    if start > 0:
        segs.append((0.0, start, False))
    segs.append((start, end, True))
    if end < duration - 1e-3:
        segs.append((end, None, False))
    parts, vl, al = [], [], []
    for i, (s, e, rev) in enumerate(segs):
        rng = "start=%.6f" % s + (":end=%.6f" % e if e is not None else "")
        parts.append("[0:v:0]trim=%s,setpts=PTS-STARTPTS%s[v%d]" % (rng, ",reverse" if rev else "", i))
        vl.append("[v%d]" % i)
        if has_audio:
            parts.append("[0:a:0]atrim=%s,asetpts=PTS-STARTPTS%s[a%d]" % (rng, ",areverse" if rev else "", i))
            al.append("[a%d]" % i)
    n = len(segs)
    if has_audio:
        parts.append("".join(v + a for v, a in zip(vl, al)) + "concat=n=%d:v=1:a=1[vcat][aout]" % n)
    else:
        parts.append("".join(vl) + "concat=n=%d:v=1:a=0[vcat]" % n)
    return ";".join(parts)


def build_freeze(at, dur, duration, fps, has_audio, sr, layout):
    frames = int(round(dur * fps))
    if frames < 1:
        raise C.Av8dError("--dur must be at least one frame (%.4fs)" % (1.0 / fps))
    dur = frames / fps
    parts, vl, al = [], [], []
    k = 0

    def add_v(expr):
        nonlocal k
        parts.append("[0:v:0]%s[v%d]" % (expr, k))
        vl.append("[v%d]" % k)
        k += 1

    seg_audio = []
    if at > 0:
        add_v("trim=start=0:end=%.6f,setpts=PTS-STARTPTS" % at)
        seg_audio.append("[0:a:0]atrim=start=0:end=%.6f,asetpts=PTS-STARTPTS" % at)
    add_v("trim=start=%.6f,setpts=PTS-STARTPTS,select=eq(n\\,0),loop=loop=%d:size=1:start=0,setpts=N/(%.6f*TB)" % (at, frames - 1, fps))
    seg_audio.append("anullsrc=r=%d:cl=%s,atrim=0:%.6f,asetpts=PTS-STARTPTS" % (sr, layout, dur))
    if at < duration - 1e-3:
        add_v("trim=start=%.6f,setpts=PTS-STARTPTS" % at)
        seg_audio.append("[0:a:0]atrim=start=%.6f,asetpts=PTS-STARTPTS" % at)
    n = len(vl)
    if has_audio:
        fmt = "aformat=sample_rates=%d:channel_layouts=%s" % (sr, layout)
        for i, a in enumerate(seg_audio):
            parts.append("%s,%s[a%d]" % (a, fmt, i))
            al.append("[a%d]" % i)
        parts.append("".join(v + a for v, a in zip(vl, al)) + "concat=n=%d:v=1:a=1[vcat][aout]" % n)
    else:
        parts.append("".join(vl) + "concat=n=%d:v=1:a=0[vcat]" % n)
    return ";".join(parts)


def main():
    ap = argparse.ArgumentParser(description="Reverse a segment or freeze a frame, re-encoding to match the source.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("reverse", "freeze"):
        p = sub.add_parser(name)
        p.add_argument("--in", dest="src", required=True)
        p.add_argument("--out", required=True)
        p.add_argument("--crf", type=int, default=16)
        p.add_argument("--preset", default="medium")
        C.add_tool_args(p)
        if name == "reverse":
            p.add_argument("--start", type=float, required=True)
            p.add_argument("--end", type=float, required=True)
        else:
            p.add_argument("--at", type=float, required=True)
            p.add_argument("--dur", type=float, required=True)
    args = ap.parse_args()

    src, out = Path(args.src), Path(args.out)
    if not src.is_file():
        raise C.Av8dError("input not found: %s" % src)
    C.ensure_distinct(src, out)
    ffmpeg = C.find_ffmpeg(args.ffmpeg)
    ffprobe = C.find_ffprobe(args.ffprobe, ffmpeg)
    video, audio, duration = source_info(ffprobe, src)
    rate, fps = frame_rate(video)
    sr = int(audio.get("sample_rate") or 48000) if audio else 48000
    channels = int(audio.get("channels") or 2) if audio else 2
    layout = (audio.get("channel_layout") if audio else None) or {1: "mono", 2: "stereo"}.get(channels, "%dc" % channels)
    warnings = []

    if args.cmd == "reverse":
        if not 0 <= args.start < args.end <= duration + 1e-3:
            raise C.Av8dError("need 0 <= start < end <= duration (%.3f)" % duration)
        if args.end - args.start > REVERSE_WARN_SECONDS:
            warnings.append("reversed segment is %.1fs; the filter buffers it in memory" % (args.end - args.start))
        graph = build_reverse(args.start, min(args.end, duration), duration, audio is not None, sr, layout)
    else:
        if not 0 <= args.at < duration or args.dur <= 0:
            raise C.Av8dError("need 0 <= at < duration (%.3f) and dur > 0" % duration)
        graph = build_freeze(args.at, args.dur, duration, fps, audio is not None, sr, layout)
    for w in warnings:
        sys.stderr.write("warning: %s\n" % w)

    enc, depth, codec = encoder_args(video, args.crf, args.preset, ffmpeg)
    color_flt, color_flags = color_filter_and_args(video)
    out.parent.mkdir(parents=True, exist_ok=True)
    render(ffmpeg, src, out, graph, None, video, audio, enc, color_flt, color_flags, rate)
    meta = spatial_meta.ensure_like(src, out)
    result = {"ok": True, "out": str(out), "op": args.cmd, "codec": codec, "bit_depth": depth, "fps": rate,
              "warnings": warnings, "spatial_meta": meta}
    if args.json:
        C.emit_json(result)
    else:
        print("wrote %s (%s, %d-bit, %s fps)" % (out, codec, depth, rate))
    return C.EXIT_OK


if __name__ == "__main__":
    C.main_guard(main)
