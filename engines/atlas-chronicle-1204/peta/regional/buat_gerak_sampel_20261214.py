#!/usr/bin/env python3
"""Gerak sampel pembuka + V076-V079 — perbaikan review Opus putaran 2 §3-4, §8.

Satu geometri jalur A di dalam klip (bukan gambar ulang jalur B):
- V078: terrain DEM, sungai (seine-river-gaillard.json, gate 0,0% >15 m),
  jembatan/jalan/perisai leader dari buat_pertempuran_gaillard_v16_opus0250.py.
  Garnisun 2 blok DI DALAM cakram kastel; formasi Prancis v16 di dataran
  tenggara berhenti di depan kastel; label Philip (perisai) bergerak
  bersama blok pemimpin; tidak ada blok di air/di balik label/melintasi
  kastel (jalur lewat titik berangkat v16 di timur sungai).
- V076-V077: Seine v25 bertanggal 1203; sungai dari
  seine-river-regional.json (NE + telusur lembah DEM, gate regional
  2,62% panjang >15 m di atas dasar lembah, <=5%), diperpanjang centerline
  NE sampai tepi frame/muara supaya garis menyambung.
- Panah Philip satu siluet utuh (tiru klip-seine-v25-panah-philip.mp4),
  mulai tampil saat kamera +-700 km, kepala diskala menurut lebar frame.
- Transisi V077->V078: basis terrain TANPA label; semua label digambar
  SEKALI per frame di ruang layar (gaya polos jalur B di atas terrain A),
  jadi crossfade tidak pernah menggandakan label atau menampakkan tepi
  kanvas. Blok Prancis mulai dari posisi akhir Philip regional
  (800,458 frame v25) lalu bergerak ke formasi v16.
- Pembuka dunia->R1: kanvas R1 diperlebar 4200 km, crossfade hanya
  sesudah kamera seluruhnya di dalam kanvas R1 (3800->2700 km).
- Border putus-putus dipotong mask darat (tidak berjalan di laut).
- Skala di kiri bawah (tidak menutup CHAMPAGNE/tepi kanan); cakram Paris
  tidak menutupi label Philip/FRANCE (posisi label digeser, dicek gate).
- V079: zoom awal Ken Burns 1,05 (strip hitam kiri hilang), menyatu ke
  kurva lama sebelum V080 supaya sambungan tidak meloncat.

Klip dirender per baris ke gerak-sampel-20261214/ + salinan visual-baris/.
TIDAK merakit sampel final. Pakai --kunci-saja untuk frame kunci saja,
--klip V076,V077 untuk subset.
"""
import argparse, json, math, os, shutil, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance
from scipy import ndimage

BASE = "../.."
IKON = os.path.join(BASE, "ikon-peta-ukiran")
sys.path.insert(0, os.path.join(BASE, "peta/regional"))
sys.path.insert(0, IKON)
import render_r1_layak_20261214 as M
import render_peta_regional_uji90 as R
import palet_peta as PAL
import buat_relief as BR
import sungai_seine_ne_dem as SUNGAI
import buat_pertempuran_gaillard_v16_opus0250 as G16

OUT = os.path.join(BASE, "gerak-sampel-20261214")
os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1280, 720, 30
INK, HALO, CREAM = M.INK, M.HALO, M.CREAM
FRANCE, ANGEVIN, NORM = M.FRANCE, M.ANGEVIN, M.NORM
WATER = PAL.WATER
CASTLE = (1.403, 49.238)
G_CENTER = (1.417, 49.238)          # pusat frame Gaillard v16 (80 km)
PARIS = (2.352, 48.857)
# posisi Philip regional di dataran utara Seine (review Opus putaran 3
# penahan 1: titik lama (1.758,48.997) berada di atas sungai).
# (1040,420) frame v16; >=15 px dari tepi sungai pada lebar 540-85 km.
PHILIP_REG = (1.761, 49.204)
PHILIP_V16 = (1040, 420)            # titik yang sama di koordinat frame v16

# ---------- util ----------
def clamp01(v):
    return min(1.0, max(0.0, v))

def smooth(v):
    v = clamp01(v)
    return v * v * (3 - 2 * v)

def ease(t):
    return t * t * (3 - 2 * t)

def lerp(a, b, t):
    return a + (b - a) * t

def alpha_below(w, start, full):
    """0 saat w>=start, 1 saat w<=full (start>full), halus di log w."""
    if w >= start:
        return 0.0
    if w <= full:
        return 1.0
    return smooth((math.log(start) - math.log(w)) /
                  (math.log(start) - math.log(full)))

def alpha_above(w, full, end):
    """1 saat w>=full, 0 saat w<=end (full>end)."""
    if w >= full:
        return 1.0
    if w <= end:
        return 0.0
    return smooth((math.log(w) - math.log(end)) /
                  (math.log(full) - math.log(end)))

def proj(clon, clat, w_km, lon, lat):
    ppk = W / w_km
    return (W / 2 + (lon - clon) * 111.32 * math.cos(math.radians(clat)) * ppk,
            H / 2 - (lat - clat) * 110.57 * ppk)

def cam(keys, t):
    if t <= keys[0][0]:
        return keys[0][1:]
    for (t0, *a), (t1, *b) in zip(keys, keys[1:]):
        if t <= t1:
            u = ease((t - t0) / (t1 - t0))
            return (lerp(a[0], b[0], u), lerp(a[1], b[1], u),
                    math.exp(lerp(math.log(a[2]), math.log(b[2]), u)))
    return keys[-1][1:]

# ---------- geometri sungai jalur A (lonlat) ----------
def regional_river_lonlat():
    """seine-river-regional.json (px frame 470 km) -> lonlat, diperpanjang
    centerline NE di hulu (sampai sumber) dan muara (sampai laut)."""
    R.W, R.H = 3840, 2160
    fr = R.Frame(0.55, 49.35, 1100)
    cx, cy = fr.p1(0.95, 49.32)
    cw = int(3840 * 470 / 1100); ch = int(cw * 9 / 16)
    box = (int(cx - cw / 2), int(cy - ch / 2))
    scale = 1280 / cw
    pts_px = json.load(open(os.path.join(
        IKON, "seine-river-regional.json")))["polilini_px"][0]
    out = []
    for px, py in pts_px:
        x = box[0] + px / scale
        y = box[1] + py / scale
        yv = fr.y0 - (y + 0.5 - R.H / 2) / (fr.S * fr.y_stretch)
        lat_abs = float(np.interp(min(abs(yv) / 1.3523, 1.0), R.RY,
                                  np.arange(19) * 5.0))
        lat = math.copysign(lat_abs, yv)
        rx = float(np.interp(lat_abs, np.arange(19) * 5.0, R.RX))
        xv = fr.x0 + (x + 0.5 - R.W / 2) / fr.S
        lon = math.degrees(xv / (0.8487 * rx))
        out.append((lon, lat))
    ne = SUNGAI.seine_ne()
    def nearest(p):
        return min(range(len(ne)),
                   key=lambda i: (ne[i][0] - p[0]) ** 2 + (ne[i][1] - p[1]) ** 2)
    i0, i1 = nearest(out[0]), nearest(out[-1])
    full = ne[:i0] + out + ne[i1 + 1:]
    # buang ekor spike balik-arah di titik sambung NE<->telusur DEM
    # (cabang palsu review Opus putaran 3 penahan 3): titik tengah
    # segmen pendek (<1,5 km) yang arahnya berbalik >135 derajat.
    berubah = True
    while berubah:
        berubah = False
        for i in range(1, len(full) - 1):
            a = (full[i][0] - full[i-1][0], full[i][1] - full[i-1][1])
            b = (full[i+1][0] - full[i][0], full[i+1][1] - full[i][1])
            na, nb = math.hypot(*a), math.hypot(*b)
            if 0 < na < 0.02 and 0 < nb < 0.02 and \
                    (a[0]*b[0] + a[1]*b[1]) / (na * nb) < -0.7:
                del full[i]; berubah = True; break
    # pangkas tonjolan/cabang palsu telusur DEM (review Opus sampel
    # putaran 4 §2): loop tenggara Paris, loop kecil barat Rouen, dan
    # hairpin selatan di timur muara yang terbaca sebagai cabang pendek.
    for lon0, lon1, lat0, lat1 in ((3.845, 3.875, 48.560, 48.572),
                                   (0.864, 0.876, 49.434, 49.445),
                                   (0.500, 0.530, 49.438, 49.462)):
        full = [p for p in full
                if not (lon0 < p[0] < lon1 and lat0 < p[1] < lat1)]
    # muara diarahkan ke mulut teluk yang tergambar (kanal selatan
    # estuari), bukan titik manual lama (0.30,49.505) di daratan merah
    full += [(0.46, 49.472), (0.42, 49.462), (0.38, 49.456),
             (0.33, 49.451), (0.27, 49.450), (0.20, 49.450)]
    ded = [full[0]]
    for p in full[1:]:
        if math.hypot(p[0] - ded[-1][0], p[1] - ded[-1][1]) > 0.004:
            ded.append(p)
    return ded

