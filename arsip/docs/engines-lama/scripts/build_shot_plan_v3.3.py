#!/usr/bin/env python3
"""Build shot_plan.json v3.3 (engine langkah 1, ulangan) + verifikasi.

Sumber kebenaran: naskah v3.3 (355 baris, susun ulang PRA/1204/PASCA, G2 ringan
lolos), vo-v3.2/ (337 WAV dipakai ulang) + vo-v3.3/ (18 WAV baru: N01-N06 +
12 baris EDIT), assets.json (onset 350/350 v3.2 — dipakai ulang untuk 337
baris; 18 baris baru diukur di sini), shot_plan.json v3.2 (131 event: subjek,
tempat, polity, wilayah, kelas, tanggal/ticker/rel — dipakai ulang per event),
teks-panel.json v3.3 (132 kartu fakta, penomoran ulang mengikuti urutan v3.3),
peta/garis-v4/indeks.json (134 polity + tetangga), format/v6.4.json (keputusan
Opus 1-10).

Aturan yang diterapkan (bukan keputusan baru) — sama seperti langkah 1 v3.2,
kecuali yang disebut di bawah sebagai PERUBAHAN v3.3:
- Opus 1: Ken Burns pelan semua panel, arah bervariasi; panel jangkar parallax
  (ANCHOR_STARTS 13 baris, efektif 6 = irisan mode panel; maks 1/seksi) — PERUBAHAN Opus 2026-12-09 (L14): mode panel
  hanya 10 event jendela utama, sisanya kolase (mt.panel None); parallax hanya
  event mode panel (6 jangkar); variasi gerak.jenis hanya antar dua panel tampil
  yang dipisah <16 dtk fase peta dan tanpa batas seksi (B1 baru); reframe
  DIHAPUS semua (B3: reframe hanya bila tahan >24 dtk, di bawah 7c maks 16 dtk).
- Opus 2: rel langkah per event (44px/400ms), tanpa thumbnail, strip warna
  wilayah 4px, event masa depan disembunyikan (rel mulai 1 baris).
- Opus 3: teks rel/panel milik story-and-shots, ditulis di shot_plan.json;
  sumber_baris wajib.
- Opus 4: sinkron jangkar per baris dari onset_s terukur + offset_s opsional
  (estimasi proporsional posisi kata kunci); kata_ts TIDAK wajib;
  panel masuk onset+offset-0.20 dtk; tahan min 6 dtk; subtitle maks 42 kar/baris,
  2 baris/cue, <=20 kar/dtk, cue 1.0-7 dtk.
- Opus 5-9 (1): rel.teks = tanggal pendek + nama event (render <=28 kar);
  panel.judul = label rel; panel.teks = kartu fakta dari teks-panel.json
  (<=120 kar; <=70 kar bila tampil <8 dtk); ticker = bulan + tahun
  (tanpa tanggal hari); mode fakta/kutipan.
- Opus 5-9 (3): marker lampau 22/14/5 px, ambang 6 event, reset tiap seksi.
- Opus 5-9 (4): kamera Z1 1,049 / Z2 2,2 / Z3 3,2 (batas 3,5), gerak 1,6 dtk
  sine in-out, lompatan jauh lewat Z1,4 (2,0 dtk), drift 0,5 %/dtk, sapuan
  tiap batas seksi.
- Amandemen 7c: gap >=16 dtk -> panel ditahan 12 dtk (jangkar 16 dtk), lalu
  fase peta.
- Opus 5-9 (8): M1 menyala seluruh III.1 (Adrianopel, padanan Bab 11 v3.2)
  + garis S112-S139; M1 sembunyi S328-S332 (1261), Bizantium k=0,45.
- Opus 5-9 (9): kelompok artefak digabung (satu panel per kelompok);
  SH252 dialihkan ke still AI.
- PERUBAHAN v3.3 (bukan keputusan baru, melainkan konsekuensi susun ulang):
  . ev_077 v3.2 (S188, duplikat Kereit) HILANG — 1 event hilang.
  . ev_051 v3.2 terpecah: S140 tetap kartu kematian (dipendekkan ke <=70 kar
    karena tampil ~6 dtk); S141 menjadi event BARU "LIFE" (potret Maimonides
    hidup, kartu baru, ticker "1200" (override N01 = awal event LIFE; rec dasar 1165 tertimpa).
  . N01 -> awal LIFE; N03 -> awal ev_084 (Ghurid); N06 -> awal ev_047
    (Laskaris). N02/N04/N05 = baris peta di bawah event berjalan.
  . Jangkar: S140 GUGUR (tampil <12 dtk), diganti S152 (Death in Fustat,
    jangkar II.6); S210 GUGUR (II.5 maks 1 jangkar), S217 dipertahankan
    (Bengal = klimaks II.5). ANCHOR_STARTS = 13 baris; HANYA yang mode panel
    yang dihitung jangkar (6: SH077, SH122, SH148, SH175, SH207, SH263); event
    kolase di baris itu TIDAK mendapat tahan 16 dtk (Opus B5, 2026-12-09).
  . M2 kini menyala juga di kurultai III.4 (kata kunci Mongol) — di v3.2
    M2 mati di sana (aturan bab-7 saja); M2 = segmen Temujin/Mongol.
  . Penomoran event/panel diulang ev_001..ev_132 / pnl_001..pnl_132 mengikuti
    urutan v3.3 (peta lama->baru ada di laporan; teks-panel.json v3.3).
- REVISI 2026-12-09 (hasil 2 review Opus; serah-terima-revisi-opus-20261209.md):
  Berat 2 polity_pihak dua pihak lewat tabel POLITY_PIHAK (bukan if S254) —
  Champa (ev_048) + Khwarezmid (ev_073) kini k=1; lint "wash yatim" (setiap
  slug ber-wash wajib k=1 di >=1 shot); Berat 3 ev_091 direktori 42 (tabel
  DIREKTORI_OVERRIDE) + lint direktori unik per event; B5 tahan 16 dtk hanya
  mode panel; B6 aturan <=70 kar hanya mode panel, judul kolase <=28 kar;
  ringan: ev_050 rel 1203, ev_110/111 ticker 1206, ev_039 tanggal_sumber.
  B1 (wash prolog) DIPUTUSKAN Skipper 2026-12-09: prolog POLOS. Default
  MC_PROLOG_WASH=none (Opus B1: k={} di SH001-SH012); MC_PROLOG_WASH=wash
  (k=0,45, keadaan v2/v3) tinggal sebagai pembanding.
- Skema per mode (ringan #11): event mode PANEL memakai panel.gerak/tahan_dtk/
  masuk_s/fase_peta_dtk/reframe/parallax; event mode KOLASE hanya memakai
  rel + panel.judul (kartu kiri atas, <=28 kar, Alegreya 30) + ticker +
  tempat/marker + mt peta; panel.teks/gerak/tahan_dtk/masuk_s pada kolase
  adalah sisa skema panel (engine 2 MENGABAIKAN, K5/K7).
- Builder ini TIDAK menulis project.json maupun assets.json (keduanya
  diperbarui tahap terpisah sesudah shot plan lolos lint).
"""
import json, re, sys, wave, hashlib, subprocess, os
from pathlib import Path

BASE = Path.home() / "workspace" / "produksi-1204"
NASKAH = BASE / "naskah" / "naskah-1204-v3.3-susun-ulang.md"
DIREKTORI = BASE / "direktori-event.md"
ASSETS = BASE / "assets.json"
PLAN32 = BASE / "shot_plan.json.v3.2-bak"
INDEKS = BASE / "peta" / "garis-v4" / "indeks.json"
FORMAT = BASE / "format" / "v6.4.json"
VO_DIR = BASE / "vo-v3.2"
VO33_DIR = BASE / "vo-v3.3"
LINT = Path.home() / "workspace" / "custom-skills" / "story-and-shots" / "scripts" / "rencana_cek.py"
TEKS_PANEL = BASE / "teks-panel.json"
GAP = 1.12  # jeda antar-baris 12% (patokan durasi v3.2: 38,6 mnt)
# 13 panel jangkar v3.3 (1 per seksi; S152 ganti S140, S210 gugur — lihat atas).
ANCHOR_STARTS = {"S010", "S067", "S083", "S104", "S152", "S159", "S171",
                 "S190", "S217", "S236", "S264", "S303", "S342"}
# Opus 5-9 keputusan 9: kelompok artefak yang digabung (satu panel per kelompok).
ARTEFAK_MERGE = (("S149", "S150", "S151"), ("S168", "S169"), ("S228", "S229", "S230"))
# Opus 5-9 keputusan 8: M1 tetap sembunyi di S328-S332 (1261), Bizantium k=0,45.
K045_LINES = {"S328", "S329", "S330", "S331", "S332"}
# 20 WAV baru v3.3 (6 N + 12 EDIT + S138/S140 revisi G2 penuh Opus; S189/N04 direkam ulang lagi).
NEW20 = {"N01", "N02", "N03", "N04", "N05", "N06", "S063", "S079", "S082",
         "S132", "S149", "S154", "S189", "S190", "S194", "S210", "S234", "S254",
         "S138", "S140"}  # +S138 +S140: revisi G2 penuh Opus 2026-12-09
Z1 = 1.049  # Opus review v3.3 Berat 1: Z1 dunia 1,049 (bukan 1,0).
# 8 polity ber-wash (daftar EVENTS render script; per 2026-12-09: Angevin,
# Byzantine, Ayyubid, Khwarezmid, Sena, Great Jin, Champa, Southern Song).
# Aturan Opus (review Song v2, Berat 2, dipersempit): "k untuk polity tanpa
# mask diabaikan mesin dan tidak boleh ditulis di `k`." — peta k HANYA memuat
# kedelapan slug ini; polity lain tetap di polity_aktif + border_tampak
# (border + label dinamis saja). Himpunan otoritatif dibaca dari
# garis-v4/indeks.json (field "event") di main() — sama seperti cek
# cek_polity_mask di rencana_cek.py; daftar di bawah hanya dokumentasi.
POLITY_EVENT_8 = ["angevin-empire", "byzantine-empire", "ayyubid-sultanate",
                  "khwarezmid-empire", "sena-dynasty", "great-jin", "champa",
                  "southern-song"]
# Keluarga cerita per seksi (kolom Kel naskah §1; Opus review v3.3 Berat 1).
BAB_KELUARGA = {"I.1": "A", "I.2": "D", "I.3": "A", "I.4": "C", "I.5": "G",
                "I.6": "A", "I.7": "D", "I.8": "F", "I.9": "E", "I.10": "C",
                "II.1": "A", "II.2": "B", "II.3": "C", "II.4": "E",
                "II.5": "D", "II.6": "G", "III.1": "B", "III.2": "B",
                "III.3": "E", "III.6": "B"}
# Seksi campuran (per baris masuk event): III.4 E/D/F, III.5 E/C.
KELUARGA_III4 = [("S236", "S241", "E"), ("S242", "S253", "D"), ("S254", "S260", "F")]
KELUARGA_III5 = [("S303", "S304", "E")]  # sisanya C
KELUARGA_KHUSUS = {"S010": "G", "S164": "D", "S342": "-"}  # ev_001, ev_033, ev_132
# Event mode panel (Opus review v3.3 Berat 1 + B8): 9 tier panel peta-keluarga
# (#12 Liber Abaci, #24 Kereit, #26 Gaillard, #29 Konstantinopel jatuh,
#  #35 Naiman, #40 Maimonides wafat, #50 Kurultai, #51 Muhammad dibunuh,
#  #52 Aibak sultan) + ev_065 (Delacroix asli, B8). Dinyatakan per baris masuk.
PANEL_STARTS = {"S159", "S079", "S171", "S104", "S108", "S190", "S152",
                "S236", "S242", "S245"}
# Koreksi tanggal/ticker/rel (Opus review v3.3 Berat 2 + B5), kunci = baris masuk.
# Nilai dihitung ulang dari seksi v3.3; warisan hanya dari baris di seksi yang sama.
TANGGAL_OVERRIDE = {
    "N01": {"ticker": "1200", "rel_tanggal": "1200",
            "tanggal_sumber": "naskah:N01+S027"},
    "S063": {"ticker": "September 1202", "rel_tanggal": "8 Sep 1202",
             "tanggal_presisi": "hari", "tanggal_sumber": "direktori#16"},
    "S070": {"ticker": "January 1203", "rel_tanggal": "Jan 1203",
             "tanggal_sumber": "naskah:S069"},
    "S071": {"ticker": "January 1203", "rel_tanggal": "Jan 1203",
             "tanggal_sumber": "naskah:S069"},
    "S073": {"ticker": "January 1203", "rel_tanggal": "Jan 1203",
             "tanggal_sumber": "naskah:S069"},
    "S115": {"ticker": "April 1204", "rel_tanggal": "Apr 1204",
             "tanggal_presisi": "bulan"},  # ev_067 Trebizond: direktori#30 tanpa hari
    "S145": {"ticker": "1171", "rel_tanggal": "1171",
             "tanggal_sumber": "naskah:S144 (1168-1171)"},
    "S149": {"tanggal_sumber": "naskah:S152"},  # warisan:S145 lintas seksi -> seksi sama; nilai 1204 tetap
    "S171": {"ticker": "1203", "rel_tanggal": "1203"},  # ringan #1: rel ikut ticker
    "S207": {"ticker": "1203", "rel_tanggal": "1203",
             "tanggal_sumber": "naskah:N03"},
    "S226": {"ticker": "1204", "rel_tanggal": "1204",
             "tanggal_sumber": "naskah:S226+S228 (koin 1204)"},
    "S134": {"ticker": "1205", "rel_tanggal": "1205"},
    "S245": {"ticker": "1206", "rel_tanggal": "1206",
             "tanggal_presisi": "tahun"},  # ringan #2: Aibak naik Jun 1206 (Lahore) — tahun saja (B3-b)
    "S246": {"ticker": "1206", "rel_tanggal": "1206",
             "tanggal_presisi": "tahun"},  # ev_111 Sultan's Murderers: tahun saja (B3-b)
    # --- B3-b (revisi animatic 3 menit, Opus 2026-12-09) ---
    "S010": {"ticker": None, "rel_tanggal": ""},  # ev_001 pointer topik prolog: tanpa tanggal (B3 (5))
    "S020": {"ticker": "1198–1199", "rel_tanggal": "1198–1199",
             "tanggal_presisi": "rentang"},  # ev_007 Fulk preaches
    "S042": {"tanggal_sumber": "direktori#4"},    # ev_017 Richard Dies 6 Apr 1199
    "S057": {"ticker": "August 1202", "rel_tanggal": "1 Aug 1202",
             "tanggal_sumber": "direktori#15"},  # ev_024 Mirebeau: 1203 -> 1202
    "S111": {"tanggal_sumber": "direktori#31"},  # ev_066 Baldwin Chosen 9 May 1204
    "S180": {"tanggal_sumber": "direktori#26"},  # ev_056 The Castle Falls 6 Mar 1204
    "S181": {"tanggal_sumber": "direktori#26"},  # ev_057 Roger de Lacy 6 Mar 1204
    "S208": {"tanggal_sumber": "direktori#18"},  # ev_047 Ghiyath Dies 13 Mar 1203
    "S242": {"tanggal_sumber": "direktori#51"},  # ev_109 Sultan Murdered 15 Mar 1206
    "S264": {"tanggal_sumber": "direktori#42"},  # ev_091 Adrianople 14 Apr 1205
    "S268": {"tanggal_sumber": "direktori#42"},  # ev_092 Baldwin Captured 14 Apr 1205
    "S269": {"tanggal_sumber": "direktori#42"},  # ev_093 Eleven Months 14 Apr 1205
    "S322": {"tanggal_presisi": "bulan"},  # ev_129 Waterford Jun 1210 (direktori#111: 20 Jun 1210)
}
# Offset kata kunci (Opus review v3.3 B7): 8 estimasi diterima, diskalakan
# speed-82 -> speed-92 per rasio durasi baris (x = dur92/dur82).
OFFSET_OVERRIDE = {
    "S018": (4.0, "Opus B7 diterima; diskalakan speed-82->92 (x0.8823) dari 4.5"),
    "S046": (3.2, "Opus B7 diterima; diskalakan speed-82->92 (x0.8983) dari 3.6"),
    "S079": (3.5, "Opus B7 diterima; diskalakan speed-82->92 (x0.9302) dari 3.8"),
    "S254": (2.9, "Opus B7 diterima; diskalakan speed-82->92 (x0.9093) dari 3.2"),
    "S264": (3.1, "Opus B7 diterima; diskalakan speed-82->92 (x0.8508) dari 3.7"),
    "S284": (3.4, "Opus B7 diterima; diskalakan speed-82->92 (x0.8370) dari 4.1"),
    "S308": (4.0, "Opus B7 diterima; diskalakan speed-82->92 (x0.9685) dari 4.1"),
    "S316": (2.7, "Opus B7 diterima; diskalakan speed-82->92 (x0.8919) dari 3.0"),
}
# Brief pengganti (Opus B6) + ticker brief (Opus Berat 2: SH063 'c. 1200').
BRIEF_OVERRIDE = {
    "S252": ("Panel Qutb Minar, Delhi, c. 1220 — menara kemenangan batu pasir merah-cokelat empat tingkat dengan balkon, "
             "versi selesai c. 1220, TANPA tingkat teratas berlapis marmer putih (tambahan 1368); gaya Delacroix; "
             "tokoh dari belakang/jauh/siluet, wajah tidak terlihat; tanpa benda anakronistik."),
}
BRIEF_TICKER = {"N01": "c. 1200"}
DELACROIX_KREDIT = ("Eugène Delacroix, The Entry of the Crusaders into Constantinople, 1840 "
                    "· Musée du Louvre · Public domain")
