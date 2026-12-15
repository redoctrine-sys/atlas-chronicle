#!/usr/bin/env python3
"""Peta dunia 1204 — dua still 2560x1440 (skill map-timeline, brief Opus 2026-12-08).
  1. peta-dunia-1204-plain.png : perkamen polos, garis batas SEMUA polity, laut satu warna.
  2. peta-dunia-1204-event.png : sama + 7 polity ber-event diwarnai SATU warna sorot terakota.
Tambalan: M1 partisi Bizantium (putus-putus + "borders approximate"),
M2 Kerait/Naiman (zona arsir "approx."), M4 Delhi (dicek, dilaporkan).
Proyeksi Robinson hand-coded (tabel Snyder, sama dgn render_90s_v4.py). Render 2x lalu LANCZOS.
Tidak mengubah file lain. Hanya menulis dua PNG di folder ini.
"""
import json, math, os, re, time, unicodedata
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageFilter

T0 = time.time()
BASE = os.path.dirname(os.path.abspath(__file__))
OUT_PLAIN = os.path.join(BASE, "peta-dunia-1204-plain.png")
OUT_EVENT = os.path.join(BASE, "peta-dunia-1204-event.png")
YEAR = 1204
W, H = 2560, 1440
SS = 2
CW, CH = W * SS, H * SS

# ---------------- palet ----------------
PAPER     = (224, 210, 178)   # kertas tua (margin di luar globe)
LAND      = (238, 227, 200)   # darat krem polos
OCEAN     = (146, 168, 164)   # laut sage-teal tenang, kontras dgn darat
GRAT      = (162, 182, 177)   # graticule halus di laut
BORDER    = (104, 86, 64)     # batas polity
COAST     = (84, 70, 54)      # garis pantai + tepi globe
INK       = (52, 40, 28)      # label + batas perkiraan
HALO      = (246, 240, 224)
HIGHLIGHT = (178, 84, 46)     # terakota = "ada event di sini" (sama dgn v4)
HATCH_PLAIN = (120, 96, 66)
HATCH_EVENT_EDGE = (140, 62, 32)

def log(msg):
    print(f"[{time.time() - T0:6.1f}s] {msg}", flush=True)

def TT(a):
    """Titik -> list of (float, float) tuples (Pillow 10.2 menolak list-of-lists)."""
    return [tuple(map(float, p)) for p in np.asarray(a).tolist()]

# ---------------- font (fallback aman) ----------------
DJ = "/usr/share/fonts/truetype/dejavu/"
def font(px, kind="serif-bold"):
    files = {"serif-bold": "DejaVuSerif-Bold.ttf", "serif": "DejaVuSerif.ttf",
             "serif-italic": "DejaVuSerif-Italic.ttf", "sans": "DejaVuSans.ttf"}
    for f in (files.get(kind), "DejaVuSerif.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(DJ + f, px)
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
    out = [(float(ring[0][0]), float(ring[0][1]))]
    off, prev = 0.0, ring[0][0]
    for pt in ring[1:]:
        lon, lat = pt[0], pt[1]
        dl = lon - prev
        if dl > 180:
            off -= 360
        elif dl < -180:
            off += 360
        out.append((lon + off, lat))
        prev = lon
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

def fill_part(mask, e, hs):
    """OR-kan poligon (dikurangi lubang) ke mask L."""
    if len(e) < 3:
        return
    if not hs:
        ImageDraw.Draw(mask).polygon(e.ravel().tolist(), fill=255)
        return
    x0 = max(0, int(math.floor(e[:, 0].min())))
    y0 = max(0, int(math.floor(e[:, 1].min())))
    x1 = min(CW, int(math.ceil(e[:, 0].max())) + 1)
    y1 = min(CH, int(math.ceil(e[:, 1].max())) + 1)
    if x1 <= x0 or y1 <= y0:
        return
    tmp = Image.new("L", (x1 - x0, y1 - y0), 0)
    td = ImageDraw.Draw(tmp)
    off = np.array([x0, y0], dtype=np.float64)
    td.polygon((e - off).ravel().tolist(), fill=255)
    for h in hs:
        if len(h) >= 3:
            td.polygon((h - off).ravel().tolist(), fill=0)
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
    ("Champa",     r"^champa$",                "Champa",     (109.2, 13.8), (114.5, 12.0)),
    ("Great Jin",  r"great jin",             "Kaixi",      (114.0, 34.5), (116.0, 41.5)),
    ("Khwarezmid", r"khwar|khorezm|khwaraz", "Andkhud",    (65.2, 36.9), (61.0, 38.0)),
    ("Sena",       r"^sena\b|\bsena (dyn|emp|king)", "Nadia", (88.4, 23.4), (90.0, 19.2)),
    ("Angevin",    r"angevin",               "Rouen",      (1.1, 49.4), (-1.0, 46.3)),
    ("Ayyubid",    r"ayyubid",               "Fustat",     (31.2, 30.0), (30.5, 26.5)),
]
event_names, event_labels = set(), []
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

LAND_MASK = Image.new("L", (CW, CH), 0)
for e, hs in land_px:
    fill_part(LAND_MASK, e, hs)
for parts in pol_px.values():
    for e, hs in parts:
        fill_part(LAND_MASK, e, hs)
LAND_MASK = ImageChops.multiply(LAND_MASK, GLOBE_MASK)

EVENT_MASK = Image.new("L", (CW, CH), 0)
for n in event_names:
    for e, hs in pol_px[n]:
        fill_part(EVENT_MASK, e, hs)
