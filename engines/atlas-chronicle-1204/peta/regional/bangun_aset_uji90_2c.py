#!/usr/bin/env python3
"""Aset tahap 2c (2026-12-14): kanvas Seine + armada TANPA label/pin
terbakar (semua label jadi overlay tercatat gate tabrakan), dan
koreksi Évreux/Vexin: biru Prancis sejak Le Goulet 22 Mei 1200,
kecuali kantong Les Andelys/Château-Gaillard tetap merah s.d.
jatuh Mar 1204 (riset-evreux-vexin-20261214.md).

Keluaran (aset 2b tidak diubah):
- seine-kanvas1100km-merah-2c.png  (1203: Normandia merah,
  Évreux/Vexin biru, Gaillard merah)
- seine-kanvas1100km-biru-2c.png   (Normandia penuh biru)
- mask-normandia-seine-2c.png      (mask rambatan: Normandia
  TANPA Évreux/Vexin, DENGAN kantong Gaillard)
- armada-kanvas2100km-2c.png       (tanpa label/pin/rute terbakar)
- aset-2c.json                     (cek piksel warna + gate rute
  tebal garis & ikon kapal vs darat)
"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_peta_regional_uji90 as R
import bangun_aset_uji90 as B

BASE = os.path.dirname(os.path.abspath(__file__))
CITIES = B.CITIES

# Poligon skematis Évrécin + Vexin Norman (biru sejak 1200).
# Batas barat kira-kira garis Évreux–Le Neubourg (riset: garis
# membelah comté); timur sampai Epte; utara Vexin s.d. Gisors.
EVREUX_VEXIN = [(0.92, 48.68), (1.30, 48.70), (1.72, 48.82),
                (2.02, 49.02), (2.00, 49.48), (1.70, 49.46),
                (1.58, 49.34), (1.52, 49.30), (1.30, 49.20),
                (1.16, 49.16), (1.00, 49.10), (0.94, 48.92)]
GAILLARD_DISC_KM = 13.0     # kantong Les Andelys tetap merah


def poly_mask(fr, poly):
    im = Image.new("L", (R.W, R.H), 0)
    ImageDraw.Draw(im).polygon([fr.p1(a, b) for a, b in poly], fill=255)
    return np.asarray(im) > 0


def largest(m):
    return B.largest(m)


def build_seine():
    fr = R.Frame(0.55, 49.35, 1100)
    bbox = R.frame_bbox(fr)
    angevin04 = R.mask_of_polys(fr, R.CLIO[("Angevin Empire", 1204)], bbox)
    angevin06 = R.mask_of_polys(fr, R.CLIO[("Angevin Empire", 1206)], bbox)
    france04 = R.mask_of_polys(fr, R.CLIO[("Kingdom of France", 1204)], bbox)
    france06 = R.mask_of_polys(fr, R.CLIO[("Kingdom of France", 1206)], bbox)
    duchy66 = R.mask_of_polys(fr, R.CLIO[("Duchy of Normandy", 1066)], bbox)
    land = R.mask_of_rings(fr, R.LAND_RINGS, bbox)
    lon, lat = fr.lonlat_grid()
    diff = angevin04 & ~angevin06 & france06 & ~france04
    utara = diff & (lon >= -2.2) & (lon <= 1.95) & (lat >= 48.85)
    normandy = ((duchy66 & diff) | utara) & land
    normandy = ndimage.binary_fill_holes(largest(normandy)) & land

    # --- koreksi Évreux/Vexin (Le Goulet 1200) ---
    ev = poly_mask(fr, EVREUX_VEXIN) & land
    glo, gla = CITIES["Gaillard"]
    dist_g = np.hypot((lon - glo) * 111.32 * math.cos(math.radians(gla)),
                      (lat - gla) * 110.57)
    gaillard_disc = (dist_g <= GAILLARD_DISC_KM) & land
    ev_blue = ev & ~gaillard_disc          # biru sejak 1200
    # mask rambatan 1204: Normandia tanpa Évreux/Vexin (sudah biru,
    # tidak ikut rambatan), kantong Gaillard tetap di dalam mask
    norm_spread = (normandy & ~ev_blue) | gaillard_disc
    norm_spread = norm_spread & land

    france_main = largest(france04 & land)
    france_all = (france_main | ev_blue) & land
    angevin_excl = angevin04 & ~normandy
    brit_poly = [(-1.51, 48.64), (-1.20, 48.35), (-1.21, 48.12),
                 (-1.37, 47.72), (-1.18, 47.37), (-1.55, 47.12),
                 (-5.2, 47.4), (-5.2, 49.0), (-1.8, 48.9)]
    brittany = poly_mask(fr, brit_poly) & angevin04 & land & ~normandy
    poitou = angevin_excl & ~brittany & (lat < 47.35) & (lon > -1.2)
    angevin_direct = angevin_excl & ~brittany & ~poitou
    angevin_direct = angevin_direct & ~france_all
    poitou = poitou & ~france_all
    channel_islands = (land & (lon > -2.75) & (lon < -1.85) &
                       (lat > 49.0) & (lat < 49.75) & ~normandy & ~brittany)
    angevin_direct = angevin_direct | channel_islands
    # Normandia merah 1203 = mask rambatan (termasuk kantong Gaillard)
    norm_red = norm_spread & ~france_all

    def overlay(blue_full):
        def draw(d, fr_, land_, ov=None):
            if ov is not None:
                yy, xx = np.mgrid[0:R.H, 0:R.W]
                hatch = brittany & (((xx + yy) % 30) < 4)
                harr = np.zeros((R.H, R.W, 4), np.uint8)
                harr[hatch] = (90, 24, 34, 110)
                ov.alpha_composite(Image.fromarray(harr, "RGBA").resize(
                    (R.W * R.SS, R.H * R.SS), Image.LANCZOS))
                # kontur tinta: tepi Normandia-merah (termasuk kantong
                # Gaillard di dalam biru Évreux/Vexin) — tanpa label/pin
                R.ink_contour(ov, norm_spread, width_px=5, alpha=200)
                R.ink_contour(ov, ev_blue, width_px=4, alpha=150,
                              clip=ndimage.binary_erosion(land, iterations=4))
        return draw

    washes_red = [(angevin_direct, R.ANGEVIN_WINE, R.EVENT_DENS),
                  (brittany, R.NORMANDY_WINE, 0.42),
                  (poitou, R.ANGEVIN_WINE, 0.60),
                  (norm_red, R.NORMANDY_WINE, R.EVENT_DENS),
                  (france_all, R.FRANCE_BLUE, R.EVENT_DENS)]
    img_red, _ = R.render(fr, washes_red, seed=12041,
                          draw_overlay=overlay(False))
    img_red.save(os.path.join(BASE, "seine-kanvas1100km-merah-2c.png"))
    print("seine merah-2c selesai", flush=True)
    washes_blue = [(angevin_direct, R.ANGEVIN_WINE, R.EVENT_DENS),
                   (brittany, R.NORMANDY_WINE, 0.42),
                   (poitou, R.ANGEVIN_WINE, 0.60),
                   (norm_spread, R.FRANCE_BLUE, R.EVENT_DENS),
                   (france_all, R.FRANCE_BLUE, R.EVENT_DENS)]
    img_blue, _ = R.render(fr, washes_blue, seed=12041,
                           draw_overlay=overlay(True))
    img_blue.save(os.path.join(BASE, "seine-kanvas1100km-biru-2c.png"))
    print("seine biru-2c selesai", flush=True)
    Image.fromarray((norm_spread * 255).astype(np.uint8)).save(
        os.path.join(BASE, "mask-normandia-seine-2c.png"))

    def px(img, lo, la):
        x, y = fr.p1(lo, la)
        return list(img.getpixel((int(x), int(y))))
    def inmask(m, lo, la):
        x, y = fr.p1(lo, la)
        return bool(m[int(y), int(x)])
    cek = {
        "evreux_di_mask_rambatan": inmask(norm_spread, 1.15, 49.02),
        "vernon_di_mask_rambatan": inmask(norm_spread, 1.48, 49.09),
        "gisors_di_mask_rambatan": inmask(norm_spread, 1.78, 49.28),
        "gaillard_di_mask_rambatan": inmask(norm_spread, *CITIES["Gaillard"]),
        "rouen_di_mask_rambatan": inmask(norm_spread, *CITIES["Rouen"]),
        "falaise_di_mask_rambatan": inmask(norm_spread, *CITIES["Falaise"]),
        "caen_di_mask_rambatan": inmask(norm_spread, *CITIES["Caen"]),
        "piksel_merah1203": {
            "Evreux": px(img_red, 1.15, 49.02),
            "Vernon": px(img_red, 1.48, 49.09),
            "Gisors": px(img_red, 1.78, 49.28),
            "Gaillard": px(img_red, *CITIES["Gaillard"]),
            "Rouen": px(img_red, *CITIES["Rouen"]),
            "Paris": px(img_red, *CITIES["Paris"])},
        "piksel_biru_penuh": {
            "Gaillard": px(img_blue, *CITIES["Gaillard"]),
            "Evreux": px(img_blue, 1.15, 49.02)},
        "luas_ev_blue_km2": round(R.mask_area_km2(fr, ev_blue)),
        "luas_mask_rambatan_km2": round(R.mask_area_km2(fr, norm_spread)),
    }
    # biru = kanal B dominan; merah = kanal R dominan
    for k, v in cek["piksel_merah1203"].items():
        cek["piksel_merah1203"][k] = {"rgb": v,
                                      "biru": bool(v[2] > v[0] + 20),
                                      "merah": bool(v[0] > v[2] + 20)}
    return cek


def build_armada():
    fr = R.Frame(22.0, 40.6, 2100)
    bbox = R.frame_bbox(fr)
    byz = R.mask_of_polys(fr, R.CLIO[("Byzantine Empire", 1204)], bbox)
    lon, lat = fr.lonlat_grid()
    byz = byz & ~((lon > 32.0) & (lat < 36.0))
    byz = byz & ~((lon > 30.8) & (lat < 39.8))
    ven = R.mask_of_polys(fr, R.CLIO[("Republic of Venice", 1204)], bbox)

    def draw(d, fr_, land_, ov=None):
        pass    # tanpa label/pin/rute terbakar; semua overlay tercatat

    img, land = R.render(fr, [(byz, R.BYZ_PURPLE, 0.85),
                              (ven, R.VENICE_TERRA, R.EVENT_DENS)],
                         seed=12042, draw_overlay=draw)
    img.save(os.path.join(BASE, "armada-kanvas2100km-2c.png"))
    print("armada-2c selesai", flush=True)
    return fr, land


def gate_rute(fr, land):
    """Gate rute dengan TEBAL garis + ikon kapal vs darat NE10m.
    Skala acuan frame km2050: 1 px frame = (2100/2050)*3 px kanvas.
    Garis 7px frame -> jari-jari 3,5px frame; kapal 48px -> r24px.
    Pengecualian tertulis: ujung pelabuhan 70px kanvas (Zara/
    Konstantinopel) dan ruas Dardanelles (selat lebih sempit dari
    garis+ikon pada skala ini)."""
    _, _, _, route_px = _route_only(fr)
    rp = np.asarray(route_px, float)
    seg = np.hypot(np.diff(rp[:, 0]), np.diff(rp[:, 1]))
    cum = np.concatenate([[0], np.cumsum(seg)])
    s = np.arange(0, cum[-1], 3)
    x = np.interp(s, cum, rp[:, 0]); y = np.interp(s, cum, rp[:, 1])
    # lonlat tiap sampel untuk ruas Dardanelles
    lon_s = np.array([fr.lon_at_x(v) for v in x])
    lat_s = np.array([fr.lat_at_y(v) for v in y])
    dard = (lon_s >= 26.25) & (lon_s <= 27.05) & (lat_s >= 39.95) & (lat_s <= 40.55)
    keep = ((np.hypot(x - rp[0, 0], y - rp[0, 1]) > 70) &
            (np.hypot(x - rp[-1, 0], y - rp[-1, 1]) > 70))
    # jarak ke darat terdekat (px kanvas) untuk tiap sampel
    dist_land = ndimage.distance_transform_edt(~land)
    d_sampel = dist_land[np.clip(y.astype(int), 0, R.H - 1),
                         np.clip(x.astype(int), 0, R.W - 1)]
    skala = (2100 / 2050) * 3.0     # px kanvas per px frame @km2050
    hasil = {}
    for nama, r_frame in (("garis_tengah", 0.0), ("tebal_garis_7px", 3.5),
                          ("ikon_kapal_48px", 24.0)):
        r_kanvas = r_frame * skala
        kena = keep & (d_sampel <= r_kanvas)
        hasil[nama] = {
            "jari_jari_px_frame": r_frame,
            "jari_jari_px_kanvas": round(r_kanvas, 1),
            "sampel_total": int(keep.sum()),
            "sampel_kena_darat": int(kena.sum()),
            "di_dardanelles": int((kena & dard).sum()),
            "di_luar_dardanelles": int((kena & ~dard).sum()),
            "jarak_darat_terdekat_px_kanvas_di_luar_dard":
                round(float(d_sampel[keep & ~dard].min()), 1),
        }
        if (kena & ~dard).any():
            idx = np.where(kena & ~dard)[0]
            hasil[nama]["contoh_kena_luar_dard_lonlat"] = [
                [round(float(lon_s[i]), 2), round(float(lat_s[i]), 2)]
                for i in idx[::max(1, len(idx) // 8)]][:8]
    hasil["pengecualian_tertulis"] = (
        "ujung pelabuhan 70px kanvas dari Zara/Konstantinopel; "
        "ruas Dardanelles lon 26.25-27.05 lat 39.95-40.55 "
        "(selat lebih sempit dari tebal garis+ikon kapal skala ini)")
    hasil["panjang_px_kanvas"] = round(float(cum[-1]))
    return hasil, route_px


def _route_only(fr):
    # geometri rute sama persis 2b (pathfinding NE10m + Chaikin)
    route_ll = [(15.229, 44.116), (14.949, 44.235), (14.663, 44.136),
                (14.622, 43.644), (15.913, 42.612), (16.330, 42.582),
                (18.767, 40.595), (18.714, 40.084), (18.603, 40.005),
                (19.550, 39.550), (20.050, 38.550), (20.350, 37.600),
                (21.305, 36.200),
                (21.597, 36.200), (21.866, 35.975), (23.096, 35.975),
                (24.016, 36.629), (24.108, 36.775), (24.727, 37.185),
                (24.944, 37.185), (25.108, 37.283), (25.440, 37.292),
                (25.659, 37.419), (25.670, 37.839), (25.182, 38.268),
                (25.280, 39.127), (25.406, 39.322), (25.953, 39.702),
                (25.807, 39.780), (25.821, 39.898), (26.050, 39.950),
                (26.280, 40.050), (26.320, 40.100), (26.380, 40.150),
                (26.370, 40.180), (26.460, 40.220), (26.520, 40.260),
                (26.580, 40.300), (26.620, 40.340), (26.670, 40.380),
                (26.790, 40.448), (27.301, 40.575), (27.495, 40.743),
                (27.596, 40.723), (27.683, 40.782), (28.796, 40.772),
                (28.942, 40.870), (28.977, 41.008)]
    route_px = [fr.p1(a, b) for a, b in route_ll]

    def chaikin(pts, iters=2):
        pts = [np.asarray(p, float) for p in pts]
        for _ in range(iters):
            out = [pts[0]]
            for a_, b_ in zip(pts, pts[1:]):
                out += [a_ * 0.75 + b_ * 0.25, a_ * 0.25 + b_ * 0.75]
            out.append(pts[-1]); pts = out
        return [tuple(p) for p in pts]
    return fr, None, None, chaikin(route_px)


if __name__ == "__main__":
    cek = build_seine()
    fra, land = build_armada()
    gate, route_px = gate_rute(fra, land)
    out = {"evreux_vexin": cek, "gate_rute_tebal_dan_kapal": gate,
           "route_px_kanvas": [[round(a, 1), round(b, 1)]
                               for a, b in route_px]}
    with open(os.path.join(BASE, "aset-2c.json"), "w") as fh:
        json.dump(out, fh, indent=2, ensure_ascii=False)
    print(json.dumps({"evreux_vexin": cek,
                      "gate_rute_tebal_dan_kapal": gate},
                     indent=2, ensure_ascii=False))

# ---------- spline Catmull-Rom sentripetal + gate smooth ----------
def catmull_rom_centripetal(pts, samples_per_seg=40):
    """Spline Catmull-Rom alpha=0,5 melewati semua waypoint persis."""
    P = [np.asarray(pts[0], float)]+[np.asarray(p, float) for p in pts] \
        + [np.asarray(pts[-1], float)]
    out = []
    for i in range(1, len(P)-2):
        p0, p1, p2, p3 = P[i-1], P[i], P[i+1], P[i+2]
        def knot(a, b): return max(np.hypot(*(b-a))**0.5, 1e-6)
        t0 = 0.0; t1 = t0+knot(p0, p1); t2 = t1+knot(p1, p2)
        t3 = t2+knot(p2, p3)
        for j in range(samples_per_seg):
            t = t1+(t2-t1)*j/samples_per_seg
            A1 = (t1-t)/(t1-t0)*p0+(t-t0)/(t1-t0)*p1
            A2 = (t2-t)/(t2-t1)*p1+(t-t1)/(t2-t1)*p2
            A3 = (t3-t)/(t3-t2)*p2+(t-t2)/(t3-t2)*p3
            B1 = (t2-t)/(t2-t0)*A1+(t-t0)/(t2-t0)*A2
            B2 = (t3-t)/(t3-t1)*A2+(t-t1)/(t3-t1)*A3
            C = (t2-t)/(t2-t1)*B1+(t-t1)/(t2-t1)*B2
            out.append(tuple(C))
    out.append(tuple(P[-2]))
    return out

def resample_arclength(pts, step):
    P = np.asarray(pts, float)
    seg = np.hypot(np.diff(P[:, 0]), np.diff(P[:, 1]))
    cum = np.concatenate([[0], np.cumsum(seg)])
    s = np.arange(0, cum[-1], step)
    return [(float(np.interp(v, cum, P[:, 0])),
             float(np.interp(v, cum, P[:, 1]))) for v in s] \
        + [tuple(P[-1])], float(cum[-1])

def gate_smooth(fr, land):
    _, _, _, route_px = _route_only(fr)
    # waypoint asli (sebelum Chaikin) dari route_ll di _route_only:
    # rekonstruksi dari daftar yang sama lewat fungsi di bawah
    route_ll = _route_ll()
    wp = [fr.p1(a, b) for a, b in route_ll]
    spline = catmull_rom_centripetal(wp)
    # pembulatan sudut: resample 72px kanvas -> Chaikin 3x ->
    # resample 2px frame (6px kanvas) -> gaussian sigma 5 sampel
    rs72, _ = resample_arclength(spline, 72.0)
    P72 = np.asarray(rs72, float)
    for _ in range(3):
        Q = [P72[0]]
        for a_, b_ in zip(P72, P72[1:]):
            Q += [a_*0.75+b_*0.25, a_*0.25+b_*0.75]
        Q.append(P72[-1]); P72 = np.asarray(Q)
    rs, total = resample_arclength([tuple(p) for p in P72], 6.0)
    _Q = np.asarray(rs, float)
    _S = np.stack([ndimage.gaussian_filter1d(_Q[:, 0], 5, mode="nearest"),
                   ndimage.gaussian_filter1d(_Q[:, 1], 5, mode="nearest")],
                  axis=1)
    _S[0] = _Q[0]; _S[-1] = _Q[-1]
    rs = [tuple(p) for p in _S]
    spline = rs
    P = np.asarray(rs, float)
    # sudut belok antar-sampel 2px frame
    v = np.diff(P, axis=0)
    ang = np.arctan2(v[:, 1], v[:, 0])
    dang = np.abs((np.diff(ang)+np.pi) % (2*np.pi)-np.pi)
    # gate laut: sampel spline tiap 3px kanvas + setengah lebar pita
    fine, _ = resample_arclength(spline, 3.0)
    F = np.asarray(fine, float)
    lon_s = np.array([fr.lon_at_x(v) for v in F[:, 0]])
    lat_s = np.array([fr.lat_at_y(v) for v in F[:, 1]])
    dard = (lon_s >= 26.1) & (lon_s <= 27.05) & (lat_s >= 39.9) & (lat_s <= 40.55)
    keep = ((np.hypot(F[:, 0]-F[0, 0], F[:, 1]-F[0, 1]) > 70) &
            (np.hypot(F[:, 0]-F[-1, 0], F[:, 1]-F[-1, 1]) > 70))
    dist_land = ndimage.distance_transform_edt(~land)
    d_s = dist_land[np.clip(F[:, 1].astype(int), 0, R.H-1),
                    np.clip(F[:, 0].astype(int), 0, R.W-1)]
    hasil = {"kurva": "Catmull-Rom sentripetal alpha=0,5 + Chaikin 3x + gaussian sigma5 sampel",
             "resample_px_frame": 2,
             "panjang_px_kanvas": round(total),
             "panjang_px_frame1280": round(total/3, 1),
             "sudut_belok_maks_derajat_per_2px": round(float(np.degrees(dang.max())), 2),
             "sudut_belok_rata2_derajat": round(float(np.degrees(dang.mean())), 3)}
    for nama, r_frame in (("garis_tengah_spline", 0.0),
                          ("spline_setengah_lebar_pita_4.5px", 4.5),
                          ("spline_tebal_garis_7px", 3.5),
                          ("spline_ikon_kapal_44px", 22.0)):
        r_kanvas = r_frame*3.07
        kena = keep & (d_s <= r_kanvas)
        hasil[nama] = {"sampel_total": int(keep.sum()),
                       "kena_darat": int(kena.sum()),
                       "di_dardanelles": int((kena & dard).sum()),
                       "di_luar_dardanelles": int((kena & ~dard).sum())}
        if (kena & ~dard).any():
            idx = np.where(kena & ~dard)[0]
            hasil[nama]["contoh_luar_dard_lonlat"] = [
                [round(float(lon_s[i]), 2), round(float(lat_s[i]), 2)]
                for i in idx[::max(1, len(idx)//8)]][:8]
    return hasil, rs

def _route_ll():
    return [(15.229, 44.116), (14.80, 44.25), (14.55, 43.95),
            (14.622, 43.644), (15.913, 42.612), (16.330, 42.582),
            (18.767, 40.595), (18.603, 40.005), (18.85, 39.90),
            (19.550, 39.550), (20.050, 38.550), (20.350, 37.600),
            (21.305, 36.200), (21.597, 36.200), (21.866, 35.975),
            (23.096, 35.975), (24.016, 36.629), (24.108, 36.775),
            (24.727, 37.185), (24.944, 37.185), (25.108, 37.283),
            (25.440, 37.292), (25.659, 37.419), (25.670, 37.839),
            (25.182, 38.268), (25.280, 39.127), (25.406, 39.322),
            (25.953, 39.702), (25.807, 39.780), (25.821, 39.898),
            (26.050, 39.950), (26.280, 40.050), (26.320, 40.100),
            (26.380, 40.150), (26.370, 40.180), (26.460, 40.220),
            (26.520, 40.260), (26.580, 40.300), (26.620, 40.340),
            (26.670, 40.380), (26.790, 40.448), (27.301, 40.575),
            (27.495, 40.743), (27.596, 40.723), (27.683, 40.782),
            (28.796, 40.772), (28.88, 40.90), (28.977, 41.008)]

def gate_saja():
    fr = R.Frame(22.0, 40.6, 2100)
    bbox = R.frame_bbox(fr)
    land = R.mask_of_rings(fr, R.LAND_RINGS, bbox)
    gate, spline_rs = gate_smooth(fr, land)
    path = os.path.join(BASE, "aset-2c.json")
    out = json.load(open(path)) if os.path.exists(path) else {}
    out["gate_smooth_spline"] = gate
    out["spline_px_kanvas"] = [[round(a, 1), round(b, 1)] for a, b in spline_rs]
    with open(path, "w") as fh:
        json.dump(out, fh, indent=2, ensure_ascii=False)
    print(json.dumps(gate, indent=2, ensure_ascii=False))

if __name__ == "__main__" and "--gate-saja" in sys.argv:
    gate_saja(); sys.exit(0)
