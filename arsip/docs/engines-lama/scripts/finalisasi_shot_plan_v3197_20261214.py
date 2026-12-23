#!/usr/bin/env python3
"""Shot plan FINAL v3.19.7 (2026-12-14): sinkron naskah 311 baris +
VO terukur (vo-v3192 248 + vo-v3197-baru 63) + still Paket A 8 +
peta putaran7 (region/taktis TANPA blok, perisai pihak event + kota
penting/event; inset perang blok+perisai leader).
Tanpa render/rakit final. Output: shot_plan.json (backup dibuat),
shot-plan-final-v3197-20261214.md, gate-shot-plan-final-v3197-20261214.json
"""
import json, os, re, hashlib, shutil, collections, glob

BASE = os.path.expanduser("~/workspace/produksi-1204")
def load(p): return json.load(open(os.path.join(BASE, p)))
def exists(p): return os.path.exists(os.path.join(BASE, p))

plan = load("shot_plan.json")
baris = plan["baris"]
manifest_baru = load("vo-v3197-baru/manifest.json")
vo_baru = {x["id"]: x for x in manifest_baru["baris"]}
gerbang = load("peta/regional/jalur-e-20261214/manifest-gerbang-tampil.json")
varian = {x["kode"]: x for x in gerbang["baris"]}
gate_e = load("peta/regional/jalur-e-20261214/gate-jalur-e.json")
gate7 = load("gerak-sampel-20261214/gate-peta-putaran7.json")

# ---------- 1. parse naskah ----------
teks_naskah = open(os.path.join(BASE, "naskah/naskah-1204-v3.19.7-stage.md")).read()
# badan naskah saja: sebelum lampiran tabel (baris pertama '## Lampiran' / hitungan)
badan = teks_naskah.split("\n**Hitungan v3.19.6")[0]
naskah, penanda = [], []
for ln in badan.splitlines():
    m = re.match(r"- \*\*([A-Z][A-Za-z0-9·]*)\*\* — (.*)$", ln)
    if m:
        t = re.sub(r"\s*\[[^\]]*\]\s*$", "", m.group(2)).strip()
        naskah.append((m.group(1), t)); continue
    m = re.match(r"- \*\*\[(NAPAS[^\]]*|TIRAI|ADEGAN BESAR[^\]]*)\]\*\*(?: — (.*))?$", ln)
    if m:
        penanda.append({"jenis": m.group(1), "sesudah_baris": naskah[-1][0] if naskah else None,
                        "keterangan": m.group(2) or ""})
assert len(naskah) == 311, len(naskah)
assert [c for c, _ in naskah] == [x["kode"] for x in baris], "urutan kode naskah != plan"
beda_teks = [c for (c, t), x in zip(naskah, baris) if t != x["teks"]]
assert not beda_teks, beda_teks

# ---------- 2. VO terukur 311 ----------
for x in baris:
    if x["kode"] in vo_baru:
        v = vo_baru[x["kode"]]
        assert v["teks"] == x["teks"], x["kode"]
        x["vo"] = {"file": "vo-v3197-baru/" + v["file"], "status": "terukur",
                   "onset_dtk": v["onset_dtk"], "durasi_dtk": v["durasi_dtk"],
                   "akhir_bicara_dtk": v["akhir_bicara_dtk"], "speed": v["speed"],
                   "kata_kanon": v["kata_kanon"], "laju_naskah_kata_per_dtk": v["laju_naskah_kata_per_dtk"],
                   "sha256": v["sha256"], "sumber": "vo-v3197-baru/manifest.json"}
    else:
        x["vo"]["status"] = "terukur"
        x["vo"].setdefault("sumber", "vo-v3192/manifest.json")
    assert exists(x["vo"]["file"]), x["vo"]["file"]

