#!/usr/bin/env python3
"""Konversi data-shot format rencana ep2 -> format engine + shot_plan sementara.

Tahap 0 rencana Opus 2026-12-23 (Lane C). Sumber kebenaran tetap
data-shot/blok04.json (format rencana, kata VO terkunci v1.0 tidak diubah);
hasilnya data-shot/blok04.engine.json yang dibaca block_engine._fix_shot:
  cam     [lon, lat, deg]   deg = zoom_km / (111.32 * cos(lat))
  pins    [nama, lon, lat, [r,g,b], sisi]
  shields [nama, lon, lat, [[r,g,b],[r,g,b]], emblem]
  level   region|tactical|war|micro (still/selingan = backdrop region)
  war     spec sektor arah (lihat ARAH_PASUKAN di bawah)

Pin tanpa koordinat (pasukan, tanggul/kamp, sungai) TIDAK dikarang titiknya:
dikeluarkan dari `pins` dan dicatat apa adanya di `pin_tanpa_koordinat`
dengan tanda [BELUM VERIFIED]. Blok pasukan war/micro juga tidak diberi
koordinat lon/lat karangan: base generatif war/micro tidak tergeoreferensi
dan titik persis penyeberangan/kemah/katapel [BELUM VERIFIED] schematic;
yang dikodekan hanya ARAH sektor hasil verifikasi sumber (Lane F, diteruskan
2026-12-23): Hulagu utama dari TIMUR Tigris depan Menara Ajami, Baiju dari
barat, Kitbuqa dari selatan/tenggara, Abbasid di dalam kota timur/tembok
timur, jembatan ponton hulu+hilir. Renderer (Lane A) menempatkan blok titik
dari sektor arah ini di atas base generatif.

Warna wash/pin dari frame terkunci/skrip sampel
(buat_final_dosis1_20261223.py + buat_region_tactical_base_kita_fix.py):
skrip sampel tidak mengisi info.PAL kecuali mosul=zengid, jadi wash yang
tergambar adalah info.pal() hash. Nilai hash itu yang dibekukan di
PALET_FRAME di bawah (dan dicerminkan ke style.realm_palette config blok04)
supaya render produksi = frame terkunci, bukan palet baru. Warna Armenia
BELUM ADA: tidak diisi dari hash/palet ep1, dicatat terbuka; pin Ani yang
berkoordinat memakai abu netral placeholder bertanda, bukan palet Armenia.
Shield Abbasid hitam polos dari registry SHIELD_NEGARA label_hierarki
(field (24,22,20), charge None).

Dua keputusan Skipper masih TERBUKA dan dikerjakan keadaan sekarang:
  - banner war wajib/opsional/tidak: data rencana banner=true dipertahankan
    apa adanya, ditandai terbuka di tiap spec war.
  - wash region dosis +1 gradasi (koreksi Skipper 2026-12-23 11:09),
    tidak diubah tool ini.

Shot plan: shot_plan.json episode (Blok 4 saja) dari beat-map-blok04.json,
SEMENTARA: offset/durasi estimasi kata/2,20 kata/dtk, diganti durasi VO
nyata sesudah VO diproduksi (Tahap 4). JN4: VO ringkasan 5,0 dtk lalu
hening jeda napas terkunci 3 dtk (jeda_sesudah_dtk).

Pakai: python konversi_data_shot_ep2.py [--episode-dir <folder 1258>]
"""
import argparse
import colorsys
import json
import math
import os
import zlib

# --- palet frame terkunci: info.pal() hash (PAL kosong di skrip sampel) ---
def _pal_hash(nama):
    h = zlib.crc32(nama.lower().encode("utf8")) % 360
    r, g, b = colorsys.hsv_to_rgb(h / 360, 0.28, 0.80)
    return [int(r * 255), int(g * 255), int(b * 255)]

