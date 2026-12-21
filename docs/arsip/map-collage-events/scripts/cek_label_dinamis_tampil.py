#!/usr/bin/env python3
"""cek_label_dinamis_tampil.py — gerbang baru (b), perintah Skipper 2026-12-11 13:05 WIB poin 1(b);
temuan review Opus v3 segmen-02 T1 (label "France" hilang SH019–SH020).

Aturan: label dinamis yang plan nyatakan tampil (`tampil=true` di `label_dinamis_detail.json`,
dibaca builder sebagai `AK.DYN_MANIFEST['entri']`) TIDAK BOLEH disembunyikan utuh oleh S1
(builder `_label_vis` → `_pudar`) di frame TAHAN shot itu. Hilangnya label karena tag/leader
menabraknya = GAGAL: tag harus mengalah kepada label polity, bukan sebaliknya. Gerbang lama
tidak menangkap ini: `cek_label_polity` berbasis plan (plan bilang tampil), `cek_terpotong`
tidak menghitung label yang disembunyikan.

Perintah (mode builder, utama):
    python3 cek_label_dinamis_tampil.py --builder anim_3menit --per-shot --rentang SH001-SH026 \
        [--langkah 1.0] [--uji-negatif] [--hasil FILE.json]
Mode PNG (pembanding frame yang sudah dirender; tanpa render builder penuh):
    python3 cek_label_dinamis_tampil.py --builder anim_3menit --per-shot --rentang SH019-SH020 \
        --png 118.77=/path/frame.png --png 120.17=/path/frame2.png
    (frame 1280x720 area peta di kiri-atas; kotak label dihitung dari kamera builder pada t itu;
     label dianggap ADA bila kelebihan >= MIN_INK piksel berwarna tinta DYN_INK di kotaknya
     dibanding render builder yang melewati label itu.)

Metode mode builder: per shot, tiap entri manifest `tampil=true` shot itu; frame tahan =
sampel `cek_leader.sampel_shot` + tiap `--langkah` dtk (bawaan 1,0) di dalam jendela
[t_in_interval + 0,5 ; min(t_out_interval, akhir shot) − 0,5] (di luar itu label sedang
slap/peel = bukan tahan). Di tiap frame: render, ambil panggilan `draw_dyn_label` untuk label itu;
disembunyikan = alpha tergambar < 50% alpha selubung `piece_env`, atau tidak digambar sama sekali.
Alasan SAH (bukan pelanggaran, sesuai skill §3 "cara sembunyi utuh"): kotak label seluruhnya di
luar area peta; menyentuh tepi/safe-area 16 px/rel/band subtitle; atau beririsan dengan kotak
panel/kliping/kartu/lembar fakta. Selain itu (artinya: tag, tag tanggal, leader, atau penyebab
tak dikenal) = GAGAL, dengan daftar tersangka (tag/leader yang beririsan) di keluaran.
Ambang: 0 frame tahan dengan label tampil=true tersembunyi tanpa alasan sah.
REVISI 2026-12-12 — ATURAN JENDELA GABUNGAN (butir 4 DISETUJUI Skipper 08:32;
rekonsiliasi dua sesi Opus asli S1 v9 + S2 v5). Mode builder tidak lagi
menyampel tiap 1 dtk: alpha S1 (`_pudar`) diperiksa di SEMUA frame jendela
tahan, per rentang α<0,5. (1) Frame 0<α<0,5 hanya transisi bila di tanjakan
pudar ≤15 frame. (2) Penyebab ditelusuri di frame alpha-0 pemicu tanjakan
(panel/kliping/kartu/lembar fakta/tepi = sah; tag/leader/label lain = tanpa
alasan sah); kamera tenang dari CAM_KEYS builder. (3) Ujung nol harus
beralasan sah atau jatuh saat kamera bergerak (toleransi ≤15 frame sesudah
kamera tenang). (4) Label boleh kembali tampil ATAU berlanjut ke keadaan
tersembunyi yang sah, termasuk tertutup lembar fakta/panel. (5) Rentang
α<0,5 tanpa alasan sah maks 30 frame. (6) Alpha 0 tanpa alasan sah di
jendela tenang selalu GAGAL. Uji negatif sintetis (--uji-negatif): α=0,27
60 frame tenang; tersembunyi tag >1,0 dtk saat kamera bergerak; α=0 31
frame tanpa alasan sah; tanjakan tak pernah kembali penuh — semua GAGAL.
Kasus paksa-sembunyi dipilih di frame yang TIDAK tertutup lembar fakta/panel
(kasus rapuh v10 'Papal States' f2629). Label tampil=true yang tak pernah
α≥0,5 sepanjang satu shot = PERINGATAN, bukan GAGAL.
Shot tanpa entri tampil=true dilewati. Keluar 0 LOLOS, 1 GAGAL, 2 tidak bisa jalan.
--uji-negatif: sesudah lintasan normal, satu label yang LOLOS dipaksa alpha=0 di JALUR YANG SAMA dengan
penggambaran builder (label prolog -> vis['dyn_prolog'], selain itu vis['dyn']); selubung & kriteria tampil
identik dengan jalur positif; cetak VONIS UJI NEGATIF: TERTANGKAP / GAGAL-MENANGKAP (rev. T5, 2026-12-11).
"""
import argparse
import math
import os
import re
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cek_leader as CL   # noqa: E402  (mesin bersama)

