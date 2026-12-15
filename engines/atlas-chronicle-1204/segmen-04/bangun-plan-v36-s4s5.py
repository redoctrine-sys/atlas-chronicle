#!/usr/bin/env python3
"""Perbarui plan S4+S5 pilot 1204 ke naskah v3.6 + aturan wash/zoom baru.

Tanpa render, tanpa rekam. Builder (anim_3menit.py + bangun_rencana_segmen.py)
TIDAK diedit: registri builder masih naskah v3.4.3/v3.5, jadi plan v3.6
dibangun transformasi dari plan/data lama dengan model waktu yang sama
(slot = WAV + jeda antar-baris 0,637; jeda napas wash pertama 1,2; jeda ekor
0,637; panel masuk = t+jeda+onset-0,20; tahan maks 12). Subtitle memakai
build_cues builder plan (impor read-only). Vonis wash/zoom/marker: Opus asli
2026-12-12 (konsultasi satu sesi, dicatat di laporan-plan-v36-segmen-0X.md).
V115 teks baru Opus menunggu rekam izin Skipper: durasi TAKSIRAN, berkas WAV
sengaja tidak ada di vo-v36/ (render akan berhenti, bukan diam-diam memakai
teks lama).
"""
import copy, hashlib, importlib.util, json, os, re, shutil, subprocess, sys, wave
from pathlib import Path

sys.dont_write_bytecode = True
WS = Path.home() / "workspace"
PROD = WS / "produksi-1204"
JEDA = 0.637
V115_TEKS = ("Not every conqueror was rising. Far to the south-west, that same "
             "year, 1204, the Ghurid sultan Muhammad had pushed north to "
             "Andkhud, near the Oxus river — and there, his army was destroyed.")
V115_TAKSIR_DTK = 14.4   # 33 kata @ pace baris lama V115 (24 kata/10,488 dtk)
V115_ONSET_TAKSIR = 0.09

spec = importlib.util.spec_from_file_location(
    "bangun_rencana_segmen",
    WS / "redoctrine-video-skills/skills/story-and-shots/scripts/bangun_rencana_segmen.py")
B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)

# ---------------------------------------------------------------- naskah + VO
naskah_path = PROD / "naskah/naskah-1204-v3.6-padat.md"
naskah_src = naskah_path.read_text(encoding="utf-8")
TEKS = {}
for m in re.finditer(r"^- \*\*(V\d+a?)\*\* \[.*\] — (.+)$", naskah_src, re.M):
    TEKS[m.group(1)] = m.group(2).strip()
TEKS["V115"] = V115_TEKS  # teks pengganti wajib Opus review ulang v3.6

SUMBER_VO = {}   # lid -> (path absolut, label sumber)
for lid in TEKS:
    for d in ("vo-jembatan", "vo-v3.6", "segmen-04/vo", "segmen-05/vo-v35"):
        p = PROD / d / (lid + ".wav")
        if p.exists():
            SUMBER_VO[lid] = (p, d); break

ONSET_KNOWN = {"V073": 0.096, "V074": 0.082, "V076": 0.090, "V098": 0.082,
               "V098a": 0.082, "V106": 0.080, "V111": 0.081, "V134": 0.091,
               "V134a": 0.0}
for seg, rel in ((4, "segmen-04/vo/onset-terukur.json"),
                 (5, "segmen-05/vo-v35/onset-terukur.json")):
    for u in json.loads((PROD / rel).read_text())["unit"]:
        ONSET_KNOWN.setdefault(u["id_baris"], u["onset_s"])

def wav_dur(p):
    with wave.open(str(p), "rb") as w:
        return round(w.getnframes() / w.getframerate(), 3)

