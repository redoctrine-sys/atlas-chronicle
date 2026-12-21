#!/usr/bin/env python3
"""cek_tertunda_rintangan.py — gerbang baru (pelengkap c), perintah Skipper 2026-12-11 13:05 WIB poin 1(c):
"TERTUNDA-RINTANGAN pada marker aktif = GAGAL (bukan peringatan)". Skill §7; review Opus v1 segmen-02 T1.

Dua mode:
  --log FILE [FILE ...]   : baca log render; tiap baris `TERTUNDA-RINTANGAN` = pelanggaran (dikelompokkan
                            per lokasi/tag). Log tak ada = GAGAL (tak bisa membuktikan).
  --builder NAMA --per-shot --rentang A-B [--plan P]  : jalankan inisialisasi builder + resolusi tag lokasi
                            (`_label_vis()` memanggil `_resolve_loctag` untuk semua panel) dengan stdout
                            ditangkap — TANPA render video — dan hitung baris TERTUNDA-RINTANGAN.
Catatan: `cek_lokasi_dalam_frame` hanya menegakkan koordinat marker; tag lokasi yang tak punya posisi lolos
(semua kandidat gagal) hanya muncul sebagai TERTUNDA-RINTANGAN di stdout builder — gerbang ini menutup celah itu.
Keluar 0 LOLOS (0 baris), 1 GAGAL, 2 tidak bisa jalan.
"""
import argparse
import contextlib
import io
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cek_leader as CL   # noqa: E402

POLA = re.compile(r'TERTUNDA-RINTANGAN[^\n]*')


def kelompok(baris):
    out = {}
    for b in baris:
        m = re.search(r"tag lokasi \('([^']*)'", b)
        out.setdefault(m.group(1) if m else b.strip()[:80], []).append(b.strip())
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    CL.argumen_umum(ap)
    ap.add_argument('--log', nargs='+', default=None)
    args = ap.parse_args()
    baris, sumber = [], ''
    if args.log:
        for f in args.log:
            if not os.path.exists(f):
                print(f'CEK_TERTUNDA_RINTANGAN: GAGAL — log {f} tidak ada (tak bisa membuktikan 0 baris)')
                return 1
            baris += POLA.findall(open(f, encoding='utf-8', errors='replace').read())
        sumber = 'log ' + ', '.join(args.log)
    else:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            mesin, shots = CL.siapkan('CEK_TERTUNDA_RINTANGAN', args)
            mesin.B._label_vis()
        baris = POLA.findall(buf.getvalue())
        sumber = f'builder {mesin.nama_builder} sha256={mesin.sha_builder[:12]}…, plan sha256={mesin.sha_plan[:12]}…, rentang {shots[0]["id"]}-{shots[-1]["id"]}'
    g = kelompok(baris)
    print(f'=== CEK_TERTUNDA_RINTANGAN ({sumber}) ===')
    for k, v in g.items():
        print(f'  PELANGGARAN {k}: {len(v)} baris — {v[0][:200]}')
    print(f'CEK_TERTUNDA_RINTANGAN: {"GAGAL" if baris else "LOLOS"} — {len(baris)} baris TERTUNDA-RINTANGAN, {len(g)} lokasi')
    return 1 if baris else 0


if __name__ == '__main__':
    sys.exit(main())
