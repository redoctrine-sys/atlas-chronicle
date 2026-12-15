#!/usr/bin/env python3
"""Lembar kontak still segmen-09: grid thumbnail still + label per sel.
Pola: segmen-03 (4 kolom, sel 480x360,
bar label di atas tiap sel, latar gelap, label dua baris). Satu sel per still (s117-s123)."""
import os
from PIL import Image, ImageDraw, ImageFont

D = '../segmen-09'
STILL = f'{D}/still'
CELLS = [
    ('s117-v202-bendungan-xia.png', 's117  V202-04 Bendungan Xia pecah', 'jauh/ekst/siang'),
    ('s118-v206-beziers-1209.png', 's118  V205-12 Béziers 22 Jul 1209', 'sedang/ekst/siang'),
    ('s119-v214-waterford-1210.png', 's119  V213-18 John mendarat — Waterford', 'sedang/ekst/senja'),
    ('s120-v220-konstantinopel-1261.png', 's120  V219-22 Konstantinopel 1261', 'sedang/ekst/fajar'),
    ('s121-v223-stepa-kekaisaran.png', 's121  V223-26 Stepa — kekaisaran Mongol', 'jauh/ekst/siang'),
    ('s122-v227-legnica-mohi-1241.png', 's122  V227 Legnica & Mohi 1241', 'sedang/ekst/senja'),
    ('s123-v228-baghdad-1258.png', 's123  V228 Baghdad jatuh 1258', 'jauh/ekst/malam'),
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
out = f'{D}/lembar-kontak-still-segmen-09.png'
sheet.save(out)
print('lembar kontak:', out, sheet.size, f'{len(CELLS)} still')
