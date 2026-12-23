#!/usr/bin/env python3
"""Build shot_plan.json v3.2 (engine langkah 1) + verifikasi.

Sumber kebenaran: naskah v3.2 (350 baris, G2 lolos), vo-v3.2/ (350 WAV),
assets.json (onset_s + durasi_wav_dtk, terukur ffmpeg silencedetect -45dB),
direktori-event.md (198 event), peta/garis-v4/indeks.json (134 polity + tetangga),
format/v6.4.json (keputusan Opus 1-4), teks-panel.json (teks layar Opus 5-9).

Aturan yang diterapkan (bukan keputusan baru):
- Opus keputusan 1: Ken Burns pelan semua panel, arah bervariasi, dua panel
  berurutan tidak boleh sama gerak.jenis; panel >24 dtk potong crop detail 1.5x;
  panel jangkar parallax (Opus 5-9 keputusan 2: 14 panel, 1 per bab).
- Opus keputusan 2: rel langkah per event (44px/400ms), tanpa thumbnail,
  strip warna wilayah 4px, event masa depan disembunyikan (rel mulai 1 baris).
- Opus keputusan 3: teks rel/panel milik story-and-shots, ditulis di shot_plan.json;
  sumber_baris wajib.
- Opus keputusan 4: sinkron jangkar per baris dari onset_s terukur + offset_s
  opsional (estimasi proporsional posisi kata kunci); kata_ts TIDAK wajib;
  panel masuk onset+offset-0.20 dtk; tahan min 6 dtk; subtitle maks 42 kar/baris,
  2 baris/cue, <=20 kar/dtk, cue 1.0-7 dtk.
- Opus 5-9 keputusan 1 (disetujui Skipper 2026-12-09): rel.teks = tanggal pendek
  + nama event (render <=28 kar); panel.judul = label rel; panel.teks = kartu
  fakta dari teks-panel.json (<=120 kar; <=70 kar bila tampil <8 dtk);
  ticker = bulan + tahun (tanpa tanggal hari); mode fakta/kutipan.
- Opus 5-9 keputusan 3: marker lampau 22/14/5 px, ambang 6 event, reset tiap bab.
- Opus 5-9 keputusan 4: kamera Z1 1,0 / Z2 2,2 / Z3 3,2 (batas 3,5), gerak 1,6 dtk
  sine in-out, lompatan jauh lewat Z1,4 (2,0 dtk), drift 0,5 %/dtk, sapuan tiap bab.
- Amandemen 7c: gap >=16 dtk -> panel ditahan 12 dtk (jangkar 16 dtk), lalu fase peta.
- Opus 5-9 keputusan 8: M1 menyala seluruh Bab 11; M1 sembunyi S328-S332 (1261),
  Bizantium k=0,45 di sana.
- Opus 5-9 keputusan 9: kelompok artefak digabung (satu panel per kelompok);
  SH252 dialihkan ke still AI.
- Builder ini TIDAK menulis project.json maupun assets.json (keduanya terkunci /
  milik tahap lain); project.json hanya dibaca untuk skema_catatan.
"""
import json, re, sys, wave, hashlib, subprocess, os
from pathlib import Path

BASE = Path.home() / "workspace" / "produksi-1204"
NASKAH = BASE / "naskah" / "naskah-1204-v3.2-perdalaman.md"
DIREKTORI = BASE / "direktori-event.md"
ASSETS = BASE / "assets.json"
INDEKS = BASE / "peta" / "garis-v4" / "indeks.json"
FORMAT = BASE / "format" / "v6.4.json"
VO_DIR = BASE / "vo-v3.2"
LINT = Path.home() / "workspace" / "custom-skills" / "story-and-shots" / "scripts" / "rencana_cek.py"
TEKS_PANEL = BASE / "teks-panel.json"
GAP = 1.12  # jeda antar-baris 12% (patokan durasi v3.2: 38,6 mnt)
# Opus 5-9 keputusan 2: 14 panel jangkar (1 per bab yang punya panel), by baris awal.
ANCHOR_STARTS = {"S010", "S067", "S083", "S104", "S140", "S159", "S171",
                 "S190", "S210", "S217", "S236", "S264", "S303", "S342"}
# Opus 5-9 keputusan 9: kelompok artefak yang digabung (satu panel per kelompok).
ARTEFAK_MERGE = (("S149", "S150", "S151"), ("S168", "S169"), ("S228", "S229", "S230"))
# Opus 5-9 keputusan 8: M1 tetap sembunyi di S328-S332 (1261), Bizantium k=0,45.
K045_LINES = {"S328", "S329", "S330", "S331", "S332"}

