#!/usr/bin/env python3
"""Lembar Seine v3 + frame pertempuran Gaillard v2.

Style disamakan dengan peta worldwide v4 / regional / renderer 2c:
- Font Alegreya (serif label wilayah) + Alegreya Sans (label kota,
  legenda, skala, keluarga tanggal). DejaVu BUKAN font produksi.
- INK (52,40,28), HALO (244,236,216): semua teks di peta ber-stroke
  halo (border font), bukan label pita berkotak kertas.
- Tanggal satu kanan atas gaya 2c: serif 40 + keluarga sans-bold 17
  + strip warna pihak.
- Legenda gaya rel worldwide: strip gelap (38,30,22), 3 baris
  Capital bintang emas (245,190,50) / City kotak biru (100,175,225)
  / Battle X merah (225,45,45), label krem Alegreya Sans Medium.
  Tanpa legenda berkotak kertas, tanpa "Approx. border".
- Bilah skala gaya regional: segmen INK/HALO, label sans-bold di atas
  ber-stroke halo.
- Logo kastel dll GEOMETRIK: cakram halo + isi warna pihak + glyph
  geometrik krem (sistem draw_city renderer 2c), bukan ukiran.
- Pasukan: formasi kotak-kotak kecil warna asal pihak, garis depan
  krem = arah hadap, satu panji bendera negara/kepala per formasi.
- Satu bahasa terrain: hillshade DEM saja, tanpa glyph pohon/gunung.
"""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

BASE = ".."
IKON = os.path.join(BASE, "ikon-peta-ukiran")
sys.path.insert(0, os.path.join(BASE, "peta/regional"))
sys.path.insert(0, IKON)
import render_peta_regional_uji90 as R
import buat_relief as BR

# ---- palet worldwide v4 / 2c ----
INK, HALO, PAPER = R.INK, R.HALO, R.PAPER
CREAM = (246, 239, 222); SUB_BG = (38, 30, 22); SEPIA = (110, 78, 48)
GOLD = (212, 160, 60); RED_PIN = (150, 20, 40)
BLUE = R.FRANCE_BLUE; WINE = R.ANGEVIN_WINE; TERRA = R.VENICE_TERRA
LEG_STAR, LEG_CITY, LEG_BATTLE = (245,190,50), (100,175,225), (225,45,45)

def font(px, kind="serif-bold"):
    return R.font(px, kind) if kind in ("serif-bold","serif","serif-italic","sans-bold") \
        else ImageFont.truetype(os.path.join(BASE,"peta/fonts/AlegreyaSans-Medium.ttf"), int(px))

def text_halo(d, xy, s, f, fill=INK, anchor="mm", sw=3):
    d.text(xy, s, font=f, fill=fill+(255,), anchor=anchor,
           stroke_width=sw, stroke_fill=HALO+(240,))

def draw_date(d, W, date_text, family, strip_col):
    """Persis draw_date renderer 2c (skala frame 1280)."""
    f = font(40)
    while d.textlength(date_text, font=f) > 300 and f.size > 24:
        f = font(f.size-4)
    x = W - 24
    text_halo(d, (x, 10), date_text, f, anchor="ra", sw=2)
    text_halo(d, (x, 62), family, font(17, "sans-bold"), anchor="ra", sw=2)
    fw = d.textlength(family, font=font(17, "sans-bold"))
    d.rectangle([x-fw, 86, x, 90], fill=strip_col+(255,))

