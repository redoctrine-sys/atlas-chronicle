"""frame_furniture.py - furniture frame TERKUNCI ep2+ (Skipper 2026-12-22 21:26 "Oke lock").

Border A sobekan plat buku (plat ikut tersobek, fill luar putih murni karena
YouTube tidak support alpha, outline edge gradasi lembut 8px dalam/5px luar
peak alpha 0.52 tinta (116,84,50), tanpa line/wash tepi terpisah) semua level
map; inset pojok kanan atas 272x154 px/1080p (80% dari 340x192, satu faktor
skala) jarak 32 px dari tepi dalam border, parent map asli, parchment bukan
putih; legend B ringkas kontekstual (hanya simbol dipakai shot) tepat di
bawah inset jarak 20 px, lebar persis inset, border persis inset (persegi
tajam (62,44,28) 3 px), parchment persis inset solid (237,208,159);
timeline bar TIDAK ADA (dihapus Skipper 21:19). Subtitle A font 24
(21:35) dasar y=1032. World B parchment olive TANPA legend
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
LEGEND_BORDER = dict(warna=(62, 44, 28), tebal_px=3, sudut="floral")  # floral plat buku TERKUNCI Skipper 2026-12-22 21:52 "border legend dan border inset nanti pakai floral juga", menggantikan persegi tajam
INSET_BORDER = dict(warna=(62, 44, 28), tebal_px=3, sudut="floral")   # sama dengan legend
LEGEND_TANPA_SHIELD = True   # Skipper 21:52: keterangan shield tidak perlu di legend, shield terbaca dari nama negara
EVENT_KOTA_RING = None       # Skipper 21:52: ring kota penting dihapus, logo kastel cakram merah saja tanpa ring
SUNGAI_CURVE = "chaikin"     # Skipper 21:52: river bukan poligon tajam tapi curve, termasuk ikon legend
PARCHMENT = (237, 208, 159)          # persis inset, solid
TIMELINE_BAR = None                  # dihapus, jangan digambar
SUBTITLE_Y_BAWAH = 1032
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

def draw_floral_border(img, rect, skala=1.0):
    """Border floral plat buku legend+inset (TERKUNCI 2026-12-22 21:52):
    garis ganda sepia/emas + motif simpul kecil sepanjang tepi +
    ornamen sudut, sekeluarga border frame. Menggantikan persegi tajam."""
    from PIL import ImageDraw
    x0, y0, x1, y1 = rect
    d = ImageDraw.Draw(img)
    gold, red = (176, 138, 62), (168, 52, 42)
    d.rectangle(rect, outline=LEGEND_BORDER["warna"],
                width=max(1, round(LEGEND_BORDER["tebal_px"] * skala)))
    m = max(4, round(7 * skala))
    d.rectangle([x0 + m, y0 + m, x1 - m, y1 - m], outline=gold,
                width=max(1, round(2 * skala)))
    def motif(cx, cy):
        r = max(2, round(4 * skala))
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=gold,
                  width=max(1, round(2 * skala)))
        d.ellipse([cx - 1, cy - 1, cx + 1, cy + 1], fill=gold)
    step = max(14, round(26 * skala)); off = max(8, round(14 * skala))
    x = x0 + off + step // 3
    while x < x1 - off:
        motif(x, y0 + off); motif(x, y1 - off); x += step
    y = y0 + off + step // 3
    while y < y1 - off:
        motif(x0 + off, y); motif(x1 - off, y); y += step
    for cx, cy in ((x0 + off, y0 + off), (x1 - off, y0 + off),
                   (x0 + off, y1 - off), (x1 - off, y1 - off)):
        r = max(3, round(7 * skala))
        d.ellipse([cx - r, cy - r, cx + r, cy + r],
                  outline=LEGEND_BORDER["warna"], width=max(1, round(2 * skala)))
        d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=red)
    return rect

def draw_legend_panel(img, inset, tinggi=173, skala=1.0):
    """Panel legend kosong: parchment + border floral persis inset.
    Isi simbol oleh pemanggil; entri Shield DILARANG (21:52), ikon
    event city cakram kastel tanpa ring, ikon river kurva mulus."""
    from PIL import ImageDraw
    r = legend_rect(inset, tinggi, skala)
    d = ImageDraw.Draw(img)
    d.rectangle(r, fill=PARCHMENT)
    draw_floral_border(img, r, skala)
    return r

def draw_inset_border(img, rect, skala=1.0):
    """Border inset floral sama dengan legend (TERKUNCI 21:52)."""
    return draw_floral_border(img, rect, skala)
