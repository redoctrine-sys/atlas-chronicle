"""World B parchment olive TERKUNCI ep2+ (Skipper 2026-12-22).

21:30 Skipper tanya world map parchment style; A parchment penuh
tan/sepia vs B parchment olive ditampilkan, 21:33 "B. Tapi tanpa
legend", 21:34 "Oke". B = daratan olive-sage perkamen, laut krem
hangat, wash politik watercolor muted (hue dipertahankan supaya
negara terbedakan), tekstur kertas dipertahankan. World TANPA
legend (slot kanan atas kosong); legend region/tactical/war/micro
tetap B ringkas kontekstual. Region/tactical coloring tidak diubah
vonis ini. Label/wash acuan masih ep1 1204-an; produksi ep2 label/
wash digambar ulang dari data 1258, coloring B ini yang dipakai.
"""
import numpy as np
from PIL import Image

MODEL = "B-parchment-olive-tanpa-legend"
LAND_HUE_DEG = 58
LAND_SAT_KEEP = 0.62
WASH_SAT_KEEP = 0.60
WASH_PARCH_MIX = 0.18
LEGEND = None  # world tanpa legend


def recolor_world_b(im, size=(1920, 1080)):
    """Recolor peta dunia ke B parchment olive; kembalikan PIL RGB."""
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

    green = (hue > 55) & (hue < 175)
    land = green & (sat > 0.06) & (sat <= 0.42) & (val > 0.35)
    wash = (sat > 0.42) & (val > 0.25)
    sea = (sat <= 0.16) & (val > 0.72)

    hue2, sat2, val2 = hue.copy(), sat.copy(), val.copy()
    hue2[land] = LAND_HUE_DEG + (hue[land] - 105) * 0.12
    sat2[land] = sat[land] * LAND_SAT_KEEP + 0.10
    val2[land] = np.clip(val[land] * 1.03 + 0.02, 0, 1)
    sat2[wash] = sat[wash] * WASH_SAT_KEEP
    val2[wash] = np.clip(val[wash] + (1 - val[wash]) * 0.18, 0, 1)
    hue2[sea] = 42
    sat2[sea] = sat[sea] * 0.7 + 0.05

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
