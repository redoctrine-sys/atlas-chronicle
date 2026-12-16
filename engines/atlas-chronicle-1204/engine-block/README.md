# engine-block — config-driven block renderer (Atlas Chronicle 1204)

Refactor of `../perakitan-akhir/render_blok01_v5_20261215.py`. Logic in `block_engine.py`; everything episode/block-specific is data:
* `configs/blokNN.json` — block number, snapshot year, style (polity colours, short names, vasals, cities, hash palette), rail texts, cinematography limits, fixes.
* `../data-shot/blokNN.json` — per-shot data (cam, act/grey polities, pins, shields, routes, hatch, card, legend, still caption). Blocks 2-21 + prolog written by Muse; `blok01.json` exported from the v5 `SHOTS`.

    python block_engine.py configs/blok01.json --assets <asset_root> --out <dir> [--frames ..] [--times ..] [--stride N] [--sheet-frames] [--cache <dir>] [--legacy-compat]

`--legacy-compat` = fixes off. Status: frames equal to the original v5 render (0 px, 19 sample frames). Needs `peta/cliopatria.geojson` (unzip `peta/cliopatria.geojson.zip`),
`peta/ne_110m_land.geojson`, `peta/regional/ne_10m_land.zip` (Natural Earth, public domain) and optionally `peta/SR_50M/SR_50M.tif` (relief; without it hills are flat).
Pillow without libraqm: `smcp` is skipped (labels are upper-case, so no visible change).

## Map style note (visual rules §24.10, relayed 2026-12-16)
`SR_50M` is read only by the legacy Block 1 renderer (`--legacy-compat` equivalence). Production style v16: region, tactical and war base maps use **DEM Terrarium only**; terrain is shown by a symbol layer
(symbol positions from DEM elevation/slope, Poisson-disk), not by hillshade. Minimum tile zoom: region >= z8, tactical >= z9, war >= z12. World level: source not yet fixed in the rules (open question for Muse).

Attribution: Terrarium DEM tiles (Mapzen / AWS Terrain Tiles), Cliopatria (polity polygons), Natural Earth (public domain).