DELACROIX_BRIEF = "cari berkas sumber ≥1280 px (Wikimedia Commons)"
# Event dua pihak (Opus review ulang shot plan, Berat 2): kunci = baris masuk;
# SEMUA pihak mendapat k=1 + masuk polity_aktif/border_tampak. Dulu hanya
# S254 (Kaixi) yang ditulis keras -> Champa + Khwarezmid tak pernah k=1.
POLITY_PIHAK = {
    "S254": ["great-jin", "southern-song"],        # ev_115 Kaixi
    "S083": ["khmer-empire", "champa"],            # ev_048 Champa Absorbed
    "S210": ["ghurid-dynasty", "khwarezmid-empire"],  # ev_073 Andkhud (S213 "Khwarezm from the west")
}
# Nomor direktori-event.md yang dikoreksi (Opus Berat 3): kunci = baris masuk.
DIREKTORI_OVERRIDE = {
    "S264": 42,   # ev_091 Adrianopel 14 Apr 1205 = direktori #42 (143 = Ecry, milik ev_004)
}
# --- Revisi animatic 3 menit (Opus 2026-12-09; keputusan Skipper 2026-12-09) ---
# K2 (K2=B): kartu pendamping — kunci = id event pendamping, nilai = id event
# induk. Pendamping: rel null, ticker = ticker induk, tanpa entri rel baru
# dan tanpa langkah rel.
PENDAMPING = {"ev_005": "ev_004", "ev_006": "ev_004", "ev_008": "ev_004",
              "ev_009": "ev_004", "ev_010": "ev_004", "ev_013": "ev_012"}
# K3: rentang Bagian dari heading naskah v3.3 (I "1198 – Maret 1204",
# II "1204", III "1205–1210"). Lompat-maju = awal interval > akhir rentang.
RENTANG_BAB = {"I": ["1198-01-01", "1204-03-31"],
               "II": ["1204-01-01", "1204-12-31"],
               "III": ["1205-01-01", "1210-12-31"]}
# R6: lokasi pointer WILAYAH (county/region/zona/bangsa/sungai/stepa) —
# kunci = lokasi persis seperti tertulis di mt.marker[].lokasi.
WILAYAH_LOKASI = {"champagne", "the steppe", "the onon river", "kerait", "naiman"}
# Tag tampilan: lokasi.upper(), kecuali singkatan yang disepakati di sini.
TAG_SINGKAT = {"Écry-sur-Aisne": "ÉCRY"}
# S7 (S7=B): jeda napas pra-VO per baris masuk (dtk) + shot wash-pertama
# (baris masuk -> durasi wash dtk). Panel wash-pertama boleh digeser maks
# S7_GESER_MAKS dtk; bila tidak cukup, gerbang S7 tetap GAGAL (wash-telat) —
# diputuskan di plan, bukan di builder.
JEDA_PRA_VO = {"S026": 1.2}
WASH_PERTAMA = {"S026": 0.9, "S042": 0.9, "S075": 0.9, "S083": 0.9,
                "S210": 0.9, "S217": 0.9, "S254": 0.9}
S7_GESER_MAKS = 0.4
# S9 (review animatic 3 menit; keputusan Skipper 19:34 + map-timeline §5
# ARTEFAK-a): ev_003 (S016, Post miserabile) BUKAN artefak — still AI Paus
# dari belakang menyerukan perang salib dari tangga di Roma.
KELAS_OVERRIDE = {"S016": {"kelas": "ILUSTRASI-GENERATE",
                           "subject": "Pope Innocent III"}}
# Wash prolog (B1, DIPUTUSKAN Skipper 2026-12-09): default "none" = k={} di SH001-SH012
# (prolog POLOS); "wash" = k 0,45 (keadaan v2/v3) hanya lewat env untuk pembanding.
PROLOG_WASH = os.environ.get("MC_PROLOG_WASH", "none")
assert PROLOG_WASH in ("wash", "none"), PROLOG_WASH
# Polity aktif khusus dua baris II.3 (Opus ringan #7): narasi soal Prancis.
POLITY_OVERRIDE = {"N04": "angevin-empire", "S182": "kingdom-of-france"}
# Pin keluarga prolog (K13a; Opus review Song B4): pin yang menyala (kumulatif)
# + yang berdenyut per baris prolog.
PIN_PROLOG = {
    "S003": ([], []), "S004": (["B"], []), "S005": (["B", "C"], []),
    "S006": (["B", "C", "E"], []), "S007": (["B", "C", "E"], []),
    "S008": (["A", "B", "C", "D", "E"], []),
    "S009": (["A", "B", "C", "D", "E"], ["D"]),
    "S010": (["A", "B", "C", "D", "E", "G"], ["E"]),
    "S011": (["A", "B", "C", "D", "E", "F", "G"], []),
    "S012": (["A", "B", "C", "D", "E", "F", "G"],
             ["A", "B", "C", "D", "E", "F", "G"]),
}
# Shot peta ingatan (K13c): ujung Bagian I, N05, S341, SH355 — kamera ke Z1.
PETA_INGATAN_LINES = {"S181", "N05", "S341", "S350"}


def keluarga_event(start, bab):
    """Keluarga cerita (A-G atau '-') event yang masuk di baris `start`."""
    if start in KELUARGA_KHUSUS:
        return KELUARGA_KHUSUS[start]
    if bab == "III.4":
        for a, b, k in KELUARGA_III4:
            if a <= start <= b:
                return k
        raise AssertionError(f"keluarga III.4 tak terpetakan: {start}")
    if bab == "III.5":
        for a, b, k in KELUARGA_III5:
            if a <= start <= b:
                return k
        return "C"
    return BAB_KELUARGA.get(bab, "-")

# ---------------------------------------------------------------- konstanta
# Kosakata split subtitle (dipakai split_lines di bawah).
WEAK_END = {"and", "or", "but", "of", "to", "in", "on", "at", "the", "a", "an",
            "with", "from", "for", "by", "as", "is", "was", "were", "his",
            "her", "their", "its", "he", "she", "it", "that", "this"}
NAME_PATTERNS = [
    re.compile(r"\b[A-Z][a-z]+ (?:of|the|de|al-|ibn|bin) [A-Z][a-z]+\b"),
    re.compile(r"\b[A-Z][a-z]+ (?:III|II|IV|V|VI|VII|VIII|IX|X)\b"),
    re.compile(r"\b(?:Qutb Minar|Secret History|Liber Abaci|Mishneh Torah|"
               r"Tabaqat-i-Nasiri|Jami' al-Tawarikh|Hagia Sophia|Château Gaillard|"
               r"Le Goulet|Écry-sur-Aisne|Western Xia|Great Jin|Southern Song|"
               r"Song dynasty|Kaixi campaign|the Oxus|the steppe|Genghis Khan|"
               r"Michael the Eighth|Innocent the Third|Celestine the Third|"
               r"Jayavarman the Seventh)\b"),
]
# Pemecah klausa (Opus review v3.3 A4): batas klausa = koma/semikolon/titik-dua,
# em-dash, atau sebelum konjungsi/subordinator.
KLAUSA_SPLIT = re.compile(
    r"(?<=[,;:])\s+|\s+—\s+|\s+(?=(?:and|but|so|yet|while|when|after|before|since|as|though|although|because|if|then|than)\b)",
    re.I)

# ---------------------------------------------------------------- parser
def parse_script(path):
    """Parse naskah v3.3 (daftar markdown, bukan tabel): 355 baris berurutan.
    Seksi (HOOK/PROLOG/I.1..I.10/II.1..II.6/III.1..III.6/WHAT-IF) menjadi 'bab'
    (dipakai reset marker, sapuan kamera, M1/M2). Baris N01-N06 = JEMBATAN,
    baris S = EKSPOSISI. Tag visual tanpa VO (tanpa ID tebal) dilewati —
    bukan baris narasi, tidak masuk 355."""
    txt = path.read_text(encoding="utf-8")
    sec = re.search(r"## 2\. Naskah bersih \(urutan v3\.3\)(.*?)\n## 3\. Daftar perubahan",
                    txt, re.S).group(1)
    rows, section = [], None
    for l in sec.split("\n"):
        m = re.match(r"###?\s+(HOOK|PROLOG|WHAT-IF|BAGIAN [IV]+|[IV]+\.\d+)\b", l)
        if m:
            h = m.group(1)
            if h.startswith("BAGIAN"):
                continue
            section = h
            continue
        # NON-greedy: ambil " — " PERTAMA sesudah ID (teks berisi em-dash).
        m = re.match(r"- \*\*([SN]\d+)\*\*.*?— (.*)$", l)
        if m:
            lid = m.group(1)
            rows.append({"id": lid, "bab": section,
                         "teks": m.group(2).strip(),
                         "jenis": "JEMBATAN" if lid.startswith("N") else "EKSPOSISI",
                         "visual": "", "sumber": ""})
    assert len(rows) == 355, f"baris naskah v3.3: {len(rows)}"
    assert rows[0]["id"] == "S001" and rows[-1]["id"] == "S350"
    assert "S188" not in {r["id"] for r in rows}
    return rows

def load_events32():
    """Event v3.2 dari shot_plan.json.v3.2-bak: satu dict per old_id dengan
    semua field editorial yang dipakai ulang (subjek, kelas, jenis_beat,
    polity, tempat, marker_jenis, wilayah, ticker, rel_tanggal,
    tanggal_presisi, tanggal_sumber, direktori) + baris-barisnya."""
    plan = json.loads(PLAN32.read_text(encoding="utf-8"))
    assets = json.loads(ASSETS.read_text(encoding="utf-8"))
    evs, shot_by_id = {}, {}
    for s in plan["shots"]:
        shot_by_id[s["baris"][0]] = s
        e = s.get("event")
        if e:
            evs[e["id"]] = e
    out = {}
    for old, e in evs.items():
        start_shot = shot_by_id[e["sumber_baris"]]
        mt = start_shot["mt"]
        pnl = assets["panel"].get(e["panel"]["aset"], {})
        marker = mt.get("marker") or [{}]
        out[old] = {
            "subject": pnl.get("subject", "?"),
            "kelas": start_shot["kelas"],
            "jenis_beat": start_shot["jenis_beat"],
            "polity": (mt.get("polity_aktif") or [None])[0],
            "tempat": marker[0].get("lokasi") or pnl.get("tempat", "?"),
            "marker_jenis": marker[0].get("jenis", "city"),
            "wilayah": (mt.get("rel") or {}).get("warna_wilayah", "W1"),
            "ticker": e["ticker"],
            "rel_tanggal": e["rel"]["tanggal"],
            "rel_teks": e["rel"]["teks"],
            "tanggal_presisi": e["tanggal_presisi"],
            "tanggal_sumber": e["tanggal_sumber"],
            "dir": e["direktori"],
            "baris": list(e["baris"]),
            "asal": e["panel"]["asal"],
            "label_ai": e["panel"]["label_ai"],
        }
    return out

def load_teks_panel():
    """Teks layar v3.3 (teks-panel.json): new_id -> {judul, teks, mode}.
    Judul = label rel = judul panel; teks = kartu fakta (atau kutipan verbatim)."""
    d = json.loads(TEKS_PANEL.read_text(encoding="utf-8"))
    return {k: v for k, v in d.items() if k.startswith("ev_")}

# ---------------------------------------------------------------- subtitle
def protect_names(text):
    out, spans = text, []
    for pat in NAME_PATTERNS:
        def repl(m):
            spans.append(m.group(0))
            return "\u00a0".join(m.group(0).split(" "))
        out = pat.sub(repl, out)
    return out

def _split_lines_lama(text, maxlen=42):
    """PEMECAH LAMA (pra-S3) — dipertahankan VERBATIM hanya sebagai penentu
    partisi kata per cue + timing di build_cues. Teks yang ditampilkan TIDAK
    berasal dari sini. Alasan: jumlah kata per cue dikunci SRT W4
    (buat_srt_animatic.py BUNGKUS_ULANG) dan waktu mulai/selesai tiap cue
    tidak boleh berubah (target_durasi tetap 2105,387). Pemecah ini MEMBUANG
    "—" (bug S3) — itulah yang diperbaiki split_lines di bawah."""
    t = protect_names(text)
    clauses = [c.strip() for c in KLAUSA_SPLIT.split(t)]
    clauses = [c for c in clauses if c]
    lines = []
    for cl in clauses:
        if len(cl) <= maxlen:
            if lines and len(lines[-1]) + 1 + len(cl) <= maxlen:
                lines[-1] = lines[-1] + " " + cl
            else:
                lines.append(cl)
        else:
            # klausa panjang: pecah kata-per-kata (greedy)
            for w in cl.split(" "):
                if not lines or len(lines[-1]) + 1 + len(w) > maxlen:
                    lines.append(w)
                else:
                    lines[-1] = lines[-1] + " " + w
    # pindah kata lemah di ujung baris ke baris berikut bila muat
    for i in range(len(lines) - 1):
        ws = lines[i].split(" ")
        if ws and ws[-1].strip("\u00a0").lower().strip(".,;:!?") in WEAK_END:
            nxt = ws[-1] + " " + lines[i + 1]
            if len(nxt) <= maxlen:
                lines[i] = " ".join(ws[:-1])
                lines[i + 1] = nxt
    return [l.replace("\u00a0", " ") for l in lines]

# S3 (revisi animatic 3 menit, 2026-12-09; map-timeline §4 butir 1-4):
# "Post miserabile" = nama bulla (W4: utuh). HANYA dipakai pemecah baru —
# TIDAK ditambahkan ke NAME_PATTERNS supaya _split_lines_lama (dan dengan
# itu partisi kata per cue + timing) tidak berubah.
NAME_PATTERNS_S3 = NAME_PATTERNS + [re.compile(r"\bPost miserabile\b")]
# Kata yang tidak boleh mengakhiri baris (S3): kata lemah lama (WEAK_END)
# + aux/modal + penentu/posesif + "no/not/than" — mengakhirinya membelah
# frasa (had|become, no|longer, the|twenty-first, was|no longer a bull).
AKHIR_BARIS_LEMAH_S3 = WEAK_END | {
    "had", "has", "have", "will", "would", "can", "could", "shall",
    "should", "may", "might", "must", "do", "does", "did", "be", "been",
    "being", "am", "are", "no", "not", "than",
    "my", "our", "your", "these", "those", "each", "every"}
