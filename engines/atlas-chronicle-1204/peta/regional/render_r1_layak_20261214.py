#!/usr/bin/env python3
"""Kanvas R1 layak + basis zoom dunia/R1/Seine/Gaillard (Jalur B, review Opus 02.50 §2.7-8, §3).

Satu mesin geografi untuk semua level (gaya dunia v4): Cliopatria 1203 +
Natural Earth 10m pantai + relief SR_50M termasking darat (Gaillard: DEM
terrarium, sungai ditelusuri lembah DEM least-cost, TANPA wash).
Aturan: semua wilayah terwarnai/terlabel, latar redup alpha .16, event
bold .38, arsir vasal/sengketa, border provinsi/vasal PUTUS-PUTUS,
satu blok peleton + nama leader regional TANPA perisai, panah satu
siluet, label menempel, legenda/skala di zona aman y24-607, HRE bukan
EMPIRE, Angevin merah anggur (bukan biru), tanpa kapal/perisai/X.
Output: peta/regional/r1-20261214/ (basis 2560 + frame bukti 1280 + gate).
"""
import json, math, os, sys, hashlib, heapq
import numpy as np
from PIL import Image, ImageDraw, ImageFont
BASE = "../.."
sys.path.insert(0, os.path.join(BASE, "peta/regional"))
import render_peta_regional_uji90 as R
import palet_peta as PAL
OUT = os.path.join(BASE, "peta/regional/r1-20261214")
os.makedirs(OUT, exist_ok=True)
INK, HALO, PAPER = PAL.INK, PAL.HALO, PAL.PAPER
CREAM = (246, 238, 218); GOLD = (212, 160, 60)
FRANCE = PAL.FRANCE_BLUE; ANGEVIN = PAL.ANGEVIN_WINE; NORM = PAL.NORMANDY_WINE
SAFE_Y0, SAFE_Y1 = 24, 607

def font(px, kind="serif-bold"):
    if kind == "sans":
        return ImageFont.truetype(os.path.join(BASE, "peta/fonts/AlegreyaSans-Medium.ttf"), int(px))
    return R.font(px, kind)

# ---------- Cliopatria 1203 (+ poligon provinsi acuan) ----------
print("muat Cliopatria...")
feats = json.load(open(os.path.join(BASE, "peta/cliopatria.geojson")))["features"]
CLIO, REF = {}, {}
REF_WANT = {"Duchy of Normandy": 1066, "Duchy of Brittany": 1206,
            "Kingdom of England": 1202}
for ft in feats:
    p = ft["properties"]
    if p.get("Type") != "POLITY" or p["Name"].startswith("("):
        continue
    g = ft["geometry"]
    polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    polys = [[np.asarray(r, float) for r in poly] for poly in polys]
    if p["FromYear"] <= 1203 <= p["ToYear"]:
        allpts = np.vstack([poly[0] for poly in polys])
        bb = (allpts[:, 0].min(), allpts[:, 1].min(), allpts[:, 0].max(), allpts[:, 1].max())
        # agregat raksasa tak relevan (Viking/Norway menelan Eropa) dibuang
        if p["Name"] not in ("Viking settlements", "Old Kingdom of Norway"):
            CLIO[p["Name"]] = (polys, bb)
    if p["Name"] in REF_WANT and p["FromYear"] <= REF_WANT[p["Name"]] <= p["ToYear"]:
        REF[p["Name"]] = polys
del feats
print("polity 1203:", len(CLIO), "ref:", list(REF))

_sr = None
def relief_arr(fr, land):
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
    return np.where(land, S, 0).astype(np.float32)

PALETTE = [(150,90,60),(90,130,90),(70,100,150),(160,120,50),(130,70,110),
           (60,130,130),(170,80,70),(110,110,60),(80,80,140),(190,140,80),
           (100,150,110),(150,60,90)]
