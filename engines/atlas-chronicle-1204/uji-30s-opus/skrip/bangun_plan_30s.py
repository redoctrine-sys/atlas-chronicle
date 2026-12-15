"""Pembangun shot plan uji 30 dtk (V001-V004) versi Opus.
Plan ditulis dari data (vo-manifest + onset-terukur), tidak diketik tangan
(story-and-shots: pembangun plan). Jalankan: python3 -I bangun_plan_30s.py"""
import json, hashlib, os
HOME = '../../../..'
PROJ = HOME + '/produksi-1204'
VO = PROJ + '/vo/uji-30s-kowalski'
OUT = PROJ + '/uji-30s-opus/shot-plan-30s-opus.json'
man = json.load(open(VO + '/vo-manifest.json'))
ons = {u['id_baris']: u for u in json.load(open(VO + '/onset-terukur.json'))['unit']}
JEDA = 0.637          # jeda antar-baris (dtk): V004 berakhir 29,253 = 27,342 + 3 x 0,637
T_TOTAL = 30.0
FPS = 30
BYZ, VEN = 'byzantine-empire', 'republic-of-venice'
BYZ_TETANGGA = ['grand-principality-of-serbia', 'second-bulgarian-empire', 'sultanate-of-rum']

# ---- waktu shot dari WAV terukur ----
t, rows = 0.0, []
for u in man['unit']:
    o = ons[u['id_baris']]
    assert abs(o['durasi_dtk'] - u['durasi_dtk']) < 1e-6
    rows.append(dict(id=u['id_baris'], t0=round(t, 3), dur=u['durasi_dtk'], onset=o['onset_s'],
                     teks=u['teks_kanon'], wav='vo/uji-30s-kowalski/' + u['berkas'], sha=u['sha256']))
    t += u['durasi_dtk'] + JEDA
for i, r in enumerate(rows):
    r['t1'] = rows[i + 1]['t0'] if i + 1 < len(rows) else T_TOTAL

# ---- cue subtitle: teks kanon, pecah di tanda baca; waktu proporsional karakter
# dalam rentang suara [t0+onset, t0+dur] (tanpa kata_ts — format v6.5 subtitle.timing_cue)
CUE_TEKS = {
    'V001': [['April the twelfth, 1204.'],
             ['A north wind drove the Venetian ships', 'against the walls of Constantinople.']],
    'V002': [['The Venetians were led by their doge,'],
             ['Enrico Dandolo —', 'about ninety-seven, and blind.']],
    'V003': [['How did an army of the cross', 'come to storm a Christian city?']],
    'V004': [['Eight centuries ago, the world', 'was ruled by emperors and kings —'],
             ['and the map was drawn in their names.']],
}
GAP = 2 / FPS
import subprocess, re
def jeda_internal(wav):
    """Jeda di dalam WAV (silencedetect -45 dB, d=0,12) -> [(mulai, selesai)] relatif berkas."""
    e = subprocess.run(['ffmpeg', '-nostats', '-i', wav, '-af', 'silencedetect=noise=-45dB:d=0.12',
                        '-f', 'null', '-'], capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r'silence_start: ([0-9.]+)', e)]
    en = [float(x) for x in re.findall(r'silence_end: ([0-9.]+)', e)]
    return [(a, b) for a, b in zip(st, en) if a > 0.3 and b < 7.6]
