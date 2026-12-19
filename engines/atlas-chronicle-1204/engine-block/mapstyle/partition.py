"""Tidy polity washes + borders (Ridho 2026-12-16: region borders/colouring 'belum rapi dan bertumpuk').
Cliopatria polities overlap (a county sits inside its overlord's polygon, partial overlaps between neighbours), so washes multiply into dark patches and
shared edges are drawn twice with different dash phase. Two fixes, both applied AFTER build_washes and BEFORE drawing (data stays swappable):
  tidy_washes: disjoint partition, smaller polity wins its area (the overlord keeps only what no vassal covers)
  edge_lines : every border segment drawn ONCE (active polities first, so a shared edge with an active polity is the solid one)."""
import numpy as np
from shapely.ops import unary_union
from shapely.geometry import LineString, MultiLineString

def tidy_washes(wash, min_area=1e-4, smooth=0.0):
    occ = None; out = []
    if smooth:   # round square corners: closing then opening with a disc of `smooth` degrees (cosmetic)
        wash = [{**w, 'geom': (w['geom'].buffer(smooth, 8).buffer(-2 * smooth, 8).buffer(smooth, 8) if w['geom'].buffer(smooth, 8).buffer(-2 * smooth, 8).area > 0.5 * w['geom'].area else w['geom'])} for w in wash]
    for w in sorted(wash, key=lambda w: w['geom'].area):
        g = w['geom'] if occ is None else w['geom'].difference(occ)
        occ = w['geom'] if occ is None else occ.union(w['geom'])
        if g.is_empty or g.area < min_area: continue
        out.append({**w, 'geom': g})
    return out

def _lines(g):
    if g.is_empty: return []
    if g.geom_type == 'LineString': return [g]
    return [l for p in getattr(g, 'geoms', []) for l in _lines(p)]

def edge_lines(v, wash, active, tol=2e-3, smooth=True):
    """-> (active_lines, inactive_lines): lists of (N,2) px arrays, each geographic edge once."""
    from engine import chaikin
    drawn = None; res = {True: [], False: []}
    for w in sorted(wash, key=lambda w: (w['name'] not in active, -w['geom'].area)):
        b = w['geom'].boundary
        new = b if drawn is None else b.difference(drawn)
        drawn = b.buffer(tol) if drawn is None else drawn.union(b.buffer(tol))
        for ln in _lines(new):
            if ln.length < 0.01: continue
            c = np.array(ln.coords); x, y = v.proj(c[:, 0], c[:, 1]); pts = np.stack([x, y], 1)
            if smooth and len(pts) > 3 and np.hypot(*np.diff(pts, axis=0).T).mean() > 4: pts = chaikin(pts, 2)
            res[w['name'] in active].append((w, pts))
    return res[True], res[False]

# ---- background realms: coloured, but never in an event party's hue (Ridho 2026-12-16: "wilayah lain juga diwarnai ... opacity lebih rendah, warna berbeda dari event")
BG_FIXED = {'Holy Roman Empire': (176, 138, 72)}
BG_PALETTE = [(110, 140, 70), (160, 100, 140), (190, 150, 70), (80, 150, 90), (180, 110, 80), (140, 120, 90), (130, 130, 60), (150, 90, 110)]
NOT_VASSAL = {'Kingdom of Arles'}   # Cliopatria lists Arles under France; historically imperial (HRE) -> treated as a background realm
def recolor_background(wash, active, min_dist=60, fixed=None, palette=None, not_vassal=None):
    """One colour per entity, every shot/block (review Code sheet v2 G4, 2026-12-19):
    a background realm KEEPS its own palette colour (info.pal) at lower density;
    density, not hue, separates it from the event realms. The old rotation through
    BG_PALETTE by sorted-lord order repainted England/Western Xia/Great Jin/Rum a
    different colour whenever the visible lord set or the active set changed.
    Only a real collision (own colour within min_dist RGB of an event colour) is
    repainted, deterministically by lord name, so the substitute is stable too.
    Vassals of an event party keep the lord's colour family (vassal_event)."""
    fixed = fixed or BG_FIXED; palette = palette or BG_PALETTE; not_vassal = NOT_VASSAL if not_vassal is None else not_vassal
    act_cols = [tuple(w['color']) for w in wash if w['name'] in active]
    event_lords = {w['lord'] for w in wash if w['name'] in active}
    dist = lambda a, b: sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5
    import zlib
    by_lord = {}
    for w in sorted(wash, key=lambda w: w['lord']):
        if w['name'] in active: continue
        if w['lord'] in event_lords and w['name'] not in not_vassal and w['name'] not in fixed: w['vassal_event'] = True; continue
        if w['name'] in fixed: w['color'] = fixed[w['name']]; continue
        if all(dist(tuple(w['color']), a) >= min_dist for a in act_cols): continue   # own entity colour, no collision
        if w['lord'] not in by_lord:
            start = zlib.crc32(w['lord'].lower().encode('utf8')) % len(palette)
            by_lord[w['lord']] = next((palette[(start + i) % len(palette)] for i in range(len(palette))
                                       if all(dist(palette[(start + i) % len(palette)], a) >= min_dist for a in act_cols)),
                                      tuple(w['color']))
        w['color'] = by_lord[w['lord']]
    return wash

def geom_minus_boxes(v, geom, boxes, pad=0):
    """polity geometry minus pixel boxes (event tag / shield zones): label_fit on the result puts the label at the roomiest free spot."""
    from shapely.geometry import Polygon
    g = geom
    for b in boxes:
        pts = [(b[0] - pad, b[1] - pad), (b[2] + pad, b[1] - pad), (b[2] + pad, b[3] + pad), (b[0] - pad, b[3] + pad)]
        ll = [tuple(float(np.ravel(a)[0]) for a in v.unproj(np.array([x], float), np.array([y], float))) for x, y in pts]
        g = g.difference(Polygon(ll))
        if g.is_empty: return geom
    return g

def geom_inside_box(v, geom, box_px):
    """polity geometry restricted to the centre window of the (panned) canvas: a baked label must lie fully in view at the shot's centre camera, so it is never cut by the frame edge."""
    from shapely.geometry import Polygon
    b = box_px; pts = [(b[0], b[1]), (b[2], b[1]), (b[2], b[3]), (b[0], b[3])]
    ll = [tuple(float(np.ravel(a)[0]) for a in v.unproj(np.array([x], float), np.array([y], float))) for x, y in pts]
    g = geom.intersection(Polygon(ll))
    return geom if g.is_empty else g
