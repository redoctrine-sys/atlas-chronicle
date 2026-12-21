"""Bangun segmen-03/data-event-segmen-03.json (DRAFT — rencana shot segmen 3, 2026-12-11).
Teks baris VO diambil dari vo-manifest (teks_kanon) — bukan diketik ulang. Event/kartu ditulis di sini
sebagai data (bukan di builder), pola data-event-segmen-02.json."""
import json
from pathlib import Path
BASE = Path(__file__).resolve().parent.parent
SEG = BASE / "segmen-03"
man = json.loads((SEG / "vo/vo-manifest.json").read_text(encoding="utf-8"))
BAB = {"V052": "I.4"}
BAB.update({k: "I.5" for k in ["V053","V054","V055","V056","V056a","V057","V058","V058a","V059","V060","V061","V062","V063","V064"]})
BAB.update({k: "I.6" for k in ["V065","V066","V067","V068","V068a"]})
BAB.update({k: "I.7" for k in ["V069","V070","V071","V072"]})
baris = [{"bab": BAB[u["id_baris"]], "id": u["id_baris"], "teks": u["teks_kanon"]} for u in man["unit"]]
assert [b["id"] for b in baris][0] == "V052" and len(baris) == 24

def G(jenis, skala=(1.04, 1.08), fokus=(0.5, 0.45)):
    return {"fokus": list(fokus), "jenis": jenis, "skala": list(skala)}

def EV(id, aset, dir_, gerak, kartu, keluarga, lines, mj, pihak, rel_tgl, rel_teks, presisi, sumber, tempat, ticker, wil, jb):
    return {"aset": aset, "dir": dir_, "gerak": gerak, "id": id, "jenis_beat": jb, "kartu": kartu,
            "keluarga": keluarga, "lines": lines, "marker_jenis": mj, "pendamping_dari": None,
            "polity": pihak[0], "polity_pihak": pihak, "rel_tanggal": rel_tgl, "rel_teks": rel_teks,
            "start": lines[0], "subject": rel_teks, "tanggal_presisi": presisi, "tanggal_sumber": sumber,
            "tempat": tempat, "ticker": ticker, "wilayah": wil}

