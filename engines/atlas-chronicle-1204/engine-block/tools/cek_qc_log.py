#!/usr/bin/env python3
"""cek_qc_log.py - gate qc_* ledger still + log-usage (2026-12-21).

qc ledger: JSON list entri still, tiap entri wajib qc_glif, qc_wajah_bernama,
qc_anakronisme (cek masa) = "LOLOS"|"GAGAL". GAGAL = ERROR selalu; field
hilang = ERROR dengan --final (warn tanpa --final).
log-usage: file markdown proyek; --final ERROR bila file hilang/kosong/tidak
ada baris entri bertanggal. Log yang hanya mencatat keberhasilan bukan log:
tanpa --final cukup peringatan bila tidak ada catatan gagal/ulang.
qc-pixel: log JSON gate piksel per blok (qc-pixel-blokNN.json, prolog =
qc-pixel-prolog.json; mapstyle.pixel_qc.nama_log_qc); temuan tingkat error per frame = ERROR,
tingkat warn = warn; log hilang/rusak/tanpa frame = ERROR dengan
--final (warn tanpa --final). Frame yang cakupannya piksel-saja
(tanpa label_rects/sungai) = warn: overlap label dan sungai putus
belum diperiksa, PASS-nya tidak penuh.

Pakai:
  python tools/cek_qc_log.py --qc-ledger ledger.json --log-usage log-usage.md
         [--qc-pixel <file log> | --blok 4,prolog [--qc-dir D]] [--final]
--qc-pixel eksplisit menang atas --blok. --blok menurunkan nama log per
blok di --qc-dir (default folder kerja). Tanpa keduanya log piksel tidak
diperiksa (perilaku lama).
Exit 2 bila ada ERROR.
"""
import argparse, json, os, re, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from mapstyle.pixel_qc import baca_log_qc, nama_log_qc

QC_FIELDS = ('qc_glif', 'qc_wajah_bernama', 'qc_anakronisme')


def cek_qc(path, final):
    errs, warns = [], []
    if not path:
        return errs, warns
    if not os.path.exists(path):
        (errs if final else warns).append('qc ledger tidak ada: %s' % path)
        return errs, warns
    data = json.load(open(path, encoding='utf-8'))
    rows = data if isinstance(data, list) else data.get('entries', [])
    if not rows:
        (errs if final else warns).append('qc ledger kosong: %s' % path)
    for i, r in enumerate(rows):
        nama = r.get('still') or r.get('file') or r.get('kode') or '#%d' % i
        for f in QC_FIELDS:
            v = r.get(f)
            if v == 'GAGAL':
                errs.append('%s: %s GAGAL%s' % (nama, f, ' (%s)' % r[f + '_catatan'] if r.get(f + '_catatan') else ''))
            elif v != 'LOLOS':
                (errs if final else warns).append('%s: %s belum LOLOS (dapat %r)' % (nama, f, v))
    return errs, warns


def cek_log(path, final):
    errs, warns = [], []
    if not path:
        return errs, warns
    if not os.path.exists(path) or os.path.getsize(path) == 0:
        (errs if final else warns).append('log-usage hilang/kosong: %s' % path)
        return errs, warns
    teks = open(path, encoding='utf-8').read()
    entri = [ln for ln in teks.splitlines() if re.search(r'\d{4}-\d{2}-\d{2}', ln)]
    if not entri:
        (errs if final else warns).append('log-usage tanpa baris entri bertanggal: %s' % path)
    if not re.search(r'gagal|fail|ulang|retry|error', teks, re.I):
        warns.append('log-usage tanpa catatan kegagalan/pengulangan (log hanya keberhasilan bukan log)')
    return errs, warns


def cek_qc_pixel(path, final):
    errs, warns = [], []
    if not path:
        return errs, warns
    frames, masalah = baca_log_qc(path)
    for m in masalah:
        (errs if final else warns).append(m)
    if not frames and not masalah:
        (errs if final else warns).append('log QC piksel tanpa frame: %s' % path)
    for fr in frames:
        nama = fr.get('frame') or '?'
        for t in fr.get('temuan') or []:
            msg = '%s: %s %s' % (nama, t.get('kode'), t.get('pesan'))
            (warns if t.get('tingkat') == 'warn' else errs).append(msg)
        cak = fr.get('cakupan') or {}
        if not cak.get('label_rects') and not cak.get('sungai'):
            warns.append('%s: cakupan piksel saja (tanpa label_rects/sungai '
                         'renderer); overlap label + sungai putus belum '
                         'diperiksa' % nama)
        if cak.get('ketat') is not True:
            (errs if final else warns).append(
                '%s: log gate piksel ditulis mode longgar/tanpa penanda '
                'ketat; elemen wajib yang tidak dinyatakan belum '
                'terbukti (lulus palsu ditolak --final)' % nama)
    return errs, warns


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--qc-ledger', default='')
    ap.add_argument('--log-usage', default='')
    ap.add_argument('--qc-pixel', default='',
                    help='log JSON gate piksel; menang atas --blok')
    ap.add_argument('--blok', default='',
                    help='nomor blok dipisah koma (0/prolog = prolog): '
                         'periksa qc-pixel-blokNN.json / '
                         'qc-pixel-prolog.json di --qc-dir')
    ap.add_argument('--qc-dir', default='.')
    ap.add_argument('--final', action='store_true')
    a = ap.parse_args()
    errs, warns = [], []
    logs = [a.qc_pixel]
    if not a.qc_pixel and a.blok.strip():
        try:
            logs = [os.path.join(a.qc_dir, nama_log_qc(b.strip()))
                    for b in a.blok.split(',') if b.strip()]
        except ValueError as e:
            ap.error('--blok tidak sah: %s' % e)
    for fn, p in [(cek_qc, a.qc_ledger), (cek_log, a.log_usage)] + [
            (cek_qc_pixel, q) for q in logs]:
        e, w = fn(p, a.final)
        errs += e; warns += w
    for w in warns:
        print('WARN', w)
    for e in errs:
        print('ERROR', e)
    print('cek_qc_log: %d ERROR, %d warn%s' % (len(errs), len(warns), ' (--final)' if a.final else ''))
    sys.exit(2 if errs else 0)


if __name__ == '__main__':
    main()
