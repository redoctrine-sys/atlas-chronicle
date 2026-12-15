#!/usr/bin/env python3
"""Opsi logo kapal cog abad 12-13, cakram geometrik/perkamen satu keluarga.
A cog layar persegi+sterncastle (dipakai Seine v14), B cog salib besar+pennant,
C cog lambung+tiang layar tergulung, D nef lambung bulat haluan/buritan tinggi.
Uji ukuran cakram 96/64/44/32/24 px."""
import math, os
from PIL import Image, ImageDraw, ImageFont
IKON = os.path.dirname(os.path.abspath(__file__))
PAPER=(238,229,208); INK=(52,40,28); HALO=(244,236,216); BLUE=(34,74,168)
WINE=(128,26,46); CREAM=(246,239,222); GOLD=(232,190,90)
def font(sz, bold=False):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if bold else
              "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"]:
        try: return ImageFont.truetype(p, sz)
        except Exception: pass
    return ImageFont.load_default()

def cog(d,x,y,s,col,variant):
    c=col+(255,); col=CREAM  # siluet warna pihak di cakram perkamen, jahitan krem
    def hull(y0=7):
        d.polygon([(x-18*s,y+(y0-3)*s),(x-14*s,y+y0*s),(x+14*s,y+y0*s),(x+18*s,y+(y0-3)*s),
                   (x+12*s,y+(y0+6)*s),(x+5*s,y+(y0+8)*s),(x-5*s,y+(y0+8)*s),(x-12*s,y+(y0+6)*s)],fill=c)
    def sail(cross_w=2):
        d.polygon([(x-11*s,y-15*s),(x+13*s,y-15*s),(x+11*s,y+1*s),(x-9*s,y+1*s)],fill=c)
        if cross_w>=4:
            d.line([x+1*s,y-14*s,x+1*s,y+1*s],fill=col+(255,),width=max(1,round(cross_w*s)))
        d.line([x-10*s,y-7*s,x+12*s,y-7*s],fill=col+(255,),width=max(1,round(cross_w*s)))
        d.line([x-11*s,y-15*s,x+13*s,y-15*s],fill=c,width=max(2,round(3*s)))
        d.line([x+1*s,y-18*s,x+1*s,y+7*s],fill=c,width=max(2,round(3*s)))
    if variant=="A":
        sail(2)
        d.polygon([(x+1*s,y-18*s),(x+10*s,y-16*s),(x+1*s,y-14*s)],fill=GOLD+(255,))
        # sterncastle buritan kiri
        d.rectangle([x-17*s,y+1*s,x-12*s,y+8*s],fill=c)
        for mx in (-17,-14.5): d.rectangle([x+mx*s,y-3*s,x+(mx+2)*s,y+1*s],fill=c)
        hull(8)
    elif variant=="B":
        sail(4)
        d.polygon([(x+1*s,y-18*s),(x+12*s,y-15*s),(x+1*s,y-12*s)],fill=GOLD+(255,))
        hull(7)
    elif variant=="C":
        d.line([x,y-18*s,x,y+7*s],fill=c,width=max(2,round(3*s)))
        d.polygon([(x,y-18*s),(x+12*s,y-15*s),(x,y-12*s)],fill=GOLD+(255,))
        d.line([x-12*s,y-10*s,x+12*s,y-10*s],fill=c,width=max(2,round(5*s)))
        d.rectangle([x-17*s,y+1*s,x-12*s,y+8*s],fill=c)
        for mx in (-17,-14.5): d.rectangle([x+mx*s,y-3*s,x+(mx+2)*s,y+1*s],fill=c)
        hull(8)
    else:
        sail(2)
        d.polygon([(x-18*s,y-2*s),(x-13*s,y+3*s),(x-13*s,y+9*s),(x-18*s,y+9*s)],fill=c)
        d.polygon([(x+18*s,y-2*s),(x+13*s,y+3*s),(x+13*s,y+9*s),(x+18*s,y+9*s)],fill=c)
        hull(9)

def disc(d,x,y,diam,col,variant):
    r=diam/2; s=diam/44
    d.ellipse([x-r-2,y-r-2,x+r+2,y+r+2],fill=HALO+(255,))
    d.ellipse([x-r,y-r,x+r,y+r],fill=PAPER+(255,),outline=INK+(255,),width=max(2,round(3*s)))
    cog(d,x,y,s,col,variant)

SS=2; W,H=1280,720
img=Image.new("RGB",(W*SS,H*SS),PAPER); d=ImageDraw.Draw(img,"RGBA")
def S(v): return v*SS
d.rectangle([S(9),S(9),S(W-10),S(H-10)],outline=INK+(255,),width=S(3))
d.text((S(W/2),S(42)),"Opsi logo kapal cog abad 12–13 — cakram geometrik perkamen",
       font=font(S(30),True),fill=INK,anchor="mm")
opts=[("A","Cog layar persegi\n+ sterncastle (dipakai)"),("B","Cog salib besar\n+ pennant emas"),
      ("C","Cog layar tergulung\n+ sterncastle"),("D","Nef lambung bulat\nburitan/haluan tinggi")]
sizes=[96,64,44,32,24]
for i,(v,label) in enumerate(opts):
    cx=170+i*315
    d.text((S(cx),S(92)),v,font=font(S(34),True),fill=INK,anchor="mm")
    for j,lab in enumerate(label.split("\n")):
        d.text((S(cx),S(126+j*24)),lab,font=font(S(19)),fill=INK,anchor="mm")
    y=250
    for diam in sizes:
        disc(d,S(cx),S(y),S(diam),BLUE,v)
        d.text((S(cx+diam/2+34),S(y)),f"{diam}px",font=font(S(16)),fill=INK,anchor="lm")
        y+=diam+26
    # wine variant small check
    disc(d,S(cx-40),S(672),S(44),WINE,v)
    d.text((S(cx+8),S(672)),"wine",font=font(S(16)),fill=INK,anchor="lm")
img=img.resize((W,H),Image.LANCZOS)
out=os.path.join(IKON,"opsi-logo-kapal-cog.jpg"); img.save(out,quality=92); print(out)
