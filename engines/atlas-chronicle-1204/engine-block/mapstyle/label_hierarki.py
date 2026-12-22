"""Hierarki label ep2+ TERKUNCI (vonis Skipper 2026-12-21 18:04
"1. A 2. Aku suka A. Tapi logo kastilmu carikan opsi lain 3. B 4. B
5. C tapi dengan garis garis seperti D 6. A 7. Opsi lain. Aku suka
saranmu, namun aku takut dia rentan tertutup still"; 18:08 kastil logo
lingkaran reference warnanya disesuaikan; 18:09 "Untuk laut.
Tadi aku suka opsi D aja"; 18:09 "Kastil pakai ini aja. Yang merah";
koreksi 18:11 "Untuk peristiwa. Pakai opsi C ini"; koreksi laut
18:12 memilih nomor 3 contact sheet laut sejajar ombak; koreksi
kastil 18:15 menolak lingkaran tengah garis merah berombak
("Bukan ini") dan mengonfirmasi "Nah" pada panel lingkaran merah
penuh kastil parchment
contact-sheet-kastil-lingkaran-20261221-merah-kota.png).
Skala region opsi A 18:18 "Region map dulu. War map nanti.
Region map opsi A" atas contact sheet skala label: elemen
label/ikon region 0,75x; tactical dan war tetap 1,0x sampai
vonis terpisah (war ditunda Skipper). Skala simbol region
nomor 3 terkunci 19:06 "simbol pasukan lebih kecil (banner),
logo kota lebih besar baik kota utama dan kota event, logo
kota kecil juga diperbesar" dan 19:11 "Ini nomor 3" atas
contact-sheet-skala-simbol: banner 0,65x, kota utama 1,55x,
event 1,80x, kota kecil 2,10x, region episode 2+ saja;
shield di atas nama negara nomor 1 terkunci 19:16
"1 aja" (19:08 shield dipindah dari castle, 19:12 samping
kiri/kanan diuji lalu ditolak); shield castle dihapus.
Font opsi C terkunci 19:16 "atur font font untuk nama kota,
kota besar dan kecil. nama pasukan lebih besar sedikit" dan
19:19 "Opsi C" atas contact-sheet-font-kota-pasukan: font
kota besar 1,45x, kota kecil 1,30x, nama pasukan 1,30x,
region episode 2+ saja.

Paket terkunci, aktif hanya lewat style.label_hierarki="terkunci-ep2"
(template ep2 1258 menyala); tanpa konfigurasi itu jalur ep1 persis
(tag sobek, shield+titik emas kota, label wilayah lama). World tidak
diubah. Digambar di sumbernya di lapisan label engine, bukan inpaint.

1. Wilayah A: renggang sepia searah sumbu, maks 3/frame region,
   dikurangi tactical, tidak ada di war.
2. Kota penting A: logo kastil lingkaran MERAH PENUH untuk semua
   kota penting (lingkaran merah penuh, kastil parchment tiga
   menara berpanji emas di dalamnya; koreksi Skipper 18:15)
   + serif besar; shield kecil faksi di ATAS nama negara
   (terkunci 19:16), shield di castle dihapus.
3. Kota biasa B: titik merah + italic kecil, hanya kota cerita.
4. Pasukan B: label kecil warna faksi di bawah banner varian 3.
5. Laut nomor 3: italic renggang miring pucat sejajar garis
   ombak (menggantikan D atas koreksi Skipper 18:12).
6. Sungai A: italic biru mengikuti alur; setiap sungai yang
   digambar bernama format "Nama R." (R. di belakang,
   terkunci 19:26), nama ganda diseragamkan satu nama, label
   tanpa garis tidak ditampilkan. River route diperbaiki
   19:51 untuk SEMUA wilayah region ep2+ (bukan France/
   Byzantium saja): seleksi per sungai utuh ambang km busur
   di mapstyle/river_route.py, anchor tengah panjang busur.
7. Peristiwa opsi C iterasi2: label langsung di titik peristiwa,
   didaftarkan subjek keras keep-out (panel_gate.HARD_KINDS
   "label_peristiwa") supaya slot panel still dilarang menutupnya.
   Tag sobek pensiun episode 2+. Perbaikan Skipper 2026-12-21
   20:09-20:11: shield dihitung dari titik tertinggi busur label
   negara (jarak konstan label pendek/panjang, region+tactical);
   peristiwa di kota penting yang sama tidak diberi titik kedua,
   cincin peristiwa mengelilingi kastil pada koordinat kota dan
   label ditempel di bawahnya; gate preflight memperingatkan
   titik peristiwa bernama kota penting >5 km dari kotanya.
   Nomor 3 TERKUNCI Skipper 2026-12-21 20:19-20:20: label
   kota penting dan event tidak dobel/menumpuk; nama kota
   penting berubah warna font event + tahun kecil sejajar,
   satu label, cincin peristiwa tetap mengelilingi kastil.
"""
import json, math, os

from PIL import Image, ImageDraw

INK = (74, 58, 40)
PAPER = (246, 239, 222)
SEPIA = (120, 95, 60)
RED = (168, 52, 38)          # merah kota: kastil lingkaran + titik kota biasa
GOLD = (201, 162, 39)
SEA = (96, 124, 140)         # label laut renggang miring pucat (tactical/war)
SEA_REGION_JELAS = (70, 105, 125)  # nama laut region diperjelas opsi B TERKUNCI 19:31
RIVER = (70, 110, 140)       # label sungai italic biru
EVENT_KOTA_PENTING = 'font-event-tahun-kecil'  # nomor 3 TERKUNCI 20:20: nama kota penting warna event + tahun kecil sejajar, satu label

