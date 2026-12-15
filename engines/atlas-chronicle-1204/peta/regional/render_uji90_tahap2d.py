#!/usr/bin/env python3
"""Render uji tahap 2d (vonis Skipper 2026-12-14): gerak TANPA garis
rute dan TANPA panah penunjuk; pasukan = formasi blok-kotak kecil
berpanji runcing ke atas, jumlah blok = skala kekuatan relatif
(1 blok = 1 kompi/banier, legenda di frame; bukan klaim jumlah
orang persis karena angka kronik tak pasti). Armada = rantai kapal
tanpa garis. Panji tokoh lebih kecil, meruncing ke atas. Basis 2c:

2026-12-14). Berkas 2b tidak diubah; 29 still DITAHAN.
1 V078 sorot Gaillard, Rouen label kecil, tiang tidak mencoret ikon.
2 Peristiwa tiap kalimat V076/V106/V042. 3 Senyap Falaise/Caen
7,5dtk kepungan melingkar, nama>=3dtk, panji sesudah jatuh, tanpa
token ruas Falaise-Caen. 4 Zara utuh di frame. 5 Gate tabrakan
SEMUA elemen, sampel 2fps, pengecualian hanya yang menyatu.
6 Evreux/Vexin biru sejak Le Goulet 1200 kecuali kantong Gaillard
(aset -2c). 7 Armada sebelum tirai. Saduran gambar 4-5 Skipper:
pita panah kurva meruncing darat, bintang emas hanya Gaillard,
blok formasi menghadap kota, inset orientasi memudar, kapal
perisai arah tangen. Semua elemen baru ikut gate."""
import hashlib, json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_peta_regional_uji90 as R
import bangun_aset_uji90 as B
BASE = os.path.dirname(os.path.abspath(__file__))
PROD = os.path.dirname(os.path.dirname(BASE))
OUT = os.path.join(PROD, "uji90-aset-20261213")
TMP = "/tmp/uji90-tahap2d"; os.makedirs(TMP, exist_ok=True)
FPS = 30; INK, HALO = R.INK, R.HALO
SUB_BG = (38, 30, 22); CREAM = (246, 239, 222); GOLD = (212, 160, 60)
SEPIA = (110, 78, 48); RED_PIN = (150, 20, 40)
BLUE = R.FRANCE_BLUE; TERRA = R.VENICE_TERRA; PURPLE = R.BYZ_PURPLE

# ---------- pencatatan elemen + geometri gate ----------
ELEMENTS = []; RECORD_T = [None]; FRAME_ELS = []
def _rect_poly(box):
    x0, y0, x1, y1 = box
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def _seg_poly(p1, p2, width):
    vx, vy = p2[0]-p1[0], p2[1]-p1[1]; L = math.hypot(vx, vy) or 1.0
    nx, ny = -vy/L*width/2, vx/L*width/2
    return [(p1[0]+nx, p1[1]+ny), (p2[0]+nx, p2[1]+ny),
            (p2[0]-nx, p2[1]-ny), (p1[0]-nx, p1[1]-ny)]
def _clip_poly(poly, x0=0, y0=0, x1=1280, y1=623):
    """Potong poligon elemen garis ke area peta terlihat (di atas
    pita subtitle): geometri tercatat = yang benar-benar terlihat."""
    def clip_edge(pts, inside, inter):
        out = []
        for i in range(len(pts)):
            cur, prv = pts[i], pts[i-1]
            if inside(cur):
                if not inside(prv): out.append(inter(prv, cur))
                out.append(cur)
            elif inside(prv):
                out.append(inter(prv, cur))
        return out
    def lerp_pt(a, b, u): return (a[0]+(b[0]-a[0])*u, a[1]+(b[1]-a[1])*u)
    poly = clip_edge(poly, lambda p: p[1] <= y1,
                     lambda a, b: lerp_pt(a, b, (y1-a[1])/(b[1]-a[1] or 1)))
    poly = clip_edge(poly, lambda p: p[1] >= y0,
                     lambda a, b: lerp_pt(a, b, (y0-a[1])/(b[1]-a[1] or 1)))
    poly = clip_edge(poly, lambda p: p[0] >= x0,
                     lambda a, b: lerp_pt(a, b, (x0-a[0])/(b[0]-a[0] or 1)))
    poly = clip_edge(poly, lambda p: p[0] <= x1,
                     lambda a, b: lerp_pt(a, b, (x1-a[0])/(b[0]-a[0] or 1)))
    return poly
def record(name, box=None, seg=None, poly=None, alpha=255):
    if alpha <= 40: return
    if poly is None:
        poly = _seg_poly(seg[0], seg[1], seg[2]) if seg else _rect_poly(box)
    poly = [(float(x), float(y)) for x, y in poly]
    if name.split(":")[0] in ("rute", "sungai", "pita", "tiang"):
        poly = _clip_poly(poly)
        if len(poly) < 3: return
    FRAME_ELS.append((name, poly))
    if RECORD_T[0] is not None:
        ELEMENTS.append((RECORD_T[0], name, poly))
def _sat_overlap(pa, pb, tol=0.5):
    for poly in (pa, pb):
        for i in range(len(poly)):
            x1, y1 = poly[i]; x2, y2 = poly[(i+1) % len(poly)]
            ax, ay = -(y2-y1), x2-x1; L = math.hypot(ax, ay)
            if L < 1e-9: continue
            ax, ay = ax/L, ay/L
            da = [x*ax+y*ay for x, y in pa]; db = [x*ax+y*ay for x, y in pb]
            if max(da) <= min(db)+tol or max(db) <= min(da)+tol: return False
    return True
def _poly_bbox(poly):
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    return (min(xs), min(ys), max(xs), max(ys))
# Pengecualian HANYA yang menyatu: (a) kapal di atas rutenya;
# (b) cincin-ikon kota sama; (c) tiang-perisai/pelat panji sendiri;
# (d) blok kepungan mengelilingi cincin kotanya; (e) blok pangkal
# pita menyatu pita berangkatnya; (f) kepala pita di cincin target.
def _exception(n1, n2):
    k1 = n1.split(":")[0]; k2 = n2.split(":")[0]
    key1 = n1.split(":", 1)[1] if ":" in n1 else ""
    key2 = n2.split(":", 1)[1] if ":" in n2 else ""
    pair = {k1, k2}
    if pair == {"kapal", "rute"}: return "a"
    if pair == {"cincin", "ikon"} and key1 == key2: return "b"
    if pair in ({"tiang", "perisai"}, {"tiang", "pelat-panji"},
                {"perisai", "pelat-panji"}) and key1 == key2: return "c"
    if pair == {"blok", "cincin"} and key1.split("-")[0] == key2.split("-")[0]:
        return "d"
    if pair == {"blok-pangkal", "pita"} and \
            key1.split("-")[0] == key2.split("-")[0]: return "e"
    if pair == {"pita", "cincin"} and \
            key1.split("-")[0] == key2.split("-")[0]: return "f"
    if pair in ({"blok-gerak", "cincin"}, {"blok-gerak", "ikon"}) and \
            key1.split("-")[0] == key2.split("-")[0]:
        return "f2 formasi berhenti di tepi cincin targetnya"
    if k1 == k2 and k1 in ("pita", "rute", "sungai") and \
            key1.rsplit("-", 1)[0] == key2.rsplit("-", 1)[0]:
        return "g-segmen-elemen-sama"
    return None
def check_collisions(samples):
    tabrakan, terpotong, jenis = [], [], {}
    for tt in sorted(samples):
        els = samples[tt]
        for name, poly in els:
            jenis[name.split(":")[0]] = jenis.get(name.split(":")[0], 0) + 1
            x0, y0, x1, y1 = _poly_bbox(poly)
            if name.split(":")[0] in ("rute", "sungai", "pita", "tiang"):
                continue
            if x0 < -0.5 or y0 < -0.5 or x1 > 1280.5 or y1 > 720.5:
                terpotong.append({"t": tt, "elemen": name,
                                  "kotak": [round(v) for v in (x0, y0, x1, y1)]})
        for i in range(len(els)):
            bi = _poly_bbox(els[i][1])
            for j in range(i+1, len(els)):
                bj = _poly_bbox(els[j][1])
                if bi[2] <= bj[0] or bj[2] <= bi[0] or bi[3] <= bj[1] \
                        or bj[3] <= bi[1]: continue
                if _exception(els[i][0], els[j][0]): continue
                if _sat_overlap(els[i][1], els[j][1]):
                    tabrakan.append({"t": tt, "a": els[i][0], "b": els[j][0]})
    return tabrakan, terpotong, jenis

# ---------- VO + still #9 v2 ----------
man = json.load(open(os.path.join(PROD, "vo-v3192/manifest.json")))
VO = {r["id"]: r for r in man["baris"]}
def vo_dur(i): return VO[i]["durasi_dtk"]
USELESS_STILL = os.path.join(PROD, "still-v3192-baru/still-09-useless-mouths.png")
_still_md5 = hashlib.md5(open(USELESS_STILL, "rb").read()).hexdigest()
_still_v2 = os.path.join(PROD, "still-v3192-baru/still-09-useless-mouths-v2.png")
STILL_IS_V2 = os.path.exists(_still_v2) and \
    hashlib.md5(open(_still_v2, "rb").read()).hexdigest() == _still_md5
print("still useless-mouths md5", _still_md5, "== v2:", STILL_IS_V2)

# ---------- aset 2c ----------
fr_seine = R.Frame(0.55, 49.35, 1100); fra = R.Frame(22.0, 40.6, 2100)
_aset = json.load(open(os.path.join(BASE, "aset-2c.json")))
route_px = [tuple(p) for p in _aset["spline_px_kanvas"]]
print("gate smooth:", json.dumps(_aset.get("gate_smooth_spline")))
def make_dists(fr):
    lon, lat = fr.lonlat_grid()
    return {c: np.hypot((lon-lo)*111.32*math.cos(math.radians(la)),
                        (lat-la)*110.57)
            for c, (lo, la) in B.CITIES.items()
            if c in ("Gaillard", "Falaise", "Caen", "Rouen")}
class MapCanvas:
    """Kanvas Seine + biru radial tepi bernoise (bukan jangka)."""
    def __init__(self):
        red = Image.open(os.path.join(BASE, "seine-kanvas1100km-merah-2c.png")).convert("RGB")
        blue = Image.open(os.path.join(BASE, "seine-kanvas1100km-biru-2c.png")).convert("RGB")
        norm = np.asarray(Image.open(os.path.join(BASE, "mask-normandia-seine-2c.png"))) > 0
        self.fr, self.km = fr_seine, 1100
        self.red = np.asarray(red.resize((1920, 1080), Image.LANCZOS))
        self.blue = np.asarray(blue.resize((1920, 1080), Image.LANCZOS))
        self.norm = norm[::2, ::2]
        self.norm_er = ndimage.binary_erosion(self.norm, iterations=3)
        self.dist = {c: d[::2, ::2] for c, d in make_dists(fr_seine).items()}
        rng = np.random.default_rng(1204); self.noise = {}
        for c in self.dist:
            n = ndimage.gaussian_filter(rng.standard_normal(self.norm.shape), sigma=26)
            self.noise[c] = (n/(np.abs(n).max() or 1)).astype(np.float32)
        self.cache = {}; self.blue_px = 0
    def comp(self, radii):
        key = tuple(round(radii.get(c, 0.0), 1)
                    for c in ("Gaillard", "Falaise", "Caen", "Rouen"))
        if key in self.cache:
            img, self.blue_px = self.cache[key]; return img
        blue = np.zeros_like(self.norm)
        for c, r in radii.items():
            if r > 0:
                amp = {"Gaillard": 0.13, "Falaise": 0.20,
                        "Caen": 0.13, "Rouen": 0.18}[c]
                blue |= self.dist[c] <= r*(1+amp*self.noise[c])
        blue &= self.norm
        comp = np.where(blue[..., None], self.blue, self.red).astype(np.uint8)
        if blue.any() and not blue.all():
            er2 = ndimage.binary_erosion(blue, iterations=2)
            er6 = ndimage.binary_erosion(blue, iterations=6)
            rim = er2 & ~er6 & self.norm_er
            comp[rim] = (np.asarray((170, 205, 255), np.uint8)*0.55 +
                         comp[rim]*0.45).astype(np.uint8)
            edge = blue & ~er2 & self.norm_er
            comp[edge] = (np.asarray((16, 34, 96), np.uint8)*0.8 +
                          comp[edge]*0.2).astype(np.uint8)
        img = Image.fromarray(comp); self.blue_px = int(blue.sum())
        if len(self.cache) > 240: self.cache.clear()
        self.cache[key] = (img, self.blue_px); return img
