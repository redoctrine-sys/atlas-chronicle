#!/usr/bin/env python3
"""Banding Terrarium vs Copernicus GLO-30, frame sama persis v8:
war Gaillard, taktis Normandia, region Mediterania. Styling terrain/wash/border
identik dari buat-set-v8.py, hanya sumber elevasi diganti."""
import os, time, math, concurrent.futures
import numpy as np
from PIL import Image, ImageDraw

ROOT=os.path.expanduser('~/workspace/produksi-1204')
OUT=os.path.join(ROOT,'banding-dem-20261215'); os.makedirs(OUT,exist_ok=True)
src=open(os.path.join(ROOT,'buat-set-v8.py')).read()
defs=src.split("# 1 world")[0]
g={'__name__':'v8defs'}
exec(defs,g)
basemap=g['basemap']; frame=g['frame']; pin=g['pin']; proj=g['proj']; legend=g['legend']; forest=g['forest']
terrarium_grid=g['dem_grid']
MAPW,MAPH=1120,623

# ---------- Copernicus GLO-30 COG per 1 derajat, baca jendela saja ----------
import rasterio
from rasterio.windows import from_bounds, Window
def tile_name(lon,lat):
    ns='N' if lat>=0 else 'S'; ew='E' if lon>=0 else 'W'
    return f"Copernicus_DSM_COG_10_{ns}{abs(lat):02d}_00_{ew}{abs(lon):03d}_00_DEM"
stats={'tiles_ok':0,'tiles_absent':0,'detik':0.0}
def cop_tile(args):
    lon,lat,bbox,w,h=args
    x0,y0,x1,y1=bbox
    # irisan tile ini dengan bbox
    ix0,ix1=max(x0,lon),min(x1,lon+1); iy0,iy1=max(y0,lat),min(y1,lat+1)
    if ix1<=ix0 or iy1<=iy0: return None
    px0=int((ix0-x0)/(x1-x0)*w); px1=max(px0+1,int(round((ix1-x0)/(x1-x0)*w)))
    py1=int((y1-iy0)/(y1-y0)*h); py0=max(0,int((y1-iy1)/(y1-y0)*h))
    name=tile_name(lon,lat)
    url=f"https://copernicus-dem-30m.s3.amazonaws.com/{name}/{name}.tif"
    try:
        with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',
                          GDAL_CURL_CA_BUNDLE='/etc/ssl/certs/ca-certificates.crt',
                          CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif',
                          GDAL_HTTP_MAX_RETRY='2', GDAL_HTTP_TIMEOUT='30'):
            with rasterio.open(url) as ds:
                win=from_bounds(ix0,iy0,ix1,iy1,ds.transform)
                a=ds.read(1,window=win,out_shape=(py1-py0,px1-px0),
                          resampling=rasterio.enums.Resampling.average)
        return (py0,py1,px0,px1,a)
    except Exception as e:
        return ('absent',lon,lat,str(e)[:80])
def cop_grid(bbox,z,w,h):
    """z diabaikan (argumen sama dgn dem_grid Terrarium). Laut = 0 (tile absen)."""
    x0,y0,x1,y1=bbox
    t=time.time()
    jobs=[(lon,lat,bbox,w,h) for lat in range(math.floor(y0),math.ceil(y1))
          for lon in range(math.floor(x0),math.ceil(x1))]
    elev=np.zeros((h,w),np.float32)
    ok=absent=0
    if len(jobs)<=30:
        results_iter=map(cop_tile,jobs)
    else:
        ex=concurrent.futures.ProcessPoolExecutor(max_workers=8)
        results_iter=ex.map(cop_tile,jobs,chunksize=8)
    for r in results_iter:
        if r is None: continue
        if r[0]=='absent':
            absent+=1
            if absent<=3: print('ABSEN',r)
            continue
        py0,py1,px0,px1,a=r
        elev[py0:py1,px0:px1]=a; ok+=1
    dt=time.time()-t
    stats.update(tiles_ok=ok,tiles_absent=absent,detik=round(dt,1))
    print(f"COP {bbox} kandidat {len(jobs)} ok {ok} absen {absent} {dt:.1f} dtk elev maks {elev.max():.0f}")
    return elev

