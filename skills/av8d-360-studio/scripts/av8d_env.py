import argparse
import glob
import os
import plistlib
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _av8d_common as C

EXE_NAME = "Insta360 Studio.exe"
APP_NAME = "Insta360 Studio"
WIN_COMMON = [
    r"C:\Program Files\Insta360 Studio",
    r"C:\Program Files\Insta360 Studio\Insta360 Studio",
    r"C:\Program Files (x86)\Insta360 Studio",
    r"C:\Program Files (x86)\Insta360 Studio\Insta360 Studio",
]


def read_startup_ini(path):
    result = {"version": None, "lang": None}
    try:
        with open(path, "r", encoding="utf-8-sig", errors="replace") as fh:
            for line in fh:
                key, sep, value = line.partition("=")
                key = key.strip().lower()
                if sep and key in result and result[key] is None:
                    result[key] = value.strip()
    except OSError:
        pass
    return result


def _windows_registry_dirs(tried):
    found = []
    try:
        import winreg
    except ImportError:
        return found
    roots = [
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall", 0),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall", 0),
        (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall", 0),
    ]
    for hive, subkey, _ in roots:
        try:
            base = winreg.OpenKey(hive, subkey)
        except OSError:
            continue
        with base:
            index = 0
            while True:
                try:
                    name = winreg.EnumKey(base, index)
                except OSError:
                    break
                index += 1
                try:
                    with winreg.OpenKey(base, name) as key:
                        display = winreg.QueryValueEx(key, "DisplayName")[0]
                        if "insta360 studio" not in str(display).lower():
                            continue
                        entry = {"version": None, "location": None, "icon": None}
                        for field, out in (("DisplayVersion", "version"), ("InstallLocation", "location"), ("DisplayIcon", "icon")):
                            try:
                                entry[out] = str(winreg.QueryValueEx(key, field)[0])
                            except OSError:
                                pass
                        found.append(entry)
                except OSError:
                    continue
    for entry in found:
        if entry["location"]:
            tried.append(entry["location"])
        if entry["icon"]:
            tried.append(entry["icon"])
    return found


def _windows_data_dir_candidates():
    local = os.environ.get("LOCALAPPDATA")
    return [Path(local) / "Insta360" / APP_NAME] if local else []


def _mac_apps(tried):
    patterns = ["/Applications/Insta360 Studio*.app", str(Path.home() / "Applications" / "Insta360 Studio*.app")]
    apps = []
    for pattern in patterns:
        tried.append(pattern)
        apps.extend(Path(p) for p in sorted(glob.glob(pattern)))
    if not apps and shutil.which("mdfind"):
        query = "kMDItemCFBundleIdentifier == 'com.insta360.studio'"
        tried.append("mdfind " + query)
        code, out, _ = C.run(["mdfind", query], timeout=20)
        if code == 0:
            apps.extend(Path(line.strip()) for line in out.splitlines() if line.strip().endswith(".app"))
    return apps


def _mac_data_dir_candidates():
    home = Path.home()
    return [
        home / "Library" / "Application Support" / "Insta360" / APP_NAME,
        home / "Library" / "Preferences" / "Insta360" / APP_NAME,
    ]


def _find_translations(root, tried, is_mac):
    if is_mac:
        pattern = str(root / "**" / "translations" / "en-US.json")
        tried.append(pattern)
        hits = sorted(glob.glob(pattern, recursive=True))
        return Path(hits[0]).parent if hits else None
    cand = root / "translations"
    tried.append(str(cand))
    return cand if (cand / "en-US.json").is_file() else None


