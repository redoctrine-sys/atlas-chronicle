#!/usr/bin/env python3
"""cek_tag_terdekat.py — gerbang B1-b (+ tambahan B1-c), review animatic 3 menit 2026-12-09
(map-collage-events §7 "Tag terdekat"; §3 "Tag tertambat").

Perintah:
    python3 cek_tag_terdekat.py --builder <modul_builder> --per-shot --rentang SH001-SH030

Di setiap frame sampel (sampel SAMA dengan cek_leader B1-a: frame pertama tiap tag alpha penuh,
tengah shot, akhir shot — lewat kelas Mesin di cek_leader.py):
  (1) TERDEKAT: pusat kotak TAMPAK tag (alpha >= 200, geometri tempel persis builder, dipotong
      tepi frame) harus LEBIH DEKAT ke titik tampil pin miliknya daripada ke titik tampil
      pin/marker/anchor lain mana pun yang tampak di frame itu — KECUALI bila tag punya
      leader (lihat (1b) di bawah).
  (1b) BERBASIS LEADER (jawaban 2 review Opus v4 segmen-01, 2026-12-11; Fase A 2026-12-11):
      tag yang punya leader MILIK pin tempat leader-nya berakhir (pin_xy sudah diambil
      dari dot argumen leader() bila ada) — asal tidak menumpang marker lain (butir (2)
      tetap GAGAL). Bila pusat tag lebih dekat ke pin lain daripada ke pin sendiri, itu
      PERINGATAN (bukan GAGAL); margin pusat < 5 px juga PERINGATAN. Alasan: penonton
      membaca kepemilikan dari leader, bukan dari kedekatan centroid semata; kasus nyata
      tag A segmen-01 (80,3 vs 79,8 px; 80,5 vs 80,1 px — selisih 0,1–0,5 px) tidak
      bermakna visual tapi GAGAL di aturan centroid lama. Tag TANPA leader tetap pakai
      aturan centroid lama (GAGAL bila lebih dekat ke pin lain) — uji negatif (tag palsu
      tanpa leader) tetap tertangkap.
  (2) TUMPANG: kotak tampak tag tidak boleh menutupi piksel marker lain (bintang, kotak, X,
      titik 5 px, cakram pin, anchor); tumpang = 0 px. Jejak marker diukur dari PIKSEL:
      render tanpa semua tag vs render tanpa semua tag + tanpa semua pin/marker/anchor;
      tiap piksel jejak diberikan ke titik marker terdekat (Voronoi), jejak marker milik
      tag itu sendiri dikecualikan.
  (3) TERTAMBAT (B1-c, tambahan): offset layar tag yang sama (pusat tag - titik pin) tidak
      boleh berbeda > 2 px antara dua frame sampel dengan kamera yang sama-sama diam
      (zoom beda <= 1 %, pusat kamera beda <= 2 px base).
Pin milik tag ditentukan seperti cek_leader (argumen dot leader(); tag lokasi = marker lokasi
event di plan; tag irisan = titik tempatnya; tag tepi anchor = bintang anchor).
GAGAL bila (2) atau (3) dilanggar, atau pin milik tag tidak bisa ditentukan / tidak tampak,
atau tag TANPA leader melanggar (1). PERINGATAN bila tag BER-leader melanggar (1) atau
margin pusatnya < 5 px. Keluar 0 LOLOS, 1 GAGAL, 2 tidak bisa jalan.
Tes negatif: --uji-negatif menyuntikkan satu tag palsu tepat di atas marker lain pada frame
pertama yang punya >= 2 titik pin, dan memastikan gerbang menandainya GAGAL.
"""
import argparse
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cek_leader as CL   # noqa: E402  (mesin bersama)

TOL_OFFSET = 2.0


def mask_layar(geom, shape):
    x0, y0, mk = geom
    out = np.zeros(shape, bool)
    h, w = mk.shape
    xs0, ys0 = max(0, x0), max(0, y0)
    xs1, ys1 = min(shape[1], x0 + w), min(shape[0], y0 + h)
    if xs1 > xs0 and ys1 > ys0:
        out[ys0:ys1, xs0:xs1] = mk[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0]
    return out


def idx_marker(ctx):
    return {r['idx'] for r in ctx.rek
            if r['jenis'] in ('marker', 'anchor', 'stem')
            or (r['jenis'] == 'paste' and r['g'] and r['g'][0] == 'pin')}


