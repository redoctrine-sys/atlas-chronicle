#!/usr/bin/env python3
"""Frame+klip pertempuran Gaillard v15 INFO PERANG (Skipper 02:33: jalan/rute masuk, penyeberangan Seine, hutan/rawa bersumber)

Tanpa wash colour wilayah; border pihak putus-putus; topography/terrain
DEM ditonjolkan (tint hypsometric perkamen, hillshade kuat, tinta lereng,
kontur elevasi, tekstur stipple lereng landai TANPA klaim batas hutan —
hutan hanya bila sumber historis). Blok volume datar, perisai leader,
X kontak tanpa border putih, tanpa panah (zoom perang).

Basis v15-info-perang: — zoom perang TANPA panah.

Keputusan Skipper 2026-12-14 02:03 zoom perang tanpa panah, objek
bergerak, logo tempur saat bertemu. Koreksi 02:07: logo X TANPA border
putih/halo, dan simbol pasukan akhir kontak menempel dekat titik X
(sebelumnya formasi terdekat berhenti ~74 px dari pusat X).

- Skala pertempuran (±80 km): TIDAK ada panah/garis arah. Blok pasukan
  kotak-kotak kecil (volume, 1 blok = 1 kompi relatif) bergerak langsung
  menyusuri peta menuju titik kontak di tenggara cincin Gaillard.
- Saat blok pihak bertemu/menyentuh sasaran: logo tempur X merah muncul
  (pop + denyut cincin) di titik kontak, bukan sebelumnya.
- Regional/jarak jauh TIDAK diubah: tetap panah berwarna smooth ukuran
  Dandolo (L33(3)) — aturan ini hanya zoom perang.

Base peta sama persis frame v9 (hillshade DEM, wash palet tunggal,
simbol cakram geometrik, perisai wilayah, legenda/sakala/tanggal),
diambil dari buat_panah_paris_gaillard.py tanpa menggambar panahnya.
"""
import os, math, subprocess
import numpy as np
from PIL import Image, ImageDraw

IKON = "../ikon-peta-ukiran"
_src = open(os.path.join(IKON, "buat_panah_paris_gaillard.py")).read().splitlines(True)
# helper + palet (baris 1..517), lalu base pertempuran s.d. img2+XY (647..709)
exec("".join(_src[:517]))

# ---- base TANPA WASH: DEM ditonjolkan ----
exec("".join(_src[646:679]))  # W,H,xy2,elev,dem,shade,slope,elev_n,arr awal
# tint hypsometric lebih kontras: lembah sage pucat -> dataran perkamen -> tinggi tan/cokelat
_lo=np.array([186,192,154],float); _mid=np.array([232,220,188],float); _hi=np.array([168,138,98],float)
_t=np.clip(elev_n,0,1)[...,None]
arr=np.where(_t<0.5, _lo*(1-_t*2)+_mid*(_t*2), _mid*(1-(_t-0.5)*2)+_hi*((_t-0.5)*2)).astype(np.float32)
# hillshade kuat (multi-azimuth sudah di shade)
factor=np.clip(1+0.95*(shade/math.sin(math.radians(45))-1),0.55,1.32)
arr=arr*factor[:,:,None]
# tinta lereng lebih tegas
ink_slope=(np.clip((slope-.03)/.20,0,1)**.8*.42).astype(np.float32)
arr=arr*(1-ink_slope[:,:,None])+np.array([110,84,54],float)*ink_slope[:,:,None]
# kontur elevasi tiap 30 m (tepi pita elevasi terkuantisasi)
_band=np.floor(np.clip(dem,0,None)/30.0)
_edge=np.zeros_like(_band,bool); _edge[:,1:]|=_band[:,1:]!=_band[:,:-1]; _edge[1:,:]|=_band[1:,:]!=_band[:-1,:]
_edge=ndimage.binary_dilation(_edge,iterations=1)
_c=np.where(_edge,0.30,0.0).astype(np.float32)
arr=arr*(1-_c[:,:,None])+np.array([122,96,62],float)*_c[:,:,None]
# tekstur terrain: stipple di lereng landai/dataran rendah (tekstur, BUKAN batas hutan)
_rng=np.random.default_rng(1204)
_noise=_rng.random((H,W))
_tex=((slope>0.015)&(slope<0.14)&(elev>35)&(elev<190)&(_noise>0.986))
_tex=ndimage.binary_dilation(_tex,iterations=1)
_tc=np.where(_tex,0.35,0.0).astype(np.float32)
arr=arr*(1-_tc[:,:,None])+np.array([92,108,66],float)*_tc[:,:,None]
arr=paper_grade(arr,seed=1205)
img2=Image.fromarray(np.clip(arr,0,255).astype(np.uint8)).convert("RGBA").resize((1280,720),Image.LANCZOS)
def XY(lon,lat):
    x,y=xy2(lon,lat); return x/2,y/2
