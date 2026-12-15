#!/usr/bin/env python3
"""Bangun shot plan v3.6 segmen 06/07 (tanpa render/rekam).

Vonis Opus 2026-12-12 (konsultasi S6/S7): data-event v3.6 + pascaproses
lokal; plan builder bersama TIDAK diedit — registry diganti di memori.
Pascaproses hanya wash k/snapshot, polity_aktif, border, kamera,
marker_lampau padam per jendela, tahan panel ev_058.
S7 V186: teks pengganti wajib Opus review-ulang, MENUNGGU rekam izin
Skipper; berkas WAV sengaja tidak ada, durasi/onset taksir di vo-v36.
"""
import hashlib, importlib.util, json, sys, wave
from pathlib import Path

SEG = sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.name[-2:]
WS = Path('../../..'); BASE = WS / 'produksi-1204'
SEG_DIR = BASE / f'segmen-{SEG}'
data = json.loads((SEG_DIR / f'data-event-segmen-{SEG}.json').read_text())
v36 = data['v36']
tl = json.loads((SEG_DIR / 'vo-v36' / f'timeline-segmen-{SEG}.json').read_text())

spec = importlib.util.spec_from_file_location(
    'bangun_rencana_segmen',
    WS / 'redoctrine-video-skills/skills/story-and-shots/scripts/bangun_rencana_segmen.py')
brs = importlib.util.module_from_spec(spec); spec.loader.exec_module(brs)
brs.REGISTRI_SEGMENT[SEG] = {
    'segmen': f'segmen-{SEG}', 'versi_rencana': f'segmen-{SEG}-v36-draft-v1',
    'naskah': 'naskah-1204-v3.6-padat.md', 'vo_dir': 'vo-v36',
    'harapan': {'total': tl['total_segmen_dtk'], 'kilas_balik': [], 'lompat_maju': []}}

# Naskah v3.6 di disk masih memuat teks V186 lama; teks pengganti wajib
# Opus review-ulang belum masuk berkas naskah. Builder membaca naskah
# lewat Path.read_text: tambahkan teks pengganti di memori saja.
_real_path = brs.Path
class _Path(_real_path):
    def read_text(self, *a, **k):
        txt = super().read_text(*a, **k)
        if self.name == 'naskah-1204-v3.6-padat.md':
            baru = [r['teks'] for r in data['baris'] if r['id'] == 'V186']
            if baru and baru[0] not in txt:
                txt += '\n- **V186** [TEKS PENGGANTI WAJIB Opus review-ulang, menunggu rekam] — ' + baru[0] + '\n'
        return txt
brs.Path = _Path

# V186 belum terekam: wave.open untuk berkas yang sengaja tidak ada
# diganti durasi taksir timeline (plan ditandai menunggu rekam).
class _FakeWave:
    def __init__(self, dur): self._n = int(dur * 24000)
    def __enter__(self): return self
    def __exit__(self, *a): return False
    def getnframes(self): return self._n
    def getframerate(self): return 24000
_real_wave_open = wave.open
def _wave_open(path, mode='rb'):
    if not Path(path).exists():
        lid = Path(path).stem
        return _FakeWave(tl['timeline'][lid]['durasi_dtk'])
    return _real_wave_open(path, mode)
brs.wave = type('W', (), {'open': staticmethod(_wave_open)})

keluar = SEG_DIR / f'shot-plan-segmen-{SEG}.json'
plan = brs.bangun(SEG, str(keluar), str(BASE), jeda_ekor=True,
                  cue_rentang_suara=True, wash_sudah=v36['wash_sudah'])

# ---- pascaproses v36 (wash dipersempit + zoom Opus)
grup = {}
for g in v36['jendela_event']:
    for e in g: grup[e] = set(g)
