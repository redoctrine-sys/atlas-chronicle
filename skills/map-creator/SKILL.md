---
name: map-creator
description: 'Create the base maps themselves for Atlas Chronicle / map-timeline episodes: one label-free DEM (Terrarium tiles, or Copernicus GLO-30 converted to Terrarium) for region/tactical/war, historical border and location masking from a reference dataset (Cliopatria) selected by year, styled in the locked v4 watercolour wash + torn-paper language. Use when building, fixing, or QC-ing a map base, relief, territory colouring, border mask, or map style — before any episode rendering.'
---

# Map Creator — pembuat peta dasar (v0.1.3, 2026-12-15)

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

**BASE MAP TERKUNCI (Skipper, 2026-12-15):** base map untuk **taktis, region, dan war** memakai DEM **Terrarium + Copernicus** ini — satu sumber elevasi tanpa label (Terrarium tile, atau Copernicus GLO-30 dikonversi ke Terrarium). Ini keputusan terkunci, bukan opsi: dilarang mengganti base map ketiga level itu dengan sumber lain tanpa perintah Skipper. **Styling menyusul / nanti dulu** (Skipper, 2026-12-15): kunci ini hanya mengunci base map-nya; styling (colour, labeling, dll.) diputuskan terpisah sesudahnya dan tidak mengubah pilihan base map. World tetap v4, tidak diubah (§0.2).


### 2.1 Sumber utama — AWS Terrain Tiles format Terrarium (Mapzen/Tilezen)
- Data elevasi asli (bukan gambar peta), jadi **tanpa label secara konstruksi**.
- Satu sumber untuk tiga level, zoom tile menyesuaikan skala: **region z6–z7, taktis z9, war z11** (rute/panah jarak menengah ±z8).
- Metode yang sama yang menghasilkan tekstur war Seine yang disukai Skipper: hillshade dari elevasi, exaggeration bertingkat.
- **Atribusi wajib masuk kartu kredit + README set** (teks persis):
  > Mapzen; Europe terrain data produced using Copernicus data and information funded by the European Union — EU-DEM layers; United States 3DEP and global GMTED2010 and SRTM terrain data courtesy of the U.S. Geological Survey; Global ETOPO1 terrain data U.S. National Oceanic and Atmospheric Administration.
- Lisensi per sumber penyusun (SRTM/GMTED2010/3DEP/ETOPO1 public domain; EU-DEM kebijakan data Copernicus bebas-terbuka). Catat sumber + lisensi di README setiap set peta.

### 2.2 Akurasi lebih tinggi — Copernicus GLO-30 dikonversi ke Terrarium
- Bila butuh akurasi Copernicus dengan format render cepat Terrarium: unduh GeoTIFF **Copernicus GLO-30** (gratis di AWS Open Data), konversi menjadi tile PNG berencoding Terrarium memakai `rio-rgbify --format terrarium` atau GDAL, lalu pipeline yang sama persis membaca tile itu.
- GLO-30 = DSM 30 m global, bebas termasuk komersial dengan atribusi wajib persis: *"© DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved"* + kalimat disclaimer Copernicus. Region/taktis = downsample dari sumber GLO-30 yang sama; war = 30 m asli. **GLO-90 bukan cadangan war** (terlalu lunak di skala war); hanya region/taktis.
- **Hindari FABDEM** (CC BY-NC-SA melarang komersial — kanal YouTube termonetisasi berisiko).
- Referensi warna saja (bukan DEM): ESA WorldCover (CC BY 4.0, data modern — hanya referensi warna lokasi) dan Natural Earth II / HYP_50M_SR (public domain, warna ketinggian bagus, resolusi terlalu kasar untuk taktis/war).

### 2.3 Relief bertingkat satu bahasa
- Arah cahaya + palet kertas **sama** semua level; yang beda hanya kekuatan: **region relief 10–14** (pewarnaan wilayah 60–70% dipertahankan), **taktis 14–18** (relief war + warna wilayah ±30%), **war 18–22** (tanpa wash wilayah).
- Tint hypsometric dari elevasi sebagai referensi warna lokasi: dataran rendah sage → tan → cokelat tinggi → pucat puncak; laut KERTAS tanpa warna konsisten semua level (keputusan Skipper: laut kertas seperti map world v4), pantai sepia lembut.
- Render langsung pada resolusi frame (1280×720 atau kelipatannya untuk supersample); sampel review disimpan PNG atau JPEG kualitas ≥92 — kompresi kasar mengaburkan topo dan border.

