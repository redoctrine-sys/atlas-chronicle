"""Rel v6.5 dua mode menurut zoom (format v6.5 blok `rel`, keputusan Skipper 2026-12-10).
zoom in: kepala TERRA (keluarga + tahun fase) + daftar 12 baris + slot varian D.
zoom out: bar penuh 3 warna (sumbu sepotong-sepotong) + 7 jalur cerita + slot varian D.
Varian R1–R4 (v6.4) = riwayat; argumen `variant` diterima demi pemanggil lama dan diabaikan.
Rows: (date, label, fam, kind[, 'kilas_balik']); baris terakhir = slot aktif."""
import json, os, re
import paths
from PIL import Image, ImageDraw
from collage import *

# harmonised with the map: B = Byzantine purple, C = Angevin blue, D = Ayyubid gold; A own hue.
# B2 (Opus review Song v2, 2026-12-09): F = hijau Song (34,110,60) — pink lama (176,64,118)
# menyesatkan di sebelah wash Sena; E = umber Kerait/Naiman (150,98,58) — zaitun lama
# (88,110,52) hanya ~12 dE dari hijau F. G = slate.
FAM = {'A': ('THE CRUSADE', 'THE ROAD TO CONSTANTINOPLE', (140, 28, 40)),
       'B': ('BYZANTIUM', 'BYZANTIUM IN PIECES', (122, 52, 132)),
       'C': ('LATIN KINGS', 'KINGS OF LATIN EUROPE', (46, 92, 168)),
       'D': ('ISLAMIC WORLD', 'THE ISLAMIC WORLD', (214, 152, 32)),
       'E': ('STEPPE', 'STORM ON THE STEPPE', (150, 98, 58)),
       'F': ('EAST ASIA', 'EAST AND SOUTH ASIA', (34, 110, 60)),
       'G': ('IDEAS', 'IDEAS AND TRADE', (84, 104, 118)),
       '-': ('', '', (150, 144, 134))}
ORDER = 'ABCDEFG'
# family map of the episode's event inventory (records: tanggal, keluarga A–G or '-', tier 'rel' | 'kolase-narasi' | 'panel …')
_FP = paths.FAMILIES
EV = json.load(open(_FP, encoding='utf-8')) if os.path.exists(_FP) else []   # absent -> tracker draws rows without ticks



_BULAN = {'jan': 0, 'feb': 1, 'mar': 2, 'apr': 3, 'may': 4, 'mei': 4, 'jun': 5, 'jul': 6,
          'aug': 7, 'agu': 7, 'sep': 8, 'oct': 9, 'okt': 9, 'nov': 10, 'dec': 11, 'des': 11}


def yr(s, kosong=None):
    """Tahun pecahan dari teks tanggal (ticker / rel.tanggal). Bulan Inggris ATAU
    Indonesia, tak peka huruf besar -> awal bulan; tahun saja / musim -> tahun + 0,5.
    Tanpa tahun -> `kosong` (None). v6.4 diam-diam mengembalikan 1204 dan hanya
    mengenal Mei/Agu/Okt/Des, sehingga May/August/October/December jatuh ke +0,5
    (review Opus v6.5 T4)."""
    m = re.search(r'1[12]\d\d', s or '')
    if not m:
        return kosong
    y = int(m.group())
    for w in re.findall(r'[A-Za-z]+', s[:m.start()]):
        k = w[:3].lower()
        if k in _BULAN:
            return y + _BULAN[k] / 12
    return y + 0.5


def tahun_cerita(ev):
    """Tahun cerita satu event plan (map-timeline §4 'Tahun kini dari tanggal cerita'):
    event.rel.tahun_cerita bila plan membawanya, selain itu yr(ticker / rel.tanggal).
    None bila tanpa tahun (ev_001). lompat_maju/kilas_balik TIDAK diputuskan di sini —
    aturan kini (anim_3menit.kini_at) yang melewatinya."""
    rel = ev.get('rel') or {}
    if rel.get('tahun_cerita') is not None:
        return float(rel['tahun_cerita'])
    return yr(ev.get('ticker') or rel.get('tanggal') or '')


def fcol(k): return FAM[k][2]


SX_OFF = 20



