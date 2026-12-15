from PIL import Image, ImageDraw, ImageFont
import os
BASE='..'
seine=Image.open(f'{BASE}/ikon-peta-ukiran/lembar-seine-v7-perkamen.jpg').convert('RGB')
zara=Image.open(f'{BASE}/uji90-aset-20261213/frame-tahap2c-05-panah-zara-april1203.png').convert('RGB')
# crops + anchor in original coords
SC=(610,225,1130,655); SA=(838,448)
ZC=(130,0,660,185); ZA=(338,142)
# hapus sisa garis penunjuk lama di latar Zara
zd=ImageDraw.Draw(zara); zd.line([322,148,308,185],fill=(238,229,208),width=12)
W,H=1600,1420
sheet=Image.new('RGB',(W,H),(238,229,208)); d=ImageDraw.Draw(sheet)
def font(s,bold=False):
    p='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    return ImageFont.truetype(p,s)
INK=(52,40,28); CREAM=(246,238,218); GOLD=(245,190,50); BLUE=(35,75,160); TERRA=(178,74,42)
d.text((40,22),'Opsi simbol kepala pasukan / tokoh — tanpa garis penunjuk',font=font(34,True),fill=INK)
opts=[('A','Bendera heraldik kecil meruncing + nama menempel'),
('B','Nama saja (pelat)'),('C','Perisai heraldik + nama'),('D','Segel / stempel pihak + nama')]
def panel(img,crop,anchor,box):
    x0,y0,x1,y1=box; c=img.crop(crop).resize((x1-x0,y1-y0),Image.LANCZOS)
    sheet.paste(c,(x0,y0)); d.rectangle(box,outline=INK,width=2)
    ax=x0+(anchor[0]-crop[0])*(x1-x0)/(crop[2]-crop[0]); ay=y0+(anchor[1]-crop[1])*(y1-y0)/(crop[3]-crop[1])
    return ax,ay
def plate(x,y,text,accent):
    f=font(21,True); tw=d.textlength(text,font=f); w=tw+22; h=34
    d.rounded_rectangle([x,y,x+w,y+h],6,fill=(38,30,22),outline=GOLD,width=2)
    d.rectangle([x,y+h-5,x+w,y+h],fill=accent)
    d.text((x+11,y+5),text,font=f,fill=CREAM); return w
def fleur(cx,cy,s,col=GOLD):
    for dx,dy in [(0,-s),( -s*.75,s*.25),(s*.75,s*.25)]:
        d.ellipse([cx+dx-s*.42,cy+dy-s*.75,cx+dx+s*.42,cy+dy+s*.75],fill=col)
    d.rectangle([cx-s*.8,cy+s*.75,cx+s*.8,cy+s*1.05],fill=col)
    d.polygon([(cx-s*.35,cy+s*1.05),(cx+s*.35,cy+s*1.05),(cx,cy+s*1.7)],fill=col)
def lion(cx,cy,s):
    d.ellipse([cx-s,cy-s*.7,cx+s,cy+s*.7],fill=GOLD)
    d.polygon([(cx,cy-s*.4),(cx+s*1.8,cy-s*1.7),(cx+s*1.5,cy+s*.2)],fill=GOLD)
    d.rectangle([cx-s*.55,cy+s*.75,cx+s*.55,cy+s*1.25],fill=CREAM,outline=INK)
def emblem(kind,cx,cy,s):
    (fleur if kind=='fr' else lion)(cx,cy,s)
def symbol(opt,ax,ay,name,kind,accent):
    # anchor dot = exact position, symbol sits directly on/above it, no leader line
    if opt=='A':
        d.line([ax,ay,ax,ay-74],fill=INK,width=4)
        d.polygon([(ax,ay-74),(ax+52,ay-60),(ax,ay-42)],fill=accent,outline=INK)
        emblem(kind,ax+17,ay-60,7)
        plate(ax+8,ay-112,name,accent)
    elif opt=='B':
        plate(ax-10,ay-48,name,accent)
        d.ellipse([ax-6,ay-6,ax+6,ay+6],fill=accent,outline=CREAM,width=2)
    elif opt=='C':
        x,y=ax-24,ay-78
        d.polygon([(x,y),(x+48,y),(x+48,y+38),(ax,ay-8),(x,y+38)],fill=accent,outline=INK)
        d.line([(x,y),(x+48,y),(x+48,y+38),(ax,ay-8),(x,y+38),(x,y)],fill=GOLD,width=3)
        emblem(kind,ax,ay-52,10)
        plate(ax+30,ay-72,name,accent)
    else:
        r=27
        d.ellipse([ax-r,ay-78,ax+r,ay-78+2*r],fill=accent,outline=GOLD,width=4)
        d.ellipse([ax-r+6,ay-72,ax+r-6,ay-72+2*r-12],outline=CREAM,width=2)
        emblem(kind,ax,ay-54,9)
        plate(ax+34,ay-70,name,accent)
    d.ellipse([ax-5,ay-5,ax+5,ay+5],fill=INK,outline=CREAM,width=2)
for i,(code,title) in enumerate(opts):
    y=78+i*322
    d.rectangle([30,y,1570,y+300],fill=(246,238,218),outline=INK,width=2)
    d.text((48,y+12),f'{code}. {title}',font=font(25,True),fill=INK)
    ax,ay=panel(seine,SC,SA,(48,y+52,788,y+288)); symbol(code,ax,ay,'Philip','fr',BLUE)
    ax,ay=panel(zara,ZC,ZA,(812,y+52,1552,y+288)); symbol(code,ax,ay,'Dandolo of Venice','ve',TERRA)
d.rectangle([30,1372,1570,1406],fill=(38,30,22))
d.text((48,1379),'Rekomendasi: A — terbaca sebagai pasukan bergerak, nama menempel, tanpa garis.',font=font(22,True),fill=CREAM)
out=f'{BASE}/ikon-peta-ukiran/opsi-simbol-kepala-pasukan.jpg'
sheet.save(out,quality=92); print(out,sheet.size)