def cek_frame(mesin, fi, palsu=None):
    """Kembalikan (baris, info offset, peringatan). palsu = dict tag suntikan untuk uji negatif.
    baris = [(nama, ok, det)]; peringatan = [teks] untuk tag ber-leader yang melanggar
    centroid/margin (Fase A Tugas 5)."""
    full, ctx = mesin.render(fi)
    shape = (full.height, full.width)
    tags = mesin.daftar_tag(ctx)
    if palsu is not None:
        tags.append(palsu)
    titik = mesin.titik_tampil(ctx)
    idx_tag = {t['idx'] for t in tags if not t.get('anchor') and not t.get('palsu')}
    # jejak marker dari piksel
    a_im, _ = mesin.render(fi, lewati=idx_tag)
    b_im, _ = mesin.render(fi, lewati=idx_tag | idx_marker(ctx))
    foot = CL.mask_diff(CL.arr(a_im), CL.arr(b_im))
    for t in tags:                            # tag tepi anchor ikut terhapus bersama anchor: bukan marker
        if t.get('anchor'):
            foot &= ~mask_layar(CL.Mesin.geom_paste(t['r']), shape)
    pemilik = None
    if titik and foot.any():
        ys, xs = np.nonzero(foot)
        P = np.array([p for _, _, p in titik])
        d2 = (xs[:, None] - P[None, :, 0]) ** 2 + (ys[:, None] - P[None, :, 1]) ** 2
        pemilik = np.full(shape, -1, int)
        pemilik[ys, xs] = np.array([titik[k][0] for k in d2.argmin(axis=1)])
    rows, info, peringatan = [], {}, []
    cam = mesin.kamera_peta(ctx)
    for t in tags:
        mk = mask_layar(CL.Mesin.geom_paste(t['r']), shape)
        nama = t['nama']
        if not mk.any():
            continue
        ys, xs = np.nonzero(mk)
        c = ((xs.min() + xs.max() + 1) / 2.0, (ys.min() + ys.max() + 1) / 2.0)
        if t['pin_xy'] is None:
            rows.append((nama, False, f'pin milik tidak bisa ditentukan ({t["catatan"]})'))
            continue
        el = mesin.elemen_di_titik(ctx, t['pin_xy'])
        virtual_dot = False
        if el is None:
            # Perbaikan B (rakit segmen-01 2026-12-10): marker wilayah TIDAK digambar
            # dot-nya (R6 builder) — gerbang tidak boleh menuntut jejak dot yang memang
            # tidak ada. Titik marker sendiri (pin_xy) dipakai sebagai pin virtual untuk
            # perbandingan Voronoi; tumpang tetap diukur dari piksel marker lain.
            ev = (t['r'].get('g') or [None, None, None])[2] if nama.startswith('tag lokasi') else None
            if ev is not None and mesin.wilayah_event(ev) \
                    and 0 <= t['pin_xy'][0] < full.width and 0 <= t['pin_xy'][1] < full.height:
                virtual_dot = True
                own_idx, own_set = None, set()
                nama_pin = 'pin wilayah (virtual, R6: tanpa dot)'
            else:
                rows.append((nama, False, f'pin milik tidak tampak di frame (titik {t["pin_xy"][0]:.0f},{t["pin_xy"][1]:.0f}) '
                                          f'— tag tampil tanpa markernya (B1-c)'))
                continue
        else:
            own_idx, own_set = el[1], el[3]
            nama_pin = el[2]
        d_own = math.hypot(c[0] - t['pin_xy'][0], c[1] - t['pin_xy'][1])
        lain = []
        for idx, nm, p in titik:
            if idx in own_set or math.hypot(p[0] - t['pin_xy'][0], p[1] - t['pin_xy'][1]) <= 4.0:
                continue
            lain.append((math.hypot(c[0] - p[0], c[1] - p[1]), nm, p, idx))
        lain.sort(key=lambda z: z[0])
        # (1)/(1b) TERDEKAT: tag ber-leader -> pelanggaran centroid/margin = PERINGATAN;
        # tag tanpa leader -> GAGAL seperti dulu. Tumpang (2) tetap GAGAL untuk semua.
        punya_leader = t.get('leader_idx') is not None
        ok1 = not lain or d_own < lain[0][0]
        margin = (lain[0][0] - d_own) if lain else None
        if not ok1 and punya_leader:
            peringatan.append(f'f{fi} {nama}: pusat {d_own:.1f}px dari pin sendiri vs '
                             f'{lain[0][0]:.1f}px dari {lain[0][1]} — LEBIH DEKAT ke pin lain, '
                             f'tapi tag ber-leader ke pin sendiri (leader_idx={t["leader_idx"]}); '
                             f'kepemilikan dibaca dari leader, bukan centroid')
            ok1 = True
        elif lain and punya_leader and margin is not None and margin < 5.0:
            peringatan.append(f'f{fi} {nama}: margin pusat hanya {margin:.1f}px '
                             f'(pin sendiri {d_own:.1f}px vs {lain[0][1]} {lain[0][0]:.1f}px) — '
                             f'tag ber-leader, di bawah ambang peringatan 5 px')
        tumpang = 0
        if pemilik is not None:
            tumpang = int((mk & (pemilik >= 0) & ~np.isin(pemilik, list(own_set))).sum())
        ok2 = tumpang == 0
        det = f'pusat ({c[0]:.0f},{c[1]:.0f}) -> pin sendiri ({nama_pin}) {d_own:.1f}px'
        if lain:
            det += f'; terdekat lain: {lain[0][1]} {lain[0][0]:.1f}px'
        det += f'; tumpang marker lain={tumpang}px'
        if punya_leader:
            det += ' (ber-leader)'
        alasan = []
        if not ok1:
            alasan.append('LEBIH DEKAT ke pin lain')
        if not ok2:
            alasan.append('MENUTUPI marker lain')
        rows.append((nama, ok1 and ok2, det + ('' if ok1 and ok2 else ' — ' + ' & '.join(alasan))))
        if cam is not None and not t.get('palsu'):
            info[nama] = ((c[0] - t['pin_xy'][0], c[1] - t['pin_xy'][1]), (cam.zoom, cam.cx, cam.cy))
    return rows, info, peringatan


