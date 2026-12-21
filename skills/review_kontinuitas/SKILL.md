---
name: review_kontinuitas
description: "Periksa kewajaran isi frame hasil generate terhadap cerita, lembar fakta, dan shot bersaudara; lapis QC episode map-timeline (satu gaya Delacroix, peta v4, layout v6.5, anakronisme still panel)."
---

# Review Kontinuitas (v1.0.1)

> **SUPERSEDED 2026-12-21 (pembersihan sampah skill, vonis Skipper):**
> doktrin seleksi lama di bawah — target durasi, bobot D×I×V, kuota arc/
> persen VO kaku, benang Mongol/Konstantinopel sebagai doktrin, fullscreen
> 12 adegan besar, panel bawah-kiri, wash 0,16/0,38 — TIDAK berlaku untuk
> Atlas. Yang berlaku: audit kelengkapan arc wilayah-per-wilayah,
> signifikansi+ironi terang+hidup orang biasa, durasi mengikuti cerita,
> diagnosis bukan gerbang (story-and-shots), selingan 3–4 dtk, panel
> 560×315 dinamis, wash 0,20/0,55 hanya wilayah dibahas menyala penuh.
> Shield hanya negara di ibu kota atau pasukan beraksi perang.
> Label wilayah memakai nama zaman shot (mis. IBERIA, LANGUEDOC,
> PATRIMONY OF ST PETER, DELHI SULTANATE), bukan nama modern.

> Rumah kanonik: repo atlas-chronicle `skills/review_kontinuitas`. Keputusan & pertimbangan: `docs/KEPUTUSAN-DAN-PERTIMBANGAN.md`; serah terima: `docs/CHECKLIST-SERAH-TERIMA.md`.

v1.0.1 (2026-12-15, sisa review Duet 132362e): posisi panel still **560×315 posisi dinamis per shot** (keputusan Skipper, menggantikan panel CK 830×467).

Review kontinuitas adalah pemeriksaan kewajaran ISI frame terhadap cerita, lembar fakta, dan shot bersaudara — pekerjaan script supervisor di produksi film. Jalankan pada setiap gambar produksi dan frame sampel per blok **sebelum render final**; pemeriksaan file hasil akhir sesudah render/rakit milik video-qa (lihat batas di bawah).

- Bedakan tiga gerbang yang saling melengkapi: audit piksel mengukur WARNA dan mood (porsi hangat/dingin, saturasi, kepadatan tepi), gerbang konsistensi mengukur IDENTITAS tokoh utama terhadap sheet terkunci, review kontinuitas mengukur apakah isi gambar MASUK AKAL untuk adegannya.

- Sambungan hasil rakit (identitas, geografi, cahaya, arah gerak, suara di sambungan antar-blok) milik video-qa; skill ini memeriksa isi dan kontinuitas antar-shot/antar-blok sebelum render final.
## Batas dengan video-qa (dipertajam 2026-12-21, vonis Skipper)

Satu cek satu pemilik; tidak ada kewajiban dobel yang sama persis di
kedua skill.

| | review_kontinuitas (skill ini) | video-qa |
|---|---|---|
| Kapan | **Sebelum render final** — aset, contact sheet, frame sampel per blok | **Sesudah render/rakit** — file episode/blok hasil akhir |
| Miliknya | Kontinuitas antar-shot/antar-blok: cerita masuk akal, wash/label menurut fakta & zaman, cek masa/anakronisme still, gaya & wajah/glif still, transisi antar-shot direncanakan benar | Hasil akhir: frame QC berkala, loudness/true peak, subtitle, sambungan antar-blok (frame hitam/ghost), gate credits `--final`, klaim layar vs VO, sinkron panel–rail–narasi ter-render |
| Bukan miliknya | Loudness, subtitle ter-burn, sambungan hasil rakit, credits gate — itu video-qa | Mengulang cek masa/wajah/glif/gaya still yang sudah divonis di sini — cukup verifikasi label kredit/AI terlihat di frame akhir dan putusan review ini terlampir |

**Serah terima:** review ini menyerahkan daftar putusan per shot/still
(LULUS/PERBAIKI/GAGAL + cacat yang diterima Skipper sebagai keputusan,
bukan kelulusan) ke video-qa sebelum render final. Cacat isi yang baru
ketahuan video-qa di hasil akhir dikembalikan ke sini sebagai temuan
kontinuitas (diperbaiki di data/aset + skill), bukan divonis ulang
sebagai cek baru di video-qa.


## Pencegahan: aturan hidup di hulu, bukan di review

