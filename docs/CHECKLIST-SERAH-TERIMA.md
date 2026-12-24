# Checklist Serah Terima Atlas Chronicle

Ditulis 2026-12-20 atas perintah Skipper; status diperbarui
2026-12-21 (lane B). Sumber: `docs/KEPUTUSAN-DAN-PERTIMBANGAN.md`
Bagian 8–9. **Cara membaca:** [x] = sudah selesai dengan bukti di
repo/keadaan kini; [ ] = belum selesai / menunggu serah terima,
vonis, atau perintah Skipper.
Tujuan: agent lain bisa (a) merender ulang episode 1204 identik dan
(b) melanjutkan episode berikutnya dengan pertimbangan yang sama.
Centang hanya dengan bukti, bukan klaim.
Isi paket per episode (wajib ada / perlu dicari / dibuat baru, cara
mencari dan mengolahnya) ada di `docs/CHECKLIST-DOKUMEN-PAKET.md`;
dokumen ini hanya soal penyerahannya antar-agent.

## A. Repo

- [x] Repo di-rename `redoctrine-video-skills` → `atlas-chronicle`
      (sesudah render final selesai; backup disegarkan dulu).
- [x] Remote repo bernama `atlas-chronicle` (rename selesai
      2026-12-21; backup `atlas-chronicles-backup` di-refresh
      terverifikasi); rujukan nama lama di dokumen aktif disesuaikan
      (nama lama hanya di riwayat/arsip).
- [x] Branch tepat 1 di remote (`main`, perapian vonis Skipper 2026-12-23;
      dulu tepat 3); tag arsip tetap sampai pilot terbit.
- [x] Basis render tercatat: Blok 1–10 `facc109`, Blok 11–21
      `285d65e`, prolog pakai ulang 1280 (alasan di dokumen Bagian 8).
- [x] Dokumen keputusan & pertimbangan masuk repo sebagai
      `docs/KEPUTUSAN-DAN-PERTIMBANGAN.md`, dirujuk dari skill
      atlas-chronicle-engine, story-and-shots, script-forge, checklist.
- [x] Skill repo tinggal 10 inti + 1 pendukung Atlas
      (footage-finder pendukung sejak 2026-12-21: penjaga lisensi +
      cek masa gambar asli, footage tidak wajib format Atlas):
      6 skill keluar dari repo
      (5 skill umum pindah ke custom-skills lalu dihapus dari repo:
      redoctrine-video, render-video, video-creator, video-analyzer,
      video-prompt-craft; duplikat atlas-chronicle-engine-muse
      dihapus), map-collage-events diarsipkan ke
      arsip/docs/map-collage-events/ (2026-12-21, aturan hidupnya
      diangkat ke story-and-shots), rujukan basi dibersihkan, README
      ditulis ulang (keputusan Skipper 2026-12-20).
- [x] Temuan PYTHONHASHSEED dibereskan: uji 2026-12-21 Blok 10
      war+region 4 seed piksel-identik; render final tanpa seed sah,
      skill dikoreksi; gate FAIL PYTHONHASHSEED dicabut, tinggal
      assert opsional determinisme (lihat §G).
- [x] Tidak ada mp4 belum rilis di repo publik; tidak ada kredensial
      di repo/file/chat.

## B. Paket aset terpisah (di luar repo)

- [ ] Pohon aset terakit render acuan `contact-sheet-1204/assets`
      (±206 MB) diserahkan — TANPA still penuh (keputusan Skipper
      2026-12-21: still tiap episode berbeda); cukup contoh still
      sebagai acuan gaya. Paket produksi/rar sudah keluar dari repo
      2026-12-21 (aman di backup + riwayat git); jangan mengandalkan
      rar di repo.
- [ ] Data peta base (base map, DEM/Terrarium, gaya dasar) boleh
      dilampirkan sebagai fondasi bersama antar-episode.
- [ ] Source map data wilayah negara/sejenisnya (batas, wash, label
      periode) DIBUAT BARU per episode/range tahun oleh agent
      penerima dari sumber acuan — tidak diwariskan dari 1204.
