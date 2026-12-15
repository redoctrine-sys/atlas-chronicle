#!/usr/bin/env python3
"""Frame contoh zoom ke-4 PERTEMPURAN kepungan Gaillard ±80 km.
Hillshade DEM asli saja (tanpa glyph terrain), blok pasukan warna pihak
+ bendera heraldik negara/kepala, kastel, Seine."""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
import buat_relief as BR

IKON = os.path.dirname(os.path.abspath(__file__))
W, H = 2560, 1440
CLON, CLAT, WIDTH_KM = 1.417, 49.238, 80.0
LON_SPAN = WIDTH_KM / (111.32 * math.cos(math.radians(CLAT)))
LAT_SPAN = (WIDTH_KM * 9 / 16) / 110.57
LONS = CLON + (np.arange(W) + .5) / W * LON_SPAN - LON_SPAN / 2
LATS = CLAT + LAT_SPAN / 2 - (np.arange(H) + .5) / H * LAT_SPAN

def xy(lon, lat):
    return ((lon - (CLON - LON_SPAN/2)) / LON_SPAN * W,
            ((CLAT + LAT_SPAN/2) - lat) / LAT_SPAN * H)

mos, tx0, ty0, info = BR.load_mosaic()
lon_g, lat_g = np.meshgrid(LONS, LATS)
n = 256 * 2**BR.Z
px = (lon_g + 180) / 360 * n - tx0 * 256 - .5
r = np.radians(lat_g)
py = (1 - np.log(np.tan(r) + 1/np.cos(r)) / np.pi) / 2 * n - ty0 * 256 - .5
elev = ndimage.map_coordinates(mos, [py, px], order=1, mode="nearest")
dx_m = WIDTH_KM * 1000 / W
dem = ndimage.gaussian_filter(np.clip(elev, 0, None), 1.0)
shade = BR.hillshade(dem, dx_m, 3.5, multi=0.25)
factor = np.clip(1 + 1.1 * (shade / math.sin(math.radians(45)) - 1), .45, 1.35)
arr = BR.tint(np.clip(elev, 0, None)) * factor[:, :, None]
gy, gx = np.gradient(dem, dx_m, dx_m)
slope = np.sqrt(gx**2 + gy**2)
ink = (np.clip((slope - .03) / .18, 0, 1) ** .8 * .5).astype(np.float32)
arr = arr * (1 - ink[:, :, None]) + BR.SLOPE_INK * ink[:, :, None]

# wash pihak di atas relief: Angevin merah (barat/utara), Prancis biru (timur)
# batas kasar: garis timur Seine/Vexin; wash alpha rendah agar relief terbaca
wash = np.zeros((H, W, 3), np.float32); alpha = np.zeros((H, W), np.float32)
east = lon_g > 1.52 - (lat_g - 49.05) * 0.55 + 0.05*np.sin((lat_g-49.0)*22)
wash[~east] = (168, 52, 52); wash[east] = (52, 92, 158); alpha[:] = .24
arr = arr * (1 - alpha[:, :, None]) + wash * alpha[:, :, None]
img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
d = ImageDraw.Draw(img, "RGBA")
def font(sz, bold=False):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if bold else \
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
    return ImageFont.truetype(p, sz)

# Seine kurva halus mengikuti lembah
seine = [(1.66,49.03),(1.52,49.07),(1.47,49.13),(1.43,49.20),(1.40,49.25),
         (1.33,49.28),(1.20,49.30),(1.10,49.37),(1.04,49.44)]
pts = [xy(a,b) for a,b in seine]
def smooth(p, n=16):
    p=[p[0]]+p+[p[-1]]; out=[]
    for i in range(len(p)-3):
        for t in np.linspace(0,1,n,endpoint=False):
            out.append(tuple(.5*((2*p[i+1][k])+(-p[i][k]+p[i+2][k])*t+
                (2*p[i][k]-5*p[i+1][k]+4*p[i+2][k]-p[i+3][k])*t*t+
                (-p[i][k]+3*p[i+1][k]-3*p[i+2][k]+p[i+3][k])*t**3) for k in (0,1)))
    out.append(p[-2]); return out
