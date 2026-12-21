---
name: video-qa
version: 1.1.9
description: "Review AI-generated clips like a QC department: per-shot checklists, frame evidence, continuity across joins, and honest verdicts. Use when deciding whether a clip ships, gets fixed, or gets cut."
---

Version 1.1.9 (2026-12-15, perbaikan audit Duet): gate still disamakan ke keputusan terkunci Skipper — **still 560×315 posisi dinamis per shot**; still bukan 560×315 atau menutup titik kejadian = GAGAL (menggantikan gate 640×360 v1.1.8 dan 830×467 lama). Map-creator terdaftar sebagai pemilik base map/DEM/mask/styling untuk rujukan QC peta.
Version 1.1.8 [DIGANTIKAN v1.1.9 soal ukuran still] (2026-12-15, keputusan Skipper review set image): gate keras baru — relief bertingkat satu bahasa ala war (region 10–14 / taktis 14–18 / war 18–22; gaya taktis lama atau relief sama-rata tanpa tingkat = GAGAL, world dikecualikan); semua UI kertas sobek TANPA garis border (garis/outline pada still/kartu/legenda/tag = GAGAL); still [DIGANTIKAN riwayat: bukan 640×360 — kini 560×315 dinamis menyusut 440×320] atau menutup subjek keras = GAGAL; label dasar baked yang sama namanya dengan tag aktif masih tampak (label ganda) = GAGAL; bantalan tepi abu-abu (bukan kertas (238,229,208)) = GAGAL; legenda tertutup still = GAGAL.
Version 1.1.8 (2026-12-15, keputusan Skipper review set image): gate keras baru — relief bertingkat satu bahasa ala war (region 10–14 / taktis 14–18 / war 18–22; gaya taktis lama atau relief sama-rata tanpa tingkat = GAGAL, world dikecualikan); semua UI kertas sobek TANPA garis border (garis/outline pada still/kartu/legenda/tag = GAGAL); still [DIGANTIKAN riwayat: bukan 640×360 — kini 560×315 dinamis menyusut 440×320] atau menutup subjek keras = GAGAL; label dasar baked yang sama namanya dengan tag aktif masih tampak (label ganda) = GAGAL; bantalan tepi abu-abu (bukan kertas (238,229,208)) = GAGAL; legenda tertutup still = GAGAL.
Version 1.1.7 (2026-12-15, empat konflik Duet 179c496): gate §21 disalin ke daftar gate L11; pengecualian font tanggal/tirai/rel dan pop tirai/kartu judul; label AI font 22 px tinggi tampak ≥14 px; label wilayah panggang ≥13 px @720 ≠ nama region dinamis 26 px; ✕ masuk 0,35 dtk ease-out-back.
Version 1.1.6 (2026-12-15, sisa Duet 7065f6d + §21): gate keras baru — bantalan tepi parchment LOLOS / hitam GAGAL, bantalan <1.250 px GAGAL, marker panel di luar x 914–1104 atau tertutup still GAGAL, tes negatif dibalik (fitur mati wajib tertangkap), laju kamera puncak >700 px/dtk atau zoom >0,8 ln/dtk GAGAL, crossfade tak sejajar (>2 px) / label ganda GAGAL, pop counter >12 GAGAL / elemen masuk-keluar <0,25 dtk GAGAL, font di luar Alegreya SC/Sans daftar §21.5 GAGAL, border kertas bukan konstanta tunggal (2 px (92,74,52) sudut 6) GAGAL, garis titik di luar keluarga §21.4 GAGAL, bendera/simbol opacity >0,15/frame atau lompat >2 px GAGAL, **VO <6 LU di atas BGM saat VO bicara GAGAL (gate keras; 12/15 LU tetap [T] peringatan)**.
Version 1.1.5 (2026-12-15, review Duet 5905064 butir B): **ambang berlabel [T] adalah PERINGATAN, bukan gate GAGAL** — tahan taktis ≥30 dtk, ✕ ≥2 dtk, legenda 4–6 dtk, keterangan pasukan ≥4 dtk, fullscreen ≤1/blok, >60 dtk tanpa still, SFX 12 LU/15 LU/≤6 per menit: pelanggaran dicatat sebagai PERINGATAN di laporan QC sampai ambangnya lolos uji, dan hanya naik jadi gate GAGAL atas keputusan Skipper. Yang tetap gate: fullscreen di luar selingan 3–4 dtk antarblok/shot statis ≥12 dtk (+war beraksi maks 3 dtk ep2+)/tirai babak dan SFX dalam ±0,15 dtk kata pukulan.
Version 1.1.4 [DIGANTIKAN v1.1.5 sejauh ambang [T] jadi gate] (2026-12-15, review Duet e5d2897 + aturan v4 diterapkan ke badan checklist): prioritas keputusan Skipper 15 Des > matriks map-timeline L33(0) > teks lama. Panah boleh region/taktis/pertempuran (battle maks 2/pihak, memudar saat ✕), dilarang world/prolog; rel penuh selama arc; blok pasukan hanya battle, region/taktis shield dua opsi (negara di ibu kota saja/pasukan mengikuti; tokoh tanpa aksi tidak sah); arsir hanya sengketa, vasal sewarna tuan redup tanpa arsir; panel still [DIGANTIKAN riwayat: kanonik 830×467 — kini 560×315 dinamis menyusut 440×320]; label pin 14,625 px (gate hanya label pin), label AI tinggi tampak minimal 14 px; detik = kata ÷ 2,4 sebelum VO ada; trigger taktis/perang ≥2 baris berurutan; gerakan level dihitung termasuk pan. Ambang [T]: tahan taktis ≥30 dtk, ✕ ≥2 dtk, legenda 4–6 dtk, keterangan pasukan ≥4 dtk, fullscreen ≤1/blok, >60 dtk tanpa still, SFX 12 LU/15 LU/≤6 per menit.
Version 1.1.3 [DIGANTIKAN v1.1.4] (2026-12-15, gate aturan visual Duet v3 + keputusan Skipper): **KEPUTUSAN SKIPPER MENANG (2026-12-15):** atas semua saran Duet/Opus/skill lama. Panah serangan/rute jalur asli **boleh region, taktis, pertempuran; dilarang world map/prolog**. Prolog tanpa bendera/perisai/panah. Rel timeline **penuh** selama arc (tidak menyusut jadi tahun pojok). Label tempat **14,625 px @1280** di samping pin (vonis mata Skipper mengalahkan standar ponsel ±20 px). Arsir **hanya tanah sengketa** (Normandia ya, Khwarezm tidak); vasal wash warna sama tuan opacity rendah; warna label = wash wilayah (THE CATHARS kuning). Blok region/taktis wajib **region map terkunci basis-v4**, semua wilayah berwarna. **Blok pasukan hanya di battle** (3–8 blok/pihak sebanding angka bersumber, 1 blok=1 kompi); region/taktis tanpa blok peleton, gerak ditunjukkan panah + cincin/X. Satu label aktif, tetangga redup; satu perubahan yang bisa disebut namanya per shot peta.
Gate gagal render: bantalan <1.250 px, marker panel di luar x 914–1104 atau tertutup still, tes negatif tidak tertangkap, laju kamera puncak >700 px/dtk atau zoom >0,8 ln/dtk, crossfade tak sejajar (>2 px)/label ganda, pop counter >12 (kecuali cut terencana tirai babak/kartu judul), elemen masuk-keluar <0,25 dtk, font di luar Alegreya SC/Sans daftar §21.5 (kecuali tertulis: tanggal panel 13/kredit 11, tirai/kartu judul 108/38/24/20/16, rel v6.5 Special Elite 14 + Sans Medium 12), border kertas bukan konstanta tunggal (2 px (92,74,52) sudut 6), garis titik di luar keluarga §21.4, bendera/simbol/✕ opacity >0,15/frame atau lompat >2 px (✕ masuk 0,35 dtk ease-out-back), VO <6 LU di atas BGM saat VO bicara, panah di world/prolog, bendera prolog, blok pasukan region/taktis, rel menyusut, label pin ≠14,625 px atau menutup pin, label AI tinggi tampak <14 px, arsir bukan sengketa, vasal warna sendiri, label beda wash, region bukan basis-v4 terkunci, still absen pada MANUSIA pemicu, fullscreen di luar selingan 3–4 dtk antarblok/shot statis ≥12 dtk (+war beraksi maks 3 dtk ep2+)/tirai babak, legenda >3 baris atau simbol tak tergambar, keterangan pasukan tak bersumber, SFX dalam ±0,15 dtk kata pukulan, mix di luar −16±0,5 LUFS/TP>−1,0. PERINGATAN [T] (bukan GAGAL, v1.1.5): fullscreen >1/blok, SFX >6/menit, celah VO–SFX <12 LU / jendela 3 dtk VO <15 LU di atas suara lain, tahan taktis <30 dtk, ✕ <2 dtk, legenda di luar 4–6 dtk, keterangan pasukan <4 dtk, >60 dtk tanpa still. Uji keyakinan ambang: vo-manifest asli, ukur referensi YouTube, render dua varian ambang, uji ponsel label terbaca 2 dtk, ukur audio FFmpeg, retensi sesudah terbit.

