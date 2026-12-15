#!/usr/bin/env python3
"""Mockup layout layar baru pilot 1204 — v6.
Keputusan Skipper + rencana Opus (konsultasi v5 + susulan):
- YouTube 16:9 -> panel 830x467 (tinggi 3/4 frame peta), gambar:info 2:1
  (553:277). Rel timeline 224 px (17,5% layar, tengah dari 15-20%).
- Kartu: garis tepi sepia 2 px, radius 10 (jelas tapi tidak kaku).
- Rel abu hangat #544A3E 80%, teks krem; subtitle cokelat-hitam 97 px,
  2 baris 22 px krem rata tengah; ticker (84,74,62) 80% radius 4.
- Font Alegreya + Alegreya Sans (OFL, diunduh ke peta/fonts/).
- Legenda di bawah rel; slot aktif dipatok bawah (y566-610); event masa
  depan tidak tampil; daftar terisi dari bawah seperti chat.
- Referensi gaya peta: referensi/map-style-*.jpg (plain dulu, lalu
  diwarnai area event; gaya seperti referensi).
- Dasar peta: crop frame v4 t=85 diskala ke 1280 lebar (mockup darurat).
Keluaran: ~/workspace/produksi-1204/referensi/mockup-layout-baru-v6.png
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import math, os

BASE = os.path.expanduser("~/workspace/produksi-1204/peta")
REF = os.path.expanduser("~/workspace/produksi-1204/referensi")
FONTS = os.path.join(BASE, "fonts")
FALLBACK = "/usr/share/fonts/truetype/dejavu/"

W, H = 1280, 720
RAIL_W = 224
MAP_W = W - RAIL_W            # 1056
MAP_H = 623
SUB_H = 97
SUB_Y = MAP_H                 # 623
RX = MAP_W                    # 1056

# panel: 16:9, tinggi 3/4 frame peta
PW, PH = 830, 467
PX0, PY0 = (MAP_W - PW) // 2, (MAP_H - PH) // 2   # 113, 78
PX1, PY1 = PX0 + PW, PY0 + PH                      # 943, 545
IMG_W = PW * 2 // 3           # 553
INFO_X0 = PX0 + IMG_W         # 666
RADIUS = 10

PARCH = (233, 222, 196)
PARCH_CARD = (246, 239, 222)
INK = (42, 32, 20)
TERRA = (178, 74, 32)
CREAM = (246, 239, 222)
CREAM_DIM = (222, 210, 188)
WARM_GREY = (84, 74, 62)
SUB_BG = (38, 30, 22)
SEPIA = (110, 78, 48)
GOLD = (212, 160, 60)
TAG = (180, 168, 150)
DIVIDER = (168, 152, 128)
SPINE = (200, 184, 158)
BORDER_RED = (190, 80, 50)
SHADOW = (50, 35, 20)

_cache = {}

def alegreya(size, weight=400):
    key = ("serif", size, weight)
    if key not in _cache:
        try:
            f = ImageFont.truetype(os.path.join(FONTS, "Alegreya.ttf"), size)
            try:
                f.set_variation_by_axes([weight])
            except Exception:
                pass
            _cache[key] = f
        except Exception:
            _cache[key] = ImageFont.truetype(FALLBACK + "DejaVuSerif-Bold.ttf"
                                             if weight >= 600 else
                                             FALLBACK + "DejaVuSerif.ttf", size)
    return _cache[key]

def sans(size, weight="Regular"):
    key = ("sans", size, weight)
    if key not in _cache:
        try:
            _cache[key] = ImageFont.truetype(
                os.path.join(FONTS, f"AlegreyaSans-{weight}.ttf"), size)
        except Exception:
            _cache[key] = ImageFont.truetype(
                FALLBACK + ("DejaVuSans-Bold.ttf" if weight in ("Bold", "Medium")
                            else "DejaVuSans.ttf"), size)
    return _cache[key]

def wrap_text(d, text, font, max_w):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def side_mask(w, h, r, side):
    """Mask L: sudut membulat hanya di satu sisi ('left'/'right')."""
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    if side == "left":
        d.rectangle([r, 0, w, h], fill=255)
        d.rectangle([0, r, r, h - r], fill=255)
        d.pieslice([0, 0, 2 * r, 2 * r], 180, 270, fill=255)
        d.pieslice([0, h - 2 * r, 2 * r, h], 90, 180, fill=255)
    else:
        d.rectangle([0, 0, w - r, h], fill=255)
        d.rectangle([w - r, r, w, h - r], fill=255)
        d.pieslice([w - 2 * r, 0, w, 2 * r], 270, 360, fill=255)
        d.pieslice([w - 2 * r, h - 2 * r, w, h], 0, 90, fill=255)
    return m

def star(d, cx, cy, r, fill, outline=None):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=fill, outline=outline)

# ---- dasar peta 1280x720: crop frame t=85, skala uniform, crop tengah ----
frame = Image.open(os.path.join(BASE, "layout-t85.jpg")).convert("RGB")
crop = frame.crop((440, 0, 1280, 612))            # 840x612
scale = 1280 / 840
crop = crop.resize((1280, int(612 * scale)), Image.LANCZOS)
voff = (crop.height - H) // 2
crop = crop.crop((0, voff, 1280, voff + H))

canvas = crop.convert("RGBA")
d = ImageDraw.Draw(canvas)

# ---- rel timeline: overlay abu hangat 80% ----
ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
od = ImageDraw.Draw(ov)
od.rectangle([RX, 0, 1280, 720], fill=WARM_GREY + (204,))
canvas.alpha_composite(ov)
d = ImageDraw.Draw(canvas)

# ---- subtitle box: cokelat-hitam solid, tepi-ke-tepi area peta ----
d.rectangle([0, SUB_Y, MAP_W, 720], fill=SUB_BG + (255,))

# ---- bayangan panel (hanya di luar bentuk kartu) ----
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
sd = ImageDraw.Draw(sh)
sd.rounded_rectangle([PX0, PY0 + 4, PX1, PY1 + 4], radius=RADIUS,
                     fill=SHADOW + (70,))
sh = sh.filter(ImageFilter.GaussianBlur(10))
card_mask = Image.new("L", (W, H), 0)
md = ImageDraw.Draw(card_mask)
md.rounded_rectangle([PX0, PY0, PX1, PY1], radius=RADIUS, fill=255)
sh.putalpha(ImageChops.subtract(sh.split()[3], card_mask))
canvas.alpha_composite(sh)
d = ImageDraw.Draw(canvas)

# ---- panel: gambar kiri (sudut kiri membulat) ----
delacroix = Image.open(os.path.join(BASE, "delacroix.jpg")).convert("RGB")
iw, ih = delacroix.size
target = IMG_W / PH
if iw / ih > target:
    nw = int(ih * target); x0 = (iw - nw) // 2
    delacroix = delacroix.crop((x0, 0, x0 + nw, ih))
else:
    nh = int(iw / target); y0 = (ih - nh) // 2
    delacroix = delacroix.crop((0, y0, iw, y0 + nh))
delacroix = delacroix.resize((IMG_W, PH), Image.LANCZOS)
canvas.paste(delacroix, (PX0, PY0), side_mask(IMG_W, PH, RADIUS, "left"))
d = ImageDraw.Draw(canvas)

# ---- kolom info kanan: perkamen 80%, sudut kanan membulat ----
ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
info_w = PX1 - INFO_X0
ov.paste(Image.new("RGBA", (info_w, PH), PARCH_CARD + (204,)),
         (INFO_X0, PY0), side_mask(info_w, PH, RADIUS, "right"))
canvas.alpha_composite(ov)
d = ImageDraw.Draw(canvas)

# ---- garis tepi kartu + pemisah gambar/info ----
d.rounded_rectangle([PX0, PY0, PX1, PY1], radius=RADIUS,
                    outline=SEPIA + (255,), width=2)
d.line([INFO_X0, PY0, INFO_X0, PY1], fill=SEPIA + (255,), width=1)

# ---- isi kolom info ----
TX0, TX1 = INFO_X0 + 20, PX1 - 20
TW = TX1 - TX0
y = PY0 + 22
title_font = alegreya(25, 700)
if d.textlength("Constantinople", font=title_font) > TW:
    title_font = alegreya(21, 700)
for line in wrap_text(d, "The Sack of Constantinople", title_font, TW):
    d.text((TX0, y), line, font=title_font, fill=INK + (255,))
    y += 30
y += 10
d.text((TX0, y), "12–13 APRIL 1204", font=sans(13, "Medium"),
       fill=TERRA + (255,))
y += 26
desc_font = alegreya(16, 400)
for line in wrap_text(d, "After three days of assault, the crusaders "
                         "break through the sea walls and enter the city.",
                      desc_font, TW):
    d.text((TX0, y), line, font=desc_font, fill=INK + (255,))
    y += 21
d.text((TX0, PY1 - 32), "Delacroix, 1840 · Public domain",
       font=sans(11, "Regular"), fill=(120, 100, 80, 255))

# ---- ticker kiri atas: (84,74,62) 80%, radius 4, teks krem ----
ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
od = ImageDraw.Draw(ov)
od.rounded_rectangle([16, 16, 176, 52], radius=4, fill=WARM_GREY + (204,))
canvas.alpha_composite(ov)
d = ImageDraw.Draw(canvas)
_tf = sans(18, "Bold")
_w1 = d.textlength("APRIL", font=_tf)
_w2 = d.textlength("1204", font=_tf)
_gap = 12
_tx0 = 96 - (_w1 + _gap + _w2) / 2
d.text((_tx0, 34), "APRIL", font=_tf, fill=CREAM + (255,), anchor="lm")
d.text((_tx0 + _w1 + _gap, 34), "1204", font=_tf, fill=CREAM + (255,),
       anchor="lm")

# ---- rel: header ----
d.text((RX + 16, 12), "THE WORLD", font=sans(14, "Bold"),
       fill=CREAM + (255,))
d.text((RX + 16, 30), "1198–1210", font=sans(12, "Regular"),
       fill=CREAM_DIM + (255,))
d.line([RX + 16, 50, 1264, 50], fill=DIVIDER + (255,), width=1)

# ---- rel: spine + baris (aktif dipatok bawah, masa depan tidak tampil) ----
SPINE_X = RX + 20
d.line([SPINE_X, 58, SPINE_X, 588], fill=SPINE + (255,), width=2)
rows = [
    ("1198", "Innocent III elected Pope", False),
    ("1200", "Treaty of Le Goulet", False),
    ("1201", "Riga founded", False),
    ("1202", "Syria earthquake", False),
    ("1202", "Liber Abaci published", False),
    ("1202", "John loses Normandy", False),
    ("1203", "Temujin defeats the Kerait", False),
    ("6 Mar 1204", "Château Gaillard falls", False),
    ("12–13 Apr 1204", "Constantinople sacked", True),
]
past = rows[:-1]
active = rows[-1]
for j, (year, label, _) in enumerate(past):
    y = 566 - 44 * (len(past) - j)
    d.ellipse([SPINE_X - 8, y + 14, SPINE_X + 8, y + 30],
              outline=CREAM + (255,), width=2)
    d.text((RX + 38, y + 2), year, font=sans(13, "Medium"),
           fill=CREAM + (255,))
    d.text((RX + 38, y + 21), label, font=sans(11, "Regular"),
           fill=CREAM + (255,))
ay = 566
d.rectangle([RX + 4, ay, 1280, ay + 44], fill=TERRA + (255,))
d.ellipse([SPINE_X - 8, ay + 14, SPINE_X + 8, ay + 30],
          fill=CREAM + (255,))
d.text((RX + 38, ay + 2), active[0], font=sans(13, "Medium"),
       fill=CREAM + (255,))
d.text((RX + 38, ay + 21), active[1], font=sans(11, "Regular"),
       fill=(255, 235, 220, 255))

# ---- legenda di bawah rel (y623-720) — v6.4 per rencana Opus ----
# Latar tetap gelap v6.2 (38,30,22). Teks label krem 14 px Medium.
# HANYA simbol yang berwarna jenuh, tiap simbol beda warna + beda bentuk:
# emas ibu kota, biru kota, merah pertempuran.
# Opus keputusan 10 (disetujui Skipper 2026-12-09): "Approx. border"
# DIHAPUS — legenda 3 baris, blok dipusatkan vertikal di footer 97 px.
d.rectangle([RX, 623, 1280, 720], fill=SUB_BG + (255,))
d.line([RX + 16, 623, 1264, 623], fill=DIVIDER + (255,), width=1)
legend = [
    ("Capital", "star"),
    ("City", "square"),
    ("Battle", "x"),
]
ly = 640
for label, kind in legend:
    cy = ly + 10
    if kind == "star":
        star(d, RX + 26, cy, 10, (245, 190, 50, 255))
    elif kind == "square":
        d.rectangle([RX + 20, ly + 4, RX + 33, ly + 17],
                    fill=(100, 175, 225, 255))
    elif kind == "x":
        d.line([RX + 19, ly + 3, RX + 34, ly + 18],
               fill=(225, 45, 45, 255), width=4)
        d.line([RX + 34, ly + 3, RX + 19, ly + 18],
               fill=(225, 45, 45, 255), width=4)
    else:
        for xx in (RX + 14, RX + 23, RX + 32):
            d.line([xx, cy, xx + 6, cy], fill=(235, 95, 45, 255), width=4)
    d.text((RX + 44, ly + 3), label, font=sans(14, "Medium"),
           fill=CREAM + (255,))
    ly += 21

# ---- subtitle: 2 baris 22 px krem, rata tengah box ----
d.text((MAP_W // 2, 657), "On the twelfth of April, the walls were taken.",
       font=sans(22, "Regular"), fill=CREAM + (255,), anchor="mm")
d.text((MAP_W // 2, 687), "Three days later, the crusaders entered the city.",
       font=sans(22, "Regular"), fill=CREAM + (255,), anchor="mm")
d.text((MAP_W - 12, 706), "mockup v6.4", font=sans(10, "Regular"),
       fill=TAG + (255,), anchor="rs")

out = os.path.join(REF, "mockup-layout-baru-v6.4.png")
canvas.convert("RGB").save(out)
print("saved", out, (W, H), "rail", RAIL_W, "panel", PW, "x", PH)
