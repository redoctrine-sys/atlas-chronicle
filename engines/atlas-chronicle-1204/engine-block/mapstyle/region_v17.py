"""Region map drawer = the locked v17 mockup script (build_region16.py) turned into a callable function.
The drawing logic is NOT re-implemented: every call below is the one in build_region16.py (same order, same constants).
Only the shot-specific inputs are parameters: view, clio polities, active set, labels, cities, optional route.
Returns the map WITHOUT names (base) and the names layer (arc labels + cities/shields) separately, so the engine can fade names under the still.
Acceptance: render_region() at the mockup view with the mockup inputs == region_1204.jpg (qa/accept_region_v17.py)."""
import math, json, os
from info import *
from sym16 import *

ACTIVE_1204 = {'Byzantine Empire', 'Republic of Venice', 'Kingdom of Hungary', 'County of Champagne', 'County of Blois', 'County of Flanders'}
STRAIT_1204 = [([(25.95, 39.95), (26.2, 40.06), (26.45, 40.2), (26.7, 40.35), (27.0, 40.43), (27.3, 40.5)], 4)]
SMOOTH_DEG = 0.15   # cosmetic corner rounding of Cliopatria polygons (not a historical correction)
BG_DENS = 0.26
CITY_RANK = []   # city importance order (engine sets from config style.city_priority.rank)
CITY_LITE = []   # story cities that may fall back to dot + name without shield
LEADER_CITIES = []   # story cities whose label is covered by an event tag: label moves to a free spot with a leader line (Ridho 2026-12-16 label rule, step 2)
CITY_PENTING = []   # ep2+ hierarki label: kota penting (kastil lingkaran merah + serif besar, shield di atas nama negara)
CITY_CERITA = []    # ep2+ hierarki label: kota biasa/kota cerita (titik merah + italic kecil); kota lain tidak digambar
CITY_TAMBAHAN = []  # kota kecil tambahan kepadatan nomor 2 TERKUNCI 19:42: prioritas terendah, mengalah ke kota penting/cerita dan label negara
VIS = [1.0, 1.0]   # visible share of the map canvas (engine: rail on the right, subtitle band below cover the rest)
VASSAL_DENS = 0.35   # vassal of an event party: same colour family, below the event realm's 0.55   # background (non-event) realms: coloured, clearly below the event realms' 0.55 (Ridho 2026-12-16)
GAIN = 0.34

