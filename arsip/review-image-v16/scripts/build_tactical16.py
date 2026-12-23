import sys, json, os; sys.path.insert(0,'.')
from info import *; from sym16 import *; import views
CAL=json.load(open(os.path.join(HERE,'calib.json')))['tactical']
v=views.tactical(); clio=load_clio(); nm=normandy_geom()
wash=build_washes(v,clio,dens_scale=0.55); wash.append(dict(name='Normandy',lord='Angevin',geom=nm,color=pal('Angevin'),dens=0.17))   # user: land wash opacity lowered
img,land,rel,fac=render_base(v,views.SEEDS_TAC,wash,gain=CAL['gain'],palette='beige',dL=CAL['dL'],cs=CAL['cs'],tint=0.4,sea=(241,236,225))
print('relief',round(rel,2))
img=border_lines(v,[w for w in wash if w['name']!='Normandy'],land,img,col=(112,72,58),width=1.2,alpha=0.4)   # user: borders too bold
hm,mm=hatch(v,nm,land,spacing=6,width=1.8); img=apply_alpha(img,hm,(128,38,48))
P=lambda lo,la:tuple(float(a) for a in v.proj(lo,la)); F=lambda t:t*S
# ---- geometry that symbols must avoid
def lbl_box(x,y,t,sz,tr):
    f=font(sz*S,bold=True); w_=text_w(f,t,tr*S); h_=sz*S*1.2; return (x-w_/2,y-h_/2,x+w_/2,y+h_/2)
labels=[('NORMANDY',-0.15,49.05,26,15),('FRANCE',2.5,48.45,24,13),('FLANDERS',2.7,50.0,14,5),('VERMANDOIS',3.2,49.55,14,5),
        ('CHAMPAGNE',3.55,48.6,14,5),('HRE',3.85,49.15,14,5),('MAINE–ANJOU',-0.1,47.95,14,5),('BLOIS',1.55,48.05,14,5)]
fc=font(15*S,bold=True)
cities=[('Caen',-0.3707,49.1829,'l'),('Rouen',1.0993,49.4432,'l'),('Paris',2.3522,48.8566,'r'),('Château Gaillard',1.4147,49.2422,'r')]
keep=np.zeros((H,W),np.uint8); boxes={}
def kb(name,b,m=4*S): cv2.rectangle(keep,(int(b[0]-m),int(b[1]-m)),(int(b[2]+m),int(b[3]+m)),1,-1); boxes[name]=b
for t,lo,la,sz,tr in labels:
    x,y=P(lo,la); kb(t,lbl_box(x,y,t,sz,tr))
x,y=P(-0.6,50.0); kb('English Channel',(x-F(75),y-F(16),x+F(75),y+F(16)))
city_geo=[]
for n,lo,la,side in cities:
    x,y=P(lo,la); tw=text_w(fc,n)
    b=(x+F(10),y-F(11),x+F(12)+tw,y+F(11)) if side=='l' else (x-F(12)-tw,y-F(11),x-F(10),y+F(11))
    kb('city:'+n,b,3*S); cv2.circle(keep,(int(x),int(y)),int(F(12)),1,-1); city_geo.append((n,x,y,side,b))
kb('title',(W*0.5-F(215),F(30),W*0.5+F(215),F(78)))
kb('datecard',(W-F(26)-F(235),F(20),W-F(20),F(132)),0); kb('scale',(W-F(26)-F(310),H-F(26)-F(80),W-F(20),H-F(20)),0); kb('legend',(F(20),H-F(26)-F(70),F(20)+F(190),H-F(20)),0)
cv2.rectangle(keep,(0,0),(W,int(F(26))),1,-1); cv2.rectangle(keep,(0,int(H-F(26))),(W,H),1,-1); cv2.rectangle(keep,(0,0),(int(F(26)),H),1,-1); cv2.rectangle(keep,(int(W-F(26)),0),(W,H),1,-1)
# rivers (thin) + roads (dashed, schematic)
rivers=[]
for nmr in ('Seine','Marne'):
    for n_,g in load_rivers((nmr,)):
        gi=g.intersection(box(*v.bbox))
        for ls in (gi.geoms if hasattr(gi,'geoms') else [gi]):
            if ls.is_empty or ls.length<0.05: continue
            c=np.array(ls.coords); x,y=v.proj(c[:,0],c[:,1]); pts=np.stack([x,y],1)
            rivers.append((nmr,snap_to_valley(v,pts,search=18*S) if nmr=='Seine' else chaikin(pts,2)))
