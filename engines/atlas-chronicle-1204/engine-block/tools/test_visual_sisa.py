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
from mapstyle import panel_gate as PG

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


class LegendGate(unittest.TestCase):
    """Gate legend keras 2026-12-19: fail hanya kategori 0 false-positive
    (87 baris, 21 blok); baris basi simbol tak digambar = warn."""

    def test_data_word_fails(self):
        v = VG.legend_violations({'legend': ['Debt owed to Venice']}, 3, 'tactical')
        self.assertEqual([s for s, _ in v], ['fail'])

    def test_duplicate_kind_fails(self):
        v = VG.legend_violations({'pins': [[1, 2]], 'legend': ['Pin = place', 'Ring = place']}, 3, 'tactical')
        self.assertEqual([s for s, _ in v], ['fail'])

    def test_too_many_rows_fails(self):
        rows = ['Pin = a', 'Shield = b', 'Hatch = c', 'Block = d', 'Route = e']
        s = {'pins': [[1, 2]], 'shields': [['X']], 'hatch': 1, 'war': 1, 'legend': rows}
        self.assertIn('fail', [sev for sev, _ in VG.legend_violations(s, 3, 'war')])

    def test_stale_row_fails(self):
        # 14 baris basi dibersihkan dari data-shot 2026-12-19 (jalur
        # sisa-tag): baris basi sekarang FAIL, data tidak boleh regresi
        v = VG.legend_violations({'legend': ['Arrow = raid']}, 3, 'tactical')
        self.assertEqual([s for s, _ in v], ['fail'])
        # shot world: semua baris wash basi
        v = VG.legend_violations({'world': True, 'legend': ['Territory wash = ruler']}, 3, 'region')
        self.assertEqual([s for s, _ in v], ['fail'])

    def test_clean_rows_pass(self):
        s = {'pins': [[1, 2]], 'legend': ['City pin = named place']}
        self.assertEqual(VG.legend_violations(s, 3, 'tactical'), [])

    def test_cog_and_siege_are_own_kinds(self):
        # review v2 G8: unknown text fell back to 'wash' -- B8-05 cog and
        # B16-10 siege rendered as a purple "Realm colour" swatch
        self.assertEqual(VG.leg_kind('Cog = Venetian fleet carrying crusaders'), 'cog')
        self.assertEqual(VG.leg_kind('Siege marker = city under attack'), 'siege')
        self.assertIsNone(VG.leg_kind('Banana = yellow'))
        s = {'cogs': True, 'legend': ['Cog = Venetian fleet carrying crusaders']}
        self.assertEqual(VG.legend_violations(s, 3, 'war'), [])
        s = {'siege': True, 'legend': ['Siege marker = city under attack']}
        self.assertEqual(VG.legend_violations(s, 3, 'tactical'), [])

    def test_wash_row_on_war_is_stale(self):
        # war maps draw no realm wash (war_v18 dens=0)
        v = VG.legend_violations({'legend': ['Territory wash = ruler']}, 3, 'war')
        self.assertEqual([s for s, _ in v], ['fail'])
        self.assertFalse(VG.leg_drawn({}, 'wash', 'war'))
        self.assertTrue(VG.leg_drawn({'act':['X']}, 'wash', 'tactical'))
        self.assertFalse(VG.leg_drawn({'act':[]}, 'wash', 'region'))  # B13-15 TODAY
        self.assertTrue(VG.leg_drawn({'act':['X']}, 'event_wash', 'region'))

    def test_unknown_legend_text_fails(self):
        v = VG.legend_violations({'legend': ['Banana = yellow']}, 3, 'region')
        self.assertEqual([s for s, _ in v], ['fail'])


class PlaceTag(unittest.TestCase):
    """Tag pin world map: sisi data dihormati, tidak tumpang tindih,
    tidak terpotong tepi frame (B7-01/B5-12, 2026-12-19)."""

    def test_side_honoured(self):
        x, y, moved = VG.place_tag(500, 300, 120, 24, 'l', 1120, 623)
        self.assertLess(x + 120, 500)
        self.assertFalse(moved)
        x, y, moved = VG.place_tag(500, 300, 120, 24, 'r', 1120, 623)
        self.assertGreater(x, 500)
        self.assertFalse(moved)

    def test_cluster_deconflicts(self):
        placed = []
        for px, py, side in [(500, 300, 'r'), (520, 310, 'r'), (540, 295, 'l')]:
            x, y, _ = VG.place_tag(px, py, 140, 24, side, 1120, 623,
                                   obstacles=[(500-11, 300-11, 511, 311)],
                                   placed=placed, r=7)
            box = (x - 4, y - 3, x + 144, y + 27)
            for q in placed:
                self.assertTrue(box[2] <= q[0] or q[2] <= box[0] or
                                box[3] <= q[1] or q[3] <= box[1])
            placed.append(box)

    def test_never_cut_by_frame_edge(self):
        for px, py, side in [(20, 20, 'l'), (1100, 600, 'r'), (1100, 20, 'r')]:
            x, y, _ = VG.place_tag(px, py, 180, 24, side, 1120, 623, r=7)
            self.assertGreaterEqual(x, 4)
            self.assertLessEqual(x + 180, 1120 - 4)
            self.assertGreaterEqual(y, 4)
            self.assertLessEqual(y + 24, 623 - 4)


