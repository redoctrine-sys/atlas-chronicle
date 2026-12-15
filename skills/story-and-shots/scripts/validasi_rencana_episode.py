#!/usr/bin/env python3
"""Validasi rencana episode penuh (S-3 Tahap 0, langkah 5d).

Menggabungkan empat pemeriksaan atas keadaan 10 segmen sekarang:
  1. rencana_cek.py lint per segmen (subprocess `lint <plan>`; segmen
     tanpa shot-plan -> TIDAK TERUKUR, bukan LOLOS).
  2. Rantai onset episode: jumlah total segmen == total_episode_dtk,
     tiap mulai == akhir segmen sebelumnya (tanpa celah/tumpang tindih),
     dan ujung plan (shot terakhir) == total segmen di rantai.
  3. SRT melewati ujung audio: cue terakhir SRT vs durasi _vo.wav
     (ffprobe); selisih >0 = GAGAL (temuan Opus S-3: S1 +0,176,
     S2 +0,133, S3 +0,133 dtk). Segmen tanpa SRT/wav -> TIDAK TERUKUR.
  4. Jeda ekor segmen 0,637 dtk: celah antar segmen di rantai onset
     (mulai segmen berikut - akhir segmen ini) harus 0,637 dtk —
     temuan Opus S-3: jeda ini HILANG di tiap batas (celah 0,000).
     Juga dilaporkan ekor dalam-segmen (ujung plan - akhir shot
     terakhir; 0,000 berarti shot terakhir berakhir tepat di ujung).

Keluar: ringkasan per segmen + per batas, lalu satu baris
VALIDASI_EPISODE: LOLOS/GAGAL + hitungan. Exit 0=LOLOS, 1=GAGAL,
2=tidak bisa jalan. --hasil menulis JSON rinci.

Contoh:
  validasi_rencana_episode.py --produksi ~/workspace/produksi-1204 \
      --rantai ~/workspace/produksi-1204/rantai-onset-episode-20261211.json
"""
import argparse
import json
import os
import re
import subprocess
import sys

RENCANA_CEK = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rencana_cek.py')
JEDA_EKOR_DTK = 0.637
TOL = 0.001


def ffprobe_durasi(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries',
                          'format=duration', '-of', 'csv=p=0', path],
                         capture_output=True, text=True)
    if out.returncode != 0:
        return None
    try:
        return float(out.stdout.strip())
    except ValueError:
        return None


def srt_akhir(path):
    txt = open(path, encoding='utf-8').read()
    times = re.findall(r'(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)', txt)
    if not times:
        return None, 0

    def conv(a, b, c, d):
        return int(a) * 3600 + int(b) * 60 + int(c) + int(d) / 1000

    ends = [conv(*t[4:]) for t in times]
    return max(ends), len(times)


