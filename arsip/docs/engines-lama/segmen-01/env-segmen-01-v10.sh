# Env render v10 (2026-12-12, Opus review asli v9): builder v10 = v9 + 2 perbaikan
# Opus: (1) label dinamis tidak boleh di atas wash polity lain (_dyn_specs_union
# cek mask wash + arah_utama; Jerusalem leader ke selatan, Ayyubid dinamis baru di
# wash Syria; Jerusalem SH014 disembunyikan — kamera tak membingkai Levant);
# (2) penahanan panel di celah pembulatan <=0,1 dtk (panel_state + _PANEL_NEXT_MASUK).
# Plan v3.4.3 tidak berubah (sha e147523d…); VO/still sama dengan v9.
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
export MC_NAMA=segmen-01-v10
export MC_T_END=179.827
