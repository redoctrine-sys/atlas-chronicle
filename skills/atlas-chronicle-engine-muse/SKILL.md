---
name: atlas-chronicle-engine-muse
description: >
  Menjalankan engine Atlas Chronicle 1204 (prolog + per blok) dari repo saja untuk agent Muse,
  dengan hasil yang tidak berbeda dari Claude Code: siapkan lingkungan, rakit aset, render frame,
  jalankan --gate, bandingkan frame dengan acuan. Pakai saat diminta memproduksi atau mengulang
  prolog/blok episode map-timeline 1204. Bukan untuk mengubah gaya peta atau aturan visual:
  aturan ada di dokumen aturan dan config, bukan di skill ini.
status: draf 2026-12-17, dasar engine-war 8743a72; war Blok 10 teruji Linux+paritas, sisanya BELUM DITES
---

# atlas-chronicle-engine-muse (draf)

Engine = `engines/atlas-chronicle-1204/engine-prolog/prolog_engine.py` (prolog) dan
`engines/atlas-chronicle-1204/engine-block/block_engine.py` (per blok), dikendalikan config + data.
Skill ini hanya cara MENJALANKANNYA supaya agent Muse menghasilkan frame yang sama dengan
Claude Code. Aturan visual ada di `engines/atlas-chronicle-1204/docs/aturan-visual-per-blok-1204.md`
dan config episode `engines/atlas-chronicle-1204/episode-1204.yaml`. Jangan mengubah aturan,
config gaya, atau kode engine untuk "membuat lolos"; kalau gagal, laporkan apa adanya.

Bukti paritas (2026-12-17): Blok 1 dirender ulang di Linux (Python 3.12.3) dari commit `0cbd9a1`,
**19/19 frame identik piksel** dengan acuan Windows `ref-block01` (selisih rata-rata 0,000;
piksel berbeda >24 level 0,000%) dan `--gate` lolos seluruh shot. Hash berkas PNG boleh beda
antar-OS (encoding PNG), yang dibandingkan adalah pikselnya.

## Kunci (jangan diubah)

- Repo `redoctrine-sys/redoctrine-video-skills`, branch engine `engine-gatefix`,
  pin commit `0cbd9a1f7e14f88939c4c28ef5d7aab253719839` atau lebih baru yang diumumkan Claude Code.
  Agent yang sudah punya clone: jangan clone ulang (paket RAR membuat clone penuh sangat lambat);
  pakai `git worktree add <dir> 0cbd9a1` dari clone lokal.
- Acuan frame Blok 1: branch `claude/map-collage-events`,
  folder `review-image/engine-compare-1204/ref-block01/` (19 PNG + `MANIFEST.json`, commit `3ea1558`).
- Setiap perintah engine dengan `PYTHONUTF8=1 PYTHONHASHSEED=0` (seed label acak; tanpa itu hasil beda).

## 1. Lingkungan

- Python 3.11 atau 3.12 (3.12 terbukti di Linux; catat versi di laporan).
- `pip install -r engines/atlas-chronicle-1204/engine-block/requirements.txt`
  (numpy, Pillow 12.2.0, shapely, opencv-python 5.0.0.93, scipy — pin persis, jangan diganti versi lain).
- **Pillow dan teks (kunci paritas cross-OS):** kedua engine mengunci layout teks Pillow ke
  `layout_engine=BASIC` dan `SMCP = {}` selalu. Alasan terukur:
  - Wheel Pillow di Linux membawa libraqm dan default-nya layout RAQM; di Windows tidak ada libraqm,
    default-nya BASIC. Kerning RAQM vs BASIC beda sub-piksel, frame jadi beda antar-OS.
  - Layout BASIC menolak font features (`features=['smcp']`) bila libraqm ada — engine versi
    sebelum `0cbd9a1` crash di Linux dengan
    `KeyError: 'setting text direction, language or font features is not supported without libraqm'`.
  - Label sudah huruf besar semua, jadi `smcp` memang no-op; jangan mengaktifkan fitur font apa pun,
    jangan memasang/menghapus libraqm untuk "memperbaiki" teks. Kalau crash itu muncul, commit engine
    yang dipakai terlalu tua — naik ke `0cbd9a1` atau lebih baru, jangan tambal sendiri.
