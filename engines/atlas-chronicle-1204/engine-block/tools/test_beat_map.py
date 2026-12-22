#!/usr/bin/env python3
"""test_beat_map.py - kasus sintetis + Blok 4 nyata terbaca.

Jalankan: python3 tools/test_beat_map.py
Keluar 0 bila semua lolos; mencetak jumlah kasus. Alat yang diuji adalah
diagnosis pra-VO, bukan gerbang - tes ini menguji hitungannya, bukan
menjadikan ambang [T]-nya aturan.
"""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "beat_map", os.path.join(HERE, "beat_map.py"))
bm = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bm)

GAGAL = []


def cek(nama, kondisi, detail=""):
    print(("LOLOS " if kondisi else "GAGAL ") + nama
          + ((" | " + str(detail)) if detail and not kondisi else ""))
    if not kondisi:
        GAGAL.append(nama)


def blok(shots, cfg=None):
    return bm.hitung_beat_map({"blok": "sintetis", "shots": shots}, cfg or {})


# 1. kata: tag dibuang, angka berkoma satu kata, em-dash memisah
cek("kata_vo tag+angka",
    bm.kata_vo("[JEDA NAPAS] In 1258, 200,000 died — twice.")
    == ["In", "1258", "200,000", "died", "twice"],
    bm.kata_vo("[JEDA NAPAS] In 1258, 200,000 died — twice."))

# 2. durasi = kata / 2,20; jeda napas ditambah terpisah
h = blok([{"kode": "S1", "mode": "selingan", "jeda_napas_dtk": 3,
           "vo_teks_terkunci": " ".join(["word"] * 22)}])
s = h["shots"][0]
cek("durasi 22 kata = 10 dtk + jeda 3",
    s["durasi_vo_estimasi_dtk"] == 10.0
    and s["durasi_shot_estimasi_dtk"] == 13.0
    and not s["peringatan"], s)

# 3. info baru hanya pertama disebut; 200,000 bukan tahun
h = blok([
    {"kode": "S1", "act": ["Mongol Empire"],
     "pins": [{"nama": "Baghdad"}],
     "vo_teks_terkunci": "In 1258 Baghdad fell; 200,000 claimed."},
    {"kode": "S2", "act": ["Mongol Empire"],
     "pins": [{"nama": "Baghdad"}],
     "vo_teks_terkunci": "In 1258 Baghdad was emptied."}])
cek("info baru pertama saja",
    h["shots"][0]["info_baru"] == ["Mongol Empire", "Baghdad",
                                   "tahun 1258", "angka 200,000"]
    and bm._TAHUN.findall("By 1257, x; 200,000 y") == ["1257"]
    and h["shots"][1]["info_baru"] == [],
    [x["info_baru"] for x in h["shots"]])

# 4. jeda napas menyimpang tanpa alasan ditandai; dengan alasan tidak
h = blok([{"kode": "JN", "mode": "selingan", "jeda_napas_dtk": 5,
           "vo_teks_terkunci": "Summary line here."}])
cek("jeda 5 dtk ditandai",
    any("jeda_napas_dtk=5" in p for p in h["shots"][0]["peringatan"]),
    h["shots"][0]["peringatan"])
h = blok([{"kode": "JN", "mode": "selingan", "jeda_napas_dtk": 5,
           "alasan_jeda_napas": "vonis uji",
           "vo_teks_terkunci": "Summary line here."}])
cek("jeda menyimpang beralasan tidak ditandai",
    not any("jeda" in p for p in h["shots"][0]["peringatan"]),
    h["shots"][0]["peringatan"])
h = blok([{"kode": "JN", "mode": "selingan",
           "vo_teks_terkunci": "Summary line here."}])
cek("selingan tanpa jeda ditandai",
    any("tanpa jeda_napas_dtk" in p for p in h["shots"][0]["peringatan"]),
    h["shots"][0]["peringatan"])

# 5. cue tanpa penanda / penanda tak ada di VO / penanda sah
h = blok([{"kode": "S1", "vo_teks_terkunci": "The gate fell at dawn.",
           "sfx_cues": [{"jenis": "SFX", "deskripsi": "impact"},
                        {"jenis": "SFX", "kata_pemicu": "surender",
                         "deskripsi": "impact"},
                        {"jenis": "SFX", "kata_pemicu": "fell",
                         "deskripsi": "impact penanda fell"}]}])