# ---------- 3. still Paket A 8 + PN10 Basiani ----------
PAKET_A = [
    # panel_id, still_id, berkas, baris[], caption, vonis, crop
    ("PN-A1", "paket-a-P01", "still-paket-a-20261214/still-P01-pesta-pertunangan-kereit.png",
     ["PA01a", "PA01b"], "Kereit · 1203", "LOLOS", "crop panel 16:9 jangkar tengah"),
    ("PN-A2", "paket-a-P05", "still-paket-a-20261214/still-P05-eleanor-pyrenees.png",
     ["PA05b"], "Pyrenees · 1200", "LOLOS", "crop panel 16:9 jangkar tengah"),
    ("PN-A3", "paket-a-P06", "still-paket-a-20261214/still-P06-aleaumes-gerbang-tembok-laut.png",
     ["PA06a", "PA06b"], "Constantinople · 1204", "LOLOS BERSYARAT",
     "wajah profil kakak (tak bernama) terlihat; crop panel 16:9 jangkar tengah"),
    ("PN-A4", "paket-a-P12", "still-paket-a-20261214/still-P12-daftar-nama-beziers.png",
     ["PA12"], "Béziers · 1209", "LOLOS BERSYARAT", "coretan daftar menyerupai tulisan tak terbaca"),
    ("PN-A5", "paket-a-P16", "still-paket-a-20261214/still-P16-anak-peter-simon.png",
     ["PA16a", "PA16b"], "Carcassonne · 1213", "LOLOS BERSYARAT",
     "rasio hampir persegi: crop 16:9 jangkar tengah-bawah (tokoh+utusan tetap masuk)"),
    ("PN-A6", "paket-a-PB03", "still-paket-a-20261214/still-PB03-ikon-dilebur.png",
     ["PB03"], "Constantinople · 1203", "LOLOS", "crop panel 16:9 jangkar tengah"),
    ("PN-A7", "paket-a-PB08", "still-paket-a-20261214/still-PB08-uthman-andkhud.png",
     ["PB08a", "PB08b"], "Andkhud · 1204", "LOLOS", "rasio hampir persegi: crop 16:9 jangkar tengah"),
    ("PN-A8", "paket-a-PB13", "still-paket-a-20261214/still-PB13-peter-tukar-zirah-muret.png",
     ["PB13a", "PB13a·2", "PB13b"], "Muret · 1213", "LOLOS BERSYARAT",
     "WAJIB crop buang strip bawah (helm pelat anakronistik); jangkar atas-tengah, peti tetap masuk"),
]
by_kode = {x["kode"]: x for x in baris}
# buang panel Paket A lama bila skrip dijalankan ulang
plan["panel_registry"] = [p for p in plan["panel_registry"] if not p["panel_id"].startswith("PN-A")]
for pid, sid, berkas, codes, caption, vonis, crop in PAKET_A:
    assert exists(berkas), berkas
    nama, tanggal = caption.rsplit(" · ", 1)
    entri = {"panel_id": pid, "still": sid, "berkas": berkas, "caption_nama": nama,
             "caption_tanggal": tanggal, "caption_teks": caption, "ukuran": "600x450",
             "adegan_besar": None, "baris_mulai": codes[0], "baris_selesai": codes[-1],
             "baris": codes, "slap": True, "duplikat_subtitle": False,
             "label_ai": True, "vonis_qc": vonis, "crop": crop,
             "sumber": "still-paket-a-20261214/laporan-qc-still-paket-a-20261214.md",
             "keluar": "sesudah baris terakhir panel, kembali ke peta"}
    plan["panel_registry"].append(entri)
    for c in codes:
        mt = by_kode[c]["mt"]
        mt["panel_warisan_diganti"] = mt.get("panel_aktif")
        mt["panel"] = dict(entri); mt["panel_aktif"] = pid
        bersih = re.sub(r"^(PANEL PN-A\d still Paket A [^;]+; [^;]+; label AI saat rakit\. )+", "",
                        by_kode[c]["catatan_visual"])
        by_kode[c]["catatan_visual"] = (
            f"PANEL {pid} still Paket A {sid} ({vonis}); {crop}; label AI saat rakit. " + bersih)
# PN10: T3 sudah dibuang di v3.19.7 -> still Basiani baru-05 pindah ke PA03c
for p in plan["panel_registry"]:
    if p["panel_id"] == "PN10":
        p.update({"baris_mulai": "PA03c", "baris_selesai": "PA03c", "baris": ["PA03c"],
                  "berkas": "still-v3192-baru/still-05-basiani.png",
                  "catatan": "T3 dibuang v3.19.7 (diganti PA03a-c); panel Basiani tampil di PA03c"})
