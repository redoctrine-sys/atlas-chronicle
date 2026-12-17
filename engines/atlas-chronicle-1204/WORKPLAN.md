# WORKPLAN 1204 (approved by Ridho 2026-12-17)

Branches: separate branches only, fetch + rebase before push, never main or claude/map-collage-events.
Tick an item when done, in the same commit as the work.

## Code (in order)
- [ ] C1 Gates: Blok 1 PASS, Blok 8 PASS (B8-13 camera moved south, was 57.6 px from the still), Blok 20 PASS; Blok 10, 11, 19 running
- [x] C2 Muse still audit applied (B8-06 dropped, B20-07 dropped, B8-13/B11-02/B11-03/B11-19/B19-06 fixed) - 66f4e33
- [ ] C3 Render prolog + Blok 1 as FINAL (credits gate --final PASS since licence decision 2026-12-17), push
- [x] C4 engine-war-handoff pushed for Muse to base on
- [x] C5 siege_at on 19 shots (blocks 7/13/16/17/18/21) + gate against the Zara default - a9dfc53
- [x] C6 Audio BGM+SFX blocks 2-21 (DRAFT, needs G-HUMAN listen): configs/episode_audio_1204_full.json, tools/audio_timeline.py - 4d20550
- [x] C7 Coast/strait audit blocks 2-21: Block 6 needs carve_straits ["bosphorus","golden_horn"]; presets in mapstyle/straits.json
- [ ] C8 Review muse-config-blok, muse-still-hilang, build_asset_tree.py change; gate configs blocks 2-21 per block. Split to avoid double work: Code = EVEN blocks, Muse (Linux) = ODD blocks. Sub-agents allowed if RAM stays safe (one engine run ~1.3 GB)
- [ ] C9 Full-episode render 1-21 when all blocks pass; final label allowed (credits gate PASS)
- [x] C10 Credit scene: engine-block/tools/credits.py (card -> credits-NN.png / credits-silent.mp4, gate) + assemble_episode --credits-manifest. Also `credits.py description --out description_credits.txt` (YouTube description block; --final gate requires the file with every attribution + synthetic-content disclosure; assemble_episode --credits-description). Preview = warnings; --final fails on missing/belum-jelas/no attribution. 4 entries (still-ai, vo-helio, sfx, tirai-babak) cleared by Ridho 2026-12-17; `credits.py gate --final` PASS

## Muse
- [ ] M1 Re-gate Blok 8 and 19 (Linux)
- [x] M2 Configs for the 14 missing blocks (2-7, 9, 12-18, 21); Block 6 uses carve_straits
- [x] M3 Missing stills: B3-03, B4-02, B4-12, B5-04, B5-12, B14-09, B17-20, B18-01/06/09/13/14, plus new B20-07
- [x] M4 Gate Blok 11 PASS (Linux, 1265s, 20 frame, 0 cache hit)
- [ ] M5 Terrain data, then terrain layer
- [x] M6 Credits manifest: asset -> source -> license -> attribution text

## Rules
- Credit scene: every asset (map data e.g. Cliopatria, Terrarium DEM, music, fonts, stills) needs a source + license entry; credits shown at the end of the video; the rule goes into the skill so later episodes follow it.
- Sub-agents allowed for parallel work (gate per block, audio per block, coast audit per block). No two agents write the same file.
- Decide technical problems yourself first (data, layout, bugs, tools): pick the option that best follows the skill and episode-1204.yaml, write decision + reason in the report, continue. Equal options: take the simpler.
- Stop and ask only for: deleting files or branches, pushing to main, changing a rule Ridho set (still rule, v17/v18 style, names+flags not portraits, BABAK mapping), spending money, unresolvable conflict on Muse's files.

C10b (YouTube description credits + final-gate check) done: see C10 line.

## OVERNIGHT LIST (owner asleep, ~10 h, until ~08.00 WIB 2026-12-18). Work in order; no waiting for answers.
Code:
- [ ] N1 (C1) Gates Blok 10, 11, 6, 2, 4, 12, 14, 16, 18: fix failures, re-gate. (Muse: odd blocks)
- [ ] N2 (C3) Prolog + Blok 1 FINAL with credits card + description text; self-check frames + audio (loudness, ducking, clipping); fix; push to a separate branch
- [x] N3 (C8) Credits manifest merged: Muse c84a4af as base (Delacroix source WGA6202), SFX entry kept from the production records (Mixkit, no commercial-use claim beyond the record)
- [ ] N3b (C8) Review + merge Muse fixes for odd blocks
- [ ] N4 (C11) Remaining still audit: B8-06 drop (done), B8-13 / B11-02 / B11-03 / B11-19 / B19-06 readable action (done, verify in final gates), B1-01 leader lines Cairo/Damascus (Block 1 gate PASS)
- [ ] N5 (C9) Full episode 1-21 FINAL: MOVED TO MUSE (Linux) once all blocks pass, credits card + description. Ridho approved the split 2026-12-17 (Code renders prolog + Blok 1)
- [ ] N5a (C9a) Same asset set for Muse: `ep_assets_manifest.sha256` (sha256sum format: pack still/vo/bgm-sfx, new stills, Cliopatria). 533 files hashed (2026-12-17). Note: pack/still/B20-07.* is the OLD duplicate of B10-15; the repo/engine-block/still-blok20/B20-07.png is the one to render (build_asset_tree copies the repo stills over the pack stills). Muse compares before rendering: `sha256sum -c` after mapping pack/ and clio/ paths
- [ ] N5b (C9b) Review Muse's full-episode render (frames, audio, credits card, description), decide fixes, write them in the report/WORKPLAN for Muse
- [ ] N6 (C12) LAPORAN-PAGI.md: done / failed / waiting on Ridho / where the video files are; push
Muse feedback: Code cannot message Muse directly; requests for Muse's review go into LAPORAN-PAGI.md and the WORKPLAN, and Muse reads them from the branch.
Overnight rules: anything needing Ridho goes under "MENUNGGU RIDHO" in the report, then move on. Decision rule stays. Never main. No repo/history cleanup. No branch deletion. Sub-agents ok if no two write the same file.

## MESSAGE FOR MUSE / KOWALSKI (Code could not post it: Chrome has only an empty tab, the Muse chat URL is not recorded anywhere Code can read; Code does not guess URLs or sign in)
1. Hash list for the full-episode render: engines/atlas-chronicle-1204/ep_assets_manifest.sha256 (commit 2e831f1 on engine-war-handoff, 533 files). Compare before rendering.
2. WARNING: pack/still/B20-07.* is the OLD duplicate of B10-15. Use repo/engine-block/still-blok20/B20-07.png (build_asset_tree copies the repo stills over the pack stills).
3. Credits: manifest = Muse c84a4af as base + Code's SFX entry (04ff784+). Run `tools/credits.py gate --final --description <file>` and `credits.py card --video` / `description` with configs/episode_audio_1204_full.json; assemble_episode.py takes --credits-video, --credits-manifest, --credits-description.
4. Audio plan for blocks 2-21: configs/episode_audio_1204_full.json (draft; tools/audio_timeline.py validates).
5. Please give feedback on the prolog + Block 1 final render when Code pushes it (location in LAPORAN-PAGI.md).
