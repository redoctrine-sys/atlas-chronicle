# Checklist perbaikan 1204 — lengkap
Sumber: catatan Skipper 2026-12-18, review frame Code pass 1+2
(198 confirmed, 21 wrong, 11 unsure, 38 temuan baru), konsultasi Code,
review Opus, izin landscape Skipper 15.00 WIB.
Perbaikan Sonnet saja, jangan Opus. Tes contact sheet sebelum render video.

## A. Aturan Skipper dari review draf
- [ ] Transisi world map prolog ke fullscreen still, begitu pula ke epilog
- [ ] Transisi B1 ke B2 fullscreen sesudah peta Zara ke Mongol, berdasar durasi
- [ ] Aturan fullscreen: durasi tersisa + peta tidak berpindah sekian detik
- [ ] Porsi peta diganti still fullscreen bila tidak ada perpindahan/lokasi
- [ ] Nama lokasi boleh transisi still fullscreen
- [ ] Still di peta bila durasi kalimat-kejadian tidak terlalu panjang
- [x] Shield 2 opsi: negara di ibu kota saja, atau pasukan beraksi
- [x] Shield tokoh tanpa perang/pasukan/negara tidak sah, 213 dicabut
- [x] Kata kerja serangan penanda pasukan, contoh Philip menyerang John
- [ ] Konflik internal tanpa pasukan: tanpa shield, pakai still fullscreen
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
- [ ] Peta statis 12-24 detik kandidat fullscreen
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
- [x] Gate legend di engine (keras: data-sheet/duplikat/baris berlebih FAIL, 0 false-positive 87 baris 21 blok; 14 baris basi simbol tak digambar tetap WARNING karena disaring sebelum tampil; preflight ERROR exit 2 kategori sama)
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
- [ ] Still fullscreen: rail, lencana AI, subtitle, ambang pasti, sumber still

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
- [ ] Keputusan tanggal 22 Des tetap atau mundur
- [ ] Keputusan pembagian render PC atau Muse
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
- [ ] Tag tumpang tindih/terpotong world map + tepi frame (B7-01, B8-17/24, B9-01, B16-01/17, B17-01, B19-01, B12-03/06, B20-13)
- [ ] War B8-05..08 peta pucat/kosong (terrain+pasukan terlihat di sheet; vonis Skipper)
- [ ] B6-04 legend Army shield tanpa shield terlihat
- [x] Crop fullscreen B19-15: cover crop aspek dijaga + still_focus [0.5,0.55] (sebelumnya pipih 34%); pin/tag TOULOUSE tepi atas belum
