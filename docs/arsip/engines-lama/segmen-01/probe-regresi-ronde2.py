#!/usr/bin/env python3
"""Probe regresi builder ronde 2 segmen-01 (2026-12-11).

Membandingkan builder LAMA vs BARU pada tiga konfigurasi:
  pilot  — plan pilot (tanpa MC_PLAN), prolog roll-call
  30s    — adapter uji-30s-opus (PROLOG_END=0, tanpa pin)
  segmen — plan segmen-01 via env-segmen-01-v2.sh
Keluaran JSON: sha CAM_KEYS + sha tiap frame sampel + RAIL_STATE (mode,
hist_ids, kini) + offset loctag beku. Deterministik: frame() + _label_vis
di-cache per proses; tiap mode dijalankan dalam proses terpisah.

Jalankan:
  MODE=pilot python3 probe-regresi-ronde2.py --out probe-pilot-lama.json
  MODE=30s   python3 probe-regresi-ronde2.py --out probe-30s-lama.json
  source env-segmen-01-v2.sh; MODE=segmen python3 probe-regresi-ronde2.py --out probe-segmen-lama.json
"""
import argparse, hashlib, json, os, sys

MODE = os.environ.get('MODE', 'segmen')
HERE = os.path.dirname(os.path.abspath(__file__))
OUT_ARG = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else ''
OUT_ABS = os.path.abspath(OUT_ARG) if OUT_ARG else ''
sys.path.insert(0, '../external/map-collage')
os.chdir('../external/map-collage')

if MODE == '30s':
    sys.path.insert(0, '../uji-30s-opus/skrip')
    import anim_30s_opus as A
    TIMES = [0.5, 5.0, 10.0, 15.0, 20.0, 25.0, 29.5]
elif MODE == 'pilot':
    for v in ('MC_PLAN', 'MC_SHOTPLAN', 'MC_T_END', 'MC_NAMA', 'MC_STILL_DIR',
              'MC_LABEL_DINAMIS', 'MC_LABEL_DINAMIS_DETAIL', 'MC_TEKS_PANEL'):
        os.environ.pop(v, None)
    import anim_3menit as A
    TIMES = [0.5, 21.5, 25.45, 30.5, 45.0, 50.0, 56.0, 60.0, 65.0, 67.5, 69.5,
             74.0, 80.0, 95.0, 120.0, 170.0, 179.5]
else:
    import anim_3menit as A
    TIMES = [0.5, 21.5, 25.45, 30.5, 45.0, 50.0, 56.0, 60.0, 65.0, 67.5, 69.5,
             74.0, 80.0, 95.0, 120.0, 170.0, 179.5]

ap = argparse.ArgumentParser()
ap.add_argument('--out', required=True)
ap.add_argument('--times', default='')
args = ap.parse_args()
if args.times:
    TIMES = [float(x) for x in args.times.split(',') if x.strip()]

print('init...', flush=True)
A.build_prolog_tiles()
A.build_panel_pieces()
A.build_dyn_intervals()
A.build_cards()
A.CAM_KEYS = A.build_camera_keys()
A.cek_marker_di_balik_panel()
print('camera keys:', len(A.CAM_KEYS), flush=True)

cam_sha = hashlib.sha256(json.dumps(A.CAM_KEYS, sort_keys=True).encode()).hexdigest()
out = {'mode': MODE, 'builder_sha256': hashlib.sha256(
    open('../external/map-collage/anim_3menit.py', 'rb').read()).hexdigest(),
       'rail2_sha256': hashlib.sha256(
    open('../../../skills/map-collage-events/scripts/rail2.py', 'rb').read()).hexdigest(),
       'cam_keys_sha256': cam_sha, 'cam_keys_n': len(A.CAM_KEYS),
       'prolog_rollcall': A.PROLOG_ROLLCALL, 'prolog_end': A.PROLOG_END,
       'pin_in_plan': {k: v for k, v in sorted(A.PIN_IN_PLAN.items())},
       'frames': {}, 'loctag_off': {}}
for t in TIMES:
    fi = int(round(t * A.FPS))
    im = A.frame(fi)
    rs = dict(A.RAIL_STATE)
    out['frames'][str(t)] = {
        'fi': fi,
        'sha256': hashlib.sha256(im.tobytes()).hexdigest(),
        'rail': {'mode': rs.get('mode'), 'kini': rs.get('kini'),
                 'hist_ids': rs.get('hist_ids'),
                 'rows_last': list(rs.get('rows', [])[-1]) if rs.get('rows') else None}}
    print('  t=%.2f fi=%d sha=%s mode=%s hist=%s' % (
        t, fi, out['frames'][str(t)]['sha256'][:12], rs.get('mode'), rs.get('hist_ids')), flush=True)
out['loctag_off'] = {str(k): v for k, v in sorted(A._LOCTAG_OFF.items(), key=lambda kv: str(kv[0]))}
out['loctag_hidden'] = sorted(str(x) for x in A._LOCTAG_HIDDEN)
json.dump(out, open(OUT_ABS, 'w'), indent=1, ensure_ascii=False, sort_keys=True)
print('TULIS', OUT_ABS, flush=True)
