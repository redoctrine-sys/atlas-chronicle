#!/usr/bin/env python3
"""micro_dot — blok titik wash war/micro ep2+ (renderer produksi).

Dipindah dari skrip sampel produksi-1258/loop-micro-war/
buat_bulat_kecil_warna_wash.py (wash_dot_block) + badge dari
buat_blok_pasukan_wash.py, supaya block_engine tidak meng-import
skrip sampel. Kunci Skipper yang dijaga di sini:

- 2026-12-22 13:45 unit micro: blok titik kecil tertata kotak
  memanjang atas-bawah, tegak lurus kamera (tidak miring ikut
  formasi), kerapatan sama semua jenis unit, satu logo unit
  OUTLINE di pojok kanan atas (infanteri tanpa logo), leader =
  shield emblem power SOLID di posisi logo unit menggantikan
  logo, satu leader per pihak, TANPA banner di micro.
- 2026-12-22 20:22 blok bukan massa wash: bulat-bulat kecil
  tetap, warnanya wash (tembus cahaya, nada bervariasi antar
  bulat, tepi pooling lebih gelap, bentuk sedikit tidak teratur).
- 2026-12-22 13:50 panah gradasi A: ekor transparan -> kepala
  pekat, 5 tipe (serang|flank|mundur|rout|tembakan), rout
  gradasi terbalik. Implementasi panah memakai ulang
  war_anim._draw_arrow_gradasi (resep yang sama, satu sumber).
- 2026-12-23 10:33 micro TERKUNCI 20 km (menggantikan 10 km
  2026-12-22); 10:34 blok titik pasukan micro dikecilkan 30%
  (SKALA_BLOK_MICRO 0,70: 54x132 -> 37,8x92,4 px/1920, grid
  5x13 + kerapatan titik sama, radius titik ikut bw). Logo unit/
  leader shield diskala 0,85 (bukan 0,70) supaya outline cav/arch
  tetap terbaca di 1080p; war tidak berubah.
- Arah pasukan Baghdad 1258 (tugas lane A, koreksi frame lama
  yang menaruh serangan utama dari barat): Hulagu utama dari
  TIMUR, Baiju dari BARAT, Kitbuqa dari SELATAN. Posisi persis
  tetap data lane C/F [BELUM VERIFIED schematic]; modul ini
  hanya menjaga arah relatif terhadap site, tidak mengarang
  koordinat. Blok/panah bernama ketiganya yang arahnya
  bertentangan = ValueError, bukan digambar salah diam-diam.

Semua koordinat di modul ini px kanvas pemanggil; konversi
lon/lat -> px urusan block_engine (view proj).
"""
import colorsys
import math
import random

from PIL import Image, ImageDraw, ImageFilter

SS = 3  # supersample tepi lembut (sama skrip sampel)
SKALA_BLOK_MICRO = 0.70   # Skipper 2026-12-23 10:34 kecilkan 30%
SKALA_LOGO_MICRO = 0.85   # logo tidak ikut 0,70 penuh: terbaca
CREAM = (246, 239, 222)
INK = (62, 44, 28)
EMAS = (212, 175, 55)
# Warna titik pasukan kanonik war/micro. Biru lama (72,102,140)
# masih terbaca titik hitam/abu di ukuran war pada layar kecil
# (Skipper 2026-12-24 07:07 "Di map war. Kok masih ada titik titik
# pasukan berwarna hitam?"): saturasi intinya sesudah wash di atas
# parchment hanya ~28, kalah dari merah Mongol ~110. Biru baru
# (45,105,185) saturasi inti ~79, tetap biru wash, bukan neon.
MERAH_MONGOL = (168, 52, 42)
BIRU_ABBASID = (45, 105, 185)


def warna_titik_terbaca(color):
    """Jaga titik pasukan tidak pernah hitam/nyaris hitam.

    Hue pihak dipertahankan; saturasi diangkat ke >=0,55 dan value
    ke >=175 supaya titik kecil (war r~2,8 px) tetap terbaca warna
    pihaknya sesudah wash, blur, kompresi, dan downscale layar.
    Warna akromatik gelap (hitam/abu nyaris hitam) DITOLAK: tidak
    ada hue pihak yang bisa diselamatkan, mengarang warna = salah.
    """
    r, g, b = (max(0, min(255, int(v))) for v in tuple(color)[:3])
    if max(r, g, b) - min(r, g, b) < 40 and (r + g + b) / 3 < 110:
        raise ValueError(
            "warna titik pasukan nyaris hitam %r ditolak: titik "
            "war/micro wajib terbaca warna pihaknya, bukan hitam "
            "(Skipper 2026-12-24 07:07)" % ((r, g, b),))
    h, sv, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    sv = max(sv, 0.55)
    v = max(v, 175 / 255)
    return tuple(round(c * 255) for c in colorsys.hsv_to_rgb(h, sv, v))