# ------------------------------------------------------------------ v6.5: konstanta
KREM = (252, 242, 222)
SLOT_BOX = (1123, 543, 1277, 589)   # slot aktif varian D, KEDUA mode, sudut tajam
SLOT_Y = 566                        # pusat slot = baris bawah daftar
SLOT_HH = 46                        # tinggi KONTEN slot (BUKAN tinggi paper_piece)
SLOT_TX = RAIL_X + SX_OFF + 18      # 1158: x teks slot + daftar
TEKS_MAKS_PX = 116                  # 1158..1274
# Penanda kilas balik = LABEL FASE DARI TANGGAL ENTRI ITU SENDIRI (DIPUTUSKAN Skipper 2026-12-10
# 19:10, N1 = opsi A): 'PRE FALL' / 'THE FALL' / 'POST FALL' menurut fase_dari_tahun(tahun entri),
# lihat penanda_kilas_balik(). Konstanta lama PRE_FALL ('PRE FALL' untuk SEMUA entri, keputusan
# 18:39) DICABUT: salah fakta untuk 8/18 entri kilas balik bertanggal >= 1204,25 (review global
# ronde 2 N1; L6). Dulu '◀◀ EARLIER', K3=C.
# Label fase TAMPIL — satu kosakata untuk kepala zoom in, bar zoom out, DAN penanda kilas balik
# (Skipper 2026-12-10 18:39 kepala; 19:10 N16 diseragamkan ke bar zoom out). Identitas fase [0]
# BEFORE/THE FALL/AFTER = kunci internal (gerbang), bukan teks layar.
FASE_TAMPIL = {'BEFORE': 'PRE FALL', 'THE FALL': 'THE FALL', 'AFTER': 'POST FALL'}
# (nama, keterangan bar zoom out, tahun kepala zoom in, awal, akhir, lebar px sumbu, warna kotak)
# Keterangan bar zoom out = FASE_TAMPIL (N16, Skipper 2026-12-10 19:10; RIWAYAT: 'BEFORE THE FALL' /
# 'AFTER THE FALL' sampai 2026-12-10).
FASE = [('BEFORE', 'PRE FALL', '1198–1204', 1198.0, 1204.25, 50, (200, 184, 158)),
        ('THE FALL', 'THE FALL', '1204', 1204.25, 1205.0, 44, TERRA),
        ('AFTER', 'POST FALL', '1205–1210', 1205.0, 1211.0, 42, (132, 146, 152))]
RAIL_ALPHA = 204                    # opasitas lapisan rel 80% (R6, Skipper 2026-12-10 19:10: nilai skill;
                                    # RIWAYAT: kode menggambar 214 = 84% sampai 2026-12-10)
SUMBU_X0, SUMBU_X1 = 1132, 1268
LAST_STATS = {}                     # keadaan rel panggilan terakhir (dibaca builder -> cek_rel)


def _kilas_balik(row):
    return any(x == 'kilas_balik' or (isinstance(x, dict) and x.get('kilas_balik')) for x in row[4:])


def _ukur(d, teks, f, maks, nama):
    """Catat teks yang melebihi ruangnya; cek_rel butir (10) GAGAL bila daftar tidak kosong."""
    tw = d.textlength(teks, font=f)
    if tw > maks:
        LAST_STATS.setdefault('terlalu_lebar', []).append((nama, teks, round(tw, 1), maks))
    return tw


def fase_dari_tahun(y):
    if y is None or y < FASE[0][3]:
        return FASE[0]
    for f in FASE:
        if y < f[4]:
            return f
    return FASE[-1]


def tahun_entri(row):
    """Tahun pecahan satu baris rel (date, label, fam, kind[, ekstra...]): `tahun_cerita` dari
    dict ekstra bila pemanggil membawanya (event.rel.tahun_cerita, opsional), selain itu yr()
    atas TANGGAL ENTRI yang tampil (row[0]). Tahun saja ('1204') -> +0,5 (aturan yr())."""
    for x in row[4:]:
        if isinstance(x, dict) and x.get('tahun_cerita') is not None:
            return float(x['tahun_cerita'])
    return yr(row[0])


