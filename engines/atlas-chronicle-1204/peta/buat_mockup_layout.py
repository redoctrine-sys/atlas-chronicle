#!/usr/bin/env python3
"""Mockup layout layar baru pilot 1204 — v4 (panel 3/4 frame peta).
Keputusan Skipper 2026-12-08: rel 160 px; jalur subtitle 3/4 area peta;
panel pop-up rasio = frame peta, skala 3/4 frame peta (840x459 di area
peta 1120x612).
Dasar: crop frame v4 t=85 (tanpa timeline kiri & subtitle bawah).
Layout: peta MAP_W x 612 + rel timeline kanan penuh + jalur subtitle bawah
+ panel CK tengah area peta.
Keluaran: ~/workspace/produksi-1204/referensi/mockup-layout-baru-v4.png
"""
from PIL import Image, ImageDraw, ImageFont
import math, os

BASE = os.path.expanduser("~/workspace/produksi-1204/peta")
REF = os.path.expanduser("~/workspace/produksi-1204/referensi")
F = "/usr/share/fonts/truetype/dejavu/"

RAIL_W = 160
MAP_W = 1280 - RAIL_W          # 1120
MAP_H = 612
SUB_Y = 612
W, H = 1280, 720
RX = MAP_W                     # x awal rel timeline = 1120

def font(name, size):
    return ImageFont.truetype(F + name, size)

SANS = "DejaVuSans.ttf"
SANS_B = "DejaVuSans-Bold.ttf"
SERIF = "DejaVuSerif.ttf"
SERIF_B = "DejaVuSerif-Bold.ttf"

PARCH = (233, 222, 196)
PARCH_CARD = (246, 239, 222)
INK = (42, 32, 20)
TERRA = (178, 74, 32)
DARK = (24, 24, 24)
GOLD = (212, 160, 60)

# ---- dasar peta: crop x440-1280, y0-612 dari frame t=85, skala ke MAP_W x MAP_H ----
frame = Image.open(os.path.join(BASE, "layout-t85.jpg")).convert("RGB")
crop = frame.crop((440, 0, 1280, 612))            # 840x612
scale = MAP_W / 840
crop = crop.resize((MAP_W, int(612 * scale)), Image.LANCZOS)
voff = (crop.height - MAP_H) // 2
crop = crop.crop((0, voff, MAP_W, voff + MAP_H))

canvas = Image.new("RGB", (W, H), PARCH)
canvas.paste(crop, (0, 0))
d = ImageDraw.Draw(canvas)

# posisi marker Konstantinopel di area peta (sumber kira-kira x630,y250 frame penuh)
star_x = int((630 - 440) * scale)
star_y = int(250 * scale - voff)

# ---- rel timeline kanan ramping: x RX-1280, y0-720, menempel tepi ----
d.rectangle([RX, 0, 1280, 720], fill=PARCH)
d.line([RX, 0, RX, 720], fill=(120, 90, 50), width=3)
d.text((RX + 16, 12), "THE WORLD", font=font(SANS_B, 15), fill=INK)
d.text((RX + 16, 30), "1198–1210", font=font(SANS, 12), fill=(74, 60, 44))
d.line([RX + 16, 50, 1264, 50], fill=(120, 90, 50), width=1)

# spine tahun
d.line([RX + 20, 56, RX + 20, 690], fill=(120, 90, 50), width=2)

rows = [
    ("1198", "Innocent III elected", False),
    ("1200", "Treaty of Le Goulet", False),
    ("1201", "Riga founded", False),
    ("1202", "Syria earthquake", False),
    ("1202", "Liber Abaci", False),
    ("1202", "John loses Normandy", False),
    ("1203", "Temujin beats Kerait", False),
    ("6 Mar 1204", "Château Gaillard", False),
    ("12–13 Apr 1204", "Constantinople sacked", True),
    ("Apr 1204", "Trebizond founded", False),
    ("9 May 1204", "Baldwin crowned", False),
    ("Dec 1204", "Maimonides dies", False),
    ("14 Apr 1205", "Latins defeated", False),
    ("Jun 1206", "Kaixi war begins", False),
]

def fit_text(text, x, y, max_w, fill, bold=False):
    f = font(SANS_B if bold else SANS, 13 if bold else 11)
    if d.textlength(text, font=f) > max_w:
        f = font(SANS_B if bold else SANS, 12 if bold else 10)
    d.text((x, y), text, font=f, fill=fill)

y = 56
for year, label, active in rows:
    if active:
        d.rectangle([RX + 4, y, 1280, y + 44], fill=TERRA)
        d.ellipse([RX + 12, y + 14, RX + 28, y + 30], fill=(255, 255, 255))
        fit_text(year, RX + 34, y + 2, 118, (255, 255, 255), bold=True)
        fit_text(label, RX + 34, y + 21, 118, (255, 235, 220))
    else:
        d.ellipse([RX + 12, y + 14, RX + 28, y + 30], outline=(120, 90, 50), width=2)
        fit_text(year, RX + 34, y + 2, 118, INK, bold=True)
        fit_text(label, RX + 34, y + 21, 118, (74, 60, 44))
    y += 44
