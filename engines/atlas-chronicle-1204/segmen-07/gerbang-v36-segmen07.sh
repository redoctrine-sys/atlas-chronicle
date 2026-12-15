#!/bin/bash
U=../segmen-07; G=$U/gerbang-geometri-v36
mkdir -p $G; source $U/env-segmen-07.sh; cd ../external/map-collage
SCR=../../../skills/map-collage-events/scripts
echo "### SEGMEN 07 rentang $MC_RENTANG plan $MC_PLAN $(date +%T) builder_sha=$(sha256sum anim_3menit.py | cut -c1-12)" > $G/ringkasan.log
for gate in cek_leader cek_terpotong cek_tag_terdekat cek_rel cek_label_ai cek_lokasi_dalam_frame cek_label_dinamis_tampil cek_peta_tanpa_hitam cek_nama_vo_tampak cek_label_tumpang_jangkar cek_kliping_posisi cek_tertunda_rintangan; do
  python3 $SCR/$gate.py --builder anim_3menit --per-shot --rentang $MC_RENTANG --plan $MC_PLAN --hasil $G/$gate.json > $G/$gate.txt 2>&1
  ec=$?; echo "$gate exit=$ec $(grep -E '^CEK_' $G/$gate.txt | tail -1)" >> $G/ringkasan.log; echo "07 $gate exit=$ec"
done
python3 $SCR/cek_label_polity.py --uji-negatif > $G/cek_label_polity.txt 2>&1
echo "cek_label_polity exit=$? $(grep -E '^CEK_' $G/cek_label_polity.txt | tail -1)" >> $G/ringkasan.log
echo "### SEGMEN 07 SELESAI $(date +%T) builder_sha=$(sha256sum anim_3menit.py | cut -c1-12)" >> $G/ringkasan.log
cat $G/ringkasan.log
