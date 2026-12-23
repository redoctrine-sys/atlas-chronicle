# Checklist perbaikan 1204 — lengkap
Keputusan & pertimbangan: `docs/KEPUTUSAN-DAN-PERTIMBANGAN.md`; serah terima: `docs/CHECKLIST-SERAH-TERIMA.md`.
Sumber: catatan Skipper 2026-12-18, review frame Code pass 1+2
(198 confirmed, 21 wrong, 11 unsure, 38 temuan baru), konsultasi Code,
review Opus, izin landscape Skipper 15.00 WIB.
Perbaikan Sonnet saja, jangan Opus. Tes contact sheet sebelum render video.

## A. Aturan Skipper dari review draf
- [x] PYTHONHASHSEED: uji 2026-12-21 Blok 10 war+region 4 seed piksel-identik; render final tanpa seed sah, tidak diulang; skill dikoreksi (pagar determinisme, wajib hanya QA legacy python_hash)
- [x] Transisi world map prolog ke fullscreen still, begitu pula ke epilog (digantikan aturan selingan 37 Skipper 2026-12-18: fullscreen = selingan 3-4 dtk di dalam shot, perpindahan antarblok + shot >=12 dtk tanpa perpindahan pasukan/lokasi; terpasang engine ab54b8b)
- [x] Transisi B1 ke B2 fullscreen sesudah peta Zara ke Mongol, berdasar durasi (digantikan aturan selingan 37: B2-01 perpindahan antarblok)
- [x] Aturan fullscreen: durasi tersisa + peta tidak berpindah sekian detik (digantikan aturan selingan 37: ambang 12 dtk + tanpa perpindahan pasukan/lokasi, selingan 3-4 dtk; ambang 6 dtk usulan Muse dicabut Skipper)
- [x] Porsi peta diganti still fullscreen bila tidak ada perpindahan/lokasi (digantikan aturan selingan 37, bukan porsi penuh shot)
- [x] Nama lokasi boleh transisi still fullscreen (digantikan aturan selingan 37: perpindahan antarblok saja + shot statis >=12 dtk)
- [x] Still di peta bila durasi kalimat-kejadian tidak terlalu panjang (digantikan aturan selingan 37 + panel still dinamis; still war hanya aksi cerita)
- [x] Shield 2 opsi: negara di ibu kota saja, atau pasukan beraksi
- [x] Shield tokoh tanpa perang/pasukan/negara tidak sah, 213 dicabut
- [x] Kata kerja serangan penanda pasukan, contoh Philip menyerang John
- [x] Konflik internal tanpa pasukan: tanpa shield, pakai still fullscreen (shield tokoh tanpa perang/pasukan/negara dicabut; fullscreen mengikuti aturan selingan 37, bukan otomatis)
- [ ] Party tanpa kalimat lokasi tidak perlu posisi di peta, contoh Alexios B3
- [ ] Legend tanpa teks data sheet seperti debt; isi shield + aturan warna
- [x] Wash wilayah suku B2 ada, wash Temujin membesar ikut wilayah (data 2026-12-19, bukti geometri di docs/verifikasi-data-wash-still-20261219.md; frame belum dites)
- [x] Wash Byzantium sempurna, tidak terpotong/berlubang (data 2026-12-19, bukti geometri di docs/verifikasi-data-wash-still-20261219.md; frame belum dites)
- [ ] Panah tidak berkedip, kepala searah rute, contoh Ani-Shamkor-Tbilisi
- [ ] Tekstur peta konsisten zoom sama, contoh B4-12
- [ ] Pohon dan simbol tidak berubah antarshot zoom sama
- [ ] Landscape semua level: glyph DEM, pohon ilustratif, sungai, stepa
- [ ] War map landscape selalu ada, fitur cerita jelas, latar tenang
- [x] Tes contact sheet sebelum render video

## B. Temuan review frame Code, 198 confirmed + 38 baru
- [x] Label anakronis: LATIN/NICAEAN EMPIRE 1203, Jan-Apr 1204
- [x] MONGOL EMPIRE sebelum 1206 dan flashback 1127 B15-02
- [x] BUDAPEST diganti BUDA
- [x] MAMLUK DYNASTY 1203, SIND-HABBARI, deny-list diverifikasi Muse
- [x] Label salah pemilik: ZENGID di Armenia/Azerbaijan (data 2026-12-19, bukti geometri di docs/verifikasi-data-wash-still-20261219.md; frame belum dites)
- [x] BYZANTINE EMPIRE di Thrace/Greece sesudah 1204
- [x] LOHARA di Pamir, KHWAREZMID dobel
- [x] Wash salah: Normandia merah sesudah Jun 1204 (data 2026-12-19, bukti geometri di docs/verifikasi-data-wash-still-20261219.md; frame belum dites)
- [x] Wash Mongol menelan suku sebelum ditaklukkan (data 2026-12-19, bukti geometri di docs/verifikasi-data-wash-still-20261219.md; frame belum dites)
- [x] Wash Rum ke Aegean 1202, Jin pegang utara 1233 (data 2026-12-19 jalur sisa-wash: strip Aegea diperpanjang s.d. 1300, union Antalya 1207 + Sinop 1214, B21-10 year_dec 1233.6; bukti geometri + frame 960 di docs/verifikasi-sisa-wash-20261219.md; vonis mata Skipper belum)
- [x] Warna Brittany/Anjou dan Jin/Song berubah antarshot (data 2026-12-19 jalur sisa-wash: tabrakan warna hash Angevin/Jin/Mongol biru sama; warna spec tetap di 21 config; bukti frame 960 di docs/verifikasi-sisa-wash-20261219.md; vonis mata Skipper belum)
- [ ] Still menutup subjek/kontak, bercak hantu still (panel war kamera bergerak B11-10 terbukti tidak menutup pasukan/kontak; ghost persegi transisi diperbaiki crossfade; vonis sheet Skipper belum)
- [x] Still Innocent dead B21-07 diganti, bukan paus hidup berkhotbah
- [ ] Header rail 1198-1203 THE CRUSADE salah sepanjang video
- [x] Peta statis 12-24 detik kandidat fullscreen (digantikan aturan selingan 37: 16 shot statis >=12 dtk terpasang)
- [ ] Panah tanpa kepala, tag/shield terpotong dan tumpang tindih
- [x] 21 wrong diabaikan, 11 unsure diverifikasi: 4 ringan, 3 bukan cacat, 4 frame penuh

