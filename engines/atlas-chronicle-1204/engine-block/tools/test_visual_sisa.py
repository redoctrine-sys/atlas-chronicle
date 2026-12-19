#!/usr/bin/env python3
"""Tes kecil jalur visual-sisa (review Code 2026-12-19). Tanpa render blok penuh:
helper panel/deny/cache + landscape sintetis war & region + cek sumber engine.
Jalankan dari engine-block: python tools/test_visual_sisa.py"""
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ENG = os.path.normpath(os.path.join(HERE, '..'))
sys.path.insert(0, ENG)
from mapstyle import visual_gate as VG

PNL = dict(w=560, h=315, min_w=440, war_min_w=320,
           slots=['left-bottom', 'right-bottom', 'left-top', 'right-top'])


class PanelSlot(unittest.TestCase):
    def test_floor_by_level(self):
        self.assertEqual(VG.panel_floor('region', PNL), 440)
        self.assertEqual(VG.panel_floor('tactical', PNL), 440)
        self.assertEqual(VG.panel_floor('war', PNL), 320)

    def test_config_cannot_lower_locked_floor(self):
        low = dict(PNL, min_w=200, war_min_w=100)
        self.assertEqual(VG.panel_floor('region', low), 440)
        self.assertEqual(VG.panel_floor('war', low), 320)

    def test_no_centre_slots(self):
        names = VG.slot_names(dict(PNL, slots=['centre-bottom', 'left-bottom', 'center-top']))
        self.assertNotIn('centre-bottom', names)
        self.assertNotIn('center-top', names)
        self.assertIn('left-middle', names)
        self.assertIn('right-middle', names)


class DenyPostRender(unittest.TestCase):
    ENTRIES = json.load(open(os.path.join(ENG, 'data', 'label-deny-list.json'),
                             encoding='utf-8'))['entries']

    def test_forbidden_label_drawn_fails(self):
        v = VG.deny_violations([{'name': 'Latin Empire', 'text': 'LATIN'}],
                               self.ENTRIES, 1203.5)
        self.assertEqual(len(v), 1)

    def test_same_label_in_verified_years_passes(self):
        self.assertEqual(VG.deny_violations(
            [{'name': 'Latin Empire', 'text': 'LATIN'}], self.ENTRIES, 1204.5), [])
        self.assertEqual(VG.deny_violations(
            [{'name': 'Khwarezmid Dynasty', 'text': 'KHWAREZM'}], self.ENTRIES, 1200.5), [])

    def test_city_and_unverified(self):
        self.assertEqual(len(VG.deny_violations(['BUDAPEST'], self.ENTRIES, 1204.5)), 1)
        fake = [dict(match='Latin Empire', status='belum', not_before=1204.35)]
        self.assertEqual(VG.deny_violations(['Latin Empire'], fake, 1203.5), [])

    def test_nothing_drawn_passes(self):
        self.assertEqual(VG.deny_violations([], self.ENTRIES, 1203.5), [])


class LegendWords(unittest.TestCase):
    WORDS = ('debt', 'owed', 'marks', 'party shield')

    def test_substring_is_not_a_data_word(self):
        self.assertFalse(VG.legend_data_word('River flowed past landmarks', self.WORDS))

    def test_whole_word_is(self):
        self.assertTrue(VG.legend_data_word('Debt owed to Venice', self.WORDS))
        self.assertTrue(VG.legend_data_word('Party shield', self.WORDS))


class CacheSlice(unittest.TestCase):
    def test_frame_loop_edit_keeps_cache(self):
        src = b"map building\nCUR={'si':0}\npanel slot code v1\n"
        src2 = b"map building\nCUR={'si':0}\npanel slot code v2 CHANGED\n"
        self.assertEqual(VG.cache_source_bytes(src), VG.cache_source_bytes(src2))

    def test_map_building_edit_invalidates(self):
        src = b"map building v1\nCUR={'si':0}\nframe\n"
        src2 = b"map building v2\nCUR={'si':0}\nframe\n"
        self.assertNotEqual(VG.cache_source_bytes(src), VG.cache_source_bytes(src2))

    def test_real_engine_marker(self):
        src = open(os.path.join(ENG, 'block_engine.py'), 'rb').read()
        sliced = VG.cache_source_bytes(src)
        self.assertLess(len(sliced), len(src))
        self.assertIn(b'def _cache_key', sliced)
        self.assertNotIn(b'def choose_slot', sliced)


