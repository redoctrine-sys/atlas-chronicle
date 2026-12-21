---
name: atlas-chronicle-engine
description: >-
  Menjalankan engine blok Atlas Chronicle 1204 (block_engine.py) dari repo saja: rakit pohon aset,
  render frame + gerbang QA, bandingkan dengan render acuan. Satu perintah per tahap, parameter terkunci.
  Pakai saat diminta memproduksi atau mengulang sebuah blok (peta region/taktis, legenda, label, still)
  untuk episode map-timeline 1204. Bukan untuk mengubah gaya peta: aturan ada di dokumen aturan, bukan di skill ini.
---

# atlas-chronicle-engine

> Keputusan & pertimbangan produksi (alasan di balik aturan, vonis Skipper, reproduksi render): `docs/KEPUTUSAN-DAN-PERTIMBANGAN.md`. Serah terima: `docs/CHECKLIST-SERAH-TERIMA.md`.

Engine = `engines/atlas-chronicle-1204/engine-block/block_engine.py`, dikendalikan config + data. Skill ini hanya cara MENJALANKANNYA. Aturan visual ada di `engines/atlas-chronicle-1204/docs/aturan-visual-per-blok-1204.md` (bagian 25). Jangan mengubah aturan, config gaya, atau kode engine untuk "membuat lolos"; kalau gagal, laporkan.

## Kunci (jangan diubah)
- Repo `redoctrine-sys/atlas-chronicle`, branch `engine-prolog-config` (pin: commit `a2281eb` atau lebih baru yang diumumkan Code; `6dd8575` menggagalkan gerbang shot taktis di render dingin, sudah diperbaiki; requirements opencv diperbaiki ke `5.0.0.93`). Agent yang sudah punya clone repo: jangan clone ulang (paket RAR membuat clone penuh sangat lambat); pakai `git worktree add <dir> a2281eb` dari clone lokal. Render acuan Blok 1: branch `claude/map-collage-events`, folder `review-image/engine-compare-1204/ref-block01/` (19 PNG + `MANIFEST.json`, commit `3ea1558`).
- Lingkungan: Python 3.11 atau 3.12 (3.12 diuji Muse di Linux: render jalan; catat versi di laporan), `pip install -r engines/atlas-chronicle-1204/engine-block/requirements.txt`. Setiap perintah dengan `PYTHONUTF8=1 PYTHONHASHSEED=0` sebagai pagar determinisme murah. Koreksi 2026-12-21: engine final terbukti piksel-identik tanpa seed (uji Blok 10 war+region, 4 seed berbeda; label memakai seed konstan/crc32, set hanya membership) — render tanpa seed sah dan tidak diulang; seed benar-benar wajib hanya untuk QA legacy `--seed-mode python_hash`. Gerbang pelindung sebenarnya: uji dua-seed per versi builder (map-collage-events).
- Jaringan: render pertama mengunduh tile Terrarium (AWS terrain tiles, publik, tanpa kunci) ke `<cache>/terrarium` (cache akhir Blok 1 ±430 MB: tile + cache render). Render kedua memakai cache.
- Input (bukan engine, tidak perlu di-commit lagi): paket-1204 yang sudah diekstrak dan Cliopatria di disk lokal Muse, dipakai lewat path lokal. Perakit memverifikasi keduanya dan MENOLAK yang beda: Cliopatria harus sha256 `b099e8dd5efb1e7572b3ad59f5b69e2229fcd1688a46aaaefcb45cd99eb6d8d9` (exit bukan 0), berkas Blok 1 paket (5 still, 19 VO, 26 BGM/SFX) dicek sha256 terhadap `engine-block/data/pack_manifest_blok01.json` (exit 3). Jangan pakai `--allow-*`. Salinan identik ada di repo bila perlu: `paket-produksi-1204/*.rar` (380ed20) dan `peta/cliopatria.geojson.zip` (b85ae90), keduanya di branch `engine-prolog-config`.

