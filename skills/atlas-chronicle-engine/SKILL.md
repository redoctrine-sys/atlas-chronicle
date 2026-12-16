---
name: atlas-chronicle-engine
description: >-
  Menjalankan engine blok Atlas Chronicle 1204 (block_engine.py) dari repo saja: rakit pohon aset,
  render frame + gerbang QA, bandingkan dengan render acuan. Satu perintah per tahap, parameter terkunci.
  Pakai saat diminta memproduksi atau mengulang sebuah blok (peta region/taktis, legenda, label, still)
  untuk episode map-timeline 1204. Bukan untuk mengubah gaya peta: aturan ada di dokumen aturan, bukan di skill ini.
---

# atlas-chronicle-engine

Engine = `engines/atlas-chronicle-1204/engine-block/block_engine.py`, dikendalikan config + data. Skill ini hanya cara MENJALANKANNYA. Aturan visual ada di `engines/atlas-chronicle-1204/docs/aturan-visual-per-blok-1204.md` (bagian 25). Jangan mengubah aturan, config gaya, atau kode engine untuk "membuat lolos"; kalau gagal, laporkan.

## Kunci (jangan diubah)
- Repo `redoctrine-sys/redoctrine-video-skills`, branch `engine-prolog-config` (pin: commit `b68ce8e` atau lebih baru yang diumumkan Code). Render acuan Blok 1: branch `claude/map-collage-events`, folder `review-image/engine-compare-1204/ref-block01/` (19 PNG + `MANIFEST.json`, commit `3ea1558`).
- Lingkungan: Python 3.11, `pip install -r engines/atlas-chronicle-1204/engine-block/requirements.txt`. Setiap perintah dengan `PYTHONUTF8=1 PYTHONHASHSEED=0` (label acak ditentukan seed ini; tanpa itu hasil beda).
- Jaringan: render pertama mengunduh tile Terrarium (AWS terrain tiles, publik, tanpa kunci) ke `<cache>/terrarium` (±300 MB untuk Blok 1). Render kedua memakai cache.
- Input besar ada di git, di akar repo, branch `engine-prolog-config` (dan `claude/map-collage-events`): paket produksi `paket-produksi-1204/paket-1204.part01..18.rar` (commit `380ed20`; ekstrak dari part01 dengan UnRAR/WinRAR/7-Zip sampai muncul `paket-produksi-1204/{still,vo,bgm-sfx,shotplan,naskah,peta}`; 520 MB) dan `peta/cliopatria.geojson.zip` (commit `b85ae90`, sha256 isi `b099e8dd5efb1e7572b3ad59f5b69e2229fcd1688a46aaaefcb45cd99eb6d8d9`; rilis lain menggambar border berbeda dan ditolak perakit). Keduanya diperiksa Code 16 Des: hash cocok, 133 still, 347 VO, 26 berkas BGM/SFX ada, 19 frame Blok 1 identik dengan acuan.

## Tahap 1 — rakit pohon aset
```
cd engines/atlas-chronicle-1204/engine-block
python tools/build_asset_tree.py --pack <hasil ekstrak>/paket-produksi-1204 --clio <repo>/peta/cliopatria.geojson.zip --dest <ASSETS>
```
`<ASSETS>` harus kosong. Sukses = `OK: asset tree complete` (exit 0). Exit 2 = daftar berkas hilang; hentikan dan laporkan daftarnya.

## Tahap 2 — render frame + gerbang QA
```
PYTHONUTF8=1 PYTHONHASHSEED=0 python block_engine.py configs/blok01.json --assets <ASSETS> --gate --no-video --times 3 --out <OUT> --cache <CACHE>
```
Sukses = baris `GATES PASS` (exit 0). `GATES FAIL` mencetak tiap pelanggaran (still menimpa event, perisai kosong, panah non-perjalanan, label jauh dari pin, dst.); exit 2. `<OUT>` berisi `fNNNNN.png` (satu-dua frame per shot) dan `engine_report.json`. Render dingin Blok 1 (cache kosong) makan puluhan menit sampai ±1 jam.

## Tahap 3 — bandingkan dengan acuan
```
python tools/compare_frames.py <ref-block01 dir> <OUT>
```
Sukses = `RESULT PASS` (selisih rata-rata ≤0,5 dan piksel berbeda >24 level ≤0,2 % per frame). Hasil beda = laporkan frame mana, selisih berapa, dan kemungkinan sebabnya (versi paket Python, tile, font). Jangan menyetel ambang.

## Blok lain (2–21)
Engine tidak berubah. Per blok: tulis `data-shot/blokNN.json` dan `engine-block/configs/blokNN.json` (salin config Blok 1, ganti nomor, tahun snapshot Cliopatria, rail, kota/pihak); aturan visual per level berlaku sama (region ≥1500 km, taktis 150–1499 km, war <150 km; war belum terpasang di engine). Jalankan tahap 1–2 dengan `configs/blokNN.json`. Acuan baru ditetapkan Code, bukan agent produksi.

## Belum tercakup (jangan diklaim selesai)
- Tahap video/audio (encode, loudness −16 LUFS, BGM/SFX, prolog + Blok 1 jadi satu video): kode ffmpeg ada di engine tapi belum divalidasi.
- Level war (`build_war18`): belum dibungkus.
- Border duchy Prancis masih proksi dari departemen modern (galat 20–30 km), belum dicek ke Droysen. B1-19 memakai peta dunia lama.
- Skrip perakit sudah diuji dengan paket-1204 asli (dari RAR di repo) dan zip Cliopatria dari repo; render dingin dari cache kosong baru diuji untuk satu shot (B1-15).

## Laporan akhir (satu pesan)
Commit repo yang dipakai, hasil tiga tahap (PASS/FAIL + baris yang gagal), waktu render dingin, daftar berkas yang hilang, dan semua penyimpangan dari perintah di atas.
