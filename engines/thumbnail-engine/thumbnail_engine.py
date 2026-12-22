#!/usr/bin/env python3
"""Atlas Chronicle thumbnail engine — flow 2 source terkunci.

Kata Skipper 2026-12-22 08:22 WIB: "Oke. Simpan flow ini sebagai engine"
setelah border terkunci ditumpuk di atas map syarat terkunci.

Flow wajib:
  Source 1 = border + font, LAYER ATAS, aset terkunci apa adanya
             (RGBA 1280x720, tengah transparan). Tidak digambar ulang,
             tidak diskala gepeng.
  Source 2 = still/map, LAYER BAWAH, full-bleed memenuhi frame
             1280x720. Edge-nya ditutup border layer atas.
  Compose  = alpha_composite(source2, source1). Tanpa masking kotak,
             tanpa brush/mask di atas gambar jadi.

Contoh terkunci ep1 (reproduksi identik byte-per-byte, JPEG quality 95):
  python3 thumbnail_engine.py --contoh-terkunci --out final.jpg --cek320 cek.jpg

Episode baru: border WAJIB diregenerate mengikuti reference terkunci
(teks tahun/kota + shield power episode itu menempel di PNG border,
engine tidak bisa menggantinya) lalu:
  python3 thumbnail_engine.py --top <border-episode-baru.png> \
    --bottom <still/map-baru> --out final.jpg --cek320 cek.jpg
  Border ep1 terkunci hanya untuk contoh ep1; memakainya dengan
  bottom lain ditolak kecuali --izinkan-border-ep1 eksplisit.
"""
import argparse
import hashlib
import json
import os
import sys

from PIL import Image

W, H = 1280, 720
JPEG_QUALITY = 95  # quality final terkunci ep1; reproduksi identik terverifikasi
HERE = os.path.dirname(os.path.abspath(__file__))
ASET = os.path.join(HERE, "aset-terkunci")
BORDER_TERKUNCI = os.path.join(ASET, "border-thumbnail-terkunci-20261222.png")
MAP_CONTOH_TERKUNCI = os.path.join(
    ASET, "map-thumbnail-syarat-zoom-out-bulat-kecil20-20261222.jpg")
CONFIG_ENGINE = os.path.join(ASET, "config-engine-thumbnail-terkunci-20261222.json")
CONFIG_MAP = os.path.join(ASET, "config-map-thumbnail-terkunci-20261222.json")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_top(path=BORDER_TERKUNCI):
    """Source 1 layer atas: wajib RGBA 1280x720, tengah transparan.

    Ukuran lain ditolak (bukan diskala) agar border tidak pernah gepeng.
    """
    top = Image.open(path)
    if top.size != (W, H):
        raise ValueError(
            f"source 1 border harus tepat {W}x{H}, dapat {top.size}; "
            "jangan diskala gepeng — regenerate mengikuti reference terkunci")
    top = top.convert("RGBA")
    alpha = top.getchannel("A")
    if alpha.getpixel((W // 2, H // 2)) != 0:
        raise ValueError("source 1 border tengahnya tidak transparan (alpha tengah != 0)")
    return top


def cover_full_bleed(img):
    """Source 2 memenuhi frame; crop tengah, tidak diskala gepeng."""
    img = img.convert("RGBA")
    if img.size == (W, H):
        return img
    scale = max(W / img.width, H / img.height)
    img = img.resize((round(img.width * scale), round(img.height * scale)),
                     Image.LANCZOS)
    x = (img.width - W) // 2
    y = (img.height - H) // 2
    return img.crop((x, y, x + W, y + H))


def compose(bottom_path, top_path=BORDER_TERKUNCI):
    """Tumpuk border+font (atas) di atas still/map full-bleed (bawah)."""
    canvas = cover_full_bleed(Image.open(bottom_path))
    canvas.alpha_composite(load_top(top_path))
    return canvas


def save(img, path):
    if path.lower().endswith((".jpg", ".jpeg")):
        img.convert("RGB").save(path, quality=JPEG_QUALITY)
    else:
        img.save(path)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bottom", help="source 2: still/map layer bawah (full-bleed)")
    ap.add_argument("--top", default=BORDER_TERKUNCI,
                    help="source 1: border+font layer atas (default aset terkunci)")
    ap.add_argument("--contoh-terkunci", action="store_true",
                    help="pakai map contoh terkunci ep1 sebagai source 2")
    ap.add_argument("--out", required=True, help="thumbnail final 1280x720 (.jpg/.png)")
    ap.add_argument("--cek320", help="tulis cek 320x180 ke path ini")
    ap.add_argument("--izinkan-border-ep1", action="store_true",
                    help="izinkan border ep1 (teks 1204+shield ep1) dengan bottom lain")
    ap.add_argument("--verifikasi", action="store_true",
                    help="cetak sha256 source dan hasil")
    a = ap.parse_args(argv)

    bottom = MAP_CONTOH_TERKUNCI if a.contoh_terkunci else a.bottom
    if not bottom:
        ap.error("--bottom wajib, atau pakai --contoh-terkunci")
    if (os.path.abspath(a.top) == os.path.abspath(BORDER_TERKUNCI)
            and os.path.abspath(bottom) != os.path.abspath(MAP_CONTOH_TERKUNCI)
            and not a.izinkan_border_ep1):
        ap.error("border terkunci memuat teks 1204 + shield ep1; episode baru "
                 "wajib --top border hasil regenerate divonis Skipper, atau "
                 "--izinkan-border-ep1 bila memang disengaja")

    result = compose(bottom, a.top)
    save(result, a.out)
    if a.cek320:
        save(result.resize((320, 180), Image.LANCZOS), a.cek320)

    print(f"bottom={bottom}")
    print(f"top={a.top}")
    print(f"out={a.out} size={result.size} jpeg_quality={JPEG_QUALITY}")
    if a.verifikasi:
        for label, path in (("bottom", bottom), ("top", a.top), ("out", a.out)):
            print(f"sha256 {label} {sha256(path)}  {path}")
        if a.cek320:
            print(f"sha256 cek320 {sha256(a.cek320)}  {a.cek320}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
