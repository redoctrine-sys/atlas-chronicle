#!/usr/bin/env python3
"""Peta dunia 1258 (Lane D, ep2 Atlas Chronicle) — gambar ulang dari
pipeline buat_world_touchup_d_naik.py, BUKAN membuka PNG frame contoh.

Renderer dasar = engines/atlas-chronicle-1204/peta/
render_peta_dunia_1204_v4.py dieksekusi parametrik 1920x1080 dengan
patch di memori (file renderer ep1 tidak diubah):
  YEAR=1258 (irisan Cliopatria 1250-1259), EVENTS/EVENT_COL 1258,
  overlay M1/M2 + data SUCCESSORS/ZONES + kredit 1204 DIHAPUS dari
  source sebelum exec (assert tidak ada sisa), label event manual
  untuk negara kecil di Mediterania/Balkan.

Kunci world dipertahankan persis pipeline touchup-D:
  recolor_world_b -> grade_base('world') -> sea wash D pigmen
  (248,219,170) opacity 0,75 selection ~land seluruh frame dari
  LAND_MASK asli (tanpa border oval) -> render(tanpa_border_oval=True,
  touchup_land_sea=1.25, touchup_fill_olive=0.35) -> furniture border sobekan plat buku A +
  judul Act 2 + subtitle plakat Alegreya 24 y1029. Tanpa legend/inset.

Entitas 1258 (rencana Opus bagian C + Tahap 3):
  Mongol Empire SATU poligon tanpa batas ulus; Abbasid Caliphate;
  Mosul (geometri override mosul-1250.json, BUKAN Zengid);
  Sultanate of Rum + Armenian Cilicia vassal wash pucat;
  Mamluk Sultanate Mesir dengan MASK KOREKSI: bagian Suriah poligon
  Cliopatria (Aleppo/Damascus, sejarahnya Ayyubid s.d. 1260) dipotong
  dari wash (lat>31,6 & lon>33,5) dan dibiarkan netral tanpa label
  [ditandai di log]; Southern Song; Goryeo; Nicaean Empire;
  Latin Empire marker titik Konstantinopel (poligon mungil, titik
  kota di luar poligon data); Epirus; Trebizond; Second Bulgarian
  Empire; Antioch/Tripoli/Jerusalem; Delhi Sultanate (nama data
  'Mamluk Dynasty' = dinasti Delhi, duplikat kurung '(Delhi
  Sultanate)' tersaring filter renderer); Kingdom of Hungary.
  Kingdom of Dali di-wash warna Mongol TANPA label [mask koreksi:
  jatuh 1253-54, label Dali terlarang 1258].
  Dilarang tampil: Ilkhanate/Yuan/Golden Horde/Chagatai/Byzantine/
  Great Jin/Khwarezmid/Angevin/Sena/Ghurid/Dali/Zengid/Ayyubid/
  Kerait/Naiman/1204 — dicek deny-list, wajib nol.

Warna wash: Mongol merah banner frame terkunci (168,52,38);
Abbasid teal + Mosul pink mengikuti catatan regrading frame region
(teal Abbasid, pink Zengid->Mosul); sisanya pilihan Lane D muted
watercolor, vonis mata Skipper. Warna Armenia masih terbuka
(rencana Opus) — violet pucat sementara.

Data cliopatria.geojson + SR_50M tidak ada di repo; diambil dari
~/workspace/produksi-1204/peta/ (env PETA_PROD_1204). Border plat
buku dari produksi-1258/loop-micro-war (env BORDER_PLAT_SCRIPT).
Jalankan venv engine (shapely tidak perlu; numpy/PIL/scipy perlu):
  ~/workspace/tes-engine-blok1-20261216/venv/bin/python <script>
Output: OUT_WORLD (default your_files/world-1258-final-20261223.png)
+ salinan OUT_WORLD_ASSET (default produksi-1258/assets-ep2-20261223/
peta/peta-dunia-1258.png), masing-masing + sidecar .grade.json.

Opsi polos (flag --polos, atau main(polos=True)): tanpa judul, tanpa
subtitle Blok 4, tanpa label negara (event + manual, termasuk dot/garis).
Wash, grading, label samudra, dan kredit tetap. Keluaran sendiri
(tidak menimpa keluaran mode lama, tidak menyalin ke aset):
OUT_WORLD_POLOS (berborder), OUT_WORLD_POLOS_DASAR (tanpa border, induk
inset), OUT_WORLD_POLOS_DARAT (mask darat renderer, untuk land check).
Bawaan ketiganya di aset ep2 peta/ (tahan restart, ditemukan frame_beat/
api_world/inset_anchor lewat OUT_POLOS* modul ini); env menimpa. Folder
kerja perantara mengikuti TMPDIR (default /tmp).
"""
import importlib.util
import os
import re
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

