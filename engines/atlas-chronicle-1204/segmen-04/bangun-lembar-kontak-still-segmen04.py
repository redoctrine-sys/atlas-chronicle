#!/usr/bin/env python3
"""Lembar kontak still segmen-04: grid thumbnail still + label per sel.
Pola: segmen-03/bangun-lembar-kontak-still-segmen03.py (4 kolom, sel 480x360,
bar label di atas tiap sel, latar gelap, label dua baris). Satu sel per still (s37-s48).
Perbaikan label 2026-12-11 (guard segmen-08): judul dibungkus maks 2 baris
selebar sel, baris ke-2 dipangkas elipsis bila tetap meluber."""
import os
from PIL import Image, ImageDraw, ImageFont

D = '../segmen-04'
STILL = f'{D}/still'
CELLS = [
    ('s37-v073-kereit-hancur-stepa.png', 's37  V073-75 Kereit hancur — stepa', 'sedang/ekst/siang'),
    ('s38-v076-mulut-tak-berguna-gaillard.png', 's38  V076-80 Mulut tak berguna', 'sedang/ekst/siang'),
    ('s39-v081-gaillard-jatuh-1204.png', 's39  V081 Gaillard jatuh — 6 Mar', 'jauh/ekst/fajar'),
    ('s40-v082-kemah-di-depan-konstantinopel.png', 's40  V082-82a Kemah di Konstantinopel', 'sedang/ekst/senja'),
    ('s41-v083-dandolo-di-depan-venesia.png', 's41  V083-86 Dandolo di depan', 'sedang/ekst/siang'),
    ('s42-v087-tanda-tangan-dandolo.png', 's42  V087-89 Tanda tangan Dandolo', 'dekat/int/siang'),
    ('s43-v090-villehardouin-menulis.png', 's43  V090 Villehardouin menulis', 'sedang/int/senja'),
    ('s44-v091-serangan-sembilan-april-gagal.png', 's44  V091 Serangan 9 Apr gagal', 'jauh/ekst/siang'),
    ('s45-v092-pendeta-berkhotbah.png', 's45  V092 Pendeta berkhotbah', 'sedang/ekst/siang'),
    ('s46-v094-tujuh-puluh-di-dalam-blachernae.png', 's46  V094 Tujuh puluh di dalam', 'dekat/ekst/siang'),
    ('s47-v095-jalan-saat-penjarahan.png', 's47  V095-96 Jalan saat penjarahan', 'sedang/ekst/senja'),
    ('s48-v097-aftermath-konstantinopel.png', 's48  V097 Aftermath — jalan kosong', 'sedang/ekst/siang'),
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


def wrap_label(text, font, max_w):
    """Bungkus judul label (greedy per kata) maks 2 baris selebar sel.
    Bila tetap >2 baris, baris ke-2 dipangkas dengan elipsis.
    (Guard segmen-08, 2026-12-11.)"""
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
out = f'{D}/lembar-kontak-still-segmen-04.png'
sheet.save(out)
print('lembar kontak:', out, sheet.size, f'{len(CELLS)} still')
