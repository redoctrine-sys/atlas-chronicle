#!/usr/bin/env python3
"""Tes mapstyle/movement.py (movement Skipper 2026-12-23 21:35).

Cepat, tanpa DEM/aset episode: base polos, data gerak sintetis.
Yang dijaga: waktu terikat kata VO, seek(t) murni, blok benar-benar
bergerak dan kaku sebelum kontak, keadaan akhir = gambar fungsi terkunci
micro_dot (aset tidak berubah), kontak/pecah, dan validasi data.
Pakai: python tools/test_movement.py"""
import copy
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from mapstyle import micro_dot as MD, movement as M  # noqa: E402

W, H = 1920, 1080
MERAH, BIRU = (168, 52, 42), (45, 105, 185)  # micro_dot.BIRU_ABBASID (Skipper 2026-12-24: biru lama terbaca hitam)
VO = "Hulagu's army surrounded Baghdad, on both banks of the Tigris."
SCH = '[BELUM VERIFIED] schematic'
GAGAL = []


def cek(nama, kond, info=''):
    print(('OK   ' if kond else 'GAGAL ') + nama + ('' if kond else '  ' + str(info)))
    if not kond:
        GAGAL.append(nama)


def unit(pihak, x, y, warna, seed, leader=False, unit=None):
    return dict(cx=x * W, cy=y * H, warna=warna, unit=unit, leader=leader,
                bw=36, bh=88, seed=seed, pihak=pihak, lebar_panah=1.6,
                skala_logo=1.0)


UNITS = [unit('Hulagu', .69, .35, MERAH, 1, leader=True),
         unit('Hulagu', .73, .48, MERAH, 2, unit='cav'),
         unit('Baiju', .28, .40, MERAH, 3, unit='arch'),
         unit('Baiju', .30, .52, MERAH, 4),
         unit('Garnisun', .55, .50, BIRU, 5, leader=True)]
PANAH = [dict(pts=[(.71 * W, .41 * H), (.60 * W, .45 * H)], warna=MERAH,
              tipe='serang', lebar=1.6)]
WAR = dict(site_px_frac=[.5, .5], encirclement=dict(sektor=[
    dict(pihak=p, pos_frac=[[.5, .5]]) for p in ('Hulagu', 'Baiju', 'Garnisun')]),
    gerak=dict(grup=[
        dict(pihak='Hulagu', rute_frac=[[.92, .20], [.84, .30]], catatan=SCH,
             mulai=dict(kata='army'), tiba=dict(kata='both banks')),
        dict(pihak='Baiju', rute_frac=[[.08, .30]], catatan=SCH,
             mulai=1.5, tiba=4.0)]))
KONTAK = copy.deepcopy(WAR)
KONTAK['gerak'].update(
    kontak=dict(titik_frac=[.6, .5], mulai=4.5, selesai=5.2,
                pihak=['Hulagu', 'Garnisun']),
    pecah=[dict(pihak='Garnisun', rute_frac=[[.5, .7], [.4, .85]],
                mulai=5.2, selesai=7.5)])


def adegan(war):
    base = Image.new('RGB', (W, H), (242, 215, 167))
    names = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    return M.Gerak(dict(base=base, atas_panah=None, names=names), UNITS,
                   PANAH, war, VO, 7.7)


def beda(a, b):
    return np.abs(np.asarray(a, np.int16) - np.asarray(b, np.int16)).max(2)


RIG = dict(easing='barisan', ancang_px=8, ancang=.35, lepas_px=6, lepas=.5,
           tunda=.12, rentang=.25, busur=.12)


