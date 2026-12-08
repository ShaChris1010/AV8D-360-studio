import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _av8d_common as C
import _mp4box

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff", ".heic", ".insp"}
AUDIO_EXTS = {".wav", ".mp3", ".aac", ".m4a", ".flac", ".ogg", ".opus"}
IMAGE_CODECS = {"mjpeg", "png", "webp", "bmp", "tiff", "heic", "hevc_image"}
TRANSFER_TAGS = {"arib-std-b67": "HLG", "smpte2084": "PQ"}
RATIOS = (("16:9", 16 / 9), ("9:16", 9 / 16), ("1:1", 1.0), ("4:3", 4 / 3))


def ffprobe_json(ffprobe, path):
    code, out, err = C.run([ffprobe, "-v", "error", "-show_format", "-show_streams", "-of", "json", path], timeout=120)
    if code != 0:
        return None, (err.strip().splitlines() or ["ffprobe failed"])[-1]
    try:
        return json.loads(out), None
    except ValueError:
        return None, "ffprobe returned invalid JSON"


def fps_of(stream):
    raw = stream.get("avg_frame_rate") or ""
    num, _, den = raw.partition("/")
    try:
        n, d = float(num), float(den or 1)
        return round(n / d, 3) if d else None
    except ValueError:
        return None


def bit_depth_of(stream):
    raw = stream.get("bits_per_raw_sample")
    if raw and str(raw).isdigit() and int(raw) > 0:
        return int(raw)
    pix = stream.get("pix_fmt") or ""
    m = re.search(r"p(\d{2,3})(?:le|be)?$", pix) or re.search(r"(\d{2})(?:le|be)$", pix)
    if m and int(m.group(1)) in (9, 10, 12, 14, 16):
        return int(m.group(1))
    return 8 if pix else None


def rotation_of(stream):
    for sd in stream.get("side_data_list") or []:
        if "rotation" in sd:
            try:
                return int(round(float(sd["rotation"])))
            except (TypeError, ValueError):
                pass
    try:
        return int(stream.get("tags", {}).get("rotate", 0))
    except (TypeError, ValueError):
        return 0


def video_info(stream):
    rot = rotation_of(stream)
    w, h = stream.get("width"), stream.get("height")
    dw, dh = (h, w) if abs(rot) % 180 == 90 else (w, h)
    transfer = stream.get("color_transfer")
    return {
        "index": stream.get("index"), "codec": stream.get("codec_name"), "width": w, "height": h,
        "display_width": dw, "display_height": dh, "rotation": rot, "fps": fps_of(stream),
        "duration": _float(stream.get("duration")), "pix_fmt": stream.get("pix_fmt"),
        "bit_depth": bit_depth_of(stream), "color_transfer": transfer, "hdr": TRANSFER_TAGS.get(transfer),
    }


