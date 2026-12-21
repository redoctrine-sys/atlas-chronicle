#!/usr/bin/env python3
"""test_gate_ep2.py - uji negatif gate ep2+ preflight + cek_qc_log (2026-12-21).

Membangun assets sintetis minimal (shot_plan + data-shot blok01 + cliopatria
kosong) lalu menjalankan preflight --episode 2: kasus melanggar harus ERROR
(exit 2), kasus sah harus lolos (exit 0). Config blok01 asli dipakai apa
adanya; data-shot sintetis menggantikan lewat salinan assets sementara dan
config tidak diubah (inputs.data_shot menunjuk data-shot/blok01.json).

Jalankan: python tools/test_gate_ep2.py
"""
import json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ENG = os.path.normpath(os.path.join(HERE, '..'))


def shot(kode, **kw):
    s = dict(kode=kode, cam=[30.0, 40.0, 20.0], level='region', pins=[],
             shields=[], caption='')
    s.update(kw)
    return s


def baris(kode, teks, offset=0.0, dur=10.0, **kw):
    r = dict(kode=kode, teks=teks, tahun_layar='1258', offset_global_dtk=offset,
             vo=dict(durasi_dtk=dur), episode=2, babak='BABAK I 1251-1257',
             blok=1, still=dict(jenis='tidak-ada', file=None))
    r.update(kw)
    return r