def render_region(v, clio, active, seeds, labels, cities, city_col, route=None, strait=None, grey=(), hide_names=(), auto_labels=(), city_fn=None, avoid=(), inside=None, tidy=True, gradasi=None, label_hierarki=False, label_laut=(), label_sungai=(), base_feel=None, sea_wash=None, maks_label_wilayah=3, level_sungai='region', event_kota=None, level='region', grade_base_level=None):   # label_hierarki ep2+ terkunci (Skipper 2026-12-21 18:04-18:11), skala region opsi A 0,75x (18:18); label_laut/label_sungai dari data-shot, tidak dikarang
    """v: mapstyle View. clio: list of dict(name, member, geom). labels: [(text 'A|B', lon, lat, size, track)].
    cities: [(name, lon, lat, charge)]. city_col: {name: rgb}. Returns dict(base=RGBA, names=RGBA, boxes=..., land=bool, wash=..., metrics)."""
    wash = build_washes(v, clio)
    if tidy: from partition import tidy_washes; wash = tidy_washes(wash, smooth=SMOOTH_DEG)
    if tidy: from partition import recolor_background; recolor_background(wash, active)   # background realms: own hues, never an event party's
    _pk = gradasi['peak'] if gradasi else None   # gradasi ep2+: dens = PEAK di garis batas, bukan wash interior
    for w in wash:
        w['dens'] = (_pk['act'] if w['name'] in active else ((_pk['vas'] if w.get('vassal_event') else _pk['bg']) if tidy else _pk['bg'])) if gradasi else (0.55 if w['name'] in active else ((VASSAL_DENS if w.get('vassal_event') else BG_DENS) if tidy else 0.20))     # user: inactive was too faint, active a bit stronger
        if w['name'] in grey: w['color'] = (120, 118, 112); w['dens'] = _pk['grey'] if gradasi else 0.26   # grey = faded but VISIBLE wash (region BG dens 0 made grey realms vanish, B17-17; act+grey capped, B13-10)
    if base_feel:   # feel Aquilan tingkat 2 ep2+ terkunci (koreksi Skipper 2026-12-21 18:22 base berwarna): ivory pucat seperti panel uji, bukan sage/cokelat lama
        img, land, rel, fac = render_base(v, seeds, wash, gain=base_feel['gain_region'], palette='sage', carve=strait, tint=base_feel['tint'], sea=base_feel['sea'], contour=500, contour_alpha=base_feel['contour_alpha'], coast_alpha=base_feel['coast_alpha'], gradasi=gradasi, feel=base_feel, sea_wash=sea_wash, grade_base_level=grade_base_level)
    else:
        img, land, rel, fac = render_base(v, seeds, wash, gain=GAIN, palette='sage', carve=strait, tint=0.4, sea=(241, 236, 225), contour=500, contour_alpha=0.3, coast_alpha=0.6, gradasi=gradasi, sea_wash=sea_wash, grade_base_level=grade_base_level)
    P = lambda lo, la: tuple(float(a) for a in v.proj(lo, la))
    _sk = 1.0 if level == 'micro' else (0.75 if label_hierarki else 1.0)   # skala region opsi A terkunci (Skipper 2026-12-21 18:18); micro 1,0x ikut war (SKALA_LEVEL), font kota micro tidak kena faktor 0,75 region (audit 2026-12-22); tanpa hierarki ep1 persis
    from label_hierarki import skala_font as _skala_font_negara
    _fn = _skala_font_negara(level, 'negara') if label_hierarki else 1.0   # font negara nomor 3 terkunci 19:44 'No 3 deh' (nomor 2 dibatalkan): ukuran+tracking label negara 1,40x, shield mengikuti sz label
    from label_hierarki import skala_simbol as _skala_simbol
    _ku = _skala_simbol(level, 'kota_utama') if label_hierarki else 1.0   # region 2000 kota besar logo -20% dari 1,55x; tactical acuan lama
    _kk = _skala_simbol(level, 'kota_kecil') if label_hierarki else 1.0   # region kota kecil logo +20% dari proporsi sheet; tactical 2,10x
    fl = lambda sz: font(sz * S, bold=True)
    lab_paths = []; lab_gid = []; lab_geom = {}   # gid -> (x, y, sz, bow_baris_atas) shield di atas nama negara; bow dikompensasi 20:11 supaya jarak shield-huruf tengah konstan
    px_labels = []; _auto_geom = {}
    for txt, geom, two in auto_labels:   # shot-specific: placed by pole of inaccessibility, shrunk to fit (info.label_fit), same arc/halo drawing as the mockup labels
        if inside: from partition import geom_inside_box; geom = geom_inside_box(v, geom, inside)
        if avoid: from partition import geom_minus_boxes; geom = geom_minus_boxes(v, geom, avoid)   # free spot of the polygon, away from tag/shield zones
        r_ = label_fit(v, geom, txt, 20 * _sk * _fn, 5 * _sk * _fn, min_size=10 * _sk * _fn, two_line=two, inside=inside)   # wilayah A region 0,75x, font negara terkunci
        if not r_ and label_hierarki:
            # Vassal sempit (Champagne region 2000): label_fit
            # menolak karena teks lebih lebar dari lingkaran
            # dalam poligon. Label aktif tidak hilang diam-diam:
            # anchor polylabel di dalam poligon, ukuran minimum
            # hierarki vassal, teks boleh menjulur melewati tepi
            # sempit selama anchor + shield di wilayahnya.
            from shapely.ops import polylabel as _polylabel
            _pieces = sorted(geoms_of(geom), key=lambda g: -g.area)
            if _pieces:
                _pt = _polylabel(_pieces[0], tolerance=0.01)
                _x, _y = v.proj(_pt.x, _pt.y)
                r_ = (float(_x), float(_y), 13 * _sk * _fn, txt)
        if r_: x_, y_, sz_, ln_ = r_; px_labels.append((ln_.replace(chr(10), '|'), x_, y_, sz_, max(2, round(sz_ * 0.27)))); _auto_geom[ln_.replace(chr(10), '|')] = geom
    if city_fn: cities, city_col = city_fn(wash)
    dropped = []
    items = [(t, *P(lo, la), sz * _sk * _fn, tr * _sk * _fn, False) for t, lo, la, sz, tr in labels] + [(*p_, True) for p_ in px_labels]   # label eksplisit ikut skala region opsi A + font negara 1,40x terkunci 19:44; auto sudah diskalakan di label_fit
    taken = []
    for t, x, y, sz, tr, auto in items:
        if not (40 < x < W - 40 and 30 < y < H - 30):
            if auto: dropped.append((t.replace('|', ' '), 'outside frame'))
            continue
        if auto:   # shot-specific labels: no overlap with an already placed label
            ls_ = t.split('|'); wd_ = max(text_w(fl(sz), ln, tr * S) for ln in ls_); ht_ = sz * S * 1.3 * len(ls_)
            bx_ = (x - wd_ / 2 - 6 * S, y - ht_ / 2 - 4 * S, x + wd_ / 2 + 6 * S, y + ht_ / 2 + 4 * S)
            if any(not (bx_[2] <= q[0] or q[2] <= bx_[0] or bx_[3] <= q[1] or q[3] <= bx_[1]) for q in list(taken) + list(avoid)):
                # Label negara/vassal aktif tidak langsung gugur
                # karena label negara lain: geser anchor di dalam
                # poligonnya sendiri dulu (Champagne tactical vs
                # FRANCE, analisis Skipper 22:14).
                _geom_label = _auto_geom.get(t); _found = None
                if _geom_label is not None:
                    from shapely.geometry import Point as _PtGeser
                    _cands = []
                    for _dy in range(-220, 221, 10):
                        for _dx in range(-320, 321, 10):
                            _x2, _y2 = x + _dx * S, y + _dy * S
                            if not (40 < _x2 < W - 40 and 30 < _y2 < H - 30): continue
                            _lon, _lat = v.unproj(_x2, _y2)
                            if not _geom_label.contains(_PtGeser(float(_lon), float(_lat))): continue
                            _b2 = (_x2 - wd_ / 2 - 6 * S, _y2 - ht_ / 2 - 4 * S, _x2 + wd_ / 2 + 6 * S, _y2 + ht_ / 2 + 4 * S)
                            if any(not (_b2[2] <= q[0] or q[2] <= _b2[0] or _b2[3] <= q[1] or q[3] <= _b2[1]) for q in list(taken) + list(avoid)): continue
                            _cands.append((abs(_dx) + abs(_dy) * 1.4, _x2, _y2, _b2))
                    if _cands: _found = min(_cands)
                if _found is None:
                    dropped.append((t.replace('|', ' '), 'avoid zone' if any(not (bx_[2] <= q[0] or q[2] <= bx_[0] or bx_[3] <= q[1] or q[3] <= bx_[1]) for q in avoid) else 'overlaps label')); continue
                _, x, y, bx_ = _found
            taken.append(bx_)
        f = fl(sz); lines = t.split('|')
        _bow = 0.10 * text_w(f, lines[0], tr * S)   # kenaikan tengah busur baris teratas (arc_through bow=0,10*L)
        lab_geom[t] = (x, y, sz, _bow)
        for i, ln in enumerate(lines):
            L_ = text_w(f, ln, tr * S); yy = y + (i - (len(lines) - 1) / 2) * sz * S * 1.15
            lab_paths.append((arc_through(x, yy, L_, 0.10 * L_), ln, f, tr * S)); lab_gid.append(t)
    fc = font(14.625 * S)
    from label_hierarki import skala_font as _skala_font
    _fb = _skala_font(level, 'kota_besar') if label_hierarki else 1.0   # opsi B terkunci 19:31: kota besar 1,67x (opsi C 1,45x +15%) region saja
    _fk = _skala_font(level, 'kota_kecil') if label_hierarki else 1.0   # kota kecil 1,65x dibesarkan lagi di atas opsi B
    fc_penting = font(19 * _sk * _fb * S, bold=True)   # serif besar kota penting hierarki ep2+, region 0,75x font opsi B 1,67x
    fc_event_tahun = font(19 * _sk * _fb * 0.62 * S, bold=True)   # tahun kecil sejajar nama kota penting event nomor 3 TERKUNCI 20:20
    _event_kota = {str(k).lower(): v for k, v in (event_kota or {}).items()} if label_hierarki else {}
    fc_biasa = font(13 * _sk * _fk * S, italic=True)   # italic kecil kota cerita hierarki ep2+, region 0,75x font kota kecil 1,65x
    _penting = {n_.lower() for n_ in CITY_PENTING}; _cerita = {n_.lower() for n_ in CITY_CERITA}; _tambahan = {n_.lower() for n_ in CITY_TAMBAHAN}
    city_kind = {}
    keep = np.zeros((H, W), np.uint8); boxes = []
    def kbox(b, m=0):
        cv2.rectangle(keep, (int(b[0] - m), int(b[1] - m)), (int(b[2] + m), int(b[3] + m)), 1, -1); boxes.append(b)
    lab_boxes = []
    for pth, ln, f, tr in lab_paths:
        pad = f.size * 0.62; b = (pth[:, 0].min() - pad * 0.3, pth[:, 1].min() - pad, pth[:, 0].max() + pad * 0.3, pth[:, 1].max() + pad)   # kotak ikut shield di atas nama negara
        lab_boxes.append(b)
    # dedup + collision on the REAL arc boxes (G5, 2026-12-19): the pre-check box
    # underestimated arc labels, so KHWAREZMID EMPIRE ran into TIBET (FRAGMENTED)
    # on B21-12; same text twice is dropped too. Earlier (larger wash) label wins.
    _grp = {}
    for b, gid in zip(lab_boxes, lab_gid):
        o = _grp.get(gid); _grp[gid] = b if o is None else (min(o[0], b[0]), min(o[1], b[1]), max(o[2], b[2]), max(o[3], b[3]))
    _seen_txt = set(); _kept_boxes = []; _drop_gid = set()
    for gid in dict.fromkeys(lab_gid):
        txt = gid.replace('|', ' ').strip().upper()
        b = _grp[gid]
        if txt in _seen_txt or (not label_hierarki and any(not (b[2] + 2 * S <= q[0] or q[2] + 2 * S <= b[0] or b[3] + 2 * S <= q[1] or q[3] + 2 * S <= b[1]) for q in _kept_boxes)):   # hierarki ep2+: label negara prioritas, overlap digeser di bawah, bukan di-drop (font negara 1,40x nomor 3)
            _drop_gid.add(gid); dropped.append((gid.replace('|', ' '), 'duplicate/overlaps label (arc box)')); continue
        _seen_txt.add(txt); _kept_boxes.append(b)
    if _drop_gid:
        _keep_i = [i for i, gid in enumerate(lab_gid) if gid not in _drop_gid]
        lab_paths = [lab_paths[i] for i in _keep_i]; lab_boxes = [lab_boxes[i] for i in _keep_i]; lab_gid = [lab_gid[i] for i in _keep_i]
    if label_hierarki:   # wilayah A: maks 3 label wilayah/frame region, dikurangi tactical dari region (maks 2); urutan auto aktif dulu lalu luas
        _cap = list(dict.fromkeys(lab_gid))[:maks_label_wilayah]
        _keep_i = [i for i, gid in enumerate(lab_gid) if gid in _cap]
        for gid in dict.fromkeys(lab_gid):
            if gid not in _cap: dropped.append((gid.replace('|', ' '), 'label wilayah >%d hierarki ep2+' % maks_label_wilayah))
        lab_paths = [lab_paths[i] for i in _keep_i]; lab_boxes = [lab_boxes[i] for i in _keep_i]; lab_gid = [lab_gid[i] for i in _keep_i]
    for b in lab_boxes: kbox(b, 4 * S)
    grp_pre = {}
    for b, gid in zip(lab_boxes, lab_gid):
        o = grp_pre.get(gid); grp_pre[gid] = b if o is None else (min(o[0], b[0]), min(o[1], b[1]), max(o[2], b[2]), max(o[3], b[3]))
    city_geo = []
    _vis = inside if inside else (0, 0, W * VIS[0], H * VIS[1])   # visible window: a city name cut by the frame edge is flipped left of its dot, or not drawn (B12-06 DAMASCUS clipped, 2026-12-19)
    for n, lo, la, ch in cities:
        x, y = P(lo, la)
        if not (_vis[0] + 10 * S < x < _vis[2] - 10 * S and _vis[1] + 10 * S < y < _vis[3] - 10 * S): continue
        if label_hierarki:
            kind = 'penting' if n.lower() in _penting else ('biasa' if n.lower() in _cerita or n.lower() in _tambahan else None)
            if kind is None and not _penting and not _cerita: kind = 'penting'
            if kind is None: dropped.append((n, 'bukan kota penting/cerita hierarki ep2+')); continue
            city_kind[n] = kind
            if kind == 'penting':   # kastil lingkaran merah di titik kota; shield di atas nama negara, bukan di castle
                _evk = _event_kota.get(n.lower())
                tw = text_w(fc_penting, n) + ((6 * _sk * S + text_w(fc_event_tahun, _evk['tahun'])) if _evk and _evk.get('tahun') else 0)   # satu label: nama kota + tahun kecil sejajar, kotak mengikuti (nomor 3 20:20)
                b_sh = (x - 31 * _sk * S, y - 32 * _sk * S, x + 37 * _sk * S, y + 31 * _sk * S); b_tx = (x + 41 * _sk * S, y - 13 * _sk * _fb * S, x + 43 * _sk * S + tw, y + 13 * _sk * _fb * S)   # kotak mengikuti kastil 1,55x + shield membesar; teks digeser keluar logo
            else:   # titik merah kota cerita
                tw = text_w(fc_biasa, n)
                b_sh = (x - 9 * _sk * S, y - 9 * _sk * S, x + 9 * _sk * S, y + 9 * _sk * S); b_tx = (x + 13 * _sk * S, y - 9 * _sk * _fk * S, x + 15 * _sk * S + tw, y + 9 * _sk * _fk * S)   # kotak mengikuti titik kota kecil 2,10x
            if b_tx[2] > _vis[2] - 4 * S:
                b_tx = (b_sh[0] - 4 * S - tw, b_tx[1], b_sh[0] - 2 * S, b_tx[3])
                if b_tx[0] < _vis[0] + 4 * S: dropped.append((n, 'city: name outside frame')); continue
            city_geo.append((n, x, y, ch, b_sh, b_tx)); continue
        tw = text_w(fc, n); sx, sy = x - 9 * S, y - 12 * S           # shield up-left of the dot
        b_sh = (sx - 8 * S, sy - 10 * S, sx + 8 * S, sy + 10 * S); b_tx = (x + 8 * S, y - 10 * S, x + 10 * S + tw, y + 10 * S)
        if b_tx[2] > _vis[2] - 4 * S:   # name would run off the right edge: put it left of the dot instead
            b_tx = (x - 10 * S - tw, y - 10 * S, x - 8 * S, y + 10 * S)
            if b_tx[0] < _vis[0] + 4 * S: dropped.append((n, 'city: name outside frame')); continue
        city_geo.append((n, x, y, ch, b_sh, b_tx))
    if tidy:   # rule 25.13 priority: tag/shield zone > city > region label. Cities in conflict with a zone or an earlier city are not drawn; labels crossing a kept city are not drawn.
        ovb = lambda a, b: not (a[2] + 2 * S <= b[0] or b[2] + 2 * S <= a[0] or a[3] + 2 * S <= b[1] or b[3] + 2 * S <= a[1])
        kept = []; kb_ = []; pend_leader = []
        rk = {n_.lower(): i for i, n_ in enumerate(CITY_RANK)}; lite = {n_.lower() for n_ in CITY_LITE}
        for g_ in sorted(city_geo, key=lambda g: (g[0].lower() in _tambahan, rk.get(g[0].lower(), 999), city_geo.index(g))):   # kota penting/cerita dulu; kota tambahan nomor 2 paling akhir
            if any(ovb(g_[5], z) for z in avoid + kb_) and not any(ovb(g_[4], z) for z in avoid):   # name collides but shield/dot is free: MOVE the name (left/above/below the dot), never delete it for a collision (review v3 N2)
                _tw = g_[5][2] - g_[5][0]
                if label_hierarki and g_[4]:   # nama pindah menghindar logo membesar nomor 3
                    _gx0, _gy0, _gx1, _gy1 = g_[4]
                    _alts = [(_gx0 - 4 * S - _tw, g_[2] - 10 * S, _gx0 - 2 * S, g_[2] + 10 * S),
                             (g_[1] - _tw / 2, _gy0 - 22 * S, g_[1] + _tw / 2, _gy0 - 2 * S),
                             (g_[1] - _tw / 2, _gy1 + 2 * S, g_[1] + _tw / 2, _gy1 + 22 * S)]
                else:   # ep1 persis
                    _alts = [(g_[1] - 10 * S - _tw, g_[2] - 10 * S, g_[1] - 8 * S, g_[2] + 10 * S),
                             (g_[1] - _tw / 2, g_[2] - 32 * S, g_[1] + _tw / 2, g_[2] - 12 * S),
                             (g_[1] - _tw / 2, g_[2] + 14 * S, g_[1] + _tw / 2, g_[2] + 34 * S)]
                for _alt in _alts:
                    if _alt[0] >= _vis[0] + 4 * S and _alt[1] >= _vis[1] + 4 * S and _alt[2] <= _vis[2] - 4 * S and _alt[3] <= _vis[3] - 4 * S and not any(ovb(_alt, z) for z in avoid + kb_ + list(grp_pre.values())) and not any(ovb(g_[4], z) for z in grp_pre.values()):   # a moved city name (or its newly-kept shield) must not kill a realm label (PARIS/FRANCE B20-10, GEORGIA B9-08)
                        g_ = (g_[0], g_[1], g_[2], g_[3], g_[4], _alt); break
            if label_hierarki and g_[0].lower() in _tambahan and any(ovb(g_[4], z) or ovb(g_[5], z) for z in grp_pre.values()):
                # label negara tidak ter-drop karena kota tambahan: nama kota tambahan pindah, gagal pindah kota tambahan yang gugur
                _tw = g_[5][2] - g_[5][0]; _gx0, _gy0, _gx1, _gy1 = g_[4]; _moved = None
                if not any(ovb(g_[4], z) for z in grp_pre.values()):
                    for _alt in [(_gx0 - 4 * S - _tw, g_[2] - 10 * S, _gx0 - 2 * S, g_[2] + 10 * S),
                                 (g_[1] - _tw / 2, _gy0 - 22 * S, g_[1] + _tw / 2, _gy0 - 2 * S),
                                 (g_[1] - _tw / 2, _gy1 + 2 * S, g_[1] + _tw / 2, _gy1 + 22 * S)]:
                        if _alt[0] >= _vis[0] + 4 * S and _alt[1] >= _vis[1] + 4 * S and _alt[2] <= _vis[2] - 4 * S and _alt[3] <= _vis[3] - 4 * S and not any(ovb(_alt, z) for z in avoid + kb_ + list(grp_pre.values())):
                            _moved = _alt; break
                if _moved is None:
                    dropped.append((g_[0], 'city tambahan: mengalah ke label negara')); continue
                g_ = (g_[0], g_[1], g_[2], g_[3], g_[4], _moved)
            if any(ovb(g_[4], z) or ovb(g_[5], z) for z in avoid):
                if label_hierarki and g_[0].lower() in _event_kota:
                    pass  # kota penting event: zona avoid itu zona event-nya sendiri (pin/shield di titik sama); kastil+nama wajib tampil seperti sampel terkunci, bukan gugur 'city: event zone'
                elif g_[0].lower() in {n_.lower() for n_ in LEADER_CITIES}: pend_leader.append(g_); continue
                else: dropped.append((g_[0], 'city: event zone')); continue
            if any(ovb(g_[4], z) or ovb(g_[5], z) for z in kb_):
                if g_[0].lower() in lite and not any(ovb(g_[5], z) for z in kb_):   # story city that lost: dot + name only, no shield
                    g_ = (g_[0], g_[1], g_[2], None, None, g_[5]); kept.append(g_); kb_.append(g_[5]); continue
                dropped.append((g_[0], 'city: conflict')); continue
            kept.append(g_); kb_ += [g_[4], g_[5]]
        city_geo = kept
        if label_hierarki:   # label negara PRIORITAS (font 1,40x nomor 3 terkunci 19:44): Champagne tidak hilang, Rum tidak terpotong; geser ke tempat bebas / clamp ke frame, jangan drop karena kota
            _city_boxes = kb_
            for _gid in list(dict.fromkeys(lab_gid)):
                _b = grp_pre[_gid]
                def _bad(_bb, _gid=_gid):
                    return (_bb[0] < 4 * S or _bb[1] < 52 * S or _bb[2] > W * VIS[0] - 4 * S or _bb[3] > H * VIS[1] - 4 * S
                            or any(ovb(_bb, z) for z in _city_boxes) or any(ovb(_bb, z) for z in avoid)
                            or any(ovb(_bb, q) for g2, q in grp_pre.items() if g2 != _gid))
                if not _bad(_b): continue
                _cands = []
                _geom_label = _auto_geom.get(_gid)
                _cx0, _cy0 = lab_geom.get(_gid, ((_b[0]+_b[2])/2, (_b[1]+_b[3])/2))[:2]
                for _dy in range(-160, 161, 8):
                    for _dx in range(-260, 261, 8):
                        _bb = (_b[0] + _dx * S, _b[1] + _dy * S, _b[2] + _dx * S, _b[3] + _dy * S)
                        if _geom_label is not None:
                            # Anchor label negara/vassal WAJIB tetap di
                            # poligonnya sendiri (analisis Skipper
                            # 22:14; Champagne harness jatuh di HRE,
                            # FRANCE di Angevin, BULGARIA di
                            # Byzantine). Geser demi kota tidak boleh
                            # memindahkan label ke wilayah lain.
                            from shapely.geometry import Point as _PtLabel
                            _lon, _lat = v.unproj(_cx0 + _dx * S, _cy0 + _dy * S)
                            if not _geom_label.contains(_PtLabel(float(_lon), float(_lat))):
                                continue
                        if not _bad(_bb): _cands.append((abs(_dx) + abs(_dy) * 1.4, _dx * S, _dy * S))
                if not _cands:
                    if _geom_label is not None:
                        _cands = [(0, 0, 0)]   # tetap di anchor poligon sendiri; overlap kota lebih jujur daripada label di negara lain
                    else:   # label eksplisit lama: clamp ke frame saja
                        _dx = min(max(4 * S - _b[0], 0), W * VIS[0] - 4 * S - _b[2]) if _b[0] < 4 * S or _b[2] > W * VIS[0] - 4 * S else 0
                        _dy = min(max(52 * S - _b[1], 0), H * VIS[1] - 4 * S - _b[3]) if _b[1] < 52 * S or _b[3] > H * VIS[1] - 4 * S else 0
                        _cands = [(0, _dx, _dy)]
                _, _dx, _dy = min(_cands)
                if _dx or _dy:
                    lab_paths = [(pth + [_dx, _dy], ln, f, tr) if gid == _gid else (pth, ln, f, tr) for (pth, ln, f, tr), gid in zip(lab_paths, lab_gid)]
                    lab_boxes = [(b[0] + _dx, b[1] + _dy, b[2] + _dx, b[3] + _dy) if gid == _gid else b for b, gid in zip(lab_boxes, lab_gid)]
                    grp_pre[_gid] = (_b[0] + _dx, _b[1] + _dy, _b[2] + _dx, _b[3] + _dy)
                    if _gid in lab_geom: lab_geom[_gid] = (lab_geom[_gid][0] + _dx, lab_geom[_gid][1] + _dy, lab_geom[_gid][2], lab_geom[_gid][3] if len(lab_geom[_gid]) > 3 else 0)
        keep_l = [i for i, (b, gid) in enumerate(zip(lab_boxes, lab_gid)) if not any(ovb(grp_pre[gid], z) for z in kb_) and not any(ovb(grp_pre[gid], z) for z in avoid) and grp_pre[gid][0] >= 4 * S and grp_pre[gid][1] >= 4 * S and grp_pre[gid][2] <= W * VIS[0] - 4 * S and grp_pre[gid][3] <= H * VIS[1] - 4 * S]   # also: label cut by the frame edge = not drawn (no cut text)
        for i in range(len(lab_gid)):
            if i not in keep_l and lab_gid[i] not in [lab_gid[j] for j in keep_l]: dropped.append((lab_gid[i].replace('|', ' '), 'label: crosses city or frame edge'))
        lab_paths = [lab_paths[i] for i in keep_l]; lab_boxes = [lab_boxes[i] for i in keep_l]; lab_gid = [lab_gid[i] for i in keep_l]
    leaders = []
    if tidy and pend_leader:   # dot stays on the city, name goes to the nearest free spot, one straight leader line dot -> label
        grp_f = {}
        for b, gid in zip(lab_boxes, lab_gid):
            o = grp_f.get(gid); grp_f[gid] = b if o is None else (min(o[0], b[0]), min(o[1], b[1]), max(o[2], b[2]), max(o[3], b[3]))
        def _hit(bx, zs): return any(ovb(bx, z) for z in zs)
        def _seg_ok(x0, y0, x1, y1):
            for k in range(1, 17):
                px_, py_ = x0 + (x1 - x0) * k / 17, y0 + (y1 - y0) * k / 17
                if any(z[0] <= px_ <= z[2] and z[1] <= py_ <= z[3] for z in avoid): return False
            return True
        for g_ in pend_leader:
            n, x, y = g_[0], g_[1], g_[2]; bw = text_w(fc, n) + 16 * S; bh = 24 * S; spot = None
            if any(ovb((x - 4 * S, y - 4 * S, x + 4 * S, y + 4 * S), z) for z in avoid): dropped.append((n, 'city: event zone')); continue   # the dot itself would sit under the tag
            for r in (44, 66, 90, 118, 150):
                for adeg in (-90, 90, 180, 0, -135, -45, 135, 45, -112, -68, 112, 68, 157, 23, -157, -23):
                    a_ = math.radians(adeg); cx_, cy_ = x + r * S * math.cos(a_), y + r * S * math.sin(a_)
                    bx = (cx_ - bw / 2, cy_ - bh / 2, cx_ + bw / 2, cy_ + bh / 2)
                    if bx[0] < 10 * S or bx[1] < 10 * S or bx[2] > W * VIS[0] - 10 * S or bx[3] > H * VIS[1] - 10 * S: continue
                    if _hit(bx, avoid) or _hit(bx, kb_) or _hit(bx, [l_[3] for l_ in leaders]) or _hit(bx, list(grp_f.values())) or not _seg_ok(x, y, cx_, cy_): continue
                    if any(abs(cx_ - o[1]) < bw / 2 + 6 * S and abs(cy_ - o[2]) < bh / 2 + 6 * S for o in city_geo): continue
                    spot = (cx_, cy_, bx); break
                if spot: break
            if spot: leaders.append((n, x, y, spot[2], spot[0], spot[1])); kbox(spot[2], 3 * S)
            else: dropped.append((n, 'city: event zone'))
    for g_ in city_geo:
        if g_[4] is not None: kbox(g_[4], 3 * S)
        kbox(g_[5], 3 * S)
    pts = None
    if route:
        rx, ry = v.proj(np.array([p[0] for p in route]), np.array([p[1] for p in route]))
        core = cv2.erode((~land).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
        _, (iy, ix) = ndi.distance_transform_edt(~core, return_indices=True)
        def to_sea(q):
            out = q.copy()
            for i, (x, y) in enumerate(q):
                xi, yi = int(min(max(x, 0), W - 1)), int(min(max(y, 0), H - 1))
                if not core[yi, xi]: out[i] = (ix[yi, xi], iy[yi, xi])
            return out
        wp = to_sea(np.stack([rx, ry], 1)); wp[0] = (rx[0], ry[0]); pts = chaikin(wp, 2)
    # ---- coast ripples + borders (inactive dashed, active solid)
    sea = (~land).astype(np.uint8); dist = cv2.distanceTransform(sea, cv2.DIST_L2, 5)
    rip = Image.new('RGBA', (W, H), (0, 0, 0, 0)); rd = ImageDraw.Draw(rip)
    for dpx, al in ((7, 120), (14, 80), (22, 45)):
        M = ((dist <= dpx * S) | land).astype(np.uint8)
        cn, _ = cv2.findContours(M, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
        for c in cn:
            if len(c) < 160: continue
            p = c[:, 0, :].astype(float)
            edge = (p[:, 0] < 4 * S) | (p[:, 0] > W - 4 * S) | (p[:, 1] < 4 * S) | (p[:, 1] > H - 4 * S)
            dashed(rd, p[~edge][::2] if (~edge).sum() > 20 else p, 26 * S, 8 * S, (104, 124, 132, al), max(1, S))
    bl_in = Image.new('RGBA', (W, H), (0, 0, 0, 0)); bi = ImageDraw.Draw(bl_in); bl_ac = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ba = ImageDraw.Draw(bl_ac)
    if tidy:   # each border segment once (partition.edge_lines)
        from partition import edge_lines
        act_l, ina_l = edge_lines(v, wash, active)
        for w, ring in act_l:
            dark = tuple(int(c * 0.45) for c in w['color']); ba.line([tuple(p) for p in ring], fill=dark + (255,), width=int(1.0 * S), joint='curve')
        nowash = BG_DENS <= 0   # no background wash: the dashed border alone must carry the realm limits
        for w, ring in ina_l: dashed(bi, ring, (7 if nowash else 2) * S, 5 * S, (96, 58, 44, 255), max(1, int((1.7 if nowash else 0.9) * S)))
    else:
      for w in wash:
        for ring in rings_px(v, w['geom']):
            if w['name'] in active:
                dark = tuple(int(c * 0.45) for c in w['color']); ba.line([tuple(p) for p in ring], fill=dark + (255,), width=int(1.0 * S), joint='curve')
            else: dashed(bi, ring, 2 * S, 6 * S, (112, 72, 58, 255), max(1, int(0.9 * S)))
    lm = cv2.dilate(land.astype(np.uint8), np.ones((5, 5), np.uint8))
    def clip_edges(layer):
        a = np.asarray(layer.getchannel('A'), np.float32) * lm; a[:3 * S] = 0; a[-3 * S:] = 0; a[:, :3 * S] = 0; a[:, -3 * S:] = 0
        layer.putalpha(Image.fromarray(a.astype(np.uint8)))
    clip_edges(bl_in); clip_edges(bl_ac)
    base_rgb = img   # caller may add its own hatches before base is built: see finish()
    def finish(img_rgb):
        L = to_rgba(img_rgb)
        L.alpha_composite(rip)
        if not gradasi:   # gradasi ep2+ terkunci: tanpa outline dashed/solid, rembesan gradasi yang membawa batas
            L.alpha_composite(with_opacity(bl_in, (0.85 if BG_DENS <= 0 else 0.55) if tidy else 0.35)); L.alpha_composite(with_opacity(bl_ac, 0.7))
        return L
    # ---- names layer (labels, cities, route) with the mockup's soft shadow
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for pth, ln, f, tr in lab_paths: text_on_path(lay, pth, ln, f, (120, 95, 60, 220) if label_hierarki else (48, 36, 28, 255), track=tr)   # wilayah A renggang sepia ep2+
    if label_hierarki:   # shield di ATAS nama negara nomor 1 TERKUNCI (Skipper 2026-12-21 19:08 shield dipindah dari castle ke nama negara, 19:12 samping kiri/kanan diuji, 19:16 '1 aja' memilih di atas); shield castle dihapus di bawah
        from label_hierarki import draw_shield_kecil as _dsk, SHIELD_NAIK_REGION as _shield_naik, skala_simbol as _skala_shield, shield_negara as _shield_negara   # shield naik 8*S nomor 2 terkunci 19:27
        _d = ImageDraw.Draw(lay)
        for _gid in dict.fromkeys(lab_gid):
            if _gid not in lab_geom: continue
            _x, _y, _sz = lab_geom[_gid][:3]; _bow = lab_geom[_gid][3] if len(lab_geom[_gid]) > 3 else 0; _baris = _gid.count('|') + 1
            _tok = set(_gid.replace('|', ' ').upper().split())
            _cand = [w for w in wash if _tok and (_tok <= set(w['name'].upper().replace('-', ' ').split()) or set(w['name'].upper().replace('-', ' ').split()) <= _tok)]
            _col = min(_cand, key=lambda w: w['geom'].area)['color'] if _cand else (120, 95, 60)
            # shield POLOS registry SHIELD_NEGARA (Skipper 2026-12-22
            # 21:52): Abbasid hitam, Mongol putih; tak terdaftar =
            # polos warna wash. Registry sebelumnya belum terpasang
            # ke renderer ini (shield ikut warna wash) — dipasang
            # 2026-12-23 render base kita Baghdad.
            _field, _charge = _col, None
            for _t in sorted(_tok):
                _f2, _c2 = _shield_negara(_t, _col)
                if _f2 != tuple(_col[:3]) or _c2:
                    _field, _charge = _f2, _c2; break
            _shx = _skala_shield(level, 'shield_negara'); _w, _h = 26 * _sk * S * _shx, 32 * _sk * S * _shx   # 2x shield castle lama, terbaca di atas label (sheet shield-negara/samping)
            _atas = _y - (_baris - 1) / 2 * _sz * S * 1.15
            _dsk(_d, _x, _atas - _bow - _sz * S * 1.05 - _h / 2 - 3 * S - _shield_naik * S, _w, _h, _field, charge=_charge)   # shield dari titik tertinggi busur label: jarak konstan label pendek/panjang (Skipper 20:09-20:11); naik 8xS nomor 2 tetap
    _extra_boxes = []
    if label_hierarki:
        from label_hierarki import draw_label_laut, draw_label_sungai, skala_font as _sf, SEA_REGION_JELAS as _sea_jelas
        _aman_label = (_vis[0] + 52 * S, _vis[1] + 52 * S, _vis[2] - 52 * S, _vis[3] - 52 * S)   # font SEA presisi (Skipper 2026-12-22 22:12, river dibatalkan 22:24): footprint laut utuh di dalam border sobek
        _hind_label = list(lab_boxes) + list(avoid) + [b_tx for _n,_x,_y,_ch,_bs,b_tx in city_geo if b_tx] + [(x-34*S,y-34*S,x+34*S,y+34*S) for _n,x,y,_ch,_bs,_bt in city_geo]
        for lb in label_laut or ():   # laut italic sejajar ombak dari data-shot: {text, lon, lat, angle}; anchor digeser presisi sampai footprint teks+ombak di air
            _lx, _ly = P(lb['lon'], lb['lat'])
            _extra_boxes.append(draw_label_laut(lay, _lx, _ly, lb['text'], font(16 * _sk * _sf(level, 'laut') * S, italic=True), 7 * _sk * _sf(level, 'laut') * S, angle=lb.get('angle', 5), alpha=255, color=_sea_jelas, hindari=_hind_label + _extra_boxes, aman=_aman_label, land=land))   # nama laut diperjelas opsi B terkunci 19:31: 1,25x alpha penuh warna tegas, region saja
        from label_hierarki import sungai_tergambar
        for lb in sungai_tergambar(v.bbox, DATA, level_sungai, sungai_cerita=label_sungai or ()):   # nama sungai "Nama R." TERKUNCI 19:26: river route diperbaiki 19:51 semua wilayah region ep2+: seleksi sungai utuh ambang 120 km busur river_route sama dengan garis landscape sungai_route utuh-km-ep2, sungai cerita data-shot label_sungai eksplisit, nama ganda seragam, anchor tengah busur
            _pts = [P(lo_, la_) for lo_, la_ in lb['pts']]
            _hind = [b_tx for _n,_x,_y,_ch,_bs,b_tx in city_geo if b_tx] + [(x-34*S,y-34*S,x+34*S,y+34*S) for _n,x,y,_ch,_bs,_bt in city_geo] + list(_extra_boxes)
            _b = draw_label_sungai(lay, _pts, lb['text'], font(14 * _sk * _sf(level, 'sungai') * S, italic=True), track=S * _sk, hindari=_hind)   # anchor tengah busur digeser bila menabrak kota/label (Seine/Paris); presisi river DIBATALKAN Skipper 22:24, sea saja yang presisi   # font sungai dinaikkan opsi B terkunci 19:31: 1,25x region saja
            if _b: _extra_boxes.append(_b)
        d = ImageDraw.Draw(lay)
    for n, x, y, ch, b_sh, b_tx in city_geo:
        _kind = city_kind.get(n) if label_hierarki else None
        _fc = fc_penting if _kind == 'penting' else (fc_biasa if _kind == 'biasa' else fc)
        if _kind == 'penting':
            from label_hierarki import draw_kastil_lingkaran_merah
            draw_kastil_lingkaran_merah(d, x, y, 17 * _sk * S * _ku)   # kota utama 1,55x nomor 3; shield castle DIHAPUS, shield pindah di atas nama negara (terkunci 19:16 '1 aja')
        elif _kind == 'biasa':
            from label_hierarki import draw_titik_kota_merah
            draw_titik_kota_merah(d, x, y, 4 * _sk * S * _kk)   # kota kecil 2,10x nomor 3
        else:
            d.ellipse([x - 3 * S, y - 3 * S, x + 3 * S, y + 3 * S], fill=GOLD, outline=(90, 60, 20, 255), width=S)
            if b_sh is not None: sx, sy = (b_sh[0] + b_sh[2]) / 2, (b_sh[1] + b_sh[3]) / 2; shield(d, sx, sy, 13 * S, 17 * S, tuple(int(c * 0.7) for c in city_col[n]), ch)
        _evk = _event_kota.get(n.lower()) if _kind == 'penting' else None
        if _evk:   # nomor 3 TERKUNCI 20:20: nama kota penting warna font event + tahun kecil sejajar, SATU label, tidak dobel
            _col_ev = tuple(_evk.get('warna', RED)) + (255,)
            _nw = text_w(_fc, n); _tw_ev = _nw + ((6 * _sk * S + text_w(fc_event_tahun, _evk['tahun'])) if _evk.get('tahun') else 0)
            if b_tx[0] > x: _tx0 = b_tx[0] + 1 * S
            elif b_tx[2] < x: _tx0 = b_tx[2] - 1 * S - _tw_ev
            else: _tx0 = (b_tx[0] + b_tx[2]) / 2 - _tw_ev / 2
            _ty = (b_tx[1] + b_tx[3]) / 2
            d.text((_tx0, _ty), n, font=_fc, fill=_col_ev, anchor='lm', stroke_width=3 * S // 2, stroke_fill=PAPERC + (235,))
            if _evk.get('tahun'):
                d.text((_tx0 + _nw + 6 * _sk * S, _ty), _evk['tahun'], font=fc_event_tahun, fill=_col_ev, anchor='lm', stroke_width=3 * S // 2, stroke_fill=PAPERC + (235,))
        elif b_tx[0] > x: d.text((b_tx[0] + 1 * S, (b_tx[1] + b_tx[3]) / 2), n, font=_fc, fill=INK, anchor='lm', stroke_width=3 * S // 2, stroke_fill=PAPERC + (235,))
        elif b_tx[2] < x: d.text((b_tx[2] - 1 * S, (b_tx[1] + b_tx[3]) / 2), n, font=_fc, fill=INK, anchor='rm', stroke_width=3 * S // 2, stroke_fill=PAPERC + (235,))
        else: d.text(((b_tx[0] + b_tx[2]) / 2, (b_tx[1] + b_tx[3]) / 2), n, font=_fc, fill=INK, anchor='mm', stroke_width=3 * S // 2, stroke_fill=PAPERC + (235,))   # name moved above/below the dot (N2)
    for n, x, y, bx, cx_, cy_ in leaders:   # leader line (under dot + name), then dot, then the name on its own paper-halo
        hw = (bx[2] - bx[0]) / 2; hh = (bx[3] - bx[1]) / 2; t_ = min(hw / max(abs(cx_ - x), 1e-6), hh / max(abs(cy_ - y), 1e-6), 1.0)
        ex, ey = cx_ - (cx_ - x) * t_ * 0.0, cy_   # ends inside the label (centre) as the engine's other leader lines
        d.line([(x, y), (ex, ey)], fill=(90, 60, 20, 255), width=max(1, int(1.6 * S)))
    for n, x, y, bx, cx_, cy_ in leaders:
        d.ellipse([x - 3 * S, y - 3 * S, x + 3 * S, y + 3 * S], fill=GOLD, outline=(90, 60, 20, 255), width=S)
    for n, x, y, bx, cx_, cy_ in leaders:
        d.rounded_rectangle([bx[0] + 2 * S, bx[1] + 2 * S, bx[2] - 2 * S, bx[3] - 2 * S], radius=3 * S, fill=PAPERC + (235,), outline=(90, 60, 20, 255), width=max(1, S))
        d.text((cx_, cy_), n, font=fc, fill=INK, anchor='mm')
    if pts is not None:
        dashed(d, pts[:-6], 11 * S, 8 * S, BLUE + (255,), 3 * S)
        a = pts[-1]; b = pts[-9]; ang = math.atan2(a[1] - b[1], a[0] - b[0]); hl = 17 * S
        d.polygon([tuple(a), (a[0] - hl * math.cos(ang - .45), a[1] - hl * math.sin(ang - .45)), (a[0] - hl * math.cos(ang + .45), a[1] - hl * math.sin(ang + .45))], fill=BLUE + (255,))
    names = shadow_pass(lay, blur=4, off=(3, 4), alpha=55)   # already contains the layer itself
    grp = {}
    for b, gid in zip(lab_boxes, lab_gid):
        o = grp.get(gid); grp[gid] = b if o is None else (min(o[0], b[0]), min(o[1], b[1]), max(o[2], b[2]), max(o[3], b[3]))
    allb = list(grp.values()) + [g[4] for g in city_geo if g[4]] + [g[5] for g in city_geo] + [l_[3] for l_ in leaders] + _extra_boxes
    ov = lambda a, b: not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])
    pairs = [(i, j) for i in range(len(allb)) for j in range(i + 1, len(allb)) if ov(allb[i], allb[j])]
    return dict(img=img, land=land, rel=rel, wash=wash, finish=finish, names=names, boxes=allb, overlaps=pairs, route_pts=pts, dropped=dropped)
