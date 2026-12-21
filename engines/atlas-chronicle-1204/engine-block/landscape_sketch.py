"""Hand-inked glyphs for the landscape layer (style.landscape.glyphs = 'sketch'): own procedural drawing, sepia pen on parchment,
in the manner of old sketched atlases: jittered pen strokes, hatched shadow faces on peaks, scalloped broadleaf crowns,
zig-zag conifers, grass tufts. Every function draws into an ImageDraw at (x, y) = glyph base, s = glyph size in px,
k = line-width scale, a = 0..255 alpha, rng = numpy Generator (deterministic per shot).
"""
import math

INK = (58, 42, 28)


def _j(rng, v):
    return rng.uniform(-v, v)


def _stroke(d, pts, a, w, ink=INK):
    d.line([(float(p[0]), float(p[1])) for p in pts], fill=ink + (a,), width=max(1, int(round(w))), joint='curve')


def _wobbly(rng, p0, p1, n, amp):
    """a pen line from p0 to p1 with small hand tremor"""
    out = []
    for i in range(n + 1):
        t = i / n
        out.append((p0[0] + (p1[0] - p0[0]) * t + _j(rng, amp), p0[1] + (p1[1] - p0[1]) * t + _j(rng, amp)))
    return out


GREENS = [(88, 126, 68), (104, 140, 76), (74, 112, 64), (124, 150, 84), (66, 102, 62), (140, 158, 92), (96, 134, 88), (112, 132, 70)]


def _green(rng):
    """varied tree fill: a palette pick plus a small per-tree brightness shift"""
    c = GREENS[int(rng.integers(len(GREENS)))]; k = rng.uniform(0.9, 1.1)
    return tuple(max(0, min(255, int(v * k))) for v in c)


def _bez(p0, p1, p2, n=8):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in [i / n for i in range(n + 1)]]


def peak(d, x, y, s, rng, k, a):
    """one mountain: jagged outline, ridge line, hatched shadow face (right), foot ticks"""
    w = 1.25 * k
    ax, ay = x + _j(rng, 0.12 * s), y - 1.35 * s                       # apex
    lx, rx = x - s * rng.uniform(0.85, 1.1), x + s * rng.uniform(0.85, 1.1)
    # left slope: broken line with a shoulder
    sh = (x - 0.4 * s + _j(rng, 0.18 * s), y - 0.7 * s + _j(rng, 0.15 * s))
    left = _wobbly(rng, (lx, y), sh, 4, 0.07 * s)[:-1] + _wobbly(rng, sh, (ax, ay), 4, 0.07 * s)
    sh2 = (x + 0.45 * s + _j(rng, 0.18 * s), y - 0.65 * s + _j(rng, 0.15 * s))
    right = _wobbly(rng, (ax, ay), sh2, 4, 0.07 * s)[:-1] + _wobbly(rng, sh2, (rx, y), 4, 0.07 * s)
    _stroke(d, left, a, w); _stroke(d, right, a, w)
    # ridge: from the apex down to the foot, slightly right of centre; the shadow face lies right of it
    rg = _wobbly(rng, (ax, ay), (x + 0.12 * s, y), 5, 0.05 * s)
    _stroke(d, rg, int(a * 0.9), w * 0.9)
    # hatching on the shadow face: short strokes parallel to the right slope, fading downward
    n = int(9 + 5 * s / (14 * k))
    for i in range(n):
        t = (i + 0.5) / n
        yy = ay + (y - ay) * t
        xa = ax + (x + 0.12 * s - ax) * t + 0.06 * s                 # start just right of the ridge
        # right edge x at this height
        edge = ax + (rx - ax) * (t if t < 0.5 else 0.5 + (t - 0.5)) * 0.98
        xb = xa + (edge - xa) * rng.uniform(0.55, 0.92)
        _stroke(d, [(xa, yy), (xb, yy + 0.18 * s + _j(rng, 0.03 * s))], int(a * 0.75), w * 0.8)
    # a few cracks on the lit face
    for _ in range(2):
        t = rng.uniform(0.3, 0.8); xa = ax + (lx - ax) * t * 0.55; ya = ay + (y - ay) * t
        _stroke(d, [(xa, ya), (xa - 0.12 * s, ya + 0.16 * s)], int(a * 0.55), w * 0.7)
    # foot ticks
    _stroke(d, _wobbly(rng, (lx - 0.3 * s, y + 0.02 * s), (lx, y), 2, 0.02 * s), int(a * 0.6), w * 0.8)
    _stroke(d, _wobbly(rng, (rx, y), (rx + 0.35 * s, y + 0.02 * s), 2, 0.02 * s), int(a * 0.6), w * 0.8)


