# engine-block — config-driven block renderer (Atlas Chronicle 1204)

Refactor of `../perakitan-akhir/render_blok01_v5_20261215.py`. Logic in `block_engine.py`; everything episode/block-specific is data:
* `configs/blokNN.json` — block number, snapshot year, style (polity colours, short names, vasals, cities, hash palette), rail texts, cinematography limits, fixes.
* `../data-shot/blokNN.json` — per-shot data (cam, act/grey polities, pins, shields, routes, hatch, card, legend, still caption). Blocks 2-21 + prolog written by Muse; `blok01.json` exported from the v5 `SHOTS`.

    python block_engine.py configs/blok01.json --assets <asset_root> --out <dir> [--frames ..] [--times ..] [--stride N] [--sheet-frames] [--cache <dir>] [--legacy-compat]

`--legacy-compat` = fixes off. Status: frames equal to the original v5 render (0 px, 19 sample frames). Needs `peta/cliopatria.geojson` (unzip `peta/cliopatria.geojson.zip`),
`peta/ne_110m_land.geojson`, `peta/regional/ne_10m_land.zip` (Natural Earth, public domain) and optionally `peta/SR_50M/SR_50M.tif` (relief; without it hills are flat).
Pillow without libraqm: `smcp` is skipped (labels are upper-case, so no visible change).