mt = by_kode["PA03c"]["mt"]
mt["panel_warisan_diganti"] = mt.get("panel_aktif"); mt["panel_aktif"] = "PN10"
mt["panel"] = next(p for p in plan["panel_registry"] if p["panel_id"] == "PN10")

# ---------- 4. peta putaran7: region/taktis tanpa blok ----------
ATURAN7 = ("putaran7 (keputusan Skipper, laporan-jalur-e §Putaran7): region/zoom-state-taktis "
           "TANPA peleton/pasukan/blok (block_count=0, 26/26 frame); perisai berlogo pihak event "
           "(min 1) + kota penting/event (min 3) + wash semua area + hatch vasal/sengketa + "
           "legenda maks 3; inset perang tetap blok datar + perisai leader + tanpa wash")
INSET = {  # baris perang -> frame inset jalur E putaran7
    "PA03c": "R4-BASIANI", "I2": "R5-TARAIN", "I2·2": "R5-TARAIN",
    "V091": "R7-SEAWALL", "V092": "R7-SEAWALL", "V093": "R7-SEAWALL",
    "PA06a": "R7-SEAWALL", "PA06b": "R7-SEAWALL", "V094": "R7-SEAWALL",
    "V138": "R7-ADRIANOPLE", "A2": "R2-LASNAVAS", "PB12": "R2-LASNAVAS",
    "A4": "R2-MURET", "V206": "R2-BEZIERS", "V200": "R6-ZHONGXINGFU",
    "PA18a": "R1-BOUVINES", "PA18b": "R1-BOUVINES", "F4·3": "R1-BOUVINES",
    "OB1": "R3-ZARA", "PF11·2": "R3-ZARA",
}
def ganti_blok(simbol):
    """simbol blok peleton regional -> perisai pihak event + kota (putaran7)."""
    out = []
    for s in simbol:
        peran = s.get("peran", "")
        if "blok" in peran or "peleton" in peran:
            out.append({"peran": "perisai-pihak-event", "nama": s.get("nama"),
                        "bentuk": "perisai berlogo pihak event di wilayahnya (emblem generik bintang bila heraldik tak terbukti); TANPA blok peleton/pasukan di region/taktis (putaran7)"})
            out.append({"peran": "kota-penting-event", "nama": s.get("nama"),
                        "bentuk": "penanda kota penting/event + label menempel tanpa garis penunjuk"})
        else:
            out.append(s)
    return out

for x in baris:
    mt, pb = x["mt"], x["mt"]["peta_baru"]
    zoom = pb["tingkat_zoom"]
    if zoom in ("region", "zoom-state-taktis"):
        pb["simbol"] = ganti_blok(pb.get("simbol") or [])
        pb["gate"] = [g.replace(
            "L33(hh) regional tanpa blok volume (satu blok datar peleton per komandan + nama leader di bawah blok, tanpa perisai); perang blok sebanding+legenda skala",
            "L33(hh) putaran7: region/taktis TANPA blok/peleton; perisai pihak event + kota penting/event; perang blok sebanding+legenda skala")
            for g in pb.get("gate") or []]
        var = varian.get(x["kode"])
        mt["peta_putaran7"] = {
            "mode": "region-taktis", "blok": False, "perisai_pihak_event": True,
            "kota_penting_event": True, "wash_semua_area": True,
            "frame_varian": ("peta/regional/jalur-e-20261214/" + var["varian"]) if var else None,
            "tahun_tampil": var["tahun_tampil"] if var else mt["tahun"]["tampil"],
            "aturan": ATURAN7}
    elif zoom == "perang":
        kunci = INSET.get(x["kode"])
        mt["peta_putaran7"] = {
            "mode": "inset-perang", "blok": True, "perisai_leader": True, "wash": False,
            "border_putus_putus": True, "inset": kunci,
            "frame_varian": ("peta/regional/jalur-e-20261214/" + kunci.lower() + ".png") if kunci else None,
            "aturan": "inset perang: blok datar sejajar sumbu + perisai leader + X kontak tanpa border; tanpa wash/panah"}
    else:  # dunia
        mt["peta_putaran7"] = {
            "mode": "dunia", "blok": False, "wash_datar_full_bleed": True,
            "basis": "gerak-sampel-20261214/basis-dunia-wash-flat-putaran7.png",
            "aturan": "pembuka dunia wash kita datar full-bleed putaran7 (basis putaran6 SALAH-jangan-pakai)"}
