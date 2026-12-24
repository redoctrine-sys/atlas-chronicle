"""Regrading warna map ep2+ acuan WAR 350 + MICRO (acuan warna 2026-12-22 23:19 saat micro 10 km; zoom micro kini 20 km Skipper 2026-12-23 10:33, acuan warna tidak berubah).

Skipper membalas contact sheet lima level terkunci: "Regrading warna
mapnya. Acuannya adalah war map dan micro map". War/micro adalah
ACUAN dan TIDAK digrade ulang. World/region/tactical yang masih
olive-sage pucat / abu-beige pucat + wash teal-pink dipetakan ke
keluarga warna war/micro: tan-sepia hangat, kanal B turun kuat,
G turun sedang, saturasi + kontras naik lembut. Hue pembeda wash
politik dipertahankan sebagai pembeda di dalam keluarga sepia
(teal Abbasid tetap hijau-dominan, pink Zengid tetap merah-dominan,
olive world tetap terbedakan dari laut krem). Piksel biru-dominan
(sungai, wash teal tactical) dilindungi sebagian supaya sungai dan
teal tetap terbaca; tinta label gelap dan titik merah kota tetap
terbaca karena grade bekerja terutama pada perkamen terang.
Luar plat putih murni tidak berubah.

Median terukur frame final sebelum regrading (eksklusi putih +
teks gelap): world (237,222,187), region (227,215,187),
tactical (228,218,193) vs acuan war (233,203,153),
micro (231,205,158).

Furniture plakat (subtitle, legend, border inset + tab) TIDAK ikut
digarde kasar: grade_frame melindungi panel plakat dan hanya
menggrade map + isi inset parent (inset world di region, inset
region di tactical, inset tactical di war; inset war di micro
sudah acuan). Judul divider sepia-emas ikut menghangat tipis
bersama map di belakangnya supaya tidak ada tambalan pucat.
Hanya dimensi WARNA MAP yang berubah; semua kunci lain (zoom,
inset parent, legend, subtitle, shield polos, river curve, kota
tanpa ring, sea presisi, border sobekan plat buku) tetap.
"""
import numpy as np
from PIL import Image, ImageFilter

MODEL_LAMA = "regrading-acuan-war-micro-tan-sepia"  # diagnostik saja
MODEL = "grading-base-dosis1-region-tactical-target-war-20261223"
ACUAN = ["war", "micro"]               # acuan, TIDAK digrade ulang
LEVEL_DIGRADE = ["world", "region", "tactical"]
# parameter grade terkunci (kalibrasi median frame final 2026-12-22)
GAIN_R = 0.985
GAIN_G = 0.94
GAIN_B = 0.855
GAIN_B_BIRU = 0.93      # gain B untuk piksel biru-dominan penuh (sungai/teal)
BIRU_SKALA = 0.18       # (B-R) sebesar ini = perlindungan biru penuh
SAT_BOOST = 0.18        # saturasi naik, berkurang pada piksel sudah jenuh
KONTRAS = 1.06
KONTRAS_PIVOT = 0.65
PUTIH_LINDUNG = 0.97    # min kanal di atas ini = luar plat, tidak berubah

# geometri furniture 1080p terkunci (frame_furniture/subtitle_plakat)
INSET_RECT = (1560, 80, 1832, 234)          # 272x154 kanan atas
INSET_INNER = (1567, 87, 1825, 227)         # isi map parent di inset
INSET_TAB = (1570, 90, 1682, 122)           # tab label inset (dilindungi)
SUBTITLE_RECT = (688, 948, 1232, 1044)      # plakat 515x71 dasar y1029 + bayangan
LEGEND_RECT = (1552, 246, 1840, 440)        # legend 272 di bawah inset + bayangan


