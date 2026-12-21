"""Render uji PROLOG pilot 1204 (12 baris) — basis sampel_template_transisi_v2_20261215.py diperluas.
Format dibaca dari format/v6.5.json; font Alegreya dari peta/fonts; label tempat 14.625px.
Wash arc lengkap per shot_plan spesifikasi_visual.wilayah_terkait_arc (mask yang ada/baru dari Cliopatria).
Panah jalur asli (laut Venesia->Konstantinopel; darat Paris->Rouen, Song->Jin, Paris->Toulouse, Castile->Almohad).
"""
from PIL import Image, ImageDraw, ImageFont, ImageOps
import subprocess, math, json, sys, os
import numpy as np

BASE = '..'
FORMAT = json.load(open(f'{BASE}/format/v6.5.json')); print('format', FORMAT.get('format'))
print('fonts AlegreyaSans-Regular.ttf AlegreyaSans-Bold.ttf Alegreya.ttf from peta/fonts; label 14.625px')
plan = json.load(open(f'{BASE}/shot_plan.json')); rows = plan['blok'][0]['shots']
assert len(rows) == 12 and rows[0]['kode'] == 'P01'
DUR = rows[-1]['offset_lokal_dtk'] + rows[-1]['vo']['durasi_dtk'] + 0.4
W, H, FPS = 1280, 720, 30; MW, MH = 1120, 623; N = int(FPS * DUR)
src = Image.open(f'{BASE}/peta/peta-dunia-1204-plain-v4-borderless.png').convert('RGB').resize((2560, 1440), Image.LANCZOS)
RX = np.array([1.0000,0.9986,0.9954,0.9900,0.9822,0.9730,0.9600,0.9427,0.9216,0.8962,0.8679,0.8350,0.7986,0.7597,0.7186,0.6732,0.6213,0.5722,0.5322])
RY = np.array([0.0000,0.0620,0.1240,0.1860,0.2480,0.3100,0.3720,0.4340,0.4958,0.5571,0.6176,0.6769,0.7346,0.7903,0.8435,0.8936,0.9394,0.9761,1.0000])
SS = 2; CW, CH = 3840*SS, 2160*SS; K = 3840/2560.0; SCALE = (2440.0*K)/(2*0.8487*math.pi)*SS
def proj(lon, lat):
    a = abs(lat); i = min(int(a//5), 17); f = (a-i*5)/5.0
    rx = RX[i]*(1-f)+RX[i+1]*f; ry = RY[i]*(1-f)+RY[i+1]*f
    x = 0.8487*math.radians(lon)*rx; y = 1.3523*ry*(1 if lat >= 0 else -1)
    return (CW/2+x*SCALE)/SS*2/3, (CH/2-y*SCALE)/SS*2/3

MP = f'{BASE}/peta/mask-prolog-20261214'; MV = f'{BASE}/peta'
def loadmask(p, clip_lat_min=None):
    im = Image.open(p).convert('L')
    if im.size != (2560, 1440): im = im.resize((2560, 1440), Image.LANCZOS)
    m = np.asarray(im, dtype=np.float32)/255.0
    if clip_lat_min is not None:
        m[int(proj(0, clip_lat_min)[1]):, :] = 0
    return m
base = np.asarray(src, dtype=np.float32)
# (mask, warna, alpha) ; arsir = hatch di atas wash
def M(p, c, a=0.50, clip=None, hatch=False): return (loadmask(p, clip), c, a, hatch)
ZARA = None
_zx, _zy = proj(15.23, 45.11); _zm = Image.new('L', (2560, 1440), 0)
ImageDraw.Draw(_zm).ellipse([_zx-8, _zy-8, _zx+8, _zy+8], fill=255); _zm.save('/tmp/mask-zara-kota.png')

BYZ=(122,52,132); VEN=(20,130,130); BUL=(60,140,70); GEO=(210,130,30); TRE=(230,170,40); NIC=(70,160,200); LAT=(200,60,60)
ENG=(172,38,56); ANG=(200,120,40); FRA=(34,74,168); FLA=(90,140,190)
AYY=(200,160,40); CRU=(240,240,230); GHU=(190,110,30); KHW=(20,120,110); MON=(150,90,40)
SONG=(34,110,60); JIN=(170,60,60); XIA=(190,150,40); TOU=(120,60,150); PAP=(240,220,180); ARA=(200,170,40)
QAR=(110,80,170); ALM=(190,110,30); CAS=(170,40,50); NAV=(60,120,80)

arc_const = [M(f'{MV}/mask-byzantine-v4.png',BYZ), M(f'{MP}/mask-venice.png',VEN), M('/tmp/mask-zara-kota.png',(240,110,160)),
             M(f'{MV}/mask-second-bulgarian-empire-v4.png',BUL), M(f'{MP}/mask-georgia.png',GEO),
             M(f'{MV}/mask-empire-of-trebizond-v4.png',TRE,0.42), M(f'{MV}/mask-nicaean-empire-v4.png',NIC,0.42),
             M(f'{MV}/mask-latin-empire-v4.png',LAT,0.42)]
# Brittany/Poitou: tidak ada poligon terpisah Cliopatria 1204 -> tidak dikarang (Angevin mencakup Poitou/Anjou/Normandy)
arc_eng = [M(f'{MP}/mask-england.png',ENG,0.55), M(f'{MP}/mask-angevin.png',ANG,0.50),
           M(f'{MP}/mask-france2.png',FRA,0.50), M(f'{MP}/mask-flanders-1204.png',FLA,0.50,None,True)]
arc_ayy = [M(f'{MV}/mask-ayyubid-v4.png',AYY,0.55), M(f'{MP}/mask-jerusalem-1204.png',CRU,0.45),
           M(f'{MP}/mask-antioch-1204.png',CRU,0.45), M(f'{MP}/mask-tripoli-1204.png',CRU,0.45),
           M(f'{MV}/mask-byzantine-v4.png',BYZ,0.18)]
arc_ghu = [M(f'{MV}/mask-ghurid-dynasty-v4.png',GHU,0.55), M(f'{MV}/mask-khwarezmid-v4.png',KHW,0.22)]
arc_steppe = [M(f'{MV}/mask-mongol-empire-1206-v4.png',MON,0.55), M(f'{MV}/mask-western-xia-v4.png',XIA,0.28),
              M(f'{MV}/mask-great-jin-v4.png',JIN,0.28), M(f'{MV}/mask-khwarezmid-v4.png',KHW,0.22)]
arc_china = [M(f'{MV}/mask-song-v4.png',SONG,0.60), M(f'{MV}/mask-great-jin-v4.png',JIN,0.55),
             M(f'{MV}/mask-western-xia-v4.png',XIA,0.50), M(f'{MV}/mask-mongol-empire-1206-v4.png',MON,0.25)]
arc_alb = [M(f'{MP}/mask-toulouse.png',TOU,0.55), M(f'{MP}/mask-france2.png',FRA,0.45),
           M(f'{MP}/mask-papal.png',PAP,0.40), M(f'{MP}/mask-aragon-1212.png',ARA,0.40)]
arc_khw = [M(f'{MV}/mask-khwarezmid-v4.png',KHW,0.55,None,True), M(f'{MP}/mask-qara-khitai-1204.png',QAR,0.50),
           M(f'{MV}/mask-ghurid-dynasty-v4.png',GHU,0.22), M(f'{MV}/mask-mongol-empire-1206-v4.png',MON,0.22)]
arc_iberia = [M(f'{MP}/mask-almohad-1212.png',ALM,0.55,35.8), M(f'{MP}/mask-castile-1212.png',CAS,0.50),
              M(f'{MP}/mask-aragon-1212.png',ARA,0.50), M(f'{MP}/mask-navarre-1212.png',NAV,0.50),
              M(f'{MP}/mask-toulouse.png',TOU,0.25)]
all_arcs = arc_const + arc_eng + arc_ayy + arc_ghu + arc_steppe + arc_china + arc_alb + arc_khw + arc_iberia
wash = [[], arc_const, [(m, c, min(a, 0.30), h) for m, c, a, h in all_arcs], arc_eng, arc_ayy, arc_ghu,
        arc_steppe, arc_china, arc_alb, arc_khw, arc_iberia, [(m, c, min(a, 0.38), h) for m, c, a, h in all_arcs]]

def hatch_mask(m):
    yy, xx = np.mgrid[0:1440, 0:2560]
    return m * (((xx + yy) % 14) < 4).astype(np.float32)
def washed(specs, scale=1.0):
    img = base.copy()
    for m, c, a, h in specs:
        aa = (m * a * scale)[..., None]; img = img*(1-aa) + np.array(c, dtype=np.float32)*aa
        if h:
            ha = (hatch_mask(m) * 0.35 * scale)[..., None]
            img = img*(1-ha) + np.array((252,242,222), dtype=np.float32)*ha
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
states = [washed(w) for w in wash]
# P04 varian: Normandy beralih ke France (angevin di utara lat 48.5 -> biru France)
eng_lost = [arc_eng[0], arc_eng[2], arc_eng[3]]
_m = arc_eng[1][0].copy(); _m[:int(proj(0,48.5)[1]), :] = 0  # angevin selatan tetap
_n = arc_eng[1][0].copy(); _n[int(proj(0,48.5)[1]):, :] = 0  # utara = Normandia
state_eng_lost = washed([arc_eng[0], (_m, ANG, 0.50, False), (_n, FRA, 0.60, False), arc_eng[2], arc_eng[3]])

FD = f'{BASE}/peta/fonts'
def font(sz, bold=False):
    return ImageFont.truetype(f'{FD}/AlegreyaSans-Bold.ttf' if bold else f'{FD}/AlegreyaSans-Regular.ttf', int(sz))
sys.path.insert(0, f'{BASE}/segmen-01/final-v36/builder-beku')
from collage import paper_piece
def make_label(text, col):
    f = ImageFont.truetype(f'{FD}/AlegreyaSans-Bold.ttf', 15)  # ~14.625px em
    tmp = ImageDraw.Draw(Image.new('RGBA', (10, 10))); tw = int(tmp.textlength(text, font=f))
    isi = Image.new('RGBA', (tw+20, 23), (252,250,244,255)); dd = ImageDraw.Draw(isi)
    dd.rectangle([0,0,4,23], fill=col+(255,)); dd.text((9,3), text, font=f, fill=col+(255,))
    return paper_piece(isi, seed=abs(hash(text)) % 997, edge=4, jag=2.6, angle=-0.8)
def make_shield(col, col2=None):
    """Perisai heater datar opsi C, 26x32, pola belah dua bila col2."""
    im = Image.new('RGBA', (30, 36), (0,0,0,0)); d = ImageDraw.Draw(im)
    pts = [(3,2),(27,2),(27,16),(15,34),(3,16)]
    d.polygon(pts, fill=col+(255,), outline=(40,30,20,255))
    if col2: d.polygon([(15,2),(27,2),(27,16),(15,34)], fill=col2+(255,))
    d.line(pts+[pts[0]], fill=(40,30,20,255), width=2)
    return im

# per baris: kamera (lon,lat,zoom), label [(teks,lon,lat,warna,sisi)], perisai [(lon,lat,c1,c2)], caption panel
CAM = [(20,28,1.0),(21,42.3,3.4),(20,28,1.0),(-1,50.3,3.6),(32,31,3.2),(71,33,3.2),(107,47,2.8),
       (110,35,3.0),(2,45.5,4.0),(69,42,2.8),(-4,40.5,3.8),(35,32,1.0)]
LABELS = [
 [],
 [('CONSTANTINOPLE',28.97,41.0,BYZ,'R'),('VENICE',12.34,45.44,VEN,'L'),('BULGARIA',25.5,42.8,BUL,'R'),('GEORGIA',43.5,42.0,GEO,'R')],
 [],
 [('ENGLAND',-1.5,52.5,ENG,'L'),('NORMANDY',0.5,49.2,ANG,'R'),('FRANCE',2.35,48.85,FRA,'R')],
 [('EGYPT',31.2,29.9,AYY,'R'),('SYRIA',38,35,AYY,'R'),('CONSTANTINOPLE',28.97,41.0,BYZ,'R')],
 [('DELHI',77.2,28.6,GHU,'R'),('GHURID',65,34,GHU,'L')],
 [('TEMUJIN',110,48.5,MON,'R'),('THE STEPPE',100,50,MON,'L')],
 [('SONG',112,30,SONG,'R'),('JIN',116,39,JIN,'R'),('WESTERN XIA',106,38,XIA,'L')],
 [('SOUTHERN FRANCE',1.5,43.6,TOU,'R'),('THE CATHARS',2.2,43.2,TOU,'R')],
 [('KHWAREZM',60,41.5,KHW,'L'),('QARA KHITAI',80,43,QAR,'R')],
 [('ALMOHADS',-5,37.5,ALM,'R'),('CASTILE',-4,42,CAS,'L'),('ARAGON',0.5,41.5,ARA,'R')],
 [('CONSTANTINOPLE',28.97,41.0,BYZ,'R'),('ENGLAND',-1.5,52.5,ENG,'L'),('CHINA',112,32,SONG,'R')],
]
SHIELDS = [
 [], [(28.97,39.6,BYZ,None),(12.34,44.2,VEN,(252,242,222))], [],
 [(-2.5,53.5,ENG,(252,242,222)),(2.35,47.6,FRA,(240,200,60))],
 [(30,27.5,AYY,(40,40,40))], [(72,32,GHU,None)], [(102,45.5,MON,(252,242,222))],
 [(110,28.5,SONG,None),(114,40.5,JIN,(252,242,222))], [(3.5,44.5,TOU,None)],
 [(58,40,KHW,None),(82,44.5,QAR,None)], [(-6,36.8,ALM,None),(-4.5,41,CAS,(240,200,60))], [],
]
CAPTION = [None,'Constantinople · 1204',None,'John Lackland · 1199–1204','Ayyubid Egypt · c. 1200','Delhi · 1206',
           'Temujin · 1202–1206','Song and Jin · 1206','Southern France · 1209','Khwarezm · c. 1200','Iberia · 1195–1212',None]
label_cache = {}
def get_label(text, col):
    if text not in label_cache: label_cache[text] = make_label(text, col)
    return label_cache[text]

def smoother(t): return t*t*t*(t*(t*6-15)+10)
def clamp01(x): return min(max(x, 0), 1)
starts = [r['offset_lokal_dtk'] for r in rows]
def line_at(t):
    i = 0
    for j, s in enumerate(starts):
        if t >= s: i = j
    return i
def cam(t):
    li = line_at(t); lt = t - starts[li]
    if li == 0:  # zoom-out pelan Eurasia -> dunia
        u = smoother(clamp01(lt/4.0)); return 35-15*u, 35-7*u, math.exp(math.log(1.55)*(1-u))
    prev, cur = CAM[li-1], CAM[li]
    if lt < 1.4:  # fase 1: pan ke tengah event, zoom melonggar ke <=1.6 bila jauh
        u = smoother(lt/1.4); ztarget = min(prev[2], 1.6) if abs(cur[0]-prev[0]) > 25 else prev[2]
        return prev[0]+(cur[0]-prev[0])*u, prev[1]+(cur[1]-prev[1])*u, math.exp(math.log(prev[2])*(1-u)+math.log(ztarget)*u)
    if lt < 2.8:  # fase 2: zoom berjangkar titik event
        u = smoother((lt-1.4)/1.4); z0 = min(prev[2], 1.6) if abs(cur[0]-prev[0]) > 25 else prev[2]
        return cur[0], cur[1], math.exp(math.log(z0)*(1-u)+math.log(cur[2])*u)
    return cur

# subtitle cues maks 42 kar/baris, 2 baris
cues = []
for r in rows:
    words = r['teks'].split(); chunks = []; cur = ''
    for w in words:
        if len(cur)+len(w)+1 > 42 and cur: chunks.append(cur); cur = w
        else: cur = (cur+' '+w).strip()
    if cur: chunks.append(cur)
    pairs = [chunks[i:i+2] for i in range(0, len(chunks), 2)]
    total = sum(len(' '.join(p)) for p in pairs); t = r['offset_lokal_dtk']
    for p in pairs:
        d = r['vo']['durasi_dtk']*len(' '.join(p))/total; cues.append((t, min(t+d, DUR), p)); t += d

# panel stills Ken Burns
panels = {}
for i, r in enumerate(rows):
    f = r['still'].get('file')
    if f: panels[i] = Image.open(f'{BASE}/{f}').convert('RGB')
def panel_img(i, u):
    im = panels[i]; scale = 1.04 + 0.06*u  # zoom pelan
    w, h = int(im.width/scale), int(im.height/scale)
    x = (im.width-w)//2; y = (im.height-h)//2
    return im.crop((x, y, x+w, y+h)).resize((440, 248), Image.LANCZOS)

ROUTES = {  # baris: (waypoints jalur asli, mulai_rel, durasi, warna)
 1: ([(12.34,45.44),(13.6,44.9),(14.8,44.0),(15.6,43.2),(17.2,42.4),(18.6,41.2),(19.0,40.0),(19.2,38.6),(20.0,37.2),(21.4,36.2),(22.6,35.85),(23.9,36.55),(24.7,37.8),(25.4,38.9),(25.95,39.85),(26.35,40.15),(26.75,40.45),(27.6,40.75),(28.5,40.95),(28.97,41.0)], 2.9, 3.0, (200,60,40)),
 3: ([(2.35,48.85),(1.8,49.0),(1.2,49.2),(0.5,49.3),(0.1,49.44)], 11.5, 2.0, FRA),  # Paris->Rouen koridor Seine
 7: ([(114,32.5),(114.5,34),(115,36),(116,38)], 8.0, 2.5, SONG),  # Song menyerang Jin ke utara
 8: ([(2.35,48.85),(2.4,47.5),(2.3,46.0),(2.0,44.8),(1.6,43.8)], 4.5, 2.5, FRA),  # utara -> selatan Prancis
 10: ([(-4,41.5),(-4.2,40.0),(-4.5,38.8),(-5,37.8)], 9.0, 2.5, CAS),  # aliansi Kristen ke selatan vs Almohad
}
def draw_route(d, screen, wps, u, col):
    pp = [wps[0]] + wps + [wps[-1]]; ll = []
    for ii in range(1, len(pp)-2):
        for j in range(24):
            s = j/24; s2, s3 = s*s, s*s*s
            ll.append(tuple(0.5*((2*pp[ii][k])+(-pp[ii-1][k]+pp[ii+1][k])*s+(2*pp[ii-1][k]-5*pp[ii][k]+4*pp[ii+1][k]-pp[ii+2][k])*s2+(-pp[ii-1][k]+3*pp[ii][k]-3*pp[ii+1][k]+pp[ii+2][k])*s3) for k in range(2)))
    ll.append(wps[-1]); pts = [screen(lon, lat) for lon, lat in ll]
    n = max(3, int(len(pts)*u)); seg = pts[:n]
    def siluet(seg, w0, w1, head_l, head_w):
        L, R = [], []
        for i, (x, y) in enumerate(seg):
            x2, y2 = seg[min(i+1, len(seg)-1)]; x1, y1 = seg[max(i-1, 0)]
            dx, dy = x2-x1, y2-y1; m = math.hypot(dx, dy) or 1; nx, ny = -dy/m, dx/m
            w = (w0+(w1-w0)*i/(len(seg)-1))/2; L.append((x+nx*w, y+ny*w)); R.append((x-nx*w, y-ny*w))
        hx, hy = seg[-1]; px, py = seg[-2]; dx, dy = hx-px, hy-py; m = math.hypot(dx, dy) or 1; dx, dy = dx/m, dy/m; nx, ny = -dy, dx
        tip = (hx+dx*head_l, hy+dy*head_l)
        return L+[(hx+nx*head_w/2, hy+ny*head_w/2), tip, (hx-nx*head_w/2, hy-ny*head_w/2)]+R[::-1]
    if u > 0.02:
        d.polygon(siluet(seg, 7, 10, 26, 24), fill=(252,242,222,255))
        d.polygon(siluet(seg, 4.5, 7, 22, 18), fill=(60,40,25,255))
        d.polygon(siluet(seg, 2.5, 4.5, 18, 13), fill=col+(255,))

silent = '/tmp/render-prolog-silent.mp4'
proc = subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
                         '-an','-c:v','libx264','-pix_fmt','yuv420p','-crf','17','-preset','veryfast',silent],
                        stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
sheet_times = [starts[i] + rows[i]['vo']['durasi_dtk']*0.65 for i in range(12)]
frames = {}; crop_cache = {}
for i in range(N):
    t = i/FPS; li = line_at(t); lt = t - starts[li]
    lon, lat, zoom = cam(t); cx, cy = proj(lon, lat); vw = 2560/zoom; vh = vw*MH/MW
    x0 = min(max(cx-vw/2, 0), 2560-vw); y0 = min(max(cy-vh/2, 0), 1440-vh)
    def crop(im): return im.transform((MW, MH), Image.AFFINE, (vw/MW, 0, x0, 0, vh/MH, y0), resample=Image.BICUBIC)
    cur_state = states[li]
    if li == 3 and lt > 11.5:  # Normandy beralih saat "lost Normandy"
        cur_state = state_eng_lost
    blend_key = None
    if li > 0 and lt < 0.8: blend_key = ('in', li, round(lt/0.8,2))
    if li == 3 and 11.5 <= lt < 13.0: blend_key = ('lost', round((lt-11.5)/1.5,2))
    cache_key = (li, id(cur_state), round(x0,1), round(y0,1), round(vw,1), blend_key)
    if cache_key in crop_cache: mp = crop_cache[cache_key].copy()
    else:
        mp = crop(cur_state)
        if li > 0 and lt < 0.8:
            mp = Image.blend(crop(states[li-1]), mp, lt/0.8)
        if li == 3 and 11.5 <= lt < 13.0:
            mp = Image.blend(crop(states[3]), crop(state_eng_lost), (lt-11.5)/1.5)
        if len(crop_cache) > 400: crop_cache.clear()
        crop_cache[cache_key] = mp.copy()
    frame = Image.new('RGB', (W, H), (43,36,29)); frame.paste(mp, (0, 0)); d = ImageDraw.Draw(frame, 'RGBA')
    def screen(lon_, lat_):
        px, py = proj(lon_, lat_); return (px-x0)/vw*MW, (py-y0)/vh*MH
    if li in ROUTES:
        wps, r0, rd, col = ROUTES[li]
        if lt >= r0: draw_route(d, screen, wps, smoother(clamp01((lt-r0)/rd)), col)
    # perisai + pin + label (muncul sesudah kamera tiba)
    if lt > 2.6 or li == 0:
        for slon, slat, c1, c2 in SHIELDS[li]:
            sx, sy = screen(slon, slat)
            if 0 < sx < MW-30 and 0 < sy < MH-36:
                sh = make_shield(c1, c2); frame.paste(sh, (int(sx), int(sy)), sh)
        d = ImageDraw.Draw(frame, 'RGBA')
        for text, plon, plat, col, side in LABELS[li]:
            sx, sy = screen(plon, plat)
            if not (-40 < sx < MW+40 and -20 < sy < MH+20): continue
            age = lt - 2.6; r = 10 + 6*math.sin(min(max(age,0)*3, math.pi))
            d.ellipse([sx-r, sy-r, sx+r, sy+r], outline=(255,240,200,255), width=3)
            d.ellipse([sx-5, sy-5, sx+5, sy+5], fill=col+(255,), outline=(255,240,200,255), width=2)
            lab = get_label(text, col)
            pop = clamp01(age/0.18) if li else 1.0; sc = 0.7 + 0.3*(1-(1-pop)**3)
            if sc < 1: lab = lab.resize((int(lab.width*sc), int(lab.height*sc)), Image.LANCZOS)
            lx = int(sx+r+14) if side == 'R' else int(sx-r-14-lab.width)
            lx = min(max(lx, 4), MW-lab.width-4)
            dy = {'BULGARIA':-30,'GEORGIA':14,'VENICE':-22,'NORMANDY':-30,'FRANCE':20,'SYRIA':-28,'EGYPT':16,'SOUTHERN FRANCE':-30,'THE CATHARS':18,'ALMOHADS':18,'CASTILE':-12,'TEMUJIN':-6}.get(text,0)
            ly = int(min(max(sy-lab.height/2+dy, 4), MH-lab.height-4))
            frame.paste(lab, (lx, ly), lab); d = ImageDraw.Draw(frame, 'RGBA')
    # panel still
    if li in panels:
        pin_t, pout_t = (6.1 if li==1 else 3.2), min(rows[li]['vo']['durasi_dtk']-1.2, 11.0)
        if li == 3: pout_t = 11.0
        pu = 0
        if pin_t <= lt < pout_t: pu = clamp01((lt-pin_t)/0.5)
        elif pout_t <= lt < pout_t+0.5: pu = 1-clamp01((lt-pout_t)/0.5)
        if pu > 0:
            pxx, pyy = 24, int(MH-248-18+(1-pu)*30)
            fr = panel_img(li, clamp01((lt-pin_t)/max(pout_t-pin_t, 1))).convert('RGBA'); fr.putalpha(int(255*pu))
            frame.paste(fr, (pxx, pyy), fr); d = ImageDraw.Draw(frame, 'RGBA')
            d.rounded_rectangle([pxx,pyy,pxx+440,pyy+248], radius=10, outline=(120,95,60,255), width=3)
            d.rectangle([pxx,pyy+248-34,pxx+440,pyy+248], fill=(43,36,29,210))
            d.text((pxx+12,pyy+248-27), CAPTION[li], font=font(16, True), fill=(252,242,222,255))
            tw = d.textlength('AI generated imagery', font=font(12))
            d.text((pxx+440-tw-12,pyy+248-24), 'AI generated imagery', font=font(12), fill=(255,246,220,230))
    # tahun layar
    year = rows[li]['tahun_layar']
    d.rounded_rectangle([18,14,18+max(100, int(d.textlength(year, font=font(17,True)))+28),46], radius=6, fill=(74,63,50,235))
    tw = d.textlength(year, font=font(17, True))
    d.text((18+(max(100, int(tw)+28)-tw)/2, 20), year, font=font(17, True), fill=(252,242,222,255))
    # rel kanan v6.5 160px
    d.rectangle([MW,0,W,MH], fill=(84,74,62,255))
    d.text((MW+12,10), 'THE WORLD', font=font(13, True), fill=(252,242,222,255))
    d.text((MW+12,28), '1198–1215', font=font(11), fill=(252,242,222,220))
    d.line([MW+18,58,MW+18,520], fill=(210,195,170,180), width=1)
    names = ['World c. 1200','Constantinople','One fire','England','Egypt','Delhi','The steppe','China','Southern France','Khwarezm','Spain','1198–1215']
    for j in range(li+1):
        yy = 500-(li-j)*45
        if yy < 60: continue
        if j == li: d.rectangle([MW,yy-4,W,yy+40], fill=(178,74,32,255))
        d.ellipse([MW+13,yy+4,MW+23,yy+14], outline=(252,242,222,255), width=1)
        d.text((MW+30,yy), rows[j]['tahun_layar'], font=font(11, True), fill=(252,242,222,255))
        d.text((MW+30,yy+16), names[j], font=font(10), fill=(252,242,222,220))
    # subtitle maks 2 baris
    d.rectangle([0,MH,W,H], fill=(43,36,29,255))
    for a, b, ls in cues:
        if a <= t < b:
            f3 = font(22); y = MH+18 if len(ls) > 1 else MH+34
            for ln in ls:
                tw = d.textlength(ln, font=f3); d.text(((MW-tw)/2, y), ln, font=f3, fill=(255,250,235,255)); y += 28
    proc.stdin.write(frame.tobytes())
    for si, st in enumerate(sheet_times):
        if abs(t-st) < 0.5/FPS: frames[si] = frame.copy()
proc.stdin.close(); proc.wait()
sh = Image.new('RGB', (W//2*4, H//2*3), (43,36,29))
for j in range(12):
    if j in frames: sh.paste(frames[j].resize((W//2, H//2)), ((j%4)*W//2, (j//4)*H//2))
sh.save(f'{BASE}/perakitan-akhir/render-prolog-lembar-20261215.jpg', quality=90)

# audio: VO verbatim per offset + BGM rendah, loudnorm 2 lintasan
inputs, filters, labels = [], [], []
for idx, r in enumerate(rows):
    inputs += ['-i', f"{BASE}/{r['vo']['file']}"]; ms = int(r['offset_lokal_dtk']*1000)
    filters.append(f"[{idx+1}:a]aresample=48000,pan=stereo|c0=c0|c1=c0,adelay={ms}:all=1[vo{idx}]"); labels.append(f"[vo{idx}]")
inputs += ['-ss','4','-i', f'{BASE}/audio/masuk/1204_bgm02_the-pyre.mp3']
filters.append(f"[13:a]aresample=48000,volume=0.10,afade=t=in:st=0:d=1.2,afade=t=out:st={DUR-1.2:.2f}:d=1.2[bgm]"); labels.append("[bgm]")
mix = ''.join(labels) + f"amix=inputs=13:duration=longest:normalize=0,apad,atrim=0:{DUR:.3f}"
# lintasan 1 ukur
cmd = ['ffmpeg','-y','-i',silent]+inputs+['-filter_complex',';'.join(filters+[mix+',loudnorm=I=-16:TP=-2:LRA=11:print_format=json[a]']),
       '-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-t',f'{DUR:.3f}','/tmp/render-prolog-pass1.mp4']
res = subprocess.run(cmd, capture_output=True, text=True)
import re
m = re.search(r'\{\s*"input_i".*?\}', res.stderr, re.S)
meas = json.loads(m.group(0)) if m else {}
print('loudnorm pass1', meas)
ln = (f"loudnorm=I=-16:TP=-2:LRA=11:measured_I={meas.get('input_i','-16')}:measured_TP={meas.get('input_tp','-2')}"
      f":measured_LRA={meas.get('input_lra','11')}:measured_thresh={meas.get('input_thresh','-26')}"
      f":offset={meas.get('target_offset','0')}:linear=true,aresample=48000,alimiter=limit=0.79:level=false")
out = f'{BASE}/perakitan-akhir/render-prolog-20261215.mp4'
subprocess.run(['ffmpeg','-y','-i',silent]+inputs+['-filter_complex',';'.join(filters+[mix+','+ln+'[a]']),
                '-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-t',f'{DUR:.3f}',out], check=True)
print(out, DUR)
