# Aturan visual per baris — Atlas Chronicle pilot 1204

> **Keadaan dokumen (2026-12-21):** dokumen ini catatan aturan visual pilot 1204 per keadaan 15–16 Des 2026, bertumpuk revisi. Keputusan 18–21 Des 2026 menang atas isi di bawah bila bentrok — terutama aturan selingan fullscreen (interlude 3–4 dtk di dalam shot pada perpindahan antarblok atau shot ≥12 dtk tanpa perpindahan pasukan/lokasi; episode 2+ selingan war beraksi cerita sesudah kontak maks 3 dtk, vonis Skipper 2026-12-21), panel still 560×315 posisi dinamis per shot menyusut 440×248 hindari subjek keras, dan wash 0,55 aktif/0,20 latar. Alasan dan vonis lengkap: `docs/KEPUTUSAN-DAN-PERTIMBANGAN.md` di akar repo. Baris lama yang sudah digantikan ditandai DIGANTIKAN di tempatnya; sisanya baca sebagai keadaan pilot, bukan aturan episode 2+.

> Pilot: *The World When Constantinople First Fell (1198–1215)* · 59 mnt · 347 baris VO, 59,18 mnt (terukur Ridho 15 Des: rata-rata 9,72 dtk/baris, median 9,49; 2,397 kata/dtk; hanya 6,3% baris ≥15 dtk) · prolog 12 baris + 21 blok kronologis · 4 babak · 12 family/arc.
> Berlaku untuk shot plan per baris (story-and-shots mode dokumenter, kontrak `mt`). Bidang yang disebut di sini memakai nama kontrak yang sudah ada: `tingkat_zoom`, `kanvas`, `alasan_detail`, `event.mode`, `spesifikasi_visual.wilayah_terkait_arc`.
>
> Tanda sumber: **[K]** konteks terkunci/vonis Skipper (termasuk jawaban 2026-12-15: **peta pertempuran boleh pakai panah**) · **[R]** bahan 15 Des: `referensi-delivery-visual-20261215.md`, MEMORY.md lokal, shot plan Blok 1, lembar frame render prolog v3 + Blok 1 v3 · **[S]** skill: map-timeline L1–L33 (salinan zip 15 Des, lebih baru dari GitHub) + story-and-shots v1.1.2 · **[V]** pelajaran referensi YouTube yang dirangkum Ridho 15 Des (Epic History TV *The First Crusade*, HistoryMarche *Siege of Vienna 1683*, Ollie Bye *History of the World: Every Year*) · **[U]** usulan ambang dokumen ini, boleh disetel Skipper.
> Urutan kebenaran: [K] > [R] > [V] > [S] > [U]. Bentrok yang tersisa tercatat di §12.
> **Revisi 16 Des 2026 (keputusan Ridho)** ditandai "Ridho 16 Des" di tempatnya dan dirangkum di **§25**; bila bentrok dengan teks lama di §21–§24, §25 menang.

---

## 0. Kunci (jangan diubah)

