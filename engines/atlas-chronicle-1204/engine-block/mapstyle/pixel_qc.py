"""Gate QC piksel frame hasil render 1920x1080 (review 2026-12-23).

Gate lama hanya memeriksa deklarasi config; cacat piksel nyata lolos
(cross di banner, sisa ring merah di castle disc, label tertutup
inset/legend, label terpotong border, bercak patch keputihan dekat
subtitle/legend, label bertumpuk antar-label, sungai putus sebelum
border). Modul ini memeriksa piksel frame jadi + deklarasi renderer
(label_rects, castle_discs, shields_polos, sungai). Tanpa globals
engine, tanpa menggambar; satu-satunya I/O adalah log JSON bila
log_path diberikan. numpy dipakai bila tersedia, fallback Pillow
murni (param pakai_numpy=False memaksa fallback, untuk tes).

Cakupan jujur (terukur 2026-12-23 atas lima PNG final dosis1/
grading-fix): mode piksel saja (tanpa deklarasi renderer) hanya
menangkap diff furniture, patch keputihan, blok krem panel nyasar,
sudut putih, dan inset hitam/kosong. Overlap antar-label
(Najaf/Kufa), label di bawah plakat (Gharraf), dan sungai putus
TIDAK bisa diputuskan dari PNG mentah: garis sungai region terlalu
pucat/tipis untuk dideteksi (0 komponen biru-kuat >=120px) dan
tactical terfragmen label/wash (19 komponen), jadi ketiganya butuh
metadata renderer (label_rects termasuk label sungai; sungai =
polyline + jenis ujung).

ELEMEN WAJIB (vonis Opus 2026-12-23: war/micro PASS lulus palsu
karena gate hanya mencari cacat, tidak mengecek yang hilang):
cek_elemen_wajib memeriksa per level label wajib (region: MONGOL
EMPIRE/ABBASID/MOSUL/Baghdad; tactical: MOSUL/ABBASID/Baghdad;
war/micro: Baghdad), judul, inset tidak hitam/kosong, legend,
kompas + scale bar war/micro, dan larangan banner di
world/war/micro (keputusan Skipper 2026-12-23: banner hanya
region+tactical; world juga tanpa inset/legend). Mode ketat
(default qc_frame + CLI) = elemen wajib yang tidak dinyatakan
renderer adalah ERROR *_TIDAK_TERPERIKSA, bukan PASS diam-diam;
mode longgar (ketat=False) menurunkannya jadi warn untuk diagnosis.
Log JSON mencatat cakupan + ketat per frame; preflight --final
menolak log yang ditulis longgar.

METADATA RENDERER (antarmuka Lane C; lane renderer mengisi):
dict, atau file sidecar JSON "<frame>.qc.json" untuk CLI:
  {"level": "tactical",
   "label_rects": [{"nama": "Najaf", "rect": [x0,y0,x1,y1],
                    "jenis": "kota|sungai|laut|wilayah",
                    "boleh_tumpuk": false}, ...],   # SEMUA label
                    # digambar, termasuk label sungai (Gharraf)
                    # dan sea; rect piksel frame 1920x1080
   "label_nama": ["MONGOL EMPIRE", ...],  # nama label tergambar
                    # bila rect belum tersedia (cek label wajib)
   "label_wajib": ["Baghdad", ...],       # timpa default level
   "sungai": [{"nama": "Tigris", "titik": [[x,y],...],
               "ujung_awal": "border|sumber|laut|muara|danau|sambung",
               "ujung_akhir": "border|...", "lebar_px": 3}, ...],
   "elemen": {"judul": [x0,y0,x1,y1], "inset": [...], "legend": [...],
              "subtitle": [...], "kompas": [...], "scale_bar": [...]},
                    # nilai null/false = dinyatakan TIDAK digambar;
                    # kunci hilang = tidak dinyatakan (ketat: ERROR)
   "banner_rects": [[x0,y0,x1,y1], ...],  # [] = dinyatakan tidak
                    # ada banner; kunci hilang = tidak dinyatakan
   "castle_discs": [...], "shields_polos": [...],
   "cut_scene_shots": [{shot data-shot+plan}, ...],
   "aturan_uji_cut_scene": {angka timpaan config episode}}
cut_scene_shots (opsional): metadata timing shot untuk gate
aturan UJI cut/scene (mapstyle.cut_scene_uji, vonis Skipper
2026-12-23 11:48); temuannya tingkat 'warn' saja, bukan FAIL
keras selama ASR belum jalan.
Status 2026-12-23: renderer baru menyediakan rect furniture
(judul/inset/legend/subtitle dari compose_ep2), rect label baked
tanpa nama, dan nama label wilayah/kota (RENDERED_LABELS).
Polyline sungai, rect banner, rect kompas/scale_bar, dan rect
label bernama (termasuk label sungai) MENUNGGU lane renderer;
sampai itu ada gate ketat FAIL *_TIDAK_TERPERIKSA apa adanya.

TITIK KAIT ENGINE (ditempel sesudah Lane A merge; lane B tidak
menyentuh block_engine.py): satu panggilan di run_gates
(block_engine.py ~baris 1997) dan/atau akhir render frame sampel:

    from mapstyle.pixel_qc import qc_frame
    temuan = qc_frame(
        frame_img, frame_tanpa_furniture_img,
        furniture={'judul': ..., 'inset': ..., 'legend': ...,
                   'subtitle': ...},        # rect persis renderer,
                                            # None = tidak digambar
        elemen={'kompas': ..., 'scale_bar': ...},  # war/micro wajib
        label_rects=RENDERED_LABELS,        # semua label digambar,
                                            # termasuk label sungai/sea
        label_nama=NAMA_LABEL_TERGAMBAR,    # untuk cek label wajib
        banner_rects=BANNER_TERGAMBAR,      # [] = tidak ada banner
        castle_discs=RENDERED_DISCS, shields_polos=RENDERED_SHIELDS,
        sungai=RENDERED_RIVERS,             # [{nama, titik, ujung_awal,
                                            #   ujung_akhir, lebar_px}]
        level=level, frame_id=kode_shot,
        log_path=out_dir)   # folder: nama log diturunkan per blok
    gagal = [t for t in temuan if t['tingkat'] == 'error']
    # gagal -> gate render FAIL; tingkat 'warn' dicatat, tidak memblokir.

NAMA LOG PER BLOK (nama_log_qc): blok bernomor N ->
qc-pixel-blok{N:02d}.json; prolog (blok 0, kode P) ->
qc-pixel-prolog.json. Tanpa penanda blok sama sekali = fallback
eksplisit nama lama NAMA_LOG_LAMA (qc-pixel-blok04.json) untuk
pemanggil lama. qc_frame(log_path=<folder>) menurunkan nama dari
param blok, atau dari frame_id (B5-07 -> blok05, P01a -> prolog);
log_path berupa file dipakai persis.

NILAI NON-RECT: dict furniture/elemen dari compose_ep2 juga membawa
judul_alpha (angka), panel_data_gate (list galat) dan banner_rects;
itu dipisahkan sebelum pemeriksaan kotak (pisah_furniture).

Konvensi rect: (x0, y0, x1, y1) eksklusif di x1/y1 (seperti PIL).
Setiap temuan: dict {kode, pesan, bbox, tingkat}. Tanpa temuan
tingkat error = PASS.
"""
import json
import math
import os
import re

from PIL import Image, ImageChops, ImageDraw

try:
    import numpy as _np
except Exception:  # pragma: no cover - lingkungan tanpa numpy
    _np = None

UKURAN_FRAME = (1920, 1080)
MARGIN_FURNITURE = 12          # ekor bayangan panel dipotong di rect+12
# Rect furniture terkunci 1080p (frame_furniture.py): inset 272x154
# kanan atas, legend selebar inset 20px di bawahnya (region tinggi
# acuan 112), judul center skala 0,90 y62 tinggi 108 (lebar maks
# sampai x1528, 32px sebelum inset), plakat subtitle dasar y1029
# box ~515x71 di tengah. Renderer boleh menyatakan rect persisnya
# sendiri lewat param furniture=; default ini keep-out konservatif.
FURNITURE_DEFAULT = {
    'judul': (392, 62, 1528, 170),
    'inset': (1560, 80, 1832, 234),
    'legend': (1560, 254, 1832, 366),
    'subtitle': (702, 958, 1218, 1029),
}
# Area aman label: di dalam tepi dalam border (kiri/kanan 56px dari
# tepi frame, atas y56; bawah 1024 di atas plakat subtitle).
AMAN_DEFAULT = (56, 56, 1864, 1024)
# Krem isi panel furniture (inset/legend/plakat). Blok solid warna ini
# di luar panel = shield/patch nyasar (shield krem di bawah legend
# region final 2026-12-23: bbox 31x32, isi 73%; halo kota 27x27 isi
# ~40% dan logo unit 25x25 tidak kena ambang ukuran+isi di bawah).
KREM_PANEL = (246, 239, 222)
# Nama log pemanggil lama tanpa penanda blok (fallback eksplisit saja,
# bukan nama untuk semua blok; lihat nama_log_qc).
NAMA_LOG_LAMA = 'qc-pixel-blok04.json'
NAMA_LOG_PROLOG = 'qc-pixel-prolog.json'
RE_KODE_PROLOG = re.compile(r'^P\d{1,2}[a-z]?(?![A-Za-z0-9])')
RE_KODE_BLOK = re.compile(r'^B(\d+)-')
# kunci rects compose_ep2 yang bukan kotak
KUNCI_NON_RECT = ('judul_alpha', 'panel_data_gate', 'banner_rects')
# nama elemen yang nilainya wajib kotak (angka di sini = rect rusak)
NAMA_ELEMEN_RECT = ('judul', 'inset', 'legend', 'subtitle', 'kompas',
                    'scale_bar', 'panel_data', 'tahun_pojok')
