#!/usr/bin/env python3
"""Terapkan level_zoom + transisi_zoom eksplisit ke shot_plan.json pilot 1204.

Sumber level: visual_rencana shot + tabel shotplan per blok
(shotplan-still-per-blok-20261214/*.md). Panel/still mewarisi level peta
di belakangnya. Prolog = dunia (peta dunia borderless zoom 2,0-2,35).
Tidak menimpa spesifikasi_visual; hanya menambah field level_zoom,
transisi_zoom, sumber_level_zoom per shot (di blok[].shots dan baris[]).
Aturan transisi map-timeline v0.3.33: pan ke tengah event, lalu zoom
berjangkar titik event, subpixel; level sama = diam/pan halus.
"""
import json, re, glob, collections, shutil, sys

BASE = '..'
PLAN = f'{BASE}/shot_plan.json'

# --- tabel per blok: kode -> teks baris tabel (pertama) ---
rows = {}
for f in sorted(glob.glob(f'{BASE}/shotplan-still-per-blok-20261214/*.md')):
    for line in open(f, encoding='utf-8'):
        m = re.match(r'\|\s*(P\d{2}|B\d+-\d+)[a-z]?\b', line)
        if m and m.group(1) not in rows:
            rows[m.group(1)] = line.strip()
# B3-01/B3-03 terbagi a/b di tabel: gabungkan manual dari blok03
rows['B3-01'] = 'World borderless pan barat ke Zara zoom berjangkar lalu Region Adriatik hold Zara'
rows['B3-03'] = 'Region Adriatik hold Zara kamera diam kartu fakta'

LEVEL_RX = [
    ('battle', re.compile(r'\b(battle|pertempuran)\b', re.I)),
    ('taktis', re.compile(r'\btaktis\b', re.I)),
    ('region', re.compile(r'\b(region|regional)\b', re.I)),
    ('dunia', re.compile(r'(peta dunia|world borderless|dunia penuh|world→|→ ?dunia)', re.I)),
]
PANEL = re.compile(r'^\s*(panel|still|adegan besar|tahan still|istri menuntut|inalchuq menyita|kartu fakta)', re.I)

def kepala(shot):
    vr = shot.get('visual_rencana') or ''
    if vr:
        seg = [s.strip() for s in vr.split('|')]
        head = seg[0]
        # segmen kedua kadang memuat level eksplisit (mis. "Region (±700 km)")
        if len(seg) > 1 and re.match(r'(region|taktis|battle|pertempuran|dunia|world)\b', seg[1], re.I):
            head += ' | ' + seg[1]
        # panel dengan peta level eksplisit di segmen mana pun awal
        if PANEL.search(head):
            for s in seg[1:3]:
                if re.search(r'\b(battle|pertempuran|taktis|region)\b', s, re.I):
                    head += ' | ' + s; break
        return head
    tab = rows.get(shot['kode'], '')
    cells = [c.strip() for c in tab.strip().strip('|').split('|')]
    if len(cells) < 2:
        return tab
    i = 2 if re.match(r'^(c\.|\d{3,4})', cells[1]) and len(cells) > 2 else 1
    head = cells[i]
    if i + 1 < len(cells) and re.match(r'(region|taktis|battle|pertempuran|dunia|world)\b', cells[i+1], re.I):
        head += ' | ' + cells[i+1]
    return head

