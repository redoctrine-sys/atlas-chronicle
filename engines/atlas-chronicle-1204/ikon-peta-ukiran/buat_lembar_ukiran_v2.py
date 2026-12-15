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
    # ikon PNG transparan: alas isi ikon (bbox alpha ~90% tinggi) menempel
    # tepat di titik koordinat; badan ikon berdiri di atas titiknya
    img.alpha_composite(ic, (int(x - size/2 + dx), int(y - size*0.90 + dy)))
    return x, y

# terrain: hillshade DEM saja (glyph pohon/gunung dicabut, tidak bertumpuk)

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

# --- tata letak v2: ikon di titik persis, proporsi hierarki taktis ---
# aktif 76px, ibu kota 56, kota pasif 44-46, pelabuhan 40 (frame 470km/1280px)
def pin(lon, lat, r=5):
    x, y = xy(lon, lat)
    d.ellipse([x-r-2, y-r-2, x+r+2, y+r+2], fill=(243,231,205,255), outline=(59,42,28,255), width=2)
    d.ellipse([x-r, y-r, x+r, y+r], fill=(59,42,28,255))
    return x, y

def leader(x0, y0, x1, y1):
    d.line([(x0, y0), (x1, y1)], fill=(59,42,28,200), width=2)

# panah pita melengkung Prancis -> Gaillard, berhenti di tepi cincin,
# rute di selatan label Gaillard dan utara label Paris: tanpa tabrakan
def ribbon_arrow(p0, p1, p2, w0=24, w1=9):
    pts = []
    for t in np.linspace(0, 1, 60):
        x = (1-t)**2*p0[0] + 2*(1-t)*t*p1[0] + t*t*p2[0]
        y = (1-t)**2*p0[1] + 2*(1-t)*t*p1[1] + t*t*p2[1]
        pts.append((x, y))
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        j = min(i+1, len(pts)-1); k = max(i-1, 0)
        dx, dy = pts[j][0]-pts[k][0], pts[j][1]-pts[k][1]
        L = math.hypot(dx, dy) or 1
        w = (w0 + (w1-w0) * i/(len(pts)-1)) / 2
        left.append((x - dy/L*w, y + dx/L*w)); right.append((x + dy/L*w, y - dx/L*w))
    d.polygon(left + right[::-1], fill=(196,120,44,240), outline=(59,42,28,255))
    # kepala panah di ujung, searah tangen akhir
    (x, y), (px, py) = pts[-1], pts[-6]
    dx, dy = x-px, y-py; L = math.hypot(dx, dy) or 1; ux, uy = dx/L, dy/L
    tip = (x + ux*22, y + uy*22)
    d.polygon([tip, (x - uy*13, y + ux*13), (x + uy*13, y - ux*13)],
              fill=(196,120,44,255), outline=(59,42,28,255))


# blok pasukan: kotak warna asal pasukan + panji heraldik negara/pemimpin,
# arah hadap (sisi depan) ke kota lawan
def troop_block(cx, cy, ang_deg, color, flag_color, glyph="\u269c"):
    a = math.radians(ang_deg)
    # sumbu hadap = arah ang; blok 44x20, depan di sisi +hadap
    ux, uy = math.cos(a), math.sin(a); vx, vy = -uy, ux
    def P(du, dv): return (cx + ux*du + vx*dv, cy + uy*du + vy*dv)
    d.polygon([P(28,-13), P(28,13), P(-28,13), P(-28,-13)],
              fill=color+(255,), outline=(59,42,28,255))
    d.line([P(28,-13), P(28,13)], fill=(243,231,205,255), width=4)  # garis depan
    for du in (-8, 6):
        d.line([P(du,-13), P(du,13)], fill=(59,42,28,140), width=1)
    # tiang panji dari tengah blok ke atas, bendera heraldik berkibar ke belakang
    bx, by = cx, cy
    d.line([(bx, by), (bx, by-44)], fill=(59,42,28,255), width=3)
    d.polygon([(bx, by-44), (bx+42, by-38), (bx+42, by-20), (bx, by-24)],
              fill=flag_color+(255,), outline=(59,42,28,255))
    # lili emas digambar manual (tiga kelopak) agar terbaca di ukuran peta
    fx, fy = bx+21, by-32
    for dx, dy in [(0,-6),(-7,2),(7,2)]:
        d.ellipse([fx+dx-4, fy+dy-6, fx+dx+4, fy+dy+6], fill=(232,190,90,255))
    d.rectangle([fx-7, fy+7, fx+7, fy+10], fill=(232,190,90,255))

gx, gy = xy(1.417, 49.238)
ribbon_arrow((888, 528), (862, 458), (782, 412))
for (bx, by) in [(798, 442), (826, 480), (854, 518)]:
    troop_block(bx, by, -128, (43,84,150), (43,84,150))
# cincin aktif mengelilingi titik persis Gaillard
d.ellipse([gx-40, gy-40, gx+40, gy+40], outline=(243,231,205,255), width=7)
d.ellipse([gx-40, gy-40, gx+40, gy+40], outline=(59,42,28,255), width=3)
# kepungan: busur tombak di barat kastel, ujung tombak menghadap kastel
paste_icon("kepungan.png", 1.417, 49.238, 132, dx=-70, dy=58)
paste_icon("kastel.png", 1.417, 49.238, 76)
pin(1.417, 49.238, 4)
ribbon(1.417, 49.238, "Château Gaillard", dx=138, dy=-92)
leader(gx+30, gy-30, gx+58, gy-62)
# Rouen pasif: ikon 40 di titik, label di barat (jauh dari kepungan)
paste_icon("kota.png", 1.099, 49.443, 46); pin(1.099, 49.443, 4)
ribbon(1.099, 49.443, "Rouen", dx=-86, dy=-14, sz=20)
# Paris ibu kota 48, label tenggara ikon
paste_icon("ibu-kota.png", 2.352, 48.857, 56); pin(2.352, 48.857, 4)
ribbon(2.352, 48.857, "Paris", dx=62, dy=8, sz=20)
# Caen pasif 38, label di selatan titik
paste_icon("kota.png", -0.370, 49.182, 44); pin(-0.370, 49.182, 4)
ribbon(-0.370, 49.182, "Caen", dx=0, dy=14, sz=20)
# pelabuhan Harfleur 34 di titik muara, kapal 56 di Selat menghadap timur
paste_icon("pelabuhan.png", 0.198, 49.509, 40); pin(0.198, 49.509, 3)
paste_icon("kapal.png", -0.55, 49.85, 64)

# legenda kotak kertas
lx, ly = 24, 720 - 24 - 132
d.rectangle([lx, ly, lx+348, ly+132], fill=(243,231,205,238), outline=(59,42,28,255), width=3)
d.rectangle([lx+6, ly+6, lx+342, ly+126], outline=(146,98,44,255), width=1)
for i, (ic, tx) in enumerate([("kastel.png","Kastel dikepung"), ("kepungan.png","Kepungan"),
                              ("pasukan.png","Gerakan pasukan")]):
    icon = Image.open(os.path.join(IKON, ic)).resize((38, 38), Image.LANCZOS)
    img.alpha_composite(icon, (lx+16, ly+10+i*41))
    d.text((lx+66, ly+16+i*41), tx, font=font(22), fill=(59,42,28,255))
d.text((1280-168, 18), "Mar 1204", font=font(29, True), fill=(59,42,28,255))

img.convert("RGB").save(os.path.join(IKON, "lembar-seine-ukiran-topografi-v2.jpg"), quality=92)
print("lembar-seine-ukiran-topografi-v2.jpg")
