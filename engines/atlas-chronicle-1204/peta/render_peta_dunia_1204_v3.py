#!/usr/bin/env python3
"""Peta dunia 1204 v3 — gaya cat air (brief Skipper 2026-12-08, konsultasi Opus v3).
  1. peta-dunia-1204-plain-v3.png             : kertas polos, darat satu wash paling lembut,
                                                laut = kertas, garis batas SEMUA polity.
  2. peta-dunia-1204-event-v3.png             : + 7 wilayah event, wash warna bold berbeda + label.
  3. peta-dunia-1204-event-v3-tanpa-label.png : = (2) tanpa label event (untuk mesin video).
  4. mask-<kunci>-v3.png                      : cakupan wash per wilayah (1x, lunak).
     Mesin: frame = plain + (event_tanpa_label - plain) * k * mask ; k=1 aktif, 0.45 lampau.
Perubahan dari v2: tanpa piano-key & tanpa garis tepi globe; laut = kertas; water-lining 2 garis;
darat & event = wash cat air; pantai tinta 1 px; foxing/sepia/gosong dikurangi.
Dipertahankan: 134 polity, regex+label 7 event, M1/M2/M4, fix_ring polar, Patch C/D v2.
"""
import json, math, os, re, time, unicodedata
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageFilter

T0 = time.time()
BASE = os.path.dirname(os.path.abspath(__file__))
OUT_PLAIN = os.path.join(BASE, "peta-dunia-1204-plain-v3.png")
OUT_EVENT = os.path.join(BASE, "peta-dunia-1204-event-v3.png")
OUT_EVENT_NL = os.path.join(BASE, "peta-dunia-1204-event-v3-tanpa-label.png")
YEAR = 1204
W, H = 2560, 1440
SS = 2
CW, CH = W * SS, H * SS

# ---------------- palet v3 ----------------
PAPER     = (238, 229, 208)   # kertas (laut + margin)
LAND_WASH = (168, 184, 128)   # darat non-event: hijau zaitun teredam (tampak ~(189,197,152))
MOUNT_COL = (150, 132, 96)    # cokelat-zaitun pegunungan (BUKAN tan gurun: bentrok Ayyubid)
ICE_COL   = (232, 230, 220)   # Greenland/Antartika
MOUNT_K, RELIEF_AMP, RELIEF_EVENT = 0.55, 0.08, 0.5
SR_PATH = os.path.join(BASE, "SR_50M", "SR_50M.tif")
LAND_DENS = 0.70              # tampak ~ (209,210,181) sebelum grading
EVENT_DENS = 0.92
EVENT_COL = {
    "Angevin":    (46, 92, 168),    # kobalt
    "Byzantine":  (122, 52, 132),   # ungu Tirus
    "Ayyubid":    (214, 152, 32),   # oker emas
    "Khwarezmid": (22, 128, 118),   # teal viridian
    "Sena":       (204, 62, 108),   # rose madder
    "Great Jin":  (206, 72, 38),    # vermilion
    "Champa":     (226, 186, 24),   # kuning kadmium (hijau daun hilang di darat hijau)
}
EDGE_DARK_LAND, EDGE_DARK_EVENT = 0.16, 0.22
BORDER    = (110, 92, 72)
COAST     = (96, 84, 70)
INK       = (52, 40, 28)
HALO      = (244, 236, 216)
HATCH_PLAIN = (120, 96, 66)
ZONE_COL  = (150, 98, 58)     # umber: Kerait/Naiman (event)
ZONE_EDGE = (110, 70, 40)
GRAT_COL  = (128, 116, 96)
OCEAN_LBL = (84, 104, 114)
WATER_COL = (112, 134, 142)
CLOSE_K = 4 * SS + 1
GROW_K  = 6 * SS + 1
INNER_K = 4 * SS + 1

def log(msg):
    print(f"[{time.time() - T0:6.1f}s] {msg}", flush=True)

def TT(a):
    return [tuple(map(float, p)) for p in np.asarray(a).tolist()]

# ---------------- font ----------------
FONTS = os.path.join(BASE, "fonts")
DJ = "/usr/share/fonts/truetype/dejavu/"
def _load(path, px, wght=None):
    try:
        f = ImageFont.truetype(path, px)
        if wght is not None:
            try:
                f.set_variation_by_axes([wght])
            except Exception:
                pass
        return f
    except (OSError, TypeError):
        return None