sp = smooth(pts)
d.line(sp, fill=(59,42,28,170), width=22, joint="curve")
d.line(sp, fill=(92,138,164,240), width=16, joint="curve")
d.line(sp, fill=(152,192,206,210), width=5, joint="curve")
sx, sy = xy(1.16, 49.345)
d.text((sx-70, sy-64), "Seine", font=font(44, True), fill=(52,84,104,255))

def paste_icon(name, lon, lat, size):
    ic = Image.open(os.path.join(IKON, name)).resize((size, size), Image.LANCZOS)
    x, y = xy(lon, lat)
    img.alpha_composite(ic, (int(x-size/2), int(y-size*.90)))
    return x, y

def pin(lon, lat, r=9):
    x, y = xy(lon, lat)
    d.ellipse([x-r-3,y-r-3,x+r+3,y+r+3], fill=(243,231,205,255), outline=(59,42,28,255), width=3)
    d.ellipse([x-r,y-r,x+r,y+r], fill=(59,42,28,255))
    return x, y

def ribbon(cx, cy, text, sz=46):
    f = font(sz, True); tw = d.textlength(text, font=f)
    x0,y0,x1,y1 = cx-tw/2-26, cy, cx+tw/2+26, cy+sz+26
    d.polygon([(x0-22,y0+10),(x0,y0+10),(x0,y1-10),(x0-22,y1-10),(x0-8,(y0+y1)/2)],
              fill=(146,98,44,255), outline=(59,42,28,255))
    d.polygon([(x1+22,y0+10),(x1,y0+10),(x1,y1-10),(x1+22,y1-10),(x1+8,(y0+y1)/2)],
              fill=(146,98,44,255), outline=(59,42,28,255))
    d.rectangle([x0,y0,x1,y1], fill=(243,231,205,245), outline=(59,42,28,255), width=3)
    d.text((cx-tw/2, y0+11), text, font=f, fill=(59,42,28,255))
    return x0,y0,x1,y1

def troop_block(cx, cy, ang_deg, color, flag_color, emblem):
    """Kotak pasukan warna asal + bendera logo negara/kepala di tiang.
    emblem: 'lili' Prancis (biru/lili emas) atau 'macan' Angevin (merah/macan emas)."""
    a = math.radians(ang_deg)
    ux, uy = math.cos(a), math.sin(a); vx, vy = -uy, ux
    def P(du, dv): return (cx+ux*du+vx*dv, cy+uy*du+vy*dv)
    d.polygon([P(62,-28),P(62,28),P(-62,28),P(-62,-28)], fill=color+(255,), outline=(59,42,28,255))
    d.line([P(62,-28),P(62,28)], fill=(243,231,205,255), width=8)  # garis depan = arah hadap
    for du in (-22, 14):
        d.line([P(du,-28),P(du,28)], fill=(59,42,28,150), width=2)
    d.line([(cx,cy),(cx,cy-96)], fill=(59,42,28,255), width=6)
    d.polygon([(cx,cy-96),(cx+92,cy-84),(cx+92,cy-44),(cx,cy-52)],
              fill=flag_color+(255,), outline=(59,42,28,255))
    if emblem == "lili":
        fx, fy = cx+46, cy-70
        d.polygon([(fx,fy-24),(fx+9,fy-2),(fx+4,fy+14),(fx-4,fy+14),(fx-9,fy-2)], fill=(232,190,90,255))
        d.polygon([(fx-24,fy-10),(fx-8,fy+2),(fx-12,fy+14),(fx-22,fy+8)], fill=(232,190,90,255))
        d.polygon([(fx+24,fy-10),(fx+8,fy+2),(fx+12,fy+14),(fx+22,fy+8)], fill=(232,190,90,255))
        d.rectangle([fx-15,fy+15,fx+15,fy+21], fill=(232,190,90,255))
    else:  # tiga macan emas Angevin
        for i, dy in enumerate((-14, 0, 14)):
            fx, fy = cx+46, cy-70+dy
            d.ellipse([fx-20,fy-6,fx+14,fy+6], fill=(232,190,90,255))
            d.ellipse([fx+10,fy-8,fx+24,fy+4], fill=(232,190,90,255))

