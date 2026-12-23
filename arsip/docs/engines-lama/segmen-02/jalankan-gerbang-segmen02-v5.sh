#!/bin/bash
# Jalankan SEMUA gerbang segmen-02 v5 (Fase B, 2026-12-11) lewat JALUR RESMI (anim_3menit + MC_PLAN).
# Pola: segmen-01/jalankan-gerbang-segmen01-v6.sh + wiring gerbang baru Opus
# (map-collage-events/SKILL.md §7): gerbang baru (a) kliping posisi, (b) label
# dinamis tampil, (c) lokasi-dalam-frame + tertunda-rintangan — ditambahkan
# sesudah blok cek_render_log dan sesudah render. Keluaran ke segmen-02/gerbang-v5/.
# SRT v5 = salinan v4 (plan tidak berubah).
# CATATAN (b): SYARAT TUTUP (Skipper 2026-12-11 16:56) — perbaikan penyebab selesai
# (builder 65bf97be, aturan Opus v7: z-order + lintasan-inti N=40 + resolver v9: rintangan
# tag keluarga sesama-pin, konteks semua panel, belah per-panel + WARIS — S2 Zara ev_018
# (24,-70), ev_019 mewarisi (24,-70); + perbaikan CHÂLUS: occluder kotak terlihat +
# rects kotak terlihat + CLIP_OFF ev_023 (-210,90), CHÂLUS A(0,24)); hitung ulang: S2 96 -> 3
# (halo pudar: SH005 f769, SH014 f2487, SH023 f4292) — pertanyaan desain gerbang, diajukan
# ke review Opus v5; BUKAN cacat baru.
# CATATAN (a): --diizinkan SH020,SH021,ev_023 — kliping ev_023 SENGAJA digeser 100 px ke
# kiri (CLIP_OFF per-panel (-210,90), perbaikan Opus v4 T3) + tag CHÂLUS pindah; banding
# video v4->v5 di SH020-21 akan berbeda di sekitar kliping — dicatat, bukan pelanggaran.
D=../segmen-02
source $D/env-segmen-02-v5.sh
export MC_PROD=..
mkdir -p $D/gerbang-v5
cd ../../../skills/map-collage-events/scripts
R="--builder anim_3menit --per-shot --rentang SH001-SH026"
echo "=== cek_tertunda_rintangan --log $(date +%T)"
python3 cek_tertunda_rintangan.py --log $D/render/render-v5.log > $D/gerbang-v5/cek_tertunda_rintangan.txt 2>&1
echo "exit $? $(grep -m1 -E "^CEK_" $D/gerbang-v5/cek_tertunda_rintangan.txt | cut -c1-200)"
python3 cek_tertunda_rintangan.py $R >> $D/gerbang-v5/cek_tertunda_rintangan.txt 2>&1
echo "exit $? (jaring kedua, tanpa render) $(grep -m1 -E "^CEK_" $D/gerbang-v5/cek_tertunda_rintangan.txt | cut -c1-200)"
for g in cek_leader cek_terpotong cek_tag_terdekat cek_rel cek_label_ai; do
  neg=""; [ "$g" != cek_leader ] && neg="--uji-negatif"
  echo "=== $g $(date +%T)"
  python3 $g.py --builder anim_3menit --plan $MC_PLAN --per-shot --rentang SH001-SH026 $neg --hasil $D/gerbang-v5/$g.json > $D/gerbang-v5/$g.txt 2>&1
  echo "exit $? $(grep -m1 -E "^CEK_" $D/gerbang-v5/$g.txt | cut -c1-200)"
