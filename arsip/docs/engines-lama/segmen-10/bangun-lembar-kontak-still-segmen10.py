#!/usr/bin/env python3
"""Lembar kontak still segmen-10: grid thumbnail still + label per sel.
Pola: segmen-03/bangun-lembar-kontak-still-segmen03.py (4 kolom, sel 480x360,
bar label di atas tiap sel, latar gelap, label dua baris). Satu sel per still (s133-s138)."""
import os
from PIL import Image, ImageDraw, ImageFont

D = '../segmen-10'
STILL = f'{D}/still'
CELLS = [
    ('s133-v230-armada-ke-mesir.png', 's133  V230 Armada ke Mesir (what-if)', 'jauh/ekst/fajar'),
    ('s134-v231-konstantinopel-berdiri.png', 's134  V231 Konstantinopel berdiri (what-if)', 'jauh/ekst/siang'),
    ('s135-v232-venzia-dibayar.png', 's135  V232 Venezia dibayar (what-if)', 'sedang/ekst/senja'),
    ('s136-v233-harta-tetap-di-kota.png', 's136  V233 Harta tetap di kota (what-if)', 'sedang/int/malam'),
    ('s137-v234-maimonides-gerbang-fustat.png', 's137  V234 Maimonides — Fustat (what-if)', 'sedang/ekst/siang'),
    ('s138-v235-cucu-temujin-ke-barat.png', 's138  V235-36 Cucu Temujin — barat (what-if)', 'jauh/ekst/siang'),
]
COLS = 4
W, H, LABEL, GAP, MARGIN = 480, 360, 62, 10, 10
BG = (24, 20, 16)
FG = (255, 240, 200)

try:
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 19)
    font_b = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 19)
except OSError:
    font = font_b = ImageFont.load_default()

rows = (len(CELLS) + COLS - 1) // COLS
sheet_w = COLS * W + (COLS - 1) * GAP + 2 * MARGIN
sheet_h = rows * (LABEL + H) + (rows - 1) * GAP + 2 * MARGIN
sheet = Image.new('RGB', (sheet_w, sheet_h), BG)
d = ImageDraw.Draw(sheet)
for i, (fn, label, triple) in enumerate(CELLS):
    r, c = divmod(i, COLS)
    x = MARGIN + c * (W + GAP)
    y = MARGIN + r * (LABEL + H + GAP)
    im = Image.open(os.path.join(STILL, fn)).convert('RGB')
    im.thumbnail((W, H))
    sheet.paste(im, (x + (W - im.width) // 2, y + LABEL + (H - im.height) // 2))
    d.text((x + 4, y + 6), label, fill=FG, font=font_b)
    d.text((x + 4, y + 32), triple, fill=FG, font=font)
out = f'{D}/lembar-kontak-still-segmen-10.png'
sheet.save(out)
print('lembar kontak:', out, sheet.size, f'{len(CELLS)} still')