# ---------------------------------------------------------------- konstanta
WILAYAH = {
    "W1": {"wilayah": "Angevin",   "rgb": [46, 92, 168],  "polity": "angevin-empire"},
    "W2": {"wilayah": "Byzantine", "rgb": [122, 52, 132], "polity": "byzantine-empire"},
    "W3": {"wilayah": "Ayyubid",   "rgb": [214, 152, 32], "polity": "ayyubid-sultanate"},
    "W4": {"wilayah": "Khwarezmid","rgb": [22, 128, 118], "polity": "khwarezmid-empire"},
    "W5": {"wilayah": "Sena",      "rgb": [204, 62, 108], "polity": "sena-dynasty"},
    "W6": {"wilayah": "Great Jin", "rgb": [206, 72, 38],  "polity": "great-jin"},
    "W7": {"wilayah": "Champa",    "rgb": [226, 186, 24], "polity": "champa"},
}
# polity -> wilayah (di luar 7 polity utama: menurut teater geografis)
POLITY_REGION = {
    "angevin-empire": "W1", "byzantine-empire": "W2", "ayyubid-sultanate": "W3",
    "khwarezmid-empire": "W4", "sena-dynasty": "W5", "great-jin": "W6", "champa": "W7",
    "republic-of-venice": "W1", "papal-states": "W1", "kingdom-of-france": "W1",
    "county-of-champagne": "W1", "county-of-flanders": "W1", "county-of-blois": "W1",
    "county-of-toulouse": "W1", "holy-roman-empire": "W1", "kingdom-of-alba": "W1",
    "kingdom-of-castile": "W1", "crown-of-aragon": "W1", "almohad-caliphate": "W1",
    "republic-of-pisa": "W1", "republic-of-genoa": "W1",
    "kingdom-of-hungary": "W2", "second-bulgarian-empire": "W2",
    "kingdom-of-georgia": "W2", "sultanate-of-rum": "W2",
    "armenian-kingdom-of-cilicia": "W2", "kingdom-of-cyprus": "W2", "shirvan": "W2",
    "kingdom-of-jerusalem": "W3", "county-of-tripoli": "W3",
    "principality-of-antioch": "W3", "zengid-dynasty": "W3", "uyunid-emirate": "W3",
    "ghurid-dynasty": "W4", "ghaznavid-empire": "W4", "abbasid-caliphate": "W4",
    "kara-khitans": "W4", "kimek-kipchak-confederation": "W4",
    "southern-song": "W6", "western-xia": "W6", "kingdom-of-dali": "W6", "goryeo": "W6",
    "khmer-empire": "W7", "pagan-kingdom": "W7", "srivijaya": "W7",
    "kingdom-of-polonnaruwa": "W5", "chola-empire": "W5", "hoysala-kingdom": "W5",
    "chandela-kingdom": "W5", "chaulukya-dynasty": "W5", "kakatiya-dynasty": "W5",
    "yadava-dynasty": "W5", "paramara-dynasty": "W5", "kashmir": "W5",
    "eastern-ganga-kingdom": "W5", "lohara-dynasty": "W5",
}
# (kata kunci, slug polity atau None, nama tempat EN, jenis marker)
# TIER 1 = tempat spesifik (diperiksa dulu); TIER 2 = polity/orang/negara
# (fallback bila tidak ada tempat spesifik). Urutan dalam tier = prioritas.
PLACE_T1 = [
    (("konstantinopel", "constantinople"), "byzantine-empire", "Constantinople", "capital"),
    (("trebizond",), "byzantine-empire", "Trebizond", "capital"),
    (("nicaea",), "byzantine-empire", "Nicaea", "capital"),
    (("arta", "epirus"), "byzantine-empire", "Arta", "capital"),
    (("thessalonica",), "byzantine-empire", "Thessalonica", "city"),
    (("adrianopel", "adrianople"), "byzantine-empire", "Adrianople", "battle"),
    (("sinope", "amisos", "heraclea", "heraklea"), "byzantine-empire", "Sinope", "city"),
    (("tarnovo",), "second-bulgarian-empire", "Tarnovo", "capital"),
    (("venesia", "venice"), "republic-of-venice", "Venice", "capital"),
    (("zara",), "kingdom-of-hungary", "Zara", "city"),
    (("écry",), "county-of-champagne", "Écry-sur-Aisne", "city"),
    (("champagne",), "county-of-champagne", "Champagne", "city"),
    (("roma", "rome"), "papal-states", "Rome", "capital"),
    (("paris",), "kingdom-of-france", "Paris", "capital"),
    (("fustat",), "ayyubid-sultanate", "Fustat", "capital"),
    (("alexandria",), "ayyubid-sultanate", "Alexandria", "city"),
    (("acre", "akko"), "kingdom-of-jerusalem", "Acre", "city"),
    (("tiberias",), "kingdom-of-jerusalem", "Tiberias", "city"),
    (("tyre", "sidon", "nablus"), "kingdom-of-jerusalem", "Tyre", "city"),
    (("jerusalem",), "kingdom-of-jerusalem", "Jerusalem", "capital"),
    (("le goulet",), "angevin-empire", "Le Goulet", "city"),
    (("château gaillard",), "angevin-empire", "Château Gaillard", "battle"),
    (("rouen",), "angevin-empire", "Rouen", "capital"),
    (("normandia", "normandy"), "angevin-empire", "Normandy", "city"),
    (("mirebeau",), "angevin-empire", "Mirebeau", "battle"),
    (("châlus", "chalus"), "angevin-empire", "Châlus", "city"),
    (("westminster", "london"), "angevin-empire", "London", "capital"),
    (("flanders",), "county-of-flanders", "Flanders", "city"),
    (("blois",), "county-of-blois", "Blois", "city"),
    (("saint-gilles", "saint gilles"), "county-of-toulouse", "Saint-Gilles", "city"),
    (("béziers", "beziers", "languedoc"), "county-of-toulouse", "Béziers", "battle"),
    (("toulouse",), "county-of-toulouse", "Toulouse", "city"),
    (("norham",), "angevin-empire", "Norham", "city"),
    (("scotland", "alba"), "kingdom-of-alba", "Scotland", "city"),
    (("bamberg",), "holy-roman-empire", "Bamberg", "city"),
    (("bugia",), "almohad-caliphate", "Bugia", "city"),
    (("córdoba", "cordoba"), "almohad-caliphate", "Córdoba", "city"),
    (("fez",), "almohad-caliphate", "Fez", "city"),
    (("pisa",), "republic-of-pisa", "Pisa", "city"),
    (("georgia",), "kingdom-of-georgia", "Tbilisi", "capital"),
    (("baghdad",), "abbasid-caliphate", "Baghdad", "capital"),
    (("khmer", "angkor"), "khmer-empire", "Angkor", "capital"),
    (("champa",), "champa", "Champa", "city"),
    (("nadia", "bengal"), "sena-dynasty", "Nadia", "city"),
    (("lakhnauti",), "sena-dynasty", "Lakhnauti", "capital"),
    (("herat", "khurasan"), "ghurid-dynasty", "Herat", "city"),
    (("andkhud",), "ghurid-dynasty", "Andkhud", "battle"),
    (("damyak", "indus"), "ghurid-dynasty", "Damyak", "city"),
    (("lahore",), "ghurid-dynasty", "Lahore", "capital"),
    (("qutb", "delhi"), "ghurid-dynasty", "Delhi", "capital"),
    (("kaixi", "tiga kekaisaran"), "great-jin", "Kaifeng", "capital"),
    (("zhongxingfu",), "western-xia", "Zhongxingfu", "capital"),
    (("xia",), "western-xia", "Zhongxingfu", "capital"),
    (("jiading",), "southern-song", "Lin'an", "capital"),
    (("irlandia", "ireland"), None, "Ireland", "city"),
    (("kurultai", "onon"), None, "the Onon River", "city"),
    (("kereit",), None, "Kerait", "battle"),
    (("naiman",), None, "Naiman", "battle"),
    (("chakirmaut",), None, "Chakirmaut", "battle"),
]
PLACE_T2 = [
    (("prancis", "france"), "kingdom-of-france", "Paris", "capital"),
    (("england", "inggris"), "angevin-empire", "London", "capital"),
    (("mesir", "egypt"), "ayyubid-sultanate", "Fustat", "capital"),
    (("jerman", "germany"), "holy-roman-empire", "Aachen", "capital"),
    (("song",), "southern-song", "Lin'an", "capital"),
    (("jin",), "great-jin", "Kaifeng", "capital"),
    (("ghurid",), "ghurid-dynasty", "Herat", "city"),
    (("stepa", "steppe", "jamukha", "temujin", "mongol"), None, "the steppe", "city"),
    (("aibak",), "ghurid-dynasty", "Lahore", "capital"),
    (("al-adil", "al-mansur"), "ayyubid-sultanate", "Fustat", "capital"),
    (("innocent", "celestine"), "papal-states", "Rome", "capital"),
    (("fulk", "neuilly"), "county-of-champagne", "Écry-sur-Aisne", "city"),
    (("villehardouin",), "county-of-champagne", "Écry-sur-Aisne", "city"),
    (("blanche",), "angevin-empire", "Le Goulet", "city"),
]
# override per baris awal run (konteks yang tidak bisa ditebak dari kata kunci)
OVERRIDES = {
    "S010": (None, "the steppe", "city"),          # prolog: Liber Abaci + stepa (komposit)
    "S071": ("kingdom-of-hungary", "Zara", "city"),      # tawaran Alexios — dibuat di Zara
    "S073": ("kingdom-of-hungary", "Zara", "city"),      # Alexios Angelos — tawaran di Zara
    "S076": ("byzantine-empire", "Constantinople", "capital"),
    "S102": ("byzantine-empire", "Constantinople", "capital"),  # Villehardouin — kisah penjarahan
    "S202": (None, "the steppe", "city"),          # (tanpa potret) — stepa Temujin
    "S203": (None, "the steppe", "city"),          # potret Yuan 1278 — Temujin
    "S240": (None, "the Onon River", "city"),      # miniatur Jami' — kurultai
    "S319": ("angevin-empire", "Norham", "city"),  # Alexander — homage di Norham
    "S330": ("byzantine-empire", "Constantinople", "city"),    # Strategopoulos 1261
    "S332": ("byzantine-empire", "Constantinople", "capital"), # Michael VIII dinobatkan
    # --- tambahan (dry-run 2026-12-08): tempat yang tidak bisa ditebak ---
    "S059": ("angevin-empire", "Rouen", "capital"),       # Arthur dipenjara di Rouen 1203
    "S042": ("angevin-empire", "Châlus", "city"),         # Richard I tewas di Châlus
    "S070": ("kingdom-of-hungary", "Zara", "city"),       # Alexios Angelos tiba di Zara
    "S091": ("byzantine-empire", "Constantinople", "capital"),  # Dandolo di pengepungan
    "S097": ("republic-of-venice", "Venice", "capital"),  # tanda tangan = dokumen Venesia 1174
    "S099": ("republic-of-venice", "Venice", "capital"),  # thread tanda tangan
    "S104": ("byzantine-empire", "Constantinople", "capital"),  # perkemahan salib
    "S108": ("byzantine-empire", "Constantinople", "capital"),  # penjarahan
    "S111": ("byzantine-empire", "Constantinople", "capital"),  # Baldwin dinobatkan
    "S115": ("byzantine-empire", "Trebizond", "capital"), # Alexios + David Komnenos
    "S120": ("byzantine-empire", "Trebizond", "capital"), # Alexios I
    "S128": ("byzantine-empire", "Nicaea", "capital"),    # Theodore Laskaris
    "S134": ("byzantine-empire", "Arta", "capital"),      # Michael I (Epirus)
    "S145": ("ayyubid-sultanate", "Fustat", "capital"),   # Maimonides
    "S146": ("ayyubid-sultanate", "Fustat", "capital"),   # Mishneh Torah
    "S149": ("ayyubid-sultanate", "Fustat", "capital"),   # tanda tangan MS Hunt 80
    "S150": ("ayyubid-sultanate", "Fustat", "capital"),
    "S151": ("ayyubid-sultanate", "Fustat", "capital"),
    "S154": ("republic-of-pisa", "Pisa", "city"),         # Liber Abaci
    "S159": ("republic-of-pisa", "Pisa", "city"),
    "S167": ("republic-of-pisa", "Pisa", "city"),         # angka Hindu-Arab
    "S168": ("republic-of-pisa", "Pisa", "city"),         # soal kelinci f124r
    "S169": ("republic-of-pisa", "Pisa", "city"),         # deret f124r
    "S170": ("republic-of-pisa", "Pisa", "city"),
    "S175": ("angevin-empire", "Château Gaillard", "battle"),  # pengepungan
    "S177": ("angevin-empire", "Château Gaillard", "battle"),  # pengusiran
    "S178": ("angevin-empire", "Château Gaillard", "battle"),
    "S179": ("angevin-empire", "Château Gaillard", "battle"),
    "S181": ("angevin-empire", "Château Gaillard", "battle"),  # Roger de Lacy
    "S220": ("sena-dynasty", "Nadia", "city"),            # Lakshmana Sena
    "S222": ("sena-dynasty", "Nadia", "city"),            # Bakhtiyar Khalji
    "S223": ("sena-dynasty", "Nadia", "city"),
    "S225": ("ghurid-dynasty", "Delhi", "capital"),       # Tabaqat (ditulis di Delhi)
    "S228": ("sena-dynasty", "Lakhnauti", "capital"),     # koin Bengal
    "S229": ("sena-dynasty", "Lakhnauti", "capital"),
    "S230": ("sena-dynasty", "Lakhnauti", "capital"),
    "S245": ("ghurid-dynasty", "Lahore", "capital"),      # Aibak dinobatkan di Lahore (S246)
    "S254": ("great-jin", "Kaifeng", "capital"),          # Kaixi (jangkar render v4)
    "S256": ("southern-song", "Lin'an", "capital"),       # Han Tuozhou dieksekusi di Lin'an
    "S268": ("byzantine-empire", "Adrianople", "battle"), # Baldwin ditawan
    "S269": ("second-bulgarian-empire", "Tarnovo", "capital"),  # Baldwin dibawa ke Tarnovo
    "S276": ("byzantine-empire", "Constantinople", "capital"),  # Dandolo wafat
    "S279": ("byzantine-empire", "Constantinople", "capital"),  # Hagia Sophia
    "S281": ("byzantine-empire", "Constantinople", "capital"),  # Dandolo
}
# override tanggal per baris awal run (tanggal mekanis jelas salah: latar yang
# terbaca sebagai tanggal event, warisan lintas bab, atau fast-forward).
# Nilai: ((hari, bulan_EN, tahun, presisi), sumber).
DATE_OVERRIDES = {
    "S035": ((None, None, 1201, "tahun"), "override: Venesia konteks perjanjian 1201"),
    "S039": ((None, None, 1201, "tahun"), "override: galangan konteks perjanjian Venesia 1201"),
    "S044": ((None, None, 1199, "tahun"), "override: penobatan John 1199 (6 Apr 1199 warisan = wafat Richard)"),
    "S063": ((None, None, 1201, "tahun"), "override: Dandolo mengambil salib 1201 (1193 di S064 = latar doge)"),
    "S099": ((None, None, 1174, "tahun"), "override: kelanjutan thread tanda tangan 1174"),
    "S165": ((None, None, 1202, "tahun"), "override: Acre konteks 1202 (1165 = kunjungan Maimonides, latar)"),
    "S167": ((None, None, 1202, "tahun"), "override: angka Hindu-Arab konteks Liber Abaci 1202"),
    "S210": ((None, None, 1204, "tahun"), "override: Andkhud 1204 (LF §5.2 #20)"),
    "S220": ((None, None, 1204, "tahun"), "override: Lakshmana Sena konteks Nadia 1204 (1179 = awal pemerintahan)"),
    "S330": ((None, None, 1261, "tahun"), "override: Strategopoulos 1261 (fast-forward)"),
    "S332": ((None, None, 1261, "tahun"), "override: Michael VIII dinobatkan 15 Agu 1261"),
    "S342": ((None, None, 1204, "tahun"), "override: what-if (premise 1204)"),
}
# subjek panel yang BUKAN still AI adegan melainkan ARTEFAK-DATA (dokumen/koin/
# potret anakronistik berlabel — gambar asli bersumber, bukan generate).
DOC_KEYS = ("tanda tangan", "bulla", "f124r", "secret history", "tabaqat",
            "koin", "miniatur jami", "potret yuan", "qutb minar (label")
