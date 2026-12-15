#!/usr/bin/env python3
"""Lembar contoh ikon PNG + terrain termasking di frame Seine-Normandia.
Sumber data:
- Wash/batas pihak 1203-04: Cliopatria lokal (Angevin/France) via kanvas seine 2c.
- Garis pantai: Natural Earth 10m (sudah di kanvas dasar).
- Terrain: SR_50M.tif shaded relief (Natural Earth) -> kekasaran lokal (std
  kecerahan) menentukan posisi glyph gunung; dataran rendah dekat muara = rawa.
Glyph dimasking: hanya di darat (bukan laut), alpha rendah agar wash terbaca,
gunung hanya sel kasar, rawa hanya dataran rendah pesisir/muara Seine."""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE = ".."
IKON = os.path.join(BASE, "ikon-peta")
sys.path.insert(0, os.path.join(BASE, "peta/regional"))
import render_peta_regional_uji90 as R

fr = R.Frame(0.55, 49.35, 1100)  # kanvas seine 2c
base = Image.open(os.path.join(BASE, "peta/regional/seine-kanvas1100km-merah-2c.png")).convert("RGBA")

# crop frame taktis ~470 km berpusat Gaillard-Rouen
cx, cy = fr.p1(0.95, 49.32)
cw = int(3840 * 470 / 1100); ch = int(cw * 9 / 16)
box = (int(cx - cw/2), int(cy - ch/2), int(cx + cw/2), int(cy + ch/2))
img = base.crop(box).resize((1280, 720), Image.LANCZOS)
scale = 1280 / cw  # px frame per px kanvas

def xy(lon, lat):
    x, y = fr.p1(lon, lat)
    return (x - box[0]) * scale, (y - box[1]) * scale

# --- terrain glyph termasking dari SR_50M ---
sr = Image.open(os.path.join(BASE, "peta/SR_50M/SR_50M.tif"))
def sr_patch(lon, lat, half_deg=0.09):
    # tif global equirect: x=(lon+180)/360*10800, y=(90-lat)/180*5400
    px = (lon + 180) / 360 * 10800; py = (90 - lat) / 180 * 5400
    h = half_deg / 360 * 10800
    return np.asarray(sr.crop((int(px-h), int(py-h), int(px+h), int(py+h))), float)

