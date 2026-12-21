# Env render v6 (Fase B, 2026-12-11): builder be697db9 (CLIP_OFF per-panel, _loctag_coba masa hidup penuh) + peta v4 baru (Champa) — plan v3.4.3 tidak berubah.
# Jalur resmi builder ~/workspace/map-collage/anim_3menit.py via env
# MC_PLAN/MC_RENTANG/MC_T_END/MC_STILL_DIR/MC_NAMA — tanpa adapter yang menimpa global.
# MC_STILL_DIR = still-tautan (symlink pnl-<aset>.png -> still/<aset>.png): builder
# membaca 'pnl-%s.png' % aset.split('_')[-1] — nama aset segmen (s01-v001-...) tanpa
# 'pnl-' di still/ langsung akan FileNotFoundError; pola symlink sama seperti
# uji-30s-opus/still-tautan. Plan v4 + still dipakai apa adanya (render tak mengubahnya).
U=../segmen-01
export MC_WORK=../external/map-collage
export MC_PLAN=$U/shot-plan-segmen-01.json
export MC_STILL_DIR=$U/still-tautan
export MC_LABEL_DINAMIS_DETAIL=$U/label-dinamais-detail-segmen-01.json
export MC_LABEL_DINAMIS=$U/label-dinamais-segmen-01.json
export MC_SHOTPLAN=$U/shot-plan-segmen-01.json
export MC_TEKS_PANEL=$U/teks-panel-segmen-01.json
export MC_OUT=$U/render
export MC_NAMA=segmen-01-v6
export MC_T_END=179.827
