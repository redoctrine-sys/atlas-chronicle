# Riwayat versi script-forge

Tidak perlu dibaca untuk menulis naskah. Dipindah dari pembuka SKILL v2.8.0 pada v2.9.0.

- **v2.9.0 (2026-12-14)** — jalur cepat Atlas (kerangka → kartu → draf penuh → cek mesin → satu review penuh → review diff → kunci → sinkron sekali), `scripts/naskah_stage.py`, format stage sah, lint kata kini juga membaca format stage, napas sisipan menjadi GAGAL mesin, pendalaman pindah ke depan, SKILL dipangkas dengan pemindahan teks ke `references/`. Rincian dan bukti: `produksi-1204/opus-perbaiki-skill-script-20261214.md`.

## v1.0.0 – v2.8.0 (teks asli)

Catatan: baris v2.8.0 menyebut v3.19.7 "terkunci"; kepala naskahnya menulis teks siap kunci, menunggu Skipper.

Doktrin dasar (aturan keras fakta, register sebelum diksi, gerbang humanize, emosi campuran dominan/bocor, ritme terukur, gerbang persetujuan user) diwarisi dari v1.0.0, yang asalnya tahap naskah sebuah skill produksi stickman.

Penambahan v2: tiga sumbu, prosedur riset, mode tutur yang berbeda struktur, jalur fiksi, etika/kebijakan, anggaran panjang, naskah bersih TTS, dukungan Inggris, dan skrip ukur (`scripts/naskah_cek.py`).

Penambahan v2.1.0 (2026-12-02): sumbu tempel **CLIP-ON STYLE** (§1.5) — skill ini mengkonsumsi target struktur dan angka dari clip-on seri Video Creator Clip-On Style yang terpasang, di bawah aturan konflik yang tegas.

Perapian v2.1.1 (2026-12-02): berkas `VERSION` dan riwayat README diselaraskan dengan versi skill (pada rilis v2.1.0 keduanya tertinggal di 2.0.0).

Penambahan v2.2.0 (2026-12-02): **standar lintas skill kanonik** (`references/standar-lintas-skill.md` — peta loudness, dua arti "42 karakter", peta gerbang, glosarium tabrakan istilah), **titik masuk laporan analisis** di §9 + kolom header `Referensi analisis:` (§1.4), dan **contoh naskah lengkap** (`examples/naskah-lentera-terakhir.md`) yang lolos gerbang dan terbaca konverter clipper.

Perbaikan v2.3.0 (2026-12-03, review Opus + kritik gabungan tiga kacamata): ruang nama konflik `KF<nn>` + larangan ID internal di teks penonton + lint `bocor-internal` (C1); hook hasil-dulu DOKUMENTER, re-hook ±90 dtk + metrik `jarak_loop_maks`, fragmen penekan FORMAL, visual bergerak sebagai tujuan (C2); tag Niat visual `[beat=…; bunyi=…]` (C4); tempo tertambat pada vo-manifest `produksi-vo` + butir §7.1 `tempo-asumsi` (C5); `rancangan-router-kasus.md` dipindah ke `riset-naskah/` (C9/EC-2). Rincian: `perbaikan-skill-opus-20261203.md`.

Penambahan v2.3.1 (2026-12-05, adopsi Owner atas review pola naskah Peraliya `review-pola-naskah-peraliya-20261204.md` Bagian B): 13 aturan pola ditanam — H-1 uji pembeda, H-2 pertanyaan terucap + ukur dari teks, H-3 apa–di mana–kapan, H-4 kepadatan komposisi pembuka (§4.1–§4.3, §6.6); F-1 kekuatan atribusi, F-2 kesetiaan parafrase, F-3 hitungan rumusan berjarak (§6.3, §7.1); A-1 pita & posisi atribusi (§6.3 + `references/mode-tutur.md` §4), A-2 larangan atribusi hampa (§6.3); S-1 kalimat poros (§5.1, §7.1), S-2 penempatan penjelas (§5.2), S-3 angka sama rujukan berbeda (§6.2), S-4 pembayaran janji ruang lingkup (§4.3) — dengan cermin cek singkat di script-analyzer lapis (1)/(3)/(4)/(6).

Perbaikan v2.3.2 (2026-12-08, alignment map-timeline v4/v6.4): §3.1a (durasi based on event, pace Peraliya 1,994, kombinasi terkunci map-timeline, what-if 60–90 dtk, G0), format `episode` di §1.4/§3.1, tempo EN terukur di §3.1 (2,503 speed 100; Peraliya 1,994); perbaikan lanjutan atas review Opus pipeline-depan (F1–F7: kontrak format §10 mengikat map-timeline, bahasa/register per episode, tempo EN speed ~80 belum terukur, hook ±30 kata, durasi narasi vs episode, audit baris SPEKULASI, Niat visual tidak memilih gambar panel, teks layar non-narasi di naskah, `Est. dtk = kata ÷ tempo`).

