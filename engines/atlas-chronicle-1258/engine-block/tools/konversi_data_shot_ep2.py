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

Banner SUDAH DIVONIS (Skipper 2026-12-23 09:26 WIB): banner hanya
region+tactical; war/micro/world TANPA banner. Tool ini memaksa
war.banner=false apa pun isi data rencana lama, dan meneruskan
banner_pasukan hanya untuk shot region/tactical. Wash region dosis +1
gradasi (koreksi Skipper 2026-12-23 11:09) tidak diubah tool ini.

Shot plan: shot_plan.json episode (Blok 4 saja).
  - Dengan --vo-manifest <vo-manifest.json>: durasi/offset dari VO
    NYATA manifest (unit per id_baris), status vo-nyata-manifest.
  - Tanpa manifest: SEMENTARA dari beat-map-blok04.json, estimasi
    kata/2,20 kata/dtk.
JN4 (aturan uji Blok 4, vonis Skipper 2026-12-23 11:48 WIB "Ikuti
saran opus"): hening jeda napas terkunci 3 dtk DULU (jeda_sesudah_dtk
shot sebelum JN4), baru kartu judul + ringkasan VO JN4;
jeda_sesudah_dtk JN4 = 0.

ANTI-REVERT (2026-12-23): menjalankan ulang tool ini TIDAK BOLEH
menimpa perbaikan lane di blok04.engine.json/shot_plan.json (cam
sampel terkunci, label/banner region+tactical, durasi VO nyata,
urutan JN4). Bila berkas keluaran sudah ada dan isinya berbeda dari
hasil generate, tool MENOLAK menulis apa pun (keluar 2) dan menyebut
beda-nya; menimpa hanya dengan flag eksplisit --paksa-timpa sesudah
beda itu dibaca manusia. Keluaran yang identik tidak ditulis ulang.

Pakai: python konversi_data_shot_ep2.py [--episode-dir <folder 1258>]
       [--vo-manifest <path vo-manifest.json>] [--paksa-timpa]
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
        # vonis Skipper 2026-12-23 09:26: banner hanya region+tactical;
        # war/micro/world tanpa banner, apa pun data rencana lama.
        "banner": False,
        "banner_catatan": ("Banner HANYA region+tactical, TIDAK di "
                           "war/micro/world (vonis Skipper 2026-12-23 "
                           "09:26 WIB); leader shield solid tanpa banner"),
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
    if war_rencana.get("gerak"):  # movement (Skipper 2026-12-23 21:35)
        spec["gerak"] = war_rencana["gerak"]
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
    # banner pasukan hanya region+tactical (vonis 2026-12-23 09:26);
    # deklarasi banner di level lain dibuang, bukan diteruskan.
    if level in ("region", "tactical") and shot.get("banner_pasukan"):
        out["banner_pasukan"] = shot["banner_pasukan"]
    # war/micro spec
    if level in ("war", "micro"):
        out["war"] = spec_war(shot, level)
        for fld in ("base_war_style", "base_micro_style", "moving_objects",
                    "furniture_war", "castle_style", "zoom_micro"):
            if shot.get(fld) is not None:
                out[fld] = shot[fld]
    for fld in ("aksi_cerita", "alasan_peta_diam", "quote", "judul_babak",
                "alasan_tanpa_quote", "jeda_napas_dtk", "angka_korban",
                "larangan", "jeda_vonis", "caption_kilas_balik",
                "rencana_pecah_shot", "catatan_jeda", "panel_data",
                "acuan_base_micro", "catatan_aksi_cerita",
                "catatan_format_engine", "transisi_keluar",
                "label_laut", "label_wilayah", "catatan_label_banner"):
        if shot.get(fld) is not None:
            out[fld] = shot[fld]
    return out


