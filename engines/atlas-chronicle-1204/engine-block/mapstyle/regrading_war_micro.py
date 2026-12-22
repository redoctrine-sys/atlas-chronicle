"""Regrading warna map ep2+ acuan WAR 350 + MICRO 10 (Skipper 2026-12-22 23:19).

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

MODEL = "regrading-acuan-war-micro-tan-sepia"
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
