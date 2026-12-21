---
name: map-creator
description: 'Create the base maps themselves for Atlas Chronicle / map-timeline episodes: one label-free DEM (Terrarium tiles only) for region/tactical/war, historical border and location masking from a reference dataset (Cliopatria) selected by year, styled in the locked v4 watercolour wash + torn-paper language. Use when building, fixing, or QC-ing a map base, relief, territory colouring, border mask, or map style — before any episode rendering.'
---

# Map Creator — pembuat peta dasar (v0.1.13, 2026-12-15)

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

> Rumah kanonik: repo atlas-chronicle `skills/map-creator`. Keputusan & pertimbangan: `docs/KEPUTUSAN-DAN-PERTIMBANGAN.md`; serah terima: `docs/CHECKLIST-SERAH-TERIMA.md`.

**Referensi terkunci (Skipper):** satu set acuan styling — world v4
(tanpa DEM, tidak diubah), region + tactical di
`review-image/map-regen-1204-v17/`, war di
`review-image/map-regen-1204-v18-hybrid/` (branch aktif; disalin dari `claude/map-collage-events` 2026-12-21) — supaya reviewer (Duet) bisa membandingkan
set terbaru dengan referensi Skipper, bukan hanya dengan aturan teks.
Set lama region Blok 1 v3 / taktis Seine / war Gaillard BUKAN referensi
terkunci (koreksi 2026-12-16); jangan bandingkan ke set itu. Set terbaru
yang menyimpang dari referensi levelnya = perbaiki stylingnya, jangan
ubah referensinya.

**Keputusan A–F (Skipper ikut rekomendasi Duet, 2026-12-15, banding v12 vs referensi):**
A region relief mengikuti referensi (±3,9); B rel timeline tetap wajib
(referensi taktis/war fullscreen tanpa rel tidak ditiru); C blok war
3–8/pihak kedua pihak (referensi 36/0 direvisi); D arsir hanya tanah
sengketa (arsir vasal/HRE referensi tidak ditiru); E legenda war tidak
wajib (ikut referensi); F label bertumpuk referensi (JERUSALEM/ACRE,
FRANCE/Paris) tidak ditiru — label 0 tumpang tindih tetap gate.

**Perbaikan v14 (review Duet atas v13, 2026-12-15):** region relief ±4
ikut referensi dengan wash nation lebih pekat (densitas naik, relief
tetap di atas wash), label HOLY ROMAN EMPIRE wajib aman di dalam
wilayahnya — tidak di tepi atas kanvas, tidak bertumpuk FRANCE; taktis
wash lebih gelap/pekat dan **HRE abu netral** (digambar terakhir supaya
tidak tertutup wash vasal Prancis, entri legenda HRE); war relief
terukur 18–22 dan darat **tidak kuning** (tint hijau-abu dingin, grade
kertas dingin); arsir tanah sengketa (Normandia) **penuh** menutup
seluruh wilayah sengketa mengikuti garis pantai dan terbaca jelas,
bukan arsir sebagian/samar.

Skill ini **membuat petanya**. `map-timeline` membuat episodenya (naskah, shot, VO, rakit, QC episode); `map-creator` menyediakan kanvas peta yang benar untuk dirender episode itu. Keputusan Skipper 2026-12-15: *"sepertinya map creator perlu dibuat skill sendiri deh? dari map dasar terrarium copernicus 30 di masking border dan location berdasarkan map acuan seperti cliopatria tergantung tahun-tahun, terus di styling menggunakan styling map kita."*

## 0. Prinsip akar (vonis Skipper atas set image v4–v8, 2026-12-15)

