"""Landscape layer (Skipper 2026-12-18; pohon per level 2026-12-19): mountain/hill glyphs from the absolute DEM,
unnamed illustrative tree clumps (WAR only: region + tactical = mountains, NO trees/grass; war = trees + mountains),
steppe grass (war only), bolder rivers. A SEPARATE layer drawn after RR['finish'] (before names), enabled per block by style.landscape
(default OFF, so old renders and their cache stay valid). Calm background: low alpha, small glyphs; story elements stay
the clearest (avoid boxes, pin rings and army blocks are kept clear, gate counts any glyph pixel inside them).

draw(L, v, level, seed, avoid, pins, land, style) -> (RGBA image, log dict)
 - L: RGBA map image (render px). v: mapstyle View (v.elev in working px, v.proj lon/lat -> working px, v.bbox).
 - avoid: [(x0,y0,x1,y1)] in render px; pins: [(x,y)] in render px.
Glyph thresholds use absolute metres, never per-frame percentiles, so the same mountain looks the same in every frame.
"""
import json, math, os
import numpy as np
import cv2
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

INK = (74, 56, 40); INK_L = (150, 122, 92); TREE = (70, 104, 60); TREE_D = (46, 74, 44)
GRASS = (150, 140, 70); RIVER = (92, 138, 170); RIVER_D = (60, 104, 140)
# Pohon war ep2+ TERKUNCI (Skipper 2026-12-21 17:35 "4 oke ya? Mungkin pewaranaanya" lalu "2"):
# siluet miniatur tegak ber-bayangan, pewarnaan olive pudar menyatu parchment, tanpa rumput stepa.
# Aktif hanya lewat style.landscape.pohon='miniatur-olive-pudar'; tanpa itu jalur ep1 persis.
MINI_FILL = (148, 146, 112); MINI_OUTLINE = (112, 108, 82); MINI_TRUNK = (110, 100, 76); MINI_HI = (214, 210, 178)


def _miniature_tree(d, x, y, s):
    """Pohon miniatur tegak ber-bayangan (model uji pohon4 warna nomor 2, skala s seperti skrip uji)."""
    r = 7 * s
    d.ellipse([x - r * 0.9 + 3 * s, y - 2 * s, x + r * 1.15 + 3 * s, y + 2.2 * s], fill=(60, 45, 30, 95))
    d.polygon([(x - 1.6 * s, y), (x + 1.6 * s, y), (x + 0.8 * s, y - r * 0.95),
               (x - 0.8 * s, y - r * 0.95)], fill=MINI_TRUNK + (255,))
    for dx, dy, rr in ((-0.5, -1.15, 0.66), (0.5, -1.15, 0.66), (0, -1.55, 0.85)):
        cx, cy = x + dx * r, y + dy * r
        d.ellipse([cx - rr * r, cy - rr * r, cx + rr * r, cy + rr * r],
                  fill=MINI_FILL + (255,), outline=MINI_OUTLINE + (255,))
    d.arc([x - r * 0.8, y - r * 2.35, x + r * 0.45, y - r * 1.15], 120, 250,
          fill=MINI_HI + (220,), width=max(1, round(1.6 * s)))

# per level: (peak_m, hill_m, glyph px at 1280 wide, spacing px, alpha mountains, alpha trees, alpha grass, river px, tree spacing)
LV = {
    'region':   dict(peak=1600, hill=700, g=11, sp=34, a_m=0.62, a_t=0.50, a_g=0.42, riv=2.6, tsp=30),
    'tactical': dict(peak=1100, hill=450, g=14, sp=40, a_m=0.62, a_t=0.36, a_g=0.40, riv=3.4, tsp=48),
    'war':      dict(peak=700,  hill=300, g=16, sp=48, a_m=0.42, a_t=0.34, a_g=0.28, riv=3.0, tsp=44),   # war: calm background, story elements stay clearest
    'micro':    dict(peak=700,  hill=300, g=16, sp=48, a_m=0.42, a_t=0.34, a_g=0.28, riv=3.0, tsp=44),   # micro resmi ep2+ 30 km (Skipper 2026-12-22 16:05 memilih B zoom 30 sungai Cannae khusus micro, menggantikan 60 km): parameter tenang war, BUKAN jatuh default region; pohon/marsh/gunung micro tetap terbuka (tidak digambar sampai vonis)
}
_RIV = None