| Elemen | Aturan |
|---|---|
| Layout v6.5 [K] | Rel timeline kanan 160 px · area peta 1120×623 · subtitle bawah · Alegreya · label tempat 15 px (Ridho 16 Des) di samping pin, tidak menutupi lokasi |
| Zona aman [S] | Elemen informasi di y 24–607; y 623–720 milik subtitle; panel tidak menutupi lokasi aktif, X, atau medan kontak |
| Prolog [K] | **Bagus, dipertahankan:** world map tanpa bendera, perisai, panah serangan. Wash arc terkait menyala + **satu label aktif besar**, label tetangga redup/disembunyikan [R] |
| Dunia [K] | Cat-air v4 borderless; hanya area event/arc terkait menyala; **panah dilarang** |
| Region & taktis [K] | **basis-v4 terkunci:** semua wilayah berwarna, kota penting + kota event, perisai berlogo per pihak + pelat nama di wilayahnya, **tanpa blok/peleton/logo pasukan** (juga di taktis) [K, S L33(0) v0.3.27, R]. Nilai wash [S]: latar 0,16 / wilayah event 0,38 **[DIGANTIKAN Ridho 16 Des: region wash 0,20 tidak aktif / 0,55 aktif, v17/v18]**; border pihak solid; border provinsi/vasal putus-putus. **Ridho 16 Des:** region tanpa simbol medan; taktis gaya v17 (Ridho 16 Des, final; map-regen-1204-v17/tactical_1204.jpg); perang v18-hybrid; dunia aset v4 terkunci tanpa DEM |
| Arsir [K] | **Hanya tanah sengketa** (contoh Normandia). Khwarezm tidak diarsir |
| Vasal [K] | Wash **warna sama** dengan tuannya, opacity rendah/redup |
| Label wilayah [K] | Warna label = warna wash wilayahnya (contoh THE CATHARS kuning). Di region/taktis/perang label menempel objek **tanpa garis penunjuk** [S]; garis penunjuk hanya label polity di kanvas dunia [S]. **Ridho 16 Des: di semua level garis penunjuk dipakai HANYA untuk label yang terpaksa bergeser dari pin/objeknya** (satu garis lurus tipis utuh dari pin ke kotak label, warna label); label yang menempel tidak bergaris. **Satu label aktif** menarik mata per saat, tetangga diredupkan [R, V Ollie Bye]; maks 5 nama wilayah menonjol; satu nama peristiwa + satu tanggal menonjol per frame, tidak didobel rel/caption/subtitle [S L18, L23]. Dua pihak bertikai: label tidak bersentuhan [S L23] |
| Panah [K] | Jalur asli; boleh region/taktis/**perang (dikunci Skipper 2026-12-15)**; dilarang dunia. Kepala = satu siluet dengan badan, di ujung tujuan, tumbuh asal→tujuan; rute laut tidak menyentuh darat kecuali pelabuhan [S] |
| Perang [K] | Tanpa wash · blok kecil datar, 1 blok = 1 kompi · legenda wajib · pemimpin = perisai + nama · kontak = X · blok bergerak langsung · **panah serangan boleh** (§3.4). Tambahan [S]: tiga ketuk mendekat → bertemu → satu pihak pecah, 4–6 dtk (L26); border putus-putus, DEM lokal, kanvas ±60–100 km, X merah tanpa halo hanya saat kontak; posisi tak bersumber berteks "schematic" |
| Zoom [K] | Pan ke titik tengah event → zoom berjangkar · hemat 1–1,5 gerakan/menit · empat level sesuai kebutuhan detail. Pindah level hanya saat pindah arc/area jauh, bukan tiap baris [S] |
| Still [K] | **Ridho 16 Des: ukuran 560×315 (min 440×248), posisi dinamis per shot (deterministik dari config), peta bergeser menjauh dari still saat still muncul (§25.2).** Panel Delacroix melayang di atas peta yang tetap hidup. Tokoh bernama wajahnya disembunyikan (belakang/jauh/siluet); figuran anonim boleh berwajah [S] |
| Fullscreen [K] | **[DIGANTIKAN aturan selingan 2026-12-18/21: fullscreen interlude 3–4 dtk di dalam shot pada perpindahan antarblok atau shot ≥12 dtk tanpa perpindahan pasukan/lokasi; episode 2+ sebagian shot war beraksi cerita sesudah kontak maks 3 dtk (vonis Skipper 2026-12-21). Aturan lama berikut tidak berlaku:]** Hanya adegan besar, **maks 12, masing-masing 6–10 dtk (Ridho 16 Des)** [S L18, R]. Kamera zoom ke pin dulu, still tumbuh dari pin (±0,8 dtk), kembali ke pin, lalu peta [R, V HistoryMarche]; rel + subtitle tetap terlihat. Tirai babak terpisah, maks 4, 4,0 dtk, mosaik dua lapis [S, R]. **Ridho 16 Des:** fullscreen jeda fase (batas rentang tahun) dihitung terpisah, tanpa batas jumlah, posisinya dari shot plan (§3.3, §25.3) |
| Perubahan per shot [R] | **Setiap shot peta punya satu perubahan yang bisa disebut** (pin baru, panah tumbuh, warna merambat, label pindah, X). Denyut pin dan drift kamera tidak dihitung |
| Kartu nama tokoh [S L22] | 3 dtk pada kemunculan pertama: nama + peran + satu benda, tanpa wajah. Pilot 8 tokoh; Blok 1 hanya Innocent (segel kepausan) dan Dandolo (haluan galai) |

---

## 1. Tiga langkah per baris VO

1. **Tandai jenis baris** (§2). Boleh dua tanda; tanda pertama = isi utama kalimat.
2. **Isi lapisan visual** berurutan: level peta (§3.1) → still/fullscreen (§3.2–3.3) → animasi (§3.4) → legenda (§3.5) → keterangan (§3.6).
3. **Cek ambang + anggaran** (§4), lalu selesaikan bentrok dengan §9.

Tiap baris punya entri shot sendiri; gabungan baris hanya bila tertulis di `baris[]` [S]. Baris tanpa keputusan tertulis = plan belum lengkap.

---

## 2. Jenis baris (tag)

| Tag | Ciri kalimat |
|---|---|
| **MANUSIA** | Satu orang/kelompok kecil bernama melakukan/mengalami: memutuskan, menyerukan, berkhotbah, menandatangani, dinobatkan, wafat, ditawan, berunding, menolak |
| **MASSAL** | Skala kerumunan/kota: kota jatuh, dijarah, terbakar, pembantaian, penobatan akbar, konsili besar |
| **WILAYAH** | Baris menyebut wilayah, terutama yang berubah: pindah tangan, vasal, sengketa, partisi, negara lahir/runtuh (pemicu wash = kata kunci wilayah [S]) |
| **TITIK** | Event di satu tempat tanpa perubahan wilayah (cukup titik/marker, tanpa wash [S]) |
| **GERAK** | Pasukan/armada/orang berpindah sepanjang jalur |
| **TEMPUR** | Dua pihak atau lebih bertempur/mengepung |
| **GLOBAL** | Menghubungkan ≥2 wilayah berjauhan / benang lintas arc |
| **ANGKA** | Menyebut jumlah: pasukan, kapal, uang, korban |
| **KEMBALI** | Tokoh/arc muncul lagi sesudah absen (callback) |
| **NAPAS** | Transisi, refleksi, penutup tanpa fakta baru |

---

## 3. Tabel keputusan

### 3.1 Level peta (`tingkat_zoom`: dunia | region | zoom-state-taktis | perang)

| Kondisi baris | Level | Catatan |
|---|---|---|
| Prolog | **dunia** | Polos, tanpa bendera/perisai/panah; tahan seperti render prolog v3 yang disetujui |
| GLOBAL, pindah ke arc jauh, batas babak | **dunia** | Batas babak didahului tirai babak (§6) |
| **Baris pertama setiap blok** | **region basis-v4** | **Wajib.** Blok tidak pernah dibuka dengan style lain (perbaikan Blok 1) |
| MANUSIA, MASSAL, WILAYAH, TITIK, NAPAS di dalam blok | **region** | Tetap; tidak zoom hanya karena ganti kalimat |
| GERAK/kepungan dengan ≥2 titik yang tak terbaca di skala region, atau mendekati satu kota | **zoom-state-taktis** | Ambang §4.2; bila tidak lolos, panah di region. Taktis = gaya region di skala dekat, **tanpa blok** |
| TEMPUR ≥2 baris berurutan (median ±19 dtk) dengan kontak + manuver bersumber + kedua pihak dan pemimpin disebut (§13) | **perang** (kanvas ±60–100 km; gaya v18-hybrid, Ridho 16 Des) | Tanpa kuota (maks 4 dicabut Skipper 15 Des [S L26]). Bila kurang: X + panah di region/taktis, tanpa blok |

Isi `alasan_detail` dengan tag + alasan level (contoh: "TEMPUR 4 baris, manuver dua sayap"). `frame_km` = `kanvas.frame_km` [S].

### 3.2 Still panel (Delacroix, melayang di atas peta)

**WAJIB still** bila salah satu benar:

1. **MANUSIA** dan orang itu baru masuk cerita, atau tindakannya memicu rangkaian event (memanggil crusade, menolak bayar, memutuskan arah armada, dinobatkan, wafat). Bentuk: panel still di atas peta yang tetap hidup + caption bar satu baris nama/peristiwa · tahun di bawah panel, **8–16 dtk** [R, S L18, V Epic History]. Caption tidak mendobel subtitle/kartu fakta.
2. **MASSAL** yang tidak lolos syarat fullscreen, atau kuota fullscreen habis.
3. **KEMBALI:** tampilkan lagi perisai/kartu tokoh yang sama + pin lamanya menyala [R, V Epic History]; family yang kembali: still terakhirnya 1,2 dtk + "TEMPAT · BULAN TAHUN" sebelum still baru [S L18]; still baru hanya bila tindakannya baru.
4. Blok sudah berjalan **≥60 dtk [U]** tanpa still → baris MANUSIA/MASSAL berikutnya wajib still; bila tak ada, still untuk event utama blok.

**JANGAN still** bila: baris WILAYAH/GERAK murni (peta bercerita); level perang saat blok bergerak/kontak (tunda, §9); still sebelumnya masih tampil untuk orang/adegan yang sama (reframe, jangan ganti gambar).

**Posisi dan ukuran (Ridho 16 Des):** 560×315 bawaan, turun bertahap ke 440×248 bila perlu; slot dicoba berurutan kiri-bawah → kanan-bawah → kiri-atas → kanan-atas, slot pertama yang tidak menyentuh pin/label/rute/nama peta dasar (+margin 24 px) dipakai; bila semua slot bentrok, peta digeser menjauh dari still (§25.2). Satu slot per shot, tidak berpindah selama still tampil. **Tidak ada still sebelum kontak di war map** (§9, §25.4).

Urutan masuk panel yang terikat kota [V HistoryMarche]: kamera mendarat di kota dulu (cincin aktif menyala), panel masuk sesudah kamera diam ±0,5 dtk [U], tidak bersamaan. **Ridho 16 Des (mengikuti engine blok):** **tanpa geser peta, still mulai memudar masuk pada 2,4 dtk, sesudah kamera mendarat di center (Ridho 16 Des, final; sempat 1,2 dtk)**, memudar 0,6 dtk; bila peta digeser menjauh dari still, geser mulai saat kamera mendarat (2,4 dtk), dan still mulai memudar masuk saat geser sudah separuh jalan (2,4 dtk + 0,5 × durasi geser). Bila anggaran zoom habis, panel masuk di level sekarang dengan cincin kota sebagai penunjuk. Panel lukisan melayang + caption nama dan callback simbol yang sama sudah tertulis di atas; ini juga pola Epic History [V].

Mode tampilan mengikuti L14 [S]: `event.mode = panel` untuk jendela utama, `kolase` untuk sub-event; target ±9 panel penuh per episode, sisanya kolase [R, MEMORY]. Panel biasa 7–9 dtk [S L18]; satu beat panel ditahan ±10–30 dtk termasuk reframe [R]. Kartu fakta angka (bar perbandingan, mis. B1-10/B1-12/B1-13) dihitung panel, bukan still. Panel ≥6 dtk antar-masuk, kecuali shot <6 dtk (pengecualian 6b) [S]. Lukisan Delacroix asli dulu, AI ala Delacroix hanya bila tak ada, berlabel "AI generated" [S].

### 3.3 Fullscreen (maks 12, adegan besar) [DIGANTIKAN aturan selingan — lihat banner kepala dokumen]

Fullscreen hanya bila **semua** benar:

1. **MASSAL** atau **TEMPUR** besar yang menjadi titik balik/puncak satu family/arc.
2. Jatuh di **baris pukulan** puncak itu (bukan baris pembuka/penutup) [U]; dengan durasi 6–10 dtk (Ridho 16 Des), satu adegan menutup ±1–1,5 baris.
3. Kuota: total ≤12 [K]; **0 di prolog [U]**; **maks 1 per blok [U]**; ±3 per babak [U]; tidak di dua blok berurutan [U].
4. Gerak: zoom ke pin → tumbuh dari pin → kembali ke pin → peta [R, S]; rel + subtitle tetap tampil. Daftar 12 dikunci di shot plan sebelum still dibuat; adegan ke-13 = gagal lint [S L18].

**Fullscreen jeda fase (Ridho 16 Des):** fullscreen juga boleh dipakai sebagai jeda antar fase (pergantian tahun/periode). Jenis ini dihitung terpisah dari kuota 12 kejadian besar, **tanpa batas jumlah (Ridho 16 Des)**; posisinya ditentukan shot plan di batas antar rentang tahun, bukan oleh engine; durasi 6–10 dtk; tidak pernah di tengah sekuens war.

Syarat 1–2 lolos tapi kuota habis → still panel. **Susun daftar 12 kandidat dulu** (tabel per episode) sebelum plan per baris, supaya kuota tidak habis di babak 1. Tirai babak tidak dihitung dalam 12.

### 3.4 Animasi peta

| Animasi | Kapan | Level | Gaya |
|---|---|---|---|
| **Nyala area arc** | GLOBAL, pindah arc | dunia | Semua wilayah terkait arc menyala bersama, daftar di `wilayah_terkait_arc` [S]; tanpa panah [K] |
| **Wash wilayah** | WILAYAH | region (dunia di luar prolog) | Warna **merambat bertahap** kota demi kota mengikuti urutan perubahan, bukan menyala seketika [S L18]; pihak kalah memudar, pemenang menyala; vasal = warna tuan redup; sengketa = arsir [K] |
| **Titik/marker** | TITIK | semua kecuali prolog | Cincin + pin; nama kota menempel logonya [S]. **Cincin kota aktif** [V HistoryMarche]: hanya satu kota bercincin aktif per saat; cincin pindah saat VO pindah kota; cincin lama padam jadi pin biasa [U] |
| **Highlight bergerak** | GLOBAL, prolog, pindah arc | dunia | [V Ollie Bye] Area menyala **berpindah** mengikuti narasi: area lama turun ke latar, area baru naik, bukan menumpuk; maks 2 aktif + 2 lampau [S L18]; satu label besar ikut pindah |
| **Rantai token** | GERAK utusan/armada/pengungsi | region, taktis | [V HistoryMarche] Token kecil (pin, glif family, kapal) maju berurutan sepanjang rute asli dan meninggalkan jejak titik; muncul bersama panah rute, berhenti di cincin tujuan. **Bukan simbol pasukan:** token prajurit/blok tetap dilarang di region/taktis [K] |
| **Panah rute** | GERAK dan jalurnya ada di lembar fakta (armada, mars, utusan, pengungsi) | region, taktis [K] | Jalur asli, waypoint dicatat di plan [S]; tumbuh asal→tujuan, selesai sebelum/bersamaan kata pukulan [S L18]; garis putus [U]; warna pihak; rute laut 0 sampel darat |
| **Panah serangan** | TEMPUR/serangan ke kota | region, taktis [K] | Tebal berkepala [U], warna penyerang, berhenti di cincin kota; X tidak di bawah kepala panah [S L33(0)] |
| **Panah perang** | Manuver di kanvas perang | perang [K 15 Des] | Tumbuh **sebelum** blok bergerak (ketuk 1 "mendekat"); pendek, satu per sayap/kolom bersumber, maks 2 per pihak [U]; warna pihak; berhenti di garis kontak; blok bergerak menyusuri panah lalu panah memudar saat X muncul [U]. Arah tak bersumber = tanpa panah |
| **Blok kompi** | TEMPUR di perang | perang saja | 1 blok = 1 kompi, datar sejajar sumbu, bergerak langsung [K]; posisi bersumber, pihak terkepung di dalam benteng [S] |
| **Kontak X** | Saat pihak bertemu | region/taktis (hanya pertempuran yang dinarasikan), perang (wajib) | X merah tanpa halo [S], muncul pada kata kerja kontak (ketuk 2), blok menempel dekat X; ketuk 3 satu pihak pecah/mundur [S L26] |

Larangan: panah di dunia [K]; blok di dunia, region, dan taktis [K, S L33(0)]; jalur karangan (garis lurus pengganti) — jalur tak diketahui = titik asal + tujuan + label saja; jumlah blok tak bersumber yang menyiratkan rasio kekuatan [S].

### 3.5 Legenda

| Level | Legenda | Isi |
|---|---|---|
| dunia | Tidak ada [U] | Nama di peta |
| region / taktis | Hanya entri yang **tergambar** di shot [S] | Contoh render v3: "Territory wash = ruler · Shield = ruler/leader · City pin = named place" (B1-01), "Hatching = disputed" (B1-05), "Arrow = sea route" (B1-14) |
| perang | **Wajib** [K] | 3 baris: warna blok = pihak · 1 blok = 1 kompi [S] · ✕ = kontak. Panah dan perisai pemimpin terbaca dari warna + nama menempel, tanpa baris sendiri [U] |

Nama wilayah/pihak ditulis di peta dengan warna wash-nya [K], bukan di legenda (kecuali perang yang tanpa wash). Legenda **muncul saat simbol pertama kali dipakai, maks 3 baris, tidak menetap** [R, MEMORY]: tampil ±1 beat lalu hilang; simbol yang sudah dijelaskan tidak dilegendakan lagi kecuali di kanvas perang baru. ~~Posisi mengikuti render v3: kiri bawah area peta (lihat §12 N1).~~ **Ridho 16 Des: legenda di rail kanan, di bawah daftar timeline** (format v6.5 `legenda.posisi = bawah-timeline-bar`); rel naik, dan bila penuh entri rel paling atas disembunyikan; tidak pernah menutupi still. Maks 3 baris, hanya simbol yang tergambar.

### 3.6 Keterangan (jumlah pasukan, kapal, dll.)

Tampilkan angka hanya bila semua benar:

1. Tag **ANGKA** — angka ada di naskah/lembar fakta (L6); tidak ada angka layar di luar naskah.
2. Level taktis/perang, atau armada di region.
3. Bersumber; estimasi "±10.000"/"est."; sumber bertentangan = rentang "8.000–12.000". Angka kronik yang diperdebatkan tidak dijadikan penghitung animasi [S L26].

Tempat: perang = di bawah perisai + nama pemimpin pihaknya; region/taktis = kartu fakta panel ("siapa, di mana, berapa", ≤120 karakter [S]) (region/taktis tanpa blok). Muncul pada kata angka di VO, **≥4 dtk [U]**, hilang saat kontak. Korban hanya bila naskah menyebutnya, sesudah kontak.

---

## 4. Ambang durasi & anggaran

### 4.1 Anggaran zoom

- **1 gerakan** = pan ke titik tengah + zoom berjangkar (atau pan di level sama). Lompat jauh lewat Z1,4 dihitung 1 [U].
- Per blok: maks **⌊durasi blok (mnt) × 1,5⌋**, target durasi × 1. Episode: **±59–88 gerakan**. *Kalibrasi 15 Des:* uji Ridho mengukur gerakan level 0,66/mnt (±39 untuk 59 mnt), di bawah target 1/mnt, jadi masih ada ruang ±20 gerakan. Prioritaskan blok yang petanya diam paling lama (urutkan blok menurut detik terpanjang tanpa gerakan). *Diputuskan 15 Des (skill v0.3.47):* pan dihitung sebagai gerakan (pan saja, zoom saja, pan+zoom masing-masing 1). Uji ulang Ridho atas plan sesudah perbaikan: **0,96 gerakan/mnt**, lihat §20.2. Level dipilih per event menurut 4 tingkat L33(1) [S]; kamera bergerak 1,2 dtk sebelum VO tiap pindah blok/family [S L18].
- Level baru ditahan **≥30 dtk [U]** (±3 baris); kurang dari itu, jangan zoom — pakai panah/penanda.
- Tidak zoom pada baris NAPAS, dan tidak di baris yang sama dengan masuknya still/fullscreen baru (satu kejutan visual per baris [U]).
- Nilai kamera dari format v6.5 [S]: dunia Z1 0,989 · region Z2 2,2 · lokal Z3 3,2 · batas 3,43 · gerak 1,6 dtk sine in-out · lompat jauh lewat Z1,4 2,0 dtk · drift 0,5 %/dtk. Perang memakai kanvas DEM tersendiri (`kanvas.frame_km` ±60–100 km), bukan zoom di atas 3,43.

### 4.2 Ambang naik level [U]

| Ke | Syarat minimum |
|---|---|
| zoom-state-taktis | ≥2 baris berurutan (median ±19 dtk) tentang satu kampanye/kota, dan ≥2 titik < 40 px di skala region (§13) |
| perang | ≥2 baris berurutan (median ±19 dtk) tentang satu pertempuran dengan kontak + manuver bersumber; naskah menyebut pihak + pemimpin. Pengepungan tanpa manuver tetap taktis (§13) |
| dunia | GLOBAL, lompat arc jauh, atau batas babak |

### 4.3 Ambang tampil

| Elemen | Durasi |
|---|---|
| Still momen manusia | **8–16 dtk** [S] |
| Panel umum | 7–9 dtk [S L18]; beat panel ±10–30 dtk termasuk reframe [R]; ≥6 dtk antar-masuk, kecuali shot <6 dtk [S]; >24 dtk wajib reframe detail [S] |
| Fullscreen | **6–10 dtk** per adegan (Ridho 16 Des), total ±1,2–2 mnt [S L18, R] |
| Kartu nama tokoh | 3 dtk, kemunculan pertama [S L22] |
| Kartu kembali family | 1,2 dtk [S L18] |
| Pertempuran tiga ketuk | 4–6 dtk [S L26] |
| Tirai babak | 4,0 dtk, tanpa VO [S, R] |
| Hening besar | 4 dtk tanpa musik sesudah 5 pukulan terbesar [S L18] |
| Jarak antar still | ≥1 baris peta di antaranya, kecuali dua MANUSIA dengan orang berbeda [U] |
| Keterangan angka | ≥4 dtk [U] |
| Wash pertama polity | Naik 0,8–1,0 dtk sebelum panel masuk [S] |
| Tahan perang | Sampai kontak + 1 baris akibat, lalu kembali ke region (1 gerakan) [U] |

---

## 5. Style per elemen

| Elemen | Style |
|---|---|
| Dunia | Cat-air v4 borderless; area arc menyala; tanpa perisai/panah [K]; prolog polos [S] |
| Region | basis-v4: semua wilayah berwarna (0,16 latar / 0,38 event [S]); kota penting + event; perisai pihak [K]; label warna = wash [K]; arsir hanya sengketa [K]; vasal = warna tuan redup [K]; border pihak solid, provinsi/vasal putus-putus [S] |
| Taktis | Turunan region di skala dekat: semua area berwarna, perisai pihak, kota/benteng/jalan relevan, panah jalur asli, **tanpa blok** [K, S L33(0)] |
| Perang | Tanpa wash [K]; border putus-putus + DEM lokal [S]; blok kompi warna pihak; perisai datar opsi C + nama pemimpin menempel [S]; panah perang pendek warna pihak [K]; X merah tanpa halo; legenda wajib 3 baris [K, R] |
| Still | Panel Delacroix melayang (**560×315 → min 440×248, posisi dinamis, Ridho 16 Des**), peta tetap hidup dan bergeser menjauh dari still, Ken Burns pelan; posisi panel menghindari lokasi/label/nama peta dasar; caption bar nama · tahun di posisi tetap [S L18]; label "AI generated" bila AI |
| Fullscreen | Mengisi area peta 1120×623, tumbuh dari pin, kembali ke pin, rel + subtitle tetap [S] |
| Label tempat | **15 px (Ridho 16 Des; dulu 14,625 px)** di samping pin, tidak menutupi lokasi [K]; menempel logo kota, tanpa garis penunjuk [S] |
| Panah | Warna pihak; satu siluet kepala-badan [S]; rute putus-putus, serangan tebal, panah perang pendek [U] |
| Keterangan angka | Alegreya, dekat perisai/nama komandan, "±" untuk estimasi [U] |

---

## 6. Aturan blok & babak

1. **Pembuka blok:** baris 1 = region basis-v4 untuk region event utama blok; pan + zoom berjangkar dari posisi sebelumnya (1 gerakan).
2. **Still pertama blok:** baris MANUSIA pertama. Bila blok dibuka tindakan manusia (Blok 1), baris 1 = region map **+** still sekaligus; zoom ditunda ke baris berikutnya bila keduanya bertabrakan (§9 butir 5).
3. **Penutup blok:** NAPAS/akibat = tahan region (dunia bila menyambung ke arc jauh); tanpa still baru.
4. **Batas babak:** tirai babak sebagai shot tanpa VO (`tag_tanpa_vo`), maks 4, 4,0 dtk, mosaik dua lapis, hanya di batas babak [S, R]; lalu dunia → turun ke region blok berikutnya.
5. Per blok: ≤1 fullscreen, gerakan zoom ≤ anggaran §4.1, ≥1 still bila blok ≥60 dtk, kartu nama hanya untuk tokoh berkartu yang muncul pertama kali.

## 7. Prolog (12 baris)

- Semua dunia; tanpa bendera, perisai, panah [K]; pertahankan pola render prolog v3 yang divonis bagus: per baris satu arc, wash arc menyala, satu label aktif besar, still arc di kiri bawah dengan caption "Tempat · tahun" [R].
- Still boleh di tiap baris arc seperti render v3 [R]; fullscreen 0 [U].
- Kamera hanya pan di dunia dalam anggaran 1–1,5/mnt; zoom ke region baru di baris 1 Blok 1.

---

## 8. Masalah yang ditutup aturan ini

| Masalah | Aturan |
|---|---|
| Blok 1 "Innocent memanggil crusade" tanpa still | §3.2 butir 1 + §6 butir 2. Render Blok 1 v3 (B1-01) sudah memenuhi: still `still-b1-01-innocent-seruan.png` di atas region map |
| Blok 1 style jauh, tidak pakai region map terkunci | §3.1 baris pertama blok + §6 butir 1. Render v3 B1-01 s.d. B1-18 sudah region/taktis berwarna penuh |
| Arsir di wilayah non-sengketa (mis. Khwarezm) | §0 Arsir |
| Vasal beda warna dari tuannya | §0 Vasal |
| Label beda warna dari wash | §0 Label |
| Panah di dunia | §3.4 larangan |
| Blok pasukan di region/taktis | §3.4: blok kompi hanya perang |
| Shot peta diam tanpa cerita | §0 Perubahan per shot |
| Label bertumpuk/berebut perhatian | §0 Label: satu label aktif |
| Zoom terlalu sering | §4.1 |
| Angka karangan | §3.6 butir 1 |

---

## 9. Prioritas bila bentrok (atas mengalahkan bawah)

1. **Kunci [K]** (§0).
2. **Fakta (L6)** — jalur asli, angka bersumber, posisi pasukan bersumber, tidak ada fakta layar di luar naskah.
3. **Sinkron VO** — elemen muncul pada kata yang menyebutnya; yang tak bisa sinkron ditunda ke baris berikutnya, tidak dimajukan; satu frame satu tanggal [S].
4. **Keterbacaan perang** — saat panah tumbuh, blok bergerak, atau kontak, tidak ada still yang menutupi; still ditunda ke baris sesudah kontak, jauh dari X. Panah perang kalah oleh blok bila frame sesak: kurangi panah dulu, bukan blok [U].
5. **Momen manusia (§3.2)** — mengalahkan anggaran zoom: still tampil, zoom ditunda.
6. **Fullscreen** — mengalahkan still bila §3.3 lengkap dan kuota ada.
7. **Anggaran zoom** — bila habis, tetap di level sekarang; pakai panah/marker/still.
8. **Legenda & keterangan** — dipangkas paling dulu bila layar penuh.

Bentrok khusus:

- **Still vs lokasi/label:** panel pindah sisi (x kiri/kanan); lokasi aktif, X, dan labelnya tidak boleh tertutup [S].
- **Fullscreen vs war map (Ridho 16 Des):** selama war map berjalan (awal sampai kontak) tidak ada fullscreen atau still. Pertempuran yang sudah tampil di war map: fullscreen untuk akibatnya (kota jatuh, dijarah, korban) sesudah kontak; pertempurannya tidak di-fullscreen. Peristiwa besar tanpa war map: fullscreen di baris puncak. Jeda fase hanya di batas antar blok/periode, tidak di tengah sekuens war.
- **Wash region (Ridho 16 Des):** 0,20 tidak aktif / 0,55 aktif (v17/v18), menggantikan 0,10/0,45 (§24.16).
- **Data sheet perang (Ridho 16 Des, map-timeline §23 v0.3.60):** hanya level perang; keadaan A (pra-kontak) dilewati bila kekuatan kedua pihak "—" dan tanpa still; keadaan B (pasca-kontak) tampil bila naskah menyebut hasil/korban; kotak sheet jadi halangan slot still.
- **Still vs fullscreen di baris sama:** pilih satu; still → fullscreen di dua baris berurutan boleh, sebaliknya tidak dalam blok yang sama [U].
- **TEMPUR pendek (1–2 baris) yang penting:** tetap region/taktis dengan X + panah; still atau fullscreen bila MASSAL.

---

## 10. Bidang shot plan per baris

Pakai bidang `mt` yang sudah ada (`tingkat_zoom`, `kanvas`, `alasan_detail`, `event.mode`, `wilayah_terkait_arc`). Usulan tambahan **[U, belum di lint]**:

```json
"visual": {
  "tag": ["MANUSIA"],
  "gerakan_zoom": false,
  "still": {"ada": true, "subjek": "<orang/adegan>", "caption": "<nama · tahun>", "posisi": "kiri|kanan"},
  "fullscreen": {"ada": false, "kandidat_no": null},
  "perubahan": "<satu perubahan yang bisa disebut>",
  "animasi": ["panah_rute", "panah_serangan", "panah_perang", "rantai_token", "cincin_aktif", "highlight_pindah", "kontak_x", "blok_kompi", "ubah_wash"],
  "legenda": ["<entri yang tergambar>"],
  "keterangan": {"teks": "±10.000", "sumber_baris": 0}
}
```

Cek otomatis yang disarankan: (a) baris 1 tiap blok `tingkat_zoom = region`; (b) tidak ada `panah_*` di `dunia`; (c) `blok_kompi` hanya perang, `panah_perang` hanya perang; (d) `perang` → `legenda` tidak kosong; (e) `fullscreen.ada` ≤12; (f) `gerakan_zoom` per blok ≤ ⌊menit × 1,5⌋; (g) `keterangan` wajib `sumber_baris`; (h) blok ≥60 dtk tanpa still = peringatan; (i) arsir hanya pada wilayah bertanda sengketa; (j) tiap shot peta mengisi `perubahan`; (m) maks satu cincin kota aktif per frame; (n) rantai token tanpa token prajurit di region/taktis; (k) `legenda` ≤3 entri dan tidak mengulang simbol yang sudah dijelaskan; (l) `fullscreen` 6–10 dtk.

---

## 11. Contoh — Blok 1 (dari shot plan B1-01..B1-19 dan render v3)

| Shot | Tag | Level | Still / FS / kartu | Satu perubahan | Legenda |
|---|---|---|---|---|---|
| B1-01 Innocent memanggil crusade, 1198 | MANUSIA | **region basis-v4** (pan + zoom dari dunia prolog) | **Still Innocent dari belakang** (`still-b1-01-innocent-seruan.png`, QC lolos), 8–16 dtk, caption "Rome, 1198 — Innocent calls a crusade"; kartu nama Innocent 3 dtk | Pin Roma menyala, panah utusan Roma→Prancis tumbuh | Wash = penguasa · perisai · pin kota (muncul pertama kali) |
| B1-02 Rencana serang Mesir | WILAYAH/GERAK | region (pan) | — | Panah rencana putus-putus ke Mesir | — (sudah dijelaskan) |
| B1-03 Écry, ambil salib, 1199 | MANUSIA | taktis Prancis utara | Still Écry, caption tempat · tahun | Perisai Champagne/Blois menyala | — |
| B1-05/06 Ayyubid terpecah | WILAYAH | region Levant | — | Arsir sengketa merambat | "Hatching = disputed" |
| B1-09/10 Kontrak Venesia | MANUSIA + ANGKA | taktis Venesia | Still kontrak, lalu kartu fakta 33.500 / 4.500 / 85.000 mark; kartu nama Dandolo 3 dtk | Kartu fakta masuk | — |
| B1-14 Rute Venesia→Zara | GERAK | region Adriatik | — | Panah rute laut tumbuh, berhenti di cincin Zara | "Arrow = sea route" |
| B1-17 Zara jatuh | TEMPUR (pendek) | taktis Zara, **tanpa blok** | — | Armada tiba → cincin → warna Zara berpindah pihak | — |
| B1-18 Warga Zara | MASSAL | taktis (redup di belakang) | **Adegan besar 1/12**, 6–10 dtk, dari pin Zara kembali ke pin | Still tumbuh dari pin | — |
| B1-19 Penutup | NAPAS/GLOBAL | **dunia** (1 gerakan, pindah blok) | — | Zoom-out ke dunia, Zara/Mesir menyala | — |

Zara 1202 hanya 1–2 baris tempur, jadi tidak naik ke kanvas perang; panah perang belum dipakai di Blok 1.

---

## 12. Bentrok tersisa & asumsi (untuk vonis Skipper)

**Sudah selesai**

- **B1 Panah di pertempuran → BOLEH** (Skipper 2026-12-15). Saran ubahan skill, **tidak dikerjakan di repo**: map-timeline L33(0) kolom Pertempuran baris Gerak "tanpa panah; blok bergerak" → "panah pendek warna pihak boleh, blok menyusuri panah"; catatan dalam kurung di L18 butir (3) dan L26 "tanpa panah" ikut dihapus; story-and-shots aturan level perang; gate video-qa butir L33(3) dan cek assembly yang menolak panah di kanvas perang.
- **B2 Blok di region/taktis → tidak ada.** L33(0) v0.3.27 dan MEMORY (Skipper 14 Des) sama dengan [K].
- **B3 Perisai → selesai.** Region/taktis: perisai berlogo per pihak + pelat nama. Perang: perisai pemimpin datar + nama.
- **B5 Prolog → wash arc menyala** + satu label aktif, sesuai referensi delivery dan render prolog v3.

- **V1 Referensi YouTube vs kunci.** Bila gaya referensi lebih sering zoom dari 1–1,5 gerakan/menit, memakai panah di peta dunia, atau lebih dari 12 fullscreen, kunci yang menang. Rantai token HistoryMarche diambil hanya sebagai token rute (utusan/armada), bukan token prajurit, karena region/taktis tanpa simbol pasukan [K].

**Masih terbuka**

- **B4 Rel selama arc.** L18: rel menyusut jadi tahun di pojok selama arc, penuh hanya di tirai. Render Blok 1 v3 masih memakai rel penuh, dan MEMORY menandai usul ini belum dikonfirmasi. Dokumen ini mengikuti render v3 (rel penuh) sampai Skipper memutuskan.
- **N1 Posisi legenda.** ~~Dokumen ini mengikuti render v3 (kiri bawah).~~ **Ditutup Ridho 16 Des:** rail kanan di bawah daftar timeline.
- **N2 Satu label aktif di prolog.** Referensi meminta satu label aktif besar, tetapi beberapa frame prolog v3 menampilkan 3–5 label sekaligus (mis. frame Konstantinopel: Venice, Bulgaria, Constantinople, Georgia). Bila referensi yang berlaku, frame itu perlu diredupkan; bila render v3 yang divonis bagus, aturan "satu label" berlaku mulai Blok 1 saja.

**Catatan sumber:** `map-timeline/SKILL.md` di GitHub branch `claude/map-collage-events` berhenti di L16; salinan di zip 15 Des memuat L17–L33 dan dipakai di sini.

**Asumsi**

- **A1.** Faktor zoom per level dari format v6.5; perang = kanvas DEM ±60–100 km.
- **A2.** Semua angka [U] adalah usulan awal untuk diuji di render segmen.
- **A3.** Video mp4 tidak ditonton bingkai demi bingkai; penilaian render memakai dua lembar frame.
- **A4.** Ledger anti-template story-and-shots v1.1.2 berlaku episode berikutnya, bukan pilot.

---

## 13. Trigger terukur per transisi (siap ditempel ke skill)

### 13.1 Cara mengukur dari naskah

| Ukuran | Cara hitung | Catatan |
|---|---|---|
| **n_baris** | Baris VO berurutan tentang satu tempat/pertempuran/tokoh yang sama | Baris [NAPAS] tidak dihitung |
| **dtk** | Dari vo-manifest (onset–akhir). Sebelum VO ada: **kata ÷ 2,4** | Terukur 2,397 kata/dtk (±144 kata/mnt) pada 347 baris [R uji Ridho 15 Des]. Angka 1,9 di L18 terlalu lambat ±26%: bentrok dengan skill, data terukur menang |
| **tempat** | Nama tempat yang diucapkan/tertulis di baris; jarak antartempat dari gazetteer (km) dan dari kamera saat itu (px @1280) | Dua tempat < 40 px di level sekarang = bertabrakan [S L29(1)] |
| **kerja_kontak** | Kata kerja kontak/serbu: *attacked, stormed, charged, clashed, met in battle, broke, routed, fell upon, besieged* (+ padanan Indonesia) | "fell/took the city" = jatuhnya kota (urutan L29(3)), bukan X |
| **kerja_gerak** | *sailed, marched, rode, crossed, fled, advanced, retreated, sent* | Tanpa kata gerak, tidak ada panah |
| **manuver** | Istilah bersumber: sayap kiri/kanan, kepung, apit, pura-pura mundur, seberangi sungai, cadangan, serbu tembok, serang malam | Wajib ada di lembar fakta dengan sumber |
| **angka** | Angka + satuan (men, knights, horses, ships, marks) di naskah **dan** di lembar fakta bersumber | Angka diperdebatkan: rentang, bukan penghitung [S L26] |
| **tokoh** | Nama di daftar tokoh berkartu (8) atau tokoh bernama lain; catat indeks kemunculan pertama dan terakhir | |
| **kerja_manusia** | *called, decided, refused, took the cross, signed, crowned, died, captured, killed, deposed, forbade* | Subjeknya tokoh bernama |
| **pukulan** | Baris yang dibaca Helio speed 88 (±12 per episode) atau diikuti hening besar | [S L18] |

### 13.2 Tabel trigger

Tanda: [K] kunci · [S] skill · [R] bahan 15 Des · [U] usulanku.

| Transisi | Trigger (semua syarat harus benar) | Ambang angka | Kuota / batas |
|---|---|---|---|
| **Still panel** | tokoh + kerja_manusia sebagai inti kalimat, **dan** (kemunculan pertama di episode **atau** tindakannya disebut lagi/diakibatkan di ≥1 baris sesudahnya) | Tampil **8–16 dtk** [S, R]; bila baris < 8 dtk, ikut baris berikutnya. Tanpa still ≥60 dtk → baris MANUSIA/MASSAL berikutnya wajib still [U] | ≥6 dtk antar-masuk panel [S]; ≥1 baris peta di antara dua still, kecuali tokoh berbeda [U]; ≤1 still per 25 dtk rata-rata blok [U] |
| **Fullscreen** | MASSAL/TEMPUR (kota jatuh, dijarah, dibakar, pembantaian, pertempuran besar) **dan** baris pukulan **dan** event itu puncak blok/arc | **6–10 dtk** (Ridho 16 Des) | Maks **12**/episode [K]; 0 di prolog, ≤1/blok, tidak di blok berurutan [U]; kuota habis → still |
| **Dunia → region** | Baris pertama setiap blok, **atau** tempat berikutnya di luar frame sekarang | — | Wajib di baris 1 blok [K]; 1 gerakan |
| **Pan di region** | Tempat berikutnya di luar frame, **dan** tidak bisa dicakup satu frame region | Frame region boleh selebar ±3.000 km bila semua kota ≥40 px terpisah [U] | Tiap pan = 1 gerakan; total ≤ ⌊menit × 1,5⌋ per blok [K] |
| **Region → taktis** | n_baris ≥2 tentang satu kota/kampanye, **dan** ≥2 tempat yang akan tampil bertabrakan (< 40 px) di frame region | n_baris ≥2 berurutan (median ±19 dtk; syarat dtk ≥15 dicabut karena hanya 6,3% baris tunggal mencapainya) [U, dikalibrasi]; frame taktis ±400–440 km [S L29(1)]; ditahan ≥30 dtk [U] | Gagal → tetap region, cincin kota aktif |
| **Taktis → perang** | TEMPUR **dan** kerja_kontak ≥1 **dan** manuver bersumber ≥1 **dan** kedua pihak + pemimpin disebut | n_baris ≥2 berurutan (median ±19 dtk) [U, dikalibrasi]; kanvas ±60–100 km [S]; tiga ketuk 4–6 dtk [S L26]; tahan sampai kontak + 1 baris akibat [U] | Tanpa kuota (maks 4 dicabut [S]). Pengepungan tanpa manuver = tetap taktis |
| **Blok pasukan** | Hanya di kanvas perang | Jumlah blok per pihak sebanding angka bersumber, 3–8 blok per pihak [U]; tanpa angka bersumber = jumlah sama + teks "schematic" [S] | **0 di dunia/region/taktis** [K] |
| **Peleton** | Tidak dipakai | — | Region/taktis tanpa simbol pasukan [K] |
| **Kontak ✕** | kerja_kontak pada pertempuran yang dinarasikan (bukan jatuhnya kota karena kepungan) | Muncul pada kata kontak ±0,3 dtk, tahan ≥2 dtk [U] | Perang: wajib di ketuk 2; region/taktis: hanya pertempuran yang dinarasikan [S]; tidak di bawah kepala panah [S] |
| **Panah rute** | kerja_gerak **dan** asal + tujuan diketahui **dan** jalur ada di lembar fakta | Tumbuh 1,5–3 dtk, selesai ≤ kata pukulan [S L18, U]; rute laut 0 sampel darat [S] | Region/taktis; **0 di dunia** [K] |
| **Panah serangan** | kerja_kontak/serbu **dan** penyerang + sasaran kota disebut | Tumbuh 1–2 dtk, berhenti di cincin kota [U] | Region/taktis [K] |
| **Panah perang** | manuver bersumber per sayap/kolom | ≤2 per pihak, tumbuh sebelum blok bergerak [U] | Perang [K 15 Des] |
| **Legenda** | Simbol muncul **pertama kali** di episode, atau kanvas perang baru | Tampil ±4–6 dtk lalu hilang [U]; **maks 3 baris** [R] | Perang: wajib [K] |
| **Keterangan jumlah pasukan** | angka bersumber **dan** level taktis/perang (atau armada di region) | Muncul pada kata angka, tampil ≥4 dtk [U]; hilang saat kontak | Angka diperdebatkan = rentang, tidak dianimasikan [S L26] |
| **Kartu nama** | tokoh ada di daftar 8 tokoh berkartu **dan** kemunculan pertama | **3 dtk** pada kata nama [S L22] | Blok 1 hanya Innocent + Dandolo [S L24] |
| **Callback** | tokoh/arc muncul lagi sesudah absen ≥1 blok **atau** ≥3 menit VO [U] | Kartu kembali family **1,2 dtk** "TEMPAT · BULAN TAHUN" [S L18]; pin lama menyala + benda tokoh | Absen lebih pendek: cukup pin/cincin, tanpa kartu |
| **Cincin kota aktif** | Nama kota diucapkan | Mengembang sekali, ±3 dtk, lalu jadi pin [S L29(2)] | 1 cincin aktif per frame [U] |

