#!/usr/bin/env python3
"""Uji unit bekal performa mapstyle/perf.py (4 tahap). Jalankan:
python tools/test_perf.py"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from PIL import Image
from mapstyle.perf import BaseCache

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

print('test_perf:', 'PASS' if not gagal else 'FAIL %s' % gagal)
sys.exit(1 if gagal else 0)