try:
    from collage import MAP_W, MAP_H
except Exception:  # pragma: no cover
    MAP_W, MAP_H = 1120, 623

SAFE = 16
FADE = 0.5            # dtk: slap-in / peel-out label, di luar jendela tahan
MIN_INK = 25          # piksel tinta di kotak label (mode PNG)
DASAR_RAMAI = 150     # tinta dasar (tanpa label) di kotak; di atas ini mode PNG tidak pasti
TOL_INK = 28          # selisih RGB maks terhadap DYN_INK
JENIS_PENUTUP = ('panel', 'kliping', 'kartu', 'tag_panel', 'lukisan')


def _bbox_paste(r):
    img, x, y, s = r['img'], r['x'], r['y'], r['s']
    w, h = img.size
    w2, h2 = w * s, h * s
    x0, y0 = x + (w - w2) / 2, y + (h - h2) / 2
    return (x0, y0, x0 + w2, y0 + h2)


def _irisan(a, b):
    return min(a[2], b[2]) - max(a[0], b[0]) > 0 and min(a[3], b[3]) - max(a[1], b[1]) > 0


def _segmen_kena(seg, box, n=24):
    (x0, y0), (x1, y1) = seg
    for i in range(n + 1):
        x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
        if box[0] <= x <= box[2] and box[1] <= y <= box[3]:
            return True
    return False


def klasifikasi(ctx, rect):
    """(sah, alasan, tersangka). sah=True bila menyembunyikan label SESUAI aturan skill."""
    if rect[2] <= 0 or rect[3] <= 0 or rect[0] >= MAP_W or rect[1] >= MAP_H:
        return True, 'di luar area peta', []
    if rect[0] < SAFE or rect[1] < SAFE or rect[2] > MAP_W or rect[3] > MAP_H:
        return True, 'menyentuh tepi/safe-area/rel/band subtitle', []
    penutup, tersangka = [], []
    for r in ctx.rek:
        if r['jenis'] == 'paste' and r.get('a', 0) > 0.05 and r.get('g'):
            bb = _bbox_paste(r)
            if not _irisan(rect, bb):
                continue
            if r['g'][0] in JENIS_PENUTUP:
                penutup.append(r['g'][1])
            elif r['g'][0] == 'tag':
                tersangka.append(f'{r["g"][1]} kotak ({bb[0]:.0f},{bb[1]:.0f},{bb[2]:.0f},{bb[3]:.0f})')
        elif r['jenis'] == 'leader' and r.get('a', 0) > 0.05:
            if _segmen_kena((tuple(r['dot']), tuple(r['tag_xy'])), rect):
                nm = (r.get('g') or ('', 'leader'))[1]
                tersangka.append(f'leader {nm} dot={tuple(round(v) for v in r["dot"])} '
                                 f'tag={tuple(round(v) for v in r["tag_xy"])}')
    if penutup:
        return True, 'tertutup ' + ', '.join(sorted(set(penutup))), []
    return False, 'tanpa alasan sah', tersangka


def interval_label(B, label, t):
    """(t_in, t_out) interval DYN_INTERVALS yang memuat t untuk label itu, atau None."""
    for pol, spec, t0, t1 in getattr(B, 'DYN_INTERVALS', []) or []:
        if spec.get('label') == label and t0 <= t < t1:
            return t0, t1
    return None


def jalur_prolog(B, AK, label, t):
    """Nama kunci DYN_PROLOG bila label ini digambar builder lewat JALUR PROLOG pada t
    (t < PROLOG_END, label ada di AK.DYN_PROLOG, pin keluarganya sudah masuk), selain itu None.
    Builder menggambar label prolog dengan selubung piece_env(t, PIN_IN_PLAN[fam], PROLOG_END) dan
    pengali vis['dyn_prolog'][nama] — BUKAN DYN_INTERVALS / vis['dyn']."""
    if t >= getattr(B, 'PROLOG_END', 0.0) or getattr(B, 'PROLOG_ROLLCALL', False):
        return None
    for fam, nama in (('A', 'Republic of Venice'), ('G', 'Republic of Pisa')):
        sp = getattr(AK, 'DYN_PROLOG', {}).get(nama)
        if sp is not None and sp.get('label') == label and fam in B.PIN_IN_PLAN and t >= B.PIN_IN_PLAN[fam]:
            return fam, nama
    return None


def selubung(B, AK, label, t):
    """(env, t0, t1) selubung yang DIPAKAI builder untuk label itu pada t (jalur yang sama
    dengan penggambaran). None bila label tidak aktif pada t."""
    jp = jalur_prolog(B, AK, label, t)
    if jp is not None:
        t0, t1 = B.PIN_IN_PLAN[jp[0]], B.PROLOG_END
        return AK.piece_env(t, t0, t1)[1], t0, t1
    iv = interval_label(B, label, t)
    if iv is None:
        return None
    return AK.piece_env(t, iv[0], iv[1])[1], iv[0], iv[1]


