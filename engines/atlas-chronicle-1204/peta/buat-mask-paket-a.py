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

PETA = os.path.dirname(os.path.abspath(__file__))
PROD = os.path.dirname(PETA)
RENDER = os.path.join(PETA, "render_peta_dunia_1204_v4.py")
GARIS = os.path.join(PETA, "garis-v4")

# slug: (nama Cliopatria, tahun kanonik, [snapshot tambahan], warna, keluarga, event)
PAKET_A = {
    "kingdom-of-france": ("Kingdom of France", 1204, [1206], (186, 36, 58), "C", "France"),
    "angevin-empire": ("Angevin Empire", None, [1206], (46, 92, 168), "C", "Angevin"),
    "latin-empire": ("Latin Empire", 1206, [], (158, 30, 38), "B", "Latin"),
    "nicaean-empire": ("Nicaean Empire", 1206, [], (84, 72, 180), "B", "Nicaea"),
    "empire-of-trebizond": ("Empire of Trebizond", 1206, [], (32, 150, 140), "B", "Trebizond"),
    "despotate-of-epirus": ("Despotate of Epirus", 1206, [], (222, 128, 32), "B", "Epirus"),
    "khmer-empire": ("Khmer Empire", 1204, [], (204, 102, 30), "F", "Khmer"),
    "ghurid-dynasty": ("Ghurid Dynasty", 1204, [1206], (70, 80, 170), "D", "Ghurid"),
    "second-bulgarian-empire": ("Second Bulgarian Empire", 1204, [1206], (44, 128, 72), "B", "Bulgaria"),
    "western-xia": ("Western Xia", 1204, [], (92, 118, 146), "F", "Western Xia"),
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

    indeks_path = os.path.join(GARIS, "indeks.json")
    indeks = json.load(open(indeks_path, encoding="utf-8"))
    polities = indeks["polities"]

    meta = {
        "paket": "A (audit-transisi-wash-20261212 + jawaban-opus-transisi-wash-20261212; "
                 "disetujui Skipper 2026-12-12 14:48)",
        "sumber": "Cliopatria cliopatria.geojson",
        "proyeksi": "proj() render_peta_dunia_1204_v4.py diekstrak apa adanya (K14); mask 3840x2160",
        "metode_mask": "isian poligon snapshot ∩ darat Natural Earth ∩ globe; "
                       "wash() render script (EVENT_DENS) lalu alpha/0,05 seperti ekspor mask-*-v4",
        "catatan": {
            "negara_penerus_1206": "Latin/Nicaea/Trebizond/Epirus: poligon Cliopatria mulai "
                                   "1206; beat pembagian V100 (1204) memakai wilayah 1206 ini, "
                                   "bukan klaim batas persis 1204.",
            "latin_1261": "Poligon Latin Empire Cliopatria bertahan s.d. 1278; padamkan "
                          "manual di V220 (vonis Opus) — urusan plan.",
            "prancis_demesne": "Kingdom of France Cliopatria = demesne kerajaan "
                               "(1204: 37.161 km2; 1206: 131.340 km2 sesudah Normandia/"
                               "Anjou), bukan klaim seluruh kerajaan; poligon klaim "
                               "'(Kingdom of France)' 185.679/398.607 km2 ada di data "
                               "tetapi tidak dipakai (border v4 memakai demesne).",
            "khmer_1204": "Snapshot 1188-1205 sudah memuat Champa yang dianeksasi 1203; "
                          "wash Khmer menelan wilayah Champa sesuai beat S3.",
        },
        "polity": {},
    }
    fills_1x = {}   # (slug, tahun) -> Image 1x untuk tetangga + overlay
    for slug, (name, canon_year, extra_years, warna, keluarga, event) in PAKET_A.items():
        entry = {"polity": name, "warna_wash": list(warna), "keluarga": keluarga,
                 "event": event, "snapshot": {}}
        years = ([canon_year] if canon_year else []) + extra_years
        for year in years:
            feats = [ft for ft in features
                     if ft["properties"]["Name"] == name
                     and ft["properties"].get("Type") == "POLITY"
                     and ft["properties"]["FromYear"] <= year <= ft["properties"]["ToYear"]]
            assert len(feats) == 1, (slug, year, len(feats))
            parts = ll_parts(feats[0]["geometry"])
            px = px_parts(parts)
            fill = Image.new("L", (CW, CH), 0)
            for e, hs in px:
                fill_part(fill, e, hs)
            fill = ImageChops.multiply(ImageChops.multiply(fill, land_mask), globe_mask)
            fills_1x[(slug, year)] = fill.resize((W, H), Image.BOX)
            seed = 3000 + (zlib.crc32(slug.encode()) % 900) + (year % 100)
            alpha, _edge = wash(to1x(fill), seed, ns["EVENT_DENS"])
            mask = (np.clip(alpha / 0.05, 0, 1) * 255).astype(np.uint8)
            canonical = (year == canon_year)
            mask_name = f"mask-{slug}-v4.png" if canonical else f"mask-{slug}-{year}-v4.png"
            Image.fromarray(mask, "L").save(os.path.join(PETA, mask_name), optimize=True)

            allp = np.vstack([e for e, _ in px])
            pad = int(20 * U)
            x0 = max(0, int(allp[:, 0].min()) - pad)
            y0 = max(0, int(allp[:, 1].min()) - pad)
            x1 = min(CW, int(allp[:, 0].max()) + pad)
            y1 = min(CH, int(allp[:, 1].max()) + pad)
            bbox1x = {"x0": x0 // SS, "y0": y0 // SS,
                      "w": (x1 - x0) // SS, "h": (y1 - y0) // SS}
            border_name = f"{slug}.png" if canonical else f"{slug}-{year}.png"
            border_path = os.path.join(GARIS, border_name)
            border_dibuat = False
            if not os.path.exists(border_path):
                line = Image.new("L", (x1 - x0, y1 - y0), 0)
                dl = ImageDraw.Draw(line)
                off = np.array([x0, y0], dtype=np.float64)
                for e, hs in px:
                    for ring in [e] + hs:
                        pts = [tuple(map(float, p)) for p in (ring - off)]
                        if len(pts) >= 2:
                            dl.line(pts + [pts[0]], fill=255, width=UW)
                line = ImageChops.multiply(line, inner.crop((x0, y0, x1, y1)))
                line = line.filter(ImageFilter.GaussianBlur(0.35 * U))
                line.resize(((x1 - x0) // SS, (y1 - y0) // SS),
                            Image.LANCZOS).save(border_path, optimize=True)
                border_dibuat = True

            lon, lat, metode = anchor_lonlat(parts)
            ax, ay = proj([lon], [lat])[0] / SS
            ys, xs = np.nonzero(mask > 0)
            snap = {
                "from_year": feats[0]["properties"]["FromYear"],
                "to_year": feats[0]["properties"]["ToYear"],
                "area_km2_cliopatria": feats[0]["properties"]["Area"],
                "mask": f"peta/{mask_name}",
                "border": f"peta/garis-v4/{border_name}",
                "border_dibuat_baru": border_dibuat,
                "bbox_1x": bbox1x,
                "mask_px_nonzero": int((mask > 0).sum()),
                "mask_px_penuh": int((mask == 255).sum()),
                "mask_bbox_nonzero_1x": [int(xs.min()), int(ys.min()),
                                         int(xs.max()), int(ys.max())],
                "jangkar_label": {"lon": round(lon, 3), "lat": round(lat, 3),
                                  "x": round(float(ax), 1), "y": round(float(ay), 1),
                                  "metode": metode, "di_dalam_poligon": True},
            }
            for key in ("mask", "border"):
                snap[key + "_sha256"] = hashlib.sha256(
                    open(os.path.join(PROD, snap[key]), "rb").read()).hexdigest()
            entry["snapshot"][str(year)] = snap
            print(slug, year, mask_name, "nonzero", snap["mask_px_nonzero"],
                  "jangkar", round(lon, 3), round(lat, 3),
                  round(float(ax), 1), round(float(ay), 1),
                  "border_baru" if border_dibuat else "border_lama")
        meta["polity"][slug] = entry

    # --- tetangga untuk entri indeks baru (4 negara penerus) vs snapshot 1204
    by_name_1204 = {}
    for ft in features:
        p = ft["properties"]
        if p.get("Type") != "POLITY" or p["Name"].startswith("("):
            continue
        if p["FromYear"] <= 1204 <= p["ToYear"]:
            by_name_1204.setdefault(p["Name"], []).extend(ll_parts(ft["geometry"]))

    def quarter(fill1x):
        return np.asarray(fill1x.resize((W // 4, H // 4), Image.BOX)) > 127

    def dilated(q):
        return np.asarray(Image.fromarray((q * 255).astype(np.uint8))
                          .filter(ImageFilter.MaxFilter(7))) > 127

    for slug, (name, canon_year, _e, _w, _k, event) in PAKET_A.items():
        if slug in polities:
            if not polities[slug].get("event"):
                polities[slug]["event"] = event
            continue
        bb = meta["polity"][slug]["snapshot"][str(canon_year)]["bbox_1x"]
        q = quarter(fills_1x[(slug, canon_year)])
        dil = dilated(q)
        neighbors = []
        for oslug, info in sorted(polities.items()):
            if (info["x0"] > bb["x0"] + bb["w"] or info["x0"] + info["w"] < bb["x0"]
                    or info["y0"] > bb["y0"] + bb["h"] or info["y0"] + info["h"] < bb["y0"]):
                continue
            parts = by_name_1204.get(info["polity"])
            if not parts:
                continue
            m = Image.new("L", (W, H), 0)
            for e, hs in px_parts(parts):
                fill_part(m, e / SS, [h / SS for h in hs])
            oq = quarter(m)
            if (np.count_nonzero(dil & oq) >= 4
                    or np.count_nonzero(dilated(oq) & q) >= 4):
                neighbors.append(oslug)
        neighbors = sorted(set(neighbors))
        polities[slug] = {
            "polity": name, "x0": bb["x0"], "y0": bb["y0"],
            "w": bb["w"], "h": bb["h"], "event": event,
            "neighbors": neighbors,
            "snapshot": "1206 (beat pembagian 1204 memakai wilayah ini)",
        }
        for oslug in neighbors:
            lst = polities[oslug].setdefault("neighbors", [])
            if slug not in lst:
                lst.append(slug)
                lst.sort()
        meta["polity"][slug]["tetangga_vs_snapshot_1204"] = neighbors
        print(slug, "entri indeks baru, tetangga:", neighbors)
    with open(indeks_path, "w", encoding="utf-8") as f:
        json.dump(indeks, f, indent=1, ensure_ascii=False)

    # --- overlay verifikasi: wash k=1 + border di atas peta plain, crop per polity
    base = Image.open(os.path.join(PETA, "peta-dunia-1204-plain-v4.png")).convert("RGB")
    assert base.size == (W, H), base.size
    outdir = os.path.join(PETA, "verifikasi-mask-paket-a")
    os.makedirs(outdir, exist_ok=True)
    crops = []
    for slug, (name, canon_year, extra_years, warna, _k, _ev) in PAKET_A.items():
        years = ([canon_year] if canon_year else []) + extra_years
        for year in years:
            snap = meta["polity"][slug]["snapshot"][str(year)]
            mask = np.asarray(Image.open(os.path.join(PROD, snap["mask"])).convert("L"),
                              np.float32) / 255.0
            p = np.asarray(base, np.float32)
            ev = np.array(warna, np.float32)
            img = Image.fromarray(np.clip(p + (ev - p) * mask[..., None], 0, 255)
                                  .astype(np.uint8), "RGB").convert("RGBA")
            bb = snap["bbox_1x"]
            border = Image.open(os.path.join(PROD, snap["border"])).convert("L")
            ov = Image.new("RGBA", border.size, (110, 92, 72, 255))
            ov.putalpha(border)
            img.alpha_composite(ov, (bb["x0"], bb["y0"]))
            pad = 260
            cx0 = max(0, bb["x0"] - pad); cy0 = max(0, bb["y0"] - pad)
            cx1 = min(W, bb["x0"] + bb["w"] + pad); cy1 = min(H, bb["y0"] + bb["h"] + pad)
            crop = img.convert("RGB").crop((cx0, cy0, cx1, cy1))
            crop.thumbnail((900, 900), Image.LANCZOS)
            label = f"{slug}-{year}"
            path = os.path.join(outdir, f"overlay-{label}.png")
            crop.save(path, optimize=True)
            crops.append((label, crop))
            print("overlay", path, crop.size)
    # lembar kontak 3 kolom
    cols = 3
    cw = max(c.width for _l, c in crops)
    chh = max(c.height for _l, c in crops)
    rows = (len(crops) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cw, rows * chh), (240, 235, 220))
    for i, (_l, c) in enumerate(crops):
        sheet.paste(c, ((i % cols) * cw, (i // cols) * chh))
    sheet_path = os.path.join(outdir, "lembar-kontak-overlay.png")
    sheet.save(sheet_path, optimize=True)
    print("lembar kontak:", sheet_path, sheet.size)

    out = os.path.join(PETA, "mask-paket-a-metadata.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=1, ensure_ascii=False)
    print("metadata:", out)


if __name__ == "__main__":
    main()