def _rivers(data_dir):
    global _RIV
    if _RIV is None:
        from shapely.geometry import shape
        p = os.path.join(data_dir, 'ne_10m_rivers_lake_centerlines.geojson')
        d = json.load(open(p, encoding='utf8'))
        _RIV = [shape(f['geometry']) for f in d['features']]
    return _RIV


ARID = [(-18, 14, 38, 32), (34, 12, 60, 32), (44, 24, 76, 38), (52, 36, 66, 45), (74, 36, 96, 43), (100, 38, 112, 43)]   # Sahara, Arabia, Iran/Afghan plateau, Turan, Taklamakan, Gobi: no tree clumps (lon0, lat0, lon1, lat1)


def arid_at(v, xs, ys, Wd, Hd):
    """boolean mask of render px inside ARID boxes"""
    lo0, la0, lo1, la1 = v.bbox[0], v.bbox[1], v.bbox[2], v.bbox[3]
    m = np.zeros((Hd, Wd), bool)
    for a, b, c, d in ARID:
        x0 = int(max(0, (a - lo0) / (lo1 - lo0) * Wd)); x1 = int(min(Wd, (c - lo0) / (lo1 - lo0) * Wd))
        y1 = int(min(Hd, (la1 - b) / (la1 - la0) * Hd)); y0 = int(max(0, (la1 - d) / (la1 - la0) * Hd))
        if x1 > x0 and y1 > y0: m[y0:y1, x0:x1] = True
    return m


def biome(v):
    """steppe grass in the Eurasian steppe belt, else temperate (trees)."""
    lo0, la0, lo1, la1 = v.bbox[0], v.bbox[1], v.bbox[2], v.bbox[3]
    clon, clat = (lo0 + lo1) / 2, (la0 + la1) / 2
    return 'steppe' if (48 <= clon <= 130 and 38 <= clat <= 56) else 'temperate'


def _hash01(*vals):
    """deterministic 0..1 from geographic cell identity (never from shot index or screen position)"""
    import zlib
    return zlib.crc32(':'.join(str(v) for v in vals).encode()) / 4294967295.0


def _cell_rng(kind, ix, iy):
    import zlib
    return np.random.default_rng(zlib.crc32(f'{kind}:{ix}:{iy}'.encode()))


def _geo_noise(lon, lat, scale_deg):
    """smooth value noise anchored to lon/lat: the same place gets the same value in every shot at the same zoom"""
    if scale_deg <= 0: return 0.5
    gx, gy = lon / scale_deg, lat / scale_deg
    ix, iy = math.floor(gx), math.floor(gy); fx, fy = gx - ix, gy - iy
    sx, sy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a = _hash01('nz', ix, iy); b = _hash01('nz', ix + 1, iy); c = _hash01('nz', ix, iy + 1); d = _hash01('nz', ix + 1, iy + 1)
    return a + (b - a) * sx + (c - a) * sy + (a - b - c + d) * sx * sy


_STEPS = (0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1.0, 2.0, 5.0)


def _quant_step(raw):
    """snap a spacing to a fixed geographic step, so shots at the same zoom share the exact same grid"""
    return raw  # gaya terkunci: densitas persis, tanpa snap grid (review Code 2026-12-19)


def _grid(v, Wd, Hd, sp_px):
    """geographic grid cells covering the view: [(x, y, lon, lat, ix, iy, step_lon, step_lat)] in render px.
    Cell centres sit on fixed lon/lat multiples, so a mountain/tree patch does not jump between shots."""
    lo0, la0, lo1, la1 = v.bbox[0], v.bbox[1], v.bbox[2], v.bbox[3]
    slon = _quant_step(sp_px / max(Wd, 1) * abs(lo1 - lo0))
    slat = _quant_step(sp_px / max(Hd, 1) * abs(la1 - la0))
    out = []
    for ix in range(math.floor(lo0 / slon), math.floor(lo1 / slon) + 1):
        lon = (ix + 0.5) * slon
        for iy in range(math.floor(la0 / slat), math.floor(la1 / slat) + 1):
            lat = (iy + 0.5) * slat
            try:
                px, py = v.proj(lon, lat)
                x = float(px) * Wd / v.elev.shape[1]; y = float(py) * Hd / v.elev.shape[0]
            except Exception:
                x = (lon - lo0) / (lo1 - lo0) * Wd; y = (la1 - lat) / (la1 - la0) * Hd
            if -sp_px <= x <= Wd + sp_px and -sp_px <= y <= Hd + sp_px:
                out.append((x, y, lon, lat, ix, iy, slon, slat))
    return out


