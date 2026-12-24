#!/usr/bin/env python3
"""test_gate_ep2.py - kontrol positif + uji negatif gate ep2+ preflight + cek_qc_log.

Membangun assets sintetis minimal (shot_plan + data-shot + cliopatria kosong)
DAN namespace episode sintetis (engine-block/configs + data sendiri, bukan
config ep1), lalu menjalankan preflight --episode 2 --episode-dir <sintetis>:
plan ep2 sah penuh harus exit 0; tiap pelanggaran celah review Code
2026-12-21 harus ERROR exit 2.

Jalankan: python tools/test_gate_ep2.py
"""
import json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
# Tes memakai path relatif engine-block (mapstyle/fonts/...); kunci cwd ke
# engine-block supaya tes jalan dari direktori mana pun, bukan hanya dari sana.
os.chdir(os.path.dirname(HERE))


def shot(kode, **kw):
    s = dict(kode=kode, cam=[30.0, 40.0, 20.0], level='region', pins=[],
             shields=[], caption='', year_dec=1258.0)
    s.update(kw)
    return s


def baris(kode, teks, offset=0.0, dur=10.0, **kw):
    r = dict(kode=kode, teks=teks, tahun_layar='1258', offset_global_dtk=offset,
             vo=dict(durasi_dtk=dur), episode=2, babak='BABAK I 1251-1257',
             blok=int(kode.split('-')[0][1:]),
             still=dict(jenis='tidak-ada', file=None))
    r.update(kw)
    return r


def pembuka(kode='B1-01', teks='Baghdad falls.', **kw):
    """Baris pembuka blok yang sah: selingan + teks_selingan."""
    kw.setdefault('still', dict(jenis='selingan', file='still/%s.jpg' % kode))
    kw.setdefault('teks_selingan', 'Baghdad, 1258')
    kw.setdefault('quote', 'We came from the east.')
    kw.setdefault('sumber_quote', 'sumber terverifikasi (fixture)')
    kw.setdefault('judul_babak', 'BABAK I — 1251-1257')
    kw.setdefault('jeda_napas_dtk', 3.0)
    return baris(kode, teks, **kw)


def shot_pembuka(kode='B1-01', **kw):
    kw.setdefault('fullscreen_dur', 3.5)
    kw.setdefault('fullscreen_start', 0)
    kw.setdefault('fullscreen_still', 'still/%s.jpg' % kode)
    return shot(kode, **kw)


def config_blok(n, style_extra=None):
    return dict(
        block=dict(number=n, expected_shots=0, snapshot_year=1258, tail_s=1.2),
        inputs=dict(format='format/v6.5.json', shot_plan='shot_plan.json',
                    data_shot='data-shot/blok%02d.json' % n,
                    fonts_dir='peta/fonts', world_map='peta/world.png',
                    cliopatria='peta/cliopatria.geojson',
                    still_dir='still', vo_dir='vo'),
        style={**dict(short={}, cities=[], landscape=dict(on=True),
                      subtitle_terkunci=dict(
                          on=True,
                          model='A-plakat-perkamen-bawah-tengah',
                          font='Alegreya', font_px_1080p=24, lebar_box_faktor=1.3,
                          dasar_y_1080p=1029,
                          maks_baris=2, maks_karakter_per_baris=42),
                      frame_furniture_terkunci=dict(
                          on=True,
                          model='sobekan-plat-buku-A-inset272-legend-sama-tanpa-timeline',
                          inset=dict(lebar_px_1080p=272, tinggi_px_1080p=154),
                          timeline_bar='tidak ada'),
                      world_parchment_terkunci=dict(
                          on=True, model='B-parchment-olive-tanpa-legend',
                          legend='tidak ada di world'),
                      region_parchment_terkunci=dict(
                          on=True, model='A-parchment-penuh-wash-dosis1',
                          legend='tetap ada di region'),
                      border_gradasi=dict(on=True, lebar_px=16, fill_tengah=0.24, peak=dict(act=0.8, bg=0.55, vas=0.65, grey=0.44)),
                      shield_river_plakat_terkunci=dict(
                          on=True,
                          model='shield-terverifikasi-polos-river-curve-legend-plakat-subtitle-tanpa-ring',
                          border_pattern='plakat-subtitle-radius8-garis-ganda-sepia',
                          inset_border_pattern='plakat-subtitle-radius8-garis-ganda-sepia'),
                      region_inset_world_terkunci=dict(
                          on=True,
                          model='region-inset-world-border-plakat-subtitle',
                          parent='world', legend_lebar_px_1080p=272, legend_tinggi_px_1080p=112,
                          border_pattern='plakat-subtitle-radius8-garis-ganda-sepia'),
                      label_sea_presisi_terkunci=dict(
                          on=True,
                          model='presisi-footprint-di-air-river-anchor-tengah-busur'),
                      judul_atas_region_terkunci=dict(
                          on=True, model='act-arc-blok-tahun-divider-acanthus-atas-ditinggikan-garis-bawah-center-skala90-bawah-border',
                          format_nama='Act {babak}. {arc}: {blok} ({tahun})',
                          format_prolog_epilog='Prologue: {blok} ({tahun}) / Epilogue: {blok} ({tahun})',
                          skala=0.9, y_1080p=62, tinggi_1080p=108, tinggi_px_1080p=108, ornamen_tinggi_1080p=58,
                          tampil_awal_dtk_uji=3.0, fade_dtk_uji=0.5, tahun_pojok='kiri atas'),
                      font_legend_inset_terkunci=dict(
                          on=True, model='alegreya-sama-subtitle-size-disesuaikan',
                          font_family='Alegreya'),
                      regrading_war_micro_terkunci=dict(
                          on=True, model='grading-base-dosis1-region-tactical-target-war-20261223',
                          acuan=['war', 'micro'],
                          level_digrade=['world', 'region', 'tactical'],
                          parameter=dict(range_coklat={
                              'sea_world': dict(target=[242, 215, 167]),
                              'land_region': dict(target=[242, 215, 167]),
                              'land_tactical': dict(target=[242, 215, 167]),
                              'land_war': dict(target=[242, 215, 167]),
                              'land_micro': dict(target=[245, 218, 170])})),
                      sea_region_terkunci=dict(
                          on=True, model='sea-wash-masking-selection-land-mask-base',
                          warna_sea_region=[172, 199, 217], opacity_wash=0.75,
                          level=['region', 'tactical'], level_world=['world'], warna_sea_world=[248, 219, 170], target_sea_world=[242, 215, 167], inset_world_kebiruan=False, inset_region_kebiruan=True,
                          world_border_oval='tidak-ada-laut-menyatu-satu-sampai-tepi-frame',
                          touchup_land_sea_world=dict(
                              on=True, dosis=1.25, fill_olive_dosis_tambahan=0.35,
                              model='touchup-d-land-olive-dalam-pantai-sepia-dosis-naik')),
                      castle_micro_terkunci=dict(
                          on=True, model='denah-datar-tampak-atas-footprint-dinding-menara-persegi-gerbang-blok-atap-jalan', zoom_micro_km=20),
                      war_micro_terkunci=dict(on=True, zoom_micro_km=20, blok_pasukan_micro_skala=0.7),
                      lima_level_terkunci=dict(
                          on=True, model='lima-level-terkunci-region-final-tactical-apply-region',
                          zoom_km=dict(region=2000, tactical=1000, war=350, micro=20),
                          inset_parent=dict(region='world', tactical='region',
                                            war='tactical', micro='war'))),
               **(style_extra or {})},
        rail=dict(title='1251-1264', subtitle='', names=[]),
        legend=dict(max_rows=3),
        gates_qa=dict(landscape_gate='fail', fullscreen_gate='fail',
                      subtitle_gate='fail'))


def run_preflight(shots, rows, episode=2, blocks='1', config_blocks=(1,),
                  still_files=('still/B1-01.jpg',), rusak_data_shot=False,
                  plan_blok=None, style_extra=None, prolog_doc=None):
    d = tempfile.mkdtemp(prefix='gate-ep2-')
    try:
        assets = os.path.join(d, 'assets')
        epdir = os.path.join(d, 'episode')
        for sub in ('data-shot', 'peta', 'still'):
            os.makedirs(os.path.join(assets, sub))
        os.makedirs(os.path.join(epdir, 'engine-block', 'configs'))
        os.makedirs(os.path.join(epdir, 'engine-block', 'data'))
        # data-shot per blok dari shots
        per_blok = {}
        for s in shots:
            if s['kode'].startswith('P'):
                continue        # prolog: data beat via prolog_doc
            per_blok.setdefault(int(s['kode'].split('-')[0][1:]), []).append(s)
        if prolog_doc is not None:
            json.dump(prolog_doc, open(os.path.join(
                assets, 'data-shot', 'prolog.json'), 'w'))
        for n, ss in per_blok.items():
            p = os.path.join(assets, 'data-shot', 'blok%02d.json' % n)
            if rusak_data_shot:
                open(p, 'w').write('{bukan json')
            else:
                json.dump(dict(shots=ss), open(p, 'w'))
        json.dump(dict(type='FeatureCollection', features=[]),
                  open(os.path.join(assets, 'peta', 'cliopatria.geojson'), 'w'))
        for f in still_files:
            p = os.path.join(assets, f)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, 'wb').write(b'\xff\xd8\xff\xd9')  # isi tidak dibaca preflight
        for n in config_blocks:
            json.dump(config_blok(n, style_extra), open(os.path.join(
                epdir, 'engine-block', 'configs', 'blok%02d.json' % n), 'w'))
        json.dump(dict(entries=[dict(match='Yuan Dynasty', kind='polity',
                                     not_before=1271, status='terverifikasi',
                                     note='Yuan baru 1271')]),
                  open(os.path.join(epdir, 'engine-block', 'data',
                                    'label-deny-list.json'), 'w'))
        json.dump(dict(negara={}, pasukan_nama=[]),
                  open(os.path.join(epdir, 'engine-block', 'data',
                                    'shield-kinds.json'), 'w'))
        if plan_blok is None:
            plan_blok = [dict(blok_nomor=n, babak='BABAK I')
                         for n in sorted({r['blok'] for r in rows})] or \
                        [dict(blok_nomor=1, babak='BABAK I')]
        json.dump(dict(proyek='The World When Baghdad Fell (1251-1264)',
                       blok=plan_blok, baris=rows),
                  open(os.path.join(assets, 'shot_plan.json'), 'w'))
        cmd = [sys.executable, os.path.join(HERE, 'preflight.py'),
               '--assets', assets, '--episode', str(episode),
               '--episode-dir', epdir,
               '--json', os.path.join(d, 'out.json')]
        if blocks:
            cmd += ['--blocks', blocks]
        p = subprocess.run(cmd, capture_output=True, text=True)
        temuan = json.load(open(os.path.join(d, 'out.json'))) \
            if os.path.exists(os.path.join(d, 'out.json')) else []
        return p.returncode, temuan, p.stdout + p.stderr
    finally:
        shutil.rmtree(d, ignore_errors=True)


def gates(temuan, sev='error'):
    return {t['gate'] for t in temuan if t['severity'] == sev}