def penanda_kilas_balik(row):
    """Teks penanda kilas balik satu entri = label fase dari tanggal entri itu sendiri
    (N1 = A, Skipper 2026-12-10 19:10): FASE_TAMPIL[fase_dari_tahun(tahun_entri(row))].
    Batas fase = FASE (pra < 1204,25 <= peristiwa < 1205,0 <= pasca) — sama dengan kepala dan
    bar. None bila tanggal entri tanpa tahun (tidak ditebak; dicatat -> cek_rel GAGAL)."""
    y = tahun_entri(row)
    if y is None:
        return None
    return FASE_TAMPIL[fase_dari_tahun(y)[0]]


def _catat_penanda(row, teks, tempat, xy):
    LAST_STATS.setdefault('penanda_kb', []).append(
        dict(tanggal=row[0], nama=row[1], teks=teks, tempat=tempat, xy=xy))
    if teks is None:
        LAST_STATS.setdefault('penanda_tanpa_tahun', []).append((tempat, row[0], row[1]))


def x_dari_tahun(y):
    """Sumbu sepotong-sepotong v6.5: pra 50 px / peristiwa 44 px / pasca 42 px, x 1132–1268.
    Di luar 1198–1211 dijepit ke ujung (lompat_maju -> 1268, DITERIMA Skipper 15:53).
    None -> None (event tanpa tahun tidak ditempatkan, DITERIMA)."""
    if y is None:
        return None
    y = min(max(y, FASE[0][3]), FASE[-1][4])
    x = SUMBU_X0
    for f in FASE:
        if y < f[4] or f is FASE[-1]:
            return x + (y - f[3]) / (f[4] - f[3]) * f[5]
        x += f[5]


def _ring_node(canvas, kind, x, y, col, big):
    d = ImageDraw.Draw(canvas)
    r = 14 if big else 9
    d.ellipse([x - r, y - r, x + r, y + r], fill=(252, 242, 222) if big else RAIL, outline=col, width=3)
    if kind == 'battle': mk_x(canvas, x, y, 7 if big else 4)
    elif kind == 'city': mk_square(canvas, x, y, 6 if big else 4)
    elif kind == 'capital': mk_star(canvas, x, y, 8 if big else 5)
    elif kind == 'wilayah':   # R6/K8: wilayah = titik krem 4 px (tanpa simbol legenda)
        d.ellipse([x - 2, y - 2, x + 1, y + 1], fill=(252, 242, 222))
    else: d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=TXT if not big else INK)


# ------------------------------------------------------------------ slot aktif (kedua mode)
def _slot(canvas, row, alpha=1.0, kotak=True, catat=True):
    """Slot aktif varian D (Skipper 2026-12-10 15:45/15:51): kotak lurus x1123–1277
    y543–589, isi PAPER, tanpa border, teks INK; node cincin r14 di (1140,566) cakram
    krem + outline INK; bintang GOLD tepi (60,40,20) 2 px (mk_star). Node aktif
    digambar SEKALI di sini — rail_fam TIDAK boleh menggambarnya lagi (cacat
    scratch160d rail2.py:410: gambar kedua menimpa cincin INK dengan warna keluarga).
    Kilas balik: label fase dari tanggal entri ('PRE FALL' / 'THE FALL' / 'POST FALL',
    penanda_kilas_balik) sans_b 10 emas di (1158, 566 + 46/2 + 4) = y593 (teks DIPUTUSKAN
    Skipper 2026-12-10 19:10 N1=A; posisi 18:39; dulu '◀◀ EARLIER'). Fase A 2026-12-11:
    di SLOT ditulis 'FLASHBACK · <fase>' (daftar tetap label fase saja)."""
    date, label, fam, kind = row[:4]
    if kotak:
        ImageDraw.Draw(canvas).rectangle(list(SLOT_BOX), fill=PAPER)
    if alpha <= 0:
        return
    tgt = canvas if alpha >= 1 else Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    _ring_node(tgt, kind, 1140, SLOT_Y, INK, True)
    d = ImageDraw.Draw(tgt)
    f_tgl, f_nama = font('elite', 14), font('sans_m', 12)
    if catat:
        _ukur(d, date.upper(), f_tgl, TEKS_MAKS_PX, 'slot.tanggal')
        _ukur(d, label, f_nama, TEKS_MAKS_PX, 'slot.nama')
    d.text((SLOT_TX, 550), date.upper(), font=f_tgl, fill=INK)
    d.text((SLOT_TX, 569), label, font=f_nama, fill=INK)
    if catat:
        LAST_STATS['slot'] = (date, label)
    if _kilas_balik(row):
        y_eb = SLOT_Y + SLOT_HH / 2 + 4
        teks_kb = penanda_kilas_balik(row)
        if teks_kb is not None:
            # Fase A 2026-12-11 (Tugas 3, jawaban 6 review Opus v1 segmen-02):
            # penanda kilas balik di SLOT ditulis 'FLASHBACK · <fase>' supaya
            # membedakan kilas balik dari header segmen yang sudah 'PRE FALL ·
            # 1198–1204'. Daftar TETAP label fase saja (budget 116 px — prefiks
            # 'FLASHBACK · ' 49,5 px akan melebihi budget di daftar). Lebar
            # terukur (PIL sans_Bold 10): 'FLASHBACK · PRE FALL' 91,9 px,
            # 'FLASHBACK · THE FALL' 92,4 px, 'FLASHBACK · POST FALL' 97,2 px —
            # dari x=1158 berakhir ≤1255,2, muat dalam 116 px.
            teks_slot = 'FLASHBACK · ' + teks_kb
            d.text((SLOT_TX, y_eb), teks_slot, font=font('sans_b', 10), fill=GOLD)
        if catat:
            _ukur(d, teks_slot, font('sans_b', 10), TEKS_MAKS_PX, 'slot.penanda_kb')
            LAST_STATS['penanda_slot'] = (SLOT_TX, y_eb, teks_slot)
            _catat_penanda(row, teks_slot, 'slot', (SLOT_TX, y_eb))
    if tgt is not canvas:
        tgt.putalpha(tgt.getchannel('A').point(lambda v: int(v * alpha)))
        canvas.alpha_composite(tgt)