def paksa_sembunyi(B, AK, label, t):
    """Uji negatif: nolkan vektor S1 (di proses ini saja) pada JALUR YANG SAMA dengan yang dipakai
    builder untuk menggambar label itu pada t (prolog -> vis['dyn_prolog'][nama]; selain itu
    vis['dyn'][i] untuk tiap interval yang memuat t). Kembalikan deskripsi jalur."""
    vis = B._label_vis()
    jp = jalur_prolog(B, AK, label, t)
    if jp is not None:
        v = vis['dyn_prolog'][jp[1]]
        vis['dyn_prolog'][jp[1]] = [0.0] * len(v)
        return f"jalur prolog vis['dyn_prolog'][{jp[1]!r}]"
    idx = [i for i, (pol, spec, a0, a1) in enumerate(B.DYN_INTERVALS)
           if spec.get('label') == label and a0 <= t < a1]
    for i in idx:
        vis['dyn'][i] = [0.0] * len(vis['dyn'][i])
    return f"jalur interval vis['dyn'][{','.join(map(str, idx))}]"


def evaluasi_frame(mesin, fi, label, entri_polity, png=None):
    """-> dict(status, ...). status: tampil | disembunyikan | sah | luar-jendela | tak-tergambar."""
    B, AK = mesin.B, mesin.AK
    t = fi / mesin.FPS
    sel = selubung(B, AK, label, t)
    if sel is None:
        return dict(status='luar-jendela', ket='frame di luar jendela aktif label itu (prolog/DYN_INTERVALS)')
    env, t0, t1 = sel
    im, ctx = mesin.render(fi)
    cam = mesin.kamera_peta(ctx)
    recs = [r for r in ctx.rek if r['jenis'] == 'dyn' and r['spec'].get('label') == label]
    spec = recs[0]['spec'] if recs else next(iter(
        [s for _, s, a0, a1 in B.DYN_INTERVALS if s.get('label') == label]
        + [s for s in getattr(AK, 'DYN_PROLOG', {}).values() if s.get('label') == label]), None)
    if cam is None or spec is None:
        return dict(status='tak-tergambar', ket='kamera/spec tidak tersedia')
    rect = AK.dyn_screen_rect(cam, spec, pad=0)
    if png is not None:
        # tinta DI KOTAK label tidak boleh dibaca mentah: label peta lain / teks tag / leader
        # berwarna tinta sama. Kurangi baseline = tinta kotak itu pada render builder dengan
        # panggilan label ini DILEWATI; sisanya (kelebihan) harus >= MIN_INK.
        x0, y0 = max(0, int(rect[0])), max(0, int(rect[1]))
        x1, y1 = min(MAP_W, int(rect[2])), min(MAP_H, int(rect[3]))

        def _ink(arr):
            if x1 <= x0 or y1 <= y0:
                return 0
            reg = np.asarray(arr.convert('RGB'))[y0:y1, x0:x1].astype(int)
            return int((np.abs(reg - np.array(AK.DYN_INK)).max(axis=2) <= TOL_INK).sum())
        im0, _ = mesin.render(fi, lewati={r['idx'] for r in recs})
        dasar, ink = _ink(im0), _ink(png)
        lebih = ink - dasar
        if dasar > DASAR_RAMAI and lebih < 3 * MIN_INK:
            return dict(status='tak-pasti', rect=rect,
                        ket=f'kotak label di area ramai (tinta dasar {dasar} > {DASAR_RAMAI}, kelebihan {lebih}) — '
                            f'mode PNG tidak bisa memutuskan; pakai mode builder')
        tampak = lebih >= MIN_INK
        info = f'tinta di kotak={ink}, dasar tanpa label={dasar}, kelebihan={lebih} (min {MIN_INK})'
    else:
        a = max((r['a'] for r in recs), default=0.0)
        # KRITERIA TUNGGAL (jalur positif & uji negatif): tampil bila alpha tergambar >= 50% selubung
        # DAN > 0. Selubung diambil dari jalur yang sama dengan penggambaran (prolog vs interval).
        tampak = bool(recs) and a > 1e-6 and a >= 0.5 * max(env, 1e-6)
        info = f'alpha tergambar={a:.2f} selubung={env:.2f}'
    if tampak:
        return dict(status='tampil', ket=info, rect=rect)
    sah, alasan, ters = klasifikasi(ctx, rect)
    if png is not None:
        ters = ['(mode PNG: tersangka tag/leader tidak dinilai; lihat mode builder)']
    return dict(status='sah' if sah else 'disembunyikan', ket=f'{info}; {alasan}', rect=rect, tersangka=ters)


def jendela_tahan(B, sh, label):
    """(a, b) detik: bagian shot yang berada di tahan interval label (tanpa slap/peel)."""
    ts = []
    AK = B.AK
    for fam, nama in (('A', 'Republic of Venice'), ('G', 'Republic of Pisa')):
        sp = getattr(AK, 'DYN_PROLOG', {}).get(nama)
        if (sp is not None and sp.get('label') == label and not getattr(B, 'PROLOG_ROLLCALL', False)
                and fam in B.PIN_IN_PLAN and B.PIN_IN_PLAN[fam] < sh['t_selesai_s'] and B.PROLOG_END > sh['t_mulai_s']):
            ts.append((max(B.PIN_IN_PLAN[fam] + FADE, sh['t_mulai_s']),
                       min(B.PROLOG_END - FADE, sh['t_selesai_s'] - 1.0 / 30)))
    for pol, spec, t0, t1 in getattr(B, 'DYN_INTERVALS', []) or []:
        if spec.get('label') == label and t0 < sh['t_selesai_s'] and t1 > sh['t_mulai_s']:
            ts.append((max(t0 + FADE, sh['t_mulai_s']), min(t1 - FADE, sh['t_selesai_s'] - 1.0 / 30)))
    return ts


