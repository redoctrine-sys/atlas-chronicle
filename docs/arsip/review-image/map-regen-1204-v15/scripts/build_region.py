import sys, json; sys.path.insert(0,'.')
from info import *; import views
v=views.region(); clio=load_clio()
wash=build_washes(v,clio)
STRAIT=[([(25.95,39.95),(26.2,40.06),(26.45,40.2),(26.7,40.35),(27.0,40.43),(27.3,40.5)],4)]   # Dardanelles opened (cartographic generalisation)
img,land,rel,fac=render_base(v,views.SEEDS_REG+[(28.0,40.75)],wash,gain=0.34,palette='sage',carve=STRAIT)
print('relief metric',round(rel,2),'washes',len(wash))
img=border_lines(v,wash,land,img,col=(112,72,58))
# disputed land hatch (Normandy) - visible at region scale too
nm=normandy_geom()
hm,mm=hatch(v,nm,land,spacing=5,width=1.6)
img=apply_alpha(img,hm,(128,38,48))
L=to_rgba(img); lay=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
# --- region labels (inside own territory)
want=[('Kingdom of France','FRANCE',20,6),('Angevin Empire','ANGEVIN EMPIRE',16,4),('Holy Roman Empire','HOLY ROMAN\nEMPIRE',19,5),
 ('Kingdom of Hungary','HUNGARY',17,5),('Byzantine Empire','BYZANTINE\nEMPIRE',15,4),('Ayyubid Sultanate','AYYUBID',19,5),
 ('Almohad Caliphate','ALMOHAD\nCALIPHATE',20,6),('Kingdom of Castile','CASTILE',14,4),('Crown of Aragon','ARAGON',12,3),
 ('Kingdom of Sicily','SICILY',13,3),('Sultanate of Rum','SULTANATE OF RUM',13,3),('Second Bulgarian Empire','BULGARIA',13,3),
 ('Kingdom of Portugal','PORTUGAL',11,2),('Kimek-Kipchak confederation','KIPCHAKS',18,5),('Kingdom of Georgia','GEORGIA',12,3),('Zengid Dynasty','ZENGIDS',14,4)]
boxes=[]
manual=[('FRANCE',2.4,47.1,20,6),('ANGEVIN\nEMPIRE',-0.4,44.9,13,3),('HOLY ROMAN\nEMPIRE',11.2,49.6,19,5),('HUNGARY',20.6,47.2,17,5),
 ('BYZANTINE\nEMPIRE',22.3,40.4,10,2),('AYYUBID',32.0,26.9,19,5),('ALMOHAD\nCALIPHATE',2.0,31.8,19,5),('CASTILE',-4.6,40.2,14,4),('ARAGON',-0.8,41.9,10,2),
 ('SICILY',15.4,37.9,10,2),('SULTANATE OF RUM',34.5,38.9,12,3),('BULGARIA',25.4,43.2,12,3),('KIPCHAKS',40.0,50.0,17,5),('GEORGIA',43.7,41.9,11,3),('ZENGIDS',40.5,35.6,14,4)]
for txt,lo,la,size,tr in manual:
    x,y=v.proj(lo,la)
    if not(40<x<W-40 and 30<y<H-30): print('edge',txt); continue
    bx=draw_label(d,x,y,txt,size,tr,col=(48,36,28))
    if any(overlap(bx,b) for b in boxes): print('overlap',txt)
    boxes.append(bx)
# --- cities
cities=[('Paris',2.3522,48.8566,'l'),('London',-0.12,51.5,'l'),('Rome',12.5,41.9,'l'),('Venice',12.33,45.44,'l'),('Zara',15.23,44.12,'r'),
 ('Constantinople',28.98,41.01,'t'),('Cairo',31.24,30.04,'l'),('Jerusalem',35.22,31.78,'l'),('Damascus',36.29,33.51,'l'),('Marrakesh',-8.0,31.63,'l')]