# kata adegan (panel = pemandangan/tempat, bukan tokoh)
SCENE_KEYS = ("turnamen", "perekrutan", "armada", "galangan", "pengepungan",
              "pengusiran", "penjarahan", "perkemahan", "gempa", "kota", "kastil",
              "bendungan", "kurultai", "tawaran", "les bouches", "angka hindu",
              "tarnovo", "rouen", "zara", "béziers", "bamberg", "norham",
              "lahore", "jiading", "bugia", "acre", "herat", "andkhud",
              "nadia", "lakhnauti", "damyak", "mirebeau", "le goulet",
              "château gaillard", "chakirmaut", "écry", "qutb minar", "kaixi",
              "liber abaci + stepa", "tanpa potret", "what if")
BAB_ANCHOR = {"0": 1204, "P": 1204, "1": 1203, "2": 1203, "3": 1204, "4": 1204,
              "5": 1202, "6": 1204, "7": 1204, "8": 1205, "9": 1204, "10": 1206,
              "11": 1205, "12": 1209, "13": 1204}
ID_BULAN = {"Jan": "January", "Feb": "February", "Mar": "March", "Apr": "April",
            "Mei": "May", "Jun": "June", "Jul": "July", "Agu": "August",
            "Sep": "September", "Okt": "October", "Nov": "November", "Des": "December"}
EN_BULAN_SINGKAT = {"January": "Jan", "February": "Feb", "March": "Mar",
                    "April": "Apr", "May": "May", "June": "Jun", "July": "Jul",
                    "August": "Aug", "September": "Sep", "October": "Oct",
                    "November": "Nov", "December": "Dec"}
ORDINAL = {}
_ones = {"first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5, "sixth": 6,
         "seventh": 7, "eighth": 8, "ninth": 9, "tenth": 10, "eleventh": 11,
         "twelfth": 12, "thirteenth": 13, "fourteenth": 14, "fifteenth": 15,
         "sixteenth": 16, "seventeenth": 17, "eighteenth": 18, "nineteenth": 19}
_tens = {"twenty": 20, "thirty": 30}
for _w, _v in _ones.items():
    ORDINAL[_w] = _v
for _t, _tv in _tens.items():
    ORDINAL[_t] = _tv
    for _o, _ov in _ones.items():
        if _ov < 10:
            ORDINAL[f"{_t}-{_o}"] = _tv + _ov
ORDINAL["thirty-first"] = 31
WEAK_END = {"and", "or", "but", "of", "to", "in", "on", "at", "the", "a", "an",
            "with", "from", "for", "by", "as", "is", "was", "were", "his",
            "her", "their", "its", "he", "she", "it", "that", "this"}
NAME_PATTERNS = [
    re.compile(r"\b[A-Z][a-z]+ (?:of|the|de|al-|ibn|bin) [A-Z][a-z]+\b"),
    re.compile(r"\b[A-Z][a-z]+ (?:III|II|IV|V|VI|VII|VIII|IX|X)\b"),
    re.compile(r"\b(?:Qutb Minar|Secret History|Liber Abaci|Mishneh Torah|"
               r"Tabaqat-i-Nasiri|Jami' al-Tawarikh|Hagia Sophia|Château Gaillard|"
               r"Le Goulet|Écry-sur-Aisne|Western Xia|Great Jin|Southern Song|"
               r"Michael the Eighth|Innocent the Third|Celestine the Third|"
               r"Jayavarman the Seventh)\b"),
]
SKIP_CLAUSE = ("until", "would", "later", "one day", "years away", "outlast",
               "fifty-one years after", "fifty-seven years", "born around",
               "born in", "was born")

