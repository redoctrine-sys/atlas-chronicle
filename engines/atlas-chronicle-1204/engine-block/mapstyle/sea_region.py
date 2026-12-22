"""Warna SEA di REGION = warna SUNGAI di WAR map (Skipper 2026-12-22 23:24).

Skipper membalas contact sheet lima level regrading: "Bagian sea di
region samakan warnanya dengan sungai di war map". Warna target =
median piksel tengah ribbon sungai Tigris di frame war 350 terkunci
regrading (band x765-815 y120-380, saturasi rendah, terang) =
(212, 197, 164) abu-tan pucat. Sea region sebelum perintah ini krem
terang ~ (239, 218, 177) Mediterania / (241, 221, 178) Persian Gulf.

Recolor hanya dimensi warna sea: piksel terang sea di dalam mask
direcolor ke warna target diskalakan rasio luminansi piksel terhadap
median luminansi sea, jadi tekstur/kontur sea tetap. Label sea
(biru), garis pantai + garis kontur gelap, wash pink pesisir, dan
furniture/border/subtitle/legend/inset TIDAK berubah. Inset world
tidak diubah (perintah hanya sea region).

Mask datang dari PEMANGGIL: produksi memakai land mask asli dataset;
frame contoh terkunci memakai polygon pantai kira-kira + kriteria
terang sea (script produksi-1258/loop-micro-war/
buat_sea_region_sungai_war.py) -- polygon contoh itu BUKAN mask
produksi dan tidak boleh diklaim presisi pantai.
"""
import numpy as np
from PIL import Image, ImageFilter

MODEL = "sea-region-warna-sungai-war"
# median ribbon sungai Tigris war350 terkunci regrading (terukur)
WARNA_SUNGAI_WAR = (212, 197, 164)
WARNA_SEA_REGION = WARNA_SUNGAI_WAR
# median sea region sebelum perintah ini (terukur, untuk gate/tes)
WARNA_SEA_REGION_LAMA = (240, 220, 178)


def _smoothstep(a, b, x):
    t = np.clip((x - a) / float(b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def bobot_sea_terang(a):
    """Bobot 0..1 piksel terang sea dari array float RGB 0..255.

    Sea krem terang: luminansi tinggi, R-G kecil (~20; wash pink
    pesisir R-G besar ditolak), G-B sedang, B jauh di bawah G
    (label sea biru B>=G ditolak). Garis pantai/kontur gelap
    luminansinya rendah sehingga bobotnya ~0 dan tidak berubah.
    """
    a = np.asarray(a, dtype=np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    w = _smoothstep(198.0, 216.0, lum)
    w *= 1.0 - _smoothstep(30.0, 40.0, r - g)
    w *= _smoothstep(15.0, 25.0, g - b) * (1.0 - _smoothstep(55.0, 70.0, g - b))
    w *= 1.0 - _smoothstep(-20.0, -8.0, b - g)
    return w, lum


def recolor_sea_region(img, mask, warna_target=WARNA_SEA_REGION):
    """Recolor sea di dalam mask ke warna sungai war.

    img: PIL RGB. mask: PIL mode L atau array (H, W) bool/float
    0..1 -- area sea dari pemanggil (land mask asli di produksi).
    Feather tepi mask ke DALAM saja (blur di-clip ke support mask),
    jadi piksel di luar mask dijamin tidak berubah sama sekali.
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

    w, lum = bobot_sea_terang(a)
    inti = (alpha > 0.5) & (w > 0.5)
    if not inti.any():
        return img.convert("RGB").copy()
    median_lum = float(np.median(lum[inti]))
    target = np.array(warna_target, dtype=np.float32)
    baru = np.clip(target[None, None, :] * (lum[..., None] / median_lum),
                   0.0, 255.0)
    k = (alpha * w)[..., None]
    out = a * (1.0 - k) + baru * k
    return Image.fromarray(np.clip(np.round(out), 0, 255).astype(np.uint8))
