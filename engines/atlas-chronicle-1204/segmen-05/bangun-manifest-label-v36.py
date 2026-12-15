#!/usr/bin/env python3
"""Manifest label S5 v3.6 — manual (ARSIP, jangan pakai lagi).

Dulu manual karena bangun_manifest_label.py gagal assert pip_px
label_tambahan Latin Empire (poligon penerus mulai 1206, cek builder
terkunci snapshot 1204). Sejak patch snapshot-aware 2026-12-12 malam
builder resmi mereproduksi manifest ini persis (18 entri, posisi sama)
+ stempel snapshot/polity_geo: pakai
`bangun_manifest_label.py --segmen 05`. Skrip ini dipertahankan sebagai
catatan asal geometri France/Ghurid (manifest lama) + jangkar penerus
mask-paket-a-metadata.json + spec vonis Opus 2026-12-12, dan kini
menstempel snapshot yang sama bila terpaksa dijalankan.
"""
import hashlib, json
from pathlib import Path
D = Path.home() / "workspace/produksi-1204/segmen-05"
plan = json.loads((D / "shot-plan-segmen-05.json").read_text())
old = json.loads((D / "label-dinamais-detail-segmen-05.json.bak-pre-v36-20261212").read_text())
old_by = {(e["polity"]): e for e in old["entri"]}
entries = []
def salin(polity, shots):
    for sid in shots:
        e = dict(old_by[polity]); e["shot"] = sid; e["tampil"] = True
        e.update(snapshot=1204, polity_geo=polity)
        e.pop("tertunda", None); entries.append(e)
salin("Kingdom of France", ["SH005","SH006","SH007","SH008"])
salin("Ghurid Dynasty", ["SH013","SH014","SH015","SH016","SH017","SH018"])
for tam in plan["label_tambahan"]:
    for sid in tam["shot"]:
        entries.append({"shot":sid,"polity":tam["polity"],"slug":tam["slug"],
            "label":tam["label"],"tampil":True,
            "snapshot":1206,
            "polity_geo":("Mongol Empire" if tam["slug"]=="mongol-empire" else tam["polity"]),"lon":tam.get("lon"),"lat":tam.get("lat"),
            "x":tam["x"],"y":tam["y"],"x_centroid":tam["x"],"y_centroid":tam["y"],
            "sumber":["label_tambahan plan v3.6"],
            "posisi_metode":"jangkar centroid mask paket A 1206 + spec manual vonis Opus",
            "digeser_px":None,"leader_line":bool(tam.get("leader_line",True)),
            "pusat_di_poligon":True,"spec_x":tam["spec_x"],"spec_y":tam["spec_y"],
            "override_alasan":tam.get("alasan")})
entries.sort(key=lambda e:(e["shot"],e["polity"]))
detail = dict(old)
detail.update(
  format="label_dinamis_detail v2 segmen-05 plan v3.6 (manual: builder manifest gagal assert poligon 1204 untuk negara penerus 1206)",
  shot_plan_sha256=hashlib.sha256((D/"shot-plan-segmen-05.json").read_bytes()).hexdigest(),
  entri=entries)
(D/"label-dinamais-detail-segmen-05.json").write_text(
    json.dumps(detail, ensure_ascii=False, indent=1), encoding="utf-8")
cek = sorted({e["polity"] for e in entries if e["tampil"]})
(D/"label-dinamais-segmen-05.json").write_text(
    json.dumps(cek, ensure_ascii=False, indent=1), encoding="utf-8")
print("entri", len(entries), cek)
