#!/usr/bin/env python3
"""Render kanvas regional R2-R6 + inset taktis/pertempuran (2026-12-14).

Aturan: skill map-timeline L28-L33 v0.3.14. Semua wilayah dalam frame
terwarnai+terlabel (latar redup alpha .16, event bold .38), arsir
vasal/sengketa, simbol cakram geometrik, perisai kepala opsi C datar
tanpa garis penunjuk, panah regional ukuran v17 (pita 5->8, kepala
34x28, outline tipis), zoom perang tanpa panah (blok bergerak, X merah
tanpa border putih saat kontak), palet tunggal palet_peta, relief
SR_50M termasking darat (DEM GLO-30 lokal hanya Seine -> dicatat jujur),
tanpa glyph pohon/gunung, border provinsi = border sub-polity Cliopatria.
Data: Cliopatria snapshot tahun event + Natural Earth 10m pantai.
Output: peta/regional/r2-r6-20261214/ kanvas dasar 1920 + frame bukti 1280.
"""
import json, math, os, sys, hashlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont
BASE = "../.."
sys.path.insert(0, os.path.join(BASE, "peta/regional"))
import render_peta_regional_uji90 as R
import palet_peta as PAL
OUT = os.path.join(BASE, "peta/regional/r2-r6-20261214")
os.makedirs(OUT, exist_ok=True)
INK, HALO, PAPER = PAL.INK, PAL.HALO, PAL.PAPER
CREAM = (246, 238, 218); GOLD = (216, 164, 52); LEG_STAR = (245, 190, 50)

def font(px, kind="serif-bold"):
    if kind in ("serif-bold", "serif", "serif-italic", "sans-bold"):
        return R.font(px, kind)
    return ImageFont.truetype(os.path.join(BASE, "peta/fonts/AlegreyaSans-Medium.ttf"), int(px))

# ---------- Cliopatria: semua polity tahun yang dibutuhkan ----------
YEARS = {1192, 1200, 1202, 1203, 1204, 1206, 1209, 1212, 1213, 1214}
print("muat Cliopatria...")
with open(os.path.join(BASE, "peta/cliopatria.geojson")) as f:
    feats = json.load(f)["features"]
CLIO = {}   # year -> list (name, polys, bbox)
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

# relief SR_50M cache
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
    sel = land
    if sel.sum() < 100:
        return np.zeros_like(v)
    S = np.clip((v - np.median(v[sel])) / (np.std(v[sel]) + 1e-6), -2.5, 2.5)
    return np.where(land, S, 0).astype(np.float32)   # termasking darat

PALETTE = [(150,90,60),(90,130,90),(70,100,150),(160,120,50),(130,70,110),
           (60,130,130),(170,80,70),(110,110,60),(80,80,140),(190,140,80),
           (100,150,110),(150,60,90)]
def polity_color(name, event_colors):
    if name in event_colors:
        return event_colors[name]
    h = int(hashlib.md5(name.encode()).hexdigest()[:6], 16)
    return PALETTE[h % len(PALETTE)]

SHORT = {"Holy Roman Empire": "HRE", "Byzantine Empire": "BYZANTINE EMPIRE",
         "Kingdom of France": "FRANCE", "Angevin Empire": "ANGEVIN",
         "Republic of Venice": "VENICE", "Ayyubid Sultanate": "AYYUBID",
         "Almohad Caliphate": "ALMOHAD", "Crown of Aragon": "ARAGON",
         "County of Toulouse": "TOULOUSE", "Kingdom of Georgia": "GEORGIA",
         "Sultanate of Rum": "RUM", "Ghurid Dynasty": "GHURID",
         "Khwarezmid Empire": "KHWAREZM", "Great Jin": "JIN",
         "Southern Song": "SONG", "Western Xia": "XIA",
         "Mongol Empire": "MONGOLS", "Second Bulgarian Empire": "BULGARIA",
         "Kingdom of Hungary": "HUNGARY", "Kingdom of Jerusalem": "JERUSALEM",
         "Abbasid Caliphate": "ABBASID", "Kingdom of Castile": "CASTILE",
         "Kingdom of Leon": "LEON", "Kingdom of Navarre": "NAVARRE",
         "Kingdom of Portugal": "PORTUGAL", "Papal States": "PAPAL STATES",
         "Qara Khitai": "QARA KHITAI", "Kara-Khitans": "QARA KHITAI",
         "Khwarezmid Dynasty": "KHWAREZM", "Zengid Dynasty": "ZENGID", "Kingdom of Croatia": "CROATIA",
         "Kingdom of Serbia": "SERBIA", "Despotate of Epirus": "EPIRUS",
         "Latin Empire": "LATIN EMPIRE", "Nicaean Empire": "NICAEA",
         "Empire of Trebizond": "TREBIZOND", "Goryeo": "GORYEO",
         "Khmer Empire": "KHMER", "Champa": "CHAMPA", "Pagan Kingdom": "PAGAN"}
def short_name(n):
    if n in SHORT: return SHORT[n]
    s = n
    for pre in ("Giudicato of ", "Kingdom of ", "County of ", "Duchy of ", "Empire of ",
                "Sultanate of ", "Republic of ", "Principality of "):
        if s.startswith(pre): s = s[len(pre):]
    return s.upper()

