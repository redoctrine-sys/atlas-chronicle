#!/usr/bin/env python3
"""Region R1 basis PERSIS dunia v4 (diagnosis Skipper 2026-12-14).

Beda lama: render_r1 memakai PAL.wash_cat_air (bloom grid kasar, tanpa
wobble tepi/granulasi), relief_arr sendiri (tanpa RUG->MOUNT_COL, amp
0.07, median lokal), PAL.paper_grade lemah, kanvas 1280 langsung.
Di sini basis memakai fungsi asli render_peta_regional_uji90 yang
menyalin v4 verbatim: wash() wobble/bloom/pooling, lay(), relief()
SR_50M + RUG, paper_grade() foxing/sepia/tepi gosong, kanvas
3840x2160 lalu downscale. Densitas polity tetap hierarki region
(event .38 / latar .16 / vasal .08) — itu aturan region, bukan basis.
Label wilayah/laut serif renggang + halo seperti dunia; kota serif
halo tanpa pelat putih; perisai Philip/John, tanpa blok pasukan.
"""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
BASE = "../.."
sys.path.insert(0, os.path.join(BASE, "peta/regional"))
import render_peta_regional_uji90 as R
import render_r1_layak_20261214 as R1

OUT = os.path.join(BASE, "gerak-sampel-20261214")
R.W, R.H = 3840, 2160
S3 = 3.0  # desain 1280 -> 3840
fr = R.Frame(1.6, 49.9, 1500)
bbox = R.frame_bbox(fr, pad_deg=1.0)
land = R.mask_of_rings(fr, R.LAND_RINGS, bbox)
masks = {}
for name, (polys, bb) in R1.CLIO.items():
    if bb[2] < bbox[0] or bb[0] > bbox[2] or bb[3] < bbox[1] or bb[1] > bbox[3]:
        continue
    m = R.mask_of_polys(fr, polys, bbox) & land
    if m.sum() >= 270: masks[name] = m

# ---- basis persis v4: wash darat + relief RUG + lay ----
a_land, e_land = R.wash(land.astype(np.float32), 1204, R.LAND_DENS)
S, RUG = R.relief(fr, a_land)
k = (0.55 * RUG)[..., None]
land_col = np.asarray(R.LAND_WASH, np.float32) * (1 - k) + np.asarray(R.MOUNT_COL, np.float32) * k
arr = np.empty((R.H, R.W, 3), np.float32); arr[:] = R.PAPER
arr = R.lay(arr, a_land, e_land, land_col, R.EDGE_DARK_LAND)
ev_any = np.zeros((R.H, R.W), np.float32)
covered = np.zeros((R.H, R.W), bool)
for name, m in sorted(masks.items(), key=lambda kv: -kv[1].sum()):
    # HRE: wash oker redup yang jelas terbaca berwarna (protes Skipper
    # 2026-12-14: abu-cokelat .16 di atas hijau terbaca belum diwarnai)
    if name == "Holy Roman Empire":
        dens, col = 0.34, (176, 138, 72)
    else:
        dens = 0.38 if name in R1.EVENT else (0.08 if name in R1.HATCH else 0.16)
        col = R1.polity_color(name)
    a, e = R.wash(m.astype(np.float32), 2000 + (sum(name.encode()) % 500), dens)
    a = np.where(m, a, 0).astype(np.float32); e = np.where(m, e, 0).astype(np.float32)
    arr = R.lay(arr, a, e, col, R.EDGE_DARK_EVENT)
    ev_any = np.clip(ev_any + a, 0, 1); covered |= m
# gate: semua daratan frame berwarna — sisa tanpa polity diberi wash netral
sisa = land & ~covered
print("cakupan polity daratan %.1f%% sisa %.1f%%" % (
    100 * (land & covered).sum() / land.sum(), 100 * sisa.sum() / land.sum()))
