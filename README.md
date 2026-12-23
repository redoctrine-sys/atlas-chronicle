# Atlas Chronicle

Repo seri dokumenter peta-timeline **Atlas Chronicle** ("The World When …"):
engine render, data episode, 10 skill inti produksinya, dan 1 skill
pendukung (footage-finder, diturunkan dari inti 2026-12-21). Keputusan Skipper
2026-12-20: repo lama `redoctrine-video-skills` di-rename menjadi
`atlas-chronicle`; skill umum non-Atlas dipindah ke custom-skills Muse.

## Mulai dari sini — mana yang hidup, arsip, di luar repo

Pemisahan vonis Skipper 2026-12-23 (rencana Opus): permukaan aktif hanya
yang dipakai produksi episode berjalan; arsip satu rumah; bahan episode 1
keluar repo. Pengguna berikutnya: baca tabel ini dulu.

| Keadaan | Isi |
|---|---|
| **HIDUP** | `skills/` (10 inti + footage-finder), `tools/`, `engines/atlas-chronicle-1258/` (episode berjalan Baghdad), engine bersama di `engines/atlas-chronicle-1204/engine-block/` (nama 1204 warisan, dipakai ep2 — lihat `engines/atlas-chronicle-1204/ENGINE-HIDUP-BUKAN-EP1.md`), `engines/thumbnail-engine/`, `engines/ship-v4-terkunci/`, `peta/` basis, `review-image/` acuan terkunci v17/v18/ep2, `docs/` dokumen aktif |
| **ARSIP** | `arsip/` satu rumah: `arsip/docs/` (dokumen lama + PARALEL-MUSE), `arsip/review-image-v16/`, `arsip/collage-20261223/`, `arsip/kode-1204/` (kode legacy ep1). Hanya untuk dibaca; config/gate aktif tidak boleh merujuk ke sini |
| **DI LUAR REPO** | Bahan episode 1 (still, config blok02–21, naskah, data-medan-war, ikon, frame acuan Windows) di cadangan `~/workspace/cadangan/cadangan-ep1-1204-20261223/` dengan `MANIFEST.sha256`, dipindah dari `main` `ffe5280` |

Blok 1 ep1 yang tetap di repo (`configs/blok01.json`, `shot_plan.json`,
`data-shot/`, manifest pack, `engine-block/acuan-regresi/ref-block01/`)
adalah **fixture regresi engine saja**, bukan bahan episode 2. Render
episode 2 selalu `--assets <root ep2>`; root aset default folder 1204
tidak boleh dipakai untuk ep2. Urutan baca: README ini →
`skills/atlas-chronicle-engine/SKILL.md` →
`docs/KEPUTUSAN-DAN-PERTIMBANGAN.md` →
`engines/atlas-chronicle-1258/episode-1258.yaml`.

**Mulai dari sini:**
1. `docs/KEPUTUSAN-DAN-PERTIMBANGAN.md` — keputusan, alasan, vonis Skipper,
   cara merender ulang identik, dan celah serah terima.
2. `docs/CHECKLIST-DOKUMEN-PAKET.md` — paket per episode: mana yang
   wajib ada, mana yang perlu dicari/dibuat baru, cara mencari dan
   mengolahnya.
3. `docs/CHECKLIST-UPLOAD.md` — checklist upload general semua episode
   (judul, thumbnail, deskripsi, Unlisted, label sintetis, publikasi).
4. `docs/CHECKLIST-SERAH-TERIMA.md` — apa saja yang harus diserahkan ke
   agent berikutnya.
Repo tepat 1 branch `main` di remote sejak perapian vonis Skipper
2026-12-23 (`BRANCHES.md` dan checklist perbaikan pilot 1204 yang
sudah selesai dihapus pada tanggal yang sama atas perintah Skipper).

## Urutan tahap produksi episode

script-forge (naskah) → story-and-shots (arc/shot plan/still) →
map-creator + map-timeline (peta) → produksi-vo + pencipta-bgm-sfx →
review_kontinuitas (sebelum render final) → atlas-chronicle-engine
(render blok, gate preflight) → assembly-and-delivery (rakit) →
video-qa (sesudah rakit) → docs/CHECKLIST-UPLOAD.md.
footage-finder hanya bila episode memakai footage/still asli.

Perintah cek dasar dari akar repo:
`python3 tools/cek_skill_kanonik.py` dan gate episode di
`engines/atlas-chronicle-1204/engine-block/tools/` (preflight/test_gate_ep2);
detail render/QC di skill atlas-chronicle-engine.

## Skill inti (10)

| Skill | Peran |
|---|---|
| [atlas-chronicle-engine](skills/atlas-chronicle-engine/) | Menjalankan engine blok 1204 dari repo saja |
| [map-timeline](skills/map-timeline/) | Episode dokumenter peta-timeline dunia |
| [map-creator](skills/map-creator/) | Peta dasar Atlas (DEM + Cliopatria + gaya terkunci) |
| [story-and-shots](skills/story-and-shots/) | Arc, beat, shot list, gerbang produksi |
| [script-forge](skills/script-forge/) | Naskah narasi terkunci siap TTS |
| [produksi-vo](skills/produksi-vo/) | Rekam VO (Helio) + gerbang G-VO |
| [pencipta-bgm-sfx](skills/pencipta-bgm-sfx/) | Musik latar + SFX |
| [review_kontinuitas](skills/review_kontinuitas/) | Kontinuitas antar-shot/antar-blok sebelum render final: cerita, wash/label, cek masa, still, transisi |
| [video-qa](skills/video-qa/) | QA hasil akhir sesudah render/rakit: frame QC, loudness, subtitle, sambungan, gate credits, klaim layar vs VO |
| [assembly-and-delivery](skills/assembly-and-delivery/) | Perakitan akhir + delivery |

## Skill pendukung (1)

| Skill | Peran |
|---|---|
| [footage-finder](skills/footage-finder/) | Penjaga lisensi + cek masa gambar asli/footage. Footage tidak wajib di format Atlas dan pencarian footage jarang (episode 1 hampir semua still generatif), jadi bukan inti; naik lagi jadi inti bila episode memakai footage/still asli sebagai bahan utama. Tetap di repo, rumah kanonik sama, symlink custom-skills sama. |

`map-collage-events` diarsipkan 2026-12-21 ke
[arsip/docs/map-collage-events/](arsip/docs/map-collage-events/) sesudah
aturan hidupnya diangkat ke story-and-shots; bukan skill inti aktif.

Skill umum yang keluar dari repo 2026-12-21 (hidup di custom-skills Muse):
redoctrine-video, render-video, video-creator, video-analyzer,
video-prompt-craft. Duplikat atlas-chronicle-engine-muse dihapus (digantikan
atlas-chronicle-engine). Semuanya dapat dipulihkan dari riwayat git.

## Aturan yang mengikat

Keputusan Skipper menang atas saran reviewer/skill lama. Setiap perbaikan
produksi disertai perbaikan engine/data + skill terkait + checklist.
Repo ini publik: video episode yang belum rilis tidak boleh di-push ke sini.
Dua mp4 lama (`prolog-final-r5.mp4`, `war_test_6s.mp4` v16) dikeluarkan
dari tracking branch aktif 2026-12-21; riwayat git masih memuatnya —
tulis-ulang riwayat hanya sesudah pilot terbit atas perintah Skipper.
