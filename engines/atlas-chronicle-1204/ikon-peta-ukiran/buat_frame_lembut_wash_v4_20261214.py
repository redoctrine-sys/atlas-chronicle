#!/usr/bin/env python3
"""Frame bukti grading lembut Seine/Gaillard + lembar banding 4 level.

Menerapkan PAL.lembutkan_ke_wash_v4 sekali ke frame v25/v16 (tahap
akhir render yang sama dengan patch di kedua renderer), mengukur
saturasi HSV sebelum/sesudah, dan menyusun lembar 4 level.
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

WS = "../../.."
sys.path.insert(0, os.path.join(WS, "produksi-1204/peta/regional"))
import palet_peta as PAL

IKON = os.path.join(WS, "produksi-1204/ikon-peta-ukiran")

def stats(img):
    im = img.convert("RGB").copy(); im.thumbnail((960, 540))
    a = np.asarray(im).astype(float) / 255
    mx, mn = a.max(2), a.min(2)
    s = np.where(mx == 0, 0, (mx - mn) / np.maximum(mx, 1e-9))
    m = s > 0.15
    return {"rerata": round(float(s.mean()), 3),
            "median": round(float(np.median(s)), 3),
            "p90": round(float(np.percentile(s, 90)), 3),
            "berwarna_rerata": round(float(s[m].mean()), 3),
            "berwarna_frac": round(float(m.mean()), 3)}

def font(size):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

levels = [
    ("1 DUNIA v4 asli (acuan)",
     os.path.join(WS, "produksi-1204/peta/peta-dunia-1204-plain-v4.png"), False),
    ("2 REGION R1 perisai (tanpa blok)",
     os.path.join(WS, "produksi-1204/gerak-sampel-20261214/region-r1-perisai-tanpa-blok-20261214.png"), False),
    ("3 TAKTIS Seine v25 -> lembut wash v4",
     os.path.join(IKON, "lembar-seine-v25-opus0250.png"), True),
    ("4 PERANG Gaillard v16 -> lembut wash v4",
     os.path.join(IKON, "frame-pertempuran-gaillard-v16-v106-kontak.png"), True),
]

out_names = {2: "frame-seine-taktis-lembut-wash-v4-20261214.jpg",
             3: "frame-gaillard-perang-lembut-wash-v4-20261214.jpg"}
report, tiles = {}, []
for i, (label, path, soften) in enumerate(levels):
    img = Image.open(path).convert("RGB")
    before = stats(img)
    if soften:
        img = PAL.lembutkan_ke_wash_v4(img)
        img.save(os.path.join(IKON, out_names[i]), quality=92)
    after = stats(img)
    report[label] = {"sebelum": before, "sesudah": after}
    tiles.append((label, img, after))
    print(label, "sebelum", before, "sesudah", after)

W, TH, CAP = 1280, 360, 64
sheet = Image.new("RGB", (W, (TH + CAP) * 4), (244, 236, 216))
d = ImageDraw.Draw(sheet)
for i, (label, img, st) in enumerate(tiles):
    y = i * (TH + CAP)
    d.text((14, y + 8), label, font=font(24), fill=(52, 40, 28))
    d.text((14, y + 36),
           f"saturasi rerata {st['rerata']}  median {st['median']}  "
           f"p90 {st['p90']}  berwarna {st['berwarna_rerata']}",
           font=font(20), fill=(110, 92, 72))
    tile = img.copy(); tile.thumbnail((W, TH))
    sheet.paste(tile, ((W - tile.width) // 2, y + CAP))
sheet_path = os.path.join(IKON, "lembar-banding-4level-grading-lembut-20261214.jpg")
sheet.save(sheet_path, quality=92)
json.dump(report, open(os.path.join(
    IKON, "gate-saturasi-grading-lembut-20261214.json"), "w"),
    indent=1, ensure_ascii=False)
print(sheet_path)
