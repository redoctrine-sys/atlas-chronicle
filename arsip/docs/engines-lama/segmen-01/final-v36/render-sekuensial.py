#!/usr/bin/env python3
"""Render S1 final sekuensial chunk, builder BEKU final-v36/builder-beku."""
import os, subprocess, sys
sys.path.insert(0, "../../segmen-01/final-v36/builder-beku")
os.chdir("../../segmen-01/final-v36/builder-beku")
import anim_3menit as A
print("builder", A.__file__, flush=True)
A.cek_marker_latlon()
A.build_prolog_tiles(); A.build_panel_pieces(); A.build_dyn_intervals(); A.build_cards()
A.CAM_KEYS = A.build_camera_keys()
A.cek_marker_di_balik_panel()
print("init selesai, camera keys", len(A.CAM_KEYS), "nframes", A.NFRAMES, flush=True)
os.makedirs(A.paths.out("seg"), exist_ok=True)
n = A.NFRAMES; NCH = 16
chunks = [int(sys.argv[1])] if len(sys.argv) > 1 else range(NCH)
for k in chunks:
    i0, i1 = (n * k) // NCH, (n * (k + 1)) // NCH
    out = A.paths.out("seg", f"{A._SEG}_s{k:02d}.mp4")
    print("chunk", k, i0, i1, flush=True)
    A.render_chunk((i0, i1, out, k))
if len(sys.argv) > 1:
    raise SystemExit(0)
lst = A.paths.out("seg", f"{A._SEG}-list.txt")
open(lst, "w").write("".join(f"file '{os.path.abspath(A.paths.out('seg', f'{A._SEG}_s{k:02d}.mp4'))}'\n" for k in range(NCH)))
subprocess.run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",lst,"-c","copy",A.paths.out(f"{A.NAMA_OUT}_silent.mp4")], check=True)
print("silent video done", flush=True)
wav = A.build_audio()
print("mux", A.mux(wav), flush=True)
print("loudness", A.loudness(A.paths.out(f"{A.NAMA_OUT}.mp4")), flush=True)