1. **Peta dasar wajib TANPA label.** Sumber dasar adalah data elevasi (DEM), bukan gambar peta jadi. Peta dasar yang sudah berlabel baked DILARANG — label baked memaksa hapus manual, dan hapus manual/patch gambar menimbulkan sobekan map, label dobel, dan bekas blur. **Hapus manual/patch = GAGAL.** Semua label, border, dan simbol digambar sendiri dari data, di lapisan terpisah yang bisa dinyalakan/dimatikan.
2. **Satu DEM untuk region, taktis, war. WORLD TETAP v4, JANGAN DIUBAH** (vonis Skipper 2026-12-15): aset peta dunia v4 terkunci dipakai apa adanya, hanya diskalakan ke area peta — dilarang render ulang, pewarnaan ulang, wash ulang, atau overlay di atasnya. Perbaikan styling hanya region/taktis/war. Zoom antar-level region–taktis–war tidak boleh terasa ganti peta.
3. **Topo/terrain wajib tajam terbaca di semua level.** Relief pra-render pucat (SR_50M di zoom taktis/war) dan wash di atas relief membuat topo tenggelam = GAGAL (kegagalan v7).
4. **Peta datar, bukan 3D.** Relief hanya bayangan datar di atas kertas; perspektif/ekstrusi/tilt 3D DILARANG.
5. **Colouring selalu wash** — termasuk nation colouring. Mengacu gaya world map cat-air v4 kita, bukan isian flat jenuh.
6. **Keputusan Skipper menang** atas saran Duet/Opus/skill lama. Vonis mata Skipper mengalahkan audit angka.

## 1. Lapisan peta (urutan gambar, bawah → atas)

1. **DEM / relief** — hillshade multi-arah + tint hypsometric + tinta lereng, dihitung sendiri dari elevasi.
2. **Wash wilayah (nation colouring)** — warna polity cat-air, **DI BAWAH bayangan relief**: wash diblend dulu, lalu faktor hillshade dikalikan di atasnya, supaya topo tetap terbaca di dalam wilayah berwarna. Wash opak di atas relief = topo hilang = GAGAL.
3. **Border vektor historis** — poligon acuan tahun terpilih (Cliopatria), supersample + smoothing Chaikin, di-clip ke kanvas.
4. **Garis pantai / sungai** — dari data vektor terpisah, bukan dari gambar dasar.
5. **Simbol** — pin kota SATU titik, perisai/bendera pihak di DALAM wilayahnya, panah rute, ✕ kontak, blok pasukan (battle saja).
6. **Label** — digambar sendiri dari data lokasi; tidak pernah baked.
7. **UI kertas sobek** — still, kartu fakta, legenda, tag, label tahun: tepi sobek + bayangan, **tanpa garis border/outline**.

## 2. DEM dasar: Terrarium / Copernicus GLO-30

**BASE MAP TERKUNCI (Skipper, 2026-12-15):** base map untuk **taktis, region, dan war** memakai DEM **Terrarium SAJA** — satu sumber elevasi tanpa label dari tile Terrarium, **bukan gabungan/konversi Copernicus**. Ini keputusan terkunci, bukan opsi: dilarang mengganti/mencampur base map ketiga level itu dengan sumber lain (termasuk Copernicus GLO-30) tanpa perintah Skipper. Baris atribusi Copernicus/EU-DEM di §2.1 adalah atribusi sumber penyusun tile Terrarium, bukan DEM kedua. World tetap v4, tidak diubah (§0.2).


### 2.1 Sumber utama — AWS Terrain Tiles format Terrarium (Mapzen/Tilezen)
- Data elevasi asli (bukan gambar peta), jadi **tanpa label secara konstruksi**.
- Satu sumber untuk tiga level, zoom tile menyesuaikan skala: **region z6–z7, taktis z9, war z11** (rute/panah jarak menengah ±z8).
- Metode yang sama yang menghasilkan tekstur war yang disukai Skipper (contoh lama Seine = riwayat): hillshade dari elevasi, exaggeration bertingkat.
- **Atribusi wajib masuk kartu kredit + README set** (teks persis):
  > Mapzen; Europe terrain data produced using Copernicus data and information funded by the European Union — EU-DEM layers; United States 3DEP and global GMTED2010 and SRTM terrain data courtesy of the U.S. Geological Survey; Global ETOPO1 terrain data U.S. National Oceanic and Atmospheric Administration.
