from PIL import Image,ImageDraw,ImageFont
import subprocess,math,json,sys
import numpy as np
BASE='..'
src=Image.open(f'{BASE}/peta/peta-dunia-1204-plain-v4-borderless.png').convert('RGB').resize((2560,1440),Image.LANCZOS)
RX=np.array([1.0000,0.9986,0.9954,0.9900,0.9822,0.9730,0.9600,0.9427,0.9216,0.8962,0.8679,0.8350,0.7986,0.7597,0.7186,0.6732,0.6213,0.5722,0.5322])
RY=np.array([0.0000,0.0620,0.1240,0.1860,0.2480,0.3100,0.3720,0.4340,0.4958,0.5571,0.6176,0.6769,0.7346,0.7903,0.8435,0.8936,0.9394,0.9761,1.0000])
SS=2;CW,CH=3840*SS,2160*SS;K=3840/2560.0;SCALE=(2440.0*K)/(2*0.8487*math.pi)*SS
def proj(lon,lat):
 a=abs(lat);i=min(int(a//5),17);f=(a-i*5)/5.0
 rx=RX[i]*(1-f)+RX[i+1]*f;ry=RY[i]*(1-f)+RY[i+1]*f
 x=0.8487*math.radians(lon)*rx;y=1.3523*ry*(1 if lat>=0 else -1)
 return (CW/2+x*SCALE)/SS*2/3,(CH/2-y*SCALE)/SS*2/3
FORMAT=json.load(open(f'{BASE}/format/v6.5.json')); print('format',FORMAT.get('format')); print('fonts AlegreyaSans-Regular.ttf AlegreyaSans-Bold.ttf from peta/fonts')
plan=json.load(open(f'{BASE}/shot_plan.json')); rows=plan['baris'][:12]
DUR=rows[-1]['offset_dtk']+rows[-1]['vo']['durasi_dtk']+0.4
# wash masks per line: (maskfile,color)
MP=f'{BASE}/peta/mask-prolog-20261214'
MP=f'{BASE}/peta/mask-prolog-20261214'; MV=f'{BASE}/peta'
# warna label = warna wash wilayah yang disebut (QC Skipper)
wash=[[],
[(f'{MV}/mask-byzantine-v4.png',(122,52,132)),(f'{MP}/mask-venice.png',(20,130,130)),(f'{MV}/mask-second-bulgarian-empire-v4.png',(60,140,70)),(f'{MP}/mask-georgia.png',(210,130,30))],
[(f'{MV}/mask-byzantine-v4.png',(122,52,132)),(f'{MP}/mask-venice.png',(20,130,130)),(f'{MV}/mask-second-bulgarian-empire-v4.png',(60,140,70)),(f'{MP}/mask-georgia.png',(210,130,30))],
[(f'{MP}/mask-england.png',(172,38,56)),(f'{MP}/mask-france2.png',(34,74,168))],
[(f'{MV}/mask-ayyubid-v4.png',(200,160,40))],
[(f'{MV}/mask-ghurid-dynasty-v4.png',(190,110,30))],
[(f'{MV}/mask-mongol-empire-1206-v4.png',(150,90,40))],
[(f'{MV}/mask-song-v4.png',(34,110,60)),(f'{MV}/mask-great-jin-v4.png',(170,60,60)),(f'{MV}/mask-western-xia-v4.png',(190,150,40))],
[(f'{MP}/mask-toulouse.png',(120,60,150))],
[(f'{MV}/mask-khwarezmid-v4.png',(20,120,110))],
[(f'{MP}/mask-spain.png',(190,110,30))],
[]]
def loadmask(p):
 im=Image.open(p).convert('L')
 if im.size!=(2560,1440): im=im.resize((2560,1440),Image.LANCZOS)
 return np.asarray(im,dtype=np.float32)/255.0
masks=[[ (loadmask(p),c) for p,c in w] for w in wash]
_y=int(proj(0,35.8)[1]); masks[10][0][0][_y:,:]=0  # SPAIN wash hanya Iberia, bukan Almohad Afrika Utara
base=np.asarray(src,dtype=np.float32)
# precomposite state per line (accumulated dim + active bright), crossfade in render via alpha of active
states=[];acc=[]
for i in range(12):
 img=base.copy()
 for m,c in acc:
  a=(m*0.20)[...,None];img=img*(1-a)+np.array(c,dtype=np.float32)*a
 for m,c in masks[i]:
  a=(m*0.50)[...,None];img=img*(1-a)+np.array(c,dtype=np.float32)*a
 states.append(Image.fromarray(np.clip(img,0,255).astype(np.uint8)))
 acc=acc+masks[i]
keys=[(0.0,20,28,1.0,None,0),
(rows[1]['offset_dtk'],27,42.5,2.35,'CONSTANTINOPLE',rows[1]['offset_dtk']),
(rows[2]['offset_dtk'],27,42.5,2.35,'CONSTANTINOPLE',rows[1]['offset_dtk']),
(rows[3]['offset_dtk'],0,50,2.2,'ENGLAND',rows[3]['offset_dtk']),
(rows[4]['offset_dtk'],31.2,29.9,2.2,'EGYPT',rows[4]['offset_dtk']),
(rows[5]['offset_dtk'],77.2,28.6,2.3,'DELHI',rows[5]['offset_dtk']),
(rows[6]['offset_dtk'],105,47,2.0,'THE STEPPE',rows[6]['offset_dtk']),
(rows[7]['offset_dtk'],109,34,2.15,'SONG',rows[7]['offset_dtk']),
(rows[8]['offset_dtk'],2,45,2.3,'SOUTHERN FRANCE',rows[8]['offset_dtk']),
(rows[9]['offset_dtk'],60,41.5,2.2,'KHWAREZM',rows[9]['offset_dtk']),
(rows[10]['offset_dtk'],-3.5,40.0,2.2,'SPAIN',rows[10]['offset_dtk']),
(rows[11]['offset_dtk'],20,28,1.0,'CONSTANTINOPLE',rows[11]['offset_dtk']),
(DUR,20,28,1.0,'CONSTANTINOPLE',rows[11]['offset_dtk'])]
def smoother(t): return t*t*t*(t*(t*6-15)+10)
def cam(t):
 idx=0
 for j,k in enumerate(keys):
  if t>=k[0]: idx=j
 b=keys[idx];a=keys[idx-1] if idx>0 else b
 u=smoother(min((t-b[0])/2.5,1)) if idx>0 else 1
 return a[1]+(b[1]-a[1])*u,a[2]+(b[2]-a[2])*u,math.exp(math.log(a[3])+(math.log(b[3])-math.log(a[3]))*u)
def line_at(t):
 i=0
 for j,r in enumerate(rows):
  if t>=r['offset_dtk']: i=j
 return i
cues=[]
for r in rows:
 for c in r['mt']['subtitle']['cue']: cues.append((c['mulai_absolut_dtk'],c['mulai_absolut_dtk']+c['durasi_dtk'],c['baris']))
FD=f'{BASE}/peta/fonts'
def font(sz,bold=False):
 return ImageFont.truetype(f'{FD}/AlegreyaSans-Bold.ttf' if bold else f'{FD}/AlegreyaSans-Regular.ttf',sz)
W,H,FPS=1280,720,30;MW,MH=1120,623;N=int(FPS*DUR)
sys.path.insert(0,f'{BASE}/segmen-01/final-v36/builder-beku')
from collage import paper_piece
WARNA={'CONSTANTINOPLE':(122,52,132),'ENGLAND':(172,38,56),'EGYPT':(200,160,40),'DELHI':(190,110,30),'THE STEPPE':(150,90,40),'SONG':(34,110,60),'SOUTHERN FRANCE':(120,60,150),'KHWAREZM':(20,120,110),'SPAIN':(190,110,30)}
def buat_label(nama):
 col=WARNA[nama];f=font(14.625,True);tmp=ImageDraw.Draw(Image.new('RGBA',(10,10)));tw=int(tmp.textlength(nama,font=f))
 isi=Image.new('RGBA',(tw+20,23),(252,250,244,255));dd=ImageDraw.Draw(isi)
 dd.rectangle([0,0,4,23],fill=col+(255,));dd.text((9,3),nama,font=f,fill=col+(255,))
 return paper_piece(isi,seed=hash(nama)%997,edge=4,jag=2.6,angle=-0.8)
LABEL={n:buat_label(n) for n in WARNA}
PIN={'CONSTANTINOPLE':(28.97,41.0),'ENGLAND':(-1,52.5),'EGYPT':(31.2,29.9),'DELHI':(77.2,28.6),'THE STEPPE':(105,47),'SONG':(112,31),'SOUTHERN FRANCE':(1.5,43.6),'KHWAREZM':(60,41.5),'SPAIN':(-3.5,40.0)}
silent='/tmp/prolog-full-revisi-silent.mp4'
proc=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-pix_fmt','yuv420p','-crf','16','-preset','medium',silent],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
sheet=[]
for i in range(N):
 t=i/FPS;li=line_at(t)
 # wash composite: state (prev accumulated) + active fade-in 0.8s bright
 full=states[li]
 lon,lat,zoom=cam(t);cx,cy=proj(lon,lat);vw=2560/zoom;vh=vw*MH/MW
 x0=min(max(cx-vw/2,0),2560-vw);y0=min(max(cy-vh/2,0),1440-vh)
 frame=Image.new('RGB',(W,H),(43,36,29))
 mp=full.transform((MW,MH),Image.AFFINE,(vw/MW,0,x0,0,vh/MH,y0),resample=Image.BICUBIC)
 if li>0 and t-rows[li]['offset_dtk']<0.8:
  prev=states[li-1].transform((MW,MH),Image.AFFINE,(vw/MW,0,x0,0,vh/MH,y0),resample=Image.BICUBIC)
  mp=Image.blend(prev,mp,(t-rows[li]['offset_dtk'])/0.8)
 frame.paste(mp,(0,0))
 d=ImageDraw.Draw(frame,'RGBA')
 act=[k for k in keys if k[4] and k[5]<=t]
 if act:
  k=act[-1];px,py=proj(*PIN[k[4]]);sx=(px-x0)/vw*MW;sy=(py-y0)/vh*MH
  age=t-k[5];r=10+6*math.sin(min(age*3,math.pi));col=WARNA[k[4]]
  d.ellipse([sx-r,sy-r,sx+r,sy+r],outline=(255,240,200,255),width=3)
  d.ellipse([sx-5,sy-5,sx+5,sy+5],fill=col+(255,),outline=(255,240,200,255),width=2)
  lab=LABEL[k[4]];pop=min(age/0.18,1.0);sc=0.7+0.3*(1-(1-pop)**3)
  if sc<1: lab=lab.resize((int(lab.width*sc),int(lab.height*sc)),Image.LANCZOS)
  lx=int(sx+r+14) if sx+r+14+lab.width<MW-4 else int(sx-r-14-lab.width);ly=int(min(max(sy-lab.height/2,4),MH-lab.height-4))
  frame.paste(lab,(lx,ly),lab);d=ImageDraw.Draw(frame,'RGBA')
 d.rounded_rectangle([18,14,118,46],radius=6,fill=(74,63,50,235));d.text((48,20),'1200',font=font(17,True),fill=(252,242,222,255))
 d.rectangle([MW,0,W,MH],fill=(84,74,62,255))
 d.text((MW+12,10),'THE WORLD',font=font(13,True),fill=(252,242,222,255));d.text((MW+12,28),'1198–1215',font=font(11),fill=(252,242,222,220))
 d.line([MW+18,58,MW+18,520],fill=(210,195,170,180),width=1)
 names=['World c. 1200','Constantinople','One fire','England','Egypt','Delhi','The steppe','China','Southern France','Khwarezm','Spain','1198-1215']
 for j in range(li+1):
  yy=500-(li-j)*45
  if j==li: d.rectangle([MW,yy-4,W,yy+40],fill=(178,74,32,255))
  d.ellipse([MW+13,yy+4,MW+23,yy+14],outline=(252,242,222,255),width=1)
  d.text((MW+30,yy),'1200',font=font(12,True),fill=(252,242,222,255))
  d.text((MW+30,yy+15),names[j],font=font(10),fill=(252,242,222,220))
 d.rectangle([0,MH,W,H],fill=(43,36,29,255))
 lx=MW+14
 d.text((16,MH-24),'AI generated imagery',font=font(13),fill=(255,246,220,200),stroke_width=1,stroke_fill=(0,0,0,180))
 for a,b,ls in cues:
  if a<=t<b:
   f3=font(22);y=MH+18 if len(ls)>1 else MH+34
   for ln in ls:
    tw=d.textlength(ln,font=f3);d.text(((MW-tw)/2,y),ln,font=f3,fill=(255,250,235,255));y+=28
 proc.stdin.write(frame.tobytes())
 if i in [60,300,600,1200,1800,2400,3000,3600]: sheet.append(frame.copy())
proc.stdin.close();proc.wait()
sh=Image.new('RGB',(W//2*4,H//2*2))
for j,fr in enumerate(sheet[:8]): sh.paste(fr.resize((W//2,H//2)),((j%4)*W//2,(j//4)*H//2))
sh.save(f'{BASE}/perakitan-akhir/lembar-frame-prolog-full-revisi-20261214.jpg',quality=90)
inputs=[];filters=[];labels=[]
for idx,r in enumerate(rows):
 inputs+=['-i',f"{BASE}/{r['vo']['file']}"];ms=int(r['offset_dtk']*1000)
 filters.append(f"[{idx+1}:a]aresample=48000,adelay={ms}:all=1[vo{idx}]");labels.append(f"[vo{idx}]")
inputs+=['-ss','4','-i',f'{BASE}/audio/masuk/1204_bgm02_the-pyre.mp3']
filters.append(f"[13:a]aresample=48000,volume=0.10,afade=t=in:st=0:d=1.2,afade=t=out:st={DUR-1.2}:d=1.2[bgm]");labels.append("[bgm]")
filters.append(''.join(labels)+f"amix=inputs=13:duration=longest:normalize=0,apad,atrim=0:{DUR},loudnorm=I=-16:TP=-1:LRA=11[a]")
out=f'{BASE}/perakitan-akhir/prolog-full-revisi-20261214.mp4'
subprocess.run(['ffmpeg','-y','-i',silent]+inputs+['-filter_complex',';'.join(filters),'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-t',str(DUR),out],check=True)
print(out,DUR)
