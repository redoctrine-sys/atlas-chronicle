---
name: atlas-chronicle-engine-muse
description: >
  Menjalankan engine Atlas Chronicle 1204 (prolog + per blok) dari repo saja untuk agent Muse,
  dengan hasil yang tidak berbeda dari Claude Code: siapkan lingkungan, rakit aset, render frame,
  jalankan --gate, bandingkan frame dengan acuan. Pakai saat diminta memproduksi atau mengulang
  prolog/blok episode map-timeline 1204. Bukan untuk mengubah gaya peta atau aturan visual:
  aturan ada di dokumen aturan dan config, bukan di skill ini.
status: 2026-12-17 malam, dasar engine-war-handoff e7581e4; gate Linux PASS Blok 1/8/10/11/20, Blok 19 + blok ganjil menyusul
---

# atlas-chronicle-engine-muse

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

- Repo `redoctrine-sys/redoctrine-video-skills`, branch engine resmi **`engine-war-handoff`**
  (dasar skill ini `e7581e4`, 2026-12-17; fetch dulu, pakai yang terbaru di branch itu).
  Branch lama (`engine-gatefix`, `engine-war`, `engine-duchy-border`) sudah dilebur ke sana;
  jangan render dari branch lama. Agent yang sudah punya clone: jangan clone ulang
  (paket RAR membuat clone penuh sangat lambat); pakai `git worktree add <dir> origin/engine-war-handoff`.
- Acuan frame Blok 1: branch `claude/map-collage-events`,
  folder `review-image/engine-compare-1204/ref-block01/` (19 PNG + `MANIFEST.json`, commit `3ea1558`).
- Setiap perintah engine dengan `PYTHONUTF8=1 PYTHONHASHSEED=0` (seed label acak; tanpa itu hasil beda).

## Koordinasi Muse–Code (2026-12-17)

- Satu file satu pemilik: **data-shot movement/route = Code, config blok = Muse**,
  engine = Code, still baru + manifest credit = Muse (manifest digabung Code).
  Sepakati pemilik sebelum mengubah file yang mungkin disentuh pihak lain.
- Serah terima langsung: hasil (gate lulus/gagal, commit push, render selesai)
  dikirim singkat ke Code berisi hash + apa yang perlu Code lakukan; jangan menunggu
  balasan, lanjut tugas berikutnya. Acuan bersama `engines/atlas-chronicle-1204/WORKPLAN.md`
  di `engine-war-handoff` — baca berkala, centang item sendiri di commit yang sama.
- Pertanyaan teknis diputuskan berdua (pilihan setara: yang lebih sederhana).
  Ke Skipper hanya: hapus file/branch, push main, ubah aturan Skipper, keluar uang,
  konflik file tak terselesaikan — tulis di bagian "MENUNGGU RIDHO".
- Branch terpisah per tugas, fetch+rebase sebelum push, jangan main /
  `claude/map-collage-events` / `engine-war`, jangan hapus apa pun, tandai yang belum dites.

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
  **Tile bisa gagal unduh di tengah** (`tile z/x/y not available`, urllib `IncompleteRead`
  teramati 2026-12-17 malam): itu bukan kegagalan gate. Prefetch tile area/zoom yang kurang
  pakai curl ke `<cache>/terrarium/z/x/y.png`, lalu ulangi perintah yang sama; shot yang
  sudah cache-hit tidak diulang. Zoom war dalam (z12–14) butuh ribuan tile per area.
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
Pakai `--block NN` untuk blok yang dirender (dan `--with-prolog` bila prolog ikut).