## C. Cacat diketahui dari panduan QC
- [x] Pohon di laut: sebab DEM kosong + overshoot, gate qa_sea_as_land
- [x] Simbol Venice lama diganti H nave latina, hanya di atas air
- [ ] Medan war kosong: Marque/hutan/rawa dan tebing Gaillard terlihat
- [x] Kotak still fade satu layer
- [x] Teks timeline samping bungkus 2 baris, header ikut rentang blok
- [x] Label dobel sama tag pin dibuang otomatis
- [x] CAIRO dobel transien B1-01 (frame bukti B1-02 lt 0,4/0,8/1,2/1,6 di your_files/sisa-engine-20261219/, mask +pan offset; belum vonis mata Skipper)

## D. P0 murah tanpa render
- [x] Repo rapi integrasi-main, 20 branch dihapus, tag arsip tetap
- [x] Aturan skill final masuk skill
- [x] Preflight tanpa render, gate peringatan
- [x] Toleransi label 0
- [x] Gate shield negara/pasukan + posisi, hasil nol
- [x] Gate legend di engine (keras semua kategori FAIL sejak 14 baris basi dibersihkan dari data-shot 2026-12-19 jalur sisa-tag; preflight 21 blok exit 0, legend 0 temuan)
- [x] Deny-list jadi gate keras, verifikasi Muse selesai, Code pasang
- [x] Wash per tahun polity_override (data 2026-12-19, bukti geometri di docs/verifikasi-data-wash-still-20261219.md; frame belum dites)
- [x] Daftar still pengganti 151 shot, 91 tanpa still, per blok selesai Muse
- [x] Still pengganti dibuat/dipasang per daftar

## E. P1 inti gambar
- [ ] Kepala panah searah, tidak berkedip
- [ ] Tag/shield clamp tepi frame
- [ ] Still hindari zona subjek/pasukan/kontak
- [ ] Contact sheet B1-07, B10-02, per pola, dinilai Skipper
- [ ] Teks legend Party shield jadi negara/pasukan

## F. P1 opsional menunggu spesifikasi Skipper
- [x] Still fullscreen: rail, lencana AI, subtitle, ambang pasti, sumber still (selingan 3-4 dtk, rail/subtitle/badge tetap tampil; ukuran badge menunggu vonis mata Skipper)

## G. P2 konsistensi sekali jalan
- [ ] Gain tetap per level + noise geografis
- [ ] Pohon/simbol geografis tidak melompat
- [ ] Zoom seragam, tidak terlalu sering
- [ ] Frame B4-12 dinilai Skipper

## H. Landscape diizinkan Skipper
- [ ] Baca terrain_layer, DEM, terrain_background
- [ ] Sketsa tiga frame per level
- [ ] Layer terpisah flag per blok
- [ ] Contact sheet per level dinilai Skipper

## I. Akhir
- [x] Keputusan tanggal 22 Des tetap atau mundur (Skipper 2026-12-18: "Bisa mundur")
- [x] Keputusan pembagian render PC atau Muse (Skipper 2026-12-18: "No 5 nanti dulu" — ditunda, bukan diputuskan; render 2 jalur paralel di Muse terbukti 2026-12-19)
- [ ] Render ulang satu putaran sesudah contact sheet lulus
- [ ] Rakit final, kredit, deskripsi, badge AI dinilai Skipper


## Pembagian kerja Muse dan Code, tidak tumpuk
- Code pemilik: engine, data-shot, gate, contact sheet, landscape layer.
- Muse pemilik: verifikasi sejarah, daftar still/wash/label, checklist,
  skill aturan, frame contoh penilaian, render blok yang disepakati.
- Satu file satu pemilik, branch terpisah, fetch+rebase sebelum push.
- Serah terima berisi hash dan item checklist yang bergerak.
- Contact sheet file sampai ke Skipper, bukan hanya laporan lolos.

