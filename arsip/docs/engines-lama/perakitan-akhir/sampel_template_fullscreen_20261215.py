from PIL import Image,ImageDraw,ImageFont,ImageOps
import subprocess,math,json,sys
import numpy as np
BASE='..'
FORMAT=json.load(open(f'{BASE}/format/v6.5.json')); print('format',FORMAT.get('format'))
print('fonts AlegreyaSans-Regular.ttf AlegreyaSans-Bold.ttf from peta/fonts; label aktif 14.625px')
plan=json.load(open(f'{BASE}/shot_plan.json')); rows=plan['blok'][8]['shots'][6:8]
DUR=18.0; W,H,FPS=1280,720,30; MW,MH=1120,623; N=int(FPS*DUR)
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
OFF=[0.0,6.862]
cues=[]
for r,off in zip(rows,OFF):
 words=r['teks'].split();chunks=[];cur=''
 for w in words:
  if len(cur)+len(w)+1>42 and cur: chunks.append(cur);cur=w
  else: cur=(cur+' '+w).strip()
 if cur: chunks.append(cur)
 pairs=[chunks[i:i+2] for i in range(0,len(chunks),2)]
 total=sum(len(' '.join(p)) for p in pairs);t=off
 for p in pairs:
  d=r['vo']['durasi_dtk']*len(' '.join(p))/total;cues.append((t,min(t+d,DUR),p));t+=d
silent='/tmp/sampel-fullscreen-silent.mp4'
proc=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-pix_fmt','yuv420p','-crf','16','-preset','medium',silent],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
frames={}
for i in range(N):
 t=i/FPS
 # kamera region -> zoom kota 0-3, tahan, keluar zoom balik 13.5-15
 if t<3: zoom=math.exp(math.log(3.4)*(1-smoother(t/3))+math.log(6.8)*smoother(t/3))
 elif t<13.5: zoom=6.8
 elif t<15: zoom=math.exp(math.log(6.8)*(1-smoother((t-13.5)/1.5))+math.log(3.4)*smoother((t-13.5)/1.5))
 else: zoom=3.4
 cx,cy=proj(28.97,41.0);vw=2560/zoom;vh=vw*MH/MW
 x0=min(max(cx-vw/2,0),2560-vw);y0=min(max(cy-vh/2,0),1440-vh)
 def crop(im): return im.transform((MW,MH),Image.AFFINE,(vw/MW,0,x0,0,vh/MH,y0),resample=Image.BICUBIC)
 mp=crop(state_arc_strong if t>=13.5 else state_arc)
 frame=Image.new('RGB',(W,H),(43,36,29)); frame.paste(mp,(0,0)); d=ImageDraw.Draw(frame,'RGBA')
 def screen(lon_,lat_):
  px,py=proj(lon_,lat_); return (px-x0)/vw*MW,(py-y0)/vh*MH
 # fullscreen adegan besar 3.0-13.5, masuk/keluar fade+zoom topeng
 fu=0
 if 3.0<=t<13.5: fu=clamp01((t-3.0)/0.6)
 elif 13.5<=t<14.1: fu=1-clamp01((t-13.5)/0.6)
 if fu>0:
  kb=clamp01((t-3.0)/10.5); sc=1.04+0.06*kb
  sw,sh=int(MW*sc),int(MH*sc)
  big=ImageOps.fit(still,(sw,sh),Image.LANCZOS)
  px=int((sw-MW)*(0.35+0.3*kb)); py=int((sh-MH)*(0.4+0.2*kb))
  big=big.crop((px,py,px+MW,py+MH)).convert('RGBA'); big.putalpha(int(255*fu))
  frame.paste(big,(0,0),big); d=ImageDraw.Draw(frame,'RGBA')
  if fu>0.5:
   d.rectangle([0,MH-44,MW,MH],fill=(43,36,29,210))
   d.text((16,MH-36),'Constantinople · 12 April 1204',font=font(18,True),fill=(252,242,222,255))
   tw=d.textlength('AI generated imagery',font=font(13)); d.text((MW-tw-16,MH-32),'AI generated imagery',font=font(13),fill=(255,246,220,230))
 # pin aktif di peta (sebelum & sesudah fullscreen)
 if fu<0.5:
  sx,sy=screen(28.97,41.0); r=12+5*math.sin(t*3)
  d.ellipse([sx-r,sy-r,sx+r,sy+r],outline=(255,240,200,255),width=3)
  d.ellipse([sx-5,sy-5,sx+5,sy+5],fill=(122,52,132,255),outline=(255,240,200,255),width=2)
  lx=int(sx+r+14) if sx+r+14+LAB_C.width<MW-4 else int(sx-r-14-LAB_C.width)
  frame.paste(LAB_C,(lx,int(sy-LAB_C.height/2)),LAB_C); d=ImageDraw.Draw(frame,'RGBA')
 d.rounded_rectangle([18,14,118,46],radius=6,fill=(74,63,50,235))
 tw=d.textlength('1204',font=font(17,True)); d.text((68-tw/2,20),'1204',font=font(17,True),fill=(252,242,222,255))
 d.rectangle([MW,0,W,MH],fill=(84,74,62,255))
 d.text((MW+12,10),'THE WORLD',font=font(13,True),fill=(252,242,222,255))
 d.text((MW+12,28),'1198–1215',font=font(11),fill=(252,242,222,220))
 d.line([MW+18,58,MW+18,520],fill=(210,195,170,180),width=1)
 yy=500; d.rectangle([MW,yy-4,W,yy+40],fill=(178,74,32,255))
 d.ellipse([MW+13,yy+4,MW+23,yy+14],outline=(252,242,222,255),width=1)
 d.text((MW+30,yy),'1204',font=font(12,True),fill=(252,242,222,255))
 d.text((MW+30,yy+15),'Constantinople',font=font(10),fill=(252,242,222,220))
 d.rectangle([0,MH,W,H],fill=(43,36,29,255))
 for a,b,ls in cues:
  if a<=t<b:
   f3=font(22); y=MH+18 if len(ls)>1 else MH+34
   for ln in ls:
    tw=d.textlength(ln,font=f3); d.text(((MW-tw)/2,y),ln,font=f3,fill=(255,250,235,255)); y+=28
 proc.stdin.write(frame.tobytes())
 if i in (45,150,270,390,480): frames[i]=frame.copy()
