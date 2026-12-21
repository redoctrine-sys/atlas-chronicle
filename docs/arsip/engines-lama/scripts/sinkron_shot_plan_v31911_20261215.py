#!/usr/bin/env python3
"""Sinkron shot_plan.json ke naskah terkunci v3.19.11, terstruktur per blok.
Render nanti per blok: tiap blok punya offset lokal 0 + offset global.
Tidak merender apa pun."""
import json, re, os, wave, hashlib, shutil
from difflib import SequenceMatcher

BASE = os.path.expanduser('~/workspace/produksi-1204')
def P(*a): return os.path.join(BASE, *a)

script = open(P('naskah/naskah-1204-v3.19.11-stage.md')).read().split('## Lampiran A')[0]

# --- parse naskah: babak, blok, baris, [NAPAS] sesudah baris ---
rows, babak, blok, blok_no = [], None, 'PROLOG', 0
pending_napas = []
for line in script.splitlines():
    m = re.match(r'^## (BABAK .*|PROLOG.*)$', line)
    if m: babak = m.group(1); continue
    m = re.match(r'^### Blok (\d+) — (.*?)(?: — TERKUNCI.*)?$', line)
    if m: blok_no = int(m.group(1)); blok = f'Blok {blok_no} — {m.group(2)}'; continue
    m = re.match(r'^- \*\*([A-Z0-9\-]+)\*\* \[TAHUN: ([^\]]+)\] — (.*)$', line)
    if m:
        if m.group(1).startswith('P') and blok_no == 0: blok, babak = 'PROLOG', babak or 'PROLOG'
        rows.append(dict(kode=m.group(1), tahun_layar=m.group(2), teks=m.group(3).strip(),
                         babak=babak, blok=blok, blok_nomor=blok_no, napas_sesudah=[]))
        continue
    if '[NAPAS' in line and rows:
        rows[-1]['napas_sesudah'].append(line.strip().strip('- ').strip())
assert len(rows) == 347, len(rows)