- Lisensi per sumber penyusun (SRTM/GMTED2010/3DEP/ETOPO1 public domain; EU-DEM kebijakan data Copernicus bebas-terbuka). Catat sumber + lisensi di README setiap set peta.

### 2.2 Copernicus TIDAK dipakai
- Copernicus GLO-30 (termasuk konversi ke tile Terrarium) **tidak dipakai** untuk base map terkunci ini (Skipper, 2026-12-15: Terrarium saja, bukan Copernicus gabungan). Catatan banding DEM lama hanya arsip, bukan opsi aktif.
- **Hindari FABDEM** (CC BY-NC-SA melarang komersial — kanal YouTube termonetisasi berisiko).
- Referensi warna saja (bukan DEM): ESA WorldCover (CC BY 4.0, data modern — hanya referensi warna lokasi) dan Natural Earth II / HYP_50M_SR (public domain, warna ketinggian bagus, resolusi terlalu kasar untuk taktis/war).

### 2.3 Relief bertingkat satu bahasa
- Arah cahaya + palet kertas **sama** semua level; yang beda hanya kekuatan: **region relief ikut referensi terkunci ±3,9** (A: mengikuti referensi terkunci region v17, bukan 10–14 lama; pewarnaan wilayah dipertahankan), **taktis 14–18** (relief war + warna wilayah ±30%), **war 18–22** (tanpa wash wilayah, acuan referensi ±21,1).
- Tint hypsometric dari elevasi sebagai referensi warna lokasi: dataran rendah sage → tan → cokelat tinggi → pucat puncak; laut KERTAS tanpa warna konsisten semua level (keputusan Skipper: laut kertas seperti map world v4), pantai sepia lembut.
- Render langsung pada resolusi frame (1280×720 atau kelipatannya untuk supersample); sampel review disimpan PNG atau JPEG kualitas ≥92 — kompresi kasar mengaburkan topo dan border.

## 3. Masking border & lokasi dari map acuan per tahun (Cliopatria)

> Keputusan Skipper 2026-12-21: data peta base (base map, DEM/Terrarium,
> gaya dasar) boleh dilampirkan ke paket serah terima; source map data
> wilayah negara/sejenisnya (batas, wash, label periode) **dibuat baru
> per episode/range tahun**, tidak diwariskan dari episode sebelumnya.

1. **Pilih tahun dulu.** Border dan lokasi mengikuti tahun episode/shot: saring poligon acuan dengan `FromYear ≤ tahun ≤ ToYear` (contoh pilot: Cliopatria tahun 1204, 146 polity). Tahun berubah di tengah episode (mis. 1204 → 1215) = mask diganti per shot/blok, bukan satu mask untuk semua.
2. **Mask = klaim fakta.** Setiap polity/warna wajib sumber batas + status (milik langsung / vasal / sengketa). Wilayah meragukan diputuskan **sebelum** render; warna salah = render ditahan. Contoh: Champagne/Flanders vasal Prancis tidak boleh biru solid Philip; Brittany 1203–1204 bukan milik langsung Angevin.
3. **Border vektor smooth detailed:** poligon digambar supersample (≥3×) + smoothing Chaikin (bobot **0,75/0,25 dua sumbu** — typo 0,25/0,25 menimbulkan garis vertikal gelap), di-clip Sutherland–Hodgman ke kanvas. Border tampil sebagai TEPI WASH cat-air (wobble/bloom/pooling pigmen di tepi dalam), bukan garis solid; vasal putus-putus sepia samar saja.
4. **Catatan jujur border acuan:** Cliopatria memakai garis pantai/batas modern sebagai kerangka lalu wilayah historis dipotong di atasnya — datanya historis, garisnya bisa **terlihat modern** (vonis Skipper v8). Mitigasi gaya: border tepi wash (bukan garis hitam tebal berhalo), wash cat-air menutupi kesan teknis, pantai digambar gaya kertas v4. Jangan mengarang border "lebih historis" tanpa sumber.
5. **Lokasi dari data, bukan dari gambar:** koordinat kota/pin dari daftar lokasi episode, diproyeksikan dengan **satu proyeksi yang sama** untuk mask, label, dan pin (proyeksi berbeda antar-lapisan = pin meleset). Pin kota wajib jatuh di darat, penanda kapal/rute laut di laut.
6. **Builder anti-bug:** wash warna opak + mask alpha terpisah (blend di atas transparan = RGB premultiply gelap); poligon di-clip ke kanvas sebelum digambar.