HOME = os.path.expanduser("~")
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(SCRIPT_DIR, "..", "..", ".."))
PETA_REPO = f"{REPO}/engines/atlas-chronicle-1204/peta"
ENGINE_BLOCK = f"{REPO}/engines/atlas-chronicle-1204/engine-block"
PETA_PROD = os.environ.get("PETA_PROD_1204",
                           f"{HOME}/workspace/produksi-1204/peta")
OUT = os.environ.get(
    "OUT_WORLD",
    f"{HOME}/workspace/your_files/world-1258-final-20261223.png")
OUT_ASSET = os.environ.get(
    "OUT_WORLD_ASSET",
    f"{HOME}/workspace/produksi-1258/assets-ep2-20261223/peta/"
    "peta-dunia-1258.png")
BORDER_SCRIPT = os.environ.get(
    "BORDER_PLAT_SCRIPT",
    f"{HOME}/workspace/produksi-1258/loop-micro-war/"
    "buat_border_sobekan_plat_buku.py")
MOSUL_GEOM = (f"{ENGINE_BLOCK}/data/override-geom/mosul-1250.json")
TMP = os.path.join(os.environ.get("TMPDIR") or "/tmp", "world-1258")
PETA_ASSET = (f"{HOME}/workspace/produksi-1258/assets-ep2-20261223/peta")
OUT_POLOS = os.environ.get("OUT_WORLD_POLOS",
                           f"{PETA_ASSET}/world-1258-polos.png")
OUT_POLOS_DASAR = os.environ.get("OUT_WORLD_POLOS_DASAR",
                                 f"{PETA_ASSET}/world-1258-polos-dasar.png")
OUT_POLOS_DARAT = os.environ.get("OUT_WORLD_POLOS_DARAT",
                                 f"{PETA_ASSET}/world-1258-polos-darat.png")
os.makedirs(TMP, exist_ok=True)
YEAR = 1258

