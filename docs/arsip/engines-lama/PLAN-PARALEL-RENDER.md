# Rencana render paralel (multi-agent, multi-mesin) — Atlas Chronicle 1204

Status: RENCANA SAJA (dibaca dari kode di `engine-war-handoff` 5ef3d75). Tidak ada kode diubah. Render penuh M11 di Muse tidak disentuh.
Penulis: Code. Diminta Ridho 2026-12-18 ("Minta Code cek engine").

## Temuan utama (baca dulu)
1. **`tools/assemble_episode.py` hanya bisa prolog + Blok 1.** Ia membaca `episode_audio_1204.json` dan menganggap `block_start`/`end`. Config penuh `episode_audio_1204_full.json` memakai anchor `block:2@-2.0`, `shot:B8-05`, `start`, dst. (diselesaikan `tools/audio_timeline.py`, hanya validator). Assembler 21 blok belum ada. Ini juga berlaku untuk M11 yang sedang jalan: render blok per blok bisa, **perakit penuh belum**. Perlu ditulis (sedang, lihat poin 3).
2. Blok = unit render yang sudah mandiri: satu config, satu `data-shot`, satu output `blokNN-silent.mp4` + `engine_report.json`. Tidak ada transisi visual lintas blok (transisi kamera hanya `si>0` di dalam blok; potongan antar blok = cut keras). Jadi pembagian per blok aman.
3. Durasi nyata blok = `round((offset_shot_terakhir + vo_terakhir + tail_s) * 30)` frame. Ini beda ≤ 0,8 dtk dari `shot_plan.offset_global_dtk` (prolog +0,80; Blok 21 +0,80). Perakit **wajib** memakai jumlah frame nyata kumulatif, bukan offset `shot_plan`, supaya VO/SFX tidak geser (prolog+Blok 1 sudah begitu di `assemble_episode.py`).

## Jawaban 1 — render rentang blok, encode tetap
- Satu proses = satu blok (`block_engine.py configs/blokNN.json --assets A --out D --cache C`). Rentang 12–16 = loop 5 panggilan; tidak perlu perubahan engine. **Perubahan: kecil** (skrip `tools/render_range.py`: loop blok, tulis `render_manifest.json` per blok: frame, sha256 mp4, versi engine/commit, sha256 data-shot+config).
- Encode sudah tetap di kode (`block_engine.py` baris ~726): rawvideo rgb24 1280x720 30 fps → `libx264 -pix_fmt yuv420p -crf 17 -preset veryfast -an`. Sample rate bukan urusan engine (video senyap); audio 48 kHz di perakit.
- Syarat: ffmpeg/x264 versi sama di semua mesin kalau mau `concat -c copy`. Tidak dijamin → **perakit encode ulang sekali** (crf 17, `-r 30`), sudah begitu di jalur kredit `assemble_episode.py`. Biaya: beberapa menit untuk ~59 menit video; kualitas 2 generasi crf17, tak terlihat.
- Cek per potongan: `ffprobe` jumlah frame = `N` dari `engine_report`/manifest; resolusi, fps, pix_fmt sama; gagal bila beda.

## Jawaban 2 — audio dicampur di akhir
- Sudah begitu secara desain: engine blok **tanpa audio** (`-an`). VO (`vo/<kode>.wav`), BGM, SFX dicampur sekali di perakit lalu `loudnorm` dua-pass (-16 LUFS, TP, limiter) — jalur ini sudah teruji di prolog+Blok 1 (QA PASS).
- SFX: engine menulis `audio_events` (panel_in, camera_move; waktu lokal blok) ke `engine_report.json` tiap blok; perakit menggeser dengan awal blok nyata. **Perlu `engine_report.json` dari render penuh tiap blok** (bukan dari `--gate`; keduanya menulis nama file yang sama, hasil render penuh menimpa).
- **BGM menyeberang batas blok: YA, memang sengaja** (`bgm` di `episode_audio_1204_full.json`: mis. `p03` dari `block:2@-2.0` sampai `block_end:5@+2.0`). Karena itu BGM tidak boleh dicampur per potongan; hanya di perakit global. Loudness dinormalkan sekali untuk seluruh episode.
- RAM perakit: satu `ffmpeg` dengan ±300 input audio (VO ~316 + SFX + BGM) dan `adelay` per input — jalan di prolog+Blok 1 (31 VO, 54 SFX). Untuk 21 blok ±316 VO + ±600 SFX: kemungkinan boleh, tapi belum diuji. Cadangan: campur per **grup BGM** ke WAV perantara lalu gabung (kecil–sedang).
- **Perubahan: sedang** (tulis ulang `assemble_episode.py` jadi N blok; pakai resolver anchor dari `audio_timeline.py`; hitung awal blok dari frame nyata).