def parse_png(lst):
    out = []
    for s in lst or []:
        m = re.match(r'^([0-9.]+)=(.+)$', s)
        if not m:
            print(f'--png salah format: {s!r} (harus T=PATH)')
            sys.exit(2)
        out.append((float(m.group(1)), m.group(2)))
    return out



# =============================================================================== aturan jendela (2026-12-12)
RAMP_MAKS = 15        # frame: tanjakan pudar _pudar (LABEL_FADE_FR builder)
RENTANG_MAKS = 30     # frame: rentang alpha<0,5 tanpa alasan sah (butir 5)
TOLERANSI_TENANG = 15 # frame sesudah kamera tenang (butir 3)


def kamera_bergerak(B, fi, fps):
    """True bila frame fi jatuh di segmen CAM_KEYS yang nilainya berubah.
    Kamera tenang diambil dari CAM_KEYS (butir 2), bukan selisih piksel."""
    keys = getattr(B, 'CAM_KEYS', None)
    if not keys:
        return False
    t = fi / fps
    for (t0, z0, x0, y0), (t1, z1, x1, y1) in zip(keys, keys[1:]):
        if t0 <= t < t1 and (z0, x0, y0) != (z1, x1, y1):
            return True
    return False


def _kotak_panel_sah(B, AK, t, cam, shot):
    """Kotak penutup yang SAH (kartu + potongan panel/kliping/lembar fakta)
    dari geometri builder yang sama dengan _kotak_penutup — tanpa render."""
    out = []
    try:
        cur, t_in, t_out = B.card_at(t)
        im = B.CARDS.get(cur)
        if im is not None and im.width > 1 and t >= t_in:
            s_c, _a = AK.piece_env(t, t_in, t_out if t_out < B.T_END else None)
            out.append((B._vis_box_layar(14, 10, AK.vis_bbox(im), im.width, im.height, s_c),
                        f'kartu {cur}'))
    except Exception:
        pass
    mk = ((shot.get('mt') or {}).get('marker') or [{}])[0].get('lokasi')
    for p in getattr(B, 'PANELS', []) or []:
        if B.panel_state(p, t) is not None:
            for bb in B._panel_vis_boxes(p, t, cam, mk):
                out.append((bb, f'panel/kliping/lembar fakta {p["ev"]}'))
    return out


def sebab_geometri(mesin, fi, spec):
    """(sah, alasan, tersangka) penyebab label tersembunyi di frame fi, dari
    geometri builder (_kotak_penutup + kotak panel sah + leader inti) —
    cerminan _terpotong/_label_vis, tanpa render frame penuh. Klasifikasi
    render (klasifikasi) dipakai sebagai pembanding di frame nol pertama
    tiap rentang."""
    B, AK = mesin.B, mesin.AK
    t = fi / mesin.FPS
    if not hasattr(B, '_cam_frame') or not hasattr(B, '_kotak_penutup'):
        im, ctx = mesin.render(fi)
        cam = mesin.kamera_peta(ctx)
        rect = AK.dyn_screen_rect(cam, spec, pad=0)
        return klasifikasi(ctx, rect)
    cam, shot = B._cam_frame(t)
    rect = AK.dyn_screen_rect(cam, spec, pad=0)
    if rect[2] <= 0 or rect[3] <= 0 or rect[0] >= MAP_W or rect[1] >= MAP_H:
        return True, 'di luar area peta', []
    if rect[0] < SAFE or rect[1] < SAFE or rect[2] > MAP_W or rect[3] > MAP_H:
        return True, 'menyentuh tepi/safe-area/rel/band subtitle', []
    sah_boxes = _kotak_panel_sah(B, AK, t, cam, shot)
    kena_sah = [nm for bb, nm in sah_boxes if _irisan(rect, bb)]
    if kena_sah:
        return True, 'tertutup ' + ', '.join(sorted(set(kena_sah))), []
    tersangka = []
    pen = B._kotak_penutup(t, cam, shot)
    if any(_irisan(rect, bb) for bb in pen):
        tersangka.append('kotak tag (tag lokasi/keluarga) beririsan')
    # label dinamis lain yang aktif
    lain = []
    if t < getattr(B, 'PROLOG_END', 0.0):
        for fam, nama in (('A', 'Republic of Venice'), ('G', 'Republic of Pisa')):
            sp = getattr(AK, 'DYN_PROLOG', {}).get(nama)
            if sp is not None and sp is not spec and fam in B.PIN_IN_PLAN and t >= B.PIN_IN_PLAN[fam]:
                lain.append(AK.dyn_screen_rect(cam, sp, pad=0))
    else:
        for _pol, sp, t0, t1 in getattr(B, 'DYN_INTERVALS', []) or []:
            if sp is not spec and t0 <= t < t1:
                lain.append(AK.dyn_screen_rect(cam, sp, pad=0))
    if any(_irisan(rect, bb) for bb in lain):
        tersangka.append('label dinamis lain beririsan')
    # leader melintasi inti tinta > DYN_CORE_N_PX (aturan builder yang sama)
    try:
        core = AK.dyn_core_rect(cam, spec)
        own = AK.dyn_leader_seg(cam, spec)
        ambang = getattr(B, 'DYN_CORE_N_PX', 40)
        for p0, p1 in B._segmen_penutup(t, cam, shot):
            if (p0, p1) != own and B._seg_chord(p0, p1, core) > ambang:
                tersangka.append(f'leader melintasi inti label ({B._seg_chord(p0, p1, core):.0f} px > {ambang})')
                break
    except Exception:
        pass
    if tersangka:
        return False, 'tanpa alasan sah', tersangka
    return False, 'tanpa alasan sah (penyebab tak dikenal)', []