def lint_plan(plan_path):
    """Jalankan rencana_cek.py lint; kembalikan (status, ringkasan)."""
    out = subprocess.run([sys.executable, '-I', RENCANA_CEK, 'lint', plan_path],
                         capture_output=True, text=True)
    teks = (out.stdout + out.stderr).strip()
    baris = [b for b in teks.splitlines() if b.strip()]
    ringkas = baris[-1] if baris else '(tanpa keluaran)'
    if out.returncode == 0:
        return 'LOLOS', ringkas
    return 'GAGAL', ringkas


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--produksi', default=os.environ.get("PRODUKSI_1204", os.path.join(os.path.expanduser("~/workspace"), "produksi-1204")))
    ap.add_argument('--rantai', default=None,
                    help='rantai onset episode JSON (bawaan: <produksi>/rantai-onset-episode-20261211.json)')
    ap.add_argument('--hasil', default=None)
    args = ap.parse_args(argv)

    rantai_path = args.rantai or os.path.join(args.produksi, 'rantai-onset-episode-20261211.json')
    if not os.path.exists(rantai_path):
        print(f'TIDAK BISA JALAN: rantai onset tidak ditemukan: {rantai_path}')
        return 2
    rantai = json.load(open(rantai_path))
    segmen_rantai = rantai['segmen']
    total_rantai = float(rantai['total_episode_dtk'])

    gagal, peringatan, tidak_terukur = [], [], []
    hasil = {'rantai': rantai_path, 'segmen': {}, 'batas': [], 'lint': {}}

    # --- 1+2+3+4 per segmen ---
    for entri in segmen_rantai:
        nama = entri['segmen']            # 'S1'
        nn = nama[1:].zfill(2)            # '01'
        dseg = os.path.join(args.produksi, f'segmen-{nn}')
        rec = {'mulai': entri['mulai_episode_dtk'], 'total_rantai': entri['total_dtk'],
               'akhir': entri['akhir_episode_dtk']}
        hasil['segmen'][nama] = rec

        # 1. lint plan
        plan_path = os.path.join(dseg, f'shot-plan-segmen-{nn}.json')
        if not os.path.exists(plan_path):
            rec['lint'] = 'TIDAK TERUKUR (tanpa shot-plan)'
            tidak_terukur.append(f'{nama} lint: tanpa shot-plan')
            hasil['lint'][nama] = 'TIDAK TERUKUR'
        else:
            status, ringkas = lint_plan(plan_path)
            rec['lint'] = f'{status}: {ringkas}'
            hasil['lint'][nama] = status
            if status == 'GAGAL':
                gagal.append(f'{nama} lint: {ringkas}')
            # 2b. ujung plan vs total rantai
            plan = json.load(open(plan_path))
            shots = plan['shots']
            ujung_plan = max(float(s['t_selesai_s']) for s in shots)
            awal_plan = min(float(s['t_mulai_s']) for s in shots)
            rec['plan_awal'] = awal_plan
            rec['plan_akhir'] = ujung_plan
            rec['ekor_dalam_segmen'] = round(ujung_plan - float(shots[-1]['t_selesai_s']), 3)
            if abs(ujung_plan - entri['total_dtk']) > TOL:
                gagal.append(f"{nama} ujung plan {ujung_plan:.3f} != total rantai {entri['total_dtk']:.3f}")
            if abs(awal_plan) > TOL:
                gagal.append(f'{nama} plan tidak mulai di 0,0 (mulai {awal_plan:.3f})')
            # celah/tumpang tindih antar shot di dalam segmen
            for a, b in zip(shots, shots[1:]):
                if abs(float(b['t_mulai_s']) - float(a['t_selesai_s'])) > TOL:
                    gagal.append(f"{nama} celah/tumpang {a['id']}->{b['id']}: "
                                 f"{float(a['t_selesai_s']):.3f} vs {float(b['t_mulai_s']):.3f}")

        # 3. SRT vs ujung audio
        srt_calon = sorted(f for f in os.listdir(dseg) if f.endswith('.srt')) if os.path.isdir(dseg) else []
        wav_calon = [f for f in os.listdir(os.path.join(dseg, 'render'))
                     if f.endswith('_vo.wav')] if os.path.isdir(os.path.join(dseg, 'render')) else []
        if not srt_calon or not wav_calon:
            rec['srt_vs_audio'] = ('TIDAK TERUKUR (tanpa SRT/render: '
                                   f"SRT={len(srt_calon)}, wav={len(wav_calon)})")
            tidak_terukur.append(f'{nama} SRT-vs-audio: tanpa SRT/render')
        else:
            # versi terbaru (v tertinggi) sebagai acuan produksi
            srt_path = os.path.join(dseg, srt_calon[-1])
            wav_path = os.path.join(dseg, 'render', wav_calon[-1])
            akhir_srt, n_cue = srt_akhir(srt_path)
            dur_audio = ffprobe_durasi(wav_path)
            rec['srt'] = os.path.basename(srt_path)
            rec['srt_akhir'] = akhir_srt
            rec['audio'] = os.path.basename(wav_path)
            rec['audio_durasi'] = dur_audio
            if akhir_srt is None or dur_audio is None:
                rec['srt_vs_audio'] = 'TIDAK TERUKUR (gagal baca SRT/audio)'
                tidak_terukur.append(f'{nama} SRT-vs-audio: gagal baca')
            else:
                selisih = round(akhir_srt - dur_audio, 3)
                rec['srt_lewat_audio'] = selisih
                if selisih > TOL:
                    gagal.append(f'{nama} SRT melewati ujung audio +{selisih:.3f} dtk '
                                 f'(SRT {akhir_srt:.3f} vs audio {dur_audio:.3f})')
                elif selisih < -TOL:
                    peringatan.append(f'{nama} SRT berakhir {abs(selisih):.3f} dtk sebelum ujung audio')

    # --- 2. rantai onset: total + kontinuitas batas ---
    jumlah = round(sum(float(e['total_dtk']) for e in segmen_rantai), 3)
    if abs(jumlah - total_rantai) > TOL:
        gagal.append(f'total rantai {total_rantai:.3f} != jumlah segmen {jumlah:.3f}')
    for a, b in zip(segmen_rantai, segmen_rantai[1:]):
        celah = round(float(b['mulai_episode_dtk']) - float(a['akhir_episode_dtk']), 3)
        rec_batas = {'dari': a['segmen'], 'ke': b['segmen'], 'celah_dtk': celah}
        hasil['batas'].append(rec_batas)
        if abs(celah) > TOL:
            gagal.append(f"batas {a['segmen']}->{b['segmen']}: celah/tumpang {celah:+.3f} dtk")
        # 4. jeda ekor segmen
        if abs(celah - JEDA_EKOR_DTK) > TOL:
            gagal.append(f"batas {a['segmen']}->{b['segmen']}: jeda ekor {celah:.3f} dtk, "
                         f'harus {JEDA_EKOR_DTK:.3f} dtk (temuan Opus S-3: hilang)')

    # --- laporan ---
    print('== validasi rencana episode ==')
    print(f'rantai: {rantai_path} (total {total_rantai:.3f} dtk, {len(segmen_rantai)} segmen)')
    for nama, rec in hasil['segmen'].items():
        print(f"-- {nama}: rantai {rec['mulai']:.3f}..{rec['akhir']:.3f} "
              f"(total {rec['total_rantai']:.3f}); lint: {rec.get('lint', '-')}; "
              f"plan: {rec.get('plan_awal', '-')}..{rec.get('plan_akhir', '-')}; "
              f"SRT-vs-audio: {rec.get('srt_lewat_audio', rec.get('srt_vs_audio', '-'))}")
    print(f'-- batas antar segmen: {len(hasil["batas"])} batas, '
          f'celah {[b["celah_dtk"] for b in hasil["batas"]]}; '
          f'jeda ekor yang dituntut: {JEDA_EKOR_DTK:.3f} dtk')
    for g in gagal:
        print(f'   GAGAL [{g}]')
    for p in peringatan:
        print(f'   PERINGATAN [{p}]')
    for t in tidak_terukur:
        print(f'   TIDAK TERUKUR [{t}]')
    status = 'GAGAL' if gagal else 'LOLOS'
    print(f'VALIDASI_EPISODE: {status} — {len(gagal)} pelanggaran, '
          f'{len(peringatan)} peringatan, {len(tidak_terukur)} tidak-terukur')
    hasil.update({'status': status, 'pelanggaran': gagal, 'peringatan': peringatan,
                  'tidak_terukur': tidak_terukur})
    if args.hasil:
        json.dump(hasil, open(args.hasil, 'w'), indent=1, ensure_ascii=False)
        print('hasil JSON:', args.hasil)
    return 0 if status == 'LOLOS' else 1


if __name__ == '__main__':
    sys.exit(main())