- Jaringan: render pertama mengunduh tile Terrarium (AWS Terrain Tiles, publik, tanpa kunci)
  ke `<cache>/terrarium` (cache akhir Blok 1 ±430 MB: tile + cache render). Render berikutnya
  memakai cache; cache render per shot membuat pengulangan jauh lebih cepat.
- Input bukan engine, tidak perlu di-commit lagi: paket-1204 yang sudah diekstrak dan Cliopatria
  di disk lokal, dipakai lewat path lokal. Perakit memverifikasi keduanya dan MENOLAK yang beda:
  Cliopatria harus sha256 `b099e8dd5efb1e7572b3ad59f5b69e2229fcd1688a46aaaefcb45cd99eb6d8d9`,
  berkas Blok 1 paket (5 still, 19 VO, 26 BGM/SFX) dicek sha256 terhadap
  `engine-block/data/pack_manifest_blok01.json` (exit 3 bila beda). Jangan pakai `--allow-*`.
  Salinan identik ada di repo bila perlu: `paket-produksi-1204/*.rar` (380ed20) dan
  `peta/cliopatria.geojson.zip` (b85ae90).

## 2. Rakit pohon aset

```
cd engines/atlas-chronicle-1204/engine-block
python tools/build_asset_tree.py --pack <path lokal>/paket-produksi-1204 \
  --clio <path cliopatria.geojson atau .zip> --dest <ASSETS>
```

`<ASSETS>` harus kosong. Sukses = `OK: asset tree complete` (exit 0).
Exit 2 = daftar berkas hilang; hentikan dan laporkan daftarnya. Exit 3 = isi paket beda dari manifest.

## 3. Render prolog dan per blok

Satu config per bagian episode; parameter terkunci dibaca dari config, bukan dihafal dari skill ini.

Prolog:

```
cd engines/atlas-chronicle-1204/engine-prolog
PYTHONUTF8=1 PYTHONHASHSEED=0 python prolog_engine.py configs/prolog-1204.json \
  --assets <ASSETS> --out <OUT> [--audio]
```

Tanpa `--audio` hasilnya mp4 senyap. Frame pilihan: `--frames 119,544`;
lembar kontak: `--sheet-frames`. `--legacy-compat` hanya untuk uji ekuivalensi lama, bukan produksi.

Per blok:

```
cd engines/atlas-chronicle-1204/engine-block
PYTHONUTF8=1 PYTHONHASHSEED=0 python block_engine.py configs/blokNN.json \
  --assets <ASSETS> --gate --no-video --times 3 --out <OUT> --cache <CACHE>
```

- Data per shot ada di `engines/atlas-chronicle-1204/data-shot/blokNN.json`
  (cam, polity aktif/redup, pin, perisai, rute, hatch, kartu, legenda, caption still).
  Blok baru = tulis data-shot + config blok itu (salin config Blok 1, ganti nomor, tahun snapshot
  Cliopatria, rail, kota/pihak); engine tidak berubah.
- `--times 3` menulis frame sampel `fNNNNN.png` (satu-dua per shot) + `engine_report.json` ke `<OUT>`.
- Render dingin satu blok (cache kosong) makan puluhan menit sampai ±1 jam; dengan cache peta
  tersimpan, Blok 1 selesai ±2 menit. Laporkan waktu render apa adanya.

**`--gate` BUKAN render video (teruji 2026-12-17, pratinjau prolog+Blok 1).**
`--gate` hanya memprobe satu frame settled per shot: keluaran mp4-nya berkas kecil
bukan video blok. Sesudah `GATES PASS`, render ULANG blok yang sama tanpa `--gate`
(dan tanpa `--no-video`/`--times`) untuk menulis `<blok>-silent.mp4` penuh:

```
PYTHONUTF8=1 PYTHONHASHSEED=0 python block_engine.py configs/blokNN.json \
  --assets <ASSETS> --out <OUT> --cache <CACHE>
```

Cache peta per shot dipakai ulang pada render ulang ini, jadi jauh lebih cepat dari
render dingin (Blok 1: gate dingin ±11 menit, render ulang dari cache ±13 menit
termasuk encode 4.813 frame di Linux ini; angka mesin lain bisa beda).

**Render terputus (teruji):** bila proses mati di tengah encode, mp4 tertinggal
tanpa moov atom (`ffprobe`: "moov atom not found") dan tidak bisa diputar/dirakit.
Jangan menambal berkasnya; ulangi perintah render yang sama — cache peta membuat
pengulangan hanya mengulang encode frame, bukan membangun peta lagi.

