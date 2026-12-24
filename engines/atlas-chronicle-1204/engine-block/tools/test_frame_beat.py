#!/usr/bin/env python3
"""Tes lane L8: frame_beat + sheet_beat + tiga titik sunting block_engine.

  python3 tools/test_frame_beat.py

Tanpa render produksi, tanpa kata VO: provider mock + frame sintetis.
"""
import copy
import hashlib
import json
import os
import sys
import unittest

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
EB = os.path.dirname(HERE)
sys.path.insert(0, EB)
import frame_beat as fb  # noqa: E402
import sheet_beat as sb  # noqa: E402
from PIL import Image  # noqa: E402

SIDIK_EDGE_AA = 'eea3a29b9c716d92fc10fb3d12ca1358'  # baseline pra-L8


def beat(jenis, **kw):
    b = {'id': 'PX', 'kata': [0, 9], 'visual': {'jenis': jenis, 'isi': 'x'}}
    b.update(kw)
    return b


def mock(jenis, warna):
    def render(b, konteks):
        konteks.setdefault('dipanggil', []).append(jenis)
        return Image.new('RGB', (1920, 1080), warna)
    return render


class TestPilihVisual(unittest.TestCase):
    def test_jenis(self):
        self.assertEqual(fb.pilih_visual(beat('world')), 'world')
        self.assertEqual(fb.pilih_visual(beat('still')), 'still')
        self.assertEqual(fb.pilih_visual(beat('data-sheet')), 'data_sheet')
        self.assertEqual(fb.pilih_visual(
            beat('still', pohon={'keadaan': '1257'})), 'pohon')

    def test_tak_dikenal_galat(self):
        with self.assertRaises(fb.AsetBeatBelumAda):
            fb.pilih_visual(beat('video'))

    def test_beat_aktif_batas_kata(self):
        beats = [{'id': 'A', 'kata': [0, 13]}, {'id': 'B', 'kata': [14, 20]}]
        self.assertEqual(fb.beat_aktif(beats, 0.0)['id'], 'A')
        self.assertEqual(fb.beat_aktif(beats, 13.9 / 21)['id'], 'A')
        self.assertEqual(fb.beat_aktif(beats, 14.0 / 21)['id'], 'B')
        self.assertEqual(fb.beat_aktif(beats, 1.0)['id'], 'B')


class TestRenderMock(unittest.TestCase):
    def test_empat_jenis_ke_provider_benar(self):
        for jenis in ('world', 'still', 'data-sheet', 'pohon'):
            konteks = {'render_' + jenis.replace('-', '_'):
                       mock(jenis, (10, 20, 30))}
            b = beat(jenis, pohon={'keadaan': '1257'} if jenis == 'pohon'
                     else None)
            if jenis != 'pohon':
                del b['pohon']
            frame = fb.render_beat_diam(b, konteks)
            self.assertEqual(frame.size, (1920, 1080))
            self.assertEqual(konteks['dipanggil'], [jenis])

    def test_still_belum_ada_tidak_dikarang(self):
        with self.assertRaises(fb.AsetBeatBelumAda):
            fb.render_beat_diam(beat('still', aset={'status': 'belum-ada'}),
                                {'assets_root': '/tidak/ada'})

    def test_data_sheet_tanpa_panel_tidak_dikarang(self):
        with self.assertRaises(fb.AsetBeatBelumAda):
            fb.render_beat_diam(beat('data-sheet', wadah={'id': 'W',
                                                          'fase': 'kosong'}))

    def test_alias_pin_inset(self):
        self.assertEqual(fb._tempat('stepa-barat')[0], 'stepa')
        self.assertEqual(fb._tempat('india-selatan')[0], 'india')
        self.assertEqual(fb._tempat('baghdad')[1], 'Baghdad')
        with self.assertRaises(fb.AsetBeatBelumAda):
            fb._tempat('pin-karangan')


class TestSidik(unittest.TestCase):
    def setUp(self):
        self.b = beat('still', aset={'status': 'kandidat',
                                     'berkas': 'SH000.png'})
        self.k = {'assets_root': '/tidak/ada', 'config': {'a': 1}}

    def test_stabil_dan_berubah_bila_beat_berubah(self):
        s1 = fb.sidik_keadaan(self.b, self.k)
        self.assertEqual(s1, fb.sidik_keadaan(copy.deepcopy(self.b),
                                              dict(self.k)))
        b2 = copy.deepcopy(self.b)
        b2['kata'] = [0, 10]
        self.assertNotEqual(s1, fb.sidik_keadaan(b2, self.k))

    def test_berubah_bila_config_atau_aset_berubah(self):
        s1 = fb.sidik_keadaan(self.b, self.k)
        self.assertNotEqual(s1, fb.sidik_keadaan(
            self.b, {'assets_root': '/tidak/ada', 'config': {'a': 2}}))
        self.assertNotEqual(s1, fb.sidik_keadaan(
            self.b, dict(self.k, aset_hash='f' * 64)))


