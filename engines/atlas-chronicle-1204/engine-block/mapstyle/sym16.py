"""v16 shared symbol module (region / tactical / war): procedural ink symbols, fixed seed, Poisson-disk placement
driven by DEM elevation/slope, hard keep-out mask (labels, routes, units, safe zones) => 0 overlaps by construction."""
import math, numpy as np, cv2
from PIL import Image, ImageDraw
from engine import W, H, S, font, text_w

INKC = (58, 44, 32)

class Placer:
    def __init__(self, keep, seed=16):
        self.keep = keep.astype(np.uint8).copy()
        self.rng = np.random.default_rng(seed)
        self.items = []                      # (kind, x, y, r)

    def free(self, x, y, r):
        x0, y0, x1, y1 = int(x - r), int(y - r), int(x + r) + 1, int(y + r) + 1
        if x0 < 0 or y0 < 0 or x1 > W or y1 > H: return False
        return not self.keep[y0:y1, x0:x1].any()

    def block(self, x, y, r):
        cv2.circle(self.keep, (int(x), int(y)), int(r), 1, -1)

    def scatter(self, kind, ok, rfun, foot, draw, n_try=60000, pad=0.0):
        """Poisson-disk-like dart throwing. ok: bool mask of allowed centres. rfun(x,y)->min spacing (px) or None.
        foot: footprint radius (px). draw(x,y,rng). Returns number placed."""
        rng = self.rng; cell = int(14 * S); hs = {}; n = 0
        xs = rng.integers(0, W, n_try); ys = rng.integers(0, H, n_try)
        for x, y in zip(xs, ys):
            if not ok[y, x]: continue
            r = rfun(x, y)
            if r is None: continue
            cx, cy = x // cell, y // cell; rr = int(r // cell) + 2; good = True
            for i in range(cx - rr, cx + rr + 1):
                for j in range(cy - rr, cy + rr + 1):
                    for (px, py, pr) in hs.get((i, j), ()):
                        if (x - px) ** 2 + (y - py) ** 2 < max(r, pr) ** 2: good = False; break
                    if not good: break
                if not good: break
            if not good or not self.free(x, y, foot + pad): continue
            hs.setdefault((cx, cy), []).append((x, y, r))
            draw(x, y, rng); self.block(x, y, foot * 0.8); self.items.append((kind, x, y, foot)); n += 1
        return n

    def count(self, kind): return sum(1 for k in self.items if k[0] == kind)

def with_opacity(layer, a):
    lay = layer.copy(); al = lay.getchannel('A').point(lambda v: int(v * a)); lay.putalpha(al); return lay

# ------------------------------------------------------------------ ink symbols (all sizes in working px)
def mountain(d, x, y, s, S_=S):
    lw = max(1, int(1.1 * S_))
    L = [(x - s, y + s * .75), (x - s * .08, y - s)]; R = [(x - s * .08, y - s), (x + s * .95, y + s * .75)]
    d.polygon([L[0], L[1], R[1], (x - s * .1, y + s * .75)], fill=(232, 224, 204, 255))
    d.line(L, fill=INKC + (255,), width=lw); d.line(R, fill=INKC + (255,), width=lw)
    for t in np.linspace(0.18, 0.95, 5):        # shaded flank hatching (right face)
        a = (x - s * .08 + (s * 1.03) * t, y - s + (s * 1.75) * t); b = (x - s * .08 + (s * 1.03) * t * .55, y - s + (s * 1.75) * t)
        d.line([a, (a[0] - s * .26, a[1] + s * .05)], fill=INKC + (200,), width=max(1, S_))
    d.line([(x + s * .3, y + s * .2), (x + s * .62, y - s * .15), (x + s * 1.0, y + s * .75)], fill=INKC + (255,), width=lw)

