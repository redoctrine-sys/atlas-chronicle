#!/bin/bash
# Jalankan SEMUA gerbang segmen-01 v4 (keputusan Skipper 2026-12-11) lewat JALUR RESMI (anim_3menit + MC_PLAN).
# Pola: segmen-01/jalankan-gerbang-segmen01-v2.sh (ronde 1). Keluaran ke segmen-01/gerbang-v4/.
# SRT v3 = salinan v2 (plan tidak berubah).
D=../segmen-01
source $D/env-segmen-01-v4.sh
export MC_PROD=..
mkdir -p $D/gerbang-v4
cd ../../../skills/map-collage-events/scripts
for g in cek_leader cek_terpotong cek_tag_terdekat cek_rel cek_label_ai; do
  neg=""; [ "$g" != cek_leader ] && neg="--uji-negatif"
  echo "=== $g $(date +%T)"
  python3 $g.py --builder anim_3menit --plan $MC_PLAN --per-shot --rentang SH001-SH027 $neg --hasil $D/gerbang-v4/$g.json > $D/gerbang-v4/$g.txt 2>&1
  echo "exit $? $(grep -m1 -i -E "LOLOS|GAGAL" $D/gerbang-v4/$g.txt | cut -c1-200)"
done
echo "=== cek_label_polity $(date +%T)"
python3 cek_label_polity.py --uji-negatif > $D/gerbang-v4/cek_label_polity.txt 2>&1
echo "exit $? $(grep -m1 -i -E "LOLOS|GAGAL" $D/gerbang-v4/cek_label_polity.txt | cut -c1-200)"
echo "=== cek_subtitle --dari-plan $(date +%T)"
python3 cek_subtitle.py --dari-plan --plan $MC_PLAN --rentang SH001-SH027 --naskah ../naskah/naskah-1204-v3.4.3-padat.md --daftar-pecah --hasil $D/gerbang-v4/cek_subtitle_dari_plan.json > $D/gerbang-v4/cek_subtitle_dari_plan.txt 2>&1
echo "exit $? $(grep -m1 -i -E "LOLOS|GAGAL" $D/gerbang-v4/cek_subtitle_dari_plan.txt | cut -c1-200)"
echo "=== cek_subtitle --srt $(date +%T)"
python3 cek_subtitle.py --srt $D/segmen-01-v4.srt --naskah ../naskah/naskah-1204-v3.4.3-padat.md --plan $MC_PLAN --rentang SH001-SH027 --daftar-pecah --hasil $D/gerbang-v4/cek_subtitle_srt.json > $D/gerbang-v4/cek_subtitle_srt.txt 2>&1
echo "exit $? $(grep -m1 -i -E "LOLOS|GAGAL" $D/gerbang-v4/cek_subtitle_srt.txt | cut -c1-200)"
echo "=== cek_panel_min6 $(date +%T)"
cd ../../../skills/story-and-shots/scripts
python3 rencana_cek.py panel6 $MC_PLAN > $D/gerbang-v4/cek_panel_min6.txt 2>&1
echo "exit $? $(grep -m1 -i -E "PANEL6" $D/gerbang-v4/cek_panel_min6.txt | cut -c1-200)"
echo "=== lint-plan $(date +%T)"
cd ..
python3 ../../../skills/story-and-shots/scripts/rencana_cek.py lint $MC_PLAN --builder scripts/build_shot_plan_segmen01.py --ledger segmen-01/still/ledger-still-segmen-01.md > $D/gerbang-v4/lint-plan.txt 2>&1
echo "exit $? $(grep -m1 -i -E "RENCANA" $D/gerbang-v4/lint-plan.txt | cut -c1-200)"
echo "=== SEMUA GERBANG V4 SELESAI $(date +%T)"