### Urutan lengkap video pratinjau prolog + satu blok (TERUJI 2026-12-17)

Dari `engine-war` `4c3a535`, hasil: video 294,0 dtk, −16,2 LUFS, TP −1,7 dBTP,
perakit `QA PASS`.

1. Rakit aset dengan prolog:
   `tools/build_asset_tree.py --pack <paket> --clio <cliopatria> --dest <ASSETS> --block 1 --with-prolog`
2. Render blok dengan gate: perintah `--gate --no-video --times 3` di atas;
   wajib `GATES PASS` sebelum lanjut.
3. Render ulang blok tanpa `--gate` (perintah di atas) → `blok01-silent.mp4`
   + `engine_report.json` (berisi `audio_events` untuk perakit).
4. Render prolog dengan audio:
   `cd ../engine-prolog && PYTHONUTF8=1 PYTHONHASHSEED=0 python prolog_engine.py configs/prolog-1204.json --assets <ASSETS> --out <PROLOG_OUT> --audio`
   → `prolog-silent.mp4` + `sfx_events.json` (±7,5 menit di Linux ini).
5. Rakit satu video:
   `tools/assemble_episode.py --assets <ASSETS> --prolog-video <PROLOG_OUT>/prolog-silent.mp4 --block-video <OUT>/blok01-silent.mp4 --prolog-sfx <PROLOG_OUT>/sfx_events.json --block-report <OUT>/engine_report.json --out <RAKIT>`
   → `prolog-blok01-final.mp4`; sukses = `QA PASS` (loudness target −16 LUFS,
   true peak, durasi audio = video, tanpa frame hitam di sambungan).

Belum teruji dari urutan ini: blok selain Blok 1, gabung lebih dari satu blok
(perakit saat ini prolog + satu blok), dan paritas piksel video penuh antar-OS
(yang terbukti baru frame Blok 1 dan gate Blok 10 di Linux).

## 4. Gate dan pembanding frame

- `--gate` pada perintah render blok: sukses = baris `GATES PASS` (exit 0).
  `GATES FAIL` mencetak tiap pelanggaran per shot (still menimpa event, perisai kosong,
  panah non-perjalanan, label jauh dari pin, wash polity non-event di shot region, dst.), exit 2.
  Laporkan shot yang gagal beserta pelanggarannya; jangan menyetel ambang atau mengubah data
  supaya lolos tanpa perintah.
- Bandingkan frame keluaran dengan acuan:

```
python tools/compare_frames.py <ref-block01 dir> <OUT>
```

  Sukses = `RESULT PASS` (selisih rata-rata ≤0,5 dan piksel berbeda >24 level ≤0,2% per frame).
  Sejak `0cbd9a1` hasil yang diharapkan di OS mana pun adalah **0,000 / 0,000% di semua frame**;
  selisih bukan nol berarti ada yang beda (commit, config, aset, atau lingkungan) — laporkan
  per frame berapa bedanya, jangan ditutupi dengan `--shift-tol`. Opsi `--shift-tol 2` hanya
  alat diagnosis lama untuk selisih antialias; bila dipakai, laporkan kedua hasil apa adanya.
- Acuan baru ditetapkan Claude Code, bukan agent produksi.

## 5. Parameter terkunci (ringkasan; sumber kebenaran tetap config)

- Still panel **560x315** (config `panel.w/h`, min 440x248); posisi dinamis per shot dari slot
  yang tidak menimpa event, ukuran tidak berubah-ubah di luar aturan slot itu.
- Gaya peta per level: **region + tactical mengikuti v17**
  (`review-image/map-regen-1204-v17/region_1204.jpg`, `tactical_1204.jpg` di
  `claude/map-collage-events`); region tanpa simbol medan, wash 0,20 non-aktif / 0,55 aktif;
  world = aset v4 terkunci tanpa DEM. DEM region/tactical = Terrarium saja.
- Level dari lebar pandang: region ≥1500 km, tactical 150–1499 km, war <150 km.
- Legenda di rail kanan di bawah daftar timeline; kompas dipakai (kanan atas area peta).
- Panah hanya untuk perjalanan/pergerakan (`movement: true`); bukan di world map.
- Hatch hanya tanah sengketa; wash vassal sewarna lebih pucat; warna label mengikuti wash wilayah.
- Audio: total −16 LUFS ±0,5, true peak ≤−1,0 dBTP, satu gain per episode (bukan per blok);
  subtitle wajib, maks 2 baris.