if sisa.sum() > 0:
    a, e = R.wash(sisa.astype(np.float32), 2900, 0.20)
    a = np.where(sisa, a, 0).astype(np.float32); e = np.where(sisa, e, 0).astype(np.float32)
    arr = R.lay(arr, a, e, (150, 140, 110), R.EDGE_DARK_EVENT)
if "Duchy of Normandy" in R1.REF and "Angevin Empire" in masks:
    nm = R.mask_of_polys(fr, R1.REF["Duchy of Normandy"], bbox) & masks["Angevin Empire"]
    a, e = R.wash(nm.astype(np.float32), 2100, 0.20)
    a = np.where(nm, a, 0).astype(np.float32); e = np.where(nm, e, 0).astype(np.float32)
    arr = R.lay(arr, a, e, R1.NORM, R.EDGE_DARK_EVENT); masks["_NORMANDY"] = nm
if "Duchy of Brittany" in R1.REF:
    masks["_BRITTANY"] = R.mask_of_polys(fr, R1.REF["Duchy of Brittany"], bbox) & land
yy, xx = np.mgrid[0:R.H, 0:R.W]
diag = ((xx + yy) % 48) < 9
for name in list(R1.HATCH) + ["_BRITTANY"]:
    if name in masks:
        col = np.asarray(R1.FRANCE if name != "_BRITTANY" else R1.ANGEVIN, np.float32)
        m = masks[name] & diag
        arr[m] = arr[m] * 0.78 + col * 0.22
arr = arr * (1 + 0.08 * S * (a_land * (1 - 0.5 * ev_any)))[..., None]
dist = ndimage.distance_transform_edt(~land)
for d0, alpha in ((11, 0.30), (24, 0.16)):
    line = np.clip(1 - np.abs(dist - d0) / 3.5, 0, 1) * alpha
    arr = R.lay(arr, line.astype(np.float32), np.zeros_like(line, np.float32), R.WATER_COL, 0.0)
arr = R.paper_grade(arr, 1204)
img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
d = ImageDraw.Draw(img, "RGBA")

def P(lon, lat): return fr.p1(lon, lat)

# ---- GATE JANGKAR (protes Skipper 2026-12-14: perisai John di laut) ----
# Sebab miss berulang: koordinat label/perisai ditulis tangan (lon/lat
# tebakan) tanpa cek mask; John (-0.55,50.35) = Selat Inggris. Kini
# tiap jangkar wajib di darat DAN di dalam polity-nya; yang miss
# digeser ke piksel interior terdekat, dicatat, lalu di-assert.
import json as _json
_gate = []
def anchor(name, lon, lat, mask, min_interior=24):
    x, y = P(lon, lat); xi, yi = int(round(x)), int(round(y))
    ok = 0 <= xi < R.W and 0 <= yi < R.H and bool(mask[yi, xi]) and bool(land[yi, xi])
    if ok:
        interior = ndimage.distance_transform_edt(mask)[yi, xi]
        ok = interior >= min_interior
    if not ok:
        dist_in = ndimage.distance_transform_edt(mask)
        cand = mask & land & (dist_in >= min_interior)
        if not cand.any(): cand = mask & land
        ys, xs = np.nonzero(cand)
        j = int(np.argmin((xs - x) ** 2 + (ys - y) ** 2))
        _gate.append({"nama": name, "dari_lonlat": [lon, lat],
                      "ke_px": [int(xs[j]), int(ys[j])],
                      "geser_px": round(float(np.hypot(xs[j] - x, ys[j] - y)), 1)})
        x, y = float(xs[j]), float(ys[j]); xi, yi = int(x), int(y)
    assert land[yi, xi] and mask[yi, xi], f"jangkar {name} di luar darat/polity"
    return x, y
LBL_MASK = {"ANGEVIN": "Angevin Empire", "NORMANDY": "_NORMANDY",
            "FRANCE": "Kingdom of France", "HRE": "Holy Roman Empire",
            "FLANDERS": "County of Flanders", "CHAMPAGNE": "County of Champagne",
            "BRITTANY": "_BRITTANY", "ALBA": "Kingdom of Alba",
            "VERMANDOIS": "County of Vermandois", "IRELAND": None}
