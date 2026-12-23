#!/bin/bash
# Gerbang ulang perbaikan vonis Opus B pilot 1204 (2026-12-13) — TANPA render.
# Builder beku sha256 b13d54ff (tag panel salah jangkar) + gerbang beku (sha-beku-baru.txt),
# suite integrasi + cek_jangkar_tag. Urutan Opus: S4 S9 S2 S8 lalu S5 S7 S3 S6.
# Pola suite: jalankan-gerbang-plan-v36.sh S2/S3 (geometri + label-polity +
# subtitle dari-plan/srt + panel6 + lint). Hasil per segmen di
# segmen-0X/gerbang-perbaikan-opus-20261213/ (tidak menimpa bukti lama).
# Pakai: bash jalankan-gerbang-integrasi.sh 02 [03 ...]
S=../../../skills/map-collage-events/scripts
for seg in "$@"; do
  D=../segmen-$seg
  OUT=$D/gerbang-perbaikan-opus-20261213
  mkdir -p "$OUT"
  (
    cd "$D" || exit 1
    case $seg in
      02) source env-segmen-02-v6.sh ;;
      03) source env-segmen-03-v4.sh ;;
      *)  source env-segmen-$seg.sh ;;
    esac
    export MC_PROD=..
    LOG=$OUT/ringkasan.log
    if [ -f "$LOG" ] && grep -q "^builder sha256 $(sha256sum ../external/map-collage/anim_3menit.py | cut -d' ' -f1)$" "$LOG"; then
      echo "### PERBAIKAN SEGMEN $seg LANJUT (resume, gerbang selesai dilewati) $(date '+%F %T %Z')" >> "$LOG"
    else
      {
        echo "### PERBAIKAN SEGMEN $seg mulai $(date '+%F %T %Z')"
        echo "builder sha256 $(sha256sum ../external/map-collage/anim_3menit.py | cut -d' ' -f1)"
        echo "plan $MC_PLAN sha256 $(sha256sum "$MC_PLAN" | cut -d' ' -f1) rentang $MC_RENTANG t_end $MC_T_END"
      } > "$LOG"
    fi
    sudah() { grep -q "^$1 exit=" "$LOG"; }
    cd "$S" || exit 1
    R="--builder anim_3menit --per-shot --rentang $MC_RENTANG"
    catat() { # nama exit berkas-txt [catatan]
      echo "$1 exit=$2 $(grep -E '^CEK_[A-Z_]+:' "$3" | tail -1 | cut -c1-200) $4" | tee -a "$LOG"
    }
    for g in cek_jangkar_tag cek_leader cek_terpotong cek_tag_terdekat cek_rel cek_label_ai; do
      sudah $g && continue
      neg="--uji-negatif"; [ "$g" = cek_leader ] && neg=""
      python3 $g.py --builder anim_3menit --plan "$MC_PLAN" --per-shot --rentang "$MC_RENTANG" $neg --hasil "$OUT/$g.json" > "$OUT/$g.txt" 2>&1
      catat $g $? "$OUT/$g.txt"
    done
    if ! sudah cek_lokasi_dalam_frame; then
      python3 cek_lokasi_dalam_frame.py $R --hasil "$OUT/cek_lokasi_dalam_frame.json" > "$OUT/cek_lokasi_dalam_frame.txt" 2>&1
      catat cek_lokasi_dalam_frame $? "$OUT/cek_lokasi_dalam_frame.txt"
    fi
    if ! sudah cek_lokasi_dalam_frame-negatif; then
      python3 cek_lokasi_dalam_frame.py $R --uji-negatif --hasil "$OUT/cek_lokasi_dalam_frame-negatif.json" > "$OUT/cek_lokasi_dalam_frame-negatif.txt" 2>&1
      catat cek_lokasi_dalam_frame-negatif $? "$OUT/cek_lokasi_dalam_frame-negatif.txt" "(GAGAL=alat sehat)"
    fi
    for g in cek_label_dinamis_tampil cek_peta_tanpa_hitam cek_nama_vo_tampak cek_label_tumpang_jangkar cek_kliping_posisi; do
      sudah $g && continue
      python3 $g.py $R --uji-negatif --hasil "$OUT/$g.json" > "$OUT/$g.txt" 2>&1
      catat $g $? "$OUT/$g.txt"
    done
    if ! sudah cek_label_polity; then
    python3 cek_label_polity.py --uji-negatif > "$OUT/cek_label_polity.txt" 2>&1
    ec=$?; echo "cek_label_polity exit=$ec $(grep -E '^CEK_LABEL_POLITY' "$OUT/cek_label_polity.txt" | tail -1 | cut -c1-200)" | tee -a "$LOG"
    fi
    if ! sudah cek_subtitle_dari_plan; then
    python3 cek_subtitle.py --dari-plan --plan "$MC_PLAN" --rentang "$MC_RENTANG" --naskah ../naskah/naskah-1204-v3.6-padat.md --daftar-pecah --hasil "$OUT/cek_subtitle_dari_plan.json" > "$OUT/cek_subtitle_dari_plan.txt" 2>&1
    catat cek_subtitle_dari_plan $? "$OUT/cek_subtitle_dari_plan.txt"
    fi
    srt=""
    case $seg in
      02) srt=$D/segmen-02-v6.srt ;;
      03) srt=$D/segmen-03-v4.srt ;;
    esac
    if [ -n "$srt" ] && ! sudah cek_subtitle_srt; then
      python3 cek_subtitle.py --srt "$srt" --naskah ../naskah/naskah-1204-v3.6-padat.md --plan "$MC_PLAN" --rentang "$MC_RENTANG" --daftar-pecah --hasil "$OUT/cek_subtitle_srt.json" > "$OUT/cek_subtitle_srt.txt" 2>&1
      catat cek_subtitle_srt $? "$OUT/cek_subtitle_srt.txt"
    fi
    if ! sudah cek_panel_min6; then
    python3 ../../../skills/story-and-shots/scripts/rencana_cek.py panel6 "$MC_PLAN" > "$OUT/cek_panel_min6.txt" 2>&1
    ec=$?; echo "cek_panel_min6 exit=$ec $(grep -i -m1 -E 'PANEL6' "$OUT/cek_panel_min6.txt" | cut -c1-200)" | tee -a "$LOG"
    fi
    if ! sudah lint-plan; then
    ( cd .. && python3 ../../../skills/story-and-shots/scripts/rencana_cek.py lint "$MC_PLAN" --builder ../../../skills/story-and-shots/scripts/bangun_rencana_segmen.py --ledger segmen-$seg/still/ledger-still-segmen-$seg.md ) > "$OUT/lint-plan.txt" 2>&1
    ec=$?; echo "lint-plan exit=$ec $(grep -i -m1 -E 'RENCANA' "$OUT/lint-plan.txt" | cut -c1-200)" | tee -a "$LOG"
    fi
    {
      echo "builder sha256 akhir $(sha256sum ../external/map-collage/anim_3menit.py | cut -d' ' -f1)"
      echo "### PERBAIKAN SEGMEN $seg selesai $(date '+%F %T %Z')"
    } | tee -a "$LOG"
  ) > "$OUT/runner.log" 2>&1 &
done
wait
echo "SEMUA SEGMEN BATCH SELESAI $(date '+%T')"
