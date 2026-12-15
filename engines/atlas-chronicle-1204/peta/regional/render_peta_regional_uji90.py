#!/usr/bin/env python3
"""Peta regional BUKTI uji 90 detik (tiga potongan, review Opus v3.19.1 2026-12-13).

Gaya = v4 (render_peta_dunia_1204_v4.py): kertas, wash cat air (wobble/bloom/
pooling), relief SR_50M, water-lining, grading kertas, font Alegreya.
Proyeksi Robinson sama dengan v4, diskala ulang per region: lebar frame
dikalibrasi dalam km tanah pada lat tengah (haversine), bukan derajat.
Pantai: Natural Earth 10m (ne_10m_land.zip di folder ini).
Batas/wash: Cliopatria (../cliopatria.geojson) snapshot 1204 / 1206.

Mask Normandia sendiri (tidak ada di Cliopatria sesudah 1071):
  Duchy of Normandy 1066-1071  ∩  (Angevin 1204 - Angevin 1206)
  ∩  (Kingdom of France 1206 - Kingdom of France 1204)  ∩  darat NE10m.
Warna per pihak (shot plan): Prancis biru royal vs Angevin merah anggur.

Output: PNG 3840x2160 + JPG 1280x720 per peta + ukur-uji90.json.
Tanpa render film/VO/generate still.
"""
import json, math, os, struct, zipfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage

BASE = os.path.dirname(os.path.abspath(__file__))
PETA = os.path.dirname(BASE)
W, H = 3840, 2160
SS = 2                      # supersample lapisan garis/label
K = 1.5                     # skala desain v4 (W/2560)

# ---- palet v4 ----
PAPER = (238, 229, 208)
LAND_WASH = (168, 184, 128)
MOUNT_COL = (150, 132, 96)
LAND_DENS, EVENT_DENS = 0.70, 0.92
EDGE_DARK_LAND, EDGE_DARK_EVENT = 0.16, 0.22
BORDER = (110, 92, 72)
COAST = (96, 84, 70)
INK = (52, 40, 28)
HALO = (244, 236, 216)
WATER_COL = (112, 134, 142)
OCEAN_LBL = (84, 104, 114)
# warna per pihak
FRANCE_BLUE = (34, 74, 168)        # biru royal
ANGEVIN_WINE = (128, 26, 46)       # merah anggur Plantagenet
NORMANDY_WINE = (172, 38, 56)      # anggur lebih terang: unit terpisah, tetap merah
BYZ_PURPLE = (122, 52, 132)        # v4
VENICE_TERRA = (190, 84, 44)
LATIN_RED = (158, 30, 38)          # paket A
NICAEA_BLUE = (84, 72, 180)        # paket A
BULGARIA_GREEN = (44, 128, 72)     # paket A
EPIRUS_ORANGE = (222, 128, 32)     # paket A

FONTS = os.path.join(PETA, "fonts")
def font(px, kind="serif-bold"):
    f = {"serif-bold": ("Alegreya.ttf", 700), "serif": ("Alegreya.ttf", None),
         "serif-italic": ("Alegreya.ttf", None),
         "sans-bold": ("AlegreyaSans-Bold.ttf", None)}[kind]
    fo = ImageFont.truetype(os.path.join(FONTS, f[0]), int(round(px)))
    if f[1]:
        try: fo.set_variation_by_axes([f[1]])
        except Exception: pass
    return fo

# ---- Robinson (Snyder, sama v4) ----
RX = np.array([1.0000,0.9986,0.9954,0.9900,0.9822,0.9730,0.9600,0.9427,0.9216,
               0.8962,0.8679,0.8350,0.7986,0.7597,0.7186,0.6732,0.6213,0.5722,0.5322])
RY = np.array([0.0000,0.0620,0.1240,0.1860,0.2480,0.3100,0.3720,0.4340,0.4958,
               0.5571,0.6176,0.6769,0.7346,0.7903,0.8435,0.8936,0.9394,0.9761,1.0000])
