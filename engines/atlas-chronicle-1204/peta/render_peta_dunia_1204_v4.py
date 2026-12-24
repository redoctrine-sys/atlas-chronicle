#!/usr/bin/env python3
"""Peta dunia 1204 v4 — gaya cat air, 4K, border sembunyi (konsultasi Opus border 2026-12-08).
  1. peta-dunia-1204-plain-v4.png             : kertas polos, darat wash hijau + relief,
                                                laut = kertas, TANPA garis border/M1/M2.
  2. peta-dunia-1204-event-v4.png             : + 8 wilayah event, wash warna bold + label.
  3. peta-dunia-1204-event-v4-tanpa-label.png : = (2) tanpa label event (untuk mesin video).
  4. peta-dunia-1204-referensi-border-v4.png  : plain + border+M1+M2 tampil (gaya v3),
                                                untuk ukur BORDER_tampak.
  5. garis-v4/<slug>.png + indeks.json        : mask garis border per polity (1x, L)
                                                + tetangga (untuk mesin video).
  6. overlay-m1-v4.png / overlay-m2-v4.png   : RGBA transparan 1x (partisi Bizantium
                                                dan zona Kerait/Naiman).
  7. mask-<kunci>-v4.png                      : cakupan wash per wilayah (1x, lunak).
  8. peta-dunia-1204-label-v4.png             : RGBA, HANYA label polity event + halo
                                                (B3 Opus 2026-12-09); komposit dengan
                                                (3) sama dengan (2), selisih maks <= 2 LSB.
     Mesin: F0 = plain + (event_nl - plain) * k * mask ; k=1 aktif, 0.45 lampau.
     Border: b_e = smoothstep((k_e-0.45)/0.55); A = max_i[G_i * max_e(w_ie*b_e)] * 0.78;
     F1 = F0 + (BORDER_tampak - F0) * A ; F = over(over(F1, M1, b_Byz), M2, b_Mongol).
Perubahan dari v3: resolusi 4K (3840x2160, K=1.5); border/M1/M2 tidak tampil
di peta dasar, hanya muncul saat dibutuhkan (polity aktif + tetangga).
Dipertahankan: 134 polity, regex+label 7 event, M1/M2/M4, fix_ring polar,
Patch C/D v2, wash cat air, relief SR_50M, mawar kompas, label samudra serif.
"""
import gc
import json, math, os, re, time, unicodedata
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageFilter

T0 = time.time()
BASE = os.path.dirname(os.path.abspath(__file__))
OUT_PLAIN = os.path.join(BASE, "peta-dunia-1204-plain-v4.png")
OUT_REF = os.path.join(BASE, "peta-dunia-1204-referensi-border-v4.png")
GARIS_DIR = os.path.join(BASE, "garis-v4")
OUT_M1 = os.path.join(BASE, "overlay-m1-v4.png")
OUT_M2 = os.path.join(BASE, "overlay-m2-v4.png")
OUT_EVENT = os.path.join(BASE, "peta-dunia-1204-event-v4.png")
OUT_EVENT_NL = os.path.join(BASE, "peta-dunia-1204-event-v4-tanpa-label.png")
OUT_LABEL = os.path.join(BASE, "peta-dunia-1204-label-v4.png")   # B3: lapisan label saja
OUT_PLAIN_BORDERLESS = os.path.join(BASE, "peta-dunia-1204-plain-v4-borderless.png")
OUT_EVENT_BORDERLESS = os.path.join(BASE, "peta-dunia-1204-event-v4-borderless.png")
YEAR = 1204
W, H = 3840, 2160
SS = 2
K = W / 2560.0            # skala desain vs v3 (1.5x)
U = SS * K                # satuan ukuran desain (px 2x), = 3.0
UW = int(round(U))        # lebar garis (int), = 3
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
    "Song":       (34, 110, 60),    # hijau hutan gelap (baru 2026-12-09: wilayah ke-8)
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
CLOSE_K = int(4 * U + 1)
GROW_K  = int(6 * U + 1)
INNER_K = int(4 * U + 1)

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
    px = int(round(px))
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
MAP_W_FINAL = 2440.0 * K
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
    width = int(round(width))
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
WC_EDGE_SIGMA = 3.0 * K
WC_WOBBLE = ((18 * K, 0.30), (5 * K, 0.15), (1.5 * K, 0.08))
WC_WOBBLE_K = 0.55
WC_SOFT = 0.10
WC_BLOOM = ((60 * K, 0.16), (20 * K, 0.10), (6 * K, 0.06), (0.8 * K, 0.05))
WC_POOL_SIGMA, WC_POOL = 3.0 * K, 0.22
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
    pad = int(48 * K)
    y0, y1 = max(0, ys.min() - pad), min(H, ys.max() + pad + 1)
    x0, x1 = max(0, xs.min() - pad), min(W, xs.max() + pad + 1)
    m = m1[y0:y1, x0:x1].astype(np.float64)
    sh = m.shape
    rng = np.random.default_rng(seed)
    soft = fblur(m, WC_EDGE_SIGMA)
    wob = sum(w * noise(sh, s, rng) for s, w in WC_WOBBLE)
    band = 4 * soft * (1 - soft)
    cov = np.clip((soft - 0.5 + WC_WOBBLE_K * wob * band) / WC_SOFT + 0.5, 0, 1)
    small = np.clip((0.5 - fblur(m, 6 * K)) / 0.25, 0, 1)
    cov = np.maximum(cov, m * small)
    cov = np.maximum(cov, WC_FRINGE * fblur(cov, 1.5 * K))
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

