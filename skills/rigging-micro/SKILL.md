---
name: rigging-micro
description: 'Rig gerak pasukan di skala micro 20 km dengan blok 0,70 dan denah datar: jarak pendek, stagger terasa, kontak dekat. Pakai saat menulis atau memeriksa war.gerak dengan model_perang micro.'
---

# Rigging micro 20 km (v0.1.0, 2026-12-23)

> **Status: UJI, BELUM KUNCI.** Perintah Skipper 2026-12-23 21:38-21:42;
> semua angka, nama, dan ketukan di sini usulan Opus sampai divonis.
> Yang berubah hanya movement. Blok, logo, shield, kapal, panah gradasi
> A, peta, dan furniture terkunci tetap apa adanya.
> Skema data bersama: `map-timeline` SKILL §"Rigging per model perang".
> Mesin: `mapstyle/rigging.py`; tes: `tools/test_rigging.py`.

## Bedanya dengan war 350 km
| | War | Micro |
|---|---|---|
| Blok | 36x88 px | 54x132 px x 0,70 |
| Regu per pihak | 2-4 | 1-3 |
| Rute sekali fase | 300-800 px | 100-350 px |
| Stagger antar blok | 0,06-0,16 dtk | 0,12-0,18 dtk |
| Desakan saat kontak | 7 px | 10 px |
| Morph titik | sedang | lebih kuat |

## Rig unit
- Blok lebih besar di layar, jadi rute pendek sudah terasa. Pakai lebih
  banyak fase pendek, bukan satu lintasan panjang.
- Denah kota tetap datar, tidak bergerak. Regu di luar dinding memakai
  model ini; bila ada yang melewati dinding, pakai `castle`.
- Air/sungai yang tergambar di base adalah rintangan nyata: rute harus
  lewat jembatan yang tergambar.

## Fase dan beat
`maju`, `mundur`, `kejar`, `serbu`, `flank`, `tembak`, `rout`, `regroup`
(rasa sama dengan `rigging-open-plain`, ancang-ancang lebih besar).
Beri tiap fase 1,2-3 dtk, terikat kata kerja VO. Masuk dari war lewat cut
bersih; mulai gerak pertama 0,5-0,9 dtk sesudah cut supaya mata sempat
membaca denah.

## Contoh
`contoh-data-shot.json`: umpan, dua sayap, rout ke jembatan, 10 dtk.

## Dilarang
- Mengubah skala blok 0,70 atau zoom 20 km.
- Banner di micro; blok 3D atau denah piktorial.
- Blok melintasi sungai atau dinding di luar jembatan/gerbang.