# --- event 1258: (kunci, pola nama data, kota marker, titik marker,
#     titik label renderer) — label None di LABEL_TAMPIL = wash saja,
#     label digambar manual (LABEL_MANUAL) untuk negara kecil.
EVENTS_1258 = [
    ("Mongol",    r"^mongol empire$", "Samarkand", (66.95, 39.65), (84.0, 50.5)),
    ("Abbasid",   r"^abbasid caliphate$", "Baghdad", (44.37, 33.31), (49.5, 28.8)),
    ("Mosul",     r"^mosul$", "Mosul", (43.13, 36.34), (44.8, 37.8)),
    ("Rum",       r"^sultanate of rum$", "Konya", (32.48, 37.87), (35.5, 41.2)),
    ("Armenia",   r"^armenian kingdom of cilicia$", "Sis", (35.81, 37.45), (35.8, 37.45)),
    ("Mamluk",    r"^mamluk sultanate$", "Cairo", (31.24, 30.04), (29.8, 26.6)),
    ("Song",      r"^southern song$", "Hangzhou", (120.17, 30.25), (111.5, 29.3)),
    ("Goryeo",    r"^goryeo$", "Seoul", (126.98, 37.57), (130.5, 39.8)),
    ("Nicaea",    r"^nicaean empire$", "Nicaea", (29.72, 40.43), (24.5, 36.2)),
    ("Latin",     r"^latin empire$", "Constantinople", (28.98, 41.01), (28.98, 41.01)),
    ("Epirus",    r"^despotate of epirus$", "Arta", (20.98, 39.16), (20.98, 39.16)),
    ("Trebizond", r"^empire of trebizond$", "Trebizond", (37.8, 41.0), (37.8, 41.0)),
    ("Bulgaria",  r"^second bulgarian empire$", "Tarnovo", (25.62, 43.08), (25.62, 43.08)),
    ("Antioch",   r"^principality of antioch$", "Antioch", (36.16, 36.20), (36.16, 36.20)),
    ("Tripoli",   r"^county of tripoli$", "Tripoli", (36.0, 34.2), (36.0, 34.2)),
    ("Jerusalem", r"^kingdom of jerusalem$", "Jerusalem", (34.9, 32.1), (34.9, 32.1)),
    ("Delhi",     r"^mamluk dynasty$", "Delhi", (77.21, 28.61), (77.5, 24.3)),
    ("Hungary",   r"^kingdom of hungary$", "Buda", (19.04, 47.50), (18.5, 50.0)),
    ("Dali",      r"^kingdom of dali$", "Dali", (100.27, 25.69), (100.27, 25.69)),
]
EVENT_COL_1258 = {
    "Mongol":    (168, 52, 38),    # merah banner Mongols frame terkunci
    "Abbasid":   (18, 120, 110),   # teal Abbasid frame region
    "Mosul":     (204, 98, 128),   # pink Zengid->Mosul frame region
    "Rum":       (196, 150, 90),   # vassal pucat (densitas rendah)
    "Armenia":   (140, 105, 170),  # vassal pucat; warna Armenia terbuka
    "Mamluk":    (214, 152, 32),   # oker emas
    "Song":      (34, 110, 60),    # hijau hutan
    "Goryeo":    (90, 150, 190),
    "Nicaea":    (122, 52, 132),   # ungu Tirus
    "Latin":     (200, 90, 90),
    "Epirus":    (90, 140, 90),
    "Trebizond": (70, 120, 160),
    "Bulgaria":  (180, 90, 60),
    "Antioch":   (190, 60, 60),
    "Tripoli":   (210, 110, 70),
    "Jerusalem": (170, 140, 40),
    "Delhi":     (70, 80, 170),
    "Hungary":   (110, 140, 60),
    "Dali":      (168, 52, 38),    # = Mongol, tanpa label [mask koreksi]
}
# densitas wash per kunci; default EVENT_DENS renderer 0,92.
EVENT_DENS_1258 = {"Rum": 0.60, "Armenia": 0.65, "Mosul": 0.75,
                   "Hungary": 0.80, "Bulgaria": 0.75, "Epirus": 0.70,
                   "Trebizond": 0.70, "Latin": 0.85, "Antioch": 0.85,
                   "Tripoli": 0.85, "Jerusalem": 0.85, "Goryeo": 0.80}
# nama tampil label renderer; None = wash saja (label manual/tanpa label)
LABEL_TAMPIL_1258 = {
    "Mongol Empire": "Mongol Empire",
    "Abbasid Caliphate": "Abbasid Caliphate",
    "Mosul": "Mosul",
    "Sultanate of Rum": "Sultanate of Rum",
    "Armenian Kingdom of Cilicia": None,
    "Mamluk Sultanate": "Mamluk Sultanate",
    "Southern Song": "Southern Song",
    "Goryeo": "Goryeo",
    "Nicaean Empire": "Nicaean Empire",
    "Latin Empire": None,
    "Despotate of Epirus": None,
    "Empire of Trebizond": None,
    "Second Bulgarian Empire": None,
    "Principality of Antioch": None,
    "County of Tripoli": None,
    "Kingdom of Jerusalem": None,
    "Mamluk Dynasty": "Delhi Sultanate",
    "Kingdom of Hungary": "Kingdom of Hungary",
    "Kingdom of Dali": None,       # [mask koreksi] tanpa label
}
# label manual negara kecil: (teks, titik label lon/lat, titik dot)
LABEL_MANUAL = [
    ("Latin Empire", (21.5, 43.2), (28.98, 41.01)),
    ("Second Bulgarian Empire", (24.5, 46.2), (25.62, 43.08)),
    ("Epirus", (15.0, 34.8), (20.98, 39.16)),
    ("Trebizond", (45.0, 45.5), (39.72, 41.00)),
    ("Armenian Cilicia", (32.5, 34.4), (35.81, 37.45)),
    ("Antioch", (32.5, 36.4), (36.16, 36.20)),
    ("Tripoli", (32.5, 32.4), (35.85, 34.44)),
    ("Jerusalem", (32.5, 30.4), (35.21, 31.78)),
]
DENY_LABEL = ["Ilkhanate", "Yuan", "Golden Horde", "Chagatai",
              "Byzantine", "Great Jin", "Khwarezmid", "Angevin",
              "Sena", "Ghurid", "Dali", "Zengid", "Ayyubid",
              "Kerait", "Naiman", "1204"]
