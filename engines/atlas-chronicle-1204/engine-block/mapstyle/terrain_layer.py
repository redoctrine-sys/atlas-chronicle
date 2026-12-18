"""Draf lapisan gambar medan peta perang (M5, 2026-12-17) — BELUM disambung ke render.

Membaca data-medan-war/blokNN.geojson (jalan/hutan/bukit/jembatan bersumber)
dan menggambarnya di atas peta perang v18: jalan = garis sepia putus-putus
berbingkai, hutan = wash hijau + glyph pohon, bukit = label halo di atas DEM,
jembatan = garis papan melintasi sungai. Fitur ber-certainty tidak pasti
digambar lebih transparan. Sejak keputusan Skipper 2026-12-18: fitur belum pasti
nonaktif (aktif=False), tanpa tanda (?) di layar, dan hanya fitur yang
mempengaruhi cerita tampil utama, fitur lain latar lebih tenang
(koreksi Skipper 2026-12-18: landscape selalu ada).

Hook di block_engine.py default MATI (style.terrain_layer di config);
Code menilai dan menyambungnya sesudah render final prolog + Blok 1.
"""
import json, math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont

INK = (52, 40, 30); SEPIA = (110, 90, 68); PAPER = (241, 236, 225)
ROAD = (122, 94, 58); FOREST = (74, 110, 62); BRIDGE = (96, 64, 36)
MARSH = (86, 128, 110); HILL = (128, 96, 62)

def load_features(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f).get('features', [])

def _font(fonts_dir, size, italic=False):
    if fonts_dir:
        for name in (('Alegreya-Italic-VF.ttf' if italic else 'Alegreya-VF.ttf'),
                     'AlegreyaSC-Bold.ttf'):
            p = os.path.join(fonts_dir, name)
            if os.path.exists(p):
                try:
                    f = ImageFont.truetype(p, int(size))
                    f.set_variation_by_name('Italic' if italic else 'Bold')
                    return f
                except Exception:
                    return ImageFont.truetype(p, int(size))
    return ImageFont.load_default()

def _uncertain(props):
    c = (props.get('certainty') or '').lower()
    return 'tidak pasti' in c or 'rekonstruksi' in c  # garis skematis rute pasti bukan tidak pasti

def _label(d, xy, text, fonts_dir, size, color=INK, avoid=(), pins=(), frame=None):
    if _in_boxes(xy[0], xy[1], avoid, pad=size) or any((xy[0]-px)**2+(xy[1]-py)**2 < (size*1.6)**2 for px, py in pins or []): return
    f = _font(fonts_dir, size, italic=True)
    if frame:  # jepit label agar utuh di dalam frame (temuan Code B10-03 'Road to Rou')
        tw = d.textlength(text, font=f); x, y = xy
        x = min(max(x, tw/2 + 4), frame[0] - tw/2 - 4)
        y = min(max(y, size*0.7), frame[1] - size*0.7)
        xy = (x, y)
    d.text(xy, text, font=f, fill=color + (255,), anchor='mm',
           stroke_width=max(1, int(size / 9)), stroke_fill=PAPER + (230,))

def _tree(d, x, y, r, alpha):
    d.polygon([(x, y - r), (x - r * 0.7, y + r * 0.6), (x + r * 0.7, y + r * 0.6)],
              fill=FOREST + (alpha,), outline=(46, 74, 40, alpha))
    d.line([(x, y + r * 0.6), (x, y + r)], fill=(80, 58, 36, alpha), width=max(1, int(r / 4)))

def _in_boxes(x, y, boxes, pad=0):
    return any(b[0]-pad <= x <= b[2]+pad and b[1]-pad <= y <= b[3]+pad for b in boxes or [])