def render_base(clon, clat, width_km, year, event_colors, hatch_names, Wpx=1280):
    """Kanvas dasar: semua wilayah terwarnai, relief termasking, border."""
    R.W, R.H = Wpx, int(Wpx * 9 / 16)
    fr = R.Frame(clon, clat, width_km)
    bbox = R.frame_bbox(fr, pad_deg=1.0)
    land = R.mask_of_rings(fr, R.LAND_RINGS, bbox)
    arr = np.empty((R.H, R.W, 3), np.float32); arr[:] = PAPER
    arr[land] = np.asarray(PAL.LAND_WASH, np.float32) * 0.55 + np.asarray(PAPER, np.float32) * 0.45
    masks = {}
    for name, polys, bb in CLIO.get(year, []):
        if bb[2] < bbox[0] or bb[0] > bbox[2] or bb[3] < bbox[1] or bb[1] > bbox[3]:
            continue
        m = R.mask_of_polys(fr, polys, bbox) & land
        if m.sum() < 30:
            continue
        # polity tumpang tindih (agregat vs sub): yang kecil digambar belakangan
        masks[name] = m
    for name, m in sorted(masks.items(), key=lambda kv: -kv[1].sum()):
        col = np.asarray(polity_color(name, event_colors), np.float32)
        a = PAL.WASH_ALPHA_EVENT if name in event_colors else PAL.WASH_ALPHA_LATAR
        if name in hatch_names:
            a = min(a, 0.20)
        arr[m] = arr[m] * (1 - a) + col * a
    # arsir vasal/sengketa
    yy, xx = np.mgrid[0:R.H, 0:R.W]
    diag = ((xx + yy) % 14) < 3
    for name in hatch_names:
        if name in masks:
            m = masks[name] & diag
            col = np.asarray(polity_color(name, event_colors), np.float32)
            arr[m] = arr[m] * 0.45 + col * 0.55
    S = relief_arr(fr, land)
    arr = arr * (1 + 0.07 * S)[..., None]
    arr = PAL.grade_wash(arr, land)
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    # border provinsi/sub-polity: semua border Cliopatria tipis
    for name, polys, bb in CLIO.get(year, []):
        if name not in masks: continue
        for poly in polys:
            r = R.clip_ring(poly[0], bbox)
            if r is None: continue
            pts = R.thin_px(fr.proj(r[:, 0], r[:, 1]), 1.6)
            if len(pts) >= 3:
                d.line([tuple(p) for p in pts] + [tuple(pts[0])],
                       fill=PAL.BORDER + (110,), width=1, joint="curve")
    for ring in R.LAND_RINGS:
        r = R.clip_ring(ring, bbox)
        if r is None: continue
        pts = R.thin_px(fr.proj(r[:, 0], r[:, 1]), 1.6)
        if len(pts) >= 3:
            d.line([tuple(p) for p in pts] + [tuple(pts[0])],
                   fill=R.COAST + (215,), width=2, joint="curve")
    return img, fr, land, masks

# ---------- simbol cakram geometrik (set Seine v3) ----------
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
        d.polygon(pts, fill=LEG_STAR + (255,), outline=(60, 40, 20, 255))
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

# ---------- perisai kepala opsi C datar ----------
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
    S = 3
    big = img.convert("RGBA").resize((img.width*S, img.height*S), Image.LANCZOS)
    d = ImageDraw.Draw(big, "RGBA")
    cx, top, w, h = cx*S, top*S, 46*scale*S, 58*scale*S
    pts = shield_path(cx, top, w, h)
    d.polygon(pts, fill=fill + (255,))
    d.line(pts + [pts[0]], fill=INK + (255,), width=2*S, joint="curve")
    inner = shield_path(cx, top+5*S, w-10*S, h-11*S)
    d.line(inner + [inner[0]], fill=CREAM + (220,), width=S, joint="curve")
    ex, ey, s = cx, top + h*0.42, 11*scale*S
    if emblem == "fleur":
        for dx, dy, rx, ry in [(0,-0.55,0.34,0.62),(-0.62,0.05,0.30,0.52),(0.62,0.05,0.30,0.52)]:
            d.ellipse([ex+(dx-rx)*s, ey+(dy-ry)*s, ex+(dx+rx)*s, ey+(dy+ry)*s],
                      fill=GOLD+(255,), outline=INK+(255,))
        d.rectangle([ex-0.78*s, ey+0.52*s, ex+0.78*s, ey+0.78*s], fill=GOLD+(255,), outline=INK+(255,))
    elif emblem == "crescent":
        d.ellipse([ex-s, ey-s, ex+s, ey+s], fill=GOLD+(255,))
        d.ellipse([ex-0.35*s, ey-0.95*s, ex+1.25*s, ey+0.95*s], fill=fill+(255,))
    else:
        p = []
        for k in range(10):
            r = (1.15 if k % 2 == 0 else 0.5) * s
            a = -math.pi/2 + k*math.pi/5
            p.append((ex + r*math.cos(a), ey + r*math.sin(a)))
        d.polygon(p, fill=GOLD+(255,), outline=INK+(255,))
    f = ImageFont.truetype(os.path.join(BASE, "peta/fonts/AlegreyaSans-Bold.ttf"), int(19*scale*S))
    tw = d.textlength(name, font=f); pw, ph = tw + 24*S, 32*scale*S
    px = cx + plate_side*(w/2 - 4*S) if plate_side > 0 else cx - w/2 + 4*S - pw
    py = top + 8*S
    d.rounded_rectangle([px, py, px+pw, py+ph], 5*S, fill=CREAM+(255,), outline=INK+(255,), width=2*S)
    d.text((px+pw/2, py+ph/2), name, font=f, fill=INK+(255,), anchor="mm")
    out = big.resize(img.size, Image.LANCZOS)
    box = (min(cx-w/2, px)/S, top/S, max(cx+w/2, px+pw)/S, (top+h)/S)
    return out, box