- Fullscreen 6–10 detik; kuota event besar 12/episode terpisah dari jeda fase;
  selama war map sampai kontak tidak ada fullscreen/still (lihat bagian war di bawah).

## 6. War map — dasar engine-war 8743a72; Blok 10 TERUJI, sisanya BELUM DITES

> Status 2026-12-17: kelima blok perang (8, 10, 11, 19, 20) **PASS gate dengan
> still asli** di Windows (dinyatakan Claude Code, `engine-war` `0904eee`;
> B8/B20 memakai data resmi `7a4a40b`). Blok 10 juga **teruji di Linux**:
> render `--gate --times 3` dari `28ba60f` GATES PASS dan 18/18 frame identik
> piksel dengan acuan Windows (lihat cek paritas di bawah). Yang masih
> **BELUM DITES**: render Linux Blok 8/11/19/20, animasi pasukan dengan data
> resmi `071fed4`, cadangan `shot_year` untuk "TODAY"/"12th c." di B13/B17,
> dan dua perbaikan Code yang belum di-push (blok animasi ikut drift peta;
> panah pudar 3,2–3,7 dtk) — bagian yang bergantung pada itu ditandai
> **menunggu push Code**. Data resmi = `data-shot/` di branch data Kowalski.

### Cara kerja drawer (dari kode)

- Tidak ada perintah war terpisah. Shot menjadi war dari lebar pandang
  (`shot_level`: lebar <150 km = war, atau `level: "war"` di data) dan `block_engine.py`
  memanggil `mapstyle.war_v18.render_war(...)` untuk shot itu, digerakkan blok `war`
  di data-shot. Engine menambahkan di luar drawer: kartu tanggal, legenda, skala, frame,
  kompas, pin/tag, perisai, panah pergerakan.
- Skema `shot['war']` yang dibaca drawer (panjang km, sudut derajat, 0 = timur):
  `site {lon,lat}` (pusat + ikon kastil; tanpa site = shot war terrain-saja),
  `rivers` (nama sungai Natural Earth; kosong = semua sungai yang melintasi frame),
  `towns [{lon,lat,houses,church}]`, `bridge {lon,lat,fort}`,
  `sides {id:{fill,edge}}`, `blocks` pasukan, `arcs` garis kepungan
  `[{r_km,from,to,side,dash,gap,w,label}]`, `labels [{text,dx_km,dy_km,size,...}]`
  relatif ke site. Blok pasukan dua skema diterima: ring lama
  `{side,ring_km,deg,len_km,thick_km,cols,rows}` dan skema absolut data Muse
  `{side,lon,lat,angle_deg,len_km,thick_km,ring_km,...}` (`ring_km > 0` = ring garnisun
  mengelilingi site; ea58d8b: ring tidak menimpa ikon kastil, label bergeser bebas
  dengan leader line).
- Gaya: basis DEM Terrarium beige relief dilemahkan (`mapstyle/calib_war.json`),
  tanpa wash wilayah, batas sepia putus-putus, sungai valley-snapped, simbol tinta
  (bukit/gunung, hachure, stipple, rumpun pohon, rumah/gereja), blok pasukan grid
  kotak kecil, label halo. Acuan gaya v18-hybrid
  `review-image/map-regen-1204-v18-hybrid/war_hybrid_still.png`.
- 22 shot war di lima pertempuran: Konstantinopel 1204 (B8-05–B8-10),
  Gaillard (B10-02–B10-05), Adrianople (B11-07–B11-13), Muret (B19-12–B19-14),
  Bouvines (B20-16–B20-17); posisi persis skematis (`schematic: true`).
- Aturan terkunci Skipper: tanpa fullscreen/still dari tahap pertama sampai kontak,
  fullscreen hanya akibat sesudah kontak; data sheet perang maks 1 per pertempuran,
  angka hanya dari naskah; 1 blok = 1 kompi, perisai+nama pemimpin dekat formasi,
  tanda kontak X, hanya jalan/sungai/hutan/rawa bersumber.

### Perintah render blok berisi war (belum dites di Linux)

Sama dengan perintah blok biasa, tetapi dari branch drawer, bukan `engine-gatefix`:

```
git worktree add <dir> ea58d8b   # branch engine-duchy-border
cd <dir>/engines/atlas-chronicle-1204/engine-block
PYTHONUTF8=1 PYTHONHASHSEED=0 python block_engine.py configs/blokNN.json \
  --assets <ASSETS> --gate --no-video --times 3 --out <OUT> --cache <CACHE>
```