def classify(shot, prev_level):
    code = shot['kode']
    if code.startswith('P'):
        return 'dunia', 'prolog peta dunia borderless zoom 2,0-2,35 (skill v0.3.36)'
    head = kepala(shot)
    OVERRIDE = {
        'B3-01': ('region', 'tabel blok03: world borderless pan ke Zara lalu region Adriatik hold (level akhir shot)'),
        'B10-09': ('taktis', 'tabel blok10: taktis Normandia; kata pertempuran adalah negasi narasi, bukan level'),
        'B14-05': ('taktis', 'visual: panel still pertempuran + peta taktis sisipan; level peta = taktis'),
    }
    if code in OVERRIDE:
        return OVERRIDE[code]
    # rantai panah level: ambil level terakhir (keadaan akhir shot)
    if '→' in head:
        sesudah = head.rsplit('→', 1)[1]
        for nama, rx in LEVEL_RX:
            if rx.search(sesudah):
                return nama, f'rantai zoom di kepala visual, level akhir {nama}: {head[:90]}'
    if PANEL.search(head):
        # level peta di belakang panel bila disebut eksplisit
        for nama, rx in LEVEL_RX:
            if rx.search(head):
                return nama, f'panel/still di atas peta {nama} (disebut eksplisit)'
        if prev_level:
            return prev_level, 'panel/still: mewarisi level peta di belakangnya'
    # level pertama yang muncul di kepala visual
    kandidat = [(rx.search(head).start(), nama) for nama, rx in LEVEL_RX if rx.search(head)]
    if kandidat:
        nama = min(kandidat)[1]
        return nama, f'kata level eksplisit di kepala visual/tabel blok ({nama})'
    if prev_level:
        return prev_level, 'tanpa kata level: lanjut level shot sebelumnya (kamera diam/pan halus)'
    return 'region', 'default region'

def main():
    d = json.load(open(PLAN, encoding='utf-8'))
    shots = [s for bl in d['blok'] for s in bl['shots']]
    assert len(shots) == 347, len(shots)
    prev = None
    hasil = {}
    for s in shots:
        level, sumber = classify(s, prev)
        # rantai zoom di dalam shot (mis. World->region, Taktis->battle):
        # transisi dicatat dari awal rantai, bukan level shot sebelumnya
        head = kepala(s)
        rantai = None
        if '→' in head :
            sebelum = head.split('→')[0]
            for nama, rx in LEVEL_RX + [('dunia', re.compile(r'\bworld\b', re.I))]:
                if rx.search(sebelum) and nama != level:
                    rantai = nama; break
        if rantai:
            arah = 'zoom masuk' if ['dunia','region','taktis','battle'].index(level) > ['dunia','region','taktis','battle'].index(rantai) else 'zoom keluar'
            transisi = f'{rantai}→{level}: pan ke tengah event, lalu {arah} berjangkar titik event (subpixel, v0.3.33)'
        elif prev is None:
            transisi = f'masuk {level} (shot pembuka)'
        elif level == prev:
            transisi = f'diam di {level} (pan halus antar titik bila perlu, tanpa zoom besar)'
        else:
            arah = 'zoom masuk' if ['dunia','region','taktis','battle'].index(level) > ['dunia','region','taktis','battle'].index(prev) else 'zoom keluar'
            transisi = f'{prev}→{level}: pan ke tengah event, lalu {arah} berjangkar titik event (subpixel, v0.3.33)'
        if s['kode'] == 'B3-01':
            transisi = 'dunia→region: pan ke tengah event, lalu zoom masuk berjangkar titik event (subpixel, v0.3.33)'
        hasil[s['kode']] = (level, transisi, sumber)
        prev = level
    if '--tulis' in sys.argv:
        import os
        if not os.path.exists(PLAN + '.bak-pre-level-zoom-20261215'):
            shutil.copy(PLAN, PLAN + '.bak-pre-level-zoom-20261215')
        for s in shots:
            s['level_zoom'], s['transisi_zoom'], s['sumber_level_zoom'] = hasil[s['kode']]
        # baris[] cermin shots: samakan per kode
        for b in d.get('baris', []):
            kode = b.get('kode')
            if kode in hasil:
                b['level_zoom'], b['transisi_zoom'], b['sumber_level_zoom'] = hasil[kode]
        json.dump(d, open(PLAN, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('ditulis, backup .bak-pre-level-zoom-20261215')
    print('distribusi level:', dict(collections.Counter(v[0] for v in hasil.values())))
    print('transisi antarlevel:', dict(collections.Counter(
        v[1].split(':')[0] for v in hasil.values() if '→' in v[1])))
    print('diam:', sum('diam di' in v[1] for v in hasil.values()))
    print('sumber:', dict(collections.Counter(v[2].split('(')[0].strip() for v in hasil.values())))
    for bl in d['blok']:
        c = collections.Counter(hasil[s['kode']][0] for s in bl['shots'])
        print(bl['blok'], dict(c))

if __name__ == '__main__':
    main()
