#!/usr/bin/env python3
"""Set image v8: Terrarium region/taktis/war, world SR_50M beda. v7: peta dasar TANPA label (SR_50M relief), DEM sama semua level,
border vektor Cliopatria smooth (supersample), map datar bukan 3D,
logo pohon vektor, still bawah kiri 560x315 kertas sobek."""
import json, math, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

ROOT=os.path.expanduser('~/workspace/produksi-1204')
OUT=os.path.join(ROOT,'review-image-v8-20261215'); os.makedirs(OUT,exist_ok=True)
W,H=1280,720; MAPW,MAPH=1120,623; SS=3
PAPER=(238,229,208); INK=(58,44,30)
SR=Image.open(os.path.join(ROOT,'peta/SR_50M/SR_50M.tif'))  # 10800x5400, -180..180, 90..-90, TANPA label
FONTS=os.path.join(ROOT,'peta/fonts')
def font(n,s): return ImageFont.truetype(os.path.join(FONTS,n),s)
F=lambda s: font('Alegreya.ttf',s); FS=lambda s: font('AlegreyaSans-Regular.ttf',s); FSB=lambda s: font('AlegreyaSans-Bold.ttf',s)

# --- border vektor Cliopatria tahun 1204 ---
_g=json.load(open(os.path.join(ROOT,'peta/cliopatria.geojson')))
POL=[]
for f in _g['features']:
    p=f['properties']
    if p.get('FromYear',9999)<=1204<=p.get('ToYear',-9999) and f.get('geometry'):
        POL.append((p.get('Name',''),f['geometry']))
print('polity 1204:',len(POL))
PALETTE=[(176,120,80),(120,150,110),(110,130,170),(180,160,90),(160,100,110),(100,160,150),(190,140,100),(140,120,170)]
def color_of(name):
    return PALETTE[sum(name.encode())%len(PALETTE)]

def proj(lon,lat,bbox,w=MAPW,h=MAPH):
    x0,y0,x1,y1=bbox
    return ((lon-x0)/(x1-x0)*w,(y1-lat)/(y1-y0)*h)