def vonis_rentang(frames, alpha, sah_map, bergerak_map, kembali):
    """Vonis satu rentang α<0,5 menurut aturan jendela gabungan.
    frames: daftar frame rentang (berurutan); alpha: dict fi->α S1;
    sah_map: dict fi->bool penyebab sah (frame nol; frame tanjakan mewarisi
    penyebab frame nol terdekat); bergerak_map: dict fi->bool kamera bergerak;
    kembali: True bila sesudah rentang label kembali α≥0,5 di jendela tahan.
    Kembalikan (lolos, [alasan gagal])."""
    gagal = []
    nol = [fi for fi in frames if alpha[fi] == 0]
    # butir 1: segmen 0<α<0,5 (tanjakan) maks 15 frame
    seg = []
    for fi in frames + [None]:
        if fi is not None and 0 < alpha[fi] < 0.5:
            seg.append(fi)
        else:
            if len(seg) > RAMP_MAKS:
                gagal.append(f'butir 1: tanjakan α<0,5 sepanjang {len(seg)} frame '
                             f'(f{seg[0]}-f{seg[-1]}) > {RAMP_MAKS} frame — bukan transisi pudar')
            seg = []
    if not nol:
        # rentang tanjakan tanpa ujung nol di jendela tahan
        if len(frames) > RENTANG_MAKS:
            gagal.append(f'butir 5: rentang α<0,5 {len(frames)} frame tanpa ujung nol beralasan sah '
                         f'> {RENTANG_MAKS} frame')
        if any(not bergerak_map[fi] for fi in frames) and len(frames) > RAMP_MAKS:
            gagal.append('butir 1/6: α<0,5 menetap di jendela kamera tenang')
        if not kembali and len(frames) > RAMP_MAKS:
            gagal.append('butir 4: tanjakan tidak pernah kembali penuh dan tidak berlanjut '
                         'ke keadaan tersembunyi yang sah')
        return (not gagal), gagal
    nol_tanpa = [fi for fi in nol if not sah_map.get(fi, False)]
    if not nol_tanpa:
        return True, []          # butir 4: berlanjut/kembali dari tersembunyi sah
    # ada frame nol tanpa alasan sah
    if len(frames) > RENTANG_MAKS:
        gagal.append(f'butir 5: rentang α<0,5 {len(frames)} frame dengan ujung nol tanpa alasan sah '
                     f'> {RENTANG_MAKS} frame')
    tenang_tanpa = [fi for fi in nol_tanpa if not bergerak_map[fi]]
    if tenang_tanpa:
        # toleransi butir 3: ujung nol jatuh saat kamera bergerak, ekor tenang ≤15 frame
        ekor = tenang_tanpa[-1] - tenang_tanpa[0] + 1
        if not (len(frames) <= RENTANG_MAKS and ekor <= TOLERANSI_TENANG
                and any(bergerak_map[fi] for fi in nol_tanpa) and kembali):
            gagal.append(f'butir 6: alpha 0 tanpa alasan sah di jendela kamera tenang '
                         f'(f{tenang_tanpa[0]}-f{tenang_tanpa[-1]}, {len(tenang_tanpa)} frame)')
    if not kembali:
        gagal.append('butir 4: label tidak kembali tampil dan tidak berlanjut ke '
                     'keadaan tersembunyi yang sah')
    return (not gagal), gagal


def uji_negatif_sintetis():
    """Empat uji negatif aturan jendela (draf rekonsiliasi) — semua harus GAGAL,
    plus dua kontrol positif yang harus LOLOS. Kembalikan (ok, [baris])."""
    baris = []
    def kasus(nama, alphas, sah, bergerak, kembali, harap_lolos):
        frames = list(range(len(alphas)))
        alpha = dict(enumerate(alphas))
        sah_map = {fi: sah for fi in frames}
        gerak_map = {fi: bergerak for fi in frames}
        lolos, gagal = vonis_rentang(frames, alpha, sah_map, gerak_map, kembali)
        ok = (lolos == harap_lolos)
        baris.append(f'uji negatif sintetis {nama}: {"LOLOS" if lolos else "GAGAL"} '
                     f'(harap {"LOLOS" if harap_lolos else "GAGAL"})'
                     + (f' — {"; ".join(gagal)}' if gagal else '')
                     + ('' if ok else '  <-- GERBANG RUSAK'))
        return ok
    ramp = [round(1 - i / 15, 3) for i in range(8, 15)]      # 0,47..0,07
    ok = True
    ok &= kasus('α=0,27 60 frame tenang', [0.27] * 60, False, False, True, False)
    ok &= kasus('tersembunyi tag >1,0 dtk kamera bergerak',
                ramp + [0.0] * 45 + ramp[::-1], False, True, True, False)
    ok &= kasus('α=0 31 frame tanpa alasan sah',
                ramp + [0.0] * 31 + ramp[::-1], False, True, True, False)
    ok &= kasus('tanjakan tak pernah kembali penuh',
                ramp + [0.0] * 20, False, False, False, False)
    ok &= kasus('kontrol positif: tertutup lembar fakta lama (Venice)',
                ramp + [0.0] * 300, True, False, False, True)
    ok &= kasus('kontrol positif: tanjakan pendek kamera bergerak kembali penuh',
                ramp + [0.0] * 3 + ramp[::-1], False, True, True, True)
    return ok, baris


