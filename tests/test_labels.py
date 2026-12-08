import json

import pytest

DATA = {
    "en-US": {"Export.MotionBlur": "Enable <b>Motion Blur</b>", "Export.Bitrate": "Bitrate"},
    "zh-TW": {"Export.MotionBlur": "啟用動態模糊", "Export.Bitrate": "位元率"},
    "zh-CN": {"Export.MotionBlur": "启用运动模糊", "Export.Bitrate": "码率"},
}


@pytest.fixture
def tdir(tmp_path):
    for lang, table in DATA.items():
        (tmp_path / (lang + ".json")).write_text(json.dumps(table, ensure_ascii=False), encoding="utf-8")
    return tmp_path


def test_key_lookup_all_langs(run_script, tdir):
    code, out, err = run_script("studio_labels.py", "--key", "Export.MotionBlur", "--translations-dir", tdir, "--json")
    assert code == 0, err
    entry = json.loads(out)["results"][0]
    assert entry["labels"]["zh-TW"]["text"] == "啟用動態模糊"
    assert entry["labels"]["zh-CN"]["text"] == "启用运动模糊"
    assert entry["labels"]["en-US"]["text"] == "Enable Motion Blur"
    assert entry["labels"]["en-US"]["raw"] == "Enable <b>Motion Blur</b>"


def test_find_case_insensitive(run_script, tdir):
    code, out, _ = run_script("studio_labels.py", "--find", "motion blur", "--translations-dir", tdir)
    assert code == 0
    assert "Export.MotionBlur" in out and "啟用動態模糊" in out and "启用运动模糊" in out


def test_find_in_other_language(run_script, tdir):
    code, out, _ = run_script("studio_labels.py", "--find", "码率", "--lang", "zh-CN", "--translations-dir", tdir, "--json")
    assert code == 0
    results = json.loads(out)["results"]
    assert [r["key"] for r in results] == ["Export.Bitrate"]
    assert results[0]["labels"]["en-US"]["text"] == "Bitrate"


def test_find_limit_and_no_match(run_script, tdir):
    code, out, _ = run_script("studio_labels.py", "--find", "e", "--limit", "1", "--translations-dir", tdir, "--json")
    doc = json.loads(out)
    assert len(doc["results"]) == 1 and doc["total_matches"] == 2
    code, _, _ = run_script("studio_labels.py", "--find", "zzzz", "--translations-dir", tdir)
    assert code == 1


def test_missing_dir_is_usage_error(run_script, tmp_path):
    code, _, err = run_script("studio_labels.py", "--key", "x", "--translations-dir", tmp_path / "none")
    assert code == 2 and "not found" in err