def scale_bar(d, x, y, px, km):
    """Bilah skala regional: segmen INK/HALO, label sans-bold halo di atas."""
    d.rectangle([x, y, x+px/2, y+10], fill=INK+(230,))
    d.rectangle([x+px/2, y, x+px, y+10], fill=HALO+(230,), outline=INK+(230,), width=2)
    d.rectangle([x, y, x+px, y+10], outline=INK+(230,), width=2)
    for lab, xx in (("0", x), (str(km//2), x+px/2), (f"{km} km", x+px)):
        text_halo(d, (xx, y-8), lab, font(19, "sans-bold"), anchor="ms", sw=3)

def legend_dark(d, x, y, rows=("Capital","Castle / City","Battle")):
    """Legenda rel worldwide: strip gelap, simbol jenuh, label krem sans."""
    rh, w = 30, 176
    d.rectangle([x, y, x+w, y+rh*len(rows)+12], fill=SUB_BG+(242,))
    d.line([x, y, x+w, y], fill=SEPIA+(255,), width=2)
    for i, name in enumerate(rows):
        cy = y + 6 + rh*i + rh/2; cx = x + 24
        if name == "Capital":
            pts = []
            for k in range(10):
                r = 11 if k % 2 == 0 else 4.5
                a = -math.pi/2 + k*math.pi/5
                pts.append((cx+r*math.cos(a), cy+r*math.sin(a)))
            d.polygon(pts, fill=LEG_STAR+(255,), outline=(60,40,20,255))
        elif name.startswith("Castle"):
            d.ellipse([cx-11,cy-11,cx+11,cy+11], fill=RED_PIN+(255,),
                      outline=HALO+(255,), width=2)
            glyph(d, cx, cy, "kastel", 0.55)
        else:
            for s in (-1, 1):
                d.line([cx-9, cy-9*s, cx+9, cy+9*s], fill=LEG_BATTLE+(255,), width=5)
        d.text((x+48, cy), name, font=font(17, "sans-medium"),
               fill=CREAM+(255,), anchor="lm")
    return (x, y, x+w, y+rh*len(rows)+12)

def glyph(d, x, y, kind, s):
    """Glyph geometrik krem di cakram (sistem draw_icon_glyph 2c)."""
    c = CREAM+(255,); w = max(2, round(4*s))
    if kind == "kastel":  # dua menara + dinding + gerbang, siluet geometrik
        for dx in (-15, 8):
            d.rectangle([x+dx*s, y-10*s, x+(dx+7)*s, y+14*s], fill=c)
            for mx in (0, 4):
                d.rectangle([x+(dx+mx)*s, y-15*s, x+(dx+mx+3)*s, y-10*s], fill=c)
        d.rectangle([x-8*s, y-2*s, x+8*s, y+14*s], fill=c)
        for mx in (-8, -3, 2):
            d.rectangle([x+mx*s, y-7*s, x+(mx+3)*s, y-2*s], fill=c)
        d.rectangle([x-3.5*s, y+4*s, x+3.5*s, y+14*s], fill=RED_PIN+(255,))
    elif kind == "katedral":
        for dx in (-13, 5):
            d.rectangle([x+dx*s, y-8*s, x+(dx+8)*s, y+14*s], outline=c, width=w)
            d.polygon([(x+(dx-2)*s,y-8*s),(x+(dx+4)*s,y-17*s),(x+(dx+10)*s,y-8*s)], fill=c)
        d.rectangle([x-5*s, y+2*s, x+5*s, y+14*s], outline=c, width=w)
        d.polygon([(x-6*s,y+2*s),(x,y-14*s),(x+6*s,y+2*s)], fill=c)
        d.line([x, y-14*s, x, y-19*s], fill=c, width=w)
    elif kind == "jangkar":
        d.ellipse([x-5*s,y-16*s,x+5*s,y-6*s], outline=c, width=w)
        d.line([x,y-6*s,x,y+14*s], fill=c, width=w)
        d.line([x-11*s,y-1*s,x+11*s,y-1*s], fill=c, width=w)
        d.arc([x-14*s,y-3*s,x+14*s,y+18*s], 20, 160, fill=c, width=w)
        d.polygon([(x-14*s,y+5*s),(x-6*s,y+5*s),(x-13*s,y+13*s)], fill=c)
        d.polygon([(x+14*s,y+5*s),(x+6*s,y+5*s),(x+13*s,y+13*s)], fill=c)
    elif kind == "bintang":  # ibu kota = bintang emas legenda
        pts = []
        for k in range(10):
            r = (15 if k % 2 == 0 else 6.5)*s
            a = -math.pi/2 + k*math.pi/5
            pts.append((x+r*math.cos(a), y+r*math.sin(a)))
        d.polygon(pts, fill=LEG_STAR+(255,), outline=(60,40,20,255))
    elif kind == "kapal":  # layar segitiga geometrik
        d.polygon([(x-3*s,y-16*s),(x-3*s,y+6*s),(x+13*s,y+6*s)], fill=c)
        d.polygon([(x-6*s,y-10*s),(x-6*s,y+6*s),(x-16*s,y+6*s)], fill=c)
        d.polygon([(x-17*s,y+9*s),(x+17*s,y+9*s),(x+11*s,y+16*s),(x-11*s,y+16*s)], fill=c)
    else:  # menara kota: badan + crenelasi, bukan atap rumah
        d.rectangle([x-9*s,y-8*s,x+9*s,y+14*s], fill=c)
        for mx in (-9, -3, 3):
            d.rectangle([x+mx*s,y-14*s,x+(mx+4)*s,y-8*s], fill=c)
        d.rectangle([x-3*s,y+4*s,x+3*s,y+14*s], fill=RED_PIN+(255,))

def city_disc(d, x, y, col, kind, scale=1.0, ring=False):
    if ring:
        r = 36*scale
        d.ellipse([x-r,y-r,x+r,y+r], outline=INK+(255,), width=7)
        d.ellipse([x-r,y-r,x+r,y+r], outline=(250,244,224,255), width=4)
    rr = 22*scale
    d.ellipse([x-rr-2,y-rr-2,x+rr+2,y+rr+2], fill=HALO+(255,))
    d.ellipse([x-rr,y-rr,x+rr,y+rr], fill=col+(255,), outline=INK+(255,), width=3)
    glyph(d, x, y, kind, scale)

def plate(d, cx, cy, text):
    """Pelat aktif 2c: cokelat gelap, border emas, krem sans-bold 26."""
    f = font(26, "sans-bold"); tw = d.textlength(text, font=f)
    box = [cx-tw/2-12, cy-19, cx+tw/2+12, cy+19]
    d.rounded_rectangle(box, radius=7, fill=(34,26,18,235), outline=GOLD+(255,), width=2)
    d.text((cx, cy), text, font=f, fill=CREAM+(255,), anchor="mm")
    return box

def small_label(d, x, y, text, anchor="mm"):
    text_halo(d, (x, y), text, font(22, "sans-bold"), anchor=anchor, sw=3)

def spaced(d, cx, cy, text, size, spacing, fill, stroke):
    f = font(size); widths = [d.textlength(c, font=f) for c in text]
    total = sum(widths) + spacing*(len(text)-1); x = cx - total/2
    for c, wch in zip(text, widths):
        d.text((x, cy), c, font=f, fill=fill+(255,), anchor="lm",
               stroke_width=3, stroke_fill=stroke+(235,))
        x += wch + spacing

def troop_squares(d, cx, cy, ang_deg, color, emblem, cols=4, rows=3,
                  sq=13, gap=4, flag=True):
    """Formasi kotak-kotak kecil warna asal pihak; depan krem = arah
    hadap; satu panji bendera negara/kepala per formasi."""
    a = math.radians(ang_deg)
    ux, uy = math.cos(a), math.sin(a); vx, vy = -uy, ux
    depth = cols*sq + (cols-1)*gap; width = rows*sq + (rows-1)*gap
    for i in range(cols):          # i: belakang -> depan
        for j in range(rows):
            du = -depth/2 + i*(sq+gap) + sq/2
            dv = -width/2 + j*(sq+gap) + sq/2
            px, py = cx+ux*du+vx*dv, cy+uy*du+vy*dv
            pts = [(px+ux*dx+vx*dy, py+uy*dx+vy*dy)
                   for dx, dy in ((-sq/2,-sq/2),(sq/2,-sq/2),(sq/2,sq/2),(-sq/2,sq/2))]
            d.polygon(pts, fill=color+(255,), outline=INK+(255,))
    # garis depan krem di sisi hadap
    f0 = (cx+ux*(depth/2+3)+vx*(-width/2), cy+uy*(depth/2+3)+vy*(-width/2))
    f1 = (cx+ux*(depth/2+3)+vx*(width/2), cy+uy*(depth/2+3)+vy*(width/2))
    d.line([f0, f1], fill=CREAM+(255,), width=4)
    d.line([f0, f1], fill=INK+(120,), width=1)
    if flag:
        bx, by = cx, cy
        d.line([(bx,by),(bx,by-46)], fill=INK+(255,), width=3)
        d.polygon([(bx,by-46),(bx+44,by-40),(bx+44,by-20),(bx,by-24)],
                  fill=color+(255,), outline=INK+(255,))
        fx, fy = bx+22, by-33
        if emblem == "lili":
            d.polygon([(fx,fy-11),(fx+4,fy-1),(fx+2,fy+7),(fx-2,fy+7),(fx-4,fy-1)],
                      fill=(232,190,90,255))
            d.polygon([(fx-11,fy-5),(fx-4,fy+1),(fx-6,fy+7),(fx-10,fy+4)], fill=(232,190,90,255))
            d.polygon([(fx+11,fy-5),(fx+4,fy+1),(fx+6,fy+7),(fx+10,fy+4)], fill=(232,190,90,255))
            d.rectangle([fx-7,fy+8,fx+7,fy+11], fill=(232,190,90,255))
        else:
            for dy in (-7, 0, 7):
                d.ellipse([fx-10,fy+dy-3,fx+6,fy+dy+3], fill=(232,190,90,255))
                d.ellipse([fx+5,fy+dy-4,fx+12,fy+dy+2], fill=(232,190,90,255))

def ribbon_arrow(d, p0, p1, p2, w0=20, w1=8, col=TERRA):
    pts = [((1-t)**2*p0[0]+2*(1-t)*t*p1[0]+t*t*p2[0],
            (1-t)**2*p0[1]+2*(1-t)*t*p1[1]+t*t*p2[1])
           for t in np.linspace(0, 1, 60)]
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        j, k = min(i+1, 59), max(i-1, 0)
        dx, dy = pts[j][0]-pts[k][0], pts[j][1]-pts[k][1]
        L = math.hypot(dx, dy) or 1; w = (w0+(w1-w0)*i/59)/2
        left.append((x-dy/L*w, y+dx/L*w)); right.append((x+dy/L*w, y-dx/L*w))
    d.polygon(left+right[::-1], fill=col+(235,), outline=INK+(255,))
    (x, y), (px, py) = pts[-1], pts[-6]
    dx, dy = x-px, y-py; L = math.hypot(dx, dy) or 1; ux, uy = dx/L, dy/L
    d.polygon([(x+ux*20,y+uy*20),(x-uy*12,y+ux*12),(x+uy*12,y-ux*12)],
              fill=col+(255,), outline=INK+(255,))

def smooth(p, n=12):
    p = [p[0]]+list(p)+[p[-1]]; out = []
    for i in range(len(p)-3):
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(tuple(0.5*((2*p[i+1][k])+(-p[i][k]+p[i+2][k])*t+
                (2*p[i][k]-5*p[i+1][k]+4*p[i+2][k]-p[i+3][k])*t*t+
                (-p[i][k]+3*p[i+1][k]-3*p[i+2][k]+p[i+3][k])*t**3) for k in (0,1)))
    out.append(p[-2]); return out

def river(d, pts, w=6):
    sp = smooth(pts)
    d.line(sp, fill=INK+(150,), width=w+3, joint="curve")
    d.line(sp, fill=R.WATER_COL+(240,), width=w, joint="curve")

# ================= 1. Lembar Seine v3 (frame 470 km) =================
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
lum = np.asarray(relief.convert("L"), float)/255.0
factor = 1.0 + (lum-0.72)*1.15
arr = np.asarray(img, float)
m = (np.asarray(mask, float)/255.0)[..., None]
blended = np.clip(arr*factor[..., None], 0, 255)
out = arr*(1-m*0.92) + blended*(m*0.92)
out = out*0.88 + np.asarray(relief, float)*0.12*m
img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert("RGBA")
d = ImageDraw.Draw(img, "RGBA")

SUB = ["County of Blôis","County of Boulogne","County of Champagne",
       "County of Flanders","County of Nevers","County of Vermandois"]
for name in SUB:
    for poly in R.CLIO.get(("__all1204__", name), []):
        pts = [xy(float(a), float(b)) for a, b in poly[0]]
        if len(pts) > 2:
            d.line(pts+[pts[0]], fill=R.BORDER+(150,), width=2, joint="curve")

seine = [(0.05,49.44),(0.28,49.47),(0.48,49.42),(0.66,49.46),(0.86,49.40),
         (1.10,49.44),(1.25,49.33),(1.42,49.24),(1.55,49.20),(1.75,49.08),
         (1.95,48.98),(2.15,48.92),(2.35,48.86),(2.55,48.80)]
river(d, [xy(a,b) for a,b in seine], 6)

# label wilayah spaced serif caps gaya worldwide/regional
spaced(d, 330, 330, "NORMANDY", 34, 10, HALO, (70,20,30))
spaced(d, 1030, 560, "FRANCE", 34, 10, HALO, (20,44,110))
text_halo(d, (300, 120), "English Channel", font(24, "serif-italic"),
          fill=R.OCEAN_LBL, sw=3)

gx, gy = xy(1.417, 49.238)
ribbon_arrow(d, (880, 540), (856, 462), (788, 416))
for (bx, by) in [(796, 438), (844, 486), (884, 534)]:
    troop_squares(d, bx, by, -128, BLUE, "lili", cols=4, rows=3, sq=12, gap=4)
city_disc(d, gx, gy, RED_PIN, "kastel", scale=1.0, ring=True)
for sg in (-1,1):
    d.line([gx+30,gy+22-9*sg,gx+48,gy+22+9*sg], fill=LEG_BATTLE+(255,), width=5)
plate(d, gx+150, gy-64, "Château Gaillard")
d.line([(gx+26,gy-26),(gx+52,gy-52)], fill=INK+(220,), width=2)
# kepungan: busur kotak kecil di barat, menghadap kastel (tanpa glyph ukiran)
for k in range(9):
    a = math.radians(125 + k*14)
    px, py = gx+62*math.cos(a), gy+62*math.sin(a)
    troop_squares(d, px, py, math.degrees(a)+180, BLUE, "lili",
                  cols=1, rows=1, sq=11, gap=0, flag=False)

rx, ry = xy(1.099, 49.443)
city_disc(d, rx, ry, RED_PIN, "katedral", scale=0.8)
small_label(d, rx-34, ry, "Rouen", anchor="rm")
px_, py_ = xy(2.352, 48.857)
city_disc(d, px_, py_, BLUE, "bintang", scale=0.9)
small_label(d, px_+34, py_, "Paris", anchor="lm")
cx2, cy2 = xy(-0.370, 49.182)
city_disc(d, cx2, cy2, RED_PIN, "menara", scale=0.8)
small_label(d, cx2, cy2+40, "Caen")
hx, hy = xy(0.198, 49.509)
city_disc(d, hx, hy, RED_PIN, "jangkar", scale=0.7)
sx, sy = xy(-0.55, 49.85)
city_disc(d, sx, sy, BLUE, "kapal", scale=0.9)

draw_date(d, 1280, "Mar 1204", "England–France", BLUE)
legend_dark(d, 24, 720-24-102)
scale_bar(d, 950, 672, 100/470*1280, 100)
img.convert("RGB").save(os.path.join(IKON, "lembar-seine-v3-style-worldwide.jpg"), quality=92)
print("lembar-seine-v3-style-worldwide.jpg")

# ================= 2. Frame pertempuran Gaillard v2 (80 km) =================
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
factor = np.clip(1+1.1*(shade/math.sin(math.radians(45))-1), .45, 1.35)
arr = BR.tint(np.clip(elev, 0, None))*factor[:, :, None]
gyy, gxx = np.gradient(dem, dx_m, dx_m)
slope = np.sqrt(gxx**2+gyy**2)
ink = (np.clip((slope-.03)/.18, 0, 1)**.8*.5).astype(np.float32)
arr = arr*(1-ink[:, :, None]) + BR.SLOPE_INK*ink[:, :, None]
wash = np.zeros((H, W, 3), np.float32); alpha = np.zeros((H, W), np.float32)
east = lon_g > 1.52-(lat_g-49.05)*0.55+0.05*np.sin((lat_g-49.0)*22)
wash[~east] = WINE; wash[east] = BLUE; alpha[:] = .22
arr = arr*(1-alpha[:, :, None]) + wash*alpha[:, :, None]
img2 = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
img2 = img2.resize((1280, 720), Image.LANCZOS)
d = ImageDraw.Draw(img2, "RGBA")
def XY(lon, lat):
    x, y = xy2(lon, lat); return x/2, y/2

seine2 = [(1.66,49.03),(1.52,49.07),(1.47,49.13),(1.43,49.20),(1.40,49.25),
          (1.33,49.28),(1.20,49.30),(1.10,49.37),(1.04,49.44)]
river(d, [XY(a,b) for a,b in seine2], 8)
text_halo(d, (250, 150), "Seine", font(24, "serif-italic"), fill=R.OCEAN_LBL, sw=3)

gx, gy = XY(1.417, 49.238)
ribbon_arrow(d, (gx+300, gy+230), (gx+225, gy+155), (gx+82, gy+64), w0=18, w1=8)
for (bx, by) in [(gx+185, gy+135), (gx+240, gy+185), (gx+145, gy+195)]:
    troop_squares(d, bx, by, -140, BLUE, "lili", cols=4, rows=3, sq=13, gap=4)
for (bx, by) in [(gx-235, gy-30), (gx-205, gy+95)]:
    troop_squares(d, bx, by, 8, WINE, "macan", cols=4, rows=3, sq=13, gap=4)

city_disc(d, gx, gy, RED_PIN, "kastel", scale=1.25, ring=True)
for sg in (-1,1):
    d.line([gx+38,gy+30-10*sg,gx+58,gy+30+10*sg], fill=LEG_BATTLE+(255,), width=5)
plate(d, gx+185, gy-92, "Château Gaillard")
d.line([(gx+34,gy-34),(gx+70,gy-78)], fill=INK+(220,), width=2)
ax, ay = XY(1.402, 49.247)
small_label(d, ax-46, ay-30, "Les Andelys", anchor="rm")
d.line([(ax-40,ay-24),(ax-6,ay-4)], fill=INK+(200,), width=2)
d.ellipse([ax-5,ay-5,ax+5,ay+5], fill=INK+(255,), outline=HALO+(255,), width=2)

draw_date(d, 1280, "Mar 1204", "England–France", BLUE)
legend_dark(d, 24, 720-24-102)
scale_bar(d, 1040, 672, 10/80*1280, 10)
img2.convert("RGB").save(os.path.join(IKON, "frame-pertempuran-gaillard-v2-style-worldwide.jpg"), quality=92)
print("frame-pertempuran-gaillard-v2-style-worldwide.jpg")
