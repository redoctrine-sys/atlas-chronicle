---
name: rigging-castle-war
description: 'Rig gerak pengepungan: melingkar, garnisun rapat dinding, tembakan, sortie, breach, rout keluar gerbang. Pakai saat menulis atau memeriksa war.gerak dengan model_perang castle.'
---

# Rigging pengepungan dan benteng (v0.1.0, 2026-12-23)

> **Status: UJI, BELUM KUNCI.** Perintah Skipper 2026-12-23 21:38-21:42;
> semua angka, nama, dan ketukan di sini usulan Opus sampai divonis.
> Yang berubah hanya movement. Blok, logo, shield, kapal, panah gradasi
> A, peta, dan furniture terkunci tetap apa adanya.
> Skema data bersama: `map-timeline` SKILL §"Rigging per model perang".
> Mesin: `mapstyle/rigging.py`; tes: `tools/test_rigging.py`.

## Rig unit
- **Garnisun** di dalam kota diam rapat dinding dalam (terkunci). Ia
  hanya bergerak bila punya aksi `sortie`, `mundur`, atau `rout`.
- **Pengepung** dibagi: `lingkar` (menahan kepungan) dan `penyerbu`
  (masuk breach). Lingkar tidak ikut menyerbu; ring tetap tertutup.
- Dinding dilewati **hanya** di medan `gerbang` atau `breach`. Regu
  otomatis menguncup jadi kolom di zona itu, titik rout ikut menguncup.

## Urutan fase
1. `kepung`: kolom berat tiba bergiliran lalu menempati slot.
2. `tembak`: hentakan per salvo + panah tembakan; boleh berulang.
3. `sortie`: keluar cepat lewat gerbang, kontak singkat, `mundur` masuk.
4. `breach`: kolom rapat, makin cepat sampai mulut dinding, mekar di dalam.
5. `rout`: sisa garnisun keluar dari gerbang seberang, menyebar di luar.

Beri jeda 0,5-1,0 dtk tanpa gerak antara tembakan terakhir dan breach.
Kontras diam lalu jebol lebih kuat daripada gerak terus-menerus.

## Beat ke kata VO
Breach mulai sesudah "gave way", bukan bersamaan. Rout di "fled".

## Contoh
`contoh-data-shot.json`: sortie, breach, rout dalam 14 dtk (micro).

## Dilarang
- Blok menembus dinding; garnisun mengambang di tengah kota.
- Menggambar benteng baru, retakan dinding, atau katapel: belum ada aset
  terkunci, jadi cukup movement dan panah.
- Breach atau sortie yang tidak ada di sumber. Baghdad 1258: titik
  persis katapel dan jebolan masih [BELUM VERIFIED].
