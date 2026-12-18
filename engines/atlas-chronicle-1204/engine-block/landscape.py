"""Landscape layer (Skipper 2026-12-18): mountain/hill glyphs from the absolute DEM, unnamed illustrative tree clumps,
steppe grass, bolder rivers. A SEPARATE layer drawn after RR['finish'] (before names), enabled per block by style.landscape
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

# per level: (peak_m, hill_m, glyph px at 1280 wide, spacing px, alpha mountains, alpha trees, alpha grass, river px, tree spacing)
LV = {
    'region':   dict(peak=1600, hill=700, g=11, sp=34, a_m=0.62, a_t=0.50, a_g=0.42, riv=2.6, tsp=30),
    'tactical': dict(peak=1100, hill=450, g=14, sp=40, a_m=0.62, a_t=0.36, a_g=0.40, riv=3.4, tsp=48),
    'war':      dict(peak=700,  hill=300, g=16, sp=48, a_m=0.42, a_t=0.34, a_g=0.28, riv=3.0, tsp=44),   # war: calm background, story elements stay clearest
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


def _blocked(avoid, pins, shape, ring):
    m = np.zeros(shape, bool)
    for b in avoid:
        m[max(0, int(b[1]) - 4):max(0, int(b[3]) + 4), max(0, int(b[0]) - 4):max(0, int(b[2]) + 4)] = True
    yy, xx = np.ogrid[:shape[0], :shape[1]]
    for px, py in pins:
        m |= ((xx - px) ** 2 + (yy - py) ** 2) <= ring ** 2
    return m


def draw(L, v, level, seed, avoid, pins, land, style, data_dir, scale_ref=1280.0):
    lv = LV.get(level, LV['region']); opt = (style or {})
    if level == 'region':   # Skipper 2026-12-18: zoom region = no landscape (tactical + war only)
        return L.convert('RGBA').copy(), dict(peaks=0, hills=0, trees=0, grass=0, river_px=0, in_avoid_px=0, removed_px=0, skipped='region')
    Wd, Hd = L.size
    k = Wd / scale_ref                                   # glyph scale vs a 1280-px-wide frame
    el = cv2.resize(v.elev, (Wd, Hd), interpolation=cv2.INTER_LINEAR)
    lnd = cv2.resize(land.astype(np.uint8), (Wd, Hd), interpolation=cv2.INTER_NEAREST) > 0 if land is not None else el > 0
    import zlib
    rng = np.random.default_rng(seed if isinstance(seed, int) else zlib.crc32(str(seed).encode()))
    blk = _blocked(avoid, pins, (Hd, Wd), 30 * k)
    # SMOOTH elevation only for classification (no per-frame normalisation)
    es = cv2.GaussianBlur(el, (0, 0), 2.0 * k)
    gy, gx = np.gradient(cv2.GaussianBlur(el, (0, 0), 3.0 * k))
    clat = (v.bbox[1] + v.bbox[3]) / 2
    mpp = max((v.bbox[2] - v.bbox[0]) * 111320.0 * math.cos(math.radians(clat)) / Wd, 1.0)   # ground metres per render px (View.mpp is per tile px, not usable here)
    slope = np.hypot(gx, gy) / mpp                       # rise/run
    lay = Image.new('RGBA', (Wd, Hd), (0, 0, 0, 0)); dr = ImageDraw.Draw(lay)
    sk = opt.get('glyphs', 'sketch') == 'sketch'   # LOCKED by Skipper 2026-12-18 (mountains + forest, sketch style): the default when landscape is on; glyphs='classic' only for the old set   # hand-inked glyph set (landscape_sketch.py)
    if sk:
        import landscape_sketch as SK
    log = dict(peaks=0, hills=0, trees=0, grass=0, river_px=0, in_avoid_px=0)
    sp = int(lv['sp'] * k); g = lv['g'] * k
    am = int(255 * lv['a_m'])
    # ---- mountains and hills: jittered grid, accepted by absolute elevation
    for y0 in range(int(sp * 0.5), Hd - 4, sp):
        for x0 in range(int(sp * 0.5), Wd - 4, sp):
            x = x0 + rng.uniform(-0.35, 0.35) * sp; y = y0 + rng.uniform(-0.35, 0.35) * sp
            xi, yi = int(min(max(x, 0), Wd - 1)), int(min(max(y, 0), Hd - 1))
            if not lnd[yi, xi] or blk[yi, xi]: continue
            e = es[yi, xi]
            if e >= lv['peak'] and slope[yi, xi] > 0.008 and (slope[yi, xi] > 0.02 or rng.random() < 0.4):
                s = g * (0.9 + 0.5 * min((e - lv['peak']) / 2200.0, 1.0)) * rng.uniform(0.85, 1.15)
                if blk[max(0, int(y - s)):int(y + 2), max(0, int(x - s)):int(x + s)].any(): continue
                if sk:
                    (SK.range_ if (e > lv['peak'] + 1500 and rng.random() < 0.35) else SK.peak)(dr, x, y, s * 1.15, rng, 0.85 * k, am)
                    log['peaks'] += 1; continue
                # peak: ink outline triangle, shaded right face
                dr.polygon([(x - s, y), (x, y - s * 1.15), (x + s, y)], outline=INK + (am,), fill=(214, 198, 168, int(am * 0.55)))
                dr.polygon([(x, y - s * 1.15), (x + s, y), (x + s * 0.15, y)], fill=INK_L + (int(am * 0.8),))
                if e > lv['peak'] + 1200: dr.polygon([(x - s * 0.28, y - s * 0.72), (x, y - s * 1.15), (x + s * 0.28, y - s * 0.72), (x, y - s * 0.62)], fill=(246, 242, 232, int(am * 0.95)))
                log['peaks'] += 1
            elif e >= lv['hill'] and slope[yi, xi] > 0.004 and rng.random() < 0.55:
                s = g * 0.75 * rng.uniform(0.85, 1.15)
                if blk[max(0, int(y - s * 0.6)):int(y + 2), max(0, int(x - s)):int(x + s)].any(): continue
                if sk:   # Skipper 2026-12-18: sketch style = mountains + forest only; the old inverted-bowl hill glyph is dropped
                    continue
                else:
                    dr.arc([x - s, y - s * 0.9, x + s, y + s * 0.9], 200, 340, fill=INK + (int(am * 0.8),), width=max(1, int(1.4 * k)))
                log['hills'] += 1
    # ---- trees (temperate) / grass (steppe): low-frequency noise picks clumps; never on mountains, sea or blocked zones
    nz = cv2.resize(rng.random((max(3, Hd // 90), max(3, Wd // 90))).astype(np.float32), (Wd, Hd), interpolation=cv2.INTER_CUBIC)
    bio = biome(v); arid = arid_at(v, None, None, Wd, Hd)
    tsp = int(((80 if level == 'war' else 43) if sk else lv['tsp']) * k)   # sketch forests (trees +20% 2026-12-18; patch + grid scaled with them so coverage and trees per patch stay): one patch grid on every level (consistent look, Skipper 2026-12-18)
    for y0 in range(int(tsp * 0.5), Hd - 4, tsp):
        for x0 in range(int(tsp * 0.5), Wd - 4, tsp):
            x = x0 + rng.uniform(-0.4, 0.4) * tsp; y = y0 + rng.uniform(-0.4, 0.4) * tsp
            xi, yi = int(min(max(x, 0), Wd - 1)), int(min(max(y, 0), Hd - 1))
            if not lnd[yi, xi] or blk[yi, xi] or es[yi, xi] > lv['peak'] or es[yi, xi] < 5 or (arid[yi, xi] and bio != 'steppe'): continue
            if bio == 'steppe':
                if sk or nz[yi, xi] < 0.40 or slope[yi, xi] > 0.03: continue   # sketch style: old steppe grass tufts dropped too
                a = int(255 * lv['a_g']); n = rng.integers(2, 4)
                for j in range(n):   # short grass tufts
                    gx0 = x + (j - n / 2) * 4 * k; h = rng.uniform(5, 8) * k
                    dr.line([(gx0, y), (gx0 - 1.5 * k, y - h)], fill=GRASS + (a,), width=max(1, int(1.2 * k)))
                    dr.line([(gx0, y), (gx0 + 1.5 * k, y - h * 0.9)], fill=GRASS + (a,), width=max(1, int(1.2 * k)))
                log['grass'] += 1
            else:
                if nz[yi, xi] < ((0.58 if level == 'war' else 0.44) if sk else 0.52) or slope[yi, xi] > 0.03: continue
                a = int(255 * lv['a_t']); n = int(rng.integers(3, 6)); r = 5.0 * k
                if blk[max(0, int(y - 2 * r)):int(y + r), max(0, int(x - 2 * r)):int(x + 2 * r)].any(): continue
                if sk:   # same patch size, same opacity, same conifer/broadleaf rule on region, tactical and war: no per-level or per-latitude style change
                    _kind = 'conifer' if es[yi, xi] > 500 else ('conifer' if rng.random() < 0.4 else 'broadleaf')
                    SK.forest(dr, x, y, 26.4 * k, 18 * k, rng, 1.5 * k, 235, _kind, size=4.32 * k, line_a=0.6)   # outline thickened (Skipper 2026-12-18): ~2 px pen at 0.6 alpha (0.9 buried the green fill); pen width is independent of the tree size; log['trees'] += 1; continue
                for j in range(n):   # unnamed clump: small ink-outlined round crown on a short trunk
                    cx = x + rng.uniform(-1.8, 1.8) * r; cy = y + rng.uniform(-0.9, 0.9) * r; q = r * 0.62
                    dr.line([(cx, cy + q * 0.9), (cx, cy + q * 1.7)], fill=TREE_D + (a,), width=max(1, int(1.2 * k)))
                    dr.ellipse([cx - q, cy - q, cx + q, cy + q], fill=TREE + (int(a * 0.85),), outline=TREE_D + (a,))
                log['trees'] += 1
    # ---- war level only: story terrain readable on a calm background (Marque marsh, Gaillard cliff): steep slope -> downhill hachures, low flat ground -> reed tufts
    if level == 'war' and sk:
        lo = float(np.percentile(es[lnd], 14)) if lnd.any() else 0.0
        hs = int(9 * k); ms = int(26 * k)
        for y0 in range(hs, Hd - hs, hs):
            for x0 in range(hs, Wd - hs, hs):
                x = x0 + rng.uniform(-0.4, 0.4) * hs; y = y0 + rng.uniform(-0.4, 0.4) * hs
                xi, yi = int(min(max(x, 0), Wd - 1)), int(min(max(y, 0), Hd - 1))
                if not lnd[yi, xi] or blk[yi, xi] or slope[yi, xi] < 0.16: continue
                n_ = math.hypot(gx[yi, xi], gy[yi, xi]) or 1.0
                SK.hachure(dr, x, y, gx[yi, xi] / n_, gy[yi, xi] / n_, rng.uniform(5.0, 8.0) * k, k, int(150 * rng.uniform(0.7, 1.0))); log['cliff'] = log.get('cliff', 0) + 1
        for y0 in range(ms, Hd - ms, ms):
            for x0 in range(ms, Wd - ms, ms):
                x = x0 + rng.uniform(-0.4, 0.4) * ms; y = y0 + rng.uniform(-0.4, 0.4) * ms
                xi, yi = int(min(max(x, 0), Wd - 1)), int(min(max(y, 0), Hd - 1))
                if not lnd[yi, xi] or blk[yi, xi] or es[yi, xi] > lo + 6 or slope[yi, xi] > 0.003 or rng.random() > 0.55: continue
                SK.reeds(dr, x, y, 5.0 * k, rng, k, 170); log['marsh'] = log.get('marsh', 0) + 1
    # ---- rivers: bolder line, only region/tactical/war, cut where blocked
    try:
        from shapely.geometry import box
        bb = box(*v.bbox); mn = {'region': 3.0, 'tactical': 0.9, 'war': 0.3}.get(level, 1.0)
        for g_ in _rivers(data_dir):
            gi = g_.intersection(bb)
            for ls in (gi.geoms if hasattr(gi, 'geoms') else [gi]):
                if ls.is_empty or ls.geom_type != 'LineString' or ls.length < mn: continue
                c = np.array(ls.coords); x, y = v.proj(c[:, 0], c[:, 1])
                pts = [(float(a) * Wd / v.elev.shape[1], float(b) * Hd / v.elev.shape[0]) for a, b in zip(x, y)]
                dr.line(pts, fill=RIVER_D + (int(255 * 0.55),), width=max(2, int(lv['riv'] * k) + 1), joint='curve')
                dr.line(pts, fill=RIVER + (int(255 * 0.85),), width=max(1, int(lv['riv'] * k)), joint='curve')
    except Exception as ex:   # missing river file must not stop a render
        log['river_error'] = str(ex)[:80]
    a = np.asarray(lay)[..., 3] > 0
    # rivers never over sea; remove glyph pixels on sea or in blocked zones (hard guarantee)
    bad = a & (blk | ~lnd)
    arr = np.asarray(lay).copy(); arr[bad, 3] = 0; lay = Image.fromarray(arr)
    log['removed_px'] = int(bad.sum())   # glyph pixels cut for sea / story zones
    log['in_avoid_px'] = int(((np.asarray(lay)[..., 3] > 0) & blk).sum())   # must be 0 (gate)
    log['river_px'] = int((np.asarray(lay)[..., 2] > 140).sum() // 8)
    out = L.convert('RGBA').copy(); out.alpha_composite(lay)
    return out, log
