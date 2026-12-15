#!/bin/bash
SCR=../../../skills/map-collage-events/scripts
cd ../external/map-collage
for s in 06 07; do
 U=../segmen-$s; G=$U/gerbang-geometri-v36
 source $U/env-segmen-$s.sh
 echo "### ITERASI panel_x/jangkar segmen $s $(date +%T) builder_sha=$(sha256sum anim_3menit.py | cut -c1-12) plan_sha=$(sha256sum $MC_PLAN | cut -c1-12)" >> $G/ringkasan.log
 if [ $s = 06 ]; then GATES="cek_leader cek_kliping_posisi cek_nama_vo_tampak cek_tertunda_rintangan cek_label_polity"; else GATES="cek_terpotong cek_label_dinamis_tampil cek_nama_vo_tampak cek_kliping_posisi cek_tertunda_rintangan"; fi
 for gate in $GATES; do
  if [ $gate = cek_label_polity ]; then python3 $SCR/$gate.py --uji-negatif > $G/$gate.txt 2>&1
  else python3 $SCR/$gate.py --builder anim_3menit --per-shot --rentang $MC_RENTANG --plan $MC_PLAN --hasil $G/$gate.json > $G/$gate.txt 2>&1; fi
  ec=$?; echo "$gate exit=$ec $(grep -E '^CEK_' $G/$gate.txt | tail -1)" >> $G/ringkasan.log; echo "$s $gate exit=$ec"
 done
done
echo SELESAI-ITERASI
