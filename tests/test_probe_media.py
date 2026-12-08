import json

import pytest


@pytest.fixture
def probe(run_script):
    def _probe(path):
        code, out, err = run_script("probe_media.py", path, "--json")
        assert code == 0, err + out
        return json.loads(out)["files"][0]
    return _probe


def test_flat_landscape(media, probe):
    rec = probe(media["landscape"])
    assert rec["category"] == "flat_video"
    assert (rec["orientation"], rec["aspect"]) == ("landscape", "16:9")
    v = rec["video"][0]
    assert (v["width"], v["height"], v["fps"], v["bit_depth"]) == (1280, 720, 25.0, 8)
    assert rec["audio"]["tracks"] == 1
    assert rec["spherical"]["ffprobe_side_data"] is False
    assert rec["spherical"]["mp4box"]["is_spherical"] is False
    assert rec["spherical"]["tagged"] is False
    assert 1.5 < rec["duration"] < 2.6


def test_portrait_and_square(media, probe):
    rec = probe(media["portrait"])
    assert (rec["category"], rec["orientation"], rec["aspect"]) == ("flat_video", "portrait", "9:16")
    assert rec["audio"]["tracks"] == 0
    rec = probe(media["square"])
    assert (rec["category"], rec["orientation"], rec["aspect"]) == ("flat_video", "square", "1:1")


def test_untagged_equirect_is_suspect(media, probe):
    rec = probe(media["equirect"])
    assert rec["category"] == "equirect_360_untagged"
    assert rec["suspect"] is True
    assert rec["spherical"]["tagged"] is False


def test_insv_lrv_insp(media, probe):
    rec = probe(media["insv"])
    assert rec["category"] == "insv_dual_fisheye"
    assert len(rec["video"]) == 2
    assert probe(media["lrv"])["category"] == "lrv_proxy"
    assert probe(media["insp"])["category"] == "insp_photo"


def test_photos_and_audio(media, probe):
    assert probe(media["photo"])["category"] == "photo"
    rec = probe(media["equirect_photo"])
    assert rec["category"] == "equirect_photo_suspect" and rec["suspect"] is True
    rec = probe(media["audio"])
    assert rec["category"] == "audio" and rec["audio"]["tracks"] == 1


def test_hlg_10bit(media, probe):
    if media["hlg10"] is None:
        pytest.skip("ffmpeg build cannot encode 10-bit H.264")
    v = probe(media["hlg10"])["video"][0]
    assert v["bit_depth"] == 10
    assert v["pix_fmt"] == "yuv420p10le"
    assert v["color_transfer"] == "arib-std-b67" and v["hdr"] == "HLG"


def test_missing_file_is_usage_error(tools, run_script, tmp_path):
    code, _, _ = run_script("probe_media.py", tmp_path / "nope.mp4", "--json")
    assert code == 2


def test_garbage_file_is_unknown_exit1(tools, run_script, tmp_path):
    bad = tmp_path / "bad.mp4"
    bad.write_bytes(b"not a video at all")
    code, out, _ = run_script("probe_media.py", bad, "--json")
    assert code == 1
    assert json.loads(out)["files"][0]["category"] == "unknown"


def test_tagged_equirect_reports_spherical_true(media, probe, run_script, tmp_path):
    out = tmp_path / "tagged.mp4"
    code, _, err = run_script("spatial_meta.py", "inject", media["pano"], "--out", out)
    assert code == 0, err
    rec = probe(out)
    assert rec["category"] == "equirect_360_tagged"
    sph = rec["spherical"]
    assert sph["tagged"] and sph["ffprobe_side_data"] and sph["mp4box"]["is_spherical"]
    assert sph["ffprobe_projection"] == "equirectangular"
