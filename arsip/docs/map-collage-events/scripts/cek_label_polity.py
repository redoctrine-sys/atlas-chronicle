#!/usr/bin/env python3
"""cek_label_polity.py — gerbang L16 rev. 2026-12-09 (Opus, review revisi Song v2;
L16 map-timeline §0).

Label wajib PER FRAME, bukan per naskah. Sebuah polity wajib berlabel di frame
bila (a) ia ada di `polity_aktif` shot itu, atau (b) sebuah pointer/marker/tag/
kartu yang tampil di frame itu menamainya atau berada di wilayahnya. Polity
yang hanya disebut VO tanpa (a)/(b) TIDAK wajib berlabel.

- Tetap wajib (19): ke-14 polity non-event aktif (Almohad, Champagne,
  Toulouse, Ghurid, HRE, Khmer, France, Hungary, Jerusalem, Papal, Pisa,
  Venice, Bulgaria, Western Xia) + Latin Empire, Nicaean Empire, Empire of
  Trebizond, Despotate of Epirus (overlay M1) + Kingdom of Scotland (marker
  Norham).
- Dibebaskan (7): Abbasid, Castile, Georgia, Poland, Sicily, Mongol Empire,
  England (alias diarahkan ke Angevin Empire) — disebut di frame TIDAK BOLEH
  membuat cek ini gagal.
- Polity lain yang disebut di frame (di luar 19/7) dilaporkan sebagai TERBUKA
  (L16 harfiah mewajibkan label; Opus belum memasukkannya ke daftar) — tidak
  menggagalkan, supaya gerbang ini tidak meluas diam-diam.

"Berlabel" = label base peta event (daftar EVENTS render script) + label
dinamis, bila ada manifestnya (env MC_LABEL_DINAMIS: berkas JSON berisi daftar
nama kanonik polity yang sudah punya label dinamis; bila berkas tidak ada,
dianggap belum ada label dinamis sama sekali).

Yang dihitung sebagai "disebut di frame": polity_aktif tiap shot; teks baris +
subtitle shot itu; judul/teks kartu panel; ticker; teks rel; label_layar;
lokasi marker (aktif + lampau); overlay M1 yang menyala di shot itu.
Field mesin shot plan (peta k, border_tampak, daftar tampil) TIDAK dihitung
sebagai disebut — polity yang hanya muncul di sana bukan GAGAL.

REVISI 2026-12-09 (Opus review ulang shot plan, Berat 1) — gerbang PER (shot, polity):
- Bila MC_LABEL_DINAMIS diset, berkas `label_dinamis_detail.json` (sebelah
  `label_dinamis.json`, atau env MC_LABEL_DINAMIS_DETAIL) WAJIB ada dan dibaca:
  (1) GAGAL bila `shot_plan_sha256` di manifest != sha256 shot_plan.json
      sekarang (manifest basi sesudah plan dibangun ulang);
  (2) tiap pasangan (shot, polity) wajib yang disebut di frame HARUS punya entri
      di manifest untuk shot itu (bukan sekadar nama ada di daftar global) —
      GAGAL bila tidak;
  (3) GAGAL bila ada entri tampil yang PUSATNYA di luar poligon 1204 polity itu
      (point-in-polygon di ruang px base, dihitung ULANG di sini dari
      cliopatria.geojson + sidecar proyeksi — tidak percaya flag manifest);
  (4) GAGAL bila `font_px_base` < 44 (Opus B2) atau geser > 0,5x tinggi huruf.
      REVISI 2026-12-12 (Opus review v10): geser >0,5x boleh LOLOS-PENGECUALIAN
      bila TIGA syarat terpenuhi sekaligus — (a) kotak label di centroid
      tertutup panel/kliping/kartu atau menyentuh tepi di semua frame kamera
      TENANG (CAM_KEYS) jendela tampil label itu (diverifikasi dari geometri
      builder per frame; frame bebas saat kamera bergerak dicatat, bukan
      pembatal — bukti asal: label baked alpha 0,00 di seluruh jendela); (b) jangkar berada di wash
      polity-nya sendiri (slug-nya wash aktif k>0 di semua shot tampil +
      titik-di-poligon); (c) kotak label tidak menyentuh wash polity lain
      (mask wash builder bila tersedia). Tanpa leader. Bila bukti tidak bisa
      diverifikasi (MC_PLAN tidak cocok / builder tidak tersedia) pengecualian
      TIDAK diberikan — tetap GAGAL. Kasus: Ayyubid S1 SH015-SH024 geser
      123,6 px. Uji negatif: centroid bebas tapi digeser -> GAGAL; jangkar di
      luar wash -> GAGAL.
  (5) entri M1 (Latin/Nicaea/Trebizond/Epirus) `tampil: false` = TERTUNDA
      (Opus B4: label M1 sembunyi sampai overlay M1 berpartisi dirender):
      dilaporkan terpisah, TIDAK menggagalkan kecuali env MC_M1_KETAT=1.
REVISI 2026-12-09 malam (gerbang animatic 3 menit; map-timeline §4 K4 + L16):
- K4 (Skipper 20:31–20:32, K4=B; vonis Opus 2026-12-09 atas delegasi Skipper) —
  nama lengkap HANYA bila kota senamanya tidak dikuasai polity itu (saat ini
  hanya Kingdom of Jerusalem -> WAJIB_NAMA_LENGKAP). BEBAS = polity yang boleh
  berlabel nama kota pendek (Venice/Pisa tanpa syarat; Toulouse bersyarat
  baris lembar fakta lf:K7 — Raymond VI menguasai Toulouse 1194–1222;
  Antioch/Tripoli/Trebizond/Nicaea tanpa syarat). GAGAL bila entri manifest
  TAMPIL berlabel selain nama lengkap (WAJIB) atau selain nama lengkap/nama
  pendek sah (BEBAS), atau label polity mana pun berbunyi nama kota saja.
  Entri tersembunyi (tampil:false) berteks salah dilaporkan sebagai catatan
  (akan GAGAL begitu ditampilkan), tidak menggagalkan. Label base (EVENTS
  render script) diperiksa juga lewat kunci EVENTS -> nama.
  "Nama lengkap" = nama kanonik L16/Cliopatria di skrip ini; lembar fakta
  produksi berbahasa Indonesia dan tidak memuat bentuk Inggris lengkapnya
  (dicatat di laporan gerbang 2026-12-09).
- TERTUNDA-RINTANGAN (Skipper 20:49): entri manifest `tampil:false` yang
  `tertunda`-nya memuat "RINTANGAN" (atau `status: TERTUNDA-RINTANGAN`)
  dilaporkan TERTUNDA-RINTANGAN, BUKAN GAGAL (seperti M1 B4).
- B1-META: keluaran mencetak shot_plan_sha256 + cakupan (seluruh plan);
  `--help` dan `--uji-negatif` (K4) tersedia; konfigurasi tetap lewat env.
REVISI 2026-12-12 malam (snapshot-aware, izin Skipper; usulan laporan plan
v3.6 S5/S7/S8):
- PIP per entri memakai poligon snapshot tahun entri itu, bukan terkunci
  1204. Field manifest: `snapshot` (tahun int), `polity_geo` (nama
  Cliopatria poligonnya, bila beda dari `polity`), `jenis` (`tokoh` untuk
  label tokoh). Tanpa `snapshot`: empat polity penerus M1 (Latin/Nicaea/
  Trebizond/Epirus, poligon Cliopatria mulai 1206, mask paket A 1206)
  baku 1206; polity lain baku 1204. `snapshot` eksplisit yang poligonnya
  tidak ada di tahun itu = GAGAL (mis. Latin snapshot 1204). Slug
  mongol-empire: PIP hanya bila `snapshot` eksplisit (1206/1241/1258/
  1279 per jendela wash); tanpa snapshot dilewati seperti lama (manifest
  lama belum berstempel tahun jendelanya) — builder/pasca-olah kini
  menstempelnya supaya PIP-nya nyata.
- Label tokoh (`jenis: tokoh`, mis. "Michael VIII, emperor of Nicaea"
  S8 SH018): WAJIB `snapshot` + `polity_geo` eksplisit; jangkar PIP
  terhadap poligon itu (Byzantine Empire 1279 = wash shot-nya). Tanpa
  kedua field itu GAGAL — nama tokoh tidak ditebak poligonnya. Label
  tokoh tidak memenuhi kewajiban L16 polity mana pun.
- Pengecualian sebutan sambil lalu (wash dipersempit, vonis Opus
  2026-12-12; kasus Kingdom of Jerusalem S7 SH022 "not Jerusalem"):
  pasangan wajib (shot, polity) berentri tampil:false TIDAK menggagalkan
  bila SEMUA terpenuhi — (a) plan `label_override[polity].
  tampil_false_shot` memuat shot itu dan `alasan`-nya memuat frasa
  "sebutan sambil lalu"; (b) polity itu bukan `polity_aktif` shot itu
  dan slug-nya bukan wash k>0 di shot itu; (c) sebutan di shot itu
  hanya dari teks VO/subtitle (bukan kartu panel/rel/marker/label
  layar/teks-panel). Tanpa deklarasi plan, atau polity aktif/wash,
  atau disebut kartu/marker = tetap GAGAL seperti lama. Dilaporkan
  sebagai pengecualian tersendiri, bukan M1 TERTUNDA.
Jalankan dari mana saja (default path absolut, bisa dioverride env):
  MC_PROD=~/workspace/produksi-1204 MC_WORK=~/workspace/map-collage \
  MC_LABEL_DINAMIS=~/workspace/map-collage/img/label_dinamis.json python3 <path>/cek_label_polity.py
Keluar 0 bila semua polity wajib L16 yang disebut di frame sudah berlabel
dan K4 lolos, 1 bila ada yang belum / gagal.
"""
import argparse
import hashlib
import json
import math
import os
import re
import sys
import unicodedata

