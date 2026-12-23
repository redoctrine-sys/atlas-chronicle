"""Frame tes layer medan M5: alas kertas + layer saja (bukan render engine).
Jalankan dari engine-block: python qa/terrain-layer/buat_frame_tes.py"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); EB = os.path.join(HERE, '..', '..')
sys.path.insert(0, EB)
from mapstyle import terrain_layer as TL
from PIL import Image, ImageDraw
W, H = 1120, 623
out = []
for nn in (8, 10, 11, 19, 20):
    feats = TL.load_features(os.path.join(EB, '..', 'data-medan-war', 'blok%02d.geojson' % nn))
    pts = []
    def walk(c):
        if isinstance(c[0], (int, float)): pts.append(c)
        else:
            for x in c: walk(x)
    for f in feats: walk(f['geometry']['coordinates'])
    lo = [p[0] for p in pts]; la = [p[1] for p in pts]
    pad_x = max(0.04, (max(lo) - min(lo)) * 0.18); pad_y = max(0.03, (max(la) - min(la)) * 0.18)
    x0, x1, y0, y1 = min(lo) - pad_x, max(lo) + pad_x, min(la) - pad_y, max(la) + pad_y
    kx = W / (x1 - x0); ky = H / (y1 - y0); k = min(kx, ky / math.cos(math.radians(sum(la) / len(la))))
    proj = lambda lon, lat, k=k: ((lon - x0) * k * math.cos(math.radians(sum(la) / len(la))),
                                  H - (lat - y0) * k)
    img = np.zeros((H, W, 3), np.uint8); img[:] = (241, 236, 225)
    res = TL.draw(img, proj, feats, fonts_dir=os.path.join(EB, 'mapstyle', 'fonts'), scale=1.0)
    im = Image.fromarray(res); d = ImageDraw.Draw(im)
    d.text((18, 14), 'TES LAYER MEDAN M5 — Blok %d (belum disambung render)' % nn,
           fill=(52, 40, 30))
    p = os.path.join(HERE, 'frame-tes-blok%02d.png' % nn); im.save(p)
    out.append({'blok': nn, 'file': os.path.basename(p), 'fitur': [f['properties']['id'] for f in feats]})
    print(p, len(feats), 'fitur')
json.dump(out, open(os.path.join(HERE, 'manifest.json'), 'w'), indent=1, ensure_ascii=False)