CREDIT_1258 = ("Map data: Cliopatria (Seshat Global History Databank), "
               "CC BY 4.0 · Coastlines: Natural Earth (public domain) "
               "— borders approximate")
JUDUL = (2, "Baghdad", "The Fall of Baghdad", 1258)
SUBTITLE = ["By 1257, Baghdad was old, rich, and",
            "certain of its own importance."]


def patch_renderer(src):
    """Patch source renderer 1204 -> 1258; gagal keras bila pola hilang."""
    def sub(pat, repl, s, n=1, flags=0):
        s2, k = re.subn(pat, repl, s, count=n, flags=flags)
        assert k == n, f"patch gagal: {pat[:70]}"
        return s2

    src = sub(r'\A#!/usr/bin/env python3\n""".*?"""\n',
              "# renderer dasar ep1, dipatch ke 1258 (docstring 1204 dibuang)\n",
              src, flags=re.S)
    src = src.replace("W, H = 3840, 2160", "W, H = 1920, 1080", 1)
    src = re.sub(r"(?m)^((?:CLOSE|GROW|INNER)_K\s*= int\(\d \* U \+ 1\))$",
                 r"\1 | 1", src)          # kernel ganjil di 1920
    src = sub(r"(?m)^YEAR = 1204$", f"YEAR = {YEAR}", src)
    src = sub(r"EVENT_COL = \{.*?\n\}",
              "EVENT_COL = " + repr(EVENT_COL_1258) + "\n"
              "EVENT_DENS_BY_KEY = " + repr(EVENT_DENS_1258),
              src, flags=re.S)
    # daftar polity aktif dicetak SEBELUM menggambar + override Mosul
    inject = (
        'print(f"polity aktif {YEAR} (POLITY, tanpa RELATION/kurung): '
        '{len(polities)}", flush=True)\n'
        'for _i, _n in enumerate(sorted(polities), 1):\n'
        '    print(f"  {_i:3d}. {_n}", flush=True)\n'
        'assert "Zengid Dynasty" in polities\n'
        '_mosul = json.load(open(MOSUL_GEOM_PATH))\n'
        'polities["Mosul"] = ll_parts(_mosul)\n'
        'del polities["Zengid Dynasty"]\n'
        'print("[override] Zengid Dynasty -> Mosul '
        '(mosul-1250.json, Lu\'lu\' bukan Zengid)", flush=True)\n')
    src = sub(r'log\(f"polity bersih \{YEAR\}: \{len\(polities\)\} '
              r'\(target 134\)"\)\nif len\(polities\) != 134:\n'
              r'    log\("PERINGATAN: jumlah polity != 134 — '
              r'cek filter/snapshot"\)\n', inject, src)
    src = sub(r"EVENTS = \[.*?\n\]\n", "EVENTS = " + repr(EVENTS_1258) + "\n",
              src, flags=re.S)
    src = sub(r'LABEL_TAMPIL = \{[^}]*\}',
              "LABEL_TAMPIL = " + repr(LABEL_TAMPIL_1258), src)
    src = sub(r"    event_labels\.append\(\(LABEL_TAMPIL\.get\(chosen\[0\], "
              r"chosen\[0\]\), lab\)\)",
              "    _disp = LABEL_TAMPIL.get(chosen[0], chosen[0])\n"
              "    if _disp:\n"
              "        event_labels.append((_disp, lab))", src)
    # blok M4/Delhi 1204 -> cek Delhi 1258
    src = sub(r'log\("M4 Delhi.*?# ---------------- M1 & M2[^\n]*\n',
              'delhi_hits = sorted(n for n, parts in polities.items() '
              'if contains(parts, 77.21, 28.61))\n'
              'log(f"  titik Delhi 1258 ada di: {delhi_hits} '
              '(Mamluk Dynasty = Delhi Sultanate)")\n', src, flags=re.S)
    # hapus data + fungsi overlay M1/M2 (+ palet zona M2)
    src = sub(r"(?m)^(HATCH_PLAIN|ZONE_COL|ZONE_EDGE)\s*=.*\n", "", src, n=3)
    src = sub(r"SUCCESSORS = \[.*?\n\]\nZONES = \[.*?\n\]\n", "",
              src, flags=re.S)
    src = sub(r"(?m)^_succ_px = .*\n", "", src)
    src = sub(r"# ---------------- v4: overlay M1 / M2.*?# ---------------- render ----------------",
              "# ---------------- render ----------------", src, flags=re.S)
    src = sub(r"def render\(base1, mode, labels=True, borders=False, "
              r"m1=False, m2=False, borderless=False,",
              "def render(base1, mode, labels=True, borders=False, "
              "borderless=False,", src)
    src = sub(r"    # v4: M2 dan M1 hanya bila diminta.*?\n"
              r"    if m1:\n        img = Image\.alpha_composite\(img, "
              r"m1_overlay_2x\(\)\)\n", "", src, flags=re.S)
    # mask koreksi Suriah Mamluk sebelum wash event
    cut = ('polity_masks = {n: clean_polity_mask(n) '
           'for n in sorted(event_names)}\n'
           '_mx, _my = proj1(33.5, 31.6)\n'
           'ImageDraw.Draw(polity_masks["Mamluk Sultanate"]).rectangle(\n'
           '    [_mx, 0, CW, _my], fill=0)\n'
           'print("[mask koreksi] Suriah (Aleppo/Damascus) dipotong dari '
           'wash Mamluk Sultanate: netral tanpa label, sejarahnya '
           'Ayyubid s.d. 1260", flush=True)\n')
    src = sub(r"polity_masks = \{n: clean_polity_mask\(n\) "
              r"for n in sorted\(event_names\)\}\n", cut, src)
    src = sub(r"wash\(to1x\(polity_masks\[n\]\), 2000 \+ i, EVENT_DENS\)",
              "wash(to1x(polity_masks[n]), 2000 + i, "
              "EVENT_DENS_BY_KEY.get(key, EVENT_DENS))", src)
    # kredit 1204 -> kredit 1258
    src = sub(r'    attr = \("Map data:.*?approximate"\)',
              "    attr = " + repr(CREDIT_1258), src, flags=re.S)
    return src