# ---------------- 8 polity ber-event (sama dengan v2 + Song 2026-12-09) ----------------
EVENTS = [
    ("Byzantine",  r"^byzantine",            "Adrianople", (26.5, 41.7), (31.5, 44.2)),
    ("Champa",     r"^champa$",              "Champa",     (109.2, 13.8), (114.5, 12.0)),
    ("Great Jin",  r"great jin",             "Kaixi",      (114.0, 34.5), (116.0, 41.5)),
    ("Khwarezmid", r"khwar|khorezm|khwaraz", "Andkhud",    (65.2, 36.9), (61.0, 38.0)),
    ("Sena",       r"^sena\b|\bsena (dyn|emp|king)", "Nadia", (88.4, 23.4), (90.0, 19.2)),
    ("Angevin",    r"angevin",               "Rouen",      (1.1, 49.4), (-1.0, 46.3)),
    ("Ayyubid",    r"ayyubid",               "Fustat",     (31.2, 30.0), (30.5, 26.5)),
    ("Song",       r"southern song",         "Hangzhou",   (120.17, 30.25), (101.5, 30.5)),
]
# Nama tampil label event = nama polity Cliopatria APA ADANYA, KECUALI ejaan yang
# diperbaiki di sini (Fase A 2026-12-11, review Opus v4 segmen-01 T6): data
# Cliopatria menulis "Chámpa" (aksen), ejaan lazim + VO V072 adalah "Champa".
# Override HANYA tampilan label (kunci/warna/mask tetap "Champa"); polity lain
# tidak diubah (Byzantine Empire, Great Jin, Khwarezmid Empire, Sena Dynasty,
# Angevin Empire, Ayyubid Sultanate, Southern Song tetap nama datanya).
LABEL_TAMPIL = {"Chámpa": "Champa"}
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
    event_labels.append((LABEL_TAMPIL.get(chosen[0], chosen[0]), lab))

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
    pad = int(20 * U)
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

_yy, _xx = np.ogrid[0:CH, 0:CW]
HATCH = Image.fromarray(((((_xx + _yy) % (9 * U)) < (2 * U)) * 255).astype(np.uint8), "L")
del _yy, _xx
_succ_px = [(n, ll_ring_px(r)) for n, r in SUCCESSORS]
ERODED = INNER