- [ ] VO final + BGM/SFX final beserta bukti lisensi per aset
      (manifest 18 aset + gate credits PASS sudah tercatat; file
      lisensi per aset belum terverifikasi satu per satu).
- [ ] Thumbnail ep1 v3 tanpa "First" (menggantikan E v7, 2026-12-21) (1204 besar) diserahkan.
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
- [x] Checklist perbaikan versi terakhir ikut (di repo).
- [ ] Ingatan percakapan terpilih hanya atas izin Skipper
      (MEMORY.md, memory/topics/pilot-1204-*, catatan harian);
      minimal dokumen pertimbangan + checklist + skill.
- [x] Kanonik per skill dinyatakan: 10 inti + 1 pendukung
      (footage-finder) di repo; 6 skill keluar
      (5 skill umum di custom-skills, sudah disinkronkan 2026-12-20,
      + duplikat atlas-chronicle-engine-muse dihapus);
      map-collage-events di arsip/docs/map-collage-events/.
- [ ] Angka ekonomi/metode lengkap (Metode v2, target, ambang
      pilot) ikut atau dinyatakan tidak diserahkan.

## D. Lingkungan render (reproduksi identik)

- [ ] Venv Pillow 12.2.0 (jangan Pillow sistem 10.2.0); ffmpeg/ffprobe.
- [ ] Final ep1 1280×720, ep2+ 1920×1080 (Skipper 2026-12-21
      "720p kurang tajam" / "Oke boleh kunci"), 30 fps tanpa
      QC_SCALE; tes/QC 960×540. Sebelum render ep2: skala layout
      1080 + contact sheet 1080 + ukur waktu satu blok tes.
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
- [ ] Acuan terkunci hanya dari manifest `tools/acuan-terkunci.json`
      (file+hash+ciri per level); `cek_aset_basi.py acuan
      --verifikasi-manifest` lolos; sheet ditarik tidak ditunjuk.
      Region map (nama baru panel variasi 19:48) + tactical target
      RGB = war 242,215,167; world fill olive diperkuat 19:50,
      outline sepia/label tetap.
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
- [x] Naskah 1258 terkunci v1.0 2026-12-21 15:47 WIB; produksi jalan tanpa menunggu retensi (perintah Skipper).
- [x] Episode 1 publik 2026-12-21 14:37 WIB https://youtu.be/WeT3wTQCRa0 atas perintah Skipper, sesudah Unlisted + cek hak cipta tanpa klaim.
- [ ] Tata bahasa naskah Skipper dari script-forge + dokumen
      pertimbangan Bagian 2.
- [ ] Akses penulis/review naskah (Opus) dan generate still tanpa
      API disiapkan; limit mingguan direncanakan.
- [ ] Tag versi 1 Atlas Chronicle dibuat sesudah pilot terbit.

## G. Gate FAIL — SELESAI dikeraskan 2026-12-21 (sebelum shot plan ep2)

Daftar kanonik antrean engine dulu di checklist perbaikan pilot 1204
bagian akhir ("Pembersihan sampah skill + aturan still ep2"); checklist
itu sudah selesai dan dihapus 2026-12-23 atas perintah Skipper. Semua antrean
engine di bawah SELESAI 2026-12-21 sesudah rakit final ep1
(uji tools/test_gate_ep2.py 33/33 PASS sesudah lane A penutup celah
lolos-diam-diam, preflight ep1 legacy warn),
sebelum shot plan episode 2, dengan uji negatif wajib per gate (kasus
sengaja melanggar harus FAIL, kasus sah harus lolos).

- [x] Selingan: ubah dulu gerbangnya agar mengizinkan selingan war
      beraksi cerita ≤3 dtk sesudah kontak selesai (episode 2) sebelum
      dikeraskan FAIL; selingan antarblok / shot statis ≥12 dtk tetap
      3–4 dtk.
- [x] Tutup lubang "still belum ada selalu warn": selingan tanpa still
      tidak boleh lolos sebagai warn saat gerbang selingan dikeraskan.
- [x] Lint alasan jeda antar-panel >90 dtk: field
      `alasan_jeda_still` wajib (`war-gerak-rutin` / `napas-sengaja`),
      FAIL ep2+ hanya bila alasan kosong; jeda antar-panel >45 dtk
      = peringatan (ambang 45, bukan 60).
