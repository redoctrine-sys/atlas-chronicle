#!/usr/bin/env python3
"""Debug kamera + tag segmen-01 (bukan gerbang; diagnostik sekali jalan)."""
import os, sys, math
os.environ.setdefault('MC_WORK', '../external/map-collage')
sys.path.insert(0, '../external/map-collage')
sys.path.insert(0, '../../../skills/map-collage-events/scripts')
import anim_3menit as A
import mockup as M

A.build_panel_pieces()
A.build_cards()
A.build_dyn_intervals()
A.CAM_KEYS = A.build_camera_keys()

print('== kamera + anchor/marker per panel (t_mid) ==')
for p in A.PANELS:
    t_mid = p['masuk'] + max(p['tahan'], 0.1) / 2
    cam, shot = A._cam_frame(t_mid)
    ax, ay = cam.to_screen(*M.geo(*A.CONST_LL))
    mxy = cam.to_screen(*M.geo(*p['marker_ll'])) if p.get('marker_ll') else None
    print(f"{p['ev']} {p['shot']} masuk={p['masuk']:.3f} tahan={p['tahan']} t_mid={t_mid:.2f} "
          f"zoom={cam.zoom:.3f} cam_c=({cam.cx:.0f},{cam.cy:.0f}) anchor=({ax:.0f},{ay:.0f}) marker={mxy}")

print()
print('== jarak anchor (km) dari pusat kamera ==')
import mockup3 as m3
for t in (30.5, 41.5, 48.14, 55.0, 66.5, 94.5, 174.97):
    cam, shot = A._cam_frame(t)
    latlon = A.geo_inv(cam.cx, cam.cy)
    print(f"t={t}: shot={shot['id']} zoom={cam.zoom:.3f} pusat_geo=({latlon[0]:.2f},{latlon[1]:.2f}) "
          f"jarak_anchor={m3.km(A.CONST_LL, latlon):,.0f} km")

print()
print('== debug tag CONSTANTINOPLE (ev_001, panel pertama rantai) ==')
p = A.PANEL_BY_EV['ev_001']
img = A.PANEL_PIECES['ev_001']['loctag']
shot = A.SHOT_BY_ID[p['shot']]
t_tenang = p['masuk'] + max(p['tahan'], 0.1) / 2
z2, cx2, cy2 = A.cam_at(t_tenang)
z2 = z2 * (1 + A.DRIFT * (t_tenang - shot['t_mulai_s']))
cam2 = M.Camera(A.base_for(shot, t_tenang), cx2, cy2, min(z2, A.ZOOM_MAX))
mxy = cam2.to_screen(*M.geo(*p['marker_ll'])) if p.get('marker_ll') else None
print('t_tenang=%.2f cam zoom=%.3f c=(%.0f,%.0f) marker_xy=%s tag=%sx%s' % (
    t_tenang, cam2.zoom, cam2.cx, cam2.cy, mxy, img.width, img.height))
rects2 = A._rects_rintangan(cam2, t_tenang)
pins2 = A._pins_di_layar(cam2, shot, t_tenang, p['marker']['lokasi'])
print('rects rintangan:', [(round(a), round(b), round(c), round(d)) for a, b, c, d in rects2])
print('pins di layar:', [(round(a), round(b), c) for a, b, c in pins2])
km = (shot.get('mt') or {}).get('kamera') or {}
camk = M.Camera(A.base_for(shot, t_tenang), *(M.geo(*p['marker_ll'])), min(km.get('zoom', 2.2), A.ZOOM_MAX))
clip = A.PANEL_PIECES[p['ev']]['clip']
clip_box = (A.MAP_W / 2 + A.CLIP_OFF[0] - clip.width / 2, A.MAP_H / 2 + A.CLIP_OFF[1] - clip.height / 2,
            A.MAP_W / 2 + A.CLIP_OFF[0] + clip.width / 2, A.MAP_H / 2 + A.CLIP_OFF[1] + clip.height / 2)
rects_k = A._rects_rintangan(camk, t_tenang, panel=False) + [clip_box]
pins_k = A._pins_di_layar(camk, shot, t_tenang, p['marker']['lokasi'])
print('clip_box:', [round(v) for v in clip_box], 'camk zoom=%.3f' % camk.zoom)
print('pins_k:', [(round(a), round(b), c) for a, b, c in pins_k])
w, h = img.width, img.height
for (sisi, dx, dy) in A._LOCTAG_CANDS:
    tx2 = mxy[0] + (dx if sisi == 'R' else dx - w if sisi == 'L' else dx - w / 2)
    ty2 = mxy[1] + dy
    box2 = A._tag_vis_box(img, tx2, ty2, 1.0)
    ok2 = A._loctag_box_ok(box2, rects2, pins2)
    near2 = A._pusat_tag_terdekat(box2, mxy, pins2) if ok2 else None
    txk = A.MAP_W / 2 + (dx if sisi == 'R' else dx - w if sisi == 'L' else dx - w / 2)
    tyk = A.MAP_H / 2 + dy
    boxk = A._tag_vis_box(img, txk, tyk, 1.0)
    okk = A._loctag_box_ok(boxk, rects_k, pins_k) if (ok2 and near2) else None
    neark = A._pusat_tag_terdekat(boxk, (A.MAP_W / 2, A.MAP_H / 2), pins_k) if okk else None
    print(f"  {sisi} dx={dx} dy={dy}: box2={[round(v) for v in box2]} ok={ok2} dekat={near2} | "
          f"boxk={[round(v) for v in boxk]} ok={okk} dekat={neark}")