def tes_rig(salah):
    """Rig anti-kaku (Skipper 2026-12-23 21:38), UJI belum divonis."""
    ts = np.arange(0, 7.7, 1 / 30)

    def jejak(G, n=5):
        return np.array([[G.pose(i, t) for i in range(n)] for t in ts])
    w = copy.deepcopy(WAR)
    w['gerak']['grup'][1].update(tiba=4.5)
    lama = adegan(w)
    w = copy.deepcopy(w)
    w['gerak']['rig'] = dict(RIG)
    G = adegan(w)
    A, B = jejak(lama), jejak(G)
    cek('rig: data sah lolos', not M.periksa(w, VO, 7.7), M.periksa(w, VO, 7.7))
    cek('rig: posisi akhir tetap slot data', np.abs(
        B[-1] - [(u['cx'], u['cy']) for u in UNITS]).max() < 1e-9)
    m = beda(G.bingkai(G.t_akhir + .01)[0], lama.bingkai(99)[0]).max()
    cek('rig: gambar akhir identik tanpa rig', m == 0 and G.selesai(G.t_akhir), m)
    for nama in M.EASING:
        u = np.linspace(0, 1, 2001)
        k = np.array([M.kurva(nama, x) for x in u])
        v = np.diff(k) * 2000
        cek('easing %s: 0..1, monoton, kecepatan kontinu' % nama,
            k[0] == 0 and abs(k[-1] - 1) < 1e-9 and v.min() > -1e-9
            and np.abs(np.diff(v)).max() < .02 and v[0] < .02 and v[-1] < .02,
            (k[-1], v.min(), np.abs(np.diff(v)).max()))
    j = G.jalan[2]
    arah = np.array(j['J'].di(5)[:2]) - j['J'].di(0)[:2]
    arah /= np.hypot(*arah)
    mundur = min((np.array(G.pose(2, t)) - G.pose(2, 0)) @ arah
                 for t in np.arange(0, j['t0'] + .3, 1 / 60))
    cek('rig: ancang-ancang mundur sebelum maju', -9 < mundur < -4, mundur)
    lewat = max((np.array(G.pose(2, t)) - (UNITS[2]['cx'], UNITS[2]['cy']))
                @ (j['v_lepas'] / np.hypot(*j['v_lepas']))
                for t in np.arange(j['t1'], j['t1'] + .5, 1 / 60))
    cek('rig: follow-through melewati slot lalu mapan', 2 < lewat <= 6.1, lewat)
    va, vb = (np.hypot(*np.moveaxis(np.diff(X, axis=0), 2, 0)) for X in (A, B))
    cek('rig: tanpa loncatan (<25 px/frame)', vb.max() < 25, vb.max())
    acc = np.hypot(*np.moveaxis(np.diff(B, 2, axis=0), 2, 0)).max()
    cek('rig: tanpa sentakan (perubahan langkah <3 px/frame)', acc < 3, acc)
    cek('rig: blok berangkat bergiliran', abs(
        G.jalan[3]['t0'] - G.jalan[2]['t0']) > .1, G.jalan)
    cek('rig: grup tetap mulai/tiba pada kata VO',
        min(G.jalan[i]['t0'] for i in (0, 1)) == lama.jalan[0]['t0']
        and max(G.jalan[i]['t1'] for i in (0, 1)) == lama.jalan[0]['t1'])
    for a, b in ((0, 1), (2, 3)):
        d = np.abs(B[:, a] - B[:, b])
        cek('rig: kotak blok %d-%d tidak bertumpuk' % (a, b),
            ((d[:, 0] >= 36) | (d[:, 1] >= 88)).all(), d.min(0))

    p = copy.deepcopy(WAR)
    p['gerak']['grup'][1]['pisah'] = dict(mulai=.05, gabung=.75, lebar_frac=.05)
    P = adegan(p)
    C, D = jejak(adegan(WAR)), jejak(P)
    lebar = np.hypot(*np.moveaxis(D - C, 2, 0))[:, 2:4]
    cek('pisah: dua lajur berlawanan ~96 px, regroup ke slot',
        90 < lebar[:, 0].max() < 97 and 90 < lebar[:, 1].max() < 97
        and np.abs(D[-1] - C[-1]).max() == 0
        and ((D - C)[60:100, 2] * (D - C)[60:100, 3]).sum() < 0, lebar.max(0))

    k = copy.deepcopy(KONTAK)
    k['gerak']['kontak'].update(
        mulai=4.6, desak_px=40, desak_pihak=['Hulagu'], gelombang=.3,
        regroup=dict(pihak=['Hulagu'], mulai=6.0, selesai=7.0))
    k['gerak']['pecah'][0].update(tunda=.1, gentar=.8)
    k['gerak']['grup'][0].update(tiba=3.9)   # mapan sebelum ancang desak
    cek('desak+regroup sah lolos', not M.periksa(k, VO, 7.7),
        M.periksa(k, VO, 7.7))
    K = adegan(k)
    titik = np.array(K.kontak['titik'])
    r = [np.hypot(*(titik - K.pose(1, t))) for t in (4.0, 4.325, 4.6, 5.1, 7.1)]
    cek('desak: ancang mundur, dorong, pantul, kembali ke slot',
        r[1] > r[0] + 5 and r[2] < r[0] - 35 and r[2] < r[3] < r[0]
        and abs(r[4] - r[0]) < 1e-6, r)
    org = [K.organik(i, 4.85) for i in (0, 1, 4)]
    cek('gelombang: morph dari blok terdekat titik kontak',
        max(org) - min(org) > .2, org)
    cek('regroup: titik kembali jadi grid terkunci utuh',
        K.organik(1, 5.8) == 1 and K.organik(1, 7.1) == 0
        and K.organik(4, 7.1) == 1)

    def rig(**x):
        return lambda g: g.update(rig=dict(RIG, **x))
    salah('kunci rig tak dikenal', rig(goyang=1), 'tidak dikenal')
    salah('easing tak dikenal', rig(easing='bounce'), 'bukan')
    salah('overshoot berlebihan', rig(lepas_px=80), 'di luar')
    salah('ancang tanpa durasi', rig(ancang=0), 'berpasangan')
    salah('lepas melewati durasi shot', lambda g: (
        rig(lepas=1.0)(g), g['grup'][1].update(tiba=7.5)), 'tiba + lepas')
    salah('pisah satu titik waktu', lambda g: g['grup'][1].update(
        pisah=dict(mulai=.5, gabung=.6, lebar_frac=.05)), 'gabung minimal')
    salah('regroup pihak yang pecah', lambda g: g.update(
        copy.deepcopy(KONTAK['gerak']), kontak=dict(
            titik_frac=[.6, .5], mulai=4.6, selesai=5.2, regroup=dict(
                pihak=['Garnisun'], mulai=6, selesai=7))), 'tidak bisa regroup')
    salah('desak sebelum pasukan tiba', lambda g: g.update(kontak=dict(
        titik_frac=[.6, .5], mulai=4.2, selesai=5, desak_px=40)), 'belum mapan')


