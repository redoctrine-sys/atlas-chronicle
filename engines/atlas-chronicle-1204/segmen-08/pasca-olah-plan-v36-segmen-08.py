#!/usr/bin/env python3
"""Pasca-olah plan S8 v3.6: wash dipersempit + zoom vonis Opus
(jawaban-opus-plan-v36-s8s9.md). Plan builder bersama tidak diubah;
skrip ini menerapkan tabel vonis ke shot-plan-segmen-08.json hasil
bangun_rencana_segmen.py bangun 08 --jeda-ekor --cue-rentang-suara
--wash-sudah mongol-empire,kingdom-of-france,latin-empire,
nicaean-empire,byzantine-empire. Idempoten."""
import json, pathlib
SEG = pathlib.Path(__file__).resolve().parent
PLAN = SEG / "shot-plan-segmen-08.json"
INDEKS = json.load(open(SEG.parent / "peta/garis-v4/indeks.json"))["polities"]
NEIGH = {s: v.get("neighbors", []) for s, v in INDEKS.items()}

plan = json.load(open(PLAN))
shots = {s["baris"][0]: s for s in plan["shots"]}

def border(aktif, buang=()):
    out = []
    for a in aktif:
        for p in [a] + NEIGH.get(a, []):
            if p not in out and p not in buang:
                out.append(p)
    return out

def set_shot(lid, k=None, aktif=None, snap=None, buang_border=()):
    mt = shots[lid]["mt"]
    if k is not None: mt["k"] = k
    if aktif is not None:
        mt["polity_aktif"] = aktif
        mt["border_tampak"] = border(aktif, buang_border)
    if snap is not None:
        if snap: mt["wash_snapshot"] = snap
        else: mt.pop("wash_snapshot", None)

def kamera(lid, zoom, zoom_dari, mulai_rel, gerak, transit_z=None,
           transit_dur=0.0, tahan=0.0, sapuan=False):
    s = shots[lid]
    s["mt"]["kamera"] = {"zoom": zoom, "zoom_dari": zoom_dari,
        "mulai_s": round(s["t_mulai_s"] + mulai_rel, 3),
        "gerak_durasi_s": gerak, "easing": "sine_in_out",
        "drift_pct_per_dtk": 0.0, "transit_z": transit_z,
        "transit_durasi_s": transit_dur, "sapuan_bab": sapuan,
        "sapuan_tahan_dtk": tahan}

def panel_masuk(lid, masuk_abs):
    s = shots[lid]; p = s["event"]["panel"]
    p["masuk_s"] = p["masuk_s_aktual"] = round(masuk_abs, 3)

# --- jendela Xia V198-V204: Mongol+Xia k=1
for lid in ["V198","V199","V200","V201","V202","V203","V204"]:
    set_shot(lid, k={"mongol-empire": 1, "western-xia": 1},
             aktif=["mongol-empire", "western-xia"], snap={})
    shots[lid]["mt"]["marker_lampau"] = []
for lid in ["V198", "V199"]:
    m = shots[lid]["mt"]["marker"][0]
    m["tipe"] = m["jenis"] = "wilayah"
# transit masuk SH001 + panel +2,4 + wash Xia +1,4/0,85 (jeda napas 1,2)
kamera("V198", 2.2, 2.2, 0.0, 1.6, transit_z=1.4, transit_dur=1.4, tahan=1.0)
panel_masuk("V198", shots["V198"]["t_mulai_s"] + 2.4)
shots["V198"]["mt"]["wash"] = {"slug": "western-xia",
    "mulai_s": round(shots["V198"]["t_mulai_s"] + 1.4, 3), "durasi_dtk": 0.85}
shots["V198"]["jeda_alasan"] = "transit_z"
for lid in ["V199","V200","V201","V202","V203","V204"]:
    kamera(lid, 2.2, 2.2, 0.0, 0.0)

# --- jendela Béziers V205-V212: France 1206 k=1 saja
for lid in ["V205","V206","V207","V208","V209","V210","V211","V212"]:
    set_shot(lid, k={"kingdom-of-france": 1},
             aktif=["county-of-toulouse", "kingdom-of-france"],
             snap={"kingdom-of-france": 1206})
    shots[lid]["mt"]["marker_lampau"] = []
kamera("V205", 2.2, 2.2, 0.0, 1.6, transit_z=1.4, transit_dur=1.4, tahan=1.0)
panel_masuk("V205", shots["V205"]["t_mulai_s"] + 2.4)
for lid in ["V206","V207","V208","V209","V210","V211","V212"]:
    kamera(lid, 2.2, 2.2, 0.0, 0.0)

# --- 1261: Latin -> Nicaea (Latin pudar) -> Byzantine 1279
set_shot("V219", k={"latin-empire": 1}, aktif=["latin-empire"], snap={})
set_shot("V220", k={"nicaean-empire": 1, "latin-empire": 1},
         aktif=["nicaean-empire"], snap={})
set_shot("V222", k={"byzantine-empire": 1}, aktif=["byzantine-empire"],
         snap={"byzantine-empire": 1279}, buang_border=("byzantine-empire",))
for lid in ["V219", "V220", "V222"]:
    shots[lid]["mt"]["marker_lampau"] = []