- `--gate` memprobe satu frame settled per shot dan menjalankan gate di bawah;
  render penuh menolak mulai bila gate gagal (help `--gate` di kode). Exit 2 = FAIL.
- Cache render per shot ikut meng-hash isi `mapstyle/war_v18.py` untuk shot war,
  jadi perubahan drawer otomatis membatalkan cache shot war lama.
- Tile Terrarium zoom war lebih dalam dari region/tactical; kebutuhan cache dan
  waktu render dingin blok war belum diukur di Linux — catat saat tes pertama.

### Daftar cek gate yang sebenarnya (dibaca dari `run_gates()` di ea58d8b)

Ambang default config `gates_qa`: `label_pin_max_px=60`, `label_moved_max_px=130`,
`pin_still_min_px=60`, `edge_aa_min=0,8`, `density_ratio_min=1,5`.
Pelanggaran yang membuat `GATES FAIL` (exit 2), berlaku juga untuk shot war:

1. Still menimpa event/pin: `still overlaps event/pin by N px` (overlap > 0).
2. Pin terlalu dekat still: jarak pin ke still < 60 px.
3. Panah tanpa pergerakan: shot punya `route`/`routes` tapi `movement` tidak true
   (bila `style.arrow_rule.only_movement` aktif) — inilah yang menggagalkan
   Blok 8/11/19/20 pada rerun pertama.
4. Wash polity non-event di shot **region** saja (tactical/war tidak kena aturan ini).
5. Label cerita hilang (terpotong/tertutup) bila `label_visibility_rule` aktif dan
   `gate: fail`; selain itu hanya peringatan `LABEL-RULE WARNING`.
6. Perisai kosong: config tanpa `style.shield.fallback_charge`, atau perisai kota
   tanpa emblem tercatat saat render (`shield_blank`).
7. Legenda rail tanpa simbol bila `legend_in_rail` aktif tapi
   `legend.symbols.enabled` mati.
8. Label jauh dari pin: >60 px (tidak digeser) atau >130 px (digeser);
   label digeser tanpa leader line juga gagal.
9. Basis bukan Terrarium; densitas DEM < x1,5; edge anti-alias < 0,8 (tangga piksel).

Yang **tidak** diperiksa gate saat ini (jangan diklaim diperiksa): blok pasukan
keluar frame, label war yang di-drop drawer (`dropped` dicatat di gate-region json
tapi hanya label cerita di butir 5 yang bisa menggagalkan), still/fullscreen sebelum
kontak, dan kebenaran posisi pasukan. Itu tetap vonis mata Skipper.

### Config blok perang + snapshot_year (dari engine-war 28ba60f/0904eee)

- Config resmi: `engine-block/configs/blok08.json`, `blok10.json`, `blok11.json`,
  `blok19.json`, `blok20.json`. Render seperti blok lain:
  `block_engine.py configs/blokNN.json --assets <ASSETS> --gate --no-video --times 3 --out <OUT> --cache <CACHE>`.
- `snapshot_year` dipin **per blok** di config: Blok 8 = 1204, Blok 10 = 1204,
  Blok 11 = 1205, Blok 19 = 1213, Blok 20 = 1214. Jangan mencabut pin tanpa
  fallback: `shot_year()` mencari angka 4 digit di tahun layar; B13-15 "TODAY"
  dan B17-08 "12th c." akan crash. Cadangan untuk dua shot itu sudah ditambah
  Code di `0904eee` tapi **belum dites** di B13/B17.
- Still asli wajib: gate dengan still placeholder tidak memvonis slot still.
  Still Blok 8/11/19/20 di `engine-block/still-blokNN/` + manifest sha256
  (`25e7494`); Blok 10 di `still-blok10/` (`c53fb21`).
