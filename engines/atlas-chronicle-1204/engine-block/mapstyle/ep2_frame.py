#!/usr/bin/env python3
"""ep2_frame — compose frame lima level ep2+ 1920x1080 (produksi).

Satu pintu furniture frame ep2 supaya block_engine hanya memanggil
compose_ep2(...) dan jalur ep1 tidak berubah sama sekali. Urutan
persis skrip sampel terkunci (buat_region_tactical_base_kita_fix.
frame_final, buat_world_touchup_d_naik, buat_grading_tactical_
war_micro_20261223):

  map (base+wash+label sudah jadi di renderer level)
  -> fit_cover 1920x1080
  -> border sobekan plat buku varian A (plat dicetak di tepi di
     atas map fullscreen, lembar dipotong siluet sobekan, fill
     luar putih murni, gradasi edge 8px dalam/5px luar peak
     alpha 0,52 tinta (116,84,50); TANPA border oval di world)
  -> inset parent asli 272x154 kanan atas (region=WORLD,
     tactical=REGION, war=TACTICAL, micro=WAR; world tanpa
     inset) + kotak wilayah merah + tab label parent
  -> legend B ringkas lebar 272 di bawah inset gap 20 (world
     TANPA legend; tanpa entri Shield)
  -> subtitle plakat Alegreya 24 dasar y1029 maks 2x42
  -> judul atas divider 'Act {babak}. {arc}: {blok} ({tahun})'
     center skala 0,90 y62 (prolog/epilog tanpa Act/arc);
     HANYA beberapa detik di awal blok lalu fade (aturan Skipper
     2026-12-23 21:06), menyisakan tahun di pojok kiri atas yang
     tetap tampil. Angka tampil/fade = UJI belum kunci (lihat
     JUDUL_TAMPIL_AWAL_DTK_UJI/JUDUL_FADE_DTK_UJI), bukan vonis
     Skipper; config style.judul_atas_region_terkunci menimpa.

Aset border (sobek + plat) BUKAN digenerate di sini dan bukan
diambil dari folder loop: path-nya dari config
style.frame_furniture_terkunci.border_assets {sobek, plat}
relatif root aset (--assets, pohon aset ep2 lane C) atau path
absolut. Belum ada di config/aset = FileNotFoundError jelas
menyebut yang menunggu lane C, bukan border karangan pengganti.

Inset parent berantai urusan pemanggil (block_engine cache per
level + PNG world); modul ini tidak mengarang parent: parent_img
None = inset dilewati dan dilaporkan di rects['inset']=None.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter

try:
    from mapstyle.frame_furniture import (
        INSET_PARENT, INSET_W, INSET_H, LEGEND_TITLE_FONT_PX,
        LEGEND_LABEL_FONT_PX, INSET_TAB_FONT_PX, draw_inset_panel,
        draw_subtitle_style_panel, draw_judul_atas_region,
        draw_judul_atas_prolog_epilog, draw_judul_atas_teks,
        furniture_font)
    from mapstyle.subtitle_plakat import draw_subtitle_plakat
except ImportError:  # dipanggil dari dalam mapstyle/
    from frame_furniture import (
        INSET_PARENT, INSET_W, INSET_H, LEGEND_TITLE_FONT_PX,
        LEGEND_LABEL_FONT_PX, INSET_TAB_FONT_PX, draw_inset_panel,
        draw_subtitle_style_panel, draw_judul_atas_region,
        draw_judul_atas_prolog_epilog, draw_judul_atas_teks,
        furniture_font)
    from subtitle_plakat import draw_subtitle_plakat

W, H = 1920, 1080
IX, IY = 1560, 80            # inset 272x154 kanan atas (sampel terkunci)
INK = (62, 44, 28)
RED = (168, 52, 42)
WHITE = (255, 255, 255)
EDGE_INK = (116, 84, 50)
PEAK, BAND = 0.52, 8         # gradasi sobekan terkunci-uji sampel

# Legend bawaan per level = entri frame sampel terkunci; data-shot
# boleh menimpa lewat shot['legend_ep2'] {title, entries}.
LEGEND_BAWAAN = {
    "region": ("IN THIS REGION",
               [("wash", "Territory"), ("city", "City"),
                ("event", "Event city"), ("river", "River")]),
    "tactical": ("IN THIS MARCH",
                 [("banner", "Army"), ("city", "City"),
                  ("event", "Event city"), ("river", "River")]),
    "war": ("IN THIS BATTLE",
            [("mongol", "Mongols"), ("abbasid", "Abbasids"),
             ("cav", "Cavalry"), ("arch", "Archers"),
             ("leader", "Leader"), ("attack", "Attack")]),
    "micro": ("IN THIS BATTLE",
              [("mongol", "Mongols"), ("abbasid", "Abbasids"),
               ("cav", "Cavalry"), ("arch", "Archers"),
               ("leader", "Leader"), ("attack", "Attack"),
               ("missile", "Missile fire")]),
}

_border_cache = {}


def fit_cover(im, bw=W, bh=H):
    im = im.convert("RGB")
    s = max(bw / im.width, bh / im.height)
    nw, nh = round(im.width * s), round(im.height * s)
    im = im.resize((nw, nh), Image.LANCZOS)
    l, t = (nw - bw) // 2, (nh - bh) // 2
    return im.crop((l, t, l + bw, t + bh))


def _border_assets(cfg, assets_root):
    """(sobek_path, plat_path) dari config; error jelas bila belum
    disediakan lane C di pohon aset ep2."""
    ff = (cfg.get("style", {}) or {}).get("frame_furniture_terkunci") or {}
    ba = ff.get("border_assets") or cfg.get("border_assets") or {}
    out = {}
    for kunci in ("sobek", "plat"):
        p = ba.get(kunci)
        if not p:
            raise FileNotFoundError(
                "aset border ep2 belum ada: config "
                "style.frame_furniture_terkunci.border_assets.%s kosong "
                "(menunggu lane C pohon aset ep2; border tidak dikarang)"
                % kunci)
        if not os.path.isabs(p):
            if not assets_root:
                raise FileNotFoundError(
                    "aset border ep2 %r relatif tapi --assets kosong" % p)
            p = os.path.join(assets_root, p)
        if not os.path.exists(p):
            raise FileNotFoundError(
                "aset border ep2 tidak ditemukan: %s (menunggu lane C)" % p)
        out[kunci] = p
    return out["sobek"], out["plat"]


def _sheet_mask(sobek_path):
    """Siluet lembar sobekan dari aset border-b1 (sampel
    buat_border_sobekan_plat_buku.sheet_mask, skala 1,05)."""
    if sobek_path in _border_cache:
        return _border_cache[sobek_path]
    import numpy as np
    from scipy import ndimage
    b = np.asarray(Image.open(sobek_path).convert("RGB")).astype(int)
    dark = (b[:, :, 0] < 90) & (b[:, :, 1] < 75) & (b[:, :, 2] < 60)
    mask = Image.fromarray(np.where(dark, 0, 255).astype("uint8"), "L")
    scale = 1.05
    nw, nh = round(W * scale), round(H * scale)
    mask = mask.resize((nw, nh), Image.LANCZOS).crop(
        ((nw - W) // 2, (nh - H) // 2, (nw - W) // 2 + W, (nh - H) // 2 + H))
    mask = mask.filter(ImageFilter.GaussianBlur(0.7))
    mask_bin = np.asarray(mask) > 127
    signed = (ndimage.distance_transform_edt(mask_bin)
              - ndimage.distance_transform_edt(~mask_bin))
    _border_cache[sobek_path] = (mask, signed)
    return mask, signed


def border_sobekan_plat(map_rgb, cfg, assets_root=""):
    """Varian A terkunci: plat buku di tepi map fullscreen, lalu
    seluruh lembar dipotong siluet sobekan + fill putih + gradasi
    edge. Mengembalikan frame 1920x1080 tanpa furniture lain."""
    import numpy as np
    from scipy import ndimage
    sobek_path, plat_path = _border_assets(cfg, assets_root)
    lembar = fit_cover(map_rgb).convert("RGBA")
    plat = Image.open(plat_path).convert("RGBA").resize((W, H), Image.LANCZOS)
    lembar.alpha_composite(plat)
    mask, signed = _sheet_mask(sobek_path)
    base = Image.new("RGB", (W, H), WHITE)
    base.paste(lembar.convert("RGB"), (0, 0), mask)
    t = np.where(signed >= 0, signed / BAND, -signed / (BAND * 0.62))
    alpha = PEAK * (0.5 + 0.5 * np.cos(np.pi * np.clip(t, 0, 1)))
    alpha = ndimage.gaussian_filter(alpha, sigma=0.8)[:, :, None]
    arr = np.asarray(base).astype(float)
    ink = np.array(EDGE_INK, dtype=float)
    arr = arr * (1 - alpha) + ink[None, None, :] * alpha
    return Image.fromarray(np.clip(arr, 0, 255).astype("uint8"), "RGB")


def _tab(frame, label):
    d = ImageDraw.Draw(frame)
    w = 82 if len(label) <= 7 else 104
    box = (IX + 14, IY + 14, IX + 14 + w, IY + 38)
    d.rounded_rectangle(box, radius=5, fill=(243, 231, 205),
                        outline=(116, 84, 50), width=1)
    d.text(((box[0] + box[2]) / 2, (box[1] + box[3]) / 2), label,
           font=furniture_font(INSET_TAB_FONT_PX, weight="Bold"),
           fill=INK, anchor="mm")


def draw_inset(frame, parent_img, parent_label, box_frac=None):
    """Inset parent 272x154 + kotak wilayah merah + tab label."""
    rect = (IX, IY, IX + INSET_W, IY + INSET_H)
    draw_inset_panel(frame, rect, parent_img)
    if box_frac:
        d = ImageDraw.Draw(frame)
        inner = (IX + 7, IY + 7, IX + INSET_W - 7, IY + INSET_H - 7)
        mw, mh = inner[2] - inner[0], inner[3] - inner[1]
        bx0 = inner[0] + round(mw * box_frac[0])
        bx1 = inner[0] + round(mw * box_frac[2])
        by0 = inner[1] + round(mh * box_frac[1])
        by1 = inner[1] + round(mh * box_frac[3])
        bx0, bx1 = sorted((max(inner[0], bx0), min(inner[2], bx1)))
        by0, by1 = sorted((max(inner[1], by0), min(inner[3], by1)))
        d.rectangle([bx0, by0, bx1, by1], outline=RED, width=3)
        cx, cy = (bx0 + bx1) // 2, (by0 + by1) // 2
        d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=RED)
    _tab(frame, parent_label)
    return rect


def draw_legend(frame, title, entries, height=None):
    """Legend B ringkas 272 di bawah inset (sampel lima level).
    Entri Shield dibuang (terkunci 21:52: shield terbaca dari
    nama negara, tidak perlu keterangan)."""
    entries = [(k, l) for k, l in entries if str(k).lower() != "shield"]
    if not entries:
        return None
    rows = math.ceil(len(entries) / 2)
    row_h, title_h = 30, 32
    lh = height or (title_h + rows * row_h + 20)
    lx, ly = IX, IY + INSET_H + 20
    draw_subtitle_style_panel(frame, (lx, ly, lx + INSET_W, ly + lh))
    d = ImageDraw.Draw(frame)
    d.text((lx + INSET_W / 2, ly + 17), title,
           font=furniture_font(LEGEND_TITLE_FONT_PX, weight="Bold"),
           fill=INK, anchor="mm")
    d.line([(lx + 24, ly + title_h - 2), (lx + INSET_W - 24, ly + title_h - 2)],
           fill=(150, 120, 80), width=1)
    for i, (kind, label) in enumerate(entries):
        col, r = i % 2, i // 2
        ex = lx + col * (INSET_W // 2)
        ey = ly + title_h + 4 + r * row_h + row_h // 2
        cx = ex + 36
        if kind == "wash":
            d.rectangle([cx - 16, ey - 10, cx + 16, ey + 10],
                        fill=(196, 178, 140), outline=(120, 100, 66), width=2)
        elif kind == "city":
            d.ellipse([cx - 7, ey - 7, cx + 7, ey + 7], fill=RED,
                      outline=(250, 242, 222), width=2)
        elif kind == "event":  # castle disc tanpa ring
            d.ellipse([cx - 13, ey - 13, cx + 13, ey + 13], fill=RED)
            d.rectangle([cx - 7, ey - 4, cx + 7, ey + 8],
                        fill=(246, 239, 222))
            for dx in (-7, -2, 3):
                d.rectangle([cx + dx, ey - 9, cx + dx + 4, ey - 4],
                            fill=(246, 239, 222))
        elif kind == "river":
            pts = [(cx - 22 + t * 44 / 40,
                    ey + 6 * math.sin(t / 40 * math.pi * 1.6))
                   for t in range(41)]
            d.line(pts, fill=(96, 128, 148), width=4, joint="curve")
        elif kind == "banner":
            d.line([(cx, ey - 13), (cx, ey + 13)], fill=INK, width=3)
            d.rectangle([cx, ey - 12, cx + 20, ey + 6],
                        fill=(150, 45, 38), outline=INK, width=2)
            d.ellipse([cx + 6, ey - 7, cx + 14, ey + 1],
                      fill=(246, 239, 222), outline=(212, 175, 55))
        elif kind in ("mongol", "abbasid", "georgian", "armenian"):
            # Kontingen vassal beda warna + label asal (Skipper
            # 2026-12-24 07:23); legend hanya memuat pihak yang
            # bloknya tampil di frame itu (07:24 pasukan diam
            # tidak digambar, legend-nya ikut tidak tampil).
            colr = {"mongol": (168, 52, 42), "abbasid": (45, 105, 185),
                    "georgian": (190, 45, 85),
                    "armenian": (214, 138, 28)}[kind]  # abbasid = micro_dot.BIRU_ABBASID; biru lama (72,102,140) terbaca hitam di war (Skipper 2026-12-24 07:07)
            for yy in range(ey - 10, ey + 11, 7):
                for xx in range(cx - 14, cx + 15, 7):
                    d.ellipse([xx - 2, yy - 2, xx + 2, yy + 2], fill=colr)
        elif kind == "flood":
            # ikon wash tak beraturan, bukan oval geometris
            # (Skipper 2026-12-24 08:02)
            d.polygon([(cx - 19, ey + 2), (cx - 12, ey - 8),
                       (cx - 3, ey - 5), (cx + 6, ey - 11),
                       (cx + 15, ey - 6), (cx + 19, ey + 3),
                       (cx + 11, ey + 7), (cx + 13, ey + 11),
                       (cx + 2, ey + 9), (cx - 6, ey + 12),
                       (cx - 13, ey + 7)],
                      fill=(110, 160, 200), outline=(225, 240, 248))
        elif kind == "cav":
            d.polygon([(cx - 16, ey + 8), (cx - 8, ey - 4), (cx + 2, ey - 8),
                       (cx + 10, ey - 14), (cx + 16, ey - 10), (cx + 10, ey - 2),
                       (cx + 14, ey + 10), (cx + 8, ey + 10), (cx + 4, ey + 2),
                       (cx - 6, ey + 2), (cx - 10, ey + 10)], fill=INK)
        elif kind == "arch":
            d.arc([cx - 14, ey - 14, cx + 10, ey + 14],
                  start=300, end=60, fill=INK, width=3)
            d.line([(cx - 8, ey - 11), (cx - 8, ey + 11)], fill=INK, width=1)
            d.line([(cx - 14, ey), (cx + 16, ey)], fill=(168, 52, 42), width=3)
            d.polygon([(cx + 18, ey), (cx + 8, ey - 5), (cx + 8, ey + 5)],
                      fill=(168, 52, 42))
        elif kind == "leader":
            pts = [(cx - 9, ey - 12), (cx + 9, ey - 12), (cx + 9, ey + 2),
                   (cx, ey + 13), (cx - 9, ey + 2)]
            d.polygon(pts, fill=(150, 45, 38), outline=INK)
            d.ellipse([cx - 3, ey - 6, cx + 3, ey], fill=(212, 175, 55))
        elif kind == "attack":
            for t in range(21):
                x = cx - 20 + t * 2
                d.line([(x, ey), (x + 2, ey)], fill=(168, 52, 42), width=5)
            d.polygon([(cx + 20, ey), (cx + 8, ey - 7), (cx + 8, ey + 7)],
                      fill=(168, 52, 42))
        elif kind == "missile":
            for t in range(9):
                x = cx - 20 + t * 5
                y = ey + 8 - 14 * math.sin(t / 8 * math.pi)
                r = 1 + t // 3
                d.ellipse([x - r, y - r, x + r, y + r], fill=(168, 52, 42))
        d.text((ex + 62, ey), label,
               font=furniture_font(LEGEND_LABEL_FONT_PX, weight="Medium"),
               fill=INK, anchor="lm")
    return (lx, ly, lx + INSET_W, ly + lh)


# Kompas + scale bar war/micro (frame terkunci war350/micro):
# kompas parchment sepia BUKAN putih (Skipper 2026-12-22 20:30),
# scale bar code dihitung dari lebar frame terkunci supaya tidak
# menyiratkan skala lain: war 350 km/1920px -> segmen 50 km =
# 274,3 px (bar lama 183 px/50 km menyiratkan frame +-527 km,
# salah); micro 20 km/1920px -> segmen 2 km = 192 px (0-2-4 km).
KOMPAS_SCALE = {
    "war": dict(cx=90, cy=92, r=32, lebar_km=350.0, seg_km=50.0,
                seg_n=2, satuan="km"),
    "micro": dict(cx=110, cy=105, r=42, lebar_km=20.0, seg_km=2.0,
                  seg_n=2, satuan="km"),
}
PARCHMENT = (232, 214, 178)


def draw_kompas_scale(frame, level, lebar_km=None):
    """Kompas kiri atas + scale bar kiri bawah, war/micro saja.
    Mengembalikan dict rect kompas/scale untuk gate.

    lebar_km: lebar frame sebenarnya dari shot (micro zoom_micro).
    Default = lebar terkunci level (war 350, micro 20; Skipper
    2026-12-23 10:33 menggantikan micro 10). Segmen dipilih
    lebar/10 (20 km -> 2 km/192px, scale bar 0-2-4 km)."""
    cfg = KOMPAS_SCALE.get(level)
    if not cfg:
        return {}
    cfg = dict(cfg)
    if lebar_km:
        cfg["lebar_km"] = float(lebar_km)
        cfg["seg_km"] = float(lebar_km) / 10.0
    d = ImageDraw.Draw(frame, "RGBA")
    cx, cy, r = cfg["cx"], cfg["cy"], cfg["r"]
    d.ellipse([cx - r, cy - r, cx + r, cy + r],
              fill=PARCHMENT + (235,), outline=INK + (255,),
              width=3 if r > 36 else 2)
    d.polygon([(cx, cy - r + 8), (cx - 9, cy + 6), (cx + 9, cy + 6)],
              fill=RED + (255,))
    d.text((cx, cy + r - 18), "N",
           font=furniture_font(22 if r > 36 else 18, weight="Bold"),
           fill=INK + (255,), anchor="mm")
    seg_px = W * cfg["seg_km"] / cfg["lebar_km"]
    x0, y0 = 60, 1015
    for i in range(cfg["seg_n"]):
        d.rectangle([x0 + i * seg_px, y0, x0 + (i + 1) * seg_px, y0 + 12],
                    fill=(INK if i % 2 == 0 else PARCHMENT) + (255,),
                    outline=INK + (255,), width=2)
    for i in range(cfg["seg_n"] + 1):
        v = i * cfg["seg_km"]
        teks = ("%g" % v) + (" " + cfg["satuan"]
                             if i == cfg["seg_n"] else "")
        tx = x0 + i * seg_px
        d.text((tx + 2, y0 - 18), teks,
               font=furniture_font(22, weight="Medium"),
               fill=(246, 239, 222, 220), anchor="mm")
        d.text((tx, y0 - 20), teks,
               font=furniture_font(22, weight="Medium"),
               fill=INK + (255,), anchor="mm")
    return {"kompas": (cx - r, cy - r, cx + r, cy + r),
            "scale_bar": (x0, y0 - 32, x0 + seg_px * cfg["seg_n"], y0 + 12)}



# Judul fade (Skipper 2026-12-23 21:06 atas klip Blok 4: "title itu
# cuma muncul beberapa detik di awal lalu fade. Menyisakan tahun di
# pojokan"). Angka detik TIDAK disebut Skipper: nilai di bawah UJI
# belum kunci, menunggu vonis mata atas klip; jangan dikutip sebagai
# vonis. Config style.judul_atas_region_terkunci
# {tampil_awal_dtk_uji, fade_dtk_uji} menimpa default ini.
JUDUL_TAMPIL_AWAL_DTK_UJI = 3.0
JUDUL_FADE_DTK_UJI = 0.5


def judul_alpha(t_blok, cfg=None):
    """Alpha judul atas pada t_blok detik sejak awal blok: 1 selama
    tampil_awal, turun linear ke 0 selama fade, lalu 0. t_blok None
    (frame diam/acuan) = 1 supaya frame acuan tetap berjudul."""
    if t_blok is None:
        return 1.0
    ja = ((cfg or {}).get("style") or {}).get(
        "judul_atas_region_terkunci") or {}
    tampil = float(ja.get("tampil_awal_dtk_uji",
                          JUDUL_TAMPIL_AWAL_DTK_UJI))
    fade = float(ja.get("fade_dtk_uji", JUDUL_FADE_DTK_UJI))
    if t_blok <= tampil:
        return 1.0
    if fade <= 0 or t_blok >= tampil + fade:
        return 0.0
    return 1.0 - (t_blok - tampil) / fade


def _tahun_judul(shot, cfg):
    j = (shot or {}).get("judul_atas") or cfg.get("judul_atas") or {}
    if isinstance(j, dict) and isinstance(j.get("tahun"), int):
        return j["tahun"]
    return None


def draw_tahun_pojok(frame, tahun, level=None):
    """Tahun pojok kiri atas, tetap tampil sesudah judul fade
    (Skipper 2026-12-23 21:06). War/micro digeser ke kanan kompas
    supaya tidak menumpuk kompas kiri atas. Kembalikan rect."""
    if not tahun:
        return None
    d = ImageDraw.Draw(frame, "RGBA")
    font = furniture_font(34, weight="Bold")
    teks = str(tahun)
    tw = d.textlength(teks, font=font)
    x = 64
    ks = KOMPAS_SCALE.get(level or "")
    if ks:
        x = ks["cx"] + ks["r"] + 18
    y = 64
    # halo krem tipis supaya terbaca di atas parchment/terrain
    for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
        d.text((x + dx, y + dy), teks, font=font,
               fill=(246, 239, 222, 200))
    d.text((x, y), teks, font=font, fill=INK + (255,))
    return (x, y, x + tw, y + 42)


def _judul(frame, shot, cfg):
    j = (shot or {}).get("judul_atas") or cfg.get("judul_atas") or {}
    if isinstance(j, str):
        return draw_judul_atas_teks(frame, j)
    if j.get("jenis") in ("prologue", "epilogue", "prolog", "epilog"):
        jenis = "Prologue" if j["jenis"].startswith("pro") else "Epilogue"
        return draw_judul_atas_prolog_epilog(
            frame, jenis, j["blok"], j["tahun"])
    if all(k in j for k in ("babak", "arc", "blok", "tahun")):
        return draw_judul_atas_region(
            frame, j["babak"], j["arc"], j["blok"], j["tahun"])
    if j.get("teks"):
        return draw_judul_atas_teks(frame, j["teks"])
    return None  # judul belum di data: tidak dikarang


def compose_ep2(frame, level, shot, cfg, parent_img=None,
                assets_root="", subtitle_lines=None, subtitle_font="",
                box_frac=None, parent_label=None, t_blok=None):
    """Frame map satu level -> frame final ep2 1920x1080.

    frame: PIL map level ini (ukuran bebas, di-fit_cover).
    level: world|region|tactical|war|micro.
    shot: dict data-shot (judul_atas, legend_ep2, subtitle_lines).
    cfg: config blok utuh. parent_img: map parent TANPA furniture
    dari cache/PNG world pemanggil (None = inset dilewati, world
    memang tanpa inset). Kembalikan (frame, rects) dengan rects
    kunci inset/legend/subtitle/judul (None bila tidak digambar)
    untuk gate piksel lane B."""
    shot = shot or {}
    out = border_sobekan_plat(frame, cfg, assets_root)
    rects = {"inset": None, "legend": None,
             "subtitle": None, "judul": None, "tahun_pojok": None,
             "judul_alpha": judul_alpha(t_blok, cfg),
             "kompas": None, "scale_bar": None,
             "panel_data": None, "panel_data_gate": [],
             # banner hanya region+tactical (Skipper 2026-12-23
             # 09:26): war/micro/world dinyatakan [] = tidak ada
             "banner_rects": [] if level in ("war", "micro", "world") else None}
    # kompas+scale war/micro di atas border, sebelum inset/legend;
    # lebar frame micro dari deklarasi shot zoom_micro (default
    # terkunci 20 km Skipper 2026-12-23 10:33)
    _lebar = shot.get("zoom_micro") if level == "micro" else None
    rects.update(draw_kompas_scale(out, level, lebar_km=_lebar))
    parent_level = INSET_PARENT.get(level)
    if level != "world" and parent_img is not None and parent_level:
        rects["inset"] = draw_inset(
            out, parent_img,
            parent_label or parent_level.upper(), box_frac)
    if level != "world":
        leg = shot.get("legend_ep2") or {}
        title, entries = LEGEND_BAWAAN.get(level, (None, []))
        title = leg.get("title", title)
        entries = leg.get("entries", entries)
        if title and entries:
            rects["legend"] = draw_legend(
                out, title, [tuple(e) for e in entries],
                height=leg.get("height"))
    # Panel data sheet variasi 3 TERKUNCI (Skipper 2026-12-23
    # 11:01 "Nice. Kunci ini"): T3/P3/A3/C3c dari shot panel_data,
    # digambar sesudah legend sebelum subtitle; rect + galat gate
    # dinyatakan apa adanya (anti lulus palsu).
    if shot.get("panel_data"):
        try:
            from mapstyle.panel_datasheet import draw_panel_data_sheet
        except ImportError:
            from panel_datasheet import draw_panel_data_sheet
        rects["panel_data"], rects["panel_data_gate"] = \
            draw_panel_data_sheet(out, shot["panel_data"], assets_root)
    lines = subtitle_lines or shot.get("subtitle_lines")
    if lines:
        if not subtitle_font:
            raise ValueError(
                "subtitle ep2 butuh subtitle_font (Alegreya dari "
                "pohon aset); font tidak dikarang")
        out, rects["subtitle"] = draw_subtitle_plakat(
            out, list(lines), subtitle_font)
    # Judul hanya awal blok lalu fade (Skipper 21:06); tahun pojok
    # digambar selalu (juga selama judul tampil, supaya tidak muncul
    # mendadak saat fade selesai).
    _ja = rects["judul_alpha"]
    if _ja >= 1.0:
        rects["judul"] = _judul(out, shot, cfg)
    elif _ja > 0.0:
        _sebelum = out.copy()
        rects["judul"] = _judul(out, shot, cfg)
        out = Image.blend(_sebelum, out, _ja)
    rects["tahun_pojok"] = draw_tahun_pojok(
        out, _tahun_judul(shot, cfg), level)
    return out, rects
