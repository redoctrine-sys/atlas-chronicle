"""Map-collage event layer on top of the v6.4 frame (map + right rail + legend + subtitle band).

Mockup engine: every function draws one element onto an RGBA canvas at 1280x720.
Animation later drives the same functions with per-frame parameters (t, scale, alpha).
"""
import math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

W, H = 1280, 720
MAP_W, MAP_H = 1120, 623          # v6.5 map area (rel 160 px; v6.4: 1056)
RAIL_X = 1120
import paths
F = paths.FONTS

# palette (v6.4 + collage additions)
PAPER = (246, 239, 222)            # panel / card paper
CREAM = (238, 229, 208)
INK = (36, 30, 26)                 # marker + type ink
TERRA = (178, 74, 32)              # UI accent (rail active slot) -> tags, highlighter
RAIL = (84, 74, 62)
BAND = (38, 30, 22)
TXT = (236, 226, 204)
GOLD = (245, 190, 50); BLUE = (100, 175, 225); RED = (225, 45, 45)


def font(name, size, wght=None):
    path = {'serif': 'alegreya.ttf', 'serif_i': 'alegreya_i.ttf', 'sans': 'sans_Regular.ttf',
            'sans_m': 'sans_Medium.ttf', 'sans_b': 'sans_Bold.ttf', 'elite': 'elite.ttf',
            'marker': 'marker.ttf'}[name]
    f = ImageFont.truetype(F + path, size)
    if wght:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    return f


# ---------------------------------------------------------------- camera
ZOOM_MAX = 3.43         # v6.5 camera cap = 3840/1120 (v6.4: 3.5): above this the 4K base is upscaled and goes soft


class Camera:
    def __init__(self, base, cx, cy, zoom):
        self.base, self.cx, self.cy = base, cx, cy
        self.zoom = min(zoom, ZOOM_MAX)
        self.s = self.zoom * MAP_W / base.width     # screen px per base px

    def to_screen(self, x, y):
        return ((x - self.cx) * self.s + MAP_W / 2, (y - self.cy) * self.s + MAP_H / 2)

    def render(self):
        w, h = MAP_W / self.s, MAP_H / self.s
        box = (self.cx - w / 2, self.cy - h / 2, self.cx + w / 2, self.cy + h / 2)
        return self.base.transform((MAP_W, MAP_H), Image.EXTENT, box, Image.BICUBIC)


# ---------------------------------------------------------------- collision-aware placement
class Layout:
    """Keeps screen rects already taken (burned map labels, title card, pieces) and places new
    pieces at the first candidate offset that overlaps nothing."""
    def __init__(self, cam=None, label_boxes=(), pad=6):
        self.rects, self.pad = [], pad
        self.block(0, 0, 430, 150)                                   # title card corner
        self.block(MAP_W, 0, W, H); self.block(0, MAP_H, W, H)       # rail + subtitle band
        if cam:
            for x0, y0, x1, y1 in label_boxes:
                a, b = cam.to_screen(x0, y0); c, d = cam.to_screen(x1, y1)
                self.block(a, b, c, d)

    def block(self, x0, y0, x1, y1):
        self.rects.append((x0, y0, x1, y1))

    def free(self, r):
        p = self.pad
        if r[0] < 4 or r[1] < 4 or r[2] > MAP_W - 4 or r[3] > MAP_H - 4: return False
        return all(r[2] + p <= q[0] or q[2] + p <= r[0] or r[3] + p <= q[1] or q[3] + p <= r[1] for q in self.rects)

    def place(self, canvas, img, anchor, cands, center=False, leader=40, max_dist=200):
        r = self._place(canvas, img, anchor, cands, center, max_dist)
        x, y, w, h = r
        nx, ny = min(max(anchor[0], x + 8), x + w - 10), min(max(anchor[1], y + 8), y + h - 10)   # nearest edge point
        if leader and math.hypot(nx - anchor[0], ny - anchor[1]) > leader:
            ink_path(canvas, [(nx, ny), (anchor[0], anchor[1])], width=2, dash=(3, 4), seed=int(x))
        return r

    def _place(self, canvas, img, anchor, cands, center, max_dist):
        """cands: list of (dx, dy) offsets from anchor for the piece's top-left (or centre)."""
        w, h = img.size
        cands = list(cands) + spiral(w, h)
        for dx, dy in cands:
            x, y = anchor[0] + dx, anchor[1] + dy
            if center: x, y = x - w / 2, y - h / 2
            r = (x + 6, y + 6, x + w - 8, y + h - 8)                # ignore shadow margin
            if math.hypot(x + w / 2 - anchor[0], y + h / 2 - anchor[1]) > max_dist + max(w, h) / 2: continue
            if self.free(r):
                canvas.alpha_composite(img, (int(x), int(y))); self.block(*r); return (x, y, w, h)
        x, y = anchor[0] + cands[0][0], anchor[1] + cands[0][1]        # nothing free: first choice, flagged
        if center: x, y = x - w / 2, y - h / 2
        canvas.alpha_composite(img, (int(x), int(y))); print('  ! overlap kept for piece at', anchor)
        return (x, y, w, h)


