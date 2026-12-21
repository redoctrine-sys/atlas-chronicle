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
