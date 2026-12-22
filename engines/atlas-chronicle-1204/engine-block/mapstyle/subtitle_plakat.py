#!/usr/bin/env python3
"""Subtitle A terkunci: plakat perkamen di atas timeline scroll.

Vonis Skipper 2026-12-22 21:17 WIB: "a ini bagus" atas contact sheet
subtitle A/B/C. A = band parchment semi-opaque, garis ganda sepia,
teks tinta Alegreya 40 px pada 1920x1080, rata tengah di bawah-tengah,
tepi bawah plakat 14 px di atas timeline scroll (y=934 bila scroll
mulai y=948). B klasik krem outline dan C tinta halo tidak dipilih.

Border sobekan plat buku dan timeline scroll pada frame acuan TIDAK
dikunci oleh vonis subtitle ini; helper ini hanya menggambar plakat
subtitle. Integrasi ke frame final menunggu vonis border/timeline.
"""
from PIL import Image, ImageDraw, ImageFilter, ImageFont

MODEL = "A-plakat-perkamen-di-atas-timeline-scroll"
INK = (58, 40, 24)
SEPIA = (116, 84, 50)
CREAM_TOP = (250, 242, 222)
CREAM_BOTTOM = (232, 214, 178)
FONT_PX_1080P = 40
MAKS_BARIS = 2
MAKS_KARAKTER = 42
JARAK_KE_SCROLL_PX_1080P = 14
SCROLL_TOP_PX_1080P = 948


def draw_subtitle_plakat(frame, lines, font_path, scroll_top=None):
    """Gambar subtitle A pada salinan frame; kembalikan (frame, bbox).

    ``lines`` wajib 1-2 baris, masing-masing <=42 karakter. Lebar plakat
    mengikuti baris terpanjang + padding, persis frame A yang divonis;
    lebar tetap belum divonis Skipper. ``scroll_top`` dalam piksel frame
    tujuan; bila kosong dipakai proporsi acuan 948/1080 tinggi frame.
    """
    lines = [str(x) for x in lines]
    if not 1 <= len(lines) <= MAKS_BARIS:
        raise ValueError("subtitle A wajib 1-2 baris")
    if any(not x.strip() or len(x) > MAKS_KARAKTER for x in lines):
        raise ValueError("baris subtitle A kosong atau >42 karakter")

    base = frame.convert("RGBA")
    w, h = base.size
    scale = h / 1080.0
    ss = 2  # supersample seperti frame acuan, lalu turunkan halus
    ov = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    font = ImageFont.truetype(font_path, max(1, round(FONT_PX_1080P * scale * ss)))
    text_w = max(d.textlength(x, font=font) for x in lines)
    pad_x = 44 * scale * ss
    pad_y = 16 * scale * ss
    line_gap = 8 * scale * ss
    line_h = font.size + line_gap
    box_h = line_h * len(lines) + pad_y * 2 - line_gap
    if scroll_top is None:
        scroll_top = SCROLL_TOP_PX_1080P * scale
    y1 = (scroll_top - JARAK_KE_SCROLL_PX_1080P * scale) * ss
    y0 = y1 - box_h
    x0 = (w * ss - text_w) / 2 - pad_x
    x1 = (w * ss + text_w) / 2 + pad_x
    radius = 12 * scale * ss

    shadow = Image.new("RGBA", ov.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(
        [x0, y0 + 5 * scale * ss, x1, y1 + 5 * scale * ss],
        radius=radius, fill=(60, 40, 20, 100))
    ov.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(5 * scale * ss)))

    d = ImageDraw.Draw(ov)
    # Gradasi parchment vertikal, dipotong mengikuti sudut membulat.
    grad = Image.new("RGBA", ov.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for yy in range(int(y0), int(y1) + 1):
        t = (yy - y0) / max(1.0, y1 - y0)
        c = tuple(round(CREAM_TOP[i] + (CREAM_BOTTOM[i] - CREAM_TOP[i]) * t)
                  for i in range(3))
        gd.line([(x0, yy), (x1, yy)], fill=c + (238,))
    mask = Image.new("L", ov.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=255)
    ov.paste(grad, (0, 0), mask)

    d = ImageDraw.Draw(ov)
    d.rounded_rectangle([x0, y0, x1, y1], radius=radius,
                        outline=SEPIA + (255,), width=max(1, round(2 * scale * ss)))
    inset = 6 * scale * ss
    d.rounded_rectangle([x0 + inset, y0 + inset, x1 - inset, y1 - inset],
                        radius=8 * scale * ss, outline=SEPIA + (140,),
                        width=max(1, round(scale * ss)))

    y = y1 - pad_y + 4 * scale * ss - line_h * len(lines)
    for line in lines:
        d.text((w * ss / 2, y), line, font=font, fill=INK + (255,), anchor="ma")
        y += line_h

    ov = ov.resize((w, h), Image.LANCZOS)
    base.alpha_composite(ov)
    bbox = (round(x0 / ss), round(y0 / ss), round(x1 / ss), round(y1 / ss))
    return base.convert(frame.mode if frame.mode in ("RGB", "RGBA") else "RGB"), bbox
