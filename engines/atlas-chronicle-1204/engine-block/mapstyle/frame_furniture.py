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
TERKUNCI Skipper 22:41, diubah 22:49-22:53 (tiga perubahan),
lalu 23:29-23:30 skala lebih kecil 10% dan diletakkan mengikuti
border supaya tidak bertumbukan dengan border floral peta:
"Act {babak}. {Arc}: {Nama blok} ({tahun})" di CENTER atas,
skala 0,90 menyeluruh (font 31, tinggi 92, padding 81/1080p),
y0=62 di bawah tepi dalam border floral atas (~y56 terukur),
ornamen+teks+garis utuh di dalam area peta; prolog/epilog
"Prologue: {blok} ({tahun})" / "Epilogue: {blok} ({tahun})".
Contoh Act 2. Baghdad: The Fall of Baghdad (1258) — tahun dari
data, tanggal ditulis jujur. Font legend + inset SAMA dengan font subtitle
(Alegreya), ukuran disesuaikan: legend judul Bold 19, label Medium
18, tab inset Bold 15, subtitle Regular 24 (22:53). Subtitle A font 24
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
# Font legend + inset SAMA dengan font subtitle (Skipper 22:53
# "font dari legend dan inset samakan dengan font subtitle. Tapi
# sizenya sesuaikan"): keluarga Alegreya (subtitle Regular 24px),
# ukuran/weight disesuaikan konteks furniture, bukan 24 semua.
FURNITURE_FONT_FAMILY = "Alegreya"
FURNITURE_FONT_FILE = "Alegreya-VF.ttf"
LEGEND_TITLE_FONT_PX = 19   # Alegreya Bold
LEGEND_LABEL_FONT_PX = 18   # Alegreya Medium
INSET_TAB_FONT_PX = 15      # Alegreya Bold

def furniture_font(size_px, skala=1.0, weight="Regular"):
    """Font furniture Alegreya, keluarga yang sama dengan subtitle
    (22:53). weight: Regular|Medium|Bold|ExtraBold|Black (VF)."""
    import os
    from PIL import ImageFont
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "fonts", FURNITURE_FONT_FILE)
    font = ImageFont.truetype(path, max(1, round(size_px * skala)))
    try:
        font.set_variation_by_name(weight)
    except Exception:
        pass
    return font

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
    # Ekor bayangan blur tidak boleh melukis di luar rect+12px
    # (bukti anti-bercak furniture 2026-12-23: diff dengan vs tanpa
    # furniture = 0 di luar rect+12; ekor alpha sangat tipis).
    _m = round(12 * skala)
    _clip = Image.new("L", (W, H), 0)
    ImageDraw.Draw(_clip).rectangle(
        [x0 - _m, y0 - _m, x1 + _m, y1 + _m], fill=255)
    _a = ov.getchannel("A")
    ov.putalpha(Image.composite(_a, Image.new("L", (W, H), 0), _clip))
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


