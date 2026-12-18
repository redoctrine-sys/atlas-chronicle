# Tanggapan konsultan engine atas "Rencana perbaikan skill + engine 1204" (18 Des 2026)
Konsultasi saja. Tidak ada kode diubah, tidak ada render. M14 tetap ditahan.
Dasar: baca kode engine-medan-gate (e1b2aa4): block_engine.py, mapstyle/kit.py, engine.py, terrain_background.py. Estimasi jam = perkiraan kasar Code (±50%), bukan hasil ukur.

## 1. Garis besar
Arah rencana benar. Tapi akar masalah teknis sedikit berbeda dari yang ditulis, dan urutannya sebaiknya dibalik: dulu yang murah dan berisiko rendah (data/label/gate teks), pipeline gambar peta belakangan dan sekali saja.

## 2. Yang benar / salah secara teknis
BENAR
- Relief dinormalisasi per frame: kit.py render_base `sc = 1/percentile(grad[land], 90)` dihitung dari tampilan saat itu. Zoom/area beda -> kontras relief beda. Ini sebab nyata tekstur melompat.
- Pohon/simbol latar bergantung pada layar: Placer(keep, seed=16/17) memakai topeng `keep` per view, dan mottling `noise(35*S/2, 11)` ada di koordinat piksel. Jadi pohon/bintik bergeser antar shot dan level.
- Rail header + bungkus teks timeline: sudah di e63371c (belum dirender). Kotak still satu layer: c7c6691. Benar.
- Gate baru lebih baik sebelum render. Setuju penuh.
SALAH / PERLU DIKOREKSI
- "Peta digambar ulang per shot per level sebagai gambar utuh": kurang tepat. render_base sudah SATU pipeline untuk region/tactical/war. Bedanya: palet (sage region vs beige tactical/war), `gain` per level, normalisasi per frame, noise/Placer di ruang layar. Perbaikan lebih sempit dari "satu gaya dasar": (a) gain/normalisasi tetap per level, (b) noise dan penempatan pohon berbasis koordinat geografis, (c) palet sage vs beige itu KEPUTUSAN EDITORIAL Skipper, bukan bug.
- "Label wilayah sadar tahun: snapshot dipakai juga untuk label, bukan hanya wash": label SUDAH berasal dari snapshot Cliopatria yang sama. Anakronisme datang dari (1) aturan 25.17 `near_year_tol` default 5 tahun di clio_dicts_for: polity yang mulai/berakhir dalam ±5 tahun tetap ditampilkan (LATIN EMPIRE 1204 muncul di 1203, MONGOL 1206 di 1201-1205), (2) batas tahun data Cliopatria itu sendiri, (3) kota/label lain dari daftar kota (BUDAPEST: kemungkinan daftar kota, belum saya verifikasi). Perbaikan = tolerance 0 untuk label, deny-list per tahun lewat SHORT=None / polity_override (sudah ada, bisa diberi from/to), bukan mesin baru.
- ZENGID di Armenia/Azerbaijan: hipotesis saya, jangkar label multi-poligon memakai pusat gabungan semua bagian (bisa jatuh di luar wilayah inti). Cek dulu: pakai bagian terbesar, bukan centroid gabungan. Bila benar, satu perbaikan kode menyelesaikan beberapa label salah tempat (ZENGID, LOHARA?). Belum dibuktikan.
- "Wash tumbuh" (Temujin, Normandia, Rum, Jin): tidak perlu animasi. polity_override sudah mendukung `from`/`to` per periode; cukup geometri per periode di data (kerja Muse), bukan fitur engine baru.
- Gate "konsistensi antarshot dengan cek piksel": rapuh dan lambat. Ganti: dibuat konsisten secara konstruksi (seed geografis), lalu uji sederhana: render 2 shot zoom sama, bandingkan hash relief/wash. Jangan jadi gate wajib semua frame.
- Data shot "army true/false ditandai Muse": tak perlu manual. Turunkan otomatis dari teks VO (army/armies/troops/soldiers/forces/host/pasukan) + kolom override. Mengurangi kerja tangan dan salah tanda. Kata kunci jadi gate: shield tanpa kata = fail.
- Temuan pass 2 yang bersifat sejarah (MAMLUK 1203, SIND-HABBARI, GAHADAVALA, ZENGID/LOHARA lokasi, CHAUHAN di Delhi) berasal dari pengetahuan Opus dan BELUM diverifikasi. Jangan jadi daftar larangan keras sebelum Muse/Skipper cek ke Cliopatria + sumber. Pass 2 juga menandai UNSURE 11 butir dan satu artefak contact sheet (label nama file menutup pojok kiri atas) yang membuat banyak klaim "tag terpotong" palsu: gate terpotong harus berdasar bounding box di kode, bukan mata.
- Bagian A "Landscape selalu ada di semua level": boleh jadi aturan skill, tapi Skipper menunda pelaksanaan. Di bagian E langkah 5 mencantumkan engine item 9 (landscape): harus tetap menunggu perintah Skipper.

