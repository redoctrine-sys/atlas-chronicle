#!/usr/bin/env python3
"""Plan uji S1 aturan baru (2026-12-12, izin Skipper "Render s1").

Transformasi plan segmen-01 v4 (render v10) -> plan uji v3.6:
- VO baru V008/V013 (vo-v3.6) + klausa jembatan V024 (vo-jembatan);
  slot = durasi WAV + 0,637, semua waktu absolut sesudahnya digeser.
- Wash prolog dinyalakan bergantian (syarat Opus review ulang v3.6):
  Bizantium V005, Angevin (Inggris-Normandia) V006, stepa/Mongol V007
  (tanpa label "Mongol Empire"), Mesir/Ayyubid V010, Mongol lagi fase-2
  V011. Aturan wash dipersempit: yang dibahas k=1 sampai jendelanya
  selesai, lampau 0,45 maks 2, padam per pergantian jendela.
  Panel shot wash-pertama ditunda 1,05 dtk dari awal shot supaya urutan
  penanda visual terbaca: sapuan kamera -> wash menyala (0,9 dtk)
  -> panel masuk (margin 0,15).
- Zoom aturan baru (vonis Opus zoom): Z2 tingkat kerja, Z3 hanya SH001
  (klimaks pembuka), Z1 hanya kalimat dunia SH004/SH012(-013), tanpa
  transit out-in (tak ada pindah >=0,30 frame di S1 sesudah prolog
  ditahan pan), pan lurus, drift 0. Target 5 kaki zoom.
- Tirai PRE FALL + pengumum TIDAK di plan (builder render belum
  mendukung shot tirai): dirakit sesudah render (rakit-uji-v36.py).
"""
import copy
import hashlib
import json
from pathlib import Path

SEG = Path("../../segmen-01")
UJI = SEG / "uji-v36"
JEDA = 0.637

BARU = {  # baris -> (wav relatif plan uji, durasi, onset, teks)
    "V008": ("../../vo-v3.6/V008.wav", 3.314, 0.087,
             "Within twelve years, all of that would change."),
    "V013": ("../../vo-v3.6/V013.wav", 8.184, 0.085,
             "To see how, go back to 1198 — and watch the whole world, "
             "from England to China, as Constantinople falls."),
    "V024": ("../../vo-jembatan/V024.wav", 15.010, 0.073,
             "Why did the crusade never reach it? Go back to its "
             "beginning. In November 1199, at a tournament at Écry, in "
             "France, two great lords had taken the cross — and the "
             "crusade's army began to gather."),
}

# kamera per shot: (zoom, gerak_durasi) — zoom_dari dihitung berurutan.
KAMERA = {
    "SH001": (3.2, 2.2), "SH002": (3.2, 0.0), "SH003": (3.2, 0.0),
    "SH004": (1.02, 1.6), "SH005": (2.2, 1.6), "SH006": (2.2, 2.0),
    "SH007": (2.2, 2.0), "SH008": (2.2, 0.0), "SH009": (2.2, 2.0),
    "SH010": (2.2, 1.2), "SH011": (2.2, 1.2), "SH012": (1.02, 1.6),
    "SH013": (1.02, 0.0), "SH014": (2.2, 1.6), "SH015": (2.2, 1.2),
    "SH025": (2.2, 1.2), "SH026": (2.2, 1.0), "SH027": (2.2, 0.0),
}
# wash per shot: (k dict, polity_aktif, sweep: None|'shot'|'fase2')
WASH = {
    "SH005": ({"byzantine-empire": 1}, ["byzantine-empire"], "shot"),
    "SH006": ({"angevin-empire": 1, "byzantine-empire": 0.45},
              ["angevin-empire"], "shot"),
    "SH007": ({"mongol-empire": 1, "angevin-empire": 0.45},
              ["mongol-empire"], "shot"),
    "SH008": ({"mongol-empire": 0.45}, [], None),
    "SH009": ({}, ["republic-of-venice"], None),
    "SH010": ({"ayyubid-sultanate": 1}, ["ayyubid-sultanate"], "shot"),
    "SH011": ({"mongol-empire": 1, "ayyubid-sultanate": 0.45},
              ["republic-of-pisa"], "fase2"),
    "SH012": ({"mongol-empire": 0.45, "ayyubid-sultanate": 0.45}, [], None),
    "SH013": ({}, [], None),
    "SH014": ({}, ["papal-states"], None),
    "SH015": ({"ayyubid-sultanate": 1}, ["ayyubid-sultanate"], "shot"),
}
PANEL_TUNDA = set()  # panel tunda dicabut: memutus sinkron rel (cek_rel)
# kamera pan/zoom selesai tepat saat panel masuk (signpost visual:
# sapuan kamera + wash menyala -> panel), kecuali shot dunia/rewind.
KAMERA_AWAL = {"SH004", "SH005", "SH006", "SH007", "SH009", "SH010",
               "SH011", "SH015", "SH025", "SH026"}
