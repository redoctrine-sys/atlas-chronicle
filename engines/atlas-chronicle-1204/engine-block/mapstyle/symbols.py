"""Illustrative symbol kit for the war map (Meadow / Quebec visual language). Pure vector drawing, no external art."""
import math, numpy as np
from PIL import ImageDraw

def rot_rect(cx, cy, length, thick, ang):
    c, s = math.cos(ang), math.sin(ang)
    return [(cx + u * c - v * s, cy + u * s + v * c) for u, v in ((-length / 2, -thick / 2), (length / 2, -thick / 2), (length / 2, thick / 2), (-length / 2, thick / 2))]

def draw_block(d, cx, cy, length, thick, ang, fill, edge, cols, rows, S, rank=None):
    """Platoon block = grid of SEPARATE small squares with gaps, the whole grid oriented along the front."""
    c, s = math.cos(ang), math.sin(ang)
    gap = 3.2 * S
    cw, ch = length / cols, thick / rows
    for i in range(cols):
        for j in range(rows):
            u = -length / 2 + cw * (i + .5); v = -thick / 2 + ch * (j + .5)
            x, y = cx + u * c - v * s, cy + u * s + v * c
            pts = rot_rect(x, y, cw - gap, ch - gap, ang)
            d.polygon(pts, fill=fill, outline=edge)
    return rot_rect(cx, cy, length, thick, ang)

# Ikon pasukan ep2+ TERKUNCI (Skipper 2026-12-21 17:45 "Pasukan ingin kuganti
# pakai banner seperti banner merah ini bentuknya", 17:47 "Aki suka no 3"):
# banner tegak bentuk banner merah reference + shield kecil di kain.
# Power/logo negara tidak diganti glyph ini. Tanpa style.pasukan jalur ep1 persis.
BANNER_GOLD = (201, 162, 39); BANNER_PAPER = (246, 239, 222)

def draw_banner(d, x, y, col, w, h, alpha=255, charge='cross'):
    """Banner varian 3: tiang, palang atas, finial emas, kain vertikal warna
    faksi takik ekor burung, shield kecil kertas berlis emas di kain.
    (x, y) = alas tiang; w/h px kanvas gambar (acuan uji w=38 h=104 skala 2x).
    Mengembalikan kotak (x0, y0, x1, y1) yang ditempati banner.
    charge='cross' hanya kekuasaan Kristen terverifikasi (default lama
    ep1/war); charge=None = shield kain POLOS (aturan shield negara
    Skipper 2026-12-22 21:52, mis. banner Mongols tactical Baghdad)."""
    col = tuple(col[:3]); sx, sy = w / 38.0, h / 104.0
    a = lambda v: int(v * alpha / 255)
    d.ellipse([x - w * 0.45, y - 3 * sy, x + w * 1.15, y + 5 * sy], fill=(60, 45, 30, a(70)))
    top = y - h
    cloth = [(x + 3 * sx, top + 6 * sy), (x + 3 * sx + w, top + 6 * sy),
             (x + 3 * sx + w - 3 * sx, top + h * 0.55), (x + 3 * sx + w, top + h - 8 * sy),
             (x + 3 * sx + w / 2, top + h - 18 * sy), (x + 3 * sx, top + h - 8 * sy)]
    d.polygon(cloth, fill=col + (alpha,), outline=(40, 30, 20, alpha))
    dark = tuple(max(0, c - 42) for c in col); lite = tuple(min(255, c + 34) for c in col)
    for t, c in ((0.3, dark), (0.62, lite)):   # lipatan kain vertikal
        fx = x + 3 * sx + w * t
        d.line([fx, top + 9 * sy, fx - 2 * sx, top + h - 16 * sy], fill=c + (a(200),), width=max(1, round(3 * sx)))
    d.line([x + 3 * sx, top + 6 * sy, x + 3 * sx + w, top + 6 * sy], fill=BANNER_GOLD + (alpha,), width=max(1, round(3 * sx)))
    cx, cy, sw, shh = x + 3 * sx + w / 2, top + h * 0.42, w * 0.52, h * 0.34   # shield kecil di kain
    shield = [(cx - sw / 2, cy - shh / 2), (cx + sw / 2, cy - shh / 2),
              (cx + sw / 2, cy + shh * 0.12), (cx, cy + shh / 2), (cx - sw / 2, cy + shh * 0.12)]
    d.polygon(shield, fill=BANNER_PAPER + (alpha,), outline=BANNER_GOLD + (alpha,))
    if charge == 'cross':
        d.line([cx, cy - shh / 2 + 4 * sy, cx, cy + shh / 2 - 6 * sy], fill=col + (alpha,), width=max(1, round(4 * sx)))
        d.line([cx - sw / 2 + 4 * sx, cy - shh * 0.12, cx + sw / 2 - 4 * sx, cy - shh * 0.12],
               fill=col + (alpha,), width=max(1, round(4 * sx)))
    d.line([x, y, x, top], fill=(52, 40, 28, alpha), width=max(1, round(5 * sx)))   # tiang
    d.line([x - 7 * sx, top + 5 * sy, x + 3 * sx + w + 5 * sx, top + 5 * sy],
           fill=(52, 40, 28, alpha), width=max(1, round(4 * sx)))                  # palang atas
    d.ellipse([x - 5 * sx, top - 11 * sy, x + 5 * sx, top - 1 * sy],
              fill=BANNER_GOLD + (alpha,), outline=(40, 30, 20, alpha))            # finial emas
    d.ellipse([x - 6 * sx, y - 3 * sy, x + 6 * sx, y + 3 * sy], fill=(90, 74, 52, alpha))
    return (x - 7 * sx, top - 11 * sy, x + 3 * sx + w + 5 * sx, y + 5 * sy)