PROD = os.environ.get("MC_PROD", os.path.join(os.getcwd(), "..", "produksi-1204"))
NASKAH = os.environ.get("MC_NASKAH", os.path.join(PROD, "naskah", "naskah-1204-v3.3-susun-ulang.md"))
SHOTPLAN = os.environ.get("MC_SHOTPLAN", os.path.join(PROD, "shot_plan.json"))
TEKS_PANEL = os.environ.get("MC_TEKS_PANEL", os.path.join(PROD, "teks-panel.json"))
RENDER = os.environ.get("MC_RENDER", os.path.join(PROD, "peta", "render_peta_dunia_1204_v4.py"))
LABEL_DINAMIS = os.environ.get("MC_LABEL_DINAMIS", "")
LABEL_DETAIL = os.environ.get("MC_LABEL_DINAMIS_DETAIL", "")
CLIOPATRIA = os.environ.get("MC_CLIOPATRIA", os.path.join(PROD, "peta", "cliopatria.geojson"))
WORK = os.environ.get("MC_WORK", os.getcwd())
PROJ_SIDECAR = os.environ.get("MC_PROJ", os.path.join(WORK, "img", "base4k.proj.json"))
M1_KETAT = os.environ.get("MC_M1_KETAT", "") == "1"
FONT_PX_MIN = 44
YEAR = 1204

# Kunci EVENTS render script -> nama polity Cliopatria yang digambar labelnya
# (data-peta.md §2: kedelapan polity ber-event cocok nama + point-in-polygon).
EVENTS_KEY2NAME = {
    "Byzantine": "Byzantine Empire",
    "Champa": "Chámpa",
    "Great Jin": "Great Jin",
    "Khwarezmid": "Khwarezmid Empire",
    "Sena": "Sena Dynasty",
    "Angevin": "Angevin Empire",
    "Ayyubid": "Ayyubid Sultanate",
    "Song": "Southern Song",
}

# L16 rev. 2026-12-09 — 19 tetap wajib (nama kanonik).
WAJIB_19 = {
    "Almohad Caliphate", "County of Champagne", "County of Toulouse",
    "Ghurid Dynasty", "Holy Roman Empire", "Khmer Empire",
    "Kingdom of France", "Kingdom of Hungary", "Kingdom of Jerusalem",
    "Papal States", "Republic of Pisa", "Republic of Venice",
    "Second Bulgarian Empire", "Western Xia",
    "Latin Empire", "Nicaean Empire", "Empire of Trebizond",
    "Despotate of Epirus", "Kingdom of Scotland",
}

# L16 rev. 2026-12-09 — 7 dibebaskan (disebut di frame pun tidak menggagalkan).
BEBAS_7 = {
    "Abbasid Caliphate", "Kingdom of Castile", "Kingdom of Georgia",
    "Kingdom of Poland", "Kingdom of Sicily", "Mongol Empire",
    "Kingdom of England",
}

# Polity pecahan Bizantium yang tampil lewat overlay M1 (tanpa poligon sendiri
# di snapshot 1204; L16: dilabel lewat overlay-nya). Poligon Cliopatria-nya
# mulai 1206 (mask paket A 1206) — PIP label tampilnya snapshot 1206.
M1_POLITY = {"Latin Empire", "Nicaean Empire", "Empire of Trebizond", "Despotate of Epirus"}

# Snapshot baku per polity bila entri manifest tidak menyatakan `snapshot`
# (2026-12-12): penerus M1 = 1206; semua polity lain = YEAR (1204).
SNAPSHOT_BAKU = {p: 1206 for p in M1_POLITY}

# Kanonik -> alias (huruf kecil; dicocokkan batas kata, case-insensitive).
# Kota/tempat dipetakan ke polity yang menaunginya di 1204 (bukan polity sendiri).
# Tambahan rev. 2026-12-09 (Opus B1): "norham" -> Scotland, "arta" -> Epirus.
ALIAS = {
    "Southern Song": ["southern song", "song china", "song dynasty", "song"],
    "Great Jin": ["great jin", "jin"],
    "Byzantine Empire": ["byzantine empire", "byzantium", "byzantine"],
    "Angevin Empire": ["angevin empire", "angevin", "normandy", "rouen"],
    "Ayyubid Sultanate": ["ayyubid sultanate", "ayyubid", "egypt", "fustat", "cairo"],
    "Khwarezmid Empire": ["khwarezmid empire", "khwarezmid", "khwarazmian", "khwarezm", "andkhud", "oxus"],
    "Sena Dynasty": ["sena dynasty", "sena", "bengal", "nadia"],
    "Chámpa": ["champa", "chàmpa"],
    "Republic of Venice": ["republic of venice", "venice"],
    "Kingdom of France": ["kingdom of france", "france", "paris"],
    "Kingdom of England": ["kingdom of england", "england", "london"],
    "Holy Roman Empire": ["holy roman empire"],
    "Kingdom of Jerusalem": ["kingdom of jerusalem", "jerusalem"],
    "Kingdom of Hungary": ["kingdom of hungary", "hungary"],
    "Kingdom of Sicily": ["kingdom of sicily", "sicily"],
    "Kingdom of Georgia": ["kingdom of georgia", "georgia"],
    "Sultanate of Rum": ["sultanate of rum", "rum"],
    "Second Bulgarian Empire": ["second bulgarian empire", "bulgaria"],
    "Latin Empire": ["latin empire"],
    "Ghurid Dynasty": ["ghurid dynasty", "ghurid", "delhi", "lahore"],
    "Western Xia": ["western xia"],
    "Kingdom of Dali": ["kingdom of dali", "dali"],
    "Goryeo": ["goryeo"],
    "Almohad Caliphate": ["almohad caliphate", "almohad"],
    "Abbasid Caliphate": ["abbasid caliphate", "abbasid", "baghdad"],
    "Papal States": ["papal states", "rome"],
    "County of Toulouse": ["county of toulouse", "toulouse"],
    "County of Champagne": ["county of champagne", "champagne"],
    "Republic of Pisa": ["republic of pisa", "pisa"],
    "Republic of Genoa": ["republic of genoa", "genoa"],
    "Kingdom of Denmark": ["kingdom of denmark", "denmark"],
    "Kingdom of Norway": ["kingdom of norway", "norway"],
    "Kingdom of Sweden": ["kingdom of sweden", "sweden"],
    "Kingdom of Scotland": ["kingdom of scotland", "scotland", "norham"],
    "Kingdom of Castile": ["kingdom of castile", "castile"],
    "Kingdom of Aragon": ["kingdom of aragon", "aragon"],
    "Kingdom of Portugal": ["kingdom of portugal", "portugal"],
    "Khmer Empire": ["khmer empire", "khmer"],
    "Pagan Kingdom": ["pagan kingdom", "pagan"],
    "Mongol Empire": ["mongol empire", "mongol"],
    "Kievan Rus'": ["kievan rus", "kiev"],
    "Nicaean Empire": ["nicaean empire", "nicaea"],
    "Empire of Trebizond": ["empire of trebizond", "trebizond"],
    "Despotate of Epirus": ["despotate of epirus", "epirus", "arta"],
    "Duchy of Normandy": ["duchy of normandy"],
    "Kingdom of Poland": ["kingdom of poland", "poland"],
    "Principality of Antioch": ["principality of antioch", "antioch"],
    "County of Tripoli": ["county of tripoli", "tripoli"],
}

