import sys, json, os; sys.path.insert(0,'.')
from info import *; from symbols import *; from sym16 import faded_arrow, with_opacity, tree_group, hill_ink, mountain_cluster, Placer; import views
SEA2=(241,236,225)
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
RB=dict(gain=CAL['gain'],palette='beige',dL=CAL['dL'],cs=CAL['cs'],tint=0.4,sea=SEA2)
img,land,rel,fac=render_base(v,views.SEEDS_TAC,None,**RB)   # pass 1: land mask for symbol placement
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
def apply_mead(im): return im*(1-0.42*mead[...,None])+np.array([176,192,130],np.float32)*0.42*mead[...,None]
# ---- Les Andelys / bridge / label anchors (computed early so symbols avoid them)
ci=int(np.argmin(np.hypot(R[:,0]-(gx-F(30)),R[:,1]-(gy+F(55)))))
fx,fy=R[min(ci+int(F(14)/3),len(R)-1)]
nrm=np.array([gx-fx,gy-fy]); nrm/=np.hypot(*nrm)+1e-9
bx,by=R[ci]
jj=int(np.argmin(np.hypot(R[:,0]-W*0.30,R[:,1]-H*0.88)))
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
HQ=(gx+F(338),gy-F(78))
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
for cx_,cy_,w_,h_ in ((gx+F(120),gy-F(150),F(104),F(24)),(bx-F(46),by+F(32),F(170),F(24)),(R[jj,0]-F(54),R[jj,1]+F(14),F(78),F(32)),(gx+F(470),gy+F(176),F(140),F(24)),
                      (fx+nrm[0]*F(24),fy+nrm[1]*F(24),F(110),F(70)),(fx-F(70),fy+F(72),F(120),F(32)),(HQ[0],HQ[1],F(40),F(50)),(bx,by,F(64),F(30))):
    keep_rect((cx_-w_/2,cy_-h_/2,cx_+w_/2,cy_+h_/2),F(3))
keep0=keep.copy()>0
keep=cv2.dilate(keep,np.ones((int(F(4)),int(F(4))),np.uint8))>0
keep_h=cv2.dilate(keep.astype(np.uint8),np.ones((int(F(32)),int(F(32))),np.uint8))>0     # hachure/tufts footprint
keep_t=cv2.dilate(keep.astype(np.uint8),np.ones((int(F(30)),int(F(30))),np.uint8))>0     # trees/rocks footprint
keep|=rmask; keep_h|=rmask; keep_t|=rmask
# ---- draw
ter=Image.new('RGBA',(W,H),(0,0,0,0)); td=ImageDraw.Draw(ter); sym=Image.new('RGBA',(W,H),(0,0,0,0)); sd=ImageDraw.Draw(sym); rng=np.random.default_rng(11)
n_h=n_tuft=n_stip=0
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
# v17: faint ink hills + mountain clusters placed FIRST (DEM high ground / chalk cliffs); other symbols then avoid them
keep_m=cv2.dilate(keep.astype(np.uint8),np.ones((int(F(34)),int(F(34))),np.uint8))>0
PLH=Placer((keep_m|rmask).astype(np.uint8),seed=17); hmL=Image.new('RGBA',(W,H),(0,0,0,0)); hd=ImageDraw.Draw(hmL); rng_h=np.random.default_rng(17)
n_mtn=PLH.scatter('mountain',land&(tan>0.18)&(hab>10),lambda x,y:F(95),F(14),lambda x,y,r:mountain_cluster(hd,x,y,float(rng_h.uniform(4.5,6.5))*S,rng_h),n_try=60000)
n_hill=PLH.scatter('hill',land&(hab>6)&(tan>0.05)&(tan<=0.18),lambda x,y:F(62),F(9),lambda x,y,r:hill_ink(hd,x,y,float(r.uniform(5,7))*S,r),n_try=80000)
print('war mountain',n_mtn,'hill',n_hill)
hm_occ=cv2.dilate((np.asarray(hmL.getchannel("A"))>0).astype(np.uint8),np.ones((int(F(16)),int(F(16))),np.uint8))>0
keep_h|=hm_occ; keep_t|=hm_occ
# hachure hills (down-slope strokes, steeper = longer)
step=int(F(9))
for y in range(step,H-step,step):
    for x in range(step,W-step,step):
        xx=int(x+rng.uniform(-step/2,step/2)); yy=int(y+rng.uniform(-step/2,step/2))
        if not(0<=xx<W and 0<=yy<H) or not land[yy,xx] or keep_h[yy,xx]: continue
        t=tan[yy,xx]
        if t>0.10 and hab[yy,xx]>10 and rng.random()<0.75:
            gxx,gyy=-gx_[yy,xx],-gy_[yy,xx]; n=math.hypot(gxx,gyy)+1e-9
            hachure(sd,xx,yy,gxx/n,gyy/n,F(4+11*min(t/0.45,1)),S); n_h+=1
