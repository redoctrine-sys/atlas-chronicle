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
LEGEND_BORDER = dict(warna=(62, 44, 28), tebal_px=3, sudut="floral",
                     pattern="rantai-simpul-daun-plat-buku-tanpa-sobek")
# Pattern legend/inset mirip border map plat buku (rantai simpul +
# daun + sulur sudut), tetapi persegi utuh TANPA efek sobek/gradasi
# sobekan (Skipper 2026-12-22 22:02). Sobekan hanya border frame map.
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

def draw_floral_border(img, rect, skala=1.0):
    """Border floral legend+inset mirip border map plat buku.

    Pattern = garis ganda sepia/emas + rantai medali simpul
    teranyam berseling daun + sulur acanthus di sudut, seperti
    border plat buku pada frame map. Bedanya tegas: legend/inset
    adalah persegi UTUH tanpa efek sobek, tanpa siluet robek, dan
    tanpa gradasi sobekan (Skipper 2026-12-22 22:02); sobekan hanya
    milik border frame map. Digambar supersample lalu diturunkan
    supaya kurva simpul/daun/sulur halus, bukan titik-titik kasar.
    """
    import math
    from PIL import Image, ImageDraw

    x0, y0, x1, y1 = [int(round(v)) for v in rect]
    w, h = x1 - x0 + 1, y1 - y0 + 1
    ss = 4
    ov = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    ink = LEGEND_BORDER["warna"] + (255,)
    gold = (166, 128, 58, 255)
    gold_pale = (205, 174, 105, 255)
    band = 19 * skala * ss

    def line(pts, fill=ink, width=1.0):
        d.line(pts, fill=fill, width=max(1, round(width * skala * ss)),
               joint="curve")

    def leaf(cx, cy, length, width_, angle, fill=gold_pale):
        """Daun runcing sepanjang angle (radian), urat tengah sepia."""
        pts = []
        for i in range(25):
            t = i / 24
            along = (t - 0.5) * length
            side = math.sin(math.pi * t) * width_ / 2
            pts.append((cx + along * math.cos(angle) - side * math.sin(angle),
                        cy + along * math.sin(angle) + side * math.cos(angle)))
        for i in range(24, -1, -1):
            t = i / 24
            along = (t - 0.5) * length
            side = -math.sin(math.pi * t) * width_ / 2
            pts.append((cx + along * math.cos(angle) - side * math.sin(angle),
                        cy + along * math.sin(angle) + side * math.cos(angle)))
        d.polygon(pts, fill=fill, outline=gold)
        line([(cx - length / 2 * math.cos(angle),
               cy - length / 2 * math.sin(angle)),
              (cx + length / 2 * math.cos(angle),
               cy + length / 2 * math.sin(angle))], fill=gold, width=0.7)

    def knot(cx, cy, horizontal=True):
        """Medali simpul teranyam: empat loop elips bersilangan."""
        rx = (8.2 if horizontal else 6.4) * skala * ss
        ry = (6.4 if horizontal else 8.2) * skala * ss
        for k in range(4):
            ang = k * math.pi / 4
            pts = []
            for i in range(49):
                t = i / 48 * 2 * math.pi
                ex, ey = math.cos(t) * rx, math.sin(t) * ry * 0.58
                pts.append((cx + ex * math.cos(ang) - ey * math.sin(ang),
                            cy + ex * math.sin(ang) + ey * math.cos(ang)))
            line(pts, fill=gold, width=1.15)
        r = 1.7 * skala * ss
        d.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)],
                  fill=gold_pale, outline=gold)

    def sprig(cx, cy, horizontal=True):
        """Ranting daun di antara dua medali simpul."""
        base = 0 if horizontal else math.pi / 2
        for sgn in (-1, 1):
            leaf(cx + sgn * (7.5 * skala * ss if horizontal else 0),
                 cy + sgn * (0 if horizontal else 7.5 * skala * ss),
                 13 * skala * ss, 4.6 * skala * ss,
                 base if sgn > 0 else base + math.pi)
            for da in (-0.55, 0.55):
                leaf(cx + sgn * (5.5 * skala * ss if horizontal else 0),
                     cy + sgn * (0 if horizontal else 5.5 * skala * ss),
                     9 * skala * ss, 3.4 * skala * ss,
                     (base + da) if sgn > 0 else (base + math.pi - da))

    def corner(cx, cy, sx, sy):
        """Sulur acanthus sudut: spiral + daun mengikuti dua tepi."""
        pts = []
        for i in range(61):
            t = i / 60
            ang = t * math.pi * 3.4
            r = (1.5 + 6.2 * t) * skala * ss
            pts.append((cx + sx * r * math.cos(ang),
                        cy + sy * r * math.sin(ang)))
        line(pts, fill=gold, width=1.5)
        leaf(cx + sx * 10 * skala * ss, cy, 15 * skala * ss,
             5 * skala * ss, 0 if sx > 0 else math.pi)
        leaf(cx, cy + sy * 10 * skala * ss, 15 * skala * ss,
             5 * skala * ss, math.pi / 2 if sy > 0 else -math.pi / 2)
        leaf(cx + sx * 6 * skala * ss, cy + sy * 6 * skala * ss,
             12 * skala * ss, 4.4 * skala * ss,
             math.atan2(sy, sx))

    # Pita pattern krem pucat di dalam persegi utuh (bukan sobekan).
    d.rectangle([0, 0, w * ss - 1, h * ss - 1],
                fill=(247, 239, 221, 92))
    d.rectangle([band, band, w * ss - band, h * ss - band],
                fill=(0, 0, 0, 0))
    # Garis luar + garis dalam ganda seperti plat buku.
    d.rectangle([1, 1, w * ss - 2, h * ss - 2], outline=ink,
                width=max(1, round(2 * skala * ss)))
    inset = 3.2 * skala * ss
    d.rectangle([inset, inset, w * ss - inset, h * ss - inset],
                outline=gold, width=max(1, round(0.9 * skala * ss)))
    for off, wd in ((band - 3 * skala * ss, 0.9), (band, 1.2)):
        d.rectangle([off, off, w * ss - off, h * ss - off],
                    outline=ink, width=max(1, round(wd * skala * ss)))

    def positions(length):
        usable = length - 2 * band
        count = max(1, round(usable / (36 * skala * ss)))
        step = usable / count
        return [band + step * (i + 0.5) for i in range(count)], step

    xs, step_x = positions(w * ss)
    ys, step_y = positions(h * ss)
    for x in xs:
        knot(x, band / 2, True)
        knot(x, h * ss - band / 2, True)
    for x in [band + step_x * i for i in range(1, len(xs))]:
        sprig(x, band / 2, True)
        sprig(x, h * ss - band / 2, True)
    for y in ys:
        knot(band / 2, y, False)
        knot(w * ss - band / 2, y, False)
    for y in [band + step_y * i for i in range(1, len(ys))]:
        sprig(band / 2, y, False)
        sprig(w * ss - band / 2, y, False)
    c = band / 2
    corner(c, c, 1, 1)
    corner(w * ss - c, c, -1, 1)
    corner(c, h * ss - c, 1, -1)
    corner(w * ss - c, h * ss - c, -1, -1)

    ov = ov.resize((w, h), Image.LANCZOS)
    if img.mode == "RGBA":
        img.alpha_composite(ov, (x0, y0))
    else:
        img.paste(ov, (x0, y0), ov)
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
