#!/usr/bin/env python3
"""audit_teks_layar.py — gerbang B3-a, review animatic 3 menit 2026-12-09
(map-timeline §3.5 "Audit teks layar").

Perintah:
    python3 audit_teks_layar.py --plan shot_plan.json --audit produksi-1204/audit-teks-layar.csv --rentang SH001-SH030

Pencocokan klaim ke lembar fakta dikerjakan MANUSIA/AGEN; skrip ini hanya memeriksa
KELENGKAPAN + HASH berkas audit terhadap teks layar plan yang sekarang.

Field teks layar yang wajib diaudit (per rentang):
  event.panel.judul, event.panel.teks, event.panel.kredit (bila tidak kosong), event.ticker,
  event.rel.tanggal, event.rel.teks  — kunci = (shot PERTAMA event di plan, field);
  mt.marker[i].lokasi (teks tag lokasi)  — kunci = (shot, field);
  tag_tanpa_vo[] yang host_shot-nya di rentang: tag_peta.teks, rel.tanggal, rel.teks
  — kunci = (host_shot, 'tag_tanpa_vo.<id>.<field>').
Format CSV (UTF-8, baris pertama header; satu baris per KLAIM — satu field boleh punya
banyak baris):
  shot,field,klaim,id_lembar_fakta,status,sha256_teks[,catatan]
    shot            : SHnnn (kunci di atas)
    field           : mis. event.panel.teks, mt.marker[0].lokasi, tag_tanpa_vo.tg_01.tag_peta.teks
    klaim           : potongan klaim (tanggal/angka/nama/tempat/hubungan waktu-sebab)
    id_lembar_fakta : ID entri lembar fakta/direktori tempat klaim dicocokkan (wajib untuk LOLOS)
    status          : LOLOS | GAGAL
    sha256_teks     : sha256 (hex) teks field itu saat diaudit (UTF-8, tanpa normalisasi)
Ambang (GAGAL bila salah satu dilanggar): 0 baris GAGAL, 0 field tanpa baris audit, 0 hash basi
(teks yang berubah sesudah diaudit membatalkan auditnya), 0 baris LOLOS tanpa id_lembar_fakta.
Berkas audit belum ada = "BELUM DIAUDIT" (GAGAL, keluar 1), bukan crash.
Keluar 0 LOLOS, 1 GAGAL, 2 tidak bisa jalan (plan/rentang tidak terbaca).
--uji-negatif: audit sintetis lengkap (kontrol positif) harus LOLOS; lalu satu teks diubah
(hash basi) dan satu baris GAGAL harus tertangkap.
"""
import argparse
import csv
import hashlib
import json
import os
import re
import sys
import time

KOLOM = ['shot', 'field', 'klaim', 'id_lembar_fakta', 'status', 'sha256_teks']


def h(teks):
    return hashlib.sha256(teks.encode('utf-8')).hexdigest()


def field_wajib(plan, ids):
    """{(shot, field): teks} teks layar wajib diaudit di rentang."""
    out = {}
    first = {}
    for sh in plan['shots']:
        e = sh.get('event')
        if e and e['id'] not in first:
            first[e['id']] = sh['id']
    for sh in plan['shots']:
        if sh['id'] not in ids:
            continue
        e = sh.get('event') or {}
        if e:
            k = first[e['id']]
            p = e.get('panel') or {}
            for f, v in (('event.panel.judul', p.get('judul')), ('event.panel.teks', p.get('teks')),
                         ('event.panel.kredit', p.get('kredit')), ('event.ticker', e.get('ticker')),
                         ('event.rel.tanggal', (e.get('rel') or {}).get('tanggal')),
                         ('event.rel.teks', (e.get('rel') or {}).get('teks'))):
                if isinstance(v, str) and v.strip():
                    out[(k, f)] = v
        for i, mk in enumerate((sh.get('mt') or {}).get('marker') or []):
            if mk.get('lokasi'):
                out[(sh['id'], f'mt.marker[{i}].lokasi')] = mk['lokasi']
    for t in plan.get('tag_tanpa_vo') or []:
        if t.get('host_shot') in ids:
            for f, v in (('tag_peta.teks', (t.get('tag_peta') or {}).get('teks')),
                         ('rel.tanggal', (t.get('rel') or {}).get('tanggal')),
                         ('rel.teks', (t.get('rel') or {}).get('teks'))):
                if isinstance(v, str) and v.strip():
                    out[(t['host_shot'], f'tag_tanpa_vo.{t["id"]}.{f}')] = v
    return out