def gaillard_river_lonlat(regional):
    """seine-river-gaillard.json (px frame 80 km) -> lonlat, diperpanjang
    polilini regional di kedua ujungnya."""
    pts_px = json.load(open(os.path.join(
        IKON, "seine-river-gaillard.json")))["polilini_px"][0]
    km_deg_lon = 111.32 * math.cos(math.radians(G_CENTER[1]))
    out = [(G_CENTER[0] + (x - 640) / 16.0 / km_deg_lon,
            G_CENTER[1] - (y - 360) / 16.0 / 110.57) for x, y in pts_px]
    def nearest(p):
        return min(range(len(regional)),
                   key=lambda i: (regional[i][0] - p[0]) ** 2 +
                                 (regional[i][1] - p[1]) ** 2)
    i0, i1 = nearest(out[0]), nearest(out[-1])
    return regional[:i0] + out + regional[i1 + 1:]

RIVER_REG = regional_river_lonlat()
RIVER_GAIL = gaillard_river_lonlat(RIVER_REG)
print("sungai regional titik", len(RIVER_REG),
      "gaillard titik", len(RIVER_GAIL))

# ---------- DEM terrarium (cache lokal saja) ----------
_DEM = None
def dem_mosaic():
    global _DEM
    if _DEM is None:
        cache = os.path.join(BASE, "peta/dem-seine/terrarium-z11")
        xs = range(1010, 1049); ys = range(688, 712)
        mos = np.zeros((len(list(ys)) * 256, len(list(xs)) * 256), np.float32)
        for tx in xs:
            for ty in ys:
                p = os.path.join(cache, f"{tx}_{ty}.png")
                if os.path.exists(p):
                    a = np.asarray(Image.open(p).convert("RGB"), float)
                    mos[(ty - 688) * 256:(ty - 687) * 256,
                        (tx - 1010) * 256:(tx - 1009) * 256] = \
                        a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
        _DEM = (mos, 1010, 688)
    return _DEM

def dem_sample(lon, lat):
    mos, tx0, ty0 = dem_mosaic()
    n = 256 * 2 ** 11
    px = (lon + 180) / 360 * n - tx0 * 256 - 0.5
    r = np.radians(np.clip(lat, -85, 85))
    py = (1 - np.log(np.tan(r) + 1 / np.cos(r)) / np.pi) / 2 * n - ty0 * 256 - 0.5
    return ndimage.map_coordinates(mos, [py, px], order=1, mode="nearest")

DEM_LON = (-2.461, 4.395)
DEM_LAT = (47.990, 50.736)

# ---------- basis terrain tanpa label ----------
def dashed_land(d, pts, land_eroded, fill, width, dash, gap):
    """Garis putus-putus yang DIPOTONG mask darat: subsegmen hanya
    digambar bila titik tengahnya di darat (border tidak lari ke laut)."""
    pts = [np.asarray(p, float) for p in pts]
    if len(pts) < 2:
        return
    hh, ww = land_eroded.shape
    acc = 0.0
    step = max(2.0, width * 1.2)
    for a, b in zip(pts[:-1], pts[1:]):
        seg = float(np.hypot(*(b - a)))
        if seg <= 0:
            continue
        t = 0.0
        while t < seg:
            t2 = min(seg, t + step)
            phase = (acc + (t + t2) / 2) % (dash + gap)
            if phase < dash:
                p1 = a + (b - a) * (t / seg)
                p2 = a + (b - a) * (t2 / seg)
                mx, my = int((p1[0] + p2[0]) / 2), int((p1[1] + p2[1]) / 2)
                if 0 <= mx < ww and 0 <= my < hh and land_eroded[my, mx]:
                    d.line([tuple(p1), tuple(p2)], fill=fill, width=width)
            t = t2
        acc += seg

class FlatFrame:
    """Proyeksi DATAR full-bleed (equirectangular linear, koreksi Skipper
    2026-12-14): x linear lon, y linear lat, tepi frame persegi panjang —
    tanpa globe/Robinson/tepi melengkung/trapesium. Geometri sama persis
    proj()/crop_base() klip; yang dipakai tetap wash kita (render_base_
    landclip: PAPER laut, LAND_WASH, wash polity, hatch, border putus-putus
    termask darat, relief SR, paper_grade, font Alegreya label per frame).
    DILARANG mengganti style/font/border/colouring demi kedataran
    (basis-*-flat-putaran6 = SALAH, sudah ditandai jangan-pakai)."""
    def __init__(self, clon, clat, width_km):
        self.clon, self.clat, self.width_km = clon, clat, width_km
        self.ppk = R.W / width_km
        self.kx = 111.32 * math.cos(math.radians(clat)) * self.ppk
        self.ky = 110.57 * self.ppk
    def proj(self, lons, lats):
        lons = np.asarray(lons, float); lats = np.asarray(lats, float)
        return np.column_stack([R.W/2 + (lons-self.clon)*self.kx,
                                R.H/2 - (lats-self.clat)*self.ky])
    def p1(self, lon, lat):
        q = self.proj([lon], [lat])[0]; return float(q[0]), float(q[1])
    def lon_at_x(self, px, lat=None):
        return self.clon + (px - R.W/2) / self.kx
    def lat_at_y(self, py):
        return self.clat - (py - R.H/2) / self.ky
    def lonlat_grid(self):
        yy, xx = np.mgrid[0:R.H, 0:R.W].astype(np.float64)
        return (self.clon + (xx+0.5-R.W/2)/self.kx,
                self.clat - (yy+0.5-R.H/2)/self.ky)

def render_base_landclip(clon, clat, width_km, Wpx=3840, dem_hillshade=False,
                         flat=False):
    """Basis wash+relief seperti render_r1_layak.render_base, tetapi
    border putus-putus dipotong mask darat dan tanpa sungai/label
    (sungai + label digambar sekali per frame di ruang layar)."""
    R.W, R.H = Wpx, int(Wpx * 9 / 16)
    fr = FlatFrame(clon, clat, width_km) if flat else R.Frame(clon, clat, width_km)
    bbox = R.frame_bbox(fr, pad_deg=1.0)
    land = R.mask_of_rings(fr, R.LAND_RINGS, bbox)
    arr = np.empty((R.H, R.W, 3), np.float32); arr[:] = M.PAPER
    arr = PAL.wash_cat_air(arr, land, PAL.LAND_WASH, 0.70, seed=1204)
    masks = {}
    for name, (polys, bb) in M.CLIO.items():
        if bb[2] < bbox[0] or bb[0] > bbox[2] or bb[3] < bbox[1] or bb[1] > bbox[3]:
            continue
        m = R.mask_of_polys(fr, polys, bbox) & land
        if m.sum() >= 30:
            masks[name] = m
    for name, m in sorted(masks.items(), key=lambda kv: -kv[1].sum()):
        a = PAL.WASH_ALPHA_EVENT if name in M.EVENT else PAL.WASH_ALPHA_LATAR
        if name in M.HATCH:
            a = 0.08
        arr = PAL.wash_cat_air(arr, m, M.polity_color(name), a,
                               seed=2000 + (sum(name.encode()) % 500))
    if "Duchy of Normandy" in M.REF and "Angevin Empire" in masks:
        nm = R.mask_of_polys(fr, M.REF["Duchy of Normandy"], bbox) & masks["Angevin Empire"]
        arr = PAL.wash_cat_air(arr, nm, NORM, 0.20, seed=2100)
        masks["_NORMANDY"] = nm
    if "Duchy of Brittany" in M.REF:
        masks["_BRITTANY"] = R.mask_of_polys(
            fr, M.REF["Duchy of Brittany"], bbox) & land
    yy, xx = np.mgrid[0:R.H, 0:R.W]
    diag = ((xx + yy) % 16) < 3
    for name in list(M.HATCH) + ["_BRITTANY"]:
        if name in masks:
            col = np.asarray(FRANCE if name != "_BRITTANY" else ANGEVIN, np.float32)
            m = masks[name] & diag
            arr[m] = arr[m] * 0.78 + col * 0.22
    S = M.relief_arr(fr, land)
    arr = arr * (1 + 0.07 * S)[..., None]
    if dem_hillshade:
        # terrain jalur A: hillshade DEM terrarium di wilayah cache,
        # di-feather ke relief SR di luar cakupan DEM
        lon, lat = fr.lonlat_grid()
        elev = dem_sample(lon, lat)
        valid = ((lon > DEM_LON[0]) & (lon < DEM_LON[1]) &
                 (lat > DEM_LAT[0]) & (lat < DEM_LAT[1]) & land)
        dem = ndimage.gaussian_filter(np.clip(elev, 0, None), 1.0)
        shade = BR.hillshade(dem, width_km * 1000 / Wpx, 3.5, multi=0.25)
        factor = np.clip(1 + 0.55 * (shade / math.sin(math.radians(45)) - 1),
                         0.68, 1.22)
        feather = ndimage.gaussian_filter(valid.astype(np.float32), 24)
        arr = arr * (1 - feather[..., None] + feather[..., None] * factor[..., None])
        gy, gx = np.gradient(dem, width_km * 1000 / Wpx, width_km * 1000 / Wpx)
        slope = np.sqrt(gx ** 2 + gy ** 2)
        ink = (np.clip((slope - 0.04) / 0.22, 0, 1) ** 0.8 * 0.28 *
               feather).astype(np.float32)
        arr = arr * (1 - ink[..., None]) + np.array([122, 96, 62], float) * ink[..., None]
    arr = PAL.paper_grade(arr)
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    sc = Wpx / 1280.0
    land_er = ndimage.binary_erosion(land, iterations=max(1, int(1.5 * sc)))
    for name, (polys, bb) in M.CLIO.items():
        if name not in masks:
            continue
        for poly in polys:
            r = R.clip_ring(poly[0], bbox)
            if r is None:
                continue
            pts = R.thin_px(fr.proj(r[:, 0], r[:, 1]), 2.0 * sc)
            if len(pts) >= 3:
                dashed_land(d, [tuple(p) for p in pts] + [tuple(pts[0])],
                            land_er, PAL.BORDER + (150,),
                            width=max(1, round(1.4 * sc)),
                            dash=9 * sc, gap=7 * sc)
    for name in ("Duchy of Normandy", "Duchy of Brittany"):
        if name in M.REF:
            for poly in M.REF[name]:
                r = R.clip_ring(poly[0], bbox)
                if r is None:
                    continue
                pts = R.thin_px(fr.proj(r[:, 0], r[:, 1]), 2.0 * sc)
                if len(pts) >= 3:
                    dashed_land(d, [tuple(p) for p in pts] + [tuple(pts[0])],
                                land_er, PAL.BORDER + (170,),
                                width=max(1, round(1.6 * sc)),
                                dash=9 * sc, gap=7 * sc)
    for ring in R.LAND_RINGS:
        r = R.clip_ring(ring, bbox)
        if r is None:
            continue
        pts = R.thin_px(fr.proj(r[:, 0], r[:, 1]), 2.0 * sc)
        if len(pts) >= 3:
            d.line([tuple(p) for p in pts] + [tuple(pts[0])],
                   fill=R.COAST + (215,), width=max(1, round(2 * sc)),
                   joint="curve")
    return img

