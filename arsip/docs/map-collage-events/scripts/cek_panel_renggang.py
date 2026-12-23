"""Gerbang panel renggang (v10, Opus review asli S1 v9 Temuan 2, 2026-12-12).
Aturan: tidak boleh ada frame kosong antar-panel. Celah pembulatan
(0 < masuk panel berikut - tampil panel ini <= 0,1 dtk) WAJIB dijembatani
penahanan panel; celah disengaja (>0,1 dtk, beat peta) bukan pelanggaran.

Cara: dari plan, cari pasangan panel berurutan dengan celah pembulatan; untuk
tiap frame celah, bandingkan piksel wilayah panel (kotak PANEL_BOX) dengan
frame tepat sebelumnya. Panel yang ditahan membeku (prog 1,0, alpha penuh)
sehingga wilayah itu nyaris identik; panel yang hilang menampakkan peta
(selilih besar). Ambang 8,0 (rerata |selisih| per kanal, 0-255) — jauh di atas
noise kompresi H.264 antar-frame statis (~1-3), jauh di bawah pergantian
panel-ke-peta (~20-50).

Uji negatif (manual): jalankan pada video v9 (celah f246/f1268/f1909/f5101
kosong) -> harus GAGAL; pada v10 -> harus LOLOS.

Pakai: python3 cek_panel_renggang.py --plan shot-plan-segmen-01.json \
    --video segmen-01-v10.mp4 [--hasil gerbang-v10/cek_panel_renggang.json]
"""
import argparse, json, os, subprocess, sys, tempfile

import numpy as np
from PIL import Image

FPS = 30
# Wilayah panel (PANEL_BOX nominal, dipangkas ke dalam dari tepi sobek).
REG = (30, 160, 660, 490)
AMBANG = 8.0
BATAS_CELAH = 0.1


def panel_plan(plan):
    """[(masuk, tampil_end, shot, ev)] panel berurutan waktu."""
    out = []
    for sh in plan.get('shots', []):
        ev = sh.get('event') or {}
        p = ev.get('panel') or {}
        if not p:
            continue
        masuk = p.get('masuk_s_aktual') or p['masuk_s']
        out.append((masuk, masuk + p['tampil_dtk'], sh['id'], ev['id']))
    out.sort()
    return out


def celah_pembulatan(panels):
    """[(frame, shot_sebelum, shot_sesudah, celah_dtk)] frame di dalam celah."""
    out = []
    for (m0, e0, s0, _), (m1, _e1, s1, _) in zip(panels, panels[1:]):
        gap = m1 - e0
        if 0 < gap <= BATAS_CELAH:
            f0 = int(np.floor(e0 * FPS))
            f1 = int(np.ceil(m1 * FPS)) - 1
            for fi in range(max(f0, 0), f1 + 1):
                out.append((fi, s0, s1, gap))
    return out


def ambil_frame(video, fi, tmp):
    p = os.path.join(tmp, 'f%05d.png' % fi)
    if not os.path.exists(p):
        subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(fi / FPS),
                        '-i', video, '-frames:v', '1', '-y', p], check=True)
    return np.asarray(Image.open(p).convert('RGB'), dtype=np.float32)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--plan', required=True)
    ap.add_argument('--video', required=True)
    ap.add_argument('--hasil', default='')
    ap.add_argument('--video-lama', default='',
                    help='video pembanding (uji negatif): harus GAGAL di celah yang sama')
    a = ap.parse_args()
    plan = json.load(open(a.plan, encoding='utf-8'))
    panels = panel_plan(plan)
    celah = celah_pembulatan(panels)
    print('panel: %d, celah pembulatan: %d frame %s'
          % (len(panels), len(celah), [(c[0], c[1] + '->' + c[2]) for c in celah]))
    hasil = {'celah_frame': [], 'gagal': []}
    with tempfile.TemporaryDirectory() as tmp:
        # Kelompokkan frame celah menjadi run berurutan; tiap frame dalam run
        # dibandingkan ke frame TERAKHIR SEBELUM run (bukan ke pendahulu
        # langsung — pendahulu dalam run yang sama juga kosong bila panel
        # hilang, sehingga selisihnya ~0 dan lolos palsu).
        runs = []
        for c in celah:
            if runs and c[0] == runs[-1][-1][0] + 1:
                runs[-1].append(c)
            else:
                runs.append([c])
        for run in runs:
            ref = ambil_frame(a.video, run[0][0] - 1, tmp)
            for fi, s0, s1, gap in run:
                cur = ambil_frame(a.video, fi, tmp)
                x0, y0, x1, y1 = REG
                d = float(np.abs(cur[y0:y1, x0:x1] - ref[y0:y1, x0:x1]).mean())
                ok = d <= AMBANG
                print('  f%-5d %s->%s celah=%.3f dtk selisih-panel=%.2f %s'
                      % (fi, s0, s1, gap, d, 'OK' if ok else 'GAGAL (panel hilang?)'))
                hasil['celah_frame'].append(
                    {'frame': fi, 'dari': s0, 'ke': s1, 'celah_dtk': round(gap, 3),
                     'selisih': round(d, 2), 'lolos': ok})
                if not ok:
                    hasil['gagal'].append(fi)
    n_gagal = len(hasil['gagal'])
    print('CEK_PANEL_RENGGANG: %s (%d/%d frame celah lolos)'
          % ('LOLOS' if n_gagal == 0 else 'GAGAL', len(celah) - n_gagal, len(celah)))
    if a.hasil:
        json.dump(hasil, open(a.hasil, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return 0 if n_gagal == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