# Video QA

> **SUPERSEDED 2026-12-21 (pembersihan sampah skill, vonis Skipper):**
> doktrin seleksi lama di bawah — target durasi, bobot D×I×V, kuota arc/
> persen VO kaku, benang Mongol/Konstantinopel sebagai doktrin, fullscreen
> 12 adegan besar, panel bawah-kiri, wash 0,16/0,38 — TIDAK berlaku untuk
> Atlas. Yang berlaku: audit kelengkapan arc wilayah-per-wilayah,
> signifikansi+ironi terang+hidup orang biasa, durasi mengikuti cerita,
> diagnosis bukan gerbang (story-and-shots), selingan 3–4 dtk, panel
> 560×315 dinamis, wash 0,20/0,55 hanya wilayah dibahas menyala penuh.
> Shield hanya negara di ibu kota atau pasukan beraksi perang.
> Label wilayah memakai nama zaman shot (mis. IBERIA, LANGUEDOC,
> PATRIMONY OF ST PETER, DELHI SULTANATE), bukan nama modern.

> Rumah kanonik: repo atlas-chronicle `skills/video-qa`. Keputusan & pertimbangan: `docs/KEPUTUSAN-DAN-PERTIMBANGAN.md`; serah terima: `docs/CHECKLIST-SERAH-TERIMA.md`.