for c in ("PA18a", "PA18b"):
    by_kode[c]["mt"]["peta_putaran7"]["inset_cadangan"] = "peta/regional/jalur-e-20261214/r1-bouvines.png"
plan["aturan"]["simbol"] = ATURAN7
plan["revisi_putaran7_20261214"] = {
    "sumber": "peta/regional/jalur-e-20261214/laporan-jalur-e-20261214.md §Putaran7 + gerak-sampel-20261214/gate-peta-putaran7.json",
    "region_jumlah_frame": gate7["region_jumlah"],
    "region_tanpa_blok_semua": gate7["region_tanpa_blok_semua"],
    "region_perisai_min": gate7["region_perisai_min"],
    "region_kota_min": gate7["region_kota_min"],
    "pembuka_wash_kita": gate7["pembuka_wash_kita"],
    "catatan_tafsir_tugas": "frasa tugas 'tanpa blok/perisai/kota' dibaca menurut sumber putaran7: tanpa blok, DENGAN perisai pihak event + kota penting/event"}

# ---------- 5. timing: offset kumulatif + subtitle rescale ----------
t = 0.0
for x in baris:
    x["offset_dtk"] = round(t, 3)
    x["t_mulai_s"] = round(t, 3)
    x["t_selesai_s"] = round(t + x["vo"]["durasi_dtk"], 3)
    cues = x["mt"]["subtitle"]["cue"]
    total_lama = sum(c["durasi_dtk"] for c in cues) or x["vo"]["durasi_dtk"]
    faktor = x["vo"]["durasi_dtk"] / total_lama
    mulai = 0.0
    for i, c in enumerate(cues):
        c["mulai_relatif_dtk"] = round(mulai, 3)
        c["durasi_dtk"] = round(x["vo"]["durasi_dtk"] - mulai, 3) if i == len(cues) - 1 \
            else round(c["durasi_dtk"] * faktor, 3)
        c["mulai_absolut_dtk"] = round(t + mulai, 3)
        mulai += c["durasi_dtk"]
    x["mt"]["subtitle"]["catatan"] = ("burn-in maks 2 baris/42 karakter; cue dari teks VO v3.19.7, "
        "timing diskala ke durasi VO terukur per baris (onset di vo.onset_dtk)")
    t += x["vo"]["durasi_dtk"] + x["jeda_sesudah_dtk"]
total_dtk = t
# durasi tampil panel dari timing final
for p in plan["panel_registry"]:
    codes = p.get("baris") or [p["baris_mulai"]]
    if all(c in by_kode for c in codes):
        p["durasi_tampil_terukur_dtk"] = round(
            sum(by_kode[c]["vo"]["durasi_dtk"] + by_kode[c]["jeda_sesudah_dtk"] for c in codes), 3)

# ---------- 6. daftar visual kurang (jujur) ----------
vb = set(os.listdir(os.path.join(BASE, "perakitan-akhir/visual-baris")))
kurang = []
kurang.append({"jenis": "visual-baris-belum-dibuat",
               "baris": [x["kode"] for x in baris if x["kode"] + ".png" not in vb],
               "catatan": "62 baris baru v3.19.7 belum punya PNG visual-baris (ZH1 sudah ada); frame varian jalur-E tersedia untuk sebagian, rakit wajib render dari kanvas putaran7"})
