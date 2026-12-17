---
name: atlas-chronicle-engine-muse
description: >
  Menjalankan engine Atlas Chronicle 1204 (prolog + per blok) dari repo saja untuk agent Muse,
  dengan hasil yang tidak berbeda dari Claude Code: siapkan lingkungan, rakit aset, render frame,
  jalankan --gate, bandingkan frame dengan acuan. Pakai saat diminta memproduksi atau mengulang
  prolog/blok episode map-timeline 1204. Bukan untuk mengubah gaya peta atau aturan visual:
  aturan ada di dokumen aturan dan config, bukan di skill ini.
status: draf 2026-12-17, dasar engine-gatefix 0cbd9a1; bagian war TODO belum dites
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

## 6. War map — TODO, DRAF BELUM DITES

> **BELUM TERSEDIA / BELUM DITES.** Drawer war Claude Code belum di-push ke branch engine
> yang dipakai skill ini. Bagian ini draf TODO supaya tinggal diisi begitu push drawer war
> masuk (rencana Claude Code: ke `engine-duchy-border`, sesudah blok war lolos gate penuh).
> Sampai itu terjadi: shot war dilaporkan sebagai belum bisa dirender dari skill ini,
> bukan dirender dengan cara lain, dan tidak ada kalimat di bagian ini yang boleh dikutip
> sebagai "sudah jalan".

Yang sudah ada dan boleh dipakai sebagai data: 22 shot war di data-shot Blok 2–21
(`level: "war"` + blok `war`: site, blocks pasukan, arcs kepungan, labels, contact;
posisi persis bersifat skematis, `schematic: true`) di lima pertempuran —
Konstantinopel 1204 (B8-05–B8-10), Gaillard (B10-02–B10-05), Adrianople (B11-07–B11-13),
Muret (B19-12–B19-14), Bouvines (B20-16–B20-17) — dan acuan gaya
`review-image/map-regen-1204-v18-hybrid/war_hybrid_still.png` di `claude/map-collage-events`.

Aturan yang sudah dikunci Skipper dan akan berlaku begitu drawer masuk: war <150 km,
terrain Terrarium tanpa wash wilayah, blok pasukan kecil rata sumbu (1 blok = 1 kompi),
perisai+nama pemimpin dekat formasi, tanda kontak X, hanya jalan/sungai/hutan/rawa
bersumber; tanpa fullscreen/still dari tahap pertama sampai kontak, fullscreen hanya
untuk akibat sesudah kontak; data sheet perang maks 1 per pertempuran, angka hanya dari naskah.

### TODO perintah render war (isi sesudah drawer ter-push, lalu tes sebelum menghapus tanda TODO)

```
# TODO: samakan dengan perintah blok biasa, config blok yang memuat shot war
cd engines/atlas-chronicle-1204/engine-block
PYTHONUTF8=1 PYTHONHASHSEED=0 python block_engine.py configs/blokNN.json \
  --assets <ASSETS> --gate --no-video --times 3 --out <OUT> --cache <CACHE>
```

- [ ] Catat branch + commit drawer war yang ter-push, dan apakah config/data-shot war
      perlu field tambahan di luar blok `war` yang sudah ada.
- [ ] Catat kebutuhan cache tile war (zoom Terrarium level war) dan waktu render dinginnya.
- [ ] Render satu blok war penuh di Linux dari commit itu; simpan lognya.

### TODO gate war

- [ ] Jalankan `--gate` pada blok war; catat pelanggaran apa saja yang diperiksa gate
      untuk shot war (blok pasukan di dalam frame, label/perisai tidak tertutup,
      panah hanya pergerakan, still/fullscreen tidak muncul sebelum kontak, dst.)
      — daftar ini dugaan sampai dibaca dari kode gate yang ter-push.
- [ ] Laporkan hasil gate per shot war apa adanya; `GATES FAIL` bukan untuk ditambal
      dari skill ini.

### TODO apa yang dihitung lolos

- [ ] Gate lolos seluruh shot pada blok yang dirender (exit 0, `GATES PASS`).
- [ ] Frame war dibandingkan dengan acuan Windows yang ditetapkan Claude Code memakai
      `tools/compare_frames.py`; target sama seperti Blok 1: selisih 0,000 / 0,000%
      di semua frame. Acuan war belum ada sampai Claude Code menetapkannya.
- [ ] Baru sesudah dua butir di atas terbukti di Linux, tanda TODO di bagian ini dicabut
      dan perintahnya ditulis sebagai perintah resmi.

## Belum tercakup (jangan diklaim selesai)

- War map (bagian 6 di atas, masih TODO belum dites).
- Tahap video/audio penuh per blok (encode, loudness akhir, BGM/SFX, gabung prolog+blok):
  kode ada di engine tapi belum divalidasi end-to-end dari skill ini.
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
