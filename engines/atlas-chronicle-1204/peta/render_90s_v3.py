#!/usr/bin/env python3
"""Tes mesin 90 detik v3 — revisi renderer, episode pilot 1204.
Perubahan v3 (atas 3 koreksi Skipper atas v2):
  1. Daftar timeline 20 EVENT (v2 hanya 5): dari inventaris event episode
     (lembar-fakta.md §5 + direktori-event.md) — termasuk event NEGARA LAIN
     di tahun yang sama (Andkhud, Bengal/Nadia, Normandia/Rouen, Naiman,
     Maimonides, Kaixi, Champa), bukan hanya sub-event jendela Dandolo.
     Baris ringkas satu baris (29px, jendela 12 baris) + scroll halus:
     event baru masuk dari bawah, lama bergeser ke atas dan memudar di
     tepi rel; event aktif TETAP TERLIHAT di posisi jendela ~9.
  2. TIAP EVENT full-screen DULU: setiap event (termasuk sub-event 9 Apr,
     12 Apr, 13 Apr, 9 May) mendapat flash full-screen singkat dari
     crop/zoom BERBEDA atas SATU gambar jendela (Delacroix flat scan) —
     satu gaya, tanpa mengarang gambar baru. Urutan: full-screen -> vanish
     (crossfade 0,6 dtk) -> timeline diperbarui (event diberi tanda) -> peta.
     Marker dunia muncul saat pull-back 75-90 (Kerait, Champa, Kaixi,
     Andkhud, Nadia, Rouen, Naiman, Fustat, Adrianople).
  3. Semua perbaikan v2 dipertahankan: kartu pop-up, daftar timeline kiri,
     perkamen, fill disiplin, label utuh.
Perubahan v2 (atas temuan Skipper atas v1 + rencana-produksi.md §5):
  1. Kartu pop-up event di segmen peta (gaya perkamen, gambar = Delacroix
     flat scan yang sama dgn ketuk 1), muncul t=40.0 (12 April) sampai akhir.
  2. Daftar timeline event vertikal di SISI KIRI peta (spine + tahun tebal +
     label singkat + thumbnail bulat; event aktif disorot). Legenda pindah
     ke pojok KANAN BAWAH.
  3. Warna isi disiplin: pewarnaan berbasis ketetanggaan (graph coloring)
     dari palet kecil warna tanah — bukan hash-acak v1.
  4. Peta = perkamen: dasar krem + noise halus + vignette lembut; laut satu
     warna tenang biru-abu yang kontras dgn darat.
  5. Label "Latin Empire": fill dulu semua, label belakangan; lebar teks
     diukur + dijepit di dalam frame; garis penuntun bila poligon terlalu
     kecil pada zoom aktif.
Renderer frame offline: proyeksi Robinson hand-coded (tabel Snyder 19 baris),
data Cliopatria 1204 (134 polity bersih), tambalan manual M1 (partisi Bizantium,
garis putus-putus = perkiraan), frame 1280x720 via PIL, rakit ffmpeg.
BUKAN video generatif. Tanpa D3/Leaflet/CDN/server.
Deviasi jujur (sama dgn v1): rasterisasi langsung PIL (rsvg/chromium/cairosvg
tidak tersedia di VM) — matematika proyeksi dan datanya identik dengan
pendekatan preview SVG; file SVG tidak diemisikan di tes ini.
Mode dev: R90S_ONLY="100,350,450" hanya merender frame indeks itu (tanpa ffmpeg).
"""
import json, math, hashlib, time, os, itertools
import numpy as np
from PIL import Image, ImageDraw, ImageFont

T0 = time.time()
BASE = os.path.dirname(os.path.abspath(__file__))
W, H = 1280, 720
FPS = 10
DUR = 90
NFRAMES = DUR * FPS
FRAMES_DIR = os.path.join(BASE, "frames_v3")
OUT_MP4 = os.path.join(BASE, "tes-90-detik-v3.mp4")
ONLY = os.environ.get("R90S_ONLY")

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def font(sz, bold=False):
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

# Kanvas master Robinson: x in [-2.666, 2.666], y in [-1.3523, 1.3523]
MW, MH = 4000, 2030
def to_master(lon, lat):
    x, y = robinson(lon, lat)
    return (x + 2.666) / 5.332 * MW, (1.3523 - y) / 2.7046 * MH

# ---------------- data ----------------
def load_geojson(path):
    with open(path) as f:
        return json.load(f)["features"]

def rings_of(geom):
    """Yield (exterior, [holes]) lon/lat ring lists, antimeridian-safe."""
    t = geom["type"]
    polys = geom["coordinates"] if t == "MultiPolygon" else [geom["coordinates"]]
    for poly in polys:
        ext = _fix_ring(poly[0])
        holes = [_fix_ring(h) for h in poly[1:]]
        yield ext, holes

def _fix_ring(ring):
    """Unwrap antimeridian: hanya geser bila loncatan antar-titik berurutan
    >180 (penyeberangan ±180 yang sesungguhnya). Poligon lebar seperti
    Eurasia (rentang 190 tanpa loncatan) TIDAK digeser — versi lama menggeser
    semua lon negatif dan menciptakan pita daratan palsu di Mediterania."""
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
    pts = np.array([to_master(lon, lat) for lon, lat in ring], dtype=np.float64)
    return pts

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

# proyeksi sekali ke kanvas master
def project_geom(geom):
    out = []
    for ext, holes in rings_of(geom):
        e = project_ring(ext)
        hs = [project_ring(h) for h in holes]
        # luas shoelace (untuk urutan gambar: terbesar dulu)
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

