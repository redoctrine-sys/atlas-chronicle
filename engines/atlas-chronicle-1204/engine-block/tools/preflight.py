#!/usr/bin/env python3
"""preflight.py - gate teks/data TANPA render untuk blok 1204 (P0, 2026-12-18).

Membaca configs/blokNN.json + data-shot + shot_plan.json + cliopatria.geojson. Tidak merender,
tidak menulis ke engine. Semua temuan = PERINGATAN (exit 0) kecuali --strict (exit 2 bila ada).

Gate:
  shield_kind     shield bukan negara/ibu kota DAN VO tanpa kata pasukan (aturan Skipper: sah bila negara ATAU pasukan)
  shield_pos      shield negara bukan di ibu kota / shield pasukan jauh dari posisi pasukan (Skipper)
  fullscreen      shot fullscreen: <6 dtk, tanpa still, ada gerak, atau total >42/episode; fullscreen_kandidat = info shot statis >=6 dtk
  shield_ok       info: jenis tiap shield (negara | pasukan | override)
  shield_non_war  info: shield pasukan di peta non-war
  still_file      panel=still / selingan fullscreen terdaftar tetapi file still tidak ketemu = ERROR
                  (exit 2; panel kosong krem di contact sheet 2026-12-19)
  legend          baris legenda: teks data-sheet/duplikat/baris berlebih = ERROR (exit 2, gate keras
                  2026-12-19, terbukti 0 false-positive di 21 blok); baris basi simbol tak digambar = warn
                  (disaring engine sebelum tampil, 14 baris)
  label_near      polity digambar hanya lewat toleransi +-near_year_tol (belum/tidak berlaku di tahun shot):
                  label disembunyikan engine (style.near_year_tol_label=0); wash tetap digambar
  label_deny      label polity/kota ada di daftar deny (data/label-deny-list.json); status verifikasi dicatat
  wash_near       wash digambar hanya via toleransi (kepemilikan salah di tahun shot) -> butuh keputusan/data Muse
  snapshot_pin    snapshot_year terkunci beda jauh dari chip tahun shot (kilas balik)
  rail_span       rail.title tidak mencakup tahun shot blok (engine memperbaiki otomatis; hanya info)

Pakai:
  python tools/preflight.py --assets <ep_assets> [--blocks 1,2,..] [--strict]
         [--overrides data/preflight-overrides.json] [--json out.json] [--md out.md]
"""
import argparse, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ENG = os.path.normpath(os.path.join(HERE, '..'))

FS_MIN_S = 12.0   # shot statis minimal untuk selingan (Skipper 18.14)
FS_MAX = 37      # jumlah selingan per episode (Skipper 18.14)
FS_COUNT = [0]
CITY_KM = 40   # toleransi shield negara dari kota/ibu kota (km)
ARMY_KM = 30   # toleransi shield pasukan dari blok pasukan (km)
ARMY_RE = re.compile(
    r"\b(army|armies|troops?|soldiers?|horsemen|cavalry|infantry|knights|fleets?|warriors|garrisons?|"
    r"host of|forces(?!\s+(him|her|them|it|us|you|me)\b)|pasukan)\b", re.I)
WAR_VERB_RE = re.compile(
    r"\b(attack(?:s|ed|ing)?|invad(?:e|es|ed|ing)|invasion|besieg(?:e|es|ed|ing)|siege[sd]?|storm(?:s|ed|ing)?|"
    r"march(?:es|ed|ing)?|conquer(?:s|ed|ing)?|captur(?:e|es|ed|ing)|sack(?:s|ed|ing)?|raid(?:s|ed|ing)?|"
    r"fought|fight(?:s|ing)?|battle[sd]?|defeat(?:s|ed|ing)?|war|crush(?:es|ed|ing)?|"
    r"seiz(?:e|es|ed|ing)|assault(?:s|ed|ing)?|retreat(?:s|ed|ing)?|"
    r"menyerang|serang(?:an)?|mengepung|kepung|menaklukkan|perang|bertempur|merebut)\b", re.I)