def draw(img_rgb, proj, features, fonts_dir=None, scale=1.0, avoid=(), pins=()):
    """img_rgb: numpy HxWx3 atau PIL RGB. proj(lon,lat)->(x,y).
    avoid: kotak (x0,y0,x1,y1) tag/pasukan yang tidak boleh ditimpa label/poligon;
    jalan berhenti di tepi kotak. pins: titik (x,y) pin yang tidak boleh ditimpa.
    Fitur aktif=False tidak digambar. Tanpa tanda (?) di layar (keputusan Skipper
    2026-12-18); hanya fitur yang mempengaruhi cerita yang aktif di data."""
    base = Image.fromarray(np.asarray(img_rgb).astype(np.uint8)).convert('RGBA') \
        if not isinstance(img_rgb, Image.Image) else img_rgb.convert('RGBA').copy()
    W, H = base.size; S = scale
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    rnd = random.Random(1204)  # deterministik: frame sama tiap render
    for feat in features:
        p = feat.get('properties', {}); g = feat.get('geometry') or {}
        if p.get('aktif') is False: continue
        jenis = p.get('jenis'); unc = _uncertain(p)
        alpha = 225 if p.get('tingkat_tampilan') == 'utama' else (110 if p.get('tingkat_tampilan') == 'latar' else (150 if unc else 225))
        coords = g.get('coordinates') or []
        if g.get('type') == 'Polygon':
            rings = [[proj(lo, la) for lo, la in ring] for ring in coords]
            warna = MARSH if jenis == 'rawa' else FOREST
            for ring in rings:
                d.polygon(ring, fill=warna + (110 if jenis == 'rawa' else (70 if unc else 120),),
                          outline=warna + (alpha,), width=max(2, int(2 * S)))
            if rings:
                xs = [q[0] for q in rings[0]]; ys = [q[1] for q in rings[0]]
                for _ in range(90):  # glyph pohon tersebar di dalam poligon (uji titik kasar bbox)
                    x = rnd.uniform(min(xs), max(xs)); y = rnd.uniform(min(ys), max(ys))
                    if (lay.getpixel((int(x), int(y)))[3] > 0) if 0 <= x < W and 0 <= y < H else False:
                        if jenis == 'rawa':  # rumpun gelagah: tiga garis tegak + air
                            for dx in (-4, 0, 4):
                                d.line([(x + dx * S, y + 6 * S), (x + dx * S, y - 7 * S)], fill=MARSH + (alpha,), width=max(1, int(1.8 * S)))
                            d.line([(x - 8 * S, y + 8 * S), (x + 8 * S, y + 8 * S)], fill=(90, 130, 160, alpha), width=max(1, int(1.6 * S)))
                        else:
                            _tree(d, x, y, rnd.uniform(9, 15) * S, alpha)
                _label(d, (sum(xs) / len(xs), sum(ys) / len(ys)),
                       p.get('label_en') or p.get('nama', '').split('(')[0].strip(),
                       fonts_dir, 17 * S, avoid=avoid, pins=pins, frame=(W, H))
        elif g.get('type') in ('LineString', 'MultiLineString'):
            lines = [coords] if g['type'] == 'LineString' else coords
            for line in lines:
                pts = [proj(lo, la) for lo, la in line]
                if len(pts) < 2: continue
                if jenis == 'jembatan':
                    d.line(pts, fill=BRIDGE + (alpha,), width=max(2, int(5 * S)))
                    for i in range(len(pts) - 1):  # papan melintang
                        (x1, y1), (x2, y2) = pts[i], pts[i + 1]
                        n = max(2, int(math.hypot(x2 - x1, y2 - y1) / (9 * S)))
                        for k in range(n + 1):
                            t = k / n; x = x1 + (x2 - x1) * t; y = y1 + (y2 - y1) * t
                            d.line([(x - 5 * S, y), (x + 5 * S, y)], fill=INK + (alpha,),
                                   width=max(1, int(1.6 * S)))
                elif jenis == 'bukit':  # punggung bukit/tebing: garis punggung + arsir lereng
                    d.line(pts, fill=HILL + (alpha,), width=max(3, int(4 * S)))
                    for i in range(len(pts) - 1):
                        (x1, y1), (x2, y2) = pts[i], pts[i + 1]
                        seg = math.hypot(x2 - x1, y2 - y1); nx, ny = -(y2 - y1) / seg, (x2 - x1) / seg
                        t = 6 * S
                        while t < seg:
                            x = x1 + (x2 - x1) * t / seg; y = y1 + (y2 - y1) * t / seg
                            for sgn in (1, -1):
                                d.line([(x, y), (x + nx * 13 * S * sgn, y + ny * 13 * S * sgn)], fill=HILL + (alpha,), width=max(2, int(2.2 * S)))
                            t += 13 * S
                else:  # jalan: bingkai terang + garis sepia putus-putus
                    d.line(pts, fill=PAPER + (170,), width=max(3, int(7 * S)))
                    for i in range(len(pts) - 1):
                        (x1, y1), (x2, y2) = pts[i], pts[i + 1]
                        seg = math.hypot(x2 - x1, y2 - y1); dash = 11 * S; t = 0.0
                        while t < seg:
                            t2 = min(seg, t + dash * 0.62)
                            d.line([(x1 + (x2 - x1) * t / seg, y1 + (y2 - y1) * t / seg),
                                    (x1 + (x2 - x1) * t2 / seg, y1 + (y2 - y1) * t2 / seg)],
                                   fill=ROAD + (alpha,), width=max(2, int(3.2 * S)))
                            t += dash
                mx, my = pts[len(pts) // 2]
                _label(d, (mx, my - 14 * S),
                       p.get('label_en') or p.get('nama', '').split('(')[0].strip(),
                       fonts_dir, 15 * S, avoid=avoid, pins=pins, frame=(W, H))
        elif g.get('type') == 'Point':
            x, y = proj(coords[0], coords[1])
            if jenis == 'jembatan':  # titik jembatan: papan pendek + label di atasnya
                d.line([(x - 22 * S, y), (x + 22 * S, y)], fill=BRIDGE + (alpha,),
                       width=max(2, int(5 * S)))
                for k in range(-2, 3):
                    d.line([(x + k * 9 * S, y - 6 * S), (x + k * 9 * S, y + 6 * S)],
                           fill=INK + (alpha,), width=max(1, int(1.6 * S)))
                _label(d, (x, y - 18 * S),
                       p.get('label_en') or p.get('nama', '').split('(')[0].strip(),
                       fonts_dir, 15 * S, avoid=avoid, pins=pins, frame=(W, H))
            else:  # bukit: gundukan arsir + label (vonis Skipper: label saja = kosong)
                for r, wdt in ((46, 3), (34, 3), (22, 2)):
                    d.arc([x - r * S, y - r * 0.55 * S, x + r * S, y + r * 0.55 * S], 180, 360, fill=HILL + (alpha,), width=max(2, int(wdt * S)))
                for dx in range(-40, 41, 10):
                    d.line([(x + dx * S, y + 4 * S), (x + dx * 1.25 * S, y + 16 * S)], fill=HILL + (alpha,), width=max(2, int(2 * S)))
                _label(d, (x, y - 34 * S), p.get('label_en') or p.get('nama', '').split('(')[0].strip(),
                       fonts_dir, 17 * S, avoid=avoid, pins=pins, frame=(W, H))
    if avoid or pins:  # jaminan akhir: tidak menimpa tag/pasukan/pin; jalan terpotong di tepi kotak
        a = np.asarray(lay.getchannel('A')).copy()
        for b in avoid or []:
            a[max(0,int(b[1])):int(b[3])+1, max(0,int(b[0])):int(b[2])+1] = 0
        yy, xx = np.mgrid[0:H, 0:W]
        for px, py in pins or []:
            a[(xx-px)**2 + (yy-py)**2 <= (14*S)**2] = 0
        lay.putalpha(Image.fromarray(a))
    base.alpha_composite(lay)
    return np.asarray(base.convert('RGB'))