def grade_array(a):
    """Grade array float RGB 0..1 (H,W,3) -> array float tergrade."""
    a = np.asarray(a, dtype=np.float32)
    # kontras lembut
    out = KONTRAS_PIVOT + (a - KONTRAS_PIVOT) * KONTRAS
    # saturasi naik lembut, piksel sudah jenuh (titik merah) dilindungi
    lum = (0.299 * out[:, :, 0] + 0.587 * out[:, :, 1]
           + 0.114 * out[:, :, 2])[:, :, None]
    mx, mn = out.max(2), out.min(2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    gain_sat = (1.0 + SAT_BOOST * (1.0 - np.clip(sat * 1.6, 0, 1)))[:, :, None]
    out = lum + (out - lum) * gain_sat
    # hangat tan-sepia: B turun kuat, G sedang; biru-dominan dilindungi
    biru = np.clip((a[:, :, 2] - a[:, :, 0]) / BIRU_SKALA, 0, 1)
    gain_b = GAIN_B + (GAIN_B_BIRU - GAIN_B) * biru
    out[:, :, 0] *= GAIN_R
    out[:, :, 1] *= GAIN_G
    out[:, :, 2] *= gain_b
    out = np.clip(out, 0, 1)
    # luar plat putih murni tidak berubah
    putih = np.clip((a.min(2) - PUTIH_LINDUNG) / (1.0 - PUTIH_LINDUNG), 0, 1)
    out = out * (1 - putih[:, :, None]) + a * putih[:, :, None]
    return out


def grade_map_image(im, level=None):
    """Grade satu gambar map (tanpa furniture) ke palet war/micro.

    level war/micro = acuan, dikembalikan apa adanya. Level lain
    (world/region/tactical/None) digrade."""
    im = im.convert("RGB")
    if level in ACUAN:
        return im.copy()
    a = np.asarray(im).astype(np.float32) / 255.0
    return Image.fromarray((grade_array(a) * 255).astype(np.uint8), "RGB")


def _mask_frame(size, level):
    """Bobot grade per piksel frame final 1080p (diskalakan bila perlu).

    world/region/tactical: seluruh map digrade, panel plakat
    subtitle+legend dan border/tab inset dilindungi, isi inset
    parent digrade. war: hanya isi inset tactical digrade (map war
    acuan). micro: tidak ada yang digrade (inset war sudah acuan).
    """
    w, h = size
    sx, sy = w / 1920.0, h / 1080.0
    mask = np.zeros((h, w), np.float32)
    if level in LEVEL_DIGRADE:
        mask[:] = 1.0

    def rect(r, val):
        x0, y0, x1, y1 = (round(r[0] * sx), round(r[1] * sy),
                          round(r[2] * sx), round(r[3] * sy))
        mask[max(0, y0):y1, max(0, x0):x1] = val

    if level in LEVEL_DIGRADE:
        rect(SUBTITLE_RECT, 0.0)
        if level in ("region", "tactical"):
            rect(LEGEND_RECT, 0.0)
            rect((INSET_RECT[0] - 8, INSET_RECT[1] - 8,
                  INSET_RECT[2] + 8, INSET_RECT[3] + 10), 0.0)
            rect(INSET_INNER, 1.0)   # isi inset parent ikut digrade
            rect(INSET_TAB, 0.0)
    elif level == "war":
        rect(INSET_INNER, 1.0)       # inset tactical di war digrade
        rect(INSET_TAB, 0.0)
    # micro: mask nol semua (acuan)
    m = Image.fromarray((mask * 255).astype(np.uint8), "L")
    m = m.filter(ImageFilter.GaussianBlur(radius=max(1.0, 3.0 * sx)))
    return np.asarray(m).astype(np.float32)[:, :, None] / 255.0


def grade_frame(im, level):
    """Grade frame final satu level; furniture plakat dilindungi."""
    im = im.convert("RGB")
    if level == "micro":
        return im.copy()
    a = np.asarray(im).astype(np.float32) / 255.0
    w = _mask_frame(im.size, level)
    out = a * (1 - w) + grade_array(a) * w
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8), "RGB")


def median_warna(im):
    """Median RGB eksklusi putih (jumlah>=720) + teks gelap (<=300)."""
    a = np.asarray(im.convert("RGB")).reshape(-1, 3).astype(int)
    a = a[(a.sum(1) < 720) & (a.sum(1) > 300)]
    return tuple(int(round(v)) for v in np.median(a, axis=0))


