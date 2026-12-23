#!/usr/bin/env python3
"""Susun audio VO + mux ke video bisu segmen-01 yang sudah terrender.

Memakai fungsi builder sendiri (build_audio + mux + loudness) — hanya
melewati render ulang video karena segmen-01_silent.mp4 sudah selesai
(179,833 dtk). Jalankan dengan env segmen-01 (env-segmen-01.sh).
"""
import os, sys
os.environ.setdefault('MC_WORK', '../external/map-collage')
sys.path.insert(0, '../external/map-collage')
sys.path.insert(0, '../../../skills/map-collage-events/scripts')
import anim_3menit as A
wav = A.build_audio()
final = A.mux(wav)
print('loudness:', A.loudness(final))
print('FINAL:', final)