CV = MapCanvas()
arm_w = Image.open(os.path.join(BASE, "armada-kanvas2100km-2c.png")).convert("RGB").resize((1920, 1080), Image.LANCZOS)
INSET_SRC = Image.open(os.path.join(BASE, "seine-kanvas1100km-merah-2c.png")).convert("RGB")

# ---------- kamera + easing ----------
def cam_box(fr, center, frame_km, canvas_km):
    cx, cy = fr.p1(*center); cx, cy = cx/2, cy/2
    cw = frame_km/canvas_km*1920; ch = cw*623/1280
    x0 = min(max(cx-cw/2, 0), 1920-cw); y0 = min(max(cy-ch/2, 0), 1080-ch)
    return (x0, y0, x0+cw, y0+ch)
def crop_map(canvas_img, fr, center, frame_km, canvas_km):
    box = cam_box(fr, center, frame_km, canvas_km)
    return canvas_img.crop([round(v) for v in box]).resize((1280, 623), Image.LANCZOS), box
def lonlat_xy(fr, box, lon, lat):
    x, y = fr.p1(lon, lat)
    return ((x/2-box[0])*1280/(box[2]-box[0]), (y/2-box[1])*623/(box[3]-box[1]))
def ease(u):
    u = min(max(u, 0.0), 1.0); return u*u*(3-2*u)
def lerp(a, b, u): return a+(b-a)*u
def lerp2(a, b, u): return (lerp(a[0], b[0], u), lerp(a[1], b[1], u))
def ramp(tt, t0, t1): return ease((tt-t0)/(t1-t0)) if t1 > t0 else float(tt >= t0)
def trap(u, acc=0.15, dec=0.20):
    """Profil kecepatan trapesium: akselerasi 15%, cruise, deselerasi
    20% durasi; puncak 1/(1-(acc+dec)/2)=1,21x rata-rata. Satu jam
    gerak untuk kamera, garis, dan token."""
    u = min(max(u, 0.0), 1.0)
    vp = 1.0/(1-(acc+dec)/2)
    if u < acc: return vp*u*u/(2*acc)
    if u > 1-dec:
        w = 1-u; return 1-vp*w*w/(2*dec)
    return vp*(acc/2+(u-acc))
def trap_speed(u, acc=0.15, dec=0.20):
    vp = 1.0/(1-(acc+dec)/2)
    if u < 0 or u > 1: return 0.0
    if u < acc: return vp*u/acc
    if u > 1-dec: return vp*(1-u)/dec
    return vp

# ---------- tanggal + subtitle ----------
def date_box(d, date_text, family):
    f = R.font(40)
    while d.textlength(date_text, font=f) > 300 and f.size > 24:
        f = R.font(f.size-4)
    fw = d.textlength(family, font=R.font(17, "sans-bold"))
    return (1256-max(d.textlength(date_text, font=f), fw), 6, 1258, 92), f
def draw_date(d, date_text, family, strip_col, alpha=255):
    box, f = date_box(d, date_text, family)
    d.text((1256, 10), date_text, font=f, fill=INK+(alpha,), anchor="ra",
           stroke_width=2, stroke_fill=HALO+(min(alpha, 235),))
    d.text((1256, 62), family, font=R.font(17, "sans-bold"),
           fill=INK+(alpha,), anchor="ra", stroke_width=2,
           stroke_fill=HALO+(min(alpha, 235),))
    fw = d.textlength(family, font=R.font(17, "sans-bold"))
    d.rectangle([1256-fw, 86, 1256, 90], fill=strip_col+(alpha,))
    record("tanggal", box=box, alpha=alpha); return box
def draw_subtitle(d, text):
    d.rectangle([0, 623, 1280, 720], fill=SUB_BG+(255,))
    d.line([0, 623, 1280, 623], fill=SEPIA+(255,), width=2)
    record("subtitle", box=(0, 623, 1280, 720))
    if text:
        f = R.font(27, "sans-bold"); lines = B.wrap(d, text, f, 1120)[:2]
        y0 = 671-(len(lines)-1)*17
        for i, ln in enumerate(lines):
            d.text((640, y0+i*34), ln, font=f, fill=CREAM+(255,), anchor="mm")
def base_frame(map1280):
    img = Image.new("RGBA", (1280, 720), SUB_BG+(255,))
    img.paste(map1280.convert("RGBA"), (0, 0)); return img

# ---------- label wilayah/laut/kota kecil (overlay, declutter) ----------
def _spaced_width(d, text, f, spacing):
    return sum(d.textlength(c, font=f) for c in text) + spacing*(len(text)-1)
def label_box(d, x, y, text, size, spacing, kind="serif-bold"):
    f = R.font(size, kind); w = _spaced_width(d, text, f, spacing)
    return (x-w/2-4, y-size*0.62, x+w/2+4, y+size*0.62), f, w
def draw_spaced(d, x, y, text, size, spacing, fill, alpha, kind="serif-bold",
                stroke=None):
    box, f, w = label_box(d, x, y, text, size, spacing, kind)
    cx = x-w/2
    for ch in text:
        d.text((cx, y), ch, font=f, fill=fill+(alpha,), anchor="lm",
               stroke_width=3, stroke_fill=(stroke or HALO)+(min(alpha, 235),))
        cx += d.textlength(ch, font=f)+spacing
    return box
def declutter_ok(box, avoid_polys):
    """Label hanya tampil utuh di frame dan tidak menimpa elemen
    lain (panel/tanggal/inset/panji/pita/rute/kapal)."""
    if box[0] < 6 or box[1] < 6 or box[2] > 1274 or box[3] > 617:
        return False
    poly = _rect_poly(box)
    for ap in avoid_polys:
        ab = _poly_bbox(ap)
        if ab[2] <= box[0] or box[2] <= ab[0] or ab[3] <= box[1] \
                or box[3] <= ab[1]: continue
        if _sat_overlap(poly, ap): return False
    return True
def draw_region_labels(d, fr, box, km, labels, avoid, alpha_scale=1.0):
    """labels: (teks, lon, lat, warna, stroke, jenis)"""
    size = int(max(15, min(32, 30*620/km)))
    avoid = avoid+[p for n, p in FRAME_ELS
                   if not n.startswith("label-kanvas")]
    for text, lo, la, col, stroke, kind in labels:
        x, y = lonlat_xy(fr, box, lo, la)
        spacing = size*0.34
        lbox, _, _ = label_box(d, x, y, text, size, spacing, kind)
        if not declutter_ok(lbox, avoid): continue
        a = int(235*alpha_scale)
        draw_spaced(d, x, y, text, size, spacing, col, a, kind, stroke)
        record("label-kanvas:"+text, box=lbox, alpha=a)
SEINE_LABELS = [
    ("NORMANDY", 0.45, 48.62, HALO, (70, 20, 30), "serif-bold"),
    ("FRANCE", 2.75, 48.55, HALO, (20, 44, 110), "serif-bold"),
    ("BRITTANY", -2.7, 48.22, HALO, (90, 24, 34), "serif-bold"),
    ("ANJOU", -0.55, 47.42, HALO, (80, 14, 28), "serif-bold"),
    ("ENGLISH CHANNEL", -3.4, 50.2, R.OCEAN_LBL, HALO, "serif-italic"),
]
ARMADA_LABELS = [
    ("ADRIATIC", 15.55, 42.30, R.OCEAN_LBL, HALO, "serif-italic"),
    ("AEGEAN", 26.3, 36.15, R.OCEAN_LBL, HALO, "serif-italic"),
    ("BYZANTINE EMPIRE", 26.5, 42.35, (80, 32, 92), HALO, "serif-bold"),
]

# ---------- ikon kota, cincin, pelat, label kecil ----------
def draw_icon_glyph(d, x, y, kind, s, alpha):
    c = CREAM+(alpha,); w = max(2, round(4*s))
    if kind == "kastel":
        d.rectangle([x-13*s, y-3*s, x+13*s, y+13*s], outline=c, width=w)
        for dx in (-13, -5, 4):
            d.rectangle([x+dx*s, y-13*s, x+(dx+7)*s, y-3*s], fill=c)
        d.rectangle([x-3*s, y+3*s, x+3*s, y+13*s], fill=c)
    elif kind == "katedral":   # Rouen: dua menara + spire (bukan home)
        for dx in (-13, 5):
            d.rectangle([x+dx*s, y-8*s, x+(dx+8)*s, y+14*s], outline=c, width=w)
            d.polygon([(x+(dx-2)*s, y-8*s), (x+(dx+4)*s, y-17*s),
                       (x+(dx+10)*s, y-8*s)], fill=c)
        d.rectangle([x-5*s, y+2*s, x+5*s, y+14*s], outline=c, width=w)
        d.polygon([(x-6*s, y+2*s), (x, y-14*s), (x+6*s, y+2*s)], fill=c)
        d.line([x, y-14*s, x, y-19*s], fill=c, width=w)
    elif kind == "kubah":      # Konstantinopel: kubah + salib
        d.arc([x-13*s, y-8*s, x+13*s, y+12*s], 180, 360, fill=c, width=w)
        d.line([x-13*s, y+2*s, x+13*s, y+2*s], fill=c, width=w)
        d.rectangle([x-11*s, y+2*s, x+11*s, y+14*s], outline=c, width=w)
        d.line([x, y-8*s, x, y-17*s], fill=c, width=w)
        d.line([x-4*s, y-13*s, x+4*s, y-13*s], fill=c, width=w)
    elif kind == "jangkar":
        d.ellipse([x-5*s, y-16*s, x+5*s, y-6*s], outline=c, width=w)
        d.line([x, y-6*s, x, y+14*s], fill=c, width=w)
        d.line([x-11*s, y-1*s, x+11*s, y-1*s], fill=c, width=w)
        d.arc([x-14*s, y-3*s, x+14*s, y+18*s], 20, 160, fill=c, width=w)
        d.polygon([(x-14*s, y+5*s), (x-6*s, y+5*s), (x-13*s, y+13*s)], fill=c)
        d.polygon([(x+14*s, y+5*s), (x+6*s, y+5*s), (x+13*s, y+13*s)], fill=c)
    else:                      # menara (Caen)
        d.rectangle([x-10*s, y-6*s, x+10*s, y+14*s], outline=c, width=w)
        d.polygon([(x-14*s, y-6*s), (x, y-18*s), (x+14*s, y-6*s)], fill=c)
        d.rectangle([x-3*s, y+5*s, x+3*s, y+14*s], fill=c)
def draw_city(d, x, y, name, col, alpha=255, scale=1.0, icon="menara",
              ring_age=None, ring_col=None, ring_r=None):
    """Ikon cakram 44px*scale + cincin mengembang sekali bila disebut."""
    if alpha <= 0: return
    if ring_age is not None:
        ra = alpha
        if ring_age > 3.0:
            ra = int(alpha*max(0.0, 1-(ring_age-3.0)/0.8))
        if ring_r is not None:
            r, ra = ring_r, alpha
        else:
            r = (26+10*ease(min(ring_age/0.8, 1.0)))*max(scale, 0.8)
        if ra > 0:
            rc = ring_col or (250, 244, 224)
            d.ellipse([x-r, y-r, x+r, y+r], outline=(52, 40, 28, ra), width=7)
            d.ellipse([x-r, y-r, x+r, y+r], outline=rc+(ra,), width=4)
            octagon = [(x+r*math.cos(k*math.pi/4), y+r*math.sin(k*math.pi/4))
                       for k in range(8)]
            record("cincin:"+name, poly=octagon, alpha=ra)
    rr = 22*scale
    d.ellipse([x-rr-2, y-rr-2, x+rr+2, y+rr+2], fill=HALO+(alpha,))
    d.ellipse([x-rr, y-rr, x+rr, y+rr], fill=col+(alpha,),
              outline=(52, 40, 28, alpha), width=3)
    draw_icon_glyph(d, x, y, icon, scale, alpha)
    record("ikon:"+name, box=(x-rr, y-rr, x+rr, y+rr), alpha=alpha)
