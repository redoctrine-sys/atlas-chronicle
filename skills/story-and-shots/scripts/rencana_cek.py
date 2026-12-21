#!/usr/bin/env python3
"""rencana_cek.py — lint kontrak rencana shot mode dokumenter story-and-shots.

Subperintah:
  lint   <shot_plan.json>   validasi rencana shot terhadap skema + aturan kejujuran kelas visual
  skema                     cetak ringkasan skema kontrak shot_plan.json

Hanya stdlib. Ritme & gerak (perbaikan C2/A1-A3-A4, 2026-12-03): pelanggaran gerak-tak-sah,
diam-tanpa-alasan, beat-card-kosong, ilustrasi-tanpa-label-brief (hanya bila "versi_skema": 2); peringatan
(sementara, jadi pelanggaran setelah kalibrasi) ritme-seragam, tanpa-hold,
tanpa-montase, diam-dominan, gerak-kosong, kartu-beruntun. Sadar-alat (perintah Owner 2026-12-03 21:51;
penegakan dipasang tahap 3 rantai malam 2026-12-03, menutup temuan Sonnet T1/T2): pelanggaran
tanpa-metode, metode-tak-sesuai-kelas, generate-salah-pengeksekusi — berlaku untuk SEMUA rencana
(tidak digerbang versi_skema). Kontrak dan aturan lengkapnya di `references/mode-dokumenter.md`.
Lint ini GERBANG, bukan penasihat: pelanggaran = GAGAL (exit 1), rencana tidak
boleh turun ke footage-finder sebelum LOLOS. Jalankan dengan
`python3 -I scripts/rencana_cek.py lint <berkas>`.

Cek polity/mask map-timeline (aturan baru 2026-12-09, review Opus revisi Song
v2): untuk rencana format "map-timeline", lint juga memeriksa daftar EVENTS /
mask dari berkas peta produksi (render script + garis-v4/indeks.json) —
wash-tanpa-mask, wash-tanpa-warna, k-tanpa-mask, dua-pihak-tanpa-k (pihak ber-wash), wash-yatim.
Peta dicari di <plan>/peta lalu <plan>/../peta (flag --peta); direktori-event.md
untuk B3-b dicari di <plan>/ lalu <plan>/.. (flag --direktori). Bila tetap tidak
ditemukan dan plan di bawah produksi-1204, itu PELANGGARAN (akar T3, 2026-12-11),
bukan cek yang dilewati diam-diam. Cakupan wash-yatim opsi (b), 2026-12-11:
plan segmen hanya menuntut k=1 bagi polity ber-wash yang polity_pihak event
di plan itu; episode penuh tetap menuntut semua.
"""
import argparse
import json
import os
import re
import sys

JENIS_BEAT = ["LOKASI", "PERJALANAN", "DATA", "RANGKAIAN", "ADEGAN", "TOKOH", "DOKUMEN"]  # PERJALANAN (perbaikan C2/A1-A3-A4, 2026-12-03)
KELAS = ["FOOTAGE", "POTONGAN-VIDEO", "ARSIP-STILL", "POTONGAN-KORAN",
         "ARTEFAK-DATA", "PETA", "SKEMA", "ILUSTRASI-GENERATE", "ANIMASI"]
# Ritme & gerak (perbaikan C2/A1-A3-A4, 2026-12-03) — kosakata sama dengan video-creator.
GERAK = ["diam", "kamera", "isi", "bangun", "parallax"]
PERAN_RITME = ["biasa", "hold", "montase"]

RUTE = ["cari", "arsip", "berkas-asli", "buat", "generate"]
RUTE_ASLI = ["cari", "arsip", "berkas-asli"]  # rute yang mengantarkan berkas yang sudah ada

# Sadar-alat (perintah Owner 2026-12-03 21:51; kosakata ditutup + ditegakkan tahap 3, 2026-12-03):
# metode eksekusi konkret per shot dari inventaris kemampuan yang benar-benar dimiliki rantai.
# I2V, ANIMASI-2D, ILUSTRASI-PROSEDURAL, FOOTAGE-ARSIP-LOKAL adalah nama resmi yang ditambahkan
# tahap 3 (temuan Sonnet T2: kasus yang diwajibkan skill sendiri sebelumnya tak punya nama).
METODE = ["FOOTAGE-CARI", "FOOTAGE-ARSIP-LOKAL", "POTONGAN-VIDEO-ARSIP", "ARSIP-STILL",
          "ARTEFAK-DATA-ASLI", "PETA-VEKTOR", "PETA-GERAK", "PETA-SATELIT", "PETA-V4",
          "SKEMA", "SKEMA-GERAK", "PARALLAX-2.5D", "THREEJS-3D", "ANIMASI-2D",
          "ILUSTRASI-PROSEDURAL", "GEMINI-GENERATE", "I2V"]
PENGEKSEKUSI = ["agen-produksi", "footage-finder", "kowalski-browser", "skrip-renderer"]
# Metode generate yang hanya bisa dieksekusi tangan browser Kowalski (tembok C-09/C2-02).
METODE_KOWALSKI = ["GEMINI-GENERATE", "I2V"]


def cek_konsistensi_metode(m, s):
    """Kembalikan string masalah bila metode m tidak konsisten dengan kelas/rute/gerak
    shot s, selain itu None. kelas/rute shot diasumsikan sudah sah (diperiksa pemanggil)."""
    kelas, rute, gerak = s.get("kelas"), s.get("rute"), s.get("gerak")
    if m == "FOOTAGE-CARI":
        if kelas not in ("FOOTAGE", "POTONGAN-VIDEO") or rute != "cari":
            return "FOOTAGE-CARI hanya melayani FOOTAGE/POTONGAN-VIDEO ber-rute 'cari'"
    elif m == "FOOTAGE-ARSIP-LOKAL":
        if kelas not in ("FOOTAGE", "POTONGAN-VIDEO") or rute != "arsip":
            return "FOOTAGE-ARSIP-LOKAL hanya melayani FOOTAGE/POTONGAN-VIDEO ber-rute 'arsip' (berkas sudah di tangan)"
    elif m == "POTONGAN-VIDEO-ARSIP":
        if kelas != "POTONGAN-VIDEO" or rute != "arsip":
            return "POTONGAN-VIDEO-ARSIP hanya melayani POTONGAN-VIDEO ber-rute 'arsip'"
    elif m == "ARSIP-STILL":
        if kelas not in ("ARSIP-STILL", "POTONGAN-KORAN") or rute not in ("cari", "arsip"):
            return "ARSIP-STILL hanya melayani ARSIP-STILL/POTONGAN-KORAN ber-rute 'cari'/'arsip'"
    elif m == "ARTEFAK-DATA-ASLI":
        if kelas != "ARTEFAK-DATA" or rute != "berkas-asli":
            return "ARTEFAK-DATA-ASLI hanya melayani ARTEFAK-DATA ber-rute 'berkas-asli'"
    elif m == "PETA-VEKTOR":
        if kelas != "PETA" or gerak not in (None, "diam", "kamera"):
            return "PETA-VEKTOR hanya melayani PETA diam/kamera (PETA ber-gerak=bangun memakai PETA-GERAK)"
    elif m == "PETA-GERAK":
        if kelas != "PETA" or gerak != "bangun":
            return "PETA-GERAK hanya melayani PETA ber-gerak=bangun"
    elif m == "PETA-SATELIT":
        if kelas != "PETA" or gerak not in (None, "diam", "kamera", "bangun"):
            return "PETA-SATELIT hanya melayani kelas PETA (alas citra satelit renderer peta)"
    elif m == "PETA-V4":
        if kelas != "PETA":
            return "PETA-V4 hanya melayani kelas PETA map-timeline (renderer render_peta_dunia_1204_v4.py + mesin v4)"
    elif m == "SKEMA":
        if kelas != "SKEMA" or gerak not in (None, "diam", "kamera"):
            return "SKEMA hanya melayani SKEMA diam/kamera (SKEMA ber-gerak=bangun memakai SKEMA-GERAK)"
    elif m == "SKEMA-GERAK":
        if kelas != "SKEMA" or gerak != "bangun":
            return "SKEMA-GERAK hanya melayani SKEMA ber-gerak=bangun"
    elif m == "PARALLAX-2.5D":
        if kelas not in ("ARSIP-STILL", "ILUSTRASI-GENERATE") or gerak != "parallax":
            return "PARALLAX-2.5D hanya melayani still/ilustrasi (ARSIP-STILL/ILUSTRASI-GENERATE) ber-gerak=parallax"
    elif m == "THREEJS-3D":
        if kelas != "ANIMASI" or rute != "buat" or gerak not in (None, "isi"):
            return "THREEJS-3D hanya melayani ANIMASI ber-rute 'buat' ber-gerak=isi (Rute REKONSTRUKSI)"
    elif m == "ANIMASI-2D":
        if kelas != "ANIMASI" or rute != "buat":
            return "ANIMASI-2D hanya melayani ANIMASI non-3D ber-rute 'buat' (grafis bergerak non-data)"
    elif m == "ILUSTRASI-PROSEDURAL":
        if kelas != "ILUSTRASI-GENERATE" or rute != "buat":
            return "ILUSTRASI-PROSEDURAL hanya melayani ILUSTRASI-GENERATE ber-rute 'buat' (ilustrasi digambar kode, berlabel)"
    elif m == "GEMINI-GENERATE":
        if kelas != "ILUSTRASI-GENERATE" or rute != "generate":
            return "GEMINI-GENERATE hanya melayani ILUSTRASI-GENERATE ber-rute 'generate'"
    elif m == "I2V":
        if kelas != "ILUSTRASI-GENERATE" or rute != "generate" or gerak not in (None, "isi"):
            return "I2V hanya melayani ILUSTRASI-GENERATE ber-rute 'generate' ber-gerak=isi (Standar eksekusi ILUSTRASI butir 7)"
    return None


def langkah_shot(s):
    """Normalisasi metode/pengeksekusi shot menjadi daftar langkah (metode, pengeksekusi).
    Bentuk sah: keduanya string (satu langkah), atau keduanya list sama panjang (banyak
    langkah — mis. generate lalu parallax, dua pengeksekusi dalam satu shot).
    Kembalikan (langkah, pesan_galat): tepat satu yang None."""
    m, p = s.get("metode"), s.get("pengeksekusi")
    if isinstance(m, list) or isinstance(p, list):
        if not (isinstance(m, list) and isinstance(p, list)):
            return None, "metode dan pengeksekusi harus sama-sama string atau sama-sama list"
        if not m:
            return None, "metode list kosong"
        if len(m) != len(p):
            return None, f"metode ({len(m)} langkah) dan pengeksekusi ({len(p)}) tidak sama panjang — tiap langkah wajib pengeksekusinya sendiri"
        return list(zip(m, p)), None
    if m is None or p is None:
        return None, "metode/pengeksekusi hilang"
    return [(m, p)], None


def _di_bawah_produksi_1204(plan_path):
    """True bila plan berada di bawah direktori produksi-1204 (episode 1204):
    di sana berkas peta + direktori-event.md WAJIB ada — ketiadaannya adalah
    pelanggaran, bukan cek yang dilewati (akar T3, 2026-12-11)."""
    return "produksi-1204" in os.path.abspath(plan_path).split(os.sep)


