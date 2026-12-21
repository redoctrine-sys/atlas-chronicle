"""Engine: Terrarium DEM -> flat watercolour relief on parchment. Sea = paper (world v4 rule)."""
import json, math, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
from shapely.geometry import shape, box, Point, LineString, Polygon, MultiPolygon
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
# Override with env vars: MAP_DATA (geojson + fonts), MAP_TILES (terrarium/{z}/{x}/{y}.png root), MAP_OUT (output dir)
DATA = os.environ.get('MAP_DATA', os.path.join(HERE, 'data'))
TILES = os.environ.get('MAP_TILES', os.path.join(HERE, 'terrarium'))
OUT = os.environ.get('MAP_OUT', os.path.join(HERE, 'out'))
os.makedirs(OUT, exist_ok=True)

MW, MH = 1120, 622          # map area in final frame
S = int(os.environ.get('MAP_S', 2))   # supersample
W, H = int(os.environ.get('MAP_W', MW * S)), int(os.environ.get('MAP_H', MH * S))   # working size (block engine: 2352x1323, S=1)

SEAM_PX = 16   # work px (not x S): max thickness of a DEM-seam ridge that may separate a deep pocket from its sea
DEEP_SEA_KEEP = True   # land_mask: deep-water components are sea whatever their size (False = pre-2026-12-18 behaviour, QA comparison only)
CARVE_DEFAULT = []   # [(lonlat polyline, width_km)] narrow straits the DEM grid closes (Bosphorus, Golden Horn); the block engine fills it from config style.carve_straits

PAPER = np.array([236, 226, 204], float)
SEA = np.array([234, 223, 201], float)      # sampled from world v4
INK = (52, 40, 30)
SEPIA = (110, 90, 68)

def font(size, bold=False, italic=False, sc=False):
    if sc:
        f = ImageFont.truetype(os.path.join(DATA, 'AlegreyaSC-Bold.ttf'), int(size))
        return f
    p = 'Alegreya-Italic-VF.ttf' if italic else 'Alegreya-VF.ttf'
    f = ImageFont.truetype(os.path.join(DATA, p), int(size))
    f.set_variation_by_name(('Bold Italic' if bold else 'Italic') if italic else ('Bold' if bold else 'Regular'))
    return f

# ---------------------------------------------------------------- DEM
TILE_URL = 'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png'   # AWS Terrain Tiles (Terrarium), public
def fetch_tile(z, x, y):
    import urllib.request
    p = os.path.join(TILES, str(z), str(x), f'{y}.png')
    if os.path.exists(p) and os.path.getsize(p) > 0 and open(p,'rb').read(8) == b'\x89PNG\r\n\x1a\n': return p  # tile korup diunduh ulang
    os.makedirs(os.path.dirname(p), exist_ok=True)
    for k in range(12):
        try:
            data = urllib.request.urlopen(urllib.request.Request(TILE_URL.format(z=z, x=x, y=y), headers={'User-Agent': 'atlas-engine-tile-fetch'}), timeout=30).read()
            open(p, 'wb').write(data); return p
        except Exception:
            import time; time.sleep(2+k)
    # fallback: JANGAN cache tile kosong (korup permanen + darat jadi laut); mosaic mengisi dari tetangga
    print(f'WARN tile {z}/{x}/{y} tidak tersedia, diisi dari tetangga, tidak di-cache')
    return None
