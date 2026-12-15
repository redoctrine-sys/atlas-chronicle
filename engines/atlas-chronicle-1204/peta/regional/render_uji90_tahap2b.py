#!/usr/bin/env python3
"""Render MP4 uji 90 detik tahap 2b (perbaikan review Opus tahap 2,
2026-12-13 malam). Keluaran: uji90-aset-20261213/uji-90-detik-tahap2b.mp4
+ frame kunci tahap2b + ukur-tahap2b.json.

Perbaikan yang dibuktikan:
1. ne_pocket keluar langkah 1-2; gate monoton L28 antar-langkah
   seluruh mask (di bangun_aset_uji90, px hilang = 0) + radius tiap
   kota monoton naik antar-frame di sini.
2. Biru menyebar RADIAL dari pin kota jatuh (cakram Gaillard ->
   Falaise/Caen -> Rouen -> penuh), bukan strip/pita/crossfade.
3. Panah armada tidak bocor di tirai (tirai di atas peta tanpa
   panah), tahun 1203 saat armada tiba (V040 Jun 1203), tumbuh
   +-220 px/dtk selama 5-6 dtk senyap.
4. Caption panel V106 dihapus (nama+bulan dobel subtitle).
5. Panel V106 masuk awal baris, tampil +-11,9 dtk (plan 8-12).
6. Label Caen/Falaise/Rouen dekat pin, pin Falaise tidak menimpa
   NORMANDY (label digeser selatan), pin kota jatuh biru, batas
   Cliopatria dihaluskan Chaikin, tanpa duplikasi laut blur (semua
   crop dari kanvas 2.100 km), putaran tahun 1203->1204 (V042 +
   V106), kamera jauh: zoom-out ke kanvas 2.100 km sebelum tirai /
   sesudah armada, push-in armada ke Konstantinopel.
7. s39 TIDAK dipakai untuk useless mouths: placeholder bertanda
   menunggu still #9, kecuali file useless-mouths ditemukan di
   still-v3192-baru/ (dicek saat render).
"""
import glob, json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_peta_regional_uji90 as R
import bangun_aset_uji90 as B

BASE = os.path.dirname(os.path.abspath(__file__))
PROD = os.path.dirname(os.path.dirname(BASE))
OUT = os.path.join(PROD, "uji90-aset-20261213")
TMP = "/tmp/uji90-tahap2b"
os.makedirs(TMP, exist_ok=True)
FPS = 30
INK, HALO = R.INK, R.HALO
SYMBOL_BOXES = []      # (tt, nama, kotak) diisi saat frame kunci
RECORD_T = [None]
def record_box(name, box):
    if RECORD_T[0] is not None:
        SYMBOL_BOXES.append((RECORD_T[0], name,
                             tuple(round(v) for v in box)))
SUB_BG = (38, 30, 22); CREAM = (246, 239, 222); GOLD = (212, 160, 60)
SEPIA = (110, 78, 48); RED_PIN = (150, 20, 40)

# ---------- VO manifest ----------
man = json.load(open(os.path.join(PROD, "vo-v3192/manifest.json")))
VO = {r["id"]: r for r in man["baris"]}
def vo_dur(i): return VO[i]["durasi_dtk"]

# ---------- still useless mouths: cek dulu, placeholder bila belum ada ----------
_still9 = os.path.join(PROD, "still-v3192-baru/still-09-useless-mouths.png")
still_hits = sorted(glob.glob(os.path.join(PROD, "still-v3192-baru/*useless*")) +
                    glob.glob(os.path.join(PROD, "still-v3192-baru/*mouth*")))
USELESS_STILL = _still9 if os.path.exists(_still9) else \
    (still_hits[0] if still_hits else None)
print("still useless-mouths:", USELESS_STILL or "BELUM ADA -> placeholder bertanda")

# ---------- aset peta ----------
fr1 = R.Frame(-1.7, 49.9, 2100)
fr_seine = R.Frame(0.55, 49.35, 1100)
fra = R.Frame(22.0, 40.6, 2100)
CACHE_JSON = "/tmp/uji90-tahap2b-cache.json"
_cache_files = [os.path.join(BASE, f) for f in (
    "r1-kanvas2100km-1203-merah.png",
    "r1-kanvas2100km-1204-normandia-biru.png",
    "mask-normandia-r1-kanvas2100km.png", "seine-kanvas1100km-merah.png",
    "seine-kanvas1100km-biru.png", "mask-normandia-seine.png",
    "rute-armada-zara-konstantinopel-2100km-tanpa-panah.png")]
def make_dists(fr):
    lon, lat = fr.lonlat_grid()
    return {c: np.hypot((lon - lo) * 111.32 * math.cos(math.radians(la)),
                        (lat - la) * 110.57)
            for c, (lo, la) in B.CITIES.items()
            if c in ("Gaillard", "Falaise", "Caen", "Rouen")}
if os.path.exists(CACHE_JSON) and all(os.path.exists(f) for f in _cache_files) \
        and "--segar" not in sys.argv:
    _cache = json.load(open(CACHE_JSON))
    canvases = [Image.open(_cache_files[0]).convert("RGB"), None, None, None,
                Image.open(_cache_files[1]).convert("RGB")]
    normandy = np.asarray(Image.open(_cache_files[2])) > 0
    canv_seine = [Image.open(_cache_files[3]).convert("RGB"), None, None,
                  None, Image.open(_cache_files[4]).convert("RGB")]
    norm_seine = np.asarray(Image.open(_cache_files[5])) > 0
    armada_base = Image.open(_cache_files[6]).convert("RGB")
    info1 = _cache["info1"]; infoa = _cache["infoa"]
    route_px = [tuple(p) for p in _cache["route_px"]]
    dists = make_dists(fr1); dist_seine = make_dists(fr_seine)
    print("kanvas dari cache (pakai --segar untuk render ulang peta)")
else:
    fr1, canvases, normandy, info1, _s1, dists = B.build_r1_steps(cepat=True)
    _, canv_seine, norm_seine, _is, _st, dist_seine = \
        B.build_r1_steps(cepat=True, fr=fr_seine, ringan=True)
    fra, armada_base, infoa, route_px = B.build_armada(arrow=False)
    json.dump({"info1": {k: info1[k] for k in (
                    "gate_monoton_antar_langkah_L28",
                    "cek_kota_biru_per_langkah",
                    "radius_cakram_km_per_langkah")},
               "infoa": {"gate_rute_laut_L28": infoa["gate_rute_laut_L28"]},
               "route_px": route_px}, open(CACHE_JSON, "w"))
print("gate monoton:", json.dumps(info1["gate_monoton_antar_langkah_L28"]))
print("gate rute laut:", json.dumps(infoa["gate_rute_laut_L28"]))