## 4. Styling map kita (cat-air v4 wash + kertas sobek)

Mengacu **region map terkunci v17** (`review-image/map-regen-1204-v17/`; styling region mulai colour, labeling, dll; region basis-v4 lama = riwayat): kertas parchment, laut kertas krem, wash cat-air redup translusen (wine Angevin, biru Philip, oker HRE), border provinsi putus-putus sepia, label wilayah serif renggang huruf besar tinta gelap berhalo kertas, kota = cakram bintang emas + nama serif di sampingnya, perisai pihak + nama, label tahun di kanan atas peta. Font Alegreya/Alegreya Sans dari berkas font episode (font sistem/default DILARANG, termasuk fallback diam-diam).

1. **Nation colouring = wash cat-air**, bukan isian flat. Densitas wash: event/aktif 0,55 / latar 0,20 (vasal sewarna tuan lebih redup dari latarnya); hanya wilayah yang sedang dibahas menyala penuh sampai jendelanya selesai, sebutan sambil lalu cukup label + border; subjek/pelaku bold, anggota arc terkait menyala lebih redup, latar muted. (Angka lama 0,38/0,16 DICABUT.)
2. **Arsir hanya tanah sengketa** — semua level termasuk world (Normandia ya; Khwarezm tidak; vasal bukan otomatis arsir).
3. **Vasal wash warna sama tuannya, opacity lebih rendah**, tanpa arsir/tekstur status, kecuali tanah itu sendiri sengketa.
4. **Warna label mengikuti wash wilayah yang disebut** (THE CATHARS kuning sesuai wash-nya). Label beda keluarga warna dari wash = salah.
5. **Label nama tempat 14,625 px @1280** (terkunci vonis mata Skipper), pelat kertas sobek menyusut sebanding, di **samping pin** tidak menutupi lokasi; satu label aktif, tetangga redup; satu nama per tempat per frame (label dasar yang sama dengan tag aktif tidak digambar — dobel = GAGAL); 0 tumpang tindih kotak label, celah ≥6 px, tag tidak menyentuh rel.
6. **Kertas sobek semua UI tanpa garis:** still, kartu fakta (model kertas sobek atraktif: pin/segel, judul + angka besar), legenda, tag, label tahun — tepi sobek jagged + bayangan, tanpa outline lurus ≥20 px. Bantalan kertas (238,229,208); bantalan abu-abu = GAGAL; kertas kosong terlihat ≤1% frame (perluas peta dasar ±1.250 px, bukan kertas polos).
7. **Year labeling wajib:** tahun aktif besar di rel + label tahun di kanan atas peta (gaya region v17, kecuali world v4 yang tidak dioverlay) + label tahun tick rel (1198–1215) tahun aktif terang; label region serif renggang di dalam wilayahnya; label AI generated pada still AI. Year/labeling hilang = GAGAL.
8. **Still panel 560×315 posisi dinamis per shot** (keputusan Skipper, menggantikan bawah-kiri terkunci dan 640×360/830×467 lama), menyusut sampai 440×248 untuk menghindari subjek keras (pin event, titik kontak, panah, shield/pasukan); titik kejadian tidak tertutup still, ≥60 px bebas dari panel.
9. **Legenda satu saja, maks 3 baris**, hanya simbol yang benar-benar tergambar, muncul saat simbol pertama dipakai, tidak menetap, tidak tertutup still/panel, tidak menumpuk legenda lama.
10. **Panah hanya perjalanan:** kata gerak + asal + tujuan + jalur bersumber; mengikuti jalur asli (laut menyusuri laut/selat, darat jalan/lembah/koridor historis), kepala satu siluet, gate piksel rute laut 0 sampel darat kecuali ujung pelabuhan/pengecualian tercatat. **Dilarang di world map/prolog**; boleh region/taktis/pertempuran (battle maks 2/pihak). Panggilan/perintah tanpa perjalanan (mis. Innocent memanggil crusade) tanpa panah.
11. **Simbol per level:** world/prolog tanpa bendera/perisai/panah (pin + label sobek + wash arc + still); region semua wilayah berwarna + kota penting/event + perisai pihak event, tanpa blok pasukan; taktis semua berwarna/berlabel + arsir sengketa + panah bila gerak penting; battle tanpa wash wilayah, terrain tajam, blok pasukan kecil datar (1 blok = 1 kompi, **3–8/pihak KEDUA pihak** sebanding angka bersumber — C: blok referensi 36 biru/0 merah direvisi, tidak ditiru), legenda war **tidak wajib** (E: ikut referensi war v18-hybrid; bila tampil maks 3 baris simbol tergambar), perisai+nama pemimpin dekat formasi, ✕ kontak. Pohon pinus/logo pohon DILARANG (dihapus, vonis Skipper jelek); hutan cukup tekstur terrain.
12. **Seluruh arc terkait menyala bersama** saat arc disebut (daftar wilayah arc wajib di shot plan); subjek bold, anggota lain redup terbaca.
13. **STYLING WAR MAP TERKUNCI (Skipper):** acuan visual war/pertempuran adalah set war terkunci `review-image/map-regen-1204-v18-hybrid/` (branch aktif; disalin dari `claude/map-collage-events` 2026-12-21); frame Gaillard lembut wash v4 lama BUKAN acuan terkunci. Base map tetap DEM Terrarium saja terkunci (§2); styling war mengikuti frame acuan ini, bukan gaya war lain:
    - **Terrain:** relief topo tajam di atas kertas parchment beige/sepia lembut wash v4, datar (bukan 3D), **tanpa nation wash**; lembah/bukit terbaca dari bayangan relief.
    - **Sungai berkelok** digambar mengikuti alur asli (sungai pada shot itu): pita biru-abu lembut bertepi gelap tipis, label sungai serif miring mengikuti alur; jalan tan tipis berlabel asal/tujuan hanya bila bersumber.
    - **Jembatan + benteng pulau** ditandai ikon kecil di titik aslinya dengan keterangan singkat (bridge + island fort) bila disebut narasi.
    - **Kastil logo sederhana:** ikon kastil datar satu warna pihak di dalam lingkaran putih bertepi gelap pada titik kastil; nama tempat pada banner pita parchment (nama tempat shot itu).
    - **Pasukan berlogo pemimpin:** blok pasukan kecil datar berbentuk grid kotak warna pihak, perisai heraldik pemimpin + tag nama di dekat formasinya (nama pemimpin shot itu); perisai wilayah di dalam wilayahnya.
    - **Label wilayah** serif renggang huruf besar tinta gelap (nama wilayah zaman shot); border putus-putus samar, bukan garis solid modern.
    - **Kontak:** ✕ merah besar berlingkaran pada titik kontak, tidak menutupi nama tempat.
    - **Kartu war:** kartu tanggal kanan atas (bulan + tahun shot, subjudul pihak-pihaknya, garis aksen warna pihak) dan skala batang kanan bawah (skala sesuai lebar kanvas shot); bingkai peta garis ganda tipis sepia. Khusus war, kartu/banner gaya frame acuan ini berlaku menggantikan kertas sobek §4.6 untuk elemen war tersebut.
    - Menyimpang dari acuan ini (terrain flat tanpa relief, sungai lurus/karangan, kastil tanpa logo, pasukan tanpa perisai pemimpin, nation wash di war) = GAGAL, kecuali perintah Skipper.
