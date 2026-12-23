#!/usr/bin/env python3
"""fix_shields.py - terapkan keputusan Skipper 2026-12-18 ke data-shot (shield tokoh dicabut).
Per shield: negara -> dipindah ke ibu kota bila ibu kota ada di bingkai, kalau tidak dicabut;
pasukan (nama pasukan, atau VO ada kata pasukan/aksi perang) -> tetap; tokoh tanpa aksi -> dicabut.
Dry-run default; --apply menulis data-shot dan data/shield-removed.json.
Pakai: python tools/fix_shields.py --assets <ep_assets> [--apply]
"""
import argparse, glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import preflight as P

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--assets', required=True); ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    plan = P.jload(os.path.join(a.assets, 'shot_plan.json'))
    rows = {r['kode']: r for r in plan['baris']}
    kinds = P.jload(os.path.join(P.ENG, 'data', 'shield-kinds.json'))
    dsdir = os.path.join(P.ENG, '..', 'data-shot')
    stats = dict(total=0, dicabut=0, jadi_negara=0, jadi_pasukan=0, tetap_pasukan_asli=0)
    log = []; touched = {}; d_changed_legend = []
    for f in sorted(glob.glob(os.path.join(dsdir, 'blok*.json'))):
        d = P.jload(f); changed = False
        for s in d['shots']:
            sh = s.get('shields') or []
            if not sh:
                if 'legend' in s and any(re.search(r'shield', r_, re.I) for r_ in s['legend']):   # legenda shield tanpa shield
                    lg = [r_ for r_ in s['legend'] if not re.search(r'shield', r_, re.I)]
                    if lg: s['legend'] = lg
                    else: s.pop('legend')
                    d_changed_legend.append(s['kode']); touched[f] = d
                continue
            txt = (rows.get(s['kode']) or {}).get('teks', '')
            army = bool(P.ARMY_RE.search(txt) or P.WAR_VERB_RE.search(txt))
            keep = []; gone = []; kinds_kept = set()
            for x in sh:
                stats['total'] += 1
                kd = P.classify_shield(x[0], txt)
                if x[0] in (kinds.get('cabut_manual', {}).get(s['kode']) or []): kd = 'cabut-manual'
                if kd == 'negara':
                    cap = kinds['negara'][x[0]]
                    vb = P.view_box(s['cam']) if s.get('cam') else None
                    if cap and vb and vb[0] <= cap[0] <= vb[2] and vb[1] <= cap[1] <= vb[3]:
                        y = list(x); y[1], y[2] = cap[0], cap[1]; keep.append(y); kinds_kept.add('negara'); stats['jadi_negara'] += 1
                    else:
                        gone.append((x[0], 'negara tanpa ibu kota pasti/di luar bingkai')); 
                elif kd == 'pasukan':
                    x = list(x)
                    blk = [b_ for b_ in ((s.get('war') or {}).get('blocks') or []) if b_.get('kind') in ('army', 'fleet', 'garrison') and b_.get('lon') is not None]
                    if blk and s.get('cam'):   # Skipper: shield pasukan mengikuti posisi pasukan -> geser ke blok pasukan sewarna terdekat bila lebih jauh dari batas
                        import math
                        lim = min(P.ARMY_KM, 0.12 * s['cam'][2] * 111.32 * math.cos(math.radians(s['cam'][1])))
                        dk = lambda b_: math.hypot((x[1] - b_['lon']) * 111.32 * math.cos(math.radians(x[2])), (x[2] - b_['lat']) * 110.57)
                        same = [b_ for b_ in blk if list(b_.get('color') or []) == list(x[3][0])] or blk
                        nb = min(same, key=dk)
                        if dk(nb) > lim:
                            x[1] = round(nb['lon'], 4); x[2] = round(nb['lat'] + nb.get('len_km', 3) * 0.3 / 110.57, 4); stats['digeser_ke_pasukan'] = stats.get('digeser_ke_pasukan', 0) + 1
                    keep.append(x); kinds_kept.add('pasukan'); stats['jadi_pasukan'] += 1
                else:
                    gone.append((x[0], 'dicabut manual (keputusan Skipper)' if kd == 'cabut-manual' else 'tokoh tanpa aksi perang/pasukan'))
            if gone:
                stats['dicabut'] += len(gone); changed = True
                r = rows.get(s['kode']) or {}
                log.append(dict(shot=s['kode'], dicabut=[g[0] for g in gone], alasan=[g[1] for g in gone], tersisa=[k[0] for k in keep],
                                panel=s.get('panel'), still_file=(r.get('still') or {}).get('file'), vo=txt[:120]))
            if keep != sh: changed = True
            if keep: s['shields'] = keep
            else: s.pop('shields', None)
            if changed and 'legend' in s:
                lg = []
                for row in s['legend']:
                    if re.search(r'shield', row, re.I):
                        if not keep: continue
                        row = 'Shield = ' + ('state (capital)' if kinds_kept == {'negara'} else 'army' if kinds_kept == {'pasukan'} else 'state (capital) / army')
                    lg.append(row)
                if lg: s['legend'] = lg
                else: s.pop('legend')
        if changed:
            touched[f] = d
    print(json.dumps(stats, ensure_ascii=False)); print('shot berubah:', len(log), '| legenda shield tanpa shield dibuang:', d_changed_legend)
    if a.apply:
        for f, d in touched.items():
            with open(f, 'w', encoding='utf-8', newline='\n') as fh:
                fh.write(json.dumps(d, ensure_ascii=False, indent=1) + '\n')
        if log:   # gabung ke log pencabutan yang ada (per shot), jangan timpa
            lp = os.path.join(P.ENG, 'data', 'shield-removed.json')
            cur = P.jload(lp) if os.path.exists(lp) else dict(stats={}, shots=[])
            byk = {x['shot']: x for x in cur['shots']}
            for x in log:
                o = byk.get(x['shot'])
                if o:
                    o['dicabut'] += [n for n in x['dicabut'] if n not in o['dicabut']]; o['alasan'] += x['alasan']; o['tersisa'] = x['tersisa']
                else: byk[x['shot']] = x
            cur['shots'] = list(byk.values()); cur['stats'].update(stats)
            cur['stats']['dicabut_total'] = sum(len(x['dicabut']) for x in cur['shots'])
            with open(lp, 'w', encoding='utf-8', newline='\n') as fh:
                json.dump(cur, fh, ensure_ascii=False, indent=1)
        print('ditulis:', len(touched), 'file blok')

if __name__ == '__main__':
    main()