class CoverCrop(unittest.TestCase):
    """Crop panel/fullscreen menjaga aspek (B19-15 1680x1408 -> 1120x623)."""

    def test_portraitish_still_not_squashed(self):
        x0, y0, x1, y1 = VG.cover_crop_box(1680, 1408, 1120, 623, (0.5, 0.55))
        self.assertAlmostEqual((x1 - x0) / (y1 - y0), 1120 / 623, places=2)
        self.assertEqual((x0, x1), (0, 1680))
        self.assertLessEqual(y0, 560)          # kepala tokoh (y~560) masuk
        self.assertGreaterEqual(y1, 1200)      # kaki tokoh (y~1200) masuk

    def test_169_still_whole(self):
        self.assertEqual(VG.cover_crop_box(1792, 1008, 560, 315), (0, 0, 1792, 1008))

    def test_focus_clamped_inside(self):
        x0, y0, x1, y1 = VG.cover_crop_box(1000, 1000, 560, 315, (0.0, 1.0), zoom=1.06)
        self.assertGreaterEqual(x0, 0)
        self.assertLessEqual(y1, 1000)


class CardLines(unittest.TestCase):
    """Kartu fakta tak dikenal tidak boleh panel kosong (2026-12-19)."""

    def test_sentence_card_is_headline(self):
        h, s = VG.card_lines('200,000 silver marks promised', 'August 1203 — Alexios crowned')
        self.assertEqual(h, '200,000 silver marks promised')
        self.assertIn('Alexios', s)

    def test_slug_uses_caption(self):
        h, s = VG.card_lines('expansion', 'Mountain men from Ghor')
        self.assertEqual((h, s), ('Mountain men from Ghor', ''))

    def test_slug_without_caption_humanised(self):
        h, s = VG.card_lines('yellow-river-flood', None)
        self.assertEqual(h, 'Yellow river flood')


class FadeAndPanel(unittest.TestCase):
    """Review v2 G1/G2: ghost fade + panel kosong prolog (2026-12-19)."""

    def _src(self, rel):
        return open(os.path.join(HERE, '..', rel), encoding='utf-8').read()

    def test_panel_and_card_fade_03(self):
        # review sheet v3 N1: 0.3 s still ghosted on sampled frames -> 0.12 s panel/card,
        # alpha starts at exactly 0 (ease_in(delay)=0), selingan keeps locked 0.3 s
        s = self._src('block_engine.py')
        self.assertIn('FADE_PANEL=0.10', s)
        self.assertIn("still_in(si) if FIX.get('panel_slots') else 1.2),FADE_PANEL)", s)
        self.assertIn('ease_in(lt,0,FADE_PANEL)', s)          # card
        self.assertIn('ease_in(lt,_fs0,0.3)', s)              # selingan locked
        self.assertNotIn("else 1.2),0.6)", s)

    def test_tag_fade_short_no_fadeout(self):
        # N1/N5: tag/shield fade in 0.10 s from alpha 0 and HOLD to the cut;
        # fading out at VO end left bare maps in the gap/tail (B8-22, B20-23)
        s = self._src('block_engine.py')
        self.assertIn('FADE_TAG=0.07', s)
        self.assertIn('u=ease_in(lt,0,FADE_TAG); r=', s)
        self.assertNotIn("durasi_dtk']-0.15,0.15", s)

    def test_subject_name_moved_not_deleted(self):
        # review sheet v3 N2: city name tries moved spots before dot-only;
        # siege marker gaps over baked names instead of striking through (ROUEN)
        t = self._src(os.path.join('mapstyle', 'tactical_v17.py'))
        self.assertIn('_cands = [', t)
        r = self._src(os.path.join('mapstyle', 'region_v17.py'))
        self.assertIn('MOVE the name', r)
        s = self._src('block_engine.py')
        self.assertIn('_marker_line', s)

    def test_world_settle_zoom(self):
        # review sheet v3 N5: world map no longer dead still; pins follow the scale
        s = self._src('block_engine.py')
        self.assertIn('_wsc=1.035-0.035*_wu', s)
        self.assertIn('px=MW/2+(px-MW/2)*_wsc', s)

    def test_prolog_panel_one_layer(self):
        s = self._src(os.path.join('..', 'engine-prolog', 'prolog_engine.py'))
        self.assertIn('Image.blend(_base, frame', s)
        self.assertNotIn('fr.putalpha(int(255 * pu))', s)

    def test_shield_caption_after_pins(self):
        s = self._src('block_engine.py')
        self.assertLess(s.index('paste_fade(frame,lab'), s.index('_shield_caps:'))


