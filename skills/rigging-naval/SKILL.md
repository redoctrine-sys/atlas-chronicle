---
name: rigging-naval
description: 'Rig gerak armada ship v4 terkunci: garis tempur, skuadron pecah dan bergabung, boarding, lari ke pelabuhan, olak dan angin. Pakai saat menulis atau memeriksa war.gerak dengan model_perang naval.'
---

# Rigging perang laut (v0.1.0, 2026-12-23)

> **Status: UJI, BELUM KUNCI.** Perintah Skipper 2026-12-23 21:38-21:42;
> semua angka, nama, dan ketukan di sini usulan Opus sampai divonis.
> Yang berubah hanya movement. Blok, logo, shield, kapal, panah gradasi
> A, peta, dan furniture terkunci tetap apa adanya.
> Skema data bersama: `map-timeline` SKILL §"Rigging per model perang".
> Mesin: `mapstyle/rigging.py`; tes: `tools/test_rigging.py`.

## Rig unit
- Unit = **PNG ship v4 terkunci** (6 pihak: venesia, bizantium, latin,
  mongol, mamluk, genoa), dipasang lewat `sektor.kapal`. War 48 px,
  micro 86 px. `sektor.hadap` = arah haluan saat tiba.
- Kapal utuh selamanya: tidak pernah jadi titik, tidak diputar.
  Balik arah = cermin, melebur 0,35 dtk di awal fase.
- Skuadron = regu. Armada 6 kapal dibagi `ven_tengah` dan `ven_sayap`.

## Fase dan rasa gerak
| Aksi | Rasa |
|---|---|
| `maju` | akselerasi dan rem masing-masing sekitar 40% waktu; tanpa ancang-ancang mundur |
| `flank` | skuadron berbaris satu kolom, stagger 0,26 dtk |
| `boarding` | tiap kapal menuju sisi lambung satu kapal `target`, lalu bergesekan pelan |
| `mundur`/`kejar` | seperti maju, saling menyusul |
| `rout` | kapal lari satu-satu ke pelabuhan dan **masih melaju** saat shot habis |

- `angin.arah` memperlambat ruas melawan angin dan mempercepat ruas
  searah angin. Wajib `sumber` atau tanda schematic.
- **Olak**: dua garis krem di belakang kapal, makin panjang saat makin
  cepat. Ini elemen gambar baru, jadi **[USULAN]** sampai divonis.
- Panah: serang, flank, mundur, rout; `tembakan` untuk panah atau katapel.

## Beat ke kata VO
Pecah skuadron di "split", sayap berangkat lebih dulu, boarding menempel
di "boarded". Kontak ditahan sampai akhir shot (`selesai` kosong).

## Contoh
`contoh-data-shot.json`: Genoa lawan Venesia, 12 dtk.

## Dilarang
- `serbu` infanteri, morph titik, atau kapal berhenti mendadak.
- Kapal di darat atau di sungai sempit pada base war.
- Kapal Mongol di laut 1258 (anakronis menurut README ship v4),
  kecuali cerita memang membutuhkannya.
- Base laut generatif belum ada untuk episode ini: jangan memakai warna
  polos dari tes sebagai base produksi.