PALET_FRAME = {
    "abbasid": _pal_hash("Abbasid Caliphate"),   # [146, 204, 190]
    "mongol": _pal_hash("Mongol Empire"),        # [173, 204, 146]
    "mosul": _pal_hash("Zengid Dynasty"),        # [204, 146, 151] info.PAL['mosul']
    "zengid": _pal_hash("Zengid Dynasty"),
}
# warna pin pasukan/kota yang sudah ada di data rencana (palet ep1):
WARNA_PIN_ADA = {
    "Hulagu's army": [140, 32, 44],        # Mongol Empire palet-polity ep1
    "Georgian contingent": [164, 40, 64],  # Kingdom of Georgia palet ep1
    "Tbilisi": [164, 40, 64],
}
ABU_PLACEHOLDER = [128, 128, 128]  # BUKAN palet Armenia; warna Armenia terbuka
SHIELD_ABBASID = [[24, 22, 20], [252, 242, 222]]  # hitam polos, registry

# --- arah pasukan terverifikasi sumber (Lane F); titik persis BELUM VERIFIED ---
SEKTOR_KEPUNG = [
    {"pihak": "Hulagu (pasukan utama Mongol)", "arah": "timur",
     "sisi_tigris": "timur", "catatan": "depan Menara Ajami; serangan utama ke tembok timur"},
    {"pihak": "Baiju", "arah": "barat", "sisi_tigris": "barat",
     "catatan": "menutup tepi barat Tigris"},
    {"pihak": "Kitbuqa", "arah": "selatan/tenggara", "sisi_tigris": "timur",
     "catatan": "sektor selatan/tenggara"},
    {"pihak": "Abbasid (garnisun kota)", "arah": "dalam kota timur",
     "sisi_tigris": "timur", "catatan": "di dalam kota timur, tembok timur"},
]
PONTON = [
    {"posisi_relatif": "hulu", "titik_persis": "[BELUM VERIFIED] schematic"},
    {"posisi_relatif": "hilir", "titik_persis": "[BELUM VERIFIED] schematic"},
]
CATATAN_ARAH = ("Arah sektor hasil verifikasi sumber (Lane F 2026-12-23); "
                "titik persis penyeberangan/kemah/katapel [BELUM VERIFIED] "
                "schematic, tidak dikarang koordinatnya. Blok titik digambar "
                "code dari sektor arah di atas base generatif (tidak "
                "tergeoreferensi), kiri-vs-kanan tegak lurus kamera.")

LEVEL_MODE = {"region": "region", "tactical": "tactical", "war": "war",
              "micro": "micro", "micro->war": "micro",
              "still": "region", "selingan": "region"}
ZOOM_BAKU_KM = {"region": 2000, "tactical": 1000, "war": 350, "micro": 20}


def cam_engine(cam_rencana, level):
    lon, lat = cam_rencana["pusat_lonlat"]
    km = cam_rencana.get("zoom_km") or ZOOM_BAKU_KM[level]
    deg = km / (111.32 * math.cos(math.radians(lat)))
    return [lon, lat, round(deg, 6)]


def warna_pin(pin):
    if pin.get("warna_rgb"):
        return pin["warna_rgb"], None
    nama = pin["nama"]
    if nama in WARNA_PIN_ADA:
        return WARNA_PIN_ADA[nama], None
    if nama == "Baghdad":
        return PALET_FRAME["abbasid"], "warna wash Abbasid frame terkunci (info.pal)"
    return ABU_PLACEHOLDER, ("warna [BELUM ADA] (Armenia terbuka); abu netral "
                             "placeholder, bukan palet faksi")