fc=font(14.625*S)
for n,lo,la,side in cities:
    x,y=v.proj(lo,la)
    if not(10<x<W-10 and 10<y<H-10): continue
    star(d,x,y,6*S,GOLD); d.ellipse([x-3*S,y-3*S,x+3*S,y+3*S],outline=(90,60,20),width=2)
    tw=text_w(fc,n)
    if side=='l': tx,anc=x+9*S,'lm'
    elif side=='r': tx,anc=x-9*S,'rm'
    else: tx,anc=x,'mm'
    ty=y if side!='t' else y-15*S
    d.text((tx,ty),n,font=fc,fill=INK,anchor=anc,stroke_width=3*S//2,stroke_fill=PAPERC+(235,))
# --- crusader fleet route (event: 1202-1204) Venice -> Zara -> Constantinople, sea only
route=[(12.33,45.40),(12.9,45.1),(13.5,44.75),(14.3,44.4),(14.75,44.1),(15.6,43.5),(17.8,42.2),(19.2,40.4),(19.5,39.2),(20.0,37.7),(21.2,36.2),(22.6,35.6),(24.3,36.6),(25.6,38.9),(25.95,39.95),(26.2,40.06),(26.7,40.35),(27.3,40.5),(27.9,40.7),(28.6,40.85)]
rx,ry=v.proj(np.array([p[0] for p in route]),np.array([p[1] for p in route]))
core=cv2.erode((~land).astype(np.uint8),np.ones((5,5),np.uint8))>0          # sea, >=2 px from any coast
_,(iy,ix)=ndi.distance_transform_edt(~core,return_indices=True)
def to_sea(pts):
    out=pts.copy()
    for i,(x,y) in enumerate(pts):
        xi,yi=int(min(max(x,0),W-1)),int(min(max(y,0),H-1))
        if not core[yi,xi]: out[i]=(ix[yi,xi],iy[yi,xi])
    return out
wp=to_sea(np.stack([rx,ry],1))
wp[0]=(rx[0],ry[0])     # start at the Venice pin (lagoon, on land by design)
pts=chaikin(wp,2)
for _ in range(3): pts=to_sea(pts); pts[0]=wp[0]; pts=chaikin(np.vstack([pts[:1],pts[1::2],pts[-1:]]),1) if False else pts
# dense land-sample audit along the final polyline (1 px steps), excluding the Venice pin start
dense=[]
for a_,b_ in zip(pts[:-1],pts[1:]):
    n=max(int(np.hypot(*(b_-a_))),1)
    dense+= [a_+(b_-a_)*t/n for t in range(n)]
dense=np.array(dense)[int(8*S):]
hit=[(round(float(v.unproj(x,y)[0]),2),round(float(v.unproj(x,y)[1]),2)) for x,y in dense if land[int(min(max(y,0),H-1)),int(min(max(x,0),W-1))]]
print('route land samples:',len(hit),hit[:6])
dashed(d,pts[:-6],11*S,8*S,BLUE+(255,),3*S)
a=pts[-1]; b=pts[-9]; ang=math.atan2(a[1]-b[1],a[0]-b[0]); hl=17*S
d.polygon([tuple(a),(a[0]-hl*math.cos(ang-.45),a[1]-hl*math.sin(ang-.45)),(a[0]-hl*math.cos(ang+.45),a[1]-hl*math.sin(ang+.45))],fill=BLUE+(255,))
# --- shields in own territory (event parties)
for (lo,la,col,ch,name) in ((3.6,45.9,(60,96,164),'lis','France'),(-2.0,47.3,(150,52,62),'lions','Angevin'),(22.0,38.6,(120,76,140),'bars','Byzantium')):
    x,y=v.proj(lo,la)
    if 20<x<W-20 and 20<y<H-20:
        shield(d,x,y,26*S,32*S,col,ch)
# year chip top-left (Blok1)
d.rounded_rectangle([18*S,16*S,18*S+78*S,16*S+36*S],radius=6*S,fill=(74,62,50,235))
d.text((18*S+39*S,16*S+19*S),'1204',font=font(22*S,bold=True),fill=(246,236,214),anchor='mm')
# legend (<=3 rows, drawn symbols only)
def sw_route(dd,x,y): dashed(dd,np.array([[x,y],[x+46,y]]),10,6,BLUE+(255,),5)
def sw_hatch(dd,x,y):
    dd.rectangle([x,y-12,x+48,y+12],fill=(226,200,196),outline=(128,38,48),width=2)
    for i in range(0,56,9): dd.line([x+i-8,y+12,x+i+8,y-12],fill=(128,38,48),width=2)
def sw_city(dd,x,y): star(dd,x+24,y,13,GOLD)
legend(d,14*S//1,H-14*S,'Legend',[(sw_route,'Fleet route'),(sw_hatch,'Disputed land'),(sw_city,'City')],w=250) if False else None
leg=Image.new('RGBA',(W,H),(0,0,0,0))
L.alpha_composite(shadow_pass(lay,blur=5,off=(3,4),alpha=60))
dl=ImageDraw.Draw(L)
legend(dl,16*S,H-16*S,'Legend',[(sw_route,'Fleet route'),(sw_hatch,'Disputed land'),(sw_city,'City')],w=380)
res=np.asarray(L.convert('RGB'),np.float32)
compose(res,'The Mediterranean world, 1204.',name='region_1204.jpg')

json.dump(dict(relief=round(rel,2),route_land_samples=len(hit)),open(os.path.join(OUT,'region_metrics.json'),'w'))
