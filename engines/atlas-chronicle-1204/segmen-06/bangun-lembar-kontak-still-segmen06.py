#!/usr/bin/env python3
"""Lembar kontak still segmen-06: grid thumbnail still + label per sel.
Pola: segmen-03/bangun-lembar-kontak-still-segmen03.py (4 kolom, sel 480x360,
bar label di atas tiap sel, latar gelap, label dua baris). Satu sel per still (s69-s74)."""
import os
from PIL import Image, ImageDraw, ImageFont

D = '../segmen-06'
STILL = f'{D}/still'
CELLS = [
    ('s69-v124-bakhtiyar-nadia.png', 's69  V124-29 Bakhtiyar — Nadia', 'sedang/ekst/siang'),
    ('s70-v133-maimonides-tiberias.png', 's70  V130-34 Maimonides — Tiberias', 'sedang/ekst/senja'),
    ('s71-v137a-latin-ke-utara.png', 's71  V136-37a Latin ke utara', 'jauh/ekst/siang'),
    ('s72-v138-adrianopel-1205.png', 's72  V138-40 Adrianopel 1205', 'sedang/ekst/siang'),
    ('s73-v143-baldwin-tarnovo.png', 's73  V141-44 Baldwin — Tarnovo', 'sedang/int/malam'),
    ('s74-v147-dandolo-hagia-sophia.png', 's74  V145-49 Dandolo — Hagia Sophia', 'sedang/int/siang'),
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
out = f'{D}/lembar-kontak-still-segmen-06.png'
sheet.save(out)
print('lembar kontak:', out, sheet.size, f'{len(CELLS)} still')
