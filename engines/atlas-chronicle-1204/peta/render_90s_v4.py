#!/usr/bin/env python3
"""Tes mesin 90 detik v4 — episode pilot 1204 (J1 Dandolo).
Perubahan v4 (semua koreksi Skipper 21:13-22:10, rencana-produksi.md §5 +
skill map-timeline §4, revisi 21:57):
  1. FULL-SCREEN DICABUT. Tidak ada lagi flash full-screen. Tiap event /
     sub-event muncul sebagai POP-UP PANEL ala CK3 di atas peta: gambar +
     judul + tanggal + deskripsi singkat (baris narasi dari naskah).
     Gaya kartu: teks serif di atas kartu perkamen menumpuk di atas gambar
     (ref: kutipan-alexander / kutipan-dostoevsky). Panel: P0 Delacroix
     (intro), P1 9 Apr, P2 12 Apr, P3 13 Apr, P4 9 May.
  2. GAMBAR BEDA TIAP EVENT. P0 = Delacroix asli (flat scan). P3 = still
     generate gaya lukisan minyak Romantis ala Delacroix (13 Apr).
     P4 = still generate gaya yang sama (9 May). P1 + P2: still generate
     DIBLOKIR safety check alat generate (9 Apr, 12 Apr) — TIDAK diulang /
     diakali; panel memakai FALLBACK skill §5 butir 4 (peta + kartu teks):
     gambar panel = snapshot peta (detail Golden Horn / tembok darat),
     dicatat sebagai celah. Crop/zoom Delacroix TIDAK dipakai ulang.
     JANGAN bergantian lukisan asli beda gaya. Footage TIDAK dipakai.
  3. TRANSISI PANEL -> PETA (ala CK3): panel muncul -> garis dot digambar
     dari panel menuju lokasi event di peta -> panel mengecil (scale down
     +-1 dtk) lalu memudar dan hilang -> garis dot memudar beberapa detik
     kemudian -> marker/logo event TETAP di lokasi.
  4. PETA POLOS: dasar perkamen tanpa fill; HANYA wilayah yang ada event-nya
     yang diwarnai — SATU warna sorot terakota (warna = 'ada event di sini').
     Garis batas SEMUA polity tetap digambar. Laut satu warna tenang.
     Fill wilayah ber-event kontras dgn perkamen, bukan pucat. Aturan lama
     (graph coloring multi-polity; 'tanpa warna = tidak ada data Cliopatria')
     MATI dan dihapus dari renderer ini.
  5. ZOOM HALUS: fps 24 + easing halus (bukan 10); zoom patah-patah = cacat.
  6. TIMELINE: 20 event (1198-1205, sama spt v3, cek silang direktori);
     aktif disorot + TETAP TERLIHAT; scroll KONTINU halus (eased, tanpa
     lompat) + sapuan lambat 15 dtk saat pull-back; gaya Lviv (tahun tebal
     di spine, tipografi bersih, foto dokumenter); thumbnail foto PERSEGI
     (bukan bulat); frame masking sendiri (backing perkamen semi-opak).
  7. VO + SUBTITLE: VO Helio S19-S30 (71,3 dtk; S19 membuka dunia, S30
     menutup ke Mesir; S20-S29 = isi J1 SH09-SH11) + subtitle mengikuti VO
     (burn-in, di atas ticker). SFX pop-up pelan saat tiap panel muncul
     (dipasang di perakitan audio, cue dicetak di log). Ticker mengikuti
     baris narasi aktif; legenda simbol saja.
  8. Label 'Latin Empire' + semua label utuh (tidak terpotong); atribusi di
     pojok; batas perkiraan garis putus-putus + label.
Segmen sama spt v3: jendela J1 Dandolo (Konstantinopel 1204), 0-90 dtk.
v2 (tes-90-detik-v2.mp4, render_90s.py) dan v3 (tes-90-detik-v3.mp4,
render_90s_v3.py, frames_v3/) TIDAK disentuh. vo/ TIDAK disentuh.
Renderer frame offline: proyeksi Robinson hand-coded, data Cliopatria 1204
(134 polity bersih), tambalan manual M1 (partisi Bizantium, garis
putus-putus = perkiraan), frame 1280x720 via PIL, rakit ffmpeg.
BUKAN video generatif. Tanpa D3/Leaflet/CDN/server.
Mode dev: R90S_ONLY="100,350,450" hanya merender frame indeks itu (tanpa ffmpeg).
"""
import json, math, time, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

T0 = time.time()
BASE = os.path.dirname(os.path.abspath(__file__))
W, H = 1280, 720
FPS = 24
DUR = 90
NFRAMES = DUR * FPS
FRAMES_DIR = os.path.join(BASE, "frames_v4")
OUT_MP4 = os.path.join(BASE, "tes-90-detik-v4.mp4")
ONLY = os.environ.get("R90S_ONLY")

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIFB = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

def font(sz, bold=False, serif=False):
    if serif:
        return ImageFont.truetype(SERIFB if bold else SERIF, sz)
    return ImageFont.truetype(FONTB if bold else FONT, sz)

# ---------------- Robinson (Snyder), tabel 19 baris per 5 derajat ----------------
RX = [1.0000, 0.9986, 0.9954, 0.9900, 0.9822, 0.9730, 0.9600, 0.9427, 0.9216,
      0.8962, 0.8679, 0.8350, 0.7986, 0.7597, 0.7186, 0.6732, 0.6213, 0.5722, 0.5322]
RY = [0.0000, 0.0620, 0.1240, 0.1860, 0.2480, 0.3100, 0.3720, 0.4340, 0.4958,
      0.5571, 0.6176, 0.6769, 0.7346, 0.7903, 0.8435, 0.8936, 0.9394, 0.9761, 1.0000]