class RailName(unittest.TestCase):
    """F1 (review Code separuh-1 2026-12-20): pin-derived rail names must
    keep Roman numerals all-caps, possessive 's and function words lower."""

    def test_roman_possessive(self):
        self.assertEqual(PG.rail_name("ALEXIOS III'S CAMP"), "Alexios III's Camp")
        self.assertEqual(PG.rail_name("DANDOLO'S FLEET"), "Dandolo's Fleet")

    def test_function_words(self):
        self.assertEqual(PG.rail_name('EMPIRE OF TREBIZOND'), 'Empire of Trebizond')
        self.assertEqual(PG.rail_name('LA ROCHE-AUX-MOINES'), 'La Roche-aux-Moines')
        self.assertEqual(PG.rail_name('LAS NAVAS DE TOLOSA'), 'Las Navas de Tolosa')
        self.assertEqual(PG.rail_name('LE GOULET'), 'Le Goulet')

    def test_plain_and_apostrophe(self):
        self.assertEqual(PG.rail_name('CONSTANTINOPLE'), 'Constantinople')
        self.assertEqual(PG.rail_name('CHÂTEAU GAILLARD'), 'Château Gaillard')
        self.assertEqual(PG.rail_name("RUS'"), "Rus'")

    def test_episode_rail_entries(self):
        # every pin-derived rail entry in Blok 1-21: exactly the three known
        # title() casualties change, nothing else moves
        import glob
        changed = []
        for n in range(1, 22):
            d = json.load(open(os.path.join(ENG, '..', 'data-shot', 'blok%02d.json' % n), encoding='utf-8'))
            cfg = json.load(open(os.path.join(ENG, 'configs', 'blok%02d.json' % n), encoding='utf-8'))
            nn = len(cfg.get('rail', {}).get('names') or [])
            for i, sh in enumerate(d['shots']):
                if i < nn or sh.get('caption') or not sh.get('pins'):
                    continue
                pin = sh['pins'][0][0]
                if PG.rail_name(pin) != pin.title():
                    changed.append((sh['kode'], PG.rail_name(pin)))
        self.assertEqual(changed, [('B8-20', "Alexios III's Camp"),
                                   ('B9-06', 'Empire of Trebizond'),
                                   ('B20-15', 'La Roche-aux-Moines')])


class HardSubject(unittest.TestCase):
    """T1: hard kinds are the subject the still panel must never cover."""

    def test_hard_kinds(self):
        for k in ('pin', 'shield', 'route', 'route_head', 'siege', 'contact', 'war_anim'):
            self.assertIn(k, PG.HARD_KINDS)
        for k in ('pin_label', 'route_label', 'compass', 'data_sheet'):
            self.assertNotIn(k, PG.HARD_KINDS)

    def test_split_and_overlap(self):
        tagged = [('pin', (100, 100, 132, 132)), ('pin_label', (144, 100, 260, 123)),
                  ('contact', (200, 200, 248, 248))]
        self.assertEqual(len(PG.hard_boxes(tagged)), 2)
        self.assertEqual(len(PG.soft_boxes(tagged)), 1)
        # panel rect over the pin only: hard overlap > 0, soft = 0
        self.assertGreater(PG.overlap_area((24, 60, 464, 308), PG.hard_boxes(tagged)), 0)
        # panel rect clear of hard, over the label: hard = 0 (allowed, label relocates)
        self.assertEqual(PG.overlap_area((140, 90, 280, 140), PG.hard_boxes(tagged)), 0)

    def test_engine_hard_pass_and_gate_wired(self):
        s = open(os.path.join(ENG, 'block_engine.py'), encoding='utf-8').read()
        self.assertIn("slot_pass=_pass", s)
        self.assertIn("'hard_shrink'", s)
        self.assertIn('hard_overlap_px', s)
        self.assertIn('still panel covers hard subject', s)
        self.assertIn('rail_name as _rail_name', s)
        # F1/T1 edits stay after the CUR marker: map cache must not invalidate
        self.assertLess(s.index('\nCUR={'), s.index('rail_name as _rail_name'))
        self.assertLess(s.index('\nCUR={'), s.index('def event_boxes'))


if __name__ == '__main__':
    unittest.main(verbosity=2)