# Skala elemen label/ikon per level (vonis Skipper 2026-12-21 18:18
# "Region map dulu. War map nanti. Region map opsi A"): region opsi
# A = 0,75x lebih kecil; tactical/war tetap 1,0x, war ditunda.
SKALA_LEVEL = {'region': 0.75, 'tactical': 1.0, 'war': 1.0, 'micro': 1.0}   # micro resmi ep2+ 30 km (B 16:05); skala label micro belum divonis terpisah, ikut war 1,0x

# Skala simbol region nomor 3 TERKUNCI (Skipper 2026-12-21 19:06
# banner lebih kecil, logo kota utama/event/kecil lebih besar;
# 19:11 "Ini nomor 3" contact-sheet-skala-simbol), banner
# dikecilkan lagi nomor 2 TERKUNCI (19:23 "logo pasukan
# kecilkan lagi", 19:27 "Yang ini opsi nomor 2" contact-sheet-
# banner-shield-naik): banner 0,65x -> 0,52x. Faktor relatif
# terhadap ukuran sesudah SKALA_LEVEL region 0,75x. Region saja;
# tactical/war 1,0x (war ditunda), world tidak diubah.
# Region 2000 + tactical 1000 TERKUNCI Skipper 2026-12-21
# 20:57-22:14: region font nomor 2 (0,85x dari proporsi uji
# 2000), kota dikurangi dan tersebar semua wilayah frame,
# banner hanya tactical/war; font kota 2000+1000 naik 20%,
# lalu region kota besar font+logo -20% dan kota kecil
# font+logo +20%; font kota kecil region+tactical +25%,
# sungai tactical +30%. Faktor di bawah = faktor terkunci
# sebelumnya x proporsi sheet final yang dikunci Skipper.
SKALA_SIMBOL_REGION = {'banner': 0.52, 'kota_utama': 1.426,
                       'event': 1.80, 'kota_kecil': 2.5704,
                       'shield_negara': 1.105}
SKALA_SIMBOL_TACTICAL = {'banner': 0.52, 'kota_utama': 1.55,
                         'event': 1.80, 'kota_kecil': 2.10,
                         'shield_negara': 1.0}

# Posisi shield terhadap font nama negara dinaikkan sedikit
# nomor 2 TERKUNCI (Skipper 2026-12-21 19:23 "posisi shield
# terhadap font dinaikan sedikit", 19:27 "Yang ini opsi nomor
# 2"): shield di atas nama negara naik 8*S dari posisi terkunci
# 19:16. Region episode 2+ saja.
SHIELD_NAIK_REGION = 8


def skala_simbol(level, jenis):
    if level == 'region':
        return SKALA_SIMBOL_REGION.get(jenis, 1.0)
    if level == 'tactical':
        return SKALA_SIMBOL_TACTICAL.get(jenis, 1.0)
    return 1.0


# Font opsi C TERKUNCI (Skipper 2026-12-21 19:16 atur font nama
# kota besar/kecil + nama pasukan lebih besar sedikit; 19:19
# "Opsi C" contact-sheet-font-kota-pasukan): kota besar 1,45x,
# kota kecil 1,30x, nama pasukan 1,30x. Lalu opsi B sheet
# gabungan TERKUNCI (19:26 "tulisan nama laut diperjelas. Lalu
# font nama kota dibesarkan sedikit", 19:27 "Font sungai
# dinaikan juga", 19:31 "Opsi B tapi nama kota kecil
# dibesarkan lagi"; opsi C sheet gabungan dibatalkan "Stop"):
# nama laut 1,25x alpha penuh warna SEA_REGION_JELAS, font kota
# besar +15% dari opsi C (1,45x1,15=1,67x), nama kota kecil
# dibesarkan lagi di atas opsi B (1,30x1,15=1,50x -> 1,65x),
# font sungai 1,25x, nama pasukan tetap 1,30x. Font negara
# nomor 3 TERKUNCI (Skipper 2026-12-21 19:40 "Naikan ukuran
# font negara", 19:43 "No 2" lalu 19:44 "No 3 deh", nomor 2
# dibatalkan): ukuran + tracking label negara 1,40x, shield
# di atas nama mengikuti naik lewat sz label di region_v17;
# label negara prioritas digeser ke tempat bebas/di-clamp ke
# frame, tidak ter-drop karena kota/tepi. Faktor relatif
# terhadap font sesudah SKALA_LEVEL region 0,75x. Region saja;
# tactical/war 1,0x (war ditunda), world tidak diubah.
SKALA_FONT_REGION = {'kota_besar': 1.5671, 'kota_kecil': 2.1458,
                     'pasukan': 0.9945, 'laut': 0.9031,
                     'sungai': 0.9031, 'negara': 1.547}
# Tactical acuan proporsi region terkunci sebelumnya, lalu
# kota besar +20%, kota kecil +20% lalu +25% (=1,50x dari
# acuan), sungai +30% (Skipper 21:37-22:00).
SKALA_FONT_TACTICAL = {'kota_besar': 2.004, 'kota_kecil': 2.475,
                       'pasukan': 1.30, 'laut': 1.25,
                       'sungai': 1.625, 'negara': 1.40}


def skala_font(level, jenis):
    if level == 'region':
        return SKALA_FONT_REGION.get(jenis, 1.0)
    if level == 'tactical':
        return SKALA_FONT_TACTICAL.get(jenis, 1.0)
    return 1.0