def buat_shot_plan(rencana, beat, manifest=None, manifest_path=None):
    """shot_plan.json Blok 4 saja.

    manifest ada -> durasi VO NYATA per unit (id_baris); tanpa ->
    estimasi beat map SEMENTARA. JN4: hening 3 dtk dulu (jeda sesudah
    shot sebelumnya), baru ringkasan VO; jeda_sesudah JN4 = 0.
    Offset dihitung kumulatif durasi+jeda supaya urutan itu konsisten.
    """
    beat_by = {s["kode"]: s for s in beat["shots"]}
    unit_by = {}
    if manifest:
        unit_by = {u["id_baris"]: u for u in manifest["unit"]}
        hilang = [s["kode"] for s in rencana["shots"]
                  if s["kode"] not in unit_by]
        if hilang:
            raise SystemExit("vo-manifest tidak memuat unit: "
                             + ", ".join(hilang))
    rows = []
    offset = 0.0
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
        if manifest:
            u = unit_by[shot["kode"]]
            durasi = u["durasi_dtk"]
            jeda = u.get("jeda_sesudah_rancang") or 0.0
            vo = {"file": u.get("berkas"), "durasi_dtk": durasi,
                  "status": "vo-nyata-manifest-helio",
                  "sumber": ("vo-manifest.json unit %s (Helio %s, take %s); "
                             "kata_ts null, ASR per kata belum jalan"
                             % (u.get("id_unit"),
                                (u.get("suara") or {}).get("id"),
                                u.get("take")))}
        else:
            durasi = b["durasi_vo_estimasi_dtk"]
            jeda = 0.0
            vo = {"file": None, "durasi_dtk": durasi,
                  "status": "estimasi-beat-map-sementara",
                  "sumber": "beat-map-blok04.json kata/2,20 kata/dtk; "
                            "diganti durasi VO nyata via --vo-manifest"}
        # JN4: hening 3 dtk SEBELUM ringkasan = jeda sesudah shot
        # sebelumnya; JN4 sendiri tanpa jeda sesudah.
        if shot["kode"] == "JN4":
            jeda = 0.0
            if rows:
                rows[-1]["jeda_sesudah_dtk"] = 3.0
                offset += 3.0 - (rows[-1].get("_jeda_awal") or 0.0)
        row = {
            "urutan_blok": i + 1,
            "kode": shot["kode"],
            "episode": 2,
            "babak": 2,
            "blok": 4,
            "teks": shot["vo_teks_terkunci"],
            "tahun_layar": tahun,
            "offset_lokal_dtk": round(offset, 3),
            "offset_global_dtk": round(offset, 3),
            "offset_global_catatan": ("SEMENTARA: blok 4 saja, offset global = "
                                      "lokal sampai blok lain masuk plan"),
            "vo": vo,
            "jeda_sesudah_dtk": jeda,
            "_jeda_awal": jeda,
            "visual_utama": shot.get("visual_utama"),
            "mode_rencana": shot["mode"],
            "still": {"file": None, "jenis": jenis,
                      "status": "belum-ada" if jenis != "tidak-ada" else "tanpa-panel"},
            "subtitle": {"tampil": True, "tahun_layar": tahun},
        }
        if shot.get("visual_utama") == "peta" and shot.get("aksi"):
            row["aksi_peta"] = shot["aksi"]
        for fld in ("aksi_cerita", "alasan_peta_diam", "jeda_vonis",
                    "caption_kilas_balik", "rencana_pecah_shot"):
            if shot.get(fld):
                row[fld] = shot[fld]
        if shot["kode"] == "JN4":
            row["jeda_napas_dtk"] = 3
            row["judul_babak"] = shot.get("judul_babak")
            row["quote"] = None
            row["alasan_tanpa_quote"] = shot.get("alasan_tanpa_quote")
            row["teks_selingan"] = ("In 1258, Baghdad surrendered, was looted, "
                                    "and its caliph was executed.")
            row["urutan_jeda_napas"] = (
                "hening 3 dtk dulu sesudah shot sebelumnya "
                "(jeda_sesudah_dtk=3) baru kartu judul + ringkasan VO; "
                "aturan uji Blok 4, vonis Skipper 2026-12-23 11:48 WIB "
                "'Ikuti saran opus'")
            # keluar blok lewat Rel Fullscreen (hard cut antarblok
            # DIGANTIKAN 2026-12-23 13:57-14:18), data dari data-shot.
            if shot.get("transisi_keluar") is not None:
                row["transisi_keluar"] = shot["transisi_keluar"]
        rows.append(row)
        offset += durasi + jeda
    for r in rows:
        r.pop("_jeda_awal", None)
    total = round(offset, 3)
    if manifest:
        status = ("Blok 4 saja, durasi VO NYATA manifest Helio "
                  "(%s): total %s dtk incl. hening 3 dtk sebelum "
                  "ringkasan JN4 (hening dulu, vonis Skipper 2026-12-23 "
                  "11:48 WIB 'Ikuti saran opus'). Kata VO terkunci v1.0 "
                  "apa adanya." % (manifest_path, total))
        versi = "blok04-vo-nyata-manifest"
        sumber = {"data_shot_rencana": "data-shot/blok04.json",
                  "beat_map": "data-shot/beat-map-blok04.json",
                  "naskah": "naskah terkunci v1.0 2026-12-21",
                  "vo_manifest": manifest_path}
    else:
        status = ("SEMENTARA: Blok 4 saja, durasi estimasi beat map, "
                  "BUKAN durasi VO nyata; total %s dtk incl. hening "
                  "3 dtk sebelum ringkasan JN4 (hening dulu, vonis "
                  "Skipper 2026-12-23 11:48 WIB). Pakai --vo-manifest "
                  "untuk durasi VO nyata. Kata VO terkunci v1.0 apa "
                  "adanya." % total)
        versi = "blok04-sementara-beatmap"
        sumber = {"data_shot_rencana": "data-shot/blok04.json",
                  "beat_map": "data-shot/beat-map-blok04.json",
                  "naskah": "naskah terkunci v1.0 2026-12-21"}
    return {
        "_status": status,
        "proyek": "The World When Baghdad Fell (1251-1264)",
        "format": "map-timeline-regional",
        "versi_rencana": versi,
        "sumber": sumber,
        "total_durasi_dtk": total,
        "total_shot": len(rows),
        "blok": [{"blok_nomor": 4, "blok": rencana["blok"], "babak": 2,
                  "render_terpisah": True, "offset_global_dtk": 0.0,
                  "durasi_blok_dtk": total, "jumlah_shot": len(rows),
                  "shots": rows}],
        "baris": rows,
    }