def render_gaillard_base():
    """Terrain pertempuran v16 diperluas kanvas 240 km (16 px/km sama
    dengan frame v16 80 km/1280), tanpa label/kastel/pasukan: hanya
    terrain DEM + border Epte putus-putus + jalan + perisai wilayah v16.
    Sungai/jembatan digambar per frame (di atas jalan, di bawah label)."""
    Wpx, Hpx, width_km = 3840, 2160, 240.0
    km_deg_lon = 111.32 * math.cos(math.radians(G_CENTER[1]))
    lons = G_CENTER[0] + (np.arange(Wpx) + .5) / Wpx * (width_km / km_deg_lon) \
        - width_km / km_deg_lon / 2
    lats = G_CENTER[1] + (width_km * 9 / 16 / 110.57) / 2 \
        - (np.arange(Hpx) + .5) / Hpx * (width_km * 9 / 16 / 110.57)
    lon_g, lat_g = np.meshgrid(lons, lats)
    elev = dem_sample(lon_g, lat_g)
    dx_m = width_km * 1000 / Wpx
    dem = ndimage.gaussian_filter(np.clip(elev, 0, None), 1.0)
    shade = BR.hillshade(dem, dx_m, 3.5, multi=0.25)
    gyy, gxx = np.gradient(dem, dx_m, dx_m)
    slope = np.sqrt(gxx ** 2 + gyy ** 2)
    elev_n = np.clip((np.clip(elev, 0, None) - 20) / 220, 0, 1)
    # pewarnaan persis v16 (img2)
    lo = np.array([186, 192, 154], float); mid = np.array([232, 220, 188], float)
    hi = np.array([168, 138, 98], float)
    t = np.clip(elev_n, 0, 1)[..., None]
    arr = np.where(t < 0.5, lo * (1 - t * 2) + mid * (t * 2),
                   mid * (1 - (t - 0.5) * 2) + hi * ((t - 0.5) * 2)).astype(np.float32)
    factor = np.clip(1 + 0.95 * (shade / math.sin(math.radians(45)) - 1), 0.55, 1.32)
    arr = arr * factor[:, :, None]
    ink_slope = (np.clip((slope - .03) / .20, 0, 1) ** .8 * .42).astype(np.float32)
    arr = arr * (1 - ink_slope[:, :, None]) + \
        np.array([110, 84, 54], float) * ink_slope[:, :, None]
    band = np.floor(np.clip(dem, 0, None) / 30.0)
    edge = np.zeros_like(band, bool)
    edge[:, 1:] |= band[:, 1:] != band[:, :-1]
    edge[1:, :] |= band[1:, :] != band[:-1, :]
    edge = ndimage.binary_dilation(edge, iterations=1)
    c = np.where(edge, 0.30, 0.0).astype(np.float32)
    arr = arr * (1 - c[:, :, None]) + np.array([122, 96, 62], float) * c[:, :, None]
    arr = G16.paper_grade(arr, seed=1205)
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    ox, oy = (Wpx - 1280) / 2, (Hpx - 720) / 2   # offset koordinat v16
    def bp(lon, lat):
        return (Wpx / 2 + (lon - G_CENTER[0]) * km_deg_lon * 16,
                Hpx / 2 - (lat - G_CENTER[1]) * 110.57 * 16)
    # border pihak Epte-Seine putus-putus v16, dipotong mask darat DEM
    land_er = ndimage.binary_erosion(elev > 0.5, iterations=2)
    dashed_land(d, [bp(a, b) for a, b in G16.BORDER_LINE], land_er,
                (146, 44, 44, 235), width=3, dash=13, gap=9)
    # jalan dari Paris + jalan tepi barat ke Rouen (v16)
    G16.road_line(d, [bp(a, b) for a, b in
                      [(1.90, 49.045), (1.78, 49.085), (1.68, 49.105),
                       (1.60, 49.145), (1.545, 49.175), (1.50, 49.20),
                       (1.462, 49.218)]])
    G16.road_line(d, [(x + ox, y + oy) for x, y in G16.road_rouen_pts()])
    # perisai wilayah v16 (hierarki di bawah perisai leader)
    G16.shield(d, 150 + ox, 320 + oy, 44, 55, G16.NORM_WINE, "macan")
    G16.shield(d, 1150 + ox, 300 + oy, 44, 55, G16.BLUE, "lili")
    return img


def load_or_render(name, fn):
    path = os.path.join(OUT, name)
    if os.path.exists(path):
        print("basis muat", name)
        return Image.open(path).convert("RGBA")
    print("basis render", name, "...")
    img = fn()
    img.convert("RGB").save(path)
    return img

BASES = None
def build_bases():
    global BASES
    if BASES is not None:
        return BASES
    # pembuka dunia + R1: wash kita sendiri, datar full-bleed (putaran7)
    dunia = load_or_render("basis-dunia-wash-flat-putaran7.png",
                           lambda: render_base_landclip(12.0, 40.0, 15000,
                                                        flat=True))
    r1 = load_or_render("basis-r1-wash-flat-putaran7.png",
                        lambda: render_base_landclip(1.6, 49.9, 4200,
                                                     flat=True))
    seine = load_or_render(
        "basis-seine-1100km-putaran2.png",
        lambda: render_base_landclip(0.95, 49.32, 1100, dem_hillshade=True))
    gaillard = load_or_render("basis-gaillard-240km-putaran2.png",
                              render_gaillard_base)
    BASES = [("dunia", dunia, 12.0, 40.0, 15000),
             ("r1", r1, 1.6, 49.9, 4200),
             ("seine", seine, 0.95, 49.32, 1100),
             ("gaillard", gaillard, G_CENTER[0], G_CENTER[1], 240)]
    return BASES

def crop_base(base, clon, clat, w_km):
    _n, img, bclon, bclat, bw = base
    ppk = img.width / bw
    cw, ch = w_km * ppk, w_km * ppk * 9 / 16
    cx = img.width / 2 + (clon - bclon) * 111.32 * \
        math.cos(math.radians(bclat)) * ppk
    cy = img.height / 2 - (clat - bclat) * 110.57 * ppk
    box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    canvas = Image.new("RGBA", (max(2, int(cw)), max(2, int(ch))),
                       M.PAPER + (255,))
    src = img.crop((max(0, int(box[0])), max(0, int(box[1])),
                    min(img.width, int(box[2])), min(img.height, int(box[3]))))
    canvas.paste(src, (max(0, int(-box[0])), max(0, int(-box[1]))))
    return canvas.resize((W, H), Image.BILINEAR)

# crossfade hanya sesudah kamera di dalam kanvas yang lebih sempit:
# dunia->R1 3800-2700 (kanvas R1 4200), R1->Seine 980-820 (kanvas 1100),
# Seine->Gaillard 210-150 (kanvas 240). Tidak ada kotak tempel/tepi kanvas.
# dunia->R1 dipersempit 3100-3000 km (~3-4 frame): basis dunia dan R1
# tidak sejajar proyeksinya, crossfade panjang menggandakan garis
# pantai (review Opus putaran 3 penahan 4)
FADES = [(4200, 2600, 1), (980, 820, 2), (210, 150, 3)]  # dunia->R1 geometri datar+wash sama: crossfade panjang mulus

def terrain_frame(clon, clat, w_km):
    bases = build_bases()
    img = crop_base(bases[0], clon, clat, w_km)
    for hi, lo, idx in FADES:
        a = alpha_below(w_km, hi, lo)
        if a > 0:
            img = Image.blend(img, crop_base(bases[idx], clon, clat, w_km), a)
    return img

