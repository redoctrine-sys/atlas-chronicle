# Engines — Atlas Chronicle

Engine aktif seri Atlas Chronicle ada di `atlas-chronicle-1204/`:

- `engine-block/` — renderer blok config-driven (`block_engine.py`,
  `configs/blokNN.json`, data di `../data-shot/blokNN.json`). Ini engine
  render episode 1204 yang berlaku; cara jalan dan gate di
  `engine-block/README.md` dan skill `atlas-chronicle-engine`.
- `engine-prolog/` — renderer prolog episode 1204.
- Data hidup: `data-shot/`, `format/v6.5.json`, `shot_plan.json`,
  `naskah-1204-v3.19.11.md`, `credits-manifest.json`,
  `ep_assets_manifest.sha256`, `data-medan-war/`, `peta/` (basis v4,
  mask, font Alegreya), `audio-final/`.

Acuan peta terkunci: region+tactical `review-image/map-regen-1204-v17/`,
war `review-image/map-regen-1204-v18-hybrid/` (branch aktif sejak
2026-12-21), world v4 tanpa DEM. Skill pengikat: `map-creator`,
`map-timeline`, `atlas-chronicle-engine`; keputusan di
`docs/KEPUTUSAN-DAN-PERTIMBANGAN.md`.

## Legacy / arsip di dalam folder episode (jangan dipakai produksi baru)

- `atlas-chronicle-1204/tirai-fase/` — **legacy/arsip**: skrip tirai
  babak lama, sudah dibatalkan (babak tanpa kartu/tulisan di layar,
  2026-12-21). Folder dipertahankan sebagai riwayat ep1; jangan
  dihapus tanpa perintah Skipper, jangan dipakai untuk episode baru.
- `atlas-chronicle-1258/` — scaffold episode 2 (24 config gate fail,
  data kosong, naskah Baghdad belum terkunci).

## Riwayat

Renderer/builder/gate lama 10–17 Des 2026 (`segmen-*`, `uji-*`,
`perakitan-akhir`, `buat-set-v*`, `scripts/`, `qc.py`, laporan lama,
dan sejenisnya) diarsipkan 2026-12-21 ke `docs/arsip/engines-lama/`.
Jangan dipakai untuk produksi; sebagian menunjuk path lokal yang tidak
ada di repo ini. `map-collage-events` diarsip di
`docs/arsip/map-collage-events/`.

Repo ini publik: mp4 episode yang belum rilis tidak boleh di-push.

## Atribusi data

- DEM: Terrarium tiles (Mapzen; Copernicus EU-DEM; USGS
  3DEP/GMTED2010/SRTM; NOAA ETOPO1).
- Batas wilayah historis: Cliopatria (Seshat, CC BY 4.0) —
  `peta/cliopatria.geojson.zip` di akar repo, ekstrak ke asset root.
- Coastline/sungai: Natural Earth (public domain).
- Font: Alegreya / Alegreya Sans, SIL OFL 1.1.
