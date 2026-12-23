"""Build a self-contained TEST asset tree for the Prolog engine (and for the legacy script) from what is in the repo.
Missing production assets (see ../MISSING_ASSETS.md) are replaced by substitutes so both engines can run on the SAME inputs:
  - peta/mask-prolog-20261214/*  : substitute from existing v4 masks where one exists, else an empty mask
  - panel stills                 : generated placeholders
Usage: python make_test_assets.py <engine_root> <dest> [<pack_dir>]
  <pack_dir> = extracted paket-1204 (still/, vo/, bgm-sfx/): real stills/VO/BGM are placed at the shot_plan paths (so the ORIGINAL v3 script runs on them) and in still/ vo/ bgm-sfx/ (config dirs)."""
import sys, os, json, shutil
import numpy as np
from PIL import Image, ImageDraw
root, dest = sys.argv[1], sys.argv[2]; pack = sys.argv[3] if len(sys.argv) > 3 else None
def cp(rel):
    s = os.path.join(root, rel); d = os.path.join(dest, rel); os.makedirs(os.path.dirname(d), exist_ok=True)
    if os.path.isdir(s): shutil.copytree(s, d, dirs_exist_ok=True)
    else: shutil.copy2(s, d)
for rel in ('format/v6.5.json', 'shot_plan.json', 'peta/peta-dunia-1204-plain-v4-borderless.png', 'peta/fonts',
            'segmen-01/final-v36/builder-beku/collage.py', 'segmen-01/final-v36/builder-beku/paths.py'): cp(rel)
for f in os.listdir(os.path.join(root, 'peta')):
    if f.startswith('mask-') and f.endswith('-v4.png'): cp('peta/' + f)
md = os.path.join(dest, 'peta', 'mask-prolog-20261214'); os.makedirs(md, exist_ok=True)
SUB = {'angevin': 'mask-angevin-v4.png', 'france2': 'mask-kingdom-of-france-v4.png'}
NEED = ['venice', 'georgia', 'england', 'france2', 'flanders-1204', 'angevin', 'jerusalem-1204', 'antioch-1204', 'tripoli-1204',
        'toulouse', 'papal', 'aragon-1212', 'qara-khitai-1204', 'almohad-1212', 'castile-1212', 'navarre-1212']
log = []
for n in NEED:
    real = os.path.join(root, 'peta', 'mask-prolog-20261214', f'mask-{n}.png')
    if os.path.exists(real): shutil.copy2(real, os.path.join(md, f'mask-{n}.png')); log.append(f'{n}: REAL'); continue
    if n in SUB: shutil.copy2(os.path.join(root, 'peta', SUB[n]), os.path.join(md, f'mask-{n}.png')); log.append(f'{n}: substitute {SUB[n]}')
    else: Image.new('L', (2560, 1440), 0).save(os.path.join(md, f'mask-{n}.png')); log.append(f'{n}: EMPTY mask')
open(os.path.join(dest, 'SUBSTITUTES.txt'), 'w').write('\n'.join(log))
plan = json.load(open(os.path.join(dest, 'shot_plan.json')))
for s in plan['blok'][0]['shots']:
    f = s['still'].get('file')
    if f and not pack:
        p = os.path.join(dest, f); os.makedirs(os.path.dirname(p), exist_ok=True)
        im = Image.new('RGB', (1280, 720), (92, 84, 74)); d = ImageDraw.Draw(im)
        d.rectangle([40, 40, 1240, 680], outline=(200, 190, 170), width=6); d.text((80, 80), f'PLACEHOLDER STILL {s["kode"]}', fill=(240, 230, 210))
        im.save(p)
if pack:
    import glob
    for s_ in plan['blok'][0]['shots']:
        k = s_['kode']; hit = glob.glob(os.path.join(pack, 'still', k + '.*'))
        if s_['still'].get('file') and hit:
            dst = os.path.join(dest, s_['still']['file']); os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copy2(hit[0], dst)
        v = os.path.join(pack, 'vo', k + '.wav')
        if os.path.exists(v):
            dst = os.path.join(dest, s_['vo']['file']); os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copy2(v, dst)
    for sub in ('still', 'vo', 'bgm-sfx'):
        if os.path.isdir(os.path.join(pack, sub)): shutil.copytree(os.path.join(pack, sub), os.path.join(dest, sub), dirs_exist_ok=True)
    b = os.path.join(dest, 'audio', 'masuk'); os.makedirs(b, exist_ok=True); shutil.copy2(os.path.join(pack, 'bgm-sfx', '1204_bgm02_the-pyre.mp3'), b)
    log.append('stills/VO/BGM: REAL (pack)')
    open(os.path.join(dest, 'SUBSTITUTES.txt'), 'w').write(chr(10).join(log))
os.makedirs(os.path.join(dest, 'perakitan-akhir'), exist_ok=True); os.makedirs(os.path.join(dest, 'work'), exist_ok=True)
print('test assets ok:', dest)
