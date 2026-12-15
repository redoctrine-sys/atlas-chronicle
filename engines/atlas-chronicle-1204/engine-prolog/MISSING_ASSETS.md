# Assets and what is still missing
Real assets come from `paket-produksi-1204/paket-1204.part01-18.rar` (commit 380ed20, branch claude/map-collage-events). Extract OUTSIDE the repo; never commit the result.
The pack provides: panel stills (`still/P02..P11`), VO (`vo/P01..P12.wav`), BGM/SFX (`bgm-sfx/`), shot_plan, v6.5.json, fonts, 27 *-v4 masks, base maps.

Asset root layout expected by the config: `format/v6.5.json`, `shot_plan.json`, `peta/` (borderless base map `peta-dunia-1204-plain-v4-borderless.png`, `fonts/`,
`mask-*-v4.png`, `mask-prolog-20261214/`), `still/`, `vo/`, `bgm-sfx/`, `segmen-01/final-v36/builder-beku/collage.py`.
The pack ships `peta-dunia-1204-plain-v4.png` but the engine uses the borderless base map from the repo `peta/`.

## STILL MISSING (not in the pack): `peta/mask-prolog-20261214/`
mask-venice, mask-georgia, mask-england, mask-france2, mask-flanders-1204, mask-angevin, mask-jerusalem-1204, mask-antioch-1204, mask-tripoli-1204,
mask-toulouse, mask-papal, mask-aragon-1212, mask-qara-khitai-1204, mask-almohad-1212, mask-castile-1212, mask-navarre-1212.

Test substitutes (QA only, NOT for release): angevin -> mask-angevin-v4, france2 -> mask-kingdom-of-france-v4; the other 14 are EMPTY masks.
So the test renders have no wash for Venice, Georgia, England, Flanders, Jerusalem, Antioch, Tripoli, Toulouse, Papal, Aragon, Qara Khitai, Almohad, Castile, Navarre.
A final render needs these 16 masks; defect (d) (England pin vs England wash) can only be verified with `mask-england.png`.