def draw_pin(d, x, y, name, col, alpha=255, r=8):
    if alpha <= 0: return
    d.ellipse([x-r-3, y-r-3, x+r+3, y+r+3], fill=HALO+(min(alpha, 235),))
    d.ellipse([x-r, y-r, x+r, y+r], fill=col+(alpha,),
              outline=HALO+(alpha,), width=2)
    record("pin:"+name, box=(x-r-3, y-r-3, x+r+3, y+r+3), alpha=alpha)
def plate_box(d, x, y, text, anchor, dx, dy, size=26):
    f = R.font(size, "sans-bold"); tw = d.textlength(text, font=f)
    px, py = x+dx, y+dy; hh = round(size*0.73)
    if anchor == "lm": box = [px, py-hh, px+tw+24, py+hh]
    elif anchor == "rm": box = [px-tw-24, py-hh, px, py+hh]
    else: box = [px-tw/2-12, py-hh, px+tw/2+12, py+hh]
    return box
def draw_plate(d, x, y, text, anchor, dx, dy, alpha=255, rec=None):
    if alpha <= 0: return None
    box = plate_box(d, x, y, text, anchor, dx, dy)
    d.rounded_rectangle(box, radius=7, fill=(34, 26, 18, int(alpha*0.92)),
                        outline=GOLD+(alpha,), width=2)
    d.text(((box[0]+box[2])/2, y+dy), text, font=R.font(26, "sans-bold"),
           fill=CREAM+(alpha,), anchor="mm")
    record(rec or ("pelat:"+text), box=box, alpha=alpha)
    return box
def draw_small_label(d, x, y, text, anchor, dx, dy, alpha=255, avoid=None):
    """Label kota kecil (Rouen di V078, Paris, Zara, Konstantinopel)."""
    if alpha <= 0: return None
    f = R.font(22, "sans-bold"); tw = d.textlength(text, font=f)
    px, py = x+dx, y+dy
    if anchor == "lm": box = (px, py-14, px+tw, py+14)
    elif anchor == "rm": box = (px-tw, py-14, px, py+14)
    else: box = (px-tw/2, py-14, px+tw/2, py+14)
    if avoid is not None and not declutter_ok(box, avoid): return None
    d.text((px, py), text, font=f, fill=INK+(alpha,), anchor=anchor,
           stroke_width=3, stroke_fill=HALO+(min(alpha, 240),))
    record("label-kota:"+text, box=box, alpha=alpha)
    return box

# ---------- panji heraldik ----------
def banner_geom(d, x, y, name, dx, dy, start_off=42):
    bx, by = x+dx, y+dy
    shield = (bx-15, by-24, bx+15, by+20)
    plate = plate_box(d, bx, by-40, name, "mm", 0, 0, size=20)
    # tiang mulai di tepi ikon kota (tidak mencoret ikon)
    vx, vy = bx-x, (by+22)-y; L = math.hypot(vx, vy) or 1
    start = (x+vx/L*start_off, y+vy/L*start_off)
    return bx, by, shield, plate, (start, (bx, by+22))
def draw_banner(d, x, y, name, col, alpha=255, dx=86, dy=-92,
                emblem="lili", tilt=0.0, start_off=42):
    if alpha <= 0: return None
    bx, by, shield, plate, tiang = banner_geom(d, x, y, name, dx, dy,
                                               start_off)
    # lapisan perisai+pelat agar bisa tumbang (tilt derajat)
    lay = Image.new("RGBA", (360, 220), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay); ox, oy = 180-bx, 150-by
    # panji kecil meruncing ke atas (ujung runcing di puncak)
    pts = [(bx+ox, by-24+oy), (bx+15+ox, by-9+oy), (bx+15+ox, by+8+oy),
           (bx+ox, by+20+oy), (bx-15+ox, by+8+oy), (bx-15+ox, by-9+oy)]
    ld.polygon(pts, fill=col+(alpha,), outline=GOLD+(alpha,), width=3)
    cx, cy = bx+ox, by+oy
    if emblem == "lili":
        ld.polygon([(cx, cy-13), (cx+4, cy-3), (cx-4, cy-3)], fill=GOLD+(alpha,))
        ld.ellipse([cx-9, cy-6, cx-2, cy+3], fill=GOLD+(alpha,))
        ld.ellipse([cx+2, cy-6, cx+9, cy+3], fill=GOLD+(alpha,))
        ld.rectangle([cx-6, cy+4, cx+6, cy+6], fill=GOLD+(alpha,))
        ld.polygon([(cx-3, cy+6), (cx+3, cy+6), (cx, cy+13)], fill=GOLD+(alpha,))
    elif emblem == "venesia":
        # singa bersayap St. Markus skematis: sayap emas, halo, buku
        ld.polygon([(cx-12, cy+7), (cx+10, cy-13), (cx+12, cy-4),
                    (cx-3, cy+10)], fill=GOLD+(alpha,))
        ld.polygon([(cx-12, cy+1), (cx+6, cy-12), (cx+7, cy-6),
                    (cx-6, cy+6)], fill=(240, 200, 100, alpha))
        ld.ellipse([cx-5, cy-9, cx+4, cy-1], outline=CREAM+(alpha,), width=3)
        ld.ellipse([cx-3, cy-7, cx+1, cy-3], fill=CREAM+(alpha,))
        ld.rectangle([cx-9, cy+4, cx+9, cy+12], fill=CREAM+(alpha,),
                     outline=INK+(alpha,), width=2)
        ld.line([cx, cy+4, cx, cy+12], fill=INK+(alpha,), width=2)
    else:  # mahkota + salib (Alexios / Alexios V)
        ld.polygon([(cx-9, cy+6), (cx-9, cy-6), (cx-4, cy+0), (cx, cy-9),
                    (cx+4, cy+0), (cx+9, cy-6), (cx+9, cy+6)],
                   fill=GOLD+(alpha,), outline=INK+(alpha,), width=2)
        ld.rectangle([cx-9, cy+6, cx+9, cy+9], fill=GOLD+(alpha,),
                     outline=INK+(alpha,), width=2)
        ld.line([cx, cy-9, cx, cy-14], fill=CREAM+(alpha,), width=3)
        ld.line([cx-3, cy-12, cx+3, cy-12], fill=CREAM+(alpha,), width=3)
    f = R.font(20, "sans-bold"); tw = ld.textlength(name, font=f)
    pbox = [cx-tw/2-10, cy-40-15, cx+tw/2+10, cy-40+15]
    ld.rounded_rectangle(pbox, radius=7, fill=(34, 26, 18, int(alpha*0.92)),
                         outline=GOLD+(alpha,), width=2)
    ld.text((cx, cy-40), name, font=f, fill=CREAM+(alpha,), anchor="mm")
    if tilt:
        lay = lay.rotate(tilt, resample=Image.BILINEAR, center=(180, 150))
    d.line([tiang[0], tiang[1]], fill=INK+(alpha,), width=3)
    record("tiang:"+name, seg=(tiang[0], tiang[1], 5), alpha=alpha)
    d._image.alpha_composite(lay, (int(bx-180), int(by-150)))
    # kotak tercatat membesar saat tumbang (aproksimasi jujur)
    grow = abs(math.sin(math.radians(tilt)))*70
    record("perisai:"+name, box=(shield[0]-grow, shield[1]-grow*0.4,
                                 shield[2]+grow, shield[3]+grow*0.4), alpha=alpha)
    record("pelat-panji:"+name, box=(plate[0]-grow, plate[1]-grow*0.4,
                                     plate[2]+grow, plate[3]+grow*0.4), alpha=alpha)
    return shield, plate

# ---------- bintang bentrokan emas (hanya Gaillard) ----------
def draw_star(d, x, y, name, alpha=255, r=16):
    if alpha <= 0: return None
    pts = []
    for k in range(16):
        ang = k*math.pi/8 - math.pi/2
        rr = r if k % 2 == 0 else r*0.45
        pts.append((x+rr*math.cos(ang), y+rr*math.sin(ang)))
    d.polygon(pts, fill=(240, 190, 60, alpha), outline=INK+(alpha,), width=2)
    d.ellipse([x-4, y-4, x+4, y+4], fill=CREAM+(alpha,))
    record("bintang:"+name, box=(x-r, y-r, x+r, y+r), alpha=alpha)
    return (x-r, y-r, x+r, y+r)

# ---------- blok formasi kepungan menghadap kota ----------
SIEGE_ANGLES = [-175, -105, -78, 0, 35, 70, 105, 140]  # celah NW Rouen, NE panji
def draw_siege_blocks(d, x, y, city, col, prog, alpha=255, radius=None,
                      angles=None):
    """Barisan blok warna pihak menghadap kota; muka depan (aksen
    emas) ke arah pusat. prog 0..1 garis menutup."""
    if alpha <= 0 or prog <= 0: return []
    r = radius if radius is not None else lerp(74, 58, ease(prog))
    boxes = []
    for i, deg in enumerate(angles or SIEGE_ANGLES):
        ang = math.radians(deg)
        cx, cy = x+r*math.cos(ang), y+r*math.sin(ang)*0.82
        # arah hadap = ke pusat kota; blok tangensial 30x14
        fx, fy = x-cx, y-cy; L = math.hypot(fx, fy) or 1; fx, fy = fx/L, fy/L
        tx, ty = -fy, fx
        hw, hh = 10, 7
        corners = [(cx+tx*hw+fx*hh, cy+ty*hw+fy*hh),
                   (cx-tx*hw+fx*hh, cy-ty*hw+fy*hh),
                   (cx-tx*hw-fx*hh, cy-ty*hw-fy*hh),
                   (cx+tx*hw-fx*hh, cy+ty*hw-fy*hh)]
        assert (fx*(x-cx)+fy*(y-cy)) > 0   # hadap wajib ke kota
        d.polygon(corners, fill=col+(alpha,), outline=INK+(alpha,), width=2)
        d.line([corners[0], corners[1]], fill=GOLD+(alpha,), width=4)
        # emblem panji runcing di muka blok, ujung ke kota (1 blok =
        # 1 banier); di dalam blok agar tidak bertumpuk blok lain
        d.polygon([(cx+fx*5, cy+fy*5), (cx-fx*3+tx*4, cy-fy*3+ty*4),
                   (cx-fx*3-tx*4, cy-fy*3-ty*4)],
                  fill=GOLD+(alpha,), outline=INK+(alpha,), width=1)
        record(f"blok:{city}-{i}", poly=corners, alpha=alpha)
        boxes.append(_poly_bbox(corners))
    return boxes

# ---------- pita panah kurva meruncing (pasukan darat) ----------
def _bezier(p0, p1, p2, n=60):
    pts = []
    for i in range(n+1):
        u = i/n
        pts.append(((1-u)**2*p0[0]+2*(1-u)*u*p1[0]+u*u*p2[0],
                    (1-u)**2*p0[1]+2*(1-u)*u*p1[1]+u*u*p2[1]))
    return pts
def ribbon_geom(p_from, p_to, bend=0.18, stop=46):
    """Geometri pita: pangkal di p_from, kepala berhenti stop px
    sebelum pusat kota target (di tepi cincin)."""
    vx, vy = p_to[0]-p_from[0], p_to[1]-p_from[1]
    L = math.hypot(vx, vy) or 1; ux, uy = vx/L, vy/L
    tip = (p_to[0]-ux*stop, p_to[1]-uy*stop)
    mid = ((p_from[0]+tip[0])/2, (p_from[1]+tip[1])/2)
    ctrl = (mid[0]-uy*L*bend, mid[1]+ux*L*bend)
    return _bezier(p_from, ctrl, tip), tip
