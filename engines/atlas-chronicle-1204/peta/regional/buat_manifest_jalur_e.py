#!/usr/bin/env python3
"""Manifest gerbang tampil jalur E: baris shot_plan -> varian frame per tahun.

Aturan: panah/rute/wilayah hanya tampil sesudah tanggal eventnya.
- R2 panah Beziers hanya >=Jul1209; R3 rute sejauh Zara 1202 / Konstantinopel
  1203; R5 Ghurid tidak tampil 1218; R6 panah Zhongxingfu hanya 1209;
  R7 LATIN/NICAEA hanya >=13Apr1204 (V040/V042/V091 = Bizantium).
Juga: inventaris visual-baris (25 hilang + A3 rusak + unik) dan pembuatan
visual hilang dari kanvas yang ada (varian jalur E / kanvas R1 / dunia v4)
dengan pelat tanggal per baris supaya tidak identik.
"""
import json, os, hashlib, shutil
from PIL import Image, ImageDraw, ImageFont
BASE = "../.."
OUT = os.path.join(BASE, "peta/regional/jalur-e-20261214")
VB = os.path.join(BASE, "perakitan-akhir/visual-baris")
sp = json.load(open(os.path.join(BASE, "shot_plan.json")))

def variant(kid, year, kode):
    y = int(str(year)[:4]) if str(year)[:4].isdigit() else 1200
    if kid == "R2":
        return "r2-1198" if y <= 1208 else "r2-1209" if y == 1209 else "r2-1212" if y == 1212 else "r2-1213"
    if kid == "R3":
        if y <= 1201: return "r3-1198"
        if y == 1202: return "r3-1202"
        if y in (1203, 1204): return "r3-1203"   # rute tiba; kota Bizantium s.d. 13Apr1204
        if y >= 1219: return "r3-1219"
        return "r3-1205"
    if kid == "R4":
        return "r4-1203" if y <= 1204 else "r4-1213"
    if kid == "R5":
        if y <= 1194: return "r5-1194"
        if y <= 1203: return "r5-1200"
        if y == 1204: return "r5-1204"
        if y <= 1212: return "r5-1206"
        return "r5-1218"
    if kid == "R6":
        if kode in ("V186", "V186·2", "V187", "C2", "C2·3"): return "r6-1206-song"
        if y <= 1205: return "r6-1202"
        if y <= 1208: return "r6-1206"
        if y <= 1210: return "r6-1209"
        if y <= 1214: return "r6-1211"
        return "r6-1215"
    if kid == "R7":
        if kode == "V040" or kode.startswith("V040"): return "r7-1203"
        if kode in ("V042", "V042·2", "V043", "V044", "V092"): return "r7-1204-01"
        if kode == "V091": return "r7-1204-04-09"
        return "r7-1204-04-13"
    if kid in ("R4-BASIANI-PERANG",): return "r4-basiani"
    if kid in ("R5-TARAIN-PERANG", "R5-TARAIN"): return "r5-tarain"
    if kid in ("R2-BEZIERS-PERANG", "R2-BEZIERS"): return "r2-beziers"
    if kid == "R2-LASNAVAS-PERANG": return "r2-lasnavas"
    if kid == "R2-MURET-PERANG": return "r2-muret"
    if kid == "R1-BOUVINES-PERANG": return "r1-bouvines"
    if kid == "R3-ZARA": return "r3-zara"
    if kid == "R6-ZHONGXINGFU-PERANG": return "r6-zhongxingfu"
    if kid == "R7-KONSTANTINOPEL-PERANG":
        return "r7-1204-04-09" if kode == "V091" else "r7-1204-04-13"
    return None

rows = []
for r in sp["baris"]:
    kid = r["mt"]["peta_baru"]["kanvas"]["id"]
    v = variant(kid, r["mt"]["tahun"]["tampil"], r["kode"])
    if v:
        rows.append({"kode": r["kode"], "kanvas": kid,
                     "tahun_tampil": r["mt"]["tahun"]["tampil"], "varian": v + ".png"})
manifest = {"aturan": "panah/rute/wilayah tampil sesuai tahun baris; R7 LATIN/NICAEA hanya >=13 Apr 1204",
            "baris_terpetakan": len(rows), "baris": rows}
with open(os.path.join(OUT, "manifest-gerbang-tampil.json"), "w") as f:
    json.dump(manifest, f, ensure_ascii=False, indent=1)
print("terpetakan", len(rows))

# ---- inventaris visual-baris sebelum ----
def inventory():
    files = sorted(os.listdir(VB))
    hashes = {}
    bad = []
    for fn in files:
        data = open(os.path.join(VB, fn), "rb").read()
        hashes.setdefault(hashlib.md5(data).hexdigest(), []).append(fn)
        try:
            Image.open(os.path.join(VB, fn)).verify()
        except Exception as e:
            bad.append(fn)
    codes = [r["kode"] for r in sp["baris"]]
    missing = [c for c in codes if c + ".png" not in files]
    return {"berkas": len(files), "unik": len(hashes), "rusak": bad,
            "hilang": missing, "grup_duplikat": sum(1 for v in hashes.values() if len(v) > 1)}
