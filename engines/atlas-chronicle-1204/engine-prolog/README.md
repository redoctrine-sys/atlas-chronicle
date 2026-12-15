# engine-prolog — config-driven prolog frame engine (Atlas Chronicle 1204)

Refactor of `../perakitan-akhir/render_prolog_v3_20261215.py`. Everything episode-specific (arcs, masks, colours,
opacity, pins, labels, panels, timing, rail, subtitle rules, audio levels, defect-fix switches) is in ONE json per
episode; `prolog_engine.py` holds logic only. First config: `configs/prolog-1204.json`.

    python prolog_engine.py configs/prolog-1204.json --assets <engine_root> --out out/ [--audio]
    python prolog_engine.py configs/prolog-1204.json --frames 119,544 --out out/        # selected frames (PNG)
    python prolog_engine.py configs/prolog-1204.json --sheet-frames --out out/          # 12 contact-sheet frames + lembar.jpg
    python prolog_engine.py configs/prolog-1204.json --legacy-compat ...                # all fixes OFF, v3 label seeds (bit-identical to v3)

`--assets` defaults to the parent of this folder. `--audio` needs the VO wavs + BGM (see `MISSING_ASSETS.md`);
without it a silent mp4 is written. Paths in the config are relative; masks use `@world/` (= `peta/`) and `@prolog/`
(= `peta/mask-prolog-20261214/`).

## Config sections
`inputs` (format, shot plan, base map, fonts, mask dirs) · `frame` · `projection` · `colors` · `arcs` (named mask
lists: mask, colour, alpha, hatch, clip_lat_min, split_lat/part, point masks) · `wash_states` (arc groups per row,
alpha caps) · `variants` + `timing.events` (P04 "Normandy lost" blend) · `camera` · `labels` (per row: text, lon/lat,
colour, side, dy) · `captions` · `rail` · `timing` (label delay, row blend, panel in/out/fade/Ken-Burns) ·
`subtitles` · `audio` · `label_style` · `fixes` (switches) · `fix_params`.

## Defect fixes (switchable in `fixes`)
| id | defect | fix |
|---|---|---|
| a `ocean_labels_edge_guard` | baked ocean labels (ATLANTIC/PACIFIC/INDIAN/SOUTHERN) cut by frame edge or panel (K19) | labels detected on the base map by ink colour (5 found); removed from the map (inpainted) and re-blended with alpha = f(distance to frame edge); fully gone before a cut or panel overlap |
| b `label_pin_collision` | pins drew over/under labels; labels stacked on each other or on other pins | pins are drawn first, all labels after; per row a layout search picks the smallest side/dy move that clears every pin ring and label box |
| b2 `label_leader` | moved label too far from its node | one straight leader line (label colour, cream casing) from pin ring to label box |
| c | faint circle, Egypt frame | **not a defect of the engine**: paper stain baked in the base PNG (no pin exists there). Left as is. |
| d | England pin vs England wash | pin (-1.5, 52.5) is on base-map land, projection matches island extremes (Lizard/Orkney/St David's within 1-2 px); wash alignment cannot be tested here: `mask-england.png` missing (see MISSING_ASSETS). Not changed. |

## QA (qa/)
* `make_test_assets.py` builds a substitute asset tree (empty/substitute masks, placeholder stills) — only for equivalence testing.
* `run_legacy.py` runs the original v3 script unchanged (patched only to skip ffmpeg and dump frames).
* `check_prolog.py` per-frame gate (G1 ocean label cut/under panel, G2 label over another pin, G3 label overlap, G4 safe area) on `engine_report.json`.
* `report/` before/after sheets.
Results (15 frames: 12 sheet frames + 3 extra times): `--legacy-compat` vs original = **0 px different on all 15**;
fixes ON vs original: diff only inside ocean-label boxes (a: 960–3144 px/frame, edge-hugging) and label areas (b);
rail and subtitle band 0 px. Gate: original 24 failures, new engine 0.
The repo's `cek_*` scripts need an animatic builder module (`--builder`) and do not apply to this engine; `check_prolog.py` re-implements the relevant ones (cek_terpotong, cek_label_tumpang_jangkar, cek_lokasi_dalam_frame intent).
Label seeds: default `crc32` (deterministic across runs); v3 used `hash()` (varies per run unless PYTHONHASHSEED fixed).

Dependencies: none new (Python 3, numpy, Pillow, scipy, ffmpeg).