# Skala satuan: 1 blok = 1 kompi/banier. Jumlah blok sebanding
# kekuatan RELATIF antar pasukan di film; BUKAN klaim jumlah orang
# (angka pasukan kronik 1203-04 tidak pasti, tidak diklaim persis).
FORCE_BLOCKS = {"Philip": 8}   # pasukan utama Philip, tetap 8 blok
def draw_unit_legend(d, kind="blok", alpha=255):
    """Legenda skala satuan, strip gelap kiri bawah di atas subtitle."""
    txt = ("1 block = 1 company \u00b7 relative strength" if kind == "blok"
           else "1 ship = 1 squadron \u00b7 relative strength")
    f = R.font(19, "sans-bold"); tw = d.textlength(txt, font=f)
    box = (18, 578, 18+58+tw+16, 612)
    if alpha <= 40: return _rect_poly(box)
    d.rounded_rectangle(box, radius=6, fill=(34, 26, 18, int(alpha*0.92)),
                        outline=GOLD+(alpha,), width=2)
    if kind == "blok":
        for i in range(2):
            bx = 32+i*20
            d.rectangle([bx, 590, bx+14, 604], fill=BLUE+(alpha,),
                        outline=HALO+(alpha,), width=1)
            d.polygon([(bx+7, 580), (bx+12, 590), (bx+2, 590)],
                      fill=BLUE+(alpha,), outline=HALO+(alpha,), width=1)
    else:
        d.polygon([(30, 600), (58, 600), (50, 608), (36, 608)],
                  fill=TERRA+(alpha,), outline=HALO+(alpha,), width=1)
        d.polygon([(44, 582), (44, 600), (56, 600)], fill=CREAM+(alpha,),
                  outline=INK+(alpha,), width=1)
    d.text((76, 595), txt, font=f, fill=CREAM+(alpha,), anchor="lm")
    record("legenda:satuan-"+kind, box=box, alpha=alpha)
    return _rect_poly(box)
def _path_point(pts, dist):
    acc = 0.0
    for k in range(len(pts)-1):
        sg = math.hypot(pts[k+1][0]-pts[k][0], pts[k+1][1]-pts[k][1])
        if acc+sg >= dist:
            u = (dist-acc)/sg if sg else 0
            p = lerp2(pts[k], pts[k+1], u)
            vx, vy = pts[k+1][0]-pts[k][0], pts[k+1][1]-pts[k][1]
            L = math.hypot(vx, vy) or 1
            return p, (vx/L, vy/L)
        acc += sg
    vx, vy = pts[-1][0]-pts[-2][0], pts[-1][1]-pts[-2][1]
    L = math.hypot(vx, vy) or 1
    return pts[-1], (vx/L, vy/L)
def draw_marching_blocks(d, p_from, p_to, key, col, prog, alpha=255,
                         bend=0.18, stop=84, n_blocks=8):
    """Gerak pasukan TANPA garis rute dan TANPA panah: formasi
    n_blocks kotak-kotak kecil warna pihak (jumlah = skala kekuatan
    relatif, 1 blok = 1 kompi) berpanji kecil meruncing ke atas,
    berjalan menyusuri jalur tak terlihat, muka depan emas searah
    hadap. Formasi berhenti stop px sebelum pusat kota target."""
    if alpha <= 0 or prog <= 0: return []
    pts, tip = ribbon_geom(p_from, p_to, bend, stop)
    total = sum(math.hypot(pts[k+1][0]-pts[k][0], pts[k+1][1]-pts[k][1])
                for k in range(len(pts)-1))
    center, (ux, uy) = _path_point(pts, total*trap(prog))
    nx, ny = -uy, ux
    cols = 4; rows = math.ceil(n_blocks/cols)
    polys = []
    for i in range(n_blocks):
        r_, c_ = divmod(i, cols)
        # baris depan (r_=0) paling dekat target
        along = (rows-1-r_)*19 - (rows-1)*19/2
        lat = (c_-(cols-1)/2)*19
        cx = center[0]+ux*along+nx*lat
        cy = center[1]+uy*along+ny*lat
        hw = 7.5
        corners = [(cx+ux*hw+nx*hw, cy+uy*hw+ny*hw),
                   (cx+ux*hw-nx*hw, cy+uy*hw-ny*hw),
                   (cx-ux*hw-nx*hw, cy-uy*hw-ny*hw),
                   (cx-ux*hw+nx*hw, cy-uy*hw+ny*hw)]
        d.polygon(corners, fill=col+(alpha,), outline=INK+(alpha,), width=2)
        d.line([corners[0], corners[1]], fill=GOLD+(alpha,), width=4)
        # emblem panji meruncing ke atas di muka tiap blok
        d.polygon([(cx, cy-5), (cx+4, cy+4), (cx-4, cy+4)],
                  fill=GOLD+(alpha,), outline=INK+(alpha,), width=1)
        record(f"blok-gerak:{key}-{i}", poly=corners, alpha=alpha)
        polys.append(corners)
    return polys

# ---------- sungai Seine menyala ----------
SEINE_LL = [(2.352, 48.857), (2.22, 48.92), (2.05, 48.98), (1.95, 49.02),
            (1.80, 49.08), (1.68, 49.04), (1.58, 49.14), (1.48, 49.20),
            (1.403, 49.238), (1.32, 49.30), (1.22, 49.34), (1.16, 49.40),
            (1.099, 49.443), (1.00, 49.44), (0.88, 49.47), (0.72, 49.44),
            (0.55, 49.45), (0.38, 49.42), (0.22, 49.46), (0.11, 49.49)]