# ------------------------------------------------------------------ zoom in: kepala
def header_zoomin(canvas, fam, kini):
    """Kepala zoom in: kertas TERRA (paper_piece jag 1,6, sudut 0,6°, mulai y −8,
    TANPA bayangan — bayangan default bocor ±5 px ke x<1120, mockup 2-mode (vii)),
    ditempel lewat ubin 160×58 tepat di (RAIL_X, 0). Strip keluarga 4 px x1130–1133
    y10–44; baris 1 '<FASE TAMPIL> · <rentang tahun>' sans_b 14 krem di (1142,9):
    'PRE FALL · 1198–1204' / 'THE FALL · 1204' / 'POST FALL · 1205–1210';
    baris 2 nama keluarga sans_b 14 krem di (1142,30) ('-' -> THE WORLD).
    DIPUTUSKAN Skipper 2026-12-10 18:39: ukuran RATA 14 kedua baris; POST FALL
    disetujui; THE FALL disingkat '1204' saja (dulu 'APR–DEC 1204', sans_b 12);
    nama arc sans_b 16 -> 14 (font foto terlalu dominan terhadap kotaknya)."""
    content = Image.new('RGBA', (W - RAIL_X, 54), TERRA + (255,))
    d = ImageDraw.Draw(content)
    if fam in FAM and fam != '-':
        d.rectangle([10, 10, 13, 44], fill=fcol(fam))
    f_fase = fase_dari_tahun(kini)
    baris1 = FASE_TAMPIL[f_fase[0]] + ' · ' + f_fase[2]
    nama = FAM[fam][0] if fam in FAM and fam != '-' else 'THE WORLD'
    f14 = font('sans_b', 14)
    _ukur(d, baris1, f14, 128, 'kepala.baris1')
    _ukur(d, nama, f14, 128, 'kepala.baris2')
    d.text((22, 9), baris1, font=f14, fill=KREM)
    d.text((22, 30), nama, font=f14, fill=KREM)
    p = paper_piece(content, 77, edge=0, jag=1.6, angle=0.6, edge_col=TERRA, shadow=False)
    tile = Image.new('RGBA', (W - RAIL_X, 58), (0, 0, 0, 0))
    tile.alpha_composite(p, (-14, -8 - 14))       # pad paper_piece = 14; konten atas di y −8
    canvas.alpha_composite(tile, (RAIL_X, 0))
    LAST_STATS['kepala'] = (baris1, nama)


