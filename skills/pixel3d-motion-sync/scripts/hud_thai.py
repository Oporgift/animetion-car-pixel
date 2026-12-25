"""Pixel HUD with real 1-bit Thai text, laid over captured frames (270x480 or 360x640).
from hud_thai import *   (run with <repo-root>/.venv; needs pixel_engine/ and fonts/)
Demo: python scripts/hud_thai.py frames_dir out_dir"""
import json, os, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw


def _find_root() -> Path:
    here = Path(__file__).resolve()
    for p in here.parents:
        if (p / "pixel_engine").is_dir():
            return p
    return Path.cwd()


ROOT = _find_root()
sys.path.insert(0, str(ROOT))
from pixel_engine.canvas import PixelCanvas
from pixel_engine.font import draw_text, measure_text

WHITE, ORANGE, INK, GREY, PANEL = (244, 247, 250), (255, 152, 32), (8, 9, 12), (112, 120, 132), (14, 16, 20)
SPEEDS = ["1/32", "1/16", "1/8", "1/4", "1/2", "1X"]

_LOGO = {}


def load(path):
    c = PixelCanvas(*Image.open(path).size); c.img = Image.open(path).convert("RGB"); c.draw = ImageDraw.Draw(c.img); return c


def txt(c, s, x, y, col=WHITE, px=16, align="left", reveal=1.0, outline=INK):
    draw_text(c, s, x, y, col, align=align, reveal=reveal, outline=outline, font_name="chakra", px_size=px)


def caption(c, line1, line2, age, y=52, px=17):
    """Dark card, orange bar on the left, white line then orange line, typed out (age = seconds on screen)."""
    w = max(measure_text(s, font_name="chakra", px_size=px)[0] for s in (line1, line2 or line1)) + 20
    lh = measure_text("ที่", font_name="chakra", px_size=px)[1]; h = lh * (2 if line2 else 1) + 8; x = (c.width - w) // 2
    c.draw.rectangle((x, y, x + w, y + h), fill=PANEL); c.draw.rectangle((x, y, x + 2, y + h), fill=ORANGE)
    txt(c, line1, x + 11, y + 4, WHITE, px, reveal=min(1, age / .5), outline=None)
    if line2 and age > .5: txt(c, line2, x + 11, y + 4 + lh, ORANGE, px, reveal=min(1, (age - .5) / .5), outline=None)


def speed_scale(c, speed, y):
    """speed: 1/32..1. The marker slides, so a speed ramp is visible."""
    n = len(SPEEDS); pos = max(0, min(n - 1, 5 + np.log2(max(speed, 1e-6)))); step = (c.width - 40) / (n - 1); on = round(pos)
    c.draw.line((12, y + 14, c.width - 12, y + 14), fill=GREY)
    for i, s in enumerate(SPEEDS):
        x = round(20 + i * step); c.draw.line((x, y + 12, x, y + 16), fill=GREY)
        draw_text(c, s, x, y, (ORANGE if i == n - 1 else WHITE) if i == on else GREY, align="center", outline=INK)
    x = round(20 + pos * step); c.draw.rectangle((x - 18, y + 13, x + 18, y + 15), fill=ORANGE if on == n - 1 else WHITE)


def rpm_bar(c, rpm, top, y, redline=.82):
    draw_text(c, f"{round(rpm):,}", 12, y + 3, WHITE, outline=INK); draw_text(c, "RPM", 46, y + 3, GREY, outline=INK)
    n = (c.width - 84) // 4
    for i in range(n):
        on = i < n * rpm / top; col = (ORANGE if i > n * redline else WHITE) if on else (44, 49, 58)
        c.draw.rectangle((70 + i * 4, y + (0 if i % 10 == 0 else 2), 71 + i * 4, y + 12), fill=col)


def chapter(c, number, name, y):
    w = measure_text(name, font_name="chakra", px_size=16)[0]; x = c.width - w - 42
    c.draw.rectangle((x, y, c.width - 4, y + 25), fill=PANEL); c.draw.rectangle((x, y, x + 25, y + 25), fill=ORANGE)
    draw_text(c, str(number), x + 8, y + 6, INK, scale=2); txt(c, name, x + 31, y + 2)


def impact_word(c, word, x, y, age):
    """Big sound word: pops 2 px up, gone after 0.45 s."""
    if 0 <= age < .45: txt(c, word, x, y - (2 if age < .1 else 0), ORANGE, 34)


def logo(c, size=44, margin=8):
    """Channel logo (round badge), top right. Uses CHANNEL_LOGO env var or any *logo*.(jpg|jpeg|png) in ROOT; skips cleanly if absent."""
    env_logo = os.environ.get("CHANNEL_LOGO")
    f = Path(env_logo) if env_logo and Path(env_logo).is_file() else next(
        (p for p in sorted(ROOT.iterdir()) if "logo" in p.name.lower() and p.suffix.lower() in (".jpg", ".jpeg", ".png")),
        None,
    )
    if f is None:
        return
    if f not in _LOGO:
        im = Image.open(f).convert("RGB"); w, h = im.size; r = round(min(w, h) * .4)  # the badge circle fills 80% of the square
        _LOGO[f] = im.crop((w // 2 - r, h // 2 - r, w // 2 + r, h // 2 + r))
    m = Image.new("L", (size, size), 0); ImageDraw.Draw(m).ellipse((0, 0, size - 1, size - 1), fill=255)
    c.img.paste(_LOGO[f].resize((size, size), Image.BOX), (c.width - size - margin, margin), m)


if __name__ == "__main__":
    src, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    S = json.loads((src / "states.json").read_text())
    NAMES = [("ดูด", "ไอดีไหลเข้า"), ("อัด", "บีบให้แน่น"), ("ระเบิด", "ดันลูกสูบลง"), ("คาย", "ไล่ไอเสียออก")]
    for i, s in enumerate(S):
        c = load(src / f"frame_{i + 1:04d}.png"); t = s["t"]; logo(c)
        if t < 2.2: caption(c, "เหล็กทั้งก้อน", "ขยับได้ยังไง?", t)
        elif t < 11.34:
            caption(c, *NAMES[s["stroke"]], (s["cycle"] % 180) / 360 / s["rate"]); chapter(c, s["stroke"] + 1, NAMES[s["stroke"]][0], 536)
        else: caption(c, "เร่งเต็มที่!", None, t - 11.34)
        if s["stroke"] == 2: impact_word(c, "ปัง!", 14, 225, (s["cycle"] - 360) / 360 / s["rate"])
        speed_scale(c, s["rate"] / 3.5, 575); rpm_bar(c, 6000 * s["rate"] / 3.5, 7000, 600)
        c.img.save(out / f"frame_{i + 1:04d}.png")