def cek_polity_mask(plan_path, shots, salah, catatan, peta_arg=None):
    """Cek polity/mask map-timeline (aturan baru 2026-12-09, review Opus revisi
    Song v2; L16 + map-creator/references/data-peta.md §2/§3/§5).

    Sumber (berkas, bukan kamus tangan):
    - daftar EVENTS + EVENT_COL: <peta>/render_peta_dunia_1204_v4.py
    - slug polity ber-wash + tetangga: <peta>/garis-v4/indeks.json
      (field "event" != null -> slug itu polity ber-wash)
    - mask wash: <peta>/mask-<kunci>-v4.png (kunci EVENTS, huruf kecil)
    - kotak label (periksa jumlah saja — berkasnya anonim, tanpa nama polity):
      <peta>/label_boxes.json, <plan_dir>/../map-collage/img/label_boxes.json,
      atau $MC_LABELS; bila tidak ditemukan, label tidak diperiksa di sini
      (tetap digerbang cek_label_polity per polity).

    Pencarian <peta> (akar T3, 2026-12-11): flag --peta, lalu
    <plan_dir>/peta, lalu <plan_dir>/../peta (plan segmen di subdirektori
    memakai peta episode induk). Bila tidak ditemukan dan plan di bawah
    produksi-1204, itu PELANGGARAN (peta-tidak-ditemukan); di luar 1204,
    cek dilewati dengan catatan seperti sebelumnya.

    Cek:
    (1) wash-tanpa-mask / wash-tanpa-warna: tiap kunci EVENTS wajib punya
        berkas mask + entri EVENT_COL.
    (2) k-tanpa-mask: tiap kunci di mt.k tiap shot wajib polity ber-wash
        (k untuk polity tanpa mask diabaikan mesin dan tidak boleh ditulis
        di k — diagregasi per polity supaya keluaran tetap terbaca).
    (3) dua-pihak-tanpa-k: event dengan event.polity_pihak berisi >1 polity
        -> SEMUA pihak BER-WASH harus k=1 pada shot event itu (pihak tanpa
        mask hanya di polity_aktif/border; revisi 2026-12-09).
    (4) wash-yatim: tiap slug ber-wash wajib k=1 di >=1 shot — untuk plan
        EPISODE PENUH. Plan segmen (bukan episode penuh; deteksi sama
        dengan S7: semua shot S7 ada di plan) hanya menuntut k=1 bagi
        polity ber-wash yang muncul sebagai polity_pihak event di plan itu
        (cakupan opsi b, butir 13, 2026-12-11); polity ber-wash lain hanya
        dicatat [wash-yatim-luar-cakupan].
    """
    plan_dir = os.path.dirname(os.path.abspath(plan_path))
    cands = ([peta_arg] if peta_arg else []) + [os.path.join(plan_dir, "peta"),
                                                os.path.join(plan_dir, "..", "peta")]
    peta_dir = None
    for cand in cands:
        if cand and os.path.isfile(os.path.join(cand, "render_peta_dunia_1204_v4.py")) \
                and os.path.isfile(os.path.join(cand, "garis-v4", "indeks.json")):
            peta_dir = cand
            break
    if peta_dir is None:
        detail = ("berkas peta tidak ditemukan (render script / garis-v4/indeks.json) di "
                  + ", ".join(cands) + " — cek polity/mask tidak bisa dijalankan")
        if _di_bawah_produksi_1204(plan_path):
            salah("-", "peta-tidak-ditemukan",
                  detail + " (plan produksi-1204 wajib punya berkas peta; akar T3)")
        else:
            catatan.append(("-", "cek polity/mask dilewati: " + detail))
        return
    render = os.path.join(peta_dir, "render_peta_dunia_1204_v4.py")
    indeks_path = os.path.join(peta_dir, "garis-v4", "indeks.json")
    src = open(render, encoding="utf-8").read()
    m = re.search(r"EVENTS = \[(.*?)\n\]", src, re.S)
    events_keys = re.findall(r'\(\s*"([^"]+)"', m.group(1)) if m else []
    m = re.search(r"EVENT_COL = \{(.*?)\n\}", src, re.S)
    warna_keys = re.findall(r'"([^"]+)"\s*:', m.group(1)) if m else []
    try:
        polities = json.load(open(indeks_path, encoding="utf-8")).get("polities", {})
    except (OSError, ValueError) as e:
        detail = f"indeks.json tidak terbaca ({e}) — cek polity/mask tidak bisa dijalankan"
        if _di_bawah_produksi_1204(plan_path):
            salah("-", "peta-tidak-terbaca", f"cek polity/mask: {detail} (akar T3)")
        else:
            catatan.append(("-", f"cek polity/mask dilewati: {detail}"))
        return
    wash_slugs = {slug for slug, v in polities.items() if isinstance(v, dict) and v.get("event")}
    # (1) tiap kunci EVENTS: mask + warna harus ada.
    for key in events_keys:
        mask = os.path.join(peta_dir, "mask-" + key.lower().replace(" ", "-") + "-v4.png")
        if not os.path.isfile(mask):
            salah("-", "wash-tanpa-mask",
                  f"polity SUBJEK event ber-wash {key!r} tidak punya mask {os.path.basename(mask)} "
                  "— subjek event ber-wash wajib mask + warna + label, bila tidak ada = GAGAL")
        if key not in warna_keys:
            salah("-", "wash-tanpa-warna",
                  f"polity SUBJEK event ber-wash {key!r} tidak punya warna di EVENT_COL render script")
    # Label: hanya jumlah kotak (berkas anonim) — per polity digerbang cek_label_polity.
    label_path = None
    for cand in (os.path.join(peta_dir, "label_boxes.json"),
                 os.path.join(plan_dir, "..", "map-collage", "img", "label_boxes.json"),
                 os.environ.get("MC_LABELS", "")):
        if cand and os.path.isfile(cand):
            label_path = cand
            break
    if label_path:
        try:
            boxes = json.load(open(label_path, encoding="utf-8"))
            if not isinstance(boxes, list) or len(boxes) < len(events_keys):
                salah("-", "wash-tanpa-label",
                      f"label_boxes.json di {label_path} hanya memuat "
                      f"{len(boxes) if isinstance(boxes, list) else '?'} kotak untuk "
                      f"{len(events_keys)} polity ber-wash — tiap wilayah berwarna wajib berlabel")
        except (OSError, ValueError) as e:
            catatan.append(("-", f"jumlah kotak label tidak terbaca ({label_path}: {e})"))
    else:
        catatan.append(("-", "jumlah kotak label tidak diperiksa: label_boxes.json tidak ditemukan "
                            "(per polity tetap digerbang cek_label_polity)"))
    # (2) k untuk polity tanpa mask — agregasi per polity.
    tanpa_mask = {}
    for s in shots:
        if not isinstance(s, dict):
            continue
        k = (s.get("mt") or {}).get("k") or {}
        if not isinstance(k, dict):
            continue
        for slug in k:
            if slug not in wash_slugs:
                tanpa_mask.setdefault(slug, []).append(s.get("id") or "-")
    for slug, ids in sorted(tanpa_mask.items()):
        contoh = ", ".join(ids[:5]) + ("…" if len(ids) > 5 else "")
        salah(slug, "k-tanpa-mask",
              f"k ditulis untuk polity tanpa mask wash ({len(ids)} shot: {contoh}) — "
              "k untuk polity tanpa mask diabaikan mesin dan tidak boleh ditulis di k; "
              "polity non-event hanya mendapat border + label dinamis (L16)")
    # (3) event dua pihak -> semua pihak k=1.
    for s in shots:
        if not isinstance(s, dict):
            continue
        ev = s.get("event") or {}
        pihak = ev.get("polity_pihak")
        if not isinstance(pihak, list) or len(pihak) <= 1:
            continue
        k = (s.get("mt") or {}).get("k") or {}
        # Revisi 2026-12-09 (Opus Berat 2): k hanya memuat polity ber-wash, jadi
        # "semua pihak k=1" berlaku untuk pihak BER-WASH; pihak tanpa mask
        # (mis. khmer-empire, ghurid-dynasty) tetap di polity_aktif/border saja.
        kurang = [p for p in pihak if p in wash_slugs and k.get(p) != 1]
        if kurang:
            salah(s.get("id") or "-", "dua-pihak-tanpa-k",
                  f"event dua pihak {ev.get('id')} (polity_pihak {pihak}): "
                  f"{', '.join(kurang)} tidak k=1 pada shot event itu — "
                  "aturan: event dua pihak -> semua pihak ber-wash k=1")
    # (4) wash-yatim (Opus Berat 2, 2026-12-09): tiap slug ber-wash wajib k=1
    # di >=1 shot; bila tidak, wash itu tak pernah menyala = klaim kosong.
    # Cakupan opsi (b) (butir 13, 2026-12-11; preseden [s7-daftar-dilewati]):
    # daftar wash adalah daftar EPISODE PENUH. Plan segmen (bukan episode
    # penuh — deteksi sama dengan S7: semua shot S7 ada di plan) hanya
    # menuntut k=1 bagi polity ber-wash yang muncul sebagai polity_pihak
    # event di plan itu; polity ber-wash lain hanya dicatat
    # [wash-yatim-luar-cakupan] (satu baris agregat). Episode penuh tetap
    # menuntut semua polity ber-wash.
    k1 = set()
    for s in shots:
        if isinstance(s, dict):
            kk = (s.get("mt") or {}).get("k") or {}
            if isinstance(kk, dict):
                k1.update(slug for slug, v in kk.items() if v == 1)
    ids_plan = {s.get("id") for s in shots if isinstance(s, dict)}
    if set(WASH_PERTAMA_S7) <= ids_plan:
        for slug in sorted(wash_slugs - k1):
            salah(slug, "wash-yatim",
                  f"wash {slug!r} tidak pernah k=1 di shot mana pun (wash yatim) — "
                  "setiap polity ber-wash wajib k=1 di >=1 shot; daftarkan polity_pihak event-nya")
    else:
        pihak = set()
        for s in shots:
            if isinstance(s, dict):
                pp = (s.get("event") or {}).get("polity_pihak")
                if isinstance(pp, list):
                    pihak.update(pp)
        for slug in sorted((wash_slugs & pihak) - k1):
            salah(slug, "wash-yatim",
                  f"wash {slug!r} tidak pernah k=1 di shot mana pun (wash yatim) — "
                  "polity ber-wash ini polity_pihak event di plan segmen ini, wajib k=1 di >=1 shot")
        luar = sorted((wash_slugs - k1) - pihak)
        if luar:
            catatan.append(("-", "[wash-yatim-luar-cakupan] plan segmen: wash "
                                 f"{', '.join(luar)} tidak k=1 di plan ini, tetapi tidak muncul sebagai "
                                 "polity_pihak event plan ini — hanya dicatat, bukan pelanggaran (cakupan segmen, opsi b)"))


# =====================================================================================
# Gerbang animatic 3 menit (review animatic 3 menit 2026-12-09; dibangun Opus 2026-12-09)
# Spesifikasi: map-timeline SKILL.md §2 (S9), §4 (K2, K3, S7, B3-b); map-collage-events
# SKILL.md §4 (R6); story-and-shots SKILL.md §Generate still/artwork (S5/S6-a, R3).
# Hanya untuk rencana format "map-timeline". Kode pelanggaran berawalan s9-/k2-/k3-/s7-/
# b3b-/r6-/r3-/s56-. Field kontrak yang BELUM ADA di plan/ledger dilaporkan GAGAL
# (bukan dilewati) — gerbang tidak lolos palsu.
# =====================================================================================
BULAN = {m: i for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep",
                                     "oct", "nov", "dec"], 1)}
BULAN.update({"agu": 8, "mei": 5, "okt": 10, "des": 12, "agt": 8})
MUSIM = {"spring": (3, 5), "summer": (6, 8), "autumn": (9, 11), "fall": (9, 11), "winter": (12, 14)}
WASH_PERTAMA_S7 = {"SH026": ["ayyubid-sultanate"], "SH042": ["angevin-empire"], "SH101": ["byzantine-empire"],
                   "SH113": ["champa"], "SH179": ["khwarezmid-empire"], "SH186": ["sena-dynasty"],
                   "SH281": ["great-jin", "southern-song"]}
BAB_PROLOG = ("HOOK", "PROLOG")
SIMBOL_TITIK = ("capital", "city", "battle")
# R6 (vonis Opus 2026-12-09): heuristik WILAYAH_DIKENAL DIBUANG — marker tanpa
# tipe eksplisit = GAGAL; wilayah wajib jenis "wilayah".
QC_FIELD = ("qc_glif", "qc_wajah_bernama", "qc_anakronisme")
R3_FIELD = ("jarak", "ruang", "waktu")
# S9: field plan yang dilarang ditimpa builder (map-timeline §2 "Builder hanya membaca plan").
FIELD_PLAN_S9 = ("kelas", "rute", "metode", "pengeksekusi", "asal", "teks", "label_ai", "kredit", "judul",
                 "ticker", "tanggal")
