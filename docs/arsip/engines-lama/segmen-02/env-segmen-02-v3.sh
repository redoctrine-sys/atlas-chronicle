# Env rakit segmen 2 v3 (V027–V051) — cermin env-segmen-02.sh, MC_NAMA=segmen-02-v3 (perbaikan tag-terdekat CHÂLUS: validasi offset dua kamera, review Opus v1 ronde 2).
# Jalur resmi builder ~/workspace/map-collage/anim_3menit.py via env
# MC_PLAN/MC_RENTANG/MC_T_END/MC_STILL_DIR/MC_NAMA — tanpa adapter yang menimpa global.
# MC_STILL_DIR = still-tautan (symlink pnl-<aset>.png -> still/<aset>.png): builder
# membaca 'pnl-%s.png' % aset.split('_')[-1]; nama aset segmen (s17-v027-...) tanpa
# 'pnl-' di still/ langsung akan FileNotFoundError; pola symlink sama seperti segmen 1.
# MC_LABEL_DINAMIS_DETAIL / MC_LABEL_DINAMIS / MC_SHOTPLAN / MC_TEKS_PANEL
# = berkas segmen (dibangun dari plan segmen-02, BUKAN pilot); anim_3menit.py
# sendiri hanya membaca MC_PLAN/MC_RENTANG/MC_T_END/MC_STILL_DIR/MC_NAMA.
# JANGAN render dulu — menunggu vonis font label peta (agen lain).
U=../segmen-02
export MC_WORK=../external/map-collage
export MC_PLAN=$U/shot-plan-segmen-02.json
export MC_RENTANG=SH001-SH026
export MC_STILL_DIR=$U/still-tautan
export MC_LABEL_DINAMIS_DETAIL=$U/label-dinamais-detail-segmen-02.json
export MC_LABEL_DINAMIS=$U/label-dinamais-segmen-02.json
export MC_SHOTPLAN=$U/shot-plan-segmen-02.json
export MC_TEKS_PANEL=$U/teks-panel-segmen-02.json
export MC_OUT=$U/render
export MC_NAMA=segmen-02-v3
export MC_T_END=177.352