def _interp(tab, alat):
    i = min(int(alat // 5), 17)
    f = (alat - i * 5) / 5.0
    return tab[i] * (1 - f) + tab[i + 1] * f

def robinson(lon_deg, lat_deg):
    lam = math.radians(lon_deg)
    alat = abs(lat_deg)
    x = 0.8487 * lam * _interp(RX, alat)
    y = 1.3523 * _interp(RY, alat) * (1 if lat_deg >= 0 else -1)
    return x, y

MW, MH = 4000, 2030
def to_master(lon, lat):
    x, y = robinson(lon, lat)
    return (x + 2.666) / 5.332 * MW, (1.3523 - y) / 2.7046 * MH

# ---------------- data ----------------
def load_geojson(path):
    with open(path) as f:
        return json.load(f)["features"]

def rings_of(geom):
    t = geom["type"]
    polys = geom["coordinates"] if t == "MultiPolygon" else [geom["coordinates"]]
    for poly in polys:
        ext = _fix_ring(poly[0])
        holes = [_fix_ring(h) for h in poly[1:]]
        yield ext, holes

def _fix_ring(ring):
    out = [ring[0]]
    offset = 0.0
    prev = ring[0][0]
    for lon, lat in ring[1:]:
        d = lon - prev
        if d > 180:
            offset -= 360
        elif d < -180:
            offset += 360
        out.append((lon + offset, lat))
        prev = lon
    return out

def project_ring(ring):
    return np.array([to_master(lon, lat) for lon, lat in ring], dtype=np.float64)

print("[1/6] memuat data...", flush=True)
clio = load_geojson(os.path.join(BASE, "cliopatria.geojson"))
polities = []
for feat in clio:
    p = feat["properties"]
    if p["Type"] != "POLITY":
        continue
    if p["Name"].startswith("("):
        continue
    if not (p["FromYear"] <= 1204 <= p["ToYear"]):
        continue
    polities.append((p["Name"], feat["geometry"]))
print(f"      polity bersih 1204: {len(polities)} (target 134)", flush=True)
assert len(polities) == 134, f"jumlah polity {len(polities)} != 134"

land = load_geojson(os.path.join(BASE, "ne_110m_land.geojson"))

def project_geom(geom):
    out = []
    for ext, holes in rings_of(geom):
        e = project_ring(ext)
        hs = [project_ring(h) for h in holes]
        x, y = e[:, 0], e[:, 1]
        area = abs(0.5 * np.sum(x[:-1] * y[1:] - x[1:] * y[:-1]))
        out.append((area, e, hs))
    return out

land_m = []
for feat in land:
    land_m.extend(project_geom(feat["geometry"]))
pol_m = []
for name, geom in polities:
    for area, e, hs in project_geom(geom):
        pol_m.append((area, name, e, hs))
pol_m.sort(key=lambda t: -t[0])  # terbesar dulu

# ---------------- palet v4: peta polos + satu warna sorot ----------------
PARCHMENT = (233, 221, 189)
OCEAN_C = (122, 148, 158)
STROKE = (42, 42, 42)
GOLD = (217, 164, 65)
INK = (30, 28, 22)
HIGHLIGHT = (178, 84, 46)   # terakota: warna = 'ada event di sini'
# (kontras dgn perkamen ~205, jauh di atas ambang baca; bukan pucat)

def _point_in_ring(x, y, ring):
    inside = False
    n = len(ring)
    for i in range(n):
        x1, y1 = ring[i]
        x2, y2 = ring[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            xin = (x2 - x1) * (y - y1) / (y2 - y1) + x1
            if x < xin:
                inside = not inside
    return inside

# Marker event segmen ini (lon, lat) — dari v3 (pull-back) + Konstantinopel.
EVENT_MARKERS = {
    "Constantinople": (28.98, 41.01),
    "Kerait": (110.0, 48.0),
    "Champa": (109.2, 13.8),
    "Kaixi": (114.0, 34.5),
    "Andkhud": (65.2, 36.9),
    "Nadia": (88.4, 23.4),
    "Rouen": (1.1, 49.4),
    "Naiman": (100.0, 47.0),
    "Fustat": (31.2, 30.0),
    "Adrianople": (26.5, 41.7),
}
print("[2/6] wilayah ber-event (poligon Cliopatria 1204 yang memuat marker)...",
      flush=True)
EVENT_POLYS = set()
NO_POLY = []
for _mname, (_lon, _lat) in EVENT_MARKERS.items():
    _hits = [n for n, g in polities
             if any(_point_in_ring(_lon, _lat, ext) for ext, _h in rings_of(g))]
    if _hits:
        EVENT_POLYS.update(_hits)
        print(f"      {_mname:15s} -> {', '.join(_hits)}", flush=True)
    else:
        NO_POLY.append(_mname)
        print(f"      {_mname:15s} -> TIDAK ADA POLIGON (zona perkiraan)", flush=True)
# Konstantinopel tidak jatuh di dalam poligon mana pun (titik di Selat
# Bosphorus, di luar cincin daratan Byzantine) — Byzantine tetap masuk
# lewat Adrianople; tegaskan eksplisit karena ini jantung J1.
EVENT_POLYS.add("Byzantine Empire")
print(f"      wilayah ber-event total: {len(EVENT_POLYS)} polity "
      f"(+ {len(NO_POLY)} zona perkiraan: {', '.join(NO_POLY)})", flush=True)

# ---------------- tambalan manual M1 (perkiraan, garis putus-putus) ----------------
SUCCESSORS = [
    ("Latin Empire",
     [(22.0,41.2),(24.5,42.2),(27.5,42.0),(29.9,41.6),(29.2,40.6),(27.8,39.9),
      (26.2,38.4),(24.2,38.2),(22.6,39.3),(22.0,40.2)]),
    ("Nicaea",
     [(26.4,41.0),(28.8,41.2),(30.8,40.6),(32.2,39.6),(32.0,38.2),(30.6,37.2),
      (28.8,36.9),(27.2,37.8),(26.2,39.2)]),
    ("Trebizond",
     [(34.8,41.6),(37.5,41.4),(40.0,41.2),(41.8,40.9),(41.5,40.0),(39.5,39.9),
      (37.0,40.1),(35.0,40.7)]),
    ("Epirus",
     [(19.2,41.6),(20.8,41.3),(22.2,40.6),(22.6,39.6),(21.8,38.9),(20.3,38.6),
      (19.4,39.6),(19.1,40.6)]),
]
SUCC_M = []
for name, ring in SUCCESSORS:
    pts = project_ring([(lon, lat) for lon, lat in ring])
    SUCC_M.append((name, HIGHLIGHT, pts))

CONSTANTINOPLE = to_master(28.98, 41.01)
VENICE = to_master(12.32, 45.44)

# ---------------- tekstur perkamen (noise + vignette, dibuat sekali) --------------
_rng = np.random.default_rng(1204)
_NOISE = _rng.normal(0, 5.0, (H, W, 1)).astype(np.float32)
_yy, _xx = np.mgrid[0:H, 0:W]
_r = np.sqrt(((_xx - W / 2) / (W * 0.62)) ** 2 + ((_yy - H / 2) / (H * 0.62)) ** 2)
_VIG = np.clip(1.0 - 0.20 * np.clip(_r - 0.5, 0, None) ** 2, 0.90, 1.0
               ).astype(np.float32)[..., None]

def apply_parchment(img):
    arr = np.asarray(img).astype(np.float32)
    arr = arr * _VIG + _NOISE
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

# ---------------- util gambar ----------------
def view_transform(cx, cy, k):
    s = (W / MW) * k
    return s, cx, cy

def xform(pts, s, cx, cy):
    out = np.empty_like(pts)
    out[:, 0] = (pts[:, 0] - cx) * s + W / 2
    out[:, 1] = (pts[:, 1] - cy) * s + H / 2
    return out

def xform_wh(pts, s, cx, cy, Wd, Hd):
    out = np.empty_like(pts)
    out[:, 0] = (pts[:, 0] - cx) * s + Wd / 2
    out[:, 1] = (pts[:, 1] - cy) * s + Hd / 2
    return out

def draw_dashed(dr, pts, fill, width=2, dash=9, gap=6):
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy)
        if L == 0:
            continue
        ux, uy = dx / L, dy / L
        d = 0.0
        while d < L:
            e = min(d + dash, L)
            dr.line([(x1 + ux * d, y1 + uy * d), (x1 + ux * e, y1 + uy * e)],
                    fill=fill, width=width)
            d = e + gap

def star(dr, cx, cy, r, fill):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    dr.polygon(pts, fill=fill, outline=(20, 20, 20))

def label(dr, x, y, text, size=20, bold=True, color=(25, 25, 25)):
    f = font(size, bold)
    dr.text((x, y), text, font=f, fill=color,
            stroke_width=3, stroke_fill=(245, 244, 238))

def ticker_bar(dr, text, size=30):
    f = font(size, True)
    bb = dr.textbbox((0, 0), text, font=f)
    w = bb[2] - bb[0] + 36
    x0 = (W - w) // 2
    dr.rounded_rectangle([x0, H - 62, x0 + w, H - 14], radius=8,
                         fill=(15, 18, 22))
    dr.text((x0 + 18, H - 56), text, font=f, fill=(245, 244, 238))

def legend(dr):
    # kiri bawah (kanan bawah dipakai subtitle + ticker) — di v3 legenda di
    # kanan bawah, tapi subtitle v4 (bar gelap di tengah-bawah) menabraknya.
    x, y = 16, H - 118
    items = [("★", "Capital"), ("■", "City"),
             ("⚔", "Battle"), ("┄", "Approximate border")]
    f = font(19, True)
    for sym, txt in items:
        dr.text((x, y), sym, font=f, fill=(245, 244, 238),
                stroke_width=2, stroke_fill=(20, 20, 20))
        dr.text((x + 30, y + 1), txt, font=font(17), fill=(245, 244, 238),
                stroke_width=2, stroke_fill=(20, 20, 20))
        y += 24

def attribution(dr):
    txt = "Map data: Cliopatria (Seshat) CC BY 4.0 · Borders c. 1204 approximate"
    f = font(13)
    w = dr.textlength(txt, font=f)
    dr.text((W - w - 16, 14), txt, font=f, fill=(235, 235, 228),
            stroke_width=2, stroke_fill=(20, 20, 20))

def wrap_text(dr, text, f, max_w):
    """Bungkus teks ke <= N baris (kata per kata)."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if dr.textlength(t, font=f) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

# ---------------- VO + subtitle (Helio, S19-S30; manifest 605,68 dtk total) -----
VO_LINES = [
    # id, mulai, akhir, teks (kanon), ticker
    ("S19", 0.50, 5.62,
     "From Southeast Asia to the Adriatic, the old order was already cracking.",
     "1204 — the old order cracks"),
    ("S20", 6.42, 13.18,
     "By the spring of 1204, the crusade stood outside Constantinople — "
     "the richest city in Christendom.",
     "Spring 1204 — outside Constantinople"),
    ("S21", 13.98, 20.10,
     "Its leader was Dandolo, the blind Doge of Venice — blind, though his "
     "eyes looked normal.",
     "Dandolo, the blind Doge of Venice"),
    ("S22", 20.90, 27.54,
     "Geoffrey of Villehardouin, who knew him, wrote that Dandolo could not "
     "see a hand before his face.",
     "Villehardouin: he could not see a hand"),
    ("S23", 28.34, 34.86,
     "The cause of his blindness is uncertain. One old account blames the "
     "Byzantines — it is not true.",
     "The blindness story is not true"),
    ("S24", 35.66, 39.02,
     "On the ninth of April, the first assault failed.",
     "9 April 1204 — first assault fails"),
    ("S25", 39.82, 46.82,
     "Three days later, on the twelfth of April, the walls were taken — "
     "and the city was entered on the thirteenth.",
     "12 April 1204 — the walls are taken"),
    ("S26", 47.62, 53.62,
     "For three days, the chronicles say, Constantinople was plundered — "
     "twelve to fifteen April.",
     "12–15 April 1204 — three days of plunder"),
    ("S27", 54.42, 60.26,
     "A month later, on the ninth of May, Baldwin of Flanders was crowned "
     "the first Latin Emperor.",
     "9 May 1204 — Baldwin crowned Latin Emperor"),
    ("S28", 61.06, 69.34,
     "The empire that had stood for nine centuries was now four states — "
     "Latin, Nicaean, Trebizond, and Epirus.",
     "One empire becomes four states"),
    ("S29", 70.14, 76.94,
     "The map itself only shows the break in 1206 — but the break happened "
     "here, in April 1204.",
     "The break happened in April 1204"),
    ("S30", 77.74, 80.62,
     "And the crusade had never reached Egypt at all.",
     "The crusade never reached Egypt"),
]

def vo_line_at(t):
    for line in VO_LINES:
        if line[1] <= t < line[2]:
            return line
    return None

def draw_subtitle(img, t):
    line = vo_line_at(t)
    if not line:
        return
    dr = ImageDraw.Draw(img, "RGBA")
    f = font(20, True)
    lines = wrap_text(dr, line[3], f, 900)
    if len(lines) > 2:  # jangan lebih dari 2 baris di layar
        lines = lines[:2]
    lh, pad = 26, 10
    bar_h = len(lines) * lh + pad * 2
    bar_y1 = H - 70 - bar_h
    bar_y0 = H - 70
    # backing gelap semi-opak + bingkai tipis
    dr.rounded_rectangle([W / 2 - 470, bar_y1, W / 2 + 470, bar_y0], radius=10,
                         fill=(10, 10, 12, 175), outline=(255, 255, 255, 60),
                         width=1)
    y = bar_y1 + pad
    for ln in lines:
        w = dr.textlength(ln, font=f)
        dr.text(((W - w) / 2, y), ln, font=f, fill=(245, 244, 238),
                stroke_width=2, stroke_fill=(10, 10, 12))
        y += lh

# ---------------- kamera (zoom halus, easing) ----------------
def ease(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)

def lerp(a, b, u):
    return a + (b - a) * u

def cam(t):
    w0 = to_master(10, 35)
    if t < 12:
        return (w0[0], w0[1], lerp(1.0, 1.25, ease(t / 12)))
    if t < 22:
        u = ease((t - 12) / 10)
        return (lerp(w0[0], CONSTANTINOPLE[0], u),
                lerp(w0[1], CONSTANTINOPLE[1], u), lerp(1.25, 3.0, u))
    if t < 30:
        return (CONSTANTINOPLE[0], CONSTANTINOPLE[1], 3.0)
    if t < 38:
        return (CONSTANTINOPLE[0], CONSTANTINOPLE[1],
                lerp(3.0, 6.5, ease((t - 30) / 8)))
    if t < 75:
        return (CONSTANTINOPLE[0], CONSTANTINOPLE[1], 6.5)
    u = ease((t - 75) / 15)
    c55 = to_master(55, 32)
    return (lerp(CONSTANTINOPLE[0], c55[0], u),
            lerp(CONSTANTINOPLE[1], c55[1], u), lerp(6.5, 2.4, u))

# ---------------- timeline (20 event, cek silang direktori-event.md) -------------
TL_EVENTS = [
    ("8 Jan 1198", "Innocent III elected Pope", None),
    ("17 Feb 1200", "al-Adil becomes Sultan of Egypt", None),
    ("22 May 1200", "Treaty of Le Goulet", None),
    ("1201", "Riga founded", None),
    ("20 May 1202", "Syria earthquake", None),
    ("1202", "Liber Abaci written", None),
    ("1202", "John loses Normandy", None),
    ("1203", "Champa annexed by Khmer", None),
    ("1203", "Temujin defeats the Kerait", None),
    ("6 Mar 1204", "Château Gaillard falls", None),
    ("Apr 1204", "Trebizond founded", None),
    ("9 Apr 1204", "First assault fails", "9apr"),
    ("12–13 Apr 1204", "Constantinople falls", "12apr"),
    ("9 May 1204", "Baldwin crowned", "9may"),
    ("Dec 1204", "Maimonides dies in Fustat", None),
    ("14 Apr 1205", "Adrianople: Latins defeated", None),
    ("Jun 1206", "Kaixi war begins", None),
    ("Spring 1206", "Temujin proclaimed Genghis Khan", None),
    ("1206", "Aibak founds Delhi Sultanate", None),
    ("1206", "al-Jazari finishes his book", None),
]
TL_ACTIVE = {9, 11, 12, 13}  # indeks yg punya marker di peta (pull-back v3)
assert len(TL_EVENTS) == 20

def tl_active(t):
    if t < 35.66:
        return 9
    if t < 39.82:
        return 11
    if t < 54.42:
        return 12
    return 13

# Anchor offset scroll: eased antar anchor + sapuan lambat 15 dtk saat pull-back.
TL_ANCHORS = [(0.0, 0.0), (35.66, 0.0), (39.82, 58.0), (44.17, 87.0),
              (54.42, 87.0), (58.0, 116.0), (75.0, 116.0), (90.0, 232.0)]

def tl_offset(t):
    for i in range(len(TL_ANCHORS) - 1):
        t0, o0 = TL_ANCHORS[i]
        t1, o1 = TL_ANCHORS[i + 1]
        if t0 <= t <= t1:
            if t1 == t0:
                return o0
            return lerp(o0, o1, ease((t - t0) / (t1 - t0)))
    return TL_ANCHORS[-1][1]

# ---------------- gambar: Delacroix + 2 still generate + fallback snapshot -------
def load_img(path, name):
    im = Image.open(path).convert("RGB")
    print(f"      {name}: {im.size}", flush=True)
    return im

print("[3/6] memuat gambar panel...", flush=True)
dela = load_img(os.path.join(BASE, "delacroix.jpg"), "Delacroix (asli)")
still13 = load_img(os.path.join(BASE, "still-13apr.webp"), "still 13 Apr (AI)")
still9 = load_img(os.path.join(BASE, "still-9may.webp"), "still 9 May (AI)")

def _square_crop(im):
    w, h = im.size
    s = min(w, h)
    return im.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s))

def square_thumb(im, size):
    return _square_crop(im).resize((size, size), Image.LANCZOS)

def square_placeholder(size):
    im = Image.new("RGB", (size, size), (214, 200, 160))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, size - 1, size - 1], outline=(90, 70, 45), width=2)
    return im

# thumbnail tiap baris timeline (persegi, bukan bulat — gaya Lviv)
TL_THUMBS = {}
for _i, (_d, _t, _k) in enumerate(TL_EVENTS):
    if _k == "9apr":
        TL_THUMBS[_i] = "map_p1"      # diisi setelah snapshot
    elif _k == "12apr":
        TL_THUMBS[_i] = square_thumb(dela, 28)
    elif _k == "9may":
        TL_THUMBS[_i] = square_thumb(still9, 28)
    else:
        TL_THUMBS[_i] = square_placeholder(22)

# ---------------- snapshot peta P1/P2 (fallback skill §5 butir 4) ---------------
def render_map_snapshot(cx_lon, cy_lat, k, w, h):
    """Satu frame peta polos (tanpa fill multi-warna; hanya wilayah ber-event
    terakota) — dipakai sbg gambar panel P1/P2 (fallback, bukan AI)."""
    cx, cy = to_master(cx_lon, cy_lat)
    s = (w / MW) * k
    img = Image.new("RGB", (w, h), OCEAN_C)
    dr = ImageDraw.Draw(img)
    for area, e, hs in land_m:
        pts = xform_wh(e, s, cx, cy, w, h)
        if pts[:, 0].max() < -50 or pts[:, 0].min() > w + 50:
            continue
        dr.polygon([tuple(p) for p in pts], fill=PARCHMENT)
    for area, name, e, hs in pol_m:
        pts = xform_wh(e, s, cx, cy, w, h)
        if pts[:, 0].max() < -50 or pts[:, 0].min() > w + 50:
            continue
        if name in EVENT_POLYS:
            dr.polygon([tuple(p) for p in pts], fill=HIGHLIGHT)
        for hole in hs:
            hp = xform_wh(hole, s, cx, cy, w, h)
            dr.polygon([tuple(p) for p in hp], fill=OCEAN_C)
        dr.polygon([tuple(p) for p in pts], outline=STROKE)
    # bintang Konstantinopel + label (pakai koordinat gambar snapshot)
    sx, sy = xform_wh(np.array([CONSTANTINOPLE]), s, cx, cy, w, h)[0]
    star(dr, sx, sy, 12, GOLD)
    label(dr, sx + 14, sy - 8, "Constantinople", size=18)
    return img

print("[4/6] merender snapshot peta P1/P2 (fallback)...", flush=True)
# P1: Golden Horn / tembok laut — pusat sedikit barat Konstantinopel
SNAP_P1 = render_map_snapshot(28.90, 41.03, 4.5, 440, 248)
# P2: tembok darat / Blachernae — pusat sedikit barat laut, zoom lebih dekat
SNAP_P2 = render_map_snapshot(28.92, 41.03, 7.0, 440, 248)
TL_THUMBS[11] = square_thumb(SNAP_P1, 28)

# ---------------- panel CK3 (gambar + kartu perkamen menumpuk) -------------------
PW, PH = 440, 360          # ukuran panel (lebar, tinggi)
PANEL_X, PANEL_Y = 824, 48
IMG_H = 248                # tinggi gambar di atas kartu

PANELS = [
    # key, muncul, shrink_mulai, gambar, judul, tanggal, deskripsi, footer
    ("P0", 6.42, 20.5, "delacroix",
     "The Sack of Constantinople", "12–13 April 1204",
     "By the spring of 1204, the crusade stood outside Constantinople — "
     "the richest city in Christendom.",
     "Delacroix, 1840 · Public domain"),
    ("P1", 35.66, 38.5, "map_p1",
     "The First Assault Fails", "9 April 1204",
     "On the ninth of April, the first assault failed.",
     "Map detail: Cliopatria (Seshat) CC BY 4.0"),
    ("P2", 39.82, 42.8, "map_p2",
     "The Walls Are Taken", "12 April 1204",
     "Three days later, on the twelfth of April, the walls were taken.",
     "Map detail: Cliopatria (Seshat) CC BY 4.0"),
    ("P3", 44.17, 47.0, "still13",
     "The City Is Entered", "13 April 1204",
     "And the city was entered on the thirteenth.",
     "AI generated"),
    ("P4", 54.42, 60.5, "still9",
     "Baldwin Crowned", "9 May 1204",
     "A month later, on the ninth of May, Baldwin of Flanders was crowned "
     "the first Latin Emperor.",
     "AI generated"),
]

PANEL_IMG = {
    "delacroix": dela,
    "still13": still13,
    "still9": still9,
    "map_p1": SNAP_P1,
    "map_p2": SNAP_P2,
}

def build_panel(key):
    """Satu panel lengkap (gambar + kartu perkamen menumpuk di atasnya)."""
    p = next(x for x in PANELS if x[0] == key)
    _, _, _, img_key, title, date, desc, footer = p
    src = PANEL_IMG[img_key]
    img = src.resize((PW, IMG_H), Image.LANCZOS)
    card = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle([0, 0, PW - 1, PH - 1], radius=10,
                        fill=(245, 236, 210, 232), outline=(120, 95, 55),
                        width=2)
    d.rounded_rectangle([4, 4, PW - 5, IMG_H + 4], radius=8,
                        outline=(120, 95, 55), width=1)
    # (JANGAN menggambar persegi transparan di bawah gambar — ImageDraw
    #  menimpa piksel termasuk kanal alfa, jadi itu akan menghapus perkamen.)
    # gambar di atas kartu (menumpuk, sudut atas membulat mengikuti kartu)
    card_img = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    card_img.paste(img, (0, 0))
    mask = Image.new("L", (PW, PH), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([0, 0, PW - 1, IMG_H + 4], radius=10, fill=255)
    card_img.putalpha(mask)
    card = Image.alpha_composite(card, card_img)
    d = ImageDraw.Draw(card)
    # teks kartu: judul serif tebal, tanggal serif tebal coklat, deskripsi
    # serif, footer serif kecil (atribusi / label AI).
    y = IMG_H + 12
    f_title = font(20, True, serif=True)
    tlines = wrap_text(d, title, f_title, PW - 32)
    for ln in tlines:
        d.text((16, y), ln, font=f_title, fill=(30, 28, 22))
        y += 25
    d.text((16, y), date, font=font(15, True, serif=True), fill=(120, 70, 30))
    y += 23
    f_desc = font(15, serif=True)
    for ln in wrap_text(d, desc, f_desc, PW - 32):
        d.text((16, y), ln, font=f_desc, fill=(30, 28, 22))
        y += 19
    d.text((16, PH - 20), footer, font=font(11, serif=True), fill=(90, 80, 60))
    return card

PANEL_CARDS = {key: build_panel(key) for key, *_ in PANELS}

def panel_state(t, appear, shrink_start):
    """-> (alpha 0-1, scale) : muncul cepat (fade 0,4 dtk), mengecil 1 dtk,
    lalu memudar 0,6 dtk."""
    if t < appear:
        return 0.0, 1.0
    if t < appear + 0.4:
        return ease((t - appear) / 0.4), 1.0
    if t < shrink_start:
        return 1.0, 1.0
    if t < shrink_start + 1.0:
        return 1.0, lerp(1.0, 0.55, ease((t - shrink_start) / 1.0))
    if t < shrink_start + 1.6:
        return 1.0 - ease((t - shrink_start - 1.0) / 0.6), 0.55
    return 0.0, 0.55

def dotted_line(dr, p1, p2, fill, width=3, dash=8, gap=6, alpha=255):
    """Garis dot dari panel menuju lokasi event (tetap 2D di layar)."""
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    L = math.hypot(dx, dy)
    if L == 0:
        return
    ux, uy = dx / L, dy / L
    d = 0.0
    while d < L:
        e = min(d + dash, L)
        dr.line([(p1[0] + ux * d, p1[1] + uy * d),
                 (p1[0] + ux * e, p1[1] + uy * e)], fill=fill + (alpha,),
                width=width)
        d = e + gap

def draw_timeline(img, t):
    """Daftar 20 event: masking perkamen semi-opak, spine + tahun tebal,
    thumbnail persegi, aktif disorot + tetap terlihat, scroll eased kontinu."""
    active = tl_active(t)
    off = tl_offset(t)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    # frame masking: backing perkamen semi-opak + bingkai tipis
    # (menampung 12 baris: y0=96, 12*29=348 -> sampai 444)
    d.rounded_rectangle([8, 58, 440, 452], radius=10,
                        fill=(242, 233, 207, 205), outline=(90, 70, 45),
                        width=2)
    # judul daftar
    d.text((24, 66), "THE WORLD, 1198–1206", font=font(13, True),
           fill=(90, 70, 45))
    spine_x = 24
    y0, row_h, vis = 96, 29, 12
    # spine (garis vertikal) — dari judul sampai bawah jendela
    d.line([(spine_x, y0 - 6), (spine_x, y0 + vis * row_h)], fill=(90, 70, 45),
           width=2)
    for i, (date, text, _k) in enumerate(TL_EVENTS):
        y = y0 + i * row_h - off
        cy = y + 14
        if cy < y0 - 14 or cy > y0 + vis * row_h:
            continue
        is_act = (i == active)
        if is_act:
            # sorot aktif: bar penuh lebar (tetap terlihat walau scroll)
            d.rounded_rectangle([10, y + 1, 438, y + row_h - 1], radius=6,
                                fill=(178, 84, 46, 235))
        # node di spine
        r = 7 if is_act else 4
        d.ellipse([spine_x - r, cy - r, spine_x + r, cy + r],
                  fill=(178, 84, 46) if is_act else (90, 70, 45),
                  outline=(245, 236, 210), width=1)
        # thumbnail persegi (28 aktif / 22 biasa), pusat x=48 — ditempel di
        # ATAS backing masking (ov), bukan di img (agar tidak tertutup).
        th = TL_THUMBS[i]
        ts = th.size[0]
        ov.paste(th, (48 - ts // 2, int(cy - ts // 2)))
        # tahun tebal + teks (putih bila aktif, tinta bila biasa)
        f_d = font(11, True)
        f_t = font(11, is_act)
        col_d = (245, 244, 238) if is_act else (120, 70, 30)
        col_t = (245, 244, 238) if is_act else (30, 28, 22)
        d.text((72, cy - 8), date, font=f_d, fill=col_d)
        d.text((72, cy + 5), text, font=f_t, fill=col_t)
    # fade di tepi atas/bawah jendela (event lama bergeser ke atas + memudar);
    # tepi atas dimulai di bawah judul daftar (y=66) agar judul tidak ikut redup.
    fade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fade)
    fd.rectangle([8, 90, 440, 114], fill=(242, 233, 207, 110))
    fd.rectangle([8, 420, 440, 452],
                 fill=(242, 233, 207, 110))
    ov = Image.alpha_composite(ov, fade)
    img.alpha_composite(ov)

def any_panel_visible(t):
    """True bila ada panel CK3 yang sedang tampil (alfa > 0)."""
    for _key, _appear, _shrink, *_rest in PANELS:
        _a, _s = panel_state(t, _appear, _shrink)
        if _a > 0:
            return True
    return False

# ---------------- render utama ----------------
def render_frame(idx):
    t = idx / FPS
    cx, cy, k = cam(t)
    s, _, _ = view_transform(cx, cy, k)
    img = Image.new("RGB", (W, H), OCEAN_C)
    dr = ImageDraw.Draw(img)

    # darat (perkamen)
    for area, e, hs in land_m:
        pts = xform(e, s, cx, cy)
        if pts[:, 0].max() < -50 or pts[:, 0].min() > W + 50:
            continue
        dr.polygon([tuple(p) for p in pts], fill=PARCHMENT)
    # polity: HANYA wilayah ber-event diwarnai (terakota); semua batas digambar.
    for area, name, e, hs in pol_m:
        pts = xform(e, s, cx, cy)
        if pts[:, 0].max() < -50 or pts[:, 0].min() > W + 50:
            continue
        if name in EVENT_POLYS:
            dr.polygon([tuple(p) for p in pts], fill=HIGHLIGHT)
        for hole in hs:  # lubang (danau/enklave) = laut
            hp = xform(hole, s, cx, cy)
            dr.polygon([tuple(p) for p in hp], fill=OCEAN_C)
        dr.polygon([tuple(p) for p in pts], outline=STROKE)

    # (Bintang + label Konstantinopel, Venesia, dan X pertempuran digambar
    #  SETELAH overlay M1/marker dunia — lihat di bawah, sebelum perkamen —
    #  agar tidak tertutup poligon suksesor M1 yang opak. v4: label
    #  'Constantinople' tertutup poligon Latin Empire saat M1 tampil.)
    sx, sy = xform(np.array([CONSTANTINOPLE]), s, cx, cy)[0]
    vx, vy = xform(np.array([VENICE]), s, cx, cy)[0]

    # M1: partisi Bizantium muncul 61-66 dtk (fade), garis putus-putus.
    if t >= 61:
        a = min(1.0, (t - 61) / 5.0)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        for name, color, pts in SUCC_M:
            mp = xform(pts, s, cx, cy)
            od.polygon([tuple(p) for p in mp],
                       fill=color + (int(255 * a),))
            draw_dashed(od, [tuple(p) for p in mp], (20, 20, 20),
                        width=2, dash=9, gap=6)
        img = Image.alpha_composite(img.convert("RGBA"), ov)
        dr = ImageDraw.Draw(img)
        if a > 0.6 and k >= 4.5:
            for name, color, pts in SUCC_M:
                mp = xform(pts, s, cx, cy)
                ccx, ccy = mp[:, 0].mean(), mp[:, 1].mean()
                _lw = dr.textlength(name, font=font(16, True))
                lx = ccx - _lw / 2
                # geser kanan bila masuk zona timeline (x<440, y 58-452)
                # — v4: label 'Epirus' terpotong oleh backing timeline.
                if lx < 440 and 58 < ccy < 452:
                    lx = 445
                lx = min(lx, W - _lw - 16)
                if 60 < lx and 60 < ccy < H - 60:
                    label(dr, lx, ccy - 8, name, size=16)
            if t >= 66:
                label(dr, 450, 96, "Borders approximate — after the sack",
                      size=15)

    # marker dunia saat pull-back (fade 75-80 dtk) + zona perkiraan Kerait/Naiman
    if t >= 75:
        a = min(1.0, (t - 75) / 5.0)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        for name, (lon, lat) in EVENT_MARKERS.items():
            if name in ("Constantinople",):
                continue
            mx, my = xform(np.array([to_master(lon, lat)]), s, cx, cy)[0]
            if not (-30 < mx < W + 30 and -30 < my < H + 30):
                continue
            if name in ("Kerait", "Naiman"):
                # zona perkiraan: elips putus-putus + isi terakota tipis
                rx, ry = 200 * s, 140 * s
                ell = [(mx + rx * math.cos(2 * math.pi * i / 40),
                        my + ry * math.sin(2 * math.pi * i / 40))
                       for i in range(40)]
                od.ellipse([mx - rx, my - ry, mx + rx, my + ry],
                           fill=HIGHLIGHT + (int(60 * a),))
                draw_dashed(od, ell, HIGHLIGHT + (int(255 * a),), width=2,
                            dash=8, gap=6)
                _nlab = f"{name} (est.)"
                _nlw = od.textlength(_nlab, font=font(15, True))
                _nlx = mx + 10
                if _nlx + _nlw > W - 8:  # jepit ke tepi kanan (v4: terpotong)
                    _nlx = mx - 10 - _nlw
                _nlx = max(_nlx, 8)
                od.text((_nlx, my - 26), _nlab,
                        font=font(15, True), fill=(25, 25, 25, int(255 * a)),
                        stroke_width=3, stroke_fill=(245, 244, 238,
                                                      int(255 * a)))
            else:
                od.ellipse([mx - 5, my - 5, mx + 5, my + 5],
                           fill=GOLD + (int(255 * a),),
                           outline=(20, 20, 20, int(255 * a)))
                _mlw = od.textlength(name, font=font(15, True))
                _mlx = mx + 9
                if _mlx + _mlw > W - 8:
                    _mlx = mx - 9 - _mlw
                _mlx = max(_mlx, 8)
                od.text((_mlx, my - 9), name, font=font(15, True),
                        fill=(25, 25, 25, int(255 * a)),
                        stroke_width=3, stroke_fill=(245, 244, 238,
                                                      int(255 * a)))
        img = Image.alpha_composite(img.convert("RGBA"), ov)
        dr = ImageDraw.Draw(img)

    # bintang + label Konstantinopel, Venesia, X pertempuran — digambar DI
    # ATAS peta + overlay M1/marker (agar tidak tertutup poligon opak).
    star(dr, sx, sy, 13, GOLD)
    _lx, _ly = sx + 14, sy - 8
    _lw = dr.textlength("Constantinople", font=font(20, True))
    # label disembunyikan bila masuk zona timeline, atau bila ada panel
    # tampil (panel menutupi label; garis dot + judul panel sudah menandai).
    if not (_lx < 440 and 60 < _ly < 430) and not any_panel_visible(t):
        if t >= 61:
            # M1 tampil: label di ATAS bintang (tengah) agar tidak
            # bertabrakan dgn label 'Trebizond'.
            _ax = min(max(sx - _lw / 2, 445), W - _lw - 16)
            label(dr, _ax, sy - 32, "Constantinople", size=20)
        else:
            label(dr, min(_lx, W - _lw - 16), _ly, "Constantinople", size=20)
    # Venesia
    if -20 < vx < W + 20 and -20 < vy < H + 20:
        dr.ellipse([vx - 4, vy - 4, vx + 4, vy + 4], fill=GOLD,
                   outline=(20, 20, 20))
        if not (vx + 10 < 440 and 60 < vy - 8 < 430):
            label(dr, vx + 10, vy - 8, "Venice", size=16)
    # X pertempuran (9 Apr gagal) di atas bintang, t>=40,5
    if t >= 40.5:
        r = 12
        dr.line([(sx - r, sy - r), (sx + r, sy + r)], fill=(200, 60, 40),
                width=4)
        dr.line([(sx - r, sy + r), (sx + r, sy - r)], fill=(200, 60, 40),
                width=4)

    # tekstur perkamen (noise + vignette) — HANYA peta, UI tetap tajam
    img = apply_parchment(img.convert("RGB")).convert("RGBA")
    dr = ImageDraw.Draw(img)

    # timeline (masking + scroll eased + thumbnail persegi)
    draw_timeline(img, t)

    # panel CK3 + garis dot (per panel)
    ov_lines = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(ov_lines)
    for key, appear, shrink_start, _ik, _ti, _da, _de, _fo in PANELS:
        alpha, scale = panel_state(t, appear, shrink_start)
        if alpha <= 0:
            # garis dot memudar 3 dtk setelah panel hilang
            gone_at = shrink_start + 1.6
            if t < gone_at + 3.0 and t >= gone_at:
                line_a = int(255 * (1 - (t - gone_at) / 3.0))
                _nw, _nh = int(PW * 0.55), int(PH * 0.55)
                _px = PANEL_X + (PW - _nw) // 2
                _py = PANEL_Y + (PH - _nh) // 2
                dotted_line(ld, (_px, _py + _nh), (sx, sy), (25, 25, 25),
                            width=3, alpha=line_a)
            continue
        card = PANEL_CARDS[key]
        nw, nh = int(PW * scale), int(PH * scale)
        px = PANEL_X + (PW - nw) // 2
        py = PANEL_Y + (PH - nh) // 2
        if alpha < 1.0:
            card_r = card.resize((nw, nh), Image.LANCZOS)
            # alpha global: terapkan lewat mask
            _a = card_r.split()[3].point(lambda v: int(v * alpha))
            card_r.putalpha(_a)
            img.alpha_composite(card_r, (px, py))
        else:
            img.alpha_composite(card.resize((nw, nh), Image.LANCZOS), (px, py))
        # garis dot: mulai 0,3 dtk setelah panel muncul, tumbuh 0,8 dtk
        if t >= appear + 0.3:
            prog = min(1.0, (t - appear - 0.3) / 0.8)
            ex = px + (sx - px) * prog
            ey = (py + nh) + (sy - (py + nh)) * prog
            dotted_line(ld, (px, py + nh), (ex, ey), (25, 25, 25), width=3,
                        alpha=int(255 * alpha))
    img.alpha_composite(ov_lines)

    # subtitle (mengikuti VO) + ticker + legenda + atribusi
    draw_subtitle(img, t)
    line = vo_line_at(t)
    if line is None:
        _past = [l for l in VO_LINES if l[1] <= t]
        tick = _past[-1][4] if _past else VO_LINES[0][4]
    else:
        tick = line[4]
    dr = ImageDraw.Draw(img)
    ticker_bar(dr, tick)
    legend(dr)
    attribution(dr)
    return img.convert("RGB")

def main():
    os.makedirs(FRAMES_DIR, exist_ok=True)
    if ONLY:
        idxs = [int(x) for x in ONLY.split(",") if x.strip()]
    else:
        idxs = list(range(NFRAMES))
    print(f"[5/6] merender {len(idxs)} frame @ {FPS} fps "
          f"({NFRAMES} total, {DUR} dtk)...", flush=True)
    for n, i in enumerate(idxs):
        fr = render_frame(i)
        fr.save(os.path.join(FRAMES_DIR, f"frame_{i:04d}.png"))
        if (n + 1) % 120 == 0 or n == len(idxs) - 1:
            el = time.time() - T0
            print(f"      {n + 1}/{len(idxs)} frame "
                  f"(t={i / FPS:.1f} dtk, {el:.0f} dtk berlalu)", flush=True)
    if ONLY:
        print("[dev] ONLY mode: ffmpeg dilewati.", flush=True)
        return
    print("[6/6] merakit mp4 (ffmpeg, H.264 + audio bisu sementara)...",
          flush=True)
    import subprocess
    subprocess.run([
        "ffmpeg", "-y", "-framerate", str(FPS), "-i",
        os.path.join(FRAMES_DIR, "frame_%04d.png"),
        "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
        "-t", str(DUR), "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-crf", "18", "-preset", "medium",
        "-c:a", "aac", "-b:a", "128k", "-shortest", OUT_MP4,
    ], check=True)
    print(f"SELESAI {OUT_MP4}  ({time.time() - T0:.0f} dtk total)", flush=True)

if __name__ == "__main__":
    main()
