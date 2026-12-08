import argparse
import os
import struct
import sys
from pathlib import Path
from xml.sax.saxutils import escape

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _av8d_common as C
import _mp4box

STEREO_CODES = {"mono": 0, "top-bottom": 1, "left-right": 2}
STEREO_NAMES = {v: k for k, v in STEREO_CODES.items()}
CONTAINERS = {b"moov", b"trak", b"mdia", b"minf", b"stbl"}
VISUAL_PREFIX = 78
COPY_CHUNK = 8 * 1024 * 1024
MAX_MOOV = 512 * 1024 * 1024
SOFTWARE = "AV8D-360-studio"
V1_HEAD = ('<?xml version="1.0"?><rdf:SphericalVideo xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" '
           'xmlns:GSpherical="http://ns.google.com/videos/1.0/spherical/">')


class Node:
    __slots__ = ("type", "prefix", "children", "data", "tail")

    def __init__(self, btype, prefix=b"", children=None, data=b"", tail=b""):
        self.type, self.prefix, self.children, self.data, self.tail = btype, prefix, children, data, tail

    def payload(self):
        if self.children is None:
            return self.data
        return self.prefix + b"".join(c.serialize() for c in self.children) + self.tail

    def serialize(self):
        body = self.payload()
        if 8 + len(body) > 0xFFFFFFFF:
            return struct.pack(">I4sQ", 1, self.type, 16 + len(body)) + body
        return struct.pack(">I4s", 8 + len(body), self.type) + body


def parse_nodes(data):
    nodes, pos = [], 0
    while pos + 8 <= len(data):
        size, btype = struct.unpack(">I4s", data[pos:pos + 8])
        header = 8
        if size == 1:
            size = struct.unpack(">Q", data[pos + 8:pos + 16])[0]
            header = 16
        elif size == 0:
            size = len(data) - pos
        if size < header or pos + size > len(data):
            raise C.Av8dError("corrupt box '%s' in moov" % btype.decode("latin-1"))
        nodes.append(make_node(btype, data[pos + header:pos + size]))
        pos += size
    return nodes, data[pos:]


def make_node(btype, payload):
    if btype in CONTAINERS:
        kids, tail = parse_nodes(payload)
        return Node(btype, children=kids, tail=tail)
    if btype == b"stsd" and len(payload) >= 8:
        kids, tail = parse_nodes(payload[8:])
        return Node(btype, prefix=payload[:8], children=kids, tail=tail)
    return Node(btype, data=payload)


def find(node, btype):
    return [c for c in (node.children or []) if c.type == btype]


def video_traks(moov):
    out = []
    for trak in find(moov, b"trak"):
        for mdia in find(trak, b"mdia"):
            for hdlr in find(mdia, b"hdlr"):
                if hdlr.data[8:12] == b"vide":
                    out.append(trak)
    return out


def stsd_of(trak):
    for mdia in find(trak, b"mdia"):
        for minf in find(mdia, b"minf"):
            for stbl in find(minf, b"stbl"):
                for stsd in find(stbl, b"stsd"):
                    return stsd
    return None


def fullbox(btype, payload=b""):
    return Node(btype, data=b"\x00\x00\x00\x00" + payload)


def build_v1_xml(fields):
    body = "".join("<GSpherical:%s>%s</GSpherical:%s>" % (k, escape(str(v)), k) for k, v in fields.items())
    return (V1_HEAD + body + "</rdf:SphericalVideo>").encode("utf-8")


def default_v1_fields(stereo="mono"):
    return {"Spherical": "true", "Stitched": "true", "StitchingSoftware": SOFTWARE,
            "ProjectionType": "equirectangular", "StereoMode": stereo}


def v1_box(fields):
    return Node(b"uuid", data=_mp4box.SPHERICAL_V1_UUID + build_v1_xml(fields))


def v2_boxes(stereo_code, bounds):
    b = bounds or {}
    st3d = fullbox(b"st3d", bytes([stereo_code]))
    svhd = fullbox(b"svhd", SOFTWARE.encode("ascii") + b"\x00")
    prhd = fullbox(b"prhd", struct.pack(">iii", 0, 0, 0))
    equi = fullbox(b"equi", struct.pack(">IIII", b.get("top", 0), b.get("bottom", 0), b.get("left", 0), b.get("right", 0)))
    sv3d = Node(b"sv3d", children=[svhd, Node(b"proj", children=[prhd, equi])])
    return [st3d, sv3d]


