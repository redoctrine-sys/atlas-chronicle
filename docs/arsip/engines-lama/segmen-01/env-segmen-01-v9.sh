# Env render v9 (Fase B, 2026-12-11): builder 985574eb (v8 + resolver tag lokasi:
# kotak tag pin keluarga SESAMA-PIN sebagai rintangan (ev_008: tag A menumpang
# loctag VENICE 268 px di SH009 f1740); konteks semua panel berkunci sama;
# belah per-panel bila beku tunggal gagal (Venice: ev_008 R(48,-46), ev_014
# L(-24,30), ev_015 R(24,-46) — himpunan layak disjoin, dibuktikan sweep 65
# kandidat); WARIS: panel yang per-panel-nya gagal memakai offset panel pertama
# yang lolos (S2 Zara ev_019 mewarisi (24,-70) dari ev_018)) — plan v3.4.3 tidak berubah.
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
export MC_NAMA=segmen-01-v9
export MC_T_END=179.827