kurang.append({"jenis": "frame-region-R1-DUNIA-belum-di-manifest-gerbang",
               "baris": [x["kode"] for x in baris if x["mt"]["region"] in ("R1", "DUNIA")
                         and x["mt"]["peta_baru"]["tingkat_zoom"] in ("region", "zoom-state-taktis", "dunia")],
               "catatan": "manifest-gerbang-tampil hanya R2-R7 (185 baris); R1 memakai basis-r1-wash-flat-putaran7 + kanvas Seine, DUNIA basis wash flat putaran7 — varian tahun R1 belum dimanifestkan"})
tabrak = {k: v["collisions"] for k, v in gate_e.items() if v.get("collisions")}
kurang.append({"jenis": "tabrakan-label-frame-jalur-e", "frame": tabrak,
               "catatan": "collisions>0 di gate-jalur-e.json; terburuk R7-SEAWALL 6, R1-BOUVINES/R2-1213/R3-1205 4 — belum 0 mutlak, cek mata sebelum render"})
kurang.append({"jenis": "still-v3192-belum-vonis-regenerasi",
               "still": ["baru-02 kontrak Venesia (PN05)", "baru-07 Prithviraj (PN11)",
                         "baru-10 Mourtzouphlos (PN19)", "baru-12 pengungsi Choniates (PN20)",
                         "baru-16 Kaloyan (PN29)", "baru-17 Baldwin (PN27)", "baru-18 masjid Delhi (PN32)",
                         "baru-23 Zhongdu (PN40)", "baru-25 Las Navas (PN42, attempt-1 tak ter-generate)",
                         "baru-26 Peter Muret (PN43)", "baru-27 Bouvines (PN46)"],
               "catatan": "vonis GAGAL/tak ter-generate di laporan-qc-still-v3192; berkas regenerasi v2/v3 ada di still-v3192-baru tetapi belum ada vonis QC tertulis — mata Skipper"})
kurang.append({"jenis": "still-paket-a-bersyarat",
               "still": ["PN-A3 PA06 wajah profil kakak", "PN-A4 PA12 coretan daftar",
                         "PN-A5 PA16 crop tengah-bawah + brigandine", "PN-A8 PB13 crop buang strip bawah WAJIB"],
               "catatan": "laporan-qc-still-paket-a-20261214.md"})
kurang.append({"jenis": "panel-tampil-panjang",
               "panel": [f"{p['panel_id']} {p['still']} {p['baris_mulai']}-{p['baris_selesai']}: {p.get('durasi_tampil_terukur_dtk')} dtk"
                         for p in plan["panel_registry"] if (p.get("durasi_tampil_terukur_dtk") or 0) > 16],
               "catatan": "panel >16 dtk perlu gerak Ken Burns/crop detail atau potong tampil (aturan panel jangkar)"})
kurang.append({"jenis": "baris-baru-tanpa-frame-varian-jalur-e",
               "baris": [x["kode"] for x in baris if x["kode"] in vo_baru
                         and not x["mt"]["peta_putaran7"].get("frame_varian")],
               "catatan": "manifest-gerbang-tampil (185 baris) dibuat sebelum 63 baris v3.19.7; baris ini warisi kanvas jangkar, varian tahun putaran7 belum dimanifestkan per baris"})
kurang.append({"jenis": "vo-lafal-perlu-telinga",
               "catatan": "vo-v3197-baru/laporan-vo-v3197-baru.md: V140 Écry terdengar 'Acre' (paling serius), Kaloyan/Genghis Khan/Kereit dll meleset di ASR; kunci naskah menunggu telinga Skipper"})

# ---------- 7. gate sinkron 311/311 ----------
def cue_ok(x):
    cues = x["mt"]["subtitle"]["cue"]
    gabung = " ".join(c["teks"] for c in cues)
    return (gabung == x["teks"] and all(len(c["baris"]) <= 2 and
            all(len(l) <= 42 for l in c["baris"]) for c in cues) and
            abs(sum(c["durasi_dtk"] for c in cues) - x["vo"]["durasi_dtk"]) < 0.01)
