import os,sys
sys.path.insert(0,"../../segmen-01/final-v36/builder-beku")
os.chdir("../../segmen-01/final-v36/builder-beku")
import anim_3menit as A
A.build_prolog_tiles(); A.build_panel_pieces(); A.build_dyn_intervals(); A.build_cards()
A.CAM_KEYS=A.build_camera_keys()
for t,name in [(55.5,'sh007a'),(138.0,'sh020')]:
    A.frame(int(t*30)).save(f"../../segmen-01/final-v36/probe-{name}.png")
    print(name,'ok')
