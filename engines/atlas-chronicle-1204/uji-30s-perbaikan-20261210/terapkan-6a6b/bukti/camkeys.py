import sys, json, os
sys.path.insert(0, os.getcwd())
sys.argv=['x']
import anim_3menit as A
A.build_prolog_tiles(); A.build_panel_pieces(); A.build_dyn_intervals(); A.build_cards()
A.CAM_KEYS=A.build_camera_keys()
r=A.cek_marker_di_balik_panel()
json.dump({'keys':A.CAM_KEYS,'cek':r}, open(sys.stdin.readline().strip() if False else A.os.environ['OUTK'],'w'))
