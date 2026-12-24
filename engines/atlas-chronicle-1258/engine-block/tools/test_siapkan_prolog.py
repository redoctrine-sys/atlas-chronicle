#!/usr/bin/env python3
"""Tes siapkan_prolog.py. Kasus sintetis memakai kata buatan; kasus
sumber nyata membaca ~/workspace/your_files (dilewati bila tidak ada).

  python3 test_siapkan_prolog.py
"""
import contextlib
import copy
import io
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import siapkan_prolog as sp  # noqa: E402

TEKS = {'P01': 'satu dua tiga empat', 'P02': 'lima enam tujuh'}
ADA_SUMBER = all(os.path.exists(os.path.expanduser(p))
                 for p in (sp.NASKAH, sp.SCRIPT))


def beat_palsu(bid, a, z):
    return {'id': bid, 'kata': [a, z], 'visual': {'jenis': 'world'},
            'transisi_masuk': {'jenis': 'cut', 'alasan': 'uji'}}


def data_palsu():
    baris = []
    for kode, beats in (('P01', [beat_palsu('a', 0, 1), beat_palsu('b', 2, 3)]),
                        ('P02', [beat_palsu('c', 0, 2)])):
        baris.append({'kode': kode, 'vo_ref': kode, 'n_kata':
                      len(TEKS[kode].split()),
                      'vo_sha': sp.beat.sha_teks(TEKS[kode]), 'beats': beats})
    return {'total_n_kata': 7, 'baris': baris}


class Susun(unittest.TestCase):
    def test_kata_utuh_tanpa_celah(self):
        h = sp.susun(data_palsu(), TEKS, dict(TEKS))
        self.assertEqual(' '.join(b['vo_teks'] for b in h['beats']),
                         ' '.join(TEKS.values()))

    def test_celah_ditolak(self):
        d = data_palsu()
        d['baris'][0]['beats'][1]['kata'] = [3, 3]
        with self.assertRaisesRegex(ValueError, 'celah'):
            sp.susun(d, TEKS, dict(TEKS))

    def test_hash_salah_ditolak(self):
        d = data_palsu()
        d['baris'][1]['vo_sha'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'vo_sha tidak cocok'):
            sp.susun(d, TEKS, dict(TEKS))

    def test_script_beda_ditolak(self):
        with self.assertRaisesRegex(ValueError, 'berbeda'):
            sp.susun(data_palsu(), TEKS, dict(TEKS, P02='lain'))


class Keluaran(unittest.TestCase):
    def test_hanya_di_cache_dan_di_luar_repo(self):
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.dict(os.environ, {'HOME': tmp}):
            self.assertTrue(sp.folder_sah('~/.cache/x'))
            for buruk in ('~/x', sp.REPO, '~/.cache/../x'):
                with self.assertRaises(ValueError):
                    sp.folder_sah(buruk)
            os.makedirs(os.path.join(tmp, '.cache', 'r', '.git'))
            with self.assertRaises(ValueError):
                sp.folder_sah('~/.cache/r/sub')


@unittest.skipUnless(ADA_SUMBER, 'sumber di your_files tidak ada')
class SumberNyata(unittest.TestCase):
    def setUp(self):
        self.naskah = os.path.expanduser(sp.NASKAH)
        self.script = os.path.expanduser(sp.SCRIPT)
        self.data = sp.beat.muat(os.path.join(sp.EP, 'data-shot',
                                              'prolog.json'))
        self.teks = sp.baca_naskah(self.naskah)

    def test_13_baris_22_beat_hash_cocok_tanpa_celah(self):
        h = sp.susun(self.data, self.teks, sp.baca_script(self.script))
        self.assertEqual((len(self.teks), len(h['beats'])), (13, 22))
        # disambung = seluruh kata sumber, urut, tanpa celah/ganda
        self.assertTrue(
            [w for b in h['beats'] for w in b['vo_teks'].split()]
            == [w for k in sorted(self.teks) for w in self.teks[k].split()])
        self.assertEqual(self.data['total_n_kata'],
                         sum(len(t.split()) for t in self.teks.values()))

    def test_hash_salah_pada_data_nyata_ditolak(self):
        d = copy.deepcopy(self.data)
        d['baris'][4]['vo_sha'] = 'f' * 64
        with self.assertRaisesRegex(ValueError, 'vo_sha tidak cocok'):
            sp.susun(d, self.teks, sp.baca_script(self.script))

    def test_cli_menulis_hanya_ke_cache(self):
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.dict(os.environ, {'HOME': tmp}), \
                contextlib.redirect_stdout(io.StringIO()) as out:
            argumen = ['--naskah', self.naskah, '--script', self.script]
            self.assertEqual(sp.main(argumen + ['--cek']), 0)
            self.assertFalse(os.path.exists(os.path.join(tmp, '.cache')))
            self.assertEqual(sp.main(argumen), 0)
            tujuan = os.path.join(tmp, '.cache', 'atlas-1258-prolog',
                                  sp.NAMA_BERKAS)
            with open(tujuan, encoding='utf-8') as f:
                self.assertEqual(len(json.load(f)['beats']), 22)
            self.assertFalse(any(t in out.getvalue()
                                 for t in self.teks.values()))

    def test_buku_janji_kedua_shot_ada(self):
        janji = sp.beat.muat(os.path.join(sp.EP, 'data',
                                          'buku-janji.json'))['janji']
        with open(self.script, encoding='utf-8') as f:
            script = f.read()
        for kode in (janji[0]['tanam'], janji[0]['bayar']):
            self.assertRegex(script, r'(?m)^\| SH\d{3} \| %s \|' % kode)


if __name__ == '__main__':
    unittest.main()
