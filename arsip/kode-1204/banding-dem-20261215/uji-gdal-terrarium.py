import os, math, time
import numpy as np, rasterio
from rasterio.warp import reproject, Resampling
from rasterio.transform import from_bounds as tfb
from PIL import Image
# tile z11 yang memuat Gaillard 1.42E 49.24N
z=11; lon,lat=1.42,49.24; n=2**z
x=int((lon+180)/360*n); r=math.radians(lat)
y=int((1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2*n)
print('tile z/x/y',z,x,y)
# bounds mercator tile
S=20037508.342789244; ts=2*S/n
minx=-S+x*ts; maxx=minx+ts; maxy=S-y*ts; miny=maxy-ts
# reproject elev 4326 -> grid tile 256x256 EPSG3857 (GDAL warp)
dst=np.zeros((256,256),np.float32)
with rasterio.open('/tmp/uji-rgbify/gaillard-4326.tif') as ds:
    reproject(source=rasterio.band(ds,1),destination=dst,src_transform=ds.transform,src_crs=ds.crs,
              dst_transform=tfb(minx,miny,maxx,maxy,256,256),dst_crs='EPSG:3857',resampling=Resampling.bilinear)
print('elev tile min/maks/rerata',round(float(dst.min()),2),round(float(dst.max()),2),round(float(dst.mean()),2))
# encode Terrarium: v=(elev+32768)*256 ; R=v>>16 G=(v>>8)&255 B=v&255
t=time.time()
v=np.clip(np.round((dst+32768)*256),0,16777215).astype(np.uint32)
rgb=np.stack([(v>>16)&255,(v>>8)&255,v&255],axis=-1).astype(np.uint8)
out=f'/tmp/uji-rgbify/terrarium-cop/{z}/{x}'; os.makedirs(out,exist_ok=True)
p=os.path.join(out,f'{y}.png'); Image.fromarray(rgb).save(p,optimize=True)
# decode rumus builder v8 persis
a=np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
dec=a[:,:,0]*256+a[:,:,1]+a[:,:,2]/256-32768
err=np.abs(dec-dst)
print('PNG',os.path.getsize(p),'byte, encode+save',round(time.time()-t,3),'dtk')
print('error decode maks',float(err.max()),'m rerata',float(err.mean()),'m (kuantisasi 1/256=0.0039 m)')
# banding tile Terrarium AWS yang sama dari cache v8
cache=os.path.expanduser(f'~/workspace/produksi-1204/peta/dem-v8/z{z}/{x}_{y}.png')
if os.path.exists(cache):
    b=np.asarray(Image.open(cache).convert('RGB')).astype(np.float32)
    decb=b[:,:,0]*256+b[:,:,1]+b[:,:,2]/256-32768
    print('tile AWS sama:',os.path.getsize(cache),'byte elev maks',round(float(decb.max()),1),
          'rerata',round(float(decb.mean()),1),'| Copernicus maks',round(float(dec.max()),1),'rerata',round(float(dec.mean()),1),
          '| selisih rerata abs',round(float(np.abs(dec-decb).mean()),2),'m')