# v3: water-lining 2 garis (6 & 13 px)
Q = 4
Lq = np.asarray(LAND_MASK.resize((CW // Q, CH // Q), Image.BILINEAR), np.float32) / 255
lines = np.zeros((CH, CW), np.float32)
for dist, a in ((6, .30), (13, .16)):
    sq = dist * U / Q / 1.2816
    b = upF(fblur(Lq, sq), (CW, CH))
    slope = 0.1755 / (sq * Q)
    lines = np.maximum(lines, a * np.clip(1 - np.abs(b - 0.1) / (slope * 0.55 * U), 0, 1))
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
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    Y = (H / 2 - (yy + 0.5)) / s1 / 1.3523
    lat_abs = np.interp(np.clip(np.abs(Y), 0, 1), RY, np.arange(19) * 5.0).astype(np.float32)
    rx = np.interp(lat_abs, np.arange(19) * 5.0, RX).astype(np.float32)
    lat = (np.sign(Y) * lat_abs).astype(np.float32)
    lon = np.degrees(((xx + 0.5) - W / 2) / s1 / (0.8487 * rx)).astype(np.float32)
    inside = (np.abs(lon) <= 180) & (np.abs(Y) <= 1)
    col = np.clip((lon + 180) / 360 * sw - 0.5, 0, sw - 1)
    row = np.clip((90 - lat) / 180 * sh - 0.5, 0, sh - 1)
    c0, r0 = np.floor(col).astype(int), np.floor(row).astype(int)
    c1, r1 = np.minimum(c0 + 1, sw - 1), np.minimum(r0 + 1, sh - 1)
    fc, fr = col - c0, row - r0
    v = ((sr[r0, c0] * (1 - fc) + sr[r0, c1] * fc) * (1 - fr) + \
        (sr[r1, c0] * (1 - fc) + sr[r1, c1] * fc) * fr).astype(np.float32)
    v = np.where(inside, v, np.nan)
    sel = (a_land > 0.6) & inside
    S = (v - np.nanmedian(v[sel])) / (np.nanstd(v[sel]) + 1e-6)
    S = np.nan_to_num(np.clip(S, -2.5, 2.5)).astype(np.float32)
    RUG = np.clip((fblur(np.abs(S), 4 * K) - 0.4) / 1.0, 0, 1).astype(np.float32)
    log(f"relief: SR {sw}x{sh}, median darat={np.nanmedian(v[sel]):.0f}")
    return S, RUG

def ice_1x():
    sel = [(e, h) for e, h in land_ll
           if e[:, 1].mean() < -60 or (e[:, 1].min() > 59 and -60 < e[:, 0].mean() < -25)]
    m = Image.new("L", (CW, CH), 0)
    for e, hs in px_parts(sel):
        fill_part(m, e, hs, holes=False)
    return np.clip(fblur(to1x(ImageChops.multiply(m, GLOBE_MASK)), 2 * K), 0, 1).astype(np.float32)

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
gc.collect()
polity_masks = {n: clean_polity_mask(n) for n in sorted(event_names)}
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
    f = font(24 * U, "serif")          # kapital serif renggang ala ASTALIA; warna slate tetap
    sp = 7 * U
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
        r = rng.uniform(10 * K, 60 * K)
        amp = rng.uniform(0.03, 0.07)
        dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
        body = np.clip(1 - dist, 0, 1) ** 2
        ring = np.clip(1 - np.abs(dist - 0.9) / 0.15, 0, 1)
        arr *= (1 - (amp * (body + 0.6 * ring))[..., None] * tint)
    lum = arr.mean(axis=2, keepdims=True)
    arr = arr * 0.92 + lum * np.array([1.07, 0.95, 0.76], dtype=np.float32) * 0.08
    d_edge = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy))
    ef = 0.18 * np.clip((120 * K - d_edge) / (120 * K), 0, 1)
    arr *= (1 - ef[..., None] * np.array([0.6, 0.8, 1.0], dtype=np.float32))
    return arr

ROSE_LL, ROSE_R = (-125.0, -38.0), 70 * U
RHUMB = False   # garis rhumb Plasse: default MATI (risiko terbaca sebagai rute saat zoom)

def _compass(img):
    cx, cy = proj1(*ROSE_LL)
    if RHUMB:
        rl = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
        rd = ImageDraw.Draw(rl)
        for k in range(16):
            t = math.radians(k * 22.5)
            rd.line([(cx, cy), (cx + 3000 * U * math.sin(t), cy - 3000 * U * math.cos(t))],
                    fill=GRAT_COL + (45,), width=UW)
        rl.putalpha(ImageChops.multiply(rl.getchannel("A"), OCEAN_ONLY))
        img = Image.alpha_composite(img, rl)
    ov = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    R = ROSE_R
    d.ellipse([cx - .62 * R, cy - .62 * R, cx + .62 * R, cy + .62 * R], outline=INK + (200,), width=UW)
    for k in (1, 3, 5, 7, 0, 2, 4, 6):            # interkardinal dulu, kardinal di atasnya
        t = math.radians(k * 45)
        r, w = (R if k % 2 == 0 else .6 * R), .13 * R
        tip = (cx + r * math.sin(t), cy - r * math.cos(t))
        lft = (cx + w * math.sin(t - math.pi / 2), cy - w * math.cos(t - math.pi / 2))
        rgt = (cx + w * math.sin(t + math.pi / 2), cy - w * math.cos(t + math.pi / 2))
        d.polygon([(cx, cy), lft, tip], fill=INK + (230,))
        d.polygon([(cx, cy), rgt, tip], fill=HALO + (230,), outline=INK + (230,))
    d.text((cx, cy - R - 6 * U), "N", font=font(20 * U, "serif-bold"), fill=INK + (255,), anchor="ms")
    return Image.alpha_composite(img, ov)

# ---------------- v4: overlay M1 / M2 (2x, RGBA transparan) ----------------
def m1_overlay_2x():
    """Partisi Bizantium: garis putus ganda + label + garis penunjuk + titik.
    Sama persis dengan blok M1 v3; digambar di lapisan transparan agar mesin
    bisa menampilkannya hanya saat event Bizantium aktif."""
    ov = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for _n, p in _succ_px:
        dashed(od, p, HALO + (220,), width=4 * UW, dash=7 * U, gap=5 * U)
        dashed(od, p, INK + (255,), width=2 * UW, dash=7 * U, gap=5 * U)
    ov.putalpha(ImageChops.multiply(ov.getchannel("A"), ERODED))
    d = ImageDraw.Draw(ov)
    f_it = font(17 * U, "serif-italic")
    f_small = font(15 * U, "serif")
    xr, yr = proj1(-12.0, 36.5)
    d.text((xr, yr - 3 * U), "Byzantium partitioned, 1204", font=f_it, fill=INK + (255,),
           anchor="rs", stroke_width=2 * UW, stroke_fill=HALO + (255,))
    d.text((xr, yr + 3 * U), "borders approximate", font=f_small, fill=INK + (255,),
           anchor="ra", stroke_width=2 * UW, stroke_fill=HALO + (255,))
    ex, ey = proj1(22.5, 39.2)
    dashed(d, np.array([[xr + 8 * U, yr], [ex, ey]]), INK + (255,), width=UW,
           dash=3 * U, gap=3 * U, closed=False)
    d.ellipse([ex - 4 * U, ey - 4 * U, ex + 4 * U, ey + 4 * U], fill=INK + (255,))
    return ov


def m2_overlay_2x(ev):
    """Zona perkiraan Kerait/Naiman: wash umber + arsir + garis putus + label.
    ev=True = gaya versi event (wash + arsir ZONE_COL, tepi ZONE_EDGE);
    ev=False = gaya versi polos (arsir HATCH_PLAIN, tepi INK)."""
    ov = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    for name, ring, _lab in ZONES:
        zm = Image.new("L", (CW, CH), 0)
        zp = ll_ring_px(ring)
        ImageDraw.Draw(zm).polygon(zp.ravel().tolist(), fill=255)
        zm = ImageChops.multiply(zm, LAND_MASK)
        # tile kecil di sekitar zona (hemat memori vs layer penuh)
        pad = int(8 * U)
        x0 = max(0, int(zp[:, 0].min()) - pad)
        y0 = max(0, int(zp[:, 1].min()) - pad)
        x1 = min(CW, int(zp[:, 0].max()) + pad)
        y1 = min(CH, int(zp[:, 1].max()) + pad)
        tile = ov.crop((x0, y0, x1, y1))
        zc = zm.crop((x0, y0, x1, y1))
        if ev:
            wl = Image.new("RGBA", tile.size, ZONE_COL + (255,))
            wl.putalpha(zc.point(lambda v: v * 60 // 255))
            tile = Image.alpha_composite(tile, wl)
        hl = Image.new("RGBA", tile.size, (ZONE_COL if ev else HATCH_PLAIN) + (255,))
        hl.putalpha(ImageChops.multiply(zc, HATCH.crop((x0, y0, x1, y1))))
        tile = Image.alpha_composite(tile, hl)
        ov.paste(tile, (x0, y0))
        d = ImageDraw.Draw(ov)
        dashed(d, zp, (ZONE_EDGE if ev else INK) + (255,),
               width=2 * UW, dash=8 * U, gap=5 * U)
    d = ImageDraw.Draw(ov)
    f_it = font(17 * U, "serif-italic")
    for name, _r, (llon, llat) in ZONES:
        d.text(proj1(llon, llat), name, font=f_it, fill=INK + (255,), anchor="mm",
               stroke_width=2 * UW, stroke_fill=HALO + (255,))
    return ov


# ---------------- render ----------------
def render(base1, mode, labels=True, borders=False, m1=False, m2=False, borderless=False,
           tanpa_border_oval=False, touchup_land_sea=0.0,
           touchup_fill_olive=0.0):
    # tanpa_border_oval (Skipper 2026-12-23 06:02, ep2+): border oval
    # globe Robinson dihilangkan — meridian tepi lon +-180 tidak
    # digambar, dan sea wash pemanggil wajib selection ~land seluruh
    # frame (bukan OCEAN_ONLY yang terpotong GLOBE_MASK) supaya warna
    # laut menyatu satu sampai tepi frame, tanpa dua nada.
    # touchup_land_sea (Skipper 2026-12-23 07:17, ep2+): opsi D dosis
    # dinaikkan sedikit — land olive diperdalam (gain per kanal di
    # selection LAND_MASK asli, sebelum graticule/pantai/label) +
    # garis pantai sepia lebih tegas (warna/alpha/lebar naik menurut
    # dosis), supaya land vs sea world lebih terbedakan. Sea TIDAK
    # disentuh: tetap tonality land micro D terkunci. Dosis 1,0 =
    # opsi D contact sheet 07:14 (jarak land-sea 48,5); dosis
    # terkunci 1,25 (jarak target antara D dan B penuh 57,3).
    # touchup_fill_olive (Skipper 2026-12-23 19:50): feel olive
    # fill diperkuat, outline pantai sepia sudah benar dan TIDAK
    # diubah — dosis tambahan ini hanya gain land di LAND_MASK,
    # alpha/lebar/warna pantai tetap dari touchup_land_sea=1,25.
    # Label tidak diubah. Default 0,0 = perilaku ep1 persis.
    ev = (mode == "event")
    img = Image.fromarray(np.clip(base1, 0, 255).astype(np.uint8), "RGB") \
               .resize((CW, CH), Image.BICUBIC).convert("RGBA")
    _td = float(touchup_land_sea or 0.0)
    if _td > 0:
        _arr = np.asarray(img.convert("RGB")).astype(np.float32)
        _land = np.asarray(LAND_MASK, np.float32) / 255.0
        _fd = _td + float(touchup_fill_olive or 0.0)
        _gain = np.array([1 - 0.060 * _fd, 1 - 0.040 * _fd,
                          1 - 0.060 * _fd], np.float32)
        _arr = _arr * (1 - _land[..., None] * (1 - _gain[None, None, :]))
        img = Image.fromarray(np.clip(_arr, 0, 255).astype(np.uint8),
                              "RGB").convert("RGBA")
    # borderless (Skipper 2026-12-14): tanpa graticule oval + tanpa garis pantai,
    # supaya zoom in ke center tidak kelihatan berborder; wash+relief tetap.
    # graticule: 90 di kertas, 40 di darat
    gs = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    gl = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    for layer, al in ((gs, 90), (gl, 40)):
        dd = ImageDraw.Draw(layer)
        for lon in range(-180, 181, 30):
            if tanpa_border_oval and abs(lon) == 180:
                continue  # meridian tepi = garis border oval globe
            ll = np.linspace(-90, 90, 181)
            dd.line(TT(proj(np.full_like(ll, lon), ll)), fill=GRAT_COL + (al,), width=UW)
        for lat in (-60, -30, 0, 30, 60):
            lo = np.linspace(-180, 180, 361)
            dd.line(TT(proj(lo, np.full_like(lo, lat))), fill=GRAT_COL + (al,), width=UW)
        for lat in (23.44, -23.44, 66.56, -66.56):
            lo = np.linspace(-180, 180, 361)
            dashed(dd, proj(lo, np.full_like(lo, lat)), GRAT_COL + (al,),
                   width=UW, dash=10 * U, gap=6 * U)
    if not borderless:
        # tanpa border oval: graticule laut tidak terpotong GLOBE_MASK
        _sea_mask = (ImageChops.invert(LAND_MASK) if tanpa_border_oval
                     else OCEAN_ONLY)
        gs.putalpha(ImageChops.multiply(gs.getchannel("A"), _sea_mask))
        gl.putalpha(ImageChops.multiply(gl.getchannel("A"), LAND_MASK))
        img = Image.alpha_composite(img, Image.alpha_composite(gs, gl))
    if not borderless:
        img.paste(WATER_COL, mask=WATER_MASK)  # garis kontur air = border, mati di borderless
    img = _compass(img)

    # v4: batas polity hanya bila borders; pantai SELALU digambar
    oc = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    ocd = ImageDraw.Draw(oc)
    if not borderless:
        # touchup D: pantai sepia lebih tegas menurut dosis
        _coast = COAST
        _alpha, _width = 150, UW
        if _td > 0:
            _sepia = (84, 64, 42)
            _f = min(_td, 1.5) / 1.5
            _coast = tuple(int(round(c + (s - c) * _f))
                           for c, s in zip(COAST, _sepia))
            _alpha = min(235, int(round(150 + 55 * _td)))
            _width = UW + (1 if _td >= 1.0 else 0)
        for e, hs in land_px:
            ring_line(ocd, e, _coast + (_alpha,), _width)
            for h in hs:
                ring_line(ocd, h, _coast + (_alpha,), _width)
    oc.putalpha(ImageChops.multiply(oc.getchannel("A"), GLOBE_MASK))
    if borders:
        ov = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        for parts in pol_px.values():
            for e, hs in parts:
                ring_line(od, e, BORDER + (200,), UW)
                for h in hs:
                    ring_line(od, h, BORDER + (200,), UW)
        ov.putalpha(ImageChops.multiply(ov.getchannel("A"), INNER))
        oc = Image.alpha_composite(ov, oc)
    oc = oc.filter(ImageFilter.GaussianBlur(0.35 * U))
    img = Image.alpha_composite(img, oc)

    # v4: M2 dan M1 hanya bila diminta (overlay transparan, label di atas border)
    if m2:
        img = Image.alpha_composite(img, m2_overlay_2x(ev))
    if m1:
        img = Image.alpha_composite(img, m1_overlay_2x())
    d = ImageDraw.Draw(img)
    # v4: tanpa garis tepi globe, tanpa bingkai piano-key

    f_lab = font(19 * U, "serif-bold")
    if ev and labels:
        for name, (llon, llat) in event_labels:
            d.text(proj1(llon, llat), name, font=f_lab, fill=INK, anchor="mm",
                   stroke_width=2 * UW, stroke_fill=HALO)
    # B3 (Opus review Song v2, 2026-12-09): tangkap lapisan label saja (2x, RGBA,
    # hanya label polity event + halo) dari draw call yang sama — dipakai
    # membangun peta-dunia-1204-label-v4.png sesudah render.
    global LABEL_LAYER_2X
    if ev and labels:
        lab = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lab)
        for name, (llon, llat) in event_labels:
            dl.text(proj1(llon, llat), name, font=f_lab, fill=INK + (255,), anchor="mm",
                    stroke_width=2 * UW, stroke_fill=HALO + (255,))
        LABEL_LAYER_2X = lab
    _ocean_labels(d)
    attr = ("Map data: Cliopatria (Seshat Global History Databank), CC BY 4.0 · "
            "Coastlines: Natural Earth (public domain) · Byzantine partition 1204 after "
            "Wikimedia \u201cByzantium1204-en.svg\u201d (Odejea), CC BY-SA 3.0 \u2014 approximate")
    d.text((CW - 30 * U, CH - 28 * U), attr, font=font(13 * U, "serif"),
           fill=(90, 74, 54), anchor="rs")

    out = img.convert("RGB").resize((W, H), Image.LANCZOS)
    arr = _paper_grade(np.asarray(out).astype(np.float32))
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


# ---------------- v4: ekspor mask garis border per polity ----------------
def polity_slug(name):
    return re.sub(r"[^a-z0-9]+", "-", asc(name).lower()).strip("-") or "x"


def export_border_masks():
    """Mask garis border per polity (1x, L): garis polity di-crop ke kotaknya,
    dikali INNER, blur 0.35*U, dikecilkan ke 1x. Return (info, name_to_slug).
    info[slug] = {polity, x0, y0, w, h (1x), event}."""
    os.makedirs(GARIS_DIR, exist_ok=True)
    info, name_to_slug, used = {}, {}, set()
    for n in sorted(polities):
        base = polity_slug(n)
        s = base
        k = 2
        while s in used:
            s = f"{base}-{k}"
            k += 1
        used.add(s)
        name_to_slug[n] = s
        parts = pol_px[n]
        allp = np.vstack([e for e, _ in parts])
        pad = int(20 * U)
        x0 = max(0, int(allp[:, 0].min()) - pad)
        y0 = max(0, int(allp[:, 1].min()) - pad)
        x1 = min(CW, int(allp[:, 0].max()) + pad)
        y1 = min(CH, int(allp[:, 1].max()) + pad)
        if x1 <= x0 or y1 <= y0:
            log(f"  garis: {n} -> bbox kosong, dilewati")
            continue
        m = Image.new("L", (x1 - x0, y1 - y0), 0)
        dm = ImageDraw.Draw(m)
        off = np.array([x0, y0], dtype=np.float64)
        for e, hs in parts:
            ring_line(dm, e - off, 255, UW)
            for h in hs:
                ring_line(dm, h - off, 255, UW)
        m = ImageChops.multiply(m, INNER.crop((x0, y0, x1, y1)))
        m = m.filter(ImageFilter.GaussianBlur(0.35 * U))
        m1x = m.resize(((x1 - x0) // SS, (y1 - y0) // SS), Image.LANCZOS)
        m1x.save(os.path.join(GARIS_DIR, f"{s}.png"), optimize=True)
        info[s] = {"polity": n, "x0": x0 // SS, "y0": y0 // SS,
                   "w": (x1 - x0) // SS, "h": (y1 - y0) // SS,
                   "event": key_by_polity.get(n)}
    log(f"  garis: {len(info)} mask border tersimpan di {GARIS_DIR}")
    return info, name_to_slug


def compute_neighbors():
    """Tetangga polity: isian poligon di skala 1/4, dilebarkan 3 px,
    bertumpuk >= 4 px. Return {nama: [nama tetangga]}."""
    names = sorted(polities)
    qw, qh = W // 4, H // 4
    gm = GLOBE_MASK.resize((W, H), Image.BOX).point(lambda v: 255 if v > 127 else 0)
    fills, dils, bbs = {}, {}, {}
    for n in names:
        m = Image.new("L", (W, H), 0)
        for e, hs in pol_px[n]:
            fill_part(m, e / SS, [h / SS for h in hs], holes=True)
        m = ImageChops.multiply(m, gm)
        q = np.asarray(m.resize((qw, qh), Image.BOX)) > 127
        fills[n] = q
        dils[n] = np.asarray(Image.fromarray((q * 255).astype(np.uint8))
                             .filter(ImageFilter.MaxFilter(7))) > 127
        ys, xs = np.nonzero(q)
        bbs[n] = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())) if len(xs) else None
    neigh = {n: [] for n in names}
    for i, a in enumerate(names):
        if bbs[a] is None:
            continue
        ax0, ay0, ax1, ay1 = bbs[a]
        for b in names[i + 1:]:
            if bbs[b] is None:
                continue
            bx0, by0, bx1, by1 = bbs[b]
            if bx0 > ax1 + 3 or bx1 < ax0 - 3 or by0 > ay1 + 3 or by1 < ay0 - 3:
                continue
            if (np.count_nonzero(dils[a] & fills[b]) >= 4
                    or np.count_nonzero(dils[b] & fills[a]) >= 4):
                neigh[a].append(b)
                neigh[b].append(a)
    n_pairs = sum(len(v) for v in neigh.values()) // 2
    log(f"  tetangga: {n_pairs} pasangan")
    return {n: sorted(v) for n, v in neigh.items()}


import sys
if "--borderless-only" in sys.argv:
    for mode, base1, path in (("plain", plain1, OUT_PLAIN_BORDERLESS),
                              ("event", event1, OUT_EVENT_BORDERLESS)):
        log(f"render borderless {os.path.basename(path)}...")
        im = render(base1, mode, labels=True, borderless=True)
        im.save(path, optimize=True)
        log(f"  tersimpan {path} {im.size}")
    raise SystemExit(0)

results = {}
LABEL_LAYER_2X = None
for mode, base1, lab, path in (("plain", plain1, True, OUT_PLAIN),
                               ("event", event1, True, OUT_EVENT),
                               ("event", event1, False, OUT_EVENT_NL)):
    log(f"render {os.path.basename(path)}...")
    im = render(base1, mode, labels=lab)
    im.save(path, optimize=True)
    results[path] = im
    log(f"  tersimpan {path} {im.size}")

# ---------------- v4: lapisan label saja (B3 Opus 2026-12-09) ----------------
# Syarat lolos: komposit label-v4 di atas tanpa-label == event-v4 (<= 2 LSB).
# Cara: alpha = max(cakupan label dari draw call yang sama (2x -> 1x LANCZOS),
#   a_min per piksel agar L tetap di [0,255]); RGB dihitung balik per piksel:
#   L = (E - T*(1-a))/a, sehingga komposit T*(1-a) + L*a == E secara aljabar
#   (sisa hanya pembulatan uint8, <= ~1 LSB).
# Ini perlu karena _paper_grade (noise/foxing/sepia) diterapkan SETELAH label
# digambar — lapisan label mentah (tanpa grade) akan meleset > 2 LSB.
if LABEL_LAYER_2X is not None:
    log(f"lapisan label {os.path.basename(OUT_LABEL)}...")
    lab1 = LABEL_LAYER_2X.resize((W, H), Image.LANCZOS)
    a = np.clip(np.asarray(lab1.getchannel("A"), np.float32) / 255.0, 0, 1)
    E = np.asarray(results[OUT_EVENT], np.float32)
    T = np.asarray(results[OUT_EVENT_NL], np.float32)
    # Alpha final = max(alpha gambar, alpha minimum agar L terhitung di [0,255]).
    # Perlu karena downscale LANCZOS 2x->1x punya lobus negatif: di tepi glyph,
    # alpha gambar bisa jauh lebih kecil dari cakupan efektif (E-T), sehingga
    # L = (E - T*(1-a))/a keluar dari [0,255] dan terklip -> komposit meleset
    # (percobaan pertama: maks 22 LSB, 4938 px > 2 LSB). Dengan a >= a_min,
    # L selalu di [0,255] dan komposit == E sampai pembulatan uint8 (<= ~1 LSB).
    d = E - T
    with np.errstate(divide="ignore", invalid="ignore"):
        need_pos = np.where(d > 0, d / np.maximum(255 - T, 1e-6), 0)
        need_neg = np.where(d < 0, -d / np.maximum(T, 1e-6), 0)
    a_min = np.maximum(need_pos, need_neg).max(axis=2)
    a = np.clip(np.maximum(a, a_min), 0, 1)
    L = T.copy()
    m = a > 0
    L[m] = (E[m] - T[m] * (1 - a[m][..., None])) / a[m][..., None]
    L8 = np.clip(np.rint(L), 0, 255).astype(np.uint8)
    alpha8 = np.rint(a * 255).astype(np.uint8)
    out_lab = Image.fromarray(np.dstack([L8, alpha8]), "RGBA")
    out_lab.save(OUT_LABEL, optimize=True)
    log(f"  tersimpan {OUT_LABEL} {out_lab.size} mode={out_lab.mode} "
        f"(piksel alpha>0: {int((alpha8 > 0).sum())}, "
        f"alpha dinaikkan dari gambar: {int((a_min > np.asarray(lab1.getchannel('A'), np.float32) / 255.0).sum())})")
    # verifikasi: komposit dengan alpha TERSIMPAN (uint8) di atas tanpa-label
    a_s = alpha8.astype(np.float32) / 255.0
    comp = T * (1 - a_s[..., None]) + L8.astype(np.float32) * a_s[..., None]
    diff = np.abs(comp - E)
    log(f"  VERIFIKASI komposit(label, tanpa-label) vs event-v4: maks={diff.max():.2f} LSB, "
        f"rata-rata={diff.mean():.4f}, piksel >2 LSB: {int((diff > 2).sum())} "
        f"({'LOLOS <= 2 LSB' if diff.max() <= 2 else 'GAGAL > 2 LSB'})")
else:
    log("PERINGATAN: LABEL_LAYER_2X kosong — label-v4 tidak dibuat")

# v4: render referensi (border+M1+M2 tampil, gaya v3) untuk ukur BORDER_tampak
log(f"render {os.path.basename(OUT_REF)} (referensi border)...")
ref_img = render(plain1, "plain", labels=True, borders=True, m1=True, m2=True)
ref_img.save(OUT_REF, optimize=True)
log(f"  tersimpan {OUT_REF} {ref_img.size}")

# v4: mask garis border + indeks tetangga
garis_info, name_to_slug = export_border_masks()
neigh = compute_neighbors()

# v4: overlay M1 / M2 (RGBA transparan 1x; M2 gaya event)
m1 = m1_overlay_2x().resize((W, H), Image.LANCZOS)
m1.save(OUT_M1, optimize=True)
log(f"  overlay tersimpan {OUT_M1} {m1.size}")
m2 = m2_overlay_2x(ev=True).resize((W, H), Image.LANCZOS)
m2.save(OUT_M2, optimize=True)
log(f"  overlay tersimpan {OUT_M2} {m2.size}")

# v4: ukur BORDER_tampak dari render referensi (inti garis, luar area M1/M2)
ref_arr = np.asarray(ref_img, np.float32)
union = np.zeros((H, W), np.uint8)
for slug, inf in garis_info.items():
    gm_ = np.asarray(Image.open(os.path.join(GARIS_DIR, f"{slug}.png")))
    x0, y0 = inf["x0"], inf["y0"]
    h_, w_ = gm_.shape
    union[y0:y0 + h_, x0:x0 + w_] = np.maximum(union[y0:y0 + h_, x0:x0 + w_], gm_)
core = union > 200
excl = np.zeros((H, W), bool)
for _n, p in _succ_px:
    px = np.asarray(p, dtype=np.float64) / SS
    excl[int(max(0, px[:, 1].min() - 10)):int(min(H, px[:, 1].max() + 10)),
         int(max(0, px[:, 0].min() - 10)):int(min(W, px[:, 0].max() + 10))] = True
for _name, ring, _lab in ZONES:
    px = ll_ring_px(ring) / SS
    excl[int(max(0, px[:, 1].min() - 10)):int(min(H, px[:, 1].max() + 10)),
         int(max(0, px[:, 0].min() - 10)):int(min(W, px[:, 0].max() + 10))] = True
core &= ~excl
sel = ref_arr[core]
bt = tuple(int(v) for v in sel.mean(axis=0))
bt_std = tuple(int(v) for v in sel.std(axis=0))
log(f"  BORDER_tampak={bt} std={bt_std} (n={int(core.sum())} px inti garis)")

idx = {"border_tampak": list(bt), "border_tampak_std": list(bt_std),
       "polities": {}}
for slug, inf in garis_info.items():
    n = inf["polity"]
    idx["polities"][slug] = {
        "polity": n, "x0": inf["x0"], "y0": inf["y0"],
        "w": inf["w"], "h": inf["h"], "event": inf["event"],
        "neighbors": [name_to_slug[nb] for nb in neigh.get(n, [])],
    }
with open(os.path.join(GARIS_DIR, "indeks.json"), "w") as f:
    json.dump(idx, f, indent=1, ensure_ascii=False)
log(f"  indeks tersimpan {os.path.join(GARIS_DIR, 'indeks.json')} "
    f"({len(idx['polities'])} polity)")

for n, a in wash_alpha.items():
    slug = re.sub(r"[^a-z0-9]+", "-", key_by_polity[n].lower()).strip("-")
    m = (np.clip(a / 0.05, 0, 1) * 255).astype(np.uint8)
    Image.fromarray(m, "L").save(os.path.join(BASE, f"mask-{slug}-v4.png"), optimize=True)
    log(f"  mask tersimpan mask-{slug}-v4.png")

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
