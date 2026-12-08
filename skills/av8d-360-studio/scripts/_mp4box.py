"""Read-only ISO BMFF (mp4/mov) box walker for spherical video metadata.

Public interface:
    scan_spherical(path) -> dict
        {
          "readable": bool, "error": str | None, "tracks": int,
          "spherical_v1": {"present": bool, "track": int | None, "fields": {tag: text}},
          "spherical_v2": {"present": bool, "sv3d": bool, "st3d": bool, "proj": bool,
                           "equi": bool, "cbmp": bool, "projection": str | None,
                           "stereo_mode": int | None, "bounds": dict | None, "track": int | None},
          "is_spherical": bool,
        }
    iter_boxes(fh, start, end) -> yields Box(type, offset, header, end); only headers are read.
    read_payload(fh, box, limit) -> bytes
    SPHERICAL_V1_UUID: bytes
Only box headers and small payloads are read; the file is never loaded whole.
"""
import re
import struct
from collections import namedtuple

SPHERICAL_V1_UUID = bytes.fromhex("ffcc8263f8554a938814587a02521fdd")
CONTAINERS = {b"moov", b"trak", b"mdia", b"minf", b"stbl"}
XML_LIMIT = 256 * 1024
MAX_DEPTH = 8
VISUAL_ENTRY_HEADER = 78
PROJECTIONS = {b"equi": "equirectangular", b"cbmp": "cubemap", b"mshp": "mesh"}

Box = namedtuple("Box", "type offset header end")
_FIELD_RE = re.compile(r"<(?:[\w.-]+:)?([\w.-]+)>([^<]*)</(?:[\w.-]+:)?\1>")


def iter_boxes(fh, start, end):
    pos = start
    while pos + 8 <= end:
        fh.seek(pos)
        head = fh.read(8)
        if len(head) < 8:
            return
        size, btype = struct.unpack(">I4s", head)
        header = 8
        if size == 1:
            ext = fh.read(8)
            if len(ext) < 8:
                return
            size = struct.unpack(">Q", ext)[0]
            header = 16
        elif size == 0:
            size = end - pos
        if size < header:
            return
        size = min(size, end - pos)
        yield Box(btype, pos, header, pos + size)
        pos += size


def read_payload(fh, box, limit=4096):
    fh.seek(box.offset + box.header)
    return fh.read(max(0, min(limit, box.end - box.offset - box.header)))


def _parse_v1_xml(data):
    text = data.decode("utf-8", "replace")
    return {k: v.strip() for k, v in _FIELD_RE.findall(text)}


def _handler_type(fh, mdia):
    for box in iter_boxes(fh, mdia.offset + mdia.header, mdia.end):
        if box.type == b"hdlr":
            payload = read_payload(fh, box, 12)
            return payload[8:12] if len(payload) >= 12 else None
    return None


def _scan_sample_entry(fh, entry, v2):
    for child in iter_boxes(fh, entry.offset + entry.header + VISUAL_ENTRY_HEADER, entry.end):
        if child.type == b"st3d":
            v2["st3d"] = True
            payload = read_payload(fh, child, 5)
            if len(payload) >= 5:
                v2["stereo_mode"] = payload[4]
        elif child.type == b"sv3d":
            v2["sv3d"] = True
            for sub in iter_boxes(fh, child.offset + child.header, child.end):
                if sub.type == b"proj":
                    v2["proj"] = True
                    _scan_proj(fh, sub, v2)


def _scan_proj(fh, proj, v2):
    for box in iter_boxes(fh, proj.offset + proj.header, proj.end):
        name = PROJECTIONS.get(box.type)
        if name is None:
            continue
        v2[box.type.decode("ascii")] = True
        v2["projection"] = name
        if box.type == b"equi":
            payload = read_payload(fh, box, 20)
            if len(payload) >= 20:
                top, bottom, left, right = struct.unpack(">IIII", payload[4:20])
                v2["bounds"] = {"top": top, "bottom": bottom, "left": left, "right": right}


def _scan_uuid(fh, box, result, track):
    payload = read_payload(fh, box, 16)
    if payload != SPHERICAL_V1_UUID:
        return
    xml = fh.read(min(XML_LIMIT, box.end - box.offset - box.header - 16))
    v1 = result["spherical_v1"]
    v1["present"] = True
    v1["track"] = track
    v1["fields"] = _parse_v1_xml(xml)


def _scan_trak(fh, trak, index, result):
    for box in iter_boxes(fh, trak.offset + trak.header, trak.end):
        if box.type == b"uuid":
            _scan_uuid(fh, box, result, index)
        elif box.type == b"mdia":
            handler = _handler_type(fh, box)
            if handler not in (b"vide", None):
                continue
            for minf in iter_boxes(fh, box.offset + box.header, box.end):
                if minf.type != b"minf":
                    continue
                for stbl in iter_boxes(fh, minf.offset + minf.header, minf.end):
                    if stbl.type != b"stbl":
                        continue
                    for stsd in iter_boxes(fh, stbl.offset + stbl.header, stbl.end):
                        if stsd.type != b"stsd":
                            continue
                        for entry in iter_boxes(fh, stsd.offset + stsd.header + 8, stsd.end):
                            v2 = {k: False for k in ("sv3d", "st3d", "proj", "equi", "cbmp")}
                            v2.update({"projection": None, "stereo_mode": None, "bounds": None})
                            _scan_sample_entry(fh, entry, v2)
                            cur = result["spherical_v2"]
                            if any(v2[k] for k in ("sv3d", "st3d")) and not cur["present"]:
                                cur.update(v2)
                                cur["present"] = True
                                cur["track"] = index


def scan_spherical(path):
    result = {
        "readable": False, "error": None, "tracks": 0,
        "spherical_v1": {"present": False, "track": None, "fields": {}},
        "spherical_v2": {"present": False, "sv3d": False, "st3d": False, "proj": False, "equi": False,
                         "cbmp": False, "projection": None, "stereo_mode": None, "bounds": None, "track": None},
        "is_spherical": False,
    }
    try:
        with open(path, "rb") as fh:
            fh.seek(0, 2)
            total = fh.tell()
            tops = list(iter_boxes(fh, 0, total))
            if not tops or not any(b.type in (b"ftyp", b"moov") for b in tops[:4]):
                result["error"] = "not an ISO BMFF file"
                return result
            result["readable"] = True
            for top in tops:
                if top.type == b"uuid":
                    _scan_uuid(fh, top, result, None)
                elif top.type == b"moov":
                    index = 0
                    for box in iter_boxes(fh, top.offset + top.header, top.end):
                        if box.type == b"trak":
                            _scan_trak(fh, box, index, result)
                            index += 1
                        elif box.type == b"uuid":
                            _scan_uuid(fh, box, result, None)
                    result["tracks"] = index
    except (OSError, struct.error) as exc:
        result["error"] = str(exc)
        return result
    projection = result["spherical_v2"]["projection"]
    result["is_spherical"] = bool(result["spherical_v1"]["present"] or projection or result["spherical_v2"]["sv3d"])
    return result
