import array
import json
import math

import pytest

import _av8d_common as C
import spatial_meta


def pcm(tools, path, start, length):
    code, _ = 0, None
    proc = __import__("subprocess").run(
        [str(tools["ffmpeg"]), "-v", "error", "-ss", str(start), "-t", str(length), "-i", str(path), "-vn", "-ac", "1",
         "-ar", "48000", "-f", "f32le", "-"], stdout=__import__("subprocess").PIPE, stderr=__import__("subprocess").PIPE)
    assert proc.returncode == 0
    a = array.array("f")
    a.frombytes(proc.stdout[: len(proc.stdout) // 4 * 4])
    return a


def rms(a):
    return math.sqrt(sum(x * x for x in a) / max(len(a), 1))


def gray_frame(tools, path, t, size=(80, 45)):
    import subprocess
    proc = subprocess.run([str(tools["ffmpeg"]), "-v", "error", "-ss", "%.3f" % t, "-i", str(path), "-frames:v", "1",
                           "-vf", "scale=%d:%d,format=gray" % size, "-f", "rawvideo", "-"],
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.returncode == 0 and len(proc.stdout) == size[0] * size[1], proc.stderr
    return proc.stdout


def psnr(a, b):
    mse = sum((x - y) ** 2 for x, y in zip(a, b)) / len(a)
    return 99.0 if mse == 0 else 10 * math.log10(255 * 255 / mse)


def stream_info(tools, path):
    code, out, _ = C.run([tools["ffprobe"], "-v", "error", "-show_streams", "-show_format", "-of", "json", path])
    return json.loads(out)


@pytest.fixture
def noise_cue(tools, tmp_path):
    cue = tmp_path / "hit.wav"
    code, _, err = C.run([tools["ffmpeg"], "-v", "error", "-y", "-f", "lavfi", "-i", "aevalsrc=0.4*sgn(sin(2*PI*880*t)):d=0.3:s=48000", cue])
    assert code == 0, err
    (tmp_path / "cues.json").write_text(json.dumps([{"t": 1.5, "file": "hit.wav", "gain_db": 0, "fade_out": 0.1}]), encoding="utf-8")
    return tmp_path / "cues.json"


def test_post_audio_flat(tools, media, run_script, noise_cue, tmp_path):
    out = tmp_path / "mixed.mp4"
    code, text, err = run_script("post_audio.py", "--video", media["small"], "--cues", noise_cue, "--out", out, "--json")
    doc = json.loads(text)
    assert code == 0, (err, text)
    assert abs(doc["measured"]["integrated"] - -14) <= 1.0 and doc["measured"]["true_peak"] <= -1.5
    before, during = rms(pcm(tools, out, 1.15, 0.3)), rms(pcm(tools, out, 1.55, 0.2))
    assert during > before * 1.5
    info = stream_info(tools, out)
    assert [s["codec_type"] for s in info["streams"]].count("audio") == 1
    assert info["streams"][0]["codec_name"] == "h264"


def test_post_audio_reports_cue_levels_and_warns_when_quiet(tools, media, run_script, noise_cue, tmp_path):
    code, text, err = run_script("post_audio.py", "--video", media["small"], "--cues", noise_cue,
                                 "--out", tmp_path / "loud.mp4", "--json")
    doc = json.loads(text)
    assert code == 0, (err, text)
    level = doc["cue_levels"][0]
    assert level["file"] == "hit.wav" and level["t"] == 1.5
    assert -10 <= level["peak_db"] <= -6
    assert level["bed_mean_db"] is not None
    assert not [w for w in doc["warnings"] if "inaudible" in w]

    quiet = tmp_path / "quiet_cues.json"
    quiet.write_text(json.dumps([{"t": 1.5, "file": "hit.wav", "gain_db": -30}]), encoding="utf-8")
    code, text, err = run_script("post_audio.py", "--video", media["small"], "--cues", quiet,
                                 "--out", tmp_path / "quiet.mp4", "--json")
    doc = json.loads(text)
    assert code == 0, (err, text)
    assert doc["cue_levels"][0]["peak_db"] < -20
    assert any("cue 0 (hit.wav)" in w and "inaudible" in w for w in doc["warnings"])


def test_post_audio_keeps_360_metadata(tools, media, run_script, noise_cue, tmp_path):
    tagged, out = tmp_path / "pano_tagged.mp4", tmp_path / "pano_mixed.mp4"
    spatial_meta.inject(media["pano_fast"], tagged, "both")
    code, text, err = run_script("post_audio.py", "--video", tagged, "--cues", noise_cue, "--out", out, "--json")
    assert code == 0, (err, text)
    print("ffmpeg wrote v2 itself:", json.loads(text)["spatial_meta"])
    code, text, _ = run_script("spatial_meta.py", "check", out, "--require", "both", "--json")
    assert code == 0
    assert json.loads(text)["ffprobe_native"]["spherical_mapping"] is True


def test_post_audio_silent_source_and_bad_t(tools, media, run_script, tmp_path):
    (tmp_path / "hit.wav").write_bytes(media["audio"].read_bytes())
    cues = tmp_path / "cues.json"
    cues.write_text(json.dumps([{"t": 0.5, "file": "hit.wav"}]), encoding="utf-8")
    out = tmp_path / "o.mp4"
    code, text, err = run_script("post_audio.py", "--video", media["portrait"], "--cues", cues, "--out", out, "--json",
                                 "--target-lufs", "-16")
    assert json.loads(text)["had_audio"] is False
    assert code in (0, 1)
    assert [s["codec_type"] for s in stream_info(tools, out)["streams"]].count("audio") == 1
    cues.write_text(json.dumps([{"t": 99, "file": "hit.wav"}]), encoding="utf-8")
    code, _, err = run_script("post_audio.py", "--video", media["portrait"], "--cues", cues, "--out", tmp_path / "x.mp4")
    assert code == 2 and "outside the video" in err
    code, _, _ = run_script("post_audio.py", "--video", media["portrait"], "--cues", cues, "--out", media["portrait"])
    assert code == 2


def test_freeze(tools, media, run_script, tmp_path):
    out = tmp_path / "freeze.mp4"
    code, text, err = run_script("post_fx.py", "freeze", "--in", media["small"], "--out", out, "--at", "1.0", "--dur", "1.0",
                                 "--preset", "ultrafast", "--json")
    assert code == 0, (err, text)
    src_d = float(stream_info(tools, media["small"])["format"]["duration"])
    info = stream_info(tools, out)
    assert abs(float(info["format"]["duration"]) - (src_d + 1.0)) <= 0.1
    assert info["streams"][0]["width"] == 640 and info["streams"][1]["codec_type"] == "audio"
    frozen_a, frozen_b = gray_frame(tools, out, 1.2), gray_frame(tools, out, 1.8)
    moving_a, moving_b = gray_frame(tools, out, 0.2), gray_frame(tools, out, 0.8)
    assert psnr(frozen_a, frozen_b) > 40
    assert psnr(moving_a, moving_b) < 30


def test_reverse(tools, media, run_script, tmp_path):
    out = tmp_path / "rev.mp4"
    code, text, err = run_script("post_fx.py", "reverse", "--in", media["small"], "--out", out, "--start", "0.5", "--end", "2.5",
                                 "--preset", "ultrafast", "--json")
    assert code == 0, (err, text)
    src_d = float(stream_info(tools, media["small"])["format"]["duration"])
    assert abs(float(stream_info(tools, out)["format"]["duration"]) - src_d) <= 0.1
    first = gray_frame(tools, out, 0.5 + 0.02)
    assert psnr(first, gray_frame(tools, media["small"], 2.5 - 0.04 + 0.0)) > 25
    assert psnr(first, gray_frame(tools, media["small"], 0.5)) < 20
    code, _, err = run_script("post_fx.py", "reverse", "--in", media["small"], "--out", tmp_path / "bad.mp4", "--start", "2", "--end", "9")
    assert code == 2


def test_hlg_10bit_preserved(tools, media, run_script, tmp_path):
    if media["hlg10"] is None:
        pytest.skip("ffmpeg build cannot encode 10-bit H.264")
    out = tmp_path / "hlg_freeze.mp4"
    code, text, err = run_script("post_fx.py", "freeze", "--in", media["hlg10"], "--out", out, "--at", "0.4", "--dur", "0.5",
                                 "--preset", "ultrafast", "--json")
    assert code == 0, (err, text)
    v = stream_info(tools, out)["streams"][0]
    assert v["pix_fmt"] == "yuv420p10le" and v["color_transfer"] == "arib-std-b67" and v["color_primaries"] == "bt2020"


def test_hevc_10bit_uses_x265(tools, media, run_script, tmp_path):
    if media["hevc10"] is None:
        pytest.skip("ffmpeg build cannot encode 10-bit HEVC")
    out = tmp_path / "hevc_rev.mp4"
    code, text, err = run_script("post_fx.py", "reverse", "--in", media["hevc10"], "--out", out, "--start", "0.2", "--end", "0.8",
                                 "--preset", "ultrafast", "--json")
    assert code == 0, (err, text)
    v = stream_info(tools, out)["streams"][0]
    assert v["codec_name"] == "hevc" and v["pix_fmt"] == "yuv420p10le"


def test_post_fx_360_keeps_metadata(tools, media, run_script, tmp_path):
    tagged = tmp_path / "t.mp4"
    spatial_meta.inject(media["pano"], tagged, "both")
    for sub, extra in (("freeze", ["--at", "0.5", "--dur", "0.4"]), ("reverse", ["--start", "0.2", "--end", "1.0"])):
        out = tmp_path / (sub + ".mp4")
        code, text, err = run_script("post_fx.py", sub, "--in", tagged, "--out", out, "--preset", "ultrafast", *extra)
        assert code == 0, err
        code, text, _ = run_script("spatial_meta.py", "check", out, "--require", "both", "--json")
        assert code == 0
        assert json.loads(text)["ffprobe_native"]["spherical_mapping"] is True


def test_post_audio_quiet_peaky_source_reaches_target(tools, run_script, noise_cue, tmp_path):
    src = tmp_path / "quiet_peaky.mp4"
    proc = __import__("subprocess").run(
        [str(tools["ffmpeg"]), "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=320x180:r=25:d=12",
         "-f", "lavfi", "-i",
         "aevalsrc='0.02*(1+sin(2*PI*t/6))*sin(2*PI*200*t)+0.95*lt(mod(t,0.9),0.0015)':s=48000:d=12",
         "-filter_complex", "[1:a]aformat=channel_layouts=stereo[a]",
         "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac", str(src)],
        stdout=__import__("subprocess").PIPE, stderr=__import__("subprocess").PIPE)
    assert proc.returncode == 0, proc.stderr
    out = tmp_path / "loud.mp4"
    code, text, err = run_script("post_audio.py", "--video", src, "--cues", noise_cue, "--out", out, "--json")
    doc = json.loads(text)
    assert code == 0, (err, text)
    assert abs(doc["measured"]["integrated"] - -14) <= 1.0 and doc["measured"]["true_peak"] <= -1.5


def channel_levels(tools, path, start, length, channels):
    levels = []
    for ch in range(channels):
        proc = __import__("subprocess").run(
            [str(tools["ffmpeg"]), "-v", "error", "-ss", str(start), "-t", str(length), "-i", str(path), "-vn",
             "-af", "pan=mono|c0=c%d" % ch, "-ar", "48000", "-f", "f32le", "-"],
            stdout=__import__("subprocess").PIPE, stderr=__import__("subprocess").PIPE)
        assert proc.returncode == 0, proc.stderr
        a = array.array("f")
        a.frombytes(proc.stdout[: len(proc.stdout) // 4 * 4])
        levels.append(20 * math.log10(max(rms(a), 1e-9)))
    return levels


def test_post_fx_keeps_four_channel_audio(tools, run_script, tmp_path):
    src = tmp_path / "amb.mp4"
    graph = ";".join("[%d:a]volume=%gdB[s%d]" % (i + 1, -6 * i, i) for i in range(4))
    graph += ";[s0][s1][s2][s3]join=inputs=4:channel_layout=4.0[a]"
    cmd = [str(tools["ffmpeg"]), "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=320x160:r=25:d=3"]
    for f in (300, 500, 700, 900):
        cmd += ["-f", "lavfi", "-i", "sine=f=%d:d=3:r=48000" % f]
    cmd += ["-filter_complex", graph, "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "ultrafast",
            "-c:a", "aac", "-b:a", "256k", str(src)]
    proc = __import__("subprocess").run(cmd, stdout=__import__("subprocess").PIPE, stderr=__import__("subprocess").PIPE)
    assert proc.returncode == 0, proc.stderr
    ref = channel_levels(tools, src, 0.2, 0.4, 4)
    for sub, extra in (("freeze", ["--at", "1.0", "--dur", "0.4"]), ("reverse", ["--start", "1.0", "--end", "2.0"])):
        out = tmp_path / (sub + ".mp4")
        code, _, err = run_script("post_fx.py", sub, "--in", src, "--out", out, "--preset", "ultrafast", *extra)
        assert code == 0, err
        audio = [s for s in stream_info(tools, out)["streams"] if s["codec_type"] == "audio"][0]
        assert audio["channels"] == 4
        got = channel_levels(tools, out, 0.2, 0.4, 4)
        assert all(abs(g - r) <= 1.5 for g, r in zip(got, ref)), (sub, ref, got)