## 3. Masking border & lokasi dari map acuan per tahun (Cliopatria)

1. **Pilih tahun dulu.** Border dan lokasi mengikuti tahun episode/shot: saring poligon acuan dengan `FromYear ≤ tahun ≤ ToYear` (contoh pilot: Cliopatria tahun 1204, 146 polity). Tahun berubah di tengah episode (mis. 1204 → 1215) = mask diganti per shot/blok, bukan satu mask untuk semua.
2. **Mask = klaim fakta.** Setiap polity/warna wajib sumber batas + status (milik langsung / vasal / sengketa). Wilayah meragukan diputuskan **sebelum** render; warna salah = render ditahan. Contoh: Champagne/Flanders vasal Prancis tidak boleh biru solid Philip; Brittany 1203–1204 bukan milik langsung Angevin.
3. **Border vektor smooth detailed:** poligon digambar supersample (≥3×) + smoothing Chaikin (bobot **0,75/0,25 dua sumbu** — typo 0,25/0,25 menimbulkan garis vertikal gelap), di-clip Sutherland–Hodgman ke kanvas. Border tampil sebagai TEPI WASH cat-air (wobble/bloom/pooling pigmen di tepi dalam), bukan garis solid; vasal putus-putus sepia samar saja.
4. **Catatan jujur border acuan:** Cliopatria memakai garis pantai/batas modern sebagai kerangka lalu wilayah historis dipotong di atasnya — datanya historis, garisnya bisa **terlihat modern** (vonis Skipper v8). Mitigasi gaya: border tepi wash (bukan garis hitam tebal berhalo), wash cat-air menutupi kesan teknis, pantai digambar gaya kertas v4. Jangan mengarang border "lebih historis" tanpa sumber.
5. **Lokasi dari data, bukan dari gambar:** koordinat kota/pin dari daftar lokasi episode, diproyeksikan dengan **satu proyeksi yang sama** untuk mask, label, dan pin (proyeksi berbeda antar-lapisan = pin meleset). Pin kota wajib jatuh di darat, penanda kapal/rute laut di laut.
6. **Builder anti-bug:** wash warna opak + mask alpha terpisah (blend di atas transparan = RGB premultiply gelap); poligon di-clip ke kanvas sebelum digambar.

## 4. Styling map kita (cat-air v4 wash + kertas sobek)

Mengacu **region map basis-v4 terkunci** (`region-r1-basis-v4-persis.jpg`, vonis Skipper 2026-12-15: styling pakai style region map terkunci mulai colour, labeling, dll): kertas parchment, laut kertas krem, wash cat-air redup translusen (wine Angevin, biru Philip, oker HRE), border provinsi putus-putus sepia, label wilayah serif renggang huruf besar tinta gelap berhalo kertas, kota = cakram bintang emas + nama serif di sampingnya, perisai pihak + nama, label tahun di kanan atas peta. Font Alegreya/Alegreya Sans dari berkas font episode (font sistem/default DILARANG, termasuk fallback diam-diam).

