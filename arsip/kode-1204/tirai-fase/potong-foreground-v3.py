#!/usr/bin/env python3
"""Cutout foreground v3 — Dandolo mengikuti outline (tanpa border geometris).

Metode: rembg u2net_human_seg -> mask alpha -> simpan komponen terhubung
TERBESAR saja (Dandolo; pelaut kecil di kiri terbuang) -> isi lubang -> tutup
celah kecil -> feather tepi 1,2 px. Output: RGBA hasil crop ke bbox + padding.
Juga simpan pratinjau: mask mentah, mask bersih, dan cutout di atas latar
abu-abu + di atas kolase v2 (untuk QC mata).
"""
import os, sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi

WS = '../../..'
FG = os.path.join(WS, 'produksi-1204/tirai-fase/tirai-the-fall-foreground.png')
OUT = os.path.join(WS, 'produksi-1204/tirai-fase')
TMP = '/tmp/cutout-v3'
os.makedirs(TMP, exist_ok=True)

from rembg import remove, new_session
session = new_session('u2net_human_seg')
img = Image.open(FG).convert('RGB')
print('foreground:', img.size)
out = remove(img, session=session)  # RGBA
out.save(os.path.join(TMP, 'raw_human_seg.png'))
a = np.asarray(out.split()[3]).astype(np.float32)
print('alpha: min %.0f max %.0f mean %.1f' % (a.min(), a.max(), a.mean()))

# --- komponen terbesar ---
bin_mask = a > 10
lab, n = ndi.label(bin_mask)
print('komponen:', n)
sizes = ndi.sum_labels(bin_mask, lab, range(1, n + 1))
big = 1 + int(np.argmax(sizes))
print('komponen terbesar #%d: %.0f px (%.1f%% dari mask)' % (big, sizes[big - 1], 100 * sizes[big - 1] / bin_mask.sum()))
keep = lab == big
# isi lubang + tutup celah kecil
keep = ndi.binary_fill_holes(keep)
keep = ndi.binary_closing(keep, structure=np.ones((3, 3)), iterations=2)
# feather tepi
alpha = ndi.gaussian_filter(keep.astype(np.float32) * 255.0, 1.2)
alpha = np.clip(alpha, 0, 255).astype(np.uint8)
# pratinjau mask bersih
Image.fromarray(alpha).save(os.path.join(TMP, 'mask_bersih.png'))
# bbox + padding 8 px
ys, xs = np.where(alpha > 10)
x0, x1, y0, y1 = max(0, xs.min() - 8), min(img.width, xs.max() + 9), max(0, ys.min() - 8), min(img.height, ys.max() + 9)
print('bbox figur (asli 1792x1344): x %d-%d, y %d-%d -> %dx%d' % (x0, x1, y0, y1, x1 - x0, y1 - y0))
rgb = np.asarray(img)
rgba = np.dstack([rgb, alpha])
cut = Image.fromarray(rgba, 'RGBA').crop((x0, y0, x1, y1))
cut.save(os.path.join(OUT, 'tirai-the-fall-foreground-cutout.png'))
print('cutout OK:', cut.size, '-> tirai-the-fall-foreground-cutout.png')
# pratinjau: cutout di atas abu-abu gelap (cek tepi) + di atas kolase v2
grey = Image.new('RGBA', (1280, 720), (90, 85, 75, 255))
sc = 540 / cut.height
cw, ch = int(cut.width * sc), int(cut.height * sc)
prev = cut.resize((cw, ch), Image.LANCZOS)
grey.alpha_composite(prev, ((1280 - cw) // 2, (720 - ch) // 2))
grey.convert('RGB').save(os.path.join(TMP, 'preview_abu.png'))
print('preview abu OK: figur tampil %dx%d (%.0f%% tinggi frame)' % (cw, ch, 100 * ch / 720))
