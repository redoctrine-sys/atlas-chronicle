#!/bin/bash
# Jalankan SEMUA gerbang segmen-01 lewat JALUR RESMI (anim_3menit + MC_PLAN).
# Pola: uji-30s-perbaikan-20261210/jalankan-gerbang.sh. Keluaran ke segmen-01/gerbang/.
D=../segmen-01
source $D/env-segmen-01.sh
export MC_PROD=..
mkdir -p $D/gerbang
cd ../../../skills/map-collage-events/scripts
for g in cek_leader cek_terpotong cek_tag_terdekat cek_rel cek_label_ai; do
  neg=""; [ "$g" != cek_leader ] && neg="--uji-negatif"
  echo "=== $g $(date +%T)"
  python3 $g.py --builder anim_3menit --plan $MC_PLAN --per-shot --rentang SH001-SH027 $neg --hasil $D/gerbang/$g.json > $D/gerbang/$g.txt 2>&1
  echo "exit $? $(grep -m1 -i -E "LOLOS|GAGAL" $D/gerbang/$g.txt | cut -c1-200)"
done
echo "=== cek_label_polity $(date +%T)"
python3 cek_label_polity.py --uji-negatif > $D/gerbang/cek_label_polity.txt 2>&1
echo "exit $? $(grep -m1 -i -E "LOLOS|GAGAL" $D/gerbang/cek_label_polity.txt | cut -c1-200)"
echo "=== cek_subtitle --dari-plan $(date +%T)"
python3 cek_subtitle.py --dari-plan --plan $MC_PLAN --rentang SH001-SH027 --naskah ../naskah/naskah-1204-v3.4.3-padat.md --daftar-pecah --hasil $D/gerbang/cek_subtitle_dari_plan.json > $D/gerbang/cek_subtitle_dari_plan.txt 2>&1
echo "exit $? $(grep -m1 -i -E "LOLOS|GAGAL" $D/gerbang/cek_subtitle_dari_plan.txt | cut -c1-200)"
echo "=== cek_subtitle --srt $(date +%T)"
python3 cek_subtitle.py --srt $D/segmen-01.srt --naskah ../naskah/naskah-1204-v3.4.3-padat.md --plan $MC_PLAN --rentang SH001-SH027 --daftar-pecah --hasil $D/gerbang/cek_subtitle_srt.json > $D/gerbang/cek_subtitle_srt.txt 2>&1
echo "exit $? $(grep -m1 -i -E "LOLOS|GAGAL" $D/gerbang/cek_subtitle_srt.txt | cut -c1-200)"
echo "=== SEMUA GERBANG SELESAI $(date +%T)"
