#!/usr/bin/env python3
"""Tes mapstyle/rigging.py (rig per model perang, Skipper 2026-12-23 21:41).

Data uji = skills/rigging-*/contoh-data-shot.json, jadi contoh di skill
selalu sah. Yang dijaga: gerak kontinu tanpa loncatan, split/regroup
terjadi, terrain mengubah rig, garnisun lewat gerbang, aset terkunci
utuh, seek(t) murni, dan data salah ditolak.
Pakai: python tools/test_rigging.py"""
import copy
import glob
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from mapstyle import micro_dot as MD, movement as M, rigging as R  # noqa: E402

W, H, KERTAS = 1920, 1080, (242, 215, 167)
GAGAL = []


def cek(nama, kond, info=''):
    print(('OK   ' if kond else 'GAGAL ') + nama + ('' if kond else '  ' + str(info)))
    if not kond:
        GAGAL.append(nama)


def unit_dari(c):
    """Daftar unit seperti block_engine._render_generatif (sektor)."""
    out, leader = [], set()
    micro = c['level'] == 'micro'
    for s in c['war']['encirclement']['sektor']:
        for j, (x, y) in enumerate(s['pos_frac']):
            g = s.get('grup') or 'mongol'
            u = dict(cx=x * W, cy=y * H, warna=tuple(s.get('warna') or (168, 52, 42)),
                     unit=(None, 'cav', 'arch')[j % 3] if g in leader else None,
                     leader=g not in leader, seed=len(out) + 1, pihak=s['pihak'],
                     bw=37.8 if micro else 36, bh=92.4 if micro else 88,
                     lebar_panah=1.6, skala_logo=.85 if micro else 1.0)
            leader.add(g)
            if s.get('kapal'):
                w = R.UKURAN_KAPAL[c['level']]
                u.update(kapal=s['kapal'], hadap=s.get('hadap'), bw=w, bh=w,
                         leader=False, unit=None)
            out.append(u)
    return out


def adegan(c):
    kosong = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    return R.buat(dict(base=Image.new('RGB', (W, H), KERTAS), atas_panah=None,
                       names=kosong), unit_dari(c), [], c['war'], c['teks'],
                  c['durasi_dtk'])


def galat(c):
    return R.periksa(c['war'], c['teks'], c['durasi_dtk'], level=c['level'])


def lintasan(G, dur, fps=30):
    return np.array([[G.pose(i, k / fps) for i in range(len(G.blok))]
                     for k in range(int(dur * fps))])


def beda(a, b):
    return np.abs(np.asarray(a, np.int16) - np.asarray(b, np.int16)).max(2)


def jarak_regu(G, pos, a, b):
    pa, pb = (pos[:, G.regu[x]['ang']].mean(1) for x in (a, b))
    return np.hypot(*(pa - pb).T)