Version 1.1.2 (2026-12-15, diadaptasi dari GeoStory Studio Pack v2.2, ditulis ulang; paket tanpa lisensi, tidak ada kode/teks/aset yang disalin; berlaku episode berikutnya, pilot 1204 tidak diubah): render peta di-QC dengan **contact sheet cadence tetap tiap 0,5 detik** (di samping contact sheet batas klip/beat yang sudah ada), plus cek frame pertama dan terakhir tiap shot untuk tepi kanvas yang terlihat. Tepi kanvas terlihat = FAIL.

Every AI clip gets reviewed before it ships. Not watched, but reviewed: against
its brief, frame by frame where it matters, with a written verdict. The
review is short, but it's written down, because "looked fine" is how bad
shots survive into the final cut.

## The workflow

1. **Check against the brief.** The shot-brief is the spec
   (`references/qa-checklist.md`). The clip either does its story job or it
   doesn't. Everything else is secondary. Name failures from the taxonomy
   (`references/failure-taxonomy.md`) so each defect maps to its fix. For
   map-timeline (World When), the brief is `shot_plan.json` + map-timeline
   §0/§4 (layout v6.4, peta v4). Where a shot-plan row conflicts with
   §0/§4 (e.g. "full-screen", timeline left, thumbnails), §0/§4 wins and
   the row is reported as a stale-plan defect. Do not pass a shot because
   it matches a stale row.
2. **Pull frame evidence.** Contact sheets at clip boundaries and key beats
   (`references/frame-evidence.md`, `scripts/contact_sheet.py`). For volume,
   run the embedding triage first (`references/automated-identity-qa.md`,
   `scripts/identity_score.py`). Humans review the failures plus a sample
   of passes. Eyes miss drift that stills catch.
