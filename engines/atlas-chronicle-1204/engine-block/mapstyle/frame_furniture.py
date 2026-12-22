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
LEGEND_BORDER = dict(warna=(62, 44, 28), tebal_px=3, sudut="tajam",
                     pattern="polos-persegi-tajam-3px")
# Border legend/inset SEMULA polos persegi tajam 3px (62,44,28),
# TANPA floral (Skipper 2026-12-22 22:07 "Tidak jadi. Legend seperti
# semula. Tanpa floral border" membatalkan floral 21:52/22:02).
INSET_BORDER = dict(LEGEND_BORDER)   # sama persis dengan legend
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
    """Border legend+inset semula: persegi tajam polos 3px (62,44,28),
    tanpa floral/pattern/sobek (Skipper 2026-12-22 22:07)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(img)
    d.rectangle(rect, outline=LEGEND_BORDER["warna"],
                width=max(1, round(LEGEND_BORDER["tebal_px"] * skala)))
    return rect

def draw_legend_panel(img, inset, tinggi=173, skala=1.0):
    """Panel legend kosong: parchment + border polos persis inset.
    Isi simbol oleh pemanggil; entri Shield DILARANG (21:52), ikon
    event city cakram kastel tanpa ring, ikon river kurva mulus."""
    from PIL import ImageDraw
    r = legend_rect(inset, tinggi, skala)
    d = ImageDraw.Draw(img)
    d.rectangle(r, fill=PARCHMENT)
    draw_plain_border(img, r, skala)
    return r

def draw_inset_border(img, rect, skala=1.0):
    """Border inset polos sama dengan legend semula (22:07, tanpa floral)."""
    return draw_plain_border(img, rect, skala)