def detect_studio(studio_dir=None, data_dir=None, system=None):
    system = system or sys.platform
    is_win = system.startswith("win")
    is_mac = system == "darwin"
    tried = []
    info = {
        "found": False, "app_path": None, "exe": None, "version": None, "ui_lang": None,
        "translations_dir": None, "data_dir": None, "candidates_tried": tried,
    }
    studio_dir = studio_dir or os.environ.get("AV8D_STUDIO_DIR")
    data_dir = data_dir or os.environ.get("AV8D_STUDIO_DATA_DIR")
    app_roots = []
    reg_version = None

    if studio_dir:
        tried.append(str(studio_dir))
        if Path(studio_dir).is_dir():
            app_roots.append(Path(studio_dir))
    elif is_win:
        for entry in _windows_registry_dirs(tried):
            reg_version = reg_version or entry["version"]
            for raw in (entry["location"], entry["icon"]):
                if not raw:
                    continue
                p = Path(raw.strip('"').split(",")[0])
                d = p if p.suffix == "" else p.parent
                if d.is_dir() and d not in app_roots:
                    app_roots.append(d)
        for raw in WIN_COMMON:
            tried.append(raw)
            if Path(raw).is_dir():
                app_roots.append(Path(raw))
    elif is_mac:
        app_roots.extend(_mac_apps(tried))

    for root in app_roots:
        if root.suffix.lower() != ".app":
            exe = root / EXE_NAME
            tr = _find_translations(root, tried, False)
            if exe.is_file() or tr:
                info["found"] = True
                info["app_path"] = str(root)
                info["exe"] = str(exe) if exe.is_file() else None
                info["translations_dir"] = str(tr) if tr else None
                break
        else:
            tr = _find_translations(root, tried, True)
            info["found"] = True
            info["app_path"] = str(root)
            info["translations_dir"] = str(tr) if tr else None
            plist = root / "Contents" / "Info.plist"
            try:
                with open(plist, "rb") as fh:
                    info["version"] = plistlib.load(fh).get("CFBundleShortVersionString")
            except (OSError, ValueError, plistlib.InvalidFileException):
                pass
            break

    if data_dir:
        tried.append(str(data_dir))
        data_candidates = [Path(data_dir)]
    elif is_win:
        data_candidates = _windows_data_dir_candidates()
    elif is_mac:
        data_candidates = _mac_data_dir_candidates()
    else:
        data_candidates = []
    for cand in data_candidates:
        ini = cand / "startup.ini"
        tried.append(str(ini))
        if ini.is_file():
            values = read_startup_ini(ini)
            info["data_dir"] = str(cand)
            info["ui_lang"] = values["lang"]
            if values["version"]:
                info["version"] = values["version"]
            break
    if not info["version"] and reg_version:
        info["version"] = reg_version
    return info


def main():
    ap = argparse.ArgumentParser(description="Detect OS, Insta360 Studio install and ffmpeg/ffprobe.")
    ap.add_argument("--studio-dir", help="Studio program folder (else AV8D_STUDIO_DIR)")
    C.add_tool_args(ap)
    args = ap.parse_args()

    try:
        ffmpeg = C.find_ffmpeg(args.ffmpeg, required=False)
    except C.Av8dError:
        ffmpeg = None
    try:
        ffprobe = C.find_ffprobe(args.ffprobe, ffmpeg, required=False)
    except C.Av8dError:
        ffprobe = None
    result = {
        "os": sys.platform,
        "studio": detect_studio(args.studio_dir),
        "ffmpeg": {"path": str(ffmpeg) if ffmpeg else None, "version": C.tool_version_line(ffmpeg) if ffmpeg else None},
        "ffprobe": {"path": str(ffprobe) if ffprobe else None},
    }
    if args.json:
        C.emit_json(result)
    else:
        s = result["studio"]
        print("os: %s" % result["os"])
        print("studio found: %s" % s["found"])
        for k in ("app_path", "exe", "version", "ui_lang", "translations_dir", "data_dir"):
            print("  %s: %s" % (k, s[k]))
        if not s["found"]:
            print("  candidates tried:")
            for c in s["candidates_tried"]:
                print("    %s" % c)
        print("ffmpeg: %s | %s" % (result["ffmpeg"]["path"], result["ffmpeg"]["version"]))
        print("ffprobe: %s" % result["ffprobe"]["path"])
    return C.EXIT_OK if result["studio"]["found"] else C.EXIT_CHECK_FAILED


if __name__ == "__main__":
    C.main_guard(main)
