"""Base render + paper-UI kit (icons, banners, arrows, cards, frame)."""
import math
import numpy as np, cv2
from PIL import Image, ImageDraw
from engine import *

# ---------------------------------------------------------------- base render
def lab_ramp(stops, dL=0.0, cs=1.0):
    """stops: [(elev_m, L, C, hue_deg)] -> [(elev, (r,g,b))] via CIELAB."""
    out = []
    for el, L, C, h in stops:
        a, b_ = C * cs * math.cos(math.radians(h)), C * cs * math.sin(math.radians(h))
        px = cv2.cvtColor(np.array([[[L + dL, a, b_]]], np.float32), cv2.COLOR_Lab2RGB)[0, 0] * 255
        out.append((el, tuple(float(v) for v in px)))
    return out

BEIGE = [(0, 82, 10, 82), (150, 80, 11, 82), (400, 77, 12, 80), (900, 74, 12, 78), (1600, 70, 11, 76), (3000, 80, 8, 75), (4200, 90, 4, 75)]

def mean_lab(img, land):
    m = cv2.erode(land.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    lab = cv2.cvtColor(np.clip(img, 0, 255).astype(np.float32) / 255, cv2.COLOR_RGB2Lab)[m]
    return float(lab[:, 0].mean()), float(np.hypot(lab[:, 1], lab[:, 2]).mean())

def measure_relief(fac, land, patch=32):
    """review-v14 style metric (defined in README): median over land patches of std of the 8-bit hillshade.
    hillshade8 = clip(128*fac); patches of `patch` final px, kept only when >=90% land."""
    hs8 = cv2.resize(np.clip(128 * fac, 0, 255), (MW, MH), interpolation=cv2.INTER_AREA)
    lm = cv2.resize(land.astype(np.float32), (MW, MH), interpolation=cv2.INTER_AREA)
    sd = []
    for y in range(0, MH - patch + 1, patch):
        for x in range(0, MW - patch + 1, patch):
            if lm[y:y + patch, x:x + patch].mean() >= 0.9:
                sd.append(hs8[y:y + patch, x:x + patch].std())
    return float(np.median(sd)) if sd else float('nan')

PAPER_LAND = np.array([238, 229, 208], np.float32)

# Border GRADASI ep2+ TERKUNCI (vonis Skipper 2026-12-21 16:47 "gradasi lebar
# ini oke... opasitasnya dinaikkan dikit, untuk yang tengahnya bukan untuk yang
# border gradasinya", 17:14 "Oke cocok saran kowalski", 17:15 "Oke kunci";
# fill dinaikkan lagi 18:55 "Lalu, untuk fill colour wash nya. Dinaikan lagi",
# 18:59 atas contact sheet fill wash naik memilih nomor 3: "No 3";
# penutup celah antarwilayah varian GAP B 17:33 "Variasi no 3"):
# warna wilayah rembes dari tepi, paling pekat di garis batas, memudar
# eksponensial ke interior; fill tengah = lantai opasitas interior +0.24
# (0,06->0,15->0,24 wash kuat terkunci 2026-12-23 20:55, lebar 16 px tetap).
# Celah antarpoligon tetangga yang tidak berhimpitan dimiliki wilayah
# terdekat (maks 10 px skala final): gradasi merembes ke celah dan bertemu
# tetangga di tengah celah, puncak tetap di tepi asli poligon.
# Berlaku region+tactical lewat konfigurasi gaya episode
# style.border_gradasi; tanpa konfigurasi itu jalur ep1 tidak berubah.
# lebar_px dalam px skala frame final (dist/S); skala 1080p diturunkan
# proporsional dari lebar area peta dan diverifikasi contact sheet Baghdad.
# Wash kuat TERKUNCI Skipper 2026-12-23 20:55 'Oke kunci' (uji 20:15,
# model gradasi sama, render ulang base bukan patch) + aturan baru:
# wash region+tactical JANGAN menyerupai parchment (tidak sewarna/
# menyatu parchment base, wajib terbaca beda dari parchment).
# Pengaman terukur = parameter peak/fill terkunci ini (gate preflight
# menolak menyimpang); beda-wash-vs-parchment per frame belum ada
# ambang piksel terverifikasi, jadi cek mata wajib, ambang tidak dikarang.
GRADASI_EP2 = dict(lebar_px=16.0, fill_tengah=0.24,
                   peak=dict(act=0.80, bg=0.55, vas=0.65, grey=0.44))

# Base feel Aquilan tingkat 2 ep2+ (panel uji gradasi/paket align yang
# dilihat Skipper; koreksi 2026-12-21 18:22 "Base mapnua sekarang
# berwarna. Sedangkan tadi tidak" — feel L2 sebelumnya hanya patch di
# salinan engine uji work-gradasi/fill006, belum masuk repo, sehingga
# render engine terkunci memakai base sage/cokelat lama). Parchment
# ivory pucat nyaris tak berwarna: kertas 244,239,226, tint tanah 0,10,
# garis pantai sepia lembut alpha 0,35. Wash laut lebih light supaya
# tidak mirip land (Skipper 2026-12-21 18:59 "Perbaiki wash colour
# dari lautnya. Buat lebih light kira kira 50% agar tidak mirip dengan
# land", 19:03 "No 3 tapi tonenya jangan blue. Ke cream", lalu atas
# contact sheet laut cream memilih nomor 1 no3 blue 19:06 "Better
# no 1 ya"): laut pale blue-grey 242,247,248, bukan cream dan bukan
# parchment 245,240,229 lama yang nyaris sama land ivory. Tekstur
# dikuatkan vonis Skipper 2026-12-21 18:26 "Kok tektsutenya hilang ya?",
# 18:29 "Opsi 3 tapi masih kurang kuat aedikit", 18:32 "Opsi 3" (B++):
# relief region gain 0,38, mottling 0,14, tekstur kertas 1,30x, kontur 0,30.
# Berlaku region lewat style.base_feel; tanpa konfigurasi ep1 persis,
# tactical/war/world tidak diubah vonis ini.
FEEL_EP2 = dict(paper=(244, 239, 226), tint=0.10, gain_region=0.38,
                mott=0.14, tex=1.30, contour_alpha=0.30,
                sea=(242, 247, 248), coast_alpha=0.35, sepia=(140, 122, 98))

def feel_cfg(cfg):
    """style.base_feel episode -> dict feel atau None (ep1/lama).
    "aquilan-l2"/True/{"on": true} = angka feel tingkat 2 panel uji."""
    if not cfg: return None
    if cfg is True or cfg == 'aquilan-l2': return dict(FEEL_EP2)
    if isinstance(cfg, dict):
        if cfg.get('on') is False: return None
        f = dict(FEEL_EP2); f.update({k: cfg[k] for k in FEEL_EP2 if k in cfg})
        return f
    return None

# Sea wash ep2+ (Skipper 2026-12-22 23:50-23:56): masking selection
# dari land mask asli base map (~land), BUKAN fill paksa di atas frame
# jadi dengan polygon pantai kira-kira/heuristik warna piksel. Wash
# digambar sebagai layer dasar sebelum garis pantai, tekstur kertas,
# label, dan furniture. Konsul Sonnet 23:56 mengonfirmasi urutan ini.
try:
    from mapstyle.sea_region import SEA_WASH_EP2, sea_wash_cfg, sea_wash_layer
    from mapstyle.regrading_war_micro import grade_base_array, TARGET_PERKAMEN
except ImportError:  # kit dimuat top-level (info.py: from kit import *)
    from sea_region import SEA_WASH_EP2, sea_wash_cfg, sea_wash_layer
    from regrading_war_micro import grade_base_array, TARGET_PERKAMEN

def gradasi_cfg(cfg):
    """style.border_gradasi episode -> dict gradasi atau None (ep1/lama).
    True/{"on": true} = angka terkunci; dict boleh menimpa lebar_px/
    fill_tengah (mis. skala 1080p); False/None/{"on": false} = jalur lama."""
    if not cfg: return None
    if cfg is True: return dict(GRADASI_EP2)
    if isinstance(cfg, dict):
        if cfg.get('on') is False: return None
        g = dict(GRADASI_EP2); g.update({k: cfg[k] for k in ('lebar_px', 'fill_tengah') if k in cfg})
        if isinstance(cfg.get('peak'), dict):  # peak wash kuat terkunci Skipper 2026-12-23 20:55
            g['peak'] = dict(GRADASI_EP2['peak']); g['peak'].update(cfg['peak'])
        return g
    return None

def render_base(view, seeds, washes=None, gain=0.30, sigma=1.4, palette='sage', dL=0.0, cs=1.0, carve=None,
                tint=1.0, flat=None, contour=None, contour_alpha=0.3, coast_alpha=0.75, wash_k=1.0, sea=None, gradasi=None, feel=None, sea_wash=None, diag=None, grade_base_level=None):
    """ONE pipeline for region/tactical/war. Per-level: gain (relief) and palette (sage region / beige taktis+war).
    washes = information layer. Returns (img, land, relief_metric, fac)."""
    land = view.land_mask(seeds, carve)
    e = view.elev
    _paper = np.array(feel['paper'], np.float32) if feel else PAPER_LAND   # feel L2 ep2+: ivory pucat; tanpa feel kertas ep1
    ramp = RAMP if palette == 'sage' else lab_ramp(BEIGE, dL, cs)
    base = hypso(np.clip(e, 0, 4500), ramp)
    if tint != 1.0:   # v16: land tint pulled toward the paper colour (tint=0.4 -> 40% of the v15 tint)
        base = _paper + tint * (base - _paper)
    es = cv2.GaussianBlur(e.astype(np.float32), (0, 0), sigma * S)
    g0 = np.hypot(*np.gradient(es))
    sc = 1.0 / max(np.percentile(g0[land], 90), 1e-6)
    hs = hillshade(es * sc, 1.0, 1.0, 0.01)
    dv = hs - hs[land].mean()
    dv = np.tanh(dv * 1.6) / 1.6
    fac = (1 + gain * dv).astype(np.float32)
    if flat is not None:   # hillshade switched off under symbol footprints
        fac = 1 + (fac - 1) * (1 - flat)
    rel = measure_relief(fac, land)
    mott = 1 + (feel['mott'] if feel else 0.10) * noise(35 * S / 2, 11)   # feel L2: kertas bersih
    col = base.copy()
    if grade_base_level:  # GRADE_BASE resep Opus: paper+terrain saja,
        # sebelum sea wash/wash dosis +1/label/furniture; war/micro acuan
        col = grade_base_array(col, grade_base_level)
    _ws = sorted(washes or [], key=lambda w: w['dens'])
    _ext = None
    if gradasi and _ws:   # GAP B: celah antarpoligon dibagi ke wilayah terdekat (Voronoi)
        _masks = [poly_mask(view, w['geom']) * land for w in _ws]
        _dout = [cv2.distanceTransform((m <= 0.5).astype(np.uint8), cv2.DIST_L2, 5) / S
                 for m in _masks]
        _gmin = _dout[0].copy()
        for _d in _dout[1:]: np.minimum(_gmin, _d, out=_gmin)
        # dimiliki w bila jaraknya = jarak wilayah terdekat (seri: semua pemilik)
        _ext = [land & (_d <= _gmin) & (_d <= 10) for _d in _dout]
    for _i, w in enumerate(_ws):
        m = _masks[_i] if _ext is not None else poly_mask(view, w['geom']) * land
        if m.max() <= 0: continue
        if gradasi:   # ep2+ terkunci: a = max(dens*grad, fill*ext) * mott; tepi gradasi tidak diperkuat fill
            dist = cv2.distanceTransform((m > 0.5).astype(np.uint8), cv2.DIST_L2, 5) / S
            grad = np.exp(-np.maximum(dist - 0.5, 0) / float(gradasi['lebar_px'])) * _ext[_i]
            grad = cv2.GaussianBlur(grad.astype(np.float32), (0, 0), 0.8 * S)
            a = np.clip(np.maximum(w['dens'] * grad, float(gradasi['fill_tengah']) * _ext[_i]) * mott, 0, 0.92)[..., None]
        else:
            bl = cv2.GaussianBlur(m, (0, 0), 7 * S)
            edge = np.clip(m - bl, 0, 1)                   # pigment pooling on the inner edge
            a = np.clip(w['dens'] * (m * wash_k + 1.5 * edge) * mott, 0, 0.92)[..., None]
        core = (cv2.erode(m, np.ones((int(30 * S) | 1, int(30 * S) | 1), np.uint8)) > 0.99) & land   # interior only (no edge pooling)
        if core.sum() > 200: w['alpha_meas'] = float(np.median(a[..., 0][core]))
        _wc = (0.82 * np.array(w['color'], np.float32) + 0.18 * _paper) if gradasi else np.array(w['color'], np.float32)   # gradasi: warna dilembutkan ke kertas (muted Aquilan)
        col = col * (1 - a) + _wc * a
    # shade multiplies with a warm sepia tone (profiles tinted, not grey-black); highlights stay paper-warm
    sh = np.clip(1 - fac, 0, None)[..., None]; hl = np.clip(fac - 1, 0, None)[..., None]
    col = col * (1 - sh * np.array([0.55, 0.78, 1.0])) + hl * 40
    if contour:   # faint topographic contours (ink), opacity = contour_alpha
        ec = cv2.GaussianBlur(e.astype(np.float32), (0, 0), 2 * S)
        gmag = np.hypot(*np.gradient(ec)) + 1e-3
        dd_ = np.abs(((ec / contour) % 1) - 0.5)
        dist = (0.5 - dd_) * contour / gmag / S
        ln = np.clip(1 - dist / 0.6, 0, 1) * (gmag < 60 * S) * land
        ln = cv2.GaussianBlur(ln.astype(np.float32), (0, 0), 0.7)
        col = col * (1 - contour_alpha * ln[..., None]) + np.array([104, 84, 60], np.float32) * contour_alpha * ln[..., None]
    # Sea: masking selection dari land mask asli (~land). Tanpa
    # sea_wash jalur lama persis (sea = paper + halo krem, ep1/war).
    # Dengan sea_wash ep2+: wash pigmen di atas kertas parchment hanya
    # di selection laut, halo krem mati (melawan pooling pantai),
    # lalu garis pantai + paper_texture di bawah menimpa sea+land
    # bersama sehingga tekstur tembus tanpa trik luminansi.
    if sea_wash:
        if grade_base_level in TARGET_PERKAMEN:
            sea_wash = dict(sea_wash, paper=TARGET_PERKAMEN[grade_base_level])
        sea_img, sea_alpha, sea_mask = sea_wash_layer(land, sea_wash, scale=S)
        if diag is not None:
            diag['sea_alpha'] = sea_alpha
            diag['sea_mask'] = sea_mask
    else:
        landf = land.astype(np.float32)
        halo = cv2.GaussianBlur(landf, (0, 0), 7 * S) * (1 - landf)
        sea_img = np.ones_like(col) * (np.array(sea, np.float32) if sea is not None else SEA)
        sea_img = sea_img * (1 - 0.55 * halo[..., None]) + np.array([246, 239, 222]) * 0.55 * halo[..., None]
    img = np.where(land[..., None], col, sea_img)
    cnts, _ = cv2.findContours(land.astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    layer = np.zeros((H, W), np.uint8)
    cv2.polylines(layer, [c for c in cnts if len(c) > 12], True, 255, 2 * S // 2 + 1, cv2.LINE_AA)
    la = (layer / 255.0 * coast_alpha)[..., None]
    img = img * (1 - la) + np.array(feel['sepia'] if feel else SEPIA) * la   # feel L2: pantai sepia lembut
    img = img * paper_texture(amp=feel['tex'] if feel else 1.0)
    return img.astype(np.float32), land, rel, fac

def to_rgba(img):
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')

# ---------------------------------------------------------------- icons (all working px)
MAROON = (128, 38, 48)
BLUE = (46, 82, 150)
GOLD = (222, 178, 66)
PAPERC = (246, 238, 220)
RED = (190, 44, 44)

def shadow_pass(layer, blur=6, off=(4, 5), alpha=70):
    a = layer.split()[3].point(lambda v: int(v * alpha / 255))
    sh = Image.new('RGBA', layer.size, (40, 28, 18, 0)); sh.putalpha(a)
    sh = sh.filter(__import__('PIL.ImageFilter', fromlist=['x']).GaussianBlur(blur))
    out = Image.new('RGBA', layer.size, (0, 0, 0, 0))
    out.alpha_composite(sh, off)
    out.alpha_composite(layer)
    return out

def castle_glyph(d, cx, cy, r, col):
    w, h = r * 0.95, r * 0.78
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2 + r * 0.10, cy + h / 2 + r * 0.10
    d.rectangle([x0, y0, x1, y1], fill=col)
    tw = w / 5
    for i in (0, 2, 4):
        d.rectangle([x0 + i * tw, y0 - r * 0.2, x0 + (i + 1) * tw, y0 + 1], fill=col)
    d.rectangle([cx - r * 0.12, y1 - r * 0.32, cx + r * 0.12, y1], fill=MAROON if col == (255, 255, 255) else (255, 255, 255))

def castle_icon(d, cx, cy, r, side=MAROON, big=False):
    if big:
        d.ellipse([cx - r * 1.28, cy - r * 1.28, cx + r * 1.28, cy + r * 1.28], fill=PAPERC, outline=INK, width=2)
        d.ellipse([cx - r * 1.12, cy - r * 1.12, cx + r * 1.12, cy + r * 1.12], outline=INK, width=2)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=side, outline=(255, 255, 255), width=max(2, int(r * 0.12)))
    castle_glyph(d, cx, cy, r * 0.86, (255, 255, 255))

def tower_icon(d, cx, cy, r, side=MAROON):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=side, outline=(255, 255, 255), width=max(2, int(r * 0.12)))
    d.rectangle([cx - r * .32, cy - r * .5, cx + r * .32, cy + r * .55], fill=(255, 255, 255))
    for i in (-1, 0, 1):
        d.rectangle([cx + i * r * .22 - r * .08, cy - r * .7, cx + i * r * .22 + r * .08, cy - r * .5], fill=(255, 255, 255))

def anchor_icon(d, cx, cy, r, side=MAROON):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=side, outline=(255, 255, 255), width=max(2, int(r * 0.12)))
    c = (255, 255, 255); lw = max(2, int(r * 0.13))
    d.line([cx, cy - r * .5, cx, cy + r * .5], fill=c, width=lw)
    d.arc([cx - r * .5, cy - r * .1, cx + r * .5, cy + r * .7], 10, 170, fill=c, width=lw)
    d.line([cx - r * .28, cy - r * .22, cx + r * .28, cy - r * .22], fill=c, width=lw)
    d.ellipse([cx - r * .12, cy - r * .64, cx + r * .12, cy - r * .4], outline=c, width=lw)