# ---------------------------------------------------------------- parser
def parse_script(path):
    txt = path.read_text(encoding="utf-8")
    sec = re.search(r"## 2\. TABEL BARIS NARASI.*?\n(.*?)\n## ", txt, re.S).group(1)
    rows = []
    for l in sec.split("\n"):
        if not l.startswith("| S"):
            continue
        p = [x.strip() for x in l.split("|")]
        if len(p) != 8:
            continue
        m = re.search(r"\[jenis=(\w+);", p[4])
        rows.append({"id": p[1], "bab": p[2], "teks": p[3].strip('"'),
                     "jenis": m.group(1) if m else "EKSPOSISI",
                     "visual": p[5], "sumber": p[6]})
    assert len(rows) == 350, f"baris naskah: {len(rows)}"
    assert rows[0]["id"] == "S001" and rows[-1]["id"] == "S350"
    return rows

def panel_subject(visual):
    m = re.search(r"[Pp]anel:\s*([^;]+)", visual)
    return m.group(1).strip() if m else None

def map_focus(visual):
    m = re.search(r"[Pp]eta:\s*([^;]+)", visual)
    if not m:
        return None
    f = m.group(1).strip()
    return f.split("→")[-1].strip() if "→" in f else f

def parse_directory(path):
    txt = path.read_text(encoding="utf-8")
    events, dup = {}, []
    for l in txt.split("\n"):
        if not l.startswith("|"):
            continue
        p = [x.strip() for x in l.split("|")]
        if len(p) >= 13 and p[1].isdigit():
            n = int(p[1])
            if n in events:
                dup.append(n)
            events[n] = {"tanggal": p[2], "event": p[3], "negara": p[4],
                         "peta": p[10], "visual": p[12] if len(p) > 12 else ""}
    return events, dup

# ---------------------------------------------------------------- tanggal
def parse_dir_tanggal(t):
    """'8 Jan 1198' / 'Apr 1204' / '1204' / 'Musim gugur 1203' -> (hari,bulan,tahun,presisi)."""
    s = t.split("(")[0].split("—")[0].strip()
    musim = {"Musim semi": "Spring", "Musim panas": "Summer",
             "Musim gugur": "Autumn", "Musim dingin": "Winter"}
    for k, v in musim.items():
        if k in s:
            y = re.search(r"(\d{4})", s)
            return (None, v, int(y.group(1)) if y else None, "musim")
    m = re.search(r"(?:(\d{1,2})\s+)?(Jan|Feb|Mar|Apr|Mei|Jun|Jul|Agu|Sep|Okt|Nov|Des)\s+(\d{4})", s)
    if m:
        return (int(m.group(1)) if m.group(1) else None, ID_BULAN[m.group(2)],
                int(m.group(3)), "hari" if m.group(1) else "bulan")
    y = re.search(r"(\d{4})", s)
    if y:
        return (None, None, int(y.group(1)), "tahun")
    return (None, None, None, "tidak-diketahui")

def extract_dates_from_text(text):
    """Semua kandidat tanggal dalam satu baris narasi (EN), urut kemunculan.
    Mengembalikan list (hari, bulan, tahun, presisi, posisi_char)."""
    out = []
    months = "|".join(["January", "February", "March", "April", "May", "June",
                       "July", "August", "September", "October", "November",
                       "December"])
    seasons = "spring|summer|autumn|fall|winter"
    # pola: on the twenty-eighth of November, 1199  (tahun opsional)
    pat1 = re.compile(r"(?:on\s+the\s+)?([a-z]+(?:-[a-z]+)?)\s+of\s+(" + months +
                      r"),?\s*(\d{4})?", re.I)
    # pola: in June 1203 / June 1203
    pat2 = re.compile(r"\b(" + months + r")\s+(\d{4})\b")
    # pola: in the spring of 1204
    pat3 = re.compile(r"\b(?:in\s+the\s+)?(" + seasons + r")(?:\s+of)?\s+(\d{4})\b", re.I)
    # pola: in 1198 / by 1204 / around 1228 / tahun telanjang
    pat4 = re.compile(r"\b(?:in|by|around|c\.?|until)\s+(\d{4})\b")
    pat5 = re.compile(r"\b(1[12]\d\d)\b")
    seen = set()
    for pat, kind in ((pat1, "d"), (pat2, "m"), (pat3, "s"), (pat4, "y"), (pat5, "y")):
        for m in pat.finditer(text):
            pos = m.start()
            if kind == "d":
                w = m.group(1).lower()
                if w not in ORDINAL:
                    continue
                hari, bulan = ORDINAL[w], m.group(2).capitalize()
                tahun = int(m.group(3)) if m.group(3) else None
                prec = "hari" if tahun else "bulan-hari-tanpa-tahun"
            elif kind == "m":
                hari, bulan, tahun = None, m.group(1).capitalize(), int(m.group(2))
                prec = "bulan"
            elif kind == "s":
                hari, bulan, tahun = None, m.group(1).capitalize(), int(m.group(2))
                prec = "musim"
            else:
                hari, bulan, tahun = None, None, int(m.group(1))
                prec = "tahun"
            if tahun is not None and not (1100 <= tahun <= 1450):
                continue
            key = (hari, bulan, tahun, prec)
            if key in seen:
                continue
            seen.add(key)
            out.append((hari, bulan, tahun, prec, pos))
    out.sort(key=lambda x: x[4])
    # buang kandidat dalam klausa forward-looking / kelahiran
    keep = []
    for hari, bulan, tahun, prec, pos in out:
        klausa = text[max(0, pos - 60):pos].lower()
        if any(s in klausa for s in SKIP_CLAUSE):
            continue
        keep.append((hari, bulan, tahun, prec, pos))
    return keep

def fmt_tanggal(d):
    """-> (ticker, rel_tanggal). Opus 5-9 keputusan 1: ticker = bulan + tahun
    (Inggris, tanpa tanggal hari); rel_tanggal tetap bentuk pendek."""
    hari, bulan, tahun, prec = d
    if tahun is None:
        return "tanggal tidak diketahui", "?"
    if prec == "hari":
        return f"{bulan} {tahun}", f"{hari} {EN_BULAN_SINGKAT[bulan]} {tahun}"
    if prec == "bulan":
        return f"{bulan} {tahun}", f"{EN_BULAN_SINGKAT[bulan]} {tahun}"
    if prec == "musim":
        return f"{bulan.capitalize()} {tahun}", f"{bulan.capitalize()} {tahun}"
    return f"{tahun}", f"{tahun}"

# ---------------------------------------------------------------- resolver
def word_match(hay, kw):
    return re.search(r"\b" + re.escape(kw) + r"\b", hay, re.I) is not None

def resolve_place(subject, focus, dir_row, first_text, bab, start_id):
    """-> (slug|None, tempat_EN, jenis_marker, sumber_place)."""
    if start_id in OVERRIDES:
        slug, tempat, jenis = OVERRIDES[start_id]
        return slug, tempat, jenis, f"override {start_id}"
    hay = " ".join(x for x in [focus or "",
                               (dir_row["event"] + " " + dir_row["negara"]) if dir_row else "",
                               first_text, subject] if x)
    for tier, table in (("t1", PLACE_T1), ("t2", PLACE_T2)):
        for kws, slug, tempat, jenis in table:
            for kw in kws:
                if word_match(hay, kw):
                    return slug, tempat, jenis, f"{tier}:{kw}"
    if bab == "7":
        return None, "the steppe", "city", "bab-7-default"
    return None, subject, "city", "TIDAK-DIKETAHUI"

def classify_panel(subject):
    s = subject.lower()
    if any(k in s for k in DOC_KEYS):
        return "ARTEFAK-DATA", "DOKUMEN"
    if any(k in s for k in SCENE_KEYS):
        return "ILUSTRASI-GENERATE", "ADEGAN"
    return "ILUSTRASI-GENERATE", "TOKOH"

def load_teks_panel():
    """Teks layar Opus 5-9 keputusan 1 (teks-panel.json): ev_id -> {judul, teks, mode}.
    Judul = label rel = judul panel; teks = kartu fakta (atau kutipan verbatim)."""
    d = json.loads(TEKS_PANEL.read_text(encoding="utf-8"))
    return {k: v for k, v in d.items() if k.startswith("ev_")}