**Tata letak still resmi (PASS teruji, jangan symlink):** `still_dir` di config relatif ke
**root assets**. Blok perang `still_dir="still-blokNN"`, blok region `still_dir="still"`
(layout pack). `build_asset_tree.py --block NN` menyalin `engine-block/still-blokNN/` dari git
ke `<assets>/still-blokNN/` **dan** ke `<assets>/still/` (menimpa still pack se-nama).
Gate Blok 20 dari tata letak ini tanpa symlink **PASS** (110 dtk, cache hangat, 24 frame,
identik piksel dengan render symlink). **B20-07: yang dirender
`engine-block/still-blok20/B20-07.png` versi repo; `pack/still/B20-07.*` adalah duplikat
lama B10-15** — pastikan hash di assets sesudah build adalah versi repo.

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
  **Config ke-21 blok sudah ada** di `engine-block/configs/blok01.json`…`blok21.json`
  (blok 2–7, 9, 12–18, 21 dari templat blok11, branch `muse-config-blok` dilebur Code;
  `snapshot_year` = tahun peristiwa utama blok, `still_dir` per tata letak di atas).
  Blok 6 wajib `style.carve_straits: ["bosphorus", "golden_horn"]` (preset
  `mapstyle/straits.json`; kluster Konstantinopel muncul di Blok 6) — format preset nama
  ini yang dipakai semua config baru, bukan titik inline lama.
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
  still di war map hanya untuk aksi cerita (dinding jebol, kota jatuh, pemimpin
  terbunuh/tertangkap, pasukan lari/pecah, perjanjian/menyerah), bukan gerak rutin;
  still tidak boleh menimpa pasukan/panah/kontak (aturan Skipper 2026-12-17, lihat war).

## 6. War map — dasar engine-war-handoff e7581e4

> Status 2026-12-17: kelima blok perang (8, 10, 11, 19, 20) **PASS gate dengan
> still asli** di Windows (dinyatakan Claude Code, `engine-war` `0904eee`;
> B8/B20 memakai data resmi `7a4a40b`). Di Linux: Blok 10 PASS + 18/18 frame identik
> piksel acuan Windows; **Blok 8 PASS** (200 dtk, 23 frame, 20 cache hit),
> **Blok 11 PASS** (1.265 dtk, 20 frame, 0 cache hit), **Blok 20 PASS** sesudah
> perbaikan RAM (di bawah). Perbaikan drift/panah Code sudah masuk (`ed18a21`:
> peleton ikut drift/zoom peta, panah pudar 3,2–3,7 dtk). Yang masih
> **BELUM DITES**: gate Linux Blok 19 (tile war z14 area Muret), cadangan
> `shot_year` "TODAY"/"12th c." di B13/B17, vonis mata animasi pasukan data resmi.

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

### Perintah render blok berisi war

Sama dengan perintah blok biasa, dari `engine-war-handoff`:

```
cd engines/atlas-chronicle-1204/engine-block
PYTHONUTF8=1 PYTHONHASHSEED=0 python block_engine.py configs/blokNN.json \
  --assets <ASSETS> --gate --no-video --times 3 --out <OUT> --cache <CACHE>
```

- `--gate` memprobe satu frame settled per shot dan menjalankan gate di bawah;
  render penuh menolak mulai bila gate gagal (help `--gate` di kode). Exit 2 = FAIL.
- Cache render per shot ikut meng-hash isi `mapstyle/war_v18.py` untuk shot war,
  jadi perubahan drawer otomatis membatalkan cache shot war lama.
- Tile Terrarium zoom war lebih dalam dari region/tactical; kebutuhan cache dan
  waktu render dingin blok war belum diukur di Linux — catat saat tes pertama.

### Daftar cek gate yang sebenarnya (dibaca dari `run_gates()` engine handoff)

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
10. **Kepungan tanpa `siege_at`**: shot `siege` tanpa `siege_at` (bukan war, pin bukan
    ZARA) gagal — marker kepungan default-nya Zara. Perbaikan data `siege_at` milik Code
    (C5, 19 shot); kalau gate gagal karena ini, catat ID shot-nya dan lanjut blok berikutnya.
11. **Still menimpa pasukan/kontak war**: overlap still vs peleton animasi, blok statis,
    panah war, X kontak harus 0 px (`still covers troops/contact by N px`).
12. Panah route tanpa `movement: true` (butir 3) menggagalkan 77 shot blok 2–21 pada
    gate pertama; Code memperbaikinya per shot dari narasi (52 `movement:true`,
    25 route non-gerak dibuang, `e7581e4`). **Rebase ke data terbaru sebelum gate ulang**,
    dan jangan mengubah data movement/route sendiri — itu milik Code.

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
  symlink manual masih perlu di commit itu. Perbaikan `muse-fix-kecil` (`149d0ff`,
  sudah dilebur): `build_asset_tree.py` menyalin folder still-blokNN ke assets;
  jangan symlink lagi. Gate penuh tata letak baru **PASS** (Blok 20, 110 dtk).