def star(d, cx, cy, R, fill, r=None):
    r = r or R * 0.42
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = R if i % 2 == 0 else r
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill)

def capital_icon(d, cx, cy, r, side=BLUE):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=side, outline=(255, 255, 255), width=max(2, int(r * 0.12)))
    star(d, cx, cy, r * 0.62, GOLD)

def burst(d, cx, cy, R, fill=(236, 190, 56), edge=(120, 80, 20)):
    pts = []
    for i in range(24):
        a = i * math.pi / 12
        rr = R if i % 2 == 0 else R * 0.55
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill, outline=edge)
    d.ellipse([cx - R * .28, cy - R * .28, cx + R * .28, cy + R * .28], fill=(255, 244, 200))

def shield(d, cx, cy, w, h, col, charge=None, rim=(236, 200, 120)):
    pts = [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h * 0.1)]
    for t in np.linspace(0, 1, 12):
        pts.append((cx + (w / 2) * (1 - t) * 1.0, cy + h * 0.1 + t * h * 0.4))
    pts = [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h * 0.05),
           (cx + w * 0.3, cy + h * 0.32), (cx, cy + h / 2), (cx - w * 0.3, cy + h * 0.32), (cx - w / 2, cy + h * 0.05)]
    d.polygon(pts, fill=col, outline=rim)
    d.line(pts + [pts[0]], fill=rim, width=max(2, int(w * 0.08)))
    if charge == 'lis':
        for dx, dy in ((0, -0.18), (-0.2, 0.08), (0.2, 0.08)):
            d.ellipse([cx + dx * w - w * .07, cy + dy * h - h * .09, cx + dx * w + w * .07, cy + dy * h + h * .09], fill=(244, 214, 110))
    elif charge == 'lions':
        for dy in (-0.25, 0.0, 0.25):
            d.rectangle([cx - w * .27, cy + dy * h - h * .045, cx + w * .27, cy + dy * h + h * .045], fill=(244, 214, 110))
    elif charge == 'cross':
        d.rectangle([cx - w * .08, cy - h * .38, cx + w * .08, cy + h * .38], fill=(244, 214, 110))
        d.rectangle([cx - w * .3, cy - h * .12, cx + w * .3, cy + h * .04], fill=(244, 214, 110))
    elif charge == 'bars':
        for dy in (-0.28, -0.04, 0.2):
            d.rectangle([cx - w * .4, cy + dy * h, cx + w * .4, cy + dy * h + h * .08], fill=(244, 232, 220))