14. **STYLING REGION MAP TERKUNCI (Skipper):** acuan visual region adalah set region terkunci `review-image/map-regen-1204-v17/` (branch aktif; disalin dari `claude/map-collage-events` 2026-12-21); render Blok 1 v3 lama BUKAN acuan terkunci. Base map tetap DEM Terrarium saja terkunci (§2) dan world tetap v4 tidak diubah (§0.2); styling region mengikuti render acuan ini, bukan gaya region lain:
    - **Kanvas:** kertas parchment beige/sepia, **laut kertas krem tanpa warna** seperti world v4, relief topo lembut terbaca di bawah wash (datar, bukan 3D); darat tidak flat polos dan tidak jenuh.
    - **Nation colouring wash cat-air redup translusen di SEMUA wilayah** yang tampil (event bold, latar muted, vasal sewarna tuan lebih redup — §4.1/§4.3); warna pihak terbaca beda antar-tetangga, kertas + relief tetap tembus.
    - **Border tepi wash** cat-air ber-pooling + putus-putus sepia samar untuk provinsi/vasal; bukan garis solid hitam modern, bukan border hilang di region.
    - **Arsir hanya tanah sengketa** (§4.2, mis. tanah sengketa shot itu), pola arsir diagonal tipis di dalam poligon sengketa saja.
    - **Label wilayah** serif renggang huruf besar tinta gelap di dalam wilayahnya (nama wilayah zaman shot), tidak bertumpuk/dobel; label kota kecil serif di samping titik kota; tag tempat aktif pelat kertas kecil berteks warna pihak dengan penunjuk ke titiknya (nama tempat aktif shot itu).
    - **Perisai pihak** heraldik datar di dalam/dekat wilayah pihak event, kota penting + kota event tampil; tanpa blok pasukan di region (§4.11).
    - **Panah rute perjalanan** putus-putus warna pihak mengikuti jalur asli (§4.10); bukan panah serangan di world/prolog.
    - **Year labeling** chip tahun gelap di kiri atas peta (tahun shot) + rel timeline kanan penuh + band subtitle bawah sesuai format episode; year/labeling hilang = GAGAL (§4.7).
    - Posisi/ukuran still mengikuti kunci terbaru §4.8 (panel 560×315 posisi dinamis per shot, menyusut 440×248 hindari subjek keras), bukan posisi panel pada render acuan lama.
    - Menyimpang dari acuan ini (laut berwarna, wilayah tanpa wash/flat jenuh, label sans/tag menutupi lokasi, border solid modern, arsir bukan sengketa, year hilang) = GAGAL, kecuali perintah Skipper.
