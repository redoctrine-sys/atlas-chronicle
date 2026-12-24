#!/usr/bin/env python3
"""Tes mapstyle/beat.py + data prolog ep2 (tanpa kata VO).

  python3 tools/test_beat.py
"""
import contextlib
import copy
import io
import os
import sys
import unittest

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'mapstyle'))
import beat  # noqa: E402

EP2 = os.path.join(HERE, '..', '..', '..', 'atlas-chronicle-1258')
F_DATA = os.path.join(EP2, 'data-shot', 'prolog.json')
F_API = os.path.join(EP2, 'data', 'api-prolog.json')
F_JANJI = os.path.join(EP2, 'data', 'buku-janji.json')


class Dasar(unittest.TestCase):
    def setUp(self):
        self.d = beat.muat(F_DATA)
        self.api = beat.muat(F_API)
        self.t = {t['id']: t for _, t in beat.semua_beat(self.d)}

    def err(self):
        return ' | '.join(beat.validasi(self.d, self.api))


class DataProlog(Dasar):
    def test_sah_13_baris_22_beat(self):
        self.assertEqual(beat.validasi(self.d, self.api), [])
        self.assertEqual(len(self.d['baris']), 13)
        self.assertEqual(len(self.t), 22)

    def test_11_api_status_dari_urutan(self):
        urut = beat.urutan_api(self.d)
        self.assertEqual(len(urut), 11)
        s = beat.status_api(self.d)
        self.assertEqual(set(s['P01a'].values()), {'redup'})
        self.assertEqual(s['P02']['stepa-barat'], 'nyala')
        self.assertEqual(s['P02']['baghdad'], 'mati')
        self.assertEqual(s['P06b']['tunis'], 'redup')
        self.assertEqual(s['P06b']['castile'], 'nyala')
        self.assertEqual(set(s['P12'].values()), {'nyala'})

    def test_keputusan_prolog(self):
        t = self.t
        q1 = self.d['pertanyaan'][0]
        self.assertEqual((q1['dibuka_di'], q1['dijawab_di']), ('P01a', 'P12'))
        self.assertTrue(all(x['transisi_masuk']['alasan'] for x in t.values()))
        self.assertEqual(t['P11']['transisi_masuk']['jenis'], 'cut-ke-gerak')
        self.assertEqual(t['P11']['gerak']['mulai'], 'frame-cut')
        self.assertIn('Sicily', self.d['penataan']['ditunda'])
        self.assertEqual(t['P06a']['kolom'], ['terisi', 'kosong'])
        self.assertEqual(t['P06b']['kolom'], ['redup', 'terisi'])
        self.assertEqual([i for i, x in t.items() if x.get('pukulan')], ['P12'])

    def test_aset_tidak_diatestasi(self):
        aset = {i: x['aset'] for i, x in self.t.items() if 'aset' in x}
        self.assertNotIn('terkunci', [a['status'] for a in aset.values()])
        self.assertIn('selat', aset['P07b']['berkas'])
        for bid in ('P01b', 'P03b', 'P04b', 'P05b', 'P07b', 'P09b', 'P10b', 'P06a', 'P06b'):
            self.assertEqual(aset[bid]['status'], 'kandidat')

    def test_still_didahului_zoom_lokasi(self):
        urut = [t for _, t in beat.semua_beat(self.d)]
        for lalu, t in zip(urut, urut[1:]):
            if t['visual']['jenis'] == 'still' and t['id'] != 'P01b':
                self.assertEqual(lalu['isi_bergantian'], 'zoom-in', t['id'])
                self.assertEqual(lalu['api_nyala'], [t['penanda_tempat']])

    def test_buku_janji_hanya_sale(self):
        j = beat.muat(F_JANJI)['janji']
        self.assertEqual([(x['id'], x['tanam'], x['bayar']) for x in j],
                         [('sale', 'B7-17', 'B18-11')])


class Negatif(Dasar):
    def test_celah_di_tengah(self):
        self.t['P01b']['kata'][0] += 1
        self.assertIn('celah kata', self.err())

    def test_celah_di_ujung(self):
        self.t['P13']['kata'][1] -= 1
        self.assertIn('celah kata', self.err())

    def test_tumpang_tindih(self):
        self.t['P01b']['kata'][0] -= 1
        self.assertIn('tumpang tindih', self.err())

    def test_rentang_terbalik(self):
        self.t['P04a']['kata'] = [5, 2]
        self.assertIn('rentang kata tidak valid', self.err())

    def test_hash_salah(self):
        teks = {'P01': 'kata buatan'}
        d = {'baris': [{'kode': 'P01', 'vo_ref': 'P01', 'n_kata': 2,
                        'vo_sha': beat.sha_teks('kata lain')}]}
        self.assertIn('vo_sha tidak cocok', ' '.join(
            beat.verifikasi_vo(d, teks)))

    def test_api_ke_12_di_daftar(self):
        self.api['api'].append(dict(self.api['api'][-1], id='ke-12',
                                    urutan=12))
        self.assertIn('api harus tepat 11', self.err())

    def test_api_ke_12_di_beat(self):
        self.t['P11']['api_nyala'] = ['sicily']
        self.assertIn('api terkumpul di beat harus 11, ada 12', self.err())

    def test_alasan_transisi_kosong(self):
        self.t['P04a']['transisi_masuk']['alasan'] = ' '
        self.assertIn('alasan transisi kosong', self.err())

    def test_kunci_berkata_vo(self):
        self.t['P04a']['vo_teks'] = 'x'
        self.assertIn('berkata VO', self.err())


class Laporan(Dasar):
    def test_rentang_perkiraan_menyambung(self):
        r = beat.rentang(self.d)
        self.assertTrue(all(x['perkiraan'] for x in r))
        self.assertEqual(r[0]['mulai_dtk'], 0)
        for a, b in zip(r, r[1:]):
            self.assertEqual(a['selesai_dtk'], b['mulai_dtk'])

    def test_rentetan_dan_kemunculan(self):
        lap = beat.laporan(self.d)
        v = lap['kemunculan']['visual']
        self.assertEqual({k: v[k]['beat'] for k in v},
                         {'world': 13, 'still': 7, 'data-sheet': 2})
        self.assertEqual(sum(len(x['beat']) for x in lap['rentetan']), 22)
        self.assertIn('bukan kuota', beat.teks_laporan(lap))

    def test_bukan_kuota(self):
        lambat = copy.deepcopy(self.d)
        lambat['kata_per_detik'] = 0.01
        for _, t in beat.semua_beat(lambat):
            t['visual']['jenis'] = 'world'
        self.assertEqual(beat.validasi(lambat, self.api), [])
        self.assertEqual(len(beat.laporan(lambat)['rentetan']), 1)

    def test_laju_tidak_valid(self):
        with self.assertRaises(ValueError):
            beat.rentang(self.d, 0)

    def test_cli(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(beat.main([F_DATA, '--api', F_API]), 0)


if __name__ == '__main__':
    unittest.main()