def river_polys(box, prog, gaps):
    pts = [lonlat_xy(fr_seine, box, lo, la) for lo, la in SEINE_LL]
    seg = [math.hypot(pts[k+1][0]-pts[k][0], pts[k+1][1]-pts[k][1])
           for k in range(len(pts)-1)]
    total = sum(seg); grown = total*min(prog, 1.0)
    out, acc = [], 0.0
    for k, sg in enumerate(seg):
        if acc >= grown: break
        end = pts[k+1] if acc+sg <= grown else \
            lerp2(pts[k], pts[k+1], (grown-acc)/sg)
        # celah di sekitar ikon kota (sungai lewat di bawah ikon)
        steps = max(1, int(sg//14))
        for s_ in range(steps):
            a = lerp2(pts[k], end, s_/steps); b = lerp2(pts[k], end, (s_+1)/steps)
            mid = ((a[0]+b[0])/2, (a[1]+b[1])/2)
            if any(math.hypot(mid[0]-gx, mid[1]-gy) < 50 for gx, gy in gaps):
                continue
            out.append((a, b))
        acc += sg
    return out
def draw_river(d, box, prog, gaps, alpha=255):
    polys = []
    for a, b in river_polys(box, prog, gaps):
        d.line([a, b], fill=(250, 240, 200, int(alpha*0.85)), width=9)
        d.line([a, b], fill=(120, 180, 220, alpha), width=4)
        polys.append(_seg_poly(a, b, 10))
    for i, poly in enumerate(polys):
        record(f"sungai:seine-{i}", poly=poly, alpha=alpha)
    return polys

# ---------- inset orientasi ----------
def draw_inset(img, d, center, km, alpha):
    if alpha <= 40: return None
    iw, ih, ix, iy = 224, 130, 18, 16
    thumb = INSET_SRC.resize((iw, ih), Image.LANCZOS).convert("RGBA")
    # kotak frame aktif di thumbnail (kanvas Seine 1100km)
    box = cam_box(fr_seine, center, km, 1100)
    sx, sy = iw/1920, ih/1080
    td = ImageDraw.Draw(thumb)
    td.rectangle([box[0]*sx, box[1]*sy, box[2]*sx, box[3]*sy],
                 outline=(200, 40, 40, 255), width=3)
    lay = Image.new("RGBA", (1280, 720), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    ld.rectangle([ix-4, iy-4, ix+iw+4, iy+ih+4], fill=(34, 26, 18, 235),
                 outline=GOLD+(255,), width=2)
    lay.alpha_composite(thumb, (ix, iy))
    if alpha < 255:
        arr = np.asarray(lay).copy()
        arr[:, :, 3] = (arr[:, :, 3]*alpha/255).astype(np.uint8)
        lay = Image.fromarray(arr, "RGBA")
    img.alpha_composite(lay)
    record("inset:orientasi", box=(ix-4, iy-4, ix+iw+4, iy+ih+4), alpha=alpha)
    return (ix-4, iy-4, ix+iw+4, iy+ih+4)

# ---------- armada: rute kurva + kapal perisai arah tangen ----------
route_work = [(x/2, y/2) for x, y in route_px]
def arrow_frame_pts(box):
    return [((x-box[0])*1280/(box[2]-box[0]),
             (y-box[1])*623/(box[3]-box[1])) for x, y in route_work]
_box2050 = cam_box(fra, (21.6, 40.9), 2050, 2100)
_path = np.asarray(arrow_frame_pts(_box2050))
_seg = np.hypot(np.diff(_path[:, 0]), np.diff(_path[:, 1]))
ARROW_LEN = float(_seg.sum())
ARROW_DUR = 5.56
print(f"rute armada {ARROW_LEN:.0f}px frame @km2050, tumbuh {ARROW_DUR}dtk")
SHIP_PX = 44
def _route_at(box, s_px):
    """Titik + tangen rute pada jarak s_px dari Zara (px frame)."""
    pts = np.asarray(arrow_frame_pts(box), float)
    seg = np.hypot(np.diff(pts[:, 0]), np.diff(pts[:, 1]))
    cum = np.concatenate([[0], np.cumsum(seg)])
    s_px = min(max(s_px, 0), cum[-1])
    x = float(np.interp(s_px, cum, pts[:, 0]))
    y = float(np.interp(s_px, cum, pts[:, 1]))
    j = min(np.searchsorted(cum, s_px+36), len(pts)-1)
    i = max(np.searchsorted(cum, s_px-36)-1, 0)
    ang = math.atan2(pts[j, 1]-pts[i, 1], pts[j, 0]-pts[i, 0])
    return (x, y), ang, float(cum[-1])
def draw_ship(img, x, y, ang, alpha):
    """Token kapal perisai: lambung runcing searah tangen rute,
    layar segitiga + panji Venesia kecil."""
    s = SHIP_PX
    ship = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    sd = ImageDraw.Draw(ship); c = s/2
    # lambung perisai runcing ke kanan (arah hadap +x sebelum putar)
    sd.polygon([(c+18, c+6), (c-14, c+12), (c-18, c+2), (c-14, c-6),
                (c+8, c-2)], fill=TERRA+(alpha,), outline=INK+(alpha,), width=2)
    sd.line([c-4, c+4, c-4, c-18], fill=INK+(alpha,), width=3)
    sd.polygon([(c-4, c-18), (c-4, c+2), (c+12, c+2)],
               fill=CREAM+(alpha,), outline=INK+(alpha,), width=2)
    sd.polygon([(c-4, c-14), (c-4, c+2), (c-15, c+2)],
               fill=(232, 190, 90, alpha), outline=INK+(alpha,), width=2)
    # panji kecil meruncing ke atas di puncak tiang
    sd.polygon([(c-4, c-22), (c+2, c-13), (c-10, c-13)], fill=TERRA+(alpha,),
               outline=INK+(alpha,), width=1)
    # kapal tegak (miring maks 10 derajat): tidak terbaca panah penunjuk
    ship = ship.rotate(-math.sin(ang)*10, resample=Image.BILINEAR,
                       center=(c, c))
    img.alpha_composite(ship, (int(x-c), int(y-c)))
def draw_route_ships(img, d, box, frac, alpha=255, ship_alpha=None):
    """Armada bergerak TANPA garis rute dan TANPA kepala panah:
    rantai 6 token kapal (1 kapal = 1 skuadron, skala relatif)
    berlayar menyusuri jalur laut tak terlihat, arah hadap tangen.
    Return ([], kotak kapal, posisi kapal terdepan, tangen)."""
    if ship_alpha is None: ship_alpha = alpha
    pts = np.asarray(arrow_frame_pts(box), float)
    seg = np.hypot(np.diff(pts[:, 0]), np.diff(pts[:, 1]))
    cum = np.concatenate([[0], np.cumsum(seg)]); total = cum[-1]
    s_head_max = total-64.0
    head_s = lerp(110.0, s_head_max, trap(frac)) if frac < 1 else s_head_max
    ships = []; lead = None; tang = 0.0
    if ship_alpha > 0:
        for i in range(6):
            ss_ship = head_s-34-i*70
            if ss_ship < 112: continue
            (sx, sy), ang, _ = _route_at(box, ss_ship)
            draw_ship(img, sx, sy, ang, ship_alpha)
            sbox = (sx-SHIP_PX/2, sy-SHIP_PX/2, sx+SHIP_PX/2, sy+SHIP_PX/2)
            record(f"kapal:{i}", box=sbox, alpha=ship_alpha)
            ships.append(sbox)
            if lead is None: lead, tang = (sx, sy), ang
    if lead is None:
        lead, tang, _ = _route_at(box, head_s)
    return [], ships, lead, tang

# ---------- panel still V106 + still useless (crop per kalimat) ----------
s39 = Image.open(os.path.join(
    PROD, "segmen-04/still/s39-v081-gaillard-jatuh-1204.png")).convert("RGB")
PH = Image.open(USELESS_STILL).convert("RGB")
def crop_frac(img, fx, aspect=600/450):
    """Crop jendela aspek panel, posisi mendatar fx 0..1."""
    cw = int(img.height*aspect)
    if cw >= img.width:
        ch = int(img.width/aspect); y = (img.height-ch)//2
        return img.crop((0, y, img.width, y+ch))
    x = int((img.width-cw)*fx)
    return img.crop((x, 0, x+cw, img.height))
def draw_panel(img, d, fx, alpha, slide):
    px, py, pw, ph = 24, 72, 600, 450
    lay = Image.new("RGBA", (1280, 720), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    ld.rectangle([px+7, py+9, px+pw+7, py+ph+9], fill=(30, 22, 14, 150))
    lay = lay.filter(ImageFilter.GaussianBlur(6))
    pp = crop_frac(s39, fx).resize((pw, ph), Image.LANCZOS).convert("RGBA")
    pd = ImageDraw.Draw(pp, "RGBA")
    pd.rectangle([0, 0, pw-1, ph-1], outline=SEPIA+(255,), width=3)
    pd.text((pw-12, ph-10), "AI generated", font=R.font(15, "sans-bold"),
            fill=CREAM+(200,), anchor="rb", stroke_width=2,
            stroke_fill=(30, 22, 14, 200))
    off = int(46*(1-slide))
    lay.alpha_composite(pp, (px-off, py))
    if alpha < 1:
        arr = np.asarray(lay).copy()
        arr[:, :, 3] = (arr[:, :, 3]*alpha).astype(np.uint8)
        lay = Image.fromarray(arr, "RGBA")
    img.alpha_composite(lay)
    record("panel:v106", box=(px-off, py, px-off+pw, py+ph),
           alpha=int(255*alpha))
    return (px-off, py, px-off+pw, py+ph)

# ---------- linimasa 2c: armada SEBELUM tirai ----------
GAP = 0.5
segments, vo_place, cues = [], [], []
t = 0.0
def add_vo(ids, seg_name):
    global t
    t0 = t
    for i, vid in enumerate(ids):
        if i: t += GAP
        vo_place.append((vid, t))
        text = VO[vid]["teks"]; dur = vo_dur(vid)
        sents = [s.strip() for s in text.replace("·", " ").split(". ")
                 if s.strip()]
        sents = [s if s.endswith(".") else s+"." for s in sents]
        words = [max(len(s.split()), 1) for s in sents]
        ct = t
        for s, w in zip(sents, words):
            cd = dur*w/sum(words); cues.append((ct, ct+cd, s)); ct += cd
        t += dur
    segments.append((seg_name, t0, t)); return t0, t
add_vo(["V076", "V077", "V078"], "gaillard1203"); t += GAP
add_vo(["V079", "V080", "V080·2", "V080·3"], "useless")
segments.append(("hening", t, t+4.0)); t += 4.0
segments.append(("panah", t, t+ARROW_DUR)); t += ARROW_DUR
add_vo(["V042"], "armada")
segments.append(("tirai", t, t+4.0)); t += 4.0
segments.append(("kembali", t, t+2.0)); t += 2.0
add_vo(["V106"], "v106")
segments.append(("senyap", t, t+7.5)); t += 7.5
add_vo(["V107"], "v107")
add_vo(["V108"], "v108")
segments.append(("ekor", t, t+1.2)); t += 1.2
TOTAL = t
SEG = {n: (a, b) for n, a, b in segments}
print("linimasa:", [(n, round(a, 1), round(b, 1)) for n, a, b in segments],
      "total", round(TOTAL, 2))
def subtitle_at(tt):
    for a, b, s in cues:
        if a <= tt < b: return s
    return None
RADII = {"Gaillard": 27.0, "Falaise": 84.0, "Caen": 94.0, "Rouen": 62.0}
CITY_ICON = {"Gaillard": "kastel", "Falaise": "kastel", "Caen": "menara",
             "Rouen": "katedral"}
ARM_CITIES = {"Zara": (15.231, 44.119), "Constantinople": (28.978, 41.008)}

# ---------- adegan Seine ----------
def seine_frame(center, km, radii, date_text, strip, subtitle, draw_fn,
                inset_alpha=0, show_date=True):
    FRAME_ELS.clear()
    m, box = crop_map(CV.comp(radii), fr_seine, center, km, 1100)
    img = base_frame(m); d = ImageDraw.Draw(img, "RGBA")
    avoid = [_rect_poly((0, 623, 1280, 720))]
    db, _ = date_box(d, date_text, "England–France")
    avoid.append(_rect_poly(db))
    if inset_alpha > 40:
        avoid.append(_rect_poly((14, 12, 250, 154)))
    draw_fn(img, d, box, avoid)
    if inset_alpha > 40:
        draw_inset(img, d, center, km, inset_alpha)
        d = ImageDraw.Draw(img, "RGBA")
    if show_date:
        draw_date(d, date_text, "England–France", strip)
    draw_subtitle(d, subtitle)
    return img.convert("RGB")
def xy(box, city): return lonlat_xy(fr_seine, box, *B.CITIES[city])

def scene_gaillard1203(tt, sub, show_date=True):
    a, b = SEG["gaillard1203"]
    v077 = a+vo_dur("V076")+GAP; v078 = v077+vo_dur("V077")+GAP
    # kamera: masuk taktis Seine, push 820->460 km
    u = ease((tt-a)/(b-a))
    center = lerp2((1.15, 49.25), (0.95, 49.38), u); km = lerp(820, 460, u)
    date = "Late summer 1203" if tt >= v078 else "1203"
    inset_a = int(255*ramp(tt, a, a+0.6)*(1-ramp(tt, a+3.4, a+4.4)))
    def draw(img, d, box, avoid):
        paris = xy(box, "Paris"); gaillard = xy(box, "Gaillard")
        rouen = xy(box, "Rouen")
        # --- V076: panji Philip di Paris + pita Paris->Gaillard tiba
        #     pada "one siege at a time" (~4,6 dtk) ---
        march_polys = []
        if tt < v077:
            prog = ramp(tt, a+1.0, a+4.6)
            # pangkal pita digeser NW dari Paris agar tidak menimpa pin
            base = (paris[0]-62, paris[1]-54)
            if prog > 0:
                march_polys = draw_marching_blocks(
                    d, base, gaillard, "Gaillard-paris", BLUE, prog,
                    alpha=int(255*(1-ramp(tt, v077-0.4, v077+0.4))),
                    bend=0.16)
            # panji Philip: di Paris, lalu mengikuti ujung pita
            if prog < 0.98:
                tip, _ = ribbon_geom(base, gaillard, 0.16)
                pts, _t = ribbon_geom(base, gaillard, 0.16)
                # posisi ujung tumbuh
                segl = [math.hypot(pts[k+1][0]-pts[k][0],
                                   pts[k+1][1]-pts[k][1])
                        for k in range(len(pts)-1)]
                grown = sum(segl)*ease(prog); acc = 0; tipxy = pts[0]
                for k, sg in enumerate(segl):
                    if acc+sg >= grown:
                        tipxy = lerp2(pts[k], pts[k+1],
                                      (grown-acc)/sg if sg else 0); break
                    acc += sg
                anchor = lerp2(paris, tipxy, ease(prog))
                dx, dy = lerp(64, 86, ease(prog)), lerp(-84, -92, ease(prog))
            else:
                anchor, dx, dy = gaillard, 86, -92
            ba = int(255*ramp(tt, a+0.2, a+0.9))
            draw_banner(d, anchor[0], anchor[1], "Philip", BLUE,
                        alpha=ba, dx=dx, dy=dy, emblem="lili",
                        start_off=62)
            avoid += march_polys
            # cincin target Gaillard saat pita tiba
            if tt >= a+4.4:
                draw_city(d, *gaillard, "Gaillard", RED_PIN, scale=0.8,
                          icon="kastel", ring_age=tt-(a+4.4))
            draw_pin(d, *paris, "Paris", BLUE)
            draw_small_label(d, *paris, "Paris", "lm", 16, 18, avoid=avoid)
            draw_pin(d, *rouen, "Rouen", RED_PIN)
            avoid.append(draw_unit_legend(d, "blok"))
            draw_region_labels(d, fr_seine, box, km, SEINE_LABELS, avoid)
            return
        # --- V077/V078: Gaillard sorot; Rouen ikon lalu label kecil
        gaillard_at = v077+1.5; rouen_at = v077+5.3
        river = 0.0
        if tt >= v077+1.8:
            river = ramp(tt, v077+1.8, v077+4.6)
        river_a = int(255*(1-ramp(tt, v078-0.6, v078+0.1)))
        if river > 0 and river_a > 40:
            avoid += draw_river(d, box, river, [gaillard, rouen, paris],
                                alpha=river_a)
        # blok kepungan menutup pada V078 "The siege began"
        if tt >= v078:
            draw_siege_blocks(d, *gaillard, "Gaillard", BLUE,
                              ramp(tt, v078, v078+2.0))
            draw_star(d, gaillard[0]+58, gaillard[1]+80, "Gaillard",
                      alpha=int(255*ramp(tt, v078+1.0, v078+1.6)))
        # ikon Gaillard besar + pelat (pelat geser barat saat blok tutup)
        if tt >= gaillard_at:
            plate_dx = lerp(-46, -104, ramp(tt, v078-0.7, v078))
            draw_city(d, *gaillard, "Gaillard", RED_PIN, icon="kastel",
                      ring_age=tt-gaillard_at)
            draw_plate(d, *gaillard, "Château Gaillard", "rm", plate_dx, 0)
        else:
            draw_pin(d, *gaillard, "Gaillard", RED_PIN)
        # Rouen: ikon+pelat saat disebut V077; label kecil saja V078
        if v077 <= tt < v078 and tt >= rouen_at:
            fade = 1-ramp(tt, v078-0.5, v078)
            draw_city(d, *rouen, "Rouen", RED_PIN, icon="katedral",
                      alpha=int(255*fade), ring_age=tt-rouen_at)
            draw_plate(d, *rouen, "Rouen", "rm", -46, -48,
                       alpha=int(255*fade))
        else:
            draw_pin(d, *rouen, "Rouen", RED_PIN)
            draw_small_label(d, *rouen, "Rouen", "rm", -16, -12, avoid=avoid)
        draw_pin(d, *paris, "Paris", BLUE)
        draw_small_label(d, *paris, "Paris", "lm", 16, 18, avoid=avoid)
        # panji Philip menetap NE Gaillard (tiang dari tepi ikon)
        draw_banner(d, *gaillard, "Philip", BLUE, dx=86, dy=-92,
                    emblem="lili")
        if tt >= v078: avoid.append(draw_unit_legend(d, "blok"))
        draw_region_labels(d, fr_seine, box, km, SEINE_LABELS, avoid)
    return seine_frame(center, km, {}, date, R.ANGEVIN_WINE, sub, draw,
                       inset_alpha=inset_a, show_date=show_date)

def scene_useless(tt, sub):
    a, b = SEG["useless"]
    # tiga bingkai crop dari still #9 v2 yang sama, geser per kelompok
    # kalimat: gerbang -> warga -> garis tombak (crop fx 0,15/0,5/0,85)
    lt = tt-a
    fx = 0.15+0.35*ramp(lt, 6.9, 8.4)+0.35*ramp(lt, 17.8, 19.3)
    scale = 1.0+0.06*ease(min(lt/(b-a), 1.0))
    crop = crop_frac(PH, fx, aspect=1280/623)
    im = crop.resize((round(1280*scale), round(623*scale)), Image.LANCZOS)
    x = (im.width-1280)//2; y = (im.height-623)//2
    still_fr = base_frame(im.crop((x, y, x+1280, y+623)))
    if lt < 1.3:   # tumbuh dari pin Gaillard di peta
        gu = ease(lt/1.3)
        map_fr = scene_gaillard1203(SEG["gaillard1203"][1]-0.01, None, show_date=False)
        img = map_fr.convert("RGBA")
        w = int(120+(1280-120)*gu); h = int(w*623/1280)
        small = still_fr.crop((0, 0, 1280, 623)).resize((w, h), Image.LANCZOS)
        img.paste(small, (int(700-w/2*gu-60*(1-gu)), int(330-h/2)),
                  small.convert("RGBA"))
        d = ImageDraw.Draw(img, "RGBA")
        draw_date(d, "Winter 1203", "England–France", R.ANGEVIN_WINE)
        draw_subtitle(d, sub)
        return img.convert("RGB")
    img = still_fr; d = ImageDraw.Draw(img, "RGBA")
    d.text((1264, 610), "AI generated", font=R.font(16, "sans-bold"),
           fill=CREAM+(190,), anchor="rb", stroke_width=2,
           stroke_fill=(30, 22, 14, 190))
    dark = 0.0
    if tt > b-2.0: dark = 0.55*ease(min((tt-(b-2.0))/2.0, 1.0))
    if tt >= b: dark = 0.55+0.35*ease((tt-b)/4.0)
    if dark > 0:
        img = Image.alpha_composite(
            img, Image.new("RGBA", (1280, 720), (10, 8, 6, int(255*dark))))
        d = ImageDraw.Draw(img, "RGBA")
    draw_date(d, "Winter 1203", "England–France", R.ANGEVIN_WINE)
    draw_subtitle(d, sub if tt < b else None)
    return img.convert("RGB")

def armada_frame(center, km, frac, date_text, sub, draw_fn):
    FRAME_ELS.clear()
    m, box = crop_map(arm_w, fra, center, km, 2100)
    img = base_frame(m); d = ImageDraw.Draw(img, "RGBA")
    avoid = [_rect_poly((0, 623, 1280, 720))]
    db, _ = date_box(d, date_text, "Crusade"); avoid.append(_rect_poly(db))
    draw_fn(img, d, box, avoid)
    d = ImageDraw.Draw(img, "RGBA")
    draw_date(d, date_text, "Crusade", TERRA)
    draw_subtitle(d, sub)
    return img.convert("RGB")

def scene_panah(tt):
    a, b = SEG["panah"]; lt = tt-a; frac = lt/(b-a); u = trap(frac)
    date = "June 1203" if frac > 0.72 else "April 1203"
    center = lerp2((22.3, 39.95), (23.6, 40.1), u); km = 2100
    def draw(img, d, box, avoid):
        zara = lonlat_xy(fra, box, *ARM_CITIES["Zara"])
        const = lonlat_xy(fra, box, *ARM_CITIES["Constantinople"])
        polys, ships, tip, tang = draw_route_ships(img, d, box, frac)
        d2 = ImageDraw.Draw(img, "RGBA")
        # Zara utuh di frame: ikon+nama, memudar sesudah armada pergi
        za = int(255*(1-ramp(lt, 1.6, 2.4)))
        if za > 40:
            draw_city(d2, *zara, "Zara", RED_PIN, icon="jangkar",
                      alpha=za, ring_age=lt, scale=0.8)
            draw_small_label(d2, *zara, "Zara", "lm", 34, 20, alpha=za)
        # Konstantinopel tujuan: ikon+cincin+nama saat armada dekat
        if frac > 0.78:
            ca = int(255*ramp(frac, 0.78, 0.9))
            draw_city(d2, *const, "Constantinople", RED_PIN, icon="kubah",
                      alpha=ca, ring_age=(frac-0.82)*(b-a))
            draw_small_label(d2, *const, "Constantinople", "lm", 70, 58,
                             alpha=ca, avoid=avoid+polys)
        else:
            draw_pin(d2, *const, "Constantinople", RED_PIN)
        # panji Dandolo mengikuti ujung armada, NE dari kapal terdepan
        ba = int(255*(1-ramp(frac, 0.78, 0.90)))
        if ba > 40:
            nx, ny = -math.sin(tang), math.cos(tang)
            if ny > 0: nx, ny = -nx, -ny   # sisi utara rute
            if tip[1] < 210: nx, ny = -nx, -ny  # dekat tepi atas: selatan
            anchor = ((ships[0][0]+ships[0][2])/2,
                      (ships[0][1]+ships[0][3])/2) if ships else tip
            draw_banner(d2, anchor[0], anchor[1], "Dandolo of Venice",
                        TERRA, alpha=ba,
                        dx=nx*128+math.cos(tang)*56,
                        dy=ny*128+math.sin(tang)*56,
                        emblem="venesia", start_off=30)
        avoid2 = avoid+polys+[_rect_poly(s) for s in ships]
        avoid2.append(draw_unit_legend(d2, "kapal"))
        draw_region_labels(d2, fra, box, km, ARMADA_LABELS, avoid2)
    return armada_frame(center, km, frac, date, None, draw)

def scene_armada_v042(tt, sub):
    a, b = SEG["armada"]; lt = tt-a; u = ease(lt/(b-a))
    # tanggal HANYA Jan/Feb 1204 (tanpa June 1203)
    date = "Jan 1204" if lt < 10.40 else "Feb 1204"
    center = lerp2((23.6, 40.1), (25.8, 41.0), u); km = lerp(2100, 1500, u)
    def draw(img, d, box, avoid):
        const = lonlat_xy(fra, box, *ARM_CITIES["Constantinople"])
        # kapal berlabuh memudar saat takhta berganti; rute meredup
        ship_a = int(255*(1-ramp(lt, 5.21, 6.5)))
        route_a = int(255*(1-ramp(lt, 4.0, 10.2)))
        polys, ships, tip, tang = draw_route_ships(
            img, d, box, 1.0, alpha=route_a, ship_alpha=ship_a)
        d2 = ImageDraw.Draw(img, "RGBA")
        # kalimat 1: Alexios tak mampu membayar -> panji Alexios naik
        # kalimat 2 (Jan, 5,21): panji Alexios TUMBANG, Alexios V naik
        # kalimat 3 (Feb, 10,40): cincin gelap merah, ikon menggelap
        if lt < 5.21:
            ba = int(255*ramp(lt, 0.2, 0.9))
            draw_banner(d2, *const, "Alexios", PURPLE, alpha=ba,
                        dx=-86, dy=-96, emblem="mahkota")
            ring_age, ring_col, ring_r = lt-0.2, None, None
            icon_col = RED_PIN
        elif lt < 10.40:
            fall = ramp(lt, 5.21, 6.4)
            if fall < 1:
                draw_banner(d2, *const, "Alexios", PURPLE,
                            alpha=int(255*(1-fall)), dx=-86, dy=-96,
                            emblem="mahkota", tilt=-55*fall)
            rise = ramp(lt, 6.2, 7.2)
            if rise > 0:
                draw_banner(d2, *const, "Alexios V", PURPLE,
                            alpha=int(255*rise), dx=-86, dy=-96,
                            emblem="mahkota")
            ring_age, ring_col, ring_r = lt-5.21, (60, 30, 70), None
            icon_col = PURPLE
        else:
            draw_banner(d2, *const, "Alexios V", PURPLE, dx=-86, dy=-96,
                        emblem="mahkota", start_off=66)
            # cincin gelap pembunuhan mengembang Feb
            ring_age = lt-10.40
            ring_r = 36+22*ease(min(ring_age/1.2, 1.0))
            ring_col = (90, 16, 24)
            icon_col = (70, 20, 40)
        draw_city(d2, *const, "Constantinople", icon_col, icon="kubah",
                  ring_age=max(ring_age, 0), ring_col=ring_col,
                  ring_r=ring_r)
        draw_small_label(d2, *const, "Constantinople", "lm", 70, 58,
                         avoid=avoid+polys)
        avoid2 = avoid+polys+[_rect_poly(s) for s in ships]
        if lt < 7.0:
            avoid2.append(draw_unit_legend(
                d2, "kapal", alpha=int(255*(1-ramp(lt, 5.8, 7.0)))))
        draw_region_labels(d2, fra, box, km, ARMADA_LABELS, avoid2)
    return armada_frame(center, km, 1.0, date, sub, draw)

def scene_tirai(tt):
    a, b = SEG["tirai"]; prog = (tt-a)/(b-a)
    m, _box = crop_map(arm_w, fra, (22.0, 40.6), lerp(2100, 1960, ease(prog)),
                       2100)
    img = m.resize((1280, 720), Image.LANCZOS).convert("RGBA")
    img = Image.alpha_composite(
        img, Image.new("RGBA", (1280, 720), (24, 18, 12, 175)))
    d = ImageDraw.Draw(img, "RGBA")
    al = int(255*ease(min(prog/0.25, 1.0))*(1-ease(max((prog-0.82)/0.18, 0.0))))
    d.text((640, 300), "1204–1206", font=R.font(66), fill=CREAM+(al,),
           anchor="mm")
    record("tirai:tahun", box=(640-190, 258, 640+190, 342), alpha=al)
    d.line([490, 352, 790, 352], fill=GOLD+(al,), width=3)
    txt = "THE MAP BREAKS"; f = R.font(36)
    widths = [d.textlength(c, font=f) for c in txt]
    x = 640-(sum(widths)+10*(len(txt)-1))/2
    for c, w in zip(txt, widths):
        d.text((x, 392), c, font=f, fill=CREAM+(al,), anchor="lm"); x += w+10
    record("tirai:judul", box=(640-280, 368, 640+280, 416), alpha=al)
    d.text((640, 660), "AI generated images", font=R.font(17, "sans-bold"),
           fill=CREAM+(int(al*0.55),), anchor="mm")
    record("subtitle", box=(0, 623, 1280, 720))
    return img.convert("RGB")

def scene_v106(tt, sub, alpha_scale=1.0, inset_alpha=0):
    a, b = SEG["v106"]; lt = tt-a
    # kalimat: S1 0-3,6 empire broke; S2 3,6-9,69 Philip dismantling;
    # S3 9,69-12,23 Gaillard fallen in March (fallen ~11,2)
    panel_a = ramp(lt, 0, 0.8)*(1-ramp(lt, vo_dur("V106")-0.8, vo_dur("V106")))
    fx = 0.12+0.38*ramp(lt, 3.6, 5.0)+0.38*ramp(lt, 9.69, 11.0)
    spread = ease((lt-11.2)/1.0)
    radii = {"Gaillard": RADII["Gaillard"]*spread} if spread > 0 else {}
    date = "Mar 1204" if lt >= 9.69 else "Spring 1204"
    center = (-0.05, 49.38); km = lerp(460, 430, ease(lt/vo_dur("V106")))
    def draw(img, d, box, avoid):
        gaillard = xy(box, "Gaillard"); rouen = xy(box, "Rouen")
        paris = xy(box, "Paris")
        panel_box = None
        if panel_a > 0.02:
            panel_box = draw_panel(img, d, fx, panel_a*alpha_scale,
                                   ramp(lt, 0, 0.8))
            d = ImageDraw.Draw(img, "RGBA")
            avoid.append(_rect_poly(panel_box))
        # kepungan mengetat S1->S2, lalu bubar sesudah jatuh
        siege_r = lerp(62, 54, ramp(lt, 0, 9.69))
        siege_a = int(255*alpha_scale*(1-ramp(lt, 11.2, 12.0)))
        if siege_a > 40:
            draw_siege_blocks(d, *gaillard, "Gaillard", BLUE, 1.0,
                              alpha=siege_a, radius=siege_r,
                              angles=[-175, -140, -105, -78, 35, 70, 105, 140])
        # pita serbu dari timur (Vexin) pada S2, tiba sebelum fallen
        if 3.6 <= lt < 11.6:
            base = lonlat_xy(fr_seine, box, 1.82, 49.30)
            pa = int(255*alpha_scale*(1-ramp(lt, 10.8, 11.6)))
            if pa > 40:
                avoid += draw_marching_blocks(d, base, gaillard, "Gaillard-serbu",
                                     BLUE, ramp(lt, 3.8, 8.8), alpha=pa,
                                     bend=-0.14, stop=84)
        # bintang bentrokan berdenyut saat fallen
        star_r = 16+8*math.sin(math.pi*clamp01((lt-11.2)/0.9)) \
            if lt >= 11.2 else 16
        draw_star(d, gaillard[0]+58, gaillard[1]+80, "Gaillard",
                  alpha=int(255*alpha_scale), r=star_r)
        # ikon Gaillard: merah terkepung -> biru saat fallen + cincin
        icon_col = BLUE if lt >= 11.2 else RED_PIN
        ring_age = lt-11.2 if lt >= 11.2 else 9.0
        draw_city(d, *gaillard, "Gaillard", icon_col, icon="kastel",
                  alpha=int(255*alpha_scale), ring_age=ring_age)
        draw_plate(d, *gaillard, "Château Gaillard", "rm", -92, 0,
                   alpha=int(255*alpha_scale))
        draw_pin(d, *rouen, "Rouen", RED_PIN, alpha=int(255*alpha_scale))
        draw_small_label(d, *rouen, "Rouen", "rm", -16, -12,
                         alpha=int(255*alpha_scale), avoid=avoid)
        draw_pin(d, *paris, "Paris", BLUE, alpha=int(255*alpha_scale))
        draw_small_label(d, *paris, "Paris", "lm", 16, 18,
                         alpha=int(255*alpha_scale), avoid=avoid)
        # panji Philip: berdenyut maju saat disebut S2 (~6,6)
        push = 10*math.sin(math.pi*clamp01((lt-6.6)/1.4)) if lt >= 6.6 else 0
        draw_banner(d, *gaillard, "Philip", BLUE,
                    alpha=int(255*alpha_scale), dx=86-push, dy=-92+push,
                    emblem="lili", start_off=68)
        avoid.append(draw_unit_legend(
            d, "blok", alpha=int(255*alpha_scale)))
        draw_region_labels(d, fr_seine, box, km, SEINE_LABELS, avoid,
                           alpha_scale=alpha_scale)
    return seine_frame(center, km, radii, date, BLUE, sub, draw,
                       inset_alpha=inset_alpha)
def clamp01(u): return min(max(u, 0.0), 1.0)

def scene_senyap(tt):
    a, b = SEG["senyap"]; lt = tt-a
    # Falaise 0-3,75 lalu Caen 3,75-7,5; TANPA pita/token Falaise-Caen
    u = ease(min(lt/1.2, 1.0))
    center = lerp2((0.20, 49.15), (-0.28, 49.04), u)
    km = lerp(620, 500, u)
    if lt >= 3.75:
        center = lerp2(center, (-0.30, 49.10), ease(min((lt-3.75)/1.2, 1.0)))
    radii = {"Gaillard": RADII["Gaillard"]}
    radii["Falaise"] = RADII["Falaise"]*ease((lt-2.2)/1.4)
    radii["Caen"] = RADII["Caen"]*ease((lt-5.8)/1.4)
    def draw(img, d, box, avoid):
        falaise = xy(box, "Falaise"); caen = xy(box, "Caen")
        rouen = xy(box, "Rouen"); gaillard = xy(box, "Gaillard")
        # Rouen merah menunggu + Gaillard biru sudah jatuh (pin kecil)
        draw_pin(d, *rouen, "Rouen", RED_PIN)
        draw_small_label(d, *rouen, "Rouen", "lm", 16, -12, avoid=avoid)
        draw_pin(d, *gaillard, "Gaillard", BLUE)
        draw_star(d, gaillard[0]+30, gaillard[1]+42, "Gaillard", r=11,
                  alpha=170)
        if lt < 3.75:
            # pita dari timur ke Falaise (bukan dari Caen), kepungan
            base = lonlat_xy(fr_seine, box, 0.35, 48.85)
            pa = int(255*(1-ramp(lt, 1.9, 2.5)))
            if pa > 40:
                avoid += draw_marching_blocks(d, base, falaise, "Falaise-timur",
                                     BLUE, ramp(lt, 0.1, 1.5), alpha=pa,
                                     bend=0.12, stop=106)
            draw_siege_blocks(d, *falaise, "Falaise", BLUE,
                              ramp(lt, 0.4, 1.9),
                              alpha=int(255*(1-ramp(lt, 2.6, 3.4))),
                              angles=[-175, -140, -78, -35, 35, 70, 105, 140])
            draw_city(d, *falaise, "Falaise",
                      BLUE if lt >= 2.2 else RED_PIN, icon="kastel",
                      ring_age=lt-0.8 if lt >= 0.8 else None)
            if lt >= 0.8:   # nama tampil 0,8-3,9 (>=3 dtk)
                draw_plate(d, *falaise, "Falaise", "lm", 92, -64,
                           alpha=int(255*ramp(lt, 0.8, 1.1)))
            if lt >= 2.4:   # panji Philip SESUDAH Falaise jatuh
                draw_banner(d, *falaise, "Philip", BLUE,
                            alpha=int(255*ramp(lt, 2.4, 3.0)),
                            dx=64, dy=-104, emblem="lili")
            draw_pin(d, *caen, "Caen", RED_PIN)
            draw_small_label(d, *caen, "Caen", "rm", -16, -12, avoid=avoid)
        else:
            lt2 = lt-3.75
            # pita dari selatan ke Caen (BUKAN ruas Falaise-Caen)
            base = lonlat_xy(fr_seine, box, -0.75, 48.72)
            pa = int(255*(1-ramp(lt2, 1.9, 2.5)))
            if pa > 40:
                avoid += draw_marching_blocks(d, base, caen, "Caen-selatan",
                                     BLUE, ramp(lt2, 0.1, 1.5), alpha=pa,
                                     bend=0.10, stop=106)
            draw_siege_blocks(d, *caen, "Caen", BLUE,
                              ramp(lt2, 0.4, 1.9),
                              alpha=int(255*(1-ramp(lt2, 2.6, 3.4))),
                              angles=[-175, -140, -105, -78, -35, 35, 105, 140])
            draw_city(d, *caen, "Caen", BLUE if lt2 >= 2.05 else RED_PIN,
                      icon="menara", ring_age=lt2-0.55 if lt2 >= 0.55 else None)
            if lt2 >= 0.55:  # nama tampil 0,55-3,75+ (>=3 dtk)
                draw_plate(d, *caen, "Caen", "lm", 92, 64,
                           alpha=int(255*ramp(lt2, 0.55, 0.85)))
            # Falaise biru: ikon kecil + label kecil timur
            draw_city(d, *falaise, "Falaise", BLUE, icon="kastel", scale=0.62)
            draw_small_label(d, *falaise, "Falaise", "rm", -34, 0,
                             avoid=avoid)
            if lt2 < 2.3:
                # panji Philip masih di Falaise sampai Caen jatuh
                draw_banner(d, *falaise, "Philip", BLUE, dx=76, dy=-92,
                            emblem="lili",
                            alpha=int(255*(1-ramp(lt2, 1.9, 2.3))))
            else:
                draw_banner(d, *caen, "Philip", BLUE, dx=84, dy=-84,
                            emblem="lili", start_off=86,
                            alpha=int(255*ramp(lt2, 2.3, 2.9)))
        avoid.append(draw_unit_legend(d, "blok"))
        draw_region_labels(d, fr_seine, box, km, SEINE_LABELS, avoid)
    return seine_frame(center, km, radii, "May 1204", BLUE, None, draw)

def scene_v107(tt, sub):
    a, b = SEG["v107"]; lt = tt-a
    u = ease(min(lt/2.2, 1.0))
    center = lerp2((-0.05, 49.25), (0.72, 49.40), u); km = lerp(860, 470, u)
    radii = {"Gaillard": RADII["Gaillard"], "Falaise": RADII["Falaise"],
             "Caen": RADII["Caen"],
             "Rouen": RADII["Rouen"]*ease((lt-2.2)/1.4)}
    def draw(img, d, box, avoid):
        rouen = xy(box, "Rouen"); caen = xy(box, "Caen")
        gaillard = xy(box, "Gaillard"); falaise = xy(box, "Falaise")
        # pita Caen->Rouen tiba ~1,9 (kata Rouen), TANPA bintang
        # (Rouen menyerah, bukan pertempuran)
        base = (caen[0]+82, caen[1]-36)
        pa = int(255*(1-ramp(lt, 2.1, 2.7)))
        if pa > 40:
            avoid += draw_marching_blocks(d, base, rouen, "Rouen-caen", BLUE,
                                 ramp(lt, 0.1, 1.9), alpha=pa, bend=0.14)
        draw_city(d, *caen, "Caen", BLUE, icon="menara", scale=0.62)
        draw_pin(d, *falaise, "Falaise", BLUE)
        draw_pin(d, *gaillard, "Gaillard", BLUE)
        draw_star(d, gaillard[0]+30, gaillard[1]+42, "Gaillard", r=11,
                  alpha=170)
        if lt >= 1.6:
            draw_city(d, *rouen, "Rouen", BLUE if lt >= 2.2 else RED_PIN,
                      icon="katedral", ring_age=lt-1.6)
            draw_plate(d, *rouen, "Rouen", "rm", -46, -48)
        else:
            draw_pin(d, *rouen, "Rouen", RED_PIN)
            draw_small_label(d, *rouen, "Rouen", "rm", -16, -12, avoid=avoid)
        if lt >= 2.5:   # panji Philip sesudah Rouen menyerah
            draw_banner(d, *rouen, "Philip", BLUE,
                        alpha=int(255*ramp(lt, 2.5, 3.1)),
                        dx=86, dy=-92, emblem="lili")
        avoid.append(draw_unit_legend(d, "blok"))
        draw_region_labels(d, fr_seine, box, km, SEINE_LABELS, avoid)
    return seine_frame(center, km, radii, "June 1204", BLUE, sub, draw)

def scene_v108(tt, sub):
    a, b = SEG["v108"]; lt = max(tt-a, 0)
    # S1 Normandy French again: biru penuh; S2 lands straddled the
    # Channel broken in two: zoom-out + label Channel menyala
    u = ease(min(lt/6.5, 1.0))
    center = lerp2((0.72, 49.40), (0.10, 49.35), u); km = lerp(470, 980, u)
    spread = ease((lt-0.2)/2.4)
    radii = {c: lerp(RADII[c], 230.0, spread) for c in RADII}
    def draw(img, d, box, avoid):
        rouen = xy(box, "Rouen"); gaillard = xy(box, "Gaillard")
        paris = xy(box, "Paris")
        draw_city(d, *rouen, "Rouen", BLUE, icon="katedral", scale=0.8,
                  ring_age=lt+1.6)
        if lt < 2.6:
            draw_plate(d, *rouen, "Rouen", "rm", -46, -48,
                       alpha=int(255*(1-ramp(lt, 2.0, 2.6))))
        draw_pin(d, *gaillard, "Gaillard", BLUE)
        draw_star(d, gaillard[0]+30, gaillard[1]+42, "Gaillard", r=11,
                  alpha=170)
        draw_pin(d, *paris, "Paris", BLUE)
        draw_small_label(d, *paris, "Paris", "lm", 16, 18, avoid=avoid)
        draw_region_labels(d, fr_seine, box, km, SEINE_LABELS, avoid)
    return seine_frame(center, km, radii, "June 1204", BLUE,
                       sub if tt < b else None, draw)

def frame_at(tt):
    sub = subtitle_at(tt)
    if tt < SEG["gaillard1203"][1]: return scene_gaillard1203(tt, sub)
    if tt < SEG["hening"][1]: return scene_useless(tt, sub)
    if tt < SEG["panah"][1]: return scene_panah(tt)
    if tt < SEG["armada"][1]: return scene_armada_v042(tt, sub)
    if tt < SEG["tirai"][1]: return scene_tirai(tt)
    if tt < SEG["kembali"][1]:
        # kembali ke Seine taktis: fade-in dari gelap + inset orientasi
        a, b = SEG["kembali"]; u = ease((tt-a)/(b-a))
        img = scene_v106(SEG["v106"][0]+0.01, None, alpha_scale=1.0,
                         inset_alpha=int(255*math.sin(math.pi*u)))
        dark = Image.new("RGBA", (1280, 720), (16, 12, 8, int(255*(1-u))))
        img = Image.alpha_composite(img.convert("RGBA"), dark)
        d = ImageDraw.Draw(img, "RGBA")
        draw_date(d, "Spring 1204", "England–France", BLUE)
        draw_subtitle(d, None)
        return img.convert("RGB")
    if tt < SEG["v106"][1]: return scene_v106(tt, sub)
    if tt < SEG["senyap"][1]: return scene_senyap(tt)
    if tt < SEG["v107"][1]: return scene_v107(tt, sub)
    return scene_v108(tt, sub)

# ---------- frame kunci + gate tabrakan 2fps (SEBELUM MP4) ----------
MODE = ("kunci" if "--kunci" in sys.argv else
        "klip" if "--klip" in sys.argv else "full")
_v077 = SEG["gaillard1203"][0]+vo_dur("V076")+GAP
_v078 = _v077+vo_dur("V077")+GAP
KEYS = [("00-v076-blok-paris-gaillard", SEG["gaillard1203"][0]+3.2),
        ("01-v077-gaillard-seine", _v077+3.0),
        ("02-v077-rouen-katedral", _v077+6.2),
        ("03-v078-kepungan-gaillard", _v078+2.4),
        ("04-still09v2-useless", SEG["useless"][0]+8.0),
        ("05-armada-zara-april1203", SEG["panah"][0]+0.8),
        ("06-armada-corfu", SEG["panah"][0]+ARROW_DUR*0.45),
        ("07-v042-alexios-jan1204", SEG["armada"][0]+3.0),
        ("08-v042-alexios-tumbang", SEG["armada"][0]+6.0),
        ("09-v042-murder-feb1204", SEG["armada"][0]+12.0),
        ("10-tirai-1204-1206", SEG["tirai"][0]+2.0),
        ("11-v106-panel-kepungan", SEG["v106"][0]+5.0),
        ("12-v106-gaillard-jatuh", SEG["v106"][1]-0.3),
        ("13-senyap-falaise", SEG["senyap"][0]+2.9),
        ("14-senyap-caen", SEG["senyap"][0]+6.6),
        ("15-v107-rouen-menyerah", SEG["v107"][0]+3.0),
        ("16-v108-normandia-biru", SEG["v108"][1]-0.4)]
for name, tt in KEYS:
    frame_at(tt).save(os.path.join(OUT, f"frame-tahap2d-{name}.png"))
    print("frame kunci", name, round(tt, 1), flush=True)
thumbs = [Image.open(os.path.join(OUT, f"frame-tahap2d-{n}.png"))
          .resize((640, 360), Image.LANCZOS) for n, _ in KEYS]
sheet = Image.new("RGB", (640*3, 360*6), (20, 16, 12))
for i_, th in enumerate(thumbs):
    sheet.paste(th, ((i_ % 3)*640, (i_//3)*360))
sheet.save(os.path.join(OUT, "kontak-tahap2d.jpg"), quality=88)

# gate: sampel 2 frame/detik SELURUH uji, semua elemen tercatat
ELEMENTS.clear()
blue_series = []
tt = 0.0
while tt < TOTAL:
    RECORD_T[0] = round(tt, 2)
    frame_at(tt)
    blue_series.append((round(tt, 2), CV.blue_px))
    tt += 0.5
RECORD_T[0] = None
samples = {}; _seen = set()
for t_, name, poly in ELEMENTS:
    _key = (t_, name, tuple((round(x, 1), round(y, 1)) for x, y in poly))
    if _key in _seen: continue
    _seen.add(_key)
    samples.setdefault(t_, []).append((name, poly))
tabrakan, terpotong, jenis = check_collisions(samples)
print(f"GATE TABRAKAN 2fps: {len(samples)} sampel, "
      f"{sum(len(v) for v in samples.values())} elemen tercatat, "
      f"{len(tabrakan)} tabrakan tak-terkecuali, "
      f"{len(terpotong)} elemen terpotong tepi")
print("jenis elemen:", json.dumps(jenis))
for c in tabrakan[:60]: print("  TABRAKAN", c)
for c in terpotong[:30]: print("  TERPOTONG", c)
# monoton biru antar-sampel (radii tidak pernah mundur)
mono_bad = [(blue_series[i], blue_series[i+1])
            for i in range(len(blue_series)-1)
            if blue_series[i+1][1] < blue_series[i][1]]
print("monoton biru antar-sampel: pelanggaran", len(mono_bad), mono_bad[:5])
gate = {"sampel_per_dtk": 2, "jumlah_sampel": len(samples),
        "elemen_tercatat": int(sum(len(v) for v in samples.values())),
        "jenis_elemen": jenis,
        "tabrakan_tak_terkecuali": tabrakan,
        "jumlah_tabrakan": len(tabrakan),
        "elemen_terpotong_tepi": terpotong,
        "pengecualian": [
            "a kapal di atas rute lautnya sendiri",
            "b cincin konsentris ikon kota yang sama",
            "c tiang menyatu perisai+pelat panjinya sendiri",
            "d blok kepungan mengelilingi cincin kota yang dikepung",
            "e blok pangkal menyatu pita yang berangkat darinya",
            "f kepala pita berhenti di cincin kota targetnya",
            "g segmen-segmen satu elemen garis yang sama (pita/rute/sungai)"],
        "monoton_biru_pelanggaran": len(mono_bad)}
with open(os.path.join(OUT, "cek-tabrakan-tahap2d.json"), "w") as fh:
    json.dump(gate, fh, indent=2, ensure_ascii=False)
if MODE == "kunci":
    print("MODE KUNCI selesai; MP4 tidak dirender."); sys.exit(0)
if MODE == "klip":
    # klip senyap pembuktian gerak: cuplikan semua adegan bergerak
    excerpts = [(SEG["gaillard1203"][0], SEG["gaillard1203"][0]+5.2),
                SEG["panah"],
                (SEG["v106"][0]+3.4, SEG["v106"][0]+11.8),
                SEG["senyap"],
                (SEG["v107"][0], SEG["v107"][0]+3.4)]
    out_clip = os.path.join(OUT, "klip-bukti-gerak-tahap2d.mp4")
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo",
         "-pix_fmt", "rgb24", "-s", "1280x720", "-r", str(FPS),
         "-i", "-", "-an", "-c:v", "libx264", "-preset", "medium",
         "-crf", "18", "-pix_fmt", "yuv420p", out_clip],
        stdin=subprocess.PIPE)
    nf = 0
    for a_, b_ in excerpts:
        for fi in range(int(round((b_-a_)*FPS))):
            proc.stdin.write(frame_at(a_+fi/FPS).tobytes()); nf += 1
    proc.stdin.close(); proc.wait()
    assert proc.returncode == 0
    print("KLIP SENYAP", out_clip, nf, "frame", round(nf/FPS, 1), "dtk")
    sys.exit(0)

# ---------- audio VO + loudnorm dua lolos ----------
inputs, filters = [], []
for i, (vid, start) in enumerate(vo_place):
    inputs += ["-i", os.path.join(PROD, "vo-v3192", VO[vid]["file"])]
    filters.append(f"[{i}:a]aresample=48000,adelay={int(start*1000)}|"
                   f"{int(start*1000)}[a{i}]")
filters.append("".join(f"[a{i}]" for i in range(len(vo_place))) +
               f"amix=inputs={len(vo_place)}:normalize=0,"
               f"apad=whole_dur={TOTAL:.3f}[out]")
raw_wav = os.path.join(TMP, "vo-rakit.wav")
subprocess.run(["ffmpeg", "-y", "-v", "error"]+inputs +
               ["-filter_complex", ";".join(filters), "-map", "[out]",
                "-t", f"{TOTAL:.3f}", raw_wav], check=True)
meas = subprocess.run(["ffmpeg", "-i", raw_wav, "-af",
                       "loudnorm=I=-16:TP=-1.0:LRA=11:print_format=json",
                       "-f", "null", "-"], capture_output=True, text=True)
mj = json.loads(meas.stderr[meas.stderr.rindex("{"):meas.stderr.rindex("}")+1])
print("loudnorm ukur:", mj)
norm_wav = os.path.join(TMP, "vo-norm.wav")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw_wav, "-af",
                f"loudnorm=I=-16:TP=-1.0:LRA=11:measured_I={mj['input_i']}:"
                f"measured_TP={mj['input_tp']}:measured_LRA={mj['input_lra']}:"
                f"measured_thresh={mj['input_thresh']}:"
                f"offset={mj['target_offset']}:linear=true",
                "-ar", "48000", norm_wav], check=True)

# ---------- encode video + mux ----------
silent = os.path.join(TMP, "silent.mp4")
proc = subprocess.Popen(
    ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
     "-s", "1280x720", "-r", str(FPS), "-i", "-", "-an",
     "-c:v", "libx264", "-preset", "medium", "-crf", "18",
     "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
nframes = int(round(TOTAL*FPS))
for fi in range(nframes):
    proc.stdin.write(frame_at(fi/FPS).tobytes())
    if fi % 300 == 0: print("frame", fi, "/", nframes, flush=True)
proc.stdin.close(); proc.wait()
assert proc.returncode == 0
out_mp4 = os.path.join(OUT, "uji-90-detik-tahap2d.mp4")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", silent, "-i", norm_wav,
                "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                "-shortest", out_mp4], check=True)
probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "format=duration,size", "-of", "json", out_mp4],
                       capture_output=True, text=True)
fin = subprocess.run(["ffmpeg", "-i", out_mp4, "-af",
                      "loudnorm=I=-16:TP=-1.0:LRA=11:print_format=json",
                      "-f", "null", "-"], capture_output=True, text=True)
fj = json.loads(fin.stderr[fin.stderr.rindex("{"):fin.stderr.rindex("}")+1])
# gate gerak: beda frame 2/dtk dari MP4 final
diff = subprocess.run(
    ["ffmpeg", "-v", "error", "-i", out_mp4, "-vf", "fps=2,scale=320:180",
     "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True)
arr = np.frombuffer(diff.stdout, np.uint8)
nf = len(arr)//(320*180); arr = arr[:nf*320*180].reshape(nf, -1).astype(float)
mad = np.abs(np.diff(arr, axis=0)).mean(axis=1)
diam, run = 0, 0
for v in mad:
    run = run+1 if v < 0.15 else 0; diam = max(diam, run)
ukur = {
    "file": "uji-90-detik-tahap2d.mp4", "durasi_dtk": round(TOTAL, 2),
    "linimasa": [{"segmen": n, "mulai": round(a, 2), "selesai": round(b, 2)}
                 for n, a, b in segments],
    "gate_tabrakan_2fps": {k: gate[k] for k in
                           ("sampel_per_dtk", "jumlah_sampel",
                            "elemen_tercatat", "jenis_elemen",
                            "jumlah_tabrakan", "pengecualian",
                            "monoton_biru_pelanggaran")},
    "elemen_terpotong_tepi": terpotong,
    "evreux_vexin": _aset["evreux_vexin"],
    "gate_rute_tebal_dan_kapal": _aset["gate_rute_tebal_dan_kapal"],
    "gate_smooth": dict(_aset.get("gate_smooth_spline", {}),
        profil="trapesium akselerasi 15% deselerasi 20%",
        kecepatan_puncak_x_rata2=round(1/(1-0.35/2), 3),
        perubahan_kecepatan_maks_persen_puncak_per_frame=
            round(100/(0.15*ARROW_DUR*FPS), 2),
        kepala_px=[26, 18], pita_laut_px="4->9 taper",
        kapal_di_belakang_kepala_px=34,
        overlay="2x 2560x1440 LANCZOS turun",
        satu_jam="kamera+garis+token profil trapesium sama"),
    "kapal_px": SHIP_PX,
    "still09": {"file": USELESS_STILL, "md5": _still_md5,
                "versi_v2": STILL_IS_V2},
    "senyap_falaise_caen_dtk": 7.5,
    "loudness_final": {"input_i_LUFS": fj["input_i"],
                       "input_tp_dBTP": fj["input_tp"]},
    "ffprobe": json.loads(probe.stdout)["format"],
    "gate_gerak_frame_diff": {
        "sampel_per_dtk": 2, "diff_median": round(float(np.median(mad)), 2),
        "rentang_diam_maks_dtk_ambang_0.15": round(diam*0.5, 1)},
}
with open(os.path.join(OUT, "ukur-tahap2d.json"), "w") as fh:
    json.dump(ukur, fh, indent=2, ensure_ascii=False)
print(json.dumps(ukur, indent=2, ensure_ascii=False))
