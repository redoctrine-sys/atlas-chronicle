#!/usr/bin/env python3
"""Pasca-olah plan S9 v3.6: wash dipersempit + zoom 2 kaki vonis Opus
(segmen-08/jawaban-opus-plan-v36-s8s9.md). Plan builder bersama tidak
diubah; skrip ini menerapkan tabel vonis ke shot-plan-segmen-09.json
hasil bangun_rencana_segmen.py bangun 09 --jeda-ekor
--cue-rentang-suara --wash-sudah ayyubid-sultanate,byzantine-empire,
mongol-empire. Idempoten."""
import json, pathlib
SEG = pathlib.Path(__file__).resolve().parent
PLAN = SEG / "shot-plan-segmen-09.json"
INDEKS = json.load(open(SEG.parent / "peta/garis-v4/indeks.json"))["polities"]
NEIGH = {s: v.get("neighbors", []) for s, v in INDEKS.items()}

plan = json.load(open(PLAN))
shots = {s["baris"][0]: s for s in plan["shots"]}

def border(aktif):
    out = []
    for a in aktif:
        for p in [a] + NEIGH.get(a, []):
            if p not in out:
                out.append(p)
    return out

def set_shot(lid, k, aktif):
    mt = shots[lid]["mt"]
    mt["k"] = k
    mt["polity_aktif"] = aktif
    mt["border_tampak"] = border(aktif)
    mt.pop("wash_snapshot", None)

def kamera(lid, zoom, zoom_dari, mulai_rel, gerak):
    s = shots[lid]
    s["mt"]["kamera"] = {"zoom": zoom, "zoom_dari": zoom_dari,
        "mulai_s": round(s["t_mulai_s"] + mulai_rel, 3),
        "gerak_durasi_s": gerak, "easing": "sine_in_out",
        "drift_pct_per_dtk": 0.0, "transit_z": None,
        "transit_durasi_s": 0.0, "sapuan_bab": False,
        "sapuan_tahan_dtk": 0.0}

def panel_masuk(lid, masuk_abs):
    p = shots[lid]["event"]["panel"]
    p["masuk_s"] = p["masuk_s_aktual"] = round(masuk_abs, 3)

set_shot("V230", {"ayyubid-sultanate": 1}, ["ayyubid-sultanate"])
set_shot("V231", {"byzantine-empire": 1, "ayyubid-sultanate": 0.45},
         ["byzantine-empire"])
set_shot("V232", {"byzantine-empire": 1, "ayyubid-sultanate": 0.45},
         ["byzantine-empire", "republic-of-venice"])
for lid in ["V235", "V236", "V237", "V238"]:
    set_shot(lid, {"byzantine-empire": 1, "mongol-empire": 1},
             ["mongol-empire", "byzantine-empire"])
    shots[lid]["mt"]["marker_lampau"] = [
        {"ev": "ev_076", "lokasi": "Constantinople", "tipe": "titik",
         "tag": "CONSTANTINOPLE", "ukuran_px": 14, "k": 0.45}]

kamera("V230", 2.2, 1.0, 1.6, 1.6)   # dunia s.d. +1,6 lalu masuk Z2 Mesir
panel_masuk("V230", shots["V230"]["t_mulai_s"] + 1.6)
kamera("V231", 2.2, 2.2, 0.0, 0.8)   # pan Fustat->Konstantinopel 84px
kamera("V232", 2.2, 2.2, 0.0, 0.8)   # pan Konstantinopel->Venesia 106px
kamera("V235", 1.1, 2.2, 0.0, 1.6)   # keluar 1,1: stepa+Konstantinopel seframe
panel_masuk("V235", shots["V235"]["t_mulai_s"])
for lid in ["V236", "V237", "V238"]:
    kamera(lid, 1.1, 1.1, 0.0, 0.0)

panels = [s for s in plan["shots"] if s.get("event")]
for i, s in enumerate(panels):
    p = s["event"]["panel"]
    nxt = panels[i + 1]["event"]["panel"]["masuk_s_aktual"] if i + 1 < len(panels) else plan["target_durasi"]
    tampil = round(nxt - p["masuk_s_aktual"], 1)
    if s["event"]["id"] == "ev_080":      # tutup +12,0, tanpa kliping
        tampil, tahan, fase = 12.0, 12.0, 0.0
    elif tampil >= 16:
        tahan, fase = 12.0, round(tampil - 12.0, 1)
    else:
        tahan, fase = tampil, 0.0
    p.update(tampil_dtk=tampil, tahan_dtk=tahan, fase_peta_dtk=fase)
    s["mt"]["panel"].update(tahan_dtk=tahan, fase_peta_dtk=fase)

plan["skema_catatan"] = plan.get("skema_catatan", []) + [
    "Pasca-olah v3.6 (pasca-olah-plan-v36-segmen-09.py, vonis Opus): wash Byzantine k=1 V231-V238 anti-kedip, Ayyubid 0,45 V231-V232, Mongol baku 1206 V235-V238, Byzantine pudar V238; zoom 2 kaki (masuk Z2 V230+1,6, pan V231/V232, keluar 1,1 V235), tanpa Z3/transit stepa; panel ev_075 masuk +1,6, ev_080 tutup +12,0 tanpa kliping. Batas S8->S9 cocok: V229 berakhir zoom 1,0 dunia."]
json.dump(plan, open(PLAN, "w"), ensure_ascii=False, indent=1)
print("pasca-olah S9 ok, total", plan["target_durasi"])
