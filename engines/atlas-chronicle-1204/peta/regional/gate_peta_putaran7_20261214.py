#!/usr/bin/env python3
"""Gate fakta+gerak putaran7 (2026-12-14): pembuka dunia wash datar
full-bleed, region taktis tanpa blok, inset tembok laut/Adrianople/
Bouvines, mask darat Thrace, sungai inset NE/DEM.
Baca gate-jalur-e.json + frame kunci pembuka + basis; tulis
gate-peta-putaran7.json di gerak-sampel-20261214/. Tanpa rakit final."""
import json, os
import numpy as np
from PIL import Image
BASE = "../.."
OUT = os.path.join(BASE, "gerak-sampel-20261214")

def img_stats(path):
    a = np.asarray(Image.open(path).convert("RGB"), float)
    # laut kertas kita ~ (238,229,208) sesudah grade; laut biru-abu
    # putaran6 (122,146,158) tidak boleh dominan
    paper = ((abs(a[...,0]-238)<28) & (abs(a[...,1]-229)<28) &
             (abs(a[...,2]-208)<30)).mean()
    blue_sea = ((abs(a[...,0]-122)<18) & (abs(a[...,1]-146)<18) &
                (abs(a[...,2]-158)<18)).mean()
    green_land = ((a[...,1] > a[...,0]+4) & (a[...,1] > a[...,2]+10)).mean()
    return {"paper_sea_frac": round(float(paper),3),
            "blue_sea_putaran6_frac": round(float(blue_sea),4),
            "green_wash_frac": round(float(green_land),3),
            "size": list(Image.open(path).size)}

gate = {}
for name in ("basis-dunia-wash-flat-putaran7.png",
             "basis-r1-wash-flat-putaran7.png"):
    gate[name] = img_stats(os.path.join(OUT, name))
gate["pembuka_0s"] = img_stats(os.path.join(OUT, "kunci-pembuka-dunia-r1-0.0s.jpg"))
gate["pembuka_wash_kita"] = bool(
    gate["pembuka_0s"]["paper_sea_frac"] > 0.25 and
    gate["pembuka_0s"]["blue_sea_putaran6_frac"] < 0.01 and
    gate["pembuka_0s"]["green_wash_frac"] > 0.02)
gate["basis_putaran6_ditandai_salah"] = os.path.exists(os.path.join(
    OUT, "basis-dunia-flat-putaran6.png.SALAH-skipper-jangan-pakai"))

jalur = json.load(open(os.path.join(BASE, "peta/regional/jalur-e-20261214/gate-jalur-e.json")))
region = {k: v for k, v in jalur.items() if v.get("mode") == "region"}
inset = {k: v for k, v in jalur.items() if v.get("mode") != "region"}
gate["region_jumlah"] = len(region)
gate["region_tanpa_blok_semua"] = all(v.get("block_count", 0) == 0 for v in region.values())
gate["region_perisai_min"] = min((v.get("shield_count", 0) for v in region.values()), default=0)
gate["region_kota_min"] = min((len(v.get("cities", [])) for v in region.values()), default=0)
gate["region_land_coloured_pct_min"] = min(
    (v.get("land_coloured_pct", 0) for v in region.values()), default=0)
gate["inset_baru"] = {k: {"date": jalur[k]["date"],
                          "shields": jalur[k].get("shield_count"),
                          "blocks_on_land": jalur[k].get("blocks_on_land"),
                          "rivers": jalur[k].get("rivers")}
                      for k in ("R7-SEAWALL", "R7-ADRIANOPLE", "R1-BOUVINES")
                      if k in jalur}
gate["sungai_inset"] = {k: v.get("rivers") for k, v in inset.items() if v.get("rivers")}
gate["sungai_manual_gagal"] = [k for k, v in inset.items()
                               for r in (v.get("rivers") or [])
                               if "GAGAL" in str(r.get("sumber"))]
# mask Thrace: titik laut/darat pada frame R7 (cek piksel wash vs kertas
# tidak cukup; gate geometri ada di laporan render + cek visual frame)
gate["thrace_frame"] = {k: {"collisions": jalur[k].get("collisions"),
                            "shields": jalur[k].get("shields"),
                            "cities": jalur[k].get("cities")}
                        for k in jalur if k.startswith("R7-") and jalur[k].get("mode") == "region"}
with open(os.path.join(OUT, "gate-peta-putaran7.json"), "w") as f:
    json.dump(gate, f, ensure_ascii=False, indent=1)
print(json.dumps(gate, ensure_ascii=False, indent=1))