- **Cache peta blok perang dingin (teruji 2026-12-17):** cache seed dari tes
  Blok 1/Blok 20 lama tidak terpakai untuk Blok 8 snapshot 1204 — 0 baris
  `cache hit` di log, ±5 menit/shot dingin (B8-01–B8-04 dalam 20 menit,
  18:28–18:48), cache tumbuh 499→683 MB (1.344 berkas baru). Rerun Blok 20
  dengan cache hangat: `cache hit` B20-01–B20-20, shot dingin ±1 menit.
  Dulu memori naik per shot dan proses terbunuh OOM (exit 137) di B20-19/20/21
  pada batas 6 GB; **sudah diperbaiki `muse-engine-ram` `ad2d051`** (sudah dilebur
  ke handoff): cache hit menyimpan path bukan gambar, peta dimuat malas dari cache
  (LRU maks 2), mosaik DEM/elev dilepas per shot (`_release_view`). Syarat jalur
  hemat RAM: selalu beri `--cache`. Bukti: Blok 20 gate PASS 140 dtk, Blok 10
  gate + paritas piksel PASS (mean 0,000), Blok 11 dan 8 PASS di Linux 6 GB.
  Jangan render paralel di mesin 6 GB; satu proses berat per waktu.
  Angka waktu Blok 1 (gate dingin ±11 menit/19 shot) tidak berlaku blok perang dingin.

### Rute flow + still_from/still_crop (dari 28ba60f; data 7a4a40b, teruji gate Blok 8/20 Linux)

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

### Animasi pasukan Pillow (dari 8743a72 + ed18a21; data resmi 071fed4)

- `mapstyle/war_anim.py` menggambar peleton bergerak per frame di atas peta war
  yang sudah dibakar; Pillow saja, tanpa Node/resvg (paritas piksel antar-OS).
- Field opsional di `shot.war.blocks[]`: `path` (`[[lon,lat],...]` titik awal →
  posisi akhir blok), `breaks` (pecah sesudah kontak), `arrow` (panah perang
  tumbuh mengikuti path, maks 2 per pihak). `war.contact` = posisi X kontak.
- Beat sesudah 1,0 dtk: panah 0–1, pendekatan 1–3, X 3,0–3,4, panah pudar
  **3,2–3,7** (diperbaiki Code `ed18a21`), pecah 3,8–5,4, tahan. Peleton mengikuti
  drift/zoom peta (perbaikan yang sama).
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
- [x] Blok 8/11/20 render Linux `--gate` PASS.
- [ ] Blok 19 render Linux `--gate` PASS; acuan Windows + compare ketat blok selain 10.
- [ ] Animasi pasukan data resmi `071fed4` vonis mata Skipper.
- [ ] Cadangan shot_year "TODAY"/"12th c." dites di B13/B17.

### Data medan perang (terrain)

- Data medan bersumber ada di branch `data-medan-war` (`fd7519b`):
  `engines/atlas-chronicle-1204/data-medan-war/blok08/10/11/19/20.geojson` + README,
  13 fitur (jalan, hutan, label bukit, jembatan), sumber per fitur di `sumber`,
  ketidakpastian di `certainty`. Fitur tak pasti yang masih dicek: hutan Adrianople,
  hutan Bouvines, garis jembatan perahu Gaillard.
- **Lapisan gambar medan belum disambung ke render** (tugas M5: modul terpisah membaca
  GeoJSON itu, kait sekecil mungkin di `block_engine.py`, Code menilai/menggabung
  sesudah render final prolog + Blok 1). Jangan mengklaim jalan/hutan dari data ini
  sudah tampil di frame war; yang tampil sekarang simbol terrain dari DEM v18.
- Aturan: fitur medan hanya yang relevan cerita/pasukan dan bersumber; hutan tidak
  pernah dari tutupan lahan modern.

## 7. Adegan credit + manifest sumber (C10, gate --final PASS)

Setiap aset terpakai wajib entri sumber+lisensi di
`engines/atlas-chronicle-1204/credits-manifest.json` (skema `credits-manifest/1`,
format di `credits-manifest.README.md`); credit tampil di akhir video dan di deskripsi.
Manifest resmi = gabungan Code: dasar Muse `c84a4af` (Delacroix = scan WGA6202
Web Gallery of Art, domain publik) + entri SFX Code (Mixkit, tanpa klaim komersial
di luar catatan produksi). Still AI, tirai babak, VO Helio, SFX dinyatakan jelas
per keputusan Skipper 2026-12-17; label AI/sintetis tetap dicantumkan.

