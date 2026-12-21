#!/usr/bin/env python3
"""Uji unit bekal performa mapstyle/perf.py (4 tahap). Jalankan:
python tools/test_perf.py"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from PIL import Image
from mapstyle.perf import BaseCache, VectorMask, LayerStack, SpriteStamp

gagal = []


def cek(nama, ok):
    print(('PASS' if ok else 'FAIL'), nama)
    if not ok:
        gagal.append(nama)


with tempfile.TemporaryDirectory() as td:
    bc = BaseCache(td)
    panggilan = []

    def render():
        panggilan.append(1)
        return Image.new('RGBA', (64, 36), (238, 229, 208, 255))

    a = bc.get_or_render(1258, (44.4, 33.3, 20.0), (64, 36), 'gaya-b', render)
    b = bc.get_or_render(1258, (44.4, 33.3, 20.0), (64, 36), 'gaya-b', render)
    cek('base cache: render sekali untuk snapshot+zoom sama', len(panggilan) == 1 and a.size == b.size)
    bc2 = BaseCache(td)  # proses baru: ambil dari disk
    bc2.get_or_render(1258, (44.4, 33.3, 20.0), (64, 36), 'gaya-b', render)
    cek('base cache: hit disk antar proses', len(panggilan) == 1)
    bc.get_or_render(1260, (44.4, 33.3, 20.0), (64, 36), 'gaya-b', render)
    bc.get_or_render(1258, (44.4, 33.3, 10.0), (64, 36), 'gaya-b', render)
    cek('base cache: snapshot/zoom beda = base beda', len(panggilan) == 3)

vm = VectorMask([[(10, 5), (50, 5), (50, 30), (10, 30)], [(25, 12), (35, 12), (35, 22), (25, 22)]], (64, 36))
cek('vector mask: dalam=255 lubang=0 luar=0',
    vm.mask().getpixel((15, 10)) == 255 and vm.mask().getpixel((30, 17)) == 0 and vm.mask().getpixel((2, 2)) == 0)
cek('vector mask: wash tipis dari mask sama', vm.wash_layer((150, 60, 60), 0.17).getpixel((15, 10))[3] == int(255 * 0.17))
cek('vector mask: outline dari vektor di tepi', vm.outline_layer((150, 60, 60), 2).getpixel((10, 17))[3] == 255)

ls = LayerStack((64, 36))
ls.set('base', Image.new('RGBA', (64, 36), (238, 229, 208, 255)))
ls.set('wilayah', vm.wash_layer((150, 60, 60), 0.17))
ls.draw('pasukan').rectangle([28, 15, 32, 19], fill=(40, 40, 120, 255))
comp = ls.composite()
cek('layer stack: komposit urut base<wilayah<pasukan',
    comp.getpixel((30, 17))[:3] == (40, 40, 120) and comp.getpixel((2, 2))[:3] == (238, 229, 208))
ls.set('efek', Image.new('RGBA', (64, 36), (0, 0, 0, 0)))
cek('layer stack: ganti lapisan tidak menyentuh base', ls.composite().getpixel((2, 2))[:3] == (238, 229, 208))

ss = SpriteStamp(variants=4)
gambar = []


def glyph(d, cx, cy, s):
    gambar.append(1)
    d.polygon([(cx - s, cy), (cx, cy - s), (cx + s, cy)], fill=(58, 42, 28, 255))


lay = Image.new('RGBA', (128, 72), (0, 0, 0, 0))
for i in range(6):
    ss.stamp(lay, 'peak', 16 + i * 18, 60, 10, i % 4, glyph)
cek('sprite stamp: digambar sekali per varian, di-stamp berulang', len(gambar) == 4 and lay.getpixel((16, 55))[3] == 255)

print('test_perf:', 'PASS' if not gagal else 'FAIL %s' % gagal)
sys.exit(1 if gagal else 0)