sys.path.insert(0, ENG)
from mapstyle.visual_gate import legend_violations as _legend_violations


def _shot_level(s, cfg):
    if s.get('level'):
        return s['level']
    import math
    r = {**dict(region_min_km=1500, war_max_km=150), **cfg.get('style', {}).get('level_rule', {})}
    w = s['cam'][2] * 111.32 * math.cos(math.radians(s['cam'][1]))
    return 'region' if w >= r['region_min_km'] else ('war' if w < r['war_max_km'] else 'tactical')


def jload(p):
    with open(p, encoding='utf-8') as f:
        return json.load(f)


_CLIO = {}


def load_clio(assets, cfg):
    p = os.path.join(assets, cfg['inputs']['cliopatria'])
    if p in _CLIO:
        return _CLIO[p]
    d = jload(p)
    pol = []
    for ft in d['features']:
        pr = ft['properties']
        if pr.get('Type') != 'POLITY' or pr['Name'].startswith('('):
            continue
        g = ft['geometry']
        polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        xs = [c[0] for poly in polys for c in poly[0]]
        ys = [c[1] for poly in polys for c in poly[0]]
        pol.append((pr['Name'], pr['FromYear'], pr['ToYear'], (min(xs), min(ys), max(xs), max(ys))))
    _CLIO[p] = pol
    return pol


def shot_years(rows, kode, pin):
    """replika block_engine.shot_year: pin, lalu tahun_layar terdekat sebelumnya, lalu sesudahnya, lalu 1200"""
    if pin:
        return pin
    idx = next(i for i, r in enumerate(rows) if r['kode'] == kode)
    for j in range(idx, -1, -1):
        m = re.search(r'\d{4}', rows[j].get('tahun_layar', '') or '')
        if m:
            return int(m.group(0))
    for j in range(idx + 1, len(rows)):
        m = re.search(r'\d{4}', rows[j].get('tahun_layar', '') or '')
        if m:
            return int(m.group(0))
    return 1200


def view_box(cam):
    lon, lat, w = cam
    import math
    h = w * math.cos(math.radians(lat)) * (623.0 / 1120.0)
    return (lon - w / 2 * 1.1, lat - h / 2 * 1.1, lon + w / 2 * 1.1, lat + h / 2 * 1.1)


def intersects(a, b):
    return not (a[2] < b[0] or b[2] < a[0] or a[3] < b[1] or b[3] < a[1])


_KINDS = None


def named_action(name, text):
    """True bila nama tokoh muncul di kalimat VO yang sama dengan kata pasukan/kata kerja perang (Skipper: tokoh tanpa aksi tidak sah)."""
    toks = [t for t in re.split(r"[^\w']+", name.lower()) if len(t) >= 4 and t not in ('khan', 'king', 'emperor', 'sultan', 'count', 'lord', 'of')] or [name.lower()]
    for sent in re.split(r'(?<=[.!?])\s+', text):
        if (ARMY_RE.search(sent) or WAR_VERB_RE.search(sent)) and any(t in sent.lower() for t in toks):
            return True
    return False


def classify_shield(name, text):
    """negara (nama negara/rakyat, data/shield-kinds.json) | pasukan (nama pasukan, atau nama tokoh dalam kalimat VO beraksi perang/pasukan) | tokoh-tak-sah"""
    global _KINDS
    if _KINDS is None:
        _KINDS = jload(os.path.join(ENG, 'data', 'shield-kinds.json'))
    if name in _KINDS['negara']:
        return 'negara'
    if name in _KINDS['pasukan_nama'] or named_action(name, text):
        return 'pasukan'
    return 'tokoh-tak-sah'


_LOST = None


def _lost_all_shields():
    global _LOST
    if _LOST is None:
        p_ = os.path.join(ENG, 'data', 'shield-removed.json')
        _LOST = {x['shot'] for x in jload(p_)['shots'] if not x['tersisa']} if os.path.exists(p_) else set()
    return _LOST


