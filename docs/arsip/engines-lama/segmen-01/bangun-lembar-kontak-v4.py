#!/usr/bin/env python3
"""Lembar kontak segmen-01 v4 (font (a) + jepit-teks): frame tengah + akhir tiap shot (aturan B §7),
diambil dari MP4 final (pasca-encode). Satu baris per shot: [tengah | akhir].
Seek cepat (-ss sebelum -i); akhir dijepit 0,1 dtk sebelum ujung shot."""
import json, subprocess, os
from PIL import Image, ImageDraw

D = '../segmen-01'
plan = json.load(open(f'{D}/shot-plan-segmen-01.json'))
mp4 = f'{D}/segmen-01-v4.mp4'
out_dir = f'{D}/lembar-kontak-v4'
os.makedirs(out_dir, exist_ok=True)
W, H = 320, 180
rows = []
for s in plan['shots']:
    sid = s['id']
    t0, t1 = s['t_mulai_s'], s['t_selesai_s']
    tmid, tend = (t0 + t1) / 2, t1 - 0.1
    cells = []
    for tag, t in (('tengah', tmid), ('akhir', tend)):
        f = f'{out_dir}/_{sid}_{tag}.png'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', mp4,
                        '-frames:v', '1', '-vf', f'scale={W}:{H}', f], check=True)
        cells.append(Image.open(f))
    row = Image.new('RGB', (W * 2 + 30, H + 24), (24, 20, 16))
    row.paste(cells[0], (0, 24)); row.paste(cells[1], (W + 30, 24))
    d = ImageDraw.Draw(row)
    d.text((4, 4), f'{sid}  tengah t={tmid:.2f}  |  akhir t={tend:.2f}', fill=(255, 240, 200))
    rows.append(row)
sheet = Image.new('RGB', (W * 2 + 30, sum(r.height for r in rows)), (24, 20, 16))
y = 0
for r in rows:
    sheet.paste(r, (0, y)); y += r.height
sheet.save(f'{D}/lembar-kontak-segmen-01-v4.png')
print('lembar kontak:', f'{D}/lembar-kontak-segmen-01-v4.png', sheet.size, f'{len(rows)} shot')
