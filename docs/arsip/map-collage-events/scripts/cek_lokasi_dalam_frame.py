#!/usr/bin/env python3
"""cek_lokasi_dalam_frame.py — gerbang baru (review Opus v1 segmen-02, 2026-12-11;
diimplementasikan Fase A 2026-12-11 atas perintah Skipper 12:50 "ikut saran Opus").

Perintah:
    python3 cek_lokasi_dalam_frame.py --builder <modul_builder> --per-shot --rentang SH001-SH026

Per shot, lokasi event aktif (marker shot itu) harus ada di dalam frame:
  (1) KOORDINAT: lokasi marker (`mt.marker[].lokasi`, `event.dua_beat.marker_fase_2.lokasi`)
      HARUS ada di `MARKER_LATLON` builder (atau `plan.lokasi_latlon`). Lokasi yang
      hilang = GAGAL (bukan peringatan) — ini padanan gerbang dari
      `TERTUNDA-RINTANGAN: tag lokasi … tanpa koordinat marker` di log render
      (skill §7: TERTUNDA-RINTANGAN pada marker aktif = GAGAL). Kasus nyata:
      segmen 2 v1 — Zara, Châlus, London, Le Goulet, Paris, Mirebeau hilang,
      kamera jatuh diam-diam ke (0,0), ~62% durasi menayangkan Afrika; builder
      kini menggagalkan render lebih dulu lewat `cek_marker_latlon()`, gerbang
      ini jaring kedua di tingkat plan (tanpa render penuh).
  (2) DALAM FRAME: titik layar marker harus berada di dalam area peta
      (0 <= x < MAP_W, 0 <= y < MAP_H) pada SETIDAKNYA SATU frame sampel
      shot itu (sampel = `cek_leader.sampel_shot`, dimajukan ke kamera tenang).
      Marker yang tidak pernah masuk frame di sepanjang shot = GAGAL.
      Marker di luar frame pada sampel terakhir paruh shot-nya dicatat
      PERINGATAN (bukan GAGAL — kamera boleh sedang transit keluar di ujung).
      Shot dua fase (§5.1): marker fase 1 dinilai pada paruh pertama shot,
      marker fase 2 pada paruh kedua.
Shot tanpa marker (`mt.marker` kosong) dilewati (bukan pelanggaran).
Keluar 0 LOLOS, 1 GAGAL, 2 tidak bisa jalan.
Tes negatif: --uji-negatif menghapus satu lokasi marker YANG DIPAKAI shot rentang ini dari
MARKER_LATLON builder (proses ini saja), memastikan gerbang menandainya GAGAL, dan mencetak baris
VONIS UJI NEGATIF: TERTANGKAP / GAGAL-MENANGKAP (rev. T6, 2026-12-11).
"""
import argparse
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cek_leader as CL   # noqa: E402  (mesin bersama)

try:
    from collage import MAP_W, MAP_H
except Exception:  # pragma: no cover - collage selalu ada di jalur builder
    MAP_W, MAP_H = 1120, 623


def _marker_shot(shot):
    """[(lokasi, paruh)] lokasi event aktif shot: marker[0] (paruh 1) +
    dua_beat.marker_fase_2 (paruh 2) bila ada."""
    out = []
    mt = shot.get('mt') or {}
    for m in mt.get('marker') or []:
        if m.get('lokasi'):
            out.append((m['lokasi'], 1))
            break
    db = ((shot.get('event') or {}).get('dua_beat') or {}).get('marker_fase_2') or {}
    if db.get('lokasi'):
        out.append((db['lokasi'], 2))
    return out


