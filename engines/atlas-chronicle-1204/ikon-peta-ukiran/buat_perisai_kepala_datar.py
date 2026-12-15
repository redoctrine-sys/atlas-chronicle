"""Opsi C final Skipper: perisai heraldik DATAR 2D gaya ukiran/perkamen + nama menempel,
tanpa garis penunjuk, tanpa 3D (tanpa gradasi/bayangan/bevel), tanpa ortogonal
(sisi melengkung heater-shield, bukan kotak bersudut tegak).
Terapkan: Philip di lembar Seine v7 -> v8; Dandolo di frame Zara 2c (label+garis lama dihapus).
"""
from PIL import Image, ImageDraw, ImageFont
import numpy as np, os

BASE = '..'
FONTS = f'{BASE}/peta/fonts'
INK = (52, 40, 28); CREAM = (246, 238, 218); GOLD = (216, 164, 52)
AZURE = (38, 74, 138); VENRED = (152, 50, 36)
S = 4  # supersample

def font(px):
    return ImageFont.truetype(f'{FONTS}/AlegreyaSans-Bold.ttf', px * S)

def bez(p0, p1, p2, p3, n=40):
    t = np.linspace(0, 1, n)[:, None]
    p = (1-t)**3*np.array(p0) + 3*(1-t)**2*t*np.array(p1) + 3*(1-t)*t**2*np.array(p2) + t**3*np.array(p3)
    return [tuple(v) for v in p]

def shield_path(cx, top, w, h):
    """Heater shield melengkung: bahu membulat, sisi menyapu ke titik bawah."""
    hw = w / 2
    pts = []
    pts += bez((cx-hw, top+0.10*h), (cx-hw*0.55, top-0.02*h), (cx+hw*0.55, top-0.02*h), (cx+hw, top+0.10*h))  # tepi atas melengkung
    pts += bez((cx+hw, top+0.10*h), (cx+hw*1.02, top+0.48*h), (cx+hw*0.62, top+0.82*h), (cx, top+h))
    pts += bez((cx, top+h), (cx-hw*0.62, top+0.82*h), (cx-hw*1.02, top+0.48*h), (cx-hw, top+0.10*h))
    return pts

