#!/usr/bin/env python3
"""Lapisan topografi nyata (hillshade DEM) frame taktis Seine-Normandia.

Frame persis lembar lama (ikon-peta/buat_lembar.py):
  kanvas Frame(clon=0.55, clat=49.35, width_km=1100) Robinson+y_stretch
  3840x2160, crop berpusat lonlat (0.95,49.32) selebar 470 km
  -> cw=int(3840*470/1100)=1640, ch=int(cw*9/16)=922, hasil 1280x720.

DEM: AWS Terrain Tiles (terrarium) z11, cache di peta/dem-seine/.
Sampling: grid 5120x2880 (4x keluaran, ~91,8 m/px) dipetakan linear ke
kotak crop kanvas, lon/lat per piksel via invers Frame yang sama dengan
Frame.lonlat_grid(), elevasi bilinear dari mosaik tile Web-Mercator.
Hillshade dari gradien DEM (bukan dari gambar relief jadi).
"""
import argparse, concurrent.futures, json, math, os, sys, urllib.request
import numpy as np
from PIL import Image
from scipy import ndimage

BASE = ".."
OUT = os.path.join(BASE, "ikon-peta-ukiran")
CACHE = os.path.join(BASE, "peta/dem-seine/terrarium-z11")
sys.path.insert(0, os.path.join(BASE, "peta/regional"))
import render_peta_regional_uji90 as R

Z = 11
# cakupan tile: sedikit di luar tepi frame (lon -2,29..4,19; lat 48,13..50,52)
LON0, LON1, LAT0, LAT1 = -2.45, 4.35, 48.0, 50.65


def tile_x(lon):
    return int((lon + 180) / 360 * 2**Z)


def tile_y(lat):
    r = math.radians(lat)
    return int((1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * 2**Z)


def fetch(xy):
    x, y = xy
    path = os.path.join(CACHE, f"{x}_{y}.png")
    if os.path.exists(path) and os.path.getsize(path) > 100:
        return path, False
    url = f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png"
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "produksi-1204-relief/1.0"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = resp.read()
            with open(path, "wb") as f:
                f.write(data)
            return path, True
        except Exception as e:
            if attempt == 2:
                raise RuntimeError(f"gagal unduh {url}: {e}")
    return path, False


def load_mosaic():
    os.makedirs(CACHE, exist_ok=True)
    xs = range(tile_x(LON0), tile_x(LON1) + 1)
    ys = range(tile_y(LAT1), tile_y(LAT0) + 1)
    jobs = [(x, y) for y in ys for x in xs]
    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:
        got = list(ex.map(fetch, jobs))
    downloaded = sum(1 for _, d in got if d)
    total_bytes = sum(os.path.getsize(p) for p, _ in got)
    nx, ny = len(list(xs)), len(list(ys))
    mos = np.empty((ny * 256, nx * 256), np.float32)
    for (x, y), (path, _) in zip(jobs, got):
        a = np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
        elev = a[:, :, 0] * 256 + a[:, :, 1] + a[:, :, 2] / 256 - 32768
        mos[(y - min(ys)) * 256:(y - min(ys) + 1) * 256,
            (x - min(xs)) * 256:(x - min(xs) + 1) * 256] = elev
    info = {"zoom": Z, "tiles": len(jobs), "tiles_x": [min(xs), max(xs)],
            "tiles_y": [min(ys), max(ys)], "downloaded_now": downloaded,
            "cache_bytes": total_bytes}
    return mos, min(xs), min(ys), info


def sample_dem(mos, tx0, ty0, W2=5120, H2=2880):
    """Elevasi pada grid W2xH2 yang memetakan persis kotak crop frame."""
    fr = R.Frame(0.55, 49.35, 1100)
    cx, cy = fr.p1(0.95, 49.32)
    cw = int(3840 * 470 / 1100); ch = int(cw * 9 / 16)
    box = (int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2))
    # koordinat kanvas 3840x2160 tiap piksel grid (pusat piksel)
    gx = box[0] + (np.arange(W2) + 0.5) * cw / W2
    gy = box[1] + (np.arange(H2) + 0.5) * ch / H2
    # invers proyeksi sama persis Frame.lonlat_grid()
    yv = fr.y0 - (gy + 0.5 - R.H / 2) / (fr.S * fr.y_stretch)
    lat_abs = np.interp(np.clip(np.abs(yv) / 1.3523, 0, 1), R.RY, np.arange(19) * 5.0)
    lat = np.sign(yv) * lat_abs
    rx = np.interp(lat_abs, np.arange(19) * 5.0, R.RX)
    xv = fr.x0 + (gx + 0.5 - R.W / 2) / fr.S
    lon = np.degrees(xv[None, :] / (0.8487 * rx[:, None]))
    latg = np.repeat(lat[:, None], W2, axis=1)
    # koordinat piksel global Web-Mercator z11 -> indeks mosaik
    n = 256 * 2**Z
    px = (lon + 180) / 360 * n - tx0 * 256 - 0.5
    r = np.radians(latg)
    py = (1 - np.log(np.tan(r) + 1 / np.cos(r)) / np.pi) / 2 * n - ty0 * 256 - 0.5
    elev = ndimage.map_coordinates(mos, [py, px], order=1, mode="nearest")
    meta = {"box_kanvas": box, "cw": cw, "ch": ch,
            "lon_tepi": [float(lon[0, 0]), float(lon[0, -1])],
            "lat_tepi": [float(lat[-1]), float(lat[0])],
            "m_per_px_grid": cw * 1100e3 / 3840 / W2}
    return elev.astype(np.float32), meta