PANEL_TUNDA_V024 = 3.087  # panel Écry masuk saat "In November 1199"


def cues_baru(teks, t_mulai, onset, durasi):
    """Cue subtitle sederhana: <=42 kar/baris, 2 baris/cue, proporsional."""
    kata = teks.split()
    baris, kini = [], ""
    for w in kata:
        if kini and len(kini) + 1 + len(w) > 42:
            baris.append(kini)
            kini = w
        else:
            kini = (kini + " " + w).strip()
    if kini:
        baris.append(kini)
    # seimbangkan: baris terakhir jangan 1 kata (gerbang subtitle)
    while len(baris) >= 2 and len(baris[-1].split()) < 2 \
            and len(baris[-2].split()) > 2:
        p = baris[-2].split()
        baris[-1] = p.pop() + " " + baris[-1]
        baris[-2] = " ".join(p)
    grup = [baris[i:i + 2] for i in range(0, len(baris), 2)]
    total_kar = sum(len(" ".join(g)) for g in grup)
    cues, t = [], t_mulai + onset
    for g in grup:
        kar = len(" ".join(g))
        d = durasi * kar / total_kar
        cues.append({"teks": g, "mulai_s": round(t, 3),
                     "selesai_s": round(t + d, 3),
                     "karakter_per_detik": round(kar / d, 1)})
        t += d
    return cues


def geser(obj, delta, kunci):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in kunci and isinstance(v, (int, float)):
                obj[k] = round(v + delta, 3)
            else:
                geser(v, delta, kunci)
    elif isinstance(obj, list):
        for v in obj:
            geser(v, delta, kunci)


KUNCI_WAKTU = {"t_mulai_s", "t_selesai_s", "mulai_s", "selesai_s",
               "masuk_s", "masuk_s_aktual", "tutup_s", "slap_s",
               "dari_s", "sampai_s", "tiba_s", "kamera_pindah_s",
               "kamera_tiba_s", "panel_tutup_s", "tampil_s"}


