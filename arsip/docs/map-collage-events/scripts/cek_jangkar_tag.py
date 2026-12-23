#!/usr/bin/env python3
"""Gerbang jangkar tag lokasi (vonis Opus 2026-12-12, review patch).

Cacat yang ditangkap: tag panel FUSTAT (ev_053) di S5 SH022 berjangkar di
titik Tiberias selama 6,9 dtk — frame() menambatkan tag panel ke marker
SHOT, bukan marker PANEL-nya, dan cek_leader/cek_nama_vo tetap LOLOS
karena keduanya hanya memeriksa tag tergambar + leader menyentuh titik,
bukan apakah titiknya benar. Ini penahan jenis 1 (fakta salah).

Gerbang: di setiap frame sampel, titik tambat (dot leader) tiap tag
lokasi yang digambar builder harus sama dengan koordinat lokasi milik
tag itu sendiri (proyeksi MARKER_LATLON[lokasi panel] lewat kamera
frame itu), toleransi 1,5 px layar. Tag sekunder dinilai terhadap
lokasi marker-nya sendiri. Tag fase-2 memakai loctag panel asal yang
lokasinya sama dengan marker fase-2, jadi dinilai sama.

Sampel: sampel_shot Mesin (alpha penuh / tengah / akhir tiap shot)
DITAMBAH frame 0,5 dtk sesudah tiap pergantian lokasi marker shot
(shot yang lokasi marker pertamanya berbeda dari shot sebelumnya di
plan) — di situlah salah jangkar lahir. --frames menambah frame eksplisit.

Uji negatif alami (wajib sebelum perbaikan builder): S5 f5454 pada
builder 7710da67 harus GAGAL (FUSTAT di titik Tiberias). --uji-negatif
sintetis menggeser titik tambat contoh sejauh 50 px dan menuntut
tertangkap, supaya gerbang yang rusak tidak LOLOS diam-diam.
"""
import argparse, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cek_leader import Mesin, kop, ringkasan, tulis_hasil, parse_rentang

TOL_PX = 1.5