def skala_level(level):
    return SKALA_LEVEL.get(level, 1.0)


def enabled(cfg):
    """style.label_hierarki -> True hanya untuk paket terkunci ep2+."""
    if cfg == "terkunci-ep2":
        return True
    if isinstance(cfg, dict):
        return cfg.get("on") is True and cfg.get("paket", "terkunci-ep2") == "terkunci-ep2"
    return False


def _tracked_layer(text, fnt, track, fill, halo_alpha=170):
    d0 = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    ws = [d0.textlength(c, font=fnt) for c in text]
    w = int(sum(ws) + track * max(0, len(text) - 1)) + 8
    asc, desc = fnt.getmetrics()
    h = asc + desc + 8
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    if halo_alpha:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            x = 4
            for c, cw in zip(text, ws):
                d.text((x + dx, 4 + dy), c, font=fnt, fill=PAPER + (halo_alpha,))
                x += cw + track
    x = 4
    for c, cw in zip(text, ws):
        d.text((x, 4), c, font=fnt, fill=fill)
        x += cw + track
    return lay


def _put(layer, lay, cx, cy, angle=0):
    if angle:
        lay = lay.rotate(angle, expand=True, resample=Image.BICUBIC)
    layer.alpha_composite(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)))
    return (cx - lay.width / 2, cy - lay.height / 2,
            cx + lay.width / 2, cy + lay.height / 2)


def draw_kastil_lingkaran_merah(d, cx, cy, r, alpha=255):
    """Logo kota penting: lingkaran merah PENUH, kastil parchment tiga
    menara berpanji emas di dalamnya, gerbang/jendela merah (panel
    acuan contact-sheet-kastil-lingkaran-20261221-merah-kota.png,
    dikonfirmasi Skipper 18:15 "Nah"; merah tetap semua kota penting).
    Digambar dari kode supersample 4x; mengembalikan kotak glyph."""
    SS = 4
    size = int((r * 2 + 8) * SS)
    lay = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    dd = ImageDraw.Draw(lay)
    c = size / 2
    R = r * SS
    X = lambda u: c + u * R
    Y = lambda v: c + v * R
    dd.ellipse([c - R, c - R, c + R, c + R], fill=RED + (255,))
    # panji: tiang parchment + kain segitiga emas
    dd.line([X(0), Y(-0.86), X(0), Y(-0.52)], fill=PAPER + (255,),
            width=max(2, int(0.055 * R)))
    dd.polygon([(X(0), Y(-0.86)), (X(0.34), Y(-0.76)), (X(0), Y(-0.65))],
               fill=GOLD + (255,))
    # badan kastil parchment: dinding penghubung + tiga menara
    base = 0.62
    dd.rectangle([X(-0.62), Y(0.02), X(0.62), Y(base)], fill=PAPER + (255,))
    for x0, x1, top in ((-0.62, -0.30, -0.20), (-0.25, 0.25, -0.56),
                        (0.30, 0.62, -0.20)):
        dd.rectangle([X(x0), Y(top), X(x1), Y(base)], fill=PAPER + (255,))
        w = x1 - x0
        for i in range(3):   # crenellation
            dd.rectangle([X(x0 + i * w / 3 + w * 0.04), Y(top - 0.13),
                          X(x0 + (i + 1) * w / 3 - w * 0.04), Y(top)],
                         fill=PAPER + (255,))
    # celah jendela menara sisi + gerbang lengkung, merah lingkaran
    for wx in (-0.46, 0.46):
        dd.rectangle([X(wx - 0.045), Y(0.10), X(wx + 0.045), Y(0.30)],
                     fill=RED + (255,))
    dd.pieslice([X(-0.15), Y(0.20), X(0.15), Y(0.50)], 180, 360,
                fill=RED + (255,))
    dd.rectangle([X(-0.15), Y(0.35), X(0.15), Y(base)], fill=RED + (255,))
    lay = lay.resize((size // SS, size // SS), Image.LANCZOS)
    if alpha < 255:
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * alpha / 255)))
    # d adalah ImageDraw di atas layer RGBA tujuan; tempel lewat layer-nya
    d._image.alpha_composite(lay, (int(cx - lay.width / 2),
                                   int(cy - lay.height / 2)))
    return (cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4)