gx, gy = xy(1.417, 49.238)
# panah gerakan Prancis dari tenggara, di bawah blok
def arrow(p0,p1,p2):
    pts=[]
    for t in np.linspace(0,1,60):
        pts.append(((1-t)**2*p0[0]+2*(1-t)*t*p1[0]+t*t*p2[0],
                    (1-t)**2*p0[1]+2*(1-t)*t*p1[1]+t*t*p2[1]))
    left,right=[],[]
    for i,(x,y) in enumerate(pts):
        j=min(i+1,59); k=max(i-1,0); dx,dy=pts[j][0]-pts[k][0],pts[j][1]-pts[k][1]
        L=math.hypot(dx,dy) or 1; w=(34+(14-34)*i/59)/2
        left.append((x-dy/L*w,y+dx/L*w)); right.append((x+dy/L*w,y-dx/L*w))
    d.polygon(left+right[::-1], fill=(196,120,44,235), outline=(59,42,28,255))
    (x,y),(px,py)=pts[-1],pts[-6]; dx,dy=x-px,y-py; L=math.hypot(dx,dy) or 1
    ux,uy=dx/L,dy/L
    d.polygon([(x+ux*44,y+uy*44),(x-uy*26,y+ux*26),(x+uy*26,y-ux*26)],
              fill=(196,120,44,255), outline=(59,42,28,255))
arrow((gx+560,gy+430),(gx+430,gy+300),(gx+150,gy+120))

# pasukan Prancis biru berpanji lili, menghadap kastel (barat laut)
for (bx,by) in [(gx+330,gy+250),(gx+430,gy+340),(gx+250,gy+360)]:
    troop_block(bx,by,-140,(43,84,150),(43,84,150),"lili")
# pasukan Angevin merah berpanji macan di barat/utara, menghadap timur ke pengepung
for (bx,by) in [(gx-430,gy-60),(gx-380,gy+170)]:
    troop_block(bx,by,8,(168,52,52),(168,52,52),"macan")

# kastel aktif besar di titik persis + cincin
d.ellipse([gx-92,gy-92,gx+92,gy+92], outline=(243,231,205,255), width=14)
d.ellipse([gx-92,gy-92,gx+92,gy+92], outline=(59,42,28,255), width=5)
paste_icon("kastel.png", 1.417, 49.238, 204)
pin(1.417, 49.238, 9)
ribbon(gx+330, gy-250, "Château Gaillard", 50)
d.line([(gx+70,gy-70),(gx+120,gy-190)], fill=(59,42,28,220), width=4)
# Les Andelys kota kecil di kaki kastel
pin(1.402, 49.247, 7)
ribbon(gx-430, gy-330, "Les Andelys", 42)
d.line([(gx-24,gy-24),(gx-210,gy-270)], fill=(59,42,28,200), width=3)

d.text((W-360, 36), "Mar 1204", font=font(58, True), fill=(59,42,28,255))
# skala 10 km
sb = 10 / WIDTH_KM * W
d.rectangle([48,H-70,48+sb/2,H-52], fill=(59,42,28,255))
d.rectangle([48+sb/2,H-70,48+sb,H-52], fill=(243,231,205,255), outline=(59,42,28,255), width=2)
d.text((48, H-118), "0        5        10 km", font=font(34, True), fill=(59,42,28,255))
# legenda mini
lx, ly = 48, 48
d.rectangle([lx,ly,lx+560,ly+150], fill=(243,231,205,238), outline=(59,42,28,255), width=4)
troop_block(lx+110, ly+105, 0, (43,84,150), (43,84,150), "lili")
d.text((lx+210, ly+78), "Pasukan Prancis", font=font(40), fill=(59,42,28,255))

out = img.resize((1280,720), Image.LANCZOS).convert("RGB")
out.save(os.path.join(IKON, "frame-pertempuran-gaillard-80km.jpg"), quality=92)
print("frame-pertempuran-gaillard-80km.jpg", "elev", round(float(elev.min())), round(float(elev.max())))
