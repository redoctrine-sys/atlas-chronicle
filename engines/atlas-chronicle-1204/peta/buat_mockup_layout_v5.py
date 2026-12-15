#!/usr/bin/env python3
"""Mockup layout layar pilot 1204 — v5 (rencana Opus konsultasi-opus-koreksi-v4-20261208.md §5).
Koreksi Skipper 2026-12-08 14:23-14:24: (1) pop-up gambar kiri + deskripsi kanan
ala kartu pin Pinterest (tafsiran Opus b); (2) rel timeline abu opacity 80%;
(3) subtitle box hitam tepi-ke-tepi, terpotong di bar timeline.
Default Opus dipakai di mana Skipper belum menjawab (5 pertanyaan 14:28):
rel #4D4D4D + teks putih, kartu tetap perkamen radius 16, subtitle rata kiri,
gambar di kiri, panel tetap 840x459. Semua default itu bisa diubah — mockup ini
dibuat supaya Skipper menilai dengan mata, bukan menjawab abstrak.
Dasar peta: crop frame v4 t=85, diskalakan penuh 1280x720 supaya peta ada di
bawah rel (syarat opacity 80% bermakna).
Keluaran: ~/workspace/produksi-1204/referensi/mockup-layout-baru-v5.png
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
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
RAIL = (77, 77, 77)            # #4D4D4D, opacity 80% -> alpha 204
WHITE = (255, 255, 255)
GREY_E6 = (230, 230, 230)
GREY_BF = (191, 191, 191)
GREY_A6 = (166, 166, 166)
SUB2 = (200, 200, 200)

# ---- dasar peta penuh 1280x720: crop x440-1280, y0-612 frame t=85 ----
frame = Image.open(os.path.join(BASE, "layout-t85.jpg")).convert("RGB")
crop = frame.crop((440, 0, 1280, 612))            # 840x612
scale = W / 840
crop = crop.resize((W, int(612 * scale)), Image.LANCZOS)
voff = (crop.height - H) // 2
crop = crop.crop((0, voff, W, voff + H))

canvas = Image.new("RGBA", (W, H), PARCH + (255,))
canvas.paste(crop, (0, 0))
d = ImageDraw.Draw(canvas)

# ---- ticker (usul, sama seperti v4) ----
d.rounded_rectangle([16, 16, 176, 52], radius=8, fill=DARK + (255,))
d.text((96, 34), "APRIL 1204", font=font(SANS_B, 20), fill=WHITE + (255,), anchor="mm")

# ---- legenda (kiri bawah area peta, di atas jalur subtitle) ----
lx, ly = 16, 578
def star(cx, cy, r, fill):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=fill + (255,), outline=INK + (255,))
star(lx + 8, ly + 8, 8, GOLD)
d.text((lx + 22, ly), "Capital", font=font(SANS, 14), fill=INK + (255,))
d.rectangle([lx + 92, ly + 2, lx + 106, ly + 16], outline=INK + (255,), width=2)
d.text((lx + 112, ly), "City", font=font(SANS, 14), fill=INK + (255,))
d.line([lx + 168, ly + 2, lx + 182, ly + 16], fill=INK + (255,), width=2)
d.line([lx + 182, ly + 2, lx + 168, ly + 16], fill=INK + (255,), width=2)
d.text((lx + 188, ly), "Battle", font=font(SANS, 14), fill=INK + (255,))
for i, xx in enumerate(range(lx + 262, lx + 292, 8)):
    if i % 2 == 0:
        d.line([xx, ly + 8, xx + 5, ly + 8], fill=INK + (255,), width=2)
d.text((lx + 298, ly), "Approximate border", font=font(SANS, 14), fill=INK + (255,))

# ---- jalur subtitle bawah: box hitam x0-1120, y612-720, rata kiri ----
d.rectangle([0, SUB_Y, MAP_W, 720], fill=DARK + (255,))
d.text((24, 628), "On the twelfth of April, the walls were taken.",
       font=font(SANS, 26), fill=WHITE + (255,))
d.text((24, 668), "Three days later, the crusaders entered the city.",
       font=font(SANS, 22), fill=SUB2 + (255,))
d.text((MAP_W - 12, 702), "mockup v5", font=font(SANS, 10),
       fill=GREY_BF + (255,), anchor="ra")

# ---- rel timeline kanan: abu #4D4D4D opacity 80%, tanpa garis tepi ----
overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
od = ImageDraw.Draw(overlay)
od.rectangle([RX, 0, 1280, 720], fill=RAIL + (204,))
canvas = Image.alpha_composite(canvas, overlay)
d = ImageDraw.Draw(canvas)

d.text((RX + 16, 12), "THE WORLD", font=font(SANS_B, 15), fill=WHITE + (255,))
d.text((RX + 16, 30), "1198–1210", font=font(SANS, 12), fill=GREY_E6 + (255,))
d.line([RX + 16, 50, 1264, 50], fill=GREY_A6 + (255,), width=1)
d.line([RX + 20, 56, RX + 20, 690], fill=GREY_BF + (255,), width=2)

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
        d.rectangle([RX + 4, y, 1280, y + 44], fill=TERRA + (255,))
        d.ellipse([RX + 12, y + 14, RX + 28, y + 30], fill=WHITE + (255,))
        fit_text(year, RX + 34, y + 2, 118, WHITE + (255,), bold=True)
        fit_text(label, RX + 34, y + 21, 118, (255, 235, 220, 255))
    else:
        d.ellipse([RX + 12, y + 14, RX + 28, y + 30],
                  outline=GREY_E6 + (255,), width=2)
        fit_text(year, RX + 34, y + 2, 118, WHITE + (255,), bold=True)
        fit_text(label, RX + 34, y + 21, 118, WHITE + (255,))
    y += 44

# ---- panel CK: 840x459 di x140-980, y76-535; gambar kiri + info kanan ----
PW, PH = MAP_W * 3 // 4, MAP_H * 3 // 4     # 840 x 459
PX0, PY0 = (MAP_W - PW) // 2, (MAP_H - PH) // 2   # 140, 76
PX1, PY1 = PX0 + PW, PY0 + PH
IMG_W = 420
# bayangan lembut, offset (0,4), blur 12
shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
sd = ImageDraw.Draw(shadow)
sd.rounded_rectangle([PX0, PY0 + 4, PX1, PY1 + 4], radius=16, fill=(0, 0, 0, 89))
shadow = shadow.filter(ImageFilter.GaussianBlur(12))
canvas = Image.alpha_composite(canvas, shadow)
d = ImageDraw.Draw(canvas)
d.rounded_rectangle([PX0, PY0, PX1, PY1], radius=16, fill=PARCH_CARD + (255,))

delacroix = Image.open(os.path.join(BASE, "delacroix.jpg")).convert("RGB")
iw, ih = delacroix.size
target = IMG_W / PH          # 420/459 = 0,915
if iw / ih > target:
    nw = int(ih * target); x0 = (iw - nw) // 2
    delacroix = delacroix.crop((x0, 0, x0 + nw, ih))
else:
    nh = int(iw / target); y0 = (ih - nh) // 2
    delacroix = delacroix.crop((0, y0, iw, y0 + nh))
delacroix = delacroix.resize((IMG_W, PH), Image.LANCZOS)
# mask: sudut kiri membulat 16, sisi kanan lurus (menempel kolom info)
mask = Image.new("L", (IMG_W, PH), 0)
md = ImageDraw.Draw(mask)
md.rounded_rectangle([0, 0, IMG_W, PH], radius=16, fill=255)
md.rectangle([16, 0, IMG_W, PH], fill=255)
canvas.paste(delacroix, (PX0, PY0), mask)
d = ImageDraw.Draw(canvas)

# kolom info x580-960, rata atas
IX = PX0 + IMG_W + 20       # 580
d.text((IX, 100), "The Sack of", font=font(SERIF_B, 28), fill=INK + (255,))
d.text((IX, 134), "Constantinople", font=font(SERIF_B, 28), fill=INK + (255,))
d.text((IX, 178), "12–13 APRIL 1204", font=font(SANS_B, 16), fill=TERRA + (255,))
d.text((IX, 212), "After three days of assault, the crusaders",
       font=font(SERIF, 17), fill=INK + (255,))
d.text((IX, 236), "break through the sea walls and enter",
       font=font(SERIF, 17), fill=INK + (255,))
d.text((IX, 260), "the city.", font=font(SERIF, 17), fill=INK + (255,))
d.text((IX, 503), "Delacroix, 1840 · Public domain",
       font=font(SANS, 13), fill=(120, 100, 80, 255))

out = os.path.join(REF, "mockup-layout-baru-v5.png")
canvas.convert("RGB").save(out)
print("saved", out, canvas.size)