class MapCanvas:
    """Kanvas peta kerja 1920x1080 + biru radial dari pin kota."""
    def __init__(self, fr, canvas_km, red_img, blue_img, norm, dists_):
        self.fr, self.km = fr, canvas_km
        self.red = np.asarray(red_img.resize((1920, 1080), Image.LANCZOS))
        self.blue = np.asarray(blue_img.resize((1920, 1080), Image.LANCZOS))
        self.norm = norm[::2, ::2]
        self.norm_er = ndimage.binary_erosion(self.norm, iterations=3)
        self.dist = {c: d[::2, ::2] for c, d in dists_.items()}
        self.cache = {}
    def comp(self, radii):
        key = tuple(round(radii.get(c, 0.0), 1) for c in
                    ("Gaillard", "Falaise", "Caen", "Rouen"))
        if key in self.cache:
            return self.cache[key]
        blue = np.zeros_like(self.norm)
        for c, r in radii.items():
            if r > 0:
                blue |= self.dist[c] <= r
        blue &= self.norm
        comp = np.where(blue[..., None], self.blue, self.red).astype(np.uint8)
        if blue.any() and not blue.all():
            er2 = ndimage.binary_erosion(blue, iterations=2)
            er6 = ndimage.binary_erosion(blue, iterations=6)
            rim = er2 & ~er6 & self.norm_er
            comp[rim] = (np.asarray((170, 205, 255), np.uint8) * 0.55 +
                         comp[rim] * 0.45).astype(np.uint8)
            edge = blue & ~er2 & self.norm_er
            comp[edge] = (np.asarray((16, 34, 96), np.uint8) * 0.8 +
                          comp[edge] * 0.2).astype(np.uint8)
        img = Image.fromarray(comp)
        if len(self.cache) > 240:
            self.cache.clear()
        self.cache[key] = img
        return img

CV_R1 = MapCanvas(fr1, 2100, canvases[0], canvases[4], normandy, dists)
CV_SEINE = MapCanvas(fr_seine, 1100, canv_seine[0], canv_seine[4],
                     norm_seine, dist_seine)
arm_w = armada_base.resize((1920, 1080), Image.LANCZOS)

# ---------- kamera: crop dari kanvas 2.100 km, tanpa duplikasi blur ----------
def cam_box(fr, center, frame_km, canvas_km=2100):
    cx, cy = fr.p1(*center); cx, cy = cx / 2, cy / 2
    cw = frame_km / canvas_km * 1920
    ch = cw * 623 / 1280
    x0 = min(max(cx - cw / 2, 0), 1920 - cw)
    y0 = min(max(cy - ch / 2, 0), 1080 - ch)
    return (x0, y0, x0 + cw, y0 + ch)

def crop_map(canvas_img, fr, center, frame_km, canvas_km=2100):
    box = cam_box(fr, center, frame_km, canvas_km)
    return canvas_img.crop([round(v) for v in box]).resize((1280, 623),
                                                            Image.LANCZOS), box

def lonlat_xy(fr, box, lon, lat):
    x, y = fr.p1(lon, lat)
    return ((x / 2 - box[0]) * 1280 / (box[2] - box[0]),
            (y / 2 - box[1]) * 623 / (box[3] - box[1]))

def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)

def lerp(a, b, u):
    return a + (b - a) * u

def lerp2(a, b, u):
    return (lerp(a[0], b[0], u), lerp(a[1], b[1], u))

# ---------- overlay frame ----------
def draw_year_family(d, date_text, family, strip_col):
    """Tanggal SATU di kanan atas (mis. 'Mar 1204'), family di bawah."""
    f = R.font(40)
    while d.textlength(date_text, font=f) > 300 and f.size > 24:
        f = R.font(f.size - 4)
    d.text((1256, 10), date_text, font=f, fill=INK + (255,), anchor="ra",
           stroke_width=2, stroke_fill=HALO + (235,))
    record_box("tanggal", (1256 - d.textlength(date_text, font=f), 8,
                           1256, 58))
    d.text((1256, 62), family, font=R.font(17, "sans-bold"),
           fill=INK + (255,), anchor="ra", stroke_width=2,
           stroke_fill=HALO + (235,))
    fw = d.textlength(family, font=R.font(17, "sans-bold"))
    d.rectangle([1256 - fw, 86, 1256, 90], fill=strip_col + (255,))

def draw_subtitle(d, text):
    d.rectangle([0, 623, 1280, 720], fill=SUB_BG + (255,))
    d.line([0, 623, 1280, 623], fill=SEPIA + (255,), width=2)
    if text:
        f = R.font(27, "sans-bold")
        lines = B.wrap(d, text, f, 1120)[:2]
        y0 = 671 - (len(lines) - 1) * 17
        for i, ln in enumerate(lines):
            d.text((640, y0 + i * 34), ln, font=f, fill=CREAM + (255,),
                   anchor="mm")

def draw_pin(d, x, y, col, alpha=255, r=8):
    d.ellipse([x - r - 3, y - r - 3, x + r + 3, y + r + 3],
              fill=HALO + (min(alpha, 235),))
    d.ellipse([x - r, y - r, x + r, y + r], fill=col + (alpha,),
              outline=HALO + (alpha,), width=2)

def draw_icon(d, x, y, kind, alpha=255):
    """Ikon kota >=40px: kastel/jangkar/menara krem di cakram pihak."""
    c = CREAM + (alpha,); w = 4
    if kind == "kastel":
        d.rectangle([x - 13, y - 3, x + 13, y + 13], outline=c, width=w)
        for dx in (-13, -5, 4):
            d.rectangle([x + dx, y - 13, x + dx + 7, y - 3], fill=c)
        d.rectangle([x - 3, y + 3, x + 3, y + 13], fill=c)
    elif kind == "jangkar":
        d.ellipse([x - 5, y - 16, x + 5, y - 6], outline=c, width=w)
        d.line([x, y - 6, x, y + 14], fill=c, width=w)
        d.line([x - 11, y - 1, x + 11, y - 1], fill=c, width=w)
        d.arc([x - 14, y - 3, x + 14, y + 18], 20, 160, fill=c, width=w)
        d.polygon([(x - 14, y + 5), (x - 6, y + 5), (x - 13, y + 13)], fill=c)
        d.polygon([(x + 14, y + 5), (x + 6, y + 5), (x + 13, y + 13)], fill=c)
    else:
        d.rectangle([x - 10, y - 6, x + 10, y + 14], outline=c, width=w)
        d.polygon([(x - 14, y - 6), (x, y - 18), (x + 14, y - 6)], fill=c)
        d.rectangle([x - 3, y + 5, x + 3, y + 14], fill=c)

def draw_pulse_pin(d, x, y, col, age, alpha=255, icon="menara", name="pin"):
    """Cincin krem tepi gelap mengembang SEKALI saat disebut, menyala
    +-3 dtk lalu meredup; cakram ikon 44px (gate ikon>=40, pin>=24)."""
    ring_a = alpha
    if age > 3.0:
        ring_a = int(alpha * max(0.0, 1 - (age - 3.0) / 0.8))
    if ring_a > 0:
        r = 26 + 10 * ease(min(age / 0.8, 1.0))
        d.ellipse([x - r, y - r, x + r, y + r],
                  outline=(52, 40, 28, ring_a), width=7)
        d.ellipse([x - r, y - r, x + r, y + r],
                  outline=(250, 244, 224, ring_a), width=4)
        record_box(f"cincin:{name}", (x - r, y - r, x + r, y + r))
    d.ellipse([x - 24, y - 24, x + 24, y + 24], fill=HALO + (alpha,))
    d.ellipse([x - 22, y - 22, x + 22, y + 22], fill=col + (alpha,),
              outline=(52, 40, 28, alpha), width=3)
    draw_icon(d, x, y, icon, alpha=alpha)
    record_box(f"ikon:{name}", (x - 22, y - 22, x + 22, y + 22))

def draw_name_plate(d, x, y, text, anchor, dx, dy, alpha=255):
    """Pelat nama kota: papan sepia, teks krem, tepi emas."""
    if alpha <= 0:
        return
    f = R.font(26, "sans-bold")
    tw = d.textlength(text, font=f)
    px = x + dx; py = y + dy
    if anchor == "lm":
        box = [px, py - 19, px + tw + 24, py + 19]
    elif anchor == "rm":
        box = [px - tw - 24, py - 19, px, py + 19]
    else:
        box = [px - tw / 2 - 12, py - 19, px + tw / 2 + 12, py + 19]
    d.rounded_rectangle(box, radius=7, fill=(34, 26, 18, int(alpha * 0.92)),
                        outline=GOLD + (alpha,), width=2)
    d.text(((box[0] + box[2]) / 2, py), text, font=f,
           fill=CREAM + (alpha,), anchor="mm")
    record_box(f"pelat:{text}", box)

