---
name: review_kontinuitas
description: "Periksa kewajaran isi frame hasil generate terhadap cerita, lembar fakta, dan shot bersaudara; lapis QC episode map-timeline (satu gaya Delacroix, peta v4, layout v6.5, anakronisme still panel)."
---

# Review Kontinuitas (v1.0.1)

> Rumah kanonik: repo atlas-chronicle `skills/review_kontinuitas`. Keputusan & pertimbangan: `docs/KEPUTUSAN-DAN-PERTIMBANGAN.md`; serah terima: `docs/CHECKLIST-SERAH-TERIMA.md`. Riwayat versi: `references/riwayat.md` (arsip, bukan aturan). Batas dengan video-qa satu rumah di skill ini (§"Batas dengan video-qa"); video-qa menunjuk ke sini.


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


## Pencegahan dan cek generik — arsip

Aturan hulu generik (lineup figuran, seragam/usia jenjang, sizing,
aksesoris khas, register render, proporsi tokoh–lingkungan) diarsipkan
ke `references/arsip/cek-figuran-generik.md` — tidak terpakai untuk
Atlas (tokoh bernama belakang/jauh/siluet, figuran anonim boleh
berwajah). Yang tetap berlaku di sini: kegagalan baru yang tertangkap
review harus melahirkan kunci di hulu (story-and-shots), bukan sekadar
item cek baru; teks terbaca di dalam still = GAGAL (tanpa glif,
story-and-shots §Generate still/artwork).

## Cek map-timeline (World When — peta v4 + layout v6.5)

Periksa frame hasil rakitan episode map-timeline terhadap peta v4 dan layout v6.5 yang terkunci (map-timeline §0 L12/L13, §4). Tiap butir yang gagal = GAGAL, bukan catatan.

