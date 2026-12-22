"""Terrarium base map for the block engine (v17/v18 pipeline): per-shot View from a camera, level -> zoom rule, render_base wrapper.
Rules (Ridho 2026-12-15/16): DEM = Terrarium only; min tile zoom region z8 / tactical z9 / war z12 (never < 1.5x frame density -> lower zoom only
when the frame is so wide that the density rule is already met); sea = paper; region wash 0.20 inactive / 0.55 active; region has NO terrain symbols."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
ZMAX = {'region': 10, 'tactical': 11, 'war': 15, 'micro': 15}   # micro level resmi ep2+ 30 km (Skipper 2026-12-22 16:05 B, menggantikan 60 km), plafon tile sama war   # ceilings only; the 1.5x frame-density rule picks the zoom (floors region z8 / tactical z9 / war z12 only drop when the rule is already met)
def setup(W, H, tiles, data, S=1):
    os.environ['MAP_W'] = str(W); os.environ['MAP_H'] = str(H); os.environ['MAP_S'] = str(S); os.environ['MAP_TILES'] = tiles; os.environ['MAP_DATA'] = data
    os.environ.setdefault('MAP_OUT', os.path.join(tiles, '_out'))
    if HERE not in sys.path: sys.path.insert(0, HERE)
    global E, K
    import engine as E_, kit as K_
    E, K = E_, K_
def zoom_for(level, deg_total):
    need = 1.5 * E.W / deg_total * 360 / 256          # tile density >= 1.5x frame density
    z = max(6, math.ceil(math.log2(need)))
    return min(z, ZMAX[level]), need
def make_view(cam, p, level='region'):
    import numpy as np
    clon, clat, vw = cam; deg_total = vw * (1 + 2 * p)
    z, need = zoom_for(level, deg_total)
    n = 2 ** z; cw = deg_total / 360 * n * 256; ch = cw * E.H / E.W
    cx = (clon + 180) / 360 * n * 256; cy = (1 - np.arcsinh(np.tan(np.radians(clat))) / math.pi) / 2 * n * 256
    x0 = int((cx - cw / 2) // 256) - 1; x1 = int((cx + cw / 2) // 256) + 1
    y0 = max(0, int((cy - ch / 2) // 256) - 1); y1 = min(n - 1, int((cy + ch / 2) // 256) + 1)
    mos = E.load_mosaic(z, x0, x1, y0, y1)
    v = E.View(z, x0, y0, mos, (clon, clat), cw)
    v.tile_zoom = z; v.density_ratio = (256 * 2 ** z / 360) / (E.W / deg_total)
    return v
class TFrame:
    """adapter: same interface the block engine uses on R.Frame (proj -> (N,2) array, p1 -> (x,y)) over a mercator Terrarium View"""
    def __init__(self, view, wide, k=1.0): self.v = view; self.wide = wide; self.k = k   # k: engine working px per render px (render is 2x supersampled, engine works at 1.5x)
    def proj(self, lon, lat):
        import numpy as np
        x, y = self.v.proj(np.asarray(lon, float), np.asarray(lat, float)); return np.stack([x * self.k, y * self.k], -1)
    def p1(self, lon, lat):
        x, y = self.v.proj(lon, lat); return float(x) * self.k, float(y) * self.k
