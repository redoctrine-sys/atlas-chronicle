"""Konstanta sea wash ep2+ — masking selection land mask base map.

Koreksi Skipper 2026-12-22 23:52-23:56: cara lama salah karena
fill warna laut dipaksa di atas frame contoh jadi memakai polygon
pantai kira-kira + heuristik warna piksel terang. Itu BUKAN jalur
produksi dan fungsi recolor-nya dihapus.

Jalur benar (konsul Sonnet 2026-12-22): sea wash adalah layer di
`mapstyle/kit.py:render_base()` dengan masking selection persis
`~land` dari land mask asli base map (DEM + carve selat yang sama
yang memisahkan darat/laut), digambar sebelum garis pantai,
paper_texture, label, dan furniture. Builder base world ep2+
memakai `kit.sea_wash_layer()` dengan raster land mask asli
(Natural Earth/DEM) sebelum label digambar.

Target visual tidak berubah: pigmen (172,199,217), opacity
rata-rata 0,75, variasi frekuensi rendah, pooling dekat pantai,
tekstur parchment tembus, hasil kebiruan lembut B>R. Level
world+region+tactical; war/micro acuan dan ep1 tidak berubah.
"""
SEA_WASH_EP2 = dict(
    model='sea-wash-masking-selection-land-mask-base',
    pigmen=(172, 199, 217), paper=(246, 224, 182),
    opacity=0.75, variasi=0.10, variasi_px=90.0,
    pooling=0.10, pooling_px=36.0, floor=0.55, ceil=0.92)

MODEL = SEA_WASH_EP2['model']
MODEL_LAMA_FILL_PAKSA = 'sea-kebiruan-lembut-wash-opacity-region-tactical'
OPACITY_WASH_SEA = SEA_WASH_EP2['opacity']
WARNA_SEA_KEBIRUAN = SEA_WASH_EP2['pigmen']
WARNA_SEA_REGION = WARNA_SEA_KEBIRUAN
WARNA_SEA_TACTICAL = WARNA_SEA_KEBIRUAN
LEVEL_SEA_KEBIRUAN = ['world', 'region', 'tactical']
INSET_IKUT_KEBIRUAN = True  # inset = render parent asli, ikut base-nya

__all__ = ['MODEL', 'MODEL_LAMA_FILL_PAKSA', 'OPACITY_WASH_SEA',
           'WARNA_SEA_KEBIRUAN', 'WARNA_SEA_REGION',
           'WARNA_SEA_TACTICAL', 'LEVEL_SEA_KEBIRUAN',
           'INSET_IKUT_KEBIRUAN', 'SEA_WASH_EP2',
           'sea_wash_cfg', 'sea_wash_layer']


def sea_wash_cfg(cfg):
    """style.sea_region_terkunci -> dict sea wash atau None (ep1/lama)."""
    if not cfg:
        return None
    if cfg is True:
        return dict(SEA_WASH_EP2)
    if isinstance(cfg, dict):
        if cfg.get('on') is False:
            return None
        out = dict(SEA_WASH_EP2)
        if cfg.get('warna_sea_region'):
            out['pigmen'] = tuple(cfg['warna_sea_region'])
        if cfg.get('opacity_wash') is not None:
            out['opacity'] = float(cfg['opacity_wash'])
        return out
    return None


def sea_wash_layer(land, cfg=None, scale=1.0):
    """Layer sea wash dari masking selection land mask asli.

    Selection persis ~land. Alpha hanya hidup di selection itu;
    darat tidak pernah disentuh. Pooling dari jarak ke pantai asli,
    variasi pigmen frekuensi rendah deterministik.
    Mengembalikan (sea_img float RGB, alpha, sea_mask).
    """
    import numpy as np
    from PIL import Image, ImageFilter
    from scipy import ndimage as _ndi
    cfg = dict(SEA_WASH_EP2, **(cfg or {}))
    land = np.asarray(land, bool)
    sea_mask = ~land
    paper = np.array(cfg['paper'], np.float32)
    pigmen = np.array(cfg['pigmen'], np.float32)
    dist = _ndi.distance_transform_edt(sea_mask) / float(scale)
    pooling = float(cfg['pooling']) * np.exp(-dist / float(cfg['pooling_px']))
    rng = np.random.default_rng(1258)
    kasar = rng.random((max(2, land.shape[0] // 90),
                        max(2, land.shape[1] // 90)), dtype=np.float32)
    variasi = np.asarray(
        Image.fromarray((kasar * 255).astype(np.uint8)).resize(
            (land.shape[1], land.shape[0]), Image.BICUBIC).filter(
            ImageFilter.GaussianBlur(24 * float(scale))),
        dtype=np.float32) / 255.0
    variasi = (variasi - 0.5) * 2.0
    if sea_mask.any():  # rata-rata opacity laut terbuka tetap cfg opacity
        variasi = variasi - float(variasi[sea_mask].mean())
    alpha = np.clip(float(cfg['opacity'])
                    + float(cfg['variasi']) * variasi + pooling,
                    float(cfg['floor']), float(cfg['ceil'])).astype(np.float32)
    alpha = np.where(sea_mask, alpha, 0.0).astype(np.float32)
    sea_img = (paper[None, None, :] * (1 - alpha[..., None])
               + pigmen[None, None, :] * alpha[..., None])
    return sea_img.astype(np.float32), alpha, sea_mask
