from PIL import Image,ImageDraw,ImageFont,ImageOps
import subprocess,math,json,sys
import numpy as np
BASE='..'
FORMAT=json.load(open(f'{BASE}/format/v6.5.json')); print('format',FORMAT.get('format'))
print('fonts AlegreyaSans-Regular.ttf AlegreyaSans-Bold.ttf from peta/fonts; label aktif 14.625px')
plan=json.load(open(f'{BASE}/shot_plan.json')); rows=plan['blok'][0]['shots'][:4]
DUR=26.0; W,H,FPS=1280,720,30; MW,MH=1120,623; N=int(FPS*DUR)
src=Image.open(f'{BASE}/peta/peta-dunia-1204-plain-v4-borderless.png').convert('RGB').resize((2560,1440),Image.LANCZOS)
RX=np.array([1.0000,0.9986,0.9954,0.9900,0.9822,0.9730,0.9600,0.9427,0.9216,0.8962,0.8679,0.8350,0.7986,0.7597,0.7186,0.6732,0.6213,0.5722,0.5322])
RY=np.array([0.0000,0.0620,0.1240,0.1860,0.2480,0.3100,0.3720,0.4340,0.4958,0.5571,0.6176,0.6769,0.7346,0.7903,0.8435,0.8936,0.9394,0.9761,1.0000])
SS=2;CW,CH=3840*SS,2160*SS;K=3840/2560.0;SCALE=(2440.0*K)/(2*0.8487*math.pi)*SS
def proj(lon,lat):
 a=abs(lat);i=min(int(a//5),17);f=(a-i*5)/5.0
 rx=RX[i]*(1-f)+RX[i+1]*f;ry=RY[i]*(1-f)+RY[i+1]*f
 x=0.8487*math.radians(lon)*rx;y=1.3523*ry*(1 if lat>=0 else -1)
 return (CW/2+x*SCALE)/SS*2/3,(CH/2-y*SCALE)/SS*2/3
MP=f'{BASE}/peta/mask-prolog-20261214';MV=f'{BASE}/peta'
def loadmask(p):
 im=Image.open(p).convert('L')
 if im.size!=(2560,1440): im=im.resize((2560,1440),Image.LANCZOS)
 return np.asarray(im,dtype=np.float32)/255.0
base=np.asarray(src,dtype=np.float32)
def washed(specs,alpha=0.50):
 img=base.copy()
 for p,c in specs:
  m=loadmask(p);a=(m*alpha)[...,None];img=img*(1-a)+np.array(c,dtype=np.float32)*a
 return Image.fromarray(np.clip(img,0,255).astype(np.uint8))
arc=[(f'{MV}/mask-byzantine-v4.png',(122,52,132)),(f'{MP}/mask-venice.png',(20,130,130)),(f'{MV}/mask-second-bulgarian-empire-v4.png',(60,140,70)),(f'{MP}/mask-georgia.png',(210,130,30)),(f'{MV}/mask-empire-of-trebizond-v4.png',(230,170,40)),(f'{MV}/mask-nicaean-empire-v4.png',(70,160,200)),(f'{MV}/mask-latin-empire-v4.png',(200,60,60))]
# Zara: kota, bukan polity bermask -> cakram wilayah kota di pesisir Dalmatia
_zx,_zy=proj(15.23,45.11); _zm=Image.new('L',(2560,1440),0); ImageDraw.Draw(_zm).ellipse([_zx-16,_zy-16,_zx+16,_zy+16],fill=255); _zm.save('/tmp/mask-zara-kota.png')
arc.insert(2,('/tmp/mask-zara-kota.png',(240,110,160)))
state_arc=washed(arc,0.50); state_arc_strong=washed(arc,0.72)
state_eng=washed([(f'{MP}/mask-england.png',(178,74,32)),(f'{MP}/mask-angevin.png',(200,120,40))],0.55)
FD=f'{BASE}/peta/fonts'
def font(sz,bold=False):
 return ImageFont.truetype(f'{FD}/AlegreyaSans-Bold.ttf' if bold else f'{FD}/AlegreyaSans-Regular.ttf',sz)
sys.path.insert(0,f'{BASE}/segmen-01/final-v36/builder-beku')
from collage import paper_piece
def make_label(text,col):
 f=font(14.625,True);tmp=ImageDraw.Draw(Image.new('RGBA',(10,10)))
 tw=int(tmp.textlength(text,font=f))
 isi=Image.new('RGBA',(tw+20,23),(252,250,244,255));dd=ImageDraw.Draw(isi)
 dd.rectangle([0,0,4,23],fill=col+(255,));dd.text((9,3),text,font=f,fill=col+(255,))
 return paper_piece(isi,seed=7,edge=4,jag=2.6,angle=-0.8)
LAB_C=make_label('CONSTANTINOPLE',(122,52,132)); LAB_E=make_label('ENGLAND',(178,74,32))
still=Image.open(f'{BASE}/still-v3192-baru/still-11-serangan-tembok.png').convert('RGB')
panel=ImageOps.fit(still,(500,281),Image.LANCZOS)
def smoother(t): return t*t*t*(t*(t*6-15)+10)
def clamp01(x): return min(max(x,0),1)
# kamera: dunia -> pan tengah -> zoom Konstantinopel -> tahan -> pan Inggris zoom
def cam(t):
 if t<6.5: return 20,28,1.0
 if t<9.0: # pan dulu ke tengah event
  u=smoother((t-6.5)/2.5); return 20+6*u,28+14.3*u,1.0
 if t<11.5: # zoom berjangkar
  u=smoother((t-9.0)/2.5); return 26,42.3,math.exp(math.log(2.9)*u)
 if t<19.7: return 26,42.3,2.9
 if t<22.2: # pan jauh ke Inggris, zoom keluar sebagian
  u=smoother((t-19.7)/2.5); return 26-27*u,42.3+9.7*u,math.exp(math.log(2.9)*(1-u)+math.log(2.0)*u)
 return -1,52,2.0
cues=[]
for r in rows:
 words=r['teks'].split();chunks=[];cur=''
 for w in words:
  if len(cur)+len(w)+1>42 and cur: chunks.append(cur);cur=w
  else: cur=(cur+' '+w).strip()
 if cur: chunks.append(cur)
 pairs=[chunks[i:i+2] for i in range(0,len(chunks),2)]
 total=sum(len(' '.join(p)) for p in pairs);t=r['offset_lokal_dtk']
 for p in pairs:
  d=r['vo']['durasi_dtk']*len(' '.join(p))/total;cues.append((t,min(t+d,DUR),p));t+=d
silent='/tmp/sampel-transisi-silent.mp4'
proc=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-pix_fmt','yuv420p','-crf','16','-preset','medium',silent],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
frames={}
for i in range(N):
 t=i/FPS
 lon,lat,zoom=cam(t);cx,cy=proj(lon,lat);vw=2560/zoom;vh=vw*MH/MW
 x0=min(max(cx-vw/2,0),2560-vw);y0=min(max(cy-vh/2,0),1440-vh)
 def crop(im): return im.transform((MW,MH),Image.AFFINE,(vw/MW,0,x0,0,vh/MH,y0),resample=Image.BICUBIC)
 if t<6.5: mp=crop(src)
 elif t<7.3: mp=Image.blend(crop(src),crop(state_arc),(t-6.5)/0.8)  # wash tujuan menyala
 elif t<16.0: mp=crop(state_arc)
 elif t<19.7: mp=Image.blend(crop(state_arc),crop(state_arc_strong),clamp01((t-16.0)/2.5))  # rambatan menguat
 elif t<20.5: mp=Image.blend(crop(state_arc_strong),crop(state_eng),(t-19.7)/0.8)  # wash lama padam, tujuan menyala
 else: mp=crop(state_eng)
 frame=Image.new('RGB',(W,H),(43,36,29)); frame.paste(mp,(0,0)); d=ImageDraw.Draw(frame,'RGBA')
 def screen(lon_,lat_):
  px,py=proj(lon_,lat_); return (px-x0)/vw*MW,(py-y0)/vh*MH
 # rute jalur asli Venesia-Adriatik-Ionia-Aegea-Dardanella-Marmara-Konstantinopel, tumbuh 16.0-19.0
 if 16.0<=t<20.5:
  u=smoother(clamp01((t-16.0)/3.0))
  WPS=[(12.34,45.44),(13.6,44.9),(14.8,44.0),(15.6,43.2),(17.2,42.4),(18.6,41.2),(19.0,40.0),(19.2,38.6),(20.0,37.2),(21.4,36.2),(22.6,35.85),(23.9,36.55),(24.7,37.8),(25.4,38.9),(25.95,39.85),(26.35,40.15),(26.75,40.45),(27.6,40.75),(28.5,40.95),(28.97,41.0)]
  pp=[WPS[0]]+WPS+[WPS[-1]]; ll=[]
  for ii in range(1,len(pp)-2):
   for j in range(24):
    s=j/24; s2,s3=s*s,s*s*s
    ll.append(tuple(0.5*((2*pp[ii][k])+(-pp[ii-1][k]+pp[ii+1][k])*s+(2*pp[ii-1][k]-5*pp[ii][k]+4*pp[ii+1][k]-pp[ii+2][k])*s2+(-pp[ii-1][k]+3*pp[ii][k]-3*pp[ii+1][k]+pp[ii+2][k])*s3) for k in range(2)))
  ll.append(WPS[-1]); pts=[screen(lon,lat) for lon,lat in ll]
  n=max(3,int(len(pts)*u)); seg=pts[:n]
  def siluet(seg,w0,w1,head_l,head_w):
   L=[];R=[]
   for i,(x,y) in enumerate(seg):
    x2,y2=seg[min(i+1,len(seg)-1)]; x1,y1=seg[max(i-1,0)]
    dx,dy=x2-x1,y2-y1; m=math.hypot(dx,dy) or 1; nx,ny=-dy/m,dx/m
    w=(w0+(w1-w0)*i/(len(seg)-1))/2; L.append((x+nx*w,y+ny*w)); R.append((x-nx*w,y-ny*w))
   hx,hy=seg[-1]; px,py=seg[-2]; dx,dy=hx-px,hy-py; m=math.hypot(dx,dy) or 1; dx,dy=dx/m,dy/m; nx,ny=-dy,dx
   tip=(hx+dx*head_l,hy+dy*head_l)
   return L+[(hx+nx*head_w/2,hy+ny*head_w/2),tip,(hx-nx*head_w/2,hy-ny*head_w/2)]+R[::-1]
  if u>0.02:
   d.polygon(siluet(seg,7,10,26,24),fill=(252,242,222,255))
   d.polygon(siluet(seg,4.5,7,22,18),fill=(60,40,25,255))
   d.polygon(siluet(seg,2.5,4.5,18,13),fill=(200,60,40,255))
 # pin + satu label aktif
 if 9.0<=t<19.7:
  sx,sy=screen(28.97,41.0); age=t-9.0; r=10+6*math.sin(min(age*3,math.pi))
  d.ellipse([sx-r,sy-r,sx+r,sy+r],outline=(255,240,200,255),width=3)
  d.ellipse([sx-5,sy-5,sx+5,sy+5],fill=(122,52,132,255),outline=(255,240,200,255),width=2)
  pop=min(age/0.18,1.0); sc=0.7+0.3*(1-(1-pop)**3); lab=LAB_C
  if sc<1: lab=lab.resize((int(lab.width*sc),int(lab.height*sc)),Image.LANCZOS)
  lx=int(sx+r+14) if sx+r+14+lab.width<MW-4 else int(sx-r-14-lab.width)
  ly=int(min(max(sy-lab.height/2,4),MH-lab.height-4)); frame.paste(lab,(lx,ly),lab); d=ImageDraw.Draw(frame,'RGBA')
 if t>=22.2:
  sx,sy=screen(-0.12,51.5); age=t-22.2; r=10+6*math.sin(min(age*3,math.pi))
  d.ellipse([sx-r,sy-r,sx+r,sy+r],outline=(255,240,200,255),width=3)
  d.ellipse([sx-5,sy-5,sx+5,sy+5],fill=(178,74,32,255),outline=(255,240,200,255),width=2)
  frame.paste(LAB_E,(int(sx+r+14),int(sy-LAB_E.height/2)),LAB_E); d=ImageDraw.Draw(frame,'RGBA')
 # panel still 12.5 masuk, 15.8 keluar kembali ke peta
 pu=0
 if 12.5<=t<15.8: pu=clamp01((t-12.5)/0.5)
 elif 15.8<=t<16.3: pu=1-clamp01((t-15.8)/0.5)
 if pu>0:
  pxx,pyy=24,int(MH-281-18+(1-pu)*30)
  fr=panel.convert('RGBA'); fr.putalpha(int(255*pu)); frame.paste(fr,(pxx,pyy),fr); d=ImageDraw.Draw(frame,'RGBA')
  d.rounded_rectangle([pxx,pyy,pxx+500,pyy+281],radius=10,outline=(120,95,60,255),width=3)
  d.rectangle([pxx,pyy+281-34,pxx+500,pyy+281],fill=(43,36,29,200))
  d.text((pxx+12,pyy+281-27),'Constantinople · 1204',font=font(16,True),fill=(252,242,222,255))
  tw=d.textlength('AI generated imagery',font=font(12)); d.text((pxx+500-tw-12,pyy+281-24),'AI generated imagery',font=font(12),fill=(255,246,220,220))
 year='c. 1200' if t<6.5 else ('1204' if t<19.7 else '1199')
 d.rounded_rectangle([18,14,118,46],radius=6,fill=(74,63,50,235))
 tw=d.textlength(year,font=font(17,True)); d.text((68-tw/2,20),year,font=font(17,True),fill=(252,242,222,255))
 # rel kanan v6.5
 d.rectangle([MW,0,W,MH],fill=(84,74,62,255))
 d.text((MW+12,10),'THE WORLD',font=font(13,True),fill=(252,242,222,255))
 d.text((MW+12,28),'1198–1215',font=font(11),fill=(252,242,222,220))
 d.line([MW+18,58,MW+18,520],fill=(210,195,170,180),width=1)
 names=['World c. 1200','Constantinople','England']; years=['c. 1200','1204','1199']
 li=0 if t<6.5 else (1 if t<19.7 else 2)
 for j in range(li+1):
  yy=500-(li-j)*45
  if j==li: d.rectangle([MW,yy-4,W,yy+40],fill=(178,74,32,255))
  d.ellipse([MW+13,yy+4,MW+23,yy+14],outline=(252,242,222,255),width=1)
  d.text((MW+30,yy),years[j],font=font(12,True),fill=(252,242,222,255))
  d.text((MW+30,yy+15),names[j],font=font(10),fill=(252,242,222,220))
 d.rectangle([0,MH,W,H],fill=(43,36,29,255))
 for a,b,ls in cues:
  if a<=t<b:
   f3=font(22); y=MH+18 if len(ls)>1 else MH+34
   for ln in ls:
    tw=d.textlength(ln,font=f3); d.text(((MW-tw)/2,y),ln,font=f3,fill=(255,250,235,255)); y+=28
 proc.stdin.write(frame.tobytes())
 if i in (90,300,420,540,720): frames[i]=frame.copy()
proc.stdin.close(); proc.wait()
sh=Image.new('RGB',(W//2*3,H//2*2),(43,36,29))
for j,i in enumerate((90,300,420,540,720)): sh.paste(frames[i].resize((W//2,H//2)),((j%3)*W//2,(j//3)*H//2))
sh.save(f'{BASE}/perakitan-akhir/sampel-template-transisi-v2-lembar-20261215.jpg',quality=90)
frames[540].save(f'{BASE}/perakitan-akhir/sampel-template-transisi-v2-frame-20261215.jpg',quality=92)
inputs=[];filters=[];labels=[]
for idx,r in enumerate(rows):
 inputs+=['-i',f"{BASE}/{r['vo']['file']}"]; ms=int(r['offset_lokal_dtk']*1000)
 filters.append(f"[{idx+1}:a]aresample=48000,adelay={ms}:all=1[vo{idx}]"); labels.append(f"[vo{idx}]")
inputs+=['-ss','4','-i',f'{BASE}/audio/masuk/1204_bgm02_the-pyre.mp3']
filters.append("[5:a]aresample=48000,volume=0.10,afade=t=in:st=0:d=1.2,afade=t=out:st=24.8:d=1.2[bgm]"); labels.append("[bgm]")
filters.append(''.join(labels)+"amix=inputs=5:duration=longest:normalize=0,apad,atrim=0:26,loudnorm=I=-16:TP=-1.5:LRA=11[a]")
out=f'{BASE}/perakitan-akhir/sampel-template-transisi-v2-20261215.mp4'
subprocess.run(['ffmpeg','-y','-i',silent]+inputs+['-filter_complex',';'.join(filters),'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-t','26',out],check=True)
print(out,DUR)
