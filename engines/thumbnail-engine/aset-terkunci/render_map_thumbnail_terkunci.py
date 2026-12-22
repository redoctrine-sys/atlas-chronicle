#!/usr/bin/env python3
"""Render map syarat thumbnail (Skipper, 2026-12-22) — config: config-map-thumbnail-terkunci-20261222.json
Base region map engine, tanpa wash, tanpa shield, cream, tekstur keras,
font lain samar tengah, titik kota gold, bulat kota peristiwa merah kecil.
Untuk episode baru: ganti pusat/zoom, label negara/kota, kota peristiwa;
parameter style di bawah TIDAK diubah tanpa vonis Skipper.
"""
import os, sys, json
EB='/home/hatch/workspace/engine-lanjut-20261218/engines/atlas-chronicle-1204/engine-block'
sys.path.insert(0, os.path.join(EB,'mapstyle'))
import terrarium as TM
TM.setup(2560,1440,'/home/hatch/workspace/contact-sheet-1204/cache/terrarium',os.path.join(EB,'mapstyle','fonts'),2)
import views
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
import numpy as np

# previous view width 23.77deg (~2000km); zoom out 1.4x
v=TM.make_view((28.6,40.71,33.3),0,level='region')
print('tile zoom',v.tile_zoom)
feel=dict(paper=(247,239,221),mott=0.14,tex=1.30,sepia=(140,122,98))
img,land,rel,fac=TM.K.render_base(v,views.SEEDS_REG+[(28.0,40.75)],washes=[],gain=0.46,palette='sage',tint=0.16,sea=(243,235,216),contour=500,contour_alpha=0.30,coast_alpha=0.35,feel=feel)
im=Image.fromarray(np.clip(img,0,255).astype('uint8')).convert('RGB')
print('base',im.size)
# texture keras
im=ImageEnhance.Contrast(im).enhance(1.08)
im=ImageEnhance.Color(im).enhance(1.10)
im=im.filter(ImageFilter.UnsharpMask(radius=2.2,percent=85,threshold=1))

def P(lon,lat):
    x,y=v.proj(lon,lat); return float(x),float(y)
# rivers faint
ov=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
gj=json.load(open(os.path.join(EB,'mapstyle','fonts','ne_10m_rivers_lake_centerlines.geojson')))
for f in gj['features']:
    g=f['geometry']; lines=g['coordinates'] if g['type']=='MultiLineString' else [g['coordinates']]
    for line in lines:
        pts=[P(lon,lat) for lon,lat in line]
        if any(-100<x<2660 and -100<y<1540 for x,y in pts):
            d.line(pts,fill=(105,120,130,110),width=2)
im=Image.alpha_composite(im.convert('RGBA'),ov)
d=ImageDraw.Draw(im)
FD=os.path.join(EB,'mapstyle','fonts')
def font(sz,bold=False,italic=False,sc=False):
    if sc: return ImageFont.truetype(os.path.join(FD,'AlegreyaSC-Bold.ttf'),sz)
    p='Alegreya-Italic-VF.ttf' if italic else 'Alegreya-VF.ttf'
    f=ImageFont.truetype(os.path.join(FD,p),sz)
    f.set_variation_by_name(('Bold Italic' if bold else 'Italic') if italic else ('Bold' if bold else 'Regular'))
    return f
FAINT=(122,104,80,168)  # samar tengah
def spaced(text,lon,lat,sz,fill=FAINT,tracking=14,anchor='mm'):
    f=font(sz,sc=True); widths=[d.textlength(c,font=f) for c in text]
    total=sum(widths)+tracking*(len(text)-1); x,y=P(lon,lat); x-=total/2
    for c,w in zip(text,widths):
        d.text((x,y),c,font=f,fill=fill,anchor='lm'); x+=w+tracking
spaced('BULGARIA',25.3,43.55,54)
spaced('RUM',33.6,38.55,54)
spaced('BYZANTINE EMPIRE',30.6,37.45,46,tracking=10)
spaced('BLACK SEA',34.2,43.35,40,tracking=12)
cities=[('Tarnovo',25.62,43.08),('Adrianople',26.56,41.68),('Thessalonica',22.94,40.64),
('Athens',23.73,37.98),('Nicaea',29.72,40.43),('Angora',32.86,39.93),('Iconium',32.48,37.87)]
for name,lon,lat in cities:
    x,y=P(lon,lat); r=11
    d.ellipse([x-r,y-r,x+r,y+r],fill=(201,141,32,255),outline=(96,62,26,255),width=3)
    d.text((x+20,y),name,font=font(42,italic=True),fill=FAINT,anchor='lm')
# Constantinople tegas + bulat merah kecil (48px at 1280 -> 96 at 2560)
x,y=P(28.98,41.01); r=46  # diameter 92px @2560 = 46px @1280 (bulat kecil 20% final Skipper)
d.ellipse([x-r,y-r,x+r,y+r],fill=(178,34,28,255),outline=(110,20,16,255),width=6)
d.ellipse([x-r+13,y-r+13,x+r-13,y+r-13],outline=(240,220,200,160),width=3)
d.text((x+72,y-6),'Constantinople',font=font(84,bold=True),fill=(25,20,16,255),anchor='lm')
# Guard: jangan timpa map terkunci tanpa THUMBNAIL_MAP_FORCE=1
import os as _os
if _os.environ.get('THUMBNAIL_MAP_FORCE')!='1':
    raise SystemExit('Map terkunci tidak ditimpa. Set THUMBNAIL_MAP_FORCE=1 hanya sesudah vonis Skipper / untuk reproduksi terverifikasi.')
out=im.convert('RGB').resize((1280,720),Image.LANCZOS)
out.save('/home/hatch/workspace/produksi-1258/thumbnail-engine/aset-terkunci/map-thumbnail-syarat-zoom-out-bulat-kecil20-20261222.jpg',quality=92)
out.resize((320,180),Image.LANCZOS).save('/home/hatch/workspace/produksi-1258/thumbnail-engine/aset-terkunci/map-thumbnail-syarat-zoom-out-bulat-kecil20-cek320-20261222.jpg',quality=92)
print('done',P(28.98,41.01))