gate = {
    "tanggal": "2026-12-14", "naskah": "naskah/naskah-1204-v3.19.7-stage.md",
    "baris_naskah": len(naskah), "baris_plan": len(baris),
    "kode_urutan_sama": [c for c, _ in naskah] == [x["kode"] for x in baris],
    "teks_sama_311": not beda_teks,
    "vo_terukur": sum(1 for x in baris if x["vo"]["status"] == "terukur"),
    "vo_baru_v3197": sum(1 for x in baris if x["vo"]["file"].startswith("vo-v3197-baru/")),
    "vo_berkas_ada": sum(1 for x in baris if exists(x["vo"]["file"])),
    "subtitle_cue_ok": sum(1 for x in baris if cue_ok(x)),
    "offset_kumulatif_ok": all(abs(baris[i]["offset_dtk"] - (baris[i-1]["offset_dtk"] +
        baris[i-1]["vo"]["durasi_dtk"] + baris[i-1]["jeda_sesudah_dtk"])) < 0.01
        for i in range(1, len(baris))),
    "zoom": dict(collections.Counter(x["mt"]["peta_baru"]["tingkat_zoom"] for x in baris)),
    "region_tanpa_blok": sum(1 for x in baris if x["mt"]["peta_putaran7"]["mode"] == "region-taktis"
        and not any("blok" in s.get("peran", "") for s in x["mt"]["peta_baru"].get("simbol") or [])),
    "region_total": sum(1 for x in baris if x["mt"]["peta_putaran7"]["mode"] == "region-taktis"),
    "perang_tanpa_wash": sum(1 for x in baris if x["mt"]["peta_putaran7"]["mode"] == "inset-perang"
        and x["mt"]["peta_putaran7"]["wash"] is False),
    "still_paket_a": len(PAKET_A),
    "panel_total": len(plan["panel_registry"]),
    "penanda_naskah": dict(collections.Counter(
        "NAPAS" if p["jenis"].startswith("NAPAS") else "TIRAI" if p["jenis"] == "TIRAI" else "ADEGAN BESAR"
        for p in penanda)),
    "tirai_di_jeda": sum(1 for x in baris for j in x["rincian_jeda"] if j["jenis"] == "tirai"),
    "napas_di_jeda": sum(1 for x in baris for j in x["rincian_jeda"] if "napas" in j["jenis"] or "hening" in j["jenis"]),
    "durasi_bicara_dtk": round(sum(x["vo"]["durasi_dtk"] for x in baris), 3),
    "durasi_jeda_dtk": round(sum(x["jeda_sesudah_dtk"] for x in baris), 3),
    "durasi_total_dtk": round(total_dtk, 3),
    "durasi_total_menit": round(total_dtk / 60, 2),
    "per_babak_dtk": {b: round(sum(x["vo"]["durasi_dtk"] + x["jeda_sesudah_dtk"]
                        for x in baris if x["babak"] == b), 1)
                      for b in dict.fromkeys(x["babak"] for x in baris)},
}
gate["LOLOS_311_311"] = (gate["baris_plan"] == 311 and gate["teks_sama_311"] and
    gate["vo_terukur"] == 311 and gate["vo_berkas_ada"] == 311 and
    gate["subtitle_cue_ok"] == 311 and gate["offset_kumulatif_ok"] and
    gate["region_tanpa_blok"] == gate["region_total"] and gate["tirai_di_jeda"] == 4)

plan["versi_rencana"] = "v3.19.7-shot-plan-FINAL-20261214"
plan["sumber"] = {"naskah": "produksi-1204/naskah/naskah-1204-v3.19.7-stage.md",
                  "manifest_vo_baru": "produksi-1204/vo-v3197-baru/manifest.json (63 baris)",
                  "manifest_vo_lama": "produksi-1204/vo-v3192/manifest.json (248 baris)",
                  "still_paket_a": "produksi-1204/still-paket-a-20261214/ (8 still)",
                  "peta": "produksi-1204/peta/regional/jalur-e-20261214/ + gerak-sampel-20261214/gate-peta-putaran7.json"}
plan["sinkron_final_v3197"] = gate
plan["daftar_visual_kurang"] = kurang
plan["penanda_naskah"] = penanda
plan["catatan_status"] = ("shot plan final sinkron 311/311; render/rakit final BELAKANGAN menunggu Skipper; "
                          "kunci naskah menunggu telinga Skipper (kepala berkas v3.19.7 BELUM TERKUNCI)")