# Judul atas region TERKUNCI (Skipper 2026-12-22 22:41), diubah
# 22:49-22:53 tiga perubahan (tahun, border ornamental center, font
# legend/inset Alegreya), lalu 23:02 border diganti divider acanthus
# referensi Skipper, lalu 23:06 "Bagian bawah sisakan garis aja.
# Bagian atas seperti itu": ornamen simetris sepia-emas di ATAS teks
# persis seperti semula, BAWAH hanya garis lurus divider (ornamen/
# cermin bawah dihapus), tanpa border samping/panel persegi.
# Lalu 23:29-23:30 dua perintah: judul scale lebih kecil 10% dan
# letakkan judul mengikuti border agar tidak bertumbukan dengan
# border peta. Di frame region2000-sea-sungai-war ornamen judul
# lama (y8) bertumbukan border floral atas; tepi dalam border
# floral atas terukur ~y56/1080p (garis dalam di bawah pita
# floral y~15-55), jadi judul skala 0,90 menyeluruh digeser ke
# y0=62 (6 px di bawah tepi dalam border): ornamen y62..105,
# pusat teks y~126, garis bawah y~148, rect 62..154 — utuh di
# dalam area peta, tidak menyentuh border. Center tetap x960,
# tepi kanan maks x1528 (32 px sebelum inset x1560). Zona judul
# keep-out label peta: label kota/sungai di rect judul digeser
# ke bawah garis (produksi), bukan ditimpa judul.
# Aset ornamen digenerate sekali (original, bukan salinan gambar
# referensi) di assets/divider-acanthus-sepia.png; teks + posisi
# dirakit code supaya berulang persis tiap blok.
# Aturan nama persis: "Act {nomor babak}. {Arc}: {Nama blok} ({tahun})"
# — contoh "Act 2. Baghdad: The Fall of Baghdad (1258)". Tahun =
# tahun peristiwa blok itu dari data (tanggal ditulis jujur; contoh
# perintah 1293 tidak dipakai untuk Baghdad karena Baghdad jatuh
# 1258). Nomor babak angka Arab, Arc = benang/keluarga cerita blok,
# Nama blok = gerakan/peristiwa spesifik; tanpa nomor blok, tanpa
# rentang tahun, tanpa judul babak puitis. Kapitalisasi apa adanya.
# Prolog/epilog tanpa Act/arc: "Prologue: {Nama blok} ({tahun})" /
# "Epilogue: {Nama blok} ({tahun})" (dicatat 23:29-23:30).
JUDUL_ATAS_REGION_MODEL = "act-arc-blok-tahun-divider-acanthus-atas-ditinggikan-garis-bawah-center-skala90-bawah-border"
JUDUL_ATAS_REGION_FORMAT = "Act {babak}. {arc}: {blok} ({tahun})"
JUDUL_ATAS_PROLOG_FORMAT = "Prologue: {blok} ({tahun})"
JUDUL_ATAS_EPILOG_FORMAT = "Epilogue: {blok} ({tahun})"
JUDUL_ATAS_REGION_SKALA = 0.90        # 10% lebih kecil (Skipper 23:29)
JUDUL_BORDER_ATAS_TEPI_DALAM_Y = 56   # tepi dalam border floral atas, terukur frame region2000
JUDUL_ATAS_REGION_Y = 62              # di bawah tepi dalam border (bukan y8 lama yang bertumbukan)
JUDUL_ATAS_REGION_TINGGI = 108        # ornamen ditinggikan (Skipper 2026-12-23 00:01, konsul Opus)
JUDUL_ATAS_REGION_FONT_PX = 31        # 34 * 0,90
JUDUL_ATAS_REGION_FONT_MIN_PX = 22    # 24 * 0,90
JUDUL_ATAS_REGION_PADDING_X = 81      # 90 * 0,90, divider lebih lebar dari teks
JUDUL_ATAS_REGION_KANAN_MAKS = 1528  # 32px sebelum inset x1560
JUDUL_ORNAMEN_TINGGI = 58             # 43 gepeng -> 58, aspek aset dijaga
JUDUL_PUSAT_TEKS_DY = 79              # ikut ornamen ditinggikan
JUDUL_TEKS_DY = 79.9
JUDUL_GARIS_DY = 102.4
JUDUL_ATAS_REGION_BORDER = "divider-acanthus-atas-garis-bawah-referensi"
JUDUL_ATAS_REGION_POSISI = "center-atas-bawah-border"

def judul_atas_region(babak, arc, blok, tahun):
    """Teks judul atas region: Act {babak}. {arc}: {blok} ({tahun})."""
    if not isinstance(babak, int) or isinstance(babak, bool) or babak < 1:
        raise ValueError("babak judul atas wajib bilangan bulat >= 1")
    if not isinstance(tahun, int) or isinstance(tahun, bool) or tahun < 1:
        raise ValueError("tahun judul atas wajib bilangan bulat >= 1")
    arc = str(arc).strip()
    blok = str(blok).strip()
    if not arc or not blok or "\n" in arc or "\n" in blok:
        raise ValueError("arc dan nama blok judul atas wajib satu baris terisi")
    return JUDUL_ATAS_REGION_FORMAT.format(
        babak=babak, arc=arc, blok=blok, tahun=tahun)

