#!/usr/bin/env python3
"""cek_sinkron_vo.py — Gerbang sinkron VO (map-timeline SKILL.md :234).

Untuk tiap shot di plan segmen, ukur penempatan WAV VO sumber di dalam trek
hasil render, dengan DUA metode independen:

  1. Korelasi silang (utama): WAV sumber dikorelasikan terhadap jendela trek
     +-2 dtk di sekitar `t_mulai_s + jeda_pra_vo_dtk`. Presisi sampel; juga
     menangkap WAV yang tertukar antar shot.
  2. silencedetect ffmpeg (-45 dB, d=0.05 — SAMA dengan onset-terukur.json):
     onset bicara terukur di trek vs onset yang diharapkan dari plan.

Kedua trek dibandingkan: `_vo.wav` (uji penempatan builder, sebelum mux) dan
audio mp4 (uji mux + priming AAC + berkas yang ditonton). Bila hanya mp4 yang
gagal -> penyebab mux; bila keduanya gagal -> plan/builder.

Ambang lolos (jawaban Opus S-3 Tahap 0 §2):
  lag di _vo.wav            <= 1 ms,  korelasi >= 0,99
  lag di mp4                <= 33 ms, korelasi >= 0,90 (PERINGATAN bila > 5 ms)
  onset silencedetect vs plan <= 33 ms  (onset plan = onset sumber ukur-ulang
    ffmpeg + 0,5 dtk hening ditempel, agar sebanding dengan ukur trek)
  awal cue PERTAMA tiap shot vs cue plan <= 33 ms (kesetiaan SRT terhadap plan;
    subtitle.cues plan memakai waktu ABSOLUT)
  akhir SRT                 <= durasi audio
Diagnostik (peringatan, bukan GAGAL): selisih cue1 vs onset terukur di trek.
Dua rujukan onset bisa berbeda bila serangan awal WAV <50 ms di bawah -45 dB
(V012): itu selisih definisi detektor (aturan d=0,05), bukan geseran —
korelasi lag-lah bukti penempatan yang menentukan.

Catatan yang ditegakkan skrip ini:
  - Onset sumber diukur ULANG dengan 0,5 dtk hening ditempel di depan, supaya
    berkas yang bermula langsung dengan bicara (V012: onset_s tercatat 0,0
    karena hening <50 ms tak terdeteksi) tidak memicu GAGAL palsu.
  - Cue kedua dan seterusnya per shot HANYA estimasi proporsional karakter
    -> dilaporkan TIDAK TERUKUR, bukan LOLOS.
  - Uji negatif: --uji-negatif menggeser satu WAV 1,2 dtk di memori; hasilnya
    HARUS GAGAL (bila tidak, alat ini buta terhadap geseran 1,2 dtk).

Ketergantungan: ffmpeg/ffprobe + numpy + scipy (librosa/soundfile TIDAK ada
dan TIDAK dipakai). Semua audio didekode ke f32 mono 48 kHz lewat ffmpeg.

Penggunaan:
  cek_sinkron_vo.py --plan shot-plan-segmen-01.json --vo-dir vo/ \\
      --vo-wav render/segmen-01-v9_vo.wav --video segmen-01-v9.mp4 \\
      --srt segmen-01-v9.srt --outdir /tmp/cek-sinkron-s3t0/s1v9
  cek_sinkron_vo.py ... --uji-negatif SH026
Exit code: 0 = LOLOS (boleh ada PERINGATAN), 1 = ada GAGAL, 2 = tidak bisa jalan.
"""

import argparse
import json
import math
import os
import re
import subprocess
import sys
import tempfile

import numpy as np
from scipy.signal import correlate

SR = 48000            # semua audio dinormalisasi ke 48 kHz mono f32
JENDELA_CARI_DTK = 2.0
AMBANG_SILENCE_DB = -45.0
SILENCE_MIN_DTK = 0.05
HENING_TEMPEL_DTK = 0.5   # hening ditempel di depan saat ukur ulang onset sumber