# arah relatif wajib terhadap site (lon, lat): +1 timur/utara, -1 barat/selatan
ARAH_PASUKAN = {
    "hulagu": ("lon", +1, "Hulagu utama dari timur"),
    "baiju": ("lon", -1, "Baiju dari barat"),
    "kitbuqa": ("lat", -1, "Kitbuqa dari selatan"),
}


def shade(color, f, add=0):
    return tuple(max(0, min(255, int(v * f + add))) for v in color)


def wash_dot(layer, x, y, r, color, rng):
    """Satu bulat cat air: halo bleed, isi tembus cahaya bernada,
    pooling gelap di sebagian tepi, flek pigmen (sampel 20:22)."""
    d = ImageDraw.Draw(layer)
    d.ellipse([(x - r * 1.7) * SS, (y - r * 1.7) * SS,
               (x + r * 1.7) * SS, (y + r * 1.7) * SS],
              fill=tuple(color) + (18,))
    pts = []
    phase = rng.uniform(0, math.tau)
    for i in range(14):
        a = i / 14 * math.tau
        rr = r * (1 + 0.10 * math.sin(3 * a + phase)
                  + rng.uniform(-0.05, 0.05))
        pts.append(((x + rr * math.cos(a)) * SS,
                    (y + rr * math.sin(a)) * SS))
    base = shade(color, rng.uniform(0.98, 1.06), rng.randint(0, 4))
    d.polygon(pts, fill=base + (rng.randint(205, 235),))
    ov = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    gx = x + rng.uniform(-r * 0.35, r * 0.35)
    gy = y + rng.uniform(-r * 0.2, r * 0.45)
    gr = r * rng.uniform(0.45, 0.7)
    d.ellipse([(gx - gr) * SS, (gy - gr * 0.8) * SS,
               (gx + gr) * SS, (gy + gr * 0.8) * SS],
              fill=shade(color, 0.92) + (24,))
    fx = x + rng.uniform(-r * 0.5, r * 0.5)
    fy = y + rng.uniform(-r * 0.5, r * 0.1)
    fr = r * rng.uniform(0.18, 0.32)
    d.ellipse([(fx - fr) * SS, (fy - fr) * SS,
               (fx + fr) * SS, (fy + fr) * SS],
              fill=shade(color, 1.12, 10) + (18,))
    start = rng.uniform(0, 360)
    # pooling tepi 0,88/55 (dulu 0,72/75): cincin gelap pada titik
    # kecil war terbaca hitam (Skipper 2026-12-24 07:07)
    d.arc([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS],
          start=start, end=start + rng.uniform(200, 320),
          fill=shade(color, 0.88) + (55,), width=max(1, int(0.6 * SS)))
    layer.alpha_composite(ov)


def badge(d, x0, y0, bw, color, unit=None, leader=False, skala=1.0):
    """Logo unit pojok kanan atas blok (13:45/13:47): leader =
    shield solid emblem emas; cav/arch = logo outline di cakram
    krem; infanteri (unit None/'inf') tanpa logo. skala<1 untuk
    micro 0,85 (blok 0,70, logo lebih besar relatif agar terbaca);
    geometri diskala dari titik jangkar pojok kanan atas."""
    bx, by = x0 + bw - 2, y0 - 2
    if skala != 1.0:
        ov = Image.new("RGBA", d._image.size, (0, 0, 0, 0))
        badge(ImageDraw.Draw(ov), bx - bw + 2, by + 2, bw, color,
              unit, leader, skala=1.0)
        w2, h2 = max(1, round(ov.width * skala)), max(1, round(ov.height * skala))
        ov = ov.resize((w2, h2), Image.LANCZOS)
        # jangkar: pojok kanan atas blok tetap di (bx, by)
        d._image.alpha_composite(ov, (round(bx - bx * skala), round(by - by * skala)))
        return
    if leader:
        pts = [(bx - 13, by - 15), (bx + 13, by - 15), (bx + 13, by + 4),
               (bx, by + 17), (bx - 13, by + 4)]
        d.polygon(pts, fill=warna_titik_terbaca(color) + (255,),
                  outline=CREAM + (255,), width=2)
        d.ellipse([bx - 4, by - 7, bx + 4, by + 1], fill=EMAS + (255,))
        d.line([bx, by + 1, bx, by + 9], fill=EMAS + (255,), width=3)
    elif unit in ("cav", "arch"):
        d.ellipse([bx - 14, by - 14, bx + 14, by + 14],
                  fill=CREAM + (235,), outline=INK + (255,), width=2)
        if unit == "cav":
            d.line([(bx - 6, by + 8), (bx - 2, by - 7), (bx + 5, by - 10),
                    (bx + 8, by - 3), (bx + 3, by + 1), (bx + 6, by + 8)],
                   fill=INK + (255,), width=2)
            d.ellipse([bx + 2, by - 7, bx + 5, by - 4], fill=INK + (255,))
        else:
            d.arc([bx - 10, by - 11, bx + 6, by + 11],
                  start=300, end=60, fill=INK + (255,), width=2)
            d.line([bx - 2, by - 10, bx - 2, by + 10],
                   fill=INK + (255,), width=1)
            d.line([bx - 9, by, bx + 10, by], fill=INK + (255,), width=2)
            d.polygon([(bx + 10, by), (bx + 4, by - 3), (bx + 4, by + 3)],
                      fill=INK + (255,))