# ------------------------------------------------------------------ zoom out: bar + jalur
def bar_penuh(canvas, kini):
    """Bar penuh: keterangan fase kini di atas bar (sans_b 12 krem, y6), 3 kotak
    bersambung tanpa celah y24–38 tepi 1 px (168,152,128), garis kini krem 2 px
    y22–40, tick elite 11 y42 (1198 kiri / 1204 berpusat di tengah kotak peristiwa /
    1210 kanan), pemisah y55."""
    d = ImageDraw.Draw(canvas)
    f_fase = fase_dari_tahun(kini)
    f12 = font('sans_b', 12)
    _ukur(d, f_fase[1], f12, SUMBU_X1 - SUMBU_X0, 'bar.keterangan')
    d.text((SUMBU_X0, 6), f_fase[1], font=f12, fill=KREM)
    x = SUMBU_X0
    for f in FASE:
        d.rectangle([x, 24, x + f[5], 38], fill=f[6], outline=(168, 152, 128), width=1)
        x += f[5]
    xk = x_dari_tahun(kini)
    if xk is not None:
        xi = int(round(xk))
        d.rectangle([xi - 1, 22, xi, 40], fill=KREM)
    f11, col = font('elite', 11), (200, 184, 158)
    xc = SUMBU_X0 + FASE[0][5] + FASE[1][5] / 2                  # 1204 = pusat kotak peristiwa
    d.text((SUMBU_X0, 42), '1198', font=f11, fill=col)
    d.text((xc - d.textlength('1204', font=f11) / 2, 42), '1204', font=f11, fill=col)
    d.text((SUMBU_X1 - d.textlength('1210', font=f11), 42), '1210', font=f11, fill=col)
    d.line([(SUMBU_X0, 55), (SUMBU_X1, 55)], fill=(168, 152, 128))
    LAST_STATS['bar'] = {'keterangan': f_fase[1], 'fase': f_fase[0], 'x_kini': xk}


def kelompok_titik(xs):
    """Titik satu jalur berjarak pusat < 8 px digabung jadi kapsul. xs = [(x, ev_id)]."""
    groups = []
    for x, eid in sorted(xs):
        if groups and x - groups[-1]['x1'] < 8:
            g = groups[-1]; g['x1'] = x; g['n'] += 1; g['evs'].append(eid)
        else:
            groups.append({'x0': x, 'x1': x, 'n': 1, 'evs': [eid]})
    return groups


def _titik(d, x, y):
    d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=INK)
    d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=KREM)


def _kapsul(d, x0, x1, y):
    d.rounded_rectangle([x0 - 3, y - 3, x1 + 3, y + 3], radius=3, fill=INK)
    d.rounded_rectangle([x0 - 2, y - 2, x1 + 2, y + 2], radius=2, fill=KREM)