def hill(d, x, y, r, S_=S):
    lw = max(1, int(1.1 * S_))
    d.arc([x - r, y - r * .8, x + r, y + r * .8], 190, 350, fill=INKC + (255,), width=lw)
    d.line([(x + r * .15, y - r * .55), (x + r * .55, y - r * .2)], fill=INKC + (200,), width=max(1, S_))

def tree_ink(d, x, y, r, S_=S, fill=(150, 168, 118, 255)):
    d.ellipse([x - r, y - r, x + r, y + r * .8], fill=fill, outline=INKC + (255,), width=max(1, int(S_)))
    d.arc([x - r * .6, y - r * .55, x + r * .5, y + r * .3], 200, 330, fill=INKC + (200,), width=max(1, S_))
    d.line([(x, y + r * .8), (x, y + r * 1.25)], fill=INKC + (255,), width=max(1, int(1.2 * S_)))

def hach(d, x, y, dx, dy, length, S_=S, a=170):
    d.line([(x, y), (x + dx * length, y + dy * length)], fill=INKC + (a,), width=max(1, S_))

def text_on_path(layer, pts, txt, fnt, fill, track=0, halo=(246, 238, 220, 235), stroke=2):
    """Draw text glyph-by-glyph along a polyline (curved labels)."""
    pts = np.asarray(pts, float); seg = np.hypot(*np.diff(pts, axis=0).T); cum = np.r_[0, np.cumsum(seg)]
    dd = ImageDraw.Draw(Image.new('L', (4, 4)))
    widths = [dd.textlength(c, font=fnt) for c in txt]; total = sum(widths) + track * (len(txt) - 1)
    s = (cum[-1] - total) / 2; boxes = []
    for c, w in zip(txt, widths):
        if c != ' ':
            sm = s + w / 2
            x = np.interp(sm, cum, pts[:, 0]); y = np.interp(sm, cum, pts[:, 1])
            x2 = np.interp(sm + 2, cum, pts[:, 0]); y2 = np.interp(sm + 2, cum, pts[:, 1])
            ang = math.degrees(math.atan2(y2 - y, x2 - x))
            sz = int(fnt.size * 2.2)
            g = Image.new('RGBA', (sz, sz), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
            gd.text((sz / 2, sz / 2), c, font=fnt, fill=fill, anchor='mm', stroke_width=stroke, stroke_fill=halo)
            g = g.rotate(-ang, resample=Image.BICUBIC)
            layer.alpha_composite(g, (int(x - sz / 2), int(y - sz / 2)))
        s += w + track
    pad = fnt.size * 0.9
    return (pts[:, 0].min() - pad, pts[:, 1].min() - pad, pts[:, 0].max() + pad, pts[:, 1].max() + pad)

def arc_through(cx, cy, length, bow, n=40):
    """Gentle arch: chord length `length`, centre (cx,cy), bow = rise of centre above chord ends (px, + = arch up)."""
    t = np.linspace(-0.5, 0.5, n)
    return np.stack([cx + t * length, cy - bow * (1 - (2 * t) ** 2)], 1)

def faded_arrow(layer, pts, w0, w1, head, fill, edge, S_=S, fade=0.45, progress=1.0):
    """Thick curved arrow tapering to a head; the tail fades out (alpha ramps 0 -> 1 over `fade` of its length).
    progress in (0,1] draws only the first part (animation: the arrow grows)."""
    pts = np.asarray(pts, float)
    n = len(pts); m = max(int(n * progress), 3); pts = pts[:m]
    d = np.gradient(pts, axis=0); d /= (np.hypot(d[:, 0], d[:, 1])[:, None] + 1e-9)
    nr = np.stack([-d[:, 1], d[:, 0]], 1)
    full = max(n, 3)
    cut = max(int(m * 0.88), 2) if progress >= 0.999 else max(m - 1, 2)
    ww = np.linspace(w0, w1, full)[:cut, None]
    tmp = Image.new('RGBA', layer.size, (0, 0, 0, 0)); dr = ImageDraw.Draw(tmp)
    left = pts[:cut] + nr[:cut] * ww / 2; right = pts[:cut] - nr[:cut] * ww / 2
    poly = [tuple(p) for p in left]
    if progress >= 0.999:
        tip = pts[-1]; base = pts[cut]; nn = nr[cut]
        poly += [tuple(base + nn * head / 2), tuple(tip), tuple(base - nn * head / 2)]
    poly += [tuple(p) for p in right[::-1]]
    dr.polygon(poly, fill=fill + (255,)); dr.line(poly + [poly[0]], fill=edge + (255,), width=max(1, int(1.6 * S_)))
    cum = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]; L = max(cum[-1], 1)
    ar = np.asarray(tmp.getchannel('A'), np.float32) / 255.0
    # position-based fade (distance along path) for pixels of the arrow body
    yy, xx = np.nonzero(ar > 0)
    if len(xx):
        ptsd = pts
        dx = xx[:, None] - ptsd[None, ::4, 0]; dy = yy[:, None] - ptsd[None, ::4, 1]
        idx = np.argmin(dx * dx + dy * dy, axis=1) * 4
        tpos = cum[np.clip(idx, 0, len(cum) - 1)] / L
        fa = np.clip(tpos / fade, 0, 1) * 0.92 + 0.08 if fade > 0 else np.ones_like(tpos)
        ar2 = ar.copy(); ar2[yy, xx] = ar[yy, xx] * fa
        tmp.putalpha(Image.fromarray((ar2 * 255).astype(np.uint8)))
    layer.alpha_composite(tmp)