def draw_titik_kota_merah(d, cx, cy, r, alpha=255):
    """Kota biasa/kota cerita B: titik merah berlis kertas."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED + (alpha,),
              outline=PAPER + (alpha,), width=max(1, int(r * 0.45)))
    return (cx - r, cy - r, cx + r, cy + r)


# Shield negara TERKUNCI (Skipper 2026-12-22 21:52 "Buat aturan shield
# negara juga. Riset dengan sungguh sungguh. Jangan sampai salah"):
# bentuk shield = token UI peta kita, BUKAN klaim coat of arms historis.
# Charge/emblem di dalam HANYA bila terverifikasi untuk entitas+tanggal
# itu dan sumbernya tercatat di registry di bawah; ragu/tidak ada bukti
# = shield POLOS warna dinasti terdokumentasi atau warna wash pihak.
# Salib BUKAN default (bug lama: semua shield bersalib, termasuk
# Abbasid Muslim); salib hanya untuk kekuasaan Kristen yang salibnya
# teratestasi spesifik. Bulan sabit BUKAN penanda Muslim generik
# abad 12-13 (identifikasi sabit=Islam meluas belakangan/era Ottoman).
# Elang Saladin/Zengid tidak terkonfirmasi sumber sejarah = jangan
# digambar. Teks syahadat tidak dipakai glyph shield kecil.
# Entitas+tanggal dicek dulu sebelum emblem: Mosul 1257 di bawah
# Badr al-Din Lu'lu' (1234-1259), bukan Zengid.
SHIELD_NEGARA = {
    # nama: dict(field=warna polos, charge=None|terverifikasi, sumber=...)
    "abbasid": dict(field=(24, 22, 20), charge=None,
                    sumber="hitam warna dinasti/banner Abbasiyah; polos, tanpa salib/sabit/teks"),
    "mongol": dict(field=(246, 239, 222), charge=None,
                   sumber="putih polos; tamga Hulagu teratestasi koin tetapi bentuk belum diverifikasi dari gambar koin, jangan dikarang"),
    "mosul": dict(field=None, charge=None,
                  sumber="polos warna wash; emblem Zengid/Lu'lu' tidak terverifikasi, elang kuning supposed tidak terkonfirmasi"),
    "zengid": dict(field=None, charge=None,
                   sumber="polos warna wash; emblem tidak terverifikasi"),
}

def shield_negara(nama, col_wash):
    """(field, charge) shield negara dari registry; tak terdaftar = polos wash."""
    e = SHIELD_NEGARA.get(str(nama or "").strip().lower()) or {}
    return (e.get("field") or tuple(col_wash[:3]), e.get("charge"))

def draw_shield_kecil(d, cx, cy, w, h, col, alpha=255, charge=None):
    """Shield kecil faksi di atas nama negara (terkunci 19:16; emblem
    terverifikasi/polos 2026-12-22 21:52). Default POLOS warna col;
    charge hanya bila terverifikasi (registry SHIELD_NEGARA)."""
    pts = [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2),
           (cx + w / 2, cy + h * 0.1), (cx, cy + h / 2),
           (cx - w / 2, cy + h * 0.1)]
    field = tuple(col[:3])
    d.polygon(pts, fill=field + (alpha,), outline=GOLD + (alpha,),
              width=max(1, int(w * 0.08)))
    # Ukuran w/h dari caller TIDAK berubah (koreksi Skipper 2026-12-22
    # 21:59); tanpa garis dalam baru.
    if charge == "cross":   # hanya kekuasaan Kristen terverifikasi
        d.line([cx, cy - h / 2 + h * 0.16, cx, cy + h / 2 - h * 0.22],
               fill=PAPER + (alpha,), width=max(1, int(w * 0.16)))
        d.line([cx - w / 2 + w * 0.20, cy - h * 0.08,
                cx + w / 2 - w * 0.20, cy - h * 0.08],
               fill=PAPER + (alpha,), width=max(1, int(w * 0.16)))
    return (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)


# Nama sungai "Nama R." TERKUNCI (Skipper 2026-12-21 19:20
# "setiap sungai pastikan ada nama sungainya ditambah dengan
# tulisan R.", 19:26 "Opsi nomor 2. Lalu R dibelakang" atas
# contact-sheet-nama-sungai-r): setiap sungai yang benar-benar
# digambar diberi nama mengikuti alur, R. di BELAKANG nama.
# Nama dari properti name geometri Natural Earth yang sama
# dengan garisnya, tidak dikarang; segmen nama ganda untuk
# sungai yang sama diseragamkan satu nama; label sungai yang
# garisnya tidak tergambar tidak ditampilkan.
# River route DIPERBAIKI (Skipper 2026-12-21 19:48 cek route,
# 19:51 "Perbaiki. Ini nanti utnyk semua wilayah kan? Ga cuma
# france dan byzantoum?"): seleksi per sungai utuh ambang
# km busur (region >= 120 km) untuk SEMUA wilayah region
# ep2+, semua potongan nama lolos digambar (tidak terpotong
# tengah darat), sungai cerita eksplisit walau di bawah
# ambang; garis landscape dan label memakai seleksi sama
# dari river_route.pilih_sungai.
try:
    from river_route import NAMA_SERAGAM as NAMA_SUNGAI_SERAGAM
    from river_route import nama_seragam as _nama_seragam
    from river_route import pilih_sungai as _pilih_sungai
except ImportError:   # diimpor sebagai mapstyle.label_hierarki
    from mapstyle.river_route import NAMA_SERAGAM as NAMA_SUNGAI_SERAGAM
    from mapstyle.river_route import nama_seragam as _nama_seragam
    from mapstyle.river_route import pilih_sungai as _pilih_sungai


def format_nama_sungai(nama):
    n = _nama_seragam(nama)
    return f'{n} R.' if n else ''


def sungai_tergambar(bbox, data_dir, level='region',
                     sungai_cerita=()):
    """Label sungai yang digambar landscape: seleksi sungai
    utuh river_route (ambang km busur per level, sungai cerita
    eksplisit), satu label "Nama R." per nama terseragam, pts
    lon/lat potongan terpanjang mengikuti alur."""
    return [{'text': r['teks'], 'pts': r['terpanjang'],
             'total_km': r['total_km'], 'cerita': r['cerita']}
            for r in _pilih_sungai(bbox, data_dir, level=level,
                                   sungai_cerita=sungai_cerita)]


# Penempatan font river/sea PRESISI (Skipper 2026-12-22 22:12
# "Sekarang letak font river dan font sea tolong dibuat lebih
# presisi"). Ukuran font tidak berubah; yang diperbaiki hanya
# letaknya. Sungai: banyak kandidat sepanjang busur + dua sisi,
# sudut dari rentang teks, segmen lurus, garis tidak memotong
# footprint huruf, jarak glyph ke centerline konstan, tabrakan
# dihitung pada poligon miring, dan seluruh label di area aman.
# Laut: teks + dua garis ombak satu footprint; bila mask darat
# tersedia footprint dicari di air dengan jarak pantai terbesar
# yang masih dekat anchor/sumbu data-shot.
LABEL_RIVER_SEA_PRESISI = {
    'sungai_kandidat_maks': 161,
    'sungai_dua_sisi': True,
    'sungai_jarak_glyph_ke_garis_px_1080': 6,
    'laut_footprint_teks_dan_ombak': True,
    'laut_wajib_di_air_bila_mask_ada': True,
    'tabrakan_poligon_miring': True,
    'area_aman_wajib': True,
}


def _glyph_box(lay):
    """Kotak glyph nyata di layer teks (halo 1 px dibuang)."""
    bb = lay.getchannel('A').getbbox()
    if not bb:
        return (0, 0, lay.width, lay.height)
    return (bb[0] + 1, bb[1] + 1, max(bb[0] + 2, bb[2] - 1),
            max(bb[1] + 2, bb[3] - 1))


def _sudut_baca(ang):
    while ang > 90:
        ang -= 180
    while ang < -90:
        ang += 180
    return ang


def _poligon_label(cx, cy, w, h, ang_layar):
    """Sudut footprint; ang_layar derajat searah jarum jam di layar."""
    rad = math.radians(ang_layar)
    ux, uy = math.cos(rad), math.sin(rad)
    vx, vy = -math.sin(rad), math.cos(rad)
    return [(cx + sx * w / 2 * ux + sy * h / 2 * vx,
             cy + sx * w / 2 * uy + sy * h / 2 * vy)
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def _luas_poligon(poly):
    return abs(sum(poly[i][0] * poly[(i + 1) % len(poly)][1]
                   - poly[(i + 1) % len(poly)][0] * poly[i][1]
                   for i in range(len(poly)))) / 2


def _potong_poligon(poly, box):
    """Sutherland-Hodgman: luas poligon miring di dalam kotak."""
    def potong(poly, dalam, titik):
        if not poly:
            return []
        out, prev = [], poly[-1]
        prev_dalam = dalam(prev)
        for cur in poly:
            cur_dalam = dalam(cur)
            if cur_dalam != prev_dalam:
                out.append(titik(prev, cur))
            if cur_dalam:
                out.append(cur)
            prev, prev_dalam = cur, cur_dalam
        return out

    def silang_x(x):
        return lambda a, b: (x, a[1] + (b[1] - a[1]) *
                             ((x - a[0]) / (b[0] - a[0]) if b[0] != a[0] else 0))

    def silang_y(y):
        return lambda a, b: (a[0] + (b[0] - a[0]) *
                             ((y - a[1]) / (b[1] - a[1]) if b[1] != a[1] else 0), y)

    poly = potong(poly, lambda p: p[0] >= box[0], silang_x(box[0]))
    poly = potong(poly, lambda p: p[0] <= box[2], silang_x(box[2]))
    poly = potong(poly, lambda p: p[1] >= box[1], silang_y(box[1]))
    poly = potong(poly, lambda p: p[1] <= box[3], silang_y(box[3]))
    return _luas_poligon(poly) if len(poly) >= 3 else 0.0


def _skor_footprint(poly, hindari, aman):
    luas = max(1.0, _luas_poligon(poly))
    tabrak = 0.0
    for hb in hindari or ():
        if hb is None:
            continue
        if (max(q[0] for q in poly) <= hb[0] or hb[2] <= min(q[0] for q in poly)
                or max(q[1] for q in poly) <= hb[1] or hb[3] <= min(q[1] for q in poly)):
            continue
        tabrak += _potong_poligon(poly, hb)
    if aman and all(aman[0] <= q[0] <= aman[2] and aman[1] <= q[1] <= aman[3]
                    for q in poly):
        keluar = 0.0
    else:
        di_aman = _potong_poligon(poly, aman) if aman else luas
        keluar = max(0.0, 1.0 - di_aman / luas)
    return tabrak / luas, keluar


def _aman_default(layer, aman):
    if aman:
        return tuple(float(x) for x in aman)
    return (6.0, 6.0, layer.width - 6.0, layer.height - 6.0)


def _titik_busur(pts, jarak):
    """Titik pada jarak busur piksel dari awal polyline pts."""
    sisa = jarak
    for i in range(len(pts) - 1):
        seg = math.hypot(pts[i + 1][0] - pts[i][0],
                         pts[i + 1][1] - pts[i][1])
        if seg >= sisa and seg > 0:
            t = sisa / seg
            return (pts[i][0] + t * (pts[i + 1][0] - pts[i][0]),
                    pts[i][1] + t * (pts[i + 1][1] - pts[i][1]))
        sisa -= seg
    return pts[-1]


def _sampel_busur(pts, total, langkah=4.0):
    n = max(2, int(total / langkah) + 1)
    return [(total * i / (n - 1), _titik_busur(pts, total * i / (n - 1)))
            for i in range(n)]


def tempat_label_sungai(layer_size, pts, text, fnt, track=1,
                        hindari=(), aman=None):
    """Cari letak label sungai paling presisi tanpa menggambar.

    Kandidat dinilai dari: di dalam area aman, tabrakan poligon
    miring, garis sungai tidak masuk footprint glyph, kelurusan
    segmen sepanjang teks, jarak glyph-garis konstan, lalu
    kedekatan ke tengah busur. Dua sisi garis selalu dicoba."""
    if not pts or len(pts) < 2:
        return None
    total = sum(math.hypot(pts[i + 1][0] - pts[i][0],
                           pts[i + 1][1] - pts[i][1])
                for i in range(len(pts) - 1))
    if total <= 0:
        return None
    lay = _tracked_layer(text, fnt, track, RIVER + (245,))
    gb = _glyph_box(lay)
    gw, gh = gb[2] - gb[0], gb[3] - gb[1]
    # Pusat glyph relatif pusat layer; _put memusatkan layer,
    # jadi pusat layer digeser berlawanan supaya glyph yang tepat.
    gox = (gb[0] + gb[2]) / 2 - lay.width / 2
    goy = (gb[1] + gb[3]) / 2 - lay.height / 2
    aman = aman or (6.0, 6.0, layer_size[0] - 6.0, layer_size[1] - 6.0)
    sampel = _sampel_busur(pts, total)
    jarak_glyph = max(5.0, min(9.0, gh * 0.42))
    jarak_pusat = gh / 2 + jarak_glyph

    if total <= gw * 1.15:
        fraksi = [0.5]
    else:
        lo = max(0.05, min(0.45, gw * 0.38 / total))
        hi = min(0.95, max(0.55, 1 - gw * 0.38 / total))
        n = max(15, min(LABEL_RIVER_SEA_PRESISI['sungai_kandidat_maks'],
                        int(total / max(6.0, gw / 10)) + 1))
        fraksi = [lo + (hi - lo) * i / (n - 1) for i in range(n)]

    terbaik = None
    for fr in fraksi:
        s0 = total * fr
        lokal = [p for s, p in sampel if abs(s - s0) <= gw / 2]
        if len(lokal) < 2:
            lokal = [_titik_busur(pts, max(0, s0 - gw / 2)),
                     _titik_busur(pts, min(total, s0 + gw / 2))]
        mx = sum(p[0] for p in lokal) / len(lokal)
        my = sum(p[1] for p in lokal) / len(lokal)
        sxx = sum((p[0] - mx) ** 2 for p in lokal)
        syy = sum((p[1] - my) ** 2 for p in lokal)
        sxy = sum((p[0] - mx) * (p[1] - my) for p in lokal)
        ang = math.degrees(0.5 * math.atan2(2 * sxy, sxx - syy))
        # PCA memberi sumbu; arahkan mengikuti aliran busur.
        a = _titik_busur(pts, max(0.0, s0 - gw / 2))
        b = _titik_busur(pts, min(total, s0 + gw / 2))
        aliran = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        if abs(_sudut_baca(ang - aliran)) > 45:
            ang += 90
        ang = _sudut_baca(ang)
        rad = math.radians(ang)
        ux, uy = math.cos(rad), math.sin(rad)
        nx, ny = -math.sin(rad), math.cos(rad)
        dev = [abs((p[0] - mx) * nx + (p[1] - my) * ny) for p in lokal]
        rms = math.sqrt(sum(d * d for d in dev) / len(dev))
        mid = _titik_busur(pts, s0)
        for sisi in (1, -1):
            sx, sy = nx * sisi, ny * sisi
            cx, cy = mid[0] + sx * jarak_pusat, mid[1] + sy * jarak_pusat
            # Kompensasi pusat glyph sesudah rotasi layer.
            lcx = cx - (gox * ux - goy * uy)
            lcy = cy - (gox * uy + goy * ux)
            poly = _poligon_label(cx, cy, gw + 4, gh + 4, ang)
            tabrak, keluar = _skor_footprint(poly, hindari, aman)
            # Garis masuk footprint bila sampel lokal melewati
            # tepi glyph terdekat ke garis.
            masuk = 0.0
            for p in lokal:
                d = (p[0] - cx) * sx + (p[1] - cy) * sy
                masuk = max(masuk, d + gh / 2)
            masuk = max(0.0, masuk)
            sisi_bagus = -5.0 if sy < -0.2 else (5.0 if sy > 0.2 else
                                                 (-2.0 if sx > 0 else 2.0))
            skor = (keluar * 20000 + tabrak * 9000 + masuk * masuk * 35
                    + rms * rms * 2.5 + abs(fr - 0.5) * 22
                    + max(0.0, abs(ang) - 72) * 0.08 + sisi_bagus)
            kandidat = dict(skor=skor, cx=lcx, cy=lcy, glyph_cx=cx,
                            glyph_cy=cy, angle=-ang, sudut_layar=ang,
                            fraksi=fr, sisi=sisi, rms=rms, masuk=masuk,
                            tabrak=tabrak, keluar=keluar,
                            jarak_glyph=jarak_glyph,
                            bbox=(min(p[0] for p in poly),
                                  min(p[1] for p in poly),
                                  max(p[0] for p in poly),
                                  max(p[1] for p in poly)))
            if terbaik is None or skor < terbaik['skor']:
                terbaik = kandidat
    return terbaik


def draw_label_sungai(layer, pts, text, fnt, track=1, hindari=(),
                      aman=None):
    """Sungai A presisi: italic biru mengikuti segmen alur paling
    lurus, di sisi paling bersih, jarak glyph ke garis konstan,
    tidak memotong border/furniture/label lain."""
    aman = _aman_default(layer, aman)
    tempat = tempat_label_sungai(layer.size, pts, text, fnt, track,
                                 hindari, aman)
    if not tempat:
        return None
    lay = _tracked_layer(text, fnt, track, RIVER + (245,))
    _put(layer, lay, tempat['cx'], tempat['cy'], angle=tempat['angle'])
    return tempat['bbox']


def _di_darat(land, x, y):
    if land is None:
        return False
    if hasattr(land, 'shape'):
        h, w = land.shape[:2]
        if x < 0 or y < 0 or x >= w or y >= h:
            return True
        return bool(land[int(y), int(x)])
    if hasattr(land, 'size') and hasattr(land, 'getpixel'):
        if x < 0 or y < 0 or x >= land.width or y >= land.height:
            return True
        v = land.getpixel((int(x), int(y)))
        return bool(v[0] if isinstance(v, tuple) else v)
    return False


def _fraksi_darat(land, cx, cy, w, h, ang_layar):
    if land is None:
        return 0.0
    rad = math.radians(ang_layar)
    ux, uy = math.cos(rad), math.sin(rad)
    vx, vy = -math.sin(rad), math.cos(rad)
    nu = max(9, min(25, int(w / 10) + 1))
    nv = max(5, min(11, int(h / 8) + 1))
    if hasattr(land, 'shape'):
        try:
            import numpy as _np
            us = _np.linspace(-w / 2, w / 2, nu)
            vs = _np.linspace(-h / 2, h / 2, nv)
            uu, vv = _np.meshgrid(us, vs)
            xs = (cx + uu * ux + vv * vx).astype(int)
            ys = (cy + uu * uy + vv * vy).astype(int)
            dalam = (xs >= 0) & (ys >= 0) & (xs < land.shape[1]) & (ys < land.shape[0])
            kena = _np.ones(xs.shape, bool)
            kena[dalam] = land[ys[dalam], xs[dalam]].astype(bool)
            return float(kena.mean())
        except Exception:
            pass
    darat = total = 0
    for i in range(nu):
        u = -w / 2 + w * i / (nu - 1)
        for j in range(nv):
            v = -h / 2 + h * j / (nv - 1)
            total += 1
            darat += _di_darat(land, cx + u * ux + v * vx,
                               cy + u * uy + v * vy)
    return darat / total


def tempat_label_laut(layer_size, cx, cy, text, fnt, track, angle=5,
                      hindari=(), aman=None, land=None):
    """Cari letak label laut presisi tanpa menggambar.

    Anchor/sumbu data-shot adalah titik awal, bukan vonis: bila
    footprint teks+ombak menyentuh darat, pusat dan sudut digeser
    secukupnya sampai footprint di air dan jauh dari pantai,
    tetap di area aman dan bebas tabrakan."""
    lay = _tracked_layer(text.upper(), fnt, track, SEA + (255,))
    gb = _glyph_box(lay)
    gw, gh = gb[2] - gb[0], gb[3] - gb[1]
    gox = (gb[0] + gb[2]) / 2 - lay.width / 2
    goy = (gb[1] + gb[3]) / 2 - lay.height / 2
    span = max(gw * 0.92, 60)
    wave_gap = max(7.0, gh * 0.42)
    wave_row = max(8.0, gh * 0.48)
    foot_w = max(gw, span) + 6
    foot_h = gh + wave_gap + wave_row + 8
    aman = aman or (6.0, 6.0, layer_size[0] - 6.0, layer_size[1] - 6.0)

    def nilai(x, y, ang_pil):
        ang = -ang_pil
        rad = math.radians(ang)
        ux, uy = math.cos(rad), math.sin(rad)
        vx, vy = -math.sin(rad), math.cos(rad)
        # Footprint bergeser ke arah ombak dari pusat glyph.
        geser = (wave_gap + wave_row) / 2
        fcx, fcy = x + vx * geser, y + vy * geser
        poly = _poligon_label(fcx, fcy, foot_w, foot_h, ang)
        tabrak, keluar = _skor_footprint(poly, hindari, aman)
        darat = _fraksi_darat(land, fcx, fcy, foot_w, foot_h, ang)
        darat_luas = _fraksi_darat(land, fcx, fcy, foot_w + 36,
                                   foot_h + 36, ang)
        jarak = math.hypot(x - cx, y - cy)
        skor = (darat * 30000 + keluar * 20000 + tabrak * 9000
                + darat_luas * 650 + jarak * 0.10
                + abs(ang_pil - angle) ** 2 * 0.12)
        return dict(skor=skor, cx=x - (gox * ux - goy * uy),
                    cy=y - (gox * uy + goy * ux), glyph_cx=x,
                    glyph_cy=y, angle=ang_pil, sudut_layar=ang,
                    darat=darat, darat_luas=darat_luas,
                    tabrak=tabrak, keluar=keluar, jarak=jarak,
                    span=span, wave_gap=wave_gap, wave_row=wave_row,
                    glyph_w=gw, glyph_h=gh,
                    bbox=(min(p[0] for p in poly),
                          min(p[1] for p in poly),
                          max(p[0] for p in poly),
                          max(p[1] for p in poly)))

    awal = nilai(cx, cy, angle)
    if land is None and awal['tabrak'] == 0 and awal['keluar'] == 0:
        return awal
    radius = 340 if awal['darat'] > 0 else 96
    terbaik = awal
    for langkah, rad_cari, sudut_delta in ((20, radius, range(-10, 11, 5)),
                                           (4, 24, range(-4, 5, 2))):
        pusat = (terbaik['glyph_cx'], terbaik['glyph_cy'],
                 terbaik['angle']) if langkah == 4 else (cx, cy, angle)
        r = rad_cari
        for dy in range(-r, r + 1, langkah):
            for dx in range(-r, r + 1, langkah):
                if dx * dx + dy * dy > r * r:
                    continue
                for da in sudut_delta:
                    k = nilai(pusat[0] + dx, pusat[1] + dy,
                              pusat[2] + da if langkah == 4 else angle + da)
                    if k['skor'] < terbaik['skor']:
                        terbaik = k
    return terbaik


def draw_label_laut(layer, cx, cy, text, fnt, track, angle=5,
                    alpha=200, color=None, hindari=(), aman=None,
                    land=None):
    """Laut nomor 3 presisi: italic renggang sejajar dua garis
    ombak; footprint teks+ombak dicari di air (bila mask ada),
    di area aman, dan bebas tabrakan."""
    aman = _aman_default(layer, aman)
    tempat = tempat_label_laut(layer.size, cx, cy, text, fnt, track,
                               angle, hindari, aman, land)
    lay = _tracked_layer(text.upper(), fnt, track,
                         (color or SEA) + (alpha,))
    _put(layer, lay, tempat['cx'], tempat['cy'], angle=tempat['angle'])
    d = ImageDraw.Draw(layer)
    rad = math.radians(tempat['sudut_layar'])
    ux, uy = math.cos(rad), math.sin(rad)
    vx, vy = -math.sin(rad), math.cos(rad)
    for row in range(2):
        off = (tempat['glyph_h'] / 2 + tempat['wave_gap']
               + row * tempat['wave_row'])
        wcx = tempat['glyph_cx'] + vx * off
        wcy = tempat['glyph_cy'] + vy * off
        pts = []
        for i in range(61):
            u = -tempat['span'] / 2 + tempat['span'] * i / 60
            v = 3 * math.sin(i / 4.5 + row * 1.3)
            pts.append((wcx + u * ux + v * vx, wcy + u * uy + v * vy))
        d.line(pts, fill=(color or SEA) + (min(alpha, 150),),
               width=2, joint='curve')
    return tempat['bbox']


def label_peristiwa_box(cx, cy, text, fnt, track=0):
    """Kotak keep-out label peristiwa opsi C (label langsung di titik)."""
    d0 = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    w = d0.textlength(text, font=fnt) + track * max(0, len(text) - 1) + 16
    asc, desc = fnt.getmetrics()
    h = asc + desc + 14
    return (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)


def draw_label_peristiwa(layer, cx, cy, text, fnt, col, alpha=255):
    """Peristiwa opsi C: label langsung di titik, serif warna faksi,
    halo kertas; tanpa tag sobek. Kotaknya subjek keras keep-out."""
    lay = _tracked_layer(text, fnt, 0, tuple(col[:3]) + (alpha,),
                         halo_alpha=int(220 * alpha / 255))
    return _put(layer, lay, cx, cy)


def tahun_event(nama):
    """Tahun kecil sejajar nama kota penting dari nama pin event.

    Contoh "Baghdad 1258" -> "1258". Tahun terakhir 3-4 digit
    dipakai; tanpa tahun, label kota tetap satu tanpa tahun.
    """
    import re as _re
    m = _re.findall(r'(?<!\d)(\d{3,4})(?!\d)', str(nama))
    return m[-1] if m else ''


def event_kota_label(nama, hit, warna):
    """Info label tunggal event di kota penting nomor 3."""
    if not hit:
        return None
    return dict(kota=hit['kota'], tahun=tahun_event(nama),
                warna=tuple(warna[:3]))


def jarak_km(lon1, lat1, lon2, lat2):
    """Jarak haversine km untuk gate peristiwa/kota penting."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    h = (math.sin(dp / 2) ** 2
         + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2)
    return 2 * 6371.0 * math.asin(min(1.0, math.sqrt(h)))