roads=[[(2.3522,48.8566),(1.95,49.0),(1.62,49.13),(1.4147,49.2422),(1.25,49.33),(1.0993,49.4432)],[(1.0993,49.4432),(0.55,49.33),(0.1,49.25),(-0.3707,49.1829)]]
road_px=[chaikin(np.stack(v.proj(np.array([p[0] for p in r]),np.array([p[1] for p in r])),1),3) for r in roads]
rm=np.zeros((H,W),np.uint8)
for nmr,pp in rivers: cv2.polylines(rm,[pp.astype(np.int32)],False,1,int(F(9)))
for rp in road_px: cv2.polylines(rm,[rp.astype(np.int32)],False,1,int(F(8)))
keep|=rm
# arrow (journey: Philip's army Paris -> Gaillard), path exported separately (it can grow)
gx,gy=P(1.4147,49.2422); sx,sy=P(2.12,48.93)
arrow=bezier((sx,sy),((sx+gx)/2+F(10),(sy+gy)/2+F(36)),(gx+F(30),gy+F(22)),90)
cv2.polylines(keep,[arrow.astype(np.int32)],False,1,int(F(62)))
# ---- tree icons (ink): wooded patches (illustrative) + steeper slopes. Experiment per user: tactical may try symbols
es=cv2.GaussianBlur(v.elev.astype(np.float32),(0,0),2*S); gy_,gx_=np.gradient(es,v.mpp); tan=np.hypot(gx_,gy_)
wood=cv2.GaussianBlur(noise(F(40),23),(0,0),F(16)); wood=(wood-wood.mean())/(wood.std()+1e-6)
PL=Placer(keep,seed=16); lay_t=Image.new('RGBA',(W,H),(0,0,0,0)); td=ImageDraw.Draw(lay_t)
ok=land&((wood>0.7)|((tan>0.03)&(wood>0.2)))
fm=ok
nt=PL.scatter('tree',ok,lambda x,y:F(10) if wood[y,x]>0.7 else F(18),F(7),lambda x,y,r:tree_var(td,x,y,float(r.uniform(4.0,6.0))*S,r),n_try=160000)
print('trees',nt)
L=to_rgba(img); L.alpha_composite(lay_t)
lay=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
for rp in road_px: dashed(d,rp,10*S,7*S,(104,76,48,255),int(2.4*S))
for nmr,pp in rivers: river_ribbon(d,pp,(3.4 if nmr=='Seine' else 2.2)*S,under=(210,196,166),fill=(150,176,188),edge=(70,84,92))
for t,lo,la,sz,tr in labels:
    x,y=P(lo,la); draw_label(d,x,y,t,sz,tr)
x,y=P(-0.6,50.0); d.text((x,y),'English Channel',font=font(24*S,italic=True),fill=(96,84,70),anchor='mm',stroke_width=S,stroke_fill=PAPERC+(200,))
for n,x,y,side,b in city_geo:
    if n=='Château Gaillard': d.ellipse([x-F(9),y-F(9),x+F(9),y+F(9)],fill=MAROON,outline=(255,255,255,255),width=2*S); d.ellipse([x-F(3),y-F(3),x+F(3),y+F(3)],fill=(255,255,255,255))
    elif n=='Paris': star(d,x,y,F(9),GOLD); d.ellipse([x-F(3.5),y-F(3.5),x+F(3.5),y+F(3.5)],outline=(90,60,20,255),width=S)
    else: d.ellipse([x-F(5),y-F(5),x+F(5),y+F(5)],fill=INK+(255,),outline=PAPERC+(255,),width=S)
    d.text((b[0] if side=='l' else b[2],(b[1]+b[3])/2),n,font=fc,fill=INK,anchor='lm' if side=='l' else 'rm',stroke_width=2*S,stroke_fill=PAPERC+(235,))
