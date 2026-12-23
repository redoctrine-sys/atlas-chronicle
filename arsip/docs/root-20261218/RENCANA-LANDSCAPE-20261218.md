# Rencana landscape (diizinkan Skipper 2026-12-18, menggantikan penundaan)

Cakupan dari Skipper: glyph gunung/bukit dari DEM yang ada; rumpun pohon ilustratif tanpa nama; sungai lebih terlihat di region/tactical; rumput stepa; landscape di SEMUA level peta (bukan hanya war). Di war map landscape selalu ada, fitur cerita paling jelas, latar tenang.
Syarat: tes contact sheet dulu sebelum render video. Pengerjaan Sonnet saja.

## Urutan terhadap P0
P0 berjalan di `perbaikan-p0-1204`. Landscape menyentuh `mapstyle/kit.py` / `engine.py` / layer terrain -> kunci cache SEMUA shot berubah. Maka landscape dikerjakan SETELAH P0 data/gate selesai dan contact sheet P0 diperiksa, bukan bersamaan.

| # | Langkah | Menyentuh cache? | Catatan |
|---|---|---|---|
| 0 | P0 sedang jalan: preflight, label near-year, BUDA, shield (data), contact sheet | tidak (data/config) | selesai dulu |
| 1 | Contact sheet P0 diperiksa, simpan frame sampel regresi (sebelum landscape) | tidak | acuan sebelum/sesudah |
| 2 | Sisa P0: gate legenda di engine, verifikasi deny-list, wash lewat `polity_override` | tidak | |
| 3 | L1 inventaris: apa yang sudah ada (`terrain_layer`, `terrain_background.py` di `war_wt` belum diuji, DEM Terrarium z7, `Placer` pohon) | tidak | baca saja |
| 4 | L2 desain bahasa visual: glyph gunung/bukit (dari gradien DEM, ambang tinggi), rumpun pohon ilustratif tanpa nama, sungai (garis lebih tebal region/tactical), tekstur rumput stepa; satu palet per level | tidak | sketsa 3 frame |
| 5 | L3 implementasi di layer terpisah (bukan ubah kit.py render_base); flag `style.landscape` per blok, default MATI | ya, hanya bila flag nyala | engine lama tetap bisa render |
| 6 | L4 contact sheet 6 frame/level (sage region, tactical, war, stepa) sebelum/sesudah, diperiksa Skipper | - | gerbang sebelum video |
| 7 | L5 war map: landscape selalu ada, kontras rendah (latar tenang), fitur cerita (blok pasukan, rute, benteng) paling jelas | ya | gate kontras: elemen cerita lebih kontras dari landscape |
| 8 | Render video | - | hanya setelah L4 disetujui; M14 tetap menunggu Skipper |

## Risiko
- Cache: setiap perubahan `mapstyle/*` membuat render ulang semua shot; jadwalkan sekali.
- Normalisasi relief per frame (`render_base`) membuat tampilan antar-frame berbeda; glyph harus dari DEM absolut, bukan persentil per frame.
- Label/shield/pin tidak boleh tertutup landscape (gerbang label-collision sudah ada; tambahkan zona hindar).
- Tidak ada gate otomatis untuk "tenang" vs "jelas"; ditakar lewat contact sheet oleh Skipper.
- `terrain_background.py` di `war_wt` belum pernah dilihat; jangan dipakai sebagai dasar tanpa uji.