def _beda_ringkas(lama, baru, label):
    """Ringkas beda JSON lama vs hasil generate (untuk guard)."""
    beda = []
    if not isinstance(lama, dict) or not isinstance(baru, dict):
        return [label + ": struktur bukan objek JSON"]
    for k in sorted(set(lama) | set(baru)):
        if k in ("shots", "baris", "blok"):
            continue
        if lama.get(k) != baru.get(k):
            beda.append("%s.%s" % (label, k))
    lama_shot = {s.get("kode"): s for s in
                 lama.get("shots") or lama.get("baris") or []}
    baru_shot = {s.get("kode"): s for s in
                 baru.get("shots") or baru.get("baris") or []}
    for kode in sorted(set(lama_shot) | set(baru_shot), key=str):
        a, b = lama_shot.get(kode) or {}, baru_shot.get(kode) or {}
        for k in sorted(set(a) | set(b)):
            if a.get(k) != b.get(k):
                beda.append("%s %s.%s" % (label, kode, k))
    return beda


def _plan_vo_nyata(plan):
    return any("nyata" in str((r.get("vo") or {}).get("status", ""))
               or (r.get("vo") or {}).get("file")
               for r in plan.get("baris") or [])


def main():
    ap = argparse.ArgumentParser(
        description="Konversi data-shot Blok 4 ep2 -> engine + shot_plan. "
                    "Anti-revert: keluaran lama yang berbeda tidak ditimpa "
                    "tanpa --paksa-timpa.")
    ap.add_argument("--episode-dir", default=os.path.normpath(
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))
    ap.add_argument("--vo-manifest", default=None,
                    help="path vo-manifest.json; durasi shot_plan dari VO "
                         "nyata manifest, bukan estimasi beat map")
    ap.add_argument("--paksa-timpa", action="store_true",
                    help="timpa keluaran lama yang berbeda dari hasil "
                         "generate (termasuk shot_plan VO nyata); hanya "
                         "sesudah beda yang dilaporkan guard dibaca")
    a = ap.parse_args()
    ep = a.episode_dir
    rencana = json.load(open(os.path.join(ep, "data-shot", "blok04.json"),
                             encoding="utf8"))
    beat = json.load(open(os.path.join(ep, "data-shot", "beat-map-blok04.json"),
                          encoding="utf8"))
    manifest = None
    if a.vo_manifest:
        manifest = json.load(open(os.path.expanduser(a.vo_manifest),
                                  encoding="utf8"))
    shots = [konversi_shot(s) for s in rencana["shots"]]
    for s in shots:
        s.pop("judul_atas", None)
    hasil = {
        "_status": ("Format engine hasil konversi dari data-shot/blok04.json "
                    "(format rencana, tidak ditimpa). Pin/blok tanpa "
                    "koordinat tetap kosong [BELUM VERIFIED]; arah sektor "
                    "pasukan terverifikasi sumber Lane F. Banner hanya "
                    "region+tactical, war/micro/world tanpa banner (vonis "
                    "Skipper 2026-12-23 09:26 WIB). Wash dosis +1 gradasi "
                    "(bukan HARD H3, koreksi 11:09). Warna Armenia "
                    "[BELUM ADA] terbuka."),
        "blok": rencana["blok"],
        "judul_atas": rencana["judul_atas"],
        "sumber": rencana["sumber"],
        "aturan_terkunci": rencana["aturan_terkunci"],
        "palet_frame_terkunci": PALET_FRAME,
        "shots": shots,
        "belum_bisa_diisi_dari_dataset": rencana["belum_bisa_diisi_dari_dataset"],
        "terbuka": [
            "wash region dosis +1 gradasi (koreksi Skipper 2026-12-23 11:09)",
            "warna Armenia: belum ada, pin Ani abu placeholder",
            "titik persis penyeberangan ponton/kemah/katapel/tanggul: [BELUM VERIFIED] schematic",
            "still 0/8, timing panel null (kata_ts/ASR belum jalan), mask recolor Baghdad Feb 1258 belum dibuat",
        ],
    }
    plan = buat_shot_plan(rencana, beat, manifest, a.vo_manifest)
    keluaran = [
        (os.path.join(ep, "data-shot", "blok04.engine.json"), hasil,
         "blok04.engine.json"),
        (os.path.join(ep, "shot_plan.json"), plan, "shot_plan.json"),
    ]
    # Guard anti-revert: periksa SEMUA keluaran sebelum menulis apa pun.
    penolakan = []
    tulis = []
    for path, data, label in keluaran:
        if not os.path.exists(path):
            tulis.append((path, data, label))
            continue
        lama = json.load(open(path, encoding="utf8"))
        if lama == data:
            print("identik, tidak ditulis ulang:", path)
            continue
        beda = _beda_ringkas(lama, data, label)
        if label == "shot_plan.json" and _plan_vo_nyata(lama) \
                and not _plan_vo_nyata(data):
            beda.insert(0, "shot_plan.json LAMA sudah VO NYATA, hasil "
                           "generate estimasi beat map (pakai "
                           "--vo-manifest)")
        if a.paksa_timpa:
            print("PAKSA TIMPA %s; beda yang ditimpa: %s"
                  % (path, "; ".join(beda[:20])))
            tulis.append((path, data, label))
        else:
            penolakan.append((path, beda))
    if penolakan:
        print("MENOLAK MENIMPA (anti-revert): keluaran lama berbeda dari "
              "hasil generate; tidak ada berkas ditulis.")
        for path, beda in penolakan:
            print("-", path)
            for b in beda[:30]:
                print("   beda:", b)
            if len(beda) > 30:
                print("   ... dan %d beda lain" % (len(beda) - 30))
        print("Baca bedanya; bila memang mau menimpa, jalankan ulang "
              "dengan --paksa-timpa.")
        raise SystemExit(2)
    for path, data, label in tulis:
        with open(path, "w", encoding="utf8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        print("tulis", path)
    print("shot", plan["total_shot"], "total", plan["total_durasi_dtk"],
          "dtk", "VO nyata manifest" if manifest else "estimasi beat map")

if __name__ == "__main__":
    main()
