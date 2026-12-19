# Peta branch (diperbarui 2026-12-19)

## Tiga branch tetap
- `main` — induk; merge ke main keputusan Skipper terpisah.
- `muse-engine-lanjut-20261218` — titik kerja aktif engine pilot 1204 (serah terima Code
  2026-12-18 `d6a081a` + perbaikan Muse). Perbaikan dikerjakan di cabang turunan, bukan di main.
  Aturan: push hanya ke branch terpisah, fetch + rebase sebelum push.
- `claude/map-collage-events` — referensi peta terkunci (region/tactical v17, war v18-hybrid),
  19 commit unik, tidak digabung ke branch aktif.

Branch kerja sesaat (jalur paralel) dihapus sesudah tergabung ke branch aktif.

## Tag arsip
`arsip/<nama>` menunjuk ujung branch lama sebelum dihapus (21 tag) + `engine-prolog-v1`.
Pulihkan: `git branch <nama> arsip/<nama>`. Dibersihkan sesudah pilot terbit (keputusan Skipper).

## Riwayat perapian
- 2026-12-18 (disetujui Skipper): 20 branch dihapus, ujungnya di tag `arsip/<nama>`.
  Terserap penuh: engine-war, engine-gatefix, engine-duchy-border, engine-prolog-config,
  engine-simbol-venice, engine-laut-pohon, engine-simbol-h, engine-medan-hook, still-war-blok,
  muse-config-blok, muse-credits-manifest, muse-still-hilang, muse-engine-ram, muse-fix-kecil,
  muse-engine-skill-handoff, muse-layer-medan.
  Terserap isi: muse-engine-skill, muse-engine-skill-war-ed18, data-medan-war, merge-prep.
- 2026-12-19 (disetujui Skipper): repo 25 → 3 branch tetap. 18 branch tergabung penuh
  (0 commit unik vs branch aktif) dihapus. Empat branch kecil diaudit untuk diserap:
  `integrasi-main` (riwayat BRANCHES.md) dan `muse-skill-cek-masa-still` (aturan cek masa
  still di story-and-shots/review_kontinuitas/video-qa) diserap ke branch aktif;
  `backup-local-rebased-20261218` (data medan + terrain_layer M5) dan
  `serah-terima-lokal-20261218` (terrain_background) sudah tergantikan versi lebih baru
  di branch aktif, branch-nya dihapus. Rincian: laporan audit serap 2026-12-19.