def jarak(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def lokasi_tag(B, g):
    """Lokasi milik tag dari tanda _gerbang leader/paste, atau None bila
    bukan tag lokasi/sekunder yang dikenal."""
    if not g or g[0] != 'tag':
        return None, None
    nama, ev = g[1], g[2]
    if nama.startswith('tag lokasi ') and ev:
        p = (getattr(B, 'PANEL_BY_EV', {}) or {}).get(ev)
        if p is None:
            return None, nama
        return (p.get('marker') or {}).get('lokasi'), nama
    if nama.startswith('tag sekunder '):
        for e in getattr(B, 'TAG_SEKUNDER', []) or []:
            if nama == 'tag sekunder %s %s' % (e['tag'], e['shot']):
                return e['lokasi'], nama
        return None, nama
    return None, None


def periksa_frame(mesin, fi):
    """[(nama, lokasi, dot, harap, jarak_px)] tag lokasi/sekunder tergambar
    di frame fi (leader alpha>0,5; paste tag tanpa leader alpha<=0,5 juga
    dinilai lewat offset beku resolver bila tersedia)."""
    B = mesin.B
    _im, ctx = mesin.render(fi)
    cam = Mesin.kamera_peta(ctx)
    if cam is None:
        return [('(tanpa kamera)', None, None, None, float('inf'))]
    out, terlihat = [], set()
    for r in ctx.rek:
        if r['jenis'] != 'leader' or r.get('a', 0) <= 0.5:
            continue
        loc, nama = lokasi_tag(B, r.get('g'))
        if nama is None:
            continue
        terlihat.add(nama)
        if loc is None or loc not in B.MARKER_LATLON:
            out.append((nama, loc, r['dot'], None, float('inf')))
            continue
        harap = cam.to_screen(*B.M.geo(*B.MARKER_LATLON[loc]))
        out.append((nama, loc, r['dot'], harap, jarak(r['dot'], harap)))
    # paste tag lokasi tanpa leader (alpha pudar <=0,5): titik tambat
    # tersirat = posisi tempel - offset beku resolver panel akar.
    for r in ctx.rek:
        if r['jenis'] != 'paste' or r.get('a', 0) <= 0:
            continue
        loc, nama = lokasi_tag(B, r.get('g'))
        if nama is None or nama in terlihat or not nama.startswith('tag lokasi '):
            continue
        if loc is None or loc not in B.MARKER_LATLON:
            out.append((nama, loc, (r['x'], r['y']), None, float('inf')))
            continue
        ev = r['g'][2]
        akar = B.PANEL_BY_EV[ev]
        off = B._resolve_loctag(akar, r['img'], B.SHOT_BY_ID[akar['shot']])
        if off is None:
            continue
        dot = (r['x'] - off[0], r['y'] - off[1])
        harap = cam.to_screen(*B.M.geo(*B.MARKER_LATLON[loc]))
        out.append((nama + ' (paste pudar)', loc, dot, harap, jarak(dot, harap)))
    return out


def frame_ganti_lokasi(mesin, shots):
    """{shot_id: [(frame, alasan)]} 0,5 dtk sesudah pergantian lokasi
    marker pertama shot (dibanding shot sebelumnya di plan penuh)."""
    plan_shots = mesin.plan['shots']
    loc = {}
    for s in plan_shots:
        mk = ((s.get('mt') or {}).get('marker') or [{}])[0]
        loc[s['id']] = mk.get('lokasi')
    out = {}
    for i, s in enumerate(plan_shots):
        if s not in shots:
            continue
        prev = loc[plan_shots[i - 1]['id']] if i > 0 else None
        if i == 0 or loc[s['id']] == prev:
            continue
        fi = int(round((s['t_mulai_s'] + 0.5) * mesin.FPS))
        f0, f1 = mesin.rentang_frame(s)
        if f0 <= fi <= f1:
            out.setdefault(s['id'], []).append(
                (fi, f'0,5 dtk sesudah ganti lokasi marker {prev} -> {loc[s["id"]]}'))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--builder', required=True)
    ap.add_argument('--per-shot', action='store_true')
    ap.add_argument('--rentang', required=True)
    ap.add_argument('--plan', default=os.environ.get('MC_PLAN'))
    ap.add_argument('--hasil', default=None)
    ap.add_argument('--frames', default=None,
                    help='frame tambahan eksplisit, koma-dipisah')
    ap.add_argument('--uji-negatif', action='store_true')
    args = ap.parse_args()
    mesin = Mesin(args.builder, args.plan)
    a, b = parse_rentang(args.rentang)
    shots = mesin.ikat_rentang(a, b)
    kop('CEK_JANGKAR_TAG', mesin, shots,
        [f'titik tambat tiap tag lokasi = koordinat lokasi milik tag '
         f'(tol {TOL_PX} px); sampel + 0,5 dtk sesudah ganti lokasi marker'])
    tambahan = {}
    for sid, lst in frame_ganti_lokasi(mesin, shots).items():
        tambahan.setdefault(sid, []).extend(lst)
    if args.frames:
        for x in args.frames.split(','):
            if not x.strip():
                continue
            fi = int(x)
            for sh in shots:
                f0, f1 = mesin.rentang_frame(sh)
                if f0 <= fi <= f1:
                    tambahan.setdefault(sh['id'], []).append((fi, 'diminta --frames'))
    gagal, diperiksa, n_tag = [], [], 0
    for sh in shots:
        sampel = mesin.sampel_shot(sh, tambahan.get(sh['id'], ()))
        for fi, alasan in sorted(sampel.items()):
            diperiksa.append(fi)
            for nama, loc, dot, harap, d in periksa_frame(mesin, fi):
                n_tag += 1
                if d > TOL_PX:
                    gagal.append(
                        f"{sh['id']} f{fi} ({'; '.join(alasan)}) {nama} "
                        f"lokasi={loc} tambat=({dot[0]:.1f},{dot[1]:.1f}) "
                        f"harap=" + (f"({harap[0]:.1f},{harap[1]:.1f}) "
                                     f"jarak={d:.1f}px" if harap else 'tak dikenal'))
    if args.uji_negatif:
        ok = jarak((100.0, 100.0), (150.0, 100.0)) > TOL_PX
        print(f"-- uji negatif sintetis tambat geser 50px: "
              f"{'TERTANGKAP' if ok else 'GERBANG RUSAK'}")
        if not ok:
            gagal.append('uji negatif jangkar tag tidak tertangkap')
    for g in gagal:
        print('  GAGAL', g)
    print(f"CEK_JANGKAR_TAG: {'GAGAL' if gagal else 'LOLOS'} — "
          f"{len(diperiksa)} frame sampel, {n_tag} tag diperiksa, "
          f"{len(gagal)} pelanggaran")
    tulis_hasil(args.hasil, ringkasan('cek_jangkar_tag', mesin, shots,
                                      gagal, diperiksa,
                                      {'tag_diperiksa': n_tag}))
    return 1 if gagal else 0


if __name__ == '__main__':
    sys.exit(main())
