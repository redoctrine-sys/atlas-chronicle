#!/usr/bin/env python3
"""Jalur E penahan film peta R2-R6/inset (review Opus 02.50 s4-s5, 2026-12-14).

Perbaikan vs render_r2_r6_inset.py:
- Basiani di Pasinler 39.98N 41.68E, label c.1203, tanpa pantai.
- 5 pertempuran formasi+arah pendekatan sendiri (sumber di laporan), blok
  SEJAJAR SUMBU (0/180 saja), TANPA wash wilayah, DEM terrarium z11 per
  lokasi (unduh AWS Terrain Tiles, cache peta/dem-inset/), jalan+sungai+
  penyeberangan berlabel, legenda maks 3 di y24-607, perisai leader hanya
  inset pertempuran/kepungan; regional SATU blok tanpa perisai.
- Region TAKTIS (keputusan Skipper 2026-12-14, menggantikan satu blok
  peleton regional): TANPA logo peleton/pasukan/blok di skala region;
  perisai/bendera berlogo per pihak event di wilayahnya + kota penting
  dan kota event + SEMUA area dalam frame berwarna wash (latar redup,
  event bold) + hatch vasal/sengketa + legenda keterangan (perisai/
  hatch/kota, maks 3). Blok hanya skala pertempuran/kepungan inset.
- Inset baru 80 km: tembok laut Konstantinopel (Golden Horn, 12-13 Apr
  1204) + Adrianople (14 Apr 1205). Bouvines: Prancis di timur jembatan
  Marque menghadap timur, sekutu dari tenggara (blok lama di barat sungai
  bertentangan catatan pendekatan — diperbaiki).
- Sungai inset ditelusur ulang: vektor Natural Earth 10m rivers bila ada
  (Evros/Maritsa, Garonne, Huang, Schelde); sungai kecil tanpa vektor NE
  (Marque, Orb, Louge, Saraswati, Guarrizas, Aras hulu) ditelusur
  least-cost lembah DEM terrarium antar ujungnya — garis lurus manual
  3 titik lama DICABUT. Gate sumber+panjang per sungai di gate json.
- Mask darat Thrace: selat sempit (Bosphorus/Golden Horn/Dardanelles)
  yang tertutup fill poligon NE pada frame <=700 km diukir ulang dengan
  DEM terrarium (elevasi <=0 = air), gate titik laut/darat.
- Beziers: blok hanya di darat (gate land-mask), pemimpin 22 Jul 1209 =
  Arnaud Amaury (Simon baru sesudah Carcassonne); panah R2 sama.
- R7 Selat pra-13 Apr 1204 = kanvas Bizantium (tanpa LATIN/NICAEA),
  palet wash sama (palet_peta alpha .16/.38), bukan wash pekat lama.
- Varian per tahun R2/R3/R5 (+R4/R6/R7): panah/rute/wilayah hanya tampil
  sesudah tanggal eventnya (gerbang tampil di manifest).
- R6: Karakorum dicabut (didirikan 1220); penanda Onon/Mongol; panah
  Zhongxingfu hanya varian kampanye 1209.
- R5: Great Seljuk berakhir 1194 -> poligon Cliopatria 1192-1201 yang basi
  disembunyikan sesudah 1194, diganti label geografis PERSIA.
- Label dataset disunting: GALICIA-VOLHYNIA, KIPCHAK STEPPE,
  TIBET (FRAGMENTED), PISA (Republic of Pisa, terverifikasi).
Output: peta/regional/jalur-e-20261214/ frame PNG 1280x720 + kontak + gate.
"""
import json, math, os, sys, hashlib, urllib.request
import numpy as np
from PIL import Image, ImageDraw, ImageFont
BASE = "../.."
sys.path.insert(0, os.path.join(BASE, "peta/regional"))
import render_peta_regional_uji90 as R
import palet_peta as PAL
OUT = os.path.join(BASE, "peta/regional/jalur-e-20261214")
DEM = os.path.join(BASE, "peta/dem-inset/terrarium-z11")
os.makedirs(OUT, exist_ok=True); os.makedirs(DEM, exist_ok=True)
INK, HALO, PAPER = PAL.INK, PAL.HALO, PAL.PAPER
CREAM = (246, 238, 218); GOLD = (216, 164, 52)
W, H = 1280, 720
SAFE_Y = (24, 607)   # zona aman: legenda/skala/label penting di dalam ini

def font(px, kind="serif-bold"):
    if kind in ("serif-bold", "serif", "serif-italic", "sans-bold"):
        return R.font(px, kind)
    return ImageFont.truetype(os.path.join(BASE, "peta/fonts/AlegreyaSans-Medium.ttf"), int(px))

# ---------- Cliopatria semua tahun varian ----------
YEARS = set(range(1191, 1220))
print("muat Cliopatria...")
with open(os.path.join(BASE, "peta/cliopatria.geojson")) as f:
    feats = json.load(f)["features"]
CLIO = {}
for ft in feats:
    p = ft["properties"]
    if p.get("Type") != "POLITY" or p["Name"].startswith("("):
        continue
    yrs = [y for y in YEARS if p["FromYear"] <= y <= p["ToYear"]]
    if not yrs:
        continue
    g = ft["geometry"]
    polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    polys = [[np.asarray(r, float) for r in poly] for poly in polys]
    allpts = np.vstack([poly[0] for poly in polys])
    bb = (allpts[:, 0].min(), allpts[:, 1].min(), allpts[:, 0].max(), allpts[:, 1].max())
    for y in yrs:
        CLIO.setdefault(y, []).append((p["Name"], polys, bb))
del feats
print({y: len(v) for y, v in sorted(CLIO.items())})

# ---------- DEM terrarium z11 (AWS Terrain Tiles) ----------
def dem_tile(z, x, y):
    os.makedirs(os.path.join(DEM, str(z)), exist_ok=True)
    path = os.path.join(DEM, str(z), f"{x}_{y}.png")
    if not os.path.exists(path):
        url = f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"
        data = urllib.request.urlopen(url, timeout=30).read()
        with open(path, "wb") as fh:
            fh.write(data)
    a = np.asarray(Image.open(path).convert("RGB"), np.float32)
    return (a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256) - 32768

