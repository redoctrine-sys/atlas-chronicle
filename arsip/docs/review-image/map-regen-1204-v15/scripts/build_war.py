import sys, json, os; sys.path.insert(0,'.')
from info import *; from symbols import *; import views
v=views.war(); print(v.bbox)
# ---- base: same pipeline, war palette; relief deliberately WEAKENED (symbol layer carries the terrain) -> target ~12
cf=os.path.join(HERE,'calib_war.json')
if os.path.exists(cf): CAL=json.load(open(cf))
else:
    g=0.7; dL=1.7; cs=0.97
    for it in range(4):
        img,land,rel,fac=render_base(v,views.SEEDS_TAC,None,gain=g,palette='beige',dL=dL,cs=cs); Lm,Cm=mean_lab(img,land)
        print('cal',it,round(g,3),round(rel,2),round(Lm,1),round(Cm,1),flush=True)
        g*=12.0/rel; dL+=(79-Lm)*0.9; cs*=12.0/Cm
    CAL=dict(gain=g,dL=dL,cs=cs); json.dump(CAL,open(cf,'w'))
img,land,rel,fac=render_base(v,views.SEEDS_TAC,None,gain=CAL['gain'],palette='beige',dL=CAL['dL'],cs=CAL['cs'])
L_,C_=mean_lab(img,land); print('relief',round(rel,2),'L*',round(L_,1),'C*',round(C_,1))
P=lambda lo,la:tuple(float(a) for a in v.proj(lo,la))
gx,gy=P(1.4147,49.2422)
F=lambda t:t*S
# ---- river (DEM valley floor)
river=[]
for seg in seine_line(v):
    x,y=v.proj(seg[:,0],seg[:,1]); river.append(valley_path(v,np.stack([x,y],1)))
R=np.vstack(river)
rmask=Image.new('L',(W,H),0); rd=ImageDraw.Draw(rmask)
for vp in river: rd.line([tuple(p) for p in vp],fill=255,width=int(F(10)))
rmask=np.asarray(rmask)>0
# ---- DEM derivatives for terrain symbols
es=cv2.GaussianBlur(v.elev.astype(np.float32),(0,0),2*S)
gy_,gx_=np.gradient(es,v.mpp); tan=np.hypot(gx_,gy_)
hab=es-ndi.minimum_filter(es,size=int(70*S))
rdist=cv2.distanceTransform((~rmask).astype(np.uint8),cv2.DIST_L2,5)
# floodplain meadow tint (information from DEM: low + flat + near river)
mead=((hab<5)&(tan<0.05)&(rdist<F(55))&land).astype(np.float32); mead=cv2.GaussianBlur(mead,(0,0),F(5))
img=img*(1-0.42*mead[...,None])+np.array([176,192,130],np.float32)*0.42*mead[...,None]
# ---- layout (final px relative to castle)
BLUE2=(40,76,156); RED2=(176,38,42); REDE=(84,16,22); BLUEE=(20,40,96)
def pol(r,adeg): a=math.radians(adeg); return gx+F(r)*math.cos(a), gy+F(r)*math.sin(a), a
blocks=[]   # (cx,cy,len,thick,ang,fill,edge,cols,rows)
for adeg in (-40,-13,13,40):
    x,y,a=pol(122,adeg); blocks.append((x,y,F(66),F(24),a+math.pi/2,RED2,REDE,6,2))
for r,angs in ((222,(-32,0,32)),(290,(-25,0,25))):
    for adeg in angs:
        x,y,a=pol(r,adeg); blocks.append((x,y,F(118),F(38),a+math.pi/2,BLUE2,BLUEE,10,3))
keep=np.zeros((H,W),np.uint8)
def keep_poly(pts): cv2.fillPoly(keep,[np.array(pts,np.int32)],1)
def keep_rect(b,m=0): keep_poly([(b[0]-m,b[1]-m),(b[2]+m,b[1]-m),(b[2]+m,b[3]+m),(b[0]-m,b[3]+m)])
for b in blocks: keep_poly(rot_rect(b[0],b[1],b[2]+F(10),b[3]+F(10),b[4]))
keep_poly([(gx+F(74)*math.cos(t),gy+F(74)*math.sin(t)-F(8)) for t in np.linspace(0,6.283,24)])
cv2.circle(keep,(int(gx+F(152)),int(gy)),int(F(44)),1,-1)
for x0,y0,x1,y1 in ((W-F(26)-F(235),F(26),W-F(26),F(26)+F(100)),(W-F(26)-F(235),H-F(26)-F(80),W-F(26),H-F(26)),(F(26),H-F(26)-F(118),F(26)+F(190),H-F(26)),(F(1000),F(150),F(1100),F(250))):
    keep_rect((x0,y0,x1,y1),F(6))
