"""Gate aturan UJI cut/scene (vonis Skipper 2026-12-23 11:48
"Ikuti saran opus" atas usulan-aturan-cut-scene-opus-blok4-20261223).

Status: UJI, bukan kunci final. Semua temuan severity 'warn' —
bukan FAIL keras selama ASR/forced alignment belum jalan (detik
kata masih PERKIRAAN, R1 usulan Opus), dan tetap warn sesudahnya
sampai Skipper memvonis naik jadi aturan. Angka default di sini
cermin blok `aturan_uji_cut_scene` di config episode
(engines/atlas-chronicle-1258/episode-1258.yaml); config blok
boleh menimpa lewat style.aturan_uji_cut_scene.

Masukan: daftar shot dict (data-shot digabung baris shot_plan oleh
pemanggil). Field yang dibaca (semua opsional; yang belum
dinyatakan tidak dikarang):
  kode, level/mode/mode_rencana, visual_utama, panel/panel_jenis/
  panel_data{jenis}, durasi_shot_dtk/durasi_dtk/vo{durasi_dtk}/
  jeda_sesudah_dtk, beats (list angka detik ATAU dict
  {dtk|t|start_dtk|offset_dtk, jenis, kata}) / beat_dtk (list
  angka), alasan_hold_intim, panel_start_dtk, panel_end_dtk/
  panel_selesai_dtk, panel_durasi_dtk, panel_lanjut_dtk (panel
  dibawa melewati cut ke shot berikut, detik tambahan),
  panel_melintasi_zoom / panel_lintas ("zoom"|"cut-bersih"),
  transisi_dari_sebelumnya, kilas_balik (bool),
  caption_kilas_balik (teks), vo_teks_terkunci/teks,
  alasan_peta_diam, peta_diam_dtk.
Beat sah (R3): perubahan visual terikat kata VO. Beat ber-jenis
'idle' atau 'label-pop' tanpa kata tidak dihitung.
"""
import re

DEFAULT_UJI = {
    'status': 'uji',
    'severity': 'warn',
    'asr_sudah_jalan': False,
    'beat_still_panel_maks_dtk': 5.0,      # R4 still/panel per bingkai
    'hold_intim_maks_dtk': 7.0,            # R4 hold orang biasa beralasan
    'shot_panjang_dtk': 9.0,               # R5 shot >9 dtk
    'beat_min_shot_panjang': 3,            # R5 wajib >=3 beat
    'beat_pertama_maks_dtk': 1.5,          # R5 beat isi pertama sesudah cut
    'panel_durasi_min_dtk': {              # R9
        'T3': 3.5, 'P3': 3.0, 'A3': 4.0, 'chip': 1.5, 'still': 2.5},
    'peta_diam_warn_dtk': 3.0,             # R7 >3 dtk peringatan
    'peta_diam_alasan_dtk': 6.0,           # R7 >6 dtk wajib alasan
    'transisi_tactical_war': 'cut-bersih',  # matriks 2C
    'panel_melintasi_zoom': 'dilarang',    # R10; melintasi cut bersih boleh
    'caption_kilas_balik': 'wajib',        # R20
    'penanda_kilas_balik': [
        'years earlier', 'years before', 'before the siege',
        'long before', 'in earlier years', 'kilas balik'],
}


def _cfg(cfg):
    out = dict(DEFAULT_UJI)
    out['panel_durasi_min_dtk'] = dict(DEFAULT_UJI['panel_durasi_min_dtk'])
    for k, v in (cfg or {}).items():
        if k == 'panel_durasi_min_dtk' and isinstance(v, dict):
            out[k].update(v)
        elif v is not None:
            out[k] = v
    return out


def _angka(v):
    return float(v) if isinstance(v, (int, float)) else None


def _durasi_shot(s):
    for k in ('durasi_shot_dtk', 'durasi_dtk'):
        d = _angka(s.get(k))
        if d is not None:
            return d + (_angka(s.get('jeda_sesudah_dtk')) or 0.0)
    vo = s.get('vo') or {}
    d = _angka(vo.get('durasi_dtk')) if isinstance(vo, dict) else None
    if d is not None:
        return d + (_angka(s.get('jeda_sesudah_dtk')) or 0.0)
    return None


def _level(s):
    for k in ('level', 'mode', 'mode_rencana'):
        v = s.get(k)
        if isinstance(v, str) and v:
            return v.strip().lower()
    return ''


