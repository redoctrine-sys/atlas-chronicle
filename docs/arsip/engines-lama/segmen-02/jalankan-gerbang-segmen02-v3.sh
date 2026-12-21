#!/bin/bash
# Jalankan SEMUA gerbang segmen-02 v2 lewat JALUR RESMI (anim_3menit + MC_PLAN).
# Pola: segmen-02/jalankan-gerbang-segmen02.sh. Keluaran ke segmen-02/gerbang-v3/.
# Prasyarat: segmen-02-v3.srt sudah dibangun (salinan v1; plan tak berubah, 36 cue).
D=../segmen-02
source $D/env-segmen-02-v3.sh
export MC_PROD=..
mkdir -p $D/gerbang-v3
echo "=== cek_render_log (TERTUNDA-RINTANGAN = GAGAL, skill §7) $(date +%T)"
if [ ! -f $D/render-v3.log ]; then
  echo "GAGAL cek_render_log: render-v3.log tidak ada" | tee $D/gerbang-v3/cek_render_log.txt
else
  n=$(grep -c "TERTUNDA-RINTANGAN" $D/render-v3.log || true)
  echo "TERTUNDA-RINTANGAN di render-v3.log: $n" | tee $D/gerbang-v3/cek_render_log.txt
  if [ "$n" != "0" ]; then echo "GAGAL cek_render_log: $n baris TERTUNDA-RINTANGAN" | tee -a $D/gerbang-v3/cek_render_log.txt; else echo "LOLOS cek_render_log: 0 baris TERTUNDA-RINTANGAN" | tee -a $D/gerbang-v3/cek_render_log.txt; fi
fi
cd ../../../skills/map-collage-events/scripts
for g in cek_leader cek_terpotong cek_tag_terdekat cek_rel cek_label_ai; do
  neg=""; [ "$g" != cek_leader ] && neg="--uji-negatif"
  echo "=== $g $(date +%T)"
  python3 $g.py --builder anim_3menit --plan $MC_PLAN --per-shot --rentang SH001-SH026 $neg --hasil $D/gerbang-v3/$g.json > $D/gerbang-v3/$g.txt 2>&1
  echo "exit $? $(grep -m1 -i -E "LOLOS|GAGAL" $D/gerbang-v3/$g.txt | cut -c1-200)"
done
echo "=== cek_label_polity $(date +%T)"
python3 cek_label_polity.py --uji-negatif > $D/gerbang-v3/cek_label_polity.txt 2>&1
echo "exit $? $(grep -m1 -i -E "LOLOS|GAGAL" $D/gerbang-v3/cek_label_polity.txt | cut -c1-200)"
echo "=== cek_subtitle --dari-plan $(date +%T)"
python3 cek_subtitle.py --dari-plan --plan $MC_PLAN --rentang SH001-SH026 --naskah ../naskah/naskah-1204-v3.4.3-padat.md --daftar-pecah --hasil $D/gerbang-v3/cek_subtitle_dari_plan.json > $D/gerbang-v3/cek_subtitle_dari_plan.txt 2>&1
echo "exit $? $(grep -m1 -i -E "LOLOS|GAGAL" $D/gerbang-v3/cek_subtitle_dari_plan.txt | cut -c1-200)"
echo "=== cek_subtitle --srt $(date +%T)"
python3 cek_subtitle.py --srt $D/segmen-02-v3.srt --naskah ../naskah/naskah-1204-v3.4.3-padat.md --plan $MC_PLAN --rentang SH001-SH026 --daftar-pecah --hasil $D/gerbang-v3/cek_subtitle_srt.json > $D/gerbang-v3/cek_subtitle_srt.txt 2>&1
echo "exit $? $(grep -m1 -i -E "LOLOS|GAGAL" $D/gerbang-v3/cek_subtitle_srt.txt | cut -c1-200)"
echo "=== cek_panel_min6 $(date +%T)"
cd ../../../skills/story-and-shots/scripts
python3 rencana_cek.py panel6 $MC_PLAN > $D/gerbang-v3/cek_panel_min6.txt 2>&1
echo "exit $? $(grep -m1 -i -E "PANEL6" $D/gerbang-v3/cek_panel_min6.txt | cut -c1-200)"
echo "=== lint-plan $(date +%T)"
cd ..
python3 ../../../skills/story-and-shots/scripts/rencana_cek.py lint $MC_PLAN --builder scripts/build_shot_plan_segmen02.py --ledger segmen-02/still/ledger-still-segmen-02.md > $D/gerbang-v3/lint-plan.txt 2>&1
echo "exit $? $(grep -m1 -i -E "RENCANA" $D/gerbang-v3/lint-plan.txt | cut -c1-200)"
echo "=== SEMUA GERBANG SEGMEN-02 V2 SELESAI $(date +%T)"
