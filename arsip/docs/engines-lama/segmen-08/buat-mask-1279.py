#!/usr/bin/env python3
"""Bangun mask wash + border paket A (audit transisi/wash 2026-12-12,
vonis Opus, disetujui Skipper 14:48) dari Cliopatria.

Pola sama dengan segmen-04/buat-mask-mongol.py: proj() + fungsi
geometri/wash diekstrak apa adanya dari render_peta_dunia_1204_v4.py
(K14, proyeksi satu sumber), isian poligon snapshot ∩ darat Natural
Earth ∩ globe, wash() EVENT_DENS, alpha/0,05 seperti ekspor mask v4.

Paket A: Prancis 1204+1206, Angevin 1206, Latin/Nicaea/Trebizond/
Epirus (poligon Cliopatria mulai 1206; beat pembagian V100 tahun 1204
memakai wilayah 1206 ini — bukan klaim batas persis 1204, pola catatan
Mongol 1203), Khmer, Ghurid 1204+1206, Bulgaria 1204+1206, Western Xia.
Registrasi: indeks garis-v4 (field event; entri baru 4 negara penerus
+ tetangga), metadata JSON. EVENT_COL builder + WASH_EPISODE plan
builder diperbarui terpisah dan dicatat di laporan.
"""
import ast
import hashlib
import json
import math
import os
import re
import unicodedata
import zlib

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

PETA = '../peta'
PROD = os.path.dirname(PETA)
RENDER = os.path.join(PETA, "render_peta_dunia_1204_v4.py")
GARIS = os.path.join(PETA, "garis-v4")

# slug: (nama Cliopatria, tahun kanonik, [snapshot tambahan], warna, keluarga, event)
PAKET_A = {
    "byzantine-empire": ("Byzantine Empire", None, [1279], (122, 52, 132), "B", "Byzantine"),
    "mongol-empire": ("Mongol Empire", None, [1279], (150, 98, 58), "E", "Mongol"),
}

src = open(RENDER, encoding="utf-8").read()
tree = ast.parse(src)
want_assign = {
    "W", "H", "SS", "K", "U", "UW", "CW", "CH", "RX", "RY",
    "MAP_W_FINAL", "SCALE", "EVENT_DENS", "WC_EDGE_SIGMA", "WC_WOBBLE",
    "WC_WOBBLE_K", "WC_SOFT", "WC_BLOOM", "WC_POOL_SIGMA", "WC_POOL",
    "WC_FRINGE",
}
want_func = {
    "proj", "proj1", "fix_ring", "polys_of", "ll_parts", "px_parts",
    "pip", "contains", "fill_part", "asc", "fblur", "upF", "noise", "wash",
}
ns = {"np": np, "math": math, "Image": Image, "ImageDraw": ImageDraw,
      "ImageChops": ImageChops, "unicodedata": unicodedata}
for node in tree.body:
    if isinstance(node, ast.Assign):
        names = {n.id for t in node.targets for n in ast.walk(t) if isinstance(n, ast.Name)}
        if names and (names & want_assign or names <= {"W", "H", "SS", "K", "U", "UW", "CW", "CH"}):
            exec(compile(ast.Module([node], []), RENDER, "exec"), ns)
    elif isinstance(node, ast.FunctionDef) and node.name in want_func:
        exec(compile(ast.Module([node], []), RENDER, "exec"), ns)
missing = [n for n in want_func if n not in ns]
assert not missing, f"fungsi render tidak terekstrak: {missing}"
W, H, SS, U, UW, CW, CH = ns["W"], ns["H"], ns["SS"], ns["U"], ns["UW"], ns["CW"], ns["CH"]
proj, ll_parts, px_parts = ns["proj"], ns["ll_parts"], ns["px_parts"]
fill_part, wash, contains = ns["fill_part"], ns["wash"], ns["contains"]