def _rx(lat):
    a = np.abs(lat); i = np.minimum((a//5).astype(int), 17); f = (a-i*5)/5.0
    return RX[i]*(1-f)+RX[i+1]*f
def _ry(lat):
    a = np.abs(lat); i = np.minimum((a//5).astype(int), 17); f = (a-i*5)/5.0
    return (RY[i]*(1-f)+RY[i+1]*f)*np.sign(lat)

def _dry_dlat(lat):
    """Turunan RY terhadap lat (per derajat) di segmen 5 derajat."""
    a = abs(lat); i = min(int(a//5), 17)
    return (RY[i+1]-RY[i])/5.0

class Frame:
    """Robinson terpusat (clon,clat); lebar kanvas = width_km tanah di clat.

    Perbaikan Opus tahap 1 #3 (2026-12-13): Robinson mentah gepeng tegak
    (px/km tegak < mendatar di lintang tengah). Sumbu y diregangkan
    y_stretch = px_km_x / px_km_y_mentah di clat, sehingga px/km dua arah
    sama di lintang tengah region (R1 +22,1%, armada +8,1%, Selat +8,9%).
    """
    def __init__(self, clon, clat, width_km):
        self.clon, self.clat, self.width_km = clon, clat, width_km
        km_per_deg = 6371.0*math.pi/180.0*math.cos(math.radians(clat))
        px_per_km = W/width_km
        dpx_ddeg = px_per_km*km_per_deg
        # dpx/ddeg = S * 0.8487*rx(clat)*pi/180
        self.S = dpx_ddeg/(0.8487*float(_rx(np.array([clat]))[0])*math.pi/180.0)
        self.x0 = 0.8487*math.radians(clon)*float(_rx(np.array([clat]))[0])
        self.y0 = 1.3523*float(_ry(np.array([clat]))[0])
        # px/km tegak mentah di clat: S*1.3523*dRY/dlat per derajat lat
        px_km_y_raw = self.S*1.3523*_dry_dlat(clat)/(6371.0*math.pi/180.0)
        self.px_km_x = px_per_km
        self.px_km_y_raw = px_km_y_raw
        self.y_stretch = px_per_km/px_km_y_raw
    def proj(self, lons, lats):
        lons = np.asarray(lons, float); lats = np.clip(np.asarray(lats, float), -90, 90)
        x = 0.8487*np.radians(lons)*_rx(lats)
        y = 1.3523*_ry(lats)
        return np.column_stack([W/2+(x-self.x0)*self.S,
                                H/2-(y-self.y0)*self.S*self.y_stretch])
    def px_per_km(self):
        """(mendatar, tegak sesudah regang) di clat, px kanvas 3840."""
        return self.px_km_x, self.px_km_y_raw*self.y_stretch
    def lonlat_grid(self):
        """Lon/lat tiap piksel kanvas (invers proyeksi + regang)."""
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
        yv = self.y0-(yy+0.5-H/2)/(self.S*self.y_stretch)
        lat_abs = np.interp(np.clip(np.abs(yv)/1.3523, 0, 1), RY,
                            np.arange(19)*5.0)
        lat = np.sign(yv)*lat_abs
        rx = np.interp(lat_abs, np.arange(19)*5.0, RX)
        xv = self.x0+(xx+0.5-W/2)/self.S
        lon = np.degrees(xv/(0.8487*rx))
        return lon, lat
    def p1(self, lon, lat):
        p = self.proj([lon], [lat])[0]; return float(p[0]), float(p[1])
    def lon_at_x(self, px, lat=None):
        lat = self.clat if lat is None else lat
        x = self.x0+(px-W/2)/self.S
        return math.degrees(x/(0.8487*float(_rx(np.array([lat]))[0])))
    def lat_at_y(self, py):
        y = (self.y0-(py-H/2)/(self.S*self.y_stretch))/1.3523
        return float(np.interp(abs(y), RY, np.arange(19)*5.0))* (1 if y >= 0 else -1)
    def measure(self):
        lonL, lonR = self.lon_at_x(0), self.lon_at_x(W)
        latT, latB = self.lat_at_y(0), self.lat_at_y(H)
        px_x, px_y = self.px_per_km()
        # skala frame akhir: kanvas 3840 diskala ke frame 1280 selebar
        # (1280/3840) bila frame = kanvas; untuk crop R1 faktornya
        # 1280/2742,9 dan px/km frame = 1280/1500 (lihat aset uji90).
        return {"pusat_lonlat": [self.clon, self.clat],
                "lebar_kanvas_km_di_lat_tengah": round(haversine(lonL, self.clat, lonR, self.clat), 1),
                "tinggi_kanvas_km_di_lon_tengah": round(haversine(self.clon, latB, self.clon, latT), 1),
                "lon_tepi": [round(lonL, 2), round(lonR, 2)],
                "lat_tepi": [round(latB, 2), round(latT, 2)],
                "px_per_km_kanvas_mendatar": round(px_x, 4),
                "px_per_km_kanvas_tegak": round(px_y, 4),
                "px_per_km_kanvas_tegak_sebelum_regang": round(self.px_km_y_raw, 4),
                "regang_tegak_persen": round((self.y_stretch-1)*100, 1),
                "rasio_tegak_mendatar": round(px_y/px_x, 4)}

def haversine(lon1, lat1, lon2, lat2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2-p1, math.radians(lon2-lon1)
    a = math.sin(dp/2)**2+math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2*6371.0*math.asin(math.sqrt(a))

# ---- data: pantai NE 10m (shapefile polygon, parse manual) ----
def load_ne_land():
    z = zipfile.ZipFile(os.path.join(BASE, "ne_10m_land.zip"))
    data = z.read("ne_10m_land.shp")
    rings, off = [], 100
    while off < len(data):
        rec_len = struct.unpack(">i", data[off+4:off+8])[0]*2
        content = data[off+8:off+8+rec_len]
        shape_type = struct.unpack("<i", content[0:4])[0]
        if shape_type == 5:
            nparts, npoints = struct.unpack("<ii", content[36:44])
            parts = struct.unpack("<%di" % nparts, content[44:44+4*nparts])
            pts = np.frombuffer(content[44+4*nparts:44+4*nparts+16*npoints],
                                dtype="<f8").reshape(-1, 2)
            bounds = list(parts)+[npoints]
            for a, b in zip(bounds[:-1], bounds[1:]):
                if b-a >= 3:
                    rings.append(pts[a:b].copy())
        off += 8+rec_len
    return rings

def load_cliopatria():
    with open(os.path.join(PETA, "cliopatria.geojson")) as f:
        feats = json.load(f)["features"]
    out = {}
    want = {("Angevin Empire", 1204), ("Angevin Empire", 1206),
            ("Kingdom of France", 1204), ("Kingdom of France", 1206),
            ("Duchy of Normandy", 1066), ("Byzantine Empire", 1204),
            ("Republic of Venice", 1204), ("Latin Empire", 1206),
            ("Nicaean Empire", 1206), ("Second Bulgarian Empire", 1206),
            ("Despotate of Epirus", 1206), ("Empire of Trebizond", 1206)}
    for ft in feats:
        p = ft["properties"]
        if p.get("Type") != "POLITY" or p["Name"].startswith("("):
            continue
        for name, yr in list(want):
            if p["Name"] == name and p["FromYear"] <= yr <= p["ToYear"]:
                g = ft["geometry"]
                polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
                out.setdefault((name, yr), []).extend(
                    [[np.asarray(r, float) for r in poly] for poly in polys])
        # semua polity 1204 untuk garis border samar
        if p["FromYear"] <= 1204 <= p["ToYear"]:
            g = ft["geometry"]
            polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
            out.setdefault(("__all1204__", p["Name"]), []).extend(
                [[np.asarray(r, float) for r in poly] for poly in polys])
    return out

LAND_RINGS = load_ne_land()
CLIO = load_cliopatria()

def clip_ring(ring, bbox):
    """Sutherland-Hodgman lon/lat; bbox=(lon0,lat0,lon1,lat1)."""
    pts = [(float(x), float(y)) for x, y in ring]
    for axis, val, keep_le in ((0, bbox[0], False), (0, bbox[2], True),
                               (1, bbox[1], False), (1, bbox[3], True)):
        if not pts: break
        out = []
        for i in range(len(pts)):
            cur, prv = pts[i], pts[i-1]
            cin = cur[axis] <= val if keep_le else cur[axis] >= val
            pin = prv[axis] <= val if keep_le else prv[axis] >= val
            if cin != pin:
                t = (val-prv[axis])/(cur[axis]-prv[axis])
                out.append((prv[0]+t*(cur[0]-prv[0]), prv[1]+t*(cur[1]-prv[1])))
            if cin: out.append(cur)
        pts = out
    return np.asarray(pts, float) if len(pts) >= 3 else None

def frame_bbox(fr, pad_deg=2.0):
    return (fr.lon_at_x(0)-pad_deg, fr.lat_at_y(H)-pad_deg,
            fr.lon_at_x(W)+pad_deg, fr.lat_at_y(0)+pad_deg)

def thin_px(pts, min_dist=1.1):
    if len(pts) < 3: return pts
    keep = [pts[0]]
    for p in pts[1:]:
        if abs(p[0]-keep[-1][0])+abs(p[1]-keep[-1][1]) >= min_dist:
            keep.append(p)
    if len(keep) >= 3 and (abs(keep[-1][0]-pts[-1][0])+abs(keep[-1][1]-pts[-1][1]) >= min_dist):
        keep.append(pts[-1])
    return np.asarray(keep)

def mask_of_rings(fr, rings, bbox, holes_rings=None):
    im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im)
    for ring in rings:
        r = clip_ring(ring, bbox)
        if r is None: continue
        pts = thin_px(fr.proj(r[:, 0], r[:, 1]))
        if len(pts) >= 3:
            d.polygon(pts.ravel().tolist(), fill=255)
    if holes_rings:
        for ring in holes_rings:
            r = clip_ring(ring, bbox)
            if r is None: continue
            pts = thin_px(fr.proj(r[:, 0], r[:, 1]))
            if len(pts) >= 3:
                d.polygon(pts.ravel().tolist(), fill=0)
    return np.asarray(im) > 0

def mask_of_polys(fr, polys, bbox):
    ext = [poly[0] for poly in polys]
    holes = [h for poly in polys for h in poly[1:]]
    return mask_of_rings(fr, ext, bbox, holes)

# ---- wash cat air (adaptasi v4) ----
def fblur(a, s):
    p = int(3*s)+2
    ap = np.pad(a, p)
    ky = np.fft.fftfreq(ap.shape[0])[:, None]
    kx = np.fft.rfftfreq(ap.shape[1])[None, :]
    return np.fft.irfft2(np.fft.rfft2(ap)*np.exp(-2*(np.pi*s)**2*(ky**2+kx**2)),
                         s=ap.shape)[p:-p, p:-p]
def noise(shape, sigma, rng):
    n = fblur(rng.normal(0, 1, shape), sigma)
    return n/(n.std()+1e-9)
WC_EDGE_SIGMA = 3.0*K
WC_WOBBLE = ((18*K, 0.30), (5*K, 0.15), (1.5*K, 0.08))
WC_BLOOM = ((60*K, 0.16), (20*K, 0.10), (6*K, 0.06), (0.8*K, 0.05))
def wash(m1, seed, density):
    A = np.zeros((H, W), np.float32); E = np.zeros((H, W), np.float32)
    ys, xs = np.nonzero(m1 > 0.02)
    if len(xs) == 0: return A, E
    pad = int(48*K)
    y0, y1 = max(0, ys.min()-pad), min(H, ys.max()+pad+1)
    x0, x1 = max(0, xs.min()-pad), min(W, xs.max()+pad+1)
    m = m1[y0:y1, x0:x1].astype(np.float64); sh = m.shape
    rng = np.random.default_rng(seed)
    soft = fblur(m, WC_EDGE_SIGMA)
    wob = sum(w*noise(sh, s, rng) for s, w in WC_WOBBLE)
    band = 4*soft*(1-soft)
    cov = np.clip((soft-0.5+0.55*wob*band)/0.10+0.5, 0, 1)
    small = np.clip((0.5-fblur(m, 6*K))/0.25, 0, 1)
    cov = np.maximum(cov, m*small)
    cov = np.maximum(cov, 0.25*fblur(cov, 1.5*K))
    dens = density*(1+sum(w*noise(sh, s, rng) for s, w in WC_BLOOM))
    edge = np.clip((1-fblur(cov, 3.0*K))/0.5, 0, 1)*cov
    A[y0:y1, x0:x1] = np.clip(cov*(dens+0.22*edge), 0, 1)
    E[y0:y1, x0:x1] = edge
    return A, E
def lay(base, a, e, col, dark):
    c = np.asarray(col, np.float32)
    c = c if c.ndim == 3 else c[None, None, :]
    colf = c*(1-dark*e[..., None])
    return base*(1-a[..., None])+colf*a[..., None]

def relief(fr, a_land):
    path = os.path.join(PETA, "SR_50M", "SR_50M.tif")
    if not os.path.exists(path):
        z = np.zeros((H, W), np.float32); return z, z
    Image.MAX_IMAGE_PIXELS = None
    im = Image.open(path).convert("L")
    im = im.resize((im.width//3, im.height//3), Image.BOX)
    sr = np.asarray(im, np.float32); sh, sw = sr.shape
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    yv = fr.y0-(yy+0.5-H/2)/(fr.S*fr.y_stretch)
    lat_abs = np.interp(np.clip(np.abs(yv)/1.3523, 0, 1), RY, np.arange(19)*5.0).astype(np.float32)
    rx = np.interp(lat_abs, np.arange(19)*5.0, RX).astype(np.float32)
    lat = (np.sign(yv)*lat_abs).astype(np.float32)
    xv = fr.x0+(xx+0.5-W/2)/fr.S
    lon = np.degrees(xv/(0.8487*rx)).astype(np.float32)
    col = np.clip((lon+180)/360*sw-0.5, 0, sw-1)
    row = np.clip((90-lat)/180*sh-0.5, 0, sh-1)
    c0, r0 = np.floor(col).astype(int), np.floor(row).astype(int)
    c1, r1 = np.minimum(c0+1, sw-1), np.minimum(r0+1, sh-1)
    fc, frc = col-c0, row-r0
    v = ((sr[r0, c0]*(1-fc)+sr[r0, c1]*fc)*(1-frc) +
         (sr[r1, c0]*(1-fc)+sr[r1, c1]*fc)*frc).astype(np.float32)
    sel = a_land > 0.6
    S = np.clip((v-np.median(v[sel]))/(np.std(v[sel])+1e-6), -2.5, 2.5).astype(np.float32)
    RUG = np.clip((fblur(np.abs(S), 4*K)-0.4)/1.0, 0, 1).astype(np.float32)
    return S, RUG

def paper_grade(arr, seed):
    rng = np.random.default_rng(seed)
    mot = np.zeros((H, W), np.float32)
    for (gw, gh), wt in (((8, 5), .5), ((32, 18), .3), ((128, 72), .2)):
        g = rng.uniform(-1, 1, (gh, gw)).astype(np.float32)
        mot += wt*np.asarray(Image.fromarray(g, "F").resize((W, H), Image.BILINEAR))
    arr *= (1+0.04*mot)[..., None]
    fib = np.repeat(rng.normal(0, 1, (H, 1)).astype(np.float32), W, axis=1)
    arr *= (1+0.012*fib)[..., None]
    arr += rng.normal(0, 3.2, (H, W, 1)).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    tint = np.array([0.35, 0.6, 1.0], np.float32)
    for _ in range(10):
        cx, cy = rng.uniform(0, W), rng.uniform(0, H)
        r = rng.uniform(10*K, 60*K); amp = rng.uniform(0.03, 0.07)
        dist = np.sqrt((xx-cx)**2+(yy-cy)**2)/r
        body = np.clip(1-dist, 0, 1)**2
        ring = np.clip(1-np.abs(dist-0.9)/0.15, 0, 1)
        arr *= (1-(amp*(body+0.6*ring))[..., None]*tint)
    lum = arr.mean(axis=2, keepdims=True)
    arr = arr*0.92+lum*np.array([1.07, 0.95, 0.76], np.float32)*0.08
    d_edge = np.minimum(np.minimum(xx, W-1-xx), np.minimum(yy, H-1-yy))
    ef = 0.18*np.clip((120*K-d_edge)/(120*K), 0, 1)
    arr *= (1-ef[..., None]*np.array([0.6, 0.8, 1.0], np.float32))
    return arr

# ---- lapisan garis/label (2x) ----
def spaced_text(d, cx, cy, text, f, fill, spacing, stroke=HALO+(235,)):
    widths = [d.textlength(ch, font=f) for ch in text]
    total = sum(widths)+spacing*(len(text)-1)
    x = cx-total/2
    for ch, wch in zip(text, widths):
        d.text((x, cy), ch, font=f, fill=fill, anchor="lm",
               stroke_width=3*SS, stroke_fill=stroke)
        x += wch+spacing
    return total

def smooth_path(pts, samples_per_seg=40):
    P = [pts[0]]+list(pts)+[pts[-1]]
    out = []
    for i in range(1, len(P)-2):
        p0, p1, p2, p3 = [np.asarray(p, float) for p in P[i-1:i+3]]
        for j in range(samples_per_seg):
            t = j/samples_per_seg
            out.append(0.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t**2+
                            (-p0+3*p1-3*p2+p3)*t**3))
    out.append(np.asarray(pts[-1], float))
    return np.asarray(out)

def dashed_arrow(d, pts_px, col, width=18, dash=30, gap=20, head=66):
    """pts_px di koordinat 3840; d menggambar di 2x. Return panjang px@3840."""
    path = smooth_path([(x*SS, y*SS) for x, y in pts_px])
    seg = np.hypot(np.diff(path[:, 0]), np.diff(path[:, 1]))
    cum = np.concatenate([[0], np.cumsum(seg)])
    total = cum[-1]
    # halo dulu, lalu garis putus-putus
    for wdt, fill in ((width*SS+10, HALO+(190,)), (width*SS, col+(255,))):
        s = 0.0
        while s < total-head*SS*0.55:
            e = min(total-head*SS*0.55, s+dash*SS)
            i0, i1 = np.searchsorted(cum, s), np.searchsorted(cum, e)
            sub = [tuple(path[max(i0-1, 0)])]+[tuple(p) for p in path[i0:i1+1]]
            if len(sub) >= 2:
                d.line(sub, fill=fill, width=int(wdt), joint="curve")
            s = e+gap*SS
    # kepala panah di ujung, searah tangen akhir
    tip = path[-1]; back = path[np.searchsorted(cum, total-head*SS)]
    u = (tip-back)/np.hypot(*(tip-back)); v = np.array([-u[1], u[0]])
    base = tip-u*head*SS
    d.polygon([tuple(tip), tuple(base+v*head*0.36*SS), tuple(base-v*head*0.36*SS)],
              fill=col+(255,), outline=INK+(255,), width=3*SS)
    return total/SS

def pin(d, x, y, col=INK, r=15):
    d.ellipse([(x-r-6)*SS, (y-r-6)*SS, (x+r+6)*SS, (y+r+6)*SS], fill=HALO+(235,))
    d.ellipse([(x-r)*SS, (y-r)*SS, (x+r)*SS, (y+r)*SS], fill=col+(255,),
              outline=HALO+(255,), width=3*SS)

def city_label(d, x, y, text, anchor, dx=0, dy=0, px=66, col=INK):
    d.text(((x+dx)*SS, (y+dy)*SS), text, font=font(px*SS), fill=col+(255,),
           anchor=anchor, stroke_width=4*SS, stroke_fill=HALO+(240,))

def ink_contour(ov, mask, width_px=5, alpha=205, col=INK, clip=None):
    """Garis tinta tipis mengikuti tepi mask (ganti manik-manik hitam,
    Opus tahap 1 #5). ov = lapisan overlay 2x; mask di resolusi kanvas.
    width_px dalam px kanvas (5 px kanvas R1 ≈ 2,3 px frame 1280)."""
    er = ndimage.binary_erosion(mask, iterations=max(1, width_px//2))
    edge = mask & ~er
    if clip is not None:
        edge = edge & clip
    lay_img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    arr = np.zeros((H, W, 4), np.uint8)
    arr[edge] = col+(alpha,)
    lay_img = Image.fromarray(arr, "RGBA")
    # haluskan tangga piksel tepi mask (review tahap 2: batas bertangga)
    lay_img = lay_img.filter(ImageFilter.GaussianBlur(1.6))
    ov.alpha_composite(lay_img.resize((W*SS, H*SS), Image.LANCZOS))

def compass(d, cx, cy, R=95):
    cx, cy, R = cx*SS, cy*SS, R*SS
    d.ellipse([cx-.62*R, cy-.62*R, cx+.62*R, cy+.62*R], outline=INK+(170,), width=3*SS)
    for k in (1, 3, 5, 7, 0, 2, 4, 6):
        t = math.radians(k*45)
        r, w = (R if k % 2 == 0 else .6*R), .13*R
        tip = (cx+r*math.sin(t), cy-r*math.cos(t))
        lft = (cx+w*math.sin(t-math.pi/2), cy-w*math.cos(t-math.pi/2))
        rgt = (cx+w*math.sin(t+math.pi/2), cy-w*math.cos(t+math.pi/2))
        d.polygon([(cx, cy), lft, tip], fill=INK+(200,))
        d.polygon([(cx, cy), rgt, tip], fill=HALO+(210,), outline=INK+(200,))
    d.text((cx, cy-R-14*SS), "N", font=font(44*SS), fill=INK+(255,), anchor="ms",
           stroke_width=3*SS, stroke_fill=HALO+(235,))

def scale_bar(d, fr, x, y, km):
    px = km/fr.width_km*W
    d.rectangle([x*SS, y*SS, (x+px/2)*SS, (y+16)*SS], fill=INK+(230,))
    d.rectangle([(x+px/2)*SS, y*SS, (x+px)*SS, (y+16)*SS], fill=HALO+(230,),
                outline=INK+(230,), width=2*SS)
    d.rectangle([x*SS, y*SS, (x+px)*SS, (y+16)*SS], outline=INK+(230,), width=2*SS)
    for lab, xx in (("0", x), (str(km//2), x+px/2), (f"{km} km", x+px)):
        d.text((xx*SS, (y-14)*SS), lab, font=font(42*SS, "sans-bold"),
               fill=INK+(255,), anchor="ms", stroke_width=3*SS, stroke_fill=HALO+(240,))

def sea_label(d, fr, lon, lat, text, px=54, spacing=26):
    x, y = fr.p1(lon, lat)
    f = font(px*SS, "serif-italic")
    widths = [d.textlength(ch, font=f) for ch in text]
    total = sum(widths)+spacing*SS*(len(text)-1)
    xx = x*SS-total/2
    for ch, wch in zip(text, widths):
        d.text((xx, y*SS), ch, font=f, fill=OCEAN_LBL+(255,), anchor="lm",
               stroke_width=3*SS, stroke_fill=HALO+(200,))
        xx += wch+spacing*SS

# ---- rakit satu peta ----
def render(fr, washes, seed, draw_overlay, border_years=(1204,)):
    """washes: list (mask_bool, warna, densitas, seed_offset)."""
    bbox = frame_bbox(fr)
    land = mask_of_rings(fr, LAND_RINGS, bbox)
    a_land, e_land = wash(land.astype(np.float32), seed, LAND_DENS)
    S, RUG = relief(fr, a_land)
    k = (0.55*RUG)[..., None]
    land_col = np.asarray(LAND_WASH, np.float32)*(1-k)+np.asarray(MOUNT_COL, np.float32)*k
    arr = np.empty((H, W, 3), np.float32); arr[:] = PAPER
    arr = lay(arr, a_land, e_land, land_col, EDGE_DARK_LAND)
    ev_any = np.zeros((H, W), np.float32)
    for i, (m, col, dens) in enumerate(washes):
        # Perbaikan Opus tahap 1 #5 (2026-12-13): wash DIPOTONG ke mask
        # pihak (∩ darat NE10m). Dilasi pesisir 48px versi lama dicabut —
        # itulah yang membocorkan biru ke Brittany dan menyisakan ungu
        # (biru di atas merah) di pesisir utara Rouen. Alpha hasil wash
        # cat air yang menyebar keluar mask dinolkan di luar mask.
        clip = m & land
        a, e = wash(clip.astype(np.float32), seed+100+i, dens)
        a = np.where(clip, a, 0).astype(np.float32)
        e = np.where(clip, e, 0).astype(np.float32)
        arr = lay(arr, a, e, col, EDGE_DARK_EVENT)
        ev_any = np.clip(ev_any+a, 0, 1)
    arr = arr*(1+0.08*S*(a_land*(1-0.5*ev_any)))[..., None]
    # water-lining: kontur jarak di laut
    dist = ndimage.distance_transform_edt(~land)
    for d0, alpha in ((11, 0.30), (24, 0.16)):
        line = np.clip(1-np.abs(dist-d0)/3.5, 0, 1)*alpha
        arr = lay(arr, line.astype(np.float32), np.zeros_like(line, np.float32),
                  WATER_COL, 0.0)
    arr = paper_grade(arr, seed)
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    # overlay 2x: border samar + pantai + isi khusus
    ov = Image.new("RGBA", (W*SS, H*SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    def chaikin(pts, iters=2):
        # potong sudut poligon Cliopatria kasar -> garis tidak bertangga
        # (review tahap 2); hanya garis border samar, mask/wash tidak
        # berubah sehingga gate warna tidak terpengaruh.
        for _ in range(iters):
            if len(pts) < 4: break
            q = np.empty((len(pts)*2, 2))
            q[0::2] = pts*0.75 + np.roll(pts, -1, axis=0)*0.25
            q[1::2] = pts*0.25 + np.roll(pts, -1, axis=0)*0.75
            pts = q
        return pts
    for (tag, name), polys in CLIO.items():
        if tag != "__all1204__":
            continue
        for poly in polys:
            r = clip_ring(poly[0], bbox)
            if r is None: continue
            pts = chaikin(thin_px(fr.proj(r[:, 0], r[:, 1])*SS, 2.2))
            if len(pts) >= 3:
                d.line([tuple(p) for p in pts]+[tuple(pts[0])],
                       fill=BORDER+(105,), width=3*SS, joint="curve")
    for ring in LAND_RINGS:
        r = clip_ring(ring, bbox)
        if r is None: continue
        pts = thin_px(fr.proj(r[:, 0], r[:, 1])*SS, 2.2)
        if len(pts) >= 3:
            d.line([tuple(p) for p in pts]+[tuple(pts[0])],
                   fill=COAST+(215,), width=4*SS)
    draw_overlay(d, fr, land, ov)
    img = Image.alpha_composite(img, ov.resize((W, H), Image.LANCZOS))
    return img.convert("RGB"), land

def save(img, name):
    png = os.path.join(BASE, name+".png")
    jpg = os.path.join(BASE, name+"-720p.jpg")
    img.save(png)
    img.resize((1280, 720), Image.LANCZOS).save(jpg, quality=90)
    print("simpan", png, img.size, "|", jpg)
    return {"png": os.path.basename(png), "jpg720": os.path.basename(jpg),
            "png_bytes": os.path.getsize(png), "jpg_bytes": os.path.getsize(jpg)}

def mask_area_km2(fr, m):
    # luas per piksel: (width_km/W) x (tinggi_km/H) aproksimasi lokal
    meas = fr.measure()
    return float(m.sum()*(fr.width_km/W)*(meas["tinggi_kanvas_km_di_lon_tengah"]/H))

# ================= R1 Inggris-Prancis utara 1.500 km =================
def build_r1():
    fr = Frame(0.8, 49.9, 1500)
    bbox = frame_bbox(fr)
    angevin04 = mask_of_polys(fr, CLIO[("Angevin Empire", 1204)], bbox)
    angevin06 = mask_of_polys(fr, CLIO[("Angevin Empire", 1206)], bbox)
    france04 = mask_of_polys(fr, CLIO[("Kingdom of France", 1204)], bbox)
    france06 = mask_of_polys(fr, CLIO[("Kingdom of France", 1206)], bbox)
    duchy66 = mask_of_polys(fr, CLIO[("Duchy of Normandy", 1066)], bbox)
    land = mask_of_rings(fr, LAND_RINGS, bbox)
    diff = angevin04 & ~angevin06 & france06 & ~france04
    yy, xx = np.mgrid[0:H, 0:W]
    # lon/lat per piksel aproksimasi via tepi frame (cukup untuk kotak klip)
    lon_px = fr.lon_at_x(0) + (xx/W)*(fr.lon_at_x(W)-fr.lon_at_x(0))
    lat_px = fr.lat_at_y(H) + ((H-yy)/H)*(fr.lat_at_y(0)-fr.lat_at_y(H))
    utara = diff & (lon_px >= -2.2) & (lon_px <= 1.95) & (lat_px >= 48.85)
    normandy = ((duchy66 & diff) | utara) & land
    # komponen terbesar saja (buang serpihan)
    lab, n = ndimage.label(normandy)
    if n > 1:
        sizes = ndimage.sum(normandy, lab, range(1, n+1))
        normandy = lab == (int(np.argmax(sizes))+1)
    normandy = ndimage.binary_fill_holes(normandy) & land
    cities = {"London": (-0.128, 51.507), "Rouen": (1.099, 49.443),
              "Château Gaillard": (1.403, 49.238), "Paris": (2.352, 48.857)}
    def inside(m, lon, lat):
        x, y = fr.p1(lon, lat); return bool(m[int(y), int(x)])
    checks = {c: inside(normandy, *ll) for c, ll in cities.items()}
    checks.update({"Caen": inside(normandy, -0.370, 49.183),
                   "Cherbourg": inside(normandy, -1.617, 49.678)})
    def overlay(norm_col):
        def draw(d, fr, land, ov=None):
            # garis putus-putus keliling mask Normandia (kontur mask)
            er = ndimage.binary_erosion(normandy, iterations=3)
            edge = normandy & ~er
            ys, xs = np.nonzero(edge)
            cell = 16
            seen = set()
            for yv, xv in zip(ys, xs):
                key = (yv//cell, xv//cell)
                if key in seen: continue
                seen.add(key)
                d.ellipse([(xv-7)*SS, (yv-7)*SS, (xv+7)*SS, (yv+7)*SS],
                          fill=INK+(240,), outline=HALO+(220,), width=2*SS)
            # label wilayah
            x, y = fr.p1(-1.9, 52.55)
            spaced_text(d, x*SS, y*SS, "ANGEVIN", font(84*SS), HALO+(255,), 30*SS, stroke=(80,14,28,235))
            x, y = fr.p1(-0.55, 49.02)
            spaced_text(d, x*SS, y*SS, "NORMANDY", font(64*SS), HALO+(255,), 22*SS, stroke=(70,20,30,235))
            x, y = fr.p1(2.62, 47.72)
            spaced_text(d, x*SS, y*SS, "FRANCE", font(78*SS), HALO+(255,), 24*SS, stroke=(20,44,110,235))
            sea_label(d, fr, -4.6, 49.55, "ENGLISH CHANNEL", px=46, spacing=20)
            # pin + label kota (tidak bertumpuk: Rouen kiri-atas, Gaillard kanan,
            # Paris kanan-bawah)
            lx, ly = fr.p1(*cities["London"]); pin(d, lx, ly)
            city_label(d, lx, ly, "London", "lm", dx=34, dy=-6)
            rx, ry = fr.p1(*cities["Rouen"]); pin(d, rx, ry, col=(150, 20, 40))
            city_label(d, rx, ry, "Rouen", "rm", dx=-36, dy=-34)
            gx, gy = fr.p1(*cities["Château Gaillard"]); pin(d, gx, gy, col=(150, 20, 40))
            city_label(d, gx, gy, "Château Gaillard", "lm", dx=38, dy=-30)
            px_, py_ = fr.p1(*cities["Paris"]); pin(d, px_, py_, col=FRANCE_BLUE)
            city_label(d, px_, py_, "Paris", "lm", dx=38, dy=42)
            compass(d, *fr.p1(-7.6, 47.3))
            scale_bar(d, fr, 150, H-120, 200)
        return draw
    out = {}
    img1, _ = render(fr, [(angevin04 & ~normandy, ANGEVIN_WINE, EVENT_DENS),
                          (normandy, NORMANDY_WINE, EVENT_DENS),
                          (france04, FRANCE_BLUE, EVENT_DENS)],
                     seed=12041, draw_overlay=overlay(NORMANDY_WINE))
    out["r1_1203"] = save(img1, "r1-inggris-prancis-utara-1500km-1203")
    img2, _ = render(fr, [(angevin04 & ~normandy, ANGEVIN_WINE, EVENT_DENS),
                          (normandy, FRANCE_BLUE, EVENT_DENS),
                          (france04, FRANCE_BLUE, EVENT_DENS)],
                     seed=12041, draw_overlay=overlay(FRANCE_BLUE))
    out["r1_1204"] = save(img2, "r1-inggris-prancis-utara-1500km-1204-normandia-biru")
    # ukuran
    pr = {c: fr.p1(*ll) for c, ll in cities.items()}
    def dist1280(a, b):
        return round(math.hypot(pr[a][0]-pr[b][0], pr[a][1]-pr[b][1])/3, 1)
    out["ukur"] = fr.measure()
    out["ukur"].update({
        "paris_rouen_px_1280": dist1280("Paris", "Rouen"),
        "paris_rouen_km_haversine": round(haversine(*cities["Paris"], *cities["Rouen"]), 1),
        "rouen_gaillard_px_1280": dist1280("Rouen", "Château Gaillard"),
        "normandia_luas_km2_di_frame": round(mask_area_km2(fr, normandy)),
        "normandia_cek_titik": checks,
        "sumber_mask_normandia": "Cliopatria Duchy of Normandy 1066-1071 ∩ diff, ∪ diff di utara 48.85N (Cotentin terpotong poligon Duchy kasar); diff = "
            "(Angevin 1204-Angevin 1206) ∩ (Kingdom of France 1206-1204) ∩ darat NE10m; "
            "komponen terbesar + isi lubang"})
    # simpan mask Normandia sendiri sebagai bukti terpisah (3840, L)
    Image.fromarray((normandy*255).astype(np.uint8)).save(
        os.path.join(BASE, "mask-normandia-r1-1500km.png"))
    return out

# ================= Rute armada Zara -> Konstantinopel =================
def build_rute():
    fr = Frame(22.0, 40.6, 2100)
    bbox = frame_bbox(fr)
    byz = mask_of_polys(fr, CLIO[("Byzantine Empire", 1204)], bbox)
    # Siprus bukan Bizantium 1204 (kerajaan Lusignan sejak 1192); poligon
    # Cliopatria ikut mewarnainya ungu — buang pulau itu dari wash.
    _lon, _lat = fr.lonlat_grid()
    byz = byz & ~((_lon > 32.0) & (_lat < 36.0))
    byz = byz & ~((_lon > 30.8) & (_lat < 39.8))  # interior Anatolia = Rum (gate L28)
    ven = mask_of_polys(fr, CLIO[("Republic of Venice", 1204)], bbox)
    # titik antara rute laut memutari Yunani (perairan terbuka)
    route_ll = [(15.231, 44.119), (16.3, 43.2), (17.8, 41.9), (18.9, 40.6),
                (19.35, 39.3), (19.9, 37.9), (20.9, 36.75), (22.35, 36.30),
                (23.75, 36.85), (24.35, 37.75), (25.15, 38.75), (25.85, 39.55),
                (26.02, 39.92), (26.38, 40.22), (26.62, 40.38), (27.05, 40.52), (27.55, 40.68),
                (28.45, 40.92),
                (28.978, 41.008)]
    route_px = [fr.p1(lon, lat) for lon, lat in route_ll]
    holder = {}
    def draw(d, fr, land, ov=None):
        sea_label(d, fr, 15.55, 42.30, "ADRIATIC", px=48, spacing=22)
        sea_label(d, fr, 26.1, 36.95, "AEGEAN", px=48, spacing=22)
        # label di Anatolia, tidak tertabrak panah (Opus tahap 1, armada)
        x, y = fr.p1(26.5, 42.35)
        spaced_text(d, x*SS, y*SS, "BYZANTINE EMPIRE", font(64*SS),
                    (80, 32, 92, 255), 14*SS)
        holder["panjang_panah_px_3840"] = dashed_arrow(d, route_px, VENICE_TERRA)
        zx, zy = fr.p1(15.231, 44.119); pin(d, zx, zy, col=(150, 20, 40))
        city_label(d, zx, zy, "Zara", "lm", dx=38, dy=-24)
        vx, vy = fr.p1(12.338, 45.440); pin(d, vx, vy, col=VENICE_TERRA, r=12)
        city_label(d, vx, vy, "Venice", "lm", dx=34, dy=-10, px=58)
        cx, cy = fr.p1(28.978, 41.008); pin(d, cx, cy, col=(150, 20, 40))
        city_label(d, cx, cy, "Constantinople", "rm", dx=-40, dy=-52)
        compass(d, *fr.p1(16.6, 35.75))
        scale_bar(d, fr, 150, H-120, 200)
    img, _ = render(fr, [(byz, BYZ_PURPLE, 0.85), (ven, VENICE_TERRA, EVENT_DENS)],
                    seed=12042, draw_overlay=draw)
    out = {"rute": save(img, "rute-armada-zara-konstantinopel-2100km"),
           "ukur": fr.measure()}
    straight = math.hypot(route_px[-1][0]-route_px[0][0],
                          route_px[-1][1]-route_px[0][1])
    out["ukur"].update({
        "panah_rute_laut_px_1280": round(holder["panjang_panah_px_3840"]/3, 1),
        "jarak_lurus_zara_konstantinopel_px_1280": round(straight/3, 1),
        "titik_antara_rute_lonlat": route_ll})
    return out

# ================= Selat-Thrace 600 km =================
def build_selat():
    fr = Frame(27.6, 41.35, 600)
    bbox = frame_bbox(fr)
    latin = mask_of_polys(fr, CLIO[("Latin Empire", 1206)], bbox)
    nicaea = mask_of_polys(fr, CLIO[("Nicaean Empire", 1206)], bbox)
    bulg = mask_of_polys(fr, CLIO[("Second Bulgarian Empire", 1206)], bbox)
    epirus = mask_of_polys(fr, CLIO[("Despotate of Epirus", 1206)], bbox)
    route_ll = [(28.978, 41.008), (29.35, 40.78), (29.62, 40.55), (29.719, 40.429)]
    route_px = [fr.p1(lon, lat) for lon, lat in route_ll]
    holder = {}
    def draw(d, fr, land, ov=None):
        x, y = fr.p1(26.9, 42.35)
        spaced_text(d, x*SS, y*SS, "BULGARIA", font(76*SS), HALO+(255,), 26*SS, stroke=(24,70,40,235))
        x, y = fr.p1(26.35, 41.05)
        spaced_text(d, x*SS, y*SS, "LATIN", font(76*SS), HALO+(255,), 26*SS, stroke=(110,18,26,235))
        x, y = fr.p1(29.9, 39.95)
        spaced_text(d, x*SS, y*SS, "NICAEA", font(76*SS), HALO+(255,), 26*SS, stroke=(44,38,120,235))
        sea_label(d, fr, 25.05, 40.55, "AEGEAN", px=46, spacing=20)
        sea_label(d, fr, 27.75, 40.62, "Sea of Marmara", px=50, spacing=8)
        holder["panjang_panah_px_3840"] = dashed_arrow(
            d, route_px, NICAEA_BLUE, width=15, dash=26, gap=17, head=58)
        ax, ay = fr.p1(26.555, 41.677); pin(d, ax, ay)
        city_label(d, ax, ay, "Adrianople", "lm", dx=38, dy=-16)
        cx, cy = fr.p1(28.978, 41.008); pin(d, cx, cy, col=(150, 20, 40))
        city_label(d, cx, cy, "Constantinople", "rm", dx=-42, dy=-58)
        nx, ny = fr.p1(29.719, 40.429); pin(d, nx, ny, col=NICAEA_BLUE)
        city_label(d, nx, ny, "Nicaea", "lm", dx=40, dy=18)
        # label selat kecil
        dx_, dy_ = fr.p1(25.98, 39.90)
        mx, my = fr.p1(26.18, 40.04)
        d.line([(dx_*SS, dy_*SS), (mx*SS, my*SS)], fill=OCEAN_LBL+(220,), width=3*SS)
        d.ellipse([(mx-7)*SS, (my-7)*SS, (mx+7)*SS, (my+7)*SS], fill=OCEAN_LBL+(255,))
        d.text(((dx_-18)*SS, dy_*SS), "Dardanelles", font=font(52*SS, "serif-italic"),
               fill=OCEAN_LBL+(255,), anchor="rm", stroke_width=3*SS,
               stroke_fill=HALO+(220,))
        compass(d, *fr.p1(30.45, 42.10), R=80)
        scale_bar(d, fr, W-900, 150, 100)
    img, _ = render(fr, [(bulg, BULGARIA_GREEN, 0.52), (epirus, EPIRUS_ORANGE, 0.55),
                         (latin, LATIN_RED, EVENT_DENS), (nicaea, NICAEA_BLUE, 0.88)],
                    seed=12043, draw_overlay=draw)
    out = {"selat": save(img, "selat-thrace-600km-1206"), "ukur": fr.measure()}
    out["ukur"].update({
        "panah_konstantinopel_nicaea_px_1280": round(holder["panjang_panah_px_3840"]/3, 1),
        "catatan": "wash negara penerus = poligon Cliopatria 1206 (beat 1204 memakai "
                   "wilayah ini, pola paket A); panah = jalur pengungsi ke Nicaea"})
    return out

if __name__ == "__main__":
    import sys
    semua = {"r1": build_r1, "rute": build_rute, "selat": build_selat}
    pilih = sys.argv[1:] or list(semua)
    hasil = {}
    if os.path.exists(os.path.join(BASE, "ukur-uji90.json")):
        with open(os.path.join(BASE, "ukur-uji90.json")) as f:
            hasil = json.load(f)
    for k in pilih:
        hasil[k] = semua[k]()
    with open(os.path.join(BASE, "ukur-uji90.json"), "w") as f:
        json.dump(hasil, f, indent=2, ensure_ascii=False)
    print(json.dumps(hasil, indent=2, ensure_ascii=False))
