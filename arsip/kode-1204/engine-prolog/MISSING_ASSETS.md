# Assets
Real assets: paket produksi 1204 rar 18 bagian (dicabut dari repo 2026-12-21; ada di backup atlas-chronicles-backup dan riwayat git commit 380ed20; extract OUTSIDE the repo, never commit the result) plus the 16 prolog masks now in
the repo at `peta/mask-prolog-20261214/` (commit fe70ea0). Nothing required for the prolog is missing any more.

Pack provides: panel stills (`still/P02..P11`), VO (`vo/P01..P12.wav`), BGM/SFX (`bgm-sfx/`), shot_plan, v6.5.json, fonts, 27 *-v4 masks, base maps.
Asset root layout expected by the config: `format/v6.5.json`, `shot_plan.json`, `peta/` (borderless base map `peta-dunia-1204-plain-v4-borderless.png`, `fonts/`,
`mask-*-v4.png`, `mask-prolog-20261214/`), `still/`, `vo/`, `bgm-sfx/`, `segmen-01/final-v36/builder-beku/collage.py`.
`qa/make_test_assets.py <engine_root> <dest> <pack_dir>` builds that tree.

Open point: the England wash uses `mask-angevin.png` (Angevin domain incl. western France); the former duplicate `mask-england.png` was removed 2026-12-23 as an identical file. An England-only mask is still recommended
so the England wash does not colour western France.