# ---------- sungai per frame ----------
RIVER_WIDTH = [(2600, 2.0), (1500, 3.0), (700, 6.0), (470, 9.0),
               (300, 11.0), (170, 12.0), (82, 12.0)]
def river_width_px(w_km):
    if w_km >= RIVER_WIDTH[0][0]:
        return RIVER_WIDTH[0][1]
    for (w0, p0), (w1, p1) in zip(RIVER_WIDTH, RIVER_WIDTH[1:]):
        if w1 <= w_km <= w0:
            u = (math.log(w0) - math.log(w_km)) / (math.log(w0) - math.log(w1))
            return lerp(p0, p1, u)
    return RIVER_WIDTH[-1][1]

_LAND_BB = None
def land_mask_screen(clon, clat, w_km):
    """Mask darat NE dalam ruang layar proj() yang sama dengan sungai."""
    global _LAND_BB
    if _LAND_BB is None:
        _LAND_BB = np.array([[r[:, 0].min(), r[:, 1].min(),
                              r[:, 0].max(), r[:, 1].max()]
                             for r in R.LAND_RINGS])
    dlon = w_km / 2 / (111.32 * math.cos(math.radians(clat)))
    dlat = w_km * 9 / 32 / 110.57
    bbox = (clon - dlon - 0.5, clat - dlat - 0.5,
            clon + dlon + 0.5, clat + dlat + 0.5)
    sel = np.where((_LAND_BB[:, 2] >= bbox[0]) & (_LAND_BB[:, 0] <= bbox[2]) &
                   (_LAND_BB[:, 3] >= bbox[1]) & (_LAND_BB[:, 1] <= bbox[3]))[0]
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    for i in sel:
        r = R.clip_ring(R.LAND_RINGS[i], bbox)
        if r is None or len(r) < 3:
            continue
        d.polygon([proj(clon, clat, w_km, float(x), float(y))
                   for x, y in r], fill=255)
    return np.asarray(im) > 0

