# Config tipis Atlas Chronicle 1258 (aditif)

Config lama di `../configs/blok01.json` .. `blok24.json` **tidak diganti** dan
masih menjadi yang dibaca engine dan preflight. Folder ini menyatakan isi yang
sama secara berlapis. Belum ada yang memakainya untuk render.

## Lapisan

`gaya-terkunci.json` -> `episode.json` -> `blokNN.json` (00..24)

| File | Isi |
|---|---|
| `gaya-terkunci.json` | `style.*` yang sama di blok biasa dan Blok 4, ditambah dua perbaikan Blok 4: `panel.pan_margin: 0` dan `fixes.terrarium: true` |
| `episode.json` | bawaan 1258: `_status` template, `block`, `inputs` (dengan templat `{NN}`), `legend`, `panel` (ukuran), `gates_qa`, serta `style.cities: []`, `style.short: {}`, `style.polity_override_file`, `style.lima_level_terkunci.zoom_km.world: null` |
| `blokNN.json` | hanya yang beda per blok |

Data Blok 4 (kota, warna, base Baghdad, `expected_shots`, `tail_s`, `_status`,
`world_map`, `city_priority`, `near_year_*`, dan lain-lain) tetap di
`blok04.json`; tidak ada bukti itu bawaan episode.

## Semantik gabung

- dict + dict: rekursif, lapisan lebih spesifik menang;
- list dan skalar: diganti utuh;
- `null`: nilai biasa, bukan penanda hapus;
- `pengecualian._hapus`: daftar path bertitik yang dibuang sesudah semua
  lapisan digabung. Path yang tidak ada = galat. Dict induk yang kosong akibat
  penghapusan ikut dibuang. Kunci yang mengandung titik tidak bisa ditunjuk;
- `{NN}`: hanya diisi di string `episode.json`;
- satu path diisi lewat kunci semantik sekaligus `pengecualian` = galat.

## Kunci blok

| Kunci | Path lama |
|---|---|
| `nomor` (wajib) | `block.number` |
| `tahun` | `block.snapshot_year` |
| `kota` | `style.cities` |
| `warna.realm_palette`, `warna.spec` | `style.realm_palette`, `style.spec` |
| `base.war`, `base.micro` | `style.war_micro_terkunci.base_war_asset` / `base_micro_asset` |
| `judul` | tidak dikeluarkan: skema lama tidak punya field judul |
| `pengecualian` | override berbentuk skema lama + `_hapus` |

Blok 01-03 dan 05-24 tidak punya tahun, kota, warna, atau base di config lama,
jadi kuncinya tidak ditulis. Blok 01-24 tidak punya `judul` karena config lama
tidak memuatnya.

## Celah dibanding Blok 4

`panel.pan_margin` dan `fixes.terrarium` hanya ada di config lama **Blok 4**.
Blok 01, 02, 03, 05, 06, 07, 08, 09, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19,
20, 21, 22, 23, 24 tidak punya keduanya dan menyatakannya lewat `_hapus`.
Menutup celah satu blok = buang entri `_hapus` itu (sengaja berbeda dari config
lama, jadi tes kesetaraan dan tes celah perlu diubah bersamaan).

Field lain yang juga hanya ada di Blok 4 dan **belum** dinaikkan ke gaya
(menunggu vonis): `style.frame_furniture_terkunci.border_assets`,
`style.terrarium_style` (engine sudah berbawaan `v17`),
`style.war_micro_terkunci.base_war_style` / `base_micro_style`,
`style.region_tactical_terkunci.vonis_banner_wash_20261223`.

## Blok 00 (prolog)

Isinya `nomor`, `judul` metadata, dan pengecualian prolog. Mewarisi seluruh
gaya (termasuk `pan_margin: 0`, `fixes.terrarium`) dan bawaan episode:
`_status` diganti, `expected_shots` 13 (baris P01-P13; 20 beat),
`snapshot_year` null (judul tahun 1251-1264 belum divonis Skipper),
`tail_s` 1.2, gate `fail`, `world_map` `peta/world-1258-polos.png`,
`cities`/`short` kosong, `data_shot` `data-shot/prolog.json` (data beat nyata
di repo episode; data-shot engine cam/level belum ada), `still_dir`
`still-blok00`, dan `zoom_km.world` episode dihapus supaya sama dengan
deklarasi lima level blok lain/gate preflight. Hasil gabungannya disimpan
sebagai `../configs/blok00.json` (yang dibaca preflight) dan uji kesetaraan
`test_blok00` membuktikan gabungan = config itu nol beda.

## Ketipisan

| File | Baris / byte | Config lama |
|---|---|---|
| `blok00.json` | tipis | `../configs/blok00.json` (hasil gabungan) |
| `blok01..03`, `05..09` | 9 / 101 | 672 / 44145 |
| `blok10..24` | 9 / 102 | 672 / 44146 |
| `blok04.json` | 282 / 7676 | 921 / 51242 |
| `gaya-terkunci.json` | 646 / 43280 | - |
| `episode.json` | 44 / 1015 | - |

## Pakai

```sh
python3 -B gabung_config.py 4                    # ke stdout
python3 -B gabung_config.py 0 --keluar /tmp/x/blok00.json
python3 -B gabung_config.py --semua --keluar /tmp/x
python3 -B -m unittest -v test_gabung_config     # dari folder ini
```

Hasil gabungan tidak disimpan di repo. `--keluar` ke folder ini atau
`../configs` ditolak. Kesetaraan yang diuji adalah nilai JSON (tipe ketat, list
urut); urutan kunci dan format teks tidak dijamin sama.

Selama `configs/` masih sumber yang dipakai engine, perubahan di sana harus
disalin ke lapisan ini; tes kesetaraan akan gagal bila keduanya menyimpang.