- [x] Temuan review Code contact sheet 2026-12-19 (wash/label/warna): B13-15 today tanpa label dinasti, Kara-Khitans sesudah 1218 dihapus, label Mamluk dibatasi India utara, Angevin dipotong dari Normandia sesudah 1204, warna spec England/Khwarezm/Toulouse/Trebizond, pin ZARA B2-01 dicabut, shield Innocent B20-04 ke Roma (data jalur sisa-wash; bukti geometri + frame 960 di docs/verifikasi-sisa-wash-20261219.md; vonis mata Skipper belum; B1-02 label RUM + B19-19 Almohad laut menunggu vonis frame)
## Temuan review Code contact sheet 2026-12-19 (jalur sisa-engine)
- [x] Panel kosong krem ±40 frame: akar = jenis `card` tak dikenal draw_card; kartu teks generik dari card+caption, tidak menumpuk still/fullscreen
- [x] Still terdaftar file hilang: cari juga still-blokNN (11 shot ketemu), hilang betulan = gate FAIL engine + preflight still_file ERROR
- [x] Tag tumpang tindih/terpotong world map + tepi frame (B7-01, B8-17/24, B9-01, B16-01/17, B17-01, B19-01, B12-03/06, B20-13) — place_tag sisi+deconflict+clamp, label kota baked flip/drop tepi frame, label polity/war utuh di jendela terlihat; bukti frame 960 your_files/sisa-tag-20261219/; vonis mata Skipper belum
- [ ] War B8-05..08 peta pucat/kosong (terrain+pasukan terlihat di sheet; vonis Skipper)
- [x] B6-04 legend Army shield tanpa shield terlihat (baris basi "Block = company" dibuang dari data; shield French crusaders terlihat di frame bukti sisa-engine; legend kini "Shield = army")
- [x] Crop fullscreen B19-15: cover crop aspek dijaga + still_focus [0.5,0.55] (sebelumnya pipih 34%); pin/tag TOULOUSE tepi atas belum

## Temuan review Code contact sheet 2026-12-19 (jalur sisa-tag)
- [x] Label ANGEVIN di atas Inggris B10-13: geometri ANGEVIN tunggal, label jatuh di Inggris — `label_rename` ANGEVIN->ENGLAND di data-shot (act shot Kingdom of England) + aturan umum label komposit dibuang bila label anggotanya menutup >50% geometri; frame bukti menyusul, vonis mata Skipper belum
- [x] B21-09/B21-11 epilog kilas-maju: year_dec 1230.3 (Epirus hancur, Latin masih ada) + 1227.6 (Xia hancur/Genghis wafat), bukan snapshot 1215
- [x] 14 baris legend basi dibersihkan dari data-shot; legend gate kategori basi jadi FAIL keras; preflight 21 blok exit 0

## Temuan review Code sheet v2 2026-12-19 (jalur v3-engine: G1/G2/G3/G8/G10 + Otto IV)
- [x] G2 panel kosong prolog t1:42 Khwarezm: akar = mat opak + gambar fade sendiri di prolog_engine; panel kini fade satu layer (mat+gambar+caption+AI), fade 0,3 dtk
- [x] G1 ghost patch/tag: fade panel/kartu 0,6->0,3 dtk, tag/shield 0,35/0,25->0,2/0,15 dtk (semua titik ghost = jendela fade tertangkap sampling 6 dtk, terverifikasi timing shot)
- [x] G8 legend B8: "Cog" tak dikenal fallback wash ungu + auto-legend war wash padahal war tanpa wash; kind cog/siege sendiri, wash hanya region/tactical, legend mati saat fullscreen, swatch fallback warna wash tersimpan; preflight 21 blok 0 temuan legend
- [x] G8 war B8 pucat: coast_alpha penuh + kontur 25 m samar + meadow lebih dalam (war_v18); vonis mata Skipper belum
- [x] Otto IV B20-13: caption shield digambar sesudah pin/tag, ring tidak lagi menutup caption
- [x] G10 BOUVINES B20-16 tertutup panel: tag tanpa tempat bebas kini overlap terkecil + kandidat geser diperluas
- [ ] G3 sisa tag sesudah place_tag: verifikasi frame ce31c94 per titik (world cluster/panel/chip/baked/crowd) — hasil di laporan jalur v3-engine; vonis mata Skipper belum
## Temuan review Code sheet v2 2026-12-19 (jalur v3-data G4–G7)
- [x] G4 warna entitas berganti antar-shot/blok: akar = recolor_background memutar BG_PALETTE menurut set lord terlihat + act England/Angevin tak cocok geometri tahunnya + entitas kunci tanpa entri realm_palette (hash hijau bertabrakan). Perbaikan: warna entitas tetap (densitas membedakan event/latar, repaint hanya tabrakan <60 RGB deterministik), alias act/grey England<->Angevin, palet England=Xia/Jin/Song/Mongol/suku/Ghurid/Kara-Khitans/Mamluk/Latin/Nicaea/Trebizond/Epirus di 21 config, Khwarezm tan-oliv -> magenta sekeluarga pin. Grey kini wash abu terlihat 0,26 (B17-17 Song/Jin, B13-10 Ghurid). B17-07 Jin / B17-08 Xia tanpa wash = BUKAN cacat (aturan Skipper region latar tanpa wash, label+border tetap). B14-12 suku tanpa wash sendiri = sudah ditelan Mongol 1206, pin menamai; bukan cacat.
- [x] G5 label ganda ENGLAND/HRE/GREAT JIN: akar = blend transisi kamera 1,6 dtk menampilkan label baked dua peta; label baked shot sebelumnya kini memudar habis di lt 0,9. Dedup teks label wilayah region/taktis/engine, tabrakan box arc nyata (B21-12 KHWAREZMID/TIBET), war label 'Toulouse road'/'Road to Rouen' dibuang (label medan sudah ada) + guard engine.
- [x] G6 typo Temujins Enemies + Title Case kartu: caption eksplisit sentence case di data (8 kartu), fallback slug sentence case.
- [x] G7 label periode (keputusan teknis menunggu vonis Skipper, naskah terkunci utuh): SPAIN -> IBERIA (pin B19-01 + rail prolog), SOUTHERN FRANCE -> LANGUEDOC (prolog + P09), PAPAL STATES -> PATRIMONY OF ST PETER (short 21 config), MAMLUK DYNASTY -> DELHI SULTANATE (short; label_box Delhi sudah ada), ENGLAND di Aquitaine dibatasi label_box pulau Inggris, ANGEVIN di Inggris B10-13 sudah beres label_rename jalur sisa-tag (terverifikasi data), header B13 THE CRUSADE: akar shot terakhir TODAY melewati override rail, kini rentang dari shot berangka + nama babak.

