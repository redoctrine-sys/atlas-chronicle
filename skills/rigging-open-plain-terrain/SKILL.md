---
name: rigging-open-plain-terrain
description: 'Rig gerak pasukan saat terrain mengubah gerak: dataran kering, sungai atau jembatan, bukit atau lereng, hutan atau rawa. Pakai saat menulis atau memeriksa war.gerak dengan model_perang open_plain_terrain.'
---

# Rigging dataran dengan terrain A-D (v0.1.0, 2026-12-23)

> **Status: UJI, BELUM KUNCI.** Perintah Skipper 2026-12-23 21:38-21:42;
> semua angka, nama, dan ketukan di sini usulan Opus sampai divonis.
> Yang berubah hanya movement. Blok, logo, shield, kapal, panah gradasi
> A, peta, dan furniture terkunci tetap apa adanya.
> Skema data bersama: `map-timeline` SKILL §"Rigging per model perang".
> Mesin: `mapstyle/rigging.py`; tes: `tools/test_rigging.py`.

Aksi, formasi, dan beat sama dengan `rigging-open-plain`. Yang berbeda:
zona `medan` mengubah laju dan bentuk regu saat blok melewatinya.

## Empat terrain (nama = USULAN, menunggu vonis Skipper)
| Kode | Terrain | Medan wajib | Laju di zona | Yang terlihat |
|---|---|---|---|---|
| A | dataran kering | - | 1,00 | garis lebar, stagger normal |
| B | sungai/jembatan | `jembatan` atau `arungan` | 0,55 / 0,45 | garis menyempit jadi satu kolom, antre, menyeberang, mekar lagi |
| C | bukit/lereng | `lereng_naik` atau `lereng_turun` | 0,60 / 1,35 | tersendat saat naik, meluncur saat turun; stagger 2,6x |
| D | hutan/rawa | `hutan` atau `rawa` | 0,60 / 0,45 | blok masuk dan keluar satu-satu; stagger 4,5x |

- Waktu tiba tetap terikat kata VO: melambat di zona berarti lebih
  cepat di luar zona. Rute yang panjang di zona butuh waktu lebih lama.
- `frac` zona = kotak `[x0,y0,x1,y1]` yang menutup sungai/bukit **yang
  tergambar di base terkunci**. Jangan menggambar terrain baru.
- Untuk B, sediakan jarak sesudah tepi seberang minimal sepanjang
  kolom, supaya blok terakhir selesai menyeberang sebelum mekar.
- Kontak paling kuat di B: saat separuh kolom baru menyeberang.

## Contoh
`contoh-data-shot.json`: satu contoh per terrain A, B, C, D.

## Dilarang
- Blok menyeberang sungai di luar `jembatan`/`arungan`.
- Garis lebar melewati jembatan; kolom tetap sempit sesudah lapang.
- Zona di tempat yang basenya tidak menggambarkan terrain itu.
- Menyebut letak jembatan/arungan pasti tanpa sumber.
