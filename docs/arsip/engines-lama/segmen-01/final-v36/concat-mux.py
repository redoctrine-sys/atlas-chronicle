import os, subprocess, sys
sys.path.insert(0,"../../segmen-01/final-v36/builder-beku")
os.chdir("../../segmen-01/final-v36/builder-beku")
import anim_3menit as A
A.build_prolog_tiles(); A.build_panel_pieces(); A.build_dyn_intervals(); A.build_cards()
A.CAM_KEYS=A.build_camera_keys()
lst=A.paths.out("seg",f"{A._SEG}-list.txt")
open(lst,"w").write("".join(f"file '{os.path.abspath(A.paths.out('seg',f'{A._SEG}_s{k:02d}.mp4'))}'\n" for k in range(16)))
subprocess.run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",lst,"-c","copy",A.paths.out(f"{A.NAMA_OUT}_silent.mp4")],check=True)
print("silent done",flush=True)
wav=A.build_audio(); print("wav",wav,flush=True)
print("mux",A.mux(wav),flush=True)
print("loudness",A.loudness(A.paths.out(f"{A.NAMA_OUT}.mp4")),flush=True)
