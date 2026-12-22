"""frame_furniture.py - furniture frame TERKUNCI ep2+ (Skipper 2026-12-22 21:26 "Oke lock").

Border A sobekan plat buku (plat ikut tersobek, fill luar putih murni karena
YouTube tidak support alpha, outline edge gradasi lembut 8px dalam/5px luar
peak alpha 0.52 tinta (116,84,50), tanpa line/wash tepi terpisah) semua level
map; inset pojok kanan atas 272x154 px/1080p (80% dari 340x192, satu faktor
skala) jarak 32 px dari tepi dalam border, parent map asli, parchment bukan
putih; legend B ringkas kontekstual (hanya simbol dipakai shot) tepat di
bawah inset jarak 20 px, lebar persis inset, border sama seperti box
subtitle (Skipper 22:08-22:10: bukan floral, bukan polos tajam — plakat
perkamen sudut membulat radius 8, garis luar sepia (116,84,50) 2 px,
garis dalam inset 4 px radius 6 alpha 140, gradasi krem, bayangan
lembut); inset tetap polos persegi tajam (62,44,28) 3 px parchment
solid (237,208,159);
timeline bar TIDAK ADA (dihapus Skipper 21:19). Subtitle A font 24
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
# Inset TIDAK diubah: tetap polos persegi tajam 3px (62,44,28).
INSET_BORDER = dict(warna=(62, 44, 28), tebal_px=3, sudut="tajam",
                    pattern="polos-persegi-tajam-3px")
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

def legend_rect(inset, tinggi=173, skala=1.0):
    """Rect legend: lebar persis inset, 20px di bawah dasar inset."""
    x0, _y0, x1, y1 = inset
    atas = y1 + round(LEGEND_JARAK_INSET*skala)
    return (x0, atas, x1, atas + round(tinggi*skala))

def draw_plain_border(img, rect, skala=1.0):
    """Border inset polos persegi tajam 3px (62,44,28), tanpa
    floral/pattern/sobek. Legend TIDAK memakai ini lagi (22:10)."""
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

def draw_legend_panel(img, inset, tinggi=173, skala=1.0):
    """Panel legend kosong: plakat sama seperti box subtitle (22:10),
    lebar persis inset. Isi simbol oleh pemanggil; entri Shield
    DILARANG (21:52), ikon event city cakram kastel tanpa ring,
    ikon river kurva mulus."""
    r = legend_rect(inset, tinggi, skala)
    draw_subtitle_style_panel(img, r, skala)
    return r

def draw_inset_border(img, rect, skala=1.0):
    """Border inset polos persegi tajam 3px (tidak diubah 22:10;
    yang jadi plakat subtitle hanya legend)."""
    return draw_plain_border(img, rect, skala)