def resolve_event_date(run, dir_row, rows_by_id, year_ctx, last_date,
                       tempat="", first_text=""):
    """-> ((hari,bulan,tahun,presisi), sumber_tanggal)."""
    if run["start"] in DATE_OVERRIDES:
        d, sumber = DATE_OVERRIDES[run["start"]]
        return d, sumber
    if dir_row:
        # Baris direktori hanya dipakai bila eventnya cocok dengan teks
        # baris itu — kutipan direktori di kolom sumber kadang merujuk fakta
        # pendukung, bukan eventnya (mis. Adrianopel mengutip #143 Écry).
        # Cocokkan: kata subjek + nama kapital di baris pertama + tempat.
        subj_words = [w for w in re.findall(r"[A-Za-zÀ-ÿ]+", run["subject"]) if len(w) >= 4]
        caps = [w for w in re.findall(r"[A-Z][a-zÀ-ÿ]+", first_text) if len(w) >= 4]
        place_words = [w for w in re.findall(r"[A-Za-zÀ-ÿ]+", tempat) if len(w) >= 4]
        dir_text = dir_row["event"] + " " + dir_row["negara"]
        if any(word_match(dir_text, w) for w in subj_words + caps + place_words):
            d = parse_dir_tanggal(dir_row["tanggal"])
            if d[2] is not None:
                return d, f"direktori#{run['dir']}"
    for lid in run["lines"]:
        for hari, bulan, tahun, prec, pos in extract_dates_from_text(rows_by_id[lid]["teks"]):
            if prec == "bulan-hari-tanpa-tahun":
                y = year_ctx.get(rows_by_id[lid]["bab"], BAB_ANCHOR[rows_by_id[lid]["bab"]])
                return (hari, bulan, y, "hari"), f"naskah:{lid} (tahun dari konteks bab)"
            return (hari, bulan, tahun, prec), f"naskah:{lid}"
    if last_date is not None:
        return last_date[0], f"warisan:{last_date[1]}"
    bab = run["bab"]
    return (None, None, BAB_ANCHOR[bab], "tahun"), f"jangkar-bab-{bab}"

# ---------------------------------------------------------------- subtitle
def protect_names(text):
    out, spans = text, []
    for pat in NAME_PATTERNS:
        def repl(m):
            spans.append(m.group(0))
            return "\u00a0".join(m.group(0).split(" "))
        out = pat.sub(repl, out)
    return out

def split_lines(text, maxlen=42):
    t = protect_names(text)
    words = t.split(" ")
    lines, cur = [], ""
    for w in words:
        cand = (cur + " " + w).strip() if cur else w
        if len(cand) <= maxlen:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    # pindah kata lemah di ujung baris ke baris berikut bila muat
    for i in range(len(lines) - 1):
        ws = lines[i].split(" ")
        if ws and ws[-1].strip("\u00a0").lower().strip(".,;:!?") in WEAK_END:
            nxt = ws[-1] + " " + lines[i + 1]
            if len(nxt) <= maxlen:
                lines[i] = " ".join(ws[:-1])
                lines[i + 1] = nxt
    return [l.replace("\u00a0", " ") for l in lines]

