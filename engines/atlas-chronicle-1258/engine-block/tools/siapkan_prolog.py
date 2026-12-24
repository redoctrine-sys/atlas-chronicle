#!/usr/bin/env python3
"""Susun masukan prolog BERKATA VO di luar repo (~/.cache), dan
verifikasi vo_ref/vo_sha/n_kata/rentang kata di data-shot/prolog.json.

Sumber kata hanya dibaca: naskah terkunci + script produksi di
~/workspace/your_files/. Kata VO tidak pernah ditulis ke repo dan tidak
dicetak ke layar.

  python3 siapkan_prolog.py            # verifikasi + tulis ke ~/.cache
  python3 siapkan_prolog.py --cek      # verifikasi saja, tanpa menulis
"""
import argparse
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.dirname(os.path.dirname(HERE))
REPO = os.path.dirname(os.path.dirname(EP))
sys.path.insert(0, os.path.join(
    REPO, 'engines', 'atlas-chronicle-1204', 'engine-block', 'mapstyle'))
import beat  # noqa: E402

NASKAH = '~/workspace/your_files/naskah-draft-revisi-1258-baghdad-20261221.md'
SCRIPT = ('~/workspace/your_files/'
          'script-baghdad-rel-fullscreen-opus-20261223.md')
KELUARAN = '~/.cache/atlas-1258-prolog'
NAMA_BERKAS = 'prolog-vo.json'


def baca_naskah(path):
    with open(path, encoding='utf-8') as f:
        bagian = re.split(r'^## PROLOG\s*$', f.read(), flags=re.M)
    if len(bagian) != 2:
        raise ValueError('seksi PROLOG tidak ditemukan tepat satu kali')
    isi = re.split(r'^## ', bagian[1], flags=re.M)[0]
    return dict(re.findall(
        r'^- \*\*(P\d\d)\*\* \[TAHUN:[^\]]*\] — (.+?)\s*$', isi, re.M))


def baca_script(path):
    """Baris prolog di tabel script terstruktur: | SHnnn | Pnn | th | teks |"""
    with open(path, encoding='utf-8') as f:
        return {k: t.strip() for k, t in re.findall(
            r'^\| SH\d{3} \| (P\d\d) \|[^|]*\|([^|]*)\|', f.read(), re.M)}


def susun(data, teks, teks_script):
    """Kembalikan masukan berkata VO; ValueError bila tidak cocok."""
    err = beat.validasi(data) + beat.verifikasi_vo(data, teks)
    if teks != teks_script:
        beda = sorted(k for k in set(teks) | set(teks_script)
                      if teks.get(k) != teks_script.get(k))
        err.append('naskah dan script berbeda: %s' % ', '.join(beda))
    if err:
        raise ValueError('; '.join(err))
    waktu = {r['id']: r for r in beat.rentang(data)}
    beats = []
    for b, t in beat.semua_beat(data):
        kata = teks[b['vo_ref']].split()
        a, z = t['kata']
        r = waktu[t['id']]
        beats.append({
            'id': t['id'], 'vo_ref': b['vo_ref'], 'kata': [a, z],
            'vo_teks': ' '.join(kata[a:z + 1]),
            'mulai_dtk': r['mulai_dtk'], 'selesai_dtk': r['selesai_dtk'],
            'perkiraan': True, 'visual': t['visual']['jenis']})
    return {'catatan': 'BERKATA VO: jangan disalin ke repo. Detik PERKIRAAN.',
            'beats': beats}


def cek_label_api(data, api, teks):
    """WARN aturan uji prolog: label api = nama yang disebut VO di barisnya.
    Pengecualian wajib beralasan (label_alasan)."""
    baris = {t['id']: b['vo_ref'] for b, t in beat.semua_beat(data)}
    out = []
    for a in api.get('api', []):
        vo = teks[baris[a['beat_pertama']]].lower()
        if a['label_layar'].lower() not in vo and not a.get('label_alasan'):
            out.append('WARN label api %s (%s) bukan nama yang disebut VO %s'
                       % (a['id'], a['label_layar'], a['beat_pertama']))
    return out


def folder_sah(path):
    """Keluaran wajib di dalam ~/.cache dan di luar pohon repo mana pun."""
    nyata = os.path.realpath(os.path.expanduser(path))
    cache = os.path.realpath(os.path.expanduser('~/.cache'))
    if os.path.commonpath([nyata, cache]) != cache:
        raise ValueError('keluaran harus di dalam ~/.cache')
    cek = nyata
    while cek != os.path.dirname(cek):
        if os.path.exists(os.path.join(cek, '.git')) or cek == REPO:
            raise ValueError('keluaran tidak boleh di dalam repo')
        cek = os.path.dirname(cek)
    return nyata


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('--naskah', default=NASKAH)
    p.add_argument('--script', default=SCRIPT)
    p.add_argument('--data', default=os.path.join(EP, 'data-shot',
                                                  'prolog.json'))
    p.add_argument('--keluaran', default=KELUARAN)
    p.add_argument('--cek', action='store_true',
                   help='verifikasi saja, tidak menulis')
    a = p.parse_args(argv)
    try:
        data = beat.muat(a.data)
        teks = baca_naskah(os.path.expanduser(a.naskah))
        hasil = susun(data, teks,
                      baca_script(os.path.expanduser(a.script)))
        print('COCOK: %d baris, %d beat, %d kata; vo_sha sesuai sumber'
              % (len(data['baris']), len(hasil['beats']),
                 data['total_n_kata']))
        p_api = os.path.join(EP, 'data', 'api-prolog.json')
        for w in cek_label_api(data, beat.muat(p_api), teks):
            print(w)
        if not a.cek:
            folder = folder_sah(a.keluaran)
            os.makedirs(folder, mode=0o700, exist_ok=True)
            tujuan = os.path.join(folder, NAMA_BERKAS)
            if os.path.islink(tujuan):
                raise ValueError('berkas keluaran berupa symlink')
            with open(tujuan, 'w', encoding='utf-8') as f:
                json.dump(hasil, f, ensure_ascii=False, indent=1)
            print('ditulis: %s' % tujuan)
    except (OSError, ValueError) as e:
        print('GAGAL: %s' % e, file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
