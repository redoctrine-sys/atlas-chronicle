#!/usr/bin/env python3
"""Bangun mask wash + border Mongol Empire dari Cliopatria.

Proyeksi dan fungsi geometri/wash diekstrak apa adanya dari
peta/render_peta_dunia_1204_v4.py (proj() satu sumber, K14), tanpa
menjalankan render script itu. Snapshot: 1206 (dipakai juga untuk beat
1203-1204 S4 sebagai wilayah stepa yang berkumpul), 1241, 1258.
Warna wash keluarga E umber (150,98,58) dicatat di metadata; penerapan
warna di builder render adalah perubahan builder terpisah.
"""
import ast
import hashlib
import json
import math
import os
import re
import shutil
import unicodedata

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
PROD = os.path.dirname(BASE)
PETA = os.path.join(PROD, "peta")
RENDER = os.path.join(PETA, "render_peta_dunia_1204_v4.py")
GARIS = os.path.join(PETA, "garis-v4")
SNAPSHOTS = (1206, 1241, 1258)
WARNA = (150, 98, 58)

# --- ekstrak konstanta + fungsi murni dari render script (tanpa eksekusi data) ---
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
        # RX/RY/MAP_W_FINAL/SCALE berurutan; W,H tuple; SS/K/U/UW/CW/CH rantai
        if names and (names & want_assign or names <= {"W", "H", "SS", "K", "U", "UW", "CW", "CH"}):
            exec(compile(ast.Module([node], []), RENDER, "exec"), ns)
    elif isinstance(node, ast.FunctionDef) and node.name in want_func:
        exec(compile(ast.Module([node], []), RENDER, "exec"), ns)
missing = [n for n in want_func if n not in ns]
assert not missing, f"fungsi render tidak terekstrak: {missing}"
W, H, SS, U, UW, CW, CH = ns["W"], ns["H"], ns["SS"], ns["U"], ns["UW"], ns["CW"], ns["CH"]
proj, ll_parts, px_parts = ns["proj"], ns["ll_parts"], ns["px_parts"]
fill_part, wash, contains = ns["fill_part"], ns["wash"], ns["contains"]


def slugify(name):
    return re.sub(r"[^a-z0-9]+", "-", ns["asc"](name).lower()).strip("-") or "x"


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
    """Centroid luas (lubang dikurangkan); fallback titik-dalam terdekat."""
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
    raise RuntimeError("jangkar Mongol tidak ditemukan di dalam poligon")


