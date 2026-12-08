import os
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "av8d-360-studio" / "scripts"
sys.path.insert(0, str(SCRIPTS))

import _av8d_common as C  # noqa: E402


def _locate():
    try:
        ffmpeg = C.find_ffmpeg()
        ffprobe = C.find_ffprobe(None, ffmpeg)
        return ffmpeg, ffprobe, None
    except C.Av8dError as exc:
        return None, None, str(exc)


FFMPEG, FFPROBE, FFMPEG_ERROR = _locate()


def pytest_configure(config):
    config.addinivalue_line("markers", "slow: large synthetic file test")


def pytest_report_header(config):
    if FFMPEG_ERROR:
        return "av8d: ffmpeg tests will be skipped: %s" % FFMPEG_ERROR
    return "av8d: ffmpeg=%s ffprobe=%s" % (FFMPEG, FFPROBE)


@pytest.fixture(scope="session")
def tools():
    if FFMPEG_ERROR:
        pytest.skip("ffmpeg/ffprobe unavailable: %s" % FFMPEG_ERROR)
    return {"ffmpeg": FFMPEG, "ffprobe": FFPROBE}


@pytest.fixture(scope="session")
def script_env():
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    if FFMPEG:
        env["AV8D_FFMPEG"] = str(FFMPEG)
    if FFPROBE:
        env["AV8D_FFPROBE"] = str(FFPROBE)
    for key in ("AV8D_STUDIO_DIR", "AV8D_STUDIO_DATA_DIR"):
        env.pop(key, None)
    return env


@pytest.fixture
def run_script(script_env):
    def _run(name, *args, env=None):
        merged = dict(script_env)
        merged.update(env or {})
        proc = subprocess.run([sys.executable, str(SCRIPTS / name)] + [str(a) for a in args],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=merged)
        return proc.returncode, proc.stdout.decode("utf-8", "replace"), proc.stderr.decode("utf-8", "replace")
    return _run


@pytest.fixture(scope="session")
def media(tools, tmp_path_factory):
    root = tmp_path_factory.mktemp("media")
    ff = str(tools["ffmpeg"])

    def make(name, *args):
        out = root / name
        proc = subprocess.run([ff, "-v", "error", "-y", *map(str, args), str(out)], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if proc.returncode != 0:
            return None
        return out

    def src(spec, dur=2):
        return ["-f", "lavfi", "-i", "%s%sduration=%s" % (spec, ":" if "=" in spec else "=", dur)]

    v264 = ["-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p"]
    files = {}
    files["landscape"] = make("landscape.mp4", *src("testsrc=size=1280x720:rate=25"), *src("sine"), *v264, "-c:a", "aac", "-shortest")
    files["portrait"] = make("portrait.mp4", *src("testsrc=size=720x1280:rate=25"), *v264)
    files["square"] = make("square.mp4", *src("testsrc=size=1080x1080:rate=25"), *v264)
    files["equirect"] = make("equirect.mp4", *src("testsrc=size=2048x1024:rate=10", 1), *v264)
    files["insv"] = make("clip.insv", *src("testsrc=size=960x960:rate=10", 1), *src("testsrc2=size=960x960:rate=10", 1),
                         "-map", "0:v", "-map", "1:v", *v264, "-f", "mp4")
    files["lrv"] = make("clip.lrv", *src("testsrc=size=1024x512:rate=10", 1), *v264, "-f", "mp4")
    files["insp"] = make("shot.insp", *src("testsrc=size=1024x512:rate=1", 1), "-frames:v", "1", "-f", "image2", "-c:v", "mjpeg")
    files["photo"] = make("photo.jpg", *src("testsrc=size=640x480:rate=1", 1), "-frames:v", "1")
    files["equirect_photo"] = make("pano.jpg", *src("testsrc=size=2048x1024:rate=1", 1), "-frames:v", "1")
    files["audio"] = make("tone.wav", *src("sine"))
    files["hlg10"] = make("hlg10.mp4", *src("testsrc=size=640x360:rate=25", 1), "-vf", "format=yuv420p10le,setparams=color_primaries=bt2020:color_trc=arib-std-b67:colorspace=bt2020nc",
                          "-c:v", "libx264", "-preset", "ultrafast", "-profile:v", "high10", "-pix_fmt", "yuv420p10le")
    pano = [*src("testsrc=size=640x320:rate=25"), *src("aevalsrc=0.25*sin(2*PI*220*t)"), *v264, "-c:a", "aac", "-shortest"]
    files["pano"] = make("pano_tail.mp4", *pano)
    files["pano_fast"] = make("pano_fast.mp4", *pano, "-movflags", "+faststart")
    files["small"] = make("small.mp4", *src("testsrc=size=640x360:rate=25", 3), *src("aevalsrc=0.25*sin(2*PI*220*t)", 3), *v264, "-c:a", "aac", "-shortest")
    files["hevc10"] = make("hevc10.mp4", *src("testsrc=size=320x180:rate=25", 1), "-c:v", "libx265", "-preset", "ultrafast",
                           "-pix_fmt", "yuv420p10le", "-tag:v", "hvc1")
    missing = [k for k, v in files.items() if v is None and k not in ("hlg10", "hevc10")]
    if missing:
        pytest.skip("could not synthesize media: %s" % missing)
    return files
