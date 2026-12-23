# CHECKPOINT — engine-prolog (config-driven engine)

## Round 1 (prolog) — status
Done: config-driven prolog engine; legacy-compat equals original v3 (0 px on 146 sample frames, real stills/VO, 440x248 panel);
fixes a/b + leader line (label colour, 1.6 px config `leader.width_px`, continuous, only for moved/detached labels);
panel 560x315 left-bottom as config `panel` (+ cover crop, panel-aware camera anchor, panel as label obstacle);
label appears only after the camera settles (`label_after_camera_still`); gate `qa/check_prolog.py` G1-G5 = 0 failures on 146 frames (original v3: 178);
camera metrics + limits from Muse/Kowalski advice in config `cinematography` (written to engine_report.json `camera`).
Camera gates currently FAIL for the prolog (baseline, by design of v3): max pan ~84 %/s (limit 10), zoom ~1.7 log/s (limit 0.15), big moves ~4.9/min (limit 1.5).

## Round 1 numbers (real assets from RAR 380ed20, 16 real prolog masks from fe70ea0, rebased on 429e674)
* legacy-compat vs original v3: 146 sample frames, max diff 0.
* per-fix isolated diff vs original: changes only inside ocean boxes / label areas / panel (0 px outside allowed regions).
* gate G1-G5 on ALL 4008 frames of the full render: 0 failures (original v3: 178 on 146 frames).
* audio (prolog-final.mp4, 133.6 s): -16.2 LUFS integrated, true peak -1.8 dBTP, LRA 4.7 LU (target -16 +-0.5, TP <= -1.0).
* camera gates: label-still window PASS; pan 84 %/s, zoom 1.71 log/s, big moves 4.9/min FAIL (v3 camera, not redesigned yet).
* legend: format v6.5 `legenda.posisi` = bawah-timeline-bar (engine checks it; prolog has no legend).
* England pin is inside the England wash mask (10 px deep), but that mask is mask-angevin (also covers western France; duplicate mask-england removed 2026-12-23): ask Muse for an England-only mask.

## Round 2 (camera redesign + still slots) — prolog
* `fixes.stations_camera`: 3 stations (W world, M middle Eurasia 48E/40N z2.0, E world end). Moves only at row 1 (W->M) and row 11 (M->E) + intro; duration derived from limits (`cinematography.pan_max_pct_per_s`, `zoom_log_max_per_s`, x pi/2 for sine-ease peak), assert that a move fits its row. Labels appear `label_gap_s` after the move ends (`label_hold_s` when no move).
* camera gates: pan 2.4 %/s (<=10), zoom 0.150 log/s (<=0.15), big moves 1.35/min (<=1.5), label-still window 0 moving frames in all rows -> PASS (was 84 %/s, 1.71, 4.9/min).
* `fixes.panel_slots`: still slot picked per row from `panel.slots` (left-bottom, right-bottom, left-top, right-top), shrinking 560x315 -> `min_w` 440 in `step_w` 40 steps, first slot not overlapping the event box (pin + label reserve); fixed for the whole still (no jump). Slot + size per shot in `engine_report.json` `panel_slots`. `panel_aware_camera` now off (slots replace it).
* layout search `dy_max_px` 130; unresolved labels are logged (`unresolved`).
* gates G1-G5 on stride-10 render (401 frames): 0 failures.
* TODO: G6 explicit panel/event-box overlap number in check_prolog, wash/arrow/troop boxes in event box (only pins+labels now), slide animation when slot changes between consecutive stills, (done) full render: 4008 frames, gates 0 failures; -16.2 LUFS, TP -1.8 dBTP, LRA 4.7.

## Round 3 — Block 1 conversion: STOPPED, needs input (2026-12-16)
Analysis done, no engine code written for blocks yet. Reasons:
1. **Legacy comparison impossible.** `perakitan-akhir/render_blok01_v5_20261215.py` reads `peta/cliopatria.geojson` and `peta/ne_110m_land.geojson` (+ whatever `peta/regional/render_peta_regional_uji90.py` loads). None is in the repo or in the production pack, so the original cannot run and "legacy mode == Muse production render" cannot be proven. NEED: those files (or the actual blok01 production mp4/frames to compare against).
2. **Only Block 1 has a renderer.** Repo has render_blok01 v1-v5 and prolog only. Blocks 2-21 have no render script: `rakit_babak.py` only assembles per-shot visuals that must already exist. So for blocks 2-21 the engine is the first renderer, not a refactor.
3. **Shot plan is prose, not data.** For shots outside Block 1, `spesifikasi_visual` (rambatan_wash, kamera_dari_ke, rute, pin_aktif, perisai, panel) are Indonesian sentences. Block 1 v5 `SHOTS` shows the structure the engine needs (cam lon/lat/width, pins with lon/lat/colour/side, shields, route waypoints, act/grey polities, hatch, cards, legend). 328 shots need that authored (coordinates, polities, routes). Only 19 pre-rendered region canvases exist for 347 shots; v5 builds a region wash per shot from Cliopatria instead.
4. Prolog source: repo also holds `render_prolog_v4/v5` (newer, torn_rect/Alegreya SC style). Engine was built from v3 as instructed. Confirm v3 is still the production prolog.

