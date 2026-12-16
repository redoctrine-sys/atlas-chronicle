# engine-block — config-driven block renderer (Atlas Chronicle 1204)

Refactor of `../perakitan-akhir/render_blok01_v5_20261215.py`. Logic in `block_engine.py`; everything episode/block-specific is data:
* `configs/blokNN.json` — block number, snapshot year, style (polity colours, short names, vasals, cities, hash palette), rail texts, cinematography limits, fixes.
* `../data-shot/blokNN.json` — per-shot data (cam, act/grey polities, pins, shields, routes, hatch, card, legend, still caption). Blocks 2-21 + prolog written by Muse; `blok01.json` exported from the v5 `SHOTS`.

    python block_engine.py configs/blok01.json --assets <asset_root> --out <dir> [--frames ..] [--times ..] [--stride N] [--sheet-frames] [--cache <dir>] [--legacy-compat]

`--legacy-compat` = fixes off. Status: frames equal to the original v5 render (0 px, 19 sample frames). Needs `peta/cliopatria.geojson` (unzip `peta/cliopatria.geojson.zip`),
`peta/ne_110m_land.geojson`, `peta/regional/ne_10m_land.zip` (Natural Earth, public domain) and optionally `peta/SR_50M/SR_50M.tif` (relief; without it hills are flat).
Pillow without libraqm: `smcp` is skipped (labels are upper-case, so no visible change).

## Map style (correction, Ridho 2026-12-16): follow the final v18 map style, not the old Block 1 style
Reference: `review-image/map-regen-1204-v18-hybrid/` (+ `map-regen-1204-v17/`, `map-regen-1204-v16/` for method/attribution) on branch `claude/map-collage-events`; commits v17 `6371119`, v18-hybrid `42c79e1`.
* **tactical + war**: terrain symbols (trees, hills, mountains, ...) drawn by reusing the SAME symbol modules as v18 (`scripts/sym16.py`, `symbols.py`, `kit.py`, placement from DEM elevation/slope; v18-hybrid = raster base + SVG vector layer for war). No separate/new placement code in the engine.
* **region**: follow v18 as-is (v17 removed all terrain symbols in region; softer border, wash 0.20/0.55). Whether region gets symbols is waiting for Ridho's answer.
* **world**: locked v4 asset, no DEM, no symbols.
* DEM = Terrarium; min tile zoom region z8, tactical z9, war z12 (visual rules 24.10). `SR_50M` only for the legacy `--legacy-compat` equivalence path (old v5 Block 1 renderer).
* Attribution: Terrarium (Mapzen / AWS Terrain Tiles), Cliopatria, Natural Earth (public domain).
Status: not implemented in engine-block yet (legacy path = v5 wash/relief). Block 1 frames stay 0 px vs v5 in `--legacy-compat`.
