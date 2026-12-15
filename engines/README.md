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

## Perbaikan audit Duet (2026-12-15)

Backup sebelum perbaikan: repo `redoctrine-video-skills-backup-20261215`
(commit 1e8ebe6, tanpa paket RAR).

Sudah diperbaiki dan terverifikasi:
- Still panel disamakan **560×315 bawah kiri** (terkunci Skipper) di
  format/v6.5.json, map-timeline v0.3.56, video-qa v1.1.9, map-creator
  v0.1.11. Ukuran lama 830×467/640×360 tinggal riwayat.
- `skills/map-timeline/VERSION` disinkronkan 0.1.0 → 0.3.56.
- Gate membaca format produksi sekarang: `naskah_cek.py` dan
  `vo_manifest.py` mengenali kode P01/B1-01 + format bullet
  `- **P01** [TAHUN: x] — teks`; 0 baris terbaca = exit 1 (false pass
  dicegah). `gvo_cek.py` menerima skema manifest produksi `baris[]`.
  `rencana_cek.py` punya adapter blok/baris shot_plan. `rakit_babak.py`
  menurunkan babak/offset/rincian_jeda/mt dari shot_plan sekarang.
- Runner satu pintu: `atlas-chronicle-1204/qc.py semua` (exit nonzero
  bila ada GAGAL).
- `map-creator` terdaftar di orchestrator `redoctrine-video` dan
  dirujuk `map-timeline`.
- File usang map-collage-events diarsipkan ke
  `skills/map-collage-events/archive/` (tidak dihapus).
- Kontrak config episode: `atlas-chronicle-1204/episode-1204.yaml`.

Masih belum (jujur):
- `rencana_cek` kini membaca shot_plan tetapi tetap GAGAL: format
  produksi tidak menyimpan jenis_beat/kelas/rute/klaim_narasi/
  bukti_visual per shot. Field itu harus ditambah ke shot_plan atau
  aturannya dipindah ke config — belum diputuskan.
- Render masih membaca shot_plan hanya untuk timing + vo.file; kamera
  masih hardcoded di script render per blok.
- Belum ada assembler episode penuh; `rakit_babak` baru diadaptasi
  formatnya, belum teruji render penuh.
- VO fisik, still, dan naskah terkunci tidak ada di repo ini (ada di
  paket produksi), jadi gvo_cek/naskah_cek atas data asli butuh path
  dari paket itu.
