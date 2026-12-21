#!/bin/bash
source ../../segmen-01/final-v36/env-final-v36.sh
D=../../segmen-01/final-v36/render
mkdir -p $D/seg
for k in $(seq 0 15); do
  f=$(printf "%s/seg/segmen-01-final-v36_s%02d.mp4" $D $k)
  dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f" 2>/dev/null)
  ok=$(python3 -c "
try: print(1 if float('$dur')>11.0 else 0)
except: print(0)")
  if [ "$ok" = 1 ]; then echo "sub $k sudah ada $dur"; continue; fi
  for coba in 1 2 3 4 5 6; do
    echo "== sub $k coba $coba $(date +%T) avail $(free -m|awk 'NR==2{print $7}')"
    python3 ../../segmen-01/final-v36/render-sekuensial.py $k >> $D/render.log 2>&1
    ec=$?; echo "sub $k exit $ec $(date +%T)"
    [ $ec -eq 0 ] && break
    sleep 45
  done
done
echo "SEMUA SUB SELESAI $(date +%T)"
ls -la $D/seg/*_s*.mp4