def run_block(assets, n, deny, over, plan):
    cfg = jload(os.path.join(ENG, 'configs', 'blok%02d.json' % n))
    ds = jload(os.path.join(assets, cfg['inputs']['data_shot']))
    short = cfg['style'].get('short', {})
    tol = cfg['style'].get('near_year_tol', 5)
    tol_label = cfg['style'].get('near_year_tol_label', 0)
    pin = cfg['block'].get('snapshot_year')
    rows = [r for r in plan['baris'] if r['kode'].startswith('B%d-' % n)]
    plan_still = {r['kode']: (r.get('still') or {}).get('file') for r in rows}
    textof = {r['kode']: r.get('teks', '') for r in rows}
    clio = load_clio(assets, cfg)
    cities = {c[0] for c in cfg['style'].get('cities', [])}
    citypos = [(c[0], c[1], c[2]) for c in cfg['style'].get('cities', [])]
    out = []

    def add(kode, gate, sev, msg):
        out.append(dict(block=n, shot=kode, gate=gate, severity=sev, msg=msg))

    for s in ds['shots']:
        k = s['kode']
        txt = textof.get(k, '')
        yr = int(float(s['year_dec'])) if s.get('year_dec') else (shot_years(rows, k, pin) if rows else (pin or 1200))
        lvl = s.get('level') or 'region/tactical'
        sh = s.get('shields') or []
        # shield: sah bila mewakili NEGARA/ibu kota ATAU PASUKAN (kata pasukan di kalimat VO)
        if sh:
            ov = over.get('shield_ok', {}).get(k)
            army = bool(ARMY_RE.search(txt) or WAR_VERB_RE.search(txt))   # kata pasukan ATAU kata kerja serang/perang (Skipper: 'Philip menyerang John')
            kinds = [classify_shield(x[0], txt) for x in sh]
            import math
            def dkm(a, b, c, d):
                return math.hypot((a - c) * 111.32 * math.cos(math.radians((b + d) / 2)), (b - d) * 110.57)
            wb = [(b_.get('lon'), b_.get('lat')) for b_ in ((s.get('war') or {}).get('blocks') or []) if b_.get('lon') is not None]
            pinpos = {str(p_[0]).lower(): (p_[1], p_[2]) for p_ in (s.get('pins') or [])}
            for x, kd in zip(sh, kinds):
                if kd == 'negara':   # aturan Skipper: shield negara hanya di ibu kota
                    cap = (_KINDS or {}).get('negara', {}).get(x[0])   # ibu kota dari data/shield-kinds.json
                    near = (dkm(x[1], x[2], cap[0], cap[1]), cap[2]) if cap else (1e9, 'tanpa ibu kota pasti')
                    pp = pinpos.get(str(x[0]).lower())
                    ok_pos = near[0] <= CITY_KM or (pp and dkm(x[1], x[2], pp[0], pp[1]) <= CITY_KM)
                    if not ok_pos and not over.get('shield_pos_ok', {}).get(k):
                        add(k, 'shield_pos', 'warn', 'shield negara "%s" tidak di ibu kota/kota (ibu kota: %s, %.0f km, batas %d km)' % (x[0], near[1], near[0], CITY_KM))
                elif kd == 'pasukan' and wb:   # shield pasukan mengikuti posisi pasukan
                    d_ = min(dkm(x[1], x[2], lo, la) for lo, la in wb)
                    lim_ = min(ARMY_KM, 0.12 * s['cam'][2] * 111.32 * math.cos(math.radians(s['cam'][1])))   # <=12% lebar bingkai (zoom war lebar ~40 km)
                    if d_ > lim_ and not over.get('shield_pos_ok', {}).get(k):
                        add(k, 'shield_pos', 'warn', 'shield pasukan "%s" %.1f km dari blok pasukan terdekat (batas %.1f km)' % (x[0], d_, lim_))
                elif kd == 'pasukan':
                    add(k, 'shield_pos', 'info', 'shield pasukan "%s": posisi pasukan tidak ada di data (bukan shot war), tidak bisa dicek' % x[0])
                if kd == 'tokoh-tak-sah' and not ov:
                    add(k, 'shield_kind', 'warn', 'shield tokoh "%s" tidak sah (bukan negara, VO tanpa pasukan/aksi perang): "%s"' % (x[0], txt[:90]))
                else:
                    add(k, 'shield_ok', 'info', 'shield "%s" = %s%s' % (x[0], kd, ' (override)' if ov and kd == 'tokoh-tak-sah' else ''))
            if s.get('level') != 'war' and not over.get('shield_nonwar_ok', {}).get(k) and 'pasukan' in kinds:
                add(k, 'shield_non_war', 'info', 'shield pasukan di peta %s: %s' % (lvl, ', '.join(x[0] for x in sh)))
        # selingan fullscreen (Skipper 2026-12-18 18.14): transisi antarblok (start 0) atau statis >= 12 dtk; 3-4 dtk; maks 37 per episode
        r_ = next((r for r in rows if r['kode'] == k), None)
        dur_ = ((r_ or {}).get('vo') or {}).get('durasi_dtk') or 0
        fd_ = float(s.get('fullscreen_dur') or 0); f0_ = float(s.get('fullscreen_start') or 0)
        static_ = not (s.get('war') or s.get('route') or s.get('routes') or s.get('world'))
        if fd_:
            FS_COUNT[0] += 1
            if not (3.0 - 1e-6 <= fd_ <= 4.0 + 1e-6): add(k, 'fullscreen', 'warn', 'selingan %.1f dtk di luar 3-4 dtk' % fd_)
            if f0_ + fd_ > dur_ + 0.05: add(k, 'fullscreen', 'warn', 'selingan %.1f+%.1f melewati durasi shot %.1f' % (f0_, fd_, dur_))
            if f0_ > 0.05 and dur_ < FS_MIN_S: add(k, 'fullscreen', 'warn', 'selingan statis di shot %.1f dtk < %g dtk' % (dur_, FS_MIN_S))
            if f0_ > 0.05 and not static_: add(k, 'fullscreen', 'warn', 'selingan statis di shot dengan gerak (war/route/world)')
            if not ((r_ or {}).get('still') or {}).get('file'): add(k, 'fullscreen', 'info', 'selingan menunggu still (belum ada file di shot_plan)')
        elif static_ and dur_ >= FS_MIN_S and k in _lost_all_shields():
            add(k, 'fullscreen_kandidat', 'info', 'shot statis %.1f dtk, shield tokoh dicabut semua: kandidat selingan' % dur_)
        # still_file: still terdaftar wajib ada filenya (fullscreen_still / still/<kode>.* / plan / still_from)
        if s.get('panel') == 'still' or float(s.get('fullscreen_dur') or 0):
            import glob as _g
            fs = s.get('fullscreen_still')
            src_ = s.get('still_from') or k
            hit = (fs and os.path.exists(os.path.join(assets, fs))) or \
                _g.glob(os.path.join(assets, cfg['inputs'].get('still_dir', 'still'), src_ + '.*')) or \
                _g.glob(os.path.join(assets, 'still-blok*', src_ + '.*')) or \
                _g.glob(os.path.join(ENG, 'still-blok*', src_ + '.*')) or \
                (plan_still.get(k) and os.path.exists(os.path.join(assets, plan_still[k])))
            if not hit:
                add(k, 'still_file', 'error', 'still terdaftar (panel=%s fullscreen_dur=%s) tetapi file tidak ketemu (fullscreen_still=%s plan=%s still_from=%s)'
                    % (s.get('panel'), s.get('fullscreen_dur'), fs, plan_still.get(k), s.get('still_from')))
        # legend: gate keras semua kategori (sama persis dengan engine; baris basi = FAIL sejak data dibersihkan 2026-12-19)
        for sev, why in _legend_violations(s, cfg.get('legend', {}).get('max_rows', 3), _shot_level(s, cfg)):
            add(k, 'legend', 'error' if sev == 'fail' else 'warn', why)
        # label_near / label_deny (hanya polity yang menyentuh bbox pandang)
        if s.get('cam'):
            vb = view_box(s['cam'])
            have = {nm for nm, a, b, _ in clio if a <= yr <= b}
            seen = set()
            for nm, a, b, bb in clio:
                if short.get(nm, 'x') is None or nm in seen or not intersects(bb, vb):
                    continue
                ex = a <= yr <= b
                near = (not ex) and nm not in have and a - tol <= yr <= b + tol
                if near:
                    seen.add(nm)
                    gap = (a - yr) if yr < a else (yr - b)
                    hid = 'label disembunyikan' if not tol_label else 'label TETAP tampil'
                    add(k, 'wash_near', 'info',
                        '%s: wash digambar lewat toleransi +-%d th padahal tidak berlaku di %d (Cliopatria %d-%d); butuh near_year_tol=0 atau polity_override from/to (Muse)' % (nm, tol, yr, a, b))
                    add(k, 'label_near', 'warn' if tol_label else 'info',
                        '%s hanya via toleransi (Cliopatria %d-%d, shot %d, selisih %d th): %s; wash tetap digambar' % (
                            nm, a, b, yr, gap, hid))
            for d in deny:
                nm = d['match']
                if d['kind'] == 'polity':
                    hit = [x for x in clio if x[0] == nm and x[1] <= yr <= x[2] and intersects(x[3], vb)]
                    present = bool(hit)
                else:
                    present = nm in cities
                bad = (d.get('not_before') and yr < d['not_before']) or (d.get('not_after') and yr > d['not_after'])
                if present and bad:
                    add(k, 'label_deny', 'info' if d['status'] == 'terverifikasi' else 'warn', '%s (%s) tahun %d: %s [status: %s]%s' % (
                        nm, d['kind'], yr, d['note'], d['status'], ' -> label disembunyikan engine' if d['status'] == 'terverifikasi' else ''))
        # snapshot_pin: chip tahun shot jauh dari tahun peta efektif (kilas balik/kilas maju).
        # year_dec per shot menang atas snapshot blok (B11-03: layar c.1187-1189, snapshot 1205
        # membuat Thrakia Latin + Nicaea terpisah padahal masih Bizantium — review Opus 2026-12-20).
        # Tanpa year_dec: warn; caption kilas balik eksplisit ("years before") tanpa year_dec: ERROR.
        # Chip rentang "1195→1203"/"1198→1208": tahun peta cukup cocok dengan salah satu ujung
        # (B3-02 kilas balik 1195; B16-01 adegan kini 1208, 1198 hanya sebutan "ten years before"
        # — QA akhir 2026-12-21, perintah Skipper perbaiki dua ERROR ini).
        if pin:
            r_ = next((r for r in rows if r['kode'] == k), None)
            yrs_ = [int(y) for y in re.findall(r'\d{4}', (r_ or {}).get('tahun_layar', '') or '')]
            flash_ = bool(re.search(r'years before|kilas balik', (s.get('caption') or '') + ' ' + txt, re.I))
            if (flash_ and len(yrs_) > 1 and max(yrs_) - min(yrs_) > tol and not s.get('year_dec')
                    and not over.get('snapshot_pin_ok', {}).get(k)):
                # chip rentang lebar + kilas balik eksplisit: ambigu ujung mana yang digambar
                # snapshot blok (B3-02 1195→1203 snapshot 1203; B16-01 1198→1208 snapshot 1209)
                # — wajib year_dec eksplisit, atau override beralasan di preflight-overrides.json.
                add(k, 'snapshot_pin', 'error',
                    'chip rentang %s + kilas balik eksplisit tanpa year_dec (snapshot blok %d) — isi year_dec per shot'
                    % ('→'.join(str(y) for y in yrs_), pin))
            elif yrs_ and min(abs(y - yr) for y in yrs_) > tol:
                flash = bool(re.search(r'years before|kilas balik', (s.get('caption') or '') + ' ' + txt, re.I))
                add(k, 'snapshot_pin', 'error' if flash and not s.get('year_dec') else 'warn',
                    'chip tahun %s tetapi wash/label memakai tahun peta %d%s — isi year_dec per shot' % (
                        '→'.join(str(y) for y in yrs_), yr, ' (snapshot blok %d)' % pin if not s.get('year_dec') else ''))
    rt = (cfg.get('rail', {}).get('title') or '')
    ym = re.findall(r'\d{4}', rt)
    if ym and rows:
        ys = [shot_years(rows, r['kode'], pin) for r in rows]
        if min(ys) < int(ym[0]) or max(ys) > int(ym[-1]):
            out.append(dict(block=n, shot='*', gate='rail_span', severity='info',
                            msg='rail.title "%s" tidak mencakup tahun shot %d-%d (engine menyesuaikan otomatis)' % (rt, min(ys), max(ys))))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--assets', required=True)
    ap.add_argument('--blocks', default='')
    ap.add_argument('--strict', action='store_true')
    ap.add_argument('--overrides', default=os.path.join(ENG, 'data', 'preflight-overrides.json'))
    ap.add_argument('--deny', default=os.path.join(ENG, 'data', 'label-deny-list.json'))
    ap.add_argument('--json', default='')
    ap.add_argument('--md', default='')
    a = ap.parse_args()
    over = jload(a.overrides) if os.path.exists(a.overrides) else {}
    deny = jload(a.deny)['entries'] if os.path.exists(a.deny) else []
    plan = jload(os.path.join(a.assets, 'shot_plan.json'))
    blocks = [int(x) for x in a.blocks.split(',') if x] or list(range(1, 22))
    allf = []
    for n in blocks:
        if not os.path.exists(os.path.join(ENG, 'configs', 'blok%02d.json' % n)):
            continue
        try:
            allf += run_block(a.assets, n, deny, over, plan)
        except Exception as e:  # satu blok rusak tidak menghentikan yang lain
            allf.append(dict(block=n, shot='*', gate='preflight_error', severity='warn', msg=repr(e)))
    by = {}
    for f in allf:
        by.setdefault(f['gate'], {}).setdefault(f['severity'], 0)
        by[f['gate']][f['severity']] += 1
    if FS_COUNT[0] > FS_MAX:
        allf.append(dict(block=0, shot='*', gate='fullscreen', severity='warn', msg='fullscreen %d shot > batas %d per episode' % (FS_COUNT[0], FS_MAX)))
    print('preflight: %d temuan (fullscreen: %d)' % (len(allf), FS_COUNT[0]))
    for g, v in sorted(by.items()):
        print('  %-16s %s' % (g, v))
    if a.json:
        with open(a.json, 'w', encoding='utf-8') as f:
            json.dump(allf, f, ensure_ascii=False, indent=1)
    if a.md:
        L = ['# Preflight P0 (tanpa render)', '', 'Ringkasan: ' + json.dumps(by, ensure_ascii=False), '']
        for g in sorted(by):
            L.append('## ' + g)
            cur = None
            for f in allf:
                if f['gate'] != g:
                    continue
                if f['block'] != cur:
                    cur = f['block']
                    L.append('\n### B%02d' % cur)
                L.append('- %s [%s] %s' % (f['shot'], f['severity'], f['msg']))
            L.append('')
        with open(a.md, 'w', encoding='utf-8') as f:
            f.write('\n'.join(L))
    warns = sum(1 for f in allf if f['severity'] == 'warn')
    errors = sum(1 for f in allf if f['severity'] == 'error')
    if errors:
        print('preflight: %d ERROR (gate keras)' % errors)
        sys.exit(2)
    if a.strict and warns:
        sys.exit(2)


if __name__ == '__main__':
    main()