Perbaikan v2.3.3 (2026-12-10, perintah Skipper 05:56 "perbaiki script forge"; pendamping skill atas vonis Opus "menarik?" pilot 1204, keputusan B3-b(4), dan keputusan #9 SH010): H-5 tokoh pembawa ≤60/180 dtk (§4.1, header), H-6 taruhan per segmen di 180 dtk pertama + batas prosedural (§4.5), H-7 pembuka lompat-maju (§4.2; `putar` §6.6 diperluas), S-5 disiplin durasi + ambang +20% (§3.4, header), J-1 pola judul terlarang dan V-1 kartu cocok gambar (§10 butir 7), F-4 presisi tanggal tidak sirkular (§2, §7.1); cek §7.1 dan larangan §11 butir 15–17 ditambah. Rincian: `konsultasi-opus-revisi-script-forge-20261210.md`.

Perbaikan v2.4.0 (2026-12-10, keputusan Skipper 12:39 atas konsultasi kejelasan naskah v3.4.2 pilot 1204): S-5e pengecualian kejelasan (§3.4 butir 5 + cek §7.1); plafon +20% tetap. Rincian: `konsultasi-opus-kejelasan-narasi-v342-20261210.md`.

Penambahan v2.4.0 (2026-12-10, vonis "menarik?" pilot 1204 + konsultasi kejelasan): H-5 tokoh pembawa, H-6 taruhan per segmen 180 dtk, H-7 lompat-maju, H-8 premis tiap pergantian (§4.6), S-5 disiplin durasi + S-5e pengecualian kejelasan (§3.4), F-4 presisi tanggal tidak sirkular (§2), J-1 pola judul, V-1 kartu cocok gambar (§10), butir §7.1 dan §11 butir 15–18 terkait.

Perbaikan v2.5.0 (2026-12-13 malam, koreksi konsep + saringan Skipper atas pilot 1204 v3.7→v3.14): §5.3 ditulis ulang — dunia chaos circa range tahun, family utuh pre–event–post siapa–kenapa–efek, ironi wajib terang, signifikansi sempit (bencana tahun sama tanpa akibat ke cerita = buang), range judul boleh melebar demi keutuhan family, prolog menjual chaos dengan kejadian sebagai janji dan peristiwa judul sebagai penanda waktu bukan pusat, skor diukur parameter konsep bukan kelengkapan jendela, jangan menambah story demi skor, kandidat family disaring signifikansi + ironi, look-ahead hanya penutup family; cek §7.1 dan larangan §11 butir 19–20 ditambah. Aturan S1–S6 lama yang bertentangan (arc ≤5/≥70%, kilasan ≤15%, signifikansi longgar butir hidup-orang-banyak, durasi bebas tanpa saringan) DICABUT.

Penambahan v2.6.0 (2026-12-13 malam, format besar disetujui Skipper atas saran Opus + referensi Epic History): §5.3 ditambah susunan blok per babak (kunjungan family digabung, maks 3 per family), kronologi babak longgar dijaga label tahun, prolog menjual masalah tanpa membocorkan hasil, penutup keras, adegan orang biasa satu orang–satu tindakan–satu benda, dan pace episode 110–120 kata/menit termasuk jeda (jeda pindah 1,2 dtk, lima hening besar); cek §7.1 dan larangan §11 butir 21 ditambah. Sisi visualnya di map-timeline L18.

Penambahan v2.8.0 (2026-12-14, perintah Skipper sesudah naskah v3.19.7 Atlas Chronicles terkunci, skor Opus 8,5): protokol pendalaman §5.4 — audit tiap blok, Paket A/B, napas sebanding sisipan, loop Opus review–tambal–review sampai siap kunci, gerbang subtitle sinkron §7.5; cek §7.1 dan larangan §11 butir 26–30.

Perbaikan v2.7.3 (2026-12-14, review Opus naskah v3.19.4 §8/§11): audit sisipan wajib membaca ulang dua baris sebelum dan sesudah sisipan — cek kata ganti, penanda waktu, hasil yang bocor sebelum adegannya, dan kematian/kejadian yang diucapkan dua kali; situs ringkasan yang bersumber dari Wikipedia tidak dihitung sumber kedua independen (§11 butir 24–25).

Perbaikan v2.7.2 (2026-12-14, review Opus sampel+pendalaman §11; perintah Skipper perbaiki script dulu): F-5 siapa-melakukan-apa wajib dicocokkan ke kronik/sumber asli, bukan ringkasan saja (§2, §7.1, §11 butir 23).

Penandaan v2.7.1 (2026-12-14, review Opus 02:50 §9/§10.1): kontradiksi signifikansi lama (S3/S4, §3.1a) vs signifikansi sempit (§5.3) ditandai sebagai **keputusan Skipper terbuka** — tidak diputuskan di skill ini.

Penegasan v2.7.0 (2026-12-14, catatan Skipper pilot 1204): §5.3 dinamai konsep seri **Atlas Chronicles** (kondisi dunia pada potongan linimasa, peristiwa judul penanda waktu bukan pusat — pilot: bukan pusat Konstantinopel), pendalaman detail signifikan diperluas ke perang/perjalanan/pernikahan/diplomasi (bukan hanya perang), susunan 21 blok dalam 4 babak tahun ditegaskan sebagai bentuk pilot, dan durasi boleh naik bila napasnya terasa (tercatat, bukan padding); cek §7.1 dan larangan §11 butir 22 ditambah.

Perubahan prolog (2026-12-14, keputusan Skipper, sesudah v2.9.1): premis "tempat aman" dan uji "akibat bagi orang biasa" untuk prolog dibuang; diganti pembuka kekacauan dunia + satu ironi terang per family, ringkas (pilot ≤300 kata). Berkas: atlas-chronicles, atlas-contoh-emas §1, atlas-templat §1/§3, SKILL §5.3 butir 6.