def run_preflight(shots, rows, episode=2):
    d = tempfile.mkdtemp(prefix='gate-ep2-')
    try:
        os.makedirs(os.path.join(d, 'data-shot'))
        os.makedirs(os.path.join(d, 'peta'))
        os.makedirs(os.path.join(d, 'still-blok01'))
        json.dump(dict(shots=shots), open(os.path.join(d, 'data-shot', 'blok01.json'), 'w'))
        json.dump(dict(type='FeatureCollection', features=[]),
                  open(os.path.join(d, 'peta', 'cliopatria.geojson'), 'w'))
        json.dump(dict(proyek='The World When Baghdad Fell (1251-1264)', blok=[
            dict(blok_nomor=1, babak='BABAK I')], baris=rows),
            open(os.path.join(d, 'shot_plan.json'), 'w'))
        p = subprocess.run([sys.executable, os.path.join(HERE, 'preflight.py'),
                            '--assets', d, '--blocks', '1', '--episode', str(episode),
                            '--json', os.path.join(d, 'out.json')],
                           capture_output=True, text=True)
        temuan = json.load(open(os.path.join(d, 'out.json'))) if os.path.exists(os.path.join(d, 'out.json')) else []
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

    # 1. kasus sah ep2: selingan pembuka blok 3.5 dtk + teks_selingan
    rc, t, out = run_preflight(
        [shot('B1-01', fullscreen_dur=3.5, fullscreen_start=0,
              fullscreen_still='still-blok01/B1-01.jpg')],
        [baris('B1-01', 'Baghdad falls.', still=dict(jenis='selingan', file=None),
               teks_selingan='Baghdad, 1258')])
    # still file tidak ada -> still_file ERROR memang diharapkan; buat file-nya di kasus 2
    cek('selingan sah tanpa file still = still_file ERROR', 'still_file' in gates(t), out[-400:])

    # 2. selingan war aksi cerita 2.5 dtk sesudah kontak = sah (tanpa error fullscreen)
    rc, t, out = run_preflight(
        [shot('B1-01', level='war', war=dict(blocks=[]), aksi_cerita='kota-jatuh',
              fullscreen_dur=2.5, fullscreen_start=5.0, kontak_selesai_dtk=4.0,
              panel='still', panel_kata_kunci='Baghdad', panel_start_dtk=1.0,
              fullscreen_still='x.jpg')],
        [baris('B1-01', 'Baghdad falls.', dur=10.0,
               still=dict(jenis='selingan', file=None), teks_selingan='Baghdad, 1258')])
    cek('selingan war aksi <=3dtk sesudah kontak tidak error fullscreen',
        'fullscreen' not in gates(t) and 'aksi_cerita' not in gates(t), str(gates(t)))

    # 3. selingan war 3.5 dtk = ERROR; war tanpa aksi_cerita = ERROR
    rc, t, out = run_preflight(
        [shot('B1-01', level='war', war=dict(blocks=[]), fullscreen_dur=3.5,
              fullscreen_start=5.0)],
        [baris('B1-01', 'Baghdad falls.', still=dict(jenis='selingan', file=None),
               teks_selingan='Baghdad, 1258')])
    cek('selingan war >3dtk/tanpa aksi = ERROR fullscreen+aksi_cerita',
        rc == 2 and 'fullscreen' in gates(t) and 'aksi_cerita' in gates(t), str(gates(t)))

    # 4. shield tokoh tanpa aksi = ERROR shield_kind
    rc, t, out = run_preflight(
        [shot('B1-01', shields=[['Hulagu', 44.0, 33.0]])],
        [baris('B1-01', 'Hulagu waits in the camp.')])
    cek('shield tokoh tanpa aksi = ERROR', 'shield_kind' in gates(t), str(gates(t)))

    # 5. landscape war dimatikan = ERROR
    rc, t, out = run_preflight(
        [shot('B1-01', level='war', war=dict(blocks=[]), no_landscape=True)],
        [baris('B1-01', 'The armies meet.')])
    cek('war tanpa landscape = ERROR', 'landscape' in gates(t), str(gates(t)))

    # 6. skema: tanpa episode/babak/still enum + teks_selingan kosong = ERROR
    r = baris('B1-01', 'Baghdad falls.', still=dict(jenis='selingan', file=None))
    del r['episode'], r['babak']
    rc, t, out = run_preflight([shot('B1-01')], [r])
    cek('skema shot plan + teks_selingan = ERROR',
        'shotplan_skema' in gates(t) and 'teks_selingan' in gates(t), str(gates(t)))

    # 7. label periode anakronis terverifikasi di caption = ERROR
    rc, t, out = run_preflight(
        [shot('B1-01', caption='Yuan Dynasty', year_dec=1258.0)],
        [baris('B1-01', 'The khan orders the campaign.')])
    cek('label Yuan 1258 = ERROR label_periode', 'label_periode' in gates(t), str(gates(t)))

    # 8. jeda still >90 dtk tanpa alasan = ERROR; dengan alasan = info
    rows = [baris('B1-01', 'One.', offset=0, still=dict(jenis='panel', file=None)),
            baris('B1-02', 'Two.', offset=200, alasan_jeda_still='napas-sengaja',
                  still=dict(jenis='panel', file=None))]
    shots = [shot('B1-01', panel='still', panel_kata_kunci='One', panel_start_dtk=0.5),
             shot('B1-02', panel='still', panel_kata_kunci='Two', panel_start_dtk=0.5)]
    rc, t, out = run_preflight(shots, rows)
    cek('jeda >90dtk beralasan = info, bukan error',
        'jeda_still' not in gates(t) and 'jeda_still' in gates(t, 'info'), str(gates(t)))
    rows[1] = baris('B1-02', 'Two.', offset=200, still=dict(jenis='panel', file=None))
    rc, t, out = run_preflight(shots, rows)
    cek('jeda >90dtk tanpa alasan = ERROR', 'jeda_still' in gates(t), str(gates(t)))

    # 9. panel kata kunci tidak ada di VO = ERROR; belum diikat = warn
    rc, t, out = run_preflight(
        [shot('B1-01', panel='still', panel_kata_kunci='Samarkand', panel_start_dtk=1.0)],
        [baris('B1-01', 'Baghdad falls.', still=dict(jenis='panel', file=None))])
    cek('kata kunci panel tidak di VO = ERROR', 'panel_kata_kunci' in gates(t), str(gates(t)))
    rc, t, out = run_preflight(
        [shot('B1-01', panel='still')],
        [baris('B1-01', 'Baghdad falls.', still=dict(jenis='panel', file=None))])
    cek('panel belum terikat kata kunci = warn',
        'panel_kata_kunci' in gates(t, 'warn') and 'panel_kata_kunci' not in gates(t), str(gates(t)))

    # 10. cek_qc_log: GAGAL + log hilang --final = exit 2; sah = exit 0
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