15. **STYLING TACTICAL MAP TERKUNCI (Skipper):** acuan visual taktis adalah set tactical terkunci `review-image/map-regen-1204-v17/` (branch aktif; disalin dari `claude/map-collage-events` 2026-12-21); frame Seine taktis lembut wash v4 lama BUKAN acuan terkunci. Base map tetap DEM Terrarium saja terkunci (§2), world tetap v4 tidak diubah (§0.2), region mengikuti §4.14 dan war mengikuti §4.13; styling taktis mengikuti frame acuan ini, bukan gaya taktis lain:
    - **Kanvas:** kertas parchment beige/sepia, **laut kertas krem tanpa warna** berlabel serif miring nama perairan shot itu, relief topo lembut terbaca di bawah wash (datar, bukan 3D), bingkai peta garis ganda tipis sepia.
    - **Nation colouring wash cat-air redup translusen di SEMUA wilayah** tampil: wilayah subjek/event lebih pekat (wash aktif 0,55), pihak lawan wash warna pihaknya, wilayah latar/vasal lebih redup (0,20 / vasal lebih redup lagi); kertas + relief tetap tembus, bukan flat jenuh. Arsir vasal/HRE TIDAK ditiru (D: arsir hanya tanah sengketa §4.2; vasal/HRE tanpa arsir).
    - **Border tepi wash** mengikuti poligon historis tahun shot, garis sepia tipis samar; bukan garis solid hitam modern, bukan border hilang di taktis.
    - **Sungai berkelok** mengikuti alur asli (sungai shot itu): pita biru-abu lembut bertepi gelap tipis menembus wilayah; jalan/rute hanya bila bersumber.
    - **Label wilayah** serif renggang huruf besar tinta gelap berhalo kertas di dalam wilayahnya (nama wilayah zaman shot), tidak bertumpuk/dobel.
    - **Kota/kastil:** banner pita parchment berteks serif nama tempat shot itu di samping titiknya, tidak menutupi lokasi; kastil = logo sederhana putih di lingkaran warna pihak, target utama lingkaran lebih besar bertepi ganda; pelabuhan = ikon jangkar dalam lingkaran warna pihak; ibu kota = bintang emas dalam cakram biru pihak.
    - **Gerak pemimpin:** panah tebal warna pihak dari asal menuju target perjalanan/serangan (§4.10, mengikuti koridor jalur asli), dengan **satu blok/token pemimpin datar warna pihak + nama pemimpin** di dekat asal panah — pengecualian taktis dari §4.11 hanya untuk satu token pemimpin ini, bukan formasi blok pasukan battle; formasi banyak blok tetap battle saja.
    - **Kartu taktis:** kartu tanggal kanan atas (bulan + tahun shot, subjudul pihak-pihaknya, garis aksen warna pihak), legenda kotak parchment **di bawah timeline bar** [v0.1.13, Skipper 2026-12-15 malam: "Legenda dimasukan ke bawah timeline bar aja"; kanan atas v0.1.12 = riwayat DIGANTIKAN] maks 3 entri hanya simbol/status tergambar (Troops, Disputed …), skala batang kanan bawah (skala sesuai lebar kanvas shot). Khusus taktis, kartu/banner/legenda gaya frame acuan ini berlaku menggantikan kertas sobek §4.6 untuk elemen taktis tersebut.
    - **Year labeling** kartu tanggal di atas + rel timeline kanan penuh + band subtitle bawah sesuai format episode; year/labeling hilang = GAGAL (§4.7). Posisi/ukuran still mengikuti kunci terbaru §4.8 (panel 560×315 posisi dinamis per shot, menyusut 440×248 hindari subjek keras), bukan komposisi frame acuan lama.
    - Menyimpang dari acuan ini (laut berwarna, wilayah tanpa wash/flat jenuh, sungai lurus/karangan, label sans/banner menutupi lokasi, kastil tanpa logo, panah bukan perjalanan, legenda memuat simbol tak tergambar, kartu tanggal/skala hilang) = GAGAL, kecuali perintah Skipper.

