"""Uji kesetaraan config tipis vs config lama. Jalankan:
python3 -B -m unittest -v test_gabung_config   (dari folder configs-tipis)
"""
import copy
import unittest

import gabung_config as G

LAMA = range(1, 25)
CELAH = ('panel.pan_margin', 'fixes.terrarium')


def beda(a, b, path=''):
    """Selisih rekursif (lama a vs gabungan b); tipe ketat, list urut."""
    if type(a) is not type(b):
        return ['%s: tipe/nilai %r != %r' % (path, a, b)]
    if isinstance(a, dict):
        out = []
        for k in sorted(set(a) | set(b)):
            p = '%s.%s' % (path, k) if path else k
            if k not in b:
                out.append(p + ': HILANG di gabungan')
            elif k not in a:
                out.append(p + ': LEBIH di gabungan')
            else:
                out += beda(a[k], b[k], p)
        return out
    if isinstance(a, list):
        if len(a) != len(b):
            return ['%s: panjang %d != %d' % (path, len(a), len(b))]
        return [d for i, (x, y) in enumerate(zip(a, b)) for d in beda(x, y, '%s[%d]' % (path, i))]
    return [] if a == b else ['%s: %r != %r' % (path, a, b)]


def lama(n):
    return G.baca(G.CONFIG_LAMA / ('blok%02d.json' % n))


def tipis(n):
    return G.baca(G.DI_SINI / ('blok%02d.json' % n))


class Kesetaraan(unittest.TestCase):
    def test_blok01_sampai_24_nol_beda(self):
        for n in LAMA:
            with self.subTest(blok=n):
                d = beda(lama(n), G.gabung_blok(n))
                self.assertEqual(d, [], '\n'.join(d))

    def test_pembanding_menangkap_selisih(self):
        a = {'x': 1, 'y': [1, 2], 'z': None}
        self.assertEqual(len(beda(a, {'x': 1.0, 'y': [2, 1], 'w': 0})), 5)


class BentukBlok(unittest.TestCase):
    def test_daftar_file(self):
        ada = sorted(p.name for p in G.DI_SINI.glob('blok*.json'))
        self.assertEqual(ada, ['blok%02d.json' % n for n in range(25)])

    def test_hanya_kunci_kategori(self):
        for n in range(25):
            with self.subTest(blok=n):
                self.assertLessEqual(set(tipis(n)), G.KUNCI_BLOK)

    def test_pengecualian_tidak_mengulang_lapisan_bawah(self):
        gaya = G.baca(G.DI_SINI / 'gaya-terkunci.json')
        ep = G.baca(G.DI_SINI / 'episode.json')

        def ulang(x, bawah, path):
            out = []
            for k, v in x.items():
                if k in bawah:
                    if isinstance(v, dict) and isinstance(bawah[k], dict):
                        out += ulang(v, bawah[k], path + k + '.')
                    elif not beda(bawah[k], v):
                        out.append(path + k)
            return out

        for n in range(25):
            with self.subTest(blok=n):
                p = dict(tipis(n).get('pengecualian', {}))
                p.pop('_hapus', None)
                self.assertEqual(ulang(p, G.gabung(gaya, ep), ''), [])

    def test_blok00(self):
        cfg = G.gabung_blok(0)
        self.assertEqual(cfg['block']['number'], 0)
        self.assertIsNone(cfg['block']['snapshot_year'])
        self.assertEqual(cfg['style']['cities'], [])
        self.assertEqual(cfg['panel']['pan_margin'], 0)
        self.assertIs(cfg['fixes']['terrarium'], True)
        self.assertEqual(cfg['inputs']['data_shot'], 'data-shot/prolog.json')
        self.assertEqual(cfg['inputs']['world_map'], 'peta/world-1258-polos.png')
        self.assertEqual(cfg['block']['expected_shots'], 13)
        self.assertNotIn('world', cfg['style']['lima_level_terkunci']['zoom_km'])
        d = beda(lama(0), cfg)
        self.assertEqual(d, [], '\n'.join(d))
        self.assertNotIn('judul', cfg)
        self.assertNotIn('nomor', cfg)
        self.assertEqual(set(cfg), set(lama(4)))


class Semantik(unittest.TestCase):
    GAYA = {'a': {'b': 1, 'c': [1, 2, 3]}, 'fixes': {'t': True}}

    def susun(self, **blok):
        blok.setdefault('nomor', 7)
        return G.susun(self.GAYA, {'d': 's-{NN}'}, blok)

    def test_deep_merge_list_utuh_null_sah(self):
        h = self.susun(pengecualian={'a': {'c': [9]}, 'd': None})
        self.assertEqual(h['a'], {'b': 1, 'c': [9]})
        self.assertIn('d', h)
        self.assertIsNone(h['d'])

    def test_templat_nn(self):
        self.assertEqual(self.susun()['d'], 's-07')

    def test_hapus_dan_pangkas_induk(self):
        h = self.susun(pengecualian={'_hapus': ['a.b', 'fixes.t']})
        self.assertEqual(h['a'], {'c': [1, 2, 3]})
        self.assertNotIn('fixes', h)
        self.assertNotIn('_hapus', h)

    def test_masukan_tidak_berubah(self):
        asal = copy.deepcopy(self.GAYA)
        self.susun(pengecualian={'_hapus': ['a.b']})
        self.assertEqual(self.GAYA, asal)

    def test_ditolak(self):
        for blok in ({'pengecualian': {'_hapus': ['a.tidak_ada']}},
                     {'style': {}},
                     {'base': {'laut': 'x'}},
                     {'tahun': 1258, 'pengecualian': {'block': {'snapshot_year': 1}}},
                     {'nomor': '7'}):
            with self.subTest(blok=blok), self.assertRaises(G.GalatConfig):
                self.susun(**blok)


class Celah(unittest.TestCase):
    def test_celah_persis(self):
        for path in CELAH:
            with self.subTest(path=path):
                tanpa = [n for n in LAMA if not G._ada(lama(n), path)]
                dihapus = [n for n in LAMA
                           if path in tipis(n).get('pengecualian', {}).get('_hapus', [])]
                self.assertEqual(tanpa, dihapus)
                self.assertEqual(tanpa, [n for n in LAMA if n != 4])


if __name__ == '__main__':
    unittest.main()
