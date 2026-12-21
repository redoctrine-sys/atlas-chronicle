#!/usr/bin/env python3
"""Bukti kesetaraan piksel perf_layers lintas blok/level (review Sonnet
sambungan 2026-12-21): shot hatch syria, zara, region, tactical, war.
Render tiap shot flag mati vs menyala vs hit cache kedua, landscape
menyala; bandingkan md5 frame + cakupan gate poly_mask vs VectorMask.
Tanpa pengukuran kecepatan. Jalankan dengan venv engine:
  python tools/bukti_perf_layers.py [dir_out]"""
import hashlib, json, os, re, subprocess, sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SHOTS = {1: ['B1-05', 'B1-14'],          # hatch syria (region), zara hungary (tactical)
         8: ['B8-03', 'B8-06', 'B8-17'],  # tactical, war, region
         10: ['B10-05'],                  # war hatch normandy
         18: ['B18-07', 'B18-16']}        # tactical hatch-name, region
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/bukti-perf-layers'
plan = json.load(open(os.path.join(ROOT, 'shot_plan.json'), encoding='utf8'))
rows = {r['kode']: r for b in plan['blok'] for r in b['shots']}
gagal = []
for blok, kodes in sorted(SHOTS.items()):
    hasil = {}
    for nama, extra in (('mati', []),
                        ('menyala', ['--set', 'style.perf_layers={"cache_dir":"%s"}' % os.path.join(OUT, 'perf')]),
                        ('hit', ['--set', 'style.perf_layers={"cache_dir":"%s"}' % os.path.join(OUT, 'perf')])):
        out = os.path.join(OUT, 'blok%02d' % blok, nama)
        env = dict(os.environ, ONLY_SHOTS=','.join(kodes), LANDSCAPE='1')
        r = subprocess.run([sys.executable, os.path.join(ROOT, 'engine-block', 'block_engine.py'),
                            os.path.join(ROOT, 'engine-block', 'configs', 'blok%02d.json' % blok),
                            '--assets', os.environ.get('PERF_ASSETS', ROOT), '--out', out, '--times',
                            ','.join(str(rows[k]['offset_lokal_dtk'] + rows[k]['vo']['durasi_dtk'] * 0.62) for k in kodes)] + extra,
                           capture_output=True, text=True, env=env, timeout=1800, cwd=os.path.join(ROOT,'engine-block'))
        if r.returncode != 0:
            print('FAIL render blok', blok, nama, r.stdout[-2000:], r.stderr[-2000:]); gagal.append((blok, nama)); continue
        cov = {m.group(1): float(m.group(2)) for m in
               re.finditer(r'region v17 (\S+) .*?cakupan ([\d.]+)', r.stdout)}
        wash = {m.group(1): (int(m.group(2)), int(m.group(3))) for m in
                re.finditer(r'perf_layers (\S+) wash land px (\d+) coast px (\d+)', r.stdout)}
        cache = {m.group(1): (m.group(2), m.group(3)) for m in
                 re.finditer(r'perf_layers (\S+) base cache (hit|miss) fp (\S+)', r.stdout)}
        md5 = {}
        for kode in kodes:
            row = rows[kode]
            fi = round((row['offset_lokal_dtk'] + row['vo']['durasi_dtk'] * 0.62) * 30)
            f = os.path.join(out, 'f%05d.png' % fi)
            md5[kode] = hashlib.md5(open(f, 'rb').read()).hexdigest()[:12] if os.path.exists(f) else None
        hasil[nama] = (md5, cov, wash, cache)
    for kode in kodes:
        md5s = [hasil[n][0][kode] for n in ('mati', 'menyala', 'hit') if n in hasil]
        sama = len(md5s) == 3 and None not in md5s and len(set(md5s)) == 1
        cov_mati = hasil.get('mati', ({}, {}))[1].get(kode)
        cov_on = hasil.get('menyala', ({}, {}))[1].get(kode)
        wash = hasil.get('menyala', ({}, {}, {}))[2].get(kode)
        hit_fp = hasil.get('hit', ({}, {}, {}, {}))[3].get(kode); hit = hit_fp[0] if hit_fp else None
        fp_sama = hit_fp and hasil.get('menyala', ({}, {}, {}, {}))[3].get(kode, (None, None))[1] == hit_fp[1]
        print(kode, 'md5', md5s, 'identik' if sama else 'BEDA',
              '| cakupan poly_mask', cov_mati, 'VectorMask', cov_on,
              '| wash land/coast px', wash, '| cache hit kedua', hit)
        if not sama or (wash is not None and fp_sama and hit != 'hit') or (wash is not None and cov_on and wash[0] == 0):
            gagal.append(kode)
print('bukti_perf_layers:', 'PASS' if not gagal else 'FAIL %s' % gagal)
sys.exit(1 if gagal else 0)
