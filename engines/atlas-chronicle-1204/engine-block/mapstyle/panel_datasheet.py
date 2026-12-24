"""Panel data sheet variasi 3 — TERKUNCI vonis Skipper 2026-12-23.

Empat model terkunci: T3 tokoh, P3 peristiwa+akibat, A3 angka
hedge-first, C3c chip tanggal pita merah. Portrait tokoh generatif
outline court-card krem (token panel, wajah simbolik — bukan klaim
wajah asli, pengecualian sadar dari siluet still), judul nama tokoh
merah peristiwa. Peletakan (koreksi Skipper 10:55 + 10:57): tepi atas kotak
portrait rata persis dengan atas tulisan nama tokoh (cap height
judul, contoh AL-MUSTA'SIM y=237), bawahnya sejajar baris data terakhir,
figur diturunkan di dalam kotak (headroom), shield 50x61 diturunkan
sejajar blok judul+subjudul — portrait dan shield tidak melayang
di atas keterangan samping. Koreksi Skipper 10:59: kepala/sorban
tidak boleh terpotong — figur di-scale proporsional masuk kotak
dengan headroom di atas kepala; bila tidak muat, yang dipotong
hanya bagian bawah figur, bukan atasnya.
"""

PANEL_DATA_SHEET = {
    "model": "variasi-3",
    "terkunci": "2026-12-23",
    "tokoh_T3": {
        "portrait": "generatif outline court-card krem senada plakat",
        "judul_nama": "merah peristiwa (154,44,36), AlegreyaSC-Bold",
        "isi": ["nama", "jabatan/wilayah", "shield 50x61",
                "4 baris data (masa, dinasti, menyerah, eksekusi)"],
        "peletakan": {
            "kotak_portrait_atas": "rata persis atas tulisan nama tokoh (cap height judul)",
            "kotak_portrait_bawah": "sejajar baris data terakhir",
            "figur": "di-scale proporsional, kepala/sorban utuh dengan "
                     "headroom di bawah tepi atas kotak; potong hanya "
                     "bagian bawah figur bila tidak muat, kepala tidak "
                     "boleh terpotong (koreksi Skipper 10:59)",
            "shield": "50x61, diturunkan sejajar blok judul+subjudul "
                      "(ujung bawah shield ~ baseline subjudul)",
        },
        "contoh_1080p": {"panel": [56, 198, 640, 584],
                         "kotak_portrait": [80, 237, 265, 530],
                         "shield_xy": [566, 240]},
    },
    "peristiwa_P3": {"isi": "judul peristiwa + kronologi + akibat"},
    "angka_A3": {"isi": "hedge-first: ketidakpastian jadi judul, "
                        "klaim berdampingan + sumber, redup bukan coret"},
    "chip_tanggal_C3c": {"isi": "pita tanggal merah di atas plakat + "
                                "peristiwa + keterangan jarak hari"},
    "gaya": {"isi_plakat": [246, 236, 212], "bingkai_sepia": [122, 90, 52],
             "merah_peristiwa": [154, 44, 36], "tinta": [58, 42, 26],
             "font": "Alegreya / AlegreyaSC-Bold"},
}


def cek_peletakan_t3(kotak_portrait, judul_atas, baris_terakhir_bawah,
                     shield_xy, subjudul_baseline, shield_h=61,
                     kepala_atas=None, skala_xy=None):
    """Gate peletakan T3: portrait & shield pas sejajar keterangan.

    kepala_atas: y teratas kepala/sorban figur sesudah scale; wajib
    di bawah tepi atas kotak (headroom > 0) agar kepala tidak
    terpotong. skala_xy: (skala_x, skala_y) figur; wajib sama
    (proporsional). Potong hanya boleh di bagian bawah figur.
    """
    galat = []
    if abs(kotak_portrait[1] - judul_atas) > 2:
        galat.append("atas kotak portrait tidak rata atas tulisan nama tokoh")
    if abs(kotak_portrait[3] - baris_terakhir_bawah) > 2:
        galat.append("kotak portrait tidak sejajar baris data terakhir")
    if abs((shield_xy[1] + shield_h) - subjudul_baseline) > 6:
        galat.append("shield kurang/lebih turun dari blok judul+subjudul")
    if kepala_atas is not None and kepala_atas <= kotak_portrait[1] + 2:
        galat.append("kepala/sorban terpotong tepi atas kotak portrait; "
                     "scale figur, potong hanya bagian bawah")
    if skala_xy is not None and abs(skala_xy[0] - skala_xy[1]) > 0.001:
        galat.append("scale portrait tidak proporsional")
    return galat


# --- Renderer produksi panel data sheet (kunci penuh Skipper
# 2026-12-23 11:01 "Nice. Kunci ini") -------------------------------
# Dipanggil ep2_frame.compose_ep2 dari shot["panel_data"]:
#   {"model": "T3"|"P3"|"A3"|"C3c", ...isi per model...}
# T3: nama, subjudul, baris [[label, nilai] x4], portrait (path
#     relatif root aset / absolut), shield_warna [r,g,b] (polos,
#     tanpa emblem karangan).
# P3: judul, kronologi [baris...], akibat.
# A3: hedge (judul ketidakpastian), klaim [[angka, sumber] x2],
#     redup (bool: klaim diredupkan, bukan dicoret); keadaan per klaim
#     lihat A3_KEADAAN.
# POHON: keadaan (nama keadaan di data/pohon-mongol.json).
# C3c: tanggal, peristiwa, jarak (keterangan jarak hari).
# Panel di sisi kiri kosong, tidak menabrak inset/legend kanan
# atas dan subtitle bawah tengah. Mengembalikan (rect, galat_gate).
import os as _os