kamera("V219", 2.2, 2.2, 0.0, 0.8)          # pan lurus, sapuan bab mati
kamera("V220", 2.2, 2.2, 0.0, 0.0)
kamera("V222", 2.2, 2.2, 0.0, 0.0)

# --- fast-forward Mongol 1279 + Byzantine 0,45
for lid in ["V223", "V224", "V225"]:
    set_shot(lid, k={"mongol-empire": 1, "byzantine-empire": 0.45},
             aktif=["mongol-empire"],
             snap={"mongol-empire": 1279, "byzantine-empire": 1279},
             buang_border=("mongol-empire", "byzantine-empire"))
    shots[lid]["mt"]["marker_lampau"] = [
        {"ev": "ev_071", "lokasi": "Constantinople", "tipe": "titik",
         "tag": "CONSTANTINOPLE", "ukuran_px": 14, "k": 0.45}]
kamera("V223", 1.1, 2.2, 2.6, 2.4)
panel_masuk("V223", shots["V223"]["t_mulai_s"] + 5.3)
shots["V223"]["mt"]["wash"] = {"slug": "mongol-empire",
    "mulai_s": round(shots["V223"]["t_mulai_s"] + 2.6, 3), "durasi_dtk": 0.9}
kamera("V224", 1.1, 1.1, 0.0, 0.0)
kamera("V225", 1.1, 1.1, 0.0, 0.0)

# --- 1241 / 1258 / penutup dunia
set_shot("V227", k={"mongol-empire": 1},
         aktif=["mongol-empire", "duchy-of-greater-poland", "kingdom-of-hungary"],
         snap={"mongol-empire": 1241})
kamera("V227", 2.2, 1.1, 0.0, 1.6)
set_shot("V228", k={"mongol-empire": 1},
         aktif=["mongol-empire", "abbasid-caliphate"],
         snap={"mongol-empire": 1258})
kamera("V228", 2.2, 2.2, 0.0, 1.0)          # pan Legnica->Baghdad 225px
set_shot("V229", k={"mongol-empire": 1}, aktif=["mongol-empire"],
         snap={"mongol-empire": 1258})
kamera("V229", 1.0, 2.2, 0.0, 1.6)
shots["V229"]["mt"]["marker"] = []
shots["V229"]["mt"]["marker_lampau"] = [
    {"ev": "ev_071", "lokasi": "Constantinople", "tipe": "titik",
     "tag": "CONSTANTINOPLE", "ukuran_px": 14, "k": 0.45},
    {"ev": "ev_072", "lokasi": "the steppe", "tipe": "wilayah",
     "tag": "THE STEPPE", "ukuran_px": 14, "k": 0.45}]
shots["V229"]["mt"]["rel"]["aktif"] = None

# --- panel tampil/tahan sesudah masuk digeser
panels = [s for s in plan["shots"] if s.get("event")]
for i, s in enumerate(panels):
    p = s["event"]["panel"]
    nxt = panels[i + 1]["event"]["panel"]["masuk_s_aktual"] if i + 1 < len(panels) else plan["target_durasi"]
    tampil = round(nxt - p["masuk_s_aktual"], 1)
    if s["event"]["id"] == "ev_072":      # tutup awal V224, tanpa kliping
        tampil = round(shots["V224"]["t_mulai_s"] - p["masuk_s_aktual"], 1)
        tahan, fase = tampil, 0.0
    elif s["event"]["id"] == "ev_074":    # tutup akhir V228, tanpa kliping
        tampil = round(shots["V229"]["t_mulai_s"] - p["masuk_s_aktual"], 1)
        tahan, fase = tampil, 0.0
    elif s["event"]["id"] == "ev_071":    # panel selesai sebelum rel ev_072
        tampil = round(shots["V223"]["t_mulai_s"] - 0.5 - p["masuk_s_aktual"], 1)
        tahan, fase = 12.0, round(tampil - 12.0, 1)
    elif tampil >= 16:
        tahan, fase = 12.0, round(tampil - 12.0, 1)
    else:
        tahan, fase = tampil, 0.0
    p.update(tampil_dtk=tampil, tahan_dtk=tahan, fase_peta_dtk=fase)
    s["mt"]["panel"].update(tahan_dtk=tahan, fase_peta_dtk=fase)

plan["skema_catatan"] = plan.get("skema_catatan", []) + [
    "Pasca-olah v3.6 (pasca-olah-plan-v36-segmen-08.py, vonis Opus): wash dipersempit maks 2 aktif, past Byzantine 0,45 saja V223-V225; zoom 7 kaki (2 transit, pan V219/V228, keluar 1,1 V223, masuk V227, keluar 1,0 V229), tanpa Z3; panel ev_068/ev_070 masuk +2,4, ev_072 +5,3 tutup awal V224, ev_074 tutup akhir V228; mask snapshot France 1206, Byzantine/Mongol 1279 (border 1279 belum terdaftar builder: slug dikeluarkan dari border_tampak), Mongol 1241/1258. kamera_awal belum ada di builder: V198 transit mengasumsikan akhir S7 Z2 Prancis (usulan builder)."]
json.dump(plan, open(PLAN, "w"), ensure_ascii=False, indent=1)
print("pasca-olah S8 ok, total", plan["target_durasi"])