# border pihak Epte-Seine (garis putus-putus digambar di lapisan statis)
BORDER_LINE=[(1.66,49.442),(1.63,49.38),(1.58,49.32),(1.50,49.26),(1.48,49.20),(1.50,49.13),(1.55,49.07),(1.66,49.034)]  # digeser timur sungai agar putus-putus terbaca
def dashed(d,pts,col=(146,44,44),w=3,dash=13,gap=9):
    sp=smooth(pts,10); acc=0.0
    for a,b in zip(sp,sp[1:]):
        seg=math.hypot(b[0]-a[0],b[1]-a[1]); t0=0.0
        while t0<seg:
            phase=(acc+t0)%(dash+gap)
            step=min(seg-t0,(dash-phase) if phase<dash else (dash+gap-phase))
            if phase<dash:
                p1=(a[0]+(b[0]-a[0])*t0/seg,a[1]+(b[1]-a[1])*t0/seg)
                p2=(a[0]+(b[0]-a[0])*(t0+step)/seg,a[1]+(b[1]-a[1])*(t0+step)/seg)
                d.line([p1,p2],fill=HALO+(190,),width=w+3)
                d.line([p1,p2],fill=col+(235,),width=w)
            t0+=step
        acc+=seg


gx, gy = XY(1.417, 49.238)
ax, ay = XY(1.402, 49.247)
seine2 = [(1.66,49.03),(1.52,49.07),(1.47,49.13),(1.43,49.20),(1.40,49.25),
          (1.33,49.28),(1.20,49.30),(1.10,49.37),(1.04,49.44)]

# Koreksi Skipper 2026-12-14 02:21: blok pertempuran DATAR sejajar
# sumbu (tidak diputar miring/ortogonal/3D); jumlah blok = skala
# volume pasukan (1 blok = 1 kompi relatif). Tanpa panji miring.
def troop_squares(d, cx, cy, ang_deg, color, emblem, cols=4, rows=3,
                  sq=13, gap=4, flag=True):
    w = cols*sq + (cols-1)*gap
    h = rows*sq + (rows-1)*gap
    x0, y0 = cx-w/2, cy-h/2
    for i in range(cols):
        for j in range(rows):
            bx, by = x0+i*(sq+gap), y0+j*(sq+gap)
            d.rectangle([bx, by, bx+sq, by+sq], fill=color + (255,),
                        outline=INK + (255,), width=1)
    # garis depan krem di sisi menghadap lawan (biru ke barat, merah ke timur)
    fx = x0-4 if color == BLUE else x0+w+4
    d.line([(fx, y0), (fx, y0+h)], fill=HALO + (255,), width=4)

def tree_glyph(d, cx, cy, s=1.0, col=(74,96,58)):
    d.line([(cx, cy+7*s), (cx, cy+1*s)], fill=(92,70,44,255), width=max(2,int(3*s)))
    for dx,dy,r in [(0,-6,8),(-6,-1,6),(6,-1,6)]:
        d.ellipse([cx+(dx-r)*s, cy+(dy-r)*s, cx+(dx+r)*s, cy+(dy+r)*s],
                  fill=col+(215,), outline=INK+(200,), width=1)

def marsh_glyph(d, cx, cy, s=1.0):
    for dy in (-5,0,5):
        pts=[(cx-13*s+6.5*s*i, cy+dy*s+(2.2*s if i%2 else -2.2*s)) for i in range(5)]
        d.line(pts, fill=(70,110,118,235), width=max(2,int(2.4*s)), joint="curve")

def road_line(d, pts):
    sp=smooth(pts,12)
    d.line(sp, fill=HALO+(235,), width=8, joint="curve")
    d.line(sp, fill=(150,116,78,255), width=5, joint="curve")
    d.line(sp, fill=(196,164,112,255), width=2, joint="curve")
    return sp

