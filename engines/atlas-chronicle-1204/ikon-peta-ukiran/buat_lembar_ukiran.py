#!/usr/bin/env python3
"""Lembar contoh BARU frame Seine taktis: wash pihak + hillshade DEM asli
+ ikon ukiran + label pita + legenda kotak. Frame sama dgn lembar lama."""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = ".."
IKON = os.path.join(BASE, "ikon-peta-ukiran")
sys.path.insert(0, os.path.join(BASE, "peta/regional"))
import render_peta_regional_uji90 as R

fr = R.Frame(0.55, 49.35, 1100)
base = Image.open(os.path.join(BASE, "peta/regional/seine-kanvas1100km-merah-2c.png")).convert("RGBA")
cx, cy = fr.p1(0.95, 49.32)
cw = int(3840 * 470 / 1100); ch = int(cw * 9 / 16)
box = (int(cx - cw/2), int(cy - ch/2), int(cx + cw/2), int(cy + ch/2))
img = base.crop(box).resize((1280, 720), Image.LANCZOS).convert("RGB")
scale = 1280 / cw

def xy(lon, lat):
    x, y = fr.p1(lon, lat)
    return (x - box[0]) * scale, (y - box[1]) * scale

# --- topografi nyata: hillshade DEM di-blend multiply/overlay di darat ---
relief = Image.open(os.path.join(IKON, "relief-seine-1280.png")).convert("RGB")
mask = Image.open(os.path.join(IKON, "relief-seine-mask-darat.png")).convert("L")
lum = np.asarray(relief.convert("L"), float) / 255.0
# relief luminance -> faktor multiply di sekitar 1.0 (lereng gelap menggelapkan,
# punggungan terang mencerahkan), kekuatan 0.85
factor = 1.0 + (lum - 0.72) * 1.15
arr = np.asarray(img, float)
m = (np.asarray(mask, float) / 255.0)[..., None]
blended = np.clip(arr * factor[..., None], 0, 255)
out = arr * (1 - m * 0.92) + blended * (m * 0.92)
# tint perkamen lembut di darat agar relief menyatu dgn wash
tint = np.asarray(relief, float)
out = out * 0.88 + tint * 0.12 * m + out * 0.0
img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert("RGBA")

d = ImageDraw.Draw(img, "RGBA")
def font(sz, bold=False):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if bold else \
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
    return ImageFont.truetype(p, sz)

# border sub-polity provinsi (Cliopatria 1204), tinta tipis
SUB = ["County of Blôis", "County of Boulogne", "County of Champagne",
       "County of Flanders", "County of Nevers", "County of Vermandois"]
for name in SUB:
    for poly in R.CLIO.get(("__all1204__", name), []):
        pts = [xy(float(a), float(b)) for a, b in poly[0]]
        if len(pts) > 2:
            d.line(pts + [pts[0]], fill=(59, 42, 28, 110), width=2, joint="curve")

# sungai Seine: kurva halus biru tepi tinta mengikuti lembah (koordinat kasar)
seine = [(0.05,49.44),(0.28,49.47),(0.48,49.42),(0.66,49.46),(0.86,49.40),(1.10,49.44),
         (1.25,49.33),(1.42,49.24),(1.55,49.20),(1.75,49.08),(1.95,48.98),
         (2.15,48.92),(2.35,48.86),(2.55,48.80)]
pts = [xy(a, b) for a, b in seine]
# catmull-rom sederhana
def smooth(p, n=12):
    p = [p[0]] + p + [p[-1]]; out = []
    for i in range(len(p) - 3):
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(tuple(0.5*((2*p[i+1][k]) + (-p[i][k]+p[i+2][k])*t +
                       (2*p[i][k]-5*p[i+1][k]+4*p[i+2][k]-p[i+3][k])*t*t +
                       (-p[i][k]+3*p[i+1][k]-3*p[i+2][k]+p[i+3][k])*t**3) for k in (0,1)))
    out.append(p[-2]); return out
sp = smooth(pts)
d.line(sp, fill=(59,42,28,160), width=9, joint="curve")
d.line(sp, fill=(96,140,165,235), width=6, joint="curve")
d.line(sp, fill=(150,190,205,200), width=2, joint="curve")