# open-field stipple + meadow tufts
for _ in range(9000):
    xx,yy=int(rng.integers(0,W)),int(rng.integers(0,H))
    if land[yy,xx] and not keep_h[yy,xx] and tan[yy,xx]<0.05 and mead[yy,xx]<0.2: sd.ellipse([xx,yy,xx+S,yy+S],fill=(120,104,80,90)); n_stip+=1
for _ in range(700):
    xx,yy=int(rng.integers(0,W)),int(rng.integers(0,H))
    if mead[yy,xx]>0.5 and not keep_h[yy,xx]: tuft(sd,xx,yy,S); n_tuft+=1
# rocks on the steepest (chalk-cliff) cells
cl=np.argwhere((tan>0.45)&(hab>18)&land&~keep_t&(rdist<F(120)))
for i in []:   # v17: rock piles removed
    yy,xx=cl[i]; rock_cluster(sd,xx,yy,rng,S)
# tree clusters: valley sides + illustrative woodland patches (heuristic, NOT land-cover data)
wood=noise(F(60)/2*2,23); wood=cv2.GaussianBlur(wood,(0,0),F(20)); wood=(wood-wood.mean())/(wood.std()+1e-6)
tstep=int(F(24)); trees=[]
for y in range(tstep,H-tstep,tstep):
    for x in range(tstep,W-tstep,tstep):
        xx=int(x+rng.uniform(-tstep/2,tstep/2)); yy=int(y+rng.uniform(-tstep/2,tstep/2))
        if not land[yy,xx] or keep_t[yy,xx] or rdist[yy,xx]<F(14): continue
        t=tan[yy,xx]; ok=(0.08<t<0.6 and hab[yy,xx]>6 and rng.random()<0.55) or (wood[yy,xx]>1.15 and t<0.25 and rng.random()<0.7)
        if ok: trees.append((yy,xx))
for yy,xx in sorted(trees): tree_group(sd,xx,yy,rng,S,r=float(rng.uniform(4.0,6.0)))
print('trees',len(trees))
# road (schematic Paris corridor) + Normandy/Vexin border
nm=normandy_geom()
road=chaikin(np.array([[gx+F(260),gy+F(40)],[gx+F(380),gy+F(95)],[gx+F(520),gy+F(150)],[W+10,gy+F(190)]]),3)
td.line([tuple(p) for p in road],fill=(150,112,70,255),width=3*S); td.line([tuple(p) for p in road],fill=(228,206,156,255),width=S)
bd=nm.boundary.intersection(box(*v.bbox))
for ls in (bd.geoms if hasattr(bd,'geoms') else [bd]):
    c=np.array(ls.coords)
    if len(c)<2: continue
    x,y=v.proj(c[:,0],c[:,1]); dashed(td,chaikin(np.stack([x,y],1),2),12*S,9*S,(128,38,48,210),2*S)
