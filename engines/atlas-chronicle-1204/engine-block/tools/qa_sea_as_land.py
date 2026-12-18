"""QA gate: deep sea read as land ("trees in the sea").

For every non-world shot of every block it builds the same Terrarium view the block engine builds, runs mapstyle land_mask(),
and counts land pixels that sit on deep water (blurred DEM < -DEEP_M). Trees (tactical) and land wash (region/war) are placed on
that land mask, so any such pixel is a sea area that will get trees / land colour. Gate = 0 px (tolerance TOL_FRAC of the frame).

Also measures the pre-fix result (plain cubic DEM resample) so the effect of the anti-ringing fix is visible per shot.

  python tools/qa_sea_as_land.py --tiles <terrarium root> [--blocks 01,08] [--out report.json] [--only B1-16,B3-01]
Exit code 2 if any shot fails the gate (so it can run before a full render).
"""
import argparse, json, math, os, sys, time
import numpy as np, cv2
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__)); EB = os.path.dirname(HERE)
DEEP_M = 20.0          # water deeper than this must never be land
TOL_FRAC = 1e-4        # allowed land-on-deep-water share of the frame (specks, river mouths)
TERR_SEEDS = [(18, 34), (34, 43), (-9, 40), (34, 27), (37, 46), (5, 38), (25, 35), (-12, 45), (0, 60)]   # same list as block_engine.TERR_SEEDS

ap = argparse.ArgumentParser()
ap.add_argument('--tiles', required=True, help='Terrarium tile root ({z}/{x}/{y}.png, missing tiles are downloaded)')
ap.add_argument('--blocks', default='', help='comma list of block numbers (default: all configs/blokNN.json)')
ap.add_argument('--only', default='', help='comma list of shot codes')
ap.add_argument('--out', default='')
ap.add_argument('--dump', default='', help='folder: write <shot>_bad.png (red = land on deep water, blue = land mask edge) for every failing shot')
ap.add_argument('--no-legacy', action='store_true', help='skip the pre-fix comparison')
a = ap.parse_args()

sys.path.insert(0, EB); sys.path.insert(0, os.path.join(EB, 'mapstyle'))
import mapstyle.terrarium as TM
TM.setup(3136, 1764, a.tiles, os.path.join(EB, 'mapstyle', 'fonts'), 2)   # same working size / supersample as the v17 block engine
E = TM.E
straits = json.load(open(os.path.join(EB, 'mapstyle', 'straits.json'), encoding='utf8'))

def deep_water_bad(land, elev):
    return E.sea_as_land(land, elev, E.S)

def legacy_elev(v):
    return cv2.resize(v.mos[v.cy:v.cy + v.ch, v.cx:v.cx + v.cw], (E.W, E.H), interpolation=cv2.INTER_CUBIC)

only = set(filter(None, a.only.split(',')))
blocks = [b for b in a.blocks.split(',') if b] or sorted(f[4:6] for f in os.listdir(os.path.join(EB, 'configs')) if f.startswith('blok') and f.endswith('.json'))
rows, seen = [], {}
for b in blocks:
    cfg = json.load(open(os.path.join(EB, 'configs', f'blok{b}.json'), encoding='utf8'))
    data = json.load(open(os.path.join(os.path.dirname(EB), cfg['inputs']['data_shot']), encoding='utf8'))
    rule = {**dict(region_min_km=1500, war_max_km=150), **cfg.get('style', {}).get('level_rule', {})}
    pan = cfg.get('panel', {}).get('pan_margin', 0.2)
    E.CARVE_DEFAULT[:] = [(c['pts'], c['width_km']) for c in (straits[x] if isinstance(x, str) else x for x in cfg.get('style', {}).get('carve_straits', []))]
    for s in data['shots']:
        if s.get('world') or (only and s['kode'] not in only): continue
        cam = s['cam']; wkm = cam[2] * 111.32 * math.cos(math.radians(cam[1]))
        lvl = s.get('level') or ('region' if wkm >= rule['region_min_km'] else ('war' if wkm < rule['war_max_km'] else 'tactical'))
        key = (tuple(cam), lvl, pan, json.dumps(cfg.get('style', {}).get('carve_straits', [])))
        if key in seen: rows.append({**seen[key], 'kode': s['kode'], 'same_as': seen[key]['kode']}); continue
        t0 = time.time(); v = TM.make_view(cam, pan, lvl)
        r = dict(kode=s['kode'], block=b, level=lvl, cam=cam)
        for tag, el in [('new', v.elev)] + ([] if a.no_legacy else [('old', legacy_elev(v))]):
            v.elev = el; E.DEEP_SEA_KEEP = (tag == 'new'); land = v.land_mask(TERR_SEEDS, None); bad = deep_water_bad(land, el)
            r[tag + '_px'] = int(bad.sum()); r[tag + '_frac'] = float(bad.mean())
            if a.dump and tag == 'new' and bad.mean() > TOL_FRAC:
                os.makedirs(a.dump, exist_ok=True); im = np.where(land[..., None], np.array([200, 200, 190], np.uint8), np.array([120, 150, 190], np.uint8)).astype(np.uint8)
                im = np.ascontiguousarray(im); im[bad] = (0, 0, 255); ys, xs = np.nonzero(bad)
                cv2.imwrite(os.path.join(a.dump, s['kode'] + '_bad.png'), cv2.resize(im, (1568, 882), interpolation=cv2.INTER_AREA if False else cv2.INTER_NEAREST))
                r['bbox'] = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
        r['pass'] = r['new_frac'] <= TOL_FRAC; r['sec'] = round(time.time() - t0, 1)
        seen[key] = r; rows.append(r)
        print('%-7s %-8s new %8d px (%.4f%%) old %s  %s' % (r['kode'], lvl, r['new_px'], 100 * r['new_frac'], ('%8d' % r['old_px']) if 'old_px' in r else '   -   ', 'ok' if r['pass'] else 'FAIL'), flush=True)
        E.DEEP_SEA_KEEP = True; v.mos = None; v.elev = None
bad = [r for r in rows if not r['pass']]
fixed = [r for r in rows if r.get('old_frac', 0) > TOL_FRAC and r['pass']]
print('\nshots %d, fail %d, fixed by anti-ringing %d: %s' % (len(rows), len(bad), len(fixed), ', '.join(r['kode'] for r in fixed)))
if bad: print('STILL FAILING:', ', '.join(r['kode'] for r in bad))
if a.out: json.dump(rows, open(a.out, 'w'), indent=1)
sys.exit(2 if bad else 0)
