#!/bin/bash
# Gerbang plan final S1 v3.6, builder BEKU final-v36/builder-beku.
# cek_nama_vo_tampak + cek_lokasi_dalam_frame TANPA --uji-negatif (tugas final).
D=../../segmen-01/final-v36
source $D/env-final-v36.sh
mkdir -p $D/gerbang
B=$D/builder-beku/anim_3menit.py
cd ../../../../skills/map-collage-events/scripts
for g in cek_leader cek_terpotong cek_tag_terdekat cek_rel cek_label_ai cek_lokasi_dalam_frame cek_label_dinamis_tampil cek_peta_tanpa_hitam cek_nama_vo_tampak cek_label_tumpang_jangkar cek_kliping_posisi; do
  neg="--uji-negatif"
  case "$g" in cek_leader|cek_nama_vo_tampak|cek_lokasi_dalam_frame) neg="";; esac
  echo "=== $g $(date +%T)"
  python3 $g.py --builder $B --plan $MC_PLAN --per-shot --rentang SH001-SH027 $neg --hasil $D/gerbang/$g.json > $D/gerbang/$g.txt 2>&1
  echo "exit $? $(grep -m1 -E '^CEK_' $D/gerbang/$g.txt | cut -c1-220)"
done
echo "=== cek_tertunda_rintangan jaring $(date +%T)"
python3 cek_tertunda_rintangan.py --builder $B --per-shot --rentang SH001-SH027 > $D/gerbang/cek_tertunda_rintangan.txt 2>&1
echo "exit $? $(grep -m1 -E '^CEK_' $D/gerbang/cek_tertunda_rintangan.txt | cut -c1-220)"
echo "=== cek_label_polity $(date +%T)"
python3 cek_label_polity.py --uji-negatif > $D/gerbang/cek_label_polity.txt 2>&1
echo "exit $? $(grep -m1 -E '^CEK_LABEL_POLITY' $D/gerbang/cek_label_polity.txt | cut -c1-220)"
echo "=== cek_subtitle dari-plan $(date +%T)"
python3 cek_subtitle.py --dari-plan --plan $MC_PLAN --rentang SH001-SH027 --naskah ../../naskah/naskah-1204-v3.6-padat.md --daftar-pecah --hasil $D/gerbang/cek_subtitle_dari_plan.json > $D/gerbang/cek_subtitle_dari_plan.txt 2>&1
echo "exit $? $(grep -m1 -i -E 'LOLOS|GAGAL' $D/gerbang/cek_subtitle_dari_plan.txt | cut -c1-220)"
echo "=== cek_subtitle srt $(date +%T)"
python3 cek_subtitle.py --srt $D/segmen-01-final-v36.srt --naskah ../../naskah/naskah-1204-v3.6-padat.md --plan $MC_PLAN --rentang SH001-SH027 --daftar-pecah --hasil $D/gerbang/cek_subtitle_srt.json > $D/gerbang/cek_subtitle_srt.txt 2>&1
echo "exit $? $(grep -m1 -i -E 'LOLOS|GAGAL' $D/gerbang/cek_subtitle_srt.txt | cut -c1-220)"
cd ../../../../skills/story-and-shots/scripts
echo "=== panel6 $(date +%T)"
python3 rencana_cek.py panel6 $MC_PLAN > $D/gerbang/cek_panel_min6.txt 2>&1
echo "exit $? $(grep -m1 -i -E 'PANEL6' $D/gerbang/cek_panel_min6.txt | cut -c1-220)"
echo "=== lint $(date +%T)"
cd ../..
python3 ../../../../skills/story-and-shots/scripts/rencana_cek.py lint $MC_PLAN --builder scripts/build_shot_plan_segmen01.py --ledger segmen-01/still/ledger-still-segmen-01.md > $D/gerbang/lint-plan.txt 2>&1
echo "exit $? $(grep -m1 -i -E 'RENCANA' $D/gerbang/lint-plan.txt | cut -c1-220)"
echo "=== GERBANG PLAN FINAL SELESAI $(date +%T)"