# pass 2: hillshade switched OFF under the icon footprints, then base re-rendered
sa=(np.asarray(sym.getchannel('A'))>0).astype(np.uint8)
flat=cv2.GaussianBlur(cv2.dilate(sa,np.ones((int(F(5)),int(F(5))),np.uint8)).astype(np.float32),(0,0),F(3)); flat=np.clip(flat*1.25,0,1)
img,land,rel,fac=render_base(v,views.SEEDS_TAC,None,flat=flat,**RB); img=apply_mead(img)
L_,C_=mean_lab(img,land); print('relief',round(rel,2),'L*',round(L_,1),'C*',round(C_,1))
L=to_rgba(img)
sym.alpha_composite(with_opacity(hmL,0.5)); ter.alpha_composite(sym)
ter=shadow_pass(ter,blur=2,off=(2,2),alpha=40); L.alpha_composite(ter)
# ---- foreground: landmarks, formations, arrows, labels, UI
lay=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
# Les Andelys: houses + church on the castle-side bank
rngh=np.random.default_rng(5)
for k in range(12):
    px=fx+nrm[0]*F(20)+rngh.uniform(-F(26),F(26)); py=fy+nrm[1]*F(20)+rngh.uniform(-F(14),F(18))
    if rmask[int(py),int(px)] or math.hypot(px-gx,py-gy)<F(62): continue    # nothing peeks out from under the castle logo
    house(d,px,py,F(12),S)
chx,chy=fx+nrm[0]*F(34)-F(20),fy+nrm[1]*F(34)+F(8)
if math.hypot(chx-gx,chy-gy)>=F(62): church(d,chx,chy,F(12),S)
d.rectangle([bx-F(30),by-F(3),bx+F(30),by+F(3)],fill=(150,112,70,255),outline=INK+(255,))
tower_icon(d,bx,by,F(10),RED2)
castle_icon(d,gx,gy,F(30),MAROON,big=True)   # same round castle logo as the previous war map
# siege line + contact
ang=np.radians(np.linspace(-50,50,60)); dashed(d,np.stack([gx+F(176)*np.cos(ang),gy+F(176)*np.sin(ang)],1),12*S,7*S,BLUEE+(255,),3*S)
th=np.linspace(0,6.283,90); dashed(d,np.stack([gx+F(98)*np.cos(th),gy+F(98)*np.sin(th)],1),10*S,6*S,REDE+(255,),2*S)
def itxt(x,y,t,sz=17,col=(70,60,50)):
    d.text((x,y),t,font=font(sz*S,italic=True),fill=col,anchor='mm',stroke_width=S,stroke_fill=PAPERC+(210,))
itxt(gx+F(120),gy-F(150),'siege lines',17,BLUEE)
itxt(bx-F(46),by+F(32),'bridge + island fort',16)
itxt(R[jj,0]-F(54),R[jj,1]+F(14),'Seine',22)
itxt(gx+F(470),gy+F(176),'Road from Paris',16)
for t,x,y,sz,tr in labels: draw_label(d,x,y,t,sz,tr)
banner(d,cx_banner[0],cx_banner[1],'Château Gaillard',fnt_b,pad=18)
banner(d,fx-F(70),fy+F(72),'Les Andelys',font(F(16),bold=True))
shield(d,gx-F(100),gy-F(108),F(32),F(40),RED2,'lions'); tag(d,gx-F(80),gy-F(108),'Roger de Lacy',font(F(17),bold=True))
shield(d,gx+F(228),gy-F(192),F(32),F(40),BLUE2,'lis'); tag(d,gx+F(248),gy-F(192),'Philip',font(F(17),bold=True))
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
compose(res,'The siege of Château Gaillard.',name='war_static_base.png')          # STATIC BASE LAYER (rendered once)
static=np.asarray(Image.open(os.path.join(OUT,'war_static_base.png')).convert('RGB'),np.float32)

