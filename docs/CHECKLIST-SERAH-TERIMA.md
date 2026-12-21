# Checklist Serah Terima Atlas Chronicle

Ditulis 2026-12-20 atas perintah Skipper. Sumber: dokumen
`keputusan-pertimbangan-atlas-1204-20261220.md` Bagian 8–9.
Tujuan: agent lain bisa (a) merender ulang episode 1204 identik dan
(b) melanjutkan episode berikutnya dengan pertimbangan yang sama.
Centang hanya dengan bukti, bukan klaim.

## A. Repo

- [ ] Repo di-rename `redoctrine-video-skills` → `atlas-chronicle`
      (sesudah render final selesai; backup disegarkan dulu).
- [ ] Remote semua worktree/clone/backup diperbarui ke nama baru;
      rujukan nama lama di dokumen disesuaikan.
- [ ] Branch tepat 3 (main, muse-engine-lanjut-20261218,
      claude/map-collage-events); tag arsip tetap sampai pilot terbit.
- [ ] Basis render tercatat: Blok 1–10 `facc109`, Blok 11–21
      `285d65e`, prolog pakai ulang 1280 (alasan di dokumen Bagian 8).
- [ ] Dokumen keputusan & pertimbangan masuk repo sebagai
      `docs/KEPUTUSAN-DAN-PERTIMBANGAN.md`, dirujuk dari skill
      atlas-chronicle-engine, story-and-shots, script-forge, checklist.
- [ ] Skill repo tinggal 13 inti Atlas: 5 skill umum pindah ke
      custom-skills lalu dihapus dari repo (redoctrine-video,
      render-video, video-creator, video-analyzer, video-prompt-craft),
      atlas-chronicle-engine-muse dihapus, rujukan basi dibersihkan,
      README ditulis ulang (keputusan Skipper 2026-12-20).
- [ ] Temuan PYTHONHASHSEED dibereskan: skill mewajibkan
      `PYTHONHASHSEED=0`, skrip lane render final tidak menyetelnya —
      putuskan dan samakan skill vs praktik, uji efeknya pada label.
- [ ] Tidak ada mp4 belum rilis di repo publik; tidak ada kredensial
      di repo/file/chat.

## B. Paket aset terpisah (di luar repo)

- [ ] Pohon aset terakit render acuan `contact-sheet-1204/assets`
      (±206 MB) diserahkan, ATAU rar di repo terbukti identik byte
      per byte (belum terverifikasi) — TANPA still penuh (keputusan
      Skipper 2026-12-21: still tiap episode berbeda); cukup contoh
      still sebagai acuan gaya.
- [ ] Data peta base (base map, DEM/Terrarium, gaya dasar) boleh
      dilampirkan sebagai fondasi bersama antar-episode.
- [ ] Source map data wilayah negara/sejenisnya (batas, wash, label
      periode) DIBUAT BARU per episode/range tahun oleh agent
      penerima dari sumber acuan — tidak diwariskan dari 1204.
- [ ] VO final + BGM/SFX final beserta bukti lisensi per aset
      (manifest 18 aset + gate credits PASS sudah tercatat; file
      lisensi per aset belum terverifikasi satu per satu).
- [ ] Thumbnail terkunci E v7 (1204 besar) diserahkan.
- [ ] Naskah terkunci v3.19.11 versi stage diserahkan; kesamaan
      byte dengan salinan repo diverifikasi.
- [ ] Deskripsi + kredit upload diserahkan (paket upload tetap
      menunggu perintah Skipper).
- [ ] Cache tile DEM Terrarium ±1,7 GB: serahkan atau catat bisa
      diunduh ulang (render dingin lebih lama).
- [ ] Hasil render acuan: prolog 1280, blok-blok final, episode
      penuh 1280×720 + sha256/ukuran/loudness/QA tercatat.

## C. Pengetahuan dan bukti