# warna + status wilayah R1/Seine 1203 (status-wilayah-frame-seine-1204.md)
EVENT = {"Angevin Empire": ANGEVIN, "Kingdom of France": FRANCE}
HATCH = {  # vasal/sengketa: arsir di atas wash induk
    "County of Champagne": FRANCE, "County of Vermandois": FRANCE,
    "County of Flanders": FRANCE, "County of Blôis": FRANCE,
    "County of Boulogne": FRANCE, "County of Nevers": FRANCE,
}
FIXED = {"Holy Roman Empire": (120, 110, 90), "Kingdom of Alba": (90, 120, 90),
         "Brythons": (110, 130, 80), "Kingdom of Gwynedd": (110, 130, 80)}
def polity_color(name):
    if name in EVENT: return EVENT[name]
    if name in HATCH: return HATCH[name]
    if name in FIXED: return FIXED[name]
    h = int(hashlib.md5(name.encode()).hexdigest()[:6], 16)
    return PALETTE[h % len(PALETTE)]

SHORT = {"Holy Roman Empire": "HRE", "Kingdom of France": "FRANCE",
         "Angevin Empire": "ANGEVIN", "County of Champagne": "CHAMPAGNE",
         "County of Vermandois": "VERMANDOIS", "County of Flanders": "FLANDERS",
         "County of Blôis": "BLOIS", "County of Boulogne": "BOULOGNE",
         "County of Nevers": "NEVERS", "Kingdom of Alba": "ALBA",
         "County of Toulouse": "TOULOUSE", "Kingdom of Arles": "ARLES"}
def short_name(n):
    if n in SHORT: return SHORT[n]
    s = n
    for pre in ("Kingdom of ", "County of ", "Duchy of ", "Empire of ",
                "Sultanate of ", "Republic of ", "Principality of "):
        if s.startswith(pre): s = s[len(pre):]
    return s.upper()

def dashed_line(d, pts, fill, width=2, dash=9, gap=7):
    pts = [np.asarray(p, float) for p in pts]
    if len(pts) < 2: return
    seg = [np.hypot(*(pts[i+1]-pts[i])) for i in range(len(pts)-1)]
    total = sum(seg); s = 0.0
    def at(dist):
        acc = 0.0
        for i, L in enumerate(seg):
            if acc + L >= dist and L > 0:
                t = (dist - acc) / L
                return tuple(pts[i] + t * (pts[i+1] - pts[i]))
            acc += L
        return tuple(pts[-1])
    while s < total:
        e = min(total, s + dash)
        # sub-polyline s..e
        sub = [at(s)]
        acc = 0.0
        for i, L in enumerate(seg):
            if s < acc + L < e: sub.append(tuple(pts[i+1]))
            acc += L
        sub.append(at(e))
        if len(sub) >= 2: d.line(sub, fill=fill, width=width, joint="curve")
        s = e + gap