def spec_war(shot, level):
    """Spec war/micro format engine: sektor arah, tanpa blok berkoordinat."""
    war_rencana = shot.get("war") or {}
    kode = shot["kode"]
    spec = {
        "site": {"name": "Baghdad", "lon": 44.36, "lat": 33.31},
        "schematic": True,
        "blocks": [],
        "blocks_catatan": CATATAN_ARAH,
        "base_style": shot.get("base_war_style") or shot.get("base_micro_style"),
        "moving_objects": shot.get("moving_objects"),
        "banner": bool(war_rencana.get("banner")) if level == "war" else False,
        "banner_catatan": ("[TERBUKA] banner war wajib/opsional/tidak belum "
                           "divonis Skipper; keadaan sekarang apa adanya dari "
                           "data rencana (banner=true di B4-05)"
                           if level == "war" else
                           "micro tanpa banner (unit terkunci 2026-12-22 13:45)"),
    }
    if kode in ("B4-05", "B4-06", "B4-10", "B4-11"):
        spec["encirclement"] = {
            "ring": "tertutup",
            "alasan_celah": None,
            "sektor": SEKTOR_KEPUNG,
            "jembatan_ponton": PONTON,
            "catatan": CATATAN_ARAH,
        }
    if kode == "B4-06":
        spec["kontingen"] = [
            {"pihak": "Georgian contingent", "sektor": "[BELUM VERIFIED] schematic",
             "warna_rgb": WARNA_PIN_ADA["Georgian contingent"]},
            {"pihak": "Armenian contingent", "sektor": "[BELUM VERIFIED] schematic",
             "warna_rgb": None,
             "catatan": "warna Armenia [BELUM ADA], terbuka"},
        ]
    if kode == "B4-09":
        spec["encirclement"] = {
            "ring": "celah",
            "alasan_celah": ("sebelum pengepungan: banjir kamp pasukan lapangan "
                             "17 Jan 1258, ring kepung belum tertutup "
                             "(pengepungan mulai 29/30 Jan)"),
            "sektor": SEKTOR_KEPUNG,
            "catatan": CATATAN_ARAH,
        }
        spec["event"] = {
            "nama": "canal dikes / field army camp",
            "titik": None,
            "catatan": ("lokasi tanggul/kamp [BELUM VERIFIED]; jangan klaim "
                        "persis, risiko di luar bingkai micro 20 km belum "
                        "tercek ke sumber"),
        }
        spec["formasi"] = war_rencana.get("formasi")
    if war_rencana.get("formasi"):
        spec["formasi"] = war_rencana["formasi"]
    if war_rencana.get("landscape"):
        spec["landscape"] = war_rencana["landscape"]
    return spec


def konversi_shot(shot):
    level = shot.get("level") or LEVEL_MODE[shot["mode"]]
    out = {
        "kode": shot["kode"],
        "mode_rencana": shot["mode"],
        "level": level,
        "cam": cam_engine(shot["cam"], level),
        "act": shot.get("act") or [],
        "visual_utama": shot.get("visual_utama"),
        "aksi": shot.get("aksi"),
        "judul_atas": None,  # diisi di level blok; per-shot kosong = ikut blok
        "panel_kata_kunci": shot.get("panel_kata_kunci"),
        "panel_start_dtk": shot.get("panel_start_dtk"),
        "panel_kata_kunci_dtk": shot.get("panel_kata_kunci_dtk"),
        "catatan_timing": shot.get("catatan_timing"),
        "catatan": shot.get("catatan"),
    }
    if shot["kode"] in ("B4-01", "B4-02"):
        out["year_dec"] = 1257  # VO "By 1257"; snapshot blok tetap 1258
    # panel: format engine panel="still" (still-panel/still-fullscreen/selingan)
    panel = shot.get("panel")
    if panel and "still" in str(panel) or panel == "selingan":
        out["panel"] = "still"
        out["panel_rencana"] = panel
    # pins berkoordinat saja; sisanya dicatat, tidak dikarang
    pins, tanpa = [], []
    for pin in shot.get("pins") or []:
        if not pin.get("koordinat"):
            tanpa.append({"nama": pin["nama"], "jenis": pin.get("jenis"),
                          "warna_rgb": pin.get("warna_rgb"),
                          "schematic": True,
                          "catatan": "[BELUM VERIFIED] " + str(pin.get("catatan") or
                                     "koordinat belum ada; pin tidak digambar")})
            continue
        warna, catatan_warna = warna_pin(pin)
        pins.append([pin["nama"], pin["koordinat"][0], pin["koordinat"][1],
                     warna, "r"])
        if catatan_warna:
            out.setdefault("catatan_warna_pin", {})[pin["nama"]] = catatan_warna
    out["pins"] = pins
    if tanpa:
        out["pin_tanpa_koordinat"] = tanpa
    # shields format engine; hanya yang posisinya pasti (ibu kota)
    shields = []
    for sh in shot.get("shields") or []:
        if sh["nama"] == "Abbasid Caliphate":
            shields.append(["Abbasid Caliphate", 44.36, 33.31,
                            SHIELD_ABBASID, None])
    if shields:
        out["shields"] = shields
    # inset keymap dipertahankan apa adanya (gate inset_keymap membaca field ini)
    if shot.get("inset_keymap"):
        out["inset_keymap"] = shot["inset_keymap"]
    if shot.get("transisi_dari_sebelumnya"):
        out["transisi_dari_sebelumnya"] = shot["transisi_dari_sebelumnya"]
        out["transisi_durasi_dtk"] = shot.get("transisi_durasi_dtk")
    # route: hanya yang titiknya ada di data; tuntutan Hulagu = arah timur saja
    if shot["kode"] == "B4-03":
        out["route_rencana"] = {
            "jenis": "tuntutan", "schematic": True, "titik": None,
            "arah_dari": "timur",
            "catatan": ("Hulagu utama dari timur Tigris depan Menara Ajami "
                        "(verifikasi sumber Lane F); titik asal persis "
                        "[BELUM VERIFIED], panah tidak dikarang titiknya"),
        }
    if shot.get("routes"):
        titik = {p[0]: [p[1], p[2]] for p in pins}
        routes = []
        for r in shot["routes"]:
            if r.get("dari") in titik and r.get("ke") in titik:
                routes.append([r["jenis"], [titik[r["dari"]], titik[r["ke"]]]])
        if routes:
            out["routes"] = routes
            out["routes_catatan"] = ("garis asal kontingen schematic; asal "
                                     "persis kontingen Armenia (Ani) "
                                     "[BELUM VERIFIED]")
    # war/micro spec
    if level in ("war", "micro"):
        out["war"] = spec_war(shot, level)
        for fld in ("base_war_style", "base_micro_style", "moving_objects",
                    "furniture_war", "castle_style", "zoom_micro"):
            if shot.get(fld) is not None:
                out[fld] = shot[fld]
    for fld in ("aksi_cerita", "alasan_peta_diam", "quote", "judul_babak",
                "alasan_tanpa_quote", "jeda_napas_dtk", "angka_korban",
                "larangan"):
        if shot.get(fld) is not None:
            out[fld] = shot[fld]
    return out