# Baris baru sebaiknya tidak diawali penentu ("a/an/the") atau "to"
# (infinitif) bila pecahnya bukan di tanda baca — frasa ("to gather",
# "a recruiting ground") terbelah dari kata kerjanya.
AWAL_LANJUTAN = {"a", "an", "the", "to"}
# (cuplikan_teks, level) — kelompok kata yang pemecah S3-nya butuh
# pelonggaran (seharusnya kosong; dibaca build_shots jadi peringatan).
S3_LONGGAR = []
# Cuplikan baris yang cue-nya diseimbangkan ulang (cue 1 kata digabung /
# dipindah kata — hanya di luar SH001–SH030; dibaca build_shots).
S3_SEIMBANG = []


def _protect_names_s3(text):
    """protect_names + 'Post miserabile' (nama bulla, W4: utuh)."""
    out = protect_names(text)
    return NAME_PATTERNS_S3[-1].sub(
        lambda m: "\u00a0".join(m.group(0).split(" ")), out)


def _satuan_subtitle(text):
    """Tokenisasi teks jadi satuan tak-terpisah untuk pemecah S3.
    Kembalikan list dict {tampil, kata, dash}: `tampil` = teks satuan
    (nama memakai spasi biasa), `kata` = jumlah kata dalam satuan,
    `dash` = True bila kata terakhir satuan diikuti " —" di naskah
    (tanda pisah menempel pada kata sebelumnya; tampil sebagai " —")."""
    t = _protect_names_s3(text)
    satuan = []
    for raw in t.split(" "):
        if raw == "—":
            if satuan:
                satuan[-1]["dash"] = True
            continue
        if raw.endswith("—") and len(raw) > 1:
            raw, dash = raw[:-1], True
        else:
            dash = False
        if not raw:
            continue
        satuan.append({"tampil": raw.replace("\u00a0", " "),
                       "kata": raw.count("\u00a0") + 1, "dash": dash})
    return satuan


def _tampil_baris(satuan):
    """Rangkai satuan jadi satu baris tampilan (' —' menempel kata sebelumnya)."""
    return " ".join(s["tampil"] + (" —" if s["dash"] else "") for s in satuan)


def _pack_words(satuan, maxlen=42):
    """Bungkus satuan jadi baris (S3): <=maxlen kar, tiap baris >=2 kata,
    nama utuh, tanpa baris berakhir kata lemah. Partisi berbiaya terkecil
    (DP): baris pendek (ketidakseimbangan) + penalti pecah (0 sesudah .!? ;
    1 sesudah ,;:— ; 4 di tengah frasa; +3 bila baris berikut diawali
    penentu tanpa tanda baca sebelumnya) — pecah diutamakan di tanda baca,
    dan kata kerja|objek / preposisi|objek tidak terbelah bila ada
    alternatif (acuan: BUNGKUS_ULANG SRT W4). Bila tak ada partisi yang
    memenuhi batas keras, batas dilonggarkan bertahap (kata lemah di ujung,
    lalu baris 1 kata) supaya selalu ada hasil; dicatat di S3_LONGGAR."""
    n = len(satuan)
    if n == 0:
        return []
    if sum(s["kata"] for s in satuan) <= 1:
        return [_tampil_baris(satuan)]

    def _kata_bersih(teks):
        return teks.lower().strip(".,;:!?\"'”’")

    def _coba(longgar):
        INF = float("inf")
        dp = [INF] * (n + 1)
        pil = [-1] * (n + 1)
        dp[0] = 0.0
        for i in range(1, n + 1):
            for j in range(i):
                if dp[j] == INF:
                    continue
                sub = satuan[j:i]
                if sum(s["kata"] for s in sub) < 2 and longgar < 2:
                    continue
                teks = _tampil_baris(sub)
                if len(teks) > maxlen:
                    continue
                if longgar < 1 and i < n:
                    # Baris TERAKHIR kelompok tidak dicek: kata lemah di
                    # ujung kalimat/cue ("... wrote it.", "... to") sah —
                    # yang dilarang hanya membelah frasa DI TENGAH cue.
                    akhir = _kata_bersih(sub[-1]["tampil"].rsplit(" ", 1)[-1])
                    if akhir in AKHIR_BARIS_LEMAH_S3:
                        continue
                biaya = ((maxlen - len(teks)) ** 2) / 50.0
                if i < n:
                    if teks.endswith((".", "!", "?")):
                        pass  # pecah sesudah akhir kalimat: gratis
                    else:
                        if teks.endswith((",", ";", ":", "—")):
                            biaya += 1.0
                        else:
                            biaya += 4.0
                            awal = _kata_bersih(satuan[i]["tampil"].split(" ", 1)[0])
                            if awal in AWAL_LANJUTAN:
                                biaya += 3.0
                        # Tahun melanjutkan frasa tanggal ("November, 1199"):
                        # jangan pisahkan bulan dari tahunnya (bukan akhir
                        # kalimat — tahun di awal kalimat baru tidak kena).
                        awal = _kata_bersih(satuan[i]["tampil"].split(" ", 1)[0])
                        if re.fullmatch(r"\d{4}[,.]?", awal):
                            biaya += 6.0
                if dp[j] + biaya < dp[i]:
                    dp[i] = dp[j] + biaya
                    pil[i] = j
        if dp[n] == INF:
            return None
        garis, i = [], n
        while i > 0:
            j = pil[i]
            garis.append(_tampil_baris(satuan[j:i]))
            i = j
        return list(reversed(garis))

    for longgar in (0, 1, 2):
        hasil = _coba(longgar)
        if hasil is not None:
            if longgar:
                S3_LONGGAR.append((_tampil_baris(satuan)[:60], longgar))
            return hasil
    # Tak terjangkau (satu satuan > maxlen): paksa satu baris per satuan.
    return [_tampil_baris([s]) for s in satuan]


def split_lines(text, maxlen=42):
    """Pecah teks jadi baris subtitle <=42 kar (S3, revisi 2026-12-09):
    tanda pisah "—" dari naskah DIPERTAHANKAN (menempel kata sebelumnya,
    bukan dibuang dan bukan diganti koma — sama dengan SRT W4); tiap baris
    >=2 kata (kata yatim "them"/"ground" bergabung ke baris sebelumnya
    lewat bungkus ulang); nama (NAME_PATTERNS + 'Post miserabile') tidak
    pernah dipotong; pecah diutamakan di tanda baca, tanpa belahan
    kata kerja|objek atau preposisi|objek yang bisa dihindari
    (map-timeline §4 butir 1-4; acuan: BUNGKUS_ULANG SRT W4)."""
    return _pack_words(_satuan_subtitle(text), maxlen)