# K4 (map-timeline §4, Skipper 2026-12-09 20:31–20:32, K4=B; vonis Opus
# 2026-12-09 atas delegasi Skipper): nama lengkap HANYA bila kota senamanya
# tidak dikuasai polity itu — saat ini hanya Kingdom of Jerusalem.
# BEBAS = polity yang boleh berlabel nama kota pendek; nilai = (nama pendek,
# id baris lembar fakta yang membuktikan penguasaan kota itu, atau None bila
# tanpa syarat).
WAJIB_NAMA_LENGKAP = {"Kingdom of Jerusalem": "Kingdom of Jerusalem"}
BEBAS = {
    "Republic of Venice": ("Venice", None),
    "Republic of Pisa": ("Pisa", None),
    "County of Toulouse": ("Toulouse", "lf:K7"),  # lembar-fakta.md K7: Raymond VI 1194–1222
    "Principality of Antioch": ("Antioch", None),
    "County of Tripoli": ("Tripoli", None),
    "Empire of Trebizond": ("Trebizond", None),
    "Nicaean Empire": ("Nicaea", None),
}
_KOTA = None  # dibangun malas di cek_k4 (norm didefinisikan di bawah)


def _kota_map():
    global _KOTA
    if _KOTA is None:
        _KOTA = {norm(v[0]): k for k, v in BEBAS.items()}
        _KOTA[norm("Jerusalem")] = "Kingdom of Jerusalem"
    return _KOTA


def cek_k4(entri, events_names=()):
    """K4: kembalikan (gagal, catatan, jumlah_diperiksa).
    entri = daftar entri manifest {shot, polity, label, tampil}."""
    gagal, catat, n = [], [], 0
    salah = {}
    kota_n = _kota_map()
    for e in entri:
        pol, lab = e.get("polity", ""), str(e.get("label", ""))
        n += 1
        alasan = None
        if pol in WAJIB_NAMA_LENGKAP:
            if norm(lab) != norm(WAJIB_NAMA_LENGKAP[pol]):
                alasan = (f'polity "{pol}" berlabel "{lab}" '
                          f'(wajib nama lengkap "{WAJIB_NAMA_LENGKAP[pol]}")')
        elif pol in BEBAS:
            pendek, _lf = BEBAS[pol]
            if norm(lab) not in (norm(pendek), norm(pol)):
                alasan = (f'polity "{pol}" berlabel "{lab}" (bukan nama lengkap "{pol}" '
                          f'maupun nama pendek sah "{pendek}")')
        elif norm(lab) in kota_n:
            p2 = kota_n[norm(lab)]
            alasan = f'label "{lab}" = nama kota saja (polity {pol}; nama lengkap bila itu {p2}: "{p2}")'
        if alasan:
            key = (alasan, bool(e.get("tampil", True)))
            salah.setdefault(key, []).append(e.get("shot", "?"))
    for (alasan, tampil), shots in sorted(salah.items()):
        ids = sorted(set(shots))
        teks = f"{alasan} — {len(ids)} shot: {', '.join(ids[:8])}{'…' if len(ids) > 8 else ''}"
        (gagal if tampil else catat).append(teks if tampil else teks + " [tersembunyi tampil:false — GAGAL begitu ditampilkan]")
    for nm in events_names:
        n += 1
        if norm(nm) in kota_n:
            gagal.append(f'label base EVENTS "{nm}" = nama kota saja')
    return gagal, catat, n


def tertunda_rintangan(e):
    """Entri TERTUNDA-RINTANGAN (Skipper 2026-12-09 20:49): tersembunyi karena tak ada posisi lolos."""
    if e.get("tampil", True):
        return False
    return "RINTANGAN" in str(e.get("tertunda", "")).upper() or str(e.get("status", "")).upper() == "TERTUNDA-RINTANGAN"


# Kunci string di shot plan yang tampil di layar (narasi/subtitle/kartu/rel/label).
KUNCI_LAYAR = {"teks", "judul", "ticker", "label_layar", "lokasi"}


def norm(s):
    """Normalisasi untuk perbandingan: huruf kecil, tanpa aksen."""
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return s.lower().strip()


def slug2name(slug):
    """'southern-song' -> 'Southern Song' (kecuali ada di ALIAS)."""
    if norm(slug) == "kingdom-of-alba":
        # Marker Norham -> kingdom-of-alba; L16: label bertuliskan "Scotland".
        return "Kingdom of Scotland"
    title = slug.replace("-", " ").title()
    for kanonik in ALIAS:
        if norm(kanonik) == norm(title):
            return kanonik
    if norm(title) == "champa":
        return "Chámpa"
    return title


def label_berlabel():
    """Daftar polity berlabel: parse kunci EVENTS dari render script."""
    try:
        src = open(RENDER, encoding="utf-8").read()
    except OSError as e:
        print(f"PERINGATAN: render script tidak terbaca ({e}) — pakai daftar baku 8.")
        return set(EVENTS_KEY2NAME.values())
    m = re.search(r"EVENTS = \[(.*?)\n\]", src, re.S)
    if not m:
        print("PERINGATAN: blok EVENTS tidak ditemukan — pakai daftar baku 8.")
        return set(EVENTS_KEY2NAME.values())
    keys = re.findall(r'\(\s*"([^"]+)"', m.group(1))
    return {EVENTS_KEY2NAME.get(k, k) for k in keys}


def label_dinamis():
    """Daftar polity berlabel dinamis dari manifest (env MC_LABEL_DINAMIS).

    Berkas JSON berisi daftar nama kanonik; bila env kosong / berkas tidak
    ada, dianggap belum ada label dinamis sama sekali.
    """
    if not LABEL_DINAMIS:
        return set()
    try:
        data = json.load(open(LABEL_DINAMIS, encoding="utf-8"))
        return {str(n) for n in data} if isinstance(data, list) else set()
    except (OSError, ValueError) as e:
        print(f"PERINGATAN: manifest label dinamis tidak terbaca ({e}) — dianggap kosong.")
        return set()


def cari_alias(teks, sumber, shot_id, disebut):
    """Cocokkan semua alias di satu teks; catat kanonik -> {(shot_id, sumber)}."""
    for kanonik, aliases in ALIAS.items():
        for a in aliases:
            if re.search(r"\b" + re.escape(a) + r"\b", teks, re.I):
                disebut.setdefault(kanonik, set()).add((shot_id, sumber))
                break


def kumpulkan_layar(sh):
    """Ambil semua string layar dari satu shot (tanpa polity_aktif)."""
    out = []
    stack = [(sh, "shot")]
    while stack:
        o, path = stack.pop()
        if isinstance(o, dict):
            for k, v in o.items():
                if k == "polity_aktif":
                    continue
                elif k in KUNCI_LAYAR and isinstance(v, str):
                    out.append((path + "." + k, v))
                elif k in KUNCI_LAYAR and isinstance(v, list):
                    for i, item in enumerate(v):
                        if isinstance(item, str):
                            out.append((f"{path}.{k}[{i}]", item))
                        else:
                            stack.append((item, f"{path}.{k}[{i}]"))
                else:
                    stack.append((v, path + "." + k))
        elif isinstance(o, list):
            for i, v in enumerate(o):
                stack.append((v, f"{path}[{i}]"))
    return out


