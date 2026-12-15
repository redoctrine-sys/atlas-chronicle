#!/usr/bin/env python3
"""Lembar kontak BAKU — satu versi untuk seluruh episode 1204.

Satukan:
  * frame: bangun-lembar-kontak-v2..v9 segmen-01 + v2..v5 segmen-02
    (semua identik kecuali nama segmen/mp4/dir — logika sama sejak v2:
    frame tengah + akhir tiap shot dari MP4 final, aturan B §7).
  * still: bangun-lembar-kontak-still-segmen03..10 (grid thumbnail still
    + label per sel; satu-satunya perbedaan antar versi adalah CELLS,
    COLS, dan guard wrap_label dari segmen-04/08).

Mode `frame` (reproduksi persis logika v9 segmen-01):
  - satu baris per shot: [tengah | akhir], tengah=(t0+t1)/2,
    akhir=t1-0,1 dtk; seek cepat (-ss sebelum -i); scale 320x180;
  - baris: tinggi 180+24 px, label default-font PIL
    "<sid>  tengah t=..  |  akhir t=.." di (4,4), latar (24,20,16).

Mode `still` (logika segmen-04, guard wrap_label segmen-08):
  - grid COLS kolom (bawaan 4), sel 480x360, bar label 62 px di atas
    tiap sel, GAP 10, MARGIN 10, latar (24,20,16), teks (255,240,200);
  - judul dibungkus greedy maks 2 baris selebar sel (W-8), baris ke-2
    dipangkas elipsis bila tetap meluber; bila 1 baris: judul di y+6
    dan triple di y+32; bila 2 baris: judul y+1/y+21, triple y+41;
  - thumbnail di tengah sel (thumbnail, tanpa crop).

Keluaran PNG; frame perantara disimpan di --frame-dir (bawaan: direktori
sementara yang dihapus otomatis) atau dipertahankan dengan --simpan-frame.
Tidak membaca/menulis file produksi lain; aman dijalankan kapan saja.

Contoh:
  lembar_kontak.py frame --plan segmen-01/shot-plan-segmen-01.json \
      --mp4 segmen-01/segmen-01-v9.mp4 --out lembar-kontak-segmen-01-v9.png
  lembar_kontak.py still --still-dir segmen-03/still --sel sel-segmen-03.json \
      --cols 4 --out lembar-kontak-still-segmen-03.png
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont

BG = (24, 20, 16)
FG = (255, 240, 200)

# --- mode frame (v9) ---
FRAME_W, FRAME_H = 320, 180
FRAME_GAP = 30          # celah antar kolom tengah/akhir + tepi kanan baris
FRAME_LABEL_H = 24      # baris label di atas tiap baris shot


def lembar_frame(plan_path, mp4_path, out_path, frame_dir=None, simpan_frame=False):
    plan = json.load(open(plan_path))
    tmp = frame_dir
    hapus_tmp = False
    if tmp is None:
        tmp = tempfile.mkdtemp(prefix='lembar-kontak-frame-')
        hapus_tmp = True
    os.makedirs(tmp, exist_ok=True)
    rows = []
    for s in plan['shots']:
        sid = s['id']
        t0, t1 = s['t_mulai_s'], s['t_selesai_s']
        tmid, tend = (t0 + t1) / 2, t1 - 0.1
        cells = []
        for tag, t in (('tengah', tmid), ('akhir', tend)):
            f = os.path.join(tmp, f'_{sid}_{tag}.png')
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.3f}',
                            '-i', mp4_path, '-frames:v', '1',
                            '-vf', f'scale={FRAME_W}:{FRAME_H}', f], check=True)
            cells.append(Image.open(f))
        row = Image.new('RGB', (FRAME_W * 2 + FRAME_GAP, FRAME_H + FRAME_LABEL_H), BG)
        row.paste(cells[0], (0, FRAME_LABEL_H))
        row.paste(cells[1], (FRAME_W + FRAME_GAP, FRAME_LABEL_H))
        d = ImageDraw.Draw(row)
        d.text((4, 4), f'{sid}  tengah t={tmid:.2f}  |  akhir t={tend:.2f}', fill=FG)
        rows.append(row)
    sheet = Image.new('RGB', (FRAME_W * 2 + FRAME_GAP,
                              sum(r.height for r in rows)), BG)
    y = 0
    for r in rows:
        sheet.paste(r, (0, y))
        y += r.height
    sheet.save(out_path)
    if hapus_tmp and not simpan_frame:
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)
    print('lembar kontak:', out_path, sheet.size, f'{len(rows)} shot')
    return out_path


# --- mode still (segmen-04 + guard segmen-08) ---
STILL_W, STILL_H, STILL_LABEL, STILL_GAP, STILL_MARGIN = 480, 360, 62, 10, 10


def _font():
    try:
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 19)
        font_b = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 19)
    except OSError:
        font = font_b = ImageFont.load_default()
    return font, font_b


def wrap_label(d, text, font, max_w):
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


def lembar_still(cells, still_dir, out_path, cols=4):
    """cells: list (file, label, triple)."""
    font, font_b = _font()
    rows = (len(cells) + cols - 1) // cols
    sheet_w = cols * STILL_W + (cols - 1) * STILL_GAP + 2 * STILL_MARGIN
    sheet_h = rows * (STILL_LABEL + STILL_H) + (rows - 1) * STILL_GAP + 2 * STILL_MARGIN
    sheet = Image.new('RGB', (sheet_w, sheet_h), BG)
    d = ImageDraw.Draw(sheet)
    for i, (fn, label, triple) in enumerate(cells):
        r, c = divmod(i, cols)
        x = STILL_MARGIN + c * (STILL_W + STILL_GAP)
        y = STILL_MARGIN + r * (STILL_LABEL + STILL_H + STILL_GAP)
        im = Image.open(os.path.join(still_dir, fn)).convert('RGB')
        im.thumbnail((STILL_W, STILL_H))
        sheet.paste(im, (x + (STILL_W - im.width) // 2,
                         y + STILL_LABEL + (STILL_H - im.height) // 2))
        lines = wrap_label(d, label, font_b, STILL_W - 8)
        if len(lines) == 1:
            d.text((x + 4, y + 6), label, fill=FG, font=font_b)
            d.text((x + 4, y + 32), triple, fill=FG, font=font)
        else:
            d.text((x + 4, y + 1), lines[0], fill=FG, font=font_b)
            d.text((x + 4, y + 21), lines[1], fill=FG, font=font_b)
            d.text((x + 4, y + 41), triple, fill=FG, font=font)
    sheet.save(out_path)
    print('lembar kontak:', out_path, sheet.size, f'{len(cells)} still')
    return out_path


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest='mode', required=True)

    pf = sub.add_parser('frame', help='lembar kontak frame tengah+akhir dari MP4 (logika v9)')
    pf.add_argument('--plan', required=True)
    pf.add_argument('--mp4', required=True)
    pf.add_argument('--out', required=True)
    pf.add_argument('--frame-dir', default=None)
    pf.add_argument('--simpan-frame', action='store_true')

    ps = sub.add_parser('still', help='lembar kontak grid still (logika segmen-04)')
    ps.add_argument('--sel', required=True,
                    help='JSON list [file, label, triple] atau {"cells": [...]}')
    ps.add_argument('--still-dir', required=True)
    ps.add_argument('--out', required=True)
    ps.add_argument('--cols', type=int, default=4)

    args = ap.parse_args(argv)
    if args.mode == 'frame':
        lembar_frame(args.plan, args.mp4, args.out, args.frame_dir, args.simpan_frame)
    else:
        data = json.load(open(args.sel))
        cells = data['cells'] if isinstance(data, dict) else data
        cells = [tuple(c) for c in cells]
        lembar_still(cells, args.still_dir, args.out, args.cols)
    return 0


if __name__ == '__main__':
    sys.exit(main())