def _blocked(avoid, pins, shape, ring):
    m = np.zeros(shape, bool)
    for b in avoid:
        m[max(0, int(b[1]) - 4):max(0, int(b[3]) + 4), max(0, int(b[0]) - 4):max(0, int(b[2]) + 4)] = True
    yy, xx = np.ogrid[:shape[0], :shape[1]]
    for px, py in pins:
        m |= ((xx - px) ** 2 + (yy - py) ** 2) <= ring ** 2
    return m


_SPRITE_POOLS = {}


def _sprite_pool(variants):
    """Pool SpriteStamp tingkat modul (opt-in sprite_stamp): sprite dipakai
    ulang antar shot dalam satu proses; ctx di stamp() membedakan k/alpha."""
    if variants not in _SPRITE_POOLS:
        from mapstyle.perf import SpriteStamp
        _SPRITE_POOLS[variants] = SpriteStamp(variants=variants)
    return _SPRITE_POOLS[variants]


def _kurva_sungai(pts, it=3):
    """Sungai kurva mulus TERKUNCI (Skipper 2026-12-22 21:52 "untuk
    river dibuat bukan poligon tajam tapi curve"): Chaikin pada
    centerline sumber sebelum digambar, jalur tidak dipindah dari
    data sumber. Semua level, termasuk ikon river di legend."""
    p = [tuple(map(float, q)) for q in pts]
    for _ in range(it):
        if len(p) < 3:
            break
        q = [p[0]]
        for a, b in zip(p, p[1:]):
            q.append((0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]))
            q.append((0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1]))
        q.append(p[-1]); p = q
    return p

def _sungai_cannae_micro(dr, pts, k):
    """Sungai gaya Cannae TERKUNCI khusus level micro (Skipper
    2026-12-22 16:05 memilih B sheet peta asli zoom sungai Cannae,
    zoom micro 30 km): lebar berlapis pale blue-grey + arsir tepi,
    jalur sungai dari data geojson engine. Lebar acuan frame 1920
    (58/52/44/30/12 px) diskalakan k=Wd/1280. KHUSUS micro:
    region/tactical/war/world memakai garis sungai lama."""
    if len(pts) < 2: return
    pts = _kurva_sungai(pts)   # curve mulus terkunci 2026-12-22 21:52
    for _w, _c in ((39, (92, 78, 58, 255)), (35, (196, 178, 140, 255)),
                   (29, (158, 176, 172, 255)), (20, (178, 194, 190, 255)),
                   (8, (200, 212, 206, 180))):
        dr.line(pts, fill=_c, width=max(1, int(round(_w * k))), joint='curve')
    _acc = 0.0
    for _p, _q in zip(pts, pts[1:]):
        _acc += math.hypot(_q[0] - _p[0], _q[1] - _p[1])
        if _acc < 17 * k: continue
        _acc = 0.0
        _vx, _vy = _q[0] - _p[0], _q[1] - _p[1]
        _L = max(math.hypot(_vx, _vy), 1e-9); _nx, _ny = -_vy / _L, _vx / _L
        for _side in (-1, 1):
            _x0, _y0 = _p[0] + _side * _nx * 16 * k, _p[1] + _side * _ny * 16 * k
            dr.line([(_x0, _y0), (_x0 + _side * _nx * 7 * k, _y0 + _side * _ny * 7 * k)],
                    fill=(110, 92, 66, 220), width=max(1, int(round(1.4 * k))))