- Kualitas dibangun di titik pembuatan, bukan disaring di akhir; review adalah jaring pengaman terakhir karena generator stokastik tetap bisa drift meski semua kunci terpasang. Jangan jadikan review rumah aturan: setiap kegagalan baru yang tertangkap harus melahirkan kunci di hulu, bukan sekadar item cek baru.

- Rumah hulu aturan kontinuitas ada tiga: (1) KEPUTUSAN di scene plan — siapa yang muncul termasuk figuran beserta jenjang/usia mereka, kondisi lingkungan menurut lembar fakta, dan LOKASI tokoh di dalam cerita pada beat itu, diputuskan sebelum produksi; (2) PANEL LINEUP di character sheet — semua tokoh berulang berjejer satu garis tanah dengan tinggi relatif benar dan catatan heads tall, menjadi acuan sizing semua generate; (3) BLOK KUNCI WAJIB di setiap prompt adegan — prompt tanpa blok ini dinyatakan belum lengkap dan tidak boleh di-generate.

- Nyatakan kunci-kunci di bawah ini secara eksplisit di blok prompt itu, karena generator secara default mendiversifikasi figuran dan melebih-lebihkan kondisi.

- Kunci seragam dan usia figuran sesuai jenjang konteks adegan (mis. SD merah-putih, SMP putih-biru, SMA putih-abu), termasuk larangan eksplisit terhadap jenjang yang salah.

- Kunci sizing relatif: tokoh seumuran berdiri di garis tanah yang sama, jarak kamera sama, tinggi dan ukuran kepala sama dengan tokoh utama.

- Kunci kondisi bangunan dan properti sesuai lembar fakta ("tidy and intact, not dilapidated" untuk keluarga sederhana), karena generator melebih-lebihkan kemiskinan dan kemewahan bila dibiarkan.

- Larang aksesoris khas tokoh tertentu muncul di figuran (ciri khas satu tokoh tidak boleh bocor ke tokoh lain).

- Kunci lokasi cerita di prompt: sebutkan lokasi tokoh pada beat ini secara eksplisit; untuk close-up, tulis latar sebagai lokasi yang sama dalam keadaan buram, dan larang generator menggantinya dengan tempat lain demi mood. Kesesuaian karakter–lingkungan diputuskan dan dikunci saat produksi, bukan hanya diperiksa sesudahnya.
- Kunci skala lingkungan di prompt: sebutkan tinggi total tokoh sebagai pecahan tinggi pintu/arsitektur (dewasa ±80%, anak SD ±60%) sebelum generate; generator default menggambar tokoh setinggi pintu.

- Rujuk setiap adegan baru ke JANGKAR GANDA: sheet karakter untuk tokohnya DAN satu gambar adegan yang sudah lolos sebagai jangkar gaya dunia, karena sheet hanya mengunci karakter, bukan render dunianya.

## Pemeriksaan: dua belas cek

- **Figuran — usia & seragam.** Periksa setiap figuran: apakah usia dan kostumnya sesuai jenjang dan konteks adegan ini. Tanda gagal klasik: anak SD berseragam SMP/SMA, figuran dewasa di adegan anak.

- **Sizing relatif — lineup check.** Bandingkan tinggi dan ukuran kepala semua tokoh yang seharusnya seumuran, idealnya pada garis tanah yang sama; tokoh yang digambar lebih dekat ke kamera terbaca jauh lebih besar dan lebih tua. Acuan industrinya adalah lineup chart (size comparison chart) dan menjaga tokoh tetap on-model; proporsi tokoh diukur dalam satuan kepala (heads tall). Skala yang salah adalah alasan nomor satu scene terasa amatir.

- **Kondisi lingkungan & properti.** Bandingkan kondisi rumah, kendaraan, dan properti dengan status di lembar fakta: sederhana tidak sama dengan reot, dan makmur tidak sama dengan mewah. Generator memperparah kedua arah.

- **Kebocoran aksesoris khas.** Periksa apakah ciri khas satu tokoh (topi, handuk, tas, aksesori penanda) muncul di tokoh lain; kebocoran ini terbukti berulang pada generator yang sama.

- **Register render dunia.** Bandingkan tekstur, berat garis, dan langkah shading adegan ini dengan shot bersaudara yang sudah lolos; cahaya terang cenderung menarik generator ke register kartun vektor yang lebih bersih dan mengkilap dari shot lain. Satu video wajib satu bahasa render untuk tokoh DAN dunia.

