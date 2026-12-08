import json
import subprocess

import pytest


@pytest.fixture(scope="module")
def clip(tools, tmp_path_factory):
    out = tmp_path_factory.mktemp("angle") / "fixed.mp4"
    cmd = [str(tools["ffmpeg"]), "-v", "error", "-y",
           "-f", "lavfi", "-i", "testsrc=size=320x180:rate=25:duration=14",
           "-f", "lavfi", "-i", "sine=frequency=440:duration=14",
           "-af", "volume='if(between(t,5,5.6)+between(t,10,10.6),0,1)':eval=frame",
           "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", str(out)]
    if subprocess.run(cmd).returncode != 0:
        pytest.skip("could not synthesize clip")
    return out


def test_help(run_script):
    for name in ("angle_cut.py", "angle_merge.py"):
        code, out, _ = run_script(name, "--help")
        assert code == 0 and "usage" in out


def test_suggest_cut_merge(run_script, clip, tools, tmp_path):
    code, out, err = run_script("angle_cut.py", "suggest", clip, "--json")
    assert code == 0, err
    plan = json.loads(out)
    assert plan["cuts"]
    assert all(4.0 <= s["end"] - s["start"] <= 6.6 for s in plan["segments"][:-1])
    seg_dir = tmp_path / "segs"
    code, out, err = run_script("angle_cut.py", "cut", clip, seg_dir, ",".join(str(c) for c in plan["cuts"]), "--json")
    assert code == 0, err
    table = json.loads((seg_dir / "segments.json").read_text(encoding="utf-8"))
    assert len(table["segments"]) == len(plan["cuts"]) + 1
    first = table["segments"][0]
    table["segments"][0]["generated"] = first["file"]
    (seg_dir / "segments.json").write_text(json.dumps(table), encoding="utf-8")
    merged = tmp_path / "merged.mp4"
    code, out, err = run_script("angle_merge.py", seg_dir / "segments.json", merged, "--json")
    assert code == 0, err
    assert merged.is_file() and merged.with_name("merged_check.jpg").is_file()
    probe = subprocess.run([str(tools["ffprobe"]), "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(merged)],
                           stdout=subprocess.PIPE).stdout.decode().strip()
    assert abs(float(probe) - 14.0) < 0.3


def test_merge_rejects_same_output(run_script, clip, tmp_path):
    seg_dir = tmp_path / "s"
    code, _, err = run_script("angle_cut.py", "cut", clip, seg_dir, "7")
    assert code == 0, err
    code, _, err = run_script("angle_merge.py", seg_dir / "segments.json", clip)
    assert code != 0