def _proj_base(lon, lat, sc):
    a = min(abs(lat), 90.0)
    i = min(int(a // 5), 17)
    f = (a - i * 5) / 5.0
    rx = sc["RX"][i] * (1 - f) + sc["RX"][i + 1] * f
    ry = sc["RY"][i] * (1 - f) + sc["RY"][i + 1] * f
    x = sc["cx"] + 0.8487 * math.radians(lon) * rx * sc["SCALE_base"]
    y = sc["cy"] - 1.3523 * ry * sc["SCALE_base"] * (1 if lat >= 0 else -1)
    return x, y


def _poligon_px(nama_geo, geo, sc, tahun=YEAR):
    out = []
    for f in geo["features"]:
        pr = f["properties"]
        if pr["Name"] != nama_geo or nama_geo.startswith("("):
            continue
        if not (pr["FromYear"] <= tahun <= pr["ToYear"]):
            continue
        g = f["geometry"]
        polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        for poly in polys:
            out.append([[_proj_base(lo, la, sc) for lo, la in ring] for ring in poly])
    return out


def _pip_px(x, y, pp):
    inside = False
    for poly in pp:
        for ring in poly:
            n = len(ring)
            j = n - 1
            for i in range(n):
                xi, yi = ring[i]
                xj, yj = ring[j]
                if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi) + xi):
                    inside = not inside
                j = i
    return inside


def snapshot_entri(e):
    """(tahun, eksplisit) snapshot PIP entri manifest. Tahun None = PIP
    dilewati (slug mongol-empire tanpa snapshot eksplisit, manifest lama)."""
    if e.get("snapshot") is not None:
        return e["snapshot"], True
    if e.get("slug") == "mongol-empire":
        return None, False
    return SNAPSHOT_BAKU.get(e.get("polity"), YEAR), False


def polity_geo_entri(e):
    """Nama Cliopatria poligon entri: `polity_geo` eksplisit menang;
    Scotland -> Kingdom of Alba; selain itu nama polity itu sendiri."""
    if e.get("polity_geo"):
        return e["polity_geo"]
    nama = e.get("polity", "")
    return "Kingdom of Alba" if nama == "Kingdom of Scotland" else nama


def cek_pip_entri(e, geo, sc, cache):
    """PIP snapshot-aware satu entri tampil. Kembalikan string GAGAL atau
    None bila lolos/dilewati sah. Cache kunci (nama_geo, tahun)."""
    sid, nama = e.get("shot", "?"), e.get("polity", "?")
    jenis = e.get("jenis")
    if jenis not in (None, "polity", "tokoh"):
        return f"{sid} {nama}: jenis label {jenis!r} tidak dikenal (polity/tokoh)"
    if jenis == "tokoh" and (e.get("snapshot") is None or not e.get("polity_geo")):
        return (f"{sid} {nama}: label tokoh wajib field snapshot + polity_geo "
                "eksplisit (poligon tokoh tidak ditebak)")
    tahun, _eksplisit = snapshot_entri(e)
    if tahun is None:
        return None  # mongol-empire manifest lama tanpa stempel snapshot
    if not isinstance(tahun, int) or isinstance(tahun, bool):
        return f"{sid} {nama}: snapshot {tahun!r} bukan tahun int"
    nama_geo = polity_geo_entri(e)
    kunci = (nama_geo, tahun)
    if kunci not in cache:
        cache[kunci] = _poligon_px(nama_geo, geo, sc, tahun)
    pp = cache[kunci]
    if not pp:
        return f"{sid} {nama}: poligon {tahun} {nama_geo!r} tidak ditemukan di cliopatria"
    if e.get("x") is None or e.get("y") is None:
        return f"{sid} {nama}: entri tampil tanpa x/y jangkar"
    if not _pip_px(e["x"], e["y"], pp):
        return (f"{sid} {nama}: jangkar ({e['x']},{e['y']}) DI LUAR poligon "
                f"{nama_geo} snapshot {tahun}")
    return None


def vonis_sambil_lalu(deklarasi_plan, polity_aktif, wash_k_slug, sumber_sebutan):
    """Pengecualian sebutan sambil lalu (2026-12-12). deklarasi_plan =
    label_override polity itu di plan (atau None); sumber_sebutan = daftar
    sumber sebutan polity itu di shot itu. Kembalikan (lolos, [kurang])."""
    kurang = []
    ov = deklarasi_plan or {}
    if ov.get("_shot_dideklarasikan") is not True:
        kurang.append("plan label_override.tampil_false_shot tidak mendeklarasikan shot ini")
    if "sebutan sambil lalu" not in str(ov.get("alasan", "")).lower():
        kurang.append('alasan label_override tidak memuat frasa "sebutan sambil lalu"')
    if polity_aktif:
        kurang.append("polity itu polity_aktif shot ini (subjek, bukan sambil lalu)")
    if wash_k_slug and wash_k_slug > 0:
        kurang.append(f"slug polity itu wash aktif k={wash_k_slug} di shot ini")
    non_vo = [s for s in sumber_sebutan
              if not (s == "shot.teks" or s.startswith("shot.subtitle"))]
    if non_vo:
        kurang.append(f"disebut bukan hanya VO/subtitle: {', '.join(sorted(set(non_vo)))}")
    if not sumber_sebutan:
        kurang.append("tidak ada sebutan tercatat di shot ini")
    return (not kurang), kurang


def uji_negatif_snapshot():
    """Uji negatif snapshot/tokoh/sambil-lalu (wajib tertangkap) + kontrol
    positif, atas geo sintetis kecil (cepat, tanpa cliopatria penuh)."""
    sc = {"RX": [1.0] * 19, "RY": [k * 5 / 90 for k in range(19)],
          "cx": 0.0, "cy": 0.0, "SCALE_base": 100.0}
    # Kotak lon 20..30, lat 35..45; hanya ada snapshot 1206-1209.
    ring = [[20, 35], [30, 35], [30, 45], [20, 45], [20, 35]]
    geo = {"features": [{"properties": {"Name": "Latin Empire",
                                         "FromYear": 1206, "ToYear": 1209},
                          "geometry": {"type": "Polygon",
                                       "coordinates": [ring]}}]}
    x_dalam, y_dalam = _proj_base(25, 40, sc)
    x_luar, y_luar = _proj_base(0, 0, sc)
    dasar = {"shot": "UJI", "polity": "Latin Empire", "slug": "latin-empire",
             "label": "Latin Empire", "tampil": True,
             "x": x_dalam, "y": y_dalam}
    kasus_pip = [
        ("penerus tanpa snapshot -> baku 1206, jangkar di dalam",
         dict(dasar), True),
        ("penerus snapshot eksplisit 1204 (poligon belum ada)",
         dict(dasar, snapshot=1204), False),
        ("penerus snapshot 1206, jangkar di luar poligon",
         dict(dasar, snapshot=1206, x=x_luar, y=y_luar), False),
        ("tokoh tanpa snapshot+polity_geo",
         dict(dasar, polity="Michael VIII, emperor of Nicaea",
              slug="byzantine-empire", jenis="tokoh"), False),
        ("tokoh snapshot+polity_geo benar, jangkar di dalam",
         dict(dasar, polity="Michael VIII, emperor of Nicaea",
              slug="byzantine-empire", jenis="tokoh", snapshot=1206,
              polity_geo="Latin Empire"), True),
        ("jenis label tidak dikenal",
         dict(dasar, jenis="bintang"), False),
        ("mongol snapshot eksplisit tahun tanpa poligon",
         dict(dasar, polity="Mongol Empire", slug="mongol-empire",
              snapshot=1204), False),
    ]
    ok = True
    for nama_kasus, entri, harap_lolos in kasus_pip:
        gagal = cek_pip_entri(entri, geo, sc, {})
        benar = (gagal is None) == harap_lolos
        ok &= benar
        print(f"Uji negatif snapshot: {nama_kasus} -> "
              f"{'LOLOS' if gagal is None else 'GAGAL'} (harap "
              f"{'LOLOS' if harap_lolos else 'GAGAL'})"
              + (f" — {gagal}" if gagal else "")
              + ("" if benar else "  <-- GERBANG RUSAK"))
    ov_benar = {"_shot_dideklarasikan": True,
                "alasan": "sebutan sambil lalu V197"}
    kasus_sl = [
        ("sambil lalu deklarasi plan + hanya VO", (ov_benar, False, 0,
         ["shot.teks", "shot.subtitle.cues[0].teks[0]"]), True),
        ("sambil lalu tanpa deklarasi plan", (None, False, 0,
         ["shot.teks"]), False),
        ("sambil lalu alasan tanpa frasa penanda",
         ({"_shot_dideklarasikan": True, "alasan": "spec tertutup panel"},
          False, 0, ["shot.teks"]), False),
        ("sambil lalu tetapi polity_aktif", (ov_benar, True, 0,
         ["shot.teks"]), False),
        ("sambil lalu tetapi wash aktif", (ov_benar, False, 1,
         ["shot.teks"]), False),
        ("sambil lalu tetapi disebut kartu panel", (ov_benar, False, 0,
         ["shot.teks", "shot.event.panel.teks"]), False),
    ]
    for nama_kasus, arg, harap_lolos in kasus_sl:
        lolos, kurang = vonis_sambil_lalu(*arg)
        benar = lolos == harap_lolos
        ok &= benar
        print(f"Uji negatif sambil lalu: {nama_kasus} -> "
              f"{'LOLOS-PENGECUALIAN' if lolos else 'GAGAL'} (harap "
              f"{'LOLOS-PENGECUALIAN' if harap_lolos else 'GAGAL'})"
              + (f" — {'; '.join(kurang)}" if kurang else "")
              + ("" if benar else "  <-- GERBANG RUSAK"))
    return ok


