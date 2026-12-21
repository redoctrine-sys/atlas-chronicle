#!/bin/bash
D=../../segmen-01/final-v36
source $D/env-final-v36.sh
B=$D/builder-beku/anim_3menit.py
cd ../../../../skills/map-collage-events/scripts
run(){ # nama, lalu perintah...
  local g=$1; shift
  for i in 1 2 3; do
    echo "=== $g percobaan$i $(date +%T)"
    "$@" > $D/gerbang/$g.txt 2>&1; ec=$?
    echo "exit $ec $(grep -m1 -E '^CEK_|LOLOS|GAGAL' $D/gerbang/$g.txt | cut -c1-200)"
    [ $ec -ne 137 ] && break
    sleep 60
  done
}
for g in cek_leader cek_tag_terdekat cek_rel cek_label_ai cek_lokasi_dalam_frame cek_label_dinamis_tampil cek_peta_tanpa_hitam cek_nama_vo_tampak cek_label_tumpang_jangkar cek_kliping_posisi; do
  neg="--uji-negatif"
  case "$g" in cek_leader|cek_nama_vo_tampak|cek_lokasi_dalam_frame) neg="";; esac
  run $g python3 $g.py --builder $B --plan $MC_PLAN --per-shot --rentang SH001-SH027 $neg --hasil $D/gerbang/$g.json
done
run cek_tertunda_rintangan python3 cek_tertunda_rintangan.py --builder $B --per-shot --rentang SH001-SH027
run cek_label_polity python3 cek_label_polity.py --uji-negatif
run cek_subtitle_dari_plan python3 cek_subtitle.py --dari-plan --plan $MC_PLAN --rentang SH001-SH027 --naskah ../../naskah/naskah-1204-v3.6-padat.md --daftar-pecah --hasil $D/gerbang/cek_subtitle_dari_plan.json
run cek_subtitle_srt python3 cek_subtitle.py --srt $D/s1-final-v36-bersuara.srt --naskah ../../naskah/naskah-1204-v3.6-padat.md --plan $MC_PLAN --rentang SH001-SH027 --daftar-pecah --hasil $D/gerbang/cek_subtitle_srt.json
cd ../../../../skills/story-and-shots/scripts
run cek_panel_min6 python3 rencana_cek.py panel6 $MC_PLAN
echo SELESAI $(date +%T)