def banner(d, cx, cy, txt, fnt, col=INK, pad=14, tail=14, fill=PAPERC, rim=(60, 46, 34)):
    tw = text_w(fnt, txt)
    h = fnt.size * 1.5
    x0, x1 = cx - tw / 2 - pad, cx + tw / 2 + pad
    y0, y1 = cy - h / 2, cy + h / 2
    tl = [(x0, y0 + h * .18), (x0 - tail, y0 + h * .18), (x0 - tail * .45, cy + h * .06), (x0 - tail, y1 - h * .0), (x0, y1)]
    tr = [(x1, y0 + h * .18), (x1 + tail, y0 + h * .18), (x1 + tail * .45, cy + h * .06), (x1 + tail, y1 - h * .0), (x1, y1)]
    d.polygon(tl, fill=(226, 214, 188), outline=rim)
    d.polygon(tr, fill=(226, 214, 188), outline=rim)
    d.rectangle([x0, y0, x1, y1], fill=fill, outline=rim, width=2)
    d.rectangle([x0 + 3, y0 + 3, x1 - 3, y1 - 3], outline=(180, 160, 124), width=1)
    d.text((cx, cy + 1), txt, font=fnt, fill=col, anchor='mm')
    return (x0 - tail, y0, x1 + tail, y1)

