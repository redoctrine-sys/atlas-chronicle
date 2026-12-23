# Set review peta 1204 — v16 (lapisan simbol tinta)

> **BUKAN acuan terkunci.** Dipertahankan untuk metode/atribusi/modul simbol.
> Acuan terkunci: region+tactical `../map-regen-1204-v17/`, war `../map-regen-1204-v18-hybrid/`.

File: `region_1204.jpg`, `tactical_1204.jpg`, `war_1204.jpg`, `sheet-1204.jpg`; war beranimasi:
`war_static_base.png` (dasar statis, dirender sekali), `war_animation.json` (path/beat/sudut per peleton,
panah progress 0→1, X, bendera HQ), `war_keyframe_1..3_*.png`, `war_test_6s.mp4` (6 s, 30 fps, FFmpeg,
deterministik: dua encode = md5 sama). `tactical_arrow_path.json` = path panah taktis (bisa tumbuh).
Peta dunia v4 tidak disentuh. Set lama `referensi-terkunci` DITOLAK Skipper 2026-12-16, diarsip di `docs/arsip/review-image/referensi-v12-ditolak/`; v15 diarsip di `docs/arsip/review-image/map-regen-1204-v15/`.

## Perubahan v16
- Satu modul simbol bersama `scripts/sym16.py` (prosedural, seed tetap, tanpa aset AI). Posisi simbol dari DEM
  Terrarium (Poisson-disk, kerapatan menurut elevasi/kemiringan), keep-out mask → 0 tumpang tindih.
- Region: gunung/bukit tinta gaya acuan kerajaan (klaster puncak bergerigi, sisi gelap diarsir), wash non-aktif 0,20
  / aktif 0,55 (diukur 0,197 / 0,535; sebelumnya 0,10/0,45 → dinaikkan sesuai revisi), border aktif tipis penuh,
  non-aktif putus-putus 0,5, kontur samar 0,3, riak pantai, label kerajaan melengkung, perisai kota.
- Taktis: tanpa blok Philip dan tanpa legenda "Troops"; pohon acak (4 model, ukuran/warna acak) di area hutan,
  wash tanah diturunkan, border dipertipis, panah melengkung berlabel unit + tanggal.
- War: pohon acak model, hachure lereng, hillshade dimatikan di bawah ikon (pass-2 render), formasi peleton
  kotak-kotak kecil berjeda, panah tebal meruncing memudar di pangkal, logo kastil bulat (sisa rumah/gereja di
  bawah logo dibuang), kompas tetap.
- Semua level: laut lebih terang (241,236,225), tint tanah ×0,4 dari v15.

## Metrik (`metrics_v16.json`)
| | simbol | overlap label–label | overlap simbol–label/unit |
|---|---|---|---|
| Region | 32 klaster gunung, 193 bukit | 0 | 0 |
| Taktis | 341 pohon | 0 | 0 |
| War | 321 hachure, 89 gugus pohon, 90 batu | – | 0 piksel |
War: relief 9,1, L* 85,0 / C* 12,3 (di bawah gate lama 18–22 dan L*79 karena tint 0,4 dan hillshade mati
di bawah ikon; naikkan `gain` di `scripts/calib_war.json` kalau gate lama berlaku). Rute armada region 0 sampel
darat; jalur peleton biru 0 sampel di sungai.

## Batas data
Simbol prosedural, bukan tutupan lahan. Posisi/jalur blok, garis kepungan, jalan, dan 6/4 blok skematik
(aturan 3–8 per pihak, bukan angka pasukan bersumber). Jalur pengintai (scout) sengaja tidak dibuat: tidak ada
sumber. Batas Normandia = perkiraan dari lima departemen modern (Cliopatria 1204 menaruhnya di Angevin).
Atribusi: Terrarium (Mapzen; Copernicus EU-DEM; USGS 3DEP/GMTED2010/SRTM; NOAA ETOPO1), Cliopatria (Seshat,
CC BY 4.0), Natural Earth (public domain), font Alegreya (OFL, tidak disertakan).

## Menjalankan ulang
Env `MAP_DATA`, `MAP_TILES`, `MAP_OUT` seperti v15, lalu `python -I build_region16.py; python -I build_tactical16.py;
python -I build_war16.py` (butuh ffmpeg di PATH).
