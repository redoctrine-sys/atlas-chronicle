---
name: video-qa
version: 1.1.9
description: "Review AI-generated clips like a QC department: per-shot checklists, frame evidence, continuity across joins, and honest verdicts. Use when deciding whether a clip ships, gets fixed, or gets cut."
---

# Video QA

> Rumah kanonik: repo atlas-chronicle `skills/video-qa`. Keputusan & pertimbangan: `docs/KEPUTUSAN-DAN-PERTIMBANGAN.md`; serah terima: `docs/CHECKLIST-SERAH-TERIMA.md`. Riwayat versi: `references/riwayat.md` (arsip, bukan aturan).



## Boundary with review_kontinuitas — pointer

One check, one owner. The full boundary table and handoff rule live
in one home: `review_kontinuitas` §"Batas dengan video-qa"
(sharpened 2026-12-21, Skipper verdict) — review_kontinuitas owns
pre-final-render continuity; this skill owns the rendered/assembled
final file. Not restated here; read it there before judging.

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
   §0/§4 (layout v6.5, peta v4). Where a shot-plan row conflicts with
   §0/§4 (e.g. "full-screen", timeline left, thumbnails), §0/§4 wins and
   the row is reported as a stale-plan defect. Do not pass a shot because
   it matches a stale row.
2. **Pull frame evidence.** Contact sheets at clip boundaries and key beats
   (`references/frame-evidence.md`, `scripts/contact_sheet.py`). For volume,
   identity-embedding triage is archived generic material
   (`references/arsip/automated-identity-qa.md`, not used for Atlas —
   named figures are behind/far/silhouette). Humans review the failures plus a sample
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

Gate gagal render: bantalan <1.250 px, marker panel di luar x 914–1104 atau tertutup still, tes negatif tidak tertangkap, laju kamera puncak >700 px/dtk atau zoom >0,8 ln/dtk, crossfade tak sejajar (>2 px)/label ganda, pop counter >12 (kecuali cut terencana kartu judul), elemen masuk-keluar <0,25 dtk, font di luar Alegreya SC/Sans daftar §21.5 (kecuali tertulis: tanggal panel 13/kredit 11, kartu judul 108/38/24/20/16, rel v6.5 Special Elite 14 + Sans Medium 12), border kertas bukan konstanta tunggal (2 px (92,74,52) sudut 6), garis titik di luar keluarga §21.4, bendera/simbol/✕ opacity >0,15/frame atau lompat >2 px (✕ masuk 0,35 dtk ease-out-back), VO <6 LU di atas BGM saat VO bicara, panah di world/prolog, bendera prolog, blok pasukan region/taktis, rel menyusut, label pin ≠14,625 px atau menutup pin, label AI tinggi tampak <14 px, arsir bukan sengketa, vasal warna sendiri, label beda wash, region bukan basis-v4 terkunci, still absen pada MANUSIA pemicu, fullscreen di luar selingan 3–4 dtk antarblok/shot statis ≥12 dtk (+war beraksi maks 3 dtk ep2+ sesudah kontak), legenda >3 baris atau simbol tak tergambar, keterangan pasukan tak bersumber, SFX transien dalam ±0,15 dtk dari onset kata pukulan — kecuali SFX itu sendiri penanda kata tersebut (pengecualian asli aturan visual per blok 1204 §15.1, sempat hilang saat dipadatkan ke skill ini, dikembalikan 2026-12-22; impact editing-taste tepat di kata aksen hanya sah lewat pengecualian ini dan statusnya [usulan uji] menunggu vonis Skipper, bukan aturan umum), mix di luar −16±0,5 LUFS/TP>−1,0. PERINGATAN [T] (bukan GAGAL, v1.1.5): fullscreen >1/blok, SFX >6/menit, celah VO–SFX <12 LU / jendela 3 dtk VO <15 LU di atas suara lain, tahan taktis <30 dtk, ✕ <2 dtk, legenda di luar 4–6 dtk, keterangan pasukan <4 dtk, jeda antar-panel >45 dtk (peringatan; >90 dtk wajib field `alasan_jeda_still` terisi, kosong = GAGAL ep2+ — **yang gagal adalah field alasan yang kosong (disiplin dokumentasi), bukan angka >90 dtk itu sendiri**; angka 45/90 dtk usulan agent [T], bukan gerbang taste dan bukan aturan terkunci Skipper). Uji keyakinan ambang: vo-manifest asli, ukur referensi YouTube, render dua varian ambang, uji ponsel label terbaca 2 dtk, ukur audio FFmpeg, retensi sesudah terbit.

**Definisi operasional "penanda" [usulan uji, 2026-12-22, dari protokol C §2.5 — definisi operasionalnya belum aturan terkunci Skipper]:** SFX hanya terhitung penanda kata pukulan bila cue-nya **terdeklarasi di shot plan / `sfx_cues.json` dengan ID baris VO + kata pemicunya**, dan bunyinya menandai peristiwa yang dinamai kata itu (mis. lonceng pada kata "Innocent", hantaman ✕ pada kata kontak). **Tanpa deklarasi cue itu, SFX kena larangan ±0,15 dtk** — klaim "penanda" sesudah render tidak sah. Gate QC memeriksa timestamp kata (vo-manifest) vs `sfx_cues.json`: pelanggaran = transien di dalam jendela **dan** cue tidak terdeklarasi sebagai penanda kata itu. Pengecualian ini soal waktu, bukan soal level — batas level yang berlaku tetap.

Per-shot checklist on top of the workflow above, for map-timeline episodes
(map-timeline §3.11 G4; layout v6.5, peta v4). Each item is a FAIL, not a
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
- **Frame and rail.** Check against map-timeline L18/L33(0) + the episode's `format/v<version>.json`; numbers are not copied here. Rail on the RIGHT and **full during arcs** (v1.1.4; a year-only rail mid-arc is a FAIL) — one prominent date per frame. No future events, subtitle burned in (ep1 band; ep2+ subtitle A plakat perkamen font 24 terkunci 2026-12-22 21:17/21:35: parchment semi-opaque garis ganda sepia, Alegreya 24 px/1080p, box A total lebar +30% acuan 515x71, maks 2×42, bawah-tengah dasar y=1029 (naik 3px 22:02) tanpa timeline — B klasik krem outline/C tinta halo/font 40 lama = FAIL ep2+; world B parchment olive TANPA legend terkunci 21:33/21:34, legend di world = FAIL, legend level lain tetap; region A parchment penuh wash dosis +1 gradasi (koreksi 2026-12-23 11:09, menggantikan HARD H3), B olive/wash lembut di region = FAIL, legend region tetap, tactical tidak diubah), active-place label follows the narration. Fullscreen is a FAIL **except** a 3–4 s interlude inside a shot at a block transition or in a static shot ≥12 s without troop/location movement, ep2+ some story-action war shots after contact ends max 3 s (act curtains/tirai babak batal — babak tanpa kartu tersendiri, ep2+ penanda = quote + judul babak menempel di selingan jeda napas; pengecualian act curtain lama tidak berlaku); timeline-left is a FAIL.
- **Panel images.** Style/per-event/face/glyph verdicts belong to
  review_kontinuitas (before final render); here only verify the
  "AI generated" label is visible in final frames at ≥14 px apparent
  height and the review verdict list is attached.
