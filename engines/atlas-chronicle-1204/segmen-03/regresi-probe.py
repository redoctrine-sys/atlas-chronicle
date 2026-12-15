#!/usr/bin/env python3
"""Probe regresi builder: offset tag, spec label dinamis, kunci kamera, MD5 frame.
Jalankan satu proses per env segmen (builder membaca env saat impor)."""
import hashlib, json, os, sys
sys.path.insert(0, os.path.expanduser('~/workspace/redoctrine-video-skills/skills/map-collage-events/scripts'))
sys.path.insert(0, os.path.expanduser('~/workspace/map-collage'))
import anim_3menit as B
B.build_prolog_tiles(); B.build_panel_pieces(); B.build_dyn_intervals(); B.build_cards()
B.CAM_KEYS = B.build_camera_keys()
offsets = {}
for p in B.PANELS:
    img = (B.PANEL_PIECES.get(p['ev']) or {}).get('loctag')
    if img is not None:
        off = B._resolve_loctag(p, img, B.SHOT_BY_ID[p['shot']])
        offsets[p['ev']] = [p.get('tag'), list(off) if off else None]
frames = [int(x) for x in sys.argv[1].split(',')] if len(sys.argv) > 1 else [300, 3000]
md5 = {}
for fi in frames:
    if fi < B.NFRAMES:
        md5[str(fi)] = hashlib.md5(B.frame(fi).tobytes()).hexdigest()
print('PROBE_JSON ' + json.dumps({
    'builder_sha256': hashlib.sha256(open(B.__file__, 'rb').read()).hexdigest(),
    'plan': B.PLAN_PATH,
    'offsets': offsets,
    'dyn_specs': B.DYN_SPECS,
    'cam_keys': [[round(x, 4) for x in k] for k in B.CAM_KEYS],
    'frame_md5': md5,
}, ensure_ascii=False, sort_keys=True))
