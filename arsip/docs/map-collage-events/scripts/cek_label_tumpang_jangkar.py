#!/usr/bin/env python3
"""Gerbang label dinamis menumpang bintang jangkar (S3 v3, review Opus v2).

Label Kingdom of Jerusalem spec (2380,620) menempel di bintang
Konstantinopel SH013-SH015 dan menyembunyikan label baked Byzantine
Empire + Khwarezmid Empire (label dinamis menutup label peta yang
ditumpangnya). Gerbang: pada sampel tengah+akhir tiap shot, kotak
label dinamis aktif (alpha S1>=0,5) tidak boleh menumpang lingkaran
bintang jangkar Konstantinopel (CONST_LL, r=18 px layar). Daftar label
baked yang tertutup label dinamis dicetak per shot sebagai catatan.
Uji negatif sintetis: kotak di atas bintang harus tertangkap.
"""
import argparse, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cek_leader import Mesin, kop, ringkasan, tulis_hasil, parse_rentang

R_JANGKAR = 18.0

def tumpang_jangkar(rect, ax, ay):
    nx = min(max(ax, rect[0]), rect[2]); ny = min(max(ay, rect[1]), rect[3])
    return math.hypot(ax - nx, ay - ny) < R_JANGKAR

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
    B = mesin.B
    a, b = parse_rentang(args.rentang)
    shots = mesin.ikat_rentang(a, b)
    kop('CEK_LABEL_TUMPANG_JANGKAR', mesin, shots,
        [f'kotak label dinamis aktif tidak menumpang lingkaran bintang '
         f'jangkar Konstantinopel r={R_JANGKAR:.0f}px'])
    if not B.DYN_INTERVALS:
        B.build_dyn_intervals()
    vis = B._label_vis()
    gagal, diperiksa = [], []
    for sh in shots:
        f0, f1 = mesin.rentang_frame(sh)
        for fi in sorted({(f0 + f1) // 2, f1}):
            t = fi / B.FPS
            cam, _s = B._cam_frame(t)
            ax, ay = cam.to_screen(*B.M.geo(*B.CONST_LL))
            diperiksa.append(fi)
            tertutup = []
            for i, (pol, spec, t0, t1) in enumerate(B.DYN_INTERVALS):
                if not (t0 <= t < t1) or vis['dyn'][i][fi] < 0.5:
                    continue
                rect = B.AK.dyn_screen_rect(cam, spec, pad=0)
                if tumpang_jangkar(rect, ax, ay):
                    gagal.append(f"{sh['id']} f{fi} label {pol} rect "
                                 f"{tuple(round(v) for v in rect)} menumpang "
                                 f"bintang jangkar ({ax:.0f},{ay:.0f})")
                for bb in B.AK.BAKED_BOXES:
                    bx0, by0 = cam.to_screen(bb[0], bb[1])
                    bx1, by1 = cam.to_screen(bb[2], bb[3])
                    if rect[0] < bx1 and rect[2] > bx0 and rect[1] < by1 and rect[3] > by0:
                        tertutup.append(f"{pol} menutup baked {bb}")
            if tertutup:
                print(f"  catatan {sh['id']} f{fi}: " + '; '.join(tertutup))
    if args.uji_negatif:
        ok = tumpang_jangkar((700, 240, 1000, 270), 756, 251)
        print(f"-- uji negatif kotak di atas bintang: "
              f"{'TERTANGKAP' if ok else 'GERBANG RUSAK'}")
        if not ok:
            gagal.append('uji negatif tumpang jangkar tidak tertangkap')
    for g in gagal:
        print('  GAGAL', g)
    print(f"CEK_LABEL_TUMPANG_JANGKAR: {'GAGAL' if gagal else 'LOLOS'} — "
          f"{len(diperiksa)} frame sampel, {len(gagal)} pelanggaran")
    tulis_hasil(args.hasil, ringkasan('cek_label_tumpang_jangkar', mesin,
                                      shots, gagal, diperiksa))
    return 1 if gagal else 0

if __name__ == '__main__':
    sys.exit(main())