- **Satu gaya gambar panel — map-timeline.** Untuk episode map-timeline, semua gambar panel pop-up wajib SATU gaya: lukisan asli Delacroix + still AI ala Delacroix. Bandingkan gambar panel shot ini dengan panel shot bersaudara yang sudah lolos: palet oker/emas hangat lukisan minyak Romantis yang sama, bukan gaya lukisan lain, bukan foto modern, bukan miniatur abad pertengahan. Gambar panel yang BERBEDA tiap event (gambar sama yang dipakai ulang = GAGAL, kecuali peta + kartu teks sebagai fallback terakhir yang dicatat sebagai celah). Gambar generate wajib berlabel "AI generated" di layar; tanpa label = GAGAL.

- **Teks di dalam frame.** Baca semua tulisan yang muncul (papan nama, spanduk, kemasan). Teks salah eja atau salah konteks = tolak; teks yang benar pun catat sebagai karangan generator dan putuskan secara sadar apakah dibiarkan.

- **Kesesuaian karakter–lingkungan.** Periksa apakah lingkungan di frame adalah tempat tokoh itu benar-benar berada pada beat cerita ini, bersambung dengan geografi shot sebelum dan sesudahnya. Latar bukan wallpaper mood: latar close-up harus lokasi yang sama dengan adegan berjalan, diburamkan — bukan tempat baru yang tidak ada di cerita (kasus terbukti: close-up tekad berlatar hutan padahal tokohnya sedang di dalam mobil).
- **Proporsi tokoh–lingkungan.** Ukur dan nilai sebagai satu paket komposisi, bukan skala saja: (a) skala — tinggi tokoh terhadap arsitektur/perabot di frame yang sama (bbox): dewasa ±80% tinggi pintu, anak SD ±60%; generator default menggambar tokoh setinggi pintu (terukur 0,98× dan 1,00×) — tangkapan pengguna. Varian: dua lokasi berbeda berbagi desain identik (gerbang SMP = gerbang SD) adalah tabrakan identitas lokasi. (b) angle kamera — high angle mengecilkan tokoh (tertekan/kalah), low angle membesarkan (dominan/puncak); angle yang bertabrakan dengan maksud beat di scene plan adalah cacat proporsi walau skala benar. (c) porsi tanah & horizon — tanah luas + tokoh kecil hanya sah untuk beat terisolasi/tertimpa; di beat biasa tokoh harus tertambat di garis tanahnya, tidak melayang/tenggelam, dan tanah bukan strip tipis sisa.
- **Rasio kepala–badan tokoh dewasa.** Kepala yang benar tidak menjamin badan benar: ukur tinggi total dan rasio kepala:badan tokoh dewasa terhadap dewasa lain di frame yang sama (kasus terbukti: kepala ibu pas, badan menyusut 28–33% → terbaca anak kecil). Varian: aksesoris tokoh yang sama terduplikasi dalam satu frame (tas dipakai + ransel di kursi).
- **Skala efek cuaca & atmosfer.** Bulir hujan/salju dan cipratan wajib sebanding dengan tokoh; periksa pada ukuran frame PENUH dan di sepanjang klip, bukan frame awal atau thumbnail (kasus terbukti: hujan Veo membesar menjadi pilar putih setinggi frame — lolos QC frame kecil, tertangkap pengguna).
- **Integritas aspek & crop frame terkomposisi.** Review dilakukan pada frame HASIL RAKITAN sesudah crop dan gerak kamera, di frame pertama DAN terakhir setiap gerak kamera — bukan hanya berkas mentah (kasus terbukti: gambar 3:2 ter-crop diam-diam oleh objectFit cover; sepatu penutup hilang 85% sepanjang adegan padahal berkas mentahnya lolos).
- **Kedalaman & detail lingkungan.** Periksa apakah environment punya lapisan latar depan–tengah–belakang, tekstur tanah/lantai, dan properti khas lokasi, dengan kekayaan yang sebanding antar-adegan dalam produksi yang sama. Register yang sama TIDAK menjamin kedalaman: gambar bisa lolos register tetapi dangkal (kasus terbukti: gerbang SD dan penutup pada Oscar v2 — langit datar, tanah kosong satu bidang di belakang tokoh; tertangkap pengguna sebagai "environment downgrade"). Kepadatan tepi tidak menangkap cacat ini (pagar justru padat garis); nilai komposisi lapisannya pada frame terkomposisi.

## Cek map-timeline (World When — peta v4 + layout v6.4)

Periksa frame hasil rakitan episode map-timeline terhadap peta v4 dan layout v6.4 yang terkunci (map-timeline §0 L12/L13, §4). Tiap butir yang gagal = GAGAL, bukan catatan.