- **Tata letak still resmi (teruji Linux 2026-12-17, `ed18a21`):**
  `still_dir="still-blokNN"` di config dihitung relatif ke **root assets**
  (`BASE=args.assets`), sedangkan folder sumber di git ada di
  `engine-block/still-blokNN/`. Di `ed18a21` apa adanya, `build_asset_tree.py
  --block 20` hanya menghasilkan `assets/still/` (berisi B20-19.png) tanpa
  `assets/still-blok20/`, dan engine berhenti exit 1 dalam ±4 dtk:
  `B20-20: still_from B20-19 but no still file in still-blok20` — jadi
  symlink manual `assets/still-blok20 -> engine-block/still-blok20` masih
  perlu di commit itu. Perbaikan di branch `muse-fix-kecil` (`149d0ff`):
  `build_asset_tree.py` menyalin `engine-block/still-blokNN/` ke
  `<assets>/still-blokNN/` saat `--block NN`, tanpa ubah `block_engine.py`;
  sesudah gabungan itu, jangan symlink lagi. Gate penuh dari tata letak baru
  **belum dites** (render Blok 20 di Linux 6 GB terbunuh OOM di B20-21
  sesudah 20 shot cache-hit; lihat laporan tes 2026-12-17).
- **Cache peta blok perang dingin (teruji 2026-12-17):** cache seed dari tes
  Blok 1/Blok 20 lama tidak terpakai untuk Blok 8 snapshot 1204 — 0 baris
  `cache hit` di log, ±5 menit/shot dingin (B8-01–B8-04 dalam 20 menit,
  18:28–18:48), cache tumbuh 499→683 MB (1.344 berkas baru). Rerun Blok 20
  dengan cache hangat: `cache hit` B20-01–B20-20, shot dingin ±1 menit,
  tetapi memori naik per shot dan proses terbunuh OOM (exit 137) berulang di
  B20-19/B20-20/B20-21 pada batas 6 GB. Angka waktu skill untuk Blok 1
  (gate dingin ±11 menit/19 shot) tidak berlaku untuk blok perang dingin.

### Rute flow + still_from/still_crop (dari 28ba60f; data 7a4a40b, BELUM DITES render ulang di Linux)

- Rute uang/barang/upeti: `route: ["flow", [[lon,lat],...]]`, digambar putus-putus,
  **wajib** `route_label {text, lon, lat, color}` (gate gagal tanpa label),
  **tanpa** `movement: true` (gate mengecualikan kind flow dari syarat movement).
  Contoh resmi: B8-16, 50.000 mark ke Venesia. Flow hanya untuk aliran yang
  disebut narasi; gerakan pasukan tetap rute biasa + `movement: true`.
- Shot tanpa still sendiri memakai crop still lain: `still_from: "B20-19"` +
  `still_crop: [x0,y0,x1,y1]` pecahan 0–1 dari still sumber (rasio 16:9 untuk
  panel 560x315). Contoh resmi: B20-20 = detail piagam/segel/Langton dari B20-19,
  crop `[0.30,0.55,0.94,0.91]`. Tanpa berkas still sumber di still_dir, engine
  berhenti dengan pesan jelas — jangan mengarang berkas.

### Animasi pasukan Pillow (dari 8743a72; data resmi 071fed4, BELUM DITES)

- `mapstyle/war_anim.py` menggambar peleton bergerak per frame di atas peta war
  yang sudah dibakar; Pillow saja, tanpa Node/resvg (paritas piksel antar-OS).
- Field opsional di `shot.war.blocks[]`: `path` (`[[lon,lat],...]` titik awal →
  posisi akhir blok), `breaks` (pecah sesudah kontak), `arrow` (panah perang
  tumbuh mengikuti path, maks 2 per pihak). `war.contact` = posisi X kontak.
- Beat sesudah 1,0 dtk: panah 0–1, pendekatan 1–3, X 3,0–3,4, panah pudar
  3,4–3,9, pecah 3,8–5,4, tahan. **Menunggu push Code:** blok ikut drift peta
  1,5% dan panah pudar dimajukan 3,2–3,7 dtk; sampai push itu masuk, blok
  animasi tidak ikut drift dan panah tebal bisa menutupi blok sebelum memudar.
- **Aturan §3.4:** gerak tanpa sumber = tanpa `path` dan tanpa panah; blok diam
  dibakar statis. Data resmi terisi 11 blok bersumber (B8-07, B10-02 x2,
  B11-07, B11-09 x2, B11-11 breaks, B19-13 + breaks, B20-16, B20-17 breaks);
  shot pengepungan/garnisun/sesudah-pertempuran sengaja kosong.
- Contoh uji Code: `engine-block/qa/war-anim-B10-03-sample.png` (data uji,
  bukan resmi — jangan dikutip sebagai hasil data resmi).

### Cek paritas piksel dengan acuan Windows (TERUJI Blok 10, 2026-12-17)