def main():
    akar = os.path.join(HERE, '..', '..', '..', '..', 'skills')
    C = {}
    for f in sorted(glob.glob(os.path.join(akar, 'rigging-*', 'contoh-data-shot.json'))):
        for c in json.load(open(f))['contoh']:
            C[c['war']['gerak']['model_perang'] + c['war']['gerak'].get('terrain', '')] = c
    cek('contoh tersedia untuk semua model + terrain ABCD',
        set(C) == (set(R.MODEL) - {'open_plain_terrain'})
        | {'open_plain_terrain' + x for x in 'ABCD'}, sorted(C))
    A, P = {}, {}
    for n, c in C.items():
        cek(n + ': contoh data sah', not galat(c), galat(c))
        G = A[n] = adegan(c)
        p = P[n] = lintasan(G, c['durasi_dtk'])
        v = np.hypot(*np.moveaxis(np.diff(p, axis=0), 2, 0))
        cek(n + ': bergerak, tanpa loncatan', v.sum(0).max() > 150 and v.max()
            <= R.MODEL[G.model]['batas_langkah'] * 1.25, (v.sum(0).max(), v.max()))
        dv = np.abs(np.diff(v, axis=0)).max()
        cek(n + ': kecepatan tidak patah (<9 px/frame^2)', dv < 9, dv)
        akhir = [i for i, r in enumerate(G.regu_blok) if r and r[0]['ke_slot']]
        t = G.t_akhir + 1
        sl = [np.hypot(G.pose(i, t)[0] - G.blok[i].u['cx'],
                       G.pose(i, t)[1] - G.blok[i].u['cy']) for i in akhir]
        if not any(k['t1'] == np.inf for k in G.temu):
            cek(n + ': regroup tepat di slot data', max(sl) < 1e-6, max(sl))

    # open plain = urutan acuan Ain Jalut
    G, p = A['open_plain'], P['open_plain']
    d = jarak_regu(G, p, 'utama', 'umpan')
    puncak = int(d.argmax())
    cek('open_plain: umpan split >450 px lalu regroup <160 px',
        d[puncak] > 450 and d[-1] < 160 and d[0] < 160, (d[0], d.max(), d[-1]))
    d = jarak_regu(G, p, 'umpan', 'mongol')
    cek('open_plain: Mongol mengejar umpan yang mundur (jarak terjaga)',
        d[puncak:puncak + 90].min() > 60, d.min())
    i = G.regu['sayap_utara']['ang'][0]
    cek('open_plain: sayap tersembunyi sampai "hidden"',
        G.tampak(i, 3) == 0 and G.tampak(i, 9) == 1)
    j = G.regu['mongol']['ang'][0]
    cek('open_plain: morph hanya saat kontak, pulih di antaranya',
        G.organik(j, 1.5) == 0 and G.organik(j, 3.4) > .5
        and G.organik(j, 5.5) == 0 and G.organik(j, 9.5) > .5)

    def merah(t):
        a = np.asarray(G.bingkai(t)[1], np.int16)
        m = (a[..., 0] > a[..., 1] + 80) & (a[..., 1] < 140)
        return m.sum(), np.nonzero(m)[1].mean() if m.any() else 0
    (n0, x0), (n1, x1), (n2, _) = merah(9.4), merah(11.3), merah(12.95)
    cek('open_plain: rout ke timur lalu memudar',
        x1 > x0 + 150 and n2 < n0 * .3, (n0, x0, n1, x1, n2))

    # terrain mengubah rig, bukan sekadar label
    G, p = A['open_plain_terrainB'], P['open_plain_terrainB']
    z = C['open_plain_terrainB']['war']['gerak']['medan'][0]['frac']
    di = (p[..., 0] > z[0] * W) & (p[..., 0] < z[2] * W)
    cek('terrain B: tiap blok menyeberang di dalam arungan',
        di.any(0).all() and (p[..., 1][di] > z[1] * H).all()
        and (p[..., 1][di] < z[3] * H).all())
    seb = p[..., 1].max(1) - p[..., 1].min(1)
    tengah = di.any(1)
    cek('terrain B: melebar - menyempit - melebar',
        seb[0] > 200 and seb[tengah].min() < 60 and seb[-1] > 200)
    for n, z in (('C', 'lereng_naik'), ('D', 'rawa')):
        f = A['open_plain_terrain' + n].regu['kolom']['fase'][0]['f']
        polos = copy.deepcopy(C['open_plain_terrain' + n])
        polos['war']['gerak'].update(medan=[], terrain='A')
        g = adegan(polos).regu['kolom']['fase'][0]['f']
        # waktu di zona = selisih tau di rentang zona
        zz = C['open_plain_terrain' + n]['war']['gerak']['medan'][0]['frac']
        x = np.interp(f.s, f.J.cum, f.J.titik[:, 0])
        m = (x > zz[0] * W) & (x < zz[2] * W)
        cek('terrain %s: lebih lama di %s' % (n, z),
            np.ptp(f.tau[m]) > np.ptp(g.tau[m]) * 1.1,
            (np.ptp(f.tau[m]), np.ptp(g.tau[m])))

    seb = {n: np.ptp(P['open_plain_terrain' + n][..., 0], axis=1).max() for n in 'ACD'}
    cek('terrain C dan D: barisan lebih terulur dari A', seb['D'] > seb['A'] + 60
        and seb['C'] > seb['A'] + 20, seb)

    # castle: penyeberangan garis dinding timur hanya di gerbang/breach
    G, p = A['castle'], P['castle']
    med = [z['frac'] for z in C['castle']['war']['gerak']['medan']]
    garis = .5885 * W
    ok, n = True, 0
    for i in range(p.shape[1]):
        for k in np.nonzero(np.diff(np.sign(p[:, i, 0] - garis)))[0]:
            n += 1
            ok &= any(z[0] * W < garis < z[2] * W and z[1] * H - 12 < p[k, i, 1]
                      < z[3] * H + 12 for z in med)
    cek('castle: dinding hanya dilewati di gerbang/breach', ok and n >= 4, n)
    diam = [i for i, r in enumerate(G.regu_blok) if r[0]['id'] == 'sisa']
    cek('castle: garnisun tanpa aksi diam sampai kontak',
        np.ptp(p[:240, diam], axis=0).max() == 0)

    # naval: kapal utuh, boarding bersisian, aset = PNG terkunci
    G, p = A['naval'], P['naval']
    a, b = (p[-1][G.regu[x]['ang']] for x in ('ven_tengah', 'genoa_garis'))
    d = np.abs(a[:, None] - b[None]).max(2).min(1)
    cek('naval: tiap kapal boarding menempel satu lawan', (d < 50).all()
        and (d > 25).all(), d)
    cek('naval: tidak ada kapal yang dipecah jadi titik', not G.rout)
    d = jarak_regu(G, p, 'ven_tengah', 'ven_sayap')
    cek('naval: skuadron pecah', d.max() > d[0] + 100, (d[0], d.max()))
    acuan = Image.open(os.path.join(R._KAPAL_DIR, 'ship-genoa-war48.png')).convert('RGBA')
    cek('kapal pada ukuran acuan = PNG v4 terkunci',
        beda(R.sprite_kapal('genoa', acuan.width), acuan).max() == 0)

    # seek murni + piksel berubah + akhir statis = fungsi terkunci
    G = A['open_plain']
    a = G.bingkai(4.6)[0]
    b = G.bingkai(4.6 + 1 / 30)[0]
    cek('seek(t) murni', beda(a, G.bingkai(4.6)[0]).max() == 0)
    cek('piksel berubah antar frame', (beda(a, b) > 12).sum() > 500)
    G, c = A['open_plain_terrainA'], C['open_plain_terrainA']
    acuan = Image.new('RGBA', (W, H), KERTAS + (255,))
    for u in unit_dari(c):
        MD.wash_dot_block(acuan, u['cx'], u['cy'], u['warna'], unit=u['unit'],
                          leader=u['leader'], bw=u['bw'], bh=u['bh'],
                          seed=u['seed'], skala_logo=u['skala_logo'])
    m = beda(G.bingkai(G.t_akhir)[0], acuan.convert('RGB')).max()
    cek('akhir gerak = aset terkunci (beda <=2/255)', m <= 2 and G.selesai(G.t_akhir), m)

    # tanpa model_perang = movement apa adanya
    lama = dict(encirclement=dict(sektor=[dict(pihak='X', pos_frac=[[.5, .5]])]),
                gerak=dict(grup=[dict(pihak='X', rute_frac=[[.2, .5]], mulai=1,
                                      tiba=3, catatan='schematic')]))
    u = dict(unit_dari(C['open_plain'])[0], pihak='X')
    kosong = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    G = R.buat(dict(base=kosong.convert('RGB'), atas_panah=None, names=kosong),
               [u], [], lama, '', 5)
    cek('tanpa model_perang: movement.Gerak dan periksa lama',
        type(G) is M.Gerak and not R.periksa(lama, '', 5) and R.ada_gerak(lama))

    # penolakan
    def salah(nama, model, ubah, cari, level=None):
        c = copy.deepcopy(C[model])
        ubah(c['war']['gerak'], c['war']['encirclement']['sektor'])
        g = R.periksa(c['war'], c['teks'], c['durasi_dtk'], level=level or c['level'])
        cek('DITOLAK: ' + nama, any(cari in x for x in g), g)
    B = 'open_plain_terrainB'
    salah('model tidak dikenal', 'micro', lambda g, s: g.update(model_perang='x'), 'model_perang')
    salah('micro di level war', 'micro', lambda g, s: None, 'hanya untuk level', 'war')
    salah('tanpa sumber/schematic', 'micro', lambda g, s: g.update(catatan=''), 'sumber')
    salah('terrain B tanpa jembatan', B, lambda g, s: g.update(medan=[]), 'wajib medan')
    salah('ekor kolom belum selesai menyeberang', B, lambda g, s: g['medan'][0].update(frac=[.375, .18, .60, .40]), 'terlalu pendek')
    salah('terrain kosong', B, lambda g, s: g.pop('terrain'), 'A|B|C|D')
    salah('naval tanpa ship v4', 'naval', lambda g, s: s[0].pop('kapal'), 'kapal')
    salah('serbu infanteri di laut', 'naval', lambda g, s: g['fase'][0].update(aksi='serbu'), 'aksi model')
    salah('angin tanpa sumber', 'naval', lambda g, s: g['angin'].pop('catatan'), 'angin')
    salah('sortie menembus dinding', 'castle', lambda g, s: g.update(medan=[]), 'menembus dinding')
    salah('blok dipakai dua regu', 'open_plain', lambda g, s: g['regu'][1].update(blok=[2, 3]), 'sudah dipakai')
    salah('fase tumpang tindih', 'open_plain', lambda g, s: g['fase'][2].update(mulai=1.0), 'sebelum')
    salah('teleportasi', 'open_plain', lambda g, s: g['fase'][6].update(mulai=12.5), 'terlalu cepat')
    salah('rout tanpa kontak', 'open_plain', lambda g, s: g.pop('kontak'), 'sesudah kontak')
    salah('kontak satu pihak', 'open_plain', lambda g, s: g['kontak'][0].update(regu=['umpan', 'utama']), 'dua pihak')
    salah('kata di luar VO', 'open_plain', lambda g, s: g['fase'][0].update(mulai=dict(kata='Paris')), 'tidak ada di VO')
    print('\n%d gagal' % len(GAGAL))
    sys.exit(1 if GAGAL else 0)


if __name__ == '__main__':
    main()