def spiral(w, h, r0=20, r1=320, step=14):
    out = []
    for r in range(r0, r1, step):
        for k in range(16):
            a = math.radians(k * 22.5)
            out.append((r * math.cos(a) - w / 2, r * math.sin(a) - h / 2))
    return out


def around(w, h, gap=14):
    """Candidate top-left offsets for a w x h piece around a point: right, left, below, above, diagonals."""
    return [(gap, -h / 2), (-w - gap, -h / 2), (-w / 2, gap), (-w / 2, -h - gap), (gap, gap), (-w - gap, gap),
            (gap, -h - gap), (-w - gap, -h - gap), (gap * 3, -h / 2), (-w - gap * 3, -h / 2), (-w / 2, gap * 3),
            (-w / 2, -h - gap * 3), (gap * 4, gap * 3), (-w - gap * 4, gap * 3), (gap * 4, -h - gap * 3), (-w - gap * 4, -h - gap * 3)]


def text_img(text, f, col, angle=0):
    bb = f.getbbox(text)
    lay = Image.new('RGBA', (bb[2] + 20, bb[3] + 20), (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((10, 10), text, font=f, fill=col + (255,))
    return lay.rotate(angle, Image.BICUBIC, expand=True).crop(lay.rotate(angle, Image.BICUBIC, expand=True).getbbox())


# ---------------------------------------------------------------- paper primitives
def torn_poly(w, h, seed, jag=2.6, step=5, margin=0):
    rnd = random.Random(seed)
    pts = []
    def edge(x0, y0, x1, y1, nx, ny):
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) / step))
        for i in range(n):
            t = i / n
            o = rnd.uniform(-jag, jag)
            pts.append((x0 + (x1 - x0) * t + nx * o, y0 + (y1 - y0) * t + ny * o))
    m = margin
    edge(m, m, w - m, m, 0, 1); edge(w - m, m, w - m, h - m, 1, 0)
    edge(w - m, h - m, m, h - m, 0, 1); edge(m, h - m, m, m, 1, 0)
    return pts