def _float(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def aspect_label(w, h):
    if not w or not h:
        return "other"
    ratio = w / h
    for label, target in RATIOS:
        if abs(ratio - target) / target < 0.02:
            return label
    return "other"


def orientation_of(w, h):
    if not w or not h:
        return None
    return "landscape" if w > h else "portrait" if w < h else "square"


def ffprobe_spherical(streams):
    for stream in streams:
        for sd in stream.get("side_data_list") or []:
            if "spherical" in str(sd.get("side_data_type", "")).lower():
                return True, sd.get("projection")
    return False, None


def photo_xmp_equirect(path):
    try:
        with open(path, "rb") as fh:
            head = fh.read(256 * 1024)
    except OSError:
        return False
    return b"GPano:ProjectionType" in head and b"equirectangular" in head


def is_equirect_dims(w, h):
    return bool(w and h and w == 2 * h and w >= 2048)


def classify(path, data):
    ext = path.suffix.lower()
    notes = []
    fmt = data.get("format", {})
    streams = data.get("streams", [])
    vstreams = [s for s in streams if s.get("codec_type") == "video" and not s.get("disposition", {}).get("attached_pic")]
    astreams = [s for s in streams if s.get("codec_type") == "audio"]
    videos = [video_info(s) for s in vstreams]
    primary = videos[0] if videos else None
    w = primary["display_width"] if primary else None
    h = primary["display_height"] if primary else None
    ff_sph, ff_proj = ffprobe_spherical(vstreams)
    box = _mp4box.scan_spherical(path) if vstreams and ext not in IMAGE_EXTS else None
    box_sph = bool(box and box["is_spherical"])
    tagged = ff_sph or box_sph
    info = {
        "category": "unknown", "suspect": False, "orientation": None, "aspect": None, "notes": notes,
        "container": fmt.get("format_name"), "duration": _float(fmt.get("duration")),
        "size_bytes": _int(fmt.get("size")), "video": videos,
        "audio": {"tracks": len(astreams), "streams": [{"codec": s.get("codec_name"), "channels": s.get("channels"),
                                                        "sample_rate": s.get("sample_rate")} for s in astreams]},
        "spherical": {"tagged": tagged, "ffprobe_side_data": ff_sph, "ffprobe_projection": ff_proj, "mp4box": box},
    }
    fmt_name = fmt.get("format_name", "")
    is_image = (ext in IMAGE_EXTS or "_pipe" in fmt_name or fmt_name == "image2") and (
        not videos or primary["codec"] in IMAGE_CODECS or (primary["duration"] in (None, 0.0) and not astreams))
    if ext == ".insp":
        info["category"] = "insp_photo"
        info["suspect"] = False
    elif ext == ".lrv":
        info["category"] = "lrv_proxy"
    elif ext == ".insv":
        squares = [v for v in videos if v["width"] == v["height"]]
        if len(videos) >= 2 and len(squares) >= 2:
            info["category"] = "insv_dual_fisheye"
        elif len(videos) == 1 and primary["width"] == 2 * primary["height"]:
            info["category"] = "insv_dual_fisheye"
            notes.append("single stream 2:1 dual fisheye")
        else:
            notes.append("insv layout not recognized")
    elif is_image and videos:
        if is_equirect_dims(w, h):
            if photo_xmp_equirect(path):
                info["category"] = "equirect_360_tagged"
                info["spherical"]["tagged"] = True
                info["spherical"]["xmp_gpano"] = True
            else:
                info["category"] = "equirect_photo_suspect"
                info["suspect"] = True
        else:
            info["category"] = "photo"
    elif videos and tagged:
        info["category"] = "equirect_360_tagged"
    elif videos and is_equirect_dims(w, h):
        info["category"] = "equirect_360_untagged"
        info["suspect"] = True
        notes.append("2:1 frame without 360 metadata")
    elif videos:
        info["category"] = "flat_video"
    elif astreams or ext in AUDIO_EXTS:
        info["category"] = "audio"
    if videos and info["category"] in ("flat_video", "photo", "equirect_photo_suspect", "equirect_360_untagged"):
        info["orientation"] = orientation_of(w, h)
        info["aspect"] = aspect_label(w, h)
    return info


def _int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def probe_file(ffprobe, raw):
    path = Path(raw)
    rec = {"file": str(path), "ok": False, "error": None}
    if not path.is_file():
        rec["error"] = "file not found"
        rec["missing"] = True
        return rec
    data, err = ffprobe_json(ffprobe, path)
    if data is None:
        rec["error"] = err
        rec["category"] = "unknown"
        return rec
    rec["ok"] = True
    rec.update(classify(path, data))
    return rec


def summary_line(rec):
    if not rec["ok"]:
        return "%s: ERROR %s" % (rec["file"], rec["error"])
    parts = [rec["category"] + (" (suspect)" if rec["suspect"] else "")]
    v = rec["video"][0] if rec["video"] else None
    if v:
        parts.append("%sx%s %s %sfps %s %sbit" % (v["width"], v["height"], v["codec"], v["fps"], v["pix_fmt"], v["bit_depth"]))
        if v["hdr"]:
            parts.append(v["hdr"])
    if rec["orientation"]:
        parts.append("%s %s" % (rec["orientation"], rec["aspect"]))
    if rec["duration"]:
        parts.append("%.2fs" % rec["duration"])
    parts.append("audio=%d" % rec["audio"]["tracks"])
    sph = rec["spherical"]
    parts.append("360meta ffprobe=%s mp4box=%s" % (sph["ffprobe_side_data"], bool(sph["mp4box"] and sph["mp4box"]["is_spherical"])))
    return "%s: %s" % (rec["file"], " | ".join(parts))


def main():
    ap = argparse.ArgumentParser(description="Classify media files and report specs and 360 metadata.")
    ap.add_argument("files", nargs="+")
    C.add_tool_args(ap, ffmpeg=False)
    ap.add_argument("--ffmpeg", help="path to ffmpeg; only used to locate ffprobe next to it")
    args = ap.parse_args()

    ffmpeg = C.find_ffmpeg(args.ffmpeg, required=False)
    ffprobe = C.find_ffprobe(args.ffprobe, ffmpeg)
    records = [probe_file(ffprobe, f) for f in args.files]
    if args.json:
        C.emit_json({"files": records})
    else:
        for rec in records:
            print(summary_line(rec))
    if any(r.get("missing") for r in records):
        return C.EXIT_USAGE
    return C.EXIT_CHECK_FAILED if any(not r["ok"] for r in records) else C.EXIT_OK


if __name__ == "__main__":
    C.main_guard(main)
