#!/usr/bin/env python3
"""Set image v8: Terrarium region/taktis/war, world SR_50M beda. v7: peta dasar TANPA label (SR_50M relief), DEM sama semua level,
border vektor Cliopatria smooth (supersample), map datar bukan 3D,
logo pohon vektor, still bawah kiri 560x315 kertas sobek."""
import json, math, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

ROOT=os.path.expanduser('~/workspace/produksi-1204')
OUT=os.path.join(ROOT,'review-image-v11-20261215'); os.makedirs(OUT,exist_ok=True)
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
# Palet wash cat-air v4: warna pihak jenuh tapi translusen di atas kertas/relief.
PALETTE=[(176,132,72),(116,142,92),(92,116,158),(172,96,72),(148,104,128),(84,140,128),(190,150,84),(128,110,160),(160,84,84),(104,128,84)]
PARTY={'Kingdom of France':(34,74,168),'Angevin Empire':(128,26,46),
 'Byzantine Empire':(122,52,132),'Republic of Venice':(190,84,44),
 'Second Bulgarian Empire':(44,128,72),'Kingdom of Hungary':(52,120,76),
 'Holy Roman Empire':(176,138,72),'Ayyubid Sultanate':(196,148,52),
 'Sultanate of Rum':(64,128,120),'Almohad Caliphate':(184,104,44),
 'Kingdom of Georgia':(150,64,96),'Republic of Genoa':(70,110,150),
 'Papal States':(196,172,96),'Kingdom of Sicily':(172,120,52)}
# Vasal: wash sewarna tuan, densitas rendah, border putus-putus samar saja.
VASSAL={'County of Flanders':'Kingdom of France','County of Champagne':'Kingdom of France',
 'County of Blois':'Kingdom of France','County of Blôis':'Kingdom of France',
 'County of Boulogne':'Kingdom of France','County of Nevers':'Kingdom of France',
 'County of Vermandois':'Kingdom of France','County of Toulouse':'Kingdom of France',
 'Kingdom of Bohemia':'Holy Roman Empire','Kingdom of Arles':'Holy Roman Empire'}
# Duplikat nominal/subjek + Inggris di dalam Angevin: menggambarnya = border
# internal palsu terbaca modern. Border historis 1204 = Cliopatria slice
# 1202-1205, BUKAN border negara modern.
SKIP={'Kingdom of England'}
def color_of(name):
    if name in VASSAL: name=VASSAL[name]
    return PARTY.get(name,PALETTE[sum(name.encode())%len(PALETTE)])
def skip(name): return name.startswith('(') or name in SKIP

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
    base=base*0.62+np.array((238,229,208),np.float32)*0.38  # grade ke kertas v4
    land=elev>0.5
    ocean=np.array((238,229,208),np.float32)  # laut = kertas tanpa warna, seperti world v4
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