def paper_piece(content, seed, edge=5, jag=2.6, edge_col=(252, 250, 244), shadow=True, angle=0.0):
    """content: RGBA image. Returns RGBA with white scissor edge, torn outline, soft shadow, rotated."""
    cw, ch = content.size
    pad = edge + 14
    W2, H2 = cw + 2 * pad, ch + 2 * pad
    outer = Image.new('L', (W2, H2), 0)
    ImageDraw.Draw(outer).polygon([(x + pad - edge, y + pad - edge) for x, y in torn_poly(cw + 2 * edge, ch + 2 * edge, seed, jag)], fill=255)
    inner = Image.new('L', (W2, H2), 0)
    ImageDraw.Draw(inner).polygon([(x + pad, y + pad) for x, y in torn_poly(cw, ch, seed + 7, jag * 0.6)], fill=255)
    piece = Image.new('RGBA', (W2, H2), edge_col + (0,))
    piece.putalpha(outer)
    c = Image.new('RGBA', (W2, H2), (0, 0, 0, 0)); c.paste(content, (pad, pad))
    ca = ImageChops.multiply(c.getchannel('A'), inner)
    c.putalpha(ca)
    piece = Image.alpha_composite(piece, c)
    if angle:
        piece = piece.rotate(angle, Image.BICUBIC, expand=True)
    if shadow:
        a = piece.getchannel('A')
        sh = Image.new('RGBA', piece.size, (40, 28, 16, 0))
        sh.putalpha(a.point(lambda v: v * 0.42).filter(ImageFilter.GaussianBlur(5)))
        out = Image.new('RGBA', (piece.width + 8, piece.height + 8), (0, 0, 0, 0))
        out.alpha_composite(sh, (5, 6)); out.alpha_composite(piece, (0, 0))
        return out
    return piece


def paste_c(canvas, img, cx, cy, scale=1.0, alpha=1.0):
    if scale != 1.0:
        img = img.resize((max(1, int(img.width * scale)), max(1, int(img.height * scale))), Image.LANCZOS)
    if alpha < 1.0:
        a = img.getchannel('A').point(lambda v: int(v * alpha)); img = img.copy(); img.putalpha(a)
    canvas.alpha_composite(img, (int(cx - img.width / 2), int(cy - img.height / 2)))


def paste_tl(canvas, img, x, y):
    canvas.alpha_composite(img, (int(x), int(y)))


# ---------------------------------------------------------------- collage elements
def tag_text(d, xy, text, f, fill, stroke=1):
    """Teks tag (R1): stroke 1 px sewarna isi menebalkan glif tipis ('I' Alegreya
    Sans Bold) supaya kata tidak terbaca pecah ('CONSTANTI NOPLE'). Dipakai untuk
    nama keluarga di strip kartu + tag keluarga (sans_m); font elite tidak perlu.
    stroke=0: nama keluarga di ftag() mockup4.py (vonis Skipper 2026-12-11 08:42,
    varian (a) TIPIS: sans Medium 12, stroke 0) dan di strip kartu card_with_family()
    mockup3.py (vonis Skipper 2026-12-11 11:46, perlakuan (a) yang sama: sans Medium
    11, stroke 0). Bawaan stroke=1 kini tidak dipakai nama keluarga lagi."""
    d.text(xy, text, font=f, fill=fill, stroke_width=stroke, stroke_fill=fill)


def tag(text, seed=1, size=13, bg=TERRA, fg=(250, 240, 220), angle=0.0):
    f = font('elite', size)
    bb = f.getbbox(text)
    w, h = bb[2] - bb[0] + 14, size + 10
    c = Image.new('RGBA', (w, h), bg + (255,))
    ImageDraw.Draw(c).text((7 - bb[0], (h - size) / 2 - bb[1] + 1), text, font=f, fill=fg)
    return paper_piece(c, seed, edge=0, jag=1.2, angle=angle)


def title_card(date, lines, seed=3, typed=None, width=380):
    """Merged ticker + narration card (top-left). typed = number of characters shown (None = all)."""
    f = font('serif', 30, 560)
    lh = 34
    h = 26 + lh * len(lines) + 14
    c = Image.new('RGBA', (width, h), PAPER + (255,))
    d = ImageDraw.Draw(c)
    full = '\n'.join(lines)
    shown = full if typed is None else full[:typed]
    y = 30
    for i, ln in enumerate(shown.split('\n')):
        d.text((18, y + i * lh), ln, font=f, fill=INK)
    if typed is not None and typed < len(full):          # caret
        last = shown.split('\n')[-1]; li = shown.count('\n')
        x = 18 + d.textlength(last, font=f)
        d.rectangle([x + 2, y + li * lh + 6, x + 4, y + li * lh + 32], fill=TERRA)
    card = paper_piece(c, seed, edge=0, jag=2.0)
    out = Image.new('RGBA', (card.width, card.height + 6), (0, 0, 0, 0))
    out.alpha_composite(card, (0, 6))
    # Pointer topik tanpa tanggal (map-timeline §4 butir tanggal (5); perbaikan tes 30 dtk
    # 2026-12-10 butir 4): date kosong -> TIDAK ada tag tanggal. Dulu tag terakota kosong
    # tetap ditempel (kotak merah tanpa teks, frame QC V004 uji 30 dtk Opus).
    if date:
        out.alpha_composite(tag(date, seed + 1, size=14), (14, 0))
    return out


