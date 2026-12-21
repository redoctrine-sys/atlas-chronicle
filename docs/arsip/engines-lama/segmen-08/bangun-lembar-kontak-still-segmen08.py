#!/usr/bin/env python3
"""Lembar kontak still segmen-08: grid thumbnail still + label per sel.
Pola: segmen-03 (3 kolom, sel 480x360,
bar label di atas tiap sel, latar gelap). Satu sel per still (s29-s36).
Perbaikan label 2026-12-11: judul dibungkus maks 2 baris bila melebihi
lebar sel (guard anti-luber) — s108 'Paus ekskomunikasi Raymond'
sebelumnya 481,7 px > 472 px, meluber ke area label s109."""
import os
from PIL import Image, ImageDraw, ImageFont

D = '../segmen-08'
STILL = f'{D}/still'
CELLS = [
    ('s101-v178-aibak-dinobatkan-lahore.png', 's101  V178-79 Aibak dinobatkan — Lahore', 'sedang/int/siang'),
    ('s102-v182-qutb-minar-delhi.png', 's102  V182-84 Qutb Minar — Delhi', 'jauh/ekst/siang'),
    ('s103-v186-kaixi-pasukan-song.png', 's103  V186-87 Kaixi — pasukan Song', 'jauh/ekst/senja'),
    ('s104-v188-han-tuozhou-dibunuh.png', 's104  V188 Han Tuozhou dibunuh', 'sedang/int/malam'),
    ('s105-v189-jiading-upeti-song.png', 's105  V189 Jiading — upeti Song', 'sedang/ekst/siang'),
    ('s106-v193-castelnau-rhone.png', 's106  V193-94 Castelnau — Rhône', 'sedang/ekst/senja'),
    ('s107-v194a-kathar-toulouse.png', 's107  V194a Kathar — Toulouse', 'jauh/ekst/siang'),
    ('s108-v196-paus-ekskomunikasi-raymond.png', 's108  V195-97 Paus ekskomunikasi Raymond', 'sedang/int/malam'),
    ('s109-v199-mongol-invasi-xia.png', 's109  V199 Mongol invasi Xia', 'jauh/ekst/siang'),
    ('s110-v200-pengepungan-zhongxingfu.png', 's110  V200-01 Pengepungan Zhongxingfu', 'sedang/ekst/senja'),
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


def wrap_label(text, font, max_w):
    """Bungkus judul label (greedy per kata) maks 2 baris selebar sel.
    Bila tetap >2 baris, baris ke-2 dipangkas dengan elipsis."""
    words = text.split(' ')
    lines, cur = [], ''
    for w in words:
        t = f'{cur} {w}'.strip()
        if d.textlength(t, font=font) <= max_w:
            cur = t
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    while len(lines) > 2:
        lines[1] = f'{lines[1]} {lines.pop(2)}'
    while len(lines) == 2 and d.textlength(lines[1], font=font) > max_w:
        lines[1] = lines[1][:-4].rstrip() + '…'
    return lines


for i, (fn, label, triple) in enumerate(CELLS):
    r, c = divmod(i, COLS)
    x = MARGIN + c * (W + GAP)
    y = MARGIN + r * (LABEL + H + GAP)
    im = Image.open(os.path.join(STILL, fn)).convert('RGB')
    im.thumbnail((W, H))
    sheet.paste(im, (x + (W - im.width) // 2, y + LABEL + (H - im.height) // 2))
    lines = wrap_label(label, font_b, W - 8)
    if len(lines) == 1:
        d.text((x + 4, y + 6), label, fill=FG, font=font_b)
        d.text((x + 4, y + 32), triple, fill=FG, font=font)
    else:
        d.text((x + 4, y + 1), lines[0], fill=FG, font=font_b)
        d.text((x + 4, y + 21), lines[1], fill=FG, font=font_b)
        d.text((x + 4, y + 41), triple, fill=FG, font=font)
out = f'{D}/lembar-kontak-still-segmen-08.png'
sheet.save(out)
print('lembar kontak:', out, sheet.size, f'{len(CELLS)} still')
