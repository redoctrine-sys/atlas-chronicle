#!/usr/bin/env python3
"""test_cut_scene_uji.py - unit gate aturan UJI cut/scene
(vonis Skipper 2026-12-23 11:48 "Ikuti saran opus").

Kontrol positif: shot sah = tanpa temuan. Negatif: tiap aturan
uji (beat still/panel >5 dtk, shot >9 dtk <3 beat, panel di
bawah durasi minimal, panel melintasi zoom, tactical->war bukan
cut bersih, caption kilas balik hilang, peta diam >3 dtk /
>6 dtk tanpa alasan)
tertangkap sebagai WARN saja, tidak pernah error. Pola baru
cek_aturan_aktif (banner war, micro 10, HARD H3, angka
bergantian, JN4 ringkasan-dulu) diuji positif+negatif.

Jalankan: python tools/test_cut_scene_uji.py (dari engine-block/)
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ENG = os.path.normpath(os.path.join(HERE, '..'))
ROOT = os.path.normpath(os.path.join(ENG, '..', '..', '..'))
sys.path.insert(0, ENG)
from mapstyle.cut_scene_uji import cek_cut_scene_uji, DEFAULT_UJI
from mapstyle.pixel_qc import cek_cut_scene_uji_metadata

_spec = importlib.util.spec_from_file_location(
    'cek_aturan_aktif', os.path.join(ROOT, 'tools', 'cek_aturan_aktif.py'))
cek_aktif = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cek_aktif)

GAGAL = []


def cek(nama, kond, info=''):
    print(('PASS' if kond else 'FAIL'), nama, info if not kond else '')
    if not kond:
        GAGAL.append(nama)


def gates(shots, cfg=None):
    t = cek_cut_scene_uji(shots, cfg)
    assert all(x['severity'] == 'warn' for x in t), t
    return {x['gate'] for x in t}


def shot(kode='B4-01', **kw):
    s = dict(kode=kode, level='region', visual_utama='peta',
             durasi_shot_dtk=8.0, beats=[0.5, 3.0, 6.0])
    s.update(kw)
    return s


# --- kontrol positif -------------------------------------------------
cek('POSITIF shot sah tanpa temuan', gates([shot()]) == set())
cek('POSITIF still beat rapat + panel T3 cukup',
    gates([shot(visual_utama='still/keymap', panel_jenis='T3',
                panel_start_dtk=1.0, panel_end_dtk=5.0,
                beats=[0.5, 3.0, 6.0])]) == set())
cek('POSITIF tactical->war cut-bersih',
    gates([shot('B4-03', level='tactical'),
           shot('B4-05', level='war',
                transisi_dari_sebelumnya='cut-bersih')]) == set())
cek('POSITIF panel melintasi cut bersih boleh',
    gates([shot(panel_jenis='A3', panel_durasi_dtk=4.5,
                panel_lintas='cut-bersih')]) == set())
cek('POSITIF kilas balik ber-caption',
    gates([shot(kilas_balik=True,
                caption_kilas_balik='before the siege')]) == set())
cek('POSITIF peta diam 3 dtk persis',
    gates([shot(peta_diam_dtk=3.0)]) == set())
cek('POSITIF peta diam >6 dtk beralasan',
    gates([shot(peta_diam_dtk=7.0,
                alasan_peta_diam='napas disengaja')]) == set())
cek('POSITIF beralasan tetapi ber-aksi bukan peta diam',
    gates([shot(durasi_shot_dtk=5.0, aksi_peta='pasukan bergerak',
                alasan_peta_diam='action tetap label')]) == set())
cek('POSITIF hold intim beralasan 6,5 dtk',
    gates([shot(visual_utama='still', durasi_shot_dtk=6.5, beats=[],
                alasan_hold_intim='orang biasa intim')]) == set())

# --- negatif per aturan ----------------------------------------------
cek('beat still jarak >5 dtk = warn',
    'beat_jarak_still_panel' in gates(
        [shot(visual_utama='still', durasi_shot_dtk=11.0,
              beats=[1.0, 9.0])]))
cek('still >5 dtk beats belum dinyatakan = warn',
    'beat_jarak_still_panel' in gates(
        [shot(visual_utama='still/keymap', durasi_shot_dtk=9.8,
              beats=None)]))
cek('label pop tanpa kata bukan beat (R3)',
    'beat_jarak_still_panel' in gates(
        [shot(visual_utama='panel', durasi_shot_dtk=8.0,
              beats=[dict(dtk=4.0, jenis='label-pop')])]))
cek('shot >9 dtk <3 beat = warn',
    'shot_panjang_beat' in gates(
        [shot(durasi_shot_dtk=10.2, beats=[1.0, 5.0])]))
cek('shot >9 dtk beats belum dinyatakan = warn',
    'shot_panjang_beat' in gates(
        [shot(durasi_shot_dtk=12.0, beats=None)]))
cek('beat pertama >1,5 dtk = warn',
    'beat_pertama' in gates([shot(beats=[2.0, 4.0, 6.0])]))
for jenis, dur in (('T3', 3.0), ('P3', 2.5), ('A3', 1.9),
                   ('chip', 1.0), ('still', 2.0)):
    cek('panel %s %.1f dtk < minimal = warn' % (jenis, dur),
        'panel_durasi_min' in gates(
            [shot(panel_jenis=jenis, panel_durasi_dtk=dur)]))
cek('panel dibawa lintas cut menambah durasi (lolos)',
    'panel_durasi_min' not in gates(
        [shot(panel_jenis='still', panel_durasi_dtk=1.9,
              panel_lanjut_dtk=2.7)]))
cek('panel melintasi zoom dinyatakan = warn',
    'panel_lintas_zoom' in gates(
        [shot(panel_jenis='T3', panel_durasi_dtk=4.0,
              panel_melintasi_zoom=True)]))
cek('panel end melewati shot + zoom berikut = warn',
    'panel_lintas_zoom' in gates(
        [shot('B4-02', panel_jenis='T3', panel_start_dtk=6.0,
              panel_end_dtk=9.0),
         shot('B4-03', level='tactical',
              transisi_dari_sebelumnya='zoom-saja')]))
cek('tactical->war zoom = warn',
    'transisi_tactical_war' in gates(
        [shot('B4-03', level='tactical'),
         shot('B4-05', level='war',
              transisi_dari_sebelumnya='zoom-saja')]))
cek('tactical->war belum dinyatakan = warn',
    'transisi_tactical_war' in gates(
        [shot('B4-03', level='tactical'),
         shot('B4-05', level='war')]))
cek('kilas balik penanda VO tanpa caption = warn',
    'caption_kilas_balik' in gates(
        [shot(teks='Years earlier, the city had refused.')]))
cek('peta diam >3 dtk = peringatan',
    gates([shot(peta_diam_dtk=3.5)]) == {'peta_diam_peringatan'})
cek('peta diam 6 dtk persis = peringatan, belum wajib alasan',
    gates([shot(peta_diam_dtk=6.0)]) == {'peta_diam_peringatan'})
cek('peta diam >6 dtk tanpa alasan = warn',
    gates([shot(peta_diam_dtk=6.5)]) == {'peta_diam_tanpa_alasan'})
cek('shot beralasan tanpa aksi 5 dtk = peringatan',
    'peta_diam_peringatan' in gates(
        [shot(durasi_shot_dtk=5.0, alasan_peta_diam='diam')]))
cek('default ambang 3 dan 6',
    (DEFAULT_UJI['peta_diam_warn_dtk'],
     DEFAULT_UJI['peta_diam_alasan_dtk']) == (3.0, 6.0))
cek('config timpaan mengubah ambang',
    gates([shot(visual_utama='still', durasi_shot_dtk=6.0, beats=[])],
          cfg=dict(beat_still_panel_maks_dtk=7.0)) == set())
cek('severity tidak pernah error walau ASR jalan',
    all(x['severity'] == 'warn' for x in cek_cut_scene_uji(
        [shot(durasi_shot_dtk=20.0, beats=[])],
        cfg=dict(asr_sudah_jalan=True))))

# --- pixel_qc wrapper -------------------------------------------------
t = cek_cut_scene_uji_metadata(
    [shot('B4-03', level='tactical'), shot('B4-05', level='war')])
cek('pixel_qc metadata: warn TRANSISI_TACTICAL_WAR',
    any(x['kode'] == 'TRANSISI_TACTICAL_WAR' and x['tingkat'] == 'warn'
        for x in t) and all(x['tingkat'] == 'warn' for x in t), str(t))

# --- cek_aturan_aktif pola baru --------------------------------------
def pola(baris):
    return {f.split('[')[1].split(']')[0]
            for f in cek_aktif.temuan_dari_baris('uji.md', baris)}

cek('pola banner war tertangkap',
    'banner-war' in pola(['banner war wajib apa adanya']))
cek('pola war.banner=true tertangkap',
    'banner-war' in pola(['"war.banner": true']))
cek('pola banner hanya region/tactical lolos',
    pola(['banner hanya region/tactical, war tanpa banner']) == set())
cek('pola micro 10 tanpa km tertangkap',
    'micro-10' in pola(['acuan war 350 + micro 10, tidak digrade']))
cek('pola micro 20 + jam 10:33 lolos',
    pola(['micro 20 km terkunci 2026-12-23 10:33']) == set())
cek('pola HARD H3 telanjang tertangkap',
    'hard-h3' in pola(['wash HARD H3 dipertahankan']))
cek('pola bukan HARD H3 lolos',
    pola(['wash dosis +1, bukan HARD H3']) == set())
cek('pola angka bergantian tertangkap',
    'angka-bergantian' in pola(['Dua angka tampil bergantian muted']))
cek('pola A3 tidak bergantian lolos',
    pola(['A3 tidak "bergantian" — berdampingan terkunci']) == set())
# Vonis Skipper 2026-12-23 17:40: urutan 11:48 "hening dulu baru
# ringkasan" [DIGANTIKAN 2026-12-23 17:40]; JN di atas gerak rel lalu
# hening hanya di batas babak + pukulan terberat. Pola jn4-ringkasan-dulu
# dicabut dari gate, diganti pola rel-*.
cek('pola hening dulu baru ringkasan tertangkap (17:40)',
    'rel-hening-dulu-ringkasan' in pola(['hening 3 dtk dulu, lalu ringkasan VO']))
cek('pola ringkasan JN di gerak rel lalu hening lolos (17:40)',
    pola(['Ringkasan JN di atas gerak rel -> hening batas babak']) == set())
cek('pola ringkasan di still bookend tertangkap (17:40)',
    'rel-ringkasan-still-diam' in pola(['ringkasan JN diucapkan di still wakil blok asal']))
cek('pola hening 3 dtk tiap transisi tertangkap (17:40)',
    'rel-hening-tiap-transisi' in pola(['hening 3 dtk di tiap transisi']))
cek('pola transisi biasa tanpa hening lolos (17:40)',
    pola(['transisi biasa tanpa hening 3 dtk']) == set())
cek('pola tahan napas 1,0 dtk tiap blok tertangkap (17:40)',
    'rel-tahan-napas-tiap-blok' in pola(['tahan napas 1,0 dtk pada shot terakhir']))
cek('pola notasi perubahan lama -> baru lolos',
    pola(['banner_hanya [tactical,war] -> [region,tactical]']) == set())

# --- aturan uji prolog 2026-12-24 ([UP-...]) ------------------------
for nama, lama, sah in (
        ('uji-prolog-ditulis-kunci', 'Aturan uji prolog sudah TERKUNCI',
         'ATURAN UJI PROLOG, belum kunci final sampai klip bersuara'),
        ('inset-mini-data-sheet', 'inset 272×154 tampil di data sheet',
         'inset 272×154 bukan untuk data sheet fullscreen'),
        ('still-tanpa-zoom', 'still penanda tempat boleh tanpa zoom',
         'still penanda tempat tidak boleh tanpa zoom'),
        ('status-sheet-v3', 'uji sampai sheet prolog v3 divonis',
         'uji sampai klip bersuara divonis')):
    cek('pola %s tertangkap' % nama, nama in pola([lama]), lama)
    cek('pola %s: kalimat sah lolos' % nama, pola([sah]) == set(), sah)

# --- anti-revert 2026-12-24 -----------------------------------------
def pola_f(nama, baris):
    return {f.split('[')[1].split(']')[0]
            for f in cek_aktif.temuan_dari_baris(nama, [baris])}


for nama, baris in (
        ('a.yaml', '  alasan_peta_diam_maks_dtk: 8.0'),
        ('a.yaml', '  peta_diam_alasan_dtk: 8.0  # menggantikan 6'),
        ('a.json', '"peta_diam_warn_dtk": 8'),
        ('a.py', "    'alasan_peta_diam_maks_dtk': 8.0,")):
    cek('nilai 8.0 ditolak %s %s' % (nama, baris.strip()),
        'peta-diam-nilai-8' in pola_f(nama, baris))
cek('nilai 3/6 lolos', pola_f('a.yaml', 'peta_diam_alasan_dtk: 6.0') == set())
for kode, buruk, sah in (
        ('inset-muncul-hilang', 'still: keymap muncul lalu hilang',
         'inset ditahan, keymap muncul-hilang dilarang'),
        ('v1-gerbang', 'V1 jadi gerbang data sheet',
         'V1 bukan gerbang peta, pohon, data sheet'),
        ('angka-uji-terkunci', 'area aman 70% terkunci',
         'area aman 70% USULAN UJI, bukan kunci'),
        ('angka-uji-terkunci', 'uji 2 detik tanpa teks terkunci',
         'uji 2 detik tanpa teks belum terkunci'),
        ('hard-cut-hapus-rel-zoom', 'hard cut menggantikan Rel dan zoom',
         'hard cut tidak menggantikan Rel atau zoom 0,8 dtk'),
        ('motif-koin', 'koin sebagai motif utama seri',
         'motif koin ditunda sampai prolog lolos'),
        ('pin-ke-12', 'tambah pin ke-12 di Kairo', 'pin ke-12 ditolak'),
        ('pin-ke-12', 'pin Baghdad lebih besar',
         'pin Baghdad tidak lebih besar')):
    cek('anti-revert tertangkap: ' + buruk, kode in pola_f('a.md', buruk))
    cek('anti-revert lolos: ' + sah, pola_f('a.md', sah) == set())

print()
if GAGAL:
    print('GAGAL %d: %s' % (len(GAGAL), GAGAL))
    sys.exit(1)
print('SEMUA PASS')