def highlight(canvas, x0, y, x1, h=9, col=TERRA, alpha=0.55):
    lay = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.polygon([(x0, y), (x1, y - 2), (x1 + 2, y + h - 2), (x0 - 1, y + h)], fill=col + (int(255 * alpha),))
    canvas.alpha_composite(lay)


def ransom(text, seed=5, size=34):
    rnd = random.Random(seed)
    fonts = [font('serif', size, 800), font('elite', size), font('sans_b', size)]
    styles = [((29, 28, 32), (246, 239, 222)), (PAPER, INK), (TERRA, (250, 240, 220)), ((230, 222, 200), INK)]
    pieces = []
    for i, ch in enumerate(text):
        if ch == ' ':
            pieces.append(None); continue
        f = rnd.choice(fonts); bg, fg = rnd.choice(styles)
        if ch in ',.': bg, fg = PAPER, INK
        sz = int(size * rnd.uniform(0.85, 1.12))
        f = ImageFont.truetype(f.path, sz)
        try: f.set_variation_by_axes([800])
        except Exception: pass
        bb = f.getbbox(ch)
        w, h = bb[2] - bb[0] + 10, size + 14
        c = Image.new('RGBA', (w, h), bg + (255,))
        ImageDraw.Draw(c).text((5 - bb[0], (h - (bb[3] - bb[1])) / 2 - bb[1]), ch, font=f, fill=fg)
        pieces.append(paper_piece(c, seed * 31 + i, edge=0, jag=1.0, angle=rnd.uniform(-7, 7), shadow=True))
    tw = sum(p.width - 24 if p else size // 3 for p in pieces) + 24
    th = max(p.height for p in pieces if p) + 8
    out = Image.new('RGBA', (tw + 8, th), (0, 0, 0, 0))
    x = 0
    for p in pieces:
        if p is None: x += size // 3; continue
        out.alpha_composite(p, (x, int((th - p.height) / 2 + rnd.uniform(-3, 3))))
        x += p.width - 24
    return out


def marker_text(canvas, xy, text, size=22, angle=-4, col=INK):
    f = font('marker', size)
    bb = f.getbbox(text)
    lay = Image.new('RGBA', (bb[2] + 20, bb[3] + 20), (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((10, 10), text, font=f, fill=col + (255,))
    lay = lay.rotate(angle, Image.BICUBIC, expand=True)
    canvas.alpha_composite(lay, (int(xy[0]), int(xy[1])))


def ink_path(canvas, pts, width=4, col=INK, dash=None, seed=9, reveal=1.0):
    """hand-drawn marker stroke along pts (screen space); reveal 0..1 draws partial path."""
    rnd = random.Random(seed)
    dense = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 3))
        for i in range(n):
            t = i / n
            dense.append((x0 + (x1 - x0) * t + rnd.uniform(-0.5, 0.5), y0 + (y1 - y0) * t + rnd.uniform(-0.5, 0.5)))
    dense.append(pts[-1])
    dense = dense[:max(2, int(len(dense) * reveal))]
    lay = Image.new('RGBA', canvas.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if dash:
        on, off = dash; acc = 0; seg = []
        for a, b in zip(dense, dense[1:]):
            l = math.hypot(b[0] - a[0], b[1] - a[1]); acc += l
            if (acc % (on + off)) < on: d.line([a, b], fill=col + (235,), width=width)
    else:
        d.line(dense, fill=col + (235,), width=width, joint='curve')
    canvas.alpha_composite(lay)
    return dense


def bezier(p0, p1, bend=0.25, n=40):
    mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    c = (mx - dy * bend, my + dx * bend)
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p1[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p1[1]) for t in [i / n for i in range(n + 1)]]


def ink_circle(canvas, cx, cy, rx, ry, seed=4, width=4):
    rnd = random.Random(seed)
    pts = []
    for i in range(0, 400, 6):
        a = math.radians(i - 20)
        r = 1 + 0.04 * math.sin(i / 37) + rnd.uniform(-0.01, 0.01)
        pts.append((cx + rx * r * math.cos(a) * (1 + i / 4000), cy + ry * r * math.sin(a)))
    ink_path(canvas, pts, width=width, seed=seed)


def arrowhead(canvas, path, size=13, col=INK, width=4):
    (x0, y0), (x1, y1) = path[-6], path[-1]
    a = math.atan2(y1 - y0, x1 - x0)
    d = ImageDraw.Draw(canvas)
    for s in (+1, -1):
        d.line([(x1, y1), (x1 - size * math.cos(a + s * 0.5), y1 - size * math.sin(a + s * 0.5))], fill=col + (235,), width=width)


# ---------------------------------------------------------------- markers (legend symbols)
def mk_star(canvas, x, y, r=11, col=GOLD):
    d = ImageDraw.Draw(canvas)
    pts = [(x + (r if i % 2 == 0 else r * 0.45) * math.cos(math.radians(-90 + i * 36)),
            y + (r if i % 2 == 0 else r * 0.45) * math.sin(math.radians(-90 + i * 36))) for i in range(10)]
    d.polygon(pts, fill=col, outline=(60, 40, 20), width=2)


def mk_square(canvas, x, y, r=8, col=BLUE):
    ImageDraw.Draw(canvas).rectangle([x - r, y - r, x + r, y + r], fill=col, outline=(30, 40, 60), width=2)


def mk_x(canvas, x, y, r=10, col=RED):
    d = ImageDraw.Draw(canvas)
    for s in (1, -1):
        d.line([(x - r, y - s * r), (x + r, y + s * r)], fill=(60, 20, 15), width=7)
        d.line([(x - r, y - s * r), (x + r, y + s * r)], fill=col, width=4)


def pulse_ring(canvas, x, y, r, alpha=0.8, col=TERRA):
    lay = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).ellipse([x - r, y - r, x + r, y + r], outline=col + (int(255 * alpha),), width=3)
    canvas.alpha_composite(lay)