def main():
    plan = json.loads((SEG / "shot-plan-segmen-01.json").read_text())
    indeks = json.loads(Path(
        "../../peta/garis-v4/indeks.json"
    ).read_text())["polities"]
    neighbors = {s: v.get("neighbors", []) for s, v in indeks.items()}

    # 1) geser waktu + ganti VO/teks/cue baris baru
    delta = 0.0
    for sh in plan["shots"]:
        lid = sh["baris"][0]
        if delta:
            geser(sh, delta, KUNCI_WAKTU)
        if lid in BARU:
            wav, dur, onset, teks = BARU[lid]
            slot_lama = round(sh["t_selesai_s"] - sh["t_mulai_s"], 3)
            slot_baru = round(dur + JEDA, 3)
            sh["wav"] = wav
            sh["durasi_wav_dtk"] = dur
            sh["onset_s"] = onset
            sh["teks"] = teks
            sh["klaim_narasi"] = teks
            sh["durasi"] = slot_baru
            sh["t_selesai_s"] = round(sh["t_mulai_s"] + slot_baru, 3)
            sh["subtitle"] = {"cues": cues_baru(
                teks, sh["t_mulai_s"], onset, dur)}
            delta = round(delta + slot_baru - slot_lama, 3)
        else:
            sh["wav"] = "../vo/%s.wav" % lid
    total = round(plan["target_durasi"] + delta, 3)
    plan["target_durasi"] = total
    plan["durasi_bicara_dtk"] = round(
        sum(s["durasi_wav_dtk"] for s in plan["shots"]), 3)
    plan["versi_rencana"] = "segmen-01-uji-v36"
    naskah = Path("../../naskah/"
                  "naskah-1204-v3.6-padat.md").read_bytes()
    plan["naskah"] = {
        "berkas": "produksi-1204/naskah/naskah-1204-v3.6-padat.md",
        "sha256": hashlib.sha256(naskah).hexdigest(),
        "baris": plan["naskah"]["baris"],
    }

    # 2) panel tunda (wash-pertama + V024) sebelum tahan dihitung ulang
    for sh in plan["shots"]:
        ev = sh.get("event")
        if not ev:
            continue
        tunda = None
        if sh["id"] in PANEL_TUNDA:
            tunda = round(sh["t_mulai_s"] + 1.05, 3)
        elif sh["id"] == "SH025":
            tunda = round(ev["panel"]["masuk_s_aktual"]
                          + PANEL_TUNDA_V024, 3)
        if tunda is not None and tunda > ev["panel"]["masuk_s_aktual"]:
            ev["panel"]["masuk_s"] = tunda
            ev["panel"]["masuk_s_aktual"] = tunda

    # 3) tahan/fase_peta hitung ulang dari masuk panel berikutnya
    panel_shots = [s for s in plan["shots"] if s.get("event")]
    for i, sh in enumerate(panel_shots):
        ev = sh["event"]
        if ev["id"] == "ev_010":
            continue  # dua_beat: tahan dari panel_tutup, tidak diubah
        masuk_next = (panel_shots[i + 1]["event"]["panel"]["masuk_s_aktual"]
                      if i + 1 < len(panel_shots) else total)
        tampil = round(masuk_next - ev["panel"]["masuk_s_aktual"], 1)
        ev["panel"]["tampil_dtk"] = tampil
        if tampil >= 16:
            ev["panel"]["tahan_dtk"] = 12.0
            ev["panel"]["fase_peta_dtk"] = round(tampil - 12.0, 1)
        else:
            ev["panel"]["tahan_dtk"] = tampil
            ev["panel"]["fase_peta_dtk"] = 0.0

    # 4) kamera aturan baru + wash prolog
    zoom_kini = 1.02
    for sh in plan["shots"]:
        mt = sh["mt"]
        km = mt["kamera"]
        zoom, gerak = KAMERA.get(sh["id"], (2.2, 0.0))
        km.update({"zoom": zoom, "zoom_dari": zoom_kini,
                   "gerak_durasi_s": gerak, "drift_pct_per_dtk": 0.0,
                   "transit_z": None, "transit_durasi_s": 0.0,
                   "sapuan_bab": False, "sapuan_tahan_dtk": 0.0})
        ev = sh.get("event")
        km["mulai_s"] = (ev["panel"]["masuk_s_aktual"] if ev
                         else sh["t_mulai_s"])
        if sh["id"] in KAMERA_AWAL and gerak > 0:
            km["mulai_s"] = round(km["mulai_s"] - gerak, 3)
        if sh["id"] == "SH001":
            km["mulai_s"] = 0.0
        if "fase" in km:  # SH011 dua_beat: pan lurus, tanpa transit dunia
            km["fase"][0]["zoom"] = zoom
            km["fase"][1]["zoom"] = zoom
            km["fase"][1]["transit_z"] = None
        zoom_kini = zoom

        if sh["id"] in WASH:
            k, aktif, sweep = WASH[sh["id"]]
            mt["k"] = dict(k)
            mt["polity_aktif"] = list(aktif)
            mt["border_tampak"] = list(dict.fromkeys(
                [p for a in aktif for p in [a] + neighbors.get(a, [])]))
            sweep_slug = {"SH005": "byzantine-empire",
                          "SH006": "angevin-empire",
                          "SH007": "mongol-empire",
                          "SH010": "ayyubid-sultanate",
                          "SH011": "mongol-empire",
                          "SH015": "ayyubid-sultanate"}.get(sh["id"])
            if sweep == "shot":
                mt["wash"] = {"mulai_s": round(sh["t_mulai_s"] - 0.1, 3),
                              "durasi_dtk": 0.9, "slug": sweep_slug}
            elif sweep == "fase2":
                mt["wash"] = {"mulai_s": km["fase"][1]["dari_s"],
                              "durasi_dtk": 0.9, "slug": sweep_slug}
            else:
                mt["wash"] = None

    keluar = UJI / "shot-plan-segmen-01-uji-v36.json"
    keluar.write_text(json.dumps(plan, ensure_ascii=False, indent=1))
    sha = hashlib.sha256(keluar.read_bytes()).hexdigest()
    # manifest label: sha plan baru, entri sama
    lab = json.loads((SEG / "label-dinamais-detail-segmen-01.json")
                     .read_text())
    lab["shot_plan_sha256"] = sha
    (UJI / "label-dinamais-detail-uji-v36.json").write_text(
        json.dumps(lab, ensure_ascii=False, indent=1))
    (UJI / "label-dinamais-uji-v36.json").write_text(
        (SEG / "label-dinamais-segmen-01.json").read_text())
    print("plan", keluar, "sha", sha[:12], "total", total)
    kaki = sum(1 for s in plan["shots"]
               if s["mt"]["kamera"]["zoom"]
               != s["mt"]["kamera"]["zoom_dari"])
    print("kaki zoom", kaki, "per menit", round(kaki / (total / 60), 2))
    for s in plan["shots"]:
        km = s["mt"]["kamera"]
        print(s["id"], s["baris"][0], s["t_mulai_s"], s["t_selesai_s"],
              "z", km["zoom_dari"], "->", km["zoom"], km["gerak_durasi_s"],
              "k", s["mt"].get("k"), "wash", s["mt"].get("wash"))


if __name__ == "__main__":
    main()