_PLAKAT = (246, 236, 212)
_SEPIA = (122, 90, 52)
_MERAH = (154, 44, 36)
_TINTA = (58, 42, 26)


def _font(size, weight="Regular", sc=False):
    from PIL import ImageFont
    if sc:
        path = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)),
                             "fonts", "AlegreyaSC-Bold.ttf")
        return ImageFont.truetype(path, size)
    try:
        from mapstyle.frame_furniture import furniture_font
    except ImportError:
        from frame_furniture import furniture_font
    return furniture_font(size, weight=weight)


def _plakat(frame, rect):
    try:
        from mapstyle.frame_furniture import draw_subtitle_style_panel
    except ImportError:
        from frame_furniture import draw_subtitle_style_panel
    draw_subtitle_style_panel(frame, rect)


def _shield(d, x, y, warna, w=50, h=61):
    pts = [(x, y), (x + w, y), (x + w, y + h * 0.55),
           (x + w / 2, y + h), (x, y + h * 0.55)]
    d.polygon(pts, fill=tuple(warna), outline=_SEPIA, width=2)


def _portrait_pas(frame, path, kotak):
    """Scale proporsional masuk kotak: kepala utuh + headroom,
    potong hanya bawah. Kembalikan (kepala_atas_y, (sx, sy))."""
    from PIL import Image, ImageDraw
    import numpy as np
    im = Image.open(path).convert("RGB")
    x0, y0, x1, y1 = kotak
    bw, bh = x1 - x0, y1 - y0
    # bbox figur: piksel jauh dari krem latar portrait
    a = np.asarray(im).astype(int)
    latar = np.median(a.reshape(-1, 3), axis=0)
    mask = np.abs(a - latar).sum(axis=2) > 60
    ys, xs = np.where(mask)
    if len(ys) == 0:
        raise ValueError("portrait panel kosong: %s" % path)
    fx0, fx1, fy0 = int(xs.min()), int(xs.max()), int(ys.min())
    # crop figur dari tepi kiri/kanan + sedikit napas, atas dari 0
    pad = 12
    crop = im.crop((max(0, fx0 - pad), 0, min(im.width, fx1 + pad), im.height))
    skala = bw / crop.width
    nh = round(crop.height * skala)
    scaled = crop.resize((bw, nh), Image.LANCZOS)
    kepala_atas = y0 + round(fy0 * skala)
    if kepala_atas <= y0 + 9:  # headroom acuan terkunci 9 px: geser turun, potong bawah
        geser = (y0 + 10) - kepala_atas
        kepala_atas += geser
    else:
        geser = 0
    frame.paste(scaled.crop((0, 0, bw, min(bh, nh))), (x0, y0 + geser)
                if geser else (x0, y0))
    # rapikan limpahan di bawah kotak dengan warna plakat
    if geser:
        ImageDraw.Draw(frame).rectangle([x0, y1 + 1, x1, y1 + geser],
                                        fill=_PLAKAT)
    ImageDraw.Draw(frame).rectangle([x0, y0, x1, y1],
                                    outline=_SEPIA, width=2)
    return kepala_atas, (skala, skala)


# X3 wadah kosong: tiap klaim A3 boleh punya keadaan. Bentuk klaim:
# [angka, sumber] (lama = "terisi"; redup=True global = "redup") atau
# {"angka", "sumber", "keadaan": "kosong"|"terisi"|"redup"}.
A3_KEADAAN = ("kosong", "terisi", "redup")
A3_LEBAR_KOLOM = 308  # jarak antar kolom; font terkunci, tidak dikecilkan
_A3_REDUP = (150, 138, 118)


def _a3_klaim(d, data):
    galat = []
    bawaan = "redup" if data.get("redup") else "terisi"
    for i, k in enumerate(data.get("klaim", [])[:2]):
        if isinstance(k, dict):
            keadaan = k.get("keadaan", bawaan)
        else:
            keadaan = bawaan
        if keadaan not in A3_KEADAAN:
            galat.append("A3 klaim %d: keadaan tak dikenal %r" % (i + 1, keadaan))
            continue
        cx = 84 + i * A3_LEBAR_KOLOM
        if keadaan == "kosong":
            # wadah saja; angka/sumber tidak disentuh agar tidak bocor
            d.rounded_rectangle([cx, 306, cx + 280, 410], radius=8,
                                outline=_A3_REDUP, width=2)
            continue
        angka, sumber = ((k["angka"], k["sumber"]) if isinstance(k, dict) else k)
        tinta = _A3_REDUP if keadaan == "redup" else _TINTA
        for y, teks, huruf in ((306, str(angka), _font(52, weight="Bold")),
                               (376, str(sumber), _font(26))):
            d.text((cx, y), teks, font=huruf, fill=tinta, anchor="la")
            lebar = huruf.getlength(teks)
            if lebar > A3_LEBAR_KOLOM:
                galat.append("A3 klaim %d: teks %d px > kolom %d px: %r"
                             % (i + 1, round(lebar), A3_LEBAR_KOLOM, teks))
    return galat