- [x] Aturan panel still 860bd74 (vonis Skipper 2026-12-21 13:40:
      panel ep1 kurang banyak, ep2+ lebih banyak): panel terikat kata
      kunci VO (lag kata kunci ≤1 dtk), panel 560×315 dinamis,
      selingan war beraksi sesudah kontak maks 3 dtk, diagnosis
      frekuensi/%layar satu rumah di story-and-shots §"Aturan still
      episode 2+" (angka target usulan Kowalski, bukan gerbang);
      gate terkait dikeraskan lane A (33/33).
- [x] Panel terikat kata kunci VO: `panel_kata_kunci` +
      `panel_start_dtk` + `panel_kata_kunci_dtk` di data-shot;
      lag kata kunci >1 dtk = ERROR ep2+, belum terikat = peringatan.
- [x] Shield negara/pasukan FAIL (shield tokoh tanpa aksi perang/
      pasukan dan tidak melambangkan negara tidak sah).
- [x] Landscape war: cek keberadaan landscape + overlap pin/blok FAIL,
      overlap tag warn.
- [x] Still war `aksi_cerita`: field + enum wajib (tembok-jebol,
      kota-jatuh, pemimpin-tewas-tertangkap, pasukan-kabur,
      perjanjian-menyerah); gerak rutin tanpa still.
- [x] `qc_*` / cek masa FAIL; pemeriksa file `log-usage` ditulis dulu
      (belum ada skripnya), baru `log-usage --final` dikeraskan FAIL.
- [x] Subtitle + loudness sebagai gerbang rakit final: subtitle maks
      2 baris tepi-ke-tepi; loudness −16 LUFS ±0,5.
- [x] Deny-list label periode: perluas dan jadikan butir aturan
      aktif/gate (label anakronis FAIL), bukan hanya catatan revisi.
- [x] PYTHONHASHSEED: FAIL dicabut — uji 2026-12-21 Blok 10 war+region
      4 seed piksel-identik, render final tanpa seed sah; yang tinggal
      assert opsional determinisme, bukan gate FAIL.

## Belum terverifikasi (jangan diklaim beres)

- [x] Rar/paket produksi keluar dari repo 2026-12-21 (backup aman terverifikasi); kesamaan rar vs pohon aset tidak lagi relevan sebagai jalur serah terima.
- [ ] Hunk paralel EDGE_AA di block_engine.py belum commit — jangan sweep ke commit scoped; cek kanonik PASS belum tentu cocok commit sampai hunk itu divonis.
- [ ] Naskah repo identik naskah stage.
- [ ] Lisensi per aset VO/BGM/SFX satu per satu.
- [ ] Render ulang semua blok satu basis `285d65e`.
- [x] Versi script-forge repo vs custom-skills sama — selesai
      2026-12-21: v3.0.0 di repo (`skills/script-forge/VERSION`) dan
      entri custom-skills menunjuk symlink ke repo; dicek
      `tools/cek_skill_kanonik.py`.