# border putus-putus + pantai
for name, (polys, bb) in R1.CLIO.items():
    if name not in masks: continue
    for poly in polys:
        r = R.clip_ring(poly[0], bbox)
        if r is None: continue
        pts = R.thin_px(fr.proj(r[:, 0], r[:, 1]), 2.0)
        if len(pts) >= 3:
            R1.dashed_line(d, [tuple(p) for p in pts] + [tuple(pts[0])],
                           R.BORDER + (150,), width=4, dash=27, gap=21)
for ring in R.LAND_RINGS:
    r = R.clip_ring(ring, bbox)
    if r is None: continue
    pts = R.thin_px(fr.proj(r[:, 0], r[:, 1]), 2.0)
    if len(pts) >= 3:
        d.line([tuple(p) for p in pts] + [tuple(pts[0])], fill=R.COAST + (215,), width=6, joint="curve")
# sungai Seine
R1.river_line(d, fr, R1.SEINE_RIVER, scale_px=1.0, width=12)
# label wilayah serif renggang halo (gaya dunia)
for name, lon, lat, size, spacing in [
        ("ANGEVIN", -1.7, 52.6, 30, 8), ("NORMANDY", -0.85, 48.82, 20, 4),
        ("FRANCE", 2.55, 47.72, 26, 6), ("HRE", 6.8, 50.6, 22, 5),
        ("FLANDERS", 3.15, 51.08, 17, 3), ("CHAMPAGNE", 4.75, 48.35, 17, 2),
        ("BRITTANY", -2.9, 48.25, 18, 4),
        ("VERMANDOIS", 2.95, 49.9, 16, 2), ("IRELAND", -8.0, 53.4, 18, 4)]:
    _m = masks.get(LBL_MASK[name]) if LBL_MASK[name] else land
    x, y = anchor("label:" + name, lon, lat, _m if _m is not None else land)
    R1.spaced(d, x, y, name, int(size * S3), spacing * S3,
              255 if name in ("ANGEVIN", "FRANCE", "NORMANDY") else 190)
x, y = P(-1.6, 50.15)
d.text((x, y), "English Channel", font=R.font(19 * S3, "serif-italic"),
       fill=R.OCEAN_LBL + (255,), anchor="mm", stroke_width=6, stroke_fill=R.HALO + (200,))
# kota: cakram + nama serif halo (tanpa pelat)
for name, lon, lat, kind, col, active, side in R1.CITIES_R1:
    x, y = anchor("kota:" + name, lon, lat, land, min_interior=2)
    R1.city_disc(d, x, y, col, kind, scale=S3 * (1.0 if active else 0.82), ring=active)
    f = R.font((20 if active else 18) * S3, "serif-bold")
    tx = x + (38 if active else 26) * S3 if side == "right" else x - (38 if active else 26) * S3
    d.text((tx, y), name, font=f, fill=R.INK + (255,),
           anchor="lm" if side == "right" else "rm",
           stroke_width=9, stroke_fill=R.HALO + (235,))
# perisai datar Philip/John + nama serif halo
def shield(cx, cy, fill, emblem):
    w, h = 40 * S3, 48 * S3
    pts = [(cx - w/2, cy - h/2), (cx + w/2, cy - h/2), (cx + w/2, cy + h*0.08),
           (cx, cy + h/2), (cx - w/2, cy + h*0.08)]
    d.polygon(pts, fill=fill + (255,), outline=R.INK + (255,), width=6)
    if emblem == "fleur":
        d.ellipse([cx-9*S3, cy-16*S3, cx+9*S3, cy+2*S3], fill=(245,190,50,255))
        d.polygon([(cx-16*S3, cy-2*S3), (cx-4*S3, cy-12*S3), (cx-4*S3, cy+8*S3)], fill=(245,190,50,255))
        d.polygon([(cx+16*S3, cy-2*S3), (cx+4*S3, cy-12*S3), (cx+4*S3, cy+8*S3)], fill=(245,190,50,255))
        d.rectangle([cx-12*S3, cy+6*S3, cx+12*S3, cy+11*S3], fill=(245,190,50,255))
    else:
        for i in range(3):
            yy0 = cy + (-14 + i * 11) * S3
            d.rectangle([cx-13*S3, yy0, cx+13*S3, yy0+6*S3], fill=(245,190,50,255))
