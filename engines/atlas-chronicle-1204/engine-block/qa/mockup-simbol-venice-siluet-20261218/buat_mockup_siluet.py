"""Venice fleet symbol, round 2 (Ridho 2026-12-18 09.42): solid black sailing-ship silhouette, drawn here from scratch.
Style reference only (flat black silhouettes, sails separated from the hull by a gap); no shape is traced from any stock icon.
Subject: Venetian merchant ships of 1202 (nao / cog / lateen-rigged nave): no modern yacht hull, no portholes, no motor.

Three variants, all one colour (INK) on a cream halo so they read on both light sea and beige land:
  F  nao: two masts, square mainsail + lateen mizzen, raised stern castle, pennant
  G  cog: one mast, big square sail with a small cross cut-out (crusader sail), castles fore and aft, pennant   <- simplest
  H  nave latina: two masts, two lateen sails, long low hull, raised prow

usage: python buat_mockup_siluet.py <frame_with_card.png> <frame_clean_map.png> <out_dir>
Base = a final-render frame of B1-12 (card) with the map area (x>=498) taken from a frame of the same camera without ships
(same inputs as ../mockup-simbol-venice-20261218/buat_mockup.py)."""
import sys, os
from PIL import Image, ImageDraw, ImageFilter
CARD, CLEAN, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
INK = (30, 24, 20); CREAM = (246, 239, 222); BEIGE = (222, 205, 170)
K = 8                      # supersample
PIN = (590, 268)           # Venice pin in the 1280x720 frame of B1-12

def bez(p0, p1, p2, n=14):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in [i / n for i in range(n + 1)]]

def tf(pts, cx, cy, r):
    return [(cx + x * r, cy + y * r) for x, y in pts]

def hull(kind):
    if kind == 'F':    # nao: stern castle, gentle sheer, raised stem with beak
        p = [(-1.00, -0.34), (-0.62, -0.34), (-0.62, -0.05)] + bez((-0.62, -0.05), (0.05, 0.07), (0.96, -0.20)) + [(1.14, -0.36), (1.02, -0.12)] \
            + bez((1.02, -0.12), (0.86, 0.46), (0.30, 0.48)) + [(-0.45, 0.48)] + bez((-0.45, 0.48), (-0.92, 0.42), (-1.02, -0.10))
    elif kind == 'G':  # cog: castles at both ends, deep round hull
        p = [(-1.00, -0.30), (-0.62, -0.30), (-0.62, -0.02), (0.62, -0.02), (0.62, -0.32), (1.02, -0.32), (1.04, -0.08)] \
            + bez((1.04, -0.10), (0.92, 0.50), (0.35, 0.50)) + [(-0.35, 0.50)] + bez((-0.35, 0.50), (-0.92, 0.50), (-1.02, -0.10))
    else:              # H: long low hull, raised prow
        p = [(-1.08, -0.20), (-0.80, -0.20)] + bez((-0.80, -0.20), (0.0, 0.06), (0.92, -0.10)) + [(1.16, -0.40), (1.04, -0.06)] \
            + bez((1.04, -0.06), (0.80, 0.40), (0.30, 0.40)) + [(-0.50, 0.40)] + bez((-0.50, 0.40), (-0.98, 0.34), (-1.08, -0.08))
    return p

def sails(kind):
    S = []   # list of polygons (black), masts/yards are drawn as lines separately; every sail floats ~0.16 r above the deck so a clear gap shows
    if kind == 'F':
        S.append([(-0.44, -0.96)] + bez((-0.44, -0.96), (-0.60, -0.65), (-0.50, -0.38)) + bez((-0.50, -0.38), (0.05, -0.46), (0.60, -0.38)) + bez((0.60, -0.38), (0.68, -0.65), (0.52, -0.96)))
        S.append([(-0.66, -0.86), (-0.66, -0.34), (-1.06, -0.34)])
    elif kind == 'G':
        S.append([(-0.58, -1.00)] + bez((-0.58, -1.00), (-0.72, -0.72), (-0.62, -0.40)) + bez((-0.62, -0.40), (0.0, -0.50), (0.62, -0.40)) + bez((0.62, -0.40), (0.72, -0.72), (0.58, -1.00)))
    else:
        S.append([(0.12, -1.04)] + bez((0.12, -1.04), (-0.18, -0.55), (-0.84, -0.26)) + [(0.12, -0.26)])
        S.append([(0.88, -0.80)] + bez((0.88, -0.80), (0.72, -0.50), (0.44, -0.26)) + [(0.88, -0.26)])
    return S

def spars(kind):   # (x0,y0,x1,y1,width_in_r)
    if kind == 'F': return [(0.04, -1.16, 0.04, -0.04, 0.075), (-0.64, -0.90, -0.64, -0.04, 0.06), (-0.52, -0.96, 0.60, -0.96, 0.05)]
    if kind == 'G': return [(0.0, -1.16, 0.0, -0.04, 0.08), (-0.66, -1.02, 0.66, -1.02, 0.055)]
    return [(0.12, -1.08, 0.12, -0.04, 0.07), (0.88, -0.84, 0.88, -0.04, 0.06)]

