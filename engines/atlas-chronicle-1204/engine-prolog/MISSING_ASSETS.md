# Assets not in the repo — fetch from the Muse VM for an exact final render
Needed (paths relative to engine root):
* `peta/mask-prolog-20261214/`: mask-venice, mask-georgia, mask-england, mask-france2, mask-flanders-1204, mask-angevin, mask-jerusalem-1204, mask-antioch-1204, mask-tripoli-1204, mask-toulouse, mask-papal, mask-aragon-1212, mask-qara-khitai-1204, mask-almohad-1212, mask-castile-1212, mask-navarre-1212 (all .png, 2560x1440 or any size, resized)
* Panel stills named in `shot_plan.json` -> `blok[0].shots[*].still.file` (rows 1,3..10)
* VO wavs named in `shot_plan.json` -> `blok[0].shots[*].vo.file` (P01..P12)
* BGM `audio/masuk/1204_bgm02_the-pyre.mp3`
Present in repo: format/v6.5.json, shot_plan.json, base map, fonts, collage.py, the *-v4 world masks.
Test substitutes used in QA (not for release): angevin -> mask-angevin-v4, france2 -> mask-kingdom-of-france-v4, others empty, grey placeholder stills, no audio.