def _noise(shape,cell,rng):
    gh=max(2,shape[0]//cell+2); gw=max(2,shape[1]//cell+2)
    g=rng.normal(0,1,(gh,gw)).astype(np.float32)
    return ndimage.zoom(g,(shape[0]/gh,shape[1]/gw),order=1)[:shape[0],:shape[1]]
def wash_lay(arr,mask,col,density,seed,land=None):
    """Wash cat-air v4: tepi wobble, bloom densitas, granulasi, pooling
    pigmen gelap di tepi dalam. Border = tepi wash ini, BUKAN garis solid.
    Translussen: relief + kertas tetap tembus (nation colouring tetap wash)."""
    ys,xs=np.nonzero(mask)
    if len(xs)==0: return arr
    pad=28; y0,y1=max(0,ys.min()-pad),min(arr.shape[0],ys.max()+pad+1)
    x0,x1=max(0,xs.min()-pad),min(arr.shape[1],xs.max()+pad+1)
    m=mask[y0:y1,x0:x1].astype(np.float32); rng=np.random.default_rng(seed)
    soft=ndimage.gaussian_filter(m,2.2)
    wob=_noise(m.shape,64,rng)*0.7+_noise(m.shape,24,rng)*0.3
    band=4*soft*(1-soft)
    cov=np.clip((soft-0.5+0.16*wob*band)/0.11+0.5,0,1)
    cov=np.maximum(cov,0.22*ndimage.gaussian_filter(cov,1.6))
    bloom=_noise(m.shape,90,rng)*0.6+_noise(m.shape,36,rng)*0.4
    gran=ndimage.gaussian_filter(rng.normal(0,1,m.shape).astype(np.float32),1.0)
    edge=np.clip((1-ndimage.gaussian_filter(cov,3.0))/0.5,0,1)*cov  # pooling tepi
    a=np.clip(cov*density*(1+0.26*bloom+0.07*gran)+edge*density*0.55,0,0.92)
    if land is not None:
        a=a*ndimage.gaussian_filter(land[y0:y1,x0:x1].astype(np.float32),1.2)
    c=np.asarray(col,np.float32)*(1-0.30*edge[...,None])
    arr[y0:y1,x0:x1]=arr[y0:y1,x0:x1]*(1-a[...,None])+c*a[...,None]
    return arr
def polity_mask(geom,bbox,w,h):
    mk=Image.new('L',(w,h),0); dm=ImageDraw.Draw(mk); drew=False
    for ring in rings(geom):
        pts=[proj(lon,lat,bbox,w,h) for lon,lat in ring]
        if len(pts)<3: continue
        xs=[q[0] for q in pts]; ys=[q[1] for q in pts]
        if max(xs)<0 or min(xs)>w or max(ys)<0 or min(ys)>h: continue
        for _ in range(2):  # Chaikin 0,75/0,25
            sm=[]
            for aa,bb in zip(pts,pts[1:]+pts[:1]):
                sm.append((aa[0]*0.75+bb[0]*0.25,aa[1]*0.75+bb[1]*0.25))
                sm.append((aa[0]*0.25+bb[0]*0.75,aa[1]*0.25+bb[1]*0.75))
            pts=sm
        cp=clip_poly(pts,w,h)
        if len(cp)>=3: dm.polygon(cp,fill=255); drew=True
    return (np.asarray(mk)>0) if drew else None
def dashed_ring(d,pts,fill,width=2,dash=13,gap=10):
    pts=pts+[pts[0]]; acc=0.0
    for a,b in zip(pts,pts[1:]):
        seg=math.hypot(b[0]-a[0],b[1]-a[1]); t=0.0
        while t<seg:
            step=min(dash if (acc//(dash+gap))%2==0 else gap,seg-t)
            if (acc%(dash+gap))<dash:
                p1=(a[0]+(b[0]-a[0])*t/seg,a[1]+(b[1]-a[1])*t/seg)
                t2=min(t+step,seg)
                p2=(a[0]+(b[0]-a[0])*t2/seg,a[1]+(b[1]-a[1])*t2/seg)
                d.line([p1,p2],fill=fill,width=width)
            acc+=step; t+=step
def nation_wash(img,bbox,w,h,density,land=None,only=None):
    """Semua nation colouring = wash cat-air v4, urut wilayah besar dulu,
    vasal terakhir sewarna tuan redup. Tanpa garis border politik solid."""
    items=[]
    for name,geom in POL:
        if skip(name) or (only and name not in only): continue
        m=polity_mask(geom,bbox,w,h)
        if m is not None and m.sum()>40: items.append((name,m))
    items.sort(key=lambda kv:(kv[0] in VASSAL,-kv[1].sum()))
    for name,m in items:
        dens=density*(0.55 if name in VASSAL else 1.0)
        img=wash_lay(img,m,color_of(name),dens,2000+sum(name.encode())%500,land)
    return img,items

def basemap(bbox,z,exagg,wash_alpha=110,border=True,only=None):
    """DEM Terrarium + nation wash cat-air v4 DI BAWAH bayangan relief.
    Border historis 1204 (Cliopatria) tampil sebagai tepi wash ber-pooling,
    bukan garis solid modern; vasal putus-putus samar; pantai sepia lembut."""
    base,factor,ink,land=terrain(bbox,z,exagg)
    h,w=base.shape[:2]
    density=min(0.44,wash_alpha/255*1.05)
    img,items=nation_wash(base.copy(),bbox,w,h,density,land,only)
    img=img*factor[...,None]                       # relief di ATAS wash
    img=img*(1-ink[...,None])+np.array((96,70,44),np.float32)*ink[...,None]
    img[~land]=np.array((238,229,208),np.float32)  # laut kertas, relief tidak memutihkan
    # pantai lembut: pita sepia translusen mengikuti mask darat, bukan garis hitam
    er=ndimage.binary_erosion(land,iterations=2)
    coast=ndimage.gaussian_filter((land&~er).astype(np.float32),1.4)*0.30
    img=img*(1-coast[...,None])+np.array((96,84,70),np.float32)*coast[...,None]
    # granulasi kertas
    rng=np.random.default_rng(1204)
    img=img*(1+0.022*ndimage.gaussian_filter(rng.normal(0,1,(h,w)).astype(np.float32),0.8)[...,None])
    out=Image.fromarray(np.clip(img,0,255).astype(np.uint8)).convert('RGBA')
    if border:  # hanya vasal/provinsi: putus-putus samar (hierarki v4)
        bd=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(bd)
        for name,geom in POL:
            if skip(name): continue
            for ring in rings(geom):
                pts=[proj(lon,lat,bbox,w,h) for lon,lat in ring]
                if len(pts)<3: continue
                xs=[q[0] for q in pts]
                if max(xs)<0 or min(xs)>w or max(xs)-min(xs)>w*1.2: continue
                cp=clip_poly(pts,w,h)
                if len(cp)>=3: dashed_ring(d,cp,(110,92,72,150 if name in VASSAL else 80),width=2,dash=16,gap=11)
        out=Image.alpha_composite(out,bd)
    out=out.convert('RGB').resize((MAPW,MAPH),Image.LANCZOS)
    return out.filter(ImageFilter.UnsharpMask(radius=2,percent=48,threshold=3))

def basemap_world(bbox,wash_alpha=90):
    """World beda: SR_50M relief polos, nation colouring wash cat-air v4
    yang sama, tanpa garis border solid."""
    x0,y0,x1,y1=bbox; w,h=MAPW*SS,MAPH*SS
    px=lambda lon:(lon+180)/360*10800; py=lambda lat:(90-lat)/180*5400
    crop=SR.crop((int(px(x0)),int(py(y1)),int(px(x1)),int(py(y0)))).resize((w,h),Image.LANCZOS)
    crop=ImageOps.autocontrast(crop,cutoff=0.5)
    lut=[]
    for i in range(256):
        t=i/255; lut+=[int(150+88*t),int(128+101*t),int(96+112*t)]
    img=crop.convert('RGB'); img.putdata([tuple(lut[v*3:v*3+3]) for v in crop.getdata()])
    arr=np.asarray(Image.blend(Image.new('RGB',(w,h),(232,222,198)),img,0.62)).astype(np.float32)
    land=dem_grid(bbox,4,w,h)>0.5
    arr[~land]=np.array((238,229,208),np.float32)  # laut kertas konsisten semua level
    density=min(0.40,wash_alpha/255*1.05)
    arr,_=nation_wash(arr,bbox,w,h,density,land=land)
    arr[~land]=np.array((238,229,208),np.float32)
    rng=np.random.default_rng(1204)
    arr=arr*(1+0.02*ndimage.gaussian_filter(rng.normal(0,1,(h,w)).astype(np.float32),0.8)[...,None])
    out=Image.fromarray(np.clip(arr,0,255).astype(np.uint8)).resize((MAPW,MAPH),Image.LANCZOS)
    return out.filter(ImageFilter.UnsharpMask(radius=2,percent=48,threshold=3)).convert('RGB')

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
    x,y=xy; torn(d,(x,y,x+int(tw)+28,y+32),seed=len(text))
    d.text((x+14,y+6),text,font=f,fill=INK)  # tanpa titik kedua di tag

def pin(img,xy,label=None,col=(140,30,40)):
    # labeling ala region basis-v4 terkunci: cakram bintang emas + nama serif
    d=ImageDraw.Draw(img); x,y=xy
    d.ellipse([x-11,y-11,x+11,y+11],fill=col,outline=(60,44,28),width=2)
    _sp=[]
    for _i in range(10):
        _r=7 if _i%2==0 else 3; _a=-math.pi/2+_i*math.pi/5
        _sp.append((x+_r*math.cos(_a),y+_r*math.sin(_a)))
    d.polygon(_sp,fill=(240,196,80))
    if label:
        _t=label.title() if label.isupper() else label
        d.text((x+16,y-11),_t,font=F(20),fill=INK,stroke_width=3,stroke_fill=(238,229,208))

def shield(img,xy,c1,c2,label=None):
    d=ImageDraw.Draw(img); x,y=xy; w,h=34,42
    pts=[(x,y),(x+w,y),(x+w,y+h*0.55),(x+w/2,y+h),(x,y+h*0.55)]
    d.polygon(pts,fill=c1,outline=(60,44,28),width=2)
    d.polygon([(x+w/2,y),(x+w,y),(x+w,y+h*0.55),(x+w/2,y+h)],fill=c2)
    if label: d.text((x+w+6,y+10),' '.join(label),font=F(18),fill=INK,stroke_width=3,stroke_fill=(238,229,208))

def legend(img,lines):
    d=ImageDraw.Draw(img); w=300; h=32*len(lines)+18
    torn(d,(18,MAPH-h-14,18+w,MAPH-14),seed=3)
    for i,(sym,txt) in enumerate(lines):
        y=MAPH-h-14+14+i*32
        if sym=='x': d.line([(38,y+2),(56,y+20)],fill=(170,40,30),width=4); d.line([(56,y+2),(38,y+20)],fill=(170,40,30),width=4)
        elif sym=='arrow': d.line([(32,y+10),(58,y+10)],fill=(170,40,30),width=4); d.polygon([(58,y+4),(70,y+10),(58,y+16)],fill=(170,40,30))
        elif sym=='block': d.rectangle([34,y+2,58,y+16],fill=(90,110,170),outline=INK)
        d.text((80,y),txt,font=FS(16),fill=INK)

def frame(mapimg,year='1204',subtitle='',year_on_map=True):
    img=Image.new('RGB',(W,H),(38,30,22))
    img.paste(mapimg,(0,0))
    d=ImageDraw.Draw(img)
    d.rectangle([MAPW,0,W,MAPH],fill=(52,42,30))
    d.text((MAPW+18,24),year,font=F(44),fill=(240,226,196))
    _years=['1198','1200','1202','1204','1206','1208','1210','1212','1215']
    for i,yy in enumerate(range(110,MAPH-30,54)):
        _act=_years[i]==year if i<len(_years) else False
        d.ellipse([MAPW+18,yy,MAPW+30,yy+12],fill=(230,196,120) if _act else (120,104,80))
        if i<len(_years): d.text((MAPW+38,yy-2),_years[i],font=FSB(17) if _act else FS(15),fill=(240,226,196) if _act else (150,132,104))
        d.line([(MAPW+24,yy+12),(MAPW+24,yy+54)],fill=(120,104,80),width=2)
    if year_on_map:
        _yt=year; _tw=d.textlength(_yt,font=F(34))
        d.text((MAPW-_tw-22,16),_yt,font=F(34),fill=(58,44,30),stroke_width=4,stroke_fill=(238,229,208))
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
    torn(d,(x+560-118,y+8,x+560-8,y+36),seed=9)
    d.text((x+560-106,y+14),'AI generated',font=FSB(15),fill=INK)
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
_wv4=Image.open(os.path.join(ROOT,'peta/peta-dunia-1204-plain-v4.png')).convert('RGB')
m=ImageOps.fit(_wv4,(MAPW,MAPH),Image.LANCZOS)  # world v4 TERKUNCI, tidak diubah/diwarnai ulang
save(frame(m,'1204','The world, 1204.',year_on_map=False),'01-zoom-world.jpg')
# 2 war Gaillard relief kuat 20
B=(0.2,48.7,2.8,49.9); m=basemap(B,11,9.5,wash_alpha=0)  # war: tanpa nation wash
d=ImageDraw.Draw(m)
for i in range(5): d.rectangle([430+i*8,300+i*26,486+i*8,318+i*26],fill=(90,110,170),outline=INK)
for i in range(4): d.rectangle([640-i*8,280+i*26,696-i*8,298+i*26],fill=(180,70,50),outline=INK)
_gx,_gy=proj(1.42,49.24,B); pin(m,(_gx,_gy)); _d=ImageDraw.Draw(m); _d.text((_gx-70,_gy-42),'Château Gaillard',font=F(20),fill=INK,stroke_width=3,stroke_fill=(238,229,208))
d.line([(560,318),(592,350)],fill=(170,40,30),width=6); d.line([(592,318),(560,350)],fill=(170,40,30),width=6)
legend(m,[('block','1 block = 1 company'),('x','contact')])
save(frame(m,'1204','The siege of Château Gaillard.'),'02-perang.jpg')
# 3 taktis relief 16, gaya lama dibuang
B=(-2,47.8,4,50.8); m=basemap(B,9,8,wash_alpha=68)
# Normandia = tanah sengketa John-Philip 1204: arsir diagonal di atas wash
_nm=Image.new('L',(MAPW,MAPH),0); _nd=ImageDraw.Draw(_nm)
_nd.polygon([proj(lon,lat,B) for lon,lat in [(-1.9,49.7),(-1.2,49.4),(0.2,49.35),(1.2,49.45),(1.6,49.2),(1.1,48.9),(-0.2,48.75),(-1.6,48.65),(-1.9,49.1)]],fill=255)
_h=Image.new('RGBA',(MAPW,MAPH),(0,0,0,0)); _hd=ImageDraw.Draw(_h)
for _i in range(-MAPH,MAPW,14): _hd.line([(_i,MAPH),(_i+MAPH,0)],fill=(128,26,46,110),width=3)
_h.putalpha(Image.composite(_h.split()[3],Image.new('L',(MAPW,MAPH),0),_nm))
m=Image.alpha_composite(m.convert('RGBA'),_h).convert('RGB')
arrow(m,proj(2.35,48.86,B),proj(1.1,49.44,B))
pin(m,proj(1.1,49.44,B),'ROUEN'); pin(m,proj(2.35,48.86,B),'PARIS')
_d=ImageDraw.Draw(m); _d.text(proj(-0.9,49.05,B),'N O R M A N D Y',font=F(20),fill=INK,stroke_width=3,stroke_fill=(238,229,208))
legend(m,[('arrow','march route')])
save(frame(m,'1204','Normandy, 1204.'),'03-taktis.jpg')
# 4 region relief 12 pewarnaan wilayah
m=basemap(MED,6,3.2,wash_alpha=88)
_d=ImageDraw.Draw(m)
for lon,lat,n,c in [(2.5,46.2,'FRANCE',(34,74,168)),(20,46.8,'HUNGARY',(52,120,76)),(13,48.2,'HOLY ROMAN EMPIRE',(150,110,40)),(27,37.2,'BYZANTIUM',(122,52,132)),(23,29.5,'EGYPT',(170,125,40)),(-4,40.5,'IBERIA',(184,104,44))]:
    _x,_y=proj(lon,lat,MED); _t=' '.join(n) if len(n)<=8 else n; _d.text((_x-_d.textlength(_t,font=F(21))/2,_y),_t,font=F(21),fill=INK,stroke_width=3,stroke_fill=(238,229,208))
for lon,lat,n in [(12.5,41.9,'ROME'),(28.98,41.01,'CONSTANTINOPLE'),(31.25,30.06,'CAIRO'),(35.2,31.77,'JERUSALEM'),(36.3,33.5,'DAMASCUS')]:
    pin(m,proj(lon,lat,MED),n)
save(frame(m,'1198','The Mediterranean world.'),'04-region.jpg')
# 5 peta+still bawah kiri 560x315, titik kanan, tanpa panah (bukan perjalanan)
EUR5=(-12,35,28,60); m=basemap(EUR5,6,3.5,wash_alpha=88)
pin(m,proj(12.5,41.9,EUR5),'ROME')
img=frame(m,'1198','Innocent calls a crusade.')
img=still_panel(img,os.path.join(ROOT,'shotplan-still-per-blok-20261214/still-baru-blok01/still-b1-01-innocent-seruan.png'),'Rome, 1198 — Innocent III')
save(img,'05-peta-still.jpg')
# 6 peta+panah perjalanan Venesia->Zara
B=(8,40,24,47); m=basemap(B,8,5,wash_alpha=88)
arrow(m,proj(12.34,45.44,B),proj(15.23,44.12,B))
pin(m,proj(12.34,45.44,B),'VENICE'); pin(m,proj(15.23,44.12,B),'ZARA')
legend(m,[('arrow','fleet route')])
save(frame(m,'1202','The fleet sails to Zara.'),'06-peta-panah.jpg')
# 7 label bendera legenda
m=basemap(EUR,6,3.5,wash_alpha=88)
_hx,_hy=proj(19.5,47.2,EUR); shield(m,(_hx-17,_hy-21),(170,40,30),(246,240,224),'HUNGARY')
_fx,_fy=proj(2.5,47.0,EUR); shield(m,(_fx-17,_fy-21),(40,70,150),(220,180,60),'FRANCE')
pin(m,proj(15.23,44.12,EUR),'ZARA')
legend(m,[('arrow','journey only'),('x','battle contact')])
save(frame(m,'1204','Labels, shields, legend.'),'07-label-bendera-legenda.jpg')
# 8 prolog+still bawah kiri
m=basemap(MED,6,3.2,wash_alpha=88)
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
sheet.save(os.path.join(OUT,'set-review-peta-v11-20261215.jpg'),quality=92)
open(os.path.join(OUT,'README.md'),'w').write("""# Set review peta v11 — world v4 tetap, styling basis-v4

- WORLD TIDAK DIUBAH: aset terkunci peta-dunia-1204-plain-v4 dipakai apa
  adanya (hanya diskalakan ke area peta), tanpa pewarnaan ulang/overlay.
- Perbaikan hanya region/taktis/war (+ turunan region): styling mengacu
  region map basis-v4 terkunci — kertas parchment, laut kertas, wash
  cat-air redup translusen, border provinsi putus-putus sepia, relief
  Terrarium bertingkat (region lemah, taktis sedang, war kuat).
- Year labeling ada: tahun besar di rel + label tahun di kanan atas peta
  (gaya basis-v4) + tick 1198-1215, tahun aktif terang.
- Pohon pinus tidak ada; Normandia arsir sengketa; label region di dalam
  wilayah; still bawah kiri 560x315 kertas sobek; label AI generated.

Atribusi DEM: Mapzen; Europe terrain data produced using Copernicus data
and information funded by the European Union — EU-DEM layers; United
States 3DEP and global GMTED2010 and SRTM terrain data courtesy of the
U.S. Geological Survey; Global ETOPO1 terrain data U.S. National
Oceanic and Atmospheric Administration. Border: Cliopatria. World:
peta dunia v4 terkunci (Natural Earth public domain, Cliopatria CC BY 4.0).
""")
print('done')