# ---------------------------------------------------------------- props (code-drawn cut-outs)
def prop(kind, size=90, seed=11, angle=0):
    s = size
    c = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    if kind == 'cog':                      # medieval cog ship
        d.polygon([(s*.08, s*.62), (s*.92, s*.62), (s*.80, s*.84), (s*.20, s*.84)], fill=(112, 72, 40))
        d.line([(s*.12, s*.70), (s*.88, s*.70)], fill=(80, 50, 28), width=2)
        d.rectangle([s*.48, s*.10, s*.52, s*.62], fill=(70, 46, 26))
        d.polygon([(s*.24, s*.16), (s*.76, s*.16), (s*.78, s*.54), (s*.22, s*.54)], fill=(240, 230, 205))
        d.rectangle([s*.24, s*.30, s*.77, s*.38], fill=TERRA)
        d.polygon([(s*.5, s*.02), (s*.66, s*.07), (s*.5, s*.11)], fill=TERRA)
    elif kind == 'crown':
        d.polygon([(s*.12, s*.75), (s*.12, s*.35), (s*.32, s*.55), (s*.5, s*.22), (s*.68, s*.55), (s*.88, s*.35), (s*.88, s*.75)], fill=(214, 160, 40), outline=(110, 70, 20))
        d.rectangle([s*.12, s*.68, s*.88, s*.80], fill=(190, 136, 30))
        for x in (.3, .5, .7): d.ellipse([s*x-4, s*.71-4, s*x+4, s*.71+4], fill=TERRA)
    elif kind == 'lions':                  # Gules, three lions passant guardant Or (Richard I great seal, 1198)
        S = 4 * s                          # draw at 4x, downsample for clean edges
        big = Image.new('RGBA', (S, S), (0, 0, 0, 0)); bd = ImageDraw.Draw(big)
        bd.polygon([(S*.10, S*.05), (S*.90, S*.05), (S*.90, S*.48), (S*.80, S*.72), (S*.5, S*.96), (S*.20, S*.72), (S*.10, S*.48)],
                   fill=(176, 30, 32), outline=(80, 16, 12), width=8)
        for yy, w in ((.12, .62), (.39, .62), (.65, .46)):
            lion(bd, S * (.5 - w / 2), S * yy, S * w)
        c = big.resize((s, s), Image.LANCZOS); d = ImageDraw.Draw(c)
    elif kind == 'coins':
        for i, (x, y) in enumerate([(.3, .62), (.55, .55), (.45, .35)]):
            d.ellipse([s*(x-.18), s*(y-.18), s*(x+.18), s*(y+.18)], fill=(200, 200, 200), outline=(90, 90, 90), width=2)
            d.ellipse([s*(x-.11), s*(y-.11), s*(x+.11), s*(y+.11)], outline=(120, 120, 120), width=2)
    bb = c.getbbox(); c = c.crop(bb)
    return paper_piece(c, seed, edge=5, jag=1.5, angle=angle)