def pennant(kind):
    t = {'F': (0.04, -1.16), 'G': (0.0, -1.16), 'H': (0.12, -1.08)}[kind]
    return [t, (t[0] + 0.44, t[1] + 0.07), (t[0], t[1] + 0.15)]

def draw_ship(d, kind, cx, cy, r, col):
    d.polygon(tf(hull(kind), cx, cy, r), fill=col)
    for poly in sails(kind): d.polygon(tf(poly, cx, cy, r), fill=col)
    for x0, y0, x1, y1, w in spars(kind): d.line([(cx + x0 * r, cy + y0 * r), (cx + x1 * r, cy + y1 * r)], fill=col, width=max(2, int(w * r)))
    d.polygon(tf(pennant(kind), cx, cy, r), fill=col)
    if kind == 'F':   # bowsprit + small fore-sail triangle, helps the nao read at small size
        d.polygon(tf([(1.02, -0.30), (1.30, -0.16), (0.92, -0.10)], cx, cy, r), fill=col)

def badge(kind, w):
    """returns RGBA image of width w (ship + cream halo); height follows. Ship drawn at K x supersample."""
    r = w * K / 2.25; n_w, n_h = int(w * K * 1.12), int(w * K * 0.98)
    im = Image.new('RGBA', (n_w, n_h), (0, 0, 0, 0)); cx, cy = n_w * 0.47, n_h * 0.68
    halo = Image.new('RGBA', (n_w, n_h), (0, 0, 0, 0)); hd = ImageDraw.Draw(halo); draw_ship(hd, kind, cx, cy, r, CREAM + (255,))
    halo = halo.filter(ImageFilter.MaxFilter(2 * max(3, int(K * 0.9)) + 1)); halo = halo.filter(ImageFilter.GaussianBlur(K * 0.35))
    im.alpha_composite(halo)
    d = ImageDraw.Draw(im); draw_ship(d, kind, cx, cy, r, INK + (255,))
    if kind == 'G':   # crusader cross cut out of the sail
        cc = CREAM + (255,); lw = max(2, int(0.085 * r)); x, y = cx, cy - 0.70 * r
        d.line([(x, y - 0.30 * r), (x, y + 0.30 * r)], fill=cc, width=lw); d.line([(x - 0.21 * r, y - 0.07 * r), (x + 0.21 * r, y - 0.07 * r)], fill=cc, width=lw)
    bb = im.getbbox(); im = im.crop(bb)
    return im.resize((max(1, im.width // K), max(1, im.height // K)), Image.LANCZOS)

OPT = [('F', 'F  nao dua tiang: layar persegi + layar latin, haluan tinggi'), ('G', 'G  cog satu tiang: layar persegi berpalang salib (paling sederhana)'), ('H', 'H  nave latina: dua layar segitiga, lambung panjang rendah')]
WID = 44
base = Image.open(CARD).convert('RGB'); clean = Image.open(CLEAN).convert('RGB'); base.paste(clean.crop((498, 0, 1120, 622)), (498, 0))
def shadow(w, h):
    sh = Image.new('RGBA', (w + 8, h + 8), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([4, h - 2, w + 4, h + 7], fill=(60, 45, 30, 60)); return sh
pos = (PIN[0] - 52, PIN[1] - 4)     # left of the VENICE tag, on the lagoon edge (same spot as round 1)
sheet = []
for k, lab in OPT:
    fr = base.convert('RGBA'); b = badge(k, WID); x, y = int(pos[0] - b.width / 2), int(pos[1] - b.height / 2)
    fr.alpha_composite(shadow(b.width, b.height), (x - 4, y - 4 + 2)); fr.alpha_composite(b, (x, y))
    fr = fr.convert('RGB'); fr.save(os.path.join(OUT, 'venice-siluet-%s-1280x720.png' % k))
    sheet.append((lab, fr.crop((420, 190, 780, 350)).resize((720, 320), Image.LANCZOS)))
old = Image.open(CARD).convert('RGB').crop((420, 190, 780, 350)).resize((720, 320), Image.LANCZOS)
items = [('SEKARANG (3 kapal coklat)', old)] + sheet
S = Image.new('RGB', (720 * 2 + 30, (len(items) + 1) // 2 * (320 + 34) + 20), (30, 26, 22)); dd = ImageDraw.Draw(S)
for i, (l, c) in enumerate(items):
    x = 10 + (i % 2) * 730; y = 10 + (i // 2) * 354; S.paste(c, (x, y + 22)); dd.text((x, y + 4), l, fill=(240, 230, 210))
S.save(os.path.join(OUT, 'lembar-siluet-zoom2x.png'))
# size test: width 56/44/36/28/22 px, on beige land and on cream sea
T = Image.new('RGBA', (3 * 330, 200), BEIGE + (255,)); ImageDraw.Draw(T).rectangle([0, 100, 3 * 330, 200], fill=CREAM + (255,))
for i, (k, _) in enumerate(OPT):
    xx = i * 330 + 10
    for wd in (56, 44, 36, 28, 22):
        b = badge(k, wd); T.alpha_composite(b, (xx, 14 + (56 - b.height))); T.alpha_composite(b, (xx, 110 + (56 - b.height))); xx += wd + 8
T.convert('RGB').save(os.path.join(OUT, 'uji-ukuran-56-44-36-28-22px.png'))
print('ok', OUT)