def hillshade(elev, dx_m, exagg, azimuth=315.0, altitude=45.0, multi=0.0):
    gy, gx = np.gradient(elev, dx_m, dx_m)  # gy = dz ke selatan
    gx, gy = gx * exagg, gy * exagg
    # normal permukaan (timur, utara, atas); dz/dutara = -gy
    nx, ny, nz = -gx, gy, np.ones_like(gx)
    norm = np.sqrt(nx**2 + ny**2 + nz**2)
    nx, ny, nz = nx / norm, ny / norm, nz / norm

    def shade(az):
        a, h = math.radians(az), math.radians(altitude)
        lx, ly, lz = math.sin(a) * math.cos(h), math.cos(a) * math.cos(h), math.sin(h)
        return nx * lx + ny * ly + nz * lz

    s = shade(azimuth)
    if multi > 0:
        s_multi = np.mean([shade(a) for a in (225, 270, 315, 0, 45)], axis=0)
        s = (1 - multi) * s + multi * s_multi
    return s  # datar = sin(altitude) = 0,707


# tint hypsometric perkamen (style dewasa Skipper 2026-12-14): dataran
# rendah sage-krem, dataran tinggi tan hangat; elevasi m -> RGB
RAMP = [(0, (188, 205, 160)), (40, (210, 214, 168)), (100, (228, 208, 164)),
        (170, (218, 184, 138)), (240, (198, 156, 110)), (340, (176, 132, 92))]
SEA = (176, 200, 203)
COAST_INK = (96, 84, 70)
SLOPE_INK = np.array([122, 96, 62], np.float32)  # tinta sepia lereng curam


def tint(elev):
    out = np.empty(elev.shape + (3,), np.float32)
    xs = [p[0] for p in RAMP]
    for c in range(3):
        out[:, :, c] = np.interp(elev, xs, [p[1][c] for p in RAMP])
    return out


def clean_land(land):
    """Isi lubang laut kecil di darat (rawa/muara berlumpur elev<=0,5 m
    yang terputus dari laut) dan buang pulau serpihan <200 px grid,
    supaya garis pantai tidak jadi bintik hitam. Muara Seine yang
    terhubung ke laut tetap air."""
    sea_lab, n = ndimage.label(~land)
    if n:
        sizes = ndimage.sum(~land, sea_lab, range(1, n + 1))
        border = set(np.unique(np.concatenate(
            [sea_lab[0], sea_lab[-1], sea_lab[:, 0], sea_lab[:, -1]]))) - {0}
        fill = [i + 1 for i, s in enumerate(sizes)
                if s < 3000 and (i + 1) not in border]
        if fill:
            land = land | np.isin(sea_lab, fill)
    lab, n = ndimage.label(land)
    if n:
        sizes = ndimage.sum(land, lab, range(1, n + 1))
        drop = [i + 1 for i, s in enumerate(sizes) if s < 200]
        if drop:
            land = land & ~np.isin(lab, drop)
    return land