def buat_shot_plan(rencana, beat):
    """shot_plan.json Blok 4 saja dari beat map; SEMENTARA pra-VO."""
    beat_by = {s["kode"]: s for s in beat["shots"]}
    rows = []
    for i, shot in enumerate(rencana["shots"]):
        b = beat_by[shot["kode"]]
        panel = shot.get("panel")
        if shot["kode"] == "JN4":
            jenis = "selingan"
        elif panel and "still" in str(panel):
            jenis = "panel"
        else:
            jenis = "tidak-ada"
        tahun = "1257" if shot["kode"] in ("B4-01", "B4-02") else "1258"
        row = {
            "urutan_blok": i + 1,
            "kode": shot["kode"],
            "episode": 2,
            "babak": 2,
            "blok": 4,
            "teks": shot["vo_teks_terkunci"],
            "tahun_layar": tahun,
            "offset_lokal_dtk": b["offset_estimasi_dtk"],
            "offset_global_dtk": b["offset_estimasi_dtk"],
            "offset_global_catatan": ("SEMENTARA: blok 4 saja, offset global = "
                                      "lokal sampai blok lain masuk plan"),
            "vo": {"file": None, "durasi_dtk": b["durasi_vo_estimasi_dtk"],
                   "status": "estimasi-beat-map-sementara",
                   "sumber": "beat-map-blok04.json kata/2,20 kata/dtk; "
                             "diganti durasi VO nyata Tahap 4"},
            "jeda_sesudah_dtk": b.get("jeda_napas_dtk") or 0,
            "visual_utama": shot.get("visual_utama"),
            "mode_rencana": shot["mode"],
            "still": {"file": None, "jenis": jenis,
                      "status": "belum-ada" if jenis != "tidak-ada" else "tanpa-panel"},
            "subtitle": {"tampil": True, "tahun_layar": tahun},
        }
        if shot.get("visual_utama") == "peta" and shot.get("aksi"):
            row["aksi_peta"] = shot["aksi"]
        if shot.get("aksi_cerita"):
            row["aksi_cerita"] = shot["aksi_cerita"]
        if shot.get("alasan_peta_diam"):
            row["alasan_peta_diam"] = shot["alasan_peta_diam"]
        if shot["kode"] == "JN4":
            row["jeda_napas_dtk"] = 3
            row["judul_babak"] = shot.get("judul_babak")
            row["quote"] = None
            row["alasan_tanpa_quote"] = shot.get("alasan_tanpa_quote")
            row["teks_selingan"] = ("In 1258, Baghdad surrendered, was looted, "
                                    "and its caliph was executed.")
        rows.append(row)
    total = beat["ringkasan"]["total_durasi_blok_estimasi_dtk"]
    return {
        "_status": ("SEMENTARA Tahap 0 Lane C 2026-12-23: Blok 4 saja, durasi "
                    "estimasi beat map (314 kata, +-146 dtk incl. jeda napas "
                    "JN4 3 dtk), BUKAN durasi VO nyata. Diganti Tahap 4 "
                    "sesudah VO diproduksi. Kata VO terkunci v1.0 apa adanya."),
        "proyek": "The World When Baghdad Fell (1251-1264)",
        "format": "map-timeline-regional",
        "versi_rencana": "blok04-sementara-beatmap-20261223",
        "sumber": {"data_shot_rencana": "data-shot/blok04.json",
                   "beat_map": "data-shot/beat-map-blok04.json",
                   "naskah": "naskah terkunci v1.0 2026-12-21"},
        "total_durasi_dtk": total,
        "total_shot": len(rows),
        "blok": [{"blok_nomor": 4, "blok": rencana["blok"], "babak": 2,
                  "render_terpisah": True, "offset_global_dtk": 0.0,
                  "durasi_blok_dtk": total, "jumlah_shot": len(rows),
                  "shots": rows}],
        "baris": rows,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode-dir", default=os.path.normpath(
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))
    a = ap.parse_args()
    ep = a.episode_dir
    rencana = json.load(open(os.path.join(ep, "data-shot", "blok04.json"),
                             encoding="utf8"))
    beat = json.load(open(os.path.join(ep, "data-shot", "beat-map-blok04.json"),
                          encoding="utf8"))
    shots = [konversi_shot(s) for s in rencana["shots"]]
    for s in shots:
        s.pop("judul_atas", None)
    hasil = {
        "_status": ("Format engine hasil konversi Tahap 0 Lane C 2026-12-23 "
                    "dari data-shot/blok04.json (format rencana, tidak "
                    "ditimpa). Pin/blok tanpa koordinat tetap kosong "
                    "[BELUM VERIFIED]; arah sektor pasukan terverifikasi "
                    "sumber Lane F. Banner war + wash dosis +1 (bukan HARD H3): keputusan "
                    "Skipper TERBUKA, dikerjakan keadaan sekarang. Warna "
                    "Armenia [BELUM ADA] terbuka."),
        "blok": rencana["blok"],
        "judul_atas": rencana["judul_atas"],
        "sumber": rencana["sumber"],
        "aturan_terkunci": rencana["aturan_terkunci"],
        "palet_frame_terkunci": PALET_FRAME,
        "shots": shots,
        "belum_bisa_diisi_dari_dataset": rencana["belum_bisa_diisi_dari_dataset"],
        "terbuka": [
            "banner war wajib/opsional/tidak: belum divonis Skipper, banner=true apa adanya",
            "wash region dosis +1 gradasi (koreksi Skipper 2026-12-23 11:09)",
            "warna Armenia: belum ada, pin Ani abu placeholder",
            "titik persis penyeberangan ponton/kemah/katapel/tanggul: [BELUM VERIFIED] schematic",
            "still 0/8, timing panel null (VO belum diproduksi), mask recolor Baghdad Feb 1258 belum dibuat",
        ],
    }
    out_ds = os.path.join(ep, "data-shot", "blok04.engine.json")
    with open(out_ds, "w", encoding="utf8") as f:
        json.dump(hasil, f, ensure_ascii=False, indent=1)
    plan = buat_shot_plan(rencana, beat)
    out_plan = os.path.join(ep, "shot_plan.json")
    with open(out_plan, "w", encoding="utf8") as f:
        json.dump(plan, f, ensure_ascii=False, indent=1)
    print("tulis", out_ds, len(shots), "shot")
    print("tulis", out_plan, plan["total_shot"], "shot,",
          plan["total_durasi_dtk"], "dtk sementara")


if __name__ == "__main__":
    main()
