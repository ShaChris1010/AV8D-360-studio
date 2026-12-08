import json
import tracemalloc

import pytest

import _av8d_common as C
import _mp4box
import spatial_meta


def framemd5(tools, path, stream):
    code, out, err = C.run([tools["ffmpeg"], "-v", "error", "-i", path, "-map", stream, "-f", "framemd5", "-"])
    assert code == 0, err
    return [l for l in out.splitlines() if l and not l.startswith("#")]


def native_projection(tools, path):
    code, out, _ = C.run([tools["ffprobe"], "-v", "error", "-select_streams", "v:0", "-show_streams",
                          "-of", "json", path])
    data = json.loads(out)
    for sd in data["streams"][0].get("side_data_list", []):
        if sd.get("side_data_type") == "Spherical Mapping":
            return sd.get("projection")
    return None


@pytest.mark.parametrize("layout", ["pano", "pano_fast"])
def test_inject_both_roundtrip(tools, media, run_script, tmp_path, layout):
    src, out = media[layout], tmp_path / "out.mp4"
    top = [b.type for b in _mp4box.iter_boxes(open(src, "rb"), 0, src.stat().st_size)]
    assert (top.index(b"moov") < top.index(b"mdat")) == (layout == "pano_fast")
    code, text, err = run_script("spatial_meta.py", "inject", src, "--out", out, "--json")
    assert code == 0, err
    assert json.loads(text)["chunk_offsets_shifted"] is (layout == "pano_fast")
    code, text, _ = run_script("spatial_meta.py", "check", out, "--require", "both", "--json")
    assert code == 0
    doc = json.loads(text)
    assert doc["ffprobe_native"]["spherical_mapping"] and doc["ffprobe_native"]["projection"] == "equirectangular"
    assert native_projection(tools, out) == "equirectangular"
    proc_code, _, proc_err = C.run([tools["ffmpeg"], "-v", "error", "-i", out, "-f", "null", "-"])
    assert proc_code == 0 and proc_err.strip() == ""
    for stream in ("0:v", "0:a"):
        assert framemd5(tools, src, stream) == framemd5(tools, out, stream)


def test_inject_modes_and_reinject(tools, media, run_script, tmp_path):
    v1, v2, both = tmp_path / "v1.mp4", tmp_path / "v2.mp4", tmp_path / "both.mp4"
    assert run_script("spatial_meta.py", "inject", media["pano"], "--out", v1, "--mode", "v1")[0] == 0
    assert run_script("spatial_meta.py", "inject", media["pano"], "--out", v2, "--mode", "v2", "--stereo", "top-bottom")[0] == 0
    assert run_script("spatial_meta.py", "check", v1, "--require", "v1")[0] == 0
    assert run_script("spatial_meta.py", "check", v1, "--require", "v2")[0] == 1
    assert run_script("spatial_meta.py", "check", v2, "--require", "v2")[0] == 0
    assert run_script("spatial_meta.py", "check", v2, "--require", "both")[0] == 1
    assert _mp4box.scan_spherical(v2)["spherical_v2"]["stereo_mode"] == 1
    assert native_projection(tools, v2) == "equirectangular"
    assert run_script("spatial_meta.py", "inject", v1, "--out", both)[0] == 0
    assert run_script("spatial_meta.py", "inject", both, "--out", tmp_path / "again.mp4")[0] == 0
    data = (tmp_path / "again.mp4").read_bytes()
    assert data.count(_mp4box.SPHERICAL_V1_UUID) == 1
    assert data.count(b"sv3d") == 1 and data.count(b"st3d") == 1


def test_flat_video_negative_control(tools, media, run_script):
    code, text, _ = run_script("spatial_meta.py", "check", media["landscape"], "--json")
    assert code == 1
    assert json.loads(text)["ffprobe_native"]["spherical_mapping"] is False
    assert native_projection(tools, media["landscape"]) is None


def test_inject_refuses_in_place(media, run_script, tmp_path):
    copy = tmp_path / "c.mp4"
    copy.write_bytes(media["pano"].read_bytes())
    code, _, err = run_script("spatial_meta.py", "inject", copy, "--out", copy)
    assert code == 2 and "differ" in err
    assert copy.read_bytes() == media["pano"].read_bytes()


def test_ensure_like(tools, media, tmp_path):
    tagged, bare = tmp_path / "tagged.mp4", tmp_path / "bare.mp4"
    spatial_meta.inject(media["pano_fast"], tagged, "both")
    bare.write_bytes(media["pano"].read_bytes())
    res = spatial_meta.ensure_like(tagged, bare)
    assert res["changed"] and res["missing"] == ["v1", "v2"]
    assert spatial_meta.check(bare, tools["ffprobe"], "both")["ok"]
    assert spatial_meta.ensure_like(tagged, bare)["changed"] is False
    assert spatial_meta.ensure_like(media["landscape"], bare)["changed"] is False
    assert framemd5(tools, media["pano"], "0:v") == framemd5(tools, bare, "0:v")


@pytest.mark.slow
def test_inject_large_file_streams(tools, tmp_path):
    big = tmp_path / "big.mp4"
    code, _, err = C.run([tools["ffmpeg"], "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=size=1280x720:rate=25:duration=1.6",
                          "-vf", "noise=alls=100:allf=t", "-c:v", "libx264", "-qp", "0", "-preset", "ultrafast",
                          "-movflags", "+faststart", big], timeout=600)
    assert code == 0, err
    if big.stat().st_size < 50 * 1024 * 1024:
        pytest.skip("synthetic file only %d MB" % (big.stat().st_size // 2**20))
    out = tmp_path / "big_out.mp4"
    tracemalloc.start()
    spatial_meta.inject(big, out, "both")
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    assert peak < 32 * 1024 * 1024
    assert out.stat().st_size > big.stat().st_size
    assert framemd5(tools, big, "0:v") == framemd5(tools, out, "0:v")
