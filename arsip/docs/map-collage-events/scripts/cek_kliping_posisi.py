#!/usr/bin/env python3
"""cek_kliping_posisi.py — gerbang baru (a), perintah Skipper 2026-12-11 13:05 WIB poin 1(a);
temuan Opus: S2 v1 T3 (kliping ev_021 menutup tag CONSTANTINOPLE → "STANTINOPLE", t=106,27) dan
S1 v5 T1 (thumbnail "New Sultan" SH016–SH024 bergeser + leader berubah vs v4, tak tercatat).

Tiga pemeriksaan, satu skrip:
  (1) TUMPANG (mode builder, bawaan): kotak TAMPAK kliping (mini panel; paste `kliping`, alpha >= 200)
      tidak boleh menutupi piksel tag aktif mana pun (paste `tag`, alpha tampak >= 200/255) di frame
      sampel mana pun. Ambang `--ambang-px` (bawaan 0 = tumpang 0 px, sama dengan cek_tag_terdekat).
  (2) POSISI ANTAR-VERSI, builder (`--simpan-posisi FILE` lalu `--bandingkan FILE`): posisi kotak
      kliping + titik ujung leader kliping (dot → tag_xy) per frame sampel disimpan sebagai
      snapshot JSON; versi berikutnya dibandingkan dengan snapshot. Selisih kotak/ujung leader
      > `--geser-px` (bawaan 2 px) = GAGAL kecuali shot/event itu dicatat lewat `--diizinkan`.
  (3) POSISI ANTAR-VERSI, video (`--video-lama V1.mp4 --video-baru V2.mp4`): bila tak ada snapshot
      builder lama, bandingkan piksel kedua video pada timestamp sama tiap `--langkah` dtk (bawaan 1,5)
      DI SEKITAR kliping + leader-nya (kotak builder sekarang + margin `--margin` 60 px). Piksel
      berbeda (> 40/kanal) lebih dari `--ambang-selisih` (bawaan 400) = GAGAL, kecuali shot/event
      dicatat `--diizinkan`. Area tak terkait (mis. strip kartu) otomatis di luar kotak; area lain
      yang sengaja berubah boleh dikecualikan `--abaikan x0,y0,x1,y1` (boleh diulang).
Perintah:
    python3 cek_kliping_posisi.py --builder anim_3menit --per-shot --rentang SH001-SH026 \
        [--simpan-posisi snap.json | --bandingkan snap.json | --video-lama a.mp4 --video-baru b.mp4] \
        [--diizinkan SH016,ev_021] [--uji-negatif] [--hasil FILE.json]
Shot tanpa kliping dilewati. Keluar 0 LOLOS, 1 GAGAL, 2 tidak bisa jalan.
--uji-negatif: pada frame pertama yang punya kliping DAN tag tampak, kotak kliping digeser
(di memori, proses ini saja) sehingga pusatnya tepat di atas pusat tag; pemeriksaan (1) harus
menandainya GAGAL. Bila tak ada frame dengan kliping + tag, tes dilaporkan TAK SAH (keluar 2).
(Dulu CLIP_OFF=(-110,90) — nilai S2 v1; geser sintetis tidak bergantung pada nilai konstanta builder.)
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cek_leader as CL   # noqa: E402  (mesin bersama)

try:
    from collage import MAP_W, MAP_H
except Exception:  # pragma: no cover
    MAP_W, MAP_H = 1120, 623

THR_PIKSEL = 40       # selisih per kanal (sama dengan sapuan Opus v5)


# ------------------------------------------------------------------ geometri
def _mask_layar(geom, shape=(MAP_H, MAP_W)):
    x0, y0, mk = geom
    out = np.zeros(shape, bool)
    h, w = mk.shape
    xs0, ys0 = max(0, x0), max(0, y0)
    xs1, ys1 = min(shape[1], x0 + w), min(shape[0], y0 + h)
    if xs1 > xs0 and ys1 > ys0:
        out[ys0:ys1, xs0:xs1] = mk[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0]
    return out


def _bbox(geom):
    x0, y0, mk = geom
    ys, xs = np.nonzero(mk)
    if len(xs) == 0:
        return None
    return (x0 + int(xs.min()), y0 + int(ys.min()), x0 + int(xs.max()) + 1, y0 + int(ys.max()) + 1)


def potret_frame(mesin, ctx):
    """-> (kliping[list dict], tag[list dict]) pada frame yang sudah dirender."""
    klip, tags = [], []
    leaders = {}
    for r in ctx.rek:
        if r['jenis'] == 'leader':
            leaders.setdefault(id(r['img']), r)
    for r in ctx.rek:
        if r['jenis'] != 'paste' or not r.get('g'):
            continue
        jenis, nama = r['g'][0], r['g'][1]
        if jenis == 'kliping' and r['a'] >= 0.5:
            geom = CL.Mesin.geom_paste(r, 200)
            bb = _bbox(geom)
            if bb is None:
                continue
            L = leaders.get(id(r['img']))
            klip.append(dict(nama=nama, ev=r['g'][2], bbox=bb, geom=geom,
                             leader=None if L is None else dict(dot=[round(v, 1) for v in L['dot']],
                                                                 tag_xy=[round(float(v), 1) for v in L['tag_xy']])))
        elif jenis == 'tag' and r['a'] >= CL.ALPHA_TAMPAK:
            geom = CL.Mesin.geom_paste(r, 200)
            if _bbox(geom) is not None:
                tags.append(dict(nama=nama, ev=r['g'][2], geom=geom))
    return klip, tags


def tumpang(klip, tags):
    """[(nama_kliping, nama_tag, piksel)] untuk pasangan yang beririsan."""
    out = []
    for k in klip:
        mk = _mask_layar(k['geom'])
        for t in tags:
            n = int((mk & _mask_layar(t['geom'])).sum())
            if n > 0:
                out.append((k['nama'], t['nama'], n))
    return out


def frame_sapuan(mesin, shot, langkah, tambahan):
    f0, f1 = mesin.rentang_frame(shot)
    out = dict(mesin.sampel_shot(shot, tambahan))
    if langkah > 0:
        t = shot['t_mulai_s']
        while t <= shot['t_selesai_s']:
            fi = int(round(t * mesin.FPS))
            if f0 <= fi <= f1:
                out.setdefault(fi, ['sapuan berkala'])
            t += langkah
    return dict(sorted(out.items()))


def diizinkan(izin, shot_id, ev):
    return shot_id in izin or (ev is not None and ev in izin)


# ------------------------------------------------------------------ mode video
def ekstrak(video, langkah, folder):
    cmd = ['ffmpeg', '-v', 'error', '-i', video, '-vf', f'fps=1/{langkah}', '-start_number', '0',
           os.path.join(folder, 'f%05d.png')]
    subprocess.run(cmd, check=True)
    return sorted(os.listdir(folder))


def bandingkan_video(mesin, shots, args, izin, abaikan):
    """-> (pelanggaran[list str], diperiksa[list fi]). Bandingkan piksel di sekitar kliping."""
    gagal, diperiksa = [], []
    with tempfile.TemporaryDirectory() as d1, tempfile.TemporaryDirectory() as d2:
        a = ekstrak(args.video_lama, args.langkah, d1)
        b = ekstrak(args.video_baru, args.langkah, d2)
        n = min(len(a), len(b))
        if len(a) != len(b):
            print(f'  (peringatan) jumlah frame sapuan beda: lama {len(a)} vs baru {len(b)}; dipakai {n}')
        for sh in shots:
            f0, f1 = mesin.rentang_frame(sh)
            k_awal = int(np.ceil(sh['t_mulai_s'] / args.langkah))
            k_akhir = int(sh['t_selesai_s'] // args.langkah)
            for k in range(k_awal, min(k_akhir, n - 1) + 1):
                t = k * args.langkah
                fi = int(round(t * mesin.FPS))
                if not (f0 <= fi <= f1):
                    continue
                _, ctx = mesin.render(fi)
                klip, _ = potret_frame(mesin, ctx)
                for kl in klip:
                    if diizinkan(izin, sh['id'], kl['ev']):
                        continue
                    x0, y0, x1, y1 = kl['bbox']
                    pts = [(x0, y0), (x1, y1)]
                    if kl['leader']:
                        pts += [tuple(kl['leader']['dot']), tuple(kl['leader']['tag_xy'])]
                    m = args.margin
                    X0 = max(0, int(min(p[0] for p in pts)) - m)
                    Y0 = max(0, int(min(p[1] for p in pts)) - m)
                    X1 = min(MAP_W, int(max(p[0] for p in pts)) + m)
                    Y1 = min(MAP_H, int(max(p[1] for p in pts)) + m)
                    A = np.asarray(Image.open(os.path.join(d1, a[k])).convert('RGB'))[Y0:Y1, X0:X1].astype(int)
                    Bm = np.asarray(Image.open(os.path.join(d2, b[k])).convert('RGB'))[Y0:Y1, X0:X1].astype(int)
                    beda = (np.abs(A - Bm).max(axis=2) > THR_PIKSEL)
                    for (ax0, ay0, ax1, ay1) in abaikan:
                        sx0, sy0 = max(ax0 - X0, 0), max(ay0 - Y0, 0)
                        sx1, sy1 = min(ax1 - X0, beda.shape[1]), min(ay1 - Y0, beda.shape[0])
                        if sx1 > sx0 and sy1 > sy0:
                            beda[sy0:sy1, sx0:sx1] = False
                    n_beda = int(beda.sum())
                    diperiksa.append(fi)
                    if n_beda > args.ambang_selisih:
                        ys, xs = np.nonzero(beda)
                        gagal.append(f'{sh["id"]} t={t:.1f} {kl["nama"]}: {n_beda} piksel beda (> {args.ambang_selisih}) '
                                     f'di ({X0 + int(xs.min())},{Y0 + int(ys.min())})-({X0 + int(xs.max())},{Y0 + int(ys.max())}) '
                                     f'antar-video — posisi/leader kliping berubah tanpa catatan')
    return gagal, diperiksa


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    CL.argumen_umum(ap)
    ap.add_argument('--ambang-px', type=int, default=0, help='tumpang kliping∩tag maksimum yang diizinkan (piksel, bawaan 0)')
    ap.add_argument('--langkah', type=float, default=1.5, help='sapuan berkala tiap N dtk (bawaan 1,5; 0 = hanya sampel cek_leader)')
    ap.add_argument('--simpan-posisi', default=None, help='tulis snapshot posisi kliping/leader ke JSON ini')
    ap.add_argument('--bandingkan', default=None, help='bandingkan posisi sekarang dengan snapshot JSON versi sebelumnya')
    ap.add_argument('--geser-px', type=float, default=2.0, help='toleransi geser kotak/ujung leader antar-versi (bawaan 2 px)')
    ap.add_argument('--video-lama', default=None)
    ap.add_argument('--video-baru', default=None)
    ap.add_argument('--margin', type=int, default=60)
    ap.add_argument('--ambang-selisih', type=int, default=400, help='piksel beda maksimum di sekitar kliping (bawaan 400)')
    ap.add_argument('--abaikan', action='append', default=[], help='x0,y0,x1,y1 area yang sengaja berubah (boleh diulang)')
    ap.add_argument('--diizinkan', default='', help='shot/event yang perubahannya SUDAH dicatat, koma: SH016,ev_021')
    ap.add_argument('--uji-negatif', action='store_true', help='geser kliping ke atas tag (sintetis); gerbang (1) harus GAGAL')
    args = ap.parse_args()
    izin = {s.strip() for s in args.diizinkan.split(',') if s.strip()}
    abaikan = [tuple(int(v) for v in s.split(',')) for s in args.abaikan]
    if bool(args.video_lama) != bool(args.video_baru):
        print('CEK_KLIPING_POSISI: --video-lama dan --video-baru harus berpasangan')
        return 2
    mesin, shots = CL.siapkan('CEK_KLIPING_POSISI', args)
    B = mesin.B
    CL.kop('CEK_KLIPING_POSISI (kliping vs tag aktif + posisi antar-versi)', mesin, shots,
           [f'ambang: tumpang kliping∩tag <= {args.ambang_px} px; geser antar-versi <= {args.geser_px} px (builder) '
            f'atau <= {args.ambang_selisih} piksel beda (video); shot/event --diizinkan dikecualikan'])
    gagal, diperiksa, n_klip = [], [], 0
    contoh = None          # (shot, fi, klip, tags) pertama yang punya kliping + tag (uji negatif)
    snap = {}
    lama = None
    if args.bandingkan:
        lama = json.load(open(args.bandingkan, encoding='utf-8'))
        print(f'  snapshot pembanding: {args.bandingkan} (builder {lama.get("builder_sha256", "?")[:12]}…, '
              f'plan {lama.get("plan_sha256", "?")[:12]}…)')
        if lama.get('plan_sha256') != mesin.sha_plan:
            print('  (peringatan) sha plan snapshot ≠ plan sekarang — selisih mungkin berasal dari plan')

    for sh in shots:
        ada = False
        for fi in frame_sapuan(mesin, sh, args.langkah, CL.frame_tambahan(args)):
            _, ctx = mesin.render(fi)
            klip, tags = potret_frame(mesin, ctx)
            if not klip:
                continue
            ada = True
            n_klip += len(klip)
            if contoh is None and tags:
                contoh = (sh['id'], fi, klip, tags)
            diperiksa.append(fi)
            for nk, nt, px in tumpang(klip, tags):
                ev = next((k['ev'] for k in klip if k['nama'] == nk), None)
                if px > args.ambang_px:
                    gagal.append(f'{sh["id"]} f{fi} (t={fi / mesin.FPS:.2f}): {nk} menutupi {nt} {px} px (> {args.ambang_px})')
            for k in klip:
                snap.setdefault(sh['id'], {})[str(fi)] = snap.get(sh['id'], {}).get(str(fi), []) + [
                    dict(nama=k['nama'], ev=k['ev'], bbox=list(k['bbox']), leader=k['leader'])]
                if lama is not None and not diizinkan(izin, sh['id'], k['ev']):
                    ref = [r for r in (lama.get('shot', {}).get(sh['id'], {}).get(str(fi), [])) if r['nama'] == k['nama']]
                    if not ref:
                        gagal.append(f'{sh["id"]} f{fi}: {k["nama"]} ada sekarang tapi tidak di snapshot lama '
                                     f'(muncul/hilang tanpa catatan)')
                        continue
                    r0 = ref[0]
                    d_box = max(abs(a - b) for a, b in zip(r0['bbox'], k['bbox']))
                    d_led = 0.0
                    if (r0['leader'] is None) != (k['leader'] is None):
                        d_led = 999.0
                    elif k['leader']:
                        d_led = max(abs(a - b) for a, b in zip(r0['leader']['dot'] + r0['leader']['tag_xy'],
                                                               k['leader']['dot'] + k['leader']['tag_xy']))
                    if d_box > args.geser_px or d_led > args.geser_px:
                        gagal.append(f'{sh["id"]} f{fi} (t={fi / mesin.FPS:.2f}): {k["nama"]} bergeser — kotak {d_box:.0f} px, '
                                     f'leader {d_led:.0f} px (> {args.geser_px}) tanpa catatan: '
                                     f'lama bbox {r0["bbox"]} leader {r0["leader"]} → baru bbox {list(k["bbox"])} leader {k["leader"]}')
        print(f'  {sh["id"]}: ' + ('kliping diperiksa' if ada else 'tanpa kliping — dilewati'))
        sys.stdout.flush()
    if args.video_lama:
        print('-- bandingkan video (piksel di sekitar kliping + leader) --')
        g2, d2 = bandingkan_video(mesin, shots, args, izin, abaikan)
        gagal += g2
        diperiksa += d2
    if args.simpan_posisi:
        json.dump(dict(builder_sha256=mesin.sha_builder, plan_sha256=mesin.sha_plan, rentang=[shots[0]['id'], shots[-1]['id']],
                       langkah=args.langkah, shot=snap), open(args.simpan_posisi, 'w', encoding='utf-8'), indent=1)
        print(f'snapshot posisi kliping ditulis: {args.simpan_posisi}')
    if args.uji_negatif:
        if contoh is None:
            print('CEK_KLIPING_POSISI: uji negatif TAK SAH — tidak ada frame dengan kliping + tag tampak di rentang ini')
            return 2
        sid, fi, klip, tags = contoh
        k, t = klip[0], tags[0]
        kx0, ky0, mk = k['geom']
        tx0, ty0, tm = t['geom']
        gx = int(tx0 + tm.shape[1] / 2 - (kx0 + mk.shape[1] / 2))
        gy = int(ty0 + tm.shape[0] / 2 - (ky0 + mk.shape[0] / 2))
        k_geser = dict(k, geom=(kx0 + gx, ky0 + gy, mk))
        hit = tumpang([k_geser], [t])
        print(f'-- uji negatif: {k["nama"]} digeser ({gx:+d},{gy:+d}) ke atas {t["nama"]} di {sid} f{fi} -> '
              + (f'tumpang {hit[0][2]} px TERTANGKAP' if hit else 'TIDAK tertangkap'))
        if not hit:
            gagal.append(f'UJI NEGATIF GAGAL MENANGKAP: kliping digeser ke atas tag di {sid} f{fi} tapi tumpang 0 px')
        else:
            print('UJI NEGATIF: TERTANGKAP (gerbang bisa menangkap; tidak dihitung sebagai pelanggaran data)')
    print()
    print(f'diperiksa: {len(set(diperiksa))} frame, {n_klip} kemunculan kliping, {len(shots)} shot '
          f'({shots[0]["id"]}-{shots[-1]["id"]})')
    for g in gagal[:40]:
        print(f'  PELANGGARAN {g}')
    if len(gagal) > 40:
        print(f'  … +{len(gagal) - 40} pelanggaran lagi')
    print(f'CEK_KLIPING_POSISI: {"GAGAL" if gagal else "LOLOS"} — {len(gagal)} pelanggaran; berlaku hanya untuk builder '
          f'{mesin.nama_builder} sha256={mesin.sha_builder[:12]}…, plan sha256={mesin.sha_plan[:12]}…, '
          f'rentang {shots[0]["id"]}-{shots[-1]["id"]}')
    CL.tulis_hasil(args.hasil, CL.ringkasan('cek_kliping_posisi', mesin, shots, gagal, sorted(set(diperiksa))))
    return 1 if gagal else 0


if __name__ == '__main__':
    sys.exit(main())
