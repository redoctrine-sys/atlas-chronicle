# Laporan render episode penuh M11 (Muse, Linux)

Basis: engine-war-handoff 59ab487 (terrain layer merged, default mati; tidak ada
config menyalakan style.terrain_layer). Prolog dirender sebelum 59ab487 masuk
(merge hanya layer medan block_engine, prolog tidak berubah); Blok 1-21 dirender
pada 59ab487 atau sesudahnya.

Aset: ep_assets_manifest.sha256 cocok 533/533 (hilang 0, beda 0).
B20-07 di assets Blok 20 = versi repo still-blok20,
sha256 70a53aa30e38cbe1c4e201b2b633ff11b290bf0812ffd8a79306b5db845a7ff0
(bukan duplikat pack).

Render: prolog + Blok 1-21 silent per blok, satu proses berat per waktu,
--cache tes-war-ed18-cache. Blok 2 sempat gagal tile cache rusak
(terrarium 7/90/38.png), diunduh ulang via curl lalu lolos. Blok 14 tile
Asia Timur diprefetch curl (9/374/171 dst). Tiga kali VM restart memutus
render; skrip resume melewati blok selesai.

Rakit: tools/assemble_full_episode.py (generalisasi assemble_episode yang hanya
prolog+Blok 1): VO 347, SFX 446, BGM 17 span episode_audio_1204_full.json,
kartu credit 3 halaman 40,0 dtk, credits.py gate --final PASS,
description_credits.txt dibuat. Mix per segmen lalu loudnorm dua-pass sekali.
Mux re-encode pertama gagal di tengah karena kuota disk workspace penuh
(asset tree per blok 22 x ~300 MB); asset tree hasil build + wav segmen +
mp4 tak selesai dihapus (semua bisa dibuat ulang; video silent, laporan,
mix.wav, credit dipertahankan), lalu video digabung stream-copy via MPEG-TS
tanpa re-encode.

Hasil: atlas-1204-episode-penuh.mp4 di ~/workspace/your_files/
(tidak di git, repo publik).
- Durasi 3591,767 dtk (59:51,8), 1280x720, 30 fps, h264 + aac 48 kHz
- Ukuran 623.256.544 byte
- sha256 5f3031c278f1a6c40d582aae58bbaac97e2d01df4231ee08f4c5e14b9dcf1d42
- Terukur: -16,1 LUFS, LRA 4,0 LU, true peak -1,5 dBFS
- Durasi video 3591,767 dtk = audio 3591,767 dtk
- QA loudness/TP/A-V PASS terhadap target -16 +-0,5 LUFS, TP <= -1,0

Belum: vonis mata/telinga Skipper, review Code (C9b), cek frame hitam semua
sambungan, G-HUMAN BGM draft.