def fleur(d, cx, cy, s):
    """Fleur-de-lis datar emas, garis tinta tipis."""
    for dx, dy, rx, ry in [(0, -0.55, 0.34, 0.62), (-0.62, 0.05, 0.30, 0.52), (0.62, 0.05, 0.30, 0.52)]:
        d.ellipse([cx+(dx-rx)*s, cy+(dy-ry)*s, cx+(dx+rx)*s, cy+(dy+ry)*s], fill=GOLD, outline=INK, width=max(1, S//2))
    d.rectangle([cx-0.78*s, cy+0.52*s, cx+0.78*s, cy+0.78*s], fill=GOLD, outline=INK, width=max(1, S//2))
    d.polygon([(cx-0.34*s, cy+0.78*s), (cx+0.34*s, cy+0.78*s), (cx, cy+1.35*s)], fill=GOLD, outline=INK)

def lion(d, cx, cy, s):
    """Singa bersayap Venesia datar emas + buku krem (siluet profil, terbaca ukuran peta)."""
    # sayap melengkung berbulu garis ukiran
    wing = bez((cx-0.15*s, cy-0.15*s), (cx+0.55*s, cy-1.55*s), (cx+1.45*s, cy-1.35*s), (cx+1.25*s, cy+0.25*s), 24)
    wing += bez((cx+1.25*s, cy+0.25*s), (cx+0.75*s, cy-0.05*s), (cx+0.3*s, cy+0.05*s), (cx-0.15*s, cy-0.15*s), 16)
    d.polygon(wing, fill=GOLD, outline=INK)
    for k in range(3):
        d.line(bez((cx+0.05*s, cy-0.1*s), (cx+0.6*s, cy-(0.85-0.28*k)*s),
                   (cx+1.05*s, cy-(0.8-0.28*k)*s), (cx+1.18*s, cy-(0.15-0.2*k)*s), 16),
               fill=INK, width=max(1, S//2))
    # badan + ekor melengkung + kaki
    d.polygon([(cx-0.95*s, cy-0.35*s), (cx+0.75*s, cy-0.3*s), (cx+0.95*s, cy+0.35*s),
               (cx+0.55*s, cy+0.6*s), (cx-0.75*s, cy+0.6*s), (cx-1.05*s, cy+0.1*s)], fill=GOLD, outline=INK)
    d.line(bez((cx+0.9*s, cy+0.1*s), (cx+1.5*s, cy-0.15*s), (cx+1.45*s, cy-0.85*s), (cx+1.15*s, cy-0.95*s), 20),
           fill=GOLD, width=int(0.22*s))
    for dx in (-0.7, 0.55):
        d.polygon([(cx+dx*s, cy+0.5*s), (cx+(dx+0.3)*s, cy+0.5*s), (cx+(dx+0.3)*s, cy+1.15*s),
                   (cx+dx*s, cy+1.15*s)], fill=GOLD, outline=INK)
    # kepala profil + surai bergerigi
    mane = []
    for i in range(9):
        ang = i / 8 * 3.6 - 0.4
        r = 0.62 if i % 2 == 0 else 0.46
        mane.append((cx-0.95*s + r*s*np.cos(ang+2.6), cy-0.55*s + r*s*np.sin(ang+2.6)))
    d.polygon(mane, fill=GOLD, outline=INK)
    d.ellipse([cx-1.32*s, cy-0.92*s, cx-0.62*s, cy-0.22*s], fill=GOLD, outline=INK, width=max(1, S//2))
    d.ellipse([cx-1.18*s, cy-0.68*s, cx-1.06*s, cy-0.56*s], fill=INK)  # mata
    # buku di bawah kaki depan
    d.polygon([(cx-0.95*s, cy+0.95*s), (cx-0.1*s, cy+0.8*s), (cx-0.1*s, cy+1.35*s), (cx-0.95*s, cy+1.5*s)],
              fill=CREAM, outline=INK)

def draw_head(img, cx, top, name, kind, fill, plate_side=1):
    """Perisai datar 46x58 + pelat nama perkamen menempel di sisi, tanpa garis penunjuk."""
    big = img.convert('RGBA').resize((img.width*S, img.height*S), Image.LANCZOS)
    d = ImageDraw.Draw(big, 'RGBA')
    cx, top, w, h = cx*S, top*S, 46*S, 58*S
    pts = shield_path(cx, top, w, h)
    d.polygon(pts, fill=fill)                                   # isi DATAR, tanpa gradasi
    # arsir ukiran tipis di tepi bawah (tekstur, bukan bayangan 3D)
    mask = Image.new('L', big.size, 0); ImageDraw.Draw(mask).polygon(pts, fill=255)
    hatch = Image.new('RGBA', big.size, (0, 0, 0, 0)); hd = ImageDraw.Draw(hatch)
    for i in range(-6, 14):
        x = cx - w/2 + i*7*S
        hd.line([x, top+h*0.55, x-14*S, top+h], fill=INK+(46,), width=S)
    hatch.putalpha(np.minimum(np.array(hatch.split()[3]), np.array(mask)).astype('uint8')
                   if False else Image.fromarray(np.minimum(np.array(hatch.split()[3]), np.array(mask))))
    big.alpha_composite(hatch); d = ImageDraw.Draw(big, 'RGBA')
    d.line(pts + [pts[0]], fill=INK, width=2*S, joint='curve')  # garis tinta luar
    inner = shield_path(cx, top+5*S, w-10*S, h-11*S)
    d.line(inner + [inner[0]], fill=CREAM+(220,), width=S, joint='curve')  # garis dalam perkamen
    (fleur if kind == 'fr' else lion)(d, cx, top+h*0.42, 11*S)
    # pelat nama menempel (overlap tepi perisai 4px, tanpa garis)
    f = font(19); tw = d.textlength(name, font=f)
    pw, ph = tw + 24*S, 32*S
    px = cx + plate_side*(w/2 - 4*S) if plate_side > 0 else cx - w/2 + 4*S - pw
    py = top + 8*S
    d.rounded_rectangle([px, py, px+pw, py+ph], 5*S, fill=CREAM, outline=INK, width=2*S)
    d.text((px+pw/2, py+ph/2), name, font=f, fill=INK, anchor='mm')
    return big.resize(img.size, Image.LANCZOS).convert('RGB')

def erase_old_zara(img):
    """Hapus label Dandolo lama + garis penunjuk + ikon lama via difusi tetangga."""
    a = np.array(img).astype(np.float32)
    mask = np.zeros(a.shape[:2], bool)
    mask[210:252, 200:414] = True      # pelat nama lama
    mask[145:216, 314:350] = True      # garis penunjuk
    mask[244:302, 260:322] = True      # ikon lama di Italia
    # piksel tepi pelat/ikon lama (oranye jenuh + hitam) jangan jadi sumber difusi
    sub = a[140:312, 190:432]
    bad = ((sub[..., 0] > 140) & (sub[..., 1] < 150) & (sub[..., 2] < 90)) | (sub.mean(2) < 75)
    for _ in range(3):
        bad = bad | np.roll(bad, 1, 0) | np.roll(bad, -1, 0) | np.roll(bad, 1, 1) | np.roll(bad, -1, 1)
    mask[140:312, 190:432] |= bad
    known = ~mask
    for _ in range(600):
        acc = np.zeros_like(a); cnt = np.zeros(a.shape[:2], np.float32)
        for dy, dx in [(1,0),(-1,0),(0,1),(0,-1)]:
            sh = np.roll(a, (dy, dx), (0, 1)); sk = np.roll(known, (dy, dx), (0, 1))
            acc += sh * sk[..., None]; cnt += sk
        upd = mask & (cnt > 0)
        a[upd] = acc[upd] / cnt[upd][:, None]
        known |= upd
        if known.all(): break
    return Image.fromarray(a.astype('uint8'))

# --- Seine: Philip di atas blok pasukan, pelat ke kanan (ruang kosong tenggara Gaillard) ---
seine = Image.open(f'{BASE}/ikon-peta-ukiran/lembar-seine-v7-perkamen.jpg').convert('RGB')
out = draw_head(seine, cx=806, top=372, name='Philip', kind='fr', fill=AZURE)
out.save(f'{BASE}/ikon-peta-ukiran/lembar-seine-v8-perisai-kepala.jpg', quality=92)
print('seine v8', out.size)

# --- Zara: Dandolo menempel di kepala panah armada, pelat ke kanan ---
zara = Image.open(f'{BASE}/uji90-aset-20261213/frame-tahap2c-05-panah-zara-april1203.png').convert('RGB')
zara = erase_old_zara(zara)
out = draw_head(zara, cx=352, top=96, name='Dandolo of Venice', kind='ve', fill=VENRED)
out.save(f'{BASE}/ikon-peta-ukiran/frame-zara-perisai-kepala.jpg', quality=92)
print('zara', out.size)