def main():
    # waktu kata
    ts = [dict(word=w, start=i * .5) for i, w in enumerate(VO.split())]
    cek('kata_ts dipakai apa adanya',
        M.waktu_kata(VO, 7.7, 'both banks', ts) == (2.5, 'kata_ts'))
    t, src = M.waktu_kata(VO, 7.7, 'surrounded')
    cek('tanpa kata_ts = PERKIRAAN, di dalam durasi',
        src == 'PERKIRAAN' and 0 < t < 7.7, (t, src))
    try:
        M.waktu_kata(VO, 7.7, 'Damascus')
        cek('kata di luar VO ditolak', False)
    except ValueError:
        cek('kata di luar VO ditolak', True)

    G = adegan(WAR)
    # blok bergerak, monoton menuju slot, tiba tepat
    pos = np.array([[G.pose(i, t) for i in range(5)]
                    for t in np.arange(0, 7.7, 1 / 30)])
    langkah = np.hypot(*np.moveaxis(np.diff(pos, axis=0), 2, 0))
    cek('blok grup bergerak >300 px', (langkah[:, :4].sum(0) > 300).all(),
        langkah.sum(0))
    cek('tanpa loncatan (<25 px/frame)', langkah.max() < 25, langkah.max())
    cek('garnisun tanpa grup diam', langkah[:, 4].sum() == 0)
    cek('tiba tepat di slot data', np.abs(
        pos[-1] - [(u['cx'], u['cy']) for u in UNITS]).max() == 0)
    d = np.hypot(*(pos[:, 0] - pos[:, 1]).T)
    cek('kolom tidak bertumpuk saat jalan', d.min() > 36, d.min())

    cek('blok tak tampak di ornamen border, penuh saat tiba',
        min(G.tampak(2, 1.5), G.tampak(3, 1.5)) < 1 and G.tampak(3, 4.0) == 1
        and all(G.tampak(i, t) == 0 for i in range(4)
                for t in np.arange(0, 4, .1) if G.pose(i, t)[0] < .04 * W))

    # seek murni + kaku sebelum kontak
    a = G.bingkai(3.0)[0]
    G.bingkai(6.0)
    cek('seek(t) murni', beda(a, G.bingkai(3.0)[0]).max() == 0)
    b = G.bingkai(3.0 + 1 / 30)[0]
    cek('piksel berubah antar frame', (beda(a, b) > 12).sum() > 500,
        (beda(a, b) > 12).sum())

    # keadaan akhir = fungsi aset terkunci
    acuan = Image.new('RGBA', (W, H), (242, 215, 167, 255))
    for p in PANAH:
        MD.draw_arrow_gradasi_a(acuan, p['pts'], p['warna'], tipe=p['tipe'],
                                lebar=p['lebar'])
    for u in UNITS:
        MD.wash_dot_block(acuan, u['cx'], u['cy'], u['warna'], unit=u['unit'],
                          leader=u['leader'], bw=u['bw'], bh=u['bh'],
                          seed=u['seed'], skala_logo=u['skala_logo'])
    akhir = G.bingkai(G.t_akhir + .01)[0]
    m = beda(akhir, acuan.convert('RGB')).max()
    cek('akhir gerak = aset terkunci (beda <=2/255)', m <= 2, m)
    cek('sesudah selesai engine memakai frame statis', G.selesai(G.t_akhir))

    # kontak + pecah
    K = adegan(KONTAK)
    cek('kontak/pecah tidak kembali ke frame statis', not K.selesai(99))
    keping, logo = K.blok[4].keping()
    im = Image.new('RGBA', K.blok[4].utuh.size, (242, 215, 167, 255))
    ref = im.copy()
    ref.alpha_composite(K.blok[4].utuh)
    for q in keping:
        im.alpha_composite(q['im'], (q['x'], q['y']))
    im.alpha_composite(logo)
    m = beda(im.convert('RGB'), ref.convert('RGB')).max()
    cek('65 keping titik + logo = blok terkunci (beda <=2)',
        len(keping) == 65 and m <= 2, (len(keping), m))
    cek('panah sektor memudar saat kontak', all(a['p0'] == 4.5 for a in K.panah_akhir))
    cek('kaku sebelum kontak', K.organik(0, 4.4) == 0 and K.organik(0, 5.3) == 1)
    cek('pihak di luar kontak tetap grid', K.organik(2, 6) == 0)

    def tinta(t):
        """(jumlah piksel biru garnisun, pusat y)"""
        px = np.asarray(K.bingkai(t)[1], np.int16)
        m = (px[..., 2] > px[..., 0] + 15)
        return m.sum(), np.nonzero(m)[0].mean() if m.any() else 0
    n0, y0 = tinta(4.0)
    n1, y1 = tinta(6.4)
    n2, _ = tinta(7.6)
    cek('rout bergerak sepanjang rute data', y1 > y0 + 60, (y0, y1))
    cek('rout memudar', n2 < n0 * .5, (n0, n1, n2))

    # validasi data
    cek('data sah lolos', not M.periksa(WAR, VO, 7.7), M.periksa(WAR, VO, 7.7))
    cek('kontak+pecah sah lolos', not M.periksa(KONTAK, VO, 7.7),
        M.periksa(KONTAK, VO, 7.7))

    def salah(nama, ubah, cari):
        w = copy.deepcopy(WAR)
        ubah(w['gerak'])
        g = M.periksa(w, VO, 7.7)
        cek('DITOLAK: ' + nama, any(cari in x for x in g), g)
    salah('Baiju datang dari timur',
          lambda g: g['grup'][1].update(rute_frac=[[.9, .3]]), 'sisi yang salah')
    salah('rute tanpa sumber/schematic',
          lambda g: g['grup'][0].update(catatan=''), 'sumber rute')
    salah('tiba sebelum mulai', lambda g: g['grup'][1].update(tiba=1.0), 'sesudah')
    salah('di luar durasi', lambda g: g['grup'][1].update(tiba=9.0), 'di luar durasi')
    salah('pihak tidak dikenal',
          lambda g: g['grup'][0].update(pihak='Kitbuqa'), 'tidak ada di encirclement')
    salah('pecah tanpa kontak', lambda g: g.update(pecah=[dict(
        pihak='Garnisun', rute_frac=[[.5, .7]], mulai=5, selesai=7)]),
        'sesudah kontak')
    # warna titik pasukan tidak hitam (Skipper 2026-12-24 07:07):
    # biru lama (72,102,140) terbaca titik hitam di war; kanonik
    # BIRU_ABBASID jenuh, warna gelap diangkat, hitam ditolak.
    cek('biru Abbasid kanonik jenuh terbaca',
        MD.BIRU_ABBASID == (45, 105, 185)
        and MD.warna_titik_terbaca(MD.BIRU_ABBASID) == MD.BIRU_ABBASID)
    angkat = MD.warna_titik_terbaca((72, 102, 140))
    cek('biru lama diangkat jenuh+terang, hue tetap biru',
        angkat[2] > angkat[0] + 80 and max(angkat) >= 175, angkat)
    for hitam in ((0, 0, 0), (38, 38, 38)):
        try:
            MD.warna_titik_terbaca(hitam)
            cek('warna titik hitam %r ditolak' % (hitam,), False)
        except ValueError:
            cek('warna titik hitam %r ditolak' % (hitam,), True)
    for nama, col, kuat in (('Mongol', MERAH, lambda p: p[0] > p[2] + 60),
                            ('Abbasid', BIRU, lambda p: p[2] > p[0] + 25)):
        im = Image.new('RGBA', (300, 300), (242, 215, 167, 255))
        MD.wash_dot_block(im, 150, 150, col, bw=36, bh=88, seed=5)
        inti = [q for q in im.convert('RGB').crop((125, 100, 175, 200)).getdata()
                if sum(abs(q[i] - (242, 215, 167)[i]) for i in range(3)) > 120]
        nyaris_hitam = sum(1 for q in inti if sum(q) / 3 < 70)
        cek('inti titik %s terbaca warna pihak, 0 nyaris hitam' % nama,
            len(inti) > 500 and nyaris_hitam == 0
            and sum(1 for q in inti if kuat(q)) > len(inti) * .8,
            (len(inti), nyaris_hitam))
    # kontak banjir + pasukan beraksi saja (Skipper 2026-12-24
    # 07:23-07:24): air tumbuh di kamp, banjir tanpa kontak ditolak;
    # data Blok 4: B4-05/06 tanpa garnisun diam, B4-06 kontingen
    # berlabel, B4-09 kontak banjir+rout, B4-10 keluar gerbang.
    banjir = copy.deepcopy(KONTAK)
    banjir['gerak']['banjir'] = dict(
        bentuk='wash-tak-beraturan', sumber_frac=[.62, .34],
        kamp_frac=[.55, .5],
        poligon_frac=[[.60, .36], [.64, .44], [.60, .50], [.65, .58],
                      [.58, .66], [.53, .60], [.47, .64], [.46, .53],
                      [.50, .45], [.47, .38], [.54, .40]],
        mulai=4.2, selesai=5.2)
    cek('banjir+kontak sah lolos', not M.periksa(banjir, VO, 7.7),
        M.periksa(banjir, VO, 7.7))
    salah('banjir tanpa kontak',
          lambda g: g.update(banjir=dict(
              bentuk='wash-tak-beraturan', sumber_frac=[.6, .4],
              kamp_frac=[.55, .5],
              poligon_frac=[[.6, .4], [.64, .48], [.58, .56],
                            [.62, .64], [.54, .6], [.48, .64],
                            [.47, .52], [.52, .44]],
              mulai=4.2, selesai=5.2)),
          'banjir adalah kontak')
    salah('banjir lingkaran geometris',
          lambda g: g.update(banjir=dict(pusat_frac=[.55, .5],
                                         radius_frac=[.08, .13],
                                         mulai=4.2, selesai=5.2)),
          'lingkaran/oval geometris, DILARANG')
    Gb = adegan(banjir)
    def air(t):
        im = np.asarray(Gb.bingkai(t)[0]).astype(int)
        kotak = im[int(.42 * H):int(.58 * H), int(.50 * W):int(.60 * W)]
        return int(((kotak[..., 2] > kotak[..., 0] + 25)
                    & (kotak[..., 2] > 130)).sum())
    cek('air banjir tumbuh menutupi kamp', air(5.4) > air(4.0) + 1000,
        (air(4.0), air(5.4)))
    import json as _json
    _root = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         '..', '..', '..')
    _d = _json.load(open(os.path.join(
        _root, 'atlas-chronicle-1258', 'data-shot',
        'blok04.engine.json')))
    _s = {x['kode']: x for x in _d['shots']}
    for _k in ('B4-05', 'B4-06'):
        _p = [x['pihak'] for x in _s[_k]['war']['encirclement']['sektor']]
        _leg = [e[0] for e in _s[_k]['legend_ep2']['entries']]
        cek('%s tanpa garnisun diam + legend tanpa Abbasids' % _k,
            not any('garnisun' in x.lower() or 'abbasid' in x.lower()
                    for x in _p) and 'abbasid' not in _leg, (_p, _leg))
    _sek6 = {x['pihak']: x for x in _s['B4-06']['war']['encirclement']['sektor']}
    _lab6 = [x['text'] for x in _s['B4-06']['war']['map_labels']
             if x.get('kind') == 'pasukan']
    cek('B4-06 kontingen beda warna + label asal + gerak masuk',
        _sek6['Georgian contingent']['warna'] == [190, 45, 85]
        and _sek6['Armenian contingent']['warna'] == [214, 138, 28]
        and _lab6 == ['Georgian contingent', 'Armenian contingent']
        and {g['pihak'] for g in _s['B4-06']['war']['gerak']['grup']}
        == {'Georgian contingent', 'Armenian contingent'}, _lab6)
    _g9 = _s['B4-09']['war']['gerak']
    cek('B4-09 kontak banjir + rout pasukan lapangan',
        bool(_g9.get('banjir')) and bool(_g9.get('kontak'))
        and _g9['pecah'][0]['pihak'] == 'Abbasid (pasukan lapangan)')
    cek('B4-09 banjir wash tak beraturan, bukan lingkaran',
        _g9['banjir'].get('bentuk') == 'wash-tak-beraturan'
        and len(_g9['banjir'].get('poligon_frac') or []) >= 8
        and not _g9['banjir'].get('radius_frac'))
    _g10 = _s['B4-10']['war']['gerak']
    cek('B4-10 rombongan khalifah keluar gerbang, bukan sortie',
        _g10['grup'][0]['pihak'] == 'Abbasid (rombongan khalifah)'
        and 'sortie' not in str(_g10['grup']).lower())
    tes_rig(salah)
    cek('shot tanpa gerak = jalur statis lama', not M.ada_gerak(dict(blocks=[])))
    print('\n%d gagal' % len(GAGAL))
    sys.exit(1 if GAGAL else 0)


if __name__ == '__main__':
    main()