def tag(d, x, y, txt, fnt, col=INK, anchor='l', pad=9):
    tw = text_w(fnt, txt)
    x0 = x if anchor == 'l' else x - tw - 2 * pad
    box_ = (x0, y - fnt.size * .78, x0 + tw + 2 * pad, y + fnt.size * .78)
    d.rounded_rectangle(box_, radius=5, fill=PAPERC, outline=(70, 56, 42), width=2)
    d.text((x0 + pad, y + 1), txt, font=fnt, fill=col, anchor='lm')
    return box_

def xcontact(d, cx, cy, R):
    d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=(196, 60, 60), width=3)
    r = R * 0.42; lw = int(R * 0.2)
    d.line([cx - r, cy - r, cx + r, cy + r], fill=RED, width=lw)
    d.line([cx - r, cy + r, cx + r, cy - r], fill=RED, width=lw)

def bezier(p0, p1, p2, n=80):
    t = np.linspace(0, 1, n)[:, None]
    p0, p1, p2 = map(np.array, (p0, p1, p2))
    return (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2

def fat_arrow(layer, pts, w0, w1, head, fill, edge, alpha=235):
    pts = np.asarray(pts, float)
    d = np.gradient(pts, axis=0); d /= (np.hypot(d[:, 0], d[:, 1])[:, None] + 1e-9)
    nrm = np.stack([-d[:, 1], d[:, 0]], 1)
    n = len(pts)
    cut = int(n * 0.86)
    ww = np.linspace(w0, w1, n)[:cut, None]
    left = pts[:cut] + nrm[:cut] * ww / 2
    right = pts[:cut] - nrm[:cut] * ww / 2
    tip = pts[-1]
    base = pts[cut]
    dd = d[cut]; nn = nrm[cut]
    poly = [tuple(p) for p in left] + [tuple(base + nn * head / 2), tuple(tip), tuple(base - nn * head / 2)] + [tuple(p) for p in right[::-1]]
    dr = ImageDraw.Draw(layer)
    dr.polygon(poly, fill=fill + (alpha,), outline=edge + (255,))
    dr.line(poly + [poly[0]], fill=edge + (255,), width=2)

def compass(d, cx, cy, R):
    c = (70, 54, 40)
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        L = R if ang % 90 == 0 else R * 0.62
        wid = R * (0.16 if ang % 90 == 0 else 0.1)
        tip = (cx + L * math.sin(a), cy - L * math.cos(a))
        l = (cx + wid * math.cos(a), cy + wid * math.sin(a)); r_ = (cx - wid * math.cos(a), cy - wid * math.sin(a))
        d.polygon([tip, l, (cx, cy)], fill=c); d.polygon([tip, r_, (cx, cy)], fill=(200, 184, 150), outline=c)
    d.ellipse([cx - R * 1.08, cy - R * 1.08, cx + R * 1.08, cy + R * 1.08], outline=c, width=2)
    d.text((cx, cy - R * 1.35), 'N', font=font(R * 0.55, bold=True), fill=c, anchor='mm')

def date_card(d, x1, y0, month, sub, accent=BLUE, w=190, h=78):
    x0 = x1 - w
    d.rectangle([x0, y0, x1, y0 + h], fill=PAPERC, outline=(60, 46, 34), width=3)
    d.rectangle([x0 + 6, y0 + 6, x1 - 6, y0 + h - 6], outline=(150, 130, 100), width=1)
    d.text(((x0 + x1) / 2, y0 + h * .38), month, font=font(40, bold=True), fill=INK, anchor='mm')
    d.text(((x0 + x1) / 2 + 6, y0 + h * .72), sub, font=font(17), fill=INK, anchor='mm')
    d.rectangle([x0 + 16, y0 + h - 15, x1 - 16, y0 + h - 11], fill=accent)

def scale_bar(d, x1, y1, view, km, labels, w_card=None):
    L = view.km_to_px(km)
    pad = 26
    cw = L + 2 * pad + 40
    x0 = x1 - cw; y0 = y1 - 78
    d.rectangle([x0, y0, x1, y1], fill=PAPERC, outline=(70, 56, 42), width=2)
    bx0 = x0 + pad; by = y0 + 52
    d.rectangle([bx0, by, bx0 + L, by + 10], outline=INK, width=2, fill=PAPERC)
    d.rectangle([bx0, by, bx0 + L / 2, by + 10], fill=INK)
    for i, t in enumerate(labels):
        d.text((bx0 + L * i / (len(labels) - 1), y0 + 28), t, font=font(20), fill=INK, anchor=('lm' if i == 0 else 'rm' if i == len(labels) - 1 else 'mm'))
    return (x0, y0, x1, y1)

def legend(d, x0, y1, title, rows, w=270):
    rh = 46
    h = 64 + rh * len(rows)
    y0 = y1 - h
    d.rectangle([x0, y0, x0 + w, y1], fill=PAPERC, outline=(60, 46, 34), width=3)
    d.rectangle([x0 + 6, y0 + 6, x0 + w - 6, y1 - 6], outline=(150, 130, 100), width=1)
    d.text((x0 + 22, y0 + 32), title, font=font(32, bold=True), fill=INK, anchor='lm')
    d.line([x0 + 18, y0 + 54, x0 + w - 18, y0 + 54], fill=(120, 100, 76), width=2)
    for i, (draw_sw, txt) in enumerate(rows):
        cy = y0 + 62 + rh * i + rh / 2
        draw_sw(d, x0 + 22, cy)
        d.text((x0 + 96, cy), txt, font=font(29), fill=INK, anchor='lm')
    return (x0, y0, x0 + w, y1)

def double_frame(d, m=12):
    d.rectangle([m, m, W - m, H - m], outline=(70, 54, 40), width=4)
    d.rectangle([m + 9, m + 9, W - m - 9, H - m - 9], outline=(110, 90, 66), width=2)
    for x, y in ((m, m), (W - m, m), (m, H - m), (W - m, H - m)):
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=GOLD, outline=(70, 54, 40))

