import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

import _av8d_common as C
import caption_cards as CC
import fetch_fonts as FF

SCRIPTS = Path(FF.__file__).resolve().parent


def test_catalog_integrity():
    cat = FF.load_catalog()
    ids = {f["id"] for f in cat["fonts"]}
    for f in cat["fonts"]:
        assert f["url"].startswith("https://")
        assert re.fullmatch(r"[0-9a-f]{64}", f["sha256"])
        assert f["license"] in ("OFL-1.1", "Apache-2.0")
        assert "/main/" not in f["url"], "pin a commit, not a branch"
    for p in cat["pairs"]:
        assert p["zh"] in ids and p["en"] in ids
        zh = next(f for f in cat["fonts"] if f["id"] == p["zh"])
        assert "zh-Hant" in zh["script"]


def test_resolve_pairs_and_unknown():
    cat = FF.load_catalog()
    got = [f["id"] for f in FF.resolve(cat, ["cinematic", "bebas-neue"])]
    assert got == ["noto-serif-tc", "bebas-neue"]
    with pytest.raises(C.Av8dError):
        FF.resolve(cat, ["no-such-font"])


def test_fetch_rejects_bad_hash(tmp_path, monkeypatch):
    src = tmp_path / "src.ttf"
    src.write_bytes(b"not a font")
    entry = {"id": "x", "file": "x.ttf", "url": "https://example.invalid/x.ttf", "sha256": "0" * 64}

    class R:
        def __init__(self):
            self.fh = open(src, "rb")

        def read(self, n):
            return self.fh.read(n)

        def __enter__(self):
            return self

        def __exit__(self, *a):
            self.fh.close()

    monkeypatch.setattr(FF.urllib.request, "urlopen", lambda url, timeout: R())
    with pytest.raises(C.Av8dError, match="sha256 mismatch"):
        FF.fetch_one(entry, tmp_path)
    assert not (tmp_path / "x.ttf").exists()
    assert not (tmp_path / "x.ttf.part").exists()


def card(style="cinema", t0=1.0, t1=3.0, **kw):
    d = {"style": style, "t0": t0, "t1": t1}
    d.update(kw)
    return d


@pytest.mark.parametrize("cards,msg", [
    ([], "non-empty"),
    ([card(style="sticker")], "style"),
    ([card(t1=1.5)], "shorter"),
    ([card(), card(t0=2.5, t1=5.0)], "overlap"),
    ([card(pos="middle")], "pos"),
    ([card(t1=12.0)], "ends after"),
])
def test_validate_rejects(cards, msg):
    with pytest.raises(C.Av8dError, match=msg):
        CC.validate({"cards": cards}, duration=10.0)


def test_validate_sorts():
    out = CC.validate({"cards": [card(t0=5, t1=7), card(t0=1, t1=3)]}, duration=10)
    assert [c["t0"] for c in out] == [1, 5]


def _font_or_skip(fid):
    try:
        return FF.font_path(fid)
    except C.Av8dError:
        pytest.skip(f"font {fid} not cached (run fetch_fonts.py {fid})")


def test_missing_glyph_detected():
    latin = CC.load_font(str(_font_or_skip("bebas-neue")), 40)
    zh = CC.load_font(str(_font_or_skip("noto-serif-tc")), 40, 600)
    assert CC.missing_glyphs(latin, "到家GO") == ["到", "家"]
    assert CC.missing_glyphs(zh, "到家，記得說一聲") == []


def test_stills_and_render(tools, tmp_path):
    _font_or_skip("bebas-neue")
    _font_or_skip("noto-serif-tc")
    src = tmp_path / "in.mp4"
    subprocess.run([str(tools["ffmpeg"]), "-v", "error", "-f", "lavfi", "-i", "color=c=0x101018:s=640x360:r=30:d=4",
                    "-f", "lavfi", "-i", "sine=f=440:d=4", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(src)], check=True)
    spec = tmp_path / "s.json"
    spec.write_text(json.dumps({"cards": [card(t0=0.5, t1=2.0, zh="到家", en="HOME", pos="top"),
                                          card(style="tag", t0=2.2, t1=3.8, title="PLACE", sub="海邊")]}), encoding="utf-8")
    env_args = ["--ffmpeg", str(tools["ffmpeg"]), "--ffprobe", str(tools["ffprobe"])]
    r = subprocess.run([sys.executable, str(SCRIPTS / "caption_cards.py"), "--input", str(src), "--spec", str(spec),
                        "--stills", "0.2,1.1", "--stills-dir", str(tmp_path / "st"), "--json"] + env_args, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    from PIL import Image
    before = Image.open(tmp_path / "st" / "card_0000.20.jpg").convert("L")
    during = Image.open(tmp_path / "st" / "card_0001.10.jpg").convert("L")
    assert max(before.getextrema()) < 60
    assert max(during.crop((0, 0, 640, 120)).getextrema()) > 120
    out = tmp_path / "out.mp4"
    r = subprocess.run([sys.executable, str(SCRIPTS / "caption_cards.py"), "--input", str(src), "--spec", str(spec),
                        "--output", str(out), "--preset", "ultrafast"] + env_args, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    rc, o, _ = C.run([tools["ffprobe"], "-v", "error", "-show_entries", "stream=codec_name", "-of", "csv=p=0", str(out)])
    assert o.split() == ["hevc", "aac"]
    r = subprocess.run([sys.executable, str(SCRIPTS / "caption_cards.py"), "--input", str(src), "--spec", str(spec),
                        "--output", str(src)] + env_args, capture_output=True, text=True)
    assert r.returncode != 0 and "differ" in r.stderr