## 5. Pipeline kerja

1. **Tentukan tahun + wilayah + level** (world/region/taktis/war) per shot/blok dari shot plan `map-timeline`.
2. **Ambil DEM** Terrarium saja pada zoom level; cache tile per proyek; catat sumber/lisensi/atribusi di README set + kartu kredit.
3. **Masking:** saring Cliopatria per tahun → mask polity + status (langsung/vasal/sengketa) → cek piksel mask vs pantai + tumpang tindih antar-pihak → daftar wilayah meragukan diputuskan sebelum render.
4. **Styling:** tint hypsometric + hillshade → wash cat-air di bawah relief → border vektor → pantai/sungai → simbol → label dari data → UI kertas sobek.
5. **Set image review dulu, render penuh kemudian.** Buat set image semua level (world/region/taktis/war, peta+still, peta+panah, label/bendera/legenda) untuk vonis mata Skipper sebelum render blok penuh. Set diletakkan di GitHub `review-image` untuk review Duet, sesudah direview dihapus/diganti terbaru. **Postprocess/patch frame sampel bukan bukti** — perbaikan wajib di builder, bukan di gambar hasil.
6. **Revisi disertai perbaikan skill:** setiap revisi peta ditempel ke skill ini (dan `map-timeline`/`video-qa` bila gate-nya) pada saat yang sama.
7. **Push hanya sesudah scrub:** tanpa path lokal, kredensial, data pribadi; JPG tanpa EXIF; YAML skill lolos parse.

## 6. Gate gagal (render/set ditahan, bukan catatan)

