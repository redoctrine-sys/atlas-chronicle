# Env rakit segmen 2 v5 (Fase B, 2026-12-11) — builder 65bf97be (v9+CHÂLUS: kotak panel
# TERLIHAT per potongan di rects/rects_leader/occluders resolver (bukan PANEL_BOX nominal);
# CLIP_OFF per-panel ev_023 (-210,90) — kliping SH020-21 geser 100 px kiri, tag CHÂLUS
# bebas; resolver kini memilih A(0,24)=(-48.5,24) untuk CHÂLUS (di atas kertas SH019,
# bersih dari kliping); S2 Zara ev_018 (24,-70), ev_019 mewarisi (24,-70), 0
# TERTUNDA-RINTANGAN; label dinamis DI ATAS leader + uji lintasan-inti N=40; pengecualian
# 6a-1 ev_004 DISETUJUI Skipper 17:46) — plan v3.4.3 tidak berubah.
# (_loctag_coba masa hidup penuh: CHÂLUS (-121,8) di daratan Prancis, France tampil;
# CLIP_OFF per-panel; FLASHBACK; peta v4 "Champa") + peta v4 baru.
# Jalur resmi builder ~/workspace/map-collage/anim_3menit.py via env
# MC_PLAN/MC_RENTANG/MC_T_END/MC_STILL_DIR/MC_NAMA — tanpa adapter yang menimpa global.
# MC_STILL_DIR = still-tautan (symlink pnl-<aset>.png -> still/<aset>.png): builder
# membaca 'pnl-%s.png' % aset.split('_')[-1]; pola symlink sama seperti segmen 1.
# MC_LABEL_DINAMIS_DETAIL / MC_LABEL_DINAMIS / MC_SHOTPLAN / MC_TEKS_PANEL
# = berkas segmen (dibangun dari plan segmen-02, BUKAN pilot); anim_3menit.py
# sendiri hanya membaca MC_PLAN/MC_RENTANG/MC_T_END/MC_STILL_DIR/MC_NAMA.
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
export MC_NAMA=segmen-02-v5
export MC_T_END=177.352