def judul_atas_prolog_epilog(jenis, blok, tahun):
    """Teks judul atas prolog/epilog: Prologue/Epilogue: {blok} ({tahun}),
    tanpa Act dan tanpa arc."""
    if jenis not in ("Prologue", "Epilogue"):
        raise ValueError("jenis judul atas wajib Prologue atau Epilogue")
    if not isinstance(tahun, int) or isinstance(tahun, bool) or tahun < 1:
        raise ValueError("tahun judul atas wajib bilangan bulat >= 1")
    blok = str(blok).strip()
    if not blok or "\n" in blok:
        raise ValueError("nama blok judul atas wajib satu baris terisi")
    fmt = (JUDUL_ATAS_PROLOG_FORMAT if jenis == "Prologue"
           else JUDUL_ATAS_EPILOG_FORMAT)
    return fmt.format(blok=blok, tahun=tahun)

def _daun(d, cx, cy, panjang, lebar, sudut_deg, ink):
    import math
    a = math.radians(sudut_deg)
    ux, uy = math.cos(a), math.sin(a)
    vx, vy = -uy, ux
    pts = []
    for t in [i / 12 for i in range(13)]:
        w = lebar * math.sin(math.pi * t) ** 0.8
        pts.append((cx + ux * panjang * t + vx * w,
                    cy + uy * panjang * t + vy * w))
    for t in [i / 12 for i in range(12, -1, -1)]:
        w = lebar * math.sin(math.pi * t) ** 0.8
        pts.append((cx + ux * panjang * t - vx * w,
                    cy + uy * panjang * t - vy * w))
    d.polygon(pts, fill=ink)

def _scroll_sudut(d, x, y, sx, sy, skala, ink):
    """Scroll acanthus satu sudut: spiral + sulur sepanjang dua tepi
    + daun-daun kecil, meniru bahasa border referensi Skipper."""
    import math
    # spiral utama di sudut
    cx, cy = x + sx * 26 * skala, y + sy * 22 * skala
    pts = []
    for i in range(61):
        t = i / 60
        ang = t * math.pi * 4.2
        r = (15 - 11 * t) * skala
        pts.append((cx + sx * r * math.cos(ang),
                    cy + sy * r * math.sin(ang) * 0.78))
    d.line(pts, fill=ink, width=max(1, round(2.2 * skala)), joint="curve")
    # sulur horizontal + vertikal menjauhi sudut, bergelombang
    for arah in ("h", "v"):
        pts = []
        for i in range(41):
            t = i / 40
            gel = math.sin(t * math.pi * 2.4) * 5 * skala * (1 - t * 0.5)
            if arah == "h":
                pts.append((x + sx * (14 + 52 * t) * skala,
                            y + sy * 13 * skala + sy * gel))
            else:
                pts.append((x + sx * 13 * skala + sx * gel,
                            y + sy * (12 + 30 * t) * skala))
        d.line(pts, fill=ink, width=max(1, round(2 * skala)), joint="curve")
    # daun acanthus
    _daun(d, x + sx * 30 * skala, y + sy * 10 * skala,
          20 * skala, 5.5 * skala, 0 if sx > 0 else 180, ink)
    _daun(d, x + sx * 10 * skala, y + sy * 26 * skala,
          15 * skala, 5 * skala, 90 if sy > 0 else -90, ink)
    _daun(d, x + sx * 44 * skala, y + sy * 18 * skala,
          14 * skala, 4.5 * skala, (35 if sx > 0 else 145) * sy, ink)
    d.ellipse([cx - 2.5 * skala, cy - 2.5 * skala,
               cx + 2.5 * skala, cy + 2.5 * skala], fill=ink)

