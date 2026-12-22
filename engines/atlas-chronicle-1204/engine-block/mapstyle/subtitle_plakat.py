#!/usr/bin/env python3
"""Subtitle A terkunci: plakat perkamen di atas timeline scroll.

Vonis Skipper 2026-12-22 21:17 WIB: "a ini bagus" atas contact sheet
subtitle A/B/C. A = band parchment semi-opaque, garis ganda sepia,
teks tinta Alegreya 40 px semula, rata tengah di bawah-tengah.
B klasik krem outline dan C tinta halo tidak dipilih. Timeline
scroll dihapus 21:19, dasar plakat y=1029 (dinaikkan 3 px 22:02). Skipper 21:34 minta
font+box dikecilkan sekitar 30%, 21:35 "Font buat 24", lalu
"24 px": font TERKUNCI 24 px/1080p, box proporsional (acuan cue
2 baris 396x71 px), lalu 21:42 box dilebarkan kanan-kiri dan
21:43 Skipper memilih A total lebar +30% (bukan tiap sisi +30%):
box acuan 515x71 px, font tetap 24, tinggi tetap. Padding dasar
26x9, line gap 5, radius 8, garis
dalam inset 4 radius 6. Integrasi frame final belum selesai.
"""
from PIL import Image, ImageDraw, ImageFilter, ImageFont

MODEL = "A-plakat-perkamen-di-atas-timeline-scroll"
INK = (58, 40, 24)
SEPIA = (116, 84, 50)
CREAM_TOP = (250, 242, 222)
CREAM_BOTTOM = (232, 214, 178)
FONT_PX_1080P = 24
MAKS_BARIS = 2
MAKS_KARAKTER = 42
DASAR_Y_1080P = 1029  # tanpa timeline; dinaikkan 3 px dari 1032 (Skipper 22:02)
LEBAR_BOX_FAKTOR = 1.30  # A total +30%, vonis Skipper 21:43


def draw_subtitle_plakat(frame, lines, font_path, scroll_top=None):
    """Gambar subtitle A pada salinan frame; kembalikan (frame, bbox).

    ``lines`` wajib 1-2 baris, masing-masing <=42 karakter. Lebar dasar
    mengikuti baris terpanjang + padding, lalu total lebar box dikali
    1,30 simetris kanan-kiri (A terkunci); tinggi/font tidak berubah.
    ``scroll_top`` dipertahankan untuk kompatibilitas pemanggil lama:
    bila diisi, dasar plakat = scroll_top - 14px skala; bila kosong
    dasar y=1029/1080p terkunci.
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
    pad_x = 26 * scale * ss
    pad_y = 9 * scale * ss
    line_gap = 5 * scale * ss
    line_h = font.size + line_gap
    box_h = line_h * len(lines) + pad_y * 2 - line_gap
    y1 = (DASAR_Y_1080P * scale if scroll_top is None
          else scroll_top - 14 * scale) * ss
    y0 = y1 - box_h
    box_w = (text_w + pad_x * 2) * LEBAR_BOX_FAKTOR
    x0 = (w * ss - box_w) / 2
    x1 = (w * ss + box_w) / 2
    radius = 8 * scale * ss

    shadow = Image.new("RGBA", ov.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(
        [x0, y0 + 4 * scale * ss, x1, y1 + 4 * scale * ss],
        radius=radius, fill=(60, 40, 20, 100))
    ov.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(4 * scale * ss)))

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
    inset = 4 * scale * ss
    d.rounded_rectangle([x0 + inset, y0 + inset, x1 - inset, y1 - inset],
                        radius=6 * scale * ss, outline=SEPIA + (140,),
                        width=max(1, round(scale * ss)))

    y = y1 - pad_y + 3 * scale * ss - line_h * len(lines)
    for line in lines:
        d.text((w * ss / 2, y), line, font=font, fill=INK + (255,), anchor="ma")
        y += line_h

    ov = ov.resize((w, h), Image.LANCZOS)
    # Ekor bayangan blur tidak melukis di luar bbox+12px (bukti
    # anti-bercak furniture 2026-12-23, sama frame_furniture).
    _m = round(12 * scale)
    _clip = Image.new("L", (w, h), 0)
    ImageDraw.Draw(_clip).rectangle(
        [x0 / ss - _m, y0 / ss - _m, x1 / ss + _m, y1 / ss + _m], fill=255)
    ov.putalpha(Image.composite(
        ov.getchannel("A"), Image.new("L", (w, h), 0), _clip))
    base.alpha_composite(ov)
    bbox = (round(x0 / ss), round(y0 / ss), round(x1 / ss), round(y1 / ss))
    return base.convert(frame.mode if frame.mode in ("RGB", "RGBA") else "RGB"), bbox
