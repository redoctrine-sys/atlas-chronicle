---
name: map-timeline
description: 'Produce a narrated world-map timeline documentary episode end to end — the condition of the whole world in one slice of the timeline (CK3/EU4-like: many rulers moving at once, some connected, some not; the title event is only a time marker, all windows equal) — from per-country event inventory and date verification through script, shot list, Helio VO, code-rendered map frames, assembly, and QC. Use when asked to make or continue a map-timeline episode in this format (Atlas Chronicle).'
---

> **BACA DULU: [`ATURAN-AKTIF.md`](ATURAN-AKTIF.md)**
> Panel data sheet variasi 3 terkunci (Skipper 2026-12-23 11:01): [`PANEL-DATA-SHEET.md`](PANEL-DATA-SHEET.md). — indeks ringkas
> aturan aktif episode 2+ per topik + daftar eksplisit hal yang sudah
> digantikan/dibatalkan. Badan berkas ini memuat lapisan riwayat yang
> sebagian sudah digantikan seksi lebih baru; bila konflik,
> `ATURAN-AKTIF.md` + config episode + gate menang atas lapisan
> riwayat di sini, dan kunci/vonis Skipper menang atas semuanya.
> Jangan menghidupkan aturan basi dari seksi lama tanpa cek indeks itu.

# Atlas Chronicle — map-timeline (skill inti)

> Rumah kanonik: repo atlas-chronicle `skills/map-timeline`. Keputusan & pertimbangan: `docs/KEPUTUSAN-DAN-PERTIMBANGAN.md`; serah terima: `docs/CHECKLIST-SERAH-TERIMA.md`.

**Revisi 2026-12-20 (v0.3.60) — KAPITALISASI RAIL + PANEL TIDAK MENUTUP SUBJEK KERAS (review Code separuh-1 F1/T1, perintah Skipper "Perbaiki F1 dan T1 dulu"):** (1) **Nama rail/sidebar dari nama pin DILARANG lewat title-case otomatis** (`str.title()` mengubah "ALEXIOS III'S CAMP" jadi "Alexios Iii'S Camp", "EMPIRE OF TREBIZOND" jadi "Empire Of Trebizond" = GAGAL). Kapitalisasi rail: angka Romawi tetap kapital semua (III, IV), possessive `'s` tetap kecil, kata fungsi (of, the, and, de, des, du, la, le, les, aux, von, van, al, dll) tetap kecil kecuali kata pertama — "Alexios III's Camp", "Empire of Trebizond", "La Roche-aux-Moines". Caption/config rail adalah teks karangan, tampil apa adanya. Implementasi kanonik: `mapstyle/panel_gate.rail_name` + tes episode penuh (Blok 1–21 tepat 3 entri berubah: B8-20, B9-06, B20-15). (2) **Panel still tidak boleh menutup subjek keras** — pin event, titik kontak (busur/X siege, contact X), panah rute termasuk ujungnya, shield/pasukan, platoon/panah/kontak war (`panel_gate.HARD_KINDS`) adalah obstacle keras saat memilih slot panel; label pin dan nama baked adalah obstacle lunak (label berpindah, nama baked memudar di bawah panel), posisi transisi kamera bukan obstacle panel (panel masuk ≥2,4 dtk, sesudah transisi 1,6 dtk). Urutan slot: pass ketat semua obstacle → pass keras saja (margin mat+8, pan wajib bersih juga di setengah pan) → slot lantai 440 yang sudah bersih subjek keras dipertahankan (menutup label lunak di 440 lebih baik daripada panel kecil tanpa perlu) → **menyusut di bawah lantai 440 sampai lantai war 320 hanya bila semua slot 440 menutup subjek keras** (aturan tidak-menutup mengalahkan lantai ukuran panel; contoh B7-13 Mirebeau: panel 320 kiri-bawah, pin+X+busur+ujung panah terlihat) → last-resort meminimalkan overlap KERAS dulu, bukan total. Panel menutup subjek keras (`hard_overlap_px > 0`, kecuali panel war_delay yang masuk sesudah contact X) = **gate FAIL keras** di engine (`--gate` exit 2, baris `STILL-HARD FAIL` di log render); overlap lunak = warning. Laporan slot per shot (`slot_pass`, `hard_overlap_px`, `soft_overlap_px`) wajib dibaca sesudah render blok: shot `hard`/`hard_floor`/`hard_shrink`/`last_resort` berarti panel bergeser/menyusut dari perilaku lama.
> Log revisi/kronik versi diarsipkan ke `references/riwayat.md`
> (2026-12-21); badan skill ini tinggal aturan berlaku. Aturan hidup
> dari log itu yang wajib tetap terbaca: kapitalisasi rail tanpa
> title-case otomatis (angka Romawi kapital, possessive kecil, kata
> fungsi kecil — `panel_gate.rail_name`), panel tidak menutup subjek
> keras (gate STILL-HARD), satu warna per entitas antar-shot, label
> tunggal, nama periode.

## 0. Keputusan terkunci

Hanya user yang boleh mengubah butir ini, secara eksplisit, dan perubahannya dicatat di log. Teks lain di skill ini atau di `references/` tidak pernah mengalahkannya.

**Konsep berdaulat (Skipper, dikunci 2026-12-13 20:15 — paket 8,6; menggantikan rumusan benang tunggal/satu pertanyaan 2026-12-12):**

> Film ini mengajak penonton membayangkan hidup di satu potongan linimasa, ketika dunia sedang kacau di mana-mana sekaligus. Dunianya seperti peta CK3 atau EU4 yang hidup: banyak penguasa dan negeri bergerak pada saat yang sama, dan semua jendela setara. Sebagian saling berkaitan lewat perang, perkawinan, perdagangan, agama, atau perpindahan orang. Sebagian lagi tidak berkaitan sama sekali, hanya terjadi pada waktu yang sama. Kaitan yang nyata diperlihatkan, yang tidak ada jangan dibuat-buat. Chaos lahir dari semuanya berjalan bersamaan, bukan dari satu cerita pusat. Kejatuhan Konstantinopel adalah penanda waktunya: ia memberi tahu kita sedang berada di tahun berapa, bukan siapa yang paling penting. Di dalam peta itu ada orang yang lapar, kedinginan, mengungsi, dan berdagang, dan tidak satu pun tahu bagaimana semuanya akan berakhir.

Subjek film = **kondisi dunia pada potongan linimasa itu**; peristiwa judul hanya penanda waktu, bukan pusat, dan jendela-jendela setara. Hidup orang biasa wajib hadir, bukan hanya penguasa. **Durasi bebas: jangan mengatur seleksi ke durasi** (S5). Aturan turunannya S1–S6 di L4/L5 (sumber: saduran Opus 2026-12-13 §4). Berlaku penuh mulai episode 1258; pilot 1204 memakai S3, S5, S6 (kilasan pilot ±16% VO diterima Skipper dalam paket 8,6) tanpa merombak arc lagi.

- **L1 Format:** landscape 16:9, **1280×720**, mp4, audio loudness satu pemilik angka di `assembly-and-delivery` (−16 LUFS ±0,5, TP ≤ −1,0); **subtitle wajib — burn-in TERKUNCI** (ep1 band subtitle 97 px bingkai v6.5; ep2+ subtitle A plakat perkamen font 24 terkunci 2026-12-22 21:17/21:35, lihat §Subtitle A; satu-satunya pengecualian: disembunyikan selama kartu kutipan kertas tampil, maks 2 kali, L27); SRT/VTT tetap dihasilkan sebagai berkas pendamping.
- **L2 Bahasa & register:** diputuskan **sebelum** naskah ditulis dan dicatat di header naskah. Bahasa tidak mengikat (EN/ID setara — keputusan terkunci Skipper). Pilot: narasi **Bahasa Inggris**, register **formal** (Skipper 2026-12-07; "mungkin formal" — masih bisa diubah sebelum naskah). **Narator terkunci per seri: Helio (Shortwave TTS).**
- **L3 Judul:** pola **"Dunia saat [event] ([rentang])"** — EN: **"The World When [event] ([range])"**. Judul membawa ketiganya sekaligus: dunianya (cakupan), eventnya (pengait), rentangnya (isi sebenarnya). Tahun jangkar di dalam judul mencegah salah sangka (mis. "runtuhnya Konstantinopel" di kepala kebanyakan orang itu 1453, bukan 1204). Pilot: **"The World When Constantinople Fell (1198–1215)"** (rentang dikunci Skipper 2026-12-13; sebelumnya 1198–1210). **Ditegaskan Skipper 2026-12-12 11:44:** range tahun + dunia adalah konsep channel dan **tidak dibuang dari judul** demi klik; tanpa tambahan pembeda ("to Christians" ditolak — judul sudah menjelaskan; 46 karakter muat utuh di ponsel). Hook ironis episode hidup di thumbnail/deskripsi, bukan menggantikan templat.
- **L4 Struktur episode = S1 + S2 + S6.** Satu potongan linimasa + rentangnya + panggung seluruh dunia; babak adalah pengelompokan rentang tahun dan penanda waktu, bukan tangga menuju satu pusat (ep1: 4 babak tahun; nama babak 1204 bukan pola wajib episode lain). Tidak ada penutup fast-forward atau what-if di luar rentang episode.
  - **S1. Arc terkait adalah tulang.** Jumlah arc dan porsi VO-nya diagnosis, bukan kuota: tidak ada maks arc/persen VO kaku; arc tulang ditentukan audit kelengkapan arc + signifikansi/ironi terang/hidup orang biasa (story-and-shots), dan porsi yang timpang hanya sinyal untuk memeriksa apakah arc lain terdesak, bukan gerbang. "Terkait" berarti arc itu berbagi orang, jabatan, perang, perkawinan, uang, atau agama dengan minimal satu arc lain, dengan sumber. **Kaitannya tidak harus ke peristiwa judul.** Arc yang mendominasi dinilai dari kekuatan ceritanya, bukan ditolak karena melewati persen tertentu.
  - **S2. Kartu arc sebelum naskah.** Isinya problem, titik balik, keadaan akhir, dan kaitan. Satu kotak kosong berarti arc itu hanya masuk timeline. Di luar rentang episode, maksimal satu kalimat pembuka dan satu penutup per arc.
  - **S6. Kunci konsep.** Sesudah kartu arc disetujui, konsultasi hanya boleh menilai fakta, kejelasan, dan bahasa. Perubahan konsep hanya dari Skipper. Tiap baris naskah wajib bertanda arc atau KILASAN; tanpa tanda berarti gagal gerbang.
- **L5 Seleksi event = S3 + S4 + S5 (mengikat).** Perubahan batas/panah di peta **bukan** syarat masuk: lapar, cuaca, penyakit, dan hidup orang biasa bisa masuk lewat S3(c) walau tidak mengubah peta (visualisasinya mengikuti aturan wash/pin/label yang berlaku, tidak diubah aturan ini). Daftar timeline memakai inventaris event penuh; event yang tidak dinarasikan tetap entri timeline tanpa narasi (pilot, keadaan 2026-12-10: direktori **197 event masuk** dari **68 negara/wilayah**).
  - **S3. Saringan signifikansi.** Event dinarasikan hanya bila memenuhi minimal satu: (a) mengubah nasib arc lain; (b) mengubah siapa yang berkuasa atas suatu wilayah; (c) mengubah hidup orang banyak, dengan sumber. **Keputusan sudah diambil: signifikansi + ironi terang + hidup orang biasa adalah ukuran seleksi (audit kelengkapan arc story-and-shots); (c) sah sebagai dasar masuk bila signifikan dan ironinya terang — bukan tertunda, dan bukan signifikansi sempit saja.** Terkenal, unik, atau "tahunnya sama" bukan alasan.
  - **S4. Kilasan tidak terkait.** Porsi dan panjang kilasan diagnosis, bukan kuota persen/kata/detik: kilasan tak terkait dosis kecil secukupnya untuk rasa chaos dunia, tetap wajib lolos S3 (signifikansi+ironi terang); kilasan yang membengkak jadi arc kedua atau menggeser tulang adalah sinyal diagnosis untuk memangkas/menata ulang, bukan pelanggaran angka. Jangan dua berturut-turut. Jangan mengarang kaitan.
  - **S5. Durasi mengikuti seleksi.** Dilarang menambah event untuk mengejar menit. Satu masuk, satu keluar. (Durasi bebas — jangan atur seleksi ke durasi; §6.)
- **L6 Doktrin fakta:** teknik boleh menyusun ulang fakta (termasuk urutan tayang demi arc/kronologi jendela), **tidak boleh mengubahnya**. Tanggal ditulis jujur; penemuan adalah proses, bukan tanggal tunggal — jangan memalsukan tanggal demi sumbu. "Sifat tokoh" ala CK3 (Kejam, Ambisius, dst.) adalah penilaian, bukan fakta — hanya boleh dengan atribusi sumber di layar. **Dialog yang dikarang dilarang** — balon dialog/monolog batin hanya untuk kutipan bersumber, dengan sitasi di layar. **Potret anakronistik wajib dilabeli** (mis. potret Temujin yang terkenal dibuat ±70 tahun kemudian, era Yuan). **Pilot: tidak ada karakter yang didesain** — tokoh tampil sebagai token/segel di peta + naskah sezaman yang dilabeli jelas. Ilustrasi hasil generate dilabeli **"AI generated"** di layar, tinggi tampak minimal 14 px @1280 (font 22 px); di bawah 14 px = GAGAL. UI "ala" CK3 dengan desain sendiri — bukan aset/ikon/font asli Paradox (risiko trade dress).
- **L7 Gambar event — naskah asli dulu:** cari naskah/gambar sejarah asli yang cocok dengan satu gaya terkunci §4 (Delacroix asli) (domain publik, terverifikasi secara sejarah) **SEBELUM** mempertimbangkan generate. Generated (Nano Banana) hanya bila tidak ada yang layak — dan **wajib sesuai fakta sejarah** (pakaian, arsitektur, benda, suasana sesuai periode/wilayah, dicek ke sumber; tanpa anakronisme). Footage **TIDAK wajib** — still (asli/generate) sudah cukup.
- **L8 Batas produksi:** maks **12 jam/video — DALAM REVISI** (episode pilot ±40 mnt, keputusan Skipper 21:03; anggaran baru menyusul sesudah naskah diperluas — JANGAN pakai angka baru sebelum dihitung); video ke-1 = uji produksi; **>batas jam/video atau kualitas gagal = berhenti dan hitung ulang** sebelum video ke-2. Kapasitas maks **4 video/bulan**; maks **10 video** sebelum bukti jalan monetisasi. Aturan stop di video ke-10: proyeksi jam tayang mencapai syarat YPP dalam ≤12 bulan **DAN** median views pilot ≥25% dari kebutuhan (untuk Sejarah EN: **≥20.833 views/video** pada jangkar RPM $3; dasar $5,50). Target: min **$1.000/bulan**. **Kapasitas DIREVISI Skipper 2026-12-12 11:32:** sesudah produksi + skill pertama jadi, **2 video/minggu (±8/bulan)** bisa — video pertama lambat karena membangun sistemnya. Ekonomi pada 8/bulan: kebutuhan 41.667 views/video (RPM lantai $3) atau 22.727 (dasar $5,50); median di ambang berhenti 20.833 × 8 × $5,50 ≈ $917/bulan. Aturan stop pilot tidak berubah. Anggaran video ke-2 maks 5 hari kerja (usulan Opus, disetujui Skipper 11:31). Batas terbit pilot **22 Des 2026**; bila meleset, kurangi polesan, bukan menambah alat.
- **L9 Tidak ada unggahan tanpa perintah.** Skill berhenti di paket review. Login, unggah, dan publikasi selalu tangan user.
- **L10 Verdict user mengalahkan metrik.** Bila angka dan penilaian mata/telinga user bertentangan, penilaian user berlaku dan dicatat sebagai **keputusan user**, bukan sebagai pengukuran.
- **L11 Log pemakaian selalu dicatat.** Setiap generate (gambar, suara, render) satu baris di `log-usage.md` proyek: alat, masukan, keluaran, angka terukur, kegagalan dan pengulangannya. Log yang hanya mencatat keberhasilan bukan log.
- **L12 Gaya peta v4 TERKUNCI (render v4 disetujui Skipper 2026-12-08).** Robinson, Cliopatria 134 polity bersih, Natural Earth + relief SR_50M; wash cat air darat hijau zaitun; laut = kertas tanpa warna; tanpa bingkai piano-key dan tanpa garis tepi globe tebal; wilayah event diwarnai bold berbeda (8 warna di `map-creator/references/data-peta.md` §3); border polity TIDAK tampil di peta dasar — hanya untuk polity event aktif + tetangga langsungnya; M1/M2 sembunyi default. Base dirender 3840×2160 untuk ruang zoom; output video tetap 1280×720 (L1). **Bukan bagian kunci (implementasi/usulan, boleh disetel tanpa mengubah L12):** nilai k per keadaan (aktif/lampau/masa depan), bobot tetangga, durasi fade, rumus mesin — lihat `map-creator/references/data-peta.md` §3 dan §8 (h).
- **L13 Layout TERKUNCI sebagai TAMPILAN — v6.5** (rel 160 px, keputusan Skipper 2026-12-10). Rel timeline KANAN **160 px** (x 1120–1280; area peta **1120×623**, pusat (560,311)), abu hangat (84,74,62) 80%, teks krem. **Header rail menampilkan rentang tahun blok + judul babak** (ep1: I DEBTS AND CRACKED THRONES, II THE MAP BREAKS, III WARS COME HOME, IV LAW ANSWERS KINGS, dari `data/babak-rail.json`) — ini penanda penonton yang sah di rail, **bukan kartu babak tersendiri di layar**: tidak ada shot/kartu babak tersendiri, babak hanya pengelompokan rentang tahun; ep2+ judul babak tampil menempel di selingan fullscreen jeda napas antar-babak/antar-blok bersama quote (story-and-shots §"Aturan still episode 2+"), ep1 tanpa tulisan babak di layar. Slot aktif varian D: kotak lurus x1123–1277 y543–589, isi kertas PAPER (246,239,222), teks INK (36,30,26), tanpa border, cincin node outline INK, bintang emas (245,190,50) bertepi (60,40,20) 2 px. Band subtitle ep1 97 px (38,30,22) solid, dua baris 22 px krem (ep2+ digantikan plakat perkamen A §Subtitle A); satu tanggal menonjol di kanan atas, kartu kiri atas hanya nama peristiwa bila belum tertulis di frame; legenda di bawah timeline bar (maks 3 baris, tanpa entri "Approx. border", simbol warna jenuh); font Alegreya + Alegreya Sans. Panel still posisi dinamis per shot; ukuran panel mengikuti `story-and-shots` §"Aturan still episode 2+" (ep1 560×315 dinamis; ep2+ uji panel besar di 1080p, ukuran final menunggu vonis mata; menyusut menghindari subjek keras, di war boleh di bawah lantai 440 sampai lebar 320 skala ep1). Angka rinci di §4 dan `format/v6.5.json` blok `rel`. Rel bergerak per langkah 44 px/400 ms ease-out cubic lalu diam; tanpa thumbnail (strip warna keluarga 4 px, L15); event masa depan disembunyikan.
- **L14 Kartu/SFX event:** aturan hidup kartu basi dikosongkan di shot montase/putar + SFX cue identik digabung ada di `story-and-shots` §"Aturan hidup dari map-collage-events"; lapisan kolase lama tidak dipakai lagi (arsip `arsip/docs/map-collage-events/`). L13 tetap berlaku untuk bingkai (rel, legenda bawah timeline bar, band subtitle, tanggal, font) dan angka layout.
- **L15 Strip rel berwarna keluarga (diputuskan Skipper 2026-12-09, R3).** Strip 4 px di sisi kiri tiap entri rel memakai warna KELUARGA event (`map-collage-events` K10/K12), bukan warna wilayah polity — menggantikan "strip warna wilayah 4 px" di L13/§4. Catatan: field shot plan lama `rel.warna_wilayah: W1–W7` harus diganti `rel.keluarga`; jangan pakai W1–W7 untuk shot baru (temuan review Opus shot plan v3.3, 2026-12-09). Warna keluarga (B2, diputuskan Skipper 2026-12-09, berlaku tanpa gate mockup): F = hijau Song (34,110,60), E = umber Kerait/Naiman (150,98,58). **Warna wilayah pihak yang berperang BUKAN warna keluarga: ketentuan warna family `map-collage-events` K10 digantikan L19 (warna per pihak, maks dua warna kuat/frame, Prancis vs Angevin wajib beda); warna family hanya untuk strip rel + tag/kepala family.**
- **L16 (rev. 2026-12-09):** Label wajib PER FRAME, bukan per naskah. Sebuah polity wajib berlabel di frame bila (a) ia ada di `polity_aktif` shot itu, atau (b) sebuah pointer/marker/tag/kartu yang tampil di frame itu menamainya atau berada di wilayahnya. Label base (polity event, baked) berlaku permanen; polity lain dilabel di **lapisan label dinamis** (tinta miring, halo krem, tinggi huruf kapital ≥ 13 px @1080p di semua zoom), fade-in bersama border/pointer, padam 0,5 dtk setelahnya. Polity tanpa poligon sendiri di snapshot 1204 dilabel lewat induk/overlay-nya (England → Angevin Empire; Latin Empire/Nicaea/Trebizond/Epirus → lapisan M1). Polity yang hanya disebut VO/kartu tanpa (a)/(b) TIDAK wajib berlabel. Gerbang: `cek_label_polity` dijalankan per shot.
  - **Tetap wajib (19):** ke-14 polity non-event aktif — Almohad Caliphate (2 shot), County of Champagne (9), County of Toulouse (16), Ghurid Dynasty (27), Holy Roman Empire (11; nama tampil boleh **HRE** bila ruang label sempit, L33(4) — jangan "Empire" saja), Khmer Empire (6), Kingdom of France (4), Kingdom of Hungary (5), Kingdom of Jerusalem (3), Papal States (4), Republic of Pisa (12), Republic of Venice (19), Second Bulgarian Empire (6), Western Xia (5) — ditambah Latin Empire, Nicaean Empire, Empire of Trebizond, dan Despotate of Epirus (marker Constantinople/Nicaea/Trebizond/Arta; overlay M1 saat ini hanya punya label "Byzantium partitioned"), ditambah Kingdom of Scotland (marker Norham → `kingdom-of-alba`, label bertuliskan "Scotland").
  - **Dibebaskan (7):** Abbasid Caliphate, Kingdom of Castile, Kingdom of Georgia, Kingdom of Poland, Kingdom of Sicily, Mongol Empire (belum berpoligon di 1204; stepa sudah tertutup zona Kerait/Naiman + tag), Kingdom of England (alias diarahkan ke Angevin Empire).
  - **Aturan tabrakan + penempatan untuk builder (rev. 2026-12-09, Opus review ulang shot plan, Berat 1 + B2):** label dinamis ditempatkan di centroid poligon yang terlihat (kota ibu kota bila centroid jatuh di luar). Tinggi huruf **44 px base** untuk **label wilayah panggang/baked** (bukan nama region dinamis 26 px §21.5) (em 13 px @720p, huruf kapital ≈ 14,2 px @1080p; 42 terlalu mepet). Bila kotaknya tumpang dengan label lain, geser 8 arah **maks 0,5× tinggi huruf** (0,25× lalu 0,5×, vektor satuan) dan **sesudah TIAP geser pusat label WAJIB tetap di dalam poligon polity itu** (point-in-polygon di ruang px base — geometri yang digambar; untuk empat polity M1 terhadap partisi overlay M1, bukan kota di poligon Byzantine). Bila tidak ada geser yang lolos → langsung leader line (titik jangkar di dalam poligon = ujung leader). Algoritma lama 1,5×/3× menggeser ±390 dari 425 entri keluar polity ("France" ke Selat Inggris) — jangan kembalikan.
  - **Penempatan gabungan (animatic 3 menit, 2026-12-09):** spec label dinamis untuk SEMUA polity dihitung BERSAMA dalam satu pass — tiap polity memakai satu spec konsisten di semua shot-nya. Penempatan per-shot terpisah membuat dua label yang anchor-nya berdekatan (France/Champagne) ditempatkan tanpa saling cek lalu menumpuk.
  - **Status TERTUNDA-RINTANGAN (DIPUTUSKAN Skipper 2026-12-09 20:49, usulan Opus §0):** label wajib yang tidak punya posisi lolos (tumpang dengan label lain/tag/kartu/rel/subtitle/tepi — rintangan ≥16 px — dan leader line pun tidak lolos) disembunyikan sementara dan dicatat TERTUNDA-RINTANGAN di `cek_label_polity` — BUKAN GAGAL.
  - **Gerbang label per (shot, polity) (rev. 2026-12-09, Berat 1):** `bangun_manifest_label.py` menulis `label_dinamis_detail.json` v2 dengan `shot_plan_sha256`; `cek_label_polity` (dengan `MC_LABEL_DINAMIS`) membaca detail itu dan GAGAL bila (1) hash plan beda (manifest basi sesudah plan dibangun ulang — bangun ulang manifest SESUDAH plan final), (2) pasangan (shot, polity) wajib tanpa entri, (3) ada entri tampil yang pusatnya di luar poligon (dihitung ulang independen, tidak percaya flag manifest), (4) font < 44 atau geser > 0,5× tinggi huruf. Daftar global `label_dinamis.json` = polity dengan ≥1 label TAMPIL. Cek tambahan `cek_alpha_label.py`: alpha>0 di lapisan label hanya di dalam `label_boxes.json` + margin halo (pengganti cek ≤2 LSB yang lolos sendiri karena lapisan dibuat dengan membalik rumus komposit).
  - **Gerbang/manifest label snapshot-aware + sebutan sambil lalu (2026-12-12 malam, izin Skipper; kasus S5 penerus, S7 Jerusalem, S8 Latin/Nicaea/Michael VIII).** PIP `cek_label_polity` memakai poligon snapshot tahun entri manifest (`snapshot` + `polity_geo`), bukan terkunci 1204: empat polity penerus (Latin/Nicaea/Trebizond/Epirus, poligon Cliopatria mulai 1206) baku snapshot 1206 dan label tampilnya (spec manual `label_tambahan` di plan) di-PIP nyata terhadap poligon 1206; `snapshot` eksplisit tanpa poligon di tahun itu = GAGAL. Entri wajib penerus tetap sembunyi B4 sampai plan menyatakan label tampil lewat `label_tambahan` (pasangan itu tidak diduplikat entri tersembunyi; entri ganda (shot, polity) = GAGAL). Label tokoh (`jenis: tokoh`, mis. "Michael VIII, emperor of Nicaea") wajib `snapshot` + `polity_geo` eksplisit (poligon wash shot-nya, mis. Byzantine Empire 1279) dan tidak memenuhi kewajiban L16 polity mana pun. Slug mongol-empire di-PIP hanya bila `snapshot` eksplisit distempel (1206/1241/1258/1279 per jendela wash). Pengecualian sebutan sambil lalu (wash dipersempit): pasangan wajib tampil:false lolos hanya bila plan `label_override[polity].tampil_false_shot` mendeklarasikan shot itu + alasan memuat frasa "sebutan sambil lalu" + polity bukan `polity_aktif`/wash k>0 shot itu + sebutan hanya dari VO/subtitle (bukan kartu/rel/marker); deklarasi yang syaratnya gagal = GAGAL eksplisit. Uji negatif wajib tertangkap: penerus snapshot 1204, jangkar di luar poligon 1206, tokoh tanpa snapshot/polity_geo, sambil lalu tanpa deklarasi/polity_aktif/wash/disebut kartu.
  - **Aturan jendela label dinamis (gabungan S1+S2; butir 4 DISETUJUI Skipper 2026-12-12 08:32).** Halo pudar S1 (`_pudar`: alpha = jarak frame ke frame tersembunyi terdekat ÷ 15) dinilai per frame dari vektor alpha, bukan sampel 1 dtk. (1) Frame 0<α<0,5 hanya dihitung transisi bila berada di tanjakan pudar ≤15 frame. (2) Penyebab ditelusuri di frame alpha-0 pemicu tanjakan, bukan di frame tanjakan; panel/kliping/kartu/lembar fakta/tepi = alasan sah, tag/leader/label lain = tanpa alasan sah; kamera tenang diambil dari `CAM_KEYS` builder, bukan selisih piksel. (3) Ujung nol tanjakan harus beralasan sah, atau jatuh saat kamera bergerak (toleransi ≤15 frame sesudah kamera tenang). (4) Label boleh kembali tampil, **atau berlanjut ke keadaan tersembunyi yang sah — termasuk tertutup lembar fakta/panel** (butir 4, keputusan Skipper; kasus penentu "Venice" S2 f2487). (5) Total rentang α<0,5 tanpa alasan sah maks 30 frame. (6) Alpha 0 tanpa alasan sah di jendela kamera tenang selalu GAGAL. (7) Alpha diperiksa di semua frame jendela tahan. Uji negatif wajib GAGAL: α=0,27 selama 60 frame tenang; tersembunyi tag >1,0 dtk saat kamera bergerak; α=0 selama 31 frame tanpa alasan sah; tanjakan yang tidak pernah kembali penuh tanpa alasan sah. Gerbang: `cek_label_dinamis_tampil.py` (map-collage-events §7 gerbang (b)). Kasus lolos terukur 2026-12-12: Champagne S1 f4707, Ayyubid S1 f3188, Venice S2 f769 (ujung nol f762 tertutup lembar fakta, kamera bergerak s.d. 25,66 dtk) + f2487, France S2 f4292 — semuanya tanjakan menuju/dari tertutup lembar fakta.
  - **Pengecualian geser label LOLOS-PENGECUALIAN (Opus review v10, 2026-12-12).** Geser jangkar label dinamis >0,5× tinggi huruf boleh LOLOS-PENGECUALIAN di `cek_label_polity` bila TIGA syarat terpenuhi sekaligus: (a) kotak label di centroid tertutup panel/kliping/kartu atau menyentuh tepi di semua frame kamera tenang (CAM_KEYS) jendela tampil label itu (frame bebas saat kamera bergerak dicatat, bukan pembatal); (b) jangkar berada di wash polity-nya sendiri; (c) kotak label tidak menyentuh wash polity lain. Tanpa leader. Kasus: Ayyubid S1 SH015–SH024, geser 123,6 px (centroid tertutup panel SH015–SH021 + kliping SH022–SH024; jangkar titik-di-wash Syria; satu-satunya wash aktif). Uji negatif wajib GAGAL: centroid bebas tetapi label digeser; jangkar di luar wash. Pengecualian tidak berlaku diam-diam — gerbang mencetak LOLOS-PENGECUALIAN + bukti ketiga syarat; bila bukti tidak bisa diverifikasi (builder/env tidak tersedia), tetap GAGAL.
  - **Tag lokasi tidak boleh hilang sampai akhir masa hidupnya di balik kliping (perbaikan CHAMPA segmen-03 v1, 2026-12-12, builder sha `96a874e4…`).** Kotak tag yang SEPENUHNYA di dalam occluder tetap bukan veto keras (tag tertutup utuh bukan tumpang sebagian), tetapi pengecualian itu tidak gratis: kandidat yang tertutup penuh pada konteks tenang berfase kliping AKTUAL dan tidak tampak lagi pada konteks tenang sesudahnya kena penalti skor 100 per konteks akhir, jauh di atas selisih skor arah maksimum 24 — kandidat yang tetap tampak selalu menang atas preferensi arah; kandidat hilang-sampai-akhir hanya fallback bila tidak ada kandidat tampak yang lolos. Tertutup sementara lalu tampak lagi tidak dipenalti (Venice S2 tertutup kliping ev_016 lalu tampak lagi ev_017; memindahkannya justru menutup label Hungary), tertutup panel penuh tidak dipenalti, dan geometri kliping hipotetis `_klip_geometri` tidak dipenalti (dapat menyatakan tertutup padahal frame aktual tampak). Konteks tepat di `t_out` bukan bukti tampak lagi (batas masa hidup, bukan frame penonton). Kasus penentu: CHAMPA L(-24,54) skor arah 12 mengalahkan A(0,-70) skor 24 yang lolos semua konteks, lalu tag hilang utuh di balik kliping SH022–SH024 (`cek_leader` 43/48); sesudah penalti A(0,-70) terpilih, `cek_leader` S3 48/48, offset S1/S2 dan frame probe di luar jendela CHAMPA tidak berubah. Catatan: label Khmer tersembunyi SH021–SH023 BUKAN karena leader tag CHAMPA (tegak pendek, chord inti 0,0 px terukur) melainkan leader horizontal lembar fakta→marker memotong inti label centroid-sejajar-marker (chord 70,9 px; KoJ 101,2 px) — atribusi penyebab lama dikoreksi di perbaikan S3 v2 di bawah.
  - **Perbaikan S3 v2 (review Opus asli v1 (B), 2026-12-12, builder sha `aecb8f17…`).** (1) **Pudar narasi `mt.pudar`**: bila VO menyatakan nama memudar ("the name Champa simply fades"), tag lokasi + label baked + wash + border polity itu memudar bersama mulai kata pemicu (proporsi kata dalam WAV, durasi 1,8 dtk, cosine), marker tetap; `cek_leader` mengukur alpha tag sebelum (>=200/255) / tengah (0,05-0,95) / sesudah (<0,05) dan mencatat LOLOS-PENGECUALIAN-PUDAR — tag yang tidak memudar tetap GAGAL. (2) **Penyebab label Khmer/KoJ tersembunyi = leader horizontal lembar fakta→marker** memotong inti label yang centroid-nya sejajar marker (Khmer chord 70,9 px, KoJ 101,2 px; leader tag CHAMPA tegak chord 0 — atribusi lama ke leader tag SALAH, dikoreksi). Perbaikan: `label_override` spec_x/spec_y + leader_line di data event (alasan wajib), diteruskan plan builder ke manifest; `tampil_false_shot` untuk shot yang VO-nya tidak menyebut polity itu. Spec harus bebas kotak kliping fase kliping DAN kotak tag panel yang sama (Khmer y=1010 utuh di dalam kliping SH023; x=2900 menutup kandidat tag CHAMPA). (3) **`label_tambahan`**: polity berlabel baked yang labelnya disembunyikan S1 padahal VO menyebutnya (Khwarezmid SH019-SH020; keputusan "tidak di-highlight" hanya menghapus wash, bukan nama) mendapat label dinamis spec di utara kotak baked + leader, tanpa wash. (4) **Jepit tepi kamera semua zoom**: `panel_out` dan pusat `shotmove` wajib `_jepit_tepi` di semua zoom, bukan hanya zoom dunia — **kecuali shot ber-panel yang memakai bantalan kertas §21** (kamera bingkai ulang tanpa `_jepit_tepi`, bantalan parchment LOLOS, hitam tetap GAGAL) — pusat keluar base 3840 meninggalkan strip hitam tepi peta (Champa 30-33 px). Gerbang baru `cek_peta_tanpa_hitam.py`: strip tepi area peta >=4 kolom/baris >=80% nyaris hitam = GAGAL, uji negatif sintetis wajib tertangkap. (5) **Kandidat tag jauh lapis kedua** (`_LOCTAG_CANDS_JAUH`, termasuk dy -6/-14/-22) hanya dicoba bila 20 kandidat baku semua gagal ATAU kandidat baku terbaik hilang tertutup kliping sampai akhir masa hidup (BUGIA: baku satu-satunya L(-24,8) tertutup kliping SH008-SH011, leader tergambar tanpa tag, `cek_leader` GAGAL 7; jauh R(24,-6) lolos). Offset baku yang lolos dan tampak tidak berubah. Debug alasan kandidat: `MC_DEBUG_LOCTAG=1` mencetak kotak/penabrak/voronoi/leader per kandidat. (6) **Gerbang nama VO tampak** `cek_nama_vo_tampak.py`: `nama_wajib_baris` di data event -> `mt.nama_wajib`; nama yang disebut VO wajib tampil alpha>=0,5 minimal 60 frame di shot-nya (dinamis/tag; `sebelum_pudar` untuk tag pudar). `cek_label_polity` berbasis plan TIDAK cukup. (7) Gerbang label dinamis + tertunda-rintangan + leader + dua gerbang baru wajib jalan pada plan SEBELUM render, bukan hanya sesudah.
  - **Label dinamis tidak boleh menumpang bintang jangkar (review Opus S3 v2, 2026-12-12).** Kotak label dinamis aktif tidak boleh menumpang lingkaran bintang jangkar Konstantinopel (r=18 px layar): label KoJ spec (2380,620) menempel bintang SH013-SH015 dan menyembunyikan label baked Byzantine Empire + Khwarezmid Empire (label dinamis menutup label peta yang ditumpangnya) — Konstantinopel terbaca "Kingdom of Jerusalem". Gerbang `cek_label_tumpang_jangkar.py` (sampel tengah+akhir tiap shot, uji negatif sintetis, mencetak daftar label baked yang tertutup label dinamis) wajib jalan sebelum render. Spec label override wajib dicek terhadap bintang jangkar dan label baked yang akan disembunyikannya, bukan hanya keterlihatan label itu sendiri; `tampil_false_shot` untuk shot yang VO-nya tidak menyebut polity itu.
  - **Label M1 TETAP SEMBUNYI (Opus B4, 2026-12-09)** sampai overlay M1 dirender dengan partisi per polity (overlay saat ini hanya berlabel "Byzantium partitioned"): entri manifest `tampil:false` + `tertunda`; gerbang melaporkannya sebagai TERTUNDA (bukan berlabel) dan tidak gagal kecuali `MC_M1_KETAT=1`. Posisi final dari geometri overlay M1 — bukan kota di poligon Byzantine.
  - **Prolog wash arc + panel still (v0.3.47, menggantikan prolog polos 2026-12-09; render v3 dinilai bagus Skipper).** Prolog memakai wash arc terkait + pin + label kertas sobek warna wash + panel still posisi dinamis per baris pemicu (ukuran panel mengikuti `story-and-shots` §"Aturan still episode 2+" (ep1 560×315 dinamis; ep2+ uji panel besar di 1080p, ukuran final menunggu vonis mata; menyusut menghindari subjek keras, di war boleh di bawah lantai 440 sampai lebar 320 skala ep1)), tanpa bendera/perisai/panah. Wash arc menunjukkan wilayah yang sedang dibahas, bukan klaim polity subjek tunggal. Lint builder: panah/bendera/perisai di prolog = GAGAL.
  - **Leader tag harus menyentuh dot DAN tag (cacat Skipper f1650, 2026-12-09; ditempel 2026-12-09).** Garis putus-putus penuntun tag: (1) ujung dot = TITIK TAMPIL cakram (setelah geser B3 pin berdekatan), di tepi cakram — BUKAN titik benar yang digeser, BUKAN pusat; (2) ujung tag = titik terdekat pada kotak TAMPAK tag (alpha ≥ 200), BUKAN batas gambar — gambar tag membawa bantalan transparan bayangan 14–22 px, menjepit ke batas gambar membuat garis berhenti melayang di luar kertas; (3) bila jarak tepi-ke-tepi < 3 px, leader tidak digambar (sudah menempel); (4) dua ujung diberi tutup bulat tinta supaya dash yang jatuh di celah tetap tersambung. Gerbang wajib: `scripts/cek_leader.py` (ukur dari PIKSEL frame: jarak leader → jejak tag dan → jejak dot ≤ 2 px, per keluarga, beberapa frame prolog); jalankan sebelum render penuh, bersama lint/cek_proyeksi/cek_label_polity.
  - **TERTUNDA — menunggu keputusan Skipper (jangan ditempel sebagai aturan sebelum ia menjawab):** **ukuran label base vs dinamis (Opus C3):** label base "Southern Song"/"Great Jin" ±6–7 px @720p lebih kecil dari label dinamis 44 — menyentuh render L12; bukti `bukti-c3-ukuran-label-base-vs-dinamis.png`; JANGAN ubah ukuran label base sebelum Skipper memutuskan. Terbuka (catatan v5): leader tag D (Egypt) melintas di balik tag B (Constantinople) di prolog Z1 — menyentuh dot dan tag, tetapi tertutup sebagian; perlu keputusan tata letak.
  - **Urutan lapis mesin (B3, review Opus revisi Song v2 2026-12-09, diputuskan Skipper 2026-12-09):** tanpa-label → wash/border → pin/anchor/leader → label → tag/panel/rel. Lapisan label (termasuk label dinamis) digambar DI ATAS pin/anchor/leader dan DI BAWAH tag/panel/rel; render script mengeluarkan `peta-dunia-1204-label-v4.png` (RGBA, hanya label + halo) agar kompositnya sama dengan `event-v4` (selisih maks ≤ 2 LSB).

- **L17 Standar mutu: menggairahkan untuk ditonton (Skipper 2026-12-12 11:46).** "Aku cukup dengan video yang menggairahkan untuk ditonton" — kegairahan menonton adalah bar mutu episode, mengalahkan minimalisme dan kelengkapan katalog. Ukuran pasar dibaca dari data retensi pilot; ukuran produksi adalah apakah penonton tidak bisa berhenti. Vonis mata/telinga Skipper atas tontonan utuh dengan suara adalah penutupnya (L10).
- **L18 Format besar (disetujui Skipper 2026-12-13 malam atas saran Opus + referensi Epic History; mengamandemen L13/L14 sejauh butir ini).** Sumber: saduran Opus 2026-12-13 malam. Yang tidak diambil dari referensi: foto/film arsip, bendera berkibar 3D, relief cokelat, durasi 2 jam — still Delacroix, glyph/segel family, dan peta v4 tetap.
  - **Motion peta diperkaya — sebab-akibat diceritakan di peta, bukan hanya panel.** (1) **Panah rute tumbuh** dari asal ke tujuan mengikuti narasi (armada, mars pasukan, utusan, pengungsian); panah selesai tumbuh sebelum/bersamaan pukulan barisnya, bukan sesudahnya. (2) **Warna wilayah merambat bertahap** mengikuti urutan perubahan wilayah (kota demi kota, wilayah demi wilayah), bukan wash menyala seketika satu poligon; tetap tunduk aturan wash dipersempit (§3.7): subjek k=1, lawan 0,45, sisanya padam, maks 2 aktif + 2 lampau, label **menonjol/aktif** maks 5 nama wilayah per frame (label latar kecil pudar di frame region L33(4) tidak dihitung di batas ini). (3) **Pin/ikon bergerak** di sepanjang rute untuk utusan dan pengungsi — glyph/segel family + pin jangkar yang sudah dirancang, bukan ikon bendera pasukan. **[Pasukan mengikuti L33(2)–(3) v0.3.47: region/taktis tanpa blok, perisai berlogo + panah/cincin/X; pertempuran blok volume bergerak + panah maks 2/pihak.]** (4) **Kamera pan/zoom adalah transisi family, menggantikan cut**: peta tidak pernah hilang; pindah family = kamera bergerak dari wilayah lama ke wilayah baru (zoom out ke dunia/regional hanya untuk pindah benua/jauh, lalu zoom in dan bertahan di skala region selama arc; skala kota hanya untuk jangkar arc). Aturan gerak jauh target 1,0/menit batas atas 1,5/menit tetap; **tingkat zoom dipilih per event menurut 5 level ep2+ (4 level L33(1) ep1/riwayat; micro resmi 2026-12-22)** (bukan Z2 default/tiga tingkat §4). Cut keras hemat, hanya untuk selingan fullscreen dan kartu kutipan/hening; tidak ada shot/kartu babak tersendiri (ep2+ judul babak hanya menempel di selingan jeda napas, bukan kartu tersendiri). (5) **Tahun berjalan di pojok kanan atas selalu tampil** (±40 px, Alegreya krem) sebagai jangkar waktu utama selama arc; saat waktu cerita mundur, angka tahun **berputar** (animasi putar/roll ke tahun tujuan) bersama penanda mundur terucap (H-8) dan tag `kilas_balik` rel — ketiganya sejalan, salah satu tanpa yang lain = FAIL di G3.
  - **Peta adalah panggung utama; rel tetap penuh selama arc (v0.3.47, menggantikan rel menyusut).** Fullscreen still hanya selingan singkat di dalam shot (butir berikutnya), bukan fase adegan besar; rel v6.5 penuh di kanan dan band subtitle tetap. Panel Delacroix **melayang di atas peta** yang tetap hidup di belakangnya (±1/2 lebar, border sepia radius 10 v6.5, Ken Burns pelan; potret tokoh sempit hanya bila tokohnya jangkar arc), dengan **caption bar nama+tahun yang konsisten**: satu baris di bawah panel, selalu di posisi yang sama, isinya nama peristiwa/tokoh + tahun — tidak mendobel subtitle dan tidak mendobel kartu fakta.
  - **Selingan fullscreen.** Still fullscreen adalah selingan 3–4 dtk di dalam shot, hanya pada perpindahan antarblok dan shot statis ≥12 dtk tanpa perpindahan pasukan/lokasi; ep2+ sebagian shot war beraksi cerita sesudah kontak selesai boleh selingan maks 3 dtk (tembok jebol, kota jatuh, pemimpin tewas/tertangkap, pasukan kabur, perjanjian/menyerah), tidak menutupi kontak yang sedang berlangsung/pasukan/panah. Tidak ada kuota adegan besar per episode dan tidak ada durasi fullscreen panjang; di luar selingan itu tidak ada fullscreen. Rel dan subtitle tetap terlihat selama selingan; cukup tempat, tahun, dan label AI. Still orang biasa setinggi mata dan dekat: 1–3 orang, satu benda, wajah anonim (aturan wajah §5 tetap).
  - **Pace dan jeda.** Pace **episode terukur 2,397 kata/dtk basis kata naskah terkunci ÷ total durasi episode termasuk jeda** (dasar hitung beda dari 2,241 kata/dtk basis teks_tts ÷ durasi bicara saja di §VO; detik = kata ÷ 2,4 sebelum VO ada; bukan speed TTS — Helio speed 92 tetap, turun ke 88 hanya untuk ±12 baris pukulan; melambatkan semua VO dilarang). Jeda antarbaris dalam blok 0,4–0,6 dtk; **jeda pindah 1,2 dtk tanpa VO di tiap pindah blok/family: kamera bergerak dulu, suara menyusul**; [NAPAS] 2,5 dtk; **lima hening besar 4 dtk tanpa musik** sesudah pukulan terbesar (pilot, mengikuti naskah/plan terkunci: **V080·3, Y1, NB3, OB5, A4** — daftar lama V080/V096/V170/V207 dicabut), musik berhenti total sebelum pukulan dan masuk lagi di blok berikutnya. Panel biasa 7–9 dtk. Subtitle maks dua baris dan tidak memotong frasa (§4).
  - **Kunjungan family digabung, maks 3 per family.** Susunan blok per babak (script-forge §5.3): family dikunjungi dalam blok utuh yang panjang, bukan potongan pendek berulang — pilot 21 blok/4 babak; jalur terberat maks 4 kunjungan hanya bila ia tulang babak, family lain 1–2. **Kronologi babak longgar dijaga label tahun**: di dalam babak urutan boleh longgar demi keutuhan family, asal tahun pojok + label tahun di peta selalu benar dan lompatan mundur ditandai (butir motion (5)); tanggal tidak pernah dipalsukan demi kerapian (L6). **Kartu kembali family**: tiap family muncul lagi, still terakhirnya tampil 1,2 dtk dengan teks tempat + waktu (mis. "CONSTANTINOPLE · JUNE 1203") sebelum still baru masuk; satu wajah visual per family — satu warna, satu benda, satu motif bunyi 1–2 dtk **[warna digantikan L19: warna pihak, bukan family; motif bunyi per family dicabut, digantikan musik per babak + lonceng Innocent L25]**. Ambience satu bunyi per tempat.

- **L19 Warna per pihak, bukan per family (saduran lanjutan 2026-12-13; menggantikan warna family K10 sejauh butir ini).** Wash, warna wilayah yang merambat (L18), panah rute, dan blok pasukan (L33(2); dulu cakram L26) memakai warna **pihak** yang bertindak/berperang, bukan warna family-nya. **Dua pihak yang berperang/berhadapan dalam frame yang sama tidak boleh sewarna atau nyaris sewarna** — warna yang merambat di atas warna yang sama (kasus pilot: Prancis dan Angevin sama-sama biru, sehingga perebutan Normandia tidak terbaca) = GAGAL QC/plan. **Maks dua warna kuat per frame** (selaras batas wash dipersempit §3.7: subjek k=1, lawan 0,45, sisanya padam); pihak ketiga cukup label + border (kanvas dunia; di regional/taktis pihak ketiga tetap terwarna redup 0,20 latar, L33(0)) atau wash redup, bukan warna kuat ketiga — dua belas warna sekaligus hanya jadi pelangi. Warna family tetap hanya di strip rel (L15) dan tag/kepala family. **Wajib pilot: Kingdom of France vs Angevin Empire beda warna kuat** sebelum animasi Normandia dikerjakan; pasangan seframe lain wajib dicek dan dipisah bila sewarna sebelum plan dikunci: Ghurid–Khwarezm, Song–Jin, Latin–Nicaea–Bulgaria, Mongol–Naiman. Palet pihak dicatat di `format/v<versi>.json` episode; tiap pihak subjek tetap wajib mask + warna + label (§4), dan daftar 8 warna event §4 bukan daftar tertutup. **Digantikan:** ketentuan `map-collage-events` K10 yang menetapkan warna wilayah mengikuti family dan mencatat Prancis–Angevin sewarna sebagai keterbatasan yang tidak boleh diubah — keterbatasan itu dicabut oleh aturan ini; "satu warna per family" pada kartu kembali L18 dibaca sebagai warna pihak dominan family itu, tunduk aturan dua pihak ini.
- **L20 Buku utang di peta (saduran lanjutan 2026-12-13).** Utang/kewajiban uang yang menjadi benang arc ditampilkan sebagai **buku utang**: satu sobekan kertas kecil di peta yang **muncul hanya saat nilai atau status utangnya berubah**, lalu hilang sesudah terbaca — bukan penghitung permanen, dan bukan penghitung kekuatan pasukan. Teksnya singkat (status, bukan kalimat); **angka wajib bersumber** lembar fakta dan lolos audit teks layar (§3.5) — angka tanpa sumber dilarang tampil (pilot: sisa 34.000 jangan ditampilkan sebelum sumbernya dicatat, karena angka itu tidak ada di naskah). Sobekan tidak mengulang subtitle kata-per-kata (L23) dan tidak menutupi wash/label pihak yang sedang dibahas. Pilot, urutan tampilnya: PF08 "85,000 MARKS"; PF09b·2 "MORE THAN HALF PAID. THE REST OWED."; PF14 "OFFERED: 200,000"; V041 "ABOUT HALF RAISED"; V097a "VENICE: PAID" — satu benang yang melintasi blok 1, 3, 6, dan 8 tanpa menambah kata VO.
- **L21 Pin belum selesai / cliffhanger pin (saduran lanjutan 2026-12-13).** Arc yang belum selesai ditandai **pin tujuan yang tetap menyala sesudah bloknya ditutup**, tanpa menambah kalimat "but soon…" karangan. Pin itu menyala lagi tiap arc-nya disentuh kembali, dan padam hanya saat arc terselesaikan — atau tetap menyala di akhir episode bila memang sengaja digantung. Ini **pengecualian atas reset marker lampau per bab (§4)**: pin belum selesai tidak ikut reset, tetapi tetap satu pin kecil, bukan wash wilayah. Pilot: **pin Yerusalem** menyala di P12, muncul lagi di NB1, V098, dan IN1, dan masih menyala sesudah "The pope's legate said no"; **pin Kuchlug** lari ke barat di V113 dan muncul lagi di KW2. **Denyut tujuan:** di akhir [NAPAS]/jeda pindah, tempat berikutnya berdenyut **0,5 dtk sebelum kamera bergerak**, hanya pada **6–8 perpindahan terpilih** per episode yang dicatat di shot plan — bukan tiap perpindahan; bila cincin denyut event tujuan (§4) sudah dijadwalkan pada perpindahan itu, denyut itu yang dipakai, jangan dua denyut bertumpuk.
- **L22 Kartu nama tokoh + satu benda, wajah anonim (saduran lanjutan 2026-12-13).** Tokoh kunci dikenali dari **nama + peran + satu benda**, bukan wajah: **kartu nama tampil 3 dtk pada kemunculan pertama**, sesudahnya cukup benda kecil/tokennya saat ia kembali. Wajah tetap anonim (§5: tokoh bernama dari belakang/jauh/siluet; kartu tanpa potret wajah) dan ini bukan karakter yang didesain (L6). Satu benda konsisten per tokoh sepanjang episode, dicatat di shot plan/ledger; benda digambar sebagai skema/prop kode, bukan replika artefak — larangan replika segel/koin/manuskrip §5 tetap berlaku (segel tanpa glif/desain yang terbaca). Daftar tokoh berkartu dikunci di plan sebelum produksi; pilot **8 tokoh**: Innocent III — segel kepausan; Dandolo — haluan galai; John — kantong pajak; Philip — menara kastel; Temujin — busur; Al-Adil — gerbang benteng Kairo; Muhammad dari Ghor — helm perang; Muhammad dari Khwarezm — mahkota. Dua Muhammad itu paling membutuhkan kartu karena bertemu di blok 13. Di blok 1 kartu nama hanya untuk Innocent dan Dandolo (L24).
- **L23 Label: satu nama, satu tanggal per frame + tipografi wilayah/kota/laut (saduran lanjutan 2026-12-13).** Per frame hanya **satu nama peristiwa dan satu tanggal yang menonjol**: kartu kiri atas memuat nama peristiwa; caption panel hanya memuat tokoh/tempat yang **belum tertulis** di frame itu; tahun cukup di pojok (L18). Ticker, rel, caption, dan subtitle tidak mengulang nama + tanggal yang sama berkali-kali dalam satu frame (kasus pilot: "Gaillard Falls" tiga kali dan Maret 1204 empat kali dalam satu frame, lalu subtitle mengulanginya lagi) = GAGAL audit teks layar. Ini aturan penghilangan dobel teks menonjol, **bukan** pencabutan L16: label polity wajib per frame dan batas maks 5 nama wilayah **menonjol/aktif** per frame (L18; label latar kecil pudar regional L33(4) di luar hitungan) tetap berlaku — label wilayah bukan nama peristiwa kedua. Label polity tidak boleh menempel pada polity lain (kasus pilot: label "France" pada Angevin Empire). **Tipografi:** wilayah = Alegreya kapital renggang mengikuti bentuk wilayah; kota = Alegreya Sans kecil; laut = miring; huruf mesin tik hanya untuk tanggal dan dokumen. **Nama pihak yang bertikai tidak boleh bersentuhan/bertumpuk:** kotak label dua pihak yang berhadapan wajib berjarak; bila tidak muat, geser/leader line mengikuti L16 atau sembunyikan label pihak yang tidak sedang dibahas — jangan menempelkan keduanya.
- **L24 Prolog janji visual: dunia menutup satu per satu (saduran lanjutan 2026-12-13).** Prolog menyatakan janjinya lewat gambar, bukan hanya VO: peta dunia utuh dan hangat dengan satu titik kecil "you"; **tiap tempat yang disebut menyala, lalu menggelap dan tetap gelap, satu per satu**; titik itu tiba di tempat penanda waktu yang satu-satunya masih terang; tahun berputar ke tahun jangkar, lalu cahayanya padam; sesudahnya semua tempat menyala kembali bersamaan. **Perubahan pertama harus terlihat sebelum detik ke-5.** Panel still prolog per baris pemicu tanpa kuota 3 (v0.3.47), dan di blok 1 kartu nama hanya untuk Innocent dan Dandolo (L22). Ini **lapisan cahaya janji, bukan wash subjek**: wash arc prolog (v0.3.47) tetap tidak mengklaim polity subjek tunggal — cahaya janji tidak mengklaim polity mana pun sebagai subjek event, dan selesai (padam/menyala bersamaan) sebelum blok 1 berjalan. Pilot: P01 peta utuh + titik "you"; P02–P07 tempat menyala lalu menggelap satu per satu; P08 titik tiba di Konstantinopel, satu-satunya yang masih terang; P09 tahun berputar 1200 → 1204 lalu cahayanya padam; P11 semua tempat menyala kembali bersamaan.
- **L25 Musik per babak + lonceng Innocent (saduran lanjutan 2026-12-13; menggantikan motif per family L18).** Musik disusun **per babak**, bukan per family: tiap babak satu arah bunyi yang berubah antar babak, dan rencana musik yang masih berjangkar naskah usang wajib disusun ulang mengikuti babak/blok naskah terkunci sebelum mix (pilot: jangkar v3.5 dengan blok WHAT-IF yang sudah tidak ada tidak boleh dipakai). Pilot: Babak I tegang dan tipis; Babak II paling berat; Babak III berdenyut maju; Babak IV makin kosong. **Satu motif bunyi per family (L18) dicabut dan digantikan aturan ini** — dua belas motif tidak akan diingat penonton; ambience satu bunyi per tempat dan lima hening besar (L18) tetap, musik berhenti total sebelum hening. Bunyi "slap" cukup untuk panel pertama tiap blok, bukan tiap panel. **Lonceng Innocent:** satu bunyi lonceng yang sama mengikat kemunculan Innocent/kepausan melintasi blok — pilot berbunyi di PF02, V196, dan IN2, dan dentangnya terpotong di F2·2 dan E3·2; dicatat di `sfx_cues.json`. Episode lain maks satu bunyi penanda tokoh/lembaga semacam itu, ditetapkan di shot plan; jangan menambah motif tokoh lain yang menyainginya.
- **L26 Pertempuran tiga ketuk (saduran lanjutan 2026-12-13).** Pertempuran yang memenuhi kriteria kebutuhan+durasi naskah perang (v0.3.41; **tidak ada kuota maksimal, maks 4 dicabut Skipper 2026-12-15**) ditampilkan di peta dalam **tiga ketuk, 4–6 dtk**: pasukan **mendekat → bertemu → satu pihak pecah/mundur**. **[Bahasa simbol digantikan L33(2)–(3)/(9): blok-blok volume datar (1 blok = 1 kompi relatif) + perisai leader opsi C datar + nama menempel, panah maks 2/pihak tumbuh sebelum blok lalu memudar saat ✕, tanpa wash wilayah, border putus-putus, terrain ditonjolkan, ✕ merah tanpa border/halo putih hanya saat kontak — bukan cakram cat air.]** Warna blok = warna pihak (L19), sehingga dua pihak yang bertemu tidak pernah sewarna. Pilot: Tarain (peta yang sama dua kali, pertama kalah lalu menang); Andkhud (dua musuh datang dari barat dan timur); Adrianople (pasukan Latin maju, lalu pecah); Bouvines (tekanan dari utara dan selatan, keduanya gagal). Pertempuran lain cukup tanda ✕ yang sudah ada (§4 legenda Battle). Posisi/gerak yang tidak bersumber wajib berteks "schematic" — jangan presisi palsu, dan angka pasukan kronik yang diperdebatkan tidak ditampilkan sebagai penghitung. Ini bukan peta taktik penuh.
- **L27 Kartu kutipan kertas maks 2 (saduran lanjutan 2026-12-13; menggantikan larangan varian kartu kutipan §4/§8 sejauh butir ini).** Maks **2 kartu kutipan per episode**, berbentuk **sobekan dokumen/kertas** — bukan kartu hitam. Hanya kutipan bersumber dengan atribusi di layar (L6); kutipan yang atribusinya ditulis belakangan wajib diberi keterangan itu di kartu. Pilot: V210 "Kill them all. God will know his own." wajib berketerangan "attributed, written later"; MC3 "shameful, unjust, void forever" sebagai surat kepausan. Selama kartu tampil, **subtitle disembunyikan supaya teksnya tidak dobel** — pengecualian terbatas atas subtitle burn-in L1, hanya selama kartu itu tampil (maks 2 kali); subtitle kembali sesudahnya dan SRT pendamping tetap utuh. Di luar dua kartu ini mode `kutipan` panel (§4) tetap berlaku dan kartu kutipan hitam tetap ditolak.

- **L28 GATE WARNA PETA — tidak ada warna tanpa sumber + status; gagal = render ditahan (perintah Skipper 2026-12-13 malam).** Sebelum render uji/film apa pun, tiap polity/wilayah berwarna di frame wajib masuk **tabel gate** dengan: (1) **sumber batas** (dataset/poligon + tahun snapshot, atau garis skematis yang dinyatakan skematis — jangan presisi palsu); (2) **status penguasaan pada tanggal frame**: *milik langsung* (penguasa pihak itu sendiri memegang gelar + administrasi), *vasal* (penguasa setempat lain mengakui overlordship pihak itu), atau *sengketa/beralih* (klaim tumpang tindih, regency, pemberontakan, sedang jatuh); (3) **perlakuan visual** yang membedakan ketiganya: milik langsung = wash solid warna pihak; vasal = warna pihak sama dengan **opacity turun, tanpa arsir** (v0.3.45) (dan label wilayahnya sendiri); sengketa/beralih = arsir/opacity turun atau netral, **tidak pernah solid seolah milik langsung**; bukan pihak = netral/redup, bukan warna kuat pihak mana pun. Poligon agregat (mis. "Angevin Empire" Cliopatria) **tidak cukup** sebagai bukti status sub-wilayahnya: sub-wilayah yang statusnya beda dari agregat wajib mask sendiri (skematis bila perlu, dicatat) atau warnanya diturunkan. **Cek piksel wajib, hasilnya angka di laporan:** wash tiap pihak dipotong ke mask pihak ∩ daratan pantai acuan (px wash di luar mask/darat = 0); tumpang tindih antar mask pihak yang berhadapan = 0 px (kecuali muka rambatan skematis yang dinyatakan); titik sampel tiap wilayah berwarna jatuh di mask yang diklaim; pulau/wilayah lepas yang statusnya beda (mis. Channel Islands, Siprus) dicek titiknya satu-satu. **Daftar wilayah meragukan** (status/batas tidak pasti) wajib ditulis dan **diputuskan sebelum render** — keputusan boleh "arsir + label", "netral", atau "buang fragmen", tapi tidak boleh dibiarkan solid tanpa keputusan. **Frame uji mata diperiksa satu-satu** (bukan hanya lembar kontak): tiap wilayah berwarna di frame dicocokkan ke tabel gate; warna yang tidak ada di tabel = gagal. **Gagal gate = render ditahan**: laporkan gagal + wilayah penyebabnya, perbaiki mask/warna, cek ulang; jangan menyiapkan render di atas gate yang gagal dan jangan menurunkan gagal jadi catatan QC. Tabel gate + hasil cek piksel disimpan bersama laporan peta episode itu. **Monoton antar-frame (review Opus tahap 2, 2026-12-13 — bug kantong timur laut Normandia biru→merah→biru lolos karena gate lama hanya cek per frame + titik kota):** wilayah yang sudah berganti warna **tidak boleh kembali** ke warna pihak sebelumnya tanpa peristiwa bersumber yang memang merebutnya kembali (peristiwa + sumbernya tertulis di tabel gate/shot plan); ceknya **seluruh mask**, bukan titik sampel: untuk tiap pasangan frame/langkah berurutan dalam satu rambatan, mask warna baru langkah berikutnya wajib **memuat seluruh** mask langkah sebelumnya (langkah berikutnya ⊇ sebelumnya; px yang hilang = 0), dan sebaliknya mask pihak yang kehilangan wilayah tidak boleh membesar lagi di langkah berikutnya tanpa peristiwa bersumber. Angka px hilang per pasangan langkah wajib di laporan gate; **px hilang > 0 tanpa peristiwa bersumber = gagal gate, render ditahan.** Rambatan wilayah jatuh digambar menyebar radial dari pin kota yang jatuh (muka rambat busur berpusat pin, terpotong mask), bukan strip/pita lurus; pin kota berubah warna pihak sesudah kotanya jatuh. **Gate rute laut piksel (vonis mata Skipper atas uji 90 detik, 2026-12-14):** garis/panah rute laut wajib tetap di laut — cek piksel jalur yang benar-benar digambar (poliline sesudah smoothing, sampel tiap ≤5 px kanvas) terhadap mask darat pantai acuan; **sampel di darat = 0**, kecuali dalam radius titik pelabuhan ujung yang dinyatakan (px kanvas + km di laporan). Angka sampel total/darat wajib di laporan gate; >0 = gagal, rute digeser ke laut (waypoint lepas pantai/garis tengah selat), bukan digambar menembus darat. Smoothing garis tidak boleh memotong sudut ke darat — yang dicek geometri akhir yang digambar.

- **L29 SIMBOL KOTA, TOKEN, PANJI HERALDIK, KAMERA HIDUP (vonis mata Skipper uji 90 detik + saduran HistoryMarche final sesudah review Opus HistoryMarche, 2026-12-14 — mengalahkan plan; koreksi klaim analisis: cincin referensi krem tipis ±58 px diam 3–4 dtk bukan denyut 0,8 dtk, token/kamera referensi pernah hampir diam ±10 dtk, peta referensi pernah hilang lewat topeng sobek, panah krem juga di peta strategis, "wilayah mengikuti token" adalah ide kita bukan terbukti di referensi).** Aturan final: **(1) Skala dulu:** simbol hanya terbaca bila peta cukup dekat — kota aktif berjarak cukup untuk cincin+pelat tanpa tabrakan (uji Normandia: kanvas Seine–Normandia frame akhir 400–440 km, Rouen–Gaillard 90–100 px @1280; frame 1.500 km = 27 px pasti bertabrakan, jangan perbesar kanvas lama jadi buram, render kanvas region dekat sendiri). **(2) Satu tempat aktif penuh pada satu waktu:** cincin krem tepi gelap mengembang sekali saat nama disebut, menyala ±3 dtk, lalu meredup jadi pin biasa; pelat nama muncul ≤0,3 dtk dari kata VO (timestamp kata wajib bila ada; taksiran kata + jeda klausa terukur dinyatakan taksiran, bukan lolos terukur); ikon kota ≥40 px @1280 (kastel/jangkar pelabuhan/menara kota), pin ≥24 px. Sungai/jalan penghubung menyala menuju kota sebelum cincinnya (Seine Paris→Gaillard→Rouen). **(3) Urutan sebab-akibat jatuhnya kota:** token tiba → cincin → pin berganti warna pihak → warna wilayah menyebar radial monoton (L28) SESUDAH token tiba; token tidak menumpuk menutupi pin tujuan (berhenti di tepi cincin/kepungan). **[Digantikan L33(2)–(3): pasukan regional = region/taktis tanpa blok, perisai berlogo pihak event; gerak = panah/garis berwarna tumbuh satu siluet kepala menyambung; armada tidak melaju dan tidak dirantai ikon kapal — panah/garis saja, logo kapal yang tampil = cog layar persegi.]** Garis rute laut tetap termask laut (gate piksel L28 termasuk tebal garis + logo cog bila tampil, pengecualian pelabuhan/selat tertulis). Jalur token ≥180 px @1280; bila kurang, perbesar peta atau pakai kepungan. **(4) Tokoh = panji heraldik** (perisai/lili/segel pihak + pelat nama di tiang pin), BUKAN potret/siluet wajah **[tampilan per skala mengikuti L33(2)–(3) v0.3.47: region/taktis perisai berlogo tanpa blok; pertempuran perisai opsi C datar + nama menempel di sisi perisai; label tokoh tanpa garis penunjuk]**; lokasi tokoh pada tanggal adegan wajib bersumber (panji John di Rouen Jun 1204 dibuang: John meninggalkan Normandia Des 1203). **(5) Tanggal satu saja di kanan atas** (mis. "Mar 1204"), tidak dobel kiri-kanan, tidak mundur tanpa penanda, cocok posisi token (armada berangkat Apr 1203 → tiba Jun 1203). **(6) Kamera mengikuti aksi** push/pan/zoom nyata antar-beat; transisi region zoom-out kanvas lebar → zoom-in, bukan crossfade diam. **Gate motion (angka wajib laporan, dicek frame kunci + tabrakan simbol SEBELUM render MP4): (a) tempat disebut VO tanpa simbol ≤0,3 dtk = GAGAL; (b) rute laut menyentuh darat >0 = GAGAL; (c) tiap adegan peta wajib perubahan yang bisa disebut satu kalimat ("pasukan mengepung Gaillard") — denyut/geser kamera pelan tidak dihitung, jendela 3 dtk tanpa perubahan bermakna = GAGAL; (d) ikon <40 px / pin <24 px @1280 = GAGAL; (e) pelat/pin/label aktif bertumpuk = GAGAL (cek tabrakan kotak simbol berangka); (f) titik penting rute tertutup subtitle/tepi = GAGAL; (g) tanggal mundur/tidak cocok token = GAGAL; (h) tokoh tanpa sumber lokasi-tanggal = GAGAL; (i) warna menyebar sebelum token tiba = GAGAL; (j) jalur token <180 px tanpa kepungan/skala baru = GAGAL.** Urutan kerja: frame kunci → cek tabrakan simbol → klip pendek senyap (kepungan/armada/jatuh kota) → baru render MP4. Uji mata Skipper ponsel mengalahkan angka (L10): sekali tonton bisa menunjuk kota aktif tanpa mencari.

- **L30 SADURAN LIMA GAMBAR REFERENSI — UJI 2c, TIGA SAJA (perintah Skipper 2026-12-14; sumber review Opus gambar referensi 2026-12-14, yang mengalahkan catatan referensi gambar Skipper bila keduanya berbeda). Status: ATURAN UJI, belum terbukti di frame kunci.** L28 dan L29 tetap berlaku penuh; L30 hanya menambah. Saduran lain tidak boleh ikut masuk 2c: bila semua masuk bersamaan, tidak ketahuan mana yang menolong. Gambar referensi hanya acuan tata visual; piksel, ikon, tekstur, teks, dan fakta geografinya tidak dipakai. Semua ukuran px di bawah @1280 dan berasal dari perkiraan mata **[T]**, dikunci atau diubah sesudah frame kunci.
  - **(1) Panah/pita pasukan darat (bahasa gerak L33(2)–(3)): panah arah taper 5→8 px, kepala 34×28 px satu siluet menyambung, outline tipis; pangkal tipis dan memudar, bukan lebar di pangkal.** Warna pihak (L19), bertepi **krem lalu tinta** supaya terbaca di wilayah sewarna (biru di atas biru: Évreux/Vexin). Tumbuh 1,5–2,5 dtk, kepala berhenti 8–12 px sebelum cincin, lalu memudar sebelum pita berikutnya. Satu pita = satu peristiwa. Dalam adegan berpita, pakai token **atau** kepala panah, jangan keduanya; kepala pita yang tiba dihitung sebagai "token tiba" untuk urutan warna L29(3). Jalur <180 px = tanpa pita, pakai kepungan (L29(j)): Falaise–Caen terlalu pendek. Rute yang tidak bersumber rinci dicatat skematis; Gaillard→Falaise lewat dekat Argentan karena Argentan jatuh lebih dulu. Sungai diredupkan sebelum pita yang menabraknya tumbuh. Armada **tanpa pita**: garis/panah berwarna tumbuh saja; kapal tidak melaju/dirantai, logo yang tampil cog (L33(3)).
  - **(2) Garis halus untuk rute DAN Seine.** Tanpa sudut patah terlihat. Seine digambar dari data sungai bersumber, bukan 20 titik manual; garis patah tidak boleh hanya dilebarkan karena patahannya makin jelas. Menghaluskan bukan perbaikan bocor darat: kurva (mis. Catmull-Rom) dapat melebar keluar dari titik aslinya. Rute laut yang bocor diberi jalur baru lebih jauh dari pantai (Zara: menjauhi tumit Italia), dan gate L28 dihitung **sesudah** penghalusan dengan bentuk setebal garis + ikon kapal.
  - **(3) Setengah lingkar kepungan menghadap kastel.** **[Simbolnya mengikuti L33 per skala + shield dua opsi: pertempuran blok volume datar + perisai mengikuti pasukan beraksi; region/taktis shield hanya negara di ibu kota saja atau pasukan mengikuti, + panah/cincin/X, tanpa blok pasukan; shield tokoh tanpa aksi perang/pasukan tidak sah.]** Formasi **mengarah ke kastel/kota**, bukan kotak polos. Setengah lingkar ditaruh di sisi yang jauh dari kota tetangga (Gaillard: sisi jauh dari Rouen, jaraknya hanya ±95 px). Formasi menutup sebagai satu gerakan. Kastel yang dikepung paling menonjol; kota lain hanya pin kecil.
  - **Pembagian adegan 2c:** V078 tanpa pita, formasi menutup di Gaillard · V106 kepungan sudah terpasang, lalu kastel jatuh · Senyap satu pita Gaillard→dekat Argentan→Falaise, lalu kepungan singkat di Caen · V107 satu pita Caen→Rouen, lalu Rouen menyerah.
  - **Urutan kerja 2c:** bereskan cacat wajib 2b (sorotan V078, Zara terpotong, Évreux/Vexin, tanggal, gate tabrakan) → Seine halus + jalur armada → kepungan Gaillard → pita ke Falaise, lalu ke Rouen → ganti ikon Rouen yang mirip tombol "home" (perbaikan hierarki, bukan saduran keempat) → frame kunci → tiga klip senyap → MP4.
  - **DITUNDA (alasan):** bintang bentrokan — Gaillard sudah punya cincin, ikon, pelat, panji, dan bendera; diuji terpisah sesudah 2c lolos · inset orientasi — zoom 760→430 km sudah memberi orientasi; diuji terpisah sesudah 2c lolos · keluarga ikon bangunan lengkap — untuk 2c cukup ikon Rouen · busur hubungan dan mahkota — tunggu ada adegannya · kartu tokoh ber-leader-line — tiang panji saja sudah mencoret ikon · glyph gunung/hutan/tebing — mengubah peta v4 yang terkunci dan nilainya kecil di Normandia; **peta v4 tetap terkunci, menunggu keputusan Skipper**.
  - **DIBUANG (alasan):** kapal perisai — bentuknya sama dengan panji Philip; pakai 3 kapal lama yang lebih besar, bukan 6 · nama kota berwarna pihak — kontras lemah di pelat gelap, dan pin sudah berganti warna · segel wilayah, figur kecil, titik emas — terlalu banyak jenis simbol · tanggal di sepanjang panah — cukup satu tanggal (L29(5)).
  - **Koreksi klaim analisis (jangan disalin ke kode/skill):** panah Tannenberg *bukan* lebar di pangkal lalu menyempit — kebanyakan tipis dan memudar di pangkal, menebal ke kepala; hanya panah besar 2nd Army yang jelas lebar di pangkal · gambar 4 diragukan sebagai peta cetak ("Allenstein" tertulis di dua tempat): tiru bentuknya, jangan faktanya · arah hadap blok Quebec *tidak* terbaca tanpa panah, persegi panjang tidak punya depan-belakang; yang terbaca hanya garis barisannya · data tutupan lahan modern bukan hutan tahun 1204; tanpa sumber sejarah itu dekorasi · kurva halus tidak menyelesaikan rute, bisa menambah bocor darat · kelima gambar tidak menjawab rute Zara; jawabannya jalur baru + gate.
  - **Gate frame kunci (tambahan L29; tiap gerakan dicek awal, tengah, tiba, dan sesudah warna berubah):** GAGAL bila (k) ada sudut patah pada Seine/rute; (l) pita hilang di wilayah sewarna, atau menutup nama; (m) ada kelompok kepungan yang tidak mengarah ke kastel; (n) kepungan/pita menyentuh kota tetangga; (o) lebih dari satu tempat aktif, pelat kota, panji, atau gerakan bersamaan; (p) pita, formasi, atau elemen lain tidak ikut gate tabrakan (minimal 2 frame per detik); (q) pada lebar 360 px orang yang belum tahu ceritanya tidak bisa menunjuk siapa bergerak ke mana dalam 2 dtk; (r) versi abu-abu tidak terbaca; (s) nama Caen tampil <3 dtk. Kanvas 2c (3.840 px untuk 1.100 km) hanya tajam sampai frame ±370 km; lebih dekat dari itu render kanvas baru.

- **L31 SIMBOL TIDAK BERARTI GANDA + KETERBACAAN PONSEL (perintah Skipper 2026-12-14; sumber review Opus terrain/simbol/legenda 2026-12-14, yang mengalahkan catatan terrain/simbol/legenda bila keduanya berbeda). Status: ATURAN UJI, belum terbukti di frame kunci.** L12, L13, L28, L29, dan L30 tetap berlaku penuh dan menang bila berbeda. L31 tidak menambah elemen baru ke uji 2c, hanya menjaga elemen yang sudah ada. Ukuran @1280, angka **[T]** dikunci sesudah uji ponsel.
  - **(1) Satu bentuk + warna = satu arti.** Bintang emas sudah berarti **ibu kota** (L13, §4) dan pertempuran sudah berarti **✕ merah** (§4, L26), jadi pertempuran tidak boleh memakai bintang emas. Garis terakota sudah berarti rute armada (L29), jadi hubungan lain tidak boleh memakai garis terakota.
  - **(2) Ikon mengikuti peran tempat di adegan itu.** Kastel = benteng yang disebut atau dikepung; menara = kota; jangkar = pelabuhan tempat armada berangkat atau tiba. Tempat yang tidak aktif kembali menjadi pin (≥24 px, L29), bukan ikon kecil. Ikon aktif: lantai 40 px (L29), target 44–56 px **[T]**.
  - **(3) Tanda pertempuran hanya untuk pertempuran yang dinarasikan.** Kota yang menyerah atau jatuh hampir tanpa tempur (Rouen, Caen) tidak diberi tanda pertempuran. Kepungan tanpa kontak yang dinarasikan bukan pertempuran: Gaillard cukup dengan formasi kepungan; ✕ L33(3) hanya muncul saat blok benar-benar bertemu/menyentuh sasaran dalam pertempuran yang dinarasikan.
  - **(4) Batas penanda pada satu tempat aktif.** Cincin + ikon + pelat dihitung satu paket; di atasnya maks dua penanda lain: satu blok pasukan/perisai leader dan satu panah/formasi (bahasa simbol L33, bukan panji/pita lama). Pelat memuat nama saja, tanggal tetap satu di kanan atas (L29(5)).
  - **(5) Urutan mengalah bila ruang sempit:** tempat aktif > panah/blok yang bergerak > label wilayah wajib (L16) > pin pasif > sungai > wash. Yang lebih rendah digeser atau disembunyikan lebih dulu; pin tidak dikecilkan di bawah 24 px. Bila dua tempat yang sama-sama disebut tetap bertabrakan, perbesar skala peta (L29(1)), bukan mengecilkan simbol.
  - **(6) Jari-jari kepungan dihitung, bukan angka tetap.** Tepi luar formasi ≤ jarak ke pin kota terdekat − 12 px (setengah pin) − 8 px. Contoh: Rouen–Gaillard 89 px di frame V078 uji 2c → tepi luar maks 69 px. Formasi juga tidak boleh memotong pelat nama kastelnya sendiri.
  - **(7) Kontras ≥3:1 diukur pada tepi, terhadap tiap wash yang dilewati.** Berlaku untuk pita, rute, dan sungai yang sedang menyala. Isi saja tidak cukup: pita biru di atas merah hanya 1,2:1 dan sungai biru-abu di atas merah 1,6:1, sedangkan tepi krem di atas merah atau biru 5–6:1. Tepi krem gagal di darat hijau (1,3:1), jadi di sana tepi tinta yang wajib terbaca. Catat rasio terendah per elemen di laporan frame kunci.
  - **(8) Ukuran teks peta di kanvas region (≤±1.100 km):** label kota/pin **14,625 px @1280** (terkunci Skipper; menggantikan ≥22 px lama), pelat mengikuti label pin, nama region dinamis ≥26 px **[T]** (beda dari label wilayah panggang ≥13 px @720/44 px base). Tidak berlaku untuk label peta dunia (L16), rel, dan legenda (L13). Penilaian akhir dilakukan pada lebar 360 px, bukan hanya frame penuh.
  - **(9) Sungai wajib punya sumber tercatat** (dataset + versi, atau sumber digitasi) di shot plan. Yang ada di folder peta saat aturan ini ditulis hanya `ne_10m_land` (daratan), **bukan** data sungai; jangan menulis "dari Natural Earth" sebelum berkas sungainya benar-benar ada. Alur modern yang dipakai untuk 1204 dicatat sebagai alur modern. Maks satu label per sungai per frame.
  - **(10) Lembar contoh harus jujur.** Contoh ukuran dan gaya yang dipakai untuk meminta persetujuan wajib menaruh kota di koordinat proyeksi kanvasnya dan menulis lebar frame yang terukur. Lembar dengan penempatan ilustratif tidak boleh disebut "teruji frame" dan tidak boleh menjadi bukti keterbacaan atau tabrakan.
  - **Belum diputuskan (jangan dikerjakan tanpa keputusan Skipper):** legenda sementara di pojok peta — bertabrakan dengan legenda bawah timeline bar dan larangan legenda berkotak (§4); legenda di bawah timeline bar · keluarga ikon lengkap — sesudah 2c lolos (L30) · busur utusan — tunggu ada adegannya (L30), dan warnanya bukan terakota · tanda bentrokan khusus — sesudah 2c lolos (L30), dan bentuknya bukan bintang emas · ukuran token kapal 44–60 px — diuji dulu terhadap gate darat di selat sempit.
  - **Dilarang (jangan disalin ke kode/skill):** pita lebar di pangkal dan menyempit ke kepala — terbalik dari L30(1) · ibu kota = lingkaran ganda + titik emas — mengganti bintang emas L13; titik emas sudah dibuang L30 · simbol pasif diciutkan ke 12 px atau pin ≥12 px — melanggar lantai pin 24 px L29 · radius kepungan tetap 80–110 px — menabrak Rouen yang berjarak ±90 px · hutan/rawa "tekstur generik tanpa klaim batas" — tanpa sumber tetap dekorasi, dan penonton tetap membacanya sebagai hutan di situ.
  - **Gate frame kunci (tambahan L29/L30):** GAGAL bila (t) satu bentuk + warna dipakai untuk dua arti; (u) ada tanda pertempuran pada kota yang menyerah atau pada kepungan pasif (serbuan yang dinarasikan boleh ✕, muncul saat kontak, L33(3)); (v) penanda di satu tempat aktif melebihi butir (4); (w) tepi luar kepungan melewati batas butir (6) atau memotong pelat; (x) rasio kontras tepi <3:1, atau tidak dicatat; (y) teks peta region di bawah butir (8); (z) sungai tanpa sumber tercatat.

- **L32 LOGO PNG SATU KELUARGA, TERRAIN BERSUMBER, BORDER RAPI (perintah Skipper 2026-12-14; disaring di review Opus logo/terrain/border 2026-12-14). Status: arahnya perintah Skipper; angka dan caranya ATURAN UJI, belum terbukti di frame kunci.** Berlaku untuk **kanvas region**; peta dunia v4 (L12) tidak berubah. L28–L31 tetap berlaku. L32 hanya membuka dua tundaan L30/L31: keluarga ikon lengkap, dan terrain region sebagai **relief**, bukan glyph. Ukuran @1280, angka **[T]** dikunci sesudah uji ponsel.
  - **(1) Simbol = PNG transparan satu keluarga.** Satu sumber gambar, satu tebal garis, satu palet (tinta, krem, satu aksen), kanvas persegi sama, titik jangkar tercatat. Kode hanya menempel, mengecilkan, dan mencerminkan; tidak menggambar ulang ikon per adegan. Tiap PNG dicek di 64/44/40 px pada wash merah, biru, hijau, dan kertas: siluet utuh, tidak terpotong kanvas, tepi ≥3:1 (L31(7)). Warna pihak ada di cincin/panji, bukan di badan ikon. Logo = lambang tempat/benda, bukan logo merek; aset luar wajib lisensi di ledger.
  - **(2) Yang tetap digambar kode:** panah satu siluet, blok pasukan, rute, cincin, dan formasi kepungan, karena bentuknya mengikuti jarak dan arah (L30, L31(6)). PNG boleh dipakai untuk perisai leader pertempuran/logo cog di dalamnya, bukan untuk seluruh formasi atau panah jadi; blok pasukan digambar kode datar sejajar sumbu (L33(2)).
  - **(3) Terrain dari data elevasi nyata.** **Cliopatria hanya berisi poligon polity, tanpa elevasi**; "seperti Cliopatria" dibaca: memakai dataset bersumber, bukan gambar bebas. SR_50M ±3,7 km/px di khatulistiwa, jadi frame 430 km di lintang Normandia hanya mendapat ±180 px sumber: cukup untuk peta dunia, buram di region dekat. Kanvas region memakai DEM lebih rapat (calon: Copernicus GLO-90 atau SRTM; lisensi + versi + sha256 di ledger **sebelum** dipakai). Resolusi sumber minimal 1 px per 2 px layar **[T]**.
  - **(4) Masking berurutan:** DEM → proyeksi kanvas yang sama → hillshade → potong mask darat → redupkan di bawah wash pihak → redupkan lagi di sekitar tempat aktif, pita, dan label. Mask hanya mengatur **kekuatan tampil**, tidak menggeser atau mengarang bentuk lahan. Relief tetap warna netral; hue pihak tidak boleh berubah. "Kondisi" = skala, wash, tempat aktif, dan musim bila VO + sumber menyebutnya. Elevasi modern dicatat sebagai modern; garis pantai, rawa, dan hutan modern **bukan** bukti keadaan 1204.
  - **(5) Border dirapikan sebagai garis bersama, bukan per poligon.** Pecah jadi segmen bersama → buang tangga/gerigi digitasi → haluskan **sekali** → bangun ulang kedua mask dari garis itu. Garis tinta dan tepi wash wajib dari geometri yang sama. Ujung di pantai mengikuti pantai acuan; titik temu tiga wilayah dikunci. Border yang memang mengikuti sungai boleh menempel ke sungai bila **sumber** menyebutnya, bukan karena berdekatan. Geseran maksimum dicatat dalam km; batas awal ≤5 km **[T]**, selebihnya butuh sumber baru. Border rapi tetap perkiraan: yang tidak pasti tetap putus-putus/arsir (L28).
  - **(6) Skala provinsi hanya bila perlu:** status sub-wilayah beda dari agregatnya, atau wilayah itu berpindah tangan di layar. Contoh: Normandia, Évreux/Vexin, Brittany, Maine, Anjou. Tiap provinsi punya sumber + tanggal + status di tabel gate L28. Calon sumber: DARMC layer 38 "Angevin and Capetian Territories, C12 CE" sebagai pembanding, bukan base. **Batas departemen/provinsi modern dilarang** sebagai pengganti. Poligon tangan ditulis skematis. Tampil: garis tipis di dalam garis polity, label hanya untuk provinsi yang sedang dibahas; tidak menyalakan semua provinsi sekaligus.
  - **(7) Urutan kerja:** border + mask dulu → ulang gate L28 (tumpang tindih, monoton, titik kota) → relief → ikon PNG → frame kunci. Uji satu kanvas Seine–Normandia dulu, dan bandingkan **tanpa/dengan** relief supaya jelas mana yang menolong. Tidak menahan 2c: border + ikon yang sudah dipakai boleh masuk; relief DEM diuji terpisah.
  - **DITUNDA:** glyph gunung/hutan/rawa/tebing (relief sudah menjawab terrain; hutan/rawa butuh sumber abad ke-13) · PNG bintang pertempuran, utusan, dan ibu kota bermahkota sampai bentuknya lolos L31(1) dan ada adegannya · provinsi untuk region selain Seine–Normandia · mengganti relief peta dunia v4.
  - **Dilarang:** mengambil terrain dari Cliopatria (datanya tidak ada) · menghaluskan tiap poligon sendiri (membuka celah dan tumpang tindih) · batas administratif modern sebagai batas 1204 · peta/terrain hasil generate AI · panah pasukan sebagai PNG jadi.
  - **Gate frame kunci (tambahan L29–L31):** GAGAL bila (aa) ikon di luar keluarga PNG, terpotong, atau tak dikenali di 40 px; (bb) terrain tanpa sumber/versi/lisensi, atau lebih kasar dari butir (3); (cc) relief menyeberang ke laut, atau pihak/label jadi tak terbaca; (dd) garis border dan tepi wash terpisah >2 px, ada celah/tumpang tindih >0 px antarwilayah bersebelahan, atau masih bertangga; (ee) geseran border tidak dicatat, atau titik kota pindah pihak sesudah dihaluskan; (ff) provinsi tanpa sumber + tanggal + status.

- **L33 HIERARKI ZOOM EMPAT TINGKAT [ep2+: LIMA level — world, region 2000, tactical 1000, war 350 terkunci, micro 20 terkunci Skipper 2026-12-23 10:33 WIB "Micro ganti 20 km" + 10:34 "ukuran blok pasukannya kecilkan 30%" (menggantikan 10 km 2026-12-22) sungai Cannae khusus micro; kolom pertempuran lama terbelah war/micro, lihat §War/micro 2026-12-22]** + SIMBOL PASUKAN PER SKALA (keputusan Skipper 2026-12-14 malam; menggantikan bagian L26 (cakram), L29(3)–(4), L30(1)/(3), L31(4), L32(2), dan tiga tingkat zoom §4 yang disebut di bawah). Status: arah perintah Skipper; angka [T] dikunci sesudah uji ponsel + review Opus.**
  - **(0) MATRIKS BERLAKU (v0.3.22, diperbaiki v0.3.47) — baca ini dulu; prioritas: keputusan Skipper 15 Des > matriks ini > teks lama.**

    | Elemen | Dunia | Regional / taktis | Pertempuran ±60–100 km |
    |---|---|---|---|
    | Wash | hanya pihak aktif, k 1 / 0,45 / 0; **pembuka datar full-bleed wash kita, tanpa globe/tepi melengkung, style/font/border/colouring tetap** (v0.3.27) | semua area berwarna, 0,20 latar / 0,55 event, hatch sengketa saja (v0.3.45), legenda keterangan; **wash hanya wilayah yang sedang dibahas menyala penuh (0,55) sampai jendelanya selesai, wilayah lain latar 0,20; sebutan sambil lalu cukup label+border** | **tanpa wash** |
    | Border | polity aktif + tetangga | pihak solid; provinsi/vasal putus-putus | putus-putus semua |
    | Gerak | **tanpa panah** (world/prolog); pin + label + wash arc | panah/garis smooth tumbuh, satu siluet | panah pendek warna pihak boleh, maks 2/pihak, tumbuh sebelum blok bergerak, memudar saat ✕ muncul; blok bergerak |
    | Pasukan | — | **tanpa peleton/pasukan/blok** (v0.3.27) | blok volume datar sejajar sumbu + legenda skala |
    | Perisai/bendera | tidak | **ya, dua opsi saja: shield negara di ibu kota saja, atau shield pasukan mengikuti pasukan beraksi perang; shield tokoh bernama tanpa aksi perang/pasukan dan tidak melambangkan negara TIDAK sah** + pelat nama | ya, opsi C datar mengikuti pasukan + nama menempel (tokoh tanpa pasukan/aksi tidak sah) |
    | Terrain | relief halus | hillshade DEM | DEM lokal ditonjolkan; jalan + penyeberangan |
    | Pohon/rawa | tidak | tidak | hanya bila bersumber historis DAN memengaruhi gerak di frame itu |
    | ✕ merah | tidak | hanya pertempuran yang dinarasikan, tidak di bawah kepala panah | saat kontak, tanpa halo |
    | Label | leader line L16 boleh untuk polity | menempel logo; tanpa garis penunjuk; **label wilayah = nama periode/geografis zaman shot — label anakronis deny-list DILARANG, cek masa label wajib (v0.3.59 butir 3)** | menempel logo; tanpa garis penunjuk; label wilayah nama periode, deny-list anakronis dilarang |

    **Zona aman** frame 1280×720 (rel penuh tampil): legenda, skala, label, perisai, blok, dan ✕ di x 24–1256, **y 24–607**; y 623–720 milik subtitle. Bila rel 160 px tampil, batas kanan x 1104. Panel still posisi dinamis per shot menghindari subjek keras (bukan kiri bawah terkunci; ukuran panel mengikuti `story-and-shots` §"Aturan still episode 2+" (ep1 560×315 dinamis; ep2+ uji panel besar di 1080p, ukuran final menunggu vonis mata; menyusut menghindari subjek keras, di war boleh di bawah lantai 440 sampai lebar 320 skala ep1)) dan selingan fullscreen dihitung sebagai penutup: lokasi aktif harus tetap terlihat di sisa peta.
  - **(1) Empat tingkat zoom, dipilih per event tergantung detail kebutuhan peta agar terbaca** — tidak semua event butuh peta yang sama, tidak semua turun ke zoom terdekat: **dunia** (orientasi, wash pihak, label besar) → **region** (border provinsi/vasal putus-putus tipis smooth, sungai besar, simbol pasif) → **zoom state/taktis** (style ilustrasi detail khusus tingkat ini) → **pertempuran ±60–100 km** (hanya perang/kepungan yang butuh; blok pasukan, perisai leader opsi C, sungai, tembok terbaca satu adegan). Kamera bergerak menerus antar tingkat, detail fade bertahap. Tingkat zoom + kanvas + alasan detail dicatat per baris/blok di shot plan.
  - **(2) Simbol per skala (keputusan Skipper 2026-12-14): skala region TANPA logo peleton/pasukan/blok sama sekali** — region = peta taktis: shield dua opsi (negara di ibu kota saja / pasukan mengikuti pasukan beraksi; shield tokoh tanpa aksi tidak sah) + pelat nama menempel, kota penting + kota event, semua area dalam frame berwarna wash + hatch sengketa saja (v0.3.45) + legenda keterangan maks 3. **Baru di skala pertempuran blok-blok kecil DATAR sejajar sumbu (tidak diputar miring) melambangkan volume pasukan dan perisai negara/leader opsi C datar + nama masuk di skala ini saja**: warna asal pihak + perisai logo negara/kepala pasukan, jumlah blok menunjukkan skala jumlah (**1 blok = 1 kompi relatif** (sebanding kekuatan, bukan angka kepala persis; legenda wajib menyebut "1 block = 1 company"); angka tak pasti tidak diklaim persis), garis depan menunjukkan arah hadap ke lawan/kota. Contoh perbandingan satu blok regional vs volume pertempuran (regional Seine v20 satu blok datar + Philip di bawah blok vs pertempuran Gaillard v13 perisai leader + blok volume datar). **Menggantikan** token panji kecil/tombak L29(3) dan pita pasukan L30(1) sebagai bahasa gerak utama.
  - **(3) Garis rute + panah penunjuk wajib ada (Skipper 2026-12-14): garis rute smooth spline + panah/pita pergerakan** (L29(3)/L30(1)–(2): Catmull-Rom sentripetal, resample 2 px, gate laut sesudah smoothing, kepala panah di interpolasi persis). Bendera kecil meruncing tanpa garis TIDAK dipakai sebagai penggerak. Panah pergerakan tetap tidak boleh bertumpuk. **Penajaman Skipper 2026-12-14:** garis yang dilarang adalah **garis penunjuk label tokoh** (Philip, Dandolo of Venice) — label tokoh tanpa garis penunjuk; **simbol kepala pertempuran = opsi C perisai heraldik datar 2D gaya ukiran/perkamen + pelat nama perkamen menempel di sisi perisai (keputusan Skipper 2026-12-14 01:54, menggantikan bendera kecil meruncing opsi A; penajaman kini: shield dua opsi region/taktis (negara di ibu kota saja/pasukan mengikuti; tokoh tanpa aksi tidak sah) dan pertempuran mengikuti pasukan leader, L33(2); blok pasukan hanya pertempuran): bentuk heater-shield sisi melengkung menyapu ke titik bawah, isi warna pihak DATAR tanpa gradasi/bayangan/bevel/highlight 3D, garis tinta luar + garis dalam krem + arsir ukiran tipis, emblem pihak emas datar (lili Philip, singa bersayap Dandolo), ukuran acuan ±46×58 px @1280; DILARANG perisai ortogonal sisi lurus sudut tegak dan perisai terbaca 3D/pin lokasi;** garis rute/panah pergerakan tetap. **Gerak jarak jauh = garis berwarna atau panah bergerak saja** (smooth, tumbuh); objek kapal/kendaraan yang bergerak cepat jarak jauh DILARANG (terbaca jelek) — kapal diam/sangat lambat di ujung atau hilang sama sekali (armada Zara: panah terakota saja, kapal dicabut); logo kapal yang tampil = **cog abad 12–13 layar persegi** satu keluarga cakram geometrik, bukan layar segitiga modern. **Gerak dekat tetap blok/perisai kepala.** **Ukuran panah arah = ukuran panah laut Dandolo (vonis Skipper 2026-12-14 01:58, panah pita lebar 30–50 px terlalu besar): pita taper 5→8 px @1280, kepala 34×28 px proporsional, outline tipis (halo inti+3,2, tinta inti+1,6 — DILARANG halo 16/tepi 11→13 lama: offset outline terlalu besar, kepala tenggelam), kurva Catmull-Rom sentripetal resample busur 2 px + normal gaussian + render supersample 3x supaya tidak patah saat berkelok (gate belok <6°/sampel 2px; kepala+pita SATU siluet tanpa poligon kepala terpisah/outline pemisah sambungan, tangen kepala dari ujung garis tengah pita) — berlaku region/taktis/pertempuran/jarak jauh (termasuk laut); dilarang hanya world/prolog.** **Panah pertempuran BOLEH (keputusan Skipper 2026-12-15): di skala pertempuran (±60–100 km) panah pendek warna pihak maks 2/pihak tumbuh sebelum blok bergerak, berhenti di garis kontak, memudar saat ✕ muncul — objek blok pasukan kotak-kotak kecil juga langsung bergerak menyusuri peta (ease in-out, garis depan menghadap lawan/kota); ketika blok bertemu pihak lawan atau menyentuh sasaran/kota, logo tempur ✕ merah polos TANPA border/halo putih muncul di titik kontak (masuk 0,35 dtk ease-out-back opacity 0→1 skala 0,6→1,0 lewatan 1,08 + denyut cincin merah, opacity berubah ≤0,15/frame; blok kontak berhenti menempel dekat X, tepi depan ±18 px dari pusat X), tidak ditampilkan sebelum kontak dan tidak sebagai penanda arah. Regional/taktis/jarak jauh TIDAK berubah: tetap panah berwarna smooth ukuran Dandolo di atas. Contoh: klip+frame pertempuran Gaillard v10 (blok biru Prancis + merah Angevin bergerak ke cincin Gaillard, ✕ muncul saat kontak di tepi tenggara cincin).**
  - **(4) Semua wilayah dalam frame region terwarna + terlabel, latar redup; frame pertempuran terlabel tanpa wash (butir 9).** Tidak ada area anonim (utara/selatan frame bernama). Hierarki opacity: wilayah event lebih bold/menyala penuh, wilayah sekitar opacity redup + label kecil pudar agar fokus penonton tetap. Arsir/tekstur sesuai kebutuhan: area sengketa diarsir dua warna pihak, vasal wash sewarna tuan opacity rendah tanpa arsir/tekstur (v0.3.45); status tak pasti/sengketa diarsir dua warna pihak. **Label kota menempel logo kotanya** (nama langsung terhubung visual ke cakram kastel/kota, tepi label beberapa px dari cincin/logo, tidak melayang jauh; contoh Château Gaillard Seine v24). **Holy Roman Empire ditulis HRE bila ruang label sempit** (jangan "Empire" saja — ambigu); ruang cukup = nama penuh.
  - **(5) Simbol = set cakram geometrik** (kastel/kota, bintang emas ibu kota, jangkar pelabuhan, kapal cog layar persegi, ✕ merah pertempuran tanpa border putih — set Seine v3 yang ditunjuk Skipper). Aset tetap PNG transparan satu keluarga (L32(1) formatnya), tetapi bentuknya geometrik cakram, **menggantikan** ikon ukiran/vignette bangunan; logo kastel geometrik saja. Satu bentuk+satu arti L31(1) tetap: bintang emas = ibu kota, ✕ = pertempuran dinarasikan saja.
  - **(6) Satu frame satu bahasa terrain:** hillshade + landscape sketsa terkunci per level — region gunung saja, tactical gunung saja (pohon dihapus, Skipper 2026-12-19), war pohon + gunung selalu ada **[ep1/riwayat; ep2+ DIGANTIKAN: pohon+gunung tidak ditampilkan region/tactical, data tetap, muncul war]**; hutan/rawa yang diklaim sebagai wilayah hanya bila bersumber historis dan memengaruhi gerak di frame itu. Pohon tidak dimasukkan mengejar kepadatan referensi. Terrain/topografi/administratif dari sumber open source: Cliopatria (border polity+provinsi bertahun), Natural Earth (pantai/sungai), DEM Copernicus GLO-30/SRTM (hillshade), ETOPO/GEBCO (relief dunia/laut); OSM bukan lapisan (lisensi + salah zaman). Masking berlapis L32(4): wash ∩ darat, relief di bawah wash, mask per wilayah/pihak/tahun kondisi; hutan/rawa modern bukan klaim 1204.
  - **(7) Font, border font, colouring style acuan peta dunia kita** (worldwide v4: Alegreya/Alegreya Sans, teks tinta ber-stroke halo krem, colouring cat air perkamen, legenda/skala/tanggal satu keluarga) di semua tingkat zoom — **satu modul palet `engines/atlas-chronicle-1204/peta/regional/palet_peta.py` + `grade_wash()` untuk semua renderer; renderer tidak mendefinisikan warna/grading sendiri (gate (pp))** — jangan berbeda style terlalu jauh antar tingkat. Rasa visual taktis/pertempuran mengejar pattern referensi Skipper (perkamen, panji heraldik, legenda kotak) sejauh tidak melanggar butir ini dan butir (5)–(6).
  - **(8) Border wilayah dirapikan + border provinsi** mengikuti L32(5)–(6): garis bersama dihaluskan sekali, sub-polity skala provinsi (kadipaten/county) dan wilayah vasal garis PUTUS-PUTUS tipis smooth anti-alias (dash 8 gap 5 @1280, supersample 4x, Chaikin mengikuti poligon, hanya di darat) hierarki di bawah border pihak yang tetap SOLID di skala taktis/regional; di pertempuran border putus-putus mengikuti butir (9). Bersumber + status di tabel gate L28.
  - **(9) Map pertempuran tanpa wash, terrain yang bercerita (keputusan Skipper 2026-12-14 02:27–02:33, referensi Warhammer Athel Loren; bukti `perbandingan-gaillard-wash-vs-tanpa-wash.jpg` v13 vs v14).** Di zoom perang tidak ada wash colour wilayah — kepemilikan ditunjukkan border putus-putus + label wilayah + perisai wilayah/leader + warna blok; yang ditonjolkan topography/terrain DEM (tint hypsometric perkamen, hillshade diperkuat, tinta lereng, kontur elevasi, stipple tekstur lereng) supaya lembah/tebing/sungai/jalan masuk terbaca. Informasi perang wajib cukup untuk membaca kenapa pasukan bergerak lewat situ: **jalan/rute masuk pasukan, penanda penyeberangan sungai (ford/jembatan), dan hutan/rawa yang memengaruhi gerak — hutan/rawa hanya digambar sebagai wilayah bila ada sumber historisnya**; tanpa sumber cukup tekstur terrain tanpa klaim batas hutan (hutan modern bukan hutan 1204, L32(4)/(6)). Wash tetap berlaku dunia/regional/taktis tempat kepemilikan wilayah adalah ceritanya. Legenda pertempuran memuat entri yang benar-benar tampil (blok skala, border, jalan, penyeberangan) dan tidak memuat entri wash.
  - **Gate tambahan:** GAGAL bila (gg) event dipaksa zoom terdekat tanpa kebutuhan detail, atau detail tak terbaca di tingkat terpilih; (hh) blok peleton/pasukan/volume apa pun dipakai di skala regional (v0.3.27: region tanpa blok, wajib shield dua opsi (negara di ibu kota saja/pasukan mengikuti; shield tokoh tanpa aksi = GAGAL) + kota penting/event + semua area berwarna/hatch + legenda keterangan; pembuka dunia tidak datar full-bleed wash kita atau style/font/border/colouring diganti demi kedataran), blok volume pertempuran diputar miring/ortogonal/terbaca 3D (wajib datar sejajar sumbu), perisai pihak event tidak tampil di regional / pelatnya tidak menempel / kota penting+event hilang / area frame anonim tak berwarna, atau di pertempuran jumlah blok tidak sebanding skala volume/legenda tidak menyebut skala; (ii) gerak regional/jarak jauh tanpa garis rute smooth/panah (revert 2d ditolak Skipper 2026-12-14; panah pertempuran ikut gate (qq)), panah bertumpuk, label tokoh bergaris penunjuk, atau objek kapal/kendaraan melaju cepat pada gerak jarak jauh; (jj) wilayah dalam frame region/pertempuran anonim/tak terlabel, atau latar sama bold dengan event; (kk) glyph pohon/gunung di frame berelief — pengecualian pertempuran: pohon/rawa bersumber historis DAN memengaruhi gerak di frame itu (matriks L33(0)); (ll) font/border/colouring menyimpang dari acuan peta dunia; (mm) simbol di luar set cakram geometrik; (nn) di pertempuran simbol kepala bukan perisai heraldik datar melengkung opsi C, terbaca 3D/ortogonal, atau nama tidak menempel/bergaris penunjuk; di region/taktis ada blok pasukan atau perisai tanpa logo/pelat nama menempel; (oo) panah arah regional/jarak jauh menyimpang dari ukuran v17 (inti pita >8 px, kepala >34×28 px @1280, outline halo >inti+3,2/tinta >inti+1,6, atau belok kurva ≥6°/sampel 2px = patah); (pp) renderer mendefinisikan warna wash/grading sendiri di luar `palet_peta.py`, atau kanvas bake jenuh tampil tanpa `grade_wash()` (warna klip beda keluarga dari frame); (qq) di world/prolog ada panah; di zoom perang panah >2/pihak, panah tidak memudar saat ✕ muncul, atau blok pasukan tidak bergerak langsung (hanya panah yang tumbuh), logo tempur ✕ tampil sebelum blok bertemu/menyentuh sasaran / tidak tampil saat kontak, ✕ berborder/halo putih, atau blok kontak berhenti jauh dari X. (rr) di zoom perang ada pihak tanpa logo negara + nama leader perisai opsi C datar menempel dekat formasi terdepan/kontaknya, atau leader ditandai garis penunjuk (Skipper 2026-12-14 02:15, bukti klip Gaillard v12 Philip + Roger de Lacy). (ss) border provinsi/vasal solid/tegas/kasar (≥2 px tanpa anti-alias), putus-putusnya tidak mengikuti poligon/menyeberang laut, atau di regional/taktis border pihak ikut putus-putus (wajib solid; pertempuran dikecualikan — border putus-putus L33(9)). (tt) label kota melayang jauh dari logo kotanya (tidak menempel), atau Holy Roman Empire dilabel "Empire" saja / nama penuh dipaksakan sampai bertabrakan padahal HRE muat. (uu) map pertempuran masih memakai wash wilayah, terrain tenggelam di bawah wash, atau informasi perang kurang (tanpa jalan/rute masuk dan penanda penyeberangan yang relevan) / hutan-rawa digambar berbatas tanpa sumber historis. (vv) logo kapal bukan cog (layar segitiga modern), atau still menyembunyikan wajah figuran anonim tanpa alasan narasi / menampilkan wajah tokoh bernama (§5). **Gate fakta + bingkai (v0.3.22)** — GAGAL bila: (ww) sungai tidak mengikuti lembah: garis wajib dari vektor bersumber (NE/HydroRIVERS) atau ditelusur dari DEM, dan di frame ber-DEM ≥95% panjangnya ≤15 m di atas dasar lembah terdekat (±3 km) [T]; titik manual ditolak; (xx) posisi pasukan/leader tanpa sumber: tiap blok dan perisai punya catatan sumber + status (pasti/perkiraan/skematis); pihak yang terkepung digambar DI DALAM bentengnya, bukan berbaris dari luar; jumlah blok yang tak bersumber tidak boleh menyiratkan rasio kekuatan; (yy) batas wilayah dibuat dari ambang koordinat/piksel (`y > 565`) atau digeser supaya terbaca; (zz) keadaan peta mendahului atau tertinggal dari tanggal baris VO (polity, warna, panah, tanggal kartus); satu frame hanya satu tanggal, frame bukti tidak ditempeli tahun baru di atas tanggal lama; (aaa) formasi pertempuran disalin dari templat: letak, arah hadap, dan titik ✕ dua pertempuran berbeda identik tanpa dasar sumber, atau blok berada di laut padahal pasukan darat; (bbb) koordinat lokasi belum dicek silang ≥2 sumber; (ccc) frame pertempuran memakai relief dunia SR_50M, bukan DEM lokasi; (ddd) elemen informasi di luar zona aman L33(0), atau panel menutupi lokasi aktif/✕; (eee) simbol tanpa peristiwa (mis. kapal di selat tanpa armada yang dinarasikan); (fff) label wilayah masih nama mentah dataset, polity yang sudah tidak ada pada tahun frame, atau kota yang belum berdiri; (ggg) kanvas uji/keluarga gaya lama masuk ke rakitan, atau `mt.frame_km` berbeda dari `mt.peta_baru.kanvas.frame_km`; **(hhh) fakta hanya diperiksa pada frame bukti terpisah, bukan pada klip yang masuk rakitan** — gate fakta wajib dijalankan pada berkas klip/rakitan itu sendiri, diperiksa pada **awal, tengah, crossfade, dan akhir** tiap klip: sungai menyambung sampai tepi frame dan memenuhi (ww), garnisun terkepung di dalam kastel/bentengnya, tidak ada blok pasukan di air atau tertutup label, tidak ada label ganda, dan tepi/batas kotak kanvas tidak terlihat selama crossfade; satu saja gagal = klip GAGAL, walau frame buktinya lolos; **(iii) satu peta digambar dari dua sumber geometri** — skrip gerak/animasi wajib membaca garis sungai, posisi blok, dan posisi label dari berkas yang sama dengan frame final peta itu; menggambar ulang geometri secara manual di skrip gerak (titik sungai manual, lingkaran kepungan hiasan dalam piksel, label diam terpisah dari bloknya) = GAGAL.

**Keputusan Skipper terbuka (ditandai, TIDAK diputuskan di skill ini):** (1) perisai wilayah di pertempuran selain perisai leader; (3) gaya still (langit emas seragam vs variasi per kawasan/musim); (4) panel panjang ikut VO s.d. ±26 dtk vs wajib <16 dtk (sementara: gerak kamera still, VO utuh); (5) thumbnail E vs F; (6) pendalaman naskah + tanggal terbit; (6) uji satu still gaya baru. Kuota pertempuran kunci tidak ada: per kebutuhan + durasi naskah perang (Skipper 2026-12-15).

## 1. Kapan dipakai / kapan TIDAK dipakai

**Pakai skill ini untuk:**

- Episode dokumenter peta-timeline dunia: kondisi dunia pada satu potongan linimasa + rentangnya, panggung seluruh dunia, bernarasi, arc terkait sebagai tulang (S1) + kilasan tak terkait dosis kecil (S4) + inventaris event penuh; peristiwa judul hanya penanda waktu.
- Video ke-2 dan seterusnya dalam seri yang sama, termasuk sumbu kedua "jejak penyebaran" (mis. kertas Tiongkok → Eropa) — satu mesin (peta + jendela peristiwa), variasikan topik dan gaya ilustrasi di dalamnya.
- Uji falsifikasi format ini (kartu arc S2, Tes 90 detik, Tes D) — lihat `references/anggaran-dan-gerbang.md`.

**BUKAN skill ini — jangan pakai untuk:**

- Sumbu "satu wilayah × semua waktu" (sumbu Ollie Bye) sebagai sumbu format ini — itu kontras, bukan sumbu ini.
- Simulasi peta "Every Day" — terbaca lebih lemah dari "Every Year" di kanal yang sama (AtlasNumbers: Every Day 405/337 views vs Every Year 578 rb/134 rb).
- Timelapse musik saja tanpa narasi — itu format lain (kategori (a) Tahap B–D), bukan format ini.
- What-if atau fast-forward di luar rentang episode (dicabut dari format 2026-12-13, L4); label "tokoh paling berpengaruh" (Pantheon = ketenaran, Hart = opini); kombinasi daftar tokoh-peringkat + manga sebagai format; manhwa/manga sebagai identitas format atau produk vertikal utama (views Shorts tidak dihitung ke 4.000 jam tayang YPP); tutorial meta-kreator.
- Video stickman, faceless shorts, atau klip campaign — itu skill pemiliknya masing-masing.

**Diferensiasi vs Ollie Bye (dari konsultasi Opus, 2026-12-07).** Yang boleh dicuri: counter tahun sebagai mesin progresi (sapuan tahun demi tahun 10–20 dtk antarjendela); momen napas tanpa kata (peta bergerak dengan musik, tanpa narasi); skala dunia di judul dan thumbnail; UI minimal (counter dan label langsung di peta). Yang TIDAK boleh ditiru: musik berhak cipta seperti Hans Zimmer (Content ID akan mengklaim pendapatan); template judul persis "The History of [X]: Every Year" beserta palet, font, dan penempatan counter khas Ollie; batas tanpa sumber dan tanpa tanda ketidakpastian; daftar subjeknya satu per satu sebagai rencana konten. **Catatan jujur:** meniru Ollie mentah-mentah tidak lolos ambang yang sama — tanpa mid-roll, RPM-nya sekitar $1,50 **[T]**, sehingga ambangnya menjadi sekitar 41.667 views/video, bukan 20.833 (diuji oleh tes T2 di `references/anggaran-dan-gerbang.md`).

## 2. Urutan kebenaran

1. Keputusan terkunci §0.
2. Skill inti ini.
3. `references/*.md` — kalau dua bagian references bertentangan dengan inti, inti yang berlaku. Laporkan konflik itu ke user.
4. Dokumen produksi (rencana produksi, lembar fakta, naskah, shot list, log). **Shot list adalah satu-satunya dokumen yang dibaca saat produksi berjalan** — setiap keputusan per shot harus tertulis di sana, bukan hanya di log.

**Builder hanya membaca plan (review animatic 3 menit S9, 2026-12-09):** builder dilarang menimpa nilai plan per shot/event (kelas, rute, metode, pengeksekusi, asal, teks, `label_ai`, kredit). Koreksi apa pun dikerjakan di sumber plan (skrip pembangun plan / `teks-panel.json`), lalu plan dibangun ulang, lalu manifest label dibangun ulang (hash L16). Override dengan komentar "Plan TIDAK diubah" adalah pelanggaran (kasus `anim_3menit.py:123–125`, ev_003). Shot yang pindah dari artefak ke ilustrasi generate memakai nilai shot generate saudaranya: `kelas: ILUSTRASI-GENERATE`, `rute: generate`, `metode: GEMINI-GENERATE`, `pengeksekusi: kowalski-browser`, `event.panel.asal: ai-ala-delacroix`, `event.panel.label_ai: true`. Field deskriptif artefak (`bukti_visual`/`benda_bergerak_utama` "still bulla") ikut diganti, dan ledger aset diperbarui.

**Gerbang:** perintah: cek baru di `rencana_cek.py` (BELUM ADA); ambang: setiap aset yang di ledger `ai_generated: true` ⇒ `event.panel.label_ai: true` dan `event.panel.asal` ≠ `artefak-data`; `kelas: ARTEFAK-DATA` ⇒ aset ledger bukan generate; GAGAL bila: ada ketidakcocokan, atau builder memuat penimpaan field plan (`grep -n "label_ai\s*=" <builder>` ditinjau); kapan jalan: setiap lint plan dan setiap perubahan builder.

## 3. Pipeline (urutan nyata)

```
0  Audit kelengkapan arc wilayah-per-wilayah + inventaris event per negara
   → vonis tulang/kilasan/beat/buang (signifikansi+ironi terang+hidup orang biasa, diagnosis bukan skor/kuota); durasi mengikuti cerita (§6) [G0]
1  Verifikasi tanggal + lembar fakta (V1–V7) [G1]
2  Naskah via script-forge (JENIS FAKTA, MODE DOKUMENTER) [G2]
G-ENGINE  Tes 90 detik (sedini mungkin; paling lambat sebelum VO) — §3.1
3  VO Helio (produksi-vo) dari naskah TERKUNCI [G-VO]
   — vo-manifest.json = penggaris waktu tunggal
4  Story-and-shots mode dokumenter → shot plan dari vo-manifest
   (durasi + onset terukur) + map beat + teks layar [G3 + G-teks]
5  Mesin peta + data (snapshot Cliopatria, tambalan M1–M5, renderer base)
6  Frame peta + still event (naskah asli dulu; Nano Banana fallback)
7  BGM/SFX — termasuk SFX kolase/pop-up (§4, map-collage-events §6)
8  Perakitan + subtitle — builder episode (§3.10) + assembly-and-delivery (repo); render-video hanya skill custom-skills Muse, bukan pemilik tahap repo ini
9  QC v1 (video-qa + review_kontinuitas, repo; video-analyzer custom-skills Muse hanya bedah referensi bila dipakai, bukan pemilik QC repo) [G4]
   — catatan revisi LENGKAP, tanpa regenerate apa pun
10 Review Skipper atas v1 + catatan [G5] → revisi tertarget saja
```

### 3.1 Gerbang persetujuan

Berhenti di setiap gerbang dan tunjukkan bahannya. Lanjut hanya dengan persetujuan yang jelas. Maks 2 ronde revisi per gerbang; sesudahnya berhenti dan beri user pilihan — jangan ronde ketiga diam-diam.

| Gerbang | Yang ditunjukkan |
|---|---|
| **P0 Rencana produksi** | Rencana episode disetujui Skipper: judul, potongan linimasa + rentang, kartu arc (S2) + daftar kilasan (S4), bahasa, register, anggaran jam |
| **G0 Audit arc + inventaris event** | Hasil audit kelengkapan arc wilayah-per-wilayah + direktori event per negara (vonis tulang/kilasan/beat/buang berdasar signifikansi+ironi terang+hidup orang biasa, diagnosis bukan skor bobot lama/kuota) ditunjukkan ke Skipper dan **disetujui SEBELUM naskah ditulis** — naskah/VO tidak dieksekusi sebelum daftar disetujui (koreksi Skipper 2026-12-07 21:01) |
| **G1 Lembar fakta** | Lembar fakta (≥2 sumber independen per fakta; V1–V7 selesai atau dinyatakan TERBUKA dengan alasannya) |
| **G2 Naskah TERKUNCI** | Naskah + header register/diksi + audit fakta + hasil lint script-forge + persetujuan Skipper |
| **G3 Shot list** | `shot_plan.json` (story-and-shots mode dokumenter) — lint lolos; tiap shot punya kelas sumber visual + metode + pengeksekusi |
| **G-ENGINE Tes 90 detik** | Segmen terberat (pecahnya Bizantium 1204: data batas + animasi + 2 kartu peristiwa + narasi kasar) — LULUS ≤1 jam; kuning 1–1,5 jam (pangkas dulu); GAGAL >1,5 jam → hitung ulang, jangan lanjut |
| **G-VO** | VO per unit selesai, pace terukur, cek dengar lolos; `vo-manifest.json` = penggaris waktu hilir |
| **G4 Rough cut v1** | v1 + laporan QC (video-qa + review_kontinuitas; video-analyzer custom-skills hanya bedah referensi bila dipakai) + catatan revisi lengkap — gambar dikunci di sini |
| **G5 Final** | Video + laporan QC + biaya/jam aktual + cacat tersisa yang disebut jujur + persetujuan Skipper |

Ketentuan tambahan: juga berhenti untuk perubahan apa pun pada butir terkunci §0, dan untuk belanja apa pun di luar anggaran yang dicatat. Sesi tanpa user: kerjakan persiapan sampai gerbang berikutnya, lalu berhenti dan laporkan.

**Cakupan gerbang (review animatic 3 menit, 2026-12-09):** setiap gerbang otomatis (lint, `cek_proyeksi`, `cek_label_polity`, `cek_leader`, `cek_tag_terdekat`, `cek_terpotong`, `cek_label_ai`, `cek_rel`, `cek_subtitle`, `audit_teks_layar`) menulis di keluarannya **rentang shot yang benar-benar diperiksa, nama builder, dan `shot_plan_sha256`**. LOLOS hanya sah untuk rentang itu, plan itu, dan builder itu. Render rentang R hanya boleh jalan bila setiap gerbang punya LOLOS yang mencakup seluruh R dengan hash plan terkini. Gerbang yang pernah lolos di prolog tidak menjamin Bab I (akar B1).

### 3.2 Fase 0 — Inventaris event per negara (sebelum verifikasi)

Kumpulkan data sejarah **per negara/wilayah** dalam rentang episode. Untuk tiap negara/wilayah yang punya peristiwa tercatat di rentang itu, catat eventnya + tanggal + sumbernya. Lalu jalankan **audit kelengkapan arc wilayah-per-wilayah** (story-and-shots): sapu semua wilayah dalam rentang kandidat termasuk di luar arc yang sudah dikenal, wilayah tanpa peristiwa signifikan dinyatakan kosong dengan dasarnya, dan tiap peristiwa kandidat divonis tulang/kilasan dosis kecil/beat/buang berdasar signifikansi (mengubah keputusan/takhta/keluarga lain/banyak hidup), ironi terang, hidup orang biasa yang bisa ditampilkan, dan casus belli pemicu+validasi — diagnosis cerita, bukan skor bobot lama dan bukan kuota arc/persen VO. Inventaris + audit masuk ke lembar fakta sebagai bagiannya sendiri; durasi mengikuti cerita (§6), bukan dihitung dari bobot event. **Inventaris/audit TIDAK langsung jadi naskah — hasil audit + daftar event ditunjukkan ke Skipper dan disetujui dulu (gerbang G0, §3.1); naskah/VO tidak dieksekusi sebelum disetujui.** Kesenjangan wilayah dicatat apa adanya (wilayah tanpa event terverifikasi ≠ ketiadaan event; Amerika/Oseania di luar cakupan sumber Eurasia dan tidak dicari bila tak terhubung cerita); direktori yang mengklaim "seluruh dunia" tanpa daftar kesenjangan tidak lolos G0. Pilot: 198 event, 68 negara/wilayah, 23 dinarasikan + 174 timeline-only.

### 3.3 Fase 1 — Verifikasi tanggal + lembar fakta

Ikuti `references/verifikasi-tanggal.md` (V1–V7). Naskah tidak mulai sebelum lembar fakta lolos: setiap fakta ≥2 sumber independen atau bertanda SATU SUMBER; konflik tertulis (kisaran/kualitatif → atribusi per sumber → buang); klaim satu sumber hanya masuk dengan rumusan berjarak. Tanggal-tanggal di spec ditulis Opus dari pengetahuan umum — **tidak ada satu pun yang dipakai tanpa cek sumber di fase ini**.

### 3.4 Fase 2 — Naskah via script-forge

Naskah ditulis oleh `script-forge` (JENIS: FAKTA; MODE TUTUR: DOKUMENTER; register + bahasa diputuskan di depan, dicatat di header). Skill ini tidak menulis naskah sendiri — ia menerima naskah TERKUNCI. Yang disuplai skill ini ke script-forge: lembar fakta + taksonomi event + kartu arc yang disetujui (S2) + aturan seleksi §0 L5 (S3–S5) + anggaran kata dari §6. **Kartu arc (S2) dijalankan di tingkat outline sebelum naskah:** tiap arc wajib punya problem, titik balik, keadaan akhir, dan kaitan bersumber ke minimal satu arc lain (S1) — satu kotak kosong berarti arc itu hanya masuk timeline. Kilasan tak terkait sah dalam dosis S4 dan **tidak** wajib disambungkan ke arc mana pun; transisinya cukup penanda waktu/tempat yang jujur — **jangan karang kaitan** (sendi kalender yang diakui lebih jujur daripada hubungan karangan, §7 butir 3). Tiap baris naskah bertanda arc atau KILASAN (S6).

### 3.5 Fase 3 — Story-and-shots (mode dokumenter)

`story-and-shots` mode dokumenter mengembangkan naskah terkunci menjadi **daftar shot per jendela** — termasuk map beat: **zoom in/out** (dunia → wilayah event → dunia), **sapuan tahun** (tahun demi tahun 10–20 dtk antarjendela sebagai mesin progresi), **motion peta L18** (panah rute tumbuh, warna wilayah merambat, pin/ikon bergerak, kamera pan/zoom sebagai transisi family menggantikan cut, tahun pojok berputar saat waktu mundur, kartu kembali family, jeda pindah 1,2 dtk, lima hening besar, daftar selingan fullscreen antarblok/shot statis ≥12 dtk + war beraksi ep2+), dan **transisi antarjendela** (kaitan bersumber antararc bila ada; untuk kilasan cukup penanda waktu/tempat — jangan karang kaitan, S4) — plus **saran gaya visual/template** (template DOKUMENTER untuk format ini). Keluaran: satu `shot_plan.json` kontrak; tiap shot mengunci **kelas sumber visual** (peta data / still naskah / still generate / skema) dan **metode** eksekusinya beserta pengeksekusinya; lint `rencana_cek.py` harus lolos sebelum frame dikerjakan. **Shot plan dibangun dari `vo-manifest.json` (durasi WAV + `onset_s` terukur).** VO sudah direkam sebelum fase ini (§3.6); frame peta dirender dan still event dicari/digenerate mengikuti shot plan. Tiap shot juga membawa `gerak` (diam / kamera / isi / bangun / parallax) dan `peran_ritme` (biasa / hold / montase); peta dan skema dibangun seiring narasi (`bangun`); statis hanya sah dengan alasan tertulis. Standar peta yang berlaku di sini: **urutan zoom diperiksa di setiap shot peta** (wide → close: konteks wilayah dulu, baru turun ke lokasi); **base peta adalah vektor data (Cliopatria)** — bukan satelit — karena isi shot ini adalah perbatasan historis yang bersifat skematis, bukan geografi modern (satelit modern untuk peta 1204 adalah anakronisme). Label-label yang bertetangga di grafik perbandingan direnggangkan (dua ketinggian dan/atau garis penuntun); cek mata atas setiap grafik data tetap wajib.

**Audit teks layar (review animatic 3 menit B3, 2026-12-09) — gerbang G-teks diperluas.** Lint `rencana_cek.py` tidak memeriksa isi teks, sehingga 3 fakta salah lolos dalam 30 shot (SH013, SH010, SH020). Sebelum render penuh, setiap `event.panel.teks`, `event.panel.judul`, `event.ticker`, `event.rel.tanggal`, `event.rel.teks`, dan teks tag/spidol/ransom dipecah per klaim (tanggal, angka, nama, tempat, **hubungan waktu atau sebab** seperti "the day", "after", "first", "called … when"). Tiap klaim dicocokkan ke satu entri lembar fakta V1–V7 (ID entri ditulis). Hasilnya satu baris per klaim di berkas audit teks layar episode (`audit-teks-layar.csv`): shot, field, klaim, ID lembar fakta, LOLOS/GAGAL, dan sha256 teks field itu. Teks layar juga tidak boleh bertentangan dengan VO shot yang sama atau shot sebelumnya (kasus SH013: kartu "called a new crusade the day Celestine III died" bertentangan dengan VO SH014–SH016; seruan keluar 15 Agu 1198). Teks yang berubah sesudah diaudit membatalkan auditnya karena hash-nya beda.

**Gerbang:** perintah: `python3 audit_teks_layar.py --plan shot_plan.json --audit <episode>/audit-teks-layar.csv --rentang <rentang>` (skrip ADA: `atlas-chronicle/arsip/docs/map-collage-events/scripts/audit_teks_layar.py`, keberadaan diverifikasi 2026-12-10; pencocokan klaim dikerjakan manusia/agen, skrip memeriksa kelengkapan + hash); ambang: 0 baris GAGAL, 0 field tanpa baris audit, 0 hash basi; GAGAL bila: salah satu dilanggar; kapan jalan: sesudah plan final, sebelum render; ulang setiap kali teks plan berubah.

### 3.6 Fase 4 — VO Helio

Ikuti `produksi-vo` (§12 untuk format ini). VO dibuat **sesudah naskah terkunci dan SEBELUM shot plan**: satu batch, satu suara (Helio), satu setelan (`speed` 92, target pace 2,20 kata/dtk basis teks_tts; DIPUTUSKAN Skipper 2026-12-09), satu berkas per unit. Durasi dan onset diukur dari WAV nyata (`vo-manifest.json`), dan shot plan dibangun dari angka itu. Timing tidak pernah dikunci dari taksiran. Bila VO direkam ulang sesudah plan ada (mis. perubahan `speed`), plan dibangun ulang dari manifest baru dengan versi naik. Riwayat terukur: Helio EN speed 100 = 2,503; speed 82 = 2,002; speed 92 = 2,241 kata/dtk (355 baris pilot). Cek dengar (G-VO) dilakukan sebelum perakitan; baris GAGAL tidak dirakit.

### 3.7 Fase 5 — Mesin peta + data

Ikuti `map-creator/references/data-peta.md`. Base map dunia kosong dibangun **sekali**, dipakai ulang semua episode; pewarnaan otomatis dari data; manual hanya untuk case tertentu (tambalan M1–M5). Renderer TERKUNCI v4: Python/PIL + proyeksi Robinson hand-coded, tanpa D3/Leaflet/tile, tanpa server. Untuk video: mesin frame terpisah (BELUM dibangun) memadukan lapisan yang sudah dirender skrip v4 — plain, event-tanpa-label, mask event, mask garis `garis-v4/`, overlay M1/M2 — per frame pada 30 fps (§4) dengan rumus `map-creator/references/data-peta.md` §3, lalu ffmpeg merakitnya. GeoJSON tidak diproyeksikan ulang per frame; snapshot tahun lain (1206, 1241/1258) belum punya base — lihat §8 (m). **BUKAN video generatif** — nol kredit AI video. Rasterisasi frame langsung PIL (tanpa headless Chromium/resvg). **Label (L16):** sebelum frame peta dikunci, jalankan `cek_label_polity` (map-collage-events) — semua polity yang disebut naskah/tag/kartu/rel harus berlabel; bila ada yang belum = GAGAL.

**Proxy animatic (review animatic 3 menit R5, 2026-12-09):** penyederhanaan animatic (mis. wash rata tanpa tekstur cat air) dicatat di `log-usage.md` sebagai PROXY. Render final GAGAL bila ada PROXY yang masih aktif: wash final memakai tekstur L12.

**Aturan wash colour (Skipper 2026-12-12 11:50, kanonik).** "Jika ada perubahan wilayah, maka wash colour-nya mengikuti. Kalau cuma event maka titik saja gapapa. Jadi fungsi colour wash itu jelas." + "Kuncinya ada pada keyword wilayah. Jika menyebutkan wilayah, wash colour itu digunakan." Satu aturan utuh: wash menandai **wilayah** — pemicu operasional di perencanaan shot adalah **kata kunci wilayah dalam baris narasi**: baris menyebut wilayah (terutama wilayah yang berubah: penaklukan, aneksasi, pergeseran batas) → wash wilayah itu mengikuti wilayah hasil perubahan (warna subjek/pelaku, wajib mask + label); baris menyebut event di titik tanpa wilayah → titik/marker + panel saja, tanpa wash. Wash bukan sorotan subjek. Konsekuensi data: beat wilayah di luar tahun snapshot dasar (payoff 1206, fast-forward 1241/1258) memakai snapshot poligon Cliopatria tahun itu (Mongol Empire 1206–1209/1241–1249/1250–1259 tersedia di sumber) dibangun dengan proyeksi yang sama — bukan digambar tangan, bukan snapshot dasar dipaksakan. Kasus penentu: beat Temujin menghancurkan Kereit (S4 ev_036) semula tanpa wash padahal narasi menyebut wilayah stepa yang berubah — celah ditemukan Skipper 2026-12-12 11:47.

**Aturan transisi + wash dipersempit (Skipper setuju 2026-12-12 14:48; audit + konsultasi Opus `jawaban-opus-transisi-wash-20261212.md`).** Pemicu: catatan Skipper sesudah nonton S1–S3 bersuara — "scriptnya belum menjelaskan suatu pembahasan mulai dan selesai, misal we moved to where, and why" + "pewarnaan areal wilayah itu juga belum dilakukan".

- **Penanda transisi — narasi menjawab kenapa, visual menjawab ke mana.** Klausa jembatan narasi hanya untuk lompat jauh, waktu mundur, atau ganti tulang cerita; maksimum satu kalimat pendek ±12 kata (pengecualian dua kalimat bila perlu). Bentuk terbaik **kontras** yang menutup topik lama sekaligus membuka yang baru (menjawab "mulai dan selesai"). Pertanyaan sebagai jembatan cukup dua kali per episode; angka jangan dipakai sebagai jembatan. Penanda visual di **setiap** pergantian jendela: wash lama padam, kamera menyapu, wash tujuan menyala, baru panel masuk; jeda napas 1,2 dtk hanya untuk lompatan besar. Klausa ditempel di awal baris pembuka yang sudah ada (rekam ulang baris itu), bukan baris jembatan terpisah.
- **[Cakupan: k 1/0,45/0 dan "2 aktif + 2 lampau" hanya kanvas DUNIA; regional/taktis 0,20 latar vs 0,55 event; pertempuran tanpa wash — L33(0).]** **Butir aktif wash: hanya wilayah yang sedang dibahas menyala penuh sampai jendelanya selesai; sebutan sambil lalu cukup label+border. Wash dipersempit (persetujuan Skipper 2026-12-12 14:48 atas aturan 11:50).** Ikuti keyword wilayah, tetapi hanya wilayah yang **sedang dibahas** (subjek jendela atau wilayah yang berubah) menyala k=1 saat disebut dan **tetap k=1 sampai jendelanya selesai** — anti-kedip: wash subjek tidak naik-turun 1↔0,45 di tengah jendelanya. Wilayah yang hanya disebut sambil lalu cukup label + border; kota/pertempuran/tokoh cukup titik. Saat wilayah berpindah tangan, pihak kalah memudar dan pemenang menyala — momen perubahan wilayah adalah momen wash yang utama.
- **[Cakupan: k 1/0,45/0 dan "2 aktif + 2 lampau" hanya kanvas DUNIA; regional/taktis 0,20 latar vs 0,55 event; pertempuran tanpa wash — L33(0).]** **Wash lampau:** k=0,45 tetap (jangan naik ke 0,55 — wilayah tak dibahas ikut bersaing). Batas bersamaan **2 aktif + 2 lampau**; pengecualian beat negara penerus majemuk (mis. V100 empat negara) dan saat itu semua wash lampau dipadamkan. Wash lampau **padam di pergantian jendela**, bukan di potongan segmen — jangan meneruskan semua warna sepanjang episode, dan jangan menghilangkan wash di batas segmen tanpa alasan narasi.
- **Mask dipilih menurut perubahan wilayah**, bukan kelengkapan katalog: wilayah yang berubah/subjek jendela wajib mask+warna+label (poligon Cliopatria snapshot tahun itu); wilayah latar cukup label+border. Wilayah aktif wajib terlihat kamera — panel tidak boleh menutupi sebagian besar wash aktif.

**Gerbang:** perintah: builder menulis daftar flag proxy aktif di awal render; GAGAL bila: render bertanda final dan daftar tidak kosong; kapan jalan: awal render final.

### 3.8 Fase 6 — Frame peta + still event

Frame peta dirender per shot dari shot list (fase 3). Still event (gambar panel pop-up ala CK ketuk 1) dicari/digenerate per shot: urutan §5 — gambar asli dulu, TETAPI hanya yang cocok dengan satu gaya terkunci §4 (Delacroix asli); manuskrip/naskah sezaman yang gayanya tidak cocok bukan gambar panel; bila tidak ada yang layak, Nano Banana ala Delacroix dengan cek fakta sejarah + label "AI generated". Tiap still lolos gerbang per gambar (review_kontinuitas repo; video-creator hanya skill custom-skills Muse, bukan pemilik gerbang repo ini) sebelum dirakit: sesuai lembar fakta, sesuai shot bersaudara, tanpa anakronisme yang tidak dilabeli. Label peta mengikuti L16 — cek_label_polity tahap naskah sudah lolos sebelum frame dikunci.

### 3.9 Fase 7 — BGM/SFX

Ikuti `pencipta-bgm-sfx`. Musik bebas royalti (mis. Incompetech CC BY 4.0) — **JANGAN Hans Zimmer / musik berhak cipta (Content ID)**. Daftar SFX yang harus disiapkan untuk episode ini: **SFX pop-up event** (tiap kali jendela/kartu event muncul di layar — pelan, tidak menutupi narasi); SFX transisi sapuan tahun; SFX pergantian peta/zoom bila relevan; ambience per wilayah (bed) + room tone di bawah seluruh cut — sunyi digital dilarang. Sumber dan lisensi tiap trek dicatat di ledger.

### 3.10 Fase 8 — Perakitan + subtitle

Ikuti blok map-timeline `assembly-and-delivery`. Perakit = **builder episode** yang merender frame dan audio satu pass dari shot plan (pilot: `anim_3menit.py` di folder kerja map-collage; **belum masuk skill**, lihat redoctrine-video §11). `render-video` TIDAK dipakai sebagai pemilik tahap repo ini (skill itu ada di custom-skills Muse, bukan repo atlas-chronicle). Builder yang sama dipakai semua gerbang `--builder`. Komposisi mengikuti shot list; hard cut sebagai default; subtitle mengikuti L1; loudness −16 LUFS terintegrasi pada berkas final ter-encode.

**Loudness = SATU gain untuk seluruh episode + limiter (review Opus 02:50 §16, menyatukan tiga resep lama):** gain beku episode = `-16 - vo_ref_lufs`, satu nilai untuk semua babak/segmen (gain per babak DILARANG — VO melompat antarbabak; loudnorm per potongan juga tidak dipakai sebagai gain). Kelebihan peak ditangani limiter (stem SFX dulu, lalu premaster; maks 3 retry — resep assembly-and-delivery), bukan gain kedua. [RIWAYAT: resep "loudnorm bukan gain" 2026-12-09 dan gain per babak di kode rakit lama digantikan butir ini.] Hasil ter-encode diukur ulang (`ebur128=peak=true`): I = −16 ±0,5 LUFS, TP ≤ −1,0 dBTP. VO mentah yang sudah berpuncak > −1,0 dBTP dicatat di log dan diperiksa sumbernya (clipping intersampel dari TTS, atau dari pengubahan kecepatan ke 92) sebelum mix. Animatic tidak wajib ternormalisasi.

**Status audio:** mix final ada di `assembly-and-delivery` (blok map-timeline); spesifikasi tahap mix di sana.

**Gerbang:** perintah: `ffmpeg -nostats -i <final>.mp4 -filter_complex ebur128=peak=true -f null -`; ambang: I = −16 ±0,5 LUFS, TP ≤ −1,0 dBTP (§8 keputusan 6); GAGAL bila: di luar ambang; kapan jalan: sesudah encode final, sebelum G5.

Kartu kredit penutup disusun dari ledger (musik & SFX per trek, sumber footage/foto, kredit peta, pengungkapan bagian AI) — produksi tanpa kartu kredit = paket belum lengkap.

### 3.11 Fase 9 — QC v1

Dua lapis repo: `video-qa`, `review_kontinuitas` (kewajaran frame terhadap cerita, lembar fakta, dan shot bersaudara). `video-analyzer` ada di custom-skills Muse, bukan repo ini — hanya bedah referensi bila dipakai, bukan pemilik QC. Sebelum QC teknis, jalankan **uji klaim** (aturan di skill ini; rumusan sama di video-creator custom-skills §3 bila dikonsultasikan, bukan pemilik tahap repo): tulis satu kalimat klaim per shot — apa yang shot ini nyatakan, diturunkan dari narasi + maksud shot — dan periksa frame terhadap kalimat itu termasuk **kewajaran internal** (elemen yang menyiratkan suatu keadaan harus konsisten dengan keadaan itu). Klaim tidak terbukti, atau gambar tidak wajar secara internal = **GAGAL — bukan catatan**. **Catatan ≠ lulus:** ketidakwajaran apa pun yang tertulis dalam catatan QC mengubah status shot menjadi GAGAL sampai diperbaiki — atau user menerimanya secara eksplisit di G5, dan penerimaan itu dicatat sebagai **keputusan user**, bukan sebagai kelulusan QC. **Lensa retensi Joos** (`references/lensa-retensi-joos.md`) **opsional/tidak mengikat** sebagai cek struktur tambahan (bukan benang tunggal/klimaks wajib; subjek = kondisi chaos beberapa tempat) — boleh dipakai sebagai diagnosis retensi, tidak wajib di laporan QC. Hasilnya: v1 + catatan revisi LENGKAP, **tanpa regenerate apa pun** — gambar dikunci di G4.

### 3.12 Fase 10 — Review Skipper → revisi tertarget

Tunjukkan v1 + catatan revisi + laporan QC + jam/biaya aktual. Skipper menonton dan memutuskan. Revisi hanya yang tertarget dari catatannya — bukan putaran baru. Sesudah 2 penolakan: berhenti + laporan iterasi, jangan mengulang tanpa arah baru.

## 4. Layout & kamera — butir terkunci hanya yang tercakup L12/L13; butir bertanda USULAN/BELUM diputuskan bukan aturan

- **Dua ketuk per event.** (1) Pop-up panel ala CK di atas peta: gambar + judul + tanggal + **kartu fakta** (siapa, di mana, berapa — ≤120 karakter, ≤4 baris; ≤70 karakter bila panel tampil <8 dtk; **tidak boleh memuat urutan 6+ kata yang sama dengan baris yang sedang diucapkan**; fakta hanya dari naskah sampai akhir jendela panel; mode `kutipan` untuk kutipan bersumber — DIPUTUSKAN Opus 5–9 #1, disetujui Skipper 2026-12-09 06:36; judul panel = label rel; ticker = bulan dan tahun; rel = tanggal pendek + nama event, 1 baris, ≤116 px diukur `textlength` font produksi (v6.5, rel 160 px: ruang teks x1158–1274; hitungan karakter tidak dipakai sebagai ukuran)), + SFX — BUKAN fullscreen. **Pengecualian fullscreen (L18): selingan fullscreen 3–4 dtk di dalam shot pada perpindahan antarblok atau shot statis ≥12 dtk tanpa perpindahan pasukan/lokasi, dan ep2+ sebagian shot war beraksi cerita sesudah kontak selesai maks 3 dtk — rel + subtitle tetap terlihat, tidak menutupi kontak/pasukan/panah; aturan lengkap L18. Selama arc rel tampil penuh; panel Delacroix dinamis melayang (ukuran panel mengikuti `story-and-shots` §"Aturan still episode 2+" (ep1 560×315 dinamis; ep2+ uji panel besar di 1080p, ukuran final menunggu vonis mata; menyusut menghindari subjek keras, di war boleh di bawah lantai 440 sampai lebar 320 skala ep1)) di atas peta dengan caption bar nama+tahun satu baris di bawah panel (L18).** (2) Segmen peta: zoom ke wilayah, border muncul untuk polity aktif + tetangga, panah/jejak bergerak.
- **Kartu pop-up event di segmen peta.** Tiap kali event terjadi di peta, muncul kartu pop-up ala CK (gambar + judul + tanggal + kartu fakta, + SFX). Teks panel = **kartu fakta** (bukan salinan baris narasi — salinan itu sudah tampil di subtitle; kutipan bersumber memakai mode `kutipan` di panel v6.5, dengan atribusi di layar; per L6 — kutipan karangan dilarang). **Kartu kutipan (L27): maks 2 kartu kutipan sobekan kertas per episode, subtitle disembunyikan selama kartu tampil; kartu kutipan hitam dilarang.** Bentuk kartu = panel posisi dinamis (butir panel di bawah; ukuran panel mengikuti `story-and-shots` §"Aturan still episode 2+" (ep1 560×315 dinamis; ep2+ uji panel besar di 1080p, ukuran final menunggu vonis mata; menyusut menghindari subjek keras, di war boleh di bawah lantai 440 sampai lebar 320 skala ep1)). Pemilik teks panel tetap **story-and-shots** (tulis di shot_plan.json, gerbang G-teks; `sumber_baris` wajib; rel ≤1 baris). **Gambar kartu HARUS beda tiap event** — jangan pakai gambar yang sama terus. Gambar kartu = gambar asli event itu bila ada (satu gambar asli per jendela); bila TIDAK ADA gambar asli untuk event/sub-event itu, **GENERATE still** dalam SATU gaya yang dikunci untuk seluruh episode (berlabel 'AI generated'). Footage TIDAK wajib. **JANGAN bergantian memakai lukisan asli yang beda gaya.** Crop/zoom berbeda dari lukisan yang sama TIDAK cukup. SATU gaya untuk semua kartu dalam satu episode. Aturan gaya DIPUTUSKAN Skipper 2026-12-08: **satu gaya = lukisan asli Delacroix + still AI ala Delacroix** (lukisan minyak Romantis, palet oker/emas hangat). **Gerak panel — DIPUTUSKAN Opus 2026-12-08 (delegasi Skipper):** semua panel memakai Ken Burns pelan arah bervariasi (zoom 0,3–0,6 %/dtk, skala total 1,04–1,10, pan maks 6 % lebar slot, sine in-out; dua panel berurutan beda jenis gerak); panel tampil >24 dtk wajib reframe crop detail 1,4–1,6× dari still yang sama; ±12–15 panel jangkar (maks 1/segmen) parallax dua lapis; artefak asli tidak pernah diparallax. Nilai lengkap di `format/v6.5.json` episode blok `panel_gerak`.
- **Zoom in/out harus halus.** fps render dinaikkan (10 fps → 30 fps) + easing halus; zoom patah-patah = cacat.
- **Subtitle wajib.** Tes berikutnya memakai VO + subtitle (bukan video bisu); subtitle mengikuti VO yang sudah direkam. **Ep2+ bentuknya subtitle A plakat perkamen terkunci 2026-12-22 21:17 (§Subtitle A), bukan band cokelat ep1/B klasik krem outline/C tinta halo.** **Tanda baca dan pemecah baris (review animatic 3 menit S3, 2026-12-09):** (1) pembentuk cue mempertahankan "—" dari naskah, atau menggantinya dengan koma. Tanda pisah tidak pernah dibuang tanpa pengganti, termasuk di batas antar-cue (kasus nyata: "stood at its centre the richest city", "1198 the very day", "a bull from Rome it was men", "al-Mansur a boy of twelve", "Egypt / and Egypt had a new sultan"). (2) Tidak ada baris subtitle < 2 kata, termasuk baris terakhir cue (yatim nyata: "them" SH020, "ground" SH021, "it, from 1198 to 1210." SH011): pindahkan kata dari baris sebelumnya. (3) Baris tidak dipecah di antara kata kerja dan objeknya, atau di antara preposisi dan objeknya. (4) Pecah baris diutamakan di tanda baca.

**Gerbang:** perintah: `python3 cek_subtitle.py --srt <berkas.srt> --naskah <naskah-terkunci.md>` (skrip ADA: `atlas-chronicle/arsip/docs/map-collage-events/scripts/cek_subtitle.py`, diverifikasi 2026-12-10; **format naskah yang dibaca (rev. 2026-12-10, perbaikan tes 30 dtk butir 5):** bullet `- **S001** — teks`, bullet v3.4.x `- **V001** [anotasi] — teks` (ID V + sufiks huruf, mis. V015a), dan tabel §10 script-forge `| V001 | bab | teks | …` (kolom teks dicari dari kepala tabel `| ID | … | Narasi … |`). Tidak perlu salinan konversi V→S lagi. Terverifikasi: naskah v3.4.3 249/249 baris V terbaca, v3.3 355/355 seperti dulu, fragmen tabel V001–V004 uji 30 dtk LOLOS mode plan dan mode SRT); ambang: setiap "—" naskah muncul sebagai "—" atau "," pada posisi yang sama di teks cue gabungan; 0 baris < 2 kata; GAGAL bila: salah satu dilanggar. Butir (3) tidak bisa dicek andal tanpa pengurai kalimat, jadi dicek mata pada `cek_subtitle --daftar-pecah` (daftar semua titik pecah tanpa tanda baca). Kapan jalan: setiap kali SRT dibentuk, sebelum burn-in.
- **Daftar timeline punya masking sendiri: rel itu sendiri.** Rel abu hangat (84,74,62) opacity 80% di atas peta adalah masking-nya — peta tampak samar di bawah rel, teks krem tetap terbaca. Subtitle memakai kotak cokelat-hitam solid sendiri (lihat butir timeline di atas).
- **Perilaku rel — DIPUTUSKAN Opus 2026-12-08 (delegasi Skipper; prinsip: tidak membosankan, menarik visual).** Rel bergerak **per langkah**: saat event baru aktif, LIST naik **44 px dalam 400 ms (12 frame), easing ease-out cubic, lalu diam** — bukan gerak kontinu (gerak kontinu terlepas dari event, menyulitkan membaca dan merusak sinkronisasi). Entri baru slide naik + fade in di slot bawah, mulai 3 frame setelah langkah dimulai; slot highlight tetap diam di bawah; event lama naik satu baris dan jadi biasa; entri teratas TIDAK dipudarkan — tidak ada masker gradien (12/12 baris tampil penuh, tampilan yang disetujui Skipper 2026-12-10; tanpa masker gradien); baris teratas hilang (klip keras) saat tepi atasnya melewati batas list y=60, tepat di bawah tepi sobek kepala zoom in. **Status builder (2026-12-10):** DIIMPLEMENTASIKAN di `anim_3menit.rail_anim_at()`/`rail_layer()` + `rail2.rail_fam(anim=…)`: langkah 44 px/400 ms ease-out cubic (n×44 px/500 ms bila beberapa entri baru sekaligus), daftar diklip keras di y=60 dan di tepi atas kotak slot, kotak slot diam, isi slot lama pudar dalam 3 frame lalu isi baru fade-in mulai frame ke-3, crossfade kepala 400 ms, crossfade mode 400 ms. Cue langkah = `t_mulai_s` shot (spesifikasi E6-i menyebut `t_mulai_s + onset_s`; dipakai `t_mulai_s` supaya slot aktif tetap = event panel/kartu yang tampil — `cek_rel` butir (1) — dan langkah tidak pernah jatuh di jendela crossfade). Klip cek dengan crossfade nyata dibuat 2026-12-10 dan DISETUJUI Skipper 2026-12-10 ("Dah bagus itu" — klipA_ganti_mode_nyata_40-55dtk.mp4). **Opasitas rel 80% (DIPUTUSKAN Skipper 2026-12-10 19:10, R6: nilai skill menjadi acuan):** `rail2.RAIL_ALPHA` = 204 (80%) dan `format/v6.5.json` `rel.geometri.latar.alpha` = 204,. Event rapat (≥2 event dalam ≤1,2 dtk): satu langkah n×44 px dalam 500 ms. **Tanpa thumbnail** — diganti **strip warna KELUARGA 4 px** di sisi kiri tiap entri (warna keluarga event, L15; bukan warna wilayah polity). **Event masa depan DISEMBUNYIKAN** (rel terisi pelan-pelan, ±3 event/mnt, penuh 12 baris setelah ±4 mnt — rel yang terisi bertahap adalah penanda kemajuan). Gaya tulisan mengikuti referensi `referensi/timeline-lviv-referensi.jpg` (editorial: tahun tebal di spine, tipografi bersih). Nilai lengkap di `format/v6.5.json` episode blok `rel`.
- **Rel dua mode menurut zoom (v6.5; desain Opus 2026-12-10, mockup verifikasi §9 disetujui Skipper; ambang 4,0 dtk DIPUTUSKAN Skipper 2026-12-10 15:15; pergantian divonis "tidak mengganggu" 15:53).** Mode rel diturunkan dari plan, tanpa field baru: shot ber-`mt.kamera.zoom` ≤ 1,1 (Z1) yang termasuk **rangkaian shot Z1 berturut-turut berdurasi ≥ 4,0 dtk** = mode **zoom out**; selain itu **zoom in**. `mt.kamera.zoom` yang dipakai = zoom kamera tenang shot itu; `transit_z` (lompatan jauh lewat Z1,4), `sapuan_bab`, dan gerak kamera di dalam shot (mis. SH010 Eropa → stepa) **tidak memicu**. Ganti mode = **crossfade isi rel 400 ms yang SELESAI tepat di `t_mulai_s` shot pertama mode baru** (berjalan t−0,4…t); isi rel dibekukan selama jendela itu, sehingga langkah rel/titik baru pada cue shot baru tidak bertumpuk dengan crossfade. **Lebar rel (160 px), area peta, kamera, pusat, panel, dan marker TIDAK PERNAH berubah karena mode** — yang berganti hanya isi kolom 160×623 (mockup §9(vii): hash area peta x<1120 identik). Plan v3.3: 13 rangkaian zoom out, 169,449 dtk = 8,05%, **24 pergantian/episode**; SH112 (3,907 dtk) tetap zoom in. Plan yang dibangun ulang (v3.4.3, termasuk jeda S7) menghitung ulang angka ini — gerbang memakai plan terkini, bukan tabel lama. Catatan: vonis 15:53 dijatuhkan atas klip mockup yang berganti seketika; crossfade 400 ms hasil implementasi diperlihatkan ke Skipper 2026-12-10 dan DISETUJUI ("Dah bagus itu"). **Gerbang:** `cek_rel` butir (6)–(10) (map-collage-events §7); GAGAL bila mode per frame ≠ aturan, atau crossfade belum 100% di `t_mulai_s`.
- **Urutan rel saat tanggal mundur (DIPUTUSKAN Skipper 2026-12-09 20:31–20:32, K3=C).** Rel mengikuti urutan tayang (L6 membolehkan menyusun ulang urutan). Entri yang tanggal mulainya lebih awal dari tanggal terbesar yang sudah tampil di rel dalam bab yang sama ditandai `rel.kilas_balik: true` oleh pembangun plan, dan tampil dengan **penanda visual kilas balik**. Pembandingan memakai `tanggal_presisi`: rentang yang tumpang (mis. "1200" vs "17 Feb 1200") bukan kilas balik. Kasus nyata: "17 Feb 1200" tampil di bawah "24 May 1201 · Theobald Dies" tanpa penanda dan terbaca sebagai salah. **Bentuk visual penanda:** label babak dari tanggal entri itu sendiri (ep1: "PRE FALL" / "THE FALL" / "POST FALL"; episode lain nama babak tahunnya), Alegreya Sans Bold 10 emas (245,190,50), dijangkar di bawah slot aktif — lihat butir "Penanda kilas balik" di bawah (mockup v2 + mockup 2-mode §9). **Bentuk di DAFTAR DIPUTUSKAN (Skipper 2026-12-10 18:39, opsi A):** penanda (label fase entri, N1 = A) sesudah tanggal — bentuk penuh terukur LOLOS semua 18 baris nyata (terukur dengan "PRE FALL" sans_b 10 = 37,0 px: terburuk "17 Feb 1200" 99,6 px ≤ 116, 18/18 LOLOS; `pengukuran-kepala-final.md` §v. Diukur ulang dengan label fase per entri, N1 = A, 2026-12-10 malam: terburuk tetap "17 Feb 1200" + "PRE FALL" 99,6 px; "Nov 1207" + "POST FALL" 93,8 px; "Apr 1204" + "THE FALL" 87,6 px; 18/18 ≤ 116). Opsi B (di baris nama) gagal 6/18 baris; opsi C (hanya di slot) menyembunyikan sinyal dari daftar. **Cermin H-8 (script-forge §4.6, ditanam 2026-12-10):** tag rel `kilas_balik` mengikuti penanda mundur H-8 di naskah — bila baris premis melompat mundur, entri rel wajib `kilas_balik: true`; penanda mundur terucap dan tag rel wajib sejalan (salah satu ada tanpa yang lain = FAIL di G3).

**Gerbang:** perintah: cek baru di `rencana_cek.py` (BELUM ADA) + `cek_rel` butir (4); GAGAL bila: entri memenuhi syarat kilas balik tanpa `kilas_balik: true`, atau sebaliknya; kapan jalan: setiap lint plan.
- **Tahun kini judul babak rail dari tanggal cerita.** Tahun kini yang menentukan judul babak di header rail (ep1 satu kosakata PRE FALL / THE FALL / POST FALL untuk kepala, bar, dan penanda kilas balik; episode lain memakai nama babak tahunnya sendiri) diambil dari **tanggal cerita** shot itu — tanggal dalam alur yang sedang diceritakan — BUKAN dari tahun literal entri rel. Entri rel boleh membawa tahun literal yang jauh dari tanggal cerita (acuan silang, tahun revisi, peristiwa yang dirujuk), dan tahun itu tidak boleh membalik judul babak rail. Kasus nyata: fungsi tahun renderer `yr()` literal memberi ev_038 "Liber Abaci Revised" (ticker "1228") tahun 1228,5 di SH088 (t=523,783), padahal "1228" itu tahun REVISI dan isi ceritanya tentang 1202 — aturan literal membuat judul melompat BEFORE→AFTER di SH088 lalu kembali BEFORE di SH089 (kini 1202,7). **Gerbang:** judul babak rail dihitung dari tanggal cerita per shot; GAGAL bila judul berubah tanpa perpindahan tanggal cerita. **Implementasi (mockup 2-mode §9 (viii); akibatnya DITERIMA Skipper 2026-12-10 15:53 "apa adanya"):** tahun kini = tahun beat aktif TERAKHIR (`mt.rel.aktif`) yang bukan `rel.kilas_balik` dan bukan `rel.lompat_maju`, tahun ≥ 1198 — aturan "beat terakhir", BUKAN "maks-sejauh-ini". Tahun satu event = `event.rel.tahun_cerita` bila plan membawanya (opsional), selain itu `rail2.yr()` atas ticker: bulan Inggris atau Indonesia → awal bulan; tahun saja/musim → tahun + 0,5; tanpa tahun → tidak ada (BUKAN 1204 diam-diam). ev_038 ("1228", `lompat_maju`) terlewati, sehingga kini SH088 = 1202,5. Akibat pada plan v3.3: judul babak rail berganti 6× (kedip SH131 dan SH347) dan kini turun 10× — fakta, bukan cacat (dihitung ulang 2026-12-10 sesudah koreksi parser bulan Inggris `yr()` — DITERAPKAN, Skipper "sesuai saran Opus": kini turun **12×** pada plan v3.3 — SH020, SH044, SH072, SH082, SH110, SH131, SH155, SH198, SH251, SH269, SH289, SH347; parser lama memberi 10×. SH169 hilang karena itu artefak bug ("May 1204" terbaca 1204,5) — BENAR, angka lama jangan dikembalikan; SH082/SH155/SH198 muncul karena May/December kini terbaca benar. Pergantian judul fase tidak berubah oleh koreksi ini (pasca-prolog: SH128, SH131, SH133, SH213, SH347). Aturannya tidak berubah). Prolog (sebelum SH013): kini = sapuan linear 1198→1204 (warisan v5; pointer topik tidak bertanggal). **Status builder (2026-12-10):** `rail2.yr()` dwibahasa tak peka huruf + `rail2.tahun_cerita()` (patch E2); `anim_3menit.kini_at()` menerapkan aturan beat terakhir dari plan PENUH — kini SH088 = 1202,5 (terverifikasi).
- **Penanda kilas balik: label babak dari tanggal entri itu sendiri** (ep1: "PRE FALL" / "THE FALL" / "POST FALL"; episode lain nama babak tahunnya), jangkar y=593 di slot varian D. Penanda visual kilas balik di rel memakai **label babak dari tanggal entri itu sendiri** (tanpa panah), kosakata sama dengan header rail: tahun entri < 1204,25 → "PRE FALL"; 1204,25 ≤ tahun < 1205,0 → "THE FALL"; tahun ≥ 1205,0 → "POST FALL" (batas = segmen `rel.zoom_out` v6.5, sama dengan judul fase). Tahun entri = `event.rel.tahun_cerita` bila plan membawanya, selain itu `rail2.yr()` atas tanggal entri (tahun saja → +0,5: "1204" = 1204,5 → THE FALL; "Apr 1204" = 1204,25 → THE FALL). Entri tanpa tahun: penanda tidak ditebak, gerbang GAGAL. Label konstan menyatakan fakta salah untuk entri kilas balik bertanggal lain, bertentangan dengan L6. Implementasi: `rail2.penanda_kilas_balik()` (2026-12-10 malam). Alegreya Sans Bold 10, emas (245,190,50) — kontras 5,07:1 di atas latar rel. Renderer produksi WAJIB menggambarnya di **kedua mode** — renderer v6.4 tidak menggambar penanda sama sekali. Posisi: `(x_teks_slot, y_pusat_slot + hh/2 + 4)` = **(1158, 593)**, dengan `hh` = tinggi KONTEN slot aktif = **46 px** pada slot varian D (label keluarga dicabut dari slot); BUKAN tinggi potongan kertas, dan BUKAN 58 px (tinggi strip v6.4 yang membawa label keluarga → y=599, kini usang). Penanda jatuh di luar kotak slot (kotak berakhir y=589), di atas latar rel; glif berakhir ±y606, utuh di atas pita subtitle (y=623). Bukti bug lama: versi pertama memakai tinggi potongan sehingga teks jatuh di y~619. Entri kilas balik yang sudah naik ke daftar: label babak entri itu sesudah tanggal. **Gerbang:** penanda tampak utuh (alpha ≥ 200, seluruh glif di atas y=623, di dalam x ≤ 1280) di setiap frame sampel entri `kilas_balik`; GAGAL bila penanda tidak digambar, terpotong pita subtitle, terpotong tepi kanan, atau teks penanda menyatakan babak yang berbeda dari tanggal entri (`cek_rel` butir (4), dari teks yang dicatat `rail2`; terverifikasi 2026-12-10 malam atas 18 entri kilas balik nyata plan v3.3: 18/18 benar, ); kapan jalan: bersama `cek_rel`.
- **Peta v4 TERKUNCI — cat air hijau, laut = kertas, tanpa border.** Dasar kertas perkamen (238,229,208) (konstanta; tampak sesudah grading ±(242,231,197), log v4); darat SATU wash cat air hijau zaitun teredam — pigmen (168,184,128), tampak ±(186,189,150) — dengan tepi pigmen tidak rata dan relief hillshade halus dari data nyata SR_50M Natural Earth (pegunungan menggeser pigmen ke cokelat-zaitun, bukan tan gurun); **laut TANPA WARNA** (kertas polos; penanda air hanya water-lining 2 garis tipis + label samudra serif slate + graticule antik); **tanpa bingkai piano-key dan tanpa garis tepi globe tebal** (meridian graticule ±180° tetap tergambar tipis, sehingga oval dunia samar terlihat — begitulah render v4 yang disetujui); **garis batas polity TIDAK digambar di peta dasar** — hanya garis pantai yang tampil (DIBALIK 2026-12-08 dari "garis batas SEMUA polity tetap digambar"). **HANYA wilayah ber-event yang diwarnai, masing-masing satu warna bold BERBEDA** (bukan satu terakota — DIBALIK 2026-12-08): Angevin kobalt (46,92,168), Byzantine ungu Tirus (122,52,132), Ayyubid oker emas (214,152,32), Khwarezmid teal (22,128,118), Sena rose madder (204,62,108), Great Jin vermilion (206,72,38), Champa kuning kadmium (226,186,24 — WAJIB kuning karena hijau daun tenggelam di darat hijau), Southern Song hijau hutan GELAP (34,110,60 — ditambahkan 2026-12-09 atas perintah Skipper, revisi kesalahan: Song adalah subjek event Kaixi tapi tidak pernah diwarnai; hijau GELAP dan jenuh, berbeda dari hijau daun yang tenggelam — cek mata Skipper). **Warna-warna ini memperjelas border wilayah ber-event — BUKAN legenda negara mana dan mana (diputuskan Skipper 2026-12-08).** **Aturan wilayah event:** warna diberikan untuk polity yang menjadi SUBJEK/pelaku event yang dinarasikan, bukan hanya lokasi/targetnya — daftar 8 awal adalah set uji, bukan daftar tertutup. Polity yang menjadi SUBJEK event dengan wash (daftar EVENTS render script) wajib punya mask + warna + label; bila tidak ada = GAGAL. Polity non-event di `polity_aktif` hanya mendapat border (garis-v4) + label dinamis (L16); k untuk polity tanpa mask diabaikan mesin dan tidak boleh ditulis di `k`. Untuk event perang dua pihak (mis. Kaixi: Song menyerang Jin), KEDUA pihak diwarnai (k=1) pada shot event itu. Identitas negara/wilayah dibaca dari **label nama polity kecil langsung di peta, ala CK3** — dirender mesin peta sebagai lapisan label (teks kecil di dalam wilayahnya, bukan di legenda). Tiap wilayah berwarna wajib memuat label namanya; wilayah berwarna tanpa label nama = GAGAL di QC. Wilayah aktif tampil penuh (k=1), lampau diencerkan ke 0,45, masa depan = darat pucat biasa. Satu mawar kompas di Pasifik Selatan (−125°, −38°); **garis rhumb TIDAK dipakai** (risiko terbaca sebagai rute saat zoom). Kesan old dikurangi supaya warna event tetap pop: foxing 10 bercak tipis, sepia 8%, tepi gosong 0,18/120 px satuan desain (= 180 px di 4K); tekstur kertas + graticule antik + font Alegreya tetap. Base: `peta-dunia-1204-plain-v4.png` + `peta-dunia-1204-event-v4.png` + `peta-dunia-1204-event-v4-tanpa-label.png` (3840×2160) + `mask-*-v4.png` + `garis-v4/` (134 mask border + `indeks.json` tetangga) + `overlay-m1-v4.png` + `overlay-m2-v4.png`; skrip `render_peta_dunia_1204_v4.py`; BORDER_tampak terukur (126,119,93). **Warna per pihak L19 mengalahkan daftar ini bila dua pihak berperang seframe sewarna/nyaris sewarna — wajib pilot: Kingdom of France vs Angevin Empire beda warna kuat, maks dua warna kuat per frame.**
- **Label polity bernama kota ditulis nama polity lengkap (DIPUTUSKAN Skipper 2026-12-09 20:31–20:32, K4=B).** Polity yang namanya sama dengan nama kota dilabeli dengan bentuk polity lengkapnya: **"Kingdom of Jerusalem"**, bukan "Jerusalem". Aturan yang sama berlaku untuk polity sejenis berikutnya (Antioch, Tripoli, dst.): teks label = nama lengkap polity dari lembar fakta. Alasan: penonton membaca "Jerusalem" sebagai kota, padahal kota itu Ayyubid sejak 1187 dan kerajaannya beribu kota di Acre. Label dinamis yang tampak di dekat marker kota lain tetap tunduk pada tag tertambat (map-collage-events §3, B1-c): marker tanpa tag-nya tidak boleh tampak, sehingga bintang tak bertag tidak bisa dipinjam label polity tetangga (kasus f5370: "Jerusalem" di atas bintang Fustat).

**Gerbang:** perintah: cek tambahan di `cek_label_polity` (BELUM ADA sebagai cek teks): teks label ∈ daftar nama lengkap; GAGAL bila: label polity bernama-kota memakai nama kota saja; kapan jalan: bersama `cek_label_polity`.
- **Label polity tidak boleh di atas wash polity lain (temuan PENAHAN review Opus asli S1 v9, 2026-12-12; diperbaiki v10, vonis (A) TERIMA).** Kasus nyata: label "Kingdom of Jerusalem" terbentang di atas wash emas Ayyubid tanpa leader (SH020 t=123,77–131,94), sementara label "Ayyubid Sultanate" tidak tampil sama sekali di SH015–SH024 (label baked tertutup panel di SH015–SH021, tertutup kliping di SH022–SH024, alpha 0,00) — penonton membaca wilayah emas (termasuk Mesir) sebagai Kingdom of Jerusalem padahal VO membedakan kedua pihak. Gerbang (b) meloloskannya karena hanya menguji label tampil/tidak. **Aturan:** penempatan label dinamis ber-leader diperiksa terhadap mask wash polity yang di-wash di shot-shot label itu (`mask-*-v4.png`, `mt.k` > 0), kecuali polity label itu sendiri (label boleh duduk di wash-nya sendiri — yang dinilai titik jangkarnya; kotak label boleh meluber ke laut/wilayah tak ber-wash). Bila tidak ada penempatan bebas dari wash polity lain, label DISEMBUNYIKAN (lebih aman daripada salah tunjuk). Entri manifest boleh menyatakan `arah_utama` [dx, dy] (arah diutamakan, mis. ke laut terbuka), dicoba dulu di semua mult sebelum urutan standar. Label dinamis hanya tampil bila kamera membingkai jangkarnya; jangkar di tepi frame sampai label terpotong → ditekan untuk shot itu (`tampil: False`, kasus Jerusalem SH014). Polity ber-wash yang label baked-nya tertutup panel/kliping di shot-shot wash-nya WAJIB mendapat label dinamis di titik wash yang bersih (kasus Ayyubid SH015–SH024, jangkar titik-di-wash). **Implementasi:** `anim_3menit._dyn_specs_union()` + `_wash_mask()`/`_box_kena_wash()`; polity tanpa spec dilewati dengan WARN. **Pengecualian geser (Opus review v10):** jangkar boleh digeser >0,5× tinggi huruf dari centroid (LOLOS-PENGECUALIAN di `cek_label_polity`, gerbang diperbaiki sesudah v10) bila centroid tertutup di seluruh jendela tampil + jangkar di wash sendiri + kotak label tidak menyentuh wash polity lain; uji negatif wajib GAGAL: centroid bebas tetapi label digeser, dan jangkar di luar wash. **Gerbang:** `cek_label_dinamis_tampil` + `cek_label_polity` + cek mata shot wash; GAGAL bila label polity duduk di atas wash polity lain tanpa leader, atau polity ber-wash tanpa label terbaca di shot wash-nya.
- **Nama kota di VO tidak otomatis memicu label kerajaan (temuan Opus review v10, utang v11).** Kasus: SH016 VO "the Muslim power that held Jerusalem" menyebut KOTA-nya, tetapi label "Kingdom of Jerusalem" tampil (berasal dari teks shot/cue memuat kata "Jerusalem") padahal kerajaan Tentara Salib itu baru disebut di SH020. **Aturan:** label polity bernama kota hanya tampil di shot yang VO/teksnya memang menamai POLITY-nya, bukan sekadar kotanya; sebutan kota saja tidak memicu label kerajaan. Perbaikan v11: Jerusalem `tampil: false` di SH016, dipertahankan di SH020. **Gerbang:** cek mata + manifest: tiap entri label polity bernama kota menunjuk baris VO yang menamai polity-nya; GAGAL bila label tampil hanya karena nama kota disebut.
- **Daftar timeline event — DI KANAN, penuh, rel 160 px (v6.5; v6.4: 224 px).** Daftar vertikal event (tahun + label singkat, tanpa thumbnail — ruang tidak muat) di KANAN peta, penuh dari atas ke bawah (full height), rel abu hangat (84,74,62) opacity 80% dengan teks krem, lebar 160 px (12,5% dari 1280); daftar tampil di mode zoom in dan disembunyikan di mode zoom out (K12) — keputusan Skipper 2026-12-08 (layout v4 yang menaruh timeline di kiri SALAH). Event aktif disorot dan TETAP TERLIHAT. Ini daftar dokumenter, BUKAN panel quest (tanpa nomor urut gaya game, tanpa kotak panel permanen). **Bagian bawah layar juga dipotong untuk subtitle** — kotak subtitle 97 px, cokelat-hitam (38,30,22) solid, tepi-ke-tepi di bawah area peta dan terpotong di rel timeline; dua baris sama 22 px krem, terpusat sebagai blok.
- **Panel pop-up posisi dinamis per shot menghindari subjek keras (ukuran panel mengikuti `story-and-shots` §"Aturan still episode 2+" (ep1 560×315 dinamis; ep2+ uji panel besar di 1080p, ukuran final menunggu vonis mata; menyusut menghindari subjek keras, di war boleh di bawah lantai 440 sampai lebar 320 skala ep1); vonis war Skipper 2026-12-21 14:00 WIB) [menggantikan 640×360 v0.3.52 dan 830×467 lama; bukan kiri/bawah-kiri terkunci].** Isi: gambar + kolom info dengan rasio 2:1; kartu perkamen dengan border sepia 2 px radius 10; kolom info perkamen (246,239,222) opacity 80%, teks 100%; judul Alegreya 25 bold, tanggal Alegreya Sans Medium 13 terakota huruf besar, deskripsi Alegreya 16, kredit Alegreya Sans 11.
- **Font sistem: Alegreya + Alegreya Sans.** Serif hanya untuk konten historis (judul + deskripsi panel); tanggal memakai Alegreya Sans — Medium 13 px di panel dan rel, Bold 18 px huruf besar di ticker (nilai berlaku di `format/v6.5.json`); subtitle ep1, label rel, legenda, dan kredit memakai sans regular; subtitle ep2+ Alegreya 24 px/1080p di plakat perkamen A (§Subtitle A). DejaVu hanya stand-in mockup, bukan font produksi.
- **Daftar timeline memuat 10–20 event (tidak boleh sepi) — perilaku seperti feed/chat.** Isi dari inventaris event episode — termasuk event negara lain di tahun yang sama, bukan hanya sub-event jendela aktif. **Event aktif/current DIPATOK di slot paling bawah; highlight-nya DIAM di situ, tidak bergerak ke atas. Yang bergeser ke atas adalah LIST-nya** — event baru masuk dari bawah, event terlama di atas hilang bila terdesak event baru. Di mockup v6.4 event masa depan tidak tampil dan spine berhenti di titik aktif — **DIPUTUSKAN Opus 2026-12-08: event masa depan disembunyikan** (lihat butir perilaku rel di atas). Kapasitas tampak 12 baris di mode zoom in (baris 44 px, `list_top` 60, pusat baris teratas y82, slot aktif y566; v6.5). Di mode zoom out daftar disembunyikan dan diganti 7 jalur cerita (K12). **Catatan:** rel terisi bertahap dari 1 baris — aturan "rel memuat 10–20 event" di review_kontinuitas berlaku untuk rel yang sudah terisi (±4 mnt), bukan di awal episode.
- **Dua ketuk berlaku per event, bukan hanya per jendela.** Tiap event (termasuk sub-event dalam satu jendela) mendapat pop-up panel ala CK saat event berganti — urutannya: pop-up muncul (event aktif, timeline diperbarui) → garis dot ke lokasi → panel mengecil/memudar → peta. Bila lokasi berbeda, event diberi logo/marker sendiri di peta. Untuk sub-event dalam satu jendela yang sama, tiap sub-event memakai gambar yang BERBEDA (satu gaya; generate bila tidak ada gambar asli).
**Kartu pendamping (DIPUTUSKAN Skipper 2026-12-09 20:31–20:32, K2=B):** satu entri rel per event yang punya tanggal + tempat + tindakan sendiri di lembar fakta. Panel/still tambahan yang menguraikan event yang sama (orang yang hadir, akibat langsung di tempat yang sama) adalah **kartu pendamping**: gambar berbeda tetap wajib, tetapi tanpa entri rel baru dan tanpa langkah rel. Di plan, kartu pendamping ditulis `event.rel: null` + `event.pendamping_dari: <id event induk>`, dan ticker = ticker induk. Pilot Écry (ev_004–ev_010, sebelumnya tujuh entri "28 Nov 1199") menjadi 2 entri rel: "28 Nov 1199 · Écry" dan "1198–1199 · Fulk preaches". Panel lain menjadi pendamping.
**Pendamping meneruskan tag + marker induk (perbaikan tes 30 dtk, 2026-12-10 butir 2).** Panel pendamping yang menyambung langsung panel induknya (atau sesama pendamping induk yang sama), di lokasi dan dengan teks tag yang sama, TIDAK menempel ulang tag lokasi dan TIDAK berdenyut ulang. Seluruh rantai memakai SATU tag: gambar, offset beku, dan slap panel induk (masuk + 0,2 dtk). Tag itu padam di akhir panel terakhir rantai. Marker tetap tampil tanpa slap. Cincin denyut tetap sekali per event (§4 #7). Alasan: tag yang di-slap ulang bertumpuk dengan tag induk yang sedang memudar (dua CONSTANTINOPLE di f256 uji 30 dtk Opus; `cek_leader` GAGAL 6 px > 2 px). Implementasi: `anim_3menit.TAG_RUN` / `_tag_rantai`. Offset beku per kunci (lokasi, tag) selalu dihitung dari panel PERTAMA berkunci itu, supaya chunk render paralel tidak membekukan offset yang berbeda (R4). **Gerbang:** `cek_leader` + `cek_tag_terdekat` per shot; GAGAL bila dua tag berteks sama bertumpuk di frame ganti panel. Terverifikasi pada plan uji 30 dtk (2026-12-10). Kapan jalan: bersama B1-a.

**Gerbang:** perintah: cek baru di `rencana_cek.py` (BELUM ADA); GAGAL bila: dua entri rel berturut-turut punya tanggal + tempat sama tanpa salah satunya pendamping, atau `pendamping_dari` menunjuk event yang tidak ada/tidak berrel; kapan jalan: setiap lint plan.
- **Transisi panel → peta (ala CK3).** Pop-up panel muncul di atas peta; garis dot digambar dari panel menuju lokasi event di peta; panel mengecil (scale down ±1 dtk) lalu memudar dan hilang, garis dot memudar beberapa detik kemudian; marker/logo event TETAP di lokasi. **Waktu masuk (diputuskan Opus 2026-12-08):** panel masuk pada `onset_s + offset_s − 0,20 dtk` dengan crossfade 400 ms; transisi antar-panel crossfade 12 frame (400 ms). Referensi: `referensi/ck3-event-referensi.jpg`. **DIPUTUSKAN Opus 5–9 #7, disetujui Skipper 2026-12-09 06:36:** kilasan lokasi 0,6 dtk SEBELUM panel muncul **dilarang** (melanggar toleransi sinkron −0,40 dtk); posisi panel **dinamis per shot** menghindari subjek keras **DISETUJUI** (panel posisi dinamis, bukan tetap di kiri; ukuran panel mengikuti `story-and-shots` §"Aturan still episode 2+" (ep1 560×315 dinamis; ep2+ uji panel besar di 1080p, ukuran final menunggu vonis mata; menyusut menghindari subjek keras, di war boleh di bawah lantai 440 sampai lebar 320 skala ep1), dan lokasi/subjek keras dijaga lewat pemilihan slot panel + kamera, butir "Kamera saat panel tampil"); **cincin denyut** di ujung garis titik **DISETUJUI**, sekali per event. **Amandemen 7c (disetujui Skipper 2026-12-09 06:36):** bila event berikutnya ≥16 dtk lagi, panel ditahan **12 dtk** (jangkar 16 dtk) lalu fase peta; bila <16 dtk, aturan lama (tahan min 6 dtk). Hasilnya peta terlihat ±41% durasi. **Cara ukur min 6 dtk dan shot pendek (perbaikan tes 30 dtk, 2026-12-10 butir 6b).** Butir ini hanya menuliskan Opus keputusan 1–4 (c) yang sudah terkunci ("panel kedua menunggu atau digabung") dan sudah dijalankan `build_shot_plan` sejak v3.3 (plan pilot: 25 panel `menunggu`, 5 `gabung-artefak`).
  - **Cara ukur:** 6 dtk diukur dari `masuk_s_aktual` panel ke `masuk_s_aktual` panel berikutnya. Crossfade 400 ms TIDAK dihitung. Panel pendamping dihitung sebagai panel.
  - **Shot pendek:** bila baris/shot lebih pendek dari 6 dtk sehingga panel berikutnya datang < 6 dtk sesudahnya, keputusannya diambil di PLAN, bukan di builder. Ada dua jalan:
    - panel berikutnya MENUNGGU sampai `masuk_s_aktual` sebelumnya + 6,0 (`sinkron_keputusan: menunggu`, `tunggu_dtk` dicatat; toleransi masuk −0,40/+0,10 tidak berlaku untuk panel yang menunggu);
    - panel berikutnya DIGABUNG ke panel sebelumnya (`tampil_dtk 0`, rel tetap melangkah), bila menunggu akan melewati akhir narasinya sendiri.
  - **Kasus nyata (uji 30 dtk):** panel V003 tampil 5,60 dtk di kedua versi. Kowalski SH03 = 5,60. Opus V003 = 5,603 — plan Opus menulis 6,003 karena crossfade ikut dihitung.
  - **Pengecualian shot pendek — DISETUJUI Skipper 2026-12-10 20:58 ("6b. Izinkan"); pengecualian yang disetujui atas min 6 dtk yang terkunci, bukan pencabutannya:** **panel mengikuti durasi shot bila shot < 6 dtk.** Panel milik shot yang durasinya (`t_selesai_s − t_mulai_s`) < 6,0 dtk boleh tampil < 6 dtk TANPA menunggu, asal panel berikutnya masuk tidak lebih awal dari akhir shot itu − 0,40 dtk (panel tidak dipotong di tengah shot-nya sendiri). Di luar itu aturan min 6 dtk + menunggu/gabung di atas tetap berlaku: shot ≥ 6 dtk dengan panel < 6 dtk tetap GAGAL, begitu juga panel berikutnya yang masuk di tengah shot pendek.
  - **Kasus nyata (uji 30 dtk) sesudah pengecualian:** V003 (shot 5,603 dtk, panel V004 masuk tepat di akhir shot 21,287) kini LOLOS lewat pengecualian; panel V004 tidak perlu menunggu ke 21,684.
  - **Tidak boleh ada frame kosong antar-panel (temuan SEDANG review Opus asli S1 v9, 2026-12-12; diperbaiki v10, vonis (A) TERIMA).** Kasus nyata: `tahan_dtk` dibulatkan ke 0,1 dtk di plan builder sementara `masuk` ke 3 desimal, sehingga panel berakhir 0,010–0,050 dtk SEBELUM panel berikutnya masuk dan 1–2 frame kosong di pergantian shot (S1: 6 celah — SH001→002 f246–247, SH006→007 f1268, SH007→SH009 f1620–1621, SH010→011 f1909, SH015→SH025 f4568 fase kliping, SH026→027 f5101–5102; dua celah terakhir-butir tidak disebut review, ditemukan gerbang). **Aturan:** panel DITAHAN sampai `masuk` panel berikutnya bila celahnya ≤0,1 dtk (artefak pembulatan); panel yang ditahan BEKU (alpha penuh, prog 1,0; fase kliping ikut diperpanjang); berlaku melintasi shot tanpa panel. Beat peta yang disengaja (celah >0,1 dtk) TIDAK dijembatani — ambang 0,1 dtk memisahkan artefak dari beat. **Implementasi:** `anim_3menit._PANEL_NEXT_MASUK` + `panel_state()` (flag `_hold`). **Gerbang:** `scripts/cek_panel_renggang.py --plan <plan> --video <mp4>` — tiap frame celah dibandingkan ke frame terakhir SEBELUM run celah (bukan pendahulu langsung: frame celah ke-2 dst. tampak identik dengan frame celah ke-1 bila panel hilang, sehingga lolos palsu), ambang selisih region panel 8,0; GAGAL bila ≥1 frame celah gagal; jalankan juga di versi sebelumnya sebagai uji negatif (S1 v9 GAGAL 9/19, v10 LOLOS 19/19). Catatan Opus: di fase kliping kliping hanya ~12% wilayah ukur sehingga ambang kurang peka — wilayah ukur sebaiknya mengikuti kotak kliping.

**Gerbang:** perintah: `python3 story-and-shots/scripts/rencana_cek.py panel6 <plan>`, juga bagian `lint` (`cek_panel_min6`). Ambang: selang masuk → masuk panel berikutnya ≥ 6,0 dtk untuk setiap panel yang tampil terpisah, KECUALI kasus pengecualian 6b di atas (dicetak `LOLOS-PENGECUALIAN [panel-min6-pengecualian-6b]`; di `lint` sebagai catatan, bukan pelanggaran). GAGAL bila ada yang kurang di luar pengecualian. Terverifikasi 2026-12-10 (sesudah 6b): plan pilot LOLOS (0 pelanggaran, 0 pengecualian); plan 30 dtk Opus LOLOS (0 pelanggaran, 1 pengecualian: V003 5,603); uji negatif — panel V004 dipaksa masuk 19,0 (di tengah shot V003) → GAGAL, shot V003 dipanjangkan ke 6,5 dtk → GAGAL; lint SH001–SH030 identik sebelum/sesudah. Kapan jalan: setiap lint plan.

**LEGACY ep1 saja — tidak berlaku ep2+ (2026-12-21):** gate selang panel ≥6,0 dtk di atas (termasuk menunggu/gabung dan pengecualian 6b) hanya berlaku pilot/episode 1. Episode 2+ panel terikat kata kunci VO (tiba ≤1 dtk dari kata kunci) dan boleh rapat; `rencana_cek.py panel6 --episode 2` dan `lint` ep2+ tidak menegakkannya. Jangan pakai gate ini untuk mengganjal panel rapat ep2.
- **Marker lampau — DIPUTUSKAN Opus 5–9 #3, disetujui Skipper 2026-12-09 06:36:** aktif = warna penuh (k = 1) + marker 22 px; lampau = warna diencerkan k = 0,45 + marker 14 px; lampau lama = marker jadi titik 5 px (ambang **6 event**, bukan 8), label dihapus kecuali ibu kota; marker **reset ke titik saat bab berganti** (pengecualian: pin belum selesai/cliffhanger pin L21 tidak ikut reset); satu lokasi dua event = satu marker dipakai ulang, bentuk mengikuti event terakhir; tanpa angka penghitung. Titik 5 px yang menumpuk menjadi "peta ingatan" saat kamera mundur ke dunia penuh di akhir episode.
- **Wash pertama tiap polity = momen "peta dulu" (review animatic 3 menit S7 + jawaban (a)/(b), 2026-12-09).** Di shot pertama tiap polity ber-wash (pilot 7×: Ayyubid SH026, Angevin SH042, Byzantine SH101, Champa SH113, Khwarezmid SH179, Sena SH186, Great Jin + Southern Song SH281), wash naik 0,8–1,0 dtk dengan easing sine dan **selesai SEBELUM panel/kartu masuk**. Bila jarak potong shot → `masuk_s` panel kurang dari itu, perbaikannya adalah **jeda napas pra-VO S7** (butir di bawah). Panel TIDAK digeser. Keputusan ada di plan, bukan di builder. Aturan ini berlaku juga di animatic, karena animatic dipakai menilai grammar. Wash yang muncul seketika di potong shot bersamaan panel masuk tidak terbaca sebagai perubahan (f4650). Penonton belajar "warna = peristiwanya tiba" dari kejadian pertama ini, bukan dari legenda. Shot ber-wash lain tetap memakai fade-in L16.

**Gerbang:** perintah: cek di `rencana_cek.py` (lint S7; diperketat butir 6, 2026-12-12). Ambang, untuk tiap shot wash-pertama: `mt.kamera.mulai_s = t_mulai_s`, `t_mulai_s + durasi_wash + 0,15 ≤ event.panel.masuk_s`, durasi wash 0,8–1,0 dtk (S7: 0,9), `event.panel.s7_geser_dtk = 0`, dan `masuk_s_aktual = masuk_s`. GAGAL bila salah satu dilanggar. Kapan jalan: setiap lint plan.
- **Jeda napas pra-VO 1,2 dtk bila wash telat (S7; DIPUTUSKAN Opus 2026-12-09 22:27 atas delegasi Skipper; diperluas Opus 2026-12-10 keputusan 6).** Bila wash shot akan selesai telat dari masuknya panel/kartu (telat ±0,6 dtk — tidak terbaca sebagai "warna = peristiwanya tiba"), shot itu diberi **jeda napas pra-VO 1,2 dtk**: WAV VO sesudah shot itu mundur 1,2 dtk, panel TIDAK digeser (`masuk_s_aktual = masuk_s`, `s7_geser_dtk = 0`), dan **pre-roll dilarang** (jeda tidak boleh diambil dari sebelum VO mulai). Rumus: wash mulai di `t_mulai_s`, durasi 0,9 dtk, `kamera.mulai_s = t_mulai_s`, dan `t_mulai + 0,9 + 0,15 ≤ masuk_s`. Semua timing sesudah shot berjeda bergeser kumulatif. Di plan, jeda ditulis per shot sebagai `jeda_pra_vo_dtk` (0 atau 1,2) + `jeda_alasan` (medan baru; plan v3.3 baru punya `jeda_pra_vo_dtk`, hanya SH026). Jeda hanya dibenarkan bila `jeda_alasan` ∈ {`sapuan_bab`, `transit_z`, `lompat_narasi`} — `lompat_narasi` berarti VO shot itu dibuka penanda waktu/tempat baru (dicek mata lewat daftar yang dicetak lint). Pilot: SH026 (keputusan asal, sudah ada di plan v3.3) + SH042/101/113/179/186, masing-masing 1,2 dtk, diterapkan saat rebuild plan v3.4.3 — target durasi naik 2105,387 → **2111,387 dtk** (+6,0 kumulatif); SH281 tidak perlu jeda. **Gerbang:** `jeda_alasan` wajib terisi untuk tiap shot berjeda; GAGAL bila shot berjeda tanpa alasan, atau ada shot yang wash-nya telat tanpa jeda; kapan jalan: setiap lint plan. **Sinkron audio (diagnosis 2026-12-10 15:00):** WAV tiap baris diletakkan di `t_mulai_s + jeda_pra_vo_dtk` shot-nya, dan SRT dibentuk dari waktu yang sama. Pemiliknya builder episode (`anim_3menit.py` `build_audio`, :1832–1846 per 2026-12-10 malam; rujukan baris lama :1285–1297 usang, sudah benar sejak perbaikan 2026-12-10). Kasus: klip 760, SH027–SH030 telat +1,2 dtk karena plan dan SRT digeser tetapi WAV tidak; sistemik di animatic 3 menit. **Gerbang:** `cek_sinkron_vo` (ada sejak S-3 Tahap 0, 2026-12-12): untuk tiap baris, onset terukur di trek VO rakitan (silencedetect pada trek final) vs `t_mulai_s + jeda_pra_vo_dtk + onset_s` plan; selisih ≤1 frame (0,033 dtk); dan durasi SRT = durasi trek audio. GAGAL bila ada baris lebih dari 1 frame, atau SRT melewati ujung audio (kasus: SRT 184,713 vs audio 180,0, ekor S030 terpotong). Kapan jalan: setiap render, sebelum mux.
- **S7 — jeda napas pra-VO (butir 6 Opus, disetujui Skipper 2026-12-12; amandemen dua butir S7 di atas).** Panel tidak digeser +0,4 dtk untuk S3/S4+. Wash pertama polity mulai tepat di `t_mulai_s` shot-nya (durasi 0,9 dtk, rentang sah 0,8–1,0), selesai ≥0,15 dtk sebelum panel masuk; kamera shot wash pertama mulai di `t_mulai_s`; `masuk_s_aktual == masuk_s` dan `s7_geser_dtk == 0` wajib. Bila waktu sebelum panel tidak cukup (panel relatif < durasi wash + 0,15), shot diberi jeda napas pra-VO tepat 1,2 dtk di dalam slotnya dengan `jeda_pra_vo_dtk=1.2` + `jeda_alasan` salah satu `sapuan_bab` / `transit_z` / `lompat_narasi`; VO, cue subtitle, SRT, dan semua waktu sesudahnya bergeser kumulatif. Onset tercatat 0,000 boleh memendekkan wash ke batas bawah rentang (0,85 dtk pada V069) demi margin 0,15, dicatat di `sinkron_catatan`. Perilaku lama hanya di balik `--s7-lama` untuk regresi S1–S2; plan lama S1/S2 gagal lint S7 baru = utang retrofit (S1 v11, S2 render penutup sebelum mix final), bukan diloloskan. Polity yang wash pertamanya sudah terjadi di segmen sebelumnya didaftarkan di `plan.wash_sudah` dan tidak dituntut field wash lagi (pengecualian L-S3-1). `cek_sinkron_vo` wajib LOLOS pada render pertama yang memakai jeda.
- **Kamera peta — DIPUTUSKAN Opus 5–9 #4, disetujui Skipper 2026-12-09 06:36. [Pemilihan tingkat digantikan 5 level ep2+ (4 level L33(1) ep1): dunia → region → state/taktis → war → micro; nilai Z di bawah hanya magnifikasi kamera kanvas dunia v6.5, bukan daftar tingkat yang berlaku.]** Tiga magnifikasi kanvas dunia: Z1 dunia (v6.5: 0,989 = tinggi area 623 terisi pada area 1120×623; v6.4: 1,049) / Z2 wilayah 2,2 / Z3 lokal 3,2; batas atas 3,43 (v6.5: 3840/1120; v6.4: 3,5). Gerak event mulai pada cue yang sama, 1,6 dtk sine in-out; lompatan jauh lewat Z1,4 selama 2,0 dtk; drift 0,5 %/dtk (peta tidak pernah diam total); sapuan tiap batas bab (mundur ke dunia, tahan ≥2 dtk, lalu turun ke wilayah baru). Nilai lengkap di `format/v6.5.json` episode blok `kamera`.
- **Kamera saat panel tampil (animatic 3 menit, 2026-12-09; diperbarui panel dinamis).** Selama panel tampil, panel posisi dinamis (ukuran panel mengikuti `story-and-shots` §"Aturan still episode 2+" (ep1 560×315 dinamis; ep2+ uji panel besar di 1080p, ukuran final menunggu vonis mata; menyusut menghindari subjek keras, di war boleh di bawah lantai 440 sampai lebar 320 skala ep1)) dipilih di slot yang tidak menutup subjek keras (pin, titik kontak, panah, shield/pasukan); kamera digeser seperlunya supaya marker aktif tetap terlihat di sisa peta. Bingkai ulang kamera: zoom plan dipertahankan; panel tidak menutup subjek keras adalah gate (STILL-HARD), label lunak boleh tertutup/memudar. Bila bidikan itu menuntut kamera melewati tepi base (mis. Konstantinopel di shot dunia), overshoot diizinkan: area di luar base diisi latar parchment tepi peta yang sama tanpa meregang/merobek peta, tertutup panel atau margin parchment; area peta yang terlihat wajib peta asli. Label panjang ditaruh di atas/bawah pin bila tidak muat di sampingnya. Di akhir tahan (bila fase_peta > 0), kamera pan 1,0 dtk kembali ke tengah marker bersamaan lukisan mengecil ke kliping. Prinsip: lokasi event harus selalu terlihat saat panel tampil (K1a map-collage-events). **Shot dunia ber-panel (usul Skipper 2026-12-15):** zoom plan dipertahankan (tampilan dunia tetap dunia, mode rel dihitung dari zoom plan) dan panel dinamis (ukuran panel mengikuti `story-and-shots` §"Aturan still episode 2+" (ep1 560×315 dinamis; ep2+ uji panel besar di 1080p, ukuran final menunggu vonis mata; menyusut menghindari subjek keras, di war boleh di bawah lantai 440 sampai lebar 320 skala ep1)) dipilih di slot bersih subjek keras; kamera dibingkai ulang (pan) sebelum panel masuk seperlunya supaya target (marker panel; anchor bila lokasi null) tetap terlihat, dengan overshoot tepi base + latar parchment bila perlu seperti di atas. Gate: panel menutup subjek keras = FAIL (STILL-HARD).
- **M1 — DIPUTUSKAN Opus 5–9 #8, disetujui Skipper 2026-12-09 06:36.** M1 menyala di seluruh Bab 11 (Adrianopel 1205 masih dalam masa partisi); M1 tetap disembunyikan di S328–S332 (1261), dan Bizantium tetap di k = 0,45, karena garis partisi 1204 bukan peta 1261 dan kita tidak punya datanya.
- **Kamera: zoom in / zoom out.** Tingkat dipilih per event (L33(1)); zoom out kembali ke dunia hanya untuk pindah benua/jauh atau orientasi yang memang dibutuhkan, bukan antar event secara baku (L18: bertahan di skala region selama arc). Sapuan tahun (tahun demi tahun, 10–20 dtk) antarjendela sebagai mesin progresi mekanis — ini yang menutup kelemahan retensi mekanis format ini (peta nyaris diam dalam rentang pendek). **Geometri yang wajib diperhitungkan (derivasi review 2026-12-08, bukan keputusan gaya):** area peta tampak 1120×623 (v6.5, rel 160 px; rasio 1,798, bukan 16:9; v6.4: 1056×623); pusatkan kamera di (560,311), bukan (640,360); lokasi event + labelnya tidak boleh jatuh di x>1120 (rel) atau y>623 (subtitle). Pada tampilan dunia penuh skala 1/3, bujur >±123–133° timur (Jepang, ujung timur Great Jin) jatuh di bawah rel — geser/skala peta. Ruang zoom base 4K ±3,43× dari tampilan dunia (v6.5; v6.4: ±3,5×); di atas itu frame di-upscale (tes v4 memakai 6,5×) — catat di QC. Atribusi yang terbakar di pojok kanan bawah base tertutup rel/subtitle: atribusi wajib dipasang di lapisan UI/kartu kredit, bukan mengandalkan teks base.
- **Legenda di bawah timeline bar**, latar gelap (38,30,22), simbol warna jenuh.** Tiga baris: Capital = bintang emas (245,190,50); City = kotak BIRU (100,175,225); Battle = X MERAH (225,45,45). Tidak ada entri "Approx. border" di legenda; keterangan "approximate" pindah ke label langsung di peta — M1 sudah punya, M2 ditambah label "approximate zones". Label krem Alegreya Sans 14 px Medium. Simbol HARUS warna jenuh berbeda-beda — simbol netral (krem/putih/gelap) terbaca seperti teks, bukan seperti tanda (temuan Opus 2026-12-08). **Marker di peta memakai warna isi yang sama** (bintang emas, kotak biru, X merah) dengan tepi gelap bila perlu di atas darat krem. Nama kota/faksi langsung di peta, bukan di legenda. Entri legenda hanya dipakai bila ada yang benar-benar digambar (temuan inspeksi mockup 2026-12-07: entri tanpa simbol yang digambar dilarang). M1 digambar putus-putus tinta (52,40,28) + halo krem, tepi M2 putus-putus umber (110,70,40) (`render_peta_dunia_1204_v4.py` baris 642–644, 688–689); keterangan "approximate" dibaca dari label di peta, bukan dari legenda.
- **Tanggal di layar = tanggal fakta itu sendiri (review animatic 3 menit B3 + jawaban (a), 2026-12-09; menerapkan L6).** (1) `event.tanggal_sumber` wajib menunjuk entri direktori/lembar fakta. Nilai `jangkar-*` (tanggal pinjaman dari tahun jangkar atau bab) DILARANG untuk ticker dan rel (kasus SH010: "1204 · New Numbers", padahal *Liber Abaci* 1202 dan puncak stepa 1206). (2) Satu pointer yang memuat beberapa fakta bertanggal beda memakai rentang jujur ("1202–1206") atau dipecah menjadi beberapa pointer. (3) Tanggal rel adalah tanggal event yang dinamai rel, bukan tanggal event lain yang berdekatan (kasus SH020: "28 Nov 1199 · Fulk's Call", padahal Fulk berkhotbah sejak 1198; benar: "1198–1199 · Fulk preaches"). (4) `tanggal_presisi` "hari" hanya boleh bila entri lembar fakta mencatat harinya. (5) **Pointer topik prolog tidak membawa tanggal:** `rel.tanggal` kosong, dan ticker tidak menampilkan tanggal untuk pointer topik. Tanggal di prolog hanya untuk event direktori yang benar-benar ditayangkan. Alasan: "1198" pada tujuh pointer topik adalah klaim tanggal palsu dan membuat pointer terbaca sebagai event, sehingga merusak grammar pointer = topik vs wash = event. **Render pointer tanpa tanggal (perbaikan tes 30 dtk, 2026-12-10 butir 4):** pointer yang `event.ticker`-nya kosong tampil TANPA tag tanggal di kartu kiri atas, di lembar fakta, dan di panel. Kotak terakota kosong tidak boleh muncul (kasus: V004 uji 30 dtk Opus). Pointer yatim (keluarga `-`) tampil tanpa strip keluarga, karena tidak ada nama keluarga yang boleh dikarang (S9; kasus: strip abu kosong V004). Pointer tanpa lokasi (`marker.lokasi: null`) tidak punya marker maupun tag lokasi, jadi `marker.tag` tidak wajib untuk pointer itu (B2-b tetap wajib untuk setiap marker yang berlokasi). Implementasi: `collage.title_card`, `mockup3.card_with_family`, `anim_3menit._date_tag` / `_loc_tag` / `_fact_sheet`. **Gerbang:** builder tidak membuat gambar tag tanggal untuk ticker kosong (`PANEL_PIECES[ev]['datetag'] is None`), sehingga gerbang frame tidak menemukan "tag tanggal <ev>" untuk pointer itu. Terverifikasi pada plan uji 30 dtk V004 (2026-12-10). Kapan jalan: setiap render, ditambah cek mata lembar kontak.

**Gerbang:** perintah: cek baru di `rencana_cek.py` (BELUM ADA); ambang: 0 pelanggaran butir (1), (4), (5) yang bisa dicek dari field; butir (2)–(3) lewat audit B3-a; GAGAL bila: `tanggal_sumber` berawalan `jangkar-` pada event bertiket/berrel, presisi "hari" tanpa hari di lembar fakta, atau pointer topik prolog bertanggal; kapan jalan: setiap lint plan.
- **Chrome DE-GAMED arah dokumenter:** TANPA panel timeline permanen gaya game, TANPA legenda berkotak (kanvas dunia; region/taktis/pertempuran memakai legenda perkamen kecil L33(7) di zona aman L33(0)), TANPA marker bernomor gaya quest. Gantinya: highlight/pulse halus + label tanggal polos. Referensi: VECT0R / Kings and Generals — peta dengan label minimal, cerita yang bekerja. PENGECUALIAN: daftar timeline vertikal (butir di atas) TETAP ADA — itu daftar dokumenter, bukan chrome game.
- **Peta = kertas + cat air hijau.** Bukan lagi perkamen cokelat polos: kertas krem (238,229,208) sebagai kanvas, darat wash cat air hijau zaitun + relief, laut = kertas. Palet lama multi-warna tenang (18 warna) dan base perkamen space `preview-peta-dunia-1204` MATI.
- **Fill harus kontras dengan darat hijau pucat.** Kedelapan warna event bold harus terbaca jelas di atas darat (186,189,150) dan kertas — bukan pucat. Champa kuning kadmium dipilih justru karena hijau daun tenggelam; Khwarezmid teal bertahan lewat perbedaan terang-gelap, wajib dicek di render.
- **Pengecualian: counter tahun tetap ada, bahkan dipertegas.** Counter bukan chrome game — ia perangkat progresi, persis yang membuat format "Every Year" bekerja.
- **SFX saat pop-up event:** tiap kali jendela/kartu event muncul di layar (pop-up), ada sound effect — **pelan, tidak menutupi narasi** — dipilih di fase BGM/SFX (fase 7, `pencipta-bgm-sfx`).


## 5. Gambar event — naskah asli dulu (L7, rinci)

Rute gambar panel satu rumah di `story-and-shots`
§"Rute gambar panel: asli / generate / kartu" + §"Generate
still/artwork" (asli yang gayanya cocok dulu → foto lokasi/artefak
yang tidak merusak satu gaya → generate berlabel "AI generated" →
fallback peta + kartu teks; pencarian asli paralel dengan verifikasi
tanggal). Skill ini tidak menyalin urutannya; L7 tetap prinsipnya.
Yang tetap di sini: panel artefak dan aturan wajah/K1-B di bawah.

**Panel artefak — DIPUTUSKAN Opus 5–9 #9, disetujui Skipper 2026-12-09 06:36.** Artefak (manuskrip, koin, tanda tangan) boleh tampil, tapi **hanya sebagai panel artefak** di bingkai panel v6.5, dan **hanya bila narasi menyebut benda itu sebagai bukti**. Bentuknya: passe-partout perkamen, warna asli tanpa filter, tanpa parallax, kredit wajib. **AI TIDAK BOLEH membuat replika** koin, tanda tangan, atau manuskrip. Pilot: tiga kelompok digabung (SH149–151, SH168–169, SH228–230) dan SH252 dialihkan menjadi still AI — jumlah artefak turun dari 15 menjadi ±10. **Klarifikasi batas (keputusan Skipper 2026-12-09 19:34, SH016 Post miserabile; dikukuhkan 2026-12-09 sesudah review animatic 3 menit):** larangan di atas hanya melarang AI MEMALSUKAN dokumen/benda artefak itu sendiri (replika manuskrip, koin, segel, tanda tangan). Lukisan adegan ala Delacroix atas event yang bendanya artefak (mis. Paus Innocent III menyerukan perang salib, Roma Agustus 1198, Paus dari belakang, wajah tak terlihat) adalah ILUSTRASI, BOLEH digenerate, dan berlabel "AI generated". Tiga syarat mengikat: (1) benda artefaknya, bila tampil di adegan, hanya sebagai benda tertutup, tergulung, atau jauh, **tanpa glif, tanpa desain segel/koin yang terbaca** (story-and-shots "Tanpa glif"); (2) bila adegan mendramatisasi bentuk yang tidak tercatat (mis. seruan lisan untuk sebuah bulla yang berupa surat), kartu/ticker/rel tidak boleh menyatakan bentuk adegan itu sebagai fakta, dan dramatisasinya dicatat di ledger still (`dramatisasi:`); (3) **shot itu keluar dari kelas artefak DI PLAN**: kelas/rute/metode/pengeksekusi/asal/label_ai diubah di sumber plan lalu plan dibangun ulang (map-timeline §2 butir 4; aturan S9). Mengoreksi di builder sambil membiarkan plan basi DILARANG.

**Gerbang:** lint S9.

**Aturan wajah di gambar AI — DIPUTUSKAN Skipper 2026-12-09 06:36 (9.6), dipersempit Skipper 2026-12-09 20:31–20:32 (K1=A).** Larangan wajah berlaku untuk **tokoh BERNAMA** (orang sejarah tertentu yang disebut naskah, kartu, atau brief, atau yang menjadi subjek adegan): di still AI mereka tampil dari belakang, dari jauh, atau sebagai siluet. Wajah TIDAK terlihat, **termasuk profil sebagian dan tiga perempat** (kasus pnl-009: profil Villehardouin sebagian terlihat = GAGAL). **Figur anonim** (kerumunan, prajurit, biarawan latar, rakyat) BOLEH berwajah terlihat, dengan tiga syarat: (1) tidak ada wajah anonim yang menjadi subjek utama atau close-up potret; (2) tidak dimodel dari foto orang nyata; (3) tidak dapat dikira sebagai tokoh bernama dalam adegan itu. pnl-003 (Paus dari belakang, kerumunan berwajah) LOLOS apa adanya. Artefak sejarah BOLEH berwajah: potret Temujin 1278 boleh tampil berwajah (dilabeli anakronistik per L6: digambar ±70 tahun kemudian, era Yuan). Aturan ini menggantikan redaksi lama "Tokoh di still AI tampil dari belakang/jauh/siluet, wajah TIDAK terlihat (Q11/Q12)".

**K1-B — Arah hadap per peran (ditempel 2026-12-11, rework still segmen 2; vonis mata Skipper 2026-12-11 08:26).** Tulis "seen from behind" HANYA pada tokoh bernama; untuk figuran anonim tulis arahnya secara eksplisit per kelompok (mis. "the lords face toward the prince and toward the viewer, their plain anonymous faces visible") — jangan pernah menulis "all seen from behind" atau "also from behind" untuk satu adegan utuh. Bila arah pendengar tidak ditulis, model meniru punggung tokoh utama; karena itu setiap kelompok pendengar/penonton WAJIB punya klausa arah hadap sendiri. **QC:** satu still GAGAL bila ada kelompok anonim dominan yang membelakangi tanpa alasan narasi (menghadap subjek/altar/takhta/tawanan, atau berjalan menjauh) — kecuali kelompok itu berkerudung/berhelm penuh atau jauh-tak-berwajah. Kasus nyata: prompt v1 segmen 2 menulis "all seen from behind" untuk figuran anonim (s17/s23/s24/s28) sehingga 4 still harus digenerate ulang (v2); aturan wajah K1=A sendiri sudah benar — yang salah adalah penempelannya di prompt.

**Gerbang:** field ledger `qc_wajah_bernama` (S5/S6-a); brief `footage-finder` wajib mendaftar tokoh bernama per still agar pemeriksa tahu figur mana yang diperiksa.


## 6. Durasi based on event (terkunci Skipper, 2026-12-07)

Durasi **BUKAN** patokan tetap dan **bebas** — durasi mengikuti seleksi (S5: dilarang menambah event untuk mengejar menit; satu masuk, satu keluar; jangan atur seleksi ke durasi). Dari audit kelengkapan arc fase 0: arc/event yang lolos signifikansi+ironi terang+hidup orang biasa menentukan isi dan kedalaman tiap jendela; durasi tiap jendela mengikuti kebutuhan ceritanya (diagnosis, bukan sebanding skor bobot lama), total durasi = jumlahnya dan boleh naik/turun mengikuti cerita. Patokan ±12 menit **MATI** (keputusan Skipper 2026-12-07 20:55/21:03 — durasi boleh tambah lama; yang penting enak didengar, pace pelan seperti Peraliya, dan event BANYAK untuk validasi judul 'world'). Pilot: G0 final Skipper 2026-12-08 18:14 = 23 event dinarasikan + 174 entri daftar timeline tanpa narasi; plan v3.3 di speed 92 = 2.104,2 dtk (±35 mnt); naskah v3.4.3 padat ±28 mnt (menunggu persetujuan). Pace bicara: produksi-vo §12 (Helio EN speed 92, target 2,20 kata/dtk basis teks_tts); **pace episode terukur ±144 kata/menit (2,397 kata/dtk basis kata naskah ÷ durasi episode termasuk jeda, beda dasar dari 2,241 basis teks_tts; detik = kata ÷ 2,4 sebelum VO ada)** (L18: jeda pindah blok 1,2 dtk kamera dulu suara menyusul, [NAPAS] 2,5 dtk, lima hening besar 4 dtk tanpa musik) — dicapai lewat jeda dan beat peta tanpa VO, bukan melambatkan semua VO. Anggaran kata menyesuaikan durasi akhir. Jangan pernah memanjangkan episode dengan pengulangan, ringkasan berulang, sensorik karangan, atau klaim baru demi mengisi waktu (script-forge §3.2).

## 7. Yang dilarang

1. Memproduksi dari naskah BELUM terkunci — termasuk memakai keluaran konversi estimasi untuk render.
2. Memalsukan tanggal demi sumbu; menyajikan perkiraan sebagai data tegas (batas perkiraan wajib garis putus-putus/arsir + label).
3. Mengarang hubungan antarjendela demi transisi (kasus kanonik: sendi Fibonacci → Philip) — satu sendi kalender yang diakui lebih jujur daripada satu hubungan karangan.
4. Memberi "sifat tokoh" tanpa atribusi sumber; mengarang dialog/kutipan; menampilkan potret anakronistik tanpa label.
5. Mendesain karakter untuk pilot; memakai aset/ikon/font asli Paradox.
6. Menggenerate gambar sebelum pencarian naskah asli selesai — generate adalah fallback, bukan jalan pintas.
7. Memakai musik berhak cipta; memakai aset tanpa baris ledger; memakai footage/foto kreator lain atau materi film/TV berhak cipta sebagai visual.
8. Mengklaim format ini "terbukti" atau "production grade" — statusnya HIPOTESIS FORMAT sampai pilot lolos gerbangnya dan angka nyata masuk (status lama di `references/riwayat.md` arsip §8).
9. Mengunggah / mempublikasikan tanpa perintah eksplisit, atau mengerjakan login/OAuth/CAPTCHA atas nama user.
10. Menyembunyikan deviasi — fallback, celah, peringatan QC yang diterima: semuanya tertulis di log + review sheet.
11. Fullscreen di luar selingan 3–4 dtk antarblok/shot statis ≥12 dtk (ep2+ war beraksi cerita maks 3 dtk sesudah kontak); cut keras antarfamily menggantikan transisi kamera pan/zoom; kunjungan family ke-4 (kecuali tulang babak yang dinyatakan di plan); selingan tanpa rel/subtitle terlihat atau menutupi kontak/pasukan/panah.

## 8. Status & kejujuran validasi

Status/kejujuran validasi lama (hipotesis format, yang sudah/belum
terbukti, keputusan Opus 2026-12-08/09, roadmap engine, sesi referensi
2026-12-15) diarsipkan ke `references/riwayat.md` — arsip, bukan
aturan berlaku. Larangan mengklaim format "terbukti"/"production
grade" tetap di §7 butir 8.

## Pohon produksi, judul, thumbnail — penunjuk

Satu rumah definisi ada di `story-and-shots` §"Pohon produksi,
judul, thumbnail" (pohon Episode → Babak → Blok → Shot → Baris VO,
definisi shot plan, aturan judul/thumbnail; ep2+ judul babak tampil
menempel di selingan fullscreen jeda napas, bukan kartu babak
tersendiri). Skill ini tidak menyalinnya.

## Aturan still episode 2+ — penunjuk

Satu rumah aturan still episode 2+ ada di `story-and-shots`
§"Aturan still episode 2+" (panel terikat kata kunci VO; ep1 panel
560×315 dinamis, ep2+ panel diperbesar dan diuji di contact sheet
1080p — ukuran final menunggu vonis mata, bukan dikunci; di war
panel boleh di bawah lantai 440 sampai lebar 320 skala ep1;
selingan fullscreen jeda napas + quote + judul babak tampil,
ambang diagnosis, variasi tempat, `aksi_cerita` war). Skill ini
tidak menyalinnya; baca di sana. Episode 1 apa adanya, tidak ada
render ulang still.

## Pengepungan wajib encircled — episode 2+ (vonis Skipper 2026-12-21)

Vonis Skipper persis: "untuk scene war pengepungan kknstantinopel.
Animasinya yidak natural" (14:08 WIB), diklarifikasi "Iya pasukan
mengepung. Tapi block tidak enciecled" (14:09 WIB). Diagnosis episode 1
(Blok 8, B8-05–10): blok penyerang semua di bearing 302–333° dari kota
(sektor barat laut ±31°), garnisun 349°; dua baris blok sejajar miring
di depan tembok laut Golden Horn, pin kota tidak dikelilingi — sisi
barat (tembok darat), selatan (Marmara), dan timur (Bosphorus) kosong
tanpa penjelasan. Busur putus-putus di sekitar pin adalah penanda
siege generik, bukan ring pasukan. Hanya B8-07 yang bloknya bergerak;
sisanya statis terbakar di kanvas.

Aturan episode 2+ (penjabaran Kowalski dari vonis di atas):

- Shot pengepungan wajib terbaca **encircled**: blok pengepung
  membentuk ring mengelilingi sasaran (kota/benteng), blok di ≥3
  sektor mengelilingi site, orientasi blok menghadap tembok/sasaran,
  bukan dua baris sejajar di satu sisi.
- Ring boleh tidak penuh hanya bila **celahnya disengaja dan beralasan
  cerita** yang tertulis di data (`war.encirclement.alasan_celah`),
  mis. sisi laut dijaga armada, sisi sungai/tebing tak bisa dilewati,
  atau serangan memang terpusat di satu gerbang dan VO mengatakannya.
  Celah tanpa alasan = tidak encircled = gagal.
- Deklarasi wajib di data-shot: `war.encirclement: {ring:
  tertutup|celah, alasan_celah}`. Gate preflight ep2+ ERROR bila
  deklarasi hilang, celah tanpa alasan, atau klaim tertutup tetapi
  celah bearing terbesar blok penyerang >180° / blok <3 sektor.
- Cek visual contact sheet wajib sebelum render: pada frame akhir
  formasi, penonton harus bisa menunjuk ring-nya mengelilingi sasaran
  atau menyebut alasan celahnya dari gambar+VO. Gate angka tidak
  menggantikan vonis mata ini.
- Animasi masuk ring: blok bergerak ke posisi ring-nya (path per blok,
  stagger antarblok), bukan muncul statis sudah berbaris; kontak/X
  sesudah ring terbaca.
- Episode 1 apa adanya, tidak render ulang untuk aturan ini.

## Inset keymap region di war/tactical/micro — episode 2+ (inset micro = war) (aturan Skipper 2026-12-21)

Kata Skipper persis (15:20 WIB): "Di war map. Pastikan ada region
map key map. Kecil di pojokan agar orang tau lokasi dimana.
Begitupun tactical map".

Aturan episode 2+: shot **war**, **tactical**, dan **micro
(inset = war)** wajib **inset keymap region kecil di pojok** yang menunjukkan lokasi zoom itu
berada di regionnya, agar penonton tahu sedang di mana. World dan
region tidak wajib inset (region adalah konteksnya sendiri).

Penjabaran Kowalski (ditandai penjabaran, bukan kata Skipper):

- Inset menampilkan wilayah region dengan **penanda kotak/titik**
  area war/tactical yang sedang ditampilkan.
- Posisi pojok **konsisten** antarshot dalam satu episode; inset
  tidak menutupi subjek, pasukan, panah, atau titik kontak —
  aturan tidak-menutup subjek keras yang sama dengan panel still.
- Terbaca di render final 1080p; ukuran pastinya diuji contact
  sheet Baghdad dan vonis mata Skipper, belum dikunci angka.
- Deklarasi di shot plan: field `inset_keymap` per shot
  war/tactical/micro (isi: pojok + area yang ditandai); cermin di
  data-shot diterima gate. Preflight ep2+ memperingatkan
  `inset_keymap` (warn) untuk shot war/tactical tanpa deklarasi.
- Episode 1 apa adanya, tidak render ulang untuk aturan ini.

## Gaya peta terkunci episode 2+ — varian B "Aquilan" (vonis Skipper 2026-12-21)

Kata Skipper persis (15:28 WIB, menunjuk contact sheet uji gaya):
"Better no 2 sih". Sebelumnya (15:26 WIB): "Aku ingin map seperti
ini. Jadi untuk gunung aku dah suka. Kalau pphonnya belum. Kalau
wash arealnya dibuat outline gini menurutmu gimana?" lalu
(15:27 WIB, referensi kedua): "Jadinya harusnya seperti ini".

**Acuan terkunci:** panel B contact sheet
`~/workspace/your_files/contact-sheet-gaya-peta-ep2-outline-20261221.png`
(panel terpisah `-B.png`; A = wash penuh gaya ep1, C = outline
tebal berpendar). Referensi Skipper:
`~/workspace/user/files/1000066376_0_g6cc.jpg` (referensi pertama,
outline tebal) dan `~/workspace/user/files/1000066391_1_tknw.jpg`
(referensi kedua, peta "Aquilan Empire" — target jadinya, lebih
halus dari referensi pertama). Batas wilayah di contact sheet itu
skematis untuk uji gaya, bukan data peta final; yang terkunci
gayanya, bukan geometrinya.

Gaya terkunci episode 2+:

- **Parchment tua** sebagai kanvas; **wash laut pale blue-grey
  light 242,247,248** (vonis laut di bawah), bukan biru modern
  dan tidak lagi parchment nyaris sama land.
- Wilayah = **wash dosis +1 gradasi** (koreksi Skipper
  2026-12-23 11:09 WIB "Dibilang ga pakai hard h3. Pakai
  dosis +1": wash HARD H3 pekat TIDAK dipakai, menggantikan
  vonis HARD H3 09:26-09:28 dan pembersihan gradasi;
  `style.border_gradasi` lebar 16 px fill tengah 0,24
  peak act 0,80/bg 0,55/vas 0,65/grey 0,44 — wash kuat
  TERKUNCI Skipper 2026-12-23 20:55 "Oke kunci";
  **wash region+tactical jangan menyerupai parchment:
  tidak sewarna/menyatu parchment base, wajib terbaca
  beda dari parchment**). **Bukan outline tebal berpendar**
  (terasa modern/game) dan **bukan outline mentah** garis keras.
- **Label wilayah huruf renggang mengikuti bentuk wilayah**
  (letter-spaced mengikuti bentangan polity), bukan label padat
  satu titik.
- **Ikon kota kecil** di peta; **kompas** tampil sebagai ornamen
  peta.
- **Gunung arsir halus dipertahankan** — Skipper sudah suka
  gunungnya (15:26 WIB).
- **Pohon war siluet miniatur tegak ber-bayangan, pewarnaan
  olive pudar** — terkunci vonis Skipper 17:35 WIB (sub-bagian
  "Pohon war TERKUNCI" di bawah); pohon arsir sepia dan hijau
  realistis tidak dipakai episode 2+.
- **Ikon pasukan banner tegak + shield kecil di kain** —
  terkunci vonis Skipper 17:47 WIB (sub-bagian "Ikon pasukan
  banner TERKUNCI" di bawah); blok kotak pasukan tidak dipakai
  episode 2+, **power tetap logo sekarang**.
- **Hierarki label terkunci** — vonis Skipper 18:04–18:11 WIB
  (sub-bagian "Hierarki label TERKUNCI" di bawah): wilayah
  renggang sepia, kota penting kastil lingkaran merah, kota
  cerita titik merah italic, pasukan label bawah banner, laut
  italic renggang miring sejajar ombak, sungai italic alur,
  peristiwa label langsung di titik keep-out keras; **tag
  sobek pensiun episode 2+**.
- Aturan lanskap per mode yang sudah terkunci tetap berlaku di
  dalam gaya ini (tactical gunung saja; war pohon+gunung; region
  tanpa pohon) **[riwayat; ep2+ pohon+gunung war saja]** — gaya B mengubah cara menggambarnya, bukan
  keberadaannya.

Syarat Kowalski yang ikut terkunci bersama vonis ini (diusulkan
Kowalski saat contact sheet diserahkan, bukan kata Skipper):
**wilayah yang sedang dibahas ditegaskan sesaat** — rembesan
gradasinya dan/atau fill-nya naik tipis — agar terbaca di
layar kecil saat penonton harus tahu wilayah mana yang berubah;
di luar momen itu gaya halus B berlaku penuh. Penegasan ini
menggantikan cara ep1 "wilayah dibahas menyala penuh" untuk
episode 2+; sebutan sambil lalu tetap cukup label + gradasi biasa.

### Border gradasi wash dosis +1 wash kuat TERKUNCI (2026-12-21 sore; koreksi 2026-12-23 11:09 "ga pakai hard h3"; wash kuat dikunci Skipper 2026-12-23 20:55 "Oke kunci")

**Wash kuat terkunci 20:55:** model gradasi sama, peak act 0,80 bg 0,55 vas 0,65 grey 0,44, fill tengah 0,24, lebar gradasi 16 px; render ulang base, bukan patch. **Aturan baru 20:55: wash region+tactical JANGAN menyerupai parchment: wash tidak boleh sewarna/menyatu dengan parchment base, wajib terbaca beda dari parchment (Skipper 2026-12-23 20:55).** Gate preflight menolak peak/fill menyimpang (pengaman terukur); beda wash-vs-parchment per frame cek mata wajib, ambang piksel belum terverifikasi dan tidak dikarang. Acuan: `region-wash-kuat-terkunci-20261223.png`, `tactical-wash-kuat-terkunci-20261223.png` (manifest acuan; frame region-map/tactical-target-war lama ditarik). Angka fill 0,15/peak lama di bawah adalah riwayat yang digantikan.

Kata Skipper persis: 16:24 WIB "bagian border itu bukan outline
mentah gitu, tapi dia gradasi gitu ini aku ga cocok semua" —
menolak varian outline mentah. 16:47 WIB atas contact sheet
gradasi: "Oke untuk hasil yang kamu mencoba gradasi itu
sepertinya si nomor gradasi lebar ini oke. Tapi mungkin warna
filternya opasitinya dinaikkan dikit. Untuk yang tengahnya bukan
untuk yang border gradasinya." 17:14 WIB atas contact sheet
fill: "Oke cocok saran kowalski". 17:15 WIB: "Oke kunci".
17:20 WIB soal celah antarwilayah: "Bukan fill tengah bolong.
Tapi di kadang, wolayah france itu ga sepenuhnya berhinpitan
bprdernya dengan wilayah sebelahanua". 17:33 WIB atas contact
sheet celah antarwilayah, memilih varian 3: "Variasi no 3".
18:55 WIB: "Lalu, untuk fill colour wash nya. Dinaikan lagi".
18:59 WIB atas contact sheet fill wash naik memilih nomor 3
(fill +0,15): "No 3".

Yang terkunci:

- Border wilayah = **gradasi warna rembes dari tepi**: paling
  pekat di garis batas, memudar eksponensial ke interior
  parchment/ivory. Tanpa garis outline keras (dashed sepia /
  solid gelap tidak digambar di region/tactical mode ini).
- **Lebar gradasi ±16 px pada skala uji 960×540** (varian lebar;
  varian sempit ±6 px tidak dipilih). Angka terkunci pada skala
  uji itu; skala 1080p diturunkan proporsional dari lebar area
  peta dan diverifikasi contact sheet Baghdad sebelum render
  episode.
- **Fill tengah lantai opasitas +0,24** [0,15 digantikan wash kuat terkunci 2026-12-23 20:55]: interior jauh dari
  batas naik ke lantai 0,15, bukan bidang warna penuh. Rumus
  engine `a = max(dens*grad, fill*ext) * mott` — di tepi
  gradasi di atas lantai fill, jadi **border gradasi lebar
  16 px tidak diperkuat** oleh fill. Angka awal +0,06 usulan
  Kowalski yang disetujui Skipper ("Oke cocok saran kowalski"
  lalu "Oke kunci"), lalu dinaikkan Skipper 18:55 WIB "Lalu,
  untuk fill colour wash nya. Dinaikan lagi" dan 18:59 WIB
  memilih nomor 3 contact sheet fill wash naik ("No 3"):
  **+0,15 terkunci sebagai angka**.
- **Penutup celah antarwilayah varian GAP B** (vonis Skipper
  17:33 WIB "Variasi no 3"): poligon tetangga yang tidak
  sepenuhnya berhimpitan meninggalkan strip parchment tak
  bertuan di antara dua pita gradasi. Gabungan mask semua
  wilayah dibagi ke **wilayah terdekat** (Voronoi, maks 10 px
  skala final): piksel celah dimiliki wilayah terdekat,
  gradasi merembes ke celah dan bertemu tetangga di tengah
  celah, **puncak gradasi tetap di tepi asli** poligon —
  bukan dilasi mask (menggeser puncak, terasa outline) dan
  bukan gradasi dua sisi (pita ganda tegas). `ext` pada rumus
  di atas = mask wilayah sesudah pembagian celah ini.
- Berlaku **region dan tactical**. **War tidak terpengaruh**
  (wash wilayah tidak masuk frame war sempit; panel war identik
  di semua varian fill). **World tidak diubah** (Skipper
  15:30 WIB: "World menurutku dah oke").
- Engine: konfigurasi gaya episode `style.border_gradasi`
  (`{on, lebar_px, fill_tengah, peak}`; template ep2 1258 menyala
  16/0,24), diteruskan `block_engine.py` ke
  `render_region`/`render_tactical` → `kit.render_base`
  (`GRADASI_EP2`, dens = peak di garis batas: aktif 0,80,
  latar 0,55, vasal 0,65, grey 0,44 terkunci 20:55; warna dilembutkan ke
  kertas). Tanpa konfigurasi itu jalur ep1 tidak berubah;
  konfigurasi masuk hash cache shot.
- Acuan visual: `~/workspace/your_files/contact-sheet-fill-wash-naik-20261221.png`
  (nomor 3, fill +0,15), `contact-sheet-border-gradasi-fill-20261221.png`
  (kolom +0,06 lama) dan `contact-sheet-border-gradasi-20261221.png`
  (panel lebar), shot asli B8-03 + war B8-06; penutup celah
  `contact-sheet-border-gap-20261221.png` (panel GAP B),
  France B1-03 + Konstantinopel B8-03.

### Base feel region TERKUNCI — parchment ivory tingkat 2 (koreksi Skipper 2026-12-21 18:22)

Kata Skipper persis atas visual terkunci region: "Base mapnua
sekarang berwarna. Sedangkan tadi tidak". Diagnosis: feel
Aquilan tingkat 2 panel uji gradasi/paket align hanya ada sebagai
patch di salinan engine uji (`work-gradasi/fill006`), belum
pernah dipropagasi ke repo — border gradasi, label, banner, dan
pohon terkunci, tapi base region engine masih sage/cokelat lama
(gain relief 0,34, tint tanah 0,4), jadi render engine berwarna
sedangkan panel uji ivory pucat.

Yang terkunci untuk **region episode 2+**:

- Base = **parchment ivory pucat nyaris tak berwarna** seperti
  panel uji: kertas 244,239,226, tint tanah 0,10, garis pantai
  sepia lembut; wash laut pale blue-grey light 242,247,248
  TERKUNCI (Skipper 18:59 "Perbaiki wash colour dari lautnya.
  Buat lebih light kira kira 50% agar tidak mirip dengan land",
  19:03 "No 3 tapi tonenya jangan blue. Ke cream", lalu atas
  contact sheet laut cream 19:06 "Better no 1 ya" memilih nomor
  1 no3 blue, menolak cream) supaya laut terbaca beda dari land
  ivory, menggantikan laut parchment 245,240,229; tekstur B++
  terkunci
  (Skipper 18:26 "Kok tektsutenya hilang ya?", 18:29 "Opsi 3
  tapi masih kurang kuat aedikit", 18:32 "Opsi 3"): gain relief
  region 0,38, mottling 0,14, tekstur kertas 1,30×, kontur
  alpha 0,30,
  (140,122,98) alpha 0,35. Warna hanya dari gradasi border
  wilayah, ikon/label, dan sungai — bukan bidang tanah
  hijau/cokelat.
- Gradasi lebar ±16 px + fill tengah +0,15 + penutup celah
  GAP B, hierarki label, dan skala region opsi A 0,75× tetap
  persis terkunci di atas feel ini.
- Engine: konfigurasi gaya episode
  `style.base_feel: "aquilan-l2"` (template ep2 1258 + 24
  config blok menyala), diteruskan `block_engine.py` hanya ke
  `render_region` → `kit.render_base(feel=...)`
  (`FEEL_EP2`/`feel_cfg` di `mapstyle/kit.py`); konfigurasi
  masuk hash cache shot supaya cache base berwarna lama tidak
  dipakai. Tanpa konfigurasi itu jalur episode 1 persis.
  **Tactical, war, dan world tidak diubah vonis ini** (war
  ditunda Skipper 18:18 "War map nanti").
- **Kerapatan gunung region dirapatkan** (Skipper 18:23 WIB
  "Oke. Setelah otu. Pegununan dan gunung. Cek kerapatannya.
  Sekarang jedanya jarang jarang sekali"): model gunung versi
  sebelumnya tetap, tapi ambang DEM region 1600→1000 m, grid
  spacing 34→22 px skala 1280, syarat lereng punggungan, dan
  rantai `range_` lebih sering — glyph membentuk pegunungan
  mengikuti relief seperti reference, bukan tersebar jarang dan
  bukan karpet di dataran tinggi. Konfigurasi
  `style.landscape.kerapatan_gunung: "rapat-ep2"` (template
  ep2 1258 + 24 config blok), region saja; tactical/war/ep1
  tidak diubah. Bukti visual region sama: France B1-03
  22→64 glyph, Konstantinopel B8-03 6→201 glyph.
- **Gunung region single volume 0,85× outline −20% TERKUNCI**
  (Skipper 2026-12-21 18:32 "Gunungnya terlalu kaku. Misal ada
  versi bertumpukan gimana? Jadi bukan single gini", 18:37 "Kok
  kotor sekali ya? Apa outlinenya?", 18:41 "Terlalu tipis. Dan
  juga garisnya tidak rapih", 18:44 "Coba kembalikan ke yang
  single tadi aja", 18:48 "Opsi no 1. Tapi volume gunung
  dikurangi sedikit", 18:50 "No 2. Lalu outlinenya ditipiskan
  sekitar 20 persennya", 18:55 atas contact sheet outline −20%
  memilih nomor 2: "No 2"): gunung region episode 2+ = **single
  opsi 1** (bukan bertumpuk dua lapis/rantai tiga/elevasi),
  **volume glyph 0,85×**, **outline ditipiskan 20%** lebar
  1,25k→1,00k dan ridge ikut −20%; tinta, alpha, arsir,
  retakan, foot ticks, dan geometri wobbly persis glyph lama
  (bukan outline tipis pucat, bukan garis rapi antialias nomor
  3). Kerapatan rapat `rapat-ep2` tetap. Engine: konfigurasi
  `style.landscape.gunung: "single-085-outline20"` (template
  ep2 1258 + 24 config blok menyala), digambar
  `landscape.py` hanya di level region lewat
  `landscape_sketch.peak_outline20`/`range_outline20`
  (supersample 4× supaya −20% benar, bukan lompat pembulatan
  PIL −50%); tanpa konfigurasi itu jalur episode 1 persis.
  Tactical, war, dan world tidak diubah vonis ini. Acuan
  visual: `contact-sheet-gunung-outline20-20261221.png`
  nomor 2.
- Acuan visual: `~/workspace/your_files/contact-sheet-fill-wash-naik-20261221.png`
  (nomor 3 fill +0,15) dan `contact-sheet-paket-align-20261221.png`
  (panel region); render ulang
  `visual-terkunci-region-20261221.png` sesudah perbaikan ini
  harus ivory pucat yang sama, bukan berwarna.

### Visual region map TERKUNCI FINAL (vonis Skipper 2026-12-21 19:35 WIB, dikunci lagi 20:00 WIB, dikunci ulang 20:02-20:11 WIB)

Kata Skipper persis atas visual terkunci region France +
Konstantinopel: "Oke kunci visual ini untuk region map".
Sesudah perbaikan gunung layering, tambah kota, font negara,
dan river route, Skipper 20:00 WIB: "Oke berarti region udah
aku kunci lagi. Dan juga perbaikan perbaikannya udah dirapikan
ya?" lalu "Jangan sampai yang basi membingungkan". Sesudah itu
Skipper 20:02 WIB: "Aku ingin region itu itu tetap ada gunung.
Namun tidak ditampilkan di region itu sendiri", "Tampilan
gunung muncul di tactical", "Tacrical map menggunakan region
map namun zoom lebih dekat", "Warna sungai di region map di
rendahkan dikit ahar tidak terlalu menghighlight", "Kunci
ulang region map nya setelah ini". Skipper 20:09 WIB menunjuk
shield Mesopotamia terlalu dekat font dan Baghdad dua titik;
diagnosis busur label + titik peristiwa 61 km tenggara kota
diterima, Skipper 20:11 WIB: "Oke oerbaiki". Visual tiga
panel France + Konstantinopel + Mesopotamia Baghdad adalah
**acuan final region map episode 2+** —
paket utuh berikut tidak diutak-atik lagi tanpa vonis baru
Skipper, dan render region berikutnya wajib cocok ciri
dengan acuan ini:

- Gradasi border rembes lebar ±16 px skala uji + fill tengah
  +0,15 + penutup celah antarwilayah varian 3 (wilayah
  terdekat); bukan outline mentah, bukan wash penuh ep1.
- Base parchment ivory feel tingkat 2 + tekstur B++ (tex
  1,30, mottling 0,14, kontur 0,30, gain relief 0,38);
  wash laut pale blue-grey light 242,247,248, terbaca beda
  dari land, bukan cream.
- Gunung **data tetap, glyph tidak ditampilkan di region**
  (Skipper 20:02 WIB): model single opsi 1 volume 0,85x
  outline -20% (1,25k->1,00k, ridge ikut -20%), kerapatan
  rapat `rapat-ep2` tetap dihitung engine (`gunung_data_peaks`,
  `gunung_tampil: false` region), tetapi layer glyph tidak
  dikomposit ke frame region. **Digantikan 20:31-20:36:**
  pohon + gunung tidak ditampilkan di region **dan tactical**,
  data lokasi tetap (`gunung_tampil: false` keduanya), muncul
  di war nanti mengacu lokasi region/tactical; war belum
  dibuat. Relief/shading base tetap — yang hilang glyph,
  bukan tekstur relief. Konfigurasi
  `style.landscape.gunung_level: "war-saja"` template Baghdad
  + 24 config; tanpa itu jalur lama persis. Bukan gunung
  bertumpuk; `tactical-saja` basi/digantikan.
- Gunung region **layering mode nomor 2** (Skipper
  2026-12-21 19:35 WIB "Aku ingin posisi gunung di region
  map ini sebagai layering mode", 19:40 atas
  contact-sheet-gunung-layering memilih "2"): gunung layer
  terpisah **di atas wash gradasi**, di bawah sungai,
  label negara/kota, banner, dan shield; keep-out kotak
  label negara/kota/banner/peristiwa (kotak label/kota
  dari RR boxes, banner/peristiwa/shield/kompas dari avoid
  shot), sungai tidak ikut terpotong kotak label.
  Konfigurasi `style.landscape.gunung_layer: "atas-wash"`
  region + tactical dari region episode 2+; tanpa itu jalur
  lama persis, war/world/episode 1 tidak diubah. Di region
  dan tactical layer gunung tidak ditampilkan (20:31-20:36),
  data/keep-out tetap dihitung untuk acuan war. Acuan gambar
  final visual tiga panel terbaru penguncian ulang
  20:02-20:11 WIB; visual region berglyph gunung + sungai
  terang + shield dekat busur + Baghdad dua titik
  sebelumnya basi/digantikan, jangan tampilkan sebagai
  terkunci.
- Hierarki label skala region 0,75x: wilayah renggang sepia
  maks 3, kota penting kastil lingkaran merah penuh + serif
  besar tanpa shield di castle, shield faksi di atas nama
  negara posisi dinaikkan sedikit (8xS) **dihitung dari
  titik tertinggi busur label** (bow 0,10 x panjang label
  baris teratas dikompensasi; label dua baris memakai baris
  atas + bow-nya) sehingga jarak shield ke huruf tengah
  konstan label pendek/panjang — MESOPOTAMIA tidak lagi
  lebih dekat dari PERSIA (perbaikan Skipper 20:09-20:11,
  region + tactical; label tactical datar bow 0 jarak sama,
  shield castle tactical lama dihapus). Kota cerita titik
  merah italic, peristiwa label langsung di titik subjek
  keras keep-out, tag sobek pensiun. **Peristiwa kota
  penting yang sama tidak titik kedua**: pin bernama kota
  penting (mis. "Baghdad 1258") ditempel engine ke
  koordinat kastil kota itu, digambar **cincin peristiwa
  mengelilingi kastil + label di bawahnya**, tanpa titik
  merah terpisah; titik peristiwa terpisah hanya lokasi
  bukan kota (kamp pengepungan, medan tempur). Gate
  preflight `peristiwa_kota` **warn** ep2+ bila titik data
  peristiwa bernama kota penting >5 km dari koordinat kota
  (renderer menempel cincin, data tetap diperingatkan).
- **Tabel angka final tunggal region/tactical ep2+** (sumber engine `label_hierarki.py` `SKALA_SIMBOL_*`/`SKALA_FONT_*`; angka lama di riwayat bawah DIGANTIKAN tabel ini):

  | Elemen | Region 2000 | Tactical 1000 |
  |---|---:|---:|
  | Simbol banner | tidak tampil | 0,52x |
  | Simbol kota utama | 1,426x | 1,55x |
  | Simbol event | 1,80x | 1,80x |
  | Simbol kota kecil | 2,5704x | 2,10x |
  | Simbol shield negara | 1,105x | 1,0x |
  | Font kota besar | 1,5671x | 2,004x |
  | Font kota kecil | 2,1458x | 2,475x |
  | Font pasukan | tidak tampil | 1,30x |
  | Font laut | 0,9031x | 1,25x |
  | Font sungai | 0,9031x | 1,625x |
  | Font negara | 1,547x | 1,40x |
- Font negara region riwayat **nomor 3 1,40x — DIGANTIKAN tabel final 1,547x** (Skipper
  2026-12-21 19:40 "Naikan ukuran font negara", 19:43
  "No 2" lalu 19:44 "No 3 deh", **nomor 2 dibatalkan**):
  ukuran + tracking label negara 1,40x, shield di atas
  nama mengikuti naik. **Label negara prioritas**: bila
  kotaknya menabrak kota/label lain atau tepi frame,
  label digeser ke tempat bebas terdekat / di-clamp ke
  dalam frame, tidak di-drop karena kota — Champagne
  tidak hilang dan Rum tidak terpotong pada frame acuan
  (dropped kosong, visual terkunci region dirender ulang
  dengan tambah kota nomor 2 + gunung layering nomor 2).
  Region episode 2+ saja; tactical/war/world/ep1 tetap.
- Nama sungai format "Nama R." R. di belakang mengikuti
  alur, setiap sungai yang benar-benar digambar bernama
  dari data Natural Earth; label tanpa garis tidak tampil.
  **Warna sungai region direndahkan sedikit** (Skipper
  20:02 WIB agar tidak terlalu highlight): layer sungai
  region alpha + desaturasi **0,62x** ke parchment
  (`style.landscape.sungai_region_redup: 0.62`), label
  "Nama R." tetap terbaca; sungai tactical normal.
- **River route DIPERBAIKI semua wilayah region ep2+**
  (Skipper 2026-12-21 19:48 "Terus check river routenya.
  Apakah sudah benar dan presisi?", audit menemukan garis
  benar tapi kelengkapan salah, lalu 19:51 "Perbaiki. Ini
  nanti utnyk semua wilayah kan? Ga cuma france dan
  byzantoum?"): **iya, semua wilayah**, bukan France/
  Byzantium saja. Seleksi sungai **per sungai utuh** (nama
  terseragam) ambang **panjang busur km** di frame, region
  **>= 120 km**, bukan per potongan segmen derajat;
  sungai utara-selatan tidak dirugikan (Sakarya, Schelde,
  Yonne, Simav tampil lagi). Nama lolos = **semua
  potongannya digambar**, sungai tidak terpotong tengah
  darat (Loire/Maas/Rhine menyambung). **Sungai cerita**
  data-shot (`sungai_cerita`/`label_sungai`) digambar
  eksplisit walau di bawah ambang. Nama ganda diseragamkan
  (Rhin/Rhein -> Rhine, Al Furat -> Euphrates). Anchor
  label **tengah panjang busur**, sudut jendela busur,
  digeser sepanjang busur bila menabrak kota/label
  (Seine/Paris). Garis `landscape.py` dan label
  `label_hierarki.sungai_tergambar` memakai seleksi sama
  `mapstyle/river_route.py:pilih_sungai`, aktif lewat
  `style.landscape.sungai_route: "utuh-km-ep2"` template
  Baghdad + 24 config; tanpa konfigurasi jalur lama ep1
  persis. Bukti uji France 13 sungai, Konstantinopel 3
  (Evros/Sakarya/Simav), Mesopotamia Baghdad 6
  (Euphrates/Tigris/Karkheh/Shatt al Hillah/Gharraf
  Canal/Qezel Owzan).
- Jumlah kota region kepadatan lama **nomor 2 — DIGANTIKAN kota tersebar semua wilayah** (region France 11/Konstantinopel 12/Mesopotamia 11; tactical penuh 19/17/16 frame acuan) (Skipper
  2026-12-21 19:36 "Di region map ini. Aku ingin kamu
  menambah jumlah kota di mapnya", 19:42 atas
  contact-sheet-tambah-kota-region "No 2"): France 10 kota
  dan Konstantinopel 8 kota pada frame acuan. Daftar kota
  kecil bersejarah adalah **data resmi engine per region**
  `engines/atlas-chronicle-1204/engine-block/data/kota-kecil-region.json`
  (France tambahan Amiens, Orléans, Chartres, Auxerre,
  Dijon, Metz; Konstantinopel tambahan Didymoteicho,
  Anchialos, Gallipoli, Nicomedia, Prusa), aktif lewat
  `style.kota_tambah: {level: 2}` template Baghdad, region
  hierarki label episode 2+ saja. Kota penting/cerita tetap
  prioritas; kota tambahan titik merah nama kota kecil
  prioritas terendah, namanya pindah atau kotanya gugur
  supaya **label negara tidak ter-drop karena kota
  tambahan**. Tanpa konfigurasi jalur lama persis;
  war/world/episode 1 tidak diubah; tactical dari region
  memakai kota tambahan yang sama.
- **Region 2000 + tactical 1000 TERKUNCI** (Skipper
  2026-12-21 20:57-22:14 WIB): font region nomor 2 (0,85x;
  nomor 3 dikoreksi Skipper sendiri), jumlah kota region
  dikurangi lalu **tersebar di semua wilayah dalam frame**
  (bukan hanya area event), **banner pasukan hanya region
  dan tactical** (vonis Skipper 2026-12-23 09:26-09:28
  menggantikan tactical/war; war/micro/world tanpa banner,
  unit micro terkunci 13:45; banner tampil bila shot
  mendeklarasikan `banner_pasukan`, shield di atas nama
  negara tetap), camp/event kecil hanya
  tactical/war (cincin peristiwa kota penting tetap region),
  font kota 2000+1000 naik 20%, lalu di 2000 font+logo kota
  besar turun 20% dan kota kecil naik 20%, **font kota kecil
  region+tactical naik 25%** dari sheet itu, **font sungai
  tactical naik 30%**, **kota tactical penuh semua screen**
  seperti volume awal region, **inset tactical pojok kanan
  atas**. Skipper 22:13 "Kunci. Tapi itu kok champagne ya?
  Bukan HRE?" dan 22:14 "Oke. Mungkin analisa juga
  peletakan negara dan vassal label itu".
- **Analisa label negara/vassal terkunci:** anchor label
  negara/vassal wajib di dalam poligonnya sendiri
  (pole-of-inaccessibility/polylabel), geseran menghindari
  kota/label lain hanya diterima bila pusat label tetap di
  poligon sendiri; vassal sempit tidak hilang diam-diam
  (fallback anchor polylabel ukuran hierarki lebih kecil,
  teks boleh menjulur tepi sempit selama anchor+shield di
  wilayahnya). Hierarki maks 3 region / 2 tactical:
  **negara aktif > vassal aktif/cerita > negara tetangga >
  vassal tetangga**, lalu luas poligon terlihat. Temuan
  label manual lama yang salah dan basi: CHAMPAGNE di
  6,7/48,15 jatuh di HRE (Champagne benar anchor
  4,23/48,70 Troyes/Reims, HRE dilabeli di timur);
  FRANCE lama jatuh di Angevin; BULGARIA lama jatuh di
  Byzantine; MESOPOTAMIA/PERSIA adalah label geografis,
  bukan label negara (diganti ABBASID/ZENGID/MONGOL
  EMPIRE sesuai poligon). Label eksplisit harness lama
  jangan dipakai sebagai acuan.
- Proporsi terkunci di `label_hierarki.py` per level
  (`skala_font`/`skala_simbol` region vs tactical), data
  kota resmi tersebar/penuh di
  `data/kota-kecil-region.json` (region France 11 /
  Konstantinopel 12 / Mesopotamia 11; tactical 19/17/16
  frame acuan, peran penting/cerita/tambahan),
  konfigurasi `style.region_tactical_terkunci` template
  Baghdad + 24 config, gate preflight ERROR ep2+ `zoom_region`,
  `zoom_tactical`, `banner_region`, `camp_region`, inset
  tactical wajib deklarasi kanan atas; anchor poligon dan
  kota tersebar/penuh dijaga data resmi + render dropped kosong; pengecualian zoom hanya
  `alasan_zoom` tertulis.
- Acuan visual terkunci di repo:
  `review-image/region-tactical-ep2-terkunci-20261221/`
  (contact sheet + panel France/Konstantinopel/Mesopotamia
  region 2000 dan tactical 1000, dropped kosong semua
  panel, ciri dicek dari gambar: Champagne di
  Troyes/Reims + HRE timur, region tanpa banner/camp,
  tactical kota penuh banner+nama inset kanan atas,
  Baghdad satu kastil bercincin). Folder
  `review-image/region-ep2-terkunci-20261221/` basi/
  digantikan dan dihapus 2026-12-21 22:52 WIB atas vonis
  Skipper, jangan tampilkan sebagai terkunci.
- War dan world belum dikunci visual ini: war masih ditunda
  ("War map nanti", 18:18; 20:31 war jangan dibuat dulu),
  world tidak diubah ("World menurutku dah oke", 15:30).
  Episode 1 apa adanya.

### Pohon war TERKUNCI (vonis Skipper 2026-12-21 sore)

Kata Skipper persis: 17:15 WIB "Untuk landacape. Pohonnya aku
masih tidak suka" — pohon sepia hasil uji sintesis ditolak.
17:16 WIB "Untuk beberapa tempat. Masoh ada sampah rumput
rumput steppa itu". 17:35 WIB atas contact sheet uji pohon
memilih model varian 4: "4 oke ya? Mungkin pewaranaanya", lalu
atas contact sheet pewarnaan memilih nomor 2: "2".

Yang terkunci:

- Model pohon war = **siluet miniatur tegak ber-bayangan**:
  kanopi tiga lingkaran, batang, bayangan jatuh di alas,
  highlight lengkung di atas. Bukan pinus hatched, bukan
  rumpun lengkung arsir, bukan pohon sepia lama.
- Pewarnaan = **olive pudar menyatu parchment** (isi
  148,146,112; outline 112,108,82; batang 110,100,76;
  highlight 214,210,178), bukan olive-sepia sekarang, bukan
  zaitun dalam, bukan sepia cokelat hangat.
- **Tanpa rumput stepa sama sekali** episode 2+: glyph rumput
  stepa dibuang di sumbernya di engine, bukan inpaint frame.
- Landscape per mode ep2+ final: **war pohon+gunung selalu ada**,
  region/tactical tanpa pohon dan tanpa gunung tampil (data lokasi tetap untuk war); micro pohon/gunung/kontur tampil sebagai base generatif terkunci 20:25 (lihat §War/micro), bukan glyph code; kalimat lama region/tactical gunung saja DIGANTIKAN, **gunung versi
  sebelumnya dipertahankan**. World dan episode 1 tidak
  berubah.
- Engine: `style.landscape.pohon: "miniatur-olive-pudar"`
  (template ep2 1258 + 24 config blok menyala), digambar
  `landscape.py` pohon code hanya di level war (micro memakai base generatif terkunci 20:25); tanpa konfigurasi itu
  jalur ep1 persis. Acuan visual:
  `~/workspace/your_files/contact-sheet-pohon-war-20261221.png`
  (panel 4) dan `contact-sheet-pohon4-warna-20261221.png`
  (panel 2 olive pudar), shot war asli B8-06.

### Ikon pasukan banner TERKUNCI (vonis Skipper 2026-12-21 sore)

Kata Skipper persis: 17:45 WIB sambil mengirim reference peta
Tiongkok (`~/workspace/user/files/1000066378_6_xbsq.jpg`, banner
merah vertikal): "Oke. Aku ingin merubah icon pasukan dengan
power. Power tetap logo sekarang. Pasukan ingin kuganti pakai
banner seperti banner merah ini bentuknya". 17:47 WIB atas
contact sheet pasukan banner memilih varian 3: "Aki suka no 3".

Yang terkunci:

- Ikon pasukan episode 2+ = **banner tegak bentuk banner merah
  reference**: tiang, palang atas, finial emas, kain vertikal
  menjuntai takik ekor burung **warna faksi**, lipatan kain,
  lis emas atas, dan **shield kecil kertas berlis emas di
  kain** (varian 3; bukan banner polos varian 2, bukan standar
  lebar berumbai varian 4 yang mulai menutupi titik kontak).
- **Power tetap logo sekarang** — shield/logo negara di ibu
  kota dan pasukan beraksi perang tidak diganti banner ini;
  banner menggantikan glyph blok kotak pasukan saja.
- Satu banner per blok/unit pasukan, alas tiang di tapak blok,
  kain sempit menjulang ke atas supaya tidak menutupi pasukan,
  panah, dan titik kontak; unit bergerak bannernya ikut
  bergerak, pecah sesudah kontak banner bergeser dan memudar.
  Tapak banner (kotak menjulang ke atas) yang dipakai gate
  still/landscape, bukan tapak blok lama.
- Berlaku glyph pasukan **war** (blok terpanggang dan unit
  animasi) dan blok pasukan tactical bila digambar jalur yang
  sama. Region pasukan **tidak selalu ada** — hanya bila cerita
  pergerakan pasukan; panah rute region/tactical tetap panah.
  World dan episode 1 tidak berubah.
- Engine: konfigurasi gaya episode
  `style.pasukan: "banner-shield"` (template ep2 1258 + 24
  config blok menyala), glyph `draw_banner` di
  `mapstyle/symbols.py`, dipakai `war_v18.render_war` dan
  `war_anim` (spec/draw/footprint/static_boxes) lewat
  `block_engine.py`; tanpa konfigurasi itu blok ep1 persis;
  konfigurasi + glyph masuk hash cache shot. Acuan visual:
  `~/workspace/your_files/contact-sheet-pasukan-banner-20261221.png`
  (panel 3 banner + lambang), shot war asli B8-06.

### Hierarki label TERKUNCI (vonis Skipper 2026-12-21 sore)

Kata Skipper persis: 18:04 WIB atas contact sheet variasi label
(7 jenis × 4 variasi): "1. A 2. Aku suka A. Tapi logo kastilmu
carikan opsi lain 3. B 4. B 5. C tapi dengan garis garis seperti
D 6. A 7. Opsi lain. Aku suka saranmu, namun aku takut dia
rentan tertutup still". 18:08 WIB mengirim reference logo
kastil (`~/workspace/user/files/1000066583_7_x02a.jpg`):
"Kastil logo gunakan yang ada di dalam lingkaran itu. Warnanya
sesuaikan". 18:09 WIB: "Untuk laut. Tadi aku suka opsi D aja"
dan "Kastil pakai ini aja. Yang merah". 18:15 WIB koreksi
kastil: menolak lingkaran tengah garis merah berombak ("Bukan
ini") dan mengonfirmasi "Nah" pada panel lingkaran merah
penuh kastil parchment
(`~/workspace/your_files/contact-sheet-kastil-lingkaran-20261221-merah-kota.png`)
— itu glyph terkunci, bukan lingkaran garis berombak.
18:11 WIB koreksi peristiwa atas contact sheet label iterasi2:
"Untuk peristiwa. Pakai opsi C ini" — label langsung di titik
dengan keep-out subjek keras, bukan kartus sudut aman. 18:12
WIB koreksi laut: memilih nomor 3 contact sheet laut sejajar
ombak — italic renggang miring sejajar ombak, menggantikan
opsi D 18:09. 18:18 WIB atas contact sheet skala label:
"Region map dulu. War map nanti. Region map opsi A" — skala
elemen label/ikon **region opsi A = 0,75× lebih kecil**;
**tactical dan war tetap 1,0×** sampai vonis terpisah, skala
war ditunda Skipper ("War map nanti"), jangan ubah skala war.
19:06 WIB: "simbol pasukan lebih kecil (banner), logo kota
lebih besar baik kota utama dan kota event, logo kota kecil
juga diperbesar"; 19:11 WIB atas contact sheet skala simbol:
"Ini nomor 3" — **skala simbol region nomor 3 terkunci:
banner 0,65×, kota utama 1,55×, event 1,80×, kota kecil
2,10×**, faktor relatif sesudah skala region 0,75×, region
episode 2+ saja; tactical/war tetap 1,0×, world tidak diubah.
19:23 WIB: "logo pasukan kecilkan lagi, lalu posisi shield
terhadap font dinaikan sedikit"; 19:27 WIB atas contact sheet
banner shield naik: "Yang ini opsi nomor 2" — **banner region
0,52× dan shield di atas nama negara naik 8×S dari posisi
terkunci 19:16, nomor 2 terkunci**, region episode 2+ saja;
nama pasukan tetap font C 1,30×, tactical/war/world tidak
diubah.
Posisi teks kota, kotak glyph, zona avoid, dan keep-out
peristiwa digeser mengikuti logo yang membesar. 19:08 WIB:
"Nama negara seperti byzantium empire di atasnya diberi shield
yang saat ini ada di atas castle. Hapus shield itu dari
castle"; 19:12 WIB shield samping kiri/kanan diuji
("Sepertinya better disamping kanan atau kirinya ya"); 19:16
WIB atas contact sheet shield samping: "1 aja" — **shield di
atas nama negara nomor 1 terkunci, shield castle dihapus**,
region episode 2+ saja; tactical/war/world tidak diubah.
19:16 WIB: "atur font font untuk nama kota, kota besar dan
kecil. nama pasukan lebih besar sedikit"; 19:19 WIB atas
contact sheet font kota pasukan: "Opsi C" — **font opsi C
terkunci: kota besar 1,45×, kota kecil 1,30×, nama pasukan
1,30×**, faktor relatif sesudah skala region 0,75×, region
episode 2+ saja; tactical/war tetap 1,0×, world tidak diubah.
Kotak teks kota dan keep-out label rute/pasukan mengikuti
font yang membesar.
19:26 WIB: "tulisan nama laut diperjelas. Lalu font nama kota
dibesarkan sedikit"; 19:27 WIB: "Font sungai dinaikan juga";
19:31 WIB atas contact sheet gabungan laut/font kota/sungai:
"Opsi B tapi nama kota kecil dibesarkan lagi" (opsi C sheet
gabungan dibatalkan "Stop", tidak dipakai) — **opsi B
terkunci: nama laut 1,25× alpha penuh warna lebih tegas
(70,105,125), font kota besar +15% dari opsi C menjadi
1,67×, nama kota kecil dibesarkan lagi di atas opsi B
menjadi 1,65×, font sungai 1,25×**, nama pasukan tetap
1,30×, region episode 2+ saja; tactical/war/world tidak
diubah. Acuan
`~/workspace/your_files/contact-sheet-laut-font-kota-sungai-20261221.png`
panel B, kota kecil lebih besar dari panel itu.

Yang terkunci, satu paket:

1. **Wilayah A** — label renggang sepia searah sumbu mengikuti
   bentangan wilayah, **maksimal 3 per frame region** (wilayah
   aktif didahulukan), dikurangi dan diperkecil di tactical
   (maksimal 2), **tidak ada label wilayah di war**.
2. **Kota penting A** — logo **kastil lingkaran merah penuh
   untuk semua kota penting** (lingkaran merah penuh, kastil
   parchment tiga menara berpanji emas di dalamnya, gerbang/
   jendela merah; koreksi Skipper 18:15, merah tetap bukan
   warna faksi) + label serif besar; **shield kecil faksi di
   atas nama negara** (terkunci 19:16), shield di castle
   dihapus.
   Kota penting dinyatakan data episode
   (`style.city_priority.penting`, cadangan `rank`).
3. **Kota biasa B** — **titik merah + italic nama kota kecil
   1,65× dibesarkan lagi (opsi B terkunci 19:31)**, kota
   cerita (`style.city_priority.story_lite`) plus kota kecil
   tambahan kepadatan nomor 2 terkunci 19:42 dari data resmi
   per region (`style.kota_tambah: {level: 2}`); kota
   penting/cerita prioritas, tambahan mengalah ke label
   negara; kota di luar itu tidak digambar di mode ini.
4. **Pasukan B** — label kecil **warna faksi di bawah banner**
   varian 3 terkunci (label war ber-`side`); label rute juga
   teks kecil warna faksi, tanpa tag sobek.
5. **Laut nomor 3** — label **italic renggang miring sejajar
   garis ombak, diperjelas opsi B terkunci 19:31 (1,25×
   alpha penuh warna tegas region saja)** di bawahnya (koreksi Skipper 18:12,
   menggantikan D), dari data-shot `label_laut`
   (`{text, lon, lat, angle}`), tidak dikarang engine.
6. **Sungai A** — **italic biru mengikuti alur, font sungai
   1,25× opsi B terkunci 19:31 region saja**, format
   **"Nama R." R. di belakang** (terkunci 19:26): region
   **setiap sungai yang benar-benar digambar** diberi nama
   dari data NE itu sendiri, tidak dikarang. Seleksi
   river route diperbaiki 19:51 **semua wilayah region
   ep2+**: per sungai utuh ambang **>= 120 km busur**
   (`river_route.pilih_sungai`, konfigurasi
   `style.landscape.sungai_route: "utuh-km-ep2"`), semua
   potongan nama lolos digambar tidak terpotong tengah
   darat, sungai cerita data-shot eksplisit di bawah
   ambang, nama ganda diseragamkan satu nama
   (Rhin/Rhein -> **Rhine R.**, Al Furat -> **Euphrates
   R.**), anchor tengah panjang busur digeser bila
   menabrak kota/label; label tanpa garis **tidak
   ditampilkan**. Tactical dari
   `sungai_cerita` (tanpa daftar hanya sungai besar, maksimal
   2) dan war dari `war.rivers`, format "Nama R." sama.
7. **Peristiwa opsi C** — **label langsung di titik
   peristiwa** (serif warna faksi di bawah titik pin, halo
   kertas), didaftarkan **subjek keras keep-out**
   (`label_peristiwa` di `panel_gate.HARD_KINDS`) supaya slot
   panel still dilarang menutupnya — menjawab takut Skipper
   18:04 secara aturan, bukan keberuntungan posisi. **Tag
   sobek pensiun episode 2+** (pin, label rute); world tidak
   diubah dan tetap tag lamanya. **Event di kota penting
   nomor 3 TERKUNCI (Skipper 2026-12-21 20:19 label kota
   event dan kota penting menumpuk di Baghdad, usulan warna
   font kota penting berubah jangan double; 20:20 "No 3"):**
   nama kota penting berubah **warna font event + tahun
   kecil sejajar**, **satu label saja**, cincin peristiwa
   tetap mengelilingi kastil, **tidak ada label event kedua**
   dan tidak ada titik di tengah kastil. Konfigurasi
   `style.label_event_kota: "font-event-tahun-kecil"`
   (template Baghdad + 24 config blok); tahun diambil dari
   nama pin event (mis. "Baghdad 1258" -> nama "Baghdad"
   warna event + "1258" kecil sejajar). Label dobel
   "Baghdad" hitam + "Baghdad 1258" merah di bawahnya basi/
   digantikan, jangan tampilkan sebagai terkunci. Acuan
   `~/workspace/your_files/contact-sheet-event-kota-penting-20261221.png`
   panel 3.

Engine: konfigurasi gaya episode
`style.label_hierarki: "terkunci-ep2"` +
`style.label_event_kota: "font-event-tahun-kecil"` (template
ep2 1258 + 24 config blok menyala), glyph dan helper di
`mapstyle/label_hierarki.py` digambar di sumbernya di lapisan
label `region_v17`/`tactical_v17`/`war_v18` dan pin
`block_engine.py` (bukan inpaint frame); tanpa konfigurasi
itu jalur ep1 persis; konfigurasi + modul masuk hash cache
shot. Skala per level di `label_hierarki.SKALA_LEVEL`
(region 0,75× opsi A vonis 18:18, tactical/war 1,0×):
`region_v17` menskalakan wilayah/kota penting/kota biasa/
laut/sungai, `block_engine` menskalakan label peristiwa dan
label rute hanya pada shot region (world tidak diubah).
Font opsi B di `label_hierarki.SKALA_FONT_REGION` (kota besar
1,67×, kota kecil 1,65× dibesarkan lagi, nama laut 1,25×
alpha penuh `SEA_REGION_JELAS`, font sungai 1,25× di
`region_v17`, nama pasukan/rute 1,30× di `block_engine`);
acuan panel B
`~/workspace/your_files/contact-sheet-laut-font-kota-sungai-20261221.png`
(kota kecil lebih besar dari panel itu). Skala simbol nomor 3 di `label_hierarki.SKALA_SIMBOL_REGION`
(banner 0,52× lewat `symbols.banner_size_region`/
`banner_size(..., skala=0,52)`, shield naik 8×S lewat
`label_hierarki.SHIELD_NAIK_REGION` di `region_v17`, kota
utama 1,55× dan kota
kecil 2,10× di `region_v17`, event 1,80× titik+offset label
dengan font 1,24× di `block_engine`); acuan
`~/workspace/your_files/contact-sheet-skala-simbol-20261221.png`
panel 3. Acuan visual:
`~/workspace/your_files/contact-sheet-variasi-label-20261221.png`,
`contact-sheet-label-iterasi2-20261221.png` (peristiwa opsi C),
dan `contact-sheet-kastil-lingkaran-20261221-merah-kota.png`
(panel lingkaran merah penuh kastil parchment, koreksi 18:15).

Hubungan dengan kunci lama: L12 (gaya peta v4 wash cat air) dan
aturan wash penuh §4 tetap berlaku **episode 1 apa adanya** —
tidak ada render ulang ep1 untuk gaya ini. Untuk episode 2+,
bagian ini yang berlaku bila bertentangan dengan L12/§4 soal
wash/border/pohon/laut; aturan lain L12 (proyeksi, border hanya
polity event aktif + tetangga, dsb.) tidak diubah bagian ini.
Angka border gradasi terkunci di sub-bagian di atas (±16 px
skala uji, fill +0,15); angka lain (ukuran ikon/kompas di 1080p)
disetel di render tes Baghdad dan vonis mata Skipper. Cek visual
contact sheet wajib sebelum render episode: frame harus terbaca
sebagai gaya B gradasi, bukan A, C, atau outline mentah.

## Bekal performa map generation — 4 tahap (Skipper 2026-12-21)

Kata Skipper: "Benar" lalu "Gausah diukur. ini akan menjadi bekal"
(16:07 WIB) — empat tahap ini bekal produksi berikutnya, **tanpa
pengukuran sebelum/sesudah dan tanpa klaim angka kecepatan**.
Geometri tidak di-trace ulang; yang diperbaiki cara menggambar
ulang hal yang sama. Implementasi:
`engines/atlas-chronicle-1204/engine-block/mapstyle/perf.py`,
uji `tools/test_perf.py` PASS, gate `tools/test_gate_ep2.py` PASS.

1. **Cache base map per snapshot+zoom** (`BaseCache`): lapisan
   base selesai (parchment+wash+border, sebelum glyph) disimpan
   per snapshot tahun + kamera/zoom + sidik isi img/land/wash/
   konfig/kode + `s['war']`/avoid/pin, dipakai berkali-kali
   (cache memori LRU + disk terbatas, tulis atomik). War/pin masuk
   kunci karena `finish` war membakar pasukan/simbol (review
   Sonnet sambungan), jadi base tidak dibagi antar shot beda
   war/pin.
2. **Vector masking wilayah** (`VectorMask`): mask dari poligon
   vektor terklip daratan + antialias + MultiPolygon, bisa
   menggambar wash/outline dari mask. Di jalur render sekarang
   dipakai untuk cakupan darat gate; wash visual tetap dibakar
   `render_base`.
3. **Lapisan terpisah** (`LayerStack`): base/wilayah/glyph/label/
   pasukan/efek dikomposit per shot urut itu (urutan engine lama:
   glyph di atas wash, di bawah label); di jalur render sekarang
   mengomposit base/glyph/label.
4. **Glyph sprite stamp** (`SpriteStamp`): gunung/pohon digambar
   sekali per jenis+ukuran+varian terbatas, di-stamp berulang.
   Terintegrasi opt-in `style.landscape.sprite_stamp` di
   `landscape.py`; jalur lama tetap bawaan.

Semua opt-in: visual episode 1 tidak berubah, file final ep1
tidak disentuh.

Status sambungan (tujuh perbaikan wajib atas perintah Skipper
"kerjakan" 17:07 WIB, sambungan tahap 1-3 atas perintah "Oke
lakukan" 17:12 WIB): tahap 4 opt-in
`style.landscape.sprite_stamp`, default mati. Tahap 1-3 tersambung
di titik komposit V17 `block_engine` di belakang flag opt-in
`style.perf_layers`, default mati di engine; template episode 2
1258 menyalakannya, episode 1 tidak; flag mati = jalur lama persis. Flag menyala:
BaseCache meng-cache lapisan base selesai (`RR['finish']`:
parchment+wash+border, sebelum glyph) dengan kunci sidik isi
img+land+wash+konfig+kode+`s['war']`/avoid/pin (finish war
membakar pasukan/simbol), dan `render_region/tactical/war` tetap
jalan (cache ini
tidak melewati render base/wash); LayerStack mengomposit
base/glyph/label urut engine lama; VectorMask menggantikan
`poly_mask` untuk cakupan darat gate dan EDGE_AA, terklip daratan. Wash tetap
dibakar `render_base` (edge pooling + shade sesudah wash tidak
bisa dipisah tanpa mengubah piksel); VectorMask tidak menggambar
ulang wash. Bukti render tes shot asli lintas blok/level 2026-12-21
(`tools/bukti_perf_layers.py`: B1-05 hatch syria region, B1-14
zara tactical, B8-03 tactical, B8-06 war, B8-17 region,
B10-05 war, B18-07 tactical, B18-16 region; landscape menyala):
frame flag mati = flag menyala = hit kedua identik md5,
cakupan VectorMask vs poly_mask region/tactical selisih <=0,2 poin
(war B10-05 metrik gate beda, frame identik), wash terbukti
piksel di darat + tepi pantai (bukan wash laut 0).
`tools/test_gate_ep2.py` PASS tidak menguji
jalur stamp; jalur stamp diuji `tools/test_perf.py` (clipping
`range_` 200 seed + kesetaraan piksel peak/range/forest vs gambar
langsung). Perbaikan wajib yang sudah masuk: kanvas sprite
diperbesar + stamp menimpa seperti ImageDraw lama; kunci
BaseCache memuat level/pin/avoid/DEM/land/kode + tulis atomik +
LRU/batas disk + PNG rusak render ulang; `perf.py` masuk hash
`_cache_extra` saat `sprite_stamp` aktif; VectorMask klip
daratan + antialias + MultiPolygon + dens 0..1 (partisi/vasal/
dens tetap milik `build_washes`, dijembatani `from_washes`);
urutan LayerStack disamakan engine lama
base/wilayah/glyph/label/pasukan/efek.

## Aset ship war/micro v4 — TERKUNCI (Skipper 2026-12-22 07:57 WIB)

Vonis Skipper atas sheet ship Sonnet v4: **"Kunci"**. Aset terkunci di
`engines/ship-v4-terkunci/` di repo ini (sheet + kode
`ship_v4_terkunci.py` + 18 PNG transparan per faksi
war48/micro86/besar300 + README aturan; disalin dari
`~/workspace/produksi-1258/loop-micro-war/aset-terkunci/ship-v4/`
atas perintah Skipper 2026-12-22 update skill/engine repo).

Aturan terkunci: basis geometri kapal Venesia existing
`venice_symbol`, bukan gambar ulang; **bodi cokelat kayu `#7A4F2B`,
bukan hitam** (garis papan `#4E311B`, tiang `#5D3D22`); **layar
ditinggikan +35%** dari pangkal (`SAIL_TALL = 1.35`), layar krem;
**dayung emas** inti `#CE9E3A` tepi cokelat tua `#603E1A`, 8 dayung,
sama semua faksi, warna berbeda dari bodi/layar; **ujung dayung
lonjong/oval** searah gagang; **dayung layer di atas bodi perahu**
(bodi + pita lambung dulu, dayung sesudahnya menimpa bodi).
**Variasi warna faksi** di garis layar + panji + pita lambung (kode
warna produksi, bukan bendera asli): Venesia `#285496`, Bizantium
`#693A8C`, Latin/Crusader `#BE5228`, Mongol `#B63224` (anakronis
kapal laut 1258, hanya bila cerita butuh), Mamluk `#186860`, Genoa
`#961E46`. Ukuran acuan war 48px, micro 86px.

Batasan: **benteng/castle war/micro tetap salah kata Skipper, tidak
disentuh** dalam penguncian ini dan jangan diregenerate tanpa
perintah baru; logo lingkaran merah castle region/tactical tidak
berubah.

## War/micro, editing taste, Three.js — status 2026-12-22

Sumber keputusan: loop war/micro malam 2026-12-21, review beda
referensi Cannae + Sonnet, regenerasi Opus v3, vonis Skipper
2026-12-22. **War map belum terkunci. Transisi region→tactical
TERKUNCI 2026-12-22 13:07 WIB** — Skipper memilih varian C
klip uji 1 transisi Blok 4 ("Paling terakhir"): perpindahan
region 2000 → tactical 1000 **dalam arc yang sama** memakai
**satu gerak kamera zoom saja** (tanpa blend/crossfade, tanpa
pan), 0,8 dtk sebagaimana klip yang divonis, kota jangkar tetap
di titik layar yang sama. Bukan cut bersih, bukan fade 0,15 dtk
untuk sambungan itu. Scope kunci hanya sambungan
region→tactical dalam arc; tidak diperluas diam-diam ke
perpindahan family/blok (L18 tetap: kamera pan/zoom transisi
family), war→micro tetap cut bersih terkunci Case 5, dan
sambungan lain (tactical→war, war→tactical, peta→still) belum
divonis dari uji ini. Konfigurasi
`style.region_tactical_terkunci.transisi_region_tactical =
"zoom-saja"` + `transisi_region_tactical_dtk = 0.8` template +
24 config blok; gate preflight `transisi_region_tactical`
ERROR ep2+ bila shot tactical sesudah region tidak
mendeklarasikan `transisi_dari_sebelumnya: "zoom-saja"` di
data-shot/shot plan. Keterbatasan klip uji dicatat jujur:
zoom pada frame terkunci membuat label membesar lalu pop di
akhir zoom; render engine final menggambar ulang label pada
skala tactical — vonis Skipper atas geraknya, pop itu
keterbatasan bahan uji, bukan bagian kunci.
**Micro war map: formasi + transisi TERKUNCI 2026-12-22 12:41 WIB**
(Skipper setuju rekomendasi A Case 5): **formasi grid → titik
organik hanya saat kontak**, **transisi war→micro cut bersih**.
**Zoom micro TERKUNCI ulang Skipper 2026-12-23 10:33 WIB "Micro ganti 20 km" + 10:34 "ukuran blok pasukannya kecilkan 30%"** — **micro 20 km + blok titik pasukan micro skala 0,70** (54x132 -> 37,8x92,4 px/1920, grid 5x13/kerapatan sama, logo unit+leader shield skala 0,85 agar terbaca; war tidak berubah), menggantikan micro 10 km 2026-12-22 20:32 (riwayat: 30 km B 16:05, 60 km sebelumnya), dan **sungai gaya Cannae khusus micro
map saja**: lebar berlapis pale blue-grey + arsir tepi cokelat,
jalur dari data geojson engine; **region/tactical/war/world
sungai dan zoom tidak berubah**. Konfigurasi
`style.war_micro_terkunci` (`zoom_micro_km: 20`, `blok_pasukan_micro_skala: 0.7`,
`sungai_micro_terkunci: cannae-*`) + `landscape.sungai_micro`
template + 24 config blok; gate preflight `zoom_micro` ERROR
ep2+ di luar toleransi 5% tanpa `alasan_zoom` tertulis, gate
`sungai_micro` ERROR bila config/deklarasi sungai micro bukan
Cannae, inset micro = war wajib. Engine: `landscape.py`
`_sungai_cannae_micro` (micro tanpa spec war) + `war_v18.py`
ribbon lebar khusus `level == 'micro'` (micro ber-spec war).
- **Base micro TERKUNCI map generatif 2026-12-22 20:25 WIB** —
  Skipper: "Oke kunci. Sekarang aturan untuk micro map adalah
  map generatif dengan style begitu" atas frame Baghdad bulat
  kecil warna wash
  (`~/workspace/your_files/micro-baghdad-bulat-kecil-warna-wash-20261222.png`).
  **Aturan micro map = map generatif dengan style itu, khusus
  micro** (region/tactical/war/world tidak berubah).
  Generatif hanya **terrain/landscape base kosong** gaya
  Cannae sepia: parchment, gunung/kontur, sungai Cannae lebar,
  rumput, pohon/hutan, marsh, ladang, jalan/jembatan, jejak
  kota/bangunan sebagai landscape. Flow wajib (Skipper
  16:36–16:39): cek **base map kita, map lain, atau source
  lain di titik kejadian pada saat kejadian** sebagai acuan
  generatif; referensi Cannae hanya acuan gaya. **Representatif,
  tidak harus presisi**: gunung/kontur umumnya sama,
  hutan/sungai bisa bergeser; **terrain yang mempengaruhi
  event wajib dijaga terbaca** (jalur/tikungan sungai
  penghalang, sisi kota, penyeberangan/jembatan, marsh/kurma
  penentu manuver). Skala vegetasi dijaga (16:42–16:44):
  **rumput = hatch** halus jarang berkelompok di dataran
  terbuka, tanpa tuft satuan; **pohon = massa seperti
  referensi**, wash tan-olive lembut interior hampir kosong
  variasi nada cat air + outline scalloped tipis, **bukan
  arsir/stipple padat** (ditolak Skipper 20:11 "terlalu
  arsir") dan bukan pohon satuan pengabur skala. Komposisi:
  massa terrain di tepi/sudut + sepanjang sungai, arena
  tengah bersih, satu tinta sepia, pasukan satu-satunya yang
  jenuh. **Moving object semua code** di atas base generatif:
  blok **bulat-bulat kecil warna wash** (20:22 "Bukan. Bulat
  bulat kecil. Tapi warnanya wash" — tiap bulat cat air
  tembus, nada bervariasi, tepi lembut pooling; bukan massa
  wash, bukan solid digital), logo unit outline, leader
  shield solid, panah gradasi A, label/inset/kompas.
  **Warna titik pasukan tidak hitam (Skipper 2026-12-24 07:07
  "Di map war. Kok masih ada titik titik pasukan berwarna
  hitam?"):** titik war/micro wajib terbaca warna pihaknya di
  ukuran war maupun downscale layar — Mongol merah
  (168,52,42), Abbasid biru **(45,105,185)** kanonik
  `micro_dot.MERAH_MONGOL/BIRU_ABBASID` (biru lama
  (72,102,140) [DIGANTIKAN]: saturasi inti sesudah wash hanya
  ~28 sehingga terbaca hitam/abu). Warna data hanya untuk
  pihak di luar Mongol/Abbasid dan tetap diangkat
  `micro_dot.warna_titik_terbaca` (saturasi >=0,55, value
  >=175, hue tetap); warna akromatik gelap ditolak engine +
  gate preflight `warna_titik_pasukan`. Pooling tepi titik
  0,88/alpha55, bukan cincin gelap 0,72/75.
  **ATURAN TERKUNCI pasukan beraksi (Skipper 2026-12-24 07:39 "Jadikan ini aturan"):** 1) blok pasukan war/micro hanya tampil bila pasukan itu beraksi/bergerak di shot tersebut; garnisun diam dan tidak melakukan kontak tidak digambar sebagai blok titik di war map ("Garnisun diam dan tidak melakukan kontak"; "Kalau pasukan abbasid tidak keluar. Maka ya tidak perlu ada pasukan disitu") — syarat gabungan: kalau garnisun melakukan kontak (sortie, bertahan di tembok saat kontak, keluar menyerah), barulah tampil. 2) Kontingen vassal yang disebut VO wajib blok sendiri berlabel asal, beda warna dari pasukan utama. 3) Shot kontak naskah wajib menampilkan kontaknya; frame pengepungan sebelum kontak tidak menampilkan pasukan bertahan diam seolah pertempuran. 4) Keluar castle hanya bila naskah menyebut keluar/menyerah/sortie; tidak dikarang. 5) Legend hanya memuat pihak yang bloknya benar-benar tampil di frame itu. Kontingen masuk bergerak bersama pengepung (rute schematic ditandai; shield token polos bila registry shield tidak ada, emblem tidak dikarang). Contoh kontak: banjir tanggul jebol = air `gerak.banjir` + kontak morph + rout pasukan lapangan. Gate preflight `pasukan_beraksi`; data contoh Blok 4 B4-05 (tanpa Abbasid), B4-06 (Georgian magenta 190,45,85 + Armenian amber 214,138,28 berlabel), B4-09 (kontak banjir+rout, biru Abbasid 45,105,185), B4-10 (khalifah keluar gerbang). Asal Armenia + titik kamp/tanggul/gerbang tetap [BELUM VERIFIED] schematic. Banjir/air war/micro wajib wash kebiruan tak beraturan mengikuti terrain/kanal, mengalir dari sumber tanggul/kanal jebol menutupi kamp, tepi gradasi seperti sea wash; lingkaran/oval geometris DILARANG (Skipper 2026-12-24 08:02 lingkaran biru B4-09 terbaca geometri, bukan air membanjiri kamp). Data `gerak.banjir`: bentuk wash-tak-beraturan + sumber_frac + kamp_frac + poligon_frac >=8 titik simpangan radius >=0,12; pusat_frac/radius_frac ditolak gate preflight `banjir_bentuk` + movement.periksa. Kamp yang dibanjiri berada di dalam area air, label kanal/tanggul + kamp terbaca tidak menutupi subjek, legend Flood; titik kamp/tanggul schematic [BELUM VERIFIED].
  Pasukan/panah/teks/inset/kompas tidak ikut digeneratif.
  Config `war_micro_terkunci.base_micro_terkunci` +
  `landscape.base_micro: generatif-*` template + 24 blok;
  deklarasi data-shot `base_micro_style: generatif-*` +
  `moving_objects: code-bulat-kecil-warna-wash`; gate
  preflight `base_micro` ERROR ep2+. Pohon/gunung/kontur
  micro kini tampil sebagai bagian base generatif ini
  (status terbuka lama digantikan); renderer blok titik
  micro + integrasi base generatif ke render produksi belum
  selesai — jangan klaim render produksi sudah memakainya.
- **Base war TERKUNCI map generatif gaya micro 2026-12-22
  20:32 WIB** — Skipper 20:28 "Coba deh" (war generatif juga),
  20:30 "Aku suka untuk war map ini. Cuma warna kompasnya
  jangan putih base colournya. Begitupun inset mapnya", 20:32
  inset pakai yang benar = tactical map di situ, lalu "Oke
  kunci untuk war map ini" atas frame war Baghdad 350 km.
  **War 350 km terkunci** (bukan kandidat lagi; skala laut
  war/Petrion tetap belum divonis). Aturan sama dengan micro
  terkunci 20:25: generatif hanya terrain/landscape base
  kosong gaya Cannae sepia (parchment, sungai pale blue-grey
  berlapis, rumput hatch halus, pohon massa wash tan-olive
  lembut bukan arsir, gunung/kontur tepi) beracuan base map
  kita/map lain/source lain di titik+saat kejadian,
  representatif tidak presisi, terrain penentu event dijaga;
  teater + sumbu pendekatan terbaca, arena tengah bersih.
  Moving object semua code: blok bulat-bulat kecil warna wash
  beberapa kelompok per sumbu (bukan single blok/massa
  wash/solid), logo unit outline, leader shield solid, panah
  gradasi A, label. **Kompas + inset base colour parchment
  sepia bertekstur, bukan putih/cream polos; inset war =
  tactical map asli** (bukan kotak zoom skematik). Config
  `war_micro_terkunci.base_war_terkunci` + `landscape.base_war:
  generatif-*` 24 blok; deklarasi data-shot `base_war_style:
  generatif-*` + `moving_objects: code-bulat-kecil-warna-wash`
  + `furniture_war` parchment/tactical-asli; gate preflight
  `base_war` ERROR ep2+. Banner war kemudian diputuskan Skipper 2026-12-23
  09:26-09:28: banner hanya region/tactical, war tanpa banner.
  Integrasi base generatif war ke render produksi belum
  selesai — jangan klaim render produksi sudah memakainya.
**Micro = level peta resmi kelima ep2+** (world, region 2000,
tactical 1000, war 350 TERKUNCI generatif 20:32, micro 20 terkunci 2026-12-23 10:33, blok pasukan micro skala 0,70);
level `micro` dikenal engine
(sungai ambang 8 km, landscape/terrarium micro, dispatch
renderer war bila spec `war` ada, tanpa spec war label maks 1
+ sungai micro; level dinyatakan eksplisit `level: micro` di
data-shot, tidak ditebak dari lebar kamera). Micro hanya bila
detail perang ada dan menentukan hasil. Yang tetap belum
terkunci: skala laut war/Petrion ±8 km (pengecualian
beralasan_zoom); **pohon/gunung/kontur micro terkunci
sebagai base generatif 20:25** (bullet di atas). Banner di micro
DIPUTUSKAN: tidak ada (unit terkunci di bawah); vonis 2026-12-23: banner hanya region/tactical,
micro/war/world tanpa banner.

- **Motion v3 Ain Jalut = acuan emas arah gerak.** Skipper
  2026-12-22: "Kalau motionnya udah bagus." Arc-length path, pose
  murni `seek(t)`, blok grid kecil formasi (bukan slab raksasa),
  morph grid→titik organik hanya saat kontak, panah digambar dulu
  baru blok bergerak kaku sepanjang panah, rout panah **hollow**
  (bukan putus-putus), hold hasil akhir. Mengubah motion v3 =
  eskalasi ke Skipper, bukan perbaikan diam-diam.
- **Bahasa blok war/micro:** banyak blok kecil formasi
  sayap–tengah–cadangan / cincin sektor kepung / bulan sabit,
  bukan satu blok tunggal (Skipper: "Aku ingin ini tidak single
  blok gini", acuan Cannae). War 350 km TERKUNCI generatif gaya micro
  Skipper 2026-12-22 20:32 (bullet base war di bawah). Micro hanya bila detail perang
  ada dan menentukan hasil; skala micro **20 km TERKUNCI** (Skipper 2026-12-23 10:33 "Micro ganti 20 km" + blok pasukan skala 0,70 10:34; menggantikan 10 km 2026-12-22 20:32, 30 km B 16:05, dan 60 km;
  sungai Cannae lebar pale blue-grey tepi arsir khusus micro;
  laut Petrion ±8 km
  pengecualian mekanisme beralasan_zoom, belum vonis). Detail fase belum verified wajib
  schematic/[BELUM VERIFIED], tidak jadi fakta persis VO/label.
- **Unit micro TERKUNCI 2026-12-22 13:45 WIB** — Skipper:
  "Oke nice. Lock unit" atas sheet leader shield posisi logo
  unit. Blok pasukan = **bulat/titik kecil tertata kotak
  memanjang atas-bawah** (acuan Cannae), **tegak lurus kamera
  0°** tidak miring mengikuti formasi/arah gerak (posisi
  formasi boleh melengkung, arah ditunjukkan panah),
  **kerapatan titik sama** semua jenis unit. **Satu blok =
  maksimal satu logo di pojok kanan atas**: logo jenis unit
  **OUTLINE** garis saja tanpa isi solid (revisi Skipper
  13:47; kavaleri kepala kuda, pemanah busur, dst),
  **infanteri tanpa logo**. **Leader block tanpa banner**:
  shield emblem power/negara **SOLID bukan outline** di
  posisi yang sama dengan logo unit,
  **menggantikan** logo unit di blok leader itu; satu leader
  per pihak/komandan bernama; emblem agama mengikuti emblem
  power, bukan logo Islam/Kristen terpisah di tiap blok.
  **View selalu kiri vs kanan**: map yang dirotasi sampai
  sumbu hadap horizontal, **utara/kompas menyesuaikan**
  rotasi (tidak dipaksa ke atas); blok, logo, shield, label
  tetap tegak 0°. Grid rapi sebelum kontak → titik organik
  saat kontak, badge hilang saat kontak (kunci Case 5).
  Config `war_micro_terkunci.unit_micro_terkunci` template +
  24 blok; gate preflight `unit_micro` ERROR ep2+ (blok
  micro ber-banner, leader >1 per pihak, leader+logo_unit
  bersamaan). Renderer blok titik micro di engine belum
  selesai — kunci ini bahasa visual + config/gate, jangan
  klaim render micro produksi sudah memakai unit ini sebelum
  renderer-nya dibuat dan divonis mata. Vonis final logo
  outline Skipper 2026-12-22 13:49 "Oke kunci" atas sheet
  logo unit outline + shield leader solid.
- **Panah micro TERKUNCI gradasi A alpha 2026-12-22 13:50
  WIB** — Skipper: "Kunci" atas sheet panah gradasi
  (rekomendasi A; B warna dan C taper+alpha tidak dipilih).
  **Ekor transparan → kepala pekat**, arah terbaca dari
  ujung paling pekat. Lima tipe memakai gradasi A: **serang**
  gradasi padat; **flank** gradasi melengkung lebih tipis;
  **mundur teratur** putus-putus + gradasi, blok utuh;
  **rout** berongga + **gradasi terbalik makin hilang**
  (satu-satunya yang terbalik), blok pecah organik;
  **tembakan** lengkung titik makin besar+pekat ke sasaran.
  Serangan balik/kepung/mundur palsu/pengejaran = komposisi
  lima tipe itu, bukan tipe baru. Animasi: gradasi ikut
  tumbuh (ekor muncul dulu, kepala pekat terakhir), blok
  bergerak sepanjang panah, panah memudar saat kontak.
  Deklarasi data-shot `war.blocks[]`: `arrow_tipe`
  (serang|flank|mundur|rout|tembakan) +
  `arrow_style: "gradasi-alpha-A"`; gate preflight
  `panah_micro` ERROR ep2+ bila panah micro tanpa deklarasi,
  tipe di luar lima, atau gaya bukan gradasi-alpha-A.
  Config `war_micro_terkunci.panah_micro_terkunci` template
  + 24 blok. Renderer `war_anim` menggambar gradasi alpha
  per segmen bila gaya dideklarasikan; tanpa deklarasi jalur
  lama war/ep1 tidak berubah. Renderer blok titik micro
  tetap belum selesai — kunci panah ini tidak berarti render
  micro produksi utuh sudah terbukti.
- **Banner hanya region dan tactical** (vonis Skipper 2026-12-23 09:26, menggantikan tactical/war 2026-12-21 21:55);
  war/micro/world tanpa banner (unit terkunci 13:45 di atas);
  pohon/gunung/kontur micro = base generatif terkunci 20:25.
  Pohon/gunung code tidak ditampilkan region/tactical, muncul di war.
  Inset keymap region pojok kanan atas wajib war/tactical/micro; inset
  micro = war. Furniture legenda pola dua kolom + scale bar dari
  crop nyata; kompas dekorasi P2 kata Sonnet, bukan gerbang.
- **Benteng/castle war/micro DILARANG regenerate** — percobaan
  bangunan/benteng dinyatakan salah Skipper 2026-12-22
  ("Benteng salah. Gausah di regenerate dulu"), 2D maupun 3D,
  sampai perintah baru. Logo lingkaran merah castle
  region/tactical tidak berubah. Aset existing dipakai apa adanya
  (banner varian 3, castle lingkaran merah, shield, pohon model 4,
  gunung tunggal, ship v4); aset gambar-ulang Opus mentah ditolak
  Skipper, bukan acuan produksi.
- **Editing taste [usulan uji, BUKAN aturan] (repo lama
  `beegnyc-editing-taste` — tidak berlaku ep2 bila bertentangan;
  acuan ep2 = `beegnyc-editing-taste-baru`, lihat ATURAN-AKTIF
  baris Editing taste; angka beat 2–3 dtk dan fade ≤0,15 dtk di
  bawah gugur untuk ep2):** metode postingan beegnyc bukan
  tutorial Three.js — 22 tutorial editing ditengok, tiap cut
  dijawab "what breaks if removed" + dua sisi cut, disimpan
  sebagai skill + tahapan uji draft→assembly→render→signoff [usulan uji, bukan gate].
  **Vonis Skipper 2026-12-22: "Jangan jadi aturan dulu"** —
  butir taste berikut [usulan uji] untuk war map, bukan gerbang:
  beat bukan cut tiap 2–3 dtk (angka usulan agent), jangkar bentuk
  utama tetap di titik layar sama antar-skala (extent box), arah
  flank/jangkar menyambung, kecepatan blok sama antar-cut lalu
  melambat untuk reveal, transisi bertujuan atau cut bersih/fade
  ≤0,15 dtk (kecuali sambungan yang sudah divonis Skipper:
  war→micro cut bersih dan region→tactical zoom saja terkunci
  di atas — keduanya bukan lagi [usulan uji]), warna muted pop satu-dua (merah event + pasukan
  aktif), hold hasil ≥1 dtk, QC bisu/hanya-SFX/VO+BGM/320px.
  Contoh Ain Jalut/Baghdad/laut baru terbukti setara tahap **draft** [usulan uji, bukan gate];
  assembly/render/signoff belum terbukti sampai benar-benar
  dirakit — jangan dilaporkan sebagai sudah dirakit.
  Sumber tutorial 08/17–22 belum terverifikasi live, tidak boleh
  jadi dasar aturan. Aturan terkunci terpisah (peta kosong
  >3/>6 dtk, banner hanya region/tactical (2026-12-23), region 2000/tactical
  1000) tetap berlaku penuh, tidak dilonggarkan status ini.
- **Three.js (repo terpisah `threejs-skill-lab`):** kategori
  case-by-case — kuat untuk instancing pasukan, terrain war/micro
  selektif, kamera, shader air/api/debu; sebagian untuk war map
  (base parchment + label tetap Pillow terkunci, Three.js layer
  aksi saja), kapal (ship v4 glyph terkunci, versi 3D wajib vonis
  mata), panah (semantik terkunci lebih presisi overlay 2D),
  postprocessing selektif; **jangan pakai** untuk label utama,
  region/tactical/world terkunci, thumbnail, benteng. Render
  final wajib deterministik `seek(t)` + seed, satu lane 1080p;
  verifikasi 2026-12-22: 13 contoh ter-render, seek hash identik,
  tapi VM tanpa GPU fisik (SwiftShader software) — kecepatan GPU
  PC Skipper belum terverifikasi, ukur sebelum produksi.
  Migrasi per shot/layer dengan vonis mata Skipper, bukan migrasi
  engine karena terlihat modern.

## Movement pasukan war/micro — episode 2+ (Skipper 2026-12-23 21:35)

Perintah Skipper 2026-12-23 21:35-21:36: integrasikan movement dan
animasi saja dari loop Ain Jalut acuan Cannae ke engine produksi.
**Aset terkunci tidak berubah** (blok titik wash, logo, shield, panah
gradasi A, peta, furniture). Model gerak = Motion v3 (seksi di atas).

- Mesin: `mapstyle/movement.py`, dipanggil `block_engine.map_crop`.
  Shot tanpa `war.gerak` tetap statis seperti sebelumnya.
- Data `war.gerak` di data-shot: `grup[]` (`pihak` = nama di
  `encirclement.sektor`, `rute_frac`, `mulai`, `tiba`, `panah_tipe`,
  `sumber` atau `catatan` "[BELUM VERIFIED] schematic"), opsional
  `panah_sektor`, `kontak` (`titik_frac`, `mulai`, `selesai`, `pihak`),
  `pecah[]` (`pihak`, `rute_frac`, `mulai`, `selesai`).
- Waktu = detik sejak awal shot atau `{"kata": "surrounded",
  "geser": 0.5}`. Kata memakai `kata_ts` VO; tanpa itu PERKIRAAN
  proporsi huruf dan wajib disebut perkiraan.
- Titik akhir tidak ditulis di rute: blok berhenti di `pos_frac`.
- Rute jangan lewat di bawah inset/legend; blok yang masuk dari tepi
  muncul bertahap, tidak berdiri di atas ornamen border.
- Kontak/pecah hanya bila titik dan pihaknya ada di data; jangan
  mengarang blok atau lokasi demi animasi.
- Gate preflight `gerak` menolak rute tanpa sumber/tanda schematic,
  arah masuk terbalik, waktu tidak sah, dan pecah tanpa kontak.

### Rig anti-kaku — [UJI, BELUM KUNCI] (perintah Skipper 2026-12-23 21:38)

Terpasang di `mapstyle/movement.py`, **default mati**: tanpa `rig`
gerak lama persis sama. Jangan isi di data produksi sebelum Skipper
memvonis klip `klip-bukti-rigging-movement-20261223.mp4`; motion v3
tetap acuan emas.

- `war.gerak.rig` (bisa ditimpa `grup[].rig`): `easing`
  (`halus|barisan|kavaleri|berat`), `ancang_px`+`ancang` (mundur
  sedikit sebelum jalan), `lepas_px`+`lepas` (lewat slot lalu mapan),
  `tunda` (blok berangkat bergiliran), `rentang` (kolom meregang saat
  laju), `busur` (lengkung menuju slot). px pada lebar 1920.
- `grup[].pisah {mulai, gabung, lebar_frac}`: kolom pecah dua lajur
  lalu regroup. `kontak.desak_px/desak_pihak`: ancang, dorong, pantul.
  `kontak.gelombang`: blok terdekat titik kontak morph dulu.
  `kontak.regroup {pihak, mulai, selesai}`: titik kembali ke grid.
  `pecah[].tunda/gentar`: blok pecah bergiliran, goyah lebih dulu.
- Nilai uji klip: barisan, ancang 9 px/0,40 dtk, lepas 8 px/0,55 dtk,
  tunda 0,12, rentang 0,25, busur 0,14.
- Blok tetap kaku dan tegak sebelum kontak: squash hanya pada jarak
  antar blok, tidak pernah pada bentuk unit. Kepala grup tetap mulai
  dan blok terakhir tetap tiba pada kata VO; posisi akhir = `pos_frac`.
- Desak, gelombang, regroup, pisah = klaim cerita: hanya bila VO/sumber
  menyebutnya. Gate `gerak` menolak kunci tak dikenal dan nilai di luar
  batas.

## Rigging per model perang — UJI, BELUM KUNCI (Skipper 2026-12-23 21:38-21:42)

Satu skill per model perang, bukan satu generik. Pilih dulu modelnya,
baru tulis datanya:

| `model_perang` | Skill | Level |
|---|---|---|
| `open_plain` | `rigging-open-plain` (acuan klip Ain Jalut Skipper) | war |
| `open_plain_terrain` + `terrain` A-D | `rigging-open-plain-terrain` | war |
| `naval` | `rigging-naval` (ship v4 terkunci) | war, micro |
| `castle` | `rigging-castle-war` | war, micro |
| `micro` | `rigging-micro` | micro |

- Mesin `mapstyle/rigging.py` di atas `movement.py`. Aktif hanya bila
  `war.gerak.model_perang` diisi; tanpa itu seksi Movement di atas
  berlaku apa adanya (`grup`/`pecah`). Keduanya tidak dicampur.
- Data: `regu[]` (`id`, `pihak`, `blok` = indeks `pos_frac`,
  `asal_frac`, `muncul`), `fase[]` (`regu`, `aksi`, `rute_frac`,
  `mulai`, `selesai`, opsional `formasi`, `panah`, `hadap`, `target`,
  `sasaran_frac`), `kontak[]` (`titik_frac`, `regu`, `mulai`,
  `selesai`, `terdesak`), `medan[]` (`jenis`, `frac` kotak), `angin`,
  `panah_sektor`. Wajib `sumber` atau `catatan` "[BELUM VERIFIED]
  schematic". Waktu = detik atau `{"kata", "geser"}`.
- `rute_frac` = titik antara + tujuan, disambung dari akhir fase
  sebelumnya. Fase gerak terakhir selalu pulang ke `pos_frac`, kecuali
  `rout` dan `boarding`.
- Tambahan `encirclement.sektor[]` (opsional): `warna`, `grup` (satu
  leader per grup), `panah: false`, `kapal`, `hadap`.
- Gate preflight `gerak` menolak model/aksi/level salah, naval tanpa
  ship v4, dinding ditembus, rute terlalu cepat, fase tumpang tindih,
  rout tanpa kontak, dan lebih dari 2 panah per pihak.
- Contoh sah tiap model: `skills/rigging-*/contoh-data-shot.json`.

## Subtitle A plakat perkamen font 24 — TERKUNCI episode 2+ (vonis Skipper 2026-12-22 21:17 + 21:35 WIB)

Skipper atas contact sheet subtitle A/B/C: **"a ini bagus"** (21:17).
21:34 "font subtitle dan ukuran box subtitlenya kecilkan sekitar
30%", 21:35 "Font buat 24", lalu "24 px" — **font 24 px + box
proporsional terkunci menggantikan 40 px** semua level map + still.

- **Bentuk A:** plakat parchment semi-opaque gradasi krem
  `(250,242,222) -> (232,214,178)` alpha 238, garis ganda sepia
  `(116,84,50)`, radius 8 px, garis dalam inset 4 px alpha 140
  radius 6 px, padding 26×9 px, line gap 5 px, bayangan lembut;
  box acuan cue 2 baris **515×71 px/1080p** (A total lebar +30% dari 396 px, vonis 21:43; B tiap sisi +30%/634 px tidak dipilih). Teks tinta sepia gelap
  `(58,40,24)`, **Alegreya 24 px pada 1920×1080**, rata tengah,
  maks **2 baris × 42 karakter**. Lebar dasar mengikuti cue
  terpanjang + padding, lalu total lebar box ×1,30 simetris
  kanan-kiri; bukan lebar tetap 515 px untuk semua cue.
- **Posisi:** bawah-tengah; semula 14 px di atas timeline scroll
  (`y_bawah=934`), **digantikan 21:19/21:26**: timeline bar
  dihapus, dasar plakat **y=1029/1080p** (seksi Frame furniture).
- **Tidak dipilih:** B klasik krem Alegreya Sans Bold outline cokelat
  tanpa plakat dan C tinta Alegreya halo perkamen tanpa plakat.
  Band cokelat-hitam ep1 tetap hanya episode 1 apa adanya, tidak
  dirender ulang.
- **Scope:** episode 2+ semua level map dan still. Pengecualian
  kartu kutipan L27 tetap: subtitle disembunyikan selama kartu
  kutipan tampil, maks 2 kali; SRT/VTT pendamping tetap dihasilkan.
- **Engine/gate:** config `style.subtitle_terkunci` 24 blok ep2 +
  episode yaml; renderer `mapstyle/subtitle_plakat.py`
  `draw_subtitle_plakat()`; gate preflight `subtitle_plakat` ERROR
  ep2+ bila config hilang/menyimpang atau deklarasi
  `subtitle_style` bukan `A-plakat-perkamen-bawah-tengah`.
  Integrasi plakat + border ke frame final belum selesai; jangan
  klaim frame final sudah memakainya sebelum dirender dan dicek mata.
- **Acuan visual:** `~/workspace/your_files/world-b-subtitle-box-lebar-a-total30-20261222.png`
  dan contact sheet `contact-sheet-subtitle-box-lebar-20261222.png`.

## Frame furniture — TERKUNCI episode 2+ (vonis Skipper 2026-12-22 21:26 WIB "Oke lock")

Rangkaian vonis malam 2026-12-22: border sobekan plat buku A →
timeline dihapus (21:19 "Pertama. Timeline bar hapus dulu") → inset
dijauhkan dari tepi border (21:20) → legend di bawah inset (21:21) →
lebar/border/parchment legend disamakan inset (21:22) → inset
diperkecil satu faktor skala, legend mengikuti (21:25) → **"Oke
lock" atas inset 272** (21:26, rekomendasi Kowalski dari dosis
300/272/240).

- **Border semua level map ep2+:** A plat buku **ikut tersobek** —
  garis ganda ramping + motif simpul satu baris + ornamen sudut
  kecil dicetak di tepi frame di atas map fullscreen, lalu seluruh
  lembar dipotong siluet sobekan (border termakan sobekan di
  sudut/tepi). Fill luar sobekan **putih murni** (YouTube tidak
  support alpha/transparan). Outline edge sobekan **gradasi lembut
  8 px ke dalam + 5 px ke luar, peak alpha 0.52, tinta
  (116,84,50)**; tanpa line sepia dalam terpisah, tanpa wash/noda
  band tepi. B plat utuh di dalam sobekan tidak dipilih.
- **Inset:** pojok kanan atas, **272×154 px/1080p** (80% dari
  340×192; lebar+tinggi satu faktor skala, rasio tetap), jarak
  **32 px dari tepi dalam border** kanan dan atas — tidak
  menempel/menimpa border. Isi parent map asli (war = tactical
  asli, micro = war), parchment sepia bukan putih.
- **Legend:** B ringkas kontekstual — hanya simbol yang
  benar-benar dipakai di shot itu (A penuh permanen dan C tag
  tanpa kotak tidak dipilih). **Pengecualian world: TANPA legend**
  (21:33 "B. Tapi tanpa legend"); legend level lain tetap. Posisi tepat **di bawah inset,
  jarak 20 px** dari dasar inset. **Lebar persis inset** (272 px,
  kedua tepi sejajar), **border persis inset** (persegi sudut
  tajam, tinta (62,44,28), 3 px), **parchment base persis inset**
  solid (237,208,159).
- **Timeline bar: tidak ada.** Scroll paper tidak dipakai;
  jangan gambar timeline bar di frame ep2+. Subtitle A plakat
  perkamen tetap, dasar plakat **y=1029/1080p** bawah-tengah
  tanpa timeline di bawahnya (menggantikan posisi 14 px di atas
  scroll pada kunci subtitle 21:17).
- **Scope:** ep2+ semua level map; ep1 apa adanya. Kunci ini
  **tidak** mengubah zoom micro (kini 20 km terkunci Skipper 2026-12-23 10:33 WIB "Micro ganti 20 km" + 10:34 "ukuran blok pasukannya kecilkan 30%") dan tidak
  mengunci building denah.
- **Engine/gate:** config `style.frame_furniture_terkunci` 24 blok
  ep2 + episode yaml; renderer `mapstyle/frame_furniture.py`
  (geometri inset/legend + konstanta border); gate preflight
  `frame_furniture` ERROR ep2+ bila config hilang/menyimpang,
  deklarasi `frame_style` menyimpang, atau `timeline_bar`
  dideklarasikan. Integrasi border sobekan ke render produksi
  final belum selesai — jangan klaim frame final sudah memakainya
  sebelum dirender dan dicek mata.
- **Acuan visual:** `~/workspace/your_files/inset272-legend-sama-micro20-20261222.png`,
  contact sheet `contact-sheet-inset-lebih-kecil-legend-sama-20261222.png`,
  border `contact-sheet-border-sobekan-plat-buku-semua-map-20261222.png`.

## World B parchment olive tanpa legend — TERKUNCI episode 2+ (vonis Skipper 2026-12-22 21:33/21:34 WIB)

Skipper 21:30 tanya world parchment; A parchment penuh tan/sepia
vs B parchment olive ditampilkan, 21:33 **"B. Tapi tanpa legend"**,
21:34 **"Oke"**.

- **Coloring B:** daratan **olive-sage perkamen** (hue target 58,
  land_sat_keep 0,62), laut **krem hangat** (hue 42), wash politik
  **watercolor muted** hue dipertahankan (wash_sat_keep 0,60,
  campur parchment 0,18), tekstur kertas dipertahankan + grain/
  vignette sepia tipis. A parchment penuh dan hijau modern lama
  tidak dipilih untuk world. **Region/tactical coloring tidak
  diubah vonis ini.**
- **Legend world: tidak ada**, slot kanan atas kosong; legend
  region/tactical/war/micro tetap B ringkas kontekstual.
- **Engine/gate:** config `style.world_parchment_terkunci` 24 blok
  + episode yaml; renderer `mapstyle/world_parchment.py`
  `recolor_world_b()`; gate `world_parchment` ERROR ep2+ bila
  config hilang/menyimpang, `world_style` menyimpang, atau legend
  dideklarasikan di shot world. Label/wash acuan masih ep1
  1204-an — produksi ep2 digambar ulang dari data 1258, coloring
  B yang dipakai; integrasi render final belum selesai.
- **Acuan visual:** `~/workspace/your_files/world-b-subtitle-font24-20261222.png`,
  contact sheet `contact-sheet-world-parchment-20261222.png`.

## Region A parchment penuh wash dosis +1 — TERKUNCI episode 2+ (vonis Skipper 2026-12-22 21:38; koreksi wash 2026-12-23 11:09 WIB)

- Skipper 21:36 "Jika coloring dibuat parchment style juga gimana?"
  atas region 2000; A parchment penuh vs B parchment olive
  ditampilkan, 21:38 Skipper memilih **"A"**, 21:39 "Wash area
  dibuat lebih hard. Baik fill atau bordernya", dosis
  A lembut/H1/H2/H3 ditampilkan, 21:40 Skipper memilih **"H3"**
  — DIGANTIKAN koreksi 2026-12-23 11:09: wash dosis +1,
  bukan HARD H3.
- **A parchment penuh:** terrain tan/sepia perkamen (hue target 36,
  shift 0,65, terrain_sat_keep 0,82), laut krem hangat (hue 42),
  wash politik dosis +1 wash kuat terkunci 2026-12-23 20:55 gradasi tepi 16 px fill tengah 0,24 peak act 0,80/bg 0,55/vas 0,65/grey 0,44; wash jangan menyerupai parchment, wajib terbaca beda dari parchment base:
  saturasi wash dilembutkan hue dipertahankan
  (wash_sat_keep 0,45, campur parchment 0,28), kertas/desert
  netral hangat tipis, tekstur terrain dipertahankan + grain
  halus; label tinta/titik kota merah/garis sungai jenuh
  dilindungi. B olive tidak dipilih untuk region (world tetap B
  olive tanpa legend, vonis terpisah 21:33/21:34).
- **Legend region tetap** B ringkas kontekstual 272 kanan atas,
  ikon Territory tan parchment; penghapusan legend hanya world.
- Tactical menerapkan seluruh paket region (Skipper 2026-12-22 23:09).
- **Engine/gate:** config `style.region_parchment_terkunci` 24 blok
  + episode yaml; renderer `mapstyle/region_parchment.py`
  `recolor_region_a()`; gate `region_parchment` ERROR ep2+ bila
  config/deklarasi `region_style` menyimpang dari
  `A-parchment-penuh-wash-dosis1`. Acuan manifest
  `region-wash-kuat-terkunci-20261223.png` + `tactical-wash-kuat-terkunci-20261223.png`.

## Shield negara, river curve, border legend plakat subtitle, kota tanpa ring — TERKUNCI 2026-12-22 21:52 WIB, floral DIBATALKAN 22:07, legend sama box subtitle 22:08/22:10 WIB

Skipper: "Buat aturan shield negara juga. Riset dengan sungguh sungguh. Jangan sampai salah" + Abbasid shield "+" padahal Muslim + keterangan shield tidak perlu di legend + river bukan poligon tajam tapi curve + border legend dan inset floral (DIBATALKAN 22:07; legend kemudian sama seperti box subtitle 22:08/22:10, inset region=world border sama 22:24) + ring kota penting dihapus.

- Bentuk shield = token UI peta, bukan klaim coat of arms historis. Charge/emblem hanya bila terverifikasi untuk entitas+tanggal itu, sumber tercatat di registry `SHIELD_NEGARA` (label_hierarki); ragu/tidak ada bukti = shield polos warna dinasti terdokumentasi atau warna wash pihak.
- Salib bukan default (bug lama draw_shield_kecil selalu salib); salib hanya kekuasaan Kristen yang salibnya teratestasi spesifik. Bulan sabit bukan penanda Muslim generik abad 12–13. Elang Saladin/Zengid tidak terkonfirmasi sumber sejarah, jangan digambar. Teks syahadat bukan glyph shield kecil.
- Contoh terkunci: Abbasid hitam polos (warna dinasti/banner), Mongol putih polos (tamga Hulagu teratestasi koin tetapi bentuk belum diverifikasi dari gambar koin — jangan dikarang), Mosul polos warna wash (1257 di bawah Badr al-Din Lu'lu' 1234–1259 bukan Zengid; emblem tidak terverifikasi). Entitas+tanggal dicek sebelum emblem.
- Ukuran shield TIDAK berubah oleh aturan emblem ini (koreksi Skipper 2026-12-22 21:59 sesudah frame contoh sempat membesarkannya): w/h caller lama dipertahankan (frame region 2000 contoh 50×61 px/1080p), tanpa garis dalam baru; yang berubah hanya field/charge terverifikasi.
- Legend tanpa entri Shield; ikon event city cakram kastel tanpa ring; ikon river kurva mulus.
- River semua level curve mulus (Chaikin pada centerline sumber di landscape), bukan poligon/garis patah tajam; jalur tidak dipindah dari data sumber.
- Border legend: SAMA SEPERTI BOX SUBTITLE (Skipper 2026-12-22 22:08 "Buat bordernya mirip subtitle border", 22:10 "sama seperti box subtitle?") — plakat perkamen sudut membulat radius 8, garis luar sepia (116,84,50) 2px, garis dalam inset 4px radius 6 alpha 140, gradasi krem (250,242,222)->(232,214,178), bayangan lembut; bukan floral (dibatalkan 22:07), bukan polos persegi tajam. Lebar legend tetap persis inset 272 (pengecualian region 304, Skipper 22:31). Inset SAMA plakat subtitle juga (Skipper 2026-12-22 22:24 "Di map region berikan inset map world. Bordernya sama dengan border legend dan subtitle"): region inset parent=world pojok kanan atas 272x154 jarak 32px tepi dalam border, isi world B parchment olive + kotak merah wilayah region + tab WORLD, legend region tepat di bawah inset jarak 20px lebar tetap 272px persis inset kedua tepi sejajar, tinggi 100->112px ke bawah (Skipper 22:31 "lebarkan sedikit agar bagian bawah tidak terlalu nempel logo-logo", dikoreksi 22:34 "Ke bawahnya. Bukan sampingnya"; title32/baris30 padding bawah lebih lega; stack tidak menutup shield/label di bawahnya); border inset tactical/war/micro disamakan plakat subtitle (satu bahasa furniture legend/subtitle/inset), parent tactical=region, war=tactical asli, micro=war; config style.region_inset_world_terkunci + inset_border_pattern plakat-subtitle-radius8-garis-ganda-sepia, gate region_inset_world ERROR ep2+, renderer frame_furniture draw_inset_panel/INSET_PARENT; acuan region2000-inset-world-legend-tinggi112-20261222.png.
- Kota penting logo kastel cakram merah saja; ring dihapus seluruhnya.
- Gate `shield_river_floral` ERROR ep2+; config `style.shield_river_plakat_terkunci` 24 blok + episode yaml.

## Font river/sea presisi — TERKUNCI 2026-12-22 22:12 WIB

Skipper: "Sekarang letak font river dan font sea tolong dibuat lebih presisi". Ukuran font river/sea TIDAK berubah; yang dipresisikan hanya letaknya.

- Sungai: label dicari di banyak kandidat sepanjang busur centerline dan di DUA sisi garis, bukan hanya tengah busur. Sudut mengikuti rentang teks (fit lokal/PCA), segmen paling lurus dipilih, garis sungai tidak boleh memotong footprint glyph, jarak glyph ke centerline konstan (sekitar 6 px di 1080p), tabrakan dihitung pada poligon miring terhadap label kota/negara, shield, legend, inset, subtitle, dan label river/sea lain, dan seluruh label wajib di area aman di dalam border. Format "Nama R." wajib; label tanpa garis terlihat tidak ditampilkan.
- Laut: footprint teks + dua garis ombak adalah satu kesatuan. Bila mask darat tersedia, footprint wajib di air dan jarak ke pantai dimaksimalkan; anchor/sumbu dari data-shot adalah titik awal dan digeser secukupnya bila menyentuh darat. Seluruh footprint di area aman dan bebas tabrakan. Ombak digambar sejajar sumbu teks dengan offset tegak lurus yang benar pada sudut miring.
- Renderer: `mapstyle/label_hierarki.py` `tempat_label_sungai`/`tempat_label_laut` (+ konstanta `LABEL_RIVER_SEA_PRESISI`); region/tactical memasok land mask + kotak hindari + area aman, war memasok kotak hindari + area aman. Config `style.label_river_sea_presisi_terkunci` model `presisi-segmen-lurus-dua-sisi-footprint-air` di 24 blok + episode yaml; gate `label_river_sea_presisi` ERROR ep2+ menolak config/deklarasi `river_label_style`/`sea_label_style` yang menyimpang.
- Acuan visual: `~/workspace/your_files/region2000-label-river-sea-presisi-20261222.png` + contact sheet sebelum/sesudahnya. Pada acuan itu Dicle R. dipindah ke garisnya menuju Mosul, Tigris dilengkapi "R.", Gharraf Canal R. tidak lagi menabrak ABBASID, Talkeh R. tidak terpotong border, dan PERSIAN GULF pindah dari darat ke air teluk. Episode 1 apa adanya.

## Revert river, sea presisi disimpan — TERKUNCI 2026-12-22 22:24 WIB

Skipper atas acuan font river/sea presisi: "Revert untuk river. Untuk sea simpan". Bagian sungai pada seksi 22:12 di atas DIBATALKAN; bagian laut tetap berlaku penuh.

- Sungai kembali cara lama: anchor tengah panjang busur, sudut dari jendela busur ±70 px, offset tegak lurus 0,55× tinggi layer, kandidat fraksi 0,5/0,42/0,58/0,35/0,65/0,28/0,72 dipilih bebas tabrakan kota/label. Tidak ada lagi kandidat dua sisi/segmen lurus/jarak glyph konstan/poligon miring/area aman untuk label sungai. Format "Nama R." dan river curve tetap.
- Laut tetap presisi: footprint teks+ombak wajib di air bila mask ada, jarak pantai dimaksimalkan, anchor data-shot digeser secukupnya, area aman, bebas tabrakan.
- Renderer `tempat_label_sungai` dihapus, `draw_label_sungai` lama dipulihkan; `tempat_label_laut`/`LABEL_SEA_PRESISI` dipertahankan. Config `style.label_sea_presisi_terkunci` model `presisi-footprint-di-air-river-anchor-tengah-busur` 24 blok + episode yaml; gate `label_sea_presisi` ERROR ep2+ menolak deklarasi river presisi maupun sea tidak presisi.
- Acuan visual: `~/workspace/your_files/region2000-river-revert-sea-presisi-20261222.png` (label river piksel lama utuh, PERSIAN GULF di air). Episode 1 apa adanya.

## Judul atas region: babak + arc + nama blok — TERKUNCI 2026-12-22 22:41 WIB

Skipper: "di bagian atas region map ada babak, arc dan block name. Jadi misal babak 2 arc baghdad block diserang. Jadi judul atasnya Act 2. Baghdad: the fall of baghdad. Misalnya gitu. Aturan namanya di lock gitu ya".

- **Aturan nama persis: `Act {babak}. {Arc}: {Nama blok}`.** Contoh terkunci: **Act 2. Baghdad: The Fall of Baghdad**.
- Babak = nomor babak **angka Arab** (bukan Romawi naskah). Arc = benang/keluarga cerita blok itu. Nama blok = gerakan/peristiwa spesifik blok itu.
- Di judul atas **tanpa nomor blok, tanpa rentang tahun, tanpa judul babak puitis**; judul babak + quote tetap milik selingan jeda napas. Kapitalisasi nama tampil apa adanya dari data — jangan title-case otomatis (nama orang/tempat bisa rusak).
- Posisi/bentuk: plakat atas-kiri region map x88 y36 tinggi 64 px/1080p, lebar mengikuti teks + padding 32 px tiap sisi, tepi kanan maks x1528 (sebelum inset world x1560), font AlegreyaSC-Bold 34 px/1080p menyusut hanya sampai 24 px; nama lebih panjang dipendekkan di data, bukan font dikecilkan lagi. Plakat sama bahasa box subtitle/legend/inset (perkamen radius 8, garis ganda sepia, gradasi krem, bayangan lembut). Zona judul adalah keep-out label kota/negara/sungai.
- Scope vonis ini **region map ep2+ saja**; world/tactical/war/micro/still tidak diubah tanpa vonis Skipper. Episode 1 apa adanya. Ini menggantikan aturan lama "nama babak tidak tampil di frame peta biasa" khusus judul atas region.
- Renderer `mapstyle/frame_furniture.py` `judul_atas_region()`/`draw_judul_atas_region()`; config `style.judul_atas_region_terkunci` model `act-arc-blok-plakat-atas-kiri` format `Act {babak}. {arc}: {blok}` di 24 blok + episode yaml; deklarasi data-shot `judul_atas {babak, arc, blok, teks}` dengan teks persis format; gate `judul_atas_region` ERROR ep2+.
- Acuan visual: `~/workspace/your_files/region2000-judul-atas-act2-baghdad-20261222.png` (inset world + legend 272×112 utuh, Edessa tidak tertutup).

## Tiga perubahan judul atas + font legend/inset — TERKUNCI 2026-12-22 22:49–22:53 WIB

Skipper: "Tambahkan tahun fall of baghdad (1293)" (22:49) + border judul style referensi plat buku ornamental lalu letakkan di center (22:51) + "font dari legend dan inset samakan dengan font subtitle. Tapi sizenya sesuaikan. Jadi 3 perubahan ini lakukan" (22:53). Menggantikan posisi/bentuk judul atas 22:41 (atas-kiri plakat polos tanpa tahun); aturan babak+arc+blok tetap.

- **Format nama baru: `Act {babak}. {Arc}: {Nama blok} ({tahun})`.** Contoh: **Act 2. Baghdad: The Fall of Baghdad (1258)**. Tahun = tahun peristiwa blok itu dari data, tanggal ditulis jujur — perintah menyebut 1293, tetapi Baghdad jatuh 1258, jadi contoh/data Baghdad memakai 1258; tahun tinggal diganti dari data untuk blok lain. Tanpa nomor blok/rentang tahun/judul babak puitis; kapitalisasi apa adanya.
- **Border judul divider acanthus referensi Skipper 23:02 ("Pakai ini saja"), di CENTER atas:** ornamen simetris sepia-emas di **atas teks seperti semula**, bagian **bawah hanya garis lurus divider** (ornamen/cermin bawah dihapus, perintah Skipper 23:06 "Bagian bawah sisakan garis aja. Bagian atas seperti itu"), **tanpa border samping dan tanpa panel persegi** (panel scroll sudut 22:51 dan opsi pita tidak dipakai). Aset ornamen digenerate **sekali** sebagai karya original (`mapstyle/assets/divider-acanthus-sepia.png`, bukan salinan gambar referensi), teks + posisi dirakit **code di engine** (`draw_divider_title_panel`) supaya berulang persis tiap blok. Pusat x960/1080p, y8, tinggi 102 px, lebar teks + padding 90 px tiap sisi, tepi kanan maks x1528 sebelum inset world, font AlegreyaSC-Bold 34 px menyusut min 24 px, halo krem lembut hanya di belakang baris teks. Zona judul center adalah keep-out label peta produksi (label digeser, bukan judul digeser dari center). Acuan judul saja: `border-judul-divider-atas-garis-bawah-20261222.png`.
- **Font legend + inset SAMA Alegreya seperti subtitle, size disesuaikan:** subtitle Alegreya Regular 24 px (tidak berubah), legend judul Alegreya Bold 19 px, legend label Alegreya Medium 18 px, tab inset Alegreya Bold 15 px. Bukan Alegreya Sans lagi, bukan 24 px semua. Renderer `frame_furniture.furniture_font()` + konstanta `LEGEND_TITLE_FONT_PX=19`/`LEGEND_LABEL_FONT_PX=18`/`INSET_TAB_FONT_PX=15`.
- Scope region ep2+ untuk judul; font legend/inset berlaku furniture ep2+. Episode 1 apa adanya.
- Renderer `mapstyle/frame_furniture.py` `judul_atas_region(babak, arc, blok, tahun)`/`draw_judul_atas_region()`; config `style.judul_atas_region_terkunci` model `act-arc-blok-tahun-divider-acanthus-atas-garis-bawah-center` + `style.font_legend_inset_terkunci` model `alegreya-sama-subtitle-size-disesuaikan` di 24 blok + episode yaml; deklarasi data-shot `judul_atas {babak, arc, blok, tahun, teks}`; gate `judul_atas_region` + `font_legend_inset` ERROR ep2+.
- Acuan visual: `~/workspace/your_files/region2000-judul-center-ornamental-tahun-font-alegreya-20261222.png` + contact sheet sebelum–sesudah/zoom-nya.

## Lima level map terkunci — tactical apply region (Skipper 2026-12-22 23:09)

Region map dikunci; tactical apply semua paket region; world/region/tactical/war/micro satu bahasa furniture: border sobekan plat buku A, judul divider center `Act {babak}. {arc}: {blok} ({tahun})`, subtitle A Alegreya 24 y1029, inset parent asli 272x154 kanan atas, legend 272 di bawah inset font Alegreya tanpa Shield, tanpa timeline. World B olive tanpa legend/inset; region 2000 A parchment wash dosis +1 gradasi wash kuat terkunci 20:55 (wash jangan menyerupai parchment) inset WORLD legend 272x112; tactical 1000 parchment/wash/judul/inset REGION/legend/font/subtitle/shield polos/tanpa ring sama region; war 350 generatif inset TACTICAL; micro 20 km generatif inset WAR, blok pasukan skala 0,70 (terkunci 2026-12-23 10:33/10:34, menggantikan 10 km). Config `style.lima_level_terkunci`, gate `lima_level` ERROR ep2+, acuan manifest tools/acuan-terkunci.json (sheet lima level DITARIK 2026-12-23 19:25). Integrasi renderer produksi generatif/dot-block/border/inset asli belum selesai — jangan klaim beres.

## Regrading warna map acuan war/micro (Skipper 2026-12-22 23:19)

**Pembaruan resep Opus 2026-12-23 (Skipper 06:15: "Grading kok beda beda.. Minta opus fix"; hasil fix divonis dosis +1 2026-12-23 07:10, lihat pembaruan dosis +1 di bawah; paragraf resep awal ini riwayat):** diagnosis Opus — builder frame terkini tidak memasang grade sama sekali dan dosis lama dikalibrasi base lama (world makin gelap-oranye, region/tactical kurang R). Resep baru model `grading-base-per-level-target-war-micro-opus-20261223`: target perkamen bersama (region/tactical 243,217,169; world 234,210,166), dosis gain per level (world 1,140/1,080/1,100; region 1,160/0,995/0,836; tactical 1,150/0,991/0,815; soft-knee 0,94; saturasi 0; kontras 1,00), diterapkan SEKALI sebagai `grade_base` di layer base sebelum sea wash, wash politik H3, sungai, label, shield, titik merah, inset, dan furniture — layer itu tidak disentuh grade. Inset parent diambil dari output final level asal yang sudah tergrade (urutan build world→region→tactical→war→micro), bukan render mentah. Builder wajib menulis sidecar `.grade.json` (model, level, hash resep, sumber inset); gate menolak model lama. `grade_frame` lama hanya diagnostik. Acuan contact-sheet-lima-level-grading-fix-opus-20261223.png.


Skipper membalas contact sheet lima level terkunci: "Regrading warna mapnya. Acuannya adalah war map dan micro map". War 350 + micro adalah ACUAN warna (saat itu micro 10 km; zoom micro kini 20 km 2026-12-23 10:33, acuan warna tidak berubah) dan tidak digrade ulang. World/region/tactical digrade ke keluarga tan-sepia hangat war/micro: kanal B turun kuat, G turun sedang, saturasi + kontras naik lembut (parameter terkunci gain R 0,985 G 0,94 B 0,855, biru-dominan B 0,93, sat boost 0,18, kontras 1,06 pivot 0,65). Hue pembeda wash politik dipertahankan di dalam keluarga sepia (teal Abbasid tetap hijau-dominan, pink Zengid tetap merah-dominan, olive world tetap terbedakan); sungai/teal biru-dominan dilindungi sebagian; tinta label + titik merah kota tetap terbaca; plakat subtitle/legend/border+tab inset dilindungi tidak ikut digrade kasar; luar plat putih tetap. Isi inset parent ikut digrade (inset world di region, region di tactical, tactical di war; inset war di micro sudah acuan). Hanya dimensi WARNA MAP yang berubah — zoom, inset parent, legend, subtitle, shield polos terverifikasi, river curve, kota penting tanpa ring, sea presisi, border sobekan plat buku semua tetap terkunci seperti sebelumnya. Renderer `mapstyle/regrading_war_micro.py` (`grade_map_image`/`grade_frame`), config `style.regrading_war_micro_terkunci` model `regrading-acuan-war-micro-tan-sepia` acuan [war, micro] level_digrade [world, region, tactical] di 24 blok + episode yaml, gate `regrading_war_micro` ERROR ep2+ menolak deklarasi tanpa regrading/model lama. Acuan contact-sheet-lima-level-regrading-20261222.png + contact-sheet-sebelum-sesudah-regrading-20261222.png. Integrasi render produksi block_engine masih layout ep1 — fungsi grade + gate tersedia, jangan klaim jalur render produksi sudah memakai grade ini. Label ZENGID di Mosul masih salah entitas 1257 (Lu'lu'), tercatat produksi, bukan beres oleh regrading ini.
**Pembaruan sea world D (Skipper 2026-12-23 06:58 koreksi acuan + 07:04 "D"):** tonality sea world mengikuti **land micro** (245,217,169), BUKAN sungai micro; kandidat D terukur (242,215,167), pigmen wash (248,219,170) opacity 0,75 layer sea wash land-mask, tetap tidak kebiruan, menyatu satu sampai tepi frame, tanpa border oval. Inset WORLD region/tactical ikut parent world sea D. Config `sea_region_terkunci.warna_sea_world=[248,219,170] target_sea_world=[242,215,167] acuan_land_micro=[245,217,169]`, gate `sea_region` menolak pigmen lama. Land region/tactical **DOSIS +1 terkunci** (Skipper 2026-12-23 07:10 "Dosis + 1"): gain region 1,190/0,980/0,820, tactical 1,190/0,975/0,800, saturasi 1,18, kontras 1,05, soft-knee 0,97 di layer base; terukur region land (243,218,170) dE 1,2 dan tactical (242,219,171) dE 2,1 ke land micro (245,217,169), paling dekat dibanding coklat1/2/3 (dE 9,0–15,5) dan kandidat land micro yang tidak dipilih. Model `grading-base-dosis1-region-tactical-target-war-20261223` (target region/tactical = war 242,215,167, Skipper 2026-12-23 19:48; gain region 1,180/0,950/0,835 tactical 1,170/0,935/0,810; region map = nama baru panel variasi, acuan `region-map-20261223.png`). **Range coklat RGB terkunci** (Skipper 07:10, diukur frame final, median perkamen terang sat<0,45): sea world target 242,215,167 (p25–p75 237,211,163–246,218,170; R−G 27 G−B 48 lum 218); land region 242,215,167 (=war 19:48, menggantikan 241,220,163); land tactical 242,215,167 (=war, menggantikan 241,221,162); land war 242,215,167 (233,203,154–247,223,176; 26/48/218); land micro 245,218,170 (239,210,162–250,224,176; 27/48/221). Median diizinkan target ±(8,8,10); gate menolak deklarasi `coklat_rgb` di luar range; angka penuh `RANGE_COKLAT` di modul + config.

**Touchup land-sea world opsi D dosis naik (Skipper 2026-12-23 07:14 tanya touchup, 07:17 "D. Tapi dosisnya dinaikan sedikit"):** land vs sea world diperbedakan di layer renderer world (`render_peta_dunia_1204_v4.py:render(..., touchup_land_sea=1.25)`), BUKAN mask frame final: land olive diperdalam gain kanal (0,925,0,950,0,925) pada selection LAND_MASK asli sebelum graticule/pantai/label, garis pantai sepia (84,64,42) alpha 219 lebar UW+1. Sea tidak disentuh: tetap D tonality land micro, terukur sea (243,215,168) dalam range coklat terkunci; land interior (217,201,146), jarak land-sea 36,8 (metode subset pembanding: land 209,193,139 jarak 49,8 vs baseline 26,4, D kemarin 38,4, B penuh 53,7 — di antara D dan B, land tidak terlalu hijau). Dosis 1,0 = opsi D contact sheet, dosis terkunci 1,25; default renderer 0,0 = ep1 persis. Inset WORLD region ikut world final touchup ini. Config `sea_region_terkunci.touchup_land_sea_world` model `touchup-d-land-olive-dalam-pantai-sepia-dosis-naik`, gate `sea_region` menolak dosis/model lain. Acuan `world-olive-fill-kuat-20261223.png` (fill olive diperkuat Skipper 19:50 `touchup_fill_olive=0,35` hanya gain land total 1,60, outline sepia/label tidak diubah, land interior 212,198,143, render ulang layer base bukan patch) + `crop-pantai-world-touchup-d-naik-20261223.png`.

## Sea region lama — DIGANTIKAN (riwayat kunci 2026-12-22 23:24, bukan aturan aktif)

> DIGANTIKAN sebagian: baca ATURAN-AKTIF + pembaruan sea world D/dosis +1/touchup di atas; seksi ini riwayat, bukan aturan aktif.

Skipper membalas contact sheet lima level regrading: "Bagian sea di region samakan warnanya dengan sungai di war map". Sea di region (Mediterania, Persian Gulf, strip Dead Sea) = (212,197,164) abu-tan pucat, median ribbon sungai Tigris frame war350 terkunci regrading (band x765-815 y120-380), menggantikan krem terang lama ~(240,220,178). Recolor diskalakan rasio luminansi piksel terhadap median sea supaya tekstur/kontur sea tetap; label sea biru (PERSIAN GULF), garis pantai/kontur gelap, wash pink pesisir, furniture/border/subtitle/legend/inset tidak berubah; inset world tidak diubah (perintah hanya sea region). Mask dari pemanggil: produksi land mask asli dataset, frame contoh polygon pantai kira-kira + kriteria terang sea (bukan mask produksi, jangan diklaim presisi pantai). Renderer `mapstyle/sea_region.py` (`recolor_sea_region`), config `style.sea_region_terkunci` model `sea-region-warna-sungai-war` warna [212,197,164] di 24 blok + episode yaml, gate `sea_region` ERROR ep2+ menolak model/warna sea menyimpang. Acuan region2000-sea-sungai-war-20261222.png + contact-sheet-sea-region-sungai-war-20261222.png (median sea inti (246,224,182)->(213,198,165), diff di luar polygon sea 0). Hanya dimensi warna sea region yang berubah; kunci lain tetap.

## Judul skala 90% di bawah border + sea kebiruan region/tactical (Skipper 2026-12-22 23:26 + 23:29-23:30)

> DIGANTIKAN sebagian: baca ATURAN-AKTIF + pembaruan sea world D/dosis +1/touchup di atas; seksi ini riwayat, bukan aturan aktif.

Skipper: "Di tactical juga. Kunci." (23:26) lalu judul scale lebih kecil 10% dan letakkan judul mengikuti border agar tidak bertumbukan dengan border peta + "Sea kebiruan." (23:29-23:30). **Judul:** skala 0,90 menyeluruh dari judul divider sebelumnya — font AlegreyaSC-Bold 34->31 px, tinggi rect 102->92 px, padding 90->81 px, ornamen 48->43 px, pusat teks/garis diskala (63/86,4 px dari tepi rect) — dan digeser dari y8 (ornamen bertumbukan border floral atas di frame region2000-sea-sungai-war) ke **y62/1080p, di bawah tepi dalam border floral atas (~y56 terukur)**: ornamen y62-105, pusat teks y~126, garis bawah y~148, rect contoh Act 2 terukur x585-1335 y62-154, center tetap x960, tepi kanan maks x1528 sebelum inset x1560. Ornamen+teks+garis utuh di dalam area peta, tidak menyentuh border. Format tetap `Act {babak}. {arc}: {blok} ({tahun})`; prolog/epilog tanpa Act/arc: `Prologue: {blok} ({tahun})` / `Epilogue: {blok} ({tahun})`. Zona judul keep-out label: label kota/sungai di rect judul digeser ke bawah garis (contoh Maragheh region + Kirkuk tactical ke y172), bukan ditimpa judul. Renderer `mapstyle/frame_furniture.py` (`draw_judul_atas_region`/`draw_judul_atas_prolog_epilog`, konstanta `JUDUL_ATAS_REGION_SKALA/Y/TINGGI/FONT_PX/PADDING_X`), config `style.judul_atas_region_terkunci` model `act-arc-blok-tahun-divider-acanthus-atas-garis-bawah-center-skala90-bawah-border` skala 0.9 y_1080p 62 di 24 blok + episode yaml, gate `judul_atas_region` ERROR ep2+ menolak model skala lama y8 dan deklarasi teks menyimpang (Act maupun Prologue/Epilogue diterima persis format).
**Sea kebiruan:** menggantikan sea region = warna sungai war (212,197,164) 23:24. Sea **region DAN tactical** = **(172,196,201) pale blue-grey** sekeluarga parchment (B>R jelas), label sea biru (PERSIAN GULF) tetap terbaca, tekstur/kontur sea dipertahankan lewat recolor skala luminansi; label sea, garis pantai/kontur gelap, wash pink pesisir, furniture/border/subtitle/legend tidak berubah. **Inset parent ikut kebiruan bila sea-nya tampak** (inset adalah peta parent asli: inset world di region, inset region di tactical; tab inset utuh). Frame contoh tactical Baghdad map utama daratan semua — sea tidak tampak di map utama, sea-nya hanya di inset region, dicatat jujur bukan diklaim ada sea tactical utama. World/war/micro frame tidak diubah perintah ini. Mask dari pemanggil: produksi land mask asli, frame contoh polygon pantai kira-kira + kriteria terang sea (inset: mask laut sumber world / polygon region diskala ke inset), bukan mask produksi. Renderer `mapstyle/sea_region.py` (`recolor_sea_kebiruan`, bobot mode region/inset), config `style.sea_region_terkunci` model `sea-kebiruan-pale-blue-grey-region-tactical` warna [172,196,201] level [region, tactical] di 24 blok + episode yaml, gate `sea_region` ERROR ep2+ menolak model sungai-war lama/krem lama dan deklarasi sea_region_style/sea_style/sea_tactical_style menyimpang. Acuan region2000-judul-skala90-sea-kebiruan-20261222.png + tactical1000-judul-skala90-sea-kebiruan-20261222.png + contact-sheet-judul-skala90-sea-kebiruan-20261222.png (median sea inti region (246,224,182)->(175,197,201), inset world (243,214,159)->(173,197,200), inset region di tactical (232,228,209)->(184,203,203); frame 1920x1080 sudut luar putih). Hanya dimensi skala/posisi judul + warna sea yang berubah; kunci lain tetap. Label ZENGID Mosul masih salah entitas 1257 (Lu'lu'), tetap catatan terbuka, tidak beres oleh perubahan ini.
**Update sea lembut penuh + world parchment (Skipper 2026-12-22 23:40-23:43):** bercak keputihan tidak rata dekat subtitle/legend adalah patch clone persegi rantai frame contoh lama -- cacat, wajib bersih; produksi redraw dari data, patch persegi tidak boleh terbaca. Sea fill dilembutkan dikit (172,196,201)->**(188,206,209)** dan dibuat **penuh** di dalam mask (lubang krem/putih tekstur ikut terisi, hanya tinta gelap label sea + garis pantai/kontur dipertahankan, tekstur dikompresi rata), model `sea-kebiruan-lembut-penuh-region-tactical`, level **[world, region, tactical]** -- world parchment B olive sea-nya ikut kebiruan lembut penuh konsisten inset world di region. Median sea region (246,224,181)->(188,206,209), lubang krem dalam mask 113260->3693 dari 128799; world (245,216,160)->(188,206,209); inset world (188,206,209), inset tactical (192,208,209). Acuan region2000-sea-lembut-penuh-20261222.png + tactical1000-sea-lembut-penuh-20261222.png + world-parchment-sea-lembut-penuh-20261222.png + contact-sheet-sea-lembut-penuh-20261222.png. Gate `sea_region` menolak model/warna lama.

**Update sea wash opacity (Skipper 2026-12-22 23:50-23:52):** "Iya lembut tapi opacitynya kurangin dikit dan dibuat wash fill bukan solid fill" + cek fill laut. Sea world+region+tactical kini **wash cat air, bukan solid**: pigmen (172,199,217), opacity rata-rata **0,75** (variasi frekuensi rendah deterministik +-0,10 + pooling pigmen dekat pantai), tekstur parchment tembus (std luminansi inti sea region 6,15 solid -> 11,57 wash), hasil median region **(189,205,209)** B>R, inset world (190,203,202), inset tactical (190,207,215), world (191,204,203). Cek fill: cakupan tetap penuh di dalam mask -- 93,8% piksel terang sea B>=R, sisa krem 4,46% adalah highlight tekstur/tepi pantai (Dead Sea polygon contoh memuat tepi darat 15,9%, produksi land mask asli), label PERSIAN GULF terbaca. Model `sea-kebiruan-lembut-wash-opacity-region-tactical`, gate `sea_region` menolak model solid penuh lama. Acuan region2000-sea-wash-opacity-20261222.png + tactical1000-sea-wash-opacity-20261222.png + world-parchment-sea-wash-opacity-20261222.png + contact-sheet-sea-wash-opacity-20261222.png.

## Micro denah castle — bentuk TERKUNCI (Skipper 2026-12-22 23:33)

Skipper: "Micro denah castle", meneruskan 20:38 "20km. Tapi castle jangan berbentuk seperti itu. Building ada seperti denah". Castle/building di micro = **denah datar tampak atas**: footprint dinding keliling + menara persegi + gerbang + blok atap/footprint bangunan + jalan + jembatan datar. Bukan kastel piktorial 3D, bukan menara berdiri, bukan atap oranye berdiri seperti frame micro10 lama. Yang dikunci **bentuk denah** untuk micro di zoom berapa pun; **kunci zoom micro kini 20 km** (Skipper 2026-12-23 10:33 WIB "Micro ganti 20 km" + 10:34 "ukuran blok pasukannya kecilkan 30%", menggantikan 10 km e49cefa). Config `style.castle_micro_terkunci` model `denah-datar-tampak-atas-footprint-dinding-menara-persegi-gerbang-blok-atap-jalan` zoom_micro_km 20 + `war_micro_terkunci.blok_pasukan_micro_skala: 0.7` di 24 blok + episode yaml, deklarasi data-shot `castle_style` model yang sama (Blok 4 B4-09/B4-10, cam 20 km), gate `castle_micro`/`zoom_micro`/`lima_level` ERROR ep2+ menolak castle piktorial/deklarasi menyimpang/zoom micro 10 lama/skala blok bukan 0,70. Scale bar micro 0-2-4 km, inset micro = WAR. Komposisi micro 20 km: scene digeser supaya plain tidak separuh frame kosong (Blok4: base+denah geser barat 220px, Baiju rapat tepi barat Tigris, Hulagu timur, Kitbuqa selatan/tenggara; schematic BELUM VERIFIED). Acuan blok4-micro-20km-final-20261223.png. Acuan micro-baghdad-denah-castle-20261222.png + contact-sheet-micro-denah-castle-20261222.png (sebelum piktorial vs sesudah denah, furniture judul skala 90% di bawah border + inset WAR 272 + legend Alegreya + subtitle A). Posisi pasukan schematic BELUM VERIFIED. QA: frame micro dengan kastel berdiri = FAIL, denah datar terbaca dinding-menara persegi-gerbang-atap = lolos dimensi ini.

**Koreksi cara sea wash — masking selection land mask base (Skipper 2026-12-22 23:52-23:56, konsul Sonnet):** cara fill paksa di atas frame contoh jadi (polygon pantai kira-kira + heuristik warna piksel terang + recolor) SALAH dan dilarang sebagai jalur produksi; fungsi recolor dihapus. Sea wash world+region+tactical adalah layer dasar code map: masking selection persis `~land` dari land mask asli base map (DEM + carve selat), digambar di `mapstyle/kit.py:render_base(sea_wash=...)` sebelum garis pantai, `paper_texture`, label, dan furniture; builder base world ep2+ memakai `mapstyle/sea_region.py:sea_wash_layer(land_mask)` dari raster land mask asli sebelum label. Pigmen (172,199,217), opacity laut terbuka rata-rata 0,75, variasi frekuensi rendah, pooling dari jarak ke pantai asli, alpha darat wajib 0. Model `sea-wash-masking-selection-land-mask-base`; gate `sea_region` menolak model fill paksa lama. Frame contoh sea-wash-opacity hanya acuan target visual, bukan metode produksi.

### Empat perbaikan Opus (Skipper 2026-12-23 00:01, konsul Opus)

> DIGANTIKAN sebagian: baca ATURAN-AKTIF + pembaruan sea world D/dosis +1/touchup di atas; seksi ini riwayat, bukan aturan aktif.

Skipper: world laut tidak kebiruan tapi berwarna+grading seperti micro; cara fill sea region/tactical salah; warna berbeda dekat box subtitle/legend salah masking lagi; border judul atas ditinggikan karena seperti di-scale ke bawah. Konsul Opus (brief+jawaban `produksi-1258/loop-micro-war/brief-opus-empat-perbaikan-20261223.md` + `opus-empat-perbaikan-20261223.md`): (1) [DIGANTIKAN sea world D tonality land micro 2026-12-23] World sea grading micro lama — inti sungai micro terukur Kowalski (212,195,163), pigmen wash world (201,185,157) opacity 0,75, `sea_wash_cfg(level='world')`, level kebiruan hanya region+tactical, inset WORLD ikut parent world asli. (2) Sea region/tactical jalur Sonnet benar: masking selection ~land land-mask asli di `render_base` sebelum pantai/tekstur/label/furniture; fill paksa frame jadi/polygon kira-kira/heuristik warna dilarang. (3) Bercak dekat subtitle/legend = tambalan clone + `harmoniskan_patch` di frame final (selection warna mengenai plakat krem); produksi wajib render dari base/data, builder tidak boleh membuka PNG frame contoh, tidak ada patch/harmonisasi sesudah furniture; bukti diff dengan/tanpa furniture = 0 di luar rect furniture+12px. Frame contoh rantai lama yang bercaknya terbakar tidak diklaim bersih — dibersihkan hanya dengan render ulang dari data (integrasi render produksi masih terbuka). (4) Judul atas ditinggikan: ornamen 43->58px aspek aset 1200x137 dijaga (resize non-uniform lama penyebab gepeng), rect tinggi 92->108 y62-170, pusat teks dy79, garis dy102,4, font31/padding81/skala horizontal 0,90/y62 tetap, keep-out label y62-182. Config 24 blok + episode yaml, gate `sea_region` menolak world kebiruan lama, gate `judul_atas_region` menolak model/tinggi gepeng lama.

### World tanpa border oval — laut menyatu satu (Skipper 2026-12-23 06:02)

Skipper menunjuk frame world-base-kita-fix: "Peta dunia ada border oval. Hilangkan border ovalnya dan jadikan border dan sisa warnanya menjadi satu". Border oval = tepi globe Robinson: sea wash lama hanya di dalam oval (selection `OCEAN_ONLY` = `~land` terpotong `GLOBE_MASK`) sehingga di luar oval kertas lebih terang (dua nada) dan meridian tepi lon +-180 terbaca sebagai garis oval. Aturan ep2+: world **tanpa border oval**, warna laut **menyatu satu sampai tepi frame**. Perbaikan di layer renderer/base, bukan masking/fill di atas PNG jadi: selection sea wash world = `~land` **seluruh frame** dari land mask asli (`mapstyle/sea_region.py` `WORLD_BORDER_OVAL`/`WORLD_SEA_SELECTION`, `sea_wash_cfg(level='world')`), renderer world dipanggil `render(..., tanpa_border_oval=True)` (meridian tepi tidak digambar, graticule laut tidak terpotong globe mask). Inset WORLD equirect memang tidak beroval; bila inset digambar Robinson aturan sama berlaku. Config `style.sea_region_terkunci.world_border_oval = tidak-ada-laut-menyatu-satu-sampai-tepi-frame` di 24 blok + episode yaml, gate `sea_region` ERROR ep2+ menolak config tanpa field itu dan deklarasi shot `world_border_oval`/`border_oval`/`globe_border` menyimpang. Kunci world lain tetap: B parchment olive tanpa legend, sea D tonality land micro tidak kebiruan, judul divider, subtitle plakat 24, border sobekan plat buku fill putih.

## Aturan CUT/SCENE — ATURAN UJI Blok 4, penunjuk (vonis Skipper 2026-12-23 11:48 "Ikuti saran opus")

**Satu sumber:** `docs/KEPUTUSAN-DAN-PERTIMBANGAN.md` §"Aturan
CUT/SCENE — ATURAN UJI Blok 4" (R1–R21, matriks transisi lengkap,
22+12 keputusan Opus). Seksi ini hanya penunjuk, tidak menyalin
aturan supaya tidak basi sendiri (anti-revert 11:22-11:23).
Status: **aturan uji klip Blok 4 bersuara, bukan kunci final,
bukan gate** — kunci final menunggu klip bersuara sesudah ASR
divonis Skipper. Inti yang mengikat pekerjaan map-timeline
selama uji: tactical→war cut bersih jangkar kota sama,
war→region lewat panel penyangga, panel lintas cut bukan zoom,
antarblok hard cut gambar + teks kartu fade **[DIGANTIKAN 2026-12-23 Rel Fullscreen]**, beat terikat kata
VO onset 0–300 ms maks 1 dtk, jam peta diam hanya direset beat
kata VO, peta kosong/diam >3 dtk peringatan, >6 dtk wajib alasan tertulis/ganti visual (batas Skipper; aturan uji lama maks 8 dtk DICABUT 2026-12-24), label tactical yang
diucapkan dipin + kontras (label lain tidak disembunyikan),
judul/legend sembunyi saat fullscreen masih uji. Skill editor
yang dirujuk = `beegnyc-editing-taste-baru`; bagian repo lama
`beegnyc-editing-taste` yang bertentangan tidak berlaku ep2.
Indeks: `ATURAN-AKTIF.md` baris "Cut/scene".

## Pengaman aset basi anti-revert (vonis Skipper 2026-12-23 13:56)

Penunjuk, satu sumber di `ATURAN-AKTIF.md` §"Aturan proses
anti-revert" butir 5: aset produksi wajib tercatat asal-usulnya
(`MANIFEST-ASAL-USUL.json`), registry kunci bertanggal
`tools/kunci-aturan.json`, gate `tools/cek_aset_basi.py cek`
menolak aset basi/tidak tercatat masuk render/prototipe/contact
sheet (placeholder tidak terkecuali), dan checklist diff pra-tampil
`tools/cek_aset_basi.py checklist` wajib dilampirkan sebelum hasil
ditunjukkan ke Skipper.

## Rel Fullscreen Engine (vonis Skipper 2026-12-23 13:57–14:18)

Penunjuk, satu sumber di `ATURAN-AKTIF.md` baris "Rel Fullscreen":
transisi tiap perpindahan blok memakai `engines/rel-fullscreen-engine/`
(background parchment satu lembar utuh TERKUNCI 2026-12-23 14:28, generate ulang utuh per episode judul di dalam generate, dilarang tumpuk/patch judul code, dan dilarang patch elemen hingga background asli terhapus/tertutup (Skipper 15:13; menyatu = generate ulang utuh) + rel image
code per arc warna sendiri berhimpit rapat di tengah, font arc sangat
kecil, node kecil, tanpa angka tahun di rel (tahun di caption bawah
still + small description script; aturan lama tahun di rel DIGANTIKAN
14:41–14:55), still kecil beragam tegak acak atas-bawah leader line,
rel di atas fullscreen, zoom out → jeda rel → zoom still → peta).
Model rel TERKUNCI Skipper 2026-12-23 14:55 (model penataan/proporsi/
posisi rel tengah, bukan background image acuan):
`engines/rel-fullscreen-engine/contoh/rel-model-terkunci-20261223.webp`
+ `contoh/ATURAN-REL.md`; parameter engine `MODEL_REL`/`model_rel`.
Engine wajib checklist 5 masukan (Skipper 2026-12-23 14:24):
1 Background, 2 Rel timeline, 3 Script, 4 Gambar still asli
(placeholder hanya --pratinjau, tidak lolos final), 5 Peta — render
final menolak bila satu saja gagal.
Background TERKUNCI (Skipper 2026-12-23 14:28 "Oke. Kunci"): background acuan disepakati, hanya teks judul diganti judul episode, style font/penataan/hierarki sama persis acuan (judul besar serif kiri atas, subjudul italic, ornamen kompas, baris kecil caps), sistem generate ulang utuh per episode — judul code Alegreya/patch DIGANTIKAN. Contoh acuan terkunci + aturan membuat background:
`engines/rel-fullscreen-engine/contoh/background-baghdad-judul-episode.png` + `contoh/ATURAN-BACKGROUND.md`.
Antarblok hard cut aturan uji DIGANTIKAN Rel Fullscreen.
Pengaman anti final palsu (review Opus 2026-12-23 sore, perintah
Skipper 15:57) + gerak tanpa crossfade + daftar TERTUNDA vonis:
satu sumber `engines/rel-fullscreen-engine/README.md` §"Pengaman anti
final palsu" dan §"TERTUNDA vonis Skipper". Ringkas: small description
wajib dari script utuh (tidak terpotong), still unik milik bloknya,
daftar blok config = heading naskah, pratinjau/mockup bertanda di
piksel dan ditolak gate, atestasi aset hanya vonis Skipper bertanggal.

## Judul fade + tahun pojok (Skipper 2026-12-23 21:06)

Atas klip uji Blok 4 Skipper: title hanya muncul beberapa detik di
awal blok lalu fade, menyisakan tahun di pojokan. Judul atas
`Act {babak}. {Arc}: {Blok} ({tahun})` karena itu **bukan furniture
permanen**: tampil di awal blok, fade keluar, sesudahnya hanya
**tahun di pojok kiri atas** yang tetap tampil (war/micro digeser ke
kanan kompas agar tidak menumpuk). Tahun pojok digambar juga selama
judul tampil supaya tidak muncul mendadak saat fade selesai.

Angka detik **tidak disebut Skipper**: tampil 3,0 dtk + fade 0,5 dtk
adalah **nilai UJI belum kunci**, menunggu vonis mata atas klip
berikutnya; jangan dikutip sebagai vonis Skipper. Sumber angka:
config `style.judul_atas_region_terkunci.tampil_awal_dtk_uji` /
`fade_dtk_uji` (24 config blok + yaml), default engine
`ep2_frame.JUDUL_TAMPIL_AWAL_DTK_UJI`/`JUDUL_FADE_DTK_UJI`, alpha
`ep2_frame.judul_alpha(t_blok, cfg)`, tahun
`ep2_frame.draw_tahun_pojok`, `block_engine` meneruskan `t_blok=t`
(waktu sejak awal blok). Frame diam/acuan (`t_blok=None`) tetap
berjudul penuh. Gate preflight `judul_atas_region` menolak config
tanpa field fade/tahun pojok atau angka menyimpang dari nilai uji
yang tercatat.

## Beat informasi + peran peta — DISETUJUI Skipper 2026-12-24, uji Blok 4 + Blok 6

Status: **disetujui Skipper 2026-12-24 08:05** ("Boleh ini aku
sepakat saran opus"); uji pertama Blok 4 + Blok 6. Satu sumber redaksi di
`ATURAN-AKTIF.md` butir "Beat informasi + peran peta"; seksi ini
penunjuk. Inti: unit keputusan visual = beat informasi VO; peta
fullscreen/orientasi singkat ±2–3 dtk/latar-keymap sementara/tidak
tampil (inset hanya di data sheet, still bersih didahului zoom lokasi: ATURAN-AKTIF [G24-INSET]); uji empat pertanyaan (relasi, terlihat, baru, uji hilang);
satu visual utama per beat; persen audit bukan kuota. Bahan uji:
`~/workspace/your_files/uji-beat-informasi-blok4-blok6-20261224.md`.

## Revisi frame-by-frame — vonis Skipper 2026-12-24 08:52, aturan uji frame diam

Penunjuk saja. Redaksi penuh: `ATURAN-AKTIF.md` seksi
"Revisi frame-by-frame" (inset hanya data sheet, still bersih + zoom lokasi, manusia vs ruang,
level = informasi, world di-zoom, prolog api terkumpul, enam ★
B1/S1/S2/V1/V2/V3, Salé). Ambang area aman **70% = aturan uji**; V1
**2 dtk = aturan uji**, khusus still. Motif koin/tagihan **DITUNDA**.
Disetujui 08:52 ("oke lakukan"); registry `revisi-frame-by-frame-*`.
**Isi bergiliran + transisi lambat (vonis Skipper 2026-12-24 12:01,
aturan uji prolog):** api titik kode dibesarkan + label nama saat
beat-nya, lain redup; isi bergiliran api → still bersih → zoom in →
zoom out; peta sama dua beat berturut ditolak WARN `beat_peta_sama`;
zoom/geser pelan satu gerak per transisi, durasi ±3 dtk usulan uji
belum kunci. Redaksi ATURAN-AKTIF butir 8 seksi revisi.
**Still penanda tempat (catatan Skipper 2026-12-24 12:05, aturan
uji belum kunci final):** still fullscreen yang menandakan tempat
wajib didahului zoom-in peta ke lokasinya pada beat sebelumnya;
still bersih tanpa inset (inset hanya data sheet). WARN
`beat_still_tanpa_zoom_lokasi` + `beat_inset`. Redaksi
ATURAN-AKTIF butir 8 gabungan.

## Aturan uji prolog — Vox versi klasik (2026-12-24)

Status: **ATURAN UJI PROLOG, belum kunci final sampai klip bersuara divonis mata/telinga Skipper**.
Redaksi penuh hanya di `ATURAN-AKTIF.md` seksi bernama sama. Urutan
kerja saat merencanakan beat prolog maupun blok lain:

1. Tandai kata tempat dan kata kejadian. Zoom berjalan di kata tempat,
   still masuk di kata kejadian [UP-URUT]; still bersih [UP-STILL].
2. Pilih alat dari isi kalimat: peta, still, dan data sheet sejajar
   [UP-PETA]; isi bergiliran, peta tidak sama dua beat berurutan
   [UP-GANTI].
3. Api yang disebut besar dan berlabel nama VO, yang lewat redup
   [UP-API].
4. Satu gerak kamera pelan per transisi [UP-GERAK]; world yang di-zoom
   memakai base 3840 [UP-TAJAM] (`peta/base_zoom_1258.py`,
   `peta/kamera_world.py`).
5. Data sheet menurut jumlah informasi [UP-SHEET]; insetnya potongan
   wilayah, terbaca di ponsel [UP-INSET].
6. Jalankan preflight dan `siapkan_prolog.py --cek`. WARN dijawab, bukan
   dibungkam.

## Keputusan 24 Des, gelombang 1 — penunjuk

Redaksi penuh: `ATURAN-AKTIF.md` seksi "Gelombang 1 ep2". Saat
merencanakan peta baca: [G24-PETA] peran peta ikut beat VO;
[G24-INSET] inset anchor (aturan uji, belum kunci); [G24-X] X1–X3
(aturan uji WARN, belum vonis resmi); [G24-HARDCUT] (kecuali Rel
Fullscreen dan zoom 0,8 dtk); [G24-V] V1 hanya still; [G24-S1],
[G24-S2]; [G24-SHEET] flow sheet → klip → blok; [G24-ASET] empat status;
[G24-ZOOM] zoom 0,8 dtk **belum tergambar**; [G24-GATE] gate wajib tiap
kali.

**Data sheet fullscreen (catatan Skipper 2026-12-24 12:10, aturan
uji belum kunci final):** data sheet boleh fullscreen, acuan jumlah
informasi — detail banyak fullscreen, detail sedikit panel di atas
peta/still. WARN `beat_data_sheet_kecil`. Redaksi ATURAN-AKTIF
butir 8 gabungan, [UP-SHEET], katalog PANEL-DATA-SHEET.