### 13.3 Urutan uji per baris

1. Hitung ukuran 13.1 untuk tiap baris.
2. Jalankan trigger dari atas ke bawah: level (dunia/region/taktis/perang) → still/fullscreen → panah/✕ → angka/kartu/legenda.
3. Hitung gerakan kamera per blok. Bila lebih dari ⌊menit × 1,5⌋: lebarkan frame region dan **pindahkan highlight, bukan kamera** [V Ollie Bye]; cabut taktis yang paling pendek dulu.
4. Selesaikan bentrok dengan §9.

---

## 14. Uji trigger ke Blok 1 (shot plan B1-01..B1-19, render v3 160,4 dtk ≈ 8,4 dtk/baris)

| Keputusan | Hasil trigger | Keputusan terkunci / plan | Cocok? |
|---|---|---|---|
| Still Innocent B1-01 | Tokoh + "called", kemunculan pertama, memicu seluruh blok → **still** | Still Innocent [K] | ✓ |
| Still Écry B1-03 | Thibaut + Louis "took the cross", kemunculan pertama → **still** | Still Écry | ✓ |
| Still kontrak B1-09 | Dandolo kemunculan pertama + kontrak → **still** + kartu nama | Still + kartu nama | ✓ |
| Still Dandolo B1-16 | Sudah muncul, tetapi "took the cross" memicu serangan Zara → **still** | Still | ✓ |
| Al-Adil B1-07 | Tokoh baru + "took the throne, deposing" → **still** | Tidak ada still | ✗ selisih |
| Fullscreen Zara B1-18 | Kota jatuh, puncak blok → **fullscreen** | Adegan besar 1/12 | ✓ |
| Zara ke kanvas perang | Ada kerja_kontak, **tanpa manuver** → tetap taktis | Taktis | ✓ |
| Écry ke taktis B1-03 | Hanya 1 baris → **tetap region** + cincin | Taktis | ✗ selisih |
| Mesir ke taktis B1-07 | Hanya 1 baris → **tetap region** | Taktis | ✗ selisih |
| Venesia taktis B1-09..13 | 5 baris, ±40 dtk → **taktis** | Taktis | ✓ |
| Zara taktis B1-15..18 | 4 baris → **taktis** | Taktis | ✓ |
| Angka B1-10, B1-12 | Angka bersumber di taktis → **kartu fakta** | Kartu fakta | ✓ |
| Panah B1-02 (rencana), B1-14 (rute laut) | Ada asal/tujuan + jalur → **panah** | Panah | ✓ |
| Panah panggilan B1-01 Roma→Prancis | Tanpa kata gerak, tanpa jalur → **tanpa panah**; cincin Roma lalu highlight pindah ke Prancis | Panah panggilan | ✗ selisih kecil |
| Kartu nama | Innocent B1-01, Dandolo B1-09 | Sama [S L24] | ✓ |
| Legenda | Pertama kali: wash/perisai/pin (B1-01), arsir (B1-05), panah (**B1-02**) | Render v3: panah dijelaskan di B1-14 | ✗ geser ke B1-02 |
| **Gerakan kamera** | Anggaran ⌊2,67 × 1,5⌋ = **4** | Render v3 ±10 gerakan (region → Mesir → Prancis → Levant → Mesir → Eropa → Venesia → Adriatik → Zara → dunia) | ✗ **±2,5× lebih** |

**Kesimpulan:**

- Keputusan yang dikunci Skipper semuanya lolos trigger: still Innocent, region map di baris 1, Zara jadi adegan besar, Zara tetap taktis.
- **Temuan terbesar:** Blok 1 v3 memakai ±10 gerakan kamera, padahal kuota terkunci hanya 4. Hasil trigger: satu frame region Mediterania untuk B1-01..B1-08 (highlight pindah Prancis ↔ Levant, kamera diam), 1 gerakan ke frame Italia utara–Dalmatia untuk B1-09..B1-18, 1 gerakan ke dunia di B1-19. Total **3 gerakan**.
- Lima selisih lain kecil: al-Adil (aturan memberi still; usul: kolase kecil saja karena kartunya baru di Blok 12, keputusan Skipper), taktis Écry dan Mesir (cukup cincin di region), panah panggilan B1-01, dan legenda panah di B1-02.
- VO per baris belum ada di bahan yang kubaca; detik per baris diambil dari rata-rata render v3. Angka [U] perlu dikalibrasi ulang sesudah vo-manifest Blok 1 tersedia.

---

## 15. Trigger terukur SFX & BGM (siap ditempel ke skill)

Sumber audio yang sudah ada: L1 (−16 LUFS), §3.9/§8 gate loudness (satu gain per episode + limiter, I −16 ±0,5 LUFS, TP ≤ −1,0 dBTP), v6.5 `musik` (18–22 LU di bawah VO, ducking otomatis tidak dipakai, kuota 12 musik / 15 SFX), L18 (jeda pindah 1,2 dtk, [NAPAS] 2,5 dtk, 5 hening besar 4 dtk), L25 (musik per babak, lonceng Innocent, slap hanya panel pertama blok), story-and-shots (ledger kolom sfx), §3.9 (room tone di bawah semua cut, sunyi digital dilarang, musik bebas royalti). Tanda sama dengan §13.

### 15.1 Level & larangan menutup VO

| Ukuran | Ambang | Sumber |
|---|---|---|
| Final terintegrasi | **−16 LUFS ±0,5**; true peak **≤ −1,0 dBTP** (≤ −1,5 sebelum encode) | [S] |
| Gain | **Satu gain untuk seluruh episode** + limiter; gain per babak dilarang | [S] |
| BGM saat VO bicara | **18–22 LU di bawah VO** (pakai 20), diatur manual, bukan ducking otomatis | [S v6.5] |
| BGM tanpa VO (jeda pindah, [NAPAS], tirai, ekor fullscreen) | Naik ke **8–10 LU di bawah level referensi VO**; ramp naik 0,5–1,0 dtk; ramp turun selesai **≥0,2 dtk sebelum onset VO** | [U] |
| SFX yang jatuh di atas kata VO | Momentary (400 ms) **≥12 LU di bawah VO**; puncak SFX tidak pernah di atas puncak VO | [U] |
| SFX di celah tanpa VO | Boleh sampai **6 LU di bawah** level referensi VO | [U] |
| Ambience/bed tempat | **≥20 LU di bawah VO**; room tone selalu ada, tidak pernah sunyi digital | [S, U] |
| Kejelasan VO | Di tiap jendela 3 dtk ber-VO: VO short-term − (BGM+SFX+ambience) **≥15 LU** | [U] |
| Kepadatan SFX | ≤1 SFX per 5 dtk; rata-rata ≤6 per menit per blok | [U] |

**Larangan:** musik bervokal/lirik; musik berhak cipta (Content ID); SFX transien dalam ±0,15 dtk dari onset kata pukulan, kecuali SFX itu sendiri penanda kata tersebut; SFX berulang identik dua kali dalam 10 dtk; gain per babak; sunyi digital.

**Cara mengukur:** `ebur128=peak=true` per stem (VO, BGM, SFX, ambience). Level referensi VO = integrated VO per blok. Ambil BGM short-term 3 dtk, SFX momentary 400 ms. Gate final tetap §3.9 [S].

### 15.2 Trigger SFX

| SFX | Trigger (kata/visual) | Waktu | Level | Kuota |
|---|---|---|---|---|
| **Slap kertas** | Panel **pertama** tiap blok masuk | Frame masuk panel (onset −0,20 dtk) [S] | ≥12 LU di bawah VO | 1 per blok [S L25] |
| **Pop-up lembut** | Panel/kolase/kartu fakta berikutnya dalam blok | Frame masuk | ≥12 LU di bawah VO [S "pelan"] | ≤1 per 15 dtk [U] |
| **Lonceng Innocent** | Innocent/kepausan muncul (kata "Innocent", "the pope") dengan jeda ≥60 dtk dari dentang sebelumnya | Pada kata, ±0,1 dtk | Celah: −6 LU; di atas kata: −12 LU | Pilot: 3 dentang penuh + 2 terpotong [S L25]; dentang menggantikan slap bila jaraknya ≤1,0 dtk [U] |
| **Kartu nama** | Kartu nama tokoh masuk | Masuk kartu | Gesek kertas/pena, −12 LU | 8 per episode [S L22] |
| **Cincin kota** | Tidak ber-SFX, kecuali **denyut tujuan** di 6–8 perpindahan terpilih | 0,5 dtk sebelum kamera bergerak [S L21] | Ketuk lembut −12 LU | 6–8 per episode [S] |
| **Panah rute** | Panah tumbuh ≥2 dtk | Sepanjang tumbuh, selesai bersama kepala | Goresan pena/angin lembut −14 LU; rute laut ditambah air pelan | ≤1 per 30 dtk [U] |
| **Panah serangan** | Panah serangan tumbuh | Berakhir di cincin kota | Whoosh rendah −12 LU | ≤1 per serangan |
| **Kontak ✕** | Kata kontak (§13.1) | Kata kontak ±0,1 dtk | Hantaman teredam; −8 LU bila di celah | ≤2 per pertempuran [U] |
| **Kota jatuh** | Pin berganti warna pihak / warna mulai merambat (urutan L29(3)) | Frame ganti warna | Dentum rendah −10 LU | 1 per kota jatuh |
| **Fullscreen masuk/keluar** | Still tumbuh dari pin / kembali ke pin | Masuk 0,8 dtk; keluar dibalik | Swell lembut + ambience adegan (kerumunan/api/angin) −20 LU | Ikut kuota 12 |
| **Pertempuran tiga ketuk** | Kanvas perang | Ketuk 1: derap/terompet jauh; ketuk 2: hantaman ✕; ketuk 3: teriakan menjauh | −10 LU di celah; −14 LU di atas VO | Per pertempuran |
| **Pindah jauh / zoom-out dunia** | Gerakan lewat Z1,4 (2,0 dtk) atau ke dunia | Sepanjang gerak | Angin halus −14 LU | Hanya gerakan jauh, bukan tiap pan [U] |
| **Tirai babak** | Judul tirai masuk | 0,0–0,7 dtk | Whoosh lembut (`whoosh.wav`), tanpa slap [S v6.5] | Maks 4 |
| **Kartu kutipan** | Kartu kertas masuk (subtitle disembunyikan) | Masuk kartu | Gesek kertas −12 LU | Maks 2 [S L27] |
| **Ambience tempat** | Highlight/kamera pindah ke tempat baru | Crossfade 1,0 dtk | ≥20 LU di bawah VO | 1 bunyi per tempat [S L18]; ganti ≤1 per 20 dtk [U] |
| **Legenda, label, drift** | — | — | Tanpa SFX [U] | — |

### 15.3 Trigger BGM

| Kejadian | Trigger | Perlakuan | Sumber |
|---|---|---|---|
| **Ganti trek** | Blok pertama sesudah tirai babak (4 per episode) | Di tirai musik **tidak** ditempatkan baru (trek lama memudar/diam, whoosh saja) [S v6.5 `tirai_fase.audio`]; trek babak baru mulai pada blok pertama sesudah tirai [S pencipta-bgm-sfx L344]. Babak I tegang tipis, II paling berat, III berdenyut maju, IV makin kosong [S L25]. *Dikoreksi 15 Des: versi sebelumnya salah menaruh ganti trek di tirai* | [S] |
| **Variasi dalam babak** | Pindah blok **dan** suasana blok berubah (perang ↔ politik ↔ ironi) | Hanya di jeda pindah 1,2 dtk (kamera dulu, suara menyusul); crossfade 2 dtk; tidak pernah di tengah kalimat | [S L18, U] |
| **Naik** | Celah tanpa VO ≥1,2 dtk; 2 baris menjelang baris pukulan | Celah: naik ke −8..−10 LU. Menjelang pukulan: +2 LU bertahap, tetap ≤18 LU di bawah VO | [U] |
| **Turun** | Kartu kutipan; baris ANGKA padat; fullscreen ber-VO | −2..−3 LU dari level dasar | [U] |
| **Berhenti total** | **5 hening besar**: V080·3, Y1, NB3, OB5, A4 | Musik berhenti **≥0,3 dtk sebelum** kata pukulan; 4 dtk tanpa musik (room tone/ambience tetap); masuk lagi di blok berikutnya | [S L18] |
| **Baris pukulan lain** | Baris speed 88 yang bukan hening besar | −3 LU sepanjang baris; tanpa SFX | [S L18, U] |
| **Pertempuran** | Kanvas perang | Lapisan perkusi dari trek babak (bukan trek baru) selama 3 ketuk; ≥18 LU di bawah VO bila ada VO | [U] |
| **Fullscreen** | Adegan besar | Musik tetap; ambience adegan ditambahkan | [U] |
| **Callback** | Kartu kembali family 1,2 dtk | **Tanpa motif musik** (motif per family dicabut); cukup ambience tempat + lonceng bila Innocent | [S L25] |
| **Prolog** | Episode dibuka | Musik masuk bersama perubahan pertama (<5 dtk); pembuka tanpa VO tidak boleh nyaris senyap (mean ≥ −31 dB) | [S L24, §pembuka] |
| **Penutup episode** | Blok 21 | Babak IV makin kosong; musik boleh habis sebelum kalimat terakhir | [S L25, U] |

---

## 16. Uji trigger audio ke Blok 1 (160,4 dtk, Babak I)

| Shot | SFX/BGM dari trigger | Catatan |
|---|---|---|
| B1-01 Innocent | **Lonceng** di kata "Innocent" (menggantikan slap panel pertama); kartu nama tanpa SFX tambahan karena lonceng sudah ada; ambience aula Roma | Lonceng cocok L25 [S]. Kode lama "PF02" kuanggap = B1-01, perlu dicek ke `sfx_cues.json` |
| B1-02 | Goresan panah rencana putus-putus ke Mesir; ambience pindah ke gurun | — |
| B1-03 Écry | Pop-up still; ambience lapangan/kuda | — |
| B1-08, B1-10, B1-12/13 | Pop-up kartu fakta; jarak antar-pop-up ≥15 dtk sesudah B1-12/B1-13 digabung | Tanpa penggabungan, ada 3 pop-up dalam ±25 dtk, melanggar ≤1 per 15 dtk |
| B1-09 Dandolo | Kartu nama: gesek kertas; ambience pelabuhan Venesia | — |
| B1-14 | Goresan rute laut + air | — |
| B1-16 | **Lonceng** pada "the pope forbade" (≥60 dtk dari dentang B1-01) | Cek apakah ini salah satu dari 3 dentang pilot |
| B1-17 Zara jatuh | Dentum rendah saat warna Zara berganti; tanpa ✕ (kota jatuh karena kepungan) | Selaras §13 |
| B1-18 adegan besar | Swell masuk 0,8 dtk + ambience kerumunan/tembok; musik tetap | — |
| B1-19 | Angin halus saat zoom-out ke dunia; musik −3 LU di kalimat ironi "It had not reached Egypt"; lalu jeda pindah 1,2 dtk, musik naik di celah | Bukan hening besar (Blok 1 tidak ada di daftar 5) |

**Hasil:** ±14 SFX dalam 160 dtk (±5,2 per menit), di bawah batas 6. Satu pelanggaran hanya muncul bila kartu B1-12 dan B1-13 tidak digabung. Satu trek BGM Babak I sepanjang blok, tanpa ganti trek. Lonceng berbunyi 2 kali (B1-01, B1-16); B1-16 perlu dicocokkan dengan daftar 3 dentang L25.

---

## 17. Audit ukuran: skill vs render v3, 1280×720 dan ponsel (15 Des)

**Cara membaca:**
- **Status:** ✓ benar · ✗ bentrok · ? belum ada ukuran.
- **Terukur:** tinggi huruf kapital di frame render v3 (FFmpeg + skrip ambang), dalam px @1280×720.
- **Ponsel:**
  - Acuannya ponsel 6,1" landscape, video penuh tinggi layar (±65 mm untuk 720 px, jadi ±0,09 mm/px), dilihat dari 33 cm. Pada jarak itu **1 px kapital ≈ 0,94 arcmin**.
  - Patokan minimum 16 arcmin (±17 px kapital) **belum terverifikasi** (HFES, sumber asli belum kudapat), jadi kolom ini tanda risiko, bukan gate.
  - Ukuran huruf terhadap tinggi frame (contoh: 14,625 px = 2,03%) adalah pembanding lain. Persentase dan px di layar 320 px jangan dicampur.

