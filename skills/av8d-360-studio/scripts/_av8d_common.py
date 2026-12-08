import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

EXIT_OK = 0
EXIT_CHECK_FAILED = 1
EXIT_USAGE = 2


class Av8dError(Exception):
    pass


def force_utf8():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def _which(name):
    found = shutil.which(name)
    return Path(found) if found else None


def _existing(value):
    if not value:
        return None
    p = Path(value).expanduser()
    return p if p.is_file() else None


def find_ffmpeg(cli_value=None, required=True):
    for candidate in (cli_value, os.environ.get("AV8D_FFMPEG")):
        if candidate:
            p = _existing(candidate)
            if p:
                return p
            raise Av8dError("ffmpeg not found at given path: %s" % candidate)
    p = _which("ffmpeg")
    if p is None and required:
        raise Av8dError("ffmpeg not found. Use --ffmpeg, set AV8D_FFMPEG, or add ffmpeg to PATH.")
    return p


def find_ffprobe(cli_value=None, ffmpeg=None, required=True):
    for candidate in (cli_value, os.environ.get("AV8D_FFPROBE")):
        if candidate:
            p = _existing(candidate)
            if p:
                return p
            raise Av8dError("ffprobe not found at given path: %s" % candidate)
    if ffmpeg:
        for name in ("ffprobe.exe", "ffprobe"):
            sibling = Path(ffmpeg).parent / name
            if sibling.is_file():
                return sibling
    p = _which("ffprobe")
    if p is None and required:
        raise Av8dError("ffprobe not found. Use --ffprobe, set AV8D_FFPROBE, put it next to ffmpeg, or add it to PATH.")
    return p


def add_tool_args(parser, ffmpeg=True, ffprobe=True):
    if ffmpeg:
        parser.add_argument("--ffmpeg", help="path to ffmpeg (else AV8D_FFMPEG, else PATH)")
    if ffprobe:
        parser.add_argument("--ffprobe", help="path to ffprobe (else AV8D_FFPROBE, next to ffmpeg, PATH)")
    parser.add_argument("--json", action="store_true", help="print a single JSON object to stdout")


def run(cmd, timeout=300):
    proc = subprocess.run([str(c) for c in cmd], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
    return proc.returncode, proc.stdout.decode("utf-8", "replace"), proc.stderr.decode("utf-8", "replace")


def tool_version_line(path):
    try:
        _, out, err = run([path, "-version"], timeout=20)
    except (OSError, subprocess.SubprocessError):
        return None
    text = out or err
    return text.splitlines()[0].strip() if text.strip() else None


def ensure_distinct(src, dst):
    src, dst = Path(src), Path(dst)
    same = src.resolve() == dst.resolve()
    if not same and dst.exists() and src.exists():
        try:
            same = os.path.samefile(src, dst)
        except OSError:
            pass
    if same:
        raise Av8dError("output must differ from input (never overwrite in place): %s" % dst)


def emit_json(obj):
    sys.stdout.write(json.dumps(obj, ensure_ascii=False, indent=2) + "\n")


def fail(message, as_json=False, code=EXIT_USAGE):
    if as_json:
        emit_json({"ok": False, "error": message})
    else:
        sys.stderr.write("error: %s\n" % message)
    return code


def main_guard(func):
    force_utf8()
    try:
        code = func()
    except Av8dError as exc:
        as_json = "--json" in sys.argv
        code = fail(str(exc), as_json)
    sys.exit(code if code is not None else EXIT_OK)