def vonis_pengecualian_geser(centroid_tertutup_semua, jangkar_di_wash, kotak_kena_wash_lain):
    """Aturan LOLOS-PENGECUALIAN (Opus review v10, 2026-12-12): geser >0,5x
    tinggi huruf lolos hanya bila ketiga syarat terpenuhi. Kembalikan
    (lolos, [syarat yang tidak terpenuhi])."""
    kurang = []
    if not centroid_tertutup_semua:
        kurang.append('(a) centroid tidak tertutup di seluruh jendela tampil')
    if not jangkar_di_wash:
        kurang.append('(b) jangkar tidak berada di wash polity sendiri')
    if kotak_kena_wash_lain:
        kurang.append('(c) kotak label menyentuh wash polity lain')
    return (not kurang), kurang


def uji_negatif_pengecualian():
    """Dua uji negatif pengecualian geser (wajib GAGAL) + kontrol positif."""
    kasus = [
        ('centroid bebas tetapi label digeser >0,5x', (False, True, False), False),
        ('jangkar di luar wash sendiri', (True, False, False), False),
        ('kotak label menyentuh wash polity lain', (True, True, True), False),
        ('kontrol positif Ayyubid (3 syarat terpenuhi)', (True, True, False), True),
    ]
    ok = True
    for nama, arg, harap in kasus:
        lolos, kurang = vonis_pengecualian_geser(*arg)
        benar = lolos == harap
        ok &= benar
        print(f"Uji negatif pengecualian geser: {nama} -> "
              f"{'LOLOS-PENGECUALIAN' if lolos else 'GAGAL'} (harap "
              f"{'LOLOS-PENGECUALIAN' if harap else 'GAGAL'})"
              + (f" — {'; '.join(kurang)}" if kurang else '')
              + ('' if benar else '  <-- GERBANG RUSAK'))
    return ok


def _verifikasi_pengecualian(nama, entri_list, det, shotplan_path, geo, sc):
    """Verifikasi 3 syarat pengecualian untuk satu polity (entri tampil
    berurutan). Kembalikan (lolos, [bukti], [masalah]). Bukti (a) dari
    geometri builder per frame; tanpa builder/env cocok -> masalah."""
    bukti, masalah = [], []
    plan = json.load(open(shotplan_path, encoding="utf-8"))
    shots = {s["id"]: s for s in plan.get("shots", [])}
    slug = entri_list[0].get("slug")
    if not slug:
        for s in shots.values():
            for sl in (s.get("mt") or {}).get("k") or {}:
                if slug2name(sl) == nama:
                    slug = sl
    # (b) wash sendiri aktif di semua shot tampil + jangkar titik-di-poligon
    # (snapshot entri itu: penerus M1 1206, bukan terkunci 1204)
    nama_geo = polity_geo_entri(entri_list[0])
    tahun_snap, _ = snapshot_entri(entri_list[0])
    pp = _poligon_px(nama_geo, geo, sc, tahun_snap or YEAR)
    jangkar_di_wash = True
    for e in entri_list:
        k = ((shots.get(e["shot"], {}).get("mt") or {}).get("k") or {})
        if not slug or k.get(slug, 0) <= 0:
            jangkar_di_wash = False
            masalah.append(f"(b) {e['shot']}: slug {slug!r} bukan wash aktif k>0 (k={k})")
        if pp and not _pip_px(e["x"], e["y"], pp):
            jangkar_di_wash = False
            masalah.append(f"(b) {e['shot']}: jangkar ({e['x']:.0f},{e['y']:.0f}) di luar poligon {nama}")
    if jangkar_di_wash:
        bukti.append(f"(b) jangkar di wash sendiri: slug {slug} k>0 di "
                     f"{len(entri_list)} shot tampil + titik-di-poligon {nama}")
    # (c) kotak label vs wash polity lain
    lain = set()
    for e in entri_list:
        k = ((shots.get(e["shot"], {}).get("mt") or {}).get("k") or {})
        lain |= {sl for sl, v in k.items() if v > 0 and sl != slug}
    kotak_kena = False
    # (a) centroid tertutup seluruh jendela — butuh builder
    centroid_tertutup = False
    mc_plan = os.environ.get("MC_PLAN", "")
    if not mc_plan or os.path.abspath(mc_plan) != os.path.abspath(shotplan_path):
        masalah.append("(a) tidak bisa diverifikasi: MC_PLAN tidak menunjuk plan ini "
                       f"(MC_PLAN={mc_plan!r}) — pengecualian tidak diberikan")
        if lain:
            masalah.append(f"(c) tidak bisa diverifikasi tanpa builder: wash lain aktif {sorted(lain)}")
        else:
            bukti.append("(c) tidak ada wash polity lain yang aktif di jendela tampil")
        lolos, kurang = vonis_pengecualian_geser(False, jangkar_di_wash, kotak_kena)
        return False, bukti, masalah + kurang
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import cek_leader as CL
        mesin = CL.Mesin("anim_3menit", shotplan_path)
        B, AK = mesin.B, mesin.AK
    except Exception as ex:
        masalah.append(f"(a) builder tidak bisa dimuat untuk verifikasi centroid: {ex}")
        return False, bukti, masalah
    # (c) lewat mask wash builder
    font_px = det.get("font_px_base", 44)
    char_w = det.get("char_w_px_base", 22.9)
    for e in entri_list:
        w = len(e["label"]) * char_w
        box = [e["x"] - w / 2, e["y"] - font_px / 2, e["x"] + w / 2, e["y"] + font_px / 2]
        if lain and B._box_kena_wash(box, sorted(lain)):
            kotak_kena = True
            masalah.append(f"(c) {e['shot']}: kotak label menyentuh wash {sorted(lain)}")
    if not kotak_kena:
        bukti.append(f"(c) kotak label tidak menyentuh wash polity lain "
                     f"(wash lain aktif: {sorted(lain) if lain else 'tidak ada'}; mask builder)")
    # (a) per frame: kotak label DI CENTROID tertutup panel/kliping/kartu
    # atau menyentuh tepi di semua frame kamera TENANG (CAM_KEYS) jendela
    # tampil. Titik centroid saja tidak cukup (kasus Ayyubid: titik 5 px di
    # luar kotak kliping, kotak labelnya tertutup); frame bebas saat kamera
    # bergerak dicatat sebagai bukti, bukan pembatal (label baked alpha 0,00
    # di seluruh jendela adalah bukti asal Opus v10).
    bebas_tenang, bebas_bergerak = [], 0
    n_frame = n_tenang = 0
    for e in entri_list:
        sh = shots[e["shot"]]
        cx, cy = e.get("x_centroid"), e.get("y_centroid")
        if cx is None:
            masalah.append(f"(a) {e['shot']}: manifest tanpa x_centroid/y_centroid")
            continue
        spec_c = {"x": cx, "y": cy, "label": e["label"]}
        fi = int(round(sh["t_mulai_s"] * mesin.FPS))
        fi_akhir = int(round(sh["t_selesai_s"] * mesin.FPS))
        while fi < fi_akhir:
            t = fi / mesin.FPS
            cam, shot_b = B._cam_frame(t)
            rect = AK.dyn_screen_rect(cam, spec_c, pad=0)
            n_frame += 1
            bergerak = any(t0 <= t < t1 and (z0, x0, y0) != (z1, x1, y1)
                           for (t0, z0, x0, y0), (t1, z1, x1, y1)
                           in zip(B.CAM_KEYS, B.CAM_KEYS[1:]))
            tertutup = (rect[0] < 16 or rect[1] < 16 or rect[2] > 1120 or rect[3] > 623)
            if not tertutup:
                boxes = []
                try:
                    cur, t_in, t_out = B.card_at(t)
                    im = B.CARDS.get(cur)
                    if im is not None and im.width > 1 and t >= t_in:
                        s_c, _a = AK.piece_env(t, t_in, t_out if t_out < B.T_END else None)
                        boxes.append(B._vis_box_layar(14, 10, AK.vis_bbox(im),
                                                      im.width, im.height, s_c))
                except Exception:
                    pass
                mk = ((shot_b.get("mt") or {}).get("marker") or [{}])[0].get("lokasi")
                for pp_ in getattr(B, "PANELS", []) or []:
                    if B.panel_state(pp_, t) is not None:
                        boxes += B._panel_vis_boxes(pp_, t, cam, mk)
                tertutup = any(not (rect[2] <= bb[0] or bb[2] <= rect[0]
                                    or rect[3] <= bb[1] or bb[3] <= rect[1])
                               for bb in boxes)
            if not bergerak:
                n_tenang += 1
                if not tertutup:
                    bebas_tenang.append((e["shot"], fi, round(t, 2)))
            elif not tertutup:
                bebas_bergerak += 1
            fi += 1
    centroid_tertutup = not bebas_tenang and n_tenang > 0
    if centroid_tertutup:
        bukti.append(f"(a) kotak label di centroid tertutup panel/kliping/kartu atau tepi "
                     f"di semua {n_tenang} frame kamera tenang jendela tampil "
                     f"({n_frame} frame total; {bebas_bergerak} frame bebas hanya saat kamera bergerak)")
    else:
        masalah.append(f"(a) kotak label di centroid BEBAS di {len(bebas_tenang)} frame "
                       f"kamera tenang, mis. {bebas_tenang[:5]}")
    lolos, kurang = vonis_pengecualian_geser(centroid_tertutup, jangkar_di_wash, kotak_kena)
    return lolos, bukti, masalah + [k for k in kurang if k not in masalah]


