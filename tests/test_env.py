import json

import pytest


@pytest.fixture
def fake_studio(tmp_path):
    app = tmp_path / "app"
    (app / "translations").mkdir(parents=True)
    (app / "translations" / "en-US.json").write_text("{}", encoding="utf-8")
    (app / "Insta360 Studio.exe").write_bytes(b"")
    data = tmp_path / "data"
    data.mkdir()
    (data / "startup.ini").write_text(
        "[General]\nversion=9.9.9\nlang=zh_TW\nsecret=should_not_print\ntoken=should_not_print\n", encoding="utf-8")
    (data / "account_cache.db").write_text("should_not_print", encoding="utf-8")
    return app, data


def test_env_reads_only_version_and_lang(run_script, fake_studio):
    app, data = fake_studio
    env = {"AV8D_STUDIO_DIR": str(app), "AV8D_STUDIO_DATA_DIR": str(data)}
    code, out, err = run_script("av8d_env.py", "--json", env=env)
    assert code == 0, err
    info = json.loads(out)["studio"]
    assert info["found"] is True
    assert info["version"] == "9.9.9"
    assert info["ui_lang"] == "zh_TW"
    assert info["translations_dir"].endswith("translations")
    assert "should_not_print" not in out + err
    code, out, err = run_script("av8d_env.py", env=env)
    assert code == 0
    assert "should_not_print" not in out + err
    assert "9.9.9" in out


def test_env_not_found_reports_candidates(run_script, tmp_path):
    env = {"AV8D_STUDIO_DIR": str(tmp_path / "nope"), "AV8D_STUDIO_DATA_DIR": str(tmp_path / "nodata")}
    code, out, _ = run_script("av8d_env.py", "--json", env=env)
    assert code == 1
    info = json.loads(out)["studio"]
    assert info["found"] is False
    assert info["candidates_tried"]


def test_env_reports_keys(run_script, fake_studio):
    app, data = fake_studio
    code, out, _ = run_script("av8d_env.py", "--json", env={"AV8D_STUDIO_DIR": str(app), "AV8D_STUDIO_DATA_DIR": str(data)})
    doc = json.loads(out)
    assert {"os", "studio", "ffmpeg", "ffprobe"} <= set(doc)
    assert {"found", "app_path", "exe", "version", "ui_lang", "translations_dir", "data_dir", "candidates_tried"} <= set(doc["studio"])
    assert {"path", "version"} <= set(doc["ffmpeg"])


def test_help_runs(run_script):
    for name in ("av8d_env.py", "studio_labels.py", "probe_media.py", "qa_sheet.py"):
        code, out, _ = run_script(name, "--help")
        assert code == 0 and "usage" in out.lower()