LITERAL_DIIZINKAN = {"AI generated"}   # teks label wajib L6 = ledger ai.label_layar


def _tanggal_interval(teks, presisi=None):
    """'8 Jan 1198' / 'Sep 1202' / 'Spring 1201' / '1204' / '1198–1199' -> ((y,m,d), (y,m,d)) inklusif;
    presisi tahun/bulan/musim melebarkan interval ke satuan itu. None bila tak terbaca."""
    if not isinstance(teks, str) or not teks.strip():
        return None
    t = teks.strip().lower().replace("c.", "").replace("ca.", "").strip()
    rng = re.split(r"\s*[–\-]\s*", t)
    if len(rng) == 2 and all(rng):
        a, b = _tanggal_interval(rng[0]), _tanggal_interval(rng[1])
        if a and not b and re.fullmatch(r"\d{1,2}", rng[1]):      # '12–13 Apr 1204' tidak dipakai di rel
            return None
        if a is None and b is not None and re.fullmatch(r"\d{1,2}", rng[0]):
            return ((b[0][0], b[0][1], int(rng[0])), b[1])
        if a and b:
            return (a[0], b[1])
        return None
    m = re.fullmatch(r"(\d{1,2})\s+([a-z]{3})[a-z]*\.?\s+(\d{3,4})", t)
    if m and m.group(2) in BULAN:
        y, mo, d = int(m.group(3)), BULAN[m.group(2)], int(m.group(1))
        iv = ((y, mo, d), (y, mo, d))
    else:
        m = re.fullmatch(r"([a-z]+)\s+(\d{3,4})", t)
        if m and m.group(1)[:3] in BULAN and m.group(1) not in MUSIM:
            y, mo = int(m.group(2)), BULAN[m.group(1)[:3]]
            iv = ((y, mo, 1), (y, mo, 31))
        elif m and m.group(1) in MUSIM:
            y = int(m.group(2))
            a, b = MUSIM[m.group(1)]
            iv = ((y, a, 1), (y + (b > 12), (b - 1) % 12 + 1, 31))
        elif re.fullmatch(r"\d{3,4}", t):
            y = int(t)
            iv = ((y, 1, 1), (y, 12, 31))
        else:
            return None
    if presisi == "tahun":
        iv = ((iv[0][0], 1, 1), (iv[1][0], 12, 31))
    elif presisi == "bulan":
        iv = ((iv[0][0], iv[0][1], 1), (iv[1][0], iv[1][1], 31))
    return iv


def _tabel_md(teks):
    """[(header, [dict baris])] semua tabel Markdown di teks."""
    hasil, lines, i = [], teks.splitlines(), 0
    while i < len(lines):
        if lines[i].strip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|[\s\-:|]+\|\s*$", lines[i + 1]):
            hdr = [c.strip() for c in lines[i].strip().strip("|").split("|")]
            rows, j = [], i + 2
            while j < len(lines) and lines[j].strip().startswith("|"):
                cells = [c.strip() for c in lines[j].strip().strip("|").split("|")]
                rows.append(dict(zip(hdr, cells)))
                j += 1
            hasil.append((hdr, rows))
            i = j
        else:
            i += 1
    return hasil


def baca_ledger(plan_dir, ledger_paths=None):
    """{berkas still (pnl-001.png): {kolom: nilai, '_ai': bool|None, '_ledger': path}} dibaca APA ADANYA.
    ai_generated: kolom per baris bila ada; bila tidak, metadata '`ai_generated: true`' di bagian
    'Metadata per still' berlaku untuk baris tabel ledger itu."""
    import glob
    paths = ledger_paths or sorted(glob.glob(os.path.join(plan_dir, "still", "ledger-still*.md")))
    out = {}
    for path in paths:
        try:
            teks = open(path, encoding="utf-8").read()
        except OSError:
            continue
        glob_ai = True if (re.search(r"ai_generated:\s*true", teks) and "Metadata per still" in teks) else None
        for hdr, rows in _tabel_md(teks):
            kol_file = next((h for h in hdr if h.lower() in ("file", "berkas")), None)
            if not kol_file:
                continue
            for r in rows:
                f = os.path.basename(r.get(kol_file, "").strip().strip("`"))
                if not f:
                    continue
                d = {k.strip().lower(): v.strip() for k, v in r.items()}
                v = d.get("ai_generated")
                d["_ai"] = (v.lower() == "true") if v else glob_ai
                d["_ledger"] = path
                out[f] = d
    return out, paths


def _berkas_still(aset):
    """'pnl_001' -> 'pnl-001.png'."""
    if not isinstance(aset, str) or not aset:
        return None
    return aset.replace("_", "-") + ("" if aset.endswith(".png") else ".png")


def _builder_default(plan_dir):
    import glob
    env = os.environ.get("MC_BUILDER", "")
    if env:
        return [p for p in env.split(",") if p]
    out = []
    for p in sorted(glob.glob(os.path.join(plan_dir, "..", "map-collage", "*.py"))):
        try:
            if "shot_plan.json" in open(p, encoding="utf-8").read():
                out.append(os.path.normpath(p))
        except OSError:
            pass
    return out


def cek_builder_s9(path):
    """[(baris, jenis, isi)] penimpaan field plan / teks layar literal di builder; + kandidat tinjau mata."""
    gagal, kandidat = [], []
    try:
        src = open(path, encoding="utf-8").read().splitlines()
    except OSError as e:
        return [(0, "tak-terbaca", str(e))], []
    pola_timpa = re.compile(r"\[\s*['\"](" + "|".join(FIELD_PLAN_S9) + r")['\"]\s*\]\s*=(?!=)")
    pola_teks = re.compile(r"\.text\(|\bcredit\b|\bkredit\b|\btag\(|\blabel\b|\bteks\b|\bjudul\b|\bticker\b")
    pola_lit = re.compile(r"(?<![A-Za-z_])(['\"])((?:(?!\1).)*?[A-Za-z]{2,}(?:(?!\1).)*?)\1")
    dalam_doc = False
    for i, ln in enumerate(src, 1):
        st = ln.strip()
        # docstring: dilewati (bukan teks layar); baris pembuka/penutup triple-quote juga
        if dalam_doc or st.startswith(('"""', "'''")):
            tq = st.count('"""') + st.count("'''")
            if dalam_doc:
                dalam_doc = tq % 2 == 0
            else:
                dalam_doc = tq % 2 == 1
            if re.search(r"plan\s+tidak\s+diubah", ln, re.I):
                gagal.append((i, "komentar-'Plan TIDAK diubah'", st))
            continue
        kode = ln.split("#", 1)[0] if not ln.lstrip().startswith(("'", '"')) else ln
        if pola_timpa.search(kode):
            gagal.append((i, "penimpaan-field-plan", ln.strip()))
        if re.search(r"plan\s+tidak\s+diubah", ln, re.I):
            gagal.append((i, "komentar-'Plan TIDAK diubah'", ln.strip()))
        # Kata pemicu (label/teks/...) di DALAM literal bukan kode teks layar
        # (mis. alasan pengecualian 6a "...cincin dan label utuh") — uji pola
        # pada kode tanpa literal; literalnya sendiri tetap diperiksa.
        if pola_teks.search(pola_lit.sub("", kode)):
            for m in pola_lit.finditer(kode):
                s = m.group(2)
                kata = s.split()
                if s in LITERAL_DIIZINKAN or "{" in s or "%" in s or s.startswith(("sans", "serif")):
                    continue
                if (len(kata) >= 3 and re.search(r"[a-z]", s)) or \
                        (s.upper() == s and len(kata) >= 2 and re.search(r"[A-Z]{2}", s)):
                    gagal.append((i, "teks-layar-literal", f"{s!r} — {ln.strip()[:100]}"))
        # kandidat tinjau mata: literal HURUF BESAR di baris mana pun (mis. peta teks tag lokasi)
        for m in pola_lit.finditer(kode):
            s = m.group(2)
            if s.upper() == s and re.search(r"[A-ZÀ-Ý]{3}", s) and not pola_teks.search(kode) \
                    and "_" not in s and s not in ("RGB", "RGBA", "CMYK"):
                kandidat.append((i, s))
    return gagal, kandidat


PANEL_MIN_S = 6.0      # LEGACY ep1/pilot saja (Opus keputusan 1-4 (c)); DICABUT ep2+ 2026-12-21:
                       # panel ep2+ terikat kata kunci VO (tiba <=1 dtk dari kata kunci, boleh rapat),
                       # selang >=6,0 dtk tidak boleh mengganjal panel rapat ep2+.
PANEL_IKUT_SHOT_TOL_S = 0.40   # 6b: panel berikutnya boleh masuk paling awal akhir shot − 0,40 (toleransi masuk)


def cek_panel_min6(shots, pengecualian=None):
    """Butir 6b perbaikan tes 30 dtk (2026-12-10; map-timeline §4 "Panel ditahan min 6 dtk").
    Panel yang tampil terpisah (bukan gabung, tampil_dtk > 0) diurutkan menurut masuk_s_aktual;
    selang masuk -> masuk panel BERIKUTNYA (crossfade 400 ms TIDAK dihitung) wajib >= 6,0 dtk.
    Jalan keluar yang sah ada di plan, bukan di builder: panel berikutnya MENUNGGU (masuk_s_aktual =
    masuk_s_aktual sebelumnya + 6,0; tunggu_dtk dicatat) atau DIGABUNG (tampil_dtk 0) bila menunggu
    melewati akhir narasinya sendiri — sama dengan build_shot_plan (Keputusan 4). Panel terakhir
    plan/rentang tidak diukur (tidak ada panel berikutnya). Kembalikan [(sid, kode, detail)].

    PENGECUALIAN 6b (DISETUJUI Skipper 2026-12-10 20:58, "6b. Izinkan"; pengecualian atas
    min 6 dtk yang terkunci): "panel mengikuti durasi shot bila shot < 6 dtk". Panel milik shot
    yang durasinya (t_selesai_s − t_mulai_s) < 6,0 dtk boleh tampil < 6 dtk tanpa menunggu, asal
    panel berikutnya masuk tidak lebih awal dari akhir shot itu − 0,40 dtk (panel tidak dipotong di
    tengah shot-nya sendiri). Kasus seperti itu LOLOS dan dicatat ke `pengecualian` (list, opsional)
    sebagai (sid, "panel-min6-pengecualian-6b", detail)."""
    out, panel = [], []
    for s in shots:
        if not isinstance(s, dict):
            continue
        p = ((s.get("event") or {}).get("panel") or {})
        if not p:
            continue
        m = p.get("masuk_s_aktual", p.get("masuk_s"))
        if not isinstance(m, (int, float)):
            continue
        if str(p.get("sinkron_keputusan", "")).startswith("gabung") or p.get("tampil_dtk") == 0:
            continue
        t0, t1 = s.get("t_mulai_s"), s.get("t_selesai_s")
        dur = (t1 - t0) if isinstance(t0, (int, float)) and isinstance(t1, (int, float)) else None
        panel.append((m, s.get("id") or "-", (s.get("event") or {}).get("id"), dur, t1))
    panel.sort()
    for (m0, sid, ev, dur, t1), (m1, sid1, ev1, _d1, _t1) in zip(panel, panel[1:]):
        if m1 - m0 < PANEL_MIN_S - 1e-6:
            if dur is not None and dur < PANEL_MIN_S - 1e-6 and m1 >= t1 - PANEL_IKUT_SHOT_TOL_S - 1e-6:
                if pengecualian is not None:
                    pengecualian.append((sid, "panel-min6-pengecualian-6b",
                                         f"panel {ev} tampil {m1 - m0:.3f} dtk < {PANEL_MIN_S}, mengikuti durasi shot "
                                         f"{sid} {dur:.3f} dtk (akhir {t1:.3f}; panel {ev1} {sid1} masuk {m1:.3f}) — "
                                         f"LOLOS lewat pengecualian 6b (Skipper 2026-12-10 20:58)"))
                continue
            out.append((sid, "panel-min6",
                        f"panel {ev} tampil {m1 - m0:.3f} dtk (masuk {m0:.3f} -> panel {ev1} {sid1} masuk {m1:.3f}) "
                        f"< {PANEL_MIN_S} — panel {ev1} wajib MENUNGGU sampai {m0 + PANEL_MIN_S:.3f} atau DIGABUNG "
                        f"(Keputusan 4); crossfade 400 ms tidak dihitung"))
    return out


