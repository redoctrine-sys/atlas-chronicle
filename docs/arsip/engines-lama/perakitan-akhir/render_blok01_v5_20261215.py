#!/usr/bin/env python3
"""Render uji Blok 1 v5 revisi motion/garis/font pilot 1204 (19 baris). Baca format/v6.5.json; font Alegreya peta/fonts.
Region map TERKUNCI basis-v5 (render_peta_regional_uji90: wash cat-air/relief/paper_grade v5,
densitas event .38/latar .16/vasal .08, arsir, label wilayah, kota penting) per shot;
dunia v5 hanya shot penutup pindah jauh; rute Venesia-Zara menyusuri Adriatik."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import json, math, os, subprocess, sys, hashlib, textwrap
import numpy as np
BASE='..'
FORMAT=json.load(open(f'{BASE}/format/v6.5.json'))
print('format:',FORMAT['format'][:60],'| rel lebar',FORMAT['rel']['geometri']['lebar_rel_px'])
FD=f'{BASE}/peta/fonts'
for fn in ('AlegreyaSans-Regular.ttf','AlegreyaSans-Bold.ttf','AlegreyaSans-Medium.ttf','Alegreya.ttf'):
    assert os.path.exists(f'{FD}/{fn}'), fn
print('fonts: AlegreyaSans-Regular/Bold/Medium + Alegreya dari peta/fonts')
plan=json.load(open(f'{BASE}/shot_plan.json'))
blok=[b for b in plan['blok'] if b['blok_nomor']==1][0]
rows=blok['shots']; assert len(rows)==19
DUR=rows[-1]['offset_lokal_dtk']+rows[-1]['vo']['durasi_dtk']+1.2
print('durasi blok',DUR)
ASET=f'{BASE}/perakitan-akhir/blok01-aset-20261215'; os.makedirs(ASET,exist_ok=True)

# ---------- kanvas geografi ----------
LON0,LON1,LAT0,LAT1=-14,48,25,57
PPD=48.0; CW=int((LON1-LON0)*PPD*math.cos(math.radians(40))); CH=int((LAT1-LAT0)*PPD)
def XY(lon,lat): return ((lon-LON0)*PPD*math.cos(math.radians(40)), (LAT1-lat)*PPD)
PAPER=(238,229,208); LAND=(168,184,128); INK=(52,40,28); CREAM=(252,242,222)
SPEC={'Kingdom of France':(34,74,168),'County of Champagne':(90,140,210),'Papal States':(214,178,84),
 'Republic of Venice':(190,84,44),'Kingdom of Hungary':(158,44,52),'Ayyubid Sultanate':(200,150,36),
 'Byzantine Empire':(122,52,132),'Sultanate of Rum':(70,130,120),'Kingdom of Sicily':(210,120,50),
 'Second Bulgarian Empire':(60,140,70),'Holy Roman Empire':(176,150,92)}
def hashcol(name):
    h=int(hashlib.md5(name.encode()).hexdigest()[:6],16)
    pal=[(150,140,105),(130,150,110),(170,130,95),(120,140,150),(160,120,120),(140,160,140),(180,160,110),(125,125,155)]
    return pal[h%len(pal)]
cli=json.load(open(f'{BASE}/peta/cliopatria.geojson'))
polys={}   # name -> list of rings (lonlat)
for f in cli['features']:
    p=f['properties']
    if not (p['FromYear']<=1200<=p['ToYear']): continue
    if p['Name'].startswith('('): continue
    g=f['geometry']; polysets=[g['coordinates']] if g['type']=='Polygon' else g['coordinates'] if g['type']=='MultiPolygon' else []
    rings=[]
    for poly in polysets:
        for ring in poly: rings.append(ring)
    polys.setdefault(p['Name'],[]).extend(rings)
ne=json.load(open(f'{BASE}/peta/ne_110m_land.geojson'))
land_rings=[]
for f in ne['features']:
    g=f['geometry']; ps=[g['coordinates']] if g['type']=='Polygon' else g['coordinates']
    for poly in ps:
        for ring in poly: land_rings.append(ring)
def in_canvas(ring):
    xs=[c[0] for c in ring]; ys=[c[1] for c in ring]
    return max(xs)>LON0 and min(xs)<LON1 and max(ys)>LAT0 and min(ys)<LAT1
def draw_rings(d,rings,**kw):
    for ring in rings:
        if not in_canvas(ring): continue
        pts=[XY(c[0],c[1]) for c in ring]
        if len(pts)>=3: d.polygon(pts,**kw)
# basis: laut kertas + darat hijau bertekstur
rng=np.random.default_rng(1204)
base=np.ones((CH,CW,3),float)*np.array(PAPER,float)
mot=np.zeros((CH,CW),np.float32)
for (gw,gh),wt in (((8,5),.5),((32,18),.3),((128,72),.2)):
    g=rng.uniform(-1,1,(gh,gw)).astype(np.float32)
    mot+=wt*np.asarray(Image.fromarray(g,'F').resize((CW,CH),Image.BILINEAR))
base*= (1+0.03*mot)[...,None]
base_img=Image.fromarray(np.clip(base,0,255).astype(np.uint8))
land_mask=Image.new('L',(CW,CH),0); draw_rings(ImageDraw.Draw(land_mask),land_rings,fill=255)
land_arr=np.asarray(land_mask)>0
arr=np.asarray(base_img,float)
green=np.array(LAND,float)*(1+0.10*mot)[...,None]
arr[land_arr]=arr[land_arr]*0.25+green[land_arr]*0.75
base_img=Image.fromarray(np.clip(arr,0,255).astype(np.uint8))
# mask polity yang dibutuhkan (varian baru disimpan)
def polity_mask(name):
    m=Image.new('L',(CW,CH),0)
    if name in polys: draw_rings(ImageDraw.Draw(m),polys[name],fill=255)
    return m
MASKS={}
for nm,fn in [('Kingdom of Hungary','mask-hungary-1200.png'),('County of Champagne','mask-champagne-1200.png'),
              ('Ayyubid Sultanate','mask-ayyubid-1200.png'),('Republic of Venice','mask-venice-1200.png'),
              ('Papal States','mask-papal-1200.png'),('Byzantine Empire','mask-byzantine-1200.png'),
              ('Kingdom of France','mask-france-1200.png')]:
    MASKS[nm]=polity_mask(nm)
    if nm=='Republic of Venice':
        a=np.asarray(MASKS[nm]).copy(); a[:,int(XY(13.9,0)[0]):]=0; a[int(XY(0,44.55)[1]):,:]=0
        MASKS[nm]=Image.fromarray(a)
    if nm=='Byzantine Empire':
        a=np.asarray(MASKS[nm]).copy(); a[:,int(XY(30.8,0)[0]):]=0
        MASKS[nm]=Image.fromarray(a)
    MASKS[nm].save(f'{ASET}/{fn}')
    print('mask',fn,'px',int((np.asarray(MASKS[nm])>0).sum()))
# arsir sengketa Syria = Ayyubid lat>=31.8 (Suriah) diarsir; status Zara = cakram di Zara
syria=np.asarray(MASKS['Ayyubid Sultanate'])>0
syria[:int(XY(0,38)[1]),:]=False; syria[int(XY(0,31.8)[1]):,:]=False
Image.fromarray((syria*255).astype(np.uint8)).save(f'{ASET}/arsir-sengketa-syria.png')
print('arsir syria px',int(syria.sum()))
ZARA=(15.23,44.12); VENICE=(12.34,45.44)
def disc_mask(lon,lat,rdeg):
    m=Image.new('L',(CW,CH),0); x,y=XY(lon,lat); r=rdeg*PPD
    ImageDraw.Draw(m).ellipse([x-r,y-r,x+r,y+r],fill=255); return m
Image.fromarray(np.asarray(disc_mask(*ZARA,0.30))).save(f'{ASET}/status-zara-hungaria-arsir.png')

def hatch_layer(mask_bool,color,alpha=150,step=26):
    lay=Image.new('RGBA',(CW,CH),(0,0,0,0)); d=ImageDraw.Draw(lay)
    for x in range(-CH,CW,step): d.line([x,0,x+CH,CH],fill=color+(alpha,),width=5)
    a=np.asarray(lay).copy(); a[~mask_bool]=0
    return Image.fromarray(a)
HATCH_SYRIA=hatch_layer(syria,(120,70,20),170)
HATCH_ZARA=hatch_layer(np.asarray(disc_mask(*ZARA,0.30))>0,(158,44,52),190,step=18)

# basis sekali: semua polity wash redup + border putus + pantai; varian = overlay aktif via mask
print('membangun basis region...',flush=True)
_basis=base_img.convert('RGBA'); _ov=Image.new('RGBA',(CW,CH),(0,0,0,0)); _d=ImageDraw.Draw(_ov)
for _name,_rings in polys.items():
    draw_rings(_d,_rings,fill=(SPEC.get(_name) or hashcol(_name))+(50,))
_basis.alpha_composite(_ov); _d=ImageDraw.Draw(_basis)
for _name,_rings in polys.items():
    for _ring in _rings:
        if not in_canvas(_ring): continue
        _pts=[XY(c[0],c[1]) for c in _ring]
        for _i in range(0,len(_pts)-1,3): _d.line([_pts[_i],_pts[_i+1]],fill=(110,92,72,140),width=2)
for _ring in land_rings:
    if not in_canvas(_ring): continue
    _pts=[XY(c[0],c[1]) for c in _ring]
    if len(_pts)>1: _d.line(_pts,fill=(96,84,64,220),width=2)
BASIS_REGION=_basis.convert('RGB'); BASIS_REGION.save(f'{ASET}/kanvas-region-1198-1202.png')
print('basis selesai',BASIS_REGION.size,flush=True)
def variant(active,hatch=None,zara=None,grey=()):
    img=BASIS_REGION.convert('RGBA')
    for name in active:
        if name in MASKS:
            lay=Image.new('RGBA',(CW,CH),SPEC[name]+(112,)); img.paste(lay,(0,0),MASKS[name])
    for name in grey:
        if name in MASKS:
            lay=Image.new('RGBA',(CW,CH),(120,118,112,150)); img.paste(lay,(0,0),MASKS[name])
    if zara=='hungary':
        m=disc_mask(*ZARA,0.30); img.paste(Image.new('RGBA',(CW,CH),(158,44,52,150)),(0,0),m)
        img.alpha_composite(HATCH_ZARA)
    elif zara=='venice':
        m=disc_mask(*ZARA,0.30); img.paste(Image.new('RGBA',(CW,CH),(190,84,44,175)),(0,0),m)
    if hatch=='syria': img.alpha_composite(HATCH_SYRIA)
    return img.convert('RGB')

# ---------- rute Venesia->Zara menyusuri Adriatik (waypoint laut) ----------
ROUTE_VZ=[VENICE,(12.75,45.18),(13.35,44.95),(13.95,44.55),(14.35,44.18),(14.75,44.02),(15.02,44.05),ZARA]
def pip(pt,ring):
    x,y=pt; inside=False; n=len(ring); j=n-1
    for i in range(n):
        xi,yi=ring[i][0],ring[i][1]; xj,yj=ring[j][0],ring[j][1]
        if ((yi>y)!=(yj>y)) and (x<(xj-xi)*(y-yi)/(yj-yi)+xi): inside=not inside
        j=i
    return inside
def on_land(lon,lat):
    return any(in_canvas(r) and pip((lon,lat),r) for r in land_rings)
samples=[]
for a,b in zip(ROUTE_VZ,ROUTE_VZ[1:]):
    for i in range(41):
        u=i/40; samples.append((a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u))
land_hits=[s for s in samples[8:-8] if on_land(*s)]
print(f'GATE rute laut Venesia-Zara: {len(samples)} sampel, di darat (di luar ujung pelabuhan)={len(land_hits)} {land_hits[:5]}')
json.dump({'rute':'Venesia-Zara Adriatik','waypoint':ROUTE_VZ,'sampel':len(samples),'sampel_darat_di_luar_ujung':len(land_hits)},
          open(f'{ASET}/gate-rute-venesia-zara.json','w'),indent=1)

# ---------- definisi shot ----------
# cam=(lon,lat,lebar_derajat) ; pins=(nama,lon,lat,warna,sisi) ; shields=(nama,lon,lat,(c1,c2),lambang)
FR=(34,74,168); CHc=(34,74,168); VE=(190,84,44); HU=(158,44,52); AY=(176,128,26); PA=(170,138,50); BY=(122,52,132)
SHOTS=[
 dict(cam=(17,40.5,58),panel='still',caption='Rome, 1198 — Innocent calls a crusade',act=['Papal States','Kingdom of France','Republic of Venice','Byzantine Empire','Ayyubid Sultanate'],
   pins=[('ROME',12.49,41.89,PA,'r'),('JERUSALEM',35.21,31.77,AY,'l'),('FRANCE',2.5,47.5,FR,'l')],
   route=('call',[(12.49,41.89),(9.5,44.3),(6.5,46.2),(4.0,48.2)]),legend=['Territory wash = ruler','Shield = ruler / leader','City pin = named place']),
 dict(cam=(25,35.5,46),act=['Ayyubid Sultanate','Kingdom of France','Republic of Venice','Papal States','Byzantine Empire'],
   pins=[('EGYPT',28.6,27.6,AY,'l'),('JERUSALEM',35.21,31.77,AY,'r'),('CAIRO',31.24,30.04,AY,'l')],
   route=('plan',[(5.37,43.3),(8,41.5),(12,38.5),(16,36.5),(20,34.8),(25,32.8),(29.9,31.3)])),
 dict(cam=(2.0,48.8,15),act=['County of Champagne','Kingdom of France'],panel='still',caption='Écry, November 1199 — taking the cross',
   pins=[('ÉCRY',4.02,49.45,CHc,'r'),('CHAMPAGNE',4.3,48.7,CHc,'r'),('BLOIS',1.33,47.59,FR,'l')],
   shields=[('Champagne',4.6,49.9,(CHc,CREAM),'cross'),('Blois',0.9,48.15,(FR,CREAM),'cross')]),
 dict(cam=(3.5,48.3,17),act=['County of Champagne','Kingdom of France'],
   pins=[('CHAMPAGNE',4.3,48.7,CHc,'r')],gather=[(2.35,48.85),(1.33,47.59),(3.0,49.3),(5.0,48.2),(2.0,49.6)]),
 dict(cam=(34,32.5,30),act=['Ayyubid Sultanate'],hatch='syria',
   pins=[('AYYUBID SULTANATE',30.6,28.3,AY,'r')],legend=['Hatching = disputed / contested']),
 dict(cam=(33,32.8,29),act=['Ayyubid Sultanate'],hatch='syria',
   pins=[('DAMASCUS',36.29,33.51,AY,'r'),('ALEPPO',37.16,36.20,AY,'r'),('CAIRO',31.24,30.04,AY,'l')],
   shields=[("Saladin's sons",36.6,34.6,(AY,CREAM),'crescent'),('al-Adil',30.2,30.9,((140,100,20),CREAM),'crescent')]),
 dict(cam=(30.8,29.8,19),act=['Ayyubid Sultanate'],
   pins=[('CAIRO',31.24,30.04,AY,'r'),('EGYPT',29.5,27.8,AY,'l')],
   shields=[('al-Adil',32.3,30.7,((140,100,20),CREAM),'crescent')]),
 dict(cam=(8,45.8,30),act=['Kingdom of France','County of Champagne','Republic of Venice'],card='noships',
   pins=[('VENICE',12.34,45.44,VE,'r'),('CHAMPAGNE',4.3,48.7,CHc,'r')]),
 dict(cam=(11,44.9,16),act=['Republic of Venice','Papal States','Byzantine Empire','Ayyubid Sultanate'],panel='still',
   caption='Venice, spring 1201 — the contract',pins=[('VENICE',12.34,45.44,VE,'r')],
   shields=[('Venice',13.3,46.15,(VE,CREAM),'lion')]),
 dict(cam=(11.5,45.0,13),act=['Republic of Venice'],card='contract',pins=[('VENICE',12.34,45.44,VE,'r')]),
 dict(cam=(8.5,46.2,27),act=['Republic of Venice'],grey=['County of Champagne'],
   pins=[('MONTFERRAT',8.45,45.05,(120,90,160),'l'),('VENICE',12.34,45.44,VE,'r'),('CHAMPAGNE',4.3,48.7,(110,110,105),'r')],
   shields=[('Boniface',7.6,45.75,((120,90,160),CREAM),'cross')]),
 dict(cam=(12.0,45.1,12.5),act=['Republic of Venice'],card='arrived',pins=[('VENICE',12.34,45.44,VE,'r')],cogs=True),
 dict(cam=(12.0,45.1,12.5),act=['Republic of Venice'],card='debt',pins=[('VENICE',12.34,45.44,VE,'r')]),
 dict(cam=(13.8,44.85,11),act=['Republic of Venice','Kingdom of Hungary','Byzantine Empire'],zara='hungary',
   pins=[('VENICE',12.34,45.44,VE,'l'),('ZARA',15.23,44.12,HU,'r')],route=('sea',ROUTE_VZ),
   legend=['Arrow = sea route (Adriatic)','Hatching = disputed / rebel city']),
 dict(cam=(15.0,44.35,9.5),act=['Kingdom of Hungary','Republic of Venice'],zara='hungary',
   pins=[('ZARA',15.23,44.12,HU,'r'),('HUNGARY',16.9,45.95,HU,'r')],
   shields=[('Hungary',16.3,45.15,(HU,CREAM),'cross')]),
 dict(cam=(13.2,44.35,15),act=['Republic of Venice','Papal States','Kingdom of Hungary'],zara='hungary',panel='still',
   caption='1202 — Dandolo takes the cross',pins=[('VENICE',12.34,45.44,VE,'l'),('ZARA',15.23,44.12,HU,'r'),('ROME',12.49,41.89,PA,'r')],forbid=True),
 dict(cam=(14.6,44.25,10.5),act=['Republic of Venice','Kingdom of Hungary'],zara='venice',
   pins=[('VENICE',12.34,45.44,VE,'l'),('ZARA',15.23,44.12,VE,'r')],route=('sea',ROUTE_VZ),siege=True,
   shields=[('Venice',16.15,44.95,(VE,CREAM),'lion')]),
 dict(cam=(13.0,44.25,16),act=['Republic of Venice'],zara='venice',panel='still',
   caption='Zara, winter 1202–1203',pins=[('ZARA',15.23,44.12,VE,'r')]),
 dict(cam=(17,40,58),act=[],world=True,pins=[('ZARA',15.23,44.12,VE,'r'),('EGYPT',30.8,29.2,(120,110,90),'l')]),
]
assert len(SHOTS)==19
variants=[variant(s.get('act',[]),s.get('hatch'),s.get('zara'),s.get('grey',())) for s in SHOTS]
world=Image.open(f'{BASE}/peta/peta-dunia-1204-plain-v4-borderless.png').convert('RGB')

# ---------- font & label sobek ----------
def font(sz,bold=False,med=False):  # UI: Alegreya Sans
    fn='AlegreyaSans-Bold.ttf' if bold else 'AlegreyaSans-Medium.ttf' if med else 'AlegreyaSans-Regular.ttf'
    return ImageFont.truetype(f'{FD}/{fn}',int(round(sz)))
def map_font(sz,bold=True):  # peta: Alegreya SC (smcp)
    f=ImageFont.truetype(f'{FD}/Alegreya.ttf',int(round(sz)))
    try: f.set_variation_by_axes([700 if bold else 400])
    except Exception: pass
    return f
sys.path.insert(0,f'{BASE}/segmen-01/final-v36/builder-beku')
from collage import paper_piece
LABEL_PX=14.625
def buat_label(nama,col):
    f=map_font(LABEL_PX,True); tmp=ImageDraw.Draw(Image.new('RGBA',(10,10)))
    tw=int(tmp.textlength(nama,font=f))
    isi=Image.new('RGBA',(tw+20,23),(252,250,244,255)); dd=ImageDraw.Draw(isi)
    dd.rectangle([0,0,4,23],fill=col+(255,)); dd.text((9,3),nama,font=f,fill=col+(255,),features=['smcp'])
    return paper_piece(isi,seed=1204,edge=4,jag=2.6,angle=0)  # border sobek seragam
LABELS={}
def label(nama,col):
    if (nama,col) not in LABELS: LABELS[(nama,col)]=buat_label(nama,col)
    return LABELS[(nama,col)]
SHIELD_CACHE={}
def shield_img(c1,c2,emblem):
    if (c1,c2,emblem) in SHIELD_CACHE: return SHIELD_CACHE[(c1,c2,emblem)]
    S=3; w,h=34*S,42*S; im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    pts=[(2*S,2*S),(32*S,2*S),(32*S,20*S),(17*S,40*S),(2*S,20*S)]
    d.polygon(pts,fill=c1+(255,),outline=INK+(255,))
    d.polygon([(17*S,2*S),(32*S,2*S),(32*S,20*S),(17*S,40*S)],fill=c2+(255,))
    d.line(pts+[pts[0]],fill=INK+(255,),width=2*S)
    if emblem=='cross':
        d.rectangle([15*S,8*S,19*S,28*S],fill=(150,20,40,255)); d.rectangle([9*S,14*S,25*S,18*S],fill=(150,20,40,255))
    elif emblem=='crescent':
        d.ellipse([8*S,9*S,26*S,27*S],fill=(60,110,60,255)); d.ellipse([13*S,7*S,29*S,25*S],fill=c2+(255,))
    else: # lion disederhanakan: bintang emas (emblem generik, bukan klaim heraldik rinci)
        cx,cy=17*S,17*S
        star=[(cx+ (10*S if i%2==0 else 4*S)*math.cos(-math.pi/2+i*math.pi/5),
               cy+ (10*S if i%2==0 else 4*S)*math.sin(-math.pi/2+i*math.pi/5)) for i in range(10)]
        d.polygon(star,fill=(212,160,60,255),outline=INK+(255,))
    r=im.resize((34,42),Image.LANCZOS); SHIELD_CACHE[(c1,c2,emblem)]=r; return r

# subtitle cues <=42 kar, maks 2 baris
CUES_CACHE={}
def cues_for(text,dur):
    if text in CUES_CACHE: return CUES_CACHE[text]
    parts=[]; cur=''
    for w in text.split():
        if len(cur)+len(w)+1>78 and cur: parts.append(cur); cur=w
        else: cur=(cur+' '+w).strip()
    if cur: parts.append(cur)
    out=[]; total=sum(len(p) for p in parts); t=0
    for p in parts:
        d=dur*len(p)/total; lines=textwrap.wrap(p,42)[:2]
        out.append((t,t+d,lines)); t+=d
    CUES_CACHE[text]=out; return out

W,H,FPS=1280,720,30; MW,MH=1120,623
def smoother(u): u=min(max(u,0),1); return u*u*u*(u*(u*6-15)+10)
def cam_at(i,t):
    """dua fase: pan dulu (0-40% transisi), lalu zoom berjangkar (40-100%)."""
    cur=SHOTS[i]['cam']
    if i==0:
        u=smoother(t/2.4); return (cur[0],cur[1],cur[2]*(1.25-0.25*u))
    prev=SHOTS[i-1]['cam']; lt=t-rows[i]['offset_lokal_dtk']
    if lt>=2.4: return cur
    pan=smoother(lt/0.96) if lt<0.96 else 1.0
    zoom=smoother((lt-0.96)/1.44) if lt>0.96 else 0.0
    lon=prev[0]+(cur[0]-prev[0])*pan; lat=prev[1]+(cur[1]-prev[1])*pan
    vw=math.exp(math.log(prev[2])+(math.log(cur[2])-math.log(prev[2]))*zoom)
    return (lon,lat,vw)
def shot_at(t):
    i=0
    for j,r in enumerate(rows):
        if t>=r['offset_lokal_dtk']: i=j
    return i
def to_screen(lon,lat,cam):
    clon,clat,vw=cam; vh=vw*MH/MW/math.cos(math.radians(40))*1.0
    # vw = lebar derajat lon; tinggi derajat lat = vw*(MH/MW)/cos40? px/deg lon=PPD*cos, lat=PPD
    vh=vw*math.cos(math.radians(40))*MH/MW
    x=(lon-(clon-vw/2))/vw*MW; y=((clat+vh/2)-lat)/vh*MH
    return x,y
def map_crop(variant_img,cam):
    clon,clat,vw=cam; vh=vw*math.cos(math.radians(40))*MH/MW
    x0,y0=XY(clon-vw/2,clat+vh/2); x1,y1=XY(clon+vw/2,clat-vh/2)
    # jepit ke kanvas dengan geser
    dx=min(max(0,-x0),max(0,CW-x1)) if x0<0 else -min(0,CW-x1)
    dy=min(max(0,-y0),max(0,CH-y1)) if y0<0 else -min(0,CH-y1)
    box=(x0+dx,y0+dy,x1+dx,y1+dy)
    return variant_img.crop([int(v) for v in box]).resize((MW,MH),Image.BILINEAR),(dx,dy,vw,vh)
def screen_xy(lon,lat,cam,shift):
    dx,dy,vw,vh=shift; clon,clat,_=cam
    x,y=XY(lon,lat); x0,y0=XY(clon-vw/2,clat+vh/2)
    return ((x-(x0+dx))/(vw*PPD*math.cos(math.radians(40)))*MW,
            (y-(y0+dy))/(vh*PPD)*MH)

def draw_route(d,pts,cam,shift,prog,color,dashed=False,width=7):
    sp=[screen_xy(lon,lat,cam,shift) for lon,lat in pts]
    # Catmull-Rom halus
    ext=[sp[0]]+sp+[sp[-1]]; fine=[]
    for i in range(len(ext)-3):
        p0,p1,p2,p3=ext[i:i+4]
        for j in range(32):
            u=j/32; u2,u3=u*u,u*u*u
            fine.append(tuple(0.5*((2*p1[k])+(-p0[k]+p2[k])*u+(2*p0[k]-5*p1[k]+4*p2[k]-p3[k])*u2+(-p0[k]+3*p1[k]-3*p2[k]+p3[k])*u3) for k in (0,1)))
    fine.append(sp[-1])
    n=max(2,int(len(fine)*prog)); seg=fine[:n]
    # pita solid meruncing: lingkaran rapat sepanjang jalur (tanpa titik/putus)
    # garis titik: tebal 4px, dash 14, gap 10, jalan 350px/dtk
    off=(CUR.get('lt',0)*350)%24; acc=0.0
    for (x1,y1),(x2,y2) in zip(seg,seg[1:]):
        ln=math.hypot(x2-x1,y2-y1); pos=(acc+off)%24
        if pos<14:
            d.line([x1,y1,x2,y2],fill=(244,236,216,235),width=7)
            d.line([x1,y1,x2,y2],fill=color+(255,),width=4)
        acc+=ln
    if prog>0.03 and len(seg)>4:
        ex,ey=seg[-1]; px,py=seg[-min(8,len(seg))]; ang=math.atan2(ey-py,ex-px)
        for wd,col,sc in [(width+5,(244,236,216,235),1.18),(width+2,INK+(235,),1.08),(width,color+(255,),1.0)]:
            L=28*sc; Wd=14*sc
            tip=(ex+math.cos(ang)*L*0.55,ey+math.sin(ang)*L*0.55)
            lft=(ex+math.cos(ang+2.55)*Wd,ey+math.sin(ang+2.55)*Wd)
            rgt=(ex+math.cos(ang-2.55)*Wd,ey+math.sin(ang-2.55)*Wd)
            back=(ex-math.cos(ang)*L*0.30,ey-math.sin(ang)*L*0.30)
            d.polygon([tip,lft,back,rgt],fill=col)
    return seg[-1] if seg else None

REL_NAMES=['Innocent calls','Egypt, the target','Écry 1199','Army gathers','Target divided','Saladin’s heirs',
 'al-Adil in Egypt','No ships, no money','Venice contract','85,000 marks','Boniface leads','12,000 arrive',
 'Half paid — debt','Deal: take Zara','Zara, Christian city','Dandolo joins','Zara falls','Crosses on walls','Not Egypt']
stills={}; PANEL_CACHE={}
for i,r in enumerate(rows):
    if SHOTS[i].get('panel')=='still' and r['still']['file']:
        stills[i]=Image.open(f"{BASE}/{r['still']['file']}").convert('RGB')

BORDER_PAPER=(110,92,72); PAPER_FILL=(246,239,222)
def torn_rect(frame,x,y,w,h,fill=PAPER_FILL,width=2):  # border kertas satu gaya 2px sudut~6
    """Border kertas sobek satu gaya: warna/ketebalan/amplitudo sama di semua elemen."""
    ov=Image.new('RGBA',frame.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
    pts=[]; step=14
    import random as _r; rng=_r.Random(1204)
    for xx in range(x,x+w,step): pts.append((xx,y+rng.uniform(-2,2)))
    for yy in range(y,y+h,step): pts.append((x+w+rng.uniform(-2,2),yy))
    for xx in range(x+w,x,-step): pts.append((xx,y+h+rng.uniform(-2,2)))
    for yy in range(y+h,y,-step): pts.append((x+rng.uniform(-2,2),yy))
    d.polygon([(px+3,py+4) for px,py in pts],fill=(60,45,30,90))  # bayangan kertas sobek, TANPA garis border (Skipper 2026-12-15)
    if fill: d.polygon(pts,fill=fill+(245,))
    frame.paste(Image.alpha_composite(frame.convert('RGBA'),ov).convert('RGB'),(0,0))
    return ImageDraw.Draw(frame,'RGBA')
def paste_fade(frame,img,x,y,alpha,scale=1.0):
    if alpha<=0: return
    im=img.convert('RGBA')
    if abs(scale-1)>0.01:
        im=im.resize((max(1,int(im.width*scale)),max(1,int(im.height*scale))),Image.LANCZOS)
        x-= (im.width-img.width)//2; y-=(im.height-img.height)//2
    if alpha<1:
        a=im.getchannel('A').point(lambda v:int(v*alpha)); im.putalpha(a)
    frame.paste(im,(int(x),int(y)),im)
def ease_in(lt,delay=0.0,dur=0.6):
    return smoother(min(max((lt-delay)/dur,0),1))
def draw_card(frame,kind,prog):
    d=ImageDraw.Draw(frame,'RGBA')
    x,y,w,h=28,118,470,300
    d=torn_rect(frame,x,y,w,h)
    tx=x+26; ty=y+22
    def T(s,sz,bold=False,col=INK,dy=34):
        nonlocal ty; d.text((tx,ty),s,font=font(sz,bold),fill=col+(255,)); ty+=dy
    if kind=='noships':
        T('The crusade, 1200–1201',20,True); T('Ships:  none',30,True,(150,20,40),44); T('Money to hire them:  none',24,False,INK,40)
        T('An army with a target —',19); T('and no way to reach it.',19)
    elif kind=='contract':
        T('The Venice contract, 1201',20,True)
        T('33,500 men',32,True,VE,46); T('4,500 horses',32,True,VE,46)
        T('Price: 85,000 silver marks',25,True,INK,40); T('Fixed — however many came.',19)
    elif kind=='arrived':
        T('Venice, summer 1202',20,True)
        T('Promised: 33,500',21,False,INK,34)
        d.rectangle([tx,ty,tx+400,ty+26],fill=(200,190,170,255))
        d.rectangle([tx,ty,tx+400*prog,ty+26],fill=(150,145,135,255)); ty+=40
        T('Arrived: 12,000',26,True,(150,20,40),40)
        d.rectangle([tx,ty,tx+400*12000/33500*prog,ty+26],fill=VE+(255,)); ty+=44
        T('The ships were ready. The men were not there.',17)
    elif kind=='debt':
        T('85,000 silver marks',24,True)
        d.rectangle([tx,ty+6,tx+400,ty+40],outline=INK+(255,),width=2)
        d.rectangle([tx,ty+6,tx+400*0.52*prog,ty+40],fill=(90,140,90,255))
        d.rectangle([tx+400*0.52*prog,ty+6,tx+400*prog,ty+40],fill=(150,20,40,255)); ty+=58
        T('Paid: little more than half',20,False,(60,110,60),34)
        T('The rest: DEBT',26,True,(150,20,40),40)


# ===== v3: REGION MAP TERKUNCI basis-v5 per shot (vonis Skipper) =====
# Bukan basis dunia dizoom: pipeline render_region_basis_v5_20261214 /
# render_peta_regional_uji90 (wash cat-air persis v5, relief RUG, paper_grade),
# densitas region event .38 / latar .16 / vasal .08, semua area berwarna,
# arsir vasal/sengketa, label wilayah, kota penting. Dunia hanya shot penutup.
sys.path.insert(0,f'{BASE}/peta/regional')
import render_peta_regional_uji90 as R
from scipy import ndimage as _ndi
R.W,R.H=1680,945
SHORT={"Holy Roman Empire":"HRE","Byzantine Empire":"BYZANTINE EMPIRE","Kingdom of France":"FRANCE",
 "Angevin Empire":"ANGEVIN","Republic of Venice":"VENICE","Ayyubid Sultanate":"AYYUBID",
 "Second Bulgarian Empire":"BULGARIA","Kingdom of Hungary":"HUNGARY","Kingdom of Jerusalem":"JERUSALEM",
 "Papal States":"PAPAL STATES","Sultanate of Rum":"RUM","Kingdom of Sicily":"SICILY",
 "County of Champagne":"CHAMPAGNE","County of Flanders":"FLANDERS","Great Seljuk Empire":None,
 "Principality of Galicia-Volhynia":None,"Halych-Volhynia occupation":"GALICIA-VOLHYNIA",
 "Kimek-Kipchak confederation":"KIPCHAK STEPPE","Tibetans":"TIBET (FRAGMENTED)"}
def short_name(n):
    if n in SHORT: return SHORT[n]
    for pre in ("Giudicato of ","Kingdom of ","County of ","Duchy of ","Empire of ","Sultanate of ","Republic of ","Principality of "):
        if n.startswith(pre): n=n[len(pre):]
    return n.upper()
# Cliopatria snapshot 1200 (tahun Blok 1)
CLIO1200=[]
for _ft in json.load(open(f'{BASE}/peta/cliopatria.geojson'))['features']:
    _p=_ft['properties']
    if _p.get('Type')!='POLITY' or _p['Name'].startswith('('): continue
    if not (_p['FromYear']<=1200<=_p['ToYear']): continue
    if SHORT.get(_p['Name'],'x') is None: continue
    _g=_ft['geometry']; _polys=_g['coordinates'] if _g['type']=='MultiPolygon' else [_g['coordinates']]
    _polys=[[np.asarray(r,float) for r in poly] for poly in _polys]
    _pts=np.vstack([poly[0] for poly in _polys])
    CLIO1200.append((_p['Name'],_polys,(_pts[:,0].min(),_pts[:,1].min(),_pts[:,0].max(),_pts[:,1].max())))
print('cliopatria 1200 polity',len(CLIO1200),flush=True)
PALETTE=[(150,90,60),(90,130,90),(70,100,150),(160,120,50),(130,70,110),(60,130,130),
         (170,80,70),(110,110,60),(80,80,140),(190,140,80),(100,150,110),(150,60,90)]
def polity_col(name):
    if name in SPEC: return SPEC[name]
    if name=='Holy Roman Empire': return (176,138,72)
    h=int(hashlib.md5(name.encode()).hexdigest()[:6],16); return PALETTE[h%len(PALETTE)]
VASAL={'County of Champagne','County of Flanders','Duchy of Brittany'}
VASAL_TUAN={'County of Champagne':(34,74,168),'County of Flanders':(34,74,168),'Duchy of Brittany':(200,120,40)}  # sewarna tuan, opacity rendah, bukan arsir
CITIES=[('PARIS',2.35,48.85),('ROUEN',1.10,49.44),('REIMS',4.03,49.26),('TROYES',4.07,48.30),
 ('ROME',12.49,41.89),('VENICE',12.34,45.44),('ZARA',15.23,44.12),('CONSTANTINOPLE',28.97,41.01),
 ('JERUSALEM',35.21,31.77),('CAIRO',31.24,30.04),('DAMASCUS',36.29,33.51),('ALEPPO',37.16,36.20),
 ('ANTIOCH',36.16,36.20),('ACRE',35.08,32.79),('MARSEILLE',5.37,43.30),('GENOA',8.93,44.41),
 ('BUDAPEST',19.05,47.50),('THESSALONICA',22.94,40.64),('ATHENS',23.73,37.98),('ALEXANDRIA',29.92,31.20)]
def fast_land(fr,bbox):
    im=Image.new('L',(R.W,R.H),0); d=ImageDraw.Draw(im)
    for ring in R.LAND_RINGS:
        if ring[:,0].max()<bbox[0] or ring[:,0].min()>bbox[2] or ring[:,1].max()<bbox[1] or ring[:,1].min()>bbox[3]: continue
        pts=fr.proj(ring[:,0],ring[:,1])
        if len(pts)>=3: d.polygon(pts.ravel().tolist(),fill=255)
    return np.asarray(im)>0
def fast_mask(fr,polys):
    im=Image.new('L',(R.W,R.H),0); d=ImageDraw.Draw(im)
    for poly in polys:
        pts=fr.proj(poly[0][:,0],poly[0][:,1])
        if len(pts)>=3: d.polygon(pts.ravel().tolist(),fill=255)
        for hole in poly[1:]:
            hp=fr.proj(hole[:,0],hole[:,1])
            if len(hp)>=3: d.polygon(hp.ravel().tolist(),fill=0)
    return np.asarray(im)>0
FRAMES=[]; variants=[]; gate_region=[]
for si,s in enumerate(SHOTS):
    clon,clat,vwdeg=s['cam']
    width_km=vwdeg*111.32*math.cos(math.radians(clat))
    fr=R.Frame(clon,clat,width_km); FRAMES.append(fr)
    if s.get('world'):
        variants.append(world.resize((MW,MH),Image.LANCZOS)); continue
    bbox=R.frame_bbox(fr,pad_deg=1.0); land=fast_land(fr,bbox)
    masks={}
    for name,polys,bb in CLIO1200:
        if bb[2]<bbox[0] or bb[0]>bbox[2] or bb[3]<bbox[1] or bb[1]>bbox[3]: continue
        m=fast_mask(fr,polys)&land
        if m.sum()>=30: masks[name]=m
    a_land,e_land=R.wash(land.astype(np.float32),1204+si,R.LAND_DENS)
    Srel,RUG=R.relief(fr,a_land)
    k=(0.55*RUG)[...,None]
    land_col=np.asarray(R.LAND_WASH,np.float32)*(1-k)+np.asarray(R.MOUNT_COL,np.float32)*k
    arr=np.empty((R.H,R.W,3),np.float32); arr[:]=R.PAPER
    arr=R.lay(arr,a_land,e_land,land_col,R.EDGE_DARK_LAND)
    ev_any=np.zeros((R.H,R.W),np.float32); covered=np.zeros((R.H,R.W),bool)
    act=set(s.get('act',[])); grey=set(s.get('grey',()))
    for name,m in sorted(masks.items(),key=lambda kv:-kv[1].sum()):
        if name=='Holy Roman Empire': dens,col=0.34,(176,138,72)
        elif name in grey: dens,col=0.30,(120,118,112)
        elif name in VASAL: dens,col=(0.20 if name in act else 0.10),VASAL_TUAN[name]
        elif name in act: dens,col=0.38,polity_col(name)
        else: dens,col=0.16,polity_col(name)
        a,e=R.wash(m.astype(np.float32),2000+si*37+(sum(name.encode())%500),dens)
        a=np.where(m,a,0).astype(np.float32); e=np.where(m,e,0).astype(np.float32)
        arr=R.lay(arr,a,e,col,R.EDGE_DARK_EVENT)
        ev_any=np.clip(ev_any+a,0,1); covered|=m
    sisa=land&~covered
    cov=float((land&covered).sum()/max(land.sum(),1)*100)
    if sisa.sum()>0:
        a,e=R.wash(sisa.astype(np.float32),2900+si,0.20)
        a=np.where(sisa,a,0).astype(np.float32); e=np.where(sisa,e,0).astype(np.float32)
        arr=R.lay(arr,a,e,(150,140,110),R.EDGE_DARK_EVENT)
    # arsir vasal + sengketa
    yy,xx=np.mgrid[0:R.H,0:R.W]; diag=((xx+yy)%21)<4
    hatch_names=[]  # vasal bukan otomatis arsir; arsir hanya tanah sengketa (Syria/Zara di bawah)
    for name in hatch_names:
        col=np.asarray(polity_col(name),np.float32); m=masks[name]&diag
        arr[m]=arr[m]*0.55+col*0.45
    if s.get('hatch')=='syria' and 'Ayyubid Sultanate' in masks:
        m=masks['Ayyubid Sultanate'].copy()
        m[:int(fr.p1(0,38)[1]),:]=False; m[int(fr.p1(0,31.8)[1]):,:]=False
        mm=m&diag; col=np.asarray((120,70,20),np.float32)
        arr[mm]=arr[mm]*0.45+col*0.55
    if s.get('zara'):
        zx,zy=fr.p1(*ZARA); zm=Image.new('L',(R.W,R.H),0)
        ImageDraw.Draw(zm).ellipse([zx-16,zy-16,zx+16,zy+16],fill=255)
        m=(np.asarray(zm)>0)&land
        col=np.asarray((158,44,52) if s['zara']=='hungary' else (190,84,44),np.float32)
        arr[m]=arr[m]*0.45+col*0.55
        if s['zara']=='hungary':
            mm=m&diag; arr[mm]=arr[mm]*0.5+np.asarray(CREAM,np.float32)*0.5
    RELIEF_REGION=12  # bertingkat Skipper: region 10-14, taktis 14-18, war 18-22 (satu relief ala war)
    arr=arr*(1+(RELIEF_REGION/150)*Srel*(a_land*(1-0.5*ev_any)))[...,None]
    dist=_ndi.distance_transform_edt(~land)
    for d0,alpha in ((8,0.30),(17,0.16)):
        line=np.clip(1-np.abs(dist-d0)/2.5,0,1)*alpha
        arr=R.lay(arr,line.astype(np.float32),np.zeros_like(line,np.float32),R.WATER_COL,0.0)
    arr=R.paper_grade(arr,1204+si)
    img=Image.fromarray(np.clip(arr,0,255).astype(np.uint8)).convert('RGBA')
    d=ImageDraw.Draw(img,'RGBA')
    # border polity tipis + pantai
    for name,polys,bb in CLIO1200:
        if name not in masks: continue
        for poly in polys:
            pts=fr.proj(poly[0][:,0],poly[0][:,1])
            if len(pts)>=3: d.line([tuple(p) for p in pts]+[tuple(pts[0])],fill=R.BORDER+(105,),width=1,joint='curve')
    for ring in R.LAND_RINGS:
        if ring[:,0].max()<bbox[0] or ring[:,0].min()>bbox[2] or ring[:,1].max()<bbox[1] or ring[:,1].min()>bbox[3]: continue
        pts=fr.proj(ring[:,0],ring[:,1])
        if len(pts)>=3: d.line([tuple(p) for p in pts]+[tuple(pts[0])],fill=R.COAST+(215,),width=2,joint='curve')
    # label wilayah (terbesar dulu, maks 10) serif renggang halo
    placed=[]
    for name,m in sorted(masks.items(),key=lambda kv:-kv[1].sum())[:14]:
        if len(placed)>=10: break
        ys,xs=np.nonzero(m)
        if len(xs)<2500: continue
        cx,cy=float(np.median(xs)),float(np.median(ys))
        if not (60<cx<R.W-60 and 40<cy<R.H-40): continue
        if any(abs(cx-px)<170 and abs(cy-py)<52 for px,py in placed): continue
        txt=short_name(name)
        if txt in {p[0] for p in s.get('pins',[])}: continue  # label dasar sembunyi saat tag muncul
        px=30  # =20px layar, seragam
        f=R.font(px,'serif-bold')
        R.spaced_text(d,cx,cy,txt,f,(52,40,28,205),2)
        placed.append((cx,cy))
    # kota penting dalam frame
    for nama,lon,lat in CITIES:
        if nama in {p[0] for p in s.get('pins',[])}: continue  # label dasar sembunyi saat tag muncul
        x,y=fr.p1(lon,lat)
        if 30<x<R.W-120 and 30<y<R.H-30:
            d.ellipse([x-6,y-6,x+6,y+6],fill=(246,238,218,255),outline=(52,40,28,255),width=2)
            f=R.font(22,'serif-bold')  # 14,625px layar
            d.text((x+11,y-13),nama,font=f,fill=(52,40,28,225),stroke_width=3,stroke_fill=(244,236,216,220))
    variants.append(img.convert('RGB'))
    gate_region.append({'shot':rows[si]['kode'],'lebar_km':round(width_km),'polity':len(masks),
                        'cakupan_darat_pct':round(cov,1),'sisa_netral_pct':round(100-cov,1),
                        'label_wilayah':len(placed),'arsir':hatch_names})
    print('region terkunci',rows[si]['kode'],'lebar_km',round(width_km),'polity',len(masks),'cakupan',round(cov,1),flush=True)
variants[13].save(f'{ASET}/kanvas-region-terkunci-zara-20261215.png')
variants[0].save(f'{ASET}/kanvas-region-terkunci-b1-01-20261215.png')
json.dump(gate_region,open(f'{ASET}/gate-region-terkunci-blok01.json','w'),indent=1)
CUR={'si':0,'lt':99}
def map_crop(si):
    return variants[si].resize((MW,MH),Image.LANCZOS),si
def _xy(fr,lon,lat):
    x,y=fr.p1(lon,lat); return x/R.W*MW,y/R.H*MH
def screen_xy(lon,lat,cam,shift):
    si=shift; x,y=_xy(FRAMES[si],lon,lat)
    if si>0 and CUR['lt']<1.6 and not SHOTS[si].get('world'):
        px,py=_xy(FRAMES[si-1],lon,lat); u=smoother(CUR['lt']/1.6)
        return px+(x-px)*u,py+(y-py)*u
    return x,y

silent='/tmp/blok01-v5-silent.mp4'
proc=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
 '-an','-c:v','libx264','-pix_fmt','yuv420p','-crf','17','-preset','veryfast',silent],
 stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
N=int(round(DUR*FPS)); sheet_idx={int((r['offset_lokal_dtk']+r['vo']['durasi_dtk']*0.62)*FPS):r['kode'] for r in rows}
sheet=[]
SAMPLE=os.environ.get('SAMPLE')
_times=sorted(sheet_idx) if SAMPLE else range(N)
for i in _times:
    t=i/FPS; si=shot_at(t); s=SHOTS[si]; lt=t-rows[si]['offset_lokal_dtk']; CUR['si']=si; CUR['lt']=lt
    cam=cam_at(si,t)
    frame=Image.new('RGB',(W,H),(43,36,29))
    if s.get('world'):
        mp=world.resize((MW,MH),Image.LANCZOS); shift=(0,0,1,1)
        # blend dari taktis Zara ke dunia 2,4 dtk
        if lt<1.6:
            prev,_=map_crop(si-1)
            mp=Image.blend(prev,mp,smoother(lt/1.6))
        frame.paste(mp,(0,0)); d=ImageDraw.Draw(frame,'RGBA')
        # Zara berwarna, Mesir gelap: titik + label di posisi Robinson kasar
        for nama,lon,lat,col,side in s['pins']:
            # aproksimasi Robinson dari prolog proj diskala MW/MH
            RX=[1,.9986,.9954,.99,.9822,.973,.96,.9427,.9216,.8962,.8679,.835,.7986,.7597,.7186,.6732,.6213,.5722,.5322]
            RY=[0,.062,.124,.186,.248,.31,.372,.434,.4958,.5571,.6176,.6769,.7346,.7903,.8435,.8936,.9394,.9761,1]
            a=abs(lat); ii=min(int(a//5),17); f=(a-ii*5)/5
            rx=RX[ii]*(1-f)+RX[ii+1]*f; ry=RY[ii]*(1-f)+RY[ii+1]*f
            px=MW/2+0.8487*math.radians(lon)*rx*(MW/(2*0.8487*math.pi))*1.02
            py=MH/2-1.3523*ry*(MH/(2*1.3523))*0.92
            d.ellipse([px-7,py-7,px+7,py+7],fill=col+(255,),outline=CREAM+(255,),width=2)
            lab=label(nama,col); frame.paste(lab,(int(px+14),int(py-11)),lab)
        d=ImageDraw.Draw(frame,'RGBA')
    else:
        mp,shift=map_crop(si)
        # drift sangat pelan dalam shot (<=1,5%, tidak dihitung gerakan)
        _du=min(lt/max(rows[si]['vo']['durasi_dtk'],1),1); _sc=1.015-0.015*_du
        _cw,_ch=int(MW/_sc),int(MH/_sc)
        mp=mp.crop(((MW-_cw)//2,(MH-_ch)//2,(MW+_cw)//2,(MH+_ch)//2)).resize((MW,MH),Image.BILINEAR)
        if si>0 and lt<1.6 and not SHOTS[si-1].get('world'):
            prev,_=map_crop(si-1); u=smoother(lt/1.6)
            pc,cc=SHOTS[si-1]['cam'],s['cam']
            # skala prev relatif cur + geser pusat (derajat -> px layar cur)
            k=(pc[2]/cc[2])**u  # >1 bila zoom masuk: prev membesar menuju cur
            dx=(pc[0]-cc[0])/cc[2]*MW*u; dy=-(pc[1]-cc[1])/(cc[2]*math.cos(math.radians(40))*MH/MW)*MH*u
            # affine inverse: layar -> prev
            a=1/k; cx0,cy0=MW/2,MH/2
            warped=prev.transform((MW,MH),Image.AFFINE,
                (a,0,cx0-a*(cx0+dx),0,a,cy0-a*(cy0+dy)),resample=Image.BILINEAR,fillcolor=(238,229,208))
            mp=Image.blend(warped,mp,smoother(min(max((lt-1.2)/0.4,0),1)))
        frame.paste(mp,(0,0)); d=ImageDraw.Draw(frame,'RGBA')
        # rute
        if s.get('route'):
            kind,pts=s['route']
            prog=smoother(min(max((lt-0.6)/3.2,0),1)) if kind=='sea' and si in (13,16) else smoother(min(max((lt-0.4)/2.6,0),1))
            if si==16: prog=smoother(min(max((lt-0.2)/2.2,0),1))
            col=VE if kind=='sea' else (160,50,40) if kind=='call' else (150,60,50)
            draw_route(d,pts,cam,shift,prog,col,dashed=False,width=7 if kind=='sea' else 6)
            if kind=='plan':
                ex,ey=screen_xy(24,33.6,cam,shift)
                lab=label('PLAN: STRIKE EGYPT',(150,60,50)); frame.paste(lab,(int(ex),int(ey)),lab); d=ImageDraw.Draw(frame,'RGBA')
        if s.get('gather'):
            cx,cy=screen_xy(4.3,48.7,cam,shift)
            for k,(lon,lat) in enumerate(s['gather']):
                gx,gy=screen_xy(lon,lat,cam,shift); u=smoother(min(max((lt-0.4-k*0.35)/1.4,0),1))
                x=gx+(cx-gx)*u*0.75; y=gy+(cy-gy)*u*0.75
                d.ellipse([x-6,y-6,x+6,y+6],fill=(150,20,40,255),outline=CREAM+(255,),width=2)
        if s.get('cogs'):
            for k,(lon,lat) in enumerate([(12.05,45.28),(12.55,45.30),(12.30,45.18)]):
                x,y=screen_xy(lon,lat,cam,shift)
                d.polygon([(x-16,y+8),(x+16,y+8),(x+10,y+16),(x-10,y+16)],fill=(110,80,50,255),outline=INK+(255,))
                d.line([x,y+8,x,y-20],fill=INK+(255,),width=3)
                d.polygon([(x,y-20),(x+15,y-8),(x,y-2)],fill=CREAM+(255,),outline=INK+(255,))
        if s.get('siege'):
            zx,zy=screen_xy(*ZARA,cam,shift)
            if lt>1.8:  # kepungan setengah lingkar dari laut (barat)
                d.arc([zx-58,zy-58,zx+58,zy+58],start=95,end=265,fill=(150,20,40,255),width=7)
            if lt>3.4:  # X kontak saat fell
                r=17; d.line([zx-r,zy-r,zx+r,zy+r],fill=(200,25,35,255),width=8)
                d.line([zx-r,zy+r,zx+r,zy-r],fill=(200,25,35,255),width=8)
        if s.get('forbid'):
            rx,ry=screen_xy(12.49,41.89,cam,shift)
            if lt>5.5:
                d.ellipse([rx-20,ry-20,rx+20,ry+20],outline=(200,25,35,255),width=6)
                d.line([rx-14,ry+14,rx+14,ry-14],fill=(200,25,35,255),width=6)
        # perisai + nama menempel
        for _k,(nama,lon,lat,(c1,c2),emb) in enumerate(s.get('shields',[])):
            x,y=screen_xy(lon,lat,cam,shift)
            if -40<x<MW+40 and -40<y<MH:
                u=ease_in(lt,0.1*_k,0.35)*(1-ease_in(lt,rows[si]['vo']['durasi_dtk']-0.25,0.25)); sh=shield_img(c1,c2,emb)
                paste_fade(frame,sh,x-17,y-21,u,0.7+0.3*u)
                d=ImageDraw.Draw(frame,'RGBA'); f=font(12,True); tw=d.textlength(nama,font=f)
                if u>0:
                    d=torn_rect(frame,int(x-tw/2-5),int(y+22),int(tw+10),18)
                    d.text((x-tw/2,y+24),nama,font=f,fill=INK+(int(255*u),))
        # pin + label sobek di samping pin (tidak menutupi lokasi)
        for nama,lon,lat,col,side in s.get('pins',[]):
            x,y=screen_xy(lon,lat,cam,shift)
            if not (-60<x<MW+20 and -20<y<MH): continue
            u=ease_in(lt,0,0.35)*(1-ease_in(lt,rows[si]['vo']['durasi_dtk']-0.25,0.25)); r=(11+5*math.sin(min(lt*2.6,math.pi)) if lt<1.4 else 11)*(0.7+0.3*u)
            d.ellipse([x-r,y-r,x+r,y+r],outline=(255,240,200,int(255*u)),width=3)
            d.ellipse([x-5,y-5,x+5,y+5],fill=col+(int(255*u),),outline=CREAM+(int(255*u),),width=2)
            lab=label(nama,col)
            lx=int(x+r+12) if side=='r' else int(x-r-12-lab.width)
            lx=min(max(lx,4),MW-lab.width-4); ly=int(min(max(y-lab.height/2,4),MH-lab.height-4))
            paste_fade(frame,lab,lx,ly,u,0.85+0.15*u); d=ImageDraw.Draw(frame,'RGBA')
    # panel still / kartu fakta
    if si in stills and s.get('pins'):
        # marker aktif ke (979,311): geser area peta (pin ikut), panel kiri 830x467
        _n,_lon,_lat,_c,_side=s['pins'][0]
        _x,_y=screen_xy(_lon,_lat,cam,shift) if not s.get('world') else (979,311)
        _dx,_dy=int(round(979-_x)),int(round(311-_y))
        _dx=max(-420,min(420,_dx)); _dy=max(-220,min(220,_dy))
        _u=ease_in(lt,0,1.2)
        _dx=int(round(_dx*_u)); _dy=int(round(_dy*_u))
        _map=np.asarray(frame.crop((0,0,MW,MH)))
        _pad=np.pad(_map,((1250,1250),(1250,1250),(0,0)),mode='constant',constant_values=((238,238),(229,229),(208,208)))
        _bg=Image.fromarray(_pad[1250-_dy:1250-_dy+MH,1250-_dx:1250-_dx+MW])
        frame.paste(_bg,(0,0)); d=ImageDraw.Draw(frame,'RGBA')
    if si in stills:
        im=stills[si]; pw,ph=640,360; px,py=24,78
        u=min(lt/rows[si]['vo']['durasi_dtk'],1); sc=1.03+0.03*u
        key=(si,int(u*20))
        if key not in PANEL_CACHE:
            cw,ch=int(im.width/sc),int(im.height/sc)
            PANEL_CACHE[key]=im.crop(((im.width-cw)//2,(im.height-ch)//2,(im.width+cw)//2,(im.height+ch)//2)).resize((pw,ph),Image.BILINEAR)
        crop=PANEL_CACHE[key].copy()
        fade=ease_in(lt,1.2,0.6)
        if fade<1: crop=Image.blend(frame.crop((px,py,px+pw,py+ph)),crop,fade)
        d=torn_rect(frame,px-10,py-10,pw+20,ph+20,fill=(246,239,222))  # mat kertas sobek di belakang still
        frame.paste(crop,(px,py)); d=ImageDraw.Draw(frame,'RGBA')
        cap=s.get('caption','')
        d.rectangle([px,py+ph-38,px+pw,py+ph],fill=(38,30,22,215))
        d.text((px+14,py+ph-30),cap,font=font(17,True),fill=CREAM+(255,))
        d.text((px+12,py+10),'AI generated',font=font(22,True),fill=(255,246,220,255),
               stroke_width=2,stroke_fill=(40,30,20,255))
    if s.get('card'):
        _cf=frame.copy(); draw_card(_cf,s['card'],smoother(min(max((lt-0.5)/2.2,0),1)))
        frame.paste(Image.blend(frame,_cf,ease_in(lt,0,0.6)),(0,0)); d=ImageDraw.Draw(frame,'RGBA')
    # legenda maks 3, hanya shot kemunculan simbol
    if s.get('legend'):
        lx,ly=(700 if si in stills else 18),MH-24-26*len(s['legend'])  # legenda tidak tertutup still 640x360
        d=torn_rect(frame,lx-6,ly-6,306,MH-14-(ly-6))
        for k,txt in enumerate(s['legend']):
            d.text((lx+6,ly+k*26),txt,font=font(15),fill=INK+(255,))
    # tahun layar kiri atas
    yr=rows[si]['tahun_layar']; f=font(20,True); tw=d.textlength(yr,font=f)
    d=torn_rect(frame,16,14,int(tw+28),38,fill=(74,63,50))
    d.text((30,21),yr,font=f,fill=CREAM+(255,))
    # rel kanan 160 (v6.5)
    d.rectangle([MW,0,W,MH],fill=(84,74,62,255))
    d.rectangle([MW,0,W,54],fill=(178,74,32,255))
    d.text((MW+12,7),'1198–1203',font=font(14,True),fill=CREAM+(255,))
    d.text((MW+12,28),'THE CRUSADE',font=font(13,True),fill=CREAM+(255,))
    for j in range(max(0,si-8),si+1):
        yy=78+(j-max(0,si-8))*52
        if j==si: d.rectangle([MW+4,yy-4,W-4,yy+42],fill=(246,239,222,255))
        col=INK if j==si else CREAM
        d.ellipse([MW+12,yy+4,MW+22,yy+14],outline=col+(255,),width=2)
        d.text((MW+28,yy),rows[j]['tahun_layar'],font=font(12,True),fill=col+(255,))
        d.text((MW+28,yy+17),REL_NAMES[j][:17],font=font(11),fill=col+(235,))
    d.rectangle([MW+4,543,W-4,589],fill=(246,239,222,255))
    d.text((MW+14,550),rows[si]['tahun_layar'],font=font(14,True),fill=INK+(255,))
    d.text((MW+14,569),REL_NAMES[si][:18],font=font(12,med=True),fill=INK+(255,))
    # subtitle band 97px
    d.rectangle([0,MH,W,H],fill=(38,30,22,255))
    vo_dur=rows[si]['vo']['durasi_dtk']
    if lt<=vo_dur:
        for a,b,lines in cues_for(rows[si]['teks'],vo_dur):
            if a<=lt<b:
                f3=font(23); y=MH+16 if len(lines)>1 else MH+34
                for ln in lines:
                    tw=d.textlength(ln,font=f3); d.text(((MW-tw)/2,y),ln,font=f3,fill=(255,250,235,255)); y+=30
    proc.stdin.write(frame.tobytes())
    if i in sheet_idx: sheet.append((sheet_idx[i],frame.copy()))
proc.stdin.close(); proc.wait()
# lembar frame 19 shot
cols,rows_n=5,4; tw,th=512,288
sh=Image.new('RGB',(cols*tw,rows_n*(th+24)),(30,25,20)); dd=ImageDraw.Draw(sh)
for k,(kode,fr) in enumerate(sheet):
    x,y=(k%cols)*tw,(k//cols)*(th+24)
    sh.paste(fr.resize((tw,th)),(x,y+24)); dd.text((x+8,y+4),kode,font=font(16,True),fill=CREAM)
sh.save(f'{BASE}/perakitan-akhir/render-blok01-v5-lembar-20261215.jpg',quality=90)
if SAMPLE: print('SAMPLE blok selesai'); sys.exit(0)
# audio: VO verbatim per offset + BGM crusade pelan
inputs=[]; filters=[]; labels=[]
for idx,r in enumerate(rows):
    inputs+=['-i',f"{BASE}/{r['vo']['file']}"]; ms=int(round(r['offset_lokal_dtk']*1000))
    filters.append(f"[{idx+1}:a]aresample=48000,adelay={ms}:all=1[vo{idx}]"); labels.append(f"[vo{idx}]")
inputs+=['-ss','2','-i',f'{BASE}/audio/masuk/1204_bgm01_crusade.mp3']
filters.append(f"[20:a]aresample=48000,volume=0.07,afade=t=in:st=0:d=1.2,afade=t=out:st={DUR-1.6}:d=1.6[bgm]"); labels.append('[bgm]')
filters.append(''.join(labels)+f"amix=inputs=20:duration=longest:normalize=0,apad,atrim=0:{DUR},alimiter=limit=0.79[a]")
mix='/tmp/blok01-v5-mix.wav'
subprocess.run(['ffmpeg','-y','-v','error','-i',silent]+inputs+['-filter_complex',';'.join(filters),
 '-map','[a]','-t',str(DUR),mix],check=True)
# loudnorm 2 lintasan ukur -> gain ke -16, TP<=-1
def measure(path):
    out=subprocess.run(['ffmpeg','-i',path,'-af','loudnorm=I=-16:TP=-1:LRA=11:print_format=json','-f','null','-'],
                       capture_output=True,text=True).stderr
    js=out[out.rfind('{'):out.rfind('}')+1]; return json.loads(js)
m1=measure(mix); print('mix terukur',m1['input_i'],m1['input_tp'])
gain=0.85
out=f'{BASE}/perakitan-akhir/render-blok01-v5-20261215.mp4'
subprocess.run(['ffmpeg','-y','-v','error','-i',silent,'-i',mix,'-map','0:v','-map','1:a',
 '-af','loudnorm=I=-14.6:TP=-2.0:LRA=11,volume=0.85dB,alimiter=limit=0.79:level=false','-c:v','copy','-c:a','aac','-b:a','192k','-t',str(DUR),out],check=True)
m2=measure(out); print('FINAL',out,'durasi',DUR,'LUFS',m2['input_i'],'TP',m2['input_tp'],'gain',round(gain,2))
json.dump({'durasi_dtk':DUR,'lufs':float(m2['input_i']),'true_peak_dbtp':float(m2['input_tp']),
 'rute_sampel_darat':len(land_hits),'label_px':LABEL_PX},open(f'{ASET}/qc-render-blok01-v5.json','w'),indent=1)
