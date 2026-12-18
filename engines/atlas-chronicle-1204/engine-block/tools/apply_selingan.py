"""Apply the 37 fullscreen selingan (Skipper 2026-12-18 18.14; timing table by Muse) to data-shot/blokNN.json.
Source of truth in the repo: data/selingan.json {shot: [start_s, dur_s]}; --from-md rebuilds it from Muse's table (| Shot | Syarat | Durasi | Selingan | Mulai-selesai |...).
Fields written per shot: fullscreen_start, fullscreen_dur (seconds inside the shot). Any older boolean `fullscreen` is removed.
usage: python tools/apply_selingan.py [--from-md FILE] [--apply]"""
import json, os, re, sys, glob
ENG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JS = os.path.join(ENG, 'data', 'selingan.json')
SHOTS = os.path.join(ENG, '..', 'data-shot')
if '--from-md' in sys.argv:
    old = json.load(open(JS, encoding='utf-8')) if os.path.exists(JS) else {}
    md = open(sys.argv[sys.argv.index('--from-md') + 1], encoding='utf-8').read(); out = {}
    for m in re.finditer(r'^\|\s*(B\d+-\d+)\s*\|[^|]*\|[^|]*\|\s*([\d,\.]+)\s*\|\s*([\d,\.]+)\s*[–-]\s*([\d,\.]+)', md, re.M):
        a, b = float(m.group(3).replace(',', '.')), float(m.group(4).replace(',', '.'))
        out[m.group(1)] = [a, round(b - a, 1)] + (old.get(m.group(1), [])[2:])
    json.dump(out, open(JS, 'w', encoding='utf-8', newline='\n'), indent=1); print('selingan:', len(out))
sel = json.load(open(JS, encoding='utf-8')); done = 0; seen = set()
for f in sorted(glob.glob(os.path.join(SHOTS, 'blok*.json')) + glob.glob(os.path.join(SHOTS, 'prolog.json'))):
    raw = open(f, encoding='utf-8', newline='').read(); d = json.loads(raw); ch = False
    for x in d.get('shots', []):
        if x.get('kode') in sel:
            st, du = sel[x['kode']][:2]; seen.add(x['kode'])
            if len(sel[x['kode']]) > 2:
                if x.get('fullscreen_still') != sel[x['kode']][2]: ch = True
                x['fullscreen_still'] = sel[x['kode']][2]   # still chosen for the selingan (path relative to the asset root)
            if x.get('fullscreen_start') != st or x.get('fullscreen_dur') != du or 'fullscreen' in x: ch = True
            x['fullscreen_start'] = st; x['fullscreen_dur'] = du; x.pop('fullscreen', None)
        elif 'fullscreen_dur' in x: x.pop('fullscreen_dur'); x.pop('fullscreen_start', None); ch = True
    if ch and '--apply' in sys.argv:
        open(f, 'w', encoding='utf-8', newline='').write(json.dumps(d, ensure_ascii=False, indent=1).replace('\n', '\r\n')); done += 1
print('shot ditemukan', len(seen), 'dari', len(sel), '| tidak ketemu:', sorted(set(sel) - seen), '| file ditulis:', done)
