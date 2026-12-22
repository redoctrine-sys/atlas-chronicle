"""Tactical map drawer = the locked v17 mockup script (build_tactical16.py) turned into a callable function.
Same calls, same order, same constants as the script. NOT part of the drawer (engine adds them per shot): title, date card, legend, scale, double frame, movement arrow.
Per-shot inputs: view, clio polities, active set, auto labels, cities. Rivers = every named Natural Earth river crossing the view (mockup: Seine, Marne).
Returns the map WITHOUT names (trees/rivers/borders baked in `finish`) and the names layer separately, like region_v17."""
import math
from info import *
from sym16 import *

SMOOTH_DEG = 0.15
BG_DENS = 0.26
VASSAL_DENS = 0.35   # vassal of an event party: same colour family, below the event realm's 0.55
CALIB = None
RIVER_MIN_DEG = 3.6   # engine shots are 8-20x wider than the mockup (450 km): only rivers that cross a good part of the view, else the map is a net of blue lines
RIVER_BIG_DEG = 6.0
def _calib():
    global CALIB
    if CALIB is None:
        import json
        CALIB = json.load(open(os.path.join(HERE, 'calib.json')))['tactical']
    return CALIB

def render_tactical(v, clio, active, labels=(), cities=(), grey=(), auto_labels=(), city_col=None, hatch_geom=None, rivers_on=True, trees_on=True, seeds=None, avoid=(), inside=None, tidy=True, gradasi=None, label_hierarki=False, label_laut=(), sungai_cerita=(), event_kota=None, sea_wash=None):   # label_hierarki ep2+ terkunci (Skipper 2026-12-21 18:04-18:11); sungai_cerita = nama sungai cerita dari data-shot
    """labels: [(text, lon, lat, size, track)] fixed; auto_labels: [(text, geom, two_line)] placed by pole of inaccessibility (info.label_fit);
    cities: [(name, lon, lat, kind)] kind 'star' (capital) / 'dot'; hatch_geom: disputed land (shapely) drawn with the mockup hatch."""
    CAL = _calib()
    wash = build_washes(v, clio)
    if tidy: from partition import tidy_washes; wash = tidy_washes(wash, smooth=SMOOTH_DEG)
    if tidy: from partition import recolor_background; recolor_background(wash, active)   # background realms: own hues, never an event party's
    _pk = gradasi['peak'] if gradasi else None   # gradasi ep2+: dens = PEAK di garis batas
    for w in wash:
        w['dens'] = (_pk['act'] if w['name'] in active else ((_pk['vas'] if w.get('vassal_event') else _pk['bg']) if tidy else _pk['bg'])) if gradasi else (0.55 if w['name'] in active else ((VASSAL_DENS if w.get('vassal_event') else BG_DENS) if tidy else 0.20))      # same wash rule as region (Ridho 2026-12-15)
        if w['name'] in grey: w['color'] = (120, 118, 112); w['dens'] = _pk['grey'] if gradasi else 0.26   # grey = faded but VISIBLE wash (region BG dens 0 made grey realms vanish, B17-17; act+grey capped, B13-10)
    img, land, rel, fac = render_base(v, seeds or SEEDS_DEFAULT, wash, gain=CAL['gain'], palette='beige', dL=CAL['dL'], cs=CAL['cs'], tint=0.4, sea=(241, 236, 225), gradasi=gradasi, sea_wash=sea_wash)
    if gradasi:
        pass   # gradasi ep2+ terkunci: tanpa outline dashed/solid/border_lines
    elif tidy:   # each border segment once: active solid (dark tone of the polity), others dashed sepia
        from partition import edge_lines
        act_l, ina_l = edge_lines(v, wash, active)
        bl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(bl)
        for w, ring in ina_l: dashed(bd, ring, 9 * S, 6 * S, (112, 72, 58, 255), max(1, int(1.2 * S)))
        a_in = np.asarray(bl.getchannel('A'), np.float32) / 255 * 0.55
        bl2 = Image.new('RGBA', (W, H), (0, 0, 0, 0)); bd2 = ImageDraw.Draw(bl2)
        for w, ring in act_l: bd2.line([tuple(p) for p in ring], fill=tuple(int(c * 0.45) for c in w['color']) + (255,), width=int(1.4 * S), joint='curve')
        lm = cv2.dilate(land.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32)
        a2 = np.asarray(bl2.getchannel('A'), np.float32) / 255 * 0.7 * lm; c2 = np.asarray(bl2.convert('RGB'), np.float32)
        a_in = a_in * lm
        for a_ in (a_in, a2): a_[:3 * S, :] = 0; a_[-3 * S:, :] = 0; a_[:, :3 * S] = 0; a_[:, -3 * S:] = 0
        img = apply_alpha(img, a_in, (112, 72, 58)); img = img * (1 - a2[..., None]) + c2 * a2[..., None]
    else:
        img = border_lines(v, wash, land, img, col=(112, 72, 58), width=1.2, alpha=0.4)
    if hatch_geom is not None and not hatch_geom.is_empty:
        hm, mm = hatch(v, hatch_geom, land, spacing=6, width=1.8); img = apply_alpha(img, hm, (128, 38, 48))
    P = lambda lo, la: tuple(float(a) for a in v.proj(lo, la)); F = lambda t: t * S
    def lbl_box(x, y, t, sz, tr):
        f = font(sz * S, bold=True); w_ = text_w(f, t, tr * S); h_ = sz * S * 1.2; return (x - w_ / 2, y - h_ / 2, x + w_ / 2, y + h_ / 2)
    items = [(t, *P(lo, la), sz, tr) for t, lo, la, sz, tr in labels]
    for txt, geom, two in auto_labels:
        if inside: from partition import geom_inside_box; geom = geom_inside_box(v, geom, inside)
        if avoid: from partition import geom_minus_boxes; geom = geom_minus_boxes(v, geom, avoid)   # free spot of the polygon, away from tag/shield zones
        r_ = label_fit(v, geom, txt, 20, 5, min_size=10, two_line=two, inside=inside)
        if r_: x_, y_, sz_, ln_ = r_; items.append((ln_, x_, y_, sz_, max(2, round(sz_ * 0.27))))
    fc = font(15 * S, bold=True)
    fc_penting = font(19 * S, bold=True); fc_biasa = font(13 * S, italic=True)   # hierarki ep2+: serif besar kota penting, italic kecil kota cerita
    fc_event_tahun = font(19 * 0.62 * S, bold=True)   # tahun kecil sejajar nama kota penting event nomor 3 TERKUNCI 20:20
    _event_kota = {str(k).lower(): v for k, v in (event_kota or {}).items()} if label_hierarki else {}
    if label_hierarki: items = items[:2]   # wilayah A dikurangi di tactical: maks 2 label wilayah
    keep = np.zeros((H, W), np.uint8); boxes = {}
    def kb(name, b, m=4 * S):
        cv2.rectangle(keep, (int(b[0] - m), int(b[1] - m)), (int(b[2] + m), int(b[3] + m)), 1, -1); boxes[name] = b
    placed = []; dropped = []; _seen_txt = set()
    for t, x, y, sz, tr in items:
        if t.replace(chr(10), ' ').strip().upper() in _seen_txt: dropped.append((t.replace(chr(10), ' '), 'duplicate label')); continue   # G5 dedup: one realm, one label
        if not (40 < x < W - 40 and 30 < y < H - 30): dropped.append((t.replace(chr(10), ' '), 'outside frame')); continue
        f = font(sz * S, bold=True); ls_ = t.split('\n'); wd_ = max(text_w(f, ln, tr * S) for ln in ls_); ht_ = sz * S * 1.12 * len(ls_)
        b = (x - wd_ / 2, y - ht_ / 2, x + wd_ / 2, y + ht_ / 2)
        if any(not (b[2] + 6 * S <= q[0] or q[2] + 6 * S <= b[0] or b[3] + 4 * S <= q[1] or q[3] + 4 * S <= b[1]) for q in [p[1] for p in placed] + list(avoid)):
            dropped.append((t.replace(chr(10), ' '), 'avoid zone' if any(not (b[2] + 6 * S <= q[0] or q[2] + 6 * S <= b[0] or b[3] + 4 * S <= q[1] or q[3] + 4 * S <= b[1]) for q in avoid) else 'overlaps label')); continue
        placed.append(((t, x, y, sz, tr), b)); _seen_txt.add(t.replace(chr(10), ' ').strip().upper()); kb(t.replace('\n', ' '), b)
    city_geo = []
    _vis = inside if inside else (0, 0, W, H)   # visible window: name cut by the frame edge flips left of its dot, or is not drawn (2026-12-19)
    for n, lo, la, kind in cities:
        x, y = P(lo, la)
        if not (_vis[0] + 10 * S < x < _vis[2] - 10 * S and _vis[1] + 10 * S < y < _vis[3] - 10 * S): continue
        tw = text_w(fc_penting if (label_hierarki and kind == 'star') else (fc_biasa if label_hierarki else fc), n)
        _evk = _event_kota.get(n.lower()) if (label_hierarki and kind == 'star') else None
        if _evk and _evk.get('tahun'): tw += 6 * S + text_w(fc_event_tahun, _evk['tahun'])   # satu label nama kota + tahun kecil sejajar (nomor 3 20:20)
        _hit = lambda bb: any(not (bb[2] + 4 * S <= q[0] or q[2] + 4 * S <= bb[0] or bb[3] + 3 * S <= q[1] or q[3] + 3 * S <= bb[1]) for q in [p[1] for p in placed] + list(avoid) + [g[4] for g in city_geo])
        _in = lambda bb: bb[0] >= _vis[0] + 4 * S and bb[1] >= _vis[1] + 4 * S and bb[2] <= _vis[2] - 4 * S and bb[3] <= _vis[3] - 4 * S
        # a city name is MOVED, never deleted for a collision (review v3 N2: PARIS/ROUEN B7-17..19):
        # right, left, above, below, then diagonals, before the dot-only last resort
        _cands = [(x + F(10), y - F(11), x + F(12) + tw, y + F(11)), (x - F(12) - tw, y - F(11), x - F(10), y + F(11)),
                  (x - tw / 2, y - F(30), x + tw / 2, y - F(10)), (x - tw / 2, y + F(12), x + tw / 2, y + F(32)),
                  (x + F(10), y - F(32), x + F(12) + tw, y - F(12)), (x - F(12) - tw, y - F(32), x - F(10), y - F(12)),
                  (x + F(10), y + F(14), x + F(12) + tw, y + F(34)), (x - F(12) - tw, y + F(14), x - F(10), y + F(34))]
        b = next((bb for bb in _cands if _in(bb) and not _hit(bb)), None)
        if b is None:   # every spot collides or leaves the frame: dot stays, name is not drawn over another label
            dropped.append((n, 'city: name overlaps label')); cv2.circle(keep, (int(x), int(y)), int(F(12)), 1, -1); city_geo.append((n, x, y, kind, (x, y, x, y))); continue
        kb('city:' + n, b, 3 * S); cv2.circle(keep, (int(x), int(y)), int(F(12)), 1, -1); city_geo.append((n, x, y, kind, b))
    rivers = []
    if rivers_on:
        bb = box(*v.bbox)
        for n_, g in load_rivers_all():
            gi = g.intersection(bb)
            for ls in (gi.geoms if hasattr(gi, 'geoms') else [gi]):
                if ls.is_empty or ls.geom_type != 'LineString' or ls.length < RIVER_MIN_DEG: continue
                c = np.array(ls.coords); x, y = v.proj(c[:, 0], c[:, 1]); pts = np.stack([x, y], 1)
                big = ls.length > RIVER_BIG_DEG
                rivers.append((big, snap_to_valley(v, pts, search=18 * S) if big else chaikin(pts, 2), n_))
    rm = np.zeros((H, W), np.uint8)
    for big, pp, _rn in rivers: cv2.polylines(rm, [pp.astype(np.int32)], False, 1, int(F(9)))
    keep |= rm
    # ---- tree icons (ink): wooded patches + steeper slopes (mockup experiment, kept)
    nt = 0; lay_t = Image.new('RGBA', (W, H), (0, 0, 0, 0)); td = ImageDraw.Draw(lay_t)
    if trees_on:
        wood = cv2.GaussianBlur(noise(F(40), 23), (0, 0), F(16)); wood = (wood - wood.mean()) / (wood.std() + 1e-6)
        PL = Placer(keep, seed=16); ok = land & (wood > 0.85)
        nt = PL.scatter('tree', ok, lambda x, y: F(6.5), F(5.5), lambda x, y, r: tree_var(td, x, y, float(r.uniform(4.0, 6.0)) * S, r), n_try=160000)
    def finish(img_rgb):
        L = to_rgba(img_rgb); L.alpha_composite(lay_t); return L
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for big, pp, _rn in rivers: river_ribbon(d, pp, (3.4 if big else 2.2) * S, under=(210, 196, 166), fill=(150, 176, 188), edge=(70, 84, 92))
    _extra_boxes = []
    if label_hierarki:
        from label_hierarki import draw_label_laut, draw_label_sungai, format_nama_sungai
        _aman_label = (_vis[0] + 52 * S, _vis[1] + 52 * S, _vis[2] - 52 * S, _vis[3] - 52 * S)   # font SEA presisi (Skipper 2026-12-22 22:12, river dibatalkan 22:24)
        _hind_label = [p[1] for p in placed] + list(avoid) + [g[4] for g in city_geo if g[4]] + [(g[1]-30*S,g[2]-30*S,g[1]+30*S,g[2]+30*S) for g in city_geo]
        _story = {str(x).lower() for x in (sungai_cerita or ())}
        _done_river = set()
        for big, pp, rn in rivers:   # sungai A: italic biru mengikuti alur, sungai cerita (nama dari data-shot; tanpa daftar: sungai besar saja, maks 2)
            if not rn or rn.lower() in _done_river: continue
            if _story and rn.lower() not in _story: continue
            if not _story and not big: continue
            if len(_done_river) >= 2: break
            _b = draw_label_sungai(lay, [tuple(q) for q in pp], format_nama_sungai(rn), font(14 * S, italic=True), track=S)   # river anchor tengah busur lama; presisi river dibatalkan Skipper 22:24
            if _b: _extra_boxes.append(_b); _done_river.add(rn.lower())
        for lb in label_laut or ():   # laut italic sejajar ombak dari data-shot
            _lx, _ly = P(lb['lon'], lb['lat'])
            _extra_boxes.append(draw_label_laut(lay, _lx, _ly, lb['text'], font(16 * S, italic=True), 7 * S, angle=lb.get('angle', 5), hindari=_hind_label + _extra_boxes, aman=_aman_label, land=land))
        d = ImageDraw.Draw(lay)
    for (t, x, y, sz, tr), b in placed:
        if label_hierarki:
            draw_label(d, x, y, t, min(sz, 16), tr, col=(120, 95, 60))   # wilayah A renggang sepia, diperkecil di tactical
            # shield di atas nama negara, bukan di castle (terkunci 19:16; perbaikan 20:11 region+tactical):
            # label tactical datar (bow=0), jarak shield ke huruf konstan seperti region sesudah kompensasi busur.
            from label_hierarki import draw_shield_kecil as _dsk, SHIELD_NAIK_REGION as _shield_naik
            _tok = set(t.replace(chr(10), ' ').upper().split())
            _cand = [w for w in wash if _tok and (_tok <= set(w['name'].upper().replace('-', ' ').split()) or set(w['name'].upper().replace('-', ' ').split()) <= _tok)]
            _col = min(_cand, key=lambda w: w['geom'].area)['color'] if _cand else (120, 95, 60)
            _sz = min(sz, 16); _baris = t.count(chr(10)) + 1
            _w, _h = 26 * S, 32 * S
            _atas = y - (_baris - 1) / 2 * _sz * S * 1.15
            draw_shield_kecil(d, x, _atas - _sz * S * 1.05 - _h / 2 - 3 * S - _shield_naik * S, _w, _h, _col)
        else: draw_label(d, x, y, t, sz, tr)
    for n, x, y, kind, b in city_geo:
        _fc = fc_penting if (label_hierarki and kind == 'star') else (fc_biasa if label_hierarki else fc)
        if label_hierarki and kind == 'star':
            from label_hierarki import draw_kastil_lingkaran_merah
            draw_kastil_lingkaran_merah(d, x, y, 17 * S)   # shield castle dihapus; shield di atas nama negara (19:16, region+tactical 20:11)
        elif label_hierarki:
            from label_hierarki import draw_titik_kota_merah
            draw_titik_kota_merah(d, x, y, 4 * S)
        elif kind == 'star': star(d, x, y, F(9), GOLD); d.ellipse([x - F(3.5), y - F(3.5), x + F(3.5), y + F(3.5)], outline=(90, 60, 20, 255), width=S)
        elif kind == 'site': d.ellipse([x - F(9), y - F(9), x + F(9), y + F(9)], fill=MAROON, outline=(255, 255, 255, 255), width=2 * S); d.ellipse([x - F(3), y - F(3), x + F(3), y + F(3)], fill=(255, 255, 255, 255))
        else: d.ellipse([x - F(5), y - F(5), x + F(5), y + F(5)], fill=INK + (255,), outline=PAPERC + (255,), width=S)
        if b[2] > b[0]:   # anchor by where the name ended up: right/left of the dot, or centred above/below it
            _evk = _event_kota.get(n.lower()) if (label_hierarki and kind == 'star') else None
            if _evk:   # nomor 3 TERKUNCI 20:20: nama kota penting warna font event + tahun kecil sejajar, SATU label
                _col_ev = tuple(_evk.get('warna', (168, 52, 38))) + (255,)
                _nw = text_w(_fc, n); _tw_ev = _nw + ((6 * S + text_w(fc_event_tahun, _evk['tahun'])) if _evk.get('tahun') else 0)
                if b[0] > x: _tx0 = b[0]
                elif b[2] < x: _tx0 = b[2] - _tw_ev
                else: _tx0 = (b[0] + b[2]) / 2 - _tw_ev / 2
                _ty = (b[1] + b[3]) / 2
                d.text((_tx0, _ty), n, font=_fc, fill=_col_ev, anchor='lm', stroke_width=2 * S, stroke_fill=PAPERC + (235,))
                if _evk.get('tahun'):
                    d.text((_tx0 + _nw + 6 * S, _ty), _evk['tahun'], font=fc_event_tahun, fill=_col_ev, anchor='lm', stroke_width=2 * S, stroke_fill=PAPERC + (235,))
            elif b[0] > x: d.text((b[0], (b[1] + b[3]) / 2), n, font=_fc, fill=INK, anchor='lm', stroke_width=2 * S, stroke_fill=PAPERC + (235,))
            elif b[2] < x: d.text((b[2], (b[1] + b[3]) / 2), n, font=_fc, fill=INK, anchor='rm', stroke_width=2 * S, stroke_fill=PAPERC + (235,))
            else: d.text(((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), n, font=_fc, fill=INK, anchor='mm', stroke_width=2 * S, stroke_fill=PAPERC + (235,))
    names = shadow_pass(lay, blur=4, off=(3, 4), alpha=55)   # already contains the layer itself
    allb = list(boxes.values()) + _extra_boxes; ov = lambda a, b: not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])
    pairs = [(i, j) for i in range(len(allb)) for j in range(i + 1, len(allb)) if ov(allb[i], allb[j])]
    return dict(img=img, land=land, rel=rel, wash=wash, finish=finish, names=names, boxes=allb, overlaps=pairs, trees=nt, dropped=dropped)

SEEDS_DEFAULT = [(-1.5, 50.2), (0.0, 50.2), (-3.0, 49.0), (-2, 48.6), (18, 34), (34, 43), (-9, 40), (5, 38), (25, 35), (12, 45.5), (2.5, 48.5)]
_RIV = None
def load_rivers_all():
    global _RIV
    if _RIV is None:
        d = json.load(open(os.path.join(DATA, 'ne_10m_rivers_lake_centerlines.geojson'), encoding='utf8'))
        _RIV = [(f['properties']['name'], shape(f['geometry'])) for f in d['features']]
    return _RIV
