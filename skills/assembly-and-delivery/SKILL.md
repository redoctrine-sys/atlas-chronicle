---
name: assembly-and-delivery
description: "Stitch AI clips into a finished video: ffmpeg concat, transitions, title cards, watermarks, subtitles, and platform exports (16:9, 9:16, 1:1). Use when individual clips exist and need to become one video."
---

# Assembly and Delivery

> Rumah kanonik: repo atlas-chronicle `skills/assembly-and-delivery`. Keputusan & pertimbangan: `docs/KEPUTUSAN-DAN-PERTIMBANGAN.md`; serah terima: `docs/CHECKLIST-SERAH-TERIMA.md`; upload sesudah delivery: `docs/CHECKLIST-UPLOAD.md` (general, semua episode — aturan thumbnail acuannya story-and-shots §"Pohon produksi, judul, thumbnail").

**Versi: v1.1.3 (2026-12-14)** — builder wajib baca `format/v6.5.json` + font Alegreya dari `peta/fonts/`, gate gagal bila font/layout menyimpang (Skipper, sesudah 30 detik pertama DejaVu). Sebelumnya v1.1.2 — pembuka tanpa VO tidak boleh nyaris senyap: ukur level intro tiap trek musik; trek yang intro-nya senyap (bgm02 detik 0–4 mean −81..−50 dB) dimulai sesudah intro senyapnya (offset per trek terukur di `rakit_babak.py`) dengan fade-in 1,2 dtk, dibuktikan level per detik berkas rakitan (sampel putaran 5: pembuka mean −30,6..−31,6 dB, sebelumnya −76,7/−50,6/−49,3). Sebelumnya v1.1.1 — review Opus 02:50 §9/§16: fullscreen hanya selingan di bawah, gate pra-rakit membaca nilai medan layout (bukan kata bebas), musik per babak, satu gain episode + limiter, acuan layout lama ditandai riwayat.

Assembly Atlas Chronicle: segmen blok hasil engine dirakit assembler
episode menjadi master 1280×720 dengan subtitle burn-in, kredit akhir,
dan gate loudness — aturan berlaku di bagian Map-timeline di bawah.
Workflow generik klip AI (concat/transisi/ekspor platform) diarsipkan
ke `references/arsip/` (2026-12-21) dan tidak berlaku untuk Atlas:
tidak ada turunan 9:16/1:1, watermark, atau transcode 1920×1080
tanpa keputusan Skipper.

## Map-timeline (World When) — target & layout terkunci

Assembly for a map-timeline episode follows map-timeline §0 L1/L12/L13 and
§4 (format episode `format/v<version>.json`, peta v4), not the generic defaults above:

- **Master/resolusi — satu rumah aturan ini.** Episode 1: 1280×720,
  16:9, 30 fps (diputuskan Skipper 2026-12-08), subtitles burned in,
  apa adanya, tidak render ulang. **Episode 2+: render final/produk
  1920×1080** — vonis Skipper 2026-12-21 14:18 WIB "720p kurang
  tajam", lalu atas usulan 1080p final episode 2 ia menjawab "Oke
  boleh kunci". Tes/QC awal tetap 960×540. Pekerjaan engine sebelum
  render episode 2 (antrean, belum dikerjakan): skala layout
  1280×720→1920×1080 (rail, panel, font, subtitle), uji contact
  sheet 1080 sebelum render penuh, perkiraan waktu render diukur
  dari satu blok tes.
- **Loudness — satu pemilik angka: skill ini.** Target final Atlas:
  **−16 LUFS ±0,5 terintegrasi, true peak ≤ −1,0 dBTP** pada berkas
  final ter-encode (target sebelum encode TP −1,5). Skill lain
  (map-timeline L1, pencipta-bgm-sfx, standar-lintas-skill) menunjuk
  ke sini, tidak menetapkan angka sendiri. Bukan −14 (normalisasi
  platform) dan bukan −18 (format lain).
