#!/usr/bin/env python3
"""Perbarui plan segmen-02/03 ke naskah v3.6 + wash dipersempit + zoom 0,30.

Transformasi plan lama (bukan bangun_rencana_segmen.py: builder plan itu
belum mendukung VO vo-jembatan/vo-v3.6, taksiran V053/V065 tanpa WAV,
jendela wash manual, dan ambang zoom — dicatat sebagai usulan di laporan
segmen). Keputusan berat: jawaban-opus-plan-v36-s2s3-20261212.md.
Tanpa render, tanpa rekam. Salinan lama: *.bak-pre-v36 di folder segmen.
"""
import copy, hashlib, json, re, shutil, sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, "../../../skills/story-and-shots/scripts")
from bangun_rencana_segmen import build_cues, hitung_offset, waktu_kata

JEDA = 0.637
# Teks pengganti wajib review ulang v36 (sudah direkam 2026-12-12 izin
# Skipper, vo-v3.6/manifest-4-wajib.json; naskah v3.6 masih teks lama).
TEKS_BARU = {
 "V053": "While kings fought over France, the crusade's original target lay untouched by it: the Egypt of al-Adil. There, back in 1202, in Fustat, lived Moses Maimonides — scholar and physician.",
 "V065": "While Europe gained new numbers, the east was about to lose an empire. In 1203, the empire of the Ghurids began to break.",
}
# wav, durasi, onset, status — durasi/onset dari baris-jembatan.md /
# baris-v36.md (terukur); V053/V065 terukur dari berkas nyata
# (silencedetect -45dB, cocok manifest-4-wajib.json) 2026-12-12.
VO_BARU = {
 "V045": ("../vo-jembatan/V045.wav", 11.227, 0.101, "jembatan-terukur"),
 "V045a": ("../vo-v3.6/V045a.wav", 12.792, 0.114, "v3.6-terukur"),
 "V053": ("../vo-v3.6/V053.wav", 15.575, 0.098, "v3.6-terukur"),
 "V054": ("../vo-v3.6/V054.wav", 9.053, 0.123, "v3.6-terukur"),
 "V057": ("../vo-jembatan/V057.wav", 11.01, 0.113, "jembatan-terukur"),
 "V065": ("../vo-v3.6/V065.wav", 9.923, 0.089, "v3.6-terukur"),
 "V069": ("../vo-v3.6/V069.wav", 8.749, 0.083, "v3.6-terukur"),
 "V070": ("../vo-v3.6/V070.wav", 16.184, 0.124, "v3.6-terukur"),
 "V072": ("../vo-v3.6/V072.wav", 6.662, 0.101, "v3.6-terukur"),
}
POTONG = {"V061", "V062", "V063", "V064"}  # blok gempa gugur v3.6
JEDA_PRA = {"V050": (1.2, "lompat_narasi")}  # sapu France, vonis Opus 2

def k_s2(lid):
    if lid in ("V035","V036","V037","V038","V039","V040","V041","V042","V043","V044"):
        return {"byzantine-empire": 1}
    if lid in ("V045","V045a","V046","V047","V048","V049"):
        return {"byzantine-empire": 0.45, "angevin-empire": 1}
    if lid in ("V050","V051"):
        return {"byzantine-empire": 0.45, "angevin-empire": 1, "kingdom-of-france": 1}
    return {}

def pol_s2(lid, lama):
    if lid in ("V035","V036","V037","V038","V039"):
        return ["byzantine-empire", "kingdom-of-hungary"]
    if lid in ("V045a","V046","V047","V048","V049","V051"):
        return ["angevin-empire", "kingdom-of-france"]
    if lid == "V050":
        return ["kingdom-of-france", "angevin-empire"]
    return lama