# --- Resep Opus 2026-12-23 06:15 (Skipper: "Grading kok beda beda..
# Minta opus fix") — MENGGANTIKAN dosis grade_frame lama di atas.
# Diagnosis Opus: (1) builder frame terkini tidak memanggil grade
# sama sekali; (2) resep lama dikalibrasi base lama sehingga world
# makin gelap-oranye dan region/tactical kurang R (+16..19).
# Satu resep bersama tidak cukup: TARGET bersama, DOSIS per level.
# Grade diterapkan SEKALI di layer base (paper+terrain+hillshade),
# SEBELUM sea wash, wash politik H3, sungai, label, shield, titik
# merah, inset, dan furniture plakat — layer-layer itu tidak
# disentuh grade. War/micro acuan, tanpa grade. Inset parent diambil
# dari output final level asal yang sudah tergrade, bukan render
# mentah dan bukan di-grade khusus. grade_frame lama = diagnostik.
MODEL_OPUS = "grading-base-dosis1-region-tactical-target-war-20261223"  # resep Opus + dosis+1; target region/tactical = war (Skipper 2026-12-23 19:48)
TARGET_PERKAMEN = {          # median perkamen terang sat<0,30 B<=R
    "world": (234, 210, 166),      # ~8 poin lebih gelap dari region
    "region": (242, 215, 167),     # = war (Skipper 2026-12-23 19:48)
    "tactical": (242, 215, 167),   # = war (Skipper 2026-12-23 19:48)
    "war": (241, 216, 169),        # acuan terukur, tanpa grade
    "micro": (245, 218, 170),      # acuan terukur, tanpa grade
}
# Vonis Skipper 2026-12-23 07:10 "Dosis + 1": land region/tactical
# dosis +1. Koreksi Skipper 2026-12-23 19:48 "Terpakan": region/
# tactical kurang coklat, target RGB disamakan ke war (242,215,167)
# menggantikan target lama region (241,220,163) / tactical
# (241,221,162); gain G diturunkan + B dinaikkan di layer base
# (bukan patch frame final). World tetap dosis Opus; sea D utuh.
PARAM_BASE = {               # gain, saturasi, kontras, soft-knee
    "world":    {"gain": (1.140, 1.080, 1.100), "sat": 1.00,
                 "kontras": 1.00, "knee": 0.94},
    "region":   {"gain": (1.180, 0.950, 0.835), "sat": 1.18,
                 "kontras": 1.05, "knee": 0.97},   # dosis +1 terkunci
    "tactical": {"gain": (1.170, 0.935, 0.810), "sat": 1.18,
                 "kontras": 1.05, "knee": 0.97},   # dosis +1 terkunci
}
GAIN_BASE = {k: v["gain"] for k, v in PARAM_BASE.items()}
SOFT_KNEE = 0.94             # bawaan world; region/tactical 0,97

# --- Range coklat RGB terkunci (Skipper 2026-12-23 07:10: "simpan
# range coklat rgb code untuk world sea, lalu land tactical,
# region, war, dan micro sebagai aturan"). Diukur dari frame final:
# sea world D, land region/tactical target = war (19:48), land war/micro acuan.
# Median perkamen terang sat<0,45 B<=R crop body (sea world:
# seleksi coklat tan R-G 15-45 G-B 30-65). median_min/max = target
# +-(8,8,10): longgar untuk variasi render, ketat menangkap
# grading beda-beda (coklat1 B meleset 18, grading lama B +39).
RANGE_COKLAT = {'sea_world': {'target': [242, 215, 167], 'p25': [237, 211, 163], 'p75': [246, 218, 170], 'median_min': [234, 207, 157], 'median_max': [250, 223, 177], 'r_g': [27, 25, 28], 'g_b': [48, 47, 49], 'lum': [218, 213, 221]}, 'land_region': {'target': [242, 215, 167], 'p25': [233, 203, 154], 'p75': [247, 223, 176], 'median_min': [234, 207, 157], 'median_max': [250, 223, 177], 'r_g': [26, 23, 30], 'g_b': [48, 46, 51], 'lum': [218, 206, 225]}, 'land_tactical': {'target': [242, 215, 167], 'p25': [233, 203, 154], 'p75': [247, 223, 176], 'median_min': [234, 207, 157], 'median_max': [250, 223, 177], 'r_g': [26, 23, 30], 'g_b': [48, 46, 51], 'lum': [218, 206, 225]}, 'land_war': {'target': [242, 215, 167], 'p25': [233, 203, 154], 'p75': [247, 223, 176], 'median_min': [234, 207, 157], 'median_max': [250, 223, 177], 'r_g': [26, 23, 30], 'g_b': [48, 46, 51], 'lum': [218, 206, 225]}, 'land_micro': {'target': [245, 218, 170], 'p25': [239, 210, 162], 'p75': [250, 224, 176], 'median_min': [237, 210, 160], 'median_max': [253, 226, 180], 'r_g': [27, 24, 30], 'g_b': [48, 46, 50], 'lum': [221, 213, 226]}}