- **Peta dasar tanpa border.** Peta dasar TIDAK menampilkan garis batas polity — hanya garis pantai. Border yang tampil harus milik polity event AKTIF + tetangga langsungnya saja; border polity lain yang ikut tampil = GAGAL.
- **Warna event.** Tiap wilayah ber-event memakai SATU warna bold yang berbeda dari wilayah event lain (8 warna pada pilot 1204, termasuk Southern Song; map-timeline §4); dua wilayah event beda warna yang sama, atau warna event yang tenggelam di darat hijau (tidak kontras), = GAGAL. Warna event TIDAK butuh entri legenda (diputuskan Skipper 2026-12-08): warna memperjelas border, bukan legenda negara. Tiap wilayah berwarna wajib memuat label nama polity kecil langsung di peta (ala CK3); wilayah berwarna tanpa label nama = GAGAL.
- **M1/M2 sembunyi default.** Partisi Bizantium (M1) dan zona Kerait/Naiman (M2) TIDAK tampil kecuali pada segmennya (M1 saat event Bizantium, M2 hanya segmen Temujin/Mongol); tampil di luar segmennya = GAGAL.
- **Kewajaran peta vs fakta.** Warna event menutupi wilayah yang benar menurut lembar fakta (bukan wilayah tetangga); label kota/faksi di posisi yang benar; garis batas perkiraan wajib garis putus-putus + label — batas tegas tanpa sumber = GAGAL.
- **Bingkai dan rel (rencana, sebelum render).** Rel di KANAN, event aktif sama dengan event panel/kartu yang direncanakan, event masa depan tidak tampil. Sinkron ter-render panel↔rel↔ticker dan offset visual↔suara di file akhir milik video-qa, bukan dicek dobel di sini.
- **Panel vs lokasi.** Garis dot menghubungkan panel ke lokasi event yang benar di peta; marker event tetap di lokasi sesudah panel memudar; panel yang menunjuk lokasi yang salah = GAGAL.
- **Keadaan wilayah menurut waktu.** Wilayah event aktif berwarna penuh; wilayah event lampau diencerkan (k = 0,45); wilayah event masa depan TIDAK berwarna (darat pucat biasa). Wilayah masa depan yang sudah berwarna = GAGAL (membocorkan masa depan).
- **Border menurut waktu.** Border tetangga lebih redup dari border polity aktif (×0,6) dan hilang saat event menjadi lampau; border event lampau yang masih tampil = GAGAL.
- **Label vs rel + legenda ter-render** milik video-qa (frame akhir); di sini cukup pastikan rencana label/legenda tidak dirancang menabrak rel dan tidak memuat simbol yang tidak digambar.
- **Rel tidak sepi.** Rel memuat 10–20 event **setelah terisi (±4 mnt)**; kurang dari itu = GAGAL. Rel mulai dari 1 baris dan terisi bertahap (event masa depan disembunyikan — diputuskan Opus 2026-12-08) — rel sepi di menit-menit awal BUKAN cacat.
- **Cek masa / anakronisme still (L7, aturan Skipper 2026-12-08).** Berlaku
  untuk semua still — panel, selingan fullscreen, peta perang; generate baru
  maupun pakai ulang. Buka still pada ukuran penuh, bandingkan tiap kategori
  profil zaman episode untuk tiap pihak yang tampil (pakaian sipil dan
  rohaniwan, zirah dan senjata, pasukan berkuda, armada/kapal,
  bangunan/kastil/kota, heraldik, benda sehari-hari) dengan periode/wilayah
  event menurut profil zaman dan lembar acuan visual still itu — bukan
  rentang tetap di skill ini, dan bukan tebakan pemeriksa. Termasuk
  anakronisme gaya: busana Orientalis abad ke-19 dari anchor Delacroix tetap
  GAGAL walaupun sapuannya benar (gaya ≠ isi). Still generate yang memuat
  benda anakronistik = GAGAL dibuat ulang, bukan catatan, dan tidak bisa
  diselamatkan label; label tanggal hanya untuk lukisan/potret asli (L6).
  Batch still dicek semuanya, bukan sampel: contact sheet berlabel kode shot
  untuk vonis mata Skipper plus cek ukuran penuh per still; tiap still punya
  putusan tercatat sebelum batch serah terima. Aturan lengkapnya:
  `story-and-shots` subbagian "Cek masa / anti-anakronisme still",
  story-and-shots §Generate still/artwork profil zaman + checklist QC per still.