- **Aturan peta (satu rumah, jangan disalin di sini):** peta dasar tanpa
  border polity, warna event per pihak + label nama polity di peta,
  M1/M2 sembunyi default, keadaan/border wilayah menurut waktu
  (aktif penuh, lampau k = 0,45, masa depan tidak berwarna) — rumusan
  berlaku di `map-timeline` §0/§4 dan `map-creator/references/data-peta.md`.
  Di review ini cukup vonisnya: frame rencana yang melanggar salah satu
  aturan itu = GAGAL, sebut butir yang dilanggar.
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
- **Acuan.** `proyek-pilot/peta/tes-90-detik-v4.mp4` BUKAN peta v4 / layout v6.5 yang dikunci — jangan dipakai sebagai acuan.
- **Marker lampau dan posisi panel (DIPUTUSKAN #3/#7, disetujui Skipper 2026-12-09; diselaraskan dengan lapisan kolase L14):** aktif 22 px; lampau 14 px; titik 5 px sesudah **6** event atau ganti bab; cincin denyut sekali per event; kilasan 0,6 dtk DITOLAK. Pelanggaran = GAGAL. **Posisi panel:** panel still **posisi dinamis per shot** (ukuran panel mengikuti `story-and-shots` §"Aturan still episode 2+" (ep1 560×315 dinamis; ep2+ uji panel besar di 1080p, ukuran final menunggu vonis mata; di war boleh di bawah lantai 440 sampai lebar 320 skala ep1)), dan lokasi event dijaga tetap terlihat lewat kamera/pemilihan slot. Yang digerbang: **lokasi event tidak tertutup panel/lembar fakta selama panel tampil** = GAGAL bila tertutup; posisi tetap bukan gerbang.
- **Wajah dan glif still AI (K1=A; story-and-shots "Tanpa glif").** Wajah tokoh BERNAMA terlihat (termasuk profil sebagian/tiga perempat) = GAGAL. Glif apa pun di still (huruf, angka, tanda tangan, tulisan di buku/gulungan) = GAGAL. **K1-B — arah hadap per peran (ditempel 2026-12-11, rework still segmen 2; Skipper 2026-12-11 08:26):** satu still GAGAL bila ada kelompok anonim dominan yang membelakangi kamera tanpa alasan narasi (menghadap subjek/altar/takhta/tawanan, atau berjalan menjauh) — kecuali kelompok itu berkerudung/berhelm penuh atau jauh-tak-berwajah. Aturan dari-belakang HANYA untuk tokoh bernama; figuran anonim BOLEH menghadap kamera (map-timeline §5, K1-B; video-prompt-craft). Kasus nyata: 4 still segmen 2 v1 (s17/s23/s24/s28) gagal karena prompt menulis "all seen from behind" untuk figuran anonim; digenerate ulang sebagai v2.

## Cek still bersih + inset data sheet ep2+ (aturan uji, 24 Des)

Redaksi penuh di `../map-timeline/ATURAN-AKTIF.md`; semua butir di bawah
**aturan uji**, temuannya dicatat WARN untuk vonis mata, bukan GAGAL
otomatis. Cek kebenaran isi, masa, wajah, dan glif di atas tetap
berlaku penuh.

- Inset anchor hanya di data sheet [G24-INSET] (belum kunci): pin dan
  nama sesuai tempat beat itu, terbaca di lebar ponsel; isinya
  potongan wilayah, bukan dunia utuh [UP-INSET]. Still fullscreen bersih tanpa inset; still penanda
  tempat wajib didahului zoom-in lokasi (catatan Skipper 2026-12-24
  12:05, [UP-URUT], [UP-STILL]). Status [UP-…]:
  ATURAN UJI PROLOG, belum kunci final sampai klip bersuara divonis mata/telinga Skipper.
- Isi still cocok dengan kata kejadiannya: siapa yang bertindak di VO
  harus terbaca bertindak di gambar (kasus: pelabuhan untuk kalimat
  tentang raja berperang, ditolak di v5).
- Label api = nama yang diucapkan VO [UP-API].
- V1 (2 dtk, aturan uji) hanya untuk still; jangan dipakai menilai
  peta, pohon keluarga, atau data sheet [G24-V].
- V2: still orang biasa punya tempat, benda, tindakan khas blok; detail
  tanpa sumber tetap [BELUM VERIFIED] [G24-V].
- S1: still rel memuat masalah blok [G24-S1].
- S2: kedua shot pasangan janji ada dan berubah keadaan [G24-S2].

## Putusan dan pencatatan

- Beri setiap gambar satu putusan: LULUS, PERBAIKI (sebutkan variabel tunggal yang diubah), atau GAGAL (generate ulang dengan kunci prompt yang diperketat).

**Pengecualian map-timeline G4 (QC v1, map-timeline §3.11):** PERBAIKI dan GAGAL hanya ditulis ke catatan revisi — tidak ada generate ulang atau render ulang sampai Skipper meninjau v1 di G5. Generate ulang hanya sah di review aset pra-rakit (map-timeline §3.8).

- Kenali cacat LENGKET: kelas cacat yang muncul lagi pada generate ulang berapa pun kunci prompt-nya diperketat (kasus terbukti: glyph hidung kecil pada wajah di scene dengan shading kaya — muncul di sudut profil, 3/4, dan near-frontal). Untuk cacat lengket, jangan mengulang lemparan yang sama dan jangan mengandalkan patch piksel buta (dua dari tiga percobaan patch gagal, satu sempat memudarkan mata tokoh): DESAIN ULANG shot-nya untuk menghilangkan permukaan gagal (wajah profil/3/4 menjadi tampak belakang atau frontal datar), sejalan doktrin referensi yang menghindari shot rawan. Patch elips berbulu hanya terbukti untuk tanda interior kecil dengan koordinat yang diukur dari crop zoom gambar yang sama, dan wajib diverifikasi di zoom sebelum dipakai.

- Catat hasil review di kolom Status scene plan, di samping hasil audit piksel, supaya kedua gerbang terlihat sekaligus.

- Laporkan cacat yang masih ada kepada pengguna bersama hasilnya, termasuk teks karangan generator yang dibiarkan; jangan sembunyikan cacat yang sudah diketahui.

- **Map-timeline: catatan ≠ lulus.** Cacat yang tercatat = GAGAL sampai diperbaiki, atau Skipper menerimanya secara eksplisit di G5 dan penerimaan itu dicatat sebagai **keputusan Skipper**, bukan sebagai kelulusan QC (map-timeline §3.11). Jangan tulis cacat lalu beri LULUS.