proc.stdin.close(); proc.wait()
sh=Image.new('RGB',(W//2*3,H//2*2),(43,36,29))
for j,i in enumerate((45,150,270,390,480)): sh.paste(frames[i].resize((W//2,H//2)),((j%3)*W//2,(j//3)*H//2))
sh.save(f'{BASE}/perakitan-akhir/sampel-template-fullscreen-lembar-20261215.jpg',quality=90)
frames[270].save(f'{BASE}/perakitan-akhir/sampel-template-fullscreen-frame-20261215.jpg',quality=92)
inputs=[];filters=[];labels=[]
for idx,(r,off) in enumerate(zip(rows,OFF)):
 inputs+=['-i',f"{BASE}/{r['vo']['file']}"]; ms=int(off*1000)
 filters.append(f"[{idx+1}:a]aresample=48000,adelay={ms}:all=1[vo{idx}]"); labels.append(f"[vo{idx}]")
inputs+=['-ss','4','-i',f'{BASE}/audio/masuk/1204_bgm02_the-pyre.mp3']
filters.append("[3:a]aresample=48000,volume=0.10,afade=t=in:st=0:d=1.2,afade=t=out:st=16.8:d=1.2[bgm]"); labels.append("[bgm]")
filters.append(''.join(labels)+"amix=inputs=3:duration=longest:normalize=0,apad,atrim=0:18,loudnorm=I=-16:TP=-1.5:LRA=11[a]")
out=f'{BASE}/perakitan-akhir/sampel-template-fullscreen-20261215.mp4'
subprocess.run(['ffmpeg','-y','-i',silent]+inputs+['-filter_complex',';'.join(filters),'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-t','18',out],check=True)
print(out,DUR)