# --- VO: manifest baru 201 + cocok teks ke shot plan lama + prolog wav ---
newman = {b['id']: (b,'vo-blok11-21-20261215') for b in json.load(open(P('vo-blok11-21-20261215/manifest.json')))['baris']}
newman.update({b['id']: (b,'vo-blok2-10-20261215') for b in json.load(open(P('vo-blok2-10-20261215/manifest.json')))['baris']})
# Perbaikan 36 baris stok lama beda teks (audit 2026-12-15): prioritas tertinggi.
newman.update({b['id']: (b,'vo-perbaikan-36-20261215') for b in json.load(open(P('vo-perbaikan-36-20261215/manifest.json')))['baris']})
old = json.load(open(P('shot_plan.json.bak-pre-sinkron-v31911-20261215')))
def norm(s): return re.sub(r'[^a-z0-9 ]', '', s.lower()).split()
old_by_text = [(norm(b['teks']), b) for b in old['baris']]
def wav_dur(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()

vo_missing = []
for r in rows:
    if r['kode'] in newman:
        b, vofolder = newman[r['kode']]
        r['vo'] = dict(file=f"{vofolder}/{b['file']}", durasi_dtk=b['durasi_dtk'],
                       onset_dtk=b.get('onset_dtk'), speed=92, status='terukur',
                       sumber=f'{vofolder}/manifest.json')
        continue
    pw = P('vo-prolog-terkunci-20261214', r['kode'] + '.wav')
    if r['blok_nomor'] == 0 and os.path.exists(pw):
        r['vo'] = dict(file=f"vo-prolog-terkunci-20261214/{r['kode']}.wav",
                       durasi_dtk=round(wav_dur(pw), 3), onset_dtk=None, speed=92,
                       status='terukur-wav', sumber='vo-prolog-terkunci-20261214')
        continue
    # Pakai-ulang VO stok lama HANYA bila teks ternormalisasi SAMA PERSIS
    # (kemiripan 1,00, urutan kata sama). Kemiripan parsial = belum ada VO,
    # wajib rekam ulang (aturan audit 2026-12-15, 36 baris lolos ambang 0,55).
    words = set(norm(r['teks'])); best, score, exact = None, 0, None
    for ow, b in old_by_text:
        s = len(words & set(ow)) / max(1, len(words | set(ow)))
        if s > score: best, score = b, s
        if ow == norm(r['teks']) and exact is None: exact = b
    if exact and os.path.exists(P(exact['vo']['file'])):
        best, score = exact, 1.0
        r['vo'] = dict(file=best['vo']['file'], durasi_dtk=best['vo']['durasi_dtk'],
                       onset_dtk=best['vo'].get('onset_dtk'), speed=92,
                       status=f"stok-lama-cocok-teks-{score:.2f}-kode-{best['kode']}",
                       sumber='shot_plan.json lama (v3.19.10)')
        r['_old_mt'] = best.get('mt')
    else:
        est = round(len(r['teks'].split()) / 2.403, 3)
        r['vo'] = dict(file=None, durasi_dtk=est, onset_dtk=None, speed=92,
                       status='ESTIMASI-belum-ada-VO', sumber='estimasi 2,403 kata/dtk')
        vo_missing.append((r['kode'], round(score, 2)))

# --- shotplan per blok: tabel baris -> still + visual + celah ---
still_override = {
 'B1-09': 'shotplan-still-per-blok-20261214/still-baru-blok01/media-generation-still-b1-09-kontrak-venesia-v3-0-c3d5ba55-e6e2-46c6-8609-6414fd9b45a8.webp',
 'B4-04': 'shotplan-still-per-blok-20261214/still-baru-blok04/media-generation-still-b4-04-pernikahan-yuri-v2-0-c67ed713-74a8-4b2d-9551-a3cec02db3e1.webp',
 'B7-06': 'shotplan-still-per-blok-20261214/still-baru-blok07/media-generation-still-b7-06-gereja-tertutup-in-0-6a47a6f0-ef82-4075-b148-650a7637cccb.webp',
 'B8-15': 'shotplan-still-per-blok-20261214/still-baru-blok08/media-generation-still-b8-15-niketas-menulis-v2-0-b51d8f3c-ce99-4442-b1c2-a432316b8427.webp',
 'B16-15': 'shotplan-still-per-blok-20261214/still-baru-blok16/media-generation-still-b16-15-montfort-terima-t-0-08e13909-a598-46ac-b5d8-9c560bbe6a8a.webp',
 'B18-05': 'shotplan-still-per-blok-20261214/still-baru-blok18/media-generation-still-b18-05-istana-second-ale-0-82ffbd6f-9ff8-4f41-9c36-e490df4dcbb0.webp',
 'B19-05': 'shotplan-still-per-blok-20261214/still-baru-blok19/media-generation-still-b19-05-penggembala-celah-0-040374f7-290c-4b3e-95e5-814d0cc63030.webp',
}
table, celah = {}, {}
for fn in ['prolog.md'] + [f'blok{i:02d}.md' for i in range(1, 22)]:
    txt = open(P('shotplan-still-per-blok-20261214', fn)).read()
    for line in txt.splitlines():
        if line.startswith('|'):
            cells = [c.strip() for c in line.strip('|').split('|')]
            if cells and re.fullmatch(r'(P\d{2}|B\d+-\d+)', cells[0]):
                table.setdefault(cells[0], cells)
    m = re.search(r'## Celah peta[^\n]*\n(.*?)(?:\n## |\Z)', txt, re.S)
    if m: celah[fn] = re.sub(r'\s+', ' ', m.group(1)).strip()[:600]

def resolve(path):
    for cand in [path, 'shotplan-still-per-blok-20261214/' + path]:
        if os.path.exists(P(cand)): return cand
    return None

# --- kanvas peta yang benar-benar ada (jalur-e basis wash v4 + dunia borderless) ---
CANVAS = {
 0: 'peta/peta-dunia-1204-event-v4-borderless.png',
 1: 'peta/regional/jalur-e-20261214/r3-zara.png', 2: 'peta/regional/jalur-e-20261214/r6-1202.png',
 3: 'peta/regional/jalur-e-20261214/r7-1203.png', 4: 'peta/regional/jalur-e-20261214/r4-1203.png',
 5: 'peta/regional/jalur-e-20261214/r5-1204.png', 6: 'peta/regional/jalur-e-20261214/r7-1203.png',
 7: 'peta/regional/jalur-e-20261214/r1-bouvines.png', 8: 'peta/regional/jalur-e-20261214/r7-1204-04-13.png',
 9: 'peta/regional/jalur-e-20261214/r4-1213.png', 10: 'peta/regional/jalur-e-20261214/r1-bouvines.png',
 11: 'peta/regional/jalur-e-20261214/r7-adrianople.png', 12: 'peta/regional/jalur-e-20261214/r3-1205.png',
 13: 'peta/regional/jalur-e-20261214/r5-1206.png', 14: 'peta/regional/jalur-e-20261214/r6-1206.png',
 15: 'peta/regional/jalur-e-20261214/r6-1206-song.png', 16: 'peta/regional/jalur-e-20261214/r2-beziers.png',
 17: 'peta/regional/jalur-e-20261214/r6-1215.png', 18: 'peta/regional/jalur-e-20261214/r5-1218.png',
 19: 'peta/regional/jalur-e-20261214/r2-lasnavas.png', 20: 'peta/regional/jalur-e-20261214/r1-bouvines.png',
 21: 'peta/regional/jalur-e-20261214/r3-1219.png',
}
assert all(os.path.exists(P(v)) for v in CANVAS.values())

# --- rakit per blok, timing lokal + global ---
JEDA, JEDA_NAPAS = 0.4, 1.2
blok_list, offset_global = [], 0.0
for bn in range(0, 22):
    brows = [r for r in rows if r['blok_nomor'] == bn]
    if not brows: continue
    t = 0.0; shots = []
    for i, r in enumerate(brows):
        cells = table.get(r['kode'], [])
        still = still_override.get(r['kode'])
        if not still:
            for c in cells:
                for path in re.findall(r'`([^`]+\.(?:png|jpg|jpeg|webp))`', c):
                    still = resolve(path)
                    if still: break
                if still: break
        if not still:  # fallback: berkas still bernama kode baris
            import glob
            pat = r['kode'].lower()
            for f in glob.glob(P('shotplan-still-per-blok-20261214/still*/**/*'), recursive=True):
                if pat in os.path.basename(f).lower() and f.rsplit('.',1)[-1] in ('png','jpg','webp'):
                    still = os.path.relpath(f, BASE); break
        jeda = JEDA_NAPAS if r['napas_sesudah'] else JEDA
        shots.append(dict(
            urutan_blok=i + 1, kode=r['kode'], teks=r['teks'], tahun_layar=r['tahun_layar'],
            offset_lokal_dtk=round(t, 3), offset_global_dtk=round(offset_global + t, 3),
            vo=r['vo'], jeda_sesudah_dtk=jeda, napas_sesudah=r['napas_sesudah'],
            visual_rencana=' | '.join(cells[2:6]) if len(cells) > 5 else None,
            teks_rel_panel=cells[-2] if len(cells) > 2 else None,
            still=dict(file=still, status='ada' if still else 'tanpa-panel-peta-saja'),
            peta=dict(kanvas=CANVAS[bn], status='kanvas-ada-basis-wash-v4',
                      catatan='varian per baris/arsir/perisai sesuai tabel blok; lihat celah_peta_blok'),
            subtitle=dict(tampil=True, tahun_layar=r['tahun_layar'],
                          catatan='burn-in maks 2 baris/42 kar; tahun layar di rel/subtitle, bukan VO'),
        ))
        t += r['vo']['durasi_dtk'] + jeda
    blok_list.append(dict(blok_nomor=bn, blok=brows[0]['blok'], babak=brows[0]['babak'],
                          render_terpisah=True, offset_global_dtk=round(offset_global, 3),
                          durasi_blok_dtk=round(t, 3), jumlah_shot=len(shots),
                          celah_peta_blok=celah.get('prolog.md' if bn == 0 else f'blok{bn:02d}.md'),
                          shots=shots))
    offset_global += t

pass  # backup sudah dibuat run pertama
plan = dict(
    proyek='The World When Constantinople First Fell (1198–1215)',
    format=old.get('format'), versi_rencana='v3.19.11-sinkron-20261215-per-blok',
    sumber=dict(naskah='naskah/naskah-1204-v3.19.11-stage.md',
                naskah_sha256=hashlib.sha256(open(P('naskah/naskah-1204-v3.19.11-stage.md'), 'rb').read()).hexdigest(),
                shotplan_per_blok='shotplan-still-per-blok-20261214/{prolog,blok01..blok21}.md',
                vo_baru='vo-blok11-21-20261215/manifest.json (201 baris) + vo-blok2-10-20261215/manifest.json (77 baris) + vo-perbaikan-36-20261215/manifest.json (36 baris, prioritas teratas); stok lama hanya teks ternormalisasi sama persis',
                peta='peta/regional/jalur-e-20261214/ (basis wash v4) + peta dunia v4 borderless'),
    aturan=dict(render='PER BLOK terpisah (keputusan Skipper 2026-12-15); offset_lokal mulai 0 tiap blok',
                label_font_px_1280=14.625, layout='format/v6.5.json', font='Alegreya peta/fonts/',
                tahun_luar_range='tidak diucapkan VO; tahun_layar tetap tampil',
                jeda_dtk=JEDA, jeda_napas_dtk=JEDA_NAPAS),
    total_durasi_dtk=round(offset_global, 3), total_shot=sum(b['jumlah_shot'] for b in blok_list),
    vo_belum_ada=vo_missing,
    blok=blok_list,
    baris=[s for b in blok_list for s in b['shots']],  # datar, kompat builder lama
)
json.dump(plan, open(P('shot_plan.json'), 'w'), ensure_ascii=False, indent=1)
print('blok', len(blok_list), 'shot', plan['total_shot'], 'durasi', plan['total_durasi_dtk'],
      'menit', round(offset_global / 60, 2), 'vo_missing', vo_missing)
for b in blok_list:
    print(b['blok_nomor'], b['jumlah_shot'], b['durasi_blok_dtk'],
          'still', sum(1 for s in b['shots'] if s['still']['file']))