- **Panel text vs footer.** Panel text must not overlap the footer/subtitle
  band. Map rules themselves (base borders, party colour + polity label,
  wash per canvas, map state over time, rail full 10–20 once filled, no
  future events) live in `map-timeline` §0/§4 +
  `map-creator/references/data-peta.md` — not restated here; a final frame
  violating them = FAIL, name the rule broken.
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
- **Legend honesty.** No legend entry for a symbol that is not drawn; max 3 entries, first appearance only, inside the safe zone y 24–607 (never in the subtitle band). "Approx. border" was removed (#10).
- **Labels vs rail/safe zone.** No map label inside or touching the rail zone when the rail shows (width from the episode format), and no information element outside the L33(0) safe zone (y 24–607), especially at pull-backs.
- **Panel credit line (final frame only).** Painter+year / "AI generated"
  credit is visible and unclipped in the rendered frame; whether the
  credit is correct was judged by review_kontinuitas.
- **Reference warning.** `proyek-pilot/peta/tes-90-detik-v4.mp4` is NOT the
  locked map v4 / layout v6.5. Never compare against it.
- Verdict per shot: ship / fix (one variable) / cut — same as above.
- The past-marker rule (22/14/5 px, threshold 6 events, reset per chapter) was DECIDED (#3, 2026-12-09) and IS a gate. Panel position itself is a **warning**, not a gate (review Opus 02:50 §9): the gate is "active location / battle ✕ / contact terrain stays visible while the panel shows" — schedule the panel before/after contact or shift the camera. Fixed coordinates such as (979,311) or "x=16/210" (retired v6.4 CK panel) are NOT gates.

## Pilot 1204 gates (added 2026-12-14, map-timeline L28/L33 v0.3.19)

Fullscreen hanya selingan 3–4 dtk antarblok/shot statis ≥12 dtk (ep2+ war beraksi maks 3 dtk sesudah kontak); border/wash/rel dibatasi kanvas dunia; posisi panel = peringatan dengan gate lokasi aktif terlihat. Each item is a FAIL / render held, never a note. Inspect eye-test frames one by one, not only contact sheets; for motion check start–mid–arrival–after the colour change. Full wording lives in review_kontinuitas §"Gate pilot 1204"; this is the per-shot checklist form.

- **Colour/status gate (L28).** Every coloured territory has a gate-table row: border source + status on the frame date (direct rule / vassal / disputed-in-transition) + its visual treatment. Direct = solid party wash; vassal = same party colour at lowered opacity, NO hatching, + its own label; disputed = hatched/lowered/neutral, NEVER solid as if directly ruled; non-party = neutral/dim. Colour with no table row = FAIL. Pixel checks reported as numbers: wash outside mask∩land = 0 px, opposing-party mask overlap = 0 px, monotone across frames (next mask ⊇ previous, lost px = 0 without a sourced event), sea-route samples on land = 0. Doubtful territories are decided before render, never left solid undecided.
- **Province/vassal borders dashed (L33(8)).** Province-scale sub-polities and vassal territories = thin smooth anti-aliased DASHED line (dash 8 gap 5 @1280, ~1.3 px, Chaikin-smoothed along the polygon, land only), below the party border which stays SOLID. Solid/harsh province-vassal border, dashes crossing sea or leaving the polygon, or a dashed party border = FAIL. Regional/tactical scale only, sourced + status in the L28 table.
- **City label attached to its logo (L33(4)).** City name visually connected to its city logo/disc (label edge a few px from the ring/logo), never floating far or ambiguously pointing at a neighbouring city. Floating label = FAIL. Holy Roman Empire reads "HRE" when label space is tight, never "Empire" alone.
- **Arrowhead joined, never reversed (L33(3)).** Regional/long-distance arrow = ONE silhouette (left ribbon edge → wing → tip → wing → right ribbon edge); halo/ink/core are the same silhouette widened in steps. Separate head polygon, outline cutting/pinching the join, detached head, or head tangent off the ribbon centreline = FAIL. Head always at the DESTINATION end, arrow grows origin→destination: reversed head, pointing back at the origin, or mid-motion flip = FAIL. Battle zoom arrows allowed (max 2 per side, grow before blocks move, fade when ✕ appears; blocks also move directly, red ✕ only on contact). Arrows on world/prolog = FAIL.
- **Flat blocks, not 3D (L33(2)).** Regional/tactical: NO troop blocks; shield only in two options — state shield at its capital only, or troop shield following troops in war action; a named-figure shield without war action/troops and not representing a state = FAIL; any regional block = FAIL. Battle: small flat axis-aligned blocks, count proportional to volume scale (legend states the scale). Rotated/orthogonal blocks, multi-box grid at regional scale, gradient/shadow/bevel reading as 3D or diamond = FAIL. Leader shield option C (curved heater shield, flat 2D) on battle only following its troops; regional/tactical shields only the two options above.
- **Leader in the correct territory.** (The shield itself must first pass the two-option rule above; a figure shield without troops/war action fails before position is judged.) Block/shield + leader name stand in the correct territory and group position per fact sheet/shot plan on the frame date — not in enemy, neighbouring, or across-border territory. Regional/tactical: party name on/beside its shield plate, no pointer line; battle: name attached beside the shield near its front/contact formation. Leader in the wrong territory, name detached from block/shield, or a pointer line on a person label = FAIL.
- **Still content verdicts (named faces, cek masa/anachronism incl. mail-vs-plate, glyphs/signatures, style).** Owned by review_kontinuitas before final render — not re-judged here (one check, one owner, 2026-12-21). This skill only verifies the review verdict list is attached and credit/AI labels are visible in final frames; a content defect first spotted here goes back to review_kontinuitas as a continuity finding.
- **Facing/movement direction.** Subjects move the way they face: nose/front line leads, tail-first = FAIL, judged across frames for the whole clip, not one frame. Troop-block front faces the opponent/target city; arrows/tokens/ships move toward the narrated destination, never away or reversing without an event. Listener/crowd groups face the subject they attend to.
- **Gate fakta + bingkai (ww)–(ggg), salinan map-timeline L33 v0.3.22 — GAGAL bila:** (ww) sungai tidak mengikuti lembah: garis wajib dari vektor bersumber (NE/HydroRIVERS) atau ditelusur dari DEM, dan di frame ber-DEM ≥95% panjangnya ≤15 m di atas dasar lembah terdekat (±3 km) [T]; titik manual ditolak; (xx) posisi pasukan/leader tanpa sumber: tiap blok dan perisai punya catatan sumber + status (pasti/perkiraan/skematis); pihak yang terkepung digambar DI DALAM bentengnya, bukan berbaris dari luar; jumlah blok yang tak bersumber tidak boleh menyiratkan rasio kekuatan; (yy) batas wilayah dibuat dari ambang koordinat/piksel (`y > 565`) atau digeser supaya terbaca; (zz) keadaan peta mendahului atau tertinggal dari tanggal baris VO (polity, warna, panah, tanggal kartus); satu frame hanya satu tanggal, frame bukti tidak ditempeli tahun baru di atas tanggal lama; (aaa) formasi pertempuran disalin dari templat: letak, arah hadap, dan titik ✕ dua pertempuran berbeda identik tanpa dasar sumber, atau blok berada di laut padahal pasukan darat; (bbb) koordinat lokasi belum dicek silang ≥2 sumber; (ccc) frame pertempuran memakai relief dunia SR_50M, bukan DEM lokasi; (ddd) elemen informasi di luar zona aman L33(0) (y 24–607; y 623–720 milik subtitle), atau panel menutupi lokasi aktif/✕/medan kontak; (eee) simbol tanpa peristiwa (mis. kapal di selat tanpa armada yang dinarasikan); (fff) label wilayah masih nama mentah dataset, polity yang sudah tidak ada pada tahun frame, atau kota yang belum berdiri; (ggg) kanvas uji/keluarga gaya lama masuk ke rakitan, atau `mt.frame_km` berbeda dari `mt.peta_baru.kanvas.frame_km`.
- **4 publish blockers.** S4–S10 standard: the episode does NOT publish with any one of (1) a wrong fact or VO contradicting the visual/text; (2) visible/audible damage (broken frames, defective audio, broken motion); (3) an important name spoken in narration not shown on screen; (4) a copyright breach or missing AI label (generated still without "AI generated", original painting without credit). Anything else is a recorded warning — not a blocker, and not a silent pass either.

## Tahapan editing taste [usulan uji — bukan gate] (2026-12-22)

**Status: [usulan uji], BUKAN aturan/gate.** Vonis Skipper
2026-12-22: "Jangan jadi aturan dulu" — editing taste diuji
dulu, yang lolos mata/telinga Skipper baru diusulkan jadi
aturan. Angka taste di bawah (kontak/cue ±2 frame, tahapan
draft→assembly→render→signoff sebagai gerbang) adalah target
uji, bukan syarat FAIL. Angka yang memang dikunci Skipper
terpisah tetap gerbang seperti biasa: ffprobe 1920×1080 ep2+,
−16 ±0,5 LUFS, true peak ≤−1 dBTP, VO ≥6 LU di atas BGM,
lisensi BGM, vonis Skipper tertulis sebelum publik.

**Kejujuran klaim tahap tetap mengikat** (jangan lapor sudah dirakit/dirender/signoff sebelum buktinya ada — ini bukan usulan taste); tahapan draft→assembly→render→signoff sebagai gerbang dan angka taste di dalamnya tetap **[usulan uji]**, bukan syarat FAIL. Definisi tahap untuk bahan uji: **draft** (timeline keputusan
lolos cek) ≠ **assembly** (beat cocok shot plan, VO/BGM terkunci,
kontak visual di kata aksen VO ±2 frame [usulan uji], cue SFX
±2 frame [usulan uji], lisensi BGM) ≠ **render** (sha256,
ffprobe 1920×1080/fps/durasi ep2+, contact sheet cut skala,
label gugur kosong, −16 ±0,5 LUFS, true peak ≤−1 dBTP, VO ≥6 LU
di atas BGM) ≠ **signoff** (QC bisu, hanya-SFX, VO+BGM, layar
320px, vonis Skipper tertulis).
Contoh schematic yang belum assembly/render/signoff tidak boleh
dilaporkan sebagai sudah dirakit/dirender. Motion v3 Ain Jalut
bermasalah = eskalasi ke Skipper, bukan alasan mengubah v3.

- Frame furniture TERKUNCI ep2+ (Skipper 2026-12-22 21:26 "Oke lock" inset 272): border A sobekan plat buku ikut tersobek fill luar putih outline gradasi lembut 8/5px semua level, inset pojok kanan atas 272x154 jarak 32px tepi dalam border parent asli, legend B ringkas kontekstual di bawah inset 20px lebar/border/parchment persis inset, timeline bar TIDAK ADA (dihapus 21:19), subtitle A font24 box A 515x71 dasar y=1029 (naik 3px 22:02), world B parchment olive tanpa legend, region A parchment penuh legend tetap; config style.frame_furniture_terkunci + style.world_parchment_terkunci + style.region_parchment_terkunci, gate frame_furniture + world_parchment + region_parchment ERROR ep2+; integrasi border/world render produksi belum selesai.

## Shield negara, river curve, border legend plakat subtitle, kota tanpa ring — TERKUNCI 2026-12-22 21:52 WIB, floral DIBATALKAN 22:07, legend sama box subtitle 22:08/22:10 WIB

Skipper: "Buat aturan shield negara juga. Riset dengan sungguh sungguh. Jangan sampai salah" + Abbasid shield "+" padahal Muslim + keterangan shield tidak perlu di legend + river bukan poligon tajam tapi curve + border legend dan inset floral (DIBATALKAN 22:07; legend kemudian sama seperti box subtitle 22:08/22:10, inset region=world border sama 22:24) + ring kota penting dihapus.

- Bentuk shield = token UI peta, bukan klaim coat of arms historis. Charge/emblem hanya bila terverifikasi untuk entitas+tanggal itu, sumber tercatat di registry `SHIELD_NEGARA` (label_hierarki); ragu/tidak ada bukti = shield polos warna dinasti terdokumentasi atau warna wash pihak.
- Salib bukan default (bug lama draw_shield_kecil selalu salib); salib hanya kekuasaan Kristen yang salibnya teratestasi spesifik. Bulan sabit bukan penanda Muslim generik abad 12–13. Elang Saladin/Zengid tidak terkonfirmasi sumber sejarah, jangan digambar. Teks syahadat bukan glyph shield kecil.
- Contoh terkunci: Abbasid hitam polos (warna dinasti/banner), Mongol putih polos (tamga Hulagu teratestasi koin tetapi bentuk belum diverifikasi dari gambar koin — jangan dikarang), Mosul polos warna wash (1257 di bawah Badr al-Din Lu'lu' 1234–1259 bukan Zengid; emblem tidak terverifikasi). Entitas+tanggal dicek sebelum emblem.
- Ukuran shield TIDAK berubah oleh aturan emblem ini (koreksi Skipper 2026-12-22 21:59 sesudah frame contoh sempat membesarkannya): w/h caller lama dipertahankan (frame region 2000 contoh 50×61 px/1080p), tanpa garis dalam baru; yang berubah hanya field/charge terverifikasi.
- Legend tanpa entri Shield; ikon event city cakram kastel tanpa ring; ikon river kurva mulus.
- River semua level curve mulus (Chaikin pada centerline sumber di landscape), bukan poligon/garis patah tajam; jalur tidak dipindah dari data sumber.
- Border legend: SAMA SEPERTI BOX SUBTITLE (Skipper 2026-12-22 22:08 "Buat bordernya mirip subtitle border", 22:10 "sama seperti box subtitle?") — plakat perkamen sudut membulat radius 8, garis luar sepia (116,84,50) 2px, garis dalam inset 4px radius 6 alpha 140, gradasi krem (250,242,222)->(232,214,178), bayangan lembut; bukan floral (dibatalkan 22:07), bukan polos persegi tajam. Lebar legend tetap persis inset 272 (pengecualian region 304, Skipper 22:31). Inset SAMA plakat subtitle juga (Skipper 2026-12-22 22:24 "Di map region berikan inset map world. Bordernya sama dengan border legend dan subtitle"): region inset parent=world pojok kanan atas 272x154 jarak 32px tepi dalam border, isi world B parchment olive + kotak merah wilayah region + tab WORLD, legend region tepat di bawah inset jarak 20px lebar tetap 272px persis inset kedua tepi sejajar, tinggi 100->112px ke bawah (Skipper 22:31 "lebarkan sedikit agar bagian bawah tidak terlalu nempel logo-logo", dikoreksi 22:34 "Ke bawahnya. Bukan sampingnya"; title32/baris30 padding bawah lebih lega; stack tidak menutup shield/label di bawahnya); border inset tactical/war/micro disamakan plakat subtitle (satu bahasa furniture legend/subtitle/inset), parent tactical=region, war=tactical asli, micro=war; config style.region_inset_world_terkunci + inset_border_pattern plakat-subtitle-radius8-garis-ganda-sepia, gate region_inset_world ERROR ep2+, renderer frame_furniture draw_inset_panel/INSET_PARENT; acuan region2000-inset-world-legend-tinggi112-20261222.png.
- Kota penting logo kastel cakram merah saja; ring dihapus seluruhnya.
- Gate `shield_river_floral` ERROR ep2+; config `style.shield_river_plakat_terkunci` 24 blok + episode yaml.

## Font river/sea presisi — TERKUNCI 2026-12-22 22:12 WIB

Skipper: "Sekarang letak font river dan font sea tolong dibuat lebih presisi". Ukuran font river/sea TIDAK berubah; yang dipresisikan hanya letaknya.

- Sungai: label dicari di banyak kandidat sepanjang busur centerline dan di DUA sisi garis, bukan hanya tengah busur. Sudut mengikuti rentang teks (fit lokal/PCA), segmen paling lurus dipilih, garis sungai tidak boleh memotong footprint glyph, jarak glyph ke centerline konstan (sekitar 6 px di 1080p), tabrakan dihitung pada poligon miring terhadap label kota/negara, shield, legend, inset, subtitle, dan label river/sea lain, dan seluruh label wajib di area aman di dalam border. Format "Nama R." wajib; label tanpa garis terlihat tidak ditampilkan.
- Laut: footprint teks + dua garis ombak adalah satu kesatuan. Bila mask darat tersedia, footprint wajib di air dan jarak ke pantai dimaksimalkan; anchor/sumbu dari data-shot adalah titik awal dan digeser secukupnya bila menyentuh darat. Seluruh footprint di area aman dan bebas tabrakan. Ombak digambar sejajar sumbu teks dengan offset tegak lurus yang benar pada sudut miring.
- Renderer: `mapstyle/label_hierarki.py` `tempat_label_sungai`/`tempat_label_laut` (+ konstanta `LABEL_RIVER_SEA_PRESISI`); region/tactical memasok land mask + kotak hindari + area aman, war memasok kotak hindari + area aman. Config `style.label_river_sea_presisi_terkunci` model `presisi-segmen-lurus-dua-sisi-footprint-air` di 24 blok + episode yaml; gate `label_river_sea_presisi` ERROR ep2+ menolak config/deklarasi `river_label_style`/`sea_label_style` yang menyimpang.
- Acuan visual: `~/workspace/your_files/region2000-label-river-sea-presisi-20261222.png` + contact sheet sebelum/sesudahnya. Pada acuan itu Dicle R. dipindah ke garisnya menuju Mosul, Tigris dilengkapi "R.", Gharraf Canal R. tidak lagi menabrak ABBASID, Talkeh R. tidak terpotong border, dan PERSIAN GULF pindah dari darat ke air teluk. Episode 1 apa adanya.

## Revert river, sea presisi disimpan — TERKUNCI 2026-12-22 22:24 WIB

Skipper atas acuan font river/sea presisi: "Revert untuk river. Untuk sea simpan". Bagian sungai pada seksi 22:12 di atas DIBATALKAN; bagian laut tetap berlaku penuh.

- Sungai kembali cara lama: anchor tengah panjang busur, sudut dari jendela busur ±70 px, offset tegak lurus 0,55× tinggi layer, kandidat fraksi 0,5/0,42/0,58/0,35/0,65/0,28/0,72 dipilih bebas tabrakan kota/label. Tidak ada lagi kandidat dua sisi/segmen lurus/jarak glyph konstan/poligon miring/area aman untuk label sungai. Format "Nama R." dan river curve tetap.
- Laut tetap presisi: footprint teks+ombak wajib di air bila mask ada, jarak pantai dimaksimalkan, anchor data-shot digeser secukupnya, area aman, bebas tabrakan.
- Renderer `tempat_label_sungai` dihapus, `draw_label_sungai` lama dipulihkan; `tempat_label_laut`/`LABEL_SEA_PRESISI` dipertahankan. Config `style.label_sea_presisi_terkunci` model `presisi-footprint-di-air-river-anchor-tengah-busur` 24 blok + episode yaml; gate `label_sea_presisi` ERROR ep2+ menolak deklarasi river presisi maupun sea tidak presisi.
- Acuan visual: `~/workspace/your_files/region2000-river-revert-sea-presisi-20261222.png` (label river piksel lama utuh, PERSIAN GULF di air). Episode 1 apa adanya.

## Judul atas region: babak + arc + nama blok — TERKUNCI 2026-12-22 22:41 WIB

Skipper: "di bagian atas region map ada babak, arc dan block name. Jadi misal babak 2 arc baghdad block diserang. Jadi judul atasnya Act 2. Baghdad: the fall of baghdad. Misalnya gitu. Aturan namanya di lock gitu ya".

- **Aturan nama persis: `Act {babak}. {Arc}: {Nama blok}`.** Contoh terkunci: **Act 2. Baghdad: The Fall of Baghdad**.
- Babak = nomor babak **angka Arab** (bukan Romawi naskah). Arc = benang/keluarga cerita blok itu. Nama blok = gerakan/peristiwa spesifik blok itu.
- Di judul atas **tanpa nomor blok, tanpa rentang tahun, tanpa judul babak puitis**; judul babak + quote tetap milik selingan jeda napas. Kapitalisasi nama tampil apa adanya dari data — jangan title-case otomatis (nama orang/tempat bisa rusak).
- Posisi/bentuk: plakat atas-kiri region map x88 y36 tinggi 64 px/1080p, lebar mengikuti teks + padding 32 px tiap sisi, tepi kanan maks x1528 (sebelum inset world x1560), font AlegreyaSC-Bold 34 px/1080p menyusut hanya sampai 24 px; nama lebih panjang dipendekkan di data, bukan font dikecilkan lagi. Plakat sama bahasa box subtitle/legend/inset (perkamen radius 8, garis ganda sepia, gradasi krem, bayangan lembut). Zona judul adalah keep-out label kota/negara/sungai.
- Scope vonis ini **region map ep2+ saja**; world/tactical/war/micro/still tidak diubah tanpa vonis Skipper. Episode 1 apa adanya. Ini menggantikan aturan lama "nama babak tidak tampil di frame peta biasa" khusus judul atas region.
- Renderer `mapstyle/frame_furniture.py` `judul_atas_region()`/`draw_judul_atas_region()`; config `style.judul_atas_region_terkunci` model `act-arc-blok-plakat-atas-kiri` format `Act {babak}. {arc}: {blok}` di 24 blok + episode yaml; deklarasi data-shot `judul_atas {babak, arc, blok, teks}` dengan teks persis format; gate `judul_atas_region` ERROR ep2+.
- Acuan visual: `~/workspace/your_files/region2000-judul-atas-act2-baghdad-20261222.png` (inset world + legend 272×112 utuh, Edessa tidak tertutup).

## Tiga perubahan judul atas + font legend/inset — TERKUNCI 2026-12-22 22:49–22:53 WIB

Skipper: "Tambahkan tahun fall of baghdad (1293)" (22:49) + border judul style referensi plat buku ornamental lalu letakkan di center (22:51) + "font dari legend dan inset samakan dengan font subtitle. Tapi sizenya sesuaikan. Jadi 3 perubahan ini lakukan" (22:53). Menggantikan posisi/bentuk judul atas 22:41 (atas-kiri plakat polos tanpa tahun); aturan babak+arc+blok tetap.

- **Format nama baru: `Act {babak}. {Arc}: {Nama blok} ({tahun})`.** Contoh: **Act 2. Baghdad: The Fall of Baghdad (1258)**. Tahun = tahun peristiwa blok itu dari data, tanggal ditulis jujur — perintah menyebut 1293, tetapi Baghdad jatuh 1258, jadi contoh/data Baghdad memakai 1258; tahun tinggal diganti dari data untuk blok lain. Tanpa nomor blok/rentang tahun/judul babak puitis; kapitalisasi apa adanya.
- **Border judul divider acanthus referensi Skipper 23:02 ("Pakai ini saja"), di CENTER atas:** ornamen simetris sepia-emas di **atas teks seperti semula**, bagian **bawah hanya garis lurus divider** (ornamen/cermin bawah dihapus, perintah Skipper 23:06 "Bagian bawah sisakan garis aja. Bagian atas seperti itu"), **tanpa border samping dan tanpa panel persegi** (panel scroll sudut 22:51 dan opsi pita tidak dipakai). Aset ornamen digenerate **sekali** sebagai karya original (`mapstyle/assets/divider-acanthus-sepia.png`, bukan salinan gambar referensi), teks + posisi dirakit **code di engine** (`draw_divider_title_panel`) supaya berulang persis tiap blok. Pusat x960/1080p, y8, tinggi 102 px, lebar teks + padding 90 px tiap sisi, tepi kanan maks x1528 sebelum inset world, font AlegreyaSC-Bold 34 px menyusut min 24 px, halo krem lembut hanya di belakang baris teks. Zona judul center adalah keep-out label peta produksi (label digeser, bukan judul digeser dari center). Acuan judul saja: `border-judul-divider-atas-garis-bawah-20261222.png`.
- **Font legend + inset SAMA Alegreya seperti subtitle, size disesuaikan:** subtitle Alegreya Regular 24 px (tidak berubah), legend judul Alegreya Bold 19 px, legend label Alegreya Medium 18 px, tab inset Alegreya Bold 15 px. Bukan Alegreya Sans lagi, bukan 24 px semua. Renderer `frame_furniture.furniture_font()` + konstanta `LEGEND_TITLE_FONT_PX=19`/`LEGEND_LABEL_FONT_PX=18`/`INSET_TAB_FONT_PX=15`.
- Scope region ep2+ untuk judul; font legend/inset berlaku furniture ep2+. Episode 1 apa adanya.
- Renderer `mapstyle/frame_furniture.py` `judul_atas_region(babak, arc, blok, tahun)`/`draw_judul_atas_region()`; config `style.judul_atas_region_terkunci` model `act-arc-blok-tahun-divider-acanthus-atas-garis-bawah-center` + `style.font_legend_inset_terkunci` model `alegreya-sama-subtitle-size-disesuaikan` di 24 blok + episode yaml; deklarasi data-shot `judul_atas {babak, arc, blok, tahun, teks}`; gate `judul_atas_region` + `font_legend_inset` ERROR ep2+.
- Acuan visual: `~/workspace/your_files/region2000-judul-center-ornamental-tahun-font-alegreya-20261222.png` + contact sheet sebelum–sesudah/zoom-nya.

## Lima level map terkunci — tactical apply region (Skipper 2026-12-22 23:09)

Region map dikunci; tactical apply semua paket region; world/region/tactical/war/micro satu bahasa furniture: border sobekan plat buku A, judul divider center `Act {babak}. {arc}: {blok} ({tahun})`, subtitle A Alegreya 24 y1029, inset parent asli 272x154 kanan atas, legend 272 di bawah inset font Alegreya tanpa Shield, tanpa timeline. World B olive tanpa legend/inset; region 2000 A parchment wash dosis +1 gradasi inset WORLD legend 272x112; tactical 1000 parchment/wash/judul/inset REGION/legend/font/subtitle/shield polos/tanpa ring sama region; war 350 generatif inset TACTICAL; micro 20 km generatif inset WAR, blok pasukan skala 0,70 (terkunci 2026-12-23 10:33/10:34, menggantikan 10 km). Config `style.lima_level_terkunci`, gate `lima_level` ERROR ep2+, acuan contact-sheet-lima-level-terkunci-20261222.png. Integrasi renderer produksi generatif/dot-block/border/inset asli belum selesai — jangan klaim beres.

## Regrading warna map acuan war/micro (Skipper 2026-12-22 23:19)

Skipper membalas contact sheet lima level terkunci: "Regrading warna mapnya. Acuannya adalah war map dan micro map". War 350 + micro adalah ACUAN warna (saat itu micro 10 km; zoom micro kini 20 km 2026-12-23 10:33, acuan warna tidak berubah) dan tidak digrade ulang. World/region/tactical digrade ke keluarga tan-sepia hangat war/micro: kanal B turun kuat, G turun sedang, saturasi + kontras naik lembut (parameter terkunci gain R 0,985 G 0,94 B 0,855, biru-dominan B 0,93, sat boost 0,18, kontras 1,06 pivot 0,65). Hue pembeda wash politik dipertahankan di dalam keluarga sepia (teal Abbasid tetap hijau-dominan, pink Zengid tetap merah-dominan, olive world tetap terbedakan); sungai/teal biru-dominan dilindungi sebagian; tinta label + titik merah kota tetap terbaca; plakat subtitle/legend/border+tab inset dilindungi tidak ikut digrade kasar; luar plat putih tetap. Isi inset parent ikut digrade (inset world di region, region di tactical, tactical di war; inset war di micro sudah acuan). Hanya dimensi WARNA MAP yang berubah — zoom, inset parent, legend, subtitle, shield polos terverifikasi, river curve, kota penting tanpa ring, sea presisi, border sobekan plat buku semua tetap terkunci seperti sebelumnya. Renderer `mapstyle/regrading_war_micro.py` (`grade_map_image`/`grade_frame`), config `style.regrading_war_micro_terkunci` model `regrading-acuan-war-micro-tan-sepia` acuan [war, micro] level_digrade [world, region, tactical] di 24 blok + episode yaml, gate `regrading_war_micro` ERROR ep2+ menolak deklarasi tanpa regrading/model lama. Acuan contact-sheet-lima-level-regrading-20261222.png + contact-sheet-sebelum-sesudah-regrading-20261222.png. Integrasi render produksi block_engine masih layout ep1 — fungsi grade + gate tersedia, jangan klaim jalur render produksi sudah memakai grade ini. Label ZENGID di Mosul masih salah entitas 1257 (Lu'lu'), tercatat produksi, bukan beres oleh regrading ini.
## Sea region = warna sungai war (Skipper 2026-12-22 23:24)

Skipper membalas contact sheet lima level regrading: "Bagian sea di region samakan warnanya dengan sungai di war map". Sea di region (Mediterania, Persian Gulf, strip Dead Sea) = (212,197,164) abu-tan pucat, median ribbon sungai Tigris frame war350 terkunci regrading (band x765-815 y120-380), menggantikan krem terang lama ~(240,220,178). Recolor diskalakan rasio luminansi piksel terhadap median sea supaya tekstur/kontur sea tetap; label sea biru (PERSIAN GULF), garis pantai/kontur gelap, wash pink pesisir, furniture/border/subtitle/legend/inset tidak berubah; inset world tidak diubah (perintah hanya sea region). Mask dari pemanggil: produksi land mask asli dataset, frame contoh polygon pantai kira-kira + kriteria terang sea (bukan mask produksi, jangan diklaim presisi pantai). Renderer `mapstyle/sea_region.py` (`recolor_sea_region`), config `style.sea_region_terkunci` model `sea-region-warna-sungai-war` warna [212,197,164] di 24 blok + episode yaml, gate `sea_region` ERROR ep2+ menolak model/warna sea menyimpang. Acuan region2000-sea-sungai-war-20261222.png + contact-sheet-sea-region-sungai-war-20261222.png (median sea inti (246,224,182)->(213,198,165), diff di luar polygon sea 0). Hanya dimensi warna sea region yang berubah; kunci lain tetap.

## Judul skala 90% di bawah border + sea kebiruan region/tactical (Skipper 2026-12-22 23:26 + 23:29-23:30)

Skipper: "Di tactical juga. Kunci." (23:26) lalu judul scale lebih kecil 10% dan letakkan judul mengikuti border agar tidak bertumbukan dengan border peta + "Sea kebiruan." (23:29-23:30). **Judul:** skala 0,90 menyeluruh dari judul divider sebelumnya — font AlegreyaSC-Bold 34->31 px, tinggi rect 102->92 px, padding 90->81 px, ornamen 48->43 px, pusat teks/garis diskala (63/86,4 px dari tepi rect) — dan digeser dari y8 (ornamen bertumbukan border floral atas di frame region2000-sea-sungai-war) ke **y62/1080p, di bawah tepi dalam border floral atas (~y56 terukur)**: ornamen y62-105, pusat teks y~126, garis bawah y~148, rect contoh Act 2 terukur x585-1335 y62-154, center tetap x960, tepi kanan maks x1528 sebelum inset x1560. Ornamen+teks+garis utuh di dalam area peta, tidak menyentuh border. Format tetap `Act {babak}. {arc}: {blok} ({tahun})`; prolog/epilog tanpa Act/arc: `Prologue: {blok} ({tahun})` / `Epilogue: {blok} ({tahun})`. Zona judul keep-out label: label kota/sungai di rect judul digeser ke bawah garis (contoh Maragheh region + Kirkuk tactical ke y172), bukan ditimpa judul. Renderer `mapstyle/frame_furniture.py` (`draw_judul_atas_region`/`draw_judul_atas_prolog_epilog`, konstanta `JUDUL_ATAS_REGION_SKALA/Y/TINGGI/FONT_PX/PADDING_X`), config `style.judul_atas_region_terkunci` model `act-arc-blok-tahun-divider-acanthus-atas-garis-bawah-center-skala90-bawah-border` skala 0.9 y_1080p 62 di 24 blok + episode yaml, gate `judul_atas_region` ERROR ep2+ menolak model skala lama y8 dan deklarasi teks menyimpang (Act maupun Prologue/Epilogue diterima persis format).
**Sea kebiruan:** menggantikan sea region = warna sungai war (212,197,164) 23:24. Sea **region DAN tactical** = **(172,196,201) pale blue-grey** sekeluarga parchment (B>R jelas), label sea biru (PERSIAN GULF) tetap terbaca, tekstur/kontur sea dipertahankan lewat recolor skala luminansi; label sea, garis pantai/kontur gelap, wash pink pesisir, furniture/border/subtitle/legend tidak berubah. **Inset parent ikut kebiruan bila sea-nya tampak** (inset adalah peta parent asli: inset world di region, inset region di tactical; tab inset utuh). Frame contoh tactical Baghdad map utama daratan semua — sea tidak tampak di map utama, sea-nya hanya di inset region, dicatat jujur bukan diklaim ada sea tactical utama. World/war/micro frame tidak diubah perintah ini. Mask dari pemanggil: produksi land mask asli, frame contoh polygon pantai kira-kira + kriteria terang sea (inset: mask laut sumber world / polygon region diskala ke inset), bukan mask produksi. Renderer `mapstyle/sea_region.py` (`recolor_sea_kebiruan`, bobot mode region/inset), config `style.sea_region_terkunci` model `sea-kebiruan-pale-blue-grey-region-tactical` warna [172,196,201] level [region, tactical] di 24 blok + episode yaml, gate `sea_region` ERROR ep2+ menolak model sungai-war lama/krem lama dan deklarasi sea_region_style/sea_style/sea_tactical_style menyimpang. Acuan region2000-judul-skala90-sea-kebiruan-20261222.png + tactical1000-judul-skala90-sea-kebiruan-20261222.png + contact-sheet-judul-skala90-sea-kebiruan-20261222.png (median sea inti region (246,224,182)->(175,197,201), inset world (243,214,159)->(173,197,200), inset region di tactical (232,228,209)->(184,203,203); frame 1920x1080 sudut luar putih). Hanya dimensi skala/posisi judul + warna sea yang berubah; kunci lain tetap. Label ZENGID Mosul masih salah entitas 1257 (Lu'lu'), tetap catatan terbuka, tidak beres oleh perubahan ini.
**Update sea lembut penuh + world parchment (Skipper 2026-12-22 23:40-23:43):** bercak keputihan tidak rata dekat subtitle/legend adalah patch clone persegi rantai frame contoh lama -- cacat, wajib bersih; produksi redraw dari data, patch persegi tidak boleh terbaca. Sea fill dilembutkan dikit (172,196,201)->**(188,206,209)** dan dibuat **penuh** di dalam mask (lubang krem/putih tekstur ikut terisi, hanya tinta gelap label sea + garis pantai/kontur dipertahankan, tekstur dikompresi rata), model `sea-kebiruan-lembut-penuh-region-tactical`, level **[world, region, tactical]** -- world parchment B olive sea-nya ikut kebiruan lembut penuh konsisten inset world di region. Median sea region (246,224,181)->(188,206,209), lubang krem dalam mask 113260->3693 dari 128799; world (245,216,160)->(188,206,209); inset world (188,206,209), inset tactical (192,208,209). Acuan region2000-sea-lembut-penuh-20261222.png + tactical1000-sea-lembut-penuh-20261222.png + world-parchment-sea-lembut-penuh-20261222.png + contact-sheet-sea-lembut-penuh-20261222.png. Gate `sea_region` menolak model/warna lama.

**Update sea wash opacity (Skipper 2026-12-22 23:50-23:52):** "Iya lembut tapi opacitynya kurangin dikit dan dibuat wash fill bukan solid fill" + cek fill laut. Sea world+region+tactical kini **wash cat air, bukan solid**: pigmen (172,199,217), opacity rata-rata **0,75** (variasi frekuensi rendah deterministik +-0,10 + pooling pigmen dekat pantai), tekstur parchment tembus (std luminansi inti sea region 6,15 solid -> 11,57 wash), hasil median region **(189,205,209)** B>R, inset world (190,203,202), inset tactical (190,207,215), world (191,204,203). Cek fill: cakupan tetap penuh di dalam mask -- 93,8% piksel terang sea B>=R, sisa krem 4,46% adalah highlight tekstur/tepi pantai (Dead Sea polygon contoh memuat tepi darat 15,9%, produksi land mask asli), label PERSIAN GULF terbaca. Model `sea-kebiruan-lembut-wash-opacity-region-tactical`, gate `sea_region` menolak model solid penuh lama. Acuan region2000-sea-wash-opacity-20261222.png + tactical1000-sea-wash-opacity-20261222.png + world-parchment-sea-wash-opacity-20261222.png + contact-sheet-sea-wash-opacity-20261222.png.

## Micro denah castle — bentuk TERKUNCI (Skipper 2026-12-22 23:33)

Skipper: "Micro denah castle", meneruskan 20:38 "20km. Tapi castle jangan berbentuk seperti itu. Building ada seperti denah". Castle/building di micro = **denah datar tampak atas**: footprint dinding keliling + menara persegi + gerbang + blok atap/footprint bangunan + jalan + jembatan datar. Bukan kastel piktorial 3D, bukan menara berdiri, bukan atap oranye berdiri seperti frame micro10 lama. Yang dikunci **bentuk denah** untuk micro di zoom berapa pun; **kunci zoom micro kini 20 km** (Skipper 2026-12-23 10:33 WIB "Micro ganti 20 km" + 10:34 "ukuran blok pasukannya kecilkan 30%", menggantikan 10 km e49cefa). Config `style.castle_micro_terkunci` model `denah-datar-tampak-atas-footprint-dinding-menara-persegi-gerbang-blok-atap-jalan` zoom_micro_km 20 + `war_micro_terkunci.blok_pasukan_micro_skala: 0.7` di 24 blok + episode yaml, deklarasi data-shot `castle_style` model yang sama (Blok 4 B4-09/B4-10, cam 20 km), gate `castle_micro`/`zoom_micro`/`lima_level` ERROR ep2+ menolak castle piktorial/deklarasi menyimpang/zoom micro 10 lama/skala blok bukan 0,70. Scale bar micro 0-2-4 km, inset micro = WAR. Komposisi micro 20 km: scene digeser supaya plain tidak separuh frame kosong (Blok4: base+denah geser barat 220px, Baiju rapat tepi barat Tigris, Hulagu timur, Kitbuqa selatan/tenggara; schematic BELUM VERIFIED). Acuan blok4-micro-20km-final-20261223.png. Acuan micro-baghdad-denah-castle-20261222.png + contact-sheet-micro-denah-castle-20261222.png (sebelum piktorial vs sesudah denah, furniture judul skala 90% di bawah border + inset WAR 272 + legend Alegreya + subtitle A). Posisi pasukan schematic BELUM VERIFIED. QA: frame micro dengan kastel berdiri = FAIL, denah datar terbaca dinding-menara persegi-gerbang-atap = lolos dimensi ini.

**Koreksi cara sea wash — masking selection land mask base (Skipper 2026-12-22 23:52-23:56, konsul Sonnet):** cara fill paksa di atas frame contoh jadi (polygon pantai kira-kira + heuristik warna piksel terang + recolor) SALAH dan dilarang sebagai jalur produksi; fungsi recolor dihapus. Sea wash world+region+tactical adalah layer dasar code map: masking selection persis `~land` dari land mask asli base map (DEM + carve selat), digambar di `mapstyle/kit.py:render_base(sea_wash=...)` sebelum garis pantai, `paper_texture`, label, dan furniture; builder base world ep2+ memakai `mapstyle/sea_region.py:sea_wash_layer(land_mask)` dari raster land mask asli sebelum label. Pigmen (172,199,217), opacity laut terbuka rata-rata 0,75, variasi frekuensi rendah, pooling dari jarak ke pantai asli, alpha darat wajib 0. Model `sea-wash-masking-selection-land-mask-base`; gate `sea_region` menolak model fill paksa lama. Frame contoh sea-wash-opacity hanya acuan target visual, bukan metode produksi.

### Empat perbaikan Opus (Skipper 2026-12-23 00:01, konsul Opus)

Skipper: world laut tidak kebiruan tapi berwarna+grading seperti micro; cara fill sea region/tactical salah; warna berbeda dekat box subtitle/legend salah masking lagi; border judul atas ditinggikan karena seperti di-scale ke bawah. Konsul Opus (brief+jawaban `produksi-1258/loop-micro-war/brief-opus-empat-perbaikan-20261223.md` + `opus-empat-perbaikan-20261223.md`): (1) World sea grading micro — inti sungai micro terukur Kowalski (212,195,163), pigmen wash world (201,185,157) opacity 0,75, `sea_wash_cfg(level='world')`, level kebiruan hanya region+tactical, inset WORLD ikut parent world asli. (2) Sea region/tactical jalur Sonnet benar: masking selection ~land land-mask asli di `render_base` sebelum pantai/tekstur/label/furniture; fill paksa frame jadi/polygon kira-kira/heuristik warna dilarang. (3) Bercak dekat subtitle/legend = tambalan clone + `harmoniskan_patch` di frame final (selection warna mengenai plakat krem); produksi wajib render dari base/data, builder tidak boleh membuka PNG frame contoh, tidak ada patch/harmonisasi sesudah furniture; bukti diff dengan/tanpa furniture = 0 di luar rect furniture+12px. Frame contoh rantai lama yang bercaknya terbakar tidak diklaim bersih — dibersihkan hanya dengan render ulang dari data (integrasi render produksi masih terbuka). (4) Judul atas ditinggikan: ornamen 43->58px aspek aset 1200x137 dijaga (resize non-uniform lama penyebab gepeng), rect tinggi 92->108 y62-170, pusat teks dy79, garis dy102,4, font31/padding81/skala horizontal 0,90/y62 tetap, keep-out label y62-182. Config 24 blok + episode yaml, gate `sea_region` menolak world kebiruan lama, gate `judul_atas_region` menolak model/tinggi gepeng lama.


## Perbaikan repo sesudah review skill editor (2026-12-23)

Skipper: "Oke perbaiki repo punya kita" sesudah review atlas dengan skill
editor (skor dokumen+frame ±7,5/10; polish sebelum assembly adalah pilihan
produksi Skipper karena assembly langsung membuat proses lama — kunci visual
di depan supaya produksi cepat, bukan kesalahan urutan).

- **Gate QC piksel:** `mapstyle/pixel_qc.py` memeriksa frame hasil render,
  bukan hanya deklarasi config: diff dengan/tanpa furniture di luar rect
  furniture+12px wajib 0 (patch/harmonisasi sesudah furniture tertangkap),
  rect label tidak beririsan inset/legend/judul/subtitle dan tidak keluar
  area aman border, sisa ring merah di annulus castle disc tertangkap,
  bercak patch persegi keputihan dekat subtitle/legend dilaporkan dengan
  bbox, sudut luar putih. Tes `tools/test_pixel_qc.py` sintetis bersih +
  negatif tiap cacat. Heuristik patch adalah temuan untuk mata, bukan vonis
  mutlak; QC menonton tetap wajib.
- **Beat map terukur Blok 4:** `tools/beat_map.py` menghitung per shot kata
  VO, estimasi durasi rate repo, info baru, kepadatan label, cue BGM/SFX,
  peringatan pacing; hasil `data-shot/beat-map-blok04.json`. Alat
  ukur/diagnosis pra-VO, BUKAN gerbang dan BUKAN aturan Skipper; editing
  taste tetap [usulan uji, BUKAN aturan] sampai klip Blok 4 bersuara divonis.
- **Anti-basi:** `skills/map-timeline/ATURAN-AKTIF.md` indeks aturan aktif +
  daftar yang sudah digantikan/dibatalkan; bila konflik, kunci Skipper >
  ATURAN-AKTIF + config + gate > lapisan riwayat SKILL.md. String basi
  config dibersihkan (judul tinggi108, laut dasar ditandai digantikan sea
  wash); nama model subtitle lama tetap string gate, jangan ditafsirkan
  sebagai timeline hidup.
- **Data ZENGID/Mosul 1257 dikoreksi:** deny-list `not_after` 1233 + polity-override label MOSUL 1251-1259 shield polos wash; snapshot Cliopatria eksternal masih bernama Zengid Dynasty, koreksi lapisan repo.
- **Tes gate jalan dari mana saja:** `tools/test_gate_ep2.py` mengunci cwd
  ke engine-block (path font relatif tidak lagi gagal dari root repo).
- Belum beres, jangan diklaim: integrasi render produksi dari base/data
  kita (jalur fix terpisah), klip Blok 4 utuh ber-VO/BGM/SFX untuk vonis
  mata/telinga, retensi ep1.