def cek_gerbang_animatic(plan_path, plan, shots, salah, catatan, rentang=None, builders=None, ledger=None,
                       direktori=None, episode=1):
    """S9, K2, K3, S7, B3-b, R6, R3, S5/S6-a (lihat docstring modul / laporan gerbang 2026-12-09).
    rentang = set id shot yang dilaporkan (None = semua); konteks (mis. maks tanggal K3) tetap seluruh plan."""
    plan_dir = os.path.dirname(os.path.abspath(plan_path))
    sh = [s for s in shots if isinstance(s, dict)]
    dalam = (lambda sid: True) if rentang is None else (lambda sid: sid in rentang)
    ev_first, ev_shot = {}, {}
    for s in sh:
        e = s.get("event")
        if isinstance(e, dict) and e.get("id") and e["id"] not in ev_first:
            ev_first[e["id"]] = e
            ev_shot[e["id"]] = s
    hit = {}

    def g(sid, kode, detail):
        hit[kode.split("-")[0]] = hit.get(kode.split("-")[0], 0) + 1
        salah(sid, kode, detail)

    def lokasi(s):
        mk = ((s.get("mt") or {}).get("marker") or [])
        return mk[0].get("lokasi") if mk and isinstance(mk[0], dict) else None

    # ---------- ledger + berkas still
    led, led_paths = baca_ledger(plan_dir, ledger)
    still_dir = os.path.join(plan_dir, "still")
    catatan.append(("-", f"[gerbang-animatic] ledger dibaca apa adanya: {', '.join(led_paths) or '(tidak ada)'} "
                         f"({len(led)} baris still)"))

    def bukti_generate(f):
        import glob
        stem = f[:-4] if f.endswith(".png") else f
        return sorted(glob.glob(os.path.join(still_dir, f"media-generation-{stem}-*.json")))

    # ---------- S9 (map-timeline §2)
    for eid, e in ev_first.items():
        s = ev_shot[eid]
        sid = s.get("id") or "-"
        if not dalam(sid):
            continue
        p = e.get("panel") or {}
        f = _berkas_still(p.get("aset"))
        L = led.get(f) if f else None
        if L is not None and L.get("_ai"):
            if p.get("label_ai") is not True:
                g(sid, "s9-label-ai", f"aset {f} di ledger ai_generated: true, tetapi event.panel.label_ai = "
                                      f"{p.get('label_ai')!r} (wajib true)")
            if p.get("asal") == "artefak-data":
                g(sid, "s9-asal", f"aset {f} di ledger ai_generated: true, tetapi event.panel.asal = 'artefak-data'")
        if s.get("kelas") == "ARTEFAK-DATA" and f:
            if L is not None and L.get("_ai"):
                g(sid, "s9-artefak-generate", f"kelas ARTEFAK-DATA tetapi aset {f} di ledger ai_generated: true")
            bg = bukti_generate(f)
            if bg and os.path.exists(os.path.join(still_dir, f)):
                g(sid, "s9-artefak-generate",
                  f"kelas ARTEFAK-DATA tetapi aset {f} ada di still/ dengan rekam generate "
                  f"({os.path.basename(bg[0])}); ledger: "
                  f"{'tanpa baris' if L is None else 'ai_generated ' + str(L.get('_ai'))} — aset ini generate; nilai shot "
                  "generate: kelas ILUSTRASI-GENERATE, rute generate, metode GEMINI-GENERATE, pengeksekusi "
                  "kowalski-browser, event.panel.asal ai-ala-delacroix, event.panel.label_ai true (map-timeline §2)")
    bl = builders if builders is not None else _builder_default(plan_dir)
    catatan.append(("-", f"[s9] builder dipindai: {', '.join(bl) or '(tidak ada — set --builder / MC_BUILDER)'}"))
    for b in bl:
        gb, kand = cek_builder_s9(b)
        for i, jenis, isi in gb:
            g(f"{os.path.basename(b)}:{i}", f"s9-builder-{jenis}", f"builder dilarang menimpa plan / memuat teks layar "
                                                                 f"literal (map-timeline §2): {isi}")
        if kand:
            catatan.append((os.path.basename(b), "[s9-tinjau-mata] literal huruf besar (kandidat teks tag di builder, "
                                                 "tinjau mata): " + ", ".join(f"{i}:{s!r}" for i, s in kand[:20])
                            + ("…" if len(kand) > 20 else "")))

    # ---------- urutan rel (event + tag_tanpa_vo) dalam urutan tayang
    urut = {s.get("id"): i for i, s in enumerate(sh)}
    rel = []      # (pos, id, tanggal, teks, tempat, pendamping_dari, kilas_balik, presisi, bab, sid)
    for eid, e in ev_first.items():
        s = ev_shot[eid]
        r = e.get("rel")
        if isinstance(r, dict):
            rel.append((urut[s.get("id")], eid, r.get("tanggal"), r.get("teks"), lokasi(s), e.get("pendamping_dari"),
                        bool(r.get("kilas_balik")), e.get("tanggal_presisi"), s.get("bab") or "", s.get("id"),
                        bool(r.get("lompat_maju"))))
    for t in plan.get("tag_tanpa_vo") or []:
        if isinstance(t, dict) and isinstance(t.get("rel"), dict) and t.get("host_shot") in urut:
            hs = sh[urut[t["host_shot"]]]
            tp = t.get("tag_peta") or {}
            rel.append((urut[t["host_shot"]] + 0.5, t.get("id"), t["rel"].get("tanggal"), t["rel"].get("teks"),
                        tp.get("lokasi") or tp.get("polity"), None, bool(t["rel"].get("kilas_balik")), None,
                        hs.get("bab") or "", t["host_shot"], False))
    rel.sort(key=lambda x: x[0])

    # ---------- K2 (kartu pendamping)
    for a, b in zip(rel, rel[1:]):
        if a[2] == b[2] and a[4] == b[4] and a[2] and not a[5] and not b[5] and dalam(b[9]):
            g(b[9], "k2-entri-ganda", f"entri rel {a[1]} dan {b[1]} berturut-turut bertanggal + bertempat sama "
                                      f"(\"{b[2]}\", {b[4]}) tanpa salah satunya kartu pendamping — tulis event.rel: null "
                                      "+ event.pendamping_dari: <induk> (K2=B)")
    for eid, e in ev_first.items():
        pd = e.get("pendamping_dari")
        sid = ev_shot[eid].get("id") or "-"
        if not pd or not dalam(sid):
            continue
        ind = ev_first.get(pd)
        if ind is None:
            g(sid, "k2-induk-tak-ada", f"{eid}.pendamping_dari = {pd!r} menunjuk event yang tidak ada")
        elif not isinstance(ind.get("rel"), dict):
            g(sid, "k2-induk-tak-berrel", f"{eid}.pendamping_dari = {pd} menunjuk event tanpa entri rel")
        if e.get("rel") is not None:
            g(sid, "k2-pendamping-berrel", f"kartu pendamping {eid} wajib event.rel: null (sekarang {e.get('rel')!r})")
        if ind is not None and e.get("ticker") != ind.get("ticker"):
            g(sid, "k2-ticker", f"kartu pendamping {eid} ticker {e.get('ticker')!r} != ticker induk {pd} {ind.get('ticker')!r}")

    # ---------- K3 (kilas balik + lompat-maju; vonis Opus 2026-12-09)
    # "Tanggal terbesar" per SEKSI (bab utuh) + satu pembanding lintas seksi
    # untuk entri pertama tiap seksi. Lompat-maju (awal interval > akhir
    # rentang_bab[Bagian]) tidak menaikkan maks, bukan pembanding, dan tidak
    # boleh bertanda kilas balik. tag_tanpa_vo TIDAK dihitung (rail hanya
    # menampilkan mt.rel.tampil = id event); pointer prolog bertanggal ""
    # dilewati (bukan GAGAL).
    rentang_bab = plan.get("rentang_bab") or {}
    def _tgl(s):
        y, m, d = (int(v) for v in str(s).split("-"))
        return (y, m, d)
    # BUG 2026-12-10 (rakit segmen-01): nama `rentang` di sini dulu menimpa parameter
    # `rentang` (set id shot) sehingga lambda `dalam()` di atas — yang menangkap
    # `rentang` lewat closure — memeriksa `sid in {}` (dict batas bab) dan SEMUA
    # cek sesudah K3 (S7, B3-b, R6, R3, S5/S6) diam-diam dilewati bila --rentang
    # diberikan (S7 wash-telat SH015 lolos). Kini memakai nama sendiri.
    rentang_k3 = {}
    for _b, (_a, _z) in rentang_bab.items():
        try:
            rentang_k3[_b] = (_tgl(_a), _tgl(_z))
        except (ValueError, AttributeError):
            g("-", "k3-rentang-bab", f"plan.rentang_bab[{_b!r}] tidak terbaca: {_a!r}–{_z!r}")
    if not rentang_k3:
        g("-", "k3-rentang-bab", "plan.rentang_bab tidak ada — kilas balik/lompat-maju tidak bisa diputuskan (K3)")
    else:
        def bab_besar_k3(b):
            b = (b or "").upper()
            return b if b in BAB_PROLOG or "." not in b else b.split(".")[0]
        m_seksi, p_bagian = {}, {}
        for x in rel:
            _, eid, tgl, teks, _, _, kb, pres, bab, sid, lm = x
            if eid.startswith("tg_"):
                continue  # tag_tanpa_vo bukan entri rel
            if not tgl:
                continue  # pointer prolog tanpa tanggal (B3 (5))
            iv = _tanggal_interval(tgl, pres)
            bb = bab_besar_k3(bab)
            if iv is None:
                if dalam(sid):
                    g(sid, "k3-tanggal-tak-terbaca", f"rel.tanggal {tgl!r} ({eid}) tidak terbaca — kilas balik tidak bisa diputuskan")
                continue
            lm_harus = bb in rentang_k3 and iv[0] > rentang_k3[bb][1]
            if dalam(sid):
                if lm_harus and not lm:
                    g(sid, "k3-lompat-maju-tanpa-tanda",
                      f"{eid} \"{tgl} · {teks}\" melompat ke luar rentang bab {bb} "
                      f"({rentang_bab[bb][0]}–{rentang_bab[bb][1]}) — wajib event.rel.lompat_maju: true (K3)")
                elif lm and not lm_harus:
                    g(sid, "k3-lompat-maju-palsu",
                      f"{eid} \"{tgl} · {teks}\" bertanda lompat_maju tetapi awal interval tidak melewati akhir rentang bab {bb}")
                if lm_harus and kb:
                    g(sid, "k3-lompat-maju-berkilas-balik",
                      f"{eid} lompat-maju tidak boleh sekaligus bertanda kilas_balik (K3)")
            if lm_harus:
                continue
            if bab not in m_seksi:
                p = p_bagian.get(bb)
                harus = p is not None and iv[1] < p[0]
                if dalam(sid):
                    if harus and not kb:
                        g(sid, "k3-kilas-balik-tanpa-tanda",
                          f"{eid} \"{tgl} · {teks}\" lebih awal dari \"{p[2]}\" ({p[1]}) yang sudah tampil di rel bab {bb} — "
                          "wajib event.rel.kilas_balik: true (K3)")
                    elif kb and not harus:
                        g(sid, "k3-kilas-balik-palsu",
                          f"{eid} \"{tgl} · {teks}\" bertanda kilas_balik tetapi tidak lebih awal dari tanggal terbesar rel seksi {bab}")
                m_seksi[bab] = iv[0]
            else:
                harus = iv[1] < m_seksi[bab]
                if dalam(sid):
                    if harus and not kb:
                        g(sid, "k3-kilas-balik-tanpa-tanda",
                          f"{eid} \"{tgl} · {teks}\" lebih awal dari tanggal terbesar seksi {bab} — "
                          "wajib event.rel.kilas_balik: true (K3)")
                    elif kb and not harus:
                        g(sid, "k3-kilas-balik-palsu",
                          f"{eid} \"{tgl} · {teks}\" bertanda kilas_balik tetapi tidak lebih awal dari tanggal terbesar seksi {bab}")
                if iv[0] > m_seksi[bab]:
                    m_seksi[bab] = iv[0]
            p_bagian[bb] = (iv[0], eid, tgl)

    # ---------- S7 (wash pertama)
    pertama = {}
    for s in sh:
        for slug, v in ((s.get("mt") or {}).get("k") or {}).items():
            if v == 1 and slug not in pertama:
                pertama[slug] = s.get("id")
    data7 = {}
    for slug, sid in pertama.items():
        data7.setdefault(sid, []).append(slug)
    # s7-daftar hanya bermakna untuk plan episode penuh (pilot): daftar S7
    # mengunci nomor shot episode penuh. Plan segmen (penomoran sendiri, hanya
    # sebagian wash episode) tidak dibandingkan — 2026-12-10, rakit segmen-01:
    # sebelumnya tiap segmen selalu GAGAL 2 pelanggaran palsu (SH015 segmen vs
    # SH026 pilot). Syarat: semua shot S7 ada di plan (= episode penuh).
    if set(WASH_PERTAMA_S7) <= set(urut):
        if {k: sorted(v) for k, v in data7.items()} != {k: sorted(v) for k, v in WASH_PERTAMA_S7.items()}:
            g("-", "s7-daftar", f"shot wash pertama di plan {dict(sorted(data7.items()))} != daftar skill S7 "
                                f"{WASH_PERTAMA_S7} — perbarui skill atau plan")
    else:
        catatan.append(("-", "[s7-daftar-dilewati] plan bukan episode penuh (shot S7 tidak lengkap) — "
                             "daftar wash pertama tidak dibandingkan; wash pertama plan diperiksa per shot di bawah"))
    # Pemeriksaan field/waktu memakai wash pertama AKTUAL plan (data7), bukan
    # kunci hardcode episode penuh — sebelumnya SH015 segmen tidak pernah
    # diperiksa (loop hanya memakai kunci pilot) sehingga wash-telat aslinya
    # lolos dari lint; untuk pilot data7 == WASH_PERTAMA_S7 sehingga perilaku
    # tidak berubah.
    # Butir 6 Opus (2026-12-12): geser panel DICABUT (ambang 0), wash tidak
    # boleh mulai sebelum shot-nya, selesai >=0,15 dtk sebelum panel masuk,
    # kamera mulai di t_mulai_s, jeda napas tepat 1,2 + jeda_alasan sah.
    # Plan lama S1/S2 (geser 0,4 + wash sebelum shot) GAGAL di sini — itu
    # utang retrofit (S1 v11 / S2 render penutup), bukan diloloskan.
    wash_sudah = set(plan.get("wash_sudah") or [])
    for sid in sorted(data7):
        if sid not in urut or not dalam(sid):
            continue
        s = sh[urut[sid]]
        mt = s.get("mt") or {}
        w = mt.get("wash") if isinstance(mt.get("wash"), dict) else {}
        mulai = w.get("mulai_s", mt.get("wash_mulai_s"))
        dur = w.get("durasi_dtk", mt.get("durasi_wash_dtk"))
        p = ((s.get("event") or {}).get("panel") or {})
        masuk, aktual = p.get("masuk_s"), p.get("masuk_s_aktual")
        diag = (f"t_mulai_s={s.get('t_mulai_s')}, panel masuk_s={masuk}, masuk_s_aktual={aktual}"
                + (f" (jarak potong->panel {aktual - s['t_mulai_s']:+.3f} dtk)"
                   if isinstance(aktual, (int, float)) and isinstance(s.get("t_mulai_s"), (int, float)) else ""))
        slugs = data7.get(sid) or []
        if slugs and all(slug in wash_sudah for slug in slugs) and not w:
            catatan.append((sid, f"[s7-wash-sudah] wash pertama {', '.join(slugs)} "
                                 "sudah terjadi di segmen sebelum ini (plan.wash_sudah, "
                                 "pengecualian L-S3-1) — field wash tidak dituntut"))
            continue
        if not isinstance(mulai, (int, float)) or not isinstance(dur, (int, float)):
            g(sid, "s7-field-wash-hilang", f"wash pertama tanpa mt.wash.mulai_s / mt.wash.durasi_dtk di plan — "
                                           f"S7 tidak bisa dibuktikan; {diag}")
            continue
        if not isinstance(aktual, (int, float)) or not isinstance(masuk, (int, float)):
            # Wash pertama di TENGAH event (vonis Opus 2026-12-12, V035/V068a/
            # V070): shot lanjutan tanpa panel sendiri (event null, rel.aktif
            # menunjuk event yang panelnya sudah masuk di shot sebelumnya) —
            # tidak ada panel yang bisa ditunggu, jadi periksa hanya durasi
            # 0,8–1,0 dtk dan mulai >= t_mulai_s. Shot pembawa event yang
            # panelnya hilang BUKAN tengah event: tetap s7-panel GAGAL.
            rel_aktif = ((mt.get("rel") or {}).get("aktif"))
            induk = ev_shot.get(rel_aktif) if rel_aktif else None
            tengah_event = (
                not s.get("event")
                and induk is not None
                and urut.get(induk.get("id"), 10 ** 9) < urut.get(sid, -1)
                and (w.get("slug") in slugs if w.get("slug") else True))
            if tengah_event:
                if not 0.8 <= dur <= 1.0:
                    g(sid, "s7-durasi", f"durasi wash tengah event {dur} dtk di luar 0,8–1,0 dtk")
                t_mulai = s.get("t_mulai_s")
                if isinstance(t_mulai, (int, float)) and mulai < t_mulai - 1e-6:
                    g(sid, "s7-wash-sebelum-shot",
                      f"wash_mulai {mulai} < t_mulai_s {t_mulai} — pre-roll dilarang (butir 6)")
                catatan.append((sid, f"[s7-tengah-event] wash pertama {', '.join(slugs)} "
                                     f"di tengah event {rel_aktif} tanpa panel sendiri — "
                                     f"diperiksa durasi {dur} dtk (0,8–1,0) + mulai {mulai} "
                                     f">= t_mulai_s {s.get('t_mulai_s')} (vonis Opus 2026-12-12)"))
                continue
            g(sid, "s7-panel", f"shot wash pertama tanpa event.panel.masuk_s/_aktual; {diag}")
            continue
        if not 0.8 <= dur <= 1.0:
            g(sid, "s7-durasi", f"durasi wash {dur} dtk di luar 0,8–1,0 dtk")
        t_mulai = s.get("t_mulai_s")
        if isinstance(t_mulai, (int, float)) and mulai < t_mulai - 1e-6:
            g(sid, "s7-wash-sebelum-shot",
              f"wash_mulai {mulai} < t_mulai_s {t_mulai} — pre-roll dilarang (butir 6)")
        if mulai + dur + 0.15 > masuk + 1e-6:
            g(sid, "s7-wash-telat",
              f"wash_mulai {mulai} + durasi {dur} + margin 0,15 = {mulai + dur + 0.15:.3f} "
              f"> masuk_s {masuk} — beri jeda napas pra-VO 1,2 dtk")
        if aktual - masuk > 1e-6:
            g(sid, "s7-geser", f"masuk_s_aktual − masuk_s = {aktual - masuk:.3f} dtk > 0 "
                               "(geser panel dicabut, butir 6)")
        if isinstance(p.get("s7_geser_dtk"), (int, float)) and p["s7_geser_dtk"] > 1e-6:
            g(sid, "s7-geser", f"event.panel.s7_geser_dtk = {p['s7_geser_dtk']} wajib 0 (butir 6)")
        kam_mulai = (mt.get("kamera") or {}).get("mulai_s")
        if isinstance(t_mulai, (int, float)) and isinstance(kam_mulai, (int, float)) \
                and abs(kam_mulai - t_mulai) > 1e-6:
            g(sid, "s7-kamera", f"mt.kamera.mulai_s {kam_mulai} != t_mulai_s {t_mulai} "
                                "pada shot wash pertama")
    # Jeda napas di shot mana pun: tepat 1,2 dtk + alasan sah.
    for s in sh:
        sid = s.get("id") or "-"
        if not dalam(sid):
            continue
        jeda = s.get("jeda_pra_vo_dtk") or 0.0
        if isinstance(jeda, (int, float)) and jeda > 1e-6:
            if abs(jeda - 1.2) > 1e-6:
                g(sid, "s7-jeda", f"jeda_pra_vo_dtk {jeda} != 1,2 dtk (jeda napas S7)")
            if s.get("jeda_alasan") not in ("sapuan_bab", "transit_z", "lompat_narasi"):
                g(sid, "s7-jeda-alasan",
                  f"shot berjeda {jeda} dtk tanpa jeda_alasan sah "
                  f"(sapuan_bab/transit_z/lompat_narasi): {s.get('jeda_alasan')!r}")

    # ---------- butir 6b (2026-12-10): panel tampil min 6 dtk — LEGACY ep1 saja,
    # dicabut ep2+ (panel rapat terikat kata kunci VO; lihat PANEL_MIN_S)
    if episode >= 2:
        catatan.append(("-", "[panel-min6] DICABUT ep2+: selang panel >=6,0 dtk legacy ep1, "
                             "panel ep2+ mengikuti kata kunci VO (<=1 dtk)"))
    else:
        _p6_kecuali = []
        for sid, kode, det in cek_panel_min6(sh, _p6_kecuali):
            if dalam(sid):
                g(sid, kode, det)
        for sid, kode, det in _p6_kecuali:
            if dalam(sid):
                catatan.append((sid, f"[{kode}] {det}"))

    # ---------- B3-b (tanggal di layar)
    # Pencarian direktori-event.md (akar T3, 2026-12-11): flag --direktori,
    # lalu <plan_dir>/direktori-event.md, lalu <plan_dir>/../direktori-event.md
    # (plan segmen memakai direktori episode induk). Bila tidak ditemukan dan
    # plan di bawah produksi-1204, itu PELANGGARAN (b3b-direktori-tidak-ditemukan);
    # di luar 1204, butir (4) dilewati dengan catatan seperti sebelumnya.
    dir_tgl = {}
    dcands = ([direktori] if direktori else []) + [os.path.join(plan_dir, "direktori-event.md"),
                                                   os.path.join(plan_dir, "..", "direktori-event.md")]
    dpath = next((c for c in dcands if c and os.path.isfile(c)), None)
    if dpath is None:
        detail = ("direktori-event.md tidak ditemukan di " + ", ".join(dcands) +
                  " — butir (4) B3-b tidak bisa dicek")
        if _di_bawah_produksi_1204(plan_path):
            g("-", "b3b-direktori-tidak-ditemukan", detail + " (plan produksi-1204 wajib punya direktori; akar T3)")
        else:
            catatan.append(("-", f"[b3b] {detail}"))
    else:
        try:
            for ln in open(dpath, encoding="utf-8"):
                m = re.match(r"^\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|", ln)
                if m:
                    dir_tgl.setdefault(int(m.group(1)), m.group(2))
        except OSError:
            if _di_bawah_produksi_1204(plan_path):
                g("-", "b3b-direktori-tidak-terbaca",
                  f"[b3b] direktori-event.md tidak terbaca di {dpath} — butir (4) tidak bisa dicek (akar T3)")
            else:
                catatan.append(("-", f"[b3b] direktori-event.md tidak terbaca di {dpath} — butir (4) tidak bisa dicek"))
    for eid, e in ev_first.items():
        s = ev_shot[eid]
        sid = s.get("id") or "-"
        if not dalam(sid):
            continue
        ts = str(e.get("tanggal_sumber") or "")
        r = e.get("rel") if isinstance(e.get("rel"), dict) else {}
        if ts.startswith("jangkar-") and (e.get("ticker") or r.get("tanggal")):
            g(sid, "b3b-jangkar", f"{eid} tanggal_sumber {ts!r} (tanggal pinjaman) dipakai ticker {e.get('ticker')!r} / "
                                  f"rel {r.get('tanggal')!r} — wajib menunjuk entri direktori/lembar fakta (B3 (1))")
        if e.get("tanggal_presisi") == "hari":
            m = re.match(r"direktori#(\d+)", ts)
            if not m:
                g(sid, "b3b-hari-tanpa-entri", f"{eid} presisi 'hari' tetapi tanggal_sumber {ts!r} bukan entri "
                                               "direktori/lembar fakta — hari tidak bisa dibuktikan (B3 (4))")
            elif dir_tgl:
                dt = dir_tgl.get(int(m.group(1)))
                if dt is None:
                    g(sid, "b3b-hari-tanpa-entri", f"{eid} {ts} tidak ditemukan di direktori-event.md")
                elif not re.match(r"^\s*\d{1,2}(\s*[–\-]\s*\d{1,2})?\s+\w", dt):
                    g(sid, "b3b-hari-tanpa-hari", f"{eid} presisi 'hari' tetapi direktori #{m.group(1)} hanya mencatat "
                                                  f"\"{dt}\" (tanpa hari) — B3 (4)")
        if (s.get("bab") or "").upper() in BAB_PROLOG and e.get("direktori") in (None, "") and \
                (e.get("ticker") or r.get("tanggal")):
            g(sid, "b3b-pointer-prolog-bertanggal",
              f"{eid} pointer topik prolog (tanpa entri direktori) bertanggal: ticker {e.get('ticker')!r}, "
              f"rel {r.get('tanggal')!r} — wajib kosong (B3 (5))")
    for s in sh:
        sid = s.get("id") or "-"
        mt = s.get("mt") or {}
        if (s.get("bab") or "").upper() not in BAB_PROLOG or s.get("event") or not dalam(sid):
            continue
        akt = (mt.get("rel") or {}).get("aktif")
        if mt.get("ticker") and akt in ev_first and ev_first[akt].get("direktori") in (None, ""):
            g(sid, "b3b-pointer-prolog-bertanggal",
              f"ticker {mt.get('ticker')!r} menampilkan tanggal untuk pointer topik prolog {akt} — B3 (5)")

    # ---------- R6 (pointer wilayah: tipe + jenis wajib eksplisit)
    # Heuristik WILAYAH_DIKENAL DIBUANG (vonis Opus 2026-12-09): marker tanpa
    # tipe = GAGAL; wilayah wajib jenis "wilayah", titik wajib jenis
    # capital/city/battle. Cek marker DAN marker_lampau (tipe saja di lampau).
    for s in sh:
        sid = s.get("id") or "-"
        if not dalam(sid):
            continue
        for i, mk in enumerate((s.get("mt") or {}).get("marker") or []):
            if not isinstance(mk, dict):
                continue
            tipe = mk.get("tipe")
            lok = str(mk.get("lokasi") or "")
            if tipe not in ("titik", "wilayah"):
                g(sid, "r6-tipe-hilang", f"mt.marker[{i}] {lok!r} tanpa mt.marker.tipe ('titik'/'wilayah') — tulis tipe (R6)")
            elif tipe == "wilayah" and mk.get("jenis") != "wilayah":
                g(sid, "r6-wilayah-jenis", f"mt.marker[{i}] {lok!r} pointer WILAYAH memakai jenis {mk.get('jenis')!r} — wajib jenis 'wilayah' (R6)")
            elif tipe == "titik" and mk.get("jenis") not in SIMBOL_TITIK:
                g(sid, "r6-titik-jenis", f"mt.marker[{i}] {lok!r} pointer TITIK memakai jenis {mk.get('jenis')!r} — wajib capital/city/battle (R6)")
        for i, mk in enumerate((s.get("mt") or {}).get("marker_lampau") or []):
            if not isinstance(mk, dict):
                continue
            tipe = mk.get("tipe")
            lok = str(mk.get("lokasi") or "")
            if tipe not in ("titik", "wilayah"):
                g(sid, "r6-tipe-hilang", f"mt.marker_lampau[{i}] {lok!r} tanpa tipe ('titik'/'wilayah') — tulis tipe (R6)")

    # ---------- urutan still yang dirujuk plan
    stills = []   # (sid, berkas, tempat)
    for eid, e in ev_first.items():
        s = ev_shot[eid]
        f = _berkas_still((e.get("panel") or {}).get("aset"))
        if f and (f in led or os.path.exists(os.path.join(still_dir, f))):
            stills.append((s.get("id"), f, lokasi(s), urut[s.get("id")]))
    stills.sort(key=lambda x: x[3])
    belum = sum(1 for eid, e in ev_first.items() if _berkas_still((e.get("panel") or {}).get("aset"))
                and dalam(ev_shot[eid].get("id")) and not any(x[1] == _berkas_still(e["panel"]["aset"]) for x in stills))
    if belum:
        catatan.append(("-", f"[s56/r3] {belum} aset panel di rentang belum punya still (tidak ada di ledger maupun still/) — "
                             "tidak diperiksa sampai still dibuat"))

    # ---------- S5/S6-a (QC ledger)
    for sid, f, _, _ in stills:
        if not dalam(sid):
            continue
        L = led.get(f)
        if L is None:
            g(sid, "s56-tanpa-baris-ledger", f"still {f} ada di still/ dan dirujuk plan, tetapi tidak punya baris ledger")
            continue
        hilang = [k for k in QC_FIELD if not L.get(k)]
        if hilang:
            g(sid, "s56-field-qc-hilang", f"still {f}: field ledger {', '.join(hilang)} belum ada (wajib LOLOS|GAGAL; "
                                          "qc_wajah_bernama boleh tidak-ada)")
        for k in QC_FIELD:
            v = (L.get(k) or "").strip().upper()
            if not v:
                continue
            sah = ("LOLOS", "GAGAL", "TIDAK-ADA") if k == "qc_wajah_bernama" else ("LOLOS", "GAGAL")
            if v.split()[0] not in sah:
                g(sid, "s56-nilai-qc", f"still {f}: {k} = {L.get(k)!r} bukan {'|'.join(sah)}")
            elif v.startswith("GAGAL"):
                g(sid, "s56-qc-gagal", f"still {f}: {k} = {L.get(k)!r}")

    # ---------- R3 (variasi berurutan)
    for a, b in zip(stills, stills[1:]):
        if not dalam(b[0]) or a[2] != b[2] or not a[2]:
            continue
        La, Lb = led.get(a[1]) or {}, led.get(b[1]) or {}
        ta = tuple((La.get(k) or "").strip().lower() for k in R3_FIELD)
        tb = tuple((Lb.get(k) or "").strip().lower() for k in R3_FIELD)
        if not all(ta) or not all(tb):
            g(b[0], "r3-field-hilang", f"still berurutan {a[1]} -> {b[1]} bertempat sama ({b[2]}) tetapi ledger tanpa "
                                       f"triple {'/'.join(R3_FIELD)} lengkap — variasi tidak bisa dibuktikan")
        elif ta == tb:
            g(b[0], "r3-triple-sama", f"still berurutan {a[1]} -> {b[1]} bertempat sama ({b[2]}) dengan "
                                      f"{'/'.join(R3_FIELD)} identik {ta}")
    if stills:
        catatan.append(("-", "[r3] susunan figur utama still berurutan bertempat sama WAJIB dicek mata (tidak diotomasi)"))
    ring = ", ".join(f"{k.upper()}={v}" for k, v in sorted(hit.items())) or "0"
    catatan.append(("-", f"[gerbang-animatic] pelanggaran per gerbang: {ring}"
                         + (f"; rentang dilaporkan {min(rentang, key=lambda x: urut.get(x, 0))}–"
                            f"{max(rentang, key=lambda x: urut.get(x, 0))}" if rentang else "; rentang: seluruh plan")))


