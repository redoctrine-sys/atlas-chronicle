# Peta branch (diperbarui 2026-12-18, rev 2)

## Titik kerja utama: `integrasi-main`
= `baseline-1204` (engine final `engine-medan-gate` + perakit/laporan M11 + dokumen kerja)
+ `main` (riwayat skill 9-16 Des) + 6 branch unik (atlas-chronicle-engine, audit-monetisasi-skill,
still-war-aturan, naskah-1204, engine-assembler-full, engine-parallel-render-plan).
`baseline-1204` digantikan `integrasi-main` (dipertahankan hanya sebagai penunjuk riwayat).
Perbaikan dikerjakan di cabang turunan `integrasi-main` (mis. `perbaikan-p0-1204`), bukan di main.
Aturan: push hanya ke branch terpisah, fetch + rebase sebelum push.
Skill lama `skills/atlas-chronicle-engine` tetap berdampingan dengan `atlas-chronicle-engine-muse` sampai Skipper memutuskan.

## Dilindungi, jangan disentuh
- `main` : keputusan Skipper terpisah (merge). `integrasi-main` sudah memuat riwayat main, jadi bisa fast-forward.
- `claude/map-collage-events` : 19 commit unik, tidak dipakai kerja ini.
- `muse-render-penuh`, `engine-war-handoff` : dipakai Muse (M11/M14); dihapus sesudah M14 selesai.

## Tag arsip (permanen)
`arsip/<nama>` menunjuk ujung branch terakhir sebelum dihapus. Pulihkan: `git branch <nama> arsip/<nama>`.
Tag lama: `engine-prolog-v1`.

## Status branch lain
Lihat bagian "Riwayat penghapusan" di bawah (diisi tiap kali branch dihapus).
