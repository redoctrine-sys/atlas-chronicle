# Peta branch (diperbarui 2026-12-18)

## Titik kerja tunggal: `baseline-1204`
Berisi engine final (`engine-medan-gate`), perakit episode penuh + laporan M11 (`muse-render-penuh`),
serta WORKPLAN, review frame pass 1/2, dan konsultasi engine (`code-work-20261218`).
Semua perbaikan berikutnya dibuat di cabang turunan `baseline-1204` (bukan main, bukan `claude/map-collage-events`).
Aturan: push hanya ke branch terpisah, fetch + rebase sebelum push.

## Dilindungi, jangan disentuh
- `main` : hanya `skills/` (16 Des). Penggabungan ke main = keputusan Ridho.
- `claude/map-collage-events` : 19 commit unik, tidak dipakai kerja ini.
- `muse-render-penuh`, `engine-war-handoff` : dipakai Muse (M11/M14), tetap sampai Muse selesai.

## Sudah terserap ke baseline-1204 (tag arsip `arsip/<nama>` menunjuk ujungnya; branch BELUM dihapus)
engine-war, engine-gatefix, engine-duchy-border, engine-prolog-config, engine-simbol-venice, engine-laut-pohon,
engine-simbol-h, engine-medan-hook, still-war-blok, muse-config-blok, muse-credits-manifest, muse-still-hilang,
muse-engine-ram, muse-fix-kecil, muse-engine-skill-handoff, muse-layer-medan, engine-war-handoff.
Penghapusan branch menunggu persetujuan Ridho.

## Punya commit unik, perlu diputuskan sebelum arsip/hapus
| Branch | Commit unik | Isi |
|---|---|---|
| engine-parallel-render-plan | 1 | rencana render paralel (dokumen) |
| naskah-1204 | 1 | naskah terkunci v3.19.11 |
| data-medan-war | 1 | data medan war per blok |
| engine-assembler-full | 2 | perbaikan perakit episode + BGM di credits |
| audit-monetisasi-skill | 5 | audit skill monetisasi |
| still-war-aturan | 6 | aturan still war |
| muse-engine-skill | 6 | skill engine Muse |
| muse-engine-skill-war-ed18 | 7 | skill engine war ed18 |
| atlas-chronicle-engine | 5 | engine awal |
| merge-prep | 16 | persiapan merge lama |
| still-rules-universal | (sama dengan main) | aturan still universal |

## Tag
- `engine-prolog-v1` (lama), `arsip/*` (arsip pointer, dibuat 2026-12-18).

## Catatan ukuran
Pack git ±800 MB karena `paket-produksi-1204/*.rar` (17 bagian) dan `peta/cliopatria.geojson.zip` ter-commit.
Memindahkan ke LFS/Releases dan menulis ulang riwayat menunggu keputusan Ridho.