SKEMA_SHOT = {
    "id": "string, unik (mis. SH01)",
    "baris": "list id baris naskah yang dicakup shot ini (mis. [\"S06\"])",
    "jenis_beat": "salah satu JENIS_BEAT",
    "kelas": "salah satu KELAS — keputusan kelas visual, dikunci saat rencana",
    "rute": "salah satu RUTE — cara kelas itu diisi",
    "klaim_narasi": "klaim yang dibawa baris naskah (satu sumber kebenaran, dirujuk by ID)",
    "bukti_visual": "bukti yang wajib terlihat di frame untuk membuktikan klaim itu",
    "perangkat": "null, atau {ref: id perangkat, progres: status progres pada kemunculan ini}",
    "durasi": "angka > 0 — anggaran durasi shot (detik)",
    "alasan_penyimpangan": "string bila kelas menyimpang dari bawaan jenis beat-nya; selain itu null/kosong",
    "catatan": "string bebas (opsional)",
    "gerak": "opsional: diam | kamera | isi | bangun | parallax (nilai lain = pelanggaran gerak-tak-sah)",
    "peran_ritme": "opsional: biasa | hold | montase (nilai lain = pelanggaran gerak-tak-sah)",
    "alasan_diam": "wajib (tak kosong) bila kelas PETA/SKEMA ber-gerak=diam, selain itu opsional",
    "benda_bergerak_utama": "kartu beat: apa yang bergerak; wajib bila durasi >= 8 dan versi_skema == 2",
    "keadaan_awal_akhir": "kartu beat: keadaan awal -> akhir; wajib bila durasi >= 8 dan versi_skema == 2",
    "label_layar": "teks label ILUSTRASI di layar; wajib non-kosong bila kelas ILUSTRASI-GENERATE dan versi_skema == 2 (perbaikan C6/A1, 2026-12-03)",
    "brief": "brief gambar (klaim_narasi + yang TIDAK boleh diklaim); wajib non-kosong bila kelas ILUSTRASI-GENERATE dan versi_skema == 2 (perbaikan C6/A1, 2026-12-03)",
    "aset_ref": "opsional: id/path aset yang dimaksud; aset sama muncul di >2 shot = pelanggaran aset-ulang kecuali shot ke-3+ ber-crop_detail (perbaikan C3/A5, 2026-12-03)",
    "crop_detail": "opsional: crop/detail yang jelas berbeda dari pemakaian lain aset yang sama + klaim_narasi berbeda; wajib pada shot ke-3+ pemakai aset_ref yang sama (perbaikan C3/A5, 2026-12-03)",
    "metode": "WAJIB (sadar-alat): metode eksekusi konkret dari kosakata tertutup METODE — string (satu langkah) atau list string (banyak langkah, mis. generate lalu parallax); hilang/di luar kosakata = pelanggaran tanpa-metode",
    "pengeksekusi": "WAJIB (sadar-alat): siapa yang benar-benar mengeksekusi (agen-produksi | footage-finder | kowalski-browser | skrip-renderer) — string, atau list sama panjang dengan metode bila banyak langkah; GEMINI-GENERATE/I2V wajib kowalski-browser (generate-salah-pengeksekusi)",
}