- [x] Font river/sea presisi (Skipper 2026-12-22 22:12): sungai kandidat sepanjang busur dua sisi, segmen lurus, garis tidak memotong glyph, jarak glyph konstan, tabrakan poligon miring, area aman border, format "Nama R."; laut footprint teks+ombak wajib di air bila mask ada; ukuran font tetap. Config 24 blok + yaml, gate `label_river_sea_presisi` ERROR ep2+, renderer `tempat_label_sungai`/`tempat_label_laut`, acuan region2000-label-river-sea-presisi-20261222.png.
- [x] Revert river, sea disimpan (Skipper 2026-12-22 22:24): label sungai kembali anchor tengah busur lama (tempat_label_sungai dihapus), label laut presisi footprint di air tetap; config label_sea_presisi_terkunci model presisi-footprint-di-air-river-anchor-tengah-busur 24 blok + yaml, gate label_sea_presisi ERROR ep2+, acuan region2000-river-revert-sea-presisi-20261222.png.
- [x] Region inset world (Skipper 2026-12-22 22:24): inset region parent=world 272x154 pojok kanan atas jarak 32px, isi world B parchment olive + kotak merah wilayah + tab WORLD, border inset SAMA legend/subtitle plakat radius8 garis ganda sepia (inset tactical/war/micro disamakan), legend region di bawah inset 20px lebar tetap 272px persis inset, tinggi 100->112px ke bawah (koreksi Skipper 22:34 bukan sampingnya, 304 dibatalkan) tidak menutup shield; config region_inset_world_terkunci legend_lebar_px_1080p=272 legend_tinggi_px_1080p=112 24 blok + yaml, gate region_inset_world ERROR ep2+ menolak lebar 304/tinggi 100 lama, renderer frame_furniture REGION_LEGEND_TINGGI_ACUAN/legend_rect(level='region'), acuan region2000-inset-world-legend-tinggi112-20261222.png.
- [x] Judul atas region `Act {babak}. {Arc}: {Nama blok}` TERKUNCI Skipper 2026-12-22 22:41 (contoh Act 2. Baghdad: The Fall of Baghdad): plakat atas-kiri x88 y36 h64 font AlegreyaSC-Bold 34 min24, kanan maks x1528, scope region ep2+; renderer/config 24 blok/yaml/data-shot blok04/gate judul_atas_region/skill terpropagasi; acuan region2000-judul-atas-act2-baghdad-20261222.png. Integrasi render produksi penuh mengikuti integrasi furniture.
- [x] Tiga perubahan 22:49–22:53: judul atas region `Act {babak}. {Arc}: {Nama blok} ({tahun})` (Baghdad 1258, bukan 1293 — tanggal jujur), border ornamental referensi scroll acanthus + ornamen kunci tengah di CENTER atas digambar code, font legend/inset Alegreya sama subtitle size disesuaikan (legend Bold19/Medium18, tab inset Bold15, subtitle Regular24); gate judul_atas_region + font_legend_inset ERROR ep2+, acuan region2000-judul-center-ornamental-tahun-font-alegreya-20261222.png; label peta di zona judul center wajib keep-out produksi.
- [x] Border judul divider acanthus 23:02 (Skipper "Pakai ini saja"): ornamen simetris sepia-emas di atas teks seperti semula + bawah hanya garis lurus divider, tanpa border samping/panel persegi, CENTER atas y8 tinggi102px/1080p; aset ornamen sekali generate original `mapstyle/assets/divider-acanthus-sepia.png` (bukan salinan gambar referensi), renderer `draw_divider_title_panel`, model config `act-arc-blok-tahun-divider-acanthus-atas-garis-bawah-center`, gate judul_atas_region menolak model panel ornamental lama dan model divider atas-bawah lama; acuan border-judul-divider-atas-garis-bawah-20261222.png (judul saja, tanpa peta).
- [x] Lima level terkunci + tactical apply region (Skipper 2026-12-22 23:09): satu paket furniture world/region2000/tactical1000/war350/micro20 (micro 20 + blok pasukan skala 0,70, Skipper 2026-12-23 10:33/10:34 menggantikan micro10), world tanpa legend/inset, inset parent region=world tactical=region war=tactical micro=war, micro20 denah bukan terkunci; config lima_level_terkunci 24 blok + yaml, gate lima_level ERROR ep2+, acuan contact-sheet-lima-level-terkunci-20261222.png. Integrasi renderer produksi generatif/dot-block/border/inset asli belum selesai.
- [x] Koreksi sea wash masking selection (Skipper 2026-12-22 23:52-23:56, konsul Sonnet): fill paksa frame jadi/polygon pantai kira-kira/heuristik warna DILARANG produksi; sea wash world+region+tactical = layer `render_base` selection `~land` land mask asli sebelum garis pantai/paper_texture/label, pigmen (172,199,217) opacity 0,75 pooling pantai asli alpha darat 0; model `sea-wash-masking-selection-land-mask-base` config 24 blok+yaml, gate sea_region menolak model fill paksa lama, recolor dihapus. Aset world ep2 masih TODO dibangun dari land mask asli.
- [x] Wash kuat region+tactical TERKUNCI (Skipper 2026-12-23 20:55 "Oke kunci"): gradasi 16 px peak act 0,80/bg 0,55/vas 0,65/grey 0,44 fill tengah 0,24; aturan wash region+tactical jangan menyerupai parchment, wajib terbaca beda dari parchment base (cek mata per frame, gate preflight menolak peak/fill menyimpang, ambang piksel tidak dikarang); acuan manifest region/tactical wash-kuat-terkunci, frame lama ditarik.
- [ ] Empat perbaikan Opus 2026-12-23 00:01: world sea grading micro (212,195,163) tidak kebiruan; sea region/tactical masking selection land mask; bercak subtitle/legend = patch+harmonisasi frame final dilarang, render dari data + diff furniture 0; judul ornamen 58px aspek dijaga rect108. Integrasi render produksi dari data + frame contoh bersih masih terbuka.
- [x] Judul fade + tahun pojok (Skipper 2026-12-23 21:06 atas klip Blok 4): title hanya beberapa detik di awal blok lalu fade, tahun pojok kiri atas tetap tampil (war/micro kanan kompas). Angka tampil 3,0 dtk + fade 0,5 dtk = UJI belum kunci, bukan vonis Skipper. Propagasi: ATURAN-AKTIF baris Judul atas, SKILL §"Judul fade + tahun pojok", config 24 blok + yaml `tampil_awal_dtk_uji`/`fade_dtk_uji`/`tahun_pojok`, engine `ep2_frame.judul_alpha`/`draw_tahun_pojok` + `block_engine t_blok=t`, gate preflight `judul_atas_region`, registry `judul-fade-tahun-pojok`. Belum render produksi; vonis angka menunggu klip berikutnya.
- [x] Pop-up still tokoh penting (Skipper 2026-12-23 21:09-21:10, aturan/skill 21:19): kalimat aktif tokoh penting di shot peta = pop-up panel di atas peta, bukan fullscreen (fullscreen hanya Rel antarblok + selingan terkunci); tidak tutup subjek keras; QC review_kontinuitas saat generate. Propagasi ATURAN-AKTIF + story-and-shots §Aturan still episode 2+ + registry pop-up-still-tokoh-penting. Render produksi pop-up per blok menyusul paket render.
- [x] Movement war/micro terintegrasi (perintah Skipper 2026-12-23 21:35-21:36): `mapstyle/movement.py` + data `war.gerak` + gate `gerak` + `tools/test_movement.py`; aset terkunci tidak berubah, peta statis identik piksel.
- [ ] Movement Blok 4: vonis mata Skipper atas rute/ketukan B4-05/B4-06/B4-09/B4-10 (rute schematic, detik kata PERKIRAAN sampai `kata_ts` ada).
- [ ] Pra-tampil war/micro (aturan terkunci Skipper 2026-12-24 07:39): garnisun diam dan tidak melakukan kontak tidak ada bloknya; kontingen vassal disebut VO tampil beda warna berlabel asal; shot kontak menampilkan kontak; keluar castle hanya bila naskah menyebut keluar/menyerah/sortie; legend hanya pihak yang tampil. Gate `pasukan_beraksi` bersih sebelum frame ditunjukkan. Banjir/air: wash tak beraturan dari tanggul jebol menutupi kamp, bukan lingkaran/oval geometris; kamp di dalam air, label tanggul+kamp terbaca; gate `banjir_bentuk` bersih (Skipper 2026-12-24 08:02).
- [x] Pasukan hanya tampil bila beraksi (Skipper 2026-12-24 07:23-07:24): B4-05/B4-06 garnisun Abbasid diam dan tidak melakukan kontak dihapus + legend tanpa Abbasids; B4-06 kontingen Georgian/Armenian beda warna berlabel asal masuk bergerak; B4-09 kontak banjir (air+morph+rout pasukan lapangan); B4-10 rombongan khalifah keluar gerbang (bukan sortie). Gate preflight `pasukan_beraksi`, skill/ATURAN-AKTIF/registry `pasukan-beraksi-saja`. Asal Armenia + titik kamp/tanggul/gerbang [BELUM VERIFIED].
- [x] Rigging per model perang terpasang sebagai UJI (perintah Skipper 2026-12-23 21:38-21:42): 5 skill `skills/rigging-*`, `mapstyle/rigging.py`, kait `block_engine` + gate `gerak`, `tools/test_rigging.py`; aset terkunci tidak berubah.
- [ ] Rigging per model perang: vonis mata Skipper atas rasa gerak tiap model, nama terrain A-D, dan olak kapal (elemen baru). Belum ada shot Blok 4 yang memakainya; base laut generatif untuk naval belum ada; symlink custom-skills + daftar INTI `cek_skill_kanonik` menunggu kunci.
- [ ] Rig anti-kaku movement [UJI, BELUM KUNCI] (perintah Skipper 2026-12-23 21:38): terpasang di `mapstyle/movement.py` (`war.gerak.rig`, `pisah`, `desak`, `gelombang`, `regroup`, `gentar`), default mati dan identik gerak lama; data Blok 4 belum memakainya. Menunggu vonis mata Skipper atas `klip-bukti-rigging-movement-20261223.mp4`.
- [ ] Revisi frame-by-frame aturan uji (vonis Skipper 2026-12-24 08:52
      "oke lakukan"): redaksi di `skills/map-timeline/ATURAN-AKTIF.md`
      seksi "Revisi frame-by-frame"; registry `revisi-frame-by-frame-*`.
      70% dan 2 dtk = aturan uji; motif koin/tagihan DITUNDA. Belum lolos
      sebelum frame diam prolog divonis mata Skipper.
