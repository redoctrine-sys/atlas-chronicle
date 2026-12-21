#!/bin/bash
# Jalankan SEMUA gerbang segmen-01 v6 (Fase B, 2026-12-11) lewat JALUR RESMI (anim_3menit + MC_PLAN).
# Pola: segmen-01/jalankan-gerbang-segmen01-v5.sh + wiring gerbang baru Opus
# (map-collage-events/SKILL.md §7): gerbang baru (a) kliping posisi, (b) label
# dinamis tampil, (c) lokasi-dalam-frame + tertunda-rintangan — ditambahkan
# sesudah blok cek_render_log dan sesudah render. Keluaran ke segmen-01/gerbang-v6/.
# SRT v6 = salinan v5 (plan tidak berubah).
# CATATAN (b): gerbang label dinamis dijalankan + angkanya dilaporkan, tapi BUKAN
# syarat tutup segmen (menunggu keputusan Skipper soal lingkupnya).
D=../segmen-01
source $D/env-segmen-01-v6.sh
export MC_PROD=..
mkdir -p $D/gerbang-v6
cd ../../../skills/map-collage-events/scripts
R="--builder anim_3menit --per-shot --rentang SH001-SH027"
echo "=== cek_tertunda_rintangan --log $(date +%T)"
python3 cek_tertunda_rintangan.py --log $D/render/render-v6.log > $D/gerbang-v6/cek_tertunda_rintangan.txt 2>&1
echo "exit $? $(grep -m1 -E "^CEK_" $D/gerbang-v6/cek_tertunda_rintangan.txt | cut -c1-200)"
python3 cek_tertunda_rintangan.py $R >> $D/gerbang-v6/cek_tertunda_rintangan.txt 2>&1
echo "exit $? (jaring kedua, tanpa render) $(grep -m1 -E "^CEK_" $D/gerbang-v6/cek_tertunda_rintangan.txt | cut -c1-200)"
for g in cek_leader cek_terpotong cek_tag_terdekat cek_rel cek_label_ai; do
  neg=""; [ "$g" != cek_leader ] && neg="--uji-negatif"
  echo "=== $g $(date +%T)"
  python3 $g.py --builder anim_3menit --plan $MC_PLAN --per-shot --rentang SH001-SH027 $neg --hasil $D/gerbang-v6/$g.json > $D/gerbang-v6/$g.txt 2>&1
  echo "exit $? $(grep -m1 -E "^CEK_" $D/gerbang-v6/$g.txt | cut -c1-200)"
done
echo "=== cek_lokasi_dalam_frame $(date +%T)"
python3 cek_lokasi_dalam_frame.py $R --hasil $D/gerbang-v6/cek_lokasi_dalam_frame.json > $D/gerbang-v6/cek_lokasi_dalam_frame.txt 2>&1
echo "exit $? $(grep -m1 -E "^CEK_" $D/gerbang-v6/cek_lokasi_dalam_frame.txt | cut -c1-200)"
echo "=== cek_lokasi_dalam_frame --uji-negatif (baris terpisah; uji negatif bawaan membalik status) $(date +%T)"
python3 cek_lokasi_dalam_frame.py $R --uji-negatif --hasil $D/gerbang-v6/cek_lokasi_dalam_frame-negatif.json > $D/gerbang-v6/cek_lokasi_dalam_frame-negatif.txt 2>&1
echo "exit $? $(grep -m1 -E "^CEK_" $D/gerbang-v6/cek_lokasi_dalam_frame-negatif.txt | cut -c1-200)"
echo "=== cek_label_dinamis_tampil (b) --uji-negatif $(date +%T)"
python3 cek_label_dinamis_tampil.py $R --uji-negatif --hasil $D/gerbang-v6/cek_label_dinamis_tampil.json > $D/gerbang-v6/cek_label_dinamis_tampil.txt 2>&1
echo "exit $? $(grep -m1 -E "^CEK_" $D/gerbang-v6/cek_label_dinamis_tampil.txt | cut -c1-200)"
echo "=== cek_kliping_posisi (a) --uji-negatif --video-lama v4 --video-baru v6 $(date +%T)"
python3 cek_kliping_posisi.py $R --uji-negatif --simpan-posisi $D/gerbang-v6/snap-kliping.json --video-lama $D/segmen-01-v4.mp4 --video-baru $D/segmen-01-v6.mp4 --hasil $D/gerbang-v6/cek_kliping_posisi.json > $D/gerbang-v6/cek_kliping_posisi.txt 2>&1
echo "exit $? $(grep -m1 -E "^CEK_" $D/gerbang-v6/cek_kliping_posisi.txt | cut -c1-200)"
echo "=== cek_label_polity $(date +%T)"
python3 cek_label_polity.py --uji-negatif > $D/gerbang-v6/cek_label_polity.txt 2>&1
echo "exit $? $(grep -m1 -i -E "LOLOS|GAGAL" $D/gerbang-v6/cek_label_polity.txt | cut -c1-200)"
echo "=== cek_subtitle --dari-plan $(date +%T)"
python3 cek_subtitle.py --dari-plan --plan $MC_PLAN --rentang SH001-SH027 --naskah ../naskah/naskah-1204-v3.4.3-padat.md --daftar-pecah --hasil $D/gerbang-v6/cek_subtitle_dari_plan.json > $D/gerbang-v6/cek_subtitle_dari_plan.txt 2>&1
echo "exit $? $(grep -m1 -i -E "LOLOS|GAGAL" $D/gerbang-v6/cek_subtitle_dari_plan.txt | cut -c1-200)"
echo "=== cek_subtitle --srt $(date +%T)"
python3 cek_subtitle.py --srt $D/segmen-01-v6.srt --naskah ../naskah/naskah-1204-v3.4.3-padat.md --plan $MC_PLAN --rentang SH001-SH027 --daftar-pecah --hasil $D/gerbang-v6/cek_subtitle_srt.json > $D/gerbang-v6/cek_subtitle_srt.txt 2>&1
echo "exit $? $(grep -m1 -i -E "LOLOS|GAGAL" $D/gerbang-v6/cek_subtitle_srt.txt | cut -c1-200)"
echo "=== cek_panel_min6 $(date +%T)"
cd ../../../skills/story-and-shots/scripts
python3 rencana_cek.py panel6 $MC_PLAN > $D/gerbang-v6/cek_panel_min6.txt 2>&1
echo "exit $? $(grep -m1 -i -E "PANEL6" $D/gerbang-v6/cek_panel_min6.txt | cut -c1-200)"
echo "=== lint-plan $(date +%T)"
cd ..
python3 ../../../skills/story-and-shots/scripts/rencana_cek.py lint $MC_PLAN --builder scripts/build_shot_plan_segmen01.py --ledger segmen-01/still/ledger-still-segmen-01.md > $D/gerbang-v6/lint-plan.txt 2>&1
echo "exit $? $(grep -m1 -i -E "RENCANA" $D/gerbang-v6/lint-plan.txt | cut -c1-200)"
echo "=== SEMUA GERBANG V6 SELESAI $(date +%T)"
