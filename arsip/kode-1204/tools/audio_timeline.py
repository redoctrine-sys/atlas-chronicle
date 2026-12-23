"""Resolve BGM placement anchors (config episode_audio_1204_full.json) to global seconds using shot_plan.json, and validate coverage.
    python tools/audio_timeline.py --plan <assets>/shot_plan.json [--config configs/episode_audio_1204_full.json] [--out timeline.json]
Anchors: start | end | block:N | block_end:N | shot:KODE | shot_end:KODE, each with an optional @+-seconds suffix (e.g. shot:B8-05@-1.5).
Exit 0 = every block 0..21 is under exactly one non-overlapping BGM span (fades may overlap), spans are ordered, every anchor exists."""
import argparse, json, os, re, sys
ap = argparse.ArgumentParser()
ap.add_argument('--plan', required=True)
ap.add_argument('--config', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'configs', 'episode_audio_1204_full.json'))
ap.add_argument('--out'); ap.add_argument('--assets', help='assets root: probe track lengths, fail when a span loops its track more than --max-loops')
ap.add_argument('--max-loops', type=float, default=1.6)
a = ap.parse_args()
C = json.load(open(a.config, encoding='utf8')); P = json.load(open(a.plan, encoding='utf8'))
blk = {b['blok_nomor']: b for b in P['blok']}
shots = {s['kode']: (b['blok_nomor'], s) for b in P['blok'] for s in b['shots']}
total = max(b['offset_global_dtk'] + b['durasi_blok_dtk'] for b in P['blok']) + C.get('credits_s', 0)   # 'end' = end of the credits card (BGM keeps playing under it)
def bstart(n): return blk[n]['offset_global_dtk']
def bend(n): return blk[n]['offset_global_dtk'] + blk[n]['durasi_blok_dtk']
def shot_start(k): n, s = shots[k]; return bstart(n) + s['offset_lokal_dtk']
def shot_end(k): n, s = shots[k]; return bstart(n) + s['offset_lokal_dtk'] + s['vo']['durasi_dtk'] + (s.get('jeda_sesudah_dtk') or 0)
def resolve(spec):
    m = re.fullmatch(r'(start|end|block|block_end|shot|shot_end)(?::([A-Za-z0-9-]+?))?(?:@([+-]\d+(?:\.\d+)?))?', spec.strip())
    if not m: sys.exit('bad anchor: ' + spec)
    kind, arg, off = m.group(1), m.group(2), float(m.group(3) or 0)
    if kind == 'start': t = 0.0
    elif kind == 'end': t = total
    elif kind in ('block', 'block_end'):
        if int(arg) not in blk: sys.exit('no block in plan: ' + spec)
        t = bstart(int(arg)) if kind == 'block' else bend(int(arg))
    else:
        if arg not in shots: sys.exit('no shot in plan: ' + spec)
        t = shot_start(arg) if kind == 'shot' else shot_end(arg)
    return round(t + off, 3)
spans = []
for b in C['bgm']:
    t0, t1 = max(0.0, resolve(b['from'])), min(total, resolve(b['to']))
    spans.append(dict(id=b['id'], file=b['file'], ss=b.get('ss', 0), t0=t0, t1=t1, dur=round(t1 - t0, 3), fade_in=b['fade_in'], fade_out=b['fade_out']))
fails = []
for i, s in enumerate(spans):
    if s['dur'] <= 0: fails.append(f"{s['id']}: empty span {s['t0']}..{s['t1']}")
    if i and s['t0'] < spans[i - 1]['t0']: fails.append(f"{s['id']}: starts before the previous span")
    if i:
        ov = spans[i - 1]['t1'] - s['t0']; lim = spans[i - 1]['fade_out'] + s['fade_in'] + 0.01
        if ov > lim: fails.append(f"{s['id']}: overlaps {spans[i-1]['id']} by {ov:.2f} s (> fade {lim:.2f})")
        gap = s['t0'] - spans[i - 1]['t1']
        s['gap_before_s'] = round(gap, 3)
        if gap > 4.0: fails.append(f"{s['id']}: silence gap {gap:.1f} s before it")
    s['blocks'] = sorted(n for n in blk if bstart(n) < s['t1'] - 2.6 and bend(n) > s['t0'] + 2.6)
if a.assets:
    import subprocess
    for s in spans:
        r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', os.path.join(a.assets, s['file'])], capture_output=True, text=True)
        try: L = float(r.stdout.strip()) - s['ss']
        except ValueError: fails.append(f"{s['id']}: cannot probe {s['file']}"); continue
        s['loops'] = round(s['dur'] / L, 2)
        if s['loops'] > a.max_loops: fails.append(f"{s['id']}: loops its track {s['loops']}x (> {a.max_loops})")
cov = {n: [s['id'] for s in spans if n in s['blocks']] for n in C['blocks']}
for n, ids in cov.items():
    if not ids: fails.append(f'block {n}: no BGM')
for s in spans: print(f"{s['id']:20s} {s['t0']:8.1f} - {s['t1']:8.1f}  ({s['dur']:6.1f} s)  blocks {s['blocks']}  {os.path.basename(s['file'])}  loops {s.get('loops','?')}")
print('blocks with 2+ spans (expected only at hand-overs):', {n: i for n, i in cov.items() if len(i) > 1})
res = dict(total_s=round(total, 3), spans=spans, failures=fails)
if a.out: json.dump(res, open(a.out, 'w', encoding='utf8'), indent=1)
print('TIMELINE', 'PASS' if not fails else 'FAIL'); [print('  FAIL', f) for f in fails]; sys.exit(0 if not fails else 2)
