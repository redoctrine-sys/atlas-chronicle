#!/bin/bash
D=../../segmen-01/final-v36
source $D/env-final-v36.sh
B=$D/builder-beku/anim_3menit.py
cd ../..
python3 ~/workspace/redoctrine-video-skills/skills/story-and-shots/scripts/rencana_cek.py lint $MC_PLAN --builder scripts/build_shot_plan_segmen01.py --ledger segmen-01/still/ledger-still-segmen-01.md > $D/gerbang/lint-plan.txt 2>&1
echo "lint exit $? $(tail -1 $D/gerbang/lint-plan.txt)"
cd ../../../../skills/map-collage-events/scripts
for g in cek_leader cek_terpotong cek_tag_terdekat cek_lokasi_dalam_frame cek_label_dinamis_tampil cek_nama_vo_tampak; do
  neg="--uji-negatif"
  case "$g" in cek_leader|cek_nama_vo_tampak|cek_lokasi_dalam_frame) neg="";; esac
  for i in 1 2 3; do
    echo "=== $g percobaan$i $(date +%T)"
    python3 $g.py --builder $B --plan $MC_PLAN --per-shot --rentang SH001-SH027 $neg --hasil $D/gerbang/$g.json > $D/gerbang/$g.txt 2>&1; ec=$?
    echo "exit $ec $(grep -m1 -E "^CEK_" $D/gerbang/$g.txt | cut -c1-160)"
    [ $ec -ne 137 ] && break; sleep 60
  done
done
python3 cek_label_polity.py --uji-negatif > $D/gerbang/cek_label_polity.txt 2>&1
echo "cek_label_polity exit $? $(grep -m1 -E '^CEK_LABEL_POLITY' $D/gerbang/cek_label_polity.txt)"
echo SELESAI $(date +%T)