shots = {s['baris'][0]: s for s in plan['shots']}
for s in plan['shots']:
    lid = s['baris'][0]; mt = s['mt']
    mt['k'] = dict(v36['wash'][lid]['k'])
    mt['polity_aktif'] = list(v36['polity_aktif'][lid])
    mt['border_tampak'] = list(v36['border'][lid])
    snap = (v36.get('wash_snapshot') or {}).get(lid)
    if snap: mt['wash_snapshot'] = dict(snap)
    else: mt.pop('wash_snapshot', None)
    slug = (v36.get('wash_slug') or {}).get(lid)
    if slug and isinstance(mt.get('wash'), dict):
        mt['wash'] = dict(mt['wash'], slug=slug)
    # marker lampau padam per pergantian jendela (akar label Ghurid
    # dituntut di shot China: alias marker_lampau Lahore)
    cur = next((e['id'] for e in data['events'] if lid in e['lines']), mt.get('event'))
    mt['marker_lampau'] = [m for m in mt.get('marker_lampau', [])
                           if m.get('ev') in grup.get(cur, set())]
    kam = dict(v36['kamera'][lid]); mulai_kata = kam.pop('mulai_kata', None)
    if mulai_kata:
        pos = s['teks'].index(mulai_kata)
        kam['mulai_s'] = round(s['t_mulai_s'] + (s.get('jeda_pra_vo_dtk') or 0)
                               + s['onset_s'] + pos / len(s['teks']) * s['durasi_wav_dtk'], 3)
    else:
        kam['mulai_s'] = s['t_mulai_s']
    kam['drift_pct_per_dtk'] = 0.0
    kam['easing'] = 'sine_in_out'
    mt['kamera'] = kam
    aktif = sum(1 for v in mt['k'].values() if v == 1)
    lampau = sum(1 for v in mt['k'].values() if v == 0.45)
    assert aktif <= 2 and lampau <= 2, (lid, mt['k'])

for s in plan['shots']:
    ev_id = next((e['id'] for e in data['events'] if s['baris'][0] in e['lines']), None)
    if ev_id in (v36.get('panel_x_override') or {}):
        s['mt']['transisi']['panel_x'] = v36['panel_x_override'][ev_id]
for ev_id in (v36.get('panel_tahan_penuh') or []):
    sh = next(s for s in plan['shots'] if s.get('event') and s['event']['id'] == ev_id)
    for p in (sh['event']['panel'], sh['mt']['panel']):
        p['tahan_dtk'] = p['tampil_dtk']; p['fase_peta_dtk'] = 0.0
for ev_id, baris in (v36.get('panel_tahan_sampai_baris') or {}).items():
    sh = next(s for s in plan['shots'] if s.get('event') and s['event']['id'] == ev_id)
    masuk = sh['event']['panel']['masuk_s_aktual']
    tahan = round(shots[baris]['t_mulai_s'] - masuk, 3)
    tampil = sh['event']['panel']['tampil_dtk']
    for p in (sh['event']['panel'], sh['mt']['panel']):
        p['tahan_dtk'] = tahan; p['fase_peta_dtk'] = round(tampil - tahan, 3)

plan['naskah']['sha256'] = hashlib.sha256(
    (BASE / 'naskah/naskah-1204-v3.6-padat.md').read_bytes()).hexdigest()
plan['v36'] = {'catatan': v36['catatan'], 'wash_sudah': v36['wash_sudah'],
               'sumber': 'vonis Opus konsultasi S6/S7 2026-12-12; terapkan-v36.py'}
if SEG == '07':
    plan['vo_menunggu_rekam'] = [{'baris': 'V186',
        'status': 'MENUNGGU-REKAM-IZIN-SKIPPER',
        'teks': [r['teks'] for r in data['baris'] if r['id'] == 'V186'][0],
        'durasi_taksir_dtk': tl['timeline']['V186']['durasi_dtk'],
        'catatan': 'rekaman vo-v3.6/V186.wav teks lama salah, jangan dipakai; berkas vo-v36/V186.wav sengaja tidak ada'}]
keluar.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + '\n')
kaki = sum(2 if s['mt']['kamera'].get('transit_z') else
           (1 if s['mt']['kamera']['zoom'] != s['mt']['kamera']['zoom_dari'] else 0)
           for s in plan['shots'])
print(f"plan v3.6 segmen-{SEG}: {len(plan['shots'])} shot, total {plan['target_durasi']} dtk, "
      f"kaki zoom {kaki} ({kaki/(plan['target_durasi']/60):.2f}/menit)")
