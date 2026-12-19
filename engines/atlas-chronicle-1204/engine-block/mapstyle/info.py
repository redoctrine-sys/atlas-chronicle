"""Shared information helpers: ONE wash style (palette + density rule), ONE font family (Alegreya)."""
from kit import *
from shapely.ops import polylabel
from shapely.geometry import box

PAL = {}   # realm-name substring -> RGB; filled by the engine from the episode config style.realm_palette (first match wins). Empty = every realm gets a stable hash colour (below).

def pal(name):
    n = name.lower()
    for k, v in PAL.items():
        if k in n: return tuple(v)
    import zlib
    h = zlib.crc32(n.encode('utf8')) % 360
    import colorsys
    r, g, b = colorsys.hsv_to_rgb(h / 360, 0.28, 0.80)
    return (int(r * 255), int(g * 255), int(b * 255))

LORD_MERGE_PREFIX = {}   # {name prefix: lord}; set by the engine from the episode config style.realm_rules.lord_merge_prefix
NOT_VASSAL_PREFIX = []   # lower-case name prefixes that are never shown as vassals; style.realm_rules.not_vassal_prefix
def lord_of(p):
    for pre, lord in LORD_MERGE_PREFIX.items():
        if p['name'].startswith(pre): return lord
    m = p['member'].split(';')[0].strip('() ')
    return m or p['name']

DENS = {'lord': 0.52, 'vassal': 0.30}

def build_washes(view, clio, hide=(), dens_scale=1.0):
    bb = box(*view.bbox)
    out = []
    for p in clio:
        if p['name'].startswith('('): continue
        if p['name'] in hide: continue
        g = p['geom'].intersection(bb)
        if g.is_empty or g.area < 1e-4: continue
        lord = lord_of(p)
        vassal = lord != p['name'] and not any(p['name'].lower().startswith(x) for x in NOT_VASSAL_PREFIX)
        out.append(dict(name=p['name'], lord=lord, member=p.get('member', ''), geom=g, color=pal(lord),
                        dens=(DENS['vassal'] if vassal else DENS['lord']) * dens_scale))
    return out

def hatch(view, geom, land, spacing=7, width=2, col=(128, 38, 48), alpha=0.62):
    """Full-coverage diagonal hatch of disputed land, clipped to land (follows coastline)."""
    m = poly_mask(view, geom) > 0.5
    m &= land
    yy, xx = np.mgrid[0:H, 0:W]
    ln = (((xx + yy) % (spacing * S)) < width * S)
    return (m & ln).astype(np.float32) * alpha, m

def apply_alpha(img, mask, col):
    a = mask[..., None]
    return img * (1 - a) + np.array(col, np.float32) * a

def border_lines(view, washes, land, img, col=(118, 74, 60), dash=(9, 6), width=2, alpha=0.55):
    """Sepia dashed historic borders (Cliopatria), clipped to land so no dashes at sea."""
    lay = Image.new('L', (W, H), 0); d = ImageDraw.Draw(lay)
    for w in washes:
        for ring in rings_px(view, w['geom']):
            dashed(d, ring, dash[0] * S, dash[1] * S, 255, max(1, int(round(width * S))))
    a = np.asarray(lay, np.float32) / 255
    a = a * cv2.dilate(land.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32) * alpha
    # drop dashes that merely trace the canvas edge
    a[:3 * S, :] = 0; a[-3 * S:, :] = 0; a[:, :3 * S] = 0; a[:, -3 * S:] = 0
    return apply_alpha(img, a, col)

def label_fit(view, geom, txt, size, track, land=None, min_size=11, two_line=None, inside=None):
    """Return (x,y,size,lines) placing txt inside polygon by pole of inaccessibility, shrinking to fit.

    Every polygon piece is tried (largest first), not only the largest:
    a realm whose biggest visible piece sits at the frame edge used to get
    its label cut there while a smaller inland piece would have held it.
    With `inside` (visible-window px box) the whole text box must lie in
    it -- a label cut by the frame edge is not drawn (2026-12-19)."""
    gs = sorted(geoms_of(geom.intersection(box(*view.bbox))), key=lambda p: -p.area)
    if not gs: return None
    for g in gs:
        pt = polylabel(g, tolerance=0.01)
        # inscribed radius in px
        r_deg = g.exterior.distance(pt)
        for ring in g.interiors: r_deg = min(r_deg, ring.distance(pt))
        x, y = view.proj(pt.x, pt.y)
        deg_px = view.proj(pt.x + 1, pt.y)[0] - x
        r = abs(r_deg * deg_px)
        _opts = []
        for lines in ([txt] if not two_line else [txt, two_line]):
            s = size
            while s >= min_size:
                f = font(s * S, bold=True)
                wd = max(text_w(f, ln, track * S) for ln in lines.split('\n')) / S
                ht = s * 1.4 * len(lines.split('\n'))
                if wd <= 2.1 * r and ht <= 1.8 * r:
                    if inside and not (x - wd / 2 * S >= inside[0] + 4 * S and x + wd / 2 * S <= inside[2] - 4 * S
                                       and y - ht / 2 * S >= inside[1] + 4 * S and y + ht / 2 * S <= inside[3] - 4 * S):
                        s -= 1; continue   # shrink until the whole label is in view, else try next piece
                    _opts.append((s, lines)); break
                s -= 1
        if _opts:   # two lines only when clearly larger: a long name shrunk to min_size on one line (KHWAREZMID EMPIRE B18-17) reads worse than the same name stacked bigger
            _one = _opts[0]
            _two = _opts[1] if len(_opts) > 1 else None
            s, lines = (_two if (_two and _two[0] >= _one[0] + 4) else _one)
            return (float(x), float(y), s, lines)
    return None

