"""Warna SEA KEBIRUAN LEMBUT WASH (opacity dikurangi, bukan solid)
di WORLD + REGION + TACTICAL (Skipper 2026-12-22 23:50 "Iya lembut
tapi opacitynya kurangin dikit dan dibuat wash fill bukan solid
fill" -- fill penuh solid 23:40 diganti wash cat air: opacity
rata-rata 0,75, tekstur parchment di bawahnya tembus, pigmen
tidak rata sempurna (variasi frekuensi rendah deterministik) dan
mengumpul sedikit lebih pekat di dekat garis pantai, seperti wash
di atas kertas. Pigmen wash (172,199,217): lebih biru dari target solid lama
(188,206,209) supaya sesudah opacity 0,75 di atas parchment krem
hasil median tetap kebiruan lembut ~(191,205,208) B>R jelas,
bukan kehijauan; yang berubah opacity + karakter wash-nya.
Sebelumnya: FILL PENUH solid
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

MODEL = "sea-kebiruan-lembut-wash-opacity-region-tactical"
MODEL_LAMA_SOLID = "sea-kebiruan-lembut-penuh-region-tactical"  # ditolak gate sejak 23:50
OPACITY_WASH_SEA = 0.75  # rata-rata; variasi wash +-0,10 (Skipper 23:50 kurangin dikit)
VARIASI_WASH_SEA = 0.10
# target kebiruan pucat sekeluarga parchment (Skipper 23:29-23:30)
WARNA_SEA_KEBIRUAN = (172, 199, 217)  # pigmen wash 23:50; hasil opacity 0,75 di atas krem ~(191,205,208)
WARNA_SEA_SOLID_LAMA = (188, 206, 209)  # target solid 23:40, digantikan wash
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
    # WASH FILL, BUKAN SOLID (Skipper 23:50 "opacitynya kurangin
    # dikit dan dibuat wash fill bukan solid fill"): cakupan tetap
    # penuh di dalam mask (23:40 "tidak penuh" tidak kambuh -- semua
    # piksel terang sea kena wash), tapi opacity rata-rata 0,75
    # sehingga tekstur parchment di bawahnya tembus. Karakter wash:
    # (1) opacity bervariasi frekuensi rendah deterministik
    #     (seed tetap, blur besar) +-0,10 -- pigmen tidak rata
    #     seperti cat air di kertas, bukan bidang digital datar;
    # (2) pigmen mengumpul sedikit lebih pekat dekat garis pantai
    #     (tepi mask), menipis ke tengah laut;
    # (3) rasio luminansi tekstur hanya dikompresi ringan
    #     0,55+0,45x (sebelumnya 0,82+0,18x solid rata).
    # Tinta gelap label sea + garis pantai/kontur tetap dipertahankan.
    rng = np.random.default_rng(1258)
    kasar = rng.random((max(2, a.shape[0] // 90), max(2, a.shape[1] // 90)),
                       dtype=np.float32)
    variasi = np.asarray(
        Image.fromarray((kasar * 255).astype(np.uint8)).resize(
            (a.shape[1], a.shape[0]), Image.BICUBIC).filter(
            ImageFilter.GaussianBlur(24)), dtype=np.float32) / 255.0
    variasi = (variasi - 0.5) * 2.0  # -1..1
    # kedekatan tepi mask: blur support besar; dekat pantai nilai
    # menengah, tengah laut ~1 -> pooling = 1 - kedalaman
    dalam = np.asarray(
        Image.fromarray((support * 255).astype(np.uint8)).filter(
            ImageFilter.GaussianBlur(18)), dtype=np.float32) / 255.0
    pooling = np.clip(1.0 - dalam, 0.0, 1.0) * support
    opacity = np.clip(OPACITY_WASH_SEA + VARIASI_WASH_SEA * variasi
                      + 0.10 * pooling, 0.55, 0.92)
    rasio = 0.55 + 0.45 * (lum / median_lum)
    baru = np.clip(target[None, None, :] * rasio[..., None], 0.0, 255.0)
    isi = _smoothstep(128.0, 168.0, lum)
    k = (alpha * isi * opacity)[..., None]
    out = a * (1.0 - k) + baru * k
    return Image.fromarray(np.clip(np.round(out), 0, 255).astype(np.uint8))


# nama sesuai perintah terbaru; fungsi sama, target kebiruan
recolor_sea_kebiruan = recolor_sea_region
