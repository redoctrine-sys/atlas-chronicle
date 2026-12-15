#!/usr/bin/env python3
"""Palet tunggal colouring peta Atlas Chronicle (Skipper 2026-12-14).

Satu sumber untuk SEMUA renderer (dunia/region/taktis/pertempuran/klip):
konstanta dari render_peta_regional_uji90 (= worldwide v4) + grading
wash yang sama persis dengan frame perbandingan terbaru
(buat_champagne_vasal.py). Renderer tidak boleh mendefinisikan warna
wash/grading sendiri; impor dari sini.
"""
import numpy as np
from PIL import Image
import render_peta_regional_uji90 as R

PAPER = R.PAPER              # (238,229,208)
LAND_WASH = R.LAND_WASH      # (168,184,128)
MOUNT_COL = R.MOUNT_COL      # (150,132,96)
BORDER = R.BORDER            # (110,92,72)
COAST = R.COAST
INK = R.INK                  # (52,40,28)
HALO = R.HALO                # (244,236,216)
WATER = R.WATER_COL
OCEAN_LBL = R.OCEAN_LBL
FRANCE_BLUE = R.FRANCE_BLUE        # (34,74,168)
ANGEVIN_WINE = R.ANGEVIN_WINE      # (128,26,46)
NORMANDY_WINE = R.NORMANDY_WINE    # (172,38,56)
BYZ_PURPLE = R.BYZ_PURPLE          # (122,52,132)
VENICE_TERRA = R.VENICE_TERRA      # (190,84,44)
GOLD = (212, 160, 60)
CREAM = (246, 239, 222)
SUB_BG = (38, 30, 22)
RED_PIN = (150, 20, 40)

# Hierarki opacity wash (Skipper): latar redup, zona event bold.
WASH_ALPHA_LATAR = 0.16
WASH_ALPHA_EVENT = 0.38   # 0.16 + 0.22 zona aktif

def paper_grade(arr, seed=1204):
    """Grading kertas worldwide: mottling, serat, sepia 8%, tepi gosong."""
    H, W = arr.shape[:2]
    rng = np.random.default_rng(seed)
    mot = np.zeros((H, W), np.float32)
    for (gw, gh), wt in (((8, 5), .5), ((32, 18), .3), ((128, 72), .2)):
        g = rng.uniform(-1, 1, (gh, gw)).astype(np.float32)
        mot += wt * np.asarray(Image.fromarray(g, "F").resize((W, H), Image.BILINEAR))
    arr = arr * (1 + 0.035 * mot)[..., None]
    fib = np.repeat(rng.normal(0, 1, (H, 1)).astype(np.float32), W, axis=1)
    arr = arr * (1 + 0.010 * fib)[..., None]
    arr = arr + rng.normal(0, 2.6, (H, W, 1)).astype(np.float32)
    lum = arr.mean(axis=2, keepdims=True)
    arr = arr * 0.92 + lum * np.array([1.07, 0.95, 0.76], np.float32) * 0.08
    yy, xx = np.mgrid[0:H, 0:W]
    d_edge = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy))
    ef = 0.14 * np.clip((90 - d_edge) / 90, 0, 1)
    arr = arr * (1 - ef[..., None] * np.array([0.6, 0.8, 1.0], np.float32))
    return np.clip(arr, 0, 255)

def grade_wash(arr, land=None, grade=True):
    """Pelembutan wash cat air ke perkamen — persis frame perbandingan.

    arr: float HxWx3 kanvas bake jenuh (EVENT_DENS). land: bool HxW
    opsional untuk LAND_WASH; tanpa mask diterapkan merata.
    """
    arr = np.asarray(arr, float)
    gray = arr.mean(axis=2, keepdims=True)
    arr = arr * 0.58 + gray * 0.42                    # desaturasi
    arr = arr * 0.70 + np.asarray(PAPER, float) * 0.30  # ke perkamen
    m = 1.0 if land is None else land[..., None].astype(float)
    arr = arr * (1 - 0.16 * m) + np.asarray(LAND_WASH, float) * (0.16 * m)
    return paper_grade(arr) if grade else arr

def wash_cat_air(arr, mask, col, density, seed=1204):
    """Lapisan cat air model dunia v4: densitas ber-bloom/granulasi +
    pooling gelap di tepi mask, translucent di atas lapisan bawah
    (darat hijau wash bertekstur kertas tetap tembus). BUKAN flat fill.
    arr float HxWx3, mask bool, col RGB, density 0..1."""
    arr = np.asarray(arr, float)
    rng = np.random.default_rng(seed)
    H, W = mask.shape
    bloom = np.zeros((H, W), np.float32)
    for (gw, gh), wt in (((6, 4), .45), ((24, 14), .35), ((96, 54), .20)):
        g = rng.uniform(-1, 1, (gh, gw)).astype(np.float32)
        bloom += wt * np.asarray(Image.fromarray(g, "F").resize((W, H), Image.BILINEAR))
    m_img = Image.fromarray((mask * 255).astype(np.uint8))
    soft = np.asarray(m_img.filter(__import__("PIL.ImageFilter", fromlist=["GaussianBlur"]).GaussianBlur(6)), float) / 255
    edge = np.clip((1 - soft) / 0.5, 0, 1) * mask  # pooling dekat tepi dalam
    a = np.clip(mask * density * (1 + 0.22 * bloom) + edge * density * 0.35, 0, 1)
    c = np.asarray(col, float) * (1 - 0.22 * edge[..., None])
    return arr * (1 - a[..., None]) + c * a[..., None]

# Pelembutan grading akhir taktis/pertempuran ke palet wash dunia v4
# (Skipper 2026-12-14: cek colouring region/taktis/perang). Overlay
# sesudah grade_wash() (wash wilayah, blok, panah) tidak ikut
# dilembutkan sehingga saturasi piksel berwarna Seine 0,337 dan
# Gaillard 0,251 vs dunia v4 0,203. Faktor seragam ini membawa
# Gaillard ke rerata 0,166 / berwarna 0,198 (dunia 0,164 / 0,203)
# dan Seine berwarna 0,337 -> 0,258, p90 0,396 -> 0,277; sisa di
# atas dunia adalah zona event bold yang memang disengaja.
LEMBUT_KROMA = 0.68
LEMBUT_KERTAS = 0.06

def lembutkan_ke_wash_v4(img):
    """Skala kroma 0,68 terhadap abu + 6% ke PAPER. img PIL RGB/RGBA
    atau array HxWx3; kembali PIL RGB. Terapkan di akhir render()
    taktis/pertempuran, sesudah semua overlay."""
    arr = np.asarray(img.convert("RGB") if hasattr(img, "convert")
                     else img, float)
    gray = arr.mean(axis=2, keepdims=True)
    arr = gray + (arr - gray) * LEMBUT_KROMA
    arr = arr * (1 - LEMBUT_KERTAS) + np.asarray(PAPER, float) * LEMBUT_KERTAS
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