# ---------- panah regional v17 ----------
def arrow(img, ctrl_px, col):
    """Catmull-Rom sentripetal resample 2px, pita 5->8, kepala 34x28."""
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
    if len(rp) > 12:  # haluskan zigzag waypoint rapat (gate belok <6 deg)
        from scipy import ndimage as _ndi
        _sm = np.stack([_ndi.gaussian_filter1d(rp[:,0], 8, mode="nearest"),
                        _ndi.gaussian_filter1d(rp[:,1], 8, mode="nearest")], axis=1)
        _sm[0], _sm[-1] = rp[0], rp[-1]; rp = _sm
    tang = np.gradient(rp, axis=0); tang /= np.maximum(np.hypot(tang[:,0], tang[:,1]), 1e-9)[:, None]
    turns = np.arccos(np.clip(np.sum(tang[:-1]*tang[1:], axis=1), -1, 1))
    max_turn = float(np.degrees(turns.max())) if len(turns) else 0.0
    ux, uy = tang[-1]
    gx, gy = P[-1] - P[0]; gl = math.hypot(gx, gy)
    assert ux*gx/gl + uy*gy/gl > 0, "kepala panah berbalik"
    # pangkal kepala 34px sebelum ujung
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
    perp = np.array([-uy, ux])
    notch = tip - np.array([ux, uy]) * 26
    head = [tuple(tip*S), tuple((base_c + perp*14)*S), tuple(notch*S),
            tuple((base_c - perp*14)*S)]
    d.polygon(head, fill=col+(255,), outline=INK+(255,), width=2*S)
    img.alpha_composite(ov.resize(img.size, Image.LANCZOS))
    return {"panjang_px": round(float(total),1), "belok_maks_deg": round(max_turn,2), "_pts": rp}

# ---------- blok perang + X ----------
def troop_block(d, cx, cy, ang_deg, col, cols=4, rows=3, sq=13, gap=4):
    a = math.radians(ang_deg); ux, uy = math.cos(a), math.sin(a); vx, vy = -uy, ux
    depth = cols*sq + (cols-1)*gap; width = rows*sq + (rows-1)*gap
    for i in range(cols):
        for j in range(rows):
            du = -depth/2 + i*(sq+gap) + sq/2; dv = -width/2 + j*(sq+gap) + sq/2
            px, py = cx+ux*du+vx*dv, cy+uy*du+vy*dv
            pts = [(px+ux*dx+vx*dy, py+uy*dx+vy*dy)
                   for dx, dy in ((-sq/2,-sq/2),(sq/2,-sq/2),(sq/2,sq/2),(-sq/2,sq/2))]
            d.polygon(pts, fill=col+(255,), outline=INK+(255,))
    f0 = (cx+ux*(depth/2+3)+vx*(-width/2), cy+uy*(depth/2+3)+vy*(-width/2))
    f1 = (cx+ux*(depth/2+3)+vx*(width/2), cy+uy*(depth/2+3)+vy*(width/2))
    d.line([f0, f1], fill=CREAM+(255,), width=4)
    return (cx-depth/2-6, cy-width/2-6, cx+depth/2+6, cy+width/2+6)

def battle_x(d, x, y, r=17):
    d.line([x-r, y-r, x+r, y+r], fill=(225,45,45,255), width=8)
    d.line([x-r, y+r, x+r, y-r], fill=(225,45,45,255), width=8)
    return (x-r-4, y-r-4, x+r+4, y+r+4)

def text_box(d, xy, s, f, anchor="mm", spacing=0):
    if spacing:
        widths = [d.textlength(c, font=f) for c in s]
        total = sum(widths) + spacing*(len(s)-1)
        return (xy[0]-total/2, xy[1]-f.size*0.62, xy[0]+total/2, xy[1]+f.size*0.62)
    bb = d.textbbox(xy, s, font=f, anchor=anchor)
    return tuple(bb)

def spaced(d, cx, cy, s, size, spacing, alpha=255):
    f = font(size); widths = [d.textlength(c, font=f) for c in s]
    total = sum(widths) + spacing*(len(s)-1); x = cx - total/2
    for c, wch in zip(s, widths):
        d.text((x, cy), c, font=f, fill=INK+(alpha,), anchor="lm",
               stroke_width=3, stroke_fill=HALO+(min(235, alpha),))
        x += wch + spacing
    return (cx-total/2, cy-size*0.62, cx+total/2, cy+size*0.62)