EVENT_MASK = ImageChops.multiply(EVENT_MASK, GLOBE_MASK)

_yy, _xx = np.ogrid[0:CH, 0:CW]
HATCH = Image.fromarray(((((_xx + _yy) % (9 * SS)) < (2 * SS)) * 255).astype(np.uint8), "L")
del _yy, _xx

# daratan tererosi di sekitar Bizantium: garis M1 yang menempel pantai hilang,
# batas darat internal tetap tampil.
_succ_px = [(n, ll_ring_px(r)) for n, r in SUCCESSORS]
_all = np.vstack([p for _, p in _succ_px])
_bx0, _by0 = int(_all[:, 0].min()) - 40, int(_all[:, 1].min()) - 40
_bx1, _by1 = int(_all[:, 0].max()) + 40, int(_all[:, 1].max()) + 40
ERODED = Image.new("L", (CW, CH), 0)
ERODED.paste(LAND_MASK.crop((_bx0, _by0, _bx1, _by1)).filter(ImageFilter.MinFilter(9)),
             (_bx0, _by0))

# ---------------- render ----------------
def render(mode):
    ev = (mode == "event")
    img = Image.new("RGB", (CW, CH), PAPER)
    d = ImageDraw.Draw(img)
    d.polygon(GLOBE.ravel().tolist(), fill=OCEAN)
    for lon in range(-180, 181, 30):
        ll = np.linspace(-90, 90, 181)
        d.line(TT(proj(np.full_like(ll, lon), ll)), fill=GRAT, width=SS)
    for lat in (-60, -30, 0, 30, 60):
        lo = np.linspace(-180, 180, 361)
        d.line(TT(proj(lo, np.full_like(lo, lat))), fill=GRAT, width=SS)
    img.paste(LAND, mask=LAND_MASK)
    if ev:
        img.paste(HIGHLIGHT, mask=EVENT_MASK)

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

    # garis batas SEMUA polity + garis pantai (dipotong globe)
    ov = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for parts in pol_px.values():
        for e, hs in parts:
            ring_line(od, e, BORDER + (255,), SS)
            for h in hs:
                ring_line(od, h, BORDER + (255,), SS)
    for e, hs in land_px:
        ring_line(od, e, COAST + (255,), int(1.5 * SS))
        for h in hs:
            ring_line(od, h, COAST + (255,), int(1.5 * SS))
    ov.putalpha(ImageChops.multiply(ov.getchannel("A"), GLOBE_MASK))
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

    # label
    f_lab = font(17 * SS, "serif-bold")
    f_it = font(16 * SS, "serif-italic")
    f_small = font(14 * SS, "serif")
    for name, _r, (llon, llat) in ZONES:
        d.text(proj1(llon, llat), name, font=f_it, fill=INK, anchor="mm",
               stroke_width=3 * SS, stroke_fill=HALO)
    xr, yr = proj1(-12.0, 36.5)
    d.text((xr, yr - 3 * SS), "Byzantium partitioned, 1204", font=f_it, fill=INK,
           anchor="rs", stroke_width=3 * SS, stroke_fill=HALO)
    d.text((xr, yr + 3 * SS), "borders approximate", font=f_small, fill=INK,
           anchor="ra", stroke_width=3 * SS, stroke_fill=HALO)
    ex, ey = proj1(22.5, 39.2)
    dashed(d, np.array([[xr + 8 * SS, yr], [ex, ey]]), INK, width=SS,
           dash=3 * SS, gap=3 * SS, closed=False)
    d.ellipse([ex - 4 * SS, ey - 4 * SS, ex + 4 * SS, ey + 4 * SS], fill=INK)
    if ev:
        for name, (llon, llat) in event_labels:
            d.text(proj1(llon, llat), name, font=f_lab, fill=INK, anchor="mm",
                   stroke_width=3 * SS, stroke_fill=HALO)
    attr = ("Map data: Cliopatria (Seshat Global History Databank), CC BY 4.0 · "
            "Coastlines: Natural Earth (public domain) · Byzantine partition 1204 after "
            "Wikimedia \u201cByzantium1204-en.svg\u201d (Odejea), CC BY-SA 3.0 \u2014 approximate")
    d.text((CW - 30 * SS, CH - 28 * SS), attr, font=font(13 * SS, "serif"),
           fill=(90, 74, 54), anchor="rs")

    # perkecil + tekstur perkamen (noise + vignette, seed tetap)
    out = img.convert("RGB").resize((W, H), Image.LANCZOS)
    arr = np.asarray(out).astype(np.float32)
    rng = np.random.default_rng(1204)
    arr += rng.normal(0, 3.0, (H, W, 1)).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
    vig = np.clip(1.0 - 0.20 * np.clip(r - 0.5, 0, None) ** 2, 0.90, 1.0)
    arr *= vig[..., None].astype(np.float32)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

for mode, path in (("plain", OUT_PLAIN), ("event", OUT_EVENT)):
    log(f"render {mode}...")
    im = render(mode)
    im.save(path, optimize=True)
    log(f"  tersimpan {path} {im.size}")

log("WARNA (RGB): " + ", ".join(f"{k}={v}" for k, v in [
    ("PAPER", PAPER), ("LAND", LAND), ("OCEAN", OCEAN), ("GRAT", GRAT),
    ("BORDER", BORDER), ("COAST", COAST), ("INK", INK), ("HIGHLIGHT", HIGHLIGHT),
    ("HATCH_PLAIN", HATCH_PLAIN)]))
log(f"polity diwarnai (event): {sorted(event_names)}")
log("SELESAI")