## 3. Urutan yang saya usulkan (mengubah E)
Prinsip: perubahan di mapstyle/engine.py atau kit.py (cache key memuat engine.py + layer + data) mengosongkan SELURUH cache. Lakukan sekali, di akhir, digabung. Gate/label/data cukup di block_engine.py/config/data (invalidasi hanya shot terdampak, atau tidak sama sekali).
- P0 (murah, tanpa sentuh pipeline gambar): tools/preflight (gate teks tanpa render, hitungan detik), label tolerance 0 + deny-list, gate anakronis, gate shield-kata-army, gate legend, gate panah-berkepala dari data, data override wash (Muse). Menutup sebagian besar top-10 pass 2.
- P1 (layout): mode still fullscreen, penempatan still menghindari zona (pin, blok pasukan, panah, tag; zona hindar sudah ada di terrain layer), clamp tag/shield ke tepi, kepala panah selalu searah rute. Investigasi ghost patch.
- P2 (pipeline, SEKALI): gain/normalisasi tetap per level, noise dan pohon berbasis geografis, transisi zoom satu perilaku. Ini membatalkan semua cache.
- Setelah P2: frame contoh per pola (B2-02, B4-12, B6, B10 Normandia, B21-07) dinilai Skipper -> baru M14.
- P3 landscape: hanya setelah Skipper bilang.
Alasan membalik urutan rencana (konsistensi di nomor 1): ia paling mahal, paling berisiko, dan memicu render ulang penuh; sementara label/wash/shield/legend/panah memberi perbaikan terbesar dengan biaya kecil dan bisa dites tanpa render.

## 4. Estimasi usaha per bagian engine (jam kerja Code, kasar)
| Item rencana | Isi | Estimasi | Catatan |
|---|---|---|---|
| B2 label tahun | tol 0, deny-list, jangkar multi-poligon, gate | 3-5 | + data Muse (verifikasi sejarah) |
| B3 wash tahun | geometri per periode di polity_override | engine 1-2, data Muse banyak | tanpa animasi |
| B5 shield gate | turunan VO otomatis + gate + legend hanya simbol tampil | 3-4 | |
| B6 panah | kepala searah rute, rute selalu berkepala, gate di data; sumber kedip B4-09 perlu diselidiki | 6-10 | gate dari data/sudut, bukan piksel |
| B4 still fullscreen | mode shot baru, aturan durasi, transisi prolog/epilog/antar blok, rail+subtitle tetap? | 8-12 | butuh spesifikasi Skipper: rail dan lencana AI di fullscreen? |
| B7 still tidak menutup subjek + ghost | pemilihan slot memakai zona hindar, investigasi ghost (diduga varian peta tanpa nama vs fade) | 8-14 | ghost belum diketahui sebabnya |
| B10 tag terpotong/tumpang | clamp tepi + resolusi tumpuk | 6-10 | berbagi solver dengan B7 |
| B1 konsistensi | gain tetap, noise geografis, pohon kisi geografis dengan ranking penipisan (titik tampil bila rank < kerapatan level, agar subset konsisten antar zoom), transisi | 14-22 | membatalkan seluruh cache; palet = keputusan Skipper |
| B9 landscape | setelah B1; terrain_background.py (belum di-commit) dibuat ulang memakai seed geografis | 8-12 | ditunda |
| Gate C teks (anakronis, shield, legend, panah, tag bbox) | | 5-8 | di preflight |
| Gate konsistensi piksel | | 6-8, tidak disarankan | ganti uji dua-shot |
Total engine tanpa landscape: ~55-85 jam. Render M14 tetap ±9,5 jam serial; tiap perubahan P2 menghapus cache sehingga jumlah putaran render harus diminimalkan: satu kali.

## 5. Terlalu besar / bisa disederhanakan
- B1 jangan "satu gaya dasar semua zoom": cukup tetapkan gain dan normalisasi per level + seed geografis. Palet tetap per level kecuali Skipper memutuskan lain.
- B2 dan B3 sebagian besar pekerjaan DATA, bukan engine.
- B7 dan B10 satu solver tata letak, bukan dua pekerjaan.
- Gate konsistensi piksel: buang, ganti uji dua-shot sekali pakai.
- Data shot D: kolom army otomatis dari VO; Muse cukup menandai mode peta/fullscreen/panel dan override.

## 6. Risiko terhadap engine-medan-gate (branch final)
1. Cache: edit mapstyle/engine.py atau kit.py membatalkan semua cache dan semua frame contoh sebelumnya. Jangan ubah dua kali.
2. Branch final memuat 4684de2 (medan Muse), rail fix, simbol H, gate sea-as-land. Saran: kerjakan di cabang baru dari engine-medan-gate (mis. engine-perbaikan-1204), jangan langsung di engine-medan-gate; gabung hanya setelah preflight + gate hijau dan Skipper menilai frame contoh. Pertahankan engine-medan-gate sebagai kandidat final yang dapat dirender kapan saja.
3. Gate hanya ditulis pada render blok penuh: ONLY_SHOTS tidak menulis bagian `gates` dari engine_report.json. Karena itu preflight terpisah penting, dan frame contoh via ONLY_SHOTS tidak membuktikan gate.
4. Gate baru yang keras bisa memblokir seluruh blok (exit 2) karena data lama; mulai dalam mode peringatan, naikkan ke fail setelah data bersih.
5. terrain_background.py + kait di block_engine.py masih belum di-commit dan memakai seed layar; akan ditulis ulang di P3, jangan digabung dulu.
6. Perubahan label/wash dari pass 2 harus diverifikasi sejarahnya sebelum masuk deny-list agar gate tidak menghukum label yang benar (contoh pass 2: ENGLAND di Gascony ternyata benar).

## 7. Keputusan yang dibutuhkan dari Skipper
- Palet sage region vs beige tactical/war: dipertahankan atau disatukan?
- Fullscreen still: rail dan lencana AI tetap tampil atau tidak? Subtitle tetap?
- Landscape tetap menunggu perintah (bukan bagian P0-P2).
- Setuju satu putaran render M14 setelah P0-P2 dan frame contoh?