def cek_manifest_per_shot(disebut, shotplan_path):
    """Gerbang per (shot, polity) atas label_dinamis_detail.json (lihat docstring).
    Return dict: gagal, tertunda_m1, sambil_lalu [(shot, polity)],
    tersembunyi_lain, pengecualian (geser lolos)."""
    gagal = []
    hasil = {"gagal": gagal, "tertunda_m1": 0, "sambil_lalu": [],
             "tersembunyi_lain": 0, "pengecualian": []}
    detail_path = LABEL_DETAIL or os.path.join(os.path.dirname(LABEL_DINAMIS), "label_dinamis_detail.json")
    try:
        det = json.load(open(detail_path, encoding="utf-8"))
    except (OSError, ValueError) as e:
        gagal.append(f"label_dinamis_detail.json tidak terbaca ({detail_path}: {e}) — gerbang per (shot, polity) tidak bisa jalan")
        return hasil
    # (1) hash plan
    sha_plan = hashlib.sha256(open(shotplan_path, "rb").read()).hexdigest()
    sha_man = det.get("shot_plan_sha256")
    if sha_man != sha_plan:
        gagal.append(f"manifest BASI: shot_plan_sha256 manifest={str(sha_man)[:12]}… != plan sekarang={sha_plan[:12]}… "
                     "(jalankan ulang bangun_manifest_label.py sesudah plan dibangun ulang)")
    # (4) font + geser
    font_px = det.get("font_px_base", 0)
    if font_px < FONT_PX_MIN:
        gagal.append(f"font_px_base {font_px} < {FONT_PX_MIN} (Opus B2: em 13 px @720p)")
    entri = {}
    for e in det.get("entri", []):
        kunci = (e["shot"], e["polity"])
        if kunci in entri:
            gagal.append(f"entri manifest GANDA {kunci[0]}/{kunci[1]} — satu pasangan (shot, polity) satu entri")
        entri[kunci] = e
    # (4b) geser >0,5x: kandidat LOLOS-PENGECUALIAN per polity (2026-12-12),
    # diverifikasi sesudah geo/sidecar terbaca di bawah.
    kandidat_geser = {}
    for e in entri.values():
        g = e.get("digeser_px")
        if g and math.hypot(g["dx_px"], g["dy_px"]) > 0.5 * font_px + 0.2 and e.get("tampil", True):
            kandidat_geser.setdefault(e["polity"], []).append(e)
    # (2) tiap pasangan wajib (shot, polity). Entri tampil:false dibagi:
    # M1 TERTUNDA (B4), pengecualian sebutan sambil lalu (deklarasi plan
    # label_override + bukan polity_aktif/wash + sebutan hanya VO), dan
    # tersembunyi lain (perilaku lama: dilaporkan, global yang menilai).
    try:
        plan = json.load(open(shotplan_path, encoding="utf-8"))
    except (OSError, ValueError):
        plan = {}
    shots_plan = {s.get("id"): s for s in plan.get("shots", [])}
    label_override = plan.get("label_override") or {}
    tanpa_entri = []
    for n in sorted(WAJIB_19, key=norm):
        for sid in sorted({sid for sid, _ in disebut.get(n, set())}):
            e = entri.get((sid, n))
            if e is None:
                tanpa_entri.append((sid, n))
            elif not e.get("tampil", True):
                ov = dict(label_override.get(n) or {})
                ov["_shot_dideklarasikan"] = sid in (ov.get("tampil_false_shot") or [])
                mt = (shots_plan.get(sid) or {}).get("mt") or {}
                slug = e.get("slug")
                lolos_sl, _kurang = vonis_sambil_lalu(
                    ov,
                    slug in (mt.get("polity_aktif") or []),
                    (mt.get("k") or {}).get(slug, 0),
                    [sumber for s_, sumber in disebut.get(n, set()) if s_ == sid])
                if lolos_sl:
                    hasil["sambil_lalu"].append((sid, n))
                elif ov["_shot_dideklarasikan"] and "sebutan sambil lalu" in str(ov.get("alasan", "")).lower():
                    gagal.append(f"{sid} {n}: pengecualian sebutan sambil lalu GAGAL — "
                                 + "; ".join(_kurang))
                elif n in M1_POLITY:
                    hasil["tertunda_m1"] += 1
                else:
                    hasil["tersembunyi_lain"] += 1
    if tanpa_entri:
        contoh = ", ".join(f"{a}/{b}" for a, b in tanpa_entri[:6])
        gagal.append(f"{len(tanpa_entri)} pasangan (shot, polity) wajib TANPA entri manifest: {contoh}"
                     f"{'…' if len(tanpa_entri) > 6 else ''}")
    # (3) pusat di dalam poligon (dihitung ulang, independen dari flag manifest)
    try:
        geo = json.load(open(CLIOPATRIA, encoding="utf-8"))
        sc = json.load(open(PROJ_SIDECAR, encoding="utf-8"))
    except (OSError, ValueError) as ex:
        gagal.append(f"cliopatria/sidecar proyeksi tidak terbaca ({ex}) — cek pusat-di-poligon tidak bisa jalan")
        for nama, lst in sorted(kandidat_geser.items()):
            gagal.append(f"{nama}: geser >0,5x tinggi huruf di {len(lst)} shot — pengecualian tidak bisa diverifikasi (geo/sidecar)")
        return hasil
    # (3) PIP snapshot-aware: poligon tahun entri itu (penerus 1206,
    # tokoh snapshot+polity_geo eksplisit, mongol snapshot eksplisit).
    cache = {}
    for (sid, nama), e in sorted(entri.items()):
        if not e.get("tampil", True):
            continue
        pesan = cek_pip_entri(e, geo, sc, cache)
        if pesan:
            gagal.append(pesan)
    # (4c) vonis pengecualian geser per polity
    pengecualian = []
    for nama, lst in sorted(kandidat_geser.items()):
        lst = sorted(lst, key=lambda e: e["shot"])
        g0 = lst[0]["digeser_px"]
        geser = math.hypot(g0["dx_px"], g0["dy_px"])
        ids = ", ".join(e["shot"] for e in lst)
        lolos, bukti, masalah = _verifikasi_pengecualian(nama, lst, det, shotplan_path, geo, sc)
        if lolos:
            pengecualian.append(f"{nama} ({ids}): geser {geser:.1f} px > 0,5x tinggi huruf — "
                                f"LOLOS-PENGECUALIAN; " + "; ".join(bukti))
        else:
            gagal.append(f"{nama} ({ids}): geser {geser:.1f} px > 0,5x tinggi huruf dan "
                         f"pengecualian GAGAL — " + "; ".join(masalah))
    hasil["pengecualian"] = pengecualian
    return hasil