events = [
 EV("ev_028", "s29-v052-arthur-hilang-rouen", 19, G("push_in"),
    "April 1203: Arthur, John's nephew and rival, disappeared — his fate is uncertain.",
    "C", ["V052"], "city", ["angevin-empire"], "Apr 1203", "Arthur Vanishes", "bulan",
    "naskah V052 (dir#19 validitas 0 — naskah menghedge cara mati)", "Rouen", "April 1203", "france", "TOKOH"),
 EV("ev_029", "s30-v053-maimonides-fustat", None, G("pan_kanan", fokus=(0.5, 0.5)),
    "Moses Maimonides: born in Córdoba, physician to Saladin's wazir, author of the Mishneh Torah (1180).",
    "G", ["V053", "V054", "V055", "V056", "V056a"], "capital", ["ayyubid-sultanate"], "1202", "Maimonides", "tahun",
    "naskah V053", "Fustat", "1202", "egypt", "TOKOH"),
 EV("ev_030", "s31-v057-fibonacci-bugia", 12, G("pan_kiri", skala=(1.04, 1.09)),
    "Liber Abaci (1202): Europe's way into nine figures and zero — and into the rabbit puzzle.",
    "G", ["V057", "V058", "V058a", "V059", "V060"], "city", ["almohad-caliphate"], "1202", "Liber Abaci", "tahun",
    "naskah V057", "Bugia", "1202", "north-africa", "ADEGAN"),
 EV("ev_031", "s32-v061-gempa-suriah", 11, G("pull_out", skala=(1.07, 1.04), fokus=(0.5, 0.5)),
    "Syria, May 1202: Tyre, Acre and Nablus in ruins; some 30,000 dead.",
    "G", ["V061", "V062"], "wilayah", ["ayyubid-sultanate", "kingdom-of-jerusalem"], "20 May 1202", "Syria Earthquake", "hari",
    "direktori#11", "Syria", "May 1202", "levant", "ADEGAN"),
 EV("ev_032", "s33-v063-pelabuhan-acre-1165", None, G("pan_kanan"),
    "Acre: a port Maimonides visited in 1165; ruined by the quake of 1202.",
    "G", ["V063", "V064"], "city", ["kingdom-of-jerusalem"], "1165", "Acre", "tahun",
    "naskah V063 (kunjungan Maimonides 1165; keputusan Skipper 2026-12-11: rel = 1165, kilas balik)", "Acre", "1165", "levant", "ADEGAN"),
 EV("ev_033", "s34-v067-ghiyath-wafat-herat", 18, G("push_in"),
    "March 1203: at Herat, Ghiyath al-Din dies — and his brother Muhammad inherits sole rule.",
    "D", ["V065", "V066", "V067"], "city", ["ghurid-dynasty"], "Mar 1203", "Ghiyath Dies at Herat", "bulan",
    "naskah V067 (dir#18)", "Herat", "March 1203", "central-asia", "TOKOH"),
 EV("ev_034", "s35-v068-ghurid-ke-utara", None, G("pan_kiri", fokus=(0.5, 0.5)),
    "1203: Muhammad, ruling alone, marches into Khurasan; his rival is the shah of Khwarezm.",
    "D", ["V068", "V068a"], "wilayah", ["ghurid-dynasty"], "1203", "Into Khurasan", "tahun",
    "naskah V065/V068", "Khurasan", "1203", "central-asia", "ADEGAN"),
 EV("ev_035", "s36-v069-champa-hilang", 20, G("push_in"),
    "1203: Champa, on the coast of Vietnam, became a province of Jayavarman VII's Khmer Empire.",
    "F", ["V069", "V070", "V071", "V072"], "city", ["champa"], "1203", "Champa Vanishes", "tahun",
    "naskah V069 (dir#20)", "Champa", "1203", "vietnam", "ADEGAN"),
]
catatan = [
 "DRAFT 2026-12-11 19:17+ (brief Kowalski/Skipper): rencana shot segmen 3, V052–V072 (24 baris VO = 24 shot); total 181,275 dtk (VO terukur; estimasi peta 179,9). Segmen mulai 357,179 dtk episode (akhir terukur S1 179,827 + S2 177,352). WAJIB di-gate ulang sesudah segmen 1–2 tutup dan builder stabil (v8).",
 "8 event panel ev_028–ev_035 (8 still s29–s36) + 1 baris peta-saja (V064). Brief menyebut ev_028–ev_040 (13 peristiwa) — tidak cocok dengan 8 still yang ada; lihat laporan Q1.",
 "Plan TIDAK memuat jeda pra-VO 1,2 dtk (S7): jeda_pra_vo_dtk = 0,0 semua shot. K17 DICABUT: tanpa pin_keluarga/k17_tag.",
 "Penanda kilas balik N1=A (label fase dari tanggal entri sendiri): ev_029 (Maimonides, 1202, V053 'Back in') dan ev_032 (Acre, 1165, keputusan Skipper) kilas_balik=true; lompat_maju = [].",
 "Wash pertama di segmen ini SATU: Champa (V069, ev_035). Angevin (S2 V045) dan Ayyubid (S1 V015) TIDAK menyapu ulang (keputusan Skipper 2026-12-11): akibatnya lint rencana_cek melaporkan 2x [s7-field-wash-hilang] (SH001, SH002) — PENGECUALIAN LINT tertulis (laporan §4). Khwarezmid (V068a) hanya disebut, bukan pihak event.",
 "Plan membawa lokasi_latlon sendiri (Rouen, Bugia, Acre, Syria, Herat, Khurasan, Champa) — mencegah bug MARKER_LATLON yang berulang di S1 dan S2 tanpa menyentuh anim_3menit.py.",
 "Aturan kartu basi: tidak terpicu (tidak ada shot montase/putar; V064 shot peta biasa).",
]
data = {"baris": baris, "catatan": catatan, "events": events, "k17_tag": [], "naskah": "produksi-1204/naskah/naskah-1204-v3.4.3-padat.md",
        "pin_prolog": {}, "segmen": "segmen-03", "wash_pertama": {"V069": 0.9}, "zoom_override_baris": {},
        "lokasi_latlon": {"Rouen": [49.4432, 1.0993], "Bugia": [36.7509, 5.0567], "Acre": [32.9281, 35.0818], "Syria": [35.0, 38.0],
                          "Herat": [34.3529, 62.204], "Khurasan": [36.3, 59.6], "Champa": [13.8, 109.2]}}
(SEG / "data-event-segmen-03.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", len(baris), len(events))