def build_cues(text, durasi, t_start, onset):
    """Cue subtitle per keputusan 4: <=42 kar/baris, <=2 baris/cue,
    1.0-7.0 dtk/cue, <=20 kar/dtk. Timing proporsional karakter.
    (S3, revisi 2026-12-09) Partisi kata per cue + waktu cue = persis
    builder lama (_split_lines_lama): jumlah kata per cue tidak berubah
    (SRT W4 mengunci jumlah kata per cue) dan waktu mulai/selesai tiap cue
    tidak berubah (target_durasi tetap). Yang dibungkus ulang hanya BARIS
    di dalam tiap cue (split_lines: "—" dipertahankan, tanpa baris yatim,
    tanpa belahan kata kerja|objek)."""
    lines_lama = _split_lines_lama(text)
    n_cues = max((durasi + 6.999) // 7, (len(lines_lama) + 1) // 2)
    n_cues = int(n_cues)
    # bagi baris LAMA ke cue se-merata mungkin (maks 2 baris/cue) — partisi
    # kata per cue inilah yang dipertahankan (timing + jumlah kata per cue).
    groups_lama = [[] for _ in range(n_cues)]
    for i, ln in enumerate(lines_lama):
        groups_lama[min(i * n_cues // max(len(lines_lama), 1), n_cues - 1)].append(ln)
    groups_lama = [g for g in groups_lama if g]
    # S3: cue 1 kata (baris yatim antarcue, warisan pemecah lama — mis.
    # "Louis." di akhir shot) — pindah kata terakhir cue sebelumnya ke cue
    # ini supaya tiap cue >=2 kata; bila cue sebelumnya ikut menipis,
    # gabungkan saja. Hanya terjadi di luar SH001–SH030 (partisi SRT W4
    # tak tersentuh); jumlah cue/waktu cue berubah seperlunya, tetap
    # mengikuti plan (span proporsional karakter, total durasi tetap).
    def _n_kata_group(g):
        return sum(t.count("\u00a0") + 1 for ln in g for t in ln.split(" "))
    _i = 0
    while _i < len(groups_lama):
        if _n_kata_group(groups_lama[_i]) < 2 and len(groups_lama) > 1:
            if _i == 0:
                groups_lama[1] = groups_lama[0] + groups_lama[1]
                del groups_lama[0]
                S3_SEIMBANG.append(text[:60] + " (gabung awal)")
                continue
            _prev = groups_lama[_i - 1]
            _toks = _prev[-1].split(" ")
            _pindah = _toks[-1]
            if _n_kata_group(_prev) - (_pindah.count("\u00a0") + 1) >= 2:
                _prev[-1] = " ".join(_toks[:-1])
                if not _prev[-1]:
                    _prev.pop()
                groups_lama[_i][0] = _pindah + " " + groups_lama[_i][0]
                S3_SEIMBANG.append(text[:60])
            else:
                groups_lama[_i - 1] = _prev + groups_lama[_i]
                del groups_lama[_i]
                S3_SEIMBANG.append(text[:60] + " (gabung)")
                continue
        _i += 1
    total_chars = sum(len(l) for l in lines_lama)
    spans = []
    for g in groups_lama:
        chars = sum(len(l) for l in g)
        spans.append((chars / total_chars) * durasi if total_chars else durasi)
    # Clamp tiap cue ke [1.0, 7.0] dtk (Keputusan 4) dengan redistribusi waktu
    # antar-cue; total durasi tetap. Bila tidak muat, gabungkan cue terkecil.
    def _clamp(sp):
        sp = list(sp)
        for _ in range(20):
            kecil = [i for i, v in enumerate(sp) if v < 1.0 - 1e-9]
            besar = [i for i, v in enumerate(sp) if v > 7.0 + 1e-9]
            if not kecil and not besar:
                return sp
            if kecil and len(sp) > 1:
                i = min(kecil, key=lambda k: sp[k])
                donor = max(range(len(sp)), key=lambda k: sp[k])
                if sp[donor] <= 1.0 + 1e-9:
                    # tidak ada donor: gabungkan cue terkecil ke tetangganya
                    j = i + 1 if i + 1 < len(sp) else i - 1
                    sp[j] += sp[i]
                    del sp[i]
                    return _clamp(sp) if len(sp) > 1 else sp
                ambil = min(1.0 - sp[i], sp[donor] - 1.0)
                sp[i] += ambil
                sp[donor] -= ambil
                continue
            if besar:
                i = max(besar, key=lambda k: sp[k])
                kelebihan = sp[i] - 7.0
                sp[i] = 7.0
                penerima = [k for k in range(len(sp)) if k != i and sp[k] < 7.0]
                if not penerima:
                    return sp
                for k in penerima:
                    tambah = min(kelebihan, 7.0 - sp[k])
                    sp[k] += tambah
                    kelebihan -= tambah
                    if kelebihan <= 1e-9:
                        break
                if kelebihan > 1e-9:
                    return sp
                continue
            return sp
        return sp
    spans = _clamp(spans)
    # bila cue digabung, kelompokkan ulang garisnya seperlunya
    while len(spans) < len(groups_lama):
        groups_lama = groups_lama[:-2] + [groups_lama[-2] + groups_lama[-1]] if len(groups_lama) >= 2 else groups_lama
    # S3: bungkus ulang BARIS di dalam tiap cue dengan split_lines (baru).
    # Satuan dipotong dari teks naskah menurut hitungan kata kelompok lama
    # (nama = satuan multi-kata, "—" menempel kata sebelumnya); jumlah kata
    # per cue dan waktunya TIDAK berubah — hanya pemecahan barisnya.
    satuan = _satuan_subtitle(text)
    groups_baru, idx = [], 0
    for g in groups_lama:
        n_kata = sum(t.count("\u00a0") + 1 for ln in g for t in ln.split(" "))
        ambil, hitung = [], 0
        while idx < len(satuan) and hitung < n_kata:
            ambil.append(satuan[idx])
            hitung += satuan[idx]["kata"]
            idx += 1
        assert hitung == n_kata, f"partisi cue S3 meleset: {text[:40]!r}"
        baru = split_lines(_tampil_baris(ambil))
        assert sum(1 for ln in baru for w in ln.split(" ") if w != "—") == n_kata, \
            f"bungkus ulang S3 mengubah jumlah kata: {text[:40]!r}"
        groups_baru.append(baru)
    assert idx == len(satuan), f"satuan S3 tersisa: {text[:40]!r}"
    # Jeda 2 frame (66 ms) antar cue berurutan di baris yang sama
    # (Opus review v3.3 A4; format/v6.4 subtitle.jeda_antar_cue_frame).
    cues, t = [], onset
    for gi, (g, span) in enumerate(zip(groups_baru, spans)):
        chars = sum(len(l) for l in g)
        mulai = round(t_start + t + gi * 0.066, 3)
        cues.append({"teks": g, "mulai_s": mulai,
                     "selesai_s": round(mulai + span, 3),
                     "karakter_per_detik": round(chars / span, 1) if span else 0})
        t += span
    return cues

def hitung_kilas_balik(events, rows_by_id):
    """Tandai event.rel kilas_balik / lompat_maju (vonis Opus 2026-12-09,
    delegasi Skipper 2026-12-09 20:05). Rumus: interval [awal, akhir] dari
    rel.tanggal + tanggal_presisi; "tanggal terbesar" per SEKSI + satu
    pembanding lintas seksi untuk entri pertama tiap seksi. Lompat-maju
    (awal > akhir rentang_bab[Bagian]) tidak menaikkan maks, bukan pembanding.
    Pendamping (rel null) dan pointer prolog tanpa tanggal dilewati.
    Parser interval = _tanggal_interval dari rencana_cek (satu sumber)."""
    sys.path.insert(0, str(LINT.parent))
    from rencana_cek import _tanggal_interval

    def _tgl(s):
        y, m, d = (int(v) for v in s.split("-"))
        return (y, m, d)

    rentang = {b: (_tgl(a), _tgl(z)) for b, (a, z) in RENTANG_BAB.items()}
    m_seksi, p_bagian = {}, {}
    for e in events:
        e["kilas_balik"] = False
        e["lompat_maju"] = False
        if e.get("pendamping_dari"):
            continue
        bab = rows_by_id[e["start"]]["bab"]
        bagian = bab if bab in ("HOOK", "PROLOG", "WHAT-IF") or "." not in bab else bab.split(".")[0]
        tgl = e["rel_tanggal"]
        if not tgl:
            continue  # pointer prolog tanpa tanggal (B3 (5)) — dilewati, bukan GAGAL
        iv = _tanggal_interval(tgl, e["tanggal_presisi"])
        if iv is None:
            raise AssertionError(f"K3: rel.tanggal tak terbaca: {e['id']} {tgl!r}")
        if bagian in rentang and iv[0] > rentang[bagian][1]:
            e["lompat_maju"] = True
            continue
        if bab not in m_seksi:
            p = p_bagian.get(bagian)
            e["kilas_balik"] = p is not None and iv[1] < p[0]
            m_seksi[bab] = iv[0]
        else:
            e["kilas_balik"] = iv[1] < m_seksi[bab]
            if iv[0] > m_seksi[bab]:
                m_seksi[bab] = iv[0]
        p_bagian[bagian] = (iv[0], e["id"], tgl)

# ---------------------------------------------------------------- bangun
def build_events(rows, ev32):
    """Event v3.3 dari event v3.2 (dipakai ulang per event) + 2 event baru.
    - Garis awal event v3.2 yang masih berurutan di v3.3 -> event yang sama
      (subjek, tempat, polity, wilayah, kelas, tanggal/ticker/rel dipakai ulang).
    - ev_051 v3.2 terpecah: S140 tetap event kematian (baris [S140]);
      S141 masuk event BARU "LIFE" (potret hidup, baris [N01, S141]).
    - N01 -> awal LIFE. N03/N06 BUKAN awal event (Opus review v3.3 Berat 3):
      ev_046 (Ghurid) mulai S207, ev_099 (Laskaris) mulai S124.
      N02/N04/N05 = baris peta di bawah event berjalan (bukan event baru).
    - ev_077 v3.2 (S188) HILANG — tidak ada di starts.
    - Event BARU Waterford (S322, Opus review v3.3 ringan #2).
    Penomoran baru ev_001..ev_132 mengikuti urutan v3.3; teks panel dibaca
    dari teks-panel.json v3.3 dengan id baru (KeyError bila kurang entri)."""
    rows_by_id = {r["id"]: r for r in rows}
    teks_panel = load_teks_panel()
    first32 = {old: e["baris"][0] for old, e in ev32.items()}
    starts = []  # (old_id atau "LIFE"/"WATERFORD", start_lid, baris_event)
    for r in rows:
        lid = r["id"]
        if lid == "N01":
            starts.append(("LIFE", lid, ["N01", "S141"]))
        elif lid == "S207":
            # Opus review v3.3 Berat 3: ev_046 (Ghurid, old ev_084) pindah
            # dari N03 ke S207 — faktanya dari S207, bukan dari jembatan N03.
            starts.append(("ev_084", lid, ["S207"]))
        elif lid == "S124":
            # Opus review v3.3 Berat 3: ev_099 (Laskaris, old ev_047) pindah
            # dari N06 ke S124 — Laskaris baru disebut di S124.
            starts.append(("ev_047", lid, ["S124", "S125", "S126"]))
        elif lid == "S322":
            # Opus review v3.3 ringan #2: event BARU Waterford (Jun 1210).
            starts.append(("WATERFORD", lid, ["S322"]))
        elif lid in first32.values():
            old = next(o for o, f in first32.items() if f == lid)
            if old in ("ev_084", "ev_047"):
                continue  # sudah dimulai di S207/S124
            if old == "ev_051":
                starts.append((old, lid, ["S140"]))
            else:
                starts.append((old, lid, list(ev32[old]["baris"])))
    assert len(starts) == 132, f"event v3.3: {len(starts)}"
    assert "ev_077" not in {o for o, _, _ in starts}
    events = []
    for i, (old, start, baris) in enumerate(starts, 1):
        new_id = f"ev_{i:03d}"
        tp = teks_panel[new_id]  # KeyError bila teks-panel.json kurang entri
        if old == "LIFE":
            rec = {"subject": "Maimonides", "kelas": "ILUSTRASI-GENERATE",
                   "jenis_beat": "TOKOH", "polity": "ayyubid-sultanate",
                   "tempat": "Fustat", "marker_jenis": "capital", "wilayah": "W3",
                   "ticker": "1165", "rel_tanggal": "1165",
                   "tanggal_presisi": "tahun",
                   "tanggal_sumber": "naskah:S143 (tanggal pertama di jendela panel)",
                   "dir": None, "asal": "ai-ala-delacroix", "label_ai": True}
        elif old == "WATERFORD":
            rec = {"subject": "Waterford Landing", "kelas": "ILUSTRASI-GENERATE",
                   "jenis_beat": "ADEGAN", "polity": "angevin-empire",
                   "tempat": "Waterford", "marker_jenis": "city", "wilayah": "W1",
                   "ticker": "June 1210", "rel_tanggal": "Jun 1210",
                   "tanggal_presisi": "tanggal",
                   "tanggal_sumber": "naskah:S322",
                   "dir": None, "asal": "ai-ala-delacroix", "label_ai": True}
        else:
            rec = ev32[old]
        # Koreksi tanggal/ticker/rel Opus (Berat 2 + B5) — kunci baris masuk.
        ov = TANGGAL_OVERRIDE.get(start)
        if ov:
            rec = dict(rec)
            for k in ("ticker", "rel_tanggal", "tanggal_sumber", "tanggal_presisi"):
                if k in ov:
                    rec[k] = ov[k]
        # S9: ev_003 (S016) kelas artefak -> ilustrasi generate (KELAS_OVERRIDE);
        # asal + label_ai ikut berubah (panel.asal ai-ala-delacroix, label_ai true).
        if start in KELAS_OVERRIDE:
            rec = dict(rec)
            rec.update(KELAS_OVERRIDE[start])
            rec["asal"] = "ai-ala-delacroix"
            rec["label_ai"] = True
        # Opus B8: slot Delacroix asli (ev_065, S108).
        if start == "S108":
            rec = dict(rec)
            rec["asal"] = "delacroix-asli"
            rec["label_ai"] = False
        events.append({
            "id": new_id, "old_id": old, "panel_id": f"pnl_{i:03d}",
            "subject": rec["subject"], "bab": rows_by_id[start]["bab"],
            "start": start, "end": baris[-1], "lines": list(baris),
            "dir": DIREKTORI_OVERRIDE.get(start, rec["dir"]), "ticker": rec["ticker"],
            "rel_tanggal": rec["rel_tanggal"],
            "tanggal_presisi": rec["tanggal_presisi"],
            "tanggal_sumber": rec["tanggal_sumber"],
            "rel_teks": tp["judul"], "panel_judul": tp["judul"],
            "panel_teks": tp["teks"], "panel_mode": tp["mode"],
            "keluarga": keluarga_event(start, rows_by_id[start]["bab"]),
            "mode": "panel" if start in PANEL_STARTS else "kolase",
            "polity_pihak": (list(POLITY_PIHAK[start]) if start in POLITY_PIHAK
                             else ([rec["polity"]] if rec["polity"] else [])),
            "polity": rec["polity"], "tempat": rec["tempat"],
            "marker_jenis": rec["marker_jenis"],
            "sumber_place": f"v3.2:{old}" if old not in ("LIFE", "WATERFORD") else "baru-v3.3",
            "wilayah": rec["wilayah"],
            "kelas": rec["kelas"], "jenis_beat": rec["jenis_beat"],
            "asal": rec["asal"], "label_ai": rec["label_ai"],
        })
    # K2: kartu pendamping — ticker = ticker induk.
    _by_id = {e["id"]: e for e in events}
    for _cid, _pid in PENDAMPING.items():
        _by_id[_cid]["pendamping_dari"] = _pid
        _by_id[_cid]["ticker"] = _by_id[_pid]["ticker"]
    # K3: kilas balik + lompat-maju (rumus vonis Opus 2026-12-09).
    hitung_kilas_balik(events, rows_by_id)
    return events

def build_shots(rows, events, assets, neighbors, wash):
    rows_by_id = {r["id"]: r for r in rows}
    ev_by_start = {e["start"]: e for e in events}
    ev_by_line = {}
    cur_ev = None
    for r in rows:
        if r["id"] in ev_by_start:
            cur_ev = ev_by_start[r["id"]]
        if cur_ev:
            ev_by_line[r["id"]] = cur_ev
    dur = assets["durasi_wav_dtk"]
    onset = assets["onset_s"]
    # timing kumulatif (S7: jeda pra-VO memperpanjang slot shot itu sendiri;
    # semua shot sesudahnya ikut mundur sebesar jeda).
    t_start, t = {}, 0.0
    for r in rows:
        t_start[r["id"]] = round(t, 3)
        t += dur[r["id"]] * GAP + JEDA_PRA_VO.get(r["id"], 0.0)
    total = round(t, 3)
    # gerak panel (Keputusan 1): siklus Ken Burns; artefak = pan pelan detail.
    cycle = ["push_in", "pull_out", "pan_kiri", "pan_kanan", "pan_atas", "pan_bawah"]
    skala_cycle = [[1.04, 1.08], [1.05, 1.10], [1.04, 1.09]]
    fokus_cycle = [(0.5, 0.5), (0.38, 0.42), (0.62, 0.42),
                   (0.42, 0.62), (0.58, 0.58), (0.5, 0.38)]
    ci, ai, prev_jenis = 0, 0, None
    for e in events:
        if e["kelas"] == "ARTEFAK-DATA":
            jenis = "pan_kiri" if ai % 2 == 0 else "pan_kanan"
            if jenis == prev_jenis:
                jenis = "pan_kanan" if jenis == "pan_kiri" else "pan_kiri"
            ai += 1
            skala = [1.04, 1.06]
            fokus = (0.5, 0.5)
        else:
            jenis = cycle[ci % len(cycle)]
            ci += 1
            skala = skala_cycle[(ci - 1) % len(skala_cycle)]
            fokus = fokus_cycle[(ci - 1) % len(fokus_cycle)]
        e["gerak"] = {"jenis": jenis, "skala": skala, "fokus": list(fokus),
                      "easing": "sine_in_out", "parallax": False}
        prev_jenis = jenis
    # Perbaiki pasangan berurutan yang sama jenis (artefak pan bisa
    # bertabrakan dengan pilihan siklus baris berikutnya).
    _pilihan = ["push_in", "pull_out", "pan_kiri", "pan_kanan", "pan_atas", "pan_bawah"]
    for i in range(1, len(events)):
        if events[i]["gerak"]["jenis"] == events[i - 1]["gerak"]["jenis"]:
            nxt = events[i + 1]["gerak"]["jenis"] if i + 1 < len(events) else None
            for cand in _pilihan:
                if cand == events[i - 1]["gerak"]["jenis"] or cand == nxt:
                    continue
                if cand == "push_in" and sum(
                        1 for x in events if x["gerak"]["jenis"] == "push_in") >= 52:
                    continue
                events[i]["gerak"]["jenis"] = cand
                if events[i]["kelas"] == "ARTEFAK-DATA":
                    events[i]["gerak"]["skala"] = [1.04, 1.06]
                break
    # Opus 5-9 keputusan 2 (v3.3: 13 panel jangkar, maks 1/seksi) -> parallax
    # dua lapis. PERUBAHAN Opus 2026-12-09 (L14 + B2): parallax HANYA untuk
    # event mode panel — daftar jangkar disaring lewat aturan itu. Yang lolos:
    # S104, S152, S159, S171, S190, S236 (6). GUGUR: S010, S067, S083, S217,
    # S264, S303, S342 (kolase). S303 -> push_in (B2); S311 (Béziers) juga
    # kolase, jadi tidak jadi jangkar. Konflik S152/S264 (B1) gugur karena
    # S264 kolase. S217 "dipertahankan" B2 tidak bertahan di bawah saringan.
    _fokus_jangkar = [(0.5, 0.5), (0.38, 0.42), (0.62, 0.42),
                      (0.42, 0.62), (0.58, 0.58)]
    _skala_jangkar = [[1.04, 1.08], [1.05, 1.10]]
    for _ai, e in enumerate([x for x in events
                             if x["start"] in ANCHOR_STARTS and x["mode"] == "panel"]):
        e["gerak"] = {"jenis": "parallax_2L",
                      "skala": _skala_jangkar[_ai % len(_skala_jangkar)],
                      "fokus": list(_fokus_jangkar[_ai % len(_fokus_jangkar)]),
                      "easing": "sine_in_out", "parallax": True}
    # Opus review v3.3 B2: S303 (ev_123) turun jadi push_in.
    _s303 = next(x for x in events if x["start"] == "S303")
    _s303["gerak"] = {"jenis": "push_in", "skala": [1.04, 1.08],
                      "fokus": [0.38, 0.42], "easing": "sine_in_out",
                      "parallax": False}
    # offset_s: estimasi proporsional posisi kata kunci event (Keputusan 4).
    # Kata kunci = kemunculan TERAKHIR-awal di antara kata subjek, tempat, dan
    # 3 kata isi pertama (lewati klausa tanggal di awal baris). Tempat saja
    # tidak cukup: pada "A new patriarch crowned him at Nicaea." kata
    # kuncinya "patriarch"/"crowned" (awal), bukan "Nicaea" (akhir).
    STOPWORDS = {"the", "a", "an", "and", "or", "but", "of", "to", "in", "on",
                 "at", "by", "for", "with", "from", "as", "is", "was", "were",
                 "are", "be", "been", "being", "has", "have", "had", "will",
                 "would", "can", "could", "shall", "should", "may", "might",
                 "must", "do", "does", "did", "he", "she", "it", "they", "we",
                 "you", "his", "her", "their", "its", "our", "your", "this",
                 "that", "these", "those", "there", "here", "when", "where",
                 "why", "how", "what", "who", "whom", "whose", "which",
                 "while", "after", "before", "since", "until", "than", "then",
                 "so", "yet", "nor", "both", "each", "every", "all", "any",
                 "no", "not", "only", "just", "even", "still", "already",
                 "soon", "later", "first", "next", "also", "more", "most",
                 "own", "same", "such", "too", "very", "over", "under",
                 "again", "further", "once", "out", "up", "down", "off",
                 "above", "below", "between", "through", "during", "against",
                 "into", "upon", "about", "across", "behind", "beyond",
                 "plus", "except", "per", "via"}
    for e in events:
        first = rows_by_id[e["start"]]
        teks = first["teks"]
        mpre = re.match(r"^(In|On|At)\s+[^,]+,\s*", teks)
        prefix = mpre.end() if (mpre and re.search(
            r"(January|February|March|April|May|June|July|August|September|"
            r"October|November|December|spring|summer|autumn|fall|winter|\d{4})",
            mpre.group(0), re.I)) else 0
        positions = []
        for src in (e["subject"], e["tempat"]):
            for w in re.findall(r"[A-Za-zÀ-ÿ]+", src):
                if len(w) >= 4:
                    m = re.search(r"\b" + re.escape(w) + r"\b", teks, re.I)
                    if m:
                        positions.append(m.start())
        n_isi = 0
        for wm in re.finditer(r"[A-Za-zÀ-ÿ]+", teks[prefix:]):
            if len(wm.group(0)) >= 4 and wm.group(0).lower() not in STOPWORDS:
                positions.append(prefix + wm.start())
                n_isi += 1
                if n_isi >= 3:
                    break
        key = min(positions) if positions else 0
        est = onset[e["start"]] + (key / max(len(teks), 1)) * dur[e["start"]]
        e["offset_s"] = round(est, 1) if est > 3.0 else 0.0
        e["offset_sumber"] = "estimasi-proporsional" if est > 3.0 else "nol (kata kunci <=3 dtk)"
        # Opus review v3.3 B7: 8 estimasi diterima (diskalakan speed-82 -> 92).
        if e["start"] in OFFSET_OVERRIDE:
            e["offset_s"], e["offset_sumber"] = OFFSET_OVERRIDE[e["start"]]
        # S7: onset dinding shot jeda = onset WAV + jeda pra-VO (WAV shot itu
        # dan semua sesudahnya mundur; offset kata kunci di dalam WAV tetap
        # dihitung dari onset mentah).
        _onset_dinding = onset[e["start"]] + JEDA_PRA_VO.get(e["start"], 0.0)
        e["masuk_s"] = round(t_start[e["start"]] + _onset_dinding + e["offset_s"] - 0.20, 3)
    # Aturan tunggu/gabung (Keputusan 4): panel ditahan min 6 dtk. Bila panel
    # berikutnya masuk <6 dtk sesudah panel sebelumnya, panel itu MENUNGGU
    # (masuk ditunda sampai 6 dtk sesudah panel sebelumnya) — kecuali bila
    # penundaan melewati akhir narasi eventnya sendiri, maka panel DIGABUNG
    # ke panel sebelumnya (tidak tampil terpisah; rail tetap melangkah).
    for j, e in enumerate(events):
        e["masuk_s_aktual"] = e["masuk_s"]
        e["sinkron_keputusan"] = "normal"
        e["tunggu_dtk"] = 0.0
        if j == 0:
            continue
        prev = events[j - 1]
        batas = round(prev["masuk_s_aktual"] + 6.0, 3)
        if e["masuk_s"] < batas:
            akhir_narasi = round(t_start[e["end"]] + dur[e["end"]] * GAP, 3)
            if batas > akhir_narasi:
                e["masuk_s_aktual"] = prev["masuk_s_aktual"]
                e["sinkron_keputusan"] = "gabung"
                e["tunggu_dtk"] = round(batas - e["masuk_s"], 1)
            else:
                e["masuk_s_aktual"] = batas
                e["sinkron_keputusan"] = "menunggu"
                e["tunggu_dtk"] = round(batas - e["masuk_s"], 1)
    # S7: panel wash-pertama digeser maks S7_GESER_MAKS dtk bila wash (mulai
    # di potong shot, 0,9 dtk) belum selesai saat panel masuk. Geser dicatat
    # di s7_geser_dtk; bila tetap kurang, gerbang S7 GAGAL (wash-telat).
    for e in events:
        if e["start"] in WASH_PERTAMA and e["start"] not in JEDA_PRA_VO:
            _wash_akhir = round(t_start[e["start"]] + WASH_PERTAMA[e["start"]], 3)
            if _wash_akhir > e["masuk_s_aktual"]:
                _geser = min(S7_GESER_MAKS, round(_wash_akhir - e["masuk_s_aktual"], 3))
                e["masuk_s_aktual"] = round(e["masuk_s_aktual"] + _geser, 3)
                e["s7_geser_dtk"] = _geser
    # tampil panel AKTUAL + reframe (>24 dtk -> crop 1.5x di awal baris berikut
    # setelah 12 dtk tampil)
    for j, e in enumerate(events):
        masuk_next = events[j + 1]["masuk_s_aktual"] if j + 1 < len(events) else total
        e["tampil_dtk"] = round(masuk_next - e["masuk_s_aktual"], 1)
        if e["sinkron_keputusan"] == "gabung":
            e["tampil_dtk"] = 0.0
        # Opus review v3.3 B3: reframe DIHAPUS semua episode ini — reframe
        # hanya bila tahan_dtk >24 dtk; di bawah 7c maks 16 dtk jadi tak
        # pernah terpicu (32 reframe lama -> null semua).
        e["reframe"] = None
    # Opus 5-9 keputusan 9: gabung kelompok artefak (satu panel per kelompok).
    # Anggota selain kepala: tidak masuk terpisah (tampil 0, mt.panel None di
    # rakitan shot); rel tetap melangkah per event; teks kartu mereka tersimpan
    # di teks-panel.json tapi tidak tampil terpisah.
    ev_by_start = {e["start"]: e for e in events}
    for grp in ARTEFAK_MERGE:
        head = ev_by_start[grp[0]]
        for s0 in grp[1:]:
            m = ev_by_start[s0]
            m["masuk_s_aktual"] = head["masuk_s_aktual"]
            m["sinkron_keputusan"] = "gabung-artefak"
            m["digabung_ke"] = head["id"]
            m["tunggu_dtk"] = 0.0
            m["tampil_dtk"] = 0.0
            m["reframe"] = None
        nxt = next((e for e in events
                    if e["masuk_s_aktual"] > head["masuk_s_aktual"]
                    and e["sinkron_keputusan"] not in ("gabung", "gabung-artefak")),
                   None)
        head["tampil_dtk"] = round(
            (nxt["masuk_s_aktual"] if nxt else total) - head["masuk_s_aktual"], 1)
        head["reframe"] = None  # B3: reframe dihapus (lihat atas).
    # Amandemen 7c atas Opus 4(c): gap >=16 dtk -> panel ditahan 12 dtk
    # (jangkar 16 dtk), lalu fase peta; gap <16 dtk -> aturan lama (min 6 dtk).
    # tahan_dtk = durasi panel benar-benar terlihat; tampil_dtk tetap berarti
    # selang sampai panel berikutnya masuk (dipakai lint + reframe).
    for e in events:
        if e["sinkron_keputusan"] in ("gabung", "gabung-artefak"):
            e["tahan_dtk"] = 0.0
            e["fase_peta_dtk"] = 0.0
        elif e["tampil_dtk"] >= 16:
            # B5 (Opus): jangkar 16 dtk HANYA event mode panel.
            e["tahan_dtk"] = 16.0 if (e["start"] in ANCHOR_STARTS
                                      and e["mode"] == "panel") else 12.0
            e["fase_peta_dtk"] = round(e["tampil_dtk"] - e["tahan_dtk"], 1)
        else:
            e["tahan_dtk"] = e["tampil_dtk"]
            e["fase_peta_dtk"] = 0.0
    # kumulatif k (wilayah lampau 0.45) + border_tampak.
    # Aturan Opus (review Song v2, Berat 2, dipersempit; cek cek_polity_mask):
    # "k untuk polity tanpa mask diabaikan mesin dan tidak boleh ditulis di
    # `k`." — k HANYA memuat polity ber-wash (himpunan `wash` dari
    # garis-v4/indeks.json, field "event"); 14 polity tanpa mask (almohad,
    # champagne, toulouse, ghurid, HRE, khmer, france, hungary, jerusalem,
    # papal, pisa, venice, bulgaria, western-xia) TETAP di polity_aktif +
    # border_tampak (border + label dinamis), tapi TIDAK PERNAH di k.
    # Event dua pihak (ev_115 Kaixi) memberi k=1 ke SEMUA pihaknya.
    seen, k_state = [], {}
    line_state = {}
    for r in rows:
        ev = ev_by_line.get(r["id"])
        if r["id"] in POLITY_OVERRIDE:
            parties = [POLITY_OVERRIDE[r["id"]]]
        elif ev:
            parties = list(ev.get("polity_pihak")
                           or ([ev["polity"]] if ev["polity"] else []))
        else:
            parties = []
        for p in parties:
            if p and p not in seen:
                seen.append(p)
        k = {p: 0.45 for p in seen if p in wash}
        for p in parties:
            if p in wash:
                k[p] = 1
        if r["id"] in K045_LINES:
            # Opus 5-9 keputusan 8: M1 sembunyi di 1261; Bizantium tetap k=0,45
            # (garis partisi 1204 bukan peta 1261). border_tampak tidak berubah.
            k["byzantine-empire"] = 0.45
        if r["bab"] in ("HOOK", "PROLOG"):
            if PROLOG_WASH == "wash":
                # Opus review Song ringan #4: prolog (SH001-SH012) menampilkan
                # ke-8 wash (k=0,45); prolog tidak menambah `seen`.
                k = {p: 0.45 for p in sorted(wash)}
            else:
                # Opus review ulang B1: prolog k={} (wash = klaim "polity ini
                # subjek event"; prolog belum menyebut Song). DIPUTUSKAN Skipper 2026-12-09.
                k = {}
        line_state[r["id"]] = (ev, dict(k), list(seen))
    # m1/m2 per baris (v3.3: seksi, bukan nomor bab v3.2).
    # M1: garis S112-S139 (sama seperti v3.2) + seluruh III.1 (Adrianopel,
    # padanan Bab 11 v3.2). M2: seksi stepa I.9/II.4/III.3, plus III.4/III.5/
    # III.6 bila teks menyebut Mongol — PERUBAHAN v3.3: kurultai III.4 kini
    # M2 (di v3.2 M2 mati di sana karena aturan bab-7 saja; M2 = segmen
    # Temujin/Mongol). S328-S332 (III.6) tetap sembunyi via aturan di bawah.
    def m1_m2(r):
        if r["id"] == "N06":
            # Opus review v3.3 Berat 3/A5: M1 nyala di SH232 (N06, pembuka III.2).
            return "M1"
        n = int(r["id"][1:]) if r["id"].startswith("S") else -1
        if 112 <= n <= 139:
            return "M1"
        if r["bab"] == "III.1":
            # Opus 5-9 keputusan 8: M1 menyala di seluruh III.1 (Adrianopel 1205
            # masih dalam masa partisi).
            return "M1"
        if r["bab"] in ("I.9", "II.4", "III.3"):
            return "M2"
        if 236 <= n <= 241:
            # Kurultai III.4 (S236-S241): SELURUH rangkaian M2, termasuk
            # S239-S240 yang tak menyebut kata kunci Mongol (terjemahan nama
            # + miniatur 2 abad kemudian) — keduanya bagian dari rangkaian
            # kurultai yang sama. Aturan kata kunci di bawah hanya untuk
            # III.4/III.5/III.6 di luar rangkaian ini.
            return "M2"
        if r["bab"] in ("III.4", "III.5", "III.6") and re.search(
                r"mongol|temujin|steppe|kereit|naiman|jamukha|kurultai|onon|genghis",
                r["teks"], re.I):
            return "M2"
        return "sembunyi"
    # Opus review v3.3 A5: M2 tidak boleh berkedip nyala/mati per baris —
    # isi celah <=3 baris antar dua baris M2 dalam seksi yang sama, dan
    # sambung 1 baris penutup sesudah M2 terakhir bila itu baris terakhir
    # seksi. (III.4: S259->S260; III.6: S333-S341 penuh; III.5 tak berubah —
    # S299/S300 berdampingan dan bukan baris akhir seksi.)
    m1m2_state = {r["id"]: m1_m2(r) for r in rows}
    _rows_by_bab = {}
    for _r in rows:
        _rows_by_bab.setdefault(_r["bab"], []).append(_r["id"])
    for _bab, _lids in _rows_by_bab.items():
        _on = [_i for _i, _lid in enumerate(_lids) if m1m2_state[_lid] == "M2"]
        if not _on:
            continue
        for _a, _b in zip(_on, _on[1:]):
            if _b - _a <= 4:  # celah <=3 baris di antaranya
                for _i in range(_a, _b + 1):
                    m1m2_state[_lids[_i]] = "M2"
        if _on[-1] == len(_lids) - 2:
            m1m2_state[_lids[-1]] = "M2"
    # rel tampil (maks 12, masa depan disembunyikan)
    # K2: pendamping tidak masuk rel. S8: saat bab berganti PROLOG -> I.1,
    # SEMUA pointer prolog dikosongkan dari rel.tampil.
    introduced = []
    rel_state = {}
    _prev_bab = None
    for r in rows:
        if _prev_bab == "PROLOG" and r["bab"] != "PROLOG":
            introduced.clear()
        _prev_bab = r["bab"]
        if r["id"] in ev_by_start:
            _e0 = ev_by_start[r["id"]]
            if not _e0.get("pendamping_dari"):
                introduced.append(_e0["id"])
        rel_state[r["id"]] = list(introduced[-12:])
    # rakit shots
    shots, warnings = [], []
    prev_focus = None
    pos_baris = {r2["id"]: i for i, r2 in enumerate(rows)}
    # State kamera (Opus 5-9 keputusan 4) + riwayat marker per seksi (keputusan 3).
    riwayat_bab = {}   # bab -> [(ev_id, tempat)] yang sudah masuk di bab itu
    zoom_kini, wilayah_kini, prev_bab_kam = Z1, None, None
    panel_x_kini, panel_masuk_ke = None, 0  # transisi keputusan 7
    for idx, r in enumerate(rows, 1):
        lid, bab = r["id"], r["bab"]
        ev, k, seen_now = line_state[lid]
        slot = round(dur[lid] * GAP + JEDA_PRA_VO.get(lid, 0.0), 3)
        is_panel = lid in ev_by_start
        e = ev_by_start.get(lid)
        # Fokus peta v3.3: tempat event berjalan (v3.2 memakai kolom visual
        # naskah yang tidak ada di v3.3); dibawa terus untuk baris peta.
        focus = ev["tempat"] if ev else prev_focus
        if is_panel:
            kelas, jenis_beat = e["kelas"], e["jenis_beat"]
            rute = "generate" if kelas == "ILUSTRASI-GENERATE" else "berkas-asli"
            metode = "GEMINI-GENERATE" if kelas == "ILUSTRASI-GENERATE" else "ARTEFAK-DATA-ASLI"
            pengeksekusi = "kowalski-browser" if kelas == "ILUSTRASI-GENERATE" else "footage-finder"
            gerak = "kamera"
            label_layar = "AI generated" if kelas == "ILUSTRASI-GENERATE" else None
            brief = None
            if kelas == "ILUSTRASI-GENERATE":
                brief = (f"Panel {e['subject']}: {r['teks'][:110]} — gaya Delacroix, "
                         f"{BRIEF_TICKER.get(lid) or e['ticker'] or ''}, {e['tempat']}; tokoh dari belakang/jauh/siluet, "
                         f"wajah tidak terlihat; tanpa benda anakronistik.")
            if lid in BRIEF_OVERRIDE:
                # Opus B6: brief SH279 (S252) pengganti persis.
                brief = BRIEF_OVERRIDE[lid]
            if e["asal"] == "delacroix-asli":
                # Opus B8: slot Delacroix asli — cari berkasnya, jangan generate.
                kelas, rute = "ARSIP-STILL", "cari"
                metode, pengeksekusi = "ARSIP-STILL", "footage-finder"
                label_layar, brief = None, DELACROIX_BRIEF
            bukti = (f"Still panel {e['subject']} ala Delacroix; {e['tempat']} dikenali; "
                     f"tanpa wajah tokoh terlihat")
            if e["asal"] == "delacroix-asli":
                bukti = (f"Lukisan asli Delacroix 1840, The Entry of the Crusaders into "
                         f"Constantinople; {e['tempat']} dikenali; berkas sumber ≥1280 px")
            benda = f"crop Ken Burns {e['gerak']['jenis']} atas still {e['subject']}"
            if lid == "S016":  # S9: still AI Paus dari belakang (bukan bulla/dokumen).
                bukti = ("Still panel Paus Innocent III dari belakang menyerukan perang "
                         "salib dari tangga di Roma, ala Delacroix; Roma dikenali; "
                         "tanpa wajah tokoh terlihat")
                benda = (f"crop Ken Burns {e['gerak']['jenis']} atas still Paus dari "
                         "belakang menyerukan perang salib")
            keadaan = (f"skala {e['gerak']['skala'][0]} → {e['gerak']['skala'][1]}, "
                       f"fokus {e['gerak']['fokus']}")
            ketuk = "panel"
            if e.get("sinkron_keputusan") == "gabung-artefak":
                bukti = (f"Panel artefak {e['subject']} digabung ke {e['digabung_ke']} "
                         f"(satu panel artefak per kelompok); panel kelompok tetap tampil")
                benda = f"panel artefak kelompok {e['digabung_ke']} tetap tampil"
                keadaan = (f"panel ini digabung (tampil 0 dtk); "
                           f"rel tetap melangkah {e['id']}")
        else:
            kelas, jenis_beat = "PETA", ("PERJALANAN" if r["jenis"] == "JEMBATAN" else "LOKASI")
            rute, metode, pengeksekusi, gerak = "buat", "PETA-V4", "skrip-renderer", "bangun"
            label_layar, brief = None, None
            cur_subj = ev["subject"] if ev else "—"
            bukti = (f"Peta v4 {focus or 'plain'}; panel {cur_subj} tetap tampil; "
                     f"rel menyorot {ev['rel_teks'] if ev else '—'}")
            if prev_focus and focus and prev_focus != focus:
                benda = f"kamera peta: {prev_focus} → {focus}"
                keadaan = f"pusat {prev_focus} → {focus}; rel tetap {ev['id'] if ev else '—'}"
            else:
                benda = f"kamera peta diam di {focus or 'plain'}"
                keadaan = f"peta {focus or 'plain'}; panel {cur_subj} tetap tampil"
            ketuk = "peta"
        # mt — polity aktif = SEMUA pihak event (dua pihak: Jin + Song);
        # border = aktif + tetangga SEMUA polity aktif (Berat 1 Song).
        aktif = []
        if lid in POLITY_OVERRIDE:
            aktif = [POLITY_OVERRIDE[lid]]
        elif ev:
            aktif = list(ev.get("polity_pihak")
                         or ([ev["polity"]] if ev["polity"] else []))
        border = []
        if aktif:
            # border polity aktif + SEMUA tetangga langsung (peta v4)
            border = list(dict.fromkeys(
                [p for a in aktif for p in [a] + neighbors.get(a, [])]))
        m1m2 = m1m2_state[lid]
        # Marker (Opus 5-9 keputusan 3): aktif 22 px (k=1); lampau dalam bab yang
        # sama: 6 event terakhir 14 px (k=0,45), lebih lama 5 px (k=0); reset tiap bab.
        # R6: marker wajib tipe titik/wilayah + tag tampilan; lokasi wilayah
        # memakai jenis "wilayah" (bukan capital/city/battle).
        _m_tipe = ("wilayah" if ev and ev["tempat"].lower() in WILAYAH_LOKASI
                   else "titik")
        _m_jenis = (("wilayah" if _m_tipe == "wilayah" else ev["marker_jenis"])
                    if ev else None)
        _m_tag = (TAG_SINGKAT.get(ev["tempat"], ev["tempat"].upper())
                  if ev else None)
        marker = ([{"tipe": _m_tipe, "jenis": _m_jenis, "lokasi": ev["tempat"],
                    "tag": _m_tag,
                    "keadaan": "aktif", "ukuran_px": 22, "k": 1}] if ev else [])
        past = list(reversed(riwayat_bab.get(bab, [])))
        if ev:
            past = [p for p in past if p[0] != ev["id"]]
        marker_lampau = [{"ev": eid, "lokasi": tmp,
                          "tipe": ("wilayah" if tmp.lower() in WILAYAH_LOKASI else "titik"),
                          "tag": TAG_SINGKAT.get(tmp, tmp.upper()),
                          "ukuran_px": 14 if i < 6 else 5,
                          "k": 0.45 if i < 6 else 0}
                         for i, (eid, tmp) in enumerate(past)]
        if is_panel:
            riwayat_bab.setdefault(bab, []).append((e["id"], e["tempat"]))
        # Kamera peta (Opus 5-9 keputusan 4): Z1 1,049 / Z2 2,2 / Z3 3,2 (batas 3,5);
        # gerak event 1,6 dtk sine in-out mulai pada cue yang sama; lompatan jauh
        # lewat Z1,4 (2,0 dtk); drift 0,5 %/dtk; sapuan tiap batas bab (mundur ke
        # dunia, tahan >=2 dtk, lalu turun ke wilayah baru).
        sapuan = prev_bab_kam is not None and bab != prev_bab_kam
        transit = bool(is_panel and wilayah_kini is not None
                       and e["wilayah"] != wilayah_kini)
        if is_panel:
            zoom_target = 3.2 if e["marker_jenis"] in ("battle", "capital") else 2.2
        else:
            zoom_target = zoom_kini
        if lid in PETA_INGATAN_LINES:
            # K13c: peta ingatan akhir bagian — kamera mundur ke dunia (Z1).
            zoom_target = Z1
        if sapuan and is_panel:
            zoom, zoom_dari = zoom_target, Z1
        elif sapuan:
            zoom, zoom_dari = Z1, zoom_kini
        else:
            zoom, zoom_dari = zoom_target, zoom_kini
        if transit:
            gerak_durasi = 2.0
        elif zoom != zoom_dari:
            gerak_durasi = 1.6
        else:
            gerak_durasi = 0.0
        # S7: shot jeda pra-VO — kamera mulai di potong shot (t_mulai_s),
        # bukan di masuk panel (wash harus selesai dulu).
        kamera = {"zoom": zoom, "zoom_dari": zoom_dari,
                  "mulai_s": (t_start[lid] if lid in JEDA_PRA_VO
                              else (e["masuk_s_aktual"] if is_panel else t_start[lid])),
                  "gerak_durasi_s": gerak_durasi, "easing": "sine_in_out",
                  "drift_pct_per_dtk": 0.5,
                  "transit_z": 1.4 if transit else None,
                  "transit_durasi_s": 2.0 if transit else 0.0,
                  "sapuan_bab": sapuan,
                  "sapuan_tahan_dtk": 2.0 if sapuan else 0.0}
        tampil = rel_state[lid]
        # Transisi (Opus 5-9 keputusan 7): panel berpindah kiri/kanan (x 16/210
        # bergantian per panel yang tampil); cincin denyut sekali per event
        # (true hanya di shot masuk panel). Kilasan lokasi 0,6 dtk DITOLAK.
        if is_panel and e["sinkron_keputusan"] not in ("gabung", "gabung-artefak"):
            panel_x_kini = 16 if panel_masuk_ke % 2 == 0 else 210
            cincin = True
            panel_masuk_ke += 1
        else:
            cincin = False
        transisi = {"panel_x": panel_x_kini, "cincin_denyut": cincin}
        # S7: wash polity pertama (mulai di potong shot, 0,9 dtk).
        _wash = ({"mulai_s": t_start[lid], "durasi_dtk": WASH_PERTAMA[lid]}
                 if lid in WASH_PERTAMA else None)
        mt = {"event": e["id"] if e else None, "ketuk": ketuk,
              "panel": None, "ticker": ev["ticker"] if ev else None,
              "rel": {"aktif": (ev.get("pendamping_dari") or ev["id"]) if ev else None,
                      "tampil": tampil,
                      "keluarga": ev["keluarga"] if ev else "-"},
              "polity_aktif": aktif, "border_tampak": border, "k": k,
              "wash": _wash,
              "m1_m2": m1m2, "marker": marker, "marker_lampau": marker_lampau,
              "kamera": kamera, "transisi": transisi, "sfx_popup": bool(is_panel)}
        if lid in PIN_PROLOG:
            # K13a: pin keluarga prolog (nyala kumulatif + denyut).
            _nyala, _denyut = PIN_PROLOG[lid]
            mt["pin_keluarga"] = {"nyala": list(_nyala), "denyut": list(_denyut)}
        if lid in PETA_INGATAN_LINES:
            # K13c: peta ingatan — titik 5 px semua event yang sudah masuk.
            _masuk = [e2["id"] for e2 in events if pos_baris[e2["start"]] <= pos_baris[lid]]
            mt["peta_ingatan"] = {"ukuran_px": 5, "jumlah_event": len(_masuk),
                                  "event": _masuk}
        event_obj = None
        if is_panel:
            panel_mt = {"judul": e["panel_judul"], "teks": e["panel_teks"],
                        "mode": e["panel_mode"], "sumber_baris": lid,
                        "aset_ref": e["panel_id"],
                        "asal": e["asal"],
                        "kredit": (DELACROIX_KREDIT if e["asal"] == "delacroix-asli"
                                   else None),
                        "label_ai": e["label_ai"],
                        "gerak": e["gerak"], "reframe": e["reframe"],
                        "tahan_dtk": e["tahan_dtk"],
                        "fase_peta_dtk": e["fase_peta_dtk"]}
            # Panel gabung-artefak / mode kolase tidak masuk terpisah:
            # mt.panel None (runtime); event.panel tetap mencatatnya (editorial).
            mt["panel"] = (None if e["sinkron_keputusan"] == "gabung-artefak"
                           or e["mode"] == "kolase" else panel_mt)
            event_obj = {"id": e["id"], "direktori": e["dir"], "sumber_baris": lid,
                         "baris": list(e["lines"]), "ticker": e["ticker"],
                         "tanggal_presisi": e["tanggal_presisi"],
                         "tanggal_sumber": e["tanggal_sumber"],
                         "keluarga": e["keluarga"], "mode": e["mode"],
                         "polity_pihak": list(e["polity_pihak"]),
                         "offset_s": e["offset_s"], "offset_sumber": e["offset_sumber"],
                         # K2: pendamping — rel null + pendamping_dari.
                         # K3: kilas_balik / lompat_maju selalu boolean eksplisit.
                         "rel": (None if e.get("pendamping_dari") else
                                 {"tanggal": e["rel_tanggal"], "teks": e["rel_teks"],
                                  "keluarga": e["keluarga"],
                                  "kilas_balik": e["kilas_balik"],
                                  "lompat_maju": e["lompat_maju"]}),
                         "pendamping_dari": e.get("pendamping_dari"),
                         "panel": {"aset": e["panel_id"],
                                   "judul": e["panel_judul"], "teks": e["panel_teks"],
                                   "mode": e["panel_mode"],
                                   "status_teks": "kartu-fakta (Opus 5-9 keputusan 1, "
                                                  "disetujui Skipper 2026-12-09)",
                                   "sumber_baris": lid,
                                   "asal": panel_mt["asal"], "kredit": panel_mt["kredit"],
                                   "label_ai": panel_mt["label_ai"],
                                   "gerak": e["gerak"], "reframe": e["reframe"],
                                   "tampil_dtk": e["tampil_dtk"],
                                   "tahan_dtk": e["tahan_dtk"],
                                   "fase_peta_dtk": e["fase_peta_dtk"],
                                   "digabung_ke": e.get("digabung_ke"),
                                   "masuk_s": e["masuk_s"],
                                   "masuk_s_aktual": e["masuk_s_aktual"],
                                   "sinkron_keputusan": e["sinkron_keputusan"],
                                   "s7_geser_dtk": e.get("s7_geser_dtk", 0.0),
                                   "tunggu_dtk": e["tunggu_dtk"]}}
        # S7: cue subtitle shot jeda mulai sesudah jeda pra-VO.
        cues = build_cues(r["teks"], dur[lid], t_start[lid],
                          onset[lid] + JEDA_PRA_VO.get(lid, 0.0))
        for c in cues:
            if c["selesai_s"] - c["mulai_s"] > 7.0 + 0.001:
                warnings.append(f"{lid}: cue {c['selesai_s']-c['mulai_s']:.1f} dtk > 7")
            if c["selesai_s"] - c["mulai_s"] < 1.0 - 0.001:
                warnings.append(f"{lid}: cue {c['selesai_s']-c['mulai_s']:.2f} dtk < 1")
            if c["karakter_per_detik"] > 20:
                warnings.append(f"{lid}: {c['karakter_per_detik']} kar/dtk > 20")
        if len(r["teks"]) / dur[lid] > 20:
            warnings.append(f"{lid}: baris {len(r['teks'])/dur[lid]:.1f} kar/dtk > 20")
        if is_panel and e["tampil_dtk"] < 6 and e["sinkron_keputusan"] not in ("gabung", "gabung-artefak"):
            warnings.append(f"{lid} ({e['id']}): panel tampil {e['tampil_dtk']} dtk < 6")
        reframe_here = None
        for ev2 in events:
            if ev2["reframe"] and ev2["reframe"]["masuk_baris"] == lid:
                reframe_here = {"panel": ev2["panel_id"], "crop": 1.5,
                                "masuk_s": ev2["reframe"]["masuk_s"]}
        shots.append({
            "id": f"SH{idx:03d}", "baris": [lid], "bab": bab, "teks": r["teks"],
            "jenis_beat": jenis_beat, "kelas": kelas, "rute": rute,
            "klaim_narasi": r["teks"], "bukti_visual": bukti, "durasi": slot,
            "gerak": gerak, "peran_ritme": "biasa", "metode": metode,
            "pengeksekusi": pengeksekusi, "label_layar": label_layar,
            "brief": brief, "aset_ref": e["panel_id"] if is_panel else None,
            "benda_bergerak_utama": benda, "keadaan_awal_akhir": keadaan,
            "wav": f"vo-v3.3/{lid}.wav" if lid in NEW20 else f"vo-v3.2/{lid}.wav",
            "durasi_wav_dtk": dur[lid],
            "onset_s": onset[lid], "onset_metode": "silencedetect-terukur",
            "t_mulai_s": t_start[lid], "t_selesai_s": round(t_start[lid] + slot, 3),
            "jeda_pra_vo_dtk": JEDA_PRA_VO.get(lid, 0.0),
            "event": event_obj, "mt": mt,
            "subtitle": {"cues": cues},
            "reframe": reframe_here,
            "sinkron_catatan": None,
        })
        prev_focus = focus or prev_focus
        zoom_kini = zoom
        if is_panel:
            wilayah_kini = e["wilayah"]
        prev_bab_kam = bab
    # S3: pemecah subtitle yang butuh pelonggaran (seharusnya 0 — lihat S3_LONGGAR)
    # + cue yang diseimbangkan ulang (cue 1 kata; seharusnya hanya 6 shot).
    warnings.extend(f"S3 longgar lv{lv}: {t}"
                    for t, lv in S3_LONGGAR)
    warnings.extend(f"S3 seimbang ulang cue 1 kata: {t}"
                    for t in S3_SEIMBANG)
    # Peta ingatan (Opus 5-9 keputusan 3 + K13c): titik 5 px semua event yang
    # sudah masuk, dipasang per shot di loop (SH132/SH209/SH346/SH355) saat
    # kamera mundur ke dunia penuh (Z1).
    return shots, total, warnings, t_start

# ---------------------------------------------------------------- tulis
def wav_durasi(path):
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / w.getframerate()

def onset_ukur(path):
    """onset via ffmpeg silencedetect -45dB (metode yang sama dengan assets.json):
    onset = silence_end hening AWAL; 0.0 bila suara mulai di awal berkas."""
    r = subprocess.run(["ffmpeg", "-i", str(path), "-af",
                        "silencedetect=noise=-45dB:d=0.05", "-f", "null", "-"],
                       capture_output=True, text=True)
    # ffmpeg mencetak silence_start pertama SEBELUM header output, sedangkan
    # silence_end pasangannya muncul sesudahnya — jadi start/end tidak
    # bersebelahan di stderr. Kumpulkan terpisah, pasangkan menurut urutan.
    starts = re.findall(r"silence_start: ([\d.]+)", r.stderr)
    ends = re.findall(r"silence_end: ([\d.]+)", r.stderr)
    pairs = list(zip(starts, ends))
    if pairs and float(pairs[0][0]) <= 0.01:
        return float(pairs[0][1])
    return 0.0

def write_outputs(rows, events, shots, total, warnings, assets):
    """Hanya menulis shot_plan.json. project.json dan assets.json TIDAK ditulis
    (diperbarui tahap terpisah sesudah shot plan lolos lint)."""
    naskah_sha = hashlib.sha256(NASKAH.read_bytes()).hexdigest()
    project_lama = json.loads((BASE / "project.json").read_text(encoding="utf-8"))
    bicara = round(sum(assets["durasi_wav_dtk"][r["id"]] for r in rows), 3)
    catatan_baru = [
        "Naskah v3.3 (susun ulang PRA/1204/PASCA, G2 ringan lolos 2026-12-09): "
        "355 baris — 349 baris S v3.2 (S188 dihapus sebagai duplikat S079) + "
        "6 baris jembatan baru N01-N06. Urutan berubah total; VO 337 baris "
        "dipakai ulang dari vo-v3.2/, 18 baris baru dari vo-v3.3/.",
        "Event v3.3 = 132: ev_077 v3.2 (S188) "
        "HILANG; ev_051 v3.2 terpecah — S140 tetap kartu kematian (dipendekkan "
        "ke 59 kar karena tampil ~6 dtk), S141 menjadi event BARU potret hidup "
        "Maimonides (kartu baru, ticker 1200 — Opus Berat 2, dari naskah "
        "N01+S027). Event BARU Waterford S322 (ev_129). Penomoran ev_001..ev_132 "
        "diulang mengikuti urutan v3.3.",
        "Baris jembatan: N01 awal event baru (potret hidup); N03/N06 BUKAN awal "
        "event (Opus Berat 3: ev_046 mulai S207, ev_099 mulai S124). N02/N04/N05 = baris peta di "
        "bawah event berjalan (bukan event baru).",
        "Panel jangkar parallax (6, mode panel saja, maks 1/seksi): S104, S152, "
        "S159, S171, S190, S236 — gerak.jenis parallax_2L + parallax true; "
        "artefak/lukisan asli tidak pernah parallax. PERUBAHAN Opus 2026-12-09 "
        "(L14 + B2): 13 jangkar v3.3 disaring ke 6 event panel-mode; S010, S067, "
        "S083, S217, S264, S303, S342 gugur (kolase). S303 turun jadi push_in. "
        "S140 GUGUR sebagai jangkar (tampil ~6 dtk < 12), diganti S152 (Death in "
        "Fustat, jangkar II.6). S210 GUGUR (II.5 maks 1 jangkar), S217 "
        "dipertahankan (Bengal = klimaks II.5) — konflik jangkar berurutan v3.2 "
        "(S210/S217) selesai oleh susun ulang ini.",
        "Marker lampau: aktif 22 px (k=1), lampau <=6 event dalam seksi yang sama "
        "14 px (k=0,45), lebih lama 5 px (k=0); reset saat seksi berganti; "
        "mt.marker_lampau per shot; peta ingatan 5 px semua event di mt shot terakhir.",
        "Kamera peta: Z1 1,049 / Z2 2,2 / Z3 3,2, batas atas 3,5; gerak event 1,6 dtk "
        "sine in-out mulai pada cue yang sama (mt.kamera.mulai_s); lompatan jauh "
        "lewat Z1,4 selama 2,0 dtk; drift 0,5 %/dtk; sapuan tiap batas seksi (mundur "
        "ke Z1, tahan >=2 dtk, lalu turun ke wilayah baru).",
        "Tahan panel (amandemen 7c): gap >=16 dtk -> tahan 12 dtk (jangkar 16 dtk), "
        "lalu fase peta (panel.tahan_dtk / fase_peta_dtk); gap <16 dtk -> aturan "
        "lama (min 6 dtk). tampil_dtk tetap selang sampai panel berikutnya masuk.",
        "M1 menyala seluruh III.1 (Adrianopel, padanan Bab 11 v3.2) + garis "
        "S112-S139; M1 tetap sembunyi S328-S332 (1261) dan k byzantine-empire = "
        "0,45 di sana (border_tampak tidak berubah). M2 menyala di seksi stepa "
        "I.9/II.4/III.3 + III.4/III.5/III.6 bila teks menyebut Mongol — kurultai "
        "III.4 kini M2 (di v3.2 M2 mati di sana).",
        "Transisi (keputusan 7): panel berpindah kiri/kanan (x 16/210 bergantian "
        "per panel tampil, mt.transisi.panel_x); cincin denyut sekali per event "
        "(mt.transisi.cincin_denyut true hanya di shot masuk panel). Kilasan "
        "lokasi 0,6 dtk DITOLAK.",
        "Artefak: kelompok S149-151, S168-169, S228-230 digabung (satu panel "
        "per kelompok; anggota lain sinkron_keputusan gabung-artefak, tampil 0, "
        "mt.panel None); S252 dialihkan ke still AI (ILUSTRASI-GENERATE). "
        "Panel artefak tampil: 8 (dari 13 kelas ARTEFAK-DATA; angka 15 di catatan "
        "v3.2 menghitung Qutb Minar S252 sebelum dialihkan ke still AI; ev_003 "
        "S016 dialihkan ke ILUSTRASI-GENERATE pada revisi animatic 3 menit).",
        "mt.panel.asal 'artefak-data' adalah perluasan enum spesifikasi "
        "(delacroix-asli|ai-ala-delacroix|kartu-teks) untuk panel artefak.",
        "Opus 5-9 (2026-12-08, disetujui Skipper 2026-12-09 06:36): rel.teks = "
        "tanggal pendek + nama event, render tanggal+teks <=28 kar; panel.judul = "
        "label rel; panel.teks = kartu fakta <=120 kar (<=70 kar bila tahan <8 dtk), "
        "mode fakta/kutipan; sumber teks: produksi-1204/teks-panel.json.",
        "Ticker = bulan + tahun Inggris (tanpa tanggal hari).",
        "Batch Opus 2026-12-09 (review revisi Song v2 + review shot plan v3.3): "
        "event.keluarga A-G/- dari kolom Kel naskah §1 (III.4 E/D/F, III.5 E/C, "
        "ev_033->D, ev_001->G, ev_132->-); rel.warna_wilayah -> rel.keluarga "
        "(strip 4 px warna keluarga, L15); event.mode panel (10) vs kolase (122); "
        "Z1 1,049; peta ingatan SH132/SH209/SH346/SH355 (Z1); pin keluarga prolog "
        "(mt.pin_keluarga, K13a; pin F pindah S012->S011, S012 ketujuh pin berdenyut).",
        "Batch Opus 2026-12-09 (tanggal): 12 koreksi Berat 2 (ev_046 1203, ev_027 "
        "1171, ev_026 1200, ev_039 Sep 1202, ev_041-043 Jan 1203, ev_067 Apr 1204, "
        "ev_080 1204, ev_102 1205, ev_110/111 rel 1206, ev_050 ticker 1203) + "
        "ev_087 tanggal_sumber dipindah ke seksi sama (naskah:S152); warisan hanya "
        "dari baris di seksi yang sama; ev_046 pindah S207, ev_099 pindah S124 "
        "(Berat 3); event baru Waterford S322 (ev_129).",
        "Batch Opus 2026-12-09 (k/mask): k HANYA 8 polity ber-wash (Angevin, "
        "Byzantine, Ayyubid, Khwarezmid, Sena, Great Jin, Champa, Southern Song); "
        "14 polity tanpa mask tetap di polity_aktif + border_tampak, TIDAK di k; "
        "event dua pihak ev_115 Kaixi (polity_pihak great-jin + southern-song, "
        "keduanya k=1; border_tampak gabungan tetangga kedua pihak); prolog "
        "SH001-SH012 k=0,45 ke-8 polity event.",
        "Batch Opus 2026-12-09 (lainnya): tag_tanpa_vo tg_01 Kaixi (F hijau "
        "34,110,60, host SH209) + tg_02 Fransiskan (G, host SH346); offset 8 shot "
        "B7 (speed-92, diskalakan); S111 'crowned' -> 'chosen' + VO ulang "
        "(4.575 dtk, onset 0.090); subtitle pemecah klausa + jeda 2 frame antar "
        "cue; reframe DIHAPUS semua; brief SH279 (Qutb Minar c. 1220) + slot "
        "Delacroix asli ev_065 (B8).",
        "Revisi Opus 2026-12-09 (review ulang shot plan + G2 penuh naskah v3.3): "
        "Berat 2 polity_pihak lewat tabel (ev_048 Khmer+Champa, ev_073 Ghurid+"
        "Khwarezmid, ev_115 Jin+Song) -> Champa k=1 mulai SH113, Khwarezmid "
        "SH179; lint wash-yatim (rencana_cek) + direktori unik per event; Berat 3 "
        "ev_091 direktori 143 -> 42; B5 tahan 16 dtk hanya mode panel; B6 aturan "
        "<=70 kar hanya mode panel + judul kolase <=28 kar; ev_050 rel 1203, "
        "ev_110/111 ticker 1206, ev_039 tanggal_sumber 8 Sep 1202; VO ulang "
        "S138 (half-brother), S140 (+Moses Maimonides), S189 (Temujin), N04 "
        "(Chateau Gaillard) speed 92.",
        "Aturan pemakaian field per mode event (ringan #11, engine 2): event "
        "mode PANEL memakai panel.gerak, panel.tahan_dtk, panel.fase_peta_dtk, "
        "panel.masuk_s(_aktual), parallax/reframe, panel.teks (kartu fakta, "
        "<=70 kar bila tahan <8 dtk). Event mode KOLASE hanya memakai rel.*, "
        "panel.judul (kartu kiri atas, <=28 kar, Alegreya 30, 380 px, <=2 "
        "baris), ticker, tempat/marker, polity_pihak dan mt peta; "
        "panel.teks/gerak/tahan_dtk/masuk_s/tampil_dtk pada kolase = sisa skema "
        "panel dan DIABAIKAN engine (K1b/K5/K7).",
        "Teks rel baris pin prolog ('1198-1210 PROLOG' di rel R3; label "
        "'1198 SONG CHINA' di pin) dicatat apa adanya (Opus ringan #9, putusan "
        "B4); bila ingin lebih jujur, kosongkan tanggal di baris pin.",
        "Wash prolog (Opus B1) DIPUTUSKAN Skipper 2026-12-09: prolog POLOS, "
        "k={} di SH001-SH012 (default builder MC_PROLOG_WASH=none); "
        "MC_PROLOG_WASH=wash = varian k 0,45 (pembanding saja).",
        "Revisi animatic 3 menit 2026-12-09 (Opus; vonis 5 ambiguitas + "
        "keputusan Skipper 20:31/20:32/20:49): B3-b tanggal_sumber wajib "
        "direktori#/lf: (ev_024 Mirebeau 1203->1202 direktori#15; ev_017 #4, "
        "ev_047 #18, ev_056/057 #26, ev_066 #31, ev_091-093 #42, ev_109 #51, "
        "ev_039 presisi hari #16; ev_067 presisi bulan, ev_110/111 tahun, "
        "ev_129 bulan, ev_007 rentang 1198–1199); pointer prolog ev_001 tanpa "
        "tanggal (ticker null, rel ''); K2 pendamping ev_005/006/008/009/010 -> "
        "ev_004, ev_013 -> ev_012 (rel null, ticker induk, rel.tampil "
        "melewati pendamping; S8 rel.tampil dikosongkan saat PROLOG -> I.1); "
        "K3 kilas_balik/lompat_maju per seksi + rentang_bab (plan.rentang_bab); "
        "R6 marker tipe titik/wilayah + tag (Champagne, the steppe, the Onon "
        "River, Kerait, Naiman = wilayah; pin Champagne tetap di Écry); S7 "
        "jeda pra-VO 1,2 dtk di SH026 (target_durasi +1,2) + mt.wash 0,9 dtk "
        "di 7 shot wash-pertama, panel digeser maks +0,4 dtk; S9 ev_003 "
        "ILUSTRASI-GENERATE (Paus dari belakang, bukan bulla); K4 baris "
        "lembar fakta K7 (Raymond VI menguasai Toulouse 1198–1210) + manifest "
        "label 'Kingdom of Jerusalem'.",
    ]
    # Tag visual tanpa VO (Opus review v3.3 B4): larik tingkat atas.
    # masuk_s = t_mulai_s + onset_s + 1,0 host shot; tanpa subtitle, tanpa
    # gerak kamera; host shot keduanya peta ingatan dunia (K13c).
    _sh = {s["id"]: s for s in shots}

    def _masuk_tg(sh_id):
        s = _sh[sh_id]
        return round(s["t_mulai_s"] + s["onset_s"] + 1.0, 3)

    tag_tanpa_vo = [
        {"id": "tg_01", "direktori": 27, "keluarga": "F", "warna": [34, 110, 60],
         "host_shot": "SH209", "host_baris": "N05", "masuk_s": _masuk_tg("SH209"),
         "rel": {"tanggal": "1204", "teks": "Song resolves on war"},
         "tag_peta": {"polity": "southern-song", "teks": "SONG · 1204",
                      "durasi_dtk": 3.0},
         "ticker": None, "panel": None, "sfx_popup": False,
         "subtitle": None, "gerak_kamera": None,
         "sumber_tanggal": "direktori-event.md #27 (Jiatai 4)"},
        {"id": "tg_02", "direktori": 106, "keluarga": "G", "warna": [84, 104, 118],
         "host_shot": "SH346", "host_baris": "S341", "masuk_s": _masuk_tg("SH346"),
         "rel": {"tanggal": "1209", "teks": "Franciscan Order"},
         "tag_peta": {"lokasi": "Assisi", "teks": "ASSISI · 1209", "durasi_dtk": 3.0},
         "ticker": None, "panel": None, "sfx_popup": False,
         "subtitle": None, "gerak_kamera": None,
         "sumber_tanggal": "direktori-event.md #106 (pakai 1209)"},
    ]
    plan = {
        "proyek": "The World When Constantinople Fell (1198–1210)",
        "format": "map-timeline", "versi_skema": 2, "versi_rencana": "v3.3",
        "naskah": {"berkas": "produksi-1204/naskah/naskah-1204-v3.3-susun-ulang.md",
                   "sha256": naskah_sha,
                   "baris": [r["id"] for r in rows]},
        "perangkat": [], "target_durasi": total,
        "durasi_bicara_dtk": bicara, "faktor_jeda": GAP, "fps": 30,
        "rentang_bab": RENTANG_BAB,
        "shots": shots,
        "tag_tanpa_vo": tag_tanpa_vo,
        "skema_catatan": project_lama["skema_catatan"] + catatan_baru,
    }
    (BASE / "shot_plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2),
                                         encoding="utf-8")
    return plan

# ---------------------------------------------------------------- verifikasi
def verify(rows, events, shots, total, warnings, assets):
    out = []
    # 1. durasi WAV vs merged assets (355: 337 lama dari vo-v3.2/, 18 baru vo-v3.3/)
    bad = []
    for r in rows:
        folder = VO33_DIR if r["id"] in NEW20 else VO_DIR
        d = wav_durasi(folder / f"{r['id']}.wav")
        if abs(d - assets["durasi_wav_dtk"][r["id"]]) > 0.05:
            bad.append((r["id"], d, assets["durasi_wav_dtk"][r["id"]]))
    out.append(f"durasi WAV vs assets: {355 - len(bad)}/355 cocok (±0.05 dtk)"
               + (f" — TIDAK COCOK: {bad[:5]}" if bad else ""))
    # 2. onset: ukur ulang SEMUA 18 WAV baru + spot-check 8 lama
    diffs = []
    for lid in sorted(NEW20):
        m = onset_ukur(VO33_DIR / f"{lid}.wav")
        diffs.append((lid, m, assets["onset_s"][lid], round(abs(m - assets["onset_s"][lid]), 3)))
    for lid in ["S001", "S050", "S100", "S200", "S250", "S300", "S345", "S150"]:
        m = onset_ukur(VO_DIR / f"{lid}.wav")
        diffs.append((lid, m, assets["onset_s"][lid], round(abs(m - assets["onset_s"][lid]), 3)))
    worst = max(d[3] for d in diffs)
    out.append(f"onset 18 baru + spot-check 8 lama: selisih maks {worst} dtk "
               + ("OK" if worst <= 0.05 else f"PERIKSA: {[d for d in diffs if d[3] > 0.05]}"))
    # 3. lint
    r = subprocess.run([sys.executable, str(LINT), "lint", str(BASE / "shot_plan.json")],
                       capture_output=True, text=True)
    lint_out = (r.stdout + r.stderr).strip()
    out.append(f"lint exit={r.returncode}:\n{lint_out[-1500:]}")
    # 4. string terlarang
    txt = (BASE / "shot_plan.json").read_text(encoding="utf-8")
    banned = [s for s in ("full-screen", "fullscreen", "thumbnail",
                          "timeline kiri", "PETA-SATELIT", "peta-satelit")
              if s.lower() in txt.lower()]
    out.append(f"string terlarang: {banned if banned else 'tidak ada'}")
    # 5. aturan gerak panel (Opus 5-9 keputusan 1 + B1 review v3.3):
    # variasi berlaku antar dua panel TAMPIL (mode panel, bukan gabung-artefak)
    # yang dipisah <16 dtk fase peta dan tanpa batas seksi.
    jenis_seq = [e["gerak"]["jenis"] for e in events]
    sama = [(events[i]["id"], events[i + 1]["id"])
            for i in range(len(jenis_seq) - 1) if jenis_seq[i] == jenis_seq[i + 1]]
    push = sum(1 for j in jenis_seq if j == "push_in")
    out.append(f"gerak panel: {len(jenis_seq)} event, push_in {push} "
               f"({100*push/len(jenis_seq):.0f}%, maks 40%), berurutan sama: {sama if sama else 'tidak ada'}")
    tampil = [e for e in events if e["mode"] == "panel"
              and e["sinkron_keputusan"] != "gabung-artefak"]
    langgar_b1 = []
    for e1, e2 in zip(tampil, tampil[1:]):
        gap = e2["masuk_s_aktual"] - (e1["masuk_s_aktual"] + e1["tahan_dtk"])
        if (e2["gerak"]["jenis"] == e1["gerak"]["jenis"] and gap < 16
                and e1["bab"] == e2["bab"]):
            langgar_b1.append((e1["id"], e2["id"], round(gap, 1)))
    out.append(f"B1 variasi panel tampil: {len(tampil)} panel, "
               f"pelanggaran {langgar_b1 if langgar_b1 else 'tidak ada'}")
    # 5b. k hanya polity ber-wash + prolog (aturan Opus Song, cek cek_polity_mask).
    _wash = {slug for slug, d in json.loads(INDEKS.read_text(encoding="utf-8"))["polities"].items()
             if isinstance(d, dict) and d.get("event")}
    k_bad = sorted({k for s in shots for k in s["mt"]["k"] if k not in _wash})
    out.append(f"k hanya wash: {len(k_bad)} pelanggaran"
               + (f" — {k_bad}" if k_bad else " (0, LOLOS)"))
    prolog_k = [len(s["mt"]["k"]) for s in shots[:12]]
    if PROLOG_WASH == "wash":
        out.append(f"prolog [MC_PROLOG_WASH=wash] k=0,45 ke-8 wash: {sum(1 for n in prolog_k if n == 8)}/12 shot; "
                   f"k prolog semua 0,45: {all(v == 0.45 for s in shots[:12] for v in s['mt']['k'].values())}")
    else:
        out.append(f"prolog [MC_PROLOG_WASH=none, Opus B1] k kosong: {sum(1 for n in prolog_k if n == 0)}/12 shot")
        if any(prolog_k):
            out.append("GAGAL prolog k tidak kosong pada MC_PROLOG_WASH=none")
    # Opus Berat 2: wash yatim — setiap slug ber-wash wajib k=1 di >=1 shot.
    k1 = {slug for s_ in shots for slug, v in s_["mt"]["k"].items() if v == 1}
    yatim = sorted(_wash - k1)
    out.append(f"wash yatim (slug ber-wash tanpa k=1 di shot mana pun): {len(yatim)}"
               + (f" — GAGAL wash yatim: {yatim}" if yatim else " (0, LOLOS)"))
    pertama = {}
    for s_ in shots:
        for slug, v in s_["mt"]["k"].items():
            if v == 1 and slug not in pertama:
                pertama[slug] = s_["id"]
    out.append(f"shot pertama k=1 per wash: {dict(sorted(pertama.items(), key=lambda kv: kv[1]))}")
    # Opus Berat 3: direktori unik per event. Satu butir direktori boleh
    # dipegang beberapa event HANYA bila event itu berurutan (satu butir
    # direktori dipecah jadi beberapa beat, mis. #143 Ecry di ev_004-ev_010);
    # nomor yang sama di event TIDAK berurutan = pelacak/peta-keluarga
    # menghitung butir itu dua kali (ev_091 memegang 143 = GAGAL).
    dirs = {}
    for i_e, e in enumerate(events):
        if e["dir"] is not None:
            dirs.setdefault(e["dir"], []).append(i_e)
    ganda = {d: [events[i]["id"] for i in v] for d, v in dirs.items()
             if v != list(range(v[0], v[0] + len(v)))}
    beat = {d: [events[i]["id"] for i in v] for d, v in dirs.items()
            if len(v) > 1 and d not in ganda}
    out.append(f"direktori unik per event: {len(dirs)} nomor; dipecah beat berurutan (diizinkan) {len(beat)}; "
               f"ganda TIDAK berurutan {len(ganda)}"
               + (f" — GAGAL direktori ganda: {ganda}" if ganda else " (0, LOLOS)"))
    # Opus B6: judul kolase <=28 kar (kartu kiri atas, Alegreya 30, 380 px, <=2 baris).
    jk = [e["id"] for e in events if e["mode"] == "kolase" and len(e["panel_judul"]) > 28]
    n_kol = sum(1 for e in events if e["mode"] == "kolase")
    out.append(f"judul kolase <=28 kar: {n_kol-len(jk)}/{n_kol}"
               + (f" — GAGAL judul kolase: {jk}" if jk else ""))
    out.append(f"mode panel/kolase: {sum(1 for e in events if e['mode']=='panel')}/"
               f"{sum(1 for e in events if e['mode']=='kolase')} "
               f"(total {len(events)}); keluarga: "
               f"{sorted({e['keluarga'] for e in events})}; "
               f"peta ingatan: {sum(1 for s in shots if 'peta_ingatan' in s['mt'])} shot; "
               f"pin prolog: {sum(1 for s in shots if 'pin_keluarga' in s['mt'])} shot")
    _plan_tulis = json.loads((BASE / "shot_plan.json").read_text(encoding="utf-8"))
    out.append(f"tag_tanpa_vo: {len(_plan_tulis.get('tag_tanpa_vo', []))} "
               f"({[t['id'] for t in _plan_tulis.get('tag_tanpa_vo', [])]})")
    # 6. cakupan + angka
    covered = {b for s in shots for b in s["baris"]}
    out.append(f"cakupan baris: {len(covered)}/355; shots: {len(shots)}; "
               f"event/panel: {len(events)}; total durasi: {total} dtk "
               f"({total/60:.1f} mnt); panel tampil <6 dtk: "
               f"{sum(1 for e in events if e['tampil_dtk'] < 6)}; "
               f"reframe >24 dtk: {sum(1 for e in events if e['reframe'])}; "
               f"ARTEFAK-DATA (kelas): {sum(1 for e in events if e['kelas']=='ARTEFAK-DATA')}; "
               f"artefak tampil (pasca-merge Opus 9): "
               f"{sum(1 for e in events if e['kelas']=='ARTEFAK-DATA' and e['sinkron_keputusan']!='gabung-artefak')}")
    # 7. Opus 5-9 (disetujui Skipper 2026-12-09)
    def _w(t):
        return re.sub(r"[^a-z0-9\u00e0-\u00ff]+", " ", t.lower()).split()
    def _ng(words, n=6):
        return {" ".join(words[i:i+n]) for i in range(len(words)-n+1)}
    rows_by_id = {r["id"]: r for r in rows}
    order = [r["id"] for r in rows]
    rel_lebih = [e["id"] for e in events
                 if len(f"{e['rel_tanggal']} {e['rel_teks']}") > 28]
    out.append(f"rel tanggal+teks <=28 kar: {len(events)-len(rel_lebih)}/{len(events)}"
               + (f" — LEBIH: {rel_lebih}" if rel_lebih else ""))
    teks_lebih = [e["id"] for e in events if len(e["panel_teks"]) > 120]
    # B6 (Opus): aturan <=70 kar HANYA mode panel (kolase: lembar fakta tidak tampil, K1b).
    teks70 = [e["id"] for e in events
              if e["mode"] == "panel" and e["tahan_dtk"] < 8 and len(e["panel_teks"]) > 70]
    n_p8 = sum(1 for e in events if e["mode"] == "panel" and e["tahan_dtk"] < 8)
    out.append(f"panel.teks <=120 kar: {len(events)-len(teks_lebih)}/{len(events)}"
               + (f" — LEBIH: {teks_lebih}" if teks_lebih else ""))
    out.append(f"panel.teks <=70 kar (mode panel, tahan <8 dtk, {n_p8} panel): "
               f"{n_p8-len(teks70)}/{n_p8}"
               + (f" — GAGAL LEBIH: {teks70}" if teks70 else ""))
    out.append(f"panel.mode kutipan: {sum(1 for e in events if e['panel_mode']=='kutipan')} "
               f"({[e['id'] for e in events if e['panel_mode']=='kutipan']})")
    # 6-gram kartu fakta vs baris narasi di jendela panel (kutipan dikecualikan)
    pelanggaran6 = []
    for j, e in enumerate(events):
        if e["panel_mode"] != "fakta":
            continue
        tg = _ng(_w(e["panel_teks"]))
        nxt = events[j+1]["start"] if j+1 < len(events) else None
        win = order[order.index(e["start"]):order.index(nxt) if nxt else len(order)]
        for lid in win:
            ov = tg & _ng(_w(rows_by_id[lid]["teks"]))
            if ov:
                pelanggaran6.append((e["id"], lid, sorted(ov)[:1]))
    out.append(f"6-gram kartu vs narasi jendela: {len(pelanggaran6)} pelanggaran"
               + (f" — {pelanggaran6[:5]}" if pelanggaran6 else ""))
    jangkar = [e for e in events if e["start"] in ANCHOR_STARTS and e["mode"] == "panel"]
    out.append(f"jangkar parallax: {sum(1 for e in jangkar if e['gerak'].get('parallax') and e['gerak']['jenis']=='parallax_2L')}/6 "
               f"({[e['id'] for e in jangkar if not (e['gerak'].get('parallax') and e['gerak']['jenis']=='parallax_2L')] or 'semua OK'})")
    out.append(f"jangkar AI + tampil>=12: "
               f"{sum(1 for e in jangkar if e['kelas']=='ILUSTRASI-GENERATE' and e['tampil_dtk']>=12)}/6")
    # B3-b: ticker None = pointer prolog tanpa tanggal (bukan GAGAL);
    # rentang "1198–1199" (ev_007) diterima.
    tik_re = re.compile(r"^(January|February|March|April|May|June|July|August|September|October|November|December|Spring|Summer|Autumn|Winter) \d{4}$|^\d{4}$|^\d{4}–\d{4}$")
    tik_bad = [e["id"] for e in events if e["ticker"] is not None and not tik_re.match(e["ticker"])]
    out.append(f"ticker bulan+tahun: {len(events)-len(tik_bad)}/{len(events)}"
               + (f" — SALAH: {tik_bad}" if tik_bad else ""))
    zoom_bad = [s["id"] for s in shots if s["mt"].get("kamera", {}).get("zoom", 0) > 3.5]
    sapuan = sum(1 for s in shots if s["mt"].get("kamera", {}).get("sapuan_bab"))
    out.append(f"kamera zoom <=3,5: {355-len(zoom_bad)}/355; sapuan seksi: {sapuan} shot"
               + (f" — ZOOM LEBIH: {zoom_bad}" if zoom_bad else ""))
    m1_iii1 = [s for s in shots if s["bab"] == "III.1"]
    out.append(f"M1 III.1 (Adrianopel): {sum(1 for s in m1_iii1 if s['mt']['m1_m2']=='M1')}/{len(m1_iii1)} shot")
    m2_kur = [s for s in shots if s["bab"] == "III.4" and s["baris"][0] in
              ("S236", "S237", "S238", "S239", "S240", "S241")]
    out.append(f"M2 kurultai III.4 (S236-S241): {sum(1 for s in m2_kur if s['mt']['m1_m2']=='M2')}/{len(m2_kur)} shot")
    k045 = [s for s in shots if s["baris"][0] in K045_LINES]
    out.append(f"S328-S332: m1_m2 sembunyi {sum(1 for s in k045 if s['mt']['m1_m2']=='sembunyi')}/5, "
               f"k Byzantine 0,45 {sum(1 for s in k045 if s['mt']['k'].get('byzantine-empire')==0.45)}/5")
    hold16 = [e for e in events if e["tampil_dtk"] >= 16]
    out.append(f"amandemen 7c: gap>=16 dtk {len(hold16)} panel; tahan 12 dtk "
               f"{sum(1 for e in hold16 if e['tahan_dtk']==12.0)}, jangkar 16 dtk "
               f"{sum(1 for e in hold16 if e['tahan_dtk']==16.0)}, fase peta>0 "
               f"{sum(1 for e in hold16 if e['fase_peta_dtk']>0)}")
    cincin = sum(1 for s in shots if s["mt"].get("transisi", {}).get("cincin_denyut"))
    panel_x = {s["mt"].get("transisi", {}).get("panel_x") for s in shots}
    out.append(f"transisi (keputusan 7): cincin denyut {cincin} (panel tampil "
               f"{sum(1 for e in events if e['sinkron_keputusan']!='gabung-artefak')}); "
               f"panel_x {sorted(x for x in panel_x if x is not None)}")
    out.append(f"peringatan sinkron/subtitle/panel: {len(warnings)}")
    for w in warnings[:40]:
        out.append(f"  - {w}")
    return "\n".join(out)

# ---------------------------------------------------------------- main
def main():
    dry = "--dry-run" in sys.argv
    rows = parse_script(NASKAH)
    assets32 = json.loads(ASSETS.read_text(encoding="utf-8"))
    indeks = json.loads(INDEKS.read_text(encoding="utf-8"))
    polities = set(indeks["polities"].keys())
    neighbors = {slug: data.get("neighbors", [])
                 for slug, data in indeks["polities"].items()}
    # Polity ber-wash (aturan Opus Song; sumber sama dengan cek_polity_mask):
    # field "event" di garis-v4/indeks.json. k HANYA memuat himpunan ini.
    wash = {slug for slug, data in indeks["polities"].items()
            if isinstance(data, dict) and data.get("event")}
    print(f"polity ber-wash: {sorted(wash)}")
    if wash != set(POLITY_EVENT_8):
        print(f"PERINGATAN: wash indeks != POLITY_EVENT_8 {sorted(POLITY_EVENT_8)}")
    ev32 = load_events32()
    print(f"event v3.2 dimuat: {len(ev32)}")
    events = build_events(rows, ev32)
    # validasi slug polity
    unknown = sorted({e["polity"] for e in events if e["polity"] and e["polity"] not in polities})
    print(f"polity event tidak dikenal: {unknown if unknown else 'tidak ada'}")
    if dry:
        print(f"{'ev':6} {'mulai':6} {'seksi':7} {'kelas':18} {'W':3} "
              f"{'polity':24} {'tempat':22} {'ticker':22} sumber")
        for e in events:
            print(f"{e['id']:6} {e['start']:6} {e['bab']:7} "
                  f"{e['kelas']:18} {e['wilayah']:3} {str(e['polity']):24} "
                  f"{e['tempat']:22} {str(e['ticker']):22} {e['tanggal_sumber']} / {e['sumber_place']}")
        print(f"\njangkar (mode panel): {[e['id'] for e in events if e['start'] in ANCHOR_STARTS and e['mode']=='panel']}")
        print(f"event baru LIFE: {[e['id'] for e in events if e['old_id']=='LIFE']}")
        return
    # Durasi + onset (merged): 337 baris PAKAI ULANG assets.json v3.2 (onset
    # TIDAK diukur ulang); 18 baris baru diukur dari vo-v3.3/ (durasi header
    # + onset silencedetect -45dB d=0.05, metode sama seperti langkah 1).
    assets = {"durasi_wav_dtk": dict(assets32["durasi_wav_dtk"]),
              "onset_s": dict(assets32["onset_s"])}
    for lid in sorted(NEW20):
        d = wav_durasi(VO33_DIR / f"{lid}.wav")
        o = onset_ukur(VO33_DIR / f"{lid}.wav")
        assets["durasi_wav_dtk"][lid] = d
        assets["onset_s"][lid] = o
        print(f"baru {lid}: durasi {d} dtk, onset {o} dtk")
    # verifikasi durasi 337 WAV lama (header saja, tanpa ukur onset ulang)
    bad = []
    for r in rows:
        if r["id"] in NEW20:
            continue
        d = wav_durasi(VO_DIR / f"{r['id']}.wav")
        if abs(d - assets["durasi_wav_dtk"][r["id"]]) > 0.05:
            bad.append(r["id"])
    print(f"durasi {355-len(NEW20)} WAV lama vs assets.json: {355-len(NEW20)-len(bad)}/{355-len(NEW20)} cocok"
          + (f" — BEDA: {bad}" if bad else ""))
    shots, total, warnings, t_start = build_shots(rows, events, assets, neighbors, wash)
    write_outputs(rows, events, shots, total, warnings, assets)
    laporan = verify(rows, events, shots, total, warnings, assets)
    print(laporan)
    if "GAGAL" in laporan:
        print("\nBUILDER: ADA LINT GAGAL (lihat baris GAGAL di atas) — exit 1")
        sys.exit(1)

if __name__ == "__main__":
    main()
