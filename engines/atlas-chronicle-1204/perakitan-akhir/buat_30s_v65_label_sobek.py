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
keys=[(0.0,10,25,1.0,None,0),(6.7,2.5,46.5,2.3,'FRANCE',6.7),(9.7,2.5,46.5,2.4,'FRANCE',6.7),
      (12.85,0.3,49.2,2.7,'NORMANDY',12.85),(15.5,0.3,49.2,2.8,'NORMANDY',12.85),
      (18.09,77.2,28.6,2.5,'DELHI',18.09),(21.5,77.2,28.6,2.6,'DELHI',18.09),
      (24.66,105,47,2.1,'THE STEPPE',24.66),(32.0,105,47,2.35,'THE STEPPE',24.66)]
def smoother(t): return t*t*t*(t*(t*6-15)+10)
def cam(t):
    for a,b in zip(keys,keys[1:]):
        if a[0]<=t<=b[0]:
            u=(t-a[0])/(b[0]-a[0]); ep=smoother(min(u/0.55,1)); ez=smoother(max(0,(u-0.35)/0.65))
            return a[1]+(b[1]-a[1])*ep, a[2]+(b[2]-a[2])*ep, math.exp(math.log(a[3])+(math.log(b[3])-math.log(a[3]))*ez)
    return keys[-1][1],keys[-1][2],keys[-1][3]
plan=json.load(open(f'{BASE}/shot_plan.json'))
cues=[]
for r in plan['baris'][:5]:
    for c in r['mt']['subtitle']['cue']:
        cues.append((c['mulai_absolut_dtk'],c['mulai_absolut_dtk']+c['durasi_dtk'],c['baris']))
FD=f'{BASE}/peta/fonts'
def font(sz,bold=False,sans=True):
    p=f'{FD}/AlegreyaSans-Bold.ttf' if bold else f'{FD}/AlegreyaSans-Regular.ttf'
    if not sans: p=f'{FD}/Alegreya.ttf'
    return ImageFont.truetype(p,sz)
W,H,FPS,DUR=1280,720,30,32.0; MW,MH=1120,623; N=int(FPS*DUR)
silent='/tmp/30s-v65-label-sobek-silent.mp4'
# Pop-up label gaya lama (video layout v6.5 Skipper): kertas sobek putih,
# bar + teks berwarna per wilayah, pin berwarna. paper_piece dari builder kolase lama.
import sys; sys.path.insert(0,f'{BASE}/segmen-01/final-v36/builder-beku')
from collage import paper_piece
WARNA={'FRANCE':(34,74,168),'NORMANDY':(172,38,56),'DELHI':(190,110,30),'THE STEPPE':(140,70,40)}
def buat_label(nama):
    col=WARNA[nama]; f=font(26,True)
    tmp=ImageDraw.Draw(Image.new('RGBA',(10,10))); tw=int(tmp.textlength(nama,font=f))
    isi=Image.new('RGBA',(tw+34,40),(252,250,244,255)); dd=ImageDraw.Draw(isi)
    dd.rectangle([0,0,7,40],fill=col+(255,))
    dd.text((16,5),nama,font=f,fill=col+(255,))
    return paper_piece(isi,seed=hash(nama)%997,edge=4,jag=2.6,angle=-0.8)