def edit_moov(moov, mode, v1_fields, stereo_code, bounds):
    traks = video_traks(moov)
    if not traks:
        raise C.Av8dError("no video track found")
    trak = traks[0]
    if mode in ("both", "v1"):
        trak.children = [c for c in trak.children if not (
            c.type == b"uuid" and c.data[:16] == _mp4box.SPHERICAL_V1_UUID)]
        trak.children.append(v1_box(v1_fields))
    if mode in ("both", "v2"):
        stsd = stsd_of(trak)
        if stsd is None or not stsd.children:
            raise C.Av8dError("video track has no sample description")
        for entry in stsd.children:
            if len(entry.data) < VISUAL_PREFIX:
                continue
            kids, tail = parse_nodes(entry.data[VISUAL_PREFIX:])
            kids = [k for k in kids if k.type not in (b"st3d", b"sv3d")]
            kids += v2_boxes(stereo_code, bounds)
            entry.data = entry.data[:VISUAL_PREFIX] + b"".join(k.serialize() for k in kids) + tail


def shift_chunk_offsets(node, threshold, delta):
    moved = False
    if node.type == b"stco" and len(node.data) >= 8:
        count = struct.unpack(">I", node.data[4:8])[0]
        vals = list(struct.unpack(">%dI" % count, node.data[8:8 + 4 * count]))
        new = [v + delta if v >= threshold else v for v in vals]
        if max(new, default=0) > 0xFFFFFFFF:
            raise C.Av8dError("chunk offset overflow (needs co64); file too large for stco shift")
        node.data = node.data[:8] + struct.pack(">%dI" % count, *new) + node.data[8 + 4 * count:]
        moved = new != vals
    elif node.type == b"co64" and len(node.data) >= 8:
        count = struct.unpack(">I", node.data[4:8])[0]
        vals = list(struct.unpack(">%dQ" % count, node.data[8:8 + 8 * count]))
        new = [v + delta if v >= threshold else v for v in vals]
        node.data = node.data[:8] + struct.pack(">%dQ" % count, *new) + node.data[8 + 8 * count:]
        moved = new != vals
    for child in node.children or []:
        moved = shift_chunk_offsets(child, threshold, delta) or moved
    return moved


def _copy_range(fin, fout, start, end):
    fin.seek(start)
    left = end - start
    while left > 0:
        chunk = fin.read(min(COPY_CHUNK, left))
        if not chunk:
            raise C.Av8dError("unexpected end of input")
        fout.write(chunk)
        left -= len(chunk)


def inject(src, dst, mode="both", stereo="mono", v1_fields=None, bounds=None):
    src, dst = Path(src), Path(dst)
    if mode not in ("both", "v1", "v2") or stereo not in STEREO_CODES:
        raise C.Av8dError("bad mode or stereo value")
    if not src.is_file():
        raise C.Av8dError("input not found: %s" % src)
    C.ensure_distinct(src, dst)
    fields = dict(v1_fields) if v1_fields else default_v1_fields(stereo)
    fields.setdefault("StereoMode", stereo)
    dst.parent.mkdir(parents=True, exist_ok=True)
    try:
        with open(src, "rb") as fin:
            fin.seek(0, 2)
            total = fin.tell()
            tops = list(_mp4box.iter_boxes(fin, 0, total))
            if not any(b.type == b"moov" for b in tops):
                raise C.Av8dError("not an MP4/MOV file (no moov box)")
            if any(b.type == b"moof" for b in tops):
                raise C.Av8dError("fragmented MP4 is not supported")
            moov_box = next(b for b in tops if b.type == b"moov")
            if moov_box.end - moov_box.offset > MAX_MOOV:
                raise C.Av8dError("moov box too large")
            fin.seek(moov_box.offset + moov_box.header)
            kids, tail = parse_nodes(fin.read(moov_box.end - moov_box.offset - moov_box.header))
            moov = Node(b"moov", children=kids, tail=tail)
            edit_moov(moov, mode, fields, STEREO_CODES[stereo], bounds)
            delta = len(moov.serialize()) - (moov_box.end - moov_box.offset)
            shifted = False
            if delta:
                shifted = shift_chunk_offsets(moov, moov_box.offset, delta)
            new_moov = moov.serialize()
            with open(dst, "wb") as fout:
                for box in tops:
                    if box is moov_box:
                        fout.write(new_moov)
                    else:
                        _copy_range(fin, fout, box.offset, box.end)
    except BaseException:
        if dst.exists():
            try:
                dst.unlink()
            except OSError:
                pass
        raise
    return {"out": str(dst), "mode": mode, "stereo": stereo, "moov_delta": delta, "chunk_offsets_shifted": shifted}


def _equirect(scan):
    v1, v2 = scan["spherical_v1"], scan["spherical_v2"]
    return (v1["present"] and v1["fields"].get("ProjectionType") == "equirectangular",
            v2["present"] and v2["projection"] == "equirectangular" and v2["sv3d"] and v2["st3d"])


