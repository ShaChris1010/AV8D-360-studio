import argparse
import math
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _av8d_common as C


def parse_times(text):
    try:
        times = [float(x) for x in text.split(",") if x.strip()]
    except ValueError:
        raise C.Av8dError("--times must be comma-separated numbers")
    if not times or any(t < 0 for t in times):
        raise C.Av8dError("--times needs at least one non-negative number")
    return times


def parse_preview(text):
    try:
        yaw, pitch, fov = [float(x) for x in text.split(",")]
    except ValueError:
        raise C.Av8dError("--equirect-preview must be yaw,pitch,fov")
    if not 0 < fov < 180:
        raise C.Av8dError("fov must be between 0 and 180")
    return yaw, pitch, fov


def preview_filter(yaw, pitch, fov, width):
    height = int(round(width * 9 / 16 / 2)) * 2
    v_fov = math.degrees(2 * math.atan(math.tan(math.radians(fov) / 2) * 9 / 16))
    return "v360=e:flat:yaw=%g:pitch=%g:h_fov=%g:v_fov=%.4f:w=%d:h=%d" % (yaw, pitch, fov, v_fov, width, height)


def probe_duration(ffprobe, path):
    code, out, _ = C.run([ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", path], timeout=60)
    try:
        return float(out.strip()) if code == 0 else None
    except ValueError:
        return None


def main():
    ap = argparse.ArgumentParser(description="Grab frames from a video and tile them into one contact sheet.")
    ap.add_argument("--input", required=True)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--times", help="comma-separated seconds, e.g. 1.0,2.5")
    g.add_argument("--count", type=int, help="number of evenly spaced frames")
    ap.add_argument("--cols", type=int, default=4)
    ap.add_argument("--tile-width", type=int, default=480)
    ap.add_argument("--out", default="sheet.jpg")
    ap.add_argument("--equirect-preview", metavar="YAW,PITCH,FOV", help="convert equirect frames to a flat view first")
    C.add_tool_args(ap)
    args = ap.parse_args()

    src = Path(args.input)
    if not src.is_file():
        raise C.Av8dError("input not found: %s" % src)
    if args.cols < 1 or args.tile_width < 16 or args.tile_width % 2:
        raise C.Av8dError("--cols must be >= 1 and --tile-width an even number >= 16")
    ffmpeg = C.find_ffmpeg(args.ffmpeg)
    preview = parse_preview(args.equirect_preview) if args.equirect_preview else None

    if args.times:
        times = parse_times(args.times)
    else:
        if args.count < 1:
            raise C.Av8dError("--count must be >= 1")
        ffprobe = C.find_ffprobe(args.ffprobe, ffmpeg)
        duration = probe_duration(ffprobe, src)
        if not duration:
            raise C.Av8dError("cannot determine duration; use --times")
        times = [round(duration * (i + 0.5) / args.count, 3) for i in range(args.count)]

    chain = []
    if preview:
        chain.append(preview_filter(*preview, args.tile_width))
    chain += ["scale=%d:-2" % args.tile_width, "format=rgb24"]
    rows = math.ceil(len(times) / args.cols)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="av8d_qa_") as tmp:
        for i, t in enumerate(times):
            frame = Path(tmp) / ("f%04d.png" % i)
            code, _, err = C.run([ffmpeg, "-v", "error", "-y", "-ss", "%.3f" % t, "-i", src, "-frames:v", "1",
                                  "-vf", ",".join(chain), frame])
            if code != 0 or not frame.is_file():
                raise C.Av8dError("no frame at %.3fs (%s)" % (t, (err.strip().splitlines() or ["ffmpeg failed"])[-1]))
        code, _, err = C.run([ffmpeg, "-v", "error", "-y", "-framerate", "1", "-i", Path(tmp) / "f%04d.png",
                              "-vf", "tile=%dx%d" % (args.cols, rows), "-frames:v", "1", "-q:v", "3", out])
        if code != 0 or not out.is_file():
            raise C.Av8dError("tiling failed: %s" % (err.strip().splitlines() or ["ffmpeg failed"])[-1])

    result = {
        "ok": True, "out": str(out), "cols": args.cols, "rows": rows, "tile_width": args.tile_width,
        "sheet_width": args.cols * args.tile_width, "equirect_preview": list(preview) if preview else None,
        "frames": [{"index": i, "time": t, "row": i // args.cols, "col": i % args.cols} for i, t in enumerate(times)],
    }
    if args.json:
        C.emit_json(result)
    else:
        print("wrote %s (%d frames, %dx%d tiles)" % (out, len(times), args.cols, rows))
        for f in result["frames"]:
            print("  [%d] t=%.3fs (row %d, col %d)" % (f["index"], f["time"], f["row"], f["col"]))
    return C.EXIT_OK


if __name__ == "__main__":
    C.main_guard(main)