# ---------------- palet disiplin + graph coloring (v2, ganti hash-acak v1) --------
PARCHMENT = (233, 221, 189)          # dasar krem perkamen (daratan kosong)
PARCHMENT_HEX = "#E9DDBD"
OCEAN_C = (122, 148, 158)            # laut: satu warna tenang biru-abu
STROKE = (42, 42, 42)
GOLD = (217, 164, 65)                # emas sorot (titik aktif, pulse)
INK = (30, 28, 22)

PALETTE = ["#B98A5E", "#7E9BB5", "#7A9B6B", "#A87B8F", "#8FA98F",
           "#C2A878", "#5F8F83", "#8A7BA8", "#9B7E5E", "#A8A06B"]

def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def blend(c1, c2, a):
    return tuple(round(c1[i] * a + c2[i] * (1 - a)) for i in range(3))

def colordist(c1, c2):
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(c1, c2)))

PALETTE_RGB = [hexrgb(h) for h in PALETTE]

def raw_vertex_set(geom):
    """Himpunan vertex lon/lat mentah (tanpa unwrap) per geometri."""
    vs = set()
    t = geom["type"]
    polys = geom["coordinates"] if t == "MultiPolygon" else [geom["coordinates"]]
    for poly in polys:
        for ring in poly:
            for lon, lat in ring:
                vs.add((round(lon, 4), round(lat, 4)))
    return vs

print("[2/6] graph coloring polity (ketetanggaan dari vertex batas bersama)...", flush=True)
_vert = {}
for name, geom in polities:
    _vert.setdefault(name, set()).update(raw_vertex_set(geom))
_names = sorted(_vert)
_adj = {n: set() for n in _names}
for i, a in enumerate(_names):
    for b in _names[i + 1:]:
        if len(_vert[a] & _vert[b]) >= 2:  # berbagi segmen batas (>=2 vertex)
            _adj[a].add(b)
            _adj[b].add(a)
n_edges = sum(len(v) for v in _adj.values()) // 2
print(f"      simpul: {len(_names)}, sisi ketetanggaan: {n_edges}", flush=True)

# DSATUR: simpul dgn saturasi tertinggi dulu (tetangga sudah diwarnai
# terbanyak), lalu derajat; pilih warna dgn jarak min terbesar ke tetangga
# yang sudah diwarnai. Lalu hill-climb: perbaiki pasangan tetangga terburuk
# sampai jarak min >= 45 atau tidak ada perbaikan lagi.
_assign = {}
_sat = {n: set() for n in _names}
_uncol = set(_names)
while _uncol:
    # sorted() supaya deterministik antar-run (iterasi set str tak stabil).
    _n = max(sorted(_uncol), key=lambda x: (len(_sat[x]), len(_adj[x])))
    _used = [_assign[m] for m in _adj[_n] if m in _assign]
    _best, _best_d = None, -1.0
    for _cand in PALETTE_RGB:
        _d = min([colordist(_cand, _u) for _u in _used], default=999.0)
        if _d > _best_d:
            _best, _best_d = _cand, _d
    _assign[_n] = _best
    for _m in _adj[_n]:
        if _m in _uncol:
            _sat[_m].add(_best)
    _uncol.remove(_n)

def _worst_pair(assign):
    _m, _pr = 999.0, None
    for _a in _names:
        for _b in _adj[_a]:
            if _a < _b:
                _d = colordist(blend(assign[_a], PARCHMENT, 0.85),
                               blend(assign[_b], PARCHMENT, 0.85))
                if _d < _m:
                    _m, _pr = _d, (_a, _b)
    return _m, _pr

for _ in range(400):
    _m, _pr = _worst_pair(_assign)
    if _m >= 45 or _pr is None:
        break
    _improved = False
    for _n in _pr:
        _used = {_assign[x] for x in _adj[_n] if x != _n}
        _old = min([colordist(_assign[_n], _u) for _u in _used], default=999.0)
        for _cand in PALETTE_RGB:
            if _cand == _assign[_n]:
                continue
            _d = min([colordist(_cand, _u) for _u in _used], default=999.0)
            if _d > _old:
                _assign[_n] = _cand
                _improved = True
                break
        if _improved:
            break
    if not _improved:
        break
# verifikasi: jarak warna (sesudah blend ke perkamen 0,85) antar tetangga
POLY_FILL = {n: blend(_assign[n], PARCHMENT, 0.85) for n in _names}
_min_d, _min_pair = 999.0, None
_below = 0
for a in _names:
    for b in _adj[a]:
        if a < b:
            d = colordist(POLY_FILL[a], POLY_FILL[b])
            if d < _min_d:
                _min_d, _min_pair = d, (a, b)
            if d < 45:
                _below += 1
print(f"      jarak warna tetangga min: {_min_d:.1f} ({_min_pair[0]} vs {_min_pair[1]}); "
      f"pasangan <45: {_below} (ambang 45)", flush=True)
assert _min_d >= 40, f"graph coloring gagal: jarak min {_min_d:.1f} < 40"

# ---------------- tambalan manual M1 (perkiraan, garis putus-putus) ----------------
# Poligon lon/lat kasar dari geografi (bukan trace SVG — lihat laporan).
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

def _successor_neighbours(ring):
    """Polity Cliopatria yang bersentuhan dgn poligon successor (vertex atau
    centroid di dalam exterior-nya) — dipakai untuk cek jarak warna."""
    cx = sum(p[0] for p in ring) / len(ring)
    cy = sum(p[1] for p in ring) / len(ring)
    out = set()
    for name, geom in polities:
        for ext, _holes in rings_of(geom):
            if _point_in_ring(cx, cy, ext) or any(
                    _point_in_ring(lon, lat, ext) for lon, lat in ring):
                out.add(name)
                break
    return out