| Elemen | Skill / v6.5 | Terukur render v3 | Status | Angka untuk 1280×720 | Ponsel (arcmin) | Tanda |
|---|---|---|---|---|---|---|
| Label nama tempat di samping pin | ~~14,625~~ 15 px (Ridho 16 Des; v0.3.38 14,625) | kota ±10–11 px kapital | ✓ sesuai vonis | **14,625 px, terkunci.** Gate hanya untuk label pin, bukan label wilayah atau polity | ±10 → **risiko baca** | [K] |
| Label wilayah (caps) | Polity dinamis: kapital ≥13 px @1080 (= 8,7 @720) | ±13 px kapital | ✓ | Kapital ≥13 px @720; satu label aktif lebih besar, tetangga redup | ±12 → batas | [S, R] |
| Subtitle | 2 baris, 22 px krem, band 97 px; 42 kar/baris; ≤20 kar/dtk | font ±22, kapital ±15; uji Ridho 13,5 kar/dtk | ✓ isi, ? tinggi | Tetap 22 px (Netflix 42 kar & 20 kar/dtk **terverifikasi**). Bila uji ponsel gagal: 26 px (2×26×1,2 = 62 px, masih muat di band 97) | ±14 → batas | [S, standar] |
| Rel: tanggal, nama, kepala, slot aktif | 11–14 px | tanggal ±7–8, nama ±7 kapital, kepala ±8, slot aktif ±9 | ✓ v6.5, ✗ ponsel | Tetap (rel 160 px tidak muat lebih besar). Tanggal yang penting juga muncul di ticker | ±7–9 → **tak terbaca** di ponsel, jadi rel hanya hiasan | [K rel penuh] |
| Label "AI generated imagery" | font 22 px, tinggi tampak ≥14 px (v6.5 `cek_label_ai`) | prolog ±8 px | **✗ gagal gate v6.5 sendiri** | Font 22 px, tinggi tampak ≥14 px | — | [S v6.5] |
| Ticker / judul peristiwa | ? | ±13 px kapital, kiri atas (L18 menyebut kanan atas) | ✗ posisi | Kapital ≥13 px; posisi diputuskan satu (render v3 kiri atas) | ±12 | [R] |
| Caption panel | ? | ±11 px kapital | ? | Kapital ≥11 px, ≤120 karakter, tampil ≥ kar ÷ 17 dtk | ±10 | [U] |
| Panah | Inti taper 5→8 px, kepala 34×28, halo inti+3,2, tinta inti+1,6 | (belum ada panah di v3) | ✓ | Sama | 5 px ≈ 0,45 mm, terlihat | [S] |
| Perisai | ±46×58 px | ±32×38 px | ✗ | Ikut render v3 (32×38) sampai uji ponsel; naikkan ke 46×58 bila logo tak dikenali | 32 px ≈ 2,9 mm | [R > S] |
| Cincin kota aktif | 48–64 px (acuan ±58, diam 3–4 dtk) | — | ✓ | 58 px, maksimal 1 aktif per frame | — | [S] |
| Ikon kota / pin | ikon ≥40 px, pin ≥24 px | — | ✓ | Sama; jarak antartempat <40 px memicu taktis | — | [S] |
| Panel still | **Diputuskan 15 Des: 830×467 kanonik** [DIGANTIKAN 07:03: 640×360, §22.4; DIGANTIKAN lagi: panel dinamis 560×315 posisi per shot menyusut 440×248 hindari subjek keras — 830×467/640×360 bukan kanonik lagi] (map-timeline v0.3.47). Masih tertulis lain: v6.5.json kolase 360×302; map-collage-events K1 "830×467 tidak dipakai lagi" | prolog ~~440×249 @(24,357)~~ **560×315 (Ridho 16 Des)** + bar caption | ✓ keputusan, ✗ sisa teks lain | **830×467** (3/4 tinggi area peta). Panel menutupi 74% lebar peta, jadi lokasi aktif harus di sisa jalur 250 px: panel kiri x 24–854 → penanda kamera ±(979,311), bukan (800,311) | Gambar 553 px lebar, jauh di atas batas | [K] |
| Legenda | 97 px bawah rel (x1120–1280, y623–720) | kiri bawah peta | ✗ (N1) | **Ridho 16 Des: rail kanan, di bawah daftar timeline**, ≤3 baris, kapital ≥11 px, tampil 4–6 dtk | — | [K Ridho 16 Des] |
| Judul tirai | 108 px, tahun 38 px | — | ✓ | Sama | Jauh di atas batas | [S v6.5] |

**Ringkasan §17:**
- Yang paling berisiko di ponsel adalah label pin 15 px (Ridho 16 Des; dulu 14,625, ±10 px kapital), rel (±7–9), dan subtitle (±15).
- Label pin adalah vonis Skipper, jadi dicatat sebagai **risiko keterbacaan, bukan pelanggaran**. Penanganannya: satu label aktif lebih besar, tetangga redup, dan nama penting diulang di subtitle/VO.
- Yang benar-benar gagal aturan sendiri hanya label AI (8 px vs gate 14 px).

## 18. Audit transisi: durasi dan easing

| Transisi | Skill / v6.5 | Status | Durasi | Easing | Tanda |
|---|---|---|---|---|---|
| Pan + zoom biasa | v6.5: 1,6 dtk sine in-out. Skill: zoom smootherstep logaritmik + supersample | ✗ kecil (dua kurva) | **1,6 dtk** | Skala diinterpolasi logaritmik, waktu memakai smootherstep. Pilih satu dan tulis di kedua tempat | [S] |
| Lompat jauh | Lewat Z1,4, 2,0 dtk | ✓ | 2,0 dtk | Sama dengan pan | [S v6.5] |
| Drift kamera | 0,5 %/dtk | ✓ | Sepanjang tahan | Linear | [S] |
| Pindah arc / blok | Kamera bergerak 1,2 dtk sebelum VO (L18), tapi gerak kamera 1,6 dtk | ✗ (kamera masih bergerak 0,4 dtk saat VO mulai) | Mulai **onset − 1,6 dtk**, tiba di onset; wash lama turun dan baru naik bersamaan | Sine in-out | [S, U] |
| Wash menyala | 0,8–1,0 dtk, selesai ≥0,15 dtk sebelum panel | ✓ | 0,8–1,0 dtk | Sine | [S] |
| Still masuk | Onset − 0,20 dtk, crossfade 400 ms (12 frame) | ✓ durasi, ? easing | 400 ms | Usul: opacity ease-out cubic + skala 0,96→1,00 | [S v6.5, U] |
| Still keluar | Crossfade 400 ms | ✓ | 400 ms | Ease-in cubic | [S, U] |
| Ken Burns still | Pan ≤6% / 33 px, skala 1,04–1,10, reframe ×1,4–1,6 sesudah ±12 dtk | ✓ | Sepanjang tampil | Sine in-out | [S v6.5] |
| Fullscreen tumbuh dari pin | ±0,8 dtk tumbuh, kembali ke pin | ? easing | Kamera ke pin 1,6 dtk, lalu tumbuh **0,8 dtk**, keluar 0,6–0,8 dtk | Usul: ease-in-out cubic, berjangkar di pin (skala dari ±24 px) | [R, U] |
| Panah tumbuh | 1,5–3 dtk, selesai ≤ kata pukulan | ? easing | 1,5–3 dtk (pertempuran 1,0–1,5 dtk sebelum blok bergerak) | Usul: ease-out quad pada panjang lintasan; kepala ikut ujung | [S L18, U] |
| Kontak ✕ | Muncul ±0,3 dtk dari kata, tahan ≥2 dtk | ? easing | Masuk 150 ms, tahan ≥2 dtk | Usul: ease-out back ringan (overshoot ≤5%) | [U] |
| Rel bergeser | 44 px per 400 ms | ✓ | 400 ms | Ease-out cubic | [S v6.5] |
| Ganti mode rel | Crossfade 400 ms | ✓ | 400 ms | Linear | [S v6.5] |
| Tirai babak | Latar fade 300 ms; judul fade + naik 22 px 0–0,7 dtk; quote 0,4–0,9; Ken Burns 1,00→1,03 (1,0–3,2); nama fase terbang ke rel ×0,22 dalam 700 ms (3,2–3,9); total 4,0 dtk | ✓ | 4,0 dtk | Judul ease-out, Ken Burns linear | [S v6.5] |
| Panel ck3 mengecil | ±1 dtk | ? easing | 1,0 dtk | Ease-in-out cubic | [S, U] |

## 19. Cara menguji dan menaikkan keyakinan, per usulan

**Cara membaca:**
- Kolom (a) adalah uji yang bisa dijalankan sekarang tanpa render.
- Kolom (b) adalah uji yang perlu render, stem audio, atau orang.
- "Sekarang" adalah keyakinan setelah kalibrasi dengan data uji Ridho 15 Des. "Bila lolos" adalah keyakinan bila ambangnya terpenuhi.

### 19.1 Trigger visual (§13)

| Usulan | Sekarang | (a) Tanpa render: data → ambang lolos | (b) Perlu render: data → ambang lolos | Bila lolos |
|---|---|---|---|---|
| Detik = kata ÷ 2,4 | **85%** ↑ (terukur 2,397 kata/dtk) | — | vo-manifest final → selisih median ≤5% per blok | 95% |
| Taktis/perang = ≥2 baris berurutan (dulu ≥15 dtk) | **70%** ↑ (hanya 6,3% baris ≥15 dtk; aturan lama hampir tak pernah terpicu) | Hitung kampanye yang lolos per blok di naskah → rata-rata ≤1 taktis per blok, setiap taktis ≥30 dtk | Render satu blok → tidak ada label bertabrakan (<40 px) di frame region | 85% |
| Tahan taktis ≥30 dtk | 60% | Median 2 baris = ±19 dtk, jadi ≥30 dtk butuh ±3 baris; hitung berapa taktis yang mencapai 3 baris → ≥70% | Tonton ulang: tidak ada kamera bolak-balik <30 dtk | 75% |
| Kuota gerakan ⌊mnt × 1,5⌋ | 80% (definisi pan dikunci; uji ulang 0,96/mnt, Blok 3 lewat kuota, Blok 4/21 nol) | Hitung gerakan per blok dari plan, dengan definisi sama dengan uji Ridho → semua blok ≤ kuota, episode 59–88 | Retensi YouTube per blok → tidak ada penurunan tajam di blok yang petanya diam ≥60 dtk | 85% |
| Blok ≥60 dtk tanpa still → wajib still | 65% | Sebaran jeda antar-still dari 133 still (rata-rata ±26,7 dtk) → p95 ≤60 dtk, maksimum ≤90 dtk | Retensi di celah terpanjang | 80% |
| ≤1 still per 25 dtk rata-rata blok | 65% (133 still = 1 per 26,7 dtk, lolos tipis) | Hitung per blok → tidak ada blok dengan rata-rata <20 dtk | — | 75% |
| Still 8–16 dtk | 90% [S, R] | Durasi tiap still di plan → 100% di rentang | — | 95% |
| Fullscreen ≤12, ≤1/blok, tak berurutan, 0 di prolog | 60% | Tabel 12 kandidat → semuanya di puncak blok berbeda dan tidak ada dua blok berurutan | Nilai Skipper atas render 2 fullscreen | 80% |
| ✕ tahan ≥2 dtk | 60% | — | Render pertempuran uji (Adrianople) → ✕ tampak ≥2 dtk, tidak di bawah kepala panah | 80% |
| Keterangan jumlah pasukan ≥4 dtk | 60% | Durasi ≥ karakter ÷ 17 kar/dtk (laju anak Netflix, terverifikasi, dipakai karena mata juga membaca peta) → semua keterangan lolos | — | 80% |

### 19.2 SFX/BGM (§15)

| Usulan | Sekarang | (a) Tanpa render | (b) Perlu render/stem | Bila lolos |
|---|---|---|---|---|
| −16 ±0,5 LUFS, TP ≤ −1,0 dBTP | **95%** ↑ (uji Ridho: prolog −16,23 / TP −1,81; Blok 1 −16,44 / TP −1,62; tanpa sunyi digital) | — | Ulang di render final per babak | 98% |
| Seragamkan format audio | 80% (prolog stereo 48 kHz, Blok 1 mono 96 kHz) | ffprobe semua render → satu format: 48 kHz stereo | — | 95% |
| VO ≥15 LU di atas BGM+SFX | 50% | — | Stem VO dan non-VO terpisah, ebur128 short-term 3 dtk → ≥95% jendela ber-VO lolos | 85% |
| SFX di atas kata ≥12 LU di bawah VO | 50% | — | Stem, momentary 400 ms di tiap cue → 100% lolos | 85% |
| BGM saat jeda 8–10 LU di bawah VO referensi | 50% | — | Stem + rasa telinga Skipper di 3 jeda | 75% |
| ≤6 SFX/mnt, ≤1 per 5 dtk | 60% (Blok 1 ±5,2/mnt) | Hitung `sfx_cues.json` per menit → semua menit ≤6 | Skipper menonton Blok 1 dan tidak menandai SFX berlebihan | 80% |
| Tanpa SFX transien ±0,15 dtk dari onset kata pukulan, kecuali SFX itu sendiri penanda kata tersebut (§15.1) | 55% | Timestamp kata (U6) vs `sfx_cues.json` → 0 pelanggaran (0 transien tak-terdeklarasi sebagai penanda di dalam jendela; definisi penanda di video-qa/pencipta-bgm-sfx [usulan uji]) | Dengar 5 baris pukulan | 80% |
| Ganti trek di blok pertama sesudah tirai | **85%** (dikoreksi; v6.5 dan pencipta L344 sepakat) | Grep ketiga sumber → satu rumusan | — | 95% |

### 19.3 Ukuran dan transisi (§17–§18)

| Usulan | Sekarang | (a) Tanpa render | (b) Perlu render | Bila lolos |
|---|---|---|---|---|
| Label pin 14,625 px (vonis) | Tetap dipakai. Keyakinan bahwa ia terbaca di ponsel: **45%** ↓ (2,03% tinggi frame, ±10 arcmin) | — | Uji ponsel: 5 orang, ponsel ±6", 33 cm, baca 10 label acak dari frame Blok 1 → ≥90% benar. Bila gagal, bawa ke Skipper sebagai risiko, jangan diubah sendiri | 85% |
| Subtitle 22 px | 70% isi (13,5 kar/dtk lolos Netflix 20), 55% tinggi | Ambil standar tinggi BBC dari bbc.co.uk langsung (salinan yang kubaca menyebut tinggi baris 7–8%) | Uji ponsel sama → ≥95% kata terbaca | 85% |
| Label AI ≥14 px tampak | 90% (gate v6.5 sendiri) | Ukur frame → ≥14 px | — | 98% |
| Perisai 32×38 | 55% | — | Uji ponsel: logo dikenali ≥80% | 80% |
| Panel 830×467 tidak menutup lokasi aktif | 55% (keputusan sudah ada; geometri belum diuji) | Hitung per shot panel: lokasi aktif di luar kotak panel, di jalur 250 px yang tersisa → 100% | Render 1 panel Blok 1 dengan penanda di (979,311) → lokasi, ✕, dan label aktif terlihat | 85% |
| Durasi dan easing §18 | 55–65% (durasi dari v6.5 tinggi, easing usulan rendah) | Cocokkan v6.5 vs skill → satu nilai per transisi | Render uji 3 varian easing untuk fullscreen dan panah, Skipper memilih; ukur per frame | 85% |

### 19.4 Saran pilot dan saran skill

| Usulan | Sekarang | Uji → ambang lolos | Bila lolos |
|---|---|---|---|
| U1 rentang diam B1-09..13 | 70% | Retensi/tonton Skipper: tidak ada shot >10 dtk tanpa satu perubahan yang bisa disebut | 85% |
| U2 panel tidak menutup label | 85% | Cek frame per panel: 0 label aktif tertutup | 95% |
| U3 kanvas Blok 1 → cat-air v4 | 75% | Frame prolog vs Blok 1 berdampingan, Skipper menilai satu gaya | 90% |
| U4 zoom prolog 2,0–2,35 | 75% | Ukur zoom di plan prolog → semua di rentang | 90% |
| U5 perisai Venesia singa | 90% | Visual cek | 98% |
| U6 subtitle per timestamp kata | 85% | Selisih onset subtitle vs kata ≤2 frame (≤67 ms) di 20 baris acak | 95% |
| U7 cincin dan kamera dulu, panel sesudahnya | 70% | Plan: urutan cincin → kamera → panel di 100% panel | 85% |
| S1–S4, S6 (matriks panah, L18/L26, prolog, rel, legenda) | 85% bahwa perlu (belum diterapkan di e5d2897, lihat review) | Grep pola sisa → 0 teks aktif; lint plan Blok 1 → 0 vonis bentrok | 95% |
| S5 token bukan prajurit | 80% | Grep L29(3) | 90% |
| S7 highlight pindah di dunia | 65% | Render prolog → maks 2 aktif + 2 lampau per frame | 80% |

**Prioritas uji yang paling menaikkan keyakinan dengan biaya kecil:**
1. Sebaran jeda antar-still (tanpa render).
2. Hitung gerakan per blok dengan satu definisi.
3. Stem VO/BGM untuk tiga ambang LU.
4. Uji ponsel 5 orang untuk label, subtitle, dan perisai.

## 20. Kalibrasi sesudah skill 4613692 dan uji ulang Ridho (15 Des, 06:12)

Keputusan baru yang dipakai di seluruh file:
- **Panel still kanonik 830×467.** [DIGANTIKAN 2026-12-15 07:03, keputusan Skipper: 640×360, lihat §22.4; DIGANTIKAN lagi: panel dinamis 560×315 posisi per shot menyusut 440×248 hindari subjek keras — 830×467/640×360 bukan kanonik lagi]
- **Pan dihitung sebagai gerakan.**

Hasil uji Ridho yang dipakai di sini:
- Rumus kata ÷ 2,4 bias 0% (rumus lama +26,3%).
- Pasangan 2 baris: median 29,4 dan 34 dtk.
- Gerakan 0,96/mnt.
- 6 celah still di atas 60 dtk, terpanjang 78,9 dtk.

### 20.1 Celah still >60 dtk [U]

| Langkah | Aturan |
|---|---|
| Isi | Celah ditutup **satu** elemen kecil di tengah celah, tanpa menambah still panel 830×467 dan tanpa memakan kuota 12 fullscreen. Pilihan sesuai isi baris: (a) kolase kecil (kartu kiri atas + tag lokasi + ikon prop, mode kolase map-collage-events K1b); (b) kartu kutipan bersumber (mode `kutipan`, atribusi di layar); (c) kartu nama tokoh bila tokoh berkartu muncul pertama kali di celah itu |
| Letak | Pada baris MANUSIA/MASSAL pertama sesudah detik ke-30 celah. Bila tidak ada, pada baris yang menyebut tempat/objek yang bisa dijadikan ikon prop |
| Ambang lolos | Sesudah diisi, tidak ada jeda antar-elemen visual baru (still, kolase, kartu) >60 dtk. Sasaran p95 ≤45 dtk |
| Daftar baris | Dari uji Ridho 15 Des 06:17, lihat tabel di bawah |

**Usulan pengisi per celah.** Isi baris naskah di blok ini belum kubaca langsung. Aku hanya memegang ringkasan naskah, jadi setiap pengisi perlu dicek cocok dengan kata di barisnya sebelum masuk plan.

| Celah | Panjang | Titik isi | Pengisi | Alasan / sumber | Sisa celah terpanjang (perkiraan) |
|---|---|---|---|---|---|
| B20-09 → B20-16 | 78,9 dtk | Baris di tengah, ±B20-12/13, yang menyebut isi piagam (raja terikat hukum) | (b) **Kartu kutipan klausul Magna Carta** bersumber (mis. klausul 39/40), atribusi di layar. Alternatif bila baris itu adalah penyegelan di Runnymede: **fullscreen Runnymede** (kandidat 12 adegan besar, memakai 1 kuota) | Blok 20 memuat definisi Magna Carta mengikat raja lewat hukum [R MEMORY]. Kartu kutipan surat paus "void forever" [S L27] dipakai bila barisnya sampai ke pembatalan paus | ±40 dtk |
| B8-15 → B8-23 | 76,4 dtk | **B8-16** ("The old ship debt had already been settled in 1203; this was a new bill.") | (a) **Kolase sobekan tagihan baru 50.000 mark** di atas Konstantinopel (ikon prop kertas utang, tag lokasi) | Sudah diusulkan untuk Blok 8 [S L20, saran pilot]; angka 50.000 mark terverifikasi Villehardouin [R MEMORY]. Hati-hati: jangan tulis "PAID" untuk utang lama sebagai pelunasan di 1204, karena utang kapal lama lunas 1203 | ±53 dtk (B8-16 → B8-23); tambah 1 kolase kecil di ±B8-20 bila ingin ≤45 |
| B7-17 → B8-06 | 70,7 dtk | **Batas babak I → II** (B7 = 1199–1203, B8 = 1204–1205) | **Tirai babak II** (4,0 dtk, mosaik dua lapis) sudah wajib ada di sini. Usul: **hitung tirai sebagai elemen visual** dalam pengukuran celah. Bila sesudah dihitung masih ada sisi >60 dtk, tambah kartu nama tokoh pertama di Blok 8 | Tirai di batas babak [S, R]. Kemungkinan celah ini terukur karena tirai tidak dihitung | ±35 dtk tiap sisi bila tirai di tengah |
| B9-05 → B10-04 | 68,8 dtk | **B10-01**, pindah blok di dalam babak II (Georgia → Inggris–Prancis) | (c) **Kartu kembali family** Inggris–Prancis (1,2 dtk, callback "absen ≥1 blok/≥3 mnt") + jeda pindah 1,2 dtk | Callback ada di skill [S map-timeline L11]. Keluarga Inggris–Prancis terakhir tampil di Blok 7 | ±40 dtk |
| B19-15 → B20-03 | 64,3 dtk | **B20-01**, pindah blok di dalam babak IV | (a) **Kolase pembuka Blok 20**: tag lokasi Runnymede + ikon prop segel/piagam. Bila B20 kembali ke family yang absen ≥3 mnt, ganti dengan kartu kembali family | Babak IV = 1212–1215, jadi bukan batas babak dan tanpa tirai | ±35 dtk |
| B5-01 → B5-08 | 62,8 dtk | ±B5-04, kemunculan pertama pemimpin Ghurid atau kota Delhi | (c) **Kartu nama** bila pemimpin Ghurid termasuk 8 tokoh berkartu. Bila tidak, (a) kolase heraldik Ghurid + tag Delhi | Blok 5 Ghurid–India I, 12 baris [R MEMORY] | ±35 dtk |

Ringkasan:
- 6 celah ditutup dengan 5 elemen baru dan 1 tirai yang sudah ada (bila tirai dihitung).
- Fullscreen hanya opsi di B20, dan memakai kuota 12.
- Tambahan SFX paling banyak 5 pop-up, masih di bawah ≤6/mnt karena semuanya berjarak menit.
- Uji: ukur ulang jeda dari plan sesudah diisi. Lolos bila maksimum ≤60 dtk dan p95 ≤45 dtk.

Keyakinan: aturan isi 70%. Titik isi per celah 60%, karena isi baris belum kubaca langsung, kecuali B8-16 dan tirai B7→B8 yang 80%. Uji: retensi di 6 titik itu sesudah terbit, dan Skipper menilai satu celah yang sudah diisi.

### 20.2 Gerakan kamera: 0,96/mnt dan pemerataan [U]