def main():
    gagal = []

    def cek(nama, kond, info=''):
        print(('PASS' if kond else 'FAIL'), nama, info if not kond else '')
        if not kond:
            gagal.append(nama)

    # 0. KONTROL POSITIF: plan ep2 sah penuh = exit 0, tanpa ERROR
    rc, t, out = run_preflight([shot_pembuka()], [pembuka()])
    cek('POSITIF plan ep2 sah penuh exit 0', rc == 0 and not gates(t),
        'rc=%s %s %s' % (rc, gates(t), out[-400:]))

    # 0a1. subtitle A TERKUNCI plakat perkamen (Skipper 2026-12-22
    # 21:17 "a ini bagus"; B klasik krem outline/C tinta halo ditolak)
    rc, t, out = run_preflight(
        [shot_pembuka()], [pembuka()],
        style_extra=dict(subtitle_terkunci=dict(
            on=True, model='B-klasik-krem-outline', font='Alegreya Sans',
            font_px_1080p=42, maks_baris=2, maks_karakter_per_baris=42)))
    cek('config subtitle B = ERROR subtitle_plakat',
        rc == 2 and 'subtitle_plakat' in gates(t),
        'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight(
        [shot_pembuka(subtitle_style='C-tinta-halo-perkamen')], [pembuka()])
    cek('deklarasi subtitle_style C = ERROR subtitle_plakat',
        rc == 2 and 'subtitle_plakat' in gates(t),
        'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight(
        [shot_pembuka(
            subtitle_style='A-plakat-perkamen-bawah-tengah')],
        [pembuka()])
    cek('POSITIF subtitle A plakat perkamen = tanpa ERROR subtitle_plakat',
        rc == 0 and 'subtitle_plakat' not in gates(t, 'warn') and not gates(t),
        'rc=%s %s' % (rc, gates(t, 'warn')))
    rc, t, out = run_preflight(
        [shot_pembuka()], [pembuka()],
        style_extra=dict(subtitle_terkunci=dict(
            on=True, model='A-plakat-perkamen-bawah-tengah',
            font='Alegreya', font_px_1080p=40,
            maks_baris=2, maks_karakter_per_baris=42)))
    cek('config subtitle font lama 40px = ERROR subtitle_plakat',
        rc == 2 and 'subtitle_plakat' in gates(t),
        'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight(
        [shot_pembuka()], [pembuka()],
        style_extra=dict(subtitle_terkunci=dict(
            on=True, model='A-plakat-perkamen-bawah-tengah',
            font='Alegreya', font_px_1080p=24, lebar_box_faktor=1.0,
            maks_baris=2, maks_karakter_per_baris=42)))
    cek('config subtitle box lama 396px = ERROR subtitle_plakat',
        rc == 2 and 'subtitle_plakat' in gates(t),
        'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight(
        [shot_pembuka()], [pembuka()],
        style_extra=dict(subtitle_terkunci=dict(
            on=True, model='A-plakat-perkamen-bawah-tengah',
            font='Alegreya', font_px_1080p=24, lebar_box_faktor=1.3,
            dasar_y_1080p=1032,
            maks_baris=2, maks_karakter_per_baris=42)))
    cek('config subtitle dasar lama y=1032 = ERROR subtitle_plakat',
        rc == 2 and 'subtitle_plakat' in gates(t),
        'rc=%s %s' % (rc, gates(t)))
    # renderer plakat: geometri persis acuan 1080p + tolak cue melanggar
    sys.path.insert(0, os.path.join(HERE, '..'))
    from PIL import Image as _Image
    from mapstyle.subtitle_plakat import draw_subtitle_plakat as _draw_sub
    _font = os.path.join(HERE, '..', 'mapstyle', 'fonts', 'Alegreya-VF.ttf')
    _frame, _bbox = _draw_sub(
        _Image.new('RGB', (1920, 1080), (30, 25, 20)),
        ['By 1257, Baghdad was old, rich, and',
         'certain of its own importance.'], _font)
    cek('renderer subtitle A font24: bawah y=1029 (naik 3px), tengah x=960, box A ~515x71, plakat terang',
        _bbox[3] == 1029 and abs((_bbox[0] + _bbox[2]) / 2 - 960) <= 1
        and 500 <= _bbox[2] - _bbox[0] <= 530
        and 64 <= _bbox[3] - _bbox[1] <= 78
        and sum(_frame.getpixel((960, 1021))) > 500,
        'bbox=%s piksel=%s' % (_bbox, _frame.getpixel((960, 1021))))
    for _lines in (['satu', 'dua', 'tiga'], ['x' * 43]):
        try:
            _draw_sub(_Image.new('RGB', (1920, 1080)), _lines, _font)
            _tolak = False
        except ValueError:
            _tolak = True
        cek('renderer subtitle A menolak cue %s' % ('>2 baris' if len(_lines) > 2 else '>42 kar'),
            _tolak, '')

    # 0a1b. frame furniture TERKUNCI (Skipper 2026-12-22 21:26
    # "Oke lock" inset 272; border A, legend sama inset, tanpa timeline)
    rc, t, out = run_preflight(
        [shot_pembuka()], [pembuka()],
        style_extra=dict(frame_furniture_terkunci=dict(
            on=True, model='bleed-crop-D', inset=dict(lebar_px_1080p=340, tinggi_px_1080p=192),
            timeline_bar='scroll')))
    cek('config frame bleed/inset340/timeline = ERROR frame_furniture',
        rc == 2 and 'frame_furniture' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight(
        [shot_pembuka(timeline_bar='scroll-paper')], [pembuka()])
    cek('deklarasi timeline_bar = ERROR frame_furniture',
        rc == 2 and 'frame_furniture' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight(
        [shot_pembuka(frame_style='sobekan-plat-buku-A-inset272-legend-sama-tanpa-timeline')],
        [pembuka()])
    cek('POSITIF frame furniture terkunci = tanpa ERROR',
        rc == 0 and not gates(t), 'rc=%s %s' % (rc, gates(t)))
    from mapstyle.frame_furniture import inset_rect as _ins_r, legend_rect as _leg_r, TIMELINE_BAR as _tl
    _ins = _ins_r(1920, border_tepi_dalam_x=1864, border_tepi_dalam_y=56)
    _leg = _leg_r(_ins)
    cek('renderer frame: inset 272x154 jarak32, legend lebar sama 20px di bawah, tanpa timeline',
        _ins[2]-_ins[0] == 272 and _ins[3]-_ins[1] == 154 and _ins[2] == 1864-32
        and _leg[0] == _ins[0] and _leg[2] == _ins[2] and _leg[1]-_ins[3] == 20
        and _tl is None, 'inset=%s legend=%s' % (_ins, _leg))

    # 0a1c. world B parchment olive TANPA legend TERKUNCI (Skipper
    # 2026-12-22 21:33 "B. Tapi tanpa legend", 21:34 "Oke")
    rc, t, out = run_preflight(
        [shot_pembuka()], [pembuka()],
        style_extra=dict(world_parchment_terkunci=dict(
            on=True, model='A-parchment-penuh-wash-dosis1', legend='ada')))
    cek('config world A/legend = ERROR world_parchment',
        rc == 2 and 'world_parchment' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight(
        [shot_pembuka(level='world', legend=['Territory'])], [pembuka()])
    cek('legend di shot world = ERROR world_parchment',
        rc == 2 and 'world_parchment' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight(
        [shot_pembuka(world_style='B-parchment-olive-tanpa-legend')], [pembuka()])
    cek('POSITIF world B tanpa legend = tanpa ERROR',
        rc == 0 and not gates(t), 'rc=%s %s' % (rc, gates(t)))
    from mapstyle.world_parchment import recolor_world_b as _rw, LEGEND as _wleg
    _green = _Image.new('RGB', (64, 64), (90, 140, 70))
    _out = _rw(_green, size=(64, 64)).getpixel((32, 32))
    cek('renderer world B: hijau modern -> olive-sage, legend None',
        _wleg is None and _out[0] > 90 and _out[2] < _out[1],
        'piksel=%s' % (_out,))

    # 0a1d. region A parchment penuh TERKUNCI (Skipper 2026-12-22 21:38 "A")
    rc, t, out = run_preflight(
        [shot_pembuka()], [pembuka()],
        style_extra=dict(region_parchment_terkunci=dict(
            on=True, model='B-parchment-olive', legend='tetap ada di region')))
    cek('config region B olive = ERROR region_parchment',
        rc == 2 and 'region_parchment' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight(
        [shot_pembuka(region_style='B-parchment-olive')], [pembuka()])
    cek('deklarasi region_style B = ERROR region_parchment',
        rc == 2 and 'region_parchment' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight(
        [shot_pembuka(region_style='A-parchment-penuh-wash-dosis1')], [pembuka()])
    cek('POSITIF region A parchment penuh = tanpa ERROR',
        rc == 0 and not gates(t), 'rc=%s %s' % (rc, gates(t)))
    from mapstyle.region_parchment import recolor_region_a as _rr, LEGEND as _rleg
    _teal = _Image.new('RGB', (64, 64), (120, 190, 185))
    _rout = _rr(_teal, size=(64, 64)).getpixel((32, 32))
    cek('renderer region A dosis+1: wash teal dilembutkan hue tetap, legend tetap',
        _rleg == 'tetap' and _rout[1] > _rout[0] and _rout[1] >= _rout[2],
        'piksel=%s' % (_rout,))

    # 0a1e. shield/river/border polos/tanpa ring (21:52, floral dibatalkan 22:07)
    rc, t, out = run_preflight(
        [shot_pembuka()], [pembuka()],
        style_extra=dict(shield_river_plakat_terkunci=dict(
            on=True, model='shield-salib-default')))
    cek('config shield salib default = ERROR shield_river_floral',
        rc == 2 and 'shield_river_floral' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight(
        [shot_pembuka(legend_shield='ada', event_ring='ada',
                      legend_border='floral-rantai-simpul', inset_border='floral-rantai-simpul')], [pembuka()])
    cek('deklarasi legend shield/ring/border floral = ERROR shield_river_floral',
        rc == 2 and 'shield_river_floral' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight(
        [shot_pembuka(legend_border='polos-persegi-tajam-3px')], [pembuka()])
    cek('deklarasi legend border polos lama = ERROR shield_river_floral',
        rc == 2 and 'shield_river_floral' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight(
        [shot_pembuka(shield_style='terverifikasi-polos', river_style='curve-chaikin',
                      legend_border='plakat-subtitle-radius8-garis-ganda-sepia',
                      inset_border='plakat-subtitle-radius8-garis-ganda-sepia')],
        [pembuka()])
    cek('POSITIF shield polos river curve legend+inset plakat subtitle = tanpa ERROR',
        rc == 0 and not gates(t), 'rc=%s %s' % (rc, gates(t)))
    # 0a1f. font SEA presisi, river revert (Skipper 2026-12-22 22:24)
    rc, t, out = run_preflight(
        [shot_pembuka()], [pembuka()],
        style_extra=dict(label_sea_presisi_terkunci=dict(
            on=True, model='presisi-segmen-lurus-dua-sisi-footprint-air')))
    cek('config label sea model river presisi lama = ERROR label_sea_presisi',
        rc == 2 and 'label_sea_presisi' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight(
        [shot_pembuka(river_label_style='presisi-segmen-lurus-dua-sisi',
                      sea_label_style='anchor-data-shot-apa-adanya')], [pembuka()])
    cek('deklarasi river presisi/sea tidak presisi = ERROR label_sea_presisi',
        rc == 2 and 'label_sea_presisi' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight(
        [shot_pembuka(river_label_style='anchor-tengah-busur',
                      sea_label_style='presisi-footprint-di-air')], [pembuka()])
    cek('POSITIF river anchor lama + sea presisi = tanpa ERROR',
        rc == 0 and not gates(t), 'rc=%s %s' % (rc, gates(t)))

    # 0a1g. region inset world + border inset plakat subtitle (22:24)
    rc, t, out = run_preflight(
        [shot_pembuka()], [pembuka()],
        style_extra=dict(region_inset_world_terkunci=dict(
            on=True, model='region-tanpa-inset', parent='tidak ada')))
    cek('config region tanpa inset world = ERROR region_inset_world',
        rc == 2 and 'region_inset_world' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight(
        [shot_pembuka(region_inset='tactical',
                      inset_border='polos-persegi-tajam-3px')], [pembuka()])
    cek('deklarasi region inset bukan world/inset polos = ERROR',
        rc == 2 and 'region_inset_world' in gates(t)
        and 'shield_river_floral' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight(
        [shot_pembuka(region_inset='world',
                      inset_border='plakat-subtitle-radius8-garis-ganda-sepia')],
        [pembuka()])
    rc, t, out = run_preflight(
        [shot_pembuka(region_legend_lebar_px=304, region_legend_tinggi_px=100)], [pembuka()])
    cek('deklarasi legend region lebar 304/tinggi 100 lama = ERROR region_inset_world',
        rc == 2 and 'region_inset_world' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight(
        [shot_pembuka(region_inset='world', region_legend_lebar_px=272,
                      region_legend_tinggi_px=112,
                      inset_border='plakat-subtitle-radius8-garis-ganda-sepia')],
        [pembuka()])
    cek('POSITIF region inset world legend 272x112 border plakat subtitle = tanpa ERROR',
        rc == 0 and not gates(t), 'rc=%s %s' % (rc, gates(t)))
    # 0a1h. judul atas region babak+arc+nama blok (Skipper 22:41)
    rc, t, out = run_preflight(
        [shot_pembuka()], [pembuka()],
        style_extra=dict(judul_atas_region_terkunci=dict(
            on=True, model='tanpa-judul', format_nama='Babak II — Baghdad')))
    cek('config judul atas region format lama = ERROR judul_atas_region',
        rc == 2 and 'judul_atas_region' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight(
        [shot_pembuka(judul_atas=dict(babak=2, arc='Baghdad',
                                      blok='The Fall of Baghdad',
                                      teks='Babak II. Baghdad — The Fall of Baghdad (1258)'))],
        [pembuka()])
    cek('deklarasi judul atas bukan format terkunci = ERROR judul_atas_region',
        rc == 2 and 'judul_atas_region' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight(
        [shot_pembuka(judul_atas=dict(babak=2, arc='Baghdad',
                                      blok='The Fall of Baghdad',
                                      teks='Act 2. Baghdad: The Fall of Baghdad'))],
        [pembuka()])
    cek('POSITIF judul atas tanpa tahun = ERROR judul_atas_region',
        rc == 2 and 'judul_atas_region' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight(
        [shot_pembuka(judul_atas=dict(babak=2, arc='Baghdad',
                                      blok='The Fall of Baghdad', tahun=1258,
                                      teks='Act 2. Baghdad: The Fall of Baghdad (1258)'))],
        [pembuka()])
    cek('POSITIF judul atas Act 2. Baghdad: The Fall of Baghdad (1258) = tanpa ERROR',
        rc == 0 and not gates(t), 'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight(
        [shot_pembuka()], [pembuka()],
        style_extra=dict(judul_atas_region_terkunci=dict(
            on=True, model='act-arc-blok-tahun-divider-acanthus-atas-garis-bawah-center',
            format_nama='Act {babak}. {arc}: {blok} ({tahun})')))
    cek('config judul model skala lama y8 = ERROR judul_atas_region',
        rc == 2 and 'judul_atas_region' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight(
        [shot_pembuka(judul_atas=dict(jenis='Prologue',
                                      blok='The World Before', tahun=1251,
                                      teks='Prologue: The World Before (1251)'))],
        [pembuka()])
    cek('POSITIF judul atas Prologue: {blok} ({tahun}) = tanpa ERROR',
        rc == 0 and not gates(t), 'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight(
        [shot_pembuka(legend_font='Alegreya Sans')], [pembuka()])
    cek('deklarasi legend_font Sans = ERROR font_legend_inset',
        rc == 2 and 'font_legend_inset' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight(
        [shot_pembuka()], [pembuka()],
        style_extra=dict(font_legend_inset_terkunci=dict(
            on=True, model='sans', font_family='Alegreya Sans')))
    cek('config font legend/inset Sans = ERROR font_legend_inset',
        rc == 2 and 'font_legend_inset' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight([shot_pembuka()], [pembuka()],
        style_extra=dict(lima_level_terkunci=dict(
            on=True, model='lima-level-terkunci-region-final-tactical-apply-region',
            zoom_km=dict(region=2000, tactical=1000, war=350, micro=10),
            inset_parent=dict(region='world', tactical='region',
                              war='tactical', micro='war'))))
    cek('config micro10 lama sebagai terkunci = ERROR lima_level (micro 20 Skipper 2026-12-23 10:33)',
        rc == 2 and 'lima_level' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight([shot_pembuka()], [pembuka()],
        style_extra=dict(regrading_war_micro_terkunci=dict(
            on=True, model='tanpa-regrading-warna-lama',
            acuan=['war', 'micro'],
            level_digrade=['world', 'region', 'tactical'])))
    cek('config model lama tanpa regrading = ERROR regrading_war_micro',
        rc == 2 and 'regrading_war_micro' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight(
        [shot_pembuka(map_grade_style='abu-beige-pucat-lama')], [pembuka()])
    cek('deklarasi map_grade_style lama = ERROR regrading_war_micro',
        rc == 2 and 'regrading_war_micro' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight(
        [shot_pembuka(coklat_rgb=dict(land_region=[242, 208, 145]))],
        [pembuka()])
    cek('deklarasi coklat_rgb coklat1 di luar range = ERROR regrading',
        rc == 2 and 'regrading_war_micro' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    from mapstyle.regrading_war_micro import (MODEL as _rgm, ACUAN as _rga,
        LEVEL_DIGRADE as _rgl, grade_map_image as _gmi)
    from PIL import Image as _Im
    _px = _Im.new('RGB', (4, 4), (228, 217, 189))
    cek('renderer regrading acuan war/micro tidak digrade ulang',
        _rgm == 'grading-base-dosis1-region-tactical-target-war-20261223'
        and _rga == ['war', 'micro']
        and _rgl == ['world', 'region', 'tactical']
        and _gmi(_px, 'war').getpixel((0, 0)) == (228, 217, 189)
        and _gmi(_px, 'micro').getpixel((0, 0)) == (228, 217, 189)
        and _gmi(_px, 'region').getpixel((0, 0))[2] < 189 - 20,
        'model=%s acuan=%s level=%s' % (_rgm, _rga, _rgl))
    rc, t, out = run_preflight([shot_pembuka()], [pembuka()],
        style_extra=dict(sea_region_terkunci=dict(
            on=True, model='sea-region-krem-terang-lama',
            warna_sea_region=[240, 220, 178])))
    cek('config sea krem lama = ERROR sea_region',
        rc == 2 and 'sea_region' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight([shot_pembuka()], [pembuka()],
        style_extra=dict(sea_region_terkunci=dict(
            on=True, model='sea-region-warna-sungai-war',
            warna_sea_region=[212, 197, 164], level=['region'])))
    cek('config sea model sungai-war lama 23:24 = ERROR sea_region',
        rc == 2 and 'sea_region' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight([shot_pembuka()], [pembuka()],
        style_extra=dict(sea_region_terkunci=dict(
            on=True, model='sea-kebiruan-lembut-penuh-region-tactical',
            warna_sea_region=[188, 206, 209], level=['world', 'region', 'tactical'])))
    cek('config sea solid penuh lama 23:40 = ERROR sea_region (wash 23:50)',
        rc == 2 and 'sea_region' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight(
        [shot_pembuka(sea_region_style='sea-region-warna-sungai-war',
                      sea_tactical_style='krem-terang-lama')], [pembuka()])
    cek('deklarasi sea_region_style/sea_tactical_style lama = ERROR sea_region',
        rc == 2 and 'sea_region' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight(
        [shot_pembuka(world_border_oval='oval-globe-robinson')], [pembuka()])
    cek('deklarasi border oval world = ERROR sea_region (Skipper 06:02)',
        rc == 2 and 'sea_region' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight([shot_pembuka()], [pembuka()],
        style_extra=dict(sea_region_terkunci=dict(
            on=True, model='sea-wash-masking-selection-land-mask-base',
            warna_sea_region=[172, 199, 217], opacity_wash=0.75,
            level=['region', 'tactical'], level_world=['world'],
            warna_sea_world=[248, 219, 170])))
    cek('config sea tanpa world_border_oval = ERROR sea_region',
        rc == 2 and 'sea_region' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight(
        [shot_pembuka(touchup_land_sea=1.0)], [pembuka()])
    cek('deklarasi touchup dosis lama 1.0 = ERROR sea_region (Skipper 07:17 dosis naik 1.25)',
        rc == 2 and 'sea_region' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight([shot_pembuka()], [pembuka()],
        style_extra=dict(castle_micro_terkunci=dict(
            on=True, model='kastel-piktorial-3d-menara-berdiri', zoom_micro_km=20)))
    cek('config castle piktorial = ERROR castle_micro',
        rc == 2 and 'castle_micro' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight([shot_pembuka()], [pembuka()],
        style_extra=dict(castle_micro_terkunci=dict(
            on=True, model='denah-datar-tampak-atas-footprint-dinding-menara-persegi-gerbang-blok-atap-jalan', zoom_micro_km=10)))
    cek('config castle denah zoom 10 lama = ERROR castle_micro (zoom micro 20 Skipper 2026-12-23 10:33)',
        rc == 2 and 'castle_micro' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    # Sea wash masking selection land mask base (Skipper 23:56 cara
    # fill paksa salah; konsul Sonnet): selection persis ~land,
    # alpha darat 0, laut terbuka rata-rata 0,75, pooling pantai,
    # median kebiruan lembut; fungsi recolor frame jadi tidak ada.
    import mapstyle.sea_region as _sr_mod
    from mapstyle.sea_region import (MODEL as _srm, OPACITY_WASH_SEA as _sro,
        WARNA_SEA_REGION as _srw, sea_wash_layer as _swl)
    import numpy as _np
    _land = _np.zeros((540, 960), bool); _land[:, 480:] = True
    _img, _alpha, _sea_mask = _swl(_land)
    _open = _sea_mask.copy(); _open[:, 400:] = False
    _median = _np.median(_img[_sea_mask], axis=0)
    cek('sea wash masking selection ~land: darat alpha 0, laut 0,75, pooling, B>R',
        _srm == 'sea-wash-masking-selection-land-mask-base'
        and _srw == (172, 199, 217) and _sro == 0.75
        and float(_alpha[_land].max()) == 0.0
        and abs(float(_alpha[_open].mean()) - 0.75) < 0.01
        and float(_alpha[:, 470:480].mean()) > float(_alpha[:, :80].mean()) + 0.03
        and _median[2] > _median[0]
        and all(abs(float(_median[c]) - (189, 205, 209)[c]) <= 6 for c in range(3))
        and not hasattr(_sr_mod, 'recolor_sea_region')
        and not hasattr(_sr_mod, 'bobot_sea_terang'),
        'model=%s median=%s alpha_open=%.3f' % (_srm, _median, _alpha[_open].mean()))
    rc, t, out = run_preflight([shot_pembuka()], [pembuka()],
        style_extra=dict(sea_region_terkunci=dict(
            on=True, model='sea-kebiruan-lembut-wash-opacity-region-tactical',
            warna_sea_region=[172, 199, 217], opacity_wash=0.75,
            level=['world', 'region', 'tactical'])))
    cek('config sea fill paksa lama = ERROR sea_region (masking selection 23:56)',
        rc == 2 and 'sea_region' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight([shot_pembuka()], [pembuka()],
        style_extra=dict(sea_region_terkunci=dict(
            on=True, model='sea-wash-masking-selection-land-mask-base',
            warna_sea_region=[172, 199, 217], opacity_wash=0.75,
            level=['world', 'region', 'tactical'])))
    cek('config sea world kebiruan lama = ERROR sea_region (world grading micro 00:01)',
        rc == 2 and 'sea_region' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    from mapstyle.sea_region import sea_wash_cfg as _swc, SEA_WORLD_MICRO as _swm
    _wimg, _walpha, _wmask = _swl(_land, _swc(True, level='world'))
    _wmed = _np.median(_wimg[_wmask], axis=0)
    cek('sea world tonality land micro D tidak kebiruan: median ~(245,217,169) B<R',
        _swm['pigmen'] == (248, 219, 170) and _wmed[2] < _wmed[0] - 30
        and all(abs(float(_wmed[c]) - (245, 217, 169)[c]) <= 6 for c in range(3)),
        'median=%s' % (_wmed,))
    from mapstyle.frame_furniture import (judul_atas_region as _jar,
        judul_atas_prolog_epilog as _jpe,
        JUDUL_ATAS_REGION_FORMAT as _jaf, JUDUL_ATAS_REGION_MODEL as _jam,
        JUDUL_ATAS_REGION_POSISI as _jap, JUDUL_ATAS_REGION_SKALA as _jsk,
        JUDUL_ATAS_REGION_Y as _jy, JUDUL_ATAS_REGION_TINGGI as _jtg,
        JUDUL_ATAS_REGION_FONT_PX as _jfp,
        JUDUL_ATAS_REGION_PADDING_X as _jpx, furniture_font as _ff,
        LEGEND_TITLE_FONT_PX as _lt, LEGEND_LABEL_FONT_PX as _ll,
        INSET_TAB_FONT_PX as _it)
    cek('renderer format judul atas skala90 bawah border + prolog/epilog + font legend/inset Alegreya terkunci',
        _jaf == 'Act {babak}. {arc}: {blok} ({tahun})'
        and _jam == 'act-arc-blok-tahun-divider-acanthus-atas-ditinggikan-garis-bawah-center-skala90-bawah-border'
        and _jap == 'center-atas-bawah-border'
        and (_jsk, _jy, _jtg, _jfp, _jpx) == (0.9, 62, 108, 31, 81)
        and _jar(2, 'Baghdad', 'The Fall of Baghdad', 1258)
        == 'Act 2. Baghdad: The Fall of Baghdad (1258)'
        and _jpe('Prologue', 'The World Before', 1251)
        == 'Prologue: The World Before (1251)'
        and _jpe('Epilogue', 'After the Fall', 1264)
        == 'Epilogue: After the Fall (1264)'
        and (_lt, _ll, _it) == (19, 18, 15)
        and _ff(_lt, weight='Bold').getname()[0] == 'Alegreya'
        and _ff(_ll, weight='Medium').getname()[0] == 'Alegreya',
        'format=%s model=%s posisi=%s' % (_jaf, _jam, _jap))
    from mapstyle.frame_furniture import (INSET_PARENT as _ip, INSET_BORDER as _ib,
                                         REGION_LEGEND_W as _rlw,
                                         REGION_LEGEND_TINGGI_ACUAN as _rlt,
                                         legend_rect as _lr)
    cek('renderer inset parent region=world border plakat subtitle legend region 272x112',
        _ip.get('region') == 'world'
        and _ib.get('pattern') == 'plakat-subtitle-radius8-garis-ganda-sepia'
        and _rlw == 272 and _rlt == 112
        and _lr((1560, 80, 1832, 234), level='region') == (1560, 254, 1832, 366)
        and _lr((1560, 80, 1832, 234)) == (1560, 254, 1832, 427),
        'parent=%s border=%s rlw=%s rlt=%s' % (_ip, _ib, _rlw, _rlt))
    from mapstyle.label_hierarki import (tempat_label_laut as _tll,
        LABEL_SEA_PRESISI as _lsp)
    import mapstyle.label_hierarki as _lh
    cek('renderer river presisi sudah direvert (tanpa tempat_label_sungai)',
        not hasattr(_lh, 'tempat_label_sungai')
        and not hasattr(_lh, 'LABEL_RIVER_SEA_PRESISI'), '')
    from PIL import ImageFont as _IF
    _f = _IF.truetype('mapstyle/fonts/Alegreya-Italic-VF.ttf', 18)
    import numpy as _np
    _yy, _xx = _np.mgrid[0:700, 0:1200]
    _land = _yy < 180 + 0.35 * (_xx - 500)
    _sp = _tll((1200, 700), 760, 300, 'PERSIAN GULF', _f, 7, angle=-34,
               aman=(52, 52, 1148, 648), land=_land)
    cek('renderer laut presisi: footprint teks+ombak pindah ke air',
        _lsp['laut_wajib_di_air_bila_mask_ada'] and _sp['darat'] == 0
        and _sp['keluar'] == 0, 'tempat=%s' % (_sp,))

    from mapstyle.label_hierarki import shield_negara as _sn
    from mapstyle.frame_furniture import (LEGEND_TANPA_SHIELD as _lts,
        EVENT_KOTA_RING as _ekr, LEGEND_BORDER as _lb, INSET_BORDER as _ib,
        SUBTITLE_Y_BAWAH as _syb, PARCHMENT as _parch,
        draw_legend_panel as _dlp, draw_inset_panel as _dip)
    _panel = _Image.new('RGB', (340, 220), (232, 222, 198))
    _dlp(_panel, (34, 34, 306, 34), tinggi=143)  # legend plakat subtitle
    _inset = _Image.new('RGB', (340, 220), (232, 222, 198))
    _dip(_inset, (34, 34, 306, 188),
         _Image.new('RGB', (272, 154), (170, 180, 140)))
    _band_px = sum(1 for _x in range(60, 290)
                   if _panel.getpixel((_x, 43)) != _parch)
    cek('renderer shield/legend plakat subtitle: Abbasid hitam polos, Mongol putih polos, legend tanpa shield/ring, border legend+inset sama box subtitle radius8 garis ganda sepia, subtitle y=1029',
        _sn('abbasid', (0, 150, 150)) == ((24, 22, 20), None)
        # Mongol putih polos kontras 252,248,238 (Skipper 2026-12-23
        # "Aku ingin kontras", ATURAN-AKTIF shield negara); krem lama
        # 246,239,222 tertangkap gate BLOK_KREM_PANEL, jangan dikunci lagi
        and _sn('mongol', (90, 160, 90)) == ((252, 248, 238), None)
        and _lts is True and _ekr is None and _syb == 1029
        and _lb.get('pattern') == 'plakat-subtitle-radius8-garis-ganda-sepia' and _lb.get('radius_px') == 8
        and _ib.get('pattern') == 'plakat-subtitle-radius8-garis-ganda-sepia'
        and _panel.getpixel((34, 34)) == (232, 222, 198)
        and _panel.getpixel((170, 54)) != _parch and _band_px > 0
        and abs(_panel.getpixel((170, 54))[0] - 116) < 25
        and abs(_inset.getpixel((34, 34))[0] - 232) < 12
        and abs(_inset.getpixel((170, 34))[0] - 116) < 25
        and _inset.getpixel((170, 110)) == (170, 180, 140),
        'sudut=%s/%s tengah=%s band_px=%s' % (
            _panel.getpixel((34, 34)), _panel.getpixel((305, 177)),
            _panel.getpixel((170, 105)), _band_px))

    # 0a2. batas blok tanpa jeda napas = peringatan jeda_napas (bukan ERROR)
    r = pembuka(); del r['jeda_napas_dtk']
    rc, t, out = run_preflight([shot_pembuka()], [r])
    cek('tanpa jeda_napas_dtk = warn jeda_napas, exit 0',
        rc == 0 and 'jeda_napas' in gates(t, 'warn') and not gates(t),
        'rc=%s %s' % (rc, gates(t, 'warn')))

    # 0a2a. hening jeda napas terkunci 3 dtk (Skipper memilih A klip
    # uji 2 JN4 2026-12-22): menyimpang tanpa alasan = ERROR jeda_napas
    r = pembuka(jeda_napas_dtk=5.0)
    rc, t, out = run_preflight([shot_pembuka()], [r])
    cek('jeda_napas_dtk 5 tanpa alasan = ERROR jeda_napas',
        rc == 2 and 'jeda_napas' in gates(t),
        'rc=%s %s' % (rc, gates(t)))
    r = pembuka(jeda_napas_dtk=5.0,
                alasan_jeda_napas='batas babak besar (fixture)')
    rc, t, out = run_preflight([shot_pembuka()], [r])
    cek('POSITIF jeda_napas_dtk 5 beralasan tercatat = tanpa ERROR',
        rc == 0 and not gates(t), 'rc=%s %s' % (rc, gates(t)))

    # 0a2b. pembeda jeda napas (Skipper 14:41): tanpa quote/judul_babak = warn
    r = pembuka(); del r['quote'], r['judul_babak']
    rc, t, out = run_preflight([shot_pembuka()], [r])
    cek('jeda napas tanpa quote+judul_babak = warn jeda_napas, exit 0',
        rc == 0 and 'jeda_napas' in gates(t, 'warn') and not gates(t),
        'rc=%s %s' % (rc, gates(t, 'warn')))
    r = pembuka(quote='', sumber_quote='',
                alasan_tanpa_quote='tidak ada quote layak (fixture)')
    rc, t, out = run_preflight([shot_pembuka()], [r])
    cek('POSITIF tanpa quote beralasan tercatat = tanpa warn jeda_napas',
        rc == 0 and 'jeda_napas' not in gates(t, 'warn') and not gates(t),
        'rc=%s %s' % (rc, gates(t, 'warn')))
    r = pembuka(); del r['sumber_quote']
    rc, t, out = run_preflight([shot_pembuka()], [r])
    cek('field quote tanpa sumber_quote = ERROR teks_selingan',
        rc == 2 and 'teks_selingan' in gates(t), str(gates(t)))

    # 0a3. hibrida still/keymap: >90 dtk visual_utama=still = warn tanpa_peta
    rc, t, out = run_preflight(
        [shot_pembuka()],
        [pembuka(visual_utama='still'),
         baris('B1-02', 'Still continues.', offset=100, visual_utama='peta')])
    cek('>90 dtk tanpa peta = warn tanpa_peta, exit 0',
        rc == 0 and 'tanpa_peta' in gates(t, 'warn') and not gates(t),
        'rc=%s %s' % (rc, gates(t, 'warn')))

    # 0a4. prinsip inti Skipper 14:45 + ambang 14:47: peta diam >3 dtk warn, >6 dtk wajib alasan
    rc, t, out = run_preflight(
        [shot_pembuka()],
        [pembuka(),
         baris('B1-02', 'The map waits.', offset=10, visual_utama='peta'),
         baris('B1-03', 'Still waiting.', offset=30, visual_utama='still')])
    cek('peta diam >6 dtk tanpa alasan = warn peta_diam, exit 0',
        rc == 0 and 'peta_diam' in gates(t, 'warn') and not gates(t),
        'rc=%s %s' % (rc, gates(t, 'warn')))
    # positif: peta dengan aksi_peta tidak diperingatkan
    rc, t, out = run_preflight(
        [shot_pembuka()],
        [pembuka(),
         baris('B1-02', 'Armies move.', offset=10, visual_utama='peta',
               aksi_peta='pasukan bergerak ke Baghdad'),
         baris('B1-03', 'They arrive.', offset=30, visual_utama='still')])
    cek('POSITIF peta beraksi_peta = tanpa warn peta_diam',
        rc == 0 and 'peta_diam' not in gates(t, 'warn') and not gates(t),
        'rc=%s %s' % (rc, gates(t, 'warn')))
    # positif: peta diam >6 dtk beralasan tercatat = info, bukan warn
    rc, t, out = run_preflight(
        [shot_pembuka()],
        [pembuka(),
         baris('B1-02', 'The map waits.', offset=10, visual_utama='peta',
               alasan_peta_diam='orientasi wilayah baru (fixture)'),
         baris('B1-03', 'Still waiting.', offset=30, visual_utama='still')])
    cek('POSITIF peta diam beralasan_peta_diam = tanpa warn peta_diam',
        rc == 0 and 'peta_diam' not in gates(t, 'warn') and not gates(t),
        'rc=%s %s' % (rc, gates(t, 'warn')))
    # ambang baru 3 dtk: peta diam 4 dtk sudah warn
    rc, t, out = run_preflight(
        [shot_pembuka()],
        [pembuka(),
         baris('B1-02', 'The map waits.', offset=10, visual_utama='peta'),
         baris('B1-03', 'Still waiting.', offset=14, visual_utama='still')])
    cek('peta diam 4 dtk (>3) = warn peta_diam, exit 0',
        rc == 0 and 'peta_diam' in gates(t, 'warn') and not gates(t),
        'rc=%s %s' % (rc, gates(t, 'warn')))
    # positif: peta diam 2 dtk di bawah ambang = bersih
    rc, t, out = run_preflight(
        [shot_pembuka()],
        [pembuka(),
         baris('B1-02', 'The map waits.', offset=10, visual_utama='peta'),
         baris('B1-03', 'Still waiting.', offset=12, visual_utama='still')])
    cek('POSITIF peta diam 2 dtk (<=3) = tanpa warn peta_diam',
        rc == 0 and 'peta_diam' not in gates(t, 'warn') and not gates(t),
        'rc=%s %s' % (rc, gates(t, 'warn')))

    # 0a5. inset keymap region (Skipper 15:20): war/tactical wajib, region tidak
    rc, t, out = run_preflight(
        [shot_pembuka(), shot('B1-02', level='war', war=dict(blocks=[]))],
        [pembuka(), baris('B1-02', 'The armies clash.', offset=10)])
    cek('war tanpa inset_keymap = ERROR inset_keymap',
        rc != 0 and 'inset_keymap' in gates(t),
        'rc=%s %s' % (rc, gates(t, 'warn')))
    rc, t, out = run_preflight(
        [shot_pembuka(), shot('B1-02', level='tactical')],
        [pembuka(), baris('B1-02', 'The siege tightens.', offset=10)])
    cek('tactical tanpa inset_keymap = ERROR inset_keymap',
        rc != 0 and 'inset_keymap' in gates(t),
        'rc=%s %s' % (rc, gates(t, 'warn')))
    rc, t, out = run_preflight(
        [shot_pembuka(), shot('B1-02', level='war', war=dict(blocks=[]))],
        [pembuka(), baris('B1-02', 'The armies clash.', offset=10,
                          inset_keymap='pojok kanan atas, kotak area Baghdad')])
    cek('POSITIF war ber-inset_keymap di shot plan = tanpa warn inset_keymap',
        rc == 0 and 'inset_keymap' not in gates(t, 'warn') and not gates(t),
        'rc=%s %s' % (rc, gates(t, 'warn')))
    rc, t, out = run_preflight(
        [shot_pembuka(), shot('B1-02', level='region')],
        [pembuka(), baris('B1-02', 'The region waits.', offset=10)])
    cek('POSITIF region tanpa inset = tanpa warn inset_keymap (tidak wajib)',
        rc == 0 and 'inset_keymap' not in gates(t, 'warn') and not gates(t),
        'rc=%s %s' % (rc, gates(t, 'warn')))

    # 0a5b. zoom tactical TERKUNCI 1000 km (Skipper 20:36)
    _style_tac = dict(tactical_dari_region=dict(on=True, zoom_km=1000))
    _deg1000 = 1000 / (111.32 * 0.7660444431)  # lat 40
    rc, t, out = run_preflight(
        [shot_pembuka(), shot('B1-02', level='tactical', cam=[30.0, 40.0, 20.0],
                              inset_keymap='pojok kiri bawah')],
        [pembuka(), baris('B1-02', 'The siege tightens.', offset=10)],
        style_extra=_style_tac)
    cek('tactical bukan 1000 km tanpa alasan_zoom = ERROR zoom_tactical',
        rc != 0 and 'zoom_tactical' in gates(t),
        'rc=%s %s' % (rc, gates(t, 'warn')))
    rc, t, out = run_preflight(
        [shot_pembuka(), shot('B1-02', level='tactical', cam=[30.0, 40.0, _deg1000],
                              inset_keymap='pojok kanan atas')],
        [pembuka(), baris('B1-02', 'The siege tightens.', offset=10)],
        style_extra=_style_tac)
    cek('POSITIF tactical 1000 km = tanpa warn zoom_tactical',
        rc == 0 and 'zoom_tactical' not in gates(t, 'warn') and not gates(t),
        'rc=%s %s' % (rc, gates(t, 'warn')))
    rc, t, out = run_preflight(
        [shot_pembuka(), shot('B1-02', level='tactical', cam=[30.0, 40.0, 20.0],
                              inset_keymap='pojok kanan atas',
                              alasan_zoom='dua teater sekaligus (fixture)')],
        [pembuka(), baris('B1-02', 'The siege tightens.', offset=10)],
        style_extra=_style_tac)
    cek('POSITIF tactical bukan 1000 km beralasan_zoom = tanpa warn zoom_tactical',
        rc == 0 and 'zoom_tactical' not in gates(t, 'warn') and not gates(t),
        'rc=%s %s' % (rc, gates(t, 'warn')))

    # 0a5c. region 2000 TERKUNCI + inset tactical kanan atas + banner region
    _style_rt = dict(tactical_dari_region=dict(on=True, zoom_km=1000),
                     region_tactical_terkunci=dict(on=True, zoom_region_km=2000,
                                                   banner_hanya=['tactical', 'war']))
    _deg2000 = 2000 / (111.32 * 0.7660444431)
    rc, t, out = run_preflight(
        [shot_pembuka(), shot('B1-02', level='region', cam=[30.0, 40.0, 20.0])],
        [pembuka(), baris('B1-02', 'The region waits.', offset=10)],
        style_extra=_style_rt)
    cek('region bukan 2000 km tanpa alasan_zoom = ERROR zoom_region',
        rc != 0 and 'zoom_region' in gates(t),
        'rc=%s %s' % (rc, gates(t, 'warn')))
    rc, t, out = run_preflight(
        [shot_pembuka(cam=[30.0, 40.0, _deg2000]), shot('B1-02', level='region', cam=[30.0, 40.0, _deg2000])],
        [pembuka(), baris('B1-02', 'The region waits.', offset=10)],
        style_extra=_style_rt)
    cek('POSITIF region 2000 km = tanpa warn zoom_region',
        rc == 0 and 'zoom_region' not in gates(t, 'warn') and not gates(t),
        'rc=%s %s' % (rc, gates(t, 'warn')))
    rc, t, out = run_preflight(
        [shot_pembuka(), shot('B1-02', level='tactical', cam=[30.0, 40.0, _deg1000],
                              inset_keymap='pojok kiri bawah')],
        [pembuka(), baris('B1-02', 'The siege tightens.', offset=10)],
        style_extra=_style_rt)
    cek('inset tactical bukan kanan atas = ERROR inset_keymap',
        rc != 0 and 'inset_keymap' in gates(t),
        'rc=%s %s' % (rc, gates(t, 'warn')))
    rc, t, out = run_preflight(
        [shot_pembuka(cam=[30.0, 40.0, _deg2000]), shot('B1-02', level='region', cam=[30.0, 40.0, _deg2000],
                              shields=[['Crusaders', 30.0, 40.0, [[1,2,3],[4,5,6]], 'cross']])],
        [pembuka(), baris('B1-02', 'The Crusaders army waits.', offset=10)],
        style_extra=_style_rt)
    cek('banner pasukan di region = ERROR banner_region',
        rc != 0 and 'banner_region' in gates(t),
        'rc=%s %s %s' % (rc, gates(t, 'warn'), gates(t)))
    rc, t, out = run_preflight(
        [shot_pembuka(cam=[30.0, 40.0, _deg2000]), shot('B1-02', level='region', cam=[30.0, 40.0, _deg2000],
                              pins=[['Crusader camp', 30.0, 40.0]])],
        [pembuka(), baris('B1-02', 'The camp waits.', offset=10)],
        style_extra=_style_rt)
    cek('camp di region = ERROR camp_region', rc != 0 and 'camp_region' in gates(t),
        'rc=%s %s' % (rc, gates(t)))
    # 0a5d. micro 20 TERKUNCI (Skipper 2026-12-23 10:33 'Micro ganti 20 km' + 10:34 blok pasukan skala 0,70, menggantikan 10 km 2026-12-22)
    _style_micro = dict(war_micro_terkunci=dict(on=True, zoom_micro_km=20, blok_pasukan_micro_skala=0.7, sungai_micro_terkunci='cannae-lebar-pale-blue-grey-tepi-arsir-khusus-micro', base_micro_terkunci=dict(model='generatif-terrain-landscape-gaya-cannae-sepia-rumput-hatch-pohon-wash-lembut')), landscape=dict(sungai_micro='cannae-lebar-pale-blue-grey-tepi-arsir-khusus-micro', base_micro='generatif-terrain-landscape-gaya-cannae-sepia-rumput-hatch-pohon-wash-lembut'))
    _deg60 = 20 / (111.32 * 0.7660444431)   # nama lama, nilai micro 20 km terkunci 2026-12-23 10:33
    rc, t, out = run_preflight(
        [shot_pembuka(), shot('B1-02', level='micro', cam=[30.0, 40.0, 2.0],
                              inset_keymap='war pojok kanan atas')],
        [pembuka(), baris('B1-02', 'The wings close.', offset=10)],
        style_extra=_style_micro)
    cek('micro bukan 20 km tanpa alasan_zoom = ERROR zoom_micro',
        rc != 0 and 'zoom_micro' in gates(t), 'rc=%s %s' % (rc, gates(t, 'warn')))
    rc, t, out = run_preflight(
        [shot_pembuka(), shot('B1-02', level='micro', cam=[30.0, 40.0, _deg60],
                              inset_keymap='war pojok kanan atas')],
        [pembuka(), baris('B1-02', 'The wings close.', offset=10)],
        style_extra=_style_micro)
    cek('POSITIF micro 20 km + blok skala 0,70 + inset war + sungai Cannae = tanpa ERROR zoom_micro/inset/sungai_micro',
        rc == 0 and 'zoom_micro' not in gates(t, 'warn') and not gates(t),
        'rc=%s %s' % (rc, gates(t, 'warn')))
    rc, t, out = run_preflight(
        [shot_pembuka(), shot('B1-02', level='micro', cam=[30.0, 40.0, _deg60 / 2],
                              inset_keymap='war pojok kanan atas')],
        [pembuka(), baris('B1-02', 'The wings close.', offset=10)],
        style_extra=_style_micro)
    cek('micro 10 km lama tanpa alasan_zoom = ERROR zoom_micro (digantikan 20 km 2026-12-23 10:33)',
        rc != 0 and 'zoom_micro' in gates(t), 'rc=%s %s' % (rc, gates(t, 'warn')))
    rc, t, out = run_preflight(
        [shot_pembuka(), shot('B1-02', level='micro', cam=[30.0, 40.0, _deg60 / 2],
                              inset_keymap='war pojok kanan atas')],
        [pembuka(), baris('B1-02', 'The wings close.', offset=10)],
        style_extra=dict(_style_micro, war_micro_terkunci=dict(
            on=True, zoom_micro_km=10, blok_pasukan_micro_skala=1.0,
            sungai_micro_terkunci='cannae-lebar-pale-blue-grey-tepi-arsir-khusus-micro',
            base_micro_terkunci=dict(model='generatif-terrain-landscape-gaya-cannae-sepia-rumput-hatch-pohon-wash-lembut'))))
    cek('config micro 10 lama + blok skala 1,0 = ERROR zoom_micro (wajib 20 + 0,70)',
        rc != 0 and 'zoom_micro' in gates(t), 'rc=%s %s' % (rc, gates(t, 'warn')))
    _style_sungai_salah = dict(_style_micro, landscape=dict(sungai_micro='garis-biru-tipis', base_micro='generatif-terrain-landscape-gaya-cannae-sepia-rumput-hatch-pohon-wash-lembut'))
    rc, t, out = run_preflight(
        [shot_pembuka(), shot('B1-02', level='micro', cam=[30.0, 40.0, _deg60],
                              inset_keymap='war pojok kanan atas')],
        [pembuka(), baris('B1-02', 'The wings close.', offset=10)],
        style_extra=_style_sungai_salah)
    cek('sungai micro bukan Cannae = ERROR sungai_micro (khusus micro)',
        rc != 0 and 'sungai_micro' in gates(t), 'rc=%s %s' % (rc, gates(t, 'warn')))
    rc, t, out = run_preflight(
        [shot_pembuka(), shot('B1-02', level='micro', cam=[30.0, 40.0, _deg60])],
        [pembuka(), baris('B1-02', 'The wings close.', offset=10)],
        style_extra=_style_micro)
    cek('micro tanpa inset_keymap = ERROR inset_keymap',
        rc != 0 and 'inset_keymap' in gates(t), 'rc=%s %s' % (rc, gates(t, 'warn')))
    # 0a5d1b. base micro TERKUNCI generatif (Skipper 2026-12-22 20:25)
    _style_base_salah = dict(_style_micro, landscape=dict(sungai_micro='cannae-lebar-pale-blue-grey-tepi-arsir-khusus-micro', base_micro='prosedural-code'))
    rc, t, out = run_preflight(
        [shot_pembuka(), shot('B1-02', level='micro', cam=[30.0, 40.0, _deg60],
                              inset_keymap='war pojok kanan atas',
                              base_micro_style='prosedural-code',
                              moving_objects='massa-wash')],
        [pembuka(), baris('B1-02', 'The wings close.', offset=10)],
        style_extra=_style_base_salah)
    cek('base micro bukan generatif / moving massa wash = ERROR base_micro',
        rc != 0 and 'base_micro' in gates(t), 'rc=%s %s' % (rc, gates(t, 'warn')))
    rc, t, out = run_preflight(
        [shot_pembuka(), shot('B1-02', level='micro', cam=[30.0, 40.0, _deg60],
                              inset_keymap='war pojok kanan atas',
                              base_micro_style='generatif-terrain-landscape-gaya-cannae-sepia-rumput-hatch-pohon-wash-lembut',
                              moving_objects='code-bulat-kecil-warna-wash')],
        [pembuka(), baris('B1-02', 'The wings close.', offset=10)],
        style_extra=_style_micro)
    cek('POSITIF base micro generatif + moving code bulat wash = tanpa ERROR base_micro',
        rc == 0 and 'base_micro' not in gates(t, 'warn') and not gates(t),
        'rc=%s %s' % (rc, gates(t, 'warn')))
    # 0a5d1c. base war TERKUNCI generatif style micro (Skipper 2026-12-22 20:32)
    _style_war = dict(war_micro_terkunci=dict(on=True, zoom_war_km=350, zoom_micro_km=20, blok_pasukan_micro_skala=0.7, base_war_terkunci=dict(model='generatif-terrain-landscape-gaya-micro-cannae-sepia-rumput-hatch-pohon-wash-lembut')), landscape=dict(on=True, base_war='generatif-terrain-landscape-gaya-micro-cannae-sepia-rumput-hatch-pohon-wash-lembut'))
    _style_war_salah = dict(_style_war, landscape=dict(on=True, base_war='prosedural-code'))
    rc, t, out = run_preflight(
        [shot_pembuka(), shot('B1-02', level='war', cam=[44.36, 33.31, 4.1],
                              inset_keymap='tactical pojok kanan atas (map asli)',
                              base_war_style='prosedural-code',
                              moving_objects='massa-wash',
                              furniture_war='kompas-inset-putih; inset=skematik')],
        [pembuka(), baris('B1-02', 'The armies close.', offset=10)],
        style_extra=_style_war_salah)
    cek('base war bukan generatif / moving massa wash / furniture putih = ERROR base_war',
        rc != 0 and 'base_war' in gates(t), 'rc=%s %s' % (rc, gates(t, 'warn')))
    rc, t, out = run_preflight(
        [shot_pembuka(), shot('B1-02', level='war', cam=[44.36, 33.31, 4.1],
                              inset_keymap='tactical pojok kanan atas (map asli)',
                              base_war_style='generatif-terrain-landscape-gaya-micro-cannae-sepia-rumput-hatch-pohon-wash-lembut',
                              moving_objects='code-bulat-kecil-warna-wash',
                              furniture_war='kompas-inset-parchment-sepia-bukan-putih; inset=tactical-asli')],
        [pembuka(), baris('B1-02', 'The armies close.', offset=10)],
        style_extra=_style_war)
    cek('POSITIF base war generatif + moving code bulat wash + furniture parchment = tanpa ERROR base_war',
        'base_war' not in gates(t, 'warn'), 'rc=%s %s' % (rc, gates(t, 'warn')))
    # 0a5d1d. movement war/micro (Skipper 2026-12-23 21:35)
    def _shot_gerak(rute):
        return shot('B1-02', level='war', cam=[44.36, 33.31, 4.1],
                    inset_keymap='tactical pojok kanan atas (map asli)',
                    war=dict(site_px_frac=[.47, .46],
                             encirclement=dict(ring='tertutup', sektor=[dict(pihak='Baiju', arah='barat', pos_frac=[[.3, .5]])]),
                             gerak=dict(grup=[dict(pihak='Baiju', rute_frac=rute, mulai=dict(kata='armies'), tiba=6.0,
                                                   catatan='[BELUM VERIFIED] schematic')])))
    rc, t, out = run_preflight([shot_pembuka(), _shot_gerak([[.9, .3]])],
                               [pembuka(), baris('B1-02', 'The armies close.', offset=10)], style_extra=_style_war)
    cek('gerak Baiju masuk dari timur = ERROR gerak',
        rc != 0 and 'gerak' in gates(t), 'rc=%s %s' % (rc, gates(t, 'warn')))
    rc, t, out = run_preflight([shot_pembuka(), _shot_gerak([[.08, .3]])],
                               [pembuka(), baris('B1-02', 'The armies close.', offset=10)], style_extra=_style_war)
    cek('POSITIF gerak Baiju dari barat terikat kata = tanpa ERROR gerak',
        'gerak' not in gates(t), 'rc=%s %s' % (rc, gates(t)))
    # 0a5d2. unit micro TERKUNCI (Skipper 2026-12-22 13:45 "Oke nice. Lock unit")
    rc, t, out = run_preflight(
        [shot_pembuka(), shot('B1-02', level='micro', cam=[30.0, 40.0, _deg60],
                              inset_keymap='war pojok kanan atas',
                              war=dict(blocks=[dict(side='a', banner=True)]))],
        [pembuka(), baris('B1-02', 'The wings close.', offset=10)],
        style_extra=_style_micro)
    cek('blok micro ber-banner = ERROR unit_micro',
        rc != 0 and 'unit_micro' in gates(t), 'rc=%s %s' % (rc, gates(t, 'warn')))
    rc, t, out = run_preflight(
        [shot_pembuka(), shot('B1-02', level='micro', cam=[30.0, 40.0, _deg60],
                              inset_keymap='war pojok kanan atas',
                              war=dict(blocks=[dict(side='a', leader=True),
                                               dict(side='a', leader=True, logo_unit='kuda'),
                                               dict(side='b', leader=True)]))],
        [pembuka(), baris('B1-02', 'The wings close.', offset=10)],
        style_extra=_style_micro)
    cek('leader micro >1 per pihak / leader+logo_unit = ERROR unit_micro',
        rc != 0 and 'unit_micro' in gates(t), 'rc=%s %s' % (rc, gates(t, 'warn')))
    rc, t, out = run_preflight(
        [shot_pembuka(), shot('B1-02', level='micro', cam=[30.0, 40.0, _deg60],
                              inset_keymap='war pojok kanan atas',
                              war=dict(blocks=[dict(side='a', leader=True),
                                               dict(side='a', logo_unit='kuda'),
                                               dict(side='b', leader=True)]))],
        [pembuka(), baris('B1-02', 'The wings close.', offset=10)],
        style_extra=_style_micro)
    cek('POSITIF unit micro terkunci = tanpa ERROR unit_micro',
        rc == 0 and 'unit_micro' not in gates(t, 'warn') and not gates(t),
        'rc=%s %s' % (rc, gates(t, 'warn')))
    rc, t, out = run_preflight(
        [shot_pembuka(), shot('B1-02', level='micro', cam=[30.0, 40.0, _deg60],
                              inset_keymap='war pojok kanan atas',
                              war=dict(blocks=[dict(side='a', leader=True, leader_shield_style='outline'),
                                               dict(side='a', logo_unit='kuda', logo_unit_style='solid'),
                                               dict(side='b', leader=True, leader_shield_style='solid')]))],
        [pembuka(), baris('B1-02', 'The wings close.', offset=10)],
        style_extra=_style_micro)
    cek('logo unit solid / shield leader outline = ERROR unit_micro',
        rc != 0 and 'unit_micro' in gates(t), 'rc=%s %s' % (rc, gates(t, 'warn')))
    rc, t, out = run_preflight(
        [shot_pembuka(), shot('B1-02', level='micro', cam=[30.0, 40.0, _deg60],
                              inset_keymap='war pojok kanan atas',
                              war=dict(blocks=[dict(side='a', leader=True, leader_shield_style='solid'),
                                               dict(side='a', logo_unit='kuda', logo_unit_style='outline'),
                                               dict(side='b', leader=True, leader_shield_style='solid')]))],
        [pembuka(), baris('B1-02', 'The wings close.', offset=10)],
        style_extra=_style_micro)
    cek('POSITIF logo unit outline + shield leader solid = tanpa ERROR unit_micro',
        rc == 0 and 'unit_micro' not in gates(t, 'warn') and not gates(t),
        'rc=%s %s' % (rc, gates(t, 'warn')))

    # 0a5d3. panah micro TERKUNCI gradasi A alpha (Skipper 2026-12-22 13:50 "Kunci")
    rc, t, out = run_preflight(
        [shot_pembuka(), shot('B1-02', level='micro', cam=[30.0, 40.0, _deg60],
                              inset_keymap='war pojok kanan atas',
                              war=dict(blocks=[dict(side='a', arrow=True),
                                               dict(side='b', arrow=True, arrow_tipe='serang',
                                                    arrow_style='padat')]))],
        [pembuka(), baris('B1-02', 'The wings close.', offset=10)],
        style_extra=_style_micro)
    cek('panah micro tanpa deklarasi / gaya padat = ERROR panah_micro',
        rc != 0 and 'panah_micro' in gates(t), 'rc=%s %s' % (rc, gates(t, 'warn')))
    rc, t, out = run_preflight(
        [shot_pembuka(), shot('B1-02', level='micro', cam=[30.0, 40.0, _deg60],
                              inset_keymap='war pojok kanan atas',
                              war=dict(blocks=[dict(side='a', arrow=True, arrow_tipe='flank',
                                                    arrow_style='gradasi-alpha-A'),
                                               dict(side='b', arrow=True, arrow_tipe='rout',
                                                    arrow_style='gradasi-alpha-A')]))],
        [pembuka(), baris('B1-02', 'The wings close.', offset=10)],
        style_extra=_style_micro)
    cek('POSITIF panah micro gradasi-alpha-A 5 tipe = tanpa ERROR panah_micro',
        rc == 0 and 'panah_micro' not in gates(t, 'warn') and not gates(t),
        'rc=%s %s' % (rc, gates(t, 'warn')))

    # 0a5e. transisi region->tactical TERKUNCI zoom saja (Skipper memilih C klip uji 1 2026-12-22)
    _style_tr = dict(tactical_dari_region=dict(on=True, zoom_km=1000),
                     region_tactical_terkunci=dict(on=True, zoom_region_km=2000,
                                                   transisi_region_tactical='zoom-saja',
                                                   transisi_region_tactical_dtk=0.8))
    rc, t, out = run_preflight(
        [shot_pembuka(cam=[30.0, 40.0, _deg2000]),
         shot('B1-02', level='tactical', cam=[30.0, 40.0, _deg1000],
              inset_keymap='pojok kanan atas')],
        [pembuka(), baris('B1-02', 'The demand arrives.', offset=10)],
        style_extra=_style_tr)
    cek('region->tactical tanpa deklarasi zoom-saja = ERROR transisi_region_tactical',
        rc != 0 and 'transisi_region_tactical' in gates(t),
        'rc=%s %s' % (rc, gates(t, 'warn')))
    rc, t, out = run_preflight(
        [shot_pembuka(cam=[30.0, 40.0, _deg2000]),
         shot('B1-02', level='tactical', cam=[30.0, 40.0, _deg1000],
              inset_keymap='pojok kanan atas',
              transisi_dari_sebelumnya='zoom-saja', transisi_durasi_dtk=0.8)],
        [pembuka(), baris('B1-02', 'The demand arrives.', offset=10)],
        style_extra=_style_tr)
    cek('POSITIF region->tactical zoom-saja = tanpa ERROR transisi',
        rc == 0 and 'transisi_region_tactical' not in gates(t, 'warn') and not gates(t),
        'rc=%s %s' % (rc, gates(t, 'warn')))

    # hierarki label negara/vassal + data kota resmi
    sys.path.insert(0, os.path.join(HERE, '..')); sys.path.insert(0, os.path.join(HERE, '..', 'mapstyle'))
    from mapstyle.label_hierarki import peringkat_label_negara as _pln, skala_font as _sf, skala_simbol as _ss
    cek('hierarki label: negara aktif < vassal aktif < negara tetangga < vassal tetangga',
        [_pln(True, 'Kingdom of France', 'Kingdom of France'),
         _pln(True, 'Kingdom of France', 'County of Champagne'),
         _pln(False, 'Holy Roman Empire', 'Holy Roman Empire'),
         _pln(False, 'Kingdom of France', 'County of Toulouse')] == [0, 1, 2, 3], '')
    cek('proporsi region/tactical terkunci font kota kecil + sungai tactical',
        abs(_sf('region', 'kota_kecil') - 2.1458) < 1e-9
        and abs(_sf('tactical', 'kota_kecil') - 2.475) < 1e-9
        and abs(_sf('tactical', 'sungai') - 1.625) < 1e-9
        and abs(_ss('region', 'kota_utama') - 1.426) < 1e-9, '')
    from mapstyle.kota_region import kota_tambahan as _kt
    _reg = _kt(2, (-12, 43, 16, 54), level_peta='region')
    _tac = _kt(2, (-5, 46, 9, 52), level_peta='tactical')
    cek('data kota resmi region tersebar + tactical penuh France',
        len(_reg) >= 11 and len(_tac) >= 19
        and any(c[0] == 'Venice' for c in _reg)
        and any(c[0] == 'Strasbourg' for c in _tac), '%s %s' % (len(_reg), len(_tac)))

    # 0a6. peristiwa kota penting sama >5 km = warn peristiwa_kota (Baghdad dua titik)
    _style_kota = dict(cities=[['Baghdad', 44.36, 33.31]],
                       city_priority=dict(penting=['Baghdad']))
    rc, t, out = run_preflight(
        [shot_pembuka(pins=[['Baghdad 1258', 44.90, 33.00, [168, 52, 38], 'r']])],
        [pembuka()], style_extra=_style_kota)
    cek('peristiwa Baghdad 61 km dari kota = warn peristiwa_kota, exit 0',
        rc == 0 and 'peristiwa_kota' in gates(t, 'warn') and not gates(t),
        'rc=%s %s %s' % (rc, gates(t, 'warn'), out[-300:]))
    rc, t, out = run_preflight(
        [shot_pembuka(pins=[['Baghdad 1258', 44.36, 33.31, [168, 52, 38], 'r']])],
        [pembuka()], style_extra=_style_kota)
    cek('POSITIF peristiwa Baghdad di koordinat kota = tanpa warn peristiwa_kota',
        rc == 0 and 'peristiwa_kota' not in gates(t, 'warn') and not gates(t),
        'rc=%s %s' % (rc, gates(t, 'warn')))

    # 0b. positif panel terikat kata kunci tepat waktu
    rc, t, out = run_preflight(
        [shot_pembuka(),
         shot('B1-02', panel='still', panel_kata_kunci='Rum',
              panel_start_dtk=2.0, panel_kata_kunci_dtk=2.5)],
        [pembuka(), baris('B1-02', 'The Rum sultan waits.', offset=10,
                          still=dict(jenis='panel', file='still/B1-01.jpg'))])
    cek('POSITIF panel kata utuh + jeda 0,5 dtk exit 0',
        rc == 0 and not gates(t), 'rc=%s %s' % (rc, gates(t)))

    # 1. selingan sah tanpa file still = still_file ERROR
    rc, t, out = run_preflight([shot_pembuka()], [pembuka()], still_files=())
    cek('selingan tanpa file still = still_file ERROR',
        rc == 2 and 'still_file' in gates(t), str(gates(t)))

    # 2. selingan war aksi cerita 2.5 dtk sesudah kontak = sah
    rc, t, out = run_preflight(
        [shot('B1-01', level='war', war=dict(blocks=[]), aksi_cerita='kota-jatuh',
              fullscreen_dur=2.5, fullscreen_start=5.0, kontak_selesai_dtk=4.0,
              panel='still', panel_kata_kunci='Baghdad', panel_start_dtk=1.0,
              panel_kata_kunci_dtk=1.0, fullscreen_still='still/B1-01.jpg')],
        [pembuka()])
    cek('selingan war aksi <=3dtk sesudah kontak tidak error fullscreen',
        'fullscreen' not in gates(t) and 'aksi_cerita' not in gates(t),
        str(gates(t)))

    # 2b. selingan war mulai sebelum kontak selesai = ERROR
    rc, t, out = run_preflight(
        [shot('B1-01', level='war', war=dict(blocks=[]), aksi_cerita='kota-jatuh',
              fullscreen_dur=2.5, fullscreen_start=2.0, kontak_selesai_dtk=4.0,
              fullscreen_still='still/B1-01.jpg')],
        [pembuka()])
    cek('selingan war sebelum kontak selesai = ERROR fullscreen',
        rc == 2 and 'fullscreen' in gates(t), str(gates(t)))

    # 3. selingan war 3.5 dtk + tanpa aksi_cerita = ERROR
    rc, t, out = run_preflight(
        [shot('B1-01', level='war', war=dict(blocks=[]), fullscreen_dur=3.5,
              fullscreen_start=5.0, fullscreen_still='still/B1-01.jpg')],
        [pembuka()])
    cek('selingan war >3dtk/tanpa aksi = ERROR fullscreen+aksi_cerita',
        rc == 2 and 'fullscreen' in gates(t) and 'aksi_cerita' in gates(t),
        str(gates(t)))

    # 4. shield tokoh tanpa aksi = ERROR shield_kind
    rc, t, out = run_preflight(
        [shot_pembuka(shields=[['Hulagu', 44.0, 33.0]])],
        [pembuka(teks='Hulagu waits in the camp.')])
    cek('shield tokoh tanpa aksi = ERROR', 'shield_kind' in gates(t), str(gates(t)))

    # 5. landscape war dimatikan = ERROR
    rc, t, out = run_preflight(
        [shot_pembuka(level='war', war=dict(blocks=[]), no_landscape=True)],
        [pembuka(teks='The armies meet.')])
    cek('war tanpa landscape = ERROR', 'landscape' in gates(t), str(gates(t)))

    # 6. skema: tanpa episode/babak/still enum + teks_selingan kosong = ERROR
    r = pembuka()
    del r['episode'], r['babak'], r['teks_selingan']
    r['still'] = dict(jenis='aneh', file=None)
    rc, t, out = run_preflight([shot_pembuka()], [r])
    cek('skema shot plan + teks_selingan = ERROR',
        'shotplan_skema' in gates(t) and 'teks_selingan' in gates(t),
        str(gates(t)))

    # 7. label periode anakronis terverifikasi di caption = ERROR
    rc, t, out = run_preflight(
        [shot_pembuka(caption='Yuan Dynasty')],
        [pembuka(teks='The khan orders the campaign.')])
    cek('label Yuan 1258 = ERROR label_periode',
        'label_periode' in gates(t), str(gates(t)))

    # 8. jeda still >90 dtk tanpa alasan = ERROR; dengan alasan = info
    rows = [pembuka(),
            baris('B1-02', 'Two.', offset=200, alasan_jeda_still='napas-sengaja',
                  still=dict(jenis='panel', file='still/B1-01.jpg'))]
    shots = [shot_pembuka(),
             shot('B1-02', panel='still', panel_kata_kunci='Two',
                  panel_start_dtk=0.5, panel_kata_kunci_dtk=0.5)]
    rc, t, out = run_preflight(shots, rows)
    cek('jeda >90dtk beralasan = info, bukan error',
        'jeda_still' not in gates(t) and 'jeda_still' in gates(t, 'info'),
        str(gates(t)))
    rows[1] = baris('B1-02', 'Two.', offset=200,
                    still=dict(jenis='panel', file='still/B1-01.jpg'))
    rc, t, out = run_preflight(shots, rows)
    cek('jeda >90dtk tanpa alasan = ERROR', 'jeda_still' in gates(t), str(gates(t)))

    # 8b. jeda 55 dtk = warn (>45), bukan diam, bukan error
    rows = [pembuka(),
            baris('B1-02', 'Two.', offset=55,
                  still=dict(jenis='panel', file='still/B1-01.jpg'))]
    rc, t, out = run_preflight(shots, rows)
    cek('jeda 55dtk = warn jeda_still (>45)',
        'jeda_still' in gates(t, 'warn') and 'jeda_still' not in gates(t),
        str([(x['gate'], x['severity']) for x in t]))

    # 9. panel kata kunci tidak ada di VO = ERROR; belum diikat = warn
    rc, t, out = run_preflight(
        [shot_pembuka(),
         shot('B1-02', panel='still', panel_kata_kunci='Samarkand',
              panel_start_dtk=1.0, panel_kata_kunci_dtk=1.0)],
        [pembuka(), baris('B1-02', 'Baghdad falls.', offset=10,
                          still=dict(jenis='panel', file='still/B1-01.jpg'))])
    cek('kata kunci panel tidak di VO = ERROR',
        'panel_kata_kunci' in gates(t), str(gates(t)))
    rc, t, out = run_preflight(
        [shot_pembuka(), shot('B1-02', panel='still')],
        [pembuka(), baris('B1-02', 'Baghdad falls.', offset=10,
                          still=dict(jenis='panel', file='still/B1-01.jpg'))])
    cek('panel belum terikat kata kunci = warn',
        'panel_kata_kunci' in gates(t, 'warn')
        and 'panel_kata_kunci' not in gates(t), str(gates(t)))

    # 9b. kata kunci substring saja (Rum di forum) = ERROR kata utuh
    rc, t, out = run_preflight(
        [shot_pembuka(),
         shot('B1-02', panel='still', panel_kata_kunci='Rum',
              panel_start_dtk=1.0, panel_kata_kunci_dtk=1.0)],
        [pembuka(), baris('B1-02', 'They gather in the forum.', offset=10,
                          still=dict(jenis='panel', file='still/B1-01.jpg'))])
    cek('kata kunci substring Rum/forum = ERROR',
        'panel_kata_kunci' in gates(t), str(gates(t)))

    # 9c. panel tiba 9,5 dtk sesudah kata kunci = ERROR jeda >1
    rc, t, out = run_preflight(
        [shot_pembuka(),
         shot('B1-02', panel='still', panel_kata_kunci='Baghdad',
              panel_start_dtk=10.5, panel_kata_kunci_dtk=1.0)],
        [pembuka(), baris('B1-02', 'Baghdad falls.', offset=10, dur=20,
                          still=dict(jenis='panel', file='still/B1-01.jpg'))])
    cek('panel jeda 9,5dtk dari kata kunci = ERROR',
        'panel_kata_kunci' in gates(t), str(gates(t)))

    # 9d. kata kunci ada, panel_kata_kunci_dtk hilang = ERROR
    rc, t, out = run_preflight(
        [shot_pembuka(),
         shot('B1-02', panel='still', panel_kata_kunci='Baghdad',
              panel_start_dtk=1.0)],
        [pembuka(), baris('B1-02', 'Baghdad falls.', offset=10,
                          still=dict(jenis='panel', file='still/B1-01.jpg'))])
    cek('panel_kata_kunci_dtk hilang = ERROR',
        'panel_kata_kunci' in gates(t), str(gates(t)))

    # 9e. field panel_* hanya di plan = ERROR (sumber tunggal data-shot)
    rc, t, out = run_preflight(
        [shot_pembuka(), shot('B1-02', panel='still')],
        [pembuka(), baris('B1-02', 'Baghdad falls.', offset=10,
                          panel_kata_kunci='Baghdad', panel_start_dtk=1.0,
                          panel_kata_kunci_dtk=1.0,
                          still=dict(jenis='panel', file='still/B1-01.jpg'))])
    cek('panel_* hanya di plan = ERROR',
        'panel_kata_kunci' in gates(t), str(gates(t)))

    # 10. exception gate tidak ditelan: data-shot rusak ep2 = ERROR exit 2
    rc, t, out = run_preflight([shot_pembuka()], [pembuka()],
                               rusak_data_shot=True)
    cek('exception gate ep2 = ERROR preflight_error exit 2',
        rc == 2 and 'preflight_error' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    # ep1 legacy: exception = warn tercatat, bukan error gate itu
    rc, t, out = run_preflight([shot_pembuka()], [pembuka()], episode=1,
                               rusak_data_shot=True)
    cek('exception gate ep1 = warn tercatat',
        'preflight_error' in gates(t, 'warn')
        and 'preflight_error' not in gates(t), str(gates(t)))

    # 11. blok tanpa config (termasuk >21) = ERROR, juga tanpa --blocks
    rc, t, out = run_preflight(
        [shot_pembuka('B22-01')], [pembuka('B22-01')],
        blocks='', config_blocks=(1,), still_files=('still/B22-01.jpg',))
    cek('blok 22 tanpa config = ERROR config_hilang',
        rc == 2 and 'config_hilang' in gates(t), 'rc=%s %s' % (rc, gates(t)))

    # 12. shot pertama blok tanpa selingan = ERROR
    rc, t, out = run_preflight(
        [shot('B1-01')],
        [baris('B1-01', 'Baghdad falls.', teks_selingan='Baghdad, 1258')])
    cek('pembuka blok tanpa selingan = ERROR teks_selingan',
        rc == 2 and 'teks_selingan' in gates(t), str(gates(t)))

    # 13. quote segala bentuk kutip tanpa sumber = ERROR
    for q in ('"We came."', '“We came.”', "'We came.'", '‘We came.’',
              '«We came.»'):
        rc, t, out = run_preflight(
            [shot_pembuka()], [pembuka(teks_selingan=q, quote='',
                                       sumber_quote='')])
        cek('quote %s tanpa sumber = ERROR' % q[:1],
            'teks_selingan' in gates(t), str(gates(t)))
    rc, t, out = run_preflight(
        [shot_pembuka()],
        [pembuka(teks_selingan='‘We came.’', quote='',
                 sumber_quote='',
                 teks_selingan_sumber='sumber terverifikasi (fixture)')])
    cek('POSITIF quote bersumber exit 0', rc == 0 and not gates(t),
        'rc=%s %s' % (rc, gates(t)))

    # 14. plan kosong = ERROR
    rc, t, out = run_preflight([], [], blocks='')
    cek('plan kosong = ERROR plan_kosong exit 2',
        rc == 2 and 'plan_kosong' in gates(t), 'rc=%s %s' % (rc, gates(t)))

    # 15. offset_global_dtk hilang = ERROR
    r = pembuka()
    del r['offset_global_dtk']
    rc, t, out = run_preflight([shot_pembuka()], [r])
    cek('offset_global_dtk hilang = ERROR',
        rc == 2 and 'shotplan_skema' in gates(t), str(gates(t)))

    # 15b. encirclement pengepungan (vonis Skipper 2026-12-21: blok tidak encircled)
    def siege_shot(enc=None, blocks=None):  # baris pembuka war wajib aksi_cerita
        war = dict(site=dict(name='Kota', lon=30.0, lat=40.0),
                   blocks=blocks if blocks is not None else [
                       dict(side='a', kind='army', lon=29.9, lat=40.1),
                       dict(side='a', kind='army', lon=30.1, lat=40.0),
                       dict(side='a', kind='army', lon=30.0, lat=39.9),
                       dict(side='a', kind='army', lon=29.9, lat=40.0)])
        if enc is not None:
            war['encirclement'] = enc
        return shot_pembuka(level='war', siege=True, war=war, fullscreen_dur=2.5, inset_keymap='pojok kanan atas')
    rc, t, out = run_preflight([siege_shot()], [pembuka(aksi_cerita='kota-jatuh')])
    cek('siege tanpa deklarasi encirclement = ERROR',
        rc == 2 and 'encirclement' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight(
        [siege_shot(enc=dict(ring='tertutup'),
                    blocks=[dict(side='a', kind='army', lon=29.9, lat=40.1),
                            dict(side='a', kind='army', lon=29.92, lat=40.08),
                            dict(side='a', kind='army', lon=29.95, lat=40.05)])],
        [pembuka(aksi_cerita='kota-jatuh')])
    cek('klaim tertutup tapi blok satu sisi = ERROR encirclement',
        rc == 2 and 'encirclement' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight([siege_shot(enc=dict(ring='celah'))], [pembuka(aksi_cerita='kota-jatuh')])
    cek('celah tanpa alasan = ERROR encirclement',
        rc == 2 and 'encirclement' in gates(t), 'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight([siege_shot(enc=dict(ring='tertutup'))], [pembuka(aksi_cerita='kota-jatuh')])
    cek('POSITIF ring tertutup 4 sektor exit 0', rc == 0 and not gates(t),
        'rc=%s %s' % (rc, gates(t)))
    rc, t, out = run_preflight(
        [siege_shot(enc=dict(ring='celah', alasan_celah='sisi laut dijaga armada'))],
        [pembuka(aksi_cerita='kota-jatuh')])
    cek('POSITIF celah beralasan exit 0', rc == 0 and not gates(t),
        'rc=%s %s' % (rc, gates(t)))

    # 15b. prolog blok 0 (kontrak beat 2026-12-24): P tanpa config =
    # ERROR config_hilang bagian prolog, laporan prolog sendiri, dan
    # blok_nomor 0 tidak hilang karena falsy Python
    def baris_p(kode='P01', **kw):
        r = dict(kode=kode, teks='Baghdad, 1258.', tahun_layar='1258',
                 offset_global_dtk=0.0, vo=dict(durasi_dtk=10.0), episode=2,
                 babak='PROLOG', blok=0,
                 still=dict(jenis='selingan', file='still/P01.jpg'),
                 teks_selingan='Baghdad, 1258',
                 quote='We came from the east.',
                 sumber_quote='sumber terverifikasi (fixture)',
                 judul_babak='PROLOG', jeda_napas_dtk=3.0)
        r.update(kw)
        return r

    def beat_sah():
        return dict(baris=[dict(
            kode='P01', vo_ref='P01', vo_sha='fixture', n_kata=4, beats=[
                dict(id='P02a', kata=[1, 2], visual='world',
                     peran_peta='orientasi', inset=False,
                     api=dict(nyala=['baghdad']),
                     b1=dict(buka=['janji-1'], jawab=[]), pukulan=False,
                     transisi=dict(jenis='cut', alasan=''),
                     aset=None, status_aset=None),
                dict(id='P02b', kata=[3, 4], visual='still',
                     peran_peta='', inset=False, api=dict(nyala=[]),
                     b1=dict(buka=[], jawab=['janji-1']), pukulan=False,
                     transisi=dict(jenis='cut-ke-gerak', alasan=''),
                     aset='still/P01.jpg', status_aset='terverifikasi')])])

    rc, t, out = run_preflight(
        [], [baris_p()], blocks='0', config_blocks=(),
        plan_blok=[dict(blok_nomor=0, babak='PROLOG')])
    cek('prolog P tanpa config+data beat = ERROR, laporan prolog sendiri',
        rc == 2 and 'config_hilang' in gates(t)
        and 'prolog_data' in gates(t)
        and any(x.get('bagian') == 'prolog' for x in t)
        and 'prolog (blok 0)' in out
        and not any('tanpa baris/shot pembuka' in x['msg'] for x in t),
        'rc=%s %s %s' % (rc, gates(t), out[-400:]))
    rc, t, out = run_preflight(
        [], [baris_p()], blocks='0', config_blocks=(),
        plan_blok=[dict(blok_nomor=0, babak='PROLOG')],
        prolog_doc=beat_sah())
    cek('POSITIF beat prolog sah = tanpa warn beat* (config tetap ERROR)',
        rc == 2 and 'config_hilang' in gates(t)
        and not {g for g in gates(t, 'warn') if g.startswith('beat')},
        'rc=%s warn=%s' % (rc, gates(t, 'warn')))
    rusak = beat_sah()
    b0, b1 = rusak['baris'][0]['beats']
    b0.update(peran_peta='', api=dict(nyala=[]),
              b1=dict(buka=['janji-x'], jawab=[]))
    b1.update(kata=[4, 4], inset=True, aset=None, status_aset='belum-ada',
              transisi=dict(jenis='crossfade', alasan=''),
              b1=dict(buka=[], jawab=[]))
    rc, t, out = run_preflight(
        [], [baris_p()], blocks='0', config_blocks=(),
        plan_blok=[dict(blok_nomor=0, babak='PROLOG')],
        prolog_doc=rusak)
    _warn_beat = {g for g in gates(t, 'warn') if g.startswith('beat')}
    cek('beat rusak = WARN beat/peran/inset/transisi/api/b1/aset, bukan ERROR',
        {'beat', 'beat_peran_peta', 'beat_inset', 'beat_transisi',
         'beat_api', 'beat_b1', 'beat_aset'} <= _warn_beat
        and not {g for g in gates(t) if g.startswith('beat')},
        'warn=%s error=%s' % (_warn_beat, gates(t)))

    # aturan uji prolog 2026-12-24: kamera, base zoom, inset, B1 rencana
    def beat_kamera(rusak):
        d = beat_sah()
        b0, b1 = d['baris'][0]['beats']
        kam = dict(gerak='zoom-in', bingkai_dari=[960, 540, 1.0],
                   bingkai_ke=[1200, 400, 2.0], base='3840')
        b0.update(peran_peta='fullscreen', kamera=dict(kam))
        b1.update(visual='world', peran_peta='fullscreen', aset=None,
                  status_aset=None, api=dict(nyala=['delhi']),
                  transisi=dict(jenis='tanpa', alasan='peta menyambung'),
                  kamera=dict(gerak='zoom-out', bingkai_dari=[1200, 400, 2.0],
                              bingkai_ke=[960, 540, 1.0], base='3840'))
        if rusak:
            b0['kamera'].update(gerak='zoom-in lalu zoom-out')
            b0['kamera'].pop('base')
            b1['kamera'].update(bingkai_dari=[700, 300, 2.0])
        return d

    baru = {'beat_kamera_ganda', 'beat_kamera_lompat', 'beat_base_zoom'}
    for rusak_, harap in ((False, set()), (True, baru)):
        rc, t, out = run_preflight(
            [], [baris_p()], blocks='0', config_blocks=(),
            plan_blok=[dict(blok_nomor=0, babak='PROLOG')],
            prolog_doc=beat_kamera(rusak_))
        cek('kamera prolog %s' % ('rusak = 3 WARN' if rusak_ else 'sah = bersih'),
            baru & set(gates(t, 'warn')) == harap
            and not baru & set(gates(t)), 'warn=%s' % gates(t, 'warn'))
    for bingkai, harap in (([985, 330, 290], False), (None, True)):
        d = beat_sah()
        d['baris'][0]['beats'][1].update(
            visual='data-sheet', tampilan='fullscreen',
            inset=dict(induk='world', pin='tunis', bingkai=bingkai))
        rc, t, out = run_preflight(
            [], [baris_p()], blocks='0', config_blocks=(),
            plan_blok=[dict(blok_nomor=0, babak='PROLOG')], prolog_doc=d)
        cek('inset data sheet bingkai=%s' % bool(bingkai),
            ('beat_inset_kecil' in gates(t, 'warn')) == harap,
            'warn=%s' % gates(t, 'warn'))
    for rencana, harap in (('Blok 2', False), ('nanti', True)):
        d = beat_sah()
        d['baris'][0]['beats'][1]['b1'] = dict(buka=[], jawab=[])
        d['pertanyaan'] = [dict(id='janji-1', dibuka_di='P02a',
                                dijawab_di=None, dijawab_rencana=rencana,
                                alasan_terbuka='dibayar nanti')]
        rc, t, out = run_preflight(
            [], [baris_p()], blocks='0', config_blocks=(),
            plan_blok=[dict(blok_nomor=0, babak='PROLOG')], prolog_doc=d)
        cek('B1 terbuka dengan rencana %s' % rencana,
            ('beat_b1' in gates(t, 'warn')) == harap,
            'warn=%s' % gates(t, 'warn'))

    # 16. cek_qc_log: GAGAL + log hilang --final = exit 2; sah = exit 0
    d = tempfile.mkdtemp(prefix='qc-log-')
    try:
        json.dump([dict(still='a.jpg', qc_glif='GAGAL', qc_wajah_bernama='LOLOS',
                        qc_anakronisme='LOLOS')], open(os.path.join(d, 'qc.json'), 'w'))
        p = subprocess.run([sys.executable, os.path.join(HERE, 'cek_qc_log.py'),
                            '--qc-ledger', os.path.join(d, 'qc.json'),
                            '--log-usage', os.path.join(d, 'log-usage.md'), '--final'],
                           capture_output=True, text=True)
        cek('qc GAGAL + log hilang --final = exit 2', p.returncode == 2, p.stdout)
        json.dump([dict(still='a.jpg', qc_glif='LOLOS', qc_wajah_bernama='LOLOS',
                        qc_anakronisme='LOLOS')], open(os.path.join(d, 'qc.json'), 'w'))
        open(os.path.join(d, 'log-usage.md'), 'w').write(
            '2026-12-21 generate a.jpg ok; attempt 1 gagal, ulang berhasil\n')
        p = subprocess.run([sys.executable, os.path.join(HERE, 'cek_qc_log.py'),
                            '--qc-ledger', os.path.join(d, 'qc.json'),
                            '--log-usage', os.path.join(d, 'log-usage.md'), '--final'],
                           capture_output=True, text=True)
        cek('qc LOLOS + log ada --final = exit 0', p.returncode == 0, p.stdout)
    finally:
        shutil.rmtree(d, ignore_errors=True)

    print('test_gate_ep2:', 'PASS' if not gagal else 'FAIL %s' % gagal)
    sys.exit(1 if gagal else 0)


if __name__ == '__main__':
    main()
