import sys, json, os; sys.path.insert(0,'.')
from info import *; from sym16 import *; import views
v=views.region(); clio=load_clio()
ACTIVE={'Byzantine Empire','Republic of Venice','Kingdom of Hungary','County of Champagne','County of Blois','County of Flanders'}
wash=build_washes(v,clio)
for w in wash: w['dens']=0.55 if w['name'] in ACTIVE else 0.20   # user: inactive was too faint, active a bit stronger
STRAIT=[([(25.95,39.95),(26.2,40.06),(26.45,40.2),(26.7,40.35),(27.0,40.43),(27.3,40.5)],4)]
G=0.34
img,land,rel,fac=render_base(v,views.SEEDS_REG+[(28.0,40.75)],wash,gain=G,palette='sage',carve=STRAIT,tint=0.4,sea=(241,236,225),contour=500,contour_alpha=0.3,coast_alpha=0.6)
act=[w['alpha_meas'] for w in wash if w['name'] in ACTIVE and 'alpha_meas' in w]; ina=[w['alpha_meas'] for w in wash if w['name'] not in ACTIVE and 'alpha_meas' in w]
print('relief',round(rel,2),'wash alpha measured active',round(float(np.mean(act)),3),'inactive',round(float(np.mean(ina)),3))
P=lambda lo,la:tuple(float(a) for a in v.proj(lo,la))
# ---- layout: labels, cities, route -> keep-out mask
fl=lambda sz:font(sz*S,bold=True)
labels=[('FRANCE',2.4,47.1,20,6),('ANGEVIN|EMPIRE',-0.4,44.9,13,3),('HOLY ROMAN|EMPIRE',11.2,49.6,19,5),('HUNGARY',20.6,47.2,17,5),
 ('BYZANTINE|EMPIRE',22.3,40.4,10,2),('AYYUBID',32.0,26.9,19,5),('ALMOHAD|CALIPHATE',2.0,31.8,19,5),('CASTILE',-4.6,40.2,14,4),('ARAGON',-0.8,41.9,10,2),
 ('SICILY',15.4,37.9,10,2),('SULTANATE OF RUM',34.5,38.9,12,3),('BULGARIA',25.4,43.2,12,3),('KIPCHAKS',40.0,50.0,17,5),('GEORGIA',43.7,41.9,11,3),('ZENGIDS',40.5,35.6,14,4)]
lab_paths=[]; lab_gid=[]   # (path, text, font, track)
for t,lo,la,sz,tr in labels:
    x,y=P(lo,la)
    if not(40<x<W-40 and 30<y<H-30): continue
    f=fl(sz); lines=t.split('|')
    for i,ln in enumerate(lines):
        L_=text_w(f,ln,tr*S); yy=y+(i-(len(lines)-1)/2)*sz*S*1.15
        lab_paths.append((arc_through(x,yy,L_,0.10*L_),ln,f,tr*S)); lab_gid.append(t)
cities=[('Paris',2.3522,48.8566,'lis'),('London',-0.12,51.5,'lions'),('Rome',12.5,41.9,'cross'),('Venice',12.33,45.44,'cross'),('Constantinople',28.98,41.01,'bars'),
        ('Cairo',31.24,30.04,None),('Jerusalem',35.22,31.78,'cross'),('Damascus',36.29,33.51,None),('Marrakesh',-8.0,31.63,None)]
city_col={'Paris':pal('Kingdom of France'),'London':pal('Angevin'),'Rome':pal('Papal'),'Venice':pal('Venice'),'Constantinople':pal('Byzantine'),'Cairo':pal('Ayyubid'),'Jerusalem':pal('Jerusalem'),'Damascus':pal('Zengid'),'Marrakesh':pal('Almohad')}
fc=font(14.625*S)
keep=np.zeros((H,W),np.uint8); boxes=[]
def kbox(b,m=0):
    cv2.rectangle(keep,(int(b[0]-m),int(b[1]-m)),(int(b[2]+m),int(b[3]+m)),1,-1); boxes.append(b)
lab_boxes=[]
for pth,ln,f,tr in lab_paths:
    pad=f.size*0.62; b=(pth[:,0].min()-pad*0.3,pth[:,1].min()-pad,pth[:,0].max()+pad*0.3,pth[:,1].max()+pad); lab_boxes.append(b); kbox(b,4*S)
grp_pre={}
for b,gid in zip(lab_boxes,lab_gid):
    o=grp_pre.get(gid); grp_pre[gid]=b if o is None else (min(o[0],b[0]),min(o[1],b[1]),max(o[2],b[2]),max(o[3],b[3]))
