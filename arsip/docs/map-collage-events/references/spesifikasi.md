# Spesifikasi angka — map-collage-events v0.1.0

Semua angka di sini adalah nilai tes 2026-12-09 (mockup putaran 2 + tes animasi 27 dtk) yang disetujui Skipper sebagai arah. Bingkai 1280×720, 30 fps, area peta 1056×623, rel x1056–1280, band subtitle y623–720. Implementasi: `scripts/collage.py` (elemen), `scripts/anim.py` (gerak).

## Palet

| Peran | Nilai |
|---|---|
| Kertas kartu/lembar fakta | (246,239,222) |
| Tinta (ketik, spidol, rute) | (36,30,26) |
| Aksen terakota (tag, kursor, highlighter, strip rel) | (178,74,32) |
| Tepi gunting potongan | (252,250,244), 5–6 px |
| Bayangan potongan | (40,28,16), alpha 42 %, blur 5, offset (5,6) |
| Marker: ibu kota / kota / pertempuran | emas (245,190,50) / biru (100,175,225) / merah (225,45,45), tepi gelap |
| Titik peta ingatan | (52,40,28), Ø 5 px |
| Rel (v6.4) | (84,74,62) 80 %, teks (236,226,204) |

## Font

| Elemen | Font |
|---|---|
| Judul kartu kiri atas | Alegreya 30, bobot 560 |
| Judul lembar fakta | Alegreya 25, bobot 700 |
| Isi lembar fakta | Alegreya 16, bobot 450 |
| Tag (tanggal, lokasi, sumber) | Special Elite 10–14, huruf besar |
| Spidol | Permanent Marker 18–20, miring −3…−6° |
| Ransom | campuran Alegreya 800 / Special Elite / Alegreya Sans Bold, 34 ±12 %, miring ±7° |
| Rel, legenda, subtitle, kredit | Alegreya Sans (v6.4) |

## Elemen

- **Kartu kiri atas:** (14,10), lebar 380, tinggi 26 + 34×baris + 14; tag tanggal ditempel di (14,0) di atas kartu. Ketik 1 huruf/frame mulai t_in + 0,13 dtk; kursor 2×26 px terakota.
- **Tag:** padding 7 px, tinggi = font + 10, kertas terakota teks krem (lokasi/tanggal) atau kertas krem teks tinta (sumber, kota netral); miring ±1,5–2°.
- **Ransom:** satu potongan per huruf, jarak antarpotongan −24 px (tumpang); 1 huruf / 3 frame; highlighter terakota alpha 55 %, tinggi 7 px, terbuka dalam 0,4 dtk sesudah huruf terakhir.
- **Panel (mode panel):** lukisan 360×302 miring −1,6° di (24,150); lembar fakta 250×300 miring +1,2° di (384,164); tag tanggal di (424,174). Garis titik tinta 3 px (4/6) dari (652,320) ke lokasi.
- **Kliping:** lukisan yang sama diskalakan 0,42×; offset dari lokasi ditentukan `Layout` (preferensi kiri bawah); selotip krem 60×18 alpha 75 %.
- **Heraldik:** perisai 104–112 px, miring −5°, tepi gunting putih; tag sumber di bawahnya.
- **Prop:** 60–90 px, tepi gunting 5 px.
- **Spidol rute/lingkaran:** 3–4 px, putus-putus 6/5 (rute) atau 7/6 (busur dunia), panah 9–11 px.
- **Garis penuntun:** 2 px, putus-putus 3/4, dari tepi terdekat potongan ke titik, hanya bila >40 px.
- **Marker:** aktif X r10 / titik r7 + cincin denyut r10→36 alpha 0,9→0 dalam 0,8 dtk (sekali); lampau r6/r5/r4; peta ingatan titik 5 px.

## Gerak

| Gerak | Nilai |
|---|---|
| Slap masuk | skala 1,12 (f0) → 0,97 (f2) → 1,00 (f4); alpha 0,35 + 0,35/frame |
| Peel keluar | 5 frame: skala 1 → 0,85, alpha 1 → 0 |
| Tinta terungkap | rute 0,5 dtk; lingkaran 0,45 dtk; garis titik panel 0,35 dtk; busur dunia 0,9 dtk |
| Kamera antarwilayah | 1,6 dtk sine in-out (zoom diinterpolasi log) |
| Kamera ke dunia (lompatan jauh) | 2,0 dtk sine in-out |
| Drift | +0,5 %/dtk zoom sesudah kamera diam |
| Panel → kliping | 1,0 dtk sine in-out; lembar fakta + tag pudar 0,35 dtk |
| Rel | list naik 44 px / 400 ms ease-out cubic (2 event: 88 px / 500 ms); strip baru slap mulai 3 frame sesudah langkah |
| Jeda antar-elemen dalam satu event | 0,2–0,3 dtk |

## Kamera (dari map-timeline v6.4)

Z1 dunia = 1,049 (isi tinggi area peta), Z2 wilayah 2,2–2,6, Z3 lokal 3,2–3,5; batas atas 3,5. Pusat layar peta (528,311).

## SFX (placeholder sintetis — `scripts/sfx/`)

| Kejadian | Berkas | Level |
|---|---|---|
| Slap potongan/kartu/panel | slap, slap2, slap3 (bergiliran) | −10 dB |
| Huruf ransom | slap | −16 dB |
| Ketik (tiap 2 huruf) | type, type2, type3 | −20 dB |
| Spidol/tinta | marker | −14 dB |
| Kamera pindah | whoosh | −16 dB |
| Langkah rel | tick | −14 dB |
| Peel / panel mengecil | peel | −14 dB (kartu keluar −20 dB) |
| Di bawah semua | room (loop) | ±−50 dBFS RMS |

Tes 27 dtk tanpa VO terukur −32,2 LUFS, puncak −11,9 dBFS — sengaja rendah untuk duduk di bawah narasi.
