#!/usr/bin/env python3
"""Centerline Seine bersumber untuk frame Gaillard (80 km) + Seine regional (470 km).

Perbaikan review Opus 02:50 §2 butir 2: garis sungai manual 9/14 titik
mendaki bukit (terukur 68% panjang >15 m di atas dasar lembah terdekat).
Pengganti: Natural Earth 10m rivers lake centerlines (public domain,
`peta/regional/ne_10m_rivers_lake_centerlines.zip`, unduh 2026-12-14 dari
naciscdn.org) sebagai urutan waypoint, lalu tiap segmen antar-titik NE
ditelusuri ulang least-cost di atas DEM lokal (terrarium z11 Gaillard /
grid elevasi regional 5120x2880) supaya garis duduk di dasar lembah,
bukan memotong leher meander seperti generalisasi NE mentah.

Keluaran: seine-river-gaillard.json + seine-river-regional.json (polilini
piksel 1280x720 per frame, sudah terpotong ke frame) dan
gate-sungai-seine.json (lama vs NE mentah vs hybrid: % panjang >15 m dan
>40 m di atas dasar lembah terdekat = elevasi minimum radius 1,5 km
Gaillard / 25 px regional).
"""
import heapq, json, math, os, struct, sys, zipfile
import numpy as np
from PIL import Image
from scipy import ndimage

BASE = ".."
IKON = os.path.join(BASE, "ikon-peta-ukiran")
sys.path.insert(0, os.path.join(BASE, "peta/regional"))
sys.path.insert(0, IKON)
import buat_relief as BR
import render_peta_regional_uji90 as R


def seine_ne():
    """Baca shapefile NE (polyline) + DBF tanpa dependensi GIS."""
    z = zipfile.ZipFile(os.path.join(
        BASE, "peta/regional/ne_10m_rivers_lake_centerlines.zip"))
    shp = z.read("ne_10m_rivers_lake_centerlines.shp")
    dbf = z.read("ne_10m_rivers_lake_centerlines.dbf")
    nrec = struct.unpack("<I", dbf[4:8])[0]
    hlen = struct.unpack("<H", dbf[8:10])[0]
    rlen = struct.unpack("<H", dbf[10:12])[0]
    fields, off = [], 32
    while dbf[off] != 0x0D:
        fields.append((dbf[off:off+11].split(b"\x00")[0].decode(), dbf[off+16]))
        off += 32
    names = []
    for i in range(nrec):
        r = dbf[hlen+i*rlen:hlen+(i+1)*rlen]
        pos, d = 1, {}
        for name, ln in fields:
            d[name] = r[pos:pos+ln].decode(
                "utf-8", "replace").split("\x00")[0].strip()
            pos += ln
        names.append(d.get("name", ""))
    pos, shapes = 100, []
    while pos < len(shp):
        _, clen = struct.unpack(">ii", shp[pos:pos+8])
        pos += 8
        if struct.unpack("<i", shp[pos:pos+4])[0] == 3:
            nparts, npoints = struct.unpack("<ii", shp[pos+36:pos+44])
            pts = np.frombuffer(shp, dtype="<f8", count=npoints*2,
                                offset=pos+44+4*nparts).reshape(-1, 2)
            shapes.append(pts)
        else:
            shapes.append(np.zeros((0, 2)))
        pos += clen*2
    for name, pts in zip(names, shapes):
        if name == "Seine":
            return [(float(a), float(b)) for a, b in pts]
    raise RuntimeError("Seine tidak ada di NE rivers")