# warna successor: brute-force JOINT atas palet disiplin yang sama (10^4
# kombinasi) — maksimalkan jarak min atas pasangan successor-successor +
# successor-tetangga Cliopatria. Optimum joint palet ini = 39,1 (pasangan
# pengikat: Nicaea vs Trebizond — keduanya bertetangga dan berbagi tetangga
# Byzantine/Rum); ambang successor 35 — 39,1 jelas terbedakan, bukan
# "nyaris sama". Jangan naikkan ambang tanpa memperbesar palet.
_succ_neigh = {}
for _name, _ring in SUCCESSORS:
    _succ_neigh[_name] = _successor_neighbours(_ring)
    print(f"      successor {_name}: tetangga {sorted(_succ_neigh[_name])}",
          flush=True)
_best_combo, _best_min = None, -1.0
for _combo in itertools.product(PALETTE_RGB, repeat=len(SUCCESSORS)):
    _fills = [blend(_c, PARCHMENT, 0.85) for _c in _combo]
    _ds = []
    for _i in range(len(SUCCESSORS)):
        for _j in range(_i + 1, len(SUCCESSORS)):
            _ds.append(colordist(_fills[_i], _fills[_j]))
        for _nb in _succ_neigh[SUCCESSORS[_i][0]]:
            if _nb in POLY_FILL:
                _ds.append(colordist(_fills[_i], POLY_FILL[_nb]))
    _m = min(_ds) if _ds else 999.0
    if _m > _best_min:
        _best_min, _best_combo = _m, _combo
SUCC_FILL = {}
for (_name, _ring), _c in zip(SUCCESSORS, _best_combo):
    SUCC_FILL[_name] = blend(_c, PARCHMENT, 0.85)
print(f"      successor joint optimum: jarak warna min {_best_min:.1f} "
      f"(ambang 35)", flush=True)
assert _best_min >= 35, f"warna successor terlalu dekat tetangga ({_best_min:.1f})"

SUCC_M = []
for name, ring in SUCCESSORS:
    pts = project_ring([(lon, lat) for lon, lat in ring])
    SUCC_M.append((name, SUCC_FILL[name], pts))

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
    """Noise halus + vignette lembut di atas frame peta."""
    arr = np.asarray(img).astype(np.float32)
    arr = arr * _VIG + _NOISE
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

# ---------------- util gambar ----------------
def view_transform(cx, cy, k):
    """master -> piksel frame. k=1: lebar dunia penuh 1280."""
    s = (W / MW) * k
    return s, cx, cy

def xform(pts, s, cx, cy):
    out = np.empty_like(pts)
    out[:, 0] = (pts[:, 0] - cx) * s + W / 2
    out[:, 1] = (pts[:, 1] - cy) * s + H / 2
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

def chip(dr, x, y, text, size=26, fg=(255, 255, 255), bg=(15, 15, 15)):
    f = font(size, True)
    bb = dr.textbbox((0, 0), text, font=f)
    w, h = bb[2] - bb[0] + 24, bb[3] - bb[1] + 16
    dr.rounded_rectangle([x, y, x + w, y + h], radius=8, fill=bg)
    dr.text((x + 12, y + 7), text, font=f, fill=fg)
    return w, h

def ticker_bar(dr, text, size=30):
    """Lower-third tenang + ticker mengikuti jendela aktif."""
    f = font(size, True)
    bb = dr.textbbox((0, 0), text, font=f)
    w = bb[2] - bb[0] + 36
    x0 = (W - w) // 2
    dr.rounded_rectangle([x0, H - 62, x0 + w, H - 14], radius=8,
                         fill=(15, 18, 22))
    dr.text((x0 + 18, H - 56), text, font=f, fill=(245, 244, 238))

def legend(dr):
    """Legenda = simbol saja di pojok KANAN BAWAH (v2: pindah dari kiri bawah
    supaya tidak menabrak daftar timeline). Tanpa kotak, tanpa angka."""
    x, y = W - 232, H - 118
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
    # Pojok kanan ATAS — jangan tumpuk ticker bawah (temuan QC t=25).
    txt = "Map data: Cliopatria (Seshat) CC BY 4.0 · Borders c. 1204 approximate"
    f = font(13)
    w = dr.textlength(txt, font=f)
    dr.text((W - w - 16, 14), txt, font=f, fill=(235, 235, 228),
            stroke_width=2, stroke_fill=(20, 20, 20))

# ---------------- timeline segmen 90 dtk (J1 Dandolo) ----------------
def ease(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)

def lerp(a, b, u):
    return a + (b - a) * u

def cam(t):
    """-> (cx, cy, k) di koordinat master. (v3: ketuk-1 0-14 dtk dunia penuh
    di bawah flash utama; 14-22 dunia->Mediterania; 22-26 tahan k=3;
    26-34 mendekat k 3->6,5; 34-75 tahan k=6,5; 75-90 tarik + geser timur
    k 6,5->2,4, pusat Konstantinopel->(55,32) — dunia ikut terlihat.)"""
    w0 = to_master(10, 35)
    if t < 14:
        return (w0[0], w0[1], 1.0)
    if t < 22:  # dunia -> Mediterania timur
        u = ease((t - 14) / 8)
        return (lerp(w0[0], CONSTANTINOPLE[0], u),
                lerp(w0[1], CONSTANTINOPLE[1], u), lerp(1.0, 3.0, u))
    if t < 26:  # tahan k=3 (di bawah flash F1)
        return (CONSTANTINOPLE[0], CONSTANTINOPLE[1], 3.0)
    if t < 34:  # mendekat ke Konstantinopel
        return (CONSTANTINOPLE[0], CONSTANTINOPLE[1],
                lerp(3.0, 6.5, ease((t - 26) / 8)))
    if t < 75:
        return (CONSTANTINOPLE[0], CONSTANTINOPLE[1], 6.5)
    # pull-back + geser timur: dunia (termasuk marker negara lain) terlihat
    u = ease((t - 75) / 15)
    c55 = to_master(55, 32)
    return (lerp(CONSTANTINOPLE[0], c55[0], u),
            lerp(CONSTANTINOPLE[1], c55[1], u), lerp(6.5, 2.4, u))

