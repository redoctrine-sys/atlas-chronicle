"""Frame-by-frame comparison of two render dirs (reference vs new). Same file names (fNNNNN.png) are compared.
    python compare_frames.py <ref_dir> <new_dir> [--mean-max 0.5] [--px-max 24]
Pass = for every frame: mean absolute difference <= mean-max (0-255 scale) and the share of pixels differing by more than 24 levels <= px-share (default 0.2 %).
Prints a table; exit 0 = all pass, 2 = a frame differs or is missing."""
import argparse, glob, os, sys
import numpy as np
from PIL import Image
ap = argparse.ArgumentParser(); ap.add_argument('ref'); ap.add_argument('new'); ap.add_argument('--mean-max', type=float, default=0.5); ap.add_argument('--px-share', type=float, default=0.2)
a = ap.parse_args(); bad = 0
for f in sorted(glob.glob(os.path.join(a.ref, 'f*.png'))):
    n = os.path.join(a.new, os.path.basename(f))
    if not os.path.exists(n): print('MISSING', os.path.basename(f)); bad += 1; continue
    A = np.asarray(Image.open(f).convert('RGB'), np.int16); B = np.asarray(Image.open(n).convert('RGB'), np.int16)
    if A.shape != B.shape: print('SIZE', os.path.basename(f), A.shape, B.shape); bad += 1; continue
    D = np.abs(A - B).max(axis=2); mean = float(D.mean()); share = float((D > 24).mean() * 100)
    ok = mean <= a.mean_max and share <= a.px_share; bad += (not ok)
    print('%s mean %.3f  px>24 %.3f%%  %s' % (os.path.basename(f), mean, share, 'ok' if ok else 'DIFF'))
print('RESULT', 'PASS' if not bad else 'FAIL (%d)' % bad); sys.exit(0 if not bad else 2)
