"""Mockup Venice fleet symbol (B1-12 'arrived' card). Draws options at REAL size on a real 1280x720 frame.
usage: python buat_mockup.py <frame_with_card.png> <frame_clean_map.png> <out_dir>
Base = a final-render frame of B1-12 (card) with the map area (x>=498) taken from a frame of the same camera without ships."""
import sys, math, os
from PIL import Image, ImageDraw
CARD, CLEAN, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
INK=(52,40,30); CREAM=(246,239,222); MAROON=(190,84,44); WINE=(150,20,40); TEAL=(36,78,92)
base=Image.open(CARD).convert('RGB'); clean=Image.open(CLEAN).convert('RGB')
base.paste(clean.crop((498,0,1120,622)),(498,0))
PIN=(590,268)
K=8   # supersample
def sine(d,cx,y,w,amp,col,lw,ph=0.0,n=1.5):
    pts=[(cx-w/2+i*w/60, y+amp*math.sin(ph+n*2*math.pi*i/60)) for i in range(61)]; d.line(pts,fill=col,width=lw,joint='curve')
def cog(d,cx,cy,r,col,cross=None,lw=None):
    """one-mast medieval cog: curved hull, square sail with small cross, pennant, 2 wave lines under it"""
    lw=lw or max(2,int(r*0.09))
    hull=[(cx-0.78*r,cy+0.10*r),(cx+0.78*r,cy+0.10*r),(cx+0.88*r,cy-0.02*r),(cx+0.62*r,cy+0.46*r),(cx-0.62*r,cy+0.46*r),(cx-0.90*r,cy-0.06*r)]
    d.polygon(hull,fill=col)
    d.line([(cx,cy-0.78*r),(cx,cy+0.10*r)],fill=col,width=lw)
    d.polygon([(cx-0.52*r,cy-0.66*r),(cx+0.52*r,cy-0.66*r),(cx+0.60*r,cy-0.02*r),(cx-0.60*r,cy-0.02*r)],fill=col)
    d.polygon([(cx,cy-0.80*r),(cx+0.34*r,cy-0.72*r),(cx,cy-0.62*r)],fill=col)
    if cross:
        d.line([(cx,cy-0.56*r),(cx,cy-0.12*r)],fill=cross,width=max(2,int(r*0.10))); d.line([(cx-0.22*r,cy-0.40*r),(cx+0.22*r,cy-0.40*r)],fill=cross,width=max(2,int(r*0.10)))
def waves(d,cx,cy,r,col,lw,rows=(0.64,0.86)):
    for k,y in enumerate(rows): sine(d,cx,cy+y*r,1.5*r,0.07*r,col,lw,ph=k*1.6,n=2)
def anchor(d,cx,cy,r,col):
    lw=max(2,int(r*0.12)); d.ellipse([cx-0.14*r,cy-0.80*r,cx+0.14*r,cy-0.52*r],outline=col,width=lw)
    d.line([(cx,cy-0.52*r),(cx,cy+0.62*r)],fill=col,width=lw); d.line([(cx-0.30*r,cy-0.32*r),(cx+0.30*r,cy-0.32*r)],fill=col,width=lw)
    d.arc([cx-0.62*r,cy-0.10*r,cx+0.62*r,cy+0.78*r],start=10,end=170,fill=col,width=lw)
    d.polygon([(cx-0.62*r,cy+0.40*r),(cx-0.40*r,cy+0.30*r),(cx-0.56*r,cy+0.62*r)],fill=col); d.polygon([(cx+0.62*r,cy+0.40*r),(cx+0.40*r,cy+0.30*r),(cx+0.56*r,cy+0.62*r)],fill=col)
def castle(d,cx,cy,r,col):
    w=0.74*r; d.rectangle([cx-w,cy-0.10*r,cx+w,cy+0.62*r],fill=col)
    for i in range(4): d.rectangle([cx-w+i*(2*w)/4+0.03*r,cy-0.34*r,cx-w+i*(2*w)/4+0.28*r,cy-0.08*r],fill=col)
    for sx in (-1,1):
        d.rectangle([cx+sx*w*0.95-0.18*r,cy-0.56*r,cx+sx*w*0.95+0.18*r,cy-0.08*r],fill=col)
    d.rectangle([cx-0.22*r,cy-0.60*r,cx+0.22*r,cy-0.08*r],fill=col)
    d.chord([cx-0.20*r,cy+0.22*r,cx+0.20*r,cy+0.82*r],180,360,fill=(0,0,0,0))