def overlap(a, b, pad=4):
    return not (a[2]+pad < b[0] or b[2]+pad < a[0] or a[3]+pad < b[1] or b[3]+pad < a[1])

def labels(img, fr, masks, event_colors, placed, max_n=14):
    d = ImageDraw.Draw(img, "RGBA")
    items = []
    for name, m in masks.items():
        ys, xs = np.nonzero(m)
        if len(xs) < 500: continue
        items.append((0 if name in event_colors else 1, -len(xs), name, xs, ys))
    items.sort(key=lambda t: (t[0], t[1]))
    drawn = []
    for _pri, _neg, name, xs, ys in items:
        if len(drawn) >= max_n: break
        s = short_name(name)
        # kandidat titik: centroid + kuantil mask (label wajib di dalam wilayahnya)
        cand = [(xs.mean(), ys.mean())]
        for q in (0.5, 0.35, 0.65, 0.25, 0.75):
            cand.append((np.quantile(xs, q), np.quantile(ys, q)))
        m = masks[name]
        done = False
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
                if box[0] < 16 or box[2] > img.width-16 or box[1] < 16 or box[3] > img.height-16:
                    continue
                if any(overlap(box, b, 6) for b in placed): continue
                alpha = 255 if name in event_colors else 175
                placed.append(spaced(d, cx, cy, s, size, spacing, alpha))
                drawn.append(s); done = True; break
    return drawn

