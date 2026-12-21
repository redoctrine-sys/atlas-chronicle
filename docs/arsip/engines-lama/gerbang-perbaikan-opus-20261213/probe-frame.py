#!/usr/bin/env python3
"""Probe hash frame builder (tanpa render segmen): impor anim_3menit dengan
env segmen yang sudah di-source pemanggil, hash tobytes frame yang diminta.
Pakai: source env-segmen-XX.sh; python3 probe-frame.py 300 3000"""
import hashlib, json, os, sys
sys.path.insert(0, os.path.expanduser('~/workspace/map-collage'))
sys.path.insert(0, os.path.expanduser(
    '~/workspace/redoctrine-video-skills/skills/map-collage-events/scripts'))
import anim_3menit as B
B.build_prolog_tiles(); B.build_panel_pieces(); B.build_dyn_intervals()
B.build_cards(); B.CAM_KEYS = B.build_camera_keys()
out = {}
for x in sys.argv[1:]:
    fi = int(x)
    out[fi] = hashlib.sha256(B.frame(fi).tobytes()).hexdigest()
    print(fi, out[fi][:8], flush=True)
print(json.dumps({'plan': B.PLAN_PATH, 'pilot': B.PILOT, 'frames': out}))