1. **Nation colouring = wash cat-air**, bukan isian flat. Densitas acuan region basis-v4: event 0,38 / latar 0,16 / vasal 0,08 (HRE oker 0,34); subjek/pelaku bold, anggota arc terkait menyala lebih redup, latar muted.
2. **Arsir hanya tanah sengketa** — semua level termasuk world (Normandia ya; Khwarezm tidak; vasal bukan otomatis arsir).
3. **Vasal wash warna sama tuannya, opacity lebih rendah**, tanpa arsir/tekstur status, kecuali tanah itu sendiri sengketa.
4. **Warna label mengikuti wash wilayah yang disebut** (THE CATHARS kuning sesuai wash-nya). Label beda keluarga warna dari wash = salah.
5. **Label nama tempat 14,625 px @1280** (terkunci vonis mata Skipper), pelat kertas sobek menyusut sebanding, di **samping pin** tidak menutupi lokasi; satu label aktif, tetangga redup; satu nama per tempat per frame (label dasar yang sama dengan tag aktif tidak digambar — dobel = GAGAL); 0 tumpang tindih kotak label, celah ≥6 px, tag tidak menyentuh rel.
6. **Kertas sobek semua UI tanpa garis:** still, kartu fakta (model kertas sobek atraktif: pin/segel, judul + angka besar), legenda, tag, label tahun — tepi sobek jagged + bayangan, tanpa outline lurus ≥20 px. Bantalan kertas (238,229,208); bantalan abu-abu = GAGAL; kertas kosong terlihat ≤1% frame (perluas peta dasar ±1.250 px, bukan kertas polos).
7. **Year labeling wajib:** tahun aktif besar di rel + label tahun di kanan atas peta (gaya basis-v4, kecuali world v4 yang tidak dioverlay) + label tahun tick rel (1198–1215) tahun aktif terang; label region serif renggang di dalam wilayahnya; label AI generated pada still AI. Year/labeling hilang = GAGAL.
8. **Still bawah kiri 560×315** (keputusan Skipper, menggantikan 640×360 dan 830×467 lama); titik kejadian dibingkai kamera ke kanan/atas still, tidak tertutup still, ≥60 px bebas dari panel.
9. **Legenda satu saja, maks 3 baris**, hanya simbol yang benar-benar tergambar, muncul saat simbol pertama dipakai, tidak menetap, tidak tertutup still/panel, tidak menumpuk legenda lama.
10. **Panah hanya perjalanan:** kata gerak + asal + tujuan + jalur bersumber; mengikuti jalur asli (laut menyusuri laut/selat, darat jalan/lembah/koridor historis), kepala satu siluet, gate piksel rute laut 0 sampel darat kecuali ujung pelabuhan/pengecualian tercatat. **Dilarang di world map/prolog**; boleh region/taktis/pertempuran (battle maks 2/pihak). Panggilan/perintah tanpa perjalanan (mis. Innocent memanggil crusade) tanpa panah.
11. **Simbol per level:** world/prolog tanpa bendera/perisai/panah (pin + label sobek + wash arc + still); region semua wilayah berwarna + kota penting/event + perisai pihak event, tanpa blok pasukan; taktis semua berwarna/berlabel + arsir sengketa + panah bila gerak penting; battle tanpa wash wilayah, terrain tajam, blok pasukan kecil datar (1 blok = 1 kompi, 3–8/pihak sebanding angka bersumber), legenda wajib, perisai+nama pemimpin dekat formasi, ✕ kontak. Pohon pinus/logo pohon DILARANG (dihapus, vonis Skipper jelek); hutan cukup tekstur terrain.
12. **Seluruh arc terkait menyala bersama** saat arc disebut (daftar wilayah arc wajib di shot plan); subjek bold, anggota lain redup terbaca.

## 5. Pipeline kerja

1. **Tentukan tahun + wilayah + level** (world/region/taktis/war) per shot/blok dari shot plan `map-timeline`.
2. **Ambil DEM** Terrarium (atau tile hasil konversi GLO-30) pada zoom level; cache tile per proyek; catat sumber/lisensi/atribusi di README set + kartu kredit.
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
- Still menutupi titik kejadian atau <60 px darinya; still bukan bawah kiri 560×315 tanpa perintah Skipper.
- Panah di world/prolog, panah bukan perjalanan, panah memotong darat yang tidak dilalui jalur asli.
- Blok pasukan di region/taktis; battle tanpa legenda/✕ kontak/perisai pemimpin.
- Relief di luar gate bertingkat (region 10–14/taktis 14–18/war 18–22 terukur), DEM beda sumber per level, label AI generated hilang dari still, label region hilang/di luar wilayah, tanah sengketa (mis. Normandia John–Philip) tanpa arsir, marker <60 px dari still, shield di luar wilayahnya, kota dua titik, legenda simbol contact tidak tergambar/bertumpuk.
- Atribusi DEM hilang dari README set/kartu kredit.

## 7. Hubungan dengan skill lain

- `map-timeline` — episode utuh: konsep, naskah, shot plan, level zoom per shot, VO, rakit, QC episode. Aturan level/trigger/gerakan ada di sana; aturan **pembuatan petanya** ada di sini. Bila bertentangan soal peta dasar/DEM/mask/styling, skill ini yang berlaku; soal cerita/shot/gerakan, `map-timeline`.
- `video-qa` — gate QC frame/episode; gate peta di §6 dicerminkan ke sana.
- `story-and-shots` — spesifikasi visual per shot yang memesan peta dari skill ini.