city_geo=[]
for n,lo,la,ch in cities:
    x,y=P(lo,la)
    if not(10<x<W-10 and 10<y<H-10): continue
    tw=text_w(fc,n); sx,sy=x-9*S,y-12*S           # shield up-left of the dot
    b_sh=(sx-8*S,sy-10*S,sx+8*S,sy+10*S); b_tx=(x+8*S,y-10*S,x+10*S+tw,y+10*S)
    city_geo.append((n,x,y,ch,b_sh,b_tx)); kbox(b_sh,3*S); kbox(b_tx,3*S)
route=[(12.33,45.40),(12.9,45.1),(13.5,44.75),(14.3,44.4),(14.75,44.1),(15.6,43.5),(17.8,42.2),(19.2,40.4),(19.5,39.2),(20.0,37.7),(21.2,36.2),(22.6,35.6),(24.3,36.6),(25.6,38.9),(25.95,39.95),(26.2,40.06),(26.7,40.35),(27.3,40.5),(27.9,40.7),(28.6,40.85)]
rx,ry=v.proj(np.array([p[0] for p in route]),np.array([p[1] for p in route]))
core=cv2.erode((~land).astype(np.uint8),np.ones((5,5),np.uint8))>0
_,(iy,ix)=ndi.distance_transform_edt(~core,return_indices=True)
def to_sea(pts):
    out=pts.copy()
    for i,(x,y) in enumerate(pts):
        xi,yi=int(min(max(x,0),W-1)),int(min(max(y,0),H-1))
        if not core[yi,xi]: out[i]=(ix[yi,xi],iy[yi,xi])
    return out
wp=to_sea(np.stack([rx,ry],1)); wp[0]=(rx[0],ry[0]); pts=chaikin(wp,2)
cv2.polylines(keep,[pts.astype(np.int32)],False,1,int(16*S))
chip=(18*S,16*S,96*S,52*S); kbox(chip,2*S)
legend_rect=(16*S,H-16*S-130,16*S+380,H-16*S); kbox(legend_rect,4*S)
for _g,_b in grp_pre.items(): cv2.rectangle(keep,(int(_b[0]-4*S),int(_b[1]-4*S)),(int(_b[2]+4*S),int(_b[3]+4*S)),1,-1)
# ---- symbols (terrain): mountains / hills, DEM-driven, 0.3 opacity
es=cv2.GaussianBlur(v.elev.astype(np.float32),(0,0),3*S)
PL=Placer(keep,seed=16)
terr=Image.new('RGBA',(W,H),(0,0,0,0)); td=ImageDraw.Draw(terr)
def rf_m(x,y): return float(np.interp(es[y,x],[1000,3000],[19*S,12*S]))
rng_m=np.random.default_rng(1604)
nm_=PL.scatter('mountain',land&(es>900),lambda x,y:float(np.interp(es[y,x],[900,3000],[44*S,30*S])),26*S,lambda x,y,r:mountain_cluster(td,x,y,float(rng_m.uniform(12,16))*S,rng_m),n_try=90000)
nh_=PL.scatter('hill',land&(es>250)&(es<=900),lambda x,y:24*S,12*S,lambda x,y,r:hill_ink(td,x,y,float(r.uniform(7,10))*S,r),n_try=120000)
print('symbols mountain',nm_,'hill',nh_)
# ---- coast ripples (2-3 lines) + dotted/solid borders
sea=(~land).astype(np.uint8); dist=cv2.distanceTransform(sea,cv2.DIST_L2,5)
rip=Image.new('RGBA',(W,H),(0,0,0,0)); rd=ImageDraw.Draw(rip)
for dpx,al in ((7,120),(14,80),(22,45)):
    M=((dist<=dpx*S)|land).astype(np.uint8)
    cn,_=cv2.findContours(M,cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)
    for c in cn:
        if len(c)<160: continue
        p=c[:,0,:].astype(float)
        if (p[:,0].min()<3 and p[:,0].max()>W-4) : pass
        edge=(p[:,0]<4*S)|(p[:,0]>W-4*S)|(p[:,1]<4*S)|(p[:,1]>H-4*S)
        dashed(rd,p[~edge][::2] if (~edge).sum()>20 else p,26*S,8*S,(104,124,132,al),max(1,S))
# borders: inactive dotted (alpha .5), active thick solid
bl_in=Image.new('RGBA',(W,H),(0,0,0,0)); bi=ImageDraw.Draw(bl_in); bl_ac=Image.new('RGBA',(W,H),(0,0,0,0)); ba=ImageDraw.Draw(bl_ac)
for w in wash:
    for ring in rings_px(v,w['geom']):
        if w['name'] in ACTIVE:
            dark=tuple(int(c*0.45) for c in w['color']); ba.line([tuple(p) for p in ring],fill=dark+(255,),width=int(2.0*S),joint='curve')
        else: dashed(bi,ring,2*S,6*S,(112,72,58,255),int(1.8*S))
lm=cv2.dilate(land.astype(np.uint8),np.ones((5,5),np.uint8))
def clip_edges(layer):
    a=np.asarray(layer.getchannel('A'),np.float32)*lm; a[:3*S]=0;a[-3*S:]=0;a[:,:3*S]=0;a[:,-3*S:]=0
    layer.putalpha(Image.fromarray(a.astype(np.uint8)))