3. **Check the joins.** Continuity across every cut
   (`references/continuity.md`): geography, light, wardrobe, screen
   direction.
4. **Write the verdict.** Ship, fix (with the one variable to change), or
   cut. No fourth option, no "maybe it'll work in the edit."

## Rules that don't bend

- **The brief is the spec.** "It's a nice clip" is not a pass. Does it do
  what the shot list row says? That's the only question.
- **Check the tails.** AI clips degrade toward their ends. The last two
  seconds get the hardest look, not the first two.
- **One variable per fix.** A failed clip goes back with exactly one slot
  changed. Two failures with two different changes teach you nothing.
- **Two strikes, then replan.** If a clip fails twice, the problem is the
  shot, not the prompt: simplify it, shorten it, switch to image-to-video,
  or cut it.
- **Map-timeline G4 = notes only.** At QC v1 (map-timeline §3.11 G4) the
  verdict "fix" or "cut" is written into the revision notes. Nothing is
  regenerated or re-rendered until Skipper reviews v1 at G5. The
  fix-and-regenerate loop above applies only to pre-assembly asset review.
- **Write it down.** Clip ID, verdict, what was wrong, what changed. This log
  becomes your project's failure-mode list. The most valuable document you
  own by the end.
- **A note is not a pass.** A defect written in the QC notes is a FAIL until
  fixed — or the user accepts it explicitly, recorded as a user decision,
  not as a QC pass (map-timeline §3.11). Never write a defect down and then
  mark the clip SHIP.

## QC map-timeline (World When)

Per-shot checklist on top of the workflow above, for map-timeline episodes
(map-timeline §3.11 G4; layout v6.4, peta v4). Each item is a FAIL, not a
note, when it misses.

- **Claim test (per shot).** One claim sentence per shot, from narration +
  shot intent (aturan uji klaim di skill ini; rumusan sama video-creator §3 di custom-skills Muse, bukan repo ini/bukan pemilik QC). Unproven claim or internally implausible
  frame = FAIL.
  Write the sentences to one file in the project (one row per shot id) so
  the other two QC layers check against the same claims.
- **Joos retention lens (optional, non-binding)**
  (`map-timeline/references/lensa-retensi-joos.md`): may be used as a
  retention-diagnosis aid in G4; it is NOT required in the G4 report,
  does NOT impose a single thread/climax (subject = chaotic condition
  in several places), and has no owner layer in this repo
  (`video-analyzer` is a custom-skills Muse skill, not this repo;
  reference teardown only if used).
- **Panel–timeline–narration sync.** Panel/card text = the fact card from the shot plan (map-timeline §4; `kutipan` mode for sourced quotes with on-screen attribution; invented quotes = FAIL); the rail's active slot and the narration show the same event at the same time.
- **Frame and rail.** Check against map-timeline L18/L33(0) + the episode's `format/v<version>.json`; numbers are not copied here. Rail on the RIGHT and **full during arcs** (v1.1.4; a year-only rail mid-arc is a FAIL) — one prominent date per frame. No future events, subtitle band burned in, active-place label follows the narration. Fullscreen is a FAIL **except** a 3–4 s interlude inside a shot at a block transition or in a static shot ≥12 s without troop/location movement, ep2+ some story-action war shots after contact ends max 3 s, and act curtains; timeline-left is a FAIL.
- **Map v4 (world canvas only).** Base map shows NO polity borders (borders only for the active
  polity + its direct neighbors); colour is **per party** (L19, no fixed colour count); M1/M2 hidden by default; sea = uncolored paper; no piano-key
  frame, no globe edge line. Regional/tactical/battle canvases follow the L33(0) matrix instead (regional: all territories washed 0.20 background / 0.55 event, only the territory under discussion lit full 0.55 until its window ends — passing mention = label+border only — party border solid, province/vassal dashed; battle ±60–100 km: NO wash, dashed borders, volume blocks, arrows allowed max 2 per side fading at ✕; world/prolog: NO arrows) — applying world-canvas border/wash/rail rules to them is a QC error.
- **Panel images.** One style only (original Delacroix + Delacroix-style
  AI); a different image per event; generated images labeled
  "AI generated" on screen at ≥14 px apparent height; no alternating original-painting styles.
