"""Adapter tipis builder episode (map-collage/anim_3menit.py) untuk uji 30 dtk V001-V004.

Builder pilot terikat ke shot_plan.json pilot (SH001-SH030, prolog roll-call). Adapter
ini TIDAK menyalin logika render: ia mengimpor anim_3menit lalu mengganti
global yang dibaca fungsinya (plan, shot, panel, cue, rel, kamera) dengan plan
uji 30 dtk. Semua frame/rel/panel/subtitle tetap digambar fungsi builder.
Penggantian (dicatat di catatan build):
  - PLAN/SHOTS/ALL_SHOTS = shot-plan-30s-opus.json; T_END 30,0; PROLOG_END 0 (tanpa roll-call).
  - PIN_IN_PLAN/PULSES_PLAN kosong; ANCHOR_IN_PLAN 0 (anchor Konstantinopel sejak frame 0, K11).
  - MARKER_LATLON + Constantinople = CONST_LL builder; EVENT_COL/MASK_KEY + Bizantium
    (warna L12 (122,52,132), mask-byzantine-v4.png).
  - STILL_DIR = still-tautan/ (symlink pnl-s0N.png -> still bersama, read-only).
  - CARDS['prolog'] kosong (tidak ada kartu prolog di cold open).
  - Keluaran ke MC_OUT = folder uji (bukan map-collage/out).
Jalankan: python3 skrip/anim_30s_opus.py [--frames 30,300]
"""
import os, sys, json
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ['MC_WORK'] = '../../external/map-collage'
os.environ['MC_OUT'] = os.path.join(HERE, 'render')
os.environ['MC_LABEL_DINAMIS_DETAIL'] = os.path.join(HERE, 'label-dinamis-detail-30s.json')
os.makedirs(os.environ['MC_OUT'], exist_ok=True)
sys.path.insert(0, '../../external/map-collage')
os.chdir('../../external/map-collage')
import anim_3menit as A
from PIL import Image

PLAN = json.load(open(os.path.join(HERE, 'shot-plan-30s-opus.json'), encoding='utf-8'))
A.PLAN = PLAN
A.SHOTS = PLAN['shots']
A.ALL_SHOTS = PLAN['shots']
A.SHOT_BY_ID = {s['id']: s for s in A.SHOTS}
A.T_END = PLAN['target_durasi']
A.NFRAMES = int(round(A.T_END * A.FPS))
A.PROLOG_END = 0.0
A.STILL_DIR = os.path.join(HERE, 'still-tautan')
A.MARKER_LATLON = dict(A.MARKER_LATLON, Constantinople=A.CONST_LL)
A.EVENT_COL['byzantine-empire'] = (122, 52, 132)
A.MASK_KEY['byzantine-empire'] = 'byzantine'

# --- EV_INFO / PANELS (logika sama dengan blok modul builder, dijalankan ulang atas plan uji)
A.EV_INFO.clear(); A.PANELS.clear()
for sh in A.SHOTS:
    ev = sh.get('event') or {}
    if not ev:
        continue
    p = ev.get('panel') or {}
    mk = ((sh.get('mt') or {}).get('marker') or [{}])[0]
    kind, loc = mk.get('jenis', 'other'), mk.get('lokasi')
    rel = ev.get('rel') or {}
    if rel:
        date, judul, fam = rel.get('tanggal', ''), rel.get('teks', ''), rel.get('keluarga', '-')
    else:
        date, judul, fam = ev.get('ticker') or '', p.get('judul', ''), ev.get('keluarga', '-')
    ticker = ev.get('ticker') or date or ''
    A.EV_INFO[ev['id']] = dict(date=date, judul=judul, fam=fam, kind=kind,
                               year=A.rail2.yr(ticker), marker_ll=A.MARKER_LATLON.get(loc),
                               ticker=ticker, kilas_balik=bool(rel.get('kilas_balik', False)),
                               pendamping_dari=ev.get('pendamping_dari'))
    if p:
        if not mk.get('tag'):
            raise RuntimeError('BLOKIR B2-b: marker shot %s tanpa tag' % sh['id'])
        A.PANELS.append(dict(shot=sh['id'], ev=ev['id'], masuk=p.get('masuk_s_aktual') or p['masuk_s'],
                             tahan=p['tahan_dtk'], tampil=p['tampil_dtk'], fase_peta=p['fase_peta_dtk'],
                             gerak=p['gerak'], aset=p['aset'], judul=p['judul'], teks=p['teks'],
                             label_ai=p.get('label_ai', False), asal=p.get('asal'), kredit=p.get('kredit'),
                             fam=fam, ticker=ticker, marker_ll=A.MARKER_LATLON.get(loc), kind=kind,
                             tag=mk['tag'], marker=dict(mk)))
A.PANEL_BY_EV.clear(); A.PANEL_BY_EV.update({p['ev']: p for p in A.PANELS})

A.CUES.clear()
for sh in A.SHOTS:
    for c in (sh.get('subtitle') or {}).get('cues', []):
        A.CUES.append((c['mulai_s'], c['selesai_s'], c['teks']))
A.CUES.sort()