for lon, lat, fill, emblem, label, _mn in [
        (2.00, 48.30, R1.FRANCE, "fleur", "Philip", "Kingdom of France"),
        (0.55, 48.90, R1.ANGEVIN, "lions", "John", "_NORMANDY")]:
    x, y = anchor("perisai:" + label, lon, lat, masks.get(_mn, land), min_interior=90)
    shield(x, y, fill, emblem)
    if label == "Philip":
        d.text((x, y + 38 * S3), label, font=R.font(20 * S3, "serif-bold"),
               fill=R.INK + (255,), anchor="mm", stroke_width=9, stroke_fill=R.HALO + (235,))
    else:
        d.text((x + 30 * S3, y), label, font=R.font(20 * S3, "serif-bold"),
               fill=R.INK + (255,), anchor="lm", stroke_width=9, stroke_fill=R.HALO + (235,))
# tanggal + skala + legenda ringkas serif
d.text((R.W - 54, 72), "1203 · England–France", font=R.font(30 * S3, "serif-bold"),
       fill=R.INK + (255,), anchor="rm", stroke_width=9, stroke_fill=R.HALO + (235,))
px = 250 / 1500 * R.W; x0, y0 = R.W - px - 90, R.H - 150
d.rectangle([x0, y0, x0 + px/2, y0 + 24], fill=R.INK + (230,))
d.rectangle([x0 + px/2, y0, x0 + px, y0 + 24], fill=R.HALO + (230,), outline=R.INK + (230,), width=4)
for lab, xx in (("0", x0), ("125", x0 + px/2), ("250 km", x0 + px)):
    d.text((xx, y0 - 18), lab, font=R.font(16 * S3, "serif-bold"), fill=R.INK + (255,),
           anchor="ms", stroke_width=6, stroke_fill=R.HALO + (235,))
d.text((54, R.H - 150), "Vassal / disputed · Province border", font=R.font(16 * S3, "serif"),
       fill=R.INK + (255,), anchor="lm", stroke_width=6, stroke_fill=R.HALO + (235,))

img.convert("RGB").save(os.path.join(OUT, "region-r1-basis-v4-persis-3840.png"))
small = img.convert("RGB").resize((1280, 720), Image.LANCZOS)
small.save(os.path.join(OUT, "region-r1-basis-v4-persis.jpg"), quality=92)
world = Image.open(os.path.join(OUT, "frame-pembuka-dunia-v4-asli.jpg")).convert("RGB").resize((1280, 720), Image.LANCZOS)
band = Image.new("RGB", (2560, 760), R.PAPER)
band.paste(world, (0, 40)); band.paste(small, (1280, 40))
bd = ImageDraw.Draw(band)
bd.text((640, 20), "DUNIA v4 ASLI", font=R.font(28, "serif-bold"), fill=R.INK, anchor="mm")
bd.text((1920, 20), "REGION BASIS v4 PERSIS", font=R.font(28, "serif-bold"), fill=R.INK, anchor="mm")
band.save(os.path.join(OUT, "banding-dunia-region-basis-v4.jpg"), quality=92)
with open(os.path.join(OUT, "gate-jangkar-region-r1.json"), "w") as _f:
    _json.dump({"digeser": _gate, "lolos": True}, _f, indent=1)
print("gate jangkar digeser:", _gate)
print("SELESAI", small.size, "wilayah", len(masks))
