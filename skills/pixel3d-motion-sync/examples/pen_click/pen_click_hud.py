"""Thai pixel HUD for the click-pen clip: python pen_click_hud.py frames_dir out_dir"""
import json, sys
from pathlib import Path
D = Path(__file__).resolve().parent
SCRIPTS_DIR = next(
    (p for p in [
        D.parent / "skills/pixel3d-motion-sync/scripts",
        D.parent / "pixel3d-motion-sync/scripts",
        D.parent.parent / "scripts",
    ] if (p / "hud_thai.py").is_file()),
    D.parent / "skills/pixel3d-motion-sync/scripts",
)
sys.path.insert(0, str(SCRIPTS_DIR))
from hud_thai import *

# (start, end, white line, orange line, orange line start) in original voice seconds
CAP = [(0, 1.85, "กดปุ่มเดิม", "ซ้ำๆ", .75), (1.87, 5.2, "ทำไมกดที หัวโผล่", "กดอีกที หัวหด?", 3.72), (5.3, 6.85, "ซูมดูกลไก", "ข้างในกัน", 6.0),
       (7.5, 11.1, "ฟันเฉียงดันแกนลง", "พร้อมบีบสปริง", 9.6), (11.4, 14.5, "พ้นปลายร่อง", "ฟันเฉียงบิดให้แกนหมุน", 12.6),
       (15.2, 16.85, "ปล่อยนิ้ว", "สปริงดันกลับ", 15.9), (16.9, 19.3, "เขี้ยวติดร่องตื้น", "หัวเลยค้าง", 18.3),
       (19.9, 21.85, "กดซ้ำ", "เขี้ยวบิดตรงร่องลึก", 20.6), (21.9, 23.2, "สปริงดีดไส้เก็บ", None, 0), (23.34, 24.75, "ไม่มีชิป", "ไม่มีเฟือง", 24.05),
       (24.85, 26.7, "ใช้แค่ฟันเฉียง", "กับร่องตื้น-ลึก", 25.6), (26.8, 28.65, "แรงกดเดิม", "กลายเป็นสองจังหวะ", 27.5),
       (28.8, 30.6, "ชิ้นส่วนน้อย", "ไม่ใช้ไฟ", 29.75), (30.65, 32.55, "ทนทาน", "แถมราคาถูก", 31.4),
       (32.64, 33.95, "กลับมาที่", "ความเร็วจริง", 33.2), (33.98, 36.55, "ไม่ถึงวินาที", "ข้างในก็สลับร่องเสร็จ", 35.05), (36.63, 37.95, "เหลือแค่เสียง", None, 0),
       (38.7, 40.9, "กลไกลูกเบี้ยว", "ของปากกาลูกลื่น", 39.5), (40.95, 45, "เปลี่ยนแรงกดธรรมดา", "ให้เป็นวิศวกรรม", 42.45)]
CH = [(6.9, 11.1, 1, "กด"), (11.1, 14.5, 2, "บิด"), (14.55, 19.3, 3, "ค้าง"), (19.39, 23.2, 4, "เก็บ")]
# (start, end, anchor, text, right side?, dy)
LAB = [(8.5, 11, "plunger", "ปุ่มกด", 0, 0), (9, 11, "fin", "แกนหมุน", 0, 50), (12.6, 14.5, "teeth", "ฟันเฉียง", 1, -110), (12.8, 14.5, "fin", "เขี้ยว", 0, 45),
       (15.9, 16.85, "ramp", "ไหลตามขอบเฉียง", 0, -120), (17.4, 19.3, "shallow", "ร่องตื้น", 1, -60), (20.9, 23.2, "deep", "ร่องลึก", 1, -60),
       (24.9, 26.6, "teeth", "ฟันเฉียง", 1, 0), (25.6, 26.6, "sleeve", "ร่องตื้น-ลึก", 0, 0)]
PARTS = [("plunger2", "ปุ่มกด", 1), ("sleeve", "ปลอกร่อง", 0), ("rotor", "แกนหมุน", 0), ("spring", "สปริง", 1), ("refill", "ไส้หมึก", 0), ("barrel", "ด้าม", 1)]
SPD = [(5.3, 1), (7.8, 1 / 32), (18.6, 1 / 32), (19.6, 1 / 8), (26.7, 1 / 8), (27, 1 / 2), (32.7, 1 / 2), (33.4, 1)]


def label(c, s, key, name, right, dy, age):
    px, py = (round(q) for q in s["pts"][key]); w = measure_text(name, font_name="chakra", px_size=16)[0]
    lx = c.width - 12 - w if right else 12; ty = max(130, min(560, py + dy)); ex = lx - 5 if right else lx + w + 5
    k = min(1, age / .25); q = (round(ex + (px - ex) * k), round(ty + (py - ty) * k))
    for col, o in ((INK, 1), (WHITE, 0)): c.draw.line([(ex, ty + o), (q[0], q[1] + o)], fill=col)
    if k == 1: c.draw.rectangle((px - 2, py - 2, px + 2, py + 2), fill=ORANGE, outline=INK)
    c.draw.rectangle((lx - 5, ty - 12, lx + w + 5, ty + 11), fill=PANEL); bx = lx + w + 4 if right else lx - 5
    c.draw.rectangle((bx, ty - 12, bx + 1, ty + 11), fill=ORANGE); txt(c, name, lx, ty - 11, outline=None)