cue = h["shots"][0]["cue_direncanakan"]
cek("cue tanpa penanda ditandai", bool(cue[0]["peringatan"]), cue)
cek("penanda tak ada di VO ditandai", bool(cue[1]["peringatan"]), cue)
cek("penanda sah bersih", not cue[2]["peringatan"], cue)

# 6. padat [T]: banyak info baru di shot pendek
h = blok([{"kode": "S1", "act": ["A", "B", "C", "D"],
           "vo_teks_terkunci": "Short line."}])
cek("shot padat [T] ditandai",
    any("padat" in p for p in h["shots"][0]["peringatan"]),
    h["shots"][0]["peringatan"])

# 7. panel_kata_kunci tak ada di VO; panel tanpa kata kunci
h = blok([{"kode": "S1", "panel": "still-panel",
           "panel_kata_kunci": "looting",
           "vo_teks_terkunci": "The city surrendered."},
          {"kode": "S2", "panel": "still-panel",
           "vo_teks_terkunci": "The city surrendered."}])
cek("kata kunci panel hilang ditandai",
    any("tidak ditemukan" in p for p in h["shots"][0]["peringatan"]),
    h["shots"][0]["peringatan"])
cek("panel tanpa kata kunci ditandai",
    any("tanpa panel_kata_kunci" in p for p in h["shots"][1]["peringatan"]),
    h["shots"][1]["peringatan"])

# 8. config audio kosong = audio masih kertas; loop span [T]
h = blok([{"kode": "S1", "vo_teks_terkunci": "One line."}],
         {"bgm": [], "sfx": {"block_rules": []}})
cek("audio kertas ditandai", len(h["peringatan_blok"]) == 2,
    h["peringatan_blok"])
h = blok([{"kode": "S1", "vo_teks_terkunci": "One line."}],
         {"bgm": [{"id": "bed1", "durasi_dtk": 200,
                   "track_durasi_dtk": 60}],
          "sfx": {"block_rules": [{"blok": 4}]}})
cek("loop BGM >1,6x ditandai [T]",
    any("loop" in p for p in h["peringatan_blok"]), h["peringatan_blok"])

# 9. subtitle estimasi maks 2x42
sub = bm._subtitle_estimasi(" ".join(["abcdefghij"] * 16), 10.0)
cek("subtitle bungkus 42", sub["baris_estimasi"] >= 4
    and sub["cue_estimasi"] == (sub["baris_estimasi"] + 1) // 2, sub)

# 10. Blok 4 nyata terbaca (bila file ada di worktree ini)
akar = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
p_data = os.path.join(akar, "atlas-chronicle-1258", "data-shot",
                      "blok04.json")
p_cfg = os.path.join(akar, "atlas-chronicle-1258", "engine-block",
                     "configs", "episode_audio_1258.json")
if os.path.exists(p_data):
    with open(p_data, encoding="utf-8") as f:
        data = json.load(f)
    cfg = None
    if os.path.exists(p_cfg):
        with open(p_cfg, encoding="utf-8") as f:
            cfg = json.load(f)
    h = bm.hitung_beat_map(data, cfg)
    r = h["ringkasan"]
    cek("Blok 4: 17 entri shot", r["jumlah_shot"] == 17, r)
    cek("Blok 4: JN4 jeda 3 dtk bersih",
        h["shots"][-1]["kode"] == "JN4"
        and h["shots"][-1]["jeda_napas_dtk"] == 3
        and not h["shots"][-1]["peringatan"], h["shots"][-1])
    cek("Blok 4: total kata = jumlah per shot",
        r["total_kata_vo"] == sum(s["kata_vo"] for s in h["shots"]), r)
    cek("Blok 4: 200,000 bukan tahun palsu",
        not any("tahun 200" in i or "tahun 000" in i
                for s in h["shots"] for i in s["info_baru"]),
        [s["info_baru"] for s in h["shots"] if s["info_baru"]])
else:
    print("LEWAT Blok 4 nyata: %s tidak ada" % p_data)

print("---")
if GAGAL:
    print("GAGAL %d kasus: %s" % (len(GAGAL), GAGAL))
    sys.exit(1)
print("SEMUA LOLOS")
