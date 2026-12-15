#!/usr/bin/env python3
"""Peta dunia 1204 v2 — dua still 2560x1440 (skill map-timeline, brief Opus 2026-12-08).
  1. peta-dunia-1204-plain-v2.png : perkamen polos, garis batas SEMUA polity, laut satu warna.
  2. peta-dunia-1204-event-v2.png : sama + 7 polity ber-event diwarnai SATU warna sorot terakota.
Perbaikan v2 (konsultasi Opus Antartika/old/fill 2026-12-08):
  - fix_ring polar: Antartika tidak lagi terbalik (daratan sampai tepi bawah globe).
  - Fill tanpa bolong: pantai NE acuan tunggal; mask polity dibersihkan (closing,
    enclave asli dipertahankan, tumbuh hanya ke tanah tak bertuan).
  - Kesan old: water-lining, tepi pigmen, graticule antik, bingkai piano-key,
    label samudra, font Alegreya, tekstur kertas (mottling/serat/grain/foxing),
    sepia 18%, tepi gosong. Vignette TIDAK dibakar (pasang di mesin video).
  - Mask per polity disimpan (mask-<kunci>.png, 1x) agar mesin bisa menyalakan
    wilayah satu per satu.
Tambalan: M1 partisi Bizantium, M2 Kerait/Naiman, M4 Delhi (dicek, dilaporkan).
Proyeksi Robinson hand-coded. Render 2x lalu LANCZOS.
"""
import json, math, os, re, time, unicodedata
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageFilter

T0 = time.time()
BASE = os.path.dirname(os.path.abspath(__file__))
OUT_PLAIN = os.path.join(BASE, "peta-dunia-1204-plain-v2.png")
OUT_EVENT = os.path.join(BASE, "peta-dunia-1204-event-v2.png")
YEAR = 1204
W, H = 2560, 1440
SS = 2
CW, CH = W * SS, H * SS

# ---------------- palet ----------------
PAPER     = (224, 210, 178)   # kertas tua (margin di luar globe)
LAND      = (238, 227, 200)   # darat krem polos
OCEAN     = (146, 168, 164)   # laut sage-teal tenang, kontras dgn darat
GRAT      = (162, 182, 177)   # (v1, tak lagi dipakai untuk graticule)
BORDER    = (104, 86, 64)     # batas polity
COAST     = (84, 70, 54)      # garis pantai + tepi globe
INK       = (52, 40, 28)      # label + batas perkiraan
HALO      = (240, 230, 205)   # v2: lebih hangat, kurang putih
HIGHLIGHT = (178, 84, 46)     # terakota = "ada event di sini" (sama dgn v4)
HATCH_PLAIN = (120, 96, 66)
HATCH_EVENT_EDGE = (140, 62, 32)
# v2: kesan old
GRAT_SEA  = (92, 114, 108)    # graticule di laut
OCEAN_LBL = (58, 76, 74)      # label samudra
SHADE_COL = (200, 176, 130)   # bayangan tepi darat
WATER_COL = (70, 92, 88)      # water-lining
FRAME_LT  = (236, 226, 200)   # piano-key terang
CLOSE_K = 4 * SS + 1   # closing: tutup celah <= ~4 px final
GROW_K  = 6 * SS + 1   # tumbuh ke pantai/tanah tak bertuan <= ~3 px final
INNER_K = 4 * SS + 1   # erosi darat untuk memotong batas polity di pantai

def log(msg):
    print(f"[{time.time() - T0:6.1f}s] {msg}", flush=True)

def TT(a):
    """Titik -> list of (float, float) tuples (Pillow 10.2 menolak list-of-lists)."""
    return [tuple(map(float, p)) for p in np.asarray(a).tolist()]

# ---------------- font (Alegreya dulu, DejaVu fallback) ----------------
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
    elif kind == "serif-italic":
        f = _load(os.path.join(FONTS, "Alegreya.ttf"), px)
    elif kind == "serif":
        f = _load(os.path.join(FONTS, "Alegreya.ttf"), px)
    elif kind == "sans-bold":
        f = _load(os.path.join(FONTS, "AlegreyaSans-Bold.ttf"), px)
    elif kind == "sans-medium":
        f = _load(os.path.join(FONTS, "AlegreyaSans-Medium.ttf"), px)
    else:  # sans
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