def range_(d, x, y, s, rng, k, a):
    """a short chain of 3-4 peaks, back ones first so the front overlaps"""
    n = int(rng.integers(3, 5))
    order = sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2))
    for i in order:
        off = (i - (n - 1) / 2) * s * 1.15
        ss = s * rng.uniform(0.65, 1.05) * (1.0 - 0.12 * abs(i - (n - 1) / 2))
        peak(d, x + off, y - (0.0 if abs(i - (n - 1) / 2) < 0.6 else 0.18 * s), ss, rng, k, a)


def peak_outline20(d, x, y, s, rng, k, a):
    """Gunung region ep2+ TERKUNCI (Skipper 2026-12-21 18:44 'Coba
    kembalikan ke yang single tadi aja', 18:48 'Opsi no 1. Tapi volume
    gunung dikurangi sedikit', 18:50 'No 2. Lalu outlinenya ditipiskan
    sekitar 20 persennya', 18:55 'No 2'): single opsi 1, volume glyph
    0,85x ditangani pemanggil (landscape.py), outline ditipiskan tepat
    20% (1,25k -> 1,00k, ridge ikut -20%). Tinta, alpha, jumlah/posisi
    arsir, retakan, foot ticks, dan geometri wobbly persis peak() lama;
    lebar arsir/retakan/foot dipertahankan pada lebar piksel lama supaya
    yang berubah hanya outline. Stroke dirender supersample 4x ke tile
    lalu diperkecil: lebar outline lama di frame uji ~1,86 px, pembulatan
    PIL akan melompat 2 px -> 1 px (-50%), bukan -20%. Bukan varian
    bertumpuk B/C/D, bukan outline tipis pucat, bukan garis rapi."""
    from PIL import Image, ImageDraw
    SS = 4
    w0 = 1.25 * k
    w_out = w0 * 0.80                      # outline -20%
    w_ridge = w0 * 0.9 * 0.80              # ridge ikut -20%
    w_hatch = max(1, int(round(w0 * 0.8)))  # lebar piksel lama
    w_crack = max(1, int(round(w0 * 0.7)))
    w_foot = max(1, int(round(w0 * 0.8)))
    ax, ay = x + _j(rng, 0.12 * s), y - 1.35 * s
    lx, rx = x - s * rng.uniform(0.85, 1.1), x + s * rng.uniform(0.85, 1.1)
    sh = (x - 0.4 * s + _j(rng, 0.18 * s), y - 0.7 * s + _j(rng, 0.15 * s))
    left = _wobbly(rng, (lx, y), sh, 4, 0.07 * s)[:-1] + _wobbly(rng, sh, (ax, ay), 4, 0.07 * s)
    sh2 = (x + 0.45 * s + _j(rng, 0.18 * s), y - 0.65 * s + _j(rng, 0.15 * s))
    right = _wobbly(rng, (ax, ay), sh2, 4, 0.07 * s)[:-1] + _wobbly(rng, sh2, (rx, y), 4, 0.07 * s)
    ridge = _wobbly(rng, (ax, ay), (x + 0.12 * s, y), 5, 0.05 * s)
    strokes = [(left, a, w_out), (right, a, w_out),
               (ridge, int(a * 0.9), w_ridge)]
    n = int(9 + 5 * s / (14 * k))
    for i in range(n):
        t = (i + 0.5) / n
        yy = ay + (y - ay) * t
        xa = ax + (x + 0.12 * s - ax) * t + 0.06 * s
        edge = ax + (rx - ax) * (t if t < 0.5 else 0.5 + (t - 0.5)) * 0.98
        xb = xa + (edge - xa) * rng.uniform(0.55, 0.92)
        strokes.append(([(xa, yy), (xb, yy + 0.18 * s + _j(rng, 0.03 * s))],
                        int(a * 0.75), w_hatch))
    for _ in range(2):
        t = rng.uniform(0.3, 0.8); xa = ax + (lx - ax) * t * 0.55; ya = ay + (y - ay) * t
        strokes.append(([(xa, ya), (xa - 0.12 * s, ya + 0.16 * s)],
                        int(a * 0.55), w_crack))
    strokes.append((_wobbly(rng, (lx - 0.3 * s, y + 0.02 * s), (lx, y), 2, 0.02 * s),
                    int(a * 0.6), w_foot))
    strokes.append((_wobbly(rng, (rx, y), (rx + 0.35 * s, y + 0.02 * s), 2, 0.02 * s),
                    int(a * 0.6), w_foot))
    img = d._image
    x0, y0 = int(x - 1.6 * s), int(y - 1.6 * s)
    x1, y1 = int(x + 1.6 * s) + 1, int(y + 0.22 * s) + 1
    cx0, cy0 = max(x0, 0), max(y0, 0)
    cx1, cy1 = min(x1, img.width), min(y1, img.height)
    if cx1 <= cx0 or cy1 <= cy0:
        return
    tw, th = (x1 - x0) * SS, (y1 - y0) * SS
    mask = Image.new('L', (tw, th), 0)
    md = ImageDraw.Draw(mask)
    for pts, alpha, width in strokes:
        sp = [((px - x0) * SS, (py - y0) * SS) for px, py in pts]
        ww = max(1, int(round(width * SS)))
        md.line(sp, fill=alpha, width=ww, joint='curve')
        r = ww / 2
        for px, py in (sp[0], sp[-1]):
            md.ellipse([px - r, py - r, px + r, py + r], fill=alpha)
    tile = Image.new('RGBA', (tw, th), INK + (0,))
    tile.putalpha(mask)
    tile = tile.resize((x1 - x0, y1 - y0), Image.LANCZOS)
    tile = tile.crop((cx0 - x0, cy0 - y0, cx1 - x0, cy1 - y0))
    img.alpha_composite(tile, (cx0, cy0))