# ------------------------------------------------------------------ v16b: reference-style ink mountains / hills / random trees
_G0 = [(120, 150, 92), (98, 132, 78), (140, 164, 104), (84, 116, 70), (156, 170, 112)]
_OL = (132, 134, 106)
GREENS = [tuple(int(round(c * 0.6 + o * 0.4)) for c, o in zip(g, _OL)) for g in _G0]   # ~40% less saturated, greyish olive
TREE_INK = (120, 100, 84)

def peak(d, x, y, h, rng, S_=S, ink=INKC, paper=(236, 228, 208, 255), a=255):
    """One jagged ink peak: base centre (x,y), height h. Left face light, right face dense diagonal hatching."""
    w = h * rng.uniform(0.95, 1.25); ax = x + rng.uniform(-0.12, 0.12) * w; ay = y - h
    # jagged ridge lines (left and right) with small steps
    def ridge(x0, y0, x1, y1, n):
        pts = [(x0, y0)]
        for i in range(1, n):
            t = i / n; px = x0 + (x1 - x0) * t + rng.uniform(-0.06, 0.06) * w; py = y0 + (y1 - y0) * t + rng.uniform(-0.05, 0.05) * h
            pts.append((px, py))
        pts.append((x1, y1)); return pts
    L = ridge(x - w / 2, y, ax, ay, 4); R = ridge(ax, ay, x + w / 2, y, 4)
    d.polygon(L + R[1:] , fill=paper)
    lw = max(1, int(1.1 * S_))
    d.line(L, fill=ink + (a,), width=lw, joint='curve'); d.line(R, fill=ink + (a,), width=lw, joint='curve')
    # shaded right flank: hatching strokes from the right ridge toward the lower-left
    n = max(4, int(h / (1.7 * S_)))
    for i in range(1, n):
        t = i / n; px = R[0][0] + (R[-1][0] - R[0][0]) * t; py = R[0][1] + (R[-1][1] - R[0][1]) * t
        ln = (1 - t) * h * 0.55 + 1.2 * S_
        d.line([(px, py), (px - ln * 0.55, py + ln * 0.62)], fill=ink + (int(a * 0.85),), width=max(1, S_))
    # a few strokes on the light face
    for i in range(1, 3):
        t = i / 3; px = L[0][0] + (L[-1][0] - L[0][0]) * t; py = L[0][1] + (L[-1][1] - L[0][1]) * t
        d.line([(px, py), (px + h * .12, py + h * .16)], fill=ink + (int(a * 0.6),), width=max(1, S_))