# Ambang lolos (detik / tanpa satuan)
LAG_VO_MAX_MS = 1.0
KORELASI_VO_MIN = 0.99
LAG_MP4_MAX_MS = 33.0
LAG_MP4_WARN_MS = 5.0
KORELASI_MP4_MIN = 0.90
ONSET_MAX_MS = 33.0
CUE1_MAX_MS = 33.0


def jalankan(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"perintah gagal ({r.returncode}): {' '.join(cmd)}\n{r.stderr[-2000:]}")
    return r


def dekode_audio(path, ss=None, durasi=None):
    """Dekode berkas audio/video ke numpy f32 mono 48 kHz. ss/durasi opsional."""
    cmd = ["ffmpeg", "-v", "error", "-nostdin"]
    if ss is not None:
        cmd += ["-ss", f"{ss:.3f}"]
    cmd += ["-i", path]
    if durasi is not None:
        cmd += ["-t", f"{durasi:.3f}"]
    cmd += ["-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(f"ffmpeg gagal mendekode {path}:\n{r.stderr.decode(errors='replace')[-2000:]}")
    return np.frombuffer(r.stdout, dtype=np.float32).astype(np.float64)


def durasi_media(path):
    r = jalankan(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                  "-of", "csv=p=0", path])
    return float(r.stdout.strip())


def durasi_audio_mp4(path):
    """Durasi trek audio mp4 (bukan durasi video)."""
    r = jalankan(["ffprobe", "-v", "error", "-select_streams", "a",
                  "-show_entries", "stream=duration", "-of", "csv=p=0", path])
    return float(r.stdout.strip())