# =============================== dynamic objects (each platoon / arrow / X / flag is its own object) ===============================
FPS,DUR=30,6.0
BEATS=[('arrow_grow',0.0,1.0),('approach',1.0,3.0),('meet',3.0,3.8),('break',3.8,5.4),('hold',5.4,6.0)]
T_X0,T_X1=3.0,3.4; T_FADE0,T_FADE1=3.4,3.9; T_BRK0,T_BRK1=3.8,5.4
ease=lambda x:(lambda q:q*q*(3-2*q))(min(max(x,0.0),1.0))
CX,CY=gx+F(152),gy                         # contact point
red=[b for b in blocks if b[5]==RED2]; blue=[b for b in blocks if b[5]==BLUE2]
def grid(b):
    cols,rows=b[7],b[8]; cw,ch=b[2]/cols,b[3]/rows; gap=3.2*S; out=[]
    for i in range(cols):
        for j in range(rows): out.append((-b[2]/2+cw*(i+.5),-b[3]/2+ch*(j+.5)))
    return out,cw-gap,ch-gap
def cum_len(P): return np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
def sample(P,u):
    c=cum_len(P); d_=u*c[-1]; return np.array([np.interp(d_,c,P[:,0]),np.interp(d_,c,P[:,1])])
# --- blue platoon paths: along arrow1 (column), then fan out to the static slot; angle follows the tangent
A1=arrow1.copy(); tA=np.gradient(A1,axis=0); tA/=np.hypot(tA[:,0],tA[:,1])[:,None]+1e-9; nA=np.stack([-tA[:,1],tA[:,0]],1)
platoons=[]
for k,b in enumerate(blue):
    f0=0.03+0.075*k; i0=int(len(A1)*f0); i1=int(len(A1)*0.80)
    off=(k-2.5)*F(20)
    body=A1[i0:i1]+nA[i0:i1]*off*np.linspace(1,0.15,i1-i0)[:,None]
    tail=np.array([ (1-u)**2*body[-1]+2*(1-u)*u*(0.5*(body[-1]+np.array([b[0],b[1]]))+np.array([0,0]))+u*u*np.array([b[0],b[1]]) for u in np.linspace(0,1,40)])
    P=np.vstack([body,tail[1:]]); Pd=chaikin(P,2)
    platoons.append(dict(id=f'blue_{k+1}',side='blue',blk=b,path=Pd,t0=1.0+0.07*k,t1=3.0))
for k,b in enumerate(red):
    platoons.append(dict(id=f'red_{k+1}',side='red',blk=b,path=np.array([[b[0],b[1]],[b[0],b[1]]],float),t0=0,t1=0))
def tangent_ang(P,u):
    c=cum_len(P); d_=u*c[-1]; e=1.0*F(1); p0=sample(P,max(u-e/c[-1],0)); p1=sample(P,min(u+e/c[-1],1)); return math.atan2(p1[1]-p0[1],p1[0]-p0[0])
def pose(pl,t):
    b=pl['blk']
    if pl['side']=='red': return b[0],b[1],b[4]
    u=ease((t-pl['t0'])/(pl['t1']-pl['t0'])); x,y=sample(pl['path'],u)
    ang=tangent_ang(pl['path'],min(max(u,0.0),0.999))+math.pi/2
    w=ease((u-0.80)/0.2)            # settle into the static front orientation
    dA=((b[4]-ang+math.pi/2)%math.pi)-math.pi/2
    return x,y,ang+dA*w
rng_s=np.random.default_rng(1204)
scat={}
for pl in platoons:
    if pl['side']!='red': continue
    sq,_,_=grid(pl['blk']); b=pl['blk']; dv=np.array([b[0]-CX,b[1]-CY]); dv/=np.hypot(*dv)+1e-9
    scat[pl['id']]=[(dv*F(rng_s.uniform(34,96))+rng_s.normal(0,F(16),2),float(rng_s.uniform(-1.2,1.2))) for _ in sq]