def metrics(elev,bbox,label):
    from scipy import ndimage
    x0,y0,x1,y1=bbox; h,w=elev.shape
    dx=(x1-x0)*111320*math.cos(math.radians((y0+y1)/2))/w; dy=(y1-y0)*110540/h
    gy,gx=np.gradient(ndimage.gaussian_filter(np.maximum(elev,0),1.0),dy,dx)
    slope=np.sqrt(gx**2+gy**2)
    land=elev>0.5
    if not land.any(): land=np.ones_like(land)
    lap=np.abs(ndimage.laplace(np.maximum(elev,0)))
    print(f"METRIK {label}: elev maks {elev.max():.0f} m, slope rerata darat {slope[land].mean():.4f}, "
          f"slope p95 {np.percentile(slope[land],95):.4f}, laplacian rerata darat {lap[land].mean():.3f}, "
          f"fraksi darat {land.mean():.3f}")
    return dict(slope_mean=float(slope[land].mean()),slope_p95=float(np.percentile(slope[land],95)),
                lap=float(lap[land].mean()),max=float(elev.max()))

FRAMES=[
 ('war','02-perang', (0.2,48.7,2.8,49.9), 11, 5.0, 25, '1204','The siege of Château Gaillard.'),
 ('taktis','03-taktis', (-2,47.8,4,50.8), 9, 7, 55, '1204','Normandy, 1204.'),
 ('region','04-region', (-12,27,48,49), 6, 16, 85, '1198','The Mediterranean world.'),
]
results={}
for key,name,bbox,z,exagg,wash,year,sub in FRAMES:
    for sumber in ('terrarium','copernicus'):
        g['dem_grid']=terrarium_grid if sumber=='terrarium' else cop_grid
        t=time.time()
        # elev mentah untuk metrik pada grid sama 2240x1246
        _cache={}
        _orig=g['dem_grid']
        def _cached(bbox2,z2,w2,h2,_orig=_orig,_cache=_cache):
            if 'e' not in _cache: _cache['e']=_orig(bbox2,z2,w2,h2)
            return _cache['e']
        g['dem_grid']=_cached
        elev=g['dem_grid'](bbox,z,MAPW*2,MAPH*2)
        dt_elev=time.time()-t
        m=metrics(elev,bbox,f"{key}/{sumber}")
        # render: basemap memanggil dem_grid lagi (cache Terrarium / COG ulang)
        t=time.time()
        img=basemap(bbox,z,exagg,wash_alpha=wash)
        if key=='war': pin(img,proj(1.42,49.24,bbox),'CHÂTEAU GAILLARD')
        elif key=='taktis':
            pin(img,proj(1.1,49.44,bbox),'ROUEN'); pin(img,proj(2.35,48.86,bbox),'PARIS')
        else:
            for lon,lat,n in [(12.5,41.9,'ROME'),(28.98,41.01,'CONSTANTINOPLE'),(31.25,30.06,'CAIRO'),(35.2,31.77,'JERUSALEM'),(36.3,33.5,'DAMASCUS')]:
                pin(img,proj(lon,lat,bbox),n)
        fr=frame(img,year,sub)
        d=ImageDraw.Draw(fr); d.rectangle([0,0,430,34],fill=(38,30,22))
        d.text((12,8),f"{key.upper()} — {sumber.upper()}",font=g['FSB'](20),fill=(240,226,196))
        fr.save(os.path.join(OUT,f"{name}-{sumber}.jpg"),quality=92)
        results[(key,sumber)]={**m,'detik_elev':round(dt_elev,1),'detik_render':round(time.time()-t,1),
                               **({'cop':dict(stats)} if sumber=='copernicus' else {})}
        print(key,sumber,'elev',round(dt_elev,1),'render',round(time.time()-t,1))

# lembar banding 3 baris x 2 kolom
sheet=Image.new('RGB',(1280,1080),(38,30,22))
for i,(key,name, *_ ) in enumerate(FRAMES):
    for j,sumber in enumerate(('terrarium','copernicus')):
        im=Image.open(os.path.join(OUT,f"{name}-{sumber}.jpg")).resize((640,360),Image.LANCZOS)
        sheet.paste(im,(j*640,i*360))
sheet.save(os.path.join(OUT,'banding-terrarium-copernicus-20261215.jpg'),quality=92)
import json; json.dump({f"{k[0]}/{k[1]}":v for k,v in results.items()},
                      open(os.path.join(OUT,'metrik.json'),'w'),indent=1)
print(json.dumps({f"{k[0]}/{k[1]}":v for k,v in results.items()},indent=1))
print('done',OUT)