def ticker(t):
    if t < 14:
        return "April 1204"
    if t < 22:
        m = 1 + (t - 14) / 8 * 3  # Jan -> Apr
        months = ["January", "February", "March", "April"]
        return f"{months[min(3, int(m) - 1)]} 1204"
    if t < 34:
        return "9 April 1204 — first assault fails"
    if t < 42:
        return "12 April 1204 — the walls are taken"
    if t < 50:
        return "13 April 1204 — the city is entered"
    if t < 58:
        return "12–15 April 1204 — three days of plunder"
    if t < 75:
        return "9 May 1204 — Baldwin crowned Latin Emperor"
    return "1204 — one empire becomes four states"

# ---------------- daftar timeline event (v3) ----------------
# 20 event terverifikasi (lembar-fakta.md §5 + direktori-event.md) —
# bukan hanya sub-event jendela Dandolo: event NEGARA LAIN di tahun yang
# sama ikut tampil (Andkhud, Bengal/Nadia, Normandia/Rouen, Naiman,
# Maimonides, Kaixi, Champa), bukan hanya sub-event jendela Dandolo.
# Thumbnail: 'delacroix-left/center/top' = crop yang sama dgn flash
# F1/F2/F4; None = cakram perkamen polos (tanpa mengarang gambar).
# Tahun+label satu baris; baris 29px, jendela 12 baris, rel y 70-418.
TL_EVENTS = [
    ("1198", "Crusade proclaimed", None),
    ("Apr 1199", "Richard dies — John king", None),
    ("1202", "Liber Abaci", None),
    ("28 Apr 1202", "John declared rebel", None),
    ("8 Sep 1202", "Dandolo takes the cross", None),
    ("24 Nov 1202", "Zara falls", None),
    ("Autumn 1203", "Temujin crushes Kerait", None),
    ("1203", "Khmer annexes Champa", None),
    ("13 Mar 1203", "Ghor sole sultan", None),
    ("6 Mar 1204", "Château Gaillard falls", None),
    ("Spring 1204", "Kaixi war decided", None),
    ("9 Apr 1204", "First assault fails", "delacroix-left"),
    ("12–13 Apr 1204", "Constantinople falls", "delacroix-center"),
    ("9 May 1204", "Baldwin crowned", "delacroix-top"),
    ("1204", "Andkhud — Ghurid crushed", None),
    ("1204", "Nadia falls — Bengal begins", None),
    ("Jun 1204", "Rouen falls — Normandy lost", None),
    ("1204", "Temujin crushes Naiman", None),
    ("Dec 1204", "Maimonides dies", None),
    ("14 Apr 1205", "Adrianople — Baldwin captured", None),
]
TL_SPINE_X = 24
TL_THUMB_X = 48
TL_TEXT_X = 72
TL_RAIL_TOP, TL_RAIL_BOT, TL_ROW_H = 70, 418, 29
# offset scroll (px) — aktif dijaga di posisi jendela ~9: saat flash F1
# berakhir (t=26) scroll sudah bergeser 2 baris sehingga event 11 aktif
# tampil di posisi 9; dst. Setelah t=82: 12 baris terakhir (8-19).
TL_OFFSET_KEYS = [(14, 0), (26, 58), (38, 87), (62, 116), (82, 232)]

def active_event(t):
    """Indeks event aktif — berpindah SETELAH flash-nya berakhir (urutan:
    full-screen dulu, baru timeline diperbarui)."""
    if t < 26:
        return 9    # Château Gaillard (6 Mar 1204)
    if t < 38:
        return 11   # 9 Apr — first assault fails
    if t < 62:
        return 12   # 12–13 Apr — Constantinople falls
    return 13       # 9 May — Baldwin crowned

def tl_offset(t):
    """Offset scroll daftar (px), interpolasi halus antar keyframe."""
    if t <= TL_OFFSET_KEYS[0][0]:
        return float(TL_OFFSET_KEYS[0][1])
    if t >= TL_OFFSET_KEYS[-1][0]:
        return float(TL_OFFSET_KEYS[-1][1])
    for (t0, o0), (t1, o1) in zip(TL_OFFSET_KEYS, TL_OFFSET_KEYS[1:]):
        if t0 <= t < t1:
            return lerp(o0, o1, ease((t - t0) / (t1 - t0)))
    return float(TL_OFFSET_KEYS[-1][1])

def _circle_thumb(src_img, size):
    """Crop persegi tengah -> lingkaran (RGBA)."""
    w, h = src_img.size
    s = min(w, h)
    sq = src_img.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s))
    sq = sq.resize((size, size), Image.LANCZOS).convert("RGBA")
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, size - 1, size - 1], fill=255)
    sq.putalpha(mask)
    return sq