def paste_icon(name, lon, lat, size, alpha=255, dx=0, dy=0):
    ic = Image.open(os.path.join(IKON, name)).resize((size, size), Image.LANCZOS)
    if alpha < 255:
        ic.putalpha(ic.split()[3].point(lambda v: v * alpha // 255))
    x, y = xy(lon, lat)
    img.alpha_composite(ic, (int(x - size/2 + dx), int(y - size/2 + dy)))
    return x, y

# glyph terrain menurut elevasi DEM: pohon dataran rendah, gunung sel tinggi/kasar
elev = np.load(os.path.join(BASE, "peta/dem-seine/elev-grid-5120x2880.npy"))
rng = np.random.default_rng(1204)
placed = {"pohon": 0, "gunung": 0}
cities = [xy(1.42,49.24), xy(1.10,49.44), xy(2.35,48.86), xy(-0.37,49.18)]
for lon in np.arange(-1.9, 4.0, 0.34):
    for lat in np.arange(48.3, 50.4, 0.27):
        lon = float(lon + rng.uniform(-0.08, 0.08)); lat = float(lat + rng.uniform(-0.06, 0.06))
        x, y = xy(lon, lat)
        if not (36 < x < 1244 and 36 < y < 660):
            continue
        if min(math.hypot(x-a, y-b) for a, b in cities) < 95:
            continue
        ex, ey = int(x/1280*5120), int(y/720*2880)
        patch = elev[max(0,ey-40):ey+40, max(0,ex-40):ex+40]
        if patch.size == 0:
            continue
        e, rough = float(np.median(patch)), float(patch.std())
        if e < 3:      # laut
            continue
        if e > 190 and rough > 22:
            paste_icon("gunung.png", lon, lat, 54, alpha=200); placed["gunung"] += 1
        elif e < 130 and rough < 26 and rng.random() < 0.62:
            paste_icon("pohon.png", lon, lat, 42, alpha=190); placed["pohon"] += 1
print("glyph DEM:", placed)

# label pita (ribbon) gaya peta ilustrasi
def ribbon(lon, lat, text, dx=0, dy=34, sz=23):
    x, y = xy(lon, lat)
    f = font(sz, True)
    tw = d.textlength(text, font=f)
    x0, y0 = x + dx - tw/2 - 14, y + dy
    x1, y1 = x + dx + tw/2 + 14, y + dy + sz + 14
    d.polygon([(x0-12,y0+6),(x0,y0+6),(x0,y1-6),(x0-12,y1-6),(x0-4,(y0+y1)/2)],
              fill=(146,98,44,255), outline=(59,42,28,255))
    d.polygon([(x1+12,y0+6),(x1,y0+6),(x1,y1-6),(x1+12,y1-6),(x1+4,(y0+y1)/2)],
              fill=(146,98,44,255), outline=(59,42,28,255))
    d.rectangle([x0, y0, x1, y1], fill=(243,231,205,242), outline=(59,42,28,255), width=2)
    d.text((x+dx-tw/2, y0+6), text, font=f, fill=(59,42,28,255))

# cincin aktif + kepungan + kastel Gaillard (vignette besar)
gx, gy = xy(1.42, 49.24)
d.ellipse([gx-52, gy-52, gx+52, gy+52], outline=(243,231,205,255), width=8)
d.ellipse([gx-52, gy-52, gx+52, gy+52], outline=(59,42,28,255), width=3)
paste_icon("kepungan.png", 1.42, 49.24, 210, dx=-38)
paste_icon("kastel.png", 1.42, 49.24, 92)
ribbon(1.42, 49.24, "Château Gaillard", dx=26, dy=64)
paste_icon("kota.png", 1.10, 49.44, 62, dx=-26, dy=-18); ribbon(1.10, 49.44, "Rouen", dx=-70, dy=30, sz=21)
paste_icon("ibu-kota.png", 2.35, 48.86, 72); ribbon(2.35, 48.86, "Paris", dy=40, sz=21)
paste_icon("kota.png", -0.37, 49.18, 58); ribbon(-0.37, 49.18, "Caen", dy=32, sz=20)
paste_icon("pelabuhan.png", 0.02, 49.55, 56)
paste_icon("kapal.png", -0.28, 49.78, 84)
paste_icon("pasukan.png", 2.02, 48.88, 72)
paste_icon("utusan.png", 2.02, 49.52, 66)
paste_icon("bintang-pertempuran.png", 0.62, 49.02, 54)

# legenda kotak kertas
lx, ly = 24, 720 - 24 - 132
d.rectangle([lx, ly, lx+348, ly+132], fill=(243,231,205,238), outline=(59,42,28,255), width=3)
d.rectangle([lx+6, ly+6, lx+342, ly+126], outline=(146,98,44,255), width=1)
for i, (ic, tx) in enumerate([("kastel.png","Kastel dikepung"), ("kepungan.png","Kepungan"),
                              ("pasukan.png","Gerakan pasukan")]):
    icon = Image.open(os.path.join(IKON, ic)).resize((38, 38), Image.LANCZOS)
    img.alpha_composite(icon, (lx+16, ly+10+i*41))
    d.text((lx+66, ly+16+i*41), tx, font=font(22), fill=(59,42,28,255))
d.text((1280-152, 18), "Mar 1204", font=font(29, True), fill=(59,42,28,255))

img.convert("RGB").save(os.path.join(IKON, "lembar-seine-ukiran-topografi.jpg"), quality=92)
print("lembar-seine-ukiran-topografi.jpg")