def main(polos=False):
    for name, src_path in [
            ("cliopatria.geojson", f"{PETA_PROD}/cliopatria.geojson"),
            ("ne_110m_land.geojson", f"{PETA_REPO}/ne_110m_land.geojson"),
            ("SR_50M", f"{PETA_PROD}/SR_50M"),
            ("fonts", f"{PETA_REPO}/fonts")]:
        dst = os.path.join(TMP, name)
        if os.path.islink(dst) or (os.path.exists(dst)
                                   and not os.path.isdir(dst)):
            os.remove(dst)
        if not os.path.exists(dst):
            os.symlink(src_path, dst)

    src = open(f"{PETA_REPO}/render_peta_dunia_1204_v4.py").read()
    src = patch_renderer(src)
    cut = src.index('import sys\nif "--borderless-only"')
    for sisa in ("Byzantium partitioned", "Byzantine partition",
                 "Kerait", "Naiman", "m1_overlay", "m2_overlay",
                 "SUCCESSORS", "ZONES"):
        assert sisa not in src[:cut], f"sisa overlay/kredit lama: {sisa}"
    ns = {"__file__": os.path.join(TMP, "render_peta_dunia_1258_base.py"),
          "__name__": "world_1258", "MOSUL_GEOM_PATH": MOSUL_GEOM}
    exec(compile(src[:cut], ns["__file__"], "exec"), ns)
    W, H = ns["W"], ns["H"]
    print(f"renderer 1258: W={W} H={H} polity={len(ns['polities'])} "
          f"event={sorted(ns['event_names'])}", flush=True)

    # --- verifikasi titik kota (data, sebelum menggambar furniture) ---
    uji = [("Baghdad", 44.37, 33.31, "Abbasid Caliphate"),
           ("Tbilisi", 44.78, 41.72, "Mongol Empire"),
           ("Sarai", 47.5, 47.2, "Mongol Empire"),
           ("Samarkand", 66.95, 39.65, "Mongol Empire"),
           ("Beijing", 116.40, 39.90, "Mongol Empire"),
           ("Hangzhou", 120.17, 30.25, "Southern Song"),
           ("Mosul", 43.13, 36.34, "Mosul"),
           ("Cairo", 31.24, 30.04, "Mamluk Sultanate"),
           ("Delhi", 77.21, 28.61, "Mamluk Dynasty")]
    for kota, lon, lat, harap in uji:
        hits = sorted(n for n, p in ns["polities"].items()
                      if ns["contains"](p, lon, lat))
        ok = harap in hits
        print(f"uji titik {kota}: {hits} -> {harap} "
              f"[{'OK' if ok else 'GAGAL'}]")
        assert ok, f"{kota} bukan di {harap}: {hits}"
    assert "Zengid Dynasty" not in ns["polities"]

    sys.path.insert(0, ENGINE_BLOCK)
    from mapstyle.world_parchment import recolor_world_b
    from mapstyle.sea_region import sea_wash_cfg, sea_wash_layer
    from mapstyle.regrading_war_micro import (grade_base, tulis_sidecar,
                                              TARGET_PERKAMEN,
                                              coklat_dalam_range,
                                              RANGE_COKLAT)
    from mapstyle.frame_furniture import draw_judul_atas_region
    from mapstyle.subtitle_plakat import draw_subtitle_plakat

    # --- coloring B + grade world + sea wash D (kunci touchup-D) ---
    base_b = recolor_world_b(
        Image.fromarray(np.clip(ns["event1"], 0, 255).astype(np.uint8)),
        size=(W, H))
    base_b = grade_base(base_b, "world")
    arr = np.asarray(base_b).astype(np.float32)
    land_arr = np.asarray(ns["LAND_MASK"].resize((W, H), Image.BOX),
                          np.float32) / 255.0
    land = land_arr > 0.5
    sea_mask = ~land
    globe = np.asarray(ns["GLOBE_MASK"].resize((W, H), Image.BOX),
                       np.float32) / 255.0 > 0.5
    cfg = dict(sea_wash_cfg(True, level="world"),
               paper=TARGET_PERKAMEN["world"])
    print("sea cfg world:", cfg)
    assert tuple(cfg["pigmen"]) == (248, 219, 170)
    assert float(cfg["opacity"]) == 0.75
    sea_img, alpha, sel = sea_wash_layer(land, cfg)
    assert (sel == sea_mask).all()
    arr[sea_mask] = sea_img[sea_mask]

    world = ns["render"](arr, "event", labels=not polos,
                         tanpa_border_oval=True, touchup_land_sea=1.25,
                         touchup_fill_olive=0.35)
    assert world.size == (1920, 1080)

    # --- label manual negara kecil + marker Latin (dot + garis) ---
    d = ImageDraw.Draw(world)
    f_lab = ImageFont.truetype(f"{PETA_REPO}/fonts/Alegreya.ttf", 14)
    try:
        f_lab.set_variation_by_axes([700])
    except Exception:
        pass
    ink, halo = (52, 40, 28), (244, 236, 216)
    for teks, (llon, llat), (dlon, dlat) in ([] if polos else LABEL_MANUAL):
        lx, ly = [v / ns["SS"] for v in ns["proj1"](llon, llat)]
        dx, dy = [v / ns["SS"] for v in ns["proj1"](dlon, dlat)]
        d.line([(lx, ly), (dx, dy)], fill=ink, width=1)
        d.ellipse([dx - 3, dy - 3, dx + 3, dy + 3], fill=ink,
                  outline=halo, width=1)
        d.text((lx, ly), teks, font=f_lab, fill=ink, anchor="mm",
               stroke_width=3, stroke_fill=halo)

    label_tampil = [n for n, _ in ns["event_labels"]] + \
        [t for t, _, _ in LABEL_MANUAL] + \
        ["ATLANTIC", "PACIFIC", "INDIAN", "SOUTHERN", CREDIT_1258,
         f"Act {JUDUL[0]}. {JUDUL[1]}: {JUDUL[2]} ({JUDUL[3]})"] + SUBTITLE
    if polos:
        label_tampil = ["ATLANTIC", "PACIFIC", "INDIAN", "SOUTHERN",
                        CREDIT_1258]
    print("label tampil:", label_tampil)
    langgar = [(deny, lab) for lab in label_tampil for deny in DENY_LABEL
               if deny.lower() in lab.lower()]
    print(f"deny-list label: {len(langgar)} pelanggaran {langgar}")
    assert not langgar

    base_path = (OUT_POLOS_DASAR if polos
                 else f"{TMP}/world-1258-sebelum-furniture.png")
    if polos:
        for path in (OUT_POLOS, OUT_POLOS_DASAR, OUT_POLOS_DARAT):
            os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        Image.fromarray(land.astype(np.uint8) * 255).save(OUT_POLOS_DARAT)
    world.save(base_path)

    # --- furniture: border sobekan plat buku A + subtitle + judul ---
    spec = importlib.util.spec_from_file_location("borderplat",
                                                  BORDER_SCRIPT)
    border = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(border)
    berborder = border.varian_a(base_path)
    if polos:
        frame, rects = berborder, []
        frame.save(OUT_POLOS)
        print("sidecar:", tulis_sidecar(OUT_POLOS, "world"))
        print("tersimpan polos:", OUT_POLOS, frame.size)
        print("dasar tanpa border:", OUT_POLOS_DASAR)
        print("mask darat:", OUT_POLOS_DARAT)
    else:
        frame, sub_rect = draw_subtitle_plakat(
            berborder, SUBTITLE, f"{PETA_PROD}/fonts/Alegreya.ttf")
        judul_rect = draw_judul_atas_region(frame, *JUDUL)
        print("judul rect:", judul_rect, "subtitle rect:", sub_rect)

        for out in (OUT, OUT_ASSET):
            os.makedirs(os.path.dirname(out), exist_ok=True)
        frame.save(OUT)
        shutil.copyfile(OUT, OUT_ASSET)
        print("sidecar:", tulis_sidecar(OUT, "world"))
        print("sidecar asset:", tulis_sidecar(OUT_ASSET, "world"))
        print("tersimpan:", OUT, frame.size)
        print("salinan aset:", OUT_ASSET)
        rects = [judul_rect, sub_rect]

    # --- verifikasi sea RANGE_COKLAT + laut satu nada (frame final) ---
    b = np.asarray(frame).astype(int)
    yy, xx = np.mgrid[0:H, 0:W]
    edge_dist = np.minimum(np.minimum(xx, W - 1 - xx),
                           np.minimum(yy, H - 1 - yy))
    allowed = np.zeros((H, W), bool)
    for (x0, y0, x1, y1) in rects:
        allowed[max(0, y0 - 16):y1 + 17, max(0, x0 - 16):x1 + 17] = True
    dist_sea = ndimage.distance_transform_edt(sea_mask)
    interior = sea_mask & (dist_sea > 12) & (edge_dist > 60) & ~allowed
    med = [float(v) for v in np.median(b[interior], axis=0)]
    print(f"sea median frame final: {med} (n={int(interior.sum())})")
    print(f"RANGE_COKLAT sea_world target="
          f"{RANGE_COKLAT['sea_world']['target']} "
          f"range={RANGE_COKLAT['sea_world']['median_min']}.."
          f"{RANGE_COKLAT['sea_world']['median_max']} -> "
          f"{'DALAM RANGE' if coklat_dalam_range('sea_world', med) else 'DI LUAR RANGE'}")
    assert coklat_dalam_range("sea_world", med)
    bersih = sea_mask & (dist_sea > 25) & (edge_dist > 60) & ~allowed
    dalam = bersih & globe & (ndimage.distance_transform_edt(globe) > 25)
    luar = bersih & ~globe & (ndimage.distance_transform_edt(~globe) > 25)
    print(f"laut dalam bekas oval median {np.median(b[dalam], axis=0)}; "
          f"luar bekas oval median {np.median(b[luar], axis=0)} "
          f"(tanpa border oval, satu nada)")
    print("SELESAI world 1258")


if __name__ == "__main__":
    main(polos="--polos" in sys.argv[1:])