done
echo "=== cek_lokasi_dalam_frame $(date +%T)"
python3 cek_lokasi_dalam_frame.py $R --hasil $D/gerbang-v5/cek_lokasi_dalam_frame.json > $D/gerbang-v5/cek_lokasi_dalam_frame.txt 2>&1
echo "exit $? $(grep -m1 -E "^CEK_" $D/gerbang-v5/cek_lokasi_dalam_frame.txt | cut -c1-200)"
echo "=== cek_lokasi_dalam_frame --uji-negatif (baris terpisah; uji negatif bawaan membalik status) $(date +%T)"
python3 cek_lokasi_dalam_frame.py $R --uji-negatif --hasil $D/gerbang-v5/cek_lokasi_dalam_frame-negatif.json > $D/gerbang-v5/cek_lokasi_dalam_frame-negatif.txt 2>&1
echo "exit $? $(grep -m1 -E "^CEK_" $D/gerbang-v5/cek_lokasi_dalam_frame-negatif.txt | cut -c1-200)"
echo "=== cek_label_dinamis_tampil (b) --uji-negatif $(date +%T)"
python3 cek_label_dinamis_tampil.py $R --uji-negatif --hasil $D/gerbang-v5/cek_label_dinamis_tampil.json > $D/gerbang-v5/cek_label_dinamis_tampil.txt 2>&1
echo "exit $? $(grep -m1 -E "^CEK_" $D/gerbang-v5/cek_label_dinamis_tampil.txt | cut -c1-200)"
echo "=== cek_kliping_posisi (a) --uji-negatif --video-lama v4 --video-baru v5 $(date +%T)"
python3 cek_kliping_posisi.py $R --uji-negatif --diizinkan SH020,SH021,ev_023 --simpan-posisi $D/gerbang-v5/snap-kliping.json --video-lama $D/segmen-02-v4.mp4 --video-baru $D/segmen-02-v5.mp4 --hasil $D/gerbang-v5/cek_kliping_posisi.json > $D/gerbang-v5/cek_kliping_posisi.txt 2>&1
echo "exit $? $(grep -m1 -E "^CEK_" $D/gerbang-v5/cek_kliping_posisi.txt | cut -c1-200)"
echo "=== cek_label_polity $(date +%T)"
python3 cek_label_polity.py --uji-negatif > $D/gerbang-v5/cek_label_polity.txt 2>&1
echo "exit $? $(grep -m1 -i -E "LOLOS|GAGAL" $D/gerbang-v5/cek_label_polity.txt | cut -c1-200)"
echo "=== cek_subtitle --dari-plan $(date +%T)"
python3 cek_subtitle.py --dari-plan --plan $MC_PLAN --rentang SH001-SH026 --naskah ../naskah/naskah-1204-v3.4.3-padat.md --daftar-pecah --hasil $D/gerbang-v5/cek_subtitle_dari_plan.json > $D/gerbang-v5/cek_subtitle_dari_plan.txt 2>&1
echo "exit $? $(grep -m1 -i -E "LOLOS|GAGAL" $D/gerbang-v5/cek_subtitle_dari_plan.txt | cut -c1-200)"
echo "=== cek_subtitle --srt $(date +%T)"
python3 cek_subtitle.py --srt $D/segmen-02-v5.srt --naskah ../naskah/naskah-1204-v3.4.3-padat.md --plan $MC_PLAN --rentang SH001-SH026 --daftar-pecah --hasil $D/gerbang-v5/cek_subtitle_srt.json > $D/gerbang-v5/cek_subtitle_srt.txt 2>&1
echo "exit $? $(grep -m1 -i -E "LOLOS|GAGAL" $D/gerbang-v5/cek_subtitle_srt.txt | cut -c1-200)"
echo "=== cek_panel_min6 $(date +%T)"
cd ../../../skills/story-and-shots/scripts
python3 rencana_cek.py panel6 $MC_PLAN > $D/gerbang-v5/cek_panel_min6.txt 2>&1
echo "exit $? $(grep -m1 -i -E "PANEL6" $D/gerbang-v5/cek_panel_min6.txt | cut -c1-200)"
echo "=== lint-plan $(date +%T)"
cd ..
python3 ../../../skills/story-and-shots/scripts/rencana_cek.py lint $MC_PLAN --builder scripts/build_shot_plan_segmen02.py --ledger segmen-02/still/ledger-still-segmen-02.md > $D/gerbang-v5/lint-plan.txt 2>&1
echo "exit $? $(grep -m1 -i -E "RENCANA" $D/gerbang-v5/lint-plan.txt | cut -c1-200)"
echo "=== SEMUA GERBANG V4 SELESAI $(date +%T)"
