# Env render v3 (ronde 2): MC_NAMA=segmen-01-v3 — master v1/v2 di render/ TIDAK ditimpa.
# Jalur resmi builder untuk plan segmen-01 (perbaikan tes 30 dtk 2026-12-10 butir 1).
# MC_STILL_DIR = still-tautan (symlink pnl-<aset>.png -> still/<aset>.png): builder
# membaca 'pnl-%s.png' % aset.split('_')[-1] — nama aset segmen (s01-v001-...) tanpa
# 'pnl-' di still/ langsung akan FileNotFoundError; pola symlink sama seperti
# uji-30s-opus/still-tautan. Plan + still TIDAK diubah.
U=../segmen-01
export MC_WORK=../external/map-collage
export MC_PLAN=$U/shot-plan-segmen-01.json
export MC_STILL_DIR=$U/still-tautan
export MC_LABEL_DINAMIS_DETAIL=$U/label-dinamais-detail-segmen-01.json
export MC_LABEL_DINAMIS=$U/label-dinamais-segmen-01.json
export MC_SHOTPLAN=$U/shot-plan-segmen-01.json
export MC_TEKS_PANEL=$U/teks-panel-segmen-01.json
export MC_OUT=$U/render
export MC_NAMA=segmen-01-v3
export MC_T_END=179.827
