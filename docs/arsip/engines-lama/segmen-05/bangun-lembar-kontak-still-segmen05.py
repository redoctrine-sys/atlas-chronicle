#!/usr/bin/env python3
"""Lembar kontak still segmen-05: grid thumbnail still + label per sel.
Pola: segmen-03/bangun-lembar-kontak-still-segmen03.py (4 kolom, sel 480x360,
bar label di atas tiap sel, latar gelap, label dua baris). Satu sel per still
(s53-s58); 6 still -> grid 3x2."""
import os
from PIL import Image, ImageDraw, ImageFont

D = '../segmen-05'
STILL = f'{D}/still'
CELLS = [
    ('s53-v099-baldwin-dipilih.png', 's53  V099-100 Baldwin dipilih', 'sedang/int/siang'),
    ('s54-v101-trebizond-berdiri.png', 's54  V101-105 Trebizond berdiri', 'jauh/ekst/siang'),
    ('s55-v107-rouen-menyerah.png', 's55  V106-110 Rouen menyerah', 'sedang/ekst/senja'),
    ('s56-v111-chakirmaut.png', 's56  V111-114 Chakirmaut', 'jauh/ekst/siang'),
    ('s57-v115-andkhud.png', 's57  V115-118 Andkhud', 'sedang/ekst/siang'),
    ('s58-v120-nadia-delapan-belas.png', 's58  V119-123 Nadia — 18 penunggang', 'jauh/ekst/senja'),
]
COLS = 3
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
out = f'{D}/lembar-kontak-still-segmen-05.png'
sheet.save(out)
print('lembar kontak:', out, sheet.size, f'{len(CELLS)} still')
