#!/bin/bash
S=$HOME/workspace/redoctrine-video-skills/skills/map-collage-events/scripts
runseg(){ seg=$1; shift; cd $HOME/workspace/produksi-1204/segmen-$seg || exit 1
  source env-segmen-$seg.sh; out=gerbang-geometri-v36-20261212; log=$out/ringkasan-ulang.log
  echo "### ULANG SEGMEN $seg $(date +%H:%M:%S) builder $(sha256sum $HOME/workspace/map-collage/anim_3menit.py|cut -c1-16)" | tee -a $log
  for name in "$@"; do
    extra=""; outname=$name
    if [ "$name" = "cek_lokasi_dalam_frame-negatif" ]; then extra="--uji-negatif"; name=cek_lokasi_dalam_frame; fi
    python3 $S/$name.py --builder anim_3menit --per-shot --rentang $MC_RENTANG --plan $MC_PLAN $extra --hasil $out/$outname.json > $out/$outname.txt 2>&1; ec=$?
    echo "$outname exit=$ec $(grep -E '^[A-Z_]+: ' $out/$outname.txt | tail -1)" | tee -a $log
  done; }
runseg 08 cek_nama_vo_tampak
# S9 selesai