## Jawaban 3 — kebutuhan perakit
1. Input: folder potongan per agen/mesin: `blokNN-silent.mp4`, `engine_report.json`, `render_manifest.json`; plus prolog + Blok 1 (sudah final di `final02`, Code).
2. Cek hash aset: tiap `render_manifest.json` mencatat sha256 `ep_assets_manifest.sha256` yang dipakai + commit engine; perakit menolak bila ada blok dengan hash/commit beda (kecil).
3. Susun garis waktu: awal blok kumulatif dari frame nyata; resolve BGM; cek `audio_timeline.py` PASS (sedang).
4. Sambung video (encode ulang sekali), campur audio, `loudnorm` dua-pass, QA: LUFS, TP, durasi A/V, hitam di tiap sambungan (generalisasi cek junction yang ada) (sedang).
5. Kredit: `tools/credits.py card` + `description`, gerbang sumber `gate --final` sudah ada dan dipanggil perakit (hanya perlu menyalurkan `--credits-*`). Kecil.
6. Keluaran: mp4 akhir, `episode_report.json`, SHA256, `description_credits.txt`.
Total perakit: **sedang**, ±1 hari kerja Code termasuk uji dengan 3–4 blok palsu.

## Jawaban 4 — paralel dalam satu mesin
- Sekarang 1 proses = 1 core efektif untuk loop frame (`for i in _times`, baris ~902) + ffmpeg x264 (multi-thread, tapi kecil). Mesin ini 20 core / 28 thread, 32 GB RAM.
- **Paralel per blok (disarankan, tanpa ubah engine):** jalankan beberapa proses blok bersamaan. RAM terukur ±1,3–1,7 GB per proses (peta region di memori) → 8 proses ≈ 14 GB. Cache peta `--cache` aman dipakai bersama karena tiap blok punya prefix `blokNN_` sendiri; terrarium cache (`<cache>/terrarium`) dipakai bersama (hanya baca setelah terisi; jangan jalankan dua proses menulis terrarium tile yang sama untuk blok pertama kali, hangatkan dulu 1 blok). **Perubahan: kecil** (skrip peluncur dengan batas proses `--jobs N` + log per blok).
- **Paralel per frame dalam satu blok:** frame tidak saling bergantung (state hanya `CUR`, cache gambar dan peta shot yang dibangun sebelum loop). Bisa dibagi dengan `--frame-range a:b`, tiap proses menulis potongan mp4 sendiri lalu sambung. **Perubahan: sedang** (argumen + tulis chunk + sambung; tiap proses membangun/memuat semua peta shot dari cache, jadi harus ada fase "bangun cache" 1 proses dulu; RAM per proses tetap ±1,3–1,7 GB). Hanya perlu bila blok terbesar (Blok 20, 288 dtk, 23 shot) jadi penentu waktu. Mulai tanpa ini.
- Kecepatan nyata **belum diukur**. Langkah pertama: benchmark 1 blok (waktu bangun cache vs waktu loop frame) lalu putuskan.

## Pembagian blok untuk 4 agen
Prolog + Blok 1: sudah final (Code, `final02`), tidak dirender ulang. Blok 2–21 (3258 dtk, 316 shot), rentang berurutan, beban dekat rata:

| Agen | Blok | Durasi | Shot |
|---|---|---|---|
| A | 2, 3, 4, 5, 6, 7 | 807,6 dtk | 76 |
| B | 8, 9, 10, 11, 12, 13 | 837,7 dtk | 92 |
| C | 14, 15, 16, 17, 18 | 899,7 dtk | 90 |
| D | 19, 20, 21 | 712,8 dtk | 58 |

Catatan beban: durasi hanya perkiraan. Biaya riil lebih ke jumlah shot taktis/perang (bangun peta) daripada panjang video; D punya Blok 20 (23 shot, terbesar). Setelah benchmark, geser batas bila perlu. Tiap agen jalankan `--gate` dulu (sudah semua PASS di 5ef3d75).

## Syarat agar hasil identik antar mesin
- Commit engine sama (catat di manifest; saat ini 5ef3d75+). `style.terrain_layer` tetap mati.
- Aset sama: cocokkan `ep_assets_manifest.sha256` sebelum render (sudah prosedur M11).
- Pillow tanpa raqm (engine mengunci layout BASIC); versi Pillow/numpy sama (`requirements.txt`).
- Frame sama antar OS sudah dibuktikan sebelumnya (paritas Windows/Linux, README baris 60).

## Urutan kerja yang diusulkan (belum disetujui; tidak dimulai)
1. Benchmark 1 blok (kecil). 2. `tools/render_range.py` + `--jobs` (kecil). 3. Perakit N blok + uji palsu 3–4 blok (sedang). 4. Bila perlu: `--frame-range` (sedang). 5. Render 4 agen → perakit → QA → kredit.
Tidak boleh mengganggu M11 yang jalan; semua pekerjaan di atas dikerjakan di cabang terpisah, bukan `main`.

## Risiko
- Tanpa perakit penuh, hasil M11 per blok belum bisa jadi satu video (poin 1). Prioritas tertinggi bila M11 hanya menghasilkan potongan.
- Cut keras antar blok + BGM menyeberang: harus didengar (G-HUMAN, sudah di MENUNGGU RIDHO).
- Concat -c copy antar mesin: dihindari (encode ulang sekali).