- [ ] Keputusan 24 Des gelombang 1 (ATURAN-AKTIF seksi "Gelombang 1 ep2",
      [G24-*]): X1–X3, hard cut bawaan, flow sheet = aturan uji belum
      vonis resmi (WARN); [G24-GATE] dijalankan sebelum tiap sheet/blok
      ditunjukkan; zoom 0,8 dtk belum tergambar. Status dan yang
      tertunda: `docs/KEPUTUSAN-DAN-PERTIMBANGAN.md` §"Keputusan 24 Des
      2026".

- [ ] Aturan uji gabungan sejak contact sheet prolog (Skipper
      2026-12-24 12:01–12:10, digabung 12:11; ATURAN-AKTIF butir 8
      gabungan, belum kunci final): (satu) isi bergiliran
      api–still–zoom in–zoom out, peta sama berturut WARN
      `beat_peta_sama`; 2 transisi pelan satu gerak kamera, durasi
      zoom ±3 dtk usulan belum kunci; 3 api titik dibesarkan berlabel,
      lain redup; 4 inset di atas still kurang oke, still bersih,
      inset hanya data sheet, WARN `beat_inset`; 5 still fullscreen
      penanda tempat didahului zoom lokasi, WARN
      `beat_still_tanpa_zoom_lokasi`; 6 data sheet boleh fullscreen
      ikut jumlah informasi, WARN `beat_data_sheet_kecil`.
      Redaksi terpakai sekarang: butir berikut.
- [ ] Aturan uji prolog Vox versi klasik (ATURAN UJI PROLOG, belum kunci final sampai klip bersuara divonis mata/telinga Skipper;
      ATURAN-AKTIF seksi "Aturan uji prolog"). Per beat, sebelum sheet
      atau klip ditunjukkan:
      - zoom di kata tempat, still di kata kejadian [UP-URUT];
      - still bersih [UP-STILL]; inset hanya data sheet dan terbaca di
        versi ponsel [UP-INSET];
      - api berlabel nama VO, lainnya redup [UP-API];
      - isi bergiliran, peta tidak sama dua beat berurutan [UP-GANTI];
      - satu gerak kamera, bingkai menyambung, base 3840 [UP-GERAK],
        [UP-TAJAM];
      - data sheet menurut jumlah informasi [UP-SHEET]; peta hanya bila
        beat berisi informasi ruang [UP-PETA];
      - tiap WARN preflight `beat_*` dan `siapkan_prolog.py --cek`
        diperbaiki atau diberi alasan tertulis;
      - aset tercatat asal-usulnya; tidak ada waktu yang ditebak.
      Sheet v5 22 beat sudah dibuat, vonis mata belum ada.