def draw_banner(d, x, y, name, col, alpha=255, dx=52, emblem="lili", dy=-66):
    """Panji HERALDIK tokoh (bukan siluet potret): perisai + lambang
    pihak di tiang pin + pelat nama."""
    if alpha <= 0:
        return
    bx, by = x + dx, y + dy
    d.line([x, y, bx, by + 22], fill=INK + (alpha,), width=4)
    # perisai
    shield = [(bx - 20, by - 24), (bx + 20, by - 24), (bx + 20, by + 6),
              (bx, by + 26), (bx - 20, by + 6)]
    d.polygon(shield, fill=col + (alpha,), outline=GOLD + (alpha,), width=3)
    if emblem == "lili":      # fleur-de-lis emas Philip
        d.polygon([(bx, by - 18), (bx + 6, by - 4), (bx - 6, by - 4)],
                  fill=GOLD + (alpha,))
        d.ellipse([bx - 13, by - 8, bx - 3, by + 4], fill=GOLD + (alpha,))
        d.ellipse([bx + 3, by - 8, bx + 13, by + 4], fill=GOLD + (alpha,))
        d.rectangle([bx - 8, by + 5, bx + 8, by + 9], fill=GOLD + (alpha,))
        d.polygon([(bx - 4, by + 9), (bx + 4, by + 9), (bx, by + 18)],
                  fill=GOLD + (alpha,))
    else:                     # sayap emas Venesia Dandolo (abstrak)
        d.polygon([(bx - 14, by + 8), (bx + 12, by - 16), (bx + 14, by - 4),
                   (bx - 4, by + 12)], fill=GOLD + (alpha,))
        d.ellipse([bx - 6, by - 6, bx + 6, by + 6], fill=CREAM + (alpha,))
    record_box(f"panji:{name}", (bx - 20, by - 24, bx + 20, by + 26))
    draw_name_plate(d, bx, by - 44, name, "mm", 0, 0, alpha=alpha)

def draw_tokens(d, xy_from, xy_to, prog, col, n=6, stop_px=52):
    """Rantai panji kecil/tombak tinta bergerak; berhenti di tepi
    cincin kota, tidak menumpuk di pin (review Opus)."""
    vx, vy = xy_to[0] - xy_from[0], xy_to[1] - xy_from[1]
    dist = math.hypot(vx, vy) or 1
    end = (xy_to[0] - vx / dist * stop_px, xy_to[1] - vy / dist * stop_px)
    for i in range(n):
        u = min(max(prog * 1.3 - i * 0.07, 0.0), 1.0)
        x = lerp(xy_from[0], end[0], ease(u))
        y = lerp(xy_from[1], end[1], ease(u)) + (i % 2) * 14 - 7
        d.line([x, y + 14, x, y - 16], fill=INK + (255,), width=3)
        d.polygon([(x, y - 16), (x + 20, y - 10), (x, y - 4)],
                  fill=col + (255,), outline=HALO + (255,), width=2)
        d.polygon([(x - 3, y - 16), (x + 3, y - 16), (x, y - 24)],
                  fill=(210, 210, 205, 255), outline=INK + (255,), width=1)

def draw_siege(d, x, y, col, prog, alpha=255):
    """Kepungan: panji kecil melingkar di tepi cincin kastel."""
    for i in range(7):
        ang = i / 7 * math.pi * 2 + 0.4
        r = lerp(150, 58, ease(prog))
        tx, ty = x + r * math.cos(ang), y + r * math.sin(ang) * 0.72
        d.line([tx, ty + 12, tx, ty - 14], fill=INK + (alpha,), width=3)
        d.polygon([(tx, ty - 14), (tx + 18, ty - 8), (tx, ty - 2)],
                  fill=col + (alpha,), outline=HALO + (alpha,), width=2)

def draw_city_label(d, x, y, text, anchor, dx, dy, alpha=255):
    if alpha <= 0:
        return
    d.text((x + dx, y + dy), text, font=R.font(32), fill=INK + (alpha,),
           anchor=anchor, stroke_width=3, stroke_fill=HALO + (min(alpha, 240),))

def base_frame(map1280):
    img = Image.new("RGBA", (1280, 720), SUB_BG + (255,))
    img.paste(map1280.convert("RGBA"), (0, 0))
    return img

