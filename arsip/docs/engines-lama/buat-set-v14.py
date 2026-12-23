#!/usr/bin/env python3
"""Set image v8: Terrarium region/taktis/war, world SR_50M beda. v7: peta dasar TANPA label (SR_50M relief), DEM sama semua level,
border vektor Cliopatria smooth (supersample), map datar bukan 3D,
logo pohon vektor, still bawah kiri 560x315 kertas sobek."""
import json, math, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

ROOT=os.path.expanduser('~/workspace/produksi-1204')
OUT=os.path.join(ROOT,'review-image-v14-20261215'); os.makedirs(OUT,exist_ok=True)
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
 'Holy Roman Empire':(126,126,124),  # HRE abu netral (v14)'Ayyubid Sultanate':(196,148,52),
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
def terrain(bbox,z,exagg,war=False):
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
    # war (item2): beige-abu, lembah hijau, bukan kuning terang
    stops=[(0,(136,158,116)),(250,(160,166,134)),(800,(166,152,122)),
           (1800,(146,128,104)),(3200,(126,110,92)),(5200,(210,206,192))] if war else [(0,(172,178,132)),(250,(196,186,138)),(800,(202,168,112)),
           (1800,(168,126,84)),(3200,(140,104,76)),(5200,(226,216,196))]
    base=np.zeros((h,w,3),np.float32)
    e=np.maximum(elev,0)
    for (e0,c0),(e1,c1) in zip(stops,stops[1:]):
        m=(e>=e0)&(e<e1); t=np.clip((e-e0)/max(e1-e0,1),0,1)[...,None]
        base[m]=(np.array(c0)*(1-t)+np.array(c1)*t)[m]
    base[e>=stops[-1][0]]=stops[-1][1]
    base=base*0.62+np.array((232,228,212) if war else (238,229,208),np.float32)*0.38  # grade kertas; war lebih dingin, darat tidak kuning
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
    items.sort(key=lambda kv:(kv[0]=='Holy Roman Empire',kv[0] in VASSAL,-kv[1].sum()))  # HRE abu digambar terakhir, tidak tertutup wash vasal Prancis
    for name,m in items:
        dens=density*(0.55 if name in VASSAL else 1.0)
        img=wash_lay(img,m,color_of(name),dens,2000+sum(name.encode())%500,land)
    return img,items

def basemap(bbox,z,exagg,wash_alpha=110,border=True,only=None,war=False,density_cap=0.44):
    """DEM Terrarium + nation wash cat-air v4 DI BAWAH bayangan relief.
    Border historis 1204 (Cliopatria) tampil sebagai tepi wash ber-pooling,
    bukan garis solid modern; vasal putus-putus samar; pantai sepia lembut."""
    base,factor,ink,land=terrain(bbox,z,exagg,war=war)
    h,w=base.shape[:2]
    density=min(density_cap,wash_alpha/255*1.05)
    img,items=nation_wash(base.copy(),bbox,w,h,density,land,only)
    img=img*factor[...,None]                       # relief di ATAS wash
    img=img*(1-ink[...,None])+np.array((96,70,44),np.float32)*ink[...,None]
    img[~land]=np.array((238,229,208),np.float32)  # laut kertas, relief tidak memutihkan
    # halo abu pantai di laut seperti referensi region/taktis (item9)
    dil=ndimage.binary_dilation(land,iterations=7)
    halo=ndimage.gaussian_filter((dil&~land).astype(np.float32),2.0)*0.38
    img=img*(1-halo[...,None])+np.array((128,124,112),np.float32)*halo[...,None]
    img[land]=img[land]  # halo hanya laut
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
        elif sym=='shield': d.polygon([(40,y),(58,y),(58,y+12),(49,y+22),(40,y+12)],fill=(170,40,30),outline=INK)
        elif sym=='pin': d.ellipse([40,y+2,58,y+20],fill=(140,30,40),outline=INK)
        d.text((80,y),txt,font=FS(16),fill=INK)