- **Panel text vs footer.** Panel text must not overlap the footer/subtitle
  band. Event colors need NO legend entry (decided by Skipper 2026-12-08):
  colors clarify borders, not a country legend; each colored region must
  carry its small polity-name label directly on the map (map-timeline §4) —
  a colored region without its name label = FAIL.
- **Markers.** Event marker stays at its location after the panel fades;
  marker fill colors match the legend.
- **Sync sampling plan (mandatory).** For every event change, pull 4
  frames: (1) the moment the rail shifts; (2) panel fully open;
  (3) end of the panel shrink/fade; (4) mid-point of the narration line
  that names the event. In all four, the panel title, the rail's
  pinned-bottom event, the ticker date and the subtitle must refer to the
  same event. Record the timestamps. Allowed offset (diputuskan Opus
  2026-12-08): panel↔rel↔ticker **0 frame** (satu cue yang sama — bila
  tidak sama = GAGAL keras); awal transisi visual ↔ onset suara baris
  jangkar target **−0,20 dtk** (diterima −0,40 s.d. +0,10 s — di luar itu
  GAGAL keras); visual ↔ kata kunci event (bila `offset_s` dipakai)
  ±0,5 dtk = peringatan. Panel masuk pada `onset_s + offset_s − 0,20
  dtk`, crossfade 400 ms, ditahan menurut amandemen 7c (12 dtk bila event berikutnya ≥16 dtk; selain itu min 6 dtk). Report the measured offset
  in seconds and do not round it to a pass.
- **Map state over time (world canvas).** Active region full colour; past regions diluted
  (k = 0.45); future-event regions NOT coloured (plain land). Borders only
  for the active polity + direct neighbours, and gone once the event is
  past. Regional/tactical: every territory in frame washed + labelled (0.20 background / 0.55 event, only the territory under discussion lit full 0.55 until its window ends, passing mention = label+border only, hatching only on disputed land, vassals same lord colour lowered opacity without hatching); battle: no wash at all.
