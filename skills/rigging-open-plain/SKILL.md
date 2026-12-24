---
name: rigging-open-plain
description: 'Rig gerak pasukan untuk shot war dataran terbuka (umpan mundur, sayap mengepung, kontak, rout, regroup), acuan klip Ain Jalut Skipper dan Cannae. Pakai saat menulis atau memeriksa war.gerak dengan model_perang open_plain.'
---

# Rigging perang dataran terbuka (v0.1.0, 2026-12-23)

> **Status: UJI, BELUM KUNCI.** Perintah Skipper 2026-12-23 21:38-21:42;
> semua angka, nama, dan ketukan di sini usulan Opus sampai divonis.
> Yang berubah hanya movement. Blok, logo, shield, kapal, panah gradasi
> A, peta, dan furniture terkunci tetap apa adanya.
> Skema data bersama: `map-timeline` SKILL §"Rigging per model perang".
> Mesin: `mapstyle/rigging.py`; tes: `tools/test_rigging.py`.

## Acuan: dua klip Ain Jalut dari Skipper
Dibedah frame demi frame (12 dtk, 24 fps):

| Detik | Klip micro (`9ef9...`) | Yang diambil |
|---|---|---|
| 0,5-2,2 | garda depan Baybars dan Mongol saling mendekat; panah sudah penuh sebelum blok jalan | panah dulu, baru unit |
| 2,3-3,1 | kontak pertama: hanya barisan depan goyah, belakang tetap rapi | morph menurut jarak ke titik kontak |
| 3,1-4,9 | garda depan mundur di panah putus, sudah rapi lagi sekitar 3,5; Mongol mengejar lebih lambat | feigned retreat; pulih jadi blok |
| 5,0-6,6 | sayap muncul dari garis putus, menyapu melengkung utara dan selatan | `muncul` + `flank` |
| 6,7-7,9 | kepungan rapat, titik kedua pihak bercampur | kontak kedua |
| 8,0-11 | Mongol pecah ke timur mengikuti panah rongga, makin pudar | `rout` |
| 8,6-10,5 | Mamluk kembali jadi blok sementara musuh masih lari | regroup tumpang tindih dengan rout |

Klip kedua (`d5fd...`, 0,9-4,2 dtk) menunjukkan kolom panjang di jalan
yang mekar jadi garis tempur saat tiba. Rotasi blok di kedua klip **tidak
ditiru**: unit terkunci tegak lurus kamera.

## Rig unit
- Satu **regu** = beberapa blok utuh. Pecah pasukan dengan membagi
  indeks `blok` satu pihak ke beberapa regu: `utama`, `umpan`,
  `sayap_utara`, `sayap_selatan`.
- Pusat regu menyusuri jalur; blok menggantung lewat formasi: `garis`
  untuk maju, `kolom` untuk flank, `baji` untuk serbuan kavaleri,
  `slot` untuk massa yang bentuknya dijaga.
- Regroup otomatis: fase gerak terakhir selalu pulang ke `pos_frac`.

## Fase dan rasa gerak
| Aksi | Rasa | Panah |
|---|---|---|
| `maju` | berat, laju rata, rem halus | serang |
| `serbu` | ancang mundur 9 px, makin cepat, tiba masih melaju lalu terpental 8 px | serang |
| `mundur` | lepas cepat, rem panjang | mundur |
| `kejar` | berangkat bertahap antar blok, barisan meregang | serang |
| `flank` | kolom melengkung, blok depan jalan dulu | flank |
| `tembak` | diam, hentakan kecil per salvo | tembakan |
| `rout` | titik menyebar dan memudar; blok pecah bergiliran | rout |

## Beat ke kata VO
Kontak jatuh di kata kerja benturan ("struck"), bukan di awal kalimat.
Pengejar mulai 0,2-0,5 dtk sesudah umpan mundur. Beri jeda diam minimal
0,3 dtk sebelum sayap muncul; jeda itulah yang membuat jebakan terbaca.
Rout mulai di "broke", saat pengepung masih menekan.

## Contoh
`contoh-data-shot.json`: umpan, kejar, kepung, rout dalam 13 dtk.

## Dilarang
- Semua blok bergerak serentak, atau satu pihak bergerak sebagai satu lempeng.
- Morph titik di luar kontak/rout; memutar blok mengikuti arah jalan.
- Umpan mundur tanpa pengejar, atau rout tanpa kontak.
- Lebih dari 2 panah bersamaan per pihak.
- Rute karangan tanpa `sumber` atau tanda schematic.