def lion(d, x0, y0, w, col=(240, 192, 48), line=(96, 30, 14)):
    """Heraldic lion passant guardant, walking to dexter (viewer's left), head facing out. Box w x 0.62w."""
    P = lambda pts: [(x0 + w * px, y0 + w * py) for px, py in pts]
    lw = max(2, int(w / 60))
    tail = P([(.80, .26), (.88, .20), (.93, .10), (.92, .02), (.86, .00), (.89, .05), (.88, .12), (.83, .19), (.78, .22)])
    body = P([(.30, .20), (.48, .18), (.66, .20), (.80, .24), (.84, .32), (.80, .42), (.66, .40), (.46, .40), (.32, .40), (.24, .32)])
    legs = [P([(.66, .38), (.74, .40), (.76, .56), (.80, .58), (.80, .62), (.68, .62), (.70, .56)]),           # hind far
            P([(.74, .34), (.83, .36), (.86, .54), (.91, .56), (.91, .61), (.80, .61), (.81, .55)]),           # hind near
            P([(.32, .36), (.40, .38), (.40, .56), (.45, .58), (.45, .62), (.32, .62), (.34, .56)]),           # fore planted
            P([(.24, .32), (.31, .36), (.22, .46), (.14, .48), (.10, .45), (.12, .41), (.19, .42)])]          # fore raised
    for poly in [tail] + legs + [body]:
        d.polygon(poly, fill=col, outline=line, width=lw)
    # mane: spiky ring, then face
    cx, cy, r = x0 + w * .20, y0 + w * .20, w * .14
    mane = [(cx + (r * (1.0 if i % 2 == 0 else 0.78)) * math.cos(math.radians(i * 20)),
             cy + (r * (1.0 if i % 2 == 0 else 0.78)) * math.sin(math.radians(i * 20))) for i in range(18)]
    d.polygon(mane, fill=col, outline=line, width=lw)
    fr = w * .085
    d.ellipse([cx - fr, cy - fr, cx + fr, cy + fr], fill=col, outline=line, width=lw)
    e = w * .022
    for ex in (-.035, .035):
        d.ellipse([cx + w * ex - e, cy - w * .02 - e, cx + w * ex + e, cy - w * .02 + e], fill=line)
    d.line([(cx - w * .03, cy + w * .045), (cx, cy + w * .06), (cx + w * .03, cy + w * .045)], fill=line, width=lw)


def painting_cut(path, box, size, seed=21, angle=0.0):
    im = Image.open(path).convert('RGB').crop(box).resize(size, Image.LANCZOS)
    return paper_piece(im.convert('RGBA'), seed, edge=6, jag=2.4, angle=angle)