- **Rail content — rail is always full.** Rail shows 10–20 events once filled, full during arcs and curtains alike; no future events (future events hidden, decided by Opus 2026-12-08). An absent/sparse/year-only rail mid-arc is a FAIL.
- **Legend honesty.** No legend entry for a symbol that is not drawn; max 3 entries, first appearance only, inside the safe zone y 24–607 (never in the subtitle band). "Approx. border" was removed (#10).
- **Labels vs rail/safe zone.** No map label inside or touching the rail zone when the rail shows (width from the episode format), and no information element outside the L33(0) safe zone (y 24–607), especially at pull-backs.
- **Panel credit line.** Original paintings carry painter + year
  (e.g. Delacroix, 1840) in the panel credit line; generated stills carry
  "AI generated".
- **Reference warning.** `proyek-pilot/peta/tes-90-detik-v4.mp4` is NOT the
  locked map v4 / layout v6.4. Never compare against it.
- Verdict per shot: ship / fix (one variable) / cut — same as above.
- The past-marker rule (22/14/5 px, threshold 6 events, reset per chapter) was DECIDED (#3, 2026-12-09) and IS a gate. Panel position itself is a **warning**, not a gate (review Opus 02:50 §9): the gate is "active location / battle ✕ / contact terrain stays visible while the panel shows" — schedule the panel before/after contact or shift the camera. Fixed coordinates such as (979,311) or "x=16/210" (retired v6.4 CK panel) are NOT gates.

## Pilot 1204 gates (added 2026-12-14, map-timeline L28/L33 v0.3.19)

Version 1.1.1 (review Opus 02:50 §9/§16: fullscreen [DIGANTIKAN riwayat: pengecualian 12 adegan besar + 4 tirai — kini selingan 3–4 dtk antarblok/shot statis ≥12 dtk, war beraksi maks 3 dtk ep2+, + tirai babak], border/wash/rel dibatasi kanvas dunia, posisi panel = peringatan dengan gate lokasi aktif terlihat, gate (ww)–(ggg) disalin). Each item is a FAIL / render held, never a note. Inspect eye-test frames one by one, not only contact sheets; for motion check start–mid–arrival–after the colour change. Full wording lives in review_kontinuitas §"Gate pilot 1204"; this is the per-shot checklist form.

- **Colour/status gate (L28).** Every coloured territory has a gate-table row: border source + status on the frame date (direct rule / vassal / disputed-in-transition) + its visual treatment. Direct = solid party wash; vassal = same party colour at lowered opacity, NO hatching, + its own label; disputed = hatched/lowered/neutral, NEVER solid as if directly ruled; non-party = neutral/dim. Colour with no table row = FAIL. Pixel checks reported as numbers: wash outside mask∩land = 0 px, opposing-party mask overlap = 0 px, monotone across frames (next mask ⊇ previous, lost px = 0 without a sourced event), sea-route samples on land = 0. Doubtful territories are decided before render, never left solid undecided.
- **Province/vassal borders dashed (L33(8)).** Province-scale sub-polities and vassal territories = thin smooth anti-aliased DASHED line (dash 8 gap 5 @1280, ~1.3 px, Chaikin-smoothed along the polygon, land only), below the party border which stays SOLID. Solid/harsh province-vassal border, dashes crossing sea or leaving the polygon, or a dashed party border = FAIL. Regional/tactical scale only, sourced + status in the L28 table.
- **City label attached to its logo (L33(4)).** City name visually connected to its city logo/disc (label edge a few px from the ring/logo), never floating far or ambiguously pointing at a neighbouring city. Floating label = FAIL. Holy Roman Empire reads "HRE" when label space is tight, never "Empire" alone.
- **Arrowhead joined, never reversed (L33(3)).** Regional/long-distance arrow = ONE silhouette (left ribbon edge → wing → tip → wing → right ribbon edge); halo/ink/core are the same silhouette widened in steps. Separate head polygon, outline cutting/pinching the join, detached head, or head tangent off the ribbon centreline = FAIL. Head always at the DESTINATION end, arrow grows origin→destination: reversed head, pointing back at the origin, or mid-motion flip = FAIL. Battle zoom arrows allowed (max 2 per side, grow before blocks move, fade when ✕ appears; blocks also move directly, red ✕ only on contact). Arrows on world/prolog = FAIL.
- **Flat blocks, not 3D (L33(2)).** Regional/tactical: NO troop blocks; shield only in two options — state shield at its capital only, or troop shield following troops in war action; a named-figure shield without war action/troops and not representing a state = FAIL; any regional block = FAIL. Battle: small flat axis-aligned blocks, count proportional to volume scale (legend states the scale). Rotated/orthogonal blocks, multi-box grid at regional scale, gradient/shadow/bevel reading as 3D or diamond = FAIL. Leader shield option C (curved heater shield, flat 2D) on battle only following its troops; regional/tactical shields only the two options above.
- **Leader in the correct territory.** (The shield itself must first pass the two-option rule above; a figure shield without troops/war action fails before position is judged.) Block/shield + leader name stand in the correct territory and group position per fact sheet/shot plan on the frame date — not in enemy, neighbouring, or across-border territory. Regional/tactical: party name on/beside its shield plate, no pointer line; battle: name attached beside the shield near its front/contact formation. Leader in the wrong territory, name detached from block/shield, or a pointer line on a person label = FAIL.
- **Stills: only named figures hide their faces.** NAMED figures in AI stills are from behind/far/silhouette, face not visible (incl. partial profile/three-quarter) — visible = FAIL (exception: original paintings, e.g. Delacroix, with painter+year credit). Anonymous extras MAY face the camera; a dominant anonymous group with backs to camera and no narrative reason (facing subject/altar/throne/prisoners, walking away) = FAIL (K1-B). Never invert the two rules.
- **Facing/movement direction.** Subjects move the way they face: nose/front line leads, tail-first = FAIL, judged across frames for the whole clip, not one frame. Troop-block front faces the opponent/target city; arrows/tokens/ships move toward the narrated destination, never away or reversing without an event. Listener/crowd groups face the subject they attend to.
- **Mail, not plate armour.** Pilot-period (1198–1215) still armour = chainmail (ring hauberk, mail coif, surcoat over it where the territory's facts support it). Full plate (cuirass/plate harness of the 14th–15th century onward), later closed plate helmets, or shiny modern plate = anachronism = FAIL, even if the Delacroix style passes.
- **Cek masa / anti-anakronisme still (aturan Skipper 2026-12-08).** Gate
  umum di balik contoh mail-vs-plate di atas, untuk semua still (panel,
  selingan fullscreen, peta perang; generate maupun pakai ulang): tiap
  kategori profil zaman episode (pakaian, zirah/senjata, kapal, arsitektur,
  heraldik, benda sehari-hari, material/teknologi, teks tercetak) cocok
  dengan tahun + wilayah event; gaya anchor (Delacroix) tidak membenarkan isi
  anakronistik, termasuk busana Orientalis abad ke-19. Still generate
  anakronistik = FAIL, dibuat ulang, bukan catatan dan tidak diselamatkan
  label (label tanggal hanya untuk lukisan/potret asli). Batch dicek
  semuanya, bukan sampel — contact sheet berlabel kode shot plus cek ukuran
  penuh per still, putusan tercatat per still. Rincian: `story-and-shots`
  "Cek masa / anti-anakronisme still", `review_kontinuitas` gerbang yang
  sama, `nano-banana-artwork` profil zaman.
- **No invented signatures.** Any glyph in an AI still (letters, numerals, signature, writing in a book/scroll) = FAIL. AI must not fabricate replicas of signatures, coins, or manuscripts; such artefacts appear only as a sourced original artefact panel, only when narration cites the object as evidence, with mandatory credit. A generator-invented signature — legible or not — = FAIL, not decoration.
- **Gate fakta + bingkai (ww)–(ggg), salinan map-timeline L33 v0.3.22 — GAGAL bila:** (ww) sungai tidak mengikuti lembah: garis wajib dari vektor bersumber (NE/HydroRIVERS) atau ditelusur dari DEM, dan di frame ber-DEM ≥95% panjangnya ≤15 m di atas dasar lembah terdekat (±3 km) [T]; titik manual ditolak; (xx) posisi pasukan/leader tanpa sumber: tiap blok dan perisai punya catatan sumber + status (pasti/perkiraan/skematis); pihak yang terkepung digambar DI DALAM bentengnya, bukan berbaris dari luar; jumlah blok yang tak bersumber tidak boleh menyiratkan rasio kekuatan; (yy) batas wilayah dibuat dari ambang koordinat/piksel (`y > 565`) atau digeser supaya terbaca; (zz) keadaan peta mendahului atau tertinggal dari tanggal baris VO (polity, warna, panah, tanggal kartus); satu frame hanya satu tanggal, frame bukti tidak ditempeli tahun baru di atas tanggal lama; (aaa) formasi pertempuran disalin dari templat: letak, arah hadap, dan titik ✕ dua pertempuran berbeda identik tanpa dasar sumber, atau blok berada di laut padahal pasukan darat; (bbb) koordinat lokasi belum dicek silang ≥2 sumber; (ccc) frame pertempuran memakai relief dunia SR_50M, bukan DEM lokasi; (ddd) elemen informasi di luar zona aman L33(0) (y 24–607; y 623–720 milik subtitle), atau panel menutupi lokasi aktif/✕/medan kontak; (eee) simbol tanpa peristiwa (mis. kapal di selat tanpa armada yang dinarasikan); (fff) label wilayah masih nama mentah dataset, polity yang sudah tidak ada pada tahun frame, atau kota yang belum berdiri; (ggg) kanvas uji/keluarga gaya lama masuk ke rakitan, atau `mt.frame_km` berbeda dari `mt.peta_baru.kanvas.frame_km`.
- **4 publish blockers.** S4–S10 standard: the episode does NOT publish with any one of (1) a wrong fact or VO contradicting the visual/text; (2) visible/audible damage (broken frames, defective audio, broken motion); (3) an important name spoken in narration not shown on screen; (4) a copyright breach or missing AI label (generated still without "AI generated", original painting without credit). Anything else is a recorded warning — not a blocker, and not a silent pass either.