def jalur(canvas, hist, kini, aktif, pins=None, t_waktu=None):
    """7 jalur cerita, Yk = 64 + 60·i, urutan A–G tetap. hist = riwayat mt.rel.aktif ≤ t:
    [(ev_id, date, judul, fam, kind, kb, year)] — BUKAN direktori. pins = PIN_IN_PLAN
    (prolog: jalur muncul mengikuti roll-call)."""
    xk = x_dari_tahun(kini)
    if xk is not None:
        ov = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
        ImageDraw.Draw(ov).line([(int(round(xk)), 40), (int(round(xk)), 484)], fill=KREM + (128,), width=1)
        canvas.alpha_composite(ov)
    d = ImageDraw.Draw(canvas)
    by_fam = {k: [] for k in ORDER}
    aktif_fam = aktif_x = None
    for eid, _dt, _jd, fam, _kd, _kb, year in hist or []:
        if fam in by_fam and year is not None:
            by_fam[fam].append((x_dari_tahun(year), eid))
        if eid == aktif:
            aktif_fam, aktif_x = fam, x_dari_tahun(year)
    st = {}
    f10 = font('sans_b', 10)
    for i, k in enumerate(ORDER):
        Yk = 64 + 60 * i
        if pins is not None and t_waktu is not None and pins.get(k, 0) > t_waktu and not by_fam[k]:
            # Ronde 2 segmen-01 butir 1: jalur disembunyikan pin HANYA bila keluarga itu
            # belum punya event di riwayat — titik jalur mengikuti RIWAYAT AKTIF
            # (titik muncul saat event-nya aktif), bukan pin/sapuan. Pilot tidak
            # berubah: prolog roll-call mengembalikan hist=[] (by_fam kosong semua)
            # dan sesudah prolog semua pin sudah masuk.
            st[k] = {'muncul': False, 'evs': []}
            continue
        if k == aktif_fam:
            d.rectangle([1122, Yk + 2, 1278, Yk + 56], fill=(64, 55, 45))
        _ukur(d, FAM[k][0], f10, SUMBU_X1 - SUMBU_X0, 'jalur.nama')
        d.text((SUMBU_X0, Yk + 8), FAM[k][0], font=f10, fill=KREM)
        d.rectangle([1124, Yk + 8, 1127, Yk + 48], fill=fcol(k))
        d.line([(SUMBU_X0, Yk + 34), (SUMBU_X1, Yk + 34)], fill=(110, 98, 82))
        evs = by_fam[k]
        if evs and xk is not None and min(x for x, _e in evs) <= xk:
            d.rectangle([int(round(min(x for x, _e in evs))), Yk + 29, int(round(xk)), Yk + 38],
                        fill=fcol(k), outline=(168, 152, 128), width=1)
        groups = kelompok_titik(evs)
        for g in groups:
            if g['n'] == 1:
                _titik(d, int(round(g['x0'])), Yk + 34)
            else:
                _kapsul(d, int(round(g['x0'])), int(round(g['x1'])), Yk + 34)
        if k == aktif_fam and aktif_x is not None:
            ax, ay = int(round(aktif_x)), Yk + 34
            d.ellipse([ax - 6, ay - 6, ax + 6, ay + 6], fill=KREM)
            d.ellipse([ax - 4, ay - 4, ax + 4, ay + 4], fill=fcol(k))
        st[k] = {'muncul': True, 'evs': [e for _x, e in evs],
                 'maks_event_per_kapsul': max([g['n'] for g in groups] or [0])}
    LAST_STATS['jalur'] = st


# ------------------------------------------------------------------ dispatcher
def _slot_anim(canvas, rows, anim):
    """Slot aktif dengan gerak langkah (E6-i): kotak statis; isi lama pudar dalam 3 frame,
    isi baru fade-in mulai frame ke-3 sesudah cue (v6.5 rel.entri_baru)."""
    if not rows:
        return
    if not anim or anim.get('slot_lama') is None or anim.get('a_baru', 1.0) >= 1.0:
        _slot(canvas, rows[-1])
        return
    _slot(canvas, rows[-1], alpha=0.0)                          # kotak + catat ukuran tidak perlu dua kali
    _slot(canvas, anim['slot_lama'], alpha=anim.get('a_lama', 0.0), kotak=False, catat=False)
    _slot(canvas, rows[-1], alpha=anim.get('a_baru', 1.0), kotak=False)
    if 'slot' not in LAST_STATS:
        LAST_STATS['slot'] = tuple(rows[-1][:2])


