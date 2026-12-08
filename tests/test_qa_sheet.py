import json

import pytest

import _av8d_common as C


def dims(tools, path):
    code, out, _ = C.run([tools["ffprobe"], "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height", "-of", "csv=p=0", path])
    assert code == 0
    w, h = out.strip().split(",")
    return int(w), int(h)


def test_sheet_times(tools, media, run_script, tmp_path):
    out = tmp_path / "sheet.jpg"
    code, text, err = run_script("qa_sheet.py", "--input", media["landscape"], "--times", "0.2,0.8,1.4,1.9",
                                 "--cols", "2", "--tile-width", "320", "--out", out, "--json")
    assert code == 0, err
    doc = json.loads(text)
    assert out.is_file()
    assert dims(tools, out)[0] == 2 * 320
    assert [f["time"] for f in doc["frames"]] == [0.2, 0.8, 1.4, 1.9]
    assert doc["rows"] == 2
    assert dims(tools, out)[1] == 2 * 180


def test_sheet_count_default_width(tools, media, run_script, tmp_path):
    out = tmp_path / "s.jpg"
    code, text, err = run_script("qa_sheet.py", "--input", media["landscape"], "--count", "6", "--cols", "3", "--out", out, "--json")
    assert code == 0, err
    doc = json.loads(text)
    assert len(doc["frames"]) == 6
    assert dims(tools, out)[0] == 3 * 480
    assert all(0 < f["time"] < 2 for f in doc["frames"])


def test_equirect_preview(tools, media, run_script, tmp_path):
    out = tmp_path / "flat.jpg"
    code, text, err = run_script("qa_sheet.py", "--input", media["equirect"], "--times", "0.2,0.6", "--cols", "2",
                                 "--tile-width", "320", "--equirect-preview", "90,0,100", "--out", out, "--json")
    assert code == 0, err
    assert dims(tools, out) == (640, 180)
    assert json.loads(text)["equirect_preview"] == [90.0, 0.0, 100.0]


def test_10bit_source(tools, media, run_script, tmp_path):
    if media["hlg10"] is None:
        pytest.skip("ffmpeg build cannot encode 10-bit H.264")
    out = tmp_path / "hdr.jpg"
    code, _, err = run_script("qa_sheet.py", "--input", media["hlg10"], "--times", "0.3", "--cols", "1", "--out", out)
    assert code == 0, err
    assert out.is_file()


def test_bad_usage(tools, media, run_script, tmp_path):
    code, _, _ = run_script("qa_sheet.py", "--input", tmp_path / "missing.mp4", "--count", "2")
    assert code == 2
    code, _, _ = run_script("qa_sheet.py", "--input", media["landscape"])
    assert code == 2
    code, _, err = run_script("qa_sheet.py", "--input", media["landscape"], "--times", "50", "--out", tmp_path / "x.jpg")
    assert code == 2 and "no frame" in err
    assert not (tmp_path / "x.jpg").exists()


def test_missing_ffmpeg(run_script, tmp_path):
    src = tmp_path / "a.mp4"
    src.write_bytes(b"x")
    code, _, err = run_script("qa_sheet.py", "--input", src, "--times", "1", "--ffmpeg", tmp_path / "ffmpeg-nope")
    assert code == 2 and "ffmpeg" in err
