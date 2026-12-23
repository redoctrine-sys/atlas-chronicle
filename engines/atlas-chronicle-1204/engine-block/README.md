# engine-block — config-driven block renderer (Atlas Chronicle 1204)

Renderer blok config-driven episode 1204 (riwayat refactor di `arsip/docs/`). Logic in `block_engine.py`; everything episode/block-specific is data:
* `configs/blokNN.json` — block number, snapshot year, style (polity colours, short names, vasals, cities, hash palette), rail texts, cinematography limits, fixes.
* `../data-shot/blokNN.json` — per-shot data (cam, act/grey polities, pins, shields, routes, hatch, card, legend, still caption). Blocks 2-21 + prolog written by Muse; `blok01.json` exported from the v5 `SHOTS`.

    python block_engine.py configs/blok01.json --assets <asset_root> --out <dir> [--frames ..] [--times ..] [--stride N] [--sheet-frames] [--cache <dir>] [--legacy-compat]

`--legacy-compat` = fixes off. Status: frames equal to the original v5 render (0 px, 19 sample frames). Needs `peta/cliopatria.geojson` (unzip `peta/cliopatria.geojson.zip`),
`peta/ne_110m_land.geojson`, `peta/regional/ne_10m_land.zip` (Natural Earth, public domain) and optionally `peta/SR_50M/SR_50M.tif` (relief; without it hills are flat).
Pillow without libraqm: `smcp` is skipped (labels are upper-case, so no visible change).

## Official still layout (2026-12-17, muse-fix-kecil)
One layout, no symlinks: config `still_dir="still-blokNN"` is relative to the **assets root**
(`block_engine.py`: `BASE=args.assets`, stills globbed as `{BASE}/{still_dir}/{kode}.*`, incl.
`still_from` crops such as B20-20 from B20-19). The tracked source folders stay in
`engine-block/still-blokNN/` (war blocks 8/10/11/19/20); `tools/build_asset_tree.py --block NN`
copies that folder to `<assets>/still-blokNN/` when assembling the asset tree. Pack stills still
land in `<assets>/still/`. Before this, a fresh asset tree had no `still-blok20/` and Blok 20
stopped at once: `B20-20: still_from B20-19 but no still file in still-blok20`.
Note: skill pengikatnya `atlas-chronicle-engine` di `skills/` branch `main`
(skill duplikat `atlas-chronicle-engine-muse` sudah dihapus 2026-12-21).

## Map style (correction, Ridho 2026-12-16): follow the final v18 map style, not the old Block 1 style
Reference: `review-image/map-regen-1204-v18-hybrid/` (+ `map-regen-1204-v17/`; `arsip/review-image-v16/` for method/attribution only), on the active branch since 2026-12-21 (copied from `claude/map-collage-events`; commits v17 `6371119`, v18-hybrid `42c79e1`).
* **tactical + war**: terrain symbols (trees, hills, mountains, ...) drawn by reusing the SAME symbol modules as v18 (`scripts/sym16.py`, `symbols.py`, `kit.py`, placement from DEM elevation/slope; v18-hybrid = raster base + SVG vector layer for war). No separate/new placement code in the engine.
* **region**: follow v18 as-is (v17 removed all terrain symbols in region; softer border, wash 0.20/0.55). Decided (Ridho 2026-12-16): region has NO terrain symbols (as v17/v18).
* **world**: locked v4 asset, no DEM, no symbols.
* DEM = Terrarium; min tile zoom region z8, tactical z9, war z12 (visual rules 24.10). `SR_50M` only for the legacy `--legacy-compat` equivalence path (old v5 Block 1 renderer).
* Attribution: Terrarium (Mapzen / AWS Terrain Tiles), Cliopatria, Natural Earth (public domain).
Status: implemented — landscape sketch layer (`landscape.py`, `landscape_sketch.py`) is locked and installed; tree rule per Skipper 2026-12-19: tactical mountains only (no trees), war trees + mountains, region mountains only. `--legacy-compat` keeps the old v5 path for equivalence checks.

## Still panel slots (fix `panel_slots`; Ridho 2026-12-16: position may be dynamic, size 560x315, deterministic from config)
* Default 560x315 (config `panel.w/h`), min 440x248 (`min_w`), shrink step `step_w` 40 px (16:9).
* Slot order from `panel.slots`: left-bottom -> right-bottom -> left-top -> right-top. At each size the first slot whose box (still + mat 10 px + `slot_margin_px` 24) touches no event box wins; else shrink and retry; if nothing fits at min size the least-overlap slot is used and `overlap_px` > 0 is reported (QA gate).
* Event boxes = pin ring + label, shield + name, route polyline (sampled), gather dots, siege arc, forbid sign, route label; for the settled camera and the camera when the still appears. One slot per shot, no moving while a still shows. The old map-shift trick (marker to 979,311) is off.
* Subtitle band, rail and year chip are outside the map area / `top_y` 58, so never covered. Result per shot in `engine_report.json` -> `panel_slots`.
* Legend (`fixes.legend_in_rail`): drawn in the right rail below the timeline entries (history cut to `legend.rail_history_max` 6 while a legend shows), above the active slot; never over a still.
* Known gap: baked place/polity names of the region map (from the regional renderer) are not in the event boxes, so a still can cover or cut one (e.g. GENOA/ARLES in B1-03/B1-09 sample). Fix planned: export label boxes from the regional renderer and add them as obstacles.