# ---------- placeholder useless mouths ----------
def placeholder_img():
    if USELESS_STILL:
        im = Image.open(USELESS_STILL).convert("RGB")
        scale = max(1280 / im.width, 623 / im.height)
        im = im.resize((round(im.width * scale), round(im.height * scale)),
                       Image.LANCZOS)
        x = (im.width - 1280) // 2; y = (im.height - 623) // 2
        return im.crop((x, y, x + 1280, y + 623))
    Wd, Hd = 1280, 623
    yy = np.linspace(0, 1, Hd)[:, None]
    top = np.array([52, 58, 70], float); mid = np.array([96, 92, 84], float)
    bot = np.array([196, 192, 182], float)
    arr = np.where(yy < 0.62, top + (mid - top) * (yy / 0.62),
                   mid + (bot - mid) * ((yy - 0.62) / 0.38))
    img = Image.fromarray(np.repeat(arr[:, None, :], Wd, axis=1)
                          .astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    # kastel siluet kanan di bukit, gerbang tertutup kiri-tengah,
    # garis Prancis jauh kiri, warga kecil di antara (skema placeholder)
    d.polygon([(820, 470), (1280, 380), (1280, 623), (760, 623)],
              fill=(70, 66, 62, 255))
    for (x, y, w, h) in [(1010, 210, 90, 210), (1120, 170, 70, 250),
                         (920, 260, 70, 170), (980, 300, 220, 130)]:
        d.rectangle([x, y, x + w, y + h], fill=(44, 42, 46, 255))
        d.polygon([(x - 6, y), (x + w / 2, y - 42), (x + w + 6, y)],
                  fill=(36, 34, 40, 255))
    d.rectangle([430, 300, 560, 500], fill=(40, 36, 34, 255))   # gerbang
    d.rectangle([478, 380, 512, 500], fill=(24, 20, 18, 255))
    for i in range(5):
        d.line([438 + i * 28, 300, 438 + i * 28, 500],
               fill=(90, 80, 66, 200), width=4)
    d.line([60, 500, 300, 500], fill=(34, 74, 168, 255), width=7)  # garis Prancis
    for i in range(9):   # warga terjepit di antara
        x = 330 + i * 46 + (i % 3) * 9; y = 492 + (i % 2) * 16
        d.ellipse([x - 7, y - 34, x + 7, y - 20], fill=(30, 28, 30, 255))
        d.polygon([(x - 10, y + 26), (x, y - 22), (x + 10, y + 26)],
                  fill=(38, 34, 36, 255))
    d.rectangle([28, 26, 760, 118], fill=(24, 18, 12, 215))
    d.text((48, 40), "PLACEHOLDER — STILL #9 “USELESS MOUTHS”",
           font=R.font(27, "sans-bold"), fill=(245, 220, 160, 255))
    d.text((48, 78), "menunggu still final · bukan gambar final · s39 tidak dipakai di sini",
           font=R.font(20, "sans-bold"), fill=CREAM + (255,))
    return img.convert("RGB")

PH = placeholder_img()
s39 = Image.open(os.path.join(
    PROD, "segmen-04/still/s39-v081-gaillard-jatuh-1204.png")).convert("RGB")

# ---------- panah armada ----------
route_work = [(x / 2, y / 2) for x, y in route_px]
def arrow_frame_pts(box):
    return [((x - box[0]) * 1280 / (box[2] - box[0]),
             (y - box[1]) * 623 / (box[3] - box[1])) for x, y in route_work]
_box2100 = cam_box(fra, (22.0, 40.6), 2100)
_path = np.asarray(arrow_frame_pts(_box2100))  # poliline = geometri gate rute laut
_seg = np.hypot(np.diff(_path[:, 0]), np.diff(_path[:, 1]))
ARROW_LEN = float(_seg.sum())
ARROW_DUR = min(6.0, max(5.0, ARROW_LEN / 242.0))
ARROW_RATE = ARROW_LEN / ARROW_DUR
print(f"panah {ARROW_LEN:.0f}px frame, tumbuh {ARROW_DUR:.2f}dtk, "
      f"{ARROW_RATE:.0f}px/dtk")

def draw_arrow(d, box, frac, alpha=255):
    pts = arrow_frame_pts(box)
    path = np.asarray(pts, float)
    seg = np.hypot(np.diff(path[:, 0]), np.diff(path[:, 1]))
    cum = np.concatenate([[0], np.cumsum(seg)])
    total = cum[-1]; grown = total * min(max(frac, 0.0), 1.0)
    if grown < 4:
        return
    body = grown
    for width, fill in ((12, (52, 40, 28, int(alpha * 0.85))),
                        (7, R.VENICE_TERRA + (alpha,))):  # terakota tepi tinta
        s = 0.0
        while s < body:
            e = min(body, s + 10000)  # garis utuh, bukan putus-putus
            i0, i1 = np.searchsorted(cum, s), np.searchsorted(cum, e)
            sub = [tuple(path[max(i0 - 1, 0)])] + \
                  [tuple(p) for p in path[i0:i1 + 1]]
            if len(sub) >= 2:
                d.line(sub, fill=fill, width=width, joint="curve")
            s = e + 14
    tip = path[min(np.searchsorted(cum, grown), len(path) - 1)]
    # rantai 6 ikon kapal bergerak sepanjang rute (HistoryMarche):
    # kapal terdepan di ujung garis, sisanya mengikuti di belakang
    for i in range(6):
        s_ship = grown - i * 58
        if s_ship < 0:
            continue
        sx = float(np.interp(s_ship, cum, path[:, 0]))
        sy = float(np.interp(s_ship, cum, path[:, 1]))
        j = min(np.searchsorted(cum, s_ship + 8), len(path) - 1)
        ang = math.atan2(path[j, 1] - sy, path[j, 0] - sx)
        ship = Image.new("RGBA", (56, 56), (0, 0, 0, 0))
        sd = ImageDraw.Draw(ship)
        sd.polygon([(8, 38), (48, 38), (40, 48), (16, 48)],
                   fill=R.VENICE_TERRA + (alpha,),
                   outline=INK + (alpha,), width=2)      # lambung
        sd.line([28, 38, 28, 10], fill=INK + (alpha,), width=3)
        sd.polygon([(28, 10), (28, 34), (44, 34)],
                   fill=CREAM + (alpha,), outline=INK + (alpha,),
                   width=2)                               # layar
        sd.polygon([(28, 14), (28, 34), (16, 34)],
                   fill=(232, 190, 90, alpha), outline=INK + (alpha,),
                   width=2)
        # cerminkan arah + batasi kemiringan +-15 derajat
        deg = math.degrees(ang)
        if deg > 90 or deg < -90:
            ship = ship.transpose(Image.FLIP_LEFT_RIGHT)
            deg = 180 - deg if deg > 0 else -180 - deg
        deg = max(-15.0, min(15.0, deg))
        ship = ship.rotate(-deg, resample=Image.BILINEAR,
                           center=(28, 32))
        d._image.alpha_composite(ship, (int(sx - 28), int(sy - 32)))

# ---------- linimasa ----------
GAP = 0.5
segments = []          # (nama, t0, t1)
vo_place = []          # (id, t0)
cues = []              # (t0, t1, teks)
t = 0.0
def add_vo(ids, seg_name):
    global t
    t0 = t
    for i, vid in enumerate(ids):
        if i:
            t += GAP
        vo_place.append((vid, t))
        # cue per kalimat, proporsional kata
        text = VO[vid]["teks"]; dur = vo_dur(vid)
        sents = [s.strip() for s in text.replace("·", " ").split(". ")
                 if s.strip()]
        sents = [s if s.endswith(".") else s + "." for s in sents]
        words = [max(len(s.split()), 1) for s in sents]
        ct = t
        for s, w in zip(sents, words):
            cd = dur * w / sum(words)
            cues.append((ct, ct + cd, s)); ct += cd
        t += dur
    segments.append((seg_name, t0, t))
    return t0, t

add_vo(["V076", "V077", "V078"], "gaillard1203")
t += GAP
add_vo(["V079", "V080", "V080·2", "V080·3"], "useless")
segments.append(("hening", t, t + 4.0)); t += 4.0
segments.append(("tirai", t, t + 4.0)); t += 4.0
segments.append(("panah", t, t + ARROW_DUR)); t += ARROW_DUR
add_vo(["V042"], "armada")
segments.append(("kembali", t, t + 2.0)); t += 2.0
add_vo(["V106"], "v106")
segments.append(("senyap", t, t + 4.6)); t += 4.6
add_vo(["V107"], "v107")
add_vo(["V108"], "v108")
segments.append(("ekor", t, t + 1.2)); t += 1.2
TOTAL = t
SEG = {n: (a, b) for n, a, b in segments}
print("linimasa:", [(n, round(a, 1), round(b, 1)) for n, a, b in segments],
      "total", round(TOTAL, 2))

def subtitle_at(tt):
    for a, b, s in cues:
        if a <= tt < b:
            return s
    return None

RADII_END = {1: {"Gaillard": 27.0},
             2: {"Gaillard": 27.0, "Falaise": 95.0, "Caen": 105.0},
             3: {"Gaillard": 27.0, "Falaise": 95.0, "Caen": 105.0,
                 "Rouen": 65.0},
             4: {"Gaillard": 220.0, "Falaise": 220.0, "Caen": 220.0,
                 "Rouen": 220.0}}
_prev_radii = {}
def check_monoton(radii):
    for c, r in radii.items():
        assert r >= _prev_radii.get(c, 0.0) - 1e-9, (c, r, _prev_radii)
        _prev_radii[c] = max(_prev_radii.get(c, 0.0), r)

SEINE_LL = [(2.352, 48.857), (2.22, 48.92), (2.05, 48.98), (1.95, 49.02),
            (1.80, 49.08), (1.68, 49.04), (1.58, 49.14), (1.48, 49.20),
            (1.403, 49.238), (1.32, 49.30), (1.22, 49.34), (1.16, 49.40),
            (1.099, 49.443), (1.00, 49.44), (0.88, 49.47), (0.72, 49.44),
            (0.55, 49.45), (0.38, 49.42), (0.22, 49.46), (0.11, 49.49)]

def r1_frame(center, km, radii, date_text, family, strip, subtitle,
             labels=None, roll=None, panel_alpha=0.0, pulses=None,
             panel_slide=0.0, banners=None, tokens=None, plaque=None,
             cv=None, river_prog=0.0, siege=None):
    """pulses: (kota,label,anchor,dx,dy,alpha,umur_dtk,ikon) — satu
    tempat aktif penuh; banners: (kota,nama,warna,alpha,dx,lambang);
    tokens: (dari_lonlat,kota,prog,warna); siege: (kota,prog,warna)."""
    cv = cv or CV_R1
    check_monoton(radii)
    m, box = crop_map(cv.comp(radii), cv.fr, center, km, cv.km)
    img = base_frame(m)
    d = ImageDraw.Draw(img, "RGBA")
    if river_prog > 0:
        pts = [lonlat_xy(cv.fr, box, lo, la) for lo, la in SEINE_LL]
        seg = [math.hypot(pts[k + 1][0] - pts[k][0],
                          pts[k + 1][1] - pts[k][1])
               for k in range(len(pts) - 1)]
        total = sum(seg); grown = total * min(river_prog, 1.0)
        acc = 0.0; draw_pts = [pts[0]]
        for k, sg in enumerate(seg):
            if acc + sg <= grown:
                draw_pts.append(pts[k + 1]); acc += sg
            else:
                u = (grown - acc) / sg if sg else 0
                draw_pts.append((lerp(pts[k][0], pts[k + 1][0], u),
                                 lerp(pts[k][1], pts[k + 1][1], u)))
                break
        if len(draw_pts) >= 2:
            d.line(draw_pts, fill=(250, 240, 200, 220), width=9,
                   joint="curve")
            d.line(draw_pts, fill=(120, 180, 220, 255), width=4,
                   joint="curve")
    if panel_alpha > 0:
        px, py, pw, ph = 24, 72, 600, 450
        lay = Image.new("RGBA", (1280, 720), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        ld.rectangle([px + 7, py + 9, px + pw + 7, py + ph + 9],
                     fill=(30, 22, 14, 150))
        lay = lay.filter(ImageFilter.GaussianBlur(6))
        pp = s39.resize((pw, ph), Image.LANCZOS).convert("RGBA")
        pd = ImageDraw.Draw(pp, "RGBA")
        pd.rectangle([0, 0, pw - 1, ph - 1], outline=SEPIA + (255,), width=3)
        pd.text((pw - 12, ph - 10), "AI generated",
                font=R.font(15, "sans-bold"), fill=CREAM + (200,),
                anchor="rb", stroke_width=2,
                stroke_fill=(30, 22, 14, 200))
        lay.alpha_composite(pp, (px - int(46 * (1 - panel_slide)), py))
        if panel_alpha < 1:
            arr = np.asarray(lay).copy()
            arr[:, :, 3] = (arr[:, :, 3] * panel_alpha).astype(np.uint8)
            lay = Image.fromarray(arr, "RGBA")
        img.alpha_composite(lay)
        d = ImageDraw.Draw(img, "RGBA")
        record_box("panel", (px, py, px + pw, py + ph))
    for city, (anchor, dx, dy, alpha) in (labels or {}).items():
        x, y = lonlat_xy(cv.fr, box, *B.CITIES[city])
        draw_name_plate(d, x, y, city, anchor, dx, dy, int(255 * alpha))
    for city, label, anchor, dx, dy, alpha, age, icon in (pulses or []):
        x, y = lonlat_xy(cv.fr, box, *B.CITIES[city])
        col = R.FRANCE_BLUE if radii.get(city, 0) >= 10 else RED_PIN
        draw_pulse_pin(d, x, y, col, age, alpha=int(255 * alpha),
                       icon=icon, name=city)
        if label:
            draw_name_plate(d, x, y, label, anchor, dx, dy,
                            int(255 * alpha))
    for from_ll, city, prog, col in (tokens or []):
        draw_tokens(d, lonlat_xy(cv.fr, box, *from_ll),
                    lonlat_xy(cv.fr, box, *B.CITIES[city]), prog, col)
    if siege:
        city, prog, col = siege
        x, y = lonlat_xy(cv.fr, box, *B.CITIES[city])
        draw_siege(d, x, y, col, prog)
    for city, name, col, alpha, dx, emblem, dy in (banners or []):
        x, y = lonlat_xy(cv.fr, box, *B.CITIES[city])
        draw_banner(d, x, y, name, col, alpha=int(255 * alpha), dx=dx,
                    emblem=emblem, dy=dy)
    draw_year_family(d, date_text, family, strip)
    draw_subtitle(d, subtitle)
    return img.convert("RGB")

ARM_CITIES = {"Zara": (15.231, 44.119),
              "Constantinople": (28.978, 41.008)}
def armada_frame(center, km, arrow_frac, date_text, subtitle, roll=None,
                 arrow_alpha=255, pulses=None, plaque=None,
                 banner_tip=None):
    m, box = crop_map(arm_w, fra, center, km)
    img = base_frame(m)
    d = ImageDraw.Draw(img, "RGBA")
    if arrow_frac > 0:
        draw_arrow(d, box, arrow_frac, alpha=arrow_alpha)
    for city, alpha, age in (pulses or []):
        x, y = lonlat_xy(fra, box, *ARM_CITIES[city])
        draw_pulse_pin(d, x, y, RED_PIN, age, alpha=int(255 * alpha),
                       icon="jangkar", name=city)
    if banner_tip is not None:
        pts = arrow_frame_pts(box)
        path = np.asarray(pts, float)
        seg = np.hypot(np.diff(path[:, 0]), np.diff(path[:, 1]))
        cum = np.concatenate([[0], np.cumsum(seg)])
        s_tip = cum[-1] * min(max(banner_tip, 0.0), 1.0)
        tx = float(np.interp(s_tip, cum, path[:, 0]))
        ty = float(np.interp(s_tip, cum, path[:, 1]))
        draw_banner(d, tx, ty, "Dandolo", R.VENICE_TERRA, dx=64,
                    emblem="sayap")
    draw_year_family(d, date_text, "Crusade", R.VENICE_TERRA)
    draw_subtitle(d, subtitle)
    return img.convert("RGB")

def frame_at(tt):
    sub = subtitle_at(tt)
    a, b = SEG["gaillard1203"]
    if tt < b:
        # Seine menyala Paris->Gaillard->Rouen SEBELUM cincin kota;
        # kamera push 760->430 km (Rouen-Gaillard akhir +-96 px)
        u = ease((tt - a) / (b - a))
        v077 = a + vo_dur("V076") + GAP
        v078 = v077 + vo_dur("V077") + GAP
        gaillard_at = v077 + 1.5    # jeda klausa terukur 3,25; kata ~1,7
        rouen_at = v077 + 5.3       # klausa kedua mulai 3,64; Rouen ~5,5
        if tt < v077:
            river = 0.0
        elif tt < gaillard_at:
            river = 0.45 * ease((tt - v077) / (gaillard_at - v077))
        elif tt < rouen_at:
            river = lerp(0.45, 0.62, ease((tt - gaillard_at) /
                                          (rouen_at - gaillard_at)))
        else:
            river = lerp(0.62, 1.0, ease((tt - rouen_at) / 3.0))
        pulses = []
        if tt >= gaillard_at:
            pulses.append(("Gaillard", "Château Gaillard", "lm", 42, -34,
                           1.0, tt - gaillard_at, "kastel"))
        if tt >= rouen_at:
            pulses = [("Rouen", "Rouen", "rm", -42, -34, 1.0,
                       tt - rouen_at, "menara")]
        siege = ("Gaillard", ease((tt - v078) / 2.2), R.FRANCE_BLUE) \
            if tt >= v078 else None
        banners = [("Gaillard", "Philip", R.FRANCE_BLUE,
                    ease((tt - v078 - 0.3) / 0.6), 68, "lili", -118)] \
            if tt >= v078 + 0.3 else []
        date = "Late summer 1203" if tt >= v078 else "1203"
        return r1_frame(lerp2((0.75, 49.45), (0.95, 49.38), u),
                        lerp(760, 430, u), {}, date, "England–France",
                        R.ANGEVIN_WINE, sub, pulses=pulses, cv=CV_SEINE,
                        river_prog=river, siege=siege, banners=banners)
    a, b = SEG["useless"]
    if tt < b + 4.0:
        u = (tt - a) / (b - a)
        scale = 1.0 + 0.10 * ease(min(u, 1.0))
        im = PH.resize((round(1280 * scale), round(623 * scale)),
                       Image.LANCZOS)
        x = (im.width - 1280) // 2; y = (im.height - 623) // 2
        still_fr = base_frame(im.crop((x, y, x + 1280, y + 623)))
        if tt - a < 1.3:
            gu = ease((tt - a) / 1.3)
            map_fr = r1_frame((0.95, 49.38), 430, {}, "Winter 1203",
                              "England–France", R.ANGEVIN_WINE, None,
                              cv=CV_SEINE, river_prog=1.0,
                              siege=("Gaillard", 1.0, R.FRANCE_BLUE),
                              pulses=[("Gaillard", None, "lm", 42, -34,
                                       1.0, 9.0, "kastel")])
            img = map_fr.convert("RGBA")
            w = int(120 + (1280 - 120) * gu); h = int(w * 623 / 1280)
            small = still_fr.crop((0, 0, 1280, 623)).resize((w, h),
                                                            Image.LANCZOS)
            img.paste(small, (int(700 - w / 2 * gu - 60 * (1 - gu)),
                              int(330 - h / 2)), small.convert("RGBA"))
            d = ImageDraw.Draw(img, "RGBA")
            draw_year_family(d, "Winter 1203", "England–France",
                             R.ANGEVIN_WINE)
            draw_subtitle(d, sub)
            return img.convert("RGB")
        img = still_fr
        d = ImageDraw.Draw(img, "RGBA")
        if USELESS_STILL:
            d.text((1264, 610), "AI generated",
                   font=R.font(16, "sans-bold"), fill=CREAM + (190,),
                   anchor="rb", stroke_width=2,
                   stroke_fill=(30, 22, 14, 190))
        dark = 0.0
        if tt > b - 2.0:
            dark = 0.55 * ease(min((tt - (b - 2.0)) / 2.0, 1.0))
        if tt >= b:
            dark = 0.55 + 0.35 * ease((tt - b) / 4.0)
        if dark > 0:
            img = Image.alpha_composite(
                img, Image.new("RGBA", (1280, 720),
                               (10, 8, 6, int(255 * dark))))
            d = ImageDraw.Draw(img, "RGBA")
        draw_year_family(d, "Winter 1203", "England–France",
                         R.ANGEVIN_WINE)
        draw_subtitle(d, sub if tt < b else None)
        return img.convert("RGB")
    a, b = SEG["tirai"]
    if tt < b:
        prog = (tt - a) / (b - a)
        m, _box = crop_map(arm_w, fra, (22.0, 39.6),
                           lerp(2100, 1960, ease(prog)))
        img = m.resize((1280, 720), Image.LANCZOS).convert("RGBA")
        img = Image.alpha_composite(
            img, Image.new("RGBA", (1280, 720), (24, 18, 12, 165)))
        d = ImageDraw.Draw(img, "RGBA")
        al = int(255 * ease(min(prog / 0.25, 1.0)) *
                 (1 - ease(max((prog - 0.82) / 0.18, 0.0))))
        d.text((640, 300), "1204–1206", font=R.font(66),
               fill=CREAM + (al,), anchor="mm")
        d.line([490, 352, 790, 352], fill=GOLD + (al,), width=3)
        txt = "THE MAP BREAKS"; f = R.font(36)
        widths = [d.textlength(c, font=f) for c in txt]
        x = 640 - (sum(widths) + 10 * (len(txt) - 1)) / 2
        for c, w in zip(txt, widths):
            d.text((x, 392), c, font=f, fill=CREAM + (al,), anchor="lm")
            x += w + 10
        d.text((640, 660), "AI generated images",
               font=R.font(17, "sans-bold"), fill=CREAM + (int(al * 0.55),),
               anchor="mm")
        return img.convert("RGB")
    a, b = SEG["panah"]
    if tt < b:
        lt = tt - a; frac = lt / (b - a); u = ease(frac)
        pulses = []
        if lt < 3.4:
            pulses.append(("Zara", 1.0, lt))
        if frac > 0.82:
            pulses = [("Constantinople", 1.0, lt - (b - a) * 0.82)]
        date = "June 1203" if frac > 0.72 else "April 1203"
        # pusat lat 40,0: seluruh rute di atas subtitle (gate f)
        return armada_frame(lerp2((20.9, 39.6), (23.0, 39.75), u),
                            lerp(2100, 1960, u), frac, date, None,
                            pulses=pulses, banner_tip=frac)
    a, b = SEG["armada"]
    if tt < b:
        lt = tt - a; u = ease(lt / (b - a))
        date = "June 1203" if lt < 5.21 else \
            ("Jan 1204" if lt < 10.40 else "Feb 1204")
        alpha = 255 if lt < 4.0 else int(255 * max(0.35, 1 - (lt - 4) / 2))
        age = lt if lt < 5.21 else lt - 5.21   # cincin lagi: takhta berganti
        pulses = [("Constantinople", 1.0, age)]
        return armada_frame(lerp2((23.0, 39.75), (25.6, 40.95), u),
                            lerp(1960, 1480, u), 1.0, date, sub,
                            arrow_alpha=alpha, pulses=pulses,
                            banner_tip=1.0 if lt < 5.0 else None)
    a, b = SEG["kembali"]
    if tt < b:
        lt = tt - a; u = ease(lt / (b - a))
        f_arm = armada_frame(lerp2((25.6, 40.95), (22.0, 39.6), u),
                             lerp(1480, 2100, u), 1.0, "Feb 1204", None,
                             arrow_alpha=int(255 * (1 - u * 0.8)))
        f_r1 = r1_frame(lerp2((0.55, 49.35), (0.95, 49.38), u),
                        lerp(1100, 460, u), {}, "Spring 1204",
                        "England–France", R.ANGEVIN_WINE, None,
                        cv=CV_SEINE, river_prog=1.0,
                        siege=("Gaillard", 1.0, R.FRANCE_BLUE),
                        pulses=[("Gaillard", None, "lm", 42, -34, u,
                                 9.0, "kastel")])
        img = Image.blend(f_arm, f_r1,
                          ease(min(max((lt - 0.7) / 0.7, 0), 1))
                          ).convert("RGBA")
        d = ImageDraw.Draw(img, "RGBA")
        ka = int(255 * math.sin(math.pi * min(max(lt / (b - a), 0), 1)))
        txt = "England–France · spring 1204"
        f = R.font(26, "sans-bold"); tw = d.textlength(txt, font=f)
        d.rectangle([640 - tw / 2 - 22, 548, 640 + tw / 2 + 22, 598],
                    fill=(30, 22, 14, int(ka * 0.85)))
        d.text((640, 573), txt, font=f, fill=CREAM + (ka,), anchor="mm")
        return img.convert("RGB")
    a, b = SEG["v106"]
    if tt < b:
        lt = tt - a
        panel = ease(lt / 0.8) if lt < 0.8 else \
            (1 - ease((lt - (vo_dur("V106") - 0.8)) / 0.8)
             if lt > vo_dur("V106") - 0.8 else 1.0)
        # kepungan sudah terpasang; kata Gaillard ~9,9 (klausa 9,69),
        # cincin 9,9, warna menyebar SESUDAHNYA 10,4-12,1
        spread = ease((lt - 10.4) / 1.7)
        radii = {"Gaillard": 27.0 * spread} if spread > 0 else {}
        pulses = [("Gaillard", "Château Gaillard", "lm", 42, -34, 1.0,
                   lt - 9.9, "kastel")] if lt >= 9.9 else \
                 [("Gaillard", None, "lm", 42, -34, 0.9, 9.0, "kastel")]
        date = "Mar 1204" if lt >= 9.69 else "Spring 1204"
        return r1_frame((0.95, 49.38), lerp(460, 430, ease(lt / vo_dur("V106"))),
                        radii, date, "England–France", R.FRANCE_BLUE, sub,
                        panel_alpha=max(panel, 0.0),
                        panel_slide=ease(lt / 0.8), pulses=pulses,
                        banners=[("Gaillard", "Philip", R.FRANCE_BLUE,
                                  1.0, 68, "lili", -118)],
                        cv=CV_SEINE, river_prog=1.0,
                        siege=("Gaillard", 1.0, R.FRANCE_BLUE))
    a, b = SEG["senyap"]
    if tt < b:
        # Falaise dulu, baru Caen; token tiba -> cincin -> warna
        lt = tt - a; u = ease(lt / (b - a))
        radii = {"Gaillard": 27.0}
        pulses, tokens = [], []
        if lt < 2.6:
            tokens = [((1.403, 49.238), "Falaise",
                       ease(lt / 1.1), R.FRANCE_BLUE)]
            if lt >= 1.1:
                pulses = [("Falaise", "Falaise", "rm", -42, 52, 1.0,
                           lt - 1.1, "kastel")]
            radii["Falaise"] = 95.0 * ease((lt - 1.3) / 1.0)
            banner_city = "Falaise"
        else:
            radii["Falaise"] = 95.0
            tokens = [((-0.195, 48.893), "Caen",
                       ease((lt - 2.0) / 1.0), R.FRANCE_BLUE)]
            if lt >= 3.0:
                pulses = [("Caen", "Caen", "lm", 42, -52, 1.0,
                           lt - 3.0, "menara")]
            radii["Caen"] = 105.0 * ease((lt - 3.2) / 1.2)
            banner_city = "Caen"
        return r1_frame(lerp2((0.95, 49.38), (0.05, 49.30), u),
                        lerp(430, 900, u), radii, "May 1204",
                        "England–France", R.FRANCE_BLUE, None,
                        pulses=pulses, tokens=tokens, cv=CV_SEINE,
                        banners=[(banner_city, "Philip", R.FRANCE_BLUE,
                                  1.0, 56, "lili", -118)])
    a, b = SEG["v107"]
    if tt < b:
        lt = tt - a
        # token Caen->Rouen tiba 1,5; cincin 1,6 (kata Rouen ~1,9);
        # warna menyebar sesudah token tiba 1,9-3,4; TANPA panji John
        spread = ease((lt - 1.9) / 1.5)
        radii = dict(RADII_END[2]); radii["Rouen"] = 65.0 * spread
        pulses = [("Rouen", "Rouen", "rm", -42, -34, 1.0,
                   lt - 1.6, "menara")] if lt >= 1.6 else []
        tokens = [((-0.37, 49.18), "Rouen", ease(lt / 1.5),
                   R.FRANCE_BLUE)]
        banners = [("Rouen", "Philip", R.FRANCE_BLUE,
                    ease((lt - 2.2) / 0.6), 68, "lili", -118)] if lt >= 2.2 else []
        return r1_frame(lerp2((0.05, 49.30), (0.85, 49.38),
                              ease(min(lt / 1.8, 1.0))),
                        lerp(900, 440, ease(min(lt / 1.8, 1.0))), radii,
                        "June 1204", "England–France", R.FRANCE_BLUE, sub,
                        pulses=pulses, tokens=tokens, banners=banners,
                        cv=CV_SEINE, river_prog=1.0)
    a, b = SEG["v108"]
    lt = tt - a
    spread = ease((lt - 0.3) / 2.5)
    radii = {c: lerp(RADII_END[3][c], 220.0, spread) for c in RADII_END[3]}
    pulses = [("Rouen", "Rouen" if lt < 2.5 else None, "rm", -42, -34,
               1.0, lt + 2.0, "menara")]
    return r1_frame(lerp2((0.85, 49.38), (0.10, 49.35), ease(lt / 7.0)),
                    lerp(440, 980, ease(lt / 7.0)), radii, "June 1204",
                    "England–France", R.FRANCE_BLUE,
                    sub if tt < b else None, pulses=pulses, cv=CV_SEINE,
                    river_prog=1.0)

# ---------- frame kunci + cek tabrakan simbol (SEBELUM MP4) ----------
MODE = "kunci" if "--kunci" in sys.argv else "full"
_v077 = SEG["gaillard1203"][0] + vo_dur("V076") + GAP
_v078 = _v077 + vo_dur("V077") + GAP
KEYS = [("00-v077-seine-gaillard", _v077 + 2.2),
        ("01-v077-rouen", _v077 + 6.0),
        ("02-v078-kepungan-gaillard", _v078 + 2.4),
        ("03-still09-useless", SEG["useless"][0] + 8.0),
        ("04-tirai-tanpa-panah", SEG["tirai"][0] + 2.0),
        ("05-armada-corfu-april1203", SEG["panah"][0] + ARROW_DUR * 0.45),
        ("06-armada-konstantinopel", SEG["armada"][0] + 1.0),
        ("07-v106-panel-spring1204", SEG["v106"][0] + 4.0),
        ("08-v106-gaillard-jatuh-mar1204", SEG["v106"][1] - 0.2),
        ("09-senyap-falaise-may1204", SEG["senyap"][0] + 2.2),
        ("10-senyap-caen-may1204", SEG["senyap"][0] + 4.2),
        ("11-v107-rouen-june1204", SEG["v107"][0] + 3.0),
        ("12-v108-normandia-biru", SEG["v108"][1] - 0.4)]
for name, tt in KEYS:
    RECORD_T[0] = round(tt, 2)
    frame_at(tt).save(os.path.join(OUT, f"frame-tahap2b-{name}.png"))
    print("frame kunci", name, round(tt, 1))
RECORD_T[0] = None
# cek tabrakan: pasangan kotak simbol di frame kunci yang sama,
# kecuali cincin+ikon kota yang sama (konsentris disengaja)
tabrakan = []
for name, tt in KEYS:
    boxes = [(n, b) for t_, n, b in SYMBOL_BOXES if t_ == round(tt, 2)]
    for i1 in range(len(boxes)):
        for i2 in range(i1 + 1, len(boxes)):
            (n1, b1), (n2, b2) = boxes[i1], boxes[i2]
            if n1.split(":")[-1] == n2.split(":")[-1] and \
                    {n1.split(":")[0], n2.split(":")[0]} <= {"cincin", "ikon"}:
                continue
            ox = min(b1[2], b2[2]) - max(b1[0], b2[0])
            oy = min(b1[3], b2[3]) - max(b1[1], b2[1])
            if ox > 0 and oy > 0:
                tabrakan.append({"frame": name, "a": n1, "b": n2,
                                 "tumpang_px": [ox, oy],
                                 "luas_px2": ox * oy})
print("CEK TABRAKAN SIMBOL:", json.dumps(tabrakan, ensure_ascii=False))
thumbs = [Image.open(os.path.join(OUT, f"frame-tahap2b-{n}.png"))
          .resize((640, 360), Image.LANCZOS) for n, _ in KEYS]
sheet = Image.new("RGB", (640 * 3, 360 * 5), (20, 16, 12))
for i_, th in enumerate(thumbs):
    sheet.paste(th, ((i_ % 3) * 640, (i_ // 3) * 360))
sheet.save(os.path.join(OUT, "kontak-tahap2b.jpg"), quality=88)
with open(os.path.join(OUT, "cek-tabrakan-simbol.json"), "w") as fh:
    json.dump({"frame_kunci": [n for n, _ in KEYS],
               "tabrakan": tabrakan,
               "jumlah_tabrakan": len(tabrakan)}, fh, indent=2,
              ensure_ascii=False)
if MODE == "kunci":
    print("MODE KUNCI selesai; MP4 tidak dirender.")
    sys.exit(0)

# ---------- tiga klip pendek senyap (syarat review Opus) ----------
CLIPS = [("klip-kepungan-gaillard", _v077, SEG["useless"][0] + 1.3),
         ("klip-armada", SEG["panah"][0], SEG["armada"][0] + 3.0),
         ("klip-rouen-jatuh", SEG["v107"][0] - 1.0, SEG["v108"][0] + 2.0)]
for cname, t0, t1 in CLIPS:
    _prev_radii.clear()  # cek monoton per lintasan kronologis
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo",
         "-pix_fmt", "rgb24", "-s", "1280x720", "-r", "15", "-i", "-",
         "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
         "-pix_fmt", "yuv420p", os.path.join(OUT, cname + ".mp4")],
        stdin=subprocess.PIPE)
    tt = t0
    while tt < t1:
        proc.stdin.write(frame_at(tt).tobytes()); tt += 1 / 15
    proc.stdin.close(); proc.wait()
    print("klip", cname, round(t1 - t0, 1), "dtk")

# ---------- audio: VO per onset + loudnorm dua lolos ----------
inputs, filters = [], []
for i, (vid, start) in enumerate(vo_place):
    inputs += ["-i", os.path.join(PROD, "vo-v3192", VO[vid]["file"])]
    filters.append(f"[{i}:a]aresample=48000,adelay={int(start*1000)}|"
                   f"{int(start*1000)}[a{i}]")
filters.append("".join(f"[a{i}]" for i in range(len(vo_place))) +
               f"amix=inputs={len(vo_place)}:normalize=0,"
               f"apad=whole_dur={TOTAL:.3f}[out]")
raw_wav = os.path.join(TMP, "vo-rakit.wav")
subprocess.run(["ffmpeg", "-y", "-v", "error"] + inputs +
               ["-filter_complex", ";".join(filters), "-map", "[out]",
                "-t", f"{TOTAL:.3f}", raw_wav], check=True)
meas = subprocess.run(
    ["ffmpeg", "-i", raw_wav, "-af",
     "loudnorm=I=-16:TP=-1.0:LRA=11:print_format=json",
     "-f", "null", "-"], capture_output=True, text=True)
mj = json.loads(meas.stderr[meas.stderr.rindex("{"):meas.stderr.rindex("}") + 1])
print("loudnorm ukur:", mj)
norm_wav = os.path.join(TMP, "vo-norm.wav")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw_wav, "-af",
                f"loudnorm=I=-16:TP=-1.0:LRA=11:measured_I={mj['input_i']}:"
                f"measured_TP={mj['input_tp']}:measured_LRA={mj['input_lra']}:"
                f"measured_thresh={mj['input_thresh']}:"
                f"offset={mj['target_offset']}:linear=true",
                "-ar", "48000", norm_wav], check=True)

# ---------- encode video (pipe frame) + mux ----------
silent = os.path.join(TMP, "silent.mp4")
proc = subprocess.Popen(
    ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
     "-s", "1280x720", "-r", str(FPS), "-i", "-", "-an",
     "-c:v", "libx264", "-preset", "medium", "-crf", "18",
     "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
_prev_radii.clear()
nframes = int(round(TOTAL * FPS))
for fi in range(nframes):
    proc.stdin.write(frame_at(fi / FPS).tobytes())
    if fi % 300 == 0:
        print("frame", fi, "/", nframes, flush=True)
proc.stdin.close(); proc.wait()
assert proc.returncode == 0
out_mp4 = os.path.join(OUT, "uji-90-detik-tahap2b.mp4")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", silent, "-i", norm_wav,
                "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                "-shortest", out_mp4], check=True)

# ---------- verifikasi akhir ----------
probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "format=duration,size", "-of", "json", out_mp4],
                       capture_output=True, text=True)