def wash_dot_block(img, cx, cy, color, unit=None, leader=False,
                   bw=46, bh=112, seed=1, skala_logo=1.0):
    """Blok titik wash tegak memanjang atas-bawah di (cx, cy) px.
    Grid 5x13 sama blok terkunci sampel; bw/bh diskalakan
    pemanggil mengikuti kanvas. Mengembalikan kotak blok."""
    color = warna_titik_terbaca(color)
    cx, cy, bw, bh = int(round(cx)), int(round(cy)), int(round(bw)), int(round(bh))
    rng = random.Random(seed * 104729 + cx * 31 + cy)
    pad = 8
    layer = Image.new("RGBA", ((bw + pad * 2) * SS, (bh + pad * 2) * SS),
                      (0, 0, 0, 0))
    cols, rows = 5, 13
    r_dot = max(1.2, 3.6 * bw / 46.0)
    for r in range(rows):
        for c in range(cols):
            x = pad + 5 + c * (bw - 10) / (cols - 1) if bw > 10 else pad + bw / 2
            y = pad + 6 + r * (bh - 12) / (rows - 1) if bh > 12 else pad + bh / 2
            wash_dot(layer, x, y, r_dot, tuple(color), rng)
    layer = layer.resize((bw + pad * 2, bh + pad * 2), Image.LANCZOS)
    layer = layer.filter(ImageFilter.GaussianBlur(0.6))
    img.alpha_composite(layer, (cx - bw // 2 - pad, cy - bh // 2 - pad))
    badge(ImageDraw.Draw(img), cx - bw // 2, cy - bh // 2, bw,
          tuple(color), unit, leader, skala=skala_logo)
    return (cx - bw // 2 - pad, cy - bh // 2 - pad,
            cx + bw // 2 + pad, cy + bh // 2 + pad)


def draw_arrow_gradasi_a(img, pts_px, color, tipe="serang", frac=1.0, lebar=1.0):
    """Panah gradasi A terkunci di atas img RGBA; pts_px jalur
    px (ekor -> kepala). Resep sama war_anim (satu sumber)."""
    try:
        from mapstyle.war_anim import _draw_arrow_gradasi, _chaikin
    except ImportError:  # dipanggil dari dalam mapstyle/
        from war_anim import _draw_arrow_gradasi, _chaikin
    import numpy as np
    S = 2
    lay = Image.new("RGBA", (img.width * S, img.height * S), (0, 0, 0, 0))
    P = _chaikin([list(p) for p in pts_px], 2) * S
    fill = tuple(color)
    edge = tuple(int(c * 0.5) for c in fill)
    _draw_arrow_gradasi(ImageDraw.Draw(lay), np.asarray(P, float),
                        frac, fill, edge, 1.0, tipe, S, lebar=lebar)
    img.alpha_composite(lay.resize(img.size, Image.LANCZOS))


def cek_arah_pasukan(blocks, site_lonlat):
    """Jaga arah Hulagu timur / Baiju barat / Kitbuqa selatan.

    blocks: iterable dict ber-'lon'/'lat' dan nama di salah satu
    kunci nama/label/leader/side_nama. Blok tanpa nama ketiganya
    tidak diperiksa (posisi schematic data, bukan karangan sini).
    Mengembalikan daftar nama yang terverifikasi arahnya;
    pelanggaran = ValueError menyebut blok + arah wajibnya."""
    if not site_lonlat:
        return []
    slon, slat = float(site_lonlat[0]), float(site_lonlat[1])
    ok = []
    for b in blocks or []:
        nama = " ".join(str(b.get(k, "")) for k in
                        ("nama", "name", "label", "leader", "side_nama")
                        ).lower()
        for kunci, (sumbu, tanda, wajib) in ARAH_PASUKAN.items():
            if kunci not in nama:
                continue
            if "lon" not in b or "lat" not in b:
                raise ValueError(
                    "blok %s tanpa lon/lat: arah tidak bisa dijaga (%s)"
                    % (kunci, wajib))
            nilai = float(b["lon"]) if sumbu == "lon" else float(b["lat"])
            acuan = slon if sumbu == "lon" else slat
            if (nilai - acuan) * tanda <= 0:
                raise ValueError(
                    "arah pasukan salah: blok %r di %s=%.3f, site %s=%.3f; "
                    "wajib %s (perbaiki data, jangan gambar terbalik)"
                    % (nama.strip(), sumbu, nilai, sumbu, acuan, wajib))
            ok.append(kunci)
    return ok


# Denah castle micro TERKUNCI bentuk (Skipper 2026-12-22 23:33):
# footprint dinding + menara persegi + gerbang + blok atap datar
# tampak atas, BUKAN kastel piktorial 3D. Koordinat asal = frame
# contoh denah 20 km (buat_micro_denah_castle.py); crop=(x0,y0)
# + skala memetakan ke base micro; zoom kunci 20 km (Skipper
# 2026-12-23 10:33, menggantikan 10 km): skala 1, crop = geser
# komposisi scene (Blok4 crop x=220 scene ke barat).
_DENAH_WALL = [(1090, 522), (1170, 502), (1252, 518), (1308, 562),
               (1342, 645), (1318, 735), (1258, 812), (1168, 852),
               (1080, 832), (1024, 762), (1008, 668), (1032, 572)]


def denah_castle(img, crop=(0, 0), skala=1.0):
    """Gambar denah datar Baghdad di atas base generatif micro.

    crop: (x0, y0) geser komposisi pada koordinat frame contoh
    20 km; skala: faktor px frame ini per px frame contoh
    (micro 20 km terkunci = 1,0). Geometri dinding schematic
    [BELUM VERIFIED] representatif, bukan denah persis 1258."""
    W, H = img.size
    ox, oy = crop
    s = skala * W / 1920.0

    def P(x, y):
        return ((x - ox) * s, (y - oy) * s)

    wall_c, wall_l, roof = (96, 70, 44), (214, 192, 150), (176, 120, 78)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    # jembatan datar gerbang barat -> tepi barat (dek, bukan lengkung 3D)
    d.polygon([P(1012, 632), P(912, 600), P(900, 632), P(1000, 668)],
              fill=(226, 206, 168, 255), outline=wall_c + (255,),
              width=max(2, round(4 * s)))
    for t in range(1, 6):
        d.line([P(1012 - t * 18, 632 - t * 5.3),
                P(1000 - t * 17, 668 - t * 6)],
               fill=wall_c + (160,), width=max(1, round(2 * s)))
    pts = [P(x, y) for x, y in _DENAH_WALL]
    d.line(pts + [pts[0]], fill=wall_l + (255,),
           width=max(3, round(11 * s)), joint="curve")
    d.line(pts + [pts[0]], fill=wall_c + (255,),
           width=max(1, round(3 * s)), joint="curve")
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    for f in (1.035, 0.965):
        pp = [(cx + (x - cx) * f, cy + (y - cy) * f) for x, y in pts]
        d.line(pp + [pp[0]], fill=wall_c + (230,),
               width=max(1, round(3 * s)), joint="curve")
    for (x, y) in _DENAH_WALL[:-1]:
        px, py = P(x, y)
        r = 13 * s
        d.rectangle([px - r, py - r, px + r, py + r],
                    fill=wall_l + (255,), outline=wall_c + (255,),
                    width=max(2, round(4 * s)))
        r2 = 6 * s
        d.rectangle([px - r2, py - r2, px + r2, py + r2],
                    outline=wall_c + (220,), width=max(1, round(3 * s)))
    gx0, gy0 = P(992, 630)
    gx1, gy1 = P(1030, 672)
    d.rectangle([gx0, gy0, gx1, gy1], fill=(232, 216, 182, 255))
    for (x, y) in [(1006, 624), (1006, 680)]:
        px, py = P(x, y)
        r = 15 * s
        d.rectangle([px - r, py - r, px + r, py + r],
                    fill=wall_l + (255,), outline=wall_c + (255,),
                    width=max(2, round(4 * s)))
    roofs = [(1105, 585, 42, 26), (1185, 575, 52, 30), (1262, 600, 44, 28),
             (1125, 665, 56, 32), (1215, 655, 48, 30), (1285, 690, 40, 26),
             (1150, 745, 52, 30), (1235, 750, 46, 28), (1085, 720, 36, 24),
             (1195, 805, 44, 24)]
    for (x, y, w, h) in roofs:
        px, py = P(x, y)
        d.rectangle([px - w * s / 2, py - h * s / 2,
                     px + w * s / 2, py + h * s / 2],
                    fill=roof + (70,), outline=wall_c + (200,),
                    width=max(1, round(3 * s)))
        d.line([(px - w * s / 2, py), (px + w * s / 2, py)],
               fill=wall_c + (180,), width=max(1, round(2 * s)))
    img.alpha_composite(ov)
    return img
