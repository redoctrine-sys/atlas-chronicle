"""Tidy polity washes + borders (Ridho 2026-12-16: region borders/colouring 'belum rapi dan bertumpuk').
Cliopatria polities overlap (a county sits inside its overlord's polygon, partial overlaps between neighbours), so washes multiply into dark patches and
shared edges are drawn twice with different dash phase. Two fixes, both applied AFTER build_washes and BEFORE drawing (data stays swappable):
  tidy_washes: disjoint partition, smaller polity wins its area (the overlord keeps only what no vassal covers)
  edge_lines : every border segment drawn ONCE (active polities first, so a shared edge with an active polity is the solid one)."""
import numpy as np
from shapely.ops import unary_union
from shapely.geometry import LineString, MultiLineString

def tidy_washes(wash, min_area=1e-4):
    occ = None; out = []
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