# Skala banner region nomor 3 TERKUNCI (Skipper 2026-12-21 19:06
# simbol pasukan/banner lebih kecil; 19:11 "Ini nomor 3"), lalu
# dikecilkan lagi nomor 2 TERKUNCI (19:23 "logo pasukan
# kecilkan lagi", 19:27 "Yang ini opsi nomor 2" contact-sheet-
# banner-shield-naik): banner region 0,65x -> 0,52x. War tetap
# 1,0x (skala war ditunda Skipper 18:18).
BANNER_SKALA_REGION = 0.52


def banner_size(length_px, unit_px, skala=1.0):
    """Ukuran banner dari panjang blok pasukan: kain sempit supaya tidak
    menutupi titik kontak (alasan varian 3 dipilih atas standar lebar).
    skala=0,52 untuk banner region ep2+ terkunci; war 1,0."""
    w = max(18 * unit_px, min(30 * unit_px, length_px * 0.35)) * skala
    return w, w * 104.0 / 38.0


def banner_size_region(unit_px, skala_level=0.75):
    """Banner pasukan region ep2+: lebar acuan 30 unit x skala level
    region 0,75x x skala banner nomor 2 0,52x (contact sheet
    banner-shield-naik panel 2)."""
    w = 30 * unit_px * skala_level * BANNER_SKALA_REGION
    return w, w * 104.0 / 38.0

def tree(d, x, y, r, S):
    d.ellipse([x - r * .9, y + r * .55, x + r * 1.1, y + r * 1.05], fill=(40, 40, 30, 60))
    d.rectangle([x - r * .12, y + r * .3, x + r * .12, y + r * .9], fill=(86, 64, 44, 255))
    d.ellipse([x - r, y - r, x + r, y + r * .75], fill=(78, 104, 58, 255), outline=(44, 62, 36, 255))
    d.ellipse([x - r * .62, y - r * .78, x + r * .1, y - r * .1], fill=(116, 140, 82, 255))

def tree_cluster(d, x, y, rng, S, n=None, spread=15):
    n = n or int(rng.integers(3, 8))
    for k in sorted(range(n), key=lambda _: rng.random()):
        ox, oy = rng.normal(0, spread * S * .5), rng.normal(0, spread * S * .4)
        tree(d, x + ox, y + oy, float(rng.uniform(5, 8.5)) * S, S)