fin = subprocess.run(["ffmpeg", "-i", out_mp4, "-af",
                      "loudnorm=I=-16:TP=-1.0:LRA=11:print_format=json",
                      "-f", "null", "-"], capture_output=True, text=True)
fj = json.loads(fin.stderr[fin.stderr.rindex("{"):fin.stderr.rindex("}") + 1])
panel_dur = vo_dur("V106")  # masuk lt=0, keluar selesai akhir V106
ukur = {
    "file": "uji-90-detik-tahap2b.mp4",
    "durasi_dtk": round(TOTAL, 2),
    "linimasa": [{"segmen": n, "mulai": round(a, 2), "selesai": round(b, 2)}
                 for n, a, b in segments],
    "gate_monoton_antar_langkah_L28": info1["gate_monoton_antar_langkah_L28"],
    "cek_kota_biru_per_langkah": info1["cek_kota_biru_per_langkah"],
    "radius_cakram_km_per_langkah": info1["radius_cakram_km_per_langkah"],
    "gate_rute_laut_L28": infoa["gate_rute_laut_L28"],
    "panah": {"panjang_px_frame": round(ARROW_LEN, 1),
              "tumbuh_dtk": round(ARROW_DUR, 2),
              "laju_px_per_dtk": round(ARROW_RATE, 1),
              "tahun_mulai": 1203, "di_tirai": False},
    "gate_motion_L29": {
        "pin_px_diameter": 44, "ikon_px": 44, "cincin_px_diameter": "52-72 krem tepi gelap, sekali mengembang",
        "tabrakan_simbol_frame_kunci": tabrakan,
        "simbol_saat_disebut": [
            "Gaillard V077 pelat di kata (<=0,3 dtk, taksiran proporsional kata)",
            "Rouen V077 simbol 0,2 dtk sebelum kata",
            "Constantinople V042 cincin jangkar sejak awal baris",
            "Gaillard V106 pelat+biru radial di klausa fallen",
            "Falaise/Caen senyap cincin+pelat+token saat rambatan",
            "Rouen V107 cincin+pelat 0,2 dtk sebelum kata Rouen"],
        "armada": "rantai 6 ikon kapal cermin +-15deg + garis terakota tepi tinta termask laut, lewat Corfu",
    "panji_heraldik": ["Philip lili@Gaillard/Falaise/Caen/Rouen", "Dandolo sayap@armada"], "panji_john_rouen": "DIBUANG (John pergi Des 1203)"},
    "panel_v106": {"masuk": "awal V106 (fade 0,8 dtk)",
               "tampil_dtk": round(panel_dur, 2), "caption": None},
    "useless_mouths": {"still": USELESS_STILL,
                   "placeholder_bertanda": USELESS_STILL is None,
                   "s39_dipakai": False},
    "loudness_final": {"input_i_LUFS": fj["input_i"],
                   "input_tp_dBTP": fj["input_tp"]},
    "ffprobe": json.loads(probe.stdout)["format"],
}
with open(os.path.join(OUT, "ukur-tahap2b.json"), "w") as fh:
    json.dump(ukur, fh, indent=2, ensure_ascii=False)
print(json.dumps(ukur, indent=2, ensure_ascii=False))