def uji_negatif_k4():
    """Kasus sengaja salah harus GAGAL, kasus benar harus lolos."""
    salah = [{"shot": "UJI", "polity": "Kingdom of Jerusalem", "label": "Jerusalem", "tampil": True},
             {"shot": "UJI", "polity": "Kingdom of Hungary", "label": "Tripoli", "tampil": True},
             {"shot": "UJI", "polity": "Kingdom of Hungary", "label": "Venice", "tampil": True}]
    benar = [{"shot": "UJI", "polity": "Kingdom of Jerusalem", "label": "Kingdom of Jerusalem", "tampil": True},
             {"shot": "UJI", "polity": "Republic of Venice", "label": "Venice", "tampil": True},
             {"shot": "UJI", "polity": "County of Toulouse", "label": "Toulouse", "tampil": True}]
    g1, _, _ = cek_k4(salah)
    g0, _, _ = cek_k4(benar)
    ok = len(g1) == 3 and not g0
    print(f"Uji negatif K4: label 'Jerusalem' / 'Tripoli' / 'Venice' -> {len(g1)} GAGAL (harap 3); "
          f"label nama lengkap / BEBAS -> {len(g0)} GAGAL (harap 0) => {'BENAR' if ok else 'GERBANG RUSAK'}")
    return ok


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--uji-negatif", action="store_true", help="jalankan tes negatif K4 + pengecualian geser + snapshot/tokoh/sambil-lalu (harus GAGAL)")
    args = ap.parse_args()
    print("=== CEK_LABEL_POLITY (L16 + K4 + TERTUNDA-RINTANGAN) ===")
    try:
        sha_plan = hashlib.sha256(open(SHOTPLAN, "rb").read()).hexdigest()
    except OSError as e:
        print(f"CEK_LABEL_POLITY: TIDAK BISA JALAN — shot plan tidak terbaca ({e}); set MC_PROD / MC_SHOTPLAN")
        return 2
    print(f"shot_plan      : {os.path.abspath(SHOTPLAN)}")
    print(f"shot_plan_sha256: {sha_plan}")
    print("rentang        : seluruh plan (semua shot); builder: - (gerbang data plan + manifest, tanpa render)")
    print(f"manifest       : {LABEL_DINAMIS or '(MC_LABEL_DINAMIS tidak diset)'}")
    print()
    neg_ok = (uji_negatif_k4() and uji_negatif_pengecualian()
              and uji_negatif_snapshot()) if args.uji_negatif else None
    berlabel = label_berlabel()
    dinamis = label_dinamis()
    berlabel_n = {norm(n) for n in berlabel} | {norm(n) for n in dinamis}
    print(f"Polity berlabel di peta dasar ({len(berlabel)}): {', '.join(sorted(berlabel))}")
    if dinamis:
        print(f"Polity berlabel dinamis ({len(dinamis)}): {', '.join(sorted(dinamis))}")
    else:
        print("Label dinamis: belum ada manifest (MC_LABEL_DINAMIS tidak diset) — 0 polity.")

    sp = json.load(open(SHOTPLAN, encoding="utf-8"))
    shots = sp.get("shots", [])

    # event id -> shot ids (untuk mengaitkan teks-panel.json per shot).
    ev_ke_shot = {}
    for sh in shots:
        ev = (sh.get("event") or {}).get("id") or (sh.get("mt") or {}).get("event")
        if ev:
            ev_ke_shot.setdefault(ev, []).append(sh.get("id", "?"))
    try:
        tp = json.load(open(TEKS_PANEL, encoding="utf-8"))
    except OSError as e:
        print(f"PERINGATAN: teks-panel.json tidak terbaca ({e}) — dilewati.")
        tp = {}

    # --- disebut di frame, PER SHOT (L16 rev. 2026-12-09) ---
    disebut = {}  # kanonik -> {(shot_id, sumber)}
    for sh in shots:
        sid = sh.get("id", "?")
        mt = sh.get("mt") or {}
        # (a) polity_aktif shot itu.
        for slug in mt.get("polity_aktif") or []:
            disebut.setdefault(slug2name(slug), set()).add((sid, "polity_aktif"))
        # (b) string layar shot itu (narasi/subtitle/kartu/ticker/rel/marker).
        for sumber, teks in kumpulkan_layar(sh):
            if teks:
                cari_alias(teks, sumber, sid, disebut)
        # Kartu panel dari teks-panel.json untuk event shot ini.
        ev = (sh.get("event") or {}).get("id") or mt.get("event")
        if ev and ev in tp:
            entri = tp[ev]
            for k in ("judul", "teks"):
                if isinstance(entri.get(k), str):
                    cari_alias(entri[k], f"teks-panel {ev}.{k}", sid, disebut)
        # Overlay M1 menyala -> keempat polity pecahan tampil di frame.
        if mt.get("m1_m2") == "M1":
            for p in M1_POLITY:
                disebut.setdefault(p, set()).add((sid, "overlay M1"))

    def laporkan(nama_set, judul, gagal_bila_belum):
        disebut_set = {n for n in nama_set if n in disebut}
        belum = [n for n in sorted(disebut_set, key=norm) if norm(n) not in berlabel_n]
        sudah = [n for n in sorted(disebut_set, key=norm) if norm(n) in berlabel_n]
        tak_disebut = [n for n in sorted(nama_set, key=norm) if n not in disebut]
        print(f"{judul} ({len(nama_set)}):")
        print(f"  Disebut di frame: {len(disebut_set)} polity, "
              f"tidak disebut di frame mana pun: {len(tak_disebut)}"
              + (f" ({', '.join(tak_disebut)})" if tak_disebut else ""))
        print(f"  Sudah berlabel ({len(sudah)}): {', '.join(sudah) if sudah else '-'}")
        if belum:
            print(f"  BELUM berlabel ({len(belum)}):")
            for n in belum:
                ids = sorted({sid for sid, _ in disebut[n]})
                print(f"    - {n}  (disebut di {len(ids)} shot: {', '.join(ids[:8])}"
                      f"{'…' if len(ids) > 8 else ''})")
        else:
            print("  BELUM berlabel (0).")
        return belum if gagal_bila_belum else []

    print()
    # Polity M1 yang manifest-nya menyatakan TERTUNDA (tampil:false, Opus B4) tidak
    # digagalkan oleh daftar global; dilaporkan lewat gerbang per (shot, polity).
    m1_tertunda_names = set()
    rintangan = []
    _det = None
    if LABEL_DINAMIS:
        try:
            _det = json.load(open(LABEL_DETAIL or os.path.join(os.path.dirname(LABEL_DINAMIS),
                                  "label_dinamis_detail.json"), encoding="utf-8"))
            m1_tertunda_names = {e["polity"] for e in _det.get("entri", [])
                                 if not e.get("tampil", True) and e["polity"] in M1_POLITY}
            rintangan = [e for e in _det.get("entri", []) if tertunda_rintangan(e)]
        except (OSError, ValueError):
            pass
    rintangan_names = {e["polity"] for e in rintangan}
    # Gerbang per (shot, polity) dihitung dulu (dicetak di bawah) supaya
    # pengecualian sebutan sambil lalu ikut menilai daftar global: polity
    # yang SEMUA shot sebutannya lolos sambil-lalu bukan BELUM berlabel.
    hasil_manifest = cek_manifest_per_shot(disebut, SHOTPLAN) if LABEL_DINAMIS else None
    sambil_lalu_pairs = set(hasil_manifest["sambil_lalu"]) if hasil_manifest else set()
    sambil_lalu_names = {n for _sid, n in sambil_lalu_pairs
                         if all((sid, n) in sambil_lalu_pairs
                                for sid in {s for s, _ in disebut.get(n, set())})}
    belum_wajib = laporkan(WAJIB_19, "Wajib L16 (19)", True)
    belum_wajib = [n for n in belum_wajib if n not in m1_tertunda_names
                   and n not in rintangan_names and n not in sambil_lalu_names]
    if sambil_lalu_names:
        print(f"  Pengecualian sebutan sambil lalu (bukan BELUM berlabel): "
              f"{', '.join(sorted(sambil_lalu_names))} — "
              f"{', '.join(f'{a}/{b}' for a, b in sorted(sambil_lalu_pairs))}")
    print()
    laporkan(BEBAS_7, "Dibebaskan L16 (7) — disebut pun tidak menggagalkan", False)
    print()
    lain = {n for n in disebut if n not in WAJIB_19 and n not in BEBAS_7}
    belum_lain = [n for n in sorted(lain, key=norm) if norm(n) not in berlabel_n]
    sudah_lain = [n for n in sorted(lain, key=norm) if norm(n) in berlabel_n]
    print(f"Lainnya disebut di frame, di luar daftar 19/7 ({len(lain)}):")
    print(f"  Sudah berlabel ({len(sudah_lain)}): {', '.join(sudah_lain) if sudah_lain else '-'}")
    if belum_lain:
        print(f"  BELUM berlabel ({len(belum_lain)}) — TERBUKA, tidak menggagalkan "
              "(L16 harfiah mewajibkan label; Opus belum memasukkannya ke daftar 19/7):")
        for n in belum_lain:
            ids = sorted({sid for sid, _ in disebut[n]})
            print(f"    - {n}  (disebut di {len(ids)} shot: {', '.join(ids[:8])}"
                  f"{'…' if len(ids) > 8 else ''})")
    else:
        print("  BELUM berlabel (0).")
    print()
    gagal_manifest, tertunda = [], 0
    if hasil_manifest is not None:
        gagal_manifest = hasil_manifest["gagal"]
        tertunda = hasil_manifest["tertunda_m1"]
        print(f"Gerbang per (shot, polity) atas label_dinamis_detail.json: "
              f"{'GAGAL ' + str(len(gagal_manifest)) + ' butir' if gagal_manifest else 'LULUS'}; "
              f"label M1 TERTUNDA (Opus B4, tersembunyi sampai overlay M1 berpartisi): {tertunda} pasangan (shot, polity); "
              f"pengecualian sebutan sambil lalu: {len(hasil_manifest['sambil_lalu'])} pasangan; "
              f"tersembunyi lain: {hasil_manifest['tersembunyi_lain']} pasangan")
        for g in gagal_manifest:
            print("  - GAGAL:", g)
        for sid, n in sorted(hasil_manifest["sambil_lalu"]):
            print(f"  - LOLOS-PENGECUALIAN-SAMBIL-LALU: {sid} {n} "
                  "(deklarasi plan label_override, bukan polity_aktif/wash, sebutan hanya VO)")
        for px in hasil_manifest["pengecualian"]:
            print("  - LOLOS-PENGECUALIAN:", px)
        if tertunda and M1_KETAT:
            gagal_manifest.append(f"{tertunda} pasangan M1 tertunda dan MC_M1_KETAT=1")
        print()
    # --- TERTUNDA-RINTANGAN (Skipper 2026-12-09 20:49) ---
    if rintangan:
        ids = sorted({(e["shot"], e["polity"]) for e in rintangan})
        print(f"TERTUNDA-RINTANGAN (bukan GAGAL, Skipper 2026-12-09 20:49): {len(ids)} pasangan (shot, polity) "
              f"tersembunyi karena tak ada posisi lolos: {', '.join(f'{a}/{b}' for a, b in ids[:10])}"
              f"{'…' if len(ids) > 10 else ''}")
    else:
        print("TERTUNDA-RINTANGAN: 0 pasangan (tidak ada entri manifest bertanda RINTANGAN)")
    # --- K4: teks label polity bernama kota ---
    events_names = sorted(label_berlabel())
    entri_k4 = (_det or {}).get("entri", [])
    gagal_k4, catat_k4, n_k4 = cek_k4(entri_k4, events_names)
    print(f"K4 label polity bernama kota (nama lengkap): {n_k4} label diperiksa "
          f"({len(entri_k4)} entri manifest + {len(events_names)} label base) — "
          f"{'GAGAL ' + str(len(gagal_k4)) + ' butir' if gagal_k4 else 'LULUS'}")
    if not entri_k4:
        print("  catatan: manifest label dinamis tidak dibaca (MC_LABEL_DINAMIS tidak diset / tidak terbaca) — "
              "K4 hanya memeriksa label base; LULUS K4 tanpa manifest tidak berlaku untuk label dinamis")
    for g in gagal_k4:
        print("  - GAGAL:", g)
    for c in catat_k4:
        print("  - catatan:", c)
    if neg_ok is False:
        gagal_k4.append("uji negatif K4/pengecualian geser/snapshot tidak tertangkap — gerbang rusak")
    print()
    gagal_semua = False
    if gagal_manifest:
        print("CEK_LABEL_POLITY: GAGAL — manifest label dinamis tidak lolos gerbang per (shot, polity) (lihat di atas).")
        gagal_semua = True
    if belum_wajib:
        print("CEK_LABEL_POLITY: GAGAL — polity wajib L16 di atas disebut di frame "
              "tapi belum berlabel (label dinamisnya belum ada).")
        gagal_semua = True
    if gagal_k4:
        print(f"CEK_LABEL_POLITY: GAGAL — K4: {len(gagal_k4)} label polity bernama kota tidak memakai nama lengkap.")
        gagal_semua = True
    if gagal_semua:
        print(f"(berlaku untuk shot_plan_sha256={sha_plan[:12]}…, seluruh plan)")
        return 1
    print("CEK_LABEL_POLITY: LULUS — semua polity wajib L16 yang disebut di frame "
          "sudah berlabel" + (f" (KECUALI {tertunda} pasangan label M1 TERTUNDA, Opus B4)" if tertunda else "")
          + f"; K4 lolos; shot_plan_sha256={sha_plan[:12]}…, seluruh plan.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
