# Verifikasi jalur data: wash, label, still selingan — 2026-12-19

Basis `muse-engine-lanjut-20261218` 655bf87, cabang `muse-data-wash-20261219`.
Tanpa render blok penuh (render contact sheet agen utama aktif): bukti = simulasi
geometri Cliopatria + near_year_tol + near-year-not-before + polity-override
(replika `clio_dicts_for`), titik uji di bawah; preflight blok 2/5/7/8/10/14
exit 0 (temuan info saja; preflight belum membaca override/year_dec).
Frame visual BELUM dites — vonis mata Skipper atas contact sheet tetap penentu.

## Wash yang diperbaiki (data/polity-override.json + year_dec data-shot)

- **Byzantium**: override hapus wash diperluas 1204.28–1300 (jendela lama
  berhenti 1205.99, wash kembali di snapshot ≥1206). `year_dec` Blok 8
  dipasang per shot dari VO: B8-01 Jan 1204 … B8-10 12 Apr (Byzantium ada),
  B8-11 13 Apr (Thrace kosong, Latin belum ada), B8-18 9 Mei (Latin),
  B8-23 1205.3 (Nicaea). Titik Thrace: 1204.27 Byzantine → 1204.29 kosong →
  1205/1206/1215 Latin. Greece 1205: Thessalonica.
- **Normandia**: subtract Angevin + union France diperluas sampai 1300.
  `year_dec` B10-07..13 dipasang. Rouen: Mar 1204 Angevin → 24 Jun 1204
  France → 1214 France.
- **Lohara**: wash dibuang mulai 1172 (Cliopatria meneruskannya termasuk
  Pamir). Titik Pamir 1203: kosong. Pengganti Kashmir tidak dikarang.
- **Gahadavala**: wash dibuang mulai 1198. Kannauj 1203: Ghurid saja.
- **Zengid**: wash dipotong ke kotak Mosul/Aleppo/Jazira
  (lon 35.5–46, lat 32.5–38.5, sama dengan label_box). Mosul 1214: Zengid;
  Armenia: Georgia; Azerbaijan: Shirvan.
- **Brythons**: wash dibuang mulai 1101. Snowdonia tetap Kingdom of
  Gwynedd (polity terpisah); Wales tengah/Galloway kosong.
- **Khwarezmid Dynasty**: wash dibuang mulai 1202 (Empire mulai 1202).
- **Suku B2 / Mongol B14**: wash suku sudah ada di override; `year_dec`
  B2-01..07 + B14-13..15 dipasang supaya timing-nya benar. B2-02 (1202):
  Tatar/Kereit/Naiman/Merkit terpisah, tanpa Mongol Empire. B2-09 (akhir
  1203): Tatar+Kereit masuk Temujin, Naiman terpisah. B14-05 Chakirmaut:
  pin + Tayang di Naiman, bukan wash Mongol; pin Mongols di wash Temujin.
  B14-13 kurultai 1206.3: Naiman+Onon di Mongol Empire.
- **Bug data override**: entri hapus-total lama memakai `subtract` poligon
  dunia; bila polity absen, engine justru menambahkan poligon itu sebagai
  wash. Semua entri hapus-total (Sind-Habbari, Byzantium, Great Jin,
  Lohara, Gahadavala, Brythons, Khwarezmid Dynasty) kini `intersect`
  geometri kosong: menghapus bila ada, dilewati bila absen.

Belum beres / belum terbukti frame: wash Rum Aegean + Jin utara 1233 sudah
ada override-nya dari sebelumnya, tidak diubah jalur ini, belum dibuktikan
frame; warna Brittany/Anjou + Jin/Song antarshot wilayah engine/visual;
pengganti wash Kashmir sesudah Lohara menunggu data bersumber.

## Still selingan

- **B15-06 + B21-01**: file di branch identik byte-per-byte dengan file yang
  disetujui Skipper (`still-pengganti-20261218/`): sha256 B15-06
  `33994874…585d5`, B21-01 `72461617…57b5`. Subjek dibuka dan cocok:
  Yue Fei berlutut dari belakang di halaman Song basah, pejabat berpaling;
  Innocent dari belakang memegang piagam segel rusak di atas anglo, baron
  menengadah. Non-grafis, tanpa teks terbaca/anakronisme terlihat.
- **11 fallback** (file ada semua di `still/<kode>` aset, subjek vs VO):
  - B1-01 Innocent berkhotbah 1198 — cocok, non-grafis, tanpa teks.
  - B1-03 ambil salib di turnamen Écry 1199 — cocok (ksatria berlutut,
    salib merah), non-grafis.
  - B3-01 tawaran tiba di Zara Jan 1203 — cocok (surat, armada di pelabuhan).
  - B4-03 George III memahkotai Tamar — cocok, dari belakang.
  - B6-09 ikon dihancurkan/dilebur 1203 — cocok, non-grafis.
  - B7-01 Richard wafat 1199 — **GAGAL non-grafis**: ukuran penuh terlihat
    darah di punggung + baut crossbow. Diganti varian lama produksi
    `s24-v045-richard-wafat.png` (jenazah tertutup kain diusung dari
    Châlus, tanpa darah) → `still-selingan/B7-01.webp` 1792×1008,
    sha256 `199ad29a…0a0b0`, tersambung di data-shot blok07 +
    selingan.json. Aset root render harus disinkronkan sesudah merge.
  - B10-06 Eleanor wafat Apr 1204 — cocok (ranjang wafat, biarawati,
    dari belakang), non-grafis.
  - B10-15 shield-money John — cocok (koin/timbangan), tanpa teks terbaca.
  - B19-15 James kecil bersama Simon 1211 — cocok (dewasa+anak dari
    belakang, kamp/kastel); orientasi 1680×1408, crop fullscreen perlu
    dilihat di contact sheet. Gulungan kecil pseudo-teks tidak terbaca.
  - B20-19 Runnymede Jun 1215 — cocok (meja piagam, padang, sungai, tenda).
  - B20-21 piagam disegel lilin — cocok (close-up segel hijau),
    pseudo-tulisan tidak terbaca.
  Cek masa: tidak ada objek/teknologi/teks modern terlihat pada ke-13;
  B7-01 lama juga helm/armor terasa belakangan, penggantinya lebih aman.
  Vonis mata Skipper belum ada untuk pengganti B7-01.

## Usulan aturan skill (tidak ditempel: file skill engine wilayah jalur lain)

1. Wash = klaim fakta sama seperti label: deny-list label wajib pasangan
   override wash; label hilang tapi wash tinggal = belum selesai.
2. Entri hapus-total override memakai `intersect` geometri kosong, bukan
   `subtract` dunia (engine menambahkan subtract saat polity absen).
3. Shot dalam tahun transisi (jatuh kota, penyerahan, kurultai) wajib
   `year_dec` dari VO; snapshot pertengahan tahun menggeser wash berbulan.
4. Still selingan fallback wajib cek ukuran penuh, bukan contact sheet
   kecil saja: darah B7-01 hanya terlihat di ukuran penuh.
