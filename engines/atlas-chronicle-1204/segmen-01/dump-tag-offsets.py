#!/usr/bin/env python3
"""Dump offset tag lokasi semua panel (regresi perbaikan _resolve_loctag).

Jalankan dengan env plan yang sama seperti builder (MC_PLAN/MC_STILL_DIR/
MC_LABEL_DINAMIS_DETAIL/MC_T_END). Keluaran: satu baris per kunci (lokasi, tag)
-> offset beku atau HIDDEN. Dipakai untuk diff sebelum/sesudah perbaikan.
"""
import os, sys
os.environ.setdefault('MC_WORK', '../external/map-collage')
sys.path.insert(0, '../external/map-collage')
sys.path.insert(0, '../../../skills/map-collage-events/scripts')
import anim_3menit as A

A.build_prolog_tiles()
A.build_panel_pieces()
A.build_cards()
A.build_dyn_intervals()
A.CAM_KEYS = A.build_camera_keys()
for p in sorted(A.PANELS, key=lambda q: q['masuk']):
    if not p.get('tag'):
        continue
    img = A.PANEL_PIECES[p['ev']].get('loctag')
    if img is None:
        print(f"{p['ev']} {(p['marker'].get('lokasi'), p['tag'])} NO-LOCTAG-IMG")
        continue
    off = A._resolve_loctag(p, img, A.SHOT_BY_ID[p['shot']])
    print(f"{p['ev']} {(p['marker'].get('lokasi'), p['tag'])} -> {off}")