- **Baris kredit panel.** Lukisan asli memuat pelukis + tahun di baris kredit panel (mis. "Eugène Delacroix, 1840"), yang sekaligus menjadi label anakronisme (L6). Still generate memuat "AI generated". Baris kredit hilang = GAGAL.
- **Acuan.** `proyek-pilot/peta/tes-90-detik-v4.mp4` BUKAN peta v4 / layout v6.4 yang dikunci — jangan dipakai sebagai acuan.
- **Marker lampau dan posisi panel (DIPUTUSKAN #3/#7, disetujui Skipper 2026-12-09; diselaraskan dengan lapisan kolase L14):** aktif 22 px; lampau 14 px; titik 5 px sesudah **6** event atau ganti bab; cincin denyut sekali per event; kilasan 0,6 dtk DITOLAK. Pelanggaran = GAGAL. **Posisi panel:** panel still **560×315 posisi dinamis per shot** (x 24–584, y 308–623; keputusan Skipper 2026-12-15), dan lokasi event dijaga tetap terlihat lewat kamera: marker aktif tampil di (979,311) di jalur sisa kanan panel. Yang digerbang: **lokasi event tidak tertutup panel/lembar fakta selama panel tampil** = GAGAL bila tertutup. "x=16 atau x=210" adalah posisi panel CK 830×467 v6.4 [DIGANTIKAN: 560×315 posisi dinamis per shot], bukan gerbang.
- **Wajah dan glif still AI (K1=A; story-and-shots "Tanpa glif").** Wajah tokoh BERNAMA terlihat (termasuk profil sebagian/tiga perempat) = GAGAL. Glif apa pun di still (huruf, angka, tanda tangan, tulisan di buku/gulungan) = GAGAL. **K1-B — arah hadap per peran (ditempel 2026-12-11, rework still segmen 2; Skipper 2026-12-11 08:26):** satu still GAGAL bila ada kelompok anonim dominan yang membelakangi kamera tanpa alasan narasi (menghadap subjek/altar/takhta/tawanan, atau berjalan menjauh) — kecuali kelompok itu berkerudung/berhelm penuh atau jauh-tak-berwajah. Aturan dari-belakang HANYA untuk tokoh bernama; figuran anonim BOLEH menghadap kamera (map-timeline §5, K1-B; video-prompt-craft). Kasus nyata: 4 still segmen 2 v1 (s17/s23/s24/s28) gagal karena prompt menulis "all seen from behind" untuk figuran anonim; digenerate ulang sebagai v2.

## Putusan dan pencatatan

- Beri setiap gambar satu putusan: LULUS, PERBAIKI (sebutkan variabel tunggal yang diubah), atau GAGAL (generate ulang dengan kunci prompt yang diperketat).

**Pengecualian map-timeline G4 (QC v1, map-timeline §3.11):** PERBAIKI dan GAGAL hanya ditulis ke catatan revisi — tidak ada generate ulang atau render ulang sampai Skipper meninjau v1 di G5. Generate ulang hanya sah di review aset pra-rakit (map-timeline §3.8).

- Kenali cacat LENGKET: kelas cacat yang muncul lagi pada generate ulang berapa pun kunci prompt-nya diperketat (kasus terbukti: glyph hidung kecil pada wajah di scene dengan shading kaya — muncul di sudut profil, 3/4, dan near-frontal). Untuk cacat lengket, jangan mengulang lemparan yang sama dan jangan mengandalkan patch piksel buta (dua dari tiga percobaan patch gagal, satu sempat memudarkan mata tokoh): DESAIN ULANG shot-nya untuk menghilangkan permukaan gagal (wajah profil/3/4 menjadi tampak belakang atau frontal datar), sejalan doktrin referensi yang menghindari shot rawan. Patch elips berbulu hanya terbukti untuk tanda interior kecil dengan koordinat yang diukur dari crop zoom gambar yang sama, dan wajib diverifikasi di zoom sebelum dipakai.

- Catat hasil review di kolom Status scene plan, di samping hasil audit piksel, supaya kedua gerbang terlihat sekaligus.

- Laporkan cacat yang masih ada kepada pengguna bersama hasilnya, termasuk teks karangan generator yang dibiarkan; jangan sembunyikan cacat yang sudah diketahui.

- **Map-timeline: catatan ≠ lulus.** Cacat yang tercatat = GAGAL sampai diperbaiki, atau Skipper menerimanya secara eksplisit di G5 dan penerimaan itu dicatat sebagai **keputusan Skipper**, bukan sebagai kelulusan QC (map-timeline §3.11). Jangan tulis cacat lalu beri LULUS.