def muat(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def lint(path, rentang=None, builders=None, ledger=None, peta_dir=None, direktori=None, episode=0):
    try:
        plan = muat(path)
    except OSError as e:
        print(f"# berkas tidak terbaca: {e}")
        print("RENCANA: GAGAL")
        return 1
    except json.JSONDecodeError as e:
        print(f"# JSON tidak sah: {e}")
        print("RENCANA: GAGAL")
        return 1

    temuan = []   # (penunjuk, kode, detail) — pelanggaran, menggagalkan
    catatan = []  # (penunjuk, detail) — peringatan, tidak menggagalkan

    def salah(sid, kode, detail):
        temuan.append((sid, kode, detail))

    if not isinstance(plan, dict):
        salah("-", "skema", "akar berkas harus objek JSON")
        plan = {}
    # Adapter format produksi blok/baris (audit Duet 2026-12-15): petakan ke
    # skema lint tanpa mengarang field yang tidak ada (kelas/rute/klaim tetap
    # kosong dan akan dilaporkan GAGAL dengan jujur, bukan false pass).
    if isinstance(plan.get("blok"), list) and "shots" not in plan:
        _shots, _ids = [], []
        for _b in plan["blok"]:
            for _s in _b.get("shots", []):
                _ids.append(_s.get("kode"))
                _shots.append({"id": _s.get("kode"), "baris": [_s.get("kode")],
                               "durasi": (_s.get("vo") or {}).get("durasi_dtk"),
                               "teks": _s.get("teks", "")})
        plan = dict(plan); plan["shots"] = _shots
        plan["naskah"] = {"baris": _ids}
        catatan.append(("-", "adapter blok/baris: %d shot dipetakan; field kelas/rute/klaim tidak ada di format produksi" % len(_shots)))
    naskah = plan.get("naskah") or {}
    baris_sah = naskah.get("baris")
    if not isinstance(baris_sah, list) or not baris_sah:
        salah("-", "skema", "naskah.baris harus list id baris naskah terkunci (cakupan diperiksa terhadap daftar ini)")
        baris_sah = []
    shots = plan.get("shots")
    if not isinstance(shots, list) or not shots:
        salah("-", "skema", "shots harus list berisi minimal satu shot")
        shots = []
    perangkat = plan.get("perangkat") or []
    # Pengecualian map-timeline (2026-12-08): rencana ber-format "map-timeline"
    # memakai metode PETA-V4 untuk semua shot PETA; PETA-SATELIT dilarang
    # (citra satelit modern = anakronisme untuk 1204).
    is_map_timeline = plan.get("format") == "map-timeline"
    if not episode:  # tebak episode: field episode, else proyek Baghdad/1258 = ep2, else ep1 legacy
        import re as _re
        episode = plan.get("episode") or (2 if _re.search(r"1258|Baghdad", str(plan.get("proyek", ""))) else 1)

    # --- skema per shot + aturan kelas ---
    ids = set()
    tercakup = set()
    for i, s in enumerate(shots):
        if not isinstance(s, dict):
            salah(f"shots[{i}]", "skema", "shot harus objek")
            continue
        sid = s.get("id") or f"shots[{i}]"
        if not s.get("id"):
            salah(sid, "skema", "id shot hilang")
        elif s["id"] in ids:
            salah(sid, "skema", "id shot ganda")
        ids.add(s.get("id"))

        baris = s.get("baris")
        if not isinstance(baris, list) or not baris:
            salah(sid, "skema", "baris harus list berisi minimal satu id baris naskah")
            baris = []
        for b in baris:
            if b not in baris_sah:
                salah(sid, "skema", f"baris {b} tidak ada di naskah.baris")
            tercakup.add(b)

        jenis = s.get("jenis_beat")
        if jenis not in JENIS_BEAT:
            salah(sid, "skema", f"jenis_beat {jenis!r} tidak dikenal (pilihan: {', '.join(JENIS_BEAT)})")

        kelas = s.get("kelas")
        if kelas not in KELAS:
            salah(sid, "tanpa-kelas", f"kelas {kelas!r} kosong/tidak dikenal — setiap shot wajib punya kelas visual terkunci "
                                      f"(pilihan: {', '.join(KELAS)})")
        rute = s.get("rute")
        if rute not in RUTE:
            salah(sid, "skema", f"rute {rute!r} tidak dikenal (pilihan: {', '.join(RUTE)})")

        if not (s.get("klaim_narasi") or "").strip():
            salah(sid, "skema", "klaim_narasi kosong — klaim ditulis sekali di sini, tahap sesudahnya merujuk, tidak menulis ulang")
        if not (s.get("bukti_visual") or "").strip():
            salah(sid, "skema", "bukti_visual kosong — tuntutan bukti harus dinyatakan saat rencana, bukan ditemukan saat pencarian")
        dur = s.get("durasi")
        if not isinstance(dur, (int, float)) or isinstance(dur, bool) or dur <= 0:
            salah(sid, "skema", f"durasi {dur!r} harus angka > 0")

        alasan = (s.get("alasan_penyimpangan") or "").strip()

        # Aturan kejujuran kelas (mode-dokumenter.md §3)
        if kelas == "ARTEFAK-DATA" and rute in RUTE and rute != "berkas-asli":
            salah(sid, "artefak-bukan-asli",
                  f"kelas ARTEFAK-DATA dengan rute {rute!r} — artefak data selalu berkas asli (rute 'berkas-asli'), "
                  "tidak pernah digambar atau di-generate ulang")
        if jenis == "DATA" and kelas == "ILUSTRASI-GENERATE":
            salah(sid, "data-digambar-ulang",
                  "beat DATA direncanakan sebagai ILUSTRASI-GENERATE — data adalah bukti: pakai berkas aslinya "
                  "(ARTEFAK-DATA) atau gambar ulang angkanya sebagai SKEMA dari lembar fakta")
        if kelas == "POTONGAN-KORAN" and rute in RUTE and rute not in RUTE_ASLI:
            salah(sid, "data-digambar-ulang",
                  f"kelas POTONGAN-KORAN dengan rute {rute!r} — potongan koran yang dihadirkan sebagai bukti harus berkas aslinya")
        if jenis == "LOKASI" and kelas in KELAS and kelas != "PETA" and not alasan:
            salah(sid, "lokasi-bukan-peta",
                  f"beat LOKASI berkelas {kelas} tanpa alasan_penyimpangan — peta adalah bawaan pertama untuk beat lokasi; "
                  "menyimpang boleh, alasannya wajib tertulis")

        if jenis == "PERJALANAN" and kelas in KELAS and kelas != "PETA" and not alasan:
            salah(sid, "lokasi-bukan-peta",
                  f"beat PERJALANAN berkelas {kelas} tanpa alasan_penyimpangan — peta (route animation) adalah bawaan; "
                  "menyimpang boleh, alasannya wajib tertulis")

        # Ritme & gerak (perbaikan C2/A1-A3-A4, 2026-12-03)
        gerak = s.get("gerak")
        if gerak is not None and gerak not in GERAK:
            salah(sid, "gerak-tak-sah", f"gerak {gerak!r} tidak dikenal (pilihan: {', '.join(GERAK)})")
        peran = s.get("peran_ritme")
        if peran is not None and peran not in PERAN_RITME:
            salah(sid, "gerak-tak-sah", f"peran_ritme {peran!r} tidak dikenal (pilihan: {', '.join(PERAN_RITME)})")
        if gerak == "diam" and kelas in ("PETA", "SKEMA", "ILUSTRASI-GENERATE") and not (s.get("alasan_diam") or "").strip():
            salah(sid, "diam-tanpa-alasan",
                  f"kelas {kelas} ber-gerak=diam tanpa alasan_diam — peta/skema/ilustrasi statis hanya sah dengan alasan tertulis "
                  "(bawaan: PETA/SKEMA gerak=bangun, ILUSTRASI gerak=parallax)")
        # Kartu beat: hanya untuk rencana versi_skema 2 supaya rencana lama tidak rusak.
        if plan.get("versi_skema") == 2 and isinstance(dur, (int, float)) and not isinstance(dur, bool) and dur >= 8:
            kosong = [k for k in ("benda_bergerak_utama", "keadaan_awal_akhir") if not (str(s.get(k) or "")).strip()]
            if kosong:
                salah(sid, "beat-card-kosong",
                      f"durasi {dur} dtk >= 8 tanpa kartu beat lengkap — kolom kosong: {', '.join(kosong)}")

        # (perbaikan C6/A1, 2026-12-03) Standar eksekusi ILUSTRASI: label_layar + brief; hanya versi_skema 2.
        if plan.get("versi_skema") == 2 and kelas == "ILUSTRASI-GENERATE":
            kosong = [k for k in ("label_layar", "brief") if not (str(s.get(k) or "")).strip()]
            if kosong:
                salah(sid, "ilustrasi-tanpa-label-brief",
                      f"kelas ILUSTRASI-GENERATE tanpa kolom wajib: {', '.join(kosong)} — lihat Standar eksekusi ILUSTRASI (mode-dokumenter.md)")

        pr = s.get("perangkat")
        if pr is not None:
            if not isinstance(pr, dict) or not pr.get("ref"):
                salah(sid, "skema", "perangkat harus null atau {ref, progres}")
            elif not (pr.get("progres") or "").strip():
                salah(sid, "skema", f"perangkat {pr['ref']}: status progres pada kemunculan ini kosong")

        # Sadar-alat (perintah Owner 2026-12-03 21:51; penegakan dipasang tahap 3, menutup
        # temuan Sonnet T1/T2): setiap shot wajib menamai metode eksekusi konkretnya dari
        # kosakata tertutup + pengeksekusi yang benar-benar memegang alatnya. Berlaku untuk
        # SEMUA rencana (kewajiban kontrak §5 tidak digerbang versi_skema).
        langkah, galat_langkah = langkah_shot(s)
        if galat_langkah:
            salah(sid, "tanpa-metode",
                  f"{galat_langkah} — setiap shot wajib menamai metode eksekusi konkretnya dari kosakata "
                  f"tertutup sub-bab Sadar-alat (mode-dokumenter.md §3) dan pengeksekusi yang memegang alatnya; "
                  "rencana tanpa itu belum lengkap dan tidak turun ke tahap berikutnya")
        else:
            for m, p in langkah:
                if m not in METODE:
                    salah(sid, "tanpa-metode",
                          f"metode {m!r} tidak dikenal — kosakata metode tertutup: {', '.join(METODE)}; "
                          "metode baru masuk hanya lewat perubahan skill")
                if p not in PENGEKSEKUSI:
                    salah(sid, "tanpa-metode",
                          f"pengeksekusi {p!r} tidak dikenal (pilihan: {', '.join(PENGEKSEKUSI)})")
                if m in METODE and kelas in KELAS and rute in RUTE:
                    masalah = cek_konsistensi_metode(m, s)
                    if masalah:
                        salah(sid, "metode-tak-sesuai-kelas",
                              f"metode {m} tidak konsisten dengan shot ini (kelas {kelas}, rute {rute}, "
                              f"gerak {gerak}): {masalah}")
                if m in METODE_KOWALSKI and p in PENGEKSEKUSI and p != "kowalski-browser":
                    salah(sid, "generate-salah-pengeksekusi",
                          f"metode {m} ber-pengeksekusi {p!r} — generate gambar/klip hanya bisa dieksekusi "
                          "tangan browser Kowalski (tembok C-09/C2-02); tulis pengeksekusi 'kowalski-browser' "
                          "agar jeda delegasi mengarahkannya sejak rencana")
                if is_map_timeline and m == "PETA-SATELIT":
                    salah(sid, "satelit-dilarang-map-timeline",
                          "metode PETA-SATELIT pada rencana map-timeline — citra satelit modern adalah "
                          "anakronisme untuk 1204; pakai PETA-V4 (base peta v4)")

    # --- perangkat berulang ---
    urutan = {s.get("id"): i for i, s in enumerate(shots) if isinstance(s, dict)}
    dev_by_id = {}
    for d in perangkat:
        if isinstance(d, dict) and d.get("id"):
            dev_by_id[d["id"]] = d
    for s in shots:
        if isinstance(s, dict):
            pr = s.get("perangkat")
            if isinstance(pr, dict) and pr.get("ref") and pr["ref"] not in dev_by_id:
                salah(s.get("id") or "-", "skema", f"perangkat {pr['ref']} tidak terdaftar di daftar perangkat")

    intro = {}  # id perangkat timeline -> indeks shot pengenal
    for d in perangkat:
        if not isinstance(d, dict) or d.get("jenis") != "timeline":
            continue
        did = d.get("id")
        di = d.get("diperkenalkan_di")
        if di not in urutan:
            salah(did or "-", "skema", f"perangkat timeline {did}: diperkenalkan_di {di!r} tidak menunjuk shot mana pun")
        else:
            intro[did] = urutan[di]
        muncul = [s.get("id") for s in shots
                  if isinstance(s, dict) and isinstance(s.get("perangkat"), dict)
                  and s["perangkat"].get("ref") == did]
        if set(muncul) != set(d.get("kemunculan") or []):
            salah(did or "-", "perangkat-tak-konsisten",
                  f"daftar kemunculan perangkat {did} {d.get('kemunculan')} tidak sama dengan shot yang merujuknya {muncul}")
        if di and di not in muncul:
            salah(did or "-", "perangkat-tak-konsisten",
                  f"shot pengenal {di} tidak merujuk perangkat {did} itu sendiri")

    for i, s in enumerate(shots):
        if not isinstance(s, dict) or s.get("jenis_beat") != "RANGKAIAN":
            continue
        aktif = [did for did, ii in intro.items() if ii <= i]
        if not aktif:
            continue
        ref = (s.get("perangkat") or {}).get("ref") if isinstance(s.get("perangkat"), dict) else None
        if ref not in aktif:
            salah(s.get("id") or "-", "timeline-tidak-kembali",
                  f"beat RANGKAIAN sesudah perangkat timeline ({', '.join(aktif)}) diperkenalkan tidak memuat kemunculannya — "
                  "diagram rangkaian wajib kembali dengan progres pada setiap beat event baru")

    # --- anggaran tampil aset (perbaikan C3/A5, 2026-12-03) ---
    # Aset (aset_ref sama) maksimal 2 shot; shot ke-3+ wajib crop_detail tak kosong DAN klaim_narasi
    # berbeda dari pemakai lain aset itu. Perangkat berulang terdaftar (shot ber-perangkat atau
    # aset_ref = id perangkat) dikecualikan karena sudah terdaftar.
    id_perangkat = {d.get("id") for d in perangkat if isinstance(d, dict)}
    pakai = {}
    for s in shots:
        if not isinstance(s, dict):
            continue
        ar = s.get("aset_ref")
        if not isinstance(ar, str) or not ar.strip() or isinstance(s.get("perangkat"), dict) or ar in id_perangkat:
            continue
        pakai.setdefault(ar.strip(), []).append(s)
    for ar, lst in pakai.items():
        for k, s in enumerate(lst):
            if k < 2:
                continue
            cd = s.get("crop_detail")
            beda = all(s.get("klaim_narasi") != o.get("klaim_narasi") for o in lst[:k])
            if not (isinstance(cd, str) and cd.strip()) or not beda:
                salah(s.get("id") or "-", "aset-ulang",
                      f"aset_ref {ar!r} tampil ke-{k + 1} (anggaran maks 2 shot): shot ke-3+ wajib crop_detail terisi "
                      "(crop/detail jelas berbeda) DAN klaim_narasi berbeda; atau daftarkan sebagai perangkat berulang")

    # --- cakupan naskah ---
    for b in baris_sah:
        if b not in tercakup:
            salah(b, "baris-tak-tercakup", "baris naskah terkunci ini tidak dicakup shot mana pun")

    # --- cek polity/mask map-timeline (aturan baru 2026-12-09) ---
    if is_map_timeline:
        cek_polity_mask(path, shots, salah, catatan, peta_dir)

    # --- gerbang animatic 3 menit (2026-12-09): S9, K2, K3, S7, B3-b, R6, R3, S5/S6-a ---
    ids_rentang = None
    if rentang:
        semua = [s.get("id") for s in shots if isinstance(s, dict)]
        a, _, b = rentang.upper().partition("-")
        b = b or a
        if a not in semua or b not in semua:
            salah("-", "skema", f"--rentang {rentang}: id tidak ada di plan")
        else:
            ids_rentang = set(semua[semua.index(a):semua.index(b) + 1])
    if is_map_timeline:
        cek_gerbang_animatic(path, plan, shots, salah, catatan, ids_rentang, builders, ledger, direktori, episode)

    # --- peringatan (tidak menggagalkan) ---
    total = sum(s["durasi"] for s in shots
                if isinstance(s, dict) and isinstance(s.get("durasi"), (int, float))
                and not isinstance(s.get("durasi"), bool))
    target = plan.get("target_durasi")
    if isinstance(target, (int, float)) and target > 0 and abs(total - target) > 0.10 * target:
        catatan.append(("-", f"total anggaran durasi {total:.1f} dtk menyimpang >10% dari target {target} dtk"))
    for s in shots:
        if isinstance(s, dict) and s.get("kelas") == "PETA" and s.get("rute") == "generate":
            catatan.append((s.get("id") or "-", "peta ber-rute generate: peta data spasial lazimnya dibuat (rute 'buat') "
                                                "dari data peta, bukan di-generate sebagai gambar"))

    # --- peringatan ritme & gerak (perbaikan C2/A1-A3-A4, 2026-12-03) ---
    # CATATAN KALIBRASI: kode di bawah masih PERINGATAN (tidak menggagalkan). Setelah
    # ambang dikalibrasi pada beberapa rencana produksi, ia dinaikkan menjadi pelanggaran.
    # Target ber-[T]; target TERUKUR klip-on gaya (bila terpasang) menggantikan ambang ini.
    sh = [s for s in shots if isinstance(s, dict)]
    durs = [(s, s["durasi"]) for s in sh
            if isinstance(s.get("durasi"), (int, float)) and not isinstance(s.get("durasi"), bool) and s["durasi"] > 0]
    if len(durs) >= 8:
        v = sorted(d for _, d in durs)
        def pct(q):
            k = (len(v) - 1) * q
            lo = int(k)
            hi = min(lo + 1, len(v) - 1)
            return v[lo] + (v[hi] - v[lo]) * (k - lo)
        p10, p90 = pct(0.10), pct(0.90)
        if p10 > 0 and p90 / p10 < 2:
            catatan.append(("-", f"[ritme-seragam] p90/p10 durasi shot = {p90 / p10:.2f} (<2, {len(v)} shot) — "
                                 "ritme seragam; acuan bimodal: semburan sub-detik + hold panjang"))
    if total >= 300:
        if not any(s.get("peran_ritme") == "hold" and isinstance(s.get("durasi"), (int, float))
                   and not isinstance(s.get("durasi"), bool) and s["durasi"] >= 20 for s in sh):
            catatan.append(("-", f"[tanpa-hold] total {total:.0f} dtk >= 300 tanpa shot peran_ritme=hold berdurasi >= 20 dtk"))
        run = best = 0
        for s in sh:
            d = s.get("durasi")
            if s.get("peran_ritme") == "montase" and isinstance(d, (int, float)) and not isinstance(d, bool) and d < 1:
                run += 1
                best = max(best, run)
            else:
                run = 0
        if best < 5:
            catatan.append(("-", f"[tanpa-montase] total {total:.0f} dtk >= 300 tanpa 5+ shot berurutan <1 dtk bertanda montase "
                                 f"(terpanjang: {best})"))
    tanpa_gerak = [s.get("id") or "-" for s in sh if s.get("gerak") is None]
    if tanpa_gerak:
        catatan.append(("-", f"[gerak-kosong] gerak belum diisi pada {len(tanpa_gerak)} shot: {', '.join(tanpa_gerak)} "
                             "— pangsa diam tidak dihitung"))
    elif total > 0:
        diam = sum(s["durasi"] for s, _ in durs if s.get("gerak") == "diam")
        if diam / total > 0.30:
            catatan.append(("-", f"[diam-dominan] gerak=diam {diam / total:.0%} dari durasi (>30%)"))
    # Tidak ada kelas "kartu teks" di KELAS; kartu statis = SKEMA ber-gerak=diam.
    run, ids_run = 0, []
    for s in sh:
        if s.get("kelas") == "SKEMA" and s.get("gerak") == "diam":
            run += 1
            ids_run.append(s.get("id") or "-")
            if run == 3:
                catatan.append((s.get("id") or "-", f"[kartu-beruntun] >2 shot SKEMA diam berurutan ({', '.join(ids_run)}...)"))
        else:
            run, ids_run = 0, []

    for sid, kode, detail in temuan:
        print(f"{sid}\t[{kode}]\t{detail}")
    for sid, detail in catatan:
        print(f"{sid}\t[catat]\t{detail}")  # detail ritme sudah memuat [kode]
    print(f"# shot: {len(shots)} · baris tercakup: {len(tercakup & set(baris_sah))}/{len(baris_sah)} · "
          f"total durasi: {total:.1f} dtk")
    import hashlib
    try:
        sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
    except OSError:
        sha = "?"
    print(f"# shot_plan_sha256: {sha} · cakupan: lint skema seluruh plan; gerbang animatic "
          f"{rentang or 'seluruh plan'} · builder dipindai S9: "
          f"{', '.join(builders) if builders is not None else 'bawaan (MC_BUILDER / map-collage/*.py pembaca plan)'}")
    print(f"# pelanggaran: {len(temuan)} · peringatan: {len(catatan)}")
    print(f"RENCANA: {'GAGAL' if temuan else 'LOLOS'}")
    return 1 if temuan else 0


def cmd_skema():
    print("shot_plan.json — kontrak mode dokumenter (references/mode-dokumenter.md)")
    print("akar: {proyek, naskah: {berkas, baris: [id baris terkunci]}, perangkat: [...], shots: [...], target_durasi (opsional)}")
    print("perangkat: {id, jenis: 'timeline', nama, diperkenalkan_di: id shot, kemunculan: [id shot]}")
    print("per shot:")
    for k, v in SKEMA_SHOT.items():
        print(f"  {k}: {v}")
    print("akar opsional: versi_skema (2 = kartu beat wajib untuk shot berdurasi >= 8 dtk)")
    print(f"METODE: {', '.join(METODE)}")
    print(f"PENGEKSEKUSI: {', '.join(PENGEKSEKUSI)}")
    print(f"GERAK: {', '.join(GERAK)}")
    print(f"PERAN_RITME: {', '.join(PERAN_RITME)}")
    print(f"JENIS_BEAT: {', '.join(JENIS_BEAT)}")
    print(f"KELAS: {', '.join(KELAS)}")
    print(f"RUTE: {', '.join(RUTE)}")
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("perintah", choices=["lint", "skema", "panel6"], nargs="?",
                   help="lint = lint penuh; skema = cetak skema; panel6 = hanya cek panel min 6 dtk (butir 6b), "
                        "dipakai juga untuk plan uji/potongan yang bukan plan episode penuh")
    p.add_argument("berkas", nargs="*")
    p.add_argument("--rentang", help="gerbang animatic (S9/K2/K3/S7/B3-b/R6/R3/S5-6) hanya melaporkan shot rentang ini, "
                                     "mis. SH001-SH030; lint skema tetap seluruh plan")
    p.add_argument("--builder", action="append", help="builder yang dipindai S9 (boleh berulang); bawaan: MC_BUILDER "
                                                      "atau <plan>/../map-collage/*.py yang membaca shot_plan.json")
    p.add_argument("--ledger", action="append", help="ledger still (Markdown) untuk S9/S5-6/R3; bawaan: "
                                                     "<plan>/still/ledger-still*.md")
    p.add_argument("--peta", help="direktori peta produksi (render script + garis-v4/indeks.json) untuk "
                                  "cek polity/mask; bawaan: <plan>/peta lalu <plan>/../peta")
    p.add_argument("--episode", type=int, default=0,
                   help="episode plan (0 = tebak dari plan; panel6/min-6-dtk legacy ep1, dicabut ep2+)")
    p.add_argument("--direktori", help="berkas direktori-event.md untuk B3-b; bawaan: "
                                       "<plan>/direktori-event.md lalu <plan>/../direktori-event.md")
    a = p.parse_args()
    if not a.perintah:
        p.print_help()
        return 2
    if a.perintah == "skema":
        return cmd_skema()
    if not a.berkas:
        print("lint butuh satu berkas shot_plan.json")
        return 2
    if a.perintah == "panel6":
        pl = muat(a.berkas[0])
        _ep = a.episode or pl.get("episode") or (2 if any(x in str(pl.get("proyek", "")) for x in ("1258", "Baghdad")) else 1)
        if _ep >= 2:
            print("PANEL6: DICABUT ep2+ (legacy ep1 saja) — panel rapat terikat kata kunci VO "
                  f"tidak diganjal selang >=6,0 dtk ({a.berkas[0]})")
            return 0
        kecuali = []
        hasil = cek_panel_min6(pl.get("shots") or [], kecuali)
        for sid, kode, det in kecuali:
            print(f"LOLOS-PENGECUALIAN [{kode}] {sid}: {det}")
        for sid, kode, det in hasil:
            print(f"GAGAL [{kode}] {sid}: {det}")
        print(f"PANEL6: {'GAGAL' if hasil else 'LOLOS'} — {len(hasil)} pelanggaran, "
              f"{len(kecuali)} pengecualian 6b ({a.berkas[0]})")
        return 1 if hasil else 0
    return lint(a.berkas[0], a.rentang, a.builder, a.ledger, a.peta, a.direktori, a.episode)


if __name__ == "__main__":
    sys.exit(main())