# --- rel v6.5 dari plan uji
A.EV_FULL.clear()
for s in A.ALL_SHOTS:
    ev = s.get('event') or {}
    if not ev or ev['id'] in A.EV_FULL:
        continue
    rel = ev.get('rel') or {}
    mk = ((s.get('mt') or {}).get('marker') or [{}])[0]
    A.EV_FULL[ev['id']] = dict(date=rel.get('tanggal') or ev.get('ticker') or '',
                               judul=rel.get('teks') or (ev.get('panel') or {}).get('judul') or '',
                               fam=rel.get('keluarga') or ev.get('keluarga') or '-',
                               kind=mk.get('jenis', 'other'), year=A.rail2.tahun_cerita(ev),
                               kb=bool(rel.get('kilas_balik', False)), lm=bool(rel.get('lompat_maju', False)))
A.MODE_OUT_RUNS = A._hitung_mode_runs(A.ALL_SHOTS)
A._T_EP = A.ALL_SHOTS[-1]['t_selesai_s']
A.MODE_SWITCHES = sorted([(a, 'out', s0) for a, _b, s0, _s1 in A.MODE_OUT_RUNS if a > 0] +
                         [(b, 'in', s1) for _a, b, _s0, s1 in A.MODE_OUT_RUNS if b < A._T_EP])
A.PIN_IN_PLAN = {}
A.PULSES_PLAN = []
A.ANCHOR_IN_PLAN = 0.0
A._CUES = sorted(set(s['t_mulai_s'] for s in A.ALL_SHOTS))


_title_card_asli = A.m3.title_card


def _title_card_tanpa_tanggal(date, lines, seed=3, typed=None, width=380):
    """Pointer topik tanpa tanggal (map-timeline §4 butir tanggal (5)): builder selalu
    menempel tag tanggal, juga bila teks kosong (kotak terakota kosong). Bila date
    kosong, tag tidak ditempel; selain itu sama persis dengan collage.title_card."""
    if date:
        return _title_card_asli(date, lines, seed=seed, typed=typed, width=width)
    f = A.font('serif', 30, 560)                       # = collage.title_card tanpa tag
    lh = 34
    c = Image.new('RGBA', (width, 26 + lh * len(lines) + 14), A.PAPER + (255,))
    d = A.ImageDraw.Draw(c)
    for i, ln in enumerate(lines):
        d.text((18, 30 + i * lh), ln, font=f, fill=A.INK)
    card = A.paper_piece(c, seed, edge=0, jag=2.0)
    out = Image.new('RGBA', (card.width, card.height + 6), (0, 0, 0, 0))
    out.alpha_composite(card, (0, 6))
    return out


A.m3.title_card = _title_card_tanpa_tanggal


def build_cards():
    A.CARDS['prolog'] = Image.new('RGBA', (1, 1), (0, 0, 0, 0))
    seen = {}
    for sh in A.SHOTS:
        ev = (sh.get('event') or {}).get('id')
        if ev and ev not in seen:
            seen[ev] = sh['t_mulai_s'] + sh['onset_s']
            info = A.EV_INFO[ev]
            A.CARDS[ev] = A.m3.card_with_family(info['ticker'], [info['judul']], info['fam'], 43 + len(seen))
    A.CARD_IN.clear(); A.CARD_IN.update(seen)


_build_panel_pieces_asli = A.build_panel_pieces


def build_panel_pieces():
    _build_panel_pieces_asli()
    for p in A.PANELS:                      # pointer topik tanpa tanggal: tanpa tag tanggal kosong
        if not p['ticker']:
            A.PANEL_PIECES[p['ev']]['datetag'] = Image.new('RGBA', (1, 1), (0, 0, 0, 0))


def build_prolog_tiles():
    A.AK.build()          # CAM0_S + aset AK; tile roll-call prolog tidak dipakai (PROLOG_END 0)


# urutan init builder (main() anim_3menit) memanggil nama-nama ini lewat modul builder;
# gerbang (cek_leader.Mesin/inisialisasi) memanggil urutan yang sama.
A.build_prolog_tiles = build_prolog_tiles
A.build_panel_pieces = build_panel_pieces
A.build_cards = build_cards


def main():
    import argparse, shutil
    ap = argparse.ArgumentParser()
    ap.add_argument('--frames', default='')
    args = ap.parse_args()
    print('mode runs:', A.MODE_OUT_RUNS, 'switches:', A.MODE_SWITCHES, flush=True)
    A.build_prolog_tiles()
    A.build_panel_pieces()
    A.build_dyn_intervals()
    A.build_cards()
    A.CAM_KEYS = A.build_camera_keys()
    print('camera keys:', A.CAM_KEYS, 'panels:', len(A.PANELS), 'dyn:', len(A.DYN_INTERVALS), flush=True)
    if args.frames:
        A.qc_frames([int(x) for x in args.frames.split(',') if x.strip()])
        return
    A.render_all()
    wav = A.build_audio()
    final = A.mux(wav)
    dst = os.path.join(HERE, 'video-30s-opus.mp4')
    shutil.copyfile(final, dst)
    print('loudness (ukur saja):', A.loudness(dst), flush=True)
    print('SELESAI', dst, flush=True)


if __name__ == '__main__':
    main()
else:
    # diimpor gerbang (--builder anim_30s_opus): modul yang diperiksa = builder anim_3menit
    # yang sudah diikat ke plan uji ini, supaya pembungkus gerbang menempel di namespace
    # yang benar-benar dipakai frame().
    sys.modules[__name__] = A