def dijkstra(cost, start, goal, margin=150):
    H, W = cost.shape
    dist = np.full((H, W), np.inf)
    prev = np.full((H, W), -1, np.int32)
    sx, sy = start; gx, gy = goal
    x0, x1 = max(0, min(sx, gx)-margin), min(W, max(sx, gx)+margin)
    y0, y1 = max(0, min(sy, gy)-margin), min(H, max(sy, gy)+margin)
    dist[sy, sx] = 0
    pq = [(0.0, sx, sy)]
    while pq:
        d, x, y = heapq.heappop(pq)
        if d > dist[y, x]:
            continue
        if (x, y) == (gx, gy):
            break
        for dx, dy in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
            nx, ny = x+dx, y+dy
            if not (x0 <= nx < x1 and y0 <= ny < y1):
                continue
            nd = d + math.hypot(dx, dy)*(cost[y, x]+cost[ny, nx])/2
            if nd < dist[ny, nx]:
                dist[ny, nx] = nd
                prev[ny, nx] = y*W+x
                heapq.heappush(pq, (nd, nx, ny))
    path, cur = [], gy*W+gx
    while cur != -1:
        path.append((cur % W, cur//W))
        cur = prev[cur//W, cur % W]
    return path[::-1]


def trace(elev, xy, ne_pts, snap_rad, px_m, elev0=12.0, k=0.55):
    """Waypoint NE -> snap ke sel terendah dekatnya -> least-cost DEM."""
    es = ndimage.gaussian_filter(elev, 1.0)
    gy, gx = np.gradient(es, px_m, px_m)
    slope = np.sqrt(gx**2+gy**2)
    cost = (1.0 + np.clip(es-elev0, 0, None)**1.5*k
            + np.clip(slope-0.02, 0, None)*260)
    cost = np.where(elev <= 0.5, cost+40.0, cost)  # jangan lari ke laut
    snapped = []
    for lon, lat in ne_pts:
        x, y = xy(lon, lat)
        xi = min(1279, max(0, int(round(x)))); yi = min(719, max(0, int(round(y))))
        sub = es[max(0, yi-snap_rad):yi+snap_rad+1,
                 max(0, xi-snap_rad):xi+snap_rad+1]
        j, i = np.unravel_index(np.argmin(sub), sub.shape)
        s = (max(0, xi-snap_rad)+int(i), max(0, yi-snap_rad)+int(j))
        if not snapped or math.hypot(s[0]-snapped[-1][0],
                                     s[1]-snapped[-1][1]) > 5:
            snapped.append(s)
    path = []
    for a, b in zip(snapped[:-1], snapped[1:]):
        seg = dijkstra(cost, a, b)
        path += seg[:-1] if path else seg
    return [(float(x), float(y)) for x, y in path]


def trace_excess(elev, xy, ne_pts, snap_rad=12, px_m=367.0, floor_rad=25,
                 densify_px=8.0, c_excess=0.1):
    """Telusur lembah regional (perbaikan putaran 2 Opus §2/§8): biaya
    Dijkstra menghukum kuadrat selisih elevasi terhadap dasar lembah
    (minimum radius floor_rad), bukan elevasi absolut — biaya absolut
    lama memotong plateau antar-waypoint NE (11,6% panjang >15 m di
    atas dasar lembah, gate meminta <=5%). Waypoint NE dirapatkan tiap
    densify_px dan di-snap ke sel excess terendah dekatnya supaya jalur
    tetap di koridor Seine (deviasi terukur median 1,6 px, maks 16 px
    dari centerline NE), lalu least-cost antar-waypoint."""
    es = ndimage.gaussian_filter(elev, 1.0)
    floor = ndimage.minimum_filter(elev, size=2*floor_rad+1, mode="nearest")
    excess = np.clip(elev-floor, 0, None)
    gy, gx = np.gradient(es, px_m, px_m)
    slope = np.sqrt(gx**2+gy**2)
    cost = (1.0 + c_excess*excess**2
            + np.clip(slope-0.02, 0, None)*260)
    cost = np.where(elev <= 0.5, cost+40.0, cost)  # jangan lari ke laut
    raw = resample([xy(a, b) for a, b in ne_pts], densify_px)
    snapped = []
    for x, y in raw:
        xi = min(1279, max(0, int(round(x))))
        yi = min(719, max(0, int(round(y))))
        x0, x1 = max(0, xi-snap_rad), min(1280, xi+snap_rad+1)
        y0, y1 = max(0, yi-snap_rad), min(720, yi+snap_rad+1)
        sub = excess[y0:y1, x0:x1] + 0.02*es[y0:y1, x0:x1]
        j, i = np.unravel_index(np.argmin(sub), sub.shape)
        s = (x0+int(i), y0+int(j))
        if not snapped or math.hypot(s[0]-snapped[-1][0],
                                     s[1]-snapped[-1][1]) > 5:
            snapped.append(s)
    path = []
    for a, b in zip(snapped[:-1], snapped[1:]):
        seg = dijkstra(cost, a, b, margin=80)
        path += seg[:-1] if path else seg
    return [(float(x), float(y)) for x, y in path]


def resample(pts, step):
    pts = [np.array(p, float) for p in pts]
    seg = [0.0]
    for a, b in zip(pts[:-1], pts[1:]):
        seg.append(seg[-1]+float(np.hypot(*(b-a))))
    total = seg[-1]
    arr = np.array(pts); dist = np.array(seg)
    # buang jarak duplikat agar interp monoton
    keep = np.concatenate([[True], np.diff(dist) > 1e-9])
    arr, dist = arr[keep], dist[keep]
    t = np.arange(0, total, step)
    out = np.column_stack([np.interp(t, dist, arr[:, 0]),
                           np.interp(t, dist, arr[:, 1])])
    return [tuple(p) for p in out] + [tuple(arr[-1])]


def clip_rect(pts, w=1280, h=720):
    """Potong polilini ke frame; hasil daftar sub-polilini terlihat."""
    def inside(p):
        return 0 <= p[0] < w and 0 <= p[1] < h
    def cross(a, b):
        # titik potong segmen a-b dengan tepi frame terdekat ke a
        ts = []
        if b[0] != a[0]:
            for X in (0.0, w-1.0):
                t = (X-a[0])/(b[0]-a[0])
                if 0 <= t <= 1:
                    ts.append(t)
        if b[1] != a[1]:
            for Y in (0.0, h-1.0):
                t = (Y-a[1])/(b[1]-a[1])
                if 0 <= t <= 1:
                    ts.append(t)
        ts = [t for t in ts
              if inside((a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t))]
        if not ts:
            return None
        t = min(ts) if inside(a) else max(ts)
        return (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t)
    subs, cur = [], []
    for a, b in zip(pts[:-1], pts[1:]):
        if inside(a) and not cur:
            cur = [a]
        if inside(a) and inside(b):
            cur.append(b)
        elif inside(a) and not inside(b):
            c = cross(a, b)
            if c:
                cur.append(c)
            if len(cur) > 1:
                subs.append(cur)
            cur = []
        elif not inside(a) and inside(b):
            c = cross(a, b)
            cur = [c, b] if c else [b]
    if len(cur) > 1:
        subs.append(cur)
    return [s for s in subs if len(s) > 2]


def gate(elev, polylines, floor_rad, label):
    floor = ndimage.minimum_filter(elev, size=2*floor_rad+1, mode="nearest")
    samples = []
    for pts in polylines:
        samples += [p for p in resample(pts, 2.0)
                    if 0 <= p[0] < 1280 and 0 <= p[1] < 720
                    and elev[int(p[1]), int(p[0])] > 0.5]
    d = np.array([elev[int(y), int(x)]-floor[int(y), int(x)]
                  for x, y in samples])
    el = np.array([elev[int(y), int(x)] for x, y in samples])
    out = {"label": label, "n_sampel": len(samples),
           "elev_median_m": round(float(np.median(el)), 1),
           "elev_p90_m": round(float(np.percentile(el, 90)), 1),
           "pct_di_atas_15m": round(100*float((d > 15).mean()), 2),
           "pct_di_atas_40m": round(100*float((d > 40).mean()), 2),
           "selisih_maks_m": round(float(d.max()), 1)}
    print(out)
    return out


def extend_ends(subs, w=1280, h=720):
    """Perpanjang ujung luar polilini ke tepi frame searah ujungnya."""
    def extend(p, q):
        if p[0] <= 2 or p[0] >= w-3 or p[1] <= 2 or p[1] >= h-3:
            return p  # sudah di tepi frame
        dx, dy = p[0]-q[0], p[1]-q[1]
        ts = []
        if dx:
            ts += [(0-p[0])/dx, (w-1-p[0])/dx]
        if dy:
            ts += [(0-p[1])/dy, (h-1-p[1])/dy]
        ts = [t for t in ts if t > 0
              and 0 <= p[0]+dx*t < w and 0 <= p[1]+dy*t < h]
        if not ts:
            return p
        t = min(ts)
        return (p[0]+dx*t, p[1]+dy*t)
    if subs:
        subs[0] = [extend(subs[0][0], subs[0][min(6, len(subs[0])-1)])] + subs[0]
        subs[-1] = subs[-1] + [extend(subs[-1][-1], subs[-1][max(0, len(subs[-1])-7)])]
    return subs


def smooth_subs(subs, step=5.0, sigma=1.0):
    out = []
    for pts in subs:
        s = np.array(resample(pts, step))
        if len(s) > 4:
            sm = ndimage.gaussian_filter1d(s, sigma, axis=0, mode="nearest")
            sm[0], sm[-1] = s[0], s[-1]
            s = sm
        out.append([[round(float(x), 1), round(float(y), 1)] for x, y in s])
    return out


def gaillard(seine):
    W, H = 2560, 1440
    CLON, CLAT, WIDTH_KM = 1.417, 49.238, 80.0
    LON_SPAN = WIDTH_KM/(111.32*math.cos(math.radians(CLAT)))
    LAT_SPAN = (WIDTH_KM*9/16)/110.57
    LONS = CLON+(np.arange(W)+.5)/W*LON_SPAN-LON_SPAN/2
    LATS = CLAT+LAT_SPAN/2-(np.arange(H)+.5)/H*LAT_SPAN
    mos, tx0, ty0, _ = BR.load_mosaic()
    lon_g, lat_g = np.meshgrid(LONS, LATS)
    n = 256*2**BR.Z
    pxg = (lon_g+180)/360*n-tx0*256-.5
    r = np.radians(lat_g)
    pyg = (1-np.log(np.tan(r)+1/np.cos(r))/np.pi)/2*n-ty0*256-.5
    elev = ndimage.map_coordinates(mos, [pyg, pxg], order=1, mode="nearest")
    e = elev.reshape(720, 2, 1280, 2).mean(axis=(1, 3))

    def XY(lon, lat):
        return ((lon-(CLON-LON_SPAN/2))/LON_SPAN*1280,
                ((CLAT+LAT_SPAN/2)-lat)/LAT_SPAN*720)
    # run NE yang melintasi frame (indeks 238..308 pada data 2021-12);
    # titik di luar frame dibuang agar jalur tidak merayap di tepi bawah
    # (sungai sebenarnya di selatan frame di sana) mendaki plateau.
    pts = [(a, b) for a, b in seine
           if 0.90 < a < 1.71 and 49.03 < b < 49.45]
    old = [(1.66,49.03),(1.52,49.07),(1.47,49.13),(1.43,49.20),(1.40,49.25),
           (1.33,49.28),(1.20,49.30),(1.10,49.37),(1.04,49.44)]
    path = trace(e, XY, pts, snap_rad=18, px_m=62.5)
    subs = smooth_subs(extend_ends(clip_rect(path)))
    g = [gate(e, [[XY(a, b) for a, b in old]], 24, "gaillard lama 9 titik"),
         gate(e, [[XY(a, b) for a, b in pts]], 24, "gaillard NE mentah"),
         gate(e, subs, 24, "gaillard NE+DEM hybrid")]
    json.dump({"sumber": "Natural Earth 10m rivers (public domain) waypoint "
                         "+ least-cost DEM terrarium z11",
               "frame": "gaillard 80km 1280x720", "polilini_px": subs},
              open(os.path.join(IKON, "seine-river-gaillard.json"), "w"))
    return g


def regional(seine):
    fr = R.Frame(0.55, 49.35, 1100)
    cx, cy = fr.p1(0.95, 49.32)
    cw = int(3840*470/1100); ch = int(cw*9/16)
    box = (int(cx-cw/2), int(cy-ch/2), int(cx+cw/2), int(cy+ch/2))
    scale = 1280/cw

    def xy(lon, lat):
        x, y = fr.p1(lon, lat)
        return (x-box[0])*scale, (y-box[1])*scale
    elev = np.load(os.path.join(BASE, "peta/dem-seine/elev-grid-5120x2880.npy"))
    e = np.asarray(Image.fromarray(elev).resize((1280, 720), Image.BILINEAR),
                   float)
    pts = [(a, b) for a, b in seine
           if -80 < xy(a, b)[0] < 1360 and -80 < xy(a, b)[1] < 800]
    old = [(0.05,49.44),(0.28,49.47),(0.48,49.42),(0.66,49.46),(0.86,49.40),
           (1.10,49.44),(1.25,49.33),(1.42,49.24),(1.55,49.20),(1.75,49.08),
           (1.95,48.98),(2.15,48.92),(2.35,48.86),(2.55,48.80)]
    # biaya excess thd dasar lembah (trace_excess): 11,6% -> <=5% >15 m.
    # Penghalusan ringan (step 2, sigma 0,5): sigma 0,8/step 4 memotong
    # kelokan naik lereng dan mengembalikan sebagian pelanggaran gate.
    path = trace_excess(e, xy, pts, snap_rad=12, px_m=367.0)
    # tanpa extend_ends: muara berakhir di pantai, hulu terpotong tepi
    subs = smooth_subs(clip_rect(path), step=2.0, sigma=0.5)
    g = [gate(e, [[xy(a, b) for a, b in old]], 25, "seine regional lama 14 titik"),
         gate(e, [[xy(a, b) for a, b in pts]], 25, "seine regional NE mentah"),
         gate(e, subs, 25, "seine regional NE+DEM hybrid")]
    json.dump({"sumber": "Natural Earth 10m rivers (public domain) waypoint "
                         "+ least-cost DEM grid regional",
               "frame": "seine regional 470km 1280x720", "polilini_px": subs},
              open(os.path.join(IKON, "seine-river-regional.json"), "w"))
    return g


if __name__ == "__main__":
    seine = seine_ne()
    print("NE Seine titik:", len(seine))
    hasil = {"metode": "dasar lembah = elevasi minimum radius 24px (1,5km) "
                       "Gaillard / 25px regional; sampel tiap 2px sepanjang "
                       "garis terlihat di frame, darat saja",
             "gaillard": gaillard(seine), "seine_regional": regional(seine)}
    json.dump(hasil, open(os.path.join(IKON, "gate-sungai-seine.json"), "w"),
              indent=1, ensure_ascii=False)
    print("gate-sungai-seine.json tertulis")
