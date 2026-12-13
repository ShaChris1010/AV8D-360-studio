import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _av8d_common as C
import fetch_fonts as FF

try:
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
except ImportError:
    Image = None

STYLES = ("tag", "cinema")
POSITIONS = ("bottom", "center", "top", "bl", "br", "tl", "tr")


def ease_out(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def load_font(ref, size, weight=None):
    p = Path(ref).expanduser()
    if not p.exists():
        p = FF.font_path(ref)
    f = ImageFont.truetype(str(p), size)
    if weight is not None:
        try:
            axes = f.get_variation_axes()
        except OSError:
            return f
        vals = []
        for a in axes:
            name = a.get("name", b"")
            name = name.decode() if isinstance(name, bytes) else str(name)
            vals.append(min(max(weight, a["minimum"]), a["maximum"]) if "eight" in name.lower() else a["default"])
        f.set_variation_by_axes(vals)
    return f


def missing_glyphs(font, text):
    probe = font.getmask("\U0010FFFD")
    ref = (probe.size, bytes(probe))
    bad = []
    for ch in sorted(set(text)):
        if ch.isspace():
            continue
        m = font.getmask(ch)
        if (m.size, bytes(m)) == ref:
            bad.append(ch)
    return bad


def validate(spec, duration=None):
    cards = spec.get("cards")
    if not isinstance(cards, list) or not cards:
        raise C.Av8dError("spec needs a non-empty 'cards' list")
    for i, c in enumerate(cards):
        if c.get("style") not in STYLES:
            raise C.Av8dError(f"card {i}: style must be one of {STYLES}")
        if c.get("pos", "bottom" if c["style"] == "cinema" else "bl") not in POSITIONS:
            raise C.Av8dError(f"card {i}: pos must be one of {POSITIONS}")
        t0, t1 = float(c["t0"]), float(c["t1"])
        if t1 - t0 < 1.0:
            raise C.Av8dError(f"card {i}: shorter than 1.0 s")
        if duration is not None and t1 > duration + 1e-6:
            raise C.Av8dError(f"card {i}: ends after the video ({duration:.2f} s)")
    ordered = sorted(cards, key=lambda c: float(c["t0"]))
    for a, b in zip(ordered, ordered[1:]):
        if float(b["t0"]) < float(a["t1"]):
            raise C.Av8dError(f"cards overlap at {b['t0']}")
    return ordered


class Renderer:
    def __init__(self, spec, w, h):
        self.w, self.h = w, h
        fonts = spec.get("fonts", {})
        self.zh_ref = fonts.get("zh", "noto-serif-tc")
        self.en_ref = fonts.get("en", "bebas-neue")
        self.zh_w = spec.get("zh_weight", 500)
        self.en_w = spec.get("en_weight")
        self.shadow = spec.get("shadow", 150)
        self._cache = {}

    def font(self, which, size):
        key = (which, size)
        if key not in self._cache:
            ref, wt = (self.zh_ref, self.zh_w) if which == "zh" else (self.en_ref, self.en_w)
            self._cache[key] = load_font(ref, size, wt)
        return self._cache[key]

    def check(self, cards):
        problems = []
        for c in cards:
            for which, keys in (("zh", ("zh", "sub")), ("en", ("en", "title"))):
                for k in keys:
                    if c.get(k):
                        bad = missing_glyphs(self.font(which, 40), c[k])
                        if bad:
                            problems.append(f"{k}={c[k]!r} missing {''.join(bad)} in {which} font")
        return problems

    def _text(self, d, x, y, text, f, alpha, track):
        widths = [d.textlength(ch, font=f) for ch in text]
        for ch, wd in zip(text, widths):
            d.text((x, y), ch, font=f, fill=(255, 255, 255, alpha))
            x += wd + track

    @staticmethod
    def _width(d, text, f, track):
        return sum(d.textlength(ch, font=f) for ch in text) + track * max(len(text) - 1, 0)

    def _anchor_y(self, pos, block_h):
        if pos in ("top", "tl", "tr"):
            return int(self.h * 0.10)
        if pos == "center":
            return int(self.h / 2 - block_h / 2)
        return int(self.h * 0.88 - block_h)

    def draw_cinema(self, d, c, t):
        dur = c["t1"] - c["t0"]
        local = t - c["t0"]
        a = ease_out(local / 0.8) * (1 - ease_out((local - (dur - 0.6)) / 0.6))
        alpha = int(255 * a * c.get("opacity", 0.94))
        grow = 0.55 + 0.45 * ease_out(local / dur)
        zs, es = int(self.h * c.get("zh_scale", 0.036)), int(self.h * c.get("en_scale", 0.026))
        lines = []
        if c.get("zh"):
            lines.append((c["zh"], self.font("zh", zs), zs * 0.55 * grow, zs))
        if c.get("en"):
            lines.append((c["en"], self.font("en", es), es * 0.50 * grow, es))
        gap = int(self.h * 0.018)
        block = sum(l[3] for l in lines) + gap * (len(lines) - 1)
        y = self._anchor_y(c.get("pos", "bottom"), block)
        for text, f, track, size in lines:
            wd = self._width(d, text, f, track)
            pos = c.get("pos", "bottom")
            if pos in ("bl", "tl"):
                x = self.w * 0.058
            elif pos in ("br", "tr"):
                x = self.w * 0.942 - wd
            else:
                x = self.w / 2 - wd / 2
            self._text(d, x, y, text, f, alpha, track)
            y += size + gap

    def draw_tag(self, d, c, t):
        dur = c["t1"] - c["t0"]
        local = t - c["t0"]
        out = ease_out((local - (dur - 0.4)) / 0.4)
        line_k = ease_out(local / 0.3) * (1 - out)
        text_k = ease_out((local - 0.15) / 0.45) * (1 - out)
        ts, ss = int(self.h * c.get("title_scale", 0.05)), int(self.h * c.get("sub_scale", 0.027))
        ft, fs = self.font("en", ts), self.font("zh", ss)
        gap = int(self.h * 0.012)
        block = ts + (gap + ss if c.get("sub") else 0)
        right = c.get("pos", "bl") in ("br", "tr")
        y0 = self._anchor_y(c.get("pos", "bl"), block)
        lw = max(3, int(self.h * 0.0035))
        tw = max(self._width(d, c.get("title", ""), ft, ts * 0.12), self._width(d, c.get("sub", ""), fs, ss * 0.15))
        x_line = self.w * 0.942 if right else self.w * 0.058
        d.rectangle((x_line - lw / 2, y0, x_line + lw / 2, y0 + block * line_k), fill=(255, 255, 255, int(255 * line_k)))
        shift = (1 - text_k) * self.h * 0.02
        xt = x_line - lw * 4 - tw + shift if right else x_line + lw * 4 - shift
        alpha = int(255 * text_k)
        if c.get("title"):
            self._text(d, xt, y0 - ts * 0.05, c["title"], ft, alpha, ts * 0.12)
        if c.get("sub"):
            self._text(d, xt, y0 + ts + gap, c["sub"], fs, alpha, ss * 0.15)

    def frame(self, cards, t):
        active = [c for c in cards if c["t0"] <= t < c["t1"]]
        if not active:
            return None
        top = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        d = ImageDraw.Draw(top)
        for c in active:
            (self.draw_cinema if c["style"] == "cinema" else self.draw_tag)(d, c, t)
        a = top.getchannel("A")
        sh = Image.new("RGBA", top.size, (0, 0, 0, 0))
        sh.putalpha(a.point(lambda v: v * self.shadow // 255).filter(ImageFilter.GaussianBlur(max(2, self.h // 180))))
        sh.alpha_composite(top)
        return sh


def probe(ffprobe, path):
    rc, out, err = C.run([ffprobe, "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,r_frame_rate:format=duration", "-of", "json", str(path)])
    if rc != 0:
        raise C.Av8dError("ffprobe failed: " + err.strip())
    j = json.loads(out)
    s = j["streams"][0]
    num, den = s["r_frame_rate"].split("/")
    return int(s["width"]), int(s["height"]), float(num) / float(den), float(j["format"]["duration"])


def stills(args, r, cards, w, h):
    out = Path(args.stills_dir)
    out.mkdir(parents=True, exist_ok=True)
    paths = []
    for t in [float(x) for x in args.stills.split(",")]:
        raw = subprocess.run([str(args.ffmpeg), "-v", "error", "-ss", f"{t:.3f}", "-i", str(args.input), "-frames:v", "1",
                              "-f", "rawvideo", "-pix_fmt", "rgba", "-"], capture_output=True, check=True).stdout
        base = Image.frombytes("RGBA", (w, h), raw)
        ov = r.frame(cards, t)
        if ov is not None:
            base.alpha_composite(ov)
        p = out / f"card_{t:07.2f}.jpg"
        base.convert("RGB").save(p, quality=90)
        paths.append(str(p))
    return paths


def render(args, r, cards, w, h, fps, dur):
    C.ensure_distinct(args.input, args.output)
    cmd = [str(args.ffmpeg), "-v", "error", "-y", "-i", str(args.input),
           "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-r", f"{fps}", "-i", "-",
           "-filter_complex", "[0:v][1:v]overlay=format=auto:eof_action=pass[v]",
           "-map", "[v]", "-map", "0:a?", "-c:v", "libx265", "-crf", str(args.crf), "-preset", args.preset,
           "-pix_fmt", "yuv420p", "-tag:v", "hvc1", "-c:a", "copy", "-movflags", "+faststart", str(args.output)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    blank = bytes(w * h * 4)
    n = int(round(dur * fps))
    try:
        for i in range(n):
            ov = r.frame(cards, i / fps)
            proc.stdin.write(blank if ov is None else ov.tobytes())
        proc.stdin.close()
    except BrokenPipeError:
        pass
    if proc.wait() != 0:
        raise C.Av8dError("ffmpeg failed while encoding")


def main():
    ap = argparse.ArgumentParser(description="Burn animated caption cards (tag / cinema styles) onto a video with open-source fonts.")
    ap.add_argument("--input", required=True, type=Path)
    ap.add_argument("--spec", required=True, type=Path, help="JSON: fonts{zh,en}, zh_weight, cards[{style,t0,t1,...}]")
    ap.add_argument("--output", type=Path)
    ap.add_argument("--stills", help="comma-separated times: write composited preview frames instead of encoding")
    ap.add_argument("--stills-dir", default="caption_stills")
    ap.add_argument("--crf", type=int, default=16)
    ap.add_argument("--preset", default="medium")
    C.add_tool_args(ap)
    a = ap.parse_args()
    if Image is None:
        raise C.Av8dError("Pillow is required (pip install pillow)")
    a.ffmpeg = C.find_ffmpeg(a.ffmpeg)
    a.ffprobe = C.find_ffprobe(a.ffprobe, a.ffmpeg)
    spec = json.loads(a.spec.read_text(encoding="utf-8"))
    w, h, fps, dur = probe(a.ffprobe, a.input)
    cards = validate(spec, dur)
    for c in cards:
        c["t0"], c["t1"] = float(c["t0"]), float(c["t1"])
    r = Renderer(spec, w, h)
    problems = r.check(cards)
    if problems:
        raise C.Av8dError("missing glyphs: " + "; ".join(problems))
    if a.stills:
        paths = stills(a, r, cards, w, h)
        C.emit_json({"ok": True, "stills": paths}) if a.json else print("\n".join(paths))
        return C.EXIT_OK
    if not a.output:
        raise C.Av8dError("--output is required unless --stills is given")
    render(a, r, cards, w, h, fps, dur)
    C.emit_json({"ok": True, "output": str(a.output), "cards": len(cards)}) if a.json else print(a.output)
    return C.EXIT_OK


if __name__ == "__main__":
    C.main_guard(main)
