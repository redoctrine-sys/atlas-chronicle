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


## Branch yang masih ada (2026-12-18, 15 head)
- Kerja: `integrasi-main` (utama), `perbaikan-p0-1204` (turunan, bila sudah di-push)
- Dilindungi: `main`, `claude/map-collage-events`
- Dipakai Muse sampai M14 selesai: `muse-render-penuh`, `engine-war-handoff`
- Kandidat final engine (tetap bisa dirender): `engine-medan-gate`; penunjuk riwayat: `baseline-1204`, `code-work-20261218`
- Sudah digabung ke integrasi-main, belum diputuskan dihapus: `atlas-chronicle-engine`, `audit-monetisasi-skill`, `still-war-aturan`, `naskah-1204`, `engine-assembler-full`, `engine-parallel-render-plan`, `still-rules-universal`

## Riwayat penghapusan (disetujui Skipper, 2026-12-18)
20 branch dihapus; tiap ujungnya aman di tag `arsip/<nama>` (21 tag arsip termasuk engine-war-handoff yang belum dihapus).
Terserap penuh (commit ada di integrasi-main): engine-war, engine-gatefix, engine-duchy-border, engine-prolog-config,
engine-simbol-venice, engine-laut-pohon, engine-simbol-h, engine-medan-hook, still-war-blok, muse-config-blok,
muse-credits-manifest, muse-still-hilang, muse-engine-ram, muse-fix-kecil, muse-engine-skill-handoff, muse-layer-medan.
Terserap isi (dibandingkan per file; versi lama ada di riwayat, tidak ada isi yang hilang):
muse-engine-skill, muse-engine-skill-war-ed18, data-medan-war (6 file, semua diganti versi lebih baru Muse),
merge-prep (767 file: 727 identik, 38 versi lebih lama; 2 file skill berbeda pilihan merge tetapi semua barisnya ada di integrasi-main).
Pulihkan: `git branch <nama> arsip/<nama>`.
