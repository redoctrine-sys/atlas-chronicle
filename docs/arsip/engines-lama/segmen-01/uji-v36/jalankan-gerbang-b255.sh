#!/bin/bash
# Gerbang plan uji S1 v3.6 (pola S3 v3), sebelum render.
D=../../segmen-01/uji-v36
source $D/env-uji-v36.sh
mkdir -p $D/gerbang-b255
cd ../../../../skills/map-collage-events/scripts
R="--builder anim_3menit --per-shot --rentang SH001-SH027"
for g in cek_leader cek_terpotong cek_tag_terdekat cek_rel cek_label_ai cek_lokasi_dalam_frame cek_label_dinamis_tampil cek_peta_tanpa_hitam cek_nama_vo_tampak cek_label_tumpang_jangkar cek_kliping_posisi; do
  neg="--uji-negatif"; [ "$g" = cek_leader ] && neg=""
  echo "=== $g $(date +%T)"
  python3 $g.py --builder anim_3menit --plan $MC_PLAN --per-shot --rentang SH001-SH027 $neg --hasil $D/gerbang-b255/$g.json > $D/gerbang-b255/$g.txt 2>&1
  echo "exit $? $(grep -m1 -E '^CEK_' $D/gerbang-b255/$g.txt | cut -c1-220)"
done
echo "=== cek_tertunda_rintangan jaring $(date +%T)"
python3 cek_tertunda_rintangan.py $R > $D/gerbang-b255/cek_tertunda_rintangan.txt 2>&1
echo "exit $? $(grep -m1 -E '^CEK_' $D/gerbang-b255/cek_tertunda_rintangan.txt | cut -c1-220)"
echo "=== cek_label_polity $(date +%T)"
python3 cek_label_polity.py --uji-negatif > $D/gerbang-b255/cek_label_polity.txt 2>&1
echo "exit $? $(grep -m1 -E '^CEK_LABEL_POLITY' $D/gerbang-b255/cek_label_polity.txt | cut -c1-220)"
echo "=== cek_subtitle dari-plan $(date +%T)"
python3 cek_subtitle.py --dari-plan --plan $MC_PLAN --rentang SH001-SH027 --naskah ../../naskah/naskah-1204-v3.6-padat.md --daftar-pecah --hasil $D/gerbang-b255/cek_subtitle_dari_plan.json > $D/gerbang-b255/cek_subtitle_dari_plan.txt 2>&1
echo "exit $? $(grep -m1 -i -E 'LOLOS|GAGAL' $D/gerbang-b255/cek_subtitle_dari_plan.txt | cut -c1-220)"
echo "=== cek_subtitle srt $(date +%T)"
python3 cek_subtitle.py --srt $D/segmen-01-uji-v36.srt --naskah ../../naskah/naskah-1204-v3.6-padat.md --plan $MC_PLAN --rentang SH001-SH027 --daftar-pecah --hasil $D/gerbang-b255/cek_subtitle_srt.json > $D/gerbang-b255/cek_subtitle_srt.txt 2>&1
echo "exit $? $(grep -m1 -i -E 'LOLOS|GAGAL' $D/gerbang-b255/cek_subtitle_srt.txt | cut -c1-220)"
cd ../../../../skills/story-and-shots/scripts
echo "=== panel6 $(date +%T)"
python3 rencana_cek.py panel6 $MC_PLAN > $D/gerbang-b255/cek_panel_min6.txt 2>&1
echo "exit $? $(grep -m1 -i -E 'PANEL6' $D/gerbang-b255/cek_panel_min6.txt | cut -c1-220)"
echo "=== lint $(date +%T)"
cd ../..
python3 ../../../../skills/story-and-shots/scripts/rencana_cek.py lint $MC_PLAN --builder scripts/build_shot_plan_segmen01.py --ledger segmen-01/still/ledger-still-segmen-01.md > $D/gerbang-b255/lint-plan.txt 2>&1
echo "exit $? $(grep -m1 -i -E 'RENCANA' $D/gerbang-b255/lint-plan.txt | cut -c1-220)"
echo "=== GERBANG PLAN UJI SELESAI $(date +%T)"