def range_outline20(d, x, y, s, rng, k, a):
    """Rantai range_ versi gunung terkunci di atas: susunan dan urutan rng
    persis range_ lama, puncak di dalamnya peak_outline20 volume 0,85x
    lagi persis panel uji nomor 2 yang divonis Skipper 18:55 (harness uji
    menerapkan volume di pemanggil range_ dan di peak dalamnya)."""
    n = int(rng.integers(3, 5))
    order = sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2))
    for i in order:
        off = (i - (n - 1) / 2) * s * 1.15
        ss = s * rng.uniform(0.65, 1.05) * (1.0 - 0.12 * abs(i - (n - 1) / 2))
        peak_outline20(d, x + off, y - (0.0 if abs(i - (n - 1) / 2) < 0.6 else 0.18 * s), ss * 0.85, rng, k, a)


def hill(d, x, y, s, rng, k, a):
    """soft hill: two nested domes with a tilt, hatched shade on the right, ground ticks"""
    w = 1.15 * k
    tilt = _j(rng, 0.15 * s)
    for jj, f in enumerate((1.0, 0.6)):
        r = s * f
        _stroke(d, _bez((x - r * 1.5, y - jj * 0.04 * s), (x - r * 0.2 + tilt, y - r * 1.5), (x + r * 1.5, y - jj * 0.04 * s), 14), int(a * (0.95 - 0.25 * jj)), w)
    for i in range(6):
        t = 0.15 + 0.14 * i
        xx = x + s * (0.1 + 1.1 * t) ; yy = y - s * 0.9 * (1 - (2 * t - 1) ** 2) * 0.62
        _stroke(d, [(xx, yy + 0.05 * s), (xx + 0.1 * s, yy + 0.28 * s)], int(a * 0.6), w * 0.8)
    _stroke(d, _wobbly(rng, (x - 1.7 * s, y), (x - 1.2 * s, y), 2, 0.015 * s), int(a * 0.6), w * 0.8)
    _stroke(d, _wobbly(rng, (x + 1.2 * s, y), (x + 1.8 * s, y), 2, 0.015 * s), int(a * 0.6), w * 0.8)