def build_cues(text, durasi, t_start, onset):
    """Cue subtitle per keputusan 4: <=42 kar/baris, <=2 baris/cue,
    1.0-7.0 dtk/cue, <=20 kar/dtk. Timing proporsional karakter."""
    lines = split_lines(text)
    n_cues = max((durasi + 6.999) // 7, (len(lines) + 1) // 2)
    n_cues = int(n_cues)
    # bagi baris ke cue se-merata mungkin (maks 2 baris/cue)
    groups = [[] for _ in range(n_cues)]
    for i, ln in enumerate(lines):
        groups[min(i * n_cues // max(len(lines), 1), n_cues - 1)].append(ln)
    groups = [g for g in groups if g]
    total_chars = sum(len(l) for l in lines)
    spans = []
    for g in groups:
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
    while len(spans) < len(groups):
        groups = groups[:-2] + [groups[-2] + groups[-1]] if len(groups) >= 2 else groups
    cues, t = [], onset
    for g, span in zip(groups, spans):
        chars = sum(len(l) for l in g)
        cues.append({"teks": g, "mulai_s": round(t_start + t, 3),
                     "selesai_s": round(t_start + t + span, 3),
                     "karakter_per_detik": round(chars / span, 1) if span else 0})
        t += span
    return cues

# ---------------------------------------------------------------- bangun
def build_events(rows, direktori):
    rows_by_id = {r["id"]: r for r in rows}
    teks_panel = load_teks_panel()
    runs, cur = [], None
    for r in rows:
        subj = panel_subject(r["visual"])
        if subj is None:
            cur = None
            continue
        if cur and cur["subject"] == subj:
            cur["end"] = r["id"]
            cur["lines"].append(r["id"])
        else:
            cur = {"subject": subj, "start": r["id"], "end": r["id"],
                   "lines": [r["id"]], "focus": map_focus(r["visual"]),
                   "bab": r["bab"]}
            runs.append(cur)
    for x in runs:
        cits = []
        for lid in x["lines"]:
            cits += re.findall(r"Direktori #(\d+)", rows_by_id[lid]["sumber"])
        x["dir"] = int(cits[0]) if cits else None
    # tanggal: jalan kronologis; year_ctx per bab = tahun eksplisit terakhir
    # yang >= jangkar bab (flashback tidak menarik konteks mundur).
    year_ctx = dict(BAB_ANCHOR)
    last_date = None
    prev_bab = None
    events = []
    for i, x in enumerate(runs, 1):
        dir_row = direktori.get(x["dir"]) if x["dir"] else None
        # Warisan tanggal tidak menyeberang bab: narasi Bab 1 mulai 1198
        # sesudah prolog 1204, Bab 6 sesudah Bab 5, dst.
        if prev_bab is not None and x["bab"] != prev_bab:
            last_date = None
        prev_bab = x["bab"]
        # update year_ctx dari baris-baris run ini (tahun eksplisit >= jangkar)
        for lid in x["lines"]:
            for hari, bulan, tahun, prec, pos in extract_dates_from_text(rows_by_id[lid]["teks"]):
                if tahun and tahun >= BAB_ANCHOR[rows_by_id[lid]["bab"]]:
                    year_ctx[rows_by_id[lid]["bab"]] = tahun
        # tempat dulu: dipakai untuk memeriksa apakah baris direktori yang
        # dikutip memang eventnya (bukan fakta pendukung).
        slug, tempat, jenis_marker, sumber_place = resolve_place(
            x["subject"], x["focus"], dir_row, rows_by_id[x["lines"][0]]["teks"],
            x["bab"], x["start"])
        d, sumber_tgl = resolve_event_date(x, dir_row, rows_by_id, year_ctx, last_date,
                                           tempat, rows_by_id[x["lines"][0]]["teks"])
        # warisan tanggal = narasi masa kini; flashback (< jangkar bab) tidak
        # boleh menariknya mundur (mis. tanda tangan Dandolo 1174-1176 di Bab 3).
        if d[2] is not None and d[2] >= BAB_ANCHOR[x["bab"]]:
            last_date = (d, x["start"])
        ticker, rel_tgl = fmt_tanggal(d)
        STEPPE = {"kerait", "naiman", "chakirmaut", "the steppe", "the onon river"}
        w = POLITY_REGION.get(slug, "W4") if slug else (
            "W4" if tempat.lower() in STEPPE else "W1")
        kelas, jenis_beat = classify_panel(x["subject"])
        # Opus 5-9 keputusan 9: SH252 (Qutb Minar, label puncak 1368) dialihkan
        # ke still AI — bukan lagi ARTEFAK-DATA; "(label...)" dibuang dari subjek.
        if x["start"] == "S252":
            kelas, jenis_beat = "ILUSTRASI-GENERATE", "ADEGAN"
            x["subject"] = "Qutb Minar"
        tp = teks_panel[f"ev_{i:03d}"]  # KeyError bila teks-panel.json kurang entri
        events.append({
            "id": f"ev_{i:03d}", "panel_id": f"pnl_{i:03d}",
            "subject": x["subject"], "bab": x["bab"],
            "start": x["start"], "end": x["end"], "lines": list(x["lines"]),
            "dir": x["dir"], "tanggal": d, "tanggal_sumber": sumber_tgl,
            "ticker": ticker, "rel_tanggal": rel_tgl,
            "rel_teks": tp["judul"], "panel_judul": tp["judul"],
            "panel_teks": tp["teks"], "panel_mode": tp["mode"],
            "polity": slug, "tempat": tempat, "marker_jenis": jenis_marker,
            "sumber_place": sumber_place, "wilayah": w,
            "kelas": kelas, "jenis_beat": jenis_beat,
        })
    return events, runs

def build_shots(rows, events, assets, neighbors):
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
    # timing kumulatif
    t_start, t = {}, 0.0
    for r in rows:
        t_start[r["id"]] = round(t, 3)
        t += dur[r["id"]] * GAP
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
    # Opus 5-9 keputusan 2: 14 panel jangkar -> parallax dua lapis
    # (jenis parallax_2L + parallax true; menggantikan Ken Burns siklusnya).
    # Satu jangkar per bab — tetapi jangkar Bab 8 (ev_086/SH210) dan Bab 9
    # (ev_087/SH217) adalah dua panel berurutan (tidak ada event di antaranya),
    # sehingga keduanya ber-jenis parallax_2L dan melanggar aturan variasi Opus 1
    # ("dua panel berurutan tidak boleh sama jenis"). Keduanya TETAP parallax_2L
    # (mandat Opus 5-9, disetujui Skipper; bukan wewenang builder mengganti);
    # fokus/skala dibuat berbeda supaya geraknya tidak identik. Lihat laporan.
    _fokus_jangkar = [(0.5, 0.5), (0.38, 0.42), (0.62, 0.42),
                      (0.42, 0.62), (0.58, 0.58)]
    _skala_jangkar = [[1.04, 1.08], [1.05, 1.10]]
    for _ai, e in enumerate([x for x in events if x["start"] in ANCHOR_STARTS]):
        e["gerak"] = {"jenis": "parallax_2L",
                      "skala": _skala_jangkar[_ai % len(_skala_jangkar)],
                      "fokus": list(_fokus_jangkar[_ai % len(_fokus_jangkar)]),
                      "easing": "sine_in_out", "parallax": True}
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
        e["masuk_s"] = round(t_start[e["start"]] + onset[e["start"]] + e["offset_s"] - 0.20, 3)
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
    # tampil panel AKTUAL + reframe (>24 dtk -> crop 1.5x di awal baris berikut
    # setelah 12 dtk tampil)
    for j, e in enumerate(events):
        masuk_next = events[j + 1]["masuk_s_aktual"] if j + 1 < len(events) else total
        e["tampil_dtk"] = round(masuk_next - e["masuk_s_aktual"], 1)
        if e["sinkron_keputusan"] == "gabung":
            e["tampil_dtk"] = 0.0
        e["reframe"] = None
        if e["tampil_dtk"] > 24:
            for r in rows:
                if t_start[r["id"]] > e["masuk_s_aktual"] + 12:
                    e["reframe"] = {"masuk_baris": r["id"], "crop": 1.5,
                                    "masuk_s": round(t_start[r["id"]], 3)}
                    break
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
        head["reframe"] = None
        if head["tampil_dtk"] > 24:
            for r in rows:
                if t_start[r["id"]] > head["masuk_s_aktual"] + 12:
                    head["reframe"] = {"masuk_baris": r["id"], "crop": 1.5,
                                       "masuk_s": round(t_start[r["id"]], 3)}
                    break
    # Amandemen 7c atas Opus 4(c): gap >=16 dtk -> panel ditahan 12 dtk
    # (jangkar 16 dtk), lalu fase peta; gap <16 dtk -> aturan lama (min 6 dtk).
    # tahan_dtk = durasi panel benar-benar terlihat; tampil_dtk tetap berarti
    # selang sampai panel berikutnya masuk (dipakai lint + reframe).
    for e in events:
        if e["sinkron_keputusan"] in ("gabung", "gabung-artefak"):
            e["tahan_dtk"] = 0.0
            e["fase_peta_dtk"] = 0.0
        elif e["tampil_dtk"] >= 16:
            e["tahan_dtk"] = 16.0 if e["start"] in ANCHOR_STARTS else 12.0
            e["fase_peta_dtk"] = round(e["tampil_dtk"] - e["tahan_dtk"], 1)
        else:
            e["tahan_dtk"] = e["tampil_dtk"]
            e["fase_peta_dtk"] = 0.0
    # kumulatif k (wilayah lampau 0.45) + border_tampak
    seen, k_state = [], {}
    line_state = {}
    for r in rows:
        ev = ev_by_line.get(r["id"])
        if ev and ev["polity"] and ev["polity"] not in seen:
            seen.append(ev["polity"])
        k = {p: 0.45 for p in seen}
        if ev and ev["polity"]:
            k[ev["polity"]] = 1
        if r["id"] in K045_LINES:
            # Opus 5-9 keputusan 8: M1 sembunyi di 1261; Bizantium tetap k=0,45
            # (garis partisi 1204 bukan peta 1261). border_tampak tidak berubah.
            k["byzantine-empire"] = 0.45
        line_state[r["id"]] = (ev, dict(k), list(seen))
    # m1/m2 per baris
    def m1_m2(r):
        n = int(r["id"][1:])
        if 112 <= n <= 139:
            return "M1"
        if r["bab"] == "11":
            # Opus 5-9 keputusan 8: M1 menyala di seluruh Bab 11 (Adrianopel 1205
            # masih dalam masa partisi).
            return "M1"
        if r["bab"] == "7" or 79 <= n <= 80:
            return "M2"
        if r["bab"] == "12" and re.search(r"mongol|temujin|steppe|kereit|naiman|jamukha",
                                          r["teks"], re.I):
            return "M2"
        return "sembunyi"
    # rel tampil (maks 12, masa depan disembunyikan)
    introduced = []
    rel_state = {}
    for r in rows:
        if r["id"] in ev_by_start:
            introduced.append(ev_by_start[r["id"]]["id"])
        rel_state[r["id"]] = list(introduced[-12:])
    # rakit shots
    shots, warnings = [], []
    prev_focus = None
    # State kamera (Opus 5-9 keputusan 4) + riwayat marker per bab (keputusan 3).
    riwayat_bab = {}   # bab -> [(ev_id, tempat)] yang sudah masuk di bab itu
    zoom_kini, wilayah_kini, prev_bab_kam = 1.0, None, None
    panel_x_kini, panel_masuk_ke = None, 0  # transisi keputusan 7
    for idx, r in enumerate(rows, 1):
        lid, bab = r["id"], r["bab"]
        ev, k, seen_now = line_state[lid]
        slot = round(dur[lid] * GAP, 3)
        is_panel = lid in ev_by_start
        e = ev_by_start.get(lid)
        focus = map_focus(r["visual"])
        if focus is None:
            focus = prev_focus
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
                         f"{e['ticker']}, {e['tempat']}; tokoh dari belakang/jauh/siluet, "
                         f"wajah tidak terlihat; tanpa benda anakronistik.")
            bukti = (f"Still panel {e['subject']} ala Delacroix; {e['tempat']} dikenali; "
                     f"tanpa wajah tokoh terlihat")
            benda = f"crop Ken Burns {e['gerak']['jenis']} atas still {e['subject']}"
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
        # mt
        aktif = [ev["polity"]] if ev and ev["polity"] else []
        border = []
        if aktif:
            # border polity aktif + SEMUA tetangga langsung (peta v4)
            border = list(dict.fromkeys([aktif[0]] + neighbors.get(aktif[0], [])))
        m1m2 = m1_m2(r)
        # Marker (Opus 5-9 keputusan 3): aktif 22 px (k=1); lampau dalam bab yang
        # sama: 6 event terakhir 14 px (k=0,45), lebih lama 5 px (k=0); reset tiap bab.
        marker = ([{"jenis": ev["marker_jenis"], "lokasi": ev["tempat"],
                    "keadaan": "aktif", "ukuran_px": 22, "k": 1}] if ev else [])
        past = list(reversed(riwayat_bab.get(bab, [])))
        if ev:
            past = [p for p in past if p[0] != ev["id"]]
        marker_lampau = [{"ev": eid, "lokasi": tmp,
                          "ukuran_px": 14 if i < 6 else 5,
                          "k": 0.45 if i < 6 else 0}
                         for i, (eid, tmp) in enumerate(past)]
        if is_panel:
            riwayat_bab.setdefault(bab, []).append((e["id"], e["tempat"]))
        # Kamera peta (Opus 5-9 keputusan 4): Z1 1,0 / Z2 2,2 / Z3 3,2 (batas 3,5);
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
        if sapuan and is_panel:
            zoom, zoom_dari = zoom_target, 1.0
        elif sapuan:
            zoom, zoom_dari = 1.0, zoom_kini
        else:
            zoom, zoom_dari = zoom_target, zoom_kini
        if transit:
            gerak_durasi = 2.0
        elif zoom != zoom_dari:
            gerak_durasi = 1.6
        else:
            gerak_durasi = 0.0
        kamera = {"zoom": zoom, "zoom_dari": zoom_dari,
                  "mulai_s": e["masuk_s_aktual"] if is_panel else t_start[lid],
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
        mt = {"event": e["id"] if e else None, "ketuk": ketuk,
              "panel": None, "ticker": ev["ticker"] if ev else None,
              "rel": {"aktif": ev["id"] if ev else None, "tampil": tampil,
                      "warna_wilayah": ev["wilayah"] if ev else None, "strip_px": 4},
              "polity_aktif": aktif, "border_tampak": border, "k": k,
              "m1_m2": m1m2, "marker": marker, "marker_lampau": marker_lampau,
              "kamera": kamera, "transisi": transisi, "sfx_popup": bool(is_panel)}
        event_obj = None
        if is_panel:
            panel_mt = {"judul": e["panel_judul"], "teks": e["panel_teks"],
                        "mode": e["panel_mode"], "sumber_baris": lid,
                        "aset_ref": e["panel_id"],
                        "asal": ("artefak-data" if e["kelas"] == "ARTEFAK-DATA"
                                 else "ai-ala-delacroix"),
                        "kredit": None,
                        "label_ai": e["kelas"] == "ILUSTRASI-GENERATE",
                        "gerak": e["gerak"], "reframe": e["reframe"],
                        "tahan_dtk": e["tahan_dtk"],
                        "fase_peta_dtk": e["fase_peta_dtk"]}
            # Panel gabung-artefak tidak masuk terpisah: mt.panel None (runtime),
            # sedangkan event.panel tetap mencatatnya (editorial).
            mt["panel"] = (None if e["sinkron_keputusan"] == "gabung-artefak"
                           else panel_mt)
            event_obj = {"id": e["id"], "direktori": e["dir"], "sumber_baris": lid,
                         "baris": list(e["lines"]), "ticker": e["ticker"],
                         "tanggal_presisi": e["tanggal"][3],
                         "tanggal_sumber": e["tanggal_sumber"],
                         "offset_s": e["offset_s"], "offset_sumber": e["offset_sumber"],
                         "rel": {"tanggal": e["rel_tanggal"], "teks": e["rel_teks"],
                                 "warna_wilayah": e["wilayah"], "strip_px": 4},
                         "panel": {"aset": e["panel_id"],
                                   "judul": e["panel_judul"], "teks": e["panel_teks"],
                                   "mode": e["panel_mode"],
                                   "status_teks": "kartu-fakta (Opus 5-9 keputusan 1, "
                                                  "disetujui Skipper 2026-12-09)",
                                   "sumber_baris": lid,
                                   "asal": panel_mt["asal"], "kredit": None,
                                   "label_ai": panel_mt["label_ai"],
                                   "gerak": e["gerak"], "reframe": e["reframe"],
                                   "tampil_dtk": e["tampil_dtk"],
                                   "tahan_dtk": e["tahan_dtk"],
                                   "fase_peta_dtk": e["fase_peta_dtk"],
                                   "digabung_ke": e.get("digabung_ke"),
                                   "masuk_s": e["masuk_s"],
                                   "masuk_s_aktual": e["masuk_s_aktual"],
                                   "sinkron_keputusan": e["sinkron_keputusan"],
                                   "tunggu_dtk": e["tunggu_dtk"]}}
        cues = build_cues(r["teks"], dur[lid], t_start[lid], onset[lid])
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
            "wav": f"vo-v3.2/{lid}.wav", "durasi_wav_dtk": dur[lid],
            "onset_s": onset[lid], "onset_metode": "silencedetect-terukur",
            "t_mulai_s": t_start[lid], "t_selesai_s": round(t_start[lid] + slot, 3),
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
    # Peta ingatan (Opus 5-9 keputusan 3): semua event sebagai titik 5 px,
    # terlihat saat kamera mundur ke dunia penuh di akhir episode.
    shots[-1]["mt"]["peta_ingatan"] = {
        "ukuran_px": 5, "jumlah_event": len(events),
        "event": [e["id"] for e in events]}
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
    """Hanya menulis shot_plan.json. project.json TIDAK ditulis (terkunci);
    skema_catatan-nya dibaca dari disk dan ditambah catatan Opus 5-9.
    assets.json TIDAK ditulis (milik tahap lain)."""
    naskah_sha = hashlib.sha256(NASKAH.read_bytes()).hexdigest()
    project_lama = json.loads((BASE / "project.json").read_text(encoding="utf-8"))
    catatan_baru = [
        "Opus 5-9 (2026-12-08, disetujui Skipper 2026-12-09 06:36): rel.teks = "
        "tanggal pendek + nama event, render tanggal+teks <=28 kar; panel.judul = "
        "label rel; panel.teks = kartu fakta <=120 kar (<=70 kar bila tahan <8 dtk), "
        "mode fakta/kutipan; sumber teks: produksi-1204/teks-panel.json.",
        "Ticker = bulan + tahun Inggris (tanpa tanggal hari).",
        "Panel jangkar parallax (14): SH010, SH067, SH083, SH104, SH140, SH159, "
        "SH171, SH190, SH210, SH217, SH236, SH264, SH303, SH342 — gerak.jenis "
        "parallax_2L + parallax true; artefak/lukisan asli tidak pernah parallax.",
        "Marker lampau: aktif 22 px (k=1), lampau <=6 event dalam bab yang sama "
        "14 px (k=0,45), lebih lama 5 px (k=0); reset saat bab berganti; "
        "mt.marker_lampau per shot; peta ingatan 5 px semua event di mt SH350.",
        "Kamera peta: Z1 1,0 / Z2 2,2 / Z3 3,2, batas atas 3,5; gerak event 1,6 dtk "
        "sine in-out mulai pada cue yang sama (mt.kamera.mulai_s); lompatan jauh "
        "lewat Z1,4 selama 2,0 dtk; drift 0,5 %/dtk; sapuan tiap batas bab (mundur "
        "ke Z1, tahan >=2 dtk, lalu turun ke wilayah baru).",
        "Tahan panel (amandemen 7c): gap >=16 dtk -> tahan 12 dtk (jangkar 16 dtk), "
        "lalu fase peta (panel.tahan_dtk / fase_peta_dtk); gap <16 dtk -> aturan "
        "lama (min 6 dtk). tampil_dtk tetap selang sampai panel berikutnya masuk.",
        "M1 menyala seluruh Bab 11; M1 tetap sembunyi S328-S332 (1261) dan "
        "k byzantine-empire = 0,45 di sana (border_tampak tidak berubah).",
        "Transisi (keputusan 7): panel berpindah kiri/kanan (x 16/210 bergantian "
        "per panel tampil, mt.transisi.panel_x); cincin denyut sekali per event "
        "(mt.transisi.cincin_denyut true hanya di shot masuk panel). Kilasan "
        "lokasi 0,6 dtk DITOLAK.",
        "Artefak: kelompok SH149-151, SH168-169, SH228-230 digabung (satu panel "
        "per kelompok; anggota lain sinkron_keputusan gabung-artefak, tampil 0, "
        "mt.panel None); SH252 dialihkan ke still AI (ILUSTRASI-GENERATE). "
        "Panel artefak tampil: 9 (dari 15 kelas ARTEFAK-DATA). KOREKSI: angka 17 "
        "di project.json/skema_catatan lama salah — hitungan sebenarnya 15.",
        "mt.panel.asal 'artefak-data' adalah perluasan enum spesifikasi "
        "(delacroix-asli|ai-ala-delacroix|kartu-teks) untuk panel artefak.",
    ]
    plan = {
        "proyek": "The World When Constantinople Fell (1198–1210)",
        "format": "map-timeline", "versi_skema": 2, "versi_rencana": "v3.2",
        "naskah": {"berkas": "produksi-1204/naskah/naskah-1204-v3.2-perdalaman.md",
                   "sha256": naskah_sha,
                   "baris": [r["id"] for r in rows]},
        "perangkat": [], "target_durasi": total,
        "durasi_bicara_dtk": 2065.052, "faktor_jeda": GAP, "fps": 30,
        "shots": shots,
        "skema_catatan": project_lama["skema_catatan"] + catatan_baru,
    }
    (BASE / "shot_plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2),
                                         encoding="utf-8")
    return plan

# ---------------------------------------------------------------- verifikasi
def verify(rows, events, shots, total, warnings):
    out = []
    assets = json.loads(ASSETS.read_text(encoding="utf-8"))
    # 1. durasi WAV vs assets.json (semua 350)
    bad = []
    for r in rows:
        d = wav_durasi(VO_DIR / f"{r['id']}.wav")
        if abs(d - assets["durasi_wav_dtk"][r["id"]]) > 0.05:
            bad.append((r["id"], d, assets["durasi_wav_dtk"][r["id"]]))
    out.append(f"durasi WAV vs assets.json: {350 - len(bad)}/350 cocok (±0.05 dtk)"
               + (f" — TIDAK COCOK: {bad[:5]}" if bad else ""))
    # 2. onset spot-check 8 berkas
    spot = ["S001", "S050", "S100", "S150", "S200", "S250", "S300", "S345"]
    diffs = []
    for lid in spot:
        m = onset_ukur(VO_DIR / f"{lid}.wav")
        diffs.append((lid, m, assets["onset_s"][lid], round(abs(m - assets["onset_s"][lid]), 3)))
    worst = max(d[3] for d in diffs)
    out.append(f"onset spot-check 8 berkas: selisih maks {worst} dtk "
               + ("OK" if worst <= 0.05 else f"PERIKSA: {diffs}"))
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
    # 5. aturan gerak panel
    jenis_seq = [e["gerak"]["jenis"] for e in events]
    sama = [(events[i]["id"], events[i + 1]["id"])
            for i in range(len(jenis_seq) - 1) if jenis_seq[i] == jenis_seq[i + 1]]
    push = sum(1 for j in jenis_seq if j == "push_in")
    out.append(f"gerak panel: {len(jenis_seq)} event, push_in {push} "
               f"({100*push/len(jenis_seq):.0f}%, maks 40%), berurutan sama: {sama if sama else 'tidak ada'}")
    # 6. cakupan + angka
    covered = {b for s in shots for b in s["baris"]}
    out.append(f"cakupan baris: {len(covered)}/350; shots: {len(shots)}; "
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
    out.append(f"rel tanggal+teks <=28 kar: {131-len(rel_lebih)}/131"
               + (f" — LEBIH: {rel_lebih}" if rel_lebih else ""))
    teks_lebih = [e["id"] for e in events if len(e["panel_teks"]) > 120]
    teks70 = [e["id"] for e in events
              if e["tahan_dtk"] < 8 and len(e["panel_teks"]) > 70]
    out.append(f"panel.teks <=120 kar: {131-len(teks_lebih)}/131"
               + (f" — LEBIH: {teks_lebih}" if teks_lebih else ""))
    out.append(f"panel.teks <=70 kar (tahan <8 dtk, {sum(1 for e in events if e['tahan_dtk']<8)} panel): "
               f"{sum(1 for e in events if e['tahan_dtk']<8)-len(teks70)}/{sum(1 for e in events if e['tahan_dtk']<8)}"
               + (f" — LEBIH: {teks70}" if teks70 else ""))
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
    jangkar = [e for e in events if e["start"] in ANCHOR_STARTS]
    out.append(f"jangkar parallax: {sum(1 for e in jangkar if e['gerak'].get('parallax') and e['gerak']['jenis']=='parallax_2L')}/14 "
               f"({[e['id'] for e in jangkar if not (e['gerak'].get('parallax') and e['gerak']['jenis']=='parallax_2L')] or 'semua OK'})")
    out.append(f"jangkar AI + tampil>=12: "
               f"{sum(1 for e in jangkar if e['kelas']=='ILUSTRASI-GENERATE' and e['tampil_dtk']>=12)}/14")
    tik_re = re.compile(r"^(January|February|March|April|May|June|July|August|September|October|November|December|Spring|Summer|Autumn|Winter) \d{4}$|^\d{4}$")
    tik_bad = [e["id"] for e in events if not tik_re.match(e["ticker"])]
    out.append(f"ticker bulan+tahun: {131-len(tik_bad)}/131"
               + (f" — SALAH: {tik_bad}" if tik_bad else ""))
    zoom_bad = [s["id"] for s in shots if s["mt"].get("kamera", {}).get("zoom", 0) > 3.5]
    sapuan = sum(1 for s in shots if s["mt"].get("kamera", {}).get("sapuan_bab"))
    out.append(f"kamera zoom <=3,5: {350-len(zoom_bad)}/350; sapuan bab: {sapuan} shot"
               + (f" — ZOOM LEBIH: {zoom_bad}" if zoom_bad else ""))
    m1_b11 = [s for s in shots if s["bab"] == "11"]
    out.append(f"M1 Bab 11: {sum(1 for s in m1_b11 if s['mt']['m1_m2']=='M1')}/{len(m1_b11)} shot")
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
    direktori, dup = parse_directory(DIREKTORI)
    assets = json.loads(ASSETS.read_text(encoding="utf-8"))
    indeks = json.loads(INDEKS.read_text(encoding="utf-8"))
    polities = set(indeks["polities"].keys())
    neighbors = {slug: data.get("neighbors", [])
                 for slug, data in indeks["polities"].items()}
    print(f"direktori: {len(direktori)} baris; duplikat #: {dup if dup else 'tidak ada'}")
    print(f"polity: {len(polities)}; kunci indeks: {sorted(indeks.keys())}; "
          f"tetangga: {len(neighbors)} polity")
    events, runs = build_events(rows, direktori)
    # validasi slug polity
    unknown = sorted({e["polity"] for e in events if e["polity"] and e["polity"] not in polities})
    print(f"polity event tidak dikenal: {unknown if unknown else 'tidak ada'}")
    if dry:
        print(f"{'ev':6} {'baris':10} {'bab':>3} {'kelas':18} {'W':3} "
              f"{'polity':24} {'tempat':22} {'tanggal':22} sumber")
        for e in events:
            print(f"{e['id']:6} {e['start'] + '-' + e['end']:10} {e['bab']:>3} "
                  f"{e['kelas']:18} {e['wilayah']:3} {str(e['polity']):24} "
                  f"{e['tempat']:22} {e['ticker']:22} {e['tanggal_sumber']} / {e['sumber_place']}")
        print(f"\nunknown-place: {[e['id'] for e in events if e['sumber_place']=='TIDAK-DIKETAHUI']}")
        return
    # Ukur ulang durasi SEMUA WAV (take-5 what-if direkam ulang 20:14,
    # sesudah assets.json ditulis — durasi di sana basi untuk S342-S350).
    dur_ukur = {r["id"]: wav_durasi(VO_DIR / f"{r['id']}.wav") for r in rows}
    berubah = [lid for lid in dur_ukur
               if abs(dur_ukur[lid] - assets["durasi_wav_dtk"][lid]) > 0.05]
    if berubah:
        print(f"durasi WAV berubah vs assets.json: {berubah}")
        for lid in berubah:
            assets["durasi_wav_dtk"][lid] = round(dur_ukur[lid], 3)
            assets["onset_s"][lid] = round(onset_ukur(VO_DIR / f"{lid}.wav"), 3)
        assets["onset_sumber"] = (assets.get("onset_sumber", "")
            + " | S342-S350 diukur ulang 2026-12-08 (take-5 what-if speed 80)")
        onsets = assets["onset_s"]
        assets["onset_statistik"] = {
            "total_bicara_dtk": round(sum(dur_ukur.values()), 3),
            "rata_onset_dtk": round(sum(onsets.values()) / len(onsets), 3),
            "maks_onset_dtk": round(max(onsets.values()), 3),
            "min_onset_dtk": round(min(onsets.values()), 3),
            "nol_onset": sum(1 for v in onsets.values() if v == 0.0)}
    shots, total, warnings, t_start = build_shots(rows, events, assets, neighbors)
    write_outputs(rows, events, shots, total, warnings, assets)
    print(verify(rows, events, shots, total, warnings))

if __name__ == "__main__":
    main()