def k_s3(lid):
    if lid == "V052":
        return {"byzantine-empire": 0.45, "angevin-empire": 1, "kingdom-of-france": 1}
    if lid in ("V053","V054","V055","V056","V056a"):
        return {"angevin-empire": 0.45, "kingdom-of-france": 0.45, "ayyubid-sultanate": 1}
    if lid in ("V057","V058","V058a","V059","V060"):
        return {}
    if lid in ("V065","V066","V067","V068"):
        return {"ghurid-dynasty": 1}
    if lid == "V068a":
        return {"ghurid-dynasty": 1, "khwarezmid-empire": 1}
    if lid == "V069":
        return {"ghurid-dynasty": 0.45, "champa": 1}
    if lid in ("V070","V071","V072"):
        # urutan k: Khmer dulu, Champa terakhir (mask Khmer memuat Champa)
        return {"ghurid-dynasty": 0.45, "khmer-empire": 1, "champa": 1}
    return {}

def pol_s3(lid, lama):
    if lid == "V052":
        return ["angevin-empire", "kingdom-of-france"]
    if lid == "V054":
        return ["ayyubid-sultanate", "almohad-caliphate"]
    if lid == "V068a":
        return ["ghurid-dynasty", "khwarezmid-empire"]
    if lid in ("V070","V071","V072"):
        return ["champa", "khmer-empire"]
    return lama

def kamera(seg, lid, t_mulai, panel_masuk):
    """(zoom, zoom_dari, mulai, gerak, transit_z, transit_dur, tahan)"""
    if seg == "02":
        if lid == "V040":
            return (3.2, 2.2, panel_masuk, 2.2, None, 0.0, 0.0)  # Z3 klimaks tunggal
        if lid in ("V041","V042","V043","V044"):
            return (3.2, 3.2, t_mulai, 0.0, None, 0.0, 0.0)
        if lid == "V045":
            return (2.2, 3.2, t_mulai, 1.6, None, 0.0, 0.0)  # pan 171px + keluar Z3
        return (2.2, 2.2, t_mulai, 0.0, None, 0.0, 0.0)
    # segmen 03: Z2 semua; pan Rouen->Fustat 237px, Fustat->Bugia 172px;
    # transit Bugia->Herat 353px & Khurasan->Champa 380px (>=0,30 frame)
    if lid == "V053":
        return (2.2, 2.2, t_mulai, 1.08, None, 0.0, 0.0)
    if lid == "V057":
        return (2.2, 2.2, t_mulai, 0.8, None, 0.0, 0.0)
    if lid in ("V065", "V069"):
        return (2.2, 2.2, t_mulai, 1.6, 1.4, 1.4, 1.0)  # transit total 4,0
    return (2.2, 2.2, t_mulai, 0.0, None, 0.0, 0.0)

