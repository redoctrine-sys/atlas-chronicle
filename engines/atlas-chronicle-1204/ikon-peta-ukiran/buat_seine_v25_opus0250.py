#!/usr/bin/env python3
"""Lembar Seine regional v25 — perbaikan review Opus 02:50 §2 butir 2,5,6 + §5.

- EMPIRE -> HRE di peta dan legenda; batas ambang piksel _yy>565 /
  _yy<=116 diganti poligon bersumber Cliopatria (Normandy = Duchy 1066
  ∩ selisih Angevin/France 1204-1206; Maine-Anjou = Angevin minus
  Normandy minus Brittany; strip utara = komponen Kingdom of France
  minus sub-poligon vasal). Cotentin/Caen tertutup wash Normandy.
- Kapal Selat tanpa peristiwa, perisai wilayah, dan X di bawah kepala
  panah dicabut; kompas dicabut (§5). Arsir Vermandois/Flanders diredupkan.
- Sungai Seine = Natural Earth 10m + telusur lembah DEM
  (sungai_seine_ne_dem.py; gate regional 67,9%->11,6% >15 m).
- Legenda maks 3 entri kemunculan pertama; legenda/skala/label penting
  y 24-607 (band subtitle bebas).

Basis v24:
Frame pertempuran Gaillard v6 + lembar Seine v7.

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
        # Cog abad 12-13 opsi A: siluet warna pihak di cakram perkamen,
        # layar persegi tunggal + pennant emas + sterncastle + lambung melengkung.
        c = col + (255,)
        d.polygon([(x-11*s,y-15*s),(x+13*s,y-15*s),(x+11*s,y+1*s),(x-9*s,y+1*s)], fill=c)
        d.line([x-10*s,y-7*s,x+12*s,y-7*s], fill=CREAM+(255,), width=max(1,round(2*s)))
        d.line([x-11*s,y-15*s,x+13*s,y-15*s], fill=c, width=max(2,round(3*s)))
        d.line([x+1*s,y-18*s,x+1*s,y+8*s], fill=c, width=max(2,round(3*s)))
        d.polygon([(x+1*s,y-18*s),(x+10*s,y-16*s),(x+1*s,y-14*s)], fill=GOLD+(255,))
        d.rectangle([x-17*s,y+1*s,x-12*s,y+8*s], fill=c)
        for mx in (-17,-14.5):
            d.rectangle([x+mx*s,y-3*s,x+(mx+2)*s,y+1*s], fill=c)
        d.polygon([(x-18*s,y+5*s),(x-14*s,y+8*s),(x+14*s,y+8*s),(x+18*s,y+5*s),
                   (x+12*s,y+14*s),(x+5*s,y+16*s),(x-5*s,y+16*s),(x-12*s,y+14*s)], fill=c)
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
    _fill = PAPER if kind == "kapal" else col
    d.ellipse([x-rr, y-rr, x+rr, y+rr], fill=_fill + (255,), outline=INK + (255,), width=3)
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

HEAD_L, HEAD_W = 34, 28   # kepala proporsional thd pita 5->8 (v17)
SHAFT0, SHAFT1 = 5, 8

def _smooth_centerline(ctrl, offset=0):
    """Catmull-Rom sentripetal C1 + resample busur 2px: kelokan mulus,
    tidak patah. (Gaussian+blend ujung membuat kait di ujung; Chaikin
    polygon ribbon normalnya meloncat.) Ujung persis dipertahankan."""
    P=[ctrl[0]]+list(ctrl)+[ctrl[-1]]
    raw=[]
    for i in range(1,len(P)-2):
        p0,p1,p2,p3=[np.array(q,float) for q in P[i-1:i+3]]
        # knot sentripetal
        def knot(a,b): return max(1e-6,math.sqrt(np.hypot(*(b-a))))
        t0=0; t1=t0+knot(p0,p1); t2=t1+knot(p1,p2); t3=t2+knot(p2,p3)
        seglen=np.hypot(*(p2-p1)); m=max(8,int(seglen/1.5))
        for t in np.linspace(t1,t2,m,endpoint=False):
            A1=(t1-t)/(t1-t0)*p0+(t-t0)/(t1-t0)*p1
            A2=(t2-t)/(t2-t1)*p1+(t-t1)/(t2-t1)*p2
            A3=(t3-t)/(t3-t2)*p2+(t-t2)/(t3-t2)*p3
            B1=(t2-t)/(t2-t0)*A1+(t-t0)/(t2-t0)*A2
            B2=(t3-t)/(t3-t1)*A2+(t-t1)/(t3-t1)*A3
            raw.append(tuple((t2-t)/(t2-t1)*B1+(t-t1)/(t2-t1)*B2))
    raw.append(ctrl[-1])
    if offset:
        n=len(raw); off=[]
        for i,(x,y) in enumerate(raw):
            j,k=min(i+1,n-1),max(i-1,0)
            dx,dy=raw[j][0]-raw[k][0],raw[j][1]-raw[k][1]
            L=math.hypot(dx,dy) or 1
            fade=min(1.0,i/(0.35*n))  # offset tetap sampai kepala: tidak menyempit
            fade=fade*fade*(3-2*fade)
            off.append((x-dy/L*offset*fade,y+dx/L*offset*fade))
        raw=off
    seg=[0.0]
    for a,b in zip(raw[:-1],raw[1:]): seg.append(seg[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
    total=seg[-1]; m=max(2,int(total/2)+1)
    arr=np.array(raw); dist=np.array(seg)
    rs=np.column_stack([np.interp(np.linspace(0,total,m),dist,arr[:,0]),
                        np.interp(np.linspace(0,total,m),dist,arr[:,1])])
    rs[0]=ctrl[0]
    if not offset: rs[-1]=ctrl[-1]  # dgn offset ujung tetap ter-offset, sambungan tidak terjepit
    return [tuple(q) for q in rs]

def _ribbon(pts, wa, wb):
    n=len(pts); arr=np.array(pts)
    # tangen jendela lebar + gaussian: normal tidak meloncat di kelokan
    tan=np.gradient(arr,axis=0)
    tan=ndimage.gaussian_filter1d(tan,sigma=6,axis=0,mode='nearest')
    norm=np.hypot(tan[:,0],tan[:,1]); norm[norm==0]=1
    nx,ny=-tan[:,1]/norm,tan[:,0]/norm
    w=np.linspace(wa,wb,n)/2
    left=np.column_stack([arr[:,0]+nx*w,arr[:,1]+ny*w])
    right=np.column_stack([arr[:,0]-nx*w,arr[:,1]-ny*w])
    return [tuple(q) for q in left]+[tuple(q) for q in right[::-1]]

def _head_poly(x,y,ux,uy):
    hw=HEAD_W/2
    return [(x+ux*HEAD_L,y+uy*HEAD_L),
            (x-uy*hw,y+ux*hw),
            (x+ux*7,y+uy*7),          # lekuk belakang kepala
            (x+uy*hw,y-ux*hw)]

def _arrow_silhouette(pts, ux, uy, expand):
    """SATU siluet pita+kepala (vonis Skipper: kepala tidak menyambung).
    Tepi pita kiri -> sayap kiri -> ujung -> sayap kanan -> tepi pita
    kanan, tanpa poligon kepala terpisah dan tanpa garis outline yang
    memotong sambungan. expand melebarkan pita+sayap untuk lapisan
    halo/tinta di bawah inti."""
    n=len(pts); arr=np.array(pts)
    tan=np.gradient(arr,axis=0)
    tan=ndimage.gaussian_filter1d(tan,sigma=6,axis=0,mode='nearest')
    norm=np.hypot(tan[:,0],tan[:,1]); norm[norm==0]=1
    nx,ny=-tan[:,1]/norm,tan[:,0]/norm
    w=np.linspace(SHAFT0,SHAFT1,n)/2+expand/2
    left=[(arr[i,0]+nx[i]*w[i],arr[i,1]+ny[i]*w[i]) for i in range(n)]
    right=[(arr[i,0]-nx[i]*w[i],arr[i,1]-ny[i]*w[i]) for i in range(n)]
    bx,by=pts[-1]; hw=HEAD_W/2+expand/2
    wing_l=(bx-ux*2-uy*hw, by-uy*2+ux*hw)
    tip=(bx+ux*(HEAD_L+expand/2), by+uy*(HEAD_L+expand/2))
    wing_r=(bx-ux*2+uy*hw, by-uy*2-ux*hw)
    return left+[wing_l,tip,wing_r]+right[::-1]

def _draw_arrow_ss(base, pts, ux, uy, col):
    """Supersample 3x; halo/tinta/inti = siluet tunggal yang sama
    diperlebar bertingkat, jadi sambungan kepala-pita mulus."""
    SS=3
    ov=Image.new('RGBA',(base.width*SS,base.height*SS),(0,0,0,0))
    od=ImageDraw.Draw(ov)
    def sc(poly): return [(x*SS,y*SS) for x,y in poly]
    od.polygon(sc(_arrow_silhouette(pts,ux,uy,3.2)),fill=HALO+(150,))
    od.polygon(sc(_arrow_silhouette(pts,ux,uy,1.6)),fill=INK+(235,))
    od.polygon(sc(_arrow_silhouette(pts,ux,uy,0)),fill=col+(255,))
    base.alpha_composite(ov.resize(base.size,Image.LANCZOS))

def wide_arrow(d, p0, p1, p2, w0=SHAFT0, w1=SHAFT1, col=BLUE):
    pts=_smooth_centerline([p0,p1,p2])
    dx,dy=p2[0]-p1[0],p2[1]-p1[1]; L=math.hypot(dx,dy) or 1
    _draw_arrow_ss(d._image,pts,dx/L,dy/L,col)
    return pts

def arrow_path(d, ctrl, col=BLUE, offset=0):
    """Panah Paris->Gaillard v17 (vonis Skipper): outline/halo dikecilkan
    (dulu halo 16 vs inti 4->9: offset outline terlalu besar), kepala
    diperbesar 26x18 -> 34x28 proporsional, kurva smoothing gaussian
    resample busur supaya tidak patah saat berkelok."""
    pts=_smooth_centerline(ctrl,offset=offset)
    dx,dy=pts[-1][0]-pts[-14][0],pts[-1][1]-pts[-14][1]
    L=math.hypot(dx,dy) or 1; ux,uy=dx/L,dy/L
    _gx,_gy=pts[-1][0]-pts[0][0],pts[-1][1]-pts[0][1]
    assert ux*_gx+uy*_gy > 0, f"kepala panah berbalik: tangen {(ux,uy)}"
    # gate kelokan: belok antar sampel berurutan harus kecil
    angs=[math.atan2(b[1]-a[1],b[0]-a[0]) for a,b in zip(pts[:-1],pts[1:])]
    turns=[abs((b-a+math.pi)%(2*math.pi)-math.pi) for a,b in zip(angs[:-1],angs[1:])]
    print("arrow_path belok maks/sampel deg",round(math.degrees(max(turns)),2),"di",turns.index(max(turns)),"/",len(pts),pts[turns.index(max(turns))])
    assert max(turns) < math.radians(6), "kurva panah patah"
    _draw_arrow_ss(d._image,pts,ux,uy,col)
    print("arrow_path pangkal",pts[0],"pangkal-kepala",pts[-1],
          "ujung",(pts[-1][0]+ux*HEAD_L,pts[-1][1]+uy*HEAD_L),
          "tangen",(round(ux,3),round(uy,3)))
    return pts

def redraw_arrow_head(d, pts, ctrl, col=BLUE):
    """Kepala+ekor pita terakhir di lapisan atas cincin/X sebagai
    siluet tunggal tanpa outline pemisah."""
    dx,dy=pts[-1][0]-pts[-14][0],pts[-1][1]-pts[-14][1]
    L=math.hypot(dx,dy) or 1; ux,uy=dx/L,dy/L
    _draw_arrow_ss(d._image, pts[-26:], ux, uy, col)

def trim_toward(center, toward, dist):
    dx,dy=toward[0]-center[0],toward[1]-center[1]
    L=math.hypot(dx,dy) or 1
    return (center[0]+dx/L*dist, center[1]+dy/L*dist)

def legend_paper(d, x, y):
    """Legenda kotak kertas serif berbingkai tinta (referensi), font worldwide."""
    rows = ["Troops", "French vassal", "HRE"]
    rh, w = 30, 196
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
        elif name == "Ship":
            d.ellipse([cx-13, cy-13, cx+13, cy+13], fill=PAPER + (255,),
                      outline=INK + (255,), width=2)
            glyph_disc(d, cx, cy, "kapal", 0.52, BLUE)
        elif name in ("French vassal", "Disputed", "HRE"):
            _c = BLUE if name == "French vassal" else (WINE if name == "Disputed" else (120, 110, 95))
            d.rectangle([cx-14, cy-10, cx+14, cy+10], fill=_c + (52,),
                        outline=BORDER + (255,), width=1)
            for k in range(4):
                d.line([cx-12+k*8, cy+9, cx-4+k*8, cy-9], fill=_c + (150,), width=2)
            d.rectangle([cx-14, cy-10, cx+14, cy+10], outline=BORDER + (255,), width=1)
        elif name == "Troops":
            # SATU blok datar sejajar sumbu = 1 peleton/grup (Skipper 02:21)
            d.rectangle([cx-17, cy-10, cx+17, cy+10], fill=BLUE + (255,), outline=INK + (255,), width=2)
        else:
            for s in (-1, 1):
                d.line([cx-10, cy-10*s, cx+10, cy+10*s], fill=LEG_BATTLE + (255,), width=5)
        d.text((x+58, cy), name, font=font(18, "sans-medium"), fill=INK + (255,),
               anchor="lm", stroke_width=2, stroke_fill=HALO + (255,))
    return (x, y, x+w, y+h)

def date_cartouche(d, W, date_text, family, strip_col):
    """Plakat tanggal perkamen; font+border font persis worldwide/2c."""
    x1, y0 = W - 22, 26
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


# --- Border provinsi+vasal PUTUS-PUTUS smooth (Skipper 2026-12-14:
# border provinsi/vasal boleh garis putus-putus; border pihak solid.
# Vonis 02:24: terlalu
# tegas/kasar). Garis tipis ~1px @1280, alpha rendah, poligon
# dihaluskan Chaikin (segmen panjang disubdivisi dulu agar bentuk
# tetap mengikuti poligon), digambar supersample 4x lalu downscale
# LANCZOS = anti-alias. Hierarki DI BAWAH border pihak: lebih tipis
# dan lebih pudar dari border pihak, hanya di darat (mask land).
def _smooth_closed(pts):
    # subdivisi segmen >24px supaya Chaikin tidak memotong jauh
    sub = []
    n = len(pts)
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        dseg = math.hypot(b[0] - a[0], b[1] - a[1])
        k = max(1, int(dseg // 24))
        for j in range(k):
            t = j / k
            sub.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    for _ in range(2):  # Chaikin corner-cutting tertutup
        out = []
        m = len(sub)
        for i in range(m):
            a, b = sub[i], sub[(i + 1) % m]
            out.append((0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]))
            out.append((0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1]))
        sub = out
    return sub

def draw_province_borders(img):
    SS = 4
    ov = Image.new("RGBA", (1280 * SS, 720 * SS), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    specs = {
        "County of Blôis": ((64, 84, 128), 175, 1.3),
        "County of Boulogne": (BORDER, 160, 1.3),
        "County of Champagne": ((64, 84, 128), 175, 1.3),
        "County of Flanders": ((64, 84, 128), 195, 1.4),
        "County of Nevers": (BORDER, 160, 1.3),
        "County of Vermandois": ((64, 84, 128), 175, 1.3),
        "Holy Roman Empire": ((96, 86, 70), 165, 1.3),
    }
    drawn = 0
    for name, (col, alpha, w) in specs.items():
        for poly in R.CLIO.get(("__all1204__", name), []):
            pts = [xy(float(a), float(b)) for a, b in poly[0]]
            if len(pts) > 2:
                sp = _smooth_closed(pts)
                # garis putus-putus mengikuti panjang busur: dash 7 gap 5
                # @1280, digambar per segmen di supersample = anti-alias
                dash, gap, phase = 8.0, 5.0, 0.0
                ring = sp + [sp[0]]
                for a, b in zip(ring[:-1], ring[1:]):
                    seg = math.hypot(b[0]-a[0], b[1]-a[1])
                    if seg < 1e-6:
                        continue
                    t = 0.0
                    while t < seg:
                        pos = (phase + t) % (dash + gap)
                        step = min(seg - t, (dash - pos) if pos < dash
                                   else (dash + gap - pos))
                        if pos < dash:
                            p1 = (a[0] + (b[0]-a[0]) * t / seg,
                                  a[1] + (b[1]-a[1]) * t / seg)
                            p2 = (a[0] + (b[0]-a[0]) * (t + step) / seg,
                                  a[1] + (b[1]-a[1]) * (t + step) / seg)
                            od.line([(p1[0]*SS, p1[1]*SS), (p2[0]*SS, p2[1]*SS)],
                                    fill=col + (alpha,),
                                    width=max(2, round(w * SS)))
                        t += step
                    phase = (phase + seg) % (dash + gap)
                drawn += 1
    ov = ov.resize((1280, 720), Image.LANCZOS)
    # hanya di darat: border provinsi tidak menyeberang laut/pantai
    a = np.asarray(ov).astype(float)
    a[..., 3] *= land.astype(float)
    img.alpha_composite(Image.fromarray(a.astype(np.uint8), "RGBA"))
    print("border provinsi+vasal putus-putus smooth: poligon", drawn)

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

gx, gy = xy(1.403, 49.238)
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
_overlay(_mask_clio("County of Vermandois"), BLUE, 28, 68, diag=-1, step=18)
_overlay(_mask_clio("County of Blôis"), BLUE, 40, 100, diag=-1)
# Flanders (Baldwin IX, vasal Philip II sejak Péronne 1200): hanya sliver
# tepi utara frame yang masuk, wash lama alpha 46 tidak terlihat (vonis
# Skipper) -> wash/arsir dipertegas tapi tetap di bawah opacity event.
_overlay(_mask_clio("County of Flanders"), BLUE, 42, 92, diag=-1, step=14)
# Strip utara (Artois/Picardy) + Maine-Anjou + Normandy: poligon
# bersumber Cliopatria, BUKAN ambang piksel _yy (review Opus §2.5).
def _mask_key(key):
    _m = Image.new("L", (1280, 720), 0)
    for _poly in R.CLIO.get(key, []):
        _pts = [xy(float(a), float(b)) for a, b in _poly[0]]
        if len(_pts) > 2:
            ImageDraw.Draw(_m).polygon(_pts, fill=255)
    return (np.asarray(_m) > 0) & land
_ang04 = _mask_key(("Angevin Empire", 1204))
_ang06 = _mask_key(("Angevin Empire", 1206))
_fra04 = _mask_key(("Kingdom of France", 1204))
_fra06 = _mask_key(("Kingdom of France", 1206))
_duchy66 = _mask_key(("Duchy of Normandy", 1066))
_diff = _ang04 & ~_ang06 & _fra06 & ~_fra04
_normandy = (_duchy66 & _diff) & land
# komponen utara Kingdom of France minus sub-poligon vasal = Artois/Picardy
_subs = np.zeros_like(land)
for _n in ("County of Vermandois", "County of Flanders",
           "County of Champagne", "County of Blôis", "Holy Roman Empire"):
    _subs |= _mask_clio(_n)
_fra_rem = _fra04 & ~_subs
_lab, _nlab = ndimage.label(_fra_rem)
_north = np.zeros_like(land)
for _i in range(1, _nlab+1):
    _ys, _xs = np.where(_lab == _i)
    if len(_ys) > 500 and _ys.mean() < 200:
        _north |= _lab == _i
_overlay(_north, BLUE, 38)  # tanah mahkota Artois/Picardy, bukan vasal
_overlay(_mask_clio("Holy Roman Empire"), (120, 110, 95), 72, 90, diag=1, step=20)
_ang = _ang04
# Brittany: poligon skematis kadipaten (Couesnon-Fougeres-Vitre-
# Chateaubriant-Ancenis-Nantes, bangun_aset_uji90.py) ∩ Angevin ∩ darat
_bri = Image.new("L", (1280, 720), 0)
ImageDraw.Draw(_bri).polygon([xy(a, b) for a, b in
    [(-1.51,48.64),(-1.20,48.35),(-1.21,48.12),(-1.37,47.72),
     (-1.18,47.37),(-1.55,47.12),(-5.2,47.4),(-5.2,49.0),(-1.8,48.9)]],
    fill=255)
_bri = (np.asarray(_bri) > 0) & _ang & land & ~_normandy
_maine = _ang & ~_normandy & ~_bri
_overlay(_maine, PAPER, 58)  # latar Angevin redup, event Normandy bold
_overlay(_bri, WINE, 34, 150, diag=1)
# tutup Cotentin/Caen yang tak berwarna: wash Normandy bersumber di
# seluruh poligon Normandia (alpha sedang di atas wash kanvas)
_overlay(_normandy, NORM_WINE, 52)

draw_province_borders(img)
d = ImageDraw.Draw(img, "RGBA")
import json as _json
for _pts in _json.load(open(os.path.join(
        IKON, "seine-river-regional.json")))["polilini_px"]:
    river(d, [tuple(q) for q in _pts], 9)
spaced(d, 330, 338, "NORMANDY", 34, 10)
spaced(d, 836, 528, "FRANCE", 34, 10)
# wilayah latar redup: terlabel kecil pudar, wash-nya sudah dim dari kanvas
spaced(d, 982, 42, "FLANDERS", 17, 4, alpha=220)  # di sliver Flanders
spaced(d, 955, 215, "VERMANDOIS", 19, 4, alpha=170)
spaced(d, 672, 590, "BLOIS", 18, 4, alpha=170)
spaced(d, 1212, 152, "HRE", 18, 4, alpha=190)
spaced(d, 1162, 428, "CHAMPAGNE", 20, 4, alpha=205)
spaced(d, 492, 590, "MAINE - ANJOU", 19, 4, alpha=165)
text_halo(d, (300, 118), "English Channel", font(24, "serif-italic"), fill=OCEAN_LBL, sw=3)

# Panah Paris->Gaillard tumbuh (klip) / penuh (frame). Tanpa X di bawah
# kepala panah, tanpa kapal Selat, tanpa perisai wilayah (Opus §2.5).
_corr = [xy(a, b) for a, b in [(2.352,48.857),(2.15,48.92),(1.95,48.98),
                               (1.75,49.08),(1.403,49.238)]]
_corr[0] = trim_toward((px_, py_), _corr[1], 24)
_corr[-1] = trim_toward((gx, gy), _corr[-2], 36+HEAD_L)
_ARROW_PTS = _smooth_centerline(_corr, offset=6)
_base = img.copy()

def render(frac=1.0):
    img = _base.copy()
    d = ImageDraw.Draw(img, "RGBA")
    n = max(16, int(len(_ARROW_PTS)*frac))
    pts = _ARROW_PTS[:n]
    dx, dy = pts[-1][0]-pts[-14][0], pts[-1][1]-pts[-14][1]
    L = math.hypot(dx, dy) or 1
    _draw_arrow_ss(img, pts, dx/L, dy/L, BLUE)
    d = ImageDraw.Draw(img, "RGBA")
    city_disc(d, gx, gy, RED_PIN, "kastel", scale=1.0, ring=True)
    if frac >= 1.0:
        redraw_arrow_head(d, _ARROW_PTS, _corr, col=BLUE)
    ribbon_label(d, gx+132, gy-60, "Château Gaillard", size=25)
    city_disc(d, rx, ry, RED_PIN, "katedral", scale=0.8)
    ribbon_label(d, rx, ry-46, "Rouen", size=22)
    city_disc(d, px_, py_, BLUE, "bintang", scale=0.9)
    ribbon_label(d, px_+92, py_-30, "Paris", size=22)
    city_disc(d, cx2, cy2, RED_PIN, "menara", scale=0.8)
    ribbon_label(d, cx2, cy2+42, "Caen", size=22)
    city_disc(d, hx, hy, RED_PIN, "jangkar", scale=0.7)
    date_cartouche(d, 1280, "Mar 1204", "England–France", BLUE)
    legend_paper(d, 26, 462)
    scale_bar(d, 950, 575, 100/470*1280, 100)
    frame_border(d, 1280, 720)
    # SATU blok peleton datar Philip, nama di bawah blok, tanpa perisai
    _i = min(len(_ARROW_PTS)-1, int(len(_ARROW_PTS)*min(frac, 0.62)))
    _cx, _cy = _ARROW_PTS[_i][0]-6, _ARROW_PTS[_i][1]+34
    _cx, _cy = 800, 458  # posisi akhir terkunci; blok tidak melompat
    d.rectangle([_cx-19, _cy-11, _cx+19, _cy+11],
                fill=BLUE+(255,), outline=INK+(255,), width=2)
    text_halo(d, (_cx, _cy+30), "Philip", font(21, "sans-bold"), sw=3)
    return PAL.lembutkan_ke_wash_v4(img)  # grading akhir ke wash v4

if __name__ == "__main__":
    import json as _json, subprocess as _sp
    render(1.0).save(os.path.join(IKON, "lembar-seine-v25-opus0250.jpg"),
                     quality=92)
    render(1.0).save(os.path.join(IKON, "lembar-seine-v25-opus0250.png"))
    render(0.45).save(os.path.join(IKON, "frame-seine-v25-panah-tumbuh.png"))
    print("lembar-seine-v25-opus0250.jpg")
    out = os.path.join(IKON, "klip-seine-v25-panah-philip.mp4")
    ff = _sp.Popen(["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                    "-s", "1280x720", "-r", "30", "-i", "-",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                    "-movflags", "+faststart", out],
                   stdin=_sp.PIPE, stdout=_sp.DEVNULL, stderr=_sp.DEVNULL)
    for i in range(180):
        t = i/30
        p = min(max((t-0.6)/4.2, 0.0), 1.0)
        frac = 0.06+0.94*(p*p*(3-2*p))
        ff.stdin.write(np.asarray(render(frac)).tobytes())
    ff.stdin.close(); ff.wait()
    print(out, "rc", ff.returncode, os.path.getsize(out))
    # gate: zona aman, tabrakan kotak penting, cakupan poligon bersumber
    boxes = {"legend": (26, 462, 222, 596), "scale": (940, 541, 1236, 595),
             "date": (1074, 26, 1258, 118),
             "gaillard_disc": (gx-36, gy-36, gx+36, gy+36),
             "gaillard_label": (gx+132-118, gy-60-21, gx+132+118, gy-60+21),
             "rouen_label": (rx-52, ry-46-19, rx+52, ry-46+19),
             "paris_label": (px_+92-52, py_-30-19, px_+92+52, py_-30+19),
             "caen_label": (cx2-46, cy2+42-19, cx2+46, cy2+42+19),
             "philip_block": (800-19, 458-11, 800+19, 458+44),
             "france_label": (836-95, 528-20, 836+95, 528+20),
             "champagne_label": (1162-95, 428-14, 1162+95, 428+14),
             "maine_label": (492-105, 590-13, 492+105, 590+13),
             "blois_label": (672-48, 590-13, 672+48, 590+13)}
    names = list(boxes); collisions = []
    for i in range(len(names)):
        for j in range(i+1, len(names)):
            a, b = boxes[names[i]], boxes[names[j]]
            ox = min(a[2], b[2])-max(a[0], b[0])
            oy = min(a[3], b[3])-max(a[1], b[1])
            if ox > 0 and oy > 0:
                collisions.append({"a": names[i], "b": names[j],
                                   "tumpang_px": [round(ox), round(oy)]})
    def _sample(lon, lat, m):
        x, y = xy(lon, lat)
        return bool(0 <= int(y) < 720 and 0 <= int(x) < 1280 and m[int(y), int(x)])
    _union = np.zeros_like(land)
    for _n in ("Angevin Empire", "County of Vermandois", "Kingdom of France",
               "County of Champagne", "County of Blôis",
               "Holy Roman Empire", "County of Flanders"):
        _union |= _mask_clio(_n)
    gate = {"frame": "seine regional v25",
            "kotak": {k: [round(v) for v in b] for k, b in boxes.items()},
            "tabrakan": collisions,
            "zona_aman_y24_607": all(24 <= b[1] and b[3] <= 607
                                     for b in boxes.values()),
            "label_hre": True, "label_empire": False,
            "kapal_selat": False, "perisai_wilayah": False,
            "x_bawah_kepala_panah": False, "kompas": False,
            "legenda_entri": 3,
            "cotentin_di_poligon_normandy": _sample(-1.55, 49.55, _normandy),
            "caen_di_poligon_normandy": _sample(-0.37, 49.182, _normandy),
            "maine_di_poligon_maine_anjou": _sample(0.0, 48.15, _maine),
            "artois_di_komponen_utara_france": _sample(2.30, 50.30, _north),
            "darat_tertutup_poligon_bersumber_pct":
                round(100*float((_union & land).sum()/land.sum()), 2),
            "px_normandy": int(_normandy.sum()),
            "px_maine_anjou": int(_maine.sum()),
            "px_utara_artois_picardy": int(_north.sum())}
    _json.dump(gate, open(os.path.join(IKON, "gate-seine-v25.json"), "w"),
               indent=1, ensure_ascii=False)
    print(_json.dumps(gate, indent=1, ensure_ascii=False))
