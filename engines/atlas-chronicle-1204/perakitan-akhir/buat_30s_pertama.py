from PIL import Image, ImageDraw, ImageFont
import subprocess, math, json, os
import numpy as np
BASE='..'
src=Image.open(f'{BASE}/peta/peta-dunia-1204-plain-v4-borderless.png').convert('RGB').resize((2560,1440),Image.LANCZOS)
sw,sh=src.size
RX=np.array([1.0000,0.9986,0.9954,0.9900,0.9822,0.9730,0.9600,0.9427,0.9216,0.8962,0.8679,0.8350,0.7986,0.7597,0.7186,0.6732,0.6213,0.5722,0.5322])
RY=np.array([0.0000,0.0620,0.1240,0.1860,0.2480,0.3100,0.3720,0.4340,0.4958,0.5571,0.6176,0.6769,0.7346,0.7903,0.8435,0.8936,0.9394,0.9761,1.0000])
K=3840/2560.0; SS=2; CW,CH=3840*SS,2160*SS
SCALE=(2440.0*K)/(2*0.8487*math.pi)*SS
def proj(lon,lat):
    a=abs(lat); i=min(int(a//5),17); f=(a-i*5)/5.0
    rx=RX[i]*(1-f)+RX[i+1]*f; ry=RY[i]*(1-f)+RY[i+1]*f
    x=0.8487*math.radians(lon)*rx; y=1.3523*ry*(1 if lat>=0 else -1)
    return (CW/2+x*SCALE)/SS*2/3,(CH/2-y*SCALE)/SS*2/3
# (t, lon, lat, zoom, label or None, label_start)
keys=[(0.0,10,25,1.0,None,0),(6.7,2.5,46.5,2.3,'FRANCE',6.7),(9.7,2.5,46.5,2.4,'FRANCE',6.7),
      (12.85,0.3,49.2,2.7,'NORMANDY',12.85),(15.5,0.3,49.2,2.8,'NORMANDY',12.85),
      (18.09,77.2,28.6,2.5,'DELHI',18.09),(21.5,77.2,28.6,2.6,'DELHI',18.09),
      (24.66,105,47,2.1,'THE STEPPE',24.66),(30.0,105,47,2.3,'THE STEPPE',24.66)]
def smoother(t): return t*t*t*(t*(t*6-15)+10)
def cam(t):
    for a,b in zip(keys,keys[1:]):
        if a[0]<=t<=b[0]:
            # pan first 55% then zoom, both smootherstep
            u=(t-a[0])/(b[0]-a[0]); ep=smoother(min(u/0.55,1)); ez=smoother(max(0,(u-0.35)/0.65))
            lon=a[1]+(b[1]-a[1])*ep; lat=a[2]+(b[2]-a[2])*ep
            zoom=math.exp(math.log(a[3])+(math.log(b[3])-math.log(a[3]))*ez)
            return lon,lat,zoom
    return keys[-1][1],keys[-1][2],keys[-1][3]
plan=json.load(open(f'{BASE}/shot_plan.json'))
cues=[]
for r in plan['baris'][:5]:
    for c in r['mt']['subtitle']['cue']:
        cues.append((c['mulai_absolut_dtk'],c['mulai_absolut_dtk']+c['durasi_dtk'],c['baris']))
def font(sz,bold=False):
    for p in ['/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf']:
        if os.path.exists(p): return ImageFont.truetype(p,sz)
    return ImageFont.load_default()
W,H,FPS,DUR=1280,720,30,30.0; N=int(FPS*DUR); OW,OH=W,H
out=f'{BASE}/perakitan-akhir/30-detik-pertama-20261214.mp4'
silent='/tmp/30s-silent.mp4'
proc=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-pix_fmt','yuv420p','-crf','16','-preset','medium',silent],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
framesheet=[]
for i in range(N):
    t=i/FPS; lon,lat,zoom=cam(t); cx,cy=proj(lon,lat)
    vw=sw/zoom; vh=vw*9/16
    x0=min(max(cx-vw/2,0),sw-vw); y0=min(max(cy-vh/2,0),sh-vh)
    frame=src.transform((OW,OH),Image.AFFINE,(vw/OW,0,x0,0,vh/OH,y0),resample=Image.BICUBIC).resize((W,H),Image.LANCZOS)
    d=ImageDraw.Draw(frame,'RGBA')
    # active label pin at target
    act=[k for k in keys if k[4] and k[5]<=t<k[5]+3.4]
    if act:
        k=act[-1]; px,py=proj(k[1],k[2]); sx=(px-x0)/vw*W; sy=(py-y0)/vh*H
        age=t-k[5]; r=10+6*math.sin(min(age*3,math.pi))
        d.ellipse([sx-r,sy-r,sx+r,sy+r],outline=(255,240,200,255),width=3)
        d.ellipse([sx-5,sy-5,sx+5,sy+5],fill=(180,40,30,255),outline=(255,240,200,255),width=2)
        f=font(26,True); tw=d.textlength(k[4],font=f)
        d.rectangle([sx-tw/2-10,sy-r-44,sx+tw/2+10,sy-r-8],fill=(240,230,205,225))
        d.text((sx-tw/2,sy-r-40),k[4],font=f,fill=(50,35,20,255))
    # year top-right + AI label
    f=font(30,True); d.text((W-110,18),'1200',font=f,fill=(255,246,220,255),stroke_width=2,stroke_fill=(40,30,20,255))
    f2=font(16); d.text((16,H-104),'AI generated imagery',font=f2,fill=(255,246,220,200),stroke_width=1,stroke_fill=(0,0,0,180))
    # subtitle band
    for a,b,lines in cues:
        if a<=t<b:
            d.rectangle([0,H-78,W,H],fill=(0,0,0,205))
            f3=font(27,True); y=H-72 if len(lines)>1 else H-52
            for ln in lines:
                tw=d.textlength(ln,font=f3); d.text(((W-tw)/2,y),ln,font=f3,fill=(255,250,235,255)); y+=34
    proc.stdin.write(frame.tobytes())
    if i%150==0: framesheet.append(frame.copy())
proc.stdin.close(); proc.wait()
sheet=Image.new('RGB',(W//2*3,H//2*2))
for j,fr in enumerate(framesheet[:6]): sheet.paste(fr.resize((W//2,H//2)),((j%3)*W//2,(j//3)*H//2))
sheet.save(f'{BASE}/perakitan-akhir/lembar-frame-30-detik-pertama-20261214.jpg',quality=90)
print('silent done',silent)
