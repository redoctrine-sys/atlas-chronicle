import sys, json; sys.path.insert(0,'.')
from info import *; import views
CAL=json.load(open(os.path.join(HERE,'calib.json')))['tactical']
v=views.tactical(); clio=load_clio()
wash=build_washes(v,clio); nm=normandy_geom()
wash.append(dict(name='Normandy',lord='Angevin',geom=nm,color=pal('Angevin'),dens=0.30))
# base-only measurement for the L*/C* + relief gates, then the same base with the information (wash) layer
_,land0,rel,_f=render_base(v,views.SEEDS_TAC,None,gain=CAL['gain'],palette='beige',dL=CAL['dL'],cs=CAL['cs'])
base0,_l,_r,_f=render_base(v,views.SEEDS_TAC,None,gain=CAL['gain'],palette='beige',dL=CAL['dL'],cs=CAL['cs'])
L0,C0=mean_lab(base0,land0); print('relief',round(rel,2),'base L*',round(L0,1),'C*',round(C0,1))
img,land,_r,_f=render_base(v,views.SEEDS_TAC,wash,gain=CAL['gain'],palette='beige',dL=CAL['dL'],cs=CAL['cs'])
img=border_lines(v,[w for w in wash if w['name']!='Normandy'],land,img,col=(112,72,58))
hm,mm=hatch(v,nm,land,spacing=6,width=1.8); img=apply_alpha(img,hm,(128,38,48))
L=to_rgba(img); lay=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
P=lambda lo,la:tuple(float(a) for a in v.proj(lo,la))
for seg in seine_line(v):
    x,y=v.proj(seg[:,0],seg[:,1]); river_ribbon(d,snap_to_valley(v,np.stack([x,y],1),search=18*S),5*S)
for t,lo,la,sz,tr in [('NORMANDY',-0.15,49.05,26,15),('FRANCE',2.5,48.45,24,13),('FLANDERS',2.7,50.0,14,5),('VERMANDOIS',3.2,49.55,14,5),
     ('CHAMPAGNE',3.55,48.6,14,5),('HRE',3.85,49.15,14,5),('MAINE–ANJOU',-0.1,47.95,14,5),('BLOIS',1.55,48.05,14,5)]:
    x,y=P(lo,la); draw_label(d,x,y,t,sz,tr)
x,y=P(-0.6,50.0); d.text((x,y),'English Channel',font=font(24*S,italic=True),fill=(96,84,70),anchor='mm',stroke_width=S,stroke_fill=PAPERC+(200,))
fb=font(16*S,bold=True)
def place(name,lo,la,kind,dx=0,dy=-46):
    x,y=P(lo,la)
    {'castle':lambda:castle_icon(d,x,y,15*S),'tower':lambda:tower_icon(d,x,y,15*S),'anchor':lambda:anchor_icon(d,x,y,13*S),'cap':lambda:capital_icon(d,x,y,15*S)}[kind]()
    if name: banner(d,x+dx*S,y+dy*S,name,fb)
place('Caen',-0.3707,49.1829,'tower',0,-36); place('Rouen',1.0993,49.4432,'castle',0,-38)
place(None,0.2,49.5,'anchor'); place('Paris',2.3522,48.8566,'cap',58,2)
gx,gy=P(1.4147,49.2422)
castle_icon(d,gx,gy,22*S,big=True)
banner(d,gx+120*S,gy-34*S,'Château Gaillard',font(19*S,bold=True),pad=16)
sx,sy=P(2.12,48.93)
arrow=bezier((sx,sy),((sx+gx)/2+10*S,(sy+gy)/2+36*S),(gx+30*S,gy+22*S),90)
lay2=Image.new('RGBA',(W,H),(0,0,0,0)); fat_arrow(lay2,arrow,7*S,17*S,36*S,BLUE,(28,48,98)); lay.alpha_composite(lay2)
# arrow label: unit + date, rotated along the curve
mid=arrow[int(len(arrow)*0.56)]; tg=arrow[int(len(arrow)*0.56)+3]-arrow[int(len(arrow)*0.56)-3]; ang=math.degrees(math.atan2(tg[1],tg[0]))
if ang>90 or ang<-90: ang=ang+180 if ang<0 else ang-180
lab='French royal army · 1203'; fl=font(19*S,bold=True); tw=int(text_w(fl,lab))+16*S
tl=Image.new('RGBA',(tw,34*S),(0,0,0,0)); td=ImageDraw.Draw(tl); td.text((tw/2,17*S),lab,font=fl,fill=(24,40,88),anchor='mm',stroke_width=2*S,stroke_fill=PAPERC+(240,))
tl=tl.rotate(-ang,expand=True,resample=Image.BICUBIC); nrm=np.array([-tg[1],tg[0]])/np.hypot(*tg); off=nrm*(44*S if nrm[1]<0 else -44*S)
lay.alpha_composite(tl,(int(mid[0]+off[0]-tl.width/2),int(mid[1]+off[1]-tl.height/2)))
tx,ty=sx-70*S,sy+8*S
d.rectangle([tx,ty,tx+38*S,ty+20*S],fill=BLUE,outline=(28,48,98),width=2); d.text((tx+19*S,ty+36*S),'Philip',font=font(17*S),fill=INK,anchor='mm',stroke_width=S,stroke_fill=PAPERC+(220,))
# plain-text title (no ribbon, no subtitle)
d.text((W*0.50,58*S),'The siege of Château Gaillard',font=font(30*S,bold=True),fill=INK,anchor='mm',stroke_width=3*S,stroke_fill=PAPERC+(235,))
double_frame(d,10*S)
lay=shadow_pass(lay,blur=5,off=(3,4),alpha=60)
L.alpha_composite(lay); dd=ImageDraw.Draw(L)
x0,y0,Wc=W-230-26*S,26*S,230
dd.rectangle([x0,y0,x0+Wc,y0+100],fill=PAPERC,outline=(60,46,34),width=3); dd.rectangle([x0+6,y0+6,x0+Wc-6,y0+94],outline=(150,130,100),width=1)
dd.text((x0+Wc/2,y0+40),'Mar 1204',font=font(44,bold=True),fill=INK,anchor='mm'); dd.text((x0+Wc/2,y0+74),'England–France',font=font(24),fill=INK,anchor='mm'); dd.rectangle([x0+18,y0+83,x0+Wc-18,y0+88],fill=BLUE)
# small legend (2 rows, no title)
lx,ly=26*S,H-26*S; lw,lh=214,84
dd.rectangle([lx,ly-lh,lx+lw,ly],fill=PAPERC,outline=(70,56,42),width=2)
dd.rectangle([lx+16,ly-lh+17,lx+52,ly-lh+37],fill=BLUE,outline=(28,48,98),width=2); dd.text((lx+64,ly-lh+27),'Troops',font=font(22),fill=INK,anchor='lm')
dd.rectangle([lx+16,ly-lh+51,lx+52,ly-lh+71],fill=(226,196,194),outline=(128,38,48),width=2)
for i in range(0,44,9): dd.line([lx+16+i-6,ly-lh+71,lx+16+i+6,ly-lh+51],fill=(128,38,48),width=2)
dd.text((lx+64,ly-lh+61),'Disputed land',font=font(22),fill=INK,anchor='lm')
scale_bar(dd,W-26*S,H-26*S,v,100,['0','50','100 km'])
res=np.asarray(L.convert('RGB'),np.float32)
compose(res,'Normandy, 1204.',name='tactical_1204.jpg')
json.dump(dict(relief=round(rel,2),L=round(L0,1),C=round(C0,1)),open(os.path.join(OUT,'tactical_metrics.json'),'w'))