- **Frame layout:** from map-timeline §0 L13/§4 + the episode's `format/v<version>.json`; the event layer from the episode engine (skill aktif `atlas-chronicle-engine`; `map-collage-events` sudah diarsipkan ke `docs/arsip/map-collage-events/`, bukan pemilik aktif). Numbers are not copied here.
- **Subtitle map-timeline (diputuskan Opus 2026-12-08):** burn-in, maks 42 karakter/baris, 2 baris/cue, ≤20 karakter/detik, durasi cue 1,0–7 dtk, jeda antar-cue 2 frame; pecah di batas kalimat/klausa, nama tidak dipotong, baris bawah lebih panjang; timing cue dari kata_ts bila ada, bila tidak estimasi proporsional karakter dalam rentang suara baris. Panel masuk pada onset_s + offset_s − 0,20 dtk (crossfade 400 ms), ditahan menurut amandemen 7c (12 dtk bila event berikutnya ≥16 dtk lagi; selain itu min 6 dtk); panel↔rel↔ticker 0 frame.
- **Fullscreen = selingan 3–4 dtk di dalam shot** (Skipper 2026-12-18; mulai episode 2+ dilonggarkan 2026-12-21 untuk sebagian shot war beraksi cerita sesudah kontak, maks 3 dtk): perpindahan antarblok, shot ≥12 dtk tanpa perpindahan pasukan/lokasi, atau (ep2+) war beraksi cerita sesudah kontak. **Timeline-left is WRONG** (rel kanan).
- **Map v4 (KANVAS DUNIA saja):** base 3840×2160, olive watercolor wash + SR_50M relief, sea =
  uncolored paper, no piano-key frame, no globe edge line; polity borders
  do NOT appear on the base map (active polity + its direct neighbors only);
  warna **per pihak** yang bertindak (L19, bukan jumlah warna tetap); M1/M2 hidden by default.
  Kanvas regional/taktis/pertempuran mengikuti matriks L33(0): regional semua wilayah terwarnai 0,20/0,55 + border pihak solid/provinsi putus-putus; pertempuran ±60–100 km TANPA wash, border putus-putus, blok volume, tanpa panah.
- Do not re-lay-out the frame: the rail, panel, subtitle band, ticker, and
  legend positions are locked.
- **Who assembles.** One-pass frame + audio render by the **episode builder** reading only the shot plan (pilot 1204: engine blok `engines/atlas-chronicle-1204/engine-block/block_engine.py`, dijalankan lewat skill aktif `atlas-chronicle-engine`; `anim_3menit.py`/folder map-collage = riwayat, bukan builder berlaku). It places each VO WAV at `t_mulai_s + jeda_pra_vo_dtk` and builds the SRT from the same times (map-timeline §4 S7 sync gate), then mixes and normalises (see next bullet). **Code status [RIWAYAT 2026-12-10]:** saat itu builder pilot hanya menulis trek VO dan mixing/loudnorm final belum ada di kode. Status berlaku: `scripts/mix_final.py` sudah dibangun + diperbaiki 2026-12-12 (butir berikutnya); jangan kutip status 2026-12-10 sebagai keadaan kini. `peta/render_90s_v4.py` + `build_audio_v4.py` are the OLD 90-second test renderer (timeline left, thumbnails) — never use them. Segment renders are joined by the episode assembler (codec/size/fps/pix_fmt must match). `render-video` is NOT used (stub). k9_tools/`render.py` is NOT used.
- **Final audio mix (map-timeline; owner = episode builder; tool BUILT + fixed 2026-12-12: `scripts/mix_final.py`).** Inputs: the placed VO track (S7 sync), the music placements from `pencipta-bgm-sfx` §12 (**musik per babak L25** — arah 7 trek/10 penempatan lama digantikan; bed 18–22 LU under VO, **no ducking**), and an SFX cue list `sfx_cues.json` **hand-written for key moments only** (decision 2026-12-12: builder-generated per-slap cues deferred together with per-shot rendering; level SFX arsip `docs/arsip/map-collage-events/` §6 sebagai riwayat, aturan hidup SFX kolase di `story-and-shots`; identical cues < 3 frames merged, A6), each cue pointing to a licensed file from the pencipta ledger. Room tone under the whole cut. **Satu gain untuk seluruh episode + limiter (review Opus 02:50 §16):** master gain = `-16 - vo_ref_lufs`, SATU nilai untuk seluruh episode, identik di tiap segmen/babak (gain per babak/segmen DILARANG — VO melompat antarbabak; bukan loudnorm per potongan; VO ceiling `C = -1.5 - gain - 0.3` likewise frozen). Peak excess = `input_tp + gain - (-1.5)` (never loudnorm `target_offset`); on excess, retry limits the SFX stem first, then the premaster mix (alimiter), max 3 retries; premaster stems are saved before mastering so they survive a FAIL. Stereo BGM is preserved channel-for-channel (only mono is duplicated). SFX cue safe-gain spec **−18…−14 dB** (outside = manifest warning; limiter still protects peaks); per-cue variation via `gain_db` + `pitch_semitones` (−2…+2, rubberband, duration preserved) so repeated slap/tick assets do not sound identical. Encode, re-measure with `ebur128=peak=true`. **Gate:** I = −16 ±0.5 LUFS, TP ≤ −1.0 dBTP (map-timeline §3.10); **asset gate — FINAL only if every BGM + SFX asset has a verified license ledger (sumber, url, lisensi, sha256 matching the file; atribusi recorded when the license requires it) and is not placeholder in any form (flag, status, synthetic-kit hash, name/note marker); otherwise ANIMATIC** (synthetic room tone accepted, listening test still owed). Verified 2026-12-12 on S1+S2 placeholder: combined −16.2 LUFS / TP −1.6, VO lag 0, loud-SFX (−6 dB) retry now passes, fake-FINAL now rejected (report: `produksi-1204/uji-mix-s1s2-20261212/perbaikan-20261212/laporan-perbaikan-mix-final-20261212.md`).
- **Babak tanpa kartu babak (definisi Skipper 2026-12-21).** Babak adalah
  struktur naskah tanpa kartu/tulisan babak di layar dan tanpa shot
  babak tersendiri; penanda penonton = selingan fullscreen pembuka blok
  (+ tulisan singkat/quote ep2+) dan header rail berisi judul babak
  (penanda sah di rail, bukan kartu babak).