def cues_for(r):
    grp = CUE_TEKS[r['id']]
    gab = ' '.join(' '.join(g) for g in grp)
    assert gab == r['teks'], (gab, r['teks'])
    a, b = r['t0'] + r['onset'], r['t0'] + r['dur']
    n = [len(' '.join(g)) for g in grp]
    # batas cue: estimasi proporsional karakter, DIJEPRET ke jeda terukur bila ada jeda
    # dalam +-0,8 dtk (cue berakhir di awal jeda, cue berikut mulai di akhir jeda)
    jd = [(r['t0'] + u, r['t0'] + v) for u, v in jeda_internal(PROJ + '/' + r['wav'])]
    out, x = [], a
    for i, (g, k) in enumerate(zip(grp, n)):
        y = x + (b - a) * k / sum(n) if i < len(grp) - 1 else b
        cocok = [j for j in jd if abs((j[0] + j[1]) / 2 - y) <= 0.8] if i < len(grp) - 1 else []
        if cocok:
            j = min(cocok, key=lambda j: abs((j[0] + j[1]) / 2 - y))
            out.append(dict(mulai_s=round(x, 3), selesai_s=round(j[0], 3), teks=g, batas='jeda-terukur'))
            x = j[1]
        else:
            fin = y if i == len(grp) - 1 else y - GAP
            out.append(dict(mulai_s=round(x, 3), selesai_s=round(fin, 3), teks=g,
                            batas='akhir-suara' if i == len(grp) - 1 else 'proporsional-karakter'))
            x = y
    for c in out:
        d = c['selesai_s'] - c['mulai_s']
        ch = len(' '.join(c['teks']))
        assert all(len(l) <= 42 for l in c['teks']) and len(c['teks']) <= 2
        assert 1.0 <= d <= 7.0, (c, d)
        assert ch / d <= 20, (c, ch / d)
        assert all(len(l.split()) >= 2 for l in c['teks']), c
    return out

# ---- event + panel ----
EV1 = 'ev_v001'
def panel(r, aset, judul, teks, gerak, masuk, sampai, asal='ai-ala-delacroix'):
    tahan = round(sampai - masuk, 3)
    lim = 70 if tahan < 8 else 120
    assert len(teks) <= lim, (teks, len(teks))
    return dict(mode='kolase-panel', judul=judul, teks=teks, status_teks='ditulis-opus-uji-30s',
                kredit='', asal=asal, label_ai=True, aset='pnl_' + aset,
                masuk_s=round(masuk, 3), masuk_s_aktual=round(masuk, 3), s7_geser_dtk=0,
                tahan_dtk=tahan, tampil_dtk=tahan, fase_peta_dtk=0, tunggu_dtk=0,
                gerak=dict(jenis=gerak, skala=[1.04, 1.08]), reframe=None, digabung_ke=None,
                sinkron_keputusan='masuk = max(t_mulai, t_mulai + onset + offset - 0,20); keluar = masuk panel berikut + 0,40 (crossfade 400 ms)',
                sumber_baris=r['id'])

R = {r['id']: r for r in rows}
masuk = {}
masuk['V001'] = R['V001']['t0'] + R['V001']['onset'] + 1.2 - 0.2      # offset 1,2: wash 0,9 + 0,15 selesai dulu (S7)
for k in ('V002', 'V003', 'V004'):
    # onset - 0,20 (format sinkron.panel_masuk), DIJEPIT ke t_mulai_s shot: panel tidak boleh
    # masuk sebelum shot-nya, karena slot rel berganti di t_mulai_s (cek_rel butir 1).
    # Selisih ke onset tetap di jendela toleransi [-0,40; +0,10].
    masuk[k] = max(R[k]['t0'], R[k]['t0'] + R[k]['onset'] - 0.2)
sampai = {'V001': masuk['V002'] + 0.4, 'V002': masuk['V003'] + 0.4,
          'V003': masuk['V004'] + 0.4, 'V004': T_TOTAL}