# Elemen wajib per level (vonis Opus 2026-12-23 + keputusan Skipper
# banner hanya region+tactical). Subtitle tidak wajib: jeda napas
# hening memang tanpa plakat; rect subtitle yang dinyatakan tetap
# dicek tidak kosong. Label wajib default Blok 4 Baghdad; shot lain
# menimpa lewat label_wajib/metadata/config label_wajib_gate.
ELEMEN_WAJIB_LEVEL = {
    'world': ('judul',),
    'region': ('judul', 'inset', 'legend'),
    'tactical': ('judul', 'inset', 'legend'),
    'war': ('judul', 'inset', 'legend', 'kompas', 'scale_bar'),
    'micro': ('judul', 'inset', 'legend', 'kompas', 'scale_bar'),
}
ELEMEN_TERLARANG_LEVEL = {
    'world': ('inset', 'legend'),
    'region': (), 'tactical': (), 'war': (), 'micro': (),
}
BANNER_LEVEL_BOLEH = ('region', 'tactical')
LABEL_WAJIB_LEVEL = {
    'world': (),
    'region': ('MONGOL EMPIRE', 'ABBASID', 'MOSUL', 'Baghdad'),
    'tactical': ('MOSUL', 'ABBASID', 'Baghdad'),
    'war': ('Baghdad',),
    'micro': ('Baghdad',),
}
# Nama tergambar yang sah untuk label wajib (bentuk pendek frame
# terkunci); 'Mongols' entri legend TIDAK dihitung label wilayah.
# Label kota micro wajib dekat kotanya (Skipper 2026-12-23 11:00
# 'keterangan nama kota baghdadnya terlalu jauh'): jarak rect label
# ke anchor tepi kota/denah <=72px pada frame 1920x1080.
MAKS_JARAK_LABEL_KOTA_MICRO_PX = 72
ALIAS_LABEL_WAJIB = {
    'mongol empire': {'mongol empire', 'mongol'},
    'abbasid': {'abbasid', 'abbasid caliphate'},
    'mosul': {'mosul'},
    'baghdad': {'baghdad'},
}


def _temuan(kode, pesan, bbox, tingkat='error'):
    return dict(kode=kode, pesan=pesan, tingkat=tingkat,
                bbox=tuple(int(round(v)) for v in bbox) if bbox else None)


def nama_log_qc(blok=None):
    """Nama file log QC piksel untuk satu blok. blok: int / str angka
    (0 = prolog), 'prolog', atau None = pemanggil lama tanpa penanda
    blok (NAMA_LOG_LAMA). Penanda lain = ValueError, bukan diam-diam
    jatuh ke nama blok lain."""
    if blok is None:
        return NAMA_LOG_LAMA
    if str(blok).strip().lower() == 'prolog':
        return NAMA_LOG_PROLOG
    n = int(blok)
    if n < 0:
        raise ValueError('nomor blok negatif: %r' % (blok,))
    return NAMA_LOG_PROLOG if n == 0 else 'qc-pixel-blok%02d.json' % n


def blok_dari_kode(kode):
    """0 untuk kode prolog (P01, P01a), N untuk B<N>-.., selain itu
    None (tidak ditebak)."""
    kode = str(kode or '')
    if RE_KODE_PROLOG.match(kode):
        return 0
    m = RE_KODE_BLOK.match(kode)
    return int(m.group(1)) if m else None


def _rect_aman(r):
    """_rect, atau None bila rusak (pemanggil yang melaporkan)."""
    try:
        vals = _rect(r)
    except (TypeError, ValueError):
        return None
    return vals if all(math.isfinite(v) for v in vals) else None


def pisah_furniture(furniture):
    """Pisahkan dict rects renderer jadi (rect, lain, temuan).

    rect: nama -> kotak sah, None/False (tidak digambar) atau True
    (ada tanpa kotak). lain: nilai non-rect (judul_alpha,
    panel_data_gate, banner_rects, angka tak dikenal). temuan:
    FURNITURE_RECT_RUSAK untuk kotak rusak / judul_alpha bukan angka
    0..1, PANEL_DATA_GATE untuk galat panel yang dinyatakan renderer."""
    rect, lain, temuan = {}, {}, []
    for nama, r in (furniture or {}).items():
        angka = isinstance(r, (int, float)) and not isinstance(r, bool)
        if nama == 'judul_alpha':
            if r is None:
                continue
            if angka and 0.0 <= r <= 1.0:
                lain[nama] = float(r)
            else:
                temuan.append(_temuan(
                    'FURNITURE_RECT_RUSAK',
                    'judul_alpha %r bukan angka 0..1' % (r,), None))
        elif nama in KUNCI_NON_RECT:
            lain[nama] = r
            if nama == 'panel_data_gate':
                for galat in ([r] if isinstance(r, str) else r or []):
                    temuan.append(_temuan(
                        'PANEL_DATA_GATE', 'panel data: %s' % galat, None))
        elif r is None or isinstance(r, bool):
            rect[nama] = r
        elif angka and nama not in NAMA_ELEMEN_RECT:
            lain[nama] = r
        elif _rect_aman(r) is None:
            temuan.append(_temuan(
                'FURNITURE_RECT_RUSAK',
                'rect %r rusak: %r' % (nama, r), None))
        else:
            rect[nama] = r
    return rect, lain, temuan


def _rect(r):
    if isinstance(r, dict):
        r = r.get('rect') or r.get('bbox')
    vals = tuple(float(v) for v in r)
    if len(vals) != 4:
        raise ValueError('rect harus 4 angka [x0,y0,x1,y1], dapat %r' % (r,))
    return vals


def _irisan(a, b):
    if not a or not b or len(a) < 4 or len(b) < 4:
        return None
    x0, y0 = max(a[0], b[0]), max(a[1], b[1])
    x1, y1 = min(a[2], b[2]), min(a[3], b[3])
    return (x0, y0, x1, y1) if x1 > x0 and y1 > y0 else None


def furniture_rects(furniture=None, level='region'):
    """Rect furniture efektif: default terkunci ditimpa deklarasi
    renderer per nama (nilai None = panel tidak ada, rect dibuang).
    level selain region: legend tinggi 173; world tanpa legend
    (terkunci) kecuali renderer menyatakan rect-nya sendiri."""
    out = dict(FURNITURE_DEFAULT)
    if level != 'region':
        x0, y0, x1, _ = out['legend']
        out['legend'] = (x0, y0, x1, y0 + 173)
    if level == 'world':
        del out['legend']
    for nama, r in pisah_furniture(furniture)[0].items():
        if r is None or r is False:
            out.pop(nama, None)
        elif r is not True:     # True = ada tanpa kotak: pakai default
            out[nama] = _rect(r)
    return out


# ---- 1. diff dengan vs tanpa furniture -----------------------------
def cek_diff_furniture(frame, frame_tanpa, furniture=None,
                       margin=MARGIN_FURNITURE, toleransi=0,
                       pakai_numpy=None, level='region'):
    """Piksel berubah di luar rect furniture+margin harus 0.

    Menangkap patch/harmonisasi yang dilukis SESUDAH furniture
    (mis. bercak penutup label) di area peta. Di dalam rect+margin
    perubahan bebas (panel, bayangan blur yang dipotong di +12)."""
    if frame.size != frame_tanpa.size:
        return [_temuan('DIFF_UKURAN_BEDA',
                        'frame %s vs tanpa-furniture %s'
                        % (frame.size, frame_tanpa.size), None)]
    rects = furniture_rects(furniture, level=level)
    if pakai_numpy is None:
        pakai_numpy = _np is not None
    if pakai_numpy and _np is not None:
        a = _np.asarray(frame.convert('RGB'))
        b = _np.asarray(frame_tanpa.convert('RGB'))
        if toleransi:
            berubah = (_np.abs(a.astype(_np.int16)
                               - b.astype(_np.int16)).max(axis=2) > toleransi)
        else:
            berubah = (a != b).any(axis=2)
        for r in rects.values():
            x0 = max(0, int(r[0]) - margin); y0 = max(0, int(r[1]) - margin)
            x1 = min(frame.width, int(r[2]) + margin)
            y1 = min(frame.height, int(r[3]) + margin)
            berubah[y0:y1, x0:x1] = False
        n = int(berubah.sum())
        if not n:
            return []
        ys, xs = _np.where(berubah)
        bbox = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    else:
        diff = ImageChops.difference(frame.convert('RGB'),
                                     frame_tanpa.convert('RGB'))
        mask = diff.convert('L').point(
            lambda v: 255 if v > toleransi else 0)
        d = ImageDraw.Draw(mask)
        for r in rects.values():
            d.rectangle([r[0] - margin, r[1] - margin,
                         r[2] + margin - 1, r[3] + margin - 1], fill=0)
        bbox = mask.getbbox()
        if bbox is None:
            return []
        n = mask.histogram()[255]
    return [_temuan('DIFF_DI_LUAR_FURNITURE',
                    '%d piksel berubah di luar rect furniture+margin '
                    '%dpx (patch/harmonisasi sesudah furniture?)'
                    % (n, margin), bbox)]