def conifer(d, x, y, s, rng, k, a, fa=0.9, tiers=None):
    """one pine: leaning trunk, 3-4 ragged tiers, vertical shade strokes on the right"""
    w = 1.05 * k
    lean = _j(rng, 0.06 * s); tiers = tiers or int(rng.integers(3, 5)); fillc = _green(rng)
    _stroke(d, [(x, y), (x + lean, y - 0.5 * s)], a, w)
    for i in range(tiers):
        cy = y - s * (0.3 + 0.36 * i); top = cy - s * 0.5; hw = s * (0.44 - 0.07 * i) * rng.uniform(0.9, 1.1); cx = x + lean * (0.4 + 0.2 * i)
        L = [(cx - hw, cy), (cx - hw * 0.45, cy - 0.12 * s), (cx - hw * 0.5, cy - 0.1 * s), (cx + _j(rng, 0.04 * s), top)]
        R = [(cx + _j(rng, 0.04 * s), top), (cx + hw * 0.5, cy - 0.1 * s), (cx + hw * 0.45, cy - 0.12 * s), (cx + hw, cy)]
        d.polygon([(cx - hw, cy), (cx - hw * 0.45, cy - 0.12 * s), (cx - hw * 0.5, cy - 0.1 * s), (cx, top), (cx + hw * 0.5, cy - 0.1 * s), (cx + hw * 0.45, cy - 0.12 * s), (cx + hw, cy), (cx + hw * 0.3, cy + 0.06 * s), (cx - hw * 0.3, cy + 0.06 * s)], fill=fillc + (int(a * fa),))
        _stroke(d, L, a, w); _stroke(d, R, a, w)
        _stroke(d, [(cx - hw, cy), (cx - hw * 0.3, cy + 0.07 * s), (cx + hw * 0.3, cy + 0.03 * s), (cx + hw, cy)], int(a * 0.8), w * 0.9)
        for j2 in range(3):
            xx = cx + hw * (0.15 + 0.25 * j2)
            _stroke(d, [(xx, cy - 0.05 * s), (xx + 0.05 * s, cy - 0.25 * s * (1 - 0.25 * j2))], int(a * 0.55), w * 0.7)


def broadleaf(d, x, y, s, rng, k, a, fa=0.9):
    """one broadleaf tree: smooth scalloped crown, curved shade arcs lower right, trunk with a fork"""
    w = 1.0 * k
    _stroke(d, [(x, y), (x + _j(rng, 0.03 * s), y - 0.42 * s)], a, w * 1.1)
    cx, cy, r = x, y - 0.8 * s, 0.52 * s
    n = 13
    pts = [(cx + r * (1.0 + 0.1 * math.sin(i * 2.1)) * math.cos(2 * math.pi * i / n) * 1.1, cy + r * (1.0 + 0.1 * math.sin(i * 2.1)) * math.sin(2 * math.pi * i / n) * 0.9) for i in range(n + 1)]
    arcs = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2; vx, vy = mx - cx, my - cy; ln = math.hypot(vx, vy) or 1.0
        arcs.append(_bez((x0, y0), (mx + vx / ln * 0.2 * s, my + vy / ln * 0.2 * s), (x1, y1), 5))
    d.polygon([q for ar in arcs for q in ar], fill=_green(rng) + (int(a * fa),))
    for ar in arcs: _stroke(d, ar, a, w)
    for i in range(3):
        ax0 = cx - r * 0.1 + r * 0.38 * i; ay0 = cy + r * (0.2 + 0.1 * i)
        _stroke(d, _bez((ax0, ay0), (ax0 + 0.12 * s, ay0 + 0.12 * s), (ax0 + 0.26 * s, ay0 - 0.02 * s), 5), int(a * 0.65), w * 0.8)
    _stroke(d, [(x, y - 0.4 * s), (x - 0.12 * s, y - 0.55 * s)], int(a * 0.7), w * 0.8)


def clump(d, x, y, s, rng, k, a, kind='conifer'):
    """cluster of 4-8 trees, drawn back to front"""
    n = int(rng.integers(4, 9))
    items = [(x + _j(rng, 1.6 * s), y + _j(rng, 0.7 * s), s * rng.uniform(0.6, 1.0)) for _ in range(n)]
    for tx, ty, ts in sorted(items, key=lambda t: t[1]):
        (conifer if kind == 'conifer' else broadleaf)(d, tx, ty, ts, rng, k, a)