# --- DEM asli: AWS Terrain Tiles (terrarium), SUMBER SAMA semua level ---
# Tile zoom menyesuaikan skala (resolusi), datanya satu sumber; tanpa label.
import urllib.request, concurrent.futures
import numpy as np
from scipy import ndimage
DEMCACHE=os.path.join(ROOT,'peta/dem-v8')
def _tile_xy(lon,lat,z):
    n=2**z
    x=int((lon+180)/360*n)
    r=math.radians(max(-85,min(85,lat)))
    y=int((1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2*n)
    return max(0,min(n-1,x)),max(0,min(n-1,y))
def _fetch(args):
    z,x,y=args
    d=os.path.join(DEMCACHE,f'z{z}'); os.makedirs(d,exist_ok=True)
    path=os.path.join(d,f'{x}_{y}.png')
    if os.path.exists(path) and os.path.getsize(path)>100: return path
    url=f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png'
    req=urllib.request.Request(url,headers={'User-Agent':'produksi-1204-relief/1.0'})
    with urllib.request.urlopen(req,timeout=30) as resp: data=resp.read()
    open(path,'wb').write(data); return path
def dem_grid(bbox,z,w,h):
    """Elevasi (m) pada grid w x h, linear lon/lat sama dengan proj()."""
    x0,y0,x1,y1=bbox
    tx0,ty1=_tile_xy(x0,y0,z); tx1,ty0=_tile_xy(x1,y1,z)
    jobs=[(z,x,y) for y in range(ty0,ty1+1) for x in range(tx0,tx1+1)]
    with concurrent.futures.ThreadPoolExecutor(max_workers=16) as ex:
        paths=list(ex.map(_fetch,jobs))
    nx,ny=tx1-tx0+1,ty1-ty0+1
    mos=np.empty((ny*256,nx*256),np.float32)
    for (zz,x,y),path in zip(jobs,paths):
        a=np.asarray(Image.open(path).convert('RGB')).astype(np.float32)
        mos[(y-ty0)*256:(y-ty0+1)*256,(x-tx0)*256:(x-tx0+1)*256]=a[:,:,0]*256+a[:,:,1]+a[:,:,2]/256-32768
    lons=np.linspace(x0,x1,w); lats=np.linspace(y1,y0,h)
    n=256*2**z
    px=(lons+180)/360*n-tx0*256-0.5
    r=np.radians(np.clip(lats,-85,85))
    py=(1-np.log(np.tan(r)+1/np.cos(r))/np.pi)/2*n-ty0*256-0.5
    PX,PY=np.meshgrid(px,py)
    elev=ndimage.map_coordinates(mos,[PY,PX],order=1,mode='nearest')
    print('DEM',bbox,'z',z,'tiles',len(jobs),'elev maks',float(elev.max()))
    return elev
def terrain(bbox,z,exagg):
    """Hillshade multi-arah + tint hypsometric + tinta lereng dari DEM asli.
    Mengembalikan (RGB float 0..255, faktor bayangan, mask darat) ukuran 2x."""
    w,h=MAPW*2,MAPH*2
    elev=dem_grid(bbox,z,w,h)
    x0,y0,x1,y1=bbox
    dx_m=(x1-x0)*111320*math.cos(math.radians((y0+y1)/2))/w
    dy_m=(y1-y0)*110540/h
    sm=ndimage.gaussian_filter(np.maximum(elev,0),1.0)
    gy,gx=np.gradient(sm,dy_m,dx_m)
    gx,gy=gx*exagg,gy*exagg
    nx,ny,nz=-gx,gy,np.ones_like(gx)
    norm=np.sqrt(nx**2+ny**2+nz**2); nx,ny,nz=nx/norm,ny/norm,nz/norm
    shade=np.zeros_like(elev)
    for az in (315,270,0,225,45):
        wgt=0.55 if az==315 else 0.1125
        a=math.radians(az); alt=math.radians(45)
        lx,ly,lz=math.sin(a)*math.cos(alt),math.cos(a)*math.cos(alt),math.sin(alt)
        shade+=wgt*np.clip(nx*lx+ny*ly+nz*lz,0,1)
    factor=np.clip(0.42+1.05*shade,0.45,1.38)   # bayangan relief KUAT, terbaca
    slope=np.sqrt(gx**2+gy**2)/exagg
    ink=np.clip((slope-0.04)/0.30,0,1)*0.45       # tinta lereng sepia
    # tint hypsometric: rendah sage -> tan -> cokelat tinggi -> pucat puncak
    stops=[(0,(172,178,132)),(250,(196,186,138)),(800,(202,168,112)),
           (1800,(168,126,84)),(3200,(140,104,76)),(5200,(226,216,196))]
    base=np.zeros((h,w,3),np.float32)
    e=np.maximum(elev,0)
    for (e0,c0),(e1,c1) in zip(stops,stops[1:]):
        m=(e>=e0)&(e<e1); t=np.clip((e-e0)/max(e1-e0,1),0,1)[...,None]
        base[m]=(np.array(c0)*(1-t)+np.array(c1)*t)[m]
    base[e>=stops[-1][0]]=stops[-1][1]
    land=elev>0.5
    ocean=np.array((158,176,172),np.float32)
    base[~land]=ocean
    return base,factor,ink,land
def rings(geom):
    t=geom['type']; c=geom['coordinates']
    if t=='Polygon': yield c[0]
    elif t=='MultiPolygon':
        for poly in c: yield poly[0]
def clip_poly(pts,w,h,m=30):
    """Sutherland-Hodgman ke rect di luar kanvas; cegah artefak PIL dari
    koordinat poligon jauh di luar kanvas (garis vertikal gelap v8 awal)."""
    def clip_edge(poly,inside,inter):
        out=[]
        for a,b in zip(poly,poly[1:]+poly[:1]):
            if inside(b):
                if not inside(a): out.append(inter(a,b))
                out.append(b)
            elif inside(a): out.append(inter(a,b))
        return out
    def ix(x):
        return lambda a,b:(x,a[1]+(b[1]-a[1])*(x-a[0])/((b[0]-a[0]) or 1e-9))
    def iy(y):
        return lambda a,b:(a[0]+(b[0]-a[0])*(y-a[1])/((b[1]-a[1]) or 1e-9),y)
    poly=pts
    for inside,inter in [(lambda q:q[0]>=-m,ix(-m)),(lambda q:q[0]<=w+m,ix(w+m)),
                         (lambda q:q[1]>=-m,iy(-m)),(lambda q:q[1]<=h+m,iy(h+m))]:
        poly=clip_edge(poly,inside,inter)
        if not poly: break
    return poly

def basemap(bbox,z,exagg,wash_alpha=110,border=True,only=None):
    """Wash wilayah DI BAWAH bayangan relief: topo tetap terbaca di semua level."""
    base,factor,ink,land=terrain(bbox,z,exagg)
    h,w=base.shape[:2]
    # wash: warna opak (replace) + mask alpha terpisah; JANGAN blend di atas
    # transparan (RGB ter-premultiply gelap, alpha menumpuk di poligon tumpang tindih)
    ov=Image.new('RGB',(w,h),(0,0,0)); d=ImageDraw.Draw(ov)
    mk=Image.new('L',(w,h),0); dm=ImageDraw.Draw(mk)
    for name,geom in POL:
        if only and name not in only: continue
        for ring in rings(geom):
            pts=[proj(lon,lat,bbox,w,h) for lon,lat in ring]
            if len(pts)<3: continue
            xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
            if max(xs)<0 or min(xs)>w or max(ys)<0 or min(ys)>h: continue
            if max(xs)-min(xs)>w*1.2: continue
            for _ in range(2):
                sm=[]
                for a,b in zip(pts,pts[1:]+pts[:1]):
                    sm.append((a[0]*0.75+b[0]*0.25,a[1]*0.75+b[1]*0.25))
                    sm.append((a[0]*0.25+b[0]*0.75,a[1]*0.25+b[1]*0.75))
                pts=sm
            cp=clip_poly(pts,w,h)
            if len(cp)>=3: d.polygon(cp,fill=color_of(name)); dm.polygon(cp,fill=wash_alpha)
    ova=np.asarray(ov).astype(np.float32)
    a=(np.asarray(mk).astype(np.float32)[:,:,None]/255.0)*land[...,None]
    img=base*(1-a)+ova*a
    img=img*factor[...,None]                       # relief di ATAS wash
    img=img*(1-ink[...,None])+np.array((96,70,44),np.float32)*ink[...,None]
    out=Image.fromarray(np.clip(img,0,255).astype(np.uint8))
    # border vektor di atas, supersample
    bd=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(bd)
    if border:
        for name,geom in POL:
            if only and name not in only: continue
            for ring in rings(geom):
                pts=[proj(lon,lat,bbox,w,h) for lon,lat in ring]
                if len(pts)<3: continue
                xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
                if max(xs)<0 or min(xs)>w or max(ys)<0 or min(ys)>h: continue
                if max(xs)-min(xs)>w*1.2: continue
                for _ in range(2):
                    sm=[]
                    for aa,bb in zip(pts,pts[1:]+pts[:1]):
                        sm.append((aa[0]*0.75+bb[0]*0.25,aa[1]*0.75+bb[1]*0.25))
                        sm.append((aa[0]*0.25+bb[0]*0.75,aa[1]*0.25+bb[1]*0.75))
                    pts=sm
                cp=clip_poly(pts,w,h)
                if len(cp)>=3: d.line(cp+[cp[0]],fill=(66,48,32,235),width=3)
    out=Image.alpha_composite(out.convert('RGBA'),bd).convert('RGB')
    out=out.resize((MAPW,MAPH),Image.LANCZOS)
    return out.filter(ImageFilter.UnsharpMask(radius=2,percent=70,threshold=2))

def basemap_world(bbox,wash_alpha=70):
    """World beda dari region/taktis/war: SR_50M relief polos (v7), wash+border vektor."""
    x0,y0,x1,y1=bbox; w,h=MAPW*SS,MAPH*SS
    px=lambda lon:(lon+180)/360*10800; py=lambda lat:(90-lat)/180*5400
    crop=SR.crop((int(px(x0)),int(py(y1)),int(px(x1)),int(py(y0)))).resize((w,h),Image.LANCZOS)
    crop=ImageOps.autocontrast(crop,cutoff=0.5)
    lut=[]
    for i in range(256):
        t=i/255; lut+=[int(150+88*t),int(128+101*t),int(96+112*t)]
    img=crop.convert('RGB'); img.putdata([tuple(lut[v*3:v*3+3]) for v in crop.getdata()])
    img=Image.blend(Image.new('RGB',(w,h),(226,214,188)),img,0.75).convert('RGBA')
    ov=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(ov)
    for name,geom in POL:
        for ring in rings(geom):
            pts=[proj(lon,lat,bbox,w,h) for lon,lat in ring]
            if len(pts)<3: continue
            xs=[q[0] for q in pts]
            if max(xs)-min(xs)>w*1.2: continue
            for _ in range(2):
                sm=[]
                for aa,bb in zip(pts,pts[1:]+pts[:1]):
                    sm.append((aa[0]*0.75+bb[0]*0.25,aa[1]*0.75+bb[1]*0.25))
                    sm.append((aa[0]*0.25+bb[0]*0.75,aa[1]*0.25+bb[1]*0.75))
                pts=sm
            cp=clip_poly(pts,w,h)
            if len(cp)<3: continue
            d.polygon(cp,fill=color_of(name)+(wash_alpha,))
            d.line(cp+[cp[0]],fill=(70,52,36,235),width=2*SS)
    img=Image.alpha_composite(img,ov).resize((MAPW,MAPH),Image.LANCZOS)
    return img.filter(ImageFilter.UnsharpMask(radius=2,percent=80,threshold=2)).convert('RGB')

def torn(draw,box,fill=(246,240,224),seed=7):
    random.seed(seed); x0,y0,x1,y1=[int(v) for v in box]; pts=[]
    for x in range(x0,x1,26): pts.append((x,y0+random.randint(-3,3)))
    for y in range(y0,y1,26): pts.append((x1+random.randint(-3,3),y))
    for x in range(x1,x0,-26): pts.append((x,y1+random.randint(-3,3)))
    for y in range(y1,y0,-26): pts.append((x0+random.randint(-3,3),y))
    draw.polygon([(p[0]+4,p[1]+5) for p in pts],fill=(90,70,50))
    draw.polygon(pts,fill=fill)
    return pts

def tag(img,xy,text,col=(120,60,40)):
    d=ImageDraw.Draw(img); f=FSB(17); tw=d.textlength(text,font=f)
    x,y=xy; torn(d,(x,y,x+int(tw)+38,y+32),seed=len(text))
    d.ellipse([x+8,y+11,x+18,y+21],fill=col)
    d.text((x+23,y+6),text,font=f,fill=INK)

def pin(img,xy,label=None,col=(170,40,30)):
    d=ImageDraw.Draw(img); x,y=xy
    d.ellipse([x-9,y-9,x+9,y+9],fill=col,outline=(255,248,230),width=3)
    d.ellipse([x-3,y-3,x+3,y+3],fill=(255,248,230))
    if label: tag(img,(x+14,y-16),label,col)

def pine(d,x,y,s=1.0,col=(46,92,52)):
    """Logo pohon pinus vektor rapi."""
    d.rectangle([x-2*s,y+16*s,x+2*s,y+26*s],fill=(101,67,33))
    for i,(w,yy) in enumerate([(22,14),(17,4),(11,-6)]):
        d.polygon([(x-w*s,y+yy*s),(x+w*s,y+yy*s),(x,y+(yy-16)*s)],fill=col)
def forest(img,pts,s=1.0):
    d=ImageDraw.Draw(img)
    for x,y in pts: pine(d,x,y,s)

def shield(img,xy,c1,c2,label=None):
    d=ImageDraw.Draw(img); x,y=xy; w,h=34,42
    pts=[(x,y),(x+w,y),(x+w,y+h*0.55),(x+w/2,y+h),(x,y+h*0.55)]
    d.polygon(pts,fill=c1,outline=(60,44,28),width=2)
    d.polygon([(x+w/2,y),(x+w,y),(x+w,y+h*0.55),(x+w/2,y+h)],fill=c2)
    if label: d.text((x+w+6,y+10),label,font=FSB(16),fill=INK)

def legend(img,lines):
    d=ImageDraw.Draw(img); w=300; h=26*len(lines)+18
    torn(d,(18,MAPH-h-14,18+w,MAPH-14),seed=3)
    for i,(sym,txt) in enumerate(lines):
        y=MAPH-h-14+12+i*26
        if sym=='x': d.text((34,y-4),'✕',font=FSB(20),fill=(170,40,30))
        elif sym=='arrow': d.line([(32,y+10),(58,y+10)],fill=(170,40,30),width=4); d.polygon([(58,y+4),(70,y+10),(58,y+16)],fill=(170,40,30))
        elif sym=='block': d.rectangle([34,y+2,58,y+16],fill=(90,110,170),outline=INK)
        elif sym=='pine': pine(d,46,y+2,0.55)
        d.text((80,y),txt,font=FS(16),fill=INK)

def frame(mapimg,year='1204',subtitle=''):
    img=Image.new('RGB',(W,H),(38,30,22))
    img.paste(mapimg,(0,0))
    d=ImageDraw.Draw(img)
    d.rectangle([MAPW,0,W,MAPH],fill=(52,42,30))
    d.text((MAPW+18,24),year,font=F(44),fill=(240,226,196))
    for i,yy in enumerate(range(110,MAPH-30,44)):
        d.ellipse([MAPW+24,yy,MAPW+36,yy+12],fill=(210,180,120) if i==2 else (120,104,80))
        d.line([(MAPW+30,yy+12),(MAPW+30,yy+44)],fill=(120,104,80),width=2)
    d.rectangle([0,MAPH,W,H],fill=(20,16,12))
    if subtitle:
        tw=d.textlength(subtitle,font=FS(24)); d.text(((W-tw)/2,MAPH+34),subtitle,font=FS(24),fill=(245,240,228))
    return img

def still_panel(img,path,caption):
    """Still bawah kiri 560x315, kertas sobek semua, tanpa garis border."""
    st=Image.open(path).convert('RGB')
    st=ImageOps.fit(st,(560,315),Image.LANCZOS)
    x,y=24,MAPH-315-18
    d=ImageDraw.Draw(img); torn(d,(x-10,y-10,x+570,y+325),seed=11)
    img.paste(st,(x,y))
    d=ImageDraw.Draw(img); torn(d,(x,y+315-38,x+int(d.textlength(caption,font=FSB(17)))+24,y+315),seed=5)
    d.text((x+12,y+315-32),caption,font=FSB(17),fill=INK)
    return img

def arrow(img,p1,p2,col=(170,40,30)):
    d=ImageDraw.Draw(img)
    for t in [i/40 for i in range(41)]:
        x=p1[0]+(p2[0]-p1[0])*t; y=p1[1]+(p2[1]-p1[1])*t-60*math.sin(math.pi*t)
        if int(t*40)%2==0: d.ellipse([x-3,y-3,x+3,y+3],fill=col)
    ang=math.atan2(p2[1]-(p2[1]-0),p2[0]-p1[0])
    d.polygon([(p2[0],p2[1]),(p2[0]-20,p2[1]-9),(p2[0]-20,p2[1]+9)],fill=col)

def save(img,name):
    img.save(os.path.join(OUT,name),quality=92); print(name)

MED=(-12,27,48,49); EUR=(-12,35,32,60)
# 1 world BEDA (keputusan Skipper): SR_50M cat-air v7, Terrarium hanya region/taktis/war
m=basemap_world((-170,-58,180,78),wash_alpha=70)
pin(m,proj(28.98,41.01,(-170,-58,180,78)),'CONSTANTINOPLE')
save(frame(m,'1204','The world, 1204.'),'01-zoom-world.jpg')
# 2 war Gaillard relief kuat 20
B=(0.2,48.7,2.8,49.9); m=basemap(B,11,5.0,wash_alpha=25)
d=ImageDraw.Draw(m)
for i in range(5): d.rectangle([430+i*8,300+i*26,486+i*8,318+i*26],fill=(90,110,170),outline=INK)
for i in range(4): d.rectangle([640-i*8,280+i*26,696-i*8,298+i*26],fill=(180,70,50),outline=INK)
forest(m,[(250,180),(300,210),(820,170),(880,220),(180,430),(930,430)],1.1)
pin(m,proj(1.42,49.24,B),'CHÂTEAU GAILLARD')
d.text((560,320),'✕',font=FSB(34),fill=(170,40,30))
legend(m,[('block','1 block = 1 company'),('x','contact'),('pine','forest')])
save(frame(m,'1204','The siege of Château Gaillard.'),'02-perang.jpg')
# 3 taktis relief 16, gaya lama dibuang
B=(-2,47.8,4,50.8); m=basemap(B,9,7,wash_alpha=55)
forest(m,[(180,330),(260,300),(760,190)],0.9)
pin(m,proj(1.1,49.44,B),'ROUEN'); pin(m,proj(2.35,48.86,B),'PARIS')
legend(m,[('pine','forest'),('arrow','march route')])
arrow(m,proj(2.35,48.86,B),proj(1.1,49.44,B))
save(frame(m,'1204','Normandy, 1204.'),'03-taktis.jpg')
# 4 region relief 12 pewarnaan wilayah
m=basemap(MED,6,16,wash_alpha=85)
for lon,lat,n in [(12.5,41.9,'ROME'),(28.98,41.01,'CONSTANTINOPLE'),(31.25,30.06,'CAIRO'),(35.2,31.77,'JERUSALEM'),(36.3,33.5,'DAMASCUS')]:
    pin(m,proj(lon,lat,MED),n)
save(frame(m,'1198','The Mediterranean world.'),'04-region.jpg')
# 5 peta+still bawah kiri 560x315, titik kanan, tanpa panah (bukan perjalanan)
m=basemap(EUR,6,16,wash_alpha=75)
pin(m,proj(12.5,41.9,EUR),'ROME')
img=frame(m,'1198','Innocent calls a crusade.')
img=still_panel(img,os.path.join(ROOT,'shotplan-still-per-blok-20261214/still-baru-blok01/still-b1-01-innocent-seruan.png'),'Rome, 1198 — Innocent III')
save(img,'05-peta-still.jpg')
# 6 peta+panah perjalanan Venesia->Zara
B=(8,40,24,47); m=basemap(B,8,10,wash_alpha=75)
pin(m,proj(12.34,45.44,B),'VENICE'); pin(m,proj(15.23,44.12,B),'ZARA')
arrow(m,proj(12.34,45.44,B),proj(15.23,44.12,B))
legend(m,[('arrow','fleet route')])
save(frame(m,'1202','The fleet sails to Zara.'),'06-peta-panah.jpg')
# 7 label bendera legenda
m=basemap(EUR,6,16,wash_alpha=75)
shield(m,(700,180),(170,40,30),(246,240,224),'HUNGARY')
shield(m,(430,300),(40,70,150),(220,180,60),'FRANCE')
pin(m,proj(15.23,44.12,EUR),'ZARA')
legend(m,[('pine','forest'),('arrow','journey only'),('x','battle contact')])
forest(m,[(250,150),(310,180)],0.9)
save(frame(m,'1204','Labels, shields, legend.'),'07-label-bendera-legenda.jpg')
# 8 prolog+still bawah kiri
m=basemap(MED,6,16,wash_alpha=85)
pin(m,proj(28.98,41.01,MED),'CONSTANTINOPLE')
img=frame(m,'1204','Constantinople falls.')
img=still_panel(img,os.path.join(ROOT,'peta/delacroix_flat.jpg'),'Delacroix — The Entry of the Crusaders')
save(img,'08-prolog-still.jpg')
# set gabungan
names=['01-zoom-world.jpg','02-perang.jpg','03-taktis.jpg','04-region.jpg','05-peta-still.jpg','06-peta-panah.jpg','07-label-bendera-legenda.jpg','08-prolog-still.jpg']
sheet=Image.new('RGB',(1280,1440),(38,30,22))
for i,n in enumerate(names):
    im=Image.open(os.path.join(OUT,n)).resize((640,360),Image.LANCZOS)
    sheet.paste(im,((i%2)*640,(i//2)*360))
sheet.save(os.path.join(OUT,'set-review-peta-v8-20261215.jpg'),quality=92)
print('done')