def main():
    with open(os.path.join(PETA, "cliopatria.geojson"), encoding="utf-8") as f:
        features = json.load(f)["features"]

    # darat + globe (sama dengan render script)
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

    meta = {
        "polity": "Mongol Empire",
        "slug": "mongol-empire",
        "warna_wash_keluarga_E_umber": list(WARNA),
        "sumber": "Cliopatria cliopatria.geojson (Name='Mongol Empire')",
        "proyeksi": "proj() render_peta_dunia_1204_v4.py diekstrak apa adanya (K14); mask 3840x2160",
        "metode_mask": "isian poligon snapshot ∩ darat Natural Earth ∩ globe; "
                       "wash() render script (EVENT_DENS) lalu alpha/0,05 seperti ekspor mask-*-v4",
        "catatan_1203_1204": "Cliopatria tidak punya poligon Mongol pra-1206; beat Kereit "
                             "1203-1204 memakai mask snapshot 1206 sebagai wilayah stepa "
                             "yang berkumpul di bawah Temujin (bukan klaim batas persis 1203).",
        "snapshot": {},
    }
    fills_1x = {}
    for year in SNAPSHOTS:
        feats = [ft for ft in features
                 if ft["properties"]["Name"] == "Mongol Empire"
                 and ft["properties"]["FromYear"] <= year <= ft["properties"]["ToYear"]]
        assert len(feats) == 1, (year, len(feats))
        parts = ll_parts(feats[0]["geometry"])
        px = px_parts(parts)
        fill = Image.new("L", (CW, CH), 0)
        for e, hs in px:
            fill_part(fill, e, hs)
        fill = ImageChops.multiply(ImageChops.multiply(fill, land_mask), globe_mask)
        fills_1x[year] = fill.resize((W, H), Image.BOX)
        alpha, _edge = wash(to1x(fill), 2008 + SNAPSHOTS.index(year), ns["EVENT_DENS"])
        mask = (np.clip(alpha / 0.05, 0, 1) * 255).astype(np.uint8)
        mask_name = f"mask-mongol-empire-{year}-v4.png"
        Image.fromarray(mask, "L").save(os.path.join(PETA, mask_name), optimize=True)
        if year == 1206:
            shutil.copyfile(os.path.join(PETA, mask_name),
                            os.path.join(PETA, "mask-mongol-empire-1206-v4.png"))

        # mask garis border (resep export_border_masks render script)
        allp = np.vstack([e for e, _ in px])
        pad = int(20 * U)
        x0 = max(0, int(allp[:, 0].min()) - pad)
        y0 = max(0, int(allp[:, 1].min()) - pad)
        x1 = min(CW, int(allp[:, 0].max()) + pad)
        y1 = min(CH, int(allp[:, 1].max()) + pad)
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
        line1x = line.resize(((x1 - x0) // SS, (y1 - y0) // SS), Image.LANCZOS)
        border_name = "mongol-empire.png" if year == 1206 else f"mongol-empire-{year}.png"
        line1x.save(os.path.join(GARIS, border_name), optimize=True)

        lon, lat, metode = anchor_lonlat(parts)
        ax, ay = proj([lon], [lat])[0] / SS
        ys, xs = np.nonzero(mask > 0)
        meta["snapshot"][str(year)] = {
            "from_year": feats[0]["properties"]["FromYear"],
            "to_year": feats[0]["properties"]["ToYear"],
            "area_km2_cliopatria": feats[0]["properties"]["Area"],
            "mask": f"peta/{mask_name}",
            "mask_kanonik_s4": "peta/mask-mongol-empire-1206-v4.png" if year == 1206 else None,
            "border": f"peta/garis-v4/{border_name}",
            "bbox_1x": {"x0": x0 // SS, "y0": y0 // SS,
                        "w": (x1 - x0) // SS, "h": (y1 - y0) // SS},
            "mask_px_nonzero": int((mask > 0).sum()),
            "mask_px_penuh": int((mask == 255).sum()),
            "mask_bbox_nonzero_1x": [int(xs.min()), int(ys.min()),
                                     int(xs.max()), int(ys.max())],
            "jangkar_label": {"lon": round(lon, 3), "lat": round(lat, 3),
                              "x": round(float(ax), 1), "y": round(float(ay), 1),
                              "metode": metode, "di_dalam_poligon": True},
        }
        print(year, mask_name, "nonzero", int((mask > 0).sum()),
              "jangkar", round(lon, 3), round(lat, 3), round(float(ax), 1), round(float(ay), 1))

    # tetangga 1206 vs polity snapshot 1204 (metode compute_neighbors render:
    # isian 1/4, dilebarkan MaxFilter 7, tumpang >= 4 px)
    indeks_path = os.path.join(GARIS, "indeks.json")
    indeks = json.load(open(indeks_path, encoding="utf-8"))
    polities = indeks["polities"]
    name_to_slug = {v["polity"]: s for s, v in polities.items()}
    mongol_q = np.asarray(fills_1x[1206].resize((W // 4, H // 4), Image.BOX)) > 127
    mongol_dil = np.asarray(
        Image.fromarray((mongol_q * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))) > 127
    bb = meta["snapshot"]["1206"]["bbox_1x"]
    neighbors = []
    by_name_1204 = {}
    for ft in features:
        p = ft["properties"]
        if p.get("Type") != "POLITY" or p["Name"].startswith("("):
            continue
        if p["FromYear"] <= 1204 <= p["ToYear"]:
            by_name_1204.setdefault(p["Name"], []).extend(ll_parts(ft["geometry"]))
    for slug, info in sorted(polities.items()):
        if slug == "mongol-empire":
            continue
        if (info["x0"] > bb["x0"] + bb["w"] or info["x0"] + info["w"] < bb["x0"]
                or info["y0"] > bb["y0"] + bb["h"] or info["y0"] + info["h"] < bb["y0"]):
            continue
        parts = by_name_1204.get(info["polity"])
        if not parts:
            continue
        m = Image.new("L", (W, H), 0)
        for e, hs in px_parts(parts):
            fill_part(m, e / SS, [h / SS for h in hs])
        q = np.asarray(m.resize((W // 4, H // 4), Image.BOX)) > 127
        dil = np.asarray(
            Image.fromarray((q * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))) > 127
        if (np.count_nonzero(mongol_dil & q) >= 4
                or np.count_nonzero(dil & mongol_q) >= 4):
            neighbors.append(slug)
    neighbors = sorted(set(neighbors))
    meta["tetangga_1206_vs_snapshot_1204"] = neighbors
    print("tetangga:", neighbors)

    # daftarkan di indeks garis (data): event Mongol + tetangga timbal-balik
    polities["mongol-empire"] = {
        "polity": "Mongol Empire",
        "x0": bb["x0"], "y0": bb["y0"], "w": bb["w"], "h": bb["h"],
        "event": "Mongol",
        "neighbors": neighbors,
        "snapshot": "1206 (beat 1203-1204 memakai wilayah berkumpul ini)",
    }
    for slug in neighbors:
        lst = polities[slug].setdefault("neighbors", [])
        if "mongol-empire" not in lst:
            lst.append("mongol-empire")
            lst.sort()
    with open(indeks_path, "w", encoding="utf-8") as f:
        json.dump(indeks, f, indent=1, ensure_ascii=False)

    for year in SNAPSHOTS:
        for key in ("mask", "border"):
            path = os.path.join(PROD, meta["snapshot"][str(year)][key])
            meta["snapshot"][str(year)][key + "_sha256"] = hashlib.sha256(
                open(path, "rb").read()).hexdigest()
    out = os.path.join(BASE, "mask-mongol-metadata.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=1, ensure_ascii=False)
    print("metadata:", out)


if __name__ == "__main__":
    main()
