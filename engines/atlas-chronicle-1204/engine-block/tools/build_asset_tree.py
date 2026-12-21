"""Assemble the asset tree that block_engine.py reads (`--assets <dest>`), from this repo + the production pack + Cliopatria.
One command, no manual copying:
    python build_asset_tree.py --pack <paket-1204 dir> --clio <cliopatria.geojson or .zip> --dest <empty dir>
Episode lain: --episode-dir engines/atlas-chronicle-1258 (default folder ep1,
perilaku lama persis). Aset bersama (format, font, regional, builder-beku,
NE coast) boleh jatuh ke folder ep1 bila belum ada di episode itu dan
dicetak sebagai shared; shot_plan/data-shot/peta dunia TIDAK pernah jatuh
ke ep1 (data episode sendiri; hilang = MISSING jujur).
Natural Earth coast files (public domain, 3.3 MB) are tracked in git: peta/ne_110m_land.geojson, peta/regional/ne_10m_land.zip.
Repo part (copied from the episode folder, tracked in git): format/, shot_plan.json, data-shot/, peta/fonts, peta/regional, peta/<world map>, segmen-01/final-v36/builder-beku.
Pack part (NOT in git, binary): <pack>/still/<kode>.*  (stills), <pack>/vo/<kode>.wav (voice-over), <pack>/bgm-sfx/ (music + sfx).
Cliopatria (NOT in git, CC BY 4.0, Zenodo 13363121 / GitHub Seshat-Global-History-Databank/cliopatria): the engine was locked against the file with sha256 CLIO_SHA256.
Terrarium DEM tiles are NOT assembled here: the engine downloads them into <cache>/terrarium on first render (needs internet; AWS open data, no key).
Exit code 0 = every required file present, Cliopatria hash and (Block 1) pack file hashes match; 2 = something missing; 3 = pack differs from the manifest (use --allow-pack-mismatch only on Code's say)."""
import argparse, hashlib, io, json, os, shutil, sys, zipfile, glob
CLIO_SHA256 = 'b099e8dd5efb1e7572b3ad59f5b69e2229fcd1688a46aaaefcb45cd99eb6d8d9'
ap = argparse.ArgumentParser(); ap.add_argument('--pack', required=True); ap.add_argument('--clio', required=True); ap.add_argument('--dest', required=True)
ap.add_argument('--episode-dir', default='', help='folder episode (default ep1 atlas-chronicle-1204)')
ap.add_argument('--block', type=int, default=1); ap.add_argument('--allow-clio-mismatch', action='store_true'); ap.add_argument('--allow-pack-mismatch', action='store_true'); ap.add_argument('--with-prolog', action='store_true', help='also the prolog (block 0): stills P*, VO P*, prolog masks, v4 masks (needed to render the prolog engine and the episode video)')
a = ap.parse_args()
EP1_ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))   # engines/atlas-chronicle-1204
ROOT = os.path.normpath(a.episode_dir) if a.episode_dir else EP1_ROOT   # episode folder
SHARED = ('format', 'peta/fonts', 'peta/regional', 'peta/ne_110m_land.geojson', 'segmen-01/final-v36/builder-beku')  # aset bersama antar-episode
dest = a.dest
if os.path.exists(dest) and os.listdir(dest): sys.exit('dest must be empty: ' + dest)
os.makedirs(dest, exist_ok=True); missing = []
def cp(rel):
    s = os.path.join(ROOT, rel); d = os.path.join(dest, rel)
    if not os.path.exists(s) and rel == 'segmen-01/final-v36/builder-beku':
        # builder-beku diarsip 2026-12-21; sumber hidupnya di docs/arsip, tujuan aset tetap path lama yang dicari engine
        s = os.path.normpath(os.path.join(EP1_ROOT, '..', '..', 'docs', 'arsip', 'engines-lama', rel))
    if not os.path.exists(s) and rel in SHARED and os.path.exists(os.path.join(EP1_ROOT, rel)):
        s = os.path.join(EP1_ROOT, rel); print('shared dari ep1:', rel)
    if not os.path.exists(s): missing.append('repo: ' + rel); return
    os.makedirs(os.path.dirname(d), exist_ok=True)
    shutil.copytree(s, d, dirs_exist_ok=True) if os.path.isdir(s) else shutil.copy2(s, d)
