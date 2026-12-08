import struct

import _mp4box as M


def box(btype, payload=b""):
    return struct.pack(">I4s", 8 + len(payload), btype) + payload


def fullbox(btype, payload=b""):
    return box(btype, b"\x00\x00\x00\x00" + payload)


def video_trak(entry_children=b"", trak_extra=b"", handler=b"vide"):
    hdlr = fullbox(b"hdlr", b"\x00" * 4 + handler + b"\x00" * 12)
    entry = box(b"avc1", b"\x00" * 78 + entry_children)
    stsd = fullbox(b"stsd", struct.pack(">I", 1) + entry)
    mdia = box(b"mdia", hdlr + box(b"minf", box(b"stbl", stsd)))
    return box(b"trak", mdia + trak_extra)


def write(tmp_path, *top):
    p = tmp_path / "x.mp4"
    p.write_bytes(box(b"ftyp", b"isom\x00\x00\x00\x00") + b"".join(top) + box(b"mdat", b"\x00" * 64))
    return p


def test_plain_file_not_spherical(tmp_path):
    res = M.scan_spherical(write(tmp_path, box(b"moov", video_trak())))
    assert res["readable"] and res["tracks"] == 1
    assert res["is_spherical"] is False
    assert res["spherical_v1"]["present"] is False and res["spherical_v2"]["present"] is False


def test_v2_sv3d_equi(tmp_path):
    equi = fullbox(b"equi", struct.pack(">IIII", 0, 0, 0, 0))
    sv3d = box(b"sv3d", fullbox(b"svhd", b"x\x00") + box(b"proj", fullbox(b"prhd", b"\x00" * 12) + equi))
    st3d = fullbox(b"st3d", b"\x00")
    res = M.scan_spherical(write(tmp_path, box(b"moov", video_trak(st3d + sv3d))))
    v2 = res["spherical_v2"]
    assert res["is_spherical"] and v2["present"]
    assert v2["sv3d"] and v2["st3d"] and v2["proj"] and v2["equi"]
    assert v2["projection"] == "equirectangular" and v2["stereo_mode"] == 0
    assert v2["bounds"] == {"top": 0, "bottom": 0, "left": 0, "right": 0}


def test_v1_uuid_under_trak(tmp_path):
    xml = (b'<?xml version="1.0"?><rdf:SphericalVideo xmlns:rdf="x" xmlns:GSpherical="y">'
           b"<GSpherical:Spherical>true</GSpherical:Spherical>"
           b"<GSpherical:ProjectionType>equirectangular</GSpherical:ProjectionType></rdf:SphericalVideo>")
    uuid = box(b"uuid", M.SPHERICAL_V1_UUID + xml)
    res = M.scan_spherical(write(tmp_path, box(b"moov", video_trak(trak_extra=uuid))))
    v1 = res["spherical_v1"]
    assert res["is_spherical"] and v1["present"] and v1["track"] == 0
    assert v1["fields"]["ProjectionType"] == "equirectangular"


def test_other_uuid_ignored_and_non_mp4(tmp_path):
    uuid = box(b"uuid", b"\x01" * 16 + b"<a>b</a>")
    assert M.scan_spherical(write(tmp_path, box(b"moov", video_trak(trak_extra=uuid))))["is_spherical"] is False
    junk = tmp_path / "j.bin"
    junk.write_bytes(b"\xff\xd8\xff\xe0" + b"\x00" * 100)
    res = M.scan_spherical(junk)
    assert res["readable"] is False and res["error"]


def test_truncated_file_does_not_crash(tmp_path):
    p = write(tmp_path, box(b"moov", video_trak()))
    p.write_bytes(p.read_bytes()[:60])
    M.scan_spherical(p)
