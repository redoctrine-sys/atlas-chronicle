# Redoctrine Video Skills

> **Titik kerja saat ini:** branch `baseline-1204` (engine atlas-chronicle-1204 + dokumen kerja). Lihat [BRANCHES.md](BRANCHES.md) untuk peta branch dan status. `main` hanya memuat `skills/`.


Koleksi 16 skill produksi video end to end — dari analisis niche/referensi
sampai naskah, template, produksi, dan QC — tanpa improvisasi antar tahap.

Pintu masuk: **`skills/redoctrine-video/`** (orchestrator). Ia mengatur
urutan pipeline yang terkunci, kontrak handoff antar tahap, katalog gerbang,
limit controlling sebelum delegasi, serta doktrin konsistensi dan QC v1.
Mulai dari sana; jangan menjalankan satu skill lepas tanpa mengikuti
tahap dan gerbang yang ditunjuk orchestrator.

## Urutan pipeline (terkunci)

1. Analisis video — niche dulu, lalu referensi, lalu bedah referensi.
2. Script & dialog dari niche.
3. Template dipilih SESUDAH script.
4. Pilihan tool diatur LIMIT + KONSISTENSI (1 tool multi-account,
   1 tool 1 account, atau hybrid di tingkat slate — tidak pernah dua
   model video dalam satu film).

## Skill

| Skill | Versi | Peran |
|---|---|---|
| [redoctrine-video](skills/redoctrine-video/) | 0.1.0 | **Orchestrator** — penghubung end-to-end semua skill di bawah |
| [map-timeline](skills/map-timeline/) | 0.1.0 | Episode dokumenter peta-timeline dunia (satu tahun jangkar + rentang) |
| [map-collage-events](skills/map-collage-events/) | 0.2.0 | Lapisan event kolase map-timeline (mode panel/kolase, kartu kiri atas, rel V4, zoom out dunia, keluarga cerita + anchor + phase bar) + mesin render |
| [script-forge](skills/script-forge/) | 2.3.2 | Membentuk naskah terkunci (naskah bersih untuk TTS) |
| [story-and-shots](skills/story-and-shots/) | — | Perencanaan shot: beat, shot list, storyboard, gerbang produksi |
| [video-prompt-craft](skills/video-prompt-craft/) | — | Meracik prompt video/still |
| [produksi-vo](skills/produksi-vo/) | 0.2.0 | Rekam VO (Helio), manifest + gerbang G-VO |
| [pencipta-bgm-sfx](skills/pencipta-bgm-sfx/) | — | Memilih dan membuktikan musik latar + SFX |
| [footage-finder](skills/footage-finder/) | — | Mencari footage/gambar asli + gerbang G-FOOTAGE, verifikasi lisensi |
| [nano-banana-artwork](skills/nano-banana-artwork/) | — | Generate artwork/still konsisten |
| [video-creator](skills/video-creator/) | — | Merakit video dari naskah + aset + suara; QC mesin G-AUTO |
| [assembly-and-delivery](skills/assembly-and-delivery/) | — | Perakitan akhir + delivery (loudness, subtitle, ekspor) |
| [render-video](skills/render-video/) | — | Engine render programatik (chunk, frame deterministik) |
| [video-analyzer](skills/video-analyzer/) | 3.9.1 | Membedah video acuan + QC v1 (lapis analyzer) |
| [video-qa](skills/video-qa/) | — | QC teknis berkas final (lapis QA) |
| [review_kontinuitas](skills/review_kontinuitas/) | — | QC kewajaran isi frame (lapis kontinuitas) |

Tanda "—" berarti skill itu belum membawa berkas `VERSION`.

## Cara pakai

Clone repo ini, lalu muat skill yang dibutuhkan dari `skills/<nama>/`
(masing-masing membawa `SKILL.md` sebagai inti, plus `references/`
dan `scripts/` bila ada). Untuk produksi video penuh, ikuti
`skills/redoctrine-video/SKILL.md` dari tahap 0 sampai G5.

## Status

- `redoctrine-video` v0.1.0 — belum pernah menjalankan satu produksi pun.
- `map-collage-events` v0.2.0 (DRAFT) — disetujui Skipper 2026-12-09 dari mockup + tes animasi 27 dtk; K10–K13 (keluarga cerita, anchor, phase bar + pelacak keluarga) dari mockup putaran 3–4; belum dipakai dengan VO.
- `map-timeline` v0.1.0 (DRAFT) — pilot "The World When Constantinople
  Fell (1198–1210)" sedang dibangun dengan skill ini.
- Repo tunggal per skill yang terbit lebih dulu (`map-timeline`,
  `script-forge`, `story-and-shots`, `video-analyzer`, `video-creator`,
  `footage-finder`) dibiarkan apa adanya; monorepo ini adalah rumah
  kanonis koleksi ini ke depannya.

## Lisensi

Proprietary — lihat [LICENSE](LICENSE).