def load_mosaic(z, x0, x1, y0, y1):
    from concurrent.futures import ThreadPoolExecutor
    nx, ny = x1 - x0 + 1, y1 - y0 + 1
    m = np.zeros((ny * 256, nx * 256), np.float32)
    n = 2 ** z
    with ThreadPoolExecutor(8) as ex: list(ex.map(lambda t: fetch_tile(z, t[0] % n, t[1]), [(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]))
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            _tp=os.path.join(TILES, str(z), str(x % n), f'{y}.png')
            im = cv2.imread(_tp, cv2.IMREAD_COLOR) if os.path.exists(_tp) else None
            if im is None:
                m[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = np.nan; continue
            r, g, b = im[..., 2].astype(np.float32), im[..., 1].astype(np.float32), im[..., 0].astype(np.float32)
            m[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = r * 256 + g + b / 256 - 32768
    if np.isnan(m).any():  # isi tile hilang dari rata-rata tetangga valid (bukan elevasi 0)
        _v=m[~np.isnan(m)]; m[np.isnan(m)] = float(np.median(_v)) if len(_v) else 0.0
    return m

DEEP_M = 20.0; DEPRESSION_M = 200.0   # QA: water deeper than DEEP_M must never be land; a basin whose floor stays above -DEPRESSION_M and that does not reach the frame edge is a land depression (Qattara -133, Danakil, Turpan), not sea
def sea_as_land(land, elev, S_=None):
    """bool mask: land pixels sitting on deep sea (blurred DEM < -20 m, component floor < -200 m or reaching the frame edge); coast hairlines (< ~4 work px) are ignored."""
    S_ = S_ or S
    g = ndi.gaussian_filter(elev, 2.0 * S_); neg = g < -DEEP_M; lab, n = ndi.label(neg)
    if not n: return np.zeros(neg.shape, bool)
    gmin = ndi.minimum(g, lab, range(1, n + 1)); rim = np.zeros(neg.shape, bool); rim[0, :] = rim[-1, :] = rim[:, 0] = rim[:, -1] = True
    touch = set(np.unique(lab[rim & neg]).tolist()) - {0}
    sea_like = [i for i in range(1, n + 1) if gmin[i - 1] < -DEPRESSION_M or i in touch]
    bad = (land & np.isin(lab, sea_like)).astype(np.uint8)
    return cv2.morphologyEx(bad, cv2.MORPH_OPEN, np.ones((4 * S_ + 1, 4 * S_ + 1), np.uint8)) > 0


class View:
    def __init__(self, z, x0, y0, mosaic, center_lonlat, crop_w):
        self.z, self.x0, self.y0, self.mos = z, x0, y0, mosaic
        cw = crop_w
        ch = cw * H / W
        cx, cy = self.mpx(*center_lonlat)
        cx = min(max(cx - cw / 2, 0), mosaic.shape[1] - cw)
        cy = min(max(cy - ch / 2, 0), mosaic.shape[0] - ch)
        self.cx, self.cy, self.cw, self.ch = int(cx), int(cy), int(cw), int(ch)
        self.k = W / self.cw
        self.lat0 = center_lonlat[1]
        self.mpp = 156543.03392 * math.cos(math.radians(self.lat0)) / (2 ** z) / self.k   # metres per working px
        _src = mosaic[self.cy:self.cy + self.ch, self.cx:self.cx + self.cw]
        _cub = cv2.resize(_src, (W, H), interpolation=cv2.INTER_CUBIC)
        # Anti-ringing (2026-12-18, B1-16 trees in the Adriatic): blank Terrarium tiles (constant 0, no bathymetry) next to deep-sea tiles make the cubic
        # resample overshoot to small POSITIVE values along the seam; that thin ridge split one sea into pieces each under land_mask's 3 % rule,
        # so the pieces were read as land and got trees. Bilinear is monotonic: where it says sea (<=0) the cubic result must not flip to land.
        _lin = cv2.resize(_src, (W, H), interpolation=cv2.INTER_LINEAR)
        self.elev = np.where((_lin <= 0) & (_cub > 0), _lin, _cub).astype(np.float32)
        # lon/lat bbox of view
        self.bbox = self.lonlat_bbox()

    def mpx(self, lon, lat):
        lon = np.asarray(lon, float); lat = np.asarray(lat, float)
        n = 2 ** self.z * 256
        x = (lon + 180) / 360 * n - self.x0 * 256
        y = (1 - np.arcsinh(np.tan(np.radians(lat))) / math.pi) / 2 * n - self.y0 * 256
        return x, y

    def proj(self, lon, lat):
        x, y = self.mpx(lon, lat)
        return (x - self.cx) * self.k, (y - self.cy) * self.k

    def unproj(self, px, py):
        n = 2 ** self.z * 256
        mx = px / self.k + self.cx + self.x0 * 256
        my = py / self.k + self.cy + self.y0 * 256
        lon = mx / n * 360 - 180
        lat = np.degrees(np.arctan(np.sinh(math.pi * (1 - 2 * my / n))))
        return lon, lat

    def lonlat_bbox(self):
        a = self.unproj(0, H); b = self.unproj(W, 0)
        return (float(a[0]), float(a[1]), float(b[0]), float(b[1]))

    def km_to_px(self, km):  # working px
        return km * 1000 / self.mpp

    def land_mask(self, seeds, carve=None):
        carve = list(carve or []) + [(pts, max(2.0, self.km_to_px(wkm)) / S) for pts, wkm in CARVE_DEFAULT]   # block config style.carve_straits: width in km -> px of THIS view, never under 2 working px
        e = ndi.gaussian_filter(self.elev, 1.2 * S)
        neg = e <= 0.0
        lab, n = ndi.label(neg)
        keep = set()
        for lon, lat in seeds:
            x, y = self.proj(lon, lat)
            xi, yi = int(x), int(y)
            if 0 <= xi < W and 0 <= yi < H and lab[yi, xi] > 0:
                keep.add(lab[yi, xi])
        sizes = ndi.sum(neg, lab, range(1, n + 1))
        for i, s in enumerate(sizes, 1):
            if s > 0.03 * W * H:
                keep.add(i)
        if n and DEEP_SEA_KEEP:   # deep water is sea whatever its size (2026-12-18): a sea cut by the frame edge or by a DEM seam is small in view but never a lake
            emin = ndi.minimum(e, lab, range(1, n + 1))
            rim = np.zeros(neg.shape, bool); rim[0, :] = rim[-1, :] = rim[:, 0] = rim[:, -1] = True
            touch = set(np.unique(lab[rim & neg]).tolist()) - {0}
            for i, m_ in enumerate(emin, 1):
                if m_ < -200 or (i in touch and m_ < -20):
                    keep.add(i)
        if n and DEEP_SEA_KEEP and keep:   # pockets cut off by a thin DEM seam ridge (blank-tile edge): any sub-sea-level component within SEAM_PX of kept sea and below -20 m is the same sea. Qattara-type land depressions are far from the sea and stay land.
            if 'emin' not in dir(): emin = ndi.minimum(e, lab, range(1, n + 1))
            k_ = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * SEAM_PX + 1, 2 * SEAM_PX + 1))
            for _ in range(2):
                near = cv2.dilate(np.isin(lab, list(keep)).astype(np.uint8), k_) > 0
                hit = set(np.unique(lab[near & neg]).tolist()) - {0}
                add = {i for i in hit if i not in keep and emin[i - 1] < -20}
                if not add: break
                keep |= add
        sea = np.isin(lab, list(keep)) if keep else np.zeros_like(neg)
        land = (~sea).astype(np.float32)
        land = cv2.GaussianBlur(land, (0, 0), 1.4 * S)
        land = land > 0.5
        if carve:   # cartographic generalisation: open narrow straits that the DEM grid closes
            cm = np.zeros((H, W), np.uint8)
            for pts, wpx in carve:
                x, y = self.proj(np.array([p[0] for p in pts]), np.array([p[1] for p in pts]))
                cv2.polylines(cm, [np.stack([x, y], 1).astype(np.int32)], False, 255, int(wpx * S))
            land &= cm == 0
        return land

# ---------------------------------------------------------------- paper / relief / tint
def noise(sigma, seed, shape=(H, W)):
    rng = np.random.default_rng(seed)
    n = rng.standard_normal(shape).astype(np.float32)
    n = cv2.GaussianBlur(n, (0, 0), sigma)
    return n / (n.std() + 1e-6)

def paper_texture(seed=7, amp=1.0):
    t = 1 + amp * (0.010 * noise(1.2, seed) + 0.016 * noise(9, seed + 1) + 0.022 * noise(60, seed + 2))
    rng = np.random.default_rng(seed + 3)
    rows = cv2.GaussianBlur(rng.standard_normal((H, 1)).astype(np.float32), (0, 0), 0.8)
    t += 0.004 * np.repeat(rows / (rows.std() + 1e-6), W, axis=1)   # faint horizontal laid lines like world v4
    return t[..., None]

RAMP = [(0, (190, 195, 152)), (120, (182, 186, 142)), (350, (172, 168, 125)),
        (800, (160, 146, 108)), (1600, (150, 130, 100)), (3000, (196, 186, 170)), (4200, (232, 228, 220))]

def hypso(e, ramp=None):
    ramp = ramp or RAMP
    xs = [r[0] for r in ramp]
    out = np.zeros(e.shape + (3,), np.float32)
    for c in range(3):
        out[..., c] = np.interp(e, xs, [r[1][c] for r in ramp])
    return out

def hillshade(elev, mpp, ex, sigma):
    e = cv2.GaussianBlur(elev.astype(np.float32), (0, 0), sigma) * ex
    gy, gx = np.gradient(e, mpp)
    nz = 1.0 / np.sqrt(1 + gx * gx + gy * gy)
    nx, ny = -gx * nz, -gy * nz
    hs = np.zeros_like(e)
    for az, alt, w in ((315, 42, 0.62), (10, 38, 0.23), (250, 55, 0.15)):
        a, h = math.radians(az), math.radians(alt)
        lx, ly, lz = math.sin(a) * math.cos(h), -math.cos(a) * math.cos(h), math.sin(h)
        hs += w * (nx * lx + ny * ly + nz * lz)
    return hs

def relief_factor(hs, land, target_pct):
    """factor = 1 + g*(hs-mean); g chosen so that std(factor over land)*100 == target_pct."""
    s = hs[land].std()
    g = (target_pct / 100.0) / max(s, 1e-6)
    f = 1 + g * (hs - hs[land].mean())
    return f.astype(np.float32), float(np.std(f[land]) * 100)

# ---------------------------------------------------------------- vector helpers
def chaikin(pts, it=2):
    for _ in range(it):
        if len(pts) < 3: break
        p = np.asarray(pts)
        q = 0.75 * p[:-1] + 0.25 * p[1:]
        r = 0.25 * p[:-1] + 0.75 * p[1:]
        new = np.empty((2 * len(q), 2)); new[0::2] = q; new[1::2] = r
        pts = np.vstack([p[:1], new, p[-1:]])
    return np.asarray(pts)

def geoms_of(g):
    if g.is_empty: return []
    if isinstance(g, Polygon): return [g]
    if isinstance(g, MultiPolygon): return list(g.geoms)
    return [x for x in getattr(g, 'geoms', []) if isinstance(x, (Polygon, MultiPolygon)) for x in geoms_of(x)]

def rings_px(view, geom, smooth=True):
    """exterior+interior rings of polygon geometry in working px."""
    out = []
    for p in geoms_of(geom):
        for ring in [p.exterior] + list(p.interiors):
            c = np.array(ring.coords)
            x, y = view.proj(c[:, 0], c[:, 1])
            pts = np.stack([x, y], 1)
            if smooth and len(pts) > 3:
                seg = np.hypot(*np.diff(pts, axis=0).T).mean()
                if seg > 4: pts = chaikin(pts, 2)
            out.append(pts)
    return out

def poly_mask(view, geom, ss=3):
    """anti-aliased polygon mask: drawn at ss x resolution from the vector polygon, area-downsampled (no raster stair-steps)."""
    im = Image.new('L', (W * ss, H * ss), 0)
    d = ImageDraw.Draw(im)
    for p in geoms_of(geom):
        c = np.array(p.exterior.coords); x, y = view.proj(c[:, 0], c[:, 1])
        ex = chaikin(np.stack([x, y], 1), 2) if len(x) > 3 else np.stack([x, y], 1)
        d.polygon([(a * ss, b * ss) for a, b in ex], fill=255)
        for ring in p.interiors:
            c = np.array(ring.coords); x, y = view.proj(c[:, 0], c[:, 1])
            hp = chaikin(np.stack([x, y], 1), 2) if len(x) > 3 else np.stack([x, y], 1)
            d.polygon([(a * ss, b * ss) for a, b in hp], fill=0)
    a = cv2.resize(np.asarray(im), (W, H), interpolation=cv2.INTER_AREA)
    return a.astype(np.float32) / 255

def dashed(draw, pts, dash, gap, fill, width):
    pts = np.asarray(pts, float)
    if len(pts) < 2: return
    seg = np.hypot(*np.diff(pts, axis=0).T)
    cum = np.concatenate([[0], np.cumsum(seg)])
    total = cum[-1]
    s = 0.0
    while s < total:
        e = min(s + dash, total)
        i0 = np.searchsorted(cum, s, 'right') - 1
        i1 = np.searchsorted(cum, e, 'right') - 1
        seq = [np.interp(s, cum, pts[:, 0]), np.interp(s, cum, pts[:, 1])]
        poly = [tuple(seq)]
        for i in range(i0 + 1, i1 + 1):
            poly.append(tuple(pts[i]))
        poly.append((np.interp(e, cum, pts[:, 0]), np.interp(e, cum, pts[:, 1])))
        draw.line(poly, fill=fill, width=width)
        s += dash + gap

def text_tracked(draw, xy, txt, fnt, fill, track=0, anchor='mm', stroke=0, stroke_fill=None):
    widths = [draw.textlength(c, font=fnt) for c in txt]
    total = sum(widths) + track * (len(txt) - 1)
    x, y = xy
    if anchor[0] == 'm': x -= total / 2
    elif anchor[0] == 'r': x -= total
    for c, w in zip(txt, widths):
        draw.text((x, y), c, font=fnt, fill=fill, anchor='l' + anchor[1], stroke_width=stroke, stroke_fill=stroke_fill)
        x += w + track
    return total

def text_w(fnt, txt, track=0):
    d = ImageDraw.Draw(Image.new('L', (4, 4)))
    return sum(d.textlength(c, font=fnt) for c in txt) + track * (len(txt) - 1)

# ---------------------------------------------------------------- data
def load_clio():
    d = json.load(open(os.path.join(DATA, 'clio1204.json'), encoding='utf8'))
    out = []
    for f in d['features']:
        p = f['properties']
        name = p['Name'].replace('�', 'i')
        out.append(dict(name=name, member=p['MemberOf'].replace('�', 'i'), geom=shape(f['geometry'])))
    return out

def load_rivers(names):
    d = json.load(open(os.path.join(DATA, 'ne_10m_rivers_lake_centerlines.geojson'), encoding='utf8'))
    out = []
    for f in d['features']:
        n = (f['properties'].get('name') or '')
        if n in names:
            out.append((n, shape(f['geometry'])))
    return out

def normandy_geom():
    d = json.load(open(os.path.join(DATA, 'ne_10m_admin_1_states_provinces.geojson'), encoding='utf8'))
    gs = [shape(f['geometry']) for f in d['features'] if f['properties']['admin'] == 'France'
          and f['properties']['name'] in ('Manche', 'Calvados', 'Eure', 'Seine-Maritime', 'Orne')]
    return unary_union(gs).buffer(0.02).buffer(-0.02)
