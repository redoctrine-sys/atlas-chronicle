#!/usr/bin/env python3
"""test_teks_selingan.py - uji unit renderer teks_selingan block_engine.

Engine penuh butuh pohon aset (format/plan/peta/font/collage) sehingga tidak
bisa diimpor langsung; uji ini mengambil fungsi draw_teks_selingan dari
block_engine.py via AST dan menjalankannya dengan font Alegreya asli repo
pada frame sintetis 1280x720. Bukti: piksel berubah hanya di pita bawah
area peta (di atas caption/subtitle), teks panjang tetap <=2 baris di pita,
alpha 0 / teks kosong tidak mengubah frame.

Jalankan: python tools/test_teks_selingan.py [--out frame.png]
"""
import argparse, ast, os, sys
from PIL import Image, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ENG = os.path.normpath(os.path.join(HERE, '..'))
FD = os.path.normpath(os.path.join(ENG, '..', 'peta', 'fonts'))


def muat_fungsi():
    src = open(os.path.join(ENG, 'block_engine.py'), encoding='utf-8').read()
    tree = ast.parse(src)
    node = next(n for n in tree.body
                if isinstance(n, ast.FunctionDef) and n.name == 'draw_teks_selingan')
    def map_font(sz, bold=True):
        f = ImageFont.truetype(os.path.join(FD, 'Alegreya.ttf'), int(round(sz)))
        try:
            f.set_variation_by_axes([700 if bold else 400])
        except Exception:
            pass
        return f
    ns = dict(map_font=map_font, QC_SCALE=1.0, MW=1120, MH=623)
    exec(compile(ast.Module(body=[node], type_ignores=[]), 'draw_teks_selingan', 'exec'), ns)
    return ns['draw_teks_selingan']


def beda(a, b, box):
    ca, cb = a.crop(box), b.crop(box)
    return sum(1 for x, y in zip(ca.getdata(), cb.getdata()) if x != y)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='')
    a = ap.parse_args()
    draw = muat_fungsi()
    gagal = []

    def cek(nama, kond, info=''):
        print(('PASS' if kond else 'FAIL'), nama, info if not kond else '')
        if not kond:
            gagal.append(nama)

    base = Image.new('RGB', (1280, 720), (120, 110, 90))
    f = draw(base.copy(), 'Baghdad, 1258', 1.0)
    cek('teks tampil di pita bawah area peta',
        beda(base, f, (0, 450, 1120, 623)) > 1000)
    cek('subjek utama (atas/tengah) tidak tertutup',
        beda(base, f, (0, 0, 1120, 450)) == 0)
    cek('band subtitle + rel tidak disentuh',
        beda(base, f, (0, 623, 1280, 720)) == 0
        and beda(base, f, (1120, 0, 1280, 623)) == 0)
    f2 = draw(base.copy(), '“A long verified quote that must wrap inside '
              'the safe band without covering the subject of the still.”', 1.0)
    cek('quote panjang tetap di pita bawah',
        beda(base, f2, (0, 0, 1120, 430)) == 0
        and beda(base, f2, (0, 430, 1120, 623)) > 1000)
    cek('alpha 0 tidak menggambar',
        beda(base, draw(base.copy(), 'Baghdad, 1258', 0.0), (0, 0, 1280, 720)) == 0)
    cek('teks kosong tidak menggambar',
        beda(base, draw(base.copy(), '', 1.0), (0, 0, 1280, 720)) == 0)
    if a.out:
        f.save(a.out)
        print('frame bukti:', a.out)
    print('test_teks_selingan:', 'PASS' if not gagal else 'FAIL %s' % gagal)
    sys.exit(1 if gagal else 0)


if __name__ == '__main__':
    main()
