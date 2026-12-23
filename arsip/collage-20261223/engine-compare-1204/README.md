# Engine vs locked mockup, region (Block 1, B1-03)
1. `1_region_accept_mockup_view.jpg`: `render_region` (the v17 mockup script wrapped as a function, `engine-block/mapstyle/region_v17.py`) at the mockup's own view with the mockup inputs. Same view as `map-regen-1204-v17/region_1204.jpg`; map mean abs diff 0.39/255 (commit 9fd5a36, branch engine-prolog-config).
2. `2_B1-03_engine_old_drawer_db91715.jpg`: B1-03 frame from the earlier engine drawer (old region renderer + patches), commit db91715. Shows what drifted from the mockup.
3. `3_B1-03_engine_v17_drawer_4f80806.jpg`: B1-03 frame from the engine using the v17 drawer, commit 4f80806. Curved labels, v18 shields, coast ripples and dashed borders now come from the mockup script. Open points: label overlaps (VERMANDOIS under the Champagne tag, one label-pair overlap); border/polity colouring data is not final (Ridho 16 Des: Cliopatria base + duchy-level corrections from Shepherd 1911 / Droysen 1886).

4. `4_B1-03_engine_tactical_style.png` - B1-03 with the tactical drawer (build_tactical16 as function), engine commit see below. Level rule: width >=1500 km region, 150-1499 km tactical, <150 km war (docs 25.12). Open: FRANCE label dropped by pin-zone avoid, LOIS fragment under still, river density to tune, border/fill still Cliopatria.

5. `5_B1-03_tactical_tidy_labels.png` - same shot after Ridho notes: polities partitioned (no double colour), each border once, shield captions without torn plate, labels avoid tag/shield zones (FRANCE back). Rules: docs 25.13 labeling, 25.14 torn edge, 25.15 border/colour.

6. `6_B1-03_shields_on_pins_background_realms.png` - shields on their pins (no caption), other realms coloured pale in non-event hues (HRE ochre), legend rows visible (shot seconds 1.0-6.4). Rules 25.16/25.17. Open: square polygon edge near Blois (needs polity_override), Angevin label dropped, no duchy trace yet.

7. `7_B1-03_leader_vassals.png` - leader lines continuous from ring centre to tag (docs 25.18); France vassals in the same blue family at lower opacity, other realms in other hues (25.19); legend 3 rows.

8. `8_B1-03_labels_legend_rivers.png` - ANGEVIN and HRE labels placed in the free part of their polygon, legend 4 rows incl. shield, fewer rivers, rounded polygon corners (cosmetic). Docs 25.20.

9. `9_B1-01_region_all_rules.png` (t=3.5 s of shot, still fading in) and 10. `10_B1-05_region_all_rules.png` (t=3.5 s) - region level with docs 25.13-25.20 (engine commit 69c6fcc). Known problems: crowded city labels/shields (ROUEN/REIMS/PARIS), HUNGARY arc label under route arrow and BUDAPEST, ANTIOCH vs ALEPPO city labels overlap and AYYUBID arc label crossed by city names (B1-05), legend shows the shot-data text (data-shot legend overrides the new wash legend), region-level label/city collision handling not yet like tactical.

11. `11_B1-01_region_no_arrow.png`: B1-01 after arrow rule (25.23): call arrow removed, HUNGARY label no longer covered; duchy proxy + city/label conflict rule active. Open: Rome tag touches the still plate; cities dropped by conflict rule (Paris, Reims, Cairo, Damascus, Antioch); wash coverage 65
11. `11_B1-01_region_no_arrow.png`: B1-01 after arrow rule (25.23): call arrow removed, HUNGARY label no longer covered; duchy proxy and city/label conflict rule active. Open: Rome tag touches the still plate; cities dropped by the conflict rule (Paris, Reims, Cairo, Damascus, Antioch); wash coverage 65 pct.
12. `12_B1-05_region_rerun.png`: B1-05 rerun, same engine. Wash coverage 57 pct; data-shot legend still shows only the hatching row.
13. `13_B1-01_region_nowash_shields.png`: region without background wash (borders dashed, labels stay), all city shields filled (bars/cross emblems from the v18 kit).
14. `14_B1-05_region_nowash_shields.png`: same for B1-05.
15. `15_B1-01_region_map_up.png`: B1-01 camera moved up 3.5 deg: Rome tag now clear of the still plate, AYYUBID and HUNGARY labels whole. Open: compass covers the KIPCHAK STEPPE arc label; cities Paris/Reims/Cairo/Damascus/Antioch dropped by the conflict rule.
16-18. Legend with symbols: B1-01 and B1-05 (region), B1-03 (tactical). Colour swatches at real opacity, hatch box, shield, ring dot; labels shortened for the rail.
19. `19_block1_golden_contact_sheet.jpg`: Block 1 key frames (one or two per shot, t about 3 s and 6.4 s of the shots), render after city priority, compass zone, no-wash region, symbol legend. Full `--gate` on all shots: PASS.