EVENTS = {
 'V001': dict(id=EV1, direktori=None, keluarga='A', mode='panel', baris='V001', sumber_baris='V001',
              tanggal_sumber='naskah-v3.4.3:V001', tanggal_presisi='hari', ticker='April 1204',
              offset_s=1.2, offset_sumber='S7: wash pertama Bizantium 0,9 dtk + 0,15 selesai sebelum panel',
              pendamping_dari=None, polity_pihak=[VEN, BYZ],
              rel=dict(tanggal='12 Apr 1204', teks='Sea-wall assault', keluarga='A',
                       kilas_balik=False, lompat_maju=False, tahun_cerita=1204.28),
              panel=panel(R['V001'], 's01', 'Sea-wall assault',
                          'Venetian ships at the sea walls of Constantinople. Wind: north.',
                          'push_in', masuk['V001'], sampai['V001'])),
 'V002': dict(id='ev_v002', direktori=None, keluarga='A', mode='panel', baris='V002', sumber_baris='V002',
              tanggal_sumber='naskah-v3.4.3:V001', tanggal_presisi='hari', ticker='April 1204',
              offset_s=0.0, offset_sumber='onset', pendamping_dari=EV1, polity_pihak=[VEN],
              rel=None,
              panel=panel(R['V002'], 's02', 'Enrico Dandolo',
                          'Doge of the Venetians. Age: about 97. Blind.',
                          'pan_kanan', masuk['V002'], sampai['V002'])),
 'V003': dict(id='ev_v003', direktori=None, keluarga='A', mode='panel', baris='V003', sumber_baris='V003',
              tanggal_sumber='naskah-v3.4.3:V001', tanggal_presisi='hari', ticker='April 1204',
              offset_s=0.0, offset_sumber='onset', pendamping_dari=EV1, polity_pihak=[BYZ],
              rel=None,
              panel=panel(R['V003'], 's03', 'Army of the Cross',
                          'Crusaders against a Christian city: Constantinople.',
                          'pull_out', masuk['V003'], sampai['V003'])),
 'V004': dict(id='ev_v004', direktori=None, keluarga='-', mode='panel', baris='V004', sumber_baris='V004',
              tanggal_sumber=None, tanggal_presisi=None, ticker='',
              offset_s=0.0, offset_sumber='onset', pendamping_dari=None, polity_pihak=[],
              rel=dict(tanggal='', teks='Emperors and kings', keluarga='-',
                       kilas_balik=False, lompat_maju=False),
              panel=panel(R['V004'], 's04', 'Emperors and kings',
                          'Eight centuries ago: a world of emperors and kings, and borders named for them.',
                          'pan_kiri', masuk['V004'], sampai['V004'])),
}

MK_CONST = dict(lokasi='Constantinople', jenis='capital', tipe='titik', ukuran_px=22, tag='CONSTANTINOPLE')
def kamera(r, zoom, zoom_dari, gerak):
    return dict(zoom=zoom, zoom_dari=zoom_dari, mulai_s=r['t0'], gerak_durasi_s=gerak, easing='sine_in_out',
                transit_z=None, transit_durasi_s=0, sapuan_bab=False, sapuan_tahan_dtk=0,
                drift_pct_per_dtk=0.5)
