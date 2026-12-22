"""frame_furniture.py - furniture frame TERKUNCI ep2+ (Skipper 2026-12-22 21:26 "Oke lock").

Border A sobekan plat buku (plat ikut tersobek, fill luar putih murni karena
YouTube tidak support alpha, outline edge gradasi lembut 8px dalam/5px luar
peak alpha 0.52 tinta (116,84,50), tanpa line/wash tepi terpisah) semua level
map; inset pojok kanan atas 272x154 px/1080p (80% dari 340x192, satu faktor
skala) jarak 32 px dari tepi dalam border, parent map asli, parchment bukan
putih; legend B ringkas kontekstual (hanya simbol dipakai shot) tepat di
bawah inset jarak 20 px, lebar persis inset 272 px semua level
termasuk region; tinggi region 100->112 px ke bawah (koreksi
Skipper 22:34 "Ke bawahnya. Bukan sampingnya", lebar 304 dibatalkan)
supaya logo baris bawah tidak nempel border bawah, border sama seperti box
subtitle (Skipper 22:08-22:10: bukan floral, bukan polos tajam — plakat
perkamen sudut membulat radius 8, garis luar sepia (116,84,50) 2 px,
garis dalam inset 4 px radius 6 alpha 140, gradasi krem, bayangan
lembut); inset SAMA plakat subtitle juga (Skipper 22:24 inset
region=world, border sama legend/subtitle; bukan polos tajam lagi);
region inset parent=world, legend region di bawahnya;
timeline bar TIDAK ADA (dihapus Skipper 21:19). Judul atas region
TERKUNCI Skipper 22:41: "Act {babak}. {Arc}: {Nama blok}" di plakat
atas-kiri (contoh Act 2. Baghdad: The Fall of Baghdad). Subtitle A font 24
(21:35) dasar y=1029 (dinaikkan 3 px Skipper 22:02). World B parchment olive TANPA legend
(21:33 "B. Tapi tanpa legend", 21:34 "Oke"); legend level lain tetap.
Geometri di sini acuan 1920x1080; skala proporsional untuk resolusi lain.
"""
MODEL = "sobekan-plat-buku-A-inset272-legend-sama-tanpa-timeline"
BORDER_FILL_LUAR = (255, 255, 255)
EDGE_GRADASI = dict(dalam_px=8, luar_px=5, peak_alpha=0.52, tinta=(116, 84, 50))
INSET_W, INSET_H = 272, 154          # 80% dari 340x192, satu faktor skala
INSET_JARAK_BORDER = 32              # px dari tepi dalam border kanan+atas
LEGEND_JARAK_INSET = 20
LEGEND_W = INSET_W                   # lebar persis inset, kedua tepi sejajar
REGION_LEGEND_W = LEGEND_W          # lebar region tetap 272 persis inset (koreksi 22:34 bukan sampingnya)
LEGEND_BORDER = dict(warna=(116, 84, 50), tebal_px=2, sudut="membulat",
                     radius_px=8, garis_dalam_inset_px=4,
                     garis_dalam_radius_px=6, garis_dalam_alpha=140,
                     pattern="plakat-subtitle-radius8-garis-ganda-sepia")
# Border legend SAMA SEPERTI BOX SUBTITLE (Skipper 2026-12-22 22:08
# "Buat bordernya mirip subtitle border", ditegaskan 22:10 "sama
# seperti box subtitle?"): plakat perkamen sudut membulat radius 8,
# garis luar sepia 2px, garis dalam inset 4 radius 6 alpha 140,
# gradasi krem (250,242,222)->(232,214,178), bayangan lembut.
# Bukan floral (dibatalkan 22:07), bukan polos persegi tajam.
# Inset SAMA plakat subtitle (Skipper 2026-12-22 22:24 "Di map
# region berikan inset map world. Bordernya sama dengan border
# legend dan subtitle"): satu bahasa furniture legend/subtitle/inset.
INSET_BORDER = dict(LEGEND_BORDER)
# Parent inset per level: region=world (22:24), tactical=region,
# war=tactical asli, micro=war. World tanpa inset/legend.
INSET_PARENT = {"region": "world", "tactical": "region",
                "war": "tactical", "micro": "war"}