def paste_icon(name, lon, lat, size, alpha=255, dx=0, dy=0):
    ic = Image.open(os.path.join(IKON, name)).resize((size, size), Image.LANCZOS)
    if alpha < 255:
        a = ic.split()[3].point(lambda v: v * alpha // 255)
        ic.putalpha(a)
    x, y = xy(lon, lat)
    img.alpha_composite(ic, (int(x - size/2 + dx), int(y - size/2 + dy)))
    return x, y

# grid glyph: hanya darat (cek warna dasar bukan laut krem-biru pucat:
# laut di kanvas = krem terang nyaris seragam; pakai mask normandia+land via
# kecerahan SR: laut SR datar & terang) -> pakai rugged + elevasi proxy
placed = {"gunung": 0, "pohon": 0, "rawa": 0}
rng=np.random.default_rng(1204)
for lon in np.arange(-0.6, 2.6, 0.42):
    for lat in np.arange(48.55, 50.05, 0.32):
        lon=float(lon+rng.uniform(-0.09,0.09)); lat=float(lat+rng.uniform(-0.07,0.07))
        x, y = xy(lon, lat)
        if not (30 < x < 1250 and 30 < y < 690):
            continue
        patch = sr_patch(lon, lat)
        if patch.size == 0:
            continue
        rugged = patch.std(); mean = patch.mean()
        # mask darat: laut kanvas = krem pucat tak jenuh; darat wash jenuh/hijau
        rgb = img.convert('RGB')
        def laut(px_, py_):
            px = rgb.getpixel((max(0,min(1279,int(px_))), max(0,min(719,int(py_)))))
            return max(px) - min(px) < 28 and px[0] > 205
        if laut(x, y) or laut(x-26, y-20) or laut(x+26, y-20) or laut(x-26, y+20) or laut(x+26, y+20):
            continue
        # jauh dari kota ikon utama agar tidak tabrakan
        if min(math.hypot(x-a, y-b) for a, b in
               [xy(1.42,49.24), xy(1.10,49.44), xy(2.35,48.86), xy(-0.37,49.18)]) < 85:
            continue
        if rugged > 14:      # sel kasar -> gunung/bukit
            paste_icon("gunung.png", lon, lat, 40, alpha=120); placed["gunung"] += 1
        elif 49.3 < lat < 49.58 and -0.05 < lon < 0.4 and rugged < 7:  # dataran rendah muara/pesisir
            paste_icon("rawa.png", lon, lat, 44, alpha=110); placed["rawa"] += 1
        elif rugged < 9 and lat < 49.15:  # dataran rendah selatan -> pohon klaster
            paste_icon("pohon.png", lon, lat, 36, alpha=130); placed["pohon"] += 1
print("glyph termasking:", placed)

d = ImageDraw.Draw(img)
def font(sz, bold=False):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if bold else \
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
    return ImageFont.truetype(p, sz)

def label(lon, lat, text, dx=34, dy=-14, sz=25):
    x, y = xy(lon, lat)
    d.text((x+dx+2, y+dy+2), text, font=font(sz, True), fill=(243,231,205,220))
    d.text((x+dx, y+dy), text, font=font(sz, True), fill=(59,42,28,255))

# border sub-polity (provinsi/kabupaten 1204 Cliopatria): tinta tipis,
# hierarki di bawah border pihak; hanya skala taktis/regional
SUB = ["County of Blôis","County of Boulogne","County of Champagne",
       "County of Flanders","County of Nevers","County of Vermandois"]
for name in SUB:
    for poly in R.CLIO.get(("__all1204__", name), []):
        ring = poly[0]
        pts = [xy(float(a), float(b)) for a, b in ring]
        if len(pts) > 2:
            d.line(pts + [pts[0]], fill=(59,42,28,150), width=2, joint="curve")
print("border sub-polity:", SUB)

# cincin aktif Gaillard
gx, gy = xy(1.42, 49.24)
d.ellipse([gx-42, gy-42, gx+42, gy+42], outline=(243,231,205,255), width=7)
d.ellipse([gx-42, gy-42, gx+42, gy+42], outline=(59,42,28,255), width=3)
paste_icon("kepungan.png", 1.42, 49.24, 190, dx=-30)          # tombak menghadap kastel
paste_icon("kastel.png", 1.42, 49.24, 66)
label(1.42, 49.24, "Château Gaillard", dx=52, dy=-52)
paste_icon("kota.png", 1.10, 49.44, 54); label(1.10, 49.44, "Rouen", dx=-118, dy=-16)
paste_icon("ibu-kota.png", 2.35, 48.86, 56); label(2.35, 48.86, "Paris", dx=36, dy=-14)
paste_icon("kota.png", -0.37, 49.18, 40); label(-0.37, 49.18, "Caen", dx=-86, dy=18, sz=22)
paste_icon("pelabuhan.png", 0.02, 49.55, 46)
paste_icon("kapal.png", -0.15, 49.72, 58)
paste_icon("pasukan.png", 1.75, 49.05, 92)
paste_icon("utusan.png", 1.95, 49.55, 72)
paste_icon("bintang-pertempuran.png", 0.62, 49.02, 46)

# legenda saat dibutuhkan (maks 3 baris)
lx, ly = 24, 720-24-118
d.rounded_rectangle([lx, ly, lx+330, ly+118], 12, fill=(38,30,22,225), outline=(201,150,58,255), width=2)
for i, (ic, tx) in enumerate([("kastel.png","Kastel dikepung"), ("kepungan.png","Kepungan"),
                              ("pasukan.png","Gerakan pasukan")]):
    icon = Image.open(os.path.join(IKON, ic)).resize((34, 34), Image.LANCZOS)
    img.alpha_composite(icon, (lx+14, ly+10+i*37))
    d.text((lx+58, ly+14+i*37), tx, font=font(21), fill=(243,231,205,255))
d.text((1280-150, 18), "Mar 1204", font=font(28, True), fill=(59,42,28,255))

img.convert("RGB").save(os.path.join(IKON, "lembar-seine-ikon-png.jpg"), quality=90)
print("lembar-seine-ikon-png.jpg")

# --- lembar kontak ikon + uji ukuran 24/44/64 ---
names = ["kastel","kota","ibu-kota","pelabuhan","bintang-pertempuran","kepungan",
         "pasukan","kapal","utusan","gunung","pohon","rawa"]
sheet = Image.new("RGB", (1280, 760), (243, 231, 205))
sd = ImageDraw.Draw(sheet)
for i, n in enumerate(names):
    col, row = i % 6, i // 6
    x0, y0 = 30 + col*208, 24 + row*330
    ic = Image.open(os.path.join(IKON, n + ".png"))
    sheet.paste(ic.resize((150, 150), Image.LANCZOS), (x0+24, y0), ic.resize((150,150), Image.LANCZOS))
    sd.text((x0+24, y0+158), n, font=font(22, True), fill=(59,42,28))
    for j, sz in enumerate((64, 44, 24)):
        small = ic.resize((sz, sz), Image.LANCZOS)
        sheet.paste(small, (x0+24+j*72, y0+196+(64-sz)), small)
    sd.text((x0+24, y0+268), "64   44   24 px", font=font(18), fill=(59,42,28))
sheet.save(os.path.join(IKON, "kontak-ikon-png.jpg"), quality=92)
print("kontak-ikon-png.jpg")