def font(px, kind="serif-bold"):
    if kind == "serif-bold":
        f = _load(os.path.join(FONTS, "Alegreya.ttf"), px, 700) or _load(os.path.join(FONTS, "Alegreya.ttf"), px)
    elif kind in ("serif-italic", "serif"):
        f = _load(os.path.join(FONTS, "Alegreya.ttf"), px)
    elif kind == "sans-bold":
        f = _load(os.path.join(FONTS, "AlegreyaSans-Bold.ttf"), px)
    elif kind == "sans-medium":
        f = _load(os.path.join(FONTS, "AlegreyaSans-Medium.ttf"), px)
    else:
        f = _load(os.path.join(FONTS, "AlegreyaSans-Regular.ttf"), px)
    if f is not None:
        return f
    files = {"serif-bold": "DejaVuSerif-Bold.ttf", "serif": "DejaVuSerif.ttf",
             "serif-italic": "DejaVuSerif-Italic.ttf", "sans": "DejaVuSans.ttf",
             "sans-bold": "DejaVuSans-Bold.ttf", "sans-medium": "DejaVuSans.ttf"}
    for fn in (files.get(kind), "DejaVuSerif.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(DJ + fn, px)
        except (OSError, TypeError):
            continue
    return ImageFont.load_default()

# ---------------- Robinson (Snyder) ----------------
RX = np.array([1.0000, 0.9986, 0.9954, 0.9900, 0.9822, 0.9730, 0.9600, 0.9427, 0.9216,
               0.8962, 0.8679, 0.8350, 0.7986, 0.7597, 0.7186, 0.6732, 0.6213, 0.5722, 0.5322])
RY = np.array([0.0000, 0.0620, 0.1240, 0.1860, 0.2480, 0.3100, 0.3720, 0.4340, 0.4958,
               0.5571, 0.6176, 0.6769, 0.7346, 0.7903, 0.8435, 0.8936, 0.9394, 0.9761, 1.0000])
MAP_W_FINAL = 2440.0
SCALE = MAP_W_FINAL / (2 * 0.8487 * math.pi) * SS

def proj(lons, lats):
    lons = np.asarray(lons, dtype=np.float64)
    lats = np.clip(np.asarray(lats, dtype=np.float64), -90, 90)
    a = np.abs(lats)
    i = np.minimum((a // 5).astype(int), 17)
    f = (a - i * 5) / 5.0
    rx = RX[i] * (1 - f) + RX[i + 1] * f
    ry = RY[i] * (1 - f) + RY[i + 1] * f
    x = 0.8487 * np.radians(lons) * rx
    y = 1.3523 * ry * np.sign(lats)
    return np.column_stack([CW / 2 + x * SCALE, CH / 2 - y * SCALE])

def proj1(lon, lat):
    p = proj([lon], [lat])[0]
    return float(p[0]), float(p[1])

# ---------------- geometri (sama dengan v2) ----------------
def fix_ring(ring):
    pts = [(float(p[0]), float(p[1])) for p in ring]
    if len(pts) > 1 and pts[0] == pts[-1]:
        pts = pts[:-1]
    jumps = [i for i in range(len(pts)) if abs(pts[i][0] - pts[i - 1][0]) > 180]
    polar = len(jumps) % 2 == 1
    if polar:
        k = jumps[0]
        pts = pts[k:] + pts[:k]
    out = [pts[0]]
    off, prev = 0.0, pts[0][0]
    for lon, lat in pts[1:]:
        dl = lon - prev
        if dl > 180:
            off -= 360
        elif dl < -180:
            off += 360
        out.append((lon + off, lat))
        prev = lon
    if polar:
        pole = -90.0 if sum(p[1] for p in pts) < 0 else 90.0
        e_end = 180.0 if out[-1][0] > out[0][0] else -180.0
        out += [(e_end, out[-1][1]), (e_end, pole), (-e_end, pole), (-e_end, out[0][1])]
    return out

def polys_of(geom):
    if not geom:
        return []
    if geom["type"] == "Polygon":
        return [geom["coordinates"]]
    if geom["type"] == "MultiPolygon":
        return geom["coordinates"]
    return []

def ll_parts(geom):
    out = []
    for poly in polys_of(geom):
        if not poly or len(poly[0]) < 3:
            continue
        ext = np.array(fix_ring(poly[0]), dtype=np.float64)
        holes = [np.array(fix_ring(h), dtype=np.float64) for h in poly[1:] if len(h) >= 3]
        out.append((ext, holes))
    return out

def px_parts(llparts):
    out = []
    for ext, holes in llparts:
        shifts = [0.0]
        if ext[:, 0].max() > 180:
            shifts.append(-360.0)
        if ext[:, 0].min() < -180:
            shifts.append(360.0)
        for sh in shifts:
            out.append((proj(ext[:, 0] + sh, ext[:, 1]),
                        [proj(h[:, 0] + sh, h[:, 1]) for h in holes]))
    return out

def pip(lon, lat, ring):
    x, y = ring[:, 0], ring[:, 1]
    x2, y2 = np.roll(x, -1), np.roll(y, -1)
    cond = (y > lat) != (y2 > lat)
    with np.errstate(divide="ignore", invalid="ignore"):
        xin = (x2 - x) * (lat - y) / (y2 - y) + x
    return int(np.count_nonzero(cond & (lon < xin))) % 2 == 1

def contains(llparts, lon, lat):
    for ext, holes in llparts:
        if pip(lon, lat, ext) and not any(pip(lon, lat, h) for h in holes):
            return True
    return False

def fill_part(mask, e, hs, off=(0.0, 0.0), holes=True):
    if len(e) < 3:
        return
    off = np.asarray(off, dtype=np.float64)
    e = e - off
    hs = [h - off for h in hs if len(h) >= 3] if holes else []
    if not hs:
        ImageDraw.Draw(mask).polygon(e.ravel().tolist(), fill=255)
        return
    mw, mh = mask.size
    x0 = max(0, int(math.floor(e[:, 0].min())))
    y0 = max(0, int(math.floor(e[:, 1].min())))
    x1 = min(mw, int(math.ceil(e[:, 0].max())) + 1)
    y1 = min(mh, int(math.ceil(e[:, 1].max())) + 1)
    if x1 <= x0 or y1 <= y0:
        return
    tmp = Image.new("L", (x1 - x0, y1 - y0), 0)
    td = ImageDraw.Draw(tmp)
    o2 = np.array([x0, y0], dtype=np.float64)
    td.polygon((e - o2).ravel().tolist(), fill=255)
    for h in hs:
        td.polygon((h - o2).ravel().tolist(), fill=0)
    region = ImageChops.lighter(mask.crop((x0, y0, x1, y1)), tmp)
    mask.paste(region, (x0, y0))

def ring_line(d, pts, fill, width):
    P = TT(pts)
    if len(P) >= 2:
        d.line(P + [P[0]], fill=fill, width=width)

def dashed(d, pts, fill, width, dash, gap, closed=True):
    P = TT(pts)
    if closed:
        P = P + [P[0]]
    period, pos = dash + gap, 0.0
    for (x1, y1), (x2, y2) in zip(P[:-1], P[1:]):
        L = math.hypot(x2 - x1, y2 - y1)
        if L == 0:
            continue
        ux, uy = (x2 - x1) / L, (y2 - y1) / L
        s = 0.0
        while s < L:
            ph = pos % period
            if ph < dash:
                e = min(L, s + dash - ph)
                d.line([(x1 + ux * s, y1 + uy * s), (x1 + ux * e, y1 + uy * e)],
                       fill=fill, width=width)
            else:
                e = min(L, s + period - ph)
            pos += e - s
            s = e

def asc(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()

def fblur(a, s):
    p = int(3 * s) + 2
    ap = np.pad(a, p)
    ky = np.fft.fftfreq(ap.shape[0])[:, None]
    kx = np.fft.rfftfreq(ap.shape[1])[None, :]
    return np.fft.irfft2(np.fft.rfft2(ap) * np.exp(-2 * (np.pi * s) ** 2 * (ky ** 2 + kx ** 2)),
                         s=ap.shape)[p:-p, p:-p]

def upF(a, size):
    return np.asarray(Image.fromarray(a.astype(np.float32), "F").resize(size, Image.BILINEAR))

# ---------------- v3: wash cat air (1x, satuan px final) ----------------
WC_EDGE_SIGMA = 3.0
WC_WOBBLE = ((18, 0.30), (5, 0.15), (1.5, 0.08))
WC_WOBBLE_K = 0.55
WC_SOFT = 0.10
WC_BLOOM = ((60, 0.16), (20, 0.10), (6, 0.06), (0.8, 0.05))
WC_POOL_SIGMA, WC_POOL = 3.0, 0.22
WC_FRINGE = 0.25

def noise(shape, sigma, rng):
    n = fblur(rng.normal(0, 1, shape), sigma)
    return n / (n.std() + 1e-9)

def wash(m1, seed, density):
    """m1: cakupan 0..1 (H,W) -> (alpha, edge). Ambang mask-blur digoyang noise
    hanya di pita tepi; densitas = bloom + granulasi + pooling tepi."""
    A = np.zeros((H, W), np.float32)
    E = np.zeros((H, W), np.float32)
    ys, xs = np.nonzero(m1 > 0.02)
    if len(xs) == 0:
        return A, E
    pad = 48
    y0, y1 = max(0, ys.min() - pad), min(H, ys.max() + pad + 1)
    x0, x1 = max(0, xs.min() - pad), min(W, xs.max() + pad + 1)
    m = m1[y0:y1, x0:x1].astype(np.float64)
    sh = m.shape
    rng = np.random.default_rng(seed)
    soft = fblur(m, WC_EDGE_SIGMA)
    wob = sum(w * noise(sh, s, rng) for s, w in WC_WOBBLE)
    band = 4 * soft * (1 - soft)
    cov = np.clip((soft - 0.5 + WC_WOBBLE_K * wob * band) / WC_SOFT + 0.5, 0, 1)
    small = np.clip((0.5 - fblur(m, 6)) / 0.25, 0, 1)
    cov = np.maximum(cov, m * small)
    cov = np.maximum(cov, WC_FRINGE * fblur(cov, 1.5))
    dens = density * (1 + sum(w * noise(sh, s, rng) for s, w in WC_BLOOM))
    edge = np.clip((1 - fblur(cov, WC_POOL_SIGMA)) / 0.5, 0, 1) * cov
    a = np.clip(cov * (dens + WC_POOL * edge), 0, 1)
    A[y0:y1, x0:x1] = a
    E[y0:y1, x0:x1] = edge
    return A, E

def lay(base, a, e, col, dark):
    c = np.asarray(col, np.float32)
    c = c if c.ndim == 3 else c[None, None, :]
    colf = c * (1 - dark * e[..., None])
    a3 = a[..., None]
    return base * (1 - a3) + colf * a3

# ---------------- data ----------------
log("memuat Cliopatria (177 MB)...")
with open(os.path.join(BASE, "cliopatria.geojson")) as f:
    clio = json.load(f)["features"]

m4_rows = sorted(set((p["Name"], p["Type"], p["FromYear"], p["ToYear"])
                     for p in (ft["properties"] for ft in clio)
                     if re.search(r"ghur|mamluk|delhi", asc(p["Name"]))
                     and p["FromYear"] <= 1215 and p["ToYear"] >= 1190))

polities = {}
for ft in clio:
    p = ft["properties"]
    if p.get("Type") != "POLITY" or p["Name"].startswith("("):
        continue
    if not (p["FromYear"] <= YEAR <= p["ToYear"]):
        continue
    polities.setdefault(p["Name"], []).extend(ll_parts(ft["geometry"]))
del clio
log(f"polity bersih {YEAR}: {len(polities)} (target 134)")
if len(polities) != 134:
    log("PERINGATAN: jumlah polity != 134 — cek filter/snapshot")

with open(os.path.join(BASE, "ne_110m_land.geojson")) as f:
    land_ll = []
    for ft in json.load(f)["features"]:
        land_ll.extend(ll_parts(ft["geometry"]))

# ---------------- 7 polity ber-event (sama dengan v2) ----------------
EVENTS = [
    ("Byzantine",  r"^byzantine",            "Adrianople", (26.5, 41.7), (31.5, 44.2)),
    ("Champa",     r"^champa$",              "Champa",     (109.2, 13.8), (114.5, 12.0)),
    ("Great Jin",  r"great jin",             "Kaixi",      (114.0, 34.5), (116.0, 41.5)),
    ("Khwarezmid", r"khwar|khorezm|khwaraz", "Andkhud",    (65.2, 36.9), (61.0, 38.0)),
    ("Sena",       r"^sena\b|\bsena (dyn|emp|king)", "Nadia", (88.4, 23.4), (90.0, 19.2)),
    ("Angevin",    r"angevin",               "Rouen",      (1.1, 49.4), (-1.0, 46.3)),
    ("Ayyubid",    r"ayyubid",               "Fustat",     (31.2, 30.0), (30.5, 26.5)),
]
event_names, event_labels, key_by_polity = set(), [], {}
log("mencocokkan polity ber-event (nama + cek silang point-in-polygon marker v4):")
for key, pat, mname, (mlon, mlat), lab in EVENTS:
    by_name = sorted(n for n in polities if re.search(pat, asc(n)))
    by_pip = sorted(n for n, parts in polities.items() if contains(parts, mlon, mlat))
    chosen = by_name if by_name else by_pip
    status = "OK" if (by_name and set(by_name) & set(by_pip)) else "PERINGATAN"
    log(f"  {key:11s} nama={by_name}  marker {mname}={by_pip}  -> {chosen} [{status}]")
    if not chosen:
        log(f"  PERINGATAN: {key} TIDAK DITEMUKAN di data {YEAR} — tidak diwarnai")
        continue
    event_names.update(chosen)
    for n in chosen:
        key_by_polity[n] = key
    event_labels.append((chosen[0], lab))

log("M4 Delhi — baris Ghurid/Mamluk/Delhi 1190-1215 di Cliopatria:")
for r in m4_rows:
    log(f"  {r}")
delhi_hits = sorted(n for n, parts in polities.items() if contains(parts, 77.21, 28.61))
log(f"  titik Delhi (77.21, 28.61) pada {YEAR} ada di: {delhi_hits or 'TIDAK ADA POLIGON'}")
if any("ghur" in asc(n) for n in delhi_hits):
    log("  -> M4: snapshot 1204 sudah benar (Delhi = Ghurid), tidak perlu tambalan")
else:
    log("  -> M4: PERINGATAN — Delhi bukan Ghurid di snapshot ini, perlu tinjauan")

# ---------------- M1 & M2 (sama dengan v2) ----------------
SUCCESSORS = [
    ("Latin Empire", [(22.0,41.2),(24.5,42.2),(27.5,42.0),(29.9,41.6),(29.2,40.6),(27.8,39.9),
                      (26.2,38.4),(24.2,38.2),(22.6,39.3),(22.0,40.2)]),
    ("Nicaea",       [(26.4,41.0),(28.8,41.2),(30.8,40.6),(32.2,39.6),(32.0,38.2),(30.6,37.2),
                      (28.8,36.9),(27.2,37.8),(26.2,39.2)]),
    ("Trebizond",    [(34.8,41.6),(37.5,41.4),(40.0,41.2),(41.8,40.9),(41.5,40.0),(39.5,39.9),
                      (37.0,40.1),(35.0,40.7)]),
    ("Epirus",       [(19.2,41.6),(20.8,41.3),(22.2,40.6),(22.6,39.6),(21.8,38.9),(20.3,38.6),
                      (19.4,39.6),(19.1,40.6)]),
]
ZONES = [
    ("Kerait (approx.)", [(101,48.8),(104,50.0),(108,49.6),(111.5,48.3),(111,46.2),
                          (107.5,45.2),(103,45.6),(100.8,46.8)], (108.0, 54.0)),
    ("Naiman (approx.)", [(85,48.8),(88,50.6),(92.5,51.0),(97.5,50.0),(100.3,48.6),
                          (99.5,46.2),(95,45.0),(89.5,45.2),(85.5,46.8)], (90.0, 51.5)),
]

def ll_ring_px(ring):
    a = np.array(ring, dtype=np.float64)
    return proj(a[:, 0], a[:, 1])

# ---------------- proyeksi + mask (sama dengan v2) ----------------
log("memproyeksikan + membangun mask...")
land_px = px_parts(land_ll)
pol_px = {n: px_parts(parts) for n, parts in polities.items()}

lats = np.linspace(-90, 90, 361)
GLOBE = np.vstack([proj(np.full_like(lats, -180.0), lats),
                   proj(np.full_like(lats, 180.0), lats[::-1])])
GLOBE_MASK = Image.new("L", (CW, CH), 0)
ImageDraw.Draw(GLOBE_MASK).polygon(GLOBE.ravel().tolist(), fill=255)

pol_bb = {n: [(e[:, 0].min(), e[:, 1].min(), e[:, 0].max(), e[:, 1].max()) for e, _ in p]
          for n, p in pol_px.items()}
LAND_MASK = Image.new("L", (CW, CH), 0)
for e, hs in land_px:
    fill_part(LAND_MASK, e, hs, holes=False)
LAND_MASK = ImageChops.multiply(LAND_MASK, GLOBE_MASK)
OCEAN_ONLY = ImageChops.multiply(ImageChops.invert(LAND_MASK), GLOBE_MASK)
INNER = LAND_MASK.filter(ImageFilter.MinFilter(INNER_K))

def clean_polity_mask(name):
    parts = pol_px[name]
    allp = np.vstack([e for e, _ in parts])
    pad = 20 * SS
    x0 = max(0, int(allp[:, 0].min()) - pad)
    y0 = max(0, int(allp[:, 1].min()) - pad)
    x1 = min(CW, int(allp[:, 0].max()) + pad)
    y1 = min(CH, int(allp[:, 1].max()) + pad)
    size, off = (x1 - x0, y1 - y0), (x0, y0)
    own_h, own_e, others = (Image.new("L", size, 0) for _ in range(3))
    for e, hs in parts:
        fill_part(own_h, e, hs, off)
        fill_part(own_e, e, hs, off, holes=False)
    for n2, p2 in pol_px.items():
        if n2 == name:
            continue
        for (e, hs), (a, b, c, d_) in zip(p2, pol_bb[n2]):
            if c < x0 or a > x1 or d_ < y0 or b > y1:
                continue
            fill_part(others, e, hs, off)
    core = own_e.filter(ImageFilter.MaxFilter(CLOSE_K)).filter(ImageFilter.MinFilter(CLOSE_K))
    enclave = ImageChops.multiply(ImageChops.subtract(own_e, own_h), others)
    margin = ImageChops.subtract(ImageChops.subtract(core.filter(ImageFilter.MaxFilter(GROW_K)), core), others)
    m = ImageChops.multiply(ImageChops.lighter(ImageChops.subtract(core, enclave), margin),
                            LAND_MASK.crop((x0, y0, x1, y1)))
    full = Image.new("L", (CW, CH), 0)
    full.paste(m, (x0, y0))
    return ImageChops.multiply(full, GLOBE_MASK)

polity_masks = {n: clean_polity_mask(n) for n in sorted(event_names)}

_yy, _xx = np.ogrid[0:CH, 0:CW]
HATCH = Image.fromarray(((((_xx + _yy) % (9 * SS)) < (2 * SS)) * 255).astype(np.uint8), "L")
del _yy, _xx
_succ_px = [(n, ll_ring_px(r)) for n, r in SUCCESSORS]
ERODED = INNER

# v3: water-lining 2 garis (6 & 13 px)
Q = 4
Lq = np.asarray(LAND_MASK.resize((CW // Q, CH // Q), Image.BILINEAR), np.float32) / 255
lines = np.zeros((CH, CW), np.float32)
for dist, a in ((6, .30), (13, .16)):
    sq = dist * SS / Q / 1.2816
    b = upF(fblur(Lq, sq), (CW, CH))
    slope = 0.1755 / (sq * Q)
    lines = np.maximum(lines, a * np.clip(1 - np.abs(b - 0.1) / (slope * 0.55 * SS), 0, 1))
WATER_MASK = Image.fromarray((lines * np.asarray(OCEAN_ONLY, np.float32) / 255 * 255).astype(np.uint8))
del Lq, lines, b

# ---------------- v3: lapisan cat air (1x) ----------------
def to1x(m):
    return np.asarray(m.resize((W, H), Image.BOX), np.float32) / 255

def relief_fields(a_land):
    """SR_50M equirect -> Robinson 1x. Return S (bayangan, satuan sigma) dan RUG (0..1)."""
    if not os.path.exists(SR_PATH):
        log(f"PERINGATAN: {SR_PATH} tidak ada — relief dimatikan (darat hijau rata)")
        z = np.zeros((H, W), np.float32)
        return z, z
    Image.MAX_IMAGE_PIXELS = None
    im = Image.open(SR_PATH).convert("L")
    im = im.resize((im.width // 3, im.height // 3), Image.BOX)   # ~10 px/derajat, anti-alias
    sr = np.asarray(im, np.float32)
    sh, sw = sr.shape
    s1 = SCALE / SS
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
    Y = (H / 2 - (yy + 0.5)) / s1 / 1.3523
    lat_abs = np.interp(np.clip(np.abs(Y), 0, 1), RY, np.arange(19) * 5.0)
    rx = np.interp(lat_abs, np.arange(19) * 5.0, RX)
    lat = np.sign(Y) * lat_abs
    lon = np.degrees(((xx + 0.5) - W / 2) / s1 / (0.8487 * rx))
    inside = (np.abs(lon) <= 180) & (np.abs(Y) <= 1)
    col = np.clip((lon + 180) / 360 * sw - 0.5, 0, sw - 1)
    row = np.clip((90 - lat) / 180 * sh - 0.5, 0, sh - 1)
    c0, r0 = np.floor(col).astype(int), np.floor(row).astype(int)
    c1, r1 = np.minimum(c0 + 1, sw - 1), np.minimum(r0 + 1, sh - 1)
    fc, fr = col - c0, row - r0
    v = (sr[r0, c0] * (1 - fc) + sr[r0, c1] * fc) * (1 - fr) + \
        (sr[r1, c0] * (1 - fc) + sr[r1, c1] * fc) * fr
    v = np.where(inside, v, np.nan)
    sel = (a_land > 0.6) & inside
    S = (v - np.nanmedian(v[sel])) / (np.nanstd(v[sel]) + 1e-6)
    S = np.nan_to_num(np.clip(S, -2.5, 2.5)).astype(np.float32)
    RUG = np.clip((fblur(np.abs(S), 4) - 0.4) / 1.0, 0, 1).astype(np.float32)
    log(f"relief: SR {sw}x{sh}, median darat={np.nanmedian(v[sel]):.0f}")
    return S, RUG

def ice_1x():
    sel = [(e, h) for e, h in land_ll
           if e[:, 1].mean() < -60 or (e[:, 1].min() > 59 and -60 < e[:, 0].mean() < -25)]
    m = Image.new("L", (CW, CH), 0)
    for e, hs in px_parts(sel):
        fill_part(m, e, hs, holes=False)
    return np.clip(fblur(to1x(ImageChops.multiply(m, GLOBE_MASK)), 2), 0, 1).astype(np.float32)

def land_color(RUG, ice):
    k = (MOUNT_K * RUG)[..., None]
    c = np.asarray(LAND_WASH, np.float32) * (1 - k) + np.asarray(MOUNT_COL, np.float32) * k
    i = (0.85 * ice)[..., None]
    return c * (1 - i) + np.asarray(ICE_COL, np.float32) * i

def relief(arr, w):
    return arr * (1 + RELIEF_AMP * S * w)[..., None]

log("cat air: wash darat...")
a_land, e_land = wash(to1x(LAND_MASK), 1204, LAND_DENS)
S, RUG = relief_fields(a_land)
land_col = land_color(RUG, ice_1x())
plain1 = np.empty((H, W, 3), np.float32)
plain1[:] = PAPER
plain1 = lay(plain1, a_land, e_land, land_col, EDGE_DARK_LAND)
event1 = plain1.copy()
wash_alpha = {}
for i, n in enumerate(sorted(event_names)):
    key = key_by_polity[n]
    log(f"cat air: wash event {key} {EVENT_COL[key]}")
    a, e = wash(to1x(polity_masks[n]), 2000 + i, EVENT_DENS)
    event1 = lay(event1, a, e, EVENT_COL[key], EDGE_DARK_EVENT)
    wash_alpha[n] = a
ev_any = np.clip(sum(wash_alpha.values()), 0, 1)
plain1 = relief(plain1, a_land)
event1 = relief(event1, a_land * (1 - (1 - RELIEF_EVENT) * ev_any))
del e_land

# ---------------- label samudra, grading kertas ----------------
def _ocean_labels(d):
    f = font(24 * SS, "serif")          # kapital serif renggang ala ASTALIA; warna slate tetap
    sp = 7 * SS
    for text, (lon, lat) in (("ATLANTIC", (-38, 22)), ("PACIFIC", (-140, 5)),
                             ("PACIFIC", (162, 15)), ("INDIAN", (78, -25)),
                             ("SOUTHERN", (20, -57))):
        cx, cy = proj1(lon, lat)
        widths = [d.textlength(ch, font=f) for ch in text]
        total = sum(widths) + sp * (len(text) - 1)
        x = cx - total / 2
        for ch, wch in zip(text, widths):
            d.text((x, cy), ch, font=f, fill=OCEAN_LBL, anchor="lm")
            x += wch + sp

def _paper_grade(arr):
    """Tekstur kertas tetap; foxing 10 tipis, sepia 8%, tepi gosong 0.18/120 px.
    Seed tetap -> tekstur identik di semua output (syarat rumus mesin)."""
    rng = np.random.default_rng(1204)
    mot = np.zeros((H, W), np.float32)
    for (gw, gh), wt in (((8, 5), .5), ((32, 18), .3), ((128, 72), .2)):
        g = rng.uniform(-1, 1, (gh, gw)).astype(np.float32)
        mot += wt * np.asarray(Image.fromarray(g, "F").resize((W, H), Image.BILINEAR))
    arr *= (1 + 0.04 * mot)[..., None]
    fib = np.repeat(rng.normal(0, 1, (H, 1)).astype(np.float32), W, axis=1)
    arr *= (1 + 0.012 * fib)[..., None]
    arr += rng.normal(0, 3.2, (H, W, 1)).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    tint = np.array([0.35, 0.6, 1.0], dtype=np.float32)
    for _ in range(10):
        cx, cy = rng.uniform(0, W), rng.uniform(0, H)
        r = rng.uniform(10, 60)
        amp = rng.uniform(0.03, 0.07)
        dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
        body = np.clip(1 - dist, 0, 1) ** 2
        ring = np.clip(1 - np.abs(dist - 0.9) / 0.15, 0, 1)
        arr *= (1 - (amp * (body + 0.6 * ring))[..., None] * tint)
    lum = arr.mean(axis=2, keepdims=True)
    arr = arr * 0.92 + lum * np.array([1.07, 0.95, 0.76], dtype=np.float32) * 0.08
    d_edge = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy))
    ef = 0.18 * np.clip((120 - d_edge) / 120, 0, 1)
    arr *= (1 - ef[..., None] * np.array([0.6, 0.8, 1.0], dtype=np.float32))
    return arr

ROSE_LL, ROSE_R = (-125.0, -38.0), 70 * SS
RHUMB = False   # garis rhumb Plasse: default MATI (risiko terbaca sebagai rute saat zoom)

def _compass(img):
    cx, cy = proj1(*ROSE_LL)
    if RHUMB:
        rl = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
        rd = ImageDraw.Draw(rl)
        for k in range(16):
            t = math.radians(k * 22.5)
            rd.line([(cx, cy), (cx + 3000 * SS * math.sin(t), cy - 3000 * SS * math.cos(t))],
                    fill=GRAT_COL + (45,), width=SS)
        rl.putalpha(ImageChops.multiply(rl.getchannel("A"), OCEAN_ONLY))
        img = Image.alpha_composite(img, rl)
    ov = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    R = ROSE_R
    d.ellipse([cx - .62 * R, cy - .62 * R, cx + .62 * R, cy + .62 * R], outline=INK + (200,), width=SS)
    for k in (1, 3, 5, 7, 0, 2, 4, 6):            # interkardinal dulu, kardinal di atasnya
        t = math.radians(k * 45)
        r, w = (R if k % 2 == 0 else .6 * R), .13 * R
        tip = (cx + r * math.sin(t), cy - r * math.cos(t))
        lft = (cx + w * math.sin(t - math.pi / 2), cy - w * math.cos(t - math.pi / 2))
        rgt = (cx + w * math.sin(t + math.pi / 2), cy - w * math.cos(t + math.pi / 2))
        d.polygon([(cx, cy), lft, tip], fill=INK + (230,))
        d.polygon([(cx, cy), rgt, tip], fill=HALO + (230,), outline=INK + (230,))
    d.text((cx, cy - R - 6 * SS), "N", font=font(20 * SS, "serif-bold"), fill=INK + (255,), anchor="ms")
    return Image.alpha_composite(img, ov)

# ---------------- render ----------------
def render(base1, mode, labels=True):
    ev = (mode == "event")
    img = Image.fromarray(np.clip(base1, 0, 255).astype(np.uint8), "RGB") \
               .resize((CW, CH), Image.BICUBIC).convert("RGBA")
    # graticule: 90 di kertas, 40 di darat
    gs = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    gl = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    for layer, al in ((gs, 90), (gl, 40)):
        dd = ImageDraw.Draw(layer)
        for lon in range(-180, 181, 30):
            ll = np.linspace(-90, 90, 181)
            dd.line(TT(proj(np.full_like(ll, lon), ll)), fill=GRAT_COL + (al,), width=SS)
        for lat in (-60, -30, 0, 30, 60):
            lo = np.linspace(-180, 180, 361)
            dd.line(TT(proj(lo, np.full_like(lo, lat))), fill=GRAT_COL + (al,), width=SS)
        for lat in (23.44, -23.44, 66.56, -66.56):
            lo = np.linspace(-180, 180, 361)
            dashed(dd, proj(lo, np.full_like(lo, lat)), GRAT_COL + (al,),
                   width=SS, dash=10 * SS, gap=6 * SS)
    gs.putalpha(ImageChops.multiply(gs.getchannel("A"), OCEAN_ONLY))
    gl.putalpha(ImageChops.multiply(gl.getchannel("A"), LAND_MASK))
    img = Image.alpha_composite(img, Image.alpha_composite(gs, gl))
    img.paste(WATER_COL, mask=WATER_MASK)
    img = _compass(img)

    # M2: zona perkiraan
    for name, ring, _lab in ZONES:
        zm = Image.new("L", (CW, CH), 0)
        zp = ll_ring_px(ring)
        ImageDraw.Draw(zm).polygon(zp.ravel().tolist(), fill=255)
        zm = ImageChops.multiply(zm, LAND_MASK)
        if ev:
            img.paste(ZONE_COL, mask=zm.point(lambda v: v * 60 // 255))
        img.paste(ZONE_COL if ev else HATCH_PLAIN, mask=ImageChops.multiply(zm, HATCH))
        dashed(ImageDraw.Draw(img), zp, ZONE_EDGE if ev else INK,
               width=2 * SS, dash=8 * SS, gap=5 * SS)

    # batas polity (Patch D) + pantai tipis 1 px
    ov = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for parts in pol_px.values():
        for e, hs in parts:
            ring_line(od, e, BORDER + (200,), SS)
            for h in hs:
                ring_line(od, h, BORDER + (200,), SS)
    ov.putalpha(ImageChops.multiply(ov.getchannel("A"), INNER))
    oc = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    ocd = ImageDraw.Draw(oc)
    for e, hs in land_px:
        ring_line(ocd, e, COAST + (150,), SS)
        for h in hs:
            ring_line(ocd, h, COAST + (150,), SS)
    oc.putalpha(ImageChops.multiply(oc.getchannel("A"), GLOBE_MASK))
    ov = Image.alpha_composite(ov, oc).filter(ImageFilter.GaussianBlur(0.35 * SS))
    img = Image.alpha_composite(img, ov)

    # M1: partisi Bizantium
    ov = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for _n, p in _succ_px:
        dashed(od, p, HALO + (220,), width=4 * SS, dash=7 * SS, gap=5 * SS)
        dashed(od, p, INK + (255,), width=2 * SS, dash=7 * SS, gap=5 * SS)
    ov.putalpha(ImageChops.multiply(ov.getchannel("A"), ERODED))
    img = Image.alpha_composite(img, ov)
    d = ImageDraw.Draw(img)
    # v3: tanpa garis tepi globe, tanpa bingkai piano-key

    f_lab = font(19 * SS, "serif-bold")
    f_it = font(17 * SS, "serif-italic")
    f_small = font(15 * SS, "serif")
    for name, _r, (llon, llat) in ZONES:
        d.text(proj1(llon, llat), name, font=f_it, fill=INK, anchor="mm",
               stroke_width=2 * SS, stroke_fill=HALO)
    xr, yr = proj1(-12.0, 36.5)
    d.text((xr, yr - 3 * SS), "Byzantium partitioned, 1204", font=f_it, fill=INK,
           anchor="rs", stroke_width=2 * SS, stroke_fill=HALO)
    d.text((xr, yr + 3 * SS), "borders approximate", font=f_small, fill=INK,
           anchor="ra", stroke_width=2 * SS, stroke_fill=HALO)
    ex, ey = proj1(22.5, 39.2)
    dashed(d, np.array([[xr + 8 * SS, yr], [ex, ey]]), INK, width=SS,
           dash=3 * SS, gap=3 * SS, closed=False)
    d.ellipse([ex - 4 * SS, ey - 4 * SS, ex + 4 * SS, ey + 4 * SS], fill=INK)
    if ev and labels:
        for name, (llon, llat) in event_labels:
            d.text(proj1(llon, llat), name, font=f_lab, fill=INK, anchor="mm",
                   stroke_width=2 * SS, stroke_fill=HALO)
    _ocean_labels(d)
    attr = ("Map data: Cliopatria (Seshat Global History Databank), CC BY 4.0 · "
            "Coastlines: Natural Earth (public domain) · Byzantine partition 1204 after "
            "Wikimedia \u201cByzantium1204-en.svg\u201d (Odejea), CC BY-SA 3.0 \u2014 approximate")
    d.text((CW - 30 * SS, CH - 28 * SS), attr, font=font(13 * SS, "serif"),
           fill=(90, 74, 54), anchor="rs")

    out = img.convert("RGB").resize((W, H), Image.LANCZOS)
    arr = _paper_grade(np.asarray(out).astype(np.float32))
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

results = {}
for mode, base1, lab, path in (("plain", plain1, True, OUT_PLAIN),
                               ("event", event1, True, OUT_EVENT),
                               ("event", event1, False, OUT_EVENT_NL)):
    log(f"render {os.path.basename(path)}...")
    im = render(base1, mode, labels=lab)
    im.save(path, optimize=True)
    results[path] = im
    log(f"  tersimpan {path} {im.size}")

for n, a in wash_alpha.items():
    slug = re.sub(r"[^a-z0-9]+", "-", key_by_polity[n].lower()).strip("-")
    m = (np.clip(a / 0.05, 0, 1) * 255).astype(np.uint8)
    Image.fromarray(m, "L").save(os.path.join(BASE, f"mask-{slug}-v3.png"), optimize=True)
    log(f"  mask tersimpan mask-{slug}-v3.png")

# warna tampak terukur (setelah grading)
ev_arr = np.asarray(results[OUT_EVENT_NL], np.float32)
pl_arr = np.asarray(results[OUT_PLAIN], np.float32)
any_ev = np.zeros((H, W), bool)
for n, a in wash_alpha.items():
    any_ev |= a > 0.05
    sel = a > 0.6
    act = ev_arr[sel].mean(0)
    past = (pl_arr[sel] * 0.55 + ev_arr[sel] * 0.45).mean(0)
    log(f"  tampak {key_by_polity[n]:11s} aktif={tuple(int(v) for v in act)} "
        f"lampau(0.45)={tuple(int(v) for v in past)}")
sel = (a_land > 0.6) & ~any_ev
log(f"  tampak darat non-event={tuple(int(v) for v in pl_arr[sel].mean(0))}")
sel = to1x(OCEAN_ONLY) > 0.99
log(f"  tampak kertas/laut={tuple(int(v) for v in pl_arr[sel].mean(0))}")
log(f"polity diwarnai (event): {sorted(event_names)}")
log("SELESAI")