# ---------------------------------------------------------------- final frame (map + rail + subtitle band)
YEARS = [1198, 1200, 1202, 1204, 1206, 1208, 1210, 1212, 1215]

CREDIT = 'DEM: Terrarium tiles (Mapzen / Copernicus EU-DEM / USGS / NOAA) · Borders: Cliopatria CC BY 4.0 · Rivers: Natural Earth (public domain)'

def compose(map_img_rgb, caption, year=1204, name='out'):
    m = cv2.resize(np.clip(map_img_rgb, 0, 255).astype(np.uint8), (MW, MH), interpolation=cv2.INTER_AREA)
    fr = np.zeros((720, 1280, 3), np.uint8)
    fr[...] = (36, 29, 21)
    fr[:MH, :MW] = m
    fr[:, MW:] = (50, 43, 35)
    fr[MH:, :MW] = (36, 29, 21)
    im = Image.fromarray(fr); d = ImageDraw.Draw(im)
    d.text((1200, 38), str(year), font=font(34, bold=True), fill=(240, 226, 196), anchor='mm')
    d.line([1142, 78, 1142, 560], fill=(120, 104, 84), width=2)
    for i, y in enumerate(YEARS):
        ty = 100 + i * 52
        on = (y == year)
        d.ellipse([1142 - (6 if on else 4), ty - (6 if on else 4), 1142 + (6 if on else 4), ty + (6 if on else 4)], fill=(236, 196, 90) if on else (150, 134, 110))
        d.text((1160, ty), str(y), font=font(17 if on else 14, bold=on), fill=(244, 232, 204) if on else (170, 154, 128), anchor='lm')
    d.text((1118, 712), CREDIT, font=font(10), fill=(150, 136, 116), anchor='rd')
    d.text((560, MH + 44), caption, font=font(24), fill=(240, 230, 208), anchor='mm')
    path = os.path.join(OUT, name)
    im.save(path, quality=95, subsampling=0)
    return im
