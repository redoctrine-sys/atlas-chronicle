#!/bin/bash
# Gerbang PLAN v36 segmen 03 (2026-12-12) — tanpa render.
# Pola gerbang-geometri-20261212 (S4) + lint/panel6/subtitle/label-polity.
D=../segmen-03
source $D/env-segmen-03-v4.sh
export MC_PROD=..
mkdir -p $D/gerbang-plan-v36
cd ../../../skills/map-collage-events/scripts
R="--builder anim_3menit --per-shot --rentang SH001-SH020"
run(){ echo "=== $1"; shift; "$@" > $D/gerbang-plan-v36/$1.txt 2>&1; echo "exit $?"; }
# geometri
for g in cek_leader cek_terpotong cek_tag_terdekat cek_rel cek_label_ai; do
  neg=""; [ "$g" != cek_leader ] && neg="--uji-negatif"
  echo "=== $g $(date +%T)"
  python3 $g.py --builder anim_3menit --plan $MC_PLAN --per-shot --rentang SH001-SH020 $neg --hasil $D/gerbang-plan-v36/$g.json > $D/gerbang-plan-v36/$g.txt 2>&1
  echo "exit $? $(grep -m1 -E '^CEK_' $D/gerbang-plan-v36/$g.txt | cut -c1-220)"
done
echo "=== cek_lokasi_dalam_frame $(date +%T)"
python3 cek_lokasi_dalam_frame.py $R --hasil $D/gerbang-plan-v36/cek_lokasi_dalam_frame.json > $D/gerbang-plan-v36/cek_lokasi_dalam_frame.txt 2>&1
echo "exit $? $(grep -m1 -E '^CEK_' $D/gerbang-plan-v36/cek_lokasi_dalam_frame.txt | cut -c1-220)"
python3 cek_lokasi_dalam_frame.py $R --uji-negatif --hasil $D/gerbang-plan-v36/cek_lokasi_dalam_frame-negatif.json > $D/gerbang-plan-v36/cek_lokasi_dalam_frame-negatif.txt 2>&1
echo "exit $? (uji negatif; GAGAL=alat sehat) $(grep -m1 -E '^CEK_' $D/gerbang-plan-v36/cek_lokasi_dalam_frame-negatif.txt | cut -c1-220)"
for g in cek_label_dinamis_tampil cek_peta_tanpa_hitam cek_nama_vo_tampak cek_label_tumpang_jangkar cek_kliping_posisi; do
  echo "=== $g $(date +%T)"
  python3 $g.py $R --uji-negatif --hasil $D/gerbang-plan-v36/$g.json > $D/gerbang-plan-v36/$g.txt 2>&1
  echo "exit $? $(grep -m1 -E '^CEK_' $D/gerbang-plan-v36/$g.txt | cut -c1-220)"
done
echo "=== cek_label_polity $(date +%T)"
python3 cek_label_polity.py --uji-negatif > $D/gerbang-plan-v36/cek_label_polity.txt 2>&1
echo "exit $? $(grep -m1 -E '^CEK_LABEL_POLITY' $D/gerbang-plan-v36/cek_label_polity.txt | cut -c1-220)"
echo "=== cek_subtitle --dari-plan $(date +%T)"
python3 cek_subtitle.py --dari-plan --plan $MC_PLAN --rentang SH001-SH020 --naskah ../naskah/naskah-1204-v3.6-padat.md --daftar-pecah --hasil $D/gerbang-plan-v36/cek_subtitle_dari_plan.json > $D/gerbang-plan-v36/cek_subtitle_dari_plan.txt 2>&1
echo "exit $? $(grep -m1 -i -E 'LOLOS|GAGAL' $D/gerbang-plan-v36/cek_subtitle_dari_plan.txt | cut -c1-220)"
echo "=== cek_subtitle --srt $(date +%T)"
python3 cek_subtitle.py --srt $D/segmen-03-v4.srt --naskah ../naskah/naskah-1204-v3.6-padat.md --plan $MC_PLAN --rentang SH001-SH020 --daftar-pecah --hasil $D/gerbang-plan-v36/cek_subtitle_srt.json > $D/gerbang-plan-v36/cek_subtitle_srt.txt 2>&1
echo "exit $? $(grep -m1 -i -E 'LOLOS|GAGAL' $D/gerbang-plan-v36/cek_subtitle_srt.txt | cut -c1-220)"
echo "=== cek_panel_min6 $(date +%T)"
python3 ../../../skills/story-and-shots/scripts/rencana_cek.py panel6 $MC_PLAN > $D/gerbang-plan-v36/cek_panel_min6.txt 2>&1
echo "exit $? $(grep -m1 -i -E 'PANEL6' $D/gerbang-plan-v36/cek_panel_min6.txt | cut -c1-220)"
echo "=== lint-plan $(date +%T)"
cd ..
python3 ../../../skills/story-and-shots/scripts/rencana_cek.py lint $MC_PLAN --builder ../../../skills/story-and-shots/scripts/bangun_rencana_segmen.py --ledger segmen-03/still/ledger-still-segmen-03.md > $D/gerbang-plan-v36/lint-plan.txt 2>&1
echo "exit $? $(grep -m1 -i -E 'RENCANA' $D/gerbang-plan-v36/lint-plan.txt | cut -c1-220)"
echo "=== SEMUA GERBANG PLAN V36 03MEN 03 SELESAI $(date +%T)"