def ring_area_centroid(ring):
    a = cx = cy = 0.0
    for i in range(len(ring) - 1):
        x0, y0 = ring[i]
        x1, y1 = ring[i + 1]
        cr = x0 * y1 - x1 * y0
        a += cr
        cx += (x0 + x1) * cr
        cy += (y0 + y1) * cr
    a *= 0.5
    if abs(a) < 1e-12:
        return None
    return cx / (6 * a), cy / (6 * a), a


def anchor_lonlat(parts):
    tot = sx = sy = 0.0
    for ext, holes in parts:
        for ring, sign in [(ext, 1)] + [(h, -1) for h in holes]:
            c = ring_area_centroid(np.vstack([ring, ring[:1]]))
            if c:
                w = sign * abs(c[2])
                tot += w
                sx += c[0] * w
                sy += c[1] * w
    lon, lat = sx / tot, sy / tot
    if contains(parts, lon, lat):
        return lon, lat, "centroid-luas"
    best = None
    step = 0.05
    for r in range(1, 81):
        for dx in range(-r, r + 1):
            for dy in (-r, r):
                for cand in ((lon + dx * step, lat + dy * step),
                             (lon + dx * step, lat - dy * step)):
                    if contains(parts, cand[0], cand[1]):
                        d = math.hypot(cand[0] - lon, cand[1] - lat)
                        if best is None or d < best[0]:
                            best = (d, cand[0], cand[1])
        if best:
            return best[1], best[2], "titik-dalam-terdekat-centroid"
    raise RuntimeError("jangkar tidak ditemukan di dalam poligon")



