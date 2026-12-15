# Engines — Atlas Chronicle 1204

Semua engine/renderer/builder/QC produksi pilot Atlas Chronicle
"The World When Constantinople First Fell (1198–1215)", disalin dari
folder produksi lokal dengan struktur relatif dipertahankan di
`atlas-chronicle-1204/`. Path absolut lokal sudah diganti path relatif
terhadap root `atlas-chronicle-1204/`; tidak ada secret/API key.

## Engine utama

- `atlas-chronicle-1204/peta/render_peta_dunia_1204_v4.py` — renderer
  peta dunia cat-air v4 (basis world map terkunci).
- `atlas-chronicle-1204/perakitan-akhir/render_prolog_v3_20261215.py` —
  engine frame/animasi Prolog v3: wash arc (negara satu arc menyala
  bersama), pin, label kertas sobek, still panel, timeline rail,
  subtitle.
- `atlas-chronicle-1204/perakitan-akhir/render_blok01*_20261215.py`
  (v1–v5) dan `render_prolog*_20261215.py` (v1–v5), sampel template
  transisi/fullscreen.
- `atlas-chronicle-1204/buat-set-v7.py` … `buat-set-v14.py` — builder
  set review peta region/taktis/war.
- `segmen-01/` … `segmen-10/` — builder/renderer/gate per segmen lama.
- `ikon-peta-ukiran/`, `gerak-sampel-20261214/`, `tirai-fase/`,
  `banding-dem-20261215/`, `scripts/` (shot plan, VO, sinkronisasi),
  `peta/` + `peta/regional/` (mask, basis region, render regional).

Cara jalan (contoh): dari `engines/atlas-chronicle-1204/` jalankan
`python3 perakitan-akhir/render_prolog_v3_20261215.py`. Sebagian script
mengasumsikan dijalankan dari root folder ini; periksa konstanta path
di kepala file bila aset tidak ditemukan.

## Aset yang ikut

- Base peta dunia v4: `peta/peta-dunia-1204-plain-v4.png` dan varian
  borderless; mask polity `peta/mask-*-v4.png`; JSON data peta kecil.
- Font Alegreya + Alegreya Sans di `peta/fonts/` (SIL Open Font
  License 1.1 — lihat `peta/fonts/LICENSE-Alegreya.txt`).
- `format/v6.5.json` (+ v6.4), `shot_plan.json`, `assets.json`,
  shot-plan/data-event JSON per segmen (<5 MB per file).

## Yang tidak ikut, dan kenapa

- Video render (mp4), audio/VO, still hasil generate, frame render,
  cache: ukuran proyek total ±21 GB, bukan engine.
- Tile DEM Terrarium/Copernicus dan data geografi mentah besar
  (Cliopatria/Natural Earth unduhan): diunduh ulang dari sumbernya.
- Naskah, log-usage, zip konteks, file cadangan: bukan engine.
- Script yang mereferensikan `external/map-collage/` butuh repo/folder
  map-collage terpisah; script VO/TTS butuh layanan suara + kredensial
  sendiri lewat environment variable.

## Atribusi data

- DEM: Terrarium tiles (Mapzen; Copernicus EU-DEM; USGS
  3DEP/GMTED2010/SRTM; NOAA ETOPO1).
- Batas wilayah historis: Cliopatria (Seshat, CC BY 4.0).
- Coastline/sungai: Natural Earth (public domain).
- Font: Alegreya / Alegreya Sans, SIL OFL 1.1.