# arrows
arrow1=bezier((W-F(18),gy+F(175)),(gx+F(520),gy+F(190)),(gx+F(322),gy+F(14)),90)
arrow2=bezier((F(46),F(70)),(F(190),F(330)),(gx-F(58),gy-F(8)),90)
for A in (arrow1,arrow2): cv2.polylines(keep,[A.astype(np.int32)],False,1,int(F(44)))
# labels / banners / tags (planned boxes)
fnt_b=font(F(19),bold=True)
def lbl_box(x,y,t,sz,tr):
    f=font(sz*S,bold=True); lines=t.split('\n'); w_=max(text_w(f,l,tr*S) for l in lines); h_=sz*S*1.12*len(lines); return (x-w_/2,y-h_/2,x+w_/2,y+h_/2)
labels=[('NORMANDY',gx-F(270),gy+F(150),22,12),('FRENCH VEXIN',gx+F(300),gy-F(235),22,8),('ÎLE-DE-FRANCE',gx+F(420),gy+F(215),17,3)]
for t,x,y,sz,tr in labels: keep_rect(lbl_box(x,y,t,sz,tr),F(4))
cx_banner=(gx-F(20),gy-F(160)); tw=text_w(fnt_b,'Château Gaillard'); keep_rect((cx_banner[0]-tw/2-F(40),cx_banner[1]-F(16),cx_banner[0]+tw/2+F(40),cx_banner[1]+F(16)),F(4))
keep_rect((gx-F(128),gy-F(130),gx+F(48),gy-F(86)),F(2)); keep_rect((gx+F(222),gy-F(214),gx+F(344),gy-F(170)),F(2))
keep=cv2.dilate(keep,np.ones((int(F(4)),int(F(4))),np.uint8))>0
keep|=rmask
# ---- draw
L=to_rgba(img); ter=Image.new('RGBA',(W,H),(0,0,0,0)); td=ImageDraw.Draw(ter); rng=np.random.default_rng(11)
# river ribbon + rippled edges
for vp in river:
    river_ribbon(td,vp,F(8))
    t_=np.gradient(vp,axis=0); t_/=np.hypot(t_[:,0],t_[:,1])[:,None]+1e-9; nr=np.stack([-t_[:,1],t_[:,0]],1)
    seg=np.hypot(*np.diff(vp,axis=0).T); cum=np.r_[0,np.cumsum(seg)]
    for off in (F(10),F(15),-F(10),-F(15)):
        wv=off+np.sign(off)*F(1.6)*np.sin(cum/F(7)*1.0)
        pts=vp+nr*wv[:,None]; td.line([tuple(p) for p in pts],fill=(96,120,132,150 if abs(off)<F(12) else 90),width=max(1,S),joint='curve')
    for i in range(0,len(vp),int(F(11))//3+1):
        for sgn in (1,-1):
            p=vp[i]+nr[i]*sgn*F(12); q=vp[i]+nr[i]*sgn*F(17); td.line([tuple(p),tuple(q)],fill=(104,84,60,120),width=max(1,S))
    for i in range(0,len(vp),int(F(16))//3+1):
        p=vp[i]; td.line([(p[0]-F(4),p[1]),(p[0]+F(4),p[1])],fill=(226,238,242,200),width=max(1,S))
# hachure hills (down-slope strokes, steeper = longer)
step=int(F(9))
for y in range(step,H-step,step):
    for x in range(step,W-step,step):
        xx=int(x+rng.uniform(-step/2,step/2)); yy=int(y+rng.uniform(-step/2,step/2))
        if not(0<=xx<W and 0<=yy<H) or not land[yy,xx] or keep[yy,xx]: continue
        t=tan[yy,xx]
        if t>0.10 and hab[yy,xx]>10 and rng.random()<0.75:
            gxx,gyy=-gx_[yy,xx],-gy_[yy,xx]; n=math.hypot(gxx,gyy)+1e-9
            hachure(td,xx,yy,gxx/n,gyy/n,F(4+11*min(t/0.45,1)),S)
# open-field stipple + meadow tufts
for _ in range(9000):
    xx,yy=int(rng.integers(0,W)),int(rng.integers(0,H))
    if land[yy,xx] and not keep[yy,xx] and tan[yy,xx]<0.05 and mead[yy,xx]<0.2: td.ellipse([xx,yy,xx+S,yy+S],fill=(120,104,80,90))
for _ in range(700):
    xx,yy=int(rng.integers(0,W)),int(rng.integers(0,H))
    if mead[yy,xx]>0.5 and not keep[yy,xx]: tuft(td,xx,yy,S)
# rocks on the steepest (chalk-cliff) cells
cl=np.argwhere((tan>0.45)&(hab>18)&land&~keep&(rdist<F(120)))
for i in rng.choice(len(cl),min(len(cl),90),replace=False) if len(cl) else []:
    yy,xx=cl[i]; rock_cluster(td,xx,yy,rng,S)
# tree clusters: valley sides + illustrative woodland patches (heuristic, NOT land-cover data)
wood=noise(F(60)/2*2,23); wood=cv2.GaussianBlur(wood,(0,0),F(20)); wood=(wood-wood.mean())/(wood.std()+1e-6)
tstep=int(F(24)); trees=[]
for y in range(tstep,H-tstep,tstep):
    for x in range(tstep,W-tstep,tstep):
        xx=int(x+rng.uniform(-tstep/2,tstep/2)); yy=int(y+rng.uniform(-tstep/2,tstep/2))
        if not land[yy,xx] or keep[yy,xx] or rdist[yy,xx]<F(14): continue
        t=tan[yy,xx]; ok=(0.08<t<0.6 and hab[yy,xx]>6 and rng.random()<0.55) or (wood[yy,xx]>1.15 and t<0.25 and rng.random()<0.7)
        if ok: trees.append((yy,xx))
for yy,xx in sorted(trees): tree_cluster(td,xx,yy,rng,S)
print('trees',len(trees),'rocks',min(len(cl),90))
# road (schematic Paris corridor) + Normandy/Vexin border
nm=normandy_geom()
road=chaikin(np.array([[gx+F(260),gy+F(40)],[gx+F(380),gy+F(95)],[gx+F(520),gy+F(150)],[W+10,gy+F(190)]]),3)
td.line([tuple(p) for p in road],fill=(150,112,70,255),width=3*S); td.line([tuple(p) for p in road],fill=(228,206,156,255),width=S)
bd=nm.boundary.intersection(box(*v.bbox))
for ls in (bd.geoms if hasattr(bd,'geoms') else [bd]):
    c=np.array(ls.coords)
    if len(c)<2: continue
    x,y=v.proj(c[:,0],c[:,1]); dashed(td,chaikin(np.stack([x,y],1),2),12*S,9*S,(128,38,48,210),2*S)
ter=shadow_pass(ter,blur=2,off=(2,2),alpha=40); L.alpha_composite(ter)
# ---- foreground: landmarks, formations, arrows, labels, UI
lay=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
# Les Andelys: houses + church on the castle-side bank
ci=int(np.argmin(np.hypot(R[:,0]-(gx-F(30)),R[:,1]-(gy+F(55)))))
fx,fy=R[min(ci+int(F(14)/3),len(R)-1)]
nrm=np.array([gx-fx,gy-fy]); nrm/=np.hypot(*nrm)+1e-9
for k in range(12):
    px=fx+nrm[0]*F(20)+rng.uniform(-F(26),F(26)); py=fy+nrm[1]*F(20)+rng.uniform(-F(14),F(18))
    if rmask[int(py),int(px)]: continue
    house(d,px,py,F(12),S)
church(d,fx+nrm[0]*F(34)-F(20),fy+nrm[1]*F(34)+F(8),F(12),S)
bx,by=R[ci]
d.rectangle([bx-F(30),by-F(3),bx+F(30),by+F(3)],fill=(150,112,70,255),outline=INK+(255,))
tower_icon(d,bx,by,F(10),RED2)
castle_icon(d,gx,gy,F(30),MAROON,big=True)   # same round castle logo as the previous war map
for b in blocks: draw_block(d,b[0],b[1],b[2],b[3],b[4],b[5],b[6],b[7],b[8],S)
# siege line + contact
ang=np.radians(np.linspace(-50,50,60)); dashed(d,np.stack([gx+F(176)*np.cos(ang),gy+F(176)*np.sin(ang)],1),12*S,7*S,BLUEE+(255,),3*S)
xcontact(d,gx+F(152),gy,F(34))
th=np.linspace(0,6.283,90); dashed(d,np.stack([gx+F(98)*np.cos(th),gy+F(98)*np.sin(th)],1),10*S,6*S,REDE+(255,),2*S)
def itxt(x,y,t,sz=17,col=(70,60,50)):
    d.text((x,y),t,font=font(sz*S,italic=True),fill=col,anchor='mm',stroke_width=S,stroke_fill=PAPERC+(210,))
itxt(gx+F(176),gy-F(80),'siege lines',17,BLUEE)
itxt(bx-F(46),by+F(32),'bridge + island fort',16)
j=int(np.argmin(np.hypot(R[:,0]-W*0.30,R[:,1]-H*0.88))); itxt(R[j,0]-F(54),R[j,1]+F(14),'Seine',22)
itxt(gx+F(470),gy+F(176),'Road from Paris',16)
for t,x,y,sz,tr in labels: draw_label(d,x,y,t,sz,tr)
banner(d,cx_banner[0],cx_banner[1],'Château Gaillard',fnt_b,pad=18)
banner(d,fx-F(70),fy+F(72),'Les Andelys',font(F(16),bold=True))
shield(d,gx-F(100),gy-F(108),F(32),F(40),RED2,'lions'); tag(d,gx-F(80),gy-F(108),'Roger de Lacy',font(F(17),bold=True))
shield(d,gx+F(228),gy-F(192),F(32),F(40),BLUE2,'lis'); tag(d,gx+F(248),gy-F(192),'Philip',font(F(17),bold=True))
# thick curved movement arrows with unit + date labels (journeys only)
lay2=Image.new('RGBA',(W,H),(0,0,0,0))
fat_arrow(lay2,arrow1,F(8),F(22),F(46),BLUE2,BLUEE); fat_arrow(lay2,arrow2,F(8),F(20),F(42),RED2,REDE); lay.alpha_composite(lay2)
def arrow_label(A,frac,txt,col,side=1):
    i=int(len(A)*frac); tg=A[i+3]-A[i-3]; ang=math.degrees(math.atan2(tg[1],tg[0]))
    if ang>90 or ang<-90: ang=ang+180 if ang<0 else ang-180
    fl=font(F(18),bold=True); tw=int(text_w(fl,txt))+F(16); im=Image.new('RGBA',(tw,F(32)),(0,0,0,0)); dd=ImageDraw.Draw(im)
    dd.text((tw/2,F(16)),txt,font=fl,fill=col,anchor='mm',stroke_width=2*S,stroke_fill=PAPERC+(240,))
    im=im.rotate(-ang,expand=True,resample=Image.BICUBIC); nn=np.array([-tg[1],tg[0]]); nn/=np.hypot(*nn)+1e-9
    p=A[i]+nn*side*F(58); lay.alpha_composite(im,(int(p[0]-im.width/2),int(p[1]-im.height/2)))
arrow_label(arrow1,0.45,"Philip II's army · 1203",BLUEE,side=1)
arrow_label(arrow2,0.5,'Relief attempt · Sep 1203',REDE,side=1)
double_frame(d,10*S)
lay=shadow_pass(lay,blur=3,off=(3,4),alpha=70); L.alpha_composite(lay); dd=ImageDraw.Draw(L)
# date card, compact legend, compass, scale
Wc=230; x0,y0=W-Wc-26*S,26*S
dd.rectangle([x0,y0,x0+Wc,y0+100],fill=PAPERC,outline=(60,46,34),width=3); dd.rectangle([x0+6,y0+6,x0+Wc-6,y0+94],outline=(150,130,100),width=1)
dd.text((x0+Wc/2,y0+40),'Mar 1204',font=font(44,bold=True),fill=INK,anchor='mm'); dd.text((x0+Wc/2,y0+74),'England–France',font=font(24),fill=INK,anchor='mm'); dd.rectangle([x0+18,y0+83,x0+Wc-18,y0+88],fill=BLUE2)
lx,ly,lw,lh=F(26),H-F(26),F(190),F(118)
dd.rectangle([lx,ly-lh,lx+lw,ly],fill=PAPERC,outline=(60,46,34),width=3); dd.rectangle([lx+5,ly-lh+5,lx+lw-5,ly-5],outline=(150,130,100),width=1)
rows=[('French host · 6 blocks',BLUE2,BLUEE,'b'),('Garrison · 4 blocks',RED2,REDE,'b'),('Movement',BLUE2,BLUEE,'a')]
for i,(t,c1,c2,k) in enumerate(rows):
    yy=ly-lh+F(24)+i*F(34)
    if k=='b': dd.rectangle([lx+F(10),yy-F(8),lx+F(40),yy+F(8)],fill=c1,outline=c2,width=2)
    else: dd.polygon([(lx+F(10),yy-F(3)),(lx+F(30),yy-F(3)),(lx+F(30),yy-F(9)),(lx+F(42),yy),(lx+F(30),yy+F(9)),(lx+F(30),yy+F(3)),(lx+F(10),yy+F(3))],fill=c1,outline=c2)
    dd.text((lx+F(50),yy),t,font=font(F(13.5)),fill=INK,anchor='lm')
scale_bar(dd,W-26*S,H-26*S,v,10,['0','5','10 km'])
compass(dd,F(1052),F(200),F(32))
res=np.asarray(L.convert('RGB'),np.float32)
compose(res,'The siege of Château Gaillard.',name='war_1204.jpg')
json.dump(dict(relief=round(rel,2),L=round(L_,1),C=round(C_,1)),open(os.path.join(OUT,'war_metrics.json'),'w'))