- [ ] Laporan review asli Code/Opus (sheet v2–v4, video separuh,
      Opus separuh) + contact sheet v4 diserahkan.
- [ ] Checklist perbaikan versi terakhir ikut (di repo).
- [ ] Ingatan percakapan terpilih hanya atas izin Skipper
      (MEMORY.md, memory/topics/pilot-1204-*, catatan harian);
      minimal dokumen pertimbangan + checklist + skill.
- [ ] Kanonik per skill dinyatakan: 13 inti di repo; 5 skill umum
      di custom-skills (sudah disinkronkan 2026-12-20).
- [ ] Angka ekonomi/metode lengkap (Metode v2, target, ambang
      pilot) ikut atau dinyatakan tidak diserahkan.

## D. Lingkungan render (reproduksi identik)

- [ ] Venv Pillow 12.2.0 (jangan Pillow sistem 10.2.0); ffmpeg/ffprobe.
- [ ] Final 1280×720 30 fps tanpa QC_SCALE; tes/QC 960×540.
- [ ] Cache wajib; kunci cache mencakup engine/layer/data/palette.
- [ ] Serial satu lane di RAM 8 GB (dua lane 1280 OOM exit 137);
      blok OOM di-retry dengan cache dipertahankan; blok selesai
      tidak dirender ulang sesudah restart.
- [ ] Preflight 21 blok bersih sebelum render; durasi per blok
      cocok shot plan.
- [ ] Rakit assembler Code `4b1a6b5` (jangan `cf938d0` Muse);
      kredit akhir + gate credits `--final` PASS.
- [ ] Audio −16 LUFS ±0,5, true peak ≤ −1,0 dBTP; cek frame hitam
      di semua sambungan; ffprobe 1280×720/30 fps; sha256 tercatat.
- [ ] Frame bukti dicek: F1 kapitalisasi rail, T1 panel tidak
      menutupi subjek keras, B11-03 tahun flashback, B7-13, B8-16,
      B10-11, B10-12, B11-19.

## E. Aturan yang tidak boleh dilanggar agent penerima

- [ ] Naskah terkunci tidak diubah tanpa izin Skipper.
- [ ] Vonis mata/telinga Skipper mengalahkan gate; stop rule
      perbaikan berlaku (hanya cacat fakta/terlihat normal).
- [ ] Perbaikan wajib masuk engine/data + skill + checklist,
      bukan hanya gambar.
- [ ] Sonnet memperbaiki, Opus review saja; Code review-only
      sesudah serah terima engine.
- [ ] Publikasi/upload hanya atas perintah Skipper; upload Unlisted
      dulu, label altered/synthetic + atribusi.
- [ ] Kredensial hanya Secure Vault; tidak ikut paket serah terima.
- [ ] Generate dicatat di log-usage proyek; still cek masa wajib,
      non-grafis, tokoh bernama dari belakang/jauh/siluet.

## F. Episode berikutnya

- [ ] Urutan: 1258 Baghdad → 1212 → 1241 → 1368 (cadangan
      1291/1066; 1215 perlu keputusan Skipper).
- [ ] Naskah 1258 dikunci sesudah retensi pilot terbaca.
- [ ] Tata bahasa naskah Skipper dari script-forge + dokumen
      pertimbangan Bagian 2.
- [ ] Akses penulis/review naskah (Opus) dan generate still tanpa
      API disiapkan; limit mingguan direncanakan.
- [ ] Tag versi 1 Atlas Chronicle dibuat sesudah pilot terbit.

## Belum terverifikasi (jangan diklaim beres)

- [ ] Rar di repo identik pohon aset terakit.
- [ ] Naskah repo identik naskah stage.
- [ ] Lisensi per aset VO/BGM/SFX satu per satu.
- [ ] Efek PYTHONHASHSEED pada label data final.
- [ ] Render ulang semua blok satu basis `285d65e`.
- [ ] Versi script-forge repo vs custom-skills sama.
