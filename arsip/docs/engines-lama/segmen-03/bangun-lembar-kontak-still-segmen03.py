#!/usr/bin/env python3
"""Lembar kontak still segmen-03: grid thumbnail still + label per sel.
Pola: segmen-02/lembar-kontak-still-segmen-02-v2.png (4 kolom, sel 480x360,
bar label di atas tiap sel, latar gelap). Satu sel per still (s29-s36)."""
import os
from PIL import Image, ImageDraw, ImageFont

D = '../segmen-03'
STILL = f'{D}/still'
CELLS = [
    ('s29-v052-arthur-hilang-rouen.png', 's29  V052 Arthur hilang — Rouen', 'sedang/int/malam'),
    ('s30-v053-maimonides-fustat.png', 's30  V053-56a Maimonides — Fustat', 'sedang/ekst/siang'),
    ('s31-v057-fibonacci-bugia.png', 's31  V057-60 Fibonacci — Bugia', 'sedang/int/siang'),
    ('s32-v061-gempa-suriah.png', 's32  V061-62 Gempa Suriah', 'jauh/ekst/siang'),
    ('s33-v063-pelabuhan-acre-1165.png', 's33  V063 Pelabuhan Acre 1165', 'sedang/ekst/senja'),
    ('s34-v067-ghiyath-wafat-herat.png', 's34  V065-67 Ghiyath wafat — Herat', 'sedang/int/malam'),
    ('s35-v068-ghurid-ke-utara.png', 's35  V068-68a Ghurid ke utara', 'jauh/ekst/siang'),
    ('s36-v069-champa-hilang.png', 's36  V069-72 Champa hilang', 'sedang/ekst/senja'),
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
out = f'{D}/lembar-kontak-still-segmen-03.png'
sheet.save(out)
print('lembar kontak:', out, sheet.size, f'{len(CELLS)} still')
