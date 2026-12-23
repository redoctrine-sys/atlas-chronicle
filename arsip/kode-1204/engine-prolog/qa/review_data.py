"""Review data-shot/*.json (Muse-authored per-shot data) against shot_plan.json and Cliopatria.
Usage: python review_data.py <engine_root> <cliopatria.geojson> [out.json]
Checks: shot count/order/code per block, schema, colours, pins inside the camera view, act/grey names vs Cliopatria polities
valid at the shot year, polity colours vs palet-polity.json, still/panel consistency with shot_plan, caption for panel shots, route points in view,
hatch / card values, notes ('catatan') summary. Exit 0 always; writes a report (errors = must fix, warnings = Muse to confirm)."""
import sys, os, json, glob, math, re
root, clio_path = sys.argv[1], sys.argv[2]; out = sys.argv[3] if len(sys.argv) > 3 else None
plan = json.load(open(os.path.join(root, 'shot_plan.json'), encoding='utf8'))
pal = json.load(open(os.path.join(root, 'data-shot', 'palet-polity.json'), encoding='utf8'))
MW, MH = 1120, 623
clio = json.load(open(clio_path, encoding='utf8'))
CL = []   # (name, from, to)
for f in clio['features']:
    p = f['properties']
    if p.get('Type') == 'POLITY': CL.append((p['Name'], p['FromYear'], p['ToYear']))
CLN = {}
for n, a, b in CL: CLN.setdefault(n, []).append((a, b))
def valid(name, year): return any(a <= year <= b for a, b in CLN.get(name, []))
def year_of(s):
    m = re.search(r'\d{4}', s or ''); return int(m.group(0)) if m else None
def view(cam):
    clon, clat, vw = cam; vh = vw * math.cos(math.radians(40)) * MH / MW
    return clon - vw / 2, clon + vw / 2, clat - vh / 2, clat + vh / 2
KINDS_V5 = ('sea', 'land', 'call', 'plan'); KINDS = KINDS_V5 + ('raid', 'flight', 'envoy', 'tribute', 'return', 'march')
errors, warns, notes = [], [], []
files = [('prolog', 'prolog.json', 0)] + [('blok%02d' % n, 'blok%02d.json' % n, n) for n in range(2, 22)]
blocks = {b['blok_nomor']: b for b in plan['blok']}
tot = 0
for tag, fn, bn in files:
    p = os.path.join(root, 'data-shot', fn)
    if not os.path.exists(p): errors.append(f'{tag}: file missing'); continue
    d = json.load(open(p, encoding='utf8')); sh = d['shots']; ref = blocks[bn]['shots']
    if len(sh) != len(ref): errors.append(f'{tag}: {len(sh)} shots, shot_plan has {len(ref)}')
    for i, s in enumerate(sh):
        tot += 1; r = ref[i] if i < len(ref) else None; k = s.get('kode', f'{tag}#{i}')
        if r and s.get('kode') != r['kode']: errors.append(f'{k}: code order differs from shot_plan ({r["kode"]})');
        year = year_of(r['tahun_layar']) if r else None
        cam = s.get('cam')
        if not (isinstance(cam, list) and len(cam) == 3 and all(isinstance(x, (int, float)) for x in cam)): errors.append(f'{k}: cam malformed {cam}'); continue
        if cam[2] <= 0: errors.append(f'{k}: cam width <= 0')
        lo0, lo1, la0, la1 = view(cam)
        world = s.get('world')
        for pin in s.get('pins', []):
            if len(pin) != 5: errors.append(f'{k}: pin malformed {pin}'); continue
            nm, lon, lat, col, side = pin
            if side not in ('l', 'r'): errors.append(f'{k}: pin {nm} side {side}')
            if not (isinstance(col, list) and len(col) == 3 and all(0 <= c <= 255 for c in col)): errors.append(f'{k}: pin {nm} colour {col}')
            if not world and not (lo0 - 0.5 <= lon <= lo1 + 0.5 and la0 - 0.5 <= lat <= la1 + 0.5):
                warns.append(f'{k}: pin {nm} ({lon},{lat}) outside camera view {cam}')
        for key in ('act', 'grey'):
            for n in s.get(key, []):
                if not world and year and not valid(n, year) and n not in pal:
                    warns.append(f'{k}: {key} "{n}" not a Cliopatria polity in {year} and not in palet-polity')
                elif n not in pal and not world: warns.append(f'{k}: {key} "{n}" has no colour in palet-polity.json')
        rts = ([s['route']] if 'route' in s else []) + s.get('routes', [])
        for rt in rts:
            if len(rt) != 2 or rt[0] not in KINDS: errors.append(f'{k}: route kind {rt[0] if rt else rt}'); continue
            if rt[0] not in KINDS_V5: warns.append(f'{k}: route kind "{rt[0]}" has no style in Block 1 v5 (engine needs colour/dash rules)')
            for lon, lat in rt[1]:
                if not world and not (lo0 - 2 <= lon <= lo1 + 2 and la0 - 2 <= lat <= la1 + 2): warns.append(f'{k}: route point ({lon},{lat}) far outside view'); break
        if s.get('panel') == 'still':
            if r and not r['still'].get('file'): warns.append(f'{k}: panel=still but shot_plan has no still file')
            if not s.get('caption'): errors.append(f'{k}: panel=still without caption')
        elif r and r['still'].get('file'): warns.append(f'{k}: shot_plan has a still ({r["still"]["file"].split("/")[-1]}) but data has no panel')
        if s.get('hatch') not in (None, 'syria'): warns.append(f'{k}: hatch "{s["hatch"]}" (engine knows: syria)')
        if s.get('card') not in (None, 'noships', 'contract', 'arrived', 'debt'): warns.append(f'{k}: card "{s["card"]}" has no content definition (engine has 4 hard-coded cards)')
        if s.get('catatan'): notes.append(f'{k}: {s["catatan"][:140]}')
rep = dict(shots=tot, errors=errors, warnings=warns, uncertain_notes=len(notes))
print('shots', tot, '| errors', len(errors), '| warnings', len(warns), '| shots with catatan', len(notes))
for e in errors[:40]: print('ERROR', e)
from collections import Counter
print(Counter(re.sub(r'^\S+: ', '', w).split('"')[0].split('(')[0][:40] for w in warns).most_common(8))
if out: json.dump(dict(rep, notes=notes), open(out, 'w', encoding='utf8'), indent=1, ensure_ascii=False)