def chrome(img, date_text, family, strip_col, scale_km, width_km, legend_rows):
    d = ImageDraw.Draw(img, "RGBA"); W, H = img.size; boxes = []
    # tanggal satu kanan atas
    f1, f2 = font(38), font(17, "sans-bold")
    tw = max(d.textlength(date_text, font=f1), d.textlength(family, font=f2)) + 28
    x0 = W - tw - 18
    d.rounded_rectangle([x0, 14, W-18, 92], 8, fill=CREAM+(235,), outline=INK+(255,), width=2)
    d.rectangle([x0, 84, W-18, 92], fill=strip_col+(255,))
    d.text((W-32, 38), date_text, font=f1, fill=INK+(255,), anchor="rm")
    d.text((W-32, 68), family, font=f2, fill=INK+(255,), anchor="rm")
    boxes.append((x0, 14, W-18, 92))
    # skala
    px = scale_km / width_km * W; x, y = W - px - 30, H - 42
    d.rectangle([x, y, x+px/2, y+10], fill=INK+(230,))
    d.rectangle([x+px/2, y, x+px, y+10], fill=HALO+(230,), outline=INK+(230,))
    d.rectangle([x, y, x+px, y+10], outline=INK+(230,))
    for lab, xx in (("0", x), (str(scale_km//2), x+px/2), (f"{scale_km} km", x+px)):
        d.text((xx, y-8), lab, font=font(15, "sans-bold"), fill=INK+(255,), anchor="ms",
               stroke_width=3, stroke_fill=HALO+(240,))
    boxes.append((x-16, y-28, x+px+16, y+14))
    # legenda kertas maks 3 baris
    if legend_rows:
        f = font(16, "sans-bold"); lh = 30
        lw = max(d.textlength(r[1], font=f) for r in legend_rows) + 74
        x0, y0 = 18, H - 18 - lh*len(legend_rows) - 14
        d.rounded_rectangle([x0, y0, x0+lw, H-18], 8, fill=CREAM+(235,), outline=INK+(255,), width=2)
        for i, (kind, txt, col) in enumerate(legend_rows[:3]):
            cy = y0 + 22 + i*lh
            if kind == "x":
                battle_x(d, x0+26, cy, 10)
            elif kind == "hatch":
                for k in range(4):
                    d.line([x0+12+k*8, cy+9, x0+20+k*8, cy-9], fill=col+(255,), width=3)
            elif kind == "block":
                for r_ in range(2):
                    for c_ in range(3):
                        d.rectangle([x0+12+c_*13, cy-11+r_*13, x0+23+c_*13, cy+r_*13],
                                    fill=col+(255,), outline=INK+(255,))
            else:
                city_disc(d, x0+26, cy, col, kind, scale=0.55)
            d.text((x0+58, cy), txt, font=f, fill=INK+(255,), anchor="lm")
        boxes.append((x0, y0, x0+lw, H-18))
    # bingkai garis ganda
    d.rectangle([6, 6, W-7, H-7], outline=INK+(200,), width=2)
    d.rectangle([12, 12, W-13, H-13], outline=INK+(120,), width=1)
    return boxes

# ================= definisi kanvas =================
# event_colors nama Cliopatria -> warna pihak; hatch = vasal/sengketa
CANVASES = [
 dict(id="R2", nama="Prancis selatan–Iberia", clon=1.0, clat=42.3, kanvas_km=2100, frame_km=1500,
      year=1209, date="Jul 1209", family="Albigensian–Iberia",
      event={"County of Toulouse": (150,40,90), "Crown of Aragon": (190,120,30),
             "Almohad Caliphate": (40,130,90), "Kingdom of France": PAL.FRANCE_BLUE},
      hatch=["County of Toulouse", "County of Barcelona"],
      cities=[("Béziers",3.22,43.34,"kastel",(150,40,90),True),("Toulouse",1.44,43.60,"menara",(150,40,90),False),
              ("Carcassonne",2.35,43.21,"kastel",(150,40,90),False),("Zaragoza",-0.88,41.65,"menara",(190,120,30),False),
              ("Toledo",-4.02,39.86,"bintang",(170,60,50),False)],
      arrow=([(4.80,45.45),(4.35,44.55),(3.75,43.80),(3.30,43.40)], PAL.FRANCE_BLUE),
      head=("Simon de Montfort", PAL.FRANCE_BLUE, "fleur", (4.6,44.6), 1),
      scale=250, legend=[("kastel","Castle / city",(150,40,90)),("hatch","Vassal / disputed",(150,40,90))]),
 dict(id="R3", nama="Adriatik–Aegea–Mesir", clon=23.0, clat=39.0, kanvas_km=3920, frame_km=2800,
      year=1204, date="Apr 1204", family="Crusade–Venice–Byzantium",
      event={"Byzantine Empire": PAL.BYZ_PURPLE, "Republic of Venice": PAL.VENICE_TERRA,
             "Ayyubid Sultanate": (40,130,90), "Second Bulgarian Empire": (44,128,72)},
      hatch=["Kingdom of Croatia"],
      cities=[("Constantinople",28.98,41.01,"jangkar",PAL.BYZ_PURPLE,True),
              ("Venice",12.34,45.44,"jangkar",PAL.VENICE_TERRA,False),
              ("Zara",15.24,44.12,"kastel",(120,90,60),False),
              ("Athens",23.73,37.98,"menara",PAL.BYZ_PURPLE,False)],
      arrow=([(12.9,45.0),(13.9,44.75),(14.55,44.25),(14.622,43.644),(15.913,42.612),(16.330,42.582),(18.767,40.595),(18.714,40.084),(18.603,40.005),(19.550,39.550),(20.050,38.550),(20.350,37.600),(21.305,36.200),(21.597,36.200),(21.866,35.975),(23.096,35.975),(24.016,36.629),(24.108,36.775),(24.727,37.185),(24.944,37.185),(25.108,37.283),(25.440,37.292),(25.659,37.419),(25.670,37.839),(25.182,38.268),(25.280,39.127),(25.406,39.322),(25.953,39.702),(25.807,39.780),(25.821,39.898),(26.050,39.950),(26.280,40.050),(26.380,40.150),(26.460,40.220),(26.650,40.350),(27.050,40.550),(28.20,40.85),(28.65,40.92)], PAL.VENICE_TERRA),
      head=("Dandolo of Venice", PAL.VENICE_TERRA, "star", (17.5,43.8), 1),
      scale=500, legend=[("jangkar","Harbour",PAL.BYZ_PURPLE),("kapal","Fleet route",PAL.VENICE_TERRA)]),
 dict(id="R4", nama="Laut Hitam–Kaukasus", clon=40.0, clat=42.0, kanvas_km=3080, frame_km=2200,
      year=1203, date="1203", family="Georgia–Caucasus",
      event={"Kingdom of Georgia": (30,140,140), "Sultanate of Rum": (180,90,40),
             "Byzantine Empire": PAL.BYZ_PURPLE, "Second Bulgarian Empire": (44,128,72)},
      hatch=[],
      cities=[("Tbilisi",44.78,41.72,"bintang",(30,140,140),True),
              ("Ani",43.57,40.51,"kastel",(30,140,140),False),
              ("Constantinople",28.98,41.01,"jangkar",PAL.BYZ_PURPLE,False),
              ("Trabzon",39.72,41.00,"jangkar",(90,90,160),False)],
      arrow=([(44.6,41.6),(44.0,41.15),(43.57,40.51),(42.4,40.15),(41.35,40.0)], (30,140,140)),
      head=("Tamar of Georgia", (30,140,140), "star", (46.5,43.3), 1),
      scale=500, legend=[("bintang","Capital",(30,140,140)),("kastel","Castle / city",(30,140,140))]),
 dict(id="R5", nama="Khurasan–India", clon=66.0, clat=33.5, kanvas_km=5320, frame_km=3800,
      year=1200, date="1200", family="Ghurid–India–Khwarezm",
      event={"Ghurid Dynasty": (170,90,30), "Khwarezmid Dynasty": (60,110,170),
             "Kara-Khitans": (140,60,130)},
      hatch=[],
      cities=[("Ghazni",68.42,33.55,"menara",(170,90,30),True),
              ("Herat",62.20,34.35,"menara",(170,90,30),False),
              ("Delhi",77.21,28.61,"bintang",(150,50,50),False),
              ("Samarkand",66.96,39.65,"menara",(60,110,170),False),
              ("Lahore",74.34,31.55,"menara",(170,90,30),False)],
      arrow=([(68.6,33.4),(71.5,32.6),(74.3,31.4),(76.8,28.9)], (170,90,30)),
      head=("Muhammad of Ghor", (170,90,30), "crescent", (63.5,30.5), 1),
      scale=500, legend=[("bintang","Capital",(150,50,50)),("menara","City",(170,90,30))]),
 dict(id="R6", nama="Stepa–China", clon=102.0, clat=41.5, kanvas_km=6300, frame_km=4500,
      year=1206, date="1206", family="Steppe–China",
      event={"Mongol Empire": (150,98,58), "Great Jin": (180,140,40),
             "Southern Song": (34,110,60), "Western Xia": (170,60,60),
             "Kara-Khitans": (140,60,130)},
      hatch=[],
      cities=[("Zhongdu",116.40,39.90,"bintang",(180,140,40),True),
              ("Zhongxingfu",106.23,38.49,"kastel",(170,60,60),False),
              ("Kaifeng",114.31,34.80,"menara",(180,140,40),False),
              ("Karakorum",102.83,47.20,"menara",(150,98,58),False)],
      arrow=([(103.2,46.8),(104.8,42.8),(105.9,39.2)], (150,98,58)),
      head=("Temujin", (150,98,58), "star", (95.0,47.5), 1),
      scale=1000, legend=[("bintang","Capital",(180,140,40)),("kastel","Castle / city",(170,60,60))]),
]
INSETS = [
 dict(id="R3-ZARA", nama="Pesisir Zara taktis", clon=15.24, clat=44.12, kanvas_km=700, frame_km=220,
      year=1202, date="Nov 1202", family="Crusade–Venice", mode="siege",
      event={"Republic of Venice": PAL.VENICE_TERRA, "Kingdom of Hungary": (60,120,70)},
      hatch=["Kingdom of Croatia"],
      cities=[("Zara",15.24,44.12,"kastel",(120,90,60),True),("Venice",12.34,45.44,"jangkar",PAL.VENICE_TERRA,False)],
      head=("Dandolo of Venice", PAL.VENICE_TERRA, "star", (16.6,44.9), 1),
      sides=(PAL.VENICE_TERRA, (60,120,70)), scale=50,
      legend=[("block","1 block = 1 company",PAL.VENICE_TERRA),("x","Battle",(225,45,45))]),
 dict(id="R4-BASIANI", nama="Basiani–Kaukasus pertempuran", clon=41.35, clat=41.25, kanvas_km=700, frame_km=90,
      year=1203, date="1203", family="Georgia", mode="battle",
      event={"Kingdom of Georgia": (30,140,140), "Sultanate of Rum": (180,90,40)}, hatch=[],
      cities=[("Basiani",41.35,41.25,"menara",(30,140,140),True)],
      head=("Tamar of Georgia", (30,140,140), "star", (40.95,41.48), 1),
      sides=((30,140,140), (180,90,40)), scale=10,
      legend=[("block","1 block = 1 company",(30,140,140)),("x","Battle",(225,45,45))]),
 dict(id="R5-TARAIN", nama="Tarain–Delhi pertempuran", clon=76.85, clat=29.85, kanvas_km=700, frame_km=90,
      year=1192, date="1192", family="Ghurid–India", mode="battle",
      event={"Ghurid Dynasty": (170,90,30)}, hatch=[],
      cities=[("Tarain",76.85,29.85,"menara",(150,50,50),True)],
      head=("Prithviraj Chauhan", (150,50,50), "star", (77.15,30.08), 1),
      sides=((150,50,50), (170,90,30)), scale=10,
      legend=[("block","1 block = 1 company",(150,50,50)),("x","Battle",(225,45,45))]),
 dict(id="R2-BEZIERS", nama="Languedoc–Béziers taktis", clon=3.22, clat=43.34, kanvas_km=700, frame_km=220,
      year=1209, date="22 Jul 1209", family="Albigensian", mode="siege",
      event={"County of Toulouse": (150,40,90), "Kingdom of France": PAL.FRANCE_BLUE},
      hatch=["County of Toulouse"],
      cities=[("Béziers",3.22,43.34,"kastel",(150,40,90),True),("Carcassonne",2.35,43.21,"kastel",(150,40,90),False)],
      head=("Simon de Montfort", PAL.FRANCE_BLUE, "fleur", (4.0,43.85), 1),
      sides=(PAL.FRANCE_BLUE, (150,40,90)), scale=50,
      legend=[("block","1 block = 1 company",PAL.FRANCE_BLUE),("x","Battle",(225,45,45))]),
 dict(id="R6-ZHONGXINGFU", nama="Zhongxingfu–Xia taktis", clon=106.23, clat=38.49, kanvas_km=700, frame_km=220,
      year=1209, date="1209", family="Steppe–China", mode="siege",
      event={"Western Xia": (170,60,60), "Mongol Empire": (150,98,58)}, hatch=[],
      cities=[("Zhongxingfu",106.23,38.49,"kastel",(170,60,60),True)],
      head=("Temujin", (150,98,58), "star", (107.1,39.05), 1),
      sides=((150,98,58), (170,60,60)), scale=50,
      legend=[("block","1 block = 1 company",(150,98,58)),("x","Battle",(225,45,45))]),
 dict(id="R2-LASNAVAS", nama="Sierra Morena–Las Navas pertempuran", clon=-3.55, clat=38.32, kanvas_km=700, frame_km=90,
      year=1212, date="Jul 1212", family="Iberia", mode="battle",
      event={"Almohad Caliphate": (40,130,90), "Kingdom of Castile": (170,60,50)}, hatch=[],
      cities=[("Las Navas",-3.55,38.32,"menara",(170,60,50),True)],
      head=("Alfonso VIII", (170,60,50), "star", (-3.85,38.55), 1),
      sides=((170,60,50), (40,130,90)), scale=10,
      legend=[("block","1 block = 1 company",(170,60,50)),("x","Battle",(225,45,45))]),
 dict(id="R2-MURET", nama="Toulouse–Muret pertempuran", clon=1.32, clat=43.46, kanvas_km=630, frame_km=90,
      year=1213, date="Sep 1213", family="Albigensian–Aragon", mode="battle",
      event={"County of Toulouse": (150,40,90), "Crown of Aragon": (190,120,30),
             "Kingdom of France": PAL.FRANCE_BLUE},
      hatch=["County of Toulouse"],
      cities=[("Muret",1.32,43.46,"menara",(150,40,90),True),("Toulouse",1.44,43.60,"menara",(150,40,90),False)],
      head=("Simon de Montfort", PAL.FRANCE_BLUE, "fleur", (1.02,43.68), 1),
      sides=(PAL.FRANCE_BLUE, (190,120,30)), scale=10,
      legend=[("block","1 block = 1 company",PAL.FRANCE_BLUE),("x","Battle",(225,45,45))]),
 dict(id="R1-BOUVINES", nama="Flanders–Bouvines pertempuran", clon=3.16, clat=50.58, kanvas_km=630, frame_km=90,
      year=1214, date="Jul 1214", family="England–France", mode="battle",
      event={"Kingdom of France": PAL.FRANCE_BLUE, "Holy Roman Empire": (120,110,90)},
      hatch=["County of Flanders"],
      cities=[("Bouvines",3.16,50.58,"menara",PAL.FRANCE_BLUE,True)],
      head=("Philip", PAL.FRANCE_BLUE, "fleur", (2.86,50.80), 1),
      sides=(PAL.FRANCE_BLUE, (120,110,90)), scale=10,
      legend=[("block","1 block = 1 company",PAL.FRANCE_BLUE),("x","Battle",(225,45,45))]),
]

report = {}
ONLY = os.environ.get("ONLY","").split(",") if os.environ.get("ONLY") else None
for spec in CANVASES + INSETS:
    if ONLY and spec["id"] not in ONLY: continue
    cid = spec["id"]; print("==", cid)
    # kanvas dasar 1920 (extent kanvas_km, tanpa simbol event)
    base, fr_b, land_b, masks_b = render_base(spec["clon"], spec["clat"], spec["kanvas_km"],
                                              spec["year"], spec["event"], spec["hatch"], Wpx=1920)
    placed_b = []
    drawn_b = labels(base, fr_b, masks_b, spec["event"], placed_b, max_n=16)
    base.convert("RGB").save(os.path.join(OUT, f"{cid.lower()}-kanvas.png"))
    # frame bukti 1280 (extent frame_km)
    img, fr, land, masks = render_base(spec["clon"], spec["clat"], spec["frame_km"],
                                       spec["year"], spec["event"], spec["hatch"], Wpx=1280)
    strip = next(iter(spec["event"].values()))
    placed = chrome(img, spec["date"], spec["family"], strip, spec["scale"],
                    spec["frame_km"], spec["legend"])
    d = ImageDraw.Draw(img, "RGBA")
    gate = {"label_wilayah": [], "tabrakan": 0, "panah": None, "sampel_darat_panah_laut": None}
    # panah regional / blok perang
    mode = spec.get("mode", "region")
    city_xy = {}
    for name, lon, lat, kind, col, active in spec["cities"]:
        city_xy[name] = fr.p1(lon, lat)
    if mode == "region" and spec.get("arrow"):
        ctrl = [fr.p1(lon, lat) for lon, lat in spec["arrow"][0]]
        gate["panah"] = arrow(img, ctrl, spec["arrow"][1])
        d = ImageDraw.Draw(img, "RGBA")
        if cid in ("R3",):
            pts = gate["panah"].pop("_pts")
            keep = [p for p in pts if np.hypot(p[0]-pts[0][0], p[1]-pts[0][1]) > 70
                    and np.hypot(p[0]-pts[-1][0], p[1]-pts[-1][1]) > 70]
            def _dard(p):
                lon, lat = fr.lon_at_x(p[0]), fr.lat_at_y(p[1])
                return 26.1 <= lon <= 27.05 and 39.9 <= lat <= 40.55
            inside = [p for p in keep if 0 <= int(p[1]) < land.shape[0]
                      and 0 <= int(p[0]) < land.shape[1] and land[int(p[1]), int(p[0])]]
            gate["sampel_darat_panah_laut"] = {
                "total_spline": len(keep), "di_darat": len(inside),
                "di_dardanelles_pengecualian": sum(1 for p in inside if _dard(p)),
                "di_luar_dardanelles": sum(1 for p in inside if not _dard(p))}
        else:
            gate["panah"].pop("_pts", None)
    # kota
    for name, lon, lat, kind, col, active in spec["cities"]:
        x, y = city_xy[name]
        if not (-40 < x < 1320 and -40 < y < 760):
            continue
        box = city_disc(d, x, y, col, kind, scale=1.0 if active else 0.8, ring=active)
        placed.append(box)
        # pelat nama menempel, sisi dipilih bebas tabrakan
        f = font(20, "sans-bold"); tw = d.textlength(name, font=f)
        for dx, dy, anchor in ((34, -6, "lm"), (-34, -6, "rm"), (0, 44, "mm"), (0, -48, "mm")):
            bb = d.textbbox((x+dx, y+dy), name, font=f, anchor=anchor)
            bb = (bb[0]-8, bb[1]-5, bb[2]+8, bb[3]+5)
            if bb[0] < 14 or bb[2] > 1266 or bb[1] < 14 or bb[3] > 706: continue
            if any(overlap(bb, b, 4) for b in placed): continue
            d.rounded_rectangle(bb, 6, fill=CREAM+(240,), outline=INK+(255,), width=2)
            d.text((x+dx, y+dy), name, font=f, fill=INK+(255,), anchor=anchor)
            placed.append(bb); break
    # blok perang / kepungan (tanpa panah)
    if mode in ("battle", "siege"):
        aname = spec["cities"][0][0]; ax, ay = city_xy[aname]
        c1, c2 = spec["sides"]
        if mode == "battle":
            # dua pihak bertemu dekat X di tenggara kota; blok kontak ~18px dari X
            xx_, yy_ = ax + 120, ay + 78
            placed.append(troop_block(d, xx_-88, yy_+34, -18, c1))
            placed.append(troop_block(d, xx_-70, yy_+96, -38, c1, cols=3, rows=3))
            placed.append(troop_block(d, xx_+88, yy_-30, 162, c2))
            placed.append(troop_block(d, xx_+66, yy_-92, 142, c2, cols=3, rows=3))
            placed.append(battle_x(d, xx_, yy_))
        else:
            for ang in (35, 80, 125, 170, 215, 260, 305):
                a = math.radians(ang)
                bx, by = ax + 132*math.cos(a), ay + 132*math.sin(a)
                placed.append(troop_block(d, bx, by, ang+180, c1, cols=3, rows=2, sq=12))
            placed.append(battle_x(d, ax+46, ay+36))
    # perisai kepala opsi C
    if spec.get("head"):
        hname, hcol, emblem, (hlon, hlat), side = spec["head"]
        hx, hy = fr.p1(hlon, hlat)
        hx = min(max(hx, 90), 920); hy = min(max(hy, 40), 580)
        img, hbox = draw_head(img, hx, hy, hname, hcol, emblem, side)
        placed.append(hbox)
        d = ImageDraw.Draw(img, "RGBA")
    gate["label_wilayah"] = labels(img, fr, masks, spec["event"], placed,
                                   max_n=14 if mode == "region" else 8)
    # gate tabrakan antar kotak tercatat (kecuali blok perang vs X yang memang kontak)
    coll = 0
    for i in range(len(placed)):
        for j in range(i+1, len(placed)):
            if overlap(placed[i], placed[j], 0):
                coll += 1
    gate["tabrakan"] = coll
    gate["wilayah_terwarnai"] = len(masks)
    gate["label_kanvas_dasar"] = drawn_b
    gate["event_hadir_di_cliopatria"] = [n for n in spec["event"] if n in masks]
    gate["event_tidak_hadir"] = [n for n in spec["event"] if n not in masks]
    img.convert("RGB").save(os.path.join(OUT, f"{cid.lower()}-frame-bukti.jpg"), quality=92)
    report[cid] = gate
    if os.path.exists(os.path.join(OUT, "gate-r2-r6-inset.json")):
        try:
            _old = json.load(open(os.path.join(OUT, "gate-r2-r6-inset.json")))
            _old.update(report); report = _old
        except Exception: pass
    print(cid, json.dumps(gate, ensure_ascii=False)[:400])

with open(os.path.join(OUT, "gate-r2-r6-inset.json"), "w") as f:
    json.dump(report, f, ensure_ascii=False, indent=1)
# lembar kontak
for group, specs in (("regional", CANVASES), ("inset", INSETS)):
    cols = 3 if group == "regional" else 4
    rows = math.ceil(len(specs)/cols)
    sheet = Image.new("RGB", (cols*640, rows*360), (240,235,220))
    for i, s in enumerate(specs):
        im = Image.open(os.path.join(OUT, f"{s['id'].lower()}-frame-bukti.jpg")).resize((640,360))
        sheet.paste(im, ((i%cols)*640, (i//cols)*360))
    sheet.save(os.path.join(OUT, f"kontak-{group}.jpg"), quality=90)
print("SELESAI", OUT)