# ---- 2. rect label vs furniture + area aman border -----------------
def cek_label_rects(label_rects, furniture=None, aman=AMAN_DEFAULT,
                    level='region'):
    """Rect label yang dinyatakan renderer tidak boleh beririsan
    inset/legend/judul/subtitle (label tertutup) dan tidak boleh
    keluar area aman border (label terpotong).

    label_rects: iterable dict {nama|text, rect|bbox} atau tuple rect."""
    rects = furniture_rects(furniture, level=level)
    out = []
    for lab in label_rects or []:
        nama = ''
        if isinstance(lab, dict):
            nama = lab.get('nama') or lab.get('text') or lab.get('name') or ''
        try:
            r = _rect(lab)
        except (TypeError, ValueError) as e:
            out.append(_temuan('LABEL_RECT_RUSAK',
                               'label %r rect rusak: %s' % (nama, e), None))
            continue
        for fnama, fr in rects.items():
            hit = _irisan(r, fr)
            if hit:
                out.append(_temuan(
                    'LABEL_TERTUTUP_FURNITURE',
                    'label %r beririsan %s %s seluas %dx%dpx'
                    % (nama, fnama, tuple(int(v) for v in fr),
                       hit[2] - hit[0], hit[3] - hit[1]), hit))
        if (r[0] < aman[0] or r[1] < aman[1]
                or r[2] > aman[2] or r[3] > aman[3]):
            out.append(_temuan(
                'LABEL_KELUAR_AREA_AMAN',
                'label %r rect %s keluar area aman border %s '
                '(terpotong border?)'
                % (nama, tuple(int(v) for v in r), aman), r))
    return out


# ---- 2b. overlap antar-label ---------------------------------------
def cek_overlap_label(label_rects, ambang_px=4, ambang_fraksi=0.04):
    """Dua rect label yang dinyatakan renderer tidak boleh bertumpuk
    berarti (kasus Najaf/Kufa + label sungai di tactical final).
    Butuh label_rects dari renderer, termasuk label sungai/sea:
    dari PNG mentah tumpukan teks tidak bisa diputuskan.

    Irisan kena bila lebar dan tinggi irisan >= ambang_px DAN luas
    irisan >= ambang_fraksi luas label yang lebih kecil (sentuhan
    halo 1-3px sah). Label berflag boleh_tumpuk/overlap_ok=True
    dikecualikan (mis. label di atas disc yang memang dirancang);
    deklarasi duplikat persis (nama+rect sama) dihitung sekali."""
    labs, terlihat = [], set()
    for lab in label_rects or []:
        nama = ''
        boleh = False
        if isinstance(lab, dict):
            nama = lab.get('nama') or lab.get('text') or lab.get('name') or ''
            boleh = bool(lab.get('boleh_tumpuk') or lab.get('overlap_ok'))
        r = _rect_aman(lab)
        if r is None:
            continue        # LABEL_RECT_RUSAK dari cek_label_rects
        kunci = (nama, r)
        if kunci in terlihat:
            continue
        terlihat.add(kunci)
        labs.append((nama, r, boleh))
    out = []
    for i in range(len(labs)):
        for j in range(i + 1, len(labs)):
            (na, ra, ba), (nb, rb, bb) = labs[i], labs[j]
            if ba or bb:
                continue
            hit = _irisan(ra, rb)
            if not hit:
                continue
            w, h = hit[2] - hit[0], hit[3] - hit[1]
            luas_min = min((ra[2] - ra[0]) * (ra[3] - ra[1]),
                           (rb[2] - rb[0]) * (rb[3] - rb[1]))
            if w >= ambang_px and h >= ambang_px \
                    and luas_min > 0 and w * h >= ambang_fraksi * luas_min:
                out.append(_temuan(
                    'LABEL_TUMPANG_TINDIH',
                    'label %r dan %r bertumpuk %dx%dpx (%.0f%% label '
                    'lebih kecil)'
                    % (na, nb, w, h, 100.0 * w * h / luas_min), hit))
    return out


# ---- 2c. jarak label kota micro ke anchor kotanya -------------------
def cek_jarak_label_kota(label_rects, level='region'):
    """Label micro ber-anchor_kota tidak boleh melayang jauh dari kota.

    Renderer menyatakan anchor_kota=[x,y] (tepi denah/kota terdekat,
    px frame 1920x1080) dan boleh menimpa batas lewat
    maks_jarak_anchor_px. Jarak diukur rect-ke-titik, bukan pusat-ke-
    pusat, supaya label tepat di atas dinding kota sah. Kasus asal:
    Baghdad 1258 micro 20 km di y_frac 0,194, kota di ~0,57."""
    if level != 'micro':
        return []
    out = []
    for lab in label_rects or []:
        if not isinstance(lab, dict):
            continue
        anchor = lab.get('anchor_kota') or lab.get('anchor')
        if not anchor:
            continue
        nama = lab.get('nama') or lab.get('text') or lab.get('name') or ''
        r = _rect_aman(lab)
        if r is None:
            continue
        ax, ay = float(anchor[0]), float(anchor[1])
        dx = max(r[0] - ax, 0.0, ax - r[2])
        dy = max(r[1] - ay, 0.0, ay - r[3])
        jarak = (dx * dx + dy * dy) ** 0.5
        maks = float(lab.get('maks_jarak_anchor_px')
                     or MAKS_JARAK_LABEL_KOTA_MICRO_PX)
        if jarak > maks:
            out.append(_temuan(
                'LABEL_KOTA_TERLALU_JAUH',
                'label kota micro %r berjarak %.0fpx dari anchor kota '
                '(%.0f,%.0f), maks %.0fpx/1920 (Skipper 2026-12-23 '
                '11:00 label nama kota terlalu jauh)'
                % (nama, jarak, ax, ay, maks), r))
    return out


# ---- 3. sisa ring merah di castle disc -----------------------------
def _merah_kuat(px):
    r, g, b = px[:3]
    return r > 150 and r - g > 60 and r - b > 60


def cek_ring_castle(frame, castle_discs, pakai_numpy=None):
    """Castle disc terkunci TANPA ring (EVENT_KOTA_RING=None).

    castle_discs: iterable dict {cx|x, cy|y, r} atau tuple (cx,cy,r)
    yang dinyatakan renderer. Annulus r+2 .. r+max(6, 0,6r) di luar
    disc tidak boleh berisi piksel merah kuat berarti (>8% annulus):
    sisa ring event lama. Disc merahnya sendiri di dalam r bebas."""
    out = []
    img = frame.convert('RGB')
    for disc in castle_discs or []:
        if isinstance(disc, dict):
            cx = disc.get('cx', disc.get('x')); cy = disc.get('cy', disc.get('y'))
            r = disc['r']
        else:
            cx, cy, r = disc
        r_luar = r + max(6.0, 0.6 * r)
        x0 = max(0, int(cx - r_luar)); y0 = max(0, int(cy - r_luar))
        x1 = min(img.width, int(cx + r_luar) + 1)
        y1 = min(img.height, int(cy + r_luar) + 1)
        crop = img.crop((x0, y0, x1, y1))
        merah = total = 0
        if (pakai_numpy or pakai_numpy is None) and _np is not None \
                and pakai_numpy is not False:
            a = _np.asarray(crop).astype(int)
            yy, xx = _np.mgrid[y0:y1, x0:x1]
            d2 = (xx - cx) ** 2 + (yy - cy) ** 2
            ann = (d2 > (r + 2) ** 2) & (d2 <= r_luar ** 2)
            kuat = (a[:, :, 0] > 150) & (a[:, :, 0] - a[:, :, 1] > 60) \
                & (a[:, :, 0] - a[:, :, 2] > 60)
            total = int(ann.sum()); merah = int((ann & kuat).sum())
        else:
            px = crop.load()
            for yy in range(y0, y1):
                for xx in range(x0, x1):
                    d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                    if (r + 2) ** 2 < d2 <= r_luar ** 2:
                        total += 1
                        if _merah_kuat(px[xx - x0, yy - y0]):
                            merah += 1
        if total and merah > 0.08 * total:
            out.append(_temuan(
                'SISA_RING_MERAH_CASTLE',
                '%d/%d piksel annulus di luar castle disc (%.0f,%.0f,r=%.0f) '
                'merah kuat; disc terkunci tanpa ring'
                % (merah, total, cx, cy, r),
                (cx - r_luar, cy - r_luar, cx + r_luar, cy + r_luar)))
    return out


