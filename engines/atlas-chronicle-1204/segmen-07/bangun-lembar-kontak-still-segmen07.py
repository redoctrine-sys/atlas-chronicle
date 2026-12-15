#!/usr/bin/env python3
"""Lembar kontak still segmen-07: grid thumbnail still + label per sel.
Pola: segmen-02/lembar-kontak-still-segmen-02-v2.png (4 kolom, sel 480x360,
bar label di atas tiap sel, latar gelap). Satu sel per still (s85-s92)."""
import os
from PIL import Image, ImageDraw, ImageFont

D = '../segmen-07'
STILL = f'{D}/still'
CELLS = [
    ('s85-v150-laskaris-dinobatkan-nicaea.png', 's85  V150-52 Laskaris dinobatkan — Nicaea', 'sedang/int/siang'),
    ('s86-v153-nicaea-kota-tembok.png', 's86  V153-55 Nicaea — kota tembok', 'jauh/ekst/siang'),
    ('s87-v156-michael-rebut-arta.png', 's87  V156-58 Michael rebut Arta', 'dekat/ekst/siang'),
    ('s88-v159-jamukha-di-hadapan-temujin.png', 's88  V159-62 Jamukha di hadapan Temujin', 'sedang/ekst/senja'),
    ('s89-v163-secret-history-juru-tulis.png', 's89  V163-65 Secret History — juru tulis', 'sedang/int/malam'),
    ('s90-v166-kurultai-onon-1206.png', 's90  V166-73 Kurultai Onon 1206', 'jauh/ekst/siang'),
    ('s91-v174-damyak-indus-senja.png', 's91  V174-76 Damyak — Indus, senja', 'sedang/ekst/senja'),
    ('s92-v177-aibak-dinobatkan-lahore.png', 's92  V177-77a Aibak dinobatkan — Lahore', 'sedang/ekst/siang'),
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
out = f'{D}/lembar-kontak-still-segmen-07.png'
sheet.save(out)
print('lembar kontak:', out, sheet.size, f'{len(CELLS)} still')
