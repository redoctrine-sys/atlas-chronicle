#!/usr/bin/env python3
"""Per-frame pixel diff of two frame folders (PNG f%05d) with 'expected-change' regions taken from the engine_report.json of both.
Usage: python diff_report.py <ref_dir> <new_dir> <ref_report_dir> <new_report_dir> <regions: ocean|labels|panel|all>
Prints frames, total diff px, px outside the allowed regions (must be ~0). Regions (map-area coords, +pad): ocean boxes, label boxes (+pin rings
+leader zone) of both runs, still panel rect."""
import sys, os, json, numpy as np
from PIL import Image
ref, new, rr, nr, what = sys.argv[1:6]; PAD = 24
R = json.load(open(rr + '/engine_report.json')); Nn = json.load(open(nr + '/engine_report.json'))
def regions(fi):
    out = []
    for rep in (R, Nn):
        fr = rep['frames'].get(str(fi)); 
        if not fr: continue
        if what in ('ocean', 'all'): out += [o['rect'] for o in fr['ocean']]
        if what in ('labels', 'all'): out += [l['rect'] for l in fr['labels']] + [[p['x'] - 20, p['y'] - 20, p['x'] + 20, p['y'] + 20] for p in fr['pins']]
        if what in ('panel', 'all') and fr.get('panel'): out.append(fr['panel'])
    return out
tot = outside = nfr = chg = 0
for f in sorted(os.listdir(ref)):
    if not f.endswith('.png'): continue
    a = np.asarray(Image.open(os.path.join(ref, f)).convert('RGB')).astype(int); b = np.asarray(Image.open(os.path.join(new, f)).convert('RGB')).astype(int)
    m = np.abs(a - b).max(2) > 0; allow = np.zeros_like(m)
    for x0, y0, x1, y1 in regions(int(f[1:6])):
        allow[max(int(y0) - PAD, 0):max(int(y1) + PAD, 0), max(int(x0) - PAD, 0):max(int(x1) + PAD, 0)] = True
    t = int(m.sum()); o = int((m & ~allow).sum()); tot += t; outside += o; nfr += 1; chg += t > 0
print(f'regions={what}: frames {nfr}, frames changed {chg}, diff px {tot}, outside allowed regions {outside}')
