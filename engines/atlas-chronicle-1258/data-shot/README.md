# data-shot episode 2

Status 2026-12-22: `blok04.json` masuk repo sesudah vonis Skipper
"Shot plan oke" 13:04 WIB (17 shot: B4-01…B4-15, B4-17, JN4;
B4-16 memang tidak ada di naskah terkunci). Blok lain
(`blok01.json`…`blok03.json`, `blok05.json`…`blok24.json`) belum
ada — satu file per blok, sejajar shot plan, diisi hanya sesudah
shot plan blok itu divonis.

Field panel_* (`panel_kata_kunci`, `panel_start_dtk`,
`panel_kata_kunci_dtk`) sumber tunggalnya data-shot — lihat skill
`atlas-chronicle-engine` §"Field gate episode 2+".

`blok04.json` belum siap render: scaffold/dataset belum lengkap
(warna Abbasid/Armenia belum ada, Georgia tanpa polygon, posisi
schematic BELUM VERIFIED, timing panel null karena VO belum
diproduksi, still belum ada). Zoom region 2000 / tactical 1000 /
micro 20 km terkunci (Skipper 2026-12-23 10:33 WIB 'Micro ganti 20 km' + 10:34 'ukuran blok pasukannya kecilkan 30%', menggantikan 10 km); blok pasukan micro skala 0,70; war 350 terkunci generatif; lima level terkunci 2026-12-22 23:09. JN4 tanpa
quote (`alasan_tanpa_quote` tercatat; Sa'di belum terverifikasi,
jangan tampilkan). Kata VO terkunci v1.0 tidak diubah.

## Prolog (`prolog.json`) — data beat, 2026-12-24

13 baris (P01–P13), 22 beat, 11 api. Nomor blok 0.

**Kata VO tidak ada di repo.** Tiap baris hanya membawa `vo_ref`,
`vo_sha` (sha256 teks baris persis, UTF-8) dan `n_kata`; tiap beat
membawa `kata: [mulai, selesai]` (indeks kata per baris, mulai 0,
inklusif; kata dipisah spasi).

| Field beat | Isi |
|---|---|
| `visual` | `world` / `still` / `data-sheet` + uraian |
| `peran_peta` | beat world: `fullscreen-orientasi` / `fullscreen-simultanitas` |
| `inset` | induk + pin + `bingkai` (potongan wilayah) + `ukuran` (hanya data sheet P06a/P06b; still bersih) |
| `data_sheet.model`, `kolom` | `vox-klasik-dua-klaim`; keadaan kolom kosong/terisi/redup |
| `api_nyala` | id api yang menyala; `"semua"` di P12 |
| `transisi_masuk` | jenis + alasan (X1); `alasan_sumber` = `dokumen` atau `usulan-L4` |
| `gerak` | gerak yang dideklarasikan; `cut-ke-gerak` (X2) mulai di frame cut |
| `wadah`, `kolom` | wadah kosong → terisi (X3): P06a → P06b, P01a → P12 |
| `kamera.bingkai_dari` / `bingkai_ke` / `bingkai_contoh` | [cx, cy, skala] di world 1920x1080; contoh = bingkai frame sheet bila diambil di tengah gerak |
| `kamera.base` | `3840` untuk world yang di-zoom |
| `penanda_tempat` | id api still; beat sebelumnya wajib zoom-in ke api itu |
| `keterangan`, `b1` | label wash bukan api; pertanyaan yang dibuka dan dijawab di beat yang sama |
| `pukulan` | hanya P12 |
| `aset` | status aset |

`pertanyaan[]` (B1) mencatat `dibuka_di` → `dijawab_di`; `null` berarti
belum dijawab di prolog. `dijawab_rencana: "Blok N"` + `alasan_terbuka`
= sengaja terbuka (info, bukan WARN). Kolom kosong boleh (napas).

Penataan **v5** (2026-12-24, ATURAN UJI PROLOG, belum kunci final sampai klip bersuara divonis mata/telinga Skipper):
P04 dan P05 dipecah menjadi zoom + still; P06 memakai inset potongan
wilayah; P07b memakai still selat. Aturan: ATURAN-AKTIF `[UP-…]`.
Arsip di aset ep2 `prolog-frame-by-frame/`: `arsip-data-v3/`,
`arsip-data-v4/`. Jangan jalankan `make-sheet-prolog-v3.py` (menulis
ulang `prolog.json`) atau versi v4. Sheet sekarang:
`make-sheet-prolog-v5.py`, hanya membaca data.

`api-prolog.json`: `label_layar` = nama yang disebut VO; bila tidak,
`label_alasan` wajib.

Status aset: **belum ada yang terkunci atau diatestasi**; semua still
(P01b, P03b, P04b, P05b, P07b, P09b, P10b) dan data sheet P06a/P06b `kandidat`.
Beat world tidak diberi field aset.

Status api dihitung `beat.status_api`: `nyala` disebut di beat itu,
`redup` sudah pernah nyala (P01a: semua redup), `mati` belum terkumpul.

### Laporan beat (alat baca, **bukan kuota**)

Dari akar repo:

    python3 engines/atlas-chronicle-1204/engine-block/mapstyle/beat.py \
      engines/atlas-chronicle-1258/data-shot/prolog.json \
      --api engines/atlas-chronicle-1258/data/api-prolog.json [--json]

Detik adalah **PERKIRAAN** (jumlah kata / 2,24), bukan timing final.
Detik, rentetan, dan kemunculan tidak punya ambang; yang menggagalkan
hanya kesalahan struktur (celah kata, rujukan, jumlah api, hash).

### Masukan berkata VO (di luar repo)

    python3 engines/atlas-chronicle-1258/engine-block/tools/siapkan_prolog.py

Membaca naskah terkunci dan script produksi di `~/workspace/your_files/`,
memverifikasi hash, lalu menulis `~/.cache/atlas-1258-prolog/prolog-vo.json`.
`--cek` hanya memverifikasi. Hasilnya jangan disalin ke repo.

Config prolog ada di `../engine-block/configs/blok00.json` (= gabungan
`configs-tipis/blok00.json`, `data_shot` menunjuk file ini,
`snapshot_year` null; judul tahun 1251-1264 belum divonis) dan preflight
baris P membacanya. Belum dibuat: `prolog.engine.json` (cam/level per
shot); `block_engine.py` belum membaca data beat ini sebagai shot engine.
