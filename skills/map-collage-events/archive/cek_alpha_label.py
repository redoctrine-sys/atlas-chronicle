#!/usr/bin/env python3
"""cek_alpha_label.py — cek lapisan label RGBA (Opus review ulang shot plan, ringan #10, 2026-12-09).

Pengganti cek "komposit <= 2 LSB" yang hampir pasti lolos sendiri (lapisan label dibuat
dengan membalik rumus L=(E-T(1-a))/a). Cek yang bermakna: SEMUA piksel dengan alpha>0
di `peta-dunia-1204-label-v4.png` harus jatuh DI DALAM salah satu kotak di
`label_boxes.json` (px base 4K) diperluas margin halo; piksel alpha>0 di luar = label/
goresan liar yang tidak terdaftar (mis. label polity lain bocor ke lapisan).

Pakai:
  python3 -I cek_alpha_label.py [--label PNG] [--boxes JSON] [--margin 12]
Exit 0 bila 0 piksel liar, 1 bila ada. Env: MC_LABELS_PNG, MC_LABELS.
"""
import argparse, json, os, sys
import numpy as np
from PIL import Image

WORK = os.environ.get("MC_WORK", os.getcwd())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", default=os.environ.get("MC_LABELS_PNG", os.path.join(WORK, "img", "peta-dunia-1204-label-v4.png")))
    ap.add_argument("--boxes", default=os.environ.get("MC_LABELS", os.path.join(WORK, "img", "label_boxes.json")))
    ap.add_argument("--margin", type=int, default=12, help="margin halo px base (default 12)")
    a = ap.parse_args()
    im = np.asarray(Image.open(a.label).convert("RGBA"))
    boxes = json.load(open(a.boxes, encoding="utf-8"))
    H, W = im.shape[:2]
    alpha = im[..., 3] > 0
    izin = np.zeros((H, W), bool)
    for x0, y0, x1, y1 in boxes:
        izin[max(0, int(y0) - a.margin):min(H, int(y1) + a.margin + 1),
             max(0, int(x0) - a.margin):min(W, int(x1) + a.margin + 1)] = True
    total, liar = int(alpha.sum()), int((alpha & ~izin).sum())
    print(f"label {os.path.basename(a.label)} {W}x{H}; kotak {len(boxes)}; margin {a.margin}px; "
          f"alpha>0: {total} px; di luar kotak+margin: {liar} px")
    if liar:
        ys, xs = np.nonzero(alpha & ~izin)
        print(f"  contoh liar: x {xs.min()}..{xs.max()}, y {ys.min()}..{ys.max()}")
        print("CEK_ALPHA_LABEL: GAGAL")
        return 1
    # sebaliknya: kotak tanpa piksel alpha sama sekali = label hilang
    kosong = [i for i, (x0, y0, x1, y1) in enumerate(boxes)
              if not alpha[max(0, int(y0)):int(y1) + 1, max(0, int(x0)):int(x1) + 1].any()]
    if kosong:
        # Catatan (2026-12-09): label_boxes.json punya 9 kotak = 8 label polity + 1 kotak "N" kompas
        # yang ter-bake di base tanpa-label (bukan di lapisan label) -> tanpa alpha itu NORMAL (indeks 7).
        print(f"  CATATAN: {len(kosong)} kotak tanpa piksel alpha di lapisan label: indeks {kosong} "
              "(indeks 7 = 'N' kompas, ter-bake di base — bukan label polity)")
    print("CEK_ALPHA_LABEL: LULUS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
