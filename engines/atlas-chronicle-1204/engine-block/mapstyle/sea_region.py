"""Warna SEA KEBIRUAN LEMBUT + FILL PENUH di REGION + TACTICAL
(Skipper 2026-12-22 23:40 "sea colour fillnya lembutkan dikit dan
cek kok tidak penuh juga?" -- target dilembutkan (172,196,201) ->
(188,206,209) dan fill di dalam mask dibuat penuh: lubang
krem/putih tekstur ikut terisi, hanya tinta gelap label sea +
garis pantai/kontur dipertahankan, tekstur dikompresi supaya rata.
Sebelumnya Skipper 2026-12-22 23:26
"Di tactical juga. Kunci." + 23:29-23:30 "Sea kebiruan.").

Menggantikan perintah 23:24 (sea region = warna sungai war
(212,197,164) abu-tan): sea kini kebiruan pucat sekeluarga
parchment, target (172,196,201) pale blue-grey (B>R jelas,
label sea biru seperti PERSIAN GULF tetap terbaca di atasnya).
Berlaku region DAN tactical; inset parent di dalam frame ikut
kebiruan bila sea-nya tampak (inset adalah peta parent asli:
inset world di region, inset region di tactical). Frame contoh
tactical Baghdad daratan semua di map utama (sea tidak tampak),
sea-nya hanya di inset region — itu yang direcolor, dicatat
jujur, bukan diklaim ada sea di map utama tactical contoh ini.
World/war/micro frame tidak diubah perintah ini.

Recolor hanya dimensi warna sea: piksel terang sea di dalam mask
direcolor ke warna target diskalakan rasio luminansi piksel
terhadap median luminansi sea, jadi tekstur/kontur sea tetap.
Label sea (biru), garis pantai + garis kontur gelap, wash pink
pesisir, dan furniture/border/subtitle/legend TIDAK berubah.

Mask datang dari PEMANGGIL: produksi memakai land mask asli
dataset; frame contoh terkunci memakai polygon pantai kira-kira
+ kriteria terang sea (script produksi-1258/loop-micro-war/
buat_judul_skala90_sea_kebiruan.py) -- polygon contoh itu BUKAN
mask produksi dan tidak boleh diklaim presisi pantai.
"""
import numpy as np
from PIL import Image, ImageFilter

MODEL = "sea-kebiruan-lembut-penuh-region-tactical"
# target kebiruan pucat sekeluarga parchment (Skipper 23:29-23:30)
WARNA_SEA_KEBIRUAN = (188, 206, 209)  # dilembutkan dikit 23:40 dari (172,196,201)
WARNA_SEA_KEBIRUAN_LAMA = (172, 196, 201)
WARNA_SEA_REGION = WARNA_SEA_KEBIRUAN
WARNA_SEA_TACTICAL = WARNA_SEA_KEBIRUAN
LEVEL_SEA_KEBIRUAN = ["world", "region", "tactical"]  # world ikut 23:43
INSET_IKUT_KEBIRUAN = True  # inset parent asli ikut bila sea tampak
# riwayat: warna sungai war 23:24 (digantikan kebiruan) + krem lama
WARNA_SUNGAI_WAR = (212, 197, 164)
WARNA_SEA_REGION_SEBELUMNYA = WARNA_SUNGAI_WAR
WARNA_SEA_REGION_LAMA = (240, 220, 178)


def _smoothstep(a, b, x):
    t = np.clip((x - a) / float(b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def bobot_sea_terang(a, mode="region"):
    """Bobot 0..1 piksel terang sea dari array float RGB 0..255.

    Sea krem terang: luminansi tinggi, R-G kecil (~20; wash pink
    pesisir R-G besar ditolak), G-B sedang, B jauh di bawah G
    (label sea biru B>=G ditolak). Garis pantai/kontur gelap
    luminansinya rendah sehingga bobotnya ~0 dan tidak berubah.
    mode="inset": sea di inset parent lebih pucat/putih (G-B
    kecil ~5-20, luminansi tinggi) sehingga ambang dilonggarkan;
    mask pemanggil tetap membatasi area (tab inset dikeluarkan
    pemanggil), label biru B>=G tetap ditolak.
    """
    a = np.asarray(a, dtype=np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    if mode == "inset":
        w = _smoothstep(190.0, 205.0, lum)
        w *= 1.0 - _smoothstep(32.0, 42.0, r - g)
        w *= _smoothstep(4.0, 12.0, g - b) * (1.0 - _smoothstep(60.0, 75.0, g - b))
        w *= 1.0 - _smoothstep(-20.0, -8.0, b - g)
        return w, lum
    w = _smoothstep(198.0, 216.0, lum)
    w *= 1.0 - _smoothstep(30.0, 40.0, r - g)
    w *= _smoothstep(15.0, 25.0, g - b) * (1.0 - _smoothstep(55.0, 70.0, g - b))
    w *= 1.0 - _smoothstep(-20.0, -8.0, b - g)
    return w, lum


def recolor_sea_region(img, mask, warna_target=WARNA_SEA_REGION,
                       bobot_mode="region"):
    """Recolor sea di dalam mask ke kebiruan pale blue-grey.

    img: PIL RGB. mask: PIL mode L atau array (H, W) bool/float
    0..1 -- area sea dari pemanggil (land mask asli di produksi).
    Feather tepi mask ke DALAM saja (blur di-clip ke support mask),
    jadi piksel di luar mask dijamin tidak berubah sama sekali.
    bobot_mode="inset" untuk sea pucat di inset parent.
    """
    a = np.asarray(img.convert("RGB"), dtype=np.float32)
    if isinstance(mask, Image.Image):
        m = np.asarray(mask.convert("L"), dtype=np.float32) / 255.0
    else:
        m = np.asarray(mask, dtype=np.float32)
        if m.max() > 1.0:
            m = m / 255.0
    support = (m > 0).astype(np.float32)
    blur = np.asarray(
        Image.fromarray((support * 255).astype(np.uint8)).filter(
            ImageFilter.GaussianBlur(2.5)), dtype=np.float32) / 255.0
    alpha = np.minimum(blur, support) * np.clip(m, 0.0, 1.0)

    w, lum = bobot_sea_terang(a, mode=bobot_mode)
    inti = (alpha > 0.5) & (w > 0.5)
    if not inti.any():
        return img.convert("RGB").copy()
    median_lum = float(np.median(lum[inti]))
    target = np.array(warna_target, dtype=np.float32)
    # FILL PENUH (Skipper 23:40 "cek kok tidak penuh"): di dalam mask
    # sea semua piksel terang diisi, bukan hanya yang lolos kriteria
    # krem -- lubang krem/putih tekstur ikut terisi. Yang dipertahankan
    # hanya tinta gelap: label sea biru + garis pantai/kontur
    # (luminansi rendah). Tekstur dilembutkan: rasio luminansi
    # dikompresi 0,82+0,18x supaya fill rata, tidak belang.
    rasio = 0.82 + 0.18 * (lum / median_lum)
    baru = np.clip(target[None, None, :] * rasio[..., None], 0.0, 255.0)
    isi = _smoothstep(128.0, 168.0, lum)
    k = (alpha * isi)[..., None]
    out = a * (1.0 - k) + baru * k
    return Image.fromarray(np.clip(np.round(out), 0, 255).astype(np.uint8))


# nama sesuai perintah terbaru; fungsi sama, target kebiruan
recolor_sea_kebiruan = recolor_sea_region