MT = {
 'V001': dict(ketuk='peta+panel', polity_aktif=[BYZ, VEN], border_tampak=[BYZ] + BYZ_TETANGGA + [VEN],
              k={BYZ: 1.0}, wash=dict(mulai_s=0.0, durasi_dtk=0.9, alasan='wash pertama Bizantium (S7)'),
              m1_m2=None, marker=[MK_CONST], marker_lampau=[],
              rel=dict(aktif=EV1, keluarga='A', tampil=[EV1]),
              kamera=kamera(R['V001'], 2.2, 0.989, 1.6)),
 'V002': dict(ketuk='panel-pendamping', polity_aktif=[BYZ, VEN], border_tampak=[BYZ] + BYZ_TETANGGA + [VEN],
              k={BYZ: 1.0}, wash=None, m1_m2=None, marker=[MK_CONST], marker_lampau=[],
              rel=dict(aktif=EV1, keluarga='A', tampil=[EV1]),
              kamera=kamera(R['V002'], 2.2, 2.2, 0)),
 'V003': dict(ketuk='panel-pendamping', polity_aktif=[BYZ], border_tampak=[BYZ] + BYZ_TETANGGA,
              k={BYZ: 1.0}, wash=None, m1_m2=None, marker=[MK_CONST], marker_lampau=[],
              rel=dict(aktif=EV1, keluarga='A', tampil=[EV1]),
              kamera=kamera(R['V003'], 2.2, 2.2, 0)),
 'V004': dict(ketuk='dunia+panel', polity_aktif=[], border_tampak=[], k={}, wash=None, m1_m2=None,
              marker=[dict(lokasi=None, jenis='wilayah', tipe='wilayah', ukuran_px=0, tag='THE WORLD')],
              marker_lampau=[dict(lokasi='Constantinople', ev=EV1, ukuran_px=14)],
              rel=dict(aktif='ev_v004', keluarga='-', tampil=[EV1, 'ev_v004']),
              kamera=kamera(R['V004'], 0.989, 2.2, 1.6)),
}
KLAIM = {
 'V001': ('12 Apr 1204: kapal Venesia didorong angin utara ke tembok laut Konstantinopel.',
          'peta Z1->Z2 ke Konstantinopel, wash Bizantium, still s01 kapal di tembok'),
 'V002': ('Pasukan Venesia dipimpin doge Enrico Dandolo, ±97 tahun, buta.',
          'still s02 Dandolo dari belakang (wajah tak terlihat)'),
 'V003': ('Pertanyaan: bagaimana tentara salib menyerbu kota Kristen.',
          'still s03 penyerbuan tembok darat'),
 'V004': ('Delapan abad lalu dunia diperintah kaisar dan raja; peta digambar atas nama mereka.',
          'kamera mundur ke dunia Z1, rel zoom out, still s04 raja + peta mural'),
}
shots = []
for r in rows:
    k = r['id']
    shots.append(dict(
        id=k, baris=[k], bab=0, t_mulai_s=r['t0'], t_selesai_s=round(r['t1'], 3),
        durasi=round(r['t1'] - r['t0'], 3), wav=r['wav'], wav_sha256=r['sha'], durasi_wav_dtk=r['dur'],
        onset_s=r['onset'], onset_metode='ffmpeg silencedetect -45 dB d=0,05 (onset-terukur.json)',
        jeda_pra_vo_dtk=0, jeda_alasan=None,
        kelas='ILUSTRASI-GENERATE+PETA', rute='generate', metode='PETA-V4+GEMINI-GENERATE',
        pengeksekusi='skrip-renderer (peta) / kowalski-browser (still)',
        aset_ref='still/uji-30s-kowalski/' + {'V001': 's01-v001-kapal-di-tembok.png',
                                              'V002': 's02-v002-dandolo-dari-belakang.png',
                                              'V003': 's03-v003-pasukan-salib-menyerbu-kota.png',
                                              'V004': 's04-v004-raja-dan-peta-dunia.png'}[k],
        klaim_narasi=KLAIM[k][0], bukti_visual=KLAIM[k][1], benda_bergerak_utama='kamera peta + Ken Burns still',
        gerak='kamera' if MT[k]['kamera']['gerak_durasi_s'] else 'isi',
        peran_ritme='biasa', subtitle=dict(cues=cues_for(r)), event=EVENTS[k], mt=MT[k]))

naskah = VO + '/naskah-fragmen-v001-v004.md'
plan = dict(format='map-timeline', versi_rencana='uji-30s-opus-1', versi_skema=2,
            catatan='Uji 30 dtk V001-V004 (cold open v3.4.3). Dibangun oleh skrip/bangun_plan_30s.py.',
            naskah=dict(berkas='produksi-1204/vo/uji-30s-kowalski/naskah-fragmen-v001-v004.md',
                        sha256=hashlib.sha256(open(naskah, 'rb').read()).hexdigest(),
                        baris=[r['id'] for r in rows]),
            vo_manifest=dict(berkas='produksi-1204/vo/uji-30s-kowalski/vo-manifest.json',
                             sha256=hashlib.sha256(open(VO + '/vo-manifest.json', 'rb').read()).hexdigest()),
            format_episode='produksi-1204/format/v6.5.json',
            fps=FPS, target_durasi=T_TOTAL, durasi_bicara_dtk=round(sum(r['dur'] for r in rows), 3),
            jeda_antar_baris_dtk=JEDA, faktor_jeda=None,
            rentang_bab={'0': [0.0, T_TOTAL]}, perangkat=['rel-v6.5', 'kartu-kiri-atas', 'anchor-konstantinopel'],
            tag_tanpa_vo=[], shots=shots)
json.dump(plan, open(OUT, 'w'), ensure_ascii=False, indent=1)
print('plan ->', OUT)
for s in shots:
    p = s['event']['panel']
    print(s['id'], s['t_mulai_s'], s['t_selesai_s'], 'panel', p['masuk_s'], '+', p['tahan_dtk'])
    for c in s['subtitle']['cues']:
        print('   ', c['mulai_s'], c['selesai_s'], c['teks'])
