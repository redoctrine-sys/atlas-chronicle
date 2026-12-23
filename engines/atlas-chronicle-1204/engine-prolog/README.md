# engine-prolog — config-driven prolog frame engine (Atlas Chronicle 1204)

Refactor of `../perakitan-akhir/render_prolog_v3_20261215.py`. Everything episode-specific (arcs, masks, colours,
opacity, pins, labels, still panel, timing, rail, subtitle rules, audio levels, defect-fix switches) is in ONE json per
episode; `prolog_engine.py` holds logic only. First config: `configs/prolog-1204.json`.

    python prolog_engine.py configs/prolog-1204.json --assets <asset_root> --out out/ [--audio]
    python prolog_engine.py configs/prolog-1204.json --frames 119,544 --out out/        # selected frames (PNG)
    python prolog_engine.py configs/prolog-1204.json --sheet-frames --out out/          # 12 contact-sheet frames + lembar.jpg
    python prolog_engine.py configs/prolog-1204.json --legacy-compat ...                # all fixes OFF, 440x248 panel, v3 label seeds (bit-identical to v3)

`--assets` defaults to the parent of this folder. `--audio` needs the VO wavs + BGM (see `MISSING_ASSETS.md`); without it a silent mp4 is written.
Paths in the config are relative to the asset root; masks use `@world/` (= `peta/`) and `@prolog/` (= `peta/mask-prolog-20261214/`).
Stills and VO are found by shot code in `inputs.still_dir` / `inputs.vo_dir` (pack layout `still/P02.png`, `vo/P01.wav`), else by the shot_plan path.

## Config sections
`inputs` · `frame` · `projection` · `colors` · `arcs` (named mask lists: mask, colour, alpha, hatch, clip_lat_min, split_lat/part, point masks) ·
`wash_states` (arc groups per row, alpha caps) · `variants` + `timing.events` (P04 "Normandy lost" blend) · `camera` (rows, phases, `panel_anchor_x`) ·
`labels` (per row: text, lon/lat, colour, side, dy) · `captions` · `rail` · `panel` · `timing` · `subtitles` · `audio` · `label_style` · `fixes` · `fix_params`.

## Still panel (config `panel`)
`panel` = {w, h, x, margin_bottom, caption_h, radius, cover_crop}. Default **560x315, left-bottom** (x=24, bottom margin 18).
The v3 script hard-coded a 440x248 panel and stretched the 3:2 stills to 16:9; `--legacy-compat` (or `--panel-size 440x248`) reproduces that.
The format file v6.5 states an 830x467 panel (x24-854); the v3 prolog script never used it, so equivalence was proven at 440x248.
830x467 is reachable with `--panel-size 830x467`.

## Defect fixes (switches in `fixes`, all ON by default)
| id | defect | fix |
|---|---|---|
| a `ocean_labels_edge_guard` | baked ocean labels (ATLANTIC / PACIFIC x2 / INDIAN / SOUTHERN) cut by the frame edge or covered by the panel (K19) | labels detected on the base map by ink colour (5 found), removed from the map (inpainted) and re-blended with alpha = f(distance to frame edge); fully gone before any cut, and faded under the panel |
| b `label_pin_collision` | pins drawn between labels; labels stacked on each other or on another pin | pins first, all labels after; per row a layout search picks the smallest side/dy move that clears every pin ring, label box and the panel |
| b2 `label_leader` | moved label too far from its node | one straight leader line from pin ring to label box (label colour, cream casing) |
| `panel_cover_crop` | still stretched 3:2 -> 16:9 | crop to the panel aspect |
| `panel_aware_camera` | 560x315 panel would cover events on the left | rows with a still anchor the event at 68 % of the map width |
| c | faint circle, Egypt frame | **not an engine defect**: paper stain baked into the base PNG (no pin there). Unchanged. |
| d | England pin vs England wash | pin (-1.5, 52.5) is on base-map land; projection matches island extremes within 1-2 px. Wash alignment cannot be tested: no England-only mask is in the pack (the England wash uses the identical-content `mask-angevin.png`; duplicate `mask-england.png` removed 2026-12-23). Unchanged. |

## QA (qa/)
* `make_test_assets.py <engine_root> <dest> [<pack_dir>]` builds the test tree (real stills/VO/BGM from the pack; 16 prolog masks substituted/empty).
* `run_legacy.py` runs the original v3 script unchanged (patched only to skip ffmpeg and dump frames).
* `check_prolog.py` per-frame gate on `engine_report.json`: G1 ocean label cut / under panel, G2 label over another pin, G3 label overlap, G4 safe area, G5 label/pin under the panel.
* `diff_report.py` per-frame diff with allowed-change regions. `report/` holds the before/after sheets.
The repo `cek_*` scripts need an animatic builder module (`--builder`) and do not apply to this engine; `check_prolog.py` re-implements the relevant checks.
Label seeds: default `crc32` (deterministic); v3 used `hash()` (varies per run unless PYTHONHASHSEED is fixed); QA uses `--seed-mode python_hash` with PYTHONHASHSEED=0.

Dependencies: none new (Python 3, numpy, Pillow, scipy, ffmpeg; UnRAR/7z only to unpack the asset pack).
