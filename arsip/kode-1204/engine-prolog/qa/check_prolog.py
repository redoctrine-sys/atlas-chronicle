#!/usr/bin/env python3
"""Per-frame gate for prolog engine output (reads engine_report.json written with --frames/--times/--sheet-frames).
Checks (map area only):  G1 no visible ocean label cut by frame edge / covered by the still panel (K19)
                         G2 no label box covers another label's pin ring     G3 no label overlaps another label
                         G4 every label box inside map area (4 px safe margin)
                         G5 no label/pin under the visible still panel
Usage: python check_prolog.py <out_dir_with_engine_report.json>   (exit 1 on any failure)"""
import json, sys
rep = json.load(open(sys.argv[1].rstrip('/') + '/engine_report.json')); MW, MH = rep['map_size']; fail = {}
def ov(a, b, m=0): return not (a[2] + m <= b[0] or b[2] + m <= a[0] or a[3] + m <= b[1] or b[3] + m <= a[1])
def ring(rc, x, y, r): nx = min(max(x, rc[0]), rc[2]); ny = min(max(y, rc[1]), rc[3]); return (nx - x) ** 2 + (ny - y) ** 2 < r * r
for fi, fr in sorted(rep['frames'].items(), key=lambda kv: int(kv[0])):
    for o in fr['ocean']:
        rc = o['rect']
        if o['alpha'] < 0.02: continue
        if rc[0] < 0 or rc[1] < 0 or rc[2] > MW or rc[3] > MH: fail.setdefault('G1 ocean cut by frame edge', []).append((fi, rc, o['alpha']))
        if fr.get('panel') and ov(rc, fr['panel']) and o['alpha'] > (1 - fr.get('panel_alpha', 1)) + 0.02: fail.setdefault('G1 ocean under panel', []).append((fi, rc, o['alpha']))
    L = fr['labels']
    for p in fr['pins']:
        if fr.get('panel') and fr.get('panel_alpha', 0) > 0.3 and ov([p['x'] - 10, p['y'] - 10, p['x'] + 10, p['y'] + 10], fr['panel']): fail.setdefault('G5 pin under still panel', []).append((fi, p['text']))
    for k, a in enumerate(L):
        rc = a['rect']
        if rc[0] < 4 or rc[1] < 4 or rc[2] > MW - 4 or rc[3] > MH - 4: fail.setdefault('G4 label outside safe area', []).append((fi, a['text']))
        if fr.get('panel') and fr.get('panel_alpha', 0) > 0.3 and ov(rc, fr['panel']): fail.setdefault('G5 label under still panel', []).append((fi, a['text']))
        for p in fr['pins']:
            if p['text'] != a['text'] and ring(rc, p['x'], p['y'], p['r']): fail.setdefault('G2 label over other pin', []).append((fi, a['text'], p['text']))
        for b in L[k + 1:]:
            if ov(rc, b['rect']): fail.setdefault('G3 label overlaps label', []).append((fi, a['text'], b['text']))
n = sum(len(v) for v in fail.values()); frames = len(rep['frames'])
for k, v in fail.items(): print(f'FAIL {k}: {len(v)}', v[:4])
print(f'frames checked {frames}; failures {n}'); sys.exit(1 if n else 0)