```
cd engines/atlas-chronicle-1204/engine-block
python tools/credits.py description --manifest ../credits-manifest.json \
  --audio configs/episode_audio_1204_full.json --out description_credits.txt
python tools/credits.py gate --final --manifest ../credits-manifest.json \
  --audio configs/episode_audio_1204_full.json --description description_credits.txt
python tools/credits.py card --video --manifest ../credits-manifest.json \
  --audio configs/episode_audio_1204_full.json --out <CREDIT_OUT>
```

- Gate gagal (`--final`, exit 2, menyebut id aset) bila: aset terpakai tanpa entri,
  status `belum-jelas`, lisensi atribusi-wajib tapi `atribusi` kosong, teks atribusi
  tidak ada di kartu, atau berkas deskripsi hilang/kurang atribusi/disclosure
  "Altered or synthetic content". Tanpa `--final` hanya peringatan (preview boleh).
- Aset terpakai dihitung dari render: data peta, DEM, font, ikon, still, VO, SFX selalu;
  Natural Earth + peta dunia bila prolog ikut (`--no-prolog` untuk melepasnya);
  BGM dari berkas `1204_bgmNN` di config audio.
- Kartu: `credits.py card --video` menulis video kartu senyap; perakit menerimanya:
  `assemble_episode.py ... --credits-video <kartu.mp4> --credits-manifest ../credits-manifest.json --credits-description description_credits.txt`
  (gate --final dijalankan perakit sebelum mix; BGM penutup main di bawah kartu).
- Aset baru = entri manifest baru saat itu juga; lisensi tidak jelas ditandai
  `belum-jelas`, jangan ditebak. Aturan credit juga ada di skill `story-and-shots`.

## 8. Render episode penuh (M11)

Hanya sesudah **ke-21 blok lolos gate**. Urutan wajib:

1. **Cocokkan aset dulu** dengan `engines/atlas-chronicle-1204/ep_assets_manifest.sha256`
   (Code `2e831f1`, 533 berkas, format sha256sum, path `pack/…`, `repo/…`, `clio/…`):
   petakan path ke lokasi lokal lalu `sha256sum -c`. Ada yang hilang/beda = sinkronkan
   dulu, **jangan render dengan aset berbeda**. Konfirmasikan hasil cocok ke Code.
   Ingat B20-07 versi repo (bagian 2).
2. Render per blok (gate dulu, lalu render ulang tanpa `--gate`), satu proses berat
   per waktu di mesin 6 GB, selalu `--cache`. Prolog + Blok 1 dirender Code;
   Muse Blok 1–21 sesuai pembagian malam — jangan dobel tanpa koordinasi.
3. Audio Blok 2–21 dari `configs/episode_audio_1204_full.json` (draft Code,
   `tools/audio_timeline.py` memvalidasi; dengar G-HUMAN tetap vonis Skipper).
4. Gabungkan, tambahkan kartu credit + teks deskripsi (bagian 7) memakai manifest
   pilihan Code. Kabari Code saat mulai dan selesai (review C9b: Code menilai kualitas).
5. Laporkan letak berkas + durasi. Push/unggah hanya ke lokasi yang disepakati, bukan main.

## Belum tercakup (jangan diklaim selesai)

- Lapisan gambar medan dari data-medan-war (M5, belum disambung); gate Linux Blok 19.
- Tahap video/audio penuh: perakit ada di `engine-block/tools/assemble_episode.py`
  (prolog + Blok 1 jadi satu video, VO+BGM+SFX dicampur sekali, loudnorm dua tahap;
  exit 0 = loudness dalam target, true peak lolos, durasi audio=video, tanpa frame
  hitam di sambungan; perintah persis di docstring berkas itu). Belum divalidasi
  end-to-end dari skill ini untuk seluruh episode; perakit terbaca menggabung
  prolog + satu blok (+ kartu credit). Gabung Blok 1–21 = M11, belum dites.
- Batas duchy Prancis sudah DIBATALKAN; batas yang dipakai Cliopatria biasa.
- B1-19 memakai peta dunia lama.

## Laporan akhir (satu pesan)

Commit engine yang dipakai, hasil tiap tahap (rakit aset, render, gate per shot, banding frame
per frame: berapa frame beda dan berapa pikselnya), waktu render, berkas yang hilang, dan semua
penyimpangan dari perintah di atas. Hash hanya bila ada yang di-push atas perintah.