LABEL={n:buat_label(n) for n in WARNA}
proc=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-pix_fmt','yuv420p','-crf','16','-preset','medium',silent],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
framesheet=[]
for i in range(N):
    t=i/FPS; lon,lat,zoom=cam(t); cx,cy=proj(lon,lat)
    vw=sw/zoom; vh=vw*MH/MW
    x0=min(max(cx-vw/2,0),sw-vw); y0=min(max(cy-vh/2,0),sh-vh)
    frame=Image.new('RGB',(W,H),(43,36,29))
    mp=src.transform((MW,MH),Image.AFFINE,(vw/MW,0,x0,0,vh/MH,y0),resample=Image.BICUBIC)
    frame.paste(mp,(0,0))
    d=ImageDraw.Draw(frame,'RGBA')
    # pop-up label gaya lama: kertas sobek, bar+teks+pin berwarna per wilayah
    act=[k for k in keys if k[4] and k[5]<=t<k[5]+3.4]
    if act:
        k=act[-1]; px,py=proj(k[1],k[2]); sx=(px-x0)/vw*MW; sy=(py-y0)/vh*MH
        age=t-k[5]; r=10+6*math.sin(min(age*3,math.pi)); col=WARNA[k[4]]
        d.ellipse([sx-r,sy-r,sx+r,sy+r],outline=(255,240,200,255),width=3)
        d.ellipse([sx-5,sy-5,sx+5,sy+5],fill=col+(255,),outline=(255,240,200,255),width=2)
        lab=LABEL[k[4]]
        pop=min(age/0.18,1.0); sc=0.7+0.3*(1-(1-pop)**3)
        if sc<1.0: lab=lab.resize((int(lab.width*sc),int(lab.height*sc)),Image.LANCZOS)
        lx=int(min(max(sx-lab.width/2,4),MW-lab.width-4)); ly=int(max(sy-r-lab.height+6,4))
        frame.paste(lab,(lx,ly),lab); d=ImageDraw.Draw(frame,'RGBA')
    # v6.5 layout: year plaque, right rail, legend, subtitle band
    d.rounded_rectangle([18,14,118,46],radius=6,fill=(74,63,50,235))
    d.text((48,20),'1200',font=font(17,True),fill=(252,242,222,255))
    d.rectangle([MW,0,W,MH],fill=(84,74,62,255))
    d.text((MW+12,10),'THE WORLD',font=font(13,True),fill=(252,242,222,255))
    d.text((MW+12,28),'1198–1215',font=font(11),fill=(252,242,222,220))
    d.line([MW+18,58,MW+18,520],fill=(210,195,170,180),width=1)
    for yy,lab in [(500,'1199'),(545,'1200')]:
        if lab=='1200': d.rectangle([MW,532,W,576],fill=(178,74,32,255))
        d.ellipse([MW+13,yy+4,MW+23,yy+14],outline=(252,242,222,255),width=1)
        d.text((MW+30,yy),lab,font=font(12,True),fill=(252,242,222,255))
        d.text((MW+30,yy+15),'The world, c. '+lab,font=font(10),fill=(252,242,222,220))
    d.rectangle([0,MH,W,H],fill=(43,36,29,255))
    # legend under rail
    lx=MW+14
    d.text((lx,MH+8),'★',font=font(15,True),fill=(230,180,60,255)); d.text((lx+20,MH+10),'Capital',font=font(12),fill=(252,242,222,255))
    d.rectangle([lx+2,MH+34,lx+14,MH+46],fill=(90,130,190,255)); d.text((lx+20,MH+32),'City',font=font(12),fill=(252,242,222,255))
    d.text((lx,MH+54),'✕',font=font(15,True),fill=(200,60,45,255)); d.text((lx+20,MH+56),'Battle',font=font(12),fill=(252,242,222,255))
    d.text((16,MH-24),'AI generated imagery',font=font(13),fill=(255,246,220,200),stroke_width=1,stroke_fill=(0,0,0,180))
    for a,b,lines in cues:
        if a<=t<b:
            f3=font(22); y=MH+18 if len(lines)>1 else MH+34
            for ln in lines:
                tw=d.textlength(ln,font=f3); d.text(((MW-tw)/2,y),ln,font=f3,fill=(255,250,235,255)); y+=28
    proc.stdin.write(frame.tobytes())
    if i in [0,150,300,450,600,900]: framesheet.append(frame.copy())
proc.stdin.close(); proc.wait()
sheet=Image.new('RGB',(W//2*3,H//2*2))
for j,fr in enumerate(framesheet[:6]): sheet.paste(fr.resize((W//2,H//2)),((j%3)*W//2,(j//3)*H//2))
sheet.save(f'{BASE}/perakitan-akhir/lembar-frame-30-detik-pertama-v65-label-sobek-20261214.jpg',quality=90)
# full VO P01-P05 at shot-plan offsets + thin bgm, full-length audio
inputs=[]; filters=[]; labels=[]
for idx,r in enumerate(plan['baris'][:5]):
    inputs += ['-i',f"{BASE}/{r['vo']['file']}"]
    ms=int(r['offset_dtk']*1000)
    filters.append(f"[{idx+1}:a]aresample=48000,adelay={ms}:all=1[vo{idx}]"); labels.append(f"[vo{idx}]")
inputs += ['-ss','4','-i',f'{BASE}/audio/masuk/1204_bgm02_the-pyre.mp3']
filters.append(f"[6:a]aresample=48000,volume=0.10,afade=t=in:st=0:d=1.2,afade=t=out:st=30.8:d=1.2[bgm]"); labels.append("[bgm]")
filters.append(''.join(labels)+f"amix=inputs=6:duration=longest:normalize=0,apad,atrim=0:{DUR},loudnorm=I=-16:TP=-1:LRA=11[a]")
out=f'{BASE}/perakitan-akhir/30-detik-pertama-v65-label-sobek-20261214.mp4'
subprocess.run(['ffmpeg','-y','-i',silent]+inputs+['-filter_complex',';'.join(filters),'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-t',str(DUR),out],check=True)
print(out)