def mountain_cluster(d, x, y, s, rng, S_=S, a=255):
    n = int(rng.integers(3, 6)); items = []
    for _ in range(n):
        items.append((x + rng.normal(0, s * 0.8), y + rng.normal(0, s * 0.35), s * rng.uniform(0.55, 1.15)))
    for (px, py, h) in sorted(items, key=lambda q: q[1]): peak(d, px, py, h, rng, S_, a=a)
    return s * 2.0

def hill_ink(d, x, y, r, rng, S_=S, ink=INKC, a=255):
    """Small hill: low arc + short hatch ticks on the shaded side; sometimes a pair."""
    for k in range(int(rng.integers(1, 3))):
        ox = k * r * 1.5 * rng.uniform(0.8, 1.1); rr = r * (1 if k == 0 else rng.uniform(0.6, 0.9)); cx, cy = x + ox, y + (k * r * .1)
        d.arc([cx - rr, cy - rr * .75, cx + rr, cy + rr * .75], 192, 350, fill=ink + (a,), width=max(1, int(1.1 * S_)))
        for t in np.linspace(0.2, 0.75, 3):
            ang = math.radians(192 + 158 * t); px = cx + rr * math.cos(ang); py = cy + rr * .75 * math.sin(ang)
            d.line([(px, py), (px + rr * .22, py + rr * .3)], fill=ink + (int(a * 0.8),), width=max(1, S_))

def tree_var(d, x, y, r, rng, S_=S, a=255):
    """Random model/size/shade tree: round, oak-cloud, conifer, small 'o'."""
    m = int(rng.integers(0, 4)); r = r * rng.uniform(0.7, 1.4); g = GREENS[int(rng.integers(0, len(GREENS)))] + (int(a * 0.9),)
    ink = TREE_INK + (int(a * 0.4),); lw = max(1, int(1.0 * S_))
    if m == 0:      # round
        d.ellipse([x - r, y - r, x + r, y + r * .8], fill=g, outline=ink, width=lw)
        d.arc([x - r * .6, y - r * .55, x + r * .5, y + r * .3], 200, 330, fill=ink, width=lw)
        d.line([(x, y + r * .8), (x, y + r * 1.3)], fill=ink, width=max(1, int(1.2 * S_)))
    elif m == 1:    # oak cloud
        for ox, oy, k in ((-.55, .1, .7), (.55, .1, .7), (0, -.35, .85)):
            d.ellipse([x + ox * r - r * k, y + oy * r - r * k, x + ox * r + r * k, y + oy * r + r * k], fill=g, outline=ink, width=lw)
        d.line([(x, y + r * .6), (x, y + r * 1.3)], fill=ink, width=max(1, int(1.3 * S_)))
    elif m == 2:    # conifer
        for i, k in enumerate((1.0, 0.78, 0.56)):
            yy = y + r * (0.9 - i * 0.7)
            d.polygon([(x - r * .8 * k, yy), (x + r * .8 * k, yy), (x, yy - r * .95)], fill=g, outline=ink)
        d.line([(x, y + r * .9), (x, y + r * 1.3)], fill=ink, width=max(1, int(1.2 * S_)))
    else:           # tiny open 'o' tree
        rr = r * .6; d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=ink, width=lw, fill=g[:3] + (int(a * .5),))
        d.line([(x, y + rr), (x, y + rr * 1.8)], fill=ink, width=lw)

def tree_group(d, x, y, rng, S_=S, r=5.0, spread=14, a=255):
    n = int(rng.integers(3, 8)); pts = [(x + rng.normal(0, spread * S_ * .55), y + rng.normal(0, spread * S_ * .4)) for _ in range(n)]
    for px, py in sorted(pts, key=lambda q: q[1]): tree_var(d, px, py, r * S_, rng, S_, a)