def draw_panel_data_sheet(frame, data, assets_root=""):
    """Gambar panel data sheet terkunci di frame 1920x1080.
    Kembalikan (rect, galat_gate). Model tak dikenal = galat,
    bukan panel karangan."""
    from PIL import ImageDraw
    model = (data or {}).get("model")
    d = ImageDraw.Draw(frame)
    if model == "T3":
        rect = (56, 198, 640, 584)
        _plakat(frame, rect)
        d = ImageDraw.Draw(frame)
        kotak = (80, 237, 265, 530)
        portrait = data.get("portrait") or ""
        if portrait and not _os.path.isabs(portrait):
            portrait = _os.path.join(assets_root, portrait)
        if not portrait or not _os.path.exists(portrait):
            raise FileNotFoundError(
                "portrait panel T3 belum ada: %r (relatif root aset); "
                "portrait tidak dikarang" % data.get("portrait"))
        kepala_atas, skala_xy = _portrait_pas(frame, portrait, kotak)
        d = ImageDraw.Draw(frame)
        tx = 292
        # Geometri card terkunci "Nice. Kunci ini" (acuan
        # panel-t3-b1-krem-scale-kepala-utuh-blok4-20261223.png,
        # koreksi Skipper 11:10 card lama): judul bbox atas 237
        # rata kotak portrait, font 40; subjudul font 30; garis
        # 322; baris font 28 mulai 348 langkah 50.
        d.text((tx, 223), data["nama"], font=_font(40, sc=True),
               fill=_MERAH, anchor="la")
        d.text((tx, 273), data.get("subjudul", ""),
               font=_font(30), fill=_TINTA, anchor="la")
        _shield(d, 566, 240, data.get("shield_warna", (38, 30, 22)))
        d.line([(tx, 322), (616, 322)], fill=_SEPIA, width=2)
        y = 348
        for label, nilai in data.get("baris", [])[:4]:
            d.text((tx, y), str(label), font=_font(28),
                   fill=_TINTA, anchor="la")
            d.text((616, y), str(nilai), font=_font(28),
                   fill=_TINTA, anchor="ra")
            y += 50
        baris_bawah = kotak[3]  # baris terakhir dirancang sejajar bawah kotak (530)
        galat = cek_peletakan_t3(
            kotak, judul_atas=237, baris_terakhir_bawah=baris_bawah,
            shield_xy=(566, 240), subjudul_baseline=307,
            kepala_atas=kepala_atas, skala_xy=skala_xy)
        return rect, galat
    if model == "P3":
        rect = (56, 198, 640, 470)
        _plakat(frame, rect)
        d = ImageDraw.Draw(frame)
        d.text((84, 226), data["judul"], font=_font(40, sc=True),
               fill=_MERAH, anchor="la")
        y = 292
        for baris in data.get("kronologi", []):
            d.text((84, y), str(baris), font=_font(29),
                   fill=_TINTA, anchor="la")
            y += 44
        if data.get("akibat"):
            d.line([(84, y + 2), (612, y + 2)], fill=_SEPIA, width=2)
            d.text((84, y + 16), str(data["akibat"]), font=_font(29),
                   fill=_TINTA, anchor="la")
        return rect, []
    if model == "A3":
        rect = (56, 198, 700, 500)
        _plakat(frame, rect)
        d = ImageDraw.Draw(frame)
        d.text((84, 226), data["hedge"], font=_font(38, sc=True),
               fill=_MERAH, anchor="la")
        return rect, _a3_klaim(d, data)
    if model == "C3c":
        rect = (56, 198, 520, 340)
        _plakat(frame, rect)
        d = ImageDraw.Draw(frame)
        d.rectangle([56, 198, 520, 252], fill=_MERAH)
        d.text((84, 208), str(data["tanggal"]), font=_font(34, sc=True),
               fill=(246, 239, 222), anchor="la")
        d.text((84, 268), str(data.get("peristiwa", "")),
               font=_font(30), fill=_TINTA, anchor="la")
        if data.get("jarak"):
            d.text((84, 306), str(data["jarak"]), font=_font(25),
                   fill=_TINTA, anchor="la")
        return rect, []
    if model == "POHON":
        # fullscreen; isi dari data/pohon-mongol.json (pohon_keluarga.py)
        try:
            from mapstyle.pohon_keluarga import render_pohon
        except ImportError:
            from pohon_keluarga import render_pohon
        gambar, galat = render_pohon(data["keadaan"], data.get("berkas"))
        frame.paste(gambar, (0, 0))
        return (0, 0, 1920, 1080), galat
    return None, ["model panel data sheet tidak dikenal: %r "
                  "(terkunci T3/P3/A3/C3c)" % (model,)]