REGION_LEGEND_TINGGI_ACUAN = 112  # 100->112 ke bawah (koreksi Skipper
# 22:34 bukan sampingnya); stack inset+legend region y80..366,
# shield di bawahnya (atas y372) tidak tertutup
LEGEND_TANPA_SHIELD = True   # Skipper 21:52: keterangan shield tidak perlu di legend, shield terbaca dari nama negara
EVENT_KOTA_RING = None       # Skipper 21:52: ring kota penting dihapus, logo kastel cakram merah saja tanpa ring
SUNGAI_CURVE = "chaikin"     # Skipper 21:52: river bukan poligon tajam tapi curve, termasuk ikon legend
PARCHMENT = (237, 208, 159)          # persis inset, solid
TIMELINE_BAR = None                  # dihapus, jangan digambar
SUBTITLE_Y_BAWAH = 1029  # dinaikkan 3 px dari 1032 (Skipper 22:02)
SUBTITLE_FONT_PX_1080P = 24
WORLD_MODEL = "B-parchment-olive-tanpa-legend"
WORLD_LEGEND = None  # world tanpa legend; level lain legend B tetap

def inset_rect(frame_w=1920, border_tepi_dalam_x=None, border_tepi_dalam_y=0, skala=1.0):
    """Rect inset (x0,y0,x1,y1): tepi kanan 32px dari tepi dalam border."""
    w, h = round(INSET_W*skala), round(INSET_H*skala)
    kanan = (border_tepi_dalam_x if border_tepi_dalam_x is not None else frame_w) - round(INSET_JARAK_BORDER*skala)
    atas = border_tepi_dalam_y + round(INSET_JARAK_BORDER*skala)
    return (kanan-w, atas, kanan, atas+h)

def legend_rect(inset, tinggi=None, skala=1.0, level=None):
    """Rect legend: lebar persis inset 272px kedua tepi sejajar
    (region juga, koreksi 22:34 bukan sampingnya), 20px di bawah
    dasar inset. Region: tinggi acuan 112px ke bawah bila tinggi
    tidak dinyatakan pemanggil."""
    x0, _y0, x1, y1 = inset
    if level == "region" and tinggi is None:
        tinggi = REGION_LEGEND_TINGGI_ACUAN
    if tinggi is None:
        tinggi = 173
    atas = y1 + round(LEGEND_JARAK_INSET*skala)
    return (x0, atas, x1, atas + round(tinggi*skala))

