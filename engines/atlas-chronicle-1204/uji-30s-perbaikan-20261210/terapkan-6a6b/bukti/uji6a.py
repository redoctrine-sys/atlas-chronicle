import sys, os; sys.path.insert(0, os.getcwd()); sys.argv=['x']
import anim_3menit as A
A.build_panel_pieces(); A.build_dyn_intervals(); A.build_cards()
A.CAM_KEYS=A.build_camera_keys()
for t in [21.287, 22.0, 22.887, 23.5, 25.64, 27.0, 29.9]:
    cam,_=A._cam_frame(t); x,y=cam.to_screen(*A.M.geo(*A.CONST_LL))
    w=A.MAP_W/cam.s; print('t=%.3f zoom=%.4f anchor=(%.1f,%.1f) view_x=[%.1f,%.1f]'%(t,cam.zoom,x,y,cam.cx-w/2,cam.cx+w/2))
print('--- uji negatif: Z1_PANEL_ZOOM=0.989 (perilaku lama)')
A.Z1_PANEL_ZOOM=0.989; A.CAM_KEYS=A.build_camera_keys(); r=A.cek_marker_di_balik_panel()
print('negatif tertangkap' if any(o[5] for o in r) else 'NEGATIF TIDAK TERTANGKAP')