**0,96/mnt sedikit di bawah 1,0.** Dua kalimat skill bertentangan soal batas bawah ini:
- map-timeline L23: "rata-rata 1,0–1,5/menit".
- map-timeline L21: "di bawah 1,0 boleh bila detail terbaca".
- Jadi 0,96 **lolos menurut L21, gagal tipis menurut L23**. Usul: L21 yang dipakai (1,5 = batas atas, 1,0 = sasaran), dan L23 diubah menjadi "sasaran 1,0, batas atas 1,5".

**Pemerataan:**
- **Blok 3:** 4 gerakan vs kuota 1 → buang 2–3. Urutan buang: (1) pan bolak-balik A→B→A; (2) taktis yang ditahan <30 dtk; (3) pan yang bisa diganti highlight pindah di frame region yang lebih lebar (Ollie Bye).
- **Blok 4 dan Blok 21:** 0 gerakan. Tambah 1 gerakan masing-masing, hanya pada baris yang memang membutuhkan detail baru (tempat di luar frame, atau ≥2 tempat <40 px).
- **Catatan:** aturan pembuka blok (§5 butir 1) mewajibkan baris 1 tiap blok berada di region event utama. Blok dengan 0 gerakan berarti framenya mewarisi blok sebelumnya. Itu sah hanya bila region-nya sama. Bila beda, gerakan pembuka wajib ada dan dihitung.
- **Total:** gerakan episode tetap sama (dipindah, bukan ditambah), jadi rata-rata tetap ±0,96/mnt. Bila ingin tepat 1,0, tambah ±2 gerakan di blok yang petanya diam paling lama.

Keyakinan 75%. Uji: hitung ulang per blok, lolos bila semua blok ≤ ⌊mnt × 1,5⌋ dan tidak ada blok ≥2 mnt dengan 0 gerakan.

### 20.3 Definisi pasti "pan halus bila perlu" (302 shot) [U]

| Jenis | Batas | Dihitung? | Ditulis di plan? |
|---|---|---|---|
| **Drift** | Geser ≤5% lebar frame per shot **dan** perubahan skala ≤3%, kecepatan tetap ≤0,5%/dtk (v6.5 `drift_pct_per_dtk`), tanpa ganti titik tengah event | Tidak | Tidak perlu (bawaan renderer) |
| **Pan eksplisit** | Selebihnya: geser >5% lebar frame, skala >3%, atau titik tengah pindah ke tempat lain | **Ya, 1 gerakan** | Wajib: `kamera {zoom, zoom_dari, mulai_s, gerak_durasi_s, easing}` + alasan (tempat apa yang masuk frame) |
| **Frasa "bila perlu"** | Dilarang di plan terkunci. Setiap shot memilih salah satu: `drift` atau `pan` | — | Lint: frasa "bila perlu" / "if needed" di kolom kamera = GAGAL |

Batas 5% sejalan dengan drift 0,5%/dtk × shot rata-rata ±10 dtk. Keyakinan 75%. Uji: lint 302 shot → 0 frasa ambigu; render 1 blok dengan drift 5% → Skipper tidak membaca drift sebagai gerakan.

## 21. Perbaikan terukur atas vonis mata Skipper, render Blok 1 v3 (2026-12-15)

Sumber ukur: `render-blok01-v3-20261215.mp4` (160,4 dtk, 1280×720, 30 fps) dan lembarnya `render-blok01-v3-lembar-20261215.jpg`. Region map dinilai Skipper sudah bagus, jadi tidak disentuh. Semua angka "terukur v3" saya ukur sendiri dari video (selisih frame dan potongan frame), toleransi ±2 px.

### 21.1 Yang terukur di v3 (akar masalah)

| Keluhan Skipper | Yang terukur di v3 | Akar masalah |
|---|---|---|
| Motion | 18 perpindahan kamera ternyata **crossfade 1,2–1,8 dtk antara dua render statis** yang tidak sejajar. Frame tengahnya berisi label ganda (FRANCE/FRANCE, HUNGARY/HUNGARY, HRE/HRE). Dalam 160 dtk tidak ada geseran kamera nyata. | Builder mencampur dua gambar, bukan menggerakkan satu kamera. Ini melanggar map-timeline L114 (pan → zoom berjangkar, affine subpixel). |
| Panel/kartu muncul kasar | **12 kali** still/kartu masuk atau keluar dalam **1 frame (33 ms)**: 7,8 · 19,2 · 35,0 · 60,4 · 66,4 · 76,4 · 87,0 · 97,4 · 111,8 · 126,6 · 138,4 · 154,2 dtk | Melanggar L430: panel masuk crossfade 400 ms, keluar mengecil ±1 dtk lalu memudar |
| Still menutup titik kejadian | Still v3 berukuran **±520×292** di x 24–545, y 104–397, bukan 830×467. B1-01: pin dan tag ROME tertutup (hanya "ME" yang terlihat). | Kamera tidak dibingkai ulang saat panel masuk. Dengan panel kanonik 830×467 (sampai x 854), risikonya lebih besar. |
| Simbol/bendera kurang halus | Perisai muncul ikut crossfade kamera (ada perisai bayangan), tanpa animasi masuk sendiri | Tidak ada kurva masuk/keluar per simbol |
| Font tidak seragam | Ada ±10 gaya teks: label dasar kota serif SC ±17 px (lebih besar dari tag 14,625 px), tag sans bold ±14 px, nama perisai ±12 px (tertutup tag Montferrat), judul kartu 16 px, angka kartu 24 px, isi kartu 18 px, catatan kartu 15 px, caption still 15 px, legenda ±10 px, rel ±9–10 px dengan jarak huruf rusak ("TH E CRU SADE", "gath e rs"). Kota bertag punya **dua label** (dasar serif + tag sans), misalnya VENICE, ZARA, CAIRO. | Tidak ada daftar tipografi tunggal di skill atau builder |
| Font dan border kertas tidak sama | 4 perlakuan berbeda: kartu (krem, garis 2 px cokelat, sudut ±10 px), still (bingkai gelap, caption di pita gelap), legenda (garis 1 px, sudut ±4 px), tag (kertas putih sobek) | Tiap jenis panel punya gaya sendiri |
| Garis titik-titik | Garis rencana B1-02: tebal ±5 px, dash ±20 px, gap ±22 px, merah tua, digambar ±1 dtk (±900 px/dtk) selagi crossfade masih berjalan, tanpa ujung panah, lewat di bawah tag "PLAN: STRIKE EGYPT" | Kecepatan gambar terlalu tinggi, pola tidak satu keluarga dengan garis putus-putus lain (border vasal 1,3 px dash 8 gap 5, L82) |

Keyakinan diagnosis: motion dan pop 90%, sisanya 80%.

### 21.2 Arah keputusan Skipper: still di kiri, titik kejadian digeser ke kanan (pengganti opsi A)

> **Ridho 16 Des: seluruh §21.2 (target marker tetap (979,311), bantalan kertas, rumus offset, ambang x 724–1104) DIGANTIKAN §25.2: slot still dinamis + peta digeser menjauh dari still (render lebih lebar, bukan bantalan kertas). Teks di bawah dipertahankan sebagai riwayat.**

**Hitungan untuk shot dunia ber-panel di Konstantinopel** (area peta 1120 px, base 3840 px, Konstantinopel base x 2190):

| Zoom | Skala (px layar per px base) | x Konstantinopel saat kamera dijepit ke tepi barat | Tepi kiri kamera yang dibutuhkan agar marker di x 979 |
|---|---|---|---|
| 0,989 (Z1 plan) | 0,2884 | 638 | −1.204 px base (347 px layar di luar base) |
| 1,1 (opsi A) | 0,3208 | 703 | −862 px base (276 px layar di luar base) |

Tanpa bantalan, titik tidak pernah bisa sampai x 979, berapa pun zoom dunianya. Usulan saya: **tambah bantalan kertas di luar base, bukan zoom dan bukan mengecilkan panel.**
- Peta v4 memakai laut = kertas tanpa warna dan tanpa garis tepi glob (L12/L38), jadi area di luar base cukup diisi warna dasar kertas (238,229,208) dengan tekstur kertas yang sama. Hasilnya tidak terbaca sebagai peta robek.
- Bantalan ≥1.250 px base di barat dan di timur. Area bantalan yang tampak di layar (x 0–347) sebagian di belakang panel (x 24–664, y 132–492; panel 640×360 sejak §22.4). Yang terlihat (strip x 0–24, pita y <132 / y >492) wajib kertas (238,229,208), bukan abu.
- Zoom 1,1 dari opsi A jadi tidak perlu. Shot kembali ke zoom plan 0,989. Ini mencabut pengecualian yang disetujui Skipper 2026-12-10 20:58, jadi perlu persetujuannya.

**Rumus umum, berlaku di semua level** (pengganti rumus jepit L448 yang hanya menangani tepi timur):
- Target layar saat panel tampil: x_t = 979, y_t = 311.
- Tepi kiri kamera dalam px base: L = x_node − x_t / s. Tepi atas dihitung dengan cara yang sama untuk y.
- Bantalan yang dibutuhkan: P_barat = max(0, −L), P_timur = max(0, L + 1120/s − 3840). Builder menghitung keduanya per shot ber-panel. **GAGAL** bila kanvas tidak punya bantalan sebesar itu.
- Kalau bantalan cukup, marker selalu tepat di 979. Rumus lama x_marker = max(979, …) hanya dipakai sebagai cadangan, ditambah batas barat min(…, (x_node + P_barat)·s).

**Ambang marker dan tag di jalur kanan panel:**
- Marker ≥60 px dari tepi panel: x ≥724 (panel 640×360, tepi kanan x 664; dulu ≥914 untuk 830×467). Di 979 jaraknya 315 px, lolos.
- Ruang tag di kanan pin = 1104 − (979 + 10) = 115 px. Tag 14,625 px kira-kira 8,6 px per huruf + 26 px bantalan (diukur dari tag MONTFERRAT v3). CONSTANTINOPLE (14 huruf) ≈146 px, tidak muat di kanan.
- Aturan tag: lebar ≤115 px → di kanan pin. Lebih lebar → di atas pin, digeser mendatar supaya tetap di x 724–1104, dengan garis penuntun. Lebar tag maksimum 190 px.
- Semua titik aktif yang disebut di baris itu (pin + kotak tag) harus jatuh di x 724–1104, y 24–607. Titik lain yang tidak disebut boleh tertutup panel.

**Urutan transisi saat panel masuk:**
1. Kamera bergeser lebih dulu. Durasi D = clamp(0,8; jarak/450; 1,6) dtk, easing sine in-out, kecepatan puncak ≤700 px/dtk layar.
2. Panel masuk 0,4 dtk (L430): opacity 0→1, geser x −24→0 px, skala 0,97→1,00, ease-out cubic. Panel mulai di onset − 0,20 dtk (L430) sehingga mendarat bersamaan dengan kamera. Artinya kamera mulai di onset + 0,20 − D dtk, biasanya masih di dalam jeda antar-baris 1,2 dtk.
3. Keluar: ikuti L430, yaitu panel mengecil 1→0,90 selama 1,0 dtk dan memudar di 0,4 dtk terakhir. Kamera kembali 1,0 dtk sine (L448) dan mulai bersamaan, hanya bila baris berikutnya butuh posisi lain.

Keyakinan: rumus offset 85%; bantalan kertas tak terbaca sebagai sambungan 75%; durasi 65%.
Uji:
- Render B1-01 (Roma) dan satu shot dunia Konstantinopel ber-panel.
- Ukur marker di x 979±4 dan kotak tag di x 724–1104.
- Pastikan tidak ada tepi base yang tampak.
- Skipper menilai dari ponsel.

### 21.3 Motion

| Butir | Angka usulan | Gate / cara uji |
|---|---|---|
| Gerak kamera | Satu kanvas, transformasi affine float per frame (L114). Crossfade antar-dua-render untuk geseran **dilarang**. | Pop counter + uji label ganda di bawah |
| Pan | ~~Durasi = clamp(0,8; jarak layar/450; 2,0) dtk, sine in-out, puncak ≤700 px/dtk~~ **Ridho 16 Des: pan ≤10% lebar layar per detik (±112 px/dtk @1120), sine in-out; durasi = max(1,0; π/2 × jarak / 112) dtk** | Builder mencatat kunci kamera. GAGAL bila puncak >10% lebar layar/dtk |
| Zoom | ~~Laju log ≤0,8 ln/dtk~~ **Ridho 16 Des: laju log ≤0,15/dtk** (puncak, sine in-out; ×2 zoom paling cepat ±4,6 dtk), smootherstep (L114) | Sama, dari kunci kamera |
| Crossfade antar-level (L114) | Hanya saat kedua level sudah sejajar pada transformasi yang sama (meleset ≤2 px), 0,4 dtk, di tengah zoom. Label level lama pudar 0,2 dtk dulu, label level baru masuk 0,2 dtk sesudahnya, tanpa tumpang | Log label builder: setiap nama tempat punya ≤1 label tampak (alpha >0,1) per frame. v3: banyak yang ganda |
| Muncul/hilang elemen | Setiap elemen masuk atau keluar ≥0,25 dtk (≥8 frame) | **Pop counter:** selisih rata-rata absolut frame berurutan di area peta (gray 0–255) >12 = GAGAL. v3: 12 kali, target 0 |

Keyakinan: diagnosis 90%, angka 65%. Uji: render ulang B1-01–B1-04, jalankan pop counter dan log label, Skipper menilai.

### 21.4 Garis putus-putus: satu keluarga

| Jenis | Tebal @1280 | Dash / gap | Warna | Cara gambar |
|---|---|---|---|---|
| Rute rencana (B1-02) | 4 px + halo kertas 1 px alpha 60% | 14 / 10 px, ujung bulat | Warna pihak digelapkan 35% (salib ±(140,40,40)), alpha 85% | Kecepatan tetap 300–400 px/dtk, 15% akhir ease-out; durasi 0,8–2,5 dtk; mulai **sesudah** kamera mendarat +0,1 dtk; ujung panah chevron terbuka 14 px; berhenti 6 px sebelum cincin tujuan; tidak lewat di bawah tag (tag digeser) |
| Garis penuntun tag | 1,5 px | 4 / 3 px | Tinta (60,50,40) alpha 70% | Menyentuh tepi titik dan tepi tag (L161), panjang ≤40 px |
| Border vasal (L82) | 1,3 px | 8 / 5 px | Tetap | Tetap |

Aturan bersama: rasio dash:gap ±1,4:1, pola dikunci di ruang peta (tidak merayap saat kamera bergerak), anti-alias supersample 4×.
Keyakinan 55%. Uji: render dua varian B1-02 (14/10 vs 20/22) dan tunjukkan ke Skipper di ponsel. Varian yang dipilih jadi angka.

### 21.5 Tipografi tunggal

Dua keluarga saja: **Alegreya SC** untuk semua teks di atas peta, **Alegreya Sans** untuk semua teks di atas kertas atau UI (font dari `peta/fonts/`).

| Peran | Font | Ukuran @1280 | Catatan |
|---|---|---|---|
| Nama region | Alegreya SC Bold, tracking +8% | 26 px | Sesuai L211 (≥26 px) |
| Label kota dan tag lokasi | Alegreya SC Bold, warna pihak | 15 px (Ridho 16 Des) | Satu label per kota. Bila kota punya tag, label dasarnya disembunyikan atau ditutup tag persis. Label dasar 17 px di v3 diturunkan ke 14,625 px. |
| Nama perisai/tokoh | Alegreya SC Regular | 14,625 px | Tidak boleh tertutup tag (v3: "Boniface" 12 px tertutup) |
| Judul kartu / caption still | Alegreya Sans Bold | 18 px | |
| Angka besar kartu | Alegreya Sans Bold, merah pihak | 26 px | |
| Isi kartu | Alegreya Sans Regular | 18 px | |
| Catatan kecil, legenda | Alegreya Sans Regular | 15 px (Ridho 16 Des) | Lantai semua teks 14 px |
| Label "AI generated" | Alegreya Sans Regular | 22 px (tinggi tampak ≥14 px) | Koreksi 2026-12-15: ikut map-timeline L10/L143, bukan 14,625 px |
| Kartu judul fase dan rel | Ikut aturan masing-masing (map-timeline L150, v6.5) | — | Dikecualikan dari gate font tunggal |
| Badge tahun | Alegreya Sans Bold | 18 px | |
| Rel dan subtitle | Ikut v6.5 | — | Jarak huruf rel harus diperbaiki (kerning rusak di v3) |

Gate: renderer mencatat (keluarga, ukuran) setiap objek teks. GAGAL bila ada pasangan di luar daftar ini, atau ada nama tempat dengan 2 label tampak.
Keyakinan 60%. Uji: lembar tipografi 1 frame dengan semua peran, dinilai Skipper di ponsel 320 px.

### 21.6 Border kertas: satu gaya

| Unsur | Spesifikasi |
|---|---|
| Kertas semua panel (still, kartu fakta, legenda, tag, caption) | Isi (242,231,197) bertekstur kertas; **tepi sobek §22.3, tanpa garis tepi dan tanpa sudut** (garis 2 px (92,74,52) dan sudut 6 px DIHAPUS 2026-12-15 07:03, keputusan Skipper kertas A); bayangan offset (0,3) blur 8 alpha 35% |
| Still | Gambar diberi pinggir kertas (mat) 10 px. Caption pindah ke strip kertas bawah, 18 px tinta gelap (bukan pita gelap). Label "AI generated" tetap di dalam gambar. |
| Tag lokasi | Tepi sobek tetap (identitas kolase), tapi warna kertas dan bayangan sama dengan panel (bukan putih polos) |
| Badge tahun dan rel | Tidak diubah (UI, bukan kertas) |

Gate: semua panel memakai satu konstanta gaya di builder. Uji piksel di 5 frame: warna garis ΔE ≤3, tebal 2±0,5 px.
Keyakinan 60%. Uji: render B1-03, B1-08 dan B1-09 berdampingan, lalu Skipper menilai.

### 21.7 Transisi simbol, perisai dan bendera

| Kejadian | Kurva |
|---|---|
| Simbol masuk | Opacity 0→1 + skala 0,6→1,0 dengan lewatan 1,08 (ease-out-back), 0,35 dtk. Beberapa simbol berselang 0,08 dtk. Mulai sesudah kamera mendarat +0,1 dtk, tidak pernah selama crossfade level. |
| Simbol keluar | Opacity 1→0 + skala 1→0,85, ease-in, 0,25 dtk |
| Ganti pihak (perisai/bendera, misalnya Zara Hungaria → Venesia) | Crossfade di tempat 0,5 dtk sine, posisi dan ukuran sama (geser ≤1 px). Wash berubah 1,0 dtk dan mulai bersamaan. |
| Cincin denyut | Tetap seperti aturan lama |

Gate:
- Opacity setiap simbol berubah ≤0,15 per frame (≥7 frame).
- Lompatan posisi >2 px dalam 1 frame = GAGAL.
- Tidak ada simbol tampak dua kali dalam satu frame.

Keyakinan 65%. Uji: render B1-11 (Champagne padam, Montferrat menyala) dan B1-17 (Zara ganti pihak), lalu Skipper menilai.

### 21.8 Lokasi yang perlu diubah (repo tidak saya ubah)

- **map-timeline:**
  - L448: rumus jepit diganti rumus bantalan §21.2.
  - L430: tetap, tapi builder v3 belum mengikutinya.
  - L114: tambah syarat sejajar + urutan label.
  - L211 / bagian tipografi: tabel §21.5.
  - L82: masuk keluarga garis §21.4.
- **map-collage-events:**
  - L192–193 (opsi A zoom 1,1) diganti bantalan kertas. Perlu persetujuan Skipper.
  - K1: gaya kertas §21.6.
- **video-qa:** tambah gate pop counter, label ganda, daftar font, konstanta border, laju kamera.
- **v6.5.json** (salinan konteks saya): masih `panel_marker_xy [800,311]` dan rumus `max(800, …)`. Perlu jadi 979 + rumus bantalan.
- **Builder** (nama dari skill, tidak bisa saya buka):
  - `anim_3menit.py`: `Z1_PANEL_ZOOM`/`PANEL_BEBAS_PX` (:148–154), `_jepit_tepi` + `_pusat_dunia_berpanel` (:600–615), `build_camera_keys`.
  - Renderer episode v3: crossfade geseran, masuk/keluar panel, label ganda.

## 22. Menyatukan peta dasar, kartu fakta kertas sobek, dan still yang terlalu besar (vonis Skipper atas set image b4510f2, 2026-12-15)

Repo skill tidak diubah. Angka di bawah adalah usulan; yang bertabrakan dengan keputusan terkunci ditulis sebagai pilihan untuk Skipper.

### 22.1 Yang terukur sekarang (set b4510f2)

Ukuran ketajaman relief = simpangan baku (luminans − blur Gauss σ 3 px), diukur di petak darat tanpa label, sesudah frame diperkecil ke lebar 512 px.

| Level | Relief sekarang | Vonis Skipper |
|---|---|---|
| World (01) | 8,9 | Biarkan |
| Region (04, 06) | 2,8–5,1 | Suka pewarnaan wilayah, terrain kurang tajam |
| Taktis (03) | Datar, didominasi arsir; kertas abu | Tidak suka sama sekali |
| Perang (02) | 18,4–22,1 | Suka tekstur terrain topo |

Still di panel 830×467 menutup **55,6%** area peta 1120×623.

### 22.2 Satu sistem peta dasar untuk semua level

Urutan lapisan sama di semua level; yang berubah hanya kekuatan relief dan opasitas wash.