def main(seg):
    segdir = BASE / f"segmen-{seg}"
    plan_path = segdir / f"shot-plan-segmen-{seg}.json"
    data_path = segdir / f"data-event-segmen-{seg}.json"
    for p in (plan_path, data_path):
        bak = p.with_suffix(p.suffix + ".bak-pre-v36")
        if not bak.exists():
            shutil.copy2(p, bak)
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    data = json.loads(data_path.read_text(encoding="utf-8"))
    naskah_path = BASE / "naskah" / "naskah-1204-v3.6-padat.md"
    naskah = naskah_path.read_text(encoding="utf-8")
    teks_naskah = dict(re.findall(r"^- \*\*(V\d+a?)\*\* \[[^\]]+\] — (.+)$", naskah, re.M))
    indeks = json.loads((BASE / "peta/garis-v4/indeks.json").read_text(encoding="utf-8"))["polities"]
    neighbors = {s: v.get("neighbors", []) for s, v in indeks.items()}

    shots = [s for s in plan["shots"] if s["baris"][0] not in POTONG]
    # --- waktu
    t = 0.0
    for i, s in enumerate(shots):
        lid = s["baris"][0]
        teks = TEKS_BARU.get(lid) or teks_naskah[lid]
        if lid not in TEKS_BARU:
            assert teks in naskah, lid
        s["id"] = f"SH{i+1:03d}"
        s["teks"] = teks
        s["klaim_narasi"] = teks
        if lid in VO_BARU:
            wav, dur, onset, status = VO_BARU[lid]
            s["wav"] = wav
            s["durasi_wav_dtk"] = dur
            s["onset_s"] = onset
            s["onset_metode"] = status
            s["vo_status_v36"] = status
        jeda, alasan = JEDA_PRA.get(lid, (0.0, None))
        s["jeda_pra_vo_dtk"] = jeda
        if alasan:
            s["jeda_alasan"] = alasan
        elif "jeda_alasan" in s:
            del s["jeda_alasan"]
        slot = jeda + s["durasi_wav_dtk"] + JEDA  # jeda antar + jeda ekor shot terakhir
        s["t_mulai_s"] = round(t, 3)
        s["t_selesai_s"] = round(t + slot, 3)
        s["durasi"] = round(slot, 3)
        s["subtitle"] = {"cues": build_cues(teks, s["durasi_wav_dtk"],
                                            round(t + jeda, 3), s["onset_s"],
                                            rentang_suara=True)}
        if lid in TEKS_BARU and s["wav"] is None:
            s["sinkron_catatan"] = ("VO menunggu rekam ulang izin Skipper; durasi "
                                    f"{s['durasi_wav_dtk']} dtk TAKSIRAN Opus "
                                    "(karakter/dtk), wajib ukur ulang sesudah rekam; "
                                    "jangan render dengan angka ini.")
        elif lid in TEKS_BARU and "TAKSIRAN" in (s.get("sinkron_catatan") or ""):
            del s["sinkron_catatan"]  # VO nyata terpasang, catatan taksiran gugur
        t = round(t + slot, 3)
    total = t

    # --- panel masuk/tampil
    ev_shots = [s for s in shots if s.get("event")]
    for j, s in enumerate(ev_shots):
        lid = s["baris"][0]
        ev = s["event"]; p = ev["panel"]
        ev["baris"] = [b for b in ev["baris"] if b not in POTONG]
        if lid in ("V065", "V069"):
            masuk = round(s["t_mulai_s"] + 2.4, 3)  # panel saat kaki masuk transit
            ev["offset_s"] = round(masuk - s["t_mulai_s"] - s["onset_s"] + 0.20, 3)
            ev["offset_sumber"] = "manual-transit-2.4-vonnis-opus"
        else:
            data_ev = next(e for e in data["events"] if e["id"] == ev["id"])
            off, src = hitung_offset(data_ev, s["teks"], s["onset_s"], s["durasi_wav_dtk"])
            ev["offset_s"], ev["offset_sumber"] = off, src
            masuk = round(s["t_mulai_s"] + s["jeda_pra_vo_dtk"] + s["onset_s"] + off - 0.20, 3)
        p["masuk_s"] = p["masuk_s_aktual"] = max(masuk, 0.0)
        p["s7_geser_dtk"] = 0.0
        p.pop("s7_wash_telat_dtk", None)
        s["brief"] = (f"Panel {p['judul']}: {s['teks'][:110]} — gaya Delacroix, "
                      f"{ev['ticker']}, {s['mt']['marker'][0]['lokasi'] if s['mt'].get('marker') else ''}; "
                      "tokoh dari belakang/jauh/siluet, wajah tidak terlihat; tanpa benda anakronistik.")
    for j, s in enumerate(ev_shots):
        p = s["event"]["panel"]
        nxt = ev_shots[j+1]["event"]["panel"]["masuk_s_aktual"] if j+1 < len(ev_shots) else total
        tampil = round(nxt - p["masuk_s_aktual"], 1)
        p["tampil_dtk"] = tampil
        if tampil >= 16:
            p["tahan_dtk"] = 12.0; p["fase_peta_dtk"] = round(tampil - 12.0, 1)
        else:
            p["tahan_dtk"] = tampil; p["fase_peta_dtk"] = 0.0
        if s["mt"].get("panel"):
            s["mt"]["panel"]["tahan_dtk"] = p["tahan_dtk"]
            s["mt"]["panel"]["fase_peta_dtk"] = p["fase_peta_dtk"]

    # --- mt: wash jendela, polity, border, kamera, rel, lampau
    for s in shots:
        lid = s["baris"][0]; mt = s["mt"]
        mt["k"] = k_s2(lid) if seg == "02" else k_s3(lid)
        mt["polity_aktif"] = (pol_s2 if seg == "02" else pol_s3)(lid, mt.get("polity_aktif") or [])
        mt["border_tampak"] = list(dict.fromkeys(
            [p for a in mt["polity_aktif"] for p in [a] + neighbors.get(a, [])]))
        mt["wash"] = None
        if lid == "V050":
            mt["wash"] = {"mulai_s": s["t_mulai_s"], "durasi_dtk": 0.9,
                          "slug": "kingdom-of-france"}
        if lid == "V065":
            mt["wash"] = {"mulai_s": s["t_mulai_s"], "durasi_dtk": 0.9,
                          "slug": "ghurid-dynasty"}
        if lid == "V069":
            mt["wash"] = {"mulai_s": s["t_mulai_s"], "durasi_dtk": 0.9,
                          "slug": "champa"}
        if lid == "V068a":
            mt["wash"] = {"mulai_s": waktu_kata(s["teks"], "Khwarezm", s["t_mulai_s"],
                                                s["onset_s"], s["durasi_wav_dtk"]),
                          "durasi_dtk": 0.9, "slug": "khwarezmid-empire"}
        if lid == "V070":
            mt["wash"] = {"mulai_s": waktu_kata(s["teks"], "Khmer", s["t_mulai_s"],
                                                s["onset_s"], s["durasi_wav_dtk"]),
                          "durasi_dtk": 0.9, "slug": "khmer-empire"}
        panel_masuk = (s["event"]["panel"]["masuk_s_aktual"] if s.get("event")
                       else s["t_mulai_s"])
        zoom, zdari, mulai, gerak, tz, tdur, tahan = kamera(seg, lid, s["t_mulai_s"], panel_masuk)
        mt["kamera"] = {"zoom": zoom, "zoom_dari": zdari, "mulai_s": mulai,
                        "gerak_durasi_s": gerak, "easing": "sine_in_out",
                        "drift_pct_per_dtk": 0.0, "transit_z": tz,
                        "transit_durasi_s": tdur, "sapuan_bab": False,
                        "sapuan_tahan_dtk": tahan}
        mt["rel"]["tampil"] = [e for e in mt["rel"]["tampil"]
                               if e not in ("ev_031", "ev_032")]
        mt["marker_lampau"] = [m for m in mt.get("marker_lampau", [])
                               if m["ev"] not in ("ev_031", "ev_032")]
        if lid == "V072" and mt.get("pudar"):
            for d in mt["pudar"]:
                d["mulai_s"] = waktu_kata(s["teks"], d["kata"], s["t_mulai_s"],
                                          s["onset_s"], s["durasi_wav_dtk"])
                d["alasan"] = ("VO v3.6: the name Champa fades; tag, label baked, "
                               "wash dan border champa memudar, menyingkap wash "
                               "Khmer di bawahnya; marker tetap.")

    plan["shots"] = shots
    plan["versi_rencana"] = f"segmen-{seg}-v36"
    plan["naskah"] = {"berkas": "produksi-1204/naskah/naskah-1204-v3.6-padat.md",
                      "sha256": hashlib.sha256(naskah_path.read_bytes()).hexdigest(),
                      "baris": [s["baris"][0] for s in shots]}
    plan["target_durasi"] = total
    plan["durasi_bicara_dtk"] = round(sum(s["durasi_wav_dtk"] for s in shots), 3)
    plan["jeda_ekor_dtk"] = JEDA
    plan["s7_mode"] = "jeda-napas"
    if seg == "02":
        plan["wash_sudah"] = ["ayyubid-sultanate", "byzantine-empire", "angevin-empire"]
    else:
        plan["wash_sudah"] = ["angevin-empire", "ayyubid-sultanate",
                              "byzantine-empire", "kingdom-of-france"]
        plan["label_override"] = {k: v for k, v in (plan.get("label_override") or {}).items()
                                  if k != "Kingdom of Jerusalem"}
        for lt in plan.get("label_tambahan") or []:
            lt["shot"] = ["SH015", "SH016"]
            lt["alasan"] = ("Label baked Khwarezmid Empire disembunyikan builder di "
                            "SH015-SH016 padahal V068a menyebut Khwarezm dan wash "
                            "khwarezmid k=1 di SH016; label dinamis di utara kotak "
                            "baked dengan leader ke jangkar baked.")
        plan["nama_wajib_baris"] = {k: v for k, v in (plan.get("nama_wajib_baris") or {}).items()
                                    if k != "V063"}
    plan["catatan_v36"] = [
        "Plan v3.6 2026-12-12: wash dipersempit (jendela dibahas k=1 anti-kedip, "
        "past 0,45 maks 2 aktif+2 lampau, padam per jendela), zoom ambang 0,30 "
        "frame, transit 4,0 dtk panel +2,4, jeda ekor 0,637, cue rentang suara.",
        "Keputusan berat: segmen-02/jawaban-opus-plan-v36-s2s3-20261212.md.",
        "Kamera kontinu antar-segmen di plan (zoom_dari shot pertama = posisi "
        "akhir segmen sebelumnya); builder belum punya kamera_awal — usulan.",
    ]
    if seg == "03":
        plan["catatan_v36"].append(
            "VO nyata V053 (15,575 dtk, onset 0,098) + V065 (9,923 dtk, onset "
            "0,089) terpasang dari vo-v3.6/ 2026-12-12 menggantikan taksiran "
            f"15,0/10,0; total segmen {total} dtk (taksiran lama 186,437). "
            "Timing shot sesudahnya dibangun ulang; tanpa render.")
    plan_path.write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")

    # --- data-event
    data["baris"] = [{"bab": b["bab"], "id": b["id"],
                      "teks": TEKS_BARU.get(b["id"]) or teks_naskah[b["id"]]}
                     for b in data["baris"] if b["id"] not in POTONG]
    data["events"] = [e for e in data["events"] if e["id"] not in ("ev_031", "ev_032")]
    for e in data["events"]:
        e["lines"] = [b for b in e["lines"] if b not in POTONG]
    data["naskah"] = "produksi-1204/naskah/naskah-1204-v3.6-padat.md"
    data["wash_pertama"] = {"V050": 0.9} if seg == "02" else {"V065": 0.9, "V069": 0.9}
    data["wash_tengah_event"] = ({} if seg == "02" else
                                 {"V068a": "khwarezmid-empire", "V070": "khmer-empire"})
    data["catatan"] = [f"V3.6 2026-12-12: plan diperbarui perbarui-plan-v36.py; "
                       f"total {total} dtk; wash jendela manual di mt.k plan "
                       "(builder plan otomatis belum mendukung — usulan); "
                       "keputusan Opus segmen-02/jawaban-opus-plan-v36-s2s3-20261212.md."] + data["catatan"]
    if seg == "03":
        data["label_override"] = {k: v for k, v in (data.get("label_override") or {}).items()
                                  if k != "Kingdom of Jerusalem"}
        for lt in data.get("label_tambahan") or []:
            lt["shot"] = ["SH015", "SH016"]
        data["nama_wajib_baris"] = {k: v for k, v in (data.get("nama_wajib_baris") or {}).items()
                                    if k != "V063"}
        if data.get("pudar_narasi", {}).get("V072"):
            data["pudar_narasi"]["V072"]["alasan"] = (
                "VO v3.6: the name Champa fades; pudar menyingkap wash Khmer.")
    data_path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")

    # --- manifest VO v36 segmen (provenance; manifest lama tidak ditimpa)
    man = {"segmen": f"segmen-{seg}", "naskah": "v3.6", "total_dtk": total,
           "jeda_antar_baris_dtk": JEDA, "jeda_ekor_dtk": JEDA,
           "baris": [{"id": s["baris"][0], "wav": s["wav"],
                      "durasi_dtk": s["durasi_wav_dtk"], "onset_s": s["onset_s"],
                      "status": s.get("vo_status_v36", "lama-terukur"),
                      "t_mulai_s": s["t_mulai_s"], "jeda_pra_vo_dtk": s["jeda_pra_vo_dtk"]}
                     for s in shots]}
    (segdir / "vo-manifest-v36.json").write_text(
        json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
    print(seg, len(shots), "shot total", total)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "02")