1. Render di Linux dari commit yang sama dengan acuan:
   `block_engine.py configs/blok10.json --assets <ASSETS> --gate --no-video --times 3 --out <OUT> --cache <CACHE>`
   wajib `GATES PASS`.
2. Banding mode ketat:
   `tools/compare_frames.py engine-block/qa/ref-windows-blok10 <OUT>`
   lolos = `RESULT PASS`, tiap frame mean 0,000 dan px>24 0,000%.
   `--shift-tol 2` hanya diagnosis, bukan vonis lolos.
3. Hasil Blok 10 dari `28ba60f`: 18/18 frame identik piksel. Hash berkas PNG
   boleh beda antar-OS (encoding); yang dibandingkan pikselnya.
4. Blok perang lain belum punya acuan Windows di repo — paritasnya **belum
   terbukti** sampai Code menetapkan acuan dan cek ini diulang.

### Syarat lolos war

- [x] Kelima blok perang PASS gate still asli di Windows (`0904eee`).
- [x] Blok 10 render Linux `--gate` PASS + 18/18 frame identik acuan Windows.
- [ ] Blok 8/11/19/20 render Linux `--gate` PASS; acuan Windows + compare ketat.
- [ ] Animasi pasukan data resmi `071fed4` lolos gate + vonis mata Skipper;
      perbaikan drift/panah Code ter-push lalu dites ulang.
- [ ] Cadangan shot_year "TODAY"/"12th c." dites di B13/B17.

### Pertanyaan terbuka (jangan ditebak)

- **Config blok war belum ada di repo.** Di `ea58d8b` folder `configs/` hanya berisi
  `blok01.json` + `episode_audio_1204.json`. Perintah di atas mengasumsikan
  `configs/blokNN.json` untuk blok war; apakah Claude Code memakai config lokal
  belum ter-push, `--set` override dari blok01, atau config akan di-push menyusul —
  belum jelas dari kode. Tanyakan sebelum render war pertama dari skill ini.
- **Paritas teks belum masuk branch drawer.** Di `ea58d8b` `block_engine.py` baris 85
  masih `SMCP={'features':['smcp']} if raqm else {}` dan tidak ada kunci
  `layout_engine=BASIC` — perbaikan `211bad3`/`0cbd9a1` di `engine-gatefix` belum
  ada di `engine-duchy-border`. Di Linux (libraqm ada) itu pola crash yang sama
  seperti retest Blok 1 pertama. Apakah Claude Code akan menggabungkan gatefix ke
  drawer sebelum tes Linux, atau skill ini yang harus mencatat urutan gabungnya —
  keputusan belum ada; jangan menambal engine sendiri.
- Data-shot di `engine-duchy-border` belum memuat perbaikan `movement: true`
  `b450595` (itu di `engine-prolog-config`); branch mana yang jadi sumber data
  saat render war resmi juga belum dinyatakan.

## Belum tercakup (jangan diklaim selesai)

- War map (bagian 6 di atas: terisi dari kode ea58d8b, belum dites di Linux).
- Tahap video/audio penuh: perakit ada di `engine-block/tools/assemble_episode.py`
  (prolog + Blok 1 jadi satu video, VO+BGM+SFX dicampur sekali, loudnorm dua tahap;
  exit 0 = loudness dalam target, true peak lolos, durasi audio=video, tanpa frame
  hitam di sambungan; perintah persis di docstring berkas itu). Belum divalidasi
  end-to-end dari skill ini, dan perakit saat ini hanya menggabung prolog + satu blok —
  gabung seluruh episode (Blok 2–21) belum ada di kode yang terbaca.
- Batas duchy Prancis sudah DIBATALKAN (bukan lagi proksi yang menunggu perbaikan):
  branch `engine-duchy-border` berisi batas Cliopatria biasa (tanpa duchy) plus perbaikan
  war dari Claude Code. Branch itu belum digabung ke `engine-gatefix` yang jadi dasar
  skill ini; jangan mencampur branch dan jangan menyentuh `engine-duchy-border`
  tanpa perintah, selagi Claude Code masih merender blok war di sana.
- B1-19 memakai peta dunia lama.

## Laporan akhir (satu pesan)

Commit engine yang dipakai, hasil tiap tahap (rakit aset, render, gate per shot, banding frame
per frame: berapa frame beda dan berapa pikselnya), waktu render, berkas yang hilang, dan semua
penyimpangan dari perintah di atas. Hash hanya bila ada yang di-push atas perintah.