# ---------------- geometri ----------------
def fix_ring(ring):
    """v2 (Opus): ring yang mengelilingi kutub (lompatan antimeridian ganjil)
    diputar supaya lompatannya ada di sisi penutup, lalu ditutup lewat tepi
    ±180 dan garis kutub. Ring biasa (0/2 lompatan) tak berubah."""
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
    """-> list (ext_ll, [holes_ll]) dalam lon/lat (sudah di-unwrap)."""
    out = []
    for poly in polys_of(geom):
        if not poly or len(poly[0]) < 3:
            continue
        ext = np.array(fix_ring(poly[0]), dtype=np.float64)
        holes = [np.array(fix_ring(h), dtype=np.float64) for h in poly[1:] if len(h) >= 3]
        out.append((ext, holes))
    return out

def px_parts(llparts):
    """Proyeksikan ke piksel kanvas 2x; duplikasi ±360 bila melewati antimeridian."""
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
    """v2 (Opus): OR-kan poligon (dikurangi lubang) ke mask L. `off` menggeser
    ke koordinat mask lokal; `holes=False` mengisi eksterior saja."""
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

# ---------------- blur float via FFT (tanpa scipy) ----------------
def fblur(a, s):
    p = int(3 * s) + 2
    ap = np.pad(a, p)
    ky = np.fft.fftfreq(ap.shape[0])[:, None]
    kx = np.fft.rfftfreq(ap.shape[1])[None, :]
    return np.fft.irfft2(np.fft.rfft2(ap) * np.exp(-2 * (np.pi * s) ** 2 * (ky ** 2 + kx ** 2)),
                         s=ap.shape)[p:-p, p:-p]

def upF(a, size):
    return np.asarray(Image.fromarray(a.astype(np.float32), "F").resize(size, Image.BILINEAR))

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