def poly_sq(x,y,w,h,ang):
    c,sn=math.cos(ang),math.sin(ang); pts=[(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]; return [(x+px*c-py*sn,y+px*sn+py*c) for px,py in pts]
def draw_platoon(dr,pl,t,brk=0.0):
    x,y,ang=pose(pl,t); sq,w_,h_=grid(pl['blk']); c,sn=math.cos(ang),math.sin(ang); fill,edge=pl['blk'][5],pl['blk'][6]
    for i,(u,vv) in enumerate(sq):
        px,py=x+u*c-vv*sn,y+u*sn+vv*c; rot=ang; al=255
        if pl['side']=='red' and brk>0:
            (o,r_)=scat[pl['id']][i]; px+=o[0]*brk; py+=o[1]*brk; rot=ang+r_*brk; al=int(255*(1-0.45*brk))
        dr.polygon(poly_sq(px,py,w_,h_,rot),fill=fill+(al,),outline=edge+(al,))
def pennant(dr,x,y,sz,col,edge):
    dr.line([(x,y),(x,y-sz*2.2)],fill=edge+(255,),width=max(2,int(sz/6)))
    dr.polygon([(x,y-sz*2.2),(x+sz*1.5,y-sz*1.8),(x,y-sz*1.35)],fill=col+(255,),outline=edge+(255,))
    dr.ellipse([x-sz*.22,y-sz*.22,x+sz*.22,y+sz*.22],fill=edge+(255,))
def arrow_label_img(A,frac,txt,col):
    i=int(len(A)*frac); tg=A[i+3]-A[i-3]; ang=math.degrees(math.atan2(tg[1],tg[0]))
    if ang>90 or ang<-90: ang=ang+180 if ang<0 else ang-180
    fl=font(F(18),bold=True); tw=int(text_w(fl,txt))+F(16); im=Image.new('RGBA',(tw,F(32)),(0,0,0,0)); dd_=ImageDraw.Draw(im)
    dd_.text((tw/2,F(16)),txt,font=fl,fill=col,anchor='mm',stroke_width=2*S,stroke_fill=PAPERC+(240,))
    im=im.rotate(-ang,expand=True,resample=Image.BICUBIC); nn=np.array([-tg[1],tg[0]]); nn/=np.hypot(*nn)+1e-9
    p=A[i]+nn*F(58); return im,(int(p[0]-im.width/2),int(p[1]-im.height/2))
LAB1=arrow_label_img(arrow1,0.45,"Philip II's army · 1203",BLUEE); LAB2=arrow_label_img(arrow2,0.5,'Relief attempt · Sep 1203',REDE)
def dyn_layer(t,still=False):
    lay=Image.new('RGBA',(W,H),(0,0,0,0)); dr=ImageDraw.Draw(lay)
    brk=0.0 if still else ease((t-T_BRK0)/(T_BRK1-T_BRK0))
    for pl in platoons:
        if pl['side']=='red': draw_platoon(dr,pl,t,brk)
    for pl in platoons:
        if pl['side']=='blue': draw_platoon(dr,pl,3.0 if still else t,0)
    if t>=T_X0 or still:
        k=1.0 if still else ease((t-T_X0)/(T_X1-T_X0)); xcontact(dr,CX,CY,F(34)*max(k,0.05))
    if t>=T_X0-1.0 or still: pennant(dr,HQ[0],HQ[1],F(11),BLUE2,BLUEE)
    # arrows (grow first, fade out when the X appears)
    al=Image.new('RGBA',(W,H),(0,0,0,0)); p1=1.0 if still else ease(t/1.0); p2=1.0 if still else ease((t-0.2)/1.0)
    if p1>0.02: faded_arrow(al,arrow1,F(8),F(22),F(46),BLUE2,BLUEE,S_=S,fade=0.45,progress=min(p1,1.0))
    if p2>0.02: faded_arrow(al,arrow2,F(8),F(20),F(42),RED2,REDE,S_=S,fade=0.45,progress=min(p2,1.0))
    if p1>=0.999: al.alpha_composite(LAB1[0],LAB1[1])
    if p2>=0.999: al.alpha_composite(LAB2[0],LAB2[1])
    fa=1.0 if still else 1-ease((t-T_FADE0)/(T_FADE1-T_FADE0))
    if fa<1: al.putalpha(al.getchannel('A').point(lambda q:int(q*fa)))
    lay.alpha_composite(al)
    return lay
def to_frame(lay,base=static):
    arr=np.asarray(lay,np.float32); a=arr[...,3:]/255.0; pm=arr[...,:3]*a
    pm=cv2.resize(pm,(MW,MH),interpolation=cv2.INTER_AREA); a2=cv2.resize(a[...,0],(MW,MH),interpolation=cv2.INTER_AREA)[...,None]
    out=base.copy(); reg=out[:MH,:MW]; out[:MH,:MW]=reg*(1-a2)+pm   # pm already premultiplied
    return np.clip(out,0,255).astype(np.uint8)
# still image for review (arrows full, platoons in position, contact X, garrison intact)
Image.fromarray(to_frame(dyn_layer(3.2,still=True))).save(os.path.join(OUT,'war_1204.jpg'),quality=95,subsampling=0)

# ---- animation frames + key frames + MP4
import subprocess, shutil, hashlib
fd=os.path.join(OUT,'war_frames'); shutil.rmtree(fd,ignore_errors=True); os.makedirs(fd)
KEYS={'war_keyframe_1_arrow.png':0.95,'war_keyframe_2_contact.png':3.45,'war_keyframe_3_break.png':5.4}
nF=int(FPS*DUR)
for n in range(nF if not os.environ.get('QUICK') else 0):
    t=n/FPS; fr=to_frame(dyn_layer(t)); Image.fromarray(fr).save(os.path.join(fd,f'f{n:04d}.png'))
for nm_,t in KEYS.items(): Image.fromarray(to_frame(dyn_layer(t))).save(os.path.join(OUT,nm_))
def enc(out):
    subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate',str(FPS),'-i',os.path.join(fd,'f%04d.png'),'-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-threads','1','-bitexact','-flags:v','+bitexact','-fflags','+bitexact','-map_metadata','-1',out],check=True)
    return hashlib.md5(open(out,'rb').read()).hexdigest()
h1=enc(os.path.join(OUT,'war_test_6s.mp4')); h2=enc(os.path.join(OUT,'war_test_6s_b.mp4')); os.remove(os.path.join(OUT,'war_test_6s_b.mp4'))
print('mp4 md5',h1,'deterministic' if h1==h2 else 'MISMATCH')

# ---- per-platoon + arrow JSON export (frame coords = map px 1120x622 = working px / S)
q=lambda P:[[round(float(a)/S,2),round(float(b)/S,2)] for a,b in P]
def plat_json(pl):
    b=pl['blk']; sq,w_,h_=grid(b)
    if pl['side']=='red':
        pts=[(b[0],b[1])]; angs=[b[4]]; tt=[0.0]
        beat_list=[dict(name='hold',start=0.0,end=T_BRK0),dict(name='break',start=T_BRK0,end=T_BRK1,scatter_seed=1204,scatter=[dict(dx=round(float(o[0])/S,2),dy=round(float(o[1])/S,2),rot=round(r_,3)) for o,r_ in scat[pl['id']]])]
    else:
        us=np.linspace(0,1,48); pts=[sample(pl['path'],u) for u in us]; angs=[]
        for u in us:
            x,y,a=pose(pl,pl['t0']+u*(pl['t1']-pl['t0'])+1e-6); angs.append(a)
        tt=[pl['t0']+u*(pl['t1']-pl['t0']) for u in us]
        beat_list=[dict(name='approach',start=pl['t0'],end=pl['t1']),dict(name='meet',start=3.0,end=3.8)]
    return dict(id=pl['id'],side=pl['side'],anchor='center of grid',grid=dict(cols=b[7],rows=b[8],cell_w=round(w_/S,2),cell_h=round(h_/S,2),gap=round(3.2,2),layout='grid of separate small squares, long axis = front'),
        facing_note='angle_deg = long axis of the front; platoon moves perpendicular to it',
        path=[dict(x=round(float(p[0])/S,2),y=round(float(p[1])/S,2),angle_deg=round(math.degrees(a),2),t=round(float(t_),3)) for p,a,t_ in zip(pts,angs,tt)],beats=beat_list)
exp=dict(version='v16',fps=FPS,duration_s=DUR,units='map px (1120x622 frame region)',beats=[dict(name=n,start=a,end=b_) for n,a,b_ in BEATS],
    static_base='war_static_base.png',
    platoons=[plat_json(p) for p in platoons],
    arrows=[dict(id='arrow_philip_1203',label="Philip II's army · 1203",path=q(arrow1),progress=dict(t0=0.0,t1=1.0,curve='smoothstep 0->1'),fade=dict(t0=T_FADE0,t1=T_FADE1)),
            dict(id='arrow_relief_sep1203',label='Relief attempt · Sep 1203',path=q(arrow2),progress=dict(t0=0.2,t1=1.2,curve='smoothstep 0->1'),fade=dict(t0=T_FADE0,t1=T_FADE1))],
    contact_x=dict(x=round(CX/S,2),y=round(CY/S,2),t0=T_X0,t1=T_X1,note='red X, scale-in'),
    hq_flag=dict(x=round(HQ[0]/S,2),y=round(HQ[1]/S,2),t_visible=T_X0-1.0),
    scout_path='omitted: no sourced scout movement (not invented)',
    sourcing='positions/paths schematic; block counts follow the 3-8 rule, not sourced troop numbers')
json.dump(exp,open(os.path.join(OUT,'war_animation.json'),'w'),indent=1)

# ---- gates: label overlap / river crossing / paths vs labels
lab_mask=keep0.copy()
for b in blocks: cv2.fillPoly(lab_mask.view(np.uint8),[np.array(rot_rect(b[0],b[1],b[2],b[3],b[4]),np.int32)],1)
sym_a=np.asarray(sym.getchannel('A'))>0
sym_overlap_px=int((sym_a&lab_mask).sum()); print('overlap px at',np.argwhere(sym_a&lab_mask)[:5].tolist())
cross=0; onlab=0
lm=keep0.copy()
for b in blocks: lm[:]=lm  # label/UI mask excludes platoons themselves
for pl in platoons:
    if pl['side']!='blue': continue
    Pd=pl['path']; dense=np.vstack([np.linspace(Pd[i],Pd[i+1],max(int(np.hypot(*(Pd[i+1]-Pd[i]))),1),endpoint=False) for i in range(len(Pd)-1)])
    cross+=int(sum(rmask[int(min(max(y,0),H-1)),int(min(max(x,0),W-1))] for x,y in dense[::3]))
km2=float(land.sum())*(v.mpp/1000)**2
M=dict(relief=round(rel,2),L=round(L_,1),C=round(C_,1),land_tint=0.4,symbols=dict(hachure=n_h,trees=len(trees),rocks=0,mountain_clusters=n_mtn,hills=n_hill,meadow_tufts=n_tuft,stipple=n_stip),
       density_per_1000km2=round((n_h+len(trees)+n_mtn+n_hill)/km2*1000,2),symbol_pixels_overlapping_labels_or_units=sym_overlap_px,
       blue_path_samples_in_river=cross,mp4_md5=h1,mp4_deterministic=(h1==h2),frames=nF)
print(M); json.dump(M,open(os.path.join(OUT,'war16_metrics.json'),'w'),indent=1)