def render_base(clon, clat, width_km, Wpx=2560, wash=True):
    R.W, R.H = Wpx, int(Wpx * 9 / 16)
    fr = R.Frame(clon, clat, width_km)
    bbox = R.frame_bbox(fr, pad_deg=1.0)
    land = R.mask_of_rings(fr, R.LAND_RINGS, bbox)
    arr = np.empty((R.H, R.W, 3), np.float32); arr[:] = PAPER
    arr = PAL.wash_cat_air(arr, land, PAL.LAND_WASH, 0.70, seed=1204)  # darat hijau wash v4
    masks = {}
    for name, (polys, bb) in CLIO.items():
        if bb[2] < bbox[0] or bb[0] > bbox[2] or bb[3] < bbox[1] or bb[1] > bbox[3]:
            continue
        m = R.mask_of_polys(fr, polys, bbox) & land
        if m.sum() >= 30: masks[name] = m
    if wash:
        # agregat besar dulu, sub-polity belakangan (kecil menimpa)
        for name, m in sorted(masks.items(), key=lambda kv: -kv[1].sum()):
            # polity translucent cat air di atas wash hijau (bukan flat)
            a = PAL.WASH_ALPHA_EVENT if name in EVENT else PAL.WASH_ALPHA_LATAR
            if name in HATCH: a = 0.08
            arr = PAL.wash_cat_air(arr, m, polity_color(name), a,
                                   seed=2000 + (sum(name.encode()) % 500))
        # Normandia event lebih terang di dalam Angevin
        if "Duchy of Normandy" in REF and "Angevin Empire" in masks:
            nm = R.mask_of_polys(fr, REF["Duchy of Normandy"], bbox) & masks["Angevin Empire"]
            col = np.asarray(NORM, np.float32)
            arr = PAL.wash_cat_air(arr, nm, NORM, 0.20, seed=2100)
            masks["_NORMANDY"] = nm
        if "Duchy of Brittany" in REF:
            bm = R.mask_of_polys(fr, REF["Duchy of Brittany"], bbox) & land
            masks["_BRITTANY"] = bm
        # arsir vasal/sengketa (redup: tidak lebih ramai dari event)
        yy, xx = np.mgrid[0:R.H, 0:R.W]
        diag = ((xx + yy) % 16) < 3
        for name in list(HATCH) + ["_BRITTANY"]:
            if name in masks:
                col = np.asarray(FRANCE if name != "_BRITTANY" else ANGEVIN, np.float32)
                m = masks[name] & diag
                arr[m] = arr[m] * 0.78 + col * 0.22
    S = relief_arr(fr, land)
    arr = arr * (1 + 0.07 * S)[..., None]
    arr = PAL.paper_grade(arr)  # tanpa desaturasi grade_wash: event tetap bold
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    sc = Wpx / 1280.0
    # border provinsi/vasal PUTUS-PUTUS (semua sub-polity + provinsi acuan)
    for name, (polys, bb) in CLIO.items():
        if name not in masks: continue
        for poly in polys:
            r = R.clip_ring(poly[0], bbox)
            if r is None: continue
            pts = R.thin_px(fr.proj(r[:, 0], r[:, 1]), 2.0 * sc)
            if len(pts) >= 3:
                dashed_line(d, [tuple(p) for p in pts] + [tuple(pts[0])],
                            PAL.BORDER + (150,), width=max(1, round(1.4*sc)),
                            dash=9*sc, gap=7*sc)
    for name in ("Duchy of Normandy", "Duchy of Brittany"):
        if name in REF:
            for poly in REF[name]:
                r = R.clip_ring(poly[0], bbox)
                if r is None: continue
                pts = R.thin_px(fr.proj(r[:, 0], r[:, 1]), 2.0 * sc)
                if len(pts) >= 3:
                    dashed_line(d, [tuple(p) for p in pts] + [tuple(pts[0])],
                                PAL.BORDER + (170,), width=max(1, round(1.6*sc)),
                                dash=9*sc, gap=7*sc)
    for ring in R.LAND_RINGS:
        r = R.clip_ring(ring, bbox)
        if r is None: continue
        pts = R.thin_px(fr.proj(r[:, 0], r[:, 1]), 2.0 * sc)
        if len(pts) >= 3:
            d.line([tuple(p) for p in pts] + [tuple(pts[0])],
                   fill=R.COAST + (215,), width=max(1, round(2*sc)), joint="curve")
    return img, fr, land, masks

# ---------- simbol (koordinat frame 1280) ----------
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
    elif kind == "bintang":
        pts = []
        for k in range(10):
            r = (15 if k % 2 == 0 else 6.5) * s
            a = -math.pi/2 + k*math.pi/5
            pts.append((x + r*math.cos(a), y + r*math.sin(a)))
        d.polygon(pts, fill=(245,190,50,255), outline=(60,40,20,255))
    else:  # menara/kota
        d.rectangle([x-9*s, y-8*s, x+9*s, y+14*s], fill=c)
        for mx in (-9, -3, 3):
            d.rectangle([x+mx*s, y-14*s, x+(mx+4)*s, y-8*s], fill=c)
        d.rectangle([x-3*s, y+4*s, x+3*s, y+14*s], fill=col + (255,))