def draw_label(d, x, y, txt, size, track, col=INK, halo=PAPERC):
    f = font(size * S, bold=True)
    lines = txt.split('\n')
    lh = size * S * 1.12
    for i, ln in enumerate(lines):
        yy = y + (i - (len(lines) - 1) / 2) * lh
        text_tracked(d, (x, yy), ln, f, col, track * S, 'mm', stroke=int(2.5 * S), stroke_fill=halo + (235,))
    wd = max(text_w(f, ln, track * S) for ln in lines)
    return (x - wd / 2, y - lh * len(lines) / 2, x + wd / 2, y + lh * len(lines) / 2)

def overlap(a, b, gap=6):
    return not (a[2] + gap < b[0] or b[2] + gap < a[0] or a[3] + gap < b[1] or b[3] + gap < a[1])

def seine_line(view, which='tac'):
    rv = [g for n, g in load_rivers(('Seine',))]
    bb = box(*view.bbox)
    segs = []
    for g in rv:
        gi = g.intersection(bb)
        if gi.is_empty: continue
        for ls in (gi.geoms if hasattr(gi, 'geoms') else [gi]):
            if ls.length > 0.01: segs.append(np.array(ls.coords))
    # join in order
    segs.sort(key=lambda s: s[:, 0].min())
    return segs

def snap_to_valley(view, pts, search=26 * S, smooth_sigma=6):
    """Snap polyline (working px) to valley floor (min smoothed elevation across the normal)."""
    es = cv2.GaussianBlur(view.elev.astype(np.float32), (0, 0), 3 * S)
    pts = np.asarray(pts, float)
    # densify
    seg = np.hypot(*np.diff(pts, axis=0).T); cum = np.r_[0, np.cumsum(seg)]
    n = int(cum[-1] / 3) + 2
    t = np.linspace(0, cum[-1], n)
    P = np.stack([np.interp(t, cum, pts[:, 0]), np.interp(t, cum, pts[:, 1])], 1)
    d = np.gradient(P, axis=0); d /= np.hypot(d[:, 0], d[:, 1])[:, None] + 1e-9
    nr = np.stack([-d[:, 1], d[:, 0]], 1)
    offs = np.arange(-search, search + 1, 2.0)
    best = np.zeros(n)
    for i in range(n):
        xs = np.clip(P[i, 0] + nr[i, 0] * offs, 0, W - 1).astype(int)
        ys = np.clip(P[i, 1] + nr[i, 1] * offs, 0, H - 1).astype(int)
        vals = es[ys, xs] + 0.004 * np.abs(offs) * 1.0     # tiny pull toward the source line
        best[i] = offs[np.argmin(vals)]
    best = ndi.gaussian_filter1d(best, smooth_sigma, mode='nearest')
    return P + nr * best[:, None]

def river_ribbon(d, pts, width, fill=(150, 172, 182), edge=(58, 66, 70), under=(190, 168, 128)):
    pts = [tuple(p) for p in pts]
    d.line(pts, fill=under, width=int(width + 8 * S), joint='curve')
    d.line(pts, fill=edge, width=int(width + 3 * S), joint='curve')
    d.line(pts, fill=fill, width=int(width), joint='curve')
    d.line(pts, fill=(196, 212, 216), width=max(2, int(width * 0.28)), joint='curve')

def valley_path(view, ne_px, ds=2):
    """Least-cost path through the DEM valley floor between the ends of a Natural Earth river segment.
    cost = height above local floor (valley floor cheap, slopes/plateau expensive) + pull toward the NE line."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    h, w = H // ds, W // ds
    e = cv2.resize(view.elev.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA)
    es = cv2.GaussianBlur(e, (0, 0), 1.5)
    floor = ndi.minimum_filter(es, size=45)
    hab = np.clip(es - floor, 0, None)
    ne = np.zeros((h, w), np.uint8)
    cv2.polylines(ne, [(np.asarray(ne_px) / ds).astype(np.int32)], False, 255, 1)
    dist = cv2.distanceTransform(255 - ne, cv2.DIST_L2, 5)
    cost = 1.0 + (hab / 2.5) ** 2 + 0.02 * dist
    idx = np.arange(h * w).reshape(h, w)
    rows, cols, vals = [], [], []
    for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
        ys0, ys1 = 0, h - dy
        xs0, xs1 = (0, w - dx) if dx >= 0 else (-dx, w)
        a = idx[ys0:ys1, xs0:xs1]; b = idx[dy:dy + ys1 - ys0, xs0 + dx:xs1 + dx]
        step = math.hypot(dx, dy)
        wgt = 0.5 * (cost[ys0:ys1, xs0:xs1] + cost[dy:dy + ys1 - ys0, xs0 + dx:xs1 + dx]) * step
        rows.append(a.ravel()); cols.append(b.ravel()); vals.append(wgt.ravel())
    g = coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(h * w, h * w)).tocsr()
    p0 = np.clip((np.asarray(ne_px[0]) / ds).astype(int), 0, [w - 1, h - 1]); p1 = np.clip((np.asarray(ne_px[-1]) / ds).astype(int), 0, [w - 1, h - 1])
    s, t = idx[p0[1], p0[0]], idx[p1[1], p1[0]]
    _, pred = dijkstra(g, directed=False, indices=s, return_predecessors=True)
    path = []; cur = t
    while cur != s and cur >= 0:
        path.append(cur); cur = pred[cur]
    path.append(s); path = path[::-1]
    pts = np.array([(c % w, c // w) for c in path], float) * ds
    pts = np.stack([ndi.gaussian_filter1d(pts[:, 0], 5, mode='nearest'), ndi.gaussian_filter1d(pts[:, 1], 5, mode='nearest')], 1)
    return chaikin(pts[::2], 2)
