# Set image review peta 1204 v7 — 2026-12-15

Untuk review Skipper + Duet. Hapus/ganti sesudah direview. Menggantikan v6.

Akar masalah v6 diperbaiki dari dasar, bukan hapus manual:
1. Peta dasar TANPA label: Natural Earth SR_50M shaded relief (tidak ada label baked, tidak ada hapus manual, tidak ada sobekan map).
2. DEM sama semua level: satu sumber relief SR_50M, relief bertingkat hanya beda kekuatan kontras (region lemah, taktis sedang, war kuat).
3. Border vektor Cliopatria tahun 1204, digambar supersample 3x + smoothing Chaikin, smooth dan detailed.
4. Map datar, bukan 3D: relief hanya bayangan datar, tanpa perspektif/ekstrusi.
5. Logo pohon pinus vektor rapi, satu gaya.
6. Still bawah kiri 560x315 (keputusan Skipper), kertas sobek semua UI, panah hanya perjalanan, legenda satu maks 3 baris, label tidak dobel karena dasar tanpa label.

Catatan jujur: SR_50M relief melunak di zoom taktis/perang (DEM Seine lokal lebih tajam, tapi memakai itu berarti DEM tidak sama); border Cliopatria kasar di zoom perang; warna laut/darat masih pucat.