def ensure_like(src, dst):
    src_scan, dst_scan = _mp4box.scan_spherical(src), _mp4box.scan_spherical(dst)
    result = {"changed": False, "src_spherical": src_scan["is_spherical"], "missing": []}
    if not src_scan["is_spherical"]:
        return result
    src_v1, src_v2 = src_scan["spherical_v1"], src_scan["spherical_v2"]
    have_v1 = dst_scan["spherical_v1"]["present"]
    d2 = dst_scan["spherical_v2"]
    have_v2 = d2["present"] and d2["sv3d"] and d2["st3d"]
    need_v1 = src_v1["present"] and not have_v1
    need_v2 = src_v2["present"] and not have_v2
    result["dst_had_v1"], result["dst_had_v2"] = have_v1, have_v2
    if need_v1:
        result["missing"].append("v1")
    if need_v2:
        result["missing"].append("v2")
    if not result["missing"]:
        return result
    mode = "both" if need_v1 and need_v2 else "v1" if need_v1 else "v2"
    stereo = STEREO_NAMES.get(src_v2["stereo_mode"] if src_v2["stereo_mode"] is not None else 0, "mono")
    if not need_v2 and src_v1["fields"].get("StereoMode") in STEREO_CODES:
        stereo = src_v1["fields"]["StereoMode"]
    dst = Path(dst)
    tmp = dst.with_name(dst.name + ".av8d-tmp" + dst.suffix)
    inject(dst, tmp, mode=mode, stereo=stereo, v1_fields=src_v1["fields"] or None, bounds=src_v2["bounds"])
    os.replace(tmp, dst)
    result["changed"] = True
    return result


def check(path, ffprobe, require="any"):
    import probe_media
    scan = _mp4box.scan_spherical(path)
    ok1, ok2 = _equirect(scan)
    required = {"any": ok1 or ok2, "v1": ok1, "v2": ok2, "both": ok1 and ok2}[require]
    native = {"checked": False, "spherical_mapping": False, "projection": None}
    if ffprobe:
        data, _ = probe_media.ffprobe_json(ffprobe, path)
        if data:
            vs = [s for s in data.get("streams", []) if s.get("codec_type") == "video"]
            present, proj = probe_media.ffprobe_spherical(vs)
            native = {"checked": True, "spherical_mapping": present, "projection": proj}
    return {"file": str(path), "require": require, "ok": bool(required), "v1_equirect": bool(ok1), "v2_equirect": bool(ok2),
            "mp4box": scan, "ffprobe_native": native}


def main():
    ap = argparse.ArgumentParser(description="Check or inject 360 (spherical) metadata in MP4 files.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    pc = sub.add_parser("check", help="verify spherical metadata (exit 1 if requirement not met)")
    pc.add_argument("file")
    pc.add_argument("--require", choices=["any", "v1", "v2", "both"], default="any")
    C.add_tool_args(pc, ffmpeg=False)
    pc.add_argument("--ffmpeg", help="only used to locate ffprobe next to it")
    pi = sub.add_parser("inject", help="write a new MP4 with spherical metadata (never in place)")
    pi.add_argument("input")
    pi.add_argument("--out", required=True)
    pi.add_argument("--mode", choices=["both", "v1", "v2"], default="both")
    pi.add_argument("--stereo", choices=list(STEREO_CODES), default="mono")
    pi.add_argument("--json", action="store_true", help="print a single JSON object to stdout")
    args = ap.parse_args()

    if args.cmd == "inject":
        res = inject(args.input, args.out, args.mode, args.stereo)
        if args.json:
            C.emit_json(dict(res, ok=True))
        else:
            print("wrote %s (mode=%s, stereo=%s, moov %+d bytes)" % (res["out"], res["mode"], res["stereo"], res["moov_delta"]))
        return C.EXIT_OK

    if not Path(args.file).is_file():
        raise C.Av8dError("file not found: %s" % args.file)
    ffmpeg = C.find_ffmpeg(args.ffmpeg, required=False)
    ffprobe = C.find_ffprobe(args.ffprobe, ffmpeg, required=False)
    res = check(args.file, ffprobe, args.require)
    if args.json:
        C.emit_json(res)
    else:
        v1 = res["mp4box"]["spherical_v1"]
        v2 = res["mp4box"]["spherical_v2"]
        print("%s: %s (require=%s)" % (res["file"], "PASS" if res["ok"] else "FAIL", args.require))
        print("  v1 uuid: %s %s" % (v1["present"], v1["fields"] or ""))
        print("  v2 sv3d/st3d: %s/%s projection=%s stereo_mode=%s" % (v2["sv3d"], v2["st3d"], v2["projection"], v2["stereo_mode"]))
        print("  native ffprobe Spherical Mapping: %s (%s)" % (res["ffprobe_native"]["spherical_mapping"], res["ffprobe_native"]["projection"]))
    return C.EXIT_OK if res["ok"] else C.EXIT_CHECK_FAILED


if __name__ == "__main__":
    C.main_guard(main)
