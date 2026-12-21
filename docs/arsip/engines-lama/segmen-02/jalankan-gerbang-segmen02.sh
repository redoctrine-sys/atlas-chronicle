#!/bin/bash
# Jalankan SEMUA gerbang segmen-02 v1 lewat JALUR RESMI (anim_3menit + MC_PLAN).
# Pola: segmen-01/jalankan-gerbang-segmen01-v4.sh. Keluaran ke segmen-02/gerbang-v1/.
# Prasyarat: segmen-02-v1.srt sudah dibangun (bangun-srt-segmen02.py, 36 cue).
D=../segmen-02
source $D/env-segmen-02.sh
export MC_PROD=..
mkdir -p $D/gerbang-v1
cd ../../../skills/map-collage-events/scripts
for g in cek_leader cek_terpotong cek_tag_terdekat cek_rel cek_label_ai; do
  neg=""; [ "$g" != cek_leader ] && neg="--uji-negatif"
  echo "=== $g $(date +%T)"
  python3 $g.py --builder anim_3menit --plan $MC_PLAN --per-shot --rentang SH001-SH026 $neg --hasil $D/gerbang-v1/$g.json > $D/gerbang-v1/$g.txt 2>&1
  echo "exit $? $(grep -m1 -i -E "LOLOS|GAGAL" $D/gerbang-v1/$g.txt | cut -c1-200)"
done
echo "=== cek_label_polity $(date +%T)"
python3 cek_label_polity.py --uji-negatif > $D/gerbang-v1/cek_label_polity.txt 2>&1
echo "exit $? $(grep -m1 -i -E "LOLOS|GAGAL" $D/gerbang-v1/cek_label_polity.txt | cut -c1-200)"
echo "=== cek_subtitle --dari-plan $(date +%T)"
python3 cek_subtitle.py --dari-plan --plan $MC_PLAN --rentang SH001-SH026 --naskah ../naskah/naskah-1204-v3.4.3-padat.md --daftar-pecah --hasil $D/gerbang-v1/cek_subtitle_dari_plan.json > $D/gerbang-v1/cek_subtitle_dari_plan.txt 2>&1
echo "exit $? $(grep -m1 -i -E "LOLOS|GAGAL" $D/gerbang-v1/cek_subtitle_dari_plan.txt | cut -c1-200)"
echo "=== cek_subtitle --srt $(date +%T)"
python3 cek_subtitle.py --srt $D/segmen-02-v1.srt --naskah ../naskah/naskah-1204-v3.4.3-padat.md --plan $MC_PLAN --rentang SH001-SH026 --daftar-pecah --hasil $D/gerbang-v1/cek_subtitle_srt.json > $D/gerbang-v1/cek_subtitle_srt.txt 2>&1
echo "exit $? $(grep -m1 -i -E "LOLOS|GAGAL" $D/gerbang-v1/cek_subtitle_srt.txt | cut -c1-200)"
echo "=== cek_panel_min6 $(date +%T)"
cd ../../../skills/story-and-shots/scripts
python3 rencana_cek.py panel6 $MC_PLAN > $D/gerbang-v1/cek_panel_min6.txt 2>&1
echo "exit $? $(grep -m1 -i -E "PANEL6" $D/gerbang-v1/cek_panel_min6.txt | cut -c1-200)"
echo "=== lint-plan $(date +%T)"
cd ..
python3 ../../../skills/story-and-shots/scripts/rencana_cek.py lint $MC_PLAN --builder scripts/build_shot_plan_segmen02.py --ledger segmen-02/still/ledger-still-segmen-02.md > $D/gerbang-v1/lint-plan.txt 2>&1
echo "exit $? $(grep -m1 -i -E "RENCANA" $D/gerbang-v1/lint-plan.txt | cut -c1-200)"
echo "=== SEMUA GERBANG SEGMEN-02 V1 SELESAI $(date +%T)"
