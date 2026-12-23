"""Region 2000 A parchment penuh TERKUNCI ep2+ (Skipper 2026-12-22).

21:36 Skipper: "Jika coloring dibuat parchment style juga gimana?";
A parchment penuh tan/sepia vs B parchment olive ditampilkan,
21:38 Skipper memilih "A". A = terrain tan/sepia perkamen, laut
krem hangat, wash politik DOSIS +1 (koreksi Skipper 2026-12-23
11:09 WIB "Dibilang ga pakai hard h3. Pakai dosis +1" — wash
HARD H3 1.00/0.00 TIDAK dipakai, menggantikan vonis H3
2026-12-22 21:40 dan pembersihan gradasi 2026-12-23 09:28):
gradasi tepi 16 px fill tengah 0,15 (style.border_gradasi) di
atas land dosis +1, saturasi wash dilembutkan 0.45/campur
parchment 0.28, hue dipertahankan supaya wilayah terbedakan,
kertas/desert netral
hangat tipis, tekstur terrain dipertahankan + grain halus. Label
tinta, titik kota merah, garis sungai jenuh dilindungi recolor.
Legend region TETAP ada (B ringkas 272, ikon Territory tan);
penghapusan legend hanya world. Tactical coloring tidak diubah
vonis ini. Shield salib Abbasid/Mongol/Mosul adalah data emblem
lama, tetap perlu diganti emblem power benar sebelum produksi.
Acuan: ~/workspace/your_files/region2000-final-dosis1-20261223.png
"""
import numpy as np
from PIL import Image

MODEL = "A-parchment-penuh-wash-dosis1"
TERRAIN_HUE_DEG = 36
TERRAIN_SHIFT = 0.65
TERRAIN_SAT_KEEP = 0.82
WASH_SAT_KEEP = 0.45  # dosis +1, koreksi Skipper 2026-12-23 11:09 (bukan HARD H3)
WASH_PARCH_MIX = 0.28  # dosis +1
LEGEND = "tetap"  # legend region tetap, hanya world tanpa legend


def recolor_region_a(im, size=(1920, 1080)):
    """Recolor map region ke A parchment penuh; kembalikan PIL RGB."""
    im = im.convert("RGB")
    if size:
        im = im.resize(size, Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255.0
    mx, mn = a.max(2), a.min(2)
    diff = mx - mn
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    hue = np.zeros_like(mx)
    m = diff > 1e-6
    idx = m & (mx == r)
    hue[idx] = (60 * ((g - b)[idx] / diff[idx]) + 360) % 360
    idx = m & (mx == g)
    hue[idx] = 60 * ((b - r)[idx] / diff[idx]) + 120
    idx = m & (mx == b)
    hue[idx] = 60 * ((r - g)[idx] / diff[idx]) + 240
    sat = np.where(mx > 0, diff / np.maximum(mx, 1e-6), 0)
    val = mx

    light = val > 0.55
    sea = light & (hue > 165) & (hue < 235) & (sat <= 0.10)
    wash = (light & (sat > 0.035) & (sat <= 0.45) &
            (((hue >= 325) | (hue <= 18)) |
             ((hue >= 115) & (hue <= 200)) |
             ((hue >= 245) & (hue < 325))))
    wash &= ~sea
    terrain = light & (hue >= 20) & (hue <= 90) & (sat > 0.03) & (sat <= 0.40)
    neutral = (val > 0.72) & (sat <= 0.035)

    hue2, sat2, val2 = hue.copy(), sat.copy(), val.copy()
    hue2[terrain] = hue[terrain] + (TERRAIN_HUE_DEG - hue[terrain]) * TERRAIN_SHIFT
    sat2[terrain] = sat[terrain] * TERRAIN_SAT_KEEP + 0.015
    sat2[wash] = sat[wash] * WASH_SAT_KEEP
    val2[wash] = np.clip(val[wash] + (1 - val[wash]) * 0.10, 0, 1)
    hue2[sea] = 42
    sat2[sea] = 0.07
    hue2[neutral] = 42
    sat2[neutral] = 0.055

    h = (hue2 % 360) / 60.0
    c = val2 * sat2
    x = c * (1 - np.abs(h % 2 - 1))
    z = np.zeros_like(c)
    conds = [(h < 1), (h < 2), (h < 3), (h < 4), (h < 5), (h >= 5)]
    rp = np.select(conds, [c, x, z, z, x, c])
    gp = np.select(conds, [x, c, c, x, z, z])
    bp = np.select(conds, [z, z, x, c, c, x])
    m0 = val2 - c
    out = np.stack([rp + m0, gp + m0, bp + m0], 2)

    parch = np.array([0.93, 0.85, 0.68], np.float32)
    out[wash] = out[wash] * (1 - WASH_PARCH_MIX) + parch * WASH_PARCH_MIX
    out *= np.array([1.015, 0.995, 0.94], np.float32)
    rng = np.random.default_rng(1258)
    grain = rng.normal(0, 0.008, out.shape[:2])[:, :, None]
    out = np.clip(out + grain, 0, 1)
    return Image.fromarray((out * 255).astype(np.uint8), "RGB")