def baca_audit(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        r = csv.DictReader(f)
        hdr = [x.strip().lower() for x in (r.fieldnames or [])]
        rows = [{k.strip().lower(): (v or '').strip() for k, v in row.items() if k} for row in r]
    return hdr, rows


def nilai(wajib, rows, teks_fakta=None):
    gagal, catat = [], []
    tercakup = {}
    for i, r in enumerate(rows, 2):
        st = r.get('status', '').upper()
        key = (r.get('shot', '').upper(), r.get('field', ''))
        if st not in ('LOLOS', 'GAGAL'):
            gagal.append(f'baris {i} {key}: status "{r.get("status")}" bukan LOLOS/GAGAL')
            continue
        if st == 'GAGAL':
            gagal.append(f'baris {i} {key[0]} {key[1]}: klaim "{r.get("klaim")}" GAGAL ({r.get("catatan", "")})')
        if st == 'LOLOS' and not r.get('id_lembar_fakta'):
            gagal.append(f'baris {i} {key[0]} {key[1]}: LOLOS tanpa id_lembar_fakta')
        if teks_fakta is not None and r.get('id_lembar_fakta') and r['id_lembar_fakta'] not in teks_fakta:
            catat.append(f'baris {i}: id_lembar_fakta "{r["id_lembar_fakta"]}" tidak ditemukan harfiah di lembar fakta/direktori')
        if key not in wajib:
            catat.append(f'baris {i}: {key} bukan field teks layar wajib di rentang ini (diabaikan)')
            continue
        tercakup.setdefault(key, []).append((i, r.get('sha256_teks', '').lower()))
    tanpa = [k for k in wajib if k not in tercakup]
    basi = []
    for k, lst in tercakup.items():
        cur = h(wajib[k])
        for i, hs in lst:
            if hs != cur:
                basi.append(f'baris {i} {k[0]} {k[1]}: sha256 {hs[:12] or "(kosong)"}… != teks sekarang {cur[:12]}… '
                            f'("{wajib[k][:60]}")')
    for k in tanpa:
        gagal.append(f'tanpa baris audit: {k[0]} {k[1]} = "{wajib[k][:70]}"')
    gagal += [f'hash basi: {b}' for b in basi]
    return gagal, catat, len(tanpa), len(basi)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--plan', required=True)
    ap.add_argument('--audit', required=True, help='CSV audit (mis. produksi-1204/audit-teks-layar.csv)')
    ap.add_argument('--rentang', required=True, help='mis. SH001-SH030')
    ap.add_argument('--lembar-fakta', default=None, help='opsional: lembar-fakta.md (+ direktori) untuk cek harfiah id entri (catatan saja)')
    ap.add_argument('--hasil', default=None, help='tulis ringkasan JSON ke berkas ini')
    ap.add_argument('--uji-negatif', action='store_true')
    a = ap.parse_args()
    print('=== AUDIT_TEKS_LAYAR (B3-a) ===')
    try:
        plan = json.load(open(a.plan, encoding='utf-8'))
    except (OSError, ValueError) as e:
        print(f'AUDIT_TEKS_LAYAR: TIDAK BISA JALAN — plan tidak terbaca: {e}')
        return 2
    sha_plan = hashlib.sha256(open(a.plan, 'rb').read()).hexdigest()
    x, _, y = a.rentang.upper().partition('-')
    y = y or x
    semua = [s['id'] for s in plan['shots']]
    if x not in semua or y not in semua:
        print(f'AUDIT_TEKS_LAYAR: TIDAK BISA JALAN — rentang {a.rentang} tidak ada di plan')
        return 2
    ids = set(semua[semua.index(x):semua.index(y) + 1])
    wajib = field_wajib(plan, ids)
    print(f'shot_plan      : {os.path.abspath(a.plan)} shot_plan_sha256={sha_plan}')
    print(f'rentang        : {x}-{y} ({len(ids)} shot); builder: - (gerbang data, tanpa builder)')
    print(f'field wajib    : {len(wajib)} (shot, field) teks layar')
    teks_fakta = None
    if a.lembar_fakta:
        teks_fakta = open(a.lembar_fakta, encoding='utf-8').read()
        d = os.path.join(os.path.dirname(a.lembar_fakta), 'direktori-event.md')
        if os.path.exists(d):
            teks_fakta += open(d, encoding='utf-8').read()

    def tulis(status, gagal, ekstra=None):
        if not a.hasil:
            return
        dd = dict(gerbang='audit_teks_layar', status=status, shot_plan=os.path.abspath(a.plan), shot_plan_sha256=sha_plan,
                  rentang=[x, y], builder=None, audit=os.path.abspath(a.audit),
                  audit_sha256=hashlib.sha256(open(a.audit, 'rb').read()).hexdigest() if os.path.exists(a.audit) else None,
                  pelanggaran=gagal, waktu=time.strftime('%Y-%m-%d %H:%M:%S'))
        dd.update(ekstra or {})
        os.makedirs(os.path.dirname(os.path.abspath(a.hasil)), exist_ok=True)
        json.dump(dd, open(a.hasil, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('hasil ditulis:', a.hasil)

    neg = None
    if a.uji_negatif:
        print('-- uji negatif --')
        pos = [dict(shot=k[0], field=k[1], klaim=v[:30], id_lembar_fakta='UJI', status='LOLOS', sha256_teks=h(v))
               for k, v in wajib.items()]
        g0, _, _, _ = nilai(wajib, pos)
        w2 = dict(wajib)
        k0 = next(iter(w2))
        w2[k0] = w2[k0] + ' (diubah)'
        neg_rows = [dict(r) for r in pos]
        neg_rows[-1]['status'] = 'GAGAL'
        g1, _, _, nb = nilai(w2, neg_rows)
        neg = (not g0) and nb == 1 and any('GAGAL' in g for g in g1)
        print(f'  kontrol positif (audit lengkap, hash benar) -> {"LOLOS (benar)" if not g0 else "GAGAL (SALAH): " + g0[0]}')
        print(f'  teks diubah sesudah audit + 1 baris GAGAL -> {"tertangkap" if neg else "TIDAK tertangkap"}')
    if not os.path.exists(a.audit):
        print(f'audit          : {a.audit} — TIDAK ADA')
        print(f'AUDIT_TEKS_LAYAR: GAGAL — BELUM DIAUDIT: berkas audit belum ada; {len(wajib)} field teks layar '
              f'{x}-{y} tanpa baris audit. Isi CSV dengan kolom {",".join(KOLOM)}[,catatan].')
        tulis('GAGAL', [f'BELUM DIAUDIT: {a.audit} tidak ada'], dict(uji_negatif=neg))
        return 1
    hdr, rows = baca_audit(a.audit)
    kurang = [k for k in KOLOM if k not in hdr]
    print(f'audit          : {os.path.abspath(a.audit)} ({len(rows)} baris)')
    if kurang:
        print(f'AUDIT_TEKS_LAYAR: GAGAL — header CSV kurang kolom {kurang} (wajib: {",".join(KOLOM)})')
        tulis('GAGAL', [f'header kurang {kurang}'])
        return 1
    gagal, catat, n_tanpa, n_basi = nilai(wajib, rows, teks_fakta)
    for c in catat:
        print('catatan        :', c)
    for g in gagal:
        print('  GAGAL', g)
    n_g = sum(1 for g in gagal if g.startswith('baris') and 'GAGAL (' in g)
    print(f'ringkas        : baris GAGAL={n_g}, field tanpa audit={n_tanpa}, hash basi={n_basi}')
    if neg is False:
        gagal.append('uji negatif tidak tertangkap — gerbang rusak')
    print(f'AUDIT_TEKS_LAYAR: {"GAGAL" if gagal else "LOLOS"} — {len(gagal)} pelanggaran; berlaku hanya untuk plan '
          f'sha256={sha_plan[:12]}…, rentang {x}-{y}')
    tulis('GAGAL' if gagal else 'LOLOS', gagal, dict(uji_negatif=neg))
    return 1 if gagal else 0


if __name__ == '__main__':
    sys.exit(main())