def draw(L, v, level, seed, avoid, pins, land, style, data_dir, scale_ref=1280.0, keepout=None):
    lv = dict(LV.get(level, LV['region'])); opt = (style or {})
    _tactical_saja = opt.get('gunung_level') == 'tactical-saja' and level in ('region', 'tactical')   # riwayat 20:02; digantikan war-saja 20:31-20:36
    _war_saja = opt.get('gunung_level') == 'war-saja' and level in ('region', 'tactical', 'war', 'micro')   # Skipper 20:31 pohon+gunung tidak ditampilkan region+tactical namun data tetap, muncul war acuan lokasi region/tactical; 20:36 tactical 1000 kunci
    _ep2_gunung = _tactical_saja or (_war_saja and level in ('region', 'tactical', 'micro'))   # micro: gunung ditahan (terbuka, belum vonis Skipper)
    _rapat = opt.get('kerapatan_gunung') == 'rapat-ep2' and (level == 'region' or _ep2_gunung)
    _gunung = opt.get('gunung') == 'single-085-outline20' and (level == 'region' or _ep2_gunung)
    _layer = opt.get('gunung_layer') == 'atas-wash' and (level == 'region' or _ep2_gunung)   # ep2+ region TERKUNCI layering nomor 2 (Skipper 2026-12-21 19:35 "posisi gunung di region map ini sebagai layering mode", 19:40 atas contact-sheet-gunung-layering "2"): gunung layer terpisah di atas wash gradasi, di bawah sungai/label kota/banner/shield, keep-out kotak label negara/kota/banner/peristiwa; visual region terkunci final tetap, tactical/war/world/ep1 tidak diubah   # ep2+ region TERKUNCI (Skipper 2026-12-21 18:55 "No 2"): gunung single opsi 1 volume 0,85x outline -20% (landscape_sketch.peak_outline20/range_outline20), kerapatan rapat tetap; tactical/war/world/ep1 tidak diubah
    if _rapat:   # ep2+ region (Skipper 2026-12-21 18:23 "Pegununan dan gunung. Cek kerapatannya. Sekarang jedanya jarang jarang sekali"): model gunung versi sebelumnya tetap, ambang DEM diturunkan + grid dirapatkan supaya membentuk pegunungan seperti reference, bukan glyph jarang; tactical/war/ep1 tidak diubah
        lv.update(peak=1000, sp=22, g=10)
    Wd, Hd = L.size
    k = Wd / scale_ref                                   # glyph scale vs a 1280-px-wide frame
    el = cv2.resize(v.elev, (Wd, Hd), interpolation=cv2.INTER_LINEAR)
    lnd = cv2.resize(land.astype(np.uint8), (Wd, Hd), interpolation=cv2.INTER_NEAREST) > 0 if land is not None else el > 0
    # Geographic anchoring (2026-12-18): no per-shot seed, no screen-space grid/noise, no per-frame
    # percentile/gain. Same zoom -> same cells, same jitter, same forest; `seed` kept only for API compat.
    blk = _blocked(avoid, pins, (Hd, Wd), 30 * k)
    blk_m = _blocked(list(avoid) + list(keepout or []), pins, (Hd, Wd), 30 * k) if _layer else blk   # keep-out gunung saja: sungai tidak ikut terpotong kotak label
    es = cv2.GaussianBlur(el, (0, 0), 2.0 * k)   # smooth only for classification; thresholds are absolute metres
    gy, gx = np.gradient(cv2.GaussianBlur(el, (0, 0), 3.0 * k))
    clat = (v.bbox[1] + v.bbox[3]) / 2
    mpp = max((v.bbox[2] - v.bbox[0]) * 111320.0 * math.cos(math.radians(clat)) / Wd, 1.0)
    slope = np.hypot(gx, gy) / mpp                       # rise/run, absolute
    lay = Image.new('RGBA', (Wd, Hd), (0, 0, 0, 0)); dr = ImageDraw.Draw(lay)
    sk = opt.get('glyphs', 'sketch') == 'sketch'   # LOCKED by Skipper 2026-12-18: sketch is the default glyph set
    if sk:
        import landscape_sketch as SK
    stamp = None
    if sk and opt.get('sprite_stamp'):   # bekal perf tahap 4 (opt-in): glyph sprite pool, jalur lama tetap bawaan
        stamp = _sprite_pool(int(opt.get('sprite_variants', 8)))   # pool modul: dipakai ulang antar shot
    log = dict(peaks=0, hills=0, trees=0, grass=0, river_px=0, in_avoid_px=0)
    sp = int(lv['sp'] * k); g = lv['g'] * k
    am = int(255 * lv['a_m'])   # fixed gain per level (LV), never normalised from this frame
    # ---- mountains and hills: geographic grid, accepted by absolute elevation
    for x0, y0, lon, lat, ix, iy, _slon, _slat in _grid(v, Wd, Hd, sp):
        rng = _cell_rng('peak', ix, iy)
        x = x0 + rng.uniform(-0.35, 0.35) * sp; y = y0 + rng.uniform(-0.35, 0.35) * sp
        xi, yi = int(min(max(x, 0), Wd - 1)), int(min(max(y, 0), Hd - 1))
        if not lnd[yi, xi] or blk_m[yi, xi]: continue
        e = es[yi, xi]
        if e >= lv['peak'] and slope[yi, xi] > (0.010 if _rapat else 0.008) and (slope[yi, xi] > 0.02 or _hash01('peakacc', ix, iy) < (0.60 if _rapat else 0.4)):
            s_ = g * (0.9 + 0.5 * min((e - lv['peak']) / 2200.0, 1.0)) * (0.85 + 0.3 * _hash01('peaksz', ix, iy))
            if blk_m[max(0, int(y - s_)):int(y + 2), max(0, int(x - s_)):int(x + s_)].any(): continue
            if sk:
                _is_range = (e > lv['peak'] + (500 if _rapat else 1500) and _hash01('range', ix, iy) < (0.45 if _rapat else 0.35))
                _gs = s_ * 1.15 * (0.85 if _gunung else 1.0)   # volume gunung terkunci 0,85x region ep2+
                if stamp is not None:
                    _rng_kind = 'range' if _is_range else 'peak'
                    _fn_name = (_rng_kind + '_outline20') if _gunung else (_rng_kind + ('_' if _is_range else ''))
                    _var = int(_hash01('sprite', ix, iy) * stamp.variants)
                    stamp.stamp(lay, _fn_name, x, y, _gs, _var,
                                lambda d_, cx, cy, ss, _k=_rng_kind, _f=_fn_name, _v=_var: getattr(SK, _f)(d_, cx, cy, ss, _cell_rng('sprite-' + _k, _v, int(ss)), 0.85 * k, am), ctx=(round(k, 4), am, _gunung))
                else:
                    _fn = (SK.range_outline20 if _is_range else SK.peak_outline20) if _gunung else (SK.range_ if _is_range else SK.peak)
                    _fn(dr, x, y, _gs, rng, 0.85 * k, am)
                log['peaks'] += 1; continue
            dr.polygon([(x - s_, y), (x, y - s_ * 1.15), (x + s_, y)], outline=INK + (am,), fill=(214, 198, 168, int(am * 0.55)))
            dr.polygon([(x, y - s_ * 1.15), (x + s_, y), (x + s_ * 0.15, y)], fill=INK_L + (int(am * 0.8),))
            if e > lv['peak'] + 1200: dr.polygon([(x - s_ * 0.28, y - s_ * 0.72), (x, y - s_ * 1.15), (x + s_ * 0.28, y - s_ * 0.72), (x, y - s_ * 0.62)], fill=(246, 242, 232, int(am * 0.95)))
            log['peaks'] += 1
        elif e >= lv['hill'] and slope[yi, xi] > 0.004 and _hash01('hillacc', ix, iy) < 0.55:
            if sk: continue   # sketch style = mountains + forest only
            s_ = g * 0.75 * (0.85 + 0.3 * _hash01('hillsz', ix, iy))
            if blk[max(0, int(y - s_ * 0.6)):int(y + 2), max(0, int(x - s_)):int(x + s_)].any(): continue
            dr.arc([x - s_, y - s_ * 0.9, x + s_, y + s_ * 0.9], 200, 340, fill=INK + (int(am * 0.8),), width=max(1, int(1.4 * k)))
            log['hills'] += 1
    # ---- trees (temperate) / grass (steppe): geographic noise picks patches; never on mountains, sea or blocked zones
    bio = biome(v); arid = arid_at(v, None, None, Wd, Hd)
    tsp = int(((80 if level == 'war' else 43) if sk else lv['tsp']) * k)
    if level == 'war':   # Skipper 2026-12-19: pohon HANYA di war; region + tactical gunung saja, tanpa pohon/rumput
        for x0, y0, lon, lat, ix, iy, slon, _slat in _grid(v, Wd, Hd, tsp):
            rng = _cell_rng('tree', ix, iy)
            x = x0 + rng.uniform(-0.4, 0.4) * tsp; y = y0 + rng.uniform(-0.4, 0.4) * tsp
            xi, yi = int(min(max(x, 0), Wd - 1)), int(min(max(y, 0), Hd - 1))
            if not lnd[yi, xi] or blk[yi, xi] or es[yi, xi] > lv['peak'] or es[yi, xi] < 5 or (arid[yi, xi] and bio != 'steppe'): continue
            nz = _geo_noise(lon, lat, slon * 4.0)
            if opt.get('pohon') == 'miniatur-olive-pudar':   # ep2+ terkunci: pohon miniatur olive pudar, rumput stepa dibuang di sumber (Skipper 17:16 "sampah rumput rumput steppa")
                if nz < 0.58 or slope[yi, xi] > 0.03: continue
                r = 5.0 * k
                if blk[max(0, int(y - 2 * r)):int(y + r), max(0, int(x - 2 * r)):int(x + 2 * r)].any(): continue
                _miniature_tree(dr, x, y, 1.15 * k * rng.uniform(0.8, 1.25))   # skala panel uji 960px, jitter sel geografis
                log['trees'] += 1; continue
            if bio == 'steppe':
                if sk or nz < 0.40 or slope[yi, xi] > 0.03: continue
                a = int(255 * lv['a_g']); n = int(rng.integers(2, 4))
                for j in range(n):
                    gx0 = x + (j - n / 2) * 4 * k; h = rng.uniform(5, 8) * k
                    dr.line([(gx0, y), (gx0 - 1.5 * k, y - h)], fill=GRASS + (a,), width=max(1, int(1.2 * k)))
                    dr.line([(gx0, y), (gx0 + 1.5 * k, y - h * 0.9)], fill=GRASS + (a,), width=max(1, int(1.2 * k)))
                log['grass'] += 1
            else:
                if nz < ((0.58 if level == 'war' else 0.44) if sk else 0.52) or slope[yi, xi] > 0.03: continue
                a = int(255 * lv['a_t']); r = 5.0 * k
                if blk[max(0, int(y - 2 * r)):int(y + r), max(0, int(x - 2 * r)):int(x + 2 * r)].any(): continue
                if sk:   # locked patch size/opacity/kind rule; rng is the geographic cell's, so the patch is identical shot to shot
                    _kind = 'conifer' if es[yi, xi] > 500 else ('conifer' if _hash01('treekind', ix, iy) < 0.4 else 'broadleaf')
                    if stamp is not None:
                        _var = int(_hash01('sprite', ix, iy) * stamp.variants)
                        stamp.stamp(lay, 'forest-' + _kind, x, y, 26.4 * k, _var,
                                    lambda d_, cx, cy, ss, _kd=_kind, _v=_var: SK.forest(d_, cx, cy, ss, ss * 18 / 26.4, _cell_rng('sprite-forest', _v, int(ss)), 1.5 * k, 235, _kd, size=4.32 * k, line_a=0.6), ctx=(round(k, 4),))
                    else:
                        SK.forest(dr, x, y, 26.4 * k, 18 * k, rng, 1.5 * k, 235, _kind, size=4.32 * k, line_a=0.6)
                    log['trees'] += 1; continue
                n = int(rng.integers(3, 6))
                for j in range(n):
                    cx = x + rng.uniform(-1.8, 1.8) * r; cy = y + rng.uniform(-0.9, 0.9) * r; q = r * 0.62
                    dr.line([(cx, cy + q * 0.9), (cx, cy + q * 1.7)], fill=TREE_D + (a,), width=max(1, int(1.2 * k)))
                    dr.ellipse([cx - q, cy - q, cx + q, cy + q], fill=TREE + (int(a * 0.85),), outline=TREE_D + (a,))
                log['trees'] += 1
    # ---- war only: story terrain readable (Marque marsh, Gaillard cliff). Absolute thresholds, fixed gain:
    # marsh = low flat ground (<=50 m, slope <=0.012) with a visible wash + bold reeds, not a per-frame percentile.
    if level == 'war' and sk:
        hs = int(9 * k); ms = int(26 * k)
        for x0, y0, lon, lat, ix, iy, _slon, _slat in _grid(v, Wd, Hd, hs):
            rng = _cell_rng('cliff', ix, iy)
            x = x0 + rng.uniform(-0.4, 0.4) * hs; y = y0 + rng.uniform(-0.4, 0.4) * hs
            xi, yi = int(min(max(x, 0), Wd - 1)), int(min(max(y, 0), Hd - 1))
            if not lnd[yi, xi] or blk[yi, xi] or slope[yi, xi] < 0.16: continue
            n_ = math.hypot(gx[yi, xi], gy[yi, xi]) or 1.0
            SK.hachure(dr, x, y, gx[yi, xi] / n_, gy[yi, xi] / n_, rng.uniform(5.0, 8.0) * k, k, int(170 * (0.7 + 0.3 * _hash01('cliffa', ix, iy))))
            log['cliff'] = log.get('cliff', 0) + 1
        for x0, y0, lon, lat, ix, iy, _slon, _slat in _grid(v, Wd, Hd, ms):
            rng = _cell_rng('marsh', ix, iy)
            x = x0 + rng.uniform(-0.4, 0.4) * ms; y = y0 + rng.uniform(-0.4, 0.4) * ms
            xi, yi = int(min(max(x, 0), Wd - 1)), int(min(max(y, 0), Hd - 1))
            if not lnd[yi, xi] or blk[yi, xi] or es[yi, xi] > 45 or es[yi, xi] < 2 or slope[yi, xi] > 0.012 or _hash01('marshacc', ix, iy) > 0.75: continue
            if blk[max(0, int(y - 8 * k)):int(y + 8 * k), max(0, int(x - 14 * k)):int(x + 14 * k)].any(): continue
            dr.ellipse([x - 11 * k, y - 4 * k, x + 11 * k, y + 5 * k], fill=(92, 128, 112, 60))   # marsh wash: readable at a glance, still under troops/labels (blocked zones cut it)
            SK.reeds(dr, x, y, 7.5 * k, rng, k, 235)
            log['marsh'] = log.get('marsh', 0) + 1
    # ---- rivers: bolder line, only region/tactical/war, cut where blocked
    try:
        if opt.get('sungai_route') == 'utuh-km-ep2':
            # River route DIPERBAIKI ep2+ semua wilayah region (Skipper 2026-12-21 19:51 "Perbaiki. Ini nanti utnyk semua wilayah kan? Ga cuma france dan byzantoum?"): seleksi per sungai utuh ambang km busur river_route (region >= 120 km), semua potongan nama lolos digambar tidak terpotong tengah darat, sungai cerita opt['sungai_cerita'] eksplisit walau di bawah ambang; seleksi sama dengan label Nama R. Tanpa konfigurasi jalur lama persis di bawah.
            from mapstyle.river_route import pilih_sungai as _pilih
            _sel = _pilih(v.bbox, data_dir, level=level,
                          sungai_cerita=opt.get('sungai_cerita') or ())
            log['river_route'] = 'utuh-km-ep2'
            log['rivers'] = [r['teks'] for r in _sel]
            for r_ in _sel:
                for cs in r_['potongan']:
                    c = np.array(cs); x, y = v.proj(c[:, 0], c[:, 1])
                    pts = [(float(a) * Wd / v.elev.shape[1], float(b) * Hd / v.elev.shape[0]) for a, b in zip(x, y)]
                    if len(pts) < 2: continue
                    if level == 'micro' and str(opt.get('sungai_micro') or '').startswith('cannae'):
                        _sungai_cannae_micro(dr, pts, k); log['sungai_micro'] = 'cannae-khusus-micro'
                    else:
                        dr.line(_kurva_sungai(pts), fill=RIVER_D + (int(255 * 0.55),), width=max(2, int(lv['riv'] * k) + 1), joint='curve')
                        dr.line(_kurva_sungai(pts), fill=RIVER + (int(255 * 0.85),), width=max(1, int(lv['riv'] * k)), joint='curve')
        else:
            from shapely.geometry import box
            bb = box(*v.bbox); mn = {'region': 3.0, 'tactical': 0.9, 'war': 0.3, 'micro': 0.05}.get(level, 1.0)
            for g_ in _rivers(data_dir):
                gi = g_.intersection(bb)
                for ls in (gi.geoms if hasattr(gi, 'geoms') else [gi]):
                    if ls.is_empty or ls.geom_type != 'LineString' or ls.length < mn: continue
                    c = np.array(ls.coords); x, y = v.proj(c[:, 0], c[:, 1])
                    pts = [(float(a) * Wd / v.elev.shape[1], float(b) * Hd / v.elev.shape[0]) for a, b in zip(x, y)]
                    if level == 'micro' and str(opt.get('sungai_micro') or '').startswith('cannae'):
                        _sungai_cannae_micro(dr, pts, k); log['sungai_micro'] = 'cannae-khusus-micro'
                    else:
                        dr.line(_kurva_sungai(pts), fill=RIVER_D + (int(255 * 0.55),), width=max(2, int(lv['riv'] * k) + 1), joint='curve')
                        dr.line(_kurva_sungai(pts), fill=RIVER + (int(255 * 0.85),), width=max(1, int(lv['riv'] * k)), joint='curve')
    except Exception as ex:   # missing river file must not stop a render
        log['river_error'] = str(ex)[:80]
    a = np.asarray(lay)[..., 3] > 0
    # rivers never over sea; remove glyph pixels on sea or in blocked zones (hard guarantee)
    bad = a & (blk | ~lnd)
    arr = np.asarray(lay).copy(); arr[bad, 3] = 0; lay = Image.fromarray(arr)
    log['removed_px'] = int(bad.sum())   # glyph pixels cut for sea / story zones
    log['in_avoid_px'] = int(((np.asarray(lay)[..., 3] > 0) & blk).sum())   # must be 0 (gate)
    log['river_px'] = int((np.asarray(lay)[..., 2] > 140).sum() // 8)
    out = L.convert('RGBA').copy()
    if _layer:   # layering mode: gunung layer sendiri di atas wash (L sudah finish/wash), sungai di atas gunung, label/kota/banner/shield digambar pemanggil sesudahnya di atas semua
        arr = np.asarray(lay).copy()
        river_m = (arr[..., 2].astype(int) > arr[..., 0].astype(int) + (5 if level == 'micro' else 25)) & (arr[..., 3] > 0)   # micro sungai Cannae pale blue-grey (B-R kecil) tetap terdeteksi sungai di layer; level lain ambang lama
        mount_arr = arr.copy(); mount_arr[river_m] = 0
        mount_arr[blk_m & ~blk] = 0   # piksel gunung di kotak keep-out label/kota dibuang, sungai tetap
        river_arr = np.zeros_like(arr); river_arr[river_m] = arr[river_m]
        _gunung_tampil = not ((_tactical_saja and level == 'region') or (_war_saja and level in ('region', 'tactical', 'micro')))   # data peaks tetap dihitung/log, glyph hanya war pada war-saja
        if _gunung_tampil:
            out.alpha_composite(Image.fromarray(mount_arr))
        # warna sungai region direndahkan sedikit agar tidak terlalu highlight (Skipper 20:02): alpha + desaturasi ke parchment, tactical normal
        _redup = float(opt.get('sungai_region_redup') or 0) if level == 'region' else 0
        if _redup:
            _ra = river_arr.astype(np.float32)
            _grey = _ra[..., :3].mean(axis=2, keepdims=True)
            _ra[..., :3] = _ra[..., :3] * _redup + _grey * (1 - _redup)
            _ra[..., 3] *= _redup
            river_arr = np.clip(_ra, 0, 255).astype(np.uint8)
            log['sungai_region_redup'] = _redup
        out.alpha_composite(Image.fromarray(river_arr))
        log['gunung_layer'] = 'atas-wash'; log['keepout_boxes'] = len(keepout or [])
        log['gunung_data_peaks'] = log.get('peaks', 0); log['gunung_tampil'] = _gunung_tampil
    else:
        out.alpha_composite(lay)
    return out, log
