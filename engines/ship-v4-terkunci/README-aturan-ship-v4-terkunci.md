# Ship v4 Sonnet — TERKUNCI (Skipper, 2026-12-22 07:57 WIB)

Vonis Skipper atas sheet `asset-ship-sonnet-variasi-v4-20261222.png`: **"Kunci"**.
Aset war/micro ini terkunci apa adanya. Belum digabung/merge ke repo —
penggabungan menunggu perintah Skipper terpisah.

## Aturan terkunci

- Basis geometri: kapal Venesia existing engine `venice_symbol`
  (`_HULL/_SAILS/_SPARS/_PENNANT`), bukan kapal gambar ulang dari nol.
- **Bodi kapal cokelat kayu `#7A4F2B`, bukan hitam**; garis papan/tepi
  cokelat gelap `#4E311B`, tiang/penopang cokelat `#5D3D22`.
- **Layar ditinggikan +35%** dari pangkal (`SAIL_TALL = 1.35`,
  pangkal y=-0,26), layar krem `#F6EFDE`.
- **Dayung emas**: inti emas kusam `#CE9E3A`, tepi cokelat tua `#603E1A`,
  tebal total ±0,085r, 8 dayung, sama untuk semua faksi — warna dayung
  berbeda dari bodi dan layar.
- **Ujung dayung lonjong/oval** searah gagang (bilah panjang 0,30r,
  lebar 0,13r).
- **Dayung layer di atas bodi perahu**: bodi + pita lambung digambar dulu,
  lalu dayung di atasnya, sehingga pangkal dayung menimpa bodi.
- **Variasi warna faksi** pada garis layar + panji + pita lambung
  (kode warna produksi, bukan bendera asli):
  - Venesia `#285496`
  - Bizantium `#693A8C`
  - Latin / Crusader `#BE5228`
  - Mongol `#B63224` (anakronis untuk kapal laut 1258 — pakai hanya bila
    cerita memang membutuhkannya)
  - Mamluk `#186860`
  - Genoa `#961E46`
- Ukuran acuan sheet: war 48px, micro 86px, besar 300px; dayung emas oval
  terbaca di war dan micro.

## Isi folder

- `ship-v4-terkunci-sheet-20261222.png` — sheet yang dikunci Skipper
  (sha256 `bafdec0a2774556d42cc2d8ff86914cd347c7affe0a3d2911cdc92725a375d12`).
  Catatan: teks "belum dikunci" di dalam sheet adalah teks saat sheet
  dibuat; vonis "Kunci" 07:57 WIB menggantikannya.
- `ship_v4_terkunci.py` — salinan kode render v4
  (sumber: `~/workspace/produksi-1258/loop-micro-war/sonnet_ship_variasi_v4.py`,
  sha256 `325196d54d9c7e15aea838475f991daf3306efebf8c44ab429cd7ce5b56c816a`).
- `png/ship-<faksi>-war48.png`, `png/ship-<faksi>-micro86.png`,
  `png/ship-<faksi>-besar300.png` — PNG transparan per faksi hasil
  fungsi `kapal()` kode di atas.

## Batasan

- **Benteng/castle war/micro tetap salah kata Skipper dan tidak disentuh**
  dalam penguncian ini; jangan regenerate tanpa perintah baru.
- Logo lingkaran merah castle region/tactical tidak berubah.
- Belum merge/commit/push ke repo atlas-chronicle; aturan dicatat di
  skill `map-timeline` (worktree, belum commit) menunggu perintah gabung.