1. **Kertas:** (238,229,208) dengan butir kertas σ 3/255. Tidak ada kertas abu.
2. **Relief:** satu DEM, satu arah cahaya: azimut 315°, ketinggian 45°, blend multiply. Relief dirender pada ukuran piksel akhir, tidak diperbesar dari bitmap kecil. Resolusi DEM paling kasar 2 piksel layar per sel pada zoom akhir (region ±1 km/piksel → DEM ≤2 km; perang → SRTM 90 m). Penajaman unsharp radius 1,0 px, jumlah 50%.
3. **Wash politik:** palet region yang disukai Skipper, blend multiply.
4. **Garis batas, arsir sengketa, label, simbol:** tetap mengikuti §17 dan §21.

| Level | Target relief (ukuran 22.1) | Opasitas wash | Catatan |
|---|---|---|---|
| World | 8–10 (tetap) | tetap | Tidak disentuh |
| Region | **10–14** (sekarang 3–5) | 0,40 | Wash dipertahankan, relief dinaikkan |
| Taktis | 14–18 | 0,30 | Tidak lagi gaya sendiri: pakai relief perang + wash region |
| Perang | 18–22 (tetap) | 0,20 | Topo dominan, warna pihak tetap terbaca |

**Relief bertingkat: DIKUNCI (keputusan Skipper, dilaporkan Ridho 2026-12-15 07:03).**

Gate:
- Relief tiap level masuk rentangnya.
- Warna polity yang sama antar-level berbeda ΔE ≤6.
- Kertas rata-rata ΔE ≤6 dari (238,229,208).
- Arsir hanya sengketa: garis 1,5 px, jarak 10 px, 45°, opasitas 0,35.

**Taktis: DIKUNCI A (Ridho, 2026-12-15 06:59).** Taktis memakai relief perang 14–18 + wash region 30%; gaya taktis lama (kertas abu, arsir dominan) dibuang. Level taktis tetap ada sebagai jembatan zoom region → perang. Opsi B (hapus taktis) ditolak.

Keyakinan 70%. Uji: render ulang image 03 dan 04 dengan sistem ini, ukur relief, lalu Skipper menilai bersama image 02.

### 22.3 Kartu fakta bermodel kertas sobek

Sekarang kartu fakta (B1-08, B1-10, B1-12, B1-13 di lembar v4) berbentuk persegi rata tanpa tepi sobek.

| Unsur | Angka |
|---|---|
| Tepi sobek | Keempat sisi; simpangan tepi 3–6 px; dua lapis noise: gelombang 24 px + detail 6 px; sudut sedikit gempil |
| Serat tepi | Pinggiran terang 2–3 px (250,244,228), opasitas 60% |
| Isi | (242,231,197) + butir kertas σ 4/255 |
| Bayangan | Sama dengan §21.6: offset (0,3), blur 8, alpha 35% |
| Kemiringan | −1,5° sampai +1,5° per kartu, seed tetap; diam selama dibaca |
| Aksen (opsional) | Satu potong selotip 60×18 px di tepi atas, opasitas 85% |
| Teks | Tetap §21.5: judul Alegreya Sans Bold 18 px, angka 26 px merah pihak, isi 18 px |

Gate: keliling tepi ÷ keliling persegi ≥1,08; simpangan baku tepi 1,5–3 px; warna isi rata-rata ΔE ≤3 dari (242,231,197).

**Kertas: DIKUNCI A (keputusan Skipper, dilaporkan Ridho 2026-12-15 07:03).** Semua kertas UI (kartu fakta, legenda, tag, caption still, mat still 10 px) memakai tepi sobek di atas, tanpa garis tepi 2 px dan tanpa sudut 6 px. §21.6 sudah diubah. Opsi B ditolak.
Gate tambahan: tidak ada garis tepi gelap lurus ≥20 px di tepi kertas mana pun.

Keyakinan 65%. Uji: render B1-10 dan B1-12 dalam dua versi, lalu Skipper memilih.

### 22.4 Still terlalu menutupi peta

> **Ridho 16 Des: posisi dan marker tetap (979,311) di bagian ini digantikan §25.2 (slot dinamis); ukuran 560×315 tetap. Prolog: 560×315 (lihat butir terakhir).**

~~**Still: DIKUNCI A, panel 640×360 (keputusan Skipper, dilaporkan Ridho 2026-12-15 07:03).** Menggantikan 830×467.~~ **DIGANTIKAN 2026-12-15 07:28:** still kiri bawah 560×315 (opsi C §23.8), dipakai Ridho di set v7; README v7 menyebutnya keputusan Skipper. Lihat §24.8. Posisi kiri-bawah itu sendiri DIGANTIKAN panel dinamis 560×315 posisi per shot menyusut 440×248 hindari subjek keras.
- Posisi: kiri, x 24–664, y 132–492 (tengah vertikal area peta, pusat y 312).
- Area tertutup: gambar 33,0% area peta (gate gambar ≤33,5%, kotak luar ≤38%).
- Marker tetap (979,311); rentang marker dan tag sah x 724–1104 (≥60 px dari tepi kanan panel 664).
- Mat kertas sobek 10 px dan caption strip kertas di bawah ikut ukuran ini (total tampak ±660×400 dengan mat + strip). Gate area: gambar 640×360 ≤33,5% area peta; kotak luar termasuk mat dan strip ≤38% (koreksi 07:20: angka ≤33,5% untuk kotak luar keliru, karena 660×400 sendiri sudah 37,8%).
- Rumus bantalan §21.2 tidak berubah karena target marker tetap 979.
- ~~Prolog 440×249 @(24,357) tetap seperti keputusan lama.~~ **Ridho 16 Des: still prolog 560×315 (engine prolog `engine-prolog-v1`).**

Pilihan yang dulu diajukan (B dan C ditolak):

| Pilihan | Ukuran panel | Area peta tertutup | Marker sah | Bentrok |
|---|---|---|---|---|
| A (saran saya) | 640×360 | 33,0% | x 724–1104 | Mengubah ukuran panel terkunci |
| B | 720×405 | 41,8% | x 804–1104 | Mengubah ukuran panel terkunci |
| C | 830×467 masuk, lalu mengecil ke 480×270 sesudah 3 dtk (mengecil 0,8 dtk, ease-in-out) | 55,6% → 18,6% | x 914–1104 lalu x 564–1104 | Ukuran awal tetap; menambah satu gerak |

Gate untuk pilihan mana pun:
- Area still ≤ batas pilihan.
- Tidak ada pin, tag, atau label kota aktif di bawah still (0 tumpang).
- Jarak marker dari tepi kanan still ≥60 px.
- Legenda tidak menindih still (0 px tumpang). Di image 05 sekarang menindih 27 px.

Keyakinan 70% bahwa A menghilangkan keluhan "still menutupi sebagian besar peta". Uji: render ulang B1-01 dengan panel 640×360, ukur area dan jarak marker, lalu Skipper menilai.

## 23. Saran terukur atas 11 pin Skipper, set v5 (2026-12-15 07:21)

Repo skill tidak diubah. Tidak ada file anotasi pin di repo (commit terakhir masih 3ae25c5) atau di unggahan, jadi letak tiap pin **saya tebak** dari temuan review v5. Yang perlu Ridho kirim untuk memastikan: tangkapan layar pin Skipper, atau daftar "pin → nomor image + kira-kira letaknya".

| Pin | Kata Skipper | Tebakan letak | Yakin tebakan |
|---|---|---|---|
| 1 | legenda menumpuk | 02 dan 03: legenda sobek baru di atas legenda lama | 90% |
| 2 | masih tanda garis | 02 dan 03: kartu judul "Mar 1204", kotak skala, bingkai peta masih bergaris | 60% |
| 3 | turunkan opacity map | Wash wilayah region (06, 07: Hungary merah pekat) | 55% |
| 4 | map tidak tajam | Region 04/06/07: relief 2,9–5,2 dan gambar dasar lembut | 80% |
| 5 | bertumpuk | Label: 04 ANTIOCH/ALEPPO/JERUSALEM, 05 PARIS/ROUEN, 08 tag CONSTANTINOPLE | 70% |
| 6 | garis border tidak detail | Batas wilayah berundak/kasar di region (07 Hungary–Bosnia) | 65% |
| 7 | tertumpuk | 02/03: legenda memotong "Roger de Lacy" dan Caen | 60% |
| 8 | bukan perjalanan, tidak perlu panah | 05 (B1-01): garis putus-putus berpanah Roma–Paris | 85% |
| 9 | still better di bawah | 05: still di kiri atas | 85% |
| 10 | bagian peta hilang | 05 (x 0–420) dan 08 (x 0–348): kertas kosong di luar tepi peta | 85% |
| 11 | dobel | 06 GENOA, 04 JERUSALEM, 07 HUNGARY (tag + nama perisai) | 75% |

### 23.1 Pin 1 dan 7 — legenda menumpuk / tertumpuk
- Satu legenda per frame. Legenda lama dihapus, bukan ditimpa.
- ~~Legenda di kiri bawah: x 24–344, y ≤607, maksimal 3 baris, tinggi ≤110 px.~~ **Ridho 16 Des: legenda di rail kanan (x 1124–1276) di bawah daftar timeline, maksimal 3 baris.**
- Gate: 0 piksel legenda menindih label, pin, tag atau still (kotak dilebarkan 8 px); 0 legenda kedua.

### 23.2 Pin 2 — masih tanda garis
- Kartu judul, kotak skala dan bingkai peta di level taktis dan perang ikut §22.3 (tepi sobek, tanpa garis).
- Garis yang boleh hanya garis peta: batas wilayah, rute, sungai, jalan, skala.
- Gate: 0 garis tepi gelap lurus ≥20 px di kertas UI mana pun.
- Bila maksud Skipper adalah garis rute putus-putus, ikuti pin 8.

### 23.3 Pin 3 — turunkan opacity map (mengubah §22.2)

| Level | Wash §22.2 | Usulan |
|---|---|---|
| Region | 0,40 | 0,28 |
| Taktis | 0,30 | 0,22 |
| Perang | 0,20 | 0,15 |

Uji: saturasi rata-rata (HSV) wilayah Hungary di image 07 turun dari angka sekarang menjadi ≤70% darinya; label region tetap kontras ≥4,5:1. Bila maksud Skipper adalah seluruh peta diredupkan di belakang still/kartu, alternatifnya peta di luar panel diredupkan 15% (tinta kertas di atas peta, opasitas 0,15) selama panel tampil.

### 23.4 Pin 4 — map tidak tajam
- Relief region 10–14 (§22.2). Sekarang 2,9–5,2.
- Gambar dasar dirender pada ukuran akhir 1280×720, tidak diperbesar dari bitmap kecil. Uji ketajaman: rata-rata |gradien horizontal| luminans di petak darat (pada lebar penuh 1280) ≥6; tepi pantai lebar transisi ≤2 px.
- JPEG sampel review kualitas ≥92, atau PNG.

### 23.5 Pin 5 — bertumpuk
- Kotak label, tag, pin dan perisai dilebarkan 6 px; 0 tumpang antar-kotak.
- Urutan mengalah: tag aktif > pin > nama perisai > label kota dasar > nama region. Yang kalah digeser 8 arah maks 0,5× tinggi huruf, kalau tetap tumpang disembunyikan.
- Tag lebih lebar 115 px naik ke atas pin (§21.2); tidak boleh menyentuh rel (x ≤1104).

### 23.6 Pin 6 — garis border tidak detail
- Sumber batas vektor, disederhanakan dengan toleransi ≤0,5 px pada zoom akhir; tidak dari raster ber-undak.
- Garis batas 1,3 px antialias, warna wash pihak 60% lebih gelap; batas vasal 1,3 px putus 8/5 (§21.4).
- Gate: 0 ruas lurus mendatar/tegak ≥6 px di sepanjang batas (tanda undak raster); jarak titik ≤4 px layar.

### 23.7 Pin 8 — bukan perjalanan, tidak perlu panah
Aturan panah ditambah:
- Garis rute dan panah hanya muncul bila baris VO menyebut gerak (march, sail, travel, flee, send, ride, crossing, dan sejenisnya) dan kedua ujungnya disebut atau jelas dari narasi.
- Seruan, utusan, perintah atau pengaruh (B1-01 "Innocent called") tidak memakai panah.
- Gate: tiap panah tercatat dengan baris VO dan kata geraknya; 0 panah tanpa kata gerak.

### 23.8 Pin 9 — still di bawah (bentrok dengan keputusan terkunci) — DIPILIH: C (lihat §24.8)

Bentrok: §22.4 mengunci still 640×360 di kiri x 24–664, y 132–492, marker (979,311). Pilihan untuk Skipper:

| Pilihan | Posisi still 640×360 | Marker target | Marker sah | Area tertutup | Bentrok |
|---|---|---|---|---|---|
| A | Kiri bawah: x 24–664, y 247–607 | (979,311) tetap | x 724–1104, y 24–607; atau di atas still x 24–664, y 24–187 | 33,0% | Hanya posisi vertikal berubah |
| B | Tengah bawah: x 240–880, y 247–607 | (560,150) | y 24–187, x 24–1104; atau x 940–1104 | 33,0% | Marker pindah dari 979,311; rumus bantalan dihitung ulang dengan y_t = 150 |
| C | Kiri bawah, lebih kecil 560×315: x 24–584, y 292–607 | (979,311) tetap | x 644–1104 | 25,3% | Ukuran 640×360 berubah |

Saran saya A, karena marker dan rumus bantalan tidak berubah, dan still turun ke bawah sesuai pin. Gate untuk pilihan mana pun: 0 tumpang dengan legenda (legenda pindah ke kanan bawah x 760–1104 bila still di kiri bawah), jarak marker ke tepi still ≥60 px.

### 23.9 Pin 10 — bagian peta hilang
- Bantalan bukan kertas polos: peta dasar (relief, garis pantai, wash) diperpanjang ≥1.250 px base ke barat dan timur, dari DEM dan garis pantai yang sama.
- Gate: area kertas polos tanpa peta yang tampak di luar panel ≤1% area peta (sekarang 05 ±10%, 08 ±31%); tidak ada garis sambungan lurus (lompatan luminans >12 di satu kolom/baris sepanjang ≥100 px).

### 23.10 Pin 11 — dobel
- Satu nama per tempat per frame, termasuk nama region yang sama dengan nama kota (GENOA, JERUSALEM): bila tag kota tampil, nama region yang sama disembunyikan.
- Nama perisai tidak mengulang tag tempat (HUNGARY tag + "Hungary" perisai → perisai memakai nama penguasa, mis. "Emeric", atau tanpa nama).
- Gate: 0 string sama (abaikan huruf besar/kecil) dua kali dalam satu frame.

Keyakinan angka: 70%. Keyakinan pemetaan pin ke image: lihat tabel di atas.

## 24. Pipeline peta dasar berlapis: akar masalah 7 pin Skipper set v6 (2026-12-15 07:27)

### 24.1 Akar masalah (dicek terhadap v6 dan skill)
Dugaan "peta dasar raster jadi" benar untuk label, ikon dan relief. Pemetaannya:
- **Label bawaan:** skill K19 mencatat "ATLANTIC" dan mawar kompas ter-bake di `base4k.png` / `peta-dunia-1204-plain-v4.png`; `ambil_aset.sh` meminta base map "disediakan sendiri"; `deteksi_label.py` ada untuk mencari teks yang ter-burn. Di v6 label bawaan dihapus manual dengan tambalan blur (pin 1).
- **Tidak tajam:** relief world/region dari SR_50M (raster hillshade jadi, ±30 px/derajat). Frame region butuh 60 px/derajat (04, Mediterania timur) sampai ±110 px/derajat (06, Adriatik), jadi relief diperbesar 2–3,7×. Terukur: memperkecil 04–08 2× hanya mengubah 1,1–1,7 level abu, padahal 02/03 berubah 8,4–12,4. Artinya detail asli 04–08 setara ≤½ resolusi frame (pin 4).
- **Beda DEM per level:** world/region SR_50M, region terkunci "relief RUG", taktis/perang DEM terrarium. Tiap renderer membawa bahasa relief sendiri (pin 4).
- **Kesan 3D:** unsharp + edge enhance v6 menajamkan bayangan relief. Piksel darat gelap (L <155) di 02: 20,8% v5 → 23,8% v6 (pin 6).
- **Border kasar:** border diraster lalu di-edge-enhance, bukan vektor di ukuran akhir (pin 5).
- **Ikon pohon/rawa:** glyph dari v0.3.21 (hutan Lyons, rawa) digambar di peta dasar perang (pin 3).
- **Sobekan map:** kertas sobek legenda/still ditempel sebagai potongan di atas peta, menyisakan sobekan dan teks lama terpotong (pin 2).
Keyakinan: 85%.

### 24.2 Urutan lapisan (wajib, satu renderer untuk region, taktis, perang)
1. Kertas (238,229,208) + tekstur.
2. Wash darat dan wilayah (§22.2, wash §23.3).
3. Hillshade dari DEM (24.3).
4. Garis pantai dan sungai vektor.
5. Border vektor (24.4).
6. Simbol event (kastel, perisai, ✕, blok di perang).
7. Label (24.5).
8. UI kertas sobek (24.6).
Lapisan 1–5 diekspor terpisah sebagai `base_only` per shot, untuk gate. Dilarang: postprocess pada frame gabungan (blur, unsharp, edge enhance, tempel potongan).

### 24.3 DEM dan hillshade
| Level | Kerapatan frame (terukur v6) | Minimum DEM (≥1,5× frame) | Sumber yang memenuhi |
|---|---|---|---|
| World | – | tanpa DEM | Cat-air v4 tetap; tidak ikut aturan DEM (koreksi Ridho 07:32: berbeda tidak apa) |
| Region | 60–110 px/° | 165 px/° | Copernicus GLO-30, diperkecil rata-rata area ke skala piksel |
| Taktis | ±230 px/° | 350 px/° | Copernicus GLO-30, diperkecil |
| Perang | ±1.170 px/° (skala 10 km ≈ 160 px) | 1.750 px/° | Copernicus GLO-30 (3.600 px/°) |

- **Satu DEM: Copernicus GLO-30** untuk region, taktis, perang (koreksi Ridho 2026-12-15 07:32), diresample per level saat render; parameter sama: azimut 315°, ketinggian 45°, multiply. World cat-air v4 tanpa DEM.
- **Render di ukuran akhir:** DEM diproyeksikan ke grid piksel kanvas level (meter, bukan derajat), dengan kerapatan ≥ zoom kamera maksimum di level itu. Hillshade dihitung di grid itu. Hillshade raster tidak pernah diperbesar (faktor ≤1,0×).
- **Batas eksagerasi vertikal (anti-3D):** region 2,5–4; taktis 1,5–2,5; perang 1,0–1,5.
- **Gate anti-3D:**
  - relief §22.1 di rentang levelnya (batas atas keras);
  - piksel darat dengan L <0,65 × L kertas (±155) ≤8% darat (v6: 02 23,8%, 03 33,8%);
  - tanpa bayangan jatuh, ambient occlusion, bevel atau drop shadow pada mask darat;
  - unsharp/edge enhance/clarity = 0.
- **Gate resolusi:** high-pass 1 px (frame − blur 2×) ≥5 level abu di darat; memperkecil 2× harus mengubah ≥5 level abu. Bila tidak, peta diperbesar = GAGAL.

### 24.4 Border dan pantai dari vektor
- Poligon wilayah bersumber (Cliopatria, poligon §23.6), dipotong garis pantai yang resolusinya sesuai level: Natural Earth 10m untuk region; GSHHG high untuk taktis dan perang.
- Disederhanakan dengan toleransi ≤0,5 px pada skala tampil, lalu dihaluskan (Chaikin 2 iterasi) dan dirender antialias di ukuran akhir. Tebal 1,5 px region, 2 px taktis/perang.
- Gate: 0 lintasan ortogonal ≥6 px; simpangan dari poligon sumber ≤0,5 px.

### 24.5 Label dari lapisan sendiri
- Peta dasar (lapisan 1–5) 0 teks. Semua nama dari manifest label (`bangun_manifest_label.py`), dirender di lapisan 7 sesudah keputusan tabrakan (§23.5, padding 6 px) dan dedupe (§23.10).
- **Gate label bawaan, per shot pada `base_only`:**
  1. OCR Tesseract (psm 11, keyakinan ≥60): 0 kata ≥3 huruf.
  2. `deteksi_label.py`: 0 kotak.
  3. Jumlah string tampil di frame = jumlah entri manifest yang aktif.
- Mawar kompas, graticule, label samudra baked: dicabut dari base region/taktis/perang. **Ridho 16 Des: kompas dipakai di peta** — digambar sebagai lapisan 7 (bukan baked), kanan atas area peta; di level perang kanan bawah di atas skala (kanan atas milik kartu tanggal war); kotaknya halangan untuk slot still.

### 24.6 Ikon dan tepi sobek
- **Dilarang di peta dasar:** glyph pohon, hutan, rawa, bukit, kapal hias, kompas. Hutan bersumber historis boleh sebagai rona hijau α ≤0,12 tanpa garis tepi dan tanpa simbol. Yang boleh tampil hanya simbol event (kastel, perisai, ✕, blok di perang).
- **Tepi sobek hanya untuk kartu UI** (still, kartu fakta, legenda, tag, label tahun) yang digambar utuh di lapisan 8. Bingkai peta lurus. Dilarang menempel potongan kertas sobek untuk menutup isi peta.
- Gate: 0 tambalan blur (kotak ≥1.500 px² yang high-pass-nya <25% sekelilingnya); 0 teks terpotong di tepi kartu (`cek_terpotong.py`).

