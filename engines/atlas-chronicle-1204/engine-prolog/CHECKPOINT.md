# CHECKPOINT — engine-prolog (config-driven engine)

## Round 1 (prolog) — status
Done: config-driven prolog engine; legacy-compat equals original v3 (0 px on 146 sample frames, real stills/VO, 440x248 panel);
fixes a/b + leader line (label colour, 1.6 px config `leader.width_px`, continuous, only for moved/detached labels);
panel 560x315 left-bottom as config `panel` (+ cover crop, panel-aware camera anchor, panel as label obstacle);
label appears only after the camera settles (`label_after_camera_still`); gate `qa/check_prolog.py` G1-G5 = 0 failures on 146 frames (original v3: 178);
camera metrics + limits from Muse/Kowalski advice in config `cinematography` (written to engine_report.json `camera`).
Camera gates currently FAIL for the prolog (baseline, by design of v3): max pan ~84 %/s (limit 10), zoom ~1.7 log/s (limit 0.15), big moves ~4.9/min (limit 1.5).

## Next steps
1. Rebase on origin/claude/map-collage-events (fe70ea0), use real `peta/mask-prolog-20261214/` (16 masks now in repo); re-run equivalence + final render.
2. Camera redesign for prolog to meet the rate gates (pan <=10 %/s, zoom <=0.15 log/s, one big move per beat, still 1.5 s after labels) — compare old vs new on one block, rate with numbers.
3. Extend engine to blocks 1-21: per-level camera/zoom/transitions/stills/arrows/troops from shot_plan + config; legend top-right (format v6.5.json); BABAK ranges from episode-1204.yaml.
4. Episode assembler: uniform loudness (two-pass loudnorm per block, same target), block transitions; fill per-shot fields so qc.py rencana_cek passes.
5. Push only to branch engine-prolog-config (user permission); never touch claude/map-collage-events.