## Decisions yang masih berlaku (penunjuk aturan hidup)

Aturan fullscreen/selingan, pohon/landscape, wash, level, kompas, dan
rail/legenda satu rumah di skill `story-and-shots` (§pohon produksi +
§aturan still episode 2+), `map-timeline` §0/§4, dan
`docs/KEPUTUSAN-DAN-PERTIMBANGAN.md` — README ini tidak menyalinnya.
Ringkas keadaan kini: selingan fullscreen 3–4 dtk (antarblok + shot
statis ≥12 dtk; ep1 total 37, ep2+ war beraksi maks 3 dtk sesudah
kontak), babak tanpa kartu/tulisan babak di layar (judul babak hanya
di header rail), region gunung saja / tactical gunung saja / war
pohon+gunung, wash region 0.20 latar / 0.55 aktif, legenda di rail
kanan di bawah timeline. Blok keputusan 2026-12-16 lama sudah dihapus dari README ini
2026-12-21 — jangan dipakai.

## War data sheet (Kowalski 5ed521d, skills/map-timeline 23) - engine review 2026-12-16
Adopted: war level only, <=1 per battle, 2 states (A pre-contact, gone at contact X; B post-contact only if the script names casualties/result), numbers only from script (`-` otherwise, `sumber_baris` required), fixed box x24-464 y72-~332, min 4 s, config `data_sheet`; the box is an obstacle for still slots.
Deviations/open (reported to Ridho): (1) examples 01/03 show a still before contact - contradicts Ridho's war rule (no still from first stage to contact); engine: still only after contact. (2) examples draw the legend strip at the top of the map, decision is rail (right, under timeline list). (3) no compass in examples; compass vs war date card top-right: open. (4) when both sides' strength is `-`, state A carries only names - suggest hiding the Strength row (or skipping the sheet) instead of showing two dashes. (5) entering on the first number/commander word needs word timestamps (`kata_ts`); block VO has none yet.

## War army animation (Pillow, no Node/resvg)
`mapstyle/war_anim.py` draws moving platoons per frame on top of the baked war map (Windows/Linux pixel parity: Pillow only).
Optional data in `shot.war.blocks[]`: `path` ([[lon,lat],...] start -> final block position), `breaks` (scatters after contact), `arrow` (war arrow grows along the path, max 2 per side); `war.contact` = X position.
Beats after 1.0 s: arrow 0-1, approach 1-3, X 3.0-3.4, arrow fade 3.4-3.9, break 3.8-5.4, hold. No `path` = static baked block, no arrow (docs 3.4). Sample: `qa/war-anim-B10-03-sample.png` (test overlay data, not official).

## Still panel vs war shots (Ridho/Muse 2026-12-17)
The still box (paper mat + caption) is on screen from t=0, the picture fades in at `still_in`. In a war shot with a still the slot is chosen so the box never covers:
the animated platoons (whole path + final position, correct rotation), the baked platoon blocks (`war.blocks` without `path`), war arrows, the contact X; plus everything non-war shots already avoid (pins, shields, routes, compass, data sheet).
* Troops use their own safety margin `panel.war_margin_px` (12); a war shot may shrink the still down to `panel.war_min_w` (320, 16:9) before giving up; the pan that moves names away is allowed only if troops stay clear for every map shift 0..dx.
* No clear slot at all: `war_delay` - the whole panel (box included) enters only after the contact X is complete (animation T0 + 3.4 s = 4.4 s into the shot). Last resort.
* Gate (`gates_qa` / `--gate`): every war shot with a still must have 0 px overlap between the box (while on screen) and troops / arrows / contact X; otherwise `FAIL <shot>: still covers troops/contact by N px`. Value in `engine_report.json` -> `gates.per_shot.<shot>.still_war_overlap_px`. Stills are never moved through data (the picture belongs to its shot); long captions shrink to fit a small box.

## Label rule step 2 - leader line for covered story cities (region maps)
`style.label_visibility_rule` (`enabled`, `order` contains `leader_line_to_free_spot`, `story_labels`): a story city whose name falls under an event tag is not dropped; its dot stays, the name is placed on the nearest free spot (44-150 px, 16 directions, clear of tags, cities, region labels, frame) with one straight leader line dot -> label (`mapstyle/region_v17.py` `LEADER_CITIES`). Block 1 gate is `fail` (B1-01 Cairo/Damascus).