def _paruh(t, shot, fase2_dari):
    """Paruh shot untuk t: 1 sebelum transit fase 2, 2 sesudahnya (shot satu
    fase = paruh 1 seluruhnya)."""
    if fase2_dari is None:
        return 1
    return 1 if t < fase2_dari else 2


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    CL.argumen_umum(ap)
    ap.add_argument('--uji-negatif', action='store_true',
                    help='hapus satu lokasi marker dari MARKER_LATLON builder (di proses ini saja) '
                         'dan pastikan gerbang menandainya GAGAL')
    args = ap.parse_args()
    mesin, shots = CL.siapkan('CEK_LOKASI_DALAM_FRAME', args)
    B = mesin.B
    if args.uji_negatif:
        tabel = getattr(B, 'MARKER_LATLON', None)
        if not isinstance(tabel, dict) or not tabel:
            print('CEK_LOKASI_DALAM_FRAME: tidak bisa jalan — builder tanpa MARKER_LATLON')
            return 2
        # rev. T6 (2026-12-11): lokasi yang dihapus HARUS lokasi marker yang benar-benar dipakai shot
        # rentang ini (bukan sekadar kunci tabel — tabel S2 memuat lokasi yang tidak ada di S1 sehingga
        # uji negatif lama vakum). Pilih yang paling sering dipakai agar gerbang pasti melihatnya.
        from collections import Counter
        dipakai = Counter(l for sh_ in shots for l, _ in _marker_shot(sh_) if l in tabel)
        if not dipakai:
            print('-- uji negatif: TIDAK SAH — tak ada lokasi marker rentang ini di MARKER_LATLON')
            print('VONIS UJI NEGATIF: GAGAL-MENANGKAP (tidak ada lokasi yang bisa dipakai)')
            return 2
        hapus = sorted(dipakai, key=lambda l: (-dipakai[l], l))[0]
        del tabel[hapus]
        print(f'-- uji negatif: lokasi {hapus!r} (dipakai {dipakai[hapus]} marker di rentang) '
              f'dihapus dari MARKER_LATLON (proses ini saja)')
    CL.kop('CEK_LOKASI_DALAM_FRAME (lokasi event aktif di dalam frame)', mesin, shots,
           ['ambang: lokasi marker ada di MARKER_LATLON; titik layarnya di dalam area peta '
            'pada >= 1 frame sampel shot itu (sampel cek_leader, kamera tenang)'])
    gagal, peringatan, diperiksa, n = [], [], [], 0
    for sh in shots:
        f2 = None
        if callable(getattr(B, '_fase2_dari', None)):
            try:
                f2 = B._fase2_dari(sh)
                f2 = f2[0] if f2 else None
            except Exception:
                f2 = None
        markers = _marker_shot(sh)
        if not markers:
            print(f'{sh["id"]}: tanpa marker — dilewati')
            continue
        sampel = mesin.sampel_shot(sh, CL.frame_tambahan(args))
        if not sampel:
            gagal.append(f'{sh["id"]}: shot tanpa sampel')
            continue
        t_mid = (sh['t_mulai_s'] + sh['t_selesai_s']) / 2
        for lokasi, paruh in markers:
            ll = (getattr(B, 'MARKER_LATLON', {}) or {}).get(lokasi)
            if ll is None:
                gagal.append(f'{sh["id"]}: lokasi marker {lokasi!r} tanpa koordinat di MARKER_LATLON '
                             f'(kamera akan jatuh ke (0,0); TERTUNDA-RINTANGAN = GAGAL)')
                print(f'  {sh["id"]} {lokasi}: GAGAL — tanpa koordinat')
                continue
            # sampel yang relevan untuk paruh marker ini
            relevan = {}
            for fi, why in sampel.items():
                t = fi / mesin.FPS
                p = _paruh(t, sh, f2) if paruh == 2 else (1 if t <= t_mid or f2 is None else _paruh(t, sh, f2))
                if paruh == 1 and t > t_mid and f2 is not None:
                    continue
                if paruh == 2 and t <= (f2 if f2 is not None else t_mid):
                    continue
                relevan[fi] = why
            if not relevan:
                relevan = dict(sampel)
            dalam, posisi = [], {}
            for fi in sorted(relevan):
                _, ctx = mesin.render(fi)
                cam = mesin.kamera_peta(ctx)
                if cam is None:
                    continue
                diperiksa.append(fi)
                x, y = cam.to_screen(*mesin.M.geo(*ll))
                posisi[fi] = (x, y)
                if 0 <= x < MAP_W and 0 <= y < MAP_H:
                    dalam.append(fi)
            n += 1
            if dalam:
                det = (f'{lokasi}: di dalam frame pada {len(dalam)}/{len(relevan)} sampel '
                       f'(pertama f{dalam[0]} t={dalam[0] / mesin.FPS:.2f})')
                print(f'  {sh["id"]} {lokasi}: LOLOS  {det}')
                fi_akhir = max(relevan)
                if fi_akhir not in dalam and posisi.get(fi_akhir) is not None:
                    x, y = posisi[fi_akhir]
                    peringatan.append(f'{sh["id"]} {lokasi}: di luar frame pada sampel terakhir '
                                     f'paruhnya f{fi_akhir} (t={fi_akhir / mesin.FPS:.2f}; '
                                     f'titik ({x:.0f},{y:.0f}))')
            else:
                det = '; '.join(f'f{fi} t={fi / mesin.FPS:.2f} -> ({x:.0f},{y:.0f})'
                                for fi, (x, y) in sorted(posisi.items()))
                gagal.append(f'{sh["id"]}: lokasi marker {lokasi!r} TIDAK PERNAH di dalam frame '
                             f'({det or "tidak ada sampel dengan kamera"})')
                print(f'  {sh["id"]} {lokasi}: GAGAL — tidak pernah di dalam frame ({det})')
            sys.stdout.flush()
    if args.uji_negatif:
        kena = [g for g in gagal if f'lokasi marker {hapus!r} tanpa koordinat' in g]
        if kena:
            print(f'VONIS UJI NEGATIF: TERTANGKAP (lokasi {hapus!r} dihapus -> {len(kena)} pelanggaran; '
                  f'"GAGAL" di atas = tangkapan yang diharapkan, bukan kegagalan data)')
        else:
            print(f'VONIS UJI NEGATIF: GAGAL-MENANGKAP (lokasi {hapus!r} dihapus tetapi tidak ada pelanggaran lokasi itu)')
            gagal.append(f'UJI NEGATIF GAGAL MENANGKAP: lokasi {hapus!r} dihapus tanpa pelanggaran')
    if peringatan:
        print()
        print('-- peringatan (bukan GAGAL) --')
        for w in peringatan:
            print(f'  PERINGATAN {w}')
    print()
    print(f'diperiksa: {len(set(diperiksa))} frame sampel, {n} lokasi marker, {len(shots)} shot '
          f'({shots[0]["id"]}-{shots[-1]["id"]})')
    print(f'CEK_LOKASI_DALAM_FRAME: {"GAGAL" if gagal else "LOLOS"} — {len(gagal)} pelanggaran, '
          f'{len(peringatan)} peringatan; berlaku hanya untuk builder '
          f'{mesin.nama_builder} sha256={mesin.sha_builder[:12]}…, plan sha256={mesin.sha_plan[:12]}…, '
          f'rentang {shots[0]["id"]}-{shots[-1]["id"]}')
    CL.tulis_hasil(args.hasil, CL.ringkasan('cek_lokasi_dalam_frame', mesin, shots, gagal,
                                            sorted(set(diperiksa)),
                                            dict(peringatan=peringatan)))
    return 1 if gagal else 0


if __name__ == '__main__':
    sys.exit(main())