def rock_cluster(d, x, y, rng, S):
    for _ in range(int(rng.integers(3, 6))):
        ox, oy = rng.normal(0, 7 * S), rng.normal(0, 4 * S); r = float(rng.uniform(3, 6)) * S
        pts = [(x + ox + r * math.cos(a) * rng.uniform(.8, 1.15), y + oy + r * .75 * math.sin(a) * rng.uniform(.8, 1.15)) for a in np.linspace(0, 6.28, 7)[:-1]]
        d.polygon(pts, fill=(158, 150, 138, 255), outline=(78, 68, 58, 255))
        d.line([(x + ox - r * .4, y + oy - r * .3), (x + ox + r * .2, y + oy - r * .45)], fill=(214, 208, 196, 255), width=max(1, S))

def hachure(d, x, y, dx, dy, length, S):
    d.line([(x, y), (x + dx * length, y + dy * length)], fill=(104, 84, 60, 150), width=max(1, S))

def tuft(d, x, y, S):
    for a in (-0.5, 0, 0.5):
        d.line([(x, y), (x + math.sin(a) * 5 * S, y - math.cos(a) * 6 * S)], fill=(88, 120, 60, 210), width=max(1, S))

def house(d, x, y, s, S, roof=(150, 70, 56, 255)):
    w, h = s, s * .62
    d.rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], fill=(226, 212, 182, 255), outline=(70, 54, 40, 255))
    d.polygon([(x - w * .62, y - h / 2), (x + w * .62, y - h / 2), (x, y - h / 2 - s * .55)], fill=roof, outline=(70, 54, 40, 255))

def church(d, x, y, s, S):
    house(d, x, y, s * 1.2, S, roof=(120, 60, 52, 255))
    d.rectangle([x + s * .45, y - s * .9, x + s * .85, y - s * .1], fill=(226, 212, 182, 255), outline=(70, 54, 40, 255))
    d.polygon([(x + s * .38, y - s * .9), (x + s * .92, y - s * .9), (x + s * .65, y - s * 1.7)], fill=(120, 60, 52, 255), outline=(70, 54, 40, 255))

def castle_illus(d, cx, cy, w, S, flag=(128, 38, 48, 255)):
    st, ln = (214, 200, 168, 255), (66, 50, 38, 255)
    d.ellipse([cx - w * .62, cy + w * .16, cx + w * .62, cy + w * .36], fill=(40, 30, 20, 70))
    d.rectangle([cx - w * .48, cy - w * .02, cx + w * .48, cy + w * .26], fill=st, outline=ln, width=2 * S)
    for i in range(9):
        x0 = cx - w * .48 + i * w * .96 / 9
        d.rectangle([x0, cy - w * .07, x0 + w * .96 / 18, cy - w * .02], fill=st, outline=ln)
    for sx in (-1, 1):
        tx = cx + sx * w * .42
        d.rectangle([tx - w * .1, cy - w * .14, tx + w * .1, cy + w * .26], fill=st, outline=ln, width=2 * S)
        d.polygon([(tx - w * .13, cy - w * .14), (tx + w * .13, cy - w * .14), (tx, cy - w * .34)], fill=(150, 70, 56, 255), outline=ln)
    d.rectangle([cx - w * .17, cy - w * .36, cx + w * .17, cy + w * .04], fill=st, outline=ln, width=2 * S)
    for i in range(4):
        x0 = cx - w * .17 + i * w * .34 / 4
        d.rectangle([x0, cy - w * .41, x0 + w * .34 / 8, cy - w * .36], fill=st, outline=ln)
    d.rectangle([cx - w * .03, cy - w * .26, cx + w * .03, cy - w * .16], fill=ln)
    d.rectangle([cx - w * .07, cy + w * .09, cx + w * .07, cy + w * .26], fill=ln)
    d.line([cx, cy - w * .41, cx, cy - w * .62], fill=ln, width=2 * S)
    d.polygon([(cx, cy - w * .62), (cx + w * .22, cy - w * .55), (cx, cy - w * .48)], fill=flag, outline=ln)