def dem_elev(fr):
    """Elevasi (m) per piksel frame: mosaik tile terrarium z11/z10,
    sampling bilinear koordinat piksel global (tanpa seam tile)."""
    try:
        from scipy import ndimage as _ndi
        lon, lat = fr.lonlat_grid()
        z = 11 if fr.width_km <= 130 else 10; n = 2 ** z
        px = (lon + 180) / 360 * n * 256
        py = (1 - np.arcsinh(np.tan(np.radians(np.clip(lat, -85, 85)))) / math.pi) / 2 * n * 256
        tx0, tx1 = int(px.min()//256), int(px.max()//256)
        ty0, ty1 = int(py.min()//256), int(py.max()//256)
        mos = np.zeros(((ty1-ty0+1)*256, (tx1-tx0+1)*256), np.float32)
        for tx in range(tx0, tx1+1):
            for ty in range(ty0, ty1+1):
                mos[(ty-ty0)*256:(ty-ty0+1)*256,
                    (tx-tx0)*256:(tx-tx0+1)*256] = dem_tile(z, tx, ty)
        return _ndi.map_coordinates(mos, [py-ty0*256, px-tx0*256],
                                    order=1, mode="nearest").astype(np.float32)
    except Exception as e:
        print("DEM gagal:", e)
        return None

def hillshade(elev, land, strength=0.16):
    e = np.where(land, elev, np.nanmedian(elev[land]) if land.any() else 0)
    gy, gx = np.gradient(e.astype(np.float32))
    shade = np.clip(-(gx * 0.7 + gy * 0.7) / (np.std(gx[land]) + np.std(gy[land]) + 1e-6), -1.5, 1.5)
    return np.where(land, shade * strength, 0).astype(np.float32)

_sr = None
# ---------- sungai: NE 10m rivers + telusur lembah DEM ----------
import struct as _struct, zipfile as _zipfile, heapq as _heapq
def _load_ne_rivers():
    z = _zipfile.ZipFile(os.path.join(BASE, "peta/regional/ne_10m_rivers_lake_centerlines.zip"))
    data = z.read("ne_10m_rivers_lake_centerlines.shp")
    dbf = z.read("ne_10m_rivers_lake_centerlines.dbf")
    nrec = _struct.unpack("<I", dbf[4:8])[0]
    hlen = _struct.unpack("<H", dbf[8:10])[0]
    rlen = _struct.unpack("<H", dbf[10:12])[0]
    fields, off = [], 32
    while dbf[off] != 0x0d:
        fields.append((dbf[off:off+11].split(b"\0")[0].decode(), dbf[off+16]))
        off += 32
    def rec_name(i):
        r = dbf[hlen+i*rlen:hlen+(i+1)*rlen]; o = 1
        for name, ln in fields:
            v = r[o:o+ln].decode("utf-8", "ignore").strip("\x00 ").strip()
            if name == "name":
                return v
            o += ln
        return ""
    rivers, off, i = [], 100, 0
    while off < len(data):
        rec_len = _struct.unpack(">i", data[off+4:off+8])[0]*2
        c = data[off+8:off+8+rec_len]
        if _struct.unpack("<i", c[0:4])[0] == 3:
            nparts, npoints = _struct.unpack("<ii", c[36:44])
            parts = _struct.unpack("<%di" % nparts, c[44:44+4*nparts])
            pts = np.frombuffer(c[44+4*nparts:44+4*nparts+16*npoints],
                                dtype="<f8").reshape(-1, 2)
            bounds = list(parts) + [npoints]
            lines = [pts[a:b].copy() for a, b in zip(bounds[:-1], bounds[1:])
                     if b - a >= 2]
            if lines:
                rivers.append((rec_name(i), lines))
        off += 8 + rec_len; i += 1
    return rivers
NE_RIVERS = _load_ne_rivers()
print("NE rivers:", len(NE_RIVERS))

def ne_river_lines(bbox, names=None):
    """Polilini NE yang memotong bbox frame: [(nama, [(lon,lat)...])]."""
    out = []
    for name, lines in NE_RIVERS:
        if names and name not in names:
            continue
        for pts in lines:
            if (pts[:,0].max() < bbox[0] or pts[:,0].min() > bbox[2] or
                    pts[:,1].max() < bbox[1] or pts[:,1].min() > bbox[3]):
                continue
            sel = pts[(pts[:,0] >= bbox[0]-0.3) & (pts[:,0] <= bbox[2]+0.3) &
                      (pts[:,1] >= bbox[1]-0.3) & (pts[:,1] <= bbox[3]+0.3)]
            if len(sel) >= 2:
                out.append((name, [(float(x), float(y)) for x, y in sel]))
    return out

def dem_valley_path(fr, elev, start_ll, end_ll):
    """Telusur ulang sungai kecil: least-cost lembah DEM (Dijkstra grid
    kasar 4px, biaya elevasi+lereng) antar ujung, dihaluskan. Bukan garis
    lurus manual; gate melaporkan sumber DEM + panjang."""
    step = 4
    gh, gw = elev.shape[0]//step, elev.shape[1]//step
    e = elev[:gh*step, :gw*step].reshape(gh, step, gw, step).mean(axis=(1, 3))
    e = np.clip(e, 0, None)
    def cell(ll):
        x, y = fr.p1(*ll)
        return (min(max(int(y//step), 0), gh-1), min(max(int(x//step), 0), gw-1))
    start, goal = cell(start_ll), cell(end_ll)
    cost = np.full((gh, gw), np.inf); prev = {}
    cost[start] = 0; pq = [(0.0, start)]
    emin, emax = float(np.percentile(e, 2)), float(np.percentile(e, 98))
    while pq:
        c, (y, x) = _heapq.heappop(pq)
        if c > cost[y, x]:
            continue
        if (y, x) == goal:
            break
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx == dy == 0:
                    continue
                ny, nx = y+dy, x+dx
                if not (0 <= ny < gh and 0 <= nx < gw):
                    continue
                # biaya: utamakan dasar lembah (elevasi rendah) + lereng
                w = (1.0 + 14.0*max(0.0, (e[ny, nx]-emin))/max(1.0, emax-emin)
                     + 0.35*abs(float(e[ny, nx]-e[y, x]))) * math.hypot(dx, dy)
                if c + w < cost[ny, nx]:
                    cost[ny, nx] = c + w; prev[(ny, nx)] = (y, x)
                    _heapq.heappush(pq, (c+w, (ny, nx)))
    if goal not in prev and goal != start:
        return [start_ll, end_ll], "DEM-gagal-garis-ujung"
    path, cur = [goal], goal
    while cur != start:
        cur = prev[cur]; path.append(cur)
    path = path[::-1]
    pts = []
    for y, x in path:
        px, py = (x+0.5)*step, (y+0.5)*step
        pts.append((fr.lon_at_x(px), fr.lat_at_y(py)))
    pts = [start_ll] + pts[1:-1] + [end_ll]
    # haluskan ringan (rata-rata bergerak 5) tanpa memotong meander besar
    if len(pts) > 8:
        arr = np.array(pts, float)
        ker = np.ones(5)/5
        sm = np.column_stack([np.convolve(np.pad(arr[:,0], 2, mode="edge"), ker, "valid"),
                              np.convolve(np.pad(arr[:,1], 2, mode="edge"), ker, "valid")])
        sm[0], sm[-1] = arr[0], arr[-1]
        pts = [(float(x), float(y)) for x, y in sm]
    return pts, "DEM-terrarium-lembah"

def relief_sr(fr, land):
    global _sr
    if _sr is None:
        Image.MAX_IMAGE_PIXELS = None
        im = Image.open(os.path.join(BASE, "peta/SR_50M/SR_50M.tif")).convert("L")
        im = im.resize((im.width // 3, im.height // 3), Image.BOX)
        _sr = np.asarray(im, np.float32)
    sr = _sr; sh, sw = sr.shape
    lon, lat = fr.lonlat_grid()
    col = np.clip((lon + 180) / 360 * sw - 0.5, 0, sw - 1)
    row = np.clip((90 - lat) / 180 * sh - 0.5, 0, sh - 1)
    c0, r0 = np.floor(col).astype(int), np.floor(row).astype(int)
    c1, r1 = np.minimum(c0 + 1, sw - 1), np.minimum(r0 + 1, sh - 1)
    fc, frc = col - c0, row - r0
    v = ((sr[r0, c0] * (1 - fc) + sr[r0, c1] * fc) * (1 - frc) +
         (sr[r1, c0] * (1 - fc) + sr[r1, c1] * fc) * frc).astype(np.float32)
    if land.sum() < 100:
        return np.zeros_like(v)
    S = np.clip((v - np.median(v[land])) / (np.std(v[land]) + 1e-6), -2.5, 2.5)
    return np.where(land, S * 0.07, 0).astype(np.float32)

PALETTE = [(150,90,60),(90,130,90),(70,100,150),(160,120,50),(130,70,110),
           (60,130,130),(170,80,70),(110,110,60),(80,80,140),(190,140,80),
           (100,150,110),(150,60,90)]
def polity_color(name, event_colors):
    if name in event_colors:
        return event_colors[name]
    h = int(hashlib.md5(name.encode()).hexdigest()[:6], 16)
    return PALETTE[h % len(PALETTE)]

# label tampil disunting (butir 8-9); None = sembunyikan poligon+label
SHORT = {"Holy Roman Empire": "HRE", "Byzantine Empire": "BYZANTINE EMPIRE",
         "Kingdom of France": "FRANCE", "Angevin Empire": "ANGEVIN",
         "Republic of Venice": "VENICE", "Ayyubid Sultanate": "AYYUBID",
         "Almohad Caliphate": "ALMOHAD", "Crown of Aragon": "ARAGON",
         "County of Toulouse": "TOULOUSE", "Kingdom of Georgia": "GEORGIA",
         "Sultanate of Rum": "RUM", "Ghurid Dynasty": "GHURID",
         "Khwarezmid Empire": "KHWAREZM", "Khwarezmid Dynasty": "KHWAREZM",
         "Great Jin": "JIN", "Southern Song": "SONG", "Western Xia": "XIA",
         "Mongol Empire": "MONGOLS", "Second Bulgarian Empire": "BULGARIA",
         "Kingdom of Hungary": "HUNGARY", "Kingdom of Jerusalem": "JERUSALEM",
         "Abbasid Caliphate": "ABBASID", "Kingdom of Castile": "CASTILE",
         "Kingdom of Leon": "LEON", "Kingdom of Navarre": "NAVARRE",
         "Kingdom of Portugal": "PORTUGAL", "Papal States": "PAPAL STATES",
         "Qara Khitai": "QARA KHITAI", "Kara-Khitans": "QARA KHITAI",
         "Zengid Dynasty": "ZENGID", "Kingdom of Croatia": "CROATIA",
         "Kingdom of Serbia": "SERBIA", "Despotate of Epirus": "EPIRUS",
         "Latin Empire": "LATIN EMPIRE", "Nicaean Empire": "NICAEA",
         "Empire of Trebizond": "TREBIZOND", "Goryeo": "GORYEO",
         "Khmer Empire": "KHMER", "Champa": "CHAMPA", "Pagan Kingdom": "PAGAN",
         "Halych-Volhynia occupation": "GALICIA-VOLHYNIA",
         "Principality of Galicia-Volhynia": None,   # duplikat poligon occupation
         "Kimek-Kipchak confederation": "KIPCHAK STEPPE",
         "Tibetans": "TIBET (FRAGMENTED)",
         "Republic of Pisa": "PISA",
         "Great Seljuk Empire": None,  # berakhir 1194; poligon dataset basi
         "Chauhan Dynasty": "CHAUHAN"}
def short_name(n):
    if n in SHORT:
        return SHORT[n]
    s = n
    for pre in ("Giudicato of ", "Kingdom of ", "County of ", "Duchy of ", "Empire of ",
                "Sultanate of ", "Republic of ", "Principality of "):
        if s.startswith(pre):
            s = s[len(pre):]
    return s.upper()


def fast_mask_polys(fr, polys):
    im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im)
    for poly in polys:
        pts = fr.proj(poly[0][:,0], poly[0][:,1])
        if len(pts) >= 3:
            d.polygon(pts.ravel().tolist(), fill=255)
        for hole in poly[1:]:
            hp = fr.proj(hole[:,0], hole[:,1])
            if len(hp) >= 3:
                d.polygon(hp.ravel().tolist(), fill=0)
    return np.asarray(im) > 0

def fast_land_mask(fr, bbox):
    im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im)
    for ring in R.LAND_RINGS:
        if (ring[:,0].max() < bbox[0] or ring[:,0].min() > bbox[2] or
                ring[:,1].max() < bbox[1] or ring[:,1].min() > bbox[3]):
            continue
        pts = fr.proj(ring[:,0], ring[:,1])
        if len(pts) >= 3:
            d.polygon(pts.ravel().tolist(), fill=255)
    return np.asarray(im) > 0

def thin_np(pts, min_dist=1.6):
    if len(pts) < 3:
        return pts
    d = np.hypot(np.diff(pts[:,0]), np.diff(pts[:,1]))
    keep = np.concatenate([[True], np.cumsum(d) % min_dist < np.concatenate([d[:1], d[:-1]])])
    # sederhanakan: ambil titik tiap akumulasi >= min_dist
    idx, acc = [0], 0.0
    for i, dd in enumerate(d, 1):
        acc += dd
        if acc >= min_dist:
            idx.append(i); acc = 0.0
    if idx[-1] != len(pts)-1:
        idx.append(len(pts)-1)
    return pts[idx]

def render_base(clon, clat, width_km, year, event_colors, hatch_names, mode, suppress=()):
    """mode region: wash palet .16/.38. battle/siege: TANPA wash, DEM lokasi."""
    R.W, R.H = W, H
    fr = R.Frame(clon, clat, width_km)
    bbox = R.frame_bbox(fr, pad_deg=1.0)
    land = fast_land_mask(fr, bbox)
    # Mask darat Thrace/selat sempit: fill poligon NE menutup Bosphorus/
    # Golden Horn/Dardanelles pada frame kecil; ukir ulang air dari DEM
    # terrarium (elevasi <= -1 m = air) untuk frame <=700 km.
    if width_km <= 700:
        _elev = dem_elev(fr)
        if _elev is not None:
            # terrarium: laut = 0 m; di Selat (Thrace/Konstantinopel)
            # ambang 0,5 m membuka Bosphorus/Golden Horn/Marmara
            _thr = 0.5 if (24 < clon < 31 and 39.5 < clat < 42.5) else -1.0
            land = land & (_elev > _thr)
    arr = np.empty((H, W, 3), np.float32); arr[:] = PAPER
    arr[land] = np.asarray(PAL.LAND_WASH, np.float32) * 0.85 + np.asarray(PAPER, np.float32) * 0.15  # wash hijau v4, bukan beige
    masks = {}
    for name, polys, bb in CLIO.get(year, []):
        if SHORT.get(name, "x") is None or name in suppress:
            continue
        if name == "Ghurid Dynasty" and year >= 1206:
            continue  # runtuh 1206; poligon dataset 1206-1209 basi
        if bb[2] < bbox[0] or bb[0] > bbox[2] or bb[3] < bbox[1] or bb[1] > bbox[3]:
            continue
        m = fast_mask_polys(fr, polys) & land
        if m.sum() < 30:
            continue
        masks[name] = m
    dem_used = None
    if mode == "region":
        for name, m in sorted(masks.items(), key=lambda kv: -kv[1].sum()):
            col = np.asarray(polity_color(name, event_colors), np.float32)
            a = PAL.WASH_ALPHA_EVENT if name in event_colors else PAL.WASH_ALPHA_LATAR
            if name in hatch_names:
                a = min(a, 0.20)
            arr[m] = arr[m] * (1 - a) + col * a
        yy, xx = np.mgrid[0:H, 0:W]
        diag = ((xx + yy) % 14) < 3
        for name in hatch_names:
            if name in masks:
                m = masks[name] & diag
                col = np.asarray(polity_color(name, event_colors), np.float32)
                arr[m] = arr[m] * 0.45 + col * 0.55
        arr = arr * (1 + relief_sr(fr, land))[..., None]
        arr = PAL.paper_grade(arr)  # wash alpha sudah redup; grade_wash ganda bikin abu-beige
    else:
        elev = dem_elev(fr)
        if elev is not None:
            dem_used = "terrarium-z11/z10"
            arr = arr * (1 + hillshade(elev, land, 0.20))[..., None]
            # tint ketinggian lembut (tanpa wash wilayah)
            e = np.where(land, elev, 0)
            t = np.clip((e - np.percentile(e[land], 20)) /
                        (np.percentile(e[land], 95) - np.percentile(e[land], 20) + 1e-6), 0, 1)
            mount = np.asarray(PAL.MOUNT_COL, np.float32)
            arr = arr * (1 - 0.18 * t[..., None] * land[..., None]) + mount * (0.18 * t[..., None] * land[..., None])
        else:
            dem_used = "SR_50M-cadangan"
            arr = arr * (1 + relief_sr(fr, land) * 2)[..., None]
        arr = PAL.paper_grade(arr)
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    # border: regional tipis penuh; pertempuran putus-putus (tanpa wash)
    for name, polys, bb in CLIO.get(year, []):
        if name not in masks:
            continue
        for poly in polys:
            pts = thin_np(fr.proj(poly[0][:, 0], poly[0][:, 1]), 1.6)
            if len(pts) < 3:
                continue
            if mode == "region":
                d.line([tuple(p) for p in pts] + [tuple(pts[0])],
                       fill=PAL.BORDER + (110,), width=1, joint="curve")
            else:
                for i in range(0, len(pts) - 1, 2):
                    d.line([tuple(pts[i]), tuple(pts[i + 1])],
                           fill=PAL.BORDER + (150,), width=1)
    for ring in R.LAND_RINGS:
        if (ring[:,0].max() < bbox[0] or ring[:,0].min() > bbox[2] or
                ring[:,1].max() < bbox[1] or ring[:,1].min() > bbox[3]):
            continue
        pts = thin_np(fr.proj(ring[:, 0], ring[:, 1]), 1.6)
        if len(pts) >= 3:
            d.line([tuple(p) for p in pts] + [tuple(pts[0])],
                   fill=R.COAST + (215,), width=2, joint="curve")
    return img, fr, land, masks, dem_used

# ---------- simbol ----------
def glyph_disc(d, x, y, kind, s, col):
    c = CREAM + (255,); w = max(2, round(4 * s))
    if kind == "kastel":
        for dx in (-15, 8):
            d.rectangle([x+dx*s, y-10*s, x+(dx+7)*s, y+14*s], fill=c)
            for mx in (0, 4):
                d.rectangle([x+(dx+mx)*s, y-15*s, x+(dx+mx+3)*s, y-10*s], fill=c)
        d.rectangle([x-8*s, y-2*s, x+8*s, y+14*s], fill=c)
        for mx in (-8, -3, 2):
            d.rectangle([x+mx*s, y-7*s, x+(mx+3)*s, y-2*s], fill=c)
        d.rectangle([x-3.5*s, y+4*s, x+3.5*s, y+14*s], fill=col + (255,))
    elif kind == "jangkar":
        d.ellipse([x-5*s, y-16*s, x+5*s, y-6*s], outline=c, width=w)
        d.line([x, y-6*s, x, y+14*s], fill=c, width=w)
        d.line([x-11*s, y-1*s, x+11*s, y-1*s], fill=c, width=w)
        d.arc([x-14*s, y-3*s, x+14*s, y+18*s], 20, 160, fill=c, width=w)
    elif kind == "bintang":
        pts = []
        for k in range(10):
            r = (15 if k % 2 == 0 else 6.5) * s
            a = -math.pi/2 + k*math.pi/5
            pts.append((x + r*math.cos(a), y + r*math.sin(a)))
        d.polygon(pts, fill=(245, 190, 50, 255), outline=(60, 40, 20, 255))
    elif kind == "kapal":
        c = col + (255,)
        d.polygon([(x-11*s,y-15*s),(x+13*s,y-15*s),(x+11*s,y+1*s),(x-9*s,y+1*s)], fill=c)
        d.line([x+1*s,y-18*s,x+1*s,y+8*s], fill=c, width=max(2,round(3*s)))
        d.polygon([(x+1*s,y-18*s),(x+10*s,y-16*s),(x+1*s,y-14*s)], fill=GOLD+(255,))
        d.polygon([(x-18*s,y+5*s),(x+18*s,y+5*s),(x+12*s,y+14*s),(x-12*s,y+14*s)], fill=c)
    else:
        d.rectangle([x-9*s, y-8*s, x+9*s, y+14*s], fill=c)
        for mx in (-9, -3, 3):
            d.rectangle([x+mx*s, y-14*s, x+(mx+4)*s, y-8*s], fill=c)
        d.rectangle([x-3*s, y+4*s, x+3*s, y+14*s], fill=col + (255,))

def city_disc(d, x, y, col, kind, scale=1.0, ring=False):
    if ring:
        r = 36 * scale
        d.ellipse([x-r, y-r, x+r, y+r], outline=INK + (255,), width=7)
        d.ellipse([x-r, y-r, x+r, y+r], outline=(250, 244, 224, 255), width=4)
    rr = 22 * scale
    d.ellipse([x-rr-2, y-rr-2, x+rr+2, y+rr+2], fill=HALO + (255,))
    _fill = PAPER if kind == "kapal" else col
    d.ellipse([x-rr, y-rr, x+rr, y+rr], fill=_fill + (255,), outline=INK + (255,), width=3)
    glyph_disc(d, x, y, kind, scale, col)
    return (x-rr-4, y-rr-4, x+rr+4, y+rr+4)

def _bez(p0, p1, p2, p3, n=40):
    t = np.linspace(0, 1, n)[:, None]
    p = (1-t)**3*np.array(p0) + 3*(1-t)**2*t*np.array(p1) + 3*(1-t)*t**2*np.array(p2) + t**3*np.array(p3)
    return [tuple(v) for v in p]
def shield_path(cx, top, w, h):
    hw = w / 2; pts = []
    pts += _bez((cx-hw, top+0.10*h), (cx-hw*0.55, top-0.02*h), (cx+hw*0.55, top-0.02*h), (cx+hw, top+0.10*h))
    pts += _bez((cx+hw, top+0.10*h), (cx+hw*1.02, top+0.48*h), (cx+hw*0.62, top+0.82*h), (cx, top+h))
    pts += _bez((cx, top+h), (cx-hw*0.62, top+0.82*h), (cx-hw*1.02, top+0.48*h), (cx-hw, top+0.10*h))
    return pts
def draw_head(img, cx, top, name, fill, emblem="star", plate_side=1, scale=1.0):
    """Perisai opsi C datar + pelat nama menempel, dirender sebagai sprite
    lokal supersample 3x lalu ditempel (gaya sama, jauh lebih cepat)."""
    S = 3
    f = ImageFont.truetype(os.path.join(BASE, "peta/fonts/AlegreyaSans-Bold.ttf"),
                           int(19*scale*S))
    probe = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    tw = probe.textlength(name, font=f)
    pw, ph = int(tw + 24*S), int(32*scale*S)
    w, h = 46*scale*S, 58*scale*S
    Wspr = int(w + pw - 4*S + 4*S); Hspr = int(h + 4*S)
    spr = Image.new("RGBA", (Wspr, Hspr), (0, 0, 0, 0))
    d = ImageDraw.Draw(spr, "RGBA")
    scx = (2*S + w/2) if plate_side > 0 else (Wspr - 2*S - w/2)
    stop = 2*S
    pts = shield_path(scx, stop, w, h)
    d.polygon(pts, fill=fill + (255,))
    d.line(pts + [pts[0]], fill=INK + (255,), width=2*S, joint="curve")
    inner = shield_path(scx, stop+5*S, w-10*S, h-11*S)
    d.line(inner + [inner[0]], fill=CREAM + (220,), width=S, joint="curve")
    ex, ey, s_ = scx, stop + h*0.42, 11*scale*S
    if emblem == "fleur":
        for dx, dy, rx, ry in [(0,-0.55,0.34,0.62),(-0.62,0.05,0.30,0.52),(0.62,0.05,0.30,0.52)]:
            d.ellipse([ex+(dx-rx)*s_, ey+(dy-ry)*s_, ex+(dx+rx)*s_, ey+(dy+ry)*s_],
                      fill=GOLD+(255,), outline=INK+(255,))
        d.rectangle([ex-0.78*s_, ey+0.52*s_, ex+0.78*s_, ey+0.78*s_],
                    fill=GOLD+(255,), outline=INK+(255,))
    elif emblem == "lion":
        for dy in (-0.55, 0.0, 0.55):
            d.ellipse([ex-1.0*s_, ey+(dy-0.28)*s_, ex+0.45*s_, ey+(dy+0.28)*s_],
                      fill=GOLD+(255,), outline=INK+(255,))
            d.ellipse([ex+0.35*s_, ey+(dy-0.36)*s_, ex+1.05*s_, ey+(dy+0.2)*s_],
                      fill=GOLD+(255,), outline=INK+(255,))
    elif emblem == "crescent":
        d.ellipse([ex-s_, ey-s_, ex+s_, ey+s_], fill=GOLD+(255,))
        d.ellipse([ex-0.35*s_, ey-0.95*s_, ex+1.25*s_, ey+0.95*s_], fill=fill+(255,))
    elif emblem == "cross":
        d.rectangle([ex-0.28*s_, ey-1.0*s_, ex+0.28*s_, ey+1.0*s_], fill=CREAM+(255,))
        d.rectangle([ex-0.85*s_, ey-0.45*s_, ex+0.85*s_, ey+0.1*s_], fill=CREAM+(255,))
    else:
        pp = []
        for k in range(10):
            r = (1.15 if k % 2 == 0 else 0.5) * s_
            a = -math.pi/2 + k*math.pi/5
            pp.append((ex + r*math.cos(a), ey + r*math.sin(a)))
        d.polygon(pp, fill=GOLD+(255,), outline=INK+(255,))
    px = scx + w/2 - 4*S if plate_side > 0 else scx - w/2 + 4*S - pw
    py = stop + 8*S
    d.rounded_rectangle([px, py, px+pw, py+ph], 5*S,
                        fill=CREAM+(255,), outline=INK+(255,), width=2*S)
    d.text((px+pw/2, py+ph/2), name, font=f, fill=INK+(255,), anchor="mm")
    spr = spr.resize((Wspr//S, Hspr//S), Image.LANCZOS)
    x0 = int(cx - scx/S); y0 = int(top - stop/S)
    img.alpha_composite(spr, (x0, y0))
    box = (x0, y0, x0 + spr.width, y0 + spr.height)
    return img, box

# ---------- panah regional ----------
def arrow(img, ctrl_px, col):
    P = [np.asarray(p, float) for p in ctrl_px]
    def knot(a, b): return max(1e-6, math.sqrt(np.hypot(*(b-a))))
    pts = []
    ext = [P[0] + (P[0]-P[1])] + P + [P[-1] + (P[-1]-P[-2])]
    for i in range(1, len(ext)-2):
        p0, p1, p2, p3 = ext[i-1], ext[i], ext[i+1], ext[i+2]
        t0, t1 = 0, knot(p0, p1); t2 = t1 + knot(p1, p2); t3 = t2 + knot(p2, p3)
        for t in np.linspace(t1, t2, 60, endpoint=False):
            A1 = (t1-t)/(t1-t0)*p0 + (t-t0)/(t1-t0)*p1
            A2 = (t2-t)/(t2-t1)*p1 + (t-t1)/(t2-t1)*p2
            A3 = (t3-t)/(t3-t2)*p2 + (t-t2)/(t3-t2)*p3
            B1 = (t2-t)/(t2-t0)*A1 + (t-t0)/(t2-t0)*A2
            B2 = (t3-t)/(t3-t1)*A2 + (t-t1)/(t3-t1)*A3
            pts.append((t2-t)/(t2-t1)*B1 + (t-t1)/(t2-t1)*B2)
    pts.append(P[-1]); pts = np.asarray(pts)
    seg = np.hypot(np.diff(pts[:,0]), np.diff(pts[:,1]))
    cum = np.concatenate([[0], np.cumsum(seg)]); total = cum[-1]
    ss = np.arange(0, total, 2.0)
    rp = np.column_stack([np.interp(ss, cum, pts[:,0]), np.interp(ss, cum, pts[:,1])])
    if len(rp) < 3: rp = pts
    if len(rp) > 12:
        from scipy import ndimage as _ndi
        _sm = np.stack([_ndi.gaussian_filter1d(rp[:,0], 8, mode="nearest"),
                        _ndi.gaussian_filter1d(rp[:,1], 8, mode="nearest")], axis=1)
        _sm[0], _sm[-1] = rp[0], rp[-1]; rp = _sm
    tang = np.gradient(rp, axis=0); tang /= np.maximum(np.hypot(tang[:,0], tang[:,1]), 1e-9)[:, None]
    turns = np.arccos(np.clip(np.sum(tang[:-1]*tang[1:], axis=1), -1, 1))
    max_turn = float(np.degrees(turns.max())) if len(turns) else 0.0
    ux, uy = tang[-1]
    head_base_i = max(0, len(rp) - 18)
    shaft = rp[:head_base_i+1]
    S = 3
    ov = Image.new("RGBA", (img.width*S, img.height*S), (0,0,0,0))
    d = ImageDraw.Draw(ov, "RGBA")
    def ribbon(points, wa, wb):
        t = np.gradient(points, axis=0); t /= np.maximum(np.hypot(t[:,0],t[:,1]),1e-9)[:,None]
        n = np.column_stack([-t[:,1], t[:,0]])
        wdt = np.linspace(wa, wb, len(points))[:, None] / 2
        left = (points + n*wdt) * S; right = (points - n*wdt) * S
        return [tuple(p) for p in left] + [tuple(p) for p in right[::-1]]
    for extra, fill in ((3.2, HALO+(235,)), (1.6, INK+(255,)), (0, col+(255,))):
        d.polygon(ribbon(shaft, 5+extra, 8+extra), fill=fill)
    tip = rp[-1]; base_c = tip - np.array([ux, uy]) * 34
    perp = np.array([-uy, ux]); notch = tip - np.array([ux, uy]) * 26
    head = [tuple(tip*S), tuple((base_c + perp*14)*S), tuple(notch*S),
            tuple((base_c - perp*14)*S)]
    d.polygon(head, fill=col+(255,), outline=INK+(255,), width=2*S)
    img.alpha_composite(ov.resize(img.size, Image.LANCZOS))
    return {"panjang_px": round(float(total),1), "belok_maks_deg": round(max_turn,2), "_pts": rp}

# ---------- blok SEJAJAR SUMBU saja (facing: E/W/N/S) ----------
def troop_block(d, cx, cy, facing, col, cols=4, rows=3, sq=13, gap=4):
    assert facing in ("E", "W", "N", "S"), facing
    # cols = kedalaman searah hadap, rows = lebar garis depan
    if facing in ("E", "W"):
        depth = cols*sq + (cols-1)*gap; width = rows*sq + (rows-1)*gap
        for i in range(cols):
            for j in range(rows):
                x = cx - depth/2 + i*(sq+gap); y = cy - width/2 + j*(sq+gap)
                d.rectangle([x, y, x+sq, y+sq], fill=col+(255,), outline=INK+(255,))
        fx = cx + depth/2 + 3 if facing == "E" else cx - depth/2 - 3
        d.line([fx, cy-width/2, fx, cy+width/2], fill=CREAM+(255,), width=4)
        return (cx-depth/2-6, cy-width/2-6, cx+depth/2+6, cy+width/2+6)
    else:
        width = rows*sq + (rows-1)*gap; depth = cols*sq + (cols-1)*gap
        for i in range(cols):
            for j in range(rows):
                x = cx - width/2 + j*(sq+gap); y = cy - depth/2 + i*(sq+gap)
                d.rectangle([x, y, x+sq, y+sq], fill=col+(255,), outline=INK+(255,))
        fy = cy - depth/2 - 3 if facing == "N" else cy + depth/2 + 3
        d.line([cx-width/2, fy, cx+width/2, fy], fill=CREAM+(255,), width=4)
        return (cx-width/2-6, cy-depth/2-6, cx+width/2+6, cy+depth/2+6)

def battle_x(d, x, y, r=17):
    d.line([x-r, y-r, x+r, y+r], fill=(225,45,45,255), width=8)
    d.line([x-r, y+r, x+r, y-r], fill=(225,45,45,255), width=8)
    return (x-r-4, y-r-4, x+r+4, y+r+4)

def overlap(a, b, pad=4):
    return not (a[2]+pad < b[0] or b[2]+pad < a[0] or a[3]+pad < b[1] or b[3]+pad < a[1])

def spaced(d, cx, cy, s, size, spacing, alpha=255):
    f = font(size); widths = [d.textlength(c, font=f) for c in s]
    total = sum(widths) + spacing*(len(s)-1); x = cx - total/2
    for c, wch in zip(s, widths):
        d.text((x, cy), c, font=f, fill=INK+(alpha,), anchor="lm",
               stroke_width=3, stroke_fill=HALO+(min(235, alpha),))
        x += wch + spacing
    return (cx-total/2, cy-size*0.62, cx+total/2, cy+size*0.62)

def labels(img, fr, masks, event_colors, placed, max_n=14, only_event=False, skip=()):
    d = ImageDraw.Draw(img, "RGBA")
    items = []
    for name, m in masks.items():
        if name in skip:
            continue
        if only_event and name not in event_colors:
            continue
        ys, xs = np.nonzero(m)
        if len(xs) < 500: continue
        items.append((0 if name in event_colors else 1, -len(xs), name, xs, ys))
    items.sort(key=lambda t: (t[0], t[1]))
    drawn = []
    for _pri, _neg, name, xs, ys in items:
        if len(drawn) >= max_n: break
        s = short_name(name)
        if not s: continue
        cand = [(xs.mean(), ys.mean())]
        for q in (0.5, 0.35, 0.65, 0.25, 0.75):
            cand.append((np.quantile(xs, q), np.quantile(ys, q)))
        m = masks[name]; done = False
        for size in ((30, 24, 19) if name in event_colors else (24, 19, 16)):
            if done: break
            spacing = 5 if size >= 24 else 3
            f = font(size)
            widths = [d.textlength(c, font=f) for c in s]
            total = sum(widths) + spacing*(len(s)-1)
            if total > img.width*0.6: continue
            for cx, cy in cand:
                ix, iy = int(cx), int(cy)
                if not (0 <= ix < img.width and 0 <= iy < img.height and m[iy, ix]):
                    j = np.argmin((xs-cx)**2 + (ys-cy)**2); cx, cy = xs[j], ys[j]
                box = (cx-total/2, cy-size*0.62, cx+total/2, cy+size*0.62)
                if box[0] < 16 or box[2] > img.width-16 or box[1] < SAFE_Y[0] or box[3] > SAFE_Y[1]:
                    continue
                if any(overlap(box, b, 6) for b in placed): continue
                alpha = 255 if name in event_colors else 175
                placed.append(spaced(d, cx, cy, s, size, spacing, alpha))
                drawn.append(s); done = True; break
    return drawn

def chrome(img, date_text, family, strip_col, scale_km, width_km, legend_rows):
    """Tanggal kanan atas; legenda+skala di y<=607 (di atas band subtitle)."""
    d = ImageDraw.Draw(img, "RGBA"); boxes = []
    f1, f2 = font(38), font(17, "sans-bold")
    tw = max(d.textlength(date_text, font=f1), d.textlength(family, font=f2)) + 28
    x0 = W - tw - 18
    d.rounded_rectangle([x0, 24, W-18, 102], 8, fill=CREAM+(235,), outline=INK+(255,), width=2)
    d.rectangle([x0, 94, W-18, 102], fill=strip_col+(255,))
    d.text((W-32, 48), date_text, font=f1, fill=INK+(255,), anchor="rm")
    d.text((W-32, 78), family, font=f2, fill=INK+(255,), anchor="rm")
    boxes.append((x0, 24, W-18, 102))
    # skala kanan, dasar di y=600
    px = scale_km / width_km * W; x, y = W - px - 30, 590
    d.rectangle([x, y, x+px/2, y+10], fill=INK+(230,))
    d.rectangle([x+px/2, y, x+px, y+10], fill=HALO+(230,), outline=INK+(230,))
    d.rectangle([x, y, x+px, y+10], outline=INK+(230,))
    for lab, xx in (("0", x), (str(scale_km//2), x+px/2), (f"{scale_km} km", x+px)):
        d.text((xx, y-8), lab, font=font(15, "sans-bold"), fill=INK+(255,), anchor="ms",
               stroke_width=3, stroke_fill=HALO+(240,))
    boxes.append((x-16, y-28, x+px+16, y+14))
    if legend_rows:
        assert len(legend_rows) <= 3
        f = font(16, "sans-bold"); lh = 30
        lw = max(d.textlength(r[1], font=f) for r in legend_rows) + 74
        x0 = 18; y1 = 600; y0 = y1 - lh*len(legend_rows) - 14
        d.rounded_rectangle([x0, y0, x0+lw, y1], 8, fill=CREAM+(235,), outline=INK+(255,), width=2)
        for i, (kind, txt, col) in enumerate(legend_rows[:3]):
            cy = y0 + 22 + i*lh
            if kind == "x":
                battle_x(d, x0+26, cy, 10)
            elif kind == "shield":
                cx_, cy_ = x0+26, cy
                d.polygon([(cx_-13, cy_-13), (cx_+13, cy_-13), (cx_+13, cy_+2),
                           (cx_, cy_+15), (cx_-13, cy_+2)],
                          fill=col+(255,), outline=INK+(255,))
                d.ellipse([cx_-4, cy_-9, cx_+4, cy_+3],
                          fill=GOLD+(255,), outline=INK+(255,))
            elif kind == "wash":
                d.rectangle([x0+10, cy-10, x0+42, cy+10],
                            fill=col+(160,), outline=INK+(255,))
                for k in range(3):
                    d.line([x0+14+k*10, cy+9, x0+22+k*10, cy-9],
                           fill=col+(255,), width=2)
            elif kind == "hatch":
                for k in range(4):
                    d.line([x0+12+k*8, cy+9, x0+20+k*8, cy-9], fill=col+(255,), width=3)
            elif kind == "block":
                for r_ in range(2):
                    for c_ in range(3):
                        d.rectangle([x0+12+c_*13, cy-11+r_*13, x0+23+c_*13, cy+r_*13],
                                    fill=col+(255,), outline=INK+(255,))
            elif kind == "road":
                d.line([x0+10, cy, x0+42, cy], fill=(120, 90, 60, 255), width=5)
                d.line([x0+10, cy, x0+42, cy], fill=CREAM+(255,), width=2)
            elif kind == "river":
                d.line([x0+10, cy+4, x0+22, cy-4, x0+34, cy+4, x0+44, cy-2],
                       fill=(70, 110, 160, 255), width=4)
            else:
                city_disc(d, x0+26, cy, col, kind, scale=0.55)
            d.text((x0+58, cy), txt, font=f, fill=INK+(255,), anchor="lm")
        boxes.append((x0, y0, x0+lw, y1))
    d.rectangle([6, 6, W-7, H-7], outline=INK+(200,), width=2)
    return boxes

NE_RIVER_BY_LABEL = {"Maritsa R.": ["Evros"], "Garonne R.": ["Garonne"],
                     "Yellow River": ["Huang"], "Aras R.": ["Firat", "Murat"]}
def draw_lines(img, fr, lines, placed, elev=None):
    """lines: (kind road|river|wall, [(lon,lat)...], label, label_lonlat).
    Sungai: vektor NE 10m bila tersedia, selain itu telusur lembah DEM
    antar ujung (garis lurus manual lama dicabut). Return (draw, gate)."""
    d = ImageDraw.Draw(img, "RGBA")
    gate_rivers = []
    bbox = (fr.lon_at_x(0), fr.lat_at_y(H), fr.lon_at_x(W), fr.lat_at_y(0))
    for kind, pts_ll, lab, lab_ll in lines:
        if kind == "river":
            drawn, source = [], None
            for nm in NE_RIVER_BY_LABEL.get(lab, []):
                for _n, lpts in ne_river_lines(bbox, [nm]):
                    drawn.append(lpts); source = "NE-10m-rivers:" + nm
            if not drawn and elev is not None and len(pts_ll) >= 2:
                path, source = [], "DEM-terrarium-lembah"
                for a_, b_ in zip(pts_ll[:-1], pts_ll[1:]):
                    seg, source = dem_valley_path(fr, elev, a_, b_)
                    path += seg[1:] if path else seg
                drawn = [path]
            if not drawn:
                drawn, source = [pts_ll], "UJUNG-MANUAL-DEM-GAGAL"
            total_px = 0.0
            for lpts in drawn:
                pts = [fr.p1(lon, lat) for lon, lat in lpts]
                total_px += sum(math.hypot(b[0]-a[0], b[1]-a[1])
                                for a, b in zip(pts[:-1], pts[1:]))
                if len(pts) >= 2:
                    d.line(pts, fill=(70, 110, 160, 230), width=5, joint="curve")
                    d.line(pts, fill=(140, 175, 205, 230), width=2, joint="curve")
            gate_rivers.append({"label": lab, "sumber": source,
                                "panjang_px": round(total_px),
                                "titik": sum(len(x) for x in drawn)})
        elif kind == "water":
            pts = [fr.p1(lon, lat) for lon, lat in pts_ll]
            d.line(pts, fill=R.COAST+(255,), width=13, joint="curve")
            d.line(pts, fill=PAPER+(255,), width=10, joint="curve")
            gate_rivers.append({"label": lab, "sumber": "kanal-air-Golden-Horn",
                                "panjang_px": round(sum(math.hypot(b[0]-a[0], b[1]-a[1])
                                for a, b in zip(pts[:-1], pts[1:])))})
        elif kind == "wall":
            pts = [fr.p1(lon, lat) for lon, lat in pts_ll]
            d.line(pts, fill=INK+(255,), width=7, joint="curve")
            d.line(pts, fill=(196, 172, 128, 255), width=4, joint="curve")
            for x, y in pts[::max(1, len(pts)//6)]:
                d.ellipse([x-5, y-5, x+5, y+5], fill=CREAM+(255,),
                          outline=INK+(255,), width=2)
            gate_rivers.append({"label": lab, "sumber": "tembok-skematis-bersumber-teks",
                                "panjang_px": round(sum(math.hypot(b[0]-a[0], b[1]-a[1])
                                for a, b in zip(pts[:-1], pts[1:])))})
        else:  # jalan: pita cokelat + garis tengah krem
            pts = [fr.p1(lon, lat) for lon, lat in pts_ll]
            d.line(pts, fill=(120, 90, 60, 255), width=6, joint="curve")
            d.line(pts, fill=CREAM+(255,), width=2, joint="curve")
        if lab and lab_ll:
            x, y = fr.p1(*lab_ll)
            f = font(16, "sans-bold")
            bb = d.textbbox((x, y), lab, font=f, anchor="mm")
            bb = (bb[0]-6, bb[1]-3, bb[2]+6, bb[3]+3)
            if SAFE_Y[0] <= bb[1] and bb[3] <= SAFE_Y[1] and not any(overlap(bb, b, 2) for b in placed):
                d.rounded_rectangle(bb, 5, fill=CREAM+(225,), outline=INK+(200,), width=1)
                d.text((x, y), lab, font=f, fill=INK+(255,), anchor="mm")
                placed.append(bb)
    return d, gate_rivers

def bridge(d, x, y):
    d.rectangle([x-16, y-5, x+16, y+5], fill=CREAM+(255,), outline=INK+(255,), width=2)
    for dx in (-10, 0, 10):
        d.line([x+dx, y-5, x+dx, y+5], fill=INK+(255,), width=2)
    return (x-18, y-7, x+18, y+7)

# ================= spesifikasi varian =================
FR = PAL.FRANCE_BLUE; BYZ = PAL.BYZ_PURPLE; VEN = PAL.VENICE_TERRA
TOU = (150,40,90); ARA = (190,120,30); ALM = (40,130,90); GEO = (30,140,140)
RUM = (180,90,40); GHU = (170,90,30); KHW = (60,110,170); QAR = (140,60,130)
MON = (150,98,58); JIN = (180,140,40); SON = (34,110,60); XIA = (170,60,60)
BUL = (44,128,72); AYY = (40,130,90); CAS = (170,60,50); CHU = (150,50,50)
LAT = (158,30,38); NIC = (84,72,180); HRE = (120,110,90)
R3_ROUTE = [(12.9,45.0),(13.9,44.75),(14.55,44.25),(14.622,43.644),(15.913,42.612),(16.330,42.582),(18.767,40.595),(18.714,40.084),(18.603,40.005),(19.550,39.550),(20.050,38.550),(20.350,37.600),(21.305,36.200),(21.597,36.200),(21.866,35.975),(23.096,35.975),(24.016,36.629),(24.108,36.775),(24.727,37.185),(24.944,37.185),(25.108,37.283),(25.440,37.292),(25.659,37.419),(25.670,37.839),(25.182,38.268),(25.280,39.127),(25.406,39.322),(25.953,39.702),(25.807,39.780),(25.821,39.898),(26.050,39.950),(26.280,40.050),(26.380,40.150),(26.460,40.220),(26.650,40.350),(27.050,40.550),(28.20,40.85),(28.65,40.92)]
R3_CITIES = [("Constantinople",28.98,41.01,"jangkar",BYZ,True),
             ("Venice",12.34,45.44,"jangkar",VEN,False),
             ("Zara",15.24,44.12,"kastel",(120,90,60),False),
             ("Cairo",31.24,30.06,"bintang",AYY,False)]
R2_CITIES = [("Béziers",3.22,43.34,"kastel",TOU,True),("Toulouse",1.44,43.60,"menara",TOU,False),
             ("Carcassonne",2.35,43.21,"kastel",TOU,False),("Zaragoza",-0.88,41.65,"menara",ARA,False),
             ("Toledo",-4.02,39.86,"bintang",CAS,False)]
R5_CITIES = [("Ghazni",68.42,33.55,"menara",GHU,True),("Herat",62.20,34.35,"menara",GHU,False),
             ("Delhi",77.21,28.61,"bintang",CHU,False),("Samarkand",66.96,39.65,"menara",KHW,False),
             ("Lahore",74.34,31.55,"menara",GHU,False),("Otrar",68.30,42.85,"menara",KHW,False)]
R6_CITIES = [("Onon R.",109.0,48.8,"menara",MON,True),("Zhongdu",116.40,39.90,"bintang",JIN,False),
             ("Zhongxingfu",106.23,38.49,"kastel",XIA,False),("Kaifeng",114.31,34.80,"menara",JIN,False)]
LEG_REG = [("shield","Banner / shield",FR),("hatch","Vassal / disputed",FR),
           ("kastel","Castle / city",TOU)]
# kota penting tambahan per keluarga region (di luar kota event spec);
# hanya tampil bila masuk frame, pelat menempel & bebas tabrakan
EXTRA_CITIES = {
 "R2": [("Paris",2.352,48.857,"bintang",FR,False),
        ("Barcelona",2.173,41.387,"menara",ARA,False),
        ("Bordeaux",-0.579,44.838,"menara",TOU,False)],
 "R3": [("Thessalonica",22.944,40.640,"menara",BYZ,False),
        ("Athens",23.728,37.984,"menara",BYZ,False)],
 "R4": [("Erzurum",41.270,39.905,"menara",RUM,False)],
 "R5": [("Bukhara",64.428,39.774,"menara",KHW,False)],
 "R6": [("Lin'an",120.210,30.246,"bintang",SON,False)],
 "R7": [("Gallipoli",26.671,40.414,"menara",BYZ,False),
        ("Philippopolis",24.745,42.135,"menara",BUL,False)],
}
EMBLEM = {"Kingdom of France": "fleur", "Angevin Empire": "lion",
          "Republic of Venice": "lion", "Byzantine Empire": "cross",
          "Latin Empire": "cross", "Nicaean Empire": "cross",
          "Ayyubid Sultanate": "crescent", "Almohad Caliphate": "crescent",
          "Sultanate of Rum": "crescent", "Ghurid Dynasty": "crescent",
          "Khwarezmid Dynasty": "crescent", "Khwarezmid Empire": "crescent"}
LEG_BAT = [("block","1 block = 1 company",FR),("x","Battle",(225,45,45)),("road","Road / crossing",FR)]

SPECS = [
 # ---- R2 varian tahun: panah Beziers hanya >= Jul 1209, pemimpin Arnaud ----
 dict(id="R2-1198", clon=1.0, clat=42.3, frame_km=1500, year=1198, date="1198",
      family="Albigensian–Iberia", mode="region",
      event={"County of Toulouse":TOU,"Crown of Aragon":ARA,"Almohad Caliphate":ALM,"Kingdom of France":FR},
      hatch=["County of Toulouse","County of Barcelona"], cities=R2_CITIES, arrow=None,
      scale=250, legend=LEG_REG,
      note="1198: panggilan Innocent; TANPA panah Beziers 1209, tanpa X."),
 dict(id="R2-1209", clon=1.0, clat=42.3, frame_km=1500, year=1209, date="Jul 1209",
      family="Albigensian–Iberia", mode="region",
      event={"County of Toulouse":TOU,"Crown of Aragon":ARA,"Almohad Caliphate":ALM,"Kingdom of France":FR},
      hatch=["County of Toulouse","County of Barcelona"], cities=R2_CITIES,
      arrow=([(4.80,45.45),(4.35,44.55),(3.75,43.80),(3.30,43.40)],FR),
      x_at_city="Béziers", scale=250, legend=LEG_REG,
      note="Jul 1209: panah Rhone->Beziers; pemimpin Arnaud Amaury (inset), bukan Simon."),
 dict(id="R2-1212", clon=0.0, clat=41.2, frame_km=1500, year=1212, date="Jul 1212",
      family="Albigensian–Iberia", mode="region",
      event={"County of Toulouse":TOU,"Crown of Aragon":ARA,"Almohad Caliphate":ALM,"Kingdom of France":FR,"Kingdom of Castile":CAS},
      hatch=["County of Toulouse"], cities=R2_CITIES+[("Las Navas",-3.58,38.28,"menara",CAS,False)],
      arrow=([(-4.02,39.86),(-3.85,39.2),(-3.62,38.55)],CAS),
      x_at_city="Las Navas", scale=250, legend=LEG_REG,
      note="1212: panah Toledo->Las Navas; panah Beziers 1209 sudah lewat, tidak tampil."),
 dict(id="R2-1213", clon=1.0, clat=42.3, frame_km=1500, year=1213, date="Sep 1213",
      family="Albigensian–Iberia", mode="region",
      event={"County of Toulouse":TOU,"Crown of Aragon":ARA,"Almohad Caliphate":ALM,"Kingdom of France":FR},
      hatch=["County of Toulouse"], cities=R2_CITIES+[("Muret",1.32,43.46,"menara",TOU,False)],
      arrow=([(2.35,43.21),(1.75,43.35),(1.40,43.44)],FR),
      x_at_city="Muret", scale=250, legend=LEG_REG,
      note="1213: Simon (sudah pemimpin sejak Aug 1209) ke Muret."),
 # ---- R3 varian: rute hanya sejauh tanggalnya ----
 dict(id="R3-1198", clon=23.0, clat=39.0, frame_km=2800, year=1198, date="1198",
      family="Crusade–Venice–Byzantium", mode="region",
      event={"Byzantine Empire":BYZ,"Republic of Venice":VEN,"Ayyubid Sultanate":AYY,"Second Bulgarian Empire":BUL},
      hatch=["Kingdom of Croatia"], cities=R3_CITIES, arrow=None,
      scale=500, legend=LEG_REG,
      note="1198-1201: TANPA rute ke Zara/Konstantinopel (belum ada)."),
 dict(id="R3-1202", clon=23.0, clat=39.0, frame_km=2800, year=1202, date="Nov 1202",
      family="Crusade–Venice–Byzantium", mode="region",
      event={"Byzantine Empire":BYZ,"Republic of Venice":VEN,"Ayyubid Sultanate":AYY,"Second Bulgarian Empire":BUL},
      hatch=["Kingdom of Croatia"], cities=R3_CITIES,
      arrow=(R3_ROUTE[:3]+[(15.24,44.12)],VEN), x_at_city="Zara",
      scale=500, legend=LEG_REG,
      note="Nov 1202: rute berhenti di Zara; belum ke Konstantinopel."),
 dict(id="R3-1203", clon=23.0, clat=39.0, frame_km=2800, year=1203, date="Jun 1203",
      family="Crusade–Venice–Byzantium", mode="region",
      event={"Byzantine Empire":BYZ,"Republic of Venice":VEN,"Ayyubid Sultanate":AYY,"Second Bulgarian Empire":BUL},
      hatch=["Kingdom of Croatia"], cities=R3_CITIES, arrow=(R3_ROUTE,VEN),
      scale=500, legend=LEG_REG,
      note="Jun 1203: armada tiba Konstantinopel (kota masih Bizantium)."),
 dict(id="R3-1205", clon=23.0, clat=39.0, frame_km=2800, year=1205, date="1205",
      family="Crusade–Venice–Byzantium", mode="region",
      event={"Latin Empire":LAT,"Nicaean Empire":NIC,"Republic of Venice":VEN,"Ayyubid Sultanate":AYY,"Second Bulgarian Empire":BUL},
      hatch=["Kingdom of Croatia"], suppress=["Byzantine Empire"], cities=R3_CITIES+[("Nicaea",29.72,40.43,"menara",NIC,False)],
      arrow=None, scale=500,
      legend=LEG_REG,
      geo_labels=[("LATIN EMPIRE",26.6,41.15),("NICAEA",30.6,39.9)],
      note="1205: sesudah 13 Apr 1204 LATIN/NICAEA sah tampil."),
 dict(id="R3-1219", clon=23.0, clat=39.0, frame_km=2800, year=1219, date="1219",
      family="Crusade–Venice–Byzantium", mode="region",
      event={"Latin Empire":LAT,"Nicaean Empire":NIC,"Ayyubid Sultanate":AYY},
      hatch=[], suppress=["Byzantine Empire"], cities=R3_CITIES, arrow=([(28.98,41.01),(30.2,36.8),(31.0,31.6)],FR),
      scale=500,
      legend=LEG_REG,
      note="1219: Mesir/al-Kamil; wilayah tahun 1219, bukan 1204."),
 # ---- R4 ----
 dict(id="R4-1203", clon=40.0, clat=42.0, frame_km=2200, year=1203, date="c. 1203",
      family="Georgia–Caucasus", mode="region",
      event={"Kingdom of Georgia":GEO,"Sultanate of Rum":RUM,"Byzantine Empire":BYZ,"Second Bulgarian Empire":BUL},
      hatch=[], cities=[("Tbilisi",44.78,41.72,"bintang",GEO,True),("Ani",43.57,40.51,"kastel",GEO,False),
                        ("Basiani",41.68,39.98,"menara",GEO,False),("Constantinople",28.98,41.01,"jangkar",BYZ,False)],
      arrow=([(44.6,41.6),(43.57,40.51),(41.85,40.05)],GEO), x_at_city="Basiani",
      scale=500, legend=LEG_REG,
      note="Basiani c.1203 di Pasinler 39.98N 41.68E."),
 dict(id="R4-1213", clon=40.0, clat=42.0, frame_km=2200, year=1213, date="1213",
      family="Georgia–Caucasus", mode="region",
      event={"Kingdom of Georgia":GEO,"Sultanate of Rum":RUM,"Empire of Trebizond":NIC,"Second Bulgarian Empire":BUL},
      hatch=[], cities=[("Tbilisi",44.78,41.72,"bintang",GEO,True),("Trabzon",39.72,41.00,"jangkar",NIC,False)],
      arrow=None, scale=500,
      legend=LEG_REG,
      note="1213: Trebizond ada; panah Basiani tidak tampil lagi."),
 # ---- R5 varian: Ghurid hanya s.d. runtuh; Great Seljuk disembunyikan ----
 dict(id="R5-1194", clon=66.0, clat=33.5, frame_km=3800, year=1194, date="1194",
      family="Ghurid–India–Khwarezm", mode="region",
      event={"Ghurid Dynasty":GHU,"Khwarezmid Dynasty":KHW,"Kara-Khitans":QAR},
      hatch=[], cities=R5_CITIES, arrow=([(68.6,33.4),(71.5,32.6),(74.3,31.4),(76.8,28.9)],GHU),
      scale=500, legend=LEG_REG,
      geo_labels=[("PERSIA",53.0,32.5)], note="1194 Chandawar; Great Seljuk berakhir 1194 (label dicabut)."),
 dict(id="R5-1200", clon=66.0, clat=33.5, frame_km=3800, year=1200, date="1200",
      family="Ghurid–India–Khwarezm", mode="region",
      event={"Ghurid Dynasty":GHU,"Khwarezmid Dynasty":KHW,"Kara-Khitans":QAR},
      hatch=[], cities=R5_CITIES, arrow=None, scale=500,
      legend=LEG_REG,
      geo_labels=[("PERSIA",53.0,32.5)], note="1200: TANPA 'GREAT SELJUK EMPIRE' (berakhir 1194)."),
 dict(id="R5-1204", clon=66.0, clat=33.5, frame_km=3800, year=1204, date="1204",
      family="Ghurid–India–Khwarezm", mode="region",
      event={"Ghurid Dynasty":GHU,"Khwarezmid Dynasty":KHW,"Kara-Khitans":QAR},
      hatch=[], cities=R5_CITIES+[("Andkhud",65.12,36.95,"menara",GHU,False)],
      arrow=([(68.42,33.55),(66.5,35.5),(65.2,36.9)],GHU), x_at_city="Andkhud",
      scale=500, legend=LEG_REG,
      geo_labels=[("PERSIA",53.0,32.5)], note="1204 Andkhud."),
 dict(id="R5-1206", clon=66.0, clat=33.5, frame_km=3800, year=1206, date="1206",
      family="Ghurid–India–Khwarezm", mode="region",
      event={"Khwarezmid Dynasty":KHW,"Kara-Khitans":QAR},
      hatch=[], cities=R5_CITIES, arrow=([(62.2,34.35),(65.0,35.5),(68.42,33.55)],KHW),
      scale=500, legend=LEG_REG,
      geo_labels=[("PERSIA",53.0,32.5),("DELHI (AIBAK)",77.21,30.3)],
      note="1206: Ghurid runtuh di tanah asal; Delhi di tangan Aibak, bukan wash Ghurid."),
 dict(id="R5-1218", clon=66.0, clat=33.5, frame_km=3800, year=1218, date="1218",
      family="Ghurid–India–Khwarezm", mode="region",
      event={"Khwarezmid Dynasty":KHW,"Mongol Empire":MON},
      hatch=[], cities=R5_CITIES, arrow=([(82.0,42.0),(74.0,42.5),(68.45,42.85)],MON),
      x_at_city="Otrar", scale=500,
      legend=LEG_REG,
      geo_labels=[("PERSIA",53.0,32.5)],
      note="1218: TANPA Ghurid (bukan peta 1200); Mongol ke Otrar/Kuchlug."),
 # ---- R6 varian: tanpa Karakorum; panah Zhongxingfu hanya 1209 ----
 dict(id="R6-1202", clon=102.0, clat=41.5, frame_km=4500, year=1202, date="1202",
      family="Steppe–China", mode="region",
      event={"Great Jin":JIN,"Southern Song":SON,"Western Xia":XIA,"Kara-Khitans":QAR},
      hatch=[], cities=R6_CITIES, arrow=None, scale=1000,
      legend=LEG_REG,
      geo_labels=[("MONGOL STEPPE",104.0,48.5)],
      note="1202: belum ada kekhanan bersatu; tanpa Karakorum, tanpa panah Xia."),
 dict(id="R6-1206", clon=102.0, clat=41.5, frame_km=4500, year=1206, date="1206",
      family="Steppe–China", mode="region",
      event={"Mongol Empire":MON,"Great Jin":JIN,"Southern Song":SON,"Western Xia":XIA,"Kara-Khitans":QAR},
      hatch=[], cities=R6_CITIES, arrow=None, scale=1000,
      legend=LEG_REG,
      note="1206 kurultai Onon; Karakorum dicabut (1220); TANPA panah Zhongxingfu."),
 dict(id="R6-1206-SONG", clon=102.0, clat=39.5, frame_km=4500, year=1206, date="Jun 1206",
      family="Steppe–China", mode="region",
      event={"Mongol Empire":MON,"Great Jin":JIN,"Southern Song":SON,"Western Xia":XIA},
      hatch=[], cities=R6_CITIES, arrow=([(114.31,32.5),(114.31,34.6)],SON),
      scale=1000,
      legend=LEG_REG,
      note="Jun 1206: Song menyerang Jin ke utara."),
 dict(id="R6-1209", clon=102.0, clat=41.5, frame_km=4500, year=1209, date="1209",
      family="Steppe–China", mode="region",
      event={"Mongol Empire":MON,"Great Jin":JIN,"Southern Song":SON,"Western Xia":XIA},
      hatch=[], cities=R6_CITIES,
      arrow=([(108.0,47.0),(107.0,42.5),(106.4,39.3)],MON), x_at_city="Zhongxingfu", x_offset=(-55,-45),
      scale=1000,
      legend=LEG_REG,
      note="1209 kampanye Xia (invasi Apr 1209, kepung Zhongxingfu akhir 1209-1210)."),
 dict(id="R6-1211", clon=102.0, clat=41.5, frame_km=4500, year=1211, date="1211",
      family="Steppe–China", mode="region",
      event={"Mongol Empire":MON,"Great Jin":JIN,"Southern Song":SON,"Western Xia":XIA},
      hatch=[], cities=R6_CITIES, arrow=([(110.0,46.0),(113.5,42.5),(116.2,40.3)],MON),
      scale=1000,
      legend=LEG_REG,
      note="1211 invasi Jin lewat celah pegunungan."),
 dict(id="R6-1215", clon=102.0, clat=41.5, frame_km=4500, year=1215, date="1215",
      family="Steppe–China", mode="region",
      event={"Mongol Empire":MON,"Great Jin":JIN,"Southern Song":SON,"Western Xia":XIA},
      hatch=[], cities=R6_CITIES, arrow=([(113.5,42.5),(116.2,40.3)],MON),
      x_at_city="Zhongdu", scale=1000,
      legend=LEG_REG,
      note="1215 Zhongdu jatuh."),
 # ---- R7 Selat: pra/pasca 13 Apr 1204 ----
 dict(id="R7-1203", clon=27.6, clat=41.35, frame_km=600, year=1203, date="Jun 1203",
      family="Straits–Thrace", mode="region",
      event={"Byzantine Empire":BYZ,"Second Bulgarian Empire":BUL,"Sultanate of Rum":RUM},
      hatch=[], cities=[("Constantinople",28.98,41.01,"jangkar",BYZ,True),
                        ("Adrianople",26.56,41.68,"menara",BYZ,False),("Nicaea",29.72,40.43,"menara",BYZ,False)],
      arrow=([(25.3,40.2),(26.4,40.35),(27.6,40.65),(28.75,40.95)],VEN),
      scale=100,
      legend=LEG_REG,
      note="Jun 1203 pra-jatuh: BYZANTINE, tanpa LATIN/NICAEA."),
 dict(id="R7-1204-01", clon=27.6, clat=41.35, frame_km=600, year=1204, date="Jan 1204",
      family="Straits–Thrace", mode="region",
      event={"Byzantine Empire":BYZ,"Second Bulgarian Empire":BUL,"Sultanate of Rum":RUM},
      hatch=[], cities=[("Constantinople",28.98,41.01,"jangkar",BYZ,True),
                        ("Adrianople",26.56,41.68,"menara",BYZ,False),("Nicaea",29.72,40.43,"menara",BYZ,False)],
      arrow=None, scale=100,
      legend=LEG_REG,
      note="Jan 1204 pra-jatuh: BYZANTINE, tanpa LATIN/NICAEA. Blok pasukan DICABUT "
           "(review Opus putaran 2 §4): dulu blok Venesia di 27.2E 41.45N dekat Adrianople "
           "di dalam wilayah Bizantium, padahal VO V042 (Alexios tak bisa membayar, kudeta "
           "Jan 1204, pembunuhan 8 Feb) tidak menyebut pasukan; kamp salib di Galata seberang "
           "Golden Horn tidak terbedakan dari ikon Konstantinopel pada frame 600 km, jadi "
           "tidak digambar sebagai blok regional. Legenda blok ikut dicabut."),
 dict(id="R7-1204-04-09", clon=27.6, clat=41.35, frame_km=600, year=1204, date="9 Apr 1204",
      family="Straits–Thrace", mode="region",
      event={"Byzantine Empire":BYZ,"Second Bulgarian Empire":BUL,"Sultanate of Rum":RUM},
      hatch=[], cities=[("Constantinople",28.98,41.01,"jangkar",BYZ,True),
                        ("Adrianople",26.56,41.68,"menara",BYZ,False)],
      arrow=([(28.55,40.80),(28.85,40.95)],VEN), x_at_city="Constantinople",
      scale=100,
      legend=LEG_REG,
      note="9 Apr 1204 serangan armada ditolak; kota masih BYZANTINE."),
 dict(id="R7-1204-04-13", clon=27.6, clat=41.35, frame_km=600, year=1204, date="13 Apr 1204",
      family="Straits–Thrace", mode="region",
      event={"Latin Empire":LAT,"Nicaean Empire":NIC,"Second Bulgarian Empire":BUL,"Sultanate of Rum":RUM},
      hatch=[], suppress=["Byzantine Empire"], cities=[("Constantinople",28.98,41.01,"jangkar",LAT,True),
                        ("Adrianople",26.56,41.68,"menara",LAT,False),("Nicaea",29.72,40.43,"menara",NIC,False)],
      arrow=None, scale=100,
      legend=LEG_REG,
      geo_labels=[("LATIN EMPIRE",26.6,41.15),("NICAEA",30.4,40.15)],
      note="13 Apr 1204 sesudah jatuh: LATIN/NICAEA sah (poligon snapshot 1204)."),
]

INSETS = [
 dict(id="R4-BASIANI", clon=41.82, clat=39.98, frame_km=90, year=1203, date="c. 1203",
      family="Georgia", mode="battle",
      event={"Kingdom of Georgia":GEO,"Sultanate of Rum":RUM}, hatch=[],
      cities=[("Basiani (Pasinler)",41.68,39.98,"menara",GEO,True)],
      head=("David Soslan",GEO,"star",(42.05,40.22),1),
      lines=[("road",[(41.27,39.90),(41.68,39.98),(42.10,40.05)],"Erzurum–Kars road",(41.45,40.10)),
             ("river",[(41.20,39.82),(41.68,39.86),(42.15,39.90)],"Aras R.",(41.95,39.82))],
      # Rum berkemah barat (dari Erzurum); Georgia serang malam dari timur/timur-laut, sayap N+S
      formation=[(-150,-40,"E",RUM,3,4),(-150,60,"E",RUM,3,3),
                 (150,-110,"W",GEO,3,3),(170,10,"W",GEO,4,3),(140,120,"W",GEO,3,3)],
      x_at=(30,10), scale=10, legend=LEG_BAT,
      approach="Rum dari barat (Erzurum) berkemah; Georgia pendekatan malam dari timur, sayap utara+selatan mengepung kamp.",
      note="Pasinler 39.98N 41.68E c.1203; pantai hilang; tanpa wash; DEM."),
 dict(id="R5-TARAIN", clon=76.94, clat=29.78, frame_km=90, year=1191, date="1191",
      family="Ghurid–India", mode="battle",
      event={"Ghurid Dynasty":GHU,"Chauhan Dynasty":CHU}, hatch=[],
      cities=[("Tarain",76.94,29.78,"menara",CHU,True),("Thanesar",76.83,29.97,"menara",CHU,False),
              ("Karnal",76.99,29.69,"menara",CHU,False)],
      head=("Prithviraj Chauhan",CHU,"star",(77.22,29.95),1),
      lines=[("road",[(76.99,29.55),(76.94,29.78),(76.83,29.97)],"Delhi–Thanesar road",(77.12,29.62)),
             ("river",[(76.62,30.05),(76.68,29.78),(76.72,29.55)],"Saraswati R.",(76.55,29.70))],
      # 1191: Ghurid dari barat-laut (Punjab), Chauhan besar di selatan/tengah menang
      formation=[(-190,-90,"E",GHU,3,3),(-170,30,"E",GHU,3,3),
                 (110,-80,"W",CHU,4,4),(120,60,"W",CHU,4,4),(230,150,"W",CHU,3,3)],
      x_at=(-60,-10), scale=10, legend=LEG_BAT,
      approach="1191 (baris film): Ghurid masuk dari barat-laut/Punjab; Chauhan dari selatan (Delhi/Ajmer), massa lebih besar.",
      note="Tahun disamakan baris I2=1191, bukan 1192."),
 dict(id="R2-LASNAVAS", clon=-3.58, clat=38.28, frame_km=90, year=1212, date="16 Jul 1212",
      family="Iberia", mode="battle",
      event={"Almohad Caliphate":ALM,"Kingdom of Castile":CAS}, hatch=[],
      cities=[("Las Navas",-3.58,38.28,"menara",CAS,True)],
      head=("Alfonso VIII",CAS,"star",(-3.92,38.48),1),
      lines=[("road",[(-3.50,38.55),(-3.52,38.40),(-3.58,38.28),(-3.62,38.05)],"Despeñaperros pass",(-3.30,38.45)),
             ("river",[(-3.95,38.10),(-3.58,38.12),(-3.20,38.08)],"Guarrizas R.",(-3.85,38.02))],
      # Kristen turun dari utara lewat celah; Almohad kamp selatan, tenda khalifah belakang
      formation=[(-150,-120,"S",CAS,3,3),(0,-140,"S",CAS,3,4),(150,-120,"S",CAS,3,3),
                 (-130,60,"N",ALM,3,4),(40,70,"N",ALM,3,4),(60,175,"N",ALM,2,3)],
      x_at=(80,-30), scale=10, legend=LEG_BAT,
      approach="Kristen dari utara (Toledo) lewat Despeñaperros; Almohad bertahan di selatan, cadangan tenda khalifah di belakang.",
      note="Formasi utara-selatan, beda dari Basiani/Tarain."),
 dict(id="R2-MURET", clon=1.32, clat=43.46, frame_km=90, year=1213, date="12 Sep 1213",
      family="Albigensian–Aragon", mode="battle",
      event={"County of Toulouse":TOU,"Crown of Aragon":ARA,"Kingdom of France":FR}, hatch=[],
      cities=[("Muret",1.32,43.46,"kastel",TOU,True),("Toulouse",1.44,43.60,"menara",TOU,False)],
      head=("Simon de Montfort",FR,"fleur",(0.98,43.62),1),
      lines=[("river",[(1.40,43.65),(1.38,43.46),(1.36,43.28)],"Garonne R.",(1.52,43.38)),
             ("river",[(1.05,43.42),(1.32,43.44),(1.38,43.46)],"Louge R.",(1.08,43.36)),
             ("road",[(1.32,43.46),(1.40,43.58),(1.44,43.60)],"Toulouse road",(1.55,43.55))],
      bridge_at=(1.38,43.46),
      # koalisi utara 3 garis; Simon sortie kecil dari kota, 3 skuadron eselon barat
      formation=[(-60,-150,"S",ARA,3,5),(-40,-70,"S",ARA,3,4),
                 (-230,40,"E",FR,2,3),(-210,120,"E",FR,2,3),(-120,170,"N",FR,2,3)],
      x_at=(-110,-95), scale=10, legend=LEG_BAT,
      approach="Koalisi Aragon/Toulouse di dataran utara; Simon sortie dari Muret memutar barat, 3 skuadron kecil menyerang sayap.",
      note="Blok Simon jauh lebih kecil (kavaleri saja)."),
 dict(id="R1-BOUVINES", clon=3.16, clat=50.58, frame_km=90, year=1214, date="27 Jul 1214",
      family="England–France", mode="battle",
      event={"Kingdom of France":FR,"Holy Roman Empire":HRE}, hatch=[],
      cities=[("Bouvines",3.16,50.58,"menara",FR,True),
              ("Tournai",3.39,50.61,"menara",HRE,False)],
      head=("Philip",FR,"fleur",(2.90,50.78),1),
      head2=("Otto IV",HRE,"star",(3.48,50.80),-1),
      lines=[("river",[(3.13,50.78),(3.14,50.58),(3.15,50.40)],"Marque R.",(3.02,50.44)),
             ("road",[(3.06,50.63),(3.16,50.58),(3.39,50.61)],"Lille–Tournai road",(3.44,50.52))],
      bridge_at=(3.145,50.58),
      # Prancis timur jembatan menghadap timur (3 sayap); sekutu dari tenggara/Mortagne
      # DIPERBAIKI: Prancis di TIMUR jembatan Marque menghadap timur
      # (blok lama di barat sungai bertentangan pendekatan); sekutu
      # Otto dari tenggara/Mortagne menghadap barat.
      formation=[(58,-130,"E",FR,3,3),(58,0,"E",FR,3,4),(58,130,"E",FR,3,3),
                 (208,-130,"W",HRE,3,3),(208,0,"W",HRE,3,4),(208,130,"W",HRE,3,3)],
      x_at=(133,0), scale=10, legend=LEG_BAT,
      approach="Prancis menyeberang Marque ke barat lalu berbalik menghadap timur di timur jembatan; sekutu Otto datang dari tenggara (Mortagne).",
      note="Sungai+jembatan di belakang Prancis = jalan mundur satu-satunya."),
 dict(id="R2-BEZIERS", clon=3.22, clat=43.34, frame_km=120, year=1209, date="22 Jul 1209",
      family="Albigensian", mode="siege",
      event={"County of Toulouse":TOU,"Kingdom of France":FR}, hatch=[],
      cities=[("Béziers",3.22,43.34,"kastel",TOU,True),("Carcassonne",2.35,43.21,"kastel",TOU,False)],
      head=("Arnaud Amaury",FR,"cross",(3.62,43.62),1),
      lines=[("river",[(3.30,43.55),(3.26,43.34),(3.28,43.18)],"Orb R.",(3.42,43.28)),
             ("road",[(3.55,43.55),(3.30,43.42),(3.22,43.34)],"Rhône road",(3.58,43.48))],
      bridge_at=(3.26,43.34),
      # pengepung HANYA darat utara/barat/timur-laut; selatan laut kosong
      formation=[(-190,-40,"E",FR,3,3),(-120,-150,"S",FR,3,3),(40,-170,"S",FR,3,3),(180,-50,"W",FR,3,3)],
      x_at=(-75,-70), scale=20, legend=LEG_BAT,
      approach="Tentara salib dari timur-laut (Rhône); blok pengepung di darat utara/barat, tidak ada di laut selatan.",
      note="Pemimpin Arnaud Amaury; Simon baru dipilih sesudah Carcassonne (Aug 1209)."),
 dict(id="R3-ZARA", clon=15.24, clat=44.12, frame_km=220, year=1202, date="Nov 1202",
      family="Crusade–Venice", mode="siege",
      event={"Republic of Venice":VEN,"Kingdom of Hungary":(60,120,70)}, hatch=[],
      cities=[("Zara",15.24,44.12,"kastel",(120,90,60),True)],
      head=("Dandolo of Venice",VEN,"star",(16.2,44.75),1),
      lines=[("road",[(15.24,44.12),(15.75,44.25),(16.30,44.35)],"inland road",(15.95,44.42))],
      formation=[(150,-90,"W",VEN,3,3),(210,20,"W",VEN,3,3),(230,120,"N",VEN,3,2)],
      x_at=(55,40), scale=50, legend=LEG_BAT,
      approach="Armada Venesia dari laut barat-laut; blok kepungan di sisi darat timur.",
      note="Tanpa wash; DEM pesisir."),
 dict(id="R6-ZHONGXINGFU", clon=106.23, clat=38.49, frame_km=220, year=1209, date="1209–1210",
      family="Steppe–China", mode="siege",
      event={"Western Xia":XIA,"Mongol Empire":MON}, hatch=[],
      cities=[("Zhongxingfu",106.23,38.49,"kastel",XIA,True)],
      head=("Temujin",MON,"star",(105.2,39.25),1),
      lines=[("river",[(106.55,39.30),(106.45,38.49),(106.55,37.80)],"Yellow River",(106.78,38.15)),
             ("road",[(106.23,39.30),(106.23,38.49)],"river road",(105.95,39.05))],
      formation=[(-40,-190,"S",MON,3,4),(-210,-40,"E",MON,3,3),(-190,120,"E",MON,3,3),(30,190,"N",MON,3,3)],
      x_at=(60,-50), scale=50, legend=LEG_BAT,
      approach="Mongol turun dari utara menyusuri Sungai Kuning; kepung ibu kota, bendungan banjir gagal (kamp sendiri terendam).",
      note="Kampanye 1209, menyerah Jan-Apr 1210."),
 dict(id="R7-SEAWALL", clon=28.98, clat=41.02, frame_km=80, year=1204,
      date="12–13 Apr 1204", family="Constantinople", mode="siege",
      event={"Byzantine Empire":BYZ,"Republic of Venice":VEN}, hatch=[],
      cities=[("Constantinople",28.98,41.01,"jangkar",BYZ,True),
              ("Chalcedon",29.03,40.99,"menara",BYZ,False)],
      head=("Dandolo of Venice",VEN,"lion",(28.80,41.13),1),
      head2=("Byzantine Empire",BYZ,"cross",(29.18,41.16),-1),
      lines=[("water",[(28.935,41.045),(28.955,41.038),(28.975,41.028),(28.99,41.018)],
              None,None),
             ("wall",[(28.945,41.035),(28.965,41.028),(28.985,41.020)],
              "Sea walls (Golden Horn)",(28.93,41.065)),
             ("wall",[(28.92,40.995),(28.96,40.998),(28.99,41.005)],
              "Sea walls (Marmara)",(28.94,40.975)),
             ("wall",[(28.905,41.04),(28.915,41.02),(28.92,41.00)],
              "Theodosian walls",(28.86,41.02)),
             ("road",[(28.92,41.02),(28.78,41.05),(28.64,41.07)],
              "Via Egnatia",(28.70,41.10))],
      water_labels=[("Golden Horn",28.935,41.062),
                    ("Bosphorus",29.10,41.17),("Sea of Marmara",28.90,40.90)],
      no_labels=True,
      # Latin/Venesia di sisi Galata (utara Golden Horn) menyerang tembok
      # laut dari kapal/tangga; garnisun DI DALAM tembok kota.
      formation=[(-150,-150,"S",VEN,3,3),(-30,-175,"S",VEN,3,3),(55,-155,"S",VEN,3,3),
                 (-90,0,"N",BYZ,2,3),(-30,32,"N",BYZ,2,3)],
      x_at=(-88,-72), scale=10, legend=LEG_BAT,
      approach="Armada di Golden Horn menyerang tembok laut utara kota 12-13 Apr 1204; tembok darat Theodosian di barat tidak ditembus.",
      note="Inset 80 km tembok laut; garis tembok skematis mengikuti pantai Golden Horn/Marmara + tembok darat barat, bukan survei trase. Mask air DEM (Golden Horn/Bosphorus terbuka)."),
 dict(id="R7-ADRIANOPLE", clon=26.56, clat=41.68, frame_km=80, year=1205,
      date="14 Apr 1205", family="Bulgaria–Latin", mode="battle",
      event={"Latin Empire":LAT,"Second Bulgarian Empire":BUL}, hatch=[],
      cities=[("Adrianople",26.56,41.68,"menara",LAT,True)],
      head=("Kaloyan",BUL,"star",(26.86,41.90),-1),
      head2=("Baldwin",LAT,"cross",(26.28,41.90),1),
      lines=[("river",[(26.30,41.95),(26.56,41.68),(26.45,41.40)],
              "Maritsa R.",(26.38,41.48)),
             ("river",[(26.80,42.02),(26.66,41.85),(26.56,41.70)],
              "Tundzha R.",(26.78,41.82)),
             ("road",[(26.20,41.62),(26.56,41.68),(26.95,41.72)],
              "Constantinople road",(26.88,41.60))],
      # Latin berkemah mengepung kota; Kaloyan/Cuman datang dari utara-
      # timur, kavaleri Latin terpancing keluar dan pecah, Baldwin ditawan.
      formation=[(-170,-60,"E",LAT,3,3),(-170,70,"E",LAT,3,3),(-60,150,"N",LAT,3,3),
                 (170,-110,"W",BUL,3,4),(190,30,"W",BUL,3,3),(90,-190,"S",BUL,3,3)],
      x_at=(95,-45), scale=10, legend=LEG_BAT,
      approach="Latin mengepung Adrianople dari barat/selatan; Kaloyan + Cuman menyerang dari utara/timur, Baldwin terpancing keluar lalu ditawan 14 Apr 1205.",
      note="Inset 80 km Adrianople; Maritsa = vektor NE Evros, Tundzha telusur lembah DEM."),
]

# ================= render =================
report = {}
ONLY = os.environ.get("ONLY", "").split(",") if os.environ.get("ONLY") else None
for spec in SPECS + INSETS:
    if ONLY and spec["id"] not in ONLY:
        continue
    cid = spec["id"]; print("==", cid)
    mode = spec["mode"]
    _event = dict(spec["event"])
    # alias nama Cliopatria per tahun (Dynasty s.d. 1201, Empire 1202+)
    if "Khwarezmid Dynasty" in _event:
        _event.setdefault("Khwarezmid Empire", _event["Khwarezmid Dynasty"])
    if "Khwarezmid Empire" in _event:
        _event.setdefault("Khwarezmid Dynasty", _event["Khwarezmid Empire"])
    spec = dict(spec, event=_event)
    img, fr, land, masks, dem_used = render_base(
        spec["clon"], spec["clat"], spec["frame_km"], spec["year"],
        spec["event"], spec["hatch"], mode, spec.get("suppress", ()))
    strip = next(iter(spec["event"].values()))
    if mode == "region":
        # legenda keterangan region taktis: perisai + hatch/wash + kota
        _city_kind = spec["cities"][0][3]
        _legend = [("shield", "Banner / shield", strip),
                   (("hatch", "Vassal / disputed", strip) if spec["hatch"]
                    else ("wash", "Territory (wash)", strip)),
                   (_city_kind, "Important / event city", strip)]
    else:
        _legend = spec["legend"]
    placed = chrome(img, spec["date"], spec["family"], strip, spec["scale"],
                    spec["frame_km"], _legend)
    gate = {"mode": mode, "date": spec["date"], "note": spec.get("note"),
            "approach": spec.get("approach"), "dem": dem_used,
            "wash_alpha_event": PAL.WASH_ALPHA_EVENT if mode == "region" else 0,
            "shield_count": 0, "block_count": 0, "block_facings": [],
            "blocks_on_land": None, "labels": [], "arrow": None}
    d = ImageDraw.Draw(img, "RGBA")
    _cities = list(spec["cities"])
    if mode == "region":
        for _ec in EXTRA_CITIES.get(cid.split("-")[0], []):
            if _ec[0] not in [c[0] for c in _cities]:
                _cities.append(_ec)
    city_xy = {n: fr.p1(lon, lat) for n, lon, lat, k, c, a in _cities}
    gate["cities"] = [c[0] for c in _cities
                      if -40 < city_xy[c[0]][0] < W+40 and -40 < city_xy[c[0]][1] < H+40]
    if spec.get("lines"):
        _elev = dem_elev(fr) if mode != "region" else None
        d, gate["rivers"] = draw_lines(img, fr, spec["lines"], placed, _elev)
    for _wl, _wlon, _wlat in spec.get("water_labels", []):
        _wx, _wy = fr.p1(_wlon, _wlat)
        _d = ImageDraw.Draw(img, "RGBA")
        _d.text((_wx, _wy), _wl, font=font(19, "serif-italic"),
                fill=R.OCEAN_LBL+(255,), anchor="mm",
                stroke_width=3, stroke_fill=HALO+(230,))
    if spec.get("bridge_at"):
        bx, by = fr.p1(*spec["bridge_at"]); placed.append(bridge(d, bx, by))
    if spec.get("arrow"):
        ctrl = [fr.p1(lon, lat) for lon, lat in spec["arrow"][0]]
        gate["arrow"] = arrow(img, ctrl, spec["arrow"][1])
        pts = gate["arrow"].pop("_pts")
        if cid.startswith("R3") and cid != "R3-1219":
            keep = [p for p in pts if np.hypot(p[0]-pts[0][0], p[1]-pts[0][1]) > 70
                    and np.hypot(p[0]-pts[-1][0], p[1]-pts[-1][1]) > 70]
            def _dard(p):
                lon, lat = fr.lon_at_x(p[0]), fr.lat_at_y(p[1])
                return 26.1 <= lon <= 27.05 and 39.9 <= lat <= 40.55
            inside = [p for p in keep if 0 <= int(p[1]) < land.shape[0]
                      and 0 <= int(p[0]) < land.shape[1] and land[int(p[1]), int(p[0])]]
            gate["sea_route_land_samples"] = {
                "total": len(keep), "on_land": len(inside),
                "dardanelles_exception": sum(1 for p in inside if _dard(p)),
                "outside_exception": sum(1 for p in inside if not _dard(p))}
        d = ImageDraw.Draw(img, "RGBA")
    # kota + pelat nama (zona aman)
    for name, lon, lat, kind, col, active in _cities:
        x, y = city_xy[name]
        if not (36 < x < W-36 and 36 < y < 612):
            continue  # cakram kota tidak terpotong tepi frame
        placed.append(city_disc(d, x, y, col, kind, scale=1.0 if active else 0.8, ring=active))
        f = font(20, "sans-bold")
        for dx, dy, anchor in ((34,-6,"lm"),(-34,-6,"rm"),(0,44,"mm"),(0,-48,"mm")):
            bb = d.textbbox((x+dx, y+dy), name, font=f, anchor=anchor)
            bb = (bb[0]-8, bb[1]-5, bb[2]+8, bb[3]+5)
            if bb[0] < 14 or bb[2] > W-14 or bb[1] < SAFE_Y[0] or bb[3] > SAFE_Y[1]:
                continue
            if any(overlap(bb, b, 4) for b in placed):
                continue
            d.rounded_rectangle(bb, 6, fill=CREAM+(240,), outline=INK+(255,), width=2)
            d.text((x+dx, y+dy), name, font=f, fill=INK+(255,), anchor=anchor)
            placed.append(bb); break
    block_boxes = []
    shielded = []
    if mode == "region":
        # Region taktis: TANPA peleton/pasukan/blok. Perisai berlogo per
        # pihak event di dalam wilayahnya (pelat nama pihak menempel);
        # label wilayah pihak itu digantikan perisai+pelat.
        _ev = [(n, masks[n]) for n in spec["event"] if n in masks]
        _ev.sort(key=lambda kv: -kv[1].sum())
        for _name, _m in _ev[:5]:
            _ys, _xs = np.nonzero(_m)
            if len(_xs) < 300:
                continue
            _plate = short_name(_name)
            _f = ImageFont.truetype(os.path.join(BASE, "peta/fonts/AlegreyaSans-Bold.ttf"), 19)
            _pw = ImageDraw.Draw(Image.new("RGBA", (8, 8))).textlength(_plate, font=_f) + 24
            _done = False
            _mx, _my = float(_xs.mean()), float(_ys.mean())
            _cand = []
            for _q in (0.5, 0.35, 0.65, 0.25, 0.75):
                _cand.append((float(np.quantile(_xs, _q)),
                              float(np.quantile(_ys, _q))))
            # grid titik mask tiap ~45px, urut dekat centroid
            _sel = ((_xs % 45) < 3) & ((_ys % 45) < 3)
            _gx, _gy = _xs[_sel], _ys[_sel]
            if len(_gx):
                _ord = np.argsort((_gx-_mx)**2 + (_gy-_my)**2)[:60]
                _cand += [(float(_gx[i]), float(_gy[i])) for i in _ord]
            for _cx0, _cy0 in _cand:
                if _done:
                    break
                _j = np.argmin((_xs-_cx0)**2 + (_ys-_cy0)**2)
                _cx, _cy = float(_xs[_j]), float(_ys[_j])
                for _side in (1, -1):
                    _bw = 46 + _pw
                    _x0 = _cx-23 if _side > 0 else _cx+23-_bw
                    _box = (_x0, _cy-29, _x0+_bw, _cy+29)
                    if (_box[0] < 16 or _box[2] > W-16 or _box[1] < SAFE_Y[0]
                            or _box[3] > SAFE_Y[1]):
                        continue
                    if any(overlap(_box, b, 6) for b in placed):
                        continue
                    img, _hbox = draw_head(img, _cx, _cy-29, _plate,
                                           spec["event"][_name],
                                           EMBLEM.get(_name, "star"), _side,
                                           scale=0.9)
                    placed.append(_hbox); shielded.append(_name)
                    d = ImageDraw.Draw(img, "RGBA"); _done = True; break
        gate["shield_count"] = len(shielded)
        gate["shields"] = [short_name(n) for n in shielded]
        gate["block_count"] = 0
        if spec.get("x_at_city"):
            xx_, yy_ = city_xy[spec["x_at_city"]]
            xo, yo = spec.get("x_offset", (50, -50)); placed.append(battle_x(d, xx_+xo, yy_+yo))
    else:
        aname = spec["cities"][0][0]; ax, ay = city_xy[aname]
        for dx, dy, facing, col, cols, rows in spec["formation"]:
            box = troop_block(d, ax+dx, ay+dy, facing, col, cols=cols, rows=rows)
            placed.append(box); block_boxes.append(box)
            gate["block_facings"].append(facing)
        gate["block_count"] = len(spec["formation"])
        if spec.get("x_at"):
            placed.append(battle_x(d, ax+spec["x_at"][0], ay+spec["x_at"][1]))
        # perisai leader HANYA inset
        if spec.get("head"):
            hname, hcol, emblem, (hlon, hlat), side = spec["head"]
            hx, hy = fr.p1(hlon, hlat)
            hx = min(max(hx, 90), 900); hy = min(max(hy, 40), 500)
            img, hbox = draw_head(img, hx, hy, hname, hcol, emblem, side)
            placed.append(hbox); gate["shield_count"] = 1; gate["leader"] = hname
            d = ImageDraw.Draw(img, "RGBA")
        if spec.get("head2"):
            hname, hcol, emblem, (hlon, hlat), side = spec["head2"]
            hx, hy = fr.p1(hlon, hlat)
            hx = min(max(hx, 90), 1190); hy = min(max(hy, 40), 500)
            img, hbox = draw_head(img, hx, hy, hname, hcol, emblem, side)
            placed.append(hbox); gate["shield_count"] = gate.get("shield_count", 0) + 1
            gate["leader2"] = hname
            d = ImageDraw.Draw(img, "RGBA")
    # gate blok di darat (pusat + 4 sudut kotak blok)
    on_land = []
    for b in block_boxes:
        pts = [((b[0]+b[2])/2, (b[1]+b[3])/2), (b[0]+8, b[1]+8), (b[2]-8, b[1]+8),
               (b[0]+8, b[3]-8), (b[2]-8, b[3]-8)]
        on_land.append(all(0 <= int(y) < H and 0 <= int(x) < W and land[int(y), int(x)]
                           for x, y in pts))
    gate["blocks_on_land"] = on_land
    # label wilayah: regional semua; inset hanya pihak event (tanpa wash)
    gate["labels"] = [] if spec.get("no_labels") else labels(img, fr, masks, spec["event"], placed,
                            max_n=14 if mode == "region" else 6,
                            only_event=(mode != "region"), skip=shielded)
    if mode == "region" and land.any():
        _union = np.zeros_like(land)
        for _m in masks.values():
            _union |= _m
        gate["land_coloured_pct"] = round(100.0*float((_union & land).sum())/float(land.sum()), 1)
        gate["land_rest"] = "wash darat LAND_WASH (bukan anonim: label geografis/wilayah latar)"
        gate["hatch_polities"] = [short_name(n) for n in spec["hatch"] if n in masks]
    for lab, lon, lat in spec.get("geo_labels", []):
        x, y = fr.p1(lon, lat)
        d = ImageDraw.Draw(img, "RGBA")
        box = spaced(d, x, y, lab, 22, 4, 200)
        if SAFE_Y[0] <= box[1] and box[3] <= SAFE_Y[1]:
            placed.append(box); gate["labels"].append(lab + " (geografis)")
    # gate tabrakan + zona aman chrome
    coll = [(i, j) for i in range(len(placed)) for j in range(i+1, len(placed))
            if overlap(placed[i], placed[j], 0)]
    gate["collisions"] = len(coll)
    gate["chrome_boxes"] = [list(map(lambda v: round(float(v),1), b)) for b in placed[:3]]
    gate["chrome_in_safe_y"] = all(SAFE_Y[0] <= b[1] and b[3] <= SAFE_Y[1] for b in placed[:3])
    gate["legend_rows"] = len(_legend)
    gate["polities_coloured"] = len(masks) if mode == "region" else 0
    img.convert("RGB").save(os.path.join(OUT, f"{cid.lower()}.png"))
    img.convert("RGB").save(os.path.join(OUT, f"{cid.lower()}.jpg"), quality=92)
    report[cid] = gate
    print(cid, "coll", gate["collisions"], "land", on_land, "labels", gate["labels"][:6])

gate_path = os.path.join(OUT, "gate-jalur-e.json")
if ONLY and os.path.exists(gate_path):
    # render sebagian (ONLY=...) memperbarui entri itu saja, bukan
    # menimpa gate seluruh varian dengan satu entri
    lama = json.load(open(gate_path)); lama.update(report); report = lama
with open(gate_path, "w") as f:
    json.dump(report, f, ensure_ascii=False, indent=1)
for group, specs in (("regional", SPECS), ("inset", INSETS)):
    cols = 4; rows = math.ceil(len(specs)/cols)
    sheet = Image.new("RGB", (cols*640, rows*360), (240,235,220))
    for i, s in enumerate(specs):
        p = os.path.join(OUT, f"{s['id'].lower()}.jpg")
        if os.path.exists(p):
            sheet.paste(Image.open(p).resize((640,360)), ((i%cols)*640, (i//cols)*360))
    sheet.save(os.path.join(OUT, f"kontak-{group}.jpg"), quality=90)
print("SELESAI", OUT)
