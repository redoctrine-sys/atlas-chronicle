import sys, json; sys.path.insert(0,'.')
from kit import *; import views
carve_reg=None
out={}
# region: keep gain 0.30, sage; just measure
v=views.region(); img,land,rel,fac=render_base(v,views.SEEDS_REG,gain=0.30)
out['region']=dict(gain=0.30,palette='sage',relief=round(rel,2)); print('region',out['region'],flush=True)
base_gain=0.30
for name,f,seeds,mult,target in (('tactical',views.tactical,views.SEEDS_TAC,3,16.0),('war',views.war,views.SEEDS_TAC,4,20.0)):
    v=f(); g=base_gain*mult*2; dL=0.0; cs=1.0
    for it in range(5):
        img,land,rel,fac=render_base(v,seeds,gain=g,palette='beige',dL=dL,cs=cs)
        L,C=mean_lab(img,land)
        print(name,it,'gain',round(g,3),'relief',round(rel,2),'L',round(L,1),'C',round(C,1),flush=True)
        g*=target/rel
        dL+=(79-L)*0.9; cs*=12.0/C
    out[name]=dict(gain=round(g,3),palette='beige',dL=round(dL,2),cs=round(cs,3),relief=round(rel,2),L=round(L,1),C=round(C,1),multiple_vs_region=round(g/base_gain,2))
    print(name,out[name],flush=True)
json.dump(out,open(os.path.join(HERE,'calib.json'),'w'),indent=1)