def peristiwa_kota_penting(nama, lon, lat, cities, penting):
    """Kota penting yang disebut nama peristiwa, atau None.

    cities: [(nama, lon, lat, ...)], penting: nama kota penting.
    Bila cocok, peristiwa ditempel ke kastil kota itu (cincin +
    label), bukan titik kedua di koordinat geseran manual.
    Mengembalikan dict kota/lon/lat/jarak_km dari titik asal.
    """
    import re as _re
    import unicodedata as _ud

    def _norm(t):
        t = ''.join(c for c in _ud.normalize('NFD', str(t))
                    if _ud.category(c) != 'Mn')
        return _re.sub(r'[^a-z0-9]+', ' ', t.casefold()).strip()

    nama_n = ' ' + _norm(nama) + ' '
    penting_n = {_norm(x) for x in (penting or ())}
    for kota in cities or ():
        if not kota or len(kota) < 3:
            continue
        kota_n = _norm(kota[0])
        if kota_n not in penting_n:
            continue
        if (' ' + kota_n + ' ') in nama_n:
            return dict(kota=kota[0], lon=float(kota[1]),
                        lat=float(kota[2]),
                        jarak_km=jarak_km(lon, lat, kota[1], kota[2]))
    return None


def peringkat_label_negara(aktif, lord, nama):
    """Hierarki label negara/vassal region+tactical terkunci
    analisis Skipper 2026-12-21 22:14: negara aktif, vassal
    aktif (cerita), negara tetangga, vassal tetangga. Vassal
    tetangga tidak mengalahkan negara tetangga hanya karena
    poligonnya besar; label geografis (Mesopotamia/Persia)
    bukan label negara dan tidak memakai peringkat ini."""
    vassal = bool(lord) and lord != nama
    if aktif:
        return 1 if vassal else 0
    return 3 if vassal else 2