# ---- 4. shield polos yang dinyatakan (cross di banner) -------------
def cek_shield_polos(frame, shields_polos):
    """Shield yang dinyatakan renderer POLOS (mis. Abbasid hitam,
    Mongol putih) harus nyaris seragam di interiornya. Cross/gambar
    lain yang menyusup = piksel kontras jauh dari warna dominan
    >12% interior. Hanya untuk shield berdeklarasi polos; shield
    heraldik terverifikasi memang berpola dan tidak diperiksa."""
    out = []
    img = frame.convert('RGB')
    for sh in shields_polos or []:
        nama = sh.get('nama', '') if isinstance(sh, dict) else ''
        r = _rect_aman(sh)
        if r is None:
            out.append(_temuan('FURNITURE_RECT_RUSAK',
                               'rect shield polos %r rusak' % (nama,), None))
            continue
        w, h = r[2] - r[0], r[3] - r[1]
        inset = max(2.0, 0.2 * min(w, h))
        box = (int(r[0] + inset), int(r[1] + inset),
               int(r[2] - inset), int(r[3] - inset))
        if box[2] <= box[0] or box[3] <= box[1]:
            continue
        px = list(img.crop(box).getdata())
        med = tuple(sorted(p[c] for p in px)[len(px) // 2] for c in range(3))
        kontras = sum(1 for p in px
                      if max(abs(p[c] - med[c]) for c in range(3)) > 60)
        if kontras > 0.12 * len(px):
            out.append(_temuan(
                'SHIELD_POLOS_BERPATTERN',
                'shield polos %r: %d/%d piksel interior kontras dari '
                'warna dominan %s (cross/gambar menyusup?)'
                % (nama, kontras, len(px), med), r))
    return out



# ---- 4b. land parchment dosis+1 / range coklat terkunci ----------
# Target median land region+tactical = war (242,215,167)
# (Skipper 2026-12-23 19:48, menggantikan region 241,220,163 /
# tactical 241,221,162 yang kurang coklat),
# range coklat RGB aturan (Skipper 2026-12-23 07:10, RANGE_COKLAT
# mapstyle/regrading_war_micro.py). Median seluruh frame TIDAK sah
# sesudah wash dosis +1 (bukan HARD H3) (vonis 09:26): wash fill pekat menutupi
# sebagian besar daratan, median sat<0,45 frame produksi Blok 4
# (231,213,157)/(224,216,163) mengukur wash, bukan land. Yang
# diukur di sini = parchment daratan non-wash: crop body di luar
# inset/legend/subtitle, piksel tan R>G>B, R-G 8..45, G-B 30..85,
# rerata kanal >175 (membuang sea biru B>R, wash jenuh teal/
# hijau/pink, tinta gelap, titik merah). Metode sama mereproduksi
# frame terkunci (242,220,162)/(242,221,162) dan produksi lane A
# (243,213,155)/(247,216,160) di dalam range: grade dosis+1
# memang terpasang di layer base, wash dosis +1 yang menutupi median.
# Semua level (preventif acuan tunggal Skipper 2026-12-23 19:25):
# target = tools/acuan-terkunci.json, toleransi +-(8,8,10).
RANGE_COKLAT_LAND = {
    'world': ((242, 215, 167), (234, 207, 157), (250, 223, 177)),
    'region': ((242, 215, 167), (234, 207, 157), (250, 223, 177)),
    'tactical': ((242, 215, 167), (234, 207, 157), (250, 223, 177)),
    'war': ((242, 215, 167), (234, 207, 157), (250, 223, 177)),
    'micro': ((245, 218, 170), (237, 210, 160), (253, 226, 180)),
}


def median_land_parchment(frame, crop=(80, 120, 1540, 940)):
    """(median RGB, n) parchment daratan non-wash; lihat catatan
    RANGE_COKLAT_LAND. Tanpa numpy: sampling langkah 2px."""
    img = frame.convert('RGB').crop(crop)
    if _np is None:   # fallback Pillow murni, sampling 2px
        px = [img.getpixel((x, y)) for y in range(0, img.height, 2)
              for x in range(0, img.width, 2)]
        sel = [q for q in px if q[0] > q[1] > q[2]
               and 8 <= q[0] - q[1] <= 45 and 30 <= q[1] - q[2] <= 85
               and sum(q) / 3.0 > 175]
        if len(sel) < 1250:
            return None, len(sel)
        return tuple(sorted(q[c] for q in sel)[len(sel) // 2]
                     for c in range(3)), len(sel)
    a = _np.asarray(img).reshape(-1, 3).astype(int)
    sel = a[(a[:, 0] > a[:, 1]) & (a[:, 1] > a[:, 2])
            & ((a[:, 0] - a[:, 1]) >= 8) & ((a[:, 0] - a[:, 1]) <= 45)
            & ((a[:, 1] - a[:, 2]) >= 30) & ((a[:, 1] - a[:, 2]) <= 85)
            & (a.mean(axis=1) > 175)]
    if len(sel) < 5000:
        return None, int(len(sel))
    return tuple(int(round(v)) for v in _np.median(sel, axis=0)), int(len(sel))


def cek_coklat_land(frame, level='region'):
    """Median tan parchment wajib di range coklat acuan terkunci
    semua level (manifest tools/acuan-terkunci.json, preventif
    Skipper 2026-12-23 19:25)."""
    if level not in RANGE_COKLAT_LAND:
        return []
    target, lo, hi = RANGE_COKLAT_LAND[level]
    med, n = median_land_parchment(frame)
    if med is None:
        return [_temuan(
            'COKLAT_LAND_TIDAK_TERUKUR',
            'parchment daratan non-wash %s hanya %d piksel; median '
            'land dosis+1 tidak terbukti (wash menutupi semua?)'
            % (level, n), None)]
    if not all(lo[i] <= med[i] <= hi[i] for i in range(3)):
        return [_temuan(
            'COKLAT_LAND_DI_LUAR_RANGE',
            'median land parchment non-wash %s %s (n=%d) di luar '
            'range coklat terkunci %s..%s target dosis+1 %s; '
            'grading base dosis+1 tidak terpasang/berbeda?'
            % (level, med, n, lo, hi, target), None)]
    return []


# ---- 5. bercak patch persegi keputihan dekat subtitle/legend -------
def _zona_patch(furniture, level='region'):
    rects = furniture_rects(furniture, level=level)
    zona = []
    for nama, (dx, dy0, dy1) in (('subtitle', (280, 100, 40)),
                                  ('legend', (110, 60, 110))):
        if nama not in rects:      # mis. world tanpa legend
            continue
        x0, y0, x1, y1 = rects[nama]
        zona.append((nama, (max(0, x0 - dx), max(0, y0 - dy0),
                            min(UKURAN_FRAME[0], x1 + dx),
                            min(UKURAN_FRAME[1], y1 + dy1))))
    return zona, rects


def _komponen_pucat(mask, w, h):
    """Komponen terhubung (4-arah) dari mask set {(x,y)}; hasil
    daftar (bbox, jumlah_piksel)."""
    sisa = set(mask)
    out = []
    while sisa:
        awal = sisa.pop()
        tumpuk, sel = [awal], [awal]
        while tumpuk:
            x, y = tumpuk.pop()
            for nb in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if nb in sisa:
                    sisa.discard(nb); tumpuk.append(nb); sel.append(nb)
        xs = [c[0] for c in sel]; ys = [c[1] for c in sel]
        out.append(((min(xs), min(ys), max(xs) + 1, max(ys) + 1), len(sel)))
    return out


def cek_patch_keputihan(frame, furniture=None, pakai_numpy=None,
                        level='region'):
    """Heuristik konservatif bercak patch persegi keputihan di zona
    dekat subtitle/legend: komponen piksel nyaris putih tak jenuh
    (min kanal >=238, rentang kanal <=16) berbentuk persegi panjang
    tepi lurus (isi bbox >=85%, >=40x24px) yang jauh lebih pucat
    (luminansi +>=20) dari cincin sekelilingnya di luar furniture.

    Temuan, bukan vonis mutlak: salju/awan/garam terang sah yang
    persegi bisa ikut tertangkap; mata manusia yang memvonis.
    Patch yang hanya memucatkan parchment tanpa mendekati putih
    TIDAK tertangkap heuristik ini (cek diff yang menangkapnya).

    Pasangan heuristiknya: blok solid krem panel (KREM_PANEL +-7)
    >=28x28px isi bbox >=60% di zona yang sama, di luar furniture =
    BLOK_KREM_PANEL (shield krem nyasar di bawah legend region
    final 2026-12-23 lolos mask keputihan karena min kanal 222 dan
    rentang kanal 24; halo kota isi ~40% dan logo unit 25x25px
    berada di bawah ambang)."""
    img = frame.convert('RGB')
    zona, rects = _zona_patch(furniture, level)
    out, terlihat = [], set()
    for nama, z in zona:
        zx0, zy0, zx1, zy1 = (int(v) for v in z)
        crop = img.crop((zx0, zy0, zx1, zy1))
        w, h = crop.size
        if pakai_numpy is not False and _np is not None:
            a = _np.asarray(crop).astype(int)
            pucat = (a.min(axis=2) >= 238) & \
                (a.max(axis=2) - a.min(axis=2) <= 16)
            for fnama, fr in rects.items():   # furniture sendiri bebas
                x0 = max(0, int(fr[0]) - zx0); y0 = max(0, int(fr[1]) - zy0)
                x1 = min(w, int(fr[2]) - zx0); y1 = min(h, int(fr[3]) - zy0)
                if x1 > x0 and y1 > y0:
                    pucat[y0:y1, x0:x1] = False
            ys, xs = _np.where(pucat)
            mask = set(zip(xs.tolist(), ys.tolist()))
        else:
            px = crop.load()
            mask = set()
            for yy in range(h):
                for xx in range(w):
                    p = px[xx, yy]
                    if min(p) >= 238 and max(p) - min(p) <= 16 and not any(
                            fr[0] <= zx0 + xx < fr[2]
                            and fr[1] <= zy0 + yy < fr[3]
                            for fr in rects.values()):
                        mask.add((xx, yy))
        if len(mask) > 0.6 * w * h:
            continue      # zona memang latar putih, bukan bercak
        for (bx0, by0, bx1, by1), n in _komponen_pucat(mask, w, h):
            bw, bh = bx1 - bx0, by1 - by0
            if bw < 40 or bh < 24 or n < 0.85 * bw * bh:
                continue
            bbox = (zx0 + bx0, zy0 + by0, zx0 + bx1, zy0 + by1)
            if bbox in terlihat:
                continue
            # luminansi cincin sekeliling (lebar 10px, luar furniture)
            cincin = []
            px = img.load()
            for yy in range(max(0, bbox[1] - 10), min(img.height, bbox[3] + 10)):
                for xx in range(max(0, bbox[0] - 10), min(img.width, bbox[2] + 10)):
                    if bbox[0] <= xx < bbox[2] and bbox[1] <= yy < bbox[3]:
                        continue
                    if any(fr[0] <= xx < fr[2] and fr[1] <= yy < fr[3]
                           for fr in rects.values()):
                        continue
                    cincin.append(sum(px[xx, yy]) / 3.0)
            if not cincin:
                continue
            lum_patch = 245.0     # lantai mask pucat, konservatif
            lum_cincin = sum(cincin) / len(cincin)
            if lum_patch - lum_cincin < 20:
                continue
            terlihat.add(bbox)
            out.append(_temuan(
                'PATCH_KEPUTIHAN',
                'blok persegi keputihan %dx%dpx dekat %s, luminansi '
                'cincin sekitar %.0f (patch penutup?)'
                % (bw, bh, nama, lum_cincin), bbox))
    # blok solid krem panel di luar furniture (shield/patch nyasar)
    terlihat_krem = set()
    for nama, z in zona:
        zx0, zy0, zx1, zy1 = (int(v) for v in z)
        crop = img.crop((zx0, zy0, zx1, zy1))
        w, h = crop.size
        if pakai_numpy is not False and _np is not None:
            a = _np.asarray(crop).astype(int)
            krem = (abs(a - _np.array(KREM_PANEL)).max(axis=2) <= 7)
            for fr in rects.values():         # panel furniture sendiri bebas
                x0 = max(0, int(fr[0]) - zx0); y0 = max(0, int(fr[1]) - zy0)
                x1 = min(w, int(fr[2]) - zx0); y1 = min(h, int(fr[3]) - zy0)
                if x1 > x0 and y1 > y0:
                    krem[y0:y1, x0:x1] = False
            ys, xs = _np.where(krem)
            mask = set(zip(xs.tolist(), ys.tolist()))
        else:
            px = crop.load()
            mask = set()
            for yy in range(h):
                for xx in range(w):
                    p = px[xx, yy]
                    if max(abs(p[c] - KREM_PANEL[c]) for c in range(3)) <= 7 \
                            and not any(fr[0] <= zx0 + xx < fr[2]
                                        and fr[1] <= zy0 + yy < fr[3]
                                        for fr in rects.values()):
                        mask.add((xx, yy))
        for (bx0, by0, bx1, by1), n in _komponen_pucat(mask, w, h):
            bw, bh = bx1 - bx0, by1 - by0
            bbox = (zx0 + bx0, zy0 + by0, zx0 + bx1, zy0 + by1)
            if bw < 28 or bh < 28 or n < 0.60 * bw * bh \
                    or bbox in terlihat_krem:
                continue
            terlihat_krem.add(bbox)
            out.append(_temuan(
                'BLOK_KREM_PANEL',
                'blok solid krem panel %dx%dpx (isi %.0f%%) dekat %s '
                'di luar panel furniture (shield/patch nyasar?)'
                % (bw, bh, 100.0 * n / (bw * bh), nama), bbox))
    return out


# ---- 6. sudut luar frame putih -------------------------------------
def cek_sudut_putih(frame, ukuran=6, ambang=240):
    """Empat sudut luar frame harus putih (BORDER_FILL_LUAR).
    Blok ukuran x ukuran di tiap sudut: semua piksel min kanal
    >= ambang."""
    img = frame.convert('RGB')
    W, H = img.size
    out = []
    for nama, box in (('kiri-atas', (0, 0, ukuran, ukuran)),
                      ('kanan-atas', (W - ukuran, 0, W, ukuran)),
                      ('kiri-bawah', (0, H - ukuran, ukuran, H)),
                      ('kanan-bawah', (W - ukuran, H - ukuran, W, H))):
        px = list(img.crop(box).getdata())
        terburuk = min(min(p) for p in px)
        if terburuk < ambang:
            out.append(_temuan(
                'SUDUT_TIDAK_PUTIH',
                'sudut %s tidak putih: min kanal terburuk %d < %d'
                % (nama, terburuk, ambang), box))
    return out


# ---- 7. sungai putus (polyline deklarasi renderer) ------------------
UJUNG_SAH = {'laut', 'muara', 'danau', 'sumber', 'sambung'}


def _sungai_norm(entri):
    if isinstance(entri, dict):
        titik = entri.get('titik') or entri.get('points') \
            or entri.get('polyline') or []
        return (entri.get('nama') or entri.get('name') or '',
                [(float(x), float(y)) for x, y in titik],
                entri.get('ujung_awal'), entri.get('ujung_akhir'),
                float(entri.get('lebar_px') or 3))
    return ('', [(float(x), float(y)) for x, y in entri], None, None, 3.0)


def _di_rect(x, y, rects):
    return any(r[0] <= x < r[2] and r[1] <= y < r[3] for r in rects)


def _jarak_border(x, y, aman):
    return min(x - aman[0], aman[2] - x, y - aman[1], aman[3] - y)


def _piksel_sungai(p):
    """Biru sungai/sea-wash: B jelas di atas R. Parchment/wash tan
    B-R negatif; wash teal wilayah B-R ~11 di bawah ambang 16."""
    r, g, b = p[:3]
    return b - r >= 16 and b >= 85 and b >= g - 10


def cek_sungai_putus(frame, sungai, furniture=None, aman=AMAN_DEFAULT,
                     label_rects=(), tol_border=24, celah_maks_px=28,
                     pakai_numpy=None, level='region'):
    """Sungai yang dinyatakan renderer tidak boleh putus.

    sungai: iterable dict {nama, titik:[(x,y),...] polyline piksel
    frame, ujung_awal/ujung_akhir, lebar_px} (atau list titik saja).
    Jenis ujung: 'border' (wajib mencapai tepi area aman border
    dalam tol_border px), 'laut'/'muara'/'danau'/'sumber'/'sambung'
    (berhenti di interior sah), None (belum dideklarasikan).

    Tiga cek: (1) ujung 'border' yang berhenti di interior =
    SUNGAI_PUTUS_SEBELUM_BORDER; (2) ujung tanpa deklarasi yang
    berhenti jauh dari border/furniture dan tidak menyambung sungai
    lain = SUNGAI_UJUNG_INTERIOR tingkat warn (minta deklarasi
    sumber/muara, bukan vonis putus); (3) kontinuitas piksel
    sepanjang polyline: celah tanpa piksel biru sungai > celah_maks_px
    berurutan di luar furniture/label = SUNGAI_PUTUS_CELAH (garis
    tertutup patch/label yang digambar sesudahnya). Sampel di bawah
    furniture/label tidak dinilai dan memutus hitungan celah, jadi
    sungai yang lewat bawah inset/plakat tidak kena.

    Tanpa deklarasi sungai fungsi ini tidak memeriksa apa pun:
    deteksi garis sungai dari PNG mentah tidak andal (lihat
    docstring modul), dan qc_frame mencatatnya di cakupan log."""
    img = frame.convert('RGB')
    furn = list(furniture_rects(furniture, level=level).values())
    lab = [r for r in (_rect_aman(l) for l in label_rects or []) if r]
    norm = [_sungai_norm(s) for s in sungai or []]
    semua_titik = [t for _, titik, _, _, _ in norm for t in titik]
    out = []
    for nama, titik, ua, ub, lebar in norm:
        if len(titik) < 2:
            out.append(_temuan(
                'SUNGAI_TANPA_TITIK',
                'sungai %r dideklarasikan tanpa polyline >=2 titik'
                % nama, None, tingkat='warn'))
            continue
        for ujung, (x, y) in ((ua, titik[0]), (ub, titik[-1])):
            jb = _jarak_border(x, y, aman)
            if ujung == 'border':
                if jb > tol_border and not _di_rect(x, y, furn):
                    out.append(_temuan(
                        'SUNGAI_PUTUS_SEBELUM_BORDER',
                        'sungai %r ujung border berhenti di (%.0f,%.0f), '
                        '%.0fpx dari tepi area aman border (tol %dpx)'
                        % (nama, x, y, jb, tol_border),
                        (x - 12, y - 12, x + 12, y + 12)))
                elif jb > tol_border:
                    out.append(_temuan(
                        'SUNGAI_UJUNG_DI_BAWAH_FURNITURE',
                        'sungai %r ujung border berakhir di bawah '
                        'furniture (%.0f,%.0f); kelanjutannya ke border '
                        'tidak terverifikasi piksel' % (nama, x, y),
                        (x - 12, y - 12, x + 12, y + 12), tingkat='warn'))
            elif ujung not in UJUNG_SAH:
                sambung = any((x - ox) ** 2 + (y - oy) ** 2 <= 144
                              for ox, oy in semua_titik
                              if (ox, oy) != (x, y))
                if jb > 60 and not _di_rect(x, y, furn) and not sambung:
                    out.append(_temuan(
                        'SUNGAI_UJUNG_INTERIOR',
                        'sungai %r berhenti di interior (%.0f,%.0f) '
                        'tanpa deklarasi jenis ujung; nyatakan '
                        'sumber/muara/laut/sambung atau perbaiki garis'
                        % (nama, x, y), (x - 12, y - 12, x + 12, y + 12),
                        tingkat='warn'))
        # kontinuitas piksel sepanjang polyline (sampel tiap ~2px)
        sampel = []
        for (x0, y0), (x1, y1) in zip(titik, titik[1:]):
            n = max(1, int(math.hypot(x1 - x0, y1 - y0) / 2.0))
            for i in range(n):
                sampel.append((x0 + (x1 - x0) * i / n,
                               y0 + (y1 - y0) * i / n))
        sampel.append(titik[-1])
        rad = max(2, int(round(lebar / 2.0)) + 1)
        if pakai_numpy is not False and _np is not None:
            a = _np.asarray(img).astype(int)
            biru = (a[:, :, 2] - a[:, :, 0] >= 16) & (a[:, :, 2] >= 85) \
                & (a[:, :, 2] >= a[:, :, 1] - 10)
            # integral image untuk query "ada biru dalam kotak rad"
            integ = _np.zeros((biru.shape[0] + 1, biru.shape[1] + 1),
                              dtype=_np.int32)
            integ[1:, 1:] = _np.cumsum(_np.cumsum(biru, axis=0), axis=1)

            def ada_biru(x, y):
                x0 = max(0, int(x) - rad); y0 = max(0, int(y) - rad)
                x1 = min(img.width, int(x) + rad + 1)
                y1 = min(img.height, int(y) + rad + 1)
                return integ[y1, x1] - integ[y0, x1] \
                    - integ[y1, x0] + integ[y0, x0] > 0
        else:
            px = img.load()

            def ada_biru(x, y):
                for yy in range(max(0, int(y) - rad),
                                min(img.height, int(y) + rad + 1)):
                    for xx in range(max(0, int(x) - rad),
                                    min(img.width, int(x) + rad + 1)):
                        if _piksel_sungai(px[xx, yy]):
                            return True
                return False
        celah, awal_celah = 0.0, None
        for (x, y), (nx, ny) in zip(sampel, sampel[1:] + [sampel[-1]]):
            if _di_rect(x, y, furn) or _di_rect(x, y, lab):
                celah, awal_celah = 0.0, None
                continue
            if ada_biru(x, y):
                celah, awal_celah = 0.0, None
                continue
            if awal_celah is None:
                awal_celah = (x, y)
            celah += math.hypot(nx - x, ny - y)
            if celah > celah_maks_px:
                out.append(_temuan(
                    'SUNGAI_PUTUS_CELAH',
                    'sungai %r celah tanpa piksel biru >%dpx mulai '
                    '(%.0f,%.0f) (garis tertutup patch/label?)'
                    % (nama, celah_maks_px, awal_celah[0], awal_celah[1]),
                    (awal_celah[0] - 8, awal_celah[1] - 8, x + 8, y + 8)))
                celah, awal_celah = 0.0, None
    return out


# ---- 8. elemen wajib per level (anti lulus palsu) --------------------
def _norm_nama(nama):
    return ' '.join(str(nama or '').replace('\n', ' ').split()).casefold()


def _statistik_rect(frame, rect, inset_px=0):
    """(fraksi gelap max<48, fraksi tinta lum<110, simpangan baku
    luminansi, jumlah warna unik tersampel) di dalam rect."""
    img = frame.convert('RGB')
    x0 = max(0, int(rect[0]) + inset_px); y0 = max(0, int(rect[1]) + inset_px)
    x1 = min(img.width, int(rect[2]) - inset_px)
    y1 = min(img.height, int(rect[3]) - inset_px)
    if x1 <= x0 or y1 <= y0:
        return 0.0, 0.0, 0.0, 0
    crop = img.crop((x0, y0, x1, y1))
    if _np is not None:
        a = _np.asarray(crop).astype(int)
        lum = a.mean(axis=2)
        gelap = float((a.max(axis=2) < 48).mean())
        tinta = float((lum < 110).mean())
        sd = float(lum.std())
        unik = len(_np.unique(a[::4, ::4].reshape(-1, 3), axis=0))
    else:
        px = list(crop.getdata())
        lum = [sum(p) / 3.0 for p in px]
        gelap = sum(1 for p in px if max(p) < 48) / len(px)
        tinta = sum(1 for v in lum if v < 110) / len(lum)
        rata = sum(lum) / len(lum)
        sd = math.sqrt(sum((v - rata) ** 2 for v in lum) / len(lum))
        unik = len(set(px[::16]))
    return gelap, tinta, sd, unik


def cek_elemen_wajib(frame, level='region', furniture=None, elemen=None,
                     label_rects=None, label_nama=None, label_wajib=None,
                     banner_rects=None, ketat=True, judul_alpha=None):
    """Elemen wajib level ini harus ADA dan tidak kosong/hitam.

    elemen: dict nama->rect|True|False|None deklarasi renderer
    (judul/inset/legend/subtitle/kompas/scale_bar); rect furniture
    yang dinyatakan ikut mengisi judul/inset/legend/subtitle.
    Kunci hilang = tidak dinyatakan: ketat -> ERROR
    ELEMEN_WAJIB_TIDAK_TERPERIKSA, longgar -> warn. Nilai
    False/None = dinyatakan tidak digambar -> ELEMEN_WAJIB_HILANG.
    Rect dinyatakan -> pikselnya dicek: inset interior hitam
    (fraksi gelap >55% sesudah potong border panel 7px) =
    INSET_HITAM, nyaris seragam = INSET_KOSONG; elemen lain tanpa
    tinta/simpangan = ELEMEN_KOSONG. Elemen terlarang level ini
    (world: inset/legend) yang dinyatakan ada = ELEMEN_TERLARANG.
    Banner: banner_rects [] = dinyatakan tidak ada, None = tidak
    dinyatakan; banner ada di luar region/tactical =
    BANNER_TERLARANG_LEVEL (Skipper 2026-12-23).
    Label wajib: nama dari label_rects bernama + label_nama;
    keduanya kosong = tidak dinyatakan (ketat ERROR), nama ada
    tapi label wajib tidak di antaranya = LABEL_WAJIB_HILANG."""
    tingkat_belum = 'error' if ketat else 'warn'
    f_rect, f_lain, out = pisah_furniture(furniture)
    e_rect, e_lain, e_temuan = pisah_furniture(elemen)
    out += e_temuan
    deklarasi = dict(f_rect)
    deklarasi.update(e_rect)
    if judul_alpha is None:
        judul_alpha = f_lain.get('judul_alpha', e_lain.get('judul_alpha'))
    if banner_rects is None:
        banner_rects = f_lain.get('banner_rects')
    judul_pudar = judul_alpha is not None and judul_alpha < 1.0
    wajib = ELEMEN_WAJIB_LEVEL.get(level, ('judul', 'inset', 'legend'))
    for nama in wajib:
        if nama not in deklarasi:
            out.append(_temuan(
                'ELEMEN_WAJIB_TIDAK_TERPERIKSA',
                'elemen wajib %r level %s tidak dinyatakan renderer; '
                'keberadaannya belum terbukti (bukan PASS)'
                % (nama, level), None, tingkat=tingkat_belum))
            # rect default terkunci tetap dicek pikselnya supaya
            # cacat nyata (inset hitam) bernama, bukan hanya
            # "tidak terperiksa", di mode PNG mentah.
            rect_def = furniture_rects(None, level=level).get(nama)
            if rect_def:
                if nama == 'inset':
                    gelap, tinta, sd, unik = _statistik_rect(
                        frame, rect_def, 7)
                    if gelap > 0.55:
                        out.append(_temuan(
                            'INSET_HITAM',
                            'inset parent hitam di rect default: %.0f%% '
                            'piksel interior gelap (parent tidak ikut '
                            'dirender?)' % (100 * gelap), rect_def))
                    elif sd < 6 and unik < 8:
                        out.append(_temuan(
                            'INSET_KOSONG',
                            'inset parent nyaris seragam di rect '
                            'default (sd luminansi %.1f)' % sd, rect_def))
                else:
                    gelap, tinta, sd, unik = _statistik_rect(
                        frame, rect_def)
                    if tinta < 0.002 and sd < 8:
                        out.append(_temuan(
                            'ELEMEN_KOSONG',
                            'elemen wajib %r nyaris kosong di rect '
                            'default terkunci' % nama, rect_def))
            continue
        r = deklarasi[nama]
        if nama == 'judul' and judul_pudar:
            # judul hanya awal blok lalu fade (Skipper 2026-12-23
            # 21:06): alpha 0 = sah tidak digambar, tahun pojok tetap;
            # selama fade pikselnya memang pudar.
            if judul_alpha <= 0:
                if 'tahun_pojok' in deklarasi and not deklarasi['tahun_pojok']:
                    out.append(_temuan(
                        'TAHUN_POJOK_HILANG',
                        'judul sudah fade tetapi tahun pojok tidak digambar',
                        None, tingkat='warn'))
                continue
            if r:
                continue
        if r is None or r is False:
            out.append(_temuan(
                'ELEMEN_WAJIB_HILANG',
                'elemen wajib %r level %s dinyatakan tidak digambar'
                % (nama, level), None))
            continue
        if r is True:
            out.append(_temuan(
                'ELEMEN_WAJIB_TIDAK_TERPERIKSA',
                'elemen wajib %r level %s dinyatakan ada tanpa rect; '
                'pikselnya tidak bisa diverifikasi' % (nama, level),
                None, tingkat=tingkat_belum))
            continue
        rect = _rect(r)
        if nama == 'inset':
            gelap, tinta, sd, unik = _statistik_rect(frame, rect, 7)
            if gelap > 0.55:
                out.append(_temuan(
                    'INSET_HITAM',
                    'inset parent hitam: %.0f%% piksel interior gelap '
                    '(parent tidak ikut dirender?)' % (100 * gelap),
                    rect))
            elif sd < 6 and unik < 8:
                out.append(_temuan(
                    'INSET_KOSONG',
                    'inset parent nyaris seragam (sd luminansi %.1f, '
                    '%d warna tersampel); parent kosong?' % (sd, unik),
                    rect))
        else:
            gelap, tinta, sd, unik = _statistik_rect(frame, rect)
            if tinta < 0.002 and sd < 8:
                out.append(_temuan(
                    'ELEMEN_KOSONG',
                    'elemen wajib %r rect %s nyaris kosong (tinta '
                    '%.2f%%, sd luminansi %.1f)'
                    % (nama, tuple(int(v) for v in rect),
                       100 * tinta, sd), rect))
    for nama in ELEMEN_TERLARANG_LEVEL.get(level, ()):
        r = deklarasi.get(nama)
        if r:
            out.append(_temuan(
                'ELEMEN_TERLARANG',
                'elemen %r terlarang di level %s tapi dinyatakan ada'
                % (nama, level), _rect(r) if r is not True else None))
    # subtitle dinyatakan ada -> tidak boleh kosong (tidak wajib ada)
    r = deklarasi.get('subtitle')
    if r and r is not True:
        gelap, tinta, sd, unik = _statistik_rect(frame, _rect(r))
        if tinta < 0.002 and sd < 8:
            out.append(_temuan(
                'ELEMEN_KOSONG',
                'plakat subtitle dinyatakan ada tapi nyaris kosong',
                _rect(r)))
    # banner hanya region+tactical (Skipper 2026-12-23)
    if level not in BANNER_LEVEL_BOLEH:
        if banner_rects is None:
            out.append(_temuan(
                'BANNER_TIDAK_TERPERIKSA',
                'banner level %s tidak dinyatakan renderer; larangan '
                'banner (hanya region+tactical) belum terbukti'
                % level, None, tingkat=tingkat_belum))
        elif len(banner_rects):
            out.append(_temuan(
                'BANNER_TERLARANG_LEVEL',
                '%d banner digambar di level %s; banner hanya '
                'region+tactical (Skipper 2026-12-23)'
                % (len(banner_rects), level),
                _rect_aman(banner_rects[0])))
    # label wajib
    if label_wajib is None:
        label_wajib = LABEL_WAJIB_LEVEL.get(level, ())
    if label_wajib:
        nama_ada = set()
        for lab in label_rects or []:
            if isinstance(lab, dict):
                n = _norm_nama(lab.get('nama') or lab.get('text')
                               or lab.get('name'))
                if n:
                    nama_ada.add(n)
        for n in label_nama or []:
            if isinstance(n, dict):
                n = n.get('nama') or n.get('text') or n.get('name')
            n = _norm_nama(n)
            if n:
                nama_ada.add(n)
        if not nama_ada:
            out.append(_temuan(
                'LABEL_WAJIB_TIDAK_TERPERIKSA',
                'label wajib %s level %s tidak bisa dicek: renderer '
                'tidak menyatakan nama label tergambar'
                % (list(label_wajib), level), None,
                tingkat=tingkat_belum))
        else:
            for wajib_nama in label_wajib:
                kunci = _norm_nama(wajib_nama)
                alias = ALIAS_LABEL_WAJIB.get(kunci, {kunci})
                if not (alias & nama_ada):
                    out.append(_temuan(
                        'LABEL_WAJIB_HILANG',
                        'label wajib %r level %s tidak ada di label '
                        'tergambar %s'
                        % (wajib_nama, level, sorted(nama_ada)), None))
    return out


def baca_metadata(path):
    """Baca sidecar metadata renderer JSON (skema di docstring
    modul) -> dict. File hilang/rusak = ValueError menyebut path,
    bukan metadata kosong yang terbaca PASS."""
    try:
        with open(path, encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        raise ValueError('metadata gate tidak terbaca %s: %r' % (path, e))
    if not isinstance(data, dict):
        raise ValueError('metadata gate bukan dict JSON: %s' % path)
    return data


# ---- log JSON QC piksel (nama per blok: nama_log_qc) ----------------
def tulis_log_qc(log_path, frame_id, level, temuan, cakupan):
    """Tulis/perbarui log QC piksel: entri per frame_id di-upsert,
    frame lain dipertahankan. Skema {versi, frames:[{frame, level,
    lulus, temuan, cakupan}]}; lulus = tanpa temuan tingkat error."""
    data = {'versi': 1, 'frames': []}
    if log_path and os.path.exists(log_path):
        try:
            lama = json.load(open(log_path, encoding='utf-8'))
            if isinstance(lama, dict) and isinstance(lama.get('frames'), list):
                data = lama
        except Exception:
            pass            # log rusak ditimpa; cek_qc_log yang memvonis
    entri = dict(frame=frame_id, level=level,
                 lulus=not any(t.get('tingkat', 'error') == 'error'
                               for t in temuan),
                 temuan=[dict(t, bbox=list(t['bbox']) if t['bbox'] else None)
                         for t in temuan],
                 cakupan=cakupan)
    data['frames'] = [f for f in data['frames']
                      if f.get('frame') != frame_id] + [entri]
    with open(log_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    return entri


def baca_log_qc(path):
    """Baca log QC piksel -> (frames, masalah). frames = list entri
    {frame, level, lulus, temuan, cakupan}; masalah = list string
    bila file hilang/rusak/skema salah (frames kosong)."""
    if not path or not os.path.exists(path):
        return [], ['log QC piksel tidak ada: %s' % path]
    try:
        data = json.load(open(path, encoding='utf-8'))
    except Exception as e:
        return [], ['log QC piksel rusak (%s): %r' % (path, e)]
    frames = data.get('frames') if isinstance(data, dict) else None
    if not isinstance(frames, list):
        return [], ['log QC piksel tanpa list frames: %s' % path]
    return frames, []


# ---- fungsi utama ---------------------------------------------------
def cek_cut_scene_uji_metadata(shots, cfg=None):
    """Gate aturan UJI cut/scene dari metadata timing shot
    (bukan piksel): beat still/panel >5 dtk, shot >9 dtk <3 beat,
    panel di bawah durasi minimal, panel melintasi zoom,
    tactical->war bukan cut bersih, caption kilas balik hilang,
    alasan peta diam >6 dtk. Semua tingkat 'warn' (uji, ASR
    belum jalan), tidak pernah memblokir PASS piksel."""
    try:
        from .cut_scene_uji import cek_cut_scene_uji
    except ImportError:  # diimpor sebagai modul lepas
        from mapstyle.cut_scene_uji import cek_cut_scene_uji
    return [_temuan(t['gate'].upper(), '%s: %s' % (t['shot'], t['msg']),
                    None, tingkat='warn')
            for t in cek_cut_scene_uji(shots, cfg)]


def qc_frame(frame, frame_tanpa_furniture=None, furniture=None,
             label_rects=None, castle_discs=(), shields_polos=(),
             sungai=None, aman=AMAN_DEFAULT, level='region',
             margin=MARGIN_FURNITURE, toleransi_diff=0,
             ukuran_harap=UKURAN_FRAME, pakai_numpy=None,
             log_path=None, frame_id=None, elemen=None, label_nama=None,
             label_wajib=None, banner_rects=None, ketat=True,
             metadata=None, blok=None):
    """QC piksel satu frame jadi, siap panggil dari engine (titik
    kait di docstring modul). Mengembalikan daftar temuan
    {kode, pesan, bbox, tingkat}; tanpa tingkat error = PASS.

    frame: PIL Image hasil render (1920x1080) atau path PNG.
    frame_tanpa_furniture: render sama sebelum furniture dilukis;
        bila diberikan, diff di luar rect furniture+margin wajib 0.
    furniture: dict nama->rect deklarasi renderer (judul/inset/
        legend/subtitle; None = tidak digambar); yang tidak
        dinyatakan memakai default terkunci untuk keep-out label.
        label_rects/castle_discs/shields_polos/sungai/banner_rects:
        deklarasi renderer atas yang benar-benar digambar (format
        sungai di cek_sungai_putus, skema utuh di docstring modul).
        None = tidak dinyatakan, [] = dinyatakan tidak ada.
        elemen/label_nama/label_wajib: cek elemen wajib level ini.
        ketat=True (default): yang tidak dinyatakan = ERROR
        *_TIDAK_TERPERIKSA, bukan PASS palsu; ketat=False
        menurunkannya jadi warn (diagnosis saja, log ditandai
        ketat=False dan preflight --final menolaknya).
        metadata: dict skema sidecar; mengisi param yang masih
        None (param eksplisit menang).
    log_path: bila diberikan, entri frame_id di-upsert ke log JSON
        itu. Bila log_path folder, nama file = nama_log_qc(blok), blok
        diturunkan dari frame_id bila None. frame_id default nama file
        frame atau 'frame'."""
    if metadata:
        level = metadata.get('level') or level
        if furniture is None:
            furniture = metadata.get('furniture')
        if elemen is None:
            elemen = metadata.get('elemen')
        if label_rects is None:
            label_rects = metadata.get('label_rects')
        if label_nama is None:
            label_nama = metadata.get('label_nama')
        if label_wajib is None:
            label_wajib = metadata.get('label_wajib')
        if banner_rects is None:
            banner_rects = metadata.get('banner_rects')
        if sungai is None:
            sungai = metadata.get('sungai')
        if not castle_discs:
            castle_discs = metadata.get('castle_discs') or ()
        if not shields_polos:
            shields_polos = metadata.get('shields_polos') or ()
    frame_id = frame_id or (os.path.basename(frame)
                            if isinstance(frame, (str, bytes)) else 'frame')
    if isinstance(frame, (str, bytes)):
        frame = Image.open(frame)
    if isinstance(frame_tanpa_furniture, (str, bytes)):
        frame_tanpa_furniture = Image.open(frame_tanpa_furniture)
    out = []
    if ukuran_harap and frame.size != tuple(ukuran_harap):
        out.append(_temuan('UKURAN_FRAME',
                           'frame %s, harap %s'
                           % (frame.size, tuple(ukuran_harap)), None))
    _, f_lain, f_temuan = pisah_furniture(furniture)
    out += f_temuan
    if banner_rects is None:
        banner_rects = f_lain.get('banner_rects')
    if frame_tanpa_furniture is not None:
        out += cek_diff_furniture(frame, frame_tanpa_furniture, furniture,
                                  margin=margin, toleransi=toleransi_diff,
                                  pakai_numpy=pakai_numpy, level=level)
    out += cek_label_rects(label_rects, furniture, aman=aman, level=level)
    out += cek_overlap_label(label_rects)
    out += cek_jarak_label_kota(label_rects, level=level)
    out += cek_ring_castle(frame, castle_discs, pakai_numpy=pakai_numpy)
    out += cek_shield_polos(frame, shields_polos)
    out += cek_coklat_land(frame, level=level)
    out += cek_patch_keputihan(frame, furniture, pakai_numpy=pakai_numpy,
                               level=level)
    out += cek_sudut_putih(frame)
    out += cek_sungai_putus(frame, sungai, furniture, aman=aman,
                            label_rects=label_rects,
                            pakai_numpy=pakai_numpy, level=level)
    out += cek_elemen_wajib(frame, level=level, furniture=furniture,
                            elemen=elemen, label_rects=label_rects,
                            label_nama=label_nama, label_wajib=label_wajib,
                            banner_rects=banner_rects, ketat=ketat)
    out = [t for i, t in enumerate(out) if t not in out[:i]]  # dedup
    if metadata and metadata.get('cut_scene_shots'):
        out += cek_cut_scene_uji_metadata(
            metadata['cut_scene_shots'],
            metadata.get('aturan_uji_cut_scene'))
    tingkat_belum = 'error' if ketat else 'warn'
    if label_rects is None and level != 'world':
        out.append(_temuan(
            'LABEL_TIDAK_TERPERIKSA',
            'rect label tidak dinyatakan renderer; overlap antar-'
            'label (Najaf/Kufa) dan label tertutup plakat (Gharraf) '
            'belum terbukti bersih', None, tingkat=tingkat_belum))
    if sungai is None and level != 'world':
        out.append(_temuan(
            'SUNGAI_TIDAK_TERPERIKSA',
            'polyline sungai tidak dinyatakan renderer; sungai '
            'putus sebelum border belum terbukti bersih', None,
            tingkat=tingkat_belum))
    if log_path:
        cakupan = dict(
            diff_furniture=frame_tanpa_furniture is not None,
            label_rects=len(label_rects or []),
            label_nama=len(label_nama or []),
            castle_discs=len(castle_discs or []),
            shields_polos=len(shields_polos or []),
            sungai=len(sungai or []),
            banner_rects=(None if banner_rects is None
                          else len(banner_rects)),
            elemen_dinyatakan=sorted(
                (set(furniture or ()) | set(elemen or ()))
                - set(KUNCI_NON_RECT)),
            ketat=bool(ketat),
            catatan=('piksel saja: overlap label, label tertutup, '
                     'dan sungai putus tidak diperiksa tanpa '
                     'deklarasi renderer'
                     if label_rects is None or sungai is None else ''))
        if os.path.isdir(log_path):
            log_path = os.path.join(log_path, nama_log_qc(
                blok if blok is not None else blok_dari_kode(frame_id)))
        tulis_log_qc(log_path, frame_id, level, out, cakupan)
    return out


def _level_dari_nama(path):
    nama = os.path.basename(path).casefold()
    for level in ('micro', 'war', 'tactical', 'region', 'world'):
        if level in nama:
            return level
    return 'region'


if __name__ == '__main__':   # uji manual PNG final + sidecar metadata
    import argparse
    import sys
    ap = argparse.ArgumentParser(
        description='QC piksel PNG frame; metadata renderer dibaca '
                    'dari sidecar "<frame>.qc.json" bila ada (skema '
                    'di docstring modul). Tanpa metadata mode ketat '
                    'FAIL *_TIDAK_TERPERIKSA, bukan PASS palsu.')
    ap.add_argument('frame', nargs='+')
    ap.add_argument('--level', default='auto',
                    help='auto = tebak dari nama file '
                         '(world/region/tactical/war/micro)')
    ap.add_argument('--longgar', action='store_true',
                    help='yang tidak dinyatakan jadi warn (diagnosis '
                         'saja; log ditandai ketat=False)')
    ap.add_argument('--blok', default=None,
                    help='nomor blok (0 atau "prolog" = prolog) untuk '
                         'nama log default')
    ap.add_argument('--log', default=None,
                    help='log JSON tujuan; default qc-pixel-blokNN.json '
                         '/ qc-pixel-prolog.json menurut --blok, tanpa '
                         '--blok nama lama %s; kosongkan dengan --log "" '
                         'untuk tanpa log' % NAMA_LOG_LAMA)
    a = ap.parse_args()
    if a.log is None:
        a.log = nama_log_qc(a.blok)
    gagal = 0
    for path in a.frame:
        level = _level_dari_nama(path) if a.level == 'auto' else a.level
        sidecar = path + '.qc.json'
        metadata = baca_metadata(sidecar) if os.path.exists(sidecar) \
            else None
        temuan = qc_frame(path, level=level, log_path=a.log or None,
                          ketat=not a.longgar, metadata=metadata)
        err = [t for t in temuan if t['tingkat'] == 'error']
        gagal += bool(err)
        print('%s: %s (%d error, %d warn)'
              % (path, 'FAIL' if err else 'PASS', len(err),
                 len(temuan) - len(err)))
        for t in temuan:
            print('  [%s] %s %s %s'
                  % (t['tingkat'], t['kode'], t['bbox'], t['pesan']))
    sys.exit(2 if gagal else 0)
