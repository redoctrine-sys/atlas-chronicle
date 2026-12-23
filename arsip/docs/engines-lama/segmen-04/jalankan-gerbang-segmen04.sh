#!/bin/bash
# Semua gerbang segmen 4 (2026-12-12) lewat jalur resmi anim_3menit + MC_PLAN.
# Pemakaian: jalankan-gerbang-segmen04.sh <versi>   mis. v1
# Perbaikan utang S3: ringkasan cek_sinkron_vo mengambil baris VONIS AKHIR
# (bukan baris LOLOS pertama per shot); ringkasan cek_subtitle mengambil
# baris vonis CEK_SUBTITLE, lint mengambil baris RENCANA.
V=${1:?versi wajib, mis. v1}
D=../segmen-04
source $D/env-segmen-04.sh
export MC_PROD=..
export MC_NAMA=segmen-04-$V
mkdir -p $D/gerbang-$V
cd ../../../skills/map-collage-events/scripts
R="--builder anim_3menit --per-shot --rentang SH001-SH027"
echo "=== cek_tertunda_rintangan --log $(date +%T)"
python3 cek_tertunda_rintangan.py --log $D/render/render-$V.log > $D/gerbang-$V/cek_tertunda_rintangan.txt 2>&1
echo "exit $? $(grep -m1 -E '^CEK_' $D/gerbang-$V/cek_tertunda_rintangan.txt | cut -c1-200)"
python3 cek_tertunda_rintangan.py $R >> $D/gerbang-$V/cek_tertunda_rintangan.txt 2>&1
echo "exit $? (jaring kedua) $(grep -m1 -E '^CEK_' $D/gerbang-$V/cek_tertunda_rintangan.txt | cut -c1-200)"
for g in cek_leader cek_terpotong cek_tag_terdekat cek_rel cek_label_ai; do
  neg=""; [ "$g" != cek_leader ] && neg="--uji-negatif"
  echo "=== $g $(date +%T)"
  python3 $g.py --builder anim_3menit --plan $MC_PLAN --per-shot --rentang SH001-SH027 $neg --hasil $D/gerbang-$V/$g.json > $D/gerbang-$V/$g.txt 2>&1
  echo "exit $? $(grep -m1 -E '^CEK_' $D/gerbang-$V/$g.txt | cut -c1-200)"
done
echo "=== cek_lokasi_dalam_frame $(date +%T)"
python3 cek_lokasi_dalam_frame.py $R --hasil $D/gerbang-$V/cek_lokasi_dalam_frame.json > $D/gerbang-$V/cek_lokasi_dalam_frame.txt 2>&1
echo "exit $? $(grep -m1 -E '^CEK_' $D/gerbang-$V/cek_lokasi_dalam_frame.txt | cut -c1-200)"
python3 cek_lokasi_dalam_frame.py $R --uji-negatif --hasil $D/gerbang-$V/cek_lokasi_dalam_frame-negatif.json > $D/gerbang-$V/cek_lokasi_dalam_frame-negatif.txt 2>&1
echo "exit $? (uji negatif) $(grep -m1 -E '^CEK_' $D/gerbang-$V/cek_lokasi_dalam_frame-negatif.txt | cut -c1-200)"
echo "=== cek_label_dinamis_tampil $(date +%T)"
python3 cek_label_dinamis_tampil.py $R --uji-negatif --hasil $D/gerbang-$V/cek_label_dinamis_tampil.json > $D/gerbang-$V/cek_label_dinamis_tampil.txt 2>&1
echo "exit $? $(grep -m1 -E '^CEK_' $D/gerbang-$V/cek_label_dinamis_tampil.txt | cut -c1-200)"
for g in cek_peta_tanpa_hitam cek_nama_vo_tampak cek_label_tumpang_jangkar; do
  echo "=== $g $(date +%T)"
  python3 $g.py $R --uji-negatif --hasil $D/gerbang-$V/$g.json > $D/gerbang-$V/$g.txt 2>&1
  echo "exit $? $(grep -m1 -E '^CEK_' $D/gerbang-$V/$g.txt | cut -c1-200)"