### 24.7 Catatan sesudah set v7 (16c185c): "DEM sama" artinya satu keluarga, bukan satu raster
- v7 memakai SR_50M (±30 px/°) di semua level. Perang butuh ±1.170 px/°, jadi relief diperbesar ±39×. Hasilnya relief perang lunak.
- "DEM sama" = satu sumber, Copernicus GLO-30 (koreksi Ridho 07:32), + parameter hillshade sama (azimut 315°, ketinggian 45°, multiply, eksagerasi per 24.3), diresample per level. DEM Seine lokal lain tidak dipakai; GLO-30 di 30 m sudah lebih rapat dari kebutuhan perang.
- **Gate relief perang (bisa diuji):**
  - Metrik §22.1 (frame diperkecil ke lebar 512, std(L − GaussianBlur σ3)) pada ≥3 patch darat tanpa label, border dan simbol, masing-masing ≥60×40 px di skala 512: median 18–22, tiap patch ≥15.
  - Memperkecil frame 2× lalu memperbesar kembali harus mengubah ≥5 level abu rata-rata di area peta (bukti bukan raster diperbesar).
  - Piksel darat L <155 ≤8% (anti-3D, 24.3).
  - v7 terukur: median ±3 (patch 2,5 / 3,1 / 4,3), perubahan 2× 1,75, gelap 5,1%. Dua gate pertama GAGAL, gate ketiga lolos.
- **Gate taktis:** median 14–18; v7 ±10,6–13,7, sedikit di bawah.

### 24.8 Still kiri bawah 560×315 (opsi C, dipakai v7) — **posisi jadi dinamis (Ridho 16 Des, §25.2); ukuran 560×315 tetap**
- Foto x 24–584, y 292–607 (toleransi ±4 px); mat kertas sobek ≤14 px di tiap sisi; bayangan boleh sampai y 615.
- Luas foto 25,3% area peta 1120×623.
- ~~Marker/titik kejadian di x ≥644~~ **(Ridho 16 Des: digantikan §25.2)** Marker/titik kejadian di x ≥644 (≥60 px dari tepi kanan foto), atau di atas still (y ≤232). Target kamera tetap (979,311).
- Label "AI generated" wajib tampil pada gambar generate (tinggi tampak ≥14 px, font 22 px).
- v7 terukur: foto 05 dan 08 x 24–584, y 290–605. Ukuran dan letak lolos. Marker ROME 05 di x ±623 (39 px dari foto) GAGAL. Marker CONSTANTINOPLE 08 x ±764, lolos. Label AI di 05 tidak ada, GAGAL.

### 24.9 Sumber DEM (diperbarui 2026-12-15 07:33, koreksi Ridho: world tanpa DEM, satu DEM untuk tiga level)
| Level | Kebutuhan (24.3) | Sumber | Cara pakai | Faktor DEM ÷ frame |
|---|---|---|---|---|
| World | – | Tanpa DEM: cat-air v4 tetap | – | – |
| Region | ≥165 px/° | Copernicus GLO-30 (1″ = 3.600 px/°) | Diperkecil rata-rata area ke kerapatan kanvas | ±33–60× |
| Taktis | ≥350 px/° | Copernicus GLO-30 | Diperkecil | ±15× |
| Perang | ≥1.750 px/° | Copernicus GLO-30 | Resolusi asli 30 m | ±3,1× |

- **Cadangan bila data terlalu berat:** GLO-90 (3″ = 1.200 px/°) hanya untuk region dan taktis. GLO-90 berasal dari produk Copernicus yang sama, jadi tetap terhitung satu DEM. Untuk perang GLO-90 hanya 1,03× kerapatan frame (gate ≥1,5 GAGAL), jadi perang tetap GLO-30.
- **Hemat ukuran:** unduh hanya ubin 1°×1° yang tercakup kamera tiap level (region bisa memakai GLO-90 atau GLO-30 yang sudah diperkecil sekali lalu disimpan sebagai cache).
- **Satu DEM:** region, taktis, perang memakai Copernicus GLO-30 supaya zoom antar-level tidak terasa ganti peta (keputusan Skipper relief bertingkat). GEBCO dan Natural Earth raster tidak dipakai.
- **Atribusi Copernicus (wajib, tampil di kredit/deskripsi):** "produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved", ditambah disclaimer tanggung jawab dari halaman lisensinya. Atribusi ESA WorldCover (bila dipakai sebagai referensi warna): salin teks persis dari halaman resminya.
- **Dilarang:** FABDEM (CC BY-NC-SA, melarang komersial; channel dimonetisasi).
- **Referensi warna saja:** ESA WorldCover 10 m (CC BY 4.0, tutupan lahan 2021) dan Natural Earth II (domain publik) boleh untuk memilih rona darat. Keduanya data modern, jadi bukan sumber fakta historis: hutan/rawa tetap hanya dari sumber sejarah (v0.3.22).
- **Gate sumber:** log per shot berisi nama DEM, resolusi asli, kerapatan frame, dan faktor (DEM ÷ frame ≥1,5). Faktor <1,0 = GAGAL (raster diperbesar).

### 24.10 Terrarium (AWS Terrain Tiles / Mapzen), dipakai set v8 (dicek di dokumen joerd, 2026-12-15 07:4x)
- **Bukan satu DEM.** Terrarium memakai sumber berbeda per zoom ubin: z4–6 GMTED (7,5″–30″), z7–8 SRTM, z9 SRTM + EU-DEM di Eropa, z10–15 SRTM + sumber nasional (UK 2 m, Austria 10 m, Norwegia 10 m, dll.). Laut ETOPO1. Jadi region z6, taktis z9 dan perang z11 di v8 berasal dari GMTED, EU-DEM dan SRTM: tiga sumber.
- **Resolusi efektif:** SRTM 30 m ("90 m nominal quality" menurut joerd); di atas ±z12 data darat hanya dioversample.
- **Kerapatan per zoom ubin (256 px):** z6 45 px/°, z7 91, z8 182, z9 364, z11 1.456, z12 2.913.
- **Minimum zoom ubin bila tetap Terrarium:** region ≥z8 (182 ≥165), taktis ≥z9 (364 ≥350), perang ≥z12 (2.913 ≥1.750). z11 di perang hanya 1,24× kerapatan frame (gate 1,5 GAGAL tipis).
- **Lisensi:** tiap sumber punya syarat sendiri; Mapzen meminta baris "Mapzen" + baris per sumber (EU-DEM Copernicus, USGS untuk SRTM/GMTED/3DEP, NOAA untuk ETOPO1, ditambah UK/Austria/Norwegia bila frame memakai z≥10 di negara itu). Pemakai wajib mengecek lisensi tiap sumber.
- **Rekomendasi tetap: Copernicus GLO-30** (satu sumber TanDEM-X, 1″ seragam, satu baris atribusi). Mengubah GLO-30 ke format Terrarium (RGB = (tinggi + 32768) × 256) boleh dan tetap satu DEM; yang tidak boleh adalah mengambil ubin Terrarium jadi bila mengaku "satu DEM".

### 24.11 Keputusan set v9 (commit 7423778, 2026-12-15)
- **Laut = kertas** di semua level (dipilih Ridho, set v9; sama dengan L12 v4). Laut biru/hijau flat v8 dicabut. Warna kertas laut terukur v9: (236,228,207).
- **Border = tepi wash cat-air** (wobble, bloom, pigmen gelap di tepi dalam), tanpa garis politik solid; flat fill dilarang (vonis Skipper atas v8, dilaporkan Ridho). Ketebalan garis §24.4 (1,5/2 px) tidak berlaku lagi untuk border polity; gate tangga ≥6 px dan smoothing Chaikin tetap.
- **Nation colouring = wash cat-air v4 di bawah bayangan relief** di semua level kecuali perang.
- **Skill baru `map-creator` v0.1.0** memegang aturan pembuatan peta dasar. Bila skill itu berbeda dengan §24, catat di review dan bawa ke Skipper; jangan diubah sepihak.

### 24.12 Keputusan set v12 (commit 0ab11fb, 2026-12-15, pesan Ridho 08:12)
- **World = aset v4 terkunci**, dipakai apa adanya (hanya diskalakan), tanpa wash ulang atau overlay.
- **Peta dasar region/taktis/perang = DEM Terrarium saja.** Ini menggantikan "DEM sama = Copernicus GLO-30" di §24.7 dan §24.9; GLO-30 tidak dipakai lagi. Batas zoom minimum §24.10 tetap berlaku untuk Terrarium: region ≥z8, taktis ≥z9, perang ≥z12.
- **Styling terkunci [DIGANTIKAN: region+tactical = `review-image/map-regen-1204-v17/`, war = `review-image/map-regen-1204-v18-hybrid/`; set lama berikut BUKAN terkunci]:** region = render Blok 1 v3; taktis = frame Seine lembut wash v4; perang = frame Gaillard lembut wash v4 (dibaca sebagai keputusan Skipper).
- **Angka yang masih gagal di perang Gaillard v12 (dicatat, tidak mengubah kunci):** relief median 31,2 (gate 18–22); bayangan gelap 14,2%; 36 blok biru dalam 3 grid dan 0 blok merah (aturan L33: 3–8 blok per pihak); label NORMANDY terpotong di tepi kiri ("A N D Y").
- **Pertentangan yang perlu keputusan Skipper:** acuan taktis Seine mengarsir vasal (Flanders, Vermandois, Champagne) dan HRE, sedangkan §0 [K] dan v0.3.45 menetapkan arsir hanya untuk tanah sengketa dan vasal tanpa arsir. Di v12, Normandia (sengketa) justru tidak diarsir.

### 24.13 Keputusan A–F atas bentrok referensi terkunci (Ridho 08:26, "Rekomendasi A-F diterapkan")
Ridho menerima rekomendasi yang dikirim 08:22 untuk banding v12 vs referensi 3fff603. Map-creator v0.1.9 (commit 420b6cb) mencatat hal yang sama.
- **A. Relief region ikut referensi Blok 1 v3** (terukur 3,9 dengan metode §22.1). Gate lama 10–14 tidak berlaku untuk region. Masih terbuka: rentang lulus (mis. 3–6) dan apakah gate ubah-2× ≥5 dikecualikan untuk region (referensi 1,9). Catatan: Skipper dulu menilai terrain region kurang tajam.
- **B. Rel timeline dan band subtitle tetap wajib** di semua level. Referensi taktis/perang yang layar penuh tanpa rel tidak ditiru.
- **C. Blok perang 3–8 per pihak, kedua pihak tampil** (L33). Susunan referensi 36 biru / 0 merah tidak ditiru.
- **D. Arsir hanya tanah sengketa** (§0 [K], v0.3.45). Arsir vasal/HRE pada referensi Seine tidak ditiru.
- ~~**E. Legenda peta perang tidak wajib** (ikut referensi Gaillard).~~ **Dibalik Ridho 16 Des: legenda peta perang WAJIB** (selaras §3.5; simbol pasukan dan panah perlu dijelaskan): maks 3 baris, hanya simbol tergambar, di rail kanan di bawah daftar timeline.
- **F. Label bertumpuk pada referensi tidak ditiru** (JERUSALEM/ACRE, FRANCE/Paris). Gate 0 tumpang tindih label tetap.