- Peta dasar berlabel baked; hapus manual/patch gambar; label dobel; sobekan map.
- Region/taktis/war beda sumber DEM/gaya relief; topo tidak terbaca (wash di atas relief, relief pra-render pucat di zoom dekat); map 3D/perspektif.
- Border raster kasar/bertangga, hitam tebal berhalo, atau tahun mask tidak sesuai tahun shot; polity berwarna tanpa sumber/status; wilayah meragukan belum diputuskan.
- Nation colouring flat jenuh (bukan wash cat-air v4); arsir bukan sengketa; vasal berwarna sendiri; warna label ≠ wash.
- Label menutupi pin/lokasi, tumpang tindih label, tag menyentuh rel, font label ≠14,625 px @1280, font bukan Alegreya episode.
- UI kertas bergaris lurus/outline; bantalan abu-abu; kertas kosong >1%; legenda >3 baris/menumpuk/tertutup still/memuat simbol tak tergambar.
- Still menutupi titik kejadian/subjek keras (pin event, titik kontak, panah, shield/pasukan) atau <60 px dari titik kejadian; panel bukan 560×315 posisi dinamis per shot (menyusut hanya sampai 440×248 untuk menghindari subjek keras) tanpa perintah Skipper. Posisi bawah-kiri bukan kewajiban.
- Panah di world/prolog, panah bukan perjalanan, panah memotong darat yang tidak dilalui jalur asli.
- Blok pasukan di region, atau formasi blok pasukan di taktis selain satu token pemimpin §4.15; battle tanpa ✕ kontak/perisai pemimpin (legenda war tidak wajib, E).
- War map menyimpang dari styling terkunci set war v18-hybrid `review-image/map-regen-1204-v18-hybrid/` (§4.13): nation wash di war, sungai tidak mengikuti alur asli, kastil tanpa logo sederhana, pasukan tanpa perisai+nama pemimpin, kartu tanggal/skala hilang.
- Region map menyimpang dari styling terkunci set region v17 `review-image/map-regen-1204-v17/` (§4.14): laut berwarna, wilayah tanpa wash/flat jenuh, label wilayah hilang/bertumpuk/dobel, border solid modern, arsir bukan sengketa, chip year hilang.
- Tactical map menyimpang dari styling terkunci set tactical v17 `review-image/map-regen-1204-v17/` (§4.15): laut berwarna, wilayah tanpa wash/flat jenuh, sungai tidak mengikuti alur asli, banner/label menutupi lokasi, kastil tanpa logo sederhana, panah bukan perjalanan, legenda memuat simbol/status tak tergambar, kartu tanggal/skala hilang, formasi blok pasukan battle di taktis (selain satu token pemimpin §4.15).
- Relief di luar gate bertingkat (region ±3,9 ikut referensi/taktis 14–18/war 18–22 terukur), DEM beda sumber per level, label AI generated hilang dari still, label region hilang/di luar wilayah, tanah sengketa (mis. Normandia John–Philip) tanpa arsir, marker <60 px dari still, shield di luar wilayahnya, kota dua titik, legenda simbol contact tidak tergambar/bertumpuk.
- Atribusi DEM hilang dari README set/kartu kredit.

## 7. Hubungan dengan skill lain

- `map-timeline` — episode utuh: konsep, naskah, shot plan, level zoom per shot, VO, rakit, QC episode. Aturan level/trigger/gerakan ada di sana; aturan **pembuatan petanya** ada di sini. Bila bertentangan soal peta dasar/DEM/mask/styling, skill ini yang berlaku; soal cerita/shot/gerakan, `map-timeline`.
- `video-qa` — gate QC frame/episode; gate peta di §6 dicerminkan ke sana.
- `story-and-shots` — spesifikasi visual per shot yang memesan peta dari skill ini.

## Referensi

- `references/data-peta.md` — data peta: sumber Cliopatria, palet/wash,
  label polity, mask event (pindah dari map-timeline 2026-12-21, satu
  rumah di skill pemilik peta dasar ini; skill lain menunjuk ke sini).