## Tahap 1 — rakit pohon aset
```
cd engines/atlas-chronicle-1204/engine-block
python tools/build_asset_tree.py --pack <path lokal>/paket-produksi-1204 --clio <path cliopatria.geojson atau .zip> --dest <ASSETS>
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
Sukses = `RESULT PASS` (selisih rata-rata ≤0,5 dan piksel berbeda >24 level ≤0,2 % per frame). Acuan dibuat di Windows/Python 3.11. Di OS lain (Linux) selisih antialias/font membuat frame lolos visual tapi gagal ambang ketat (Muse, Linux/3.12: rata-rata 0,70–1,67, piksel 0,68–1,76 %). Untuk lingkungan beda jalankan juga `python tools/compare_frames.py <ref> <OUT> --shift-tol 2` (piksel dihitung berbeda hanya bila tidak ada piksel serupa dalam ±2 px; geser antialias lolos, label hilang atau pindah tetap gagal) dan laporkan KEDUA hasil, apa adanya. Jangan menyetel ambang.

## Blok lain (2–21)
Engine tidak berubah. Per blok: tulis `data-shot/blokNN.json` dan `engine-block/configs/blokNN.json` (salin config Blok 1, ganti nomor, tahun snapshot Cliopatria, rail, kota/pihak); aturan visual per level berlaku sama (region ≥1500 km, taktis 150–1499 km, war <150 km; war belum terpasang di engine). Jalankan tahap 1–2 dengan `configs/blokNN.json`. Acuan baru ditetapkan Code, bukan agent produksi.

## Preflight tanpa render (P0, 2026-12-18)
Jalankan sebelum render apa pun: `python engine-block/tools/preflight.py --assets <ep_assets> [--blocks 1,2] [--md out.md]`.
Mode PERINGATAN (exit 0); `--strict` untuk exit 2. Gate: shield_kind, legend, label_near, label_deny, snapshot_pin, rail_span.
- Shield sah bila mewakili NEGARA/ibu kota (nama cocok polity di `act`, nama pendek, kota, atau pin) ATAU PASUKAN (kalimat VO menyebut army/troops/soldiers/pasukan...). Preflight menandai jenis tiap shield (`shield_ok`: negara | pasukan) dan memperingatkan hanya yang bukan keduanya (`shield_kind`). Pengecualian dicatat di `data/preflight-overrides.json` beserta alasannya.
- Penanda PASUKAN (per KALIMAT yang menyebut nama tokoh; tokoh yang namanya tidak ada di kalimat beraksi dicabut) = kata pasukan (army/troops/soldiers/armada...) ATAU kata kerja serang/perang di kalimat (attack, invade, besiege, march, conquer, capture, fought, battle, defeat, menyerang, mengepung, ...). Contoh Skipper: "Philip menyerang John" pasti pasukan, shield boleh.
- Posisi shield: shield NEGARA hanya di ibu kota/kota (preflight `shield_pos`, batas 40 km); shield PASUKAN mengikuti posisi blok pasukan (batas 30 km; hanya bisa dicek di shot war).
- Perbaikan yang menuju video diuji dulu dengan contact sheet (frame sampel per 6 dtk, `--no-video`) sebelum render video penuh; render video hanya setelah sheet diperiksa.
- Legenda hanya memuat simbol yang benar-benar tergambar; teks data-sheet (mis. utang) tidak boleh masuk legenda.
- Label polity yang belum/tidak berlaku di tahun shot disembunyikan (`style.near_year_tol_label`=0); wash tetap lewat `near_year_tol`. Perbaikan kepemilikan wash = `polity_override` dengan `from`/`to`.
- `data/label-deny-list.json`: hanya entri berstatus `terverifikasi` yang boleh dijadikan gagal; sisanya peringatan sampai diverifikasi.
- Kota "BUDAPEST" diganti "BUDA" (Buda-Pest baru bersatu 1873).

## Perbaikan engine P0 (2026-12-18) - aturan yang kini ditegakkan mesin
- **Tahun desimal**: mesin membaca bulan dari `teks_rel_panel`/`tahun_layar` ("Aug 1203", "spring 1205") -> `shot_year_dec`. `from`/`to` di `polity_override`, `not_before`/`not_after` di deny-list, dan `near-year-not-before.json` boleh float (1204.35 = 9 Mei 1204); bilangan bulat = tahun penuh. Tanpa bulan -> pertengahan tahun.
- **Toleransi near-year**: polity yang hanya lolos lewat +-5 tahun tidak diberi label (`near_year_tol_label`=0) dan negara penerus 1204/Mongol/Mamluk tidak digambar (wash+label) sebelum tahun berdirinya (`data/near-year-not-before.json`). Wash yang salah per tahun diperbaiki lewat `data/polity-override.json` (subtract/replace/union, `from`/`to`, geometri atau `file` di `data/override-geom/`), disertai `_nota` sumber.
- **Deny-list label**: entri `terverifikasi` di `data/label-deny-list.json` ditegakkan engine (tidak ada label di luar tahun sahnya); status lain hanya peringatan preflight. Verifikasi sejarah dimiliki Muse, mekanisme Code.
- **Shield**: lihat aturan negara/pasukan di atas. Shield negara menempel di atas pin ibu kotanya (agar tidak menutup kepala panah); shield pasukan di shot war digeser ke blok pasukan sewarna; shield di-clamp dalam bingkai (margin 4 px, termasuk caption); tag sudah di-clamp. `cabut_manual` di `data/shield-kinds.json` untuk tokoh non-komandan (mis. B8-06 Innocent III).
- **Panah**: arah kepala dari ~26 px panjang busur terakhir; kepala digambar 20 px sebelum ujung agar tidak tertutup pin/shield.
- **Legend**: baris legenda shield memakai jenis (State shield (capital) / Army shield / State / army shield). Gate legend (`gates_qa.legend_gate`: warn|fail) menolak baris shield/hatching tanpa simbol tergambar dan teks data-sheet.
- **Still vs subjek**: pemilihan slot menghindari pin, shield, pasukan, kontak; gate `gates_qa.still_subject_gate` (warn|fail) melaporkan slot terakhir yang masih menimpa subjek (`overlap_px`>0).
- **Selingan fullscreen** (keputusan Skipper 2026-12-18 18.14, menggantikan aturan 42 shot): still fullscreen hanya menyela peta selama 3-4 dtk, dan hanya untuk (1) transisi antarblok (shot pembuka blok, `fullscreen_start` 0) atau (2) shot statis >= 12 dtk tanpa perpindahan pasukan/lokasi (tanpa war/route/world). Total 37 per episode. Data per shot di `data-shot/blokNN.json`: `fullscreen_start` dan `fullscreen_dur` (detik di dalam shot, satu desimal); sumber nilai `data/selingan.json` (dibangun dari tabel timing Muse oleh `tools/apply_selingan.py --from-md ... --apply`). Mesin: still memenuhi area peta hanya di [start, start+dur]; fade 0,3 dtk masuk/keluar (tanpa fade masuk bila start 0; tanpa fade keluar bila selingan berakhir bersama shot = punch di ujung, shot berikutnya dibuka peta); rail, subtitle, lencana AI tetap tampil; di luar jendela shot tetap peta penuh tanpa panel still. Gate `gates_qa.fullscreen_gate` (warn|fail): wajib ada still, 3-4 dtk, tidak melewati durasi shot, statis hanya di shot >= 12 dtk tanpa gerak. Preflight menghitung total (maks 37). Titik mulai statis perkiraan proporsi kata: geser +-0,5 dtk mengikuti VO asli saat contact sheet. Still dibuat Muse; shot tanpa still hanya memberi peringatan sampai still ada. Still selingan pilihan Skipper yang bentrok dengan file lama di `still/<kode>.*` dipasang lewat field `fullscreen_still` (path relatif akar aset, mis. `still-selingan/B15-06.webp`; nilai di `data/selingan.json` kolom ke-3), yang menang atas still shot itu. Uji landscape sketsa tanpa mengubah config: `LANDSCAPE=sketch`. **TERKUNCI (Skipper 2026-12-18): gaya gunung dan pohon sketsa ini final; jangan diubah tanpa perintah Skipper.** Parameter terkunci: pohon size 4.32*k, grid 43*k, petak 26.4x18*k, pena 1.5*k (~2 px) opasitas garis 0.6, isi hijau palet `GREENS` opasitas isi 45-95%; gunung `SK.peak/range_`; bukit mangkok dan rumput stepa lama dibuang. `glyphs='sketch'` kini default saat landscape menyala (`glyphs='classic'` untuk set lama). Pohon sketsa = petak hutan padat (`SK.forest`): pohon kecil rapat, tiap pohon hijau sendiri dari palet dan opasitas isi 45-95% acak, pinus di dataran tinggi/lintang utara, daun lebat bergelombang selain itu. Mode sketsa membuang glyph bukit mangkok dan rumput stepa lama (hanya gunung + hutan). Hutan sketsa HANYA di war (Skipper 2026-12-19: pohon dihapus dari tactical, gunung tetap; region gunung saja seperti terkunci 2026-12-18; war pohon+gunung): grid, ukuran petak, dan opasitas sama; jenis pohon tidak bergantung level atau lintang (di atas 500 m pinus, selebihnya ~40% pinus / 60% daun lebat). Ikon pohon bawaan tactical selalu dimatikan (`trees_on=False`, Skipper 2026-12-19).
- **Tanggal bulan per shot**: bila teks rail tak memuat bulan tetapi peristiwa jelas (mis. Château Gaillard jatuh Mar 1204), isi `"year_dec": 1204.2` di shot (`data-shot/blokNN.json`). Nilai ini menang atas teks rail; tanpa keduanya mesin memakai pertengahan tahun. Wash yang bergantung bulan (Normandia ke Prancis 24 Jun 1204 = 1204.48, suku stepa B2/B14) memakai `year_dec` + `polity-override.json`.
- **Wash suku/wilayah tanpa polity Cliopatria**: tambahkan entri `replace`/`union` di `data/polity-override.json` berisi geometri (inline atau `file` di `data/override-geom/`) dan rentang `from`/`to`; nama harus sama dengan nama di `act` shot. Suku yang ditaklukkan ikut `union` ke penakluknya pada tanggalnya dan entri sukunya berakhir (`to`) sebelum tanggal itu.
- **Swatch legend wash**: warna swatch baris "Realm colour" diambil dari piksel peta di dalam realm aktif pertama (bukan warna pin); disimpan di meta cache (`washcol`).
- **Warna polity tetap (2026-12-19)**: warna hash bisa bertabrakan (Angevin/Jin/Mongol sama-sama biru [70,100,150] = biru Prancis) sehingga wash terlihat berganti pemilik antarshot. Polity yang dibahas di lebih dari satu blok wajib warna tetap di `style.spec` semua config blok (Angevin merah [178,34,52], Great Jin oker [176,110,24], Southern Song hijau [34,110,60], Mongol Empire merah gelap [140,32,44]); densitas aktif 0,55 / nonaktif 0,20 tetap, yang berubah hanya terang, bukan identitas warna. Brittany = vasal (warna tuan [200,120,40]), Anjou bagian geometri Angevin (bukan polity terpisah).
- **Semantik wash abu + warna entitas tetap (2026-12-19, review sheet v3 N4)**: `grey` BUKAN penanda "tidak ikut peristiwa" — entitas yang masih hidup dan disebut/dituju peristiwa masuk `act` dengan warna entitasnya (Jin B15-08 tujuan utusan Song, England B20-04/05 subjek interdict, Kara-Khitans B13-06/07, Jin B17-18..20 tujuan utusan ke Zhongdu). Abu hanya sah untuk makna jatuh/hancur/tak aktif lagi, dan wajib penanda terbaca di frame yang sama (kartu/chip eksplisit, mis. B17-17 "Grey: Jin and Song, fallen to the Mongols"); abu tanpa penanda terbaca sebagai wash hilang/salah. Warna entitas tetap antar-shot/blok: satu entri `realm_palette` di semua 21 config, densitas saja yang membedakan act/latar; warna latar yang menabrak warna act (<60 RGB) di-repaint engine, jadi palet entitas yang sering berdampingan wajib berjarak >=60 RGB dari warna act tetangganya (Kara-Khitans tan lama menabrak Ghurid lalu tampil hijau B13-06/07; kini olive [124,142,62]). Warna entitas juga tidak boleh menyatu terrain pada densitas latar 0,26 (Great Jin oker pucat [210,150,70] hilang di B17-18..20, kini [186,104,26]; Rum teal pucat [104,164,164] terbaca abu-biru saat latar, kini [36,128,132] agar hue tetap terbaca pada densitas rendah; region tanpa wash latar tetap aturan Skipper 2026-12-16). Label komposit yang jatuh di wilayah anggota (ANGEVIN di atas Inggris) wajib `label_rename` di SEMUA shot yang labelnya jatuh di anggota itu, bukan satu shot contoh — flip antar-shot berurutan (B10-11/13/14/17) adalah cacatnya; ANGEVIN di Prancis barat tetap benar. Nama pin rakyat konsisten satu bentuk di semua blok (MONGOLS, bukan MONGOL/MONGOLS berganti).
- **Jendela override wash tidak boleh berhenti di tengah episode**: strip Aegea Rum lama berhenti 1209.9 sehingga wash Rum Cliopatria kembali menyentuh Aegea di snapshot 1210-1215. Override koreksi yang faktanya berlaku sepanjang sisa periode dipasang `to: 1300`; kota pesisir yang direbut di tengah periode (Antalya 1207, Sinop 1214) ditambah `union` kotak kecil bertanggal `from` desimal, dicatat perkiraan di `_nota`. Shot epilog kilas-maju (B21-10 Jin jatuh 1233-1234) wajib `year_dec` tahun peristiwanya, bukan snapshot blok.
- **Label/wash anakronis epilog & today (2026-12-19)**: shot frame masa kini ("today") memakai `"no_auto_labels": true` di data-shot agar label polity abad pertengahan tidak tampil; polity yang hancur di tengah rentang shot (Qara Khitai 1218) wajib pasangan override hapus wash + deny-list `not_after`; label polity yang hanya sah di sub-wilayah (Mamluk = Delhi/India utara) memakai `label_box` deny-list. Geometri Cliopatria yang tetap menutup wilayah yang sudah lepas (Angevin atas Normandia sesudah 1204) dipotong override subtract bertanggal; warna polity yang berganti nama geometri antar tahun (Angevin 1204 = England 1215) disamakan lewat `style.spec`.
- **Landscape** (Skipper 2026-12-18): lapisan terpisah `engine-block/landscape.py`, diaktifkan per blok lewat `style.landscape` di config (default MATI; `{"on": true}`); env `LANDSCAPE=1` menyalakan untuk contact sheet uji tanpa mengubah config. Isi: glyph gunung/bukit dari DEM mutlak (meter, bukan persentil per frame), rumpun pohon ilustratif tanpa nama + rumput stepa HANYA di war (Skipper 2026-12-19: region + tactical gunung saja tanpa pohon), sungai lebih tebal. Berlaku di region, tactical, dan war; war lebih tenang (alpha dan glyph kecil) agar blok pasukan, rute, dan label tetap paling jelas. Glyph tidak pernah menutup tag, pin, shield, blok pasukan, atau laut; gate `gates_qa.landscape_gate` (warn|fail) melaporkan `in_avoid_px`>0. Menyalakan flag mengubah kunci cache hanya blok itu. Wajib contact sheet dikirim ke Skipper sebelum dinyalakan di config blok mana pun.
- **Gaya glyph landscape**: `style.landscape.glyphs = "sketch"` memakai glyph tinta buatan sendiri (`landscape_sketch.py`) HANYA untuk gunung (puncak + rantai) dan rumpun pohon (pinus berundak, daun lebat bergelombang), sesuai pilihan Skipper; bukit dan rumput stepa tetap glyph default. Belum dinyalakan di blok mana pun.
- **Alur uji**: setiap perbaikan diuji dengan contact sheet per pola (`ONLY_SHOTS=<shot> block_engine.py ... --no-video --sheet-frames`) dan file contact sheet dikirim ke Skipper sebelum render video. Preflight (`tools/preflight.py`) berjalan tanpa render.

## Belum tercakup (jangan diklaim selesai)
- Tahap video/audio (encode, loudness −16 LUFS, BGM/SFX, prolog + Blok 1 jadi satu video): kode ffmpeg ada di engine tapi belum divalidasi.
- Level war (`build_war18`): belum dibungkus.
- Border duchy Prancis masih proksi dari departemen modern (galat 20–30 km), belum dicek ke Droysen. B1-19 memakai peta dunia lama.
- Skrip perakit sudah diuji dengan paket-1204 asli (dari RAR di repo) dan zip Cliopatria dari repo; render dingin dari cache kosong baru diuji untuk satu shot (B1-15).

## Laporan akhir (satu pesan)
Commit repo yang dipakai, hasil tiga tahap (PASS/FAIL + baris yang gagal), waktu render dingin, daftar berkas yang hilang, dan semua penyimpangan dari perintah di atas.

### Tree opacity + war-level terrain + wrong-owner labels (2026-12-18)
- Tree fill opacity LOCKED at 0.72-1.0 per tree, outline alpha 235 (Skipper: "naikan opacity dikit lalu kunci"). Do not lower without a Skipper order.
- War level (sketch): sparse forest (grid 80, threshold 0.58), steep slope -> cliff hachures (`SK.hachure`), low flat ground -> marsh reeds (`SK.reeds`). Log counters `cliff`, `marsh`.
- `data/label-deny-list.json` entry with `label_box` [lon0,lat0,lon1,lat1] limits a polity LABEL to that box (wash untouched). First user: Zengid Dynasty (Mosul/Aleppo/Jazira). Status `kode-geometri` = Code mechanism, Muse confirms the box.
- Zoom `region` + `tactical` level: mountains only, NO trees / grass (region: Skipper 2026-12-18 "gunungnya masih ada, pohonnya hilangkan"; tactical: Skipper 2026-12-19 pohon dihapus, gunung tetap). War keeps trees + mountains.
- Rail header: title = the block's own shot-year span (engine, always), subtitle = BABAK name from `data/babak-rail.json` (I DEBTS AND CRACKED THRONES 1-7, II THE MAP BREAKS 8-14, III WARS COME HOME 15-18, IV LAW ANSWERS KINGS 19-21); long subtitles shrink to fit the 160 px rail. Config `rail.title/subtitle` are only fallbacks.
- Route direction: `tools/audit_routes.py <asset_root>` lists FROM->TO per route; `data/route-direction-verified.json` holds the checked pairs. Army goes TO the captured place, tribute goes TO the overlord.

## Update 2026-12-18 malam (Muse ambil alih engine)
- Contact sheet full per 6 detik dikerjakan Muse, bukan Code.
- Still selingan 26 terpasang di engine-block/still-selingan + rujukan fullscreen_still di data-shot; still panel/cadangan/B21-07 di engine-block/still-baru-20261218.
- Deny-list: entri terverifikasi disembunyikan engine; preflight --strict gagal hanya untuk entri belum terverifikasi yang tampil. Khwarezmid Dynasty sah 1195-1201, Empire 1202-1222.
- Cek masa/anti-anakronisme dan still non-grafis tanpa darah wajib tiap still (lihat story-and-shots).

- Tile DEM tidak tersedia: tidak di-cache, mosaic diisi median tetangga valid + WARN, tidak menggagalkan blok.

## Update 2026-12-19 (jalur visual-sisa, review Code)
- **Panel still**: 560x315 posisi dinamis; menyusut bertahap hanya sampai 440 px di shot biasa, 320 px hanya di shot war. Slot tengah (centre-*) tidak pernah ditawarkan — panel tidak menutupi pusat peta. Helper murni `mapstyle/visual_gate.py` (`panel_floor`, `slot_names`), tes `tools/test_visual_sisa.py`.
- **Still vs subjek saat kamera bergerak**: kotak subjek untuk pemilihan slot dan gate war adalah gabungan kamera settled + sampel transisi lt 0/0,8/1,6 dtk (`event_boxes(si, lt=...)`), bukan settled saja.
- **Transisi label dobel (CAIRO)**: hanya nama kota baked yang dobel dengan tag shot berikutnya yang di-fade dari peta sebelumnya; nama kota lain tetap tampil selama blend 1,6 dtk.
- **Cache peta**: kunci hash hanya irisan sumber pembangun peta `block_engine.py` sebelum marker `CUR={` (+ modul mapstyle terkait); edit panel/gate/transisi tidak menghanguskan semua cache.
- **Deny-list post-render**: label yang benar-benar tergambar dicatat per shot (`rendered_labels`, ikut meta cache) dan dicek di `run_gates` terhadap entri `terverifikasi` di luar tahun sahnya = FAIL. Cache lama tanpa `rendered_labels` = DENY NOTE (belum terbukti), bukan PASS diam-diam. Preflight tetap peringatan data, bukan bukti label tampil/tidak.
- **Legend**: kata data-sheet dicek per kata utuh (`legend_data_word`): "owed" tidak cocok "flowed", "marks" tidak cocok "landmarks". Preflight 21 blok 2026-12-19: 0 temuan legend.
- **Landscape densitas**: grid tanpa snap langkah geografis (`_quant_step` = raw), densitas glyph persis gaya terkunci; dibuktikan tes grid + frame sintetis war/region di `tools/test_visual_sisa.py`. Bukti frame medan asli tetap contact sheet.

- Mode QC contact sheet: QC_SCALE=0.75 -> frame 960x540 proporsional (layout/label/subtitle/still/badge ikut skala); blok 1-5 resolusi penuh, blok 6+ QC 960 (2026-12-19).

- Aturan resolusi (Skipper 2026-12-19): fase tes/QC awal (contact sheet, frame bukti, uji pola) pakai resolusi kecil 960x540 (QC_SCALE=0.75); 1280x720 hanya render layak produk/final atau vonis detail terakhir. Pengecualian: cek detail penuh terpilih (label kecil final, badge AI) boleh frame penuh.

## Update 2026-12-19 (jalur sisa-engine: legend gate keras, crop still, bukti CAIRO/panel)
- **Legend gate KERAS** (`gates_qa.legend_gate` default `fail`; preflight kategori sama = ERROR exit 2): yang gagal hanya kategori terbukti 0 false-positive di 21 blok (87 baris legenda mentah): teks data-sheet, kind duplikat, baris melebihi cap. Baris basi yang menyebut simbol tak digambar (14 baris, mis. B2-02 "Arrow = raid" tanpa rute, baris wash di shot world) TIDAK gagal: `legend_rows` menyaringnya sebelum tampil, penonton tidak pernah melihatnya; gate mencatatnya sebagai WARNING data hygiene. Jangan paksa kategori itu jadi fail tanpa membersihkan 14 baris datanya dulu. Logika tunggal di `mapstyle/visual_gate.py:legend_violations`, dipakai engine + preflight; tes di `tools/test_visual_sisa.py`.
- **Crop still panel/fullscreen = cover, aspek dijaga** (`visual_gate.cover_crop_box`): jendela aspek kotak tujuan di dalam still sumber, push-in pelan tetap. Cara lama (crop tengah lalu resize) memipihkan still yang aspeknya beda dari kotak (B19-15 1680x1408 ke 1120x623 = pipih vertikal 34%). Subjek di luar tengah: isi `"still_focus": [fx, fy]` (fraksi still sumber) di shot `data-shot/blokNN.json`; B19-15 memakai [0.5, 0.55] agar tokoh kiri-bawah + kastel kanan-atas sama-sama masuk. Still 16:9 tidak berubah.
- **Bukti frame asli** (960x540, belum vonis mata Skipper): blend CAIRO B1-01->B1-02 lt 0,4/0,8/1,2/1,6, panel war kamera bergerak B11-10, fullscreen B19-15 sesudah cover crop — lembar di `~/workspace/your_files/sisa-engine-20261219/`.
- **Panel kosong krem = kartu fakta tak dikenal** (akar masalah contact sheet 2026-12-19, ±40 frame 14 blok): `draw_card` hanya mengenal 4 jenis (`noships/contract/arrived/debt`); nilai `card` lain di data-shot (slug mis. `expansion`, atau kalimat fakta mis. "200,000 silver marks promised") menggambar mat krem kosong. Sekarang: kartu teks generik dari data yang ada (`visual_gate.card_lines`: kalimat card = headline + caption subline; slug = caption headline / slug dirapikan), tidak mengarang isi. Kartu TIDAK digambar menumpuk still panel/fullscreen (caption still sudah memuat teksnya); shot yang file still-nya hilang tetap dapat kartunya.
- **Still terdaftar wajib ada filenya**: pencarian still juga ke `still-blokNN/<kode>.*` (repo + asset root) — sinkronisasi asset-root `still/` yang tertinggal tidak boleh mengosongkan panel (11 shot: B3-03, B4-02/12, B5-04/12, B14-09, B17-20, B18-06/09/13/14). Still benar-benar hilang = gate FAIL (`MISSING_STILLS` di engine, preflight `still_file` ERROR exit 2), bukan panel kosong diam-diam.
- **Ghost patch persegi terang saat transisi**: peta sebelumnya yang di-warp ditahan sampai lt 1,2 dtk sehingga tepi coverage-nya terlihat sebagai persegi terang (B3-04 dll). Crossfade kini sepanjang gerakan (mulai lt 0,55, selesai 1,6) + blur coverage diskala QC.
- **Mask label dobel transisi (CAIRO)**: koordinat mask wajib ditambah pan akhir shot sebelumnya (`pan_off(si-1,1e9)`) dan memakai kotak label baked terdekat (`baked_boxes`); koordinat settled saja meleset sejauh pan dan CAIRO tetap dobel (bukti frame B1-02 lt 0,4-1,6, 2026-12-19).

## Update 2026-12-19 (jalur sisa-tag: tag/label tepi frame, legend basi, epilog year_dec)
- **Tag pin world map**: sisi `l/r` dari data-shot WAJIB dihormati (drawer lama selalu menggambar kanan, tag bertumpuk B7-01 CHALUS/ROME/JERUSALEM dan B5-12 MONGOLS/DELHI). Penempatan tunggal `mapstyle/visual_gate.py:place_tag`: kandidat sisi data dulu lalu sisi lain, geser horizontal sebelum vertikal jauh, deconflict antar tag + titik pin, selalu utuh di dalam frame; tag yang pindah dari tempat aslinya dapat garis leader ke pinnya. Tag pin non-world juga menghindari kotak label baked (`baked_boxes` + pan offset) sebagai rintangan.
- **Label tidak pernah terpotong tepi frame**: label polity (`info.label_fit(inside=...)`) mencoba semua potongan geometri (terbesar dulu) dan menyusut sampai seluruh kotak teks masuk jendela terlihat, kalau tidak muat label tidak digambar. Nama kota baked region/tactical yang akan keluar tepi kanan dibalik ke kiri titiknya, tetap keluar = tidak digambar (B12-06 DAMASCUS). Label war digeser masuk jendela terlihat atau dibuang.
- **Label realm komposit**: bila polity anggota (member/lord-merge) mendapat label sendiri dan menutup >50% geometri realm kompositnya, label komposit dibuang — labelnya hanya akan jatuh di tanah anggotanya dan menyesatkan. Kasus geometri tunggal (ANGEVIN B10-13: satu geometri Cliopatria, label jatuh di Inggris, act shot = Kingdom of England) memakai `label_rename` di data-shot (`{"ANGEVIN": "ENGLAND"}`) — label menamai tanah di bawahnya; `no_auto_labels` boleh berupa daftar nama untuk membuang label tertentu saja.
- **Legend basi = FAIL keras**: 14 baris legend basi (simbol tak digambar: arrow tanpa rute, wash di shot world, block tanpa war) dibersihkan dari data-shot 2026-12-19; kategori itu kini FAIL di engine + preflight ERROR, bukan WARNING. Preflight 21 blok sesudahnya exit 0, legend 0 temuan. Baris legend baru wajib menyebut simbol yang benar-benar digambar shot itu.
- **Shot epilog kilas-maju wajib `year_dec` sendiri**: snapshot blok terkunci (Blok 21 = 1215) tidak boleh dipakai shot bertahun lain. B21-09 `year_dec: 1230.3` (Epirus hancur 1230, Latin Empire masih ada — shot-nya merentang 1230-1261, tahun awal yang wash/labelnya benar), B21-11 `year_dec: 1227.6` (Western Xia hancur + Genghis wafat 1227). Pola sama B21-10 Jin 1233.6.
- **Kunci cache peta** mencakup modul pembangun peta `info.py`, `kit.py`, `partition.py`, `sym16.py` (sebelumnya edit label/wash di modul itu memakai cache lama diam-diam).
- **Rintangan tag pin**: label baked, caption shield (diukur lebar), plat tahun kiri-atas, dan kotak panel still adalah rintangan penempatan tag — tag tidak boleh sembunyi di bawahnya (B12-03 VENICE di bawah plat tahun, B21-09 NICAEA di bawah panel, B20-13 FLANDERS/HRE di atas shield Otto IV). Panel still shot world juga menghindari titik+tag pin (`event_boxes` world memakai proyeksi Robinson yang sama dengan drawer; B5-12 MONGOLS tertutup panel sebelumnya). Kandidat geser tag non-world: dy sampai ±156, dx sampai ±108.

## Update 2026-12-19 (jalur v3-engine: review Code sheet v2 G1/G2/G3/G8/G10 + Otto IV)
- **Panel still fade SATU layer di semua engine** (mat+gambar+caption+AI generated): prolog dulu menggambar mat krem opak dan hanya gambar yang fade, jadi fade-out meninggalkan panel kosong krem bercaption (prolog t1:42 Khwarezm, G2). Block engine sudah satu layer sejak 2026-12-18; prolog kini sama (`Image.blend` seluruh panel). Aturan: elemen panel tidak boleh punya alpha sendiri-sendiri.
- **Durasi fade pendek dan seragam** (G1 ghost patch/tag): panel still + kartu fakta fade 0,3 dtk (sama dengan selingan fullscreen terkunci), tag/shield fade masuk 0,2 dtk, keluar 0,15 dtk di ujung shot, nama baked memudar di bawah still 0,3 dtk. Fade 0,6/0,35 dtk lama meninggalkan persegi/tag translucent yang tertangkap sampling 6 detik (B6-13, B7-10, B18-11/18, B20-10, ghost tag B3-03/B5-02/B6-09/B13-10/B18-02). Fade adalah transisi, bukan keadaan: makin pendek makin jarang terlihat setengah jadi.
- **Legend hanya simbol yang benar-benar digambar di level itu** (G8): peta war TIDAK menggambar wash realm (war_v18 dens=0), jadi baris wash/event_wash/vassal/other_wash hanya sah di region/tactical; auto-legend war menjelaskan army block, bukan wash. Teks legend tak dikenal TIDAK boleh fallback ke wash — `leg_kind` mengembalikan None dan gate FAIL (B8-05 "Cog = Venetian fleet" dan B16-10 "Siege marker" dulu tampil sebagai swatch ungu "Realm colour"). Kind `cog` (shot `cogs`) dan `siege` (shot `siege`/`contact_x`) punya simbol legend sendiri. Swatch wash fallback = warna wash tersimpan, tidak pernah warna pin. Legend tidak digambar saat still fullscreen menutup peta (B13-01 selingan: swatch tersampel dari still).
- **Caption shield digambar SESUDAH pin/tag** (Otto IV B20-13): ring pin tidak boleh menutup caption shield; halo kertas menjaga keterbacaan di atas ring/tag. Tag pin tetap menghindari kotak shield+caption sebagai rintangan.
- **Tag tanpa tempat bebas = overlap terkecil**, bukan posisi asal: kandidat geser tag non-world diperluas (dy ±182, dx ±144) dan bila semua kandidat menabrak, yang overlap-nya paling kecil yang dipakai (BOUVINES B20-16 dulu tertutup panel still).
- **War dataran pantai pucat** (B8-05..10 Konstantinopel): garis pantai kekuatan penuh + kontur samar 25 m + meadow sedikit lebih dalam di `war_v18`, tanpa mengubah palet/glyph terkunci. Vonis mata Skipper atas frame bukti tetap wajib; geografi kota pantai datar memang lebih kosong dari Bouvines/Gaillard.

## Update 2026-12-19 (jalur v4-engine: review Code sheet v3 N1/N2/N5/N6)
- **Alpha fade-in mulai dari 0, fade pendek, tag tidak fade-out** (N1/N5): `ease_in(lt, delay, dur)` alpha = 0 persis di `lt=delay`, 1 di `delay+dur` — ghost sheet v3 BUKAN alpha awal bukan-nol, melainkan sampling 6 detik menangkap tengah fade 0,3 dtk (B19-08/B15-19 lt=still_in+0,10; kartu B20-10/B6-09/B5-02 lt 0,11-0,21) dan fade-out tag di akhir VO. Kini panel still + kartu fakta fade 0,10 dtk (`FADE_PANEL`), tag pin/shield/badge armada fade masuk 0,07 dtk (`FADE_TAG`) dan **ditahan sampai cut, tanpa fade-out**: shot berjalan terus ke offset shot berikut/tail blok sesudah VO habis, jadi fade-out di `dur-0,15` meninggalkan peta kosong (B8-22 t3:30, B20-23 t4:48) dan tag setengah hilang (B9-04, B7-19 CHÂTEAU GAILLARD). Selingan fullscreen tetap fade terkunci 0,3 dtk. Nama baked memudar di bawah still sinkron `FADE_PANEL`.
- **Nama subjek event tidak dihapus dedup tabrakan — digeser** (N2): nama kota baked tactical mencoba kanan/kiri/atas/bawah/diagonal titiknya sebelum titik-saja; nama kota region yang tabrak digeser kiri/atas/bawah sebelum dibuang/leader. Tag pin yang semua kandidatnya tabrak memakai overlap terkecil + kandidat diperluas (dy ±234, dx ±216) dan garis leader. Marker siege/kontak tidak mencoret nama baked: busur/X digambar bersegmen dan segmen di dalam kotak label baked dilewati (ROUEN B7-17..19 tercoret busur). Nama subjek yang hilang di frame akhir shot periksa dulu fade-out (di atas), bukan dedup.
- **Crossfade kamera 1,6 dtk**: blend peta mulai lt 0 selesai 1,6 + feather coverage lebih lebar — di lt 0,55 peta lama masih menguasai frame (seam vertikal tepi coverage B21-12, label baked ghost B18-08). Tag/panel fade di dalam jendela ini mengikuti posisi interpolasi kamera; alpha-nya tetap mulai 0. Label baked peta sebelumnya hilang di lt 0,5 (sebelumnya 0,9: GEORGIA ghost di bawah tag TBILISI B9-08). Pan panel still menolak mendorong nama baked keluar tepi frame (MARSEILLE B16-15).
- **Peta dunia tidak diam** (N5): shot world settle-zoom 3,5% sepanjang shot (1,035 -> 1,0), pin/tag mengikuti skala yang sama. Ini bukan zoom pindah arc/area jauh (aturan zoom ekonomis Skipper tetap): tanpa pan, tanpa perubahan framing berarti. Shot world pertama blok tidak mem-blend peta shot terakhir (`si>0` guard).
- **Label panjang menyusut**: `info.label_fit` memilih dua baris hanya bila ukurannya >=4 px lebih besar dari satu baris (KHWAREZMID EMPIRE B18-17 menyusut jauh di satu baris); selain itu satu baris seperti sebelumnya. Menaikkan `min_size` justru membuang labelnya — jangan.

## Update 2026-12-20 (review Opus video separuh: kilas balik B11-03)
- **Shot kilas balik/kilas maju wajib `year_dec` sendiri, bukan hanya epilog**: snapshot blok terkunci menimpa tahun layar shot, jadi shot bertanggal jauh dari snapshot menggambar wash/label tahun snapshot. Kasus B11-03: layar "c. 1187–1189" (Kaloyan sandera di Konstantinopel, act Byzantine Empire) tetapi snapshot Blok 11 = 1205, sehingga Thrakia berwarna Kekaisaran Latin dan Nicaea sudah terpisah padahal keduanya masih Bizantium. Perbaikan: `year_dec: 1188.0` di data-shot B11-03 (tengah rentang c.1187–1189, tanpa presisi karangan); snapshot blok tidak diubah karena shot lain memang 1205–1207.
- **Gate preflight `snapshot_pin` diperkeras**: tahun peta efektif = `year_dec` per shot bila ada, selain itu snapshot blok. Chip tahun menyimpang > `near_year_tol` dari tahun efektif tanpa `year_dec` = warn; caption/VO kilas balik eksplisit ("years before") tanpa `year_dec` = ERROR (exit 2). Shot bertahun menyimpang yang memang disengaja (snapshot pendekatan blok) tetap warn sampai diberi `year_dec` atau dicatat alasannya — jangan diamkan jadi info.

## Update 2026-12-21 (QA akhir episode penuh: B3-02 + B16-01)
- **Chip rentang tidak otomatis berarti kilas balik**: tentukan tahun adegan dari VO/caption, bukan tahun pertama chip. B3-02 chip "1195→1203", VO "eight years before ... deposed and blinded", caption "Isaac II: deposed and blinded, 1195" = kilas balik sungguhan → `year_dec: 1195.0` (snapshot Blok 3 = 1203). B16-01 chip "1198→1208", VO "In 1208 ... the pope who had called the crusade ten years before" = adegan kini 1208, 1198 hanya sebutan → `year_dec: 1208.0` (snapshot Blok 16 = 1209). Tanpa presisi karangan: tahun eksplisit di VO/caption dipakai apa adanya; rentang c. memakai titik tengah (B11-03).
- **Gate `snapshot_pin` membaca semua tahun chip**: tahun peta efektif cukup cocok (dalam `near_year_tol`) dengan salah satu ujung chip rentang; bila tidak ada ujung yang cocok dan kilas balik eksplisit tanpa `year_dec` = ERROR. Uji negatif wajib sesudah mengubah gate: lepas `year_dec` sementara → preflight ERROR, lalu pulihkan.
- **Chip rentang lebar + kilas balik eksplisit tanpa `year_dec` = ERROR** walau snapshot cocok dengan satu ujung chip, karena ambigu ujung mana yang digambar (uji negatif B3-02/B16-01: year_dec dilepas → 2 ERROR). Pengecualian hanya lewat override beralasan `snapshot_pin_ok` di `data/preflight-overrides.json` (B17-16: kilas hanya sebutan, snapshot 1211 disengaja).

## Aturan still episode 2+ (keputusan Skipper 2026-12-21, konsultasi Opus)

Berlaku mulai episode 2. **Episode 1 apa adanya** — Skipper membatalkan
penambahan panel Blok 8/9/20 pada 2026-12-21 10:35 WIB ("udah lah, itu
malah membuat merender ulang semua"); jangan buka lagi, tidak ada render
ulang still episode 1.

- **Panel muncul terikat kata kunci VO**, bukan angka tetap menunggu
  ±2,4 dtk sesudah shot mulai: panel tiba saat benda/tempat/tokohnya
  disebut (jeda ≤1 dtk dari kata kunci VO, peringatan bila lewat).
  Keterlambatan 2,4 dtk adalah penyumbang besar rasa "still jarang"
  walau total waktu layar episode 1 ±30%.
- **Ukuran panel tetap 560×315**, menyusut sampai 440×320 di war untuk
  menghindari subjek keras (STILL-HARD). Lebih besar ditolak: bertabrakan
  STILL-HARD dan membalik keputusan penurunan 830→560. Posisi dinamis
  per shot, bukan bawah-kiri terkunci.
- **Selingan fullscreen** 3–4 dtk di dalam shot: perpindahan antarblok,
  shot statis ≥12 dtk tanpa perpindahan pasukan/lokasi, **dan sebagian
  shot war beraksi cerita sesudah kontak selesai, maks 3 dtk** (tembok
  jebol, kota jatuh, pemimpin tewas/tertangkap, pasukan kabur,
  perjanjian/menyerah). Ini melonggarkan aturan terkunci 2026-12-18 atas
  vonis eksplisit Skipper 2026-12-21. Selingan tidak menutupi kontak
  yang sedang berlangsung, pasukan, atau panah.
- **Ambang diagnosis, bukan gerbang angka:** 2,0–3,0 kemunculan
  still/menit per episode; 25–40% waktu layar per episode; per blok
  ≥20% kecuali blok ditandai `napas` dengan alasan (napas diletakkan
  sesudah puncak, bukan di puncaknya); jeda tanpa still >60 dtk =
  peringatan, >90 dtk wajib field alasan di shot plan
  (`war-gerak-rutin`/`napas-sengaja`) — lint FAIL hanya bila alasan
  kosong; jarak antar-fullscreen ±45 dtk–5 menit.
- **Variasi tempat/peristiwa:** still dinilai dari variasi, bukan hanya
  jumlah. Jangan mengulang kota yang sama beruntun (pelajaran Blok 18:
  5 panel Samarkand terasa miskin still walau 10/19 shot berpanel).
  Ganti sebagian panel tempat berulang dengan tempat/peristiwa lain
  dalam arc yang sama.
- Still war tetap hanya aksi cerita dengan field `aksi_cerita` di shot
  plan (enum: tembok-jebol, kota-jatuh, pemimpin-tewas-tertangkap,
  pasukan-kabur, perjanjian-menyerah); gerak rutin tanpa still.

Gate terkait (dikeraskan bertahap, lihat checklist): selingan, shield, landscape war, still war `aksi_cerita`, qc_*/cek masa/log-usage di `--final`, PYTHONHASHSEED di kode, subtitle+loudness rakit final = FAIL; frekuensi/%layar/jeda still = diagnosis.
