#!/usr/bin/env python3
"""Potong sprite ukiran 4x3 -> 12 PNG transparan 512x512 (luminance->alpha tinta sepia)
+ lembar kontak uji 64/44/24px di krem dan di atas wash merah/biru/hijau."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "sumber",
                   "media-generation-sprite-ukiran-v1-0-84ce0458-a4c1-49c1-898b-5922743f455b.png")
NAMA = ["kastel", "kota", "ibu-kota", "pelabuhan",
        "bintang-pertempuran", "kepungan", "pasukan", "kapal",
        "utusan", "gunung", "pohon", "rawa"]
INK = (43, 30, 18)          # tinta sepia gelap seragam
BG_LUM, INK_LUM = 232.0, 45.0   # luminansi kertas krem / tinta pekat
FIT = 452                   # kotak muat maksimum di kanvas 512

def alpha_dari_luminansi(cell: Image.Image) -> np.ndarray:
    lum = np.asarray(cell.convert("L")).astype(np.float32)
    a = np.clip((BG_LUM - lum) / (BG_LUM - INK_LUM), 0, 1)
    a[a < 0.11] = 0.0                       # bunuh bintik kertas / noise
    a = np.clip((a - 0.11) / 0.89, 0, 1) ** 0.72   # midtone arsir diperkuat utk 44px
    return a

def bersihkan_komponen_kecil(a: np.ndarray, min_px=90) -> np.ndarray:
    """Hapus komponen terhubung kecil (bintik kertas) via flood-fill BFS numpy-free."""
    mask = a > 0.25
    seen = np.zeros_like(mask)
    h, w = mask.shape
    from collections import deque
    for y in range(h):
        row = mask[y]
        for x in np.nonzero(row & ~seen[y])[0]:
            if seen[y, x]:
                continue
            q, comp = deque([(y, x)]), []
            seen[y, x] = True
            while q:
                cy, cx = q.popleft()
                comp.append((cy, cx))
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ny, nx = cy + dy, cx + dx
                    if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        q.append((ny, nx))
            if len(comp) < min_px:
                for cy, cx in comp:
                    a[cy, cx] = 0.0
    return a

def buat_ikon(cell: Image.Image) -> Image.Image:
    a = bersihkan_komponen_kecil(alpha_dari_luminansi(cell))
    ys, xs = np.nonzero(a > 0.05)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    pad = 6
    y0, x0 = max(0, y0 - pad), max(0, x0 - pad)
    y1, x1 = min(a.shape[0], y1 + pad), min(a.shape[1], x1 + pad)
    crop = a[y0:y1, x0:x1]
    rgba = np.zeros((*crop.shape, 4), np.uint8)
    rgba[..., 0], rgba[..., 1], rgba[..., 2] = INK
    rgba[..., 3] = (crop * 255).astype(np.uint8)
    img = Image.fromarray(rgba, "RGBA")
    skala = min(FIT / img.width, FIT / img.height)
    img = img.resize((round(img.width * skala), round(img.height * skala)),
                     Image.LANCZOS)
    kanvas = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    kanvas.alpha_composite(img, ((512 - img.width) // 2, (512 - img.height) // 2))
    # Halo kertas krem di belakang tinta: tanpa ini tinta sepia gelap tenggelam
    # di wash merah anggur/biru/hijau (QC kontak v1). Di latar krem tak terlihat.
    alfa = kanvas.split()[3].filter(ImageFilter.GaussianBlur(7))
    halo_a = np.clip(np.asarray(alfa).astype(np.float32) / 255.0 * 3.2, 0, 1) * 0.90
    halo = np.zeros((512, 512, 4), np.uint8)
    halo[..., 0], halo[..., 1], halo[..., 2] = (240, 227, 196)
    halo[..., 3] = (halo_a * 255).astype(np.uint8)
    hasil = Image.fromarray(halo, "RGBA")
    hasil.alpha_composite(kanvas)
    return hasil

def font(px, bold=False):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSerif%s.ttf" % ("-Bold" if bold else "")
    return ImageFont.truetype(p, px)

def lembar_kontak(ikon):
    krem, merah, biru, hijau = (242, 231, 205), (122, 46, 53), (51, 80, 110), (34, 110, 60)
    kolom = [("besar", krem, 140),
             ("krem 64", krem, 64), ("krem 44", krem, 44), ("krem 24", krem, 24),
             ("merah 64", merah, 64), ("merah 44", merah, 44),
             ("biru 64", biru, 64), ("biru 44", biru, 44), ("hijau 44", hijau, 44)]
    label_w, cell_w, cell_h, head = 330, 150, 150, 90
    W, H = label_w + cell_w * len(kolom), head + cell_h * len(ikon)
    sheet = Image.new("RGB", (W, H), krem)
    d = ImageDraw.Draw(sheet)
    d.text((24, 18), "Ikon peta UKIRAN — uji ukuran di krem & wash pihak", font=font(34, True), fill=(60, 42, 24))
    for j, (judul, _, _) in enumerate(kolom):
        d.text((label_w + j * cell_w + 18, 58), judul, font=font(24, True), fill=(60, 42, 24))
    for i, (nama, img) in enumerate(ikon.items()):
        y = head + i * cell_h
        d.line([(0, y), (W, y)], fill=(205, 190, 160))
        d.text((24, y + 52), nama, font=font(30 if len(nama) <= 14 else 25, True),
               fill=(60, 42, 24))
        for j, (_, bg, px) in enumerate(kolom):
            x = label_w + j * cell_w
            d.rectangle([x + 8, y + 8, x + cell_w - 8, y + cell_h - 8], fill=bg)
            kecil = img.resize((px, px), Image.LANCZOS)
            sheet.paste(kecil, (x + (cell_w - px) // 2, y + (cell_h - px) // 2), kecil)
    sheet.save(os.path.join(BASE, "kontak-ukiran.jpg"), quality=92)
    print("kontak-ukiran.jpg", sheet.size)

def main():
    src = Image.open(SRC).convert("RGB")
    W, H = src.size
    print("sprite", src.size)
    ikon = {}
    for i, nama in enumerate(NAMA):
        r, c = divmod(i, 4)
        cell = src.crop((round(c * W / 4), round(r * H / 3),
                         round((c + 1) * W / 4), round((r + 1) * H / 3)))
        img = buat_ikon(cell)
        img.save(os.path.join(BASE, nama + ".png"))
        ikon[nama] = img
        a = np.asarray(img)[..., 3]
        ys, xs = np.nonzero(a > 10)
        print(f"{nama:22s} bbox {xs.max()-xs.min()+1}x{ys.max()-ys.min()+1} "
              f"alpha>10: {(a>10).mean()*100:.1f}%")
    lembar_kontak(ikon)

if __name__ == "__main__":
    main()
