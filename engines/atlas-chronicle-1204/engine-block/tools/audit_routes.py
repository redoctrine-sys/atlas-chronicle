"""Route direction audit. Lists every route that starts/ends at a pin (<0.6 deg) as FROM -> TO with the shot narration,
so a human (Muse) can confirm the arrow points the way the narration says (army goes TO the captured city, tribute goes TO the overlord).
Usage: python tools/audit_routes.py <asset_root> [--md out.md]
Direction decided by Code vs narration 2026-12-18 is stored in data/route-direction-verified.json (shot -> [from, to]);
a route whose (from, to) pins differ from the verified pair is reported as CHANGED."""
import argparse, glob, json, math, os, sys
ENG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser(); ap.add_argument('assets'); ap.add_argument('--md'); a = ap.parse_args()
plan = {x['kode']: x for x in json.load(open(os.path.join(a.assets, 'shot_plan.json'), encoding='utf-8'))['baris']}
vp = os.path.join(ENG, 'data', 'route-direction-verified.json')
ver = json.load(open(vp, encoding='utf-8')) if os.path.exists(vp) else {}
def near(pt, pins):
    b = min(pins, key=lambda p: math.hypot(p[1] - pt[0], p[2] - pt[1]))
    return b[0], math.hypot(b[1] - pt[0], b[2] - pt[1])
rows, bad = [], 0
for f in sorted(glob.glob(os.path.join(os.path.dirname(ENG), 'data-shot', 'blok*.json'))):
    for s in json.load(open(f, encoding='utf-8'))['shots']:
        rs = ([s['route']] if s.get('route') else []) + (s.get('routes') or [])
        for r in rs:
            if not s.get('pins'): continue
            (fa, da), (fb, db) = near(r[1][0], s['pins']), near(r[1][-1], s['pins'])
            if da < 0.6 and db < 0.6 and fa != fb:
                key = s['kode'] + ':' + fa + '>' + fb
                st = 'ok' if key in ver.get(s['kode'], []) or ver.get(s['kode']) == [fa, fb] else 'UNVERIFIED'
                if st != 'ok': bad += 1
                rows.append((s['kode'], r[0], fa, fb, st, plan.get(s['kode'], {}).get('teks', '')[:140].replace('\n', ' ')))
out = ['| shot | kind | FROM | TO | status | narration |', '|---|---|---|---|---|---|'] + ['| %s | %s | %s | %s | %s | %s |' % r for r in rows]
txt = '\n'.join(out)
if a.md: open(a.md, 'w', encoding='utf-8').write(txt)
else: print(txt)
print('routes %d, unverified %d' % (len(rows), bad), file=sys.stderr)
