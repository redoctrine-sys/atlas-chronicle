from PIL import Image,ImageDraw,ImageFont,ImageOps
import subprocess,math,json,sys
import numpy as np
BASE='..'
FORMAT=json.load(open(f'{BASE}/format/v6.5.json')); print('format',FORMAT.get('format'))
print('fonts AlegreyaSans-Regular.ttf AlegreyaSans-Bold.ttf from peta/fonts; label 14.625px')
plan=json.load(open(f'{BASE}/shot_plan.json')); rows=plan['blok'][0]['shots'][:2]
DUR=10.0; W,H,FPS=1280,720,30; MW,MH=1120,623; N=int(FPS*DUR)
src=Image.open(f'{BASE}/peta/peta-dunia-1204-plain-v4-borderless.png').convert('RGB').resize((2560,1440),Image.LANCZOS)
RX=np.array([1.0000,0.9986,0.9954,0.9900,0.9822,0.9730,0.9600,0.9427,0.9216,0.8962,0.8679,0.8350,0.7986,0.7597,0.7186,0.6732,0.6213,0.5722,0.5322])
RY=np.array([0.0000,0.0620,0.1240,0.1860,0.2480,0.3100,0.3720,0.4340,0.4958,0.5571,0.6176,0.6769,0.7346,0.7903,0.8435,0.9073,0.9394,0.9761,1.0000])
# NOTE RY[15] corrected below to builder value
RY[15]=0.8936
SS=2;CW,CH=3840*SS,2160*SS;K=3840/2560.0;SCALE=(2440.0*K)/(2*0.8487*math.pi)*SS
def proj(lon,lat):
 a=abs(lat);i=min(int(a//5),17);f=(a-i*5)/5.0
 rx=RX[i]*(1-f)+RX[i+1]*f;ry=RY[i]*(1-f)+RY[i+1]*f
 x=0.8487*math.radians(lon)*rx;y=1.3523*ry*(1 if lat>=0 else -1)
 return (CW/2+x*SCALE)/SS*2/3,(CH/2-y*SCALE)/SS*2/3
MP=f'{BASE}/peta/mask-prolog-20261214';MV=f'{BASE}/peta'
wash=[(f'{MV}/mask-byzantine-v4.png',(122,52,132)),(f'{MP}/mask-venice.png',(20,130,130)),(f'{MV}/mask-second-bulgarian-empire-v4.png',(60,140,70)),(f'{MP}/mask-georgia.png',(210,130,30))]
def loadmask(p):
 im=Image.open(p).convert('L')
 if im.size!=(2560,1440): im=im.resize((2560,1440),Image.LANCZOS)
 return np.asarray(im,dtype=np.float32)/255.0
base=np.asarray(src,dtype=np.float32); img=base.copy()
for p,c in wash:
 m=loadmask(p);a=(m*0.50)[...,None];img=img*(1-a)+np.array(c,dtype=np.float32)*a
state1=Image.fromarray(np.clip(img,0,255).astype(np.uint8))
FD=f'{BASE}/peta/fonts'
def font(sz,bold=False):
 return ImageFont.truetype(f'{FD}/AlegreyaSans-Bold.ttf' if bold else f'{FD}/AlegreyaSans-Regular.ttf',sz)
sys.path.insert(0,f'{BASE}/segmen-01/final-v36/builder-beku')
from collage import paper_piece
COL=(122,52,132);f=font(14.625,True);tmp=ImageDraw.Draw(Image.new('RGBA',(10,10)))
tw=int(tmp.textlength('CONSTANTINOPLE',font=f))
isi=Image.new('RGBA',(tw+20,23),(252,250,244,255));dd=ImageDraw.Draw(isi)
dd.rectangle([0,0,4,23],fill=COL+(255,));dd.text((9,3),'CONSTANTINOPLE',font=f,fill=COL+(255,))
LABEL=paper_piece(isi,seed=7,edge=4,jag=2.6,angle=-0.8)
still=Image.open(f'{BASE}/still-v3192-baru/still-11-serangan-tembok.png').convert('RGB')
panel=ImageOps.fit(still,(500,281),Image.LANCZOS)
def smoother(t): return t*t*t*(t*(t*6-15)+10)
def cam(t):
 t0=rows[1]['offset_lokal_dtk']
 if t<t0: return 20,28,1.0
 u=smoother(min((t-t0)/2.5,1))
 return 20+(27-20)*u,28+(42.5-28)*u,math.exp(math.log(2.35)*u)
# subtitle cues: split each line into <=42 char chunks, timed proportionally
cues=[]
for r in rows:
 words=r['teks'].split();chunks=[];cur=''
 for w in words:
  if len(cur)+len(w)+1>42 and cur: chunks.append(cur);cur=w
  else: cur=(cur+' '+w).strip()
 if cur: chunks.append(cur)
 # pair chunks into 2-line cues
 pairs=[chunks[i:i+2] for i in range(0,len(chunks),2)]
 total=sum(len(' '.join(p)) for p in pairs);t=r['offset_lokal_dtk']
 for p in pairs:
  d=r['vo']['durasi_dtk']*len(' '.join(p))/total;cues.append((t,t+d,p));t+=d
silent='/tmp/tes-prolog-10dtk-silent.mp4'
proc=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-pix_fmt','yuv420p','-crf','16','-preset','medium',silent],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
frames={}
for i in range(N):
 t=i/FPS;li=0 if t<rows[1]['offset_lokal_dtk'] else 1
 full=src if li==0 else state1
 lon,lat,zoom=cam(t);cx,cy=proj(lon,lat);vw=2560/zoom;vh=vw*MH/MW
 x0=min(max(cx-vw/2,0),2560-vw);y0=min(max(cy-vh/2,0),1440-vh)
 frame=Image.new('RGB',(W,H),(43,36,29))
 mp=full.transform((MW,MH),Image.AFFINE,(vw/MW,0,x0,0,vh/MH,y0),resample=Image.BICUBIC)
 if li==1 and t-rows[1]['offset_lokal_dtk']<0.8:
  prev=src.transform((MW,MH),Image.AFFINE,(vw/MW,0,x0,0,vh/MH,y0),resample=Image.BICUBIC)
  mp=Image.blend(prev,mp,(t-rows[1]['offset_lokal_dtk'])/0.8)
 frame.paste(mp,(0,0));d=ImageDraw.Draw(frame,'RGBA')
 if li==1:
  px,py=proj(28.97,41.0);sx=(px-x0)/vw*MW;sy=(py-y0)/vh*MH
  age=t-rows[1]['offset_lokal_dtk'];r=10+6*math.sin(min(age*3,math.pi))
  d.ellipse([sx-r,sy-r,sx+r,sy+r],outline=(255,240,200,255),width=3)
  d.ellipse([sx-5,sy-5,sx+5,sy+5],fill=COL+(255,),outline=(255,240,200,255),width=2)
  pop=min(age/0.18,1.0);sc=0.7+0.3*(1-(1-pop)**3);lab=LABEL
  if sc<1: lab=lab.resize((int(lab.width*sc),int(lab.height*sc)),Image.LANCZOS)
  lx=int(sx+r+14) if sx+r+14+lab.width<MW-4 else int(sx-r-14-lab.width)
  ly=int(min(max(sy-lab.height/2,4),MH-lab.height-4))
  frame.paste(lab,(lx,ly),lab);d=ImageDraw.Draw(frame,'RGBA')
  # panel still masuk sesudah kamera tiba (8.8s), geser naik + fade
  if t>=8.8:
   u=min((t-8.8)/0.5,1);pxx,pyy=24,int(MH-281-18+(1-u)*30)
   fr=panel.convert('RGBA');fr.putalpha(int(255*u))
   frame.paste(fr,(pxx,pyy),fr);d=ImageDraw.Draw(frame,'RGBA')
   d.rounded_rectangle([pxx,pyy,pxx+500,pyy+281],radius=10,outline=(120,95,60,255),width=3)
   d.text((pxx+12,pyy+281-24),'AI generated imagery',font=font(13),fill=(255,246,220,220),stroke_width=1,stroke_fill=(0,0,0,180))
 year='c. 1200' if li==0 else '1204'
 d.rounded_rectangle([18,14,118,46],radius=6,fill=(74,63,50,235))
 tw=d.textlength(year,font=font(17,True));d.text((68-tw/2,20),year,font=font(17,True),fill=(252,242,222,255))
 d.rectangle([MW,0,W,MH],fill=(84,74,62,255))
 d.text((MW+12,10),'THE WORLD',font=font(13,True),fill=(252,242,222,255))
 d.text((MW+12,28),'1198–1215',font=font(11),fill=(252,242,222,220))
 d.line([MW+18,58,MW+18,520],fill=(210,195,170,180),width=1)
 names=['World c. 1200','Constantinople'];years=['c. 1200','1204']
 for j in range(li+1):
  yy=500-(li-j)*45
  if j==li: d.rectangle([MW,yy-4,W,yy+40],fill=(178,74,32,255))
  d.ellipse([MW+13,yy+4,MW+23,yy+14],outline=(252,242,222,255),width=1)
  d.text((MW+30,yy),years[j],font=font(12,True),fill=(252,242,222,255))
  d.text((MW+30,yy+15),names[j],font=font(10),fill=(252,242,222,220))
 d.rectangle([0,MH,W,H],fill=(43,36,29,255))
 for a,b,ls in cues:
  if a<=t<b:
   f3=font(22);y=MH+18 if len(ls)>1 else MH+34
   for ln in ls:
    tw=d.textlength(ln,font=f3);d.text(((MW-tw)/2,y),ln,font=f3,fill=(255,250,235,255));y+=28
 proc.stdin.write(frame.tobytes())
 if i in (90,210,285): frames[i]=frame.copy()
proc.stdin.close();proc.wait()
frames[285].save(f'{BASE}/perakitan-akhir/tes-prolog-10dtk-frame-20261215.jpg',quality=92)
sh=Image.new('RGB',(W//2*3,H//2))
for j,i in enumerate((90,210,285)): sh.paste(frames[i].resize((W//2,H//2)),(j*W//2,0))
sh.save(f'{BASE}/perakitan-akhir/tes-prolog-10dtk-lembar-20261215.jpg',quality=90)
inputs=[];filters=[];labels=[]
for idx,r in enumerate(rows):
 inputs+=['-i',f"{BASE}/{r['vo']['file']}"];ms=int(r['offset_lokal_dtk']*1000)
 filters.append(f"[{idx+1}:a]aresample=48000,adelay={ms}:all=1[vo{idx}]");labels.append(f"[vo{idx}]")
inputs+=['-ss','4','-i',f'{BASE}/audio/masuk/1204_bgm02_the-pyre.mp3']
filters.append("[3:a]aresample=48000,volume=0.10,afade=t=in:st=0:d=1.2,afade=t=out:st=8.8:d=1.2[bgm]");labels.append("[bgm]")
filters.append(''.join(labels)+"amix=inputs=3:duration=longest:normalize=0,apad,atrim=0:10,loudnorm=I=-16:TP=-1:LRA=11[a]")
out=f'{BASE}/perakitan-akhir/tes-prolog-10dtk-20261215.mp4'
subprocess.run(['ffmpeg','-y','-i',silent]+inputs+['-filter_complex',';'.join(filters),'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-t','10',out],check=True)
print(out,DUR)
