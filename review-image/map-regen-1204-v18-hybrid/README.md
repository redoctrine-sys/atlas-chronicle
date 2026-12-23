# v18-hybrid — uji render gabungan (war map saja)

Uji, bukan pengganti v17. Region dan taktis tidak diubah. v17/v16/v15 dan world v4 tidak disentuh; set lama `referensi-terkunci` DITOLAK Skipper 2026-12-16, diarsip di `arsip/docs/review-image/referensi-v12-ditolak/`.

## Pipeline
1. `scripts/build_war18.py` (Python, builder v17 yang sama, seed sama): menulis **dasar raster** `war_hyb_base_map.png` (2240×1244: kertas, relief DEM, sungai, hachure, kastil, banner, legenda, bingkai) dan `war_hyb_vec.json` (posisi/warna semua objek vektor). Pohon, bukit, gunung, label, border Normandia, panah, pleton, X, bendera HQ **tidak** ada di PNG dasar.
2. `scripts/node/render.mjs` (Node + d3-shape + d3-geo + resvg-js): menggambar lapisan SVG dari JSON itu. Placement simbol = hasil Python (primitif PIL direkam jadi SVG oleh `vec18.py`), **bukan placement baru**: 55 gugus pohon, 10 gugus gunung, 44 bukit; 0 piksel simbol menimpa label/unit.
3. `scripts/pack.py`: komposit SVG di atas dasar, MP4 6 s 30 fps (FFmpeg, 2× encode md5 sama), lembar banding.

## Bukti (`hybrid_report.json`)
- Dasar tanah: L* 84,9 / C* 12,3 (identik dengan v17 — render_base yang sama). Komposit still v17 vs hybrid, area peta: ΔE76 rata-rata 3.18, p95 15.56; L* 78.83 → 78.76, C* 14.01 → 14.21 (selisih utama dari label NORMANDY yang dipindah dan simbol yang kini vektor).
- Cek proyeksi d3-geo vs proyeksi Python: galat maks 2.3e-10 px (web-mercator affin; 2 titik fit, 2 titik uji).
- Waktu: vektor (resvg, 1120 px) 250.7 ms/frame rata-rata (maks 376.8); komposit+simpan PNG Python 529.0 ms/frame (didominasi tulis PNG); 180 frame.
- `compare_still_v17_vs_v18.jpg`, `compare_keyframes_v17_vs_v18.jpg`, `zoom3x_v17_left_v18_right.jpg` (v17 = raster 1120 px diperbesar 3×; hybrid = dasar 2240 px + vektor dirender asli 3360 px).

## Temuan
- Simbol, label, panah dan pleton tajam di 3×; dasar raster tetap lunak (2240 px) — tajam penuh butuh dasar resolusi lebih tinggi.
- Pohon hybrid tanpa bayangan lembut raster; outline lebih tipis. Label NORMANDY di v16/v17 ternyata terpotong tepi atas legenda (metrik overlap tidak menghitung legenda); di build hybrid dipindah naik. Kini hampir menyentuh banner "Les Andelys" — belum disetel.
- Tanpa batas: palet diekspor dari Python (`vec.palette`), tidak ada `palet_peta.py`/`peta/fonts`/kunci L12 di repo ini; font Alegreya diinstansiasi statis dari VF (`make_fonts.py`).

## Dependensi baru (lokal, `scripts/node/package.json`)
Node v24.14.0 sudah terpasang (tidak diinstal). npm: `d3-shape`, `d3-geo`, `@resvg/resvg-js` (+ transitif d3-array, d3-path, internmap, binary resvg platform). Python: fontTools (sudah ada). `node_modules/` tidak di-commit.

## Jalankan
`python -I make_fonts.py <data> hybrid/fonts`; `python -I build_war18.py` (env MAP_DATA/MAP_TILES/MAP_OUT); `cd node && npm i && node render.mjs <out>/war_hyb_vec.json <out>/vec all`; `python -I pack.py`. Hanya commit lokal; belum di-push.

> Salinan di branch aktif sejak 2026-12-21 (dari `claude/map-collage-events`) atas keputusan Skipper; file mp4 uji tidak ikut disalin (repo publik tanpa mp4 belum rilis).