def _beats(s):
    """Detik beat sah terurut; None bila beat belum dinyatakan sama
    sekali (beda dari dinyatakan kosong)."""
    mentah = s.get('beats')
    if mentah is None:
        mentah = s.get('beat_dtk')
    if mentah is None:
        return None
    out = []
    for b in mentah or []:
        if isinstance(b, dict):
            jenis = str(b.get('jenis') or '').lower()
            if jenis == 'idle':
                continue
            if jenis in ('label-pop', 'label_pop') and not (
                    b.get('kata') or b.get('kata_vo')):
                continue  # R3: label pop tanpa kata VO bukan beat
            t = None
            for k in ('dtk', 't', 'start_dtk', 'offset_dtk'):
                t = _angka(b.get(k))
                if t is not None:
                    break
        else:
            t = _angka(b)
        if t is not None:
            out.append(t)
    return sorted(out)


def _still_panel(s):
    vu = str(s.get('visual_utama') or '').lower()
    if 'still' in vu or 'panel' in vu:
        return True
    return bool(s.get('panel') or s.get('panel_jenis')
                or s.get('panel_data'))


def _jenis_panel(s):
    kandidat = [s.get('panel_jenis'),
                (s.get('panel_data') or {}).get('jenis')
                if isinstance(s.get('panel_data'), dict) else None,
                s.get('panel'), s.get('panel_rencana')]
    for v in kandidat:
        if not isinstance(v, str):
            continue
        m = re.search(r'\b(T3|P3|A3)\b', v)
        if m:
            return m.group(1)
        if 'chip' in v.lower() or 'C3c' in v:
            return 'chip'
        if 'still' in v.lower():
            return 'still'
    return None


def _durasi_panel(s):
    d = _angka(s.get('panel_durasi_dtk'))
    if d is None:
        awal = _angka(s.get('panel_start_dtk'))
        akhir = _angka(s.get('panel_end_dtk'))
        if akhir is None:
            akhir = _angka(s.get('panel_selesai_dtk'))
        if awal is not None and akhir is not None:
            d = akhir - awal
    if d is not None:
        d += _angka(s.get('panel_lanjut_dtk')) or 0.0
    return d