for i in range(14):
    d.rectangle([RX + 4, 700 - i, 1280, 701 - i], fill=PARCH)
d.text((1264, 702), "mockup v4 — bukan frame final", font=font(SANS, 10),
       fill=(120, 100, 80), anchor="ra")

# ---- jalur subtitle bawah: lebar 3/4 area peta, di tengah (Skipper 2026-12-08) ----
SUB_W = MAP_W * 3 // 4            # 840
SUB_X0 = (MAP_W - SUB_W) // 2     # 140
d.rectangle([SUB_X0, SUB_Y, SUB_X0 + SUB_W, 720], fill=DARK)
d.text((SUB_X0 + 24, 628), "On the twelfth of April, the walls were taken.",
       font=font(SANS, 26), fill=(255, 255, 255))
d.text((SUB_X0 + 24, 668), "Three days later, the crusaders entered the city.",
       font=font(SANS, 22), fill=(200, 200, 200))

# ---- ticker (usul: pojok kiri atas peta) ----
d.rounded_rectangle([16, 16, 176, 52], radius=8, fill=DARK)
d.text((96, 34), "APRIL 1204", font=font(SANS_B, 20), fill=(255, 255, 255), anchor="mm")

# ---- legenda (kiri bawah area peta, di atas jalur subtitle) ----
lx, ly = 16, 578
def star(cx, cy, r, fill):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=fill, outline=INK)
star(lx + 8, ly + 8, 8, GOLD)
d.text((lx + 22, ly), "Capital", font=font(SANS, 14), fill=INK)
d.rectangle([lx + 92, ly + 2, lx + 106, ly + 16], outline=INK, width=2)
d.text((lx + 112, ly), "City", font=font(SANS, 14), fill=INK)
d.line([lx + 168, ly + 2, lx + 182, ly + 16], fill=INK, width=2)
d.line([lx + 182, ly + 2, lx + 168, ly + 16], fill=INK, width=2)
d.text((lx + 188, ly), "Battle", font=font(SANS, 14), fill=INK)
for i, xx in enumerate(range(lx + 262, lx + 292, 8)):
    if i % 2 == 0:
        d.line([xx, ly + 8, xx + 5, ly + 8], fill=INK, width=2)
d.text((lx + 298, ly), "Approximate border", font=font(SANS, 14), fill=INK)

# ---- panel CK: rasio = frame peta, skala 3/4 frame peta (Skipper 2026-12-08) ----
PW, PH = MAP_W * 3 // 4, MAP_H * 3 // 4     # 840 x 459
PX0, PY0 = (MAP_W - PW) // 2, (MAP_H - PH) // 2   # 140, 76
PX1, PY1 = PX0 + PW, PY0 + PH
IMG_H = 280
d.rectangle([PX0 + 6, PY0 + 6, PX1 + 6, PY1 + 6], fill=(150, 140, 120))
d.rectangle([PX0, PY0, PX1, PY1], fill=PARCH_CARD, outline=(60, 45, 25), width=2)
delacroix = Image.open(os.path.join(BASE, "delacroix.jpg")).convert("RGB")
iw, ih = delacroix.size
target = PW / IMG_H
if iw / ih > target:
    nw = int(ih * target); x0 = (iw - nw) // 2
    delacroix = delacroix.crop((x0, 0, x0 + nw, ih))
else:
    nh = int(iw / target); y0 = (ih - nh) // 2
    delacroix = delacroix.crop((0, y0, iw, y0 + nh))
delacroix = delacroix.resize((PW, IMG_H), Image.LANCZOS)
canvas.paste(delacroix, (PX0, PY0))
d = ImageDraw.Draw(canvas)
d.text((PX0 + 20, PY0 + IMG_H + 12), "The Sack of Constantinople",
       font=font(SERIF_B, 30), fill=INK)
d.text((PX0 + 20, PY0 + IMG_H + 48), "12–13 APRIL 1204",
       font=font(SANS_B, 18), fill=TERRA)
d.text((PX0 + 20, PY0 + IMG_H + 78), "After three days of assault, the crusaders",
       font=font(SERIF, 18), fill=INK)
d.text((PX0 + 20, PY0 + IMG_H + 102), "break through the sea walls and enter the city.",
       font=font(SERIF, 18), fill=INK)
d.text((PX0 + 20, PY1 - 24), "Delacroix, 1840 · Public domain",
       font=font(SANS, 13), fill=(120, 100, 80))
# Catatan: marker + garis dot tertutup panel saat panel tampil penuh;
# keduanya muncul saat panel mengecil/memudar (transisi CK3) — jadi tidak
# digambar di mockup statis ini.

out = os.path.join(REF, "mockup-layout-baru-v4.png")
canvas.save(out)
print("saved", out, canvas.size, "rail", RAIL_W, "map", MAP_W, "star", star_x, star_y)