def crossed(c, kind, x, y, age):
    d = c.draw
    if kind == "chip":
        for i in range(4):
            for a in ((x - 4, y + 8 + i * 9), (x + 44, y + 8 + i * 9)): d.rectangle((a[0], a[1], a[0] + 6, a[1] + 3), fill=GREY)
        d.rectangle((x + 2, y + 2, x + 44, y + 44), fill=(40, 60, 52), outline=WHITE); d.rectangle((x + 14, y + 14, x + 32, y + 32), fill=GREY)
    else:
        cx, cy = x + 23, y + 23
        d.polygon([(cx + (23 if i % 4 < 2 else 17) * np.cos(i * np.pi / 20), cy + (23 if i % 4 < 2 else 17) * np.sin(i * np.pi / 20)) for i in range(40)], fill=GREY, outline=WHITE)
        d.ellipse((cx - 7, cy - 7, cx + 7, cy + 7), fill=PANEL, outline=WHITE)
    if age > .2:
        for a, b in (((x - 4, y - 2), (x + 50, y + 48)), ((x + 50, y - 2), (x - 4, y + 48))): d.line([a, b], fill=INK, width=9); d.line([a, b], fill=(232, 69, 60), width=5)


def draw(src, i, s):
    c = load(src / f"frame_{i + 1:04d}.png"); v = s["v"]
    if s["pip"]:
        x, y, z = (s["pip"][k] for k in "xys"); c.draw.rectangle((x - 1, y - 1, x + z, y + z), outline=ORANGE)
        w = measure_text("ปลายปากกา", font_name="chakra", px_size=13)[0]; c.draw.rectangle((x - 1, y - 18, x + w + 8, y - 1), fill=ORANGE); txt(c, "ปลายปากกา", x + 4, y - 18, INK, 13, outline=None)
    for a, b, k, n, r, dy in LAB:
        if a <= v < b: label(c, s, k, n, r, dy, v - a)
    if 29.5 <= v < 32.6:
        for j, (k, n, r) in enumerate(PARTS):
            if v > 29.5 + .18 * j: label(c, s, k, n, r, {"sleeve": -15, "rotor": -22, "refill": 40}.get(k, 0), v - 29.5 - .18 * j)
    if 23.4 <= v < 24.75: crossed(c, "chip", 20, 190, v - 23.4)
    if 24.05 <= v < 24.75: crossed(c, "gear", 294, 190, v - 24.05)
    for a, b, l1, l2, t2 in CAP:
        if a <= v < b:
            w = max(measure_text(q, font_name="chakra", px_size=19)[0] for q in (l1, l2 or l1)) + 22; lh = measure_text("ที่", font_name="chakra", px_size=19)[1]
            x = (c.width - w) // 2; y = 52; h = lh * (2 if l2 else 1) + 6
            c.draw.rectangle((x, y, x + w, y + h), fill=PANEL); c.draw.rectangle((x, y, x + 2, y + h), fill=ORANGE)
            txt(c, l1, x + 12, y + 3, WHITE, 19, reveal=min(1, (v - a) / .45 + .1), outline=None)
            if l2 and v >= t2: txt(c, l2, x + 12, y + 3 + lh, ORANGE, 19, reveal=min(1, (v - t2) / .5 + .1), outline=None)
    for a, b, n, name in CH:
        if a <= v < b: chapter(c, n, name, 540)
    for q in CLK:
        if (v < 5 or 33 < v < 38) and q["d"] <= v: impact_word(c, "แกร๊ก!", 14, 300, (v - q["d"]) / 1.12)
    if v < 23.3 or 26.8 <= v < 28.7 or 32.64 <= v < 38:
        sp = np.interp(v, [a for a, _ in SPD], [np.log2(b) for _, b in SPD]); speed_scale(c, 2 ** sp, 580)
        dep = max(0, min(1, (1.55 - s["p"]) / 1.65)); txt(c, "ระยะกด", 12, 604, GREY, 13)
        for j in range(70):
            c.draw.rectangle((66 + j * 4, 609 + (0 if j % 10 == 0 else 2), 67 + j * 4, 619), fill=((ORANGE if j > 57 else WHITE) if j < 70 * dep else (44, 49, 58)))
    logo(c); return c.img


if __name__ == "__main__":
    src, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    S = json.loads((src / "states.json").read_text()); CLK = S[0].get("cl") or json.loads((src / "clicks.json").read_text())
    n, k = (int(q) for q in sys.argv[3:5]) if len(sys.argv) > 3 else (1, 0)  # split work: process k of n
    for i, s in enumerate(S):
        if i % n == k: draw(src, i, s).save(out / f"frame_{i + 1:04d}.png", compress_level=1)