def draw_plain_border(img, rect, skala=1.0):
    """Border polos persegi tajam lama. TIDAK dipakai legend (22:10)
    maupun inset (22:24) lagi; dipertahankan hanya untuk kompatibilitas."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(img)
    d.rectangle(rect, outline=INSET_BORDER["warna"],
                width=max(1, round(INSET_BORDER["tebal_px"] * skala)))
    return rect

def draw_subtitle_style_panel(img, rect, skala=1.0):
    """Panel plakat persis box subtitle (subtitle_plakat.py): bayangan
    lembut offset 4 blur 4 alpha 100, gradasi krem vertikal
    (250,242,222)->(232,214,178) alpha 238 dipotong sudut membulat
    radius 8, garis luar sepia (116,84,50) 2px, garis dalam inset 4px
    radius 6 alpha 140. Digambar di tempat pada img (RGB/RGBA)."""
    from PIL import Image, ImageDraw, ImageFilter
    x0, y0, x1, y1 = [float(v) for v in rect]
    ss = 2
    W, H = img.size
    ov = Image.new("RGBA", (W * ss, H * ss), (0, 0, 0, 0))
    X0, Y0, X1, Y1 = x0 * ss, y0 * ss, x1 * ss, y1 * ss
    radius = LEGEND_BORDER["radius_px"] * skala * ss
    shadow = Image.new("RGBA", ov.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(
        [X0, Y0 + 4 * skala * ss, X1, Y1 + 4 * skala * ss],
        radius=radius, fill=(60, 40, 20, 100))
    ov.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(4 * skala * ss)))
    grad = Image.new("RGBA", ov.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    top, bot = (250, 242, 222), (232, 214, 178)
    for yy in range(int(Y0), int(Y1) + 1):
        t = (yy - Y0) / max(1.0, Y1 - Y0)
        c = tuple(round(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        gd.line([(X0, yy), (X1, yy)], fill=c + (238,))
    mask = Image.new("L", ov.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([X0, Y0, X1, Y1], radius=radius, fill=255)
    ov.paste(grad, (0, 0), mask)
    d = ImageDraw.Draw(ov)
    d.rounded_rectangle([X0, Y0, X1, Y1], radius=radius,
                        outline=LEGEND_BORDER["warna"] + (255,),
                        width=max(1, round(LEGEND_BORDER["tebal_px"] * skala * ss)))
    inset = LEGEND_BORDER["garis_dalam_inset_px"] * skala * ss
    d.rounded_rectangle([X0 + inset, Y0 + inset, X1 - inset, Y1 - inset],
                        radius=LEGEND_BORDER["garis_dalam_radius_px"] * skala * ss,
                        outline=LEGEND_BORDER["warna"] + (LEGEND_BORDER["garis_dalam_alpha"],),
                        width=max(1, round(skala * ss)))
    ov = ov.resize((W, H), Image.LANCZOS)
    base = img.convert("RGBA")
    base.alpha_composite(ov)
    img.paste(base.convert(img.mode) if img.mode in ("RGB", "RGBA") else base.convert("RGB"), (0, 0))
    return rect

def draw_legend_panel(img, inset, tinggi=None, skala=1.0, level=None):
    """Panel legend kosong: plakat sama seperti box subtitle (22:10),
    lebar persis inset 272px, region tinggi acuan 112px (22:34). Isi simbol oleh pemanggil; entri Shield
    DILARANG (21:52), ikon event city cakram kastel tanpa ring,
    ikon river kurva mulus."""
    r = legend_rect(inset, tinggi, skala, level=level)
    draw_subtitle_style_panel(img, r, skala)
    return r

def draw_inset_border(img, rect, skala=1.0):
    """Garis border inset SAMA seperti legend/subtitle (22:24):
    garis luar sepia (116,84,50) 2px sudut membulat radius 8 +
    garis dalam inset 4px radius 6 alpha 140, digambar di atas
    tepi map inset yang sudah ditempel."""
    from PIL import Image, ImageDraw
    x0, y0, x1, y1 = rect
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.rounded_rectangle(rect, radius=round(8 * skala),
                        outline=(116, 84, 50, 255),
                        width=max(1, round(2 * skala)))
    i = round(4 * skala)
    d.rounded_rectangle([x0 + i, y0 + i, x1 - i, y1 - i],
                        radius=round(6 * skala),
                        outline=(116, 84, 50, 140),
                        width=max(1, round(skala)))
    base = img.convert("RGBA")
    base.alpha_composite(ov)
    img.paste(base.convert(img.mode) if img.mode in ("RGB", "RGBA")
              else base.convert("RGB"), (0, 0))
    return rect

def draw_inset_panel(img, rect, map_img, skala=1.0):
    """Panel inset lengkap: plakat subtitle (gradasi krem, bayangan
    lembut) + map parent dipotong sudut membulat di dalamnya +
    border plakat di atas tepi map. Region: map_img=world B
    parchment olive (22:24). Kotak wilayah/tab label oleh pemanggil."""
    from PIL import Image, ImageDraw
    draw_subtitle_style_panel(img, rect, skala)
    x0, y0, x1, y1 = rect
    pad = round(7 * skala)
    inner = (x0 + pad, y0 + pad, x1 - pad, y1 - pad)
    mw, mh = inner[2] - inner[0], inner[3] - inner[1]
    m = map_img.convert("RGB").resize((mw, mh), Image.LANCZOS)
    mask = Image.new("L", (mw, mh), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [0, 0, mw - 1, mh - 1], radius=round(5 * skala), fill=255)
    img.paste(m, (inner[0], inner[1]), mask)
    draw_inset_border(img, rect, skala)
    return rect


# Judul atas region TERKUNCI (Skipper 2026-12-22 22:41): di bagian atas
# region map ada babak, arc, dan nama blok. Aturan nama persis:
# "Act {nomor babak}. {Arc}: {Nama blok}" — contoh terkunci
# "Act 2. Baghdad: The Fall of Baghdad". Nomor babak angka Arab,
# Arc = benang/keluarga cerita blok itu, Nama blok = gerakan/peristiwa
# spesifik blok itu; tanpa nomor blok, tanpa rentang tahun, tanpa
# judul babak puitis di judul atas ini (judul babak tetap di selingan
# jeda napas). Kapitalisasi nama tampil apa adanya dari data, jangan
# title-case otomatis (nama orang/tempat bisa rusak).
JUDUL_ATAS_REGION_MODEL = "act-arc-blok-plakat-atas-kiri"
JUDUL_ATAS_REGION_FORMAT = "Act {babak}. {arc}: {blok}"
JUDUL_ATAS_REGION_X = 88
JUDUL_ATAS_REGION_Y = 36
JUDUL_ATAS_REGION_TINGGI = 64
JUDUL_ATAS_REGION_FONT_PX = 34
JUDUL_ATAS_REGION_FONT_MIN_PX = 24
JUDUL_ATAS_REGION_PADDING_X = 32
JUDUL_ATAS_REGION_KANAN_MAKS = 1528  # 32px sebelum inset x1560

def judul_atas_region(babak, arc, blok):
    """Teks judul atas region menurut aturan nama terkunci 22:41."""
    if not isinstance(babak, int) or isinstance(babak, bool) or babak < 1:
        raise ValueError("babak judul atas wajib bilangan bulat >= 1")
    arc = str(arc).strip()
    blok = str(blok).strip()
    if not arc or not blok or "\n" in arc or "\n" in blok:
        raise ValueError("arc dan nama blok judul atas wajib satu baris terisi")
    return JUDUL_ATAS_REGION_FORMAT.format(babak=babak, arc=arc, blok=blok)

def draw_judul_atas_region(img, babak, arc, blok, skala=1.0):
    """Plakat judul atas region: bahasa plakat subtitle/legend/inset,
    atas-kiri x88 y36 tinggi64/1080p, lebar mengikuti teks + padding
    32px tiap sisi, font AlegreyaSC-Bold 34px (menyusut hanya sampai
    24px bila nama panjang; lebih panjang dari itu = data harus
    dipendekkan, bukan font dikecilkan lagi). Tepi kanan tidak boleh
    masuk zona inset (maks x1528/1080p)."""
    import os
    from PIL import ImageDraw, ImageFont
    teks = judul_atas_region(babak, arc, blok)
    font_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                             "fonts", "AlegreyaSC-Bold.ttf")
    d = ImageDraw.Draw(img)
    maks_lebar = (JUDUL_ATAS_REGION_KANAN_MAKS - JUDUL_ATAS_REGION_X
                  - 2 * JUDUL_ATAS_REGION_PADDING_X) * skala
    ukuran = JUDUL_ATAS_REGION_FONT_PX
    while ukuran > JUDUL_ATAS_REGION_FONT_MIN_PX:
        font = ImageFont.truetype(font_path, round(ukuran * skala))
        if d.textlength(teks, font=font) <= maks_lebar:
            break
        ukuran -= 1
    font = ImageFont.truetype(font_path, round(ukuran * skala))
    lebar_teks = d.textlength(teks, font=font)
    if lebar_teks > maks_lebar:
        raise ValueError("judul atas region terlalu panjang: %r" % teks)
    x0 = round(JUDUL_ATAS_REGION_X * skala)
    y0 = round(JUDUL_ATAS_REGION_Y * skala)
    x1 = round(x0 + lebar_teks + 2 * JUDUL_ATAS_REGION_PADDING_X * skala)
    y1 = round(y0 + JUDUL_ATAS_REGION_TINGGI * skala)
    rect = (x0, y0, x1, y1)
    draw_subtitle_style_panel(img, rect, skala)
    d = ImageDraw.Draw(img)
    d.text(((x0 + x1) / 2, (y0 + y1) / 2 + 1 * skala), teks,
           font=font, fill=(58, 40, 24), anchor="mm")
    return rect
