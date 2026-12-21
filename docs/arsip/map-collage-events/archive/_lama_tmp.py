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
Shot tanpa entri tampil=true dilewati. Keluar 0 LOLOS, 1 GAGAL, 2 tidak bisa jalan.
--uji-negatif: sesudah lintasan normal, satu label yang LOLOS dipaksa tersembunyi (vektor S1
dinolkan di proses ini saja) dan gerbang harus menandainya GAGAL.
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


def evaluasi_frame(mesin, fi, label, entri_polity, png=None):
    """-> dict(status, ...). status: tampil | disembunyikan | sah | luar-jendela | tak-tergambar."""
    B, AK = mesin.B, mesin.AK
    t = fi / mesin.FPS
    iv = interval_label(B, label, t)
    if iv is None:
        return dict(status='luar-jendela', ket='frame di luar DYN_INTERVALS label itu')
    t0, t1 = iv
    im, ctx = mesin.render(fi)
    cam = mesin.kamera_peta(ctx)
    recs = [r for r in ctx.rek if r['jenis'] == 'dyn' and r['spec'].get('label') == label]
    spec = recs[0]['spec'] if recs else next(
        (s for _, s, a0, a1 in B.DYN_INTERVALS if s.get('label') == label), None)
    if cam is None or spec is None:
        return dict(status='tak-tergambar', ket='kamera/spec tidak tersedia')
    rect = AK.dyn_screen_rect(cam, spec, pad=0)
    env = AK.piece_env(t, t0, t1)[1]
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
        tampak = bool(recs) and a >= 0.5 * max(env, 1e-6)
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
           ['ambang: 0 frame tahan dengan label tampil=true tersembunyi tanpa alasan sah '
            '(luar peta / tepi-safe-area / tertutup panel-kliping-kartu)'])
    gagal, diperiksa, catatan, n_ok = [], [], [], 0
    pertama_ok = None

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
    else:
        for sh in shots:
            labels = sorted({e['label'] for e in entri if e['shot'] == sh['id'] and e.get('tampil', True)})
            if not labels:
                print(f'{sh["id"]}: tanpa label tampil=true — dilewati')
                continue
            sampel = dict(mesin.sampel_shot(sh, CL.frame_tambahan(args)))
            for lb in labels:
                frames = set()
                for a, b in jendela_tahan(B, sh, lb):
                    if b <= a:
                        continue
                    t = a
                    while t <= b:
                        frames.add(int(round(t * mesin.FPS)))
                        t += args.langkah
                    frames.add(int(round(b * mesin.FPS)))
                    frames |= {fi for fi in sampel if a <= fi / mesin.FPS <= b}
                if not frames:
                    catatan.append(f'{sh["id"]} {lb!r}: tanpa jendela tahan (shot terlalu pendek) — dilewati')
                    print(f'  {sh["id"]} {lb!r}: tanpa jendela tahan — dilewati')
                    continue
                hasil, sah_n, ok_n = [], 0, 0
                for fi in sorted(frames):
                    r = evaluasi_frame(mesin, fi, lb, None)
                    diperiksa.append(fi)
                    if r['status'] == 'disembunyikan':
                        gagal.append(f'{sh["id"]} f{fi} (t={fi / mesin.FPS:.2f}): label {lb!r} tampil=true DISEMBUNYIKAN '
                                     f'({r["ket"]}); tersangka: {"; ".join(r["tersangka"]) or "tidak ada tag/leader beririsan — penyebab tak dikenal"}')
                        hasil.append(f'f{fi}=SEMBUNYI')
                    elif r['status'] == 'sah':
                        sah_n += 1
                        catatan.append(f'{sh["id"]} f{fi}: {lb!r} tersembunyi SAH ({r["ket"]})')
                    elif r['status'] == 'tampil':
                        ok_n += 1
                        n_ok += 1
                        if pertama_ok is None:
                            pertama_ok = (sh, lb, fi)
                print(f'  {sh["id"]} {lb!r}: {ok_n}/{len(frames)} frame tahan tampil, {sah_n} tersembunyi sah'
                      + (f', GAGAL {" ".join(hasil)}' if hasil else ''))
                sys.stdout.flush()
        # ------------------------------------------------------------- uji negatif
        if args.uji_negatif:
            if pertama_ok is None:
                print('-- uji negatif: tidak ada label tampil yang bisa dipaksa — TIDAK SAH')
                return 2
            sh, lb, fi = pertama_ok
            vis = B._label_vis()['dyn']
            idx = [i for i, (pol, spec, a0, a1) in enumerate(B.DYN_INTERVALS)
                   if spec.get('label') == lb and a0 <= fi / mesin.FPS < a1]
            for i in idx:
                vis[i] = [0.0] * len(vis[i])
            r = evaluasi_frame(mesin, fi, lb, None)
            print(f'-- uji negatif: label {lb!r} dipaksa tersembunyi di {sh["id"]} f{fi} -> {r["status"].upper()} ({r["ket"]})')
            if r['status'] != 'disembunyikan':
                gagal.append(f'UJI NEGATIF GAGAL MENANGKAP: label {lb!r} dipaksa tersembunyi di {sh["id"]} f{fi} '
                             f'tetapi gerbang menilai {r["status"]}')
            else:
                print('UJI NEGATIF: TERTANGKAP (gerbang bisa menangkap; tidak dihitung sebagai pelanggaran data)')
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