### 24.14 Referensi gaya baru: kunci tetap, ambil elemen yang tidak bentrok (Ridho 08:30, pilih opsi 1)
Konteks: 8 tangkapan layar acuan gaya (perang: Meadow Conflict, Siege of Quebec 1759; taktis: Baldur's Gate, Tannenberg 1914, peta tinta Asia, peta 3D pin, Staffershire; region: peta kerajaan pastel). Semuanya karya orang lain, dipakai hanya sebagai acuan gaya, tanpa menyalin aset. Referensi terkunci 3fff603 (§24.12) dan keputusan A–F (§24.13) tetap.
- **Diambil, perang:** blok pasukan persegi panjang berjajar membentuk garis formasi sejajar garis depan (acuan Quebec: rasio ±2,5:1, jarak antarblok ±1/3 lebar blok), tetap 3–8 blok per pihak (C). Panah gerak tebal melengkung warna pihak dengan kepala besar, maks 2 per pihak.
- **Diambil, taktis:** panah tebal melengkung warna pihak berlabel satuan + tanggal di sampingnya (acuan Tannenberg), mengikuti jalur asli (§4.10).
- **Diambil, region:** label kerajaan serif kapital melengkung mengikuti bentuk wilayah, tetap di dalam wilayah dan zona aman. Pantai beriak 2–3 garis di laut kertas (jarak usulan ±4–6 px), menyatu dengan halo pantai.
- **Ditolak (bentrok aturan terkunci):** pohon ilustrasi (larangan v10), 3D dan pin, hex grid, font sans (tetap Alegreya serif), perisai di tiap kota (region hanya perisai pihak event), gunung gambar tangan (tetap relief DEM), batas garis putus-putus (tetap tepi wash), air/laut biru (tetap laut kertas), ikon kartun, legenda besar >3 baris.
- **Masih terbuka:** busur label region dan jarak riak pantai belum punya angka lulus final. Rentang relief region untuk A (usulan 3–6) dan pengecualian gate ubah-2× ≥5 untuk region belum dijawab Ridho.

### 24.15 Gate relief region untuk keputusan A (Ridho 08:31, "Oke sesuai usulmu")
- **Relief region lulus pada median 3–6** (metode §22.1, patch bersih tanpa label/simbol/sungai). Referensi Blok 1 v3 terukur 3,9.
- **Gate ubah-2× ≥5 tidak berlaku untuk region** (referensi 1,9). Gate ini tetap berlaku untuk taktis dan perang.
- Ini menutup butir "masih terbuka" soal relief region di §24.13 dan §24.14.

### 24.16 Region: area aktif vs non-aktif, base map lebih samar (Ridho 16.44, 2026-12-15)
- **Keputusan Ridho:** di region semua wilayah berwarna; area aktif dan non-aktif dibedakan lewat opacity, area aktif lebih bold. Base map (outline, terrain, topo) dibuat lebih samar.
- Sejalan dengan aturan yang sudah ada (baris "Region" basis-v4: wash 0,16 latar / 0,38 event).
- **Angka usulan (belum dikonfirmasi Ridho):** wash non-aktif 0,10 (Ridho 16.44: "turunkan lagi", dipilih 0,10); wash aktif 0,45 (naik dari 0,38), border pihak aktif tebal penuh; relief region median 2–4 (turun dari 3–6, §24.15); garis pantai dan border non-aktif opacity 0,5; garis kontur/topo opacity 0,3.

### 24.17 Larangan gaya ilustrasi dicabut (Ridho 16.44, 2026-12-15: "Cabut larangan asalkan hasilnya sesuai")
- **Dicabut dari §24.14 "Ditolak":** gunung gambar tangan, pohon ilustrasi (larangan v10), perisai di tiap kota, hex grid, batas garis putus-putus. Boleh dipakai bila hasilnya sesuai referensi gaya §24.14.
- **Lapisan simbol menggantikan hillshade sebagai tampilan medan** di ~~region,~~ taktis, perang. **Ridho 16 Des: region TANPA simbol medan** (v17/v18); simbol (pohon, bukit, gunung) hanya di taktis dan perang, memakai modul simbol v18 yang sama. DEM Terrarium tetap dipakai untuk menentukan posisi simbol (ketinggian, lereng), bukan digambar sebagai bayangan.
- Semua simbol digambar prosedural dengan kode (deterministik, seed tetap), tanpa aset gambar AI, supaya engine untuk Muse menghasilkan render identik.
- **Tetap berlaku:** B (rel timeline + subtitle), C (3–8 blok per pihak, kedua pihak tampil), D (arsir hanya sengketa), F (0 tumpang tindih label), font Alegreya serif, laut kertas, world aset v4 terkunci.
- Gate relief §24.15 dan gate ubah-2× untuk taktis/perang diganti ukuran kepadatan simbol; angka lulus baru menunggu render pertama.
- **Tambahan 17.00 (Ridho):** warna dasar darat hijau sage di region diturunkan opacity-nya. Angka dipilih: tint sage 0,4 dari nilai v15 (darat mendekati warna kertas), supaya wash wilayah aktif/non-aktif yang membawa warna.
- **Tambahan 17.00 (Ridho, "begitupun di taktis"):** tint dasar darat taktis (beige-abu L* 79 / C* 12 di v15) juga diturunkan ke 0,4 dari nilai v15, mendekati warna kertas.

## 25. Rangkuman keputusan Ridho 16 Des 2026 (menang atas teks lama bila bentrok)

Sumber: pesan Ridho 16 Des 2026 (diteruskan sesi Muse) dan commit engine `engine-prolog-config`; engine Blok memuatnya di `engine-block/configs/blok01.json` dan README.

### 25.1 Gaya peta per level
| Level | Gaya | DEM | Simbol medan | Wash |
|---|---|---|---|---|
| Dunia | aset v4 terkunci, apa adanya | tanpa DEM | tanpa | tetap |
| Region | v17/v18 | Terrarium ≥z8 | **tanpa simbol** | 0,20 tidak aktif / 0,55 aktif |
| Taktis | **v17 (Ridho 16 Des, final; acuan `review-image/map-regen-1204-v17/tactical_1204.jpg`)**: pohon lembut, bukit dan gunung samar, sungai berpita, bingkai ganda, judul, kartu tanggal, skala, panah gerak melengkung | Terrarium ≥z9 | ya (modul simbol v18) | sesuai v17 |
| Perang | v18-hybrid (dasar raster + vektor SVG tajam, formasi, panah) | Terrarium ≥z12 | ya | tanpa wash |

Kompas dipakai di semua level (§24.5). Sumber untuk level dunia tidak berubah.

### 25.2 Still panel dinamis
- 560×315, minimum 440×248, langkah 40 px; slot berurutan kiri-bawah → kanan-bawah → kiri-atas → kanan-atas; margin 24 px dari pin, label, rute, nama peta dasar, kompas, data sheet.
- Urutan: kamera di center sebagai posisi transisi → still muncul → peta digeser menjauh dari still (geser ≤10% lebar layar/dtk, sine in-out); still masuk saat geser sudah separuh jalan. Satu slot per shot, tidak berpindah selama still tampil.
- Gate: tumpang tindih still dengan area aksi = 0 px; slot tercatat per shot (`engine_report.json`).

### 25.3 Fullscreen [DIGANTIKAN aturan selingan 2026-12-18/21 — lihat banner kepala dokumen]
- 6–10 dtk per adegan (menggantikan 8–16 di semua tempat; still tetap 8–16).
- Dua jenis: **kejadian besar** (kuota 12/episode, ≤1/blok, 0 di prolog, tidak di blok berurutan) dan **jeda fase** (batas rentang tahun, posisi dari shot plan, dihitung terpisah, tanpa batas jumlah). Tirai babak (maks 4 × 4 dtk) tetap item ketiga yang terpisah.
- Gate QA menghitung ketiganya terpisah.

### 25.4 Fullscreen/still vs war map
1. Selama war map berjalan, dari tahap awal sampai kontak: tanpa fullscreen dan tanpa still.
2. Pertempuran yang tampil di war map: fullscreen hanya untuk akibatnya (kota jatuh, dijarah, korban) sesudah kontak; pertempurannya tidak di-fullscreen.
3. Peristiwa besar tanpa war map: fullscreen di baris puncaknya.
4. Jeda fase hanya di batas blok/periode, tidak di tengah sekuens war.

### 25.5 Legenda dan rel
Legenda di rail kanan di bawah daftar timeline; rel naik, bila penuh entri paling atas disembunyikan; legenda tidak pernah menutupi still. **Legenda peta perang wajib** (§3.5; §24.13 E dibalik).

### 25.5b Garis penunjuk label
Hanya untuk label yang terpaksa bergeser, di semua level; satu garis lurus tipis utuh pin → kotak label; label yang menempel tanpa garis.

### 25.6 Data sheet perang
Aturan: skill `map-timeline` §23 (v0.3.60, commit 38ce231 di `claude/map-collage-events`). Pra-kontak dilewati bila kekuatan kedua pihak "—"; tanpa still sebelum kontak; pasca-kontak tampil bila naskah menyebut hasil; kompas war kanan bawah di atas skala.

### 25.7 Engine
Engine prolog dikunci dengan tag `engine-prolog-v1` (perubahan hanya lewat config). Engine blok: `engines/atlas-chronicle-1204/engine-block/`.

### 25.8 Penyelarasan dokumen ke engine (Ridho 16 Des)
Dokumen diubah mengikuti engine untuk lima butir: (1) kecepatan kamera pan ≤10% lebar layar/dtk dan zoom ≤0,15 log/dtk (§21.3); (2) posisi marker = slot dinamis + peta digeser, bukan titik tetap (979,311) (§21.2, §22.4, §24.8); (3) waktu still masuk seperti engine (§3.2); (4) ukuran still prolog 560×315 (§17, §22.4); (5) ukuran label tempat 15 px (§0, §5, §17, §21.5). Angka lama dicoret atau diberi tanda, bukan dihapus, supaya riwayat terbaca.

### 25.9 Acuan terkunci = v17 untuk region dan taktis, war v18-hybrid (Ridho 16 Des, final)
Region dan taktis mengikuti `review-image/map-regen-1204-v17/region_1204.jpg` dan `tactical_1204.jpg`; war mengikuti `review-image/map-regen-1204-v18-hybrid/war_hybrid_still.png` (semua di branch claude/map-collage-events). Region memakai v17, bukan gaya render Blok 1 v3. Keputusan sesaat "taktis = v16" dibatalkan (a634f09 / cc238d3 dikoreksi lewat commit baru). Legenda tetap di rail kanan di bawah timeline.

### 25.10 Perisai / emblem kota = modul v18 (Ridho 16 Des)
Perisai kota di peta memakai emblem modul v18 (`kit.shield` dengan charge per pihak: lis, singa, salib, garis). Berlaku untuk region, taktis, dan war. Tidak ada spesifikasi emblem lain.

### 25.11 Penggambar peta = skrip mockup terkunci (Ridho 16 Des)
Engine tidak menulis ulang gaya peta. Penggambar region adalah skrip mockup v17 (`build_region16.py`) yang dibungkus menjadi fungsi `mapstyle/region_v17.py::render_region` tanpa mengubah logika gambarnya; `kit/engine/info/sym16` adalah salinan v17 apa adanya. Engine hanya memberi kamera/view per shot, lalu menambah still, legenda, timeline, pin event dan gerbang QA. Resolusi render = resolusi mockup (supersample 2x), bukan 1,5x, supaya tepi tidak bergerigi. Uji penerimaan: `qa/accept_region_v17.py` merender mockup dengan input aslinya dan membandingkan dengan `region_1204.jpg` (peta tanpa chip: selisih rata-rata 0,39/255, 0,0125 persen piksel selisih >12). Taktis (`build_tactical16`) dan war (v18-hybrid) dibungkus dengan cara yang sama.

### 25.12 Aturan pemilihan level per shot (Ridho 16 Des, "Benar begitu")
Level dipilih dari **lebar tampilan** shot (km di lintang tengah = `cam[2] × 111,32 × cos(lintang)`), kecuali shot menulis `level` sendiri:
| Lebar tampilan | Level | Penggambar | Acuan |
|---|---|---|---|
| ≥ 1.500 km | Region | `mapstyle/region_v17.py` (build_region16.py) | `review-image/map-regen-1204-v17/region_1204.jpg` |
| 150 – 1.499 km | Taktis | `mapstyle/tactical_v17.py` (build_tactical16.py) | `review-image/map-regen-1204-v17/tactical_1204.jpg` |
| < 150 km | Perang | skrip v18-hybrid (build_war18 + vec18 + comp) | `review-image/map-regen-1204-v18-hybrid/war_hybrid_still.png` |
- Region hanya untuk shot selebar gambar Mediterania itu; zoom ke Prancis/Normandia (mis. B1-03, 1.100 km) memakai gaya taktis. Blok 1: region = B1-01, 02, 05, 06, 07, 08, 11, 19; taktis = B1-03, 04, 09, 10, 12–18.
- Tiga gambar peta di atas hanya bagian peta. Judul, kartu tanggal, legenda, skala, bingkai ganda dan panah gerak mockup ditambahkan engine per shot (timeline, legend rail, still, pin/tag), bukan oleh penggambar.
- Label dasar yang jatuh ke zona tag/leader sebuah pin tidak digambar (`avoid`); sungai taktis hanya yang melintasi ≥ 2,6° tampilan (mockup 450 km hanya Seine/Marne).
- Data border/warna polity tetap lapisan yang bisa diganti (koreksi tingkat duchy Shepherd 1911 / Droysen 1886 nanti): penggambar menerima daftar `clio` per tahun, tidak membaca file border sendiri.
- Ambang di `configs/blokNN.json` → `style.level_rule` (`region_min_km`, `war_max_km`); satu sumber kebenaran dengan tabel ini.

### 25.13 Aturan pelabelan (Ridho 16 Des)
Tiga jenis teks di peta, masing-masing satu perlakuan:
| Jenis | Tampilan | Tepi sobek |
|---|---|---|
| Label wilayah dan kota (baked di peta) | teks Alegreya SC + halo kertas, melengkung (region) / lurus (taktis); nama polity ditaruh di titik terdalam poligon, mengecil sampai muat (min 10 px); kota: titik + nama, ibu kota bintang | **tidak** |
| Nama perisai (kota/pihak event) | teks biasa + halo kertas di bawah perisai | **tidak** |
| Tag event (nama pin) | pelat kertas + bar warna pihak | **ya** |
Urutan prioritas bila berebut tempat (yang kalah tidak digambar, tidak ditumpuk): tag event > perisai + namanya > kota > label wilayah.
- Label wilayah tidak digambar bila kotaknya memotong zona tag pin (lebar tag dari panjang nama di sisinya + 36 px sisi lain), zona perisai + nama, kota, atau label lain yang sudah ditempatkan.
- Satu nama satu kali: nama polity yang sedang jadi tag event tidak dibuat label wilayah.
- Label yang tertutup still pada slotnya ikut pemilihan slot (`baked_boxes`) dan memudar bersama lapisan nama; tidak boleh tersisa potongan huruf.
- Gate: 0 pasang label bertumpuk (`overlaps`), 0 label terpotong tepi peta/kartu, 0 label di bawah tag/perisai. **Status implementasi:** zona tag/perisai, tabrakan antar label, plat perisai tanpa sobek, dan satu-nama-sekali sudah jalan; pemudaran label per slot still dan gate otomatis label-di-bawah-tag belum (dikerjakan bersama gerbang QA penuh).

### 25.14 Aturan tepi kertas sobek (Ridho 16 Des; memperjelas §24.6)
**Sobek** = objek yang melayang di atas peta dan digambar utuh di lapisan UI: still beserta matnya, chip tahun, tag event, kartu fakta/data sheet di peta, legenda bila melayang di peta (war: kanan bawah).
**Lurus** = apa pun yang menempel/berdok atau bagian peta: bingkai peta, rail kanan beserta entri dan legendanya, bilah takarir/subtitle, kompas, bar skala, judul/kartu tanggal level taktis-war, label baked, nama perisai, kota, garis rute dan border.
- Gaya sobek satu macam (simpangan 3–6 px, sudut ≈6, garis tepi 2 px); tidak ada elemen kedua dengan gaya tepi lain.
- Dilarang kertas sobek menutup isi peta sebagai tambalan; sobek hanya pada objek yang punya isi sendiri.

### 25.15 Border dan warna wilayah (Ridho 16 Des: belum rapi, bertumpuk)
- Polity Cliopatria saling menumpuk (county di dalam poligon rajanya). Sebelum digambar daftar polity dibuat **terpisah-pisah**: yang lebih kecil menang atas wilayahnya, yang besar hanya sisanya (`mapstyle/partition.py::tidy_washes`). Tidak ada warna ganda/gelap karena penjumlahan wash.
- Setiap ruas border digambar **sekali**: ruas yang berbatasan dengan polity aktif = garis penuh gelap (warna polity ×0,45), selain itu putus-putus sepia (`edge_lines`). Tidak ada dua garis berimpit dengan fase putus berbeda.
- Berlaku di region dan taktis; sumber border tetap daftar `clio` per tahun yang bisa diganti (koreksi duchy nanti).
- Acceptance mockup region memakai `tidy=False` supaya tetap sama dengan `region_1204.jpg`; mesin memakai `tidy=True`.

### 25.16 Penempatan perisai (Ridho 16 Des, setuju)
- Perisai milik pin yang namanya sama (tanpa aksen/huruf besar): koordinatnya = koordinat pin, digeser 36 px (bingkai 1280) ke atas; **tanpa nama perisai** (nama sudah di tag).
- Perisai tanpa pin sepadan: koordinat dari data shot (ibu kota pihak itu; pihak tanpa kota = pusat poligonnya) + nama perisai bertepi lurus (§25.13).
- Label wilayah dan kota yang kotaknya memotong perisai/tag tidak digambar.

### 25.17 Wilayah latar (bukan pihak event) dan legenda (Ridho 16 Des)
> **Diganti untuk level region oleh §25.24 (Ridho 16 Des, "vassal tetap tipis"): wilayah tanpa event tidak diberi wash sama sekali; border, label kota, dan label wilayah tetap. Vasal pihak event tetap tipis. Wash latar 0,26 di bawah hanya berlaku di level taktis.**
- Semua polity di tampilan diwarnai, termasuk yang tidak terlibat event (mis. HRE). Wilayah event: warna pihaknya, wash 0,55. Wilayah latar: **opasitas lebih rendah (0,28)** dan **warna beda dari semua pihak event di shot itu**: satu warna per penguasa dari palet latar (zaitun, mauve, emas, hijau, tanah liat, cokelat…), hanya yang jaraknya ≥120 (RGB) dari warna pihak aktif (`partition.recolor_background`). HRE tetap oker (176,138,72).
- Polity yang mulai/berakhir dalam ±5 tahun dari snapshot ikut digambar bila tidak ada di tahun snapshot (HRE mulai 1202 di Cliopatria, snapshot Blok 1 = 1200): `style.near_year_tol`.
- Legenda rail (1,0–6,4 dtk per shot, maks 3 baris) untuk level region/taktis: `Strong colour: realm in the event`, `Pale colour: other realms`, lalu satu dari perisai / arsiran / rute / cincin+tag.
- Koreksi geometri yang bisa diganti di atas Cliopatria: `style.polity_override` = daftar `{name, op: replace|union|subtract, geometry|file, from, to}` (dipakai untuk trace duchy Shepherd 1911 / Droysen 1886 dan perbaikan poligon bersudut persegi); kosong sampai trace tersedia.

### 25.18 Leader line (Ridho 16 Des; sama dengan prolog)
- Hanya untuk tag yang harus menjauh dari pinnya. Satu segmen lurus anti-alias, lebar 1,6 px (nilai prolog `leader.width_px`), warna pihak, alpha penuh.
- Ditarik dari **titik tengah ring pin** ke **pusat tag**, di bawah ring dan di bawah kertas tag: menyambung, tanpa celah apa pun yang dilakukan tepi sobek. Ring dan titik digambar ulang di atas garis.

### 25.19 Vasal pihak event (Ridho 16 Des) — menyempurnakan §25.17
| Kelas | Warna | Opasitas |
|---|---|---|
| Pihak event | warna pihak | 0,55 |
| Vasal pihak event (penguasa sama) | **keluarga warna yang sama** | **0,35** |
| Wilayah latar lain (mis. HRE) | warna lain, tidak dekat warna event (≥120 RGB) | 0,26 |
- Pengecualian vasal (`partition.NOT_VASSAL`): Kingdom of Arles (Cliopatria mencatatnya di bawah Prancis, secara historis imperial) diperlakukan sebagai wilayah latar.
- Legenda rail (maks 3 baris): `Strong colour: realm in the event` / `Same colour, pale: its vassals` / `Other colours, pale: other realms`; baris simbol (perisai dll.) tergeser bila tiga baris wash terpakai.

### 25.20 Penempatan label wilayah, legenda 4 baris, sungai, sudut (Ridho 16 Des)
- Label wilayah dicari di **bagian poligon yang bebas**: poligon dipotong dengan jendela tengah kanvas (kamera pusat: label selalu utuh di layar, tidak terpotong tepi) dan dikurangi zona tag/perisai; titik terdalam sisa poligon itulah tempat label (`partition.geom_inside_box`, `geom_minus_boxes`). Label yang tetap tak muat dicatat di `dropped` dengan alasan (dicetak di log render).
- Legenda rail region/taktis boleh 4 baris (3 baris wash + baris simbol); `legend.max_rows` = 4. Level lain tetap 3 (§3.5).
- Sungai taktis: hanya yang melintasi ≥3,6° tampilan (tebal bila ≥6°).
- Sudut persegi poligon Cliopatria dihaluskan (`style.polity_smooth_deg` = 0,15°): kosmetik, bukan koreksi sejarah; koreksi sejarah lewat `style.polity_override` (menunggu trace Shepherd/Droysen).
- Kingdom of Arles bukan vasal Prancis (**dikonfirmasi Ridho 16 Des**: masuk Kekaisaran sejak 1032; Cliopatria keliru memasukkannya ke Prancis).
- **Menunggu konfirmasi Ridho:** tebal leader line 1,6 px (nilai prolog) atau 1 px.

### 25.21 Sumber border dan lisensi (keputusan Ridho 16 Des; dicek 16 Des)
- **Dasar:** Cliopatria (Seshat Global History Databank), snapshot per tahun (Blok 1 = 1200, +±5 tahun untuk polity yang mulai/berakhir dekat snapshot). **Koreksi tingkat duchy** dari Shepherd, *Historical Atlas* (1911) dan Droysen, *Allgemeiner historischer Handatlas* (1886): hanya tingkat duchy, terlihat di Blok 1 saja (tidak sampai county), masuk lewat `style.polity_override` di atas Cliopatria (data bisa diganti; trace belum ada, menunggu bahan).
- **Lisensi Cliopatria:** CC BY 4.0 menurut rekaman Zenodo 13363121 (`license: cc-by-4.0`) dan artikel Scientific Data (doi 10.1038/s41597-025-04516-9). Repo GitHub tidak punya berkas LICENSE (API: `NOASSERTION`), jadi dasar hukumnya rekaman Zenodo + artikel; wajib atribusi. Peringatan penyedia: batas digambar manual dari citra peta dan pengguna menilai sendiri kecocokannya.
- **Atribusi di video:** baris kredit peta (kaki video akhir / deskripsi): `Borders: Cliopatria (Seshat), CC BY 4.0 · Terrain: Terrarium/AWS Open Data · Coast, rivers: Natural Earth (public domain) · Font: Alegreya (OFL)`.
- Shepherd 1911 dan Droysen 1886 berstatus domain publik (terbit sebelum 1930); trace buatan sendiri dari keduanya boleh dipakai tanpa atribusi wajib, tetap dicantumkan di credit sebagai sumber.
- Cabang `claude/map-collage-events` / berkas `cliopatria.geojson` tidak diubah; engine membaca, tidak menyalin ulang.

### 25.22 Duchy Prancis ±1200 (pengerjaan trace Shepherd/Droysen, 16 Des)
- **Scan diambil:** Shepherd, *Historical Atlas* (1911), hlm. 69 "France, 1154–1184" (+ inset Champagne), UT Austin PCL: `maps.lib.utexas.edu/maps/historical/shepherd_1911/shepherd-c-069.jpg` (968×1541 px, domain publik). Tidak ada peta "France 1180–1223" di Shepherd 1911; halaman 69 yang terdekat (sebelum 1204: Normandia, Anjou, Aquitaine masih Angevin).
- **Trace piksel otomatis TIDAK mungkin:** peta itu hanya punya 3 kelas warna (domain kerajaan, milik Inggris, fief lain); batas fief adalah garis titik halus. Tidak ada blok warna per duchy untuk divektorkan; menelusur manual + georeferensi 10 titik akan menghasilkan galat ±8–15 km dari resolusi scan sendiri.
- **Yang dipakai (perkiraan, dapat diganti):** outline duchy = gabungan departemen modern yang menutup fief itu (Natural Earth admin_1, domain publik), diperiksa dengan mata terhadap hlm. 69: Normandy, Brittany, Anjou–Maine–Touraine, Poitou, Aquitaine (Angevin), Burgundy (vasal Prancis). Perkiraan galat ≤20–30 km pada batas fief yang tidak mengikuti batas departemen. Polygon Angevin Cliopatria dipangkas ke bagian kepulauan; bagian Prancis diganti duchy di atas.
- **Droysen 1886: belum dicek silang** (belum ada scan yang diambil); tetap tercantum di §25.21 sebagai sumber yang direncanakan.
- **Berkas:** `engine-block/tools/make_duchy_override.py` (pembuat), `engine-block/data/polity_override_duchy_fr.json` (hasil, dimuat lewat `style.polity_override_file`), operasi override `replace|union|subtract|intersect`. Mengganti trace nanti = mengganti berkas itu, tanpa ubah kode.
- **Atribusi:** Shepherd (1911) via University of Texas Libraries, Perry-Castañeda Library Map Collection; Natural Earth (domain publik).

### 25.23 Panah hanya untuk perjalanan (Ridho 16 Des)
- Di level region, panah dipakai hanya bila shot itu tentang perjalanan/pergerakan (rute, utusan, armada, pasukan bergerak). Seruan, rencana, tawaran = tanpa panah.
- Data: `movement: true` per shot yang punya `route/routes`; panah non-perjalanan dipindah ke `route_off` (tidak digambar). Config: `style.arrow_rule.only_movement`. Gerbang QA gagal bila ada panah tanpa `movement`.
- Penerapan Blok 1: B1-01 (seruan Innocent III), B1-02 (rencana Mesir), B1-14 (tawaran Venesia) tanpa panah; B1-17 (armada ke Zara) tetap. B1-02 diputuskan Code, menunggu koreksi Ridho bila rencana dihitung gerak.

### 25.24 Region: tanpa wash di luar event; perisai kota tidak boleh kosong (Ridho 16 Des; vasal tetap tipis, dikonfirmasi)
- Peta region: wilayah tanpa event **tidak diberi wash**; batas tetap digambar (putus-putus, lebih tegas karena tidak ada warna), label kota dan wilayah tetap. Vasal pihak event tetap pucat. Taktis tidak berubah. Config `style.background_realms.region_wash_dens: 0.0`.
- Perisai kota selalu berisi emblem. Kit v18 hanya punya 4 charge (lis, singa, salib, garis): Hungaria `bars` (garis Arpad) dan Genoa `cross` (salib St George) sesuai sejarah; realm tanpa padanan (Ayyubiyah, Bizantium, HRE, Arles) memakai `bars` netral sebagai penanda sementara sampai Ridho menambah charge (elang, bulan sabit). Sebelumnya kosong karena `charge_by_polity` tidak memuat realm itu. Gerbang QA gagal bila ada perisai tanpa emblem (`style.shield.fallback_charge`).
- Gerbang QA: gagal bila shot region memuat wash pada realm bukan-event/bukan-vasal, atau bila kepadatan wash latar region > 0 padahal aturan aktif.

### 25.25 Legenda bersimbol (Ridho 16 Des: "Legenda berikan simbol")
- Setiap baris legenda = simbol kecil + label pendek: kotak warna dengan warna dan opasitas asli (realm event 0,55; vasal 0,35), dua kotak pucat untuk realm lain (hanya taktis; region tanpa wash, baris ini dibuang), kotak bergaris untuk wilayah disengketakan, perisai kecil, garis putus-putus berkepala panah untuk rute, cincin+titik untuk tempat event.
- Label disingkat agar muat di rail 160 px: Event realm, Its vassals, Other realms, Realm colour, Party shield, Disputed land, Route, Event place. Teks legenda dari data shot dipetakan ke jenis simbol lewat kata kunci.
- Waktu tampil tetap 1,0–6,4 dtk, maks 4 baris. Config `legend.symbols`; gerbang QA gagal bila simbol dimatikan.

### 25.26 Tabrakan kota di region (Ridho 16 Des: prioritas kepentingan + mode ringkas)
- **Dicek:** kotak perisai (±16×20 px) dan kotak nama tiap kota, jarak minimum 2 px, terhadap zona tag event, perisai event, kompas, dan kota lain yang sudah lolos. Label wilayah yang menyentuh zona itu atau kota yang lolos dibuang, begitu juga label yang terpotong tepi yang terlihat (rail dan pita subtitle tidak dihitung).
- **Prioritas:** zona event dan kompas selalu menang; antar kota menang yang lebih penting (`style.city_priority.rank`: ibu kota dan kota besar dulu), baru urutan data; label wilayah paling lemah.
- **Mode ringkas:** kota tujuan cerita (`style.city_priority.story_lite`: Cairo, Damascus, Antioch) yang kalah dari kota lain tetap digambar sebagai titik + nama tanpa perisai. Kota di dalam zona event tetap dibuang (tidak boleh dimasuki).
- **Catatan B1-01:** Antioch kini tampil; Cairo dan Damascus tetap terbuang karena masuk zona tag JERUSALEM. Pemecahannya geser kamera/tag, bukan melonggarkan zona.
- Gerbang QA: aturan ini dijamin lewat konstruksi (kota di zona event tidak pernah digambar); tidak ada gerbang terpisah.

### 25.28 Sumber batas tunggal (Ridho 16 Des) — menggantikan §25.22
- **Keputusan:** semua episode memakai batas Cliopatria apa adanya. Tidak ada lapisan koreksi manual per wilayah (duchy, jiplakan Droysen/Shepherd, override realm). Alasan: episode yang datanya tidak ada akan terkunci, dan peta yang sebagian dikoreksi tangan terasa beda dari yang tidak.
- **Perubahan:** `style.polity_override_file` dimatikan di config Blok 1; `data/polity_override_duchy_fr.json` dan `tools/make_duchy_override.py` dihapus dari repo (riwayat git tetap menyimpannya). Angevin di Prancis kembali ke bentuk Cliopatria (kira-kira 274 ribu km2 di kotak Prancis, lebih besar sekitar 57 ribu km2 dari batas Droysen). Mekanisme `style.polity_override` tetap ada di engine sebagai fitur opsional, tidak dipakai produksi.
- **Nama realm bukan kode:** aturan penggabungan penguasa (`Angevin*` dilebur ke Angevin) dan realm yang tidak pernah tampil sebagai vasal (Angevin, Kingdom of France) pindah dari `mapstyle/info.py` ke `style.realm_rules` di config episode (`lord_merge_prefix`, `not_vassal_prefix`). Tanpa config, tidak ada nama realm yang diasumsikan.
- **Belum bebas dari Eropa-sentris:** palet nama realm di `info.py` (`PAL`) dan teks mockup di `build_region16.py`/`build_tactical16.py` masih memuat nama Blok 1; palet berlaku global (nama sama = warna sama), skrip mockup bukan bagian engine.

### 25.29 Dasar wajib dan detail opsional (Ridho 16 Des: "Kalau kebetulan lengkap bagus. Kalau tidak ya gapapa")
- **Dasar wajib:** hanya sumber global: Cliopatria (batas), Natural Earth (pantai, sungai), Terrarium (relief). Berjalan untuk wilayah mana pun; engine tidak boleh bergantung pada data yang hanya lengkap di Eropa.
- **Detail opsional:** data lebih lengkap (override polity, palet realm, daftar prioritas kota, tabel lambang perisai, aturan penggabungan penguasa) masuk lewat config episode dengan gaya gambar yang sama. Tidak ada = peta tetap jalan tanpa error.
- **Fallback bila kosong:** warna realm = warna hash stabil dari nama (`info.pal`); lambang perisai = `style.shield.fallback_charge`; kota = daftar shot; realm tidak dianggap vasal kecuali config menyebut; tidak ada nama realm tertanam di kode.
- **Pindah ke config episode:** `style.realm_rules`, `style.realm_palette` (dulu tertanam di `mapstyle/info.py`).
- **Uji:** `qa/fallback_baghdad_1258.py` membuat satu shot Baghdad 1258 dengan config tanpa data detail Blok 1: GATES PASS, semua realm berwarna, tanpa error. Gerbang wash non-event hanya berlaku untuk level region (taktis memakai wash latar 0,26).