clip_edges(bl_in); clip_edges(bl_ac)
nm=normandy_geom(); hm,_m=hatch(v,nm,land,spacing=5,width=1.6); img=apply_alpha(img,hm,(128,38,48))
L=to_rgba(img)
L.alpha_composite(rip); L.alpha_composite(with_opacity(terr,0.75)); L.alpha_composite(with_opacity(bl_in,0.5)); L.alpha_composite(bl_ac)
lay=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
for pth,ln,f,tr in lab_paths: text_on_path(lay,pth,ln,f,(48,36,28,255),track=tr)
for n,x,y,ch,b_sh,b_tx in city_geo:
    d.ellipse([x-3*S,y-3*S,x+3*S,y+3*S],fill=GOLD,outline=(90,60,20,255),width=S)
    sx,sy=(b_sh[0]+b_sh[2])/2,(b_sh[1]+b_sh[3])/2; shield(d,sx,sy,13*S,17*S,tuple(int(c*0.7) for c in city_col[n]),ch)
    d.text((x+9*S,y),n,font=fc,fill=INK,anchor='lm',stroke_width=3*S//2,stroke_fill=PAPERC+(235,))
dashed(d,pts[:-6],11*S,8*S,BLUE+(255,),3*S)
a=pts[-1]; b=pts[-9]; ang=math.atan2(a[1]-b[1],a[0]-b[0]); hl=17*S
d.polygon([tuple(a),(a[0]-hl*math.cos(ang-.45),a[1]-hl*math.sin(ang-.45)),(a[0]-hl*math.cos(ang+.45),a[1]-hl*math.sin(ang+.45))],fill=BLUE+(255,))
d.rounded_rectangle([18*S,16*S,96*S,52*S],radius=6*S,fill=(74,62,50,235)); d.text((57*S,34*S),'1204',font=font(22*S,bold=True),fill=(246,236,214),anchor='mm')
# route land audit
dense=[]
for a_,b_ in zip(pts[:-1],pts[1:]):
    n=max(int(np.hypot(*(b_-a_))),1); dense+=[a_+(b_-a_)*t/n for t in range(n)]
dense=np.array(dense)[int(8*S):]
hit=sum(1 for x,y in dense if land[int(min(max(y,0),H-1)),int(min(max(x,0),W-1))])
L.alpha_composite(shadow_pass(lay,blur=4,off=(3,4),alpha=55)); dl=ImageDraw.Draw(L)
def sw_route(q,x,y): dashed(q,np.array([[x,y],[x+46,y]]),10,6,BLUE+(255,),5)
def sw_hatch(q,x,y):
    q.rectangle([x,y-12,x+48,y+12],fill=(226,200,196),outline=(128,38,48),width=2)
    for i in range(0,56,9): q.line([x+i-8,y+12,x+i+8,y-12],fill=(128,38,48),width=2)
def sw_city(q,x,y): shield(q,x+22,y,17,22,(40,70,130),'lis')
legend(dl,16*S,H-16*S,'Legend',[(sw_route,'Fleet route'),(sw_hatch,'Disputed land'),(sw_city,'City')],w=380)
res=np.asarray(L.convert('RGB'),np.float32)
compose(res,'The Mediterranean world, 1204.',name='region_1204.jpg')
# ---- metrics
def ov(a,b): return not(a[2]<=b[0] or b[2]<=a[0] or a[3]<=b[1] or b[3]<=a[1])
grp={}
for b,gid in zip(lab_boxes,lab_gid):
    o=grp.get(gid); grp[gid]=b if o is None else (min(o[0],b[0]),min(o[1],b[1]),max(o[2],b[2]),max(o[3],b[3]))
allb=list(grp.values())+[g[4] for g in city_geo]+[g[5] for g in city_geo]+[chip]
pairs=[(i,j) for i in range(len(allb)) for j in range(i+1,len(allb)) if ov(allb[i],allb[j])]
print('overlap pairs',pairs,pairs)
lab_ov=len(pairs)
sym_ov=sum(1 for k,x,y,r in PL.items for b in allb if ov((x-r,y-r,x+r,y+r),b))
km2=float(land.sum())*(v.mpp/1000)**2
M=dict(relief=round(rel,2),symbols=dict(mountain=nm_,hill=nh_),density_per_1000km2=round((nm_+nh_)/km2*1000,3),label_label_overlaps=lab_ov,symbol_vs_label_overlaps=sym_ov,
       route_land_samples=int(hit),wash_alpha_active=round(float(np.mean(act)),3),wash_alpha_inactive=round(float(np.mean(ina)),3),land_tint=0.4)
print(M); json.dump(M,open(os.path.join(OUT,'region16_metrics.json'),'w'),indent=1)