def draw_river(img, clon, clat, w_km):
    a_in = alpha_below(w_km, 2600, 1800)
    if a_in <= 0:
        return
    a_gail = alpha_below(w_km, 320, 260)
    width = river_width_px(w_km)
    # garis sungai DIPOTONG mask darat (review Opus sampel putaran 4 §2):
    # ujung muara mengikuti garis pantai, bukan terpotong persegi di laut.
    # Mask didilasi ~0,4 lebar garis supaya sungai menyentuh pantai.
    land = ndimage.binary_dilation(
        land_mask_screen(clon, clat, w_km),
        iterations=max(1, int(width * 0.4)))
    for pts_lonlat, a in ((RIVER_REG, (1 - a_gail) * a_in),
                          (RIVER_GAIL, a_gail * a_in)):
        if a <= 0.01:
            continue
        pts = [proj(clon, clat, w_km, lon, lat) for lon, lat in pts_lonlat]
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov, "RGBA")
        d.line(pts, fill=INK + (int(170 * a),), width=int(width + 5),
               joint="curve")
        d.line(pts, fill=WATER + (int(255 * a),), width=int(width),
               joint="curve")
        d.line(pts, fill=(168, 190, 196, int(200 * a)),
               width=max(2, int(width // 3)), joint="curve")
        arr = np.asarray(ov).copy()
        arr[..., 3] = np.where(land, arr[..., 3], 0)
        img.alpha_composite(Image.fromarray(arr, "RGBA"))

# ---------- panah Philip satu siluet (tiru v25) ----------
def _centerline(ctrl):
    P = [np.asarray(p, float) for p in ctrl]
    ext = [P[0] + (P[0] - P[1])] + P + [P[-1] + (P[-1] - P[-2])]
    raw = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1:i + 3]
        def knot(a, b):
            return max(1e-6, math.sqrt(float(np.hypot(*(b - a)))))
        t0 = 0; t1 = t0 + knot(p0, p1); t2 = t1 + knot(p1, p2)
        t3 = t2 + knot(p2, p3)
        m = max(8, int(float(np.hypot(*(p2 - p1))) / 1.5))
        for tt in np.linspace(t1, t2, m, endpoint=False):
            A1 = (t1 - tt) / (t1 - t0) * p0 + (tt - t0) / (t1 - t0) * p1
            A2 = (t2 - tt) / (t2 - t1) * p1 + (tt - t1) / (t2 - t1) * p2
            A3 = (t3 - tt) / (t3 - t2) * p2 + (tt - t2) / (t3 - t2) * p3
            B1 = (t2 - tt) / (t2 - t0) * A1 + (tt - t0) / (t2 - t0) * A2
            B2 = (t3 - tt) / (t3 - t1) * A2 + (tt - t1) / (t3 - t1) * A3
            raw.append(tuple((t2 - tt) / (t2 - t1) * B1 +
                             (tt - t1) / (t2 - t1) * B2))
    raw.append(tuple(P[-1]))
    seg = [0.0]
    for a, b in zip(raw[:-1], raw[1:]):
        seg.append(seg[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    total = seg[-1]
    arr = np.array(raw); dist = np.array(seg)
    keep = np.concatenate([[True], np.diff(dist) > 1e-9])
    arr, dist = arr[keep], dist[keep]
    tt = np.arange(0, total, 2.0)
    rs = np.column_stack([np.interp(tt, dist, arr[:, 0]),
                          np.interp(tt, dist, arr[:, 1])])
    return [tuple(q) for q in rs] + [tuple(arr[-1])], total

def draw_arrow(img, clon, clat, w_km, disc_xy, disc_r):
    """Panah Paris->Gaillard: SATU siluet pita+kepala, tumbuh dari Paris.
    Muncul saat kamera +-700 km; ukuran kepala diskala 470/w (v25)."""
    a = alpha_below(w_km, 700, 665) * alpha_above(w_km, 380, 300)
    if a <= 0.01:
        return
    frac = 0.25 + 0.75 * clamp01((math.log(700) - math.log(w_km)) /
                                 (math.log(700) - math.log(430)))
    s = 470.0 / w_km
    ctrl_ll = [PARIS, (2.15, 48.92), (1.95, 48.98), (1.75, 49.08), CASTLE]
    ctrl = [proj(clon, clat, w_km, lon, lat) for lon, lat in ctrl_ll]
    # pangkal di tepi cakram Paris, ujung kepala di tepi cincin Gaillard
    def trim(center, toward, dist):
        dx, dy = toward[0] - center[0], toward[1] - center[1]
        L = math.hypot(dx, dy) or 1
        return (center[0] + dx / L * dist, center[1] + dy / L * dist)
    head_l = 34 * s
    ctrl[0] = trim(ctrl[0], ctrl[1], 24 * s)
    ctrl[-1] = trim(disc_xy, ctrl[-2], disc_r + head_l)
    pts, total = _centerline(ctrl)
    # offset sisi tenggara sungai seperti v25 (+6 px frame 470), fade pangkal
    off = []
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        j, k = min(i + 1, n - 1), max(i - 1, 0)
        dx, dy = pts[j][0] - pts[k][0], pts[j][1] - pts[k][1]
        L = math.hypot(dx, dy) or 1
        fade = smooth(min(1.0, i / (0.35 * n)))
        off.append((x - dy / L * 6 * s * fade, y + dx / L * 6 * s * fade))
    pts = off
    m = max(16, int(len(pts) * frac))
    pts = pts[:m]
    shaft_len = total * frac
    head_l = min(head_l, 0.55 * shaft_len + 8)
    head_w = 28 * s * (head_l / (34 * s)) ** 0.5
    dx, dy = pts[-1][0] - pts[-14][0], pts[-1][1] - pts[-14][1]
    L = math.hypot(dx, dy) or 1
    ux, uy = dx / L, dy / L

    def silhouette(expand):
        arr = np.array(pts)
        tan = np.gradient(arr, axis=0)
        tan = ndimage.gaussian_filter1d(tan, sigma=6, axis=0, mode="nearest")
        norm = np.hypot(tan[:, 0], tan[:, 1]); norm[norm == 0] = 1
        nx, ny = -tan[:, 1] / norm, tan[:, 0] / norm
        wdt = np.linspace(5, 8, len(pts)) / 2 * s + expand / 2
        left = [(arr[i, 0] + nx[i] * wdt[i], arr[i, 1] + ny[i] * wdt[i])
                for i in range(len(pts))]
        right = [(arr[i, 0] - nx[i] * wdt[i], arr[i, 1] - ny[i] * wdt[i])
                 for i in range(len(pts))]
        bx, by = pts[-1]
        hw = head_w / 2 + expand / 2
        wing_l = (bx - ux * 2 - uy * hw, by - uy * 2 + ux * hw)
        tip = (bx + ux * (head_l + expand / 2), by + uy * (head_l + expand / 2))
        wing_r = (bx - ux * 2 + uy * hw, by - uy * 2 - ux * hw)
        return left + [wing_l, tip, wing_r] + right[::-1]

    SS = 2
    ov = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for expand, col in ((3.2 * s, HALO + (int(150 * a),)),
                        (1.6 * s, INK + (int(235 * a),)),
                        (0, FRANCE + (int(255 * a),))):
        od.polygon([(x * SS, y * SS) for x, y in silhouette(expand)], fill=col)
    img.alpha_composite(ov.resize((W, H), Image.LANCZOS))


# PIL ImageDraw TIDAK memblend alpha (piksel diganti, alpha diabaikan
# saat konversi RGB) — elemen memudar wajib digambar di overlay kecil
# lalu alpha overlay diskala sebelum composite.
def overlay_draw(img, box, alpha, fn):
    if alpha <= 0.01:
        return
    if alpha >= 0.999:
        fn(ImageDraw.Draw(img, "RGBA"), 0, 0)
        return
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(W, x1), min(H, y1)
    if x1 <= x0 or y1 <= y0:
        return
    ov = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
    fn(ImageDraw.Draw(ov, "RGBA"), -x0, -y0)
    arr = np.asarray(ov).astype(float)
    arr[..., 3] *= alpha
    img.alpha_composite(Image.fromarray(arr.astype(np.uint8), "RGBA"), (x0, y0))

def spaced_alpha(img, x, y, txt, size, spacing, alpha):
    f = M.font(size)
    probe = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    tw = sum(probe.textlength(c, font=f) for c in txt) + spacing * (len(txt) - 1)
    # label wilayah yang keluar frame memudar, tidak terpotong jadi fragmen
    alpha *= clamp01(min((x - tw / 2) / 50 + 1, (W - (x + tw / 2)) / 50 + 1))
    overlay_draw(img, (x - tw / 2 - 14, y - size, x + tw / 2 + 14, y + size),
                 alpha, lambda d, ox, oy: M.spaced(
                     d, x + ox, y + oy, txt, size, spacing, 235))

def plate_box(x, y, text, size, side):
    probe = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    pw = probe.textlength(text, font=M.font(size, "sans-bold")) + 20
    ph = size + 14
    if side == "right":
        x0 = x
    elif side == "left":
        x0 = x - pw
    else:
        x0 = x - pw / 2
    y0 = y - ph / 2 if side in ("right", "left") else y
    return (x0, y0, x0 + pw, y0 + ph)

def plate_alpha(img, x, y, text, size, side, alpha):
    b = plate_box(x, y, text, size, side)
    overlay_draw(img, (b[0] - 4, b[1] - 4, b[2] + 4, b[3] + 4), alpha,
                 lambda d, ox, oy: M.plate(d, x + ox, y + oy, text, size,
                                           side, alpha=255))

def text_alpha(img, x, y, s, f, fill, alpha):
    probe = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    tw = probe.textlength(s, font=f)
    overlay_draw(img, (x - tw / 2 - 12, y - 22, x + tw / 2 + 12, y + 22),
                 alpha, lambda d, ox, oy: text_halo(
                     d, (x + ox, y + oy), s, f, fill=fill, alpha=255))

# ---------- label polos jalur B ----------
def text_halo(d, xy, s, f, fill=INK, alpha=255, anchor="mm"):
    d.text(xy, s, font=f, fill=fill + (alpha,), anchor=anchor,
           stroke_width=3, stroke_fill=HALO + (min(240, alpha),))

def anchor_interp(w, wide, seine):
    """Posisi label bergeser halus dari jangkar lebar ke jangkar Seine v25."""
    u = clamp01((math.log(1500) - math.log(w)) / (math.log(1500) - math.log(700)))
    return (lerp(wide[0], seine[0], u), lerp(wide[1], seine[1], u))

# teks, jangkar lebar, jangkar seine, ukuran, alpha(w)
REGION_LABELS = [
    ("ANGEVIN", (-1.7, 52.6), (-1.7, 52.6), 30,
     lambda w: alpha_below(w, 4200, 3000) * alpha_above(w, 900, 650)),
    ("FRANCE", (2.55, 47.72), (1.82, 48.68), 28,
     lambda w: alpha_below(w, 4200, 3000) * alpha_above(w, 300, 240)),
    ("HRE", (6.8, 50.6), (3.84, 50.01), 20,
     lambda w: alpha_below(w, 4200, 3000) * alpha_above(w, 380, 300)),
    ("NORMANDY", (-0.85, 48.65), (-0.62, 49.39), 26,
     lambda w: alpha_below(w, 2600, 1800) * alpha_above(w, 300, 240)),
    ("FLANDERS", (3.15, 51.08), (2.68, 50.38), 17,
     lambda w: alpha_below(w, 2600, 1800) * alpha_above(w, 420, 340)),
    ("VERMANDOIS", (2.95, 49.9), (2.54, 49.80), 18,
     lambda w: alpha_below(w, 2600, 1800) * alpha_above(w, 340, 270)),
    ("CHAMPAGNE", (4.75, 48.35), (3.85, 49.20), 19,
     lambda w: alpha_below(w, 2600, 1800) * alpha_above(w, 360, 290)),
    ("BRITTANY", (-2.9, 48.25), (-2.9, 48.25), 18,
     lambda w: alpha_below(w, 2600, 1800) * alpha_above(w, 1350, 1200)),
    ("MAINE - ANJOU", (-0.05, 48.56), (-0.05, 48.56), 17,
     lambda w: alpha_below(w, 800, 700) * alpha_above(w, 650, 560)),
    ("BLOIS", (1.11, 48.56), (1.11, 48.56), 16,
     lambda w: alpha_below(w, 800, 700) * alpha_above(w, 650, 560)),
]

def draw_region_labels(img, clon, clat, w):
    d = ImageDraw.Draw(img, "RGBA")
    for txt, wide, seine, size, alpha_fn in REGION_LABELS:
        a = alpha_fn(w)
        if a <= 0.01:
            continue
        lon, lat = anchor_interp(w, wide, seine)
        x, y = proj(clon, clat, w, lon, lat)
        if -80 < x < W + 80 and 20 < y < M.SAFE_Y1:
            spaced_alpha(img, x, y, txt, size, 5, a)
    a = alpha_below(w, 2600, 1800) * alpha_above(w, 500, 400)
    if a > 0.01:
        x, y = proj(clon, clat, w, -0.9, 50.15)
        if 0 < x < W:
            text_alpha(img, x, y, "English Channel",
                       M.font(19, "serif-italic"), R.OCEAN_LBL, a)

# ---------- chrome polos (tanggal/legenda/skala zona aman) ----------
def draw_chrome(img, w):
    probe = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    # tanggal: "1203" (V076-V077) -> "Late summer 1203" (V078), jendela
    # alpha terpisah supaya tidak pernah ada dua tanggal
    for date_text, a in (("1203", alpha_above(w, 240, 200)),
                         ("Late summer 1203", alpha_below(w, 190, 150))):
        if a <= 0.01:
            continue
        f1, f2 = M.font(36), M.font(16, "sans-bold")
        tw = max(probe.textlength(date_text, font=f1),
                 probe.textlength("England–France", font=f2)) + 28
        x0 = W - tw - 18
        def draw_date(d, ox, oy, date_text=date_text, x0=x0, f1=f1, f2=f2):
            d.rounded_rectangle([x0 + ox, M.SAFE_Y0 + oy, W - 18 + ox,
                                 M.SAFE_Y0 + 68 + oy], 8,
                                fill=CREAM + (235,), outline=INK + (255,),
                                width=2)
            d.rectangle([x0 + ox, M.SAFE_Y0 + 60 + oy, W - 18 + ox,
                         M.SAFE_Y0 + 68 + oy], fill=FRANCE + (255,))
            d.text((W - 32 + ox, M.SAFE_Y0 + 24 + oy), date_text, font=f1,
                   fill=INK + (255,), anchor="rm")
            d.text((W - 32 + ox, M.SAFE_Y0 + 52 + oy), "England–France",
                   font=f2, fill=INK + (255,), anchor="rm")
        overlay_draw(img, (x0 - 4, M.SAFE_Y0 - 4, W - 14, M.SAFE_Y0 + 72),
                     a, draw_date)
    # legenda: regional -> pertempuran v16, jendela alpha terpisah
    legends = [
        ([("hatch", "Vassal / disputed"),
          ("dashed", "Province border")], alpha_above(w, 2600, 2200)),
        ([("shield", "Banner / shield"), ("hatch", "Vassal / disputed"),
          ("dashed", "Province border")],
         alpha_below(w, 2600, 2200) * alpha_above(w, 300, 260)),
        ([("block", "1 block = 1 company"), ("road", "Road"),
          ("bridge", "Bridge")], alpha_below(w, 180, 140)),
    ]
    for rows, a in legends:
        if a <= 0.01:
            continue
        f = M.font(16, "sans-bold"); lh = 30
        lw = max(probe.textlength(r[1], font=f) for r in rows) + 74
        x0, y1 = 18, M.SAFE_Y1
        y0 = y1 - lh * len(rows) - 14
        def draw_legend(d, ox, oy, rows=rows, x0=x0, y0=y0, y1=y1, lw=lw, f=f):
            d.rounded_rectangle([x0 + ox, y0 + oy, x0 + lw + ox, y1 + oy], 8,
                                fill=CREAM + (235,), outline=INK + (255,),
                                width=2)
            for i, (kind, txt) in enumerate(rows):
                cy = y0 + 22 + i * lh + oy
                xx = x0 + ox
                if kind == "hatch":
                    for k in range(4):
                        d.line([xx + 12 + k * 8, cy + 9, xx + 20 + k * 8, cy - 9],
                               fill=FRANCE + (255,), width=3)
                elif kind == "block":
                    for r_ in range(2):
                        for c_ in range(3):
                            d.rectangle([xx + 12 + c_ * 13, cy - 11 + r_ * 13,
                                         xx + 23 + c_ * 13, cy + r_ * 13],
                                        fill=FRANCE + (255,),
                                        outline=INK + (255,))
                elif kind == "shield":
                    cx_, cy_ = xx + 26, cy
                    d.polygon([(cx_-13, cy_-13), (cx_+13, cy_-13),
                               (cx_+13, cy_+2), (cx_, cy_+15), (cx_-13, cy_+2)],
                              fill=FRANCE + (255,), outline=INK + (255,))
                    d.ellipse([cx_-4, cy_-9, cx_+4, cy_+3],
                              fill=(212, 160, 60, 255), outline=INK + (255,))
                elif kind == "dashed":
                    M.dashed_line(d, [(xx + 10, cy), (xx + 44, cy)],
                                  PAL.BORDER + (255,), width=2, dash=7, gap=5)
                elif kind == "road":
                    d.line([xx + 10, cy + 4, xx + 26, cy - 3, xx + 44, cy + 3],
                           fill=(150, 116, 78, 255), width=5)
                elif kind == "bridge":
                    d.rectangle([xx + 10, cy - 6, xx + 44, cy + 6],
                                fill=(168, 132, 88, 255),
                                outline=INK + (255,), width=2)
                    for k in range(1, 4):
                        x = xx + 10 + 34 * k / 4
                        d.line([x, cy - 6, x, cy + 6], fill=INK + (255,),
                               width=2)
                d.text((xx + 58, cy), txt, font=f, fill=INK + (255,),
                       anchor="lm")
        overlay_draw(img, (x0 - 4, y0 - 4, x0 + lw + 4, y1 + 4), a, draw_legend)
    # skala kiri bawah, di kanan legenda: tidak menutup CHAMPAGNE/tepi kanan
    d = ImageDraw.Draw(img, "RGBA")
    scale_km = min((2000, 1000, 500, 250, 200, 100, 50, 25, 10, 5),
                   key=lambda km: abs(km / w * W - 170))
    px = scale_km / w * W
    x, y = 286, M.SAFE_Y1 - 34
    d.rectangle([x, y, x + px / 2, y + 10], fill=INK + (255,))
    d.rectangle([x + px / 2, y, x + px, y + 10], fill=HALO + (255,),
                outline=INK + (255,))
    d.rectangle([x, y, x + px, y + 10], outline=INK + (255,))
    for lab, xx in (("0", x), (str(scale_km // 2), x + px / 2),
                    (f"{scale_km} km", x + px)):
        text_halo(d, (xx, y - 6), lab, M.font(15, "sans-bold"), anchor="ms")
    d.rectangle([6, 6, W - 7, H - 7], outline=INK + (255,), width=2)
    return scale_km

# ---------- adegan ----------
def paste_alpha(img, spr, anchor, cx, cy, alpha):
    if alpha <= 0.01:
        return
    s = spr.copy()
    a = np.asarray(s.split()[3], float) * alpha
    s.putalpha(Image.fromarray(a.astype(np.uint8)))
    img.alpha_composite(s, (int(cx - anchor[0]), int(cy - anchor[1])))

_FRANCE_SPR = G16.leader_sprite("France", FRANCE, "lili")
_ANGEVIN_SPR = G16.leader_sprite("Angevin", ANGEVIN, "macan")
# formasi v16: (berangkat, akhir) koordinat frame 80 km; gugus awal di
# posisi akhir Philip regional + offset kecil supaya tiga gugus terbaca
# jarak antargugus >= satu lebar blok (64 px v16) di semua lebar kamera
CLUSTER_OFF = [(80, -40), (-40, 80), (45, -145)]

def formation_pos(i, battle_p):
    # langsung dari dataran utara ke posisi akhir (tanpa titik berangkat
    # v16 di selatan yang menyeberangi sungai), review Opus putaran 3
    final = G16.BLUE_FORMS[i][1]
    cluster = (PHILIP_V16[0] + CLUSTER_OFF[i][0],
               PHILIP_V16[1] + CLUSTER_OFF[i][1])
    u = ease(battle_p)
    return (lerp(cluster[0], final[0], u), lerp(cluster[1], final[1], u))

def draw_frame(clon, clat, w, battle_p=0.0):
    img = terrain_frame(clon, clat, w)
    draw_river(img, clon, clat, w)
    battle_a = alpha_below(w, 440, 170)     # 0 regional, 1 pertempuran
    # cakram Gaillard: satu cakram + satu label sepanjang zoom
    gx, gy = proj(clon, clat, w, *CASTLE)
    gx += 17 * alpha_below(w, 300, 120)     # geser timur tepi sungai (v16)
    disc_scale = lerp(1.0, 1.25, battle_a)
    disc_r = 36 * disc_scale
    draw_arrow(img, clon, clat, w, (gx, gy), disc_r)
    draw_region_labels(img, clon, clat, w)
    ox, oy = proj(clon, clat, w, *G_CENTER)
    ox, oy = ox - W / 2, oy - H / 2
    def bp(px_, py_):
        return (W / 2 + (px_ - 640) * 80 / w + ox,
                H / 2 + (py_ - 360) * 80 / w + oy)
    # label wilayah pertempuran v16 (polos), masuk sesudah label regional padam
    a_breg = alpha_below(w, 160, 120)
    if a_breg > 0.01:
        for txt, px_, py_, size in (("NORMANDY", 282, 278, 26),
                                    ("FRENCH VEXIN", 1010, 180, 24),
                                    ("ILE-DE-FRANCE", 1105, 462, 20)):
            x, y = bp(px_, py_)
            a_txt = a_breg
            if txt == "ILE-DE-FRANCE":
                a_txt *= alpha_below(w, 105, 88)
            if a_txt > 0.01:
                spaced_alpha(img, x, y, txt, size, 6, a_txt)
    # kota regional (padam sebelum adegan pertempuran). Caen meredup di
    # jendela 1350-650 km: di skala itu cakram+pelatnya menutup label
    # NORMANDY yang sedang bergeser ke jangkar Seine.
    a_caen = alpha_below(w, 2600, 1800) * min(1.0,
             alpha_above(w, 1350, 1200) +
             alpha_below(w, 650, 550) * alpha_above(w, 520, 420))
    cities = [
        ("London", -0.13, 51.51, "bintang", ANGEVIN, "right",
         alpha_below(w, 2600, 1800) * alpha_above(w, 900, 700)),
        ("Paris", PARIS[0], PARIS[1], "bintang", FRANCE, "right",
         alpha_below(w, 2600, 1800) * alpha_above(w, 340, 270)),
        ("Rouen", 1.099, 49.443, "menara", NORM, "left",
         alpha_below(w, 2600, 1800) * alpha_above(w, 340, 270)),
        ("Caen", -0.370, 49.182, "menara", NORM, "left", a_caen),
    ]
    for name, lon, lat, kind, col, side, a in cities:
        if a <= 0.01:
            continue
        x, y = proj(clon, clat, w, lon, lat)
        if not (-60 < x < W + 60 and -60 < y < H + 60):
            continue
        plate_x = x + 30 if side == "right" else x - 30
        pb = plate_box(plate_x, y, name, 19, side)
        box = (min(x - 34, pb[0] - 4), min(y - 34, pb[1] - 4),
               max(x + 34, pb[2] + 4), max(y + 34, pb[3] + 4))
        def draw_city(d, ox_, oy_, x=x, y=y, col=col, kind=kind,
                      plate_x=plate_x, name=name, side=side):
            M.city_disc(d, x + ox_, y + oy_, col, kind, scale=0.9, alpha=255)
            M.plate(d, plate_x + ox_, y + oy_, name, 19, side, alpha=255)
        overlay_draw(img, box, a, draw_city)
    # perisai wilayah region (keputusan Skipper skala region: TANPA
    # peleton/pasukan/blok; perisai berlogo + kota + wash/hatch/legenda)
    a_shield_reg = alpha_below(w, 2600, 1800) * alpha_above(w, 800, 650)
    if a_shield_reg > 0.01:
        for spr, anch, lon, lat in (
                (_FRANCE_SPR[0], _FRANCE_SPR[1], 3.9, 47.9),
                (_ANGEVIN_SPR[0], _ANGEVIN_SPR[1], -2.9, 52.9)):
            sx, sy = proj(clon, clat, w, lon, lat)
            if 60 < sx < W - 160 and 60 < sy < M.SAFE_Y1 - 40:
                paste_alpha(img, spr, anch, sx, sy, a_shield_reg)
    # perisai Philip regional (bukan blok), padam sebelum perisai perang
    a_philip_reg = alpha_below(w, 800, 650) * alpha_above(w, 280, 250)
    if a_philip_reg > 0.01:
        bx, by = proj(clon, clat, w, *PHILIP_REG)
        paste_alpha(img, G16.PHILIP_SPR, G16.PHILIP_ANCHOR, bx, by,
                    a_philip_reg)
    # jembatan + benteng pulau + Les Andelys (v16), di atas sungai
    a_battle_lbl = alpha_below(w, 220, 150)
    if a_battle_lbl > 0.01:
        def draw_battle_labels(d, ox_, oy_):
            bx0, by0 = bp(538, 350); bx1, _ = bp(612, 350)
            bx0, by0, bx1 = bx0 + ox_, by0 + oy_, bx1 + ox_
            d.rectangle([bx0, by0 - 6, bx1, by0 + 6],
                        fill=(168, 132, 88, 255), outline=INK + (255,), width=2)
            for k in range(1, 6):
                x = bx0 + (bx1 - bx0) * k / 6
                d.line([x, by0 - 6, x, by0 + 6], fill=INK + (255,), width=2)
            ix, iy = bp(570, 350); ix, iy = ix + ox_, iy + oy_
            M.city_disc(d, ix, iy, NORM, "kastel", scale=0.55, alpha=255)
            text_halo(d, (ix - 78, iy + 32), "bridge + island fort",
                      M.font(17, "serif-italic"), alpha=255)
            ax_, ay_ = bp(600, 330)      # titik Les Andelys v16
            ax_, ay_ = ax_ + ox_, ay_ + oy_
            d.ellipse([ax_ - 5, ay_ - 5, ax_ + 5, ay_ + 5], fill=INK + (255,),
                      outline=HALO + (255,), width=2)
            M.plate(d, ax_ - 175, ay_ - 16, "Les Andelys", 19, "right",
                    alpha=255)
            for txt, px_, py_ in (("Seine", 318, 148),
                                  ("Road to Rouen", 238, 96)):
                x, y = bp(px_, py_)
                text_halo(d, (x + ox_, y + oy_), txt,
                          M.font(20, "serif-italic"),
                          fill=R.OCEAN_LBL if txt == "Seine" else INK,
                          alpha=255)
        overlay_draw(img, (60, 50, 1180, 580), a_battle_lbl, draw_battle_labels)
        # "Road from Paris" padam sampai perisai Philip selesai lewat
        a_road = a_battle_lbl * alpha_below(w, 105, 88)
        if a_road > 0.01:
            def draw_road_paris(d, ox_, oy_):
                x, y = bp(1018, 518)
                text_halo(d, (x + ox_, y + oy_), "Road from Paris",
                          M.font(20, "serif-italic"), fill=INK, alpha=255)
            overlay_draw(img, (850, 450, 1180, 580), a_road, draw_road_paris)
    # cakram kastel + label sekali; memudar masuk di pembuka dunia
    a_disc = alpha_below(w, 2600, 1800)
    plate_x = gx + lerp(38, 73, battle_a)
    # pelat naik ke atas cakram sebelum blok Philip tampil (w<620),
    # supaya tidak menutupi blok (review Opus sampel putaran 4 §2)
    plate_y = gy + lerp(lerp(0, -58, alpha_below(w, 620, 540)),
                        -118, battle_a)
    pb = plate_box(plate_x, plate_y, "Château Gaillard", 20, "right")
    box = (min(gx - 55, pb[0] - 4), min(gy - 55, pb[1] - 4),
           max(gx + 55, pb[2] + 4), max(gy + 55, pb[3] + 4))
    def draw_castle(d, ox_, oy_):
        M.city_disc(d, gx + ox_, gy + oy_, NORM, "kastel",
                    scale=disc_scale, ring=True, alpha=255)
        M.plate(d, plate_x + ox_, plate_y + oy_, "Château Gaillard", 20,
                "right", alpha=255)
    overlay_draw(img, box, a_disc, draw_castle)
    # garnisun DI DALAM cincin kastel (v16): 2 blok diam
    a_garn = alpha_below(w, 240, 180) * a_disc
    if a_garn > 0.01:
        s_form = min(1.0, max(0.55, 80 / w))
        def draw_garnisun(d, ox_, oy_, s_form=s_form):
            for dx in (-13, 6):
                bx, by = gx + dx * s_form + ox_, gy + 31 * s_form + oy_
                sq = 16 * s_form
                d.rectangle([bx - sq / 2, by - sq / 2, bx + sq / 2,
                             by + sq / 2], fill=G16.WINE + (255,),
                            outline=HALO + (255,), width=2)
        overlay_draw(img, (gx - 40, gy, gx + 40, gy + 60), a_garn,
                     draw_garnisun)
    # formasi pengepung v16 + perisai Philip bergerak bersama pemimpin
    a_form = alpha_below(w, 240, 200)
    if a_form > 0.01:
        s_form = min(1.0, max(0.55, 80 / w))
        lead = None
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov, "RGBA")
        for i in range(3):
            fx, fy = formation_pos(i, battle_p)
            cx, cy = bp(fx, fy)
            if i == 0:
                lead = (cx, cy)
            G16.troop_squares(od, cx, cy, G16.BLUE, cols=4, rows=3,
                              sq=13 * s_form, gap=4 * s_form,
                              line_w=max(1, round(4 * s_form)))
        if a_form < 1:
            arr = np.asarray(ov).astype(float)
            arr[..., 3] *= a_form
            ov = Image.fromarray(arr.astype(np.uint8), "RGBA")
        img.alpha_composite(ov)
        a_shield = alpha_below(w, 230, 195)
        paste_alpha(img, G16.PHILIP_SPR, G16.PHILIP_ANCHOR,
                    lead[0] + 132 * 80 / w, lead[1] - 42 * 80 / w, a_shield)
    # perisai Roger menempel cincin timur kastel (v16)
    a_roger = alpha_below(w, 190, 140)
    if a_roger > 0.01:
        paste_alpha(img, G16.ROGER_SPR, G16.ROGER_ANCHOR,
                    gx + 68 * 80 / w, gy + 2 * 80 / w, a_roger)
    # label dunia gaya peta dunia kita (Alegreya, halo krem), padam
    # saat masuk region
    a_world = alpha_above(w, 4200, 3000)
    if a_world > 0.01:
        for txt, lon, lat, size in (("Constantinople", 28.98, 41.01, 30),
                                    ("Venice", 12.34, 45.44, 24)):
            x, y = proj(clon, clat, w, lon, lat)
            def draw_w(d, ox_, oy_, x=x, y=y, txt=txt, size=size):
                d.ellipse([x+ox_-5, y+oy_-5, x+ox_+5, y+oy_+5],
                          fill=(212,164,32,255), outline=INK+(255,), width=2)
                text_halo(d, (x+ox_+12, y+oy_), txt,
                          M.font(size, "serif-bold"), anchor="lm")
            a_edge = a_world * clamp01(min((x-10)/60+1, (W-(x+230))/60+1))
            overlay_draw(img, (x-10, y-24, x+300, y+24), a_edge, draw_w)
    draw_chrome(img, w)
    return img

# ---------- klip ----------
DUR = {"V076": 6.662 + 0.31, "V077": 7.532 + 0.32, "V078": 3.097 + 0.38,
       "V079": 6.401 + 0.32, "V080": 4.879 + 0.38, "V080·2": 7.358 + 0.45,
       "V080·3": 5.314 + 1.03 + 4.0}
CLIPS = {
    "pembuka-dunia-r1": (6.0,
        [(0, 12.0, 40.0, 15000), (2.4, 3.2, 48.6, 4600),
         (6.0, 1.6, 49.9, 1500)], lambda t, w: 0.0,
        [0.0, 2.4, 4.2, 5.9]),
    "V076": (DUR["V076"],
        [(0, 1.6, 49.9, 1500), (DUR["V076"], 1.55, 49.35, 700)],
        lambda t, w: 0.0, [0.0, 3.5, 4.5, DUR["V076"] - 0.1]),
    "V077": (DUR["V077"],
        [(0, 1.55, 49.35, 700), (DUR["V077"] - 2.0, 1.45, 49.30, 440),
         (DUR["V077"], G_CENTER[0], G_CENTER[1], 170)],
        lambda t, w: 0.0, [0.0, 4.0, 6.5, 7.2, DUR["V077"] - 0.1]),
    "V078": (DUR["V078"],
        [(0, G_CENTER[0], G_CENTER[1], 170),
         (1.2, G_CENTER[0], G_CENTER[1], 85),
         (DUR["V078"], G_CENTER[0], G_CENTER[1], 82)],
        lambda t, w: min(1.0, t / 3.0), [0.0, 1.5, 2.5, DUR["V078"] - 0.1]),
}

def render_map_clip(name, kunci_saja=False):
    dur, keys, battle_fn, key_times = CLIPS[name]
    path = os.path.join(OUT, name + ".mp4")
    kunci = []
    def frame_at(t):
        clon, clat, w = cam(keys, t)
        return draw_frame(clon, clat, w, battle_fn(t, w))
    if kunci_saja:
        for kt in key_times:
            kp = os.path.join(OUT, f"kunci-{name}-{kt:.1f}s.jpg")
            frame_at(kt).convert("RGB").save(kp, quality=90)
            kunci.append(kp)
            print("kunci", kp)
        return path, kunci
    n = round(dur * FPS)
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-an",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
         "-pix_fmt", "yuv420p", "-movflags", "+faststart", path],
        stdin=subprocess.PIPE)
    for i in range(n):
        t = i / FPS
        img = frame_at(t)
        proc.stdin.write(img.convert("RGB").tobytes())
        for kt in key_times:
            if abs(t - kt) < 0.5 / FPS:
                kp = os.path.join(OUT, f"kunci-{name}-{kt:.1f}s.jpg")
                img.convert("RGB").save(kp, quality=90)
                kunci.append(kp)
    proc.stdin.close(); proc.wait()
    assert proc.returncode == 0, name
    print(name, n, "frame", round(dur, 3), "dtk")
    return path, kunci

# ---------- still V079 (Ken Burns, zoom awal 1,05) ----------
def render_v079(kunci_saja=False):
    still = Image.open(os.path.join(
        BASE, "still-v3192-baru/still-09-useless-mouths-v2.png")).convert("RGB")
    total_still = DUR["V079"] + DUR["V080"] + DUR["V080·2"] + DUR["V080·3"]
    def still_frame(u):
        # zoom lama 1,02->1,10; tambahan +0,03 di awal (1,05) yang
        # menyatu ke kurva lama pada u=0,25 (sebelum V080) supaya
        # strip hitam kiri hilang tanpa loncat sambungan
        z = lerp(1.02, 1.10, u) + 0.03 * max(0.0, 1 - u / 0.25)
        cw, ch = still.width / z, still.width / z * 9 / 16
        cx = still.width / 2 + lerp(-30, 30, u)
        cy = still.height / 2
        cx = min(max(cx, cw / 2), still.width - cw / 2)
        cy = min(max(cy, ch / 2), still.height - ch / 2)
        img = still.crop((int(cx - cw / 2), int(cy - ch / 2),
                          int(cx + cw / 2), int(cy + ch / 2))
                         ).resize((W, H), Image.LANCZOS).convert("RGBA")
        d = ImageDraw.Draw(img, "RGBA")
        M.plate(d, 24, 48, "Château Gaillard · winter 1203", 20, "right")
        M.plate(d, W - 24 - 150, M.SAFE_Y1 - 18, "AI generated", 17, "right")
        return img
    dur = DUR["V079"]
    path = os.path.join(OUT, "V079.mp4")
    kunci = []
    if kunci_saja:
        for kt in (0.0, dur / 2, dur - 0.1):
            kp = os.path.join(OUT, f"kunci-V079-{kt:.1f}s.jpg")
            still_frame(kt / total_still).convert("RGB").save(kp, quality=90)
            kunci.append(kp)
            print("kunci", kp)
        return path, kunci
    n = round(dur * FPS)
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-an",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
         "-pix_fmt", "yuv420p", "-movflags", "+faststart", path],
        stdin=subprocess.PIPE)
    for i in range(n):
        t = i / FPS
        img = still_frame(t / total_still)
        proc.stdin.write(img.convert("RGB").tobytes())
        if i in (0, n // 2, n - 3):
            kp = os.path.join(OUT, f"kunci-V079-{t:.1f}s.jpg")
            img.convert("RGB").save(kp, quality=90)
            kunci.append(kp)
    proc.stdin.close(); proc.wait()
    assert proc.returncode == 0
    print("V079", n, "frame", round(dur, 3), "dtk")
    return path, kunci

# ---------- gate angka ----------
def gate_report():
    gate_sungai = json.load(open(os.path.join(IKON, "gate-sungai-seine.json")))
    reg = gate_sungai["seine_regional"][-1]
    gail = gate_sungai["gaillard"][-1]
    # kotak akhir V078 (w=82): formasi vs label
    def bp(px_, py_, w=82):
        return (W / 2 + (px_ - 640) * 80 / w, H / 2 + (py_ - 360) * 80 / w)
    boxes = {}
    for i in range(3):
        fx, fy = formation_pos(i, 1.0)
        cx, cy = bp(fx, fy)
        boxes[f"formasi{i}"] = (cx - 32, cy - 25, cx + 32, cy + 25)
    gx, gy = bp(641, 360)
    boxes["kastel_disc"] = (gx - 45, gy - 45, gx + 45, gy + 45)
    boxes["label_kastel"] = (gx + 73, gy - 135, gx + 73 + 200, gy - 101)
    lead = bp(*formation_pos(0, 1.0))
    sx, sy = lead[0] + 132 * 80 / 82, lead[1] - 42 * 80 / 82
    boxes["philip_sprite"] = (sx - 23, sy - 29, sx + 83, sy + 29)
    boxes["roger_sprite"] = (gx + 68 * 80 / 82 - 23, gy - 27,
                             gx + 68 * 80 / 82 + 138, gy + 31)
    names = list(boxes)
    tabrakan = []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = boxes[names[i]], boxes[names[j]]
            ox = min(a[2], b[2]) - max(a[0], b[0])
            oy = min(a[3], b[3]) - max(a[1], b[1])
            if ox > 0 and oy > 0:
                tabrakan.append({"a": names[i], "b": names[j],
                                 "tumpang_px": [round(ox), round(oy)]})
    # Paris vs Philip/FRANCE pada w=440 (pusat V077 akhir Seine)
    clon, clat, w = 1.45, 49.30, 440
    px_, py_ = proj(clon, clat, w, *PARIS)
    bx, by = proj(clon, clat, w, *PHILIP_REG)
    fx, fy = proj(clon, clat, w, *anchor_interp(w, (2.55, 47.72), (1.82, 48.68)))
    paris_disc = (px_ - 20, py_ - 20, px_ + 20, py_ + 20)
    philip_label = (bx + 30, by - 16, bx + 30 + 86, by + 17)
    france_label = (fx - 100, fy - 16, fx + 100, fy + 16)
    def overlap(a, b):
        return min(a[2], b[2]) - max(a[0], b[0]) > 0 and \
            min(a[3], b[3]) - max(a[1], b[1]) > 0
    report = {
        "sungai_seine_regional_pct_di_atas_15m": reg["pct_di_atas_15m"],
        "sungai_seine_regional_lolos_le_5pct": reg["pct_di_atas_15m"] <= 5,
        "sungai_gaillard_v078_pct_di_atas_15m": gail["pct_di_atas_15m"],
        "sungai_gaillard_v078_lolos_ge_95pct_le_15m":
            gail["pct_di_atas_15m"] <= 5,
        "panah_mulai_km": 700,
        "kotak_akhir_v078": {k: [round(v) for v in b] for k, b in boxes.items()},
        "tabrakan_akhir_v078": tabrakan,
        "paris_menutupi_label_philip_w440": overlap(paris_disc, philip_label),
        "paris_menutupi_label_france_w440": overlap(paris_disc, france_label),
        "skala_x0": 286,
        "v079_zoom_awal": 1.05,
    }
    json.dump(report, open(os.path.join(OUT, "gate-gerak-putaran2.json"), "w"),
              indent=1, ensure_ascii=False)
    print(json.dumps(report, indent=1, ensure_ascii=False))
    return report

def contact_sheet(kunci):
    kunci = [k for k in kunci if os.path.exists(k)]
    if not kunci:
        return None
    cols = 4
    rows = math.ceil(len(kunci) / cols)
    tw, th = 480, 270
    sheet = Image.new("RGB", (cols * tw, rows * (th + 22)), (244, 236, 216))
    d = ImageDraw.Draw(sheet)
    for i, kp in enumerate(kunci):
        x, y = (i % cols) * tw, (i // cols) * (th + 22)
        d.text((x + 8, y + 4), os.path.basename(kp), fill=INK)
        sheet.paste(Image.open(kp).convert("RGB").resize((tw, th)), (x, y + 22))
    path = os.path.join(OUT, "kontak-frame-kunci-putaran2.jpg")
    sheet.save(path, quality=88)
    print("kontak", path)
    return path

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--klip", default="pembuka,V076,V077,V078,V079")
    ap.add_argument("--kunci-saja", action="store_true")
    args = ap.parse_args()
    build_bases()
    manifest_path = os.path.join(OUT, "manifest-gerak.json")
    manifest = {"durasi": {}, "klip": {}, "kunci": []}
    if os.path.exists(manifest_path):
        manifest = json.load(open(manifest_path))
    kunci_all = []
    for code in [c.strip() for c in args.klip.split(",") if c.strip()]:
        if code == "pembuka":
            path, kunci = render_map_clip("pembuka-dunia-r1", args.kunci_saja)
            manifest["klip"]["pembuka"] = path
        elif code == "V079":
            path, kunci = render_v079(args.kunci_saja)
            manifest["klip"]["V079"] = path
            manifest["durasi"]["V079"] = DUR["V079"]
        else:
            path, kunci = render_map_clip(code, args.kunci_saja)
            manifest["klip"][code] = path
            manifest["durasi"][code] = DUR[code]
        kunci_all += kunci
        if not args.kunci_saja and code != "pembuka":
            shutil.copy(path, os.path.join(
                BASE, "perakitan-akhir/visual-baris", code + ".mp4"))
    manifest["kunci"] = kunci_all
    json.dump(manifest, open(manifest_path, "w"), ensure_ascii=False, indent=1)
    contact_sheet(kunci_all)
    gate_report()
    print("SELESAI", OUT)

if __name__ == "__main__":
    main()
