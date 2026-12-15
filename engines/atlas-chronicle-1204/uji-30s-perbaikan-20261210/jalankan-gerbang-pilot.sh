#!/bin/bash
# Regresi pilot: builder anim_3menit TANPA env (jalur pilot), rentang SH026-SH030.
D=../uji-30s-perbaikan-20261210
export MC_WORK=../external/map-collage
R=${R:-SH026-SH030}
cd ../../../skills/map-collage-events/scripts
for g in ${G:-cek_leader cek_terpotong cek_tag_terdekat}; do
  neg=""; [ "$g" != cek_leader ] && neg="--uji-negatif"
  echo "=== $g $R $(date +%T)"
  python3 $g.py --builder anim_3menit --plan ../shot_plan.json --per-shot --rentang $R $neg --hasil $D/gerbang-pilot/$g-$R.json > $D/gerbang-pilot/$g-$R.txt 2>&1
  echo "exit $? $(tail -2 $D/gerbang-pilot/$g-$R.txt | head -1 | cut -c1-160)"
done