def suntik_palsu(mesin, fi):
    """Tag palsu (kotak 60x20) yang pusatnya tepat di titik pin/marker ke-2, pin milik = titik ke-1."""
    from PIL import Image
    _, ctx = mesin.render(fi)
    titik = mesin.titik_tampil(ctx)
    # rev. 2026-12-10 (uji 30 dtk): pasangan titik WAJIB terpisah >= 30 px. Marker yang berimpit
    # dengan anchor (marker Konstantinopel = titik anchor) bukan "marker lain" — tag palsu di atasnya
    # memang paling dekat ke pin sendiri, jadi uji itu tidak menguji apa pun (dulu dilaporkan
    # "gerbang rusak").
    pas = next(((a, b) for i, a in enumerate(titik) for b in titik[i + 1:]
                if math.hypot(a[2][0] - b[2][0], a[2][1] - b[2][1]) >= 30), None)
    if pas is None:
        return None
    (_, n1, p1), (_, n2, p2) = pas
    img = Image.new('RGBA', (60, 20), (200, 60, 30, 255))
    r = dict(img=img, x=p2[0] - 30, y=p2[1] - 10, s=1.0, a=1.0)
    return dict(idx=-1, nama=f'TAG PALSU (milik {n1}, ditaruh di atas {n2})', r=r, pin_xy=p1, r_dot=None,
                leader_idx=None, catatan='uji negatif', palsu=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    CL.argumen_umum(ap)
    ap.add_argument('--uji-negatif', action='store_true', help='jalankan tes negatif (tag palsu di atas marker lain harus GAGAL)')
    args = ap.parse_args()
    mesin, shots = CL.siapkan('CEK_TAG_TERDEKAT', args)
    CL.kop('CEK_TAG_TERDEKAT (B1-b + B1-c offset)', mesin, shots,
           ['ambang: tag TANPA leader — jarak pusat tag->pin sendiri < jarak ke pin/marker/anchor '
            'lain mana pun; tag BER-leader — pelanggaran centroid/margin < 5 px = PERINGATAN '
            '(kepemilikan dibaca dari leader); tumpang tag ∩ marker lain = 0 px (semua tag); '
            'offset tag beda <= 2 px antar-sampel kamera diam'])
    gagal, diperiksa, n = [], [], 0
    semua_peringatan = []
    jejak = {}            # nama tag -> [(fi, offset, cam)]
    for sh in shots:
        sampel = mesin.sampel_shot(sh, CL.frame_tambahan(args))
        if not sampel:
            gagal.append(f'{sh["id"]}: shot tanpa sampel')
            continue
        for fi, why in sampel.items():
            rows, info, peringatan = cek_frame(mesin, fi)
            semua_peringatan.extend(f'{sh["id"]} {p}' for p in peringatan)
            diperiksa.append(fi)
            print(f'== {sh["id"]} frame {fi} (t={fi / mesin.FPS:.2f}; {", ".join(why)}) — {len(rows)} tag')
            for nama, ok, det in rows:
                n += 1
                print(f'  {nama:34s} {"LOLOS" if ok else "GAGAL"}  {det}')
                if not ok:
                    gagal.append(f'{sh["id"]} f{fi} {nama}: {det}')
            for nama, (off, cam) in info.items():
                jejak.setdefault(nama, []).append((fi, off, cam))
            sys.stdout.flush()
    # (3) tertambat
    print()
    print('-- tertambat (B1-c): offset tag antar-sampel kamera diam --')
    n_pair = 0
    for nama, lst in sorted(jejak.items()):
        for i in range(len(lst)):
            for j in range(i + 1, len(lst)):
                (fa, oa, ca), (fb, ob, cb) = lst[i], lst[j]
                if abs(ca[0] - cb[0]) / ca[0] > 0.01 or math.hypot(ca[1] - cb[1], ca[2] - cb[2]) > 2.0:
                    continue
                n_pair += 1
                dd = math.hypot(oa[0] - ob[0], oa[1] - ob[1])
                if dd > TOL_OFFSET:
                    msg = f'{nama}: offset berubah {dd:.1f}px antara f{fa} dan f{fb} (kamera diam; ambang {TOL_OFFSET}px)'
                    print('  GAGAL', msg)
                    gagal.append(msg)
    print(f'  pasangan sampel kamera-diam dibandingkan: {n_pair}')
    neg = None
    if args.uji_negatif:
        print()
        print('-- uji negatif --')
        fi = None
        for sh in shots:
            palsu = None
            for fi in mesin.sampel_shot(sh):
                palsu = suntik_palsu(mesin, fi)
                if palsu is not None:
                    break
            if palsu is None:
                continue
            rows, _, _ = cek_frame(mesin, fi, palsu)
            r = [x for x in rows if x[0].startswith('TAG PALSU')]
            neg = bool(r) and not r[0][1]
            print(f'  {sh["id"]} f{fi}: {r[0][0] if r else "-"} -> '
                  f'{"GAGAL (benar)" if neg else "LOLOS (SALAH: gerbang tidak menangkap)"}'
                  + (f'  {r[0][2]}' if r else ''))
            break
        if neg is None:
            print('  tidak ada frame sampel dengan >= 2 titik pin terpisah >= 30 px — uji negatif DILEWATI '
                  '(bukan lolos; jalankan uji negatif pada rentang yang punya dua pin terpisah)')
        elif not neg:
            gagal.append('uji negatif: tag palsu di atas marker lain TIDAK tertangkap — gerbang rusak')
    print()
    print(f'diperiksa: {len(diperiksa)} frame sampel, {n} pengukuran tag, {len(shots)} shot '
          f'({shots[0]["id"]}-{shots[-1]["id"]})')
    if semua_peringatan:
        print()
        print('-- peringatan berbasis leader (bukan GAGAL) --')
        for w in semua_peringatan:
            print(f'  PERINGATAN {w}')
    print(f'CEK_TAG_TERDEKAT: {"GAGAL" if gagal else "LOLOS"} — {len(gagal)} pelanggaran, '
          f'{len(semua_peringatan)} peringatan; berlaku hanya untuk builder '
          f'{mesin.nama_builder} sha256={mesin.sha_builder[:12]}…, plan sha256={mesin.sha_plan[:12]}…, '
          f'rentang {shots[0]["id"]}-{shots[-1]["id"]}')
    CL.tulis_hasil(args.hasil, CL.ringkasan('cek_tag_terdekat', mesin, shots, gagal, diperiksa,
                                            dict(uji_negatif=neg, peringatan=semua_peringatan)))
    return 1 if gagal else 0


if __name__ == '__main__':
    sys.exit(main())