def cek_cut_scene_uji(shots, cfg=None):
    """Temuan aturan uji cut/scene: list dict {shot, gate,
    severity='warn', msg}. Tidak pernah 'error' (uji, ASR belum
    jalan; naik jadi keras hanya atas vonis Skipper)."""
    c = _cfg(cfg)
    out = []

    def add(s, gate, msg):
        out.append(dict(shot=s.get('kode', '?'), gate=gate,
                        severity='warn', msg=msg))

    shots = list(shots or [])
    for i, s in enumerate(shots):
        dur = _durasi_shot(s)
        beats = _beats(s)
        n_beat = len(beats) if beats is not None else 0

        # R4: jarak antarbeat still/panel maks 5 dtk per bingkai
        # (hold intim beralasan maks 7 dtk).
        if _still_panel(s) and dur is not None:
            maks = (c['hold_intim_maks_dtk']
                    if str(s.get('alasan_hold_intim') or '').strip()
                    else c['beat_still_panel_maks_dtk'])
            if beats is None:
                if dur > maks:
                    add(s, 'beat_jarak_still_panel',
                        'still/panel %.1f dtk tanpa beats dinyatakan: '
                        'jarak antarbeat maks %.0f dtk/bingkai (R4 uji) '
                        'belum bisa dibuktikan; nyatakan beats terikat '
                        'kata VO di data-shot' % (dur, maks))
            else:
                titik = [0.0] + [t for t in beats if 0.0 < t < dur] + [dur]
                for a, b in zip(titik, titik[1:]):
                    if b - a > maks:
                        add(s, 'beat_jarak_still_panel',
                            'jarak beat still/panel %.1f dtk (%.1f-%.1f) '
                            '> maks %.0f dtk/bingkai (R4 uji); tambah '
                            'bingkai/beat terikat kata VO atau alasan '
                            'hold intim tertulis (maks %.0f dtk)'
                            % (b - a, a, b, maks,
                               c['hold_intim_maks_dtk']))

        # R5: shot >9 dtk wajib >=3 beat; beat isi pertama <=1,5 dtk.
        if dur is not None and dur > c['shot_panjang_dtk'] \
                and n_beat < c['beat_min_shot_panjang']:
            add(s, 'shot_panjang_beat',
                'shot %.1f dtk (>%.0f) hanya %d beat dinyatakan, '
                'wajib >=%d beat (R5 uji)%s'
                % (dur, c['shot_panjang_dtk'], n_beat,
                   c['beat_min_shot_panjang'],
                   '; beats belum dinyatakan' if beats is None else ''))
        if beats and beats[0] > c['beat_pertama_maks_dtk']:
            add(s, 'beat_pertama',
                'beat isi pertama di %.1f dtk, maks %.1f dtk sesudah '
                'cut (R5 uji)' % (beats[0], c['beat_pertama_maks_dtk']))

        # R9: durasi minimal tampil panel per jenis.
        jenis = _jenis_panel(s)
        dpan = _durasi_panel(s)
        if jenis and dpan is not None:
            minimum = c['panel_durasi_min_dtk'].get(jenis)
            if minimum is not None and dpan < minimum:
                add(s, 'panel_durasi_min',
                    'panel %s tampil %.1f dtk < minimal %.1f dtk '
                    '(R9 uji); bawa melewati cut bersih bila perlu'
                    % (jenis, dpan, minimum))

        # R10: panel boleh melintasi cut bersih, tidak melintasi zoom.
        lintas_zoom = s.get('panel_melintasi_zoom') is True \
            or str(s.get('panel_lintas') or '').lower() == 'zoom'
        if not lintas_zoom and i + 1 < len(shots):
            berikut = shots[i + 1]
            tr = str(berikut.get('transisi_dari_sebelumnya') or '').lower()
            akhir = _angka(s.get('panel_end_dtk'))
            if akhir is None:
                akhir = _angka(s.get('panel_selesai_dtk'))
            if 'zoom' in tr and dur is not None and akhir is not None \
                    and akhir > dur:
                lintas_zoom = True
        if lintas_zoom:
            add(s, 'panel_lintas_zoom',
                'panel melintasi zoom: panel boleh melintasi cut '
                'bersih sebagai penyangga, tidak boleh melintasi '
                'zoom (R10 uji); keluarkan panel >=0,3 dtk sebelum '
                'zoom mulai')

        # Matriks 2C: tactical->war cut bersih (base war generatif
        # != render tactical; zoom kontinu memaksa blend).
        if i > 0 and _level(shots[i - 1]) == 'tactical' \
                and _level(s) == 'war':
            tr = str(s.get('transisi_dari_sebelumnya') or '').strip()
            if tr != c['transisi_tactical_war']:
                add(s, 'transisi_tactical_war',
                    'transisi tactical->war %r: aturan uji cut bersih '
                    'dengan jangkar kota di titik layar sama, inset '
                    'berganti di frame cut (matriks 2C uji); '
                    'deklarasikan transisi_dari_sebelumnya=cut-bersih'
                    % (tr or 'belum dinyatakan'))

        # R20: caption kilas balik wajib di penanda mundur waktu.
        teks = ' '.join(str(s.get(k) or '') for k in
                        ('vo_teks_terkunci', 'teks', 'caption'))
        penanda = next((p for p in c['penanda_kilas_balik']
                        if p.lower() in teks.lower()), None)
        if (s.get('kilas_balik') is True or penanda) and not str(
                s.get('caption_kilas_balik') or '').strip():
            add(s, 'caption_kilas_balik',
                'kilas balik%s tanpa caption_kilas_balik: caption '
                'wajib di kata penanda mundur waktu, warna beda dari '
                'chip merah peristiwa, tanpa tahun bila tahun belum '
                'terverifikasi (R20 uji)'
                % (' (%r)' % penanda if penanda else ''))

        # R7: peta diam >3 dtk peringatan, >6 dtk wajib alasan. Diam
        # hanya dari peta_diam_dtk, atau durasi shot beralasan yang
        # tidak menyatakan aksi (definisi action Skipper 14:49).
        alasan = str(s.get('alasan_peta_diam') or '').strip()
        diam = _angka(s.get('peta_diam_dtk'))
        if diam is None and alasan and not (
                s.get('aksi_cerita')
                or str(s.get('aksi_peta') or '').strip()):
            diam = dur
        if diam is not None:
            if diam > c['peta_diam_alasan_dtk']:
                if not alasan:
                    add(s, 'peta_diam_tanpa_alasan',
                        'peta diam %.1f dtk (>%.0f) wajib alasan_peta_diam '
                        'tertulis atau ganti visual (R7)'
                        % (diam, c['peta_diam_alasan_dtk']))
            elif diam > c['peta_diam_warn_dtk']:
                add(s, 'peta_diam_peringatan',
                    'peta diam %.1f dtk (>%.0f): beri aksi bermakna atau '
                    'alihkan ke still (R7)' % (diam, c['peta_diam_warn_dtk']))
    return out