def render(elev, dx_m, exagg, contrast, sigma, multi, suffix=""):
    land = clean_land(elev > 0.5)
    dem = np.clip(elev, 0, None)
    if sigma > 0:
        dem = ndimage.gaussian_filter(dem, sigma)
    shade = hillshade(dem, dx_m, exagg, multi=multi)
    # faktor cahaya: datar -> 1,0
    factor = np.clip(1 + contrast * (shade / math.sin(math.radians(45)) - 1), 0.45, 1.35)
    arr = tint(np.clip(elev, 0, None)) * factor[:, :, None]
    # tinta lereng (rasa arsir escarpment peta ukiran): lereng curam
    # digelapkan sepia di segala arah hadap, dinding lembah Seine terbaca
    # juga di sisi yang terang oleh hillshade.
    gy, gx = np.gradient(dem, dx_m, dx_m)
    slope = np.sqrt(gx**2 + gy**2)
    ink = np.clip((slope - 0.03) / 0.18, 0, 1) ** 0.8 * 0.50
    ink = np.where(land, ink, 0).astype(np.float32)
    arr = arr * (1 - ink[:, :, None]) + SLOPE_INK * ink[:, :, None]
    # butir perkamen sangat halus (bukan tekstur referensi, noise sendiri)
    rng = np.random.default_rng(1204)
    grain = ndimage.gaussian_filter(rng.normal(0, 1, elev.shape).astype(np.float32), 1.5)
    grain /= (np.abs(grain).max() + 1e-9)
    arr *= (1 + 0.028 * grain)[:, :, None]
    arr[~land] = SEA
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).resize(
        (1280, 720), Image.BOX)
    # mask darat keluaran: fraksi darat per piksel > 0,5
    frac = Image.fromarray((land * 255).astype(np.uint8)).resize((1280, 720), Image.BOX)
    mask = np.asarray(frac) > 127
    # garis pantai 1 px dari tepi mask
    edge = mask & ~ndimage.binary_erosion(mask)
    edge |= (~mask) & ndimage.binary_dilation(mask) & ~mask
    a = np.asarray(img).astype(np.float32)
    # water-lining: garis sejajar pantai di laut (peta ukiran dewasa)
    dist = ndimage.distance_transform_edt(~mask)
    for d0, alpha in ((3, 0.38), (7, 0.26), (12, 0.16)):
        line = np.clip(1 - np.abs(dist - d0) / 1.6, 0, 1) * alpha
        a = a * (1 - line[:, :, None]) + np.array([104, 136, 148], np.float32) * line[:, :, None]
    a[edge] = COAST_INK
    img = Image.fromarray(a.astype(np.uint8))
    mask_img = np.where(mask, 255, 0).astype(np.uint8)
    mask_img[edge] = 128
    os.makedirs(OUT, exist_ok=True)
    p1 = os.path.join(OUT, f"relief-seine-1280{suffix}.png")
    p2 = os.path.join(OUT, f"relief-seine-mask-darat{suffix}.png")
    img.save(p1)
    Image.fromarray(mask_img, "L").save(p2)
    return p1, p2, mask


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exagg", type=float, default=4.5)
    ap.add_argument("--contrast", type=float, default=1.1)
    ap.add_argument("--sigma", type=float, default=1.2)
    ap.add_argument("--multi", type=float, default=0.25)
    ap.add_argument("--suffix", default="")
    args = ap.parse_args()

    mos, tx0, ty0, info = load_mosaic()
    elev, meta = sample_dem(mos, tx0, ty0)
    np.save(os.path.join(BASE, "peta/dem-seine/elev-grid-5120x2880.npy"), elev)
    p1, p2, mask = render(elev, meta["m_per_px_grid"], args.exagg,
                          args.contrast, args.sigma, args.multi, args.suffix)
    land = elev > 0.5
    pts = {"Rouen": (1.099, 49.443), "Paris": (2.352, 48.857),
           "Caen": (-0.370, 49.183), "Gaillard": (1.403, 49.238),
           "LeHavre": (0.108, 49.494), "plateau_utara_Rouen": (1.10, 49.65),
           "Artois": (2.30, 50.35), "Champagne": (3.90, 49.10)}
    fr = R.Frame(0.55, 49.35, 1100)
    cw, ch, box = meta["cw"], meta["ch"], meta["box_kanvas"]
    sample_pts = {}
    for name, (lon, lat) in pts.items():
        x, y = fr.p1(lon, lat)
        gx = int((x - box[0]) / cw * 5120); gy = int((y - box[1]) / ch * 2880)
        sample_pts[name] = {"px1280": [round((x - box[0]) * 1280 / cw),
                                       round((y - box[1]) * 720 / ch)],
                            "elev_m": round(float(elev[gy, gx]), 1)}
    stats = {"dem": info, "frame": meta,
             "params": vars(args),
             "elev_frame_m": {"min": round(float(elev.min()), 1),
                              "max": round(float(elev.max()), 1),
                              "darat_min": round(float(elev[land].min()), 1),
                              "darat_median": round(float(np.median(elev[land])), 1),
                              "darat_p95": round(float(np.percentile(elev[land], 95)), 1),
                              "darat_max": round(float(elev[land].max()), 1)},
             "fraksi_darat": round(float(land.mean()), 4),
             "titik_cek": sample_pts,
             "keluaran": [p1, p2]}
    print(json.dumps(stats, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