done
echo "=== cek_kliping_posisi $(date +%T)"
python3 cek_kliping_posisi.py $R --uji-negatif --simpan-posisi $D/gerbang-$V/snap-kliping.json --hasil $D/gerbang-$V/cek_kliping_posisi.json > $D/gerbang-$V/cek_kliping_posisi.txt 2>&1
echo "exit $? $(grep -m1 -E '^CEK_' $D/gerbang-$V/cek_kliping_posisi.txt | cut -c1-200)"
echo "=== cek_label_polity $(date +%T)"
python3 cek_label_polity.py --uji-negatif > $D/gerbang-$V/cek_label_polity.txt 2>&1
echo "exit $? $(grep -m1 -E '^CEK_LABEL_POLITY' $D/gerbang-$V/cek_label_polity.txt | cut -c1-200)"
echo "=== cek_subtitle --dari-plan $(date +%T)"
python3 cek_subtitle.py --dari-plan --plan $MC_PLAN --rentang SH001-SH027 --naskah ../naskah/naskah-1204-v3.4.3-padat.md --daftar-pecah --hasil $D/gerbang-$V/cek_subtitle_dari_plan.json > $D/gerbang-$V/cek_subtitle_dari_plan.txt 2>&1
echo "exit $? $(grep -m1 -E '^CEK_SUBTITLE|^VONIS' $D/gerbang-$V/cek_subtitle_dari_plan.txt | cut -c1-200)"
echo "=== cek_subtitle --srt $(date +%T)"
python3 cek_subtitle.py --srt $D/segmen-04-$V.srt --naskah ../naskah/naskah-1204-v3.4.3-padat.md --plan $MC_PLAN --rentang SH001-SH027 --daftar-pecah --hasil $D/gerbang-$V/cek_subtitle_srt.json > $D/gerbang-$V/cek_subtitle_srt.txt 2>&1
echo "exit $? $(grep -m1 -E '^CEK_SUBTITLE|^VONIS' $D/gerbang-$V/cek_subtitle_srt.txt | cut -c1-200)"
echo "=== cek_panel_renggang $(date +%T)"
python3 cek_panel_renggang.py --plan $MC_PLAN --video $D/segmen-04-$V.mp4 --hasil $D/gerbang-$V/cek_panel_renggang.json > $D/gerbang-$V/cek_panel_renggang.txt 2>&1
echo "exit $? $(grep -m1 -E '^CEK_' $D/gerbang-$V/cek_panel_renggang.txt | cut -c1-200)"
echo "=== cek_sinkron_vo $(date +%T)"
python3 cek_sinkron_vo.py --plan $MC_PLAN --vo-dir $D/vo --vo-wav $D/render/segmen-04-$V_vo.wav --video $D/segmen-04-$V.mp4 --srt $D/segmen-04-$V.srt --outdir $D/gerbang-$V/sinkron-vo --uji-negatif SH021 > $D/gerbang-$V/cek_sinkron_vo.txt 2>&1
echo "exit $? $(grep -m1 -E '^VONIS AKHIR' $D/gerbang-$V/cek_sinkron_vo.txt | cut -c1-200)"
echo "=== cek_panel_min6 $(date +%T)"
python3 ../../../skills/story-and-shots/scripts/rencana_cek.py panel6 $MC_PLAN > $D/gerbang-$V/cek_panel_min6.txt 2>&1
echo "exit $? $(grep -m1 -E '^PANEL6' $D/gerbang-$V/cek_panel_min6.txt | cut -c1-200)"
echo "=== lint-plan $(date +%T)"
cd ..
python3 ../../../skills/story-and-shots/scripts/rencana_cek.py lint $MC_PLAN --builder ../../../skills/story-and-shots/scripts/bangun_rencana_segmen.py --ledger segmen-04/still/ledger-still-segmen-04.md > $D/gerbang-$V/lint-plan.txt 2>&1
echo "exit $? $(grep -m1 -E '^RENCANA' $D/gerbang-$V/lint-plan.txt | cut -c1-200)"
echo "=== SEMUA GERBANG S4 $V SELESAI $(date +%T)"