def main():
    with open(os.path.join(PETA, "cliopatria.geojson"), encoding="utf-8") as f:
        features = json.load(f)["features"]
    with open(os.path.join(PETA, "ne_110m_land.geojson"), encoding="utf-8") as f:
        land_ll = []
        for ft in json.load(f)["features"]:
            land_ll.extend(ll_parts(ft["geometry"]))
    lats = np.linspace(-90, 90, 361)
    globe = np.vstack([proj(np.full_like(lats, -180.0), lats),
                       proj(np.full_like(lats, 180.0), lats[::-1])])
    globe_mask = Image.new("L", (CW, CH), 0)
    ImageDraw.Draw(globe_mask).polygon(globe.ravel().tolist(), fill=255)
    land_mask = Image.new("L", (CW, CH), 0)
    for e, hs in px_parts(land_ll):
        fill_part(land_mask, e, hs, holes=False)
    land_mask = ImageChops.multiply(land_mask, globe_mask)
    inner = land_mask.filter(ImageFilter.MinFilter(int(4 * U + 1)))
    def to1x(m):
        return np.asarray(m.resize((W, H), Image.BOX), np.float32) / 255
    meta = {"paket": "snapshot 1279 S8 (vonis Opus plan v3.6 S8+S9 2026-12-12)",
            "sumber": "Cliopatria cliopatria.geojson poligon 1279-1284",
            "proyeksi": "proj() render_peta_dunia_1204_v4.py (K14); mask 3840x2160",
            "metode_mask": "pola buat-mask-paket-a.py; border 1279 dibuat tetapi TIDAK terdaftar di builder (keluarkan slug dari border_tampak)",
            "polity": {}}
    base = Image.open(os.path.join(PETA, "peta-dunia-1204-plain-v4.png")).convert("RGB")
    for slug, (name, _c, years, warna, keluarga, event) in PAKET_A.items():
        entry = {"polity": name, "warna_wash": list(warna), "keluarga": keluarga, "event": event, "snapshot": {}}
        for year in years:
            feats = [ft for ft in features if ft["properties"]["Name"] == name
                     and ft["properties"].get("Type") == "POLITY"
                     and ft["properties"]["FromYear"] <= year <= ft["properties"]["ToYear"]]
            assert len(feats) == 1, (slug, year, len(feats))
            parts = ll_parts(feats[0]["geometry"]); px = px_parts(parts)
            fill = Image.new("L", (CW, CH), 0)
            for e, hs in px: fill_part(fill, e, hs)
            fill = ImageChops.multiply(ImageChops.multiply(fill, land_mask), globe_mask)
            seed = 3000 + (zlib.crc32(slug.encode()) % 900) + (year % 100)
            alpha, _edge = wash(to1x(fill), seed, ns["EVENT_DENS"])
            mask = (np.clip(alpha / 0.05, 0, 1) * 255).astype(np.uint8)
            mask_name = f"mask-{slug}-{year}-v4.png"
            Image.fromarray(mask, "L").save(os.path.join(PETA, mask_name), optimize=True)
            allp = np.vstack([e for e, _ in px]); pad = int(20 * U)
            x0 = max(0, int(allp[:,0].min())-pad); y0 = max(0, int(allp[:,1].min())-pad)
            x1 = min(CW, int(allp[:,0].max())+pad); y1 = min(CH, int(allp[:,1].max())+pad)
            bbox1x = {"x0": x0//SS, "y0": y0//SS, "w": (x1-x0)//SS, "h": (y1-y0)//SS}
            border_name = f"{slug}-{year}.png"; border_path = os.path.join(GARIS, border_name)
            if not os.path.exists(border_path):
                line = Image.new("L", (x1-x0, y1-y0), 0); dl = ImageDraw.Draw(line)
                off = np.array([x0,y0], dtype=np.float64)
                for e, hs in px:
                    for ring in [e]+hs:
                        pts = [tuple(map(float,p)) for p in (ring-off)]
                        if len(pts) >= 2: dl.line(pts+[pts[0]], fill=255, width=UW)
                line = ImageChops.multiply(line, inner.crop((x0,y0,x1,y1)))
                line = line.filter(ImageFilter.GaussianBlur(0.35*U))
                line.resize(((x1-x0)//SS,(y1-y0)//SS), Image.LANCZOS).save(border_path, optimize=True)
            lon, lat, metode = anchor_lonlat(parts); ax, ay = proj([lon],[lat])[0]/SS
            ys, xs = np.nonzero(mask > 0)
            snap = {"from_year": feats[0]["properties"]["FromYear"], "to_year": feats[0]["properties"]["ToYear"],
                    "area_km2_cliopatria": feats[0]["properties"]["Area"],
                    "mask": f"peta/{mask_name}", "border": f"peta/garis-v4/{border_name}",
                    "bbox_1x": bbox1x, "mask_px_nonzero": int((mask>0).sum()),
                    "mask_px_penuh": int((mask==255).sum()),
                    "mask_bbox_nonzero_1x": [int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())],
                    "jangkar_label": {"lon": round(lon,3), "lat": round(lat,3), "x": round(float(ax),1),
                                      "y": round(float(ay),1), "metode": metode, "di_dalam_poligon": True}}
            for key in ("mask","border"):
                snap[key+"_sha256"] = hashlib.sha256(open(os.path.join(PROD, snap[key]),"rb").read()).hexdigest()
            entry["snapshot"][str(year)] = snap
            print(slug, year, mask_name, "nonzero", snap["mask_px_nonzero"], "jangkar", snap["jangkar_label"])
            # overlay verifikasi crop
            m = np.asarray(Image.open(os.path.join(PROD, snap["mask"])).convert("L"), np.float32)/255.0
            p = np.asarray(base, np.float32); ev = np.array(warna, np.float32)
            img = Image.fromarray(np.clip(p+(ev-p)*m[...,None],0,255).astype(np.uint8),"RGB")
            bb = bbox1x; pad2 = 260
            crop = img.crop((max(0,bb["x0"]-pad2), max(0,bb["y0"]-pad2),
                             min(W,bb["x0"]+bb["w"]+pad2), min(H,bb["y0"]+bb["h"]+pad2)))
            crop.thumbnail((1000,1000), Image.LANCZOS)
            crop.save(f"../segmen-08/overlay-mask-{slug}-1279.png", optimize=True)
        meta["polity"][slug] = entry
    out = "../segmen-08/mask-1279-metadata.json"
    with open(out,"w",encoding="utf-8") as f: json.dump(meta,f,indent=1,ensure_ascii=False)
    print("metadata:", out)

if __name__ == "__main__":
    main()