def badge(kind,size):
    n=size*K; im=Image.new('RGBA',(n,n),(0,0,0,0)); d=ImageDraw.Draw(im); c=n/2; R=n*0.46
    if kind in ('A','B','D'):
        d.ellipse([c-R,c-R,c+R,c+R],fill=MAROON+(255,),outline=INK+(255,),width=max(2,K))
        d.ellipse([c-R*0.86,c-R*0.86,c+R*0.86,c+R*0.86],outline=CREAM+(255,),width=max(1,K//2))
        if kind=='A': cog(d,c,c-R*0.10,R*0.80,CREAM+(255,),cross=MAROON+(255,)); waves(d,c,c-R*0.10,R*0.80,CREAM+(255,),max(2,K-2))
        if kind=='B': anchor(d,c,c,R*0.88,CREAM+(255,))
        if kind=='D': castle(d,c,c,R*0.92,CREAM+(255,))
    elif kind=='C':   # ink silhouette on a cream halo, no ring
        halo=Image.new('RGBA',(n,n),(0,0,0,0)); hd=ImageDraw.Draw(halo)
        cog(hd,c,c-R*0.10,R*0.86,CREAM+(255,),lw=max(2,int(R*0.20))); waves(hd,c,c-R*0.10,R*0.86,CREAM+(255,),max(4,K+3))
        from PIL import ImageFilter; halo=halo.filter(ImageFilter.MaxFilter(2*K+1)); im.alpha_composite(halo)
        d=ImageDraw.Draw(im); cog(d,c,c-R*0.10,R*0.86,INK+(255,),cross=CREAM+(255,)); waves(d,c,c-R*0.10,R*0.86,INK+(255,),max(2,K-2))
    elif kind=='E':   # reference-style (single colour line badge): cream disc, one-colour line, ship + wavy sea
        d.ellipse([c-R,c-R,c+R,c+R],fill=CREAM+(255,),outline=TEAL+(255,),width=max(2,int(K*0.9)))
        d.ellipse([c-R*0.86,c-R*0.86,c+R*0.86,c+R*0.86],outline=TEAL+(255,),width=max(1,K//2))
        lw=max(2,int(K*0.9)); r=R*0.74; cx,cy=c,c-R*0.14
        d.polygon([(cx-0.78*r,cy+0.10*r),(cx+0.78*r,cy+0.10*r),(cx+0.62*r,cy+0.46*r),(cx-0.62*r,cy+0.46*r)],outline=TEAL+(255,),width=lw)
        d.line([(cx,cy-0.78*r),(cx,cy+0.10*r)],fill=TEAL+(255,),width=lw)
        d.polygon([(cx-0.52*r,cy-0.66*r),(cx+0.52*r,cy-0.66*r),(cx+0.60*r,cy-0.02*r),(cx-0.60*r,cy-0.02*r)],outline=TEAL+(255,),width=lw)
        d.line([(cx,cy-0.66*r),(cx,cy-0.02*r)],fill=TEAL+(255,),width=lw); d.line([(cx-0.56*r,cy-0.34*r),(cx+0.56*r,cy-0.34*r)],fill=TEAL+(255,),width=lw)
        sw=Image.new('RGBA',(n,n),(0,0,0,0)); sd=ImageDraw.Draw(sw)
        for k,y in enumerate((0.62,0.80)): sine(sd,c,c+y*R,1.6*R,0.07*R,TEAL+(255,),lw,ph=k*1.6,n=2.5)
        m=Image.new('L',(n,n),0); ImageDraw.Draw(m).ellipse([c-R*0.80,c-R*0.80,c+R*0.80,c+R*0.80],fill=255); sw.putalpha(Image.composite(sw.getchannel('A'),Image.new('L',(n,n),0),m)); im.alpha_composite(sw)
    return im.resize((size,size),Image.LANCZOS)
def shadow(bg,x,y,size):
    sh=Image.new('RGBA',bg.size,(0,0,0,0)); ImageDraw.Draw(sh).ellipse([x-size/2+2,y-size/2+4,x+size/2+2,y+size/2+4],fill=(60,45,30,70)); return sh
OPT=[('A','A  cog putih di lingkaran maroon (rekomendasi Muse)'),('B','B  jangkar di lingkaran maroon'),('C','C  siluet tinta cog + ombak, tanpa lingkaran'),('D','D  kastil di lingkaran maroon'),('E','E  badge garis satu warna (gaya ref. Pinterest)')]
SIZE=36; pos=(PIN[0]-46,PIN[1]-2)   # left of the VENICE tag, on the lagoon edge
sheet=[]
for k,lab in OPT:
    fr=base.convert('RGBA'); b=badge(k,SIZE); fr.alpha_composite(shadow(fr,*pos,SIZE)); fr.alpha_composite(b,(int(pos[0]-SIZE/2),int(pos[1]-SIZE/2)))
    fr=fr.convert('RGB'); fr.save(os.path.join(OUT,'venice-opsi-%s-1280x720.png'%k))
    crop=fr.crop((420,190,780,350)).resize((720,320),Image.NEAREST if False else Image.LANCZOS); sheet.append((lab,crop,k))
old=Image.open(CARD).convert('RGB'); oc=old.crop((420,190,780,350)).resize((720,320),Image.LANCZOS)
W=720*2+30; Hh=(len(sheet)+2)//2*(320+34)+20
S=Image.new('RGB',(W,Hh),(30,26,22)); dd=ImageDraw.Draw(S)
items=[('SEKARANG (3 kapal coklat)',oc)]+[(l,c) for l,c,_ in sheet]
for i,(l,c) in enumerate(items):
    x=10+(i%2)*(720+10); y=10+(i//2)*(320+34); S.paste(c,(x,y+22)); dd.text((x,y+4),l,fill=(240,230,210))
S.save(os.path.join(OUT,'lembar-opsi-zoom2x.png'))
# size test: each badge at 48/36/28/24 px on the cream card colour and on map beige
T=Image.new('RGB',(5*130,2*60+20),(246,239,222)); td=ImageDraw.Draw(T)
for i,(k,_) in enumerate(OPT):
    for j,sz in enumerate((48,36,28)):
        pass
T=Image.new('RGBA',(5*150,150),(222,205,170,255)); x0=0
for i,(k,_) in enumerate(OPT):
    xx=i*150+12
    for sz in (48,36,28,22):
        T.alpha_composite(badge(k,sz),(xx,50+(48-sz)//2)); xx+=sz+4
T.convert('RGB').save(os.path.join(OUT,'uji-ukuran-48-36-28-22px.png'))
print('ok',OUT)