def _ornamen_tengah(d, cx, cy, skala, ink):
    """Ornamen kunci kecil tengah tepi (referensi: kunci di tengah
    atas+bawah frame): diamond + lingkaran + dua gigi."""
    s = skala
    d.polygon([(cx, cy - 11 * s), (cx + 8 * s, cy), (cx, cy + 11 * s),
               (cx - 8 * s, cy)], outline=ink, width=max(1, round(2 * s)))
    d.ellipse([cx - 3 * s, cy - 3 * s, cx + 3 * s, cy + 3 * s], fill=ink)
    for dx in (-16, 16):
        d.line([(cx + dx * s - 5 * s, cy), (cx + dx * s + 5 * s, cy)],
               fill=ink, width=max(1, round(2 * s)))
        d.ellipse([cx + dx * s - 2 * s, cy - 2 * s,
                   cx + dx * s + 2 * s, cy + 2 * s], fill=ink)

def draw_divider_title_panel(img, rect, skala=1.0):
    """Border judul divider acanthus referensi Skipper 23:02,
    diubah 23:06: ornamen simetris sepia-emas di atas teks persis
    seperti semula, bagian bawah hanya garis lurus divider
    (ornamen/cermin bawah dihapus), tanpa border samping dan tanpa
    panel persegi. Halo krem lembut hanya di belakang baris teks
    supaya terbaca di atas peta. Aset sekali generate
    (assets/divider-acanthus-sepia.png), rakit code."""
    import os
    from PIL import Image, ImageDraw, ImageFilter
    x0, y0, x1, y1 = rect
    lebar = x1 - x0
    # pusat teks 79px/1080p dari tepi atas rect (70 * skala judul
    # 0,90, Skipper 23:29), bukan tengah rect
    pusat_teks_y = y0 + JUDUL_PUSAT_TEKS_DY * skala
    halo = Image.new("RGBA", img.size, (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    hh = 41.4 * skala  # 46 * 0,90
    hd.rounded_rectangle(
        [x0 + 54 * skala, pusat_teks_y - hh / 2,
         x1 - 54 * skala, pusat_teks_y + hh / 2],
        radius=hh / 2, fill=(246, 236, 210, 95))
    halo = halo.filter(ImageFilter.GaussianBlur(9 * skala))
    # Ekor halo blur tidak melukis di luar rect judul+12px (bukti
    # anti-bercak furniture 2026-12-23: sisa 1 baris y183).
    _m = round(12 * skala)
    _clip = Image.new("L", img.size, 0)
    ImageDraw.Draw(_clip).rectangle(
        [x0 - _m, y0 - _m, x1 + _m, y1 + _m], fill=255)
    halo.putalpha(Image.composite(
        halo.getchannel("A"), Image.new("L", img.size, 0), _clip))
    base = img.convert("RGBA")
    base.alpha_composite(halo)
    aset = Image.open(os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "assets",
        "divider-acanthus-sepia.png")).convert("RGBA")
    # Ornamen atas DITINGGIKAN 43->58px/1080p, aspek aset DIJAGA
    # (Skipper 2026-12-23 00:01 "seperti di scale ke bawah"; konsul
    # Opus: resize non-uniform lama membuang rasio aset 1200x137).
    # Lebar ornamen = tinggi * W/H aset, di tengah; garis bawah
    # tetap selebar penuh rect. Horizontal/font/padding skala 0,90
    # tidak berubah, y0=62 tetap di bawah border peta.
    tinggi_orn = round(JUDUL_ORNAMEN_TINGGI * skala)
    lebar_orn = round(tinggi_orn * aset.size[0] / aset.size[1])
    orn = aset.resize((lebar_orn, tinggi_orn), Image.LANCZOS)
    base.alpha_composite(orn, (round(x0 + (lebar - lebar_orn) / 2),
                               round(y0)))
    # bawah: hanya garis lurus divider di y0+102,4px/1080p, rentang x mengikuti garis pada aset
    bd = ImageDraw.Draw(base)
    garis_y = y0 + JUDUL_GARIS_DY * skala
    bd.line([(x0 + lebar * 11 / 1200, garis_y),
             (x0 + lebar * 1188 / 1200, garis_y)],
            fill=(96, 71, 43, 255), width=max(1, round(1.8 * skala)))
    img.paste(base.convert(img.mode) if img.mode in ("RGB", "RGBA")
              else base.convert("RGB"), (0, 0))
    return rect

# nama lama dipertahankan sebagai alias
draw_ornamental_title_panel = draw_divider_title_panel

def draw_judul_atas_teks(img, teks, skala=1.0):
    """Judul atas CENTER skala 0,90 di bawah border floral
    (Skipper 23:29-23:30): border divider acanthus referensi
    23:02 diubah 23:06 (ornamen atas seperti semula, bawah hanya
    garis), y62 tinggi92/1080p di bawah tepi dalam border atas
    (~y56), lebar teks + padding81 tiap sisi, font
    AlegreyaSC-Bold 31px menyusut min22. Center x960, tepi kanan
    tidak masuk zona inset (maks x1528/1080p); zona judul adalah
    keep-out label peta di produksi."""
    import os
    from PIL import ImageDraw, ImageFont
    font_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                             "fonts", "AlegreyaSC-Bold.ttf")
    d = ImageDraw.Draw(img)
    pusat_x = img.size[0] / 2
    maks_lebar = 2 * (JUDUL_ATAS_REGION_KANAN_MAKS * skala - pusat_x) \
        - 2 * JUDUL_ATAS_REGION_PADDING_X * skala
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
    lebar = lebar_teks + 2 * JUDUL_ATAS_REGION_PADDING_X * skala
    x0 = round(pusat_x - lebar / 2)
    x1 = round(pusat_x + lebar / 2)
    y0 = round(JUDUL_ATAS_REGION_Y * skala)
    y1 = round(y0 + JUDUL_ATAS_REGION_TINGGI * skala)
    rect = (x0, y0, x1, y1)
    draw_divider_title_panel(img, rect, skala)
    d = ImageDraw.Draw(img)
    d.text(((x0 + x1) / 2, y0 + JUDUL_TEKS_DY * skala), teks,
           font=font, fill=(58, 40, 24), anchor="mm")
    return rect