def _disc_thumb(size):
    """Cakram perkamen polos (tanpa teks tahun — terlalu sempit di 22px;
    tanggal sudah ada di baris teks)."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    dr.ellipse([1, 1, size - 2, size - 2], fill=(239, 227, 192, 255),
               outline=(90, 70, 45, 255), width=2)
    return img

def draw_timeline(img, t):
    """Daftar vertikal 20 event di sisi KIRI (tanpa panel, tanpa nomor):
    spine tipis + node + thumbnail bulat + tahun tebal + label satu baris.
    Scroll halus: event baru masuk dari bawah, lama bergeser ke atas dan
    memudar di tepi rel (fade per-baris). Aktif = cincin emas + tahun emas
    dan TETAP TERLIHAT di posisi jendela ~9; selesai = node emas terisi;
    mendatang = diredupkan. Mengembalikan img baru (alpha_composite)."""
    act = active_event(t)
    off = tl_offset(t)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    dr.line([(TL_SPINE_X, TL_RAIL_TOP), (TL_SPINE_X, TL_RAIL_BOT)],
            fill=(138, 109, 59, 255), width=2)
    for i, (year, lab, src) in enumerate(TL_EVENTS):
        cy = TL_RAIL_TOP + i * TL_ROW_H + TL_ROW_H // 2 - off
        if cy < TL_RAIL_TOP - TL_ROW_H or cy > TL_RAIL_BOT + TL_ROW_H:
            continue
        # fade per-baris di tepi rel: penuh di tengah, 0 di luar rel.
        a_row = (min(1.0, max(0.0, (cy - 58) / 24.0))
                 * min(1.0, max(0.0, (430 - cy) / 24.0)))
        if a_row <= 0.01:
            continue
        is_act = (i == act)
        done = (i < act)
        r = 14 if is_act else 11
        nr = 7 if is_act else 5
        row = Image.new("RGBA", (430, 40), (0, 0, 0, 0))
        rr = ImageDraw.Draw(row)
        rc = 20  # pusat baris di koordinat row
        rr.ellipse([TL_SPINE_X - nr, rc - nr, TL_SPINE_X + nr, rc + nr],
                   fill=GOLD + (255,) if (is_act or done)
                   else (239, 227, 192, 255),
                   outline=(90, 70, 45, 255), width=2)
        rr.line([(TL_SPINE_X + nr, rc), (TL_THUMB_X - r, rc)],
                fill=(138, 109, 59, 255), width=2)
        th = THUMB_CACHE[(src, r * 2)]
        row.paste(th, (TL_THUMB_X - r, rc - r), th)
        rr.ellipse([TL_THUMB_X - r, rc - r, TL_THUMB_X + r, rc + r],
                   outline=GOLD + (255,) if is_act else (90, 70, 45, 255),
                   width=3 if is_act else 2)
        col_y = (122, 90, 20, 255) if is_act else (
            (70, 56, 38, 255) if done else (122, 112, 96, 255))
        col_l = (30, 28, 22, 255) if (is_act or done) else (130, 120, 104, 255)
        f_y = font(14, True)
        f_l = font(13, is_act)
        rr.text((TL_TEXT_X, rc - 10), year, font=f_y, fill=col_y,
                stroke_width=2, stroke_fill=(239, 227, 192, 255))
        yw = rr.textlength(year, font=f_y)
        rr.text((TL_TEXT_X + yw + 6, rc - 9), lab, font=f_l, fill=col_l,
                stroke_width=2, stroke_fill=(239, 227, 192, 255))
        if a_row < 1.0:
            al = row.split()[3].point(lambda v: int(v * a_row))
            row.putalpha(al)
        ov.paste(row, (0, int(round(cy)) - 20), row)
    return Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")

# ---------------- kartu pop-up event (v2) ----------------
CARD_T0 = 40.0   # muncul saat 12 April (ticker mencapai 12 April t≈40,3)
CARD_X, CARD_Y, CARD_W = 948, 56, 316
CARD_TITLE = "The Sack of Constantinople"
CARD_DATE = "12–13 April 1204"
CARD_CREDIT = "Delacroix, 1840 · Public domain"

def build_card():
    """Satu gaya kartu perkamen untuk semua kartu episode ini: latar kertas
    tua, border tipis gelap, sudut sedikit membulat; gambar di atas, judul
    tebal, tanggal di bawah. Gambar = Delacroix flat scan (sama dgn ketuk 1)."""
    iw, ih = 300, 168
    title_sz = 19
    while True:
        f_t = font(title_sz, True)
        if ImageDraw.Draw(Image.new("RGB", (10, 10))).textlength(
                CARD_TITLE, font=f_t) <= CARD_W - 24 or title_sz <= 14:
            break
        title_sz -= 1
    ch = 8 + ih + 8 + title_sz + 6 + 20 + 4 + 15 + 10
    card = Image.new("RGBA", (CARD_W, ch), (0, 0, 0, 0))
    dr = ImageDraw.Draw(card)
    dr.rounded_rectangle([0, 0, CARD_W - 1, ch - 1], radius=10,
                         fill=(242, 233, 207, 255), outline=(74, 58, 38, 255),
                         width=2)
    pic = dela_base.resize((iw, ih), Image.LANCZOS).convert("RGBA")
    card.paste(pic, (8, 8), pic)
    dr.rectangle([8, 8, 8 + iw - 1, 8 + ih - 1], outline=(74, 58, 38, 255),
                 width=1)
    y = 8 + ih + 8
    dr.text((12, y), CARD_TITLE, font=font(title_sz, True), fill=(30, 24, 16, 255))
    y += title_sz + 6
    dr.text((12, y), CARD_DATE, font=font(15, True), fill=(90, 66, 30, 255))
    y += 20 + 4
    dr.text((12, y), CARD_CREDIT, font=font(12), fill=(110, 95, 70, 255))
    return card

def draw_card(img, t):
    """Pop-in fade + scale kecil ±0,5 dtk, lalu bertahan sampai akhir segmen."""
    if t < CARD_T0:
        return
    u = ease((t - CARD_T0) / 0.5)
    scale = 0.92 + 0.08 * u
    cw, ch = card_img.size
    nw, nh = max(1, int(cw * scale)), max(1, int(ch * scale))
    c = card_img.resize((nw, nh), Image.LANCZOS)
    alpha = c.split()[3].point(lambda a: int(a * u))
    c.putalpha(alpha)
    cx, cy = CARD_X + cw // 2, CARD_Y + ch // 2
    img.paste(c, (cx - nw // 2, cy - nh // 2), c)

# ---------------- flash full-screen per event (v3) ----------------
# Setiap event (termasuk sub-event) dapat ketuk-1 full-screen DULU dari
# crop/zoom BERBEDA atas SATU gambar jendela (Delacroix flat scan) —
# satu gaya, tanpa mengarang gambar baru. Flash singkat (4 dtk, F0 14 dtk),
# fade in 0,4 dtk + fade out 0,6 dtk (crossfade ke peta di bawahnya).
# Crop 16:9 atas flat scan 1092x920 (x0, y0, x1, y1).
FLASH_CROPS = {
    "main": (0, 153, 1092, 767),
    "left": (0, 120, 820, 581),
    "center": (136, 153, 956, 614),
    "bottom-left": (0, 300, 820, 761),
    "top": (136, 40, 956, 501),
}
# (t0, t1, crop, label chip, zoom akhir Ken Burns)
FLASHES = [
    (0.0, 14.0, "main", "Constantinople — 12–13 April 1204", 1.08),
    (22.0, 26.0, "left", "9 April 1204 — first assault fails", 1.05),
    (34.0, 38.0, "center", "12 April 1204 — the walls are taken", 1.05),
    (46.0, 50.0, "bottom-left", "13 April 1204 — the city is entered", 1.05),
    (58.0, 62.0, "top", "9 May 1204 — Baldwin crowned Latin Emperor", 1.05),
]

def flash_at(t):
    """-> (crop, label, t0, t1, zoom_akhir) bila t di dalam sebuah flash."""
    for (t0, t1, key, lab, zend) in FLASHES:
        if t0 <= t < t1:
            return (key, lab, t0, t1, zend)
    return None

def flash_alpha(t, t0, t1):
    """Amplop flash: fade in 0,4 dtk, penuh, fade out 0,6 dtk."""
    if t - t0 < 0.4:
        return ease((t - t0) / 0.4)
    if t1 - t < 0.6:
        return ease((t1 - t) / 0.6)
    return 1.0

def flash_image(t, t0, t1, key, zend):
    """Crop flash + Ken Burns pelan (zoom 1,00 -> zend) -> frame 1280x720."""
    x0, y0, x1, y1 = FLASH_CROPS[key]
    u = ease((t - t0) / (t1 - t0))
    z = lerp(1.0, zend, u)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    w, h = (x1 - x0) / z, (y1 - y0) / z
    sx0 = int(round(cx - w / 2))
    sy0 = int(round(cy - h / 2))
    sx1 = int(round(sx0 + w))
    sy1 = int(round(sy0 + h))
    sx0 = max(0, min(dw - 2, sx0))
    sy0 = max(0, min(dh - 2, sy0))
    sx1 = max(sx0 + 2, min(dw, sx1))
    sy1 = max(sy0 + 2, min(dh, sy1))
    return delacroix.crop((sx0, sy0, sx1, sy1)).resize((W, H), Image.LANCZOS)

def _square_crop(rect, size=461):
    """Kotak tengah dari crop flash — sumber thumbnail bulat timeline."""
    x0, y0, x1, y1 = rect
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    s = min(size, x1 - x0, y1 - y0)
    return delacroix.crop((cx - s // 2, cy - s // 2, cx + s // 2, cy + s // 2))

# ---------------- render ----------------
delacroix = Image.open(os.path.join(BASE, "delacroix.jpg")).convert("RGB")
# crop 4:3 -> 16:9 (tengah), simpan sebagai base Ken Burns
dw, dh = delacroix.size
crop_h = int(dw * 9 / 16)
top = (dh - crop_h) // 2
dela_base = delacroix.crop((0, top, dw, top + crop_h))
# sumber thumbnail bulat timeline: kotak tengah dari crop flash yang sama
# (9 Apr = left, 12 Apr = center, 9 May = top) + cakram polos; dihitung
# sekali di sini (bukan per frame).
THUMB_SRC = {
    "delacroix-left": _square_crop(FLASH_CROPS["left"]),
    "delacroix-center": _square_crop(FLASH_CROPS["center"]),
    "delacroix-top": _square_crop(FLASH_CROPS["top"]),
}
THUMB_CACHE = {}
for _src, _sq in THUMB_SRC.items():
    for _sz in (22, 28):
        THUMB_CACHE[(_src, _sz)] = _circle_thumb(_sq, _sz)
for _sz in (22, 28):
    THUMB_CACHE[(None, _sz)] = _disc_thumb(_sz)
card_img = build_card()
print(f"[3/6] kartu pop-up: {card_img.size}px, muncul t={CARD_T0} "
      f"(cue SFX pop-up t={CARD_T0:.1f} dtk) — SFX dipasang di perakitan", flush=True)

frame_ids = sorted(int(x) for x in ONLY.split(",")) if ONLY else range(NFRAMES)
os.makedirs(FRAMES_DIR, exist_ok=True)
print(f"[4/6] render {len(list(frame_ids)) if ONLY else NFRAMES} frame @ {FPS} fps ...",
      flush=True)
t_render = time.time()
for fi in frame_ids:
    t = fi / FPS
    img = Image.new("RGB", (W, H), OCEAN_C)
    dr = ImageDraw.Draw(img)
    # --- peta selalu dirender di bawah; flash (bila aktif) menutupinya ---
    if True:
        # --- peta ---
        cx, cy, k = cam(t)
        s, _, _ = view_transform(cx, cy, k)
        # daratan netral (perkamen)
        for area, e, hs in land_m:
            pts = xform(e, s, cx, cy)
            if pts[:, 0].max() < 0 or pts[:, 0].min() > W or pts[:, 1].max() < 0 or pts[:, 1].min() > H:
                continue
            dr.polygon([tuple(p) for p in pts], fill=PARCHMENT)
            for h in hs:
                hp = xform(h, s, cx, cy)
                dr.polygon([tuple(p) for p in hp], fill=OCEAN_C)
        # polity 1204 (terbesar dulu)
        for area, name, e, hs in pol_m:
            pts = xform(e, s, cx, cy)
            if pts[:, 0].max() < -50 or pts[:, 0].min() > W + 50 or pts[:, 1].max() < -50 or pts[:, 1].min() > H + 50:
                continue
            dr.polygon([tuple(p) for p in pts], fill=POLY_FILL[name],
                       outline=STROKE)
            for h in hs:
                hp = xform(h, s, cx, cy)
                dr.polygon([tuple(p) for p in hp], fill=OCEAN_C)
        # marker Konstantinopel: bintang + pulse halus
        sx, sy = xform(np.array([CONSTANTINOPLE]), s, cx, cy)[0]
        pulse = (t % 2.0) / 2.0
        r = 14 + pulse * 26
        dr.ellipse([sx - r, sy - r, sx + r, sy + r], outline=(255, 210, 90),
                   width=2)
        star(dr, sx, sy, 13, (255, 190, 60))
        # label teks disembunyikan saat pull-back 75-90 (bintang + pulse tetap)
        if t < 75:
            label(dr, sx + 20, sy - 12, "Constantinople", size=21)
        # marker pertempuran 9 Apr (muncul t>=26 — setelah flash F1 berakhir,
        # selaras dgn ticker/active; v2: t>=37)
        if t >= 26:
            dr.line([(sx - 9, sy - 40), (sx + 9, sy - 22)], fill=(200, 40, 30), width=4)
            dr.line([(sx + 9, sy - 40), (sx - 9, sy - 22)], fill=(200, 40, 30), width=4)
        # Venice (bila dalam frame; disembunyikan bila jatuh di zona daftar
        # timeline kiri — labelnya akan tertutup baris timeline, v3 t=45/65)
        vx, vy = xform(np.array([VENICE]), s, cx, cy)[0]
        if 0 <= vx < W and 0 <= vy < H and not (vx < 440 and 60 < vy < 430):
            dr.rectangle([vx - 5, vy - 5, vx + 5, vy + 5], fill=(25, 25, 25))
            label(dr, vx + 10, vy - 10, "Venice", size=18)
        # --- M1: partisi muncul 55-60 dtk (fade), lalu bertahan ---
        if t >= 55:
            a = min(1.0, (t - 55) / 5)
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            od = ImageDraw.Draw(ov)
            # PASS 1 — semua fill + garis putus-putus dulu ...
            succ_screen = []
            for name, col, pts in SUCC_M:
                pp = xform(pts, s, cx, cy)
                fill = col + (int(215 * a),)
                od.polygon([tuple(p) for p in pp], fill=fill)
                draw_dashed(od, [tuple(p) for p in pp], (30, 30, 30, int(255 * a)),
                            width=3)
                succ_screen.append((name, pp))
            img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
            dr = ImageDraw.Draw(img)
            # PASS 2 — ... baru semua label (v1: label Latin tertutup fill
            # Epirus yang digambar sesudahnya -> "Lati...mpire").
            # Gerbang v3: label successor hanya bila zoom cukup dekat (k>=4,5).
            if a > 0.6 and k >= 4.5:
                fnt = font(19, True)
                # Rect label "Constantinople" (digambar belakangan di atas
                # overlay) dicadangkan dulu — v2 ronde 1: label "Trebizond"
                # tertutup label ini ("Trebi" hilang, tersisa "zond").
                f_const = font(21, True)
                const_w = dr.textlength("Constantinople", font=f_const)
                reserved = [(sx + 20 - 4, sy - 12 - 4,
                             sx + 20 + const_w + 4, sy - 12 + 28 + 4)]
                placed = []
                for name, pp in succ_screen:
                    xs, ys = pp[:, 0], pp[:, 1]
                    bx0, bx1, by0, by1 = xs.min(), xs.max(), ys.min(), ys.max()
                    bw = dr.textlength(name, font=fnt)
                    bcx, bcy = (bx0 + bx1) / 2, (by0 + by1) / 2
                    fits = (bx1 - bx0 >= bw + 8) and (by1 - by0 >= 26)
                    tx = min(max(bcx - bw / 2, 8), W - 8 - bw)
                    ty = bcy - 12 if fits else max(8, by0 - 32)
                    # hindari tabrakan dgn label Constantinople + label
                    # successor lain: geser ke bawah sampai bersih.
                    for _try in range(6):
                        rect = (tx - 4, ty - 4, tx + bw + 4, ty + 28)
                        hit = [r for r in reserved + placed
                               if not (rect[2] < r[0] or rect[0] > r[2]
                                       or rect[3] < r[1] or rect[1] > r[3])]
                        if not hit:
                            break
                        ty = max(r[3] for r in hit) + 5
                    placed.append((tx - 4, ty - 4, tx + bw + 4, ty + 28))
                    # garis penuntun bila label akhirnya di luar poligon
                    if ty > by1:
                        dr.line([(bcx, by1), (tx + bw / 2, ty + 24)],
                                fill=(25, 25, 25), width=2)
                    elif ty + 24 < by0:
                        dr.line([(bcx, by0), (tx + bw / 2, ty + 24)],
                                fill=(25, 25, 25), width=2)
                    dr.text((tx, ty), name, font=fnt,
                            fill=(25, 25, 25, int(255 * a)),
                            stroke_width=3, stroke_fill=(245, 244, 238, int(255 * a)))
            if t >= 60:
                # catatan batas perkiraan — pindah kiri bawah (v2: kiri atas
                # dipakai daftar timeline); font kecil supaya tidak menabrak
                # ticker tengah.
                label(dr, 18, H - 38, "Borders approximate", size=15)
            # Marker di ATAS overlay partisi (temuan QC v3: bintang + label
            # tertutup fill successor yang digambar belakangan).
            pulse2 = (t % 2.0) / 2.0
            r2 = 14 + pulse2 * 26
            dr.ellipse([sx - r2, sy - r2, sx + r2, sy + r2], outline=(255, 210, 90), width=2)
            star(dr, sx, sy, 13, (255, 190, 60))
            if t < 75:
                label(dr, sx + 20, sy - 12, "Constantinople", size=21)
            if t >= 26:
                dr.line([(sx - 9, sy - 40), (sx + 9, sy - 22)], fill=(200, 40, 30), width=4)
                dr.line([(sx + 9, sy - 40), (sx - 9, sy - 22)], fill=(200, 40, 30), width=4)
        # --- marker dunia saat pull-back 75-90 (fade 75-80): event negara
        # lain di tahun yang sama — bukti "event tidak sepi". X = pertempuran,
        # ■ = kota; label 12px tebal. Adrianople: label ke kiri (hindari
        # bintang Konstantinopel).
        if t >= 75:
            _wm = [
                (110.0, 48.0, "X", "Kerait", 1),
                (109.2, 13.8, "S", "Champa", 1),
                (114.0, 34.5, "X", "Kaixi", 1),
                (65.2, 36.9, "X", "Andkhud", 1),
                (88.4, 23.4, "S", "Nadia", 1),
                (1.1, 49.4, "S", "Rouen", 1),
                (100.0, 47.0, "X", "Naiman", 1),
                (31.2, 30.0, "S", "Fustat", 1),
                (26.5, 41.7, "X", "Adrianople", -1),
            ]
            _wa = min(1.0, (t - 75) / 5)
            _wov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            _wd = ImageDraw.Draw(_wov)
            _f12 = font(12, True)
            for _lon, _lat, _kind, _lab, _side in _wm:
                _mx, _my = xform(np.array([to_master(_lon, _lat)]), s, cx, cy)[0]
                # lewati marker yang terpotong tepi frame (v3 t=85: X di tepi
                # kanan terbelah dua — margin 16px, bukan 8)
                if not (16 <= _mx < W - 16 and 16 <= _my < H - 16):
                    continue
                if _kind == "X":
                    _wd.line([(_mx - 6, _my - 6), (_mx + 6, _my + 6)],
                             fill=(200, 40, 30, 255), width=3)
                    _wd.line([(_mx + 6, _my - 6), (_mx - 6, _my + 6)],
                             fill=(200, 40, 30, 255), width=3)
                else:
                    _wd.rectangle([_mx - 5, _my - 5, _mx + 5, _my + 5],
                                  fill=(25, 25, 25, 255))
                # label hanya bila di luar zona daftar timeline (x>=440) —
                # v3 t=85: label Rouen/Adrianople/Venice menabrak baris timeline
                if _mx >= 440:
                    _tw = _wd.textlength(_lab, font=_f12)
                    _tx = _mx + 10 if _side > 0 else _mx - 10 - _tw
                    _wd.text((_tx, _my - 7), _lab, font=_f12, fill=(25, 25, 25, 255),
                             stroke_width=2, stroke_fill=(245, 244, 238, 255))
            if _wa < 1.0:
                _al = _wov.split()[3].point(lambda v: int(v * _wa))
                _wov.putalpha(_al)
            img = Image.alpha_composite(img.convert("RGBA"), _wov).convert("RGB")
            dr = ImageDraw.Draw(img)
        # --- flash full-screen? (F0 0-14, F1 22-26, F2 34-38, F3 46-50,
        # F4 58-62): peta di bawah sudah dirender; flash menutupinya dgn
        # crossfade, lalu label chip + credit chip + ticker di atasnya.
        # Di luar flash: chrome peta (timeline + kartu pop-up + legenda).
        fl = flash_at(t)
        if fl is not None:
            _key, _lab, _ft0, _ft1, _zend = fl
            img = apply_parchment(img)
            dr = ImageDraw.Draw(img)
            _fa = flash_alpha(t, _ft0, _ft1)
            _fimg = flash_image(t, _ft0, _ft1, _key, _zend).convert("RGBA")
            _fimg.putalpha(int(255 * _fa))
            img = Image.alpha_composite(img.convert("RGBA"), _fimg).convert("RGB")
            dr = ImageDraw.Draw(img)
            chip(dr, 36, 36, _lab, size=28)
            # credit chip di KANAN ATAS saat flash (v3: di bawah menabrak
            # ticker yang memanjang mengikuti label event).
            chip(dr, W - 430, 14, "Delacroix, 1840 · Public domain", size=15,
                 bg=(15, 15, 15))
            ticker_bar(dr, ticker(t))
        else:
            img = draw_timeline(img, t)
            dr = ImageDraw.Draw(img)
            draw_card(img, t)
            legend(dr)
            attribution(dr)
            ticker_bar(dr, ticker(t))
            # perkamen: noise halus + vignette lembut (hanya segmen peta)
            img = apply_parchment(img)
    img.save(os.path.join(FRAMES_DIR, f"frame_{fi:04d}.png"))
    if fi % 150 == 0:
        print(f"      frame {fi}/{NFRAMES} ({time.time()-t_render:.0f} dtk)", flush=True)
print(f"[5/6] render selesai: {time.time()-t_render:.1f} dtk", flush=True)

if ONLY:
    print("[6/6] mode ONLY — ffmpeg dilewati", flush=True)
else:
    # ---------------- rakit ffmpeg ----------------
    print("[6/6] rakit mp4 ...", flush=True)
    import subprocess
    cmd = ["ffmpeg", "-y", "-v", "error",
           "-framerate", str(FPS), "-i", os.path.join(FRAMES_DIR, "frame_%04d.png"),
           "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
           "-map", "0:v", "-map", "1:a",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "25",
           "-c:a", "aac", "-shortest", "-movflags", "+faststart",
           OUT_MP4]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr)
        raise SystemExit("ffmpeg gagal")
print("selesai total: %.1f dtk (%.2f jam)" % (time.time() - T0, (time.time() - T0) / 3600), flush=True)