def city_disc(d, x, y, col, kind, scale=1.0, ring=False, alpha=255):
    if ring:
        r = 34 * scale
        d.ellipse([x-r, y-r, x+r, y+r], outline=INK + (alpha,), width=7)
        d.ellipse([x-r, y-r, x+r, y+r], outline=(250,244,224,alpha), width=4)
    rr = 21 * scale
    d.ellipse([x-rr-2, y-rr-2, x+rr+2, y+rr+2], fill=HALO + (alpha,))
    d.ellipse([x-rr, y-rr, x+rr, y+rr], fill=col + (alpha,), outline=INK + (alpha,), width=3)
    glyph_disc(d, x, y, kind, scale, col)
    return (x-rr-4, y-rr-4, x+rr+4, y+rr+4)

def plate(d, x, y, text, size=20, anchor_side="right", alpha=255):
    """Pelat nama MENEMPEL: tepi pelat menyentuh titik (x,y)."""
    f = font(size, "sans-bold"); tw = d.textlength(text, font=f)
    pw, ph = tw + 20, size + 14
    if anchor_side == "right": x0 = x
    elif anchor_side == "left": x0 = x - pw
    else: x0 = x - pw/2
    y0 = y - ph/2 if anchor_side in ("right", "left") else y
    d.rounded_rectangle([x0, y0, x0+pw, y0+ph], 6, fill=CREAM+(alpha,),
                        outline=INK+(alpha,), width=2)
    d.text((x0+pw/2, y0+ph/2), text, font=f, fill=INK+(alpha,), anchor="mm")
    return (x0, y0, x0+pw, y0+ph)

def platoon(d, cx, cy, col, cols=4, rows=3, sq=11, gap=3, alpha=255):
    """Satu blok peleton: kotak-kotak sejajar sumbu, tanpa perisai."""
    w = cols*sq + (cols-1)*gap; h = rows*sq + (rows-1)*gap
    for i in range(cols):
        for j in range(rows):
            x0 = cx - w/2 + i*(sq+gap); y0 = cy - h/2 + j*(sq+gap)
            d.rectangle([x0, y0, x0+sq, y0+sq], fill=col+(alpha,), outline=INK+(alpha,), width=1)
    return (cx-w/2, cy-h/2, cx+w/2, cy+h/2)

def arrow_silhouette(img, ctrl_px, col, frac=1.0, alpha=255):
    """Panah SATU siluet (pita+kepala satu poligon), tumbuh menurut frac."""
    if frac <= 0.01: return None
    P = [np.asarray(p, float) for p in ctrl_px]
    pts = []
    ext = [P[0] + (P[0]-P[1])] + P + [P[-1] + (P[-1]-P[-2])]
    for i in range(1, len(ext)-2):
        p0, p1, p2, p3 = ext[i-1], ext[i], ext[i+1], ext[i+2]
        for t in np.linspace(0, 1, 50, endpoint=False):
            pts.append(0.5*((2*p1) + (-p0+p2)*t + (2*p0-5*p1+4*p2-p3)*t**2 +
                            (-p0+3*p1-3*p2+p3)*t**3))
    pts.append(P[-1]); pts = np.asarray(pts)
    seg = np.hypot(np.diff(pts[:,0]), np.diff(pts[:,1]))
    cum = np.concatenate([[0], np.cumsum(seg)]); total = cum[-1]
    cut = total * frac
    ss = np.arange(0, cut, 2.0)
    if len(ss) < 2: return None
    rp = np.column_stack([np.interp(ss, cum, pts[:,0]), np.interp(ss, cum, pts[:,1])])
    if frac >= 0.999: rp = np.vstack([rp, pts[-1]])
    tang = np.gradient(rp, axis=0)
    tang /= np.maximum(np.hypot(tang[:,0], tang[:,1]), 1e-9)[:, None]
    n = np.column_stack([-tang[:,1], tang[:,0]])
    wdt = np.linspace(7, 12, len(rp))[:, None] / 2
    left = rp + n*wdt; right = rp - n*wdt
    ux, uy = tang[-1]; perp = np.array([-uy, ux]); tip = rp[-1]
    head_len = 40 if frac > 0.85 else 26
    base_c = tip - np.array([ux, uy]) * head_len
    notch = tip - np.array([ux, uy]) * (head_len - 8)
    poly = ([tuple(p) for p in left] +
            [tuple(base_c + perp*14), tuple(tip), tuple(base_c - perp*14),
             tuple(notch)] + [tuple(p) for p in right[::-1]])
    ov = Image.new("RGBA", img.size, (0,0,0,0))
    d = ImageDraw.Draw(ov, "RGBA")
    d.polygon(poly, fill=col+(alpha,))
    d.line(poly + [poly[0]], fill=INK+(alpha,), width=2, joint="curve")
    img.alpha_composite(ov)
    return {"panjang_px": round(float(total),1), "frac": frac}