def aliran_label(mesin, shots, entri):
    """Aliran label yang BENAR-BENAR digambar builder: (label, spec, t0, t1,
    vektor alpha S1, tag). t<PROLOG_END hanya label prolog yang digambar;
    interval dinamis yang tumpang prolog dipotong di PROLOG_END."""
    B, AK = mesin.B, mesin.AK
    vis = B._label_vis()
    out = []
    prolog_end = getattr(B, 'PROLOG_END', 0.0)
    if prolog_end > 0:
        for fam, nama in (('A', 'Republic of Venice'), ('G', 'Republic of Pisa')):
            sp = getattr(AK, 'DYN_PROLOG', {}).get(nama)
            if sp is not None and fam in B.PIN_IN_PLAN:
                out.append((sp['label'], sp, B.PIN_IN_PLAN[fam], prolog_end,
                            vis['dyn_prolog'][nama], f'prolog {nama}'))
    for i, (pol, spec, t0, t1) in enumerate(B.DYN_INTERVALS):
        a0 = max(t0, prolog_end) if prolog_end > 0 else t0
        if a0 < t1:
            out.append((spec['label'], spec, a0, t1, vis['dyn'][i], f'dyn[{i}] {pol}'))
    return out


def frame_tahan(mesin, shots, entri, label, t0, t1, tag):
    """Frame jendela tahan aliran: [t0+0,5, t1-0,5] ∩ shot rentang yang
    manifest-nya menyatakan label tampil (label prolog boleh tanpa entri)."""
    out = []
    for sh in shots:
        if not tag.startswith('prolog') and not any(
                e['shot'] == sh['id'] and e['label'] == label and e.get('tampil', True)
                for e in entri):
            continue
        a = max(t0 + FADE, sh['t_mulai_s'])
        b = min(t1 - FADE, sh['t_selesai_s'] - 1.0 / mesin.FPS)
        fi = int(-(-a * mesin.FPS // 1))  # ceil
        while fi / mesin.FPS <= b + 1e-9:
            out.append(fi)
            fi += 1
    return sorted(set(out))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    CL.argumen_umum(ap)
    ap.add_argument('--langkah', type=float, default=1.0, help='sampel tambahan tiap N dtk di jendela tahan (bawaan 1,0)')
    ap.add_argument('--png', action='append', help='T=PATH frame render untuk dinilai (mode PNG); boleh diulang')
    ap.add_argument('--uji-negatif', action='store_true', help='paksa satu label tersembunyi; gerbang harus GAGAL')
    args = ap.parse_args()
    mesin, shots = CL.siapkan('CEK_LABEL_DINAMIS_TAMPIL', args)
    B, AK = mesin.B, mesin.AK
    entri = (getattr(AK, 'DYN_MANIFEST', None) or {}).get('entri')
    if not entri or not getattr(AK, '_DYN_OK', True):
        print('CEK_LABEL_DINAMIS_TAMPIL: tidak bisa jalan — builder tanpa DYN_MANIFEST (label dinamis tak aktif)')
        return 2
    CL.kop('CEK_LABEL_DINAMIS_TAMPIL (label dinamis tampil=true tidak boleh disembunyikan S1)', mesin, shots,
           ['aturan jendela gabungan 2026-12-12: alpha S1 tiap frame jendela tahan; '
            'rentang alpha<0,5 dinilai per butir 1-6 (tanjakan <=15 frame, penyebab di frame nol, '
            'kamera tenang dari CAM_KEYS, berlanjut ke tersembunyi sah termasuk tertutup lembar '
            'fakta/panel, rentang tanpa alasan sah maks 30 frame, alpha 0 tanpa alasan sah di '
            'jendela tenang selalu GAGAL)'])
    gagal, diperiksa, catatan, n_ok = [], [], [], 0
    pertama_ok = None
    pertama_ok_lain = []

    # --------------------------------------------------------------- mode PNG
    if args.png:
        for t, path in parse_png(args.png):
            fi = int(round(t * mesin.FPS))
            sh = next((s for s in shots if s['t_mulai_s'] <= t < s['t_selesai_s']), None)
            if sh is None:
                print(f't={t}: di luar rentang shot')
                return 2
            png = Image.open(path)
            labels = [e['label'] for e in entri if e['shot'] == sh['id'] and e.get('tampil', True)]
            if not labels:
                print(f't={t} {sh["id"]}: tanpa label tampil=true — dilewati')
                continue
            for lb in sorted(set(labels)):
                r = evaluasi_frame(mesin, fi, lb, None, png=png)
                diperiksa.append(fi)
                print(f'  t={t:.2f} f{fi} {sh["id"]} {lb!r} [{os.path.basename(path)}]: {r["status"].upper()} — {r["ket"]}')
                if r['status'] == 'disembunyikan':
                    gagal.append(f'{sh["id"]} t={t:.2f}: label {lb!r} tampil=true TIDAK ADA di frame {os.path.basename(path)} ({r["ket"]})')
                elif r['status'] == 'tampil':
                    n_ok += 1
                elif r['status'] == 'tak-pasti':
                    catatan.append(f'{sh["id"]} t={t:.2f} {lb!r}: TAK PASTI — {r["ket"]}')
    # --------------------------------------------------------------- mode builder
    # Aturan jendela gabungan (2026-12-12): alpha S1 tiap frame jendela tahan,
    # per rentang alpha<0,5; penyebab di frame nol; kamera dari CAM_KEYS.
    else:
        aliran = aliran_label(mesin, shots, entri)
        # PERINGATAN label tampil=true tak pernah terlihat sepanjang satu shot
        peringatan = []
        for sh in shots:
            for lb in sorted({e['label'] for e in entri
                              if e['shot'] == sh['id'] and e.get('tampil', True)}):
                terlihat = False
                for label, spec, t0, t1, vec, tag in aliran:
                    if label != lb:
                        continue
                    for fi in frame_tahan(mesin, [sh], entri, label, t0, t1, tag):
                        if vec[fi] >= 0.5:
                            terlihat = True
                            break
                    if terlihat:
                        break
                if not terlihat:
                    peringatan.append(f'{sh["id"]} {lb!r}: tampil=true tetapi alpha tidak pernah '
                                      f'>=0,5 di jendela tahan shot ini (0 frame tahan terlihat)')
        for label, spec, t0, t1, vec, tag in aliran:
            frames = frame_tahan(mesin, shots, entri, label, t0, t1, tag)
            if not frames:
                catatan.append(f'{tag} {label!r}: tanpa frame tahan di rentang — dilewati')
                print(f'  {tag} {label!r}: tanpa frame tahan di rentang — dilewati')
                continue
            diperiksa.extend(frames)
            tampil_n = sum(1 for fi in frames if vec[fi] >= 0.5)
            n_ok += tampil_n
            # rentang alpha<0,5 (frame berurutan)
            rentang, cur = [], []
            for fi in frames:
                if vec[fi] < 0.5 and (not cur or fi == cur[-1] + 1):
                    cur.append(fi)
                else:
                    if cur:
                        rentang.append(cur)
                    cur = [fi] if vec[fi] < 0.5 else []
            if cur:
                rentang.append(cur)
            frame_set = set(frames)
            hasil = []
            for r in rentang:
                alpha = {fi: vec[fi] for fi in r}
                nol = [fi for fi in r if vec[fi] == 0]
                sah_map, sebab = {}, {}
                for fi in nol:
                    sah, alasan, ters = sebab_geometri(mesin, fi, spec)
                    sah_map[fi] = sah
                    sebab[fi] = (alasan, ters)
                # pembanding render di frame nol pertama rentang
                if nol:
                    im, ctx = mesin.render(nol[0])
                    cam = mesin.kamera_peta(ctx)
                    rect = AK.dyn_screen_rect(cam, spec, pad=0)
                    sah_r, alasan_r, _t = klasifikasi(ctx, rect)
                    if sah_r != sah_map[nol[0]]:
                        catatan.append(f'{tag} {label!r} f{nol[0]}: klasifikasi geometri '
                                       f'({"SAH" if sah_map[nol[0]] else "TANPA ALASAN"}: {sebab[nol[0]][0]}) '
                                       f'!= render ({"SAH" if sah_r else "TANPA ALASAN"}: {alasan_r}) — '
                                       f'vonis memakai geometri; periksa manual')
                bergerak_map = {fi: kamera_bergerak(B, fi, mesin.FPS) for fi in r}
                kembali = any(vec[fi] >= 0.5 for fi in frames if fi > r[-1])
                lolos, gagal_r = vonis_rentang(r, alpha, sah_map, bergerak_map, kembali)
                nol_txt = f'f{nol[0]}-f{nol[-1]}' if nol else 'tanpa nol'
                sebab_txt = ''
                if nol:
                    sebab_txt = f'; penyebab ujung nol: {sebab[nol[0]][0]}'
                    if nol[-1] != nol[0] and sebab[nol[-1]][0] != sebab[nol[0]][0]:
                        sebab_txt += f' -> {sebab[nol[-1]][0]}'
                    ters = sorted({x for fi in nol for x in sebab[fi][1]})
                    if ters:
                        sebab_txt += f'; tersangka: {"; ".join(ters)}'
                print(f'    rentang f{r[0]}-f{r[-1]} ({len(r)} frame, t={r[0] / mesin.FPS:.2f}-'
                      f'{r[-1] / mesin.FPS:.2f}, alpha min {min(alpha.values()):.2f}, nol {nol_txt}, '
                      f'kembali={kembali}): {"LOLOS" if lolos else "GAGAL"}{sebab_txt}'
                      + (f' — {"; ".join(gagal_r)}' if gagal_r else ''))
                if not lolos:
                    hasil.append(f'f{r[0]}-f{r[-1]}')
                    gagal.append(f'{tag} label {label!r} rentang f{r[0]}-f{r[-1]} '
                                 f'(t={r[0] / mesin.FPS:.2f}-{r[-1] / mesin.FPS:.2f}): '
                                 f'{"; ".join(gagal_r)}{sebab_txt}')
            print(f'  {tag} {label!r} [{t0:.2f},{t1:.2f}]: {tampil_n}/{len(frames)} frame tahan '
                  f'alpha>=0,5, {len(rentang)} rentang alpha<0,5'
                  + (f', GAGAL {" ".join(hasil)}' if hasil else ', semua rentang LOLOS aturan jendela'))
            sys.stdout.flush()
        for w in peringatan:
            print(f'  PERINGATAN {w}')
            catatan.append('PERINGATAN ' + w)
        # ------------------------------------------------------------- uji negatif
        if args.uji_negatif:
            ok_sint, baris_sint = uji_negatif_sintetis()
            for b_ in baris_sint:
                print(f'-- {b_}')
            print(f'VONIS UJI NEGATIF SINTETIS: {"TERTANGKAP" if ok_sint else "GAGAL-MENANGKAP"}')
            if not ok_sint:
                gagal.append('UJI NEGATIF SINTETIS GAGAL MENANGKAP — gerbang rusak')
            # paksa-sembunyi: pilih frame tampil kamera tenang yang TIDAK tertutup
            # lembar fakta/panel (kasus rapuh v10 Papal States f2629)
            kandidat = []
            for label, spec, t0, t1, vec, tag in aliran:
                for fi in frame_tahan(mesin, shots, entri, label, t0, t1, tag):
                    if vec[fi] >= 0.5 and not kamera_bergerak(B, fi, mesin.FPS):
                        sah, _a, _t = sebab_geometri(mesin, fi, spec)
                        if not sah:
                            kandidat.append((tag, label, spec, vec, fi))
                            break
            if not kandidat:
                print('-- uji negatif paksa-sembunyi: tidak ada frame tampil tenang tanpa '
                      'penutup sah — TIDAK SAH')
                return 2
            # utamakan jalur interval; jalur prolog sebagai uji kedua bila ada
            kandidat.sort(key=lambda k: k[0].startswith('prolog'))
            for urut, (tag, label, spec, vec, fi) in enumerate(kandidat[:2]):
                if urut == 1 and not kandidat[1][0].startswith('prolog'):
                    break
                t = fi / mesin.FPS
                sh = next((s for s in shots if s['t_mulai_s'] <= t < s['t_selesai_s']), shots[0])
                sebelum = evaluasi_frame(mesin, fi, label, None)
                jalur = paksa_sembunyi(B, AK, label, t)
                r = evaluasi_frame(mesin, fi, label, None)
                nama = 'UJI NEGATIF' if urut == 0 else 'UJI NEGATIF 2'
                print(f'-- uji negatif{" kedua" if urut else ""}: label {label!r} dipaksa alpha=0 '
                      f'di {sh["id"]} f{fi} via {jalur} (frame dipilih: tampil, kamera tenang, '
                      f'tidak tertutup lembar fakta/panel); sebelum paksa: '
                      f'{sebelum["status"].upper()} ({sebelum["ket"]}) -> sesudah: '
                      f'{r["status"].upper()} ({r["ket"]})')
                if r['status'] != 'disembunyikan':
                    print(f'VONIS {nama}: GAGAL-MENANGKAP (status {r["status"]})')
                    gagal.append(f'{nama} GAGAL MENANGKAP: label {label!r} dipaksa alpha=0 '
                                 f'di {sh["id"]} f{fi} tetapi gerbang menilai {r["status"]}')
                else:
                    print(f'VONIS {nama}: TERTANGKAP (label {label!r} {sh["id"]} f{fi}, jalur {jalur}; '
                          f'bukan dihitung sebagai pelanggaran data)')
    if catatan:
        print()
        print('-- catatan (bukan GAGAL) --')
        for c in catatan[:20]:
            print(f'  {c}')
        if len(catatan) > 20:
            print(f'  … +{len(catatan) - 20} catatan lagi')
    print()
    print(f'diperiksa: {len(set(diperiksa))} frame, {n_ok} kemunculan tampil, {len(shots)} shot '
          f'({shots[0]["id"]}-{shots[-1]["id"]})')
    for g in gagal:
        print(f'  PELANGGARAN {g}')
    print(f'CEK_LABEL_DINAMIS_TAMPIL: {"GAGAL" if gagal else "LOLOS"} — {len(gagal)} pelanggaran; berlaku hanya untuk builder '
          f'{mesin.nama_builder} sha256={mesin.sha_builder[:12]}…, plan sha256={mesin.sha_plan[:12]}…, '
          f'rentang {shots[0]["id"]}-{shots[-1]["id"]}')
    CL.tulis_hasil(args.hasil, CL.ringkasan('cek_label_dinamis_tampil', mesin, shots, gagal,
                                            sorted(set(diperiksa)), dict(catatan=catatan)))
    return 1 if gagal else 0


if __name__ == '__main__':
    sys.exit(main())
