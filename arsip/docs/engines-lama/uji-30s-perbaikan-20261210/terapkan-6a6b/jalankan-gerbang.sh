#!/bin/bash
# Jalankan ulang gerbang frame pada plan 30 dtk Opus lewat JALUR RESMI (anim_3menit + MC_PLAN), tanpa adapter.
D=../../uji-30s-perbaikan-20261210/terapkan-6a6b
source $D/env-opus-6a.sh
cd ../../../../skills/map-collage-events/scripts
G="$*"; [ -z "$G" ] && G="cek_leader cek_terpotong cek_tag_terdekat cek_rel cek_label_ai"
for g in $G; do
  neg=""; [ "$g" != cek_leader ] && neg="--uji-negatif"
  echo "=== $g $(date +%T)"
  python3 $g.py --builder anim_3menit --plan $MC_PLAN --per-shot --rentang V001-V004 $neg --hasil $D/gerbang/$g.json > $D/gerbang/$g.txt 2>&1
  echo "exit $? $(tail -2 $D/gerbang/$g.txt | head -1 | cut -c1-200)"
done