class EngineSource(unittest.TestCase):
    SRC = open(os.path.join(ENG, 'block_engine.py'), encoding='utf-8').read()

    def test_choose_slot_uses_floor_and_edge_slots(self):
        self.assertIn('panel_floor(shot_level(SHOTS[si]), PNL)', self.SRC)
        self.assertIn('slot_names(PNL)', self.SRC)
        self.assertNotIn('centre-bottom', self.SRC)
        self.assertNotIn("min(PNL['war_min_w'], PNL['min_w'])", self.SRC)

    def test_camera_move_boxes_sampled(self):
        self.assertIn('event_boxes(si, lt=_lt)', self.SRC)
        self.assertIn('event_boxes(k,lt=_lt)', self.SRC)

    def test_cairo_fades_only_duplicate(self):
        self.assertIn('_dup_names', self.SRC)
        self.assertNotIn('nl_only=_dup', self.SRC)

    def test_deny_gate_wired(self):
        self.assertIn('deny_violations', self.SRC)
        self.assertIn('RENDERED_LABELS', self.SRC)


class LandscapeSynthetic(unittest.TestCase):
    """Frame bukti kecil: DEM sintetis (gunung barat, dataran timur)."""

    def _view(self):
        import numpy as np

        class V:
            bbox = (0.0, 40.0, 10.0, 46.0)
            # steep west range (slope above the mountain threshold), flat east plain
            elev = np.tile(np.concatenate([
                np.linspace(3400, 2600, 70), np.linspace(2600, 140, 60),
                np.full(190, 120.0)]).astype(np.float32), (180, 1))

            def proj(self, lon, lat):
                return (lon - 0.0) / 10.0 * 320, (46.0 - lat) / 6.0 * 180
        return V()

    def test_grid_density_exact_no_snap(self):
        import landscape as LS
        v = self._view()
        cells = LS._grid(v, 640, 360, 34)
        raw = 34 / 640 * 10.0
        self.assertTrue(cells)
        self.assertAlmostEqual(cells[0][6], raw, places=12)   # slon == raw, bukan snap _STEPS

    def test_region_mountains_no_trees_war_has_landscape(self):
        import numpy as np
        from PIL import Image
        import landscape as LS
        v = self._view()
        land = np.ones((180, 320), bool)
        base = Image.new('RGBA', (640, 360), (240, 232, 210, 255))
        out_r, log_r = LS.draw(base.copy(), v, 'region', 'uji', [], [], land,
                               {'glyphs': 'sketch'}, '/nonexistent')
        self.assertGreater(log_r['peaks'], 0)        # gunung ada di region
        self.assertEqual(log_r['trees'], 0)          # region: tanpa pohon (terkunci)
        self.assertEqual(log_r['in_avoid_px'], 0)
        out_w, log_w = LS.draw(base.copy(), v, 'war', 'uji', [], [], land,
                               {'glyphs': 'sketch'}, '/nonexistent')
        self.assertGreater(log_w['peaks'] + log_w['trees'] + log_w.get('marsh', 0), 0)
        self.assertEqual(log_w['in_avoid_px'], 0)    # landscape selalu ada di war, tidak menutup zona cerita
        d = os.environ.get('VISUAL_SISA_OUT')
        if d:
            os.makedirs(d, exist_ok=True)
            out_r.convert('RGB').save(os.path.join(d, 'landscape-region-sintetis.jpg'), quality=90)
            out_w.convert('RGB').save(os.path.join(d, 'landscape-war-sintetis.jpg'), quality=90)


if __name__ == '__main__':
    unittest.main(verbosity=2)
