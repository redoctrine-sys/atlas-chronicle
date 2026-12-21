import numpy as np, os, time, json, subprocess, hashlib, cv2
from PIL import Image, ImageDraw
import sys; sys.path.insert(0,'hybrid'); from comp import comp
O='out18/'; BF=O+'war_hyb_base_frame.png'; fd=O+'hyb_frames'; os.makedirs(fd,exist_ok=True)
base=np.asarray(Image.open(BF).convert('RGB'),np.float32)
def comp_fast(vp):
    v=np.asarray(Image.open(vp).convert('RGBA'),np.float32); a=v[...,3:]/255; o=base.copy(); o[:622,:1120]=base[:622,:1120]*(1-a)+v[...,:3]*a; return np.clip(o,0,255).astype(np.uint8)
ms=[]
for n in range(180):
    t0=time.perf_counter(); Image.fromarray(comp_fast(O+f'vec/frames/v{n:04d}.png')).save(f'{fd}/f{n:04d}.png'); ms.append((time.perf_counter()-t0)*1000)
def enc(out):
    subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','30','-i',f'{fd}/f%04d.png','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-threads','1','-bitexact','-flags:v','+bitexact','-fflags','+bitexact','-map_metadata','-1',out],check=True); return hashlib.md5(open(out,'rb').read()).hexdigest()
h1=enc(O+'war_hybrid_test_6s.mp4'); h2=enc(O+'_b.mp4'); os.remove(O+'_b.mp4')
for k in ('war_keyframe_1_arrow','war_keyframe_2_contact','war_keyframe_3_break'): Image.fromarray(comp_fast(O+f'vec/{k}.png')).save(O+f'hyb_{k}.png')
Image.fromarray(comp_fast(O+'vec/war_still.png')).save(O+'war_hybrid_still.png')
# ---- comparison sheets
v17=Image.open('out17/war_1204.jpg').convert('RGB'); hy=Image.open(O+'war_hybrid_still.png').convert('RGB')
def lab(im,t):
    d=ImageDraw.Draw(im); d.rectangle([0,0,230,26],fill=(0,0,0)); d.text((8,6),t,fill=(255,255,255)); return im
s=Image.new('RGB',(1280,1440)); s.paste(lab(v17.copy(),'v17 raster'),(0,0)); s.paste(lab(hy.copy(),'v18 hybrid (raster base + SVG)'),(0,720)); s.save(O+'compare_still_v17_vs_v18.jpg',quality=92)
k=Image.new('RGB',(1920,720))
for i,nm in enumerate(('war_keyframe_1_arrow','war_keyframe_2_contact','war_keyframe_3_break')):
    a=Image.open(f'out17/{nm}.png').convert('RGB').resize((640,360),Image.LANCZOS); b=Image.open(O+f'hyb_{nm}.png').convert('RGB').resize((640,360),Image.LANCZOS)
    k.paste(lab(a,'v17'),(i*640,0)); k.paste(lab(b,'v18 hybrid'),(i*640,360))
k.save(O+'compare_keyframes_v17_vs_v18.jpg',quality=92)
# ---- 3x zoom crops: v17 raster (1120 px, upscaled) vs hybrid (base 2240 -> 3360 + vector rendered natively at 3360)
bm=Image.open(O+'war_hyb_base_map.png').convert('RGBA').resize((3360,1866),Image.LANCZOS); vh=Image.open(O+'vec/war_still_hires.png').convert('RGBA'); bm.alpha_composite(vh); bm=bm.convert('RGB')
regs={'trees_forest':(800,235,960,345),'hills_mountains':(150,20,310,130),'labels_arrow':(590,70,750,180),'arrow_label':(890,370,1050,480)}
rows=[]
for n,(x0,y0,x1,y1) in regs.items():
    a=v17.crop((x0,y0,x1,y1)).resize(((x1-x0)*3,(y1-y0)*3),Image.LANCZOS); b=bm.crop((x0*3,y0*3,x1*3,y1*3)); rows.append((n,a,b))
W3=rows[0][1].width; im=Image.new('RGB',(W3*2+10,sum(r[1].height+8 for r in rows)),(255,255,255)); y=0
for n,a,b in rows: im.paste(a,(0,y)); im.paste(b,(W3+10,y)); y+=a.height+8
im.save(O+'zoom3x_v17_left_v18_right.jpg',quality=93)
# ---- colour difference (map region, Lab)
def labimg(p): 
    a=np.asarray(Image.open(p).convert('RGB'))[:622,:1120]; return cv2.cvtColor(a,cv2.COLOR_RGB2LAB).astype(np.float32)*np.array([100/255,1,1],np.float32)+np.array([0,-128,-128],np.float32)
A=labimg('out17/war_1204.jpg'); B=labimg(O+'war_hybrid_still.png'); dE=np.sqrt(((A-B)**2).sum(2))
Ca=np.hypot(A[...,1],A[...,2]); Cb=np.hypot(B[...,1],B[...,2])
res=dict(deltaE76_mean=round(float(dE.mean()),2),deltaE76_p95=round(float(np.percentile(dE,95)),2),L_v17=round(float(A[...,0].mean()),2),L_v18=round(float(B[...,0].mean()),2),C_v17=round(float(Ca.mean()),2),C_v18=round(float(Cb.mean()),2),
 base_land_L=84.9,base_land_C=12.3,composite_ms_per_frame_mean=round(float(np.mean(ms)),1),mp4_md5=h1,mp4_deterministic=h1==h2)
tm=json.load(open(O+'vec/timing.json')); res.update(tm); json.dump(res,open(O+'hybrid_report.json','w'),indent=1); print(json.dumps(res,indent=1))
