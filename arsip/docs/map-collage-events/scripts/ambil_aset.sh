#!/usr/bin/env bash
# Unduh font + lukisan ke $MC_WORK (idempotent: file yang sudah ada dilewati).
set -euo pipefail
MC_WORK="${MC_WORK:-$PWD}"
MC_BASE="${MC_BASE:-$MC_WORK/img/base4k.png}"
MC_PAINT="${MC_PAINT:-$MC_WORK/img/delacroix.jpg}"
UA="map-collage-skill/0.1"
RAW=https://raw.githubusercontent.com/google/fonts/main

mkdir -p "$MC_WORK/fonts" "$(dirname "$MC_PAINT")"

get() { # url dest
  if [ -s "$2" ]; then echo "ada: $2"; return; fi
  curl -fsSL -A "$UA" -o "$2.part" "$1" && mv "$2.part" "$2" && echo "ok:  $2"
}

get "$RAW/ofl/alegreya/Alegreya%5Bwght%5D.ttf"          "$MC_WORK/fonts/alegreya.ttf"
get "$RAW/ofl/alegreya/Alegreya-Italic%5Bwght%5D.ttf"   "$MC_WORK/fonts/alegreya_i.ttf"
for w in Regular Medium Bold; do
  get "$RAW/ofl/alegreyasans/AlegreyaSans-$w.ttf"       "$MC_WORK/fonts/sans_$w.ttf"
done
get "$RAW/apache/specialelite/SpecialElite-Regular.ttf"       "$MC_WORK/fonts/elite.ttf"
get "$RAW/apache/permanentmarker/PermanentMarker-Regular.ttf" "$MC_WORK/fonts/marker.ttf"

if [ -s "$MC_PAINT" ]; then
  echo "ada: $MC_PAINT"
else
  api='https://commons.wikimedia.org/w/api.php'
  title='File:Eugène Delacroix - The Entry of the Crusaders into Constantinople - WGA6202.jpg'
  url=$(curl -fsSL -A "$UA" -G "$api" \
      --data-urlencode action=query --data-urlencode "titles=$title" \
      --data-urlencode prop=imageinfo --data-urlencode iiprop=url \
      --data-urlencode iiurlwidth=1600 --data-urlencode format=json \
    | python3 -c 'import sys,json; p=json.load(sys.stdin)["query"]["pages"]; print(next(iter(p.values()))["imageinfo"][0]["thumburl"])')
  get "$url" "$MC_PAINT"
fi

if [ ! -s "$MC_BASE" ]; then
  echo "PENGINGAT: base map belum ada di $MC_BASE (3840x2160). Sediakan sendiri, lalu jalankan deteksi_label.py." >&2
fi