faded_arrow(lay,arrow,F(7),F(17),F(36),BLUE,(28,48,98),fade=0.5)
mid=arrow[int(len(arrow)*0.56)]; tg=arrow[int(len(arrow)*0.56)+3]-arrow[int(len(arrow)*0.56)-3]; ang=math.degrees(math.atan2(tg[1],tg[0]))
if ang>90 or ang<-90: ang=ang+180 if ang<0 else ang-180
fl=font(19*S,bold=True); lab='French royal army · 1203'; tw=int(text_w(fl,lab))+F(16)
tl=Image.new('RGBA',(tw,F(34)),(0,0,0,0)); ImageDraw.Draw(tl).text((tw/2,F(17)),lab,font=fl,fill=(24,40,88),anchor='mm',stroke_width=2*S,stroke_fill=PAPERC+(240,))
tl=tl.rotate(-ang,expand=True,resample=Image.BICUBIC); nrm=np.array([-tg[1],tg[0]])/np.hypot(*tg); off=nrm*(F(46) if nrm[1]<0 else -F(46))
lay.alpha_composite(tl,(int(mid[0]+off[0]-tl.width/2),int(mid[1]+off[1]-tl.height/2)))
d.text((W*0.5,F(54)),'The siege of Château Gaillard',font=font(30*S,bold=True),fill=INK,anchor='mm',stroke_width=3*S,stroke_fill=PAPERC+(235,))
double_frame(d,10*S)
L.alpha_composite(shadow_pass(lay,blur=4,off=(3,4),alpha=55)); dd=ImageDraw.Draw(L)
x0,y0,Wc=W-230-26*S,26*S,230
dd.rectangle([x0,y0,x0+Wc,y0+100],fill=PAPERC,outline=(60,46,34),width=3); dd.rectangle([x0+6,y0+6,x0+Wc-6,y0+94],outline=(150,130,100),width=1)
dd.text((x0+Wc/2,y0+40),'Mar 1204',font=font(44,bold=True),fill=INK,anchor='mm'); dd.text((x0+Wc/2,y0+74),'England–France',font=font(24),fill=INK,anchor='mm'); dd.rectangle([x0+18,y0+83,x0+Wc-18,y0+88],fill=BLUE)
lx,ly,lw,lh=F(20)+6,H-F(26),F(190),F(62)       # small legend: no Troops entry
dd.rectangle([lx,ly-lh,lx+lw,ly],fill=PAPERC,outline=(70,56,42),width=2)
y1,y2=ly-lh+36,ly-lh+88
dd.rectangle([lx+16,y1-10,lx+52,y1+10],fill=(226,196,194),outline=(128,38,48),width=2)
for i in range(0,44,9): dd.line([lx+16+i-6,y1+10,lx+16+i+6,y1-10],fill=(128,38,48),width=2)
dd.text((lx+64,y1),'Disputed land',font=font(22),fill=INK,anchor='lm')
dd.polygon([(lx+16,y2-3),(lx+40,y2-3),(lx+40,y2-10),(lx+54,y2),(lx+40,y2+10),(lx+40,y2+3),(lx+16,y2+3)],fill=BLUE,outline=(28,48,98))
dd.text((lx+64,y2),'Movement',font=font(22),fill=INK,anchor='lm')
scale_bar(dd,W-26*S,H-26*S,v,100,['0','50','100 km'])
res=np.asarray(L.convert('RGB'),np.float32); compose(res,'Normandy, 1204.',name='tactical_1204.jpg')
# ---- exports + metrics
fx,fy=v.unproj(arrow[:,0],arrow[:,1])
json.dump(dict(id='arrow_philip_1203',frame='working_px_2240x1244',unit="French royal army",date='1203',path=[[round(float(a),1),round(float(b),1)] for a,b in arrow]),open(os.path.join(OUT,'tactical_arrow_path.json'),'w'))
def ov(a,b): return not(a[2]<=b[0] or b[2]<=a[0] or a[3]<=b[1] or b[3]<=a[1])
lb=[b for k,b in boxes.items() if k not in('datecard','scale','legend')]
names=[k for k in boxes if k not in('datecard','scale','legend')]
prs=[(names[i],names[j]) for i in range(len(lb)) for j in range(i+1,len(lb)) if ov(lb[i],lb[j])]; print('overlap',prs)
lab_ov=len(prs)
sym_ov=sum(1 for k,x,y,r in PL.items for b in boxes.values() if ov((x-r,y-r,x+r,y+r),b))
km2=float(land.sum())*(v.mpp/1000)**2
M=dict(relief=round(rel,2),symbols=dict(tree=nt),density_per_1000km2=round(nt/(float(land.sum())*(v.mpp/1000)**2)*1000,3),label_label_overlaps=lab_ov,symbol_vs_label_overlaps=sym_ov,land_tint=0.4,troop_blocks=0)
print(M); json.dump(M,open(os.path.join(OUT,'tactical16_metrics.json'),'w'),indent=1)
