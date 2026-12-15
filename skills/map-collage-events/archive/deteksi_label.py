#!/usr/bin/env python3
"""Deteksi teks label peta (gelap, ter-burn di base map) -> JSON kotak.
Usage: python3 deteksi_label.py BASE.png OUT.json"""
import json, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi


def main(base_path, out_path):
    hsv = np.asarray(Image.open(base_path).convert('RGB').convert('HSV')).astype(int)
    S, V = hsv[..., 1], hsv[..., 2]
    txt = (V < 80) & (S < 150)
    dens = ndi.uniform_filter(txt.astype(np.float32), 13)
    seed = (dens > 0.18) & txt
    grp = ndi.binary_dilation(seed, np.ones((9, 25)))
    lab, _ = ndi.label(grp)
    boxes = []
    for sl in ndi.find_objects(lab):
        y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
        h, w = y1 - y0, x1 - x0
        if 12 < h < 90 and w > 30:
            boxes.append([x0 - 4, y0 - 4, x1 + 4, y1 + 4])
    json.dump(boxes, open(out_path, 'w'))
    print(f'{len(boxes)} kotak -> {out_path}')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
