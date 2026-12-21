# Serah terima engine: Code -> Muse (2026-12-18)

Perintah Skipper: sesudah perbaikan landscape selesai, Muse mengerjakan engine, dan contact sheet full per 6 detik juga Muse. Mulai dari sini Code tidak mengubah engine.

## 1. Branch dan hash
| Branch | Hash saat serah terima | Isi |
|---|---|---|
| `perbaikan-p0-1204` | lihat commit teratas branch (pesan "serah terima") | semua kerja engine Code |
| `serah-terima-lokal-20261218` | `463bc20` | patch war yang belum di-commit, `terrain_background.py`, indeks |
| `backup-local-rebased-20261218` | `790a741` | 4 commit medan war M5 (dulu hanya lokal) |
Commit penting di `perbaikan-p0-1204`: `5b506b8` sketsa, `ab54b8b` selingan 37, `846d00f` still pengganti + `LANDSCAPE=sketch`, `daec5d3`/`dcb4231`/`6e7190f` hutan, `4589659` TERKUNCI gunung+pohon, `3527a6c` opacity + medan war + label_box, `132c65a`/`e7a2149` region tanpa pohon + rute Ani + audit rute, `dbafe23` rail header.
Jangan push ke `main` atau `claude/map-collage-events`. Fetch + rebase sebelum push.

## 2. File engine dan data yang berubah (di `engines/atlas-chronicle-1204/`)
- `engine-block/block_engine.py`: jendela selingan + gate, `SHEET_FRACS`, badge AI, `_DENY_BOX` (label_box), rail header (rentang blok + subjudul Babak), trees_on tactical mati saat landscape.
- `engine-block/landscape.py`, `landscape_sketch.py`: layer landscape (gaya sketsa TERKUNCI), medan war (tebing, rawa), region tanpa pohon.
- `engine-block/data/`: `selingan.json`, `label-deny-list.json` (+Zengid `label_box`), `babak-rail.json`, `route-direction-verified.json`.
- `engine-block/tools/`: `preflight.py`, `apply_selingan.py`, `sheet6.py`, `audit_routes.py`.
- `data-shot/blok01..21.json`: field selingan (`fullscreen_start/dur/still`), rute B4-09 dibalik.
- `skills/atlas-chronicle-engine/SKILL.md`: aturan selingan, landscape terkunci, region, war, rail, arah rute.

## 3. Aturan yang TERKUNCI (jangan diubah tanpa perintah Skipper)
- Gunung sketsa + pohon (outline 2 px alpha 0.6, fill hijau acak 0.72-1.0, ukuran 4.32*k, pola hutan sama di semua level).
- Region: gunung saja, TANPA pohon dan rumput. Tactical dan war: pohon.
- Selingan 37 per episode (21 transisi + 16 statis >=12 s), 3-4 detik, fade 0.3 s.
- Render video TETAP DITAHAN sampai Skipper bilang. Render split PC/Muse belum diputuskan.

## 4. Checklist (CHECKLIST-PERBAIKAN-1204.md, milik Muse; saya tidak mengubah centangnya)
**Sudah dikerjakan di engine + skill** (Skipper belum menilai semuanya): aturan selingan dan gate, still pengganti B15-06 dan B21-01, landscape gunung/pohon (semua level, war, region), rail header, arah panah B4-09 + alat audit arah rute, mekanisme `label_box` untuk ZENGID, deny-list ditegakkan (lunak).
**Belum dikerjakan:** wash suku B2 dan Temujin membesar, wash Mongol menelan suku, wash Byzantium sempurna, Normandia merah sesudah Jun 1204, Rum Aegean 1202 / Jin 1233, polity_override per tahun, warna Brittany/Anjou dan Jin/Song berkedip, label anakronis (LATIN/NICAEAN 1203 s.d. Apr 1204, MONGOL sebelum 1206 + flashback 1127 B15-02, BYZANTINE sesudah 1204, LOHARA di Pamir, KHWAREZMID dobel), CAIRO dobel B1-01, still menutup subjek + bercak hantu, still Innocent B21-07, tag/shield clamp + panah tanpa kepala, konsistensi tekstur/simbol zoom sama (B4-12), gate legend di engine + baris legend wash di war, deny-list jadi gate keras, peta statis kandidat fullscreen, 20 still selingan dari Muse, rawa war masih nyaris tak terlihat, semua item keputusan Skipper (tanggal 22 Des, split render, render ulang, rakit final).

## 5. Cara menjalankan
```
cd engines/atlas-chronicle-1204/engine-block
set PYTHONUTF8=1 & set PYTHONIOENCODING=utf-8
python block_engine.py configs/blokNN.json --assets <ASSET_ROOT> --out <OUT> --no-video --sheet-frames --cache <CACHE>
```
- `ONLY_SHOTS=B4-09` render satu shot saja (shot lain hitam). `SHEET_FRACS=0.1,0.5,0.9` beberapa momen per shot (default 0.62).
- `LANDSCAPE=1` nyalakan landscape (gaya sketsa default), `LANDSCAPE=sketch` paksa sketsa, `style.landscape` di config untuk render final (default MATI).
- Contact sheet per 6 detik: tambah `--stride 180`, lalu `python tools/sheet6.py <OUT> <no_blok> <ASSET_ROOT>/shot_plan.json` (halaman `lembar6s-blokNN-pK.jpg`, 20 frame/halaman). Per blok 3-6 menit per shot; jalankan sekitar 3 blok paralel (RAM bebas ~14 GB).
- Gate: `python tools/preflight.py <ASSET_ROOT> [--md out.md] [--strict]` tanpa render (selingan <=37, still ada, dll). Gate render berjalan di `block_engine.py` (landscape_gate, fullscreen_gate, sea-as-land, terrain layer). `python tools/audit_routes.py <ASSET_ROOT>` untuk arah rute.
- `ASSET_ROOT` harus berisi `peta/cliopatria.geojson` (hasil ekstrak zip), `shot_plan.json`, `still/`, `still-selingan/`, dan salinan `data-shot/*.json` terbaru.
- Cache: perubahan `block_engine.py` TIDAK masuk kunci cache (kecuali landscape.py, landscape_sketch.py, flag); hapus entri cache `blokNN_<si>_*` untuk melihat perubahan kode saja.
- Pakai path ABSOLUT; jangan pakai `&` dalam satu perintah shell latar belakang.

## 6. Belum dites
- Satu pun render penuh 347 shot dengan kode terbaru. Frame yang dilihat: B13-01, B10-09, B2-02(?), B10-02, B20-16, B8-05, B4-09, B1-02, B4-12, B1-02 (arah).
- `tools/sheet6.py` belum diuji pada render nyata.
- Aturan region-tanpa-pohon dan rail Babak hanya dilihat di 2 dan 1 frame; subjudul panjang diperkecil otomatis, belum dilihat di semua blok.
- Label ZENGID `label_box` belum dirender; kotak lon 35.5-46, lat 32.5-38.5 perlu konfirmasi Muse.
- Arah rute: 40 rute dengan ujung di pin dinilai dari narasi oleh Code (belum Muse); rute yang ujungnya tidak di pin belum dicek.
- Selingan: transisi multi-shot (kotak gelap di awal B15-06 dikira artefak single-shot, belum dibuktikan).
- Paket PC `Downloads\atlas-chronicle` tidak sinkron dengan commit terakhir (outline 2 px, kunci, sheet6).
- Normandia dan blob suku masih kasar; aturan label dobel dicek hanya di B13-01.