- **Konsolidasi pilot 1204 (Skipper 2026-12-14 02:34; map-timeline v0.3.19 L33) — pre-assembly visual gate.** Before joining segments, sample frames per event must show: (a) the correct one of the **4 zoom levels** for that event; (b) **regional** — coloured party arrows whose head is **one continuous silhouette** with the shaft (thin outline, no separate head polygon), troops as **ONE flat platoon block** per commander with the leader's name under the block and no shield; (c) **battle** — **no arrows/direction lines and no territory wash**, flat volume blocks (1 block = 1 relative company) moving directly, red battle **✕ without border/white halo** appearing only at contact; (d) **single palette** — every segment/clip coloured and graded from the episode's one palette module (`palet_peta.py` pilot 1204), so frames and clips cannot drift apart in colouring. Any miss = return the segment for re-render; assembly never patches these by overlay.
- **Delivery package (map-timeline).** Subtitles are **mandatory burned-in** (sidecar SRT/VTT accompanies, never replaces), loudness **−16 LUFS integrated** (gate above), closing **credit card mandatory** from the ledger. **Skipper is the final reviewer:** deliver one consolidated **morning package** (final + SRT/VTT + chapters + draft description + review sheet + log) and stop at SIAP TINJAU — no "finished", no upload, until Skipper watches it through with sound and approves explicitly.
- **G-AUTO consequence.** The `video-creator` checks (skill di `~/workspace/custom-skills/video-creator/`, bukan skill repo ini dan bukan pemilik tahap Atlas) that need `project.json`
  (`qc_all --project`, `k9_tools coverage`, `qc_aset_ulang.py`) have no
  input on this path. Until an equivalent project file or rewritten checks
  exist, report those checks as NOT MEASURED, never as PASS.
- **Pre-assembly gate (refuse to start if any fails):**
  1. **Nilai medan layout** `shot_plan.json` sah (periksa medan, BUKAN kata
     bebas — kata "kiri"/"left" untuk posisi biasa itu sah): fullscreen
     hanya sebagai selingan di dalam shot — 3–4 dtk pada perpindahan
     antarblok atau shot ≥12 dtk tanpa perpindahan pasukan/lokasi, dan
     mulai episode 2+ sebagian shot war beraksi cerita sesudah kontak
     maks 3 dtk (vonis Skipper 2026-12-21); fullscreen di luar syarat
     selingan itu = tolak. Medan posisi rel/timeline bukan kiri; tidak
     ada medan thumbnail (map-timeline §8(i), L33(0)). Pelanggaran medan
     = plan basi, stop dan kembalikan ke story-and-shots.
  2. Every event shot has its panel image approved (review_kontinuitas,
     one Delacroix style, different per event, "AI generated" label on
     generated stills).
  3. A sample of rendered map frames (one per event, plus each pull-back)
     has passed the review_kontinuitas map-timeline checks.
- **Name warning.** `proyek-pilot/peta/tes-90-detik-v4.mp4` is NOT the
  locked map v4 / layout yang berlaku di `format/v<versi>.json` episode (acuan v6.4 = riwayat; berkas itu memakai satu terakota untuk semua polity,
  timeline on the left with thumbnails, legend bottom-left). Never use it
  as a layout or map reference.
- **Exports.** For map-timeline the YouTube master carries burned-in
  subtitles; the `.srt`/`.vtt` is a companion file, not the delivery
  method (generic exports archived in `references/arsip/exports.md`). Never transcode to 1920×1080
  (generic stitching archived in `references/arsip/stitching.md`). No 9:16 / 1:1 derivatives and no
  watermark until Skipper decides (see open questions): a centre crop
  cuts the rail/year marker, and every corner is occupied in the locked layout (`format/v<versi>.json`).

- **Builder wajib baca format terkunci (Skipper 2026-12-14, sesudah 30 detik pertama memakai DejaVu Serif + layout karangan):** assembler/builder apa pun (termasuk skrip sampel/tes sekali pakai) WAJIB membaca `format/v6.5.json` episode dan memuat font Alegreya/Alegreya Sans dari `peta/fonts/` episode secara eksplisit. Dilarang gaya/layout/font baru, dilarang font sistem/default dan fallback diam-diam — berkas font hilang = berhenti. **Gate pra-rakit gagal** bila: skrip tidak membaca `format/v6.5.json`; font terpakai bukan Alegreya dari `peta/fonts/` (bukti nama berkas font di log/manifest); geometri frame bukti menyimpang dari v6.5 (rel 160 px kanan, band subtitle 97 px, panel/kartu/legenda sesuai JSON). Sampel/tes tidak dikecualikan.