# ---------------------------------------------------------------- v6.4 chrome
def node_symbol(canvas, kind, x, y, big):
    """Rail node drawn as the legend symbol of the event's kind (shared with map markers + legend)."""
    if kind == 'capital': mk_star(canvas, x, y, 11 if big else 7)
    elif kind == 'city': mk_square(canvas, x, y, 7 if big else 5)
    elif kind == 'battle': mk_x(canvas, x, y, 8 if big else 5)
    elif kind == 'wilayah':   # K8: wilayah = titik krem 4 px (tanpa simbol legenda)
        d = ImageDraw.Draw(canvas)
        d.ellipse([x - 2, y - 2, x + 1, y + 1], fill=(252, 242, 222))
    else:
        d = ImageDraw.Draw(canvas); r = 6 if big else 4
        d.ellipse([x - r, y - r, x + r, y + r], fill=TXT, outline=(60, 50, 40), width=1)


def rail(canvas, rows, rng='1198–1210', style='v64', yoff=0.0, slap=1.0):
    """rows: (date, label, region_colour, kind). style: v64 | symbol | torn | pin | combo."""
    lay = Image.new('RGBA', canvas.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle([RAIL_X, 0, W, MAP_H], fill=RAIL + (204,))
    canvas.alpha_composite(lay); d = ImageDraw.Draw(canvas)
    d.text((RAIL_X + 16, 12), 'THE WORLD', font=font('sans_b', 14), fill=TXT)
    d.text((RAIL_X + 16, 31), rng, font=font('sans', 12), fill=(222, 210, 188))
    d.line([(RAIL_X + 16, 50), (W - 16, 50)], fill=(168, 152, 128))
    sx = RAIL_X + 20
    bottom_y = 588
    ys = [bottom_y - 22 - 44 * (len(rows) - 1 - i) + yoff for i in range(len(rows))]
    top = max(58, ys[0] - 10)
    # spine
    if style == 'combo':
        pass                                   # V4: no spine, nodes stand alone
    elif style == 'torn':
        ink_path(canvas, [(sx, top), (sx, bottom_y - 22)], width=2, col=TXT, dash=(5, 5), seed=3)
    elif style == 'pin':
        ink_path(canvas, [(sx, top), (sx + 1, (top + bottom_y) / 2), (sx, bottom_y - 22)], width=2, col=(200, 70, 50), seed=3)
    else:
        d.line([(sx, top), (sx, bottom_y - 22)], fill=(200, 184, 158), width=2)
    for i, row in enumerate(rows):
        date, label, col = row[:3]; kind = row[3] if len(row) > 3 else 'other'
        y = ys[i]; active = i == len(rows) - 1
        if y < 80: continue                      # scrolled past the list mask
        tx = sx + 18
        if active and slap <= 0: continue          # new strip not in yet
        if active and style in ('v64', 'symbol'):
            d.rectangle([RAIL_X, y - 22, W, y + 22], fill=TERRA)
        if active and style in ('torn', 'combo'):
            strip = Image.new('RGBA', (W - RAIL_X + 6, 46), TERRA + (255,))
            sd = ImageDraw.Draw(strip)
            sd.rectangle([10, 6, 13, 40], fill=col)
            sd.text((tx - RAIL_X + 6, 7), date.upper(), font=font('elite', 14), fill=(252, 242, 222))
            sd.text((tx - RAIL_X + 6, 26), label, font=font('sans_m', 12), fill=(252, 242, 222))
            p = paper_piece(strip, 77, edge=0, jag=1.6, angle=1.2, edge_col=TERRA)
            if slap != 1.0:
                p = p.resize((max(1, int(p.width * slap)), max(1, int(p.height * slap))), Image.BICUBIC)
            canvas.alpha_composite(p, (int(RAIL_X - 20 + (1 - slap) * 120), int(y - p.height / 2)))
            d = ImageDraw.Draw(canvas)
            if style == 'combo':
                d.ellipse([sx - 14, y - 14, sx + 14, y + 14], fill=(252, 242, 222), outline=(90, 40, 20), width=2); node_symbol(canvas, kind, sx, y, True)
            else:
                d.ellipse([sx - 7, y - 7, sx + 7, y + 7], fill=(252, 242, 222))
            continue
        if active and style == 'pin':
            card = Image.new('RGBA', (W - RAIL_X - 34, 42), PAPER + (255,))
            cd = ImageDraw.Draw(card)
            cd.rectangle([0, 0, 3, 42], fill=col)
            cd.text((12, 3), date, font=font('sans_b', 13), fill=INK)
            cd.text((12, 22), label, font=font('sans_m', 11), fill=INK)
            p = paper_piece(card, 78, edge=0, jag=1.4, angle=-1.5, edge_col=PAPER)
            canvas.alpha_composite(p, (sx + 6, int(y - p.height / 2)))
            d = ImageDraw.Draw(canvas)
            d.ellipse([sx - 9, y - 9, sx + 9, y + 9], fill=(150, 40, 30)); d.ellipse([sx - 6, y - 7, sx + 1, y - 1], fill=(235, 120, 95))
            continue
        # passive rows
        if style in ('v64',):
            d.rectangle([RAIL_X + 4, y - 16, RAIL_X + 7, y + 16], fill=col)
            if active: d.ellipse([sx - 8, y - 8, sx + 8, y + 8], fill=TXT)
            else:
                d.ellipse([sx - 8, y - 8, sx + 8, y + 8], fill=RAIL); d.ellipse([sx - 8, y - 8, sx + 8, y + 8], outline=TXT, width=2)
        elif style == 'pin':
            d.rectangle([RAIL_X + 4, y - 16, RAIL_X + 7, y + 16], fill=col)
            d.ellipse([sx - 4, y - 4, sx + 4, y + 4], fill=(40, 32, 26), outline=(170, 150, 120))
        else:  # symbol / torn / combo
            d.rectangle([RAIL_X + 4, y - 16, RAIL_X + 7, y + 16], fill=col)
            if style == 'torn':
                d.ellipse([sx - 4, y - 4, sx + 4, y + 4], fill=TXT)
            else:
                node_symbol(canvas, kind, sx, y, active)
            d = ImageDraw.Draw(canvas)
        d.text((tx, y - 17), date, font=font('sans_m', 13), fill=TXT)
        d.text((tx, y + 1), label, font=font('sans', 11), fill=TXT)


def bottom(canvas, *lines):
    """Pita subtitle bawah (v6.4: band 97 px, MAP_H..H). 1–2 baris: tata letak
    lama (baris ke-1 di MAP_H+16, jarak 32 px). 3 baris (penyimpangan S3:
    19 cue plan 3-baris, 2 di antaranya di rentang animatic): jarak 30 px,
    mulai MAP_H+8 — blok 82 px, tetap di dalam band (baris ke-3 berakhir
    ~MAP_H+90 < 97). Ukuran box TIDAK diubah."""
    d = ImageDraw.Draw(canvas)
    d.rectangle([0, MAP_H, W, H], fill=BAND)
    f = font('sans', 22)
    teks = [ln for ln in lines if ln]
    n = len(teks)
    if n == 0:
        y0, dy = MAP_H + 16, 32
    elif n <= 2:
        y0, dy = MAP_H + 16, 32
    else:
        y0, dy = MAP_H + 8, 30
    for i, ln in enumerate(teks):
        tw = d.textlength(ln, font=f)
        d.text(((MAP_W - tw) / 2, y0 + i * dy), ln, font=f, fill=TXT)
    lx = RAIL_X + 20
    mk_star(canvas, lx + 6, MAP_H + 24, 9); mk_square(canvas, lx + 6, MAP_H + 48, 6); mk_x(canvas, lx + 6, MAP_H + 72, 7)
    lf = font('sans_m', 14)
    for i, t in enumerate(('Capital', 'City', 'Battle')):
        d.text((lx + 24, MAP_H + 15 + i * 24), t, font=lf, fill=TXT)
