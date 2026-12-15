#!/usr/bin/env python3
"""Frame pertempuran Gaillard v6 + lembar Seine v7.

Kombinasi acuan Skipper 2026-12-14:
- Font, border font, colouring style mengikuti peta dunia worldwide v4:
  Alegreya/Alegreya Sans, INK (52,40,28) ber-stroke HALO (244,236,216),
  PAPER (238,229,208), LAND_WASH/MOUNT_COL, wash cat air dilembutkan
  (saturasi/alpha turun, pooling tepi), grading kertas sepia.
- Rasa visual mengejar pattern referensi: perkamen, hillshade DEM sebagai
  SATU-SATUNYA bahasa terrain (glyph pohon/gunung DICABUT, vonis Skipper
  2026-12-14: tidak bertumpuk topografi), simbol = set cakram geometrik
  Seine v3 pilihan Skipper (kastel/kota, bintang ibu kota, jangkar
  pelabuhan, kapal, X pertempuran; vignette bangunan v3/v4 ditolak),
  berlabel pita, panji/perisai heraldik wilayah,
  panah pita melengkung lebar warna pihak, legenda kotak kertas serif,
  bingkai garis ganda + kompas.
- Pasukan kotak-kotak kecil warna asal + panji negara/kepala (tetap).
- Hierarki wash (Skipper): semua wilayah latar region+pertempuran
  terwarna/terlabel tapi REDUP (alpha rendah, label kecil pudar) agar
  fokus tetap ke wilayah aktif; wash aktif penuh hanya zona peristiwa.
  Frame pertempuran: batas pihak historis Epte-Seine (Cliopatria kasar
  di skala ini), label tiap kuadran (Normandy / French Vexin /
  Ile-de-France), tidak ada area anonim.
- Data tetap: Cliopatria/regional canvas, DEM terrarium, titik persis.
"""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage

BASE = ".."
IKON = os.path.join(BASE, "ikon-peta-ukiran")
sys.path.insert(0, os.path.join(BASE, "peta/regional"))
sys.path.insert(0, IKON)
import render_peta_regional_uji90 as R
import buat_relief as BR
import palet_peta as PAL  # palet tunggal colouring

# ---- palet worldwide v4 (persis render_peta_dunia_1204_v4.py / regional) ----
PAPER = R.PAPER            # (238,229,208)
LAND_WASH = R.LAND_WASH    # (168,184,128)
MOUNT_COL = R.MOUNT_COL    # (150,132,96)
BORDER = R.BORDER          # (110,92,72)
COAST = R.COAST
INK = R.INK                # (52,40,28)
HALO = R.HALO              # (244,236,216)
WATER = R.WATER_COL
OCEAN_LBL = R.OCEAN_LBL
BLUE = R.FRANCE_BLUE       # (34,74,168)
WINE = R.ANGEVIN_WINE      # (128,26,46)
NORM_WINE = R.NORMANDY_WINE
GOLD = (212, 160, 60)
LEG_STAR = (245, 190, 50)
LEG_BATTLE = (225, 45, 45)
STONE = (226, 208, 172)
STONE_D = (196, 172, 132)
ROOF = (122, 74, 52)
OLIVE_D = (92, 108, 66)

def font(px, kind="serif-bold"):
    if kind in ("serif-bold", "serif", "serif-italic", "sans-bold"):
        return R.font(px, kind)
    return ImageFont.truetype(os.path.join(BASE, "peta/fonts/AlegreyaSans-Medium.ttf"), int(px))

def text_halo(d, xy, s, f, fill=INK, anchor="mm", sw=3):
    """Border font worldwide: isi INK, stroke HALO."""
    d.text(xy, s, font=f, fill=fill + (255,), anchor=anchor,
           stroke_width=sw, stroke_fill=HALO + (240,))

def spaced(d, cx, cy, text, size, spacing, alpha=255):
    f = font(size)
    widths = [d.textlength(c, font=f) for c in text]
    total = sum(widths) + spacing * (len(text) - 1)
    x = cx - total / 2
    for c, wch in zip(text, widths):
        d.text((x, cy), c, font=f, fill=INK + (alpha,), anchor="lm",
               stroke_width=3, stroke_fill=HALO + (min(235, alpha),))
        x += wch + spacing

def paper_grade(arr, seed=1204):
    """Grading kertas worldwide: mottling, serat, sepia 8%, tepi gosong."""
    H, W = arr.shape[:2]
    rng = np.random.default_rng(seed)
    mot = np.zeros((H, W), np.float32)
    for (gw, gh), wt in (((8, 5), .5), ((32, 18), .3), ((128, 72), .2)):
        g = rng.uniform(-1, 1, (gh, gw)).astype(np.float32)
        mot += wt * np.asarray(Image.fromarray(g, "F").resize((W, H), Image.BILINEAR))
    arr = arr * (1 + 0.035 * mot)[..., None]
    fib = np.repeat(rng.normal(0, 1, (H, 1)).astype(np.float32), W, axis=1)
    arr = arr * (1 + 0.010 * fib)[..., None]
    arr = arr + rng.normal(0, 2.6, (H, W, 1)).astype(np.float32)
    lum = arr.mean(axis=2, keepdims=True)
    arr = arr * 0.92 + lum * np.array([1.07, 0.95, 0.76], np.float32) * 0.08
    yy, xx = np.mgrid[0:H, 0:W]
    d_edge = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy))
    ef = 0.14 * np.clip((90 - d_edge) / 90, 0, 1)
    arr = arr * (1 - ef[..., None] * np.array([0.6, 0.8, 1.0], np.float32))
    return np.clip(arr, 0, 255)

def smooth(p, n=14):
    p = [p[0]] + list(p) + [p[-1]]
    out = []
    for i in range(len(p) - 3):
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(tuple(0.5 * ((2 * p[i+1][k]) + (-p[i][k] + p[i+2][k]) * t +
                (2*p[i][k] - 5*p[i+1][k] + 4*p[i+2][k] - p[i+3][k]) * t*t +
                (-p[i][k] + 3*p[i+1][k] - 3*p[i+2][k] + p[i+3][k]) * t**3) for k in (0, 1)))
    out.append(p[-2])
    return out

