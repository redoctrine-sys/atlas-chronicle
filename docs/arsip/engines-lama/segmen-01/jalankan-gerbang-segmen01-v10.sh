#!/bin/bash
# Jalankan SEMUA gerbang segmen-01 v10 (2026-12-12, Opus review asli v9) lewat JALUR RESMI (anim_3menit + MC_PLAN).
# Pola: segmen-01/jalankan-gerbang-segmen01-v8.sh; builder 985574eb (v8 + resolver tag lokasi:
# kotak tag pin keluarga SESAMA-PIN sebagai rintangan (ev_008: tag A menumpang loctag VENICE
# 268 px di SH009 f1740, cek_terpotong GAGAL di v8); konteks semua panel berkunci sama;
# belah per-panel bila beku tunggal gagal (Venice: ev_008 R(48,-46), ev_014 L(-24,30),
# ev_015 R(24,-46)); WARIS bila per-panel gagal (S2 Zara ev_019 mewarisi (24,-70));
# pengecualian 6a-1 ev_004 DISETUJUI Skipper 17:46; T2 leader tambat +
# jejak geometri cek_leader; T3 PANEL_BOX 670x498 + kandidat L(-8,-46)).
# Keluaran ke segmen-01/gerbang-v10/. SRT v10 = salinan byte-identik v9 (plan tidak berubah).
# CATATAN (b): SYARAT TUTUP (Skipper 2026-12-11 16:56) — probe gerbang builder 985574eb:
# terpotong 2 (hanya wart tag C), leader 87/87, tag_terdekat 0 + 4 peringatan,
# (b) 1 (halo pudar SH025 f4707 Champagne, alpha 0,27). Sisa 1 S1 + 3 S2 adalah bingkai
# HALO PUDAR — pertanyaan desain gerbang (apakah halo pudar dihitung pelanggaran),
# diajukan ke review Opus v9; BUKAN cacat baru.
# CATATAN T5/T6 (steer 15:59 WIB): Opus sedang memperbaiki cek_label_dinamis_tampil.py
# (T5) + cek_lokasi_dalam_frame.py (T6) paralel; skrip JANGAN diubah. Bila gerbang
# mendarat di tengah edit Opus, jalankan ulang sesudah Opus melapor selesai.
# Sha skrip (b)/(c) sebelum suite: (b) 3183603d..., (c) 47aa1f72... — cek ulang sesudah suite.
# CATATAN 6a (v7->v8): render log v7 mencatat 1 GAGAL (6a) ev_004 anchor (702,195)
# t=22.75 — anchor 32,8 px dari tepi panel sejati. Pengecualian 6a-1 DISETUJUI Skipper
# 2026-12-11 17:46 (titik terburuk terverifikasi: minimum 32,8 px di t=22,75);
# builder v8 mencatat LOLOS-PENGECUALIAN [6a-1], 0 GAGAL (6a). Ambang 60 px TETAP,
# PANEL_BOX tetap 670 (tidak dikembalikan ke 640).
D=../segmen-01
source $D/env-segmen-01-v10.sh
export MC_PROD=..
mkdir -p $D/gerbang-v10
cd ../../../skills/map-collage-events/scripts
R="--builder anim_3menit --per-shot --rentang SH001-SH027"
echo "=== cek_tertunda_rintangan --log $(date +%T)"
python3 cek_tertunda_rintangan.py --log $D/render/render-v10.log > $D/gerbang-v10/cek_tertunda_rintangan.txt 2>&1
echo "exit $? $(grep -m1 -E "^CEK_" $D/gerbang-v10/cek_tertunda_rintangan.txt | cut -c1-200)"
python3 cek_tertunda_rintangan.py $R >> $D/gerbang-v10/cek_tertunda_rintangan.txt 2>&1
echo "exit $? (jaring kedua, tanpa render) $(grep -m1 -E "^CEK_" $D/gerbang-v10/cek_tertunda_rintangan.txt | cut -c1-200)"
for g in cek_leader cek_terpotong cek_tag_terdekat cek_rel cek_label_ai; do
  neg=""; [ "$g" != cek_leader ] && neg="--uji-negatif"
  echo "=== $g $(date +%T)"
  python3 $g.py --builder anim_3menit --plan $MC_PLAN --per-shot --rentang SH001-SH027 $neg --hasil $D/gerbang-v10/$g.json > $D/gerbang-v10/$g.txt 2>&1
  echo "exit $? $(grep -m1 -E "^CEK_" $D/gerbang-v10/$g.txt | cut -c1-200)"