inv_before = inventory()
print("sebelum", inv_before)

# ---- buat visual hilang + perbaiki A3 + ganti visual penahan ----
def date_plate(img, text):
    img = img.convert("RGB").resize((1280, 720))
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(os.path.join(BASE, "peta/fonts/Alegreya.ttf"), 38)
    try: f.set_variation_by_axes([700])
    except Exception: pass
    tw = d.textlength(text, font=f) + 28
    d.rounded_rectangle([1280-tw-18, 24, 1262, 92], 8, fill=(246,238,218), outline=(52,40,28), width=2)
    d.text((1248, 58), text, font=f, fill=(52,40,28), anchor="rm")
    return img

R1_1203 = os.path.join(BASE, "peta/regional/r1-kanvas2100km-1203-merah.png")
R1_1204 = os.path.join(BASE, "peta/regional/r1-kanvas2100km-1204-normandia-biru.png")
DUNIA = os.path.join(BASE, "peta/peta-dunia-1204-plain-v4.png")
def dunia_crop():
    im = Image.open(DUNIA).convert("RGB")
    w, h = im.size
    return im.crop((int(w*0.28), int(h*0.12), int(w*0.78), int(h*0.72)))

# kode hilang -> (sumber, label tanggal)
missing_src = {
 "A4": (os.path.join(OUT, "r2-muret.png"), None),
 "A5": (os.path.join(OUT, "r2-1213.png"), None),
 "E3": (R1_1204, "1208"), "E3·2": (R1_1204, "1208"), "E3·3": (R1_1204, "1208"),
 "E4": (R1_1204, "1209"), "E4·2": (R1_1204, "1209"),
 "E5": (R1_1204, "1213"), "E5·2": (R1_1204, "1213"), "E5·3": (R1_1204, "1213"),
 "F4": (R1_1204, "1214"), "F4·2": (R1_1204, "1214"),
 "F4·3": (os.path.join(OUT, "r1-bouvines.png"), None),
 "E6": (R1_1204, "1214"), "E6·1": (R1_1204, "1214"), "E6·1b": (R1_1204, "1214"),
 "E6·2": (R1_1204, "1215"), "MC1": (R1_1204, "1215"), "MC2": (R1_1204, "1215"),
 "MC3": (R1_1204, "1215"), "MC4": (R1_1204, "1215"),
 "IN2": (None, "1215"), "IN3": (None, "1215"),
 "AY3": (os.path.join(OUT, "r3-1219.png"), None),
 "AY3·2": (os.path.join(OUT, "r3-1219.png"), "1219"),
}
made = []
for kode, (src, label) in missing_src.items():
    dst = os.path.join(VB, kode + ".png")
    if os.path.exists(dst):
        continue
    im = dunia_crop() if src is None else Image.open(src)
    if label:
        im = date_plate(im, label)
    else:
        im = im.convert("RGB").resize((1280, 720))
    im.save(dst); made.append(kode)
# A3 rusak -> R1 1204 + pelat 1204 (baris A3 tahun 1204? cek manifest)
a3 = os.path.join(VB, "A3.png")
try:
    Image.open(a3).verify(); a3_bad = False
except Exception:
    a3_bad = True
if a3_bad:
    Image.open(os.path.join(OUT, "r2-1212.png")).convert("RGB").save(a3)
    made.append("A3(diperbaiki,r2-1212)")
# ganti visual penahan yang salah fakta/gaya lama
replace = {"V040": "r7-1203", "V040·2": "r7-1203", "V040·3": "r7-1203",
           "V042": "r7-1204-01", "V042·2": "r7-1204-01", "V091": "r7-1204-04-09",
           "V206": "r2-beziers", "V207": "r2-beziers", "OB5": "r2-beziers",
           "T3": "r4-basiani", "I2": "r5-tarain", "I2·2": "r5-tarain",
           "A2": "r2-lasnavas", "V200": "r6-zhongxingfu",
           "V196": "r2-1198", "V197": "r2-1198", "PF04": "r3-1198", "PF04·2": "r3-1198",
           "PF07": "r3-1198", "PF08": "r3-1198", "KW2·2": "r5-1218", "KW9": "r5-1218"}
replaced = []
for kode, var in replace.items():
    src = os.path.join(OUT, var + ".png"); dst = os.path.join(VB, kode + ".png")
    if os.path.exists(src):
        shutil.copyfile(src, dst); replaced.append(kode)
inv_after = inventory()
print("dibuat", made); print("diganti", replaced); print("sesudah", inv_after)
with open(os.path.join(OUT, "inventaris-visual.json"), "w") as f:
    json.dump({"sebelum": inv_before, "dibuat": made, "diganti_penahan": replaced,
               "sesudah": inv_after}, f, ensure_ascii=False, indent=1)