class TestBlockEngine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.path.join(EB, 'block_engine.py'),
                  encoding='utf-8') as f:
            cls.src = f.read()
        cls.baris = cls.src.splitlines()

    def test_tanpa_beats_identik(self):
        self.assertFalse(fb.ada_beats({}))
        self.assertFalse(fb.ada_beats({'kode': 'B4-01'}))
        self.assertTrue(fb.ada_beats({'beats': [{'id': 'P01a'}]}))
        # pengalihan ter-guard dan import frame_beat hanya di dalamnya
        i = next(n for n, l in enumerate(self.baris)
                 if "if s.get('beats'):" in l)
        j = next(n for n, l in enumerate(self.baris)
                 if 'import frame_beat' in l)
        self.assertEqual(j, i + 1)
        self.assertEqual(self.src.count('import frame_beat'), 1)
        # inset still penuh hanya bila dideklarasikan
        self.assertEqual(self.src.count("s.get('inset_anchor')"), 1)
        self.assertIn("if (s.get('fullscreen') or _fsd) and "
                      "s.get('inset_anchor'):", self.src)
        # suntingan sesudah CUR={}: hash cache peta tidak berubah
        cur = next(n for n, l in enumerate(self.baris)
                   if l.startswith('CUR='))
        self.assertGreater(i, cur)

    def test_nama_log_qc_per_blok(self):
        self.assertNotIn('qc-pixel-blok04', self.src)
        self.assertEqual(
            self.src.count("'qc-pixel-blok%02d.json'%BLK"), 2)
        self.assertEqual(fb.nama_log_qc(0), 'qc-pixel-blok00.json')
        self.assertEqual(fb.nama_log_qc(4), 'qc-pixel-blok04.json')

    def test_edge_aa_diff_nol(self):
        baris = [l.strip() for l in self.baris if 'EDGE_AA' in l]
        self.assertEqual(len(baris), 10)
        sidik = hashlib.md5(('\n'.join(baris) + '\n')
                            .encode()).hexdigest()
        self.assertEqual(sidik, SIDIK_EDGE_AA)


class TestSheet(unittest.TestCase):
    def test_label_dan_sheet_sintetis(self):
        pertanyaan = [{'id': 'Q01', 'isi': 'x', 'dibuka_di': 'P01a',
                       'dijawab_di': 'P12'}]
        b = {'id': 'P01a', 'kata': [0, 13],
             'visual': {'jenis': 'world'}, 'api_nyala': [],
             'api_redup_semua': True, 'wadah': {'id': 'P01-titik',
                                                'fase': 'kosong'},
             'transisi_masuk': {'jenis': 'awal', 'alasan': 'pembuka'},
             'inset': {'induk': 'world', 'pin': 'baghdad'},
             'aset': {'status': 'kandidat', 'berkas': 'x/SH001.png'}}
        label = '\n'.join(sb.baris_label(b, pertanyaan))
        for wajib in ('P01a', 'kata 0-13', 'world', 'B1 Q01 buka',
                      'V3', 'X1 awal', 'X3 wadah P01-titik kosong',
                      'inset 272x154 pin baghdad', 'aset kandidat SH001.png'):
            self.assertIn(wajib, label)
        sheet = sb.susun_sheet(
            [{'beat': b, 'frame': Image.new('RGB', (1920, 1080),
                                           (90, 80, 60))},
             {'beat': dict(b, id='P01b', aset={'status': 'belum-ada'}),
              'frame': None}],
            kolom=2, lebar_thumb=320, pertanyaan=pertanyaan)
        self.assertGreater(sheet.width, 640)
        self.assertGreater(sheet.height, 180)  # label di luar gambar

    def test_prolog_nyata_label_semua_beat(self):
        path = os.path.join(EB, '..', '..', 'atlas-chronicle-1258',
                            'data-shot', 'prolog.json')
        with open(path, encoding='utf-8') as f:
            data = json.load(f)
        beats = [t for baris in data['baris'] for t in baris['beats']]
        self.assertEqual(len(beats), 22)
        for t in beats:  # label terbangun, kata hanya nomor
            label = sb.baris_label(t, data['pertanyaan'])
            self.assertIn('kata %d-%d' % tuple(t['kata']), label[0])
            fb.pilih_visual(t)  # semua jenis prolog dikenal frame_beat


if __name__ == '__main__':
    unittest.main(verbosity=2)