def grass(d, x, y, s, rng, k, a):
    """grass tuft: 5-7 curved blades fanning out, a few dots and a ground tick"""
    w = 1.0 * k
    n = int(rng.integers(5, 8))
    for i in range(n):
        fan = (i - (n - 1) / 2) / ((n - 1) / 2)
        h = s * rng.uniform(0.55, 1.0) * (1 - 0.25 * abs(fan))
        tip = (x + fan * 0.55 * s + _j(rng, 0.05 * s), y - h)
        _stroke(d, _bez((x + fan * 0.1 * s, y), (x + fan * 0.12 * s, y - h * 0.65), tip, 6), int(a * 0.9), w)
    for _ in range(3):
        px = x + _j(rng, 0.7 * s); py = y + rng.uniform(0.02, 0.18) * s
        d.ellipse([px - 0.7 * k, py - 0.7 * k, px + 0.7 * k, py + 0.7 * k], fill=INK + (int(a * 0.7),))
    _stroke(d, _wobbly(rng, (x - 0.7 * s, y + 0.04 * s), (x + 0.7 * s, y + 0.04 * s), 3, 0.02 * s), int(a * 0.5), w * 0.8)


def forest(d, x, y, rx, ry, rng, k, a, kind='conifer', size=4.0, gap=0.8, line_a=0.5):
    """dense forest patch (reference sheet style): many small trees packed inside an ellipse, back to front.
    Each tree gets its own green and its own fill opacity so the patch reads as a full, varied canopy."""
    pts = []; tries = 0; mind = size * gap
    while tries < 260 and len(pts) < 70:
        tries += 1
        t = rng.uniform(0, 2 * math.pi); r = math.sqrt(rng.uniform(0, 1))
        px = x + rx * r * math.cos(t); py = y + ry * r * math.sin(t)
        if all((px - qx) ** 2 + ((py - qy) * 1.6) ** 2 > mind * mind for qx, qy in pts): pts.append((px, py))
    for px, py in sorted(pts, key=lambda q: q[1]):
        kk = kind if rng.random() < 0.85 else ('broadleaf' if kind == 'conifer' else 'conifer')
        sz = size * rng.uniform(0.8, 1.15); fa = rng.uniform(0.72, 1.0)   # fill opacity (raised 2026-12-18 twice: 0.45-0.95 -> 0.58-1.0 -> 0.72-1.0, was too see-through)
        al = max(1, int(a * line_a)); fe = fa * a / al   # thinner-looking pen: pixel width is integer (min 1), so soften the outline alpha and keep the fill alpha as it was
        if kk == 'conifer': conifer(d, px, py, sz, rng, k, al, fe, tiers=2 if sz < 4.2 else 3)
        else: broadleaf(d, px, py, sz, rng, k, al, fe)
    return len(pts)


def reeds(d, x, y, s, rng, k, a):
    """marsh tuft: bold reed strokes over two water dashes (dark blue-green ink).
    Thickened 2026-12-18: the old 0.9k pale strokes were near-invisible on the war map (Marque)."""
    col = (52, 92, 88)
    for dx in (-0.7, -0.35, 0.0, 0.35, 0.7):
        h = s * rng.uniform(0.75, 1.15)
        d.line([(x + dx * s, y), (x + dx * s + _j(rng, 0.15 * s), y - h)], fill=col + (a,), width=max(2, int(round(1.6 * k))))
        d.ellipse([x + dx * s - 1.1 * k, y - h - 2.2 * k, x + dx * s + 1.1 * k, y - h + 0.6 * k], fill=(96, 74, 44, a))   # reed head
    for dy, ln in ((0.18, 1.1), (0.38, 0.75)):
        d.line([(x - ln * s, y + dy * s), (x + ln * s, y + dy * s)], fill=col + (int(a * 0.9),), width=max(2, int(round(1.4 * k))))


def hachure(d, x, y, ux, uy, ln, k, a):
    """cliff / steep bank: a short ink stroke running downhill (ux, uy = unit uphill vector)"""
    d.line([(x, y), (x - ux * ln, y - uy * ln)], fill=INK + (a,), width=max(1, int(round(0.9 * k))))
