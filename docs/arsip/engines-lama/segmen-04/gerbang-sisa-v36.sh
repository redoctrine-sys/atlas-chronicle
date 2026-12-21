#!/bin/bash
# Gerbang geometri sisa S4/S5 v3.6, serial + retry OOM (pekerja segmen lain
# menjalankan gerbang paralel; memori VM habis berkala). Pemakaian:
# gerbang-sisa-v36.sh 04 cek_label_ai cek_lokasi ...
seg=$1; shift
D=../segmen-$seg
source $D/env-segmen-$seg.sh
export MC_PROD=.. MC_NAMA=segmen-$seg-v36
cd ../../../skills/map-collage-events/scripts
run() {
  local nama=$1; shift
  local coba=1
  while [ $coba -le 6 ]; do
    "$@" > $D/gerbang-plan-v36/$nama.txt 2>&1
    local ex=$?
    if [ $ex -ne 137 ]; then
      echo "$nama exit=$ex $(grep -m1 -E '^CEK_' $D/gerbang-plan-v36/$nama.txt | cut -c1-160)" | tee -a $D/gerbang-plan-v36/ringkasan.log
      return
    fi
    echo "$nama OOM coba $coba, tidur 90 dtk" >> $D/gerbang-plan-v36/ringkasan.log
    sleep 90; coba=$((coba+1))
  done
  echo "$nama GAGAL-OOM sesudah 6 coba" | tee -a $D/gerbang-plan-v36/ringkasan.log
}
for g in "$@"; do
  case $g in
    cek_leader) run $g python3 $g.py --builder anim_3menit --plan $MC_PLAN --per-shot --rentang $MC_RENTANG --hasil $D/gerbang-plan-v36/$g.json;;
    cek_terpotong|cek_tag_terdekat|cek_rel|cek_label_ai) run $g python3 $g.py --builder anim_3menit --plan $MC_PLAN --per-shot --rentang $MC_RENTANG --uji-negatif --hasil $D/gerbang-plan-v36/$g.json;;
    cek_lokasi_dalam_frame) run $g python3 $g.py --builder anim_3menit --per-shot --rentang $MC_RENTANG --hasil $D/gerbang-plan-v36/$g.json;;
    cek_lokasi_negatif) run $g python3 cek_lokasi_dalam_frame.py --builder anim_3menit --per-shot --rentang $MC_RENTANG --uji-negatif --hasil $D/gerbang-plan-v36/$g.json;;
    cek_kliping_posisi) run $g python3 $g.py --builder anim_3menit --per-shot --rentang $MC_RENTANG --uji-negatif --simpan-posisi $D/gerbang-plan-v36/snap-kliping.json --hasil $D/gerbang-plan-v36/$g.json;;
    *) run $g python3 $g.py --builder anim_3menit --per-shot --rentang $MC_RENTANG --uji-negatif --hasil $D/gerbang-plan-v36/$g.json;;
  esac
done
echo "builder sha256 akhir $(sha256sum ../external/map-collage/anim_3menit.py | cut -c1-16)" >> $D/gerbang-plan-v36/ringkasan.log