# ---------------- 7 polity ber-event ----------------
EVENTS = [  # kunci, pola nama, marker v4 (lon, lat), posisi label (lon, lat)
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
    key_by_polity[chosen[0]] = key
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

# ---------------- tambalan M1 (dari render_90s_v4.py) & M2 ----------------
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
ZONES = [  # perkiraan dari titik jangkar sungai/pegunungan (M2)
    ("Kerait (approx.)", [(101,48.8),(104,50.0),(108,49.6),(111.5,48.3),(111,46.2),
                          (107.5,45.2),(103,45.6),(100.8,46.8)], (108.0, 54.0)),
    ("Naiman (approx.)", [(85,48.8),(88,50.6),(92.5,51.0),(97.5,50.0),(100.3,48.6),
                          (99.5,46.2),(95,45.0),(89.5,45.2),(85.5,46.8)], (90.0, 51.5)),
]

def ll_ring_px(ring):
    a = np.array(ring, dtype=np.float64)
    return proj(a[:, 0], a[:, 1])

# ---------------- proyeksi + mask ----------------
log("memproyeksikan + membangun mask...")
land_px = px_parts(land_ll)
pol_px = {n: px_parts(parts) for n, parts in polities.items()}

lats = np.linspace(-90, 90, 361)
GLOBE = np.vstack([proj(np.full_like(lats, -180.0), lats),
                   proj(np.full_like(lats, 180.0), lats[::-1])])
GLOBE_MASK = Image.new("L", (CW, CH), 0)
ImageDraw.Draw(GLOBE_MASK).polygon(GLOBE.ravel().tolist(), fill=255)

# v2 Patch C: pantai NE acuan tunggal; mask polity dibersihkan per polity.
pol_bb = {n: [(e[:, 0].min(), e[:, 1].min(), e[:, 0].max(), e[:, 1].max()) for e, _ in p]
          for n, p in pol_px.items()}
LAND_MASK = Image.new("L", (CW, CH), 0)
for e, hs in land_px:
    fill_part(LAND_MASK, e, hs, holes=False)          # eksterior NE saja, tanpa poligon polity
LAND_MASK = ImageChops.multiply(LAND_MASK, GLOBE_MASK)
OCEAN_ONLY = ImageChops.multiply(ImageChops.invert(LAND_MASK), GLOBE_MASK)
INNER = LAND_MASK.filter(ImageFilter.MinFilter(INNER_K))

def clean_polity_mask(name):
    """Mask polity padat: lubang yang ditutupi polity lain tetap dipotong
    (enclave asli), danau/celah tanpa data ikut terisi, pertumbuhan hanya ke
    tanah tak bertuan, hasil akhir dipotong ke daratan NE."""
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
    return full

polity_masks = {}
EVENT_MASK = Image.new("L", (CW, CH), 0)
for n in sorted(event_names):
    m = clean_polity_mask(n)
    polity_masks[n] = m
    EVENT_MASK = ImageChops.lighter(EVENT_MASK, m)
EVENT_MASK = ImageChops.multiply(EVENT_MASK, GLOBE_MASK)

_yy, _xx = np.ogrid[0:CH, 0:CW]
HATCH = Image.fromarray(((((_xx + _yy) % (9 * SS)) < (2 * SS)) * 255).astype(np.uint8), "L")
del _yy, _xx

# v2 Patch D: ERODED = INNER (batas polity dipotong ke darat tererosi).
_succ_px = [(n, ll_ring_px(r)) for n, r in SUCCESSORS]
ERODED = INNER

# v2: water-lining + bayangan tepi darat (kode inti Opus).
Q = 4
Lq = np.asarray(LAND_MASK.resize((CW // Q, CH // Q), Image.BILINEAR), np.float32) / 255
lines = np.zeros((CH, CW), np.float32)
for dist, a in ((5, .55), (10, .38), (16, .24), (24, .13)):
    sq = dist * SS / Q / 1.2816
    b = upF(fblur(Lq, sq), (CW, CH))
    slope = 0.1755 / (sq * Q)
    lines = np.maximum(lines, a * np.clip(1 - np.abs(b - 0.1) / (slope * 0.55 * SS), 0, 1))
WATER_MASK = Image.fromarray((lines * np.asarray(OCEAN_ONLY, np.float32) / 255 * 255).astype(np.uint8))
b = upF(fblur(Lq, 5 * SS / Q), (CW, CH))
SHADE_MASK = Image.fromarray((np.clip((1 - b) * 2, 0, 1) * np.asarray(LAND_MASK, np.float32) / 255 * 0.32 * 255).astype(np.uint8))
del Lq, lines, b

# ---------------- bingkai piano-key, label samudra, grading kertas ----------------
def _piano_frame(d):
    """Bingkai piano-key di tepi globe: segmen INK/krem berselang tiap 10°
    lintang (sisi kiri-kanan) dan 15° bujur (atas-bawah), lebar 7 px final,
    plus garis luar 1 px."""
    w = 7 * SS
    for side in (GLOBE[0:361], GLOBE[361:722]):   # meridian -180 / +180, lat -90..90
        for i in range(0, 360, 20):              # 10° lintang = 20 titik
            col = INK if (i // 20) % 2 == 0 else FRAME_LT
            d.line(TT(side[i:i + 21]), fill=col, width=w)
    for a, bb in ((GLOBE[360], GLOBE[361]), (GLOBE[721], GLOBE[0])):  # garis kutub
        for j in range(24):                      # 15° bujur = 24 segmen
            t0, t1 = j / 24, (j + 1) / 24
            p0 = a + (bb - a) * t0
            p1 = a + (bb - a) * t1
            col = INK if j % 2 == 0 else FRAME_LT
            d.line([tuple(map(float, p0)), tuple(map(float, p1))], fill=col, width=w)
    d.line(TT(GLOBE) + [tuple(map(float, GLOBE[0]))], fill=INK, width=SS)

def _ocean_labels(d):
    """Label samudra: huruf kapital berspasi 7 px (final)."""
    f = font(26 * SS, "sans-medium")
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
    """Tekstur kertas old + sepia + tepi gosong, di 1x. Seed tetap 1204
    supaya tekstur plain dan event identik. Tanpa vignette (pasang di mesin)."""
    rng = np.random.default_rng(1204)
    # mottling 3 oktaf: grid 8x5, 32x18, 128x72; bobot .5/.3/.2; ±4% luminans
    mot = np.zeros((H, W), np.float32)
    for (gw, gh), wt in (((8, 5), .5), ((32, 18), .3), ((128, 72), .2)):
        g = rng.uniform(-1, 1, (gh, gw)).astype(np.float32)
        up = np.asarray(Image.fromarray(g, "F").resize((W, H), Image.BILINEAR))
        mot += wt * up
    arr *= (1 + 0.04 * mot)[..., None]
    # serat horizontal ±1.75%
    fib = np.repeat(rng.normal(0, 1, (H, 1)).astype(np.float32), W, axis=1)
    arr *= (1 + 0.0175 * fib)[..., None]
    # grain σ 3.2
    arr += rng.normal(0, 3.2, (H, W, 1)).astype(np.float32)
    # foxing: 22 bercak, r 10-75 px, amp 0.04-0.10, bibir tide-mark; biru turun paling banyak
    yy, xx = np.mgrid[0:H, 0:W]
    tint = np.array([0.35, 0.6, 1.0], dtype=np.float32)
    for _ in range(22):
        cx, cy = rng.uniform(0, W), rng.uniform(0, H)
        r = rng.uniform(10, 75)
        amp = rng.uniform(0.04, 0.10)
        dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
        body = np.clip(1 - dist, 0, 1) ** 2
        ring = np.clip(1 - np.abs(dist - 0.9) / 0.15, 0, 1)
        dark = amp * (body + 0.6 * ring)
        arr *= (1 - dark[..., None] * tint)
    # sepia 18%
    lum = arr.mean(axis=2, keepdims=True)
    arr = arr * 0.82 + lum * np.array([1.07, 0.95, 0.76], dtype=np.float32) * 0.18
    # tepi gosong: 140 px dari tepi kanvas, kekuatan 0.28, cokelat (.6/.8/1.0)
    d_edge = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy))
    ef = 0.28 * np.clip((140 - d_edge) / 140, 0, 1)
    arr *= (1 - ef[..., None] * np.array([0.6, 0.8, 1.0], dtype=np.float32))
    return arr

# ---------------- render ----------------
def render(mode):
    ev = (mode == "event")
    img = Image.new("RGB", (CW, CH), PAPER)
    d = ImageDraw.Draw(img)
    # laut
    d.polygon(GLOBE.ravel().tolist(), fill=OCEAN)
    # darat
    img.paste(LAND, mask=LAND_MASK)
    # bayangan tepi darat (pigment edge)
    img.paste(SHADE_COL, mask=SHADE_MASK)
    # sorot event
    if ev:
        img.paste(HIGHLIGHT, mask=EVENT_MASK)
    # graticule antik: tinta di laut, samar di darat; + tropik & lingkar kutub
    grat = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grat)
    for lon in range(-180, 181, 30):
        ll = np.linspace(-90, 90, 181)
        gd.line(TT(proj(np.full_like(ll, lon), ll)), fill=GRAT_SEA + (150,), width=SS)
    for lat in (-60, -30, 0, 30, 60):
        lo = np.linspace(-180, 180, 361)
        gd.line(TT(proj(lo, np.full_like(lo, lat))), fill=GRAT_SEA + (150,), width=SS)
    for lat in (23.44, -23.44, 66.56, -66.56):
        lo = np.linspace(-180, 180, 361)
        dashed(gd, proj(lo, np.full_like(lo, lat)), GRAT_SEA + (150,),
               width=SS, dash=10 * SS, gap=6 * SS)
    gl = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    gld = ImageDraw.Draw(gl)
    for lon in range(-180, 181, 30):
        ll = np.linspace(-90, 90, 181)
        gld.line(TT(proj(np.full_like(ll, lon), ll)), fill=INK + (38,), width=SS)
    for lat in (-60, -30, 0, 30, 60):
        lo = np.linspace(-180, 180, 361)
        gld.line(TT(proj(lo, np.full_like(lo, lat))), fill=INK + (38,), width=SS)
    gl.putalpha(ImageChops.multiply(gl.getchannel("A"), LAND_MASK))
    grat = Image.alpha_composite(grat, gl)
    img = Image.alpha_composite(img.convert("RGBA"), grat)
    # water-lining
    img.paste(WATER_COL, mask=WATER_MASK)

    # M2: zona arsir perkiraan
    for name, ring, _lab in ZONES:
        zm = Image.new("L", (CW, CH), 0)
        zp = ll_ring_px(ring)
        ImageDraw.Draw(zm).polygon(zp.ravel().tolist(), fill=255)
        zm = ImageChops.multiply(zm, LAND_MASK)
        if ev:
            img.paste(HIGHLIGHT, mask=zm.point(lambda v: v * 60 // 255))
        img.paste(HIGHLIGHT if ev else HATCH_PLAIN, mask=ImageChops.multiply(zm, HATCH))
        dashed(ImageDraw.Draw(img), zp, HATCH_EVENT_EDGE if ev else INK,
               width=2 * SS, dash=8 * SS, gap=5 * SS)

    # v2 Patch D: batas polity dipotong ke darat tererosi; garis pantai terpisah
    ov = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for parts in pol_px.values():
        for e, hs in parts:
            ring_line(od, e, BORDER + (255,), SS)
            for h in hs:
                ring_line(od, h, BORDER + (255,), SS)
    ov.putalpha(ImageChops.multiply(ov.getchannel("A"), INNER))
    oc = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    ocd = ImageDraw.Draw(oc)
    for e, hs in land_px:
        ring_line(ocd, e, COAST + (255,), 3)
        for h in hs:
            ring_line(ocd, h, COAST + (255,), 3)
    oc.putalpha(ImageChops.multiply(oc.getchannel("A"), GLOBE_MASK))
    ov = Image.alpha_composite(ov, oc).filter(ImageFilter.GaussianBlur(0.35 * SS))
    img = Image.alpha_composite(img.convert("RGBA"), ov)

    # M1: partisi Bizantium, putus-putus, hanya di darat (tererosi)
    ov = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for _n, p in _succ_px:
        dashed(od, p, HALO + (220,), width=4 * SS, dash=7 * SS, gap=5 * SS)
        dashed(od, p, INK + (255,), width=2 * SS, dash=7 * SS, gap=5 * SS)
    ov.putalpha(ImageChops.multiply(ov.getchannel("A"), ERODED))
    img = Image.alpha_composite(img, ov)
    d = ImageDraw.Draw(img)
    d.line(TT(GLOBE) + [tuple(map(float, GLOBE[0]))], fill=COAST, width=2 * SS)
    # bingkai piano-key
    _piano_frame(d)

    # label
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
    if ev:
        for name, (llon, llat) in event_labels:
            d.text(proj1(llon, llat), name, font=f_lab, fill=INK, anchor="mm",
                   stroke_width=2 * SS, stroke_fill=HALO)
    # label samudra
    _ocean_labels(d)
    attr = ("Map data: Cliopatria (Seshat Global History Databank), CC BY 4.0 · "
            "Coastlines: Natural Earth (public domain) · Byzantine partition 1204 after "
            "Wikimedia \u201cByzantium1204-en.svg\u201d (Odejea), CC BY-SA 3.0 \u2014 approximate")
    d.text((CW - 30 * SS, CH - 28 * SS), attr, font=font(13 * SS, "serif"),
           fill=(90, 74, 54), anchor="rs")

    # perkecil + grading kertas old (menggantikan noise + vignette v1)
    out = img.convert("RGB").resize((W, H), Image.LANCZOS)
    arr = _paper_grade(np.asarray(out).astype(np.float32))
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

for mode, path in (("plain", OUT_PLAIN), ("event", OUT_EVENT)):
    log(f"render {mode}...")
    im = render(mode)
    im.save(path, optimize=True)
    log(f"  tersimpan {path} {im.size}")

# mask per polity (1x) untuk mesin video: nyalakan wilayah satu per satu
for n, m in polity_masks.items():
    slug = re.sub(r"[^a-z0-9]+", "-", key_by_polity.get(n, n).lower()).strip("-")
    m.resize((W, H), Image.LANCZOS).save(os.path.join(BASE, f"mask-{slug}.png"), optimize=True)
    log(f"  mask tersimpan mask-{slug}.png")

log("WARNA (RGB): " + ", ".join(f"{k}={v}" for k, v in [
    ("PAPER", PAPER), ("LAND", LAND), ("OCEAN", OCEAN), ("GRAT_SEA", GRAT_SEA),
    ("BORDER", BORDER), ("COAST", COAST), ("INK", INK), ("HIGHLIGHT", HIGHLIGHT),
    ("HATCH_PLAIN", HATCH_PLAIN)]))
log(f"polity diwarnai (event): {sorted(event_names)}")
log("SELESAI")
