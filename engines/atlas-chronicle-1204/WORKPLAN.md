# WORKPLAN 1204 (approved by Ridho 2026-12-17)

Branches: separate branches only, fetch + rebase before push, never main or claude/map-collage-events.
Tick an item when done, in the same commit as the work.

## Code (in order)
- [ ] C1 Gates: Blok 1 PASS, Blok 8 PASS (B8-13 camera moved south, was 57.6 px from the still), Blok 20 PASS; Blok 10, 11, 19 running
- [x] C2 Muse still audit applied (B8-06 dropped, B20-07 dropped, B8-13/B11-02/B11-03/B11-19/B19-06 fixed) - 66f4e33
- [ ] C3 Render prolog + Blok 1 as CANDIDATE final (credits gate = warnings only; final label waits for Ridho's licence decision on still-ai, vo-helio, sfx, tirai-babak), push
- [x] C4 engine-war-handoff pushed for Muse to base on
- [x] C5 siege_at on 19 shots (blocks 7/13/16/17/18/21) + gate against the Zara default - a9dfc53
- [x] C6 Audio BGM+SFX blocks 2-21 (DRAFT, needs G-HUMAN listen): configs/episode_audio_1204_full.json, tools/audio_timeline.py - 4d20550
- [x] C7 Coast/strait audit blocks 2-21: Block 6 needs carve_straits ["bosphorus","golden_horn"]; presets in mapstyle/straits.json
- [ ] C8 Review muse-config-blok, muse-still-hilang, build_asset_tree.py change; gate configs blocks 2-21 per block. Split to avoid double work: Code = EVEN blocks, Muse (Linux) = ODD blocks. Sub-agents allowed if RAM stays safe (one engine run ~1.3 GB)
- [ ] C9 Full-episode render 1-21 when all blocks pass; CANDIDATE mode until licence decision
- [x] C10 Credit scene: engine-block/tools/credits.py (card -> credits-NN.png / credits-silent.mp4, gate) + assemble_episode --credits-manifest. Also `credits.py description --out description_credits.txt` (YouTube description block; --final gate requires the file with every attribution + synthetic-content disclosure; assemble_episode --credits-description). Preview = warnings; --final fails on missing/belum-jelas/no attribution. FINAL HELD on 4 belum-jelas entries (still-ai, vo-helio, sfx, tirai-babak): Ridho decides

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