def draw_judul_atas_region(img, babak, arc, blok, tahun, skala=1.0):
    """Judul atas Act {babak}. {arc}: {blok} ({tahun}), skala 0,90
    di bawah border (Skipper 23:29-23:30)."""
    return draw_judul_atas_teks(
        img, judul_atas_region(babak, arc, blok, tahun), skala)

def draw_judul_atas_prolog_epilog(img, jenis, blok, tahun, skala=1.0):
    """Judul atas Prologue/Epilogue: {blok} ({tahun}), skala 0,90
    di bawah border."""
    return draw_judul_atas_teks(
        img, judul_atas_prolog_epilog(jenis, blok, tahun), skala)


# Lima level terkunci (2026-12-22 23:09; micro 20 km + blok pasukan
# skala 0,70 Skipper 2026-12-23 10:33/10:34 menggantikan micro 10):
# tactical apply semua paket region; world/war/micro paket furniture sama.
LIMA_LEVEL_TERKUNCI = {
    "model": "lima-level-terkunci-region-final-tactical-apply-region",
    "zoom_km": {"region": 2000, "tactical": 1000, "war": 350, "micro": 20},
    "inset_parent": {"region": "world", "tactical": "region",
                     "war": "tactical", "micro": "war"},
    "world_legend_inset": False,
    "micro_20_denah_terkunci": True,
    "blok_pasukan_micro_skala": 0.7,
}

# Judul atas berlaku semua level; nama lama dipertahankan untuk gate/config.
judul_atas = judul_atas_region
draw_judul_atas = draw_judul_atas_region
