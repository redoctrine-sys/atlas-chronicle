#!/bin/bash
# Semua gerbang segmen 3 v3 (2026-12-12) lewat jalur resmi anim_3menit + MC_PLAN.
D=../segmen-03
source $D/env-segmen-03-v3.sh
export MC_PROD=..
mkdir -p $D/gerbang-v3
cd ../../../skills/map-collage-events/scripts
R="--builder anim_3menit --per-shot --rentang SH001-SH024"
echo "=== cek_tertunda_rintangan --log $(date +%T)"
python3 cek_tertunda_rintangan.py --log $D/render/render-v3.log > $D/gerbang-v3/cek_tertunda_rintangan.txt 2>&1
echo "exit $? $(grep -m1 -E '^CEK_' $D/gerbang-v3/cek_tertunda_rintangan.txt | cut -c1-200)"
python3 cek_tertunda_rintangan.py $R >> $D/gerbang-v3/cek_tertunda_rintangan.txt 2>&1
echo "exit $? (jaring kedua) $(grep -m1 -E '^CEK_' $D/gerbang-v3/cek_tertunda_rintangan.txt | cut -c1-200)"
for g in cek_leader cek_terpotong cek_tag_terdekat cek_rel cek_label_ai; do
  neg=""; [ "$g" != cek_leader ] && neg="--uji-negatif"
  echo "=== $g $(date +%T)"
  python3 $g.py --builder anim_3menit --plan $MC_PLAN --per-shot --rentang SH001-SH024 $neg --hasil $D/gerbang-v3/$g.json > $D/gerbang-v3/$g.txt 2>&1
  echo "exit $? $(grep -m1 -E '^CEK_' $D/gerbang-v3/$g.txt | cut -c1-200)"
done
echo "=== cek_lokasi_dalam_frame $(date +%T)"
python3 cek_lokasi_dalam_frame.py $R --hasil $D/gerbang-v3/cek_lokasi_dalam_frame.json > $D/gerbang-v3/cek_lokasi_dalam_frame.txt 2>&1
echo "exit $? $(grep -m1 -E '^CEK_' $D/gerbang-v3/cek_lokasi_dalam_frame.txt | cut -c1-200)"
python3 cek_lokasi_dalam_frame.py $R --uji-negatif --hasil $D/gerbang-v3/cek_lokasi_dalam_frame-negatif.json > $D/gerbang-v3/cek_lokasi_dalam_frame-negatif.txt 2>&1
echo "exit $? (uji negatif) $(grep -m1 -E '^CEK_' $D/gerbang-v3/cek_lokasi_dalam_frame-negatif.txt | cut -c1-200)"
echo "=== cek_label_dinamis_tampil $(date +%T)"
python3 cek_label_dinamis_tampil.py $R --uji-negatif --hasil $D/gerbang-v3/cek_label_dinamis_tampil.json > $D/gerbang-v3/cek_label_dinamis_tampil.txt 2>&1
echo "exit $? $(grep -m1 -E '^CEK_' $D/gerbang-v3/cek_label_dinamis_tampil.txt | cut -c1-200)"
for g in cek_peta_tanpa_hitam cek_nama_vo_tampak cek_label_tumpang_jangkar; do
  echo "=== $g $(date +%T)"
  python3 $g.py $R --uji-negatif --hasil $D/gerbang-v3/$g.json > $D/gerbang-v3/$g.txt 2>&1
  echo "exit $? $(grep -m1 -E '^CEK_' $D/gerbang-v3/$g.txt | cut -c1-200)"
done
echo "=== cek_kliping_posisi $(date +%T)"
python3 cek_kliping_posisi.py $R --uji-negatif --simpan-posisi $D/gerbang-v3/snap-kliping.json --hasil $D/gerbang-v3/cek_kliping_posisi.json > $D/gerbang-v3/cek_kliping_posisi.txt 2>&1
echo "exit $? $(grep -m1 -E '^CEK_' $D/gerbang-v3/cek_kliping_posisi.txt | cut -c1-200)"
echo "=== cek_label_polity $(date +%T)"
python3 cek_label_polity.py --uji-negatif > $D/gerbang-v3/cek_label_polity.txt 2>&1
echo "exit $? $(grep -m1 -E '^CEK_LABEL_POLITY' $D/gerbang-v3/cek_label_polity.txt | cut -c1-200)"
echo "=== cek_subtitle --dari-plan $(date +%T)"
python3 cek_subtitle.py --dari-plan --plan $MC_PLAN --rentang SH001-SH024 --naskah ../naskah/naskah-1204-v3.4.3-padat.md --daftar-pecah --hasil $D/gerbang-v3/cek_subtitle_dari_plan.json > $D/gerbang-v3/cek_subtitle_dari_plan.txt 2>&1
echo "exit $? $(grep -m1 -i -E 'LOLOS|GAGAL' $D/gerbang-v3/cek_subtitle_dari_plan.txt | cut -c1-200)"
echo "=== cek_subtitle --srt $(date +%T)"
python3 cek_subtitle.py --srt $D/segmen-03-v3.srt --naskah ../naskah/naskah-1204-v3.4.3-padat.md --plan $MC_PLAN --rentang SH001-SH024 --daftar-pecah --hasil $D/gerbang-v3/cek_subtitle_srt.json > $D/gerbang-v3/cek_subtitle_srt.txt 2>&1
echo "exit $? $(grep -m1 -i -E 'LOLOS|GAGAL' $D/gerbang-v3/cek_subtitle_srt.txt | cut -c1-200)"
echo "=== cek_panel_renggang $(date +%T)"
python3 cek_panel_renggang.py --plan $MC_PLAN --video $D/segmen-03-v3.mp4 --hasil $D/gerbang-v3/cek_panel_renggang.json > $D/gerbang-v3/cek_panel_renggang.txt 2>&1
echo "exit $? $(grep -m1 -i -E 'LOLOS|GAGAL' $D/gerbang-v3/cek_panel_renggang.txt | cut -c1-200)"
echo "=== cek_sinkron_vo $(date +%T)"
python3 cek_sinkron_vo.py --plan $MC_PLAN --vo-dir $D/vo --vo-wav $D/render/segmen-03-v3_vo.wav --video $D/segmen-03-v3.mp4 --srt $D/segmen-03-v3.srt --outdir $D/gerbang-v3/sinkron-vo --uji-negatif SH021 > $D/gerbang-v3/cek_sinkron_vo.txt 2>&1
echo "exit $? $(grep -m1 -i -E 'LOLOS|GAGAL' $D/gerbang-v3/cek_sinkron_vo.txt | cut -c1-200)"
echo "=== cek_panel_min6 $(date +%T)"
python3 ../../../skills/story-and-shots/scripts/rencana_cek.py panel6 $MC_PLAN > $D/gerbang-v3/cek_panel_min6.txt 2>&1
echo "exit $? $(grep -m1 -i -E 'PANEL6' $D/gerbang-v3/cek_panel_min6.txt | cut -c1-200)"
echo "=== lint-plan $(date +%T)"
cd ..
python3 ../../../skills/story-and-shots/scripts/rencana_cek.py lint $MC_PLAN --builder ../../../skills/story-and-shots/scripts/bangun_rencana_segmen.py --ledger segmen-03/still/ledger-still-segmen-03.md > $D/gerbang-v3/lint-plan.txt 2>&1
echo "exit $? $(grep -m1 -i -E 'RENCANA' $D/gerbang-v3/lint-plan.txt | cut -c1-200)"
echo "=== SEMUA GERBANG S3 V3 SELESAI $(date +%T)"