done
echo "=== cek_lokasi_dalam_frame (c) $(date +%T)"
python3 cek_lokasi_dalam_frame.py $R --hasil $D/gerbang-v10/cek_lokasi_dalam_frame.json > $D/gerbang-v10/cek_lokasi_dalam_frame.txt 2>&1
echo "exit $? $(grep -m1 -E "^CEK_" $D/gerbang-v10/cek_lokasi_dalam_frame.txt | cut -c1-200)"
echo "=== cek_lokasi_dalam_frame --uji-negatif (c) $(date +%T)"
python3 cek_lokasi_dalam_frame.py $R --uji-negatif --hasil $D/gerbang-v10/cek_lokasi_dalam_frame-negatif.json > $D/gerbang-v10/cek_lokasi_dalam_frame-negatif.txt 2>&1
echo "exit $? $(grep -m1 -E "^CEK_" $D/gerbang-v10/cek_lokasi_dalam_frame-negatif.txt | cut -c1-200)"
echo "=== cek_label_dinamis_tampil (b) --uji-negatif $(date +%T)"
python3 cek_label_dinamis_tampil.py $R --uji-negatif --hasil $D/gerbang-v10/cek_label_dinamis_tampil.json > $D/gerbang-v10/cek_label_dinamis_tampil.txt 2>&1
echo "exit $? $(grep -m1 -E "^CEK_" $D/gerbang-v10/cek_label_dinamis_tampil.txt | cut -c1-200)"
echo "=== cek_kliping_posisi (a) --uji-negatif --video-lama v9 --video-baru v10 $(date +%T)"
python3 cek_kliping_posisi.py $R --uji-negatif --simpan-posisi $D/gerbang-v10/snap-kliping.json --video-lama $D/segmen-01-v9.mp4 --video-baru $D/segmen-01-v10.mp4 --hasil $D/gerbang-v10/cek_kliping_posisi.json > $D/gerbang-v10/cek_kliping_posisi.txt 2>&1
echo "exit $? $(grep -m1 -E "^CEK_" $D/gerbang-v10/cek_kliping_posisi.txt | cut -c1-200)"
echo "=== cek_label_polity $(date +%T)"
python3 cek_label_polity.py --uji-negatif > $D/gerbang-v10/cek_label_polity.txt 2>&1
echo "exit $? $(grep -m1 -i -E "LOLOS|GAGAL" $D/gerbang-v10/cek_label_polity.txt | cut -c1-200)"
echo "=== cek_subtitle --dari-plan $(date +%T)"
python3 cek_subtitle.py --dari-plan --plan $MC_PLAN --rentang SH001-SH027 --naskah ../naskah/naskah-1204-v3.4.3-padat.md --daftar-pecah --hasil $D/gerbang-v10/cek_subtitle_dari_plan.json > $D/gerbang-v10/cek_subtitle_dari_plan.txt 2>&1
echo "exit $? $(grep -m1 -i -E "LOLOS|GAGAL" $D/gerbang-v10/cek_subtitle_dari_plan.txt | cut -c1-200)"
echo "=== cek_subtitle --srt $(date +%T)"
python3 cek_subtitle.py --srt $D/segmen-01-v10.srt --naskah ../naskah/naskah-1204-v3.4.3-padat.md --plan $MC_PLAN --rentang SH001-SH027 --daftar-pecah --hasil $D/gerbang-v10/cek_subtitle_srt.json > $D/gerbang-v10/cek_subtitle_srt.txt 2>&1
echo "exit $? $(grep -m1 -i -E "LOLOS|GAGAL" $D/gerbang-v10/cek_subtitle_srt.txt | cut -c1-200)"
echo "=== cek_panel_min6 $(date +%T)"
cd ../../../skills/story-and-shots/scripts
python3 rencana_cek.py panel6 $MC_PLAN > $D/gerbang-v10/cek_panel_min6.txt 2>&1
echo "exit $? $(grep -m1 -i -E "PANEL6" $D/gerbang-v10/cek_panel_min6.txt | cut -c1-200)"
echo "=== lint-plan $(date +%T)"
cd ..
python3 ../../../skills/story-and-shots/scripts/rencana_cek.py lint $MC_PLAN --builder scripts/build_shot_plan_segmen01.py --ledger segmen-01/still/ledger-still-segmen-01.md > $D/gerbang-v10/lint-plan.txt 2>&1
echo "exit $? $(grep -m1 -i -E "RENCANA" $D/gerbang-v10/lint-plan.txt | cut -c1-200)"
echo "=== SEMUA GERBANG V9 SELESAI V10 $(date +%T)"