def bridge_glyph(d, x0, x1, y):
    d.rectangle([x0,y-6,x1,y+6], fill=(168,132,88,255), outline=INK+(255,), width=2)
    n=max(3,int((x1-x0)//9))
    for i in range(1,n):
        x=x0+(x1-x0)*i/n
        d.line([(x,y-6),(x,y+6)], fill=INK+(220,), width=2)

def legend_paper(d, x, y):
    entries=[("block","1 block = 1 company"),("border","Border"),("road","Road"),
             ("bridge","Bridge"),("forest","Forest"),("marsh","Marsh"),
             ("castle","Castle / City"),("battle","Battle")]
    rh, w = 26, 216
    h = rh*len(entries) + 44
    d.rectangle([x, y, x+w, y+h], fill=PAPER + (246,), outline=INK + (255,), width=2)
    d.rectangle([x+4, y+4, x+w-4, y+h-4], outline=BORDER + (255,), width=1)
    text_halo(d, (x+w/2, y+20), "Legend", font(21), sw=2)
    d.line([(x+14, y+34), (x+w-14, y+34)], fill=BORDER + (255,), width=1)
    for i,(kind,name) in enumerate(entries):
        cy=y+44+rh*i+rh/2; cx=x+30
        if kind=="block":
            for j in range(3):
                bx=x+14+j*15
                d.rectangle([bx,cy-6,bx+12,cy+6],fill=BLUE+(255,),outline=INK+(255,),width=1)
        elif kind=="border":
            dashed(d,[(x+14,cy),(x+46,cy)],w=3,dash=8,gap=5)
        elif kind=="road":
            road_line(d,[(x+14,cy+4),(x+30,cy-3),(x+46,cy+3)])
        elif kind=="bridge":
            bridge_glyph(d,x+14,x+46,cy)
        elif kind=="forest":
            tree_glyph(d,cx,cy+2,0.95)
        elif kind=="marsh":
            marsh_glyph(d,cx,cy,0.95)
        elif kind=="capital":
            pts=[]
            for k in range(10):
                r=12 if k%2==0 else 5; a=-math.pi/2+k*math.pi/5
                pts.append((cx+r*math.cos(a),cy+r*math.sin(a)))
            d.polygon(pts,fill=LEG_STAR+(255,),outline=INK+(255,))
        elif kind=="castle":
            d.ellipse([cx-13,cy-13,cx+13,cy+13],fill=RED_PIN+(255,),outline=INK+(255,),width=2)
            glyph_disc(d,cx,cy,"kastel",0.52,RED_PIN)
        else:
            for sg in (-1,1):
                d.line([cx-10,cy-10*sg,cx+10,cy+10*sg],fill=LEG_BATTLE+(255,),width=5)
        d.text((x+(64 if kind=="block" else 58),cy),name,font=font(16,"sans-medium"),fill=INK+(255,),
               anchor="lm",stroke_width=2,stroke_fill=HALO+(255,))
    return (x,y,x+w,y+h)

# ---- lapisan statis (tanpa panah, tanpa blok, tanpa X) ----
base = img2.copy()
d = ImageDraw.Draw(base, "RGBA")
dashed(d, [XY(a, b) for a, b in BORDER_LINE])
river(d, [XY(a, b) for a, b in seine2], 14)
text_halo(d, (238, 142), "Seine", font(24, "serif-italic"), fill=OCEAN_LBL, sw=3)
compass(d, 86, 92, 32)
shield(d, 150, 300, 54, 68, NORM_WINE, "macan")
shield(d, 1136, 300, 54, 68, BLUE, "lili")
spaced(d, 398, 632, "NORMANDY", 27, 8)
spaced(d, 282, 218, "NORMANDY", 22, 7, alpha=165)
spaced(d, 1010, 180, "FRENCH VEXIN", 24, 6, alpha=190)
spaced(d, 1105, 500, "ILE-DE-FRANCE", 20, 4, alpha=190)  # digeser agar tak tertutup blok berangkat
city_disc(d, gx, gy, RED_PIN, "kastel", scale=1.25, ring=True)
shield(d, gx, gy-92, 40, 50, NORM_WINE, "macan")
ribbon_label(d, gx+205, gy-92, "Château Gaillard", size=26)
d.line([(gx+42, gy-66), (gx+88, gy-88)], fill=INK + (220,), width=2)
d.ellipse([ax-5, ay-5, ax+5, ay+5], fill=INK + (255,), outline=HALO + (255,), width=2)
ribbon_label(d, ax-132, ay-78, "Les Andelys", size=22)
d.line([(ax-58, ay-64), (ax-8, ay-18)], fill=INK + (200,), width=2)
date_cartouche(d, 1280, "Mar 1204", "England–France", BLUE)
# ---- INFO PERANG v15 (Skipper 02:33) ----
# Jalan/rute masuk: pendekatan darat dari dataran tenggara (lebih tinggi,
# jalur serangan satu-satunya menyusuri lidah tanah) + jalan tepi barat
# Seine ke Rouen. Garis jalan = koridor pendekatan, bukan klaim survei.
road_line(d, [XY(a,b) for a,b in [(1.90,49.045),(1.78,49.085),(1.68,49.105),(1.60,49.145),(1.545,49.175),(1.50,49.20),(1.462,49.218)]])
text_halo(d, (1042, 598), "Road from Paris", font(19,"serif-italic"), sw=3)
road_line(d, [XY(a,b) for a,b in [(1.388,49.255),(1.345,49.272),(1.28,49.292),(1.215,49.318),(1.16,49.352),(1.115,49.39),(1.07,49.42),(1.035,49.44)]])
text_halo(d, (205, 108), "Road to Rouen", font(19,"serif-italic"), sw=3)
ribbon_label(d, ax-132, ay-78, "Les Andelys", size=22)  # gambar ulang di atas jalan
# Penyeberangan Seine: jembatan Petit Andely -> benteng pulau (sistem
# pertahanan Richard: bourg fortifie, pont, chateau de l'ile, pancang).
_bx,_by=XY(1.428,49.212)
bridge_glyph(d, _bx-34, _bx+16, _by)
city_disc(d, _bx+30, _by, RED_PIN, "kastel", scale=0.58)
d.line([(_bx+42,_by-8),(_bx+96,_by-52)], fill=INK+(200,), width=2)
text_halo(d, (_bx+150, _by-76), "bridge + island fort", font(16,"serif-italic"), sw=3)
# Hutan Lyons (timur laut): hutan kerajaan/ducal abad pertengahan
# +-40.000 ha, mosaik futaie/taillis/lande/champ -> klaster pohon jarang,
# TANPA garis batas hutan persis. Pusat Lyons-la-Foret 1.475E 49.397N.
_rng_f=np.random.default_rng(1204)
_n_tree=0
for _ in range(95):
    tx=_rng_f.normal(810,175); ty=_rng_f.normal(90,50)
    if not (600<tx<1060 and 26<ty<178): continue
    if tx>950 and ty<150: continue          # plakat tanggal
    if abs(tx-1010)<150 and abs(ty-180)<26: continue  # label FRENCH VEXIN
    tree_glyph(d, tx, ty, float(_rng_f.uniform(0.6,0.9)))
    _n_tree+=1
text_halo(d, (838, 138), "Lyons Forest", font(21,"serif-italic"), sw=3)
print("pohon hutan Lyons:", _n_tree)
# Rawa dataran banjir di dalam kelokan Seine (barat daya kastel):
# sel DEM rendah+landai saja, glif gelombang, tanpa klaim batas historis.
_elev_s=np.asarray(Image.fromarray(np.clip(elev,0,255).astype(np.uint8)).resize((1280,720),Image.BILINEAR),float)
_slope_s=np.asarray(Image.fromarray((np.clip(slope,0,1)*255).astype(np.uint8)).resize((1280,720),Image.BILINEAR),float)/255
_rng_m=np.random.default_rng(77); _n_marsh=0
for _ in range(400):
    mx=_rng_m.normal(440,85); my=_rng_m.normal(490,70)
    if not (300<mx<640 and 350<my<600): continue
    if _elev_s[int(my),int(mx)]>38 or _slope_s[int(my),int(mx)]>0.045: continue
    marsh_glyph(d, mx, my, float(_rng_m.uniform(0.8,1.15))); _n_marsh+=1
    if _n_marsh>=24: break
text_halo(d, (452, 566), "marsh", font(17,"serif-italic"), fill=(70,110,118), sw=3)
print("glif rawa:", _n_marsh)
legend_paper(d, 26, 720-16-252)
scale_bar(d, 1040, 672, 10/80*1280, 10)
frame_border(d, 1280, 720)

# ---- formasi: (mulai, akhir, sudut hadap, warna, emblem) ----
# akhir kontak: tepi depan formasi biru terdekat ~18 px dari pusat X
# (pusat formasi 50 px dari X, kedalaman formasi 64 px -> depan 32 px)
BLUE_FORMS = [((gx+272, gy+192), (gx+104, gy+94)),
              ((gx+332, gy+238), (gx+190, gy+140)),
              ((gx+215, gy+258), (gx+120, gy+175))]
RED_FORMS = [((gx-335, gy-12), (gx-150, gy+2)),
             ((gx-288, gy+152), (gx-140, gy+104))]
CONTACT = (gx+64, gy+60)   # titik temu di tepi tenggara cincin kastel

def ease(t):
    return t*t*(3-2*t)  # smoothstep

def draw_battle_x(d, cx, cy, scale, pulse=0.0):
    """Logo tempur X merah TANPA border putih/halo (Skipper 02:07)."""
    if pulse > 0:
        r = 26 + 30*pulse
        a = int(200*(1-pulse))
        d.ellipse([cx-r, cy-r, cx+r, cy+r], outline=LEG_BATTLE + (a,), width=4)
    s = 17*scale
    for sg in (-1, 1):
        d.line([cx-s, cy-s*sg, cx+s, cy+s*sg], fill=LEG_BATTLE + (255,), width=int(8*scale))

# ---- perisai leader opsi C datar + nama menempel, TANPA garis penunjuk ----
# Skipper 2026-12-14 02:15: di klip pertempuran logo negara + leader
# (mis. Philip) tidak ada. Perisai heater melengkung datar 2D (bukan 3D,
# bukan ortogonal), emblem negara emas, pelat nama perkamen overlap tepi
# perisai. Sprite dibuat sekali (supersample 3x), mengikuti formasi terdepan.
def _bez(p0, p1, p2, p3, n=36):
    t = np.linspace(0, 1, n)[:, None]
    p = ((1-t)**3*np.array(p0) + 3*(1-t)**2*t*np.array(p1)
         + 3*(1-t)*t**2*np.array(p2) + t**3*np.array(p3))
    return [tuple(v) for v in p]

def _shield_path(cx, top, w, h):
    hw = w/2
    pts = _bez((cx-hw, top+0.10*h), (cx-hw*0.55, top-0.02*h),
               (cx+hw*0.55, top-0.02*h), (cx+hw, top+0.10*h))
    pts += _bez((cx+hw, top+0.10*h), (cx+hw*1.02, top+0.48*h),
                (cx+hw*0.62, top+0.82*h), (cx, top+h))
    pts += _bez((cx, top+h), (cx-hw*0.62, top+0.82*h),
                (cx-hw*1.02, top+0.48*h), (cx-hw, top+0.10*h))
    return pts

def leader_sprite(name, color, emblem, plate_side=1):
    """Sprite RGBA: perisai 42x54 + pelat nama menempel. Anchor = pusat perisai."""
    SS = 3
    f = font(18*SS, "sans-bold")
    probe = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    tw = probe.textlength(name, font=f)
    pw, ph = int(tw + 22*SS), 30*SS
    w, h = 42*SS, 54*SS
    W = w + pw - 4*SS + 4*SS
    H = h + 4*SS
    spr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(spr, "RGBA")
    cx = (2*SS + w/2) if plate_side > 0 else (W - 2*SS - w/2)
    top = 2*SS
    pts = _shield_path(cx, top, w, h)
    d.polygon(pts, fill=color + (255,))                 # isi DATAR
    mask = Image.new("L", spr.size, 0)
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    hatch = Image.new("RGBA", spr.size, (0, 0, 0, 0))
    hd = ImageDraw.Draw(hatch)
    for i in range(-4, 12):
        x = cx - w/2 + i*6*SS
        hd.line([x, top+h*0.55, x-12*SS, top+h], fill=INK + (42,), width=SS)
    hatch.putalpha(Image.fromarray(
        np.minimum(np.array(hatch.split()[3]), np.array(mask))))
    spr.alpha_composite(hatch)
    d = ImageDraw.Draw(spr, "RGBA")
    d.line(pts + [pts[0]], fill=INK + (255,), width=2*SS, joint="curve")
    inner = _shield_path(cx, top+5*SS, w-10*SS, h-11*SS)
    d.line(inner + [inner[0]], fill=HALO + (220,), width=SS, joint="curve")
    fx, fy, s = cx, top + h*0.44, SS
    if emblem == "lili":        # fleur-de-lis emas Prancis
        for dx, dy, rx, ry in [(0, -8, 4.5, 8), (-8, 0, 4, 6.5), (8, 0, 4, 6.5)]:
            d.ellipse([fx+(dx-rx)*s, fy+(dy-ry)*s, fx+(dx+rx)*s, fy+(dy+ry)*s],
                      fill=GOLD + (255,), outline=INK + (255,), width=max(1, SS//2))
        d.rectangle([fx-10*s, fy+7*s, fx+10*s, fy+10.5*s],
                    fill=GOLD + (255,), outline=INK + (255,), width=max(1, SS//2))
        d.polygon([(fx-4.5*s, fy+10.5*s), (fx+4.5*s, fy+10.5*s), (fx, fy+17*s)],
                  fill=GOLD + (255,), outline=INK + (255,))
    else:                       # tiga singa emas Angevin/Inggris
        for dy in (-12, 0, 12):
            d.ellipse([fx-13*s, fy+(dy-3.6)*s, fx+6*s, fy+(dy+3.6)*s],
                      fill=GOLD + (255,), outline=INK + (255,), width=max(1, SS//2))
            d.ellipse([fx+5*s, fy+(dy-4.6)*s, fx+14*s, fy+(dy+2.6)*s],
                      fill=GOLD + (255,), outline=INK + (255,), width=max(1, SS//2))
            d.line(_bez((fx-13*s, fy+dy*s), (fx-17*s, fy+(dy-6)*s),
                        (fx-15*s, fy+(dy-9)*s), (fx-11*s, fy+(dy-8)*s), 14),
                   fill=GOLD + (255,), width=int(2.2*s))
    px = cx + w/2 - 4*SS if plate_side > 0 else cx - w/2 + 4*SS - pw
    py = top + 7*SS
    d.rounded_rectangle([px, py, px+pw, py+ph], 5*SS,
                        fill=HALO + (255,), outline=INK + (255,), width=2*SS)
    d.text((px+pw/2, py+ph/2), name, font=f, fill=INK + (255,), anchor="mm")
    spr = spr.resize((W//SS, H//SS), Image.LANCZOS)
    return spr, (cx/SS, (top + h/2)/SS)

PHILIP_SPR, PHILIP_ANCHOR = leader_sprite("Philip", BLUE, "lili", plate_side=1)
ROGER_SPR, ROGER_ANCHOR = leader_sprite("Roger de Lacy", WINE, "macan", plate_side=-1)

def paste_leader(img, spr, anchor, cx, cy):
    img.alpha_composite(spr, (int(cx - anchor[0]), int(cy - anchor[1])))

def render(t):
    """t detik 0..6. Gerak 0,6-4,2 dtk; kontak+X mulai 4,2 dtk."""
    img = base.copy()
    d = ImageDraw.Draw(img, "RGBA")
    p = ease(min(max((t-0.6)/3.6, 0.0), 1.0))
    lead = {}
    for i, ((x0, y0), (x1, y1)) in enumerate(BLUE_FORMS):
        cx, cy = x0+(x1-x0)*p, y0+(y1-y0)*p
        if i == 0:
            lead["blue"] = (cx, cy)
        troop_squares(d, cx, cy, -140, BLUE, "lili",
                      cols=4, rows=3, sq=13, gap=4, flag=(i > 0))
    for i, ((x0, y0), (x1, y1)) in enumerate(RED_FORMS):
        cx, cy = x0+(x1-x0)*p, y0+(y1-y0)*p
        if i == 0:
            lead["red"] = (cx, cy)
        troop_squares(d, cx, cy, 8, WINE, "macan",
                      cols=4, rows=3, sq=13, gap=4, flag=(i > 0))
    # logo negara + leader menempel dekat formasi terdepan, tanpa garis
    bx, by = lead["blue"]
    paste_leader(img, PHILIP_SPR, PHILIP_ANCHOR, bx+24, by-82)
    rx, ry = lead["red"]
    paste_leader(img, ROGER_SPR, ROGER_ANCHOR, rx-30, ry+84)
    d = ImageDraw.Draw(img, "RGBA")
    if t >= 4.2:
        pop = min((t-4.2)/0.25, 1.0)
        scale = 0.4 + 0.6*ease(pop)
        pulse = ((t-4.2) % 1.2)/1.2 if t > 4.45 else 0.0
        draw_battle_x(d, CONTACT[0], CONTACT[1], scale, pulse)
    return img.convert("RGB")

# frame kunci + frame final v15-info-perang (sesudah kontak, X tampil penuh)
keys = [(0.0, "frame-pertempuran-gaillard-v15-info-perang-awal.png"),
        (2.4, "frame-pertempuran-gaillard-v15-info-perang-bergerak.png"),
        (5.0, "frame-pertempuran-gaillard-v15-info-perang-kontak.png")]
for t, name in keys:
    render(t).save(os.path.join(IKON, name))
    print(name, "t=", t)
render(5.0).save(os.path.join(IKON, "frame-pertempuran-gaillard-v15-info-perang-tanpa-panah.jpg"), quality=92)
print("frame-pertempuran-gaillard-v15-info-perang-tanpa-panah.jpg")

# lembar kontak 3 tahap
sheet = Image.new("RGB", (1280, 720*3//2 + 3*34), (244, 236, 216))
sd = ImageDraw.Draw(sheet)
caps = ["1 — TANPA WASH — BLOK BERANGKAT (tanpa panah)", "2 — OBJEK BLOK BERGERAK LANGSUNG",
        "3 — BERTEMU: LOGO TEMPUR X MUNCUL DI TITIK KONTAK"]
for i, (t, _) in enumerate(keys):
    fr = render(t).resize((1280, 720//2), Image.LANCZOS)
    y = i*(720//2 + 34)
    sd.text((12, y+6), caps[i], font=font(21, "sans-bold"), fill=INK)
    sheet.paste(fr, (0, y+34))
sheet.save(os.path.join(IKON, "kontak-pertempuran-gaillard-v15-info-perang-tanpa-panah.jpg"), quality=92)
print("kontak-pertempuran-gaillard-v15-info-perang-tanpa-panah.jpg", sheet.size)

# klip senyap 6 dtk 30 fps
out = os.path.join(IKON, "klip-pertempuran-gaillard-v15-info-perang-tanpa-panah.mp4")
ff = subprocess.Popen(["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                       "-s", "1280x720", "-r", "30", "-i", "-",
                       "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                       "-movflags", "+faststart", out],
                      stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                      stderr=subprocess.DEVNULL)
for i in range(180):
    ff.stdin.write(np.asarray(render(i/30)).tobytes())
ff.stdin.close(); ff.wait()
print("klip-pertempuran-gaillard-v15-info-perang-tanpa-panah.mp4 rc", ff.returncode,
      os.path.getsize(out), "bytes")

# ---- lembar perbandingan v14 vs v15 info perang ----
_old=Image.open(os.path.join(IKON,"frame-pertempuran-gaillard-v14-tanpa-wash-tanpa-panah.jpg")).convert("RGB")
_new=render(5.0)
_cmp=Image.new("RGB",(1280,720+40),(244,236,216))
_cd=ImageDraw.Draw(_cmp)
_cd.text((12,8),"TANPA WASH (v14)",font=font(21,"sans-bold"),fill=INK)
_cd.text((652,8),"+ JALAN/JEMBATAN/HUTAN/RAWA (v15)",font=font(21,"sans-bold"),fill=INK)
_cmp.paste(_old.resize((640,360),Image.LANCZOS),(0,40))
_cmp.paste(_new.resize((640,360),Image.LANCZOS),(640,40))
_cmp=_cmp.crop((0,0,1280,400))
_cmp.save(os.path.join(IKON,"perbandingan-gaillard-v14-vs-v15-info-perang.jpg"),quality=92)
print("perbandingan-gaillard-v14-vs-v15-info-perang.jpg")