def coklat_dalam_range(bagian, rgb):
    """True bila median RGB deklarasi di dalam range coklat terkunci."""
    r = RANGE_COKLAT.get(bagian)
    if not r or not rgb or len(rgb) != 3:
        return False
    return all(r["median_min"][i] <= rgb[i] <= r["median_max"][i]
               for i in range(3))


def grade_base_array(a, level):
    """Grade array base float RGB 0..255 (H,W,3) per level.

    out = a*gain per kanal dengan soft-knee di atas 0,94 (skala 0..1):
    out = 0,94 + 0,06*tanh((a*g-0,94)/0,06). War/micro dikembalikan
    apa adanya (acuan)."""
    a = np.asarray(a, dtype=np.float32)
    if level in ACUAN or level not in PARAM_BASE:
        return a.copy()
    prm = PARAM_BASE[level]
    x = (a / 255.0) * np.array(prm["gain"], np.float32)
    kn = prm["knee"]
    x = np.where(x > kn, kn + (1 - kn) * np.tanh((x - kn) / (1 - kn)), x)
    x = 0.65 + (x - 0.65) * prm["kontras"]
    lum = (0.299 * x[:, :, 0] + 0.587 * x[:, :, 1]
           + 0.114 * x[:, :, 2])[:, :, None]
    x = lum + (x - lum) * prm["sat"]
    return np.clip(x, 0, 1) * 255.0


def grade_base(im, level):
    """Grade layer base (PIL Image) satu level; war/micro apa adanya."""
    im = im.convert("RGB")
    if level in ACUAN or level not in GAIN_BASE:
        return im.copy()
    a = np.asarray(im).astype(np.float32)
    return Image.fromarray(
        np.clip(grade_base_array(a, level), 0, 255).astype(np.uint8),
        "RGB")


def resep_hash():
    """Hash parameter resep Opus untuk sidecar/gate anti-lupa."""
    import hashlib, json
    payload = json.dumps(
        {"model": MODEL_OPUS, "target": TARGET_PERKAMEN,
         "param": PARAM_BASE},
        sort_keys=True)
    return hashlib.sha256(payload.encode()).hexdigest()[:16]


def tulis_sidecar(png_path, level, inset_sumber=None):
    """Sidecar JSON di samping PNG: bukti builder memasang grade."""
    import hashlib, json, os
    side = {"grade_model": MODEL_OPUS, "level": level,
            "resep_hash": resep_hash(),
            "param": PARAM_BASE.get(level),
            "target_perkamen": TARGET_PERKAMEN.get(level),
            "inset_sumber": inset_sumber}
    if inset_sumber and os.path.exists(inset_sumber):
        side["inset_sumber_hash"] = hashlib.sha256(
            open(inset_sumber, "rb").read()).hexdigest()[:16]
    path = str(png_path) + ".grade.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(side, f, indent=1)
    return path


def median_perkamen(im, crop=(80, 120, 1540, 940)):
    """Median perkamen body map: crop luar inset/legend/subtitle,
    piksel terang (lum>170) saturasi<0,30 dan B<=R (definisi Opus)."""
    a = np.asarray(im.convert("RGB").crop(crop)).reshape(-1, 3)
    a = a.astype(float)
    mx, mn = a.max(1), a.min(1)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    sel = a[(a.mean(1) > 170) & (sat < 0.30) & (a[:, 2] <= a[:, 0])]
    if not len(sel):
        return None, 0
    return tuple(int(round(v)) for v in np.median(sel, axis=0)), len(sel)