if "FINAL" not in plan.get("versi_rencana", "") or not exists("shot_plan.json.bak-pre-final-v3197-20261214"):
    shutil.copy(os.path.join(BASE, "shot_plan.json"),
                os.path.join(BASE, "shot_plan.json.bak-pre-final-v3197-20261214"))
with open(os.path.join(BASE, "shot_plan.json"), "w") as f:
    json.dump(plan, f, ensure_ascii=False, indent=1)
with open(os.path.join(BASE, "gate-shot-plan-final-v3197-20261214.json"), "w") as f:
    json.dump({"gate": gate, "daftar_visual_kurang": kurang}, f, ensure_ascii=False, indent=1)

# ---------- 8. markdown per baris ----------
def mmss(s): return f"{int(s//60):02d}:{s%60:05.2f}"
L = []
L.append("# Shot plan FINAL v3.19.7 — sinkron 311 baris (2026-12-14)\n")
L.append(f"**Total durasi {gate['durasi_total_dtk']} dtk = {gate['durasi_total_menit']} menit** "
         f"(bicara {gate['durasi_bicara_dtk']} dtk + jeda/napas/tirai {gate['durasi_jeda_dtk']} dtk). "
         f"Gate sinkron: **{'LOLOS 311/311' if gate['LOLOS_311_311'] else 'GAGAL'}** "
         f"(teks naskah, VO terukur 248 lama + 63 baru, subtitle cue, offset kumulatif). "
         "Render/rakit final BELAKANGAN.\n")
L.append("Sumber: naskah v3.19.7 · `vo-v3197-baru/manifest.json` · still Paket A 8 "
         "(`still-paket-a-20261214/`) · peta putaran7 region/taktis **tanpa blok**, "
         "perisai pihak event + kota penting/event (tafsir menurut laporan-jalur-e §Putaran7; "
         "inset perang tetap blok+perisai leader tanpa wash). Data lengkap per baris di `shot_plan.json` "
         "(`baris[].mt.peta_putaran7`, `mt.subtitle.cue[].mulai_absolut_dtk`).\n")
L.append("## Durasi per babak\n")
for b, d in gate["per_babak_dtk"].items(): L.append(f"- {b}: {d} dtk ({mmss(d)})")
L.append(f"\nZoom: {gate['zoom']} · panel {gate['panel_total']} (Paket A 8) · "
         f"penanda naskah {gate['penanda_naskah']} · tirai di jeda {gate['tirai_di_jeda']} · "
         f"napas/hening di jeda {gate['napas_di_jeda']}\n")
L.append("## Daftar visual kurang / belum vonis\n")
for k in kurang:
    isi = k.get("baris") or k.get("still") or k.get("panel") or k.get("frame") or ""
    L.append(f"- **{k['jenis']}**: {isi} — {k['catatan']}")
L.append("\n## Per baris (visual · timing · subtitle · napas/tirai)\n")
L.append("| # | Kode | Mulai | VO dtk | Jeda sesudah | Visual | Panel | Subtitle cue |")
L.append("|---|---|---|---|---|---|---|---|")
for x in baris:
    mt, p7 = x["mt"], x["mt"]["peta_putaran7"]
    visual = f"{mt['region']}/{mt['peta_baru']['tingkat_zoom']}"
    if p7.get("frame_varian"): visual += " " + os.path.basename(p7["frame_varian"])
    if p7["mode"] == "region-taktis": visual += " tanpa-blok+perisai+kota"
    jeda = "+".join(f"{j['jenis']} {j['durasi_dtk']}" for j in x["rincian_jeda"])
    cues = " ⏎ ".join(c["teks"] for c in mt["subtitle"]["cue"])
    L.append(f"| {x['urutan']} | {x['kode']} | {mmss(x['offset_dtk'])} | {x['vo']['durasi_dtk']} | "
             f"{jeda} | {visual} | {mt.get('panel_aktif') or '—'} | {cues} |")
open(os.path.join(BASE, "shot-plan-final-v3197-20261214.md"), "w").write("\n".join(L) + "\n")
print(json.dumps(gate, ensure_ascii=False, indent=1))