def river(d, pts, w=10):
    """Sungai lebar bertepi tinta mengikuti lembah (pattern referensi)."""
    sp = smooth(pts)
    d.line(sp, fill=INK + (170,), width=w + 5, joint="curve")
    d.line(sp, fill=WATER + (255,), width=w, joint="curve")
    d.line(sp, fill=(168, 190, 196, 200), width=max(2, w // 3), joint="curve")
    return sp

def dist_to_polyline(px, py, pts):
    best = 1e18
    for (x1, y1), (x2, y2) in zip(pts[:-1], pts[1:]):
        dx, dy = x2 - x1, y2 - y1
        L2 = dx*dx + dy*dy or 1
        t = max(0, min(1, ((px-x1)*dx + (py-y1)*dy) / L2))
        best = min(best, math.hypot(px - (x1 + t*dx), py - (y1 + t*dy)))
    return best

def in_excl(x, y, excl):
    return any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in excl)

def tree_glyph(d, x, y, s, alpha):
    """Klaster pohon ukiran: kanopi arsir + batang, bukan segitiga kartun."""
    col = OLIVE_D + (alpha,)
    ink = (74, 84, 50, alpha)
    d.line([(x, y), (x, y - 6*s)], fill=ink, width=max(1, round(1.6*s)))
    # kanopi arsir: busur bertumpuk tanpa lingkaran penuh
    for dx, dy, r in ((-5, -8, 6), (5, -8, 6), (0, -13, 7), (-2, -10, 5)):
        d.arc([x+(dx-r)*s, y+(dy-r)*s, x+(dx+r)*s, y+(dy+r)*s], 180, 345,
              fill=ink, width=max(1, round(1.5*s)))
        d.arc([x+(dx-r*0.6)*s, y+(dy-r*0.6)*s, x+(dx+r*0.6)*s, y+(dy+r*0.6)*s], 195, 330,
              fill=col, width=max(1, round(1.3*s)))

def hill_glyph(d, x, y, s, alpha):
    """Gunung/bukit berarsir: chevron ganda + hachure lereng."""
    ink = (110, 92, 72, alpha)
    d.line([(x-11*s, y), (x, y-13*s), (x+11*s, y)], fill=ink,
           width=max(1, round(1.8*s)), joint="curve")
    d.line([(x-6*s, y), (x, y-8*s), (x+6*s, y)], fill=ink,
           width=max(1, round(1.3*s)), joint="curve")
    for dx in (-7, -3, 3, 7):
        d.line([(x+dx*s, y-1*s), (x+dx*0.55*s, y-6*s)], fill=ink, width=1)

def terrain_glyphs(img, land_mask, rough, excl, river_pts, spacing=30,
                   seed=7, river_clear=20):
    """Glyph rapat menurut data: kasar/tinggi -> bukit, lain -> pohon.
    rough: array 0..1 seukuran frame. Hillshade di bawah hanya bayangan."""
    d = ImageDraw.Draw(img, "RGBA")
    rng = np.random.default_rng(seed)
    H, W = land_mask.shape
    n = 0
    for gy in range(spacing//2, H - 8, spacing):
        for gx in range(spacing//2, W - 8, spacing):
            x = gx + rng.uniform(-spacing*0.32, spacing*0.32)
            y = gy + rng.uniform(-spacing*0.32, spacing*0.32)
            xi, yi = int(x), int(y)
            if not (0 <= xi < W and 0 <= yi < H) or not land_mask[yi, xi]:
                continue
            if in_excl(x, y, excl):
                continue
            if river_pts and dist_to_polyline(x, y, river_pts) < river_clear:
                continue
            r = float(rough[yi, xi])
            if rng.random() < 0.14:      # napas: tidak 100% penuh
                continue
            if r > 0.76:
                hill_glyph(d, x, y + 6, rng.uniform(0.85, 1.25), int(120 + 70*r))
            else:
                tree_glyph(d, x, y + 7, rng.uniform(0.8, 1.15), int(88 + 45*(1-r)))
            n += 1
    return n

def ribbon_label(d, cx, cy, text, size=24, pad=14):
    """Label pita perkamen: pita berlekuk, teks INK border HALO (worldwide)."""
    f = font(size)
    tw = d.textlength(text, font=f)
    w, h = tw + pad*2, size + 16
    x0, y0, x1, y1 = cx - w/2, cy - h/2, cx + w/2, cy + h/2
    notch = 9
    # ekor pita
    d.polygon([(x0-12, y0+7), (x0+2, y0+7), (x0+2, y1-7), (x0-12, y1-7), (x0-5, cy)],
              fill=STONE_D + (255,), outline=INK + (255,))
    d.polygon([(x1+12, y0+7), (x1-2, y0+7), (x1-2, y1-7), (x1+12, y1-7), (x1+5, cy)],
              fill=STONE_D + (255,), outline=INK + (255,))
    d.rectangle([x0, y0, x1, y1], fill=PAPER + (248,), outline=INK + (255,), width=2)
    d.rectangle([x0+3, y0+3, x1-3, y1-3], outline=BORDER + (200,), width=1)
    d.text((cx, cy), text, font=f, fill=INK + (255,), anchor="mm",
           stroke_width=2, stroke_fill=HALO + (255,))
    return (x0-12, y0, x1+12, y1)

def castle_vignette(d, x, y, s=1.0, roof=ROOF, ring=False):
    """Kastel vignette geometrik-ukiran di titik persis (alas di y)."""
    if ring:
        r = 52*s
        d.ellipse([x-r, y-38*s-r*0.55, x+r, y-38*s+r*0.55],
                  outline=INK + (255,), width=max(3, round(5*s)))
        d.ellipse([x-r, y-38*s-r*0.55, x+r, y-38*s+r*0.55],
                  outline=HALO + (255,), width=max(2, round(2.5*s)))
    d.ellipse([x-40*s, y-7*s, x+40*s, y+8*s], fill=(90, 74, 54, 90))
    # dinding penghubung
    d.rectangle([x-30*s, y-34*s, x+30*s, y], fill=STONE + (255,), outline=INK + (255,), width=max(2, round(2*s)))
    for mx in range(-30, 31, 10):
        d.rectangle([x+mx*s, y-40*s, x+(mx+6)*s, y-34*s], fill=STONE + (255,), outline=INK + (255,), width=1)
    # menara kiri-kanan + atap kerucut
    for dx in (-38, 22):
        d.rectangle([x+dx*s, y-52*s, x+(dx+16)*s, y], fill=STONE + (255,),
                    outline=INK + (255,), width=max(2, round(2*s)))
        d.polygon([(x+(dx-3)*s, y-52*s), (x+(dx+8)*s, y-72*s), (x+(dx+19)*s, y-52*s)],
                  fill=roof + (255,), outline=INK + (255,))
        d.rectangle([x+(dx+6)*s, y-44*s, x+(dx+10)*s, y-34*s], fill=INK + (255,))
    # menara tengah (keep)
    d.rectangle([x-11*s, y-62*s, x+11*s, y], fill=(234, 216, 182, 255),
                outline=INK + (255,), width=max(2, round(2*s)))
    d.polygon([(x-14*s, y-62*s), (x, y-86*s), (x+14*s, y-62*s)],
              fill=roof + (255,), outline=INK + (255,))
    d.rectangle([x-3*s, y-52*s, x+3*s, y-40*s], fill=INK + (255,))
    # gerbang + arsir batu
    d.pieslice([x-8*s, y-20*s, x+8*s, y+4*s], 180, 360, fill=INK + (255,))
    d.rectangle([x-8*s, y-12*s, x+8*s, y], fill=INK + (255,))
    for yy in (-28, -18, -8):
        d.line([(x-28*s, y+yy*s), (x-14*s, y+yy*s)], fill=STONE_D + (255,), width=1)
        d.line([(x+14*s, y+yy*s), (x+28*s, y+yy*s)], fill=STONE_D + (255,), width=1)
    d.ellipse([x-4, y-4, x+4, y+4], fill=INK + (255,), outline=HALO + (255,), width=2)

def city_vignette(d, x, y, s=1.0, roof=ROOF, capital=False):
    """Kota vignette: gugus rumah beratap + menara gereja; ibu kota + bintang emas."""
    d.ellipse([x-36*s, y-6*s, x+36*s, y+7*s], fill=(90, 74, 54, 90))
    houses = [(-34, -20, 20, 20), (-16, -28, 22, 28), (4, -22, 20, 22), (20, -16, 16, 16)]
    for dx, dy, w, h in houses:
        d.rectangle([x+dx*s, y+dy*s, x+(dx+w)*s, y], fill=STONE + (255,),
                    outline=INK + (255,), width=max(1, round(1.8*s)))
        d.polygon([(x+(dx-2)*s, y+dy*s), (x+(dx+w/2)*s, y+(dy-12)*s), (x+(dx+w+2)*s, y+dy*s)],
                  fill=roof + (255,), outline=INK + (255,))
        d.rectangle([x+(dx+w/2-3)*s, y-10*s, x+(dx+w/2+3)*s, y], fill=INK + (255,))
    # menara gereja
    d.rectangle([x-5*s, y-52*s, x+7*s, y], fill=(234, 216, 182, 255),
                outline=INK + (255,), width=max(1, round(1.8*s)))
    d.polygon([(x-8*s, y-52*s), (x+1*s, y-76*s), (x+10*s, y-52*s)],
              fill=(96, 84, 70, 255), outline=INK + (255,))
    d.line([(x+1*s, y-76*s), (x+1*s, y-84*s)], fill=INK + (255,), width=max(2, round(2*s)))
    d.line([(x-4*s, y-80*s), (x+6*s, y-80*s)], fill=INK + (255,), width=max(2, round(2*s)))
    if capital:
        cx, cy = x + 30*s, y - 62*s
        pts = []
        for k in range(10):
            r = (15 if k % 2 == 0 else 6.5) * s
            a = -math.pi/2 + k*math.pi/5
            pts.append((cx + r*math.cos(a), cy + r*math.sin(a)))
        d.polygon(pts, fill=LEG_STAR + (255,), outline=INK + (255,))
    d.ellipse([x-4, y-4, x+4, y+4], fill=INK + (255,), outline=HALO + (255,), width=2)

CREAM = (246, 239, 222)
RED_PIN = (150, 20, 40)

def glyph_disc(d, x, y, kind, s, col):
    """Glyph geometrik krem di cakram (set simbol Seine v3, sistem 2c)."""
    c = CREAM + (255,); w = max(2, round(4*s))
    if kind == "kastel":
        for dx in (-15, 8):
            d.rectangle([x+dx*s, y-10*s, x+(dx+7)*s, y+14*s], fill=c)
            for mx in (0, 4):
                d.rectangle([x+(dx+mx)*s, y-15*s, x+(dx+mx+3)*s, y-10*s], fill=c)
        d.rectangle([x-8*s, y-2*s, x+8*s, y+14*s], fill=c)
        for mx in (-8, -3, 2):
            d.rectangle([x+mx*s, y-7*s, x+(mx+3)*s, y-2*s], fill=c)
        d.rectangle([x-3.5*s, y+4*s, x+3.5*s, y+14*s], fill=col + (255,))
    elif kind == "katedral":
        for dx in (-13, 5):
            d.rectangle([x+dx*s, y-8*s, x+(dx+8)*s, y+14*s], outline=c, width=w)
            d.polygon([(x+(dx-2)*s, y-8*s), (x+(dx+4)*s, y-17*s), (x+(dx+10)*s, y-8*s)], fill=c)
        d.rectangle([x-5*s, y+2*s, x+5*s, y+14*s], outline=c, width=w)
        d.polygon([(x-6*s, y+2*s), (x, y-14*s), (x+6*s, y+2*s)], fill=c)
        d.line([x, y-14*s, x, y-19*s], fill=c, width=w)
    elif kind == "jangkar":
        d.ellipse([x-5*s, y-16*s, x+5*s, y-6*s], outline=c, width=w)
        d.line([x, y-6*s, x, y+14*s], fill=c, width=w)
        d.line([x-11*s, y-1*s, x+11*s, y-1*s], fill=c, width=w)
        d.arc([x-14*s, y-3*s, x+14*s, y+18*s], 20, 160, fill=c, width=w)
        d.polygon([(x-14*s, y+5*s), (x-6*s, y+5*s), (x-13*s, y+13*s)], fill=c)
        d.polygon([(x+14*s, y+5*s), (x+6*s, y+5*s), (x+13*s, y+13*s)], fill=c)
    elif kind == "bintang":
        pts = []
        for k in range(10):
            r = (15 if k % 2 == 0 else 6.5) * s
            a = -math.pi/2 + k*math.pi/5
            pts.append((x + r*math.cos(a), y + r*math.sin(a)))
        d.polygon(pts, fill=LEG_STAR + (255,), outline=(60, 40, 20, 255))
    elif kind == "kapal":
        d.polygon([(x-3*s, y-16*s), (x-3*s, y+6*s), (x+13*s, y+6*s)], fill=c)
        d.polygon([(x-6*s, y-10*s), (x-6*s, y+6*s), (x-16*s, y+6*s)], fill=c)
        d.polygon([(x-17*s, y+9*s), (x+17*s, y+9*s), (x+11*s, y+16*s), (x-11*s, y+16*s)], fill=c)
    else:  # menara kota
        d.rectangle([x-9*s, y-8*s, x+9*s, y+14*s], fill=c)
        for mx in (-9, -3, 3):
            d.rectangle([x+mx*s, y-14*s, x+(mx+4)*s, y-8*s], fill=c)
        d.rectangle([x-3*s, y+4*s, x+3*s, y+14*s], fill=col + (255,))

def city_disc(d, x, y, col, kind, scale=1.0, ring=False):
    """Cakram geometrik Seine v3: halo + isi warna pihak + glyph krem."""
    if ring:
        r = 36 * scale
        d.ellipse([x-r, y-r, x+r, y+r], outline=INK + (255,), width=7)
        d.ellipse([x-r, y-r, x+r, y+r], outline=(250, 244, 224, 255), width=4)
    rr = 22 * scale
    d.ellipse([x-rr-2, y-rr-2, x+rr+2, y+rr+2], fill=HALO + (255,))
    d.ellipse([x-rr, y-rr, x+rr, y+rr], fill=col + (255,), outline=INK + (255,), width=3)
    glyph_disc(d, x, y, kind, scale, col)

def shield(d, cx, cy, w, h, color, emblem):
    """Perisai heraldik wilayah (panji pihak)."""
    x0, y0, x1, y1 = cx-w/2, cy-h/2, cx+w/2, cy+h/2
    pts = [(x0, y0), (x1, y0), (x1, y0+h*0.55), (cx, y1), (x0, y0+h*0.55)]
    d.polygon(pts, fill=color + (255,), outline=INK + (255,))
    d.line(pts + [pts[0]], fill=GOLD + (255,), width=3)
    d.line([(x0+5, y0+5), (x1-5, y0+5), (x1-5, y0+h*0.52), (cx, y1-6), (x0+5, y0+h*0.52), (x0+5, y0+5)],
           fill=HALO + (220,), width=2)
    fx, fy, s = cx, cy - h*0.08, w/56
    if emblem == "lili":
        for dx, sc in ((0, 1.0), (-17, 0.72), (17, 0.72)):
            px = fx + dx*s
            d.polygon([(px, fy-15*s*sc), (px+5*s*sc, fy-1*s), (px+2.5*s*sc, fy+9*s*sc),
                       (px-2.5*s*sc, fy+9*s*sc), (px-5*s*sc, fy-1*s)], fill=(232, 190, 90, 255))
        d.rectangle([fx-13*s, fy+11*s, fx+13*s, fy+15*s], fill=(232, 190, 90, 255))
    else:  # tiga macan/leopard emas
        for dy in (-13, 0, 13):
            d.ellipse([fx-15*s, fy+(dy-4)*s, fx+7*s, fy+(dy+4)*s], fill=(232, 190, 90, 255))
            d.ellipse([fx+6*s, fy+(dy-5)*s, fx+16*s, fy+(dy+3)*s], fill=(232, 190, 90, 255))
            d.polygon([(fx-15*s, fy+dy*s), (fx-20*s, fy+(dy-7)*s), (fx-12*s, fy+(dy-3)*s)],
                      fill=(232, 190, 90, 255))

def troop_squares(d, cx, cy, ang_deg, color, emblem, cols=4, rows=3, sq=13, gap=4, flag=True):
    a = math.radians(ang_deg)
    ux, uy = math.cos(a), math.sin(a)
    vx, vy = -uy, ux
    depth = cols*sq + (cols-1)*gap
    width = rows*sq + (rows-1)*gap
    for i in range(cols):
        for j in range(rows):
            du = -depth/2 + i*(sq+gap) + sq/2
            dv = -width/2 + j*(sq+gap) + sq/2
            px, py = cx+ux*du+vx*dv, cy+uy*du+vy*dv
            pts = [(px+ux*dx+vx*dy, py+uy*dx+vy*dy)
                   for dx, dy in ((-sq/2,-sq/2),(sq/2,-sq/2),(sq/2,sq/2),(-sq/2,sq/2))]
            d.polygon(pts, fill=color + (255,), outline=INK + (255,))
    f0 = (cx+ux*(depth/2+3)+vx*(-width/2), cy+uy*(depth/2+3)+vy*(-width/2))
    f1 = (cx+ux*(depth/2+3)+vx*(width/2), cy+uy*(depth/2+3)+vy*(width/2))
    d.line([f0, f1], fill=HALO + (255,), width=4)
    if flag:
        d.line([(cx, cy), (cx, cy-48)], fill=INK + (255,), width=3)
        d.polygon([(cx, cy-48), (cx+46, cy-42), (cx+46, cy-21), (cx, cy-25)],
                  fill=color + (255,), outline=INK + (255,))
        fx, fy = cx+23, cy-34
        if emblem == "lili":
            d.polygon([(fx, fy-11), (fx+4, fy-1), (fx+2, fy+7), (fx-2, fy+7), (fx-4, fy-1)],
                      fill=(232, 190, 90, 255))
            d.polygon([(fx-11, fy-5), (fx-4, fy+1), (fx-6, fy+7), (fx-10, fy+4)], fill=(232, 190, 90, 255))
            d.polygon([(fx+11, fy-5), (fx+4, fy+1), (fx+6, fy+7), (fx+10, fy+4)], fill=(232, 190, 90, 255))
            d.rectangle([fx-7, fy+8, fx+7, fy+11], fill=(232, 190, 90, 255))
        else:
            for dy in (-7, 0, 7):
                d.ellipse([fx-10, fy+dy-3, fx+6, fy+dy+3], fill=(232, 190, 90, 255))
                d.ellipse([fx+5, fy+dy-4, fx+12, fy+dy+2], fill=(232, 190, 90, 255))

def wide_arrow(d, p0, p1, p2, w0=4, w1=9, col=BLUE):
    """Panah arah ukuran panah laut Dandolo (vonis Skipper 2026-12-14):
    pita taper 4->9 px @1280, kepala 26x18, halo+tepi tinta+inti warna pihak.
    Menggantikan panah pita lebar 30-50 px yang terlalu besar."""
    pts = [((1-t)**2*p0[0] + 2*(1-t)*t*p1[0] + t*t*p2[0],
            (1-t)**2*p0[1] + 2*(1-t)*t*p1[1] + t*t*p2[1])
           for t in np.linspace(0, 1, 70)]
    def poly(wa, wb):
        left, right = [], []
        for i, (x, y) in enumerate(pts):
            j, k = min(i+1, 69), max(i-1, 0)
            dx, dy = pts[j][0]-pts[k][0], pts[j][1]-pts[k][1]
            L = math.hypot(dx, dy) or 1
            w = (wa + (wb-wa)*i/69) / 2
            left.append((x-dy/L*w, y+dx/L*w)); right.append((x+dy/L*w, y-dx/L*w))
        return left + right[::-1]
    d.polygon(poly(16, 16), fill=HALO + (110,))          # halo laut Dandolo
    d.polygon(poly(11, 13), fill=INK + (235,))           # tepi tinta
    d.polygon(poly(4, 9), fill=col + (255,))             # inti taper 4->9
    (x, y), (px, py) = pts[-1], pts[-7]
    dx, dy = x-px, y-py; L = math.hypot(dx, dy) or 1; ux, uy = dx/L, dy/L
    # kepala 26 panjang x 18 lebar, sama panah laut Dandolo
    d.polygon([(x+ux*26, y+uy*26), (x-uy*9, y+ux*9), (x+uy*9, y-ux*9)],
              fill=col + (255,), outline=INK + (255,))
    return pts

def arrow_path(d, ctrl, col=BLUE, offset=0):
    """Panah multi-titik koridor sungai: ctrl sudah ditrim persis
    (pangkal tepi cakram Paris, ujung kepala tepi cincin Gaillard).
    offset = geser tegak lurus jalur (px, + = sisi kanan arah jalan)
    supaya pita tidak menutup sungai. Ukuran tetap Dandolo 4->9/26x18."""
    pts = smooth(ctrl, n=24)
    if offset:
        off=[]
        for i,(x,y) in enumerate(pts):
            j,k=min(i+1,len(pts)-1),max(i-1,0)
            dx,dy=pts[j][0]-pts[k][0],pts[j][1]-pts[k][1]
            L=math.hypot(dx,dy) or 1
            off.append((x-dy/L*offset, y+dx/L*offset))
        pts=off
    # kepala: titik akhir jalur = pangkal kepala; ujung = +26 searah tangen.
    # ctrl[-1] dipilih 26px sebelum tepi cincin, jadi ujung tepat di cincin.
    def poly(wa,wb):
        left,right=[],[]
        n=len(pts)
        for i,(x,y) in enumerate(pts):
            j,k=min(i+1,n-1),max(i-1,0)
            dx,dy=pts[j][0]-pts[k][0],pts[j][1]-pts[k][1]
            L=math.hypot(dx,dy) or 1
            w=(wa+(wb-wa)*i/(n-1))/2
            left.append((x-dy/L*w,y+dx/L*w)); right.append((x+dy/L*w,y-dx/L*w))
        return left+right[::-1]
    d.polygon(poly(16,16), fill=HALO+(110,))
    d.polygon(poly(11,13), fill=INK+(235,))
    d.polygon(poly(4,9), fill=col+(255,))
    (x,y),(qx,qy)=pts[-1],pts[-8]
    dx,dy=x-qx,y-qy; L=math.hypot(dx,dy) or 1; ux,uy=dx/L,dy/L
    d.polygon([(x+ux*26,y+uy*26),(x-uy*9,y+ux*9),(x+uy*9,y-ux*9)],
              fill=col+(255,), outline=INK+(255,))
    print("arrow_path pangkal",pts[0],"pangkal-kepala",pts[-1],
          "ujung",(x+ux*26,y+uy*26))
    return pts

def trim_toward(center, toward, dist):
    dx,dy=toward[0]-center[0],toward[1]-center[1]
    L=math.hypot(dx,dy) or 1
    return (center[0]+dx/L*dist, center[1]+dy/L*dist)

def legend_paper(d, x, y):
    """Legenda kotak kertas serif berbingkai tinta (referensi), font worldwide."""
    rows = ["Capital", "Castle / City", "Battle", "French vassal", "Disputed", "Empire"]
    rh, w = 34, 196
    h = rh*len(rows) + 40
    d.rectangle([x, y, x+w, y+h], fill=PAPER + (246,), outline=INK + (255,), width=2)
    d.rectangle([x+4, y+4, x+w-4, y+h-4], outline=BORDER + (255,), width=1)
    text_halo(d, (x+w/2, y+20), "Legend", font(21), sw=2)
    d.line([(x+14, y+34), (x+w-14, y+34)], fill=BORDER + (255,), width=1)
    for i, name in enumerate(rows):
        cy = y + 40 + rh*i + rh/2
        cx = x + 30
        if name == "Capital":
            pts = []
            for k in range(10):
                r = 12 if k % 2 == 0 else 5
                a = -math.pi/2 + k*math.pi/5
                pts.append((cx+r*math.cos(a), cy+r*math.sin(a)))
            d.polygon(pts, fill=LEG_STAR + (255,), outline=INK + (255,))
        elif name.startswith("Castle"):
            d.ellipse([cx-13, cy-13, cx+13, cy+13], fill=RED_PIN + (255,),
                      outline=INK + (255,), width=2)
            glyph_disc(d, cx, cy, "kastel", 0.52, RED_PIN)
        elif name in ("French vassal", "Disputed", "Empire"):
            _c = BLUE if name == "French vassal" else (WINE if name == "Disputed" else (120, 110, 95))
            d.rectangle([cx-14, cy-10, cx+14, cy+10], fill=_c + (52,),
                        outline=BORDER + (255,), width=1)
            for k in range(4):
                d.line([cx-12+k*8, cy+9, cx-4+k*8, cy-9], fill=_c + (150,), width=2)
            d.rectangle([cx-14, cy-10, cx+14, cy+10], outline=BORDER + (255,), width=1)
        else:
            for s in (-1, 1):
                d.line([cx-10, cy-10*s, cx+10, cy+10*s], fill=LEG_BATTLE + (255,), width=5)
        d.text((x+58, cy), name, font=font(18, "sans-medium"), fill=INK + (255,),
               anchor="lm", stroke_width=2, stroke_fill=HALO + (255,))
    return (x, y, x+w, y+h)

def date_cartouche(d, W, date_text, family, strip_col):
    """Plakat tanggal perkamen; font+border font persis worldwide/2c."""
    x1, y0 = W - 22, 20
    f = font(40)
    fw = max(d.textlength(date_text, font=f),
             d.textlength(family, font=font(17, "sans-bold"))) + 36
    x0, y1 = x1 - fw, y0 + 92
    d.rectangle([x0, y0, x1, y1], fill=PAPER + (242,), outline=INK + (255,), width=2)
    d.rectangle([x0+4, y0+4, x1-4, y1-4], outline=BORDER + (255,), width=1)
    text_halo(d, (x1-18, y0+8), date_text, f, anchor="ra", sw=2)
    text_halo(d, (x1-18, y0+58), family, font(17, "sans-bold"), anchor="ra", sw=2)
    d.rectangle([x0+14, y1-12, x1-14, y1-8], fill=strip_col + (255,))
    return (x0, y0, x1, y1)

def scale_bar(d, x, y, px, km):
    d.rectangle([x-10, y-34, x+px+44, y+20], fill=PAPER + (220,), outline=BORDER + (200,), width=1)
    d.rectangle([x, y, x+px/2, y+10], fill=INK + (235,))
    d.rectangle([x+px/2, y, x+px, y+10], fill=HALO + (235,), outline=INK + (235,), width=2)
    d.rectangle([x, y, x+px, y+10], outline=INK + (235,), width=2)
    for lab, xx in (("0", x), (str(km//2), x+px/2), (f"{km} km", x+px)):
        text_halo(d, (xx, y-8), lab, font(19, "sans-bold"), anchor="ms", sw=3)

def frame_border(d, W, H):
    d.rectangle([9, 9, W-10, H-10], outline=INK + (235,), width=3)
    d.rectangle([17, 17, W-18, H-18], outline=BORDER + (220,), width=1)
    for cx, cy in ((9, 9), (W-10, 9), (9, H-10), (W-10, H-10)):
        d.ellipse([cx-5, cy-5, cx+5, cy+5], fill=GOLD + (255,), outline=INK + (255,))

def compass(d, cx, cy, r=34):
    d.ellipse([cx-r, cy-r, cx+r, cy+r], fill=PAPER + (200,), outline=BORDER + (255,), width=2)
    for k in range(8):
        t = math.radians(k*45)
        rr = r-4 if k % 2 == 0 else r*0.55
        w = 7 if k % 2 == 0 else 4
        tip = (cx + rr*math.sin(t), cy - rr*math.cos(t))
        lft = (cx + w*math.sin(t-math.pi/2), cy - w*math.cos(t-math.pi/2))
        rgt = (cx + w*math.sin(t+math.pi/2), cy - w*math.cos(t+math.pi/2))
        d.polygon([(cx, cy), lft, tip], fill=INK + (235,))
        d.polygon([(cx, cy), rgt, tip], fill=HALO + (235,), outline=INK + (235,))
    text_halo(d, (cx, cy-r-8), "N", font(20), anchor="ms", sw=2)

# ================= 1. Lembar Seine v4 (frame 470 km) =================
fr = R.Frame(0.55, 49.35, 1100)
base = Image.open(os.path.join(BASE, "peta/regional/seine-kanvas1100km-merah-2c.png")).convert("RGBA")
cx, cy = fr.p1(0.95, 49.32)
cw = int(3840*470/1100); ch = int(cw*9/16)
box = (int(cx-cw/2), int(cy-ch/2), int(cx+cw/2), int(cy+ch/2))
img = base.crop(box).resize((1280, 720), Image.LANCZOS).convert("RGB")
scale = 1280/cw
def xy(lon, lat):
    x, y = fr.p1(lon, lat)
    return (x-box[0])*scale, (y-box[1])*scale

relief = Image.open(os.path.join(IKON, "relief-seine-1280.png")).convert("RGB")
mask = Image.open(os.path.join(IKON, "relief-seine-mask-darat.png")).convert("L")
land = np.asarray(mask) > 100
# colouring worldwide: wash dilembutkan ke perkamen, saturasi turun,
# hillshade hanya bayangan tipis (RELIEF_AMP v4 = 0.08, di sini x0.5)
arr = PAL.grade_wash(np.asarray(img, float), land, grade=False)
m = land[..., None].astype(float)
lum = np.asarray(relief.convert("L"), float)/255.0
factor = 1.0 + (lum-0.72)*0.66                   # hillshade = bahasa terrain tunggal
arr = arr*(1-m) + np.clip(arr*factor[..., None], 0, 255)*m
arr = PAL.paper_grade(arr)
img = Image.fromarray(arr.astype(np.uint8)).convert("RGBA")

# kekasaran untuk glyph: gradien relief
gy_, gx_ = np.gradient(lum)
rough = np.clip(np.sqrt(gx_**2 + gy_**2)*14, 0, 1)
rough = ndimage.gaussian_filter(rough, 2)

# tinta lereng dari gradien relief: topografi terbaca tanpa glyph pohon/gunung
arr2 = np.asarray(img.convert('RGB'), float)
ink_s = (np.clip(rough, 0, 1)**1.2 * 0.16 * land)[..., None]
arr2 = arr2*(1-ink_s) + np.array([122, 96, 62], float)*ink_s
img = Image.fromarray(np.clip(arr2, 0, 255).astype(np.uint8)).convert("RGBA")

gx, gy = xy(1.417, 49.238)
rx, ry = xy(1.099, 49.443)
px_, py_ = xy(2.352, 48.857)
cx2, cy2 = xy(-0.370, 49.182)
hx, hy = xy(0.198, 49.509)
seine = [(0.05,49.44),(0.28,49.47),(0.48,49.42),(0.66,49.46),(0.86,49.40),
         (1.10,49.44),(1.25,49.33),(1.42,49.24),(1.55,49.20),(1.75,49.08),
         (1.95,48.98),(2.15,48.92),(2.35,48.86),(2.55,48.80)]
seine_px = smooth([xy(a, b) for a, b in seine])
excl = [(0, 560, 250, 720), (980, 0, 1280, 150), (900, 620, 1280, 720),
        (gx-90, gy-150, gx+300, gy+70), (rx-120, ry-110, rx+90, ry+50),
        (px_-80, py_-110, px_+170, py_+60), (cx2-90, cy2-100, cx2+90, cy2+80),
        (hx-70, hy-90, hx+70, hy+40), (120, 300, 560, 380), (880, 520, 1180, 600),
        (700, 380, 960, 620), (60, 40, 360, 170)]
n_glyph = 0  # glyph pohon/gunung dicabut (vonis Skipper)
d = ImageDraw.Draw(img, "RGBA")

SUB = ["County of Blôis", "County of Boulogne", "County of Champagne",
       "County of Flanders", "County of Nevers", "County of Vermandois"]
for name in SUB:
    for poly in R.CLIO.get(("__all1204__", name), []):
        pts = [xy(float(a), float(b)) for a, b in poly[0]]
        if len(pts) > 2:
            d.line(pts + [pts[0]], fill=BORDER + (150,), width=2, joint="curve")

# Champagne 1203-1204: VASAL liege mahkota Prancis (Blanche of Navarre
# regent untuk Theobald IV bayi, homage ke Philip II 1201), BUKAN domain
# inti raja -> wash biru REDUP + arsir diagonal, bukan biru solid.
# Sumber: riset-champagne-1203-1204.md (Epistolae, Britannica 1911, Omniamap).
_ch = Image.new("RGBA", (1280, 720), (0, 0, 0, 0))
_chm = Image.new("L", (1280, 720), 0)
for poly in R.CLIO.get(("__all1204__", "County of Champagne"), []):
    _pts = [xy(float(a), float(b)) for a, b in poly[0]]
    ImageDraw.Draw(_chm).polygon(_pts, fill=255)
_chm = np.asarray(_chm) > 0
_chm &= land
_cha = np.zeros((720, 1280, 4), np.uint8)
_cha[_chm] = BLUE + (52,)
_yy, _xx = np.mgrid[0:720, 0:1280]
_hatch = _chm & (((_xx + _yy) % 16) < 3)
_cha[_hatch] = BLUE + (125,)
img.alpha_composite(Image.fromarray(_cha, "RGBA"))
d = ImageDraw.Draw(img, "RGBA")
for poly in R.CLIO.get(("__all1204__", "County of Champagne"), []):
    _pts = [xy(float(a), float(b)) for a, b in poly[0]]
    if len(_pts) > 2:
        d.line(_pts + [_pts[0]], fill=(58, 84, 140, 210), width=2, joint="curve")
print("champagne vasal px", int(_chm.sum()), "hatch px", int(_hatch.sum()))

# === SEMUA wilayah terwarna/terarsir (Skipper 2026-12-14) ===
# Status: Vermandois/Flanders/Blois/Champagne = vasal Prancis (arsir biru);
# Brittany sengketa (Alix/Guy of Thouars diakui Philip, Eleanor ditahan
# John) arsir wine; HRE netral abu-cokelat; Maine-Anjou Angevin latar
# diredupkan; Normandy/France inti event tetap bold.
def _mask_clio(name):
    _m = Image.new("L", (1280, 720), 0)
    for _poly in R.CLIO.get(("__all1204__", name), []):
        _pts = [xy(float(a), float(b)) for a, b in _poly[0]]
        if len(_pts) > 2:
            ImageDraw.Draw(_m).polygon(_pts, fill=255)
    return (np.asarray(_m) > 0) & land
def _overlay(mask, col, alpha, hatch_alpha=0, diag=1, step=16):
    _a = np.zeros((720, 1280, 4), np.uint8)
    _a[mask] = col + (alpha,)
    if hatch_alpha:
        _h = mask & (((_xx + diag*_yy) % step) < 3)
        _a[_h] = col + (hatch_alpha,)
        print("overlay", col, int(mask.sum()), "hatch", int(_h.sum()))
    else:
        print("overlay", col, int(mask.sum()))
    img.alpha_composite(Image.fromarray(_a, "RGBA"))
for _n in ("County of Vermandois", "County of Flanders", "County of Blôis"):
    _overlay(_mask_clio(_n), BLUE, 46, 115, diag=-1)
_overlay(_mask_clio("Holy Roman Empire"), (120, 110, 95), 72, 90, diag=1, step=20)
_ang = _mask_clio("Angevin Empire")
_bri = Image.new("L", (1280, 720), 0)
ImageDraw.Draw(_bri).polygon([xy(a, b) for a, b in
    [(-2.3,48.68),(-1.55,48.68),(-1.30,48.52),(-1.15,48.25),(-1.45,48.10),(-2.3,48.10)]], fill=255)
_bri = (np.asarray(_bri) > 0) & land
_maine = _ang & (_yy > 565) & ~_bri
_overlay(_maine, PAPER, 58)  # latar Angevin redup, event Normandy bold
_overlay(_bri, WINE, 34, 150, diag=1)
d = ImageDraw.Draw(img, "RGBA")
for _n, _c in (("County of Vermandois",(58,84,140,190)), ("County of Flanders",(58,84,140,190)),
               ("County of Blôis",(58,84,140,190)), ("Holy Roman Empire",(90,82,68,190))):
    for _poly in R.CLIO.get(("__all1204__", _n), []):
        _pts = [xy(float(a), float(b)) for a, b in _poly[0]]
        if len(_pts) > 2:
            d.line(_pts + [_pts[0]], fill=_c, width=2, joint="curve")

river(d, [xy(a, b) for a, b in seine], 10)
spaced(d, 330, 338, "NORMANDY", 34, 10)
spaced(d, 1045, 566, "FRANCE", 34, 10)
# wilayah latar redup: terlabel kecil pudar, wash-nya sudah dim dari kanvas
spaced(d, 985, 42, "FLANDERS", 18, 4, alpha=170)
spaced(d, 955, 215, "VERMANDOIS", 19, 4, alpha=170)
spaced(d, 665, 648, "BLOIS", 18, 4, alpha=170)
spaced(d, 1218, 150, "EMPIRE", 15, 3, alpha=160)
spaced(d, 1140, 508, "CHAMPAGNE", 20, 4, alpha=205)
spaced(d, 545, 678, "MAINE - ANJOU", 19, 4, alpha=150)
text_halo(d, (300, 118), "English Channel", font(24, "serif-italic"), fill=OCEAN_LBL, sw=3)
compass(d, 86, 92, 32)
shield(d, 268, 478, 58, 72, NORM_WINE, "macan")
shield(d, 852, 598, 52, 64, BLUE, "lili")  # di domain inti, bukan Champagne

# Panah Paris->Gaillard: pangkal tepat tepi cakram Paris (r~22),
# jalur koridor Seine (titik sungai Paris..Gaillard, offset 13px sisi
# tenggara sungai), ujung kepala tepat tepi cincin Gaillard (r36).
_corr = [xy(a, b) for a, b in [(2.352,48.857),(2.15,48.92),(1.95,48.98),
                               (1.75,49.08),(1.55,49.20),(1.417,49.238)]]
_corr[0] = trim_toward((px_, py_), _corr[1], 24)
_corr[-1] = trim_toward((gx, gy), _corr[-2], 36+26)
arrow_path(d, _corr, col=BLUE, offset=13)
city_disc(d, gx, gy, RED_PIN, "kastel", scale=1.0, ring=True)
for sg in (-1, 1):
    d.line([gx+30, gy+22-9*sg, gx+48, gy+22+9*sg], fill=LEG_BATTLE + (255,), width=5)
ribbon_label(d, gx+168, gy-78, "Château Gaillard", size=25)

city_disc(d, rx, ry, RED_PIN, "katedral", scale=0.8)
ribbon_label(d, rx, ry-46, "Rouen", size=22)
city_disc(d, px_, py_, BLUE, "bintang", scale=0.9)
ribbon_label(d, px_+92, py_-30, "Paris", size=22)
city_disc(d, cx2, cy2, RED_PIN, "menara", scale=0.8)
ribbon_label(d, cx2, cy2+42, "Caen", size=22)
city_disc(d, hx, hy, RED_PIN, "jangkar", scale=0.7)
# kapal cog kecil di Selat
sx, sy = xy(-0.55, 49.85)
city_disc(d, sx, sy, BLUE, "kapal", scale=0.9)

date_cartouche(d, 1280, "Mar 1204", "England–France", BLUE)
legend_paper(d, 26, 720-26-244)
scale_bar(d, 950, 672, 100/470*1280, 100)
frame_border(d, 1280, 720)
img.convert("RGB").save(os.path.join(IKON, "lembar-seine-v13-semua-wilayah.jpg"), quality=92)
print("lembar-seine-v13-semua-wilayah.jpg glyph", n_glyph)

# ================= 2. Frame pertempuran Gaillard v3 (80 km) =================
W, H = 2560, 1440
CLON, CLAT, WIDTH_KM = 1.417, 49.238, 80.0
LON_SPAN = WIDTH_KM/(111.32*math.cos(math.radians(CLAT)))
LAT_SPAN = (WIDTH_KM*9/16)/110.57
LONS = CLON + (np.arange(W)+.5)/W*LON_SPAN - LON_SPAN/2
LATS = CLAT + LAT_SPAN/2 - (np.arange(H)+.5)/H*LAT_SPAN
def xy2(lon, lat):
    return ((lon-(CLON-LON_SPAN/2))/LON_SPAN*W, ((CLAT+LAT_SPAN/2)-lat)/LAT_SPAN*H)

mos, tx0, ty0, info = BR.load_mosaic()
lon_g, lat_g = np.meshgrid(LONS, LATS)
n = 256*2**BR.Z
pxg = (lon_g+180)/360*n - tx0*256 - .5
r = np.radians(lat_g)
pyg = (1-np.log(np.tan(r)+1/np.cos(r))/np.pi)/2*n - ty0*256 - .5
elev = ndimage.map_coordinates(mos, [pyg, pxg], order=1, mode="nearest")
dx_m = WIDTH_KM*1000/W
dem = ndimage.gaussian_filter(np.clip(elev, 0, None), 1.0)
shade = BR.hillshade(dem, dx_m, 3.5, multi=0.25)
gyy, gxx = np.gradient(dem, dx_m, dx_m)
slope = np.sqrt(gxx**2 + gyy**2)
# colouring worldwide: perkamen dasar, darat LAND_WASH, tinggi MOUNT_COL,
# bayangan relief tipis (amp v4), wash pihak cat air lembut <=45%
elev_n = np.clip((np.clip(elev, 0, None)-20)/220, 0, 1)
arr = np.empty((H, W, 3), np.float32)
base_col = (np.asarray(PAPER, float)*0.45 + np.asarray(LAND_WASH, float)*0.55)
arr[:] = base_col
k = (0.55*elev_n)[..., None]
arr = arr*(1-k) + np.asarray(MOUNT_COL, float)*k
factor = np.clip(1 + 0.55*(shade/math.sin(math.radians(45))-1), 0.68, 1.22)
arr = arr*factor[:, :, None]
ink_slope = (np.clip((slope-.04)/.22, 0, 1)**.8*.28).astype(np.float32)
arr = arr*(1-ink_slope[:, :, None]) + np.array([122, 96, 62], float)*ink_slope[:, :, None]
# Wash pihak: batas historis Epte-Seine (Cliopatria 1204 di skala 80 km
# bertangga kotak dan menaruh Vexin Prancis di sisi Angevin; riset
# Evreux/Vexin: Vexin Prancis + Evreux milik Philip sejak 1193/1200).
# Timur Epte / timur-tenggara Seine = Prancis; barat = Normandy (John).
_border = [(1.66, 49.442), (1.966, 49.442), (1.966, 49.034), (1.63, 49.034),
           (1.52, 49.07), (1.47, 49.13), (1.45, 49.20), (1.47, 49.26),
           (1.58, 49.32), (1.63, 49.38)]
_m = Image.new("L", (W, H), 0)
ImageDraw.Draw(_m).polygon([xy2(a, b) for a, b in _border], fill=255)
fr_soft = ndimage.gaussian_filter(np.asarray(_m, float)/255.0, 5)
fr_mask = fr_soft > 0.5
# Hierarki wash: latar redup alpha 0.16 di semua wilayah; zona aktif
# (elips berbulu di sekitar Gaillard) penuh, maks 0.38.
yy, xx = np.mgrid[0:H, 0:W]
gx0, gy0 = xy2(1.417, 49.238)
ell = ((xx-gx0)/1150.0)**2 + ((yy-gy0)/700.0)**2
active = np.clip(1.15-ell, 0, 1) ** 1.5
alpha = 0.16 + 0.22*active
wash = (np.asarray(NORM_WINE, float)*(1-fr_soft[:, :, None])
        + np.asarray(BLUE, float)*fr_soft[:, :, None])
arr = arr*(1-alpha[:, :, None]) + wash*alpha[:, :, None]
# garis batas pihak tinta tipis mengikuti Epte-Seine
edge = np.clip(np.abs(np.gradient(fr_soft, axis=1)) +
               np.abs(np.gradient(fr_soft, axis=0)), 0, 1)
edge = ndimage.gaussian_filter(edge, 1.0)
arr = arr*(1-0.5*edge[:, :, None]) + np.asarray(INK, float)*(0.5*edge[:, :, None])
arr = paper_grade(arr, seed=1205)
img2 = Image.fromarray(arr.astype(np.uint8)).convert("RGBA").resize((1280, 720), Image.LANCZOS)
def XY(lon, lat):
    x, y = xy2(lon, lat); return x/2, y/2

gx, gy = XY(1.417, 49.238)
ax, ay = XY(1.402, 49.247)
seine2 = [(1.66,49.03),(1.52,49.07),(1.47,49.13),(1.43,49.20),(1.40,49.25),
          (1.33,49.28),(1.20,49.30),(1.10,49.37),(1.04,49.44)]
seine2_px = smooth([XY(a, b) for a, b in seine2])
rough2 = np.clip(slope*3.2 + elev_n*0.45, 0, 1)
rough2 = np.asarray(Image.fromarray((rough2*255).astype(np.uint8)).resize((1280, 720), Image.BILINEAR), float)/255
land2 = np.ones((720, 1280), bool)
excl2 = [(0, 560, 250, 720), (980, 0, 1280, 150), (980, 620, 1280, 720),
         (gx-110, gy-170, gx+330, gy+80), (ax-230, ay-90, ax+40, ay+60),
         (gx+90, gy+40, gx+430, gy+330), (gx-360, gy-130, gx-110, gy+220),
         (40, 40, 240, 190)]
n_glyph2 = 0  # glyph pohon/gunung dicabut (vonis Skipper)
d = ImageDraw.Draw(img2, "RGBA")
river(d, [XY(a, b) for a, b in seine2], 14)
text_halo(d, (238, 142), "Seine", font(24, "serif-italic"), fill=OCEAN_LBL, sw=3)
compass(d, 86, 92, 32)
shield(d, 150, 300, 54, 68, NORM_WINE, "macan")
shield(d, 1136, 300, 54, 68, BLUE, "lili")
spaced(d, 398, 632, "NORMANDY", 27, 8)
spaced(d, 282, 218, "NORMANDY", 22, 7, alpha=165)
spaced(d, 1010, 180, "FRENCH VEXIN", 24, 6, alpha=190)
spaced(d, 1092, 562, "ILE-DE-FRANCE", 20, 4, alpha=190)

# Panah masuk dari tenggara (arah Paris, di luar frame) mengikuti
# koridor Seine offset timur sungai, ujung tepat tepi cincin (r45).
_corr2 = [XY(a, b) for a, b in [(1.68,48.99),(1.60,49.05),(1.55,49.11),
                                (1.51,49.17),(1.48,49.20),(1.417,49.238)]]
_corr2[-1] = trim_toward((gx, gy), _corr2[-2], 45+26)
arrow_path(d, _corr2, col=BLUE, offset=0)
for (bx, by) in [(gx+205, gy+150), (gx+268, gy+205), (gx+160, gy+218)]:
    troop_squares(d, bx, by, -140, BLUE, "lili", cols=4, rows=3, sq=13, gap=4)
for (bx, by) in [(gx-262, gy+6), (gx-218, gy+118)]:
    troop_squares(d, bx, by, 8, WINE, "macan", cols=4, rows=3, sq=13, gap=4)

city_disc(d, gx, gy, RED_PIN, "kastel", scale=1.25, ring=True)
shield(d, gx, gy-92, 40, 50, NORM_WINE, "macan")
for sg in (-1, 1):
    d.line([gx+38, gy+30-10*sg, gx+58, gy+30+10*sg], fill=LEG_BATTLE + (255,), width=5)
ribbon_label(d, gx+205, gy-92, "Château Gaillard", size=26)
d.line([(gx+42, gy-66), (gx+88, gy-88)], fill=INK + (220,), width=2)
d.ellipse([ax-5, ay-5, ax+5, ay+5], fill=INK + (255,), outline=HALO + (255,), width=2)
ribbon_label(d, ax-132, ay-78, "Les Andelys", size=22)
d.line([(ax-58, ay-64), (ax-8, ay-18)], fill=INK + (200,), width=2)

date_cartouche(d, 1280, "Mar 1204", "England–France", BLUE)
legend_paper(d, 26, 720-26-244)
scale_bar(d, 1040, 672, 10/80*1280, 10)
frame_border(d, 1280, 720)
img2.convert("RGB").save(os.path.join(IKON, "frame-pertempuran-gaillard-v9-panah-paris.jpg"), quality=92)
print("frame-pertempuran-gaillard-v9-panah-paris.jpg glyph", n_glyph2)

# --- Philip perisai kepala opsi C (fungsi dari buat_perisai_kepala_datar, tanpa main-nya) ---
_font_frame = font
_src = open(os.path.join(IKON, "buat_perisai_kepala_datar.py")).read()
exec(_src.split("# --- Seine:")[0].split("def erase_old_zara")[0])
_reg = Image.open(os.path.join(IKON, "lembar-seine-v13-semua-wilayah.jpg")).convert("RGB")
_reg = draw_head(_reg, cx=806, top=372, name="Philip", kind="fr", fill=AZURE)
_reg.save(os.path.join(IKON, "lembar-seine-v13-semua-wilayah.jpg"), quality=92)
_bat = Image.open(os.path.join(IKON, "frame-pertempuran-gaillard-v9-panah-paris.jpg")).convert("RGB")
sheet = Image.new("RGB", (1280, 720*2+64), (238,229,208))
sd = ImageDraw.Draw(sheet)
sd.text((12, 8), "REGIONAL \u2014 panah Paris\u2192Gaillard koridor Seine, pangkal tepi cakram Paris, ujung tepi cincin", font=_font_frame(21, "sans-bold"), fill=INK)
sheet.paste(_reg, (0, 32))
sd.text((12, 720+40), "PERTEMPURAN \u2014 panah masuk dari tenggara koridor Seine, ujung tepi cincin, blok volume tetap", font=_font_frame(21, "sans-bold"), fill=INK)
sheet.paste(_bat, (0, 720+64))
sheet.save(os.path.join(IKON, "perbandingan-regional-vs-pertempuran-panah-paris.jpg"), quality=92)
print("perbandingan panah kecil", sheet.size)