Proposed design once unblocked: `engine-block/block_engine.py` + `configs/blok01.json` holding v5 SHOTS/SPEC/CITIES/REL_NAMES/route/cards; shared modules with prolog engine (camera stations, slots, leader, gates); config schema `shots[]` with `level`, `cam`, `pins`, `shields`, `route`, `act`, `grey`, `hatch`, `cards`, `legend`, `still`.

## Round 4 (2026-12-16) — prolog baseline = v5, video, data review
* Prolog engine baseline switched to `render_prolog_v5` (Ridho: "pakai prolog yang terakhir"). `--legacy-compat` vs original v5: 28 sample frames, 0 px diff (needs `LEGACY_VER=v5` in qa/run_legacy.py; libraqm-less Pillow: `smcp` is a no-op because labels are upper-case).
* Production fixes added: label_fixed_gap (label no longer shifts 6 px while the pin ring pulses), v5 style (Alegreya SC labels, torn_rect year chip + still mat, 'AI generated' stamp), row_blend 0.4 smoother, panel fade 0.6 smoother, no slide.
* Video: `qa/video/prolog-final-r4.mp4` (133.6 s, 25 MB): gates G1-G5 0 failures / 4008 frames; -16.2 LUFS, TP -1.8 dBTP, LRA 4.7; camera pan 2.4 %/s, zoom 0.150 log/s, 1.35 big moves/min.
* Data review of data-shot (Muse, 0d48d2d): `qa/report/data_review.json` (0 errors, 180 warnings: 33 undefined cards, 23 hatch regions, 24 new route kinds, 64+11 act/grey without Cliopatria polygon, 13 panel=still without still file, 6 pins / 3 routes outside view). `qa/report/uncertain_shots_vo_caption.json`: 108 uncertain shots, none with exact-location wording (Skipper accepted approximate pins/routes).
* engine-block (WIP, not yet verified): `engine-block/block_engine.py` + `configs/blok01.json` (+ cinematography block) + `data-shot/blok01.json`; equivalence vs render_blok01_v5 pending (reference needs ne_10m_land.zip; SR_50M relief missing => compared without relief).

* Skipper verdict on r4 (relayed by Kowalski): only SFX and BGM lacking, raise slightly. r5 = r4 picture + remix: BGM volume 0.10 -> 0.14, 33 SFX cues from engine events (`audio.sfx.rules`: zoom-peta on camera moves, pin-konstantinopel row 1, marker-titik on labels, slap-panel on stills, rel-tick on row change). Two-pass loudnorm keeps -16.2 LUFS, TP -1.9 dBTP, LRA 4.6. New flag `--remix` (audio only, reuses prolog-silent.mp4). Video: `qa/video/prolog-final-r5.mp4` (r4 removed).

* Style rule (Ridho correction 2026-12-16): engine-block follows final v18 map style (sym16/symbols/kit modules reused; symbols in tactical+war; region = NO symbols (Ridho decided), fullscreen 6-10 s (Ridho, overrides 8-16 s of rules 3.3; quotas unchanged; fullscreen kinds: major event (quota 12) + phase break (year pause, separate count)); world = locked v4, no DEM). Terrarium z8/z9/z12. Not implemented yet. v17 `6371119` + v18-hybrid `42c79e1` pushed to claude/map-collage-events (after rebase onto 3faddd2).

## Block 1 (engine-block) status
* Legacy equivalence: 0 px vs render_blok01_v5 on 29 frames incl. camera transitions.
* Production fixes done: still panel slots (dynamic position, 560x315 -> 440x248, 5/5 still shots 0 px overlap with event boxes), legend in rail. Sheet: engine-block/qa/blok01-still-slots-sheet.jpg.
* TODO: baked region labels as slot obstacles + K19 cut-label gate, leader/label layout, stations camera + cinematography gates, v18 symbols (tactical/war), two-pass loudnorm + BGM/SFX, full render + old/new numbers.

## Next steps
1. Rebase on origin/claude/map-collage-events (fe70ea0), use real `peta/mask-prolog-20261214/` (16 masks now in repo); re-run equivalence + final render.
2. Camera redesign for prolog to meet the rate gates (pan <=10 %/s, zoom <=0.15 log/s, one big move per beat, still 1.5 s after labels) — compare old vs new on one block, rate with numbers.
3. Extend engine to blocks 1-21: per-level camera/zoom/transitions/stills/arrows/troops from shot_plan + config; legend top-right (format v6.5.json); BABAK ranges from episode-1204.yaml.
4. Episode assembler: uniform loudness (two-pass loudnorm per block, same target), block transitions; fill per-shot fields so qc.py rencana_cek passes.
5. Push only to branch engine-prolog-config (user permission); never touch claude/map-collage-events.