## Temuan review Code sheet v3 2026-12-19 (jalur v4-engine: N1/N2/N5/N6)
- [x] N1 ghost panel/kartu/tag frame pertama shot (B19-08, B15-19, B20-10, B6-09, B5-02, tag B6-07/B9-04/B13-13/B15-10/B16-06/B18-08): alpha fade-in TERBUKTI mulai 0 di lt=0; ghost = sampling menangkap tengah fade 0,3 dtk + fade-out tag akhir VO. Panel/kartu fade 0,10 dtk, tag/shield 0,07 dtk tanpa fade-out (tahan sampai cut), crossfade kamera mulai lt 0 + feather coverage lebar. Selingan tetap 0,3 dtk terkunci.
- [x] N2 CHÂTEAU GAILLARD hilang B7-19 = fade-out tag di akhir VO (tag ada di t2:30/t2:48), bukan dedup — beres oleh tanpa fade-out. ROUEN tercoret busur siege B7-17..19: busur/X siege kini bersegmen, segmen di kotak label baked dilewati. Nama kota baked tactical/region digeser (kanan/kiri/atas/bawah/diagonal) sebelum dibuang.
- [x] N5 frame kosong B8-14 (tag lt 0,046 alpha ~0,09) + tag hilang B8-22 t3:30/B20-23 t4:48 (fade-out selesai di celah/tail sesudah VO): beres oleh fade 0,07 + tanpa fade-out. Peta dunia diam 12-18 dtk (B7-01, B8-17/24, B9-09, B16-01/17, B19-01): settle-zoom 3,5% sepanjang shot, pin mengikuti; B17-17 bukan world (drift 1,5% sudah ada).
- [ ] N6 sisa tag/label: kandidat tag diperluas dy ±234/dx ±216 (TBILISI/GEORGIA B9-08), margin clamp tag 8 px (RUS' B4-04), label dua baris bila >=4 px lebih besar (KHWAREZMID B18-17), seam B21-12 = tepi coverage crossfade lt 0,55 (blend lebih awal + feather lebar). CARCASSONNE/MARSEILLE B16-13 t2:06 BUKAN cacat di frame penuh (tag di bawah, MARSEILLE utuh; B16-15 MARSEIL terpotong tepi peta oleh pan panel — pan kini menolak mendorong nama baked keluar frame, MARSEILLE utuh di frame bukti). TBILISI/GEORGIA B9-08 t1:00 = label GEORGIA ghost peta sebelumnya saat transisi (di shot settled label itu tidak digambar, sama di v3 t66); label baked peta lama kini hilang di lt 0,5. Tag CONSTANTINOPLE merah B11 = warna pin Latin/Baldwin dari data, benar per realm (ungu B3/B6 = Byzantine, B8 = Latin ungu-magenta; konsistensi warna = jalur data). Vonis mata Skipper atas frame bukti v4 belum.

## Temuan review Code sheet v3 2026-12-19 (jalur v4-data N3/N4/N6-nama)
- [x] N3 ANGEVIN di atas Inggris flip antar-shot (B10-11/14/17 ANGEVIN, B10-13 ENGLAND; terverifikasi frame penuh v3 + B10-07/08 sama): `label_rename` ANGEVIN->ENGLAND kini di B10-07/08/11/12/14/15/16/17 (13 sudah ada); ANGEVIN Prancis barat (B10-09/B7/B16) tidak disentuh. Bukti frame 960 your_files/v4-data-20261219/B10-11/14/17; vonis mata Skipper belum
- [x] N4 wash abu terbaca salah: abu hanya makna jatuh + penanda (B17-17 Jin+Song abu tetap, kartu "Grey = fallen realms"); yang masih hidup masuk act berwarna entitas (Jin B15-08 + B17-18..20, England B20-04/05, Kara-Khitans B13-06/07). Palet 21 config: Rum teal jenuh [36,128,132], Great Jin oker dalam [186,104,26] (tak menyatu terrain), Kara-Khitans olive [124,142,62] (tan lama menabrak Ghurid <60 RGB lalu di-repaint hijau). Region latar tanpa wash tetap aturan Skipper; war B8 pucat tidak disentuh (vonis terbuka). Bukti frame v4-data-20261219; vonis mata Skipper belum
- [x] N6 nama MONGOL/MONGOLS tidak konsisten: pin diseragamkan MONGOLS (B2 5 pin + B14-12; B5/B9/B14/B15/B17 sudah MONGOLS). Bukti B2-02 + B14-02
## Temuan review Code video separuh-1 2026-12-20 (F1/T1, perintah Skipper "Perbaiki F1 dan T1 dulu, lalu render Blok 12–21")
- [x] F1 sidebar "Alexios Iii'S Camp" / "Empire Of Trebizond": akar = nama rail dari pin lewat `str.title()`; kini `mapstyle/panel_gate.rail_name` (angka Romawi kapital semua, possessive 's kecil, kata fungsi of/the/de/aux/dll kecil kecuali awal), caption/config rail apa adanya. Scan episode penuh Blok 1–21: tepat 3 entri rail berubah — B8-20 "Alexios III's Camp", B9-06 "Empire of Trebizond", B20-15 "La Roche-aux-Moines" (caption berangka Romawi/possessive seperti Isaac II, George III, Suleiman II sudah benar, tidak disentuh). Bukti frame: `~/workspace/render-separuh2-20261220/bukti/sesudah-F1-sidebar.jpg` (B8-21, sidebar terbaca "Alexios III's Camp"). Skill map-timeline v0.3.60.
- [x] T1 panel still B7-13 menutup pin Mirebeau + cincin kontak + ujung panah: akar = tidak ada slot lolos semua obstacle, last-resort meminimalkan overlap TOTAL di lantai 440 (overlap 112.951 px). Kini obstacle keras (pin event, titik kontak siege/contact X, panah + ujungnya, shield/pasukan, war platoon/panah/kontak; `panel_gate.HARD_KINDS`) wajib bersih: pass keras saja (label pin/nama baked lunak, transisi kamera bukan obstacle panel) → slot 440 yang sudah bersih subjek keras dipertahankan → menyusut di bawah lantai 440 sampai 320 hanya bila semua slot 440 menutup subjek keras → last-resort overlap keras dulu. B7-13 kini panel 320 kiri-bawah, hard_overlap 0, soft 0; pin + X kontak + busur siege + ujung panah terlihat. Bukti: `~/workspace/render-separuh2-20261220/bukti/sesudah-T1-B7-13.jpg`. Gate: panel menutup subjek keras = FAIL keras engine (`hard_overlap_px > 0`, kecuali war_delay; baris `STILL-HARD FAIL` di log render, `--gate` exit 2), overlap lunak = warning; laporan slot `slot_pass`/`hard_overlap_px`/`soft_overlap_px` per shot. Skill map-timeline v0.3.60. Vonis mata Skipper atas panel menyusut belum.

## Temuan review Opus video separuh 2026-12-20
- [x] B11-03 kilas balik salah tahun peta: layar c.1187–1189 tetapi wash snapshot 1205 (Thrakia Latin, Nicaea terpisah, padahal Bizantium) — `year_dec: 1188.0` di data-shot blok11; gate preflight snapshot_pin diperkeras (warn tanpa year_dec, ERROR untuk kilas balik eksplisit); aturan masuk skill atlas-chronicle-engine; preflight Blok 11 bersih + uji negatif gate ERROR; frame bukti gagal OOM saat render serial jalan, verifikasi visual menyusul dari render Blok 11

## QA akhir episode penuh 2026-12-21 (perintah Skipper: perbaiki dua ERROR snapshot_pin)
- [x] B3-02 kilas balik 1195 (chip 1195→1203, caption "Isaac II: deposed and blinded, 1195", snapshot Blok 3 = 1203) — `year_dec: 1195.0` di data-shot blok03.
- [x] B16-01 adegan kini 1208 (chip 1198→1208, VO "In 1208 ... ten years before", snapshot Blok 16 = 1209) — `year_dec: 1208.0` di data-shot blok16; 1198 hanya sebutan, bukan tahun peta.
- [x] Gate snapshot_pin: chip rentang cocok bila tahun peta cocok dengan salah satu ujung; uji negatif (year_dec dilepas → ERROR) + preflight bersih sesudah dipulihkan; aturan masuk skill atlas-chronicle-engine.
- [x] Render ulang Blok 3 + Blok 16 saja 1280×720 (Blok 3 exit 0; Blok 16 resume sesudah VM restart, exit 0), rakit ulang episode penuh QA PASS + CREDITS PASS, frame bukti B3-02/B16-01 di render-final-1280-20261220/bukti/; file final 794.594.657 byte sha256 5c73705b…b3bb, −16,1 LUFS, TP −1,0.

## Pembersihan sampah skill + aturan still ep2 (2026-12-21, vonis Skipper)
- [x] Aturan still ep2 masuk story-and-shots/map-timeline/atlas-chronicle-engine; ep1 apa adanya, tidak render ulang still.
- [x] Aturan panel still 860bd74 (vonis Skipper 2026-12-21 13:40 panel ep1 kurang banyak): diagnosis frekuensi/%layar + jeda antar-panel >45 dtk peringatan / >90 dtk wajib alasan satu rumah di story-and-shots §"Aturan still episode 2+"; lag kata kunci ≤1 dtk; angka target usulan Kowalski menunggu vonis mata contact sheet ep2.
- [x] Rumah kanonik repo: script-forge v3.0.0, story-and-shots v1.2.0; map-collage-events diarsipkan ke docs/arsip/ sesudah aturan hidup diangkat.
- [x] Gate FAIL dikeraskan di engine — SELESAI 2026-12-21 sesudah rakit final ep1 (preflight --episode N, ep1 legacy warn, ep2+ ERROR; uji tools/test_gate_ep2.py 33/33 PASS sesudah lane A; preflight ep1 exit 0):
  - [x] Selingan: war aksi_cerita <=3 dtk sesudah kontak diizinkan, antarblok/statis 3-4 dtk, pelanggaran ERROR.
  - [x] Lubang "still belum ada selalu warn" ditutup: still terdaftar tanpa file = still_file ERROR (preflight + shot_plan ep2+).
  - [x] Lint alasan jeda antar-panel >90 dtk: alasan_jeda_still enum wajib ep2+, jeda antar-panel >45 dtk warn (ambang 45, bukan 60).
  - [x] Panel terikat kata kunci VO: panel_kata_kunci+panel_start_dtk, engine still_in memakainya, belum terikat = warn, kata kunci tidak di VO = ERROR.
  - [x] Shield negara/pasukan FAIL: shield_kind/shield_pos ERROR.
  - [x] Landscape war: keberadaan wajib (preflight), overlap pin/blok/tag FAIL default engine (config ep1 landscape_gate warn eksplisit agar reproduksi ep1 tidak berubah).
  - [x] Still war aksi_cerita: enum wajib ep2+.
  - [x] Skema shot plan pohon produksi ep2+: episode/babak/blok per shot, still.jenis enum, teks_selingan pembuka blok + sumber quote.
  - [x] qc_*/cek masa + log-usage: tools/cek_qc_log.py --final FAIL.
  - [x] Subtitle + loudness gerbang rakit final: loudness -16+-0,5 FAIL perakit; subtitle cue >2 baris ERROR preflight ep2+ dan FAIL rakit bila targets.subtitle_gate='fail'.
  - [x] Deny-list label periode: entri ep2 (Yuan 1271 terverifikasi; Ilkhanate/Golden Horde perlu-cek), label anakronis terverifikasi di teks shot ERROR.
- [x] PYTHONHASHSEED: FAIL dicabut — uji 2026-12-21 Blok 10 war+region 4 seed piksel-identik, render final tanpa seed sah; yang tinggal assert opsional determinisme, bukan gate FAIL.
  - [x] Daftar gate tunda ini dirujuk dari `docs/CHECKLIST-SERAH-TERIMA.md` §G (pembersihan 2026-12-21).

## Saran rasa Opus episode 2 dicatat ke skill (2026-12-21, perintah Skipper 14:32 WIB)
- [x] Tiga perbaikan rasa Opus (review rasa ep1 2026-12-21 §9) dicatat atas perintah Skipper, ditandai saran Opus bukan aturan Skipper (panel/jeda napas tetap aturan Skipper sendiri, satu rumah story-and-shots §"Aturan still episode 2+"): (1) disiplin nama + larangan cerita ulang dan (3) hook/akhir berbentuk adegan di script-forge `references/atlas-chronicles.md` §G (+ pointer §5.3 butir 11); (2) arsitektur napas menempel babak + blok terberat jangan menit 50+ di story-and-shots §"Arsitektur napas dan blok episode 2+". Episode 1 apa adanya, tidak diubah/render ulang.
- [ ] Terapkan ke episode 2 sebelum kunci naskah: audit draft/kerangka ep2 terhadap §G script-forge (pemeran utama per blok, tokoh sekali lewat jadi peran, callback satu kalimat, ejaan VO=label, 60 dtk pertama Blok 1 taruhan adegan, epilog maks 5–6 ekor + rekap dunia + jembatan ep3) dan arsitektur napas/blok story-and-shots (jeda napas summary peta dunia tiap pergantian babak, blok terberat tidak di menit 50+); penyimpangan beralasan dicatat di kerangka.

## Shield/river/border polos semula/tanpa ring 2026-12-22 21:52 WIB, floral dibatalkan 22:07 WIB
- [x] Shield negara terverifikasi/polos (Abbasid hitam, Mongol putih, Mosul polos wash), legend tanpa Shield, river curve Chaikin, border legend+inset plakat subtitle radius8 (22:08/22:10, menggantikan polos semula 22:07), ring kota penting dihapus; engine label_hierarki/landscape/frame_furniture, config 24 blok + episode yaml, gate shield_river_plakat, skill map-timeline/story-and-shots/atlas-chronicle-engine/video-qa, keputusan.
- [x] Koreksi 21:59: ukuran shield dikembalikan persis lama (frame region contoh 50×61 px/1080p, posisi lama, tanpa garis dalam baru); engine w/h caller tidak berubah.
- [x] Label ZENGID frame 1257 salah entitas — SELESAI vonis MOSUL 2026-12-23 06:02: (Mosul di bawah Lu'lu' 1234–1259): perbaiki data/label peta produksi, jangan hanya shield.
- [ ] Tamga Hulagu: verifikasi bentuk dari gambar koin/seal sebelum dipakai; sampai itu Mongol putih polos.

## Regrading warna map acuan war/micro 2026-12-22 23:19 WIB
- [x] World/region/tactical digrade tan-sepia acuan war350+micro10 (war/micro tidak digrade ulang), isi inset parent ikut digrade, plakat furniture dilindungi, luar plat putih tetap; renderer mapstyle/regrading_war_micro.py, config 24 blok + episode yaml, gate regrading_war_micro ERROR ep2+, skill map-timeline/story-and-shots/video-qa/atlas-chronicle-engine, keputusan; acuan contact-sheet-lima-level-regrading-20261222.png.
- [ ] Integrasi grade ke jalur render produksi (block_engine masih layout ep1) sebelum produksi ep2 dirender dari engine.
- [x] Label ZENGID frame 1257 salah entitas — SELESAI vonis MOSUL 2026-12-23 06:02: (Mosul di bawah Lu'lu' 1234–1259) tetap terbuka, tidak beres oleh regrading.

## Sea region = warna sungai war 2026-12-22 23:24 WIB
- [x] Sea region (Mediterania/Persian Gulf/Dead Sea) direcolor ke warna sungai war (212,197,164) skala luminansi; label/garis pantai/wash pink/furniture/inset world utuh; median sea inti (246,224,182)->(213,198,165), diff luar polygon sea 0 (frame contoh polygon+terang, produksi land mask asli).
- [x] Propagasi: mapstyle/sea_region.py + config 24 blok + episode yaml + gate sea_region ERROR ep2+ + tes + 4 skill + keputusan.

## Judul skala 90% di bawah border + sea kebiruan region/tactical 2026-12-22 23:26 + 23:29-23:30 WIB
- [x] Judul divider skala 0,90 menyeluruh (font31 tinggi92 padding81 ornamen43) digeser y8->y62 di bawah tepi dalam border floral atas (~y56), rect Act 2 x585-1335 y62-154 center x960 kanan maks x1528; format Act {babak}. {arc}: {blok} ({tahun}) tetap + Prologue/Epilogue: {blok} ({tahun}); label keep-out Maragheh/Kirkuk digeser ke bawah garis judul.
- [x] Sea kebiruan (172,196,201) pale blue-grey region+tactical menggantikan sungai war (212,197,164); inset parent ikut bila sea tampak (inset world region, inset region tactical); median sea region (246,224,182)->(175,197,201), inset world ->(173,197,200), inset tactical ->(184,203,203), B>R; map utama tactical contoh daratan sea tidak tampak dicatat jujur; label PERSIAN GULF terbaca, tekstur sea dipertahankan.
- [x] Propagasi: frame_furniture.py + sea_region.py + config 24 blok + episode yaml + gate judul_atas_region/sea_region ERROR ep2+ (model lama ditolak) + tes + 4 skill + keputusan.
- [x] Label ZENGID frame 1257 salah entitas — SELESAI vonis MOSUL 2026-12-23 06:02: (Mosul di bawah Lu'lu' 1234-1259) tetap terbuka, tidak beres oleh judul/sea ini.

## Micro denah castle 2026-12-22 23:33 WIB
- [x] Castle/building micro = denah datar tampak atas (dinding keliling, menara persegi, gerbang, blok atap/footprint, jalan, jembatan datar), bukan kastel piktorial; bentuk terkunci semua zoom micro, zoom micro tetap 10 km terkunci (frame contoh 20 km bukan vonis zoom).
- [x] Frame micro-baghdad-denah-castle-20261222.png + contact-sheet-micro-denah-castle-20261222.png; config 24 blok + episode yaml + data-shot B4-09/B4-10 + gate castle_micro ERROR ep2+ + tes + 4 skill + keputusan.
- [ ] Integrasi renderer denah castle ke render produksi; posisi pasukan schematic BELUM VERIFIED.

- [x] Sea lembut penuh + world parchment (Skipper 23:40-23:43): bercak keputihan dekat subtitle/legend = patch clone frame contoh, dibersihkan (produksi redraw, patch persegi dilarang terbaca); sea (172,196,201)->(188,206,209) fill penuh dalam mask, level world+region+tactical, lubang krem region 113260->3693/128799, median world/region/inset (188,206,209); acuan world-parchment-sea-lembut-penuh + region2000-sea-lembut-penuh + contact-sheet-sea-lembut-penuh 20261222.

**Update sea wash opacity (Skipper 2026-12-22 23:50-23:52):** "Iya lembut tapi opacitynya kurangin dikit dan dibuat wash fill bukan solid fill" + cek fill laut. Sea world+region+tactical kini **wash cat air, bukan solid**: pigmen (172,199,217), opacity rata-rata **0,75** (variasi frekuensi rendah deterministik +-0,10 + pooling pigmen dekat pantai), tekstur parchment tembus (std luminansi inti sea region 6,15 solid -> 11,57 wash), hasil median region **(189,205,209)** B>R, inset world (190,203,202), inset tactical (190,207,215), world (191,204,203). Cek fill: cakupan tetap penuh di dalam mask -- 93,8% piksel terang sea B>=R, sisa krem 4,46% adalah highlight tekstur/tepi pantai (Dead Sea polygon contoh memuat tepi darat 15,9%, produksi land mask asli), label PERSIAN GULF terbaca. Model `sea-kebiruan-lembut-wash-opacity-region-tactical`, gate `sea_region` menolak model solid penuh lama. Acuan region2000-sea-wash-opacity-20261222.png + tactical1000-sea-wash-opacity-20261222.png + world-parchment-sea-wash-opacity-20261222.png + contact-sheet-sea-wash-opacity-20261222.png.


## Perbaikan repo sesudah review skill editor 2026-12-23 (Skipper: "Oke perbaiki repo punya kita")
- [x] Gate QC piksel `mapstyle/pixel_qc.py` + `tools/test_pixel_qc.py`: diff furniture 0 di luar rect+12px, label vs inset/legend/judul/subtitle + area aman, sisa ring castle, patch keputihan dekat subtitle/legend, sudut putih, shield polos berpattern (cross) tertangkap; tes sintetis PASS. Heuristik patch = temuan mata, bukan vonis mutlak.
- [x] Data ZENGID/Mosul 1257: deny-list `not_after` 1233 (engine + ep2), polity-override wash Zengid dibuang 1251-1259 diganti label MOSUL geometri polygon snapshot di kotak label (shield polos wash); tes ZengidMosul1257 di test_visual_sisa lolos (1257 ditolak, sebelum 1234 tidak terlarang, MOSUL lolos). Snapshot Cliopatria eksternal masih bernama Zengid Dynasty; cabang Sinjar tidak dilabeli dari polygon ini; batas schematic.
- [x] Indeks anti-basi `skills/map-timeline/ATURAN-AKTIF.md` + banner SKILL.md: aturan aktif + 26 hal digantikan/dibatalkan; kunci Skipper > ATURAN-AKTIF+config+gate > riwayat.
- [x] Beat map Blok 4 terukur `tools/beat_map.py` + `data-shot/beat-map-blok04.json`: 17 shot, 314 kata VO, estimasi 145,73 dtk (VO 142,73 + jeda 3), info baru 15, cue terencana 0 — peringatan audio masih kertas (BGM/SFX kosong). Diagnosis pra-VO, bukan gerbang/aturan; tes PASS.
- [x] String basi config dibersihkan (judul tinggi108, laut dasar ditandai digantikan sea wash) 24 blok + episode yaml; `test_gate_ep2.py` jalan dari direktori mana pun; komentar micro 10 di visual_gate.
- [ ] Integrasi render produksi dari base/data kita + klip Blok 4 utuh ber-VO/BGM/SFX vonis mata/telinga Skipper (jalur fix terpisah, belum diklaim beres oleh perbaikan ini).

## Vonis MOSUL 2026-12-23 06:02 WIB (Skipper: "MOSUL oke, warna wash lama dipertahankan. Commit perubahan lokalnya.")
- [x] Label MOSUL (pengganti ZENGID salah entitas 1257, shield polos) divonis oke; warna wash lama dipertahankan sesuai vonis, bukan kunci warna baru terpisah.
- [x] Override Mosul disambungkan ke 24 config episode 2 (`polity_override_file: data/polity-override.json`); acuan region2000-mosul-fix-20261223.png + crop-mosul-sebelum-sesudah-20261223.png.
- [x] Push paket kunci atas perintah Skipper 2026-12-23 07:22, HEAD 2fbdc84 terverifikasi remote.

## Vonis world tanpa border oval 2026-12-23 06:13 WIB (Skipper: "Oke")
- [x] Border oval globe world dihilangkan, warna laut menyatu satu sampai tepi frame (selection sea wash `~land` seluruh frame dari land mask asli, meridian tepi tidak digambar; bukan masking PNG jadi); acuan world-tanpa-border-oval-20261223.png.
- [x] Propagasi: sea_region.py + renderer world + config 24 blok + episode yaml + gate sea_region menolak border oval ep2+ + skill map-timeline/ATURAN-AKTIF.
- [x] Push paket kunci atas perintah Skipper 2026-12-23 07:22, HEAD 2fbdc84 terverifikasi remote.
- [ ] Label/wash world masih data ep1 1204; produksi ep2 redraw dari data 1258.

## Vonis sea world D 2026-12-23 07:04 WIB (Skipper: "D")
- [x] Sea world = kandidat D tonality land micro (acuan 245,217,169; hasil 242,215,167; pigmen wash 248,219,170 opacity 0,75 layer land-mask; tidak kebiruan, menyatu sampai tepi frame, tanpa border oval); acuan world-sea-landmicro-d-20261223.png.
- [x] Propagasi: sea_region.py + config 24 blok + episode yaml + gate sea_region menolak pigmen lama + skill map-timeline/ATURAN-AKTIF; inset WORLD region/tactical ikut parent world sea D.
- [x] Land region/tactical DOSIS +1 terkunci vonis Skipper 2026-12-23 07:10 "Dosis + 1" (paling dekat land micro 245,217,169: region 243,218,170 dE1,2; tactical 242,219,171 dE2,1); coklat1/2/3 + kandidat land micro tidak dipilih.
- [x] Push paket kunci atas perintah Skipper 2026-12-23 07:22, HEAD 2fbdc84 terverifikasi remote.
- [x] Push paket kunci atas perintah Skipper 2026-12-23 07:22, HEAD 2fbdc84 terverifikasi remote.
- [x] Touchup land-sea world opsi D dosis naik 1,25 terkunci vonis Skipper 2026-12-23 07:17 (renderer render(touchup_land_sea=1.25): land olive gain 0,925/0,950/0,925 selection LAND_MASK + pantai sepia 84,64,42 alpha 219 UW+1; sea D utuh 243,215,168, land interior 217,201,146); inset WORLD region ikut world final; acuan world-touchup-d-naik-final-20261223.png.
- [x] Push paket kunci atas perintah Skipper 2026-12-23 07:22, HEAD 2fbdc84 terverifikasi remote.

## Vonis push paket kunci 2026-12-23 07:22 WIB (Skipper: "Oke push ini kunci")
- [x] Push branch muse-engine-lanjut-20261218 atas perintah eksplisit Skipper: eb5c186 MOSUL + 9150ea0 border oval + aa60f88 sea world D + 0513796 dosis +1/range coklat RGB + f3092d5 touchup D dosis naik (di bawahnya 4d32ae4).
- [x] Hunk lama EDGE_AA di block_engine.py tidak ikut push, tetap lokal belum ter-commit.
- [x] Tidak merge, tidak hapus branch; branch remote tetap tepat 3.
