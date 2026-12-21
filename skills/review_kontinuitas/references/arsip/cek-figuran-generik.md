# Arsip cek figuran generik review_kontinuitas (non-Atlas)

Dipindah dari badan SKILL.md 2026-12-21. Untuk Atlas yang berlaku cek
map-timeline di badan skill + cek masa story-and-shots.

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

