#!/bin/bash
seg=$1; D=../segmen-$seg
source $D/env-segmen-$seg.sh; export MC_PROD=.. MC_NAMA=segmen-$seg-v36
cd ../../../skills/map-collage-events/scripts
R="--builder anim_3menit --per-shot --rentang $MC_RENTANG"
echo "builder sha256 $(sha256sum ../external/map-collage/anim_3menit.py | cut -c1-16) plan sha256 $(sha256sum $MC_PLAN | cut -c1-16) rentang $MC_RENTANG" > $D/gerbang-plan-v36/ringkasan.log
for g in cek_leader cek_terpotong cek_tag_terdekat cek_rel cek_label_ai; do
  neg="--uji-negatif"; [ "$g" = cek_leader ] && neg=""
  python3 $g.py --builder anim_3menit --plan $MC_PLAN --per-shot --rentang $MC_RENTANG $neg --hasil $D/gerbang-plan-v36/$g.json > $D/gerbang-plan-v36/$g.txt 2>&1
  echo "$g exit=$? $(grep -m1 -E '^CEK_' $D/gerbang-plan-v36/$g.txt | cut -c1-160)" | tee -a $D/gerbang-plan-v36/ringkasan.log
done
python3 cek_lokasi_dalam_frame.py $R --hasil $D/gerbang-plan-v36/cek_lokasi_dalam_frame.json > $D/gerbang-plan-v36/cek_lokasi_dalam_frame.txt 2>&1
echo "cek_lokasi_dalam_frame exit=$? $(grep -m1 -E '^CEK_' $D/gerbang-plan-v36/cek_lokasi_dalam_frame.txt | cut -c1-160)" | tee -a $D/gerbang-plan-v36/ringkasan.log
python3 cek_lokasi_dalam_frame.py $R --uji-negatif --hasil $D/gerbang-plan-v36/cek_lokasi_negatif.json > $D/gerbang-plan-v36/cek_lokasi_negatif.txt 2>&1
echo "cek_lokasi_negatif exit=$? (GAGAL=sehat) $(grep -m1 -E '^CEK_' $D/gerbang-plan-v36/cek_lokasi_negatif.txt | cut -c1-120)" | tee -a $D/gerbang-plan-v36/ringkasan.log
for g in cek_label_dinamis_tampil cek_peta_tanpa_hitam cek_nama_vo_tampak cek_label_tumpang_jangkar; do
  python3 $g.py $R --uji-negatif --hasil $D/gerbang-plan-v36/$g.json > $D/gerbang-plan-v36/$g.txt 2>&1
  echo "$g exit=$? $(grep -m1 -E '^CEK_' $D/gerbang-plan-v36/$g.txt | cut -c1-160)" | tee -a $D/gerbang-plan-v36/ringkasan.log
done
python3 cek_kliping_posisi.py $R --uji-negatif --simpan-posisi $D/gerbang-plan-v36/snap-kliping.json --hasil $D/gerbang-plan-v36/cek_kliping_posisi.json > $D/gerbang-plan-v36/cek_kliping_posisi.txt 2>&1
echo "cek_kliping_posisi exit=$? $(grep -m1 -E '^CEK_' $D/gerbang-plan-v36/cek_kliping_posisi.txt | cut -c1-160)" | tee -a $D/gerbang-plan-v36/ringkasan.log
python3 cek_label_polity.py --uji-negatif > $D/gerbang-plan-v36/cek_label_polity.txt 2>&1
echo "cek_label_polity exit=$? $(grep -m1 -E '^CEK_LABEL_POLITY' $D/gerbang-plan-v36/cek_label_polity.txt | cut -c1-160)" | tee -a $D/gerbang-plan-v36/ringkasan.log
python3 cek_subtitle.py --dari-plan --plan $MC_PLAN --rentang $MC_RENTANG --naskah ../naskah/naskah-1204-v3.6-padat.md --daftar-pecah --hasil $D/gerbang-plan-v36/cek_subtitle.json > $D/gerbang-plan-v36/cek_subtitle.txt 2>&1
echo "cek_subtitle exit=$? $(grep -m1 -E '^CEK_SUBTITLE' $D/gerbang-plan-v36/cek_subtitle.txt | cut -c1-160)" | tee -a $D/gerbang-plan-v36/ringkasan.log
echo "builder sha256 akhir $(sha256sum ../external/map-collage/anim_3menit.py | cut -c1-16)" >> $D/gerbang-plan-v36/ringkasan.log
