"""Venice fleet symbol (Ridho 2026-12-18: variant H, nave latina): solid ink silhouette of a 13th-century Venetian lateen-rigged
merchant ship on a thin cream halo. Drawn from scratch with polygons (style reference only, nothing traced from stock icons).
Same geometry as qa/mockup-simbol-venice-siluet-20261218/buat_mockup_siluet.py variant H. No cross, no extra detail:
at 22-28 px only one sail and the hull remain, which is fine (Muse advice 2026-12-18).

    badge(width_px) -> RGBA PIL image (ship + halo), cached per width
"""
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter

INK = (30, 24, 20); CREAM = (246, 239, 222)
K = 8   # supersample

def _bez(p0, p1, p2, n=14):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in [i / n for i in range(n + 1)]]

_HULL = [(-1.08, -0.20), (-0.80, -0.20)] + _bez((-0.80, -0.20), (0.0, 0.06), (0.92, -0.10)) + [(1.16, -0.40), (1.04, -0.06)] \
    + _bez((1.04, -0.06), (0.80, 0.40), (0.30, 0.40)) + [(-0.50, 0.40)] + _bez((-0.50, 0.40), (-0.98, 0.34), (-1.08, -0.08))
_SAILS = [[(0.12, -1.04)] + _bez((0.12, -1.04), (-0.18, -0.55), (-0.84, -0.26)) + [(0.12, -0.26)],
          [(0.88, -0.80)] + _bez((0.88, -0.80), (0.72, -0.50), (0.44, -0.26)) + [(0.88, -0.26)]]
_SPARS = [(0.12, -1.08, 0.12, -0.04, 0.07), (0.88, -0.84, 0.88, -0.04, 0.06)]
_PENNANT = [(0.12, -1.08), (0.56, -1.01), (0.12, -0.93)]

def _tf(pts, cx, cy, r):
    return [(cx + x * r, cy + y * r) for x, y in pts]

def _ship(d, cx, cy, r, col):
    d.polygon(_tf(_HULL, cx, cy, r), fill=col)
    for p in _SAILS: d.polygon(_tf(p, cx, cy, r), fill=col)
    for x0, y0, x1, y1, w in _SPARS: d.line([(cx + x0 * r, cy + y0 * r), (cx + x1 * r, cy + y1 * r)], fill=col, width=max(2, int(w * r)))
    d.polygon(_tf(_PENNANT, cx, cy, r), fill=col)

@lru_cache(maxsize=16)
def badge(w):
    w = int(w); r = w * K / 2.25; n_w, n_h = int(w * K * 1.12), int(w * K * 0.98)
    im = Image.new('RGBA', (n_w, n_h), (0, 0, 0, 0)); cx, cy = n_w * 0.47, n_h * 0.68
    halo = Image.new('RGBA', (n_w, n_h), (0, 0, 0, 0)); _ship(ImageDraw.Draw(halo), cx, cy, r, CREAM + (255,))
    halo = halo.filter(ImageFilter.MaxFilter(2 * max(3, int(K * 0.9)) + 1)).filter(ImageFilter.GaussianBlur(K * 0.35))
    im.alpha_composite(halo); _ship(ImageDraw.Draw(im), cx, cy, r, INK + (255,))
    im = im.crop(im.getbbox())
    return im.resize((max(1, im.width // K), max(1, im.height // K)), Image.LANCZOS)