def rail_fam(canvas, rows, t, variant='v6.5', mode='in', hist=None, aktif=None, pins=None, t_waktu=None, anim=None):
    """Rel v6.5. rows: (date, label, fam, kind[, 'kilas_balik']), baris terakhir = slot aktif.
    t = tahun kini cerita (float/None). mode 'in' | 'out'. `variant` diabaikan (pemanggil
    lama mengirim 'R3'). Crossfade antar-mode dikerjakan pemanggil (anim_3menit.rail_layer)."""
    LAST_STATS.clear()
    LAST_STATS.update(mode=mode, kini=t)
    lay = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rectangle([RAIL_X, 0, W, MAP_H], fill=RAIL + (RAIL_ALPHA,))
    canvas.alpha_composite(lay)
    if mode == 'out':
        bar_penuh(canvas, t)
        jalur(canvas, hist, t, aktif, pins=pins, t_waktu=t_waktu)
        _slot_anim(canvas, rows, anim)
        return dict(LAST_STATS)
    fam_baru = rows[-1][2] if rows else '-'
    kl = (anim or {}).get('kepala_lama')
    pk = (anim or {}).get('p_kepala', 1.0)
    if kl and pk < 1.0 and (kl[0], fase_dari_tahun(kl[1])[2]) != (fam_baru, fase_dari_tahun(t)[2]):
        # crossfade kepala 400 ms (E6-i): nama keluarga/tahun fase berganti pada cue langkah
        box = (RAIL_X, 0, W, 60)
        a_img, b_img = canvas.copy(), canvas.copy()
        header_zoomin(a_img, kl[0], kl[1])
        header_zoomin(b_img, fam_baru, t)                         # terakhir -> LAST_STATS = kepala baru
        canvas.paste(Image.blend(a_img.crop(box), b_img.crop(box), pk), box[:2])
        LAST_STATS['kepala_xfade'] = round(pk, 3)
    else:
        header_zoomin(canvas, fam_baru, t)
    list_top, bottom_y, gap = 60, 588, 44
    n_fit = int((bottom_y - 22 - list_top - 10) / gap) + 1        # = 12 (dikunci)
    rows = rows[-n_fit:]
    ys = [bottom_y - 22 - gap * (len(rows) - 1 - i) for i in range(len(rows))]
    f_tgl, f_nama, f_eb = font('sans_m', 13), font('sans', 11), font('sans_b', 10)
    geser = float((anim or {}).get('geser_y', 0.0))
    # Langkah (E6-i): baris daftar digambar di posisi akhir + geser (44 px x n, ease-out cubic
    # dihitung pemanggil), diklip keras ke [list_top, tepi atas kotak slot) — tanpa masker
    # gradien (DIPUTUSKAN Skipper 2026-12-10, MT-6b). Slot aktif diam (kotak statis).
    tgt = canvas if geser == 0 else Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    for i, row in enumerate(rows):
        date, label, fam, kind = row[:4]
        y = ys[i] + geser
        if i == len(rows) - 1:
            continue                        # slot aktif digambar sesudah daftar (_slot_anim), node SEKALI
        d = ImageDraw.Draw(tgt)
        d.rectangle([RAIL_X + 4, y - 16, RAIL_X + 7, y + 16], fill=fcol(fam))
        _ring_node(tgt, kind, RAIL_X + SX_OFF, y, fcol(fam), False)
        d = ImageDraw.Draw(tgt)
        dw = _ukur(d, date, f_tgl, TEKS_MAKS_PX, 'daftar.tanggal')
        _ukur(d, label, f_nama, TEKS_MAKS_PX, 'daftar.nama')
        d.text((SLOT_TX, y - 17), date, font=f_tgl, fill=TXT)
        d.text((SLOT_TX, y + 1), label, font=f_nama, fill=TXT)
        if _kilas_balik(row):
            # Penanda di DAFTAR: sesudah tanggal (posisi opsi A, Skipper 2026-12-10 18:39);
            # TEKS = label fase dari tanggal entri itu sendiri (N1=A, Skipper 2026-12-10 19:10).
            # Lebar total dicatat -> cek_rel butir (10); teks dicatat -> cek_rel butir (4).
            teks_kb = penanda_kilas_balik(row)
            _catat_penanda(row, teks_kb, 'daftar', (SLOT_TX + dw + 6, y - 17))
            if teks_kb is not None:
                tot = dw + 6 + d.textlength(teks_kb, font=f_eb)
                if tot > TEKS_MAKS_PX:
                    LAST_STATS.setdefault('terlalu_lebar', []).append(('daftar.penanda_kb', f'{date} {teks_kb}', round(tot, 1), TEKS_MAKS_PX))
                d.text((SLOT_TX + dw + 6, y - 17), teks_kb, font=f_eb, fill=GOLD)
    if tgt is not canvas:
        klip = Image.new('L', canvas.size, 0)
        ImageDraw.Draw(klip).rectangle([RAIL_X, list_top, W, SLOT_BOX[1] - 1], fill=255)
        tgt.putalpha(ImageChops.multiply(tgt.getchannel('A'), klip))
        canvas.alpha_composite(tgt)
    _slot_anim(canvas, rows, anim)
    LAST_STATS.update(n_baris=len(rows), y_teratas=ys[0] if ys else None, geser_y=round(geser, 2))
    return dict(LAST_STATS)