for rel in ('format', 'shot_plan.json', 'data-shot', 'peta/fonts', 'peta/regional', 'peta/peta-dunia-1204-plain-v4-borderless.png', 'peta/ne_110m_land.geojson', 'segmen-01/final-v36/builder-beku'): cp(rel)
# Official still layout (2026-12-17): config still_dir="still-blokNN" is relative to the ASSETS root
# (block_engine.py BASE=args.assets), so this builder copies engine-block/still-blokNN (tracked in
# git, war blocks 8/10/11/19/20) to <dest>/still-blokNN. No symlink, no engine change.
_sd = os.path.join(ROOT, 'engine-block', 'still-blok%02d' % a.block)
if os.path.isdir(_sd): shutil.copytree(_sd, os.path.join(dest, 'still-blok%02d' % a.block), dirs_exist_ok=True)
# Still baru per blok (M3) tinggal di still-blokNN tapi config blok region menunjuk still_dir="still"
# (layout pack): salin juga ke <dest>/still supaya satu folder memuat semua still blok itu.
if os.path.isdir(_sd): shutil.copytree(_sd, os.path.join(dest, 'still'), dirs_exist_ok=True)
# Selingan fullscreen + still baru tracked di repo wajib ikut pohon aset; tanpa ini
# fullscreen_still hilang diam-diam dan engine jatuh ke still shot sendiri.
for _extra in ('still-selingan', 'still-baru-20261218'):
    _src = os.path.join(ROOT, 'engine-block', _extra)
    if os.path.isdir(_src): shutil.copytree(_src, os.path.join(dest, _extra), dirs_exist_ok=True)
if a.with_prolog:
    cp('peta/mask-prolog-20261214')
    for f_ in glob.glob(os.path.join(ROOT, 'peta', 'mask-*-v4.png')): cp('peta/' + os.path.basename(f_))
# Cliopatria
data = open(a.clio, 'rb').read()
if a.clio.lower().endswith('.zip'):
    z = zipfile.ZipFile(io.BytesIO(data)); n = [i for i in z.infolist() if i.filename.endswith('cliopatria.geojson')]
    if not n: sys.exit('no cliopatria.geojson inside ' + a.clio)
    data = z.read(n[0])
h = hashlib.sha256(data).hexdigest()
if h != CLIO_SHA256 and not a.allow_clio_mismatch: sys.exit('Cliopatria hash %s != locked %s (a different release draws different borders). --allow-clio-mismatch to override.' % (h, CLIO_SHA256))
os.makedirs(os.path.join(dest, 'peta'), exist_ok=True); open(os.path.join(dest, 'peta', 'cliopatria.geojson'), 'wb').write(data)
# pack: stills + VO + audio, placed at the paths the shot plan and the config expect
plan = json.load(open(os.path.join(dest, 'shot_plan.json'), encoding='utf8'))
want = [a.block] + ([0] if a.with_prolog else [])
shots = [sh for b in plan['blok'] if b.get('blok_nomor') in want for sh in b['shots']]
for s in shots:
    k = s['kode']; f = (s.get('still') or {}).get('file')
    if f:
        hit = sorted(glob.glob(os.path.join(a.pack, 'still', k + '.*')))
        if hit:
            for d_ in (os.path.join(dest, 'still', os.path.basename(hit[0])), os.path.join(dest, f)):
                os.makedirs(os.path.dirname(d_), exist_ok=True); shutil.copy2(hit[0], d_)
        else: missing.append('pack: still/%s.* (shot_plan still %s)' % (k, f))
    v = (s.get('vo') or {}).get('file')
    if v:
        hit = os.path.join(a.pack, 'vo', k + '.wav')
        if os.path.exists(hit):
            for d_ in (os.path.join(dest, 'vo', k + '.wav'), os.path.join(dest, v)):
                os.makedirs(os.path.dirname(d_), exist_ok=True); shutil.copy2(hit, d_)
        else: missing.append('pack: vo/%s.wav' % k)
if os.path.isdir(os.path.join(a.pack, 'bgm-sfx')): shutil.copytree(os.path.join(a.pack, 'bgm-sfx'), os.path.join(dest, 'bgm-sfx'), dirs_exist_ok=True)
else: missing.append('pack: bgm-sfx/')
# pack integrity: sha256 of every Block 1 still / VO / BGM-SFX file against data/pack_manifest_blok01.json (Block 1 only; other blocks have no manifest yet)
mf = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'pack_manifest_blok01.json'); diff = []
if a.block == 1 and ROOT == EP1_ROOT and os.path.exists(mf):   # P* entries only checked with --with-prolog
    pref = ('B1-',) + (('P',) if a.with_prolog else ())
    M = json.load(open(mf)); sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
    for sub in ('still', 'vo', 'bgm-sfx'):
        for fn, hh in M[sub].items():
            if sub != 'bgm-sfx' and not fn.startswith(pref): continue
            pth = os.path.join(a.pack, sub, fn)
            if not os.path.exists(pth): missing.append('pack (manifest): %s/%s' % (sub, fn))
            elif sha(pth) != hh: diff.append('%s/%s' % (sub, fn))
    if diff and not a.allow_pack_mismatch: print('PACK HASH MISMATCH (%d), refusing:' % len(diff)); [print('  ' + d) for d in diff[:20]]; sys.exit(3)
print('assets: dest=%s shots=%d cliopatria sha256=%s' % (dest, len(shots), h[:16]))
if missing: print('MISSING (%d):' % len(missing)); [print('  ' + m) for m in missing]; sys.exit(2)
print('OK: asset tree complete')