def onset_ukur(p):
    out = subprocess.run(
        ["ffmpeg", "-i", str(p), "-af", "silencedetect=noise=-45dB:d=0.05",
         "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.search(r"silence_end: ([\d.]+)", out)
    return round(float(m.group(1)), 3) if m else 0.0

INDEKS = json.loads((PROD / "peta/garis-v4/indeks.json").read_text())["polities"]
NEIGHBORS = {s: v.get("neighbors", []) for s, v in INDEKS.items()}

# ---------------------------------------------------------------- definisi segmen
# state per baris: k (wash), polity (border+label), marker (lokasi,tipe,jenis,tag),
# kamera (zoom, zoom_dari, gerak_durasi, transit_z, transit_durasi, sapuan_tahan)
def K(**kw): return kw
S4_BARIS = ["V073","V074","V075","V076","V077","V078","V079","V080","V081",
            "V082","V082a","V083","V087","V088","V089","V090","V091","V092",
            "V093","V094","V095","V096","V097","V098"]
S5_BARIS = ["V098a","V099","V099a","V100","V106","V107","V108","V110","V111",
            "V112","V113","V114","V115","V116","V117","V118","V119","V118a",
            "V130","V131","V132","V134","V134a","V135"]

def state_s4(lid):
    if lid in ("V073","V074","V075"):
        k, pol = K(**{"mongol-empire":1}), ["mongol-empire"]
        mk = ("the steppe","wilayah","wilayah","THE STEPPE")
    elif lid in ("V076","V077","V078","V079","V080","V081"):
        k = K(**{"kingdom-of-france":1,"angevin-empire":1,"mongol-empire":0.45})
        pol = ["kingdom-of-france","angevin-empire"]
        mk = ("Château Gaillard","titik","city","GAILLARD")
    elif lid in ("V082","V082a","V083","V090","V091","V092","V093","V094","V095","V096"):
        k = K(**{"byzantine-empire":1} | ({"kingdom-of-france":0.45,"angevin-empire":0.45}
              if lid in ("V082","V082a","V083","V087","V088","V089","V090") else {}))
        pol = ["byzantine-empire","republic-of-venice"]
        mk = (("Blachernae","titik","city","BLACHERNAE") if lid=="V094"
              else ("Constantinople","titik","capital","CONSTANTINOPLE"))
    elif lid in ("V087","V088","V089"):
        k = K(**{"byzantine-empire":1,"kingdom-of-france":0.45,"angevin-empire":0.45})
        pol = ["byzantine-empire","republic-of-venice"]
        mk = ("Venice","titik","capital","VENICE")
    else:  # V097 V098
        k, pol = K(**{"byzantine-empire":1}), ["byzantine-empire"]
        mk = ("Constantinople","titik","capital","CONSTANTINOPLE")
    # kamera: transit hanya V076; pan Z2 dekat; Z3 klimaks mulai V091
    kam = {"V073":(2.2,0.989,1.6,None,0.0,0.0),
           "V076":(2.2,2.2,1.6,1.4,1.4,1.0),
           "V082":(2.2,2.2,0.8,None,0.0,0.0),
           "V087":(2.2,2.2,0.8,None,0.0,0.0),
           "V090":(2.2,2.2,0.8,None,0.0,0.0),
           "V091":(3.2,2.2,2.2,None,0.0,0.0)}.get(lid)
    if kam is None:
        z = 3.2 if S4_BARIS.index(lid) >= S4_BARIS.index("V091") else 2.2
        kam = (z,z,0.0,None,0.0,0.0)
    return k, pol, mk, kam, {}

def state_s5(lid):
    snap = {}
    if lid in ("V098a","V099"):
        k, pol = K(**{"byzantine-empire":1}), ["byzantine-empire"]
        mk = ("Constantinople","titik","capital","CONSTANTINOPLE")
    elif lid == "V099a":
        k = K(**{"byzantine-empire":1})
        pol = ["byzantine-empire","latin-empire"]
        mk = ("Constantinople","titik","capital","CONSTANTINOPLE")
    elif lid == "V100":
        k = K(**{"latin-empire":1,"nicaean-empire":1,"empire-of-trebizond":1,
                 "despotate-of-epirus":1,"byzantine-empire":0.45})
        pol = ["latin-empire","nicaean-empire","empire-of-trebizond","despotate-of-epirus"]
        mk = ("Constantinople","titik","capital","CONSTANTINOPLE")
    elif lid in ("V106","V107","V108","V110"):
        k = K(**{"kingdom-of-france":1,"angevin-empire":1,"latin-empire":0.45})
        pol = ["kingdom-of-france","angevin-empire"]
        mk = ("Rouen","titik","city","ROUEN")
        if lid in ("V108","V110"):
            snap = {"kingdom-of-france":1206,"angevin-empire":1206}
    elif lid in ("V111","V112","V113","V114"):
        k = K(**{"mongol-empire":1,"kingdom-of-france":0.45,"angevin-empire":0.45})
        pol = ["mongol-empire"]
        mk = ("the steppe","wilayah","wilayah","THE STEPPE")
        snap = {"kingdom-of-france":1206,"angevin-empire":1206}
    elif lid == "V115":
        # Khwarezm ikut k=1 sejak V115 (bukan V116 vonis Opus): gerbang S7+dua-pihak
        # menuntut wash pertama di shot panel; penyimpangan dicatat di laporan.
        k = K(**{"ghurid-dynasty":1,"khwarezmid-empire":1,"mongol-empire":0.45})
        pol = ["ghurid-dynasty","khwarezmid-empire"]
        mk = ("Andkhud","titik","battle","ANDKHUD")
    elif lid in ("V116","V117","V118","V119","V118a"):
        k = K(**{"ghurid-dynasty":1,"khwarezmid-empire":1,"mongol-empire":0.45})
        pol = ["ghurid-dynasty","khwarezmid-empire"] + (["kara-khitans"] if lid=="V116" else [])
        mk = ("Andkhud","titik","battle","ANDKHUD")
        if lid != "V116": snap = {"ghurid-dynasty":1206}
    else:  # V130..V135
        k = K(**{"ayyubid-sultanate":1,"ghurid-dynasty":0.45,"khwarezmid-empire":0.45})
        if lid == "V135": k = K(**{"ayyubid-sultanate":0.45})
        pol = ["ayyubid-sultanate"]
        mk = (("Tiberias","titik","city","TIBERIAS") if lid=="V134"
              else ("Fustat","titik","capital","FUSTAT"))
        snap = {"ghurid-dynasty":1206}
    # V098a: kaki masuk 0,989->3,2 wajib selama builder belum punya kamera_awal
    # (tanpa gerak, builder mulai di pusat dunia dan tag Konstantinopel hilang).
    kam = {"V098a":(3.2,0.989,1.6,None,0.0,0.0),
           "V106":(2.2,3.2,2.0,None,0.0,0.0),
           "V111":(2.2,2.2,1.6,1.4,1.4,1.0),
           "V115":(2.2,2.2,1.1,None,0.0,0.0),
           "V130":(2.2,2.2,0.95,None,0.0,0.0)}.get(lid)
    if kam is None:
        z = 3.2 if S5_BARIS.index(lid) <= S5_BARIS.index("V100") else 2.2
        kam = (z,z,0.0,None,0.0,0.0)
    return k, pol, mk, kam, snap

SEG = {
 4: dict(baris=S4_BARIS, state=state_s4, wash_pertama={"V073":0.9,"V076":0.9},
         jeda={"V073":"lompat_narasi","V076":"transit_z"},
         wash_sudah=["angevin-empire","byzantine-empire"]),
 5: dict(baris=S5_BARIS, state=state_s5, wash_pertama={"V100":0.85,"V115":0.9},
         jeda={"V100":"lompat_narasi","V115":"transit_z"},
         wash_sudah=["angevin-empire","ayyubid-sultanate","byzantine-empire",
                     "kingdom-of-france","mongol-empire"]),
}

# ---------------------------------------------------------------- event baru
def siapkan_data(seg):
    d = PROD / f"segmen-0{seg}"
    data = json.loads((d / f"data-event-segmen-0{seg}.json").read_text())
    old_baris = {r["id"]: r for r in data["baris"]}
    baris = []
    for lid in SEG[seg]["baris"]:
        r = dict(old_baris.get(lid) or {"id": lid, "bab": "II.2"})
        r["teks"] = TEKS[lid]
        baris.append(r)
    data["baris"] = baris
    ev = {e["id"]: e for e in data["events"]}
    if seg == 4:
        ev["ev_040"].update(lines=["V083"],
            kartu="1204: Enrico Dandolo, the blind doge, led the Venetians at Constantinople.",
            polity_pihak=["byzantine-empire","republic-of-venice"],
            tanggal_sumber="naskah V083 (lembar fakta V1)")
        ev["ev_041"].update(kartu="Dandolo's signature: clear in 1174, sprawling in 1176.",
            polity_pihak=["byzantine-empire","republic-of-venice"])
        for eid in ("ev_042","ev_044"):
            ev[eid]["polity_pihak"] = ["byzantine-empire","republic-of-venice"]
        data["nama_wajib_baris"] = {"V074":[{"jenis":"dinamis","nama":"Mongols","polity":"Mongols"}]}
        data["label_tambahan"] = [{
            "alasan":"Wash Mongol beat Kereit 1203: label 'Mongols' (bukan Mongol Empire, penahan Opus S4 v1); jangkar centroid Cliopatria 1206, spec utara jangkar.",
            "label":"Mongols","leader_line":True,"polity":"Mongols",
            "shot":["SH001","SH002","SH003"],"slug":"mongol-empire",
            "spec_x":2892.2,"spec_y":455.0,"x":2892.2,"y":530.9}]
        data["catatan"] = [
          "v3.6 2026-12-12: V073/V076 klausa jembatan vo-jembatan, V074+V098 vo-v3.6, mitos kebutaan V084-V086 dipotong (ev_040 = V083 saja, kartu baru vonis Opus; kartu ev_041 ikut diganti). 24 baris/shot.",
          "Wash dipersempit (vonis Opus 2026-12-12): Mongol k=1 V073-V075 lalu 0,45 V076-V081 lalu padam; Prancis+Angevin k=1 V076-V081 lalu 0,45 V082-V090; Byzantine k=1 TANPA TURUN V082-V098 (kedipan klimaks lama diperbaiki, termasuk sisipan tanda tangan 1174); Venesia label+border (belum ada mask). Wash pertama Mongol V073 + Prancis V076, jeda napas 1,2 masing-masing.",
          "Zoom (vonis Opus): transit out-in hanya V076 stepa->Gaillard (0,55 frame, 1,4+1,0+1,6); Gaillard->Konstantinopel, Konstantinopel<->Venesia pan lurus Z2 0,8; Z3 klimaks mulai V091 ditahan sampai akhir segmen (= awal S5). Kaki zoom 3 di dalam segmen + 1 masuk segmen (kamera_awal belum ada di builder, usulan).",
          "Tirai THE FALL penanda sebelum V091, belum diintegrasikan. Label Mongols dipertahankan; kredit Delacroix dibungkus baris oleh builder (penahan Opus S4 v1)."]
    else:
        ev["ev_049"].update(lines=["V098a","V099","V099a"],
            kartu="9 May 1204: Baldwin of Flanders was chosen emperor.")
        ev["ev_050"].update(lines=["V106","V107","V108","V110"], tempat="Rouen",
            marker_jenis="city")
        ev["ev_052"].update(lines=["V115","V116","V117","V118","V119","V118a"])
        ev["ev_053"].update(lines=["V130","V131","V132","V134","V134a","V135"],
            kartu="December 1204: Maimonides died at Fustat; he was buried at Tiberias.")
        if "ev_081" not in ev: data["events"].append({
            "aset":"s54-v101-trebizond-berdiri","dir":30,
            "gerak":{"fokus":[0.5,0.45],"jenis":"push_in","skala":[1.04,1.08]},
            "id":"ev_081","jenis_beat":"ADEGAN",
            "kartu":"Latin, Nicaea, Trebizond, and Epirus divided the Byzantine wreck.",
            "keluarga":"B","lines":["V100"],"marker_jenis":"capital",
            "pendamping_dari":None,"polity":"latin-empire",
            "polity_pihak":["latin-empire","nicaean-empire","empire-of-trebizond","despotate-of-epirus"],
            "rel_tanggal":"1204","rel_teks":"Four Successor States","start":"V100",
            "subject":"Four Successor States","tanggal_presisi":"tahun",
            "tanggal_sumber":"naskah V100 (direktori#30 Trebizond + lembar fakta)",
            "tempat":"Constantinople","ticker":"1204","wilayah":"balkans"})
        data["events"].sort(key=lambda e: SEG[5]["baris"].index(e["start"]))
        data["lokasi_latlon"]["Tiberias"] = [32.795, 35.531]
        data["nama_wajib_baris"] = {
            "V100":[{"jenis":"dinamis","nama":n,"polity":n} for n in
                    ("Latin Empire","Nicaean Empire","Empire of Trebizond","Despotate of Epirus")],
            "V107":[{"jenis":"tag","nama":"Rouen","tag":"ROUEN"}],
            "V112":[{"jenis":"dinamis","nama":"Mongols","polity":"Mongols"}],
            "V115":[{"jenis":"tag","nama":"Andkhud","tag":"ANDKHUD"}],
            "V134":[{"jenis":"tag","nama":"Tiberias","tag":"TIBERIAS"}]}
        data["pudar_narasi"] = {
            "V100":{"slug":"byzantine-empire","tag":"CONSTANTINOPLE","kata":"three",
                    "durasi_dtk":1.8,
                    "alasan":"VO 'three Greek states': wash+border+tag Byzantine memudar, titik Konstantinopel tetap (vonis Opus)."},
            "V118a":{"slug":"khwarezmid-empire","tag":"ANDKHUD","kata":"destroy",
                     "durasi_dtk":1.8,
                     "alasan":"VO 'would destroy its empire': wash Khwarezm turun di kata destroy (vonis Opus); tag Andkhud ikut faktor pudar builder."}}
        anchors = {  # slug: (polity, label, x, y, spec_x, spec_y) jangkar mask paket A, spec vonis Opus
            "latin-empire":("Latin Empire","Latin Empire",2176.3,615.1,2100,505),
            "nicaean-empire":("Nicaean Empire","Nicaea",2195.0,627.9,2220,710),
            "empire-of-trebizond":("Empire of Trebizond","Trebizond",2260.5,605.0,2350,505),
            "despotate-of-epirus":("Despotate of Epirus","Epirus",2113.8,617.7,1920,560)}
        data["label_tambahan"] = [
            {"alasan":"Empat negara penerus V100: label dinamis spec manual vonis Opus, jangan hidupkan overlay M1; jangkar centroid mask paket A snapshot 1206.",
             "label":lab,"leader_line":False,"polity":pol,
             "shot":["SH003","SH004"] if slug=="latin-empire" else ["SH004"],
             "slug":slug,"spec_x":sx,"spec_y":sy,"x":x,"y":y}
            for slug,(pol,lab,x,y,sx,sy) in anchors.items()] + [{
            "alasan":"Wash Mongol beat Naiman 1204: label 'Mongols' (bukan Mongol Empire); tampil mulai V112 karena label tertutup panel 4px pada frame transit V111 (vonis Opus: tunda, jangan geser spec).",
            "label":"Mongols","leader_line":True,"polity":"Mongols",
            "shot":["SH010","SH011","SH012"],"slug":"mongol-empire",
            "spec_x":2892.2,"spec_y":455.0,"x":2892.2,"y":530.9}]
        data["catatan"] = [
          "v3.6 2026-12-12: V098a+V134+V134a vo-v3.6, V106+V111 klausa jembatan, V109+V133 dipotong, urutan V118->V119->V118a->V130 (vonis Opus), V115 teks BARU Opus MENUNGGU REKAM izin Skipper (durasi taksiran 14,4 dtk, WAV sengaja tidak ada). 24 baris/shot. ev_081 baru untuk V100 (still s54 Trebizond, ledger LOLOS; cek mata).",
          "Wash dipersempit (vonis Opus): Byzantine k=1 V098a-V099a, pudar di 'three' V100; empat penerus k=1 V100 (pengecualian maks-2, sesaat; bertahap per kata butuh builder) + tahan peta 1,5 dtk sesudah V100; Prancis+Angevin k=1 V106-V110 snapshot 1206 mulai V108, Latin 0,45; Mongol k=1 V111-V114 label Mongols mulai V112, Prancis+Angevin 0,45; Ghurid+Khwarezm k=1 V115-V118a (Khwarezm dimajukan dari V116 vonis Opus demi gerbang S7/dua-pihak) (Ghurid snapshot 1206 mulai V117, Khwarezm pudar di 'destroy' V118a, Qara Khitai label+border V116, Mongol 0,45 sebutan sambil lalu V118a); Ayyubid k=1 V130-V134a titik Tiberias V134, Ghurid+Khwarezm 0,45; V135 Ayyubid 0,45 saja. Bulgaria TIDAK di-wash S5 (simpan V137a).",
          "Zoom (vonis Opus): awal Z3 Konstantinopel = akhir S4 (tanpa kaki masuk); V106 Z3->Z2+pan Rouen 2,0 (1 kaki); transit hanya V111 Rouen->stepa (0,55 frame); stepa->Andkhud pan 1,1, Andkhud->Fustat pan 0,95, Fustat->Tiberias diam. Total 3 kaki. Marker Rouen titik+tag ROUEN (perbaiki leader tag wilayah Normandy 3,61px); label wilayah Normandy tanpa leader belum didukung builder (usulan)."]
    data["naskah"] = "produksi-1204/naskah/naskah-1204-v3.6-padat.md"
    data["wash_pertama"] = SEG[seg]["wash_pertama"]
    return data

# ---------------------------------------------------------------- bangun plan
def bangun(seg):
    d = PROD / f"segmen-0{seg}"
    cfg = SEG[seg]; baris = cfg["baris"]
    data = siapkan_data(seg)
    old_plan = json.loads((d / f"shot-plan-segmen-0{seg}.json").read_text())
    old_shot = {s["baris"][0]: s for s in old_plan["shots"]}
    # VO: durasi/onset/sumber + vo-v36 symlink + manifest
    vo_dir = d / "vo-v36"; vo_dir.mkdir(exist_ok=True)
    dur, onset, unit = {}, {}, []
    for lid in baris:
        if lid == "V115":
            dur[lid], onset[lid] = V115_TAKSIR_DTK, V115_ONSET_TAKSIR
            unit.append({"id_baris":lid,"berkas":None,"teks_kanon":TEKS[lid],
                "durasi_dtk":dur[lid],"onset_s":onset[lid],
                "status":"MENUNGGU-REKAM-IZIN-SKIPPER teks baru Opus; durasi taksiran"})
            continue
        src, label = SUMBER_VO[lid]
        link = vo_dir / (lid + ".wav")
        if link.is_symlink() or link.exists(): link.unlink()
        link.symlink_to(os.path.relpath(src, vo_dir))
        dur[lid] = wav_dur(src)
        onset[lid] = ONSET_KNOWN.get(lid)
        if onset[lid] is None: onset[lid] = onset_ukur(src)
        unit.append({"id_baris":lid,"berkas":lid+".wav","teks_kanon":TEKS[lid],
                     "durasi_dtk":dur[lid],"onset_s":onset[lid],"sumber":label})
    # waktu: slot = wav+jeda (+jeda napas wash pertama) (+tahan V100) (+ekor)
    jeda = {lid: (1.2 if lid in cfg["jeda"] else 0.0) for lid in baris}
    tahan = {"V100": 1.5} if seg == 5 else {}
    t, t_start, slot = 0.0, {}, {}
    for i, lid in enumerate(baris):
        t_start[lid] = round(t, 3)
        s = dur[lid] + JEDA + jeda[lid] + tahan.get(lid, 0.0)
        if i == len(baris) - 1: s += JEDA  # jeda ekor
        slot[lid] = round(s, 3); t = round(t + s, 3)
    total = t
    # event: panel masuk/tampil/tahan
    events = []
    for rec in data["events"]:
        e = dict(rec); e["end"] = rec["lines"][-1]
        masuk = max(round(t_start[e["start"]] + jeda[e["start"]] + onset[e["start"]] - 0.20, 3), 0.0)
        e.update(masuk_s=masuk, masuk_s_aktual=masuk)
        events.append(e)
    for j, e in enumerate(events):
        nxt = events[j+1]["masuk_s_aktual"] if j+1 < len(events) else total
        e["tampil_dtk"] = round(nxt - e["masuk_s_aktual"], 1)
        e["tahan_dtk"] = 12.0 if e["tampil_dtk"] >= 16 else e["tampil_dtk"]
        e["fase_peta_dtk"] = round(e["tampil_dtk"] - e["tahan_dtk"], 1)
        if e["id"] == "ev_081":
            # Panel ditutup 5,5 dtk: empat label penerus + wash V100 harus
            # terlihat di fase peta (cek_label_dinamis_tampil GAGAL: Latin/
            # Trebizond alpha 0 sepanjang shot tertutup panel + label lain).
            e["tahan_dtk"] = 5.5
            e["fase_peta_dtk"] = round(e["tampil_dtk"] - 5.5, 1)
    ev_by_start = {e["start"]: e for e in events}
    ev_by_line = {lid: e for e in events for lid in e["lines"]}
    # rel tampil + marker lampau (pola builder)
    introduced, rel_state, riwayat = [], {}, {}
    shots = []
    for idx, lid in enumerate(baris, 1):
        sid = "SH%03d" % idx
        r = next(x for x in data["baris"] if x["id"] == lid)
        ev = ev_by_line.get(lid); e = ev_by_start.get(lid)
        if e and not e.get("pendamping_dari"): introduced.append(e["id"])
        rel_state[lid] = list(introduced[-12:])
        k, pol, mk, kam, snap = cfg["state"](lid)
        border = list(dict.fromkeys([p for a in pol for p in [a] + NEIGHBORS.get(a, [])]))
        past = [p for p in reversed(riwayat.get(r["bab"], [])) if not ev or p[0] != ev["id"]]
        marker_lampau = [{"ev":eid,"lokasi":tmp,
            "tipe":"wilayah" if tmp.lower() in B.WILAYAH_LOKASI else "titik",
            "tag":B.TAG_SINGKAT.get(tmp, tmp.upper()),
            "ukuran_px":14 if i < 6 else 5, "k":0.45 if i < 6 else 0}
            for i,(eid,tmp) in enumerate(past)]
        if e: riwayat.setdefault(r["bab"], []).append((e["id"], e["tempat"]))
        zoom, zoom_dari, gerak_dur, transit_z, transit_dur, sap_tahan = kam
        kamera = {"zoom":zoom,"zoom_dari":zoom_dari,
            "mulai_s": t_start[lid] if lid in cfg["wash_pertama"] else (e["masuk_s_aktual"] if e else t_start[lid]),
            "gerak_durasi_s":gerak_dur,"easing":"sine_in_out","drift_pct_per_dtk":0.0,
            "transit_z":transit_z,"transit_durasi_s":transit_dur,
            "sapuan_bab":False,"sapuan_tahan_dtk":sap_tahan}
        mt = {"event": e["id"] if e else None, "ketuk": "panel" if e else "peta",
              "panel": None, "ticker": ev["ticker"] if ev else None,
              "rel": {"aktif": ev["id"] if ev else None, "tampil": rel_state[lid],
                      "keluarga": ev["keluarga"] if ev else "-"},
              "polity_aktif": pol, "border_tampak": border, "k": k,
              "wash": ({"mulai_s":t_start[lid],"durasi_dtk":cfg["wash_pertama"][lid]}
                       if lid in cfg["wash_pertama"] else None),
              "m1_m2":"sembunyi",
              "marker":[{"tipe":mk[1],"jenis":mk[2],"lokasi":mk[0],"tag":mk[3],
                         "keadaan":"aktif","ukuran_px":22,"k":1}],
              "marker_lampau":marker_lampau, "kamera":kamera,
              "transisi":{"panel_x":16,"cincin_denyut":bool(e)},
              "sfx_popup":bool(e)}
        if snap: mt["wash_snapshot"] = snap
        pud = (data.get("pudar_narasi") or {}).get(lid)
        if pud:
            mulai = round(t_start[lid] + jeda[lid] + onset[lid]
                          + (TEKS[lid].index(pud["kata"]) / len(TEKS[lid])) * dur[lid], 3)
            mt["pudar"] = [dict(pud, mulai_s=mulai)]
        nw = (data.get("nama_wajib_baris") or {}).get(lid)
        if nw: mt["nama_wajib"] = nw
        # panel_x bergantian per panel masuk (pola builder)
        event_obj = None
        if e:
            n_panel = sum(1 for x in events if x["masuk_s_aktual"] <= e["masuk_s_aktual"]) - 1
            mt["transisi"] = {"panel_x": 16 if n_panel % 2 == 0 else 210, "cincin_denyut": True}
            gerak_ev = dict(e["gerak"]); gerak_ev.update(easing="sine_in_out", parallax=False)
            asal = e.get("asal","ai-ala-delacroix")
            panel_mt = {"judul":e["rel_teks"],"teks":e["kartu"],"mode":"fakta",
                "sumber_baris":lid,"aset_ref":e["aset"],"asal":asal,
                "kredit":e.get("kredit"),"label_ai":e.get("label_ai",True),
                "gerak":gerak_ev,"reframe":None,"tahan_dtk":e["tahan_dtk"],
                "fase_peta_dtk":e["fase_peta_dtk"]}
            mt["panel"] = panel_mt
            event_obj = {"id":e["id"],"direktori":e.get("dir"),"sumber_baris":lid,
                "baris":list(e["lines"]),"ticker":e["ticker"],
                "tanggal_presisi":e["tanggal_presisi"],"tanggal_sumber":e["tanggal_sumber"],
                "keluarga":e["keluarga"],"mode":"panel","polity_pihak":list(e["polity_pihak"]),
                "offset_s":0.0,"offset_sumber":"nol-kata-kunci-dtk",
                "rel":{"tanggal":e["rel_tanggal"],"teks":e["rel_teks"],"keluarga":e["keluarga"],
                       "kilas_balik": e["id"]=="ev_041","lompat_maju":False},
                "pendamping_dari":e.get("pendamping_dari"),
                "panel":{"aset":e["aset"],"judul":e["rel_teks"],"teks":e["kartu"],
                    "mode":"fakta","status_teks":"kartu-fakta","sumber_baris":lid,
                    "asal":asal,"kredit":e.get("kredit"),"label_ai":e.get("label_ai",True),
                    "gerak":gerak_ev,"reframe":None,"tampil_dtk":e["tampil_dtk"],
                    "tahan_dtk":e["tahan_dtk"],"fase_peta_dtk":e["fase_peta_dtk"],
                    "digabung_ke":None,"masuk_s":e["masuk_s"],
                    "masuk_s_aktual":e["masuk_s_aktual"],"sinkron_keputusan":"normal",
                    "s7_geser_dtk":0.0,"tunggu_dtk":0.0}}
        base = copy.deepcopy(old_shot.get(lid) or old_shot[baris[0]])
        cues = B.build_cues(TEKS[lid], dur[lid], t_start[lid] + jeda[lid],
                            onset[lid], rentang_suara=True)
        base.update(id=sid, baris=[lid], bab=r["bab"], teks=TEKS[lid],
            klaim_narasi=TEKS[lid], durasi=slot[lid],
            wav="vo-v36/%s.wav" % lid, durasi_wav_dtk=dur[lid],
            onset_s=onset[lid], onset_metode="silencedetect-terukur",
            t_mulai_s=t_start[lid], t_selesai_s=round(t_start[lid]+slot[lid],3),
            jeda_pra_vo_dtk=jeda[lid], event=event_obj, mt=mt,
            subtitle={"cues":cues}, sinkron_catatan=None)
        base.pop("jeda_alasan", None)
        if jeda[lid]: base["jeda_alasan"] = cfg["jeda"][lid]
        if e:
            base.update(jenis_beat=e["jenis_beat"],
                kelas="ARSIP-STILL" if e.get("asal")=="delacroix-asli" else "ILUSTRASI-GENERATE",
                rute="cari" if e.get("asal")=="delacroix-asli" else "generate",
                metode="ARSIP-STILL" if e.get("asal")=="delacroix-asli" else "GEMINI-GENERATE",
                pengeksekusi="footage-finder" if e.get("asal")=="delacroix-asli" else "kowalski-browser",
                gerak="kamera", aset_ref=e["aset"],
                label_layar=None if e.get("asal")=="delacroix-asli" else "AI generated",
                brief=("cari berkas sumber ≥1280 px (Wikimedia Commons)"
                       if e.get("asal")=="delacroix-asli" else
                       "Panel %s: %s — gaya Delacroix, %s; tokoh dari belakang/jauh/siluet, wajah tidak terlihat; tanpa benda anakronistik."
                       % (e["subject"], TEKS[lid][:110], e["tempat"])),
                bukti_visual="Still panel %s ala Delacroix; %s dikenali; tanpa wajah tokoh terlihat"
                             % (e["subject"], e["tempat"]))
        else:
            base.update(jenis_beat="LOKASI", kelas="PETA", rute="buat",
                metode="PETA-V4", pengeksekusi="skrip-renderer", gerak="bangun",
                aset_ref=None, label_layar=None, brief=None,
                bukti_visual="Peta v4 %s; panel %s tetap tampil" % (mk[0], ev["subject"] if ev else "—"))
        if lid == "V115":
            base["vo_status"] = "MENUNGGU-REKAM-IZIN-SKIPPER: teks baru Opus, durasi taksiran %.1f dtk, WAV belum ada" % dur[lid]
            base["onset_metode"] = "taksiran-menunggu-rekam"
        if lid in tahan:
            base["tahan_peta_dtk"] = tahan[lid]
        shots.append(base)
    plan = {"proyek":"The World When Constantinople Fell (1198–1210)",
        "format":"map-timeline","versi_skema":2,
        "versi_rencana":f"segmen-0{seg}-v36",
        "naskah":{"berkas":"produksi-1204/naskah/naskah-1204-v3.6-padat.md",
                  "sha256":hashlib.sha256(naskah_path.read_bytes()).hexdigest(),
                  "baris":baris},
        "perangkat":[],"target_durasi":total,
        "durasi_bicara_dtk":round(sum(dur.values()),3),"faktor_jeda":None,
        "jeda_antar_baris_dtk":JEDA,"fps":30,
        "rentang_bab":old_plan["rentang_bab"],"shots":shots,
        "tag_tanpa_vo":[],"skema_catatan":data["catatan"],
        "lokasi_latlon":data.get("lokasi_latlon",{}),
        "label_tambahan":data["label_tambahan"],
        "jeda_ekor_dtk":JEDA,"wash_sudah":cfg["wash_sudah"],"s7_mode":"jeda-napas"}
    if data.get("tirai_penanda"):
        pen = []
        for tp in data["tirai_penanda"]:
            dd = dict(tp)
            dd["t_mulai_s"] = next(s["t_mulai_s"] for s in shots if s["baris"]==[tp["sebelum_baris"]])
            pen.append(dd)
        plan["tirai_penanda"] = pen
    # tulis (backup sekali)
    for nama in (f"data-event-segmen-0{seg}.json", f"shot-plan-segmen-0{seg}.json",
                 f"env-segmen-0{seg}.sh", f"label-dinamais-segmen-0{seg}.json",
                 f"label-dinamais-detail-segmen-0{seg}.json"):
        src, bak = d/nama, d/(nama+".bak-pre-v36-20261212")
        if src.exists() and not bak.exists(): shutil.copy2(src, bak)
    (d / f"data-event-segmen-0{seg}.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    (d / f"shot-plan-segmen-0{seg}.json").write_text(
        json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
    (vo_dir / "vo-manifest.json").write_text(json.dumps(
        {"naskah":"v3.6 (+V115 teks Opus menunggu rekam)","unit":unit},
        ensure_ascii=False, indent=2), encoding="utf-8")
    (vo_dir / ("timeline-segmen-0%d.json" % seg)).write_text(json.dumps(
        {"jeda_antar_baris_dtk":JEDA,"total_segmen_dtk":round(total-JEDA-sum(jeda.values())-sum(tahan.values()),3),
         "timeline":{lid:{"mulai_file":t_start[lid]} for lid in baris}},
        ensure_ascii=False, indent=2), encoding="utf-8")
    (vo_dir / "onset-terukur.json").write_text(json.dumps(
        {"unit":[{"id_baris":lid,"onset_s":onset[lid]} for lid in baris]},
        ensure_ascii=False, indent=2), encoding="utf-8")
    env = (d / f"env-segmen-0{seg}.sh").read_text()
    env = re.sub(r"MC_RENTANG=SH001-SH\d+", f"MC_RENTANG=SH001-SH{len(baris):03d}", env)
    env = re.sub(r"MC_T_END=[\d.]+", f"MC_T_END={total}", env)
    env = ("# Env gerbang/render segmen %d plan v3.6 (2026-12-12): total %.3f dtk, "
           "%d shot. Render DITAHAN%s.\n" % (seg, total, len(baris),
           " (V115 menunggu rekam izin Skipper)" if seg==5 else "")) + \
          "\n".join(l for l in env.splitlines() if not l.startswith("#")) + "\n"
    (d / f"env-segmen-0{seg}.sh").write_text(env)
    if seg == 5:
        link = d / "still-tautan/pnl-s54-v101-trebizond-berdiri.png"
        if not link.exists():
            link.symlink_to("../still/s54-v101-trebizond-berdiri.png")
    print(f"S{seg}: {len(baris)} shot total {total} bicara {plan['durasi_bicara_dtk']}")
    return plan

if __name__ == "__main__":
    for seg in (4, 5): bangun(seg)
