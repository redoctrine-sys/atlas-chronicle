"""Acceptance: render_region() with the mockup's own inputs must equal the locked region_1204.jpg (v17).
Usage (from mapstyle/): MAP_DATA=<data> MAP_TILES=<terrarium> MAP_OUT=<out> python ../qa/accept_region_v17.py <locked region_1204.jpg>"""
import sys, os
sys.path.insert(0, '.')
import views, region_v17 as RV
from info import *; from sym16 import *
v = views.region(); clio = load_clio()
labels = [('FRANCE',2.4,47.1,20,6),('ANGEVIN|EMPIRE',-0.4,44.9,13,3),('HOLY ROMAN|EMPIRE',11.2,49.6,19,5),('HUNGARY',20.6,47.2,17,5),
 ('BYZANTINE|EMPIRE',22.3,40.4,10,2),('AYYUBID',32.0,26.9,19,5),('ALMOHAD|CALIPHATE',2.0,31.8,19,5),('CASTILE',-4.6,40.2,14,4),('ARAGON',-0.8,41.9,10,2),
 ('SICILY',15.4,37.9,10,2),('SULTANATE OF RUM',34.5,38.9,12,3),('BULGARIA',25.4,43.2,12,3),('KIPCHAKS',40.0,50.0,17,5),('GEORGIA',43.7,41.9,11,3),('ZENGIDS',40.5,35.6,14,4)]
cities = [('Paris',2.3522,48.8566,'lis'),('London',-0.12,51.5,'lions'),('Rome',12.5,41.9,'cross'),('Venice',12.33,45.44,'cross'),('Constantinople',28.98,41.01,'bars'),
          ('Cairo',31.24,30.04,None),('Jerusalem',35.22,31.78,'cross'),('Damascus',36.29,33.51,None),('Marrakesh',-8.0,31.63,None)]
city_col = {'Paris':pal('Kingdom of France'),'London':pal('Angevin'),'Rome':pal('Papal'),'Venice':pal('Venice'),'Constantinople':pal('Byzantine'),'Cairo':pal('Ayyubid'),
            'Jerusalem':pal('Jerusalem'),'Damascus':pal('Zengid'),'Marrakesh':pal('Almohad')}
route = [(12.33,45.40),(12.9,45.1),(13.5,44.75),(14.3,44.4),(14.75,44.1),(15.6,43.5),(17.8,42.2),(19.2,40.4),(19.5,39.2),(20.0,37.7),(21.2,36.2),(22.6,35.6),(24.3,36.6),(25.6,38.9),(25.95,39.95),(26.2,40.06),(26.7,40.35),(27.3,40.5),(27.9,40.7),(28.6,40.85)]
R_ = RV.render_region(v, clio, RV.ACTIVE_1204, views.SEEDS_REG + [(28.0, 40.75)], labels, cities, city_col, route=route, strait=RV.STRAIT_1204, tidy=False)
img = R_['img']; land = R_['land']
nm = normandy_geom(); hm, _m = hatch(v, nm, land, spacing=5, width=1.6); img = apply_alpha(img, hm, (128, 38, 48))
L = R_['finish'](img); L.alpha_composite(R_['names']); dl = ImageDraw.Draw(L)
dl.rounded_rectangle([18*S,16*S,96*S,52*S],radius=6*S,fill=(74,62,50,235)); dl.text((57*S,34*S),'1204',font=font(22*S,bold=True),fill=(246,236,214),anchor='mm')
def sw_route(q,x,y): dashed(q,np.array([[x,y],[x+46,y]]),10,6,BLUE+(255,),5)
def sw_hatch(q,x,y):
    q.rectangle([x,y-12,x+48,y+12],fill=(226,200,196),outline=(128,38,48),width=2)
    for i in range(0,56,9): q.line([x+i-8,y+12,x+i+8,y-12],fill=(128,38,48),width=2)
def sw_city(q,x,y): shield(q,x+22,y,17,22,(40,70,130),'lis')
legend(dl,16*S,H-16*S,'Legend',[(sw_route,'Fleet route'),(sw_hatch,'Disputed land'),(sw_city,'City')],w=380)
compose(np.asarray(L.convert('RGB'), np.float32), 'The Mediterranean world, 1204.', name='region_accept.jpg')
a = np.asarray(Image.open(sys.argv[1]).convert('RGB'), np.float32); b = np.asarray(Image.open(os.path.join(OUT, 'region_accept.jpg')).convert('RGB'), np.float32)
d = np.abs(a - b).mean(2); print('ACCEPT mean abs diff %.3f  pct>12 %.3f  pct>30 %.3f  overlaps %s' % (d.mean(), (d > 12).mean() * 100, (d > 30).mean() * 100, R_['overlaps']))
