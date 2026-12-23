#!/usr/bin/env python3
"""Pasca-olah manifest label S8 v3.6 sesudah bangun_manifest_label.py
--segmen 08. Vonis Opus: label polity dinamis satu per shot 1261 —
V219 Latin Empire, V220 Nicaean Empire, V222 Michael VIII, emperor of
Nicaea. Builder manifest bersama menyembunyikan polity M1 (tampil:false B4)
kecuali plan menyatakan label tampil; gerbang/manifest kini
snapshot-aware (2026-12-12 malam). Di sini entri dibalik/ditambah
dengan jangkar poligon snapshot 1206 paket A
(mask-paket-a-metadata.json) + spec posisi tercatat, distempel
snapshot/polity_geo; label tokoh Michael VIII distempel jenis tokoh +
snapshot 1279 + polity_geo Byzantine Empire (wash SH018); entri Mongol
distempel snapshot jendela wash-nya (1206/1279/1241/1258).
Idempoten."""
import json, pathlib
SEG = pathlib.Path(__file__).resolve().parent
DET = SEG / "label-dinamais-detail-segmen-08.json"
CEK = SEG / "label-dinamais-segmen-08.json"
d = json.load(open(DET))
entri = d["entri"]

def balik(shot, polity, label, lon, lat, x, y, spec_x, spec_y, alasan):
    for e in entri:
        if e["shot"] == shot and e["polity"] == polity:
            e.update(label=label, tampil=True, lon=lon, lat=lat, x=x, y=y,
                     snapshot=1206, polity_geo=polity,
                     x_centroid=x, y_centroid=y, spec_x=spec_x, spec_y=spec_y,
                     leader_line=True, pusat_di_poligon=True,
                     posisi_metode="jangkar centroid poligon snapshot 1206 paket A + spec",
                     override_alasan=alasan)
            e.pop("tertunda", None)
            e.pop("x_ref", None); e.pop("y_ref", None)
            return
    raise SystemExit(f"entri tidak ditemukan: {shot} {polity}")

balik("SH016", "Latin Empire", "Latin Empire", 27.421, 40.418, 2176.3, 615.1,
      2176.3, 680.0,
      "Vonis Opus v3.6: Latin tampil di V219 (wash k=1); manifest builder M1 menyembunyikannya.")
balik("SH017", "Nicaean Empire", "Nicaean Empire", 29.261, 39.296, 2195.0, 627.9,
      2240.0, 690.0,
      "Vonis Opus v3.6: Nicaean Empire tampil di V220 (wash k=1, Latin pudar).")
# SH016 Nicaean + SH018 (tidak ada entri) tetap tidak tampil terpisah.
_michael = [e for e in entri if e["polity"] == "Michael VIII, emperor of Nicaea"]
if _michael:
    for e in _michael:
        e.update(jenis="tokoh", snapshot=1279, polity_geo="Byzantine Empire")
else:
    entri.append({
        "shot": "SH018", "polity": "Michael VIII, emperor of Nicaea",
        "slug": "byzantine-empire", "label": "Michael VIII, emperor of Nicaea",
        "jenis": "tokoh", "snapshot": 1279, "polity_geo": "Byzantine Empire",
        "tampil": True, "lon": 29.261, "lat": 39.296, "x": 2195.0, "y": 627.9,
        "x_centroid": 2195.0, "y_centroid": 627.9,
        "sumber": ["vonis Opus v3.6 label tokoh"],
        "posisi_metode": "jangkar centroid poligon Nicaea 1206 paket A + spec",
        "digeser_px": None, "leader_line": True, "pusat_di_poligon": True,
        "spec_x": 1850.0, "spec_y": 470.0,
        "override_alasan": "Label tokoh wajib tugas v3.6 saat Michael VIII muncul (V222); "
                           "gerbang snapshot-aware: PIP poligon Byzantine Empire 1279 (wash SH018)."})

# Snapshot Mongol per jendela wash (plan label_tambahan): PIP gerbang
# snapshot-aware memakai tahun ini, bukan terkunci 1204.
_SNAP_MONGOL = {**{f"SH{ i:03d}": 1206 for i in range(1, 8)},
                "SH019": 1279, "SH020": 1279, "SH021": 1279,
                "SH022": 1241, "SH023": 1258, "SH024": 1258}
for e in entri:
    if e["slug"] == "mongol-empire" and e["shot"] in _SNAP_MONGOL:
        e.update(snapshot=_SNAP_MONGOL[e["shot"]], polity_geo="Mongol Empire")

# Mongol SH022: spec dinamis builder = entri pertama per polity (2892,455),
# di luar frame Z2 Legnica (cek_terpotong v36 3 pelanggaran). Label
# dimatikan shot ini; wash 1241 + tag LEGNICA tetap. Usulan builder:
# spec per shot, bukan union entri pertama.
for e in entri:
    if e["shot"] == "SH022" and e["polity"] == "Mongol Empire":
        e["tampil"] = False
        e["tertunda"] = "spec dinamis builder union entri pertama di luar frame Z2 Legnica; label dimatikan SH022"
entri.sort(key=lambda e: (e["shot"], e["polity"]))
d["catatan_pasca_olah_v36"] = ("Latin SH016 + Nicaean SH017 dibalik tampil, Michael VIII "
    "SH018 ditambah (pasca-olah-manifest-label-v36-segmen-08.py, vonis Opus).")
json.dump(d, open(DET, "w"), ensure_ascii=False, indent=1)
cek = sorted({e["polity"] for e in entri if e["tampil"]})
json.dump(cek, open(CEK, "w"), ensure_ascii=False, indent=1)
print("manifest pasca S8 ok:", cek)