# --- styling terkunci taktis Seine / war Gaillard (map-creator 4.13/4.15) ---
def banner(img,xy,text,size=21):
    d=ImageDraw.Draw(img); f=F(size); tw=d.textlength(text,font=f)
    x,y=xy; w,h=int(tw)+30,36
    d.polygon([(x,y+6),(x-12,y+h//2),(x,y+h-6)],fill=(226,214,188),outline=(90,74,52))
    d.polygon([(x+w,y+6),(x+w+12,y+h//2),(x+w,y+h-6)],fill=(226,214,188),outline=(90,74,52))
    d.rectangle([x,y,x+w,y+h],fill=(242,234,214),outline=(90,74,52),width=2)
    d.text((x+15,y+5),text,font=f,fill=(44,36,26)); return (x,y,x+w,y+h)
def castle(img,xy,col=(128,26,46),r=22):
    d=ImageDraw.Draw(img); x,y=xy
    d.ellipse([x-r,y-r,x+r,y+r],fill=(246,240,224),outline=(70,54,38),width=3)
    d.ellipse([x-r+5,y-r+5,x+r-5,y+r-5],outline=col,width=2)
    s=r/22
    d.rectangle([x-10*s,y-2*s,x+10*s,y+12*s],fill=col)
    for dx in (-10,-3,4): d.rectangle([x+dx*s,y-11*s,x+(dx+6)*s,y-2*s],fill=col)
    d.rectangle([x-3*s,y+3*s,x+3*s,y+12*s],fill=(246,240,224))
def date_card(img,title='Mar 1204',sub='England\u2013France'):
    d=ImageDraw.Draw(img); x,y=MAPW-196,16
    d.rectangle([x,y,x+180,y+78],fill=(242,234,214),outline=(90,74,52),width=2)
    d.rectangle([x+5,y+5,x+175,y+73],outline=(150,130,96),width=1)
    d.text((x+90-d.textlength(title,font=F(34))/2,y+6),title,font=F(34),fill=(44,36,26))
    d.text((x+90-d.textlength(sub,font=F(19))/2,y+44),sub,font=F(19),fill=(70,56,40))
    d.line([(x+18,y+68),(x+162,y+68)],fill=(34,74,168),width=4)
def scale_bar(img,labels):
    d=ImageDraw.Draw(img); w=300; x,y=MAPW-w-18,MAPH-64
    d.rectangle([x,y,x+w,y+48],fill=(242,234,214),outline=(90,74,52),width=2)
    n=len(labels)-1; seg=(w-36)/n
    for i,lab in enumerate(labels):
        xx=x+18+i*seg
        d.text((min(xx-d.textlength(lab,font=FS(15))/2,x+w-6-d.textlength(lab,font=FS(15))),y+4),lab,font=FS(15),fill=INK)
        if i<n: d.rectangle([xx,y+28,xx+seg,y+38],fill=(44,36,26) if i%2==0 else (242,234,214),outline=(44,36,26))
def double_frame(img):
    d=ImageDraw.Draw(img)
    d.rectangle([7,7,MAPW-8,MAPH-8],outline=(90,74,52),width=2)
    d.rectangle([13,13,MAPW-14,MAPH-14],outline=(150,130,96),width=1)
def box_legend(img,lines):
    d=ImageDraw.Draw(img); w=210; h=34+32*len(lines); x,y=18,MAPH-h-18
    d.rectangle([x,y,x+w,y+h],fill=(242,234,214),outline=(90,74,52),width=2)
    d.text((x+w/2-d.textlength('Legend',font=F(20))/2,y+4),'Legend',font=F(20),fill=INK)
    for i,(col,txt) in enumerate(lines):
        yy=y+36+i*32
        d.rectangle([x+16,yy+2,x+46,yy+20],fill=col,outline=INK)
        d.text((x+58,yy),txt,font=F(18),fill=INK)
def chip_year(img,year):
    d=ImageDraw.Draw(img); f=F(30); tw=d.textlength(year,font=f)
    d.rectangle([16,14,16+tw+28,60],fill=(44,36,26))
    d.text((30,20),year,font=f,fill=(240,226,196))
def region_label(img,xy,text,size=22):
    d=ImageDraw.Draw(img); t=' '.join(text) if len(text)<=9 else text
    d.text((xy[0]-d.textlength(t,font=F(size))/2,xy[1]),t,font=F(size),fill=(52,40,28),stroke_width=3,stroke_fill=(238,229,208))
def shield2(img,xy,c1,label=None):
    d=ImageDraw.Draw(img); x,y=xy; w,h=38,46
    pts=[(x,y),(x+w,y),(x+w,y+h*0.55),(x+w/2,y+h),(x,y+h*0.55)]
    d.polygon(pts,fill=c1,outline=(60,44,28),width=2)
    for i in range(3):
        yy=y+9+i*11
        d.ellipse([x+9,yy,x+17,yy+7],fill=(240,196,80)); d.ellipse([x+21,yy,x+29,yy+7],fill=(240,196,80))
    if label: banner(img,(x+w+8,y+4),label,19)
def grid_blocks(img,xy,col,cols=4,rows=3):
    d=ImageDraw.Draw(img); x,y=xy
    for r in range(rows):
        for c in range(cols):
            d.rectangle([x+c*17,y+r*17,x+c*17+14,y+r*17+14],fill=col,outline=(40,32,22))
_SEINE=None
def seine_pts():
    global _SEINE
    if _SEINE is not None: return _SEINE
    import zipfile,struct
    z=zipfile.ZipFile(os.path.join(ROOT,'peta/regional/ne_10m_rivers_lake_centerlines.zip'))
    dbf=z.read('ne_10m_rivers_lake_centerlines.dbf')
    nrec=struct.unpack('<I',dbf[4:8])[0]; hlen=struct.unpack('<H',dbf[8:10])[0]; rlen=struct.unpack('<H',dbf[10:12])[0]
    fields=[];off=32
    while dbf[off]!=0x0D:
        fields.append((dbf[off:off+11].split(b'\0')[0].decode(),dbf[off+16])); off+=32
    idx=None
    for i in range(nrec):
        rec=dbf[hlen+i*rlen:hlen+(i+1)*rlen]; pos=1
        for nm,ln in fields:
            v=rec[pos:pos+ln].split(b'\0')[0].decode('utf-8','ignore').strip(); pos+=ln
            if nm=='name' and v=='Seine': idx=i
    shp=z.read('ne_10m_rivers_lake_centerlines.shp'); off=100; recs=[]
    while off<len(shp):
        ln=struct.unpack('>I',shp[off+4:off+8])[0]*2; recs.append(shp[off+8:off+8+ln]); off+=8+ln
    r=recs[idx]; nparts,npts=struct.unpack('<ii',r[36:44])
    _SEINE=[struct.unpack('<dd',r[44+4*nparts+i*16:60+4*nparts+i*16]) for i in range(npts)]
    return _SEINE
def river(img,bbox,width=9):
    pts=[proj(lon,lat,bbox) for lon,lat in seine_pts()]
    d=ImageDraw.Draw(img)
    d.line(pts,fill=(52,62,70),width=width+9,joint='curve')   # tepi gelap
    d.line(pts,fill=(116,138,148),width=width+3,joint='curve')
    d.line(pts,fill=(176,194,198),width=max(3,width-4),joint='curve')  # garis ganda
def hatch_poly(img,pts,col):
    mk=Image.new('L',(MAPW,MAPH),0); ImageDraw.Draw(mk).polygon(pts,fill=255)
    h=Image.new('RGBA',(MAPW,MAPH),(0,0,0,0)); hd=ImageDraw.Draw(h)
    for i in range(-MAPH,MAPW,14): hd.line([(i,MAPH),(i+MAPH,0)],fill=col+(82,),width=2)  # arsir sengketa terbaca penuh
    h.putalpha(Image.composite(h.split()[3],Image.new('L',(MAPW,MAPH),0),mk))
    return Image.alpha_composite(img.convert('RGBA'),h).convert('RGB')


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
        _f=F(30); _tw=d.textlength(year,font=_f)
        d.rectangle([16,14,16+_tw+28,60],fill=(44,36,26))
        d.text((30,20),year,font=_f,fill=(240,226,196))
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
    torn(d,(x+560-168,y+8,x+560-8,y+44),seed=9)
    d.text((x+560-152,y+14),'AI generated',font=FSB(22),fill=INK)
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
# 2 war Gaillard: styling terkunci frame-gaillard-perang-lembut-wash-v4
B=(0.55,48.92,2.25,49.58); m=basemap(B,11,5.8,wash_alpha=0,war=True)  # relief war target 18-22  # war: tanpa nation wash
river(m,B,width=13)
d=ImageDraw.Draw(m)
# jalan tan bersumber acuan + label
d.line([proj(0.85,49.52,B),proj(1.25,49.34,B),proj(1.40,49.24,B)],fill=(176,148,104),width=4)
d.line([proj(1.42,49.22,B),proj(1.85,49.05,B),proj(2.2,48.96,B)],fill=(176,148,104),width=4)
d.text(proj(0.82,49.50,B),'Road to Rouen',font=F(19),fill=INK,stroke_width=3,stroke_fill=(238,229,208))
d.text(proj(0.98,49.42,B),'Seine',font=F(20),fill=(70,84,92),stroke_width=3,stroke_fill=(238,229,208))
d.text(proj(1.86,49.02,B),'Road from Paris',font=F(19),fill=INK,stroke_width=3,stroke_fill=(238,229,208))
region_label(m,proj(0.88,49.10,B),'NORMANDY',24)
region_label(m,proj(1.92,49.42,B),'FRENCH VEXIN',22)
region_label(m,proj(1.98,49.10,B),'ILE-DE-FRANCE',21)
# border putus-putus maroon
_bd=[proj(lon,lat,B) for lon,lat in [(1.75,49.58),(1.62,49.38),(1.52,49.24),(1.58,49.05),(1.70,48.92)]]
for a,b in zip(_bd,_bd[1:]):
    _n=int(math.hypot(b[0]-a[0],b[1]-a[1])//16)
    for i in range(_n):
        if i%2==0: d.line([(a[0]+(b[0]-a[0])*i/_n,a[1]+(b[1]-a[1])*i/_n),(a[0]+(b[0]-a[0])*(i+1)/_n,a[1]+(b[1]-a[1])*(i+1)/_n)],fill=(128,40,40),width=3)
_gx,_gy=proj(1.42,49.24,B)
castle(m,(_gx,_gy),(128,26,46),30)
banner(m,(_gx-10,_gy-118),'Château Gaillard',22)
_lx,_ly=proj(1.32,49.24,B); castle(m,(_lx,_ly),(128,26,46),15)
banner(m,(_lx-168,_ly-52),'Les Andelys',21)
d.text((_lx-70,_ly+24),'bridge + island fort',font=F(17),fill=INK,stroke_width=3,stroke_fill=(238,229,208))
shield2(m,(int(_gx)+44,int(_gy)-18),(128,26,46),'Roger de Lacy')
grid_blocks(m,(int(_gx)+185,int(_gy)-64),(52,84,160),cols=3,rows=2)  # Philip 6 blok
grid_blocks(m,(int(_gx)+96,int(_gy)+44),(168,52,44),cols=2,rows=2)   # Roger 4 blok
shield2(m,(int(_gx)+235,int(_gy)+28),(34,74,168),'Philip')
shield2(m,proj(0.72,49.22,B),(128,26,46))
shield2(m,proj(2.08,49.30,B),(34,74,168))
_cx,_cy=_gx+62,_gy+52
d.ellipse([_cx-34,_cy-34,_cx+34,_cy+34],outline=(190,40,30),width=4)
d.line([(_cx-20,_cy-20),(_cx+20,_cy+20)],fill=(190,40,30),width=7)
d.line([(_cx+20,_cy-20),(_cx-20,_cy+20)],fill=(190,40,30),width=7)
date_card(m); scale_bar(m,['0','5','10 km']); double_frame(m)
save(frame(m,'1204','The siege of Château Gaillard.',year_on_map=False),'02-perang.jpg')
# 3 taktis Seine: styling terkunci frame-seine-taktis-lembut-wash-v4
B=(-2.1,47.7,4.3,50.9); m=basemap(B,9,6.5,wash_alpha=118,density_cap=0.52)  # wash taktis lebih gelap/pekat
# arsir status vasal Prancis + HRE (legenda menjelaskan), bukan arsir sengketa
# D: arsir HANYA tanah sengketa Normandia (poligon Normandia), vasal/HRE tanpa arsir
m=hatch_poly(m,[proj(lon,lat,B) for lon,lat in [(-1.92,49.72),(-1.0,49.72),(-0.2,49.42),(0.6,49.42),(1.2,49.45),(1.72,49.35),(1.68,48.9),(1.2,48.52),(0.4,48.4),(-0.6,48.48),(-1.45,48.68),(-1.62,49.0),(-1.78,49.35),(-1.9,49.6)]],(150,52,44))  # arsir Normandia PENUH
river(m,B,width=8)
d=ImageDraw.Draw(m)
d.text(proj(-1.5,50.35,B),'English Channel',font=F(24),fill=(90,96,96),stroke_width=3,stroke_fill=(238,229,208))
for lon,lat,n,sz in [(-0.75,49.62,'NORMANDY',29),(2.35,48.55,'FRANCE',28),(2.62,50.66,'FLANDERS',18),(3.0,49.95,'VERMANDOIS',20),(3.7,48.85,'CHAMPAGNE',20),(4.05,50.35,'HRE',18),(0.6,47.95,'MAINE - ANJOU',19),(1.55,47.95,'BLOIS',19)]:
    region_label(m,proj(lon,lat,B),n,sz)
# panah tebal Philip Paris -> Gaillard (perjalanan/serangan)
_px,_py=proj(2.35,48.86,B); _gx,_gy=proj(1.42,49.24,B)
d.line([(_px-30,_py-16),(_gx+34,_gy+26)],fill=(34,74,168),width=13)
_ang=math.atan2((_gy+26)-(_py-16),(_gx+34)-(_px-30))
for _da in (2.75,-2.75):
    d.line([(_gx+34,_gy+26),(_gx+34+42*math.cos(_ang+_da),_gy+26+42*math.sin(_ang+_da))],fill=(34,74,168),width=13)
castle(m,(_gx,_gy),(128,26,46),30); banner(m,(_gx+44,_gy-58),'Château Gaillard',22)
_rx,_ry=proj(1.1,49.44,B); castle(m,(_rx,_ry),(128,26,46),19); banner(m,(_rx-38,_ry-66),'Rouen',21)
_cx,_cy=proj(-0.36,49.18,B); castle(m,(_cx,_cy),(128,26,46),19); banner(m,(_cx-34,_cy+28),'Caen',21)
# pelabuhan jangkar + ibu kota bintang emas cakram biru
_ax,_ay=proj(0.12,49.49,B)
d.ellipse([_ax-18,_ay-18,_ax+18,_ay+18],fill=(128,26,46),outline=(70,54,38),width=2)
d.line([(_ax,_ay-11),(_ax,_ay+9)],fill=(246,240,224),width=3)
d.ellipse([_ax-4,_ay-14,_ax+4,_ay-6],outline=(246,240,224),width=3)
d.arc([_ax-11,_ay-2,_ax+11,_ay+14],20,160,fill=(246,240,224),width=3)
d.ellipse([_px-20,_py-20,_px+20,_py+20],fill=(34,74,168),outline=(70,54,38),width=2)
_sp=[]
for _i in range(10):
    _r=13 if _i%2==0 else 6; _a=-math.pi/2+_i*math.pi/5
    _sp.append((_px+_r*math.cos(_a),_py+_r*math.sin(_a)))
d.polygon(_sp,fill=(240,196,80))
banner(m,(_px+34,_py-20),'Paris',21)
# satu token pemimpin Philip + nama
_tx,_ty=_px-118,_py-52
d.rectangle([_tx,_ty,_tx+44,_ty+24],fill=(34,74,168),outline=INK,width=2)
d.text((_tx+2,_ty+28),'Philip',font=F(20),fill=INK,stroke_width=3,stroke_fill=(238,229,208))
date_card(m); box_legend(m,[((52,84,160),'Troops'),((196,120,108),'Disputed Normandy'),((126,126,124),'HRE')])
scale_bar(m,['0','50','100 km']); double_frame(m)
save(frame(m,'1204','Normandy, 1204.',year_on_map=False),'03-taktis.jpg')
# 4 region relief 12 pewarnaan wilayah
m=basemap(MED,6,1.05,wash_alpha=175,density_cap=0.60)  # region relief ~4, wash pekat
_d=ImageDraw.Draw(m)
for lon,lat,n,c in [(2.8,46.4,'FRANCE',(34,74,168)),(20,46.8,'HUNGARY',(52,120,76)),(11.0,48.05,'HOLY ROMAN EMPIRE',(126,126,124)),(30.5,39.3,'BYZANTIUM',(122,52,132)),(23,29.5,'EGYPT',(170,125,40)),(-4,40.5,'IBERIA',(184,104,44))]:
    _x,_y=proj(lon,lat,MED); _t=' '.join(n) if len(n)<=8 else n; _d.text((_x-_d.textlength(_t,font=F(26))/2,_y),_t,font=F(26),fill=INK,stroke_width=3,stroke_fill=(238,229,208))
for lon,lat,n in [(12.5,41.9,'ROME'),(28.98,41.01,'CONSTANTINOPLE'),(31.25,30.06,'CAIRO'),(35.2,31.77,'JERUSALEM'),(36.3,33.5,'DAMASCUS')]:
    pin(m,proj(lon,lat,MED),n)
save(frame(m,'1198','The Mediterranean world.'),'04-region.jpg')
# 5 peta+still bawah kiri 560x315, titik kanan, tanpa panah (bukan perjalanan)
EUR5=(-12,35,28,60); m=basemap(EUR5,6,1.05,wash_alpha=165,density_cap=0.58)
pin(m,proj(12.5,41.9,EUR5),'ROME')
img=frame(m,'1198','Innocent calls a crusade.')
img=still_panel(img,os.path.join(ROOT,'shotplan-still-per-blok-20261214/still-baru-blok01/still-b1-01-innocent-seruan.png'),'Rome, 1198 — Innocent III')
save(img,'05-peta-still.jpg')
# 6 peta+panah perjalanan Venesia->Zara
B=(8,40,24,47); m=basemap(B,8,1.4,wash_alpha=165,density_cap=0.58)
arrow(m,proj(12.34,45.44,B),proj(15.23,44.12,B))
pin(m,proj(12.34,45.44,B),'VENICE'); pin(m,proj(15.23,44.12,B),'ZARA')
legend(m,[('arrow','fleet route')])
save(frame(m,'1202','The fleet sails to Zara.'),'06-peta-panah.jpg')
# 7 label bendera legenda
m=basemap(EUR,6,1.05,wash_alpha=165,density_cap=0.58)
_hx,_hy=proj(19.5,47.2,EUR); shield(m,(_hx-17,_hy-21),(170,40,30),(246,240,224),'HUNGARY')
_fx,_fy=proj(2.5,47.0,EUR); shield(m,(_fx-17,_fy-21),(40,70,150),(220,180,60),'FRANCE')
pin(m,proj(15.23,44.12,EUR),'ZARA')
legend(m,[('shield','party shield'),('pin','event place')])
save(frame(m,'1204','Labels, shields, legend.'),'07-label-bendera-legenda.jpg')
# 8 prolog+still bawah kiri
m=basemap(MED,6,1.05,wash_alpha=175,density_cap=0.60)  # region relief ~4, wash pekat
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
sheet.save(os.path.join(OUT,'set-review-peta-v14-20261215.jpg'),quality=92)
open(os.path.join(OUT,'README.md'),'w').write("""# Set review peta v14 — perbaikan review Duet atas v13

- WORLD v4 TETAP: aset terkunci peta-dunia-1204-plain-v4 dipakai apa
  adanya (hanya diskalakan), tanpa pewarnaan ulang/overlay/panah.
- REGION styling render Blok 1 v3 (map-creator 4.14): parchment, laut
  kertas krem, nation wash cat-air redup semua wilayah, border tepi
  wash + putus-putus sepia, label wilayah serif renggang, chip year
  kiri atas + rel kanan penuh.
- TAKTIS styling frame Seine lembut wash v4 (4.15): wash semua wilayah,
  sungai Seine alur asli Natural Earth, banner nama, kastil logo
  sederhana, jangkar pelabuhan, bintang ibu kota, satu token Philip +
  panah tebal perjalanan, kartu tanggal Mar 1204, legenda kotak,
  skala 0-50-100 km, bingkai ganda.
- WAR styling frame Gaillard lembut wash v4 (4.13): terrain parchment
  tanpa nation wash, Seine berkelok alur asli, jalan berlabel, jembatan
  + benteng pulau, kastil logo, blok grid + perisai/nama pemimpin
  (Philip, Roger de Lacy), X kontak berlingkaran, kartu tanggal,
  skala 0-5-10 km, bingkai ganda.
- Base map region/taktis/war: DEM Terrarium saja terkunci (bukan gabungan Copernicus),
  relief bertingkat, wash di bawah relief, topo tajam, datar bukan 3D.
- Year labeling ada di semua frame; still bawah kiri 560x315 kertas
  sobek + label AI generated; panah hanya perjalanan, dilarang world.
- A-F (Skipper ikut rekomendasi Duet): A region relief ikut referensi
  (~3,9, lembut); B rel timeline tetap wajib; C blok war 3-8/pihak
  kedua pihak (Philip 6, Roger 4); D arsir hanya tanah sengketa
  (Normandia; vasal/HRE tanpa arsir); E legenda war tidak wajib
  (dihapus seperti referensi); F label bertumpuk referensi tidak ditiru.
- v14 (review Duet): region relief ~4 (ikut referensi) + wash lebih
  pekat, label HOLY ROMAN EMPIRE aman di dalam wilayah (tidak di tepi
  atas/bertumpuk FRANCE); taktis wash lebih gelap, HRE abu netral +
  entri legenda HRE; war relief 18-22, darat tidak kuning (hijau-abu
  dingin); arsir Normandia penuh menutup seluruh wilayah sengketa dan
  terbaca jelas. A-F + 9 item banding v13 tetap berlaku.

Atribusi DEM: Mapzen; Europe terrain data produced using Copernicus data
and information funded by the European Union — EU-DEM layers; United
States 3DEP and global GMTED2010 and SRTM terrain data courtesy of the
U.S. Geological Survey; Global ETOPO1 terrain data U.S. National
Oceanic and Atmospheric Administration. Border: Cliopatria. Sungai:
Natural Earth 10m rivers (public domain). World: peta dunia v4 terkunci
(Natural Earth public domain, Cliopatria CC BY 4.0).
""")
print('done')
