#!/usr/bin/env python3
"""Gerbang strip hitam tepi peta (S3 v2, Opus review v1 penahan 3).

Kamera yang pusatnya keluar base 3840x2160 meninggalkan strip hitam di
tepi area peta (kasus Champa: 30-33 px kanan sejak panel mengecil).
Gerbang merender frame sampel tiap shot (tengah + akhir) lewat builder
dan mengukur kolom/baris tepi area peta (1120x623) yang >=80% piksel
nyaris hitam (RGB<12 semua kanal). Strip >=4 kolom/baris berurutan =
GAGAL. Tinta label/marker tidak membentuk kolom penuh, jadi tidak
terpicu. Uji negatif sintetis: strip hitam 30 px harus tertangkap.
"""
import argparse, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cek_leader import Mesin, kop, ringkasan, tulis_hasil, parse_rentang

MAP_W, MAP_H = 1120, 623

def strip_hitam(im):
    a = np.asarray(im.convert('RGB'))[:MAP_H, :MAP_W].astype(int)
    hitam = (a.max(axis=2) < 12)
    hasil = {}
    for nama, frac in [('kanan', hitam[:, ::-1].mean(axis=0)),
                       ('kiri', hitam.mean(axis=0)),
                       ('atas', hitam.mean(axis=1)),
                       ('bawah', hitam[::-1, :].mean(axis=1))]:
        n = 0
        for f in frac:
            if f >= 0.80:
                n += 1
            else:
                break
        hasil[nama] = n
    return hasil

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--builder', required=True)
    ap.add_argument('--per-shot', action='store_true')
    ap.add_argument('--rentang', required=True)
    ap.add_argument('--plan', default=os.environ.get('MC_PLAN'))
    ap.add_argument('--hasil', default=None)
    ap.add_argument('--uji-negatif', action='store_true')
    args = ap.parse_args()
    mesin = Mesin(args.builder, args.plan)
    a, b = parse_rentang(args.rentang)
    shots = mesin.ikat_rentang(a, b)
    kop('CEK_PETA_TANPA_HITAM', mesin, shots,
        ['strip tepi area peta >=4 kolom/baris >=80% nyaris hitam = GAGAL'])
    gagal, diperiksa = [], []
    for sh in shots:
        f0, f1 = mesin.rentang_frame(sh)
        for fi in sorted({(f0 + f1) // 2, f1}):
            im, _ctx = mesin.render(fi)
            diperiksa.append(fi)
            st = strip_hitam(im)
            buruk = {k: v for k, v in st.items() if v >= 4}
            print(f"  {sh['id']} f{fi} strip={st} {'GAGAL' if buruk else 'LOLOS'}")
            if buruk:
                gagal.append(f"{sh['id']} f{fi}: strip hitam tepi peta {buruk}")
    if args.uji_negatif:
        from PIL import Image
        im = Image.new('RGB', (1280, 720), (240, 235, 220))
        px = np.asarray(im).copy(); px[:MAP_H, MAP_W-30:MAP_W] = 0
        st = strip_hitam(Image.fromarray(px))
        ok = st['kanan'] == 30
        print(f"-- uji negatif sintetis strip kanan 30px: terukur {st['kanan']} "
              f"({'TERTANGKAP' if ok else 'GERBANG RUSAK'})")
        if not ok:
            gagal.append('uji negatif strip hitam tidak tertangkap')
    print(f"CEK_PETA_TANPA_HITAM: {'GAGAL' if gagal else 'LOLOS'} — "
          f"{len(diperiksa)} frame sampel, {len(gagal)} pelanggaran")
    tulis_hasil(args.hasil, ringkasan('cek_peta_tanpa_hitam', mesin, shots,
                                      gagal, diperiksa))
    return 1 if gagal else 0

if __name__ == '__main__':
    sys.exit(main())