def ukur_onset_sumber(path_wav):
    """Onset WAV sumber, diukur ULANG dengan metode kanonik onset-terukur.json
    (ffmpeg silencedetect -45 dB, d=0.05) SETELAH 0,5 dtk hening ditempel di
    depan (adelay). Tanpa tempelan, berkas yang bermula dengan serangan awal
    <50 ms di bawah ambang (V012: 40 ms hening digital + 5 ms sub-ambang)
    tercatat onset 0,0; dengan tempelan, hening awalnya terdeteksi dan onset
    terukur = silence_end pertama - 0,5 dtk. Mengembalikan (onset_s, durasi_s).
    """
    cmd = ["ffmpeg", "-v", "info", "-nostdin", "-i", path_wav,
           "-vn", "-af", f"adelay={int(HENING_TEMPEL_DTK * 1000)},"
                        f"silencedetect=noise={AMBANG_SILENCE_DB}dB:d={SILENCE_MIN_DTK}",
           "-f", "null", "-"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    m = re.search(r"silence_end:\s*([0-9.]+)", r.stderr)
    dur = durasi_media(path_wav)
    if not m:
        return 0.0, dur
    return float(m.group(1)) - HENING_TEMPEL_DTK, dur


def korelasi_lag(src, trek, t_harap_s, durasi_src_s):
    """Korelasi silang src terhadap jendela trek +-JENDELA_CARI di sekitar t_harap.

    Mengembalikan (lag_dtk, korelasi, t_terukur_s, n_src). lag = t_terukur - t_harap
    untuk AWAL src di trek. Korelasi = koefisien ternormalisasi pada lag terbaik.
    """
    a = int(max(0, (t_harap_s - JENDELA_CARI_DTK) * SR))
    b = int(min(len(trek), (t_harap_s + JENDELA_CARI_DTK + durasi_src_s) * SR))
    jendela = trek[a:b]
    if len(jendela) < len(src):
        return None, 0.0, None, len(src)
    src0 = src - src.mean()
    n_src = len(src0)
    norm_src = math.sqrt(float(np.dot(src0, src0)))
    if norm_src == 0:
        return None, 0.0, None, n_src
    # korelasi penuh (fft) lalu normalisasi tiap lag dengan energi lokal jendela
    corr = correlate(jendela - jendela.mean(), src0, mode="valid", method="fft")
    # energi lokal jendela per posisi (jumlah kuadrat, jendela geser n_src)
    cs = np.concatenate([[0.0], np.cumsum(jendela ** 2)])
    e_lokal = cs[n_src:] - cs[:-n_src]
    # koreksi mean lokal: korelasi memakai jendela-mean global; untuk sinyal
    # VO (hening di tepi) ini cukup; normalisasi memakai energi lokal mentah.
    with np.errstate(divide="ignore", invalid="ignore"):
        r = corr / (norm_src * np.sqrt(np.maximum(e_lokal, 1e-30)))
    r = np.nan_to_num(r, nan=0.0)
    k = int(np.argmax(r))
    # posisi absolut awal src = a + k ; lag vs t_harap:
    t_terukur = (a + k) / SR
    lag_dtk = t_terukur - t_harap_s
    return lag_dtk, float(r[k]), t_terukur, n_src


def silencedetect_onsets(path_wav):
    """Daftar silence_end (detik) dari ffmpeg silencedetect -45 dB, d=0.05."""
    cmd = ["ffmpeg", "-v", "info", "-nostdin", "-i", path_wav,
           "-vn", "-af", f"silencedetect=noise={AMBANG_SILENCE_DB}dB:d={SILENCE_MIN_DTK}",
           "-f", "null", "-"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    ends = []
    for m in re.finditer(r"silence_end:\s*([0-9.]+)", r.stderr):
        ends.append(float(m.group(1)))
    return ends


def onset_terdekat(ends, t_harap, jendela=2.0):
    """silence_end terdekat dengan t_harap dalam +-jendela detik, atau None."""
    if not ends:
        return None
    arr = np.array(ends)
    i = int(np.argmin(np.abs(arr - t_harap)))
    if abs(arr[i] - t_harap) <= jendela:
        return float(arr[i])
    return None


def parse_srt(path):
    """-> list (mulai_s, selesai_s, teks)."""
    teks = open(path, encoding="utf-8").read()
    cues = []
    for blok in re.split(r"\n\s*\n", teks.strip()):
        baris = [b for b in blok.strip().splitlines() if b.strip()]
        if len(baris) < 2:
            continue
        m = re.match(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)", baris[1])
        if not m:
            continue
        g = [int(v) for v in m.groups()]
        mulai = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000.0
        selesai = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000.0
        cues.append((mulai, selesai, " ".join(baris[2:])))
    return cues


def fmt_ms(dt):
    return f"{dt * 1000:+.1f} ms"


def main():
    ap = argparse.ArgumentParser(description="cek_sinkron_vo — gerbang sinkron VO (map-timeline :234)")
    ap.add_argument("--plan", required=True, help="shot-plan JSON segmen")
    ap.add_argument("--vo-dir", required=True, help="direktori WAV sumber (vo/)")
    ap.add_argument("--vo-wav", required=True, help="trek VO rakitan builder (_vo.wav)")
    ap.add_argument("--video", required=True, help="mp4 hasil mux")
    ap.add_argument("--srt", required=True, help="SRT hasil render")
    ap.add_argument("--outdir", required=True, help="direktori keluaran (JSON + tabel)")
    ap.add_argument("--uji-negatif", default=None, metavar="SHOT",
                    help="uji negatif: geser WAV shot ini 1,2 dtk di memori; harus GAGAL")
    args = ap.parse_args()

    for p in (args.plan, args.vo_wav, args.video, args.srt):
        if not os.path.isfile(p):
            print(f"GAGAL: berkas tidak ada: {p}", file=sys.stderr)
            return 2
    os.makedirs(args.outdir, exist_ok=True)

    plan = json.load(open(args.plan, encoding="utf-8"))
    shots = plan["shots"]
    srt = parse_srt(args.srt)

    # --- dekode kedua trek sekali ---
    print("mendekode trek _vo.wav ...", file=sys.stderr)
    trek_vo = dekode_audio(args.vo_wav)
    dur_vo = len(trek_vo) / SR
    print("mendekode audio mp4 ...", file=sys.stderr)
    tmp_mp4 = os.path.join(args.outdir, "_mp4_audio.wav")
    jalankan(["ffmpeg", "-v", "error", "-y", "-nostdin", "-i", args.video,
              "-vn", "-ac", "1", "-ar", str(SR), "-f", "wav", tmp_mp4])
    trek_mp4 = dekode_audio(tmp_mp4)
    dur_mp4 = durasi_audio_mp4(args.video)
    dur_mp4_sampel = len(trek_mp4) / SR

    # --- silencedetect di kedua trek ---
    print("silencedetect _vo.wav ...", file=sys.stderr)
    ends_vo = silencedetect_onsets(args.vo_wav)
    print("silencedetect mp4 ...", file=sys.stderr)
    ends_mp4 = silencedetect_onsets(tmp_mp4)

    # --- petakan cue SRT ke cue plan (berurutan) ---
    # PERHATIAN: subtitle.cues plan memakai waktu ABSOLUT (bukan relatif
    # terhadap t_mulai_s): SH012 mulai_s=72.244 = t_mulai_s-nya. Jadi cue plan
    # dipakai apa adanya, tanpa ditambah t_mulai_s.
    plan_cues = []  # (shot_id, idx_dalam_shot, mulai_absolut_plan, selesai_absolut_plan)
    for s in shots:
        for i, c in enumerate(s.get("subtitle", {}).get("cues", [])):
            plan_cues.append((s["id"], i, c["mulai_s"], c["selesai_s"]))
    srt_ok_jumlah = (len(srt) == len(plan_cues))

    hasil = []
    n_gagal = 0
    n_warn = 0

    for s in shots:
        sid = s["id"]
        baris = s["baris"][0]
        wav_rel = s["wav"]  # mis. vo/V001.wav
        wav_path = os.path.join(os.path.dirname(args.vo_dir.rstrip("/")) or ".", wav_rel) \
            if not os.path.isabs(wav_rel) else wav_rel
        # vo-dir menunjuk direktori vo/; wav_rel lazimnya 'vo/V001.wav' relatif
        # terhadap folder segmen -> gabungkan dengan induk vo-dir bila perlu.
        if not os.path.isfile(wav_path):
            kandidat = os.path.join(os.path.dirname(args.vo_dir.rstrip("/")), wav_rel)
            wav_path = kandidat if os.path.isfile(kandidat) else os.path.join(args.vo_dir, os.path.basename(wav_rel))
        t_mulai = s["t_mulai_s"]
        jeda = s.get("jeda_pra_vo_dtk", 0.0)
        t_harap = t_mulai + jeda          # posisi awal WAV di trek
        onset_plan = s.get("onset_s")

        src = dekode_audio(wav_path)
        dur_src = len(src) / SR
        onset_ukur, _ = ukur_onset_sumber(wav_path)
        onset_harap = t_harap + (onset_ukur if onset_ukur is not None else (onset_plan or 0.0))
        # onset tercatat plan dipakai hanya sebagai pembanding, bukan harapan.

        # 1) korelasi silang di kedua trek
        lag_vo, r_vo, t_vo, _ = korelasi_lag(src, trek_vo, t_harap, dur_src)
        lag_mp4, r_mp4, t_mp4, _ = korelasi_lag(src, trek_mp4, t_harap, dur_src)

        # uji negatif: geser WAV 1,2 dtk di memori (tempel hening 1,2 dtk di
        # depan), korelasikan ulang terhadap trek _vo.wav pada posisi harapan
        # ASLI. Templat yang digeser cocok 1,2 dtk LEBIH AWAL (lag -1,2 dtk):
        # |lag| = 1,2 membuktikan alat mendeteksi geseran sebesar itu.
        neg = None
        if args.uji_negatif == sid:
            geser = np.concatenate([np.zeros(int(1.2 * SR)), src])
            lag_n, r_n, _, _ = korelasi_lag(geser, trek_vo, t_harap, dur_src + 1.2)
            neg = {"lag_dtk": lag_n, "korelasi": r_n,
                   "lolos_uji_negatif": (lag_n is not None and abs(abs(lag_n) - 1.2) <= 0.033
                                         and abs(lag_n) > LAG_VO_MAX_MS / 1000.0)}

        # 2) onset silencedetect terdekat dengan onset harapan
        on_vo = onset_terdekat(ends_vo, onset_harap)
        on_mp4 = onset_terdekat(ends_mp4, onset_harap)

        # 3) cue SRT pertama shot ini vs onset harapan (dan vs onset terukur)
        idx_cue = [i for i, pc in enumerate(plan_cues) if pc[0] == sid and pc[1] == 0]
        cue1_srt = cue1_plan = None
        if idx_cue:
            i = idx_cue[0]
            cue1_plan = plan_cues[i][2]
            cue1_srt = srt[i][0] if i < len(srt) else None

        # --- vonis per shot ---
        # Dua rujukan onset yang berbeda, masing-masing menguji satu mata rantai:
        #  (a) onset_plan (kanonik, tanpa tempelan) -> yang dipakai membangun SRT;
        #      cue1 SRT harus sama dengan cue plan (kesetiaan SRT terhadap plan).
        #  (b) onset_ukur_ulang (ffmpeg + 0,5 dtk hening ditempel) -> yang harus
        #      cocok dengan onset terukur di trek (penempatan audio builder).
        # Keduanya berbeda hanya bila serangan awal WAV <50 ms di bawah -45 dB
        # (V012: 40 ms hening digital + 5 ms sub-ambang): di berkas mentah,
        # aturan d=0,05 tidak menyatakan itu hening (onset 0,0); di trek, hening
        # antar-shot yang panjang bergabung dengannya sehingga silencedetect
        # membaca onset 0,045. Itu selisih DEFINISI detektor, bukan geseran.
        # Karena itu selisih cue1-vs-onset-terukur-trek dicatat sebagai
        # DIAGNOSTIK (peringatan), bukan GAGAL: korelasi lag 0,0 ms / r=1,0
        # adalah bukti penempatan yang menentukan.
        masalah = []
        peringatan = []
        if lag_vo is None or abs(lag_vo) > LAG_VO_MAX_MS / 1000.0 or r_vo < KORELASI_VO_MIN:
            masalah.append(f"korelasi _vo.wav lag {fmt_ms(lag_vo) if lag_vo is not None else 'TAK TERUKUR'} r={r_vo:.4f}")
        if lag_mp4 is None or abs(lag_mp4) > LAG_MP4_MAX_MS / 1000.0 or r_mp4 < KORELASI_MP4_MIN:
            masalah.append(f"korelasi mp4 lag {fmt_ms(lag_mp4) if lag_mp4 is not None else 'TAK TERUKUR'} r={r_mp4:.4f}")
        elif abs(lag_mp4) > LAG_MP4_WARN_MS / 1000.0:
            peringatan.append(f"lag mp4 {fmt_ms(lag_mp4)} > 5 ms (PERINGATAN, msh <= 33 ms)")
        if on_vo is None or abs(on_vo - onset_harap) > ONSET_MAX_MS / 1000.0:
            masalah.append(f"onset silencedetect _vo.wav {on_vo if on_vo is not None else 'TAK TERUKUR'} vs harap {onset_harap:.3f}")
        if on_mp4 is None or abs(on_mp4 - onset_harap) > ONSET_MAX_MS / 1000.0:
            masalah.append(f"onset silencedetect mp4 {on_mp4 if on_mp4 is not None else 'TAK TERUKUR'} vs harap {onset_harap:.3f}")
        if cue1_srt is None or cue1_plan is None:
            masalah.append("cue SRT pertama shot tidak ditemukan")
        elif abs(cue1_srt - cue1_plan) > CUE1_MAX_MS / 1000.0:
            masalah.append(f"cue1 SRT {cue1_srt:.3f} vs cue1 plan {cue1_plan:.3f} selisih {fmt_ms(cue1_srt - cue1_plan)}")
        # diagnostik: cue1 vs onset terukur di trek (bukan vonis GAGAL)
        cue1_vs_onset_track_ms = None
        if cue1_srt is not None and on_vo is not None:
            cue1_vs_onset_track_ms = round((cue1_srt - on_vo) * 1000, 1)
            if abs(cue1_vs_onset_track_ms) > CUE1_MAX_MS:
                peringatan.append(
                    f"DIAGNOSTIK onset: cue1 SRT {cue1_srt:.3f} vs onset terukur trek "
                    f"{on_vo:.3f} selisih {cue1_vs_onset_track_ms:+.1f} ms (>33 ms) — "
                    f"onset plan {onset_plan} vs ukur-ulang {onset_ukur}: serangan awal "
                    f"WAV di bawah -45 dB; korelasi lag menentukan penempatan")
        if neg is not None and not neg["lolos_uji_negatif"]:
            masalah.append(f"UJI NEGATIF GAGAL: geser 1,2 dtk tidak terdeteksi (lag {neg['lag_dtk']})")

        vonis = "GAGAL" if masalah else ("PERINGATAN" if peringatan else "LOLOS")
        if vonis == "GAGAL":
            n_gagal += 1
        elif vonis == "PERINGATAN":
            n_warn += 1

        hasil.append({
            "shot": sid, "baris": baris, "wav": wav_rel,
            "t_mulai_s": t_mulai, "jeda_pra_vo_dtk": jeda,
            "onset_plan_s": onset_plan, "onset_ukur_ulang_s": onset_ukur,
            "onset_harap_s": round(onset_harap, 4),
            "korelasi_vo": {"lag_ms": round(lag_vo * 1000, 2) if lag_vo is not None else None,
                            "r": round(r_vo, 4),
                            "t_terukur_s": round(t_vo, 4) if t_vo is not None else None},
            "korelasi_mp4": {"lag_ms": round(lag_mp4 * 1000, 2) if lag_mp4 is not None else None,
                             "r": round(r_mp4, 4),
                             "t_terukur_s": round(t_mp4, 4) if t_mp4 is not None else None},
            "onset_silencedetect": {"vo_wav_s": on_vo, "mp4_s": on_mp4,
                                    "selisih_vo_ms": round((on_vo - onset_harap) * 1000, 1) if on_vo is not None else None,
                                    "selisih_mp4_ms": round((on_mp4 - onset_harap) * 1000, 1) if on_mp4 is not None else None},
            "cue1": {"plan_s": cue1_plan, "srt_s": cue1_srt,
                     "selisih_srt_vs_plan_ms": round((cue1_srt - cue1_plan) * 1000, 1) if (cue1_srt is not None and cue1_plan is not None) else None,
                     "selisih_srt_vs_onset_terukur_trek_ms": cue1_vs_onset_track_ms,
                     "catatan": "cue ke-2+ per shot TIDAK TERUKUR (estimasi proporsional karakter)"},
            "uji_negatif_1_2dtk": neg,
            "peringatan": peringatan,
            "masalah": masalah,
            "vonis": vonis,
        })

    # --- SRT melewati ujung audio ---
    akhir_srt = srt[-1][1] if srt else None
    overrun_vo = akhir_srt - dur_vo if akhir_srt is not None else None
    overrun_mp4 = akhir_srt - dur_mp4 if akhir_srt is not None else None
    srt_gagal = (overrun_vo is not None and overrun_vo > 0) or (overrun_mp4 is not None and overrun_mp4 > 0)

    # --- keluaran ---
    ringkasan = {
        "plan": args.plan, "vo_wav": args.vo_wav, "video": args.video, "srt": args.srt,
        "n_shot": len(shots), "n_lolos": sum(1 for h in hasil if h["vonis"] == "LOLOS"),
        "n_peringatan": n_warn, "n_gagal": n_gagal,
        "durasi": {"vo_wav_s": round(dur_vo, 3), "mp4_audio_s": round(dur_mp4, 3),
                   "mp4_audio_sampel_s": round(dur_mp4_sampel, 3)},
        "srt": {"n_cue": len(srt), "n_cue_plan": len(plan_cues),
                "jumlah_cocok": srt_ok_jumlah,
                "akhir_cue_s": akhir_srt,
                "overrun_vs_vo_wav_s": round(overrun_vo, 3) if overrun_vo is not None else None,
                "overrun_vs_mp4_s": round(overrun_mp4, 3) if overrun_mp4 is not None else None,
                "vonis": "GAGAL (SRT melewati ujung audio)" if srt_gagal else "LOLOS"},
        "ambang": {"lag_vo_ms": LAG_VO_MAX_MS, "r_vo": KORELASI_VO_MIN,
                   "lag_mp4_ms": LAG_MP4_MAX_MS, "lag_mp4_warn_ms": LAG_MP4_WARN_MS,
                   "r_mp4": KORELASI_MP4_MIN, "onset_ms": ONSET_MAX_MS,
                   "cue1_ms": CUE1_MAX_MS, "silencedetect": f"{AMBANG_SILENCE_DB} dB, d={SILENCE_MIN_DTK}"},
        "vonis_akhir": "GAGAL" if (n_gagal or srt_gagal) else ("PERINGATAN" if n_warn else "LOLOS"),
        "per_shot": hasil,
    }
    with open(os.path.join(args.outdir, "hasil.json"), "w", encoding="utf-8") as f:
        json.dump(ringkasan, f, indent=1, ensure_ascii=False)

    # tabel teks
    baris_tabel = []
    hdr = (f"{'shot':<6} {'baris':<6} {'lag_vo':>9} {'r_vo':>7} {'lag_mp4':>9} {'r_mp4':>7} "
           f"{'onset_vo':>9} {'onset_mp4':>10} {'cue1_srt':>9} {'vonis':<10}")
    baris_tabel.append(hdr)
    baris_tabel.append("-" * len(hdr))
    for h in hasil:
        def ms(v):
            return f"{v:+.1f}" if v is not None else "  --  "
        baris_tabel.append(
            f"{h['shot']:<6} {h['baris']:<6} "
            f"{ms(h['korelasi_vo']['lag_ms']):>9} {h['korelasi_vo']['r']:>7.4f} "
            f"{ms(h['korelasi_mp4']['lag_ms']):>9} {h['korelasi_mp4']['r']:>7.4f} "
            f"{ms(h['onset_silencedetect']['selisih_vo_ms']):>9} "
            f"{ms(h['onset_silencedetect']['selisih_mp4_ms']):>10} "
            f"{ms(h['cue1']['selisih_srt_vs_plan_ms']):>9} {h['vonis']:<10}")
    tabel = "\n".join(baris_tabel)
    with open(os.path.join(args.outdir, "tabel.txt"), "w", encoding="utf-8") as f:
        f.write(tabel + "\n\n")
        for h in hasil:
            if h["masalah"] or h["peringatan"]:
                f.write(f"{h['shot']}: " + "; ".join(h["masalah"] + h["peringatan"]) + "\n")
        f.write(f"\nSRT: {len(srt)} cue (plan {len(plan_cues)}); akhir cue {akhir_srt} dtk; "
                f"overrun vs _vo.wav {overrun_vo:+.3f} dtk; vs mp4 {overrun_mp4:+.3f} dtk\n")
        f.write(f"VONIS AKHIR: {ringkasan['vonis_akhir']}\n")
    print(tabel)
    print(f"\nSRT: {len(srt)} cue (plan {len(plan_cues)}, cocok={srt_ok_jumlah}); "
          f"akhir cue {akhir_srt:.3f} dtk; overrun vs _vo.wav {overrun_vo:+.3f} dtk; "
          f"vs mp4 {overrun_mp4:+.3f} dtk -> {'GAGAL' if srt_gagal else 'LOLOS'}")
    print(f"VONIS AKHIR: {ringkasan['vonis_akhir']} "
          f"({ringkasan['n_lolos']} LOLOS, {n_warn} PERINGATAN, {n_gagal} GAGAL dari {len(shots)} shot)")
    return 1 if ringkasan["vonis_akhir"] == "GAGAL" else 0


if __name__ == "__main__":
    sys.exit(main())