def spaced(d, cx, cy, s, size, spacing, alpha=255):
    f = font(size); widths = [d.textlength(c, font=f) for c in s]
    total = sum(widths) + spacing*(len(s)-1); x = cx - total/2
    for c, wch in zip(s, widths):
        d.text((x, cy), c, font=f, fill=INK+(alpha,), anchor="lm",
               stroke_width=3, stroke_fill=HALO+(min(235, alpha),))
        x += wch + spacing
    return (cx-total/2, cy-size*0.62, cx+total/2, cy+size*0.62)

def chrome(img, date_text, family, strip_col, scale_km, width_km,
           legend_rows, alpha=255):
    """Tanggal kanan atas; legenda+skala HANYA y24-607."""
    d = ImageDraw.Draw(img, "RGBA"); W, H = img.size; boxes = []
    f1, f2 = font(36), font(16, "sans-bold")
    tw = max(d.textlength(date_text, font=f1), d.textlength(family, font=f2)) + 28
    x0 = W - tw - 18
    d.rounded_rectangle([x0, SAFE_Y0, W-18, SAFE_Y0+68], 8, fill=CREAM+(min(235,alpha),),
                        outline=INK+(alpha,), width=2)
    d.rectangle([x0, SAFE_Y0+60, W-18, SAFE_Y0+68], fill=strip_col+(alpha,))
    d.text((W-32, SAFE_Y0+24), date_text, font=f1, fill=INK+(alpha,), anchor="rm")
    d.text((W-32, SAFE_Y0+52), family, font=f2, fill=INK+(alpha,), anchor="rm")
    boxes.append(("tanggal", (x0, SAFE_Y0, W-18, SAFE_Y0+68)))
    # skala kanan bawah zona aman
    px = scale_km / width_km * W; x, y = W - px - 30, SAFE_Y1 - 34
    d.rectangle([x, y, x+px/2, y+10], fill=INK+(alpha,))
    d.rectangle([x+px/2, y, x+px, y+10], fill=HALO+(alpha,), outline=INK+(alpha,))
    d.rectangle([x, y, x+px, y+10], outline=INK+(alpha,))
    for lab, xx in (("0", x), (str(scale_km//2), x+px/2), (f"{scale_km} km", x+px)):
        d.text((xx, y-6), lab, font=font(15, "sans-bold"), fill=INK+(alpha,),
               anchor="ms", stroke_width=3, stroke_fill=HALO+(min(240,alpha),))
    boxes.append(("skala", (x-16, y-26, x+px+16, y+12)))
    # legenda kiri bawah zona aman, maks 3 baris
    if legend_rows:
        f = font(16, "sans-bold"); lh = 30
        lw = max(d.textlength(r[1], font=f) for r in legend_rows) + 74
        x0, y1 = 18, SAFE_Y1
        y0 = y1 - lh*len(legend_rows) - 14
        d.rounded_rectangle([x0, y0, x0+lw, y1], 8, fill=CREAM+(min(235,alpha),),
                            outline=INK+(alpha,), width=2)
        for i, (kind, txt, col) in enumerate(legend_rows[:3]):
            cy = y0 + 22 + i*lh
            if kind == "hatch":
                for k in range(4):
                    d.line([x0+12+k*8, cy+9, x0+20+k*8, cy-9], fill=col+(alpha,), width=3)
            elif kind == "block":
                for r_ in range(2):
                    for c_ in range(3):
                        d.rectangle([x0+12+c_*13, cy-11+r_*13, x0+23+c_*13, cy+r_*13],
                                    fill=col+(alpha,), outline=INK+(alpha,))
            elif kind == "dashed":
                dashed_line(d, [(x0+10, cy), (x0+44, cy)], PAL.BORDER+(alpha,), width=2, dash=7, gap=5)
            else:
                city_disc(d, x0+26, cy, col, kind, scale=0.55, alpha=alpha)
            d.text((x0+58, cy), txt, font=f, fill=INK+(alpha,), anchor="lm")
        boxes.append(("legenda", (x0, y0, x0+lw, y1)))
    d.rectangle([6, 6, W-7, H-7], outline=INK+(min(200,alpha),), width=2)
    return boxes

def overlap(a, b, pad=4):
    return not (a[2]+pad < b[0] or b[2]+pad < a[0] or a[3]+pad < b[1] or b[3]+pad < a[1])

def region_labels(img, fr, masks, placed, wanted, scale_px=1.0):
    """Label wilayah manual-terpilih di titik lon/lat yang di dalam masknya."""
    d = ImageDraw.Draw(img, "RGBA"); drawn = []
    for name, lon, lat, size, spacing in wanted:
        s = name
        f = font(size); widths = [d.textlength(c, font=f) for c in s]
        total = sum(widths) + spacing*(len(s)-1)
        for dlon, dlat in [(0,0),(0,-0.35),(0,0.35),(-0.6,0),(0.6,0),(0,-0.7),(0,0.7),(1.2,-0.35),(-1.2,0.35),(0.6,0.7),(-0.6,-0.7)]:
            x, y = fr.p1(lon+dlon, lat+dlat); x *= scale_px; y *= scale_px
            box = (x-total/2, y-size*0.62, x+total/2, y+size*0.62)
            if box[0] < 14 or box[2] > img.width-14 or box[1] < 14 or box[3] > SAFE_Y1:
                continue
            if any(overlap(box, b, 6) for b in placed): continue
            placed.append(spaced(d, x, y, s, size, spacing,
                                 255 if name in ("ANGEVIN","FRANCE","NORMANDY") else 190))
            drawn.append(s); break
    return drawn

# kota: nama, lon, lat, kind, warna, aktif, sisi pelat
CITIES_R1 = [
    ("London", -0.13, 51.51, "bintang", ANGEVIN, False, "right"),
    ("Paris", 2.35, 48.86, "bintang", FRANCE, False, "right"),
    ("Rouen", 1.10, 49.44, "menara", NORM, False, "left"),
    ("Château Gaillard", 1.42, 49.24, "kastel", NORM, True, "right"),
    ("Caen", -0.37, 49.18, "menara", NORM, False, "left"),
]
SEINE_RIVER = [(2.35,48.86),(1.95,49.00),(1.72,49.03),(1.49,49.09),(1.42,49.20),
               (1.33,49.28),(1.15,49.30),(1.00,49.29),(1.10,49.44),(0.95,49.50),
               (0.55,49.45),(0.12,49.42)]
def river_line(d, fr, pts_lonlat, scale_px=1.0, width=5):
    pts = []
    for lon, lat in pts_lonlat:
        x, y = fr.p1(lon, lat); pts.append((x*scale_px, y*scale_px))
    # spline halus
    P = [np.asarray(pts[0])] + [np.asarray(p) for p in pts] + [np.asarray(pts[-1])]
    out = []
    for i in range(1, len(P)-2):
        p0,p1,p2,p3 = P[i-1],P[i],P[i+1],P[i+2]
        for t in np.linspace(0,1,24,endpoint=False):
            out.append(0.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t**2+(-p0+3*p1-3*p2+p3)*t**3))
    out.append(P[-1])
    line = [tuple(p) for p in out]
    d.line(line, fill=HALO+(200,), width=width+4, joint="curve")
    d.line(line, fill=(92,124,140,255), width=width, joint="curve")
    return line

if __name__ == "__main__":
    gate = {}
    # ---- basis kanvas 2100km (tanpa chrome/simbol event) + frame bukti 1500km
    base, fr_b, land_b, masks_b = render_base(1.6, 49.9, 2100, Wpx=2560)
    base.convert("RGB").save(os.path.join(OUT, "r1-kanvas-2100km-1203.png"))
    gate["kanvas"] = {"extent_km": 2100, "pusat": [1.6, 49.9],
                      "wilayah_terwarnai": sorted([k for k in masks_b if not k.startswith("_")])}
    # frame bukti R1 1500km
    img, fr, land, masks = render_base(1.6, 49.9, 1500, Wpx=1280)
    d = ImageDraw.Draw(img, "RGBA")
    river_line(d, fr, SEINE_RIVER, width=4)
    d.text(fr.p1(-1.6, 50.15), "English Channel", font=font(19, "serif-italic"),
           fill=R.OCEAN_LBL+(255,), anchor="mm")
    placed = [b for _, b in chrome(img, "1203", "England–France", FRANCE, 250, 1500,
              [("block", "Troops", FRANCE), ("hatch", "Vassal / disputed", FRANCE),
               ("dashed", "Province border", FRANCE)])]
    d = ImageDraw.Draw(img, "RGBA")
    # panah Paris -> Gaillard satu siluet, ujung di tepi cincin
    gx, gy = fr.p1(1.42, 49.24); px_, py_ = fr.p1(2.35, 48.86)
    ctrl = [(px_-26, py_+6), fr.p1(1.88, 48.96), fr.p1(1.60, 49.10), (gx+32, gy+20)]
    gate["panah_r1"] = arrow_silhouette(img, ctrl, FRANCE, 1.0)
    d = ImageDraw.Draw(img, "RGBA")
    # satu blok peleton + leader Philip (tanpa perisai), di tanah Prancis SE Gaillard
    bx, by = px_+14, py_+58  # blok di pangkal panah, selatan Paris
    placed.append(platoon(d, bx, by, FRANCE))
    placed.append(plate(d, bx+34, by, "Philip", 19, "right"))
    for name, lon, lat, kind, col, active, side in sorted(CITIES_R1, key=lambda c: not c[5]):
        x, y = fr.p1(lon, lat)
        placed.append(city_disc(d, x, y, col, kind, scale=1.0 if active else 0.82, ring=active))
        off = 38 if active else 26
        placed.append(plate(d, x+off if side=="right" else x-off, y, name,
                            20 if active else 18, side))
    gate["label_r1"] = region_labels(img, fr, masks, placed, [
        ("ANGEVIN", -1.7, 52.6, 30, 8), ("NORMANDY", -0.85, 48.82, 20, 4),
        ("FRANCE", 2.55, 47.72, 26, 6), ("HRE", 6.8, 50.6, 22, 5),
        ("FLANDERS", 3.15, 51.08, 17, 3), ("CHAMPAGNE", 4.75, 48.35, 17, 2),
        ("BRITTANY", -2.9, 48.25, 18, 4), ("ALBA", -3.2, 57.3, 20, 5),
        ("VERMANDOIS", 2.95, 49.9, 16, 2), ("IRELAND", -8.0, 53.4, 18, 4),
    ])
    gate["tabrakan_r1"] = sum(1 for i in range(len(placed)) for j in range(i+1, len(placed))
                              if overlap(placed[i], placed[j], 0))
    gate["zona_aman"] = {"y": [SAFE_Y0, SAFE_Y1],
                         "chrome": "tanggal y24-92; legenda y<=607; skala y<=607"}
    img.convert("RGB").save(os.path.join(OUT, "r1-frame-bukti-1500km-1203.png"))
    img.convert("RGB").resize((960,540)).save(os.path.join(OUT, "r1-frame-bukti-1500km-1203.jpg"), quality=90)
    json.dump(gate, open(os.path.join(OUT, "gate-r1.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps(gate, ensure_ascii=False)[:800])
    print("SELESAI", OUT)
