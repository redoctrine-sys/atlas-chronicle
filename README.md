# Atlas Chronicle

Repo seri dokumenter peta-timeline **Atlas Chronicle** ("The World When …"):
engine render, data episode, dan 12 skill inti produksinya. Keputusan Skipper
2026-12-20: repo lama `redoctrine-video-skills` di-rename menjadi
`atlas-chronicle`; skill umum non-Atlas dipindah ke custom-skills Muse.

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
5. `BRANCHES.md` — peta branch (tepat 3 branch tetap; merge ke `main`
   adalah keputusan Skipper terpisah).
6. `CHECKLIST-PERBAIKAN-1204.md` — checklist perbaikan pilot 1204.

## Skill inti (12)

| Skill | Peran |
|---|---|
| [atlas-chronicle-engine](skills/atlas-chronicle-engine/) | Menjalankan engine blok 1204 dari repo saja |
| [map-timeline](skills/map-timeline/) | Episode dokumenter peta-timeline dunia |
| [map-creator](skills/map-creator/) | Peta dasar Atlas (DEM + Cliopatria + gaya terkunci) |
| [story-and-shots](skills/story-and-shots/) | Arc, beat, shot list, gerbang produksi |
| [script-forge](skills/script-forge/) | Naskah narasi terkunci siap TTS |
| [produksi-vo](skills/produksi-vo/) | Rekam VO (Helio) + gerbang G-VO |
| [pencipta-bgm-sfx](skills/pencipta-bgm-sfx/) | Musik latar + SFX |
| [nano-banana-artwork](skills/nano-banana-artwork/) | Generate still/artwork |
| [footage-finder](skills/footage-finder/) | Footage/gambar asli + verifikasi lisensi |
| [review_kontinuitas](skills/review_kontinuitas/) | Review kontinuitas |
| [video-qa](skills/video-qa/) | QA video |
| [assembly-and-delivery](skills/assembly-and-delivery/) | Perakitan akhir + delivery |

`map-collage-events` diarsipkan 2026-12-21 ke
[docs/arsip/map-collage-events/](docs/arsip/map-collage-events/) sesudah
aturan hidupnya diangkat ke story-and-shots; bukan skill inti aktif.

Skill umum yang keluar dari repo 2026-12-21 (hidup di custom-skills Muse):
redoctrine-video, render-video, video-creator, video-analyzer,
video-prompt-craft. Duplikat atlas-chronicle-engine-muse dihapus (digantikan
atlas-chronicle-engine). Semuanya dapat dipulihkan dari riwayat git.

## Aturan yang mengikat

Keputusan Skipper menang atas saran reviewer/skill lama. Setiap perbaikan
produksi disertai perbaikan engine/data + skill terkait + checklist.
Repo ini publik: video episode yang belum rilis tidak boleh di-push ke sini.
