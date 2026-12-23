---
name: atlas-chronicle-engine
description: >-
  Menjalankan engine blok Atlas Chronicle 1204 (block_engine.py) dari repo saja: rakit pohon aset,
  render frame + gerbang QA, bandingkan dengan render acuan. Satu perintah per tahap, parameter terkunci.
  Pakai saat diminta memproduksi atau mengulang sebuah blok (peta region/taktis, legenda, label, still)
  untuk episode map-timeline 1204. Bukan untuk mengubah gaya peta: aturan ada di dokumen aturan, bukan di skill ini.
---

# atlas-chronicle-engine

> Keputusan & pertimbangan produksi (alasan di balik aturan, vonis Skipper, reproduksi render): `docs/KEPUTUSAN-DAN-PERTIMBANGAN.md`. Serah terima: `docs/CHECKLIST-SERAH-TERIMA.md`. Paket per episode (wajib ada/perlu dicari/dibuat baru): `docs/CHECKLIST-DOKUMEN-PAKET.md`.

Engine = `engines/atlas-chronicle-1204/engine-block/block_engine.py`, dikendalikan config + data. Skill ini hanya cara MENJALANKANNYA. Aturan visual ada di `engines/atlas-chronicle-1204/docs/aturan-visual-per-blok-1204.md` (bagian 25). Jangan mengubah aturan, config gaya, atau kode engine untuk "membuat lolos"; kalau gagal, laporkan.

## Kunci (jangan diubah)
- Repo `redoctrine-sys/atlas-chronicle`, branch `main` satu-satunya (perapian 1 branch vonis Skipper 2026-12-23; branch lama `muse-engine-lanjut-20261218`/`claude/map-collage-events`/`engine-prolog-config` + pin `a2281eb` = RIWAYAT, jangan ambil keadaan dari sana). Agent yang sudah punya clone repo: jangan clone ulang; pakai worktree dari `main`. Render acuan Blok 1: `engines/atlas-chronicle-1204/engine-block/acuan-regresi/ref-block01/` (19 PNG + `MANIFEST.json`, diselamatkan dari collage commit `3ea1558`). **Pemisahan repo 2026-12-23 (vonis Skipper, rencana Opus):** Blok 1 ep1 = fixture regresi engine saja, bukan bahan ep2; bahan ep1 lain (still, config blok02–21, naskah, data-medan-war, ikon) keluar repo ke cadangan `~/workspace/cadangan/cadangan-ep1-1204-20261223/`; arsip satu rumah `arsip/` dan tidak boleh dirujuk config/gate aktif. **Render ep2+ WAJIB `--assets <root ep2>`** — root aset default folder 1204 (`block_engine.py` BASE tanpa `--assets`) hanya untuk fixture Blok 1; tanpa `--assets`, config ep2 bisa menarik shot_plan/still/data ep1 diam-diam, itu dilarang.
- Lingkungan: Python 3.11 atau 3.12 (3.12 diuji Muse di Linux: render jalan; catat versi di laporan), `pip install -r engines/atlas-chronicle-1204/engine-block/requirements.txt`. Setiap perintah dengan `PYTHONUTF8=1 PYTHONHASHSEED=0` sebagai pagar determinisme murah. Koreksi 2026-12-21: engine final terbukti piksel-identik tanpa seed (uji Blok 10 war+region, 4 seed berbeda; label memakai seed konstan/crc32, set hanya membership) — render tanpa seed sah dan tidak diulang; seed benar-benar wajib hanya untuk QA legacy `--seed-mode python_hash`. Gerbang pelindung sebenarnya: uji dua-seed per versi builder (map-collage-events).
- Memori render (Lane E, OOM Blok 4 ep2 2026-12-23): build 17 shot pernah mati di B4-14 dalam sel 6GB karena Cliopatria ep2 (170MB) dimuat utuh (±1GB ditahan), variant peta tiap shot ditahan di RAM, dan siklus RR↔terrain_fn menahan buffer 3840×2160 antar shot. Engine kini: Cliopatria di-parse per fitur dan hanya jendela tahun blok yang disimpan, variant selalu tumpah ke disk (PNG lossless; tanpa `--cache` temp dir per proses), buffer per shot dilepas + gc/malloc_trim, BaseCache memori maks 2 entri, contact sheet menyimpan thumb 512×288. Bukti 960×540 (QC_SCALE=0.5) Blok 4: 17/17 shot + 17 frame selesai, puncak RSS 1.091MB (sebelumnya puncak 2.236MB dan crash frame); RSS antar shot region ±300MB, tidak naik per shot. Render paralel beberapa lane dalam satu sel tetap dijumlah: jangan jalankan render 1080p penuh bersamaan tanpa menghitung RSS lane lain. Config episode baru tanpa `route_style` memakai default ep1 (`_default` 150,60,50) sampai config episode menyatakannya sendiri.
- Jaringan: render pertama mengunduh tile Terrarium (AWS terrain tiles, publik, tanpa kunci) ke `<cache>/terrarium` (cache akhir Blok 1 ±430 MB: tile + cache render). Render kedua memakai cache.
- Input (bukan engine, tidak perlu di-commit lagi): paket-1204 yang sudah diekstrak dan Cliopatria di disk lokal Muse, dipakai lewat path lokal. Perakit memverifikasi keduanya dan MENOLAK yang beda: Cliopatria harus sha256 `b099e8dd5efb1e7572b3ad59f5b69e2229fcd1688a46aaaefcb45cd99eb6d8d9` (exit bukan 0), berkas Blok 1 paket (5 still, 19 VO, 26 BGM/SFX) dicek sha256 terhadap `engine-block/data/pack_manifest_blok01.json` (exit 3). Jangan pakai `--allow-*`. Paket produksi 1204 keluar dari repo 2026-12-21 (aman di backup atlas-chronicles-backup + riwayat git); `peta/cliopatria.geojson.zip` tetap di repo sebagai sumber wash aktif (verifikasi sha256 di atas tetap wajib).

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

## Blok lain (2–21) — RIWAYAT ep1, config-nya di cadangan luar repo sejak 2026-12-23
War sudah terpasang di engine dan 21 blok sudah dirender (keadaan 2026-12-21). Per blok: `data-shot/blokNN.json` dan `engine-block/configs/blokNN.json` (blok baru DI EPISODE YANG SAMA: salin config blok terdekat selevel, ganti nomor, tahun snapshot Cliopatria, rail, kota/pihak; **episode baru JANGAN menyalin config ep1** — config ep1 mem-pin gate `warn` legacy, ep2+ wajib `fail`: pakai scaffold `engines/atlas-chronicle-1258/engine-block/configs/blok01..24.json` yang gate-nya fail sejak lahir, atau ubah semua gate warn→fail dan buktikan di config); aturan visual per level berlaku sama (region ≥1500 km, taktis 150–1499 km, war <150 km; micro 20 km level resmi ep2+ (2026-12-23 10:33, blok pasukan skala 0,70) dinyatakan eksplisit `level: micro`, Skipper 2026-12-22 16:05 memilih B zoom 30 + sungai Cannae lebar pale blue-grey tepi arsir KHUSUS micro (menggantikan 60 km; region/tactical/war/world tidak berubah; config sungai_micro_terkunci/landscape.sungai_micro cannae-*, gate zoom_micro+sungai_micro) — engine: sungai ambang 8 km, landscape._sungai_cannae_micro + war_v18 ribbon lebar level micro saja, landscape/terrarium micro, dispatch renderer war bila spec war, unit micro terkunci 13:45 tanpa banner, logo unit OUTLINE + shield leader SOLID vonis final 13:49 "Oke kunci" (config unit_micro_terkunci + gate unit_micro; renderer blok titik micro belum selesai; panah micro TERKUNCI gradasi A alpha Skipper 13:50 'Kunci' — config panah_micro_terkunci + gate panah_micro, renderer war_anim gradasi per segmen bila arrow_style=gradasi-alpha-A dideklarasikan), base micro TERKUNCI generatif terrain/landscape gaya Cannae sepia Skipper 2026-12-22 20:25 'Oke kunci. Sekarang aturan untuk micro map adalah map generatif dengan style begitu' (acuan base map kita/map lain/source lain di titik+saat kejadian, representatif tidak presisi, terrain penentu event dijaga, rumput hatch halus, pohon massa wash lembut bukan arsir; moving object code bulat kecil warna wash; config base_micro_terkunci/landscape.base_micro generatif-* + gate base_micro; pohon/gunung/kontur micro bagian base generatif; renderer blok titik + integrasi base generatif render produksi belum selesai)). Jalankan tahap 1–2 dengan `configs/blokNN.json`. War 350 TERKUNCI generatif gaya micro Skipper 2026-12-22 20:32 (base terrain/landscape generatif beracuan base map titik+saat kejadian, moving object code bulat kecil warna wash, kompas/inset parchment bukan putih, inset war=tactical asli; config `base_war_terkunci`/`landscape.base_war`, gate preflight `base_war`); integrasi base generatif war ke render produksi belum selesai.

## Preflight tanpa render (P0, 2026-12-18)
Jalankan sebelum render apa pun: `python engine-block/tools/preflight.py --assets <ep_assets> [--blocks 1,2] [--md out.md]`. Namespace episode: ep1 = `engine-block/{configs,data}` legacy; ep2 default scaffold `engines/atlas-chronicle-1258/engine-block/{configs,data}` (`--episode 2`, atau eksplisit `--episode-dir <folder episode>`); ep3+ wajib `--episode-dir`/`--configs-dir`. Ep2+ tidak membaca config/snapshot/data ep1.
Keadaan gate sekarang (2026-12-21, sesudah lane A): gate ep2+ keras — ERROR/exit 2 untuk gate di §"Gate engine terkait — DIKERASKAN" di bawah (termasuk `shield_kind`/`shield_pos`, `legend`, `snapshot_pin` kilas balik eksplisit tanpa `year_dec`, selingan + `teks_selingan`, skema shot plan, jeda still >90 dtk tanpa alasan, panel kata kunci); ep1 legacy turun jadi warn/info (ep1 apa adanya). Yang tetap peringatan di semua episode: `label_near`, `label_deny`/`label_periode` belum terverifikasi, panel belum terikat kata kunci, jeda still >45 dtk. Uji: `tools/test_gate_ep2.py` 33/33. `--strict` menaikkan peringatan jadi exit 2.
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
- **Selingan fullscreen** (keputusan Skipper 2026-12-18 18.14, menggantikan aturan 42 shot): still fullscreen hanya menyela peta selama 3-4 dtk, dan hanya untuk (1) transisi antarblok (shot pembuka blok, `fullscreen_start` 0) atau (2) shot statis >= 12 dtk tanpa perpindahan pasukan/lokasi (tanpa war/route/world). Total 37 **episode 1 saja** (21 antarblok + 16 shot statis; bukan kuota ep2+ — ep2+ jumlah mengikuti pola selingan + war beraksi, preflight hanya warn di atas 37). Data per shot di `data-shot/blokNN.json`: `fullscreen_start` dan `fullscreen_dur` (detik di dalam shot, satu desimal); sumber nilai `data/selingan.json` (dibangun dari tabel timing Muse oleh `tools/apply_selingan.py --from-md ... --apply`). Mesin: still memenuhi area peta hanya di [start, start+dur]; fade 0,3 dtk masuk/keluar (tanpa fade masuk bila start 0; tanpa fade keluar bila selingan berakhir bersama shot = punch di ujung, shot berikutnya dibuka peta); rail, subtitle, lencana AI tetap tampil; di luar jendela shot tetap peta penuh tanpa panel still. Gate `gates_qa.fullscreen_gate` (warn|fail): wajib ada still, 3-4 dtk, tidak melewati durasi shot, statis hanya di shot >= 12 dtk tanpa gerak. Preflight menghitung total (maks 37 = ERROR ep1 saja, warn ep2+). Titik mulai statis perkiraan proporsi kata: geser +-0,5 dtk mengikuti VO asli saat contact sheet. Still dibuat Muse; shot tanpa still hanya memberi peringatan sampai still ada. Still selingan pilihan Skipper yang bentrok dengan file lama di `still/<kode>.*` dipasang lewat field `fullscreen_still` (path relatif akar aset, mis. `still-selingan/B15-06.webp`; nilai di `data/selingan.json` kolom ke-3), yang menang atas still shot itu. Uji landscape sketsa tanpa mengubah config: `LANDSCAPE=sketch`. **TERKUNCI (Skipper 2026-12-18): gaya gunung dan pohon sketsa ini final; jangan diubah tanpa perintah Skipper.** Parameter terkunci: pohon size 4.32*k, grid 43*k, petak 26.4x18*k, pena 1.5*k (~2 px) opasitas garis 0.6, isi hijau palet `GREENS` opasitas isi pohon 0.72–1.0 per pohon (satu nilai terkunci, sumber kode `landscape_sketch.py` `forest()`: `fa = rng.uniform(0.72, 1.0)`; outline alpha 235); gunung `SK.peak/range_`; bukit mangkok dan rumput stepa lama dibuang. `glyphs='sketch'` kini default saat landscape menyala (`glyphs='classic'` untuk set lama). Pohon sketsa = petak hutan padat (`SK.forest`): pohon kecil rapat, tiap pohon hijau sendiri dari palet dan opasitas isi 0.72–1.0 acak, pinus di dataran tinggi/lintang utara, daun lebat bergelombang selain itu. Mode sketsa membuang glyph bukit mangkok dan rumput stepa lama (hanya gunung + hutan). Hutan sketsa HANYA di war (Skipper 2026-12-19: pohon dihapus dari tactical, gunung tetap; region gunung saja seperti terkunci 2026-12-18; war pohon+gunung): grid, ukuran petak, dan opasitas sama; jenis pohon tidak bergantung level atau lintang (di atas 500 m pinus, selebihnya ~40% pinus / 60% daun lebat). Ikon pohon bawaan tactical selalu dimatikan (`trees_on=False`, Skipper 2026-12-19).
- **Tanggal bulan per shot**: bila teks rail tak memuat bulan tetapi peristiwa jelas (mis. Château Gaillard jatuh Mar 1204), isi `"year_dec": 1204.2` di shot (`data-shot/blokNN.json`). Nilai ini menang atas teks rail; tanpa keduanya mesin memakai pertengahan tahun. Wash yang bergantung bulan (Normandia ke Prancis 24 Jun 1204 = 1204.48, suku stepa B2/B14) memakai `year_dec` + `polity-override.json`.
- **Wash suku/wilayah tanpa polity Cliopatria**: tambahkan entri `replace`/`union` di `data/polity-override.json` berisi geometri (inline atau `file` di `data/override-geom/`) dan rentang `from`/`to`; nama harus sama dengan nama di `act` shot. Suku yang ditaklukkan ikut `union` ke penakluknya pada tanggalnya dan entri sukunya berakhir (`to`) sebelum tanggal itu.
- **Swatch legend wash**: warna swatch baris "Realm colour" diambil dari piksel peta di dalam realm aktif pertama (bukan warna pin); disimpan di meta cache (`washcol`).
- **Warna polity tetap (2026-12-19)**: warna hash bisa bertabrakan (Angevin/Jin/Mongol sama-sama biru [70,100,150] = biru Prancis) sehingga wash terlihat berganti pemilik antarshot. Polity yang dibahas di lebih dari satu blok wajib warna tetap di `style.spec` semua config blok (Angevin merah [178,34,52], Great Jin oker [176,110,24], Southern Song hijau [34,110,60], Mongol Empire merah gelap [140,32,44]); densitas aktif 0,55 / nonaktif 0,20 tetap, yang berubah hanya terang, bukan identitas warna. Brittany = vasal (warna tuan [200,120,40]), Anjou bagian geometri Angevin (bukan polity terpisah).
- **Semantik wash abu + warna entitas tetap (2026-12-19, review sheet v3 N4)**: `grey` BUKAN penanda "tidak ikut peristiwa" — entitas yang masih hidup dan disebut/dituju peristiwa masuk `act` dengan warna entitasnya (Jin B15-08 tujuan utusan Song, England B20-04/05 subjek interdict, Kara-Khitans B13-06/07, Jin B17-18..20 tujuan utusan ke Zhongdu). Abu hanya sah untuk makna jatuh/hancur/tak aktif lagi, dan wajib penanda terbaca di frame yang sama (kartu/chip eksplisit, mis. B17-17 "Grey: Jin and Song, fallen to the Mongols"); abu tanpa penanda terbaca sebagai wash hilang/salah. Warna entitas tetap antar-shot/blok: satu entri `realm_palette` di semua 21 config, densitas saja yang membedakan act/latar; warna latar yang menabrak warna act (<60 RGB) di-repaint engine, jadi palet entitas yang sering berdampingan wajib berjarak >=60 RGB dari warna act tetangganya (Kara-Khitans tan lama menabrak Ghurid lalu tampil hijau B13-06/07; kini olive [124,142,62]). Warna entitas juga tidak boleh menyatu terrain pada densitas latar 0,26 (Great Jin oker pucat [210,150,70] hilang di B17-18..20, kini [186,104,26]; Rum teal pucat [104,164,164] terbaca abu-biru saat latar, kini [36,128,132] agar hue tetap terbaca pada densitas rendah; region tanpa wash latar tetap aturan Skipper 2026-12-16). Label komposit yang jatuh di wilayah anggota (ANGEVIN di atas Inggris) wajib `label_rename` di SEMUA shot yang labelnya jatuh di anggota itu, bukan satu shot contoh — flip antar-shot berurutan (B10-11/13/14/17) adalah cacatnya; ANGEVIN di Prancis barat tetap benar. Nama pin rakyat konsisten satu bentuk di semua blok (MONGOLS, bukan MONGOL/MONGOLS berganti).
- **Jendela override wash tidak boleh berhenti di tengah episode**: strip Aegea Rum lama berhenti 1209.9 sehingga wash Rum Cliopatria kembali menyentuh Aegea di snapshot 1210-1215. Override koreksi yang faktanya berlaku sepanjang sisa periode dipasang `to: 1300`; kota pesisir yang direbut di tengah periode (Antalya 1207, Sinop 1214) ditambah `union` kotak kecil bertanggal `from` desimal, dicatat perkiraan di `_nota`. Shot epilog kilas-maju (B21-10 Jin jatuh 1233-1234) wajib `year_dec` tahun peristiwanya, bukan snapshot blok.
- **Label/wash anakronis epilog & today (2026-12-19)**: shot frame masa kini ("today") memakai `"no_auto_labels": true` di data-shot agar label polity abad pertengahan tidak tampil; polity yang hancur di tengah rentang shot (Qara Khitai 1218) wajib pasangan override hapus wash + deny-list `not_after`; label polity yang hanya sah di sub-wilayah (Mamluk = Delhi/India utara) memakai `label_box` deny-list. Geometri Cliopatria yang tetap menutup wilayah yang sudah lepas (Angevin atas Normandia sesudah 1204) dipotong override subtract bertanggal; warna polity yang berganti nama geometri antar tahun (Angevin 1204 = England 1215) disamakan lewat `style.spec`.
- **Landscape** (Skipper 2026-12-18): lapisan terpisah `engine-block/landscape.py`, diaktifkan per blok lewat `style.landscape` di config (default MATI; `{"on": true}`); env `LANDSCAPE=1` menyalakan untuk contact sheet uji tanpa mengubah config. Isi: glyph gunung/bukit dari DEM mutlak (meter, bukan persentil per frame), rumpun pohon ilustratif tanpa nama + rumput stepa HANYA di war (Skipper 2026-12-19: region + tactical gunung saja tanpa pohon [ep1/riwayat; ep2+ pohon+gunung war saja]), sungai lebih tebal. Berlaku di region, tactical, dan war; war lebih tenang (alpha dan glyph kecil) agar blok pasukan, rute, dan label tetap paling jelas. Glyph tidak pernah menutup tag, pin, shield, blok pasukan, atau laut; gate `gates_qa.landscape_gate` (warn|fail) melaporkan `in_avoid_px`>0. Menyalakan flag mengubah kunci cache hanya blok itu. Wajib contact sheet dikirim ke Skipper sebelum dinyalakan di config blok mana pun.
- **Gaya glyph landscape**: `style.landscape.glyphs = "sketch"` memakai glyph tinta buatan sendiri (`landscape_sketch.py`) HANYA untuk gunung (puncak + rantai) dan rumpun pohon (pinus berundak, daun lebat bergelombang), sesuai pilihan Skipper; bukit dan rumput stepa tetap glyph default. Keadaan kini: `glyphs="sketch"` adalah default saat landscape menyala (`landscape.py`), render final ep1 menyalakan landscape lewat `LANDSCAPE=1`; config ep2 scaffold menyalakannya di config.
- **Alur uji**: setiap perbaikan diuji dengan contact sheet per pola (`ONLY_SHOTS=<shot> block_engine.py ... --no-video --sheet-frames`) dan file contact sheet dikirim ke Skipper sebelum render video. Preflight (`tools/preflight.py`) berjalan tanpa render.

## Belum tercakup (jangan diklaim selesai)
- Tahap video/audio sudah tervalidasi di ep1: episode penuh terakit final 1280×720 (59:52, −16,1 LUFS, QA PASS 2026-12-21; Blok 3+16 dirender ulang atas cacat fakta lalu dirakit ulang). Yang belum = vonis mata/telinga Skipper + publikasi, bukan validasi encode/audio.
- Resolusi final ep2+ = 1920×1080 (Skipper 2026-12-21 "720p kurang tajam" / "Oke boleh kunci"); tes/QC 960×540; ep1 1280×720 apa adanya. Rumah aturan assembly-and-delivery; antrean engine: skala layout 1080, contact sheet 1080, ukur waktu blok tes.
- Level war (`build_war18`): sudah terpasang dan 21 blok sudah dirender; gate ep2+ sudah dikeraskan (lihat §gate di bawah, uji 33/33).
- Border duchy Prancis masih proksi dari departemen modern (galat 20–30 km), belum dicek ke Droysen. B1-19 memakai peta dunia lama.
- Skrip perakit sudah diuji dengan paket produksi 1204 lokal (keluar dari repo 2026-12-21, aman di backup) dan zip Cliopatria dari repo; render dingin dari cache kosong baru diuji untuk satu shot (B1-15).

## Laporan akhir (satu pesan)
Commit repo yang dipakai, hasil tiga tahap (PASS/FAIL + baris yang gagal), waktu render dingin, daftar berkas yang hilang, dan semua penyimpangan dari perintah di atas.

## Riwayat update — arsip

Log update 2026-12-18 s.d. 2026-12-21 diarsipkan ke
`references/riwayat.md`. Aturan hidup yang lahir darinya dan tetap
mengikat: gate legend keras + legend basi FAIL; tag/label di-clamp di
frame dengan leader line; epilog `year_dec`; kilas balik/flash-forward
wajib `year_dec` sendiri dan gate `snapshot_pin` ERROR tanpa itu
(chip rentang: tentukan tahun adegan dari VO/caption, bukan ujung chip;
override hanya `snapshot_pin_ok` beralasan; uji negatif wajib sesudah
mengubah gate); panel fade 0,10 dtk; fade-in alpha mulai 0; nama subjek
event tidak dihapus dedup tabrakan; wash abu = wilayah jatuh + kartu
penanda; pohon dihapus dari tactical (gunung tetap ep1; ep2+ pohon+gunung tidak tampil region/tactical, data tetap, muncul war).
Aturan hidup dari update 2026-12-18 (diarsipkan utuh ke
`references/riwayat.md`): opasitas isi pohon terkunci 0.72–1.0 per
pohon, outline alpha 235 (`landscape_sketch.py` `forest()`), jangan
diturunkan tanpa perintah Skipper; war sketch = hutan jarang (grid
80, threshold 0.58), lereng curam → cliff hachures, dataran rendah →
marsh reeds; `label_box` di `data/label-deny-list.json` membatasi
LABEL polity ke kotak itu (wash utuh); region+tactical gunung saja tanpa pohon/rumput [ep1/riwayat; ep2+ pohon+gunung war saja]; header rail ep1: judul =
rentang tahun blok, subjudul = judul babak dari
`data/babak-rail.json` (config `rail.title/subtitle` hanya fallback),
ep2+ judul babak juga tampil menempel di selingan jeda napas
(story-and-shots), tetap bukan kartu babak tersendiri; arah rute
dicek `tools/audit_routes.py`, pasangan terverifikasi di
`data/route-direction-verified.json` (pasukan KE tempat yang
direbut, upeti KE tuan).

## Aturan still episode 2+ — penunjuk

Satu rumah aturan still episode 2+ ada di `story-and-shots`
§"Aturan still episode 2+" (panel terikat kata kunci VO; ep1 panel
560×315 dinamis, ep2+ uji panel besar di 1080p dan di war boleh
di bawah lantai 440; selingan fullscreen + tulisan singkat/quote
`teks_selingan` sebagai jeda napas antarblok (summary + transisi +
hening, field `jeda_napas_dtk`; pembeda jeda napas = quote +
judul babak tampil, Skipper 2026-12-21 14:41), ambang diagnosis,
variasi tempat,
`aksi_cerita` war).
Skill ini tidak menyalinnya; baca di sana. Episode 1 apa adanya, tidak
ada render ulang still.

Gate engine terkait — DIKERASKAN 2026-12-21 sesudah rakit final ep1
(`tools/preflight.py --episode N`; ep1 legacy warn, ep2+ ERROR; uji
negatif `tools/test_gate_ep2.py` wajib lolos): selingan (war
`aksi_cerita` ≤3 dtk sesudah kontak diizinkan, antarblok/statis
3–4 dtk), shield_kind/shield_pos ERROR, landscape war wajib ada +
overlap landscape FAIL di engine, still war wajib `aksi_cerita` enum,
jeda still >90 dtk wajib `alasan_jeda_still`, skema shot plan
(episode/babak/blok per shot, `still.jenis` enum, `teks_selingan`
pembuka blok + sumber quote), label periode anakronis terverifikasi
ERROR, subtitle cue >2 baris ERROR ep2+; panel terikat kata kunci VO
(`panel_kata_kunci`+`panel_start_dtk`, engine `still_in` memakainya)
= warning bila belum diikat; qc_*/cek masa/log-usage =
`tools/cek_qc_log.py --final` FAIL; loudness −16±0,5 FAIL di perakit,
subtitle rakit FAIL bila config `targets.subtitle_gate='fail'` (ep2+); subtitle A plakat perkamen font 24 + box A total lebar +30% 515x71 TERKUNCI ep2+ (Skipper 2026-12-22 21:17 'a ini bagus', 21:35 'Font buat 24' menggantikan 40px, 21:43 'A'; B tiap sisi +30% tidak dipilih) — config `style.subtitle_terkunci` 24 blok, renderer `mapstyle/subtitle_plakat.py`, gate `subtitle_plakat` ERROR ep2+; B/C tidak dipilih, border/inset/legend/timeline dikunci 21:26 (frame_furniture), world B parchment olive TANPA legend TERKUNCI 21:33/21:34 — config `style.world_parchment_terkunci`, renderer `mapstyle/world_parchment.py`, gate `world_parchment` ERROR ep2+; region 2000 A parchment penuh wash dosis +1 gradasi (koreksi Skipper 2026-12-23 11:09, menggantikan HARD H3 21:38/21:40); B olive/wash lembut tidak dipilih region, legend region tetap, tactical tidak diubah) — config `style.region_parchment_terkunci`, renderer `mapstyle/region_parchment.py`, gate `region_parchment` ERROR ep2+.
Frekuensi/%layar still tetap diagnosis, bukan gate angka.
Celah lolos-diam-diam ditutup 2026-12-21 (review Code Sonnet): exception
gate ep2+ ERROR (ep1 warn tercatat), blok tanpa config ERROR (termasuk
>21), plan kosong ERROR, `offset_global_dtk` hilang ERROR, selingan
pembuka blok wajib ada, quote segala bentuk kutip wajib sumber, jeda
still >45 dtk warn / >90 dtk wajib alasan, panel kata kunci kata utuh +
jeda ≤1 dtk ERROR bila dilanggar. Uji: `tools/test_gate_ep2.py`
(kontrol positif ep2 sah exit 0 + negatif tiap celah) dan
`tools/test_teks_selingan.py` (renderer tulisan selingan).

## Field gate episode 2+ (satu rumah nama field)

| Field | Letak | Arti / gate |
|---|---|---|
| `still.jenis` | shot_plan baris | enum `panel`/`selingan`/`tidak-ada`; shot pertama tiap blok wajib `selingan` ep2+ |
| `teks_selingan` | shot_plan baris pembuka blok | tulisan singkat di layar selama selingan pembuka, diarahkan jadi summary blok sebelumnya + transisi ke blok berikutnya (jeda napas, vonis Skipper 2026-12-21 14:07; quote terverifikasi boleh jadi bagian transisi); engine menggambarnya (Alegreya, pita bawah area peta); kosong = ERROR ep2+ |
| `jeda_napas_dtk` | shot_plan baris pembuka blok | durasi hening tanpa VO selama selingan jeda napas antarblok, **terkunci 3 dtk** (Skipper memilih A klip uji 2 JN4 2026-12-22 13:28 WIB, B 5 dtk ditolak; takaran visual tanpa VO/BGM, konfirmasi saat VO/BGM ada); kosong/nol = peringatan preflight ep2+, menyimpang dari 3 dtk tanpa `alasan_jeda_napas` tertulis = ERROR ep2+ gate `jeda_napas` |
| `quote` | shot_plan baris pembuka blok | quote terverifikasi yang tampil di selingan jeda napas antar-babak/antar-blok — bersama `judul_babak` pembeda fullscreen jeda napas dari fullscreen/still lain (Skipper 2026-12-21 14:41); kosong tanpa `alasan_tanpa_quote` tercatat = peringatan preflight ep2+ |
| `sumber_quote` (alias `teks_selingan_sumber`) | shot_plan baris pembuka blok | sumber/atribusi quote; wajib bila `quote` ada atau `teks_selingan` memuat kutip bentuk apa pun (`" “ ” ' ‘ ’ « »`), selain itu ERROR (quote tidak dikarang) |
| `judul_babak` | shot_plan baris pembuka blok | judul babak yang tampil menempel di selingan jeda napas (bukan kartu babak tersendiri); kosong = peringatan preflight ep2+; selingan non-pembuka yang memakainya juga diperingatkan |
| `panel_kata_kunci` | **data-shot** (sumber tunggal panel_*) | kata/frasa VO pemicu panel; wajib kata utuh di teks VO shot itu (bukan substring) |
| `panel_start_dtk` | **data-shot** | detik panel tiba di dalam shot; engine `still_in` memakainya |
| `panel_kata_kunci_dtk` | **data-shot** | detik kata kunci disebut di VO shot itu; wajib ada bila `panel_kata_kunci` ada, dan `|panel_start_dtk − panel_kata_kunci_dtk| ≤ 1` dtk, selain itu ERROR |
| `kontak_selesai_dtk` | data-shot | detik kontak war selesai; selingan war `aksi_cerita` tidak boleh mulai sebelumnya, maks 3 dtk |
| `aksi_cerita` | data-shot | enum `tembok-jebol`/`kota-jatuh`/`pemimpin-tewas-tertangkap`/`pasukan-kabur`/`perjanjian-menyerah`; wajib untuk still/selingan war ep2+ |
| `alasan_jeda_still` | data-shot / shot_plan baris | enum `war-gerak-rutin`/`napas-sengaja`; wajib bila jeda still >90 dtk (jeda >45 dtk = peringatan) |
| `offset_global_dtk` | shot_plan baris | offset global baris; hilang = ERROR ep2+ (jeda still tak terdeteksi) |
| `episode` / `babak` / `blok` | shot_plan baris (babak boleh per blok) | pohon episode→babak→blok→shot; hilang = ERROR ep2+ |

Field `panel_*` hanya di shot_plan (tidak di data-shot) = ERROR ep2+:
engine hanya membaca data-shot, jadi field di plan saja akan diabaikan
diam-diam. Scaffold ep2: `engines/atlas-chronicle-1258/` (24 config gate
fail, data kosong, Baghdad naskah terkunci v1.0 2026-12-21 15:47, jalan tanpa menunggu retensi; data/shot plan belum diisi). Perakit ep2: `assemble_full_episode.py --episode 2`
(default tetap ep1); pohon aset ep2: `build_asset_tree.py
--episode-dir engines/atlas-chronicle-1258`.

## Shield negara, river curve, border legend plakat subtitle, kota tanpa ring — TERKUNCI 2026-12-22 21:52 WIB, floral DIBATALKAN 22:07, legend sama box subtitle 22:08/22:10 WIB

Skipper: "Buat aturan shield negara juga. Riset dengan sungguh sungguh. Jangan sampai salah" + Abbasid shield "+" padahal Muslim + keterangan shield tidak perlu di legend + river bukan poligon tajam tapi curve + border legend dan inset floral (DIBATALKAN 22:07; legend kemudian sama seperti box subtitle 22:08/22:10, inset region=world border sama 22:24) + ring kota penting dihapus.

- Bentuk shield = token UI peta, bukan klaim coat of arms historis. Charge/emblem hanya bila terverifikasi untuk entitas+tanggal itu, sumber tercatat di registry `SHIELD_NEGARA` (label_hierarki); ragu/tidak ada bukti = shield polos warna dinasti terdokumentasi atau warna wash pihak.
- Salib bukan default (bug lama draw_shield_kecil selalu salib); salib hanya kekuasaan Kristen yang salibnya teratestasi spesifik. Bulan sabit bukan penanda Muslim generik abad 12–13. Elang Saladin/Zengid tidak terkonfirmasi sumber sejarah, jangan digambar. Teks syahadat bukan glyph shield kecil.
- Contoh terkunci: Abbasid hitam polos (warna dinasti/banner), Mongol putih polos (tamga Hulagu teratestasi koin tetapi bentuk belum diverifikasi dari gambar koin — jangan dikarang), Mosul polos warna wash (1257 di bawah Badr al-Din Lu'lu' 1234–1259 bukan Zengid; emblem tidak terverifikasi). Entitas+tanggal dicek sebelum emblem.
- Ukuran shield TIDAK berubah oleh aturan emblem ini (koreksi Skipper 2026-12-22 21:59 sesudah frame contoh sempat membesarkannya): w/h caller lama dipertahankan (frame region 2000 contoh 50×61 px/1080p), tanpa garis dalam baru; yang berubah hanya field/charge terverifikasi.
- Legend tanpa entri Shield; ikon event city cakram kastel tanpa ring; ikon river kurva mulus.
- River semua level curve mulus (Chaikin pada centerline sumber di landscape), bukan poligon/garis patah tajam; jalur tidak dipindah dari data sumber.
- Border legend: SAMA SEPERTI BOX SUBTITLE (Skipper 2026-12-22 22:08 "Buat bordernya mirip subtitle border", 22:10 "sama seperti box subtitle?") — plakat perkamen sudut membulat radius 8, garis luar sepia (116,84,50) 2px, garis dalam inset 4px radius 6 alpha 140, gradasi krem (250,242,222)->(232,214,178), bayangan lembut; bukan floral (dibatalkan 22:07), bukan polos persegi tajam. Lebar legend tetap persis inset 272 (pengecualian region 304, Skipper 22:31). Inset SAMA plakat subtitle juga (Skipper 2026-12-22 22:24 "Di map region berikan inset map world. Bordernya sama dengan border legend dan subtitle"): region inset parent=world pojok kanan atas 272x154 jarak 32px tepi dalam border, isi world B parchment olive + kotak merah wilayah region + tab WORLD, legend region tepat di bawah inset jarak 20px lebar tetap 272px persis inset kedua tepi sejajar, tinggi 100->112px ke bawah (Skipper 22:31 "lebarkan sedikit agar bagian bawah tidak terlalu nempel logo-logo", dikoreksi 22:34 "Ke bawahnya. Bukan sampingnya"; title32/baris30 padding bawah lebih lega; stack tidak menutup shield/label di bawahnya); border inset tactical/war/micro disamakan plakat subtitle (satu bahasa furniture legend/subtitle/inset), parent tactical=region, war=tactical asli, micro=war; config style.region_inset_world_terkunci + inset_border_pattern plakat-subtitle-radius8-garis-ganda-sepia, gate region_inset_world ERROR ep2+, renderer frame_furniture draw_inset_panel/INSET_PARENT; acuan region2000-inset-world-legend-tinggi112-20261222.png.
- Kota penting logo kastel cakram merah saja; ring dihapus seluruhnya.
- Gate `shield_river_floral` ERROR ep2+; config `style.shield_river_plakat_terkunci` 24 blok + episode yaml.

## Font river/sea presisi — TERKUNCI 2026-12-22 22:12 WIB

Skipper: "Sekarang letak font river dan font sea tolong dibuat lebih presisi". Ukuran font river/sea TIDAK berubah; yang dipresisikan hanya letaknya.

- Sungai: label dicari di banyak kandidat sepanjang busur centerline dan di DUA sisi garis, bukan hanya tengah busur. Sudut mengikuti rentang teks (fit lokal/PCA), segmen paling lurus dipilih, garis sungai tidak boleh memotong footprint glyph, jarak glyph ke centerline konstan (sekitar 6 px di 1080p), tabrakan dihitung pada poligon miring terhadap label kota/negara, shield, legend, inset, subtitle, dan label river/sea lain, dan seluruh label wajib di area aman di dalam border. Format "Nama R." wajib; label tanpa garis terlihat tidak ditampilkan.
- Laut: footprint teks + dua garis ombak adalah satu kesatuan. Bila mask darat tersedia, footprint wajib di air dan jarak ke pantai dimaksimalkan; anchor/sumbu dari data-shot adalah titik awal dan digeser secukupnya bila menyentuh darat. Seluruh footprint di area aman dan bebas tabrakan. Ombak digambar sejajar sumbu teks dengan offset tegak lurus yang benar pada sudut miring.
- Renderer: `mapstyle/label_hierarki.py` `tempat_label_sungai`/`tempat_label_laut` (+ konstanta `LABEL_RIVER_SEA_PRESISI`); region/tactical memasok land mask + kotak hindari + area aman, war memasok kotak hindari + area aman. Config `style.label_river_sea_presisi_terkunci` model `presisi-segmen-lurus-dua-sisi-footprint-air` di 24 blok + episode yaml; gate `label_river_sea_presisi` ERROR ep2+ menolak config/deklarasi `river_label_style`/`sea_label_style` yang menyimpang.
- Acuan visual: `~/workspace/your_files/region2000-label-river-sea-presisi-20261222.png` + contact sheet sebelum/sesudahnya. Pada acuan itu Dicle R. dipindah ke garisnya menuju Mosul, Tigris dilengkapi "R.", Gharraf Canal R. tidak lagi menabrak ABBASID, Talkeh R. tidak terpotong border, dan PERSIAN GULF pindah dari darat ke air teluk. Episode 1 apa adanya.

## Revert river, sea presisi disimpan — TERKUNCI 2026-12-22 22:24 WIB

Skipper atas acuan font river/sea presisi: "Revert untuk river. Untuk sea simpan". Bagian sungai pada seksi 22:12 di atas DIBATALKAN; bagian laut tetap berlaku penuh.

- Sungai kembali cara lama: anchor tengah panjang busur, sudut dari jendela busur ±70 px, offset tegak lurus 0,55× tinggi layer, kandidat fraksi 0,5/0,42/0,58/0,35/0,65/0,28/0,72 dipilih bebas tabrakan kota/label. Tidak ada lagi kandidat dua sisi/segmen lurus/jarak glyph konstan/poligon miring/area aman untuk label sungai. Format "Nama R." dan river curve tetap.
- Laut tetap presisi: footprint teks+ombak wajib di air bila mask ada, jarak pantai dimaksimalkan, anchor data-shot digeser secukupnya, area aman, bebas tabrakan.
- Renderer `tempat_label_sungai` dihapus, `draw_label_sungai` lama dipulihkan; `tempat_label_laut`/`LABEL_SEA_PRESISI` dipertahankan. Config `style.label_sea_presisi_terkunci` model `presisi-footprint-di-air-river-anchor-tengah-busur` 24 blok + episode yaml; gate `label_sea_presisi` ERROR ep2+ menolak deklarasi river presisi maupun sea tidak presisi.
- Acuan visual: `~/workspace/your_files/region2000-river-revert-sea-presisi-20261222.png` (label river piksel lama utuh, PERSIAN GULF di air). Episode 1 apa adanya.

## Judul atas region: babak + arc + nama blok — TERKUNCI 2026-12-22 22:41 WIB

Skipper: "di bagian atas region map ada babak, arc dan block name. Jadi misal babak 2 arc baghdad block diserang. Jadi judul atasnya Act 2. Baghdad: the fall of baghdad. Misalnya gitu. Aturan namanya di lock gitu ya".

- **Aturan nama persis: `Act {babak}. {Arc}: {Nama blok}`.** Contoh terkunci: **Act 2. Baghdad: The Fall of Baghdad**.
- Babak = nomor babak **angka Arab** (bukan Romawi naskah). Arc = benang/keluarga cerita blok itu. Nama blok = gerakan/peristiwa spesifik blok itu.
- Di judul atas **tanpa nomor blok, tanpa rentang tahun, tanpa judul babak puitis**; judul babak + quote tetap milik selingan jeda napas. Kapitalisasi nama tampil apa adanya dari data — jangan title-case otomatis (nama orang/tempat bisa rusak).
- Posisi/bentuk: plakat atas-kiri region map x88 y36 tinggi 64 px/1080p, lebar mengikuti teks + padding 32 px tiap sisi, tepi kanan maks x1528 (sebelum inset world x1560), font AlegreyaSC-Bold 34 px/1080p menyusut hanya sampai 24 px; nama lebih panjang dipendekkan di data, bukan font dikecilkan lagi. Plakat sama bahasa box subtitle/legend/inset (perkamen radius 8, garis ganda sepia, gradasi krem, bayangan lembut). Zona judul adalah keep-out label kota/negara/sungai.
- Scope vonis ini **region map ep2+ saja**; world/tactical/war/micro/still tidak diubah tanpa vonis Skipper. Episode 1 apa adanya. Ini menggantikan aturan lama "nama babak tidak tampil di frame peta biasa" khusus judul atas region.
- Renderer `mapstyle/frame_furniture.py` `judul_atas_region()`/`draw_judul_atas_region()`; config `style.judul_atas_region_terkunci` model `act-arc-blok-plakat-atas-kiri` format `Act {babak}. {arc}: {blok}` di 24 blok + episode yaml; deklarasi data-shot `judul_atas {babak, arc, blok, teks}` dengan teks persis format; gate `judul_atas_region` ERROR ep2+.
- Acuan visual: `~/workspace/your_files/region2000-judul-atas-act2-baghdad-20261222.png` (inset world + legend 272×112 utuh, Edessa tidak tertutup).

## Tiga perubahan judul atas + font legend/inset — TERKUNCI 2026-12-22 22:49–22:53 WIB

Skipper: "Tambahkan tahun fall of baghdad (1293)" (22:49) + border judul style referensi plat buku ornamental lalu letakkan di center (22:51) + "font dari legend dan inset samakan dengan font subtitle. Tapi sizenya sesuaikan. Jadi 3 perubahan ini lakukan" (22:53). Menggantikan posisi/bentuk judul atas 22:41 (atas-kiri plakat polos tanpa tahun); aturan babak+arc+blok tetap.

- **Format nama baru: `Act {babak}. {Arc}: {Nama blok} ({tahun})`.** Contoh: **Act 2. Baghdad: The Fall of Baghdad (1258)**. Tahun = tahun peristiwa blok itu dari data, tanggal ditulis jujur — perintah menyebut 1293, tetapi Baghdad jatuh 1258, jadi contoh/data Baghdad memakai 1258; tahun tinggal diganti dari data untuk blok lain. Tanpa nomor blok/rentang tahun/judul babak puitis; kapitalisasi apa adanya.
- **Border judul divider acanthus referensi Skipper 23:02 ("Pakai ini saja"), di CENTER atas:** ornamen simetris sepia-emas di **atas teks seperti semula**, bagian **bawah hanya garis lurus divider** (ornamen/cermin bawah dihapus, perintah Skipper 23:06 "Bagian bawah sisakan garis aja. Bagian atas seperti itu"), **tanpa border samping dan tanpa panel persegi** (panel scroll sudut 22:51 dan opsi pita tidak dipakai). Aset ornamen digenerate **sekali** sebagai karya original (`mapstyle/assets/divider-acanthus-sepia.png`, bukan salinan gambar referensi), teks + posisi dirakit **code di engine** (`draw_divider_title_panel`) supaya berulang persis tiap blok. Pusat x960/1080p, y8, tinggi 102 px, lebar teks + padding 90 px tiap sisi, tepi kanan maks x1528 sebelum inset world, font AlegreyaSC-Bold 34 px menyusut min 24 px, halo krem lembut hanya di belakang baris teks. Zona judul center adalah keep-out label peta produksi (label digeser, bukan judul digeser dari center). Acuan judul saja: `border-judul-divider-atas-garis-bawah-20261222.png`.
- **Font legend + inset SAMA Alegreya seperti subtitle, size disesuaikan:** subtitle Alegreya Regular 24 px (tidak berubah), legend judul Alegreya Bold 19 px, legend label Alegreya Medium 18 px, tab inset Alegreya Bold 15 px. Bukan Alegreya Sans lagi, bukan 24 px semua. Renderer `frame_furniture.furniture_font()` + konstanta `LEGEND_TITLE_FONT_PX=19`/`LEGEND_LABEL_FONT_PX=18`/`INSET_TAB_FONT_PX=15`.
- Scope region ep2+ untuk judul; font legend/inset berlaku furniture ep2+. Episode 1 apa adanya.
- Renderer `mapstyle/frame_furniture.py` `judul_atas_region(babak, arc, blok, tahun)`/`draw_judul_atas_region()`; config `style.judul_atas_region_terkunci` model `act-arc-blok-tahun-divider-acanthus-atas-garis-bawah-center` + `style.font_legend_inset_terkunci` model `alegreya-sama-subtitle-size-disesuaikan` di 24 blok + episode yaml; deklarasi data-shot `judul_atas {babak, arc, blok, tahun, teks}`; gate `judul_atas_region` + `font_legend_inset` ERROR ep2+.
- Acuan visual: `~/workspace/your_files/region2000-judul-center-ornamental-tahun-font-alegreya-20261222.png` + contact sheet sebelum–sesudah/zoom-nya.

## Lima level map terkunci — tactical apply region (Skipper 2026-12-22 23:09)

Region map dikunci; tactical apply semua paket region; world/region/tactical/war/micro satu bahasa furniture: border sobekan plat buku A, judul divider center `Act {babak}. {arc}: {blok} ({tahun})`, subtitle A Alegreya 24 y1029, inset parent asli 272x154 kanan atas, legend 272 di bawah inset font Alegreya tanpa Shield, tanpa timeline. World B olive tanpa legend/inset; region 2000 A parchment wash dosis +1 gradasi inset WORLD legend 272x112; tactical 1000 parchment/wash/judul/inset REGION/legend/font/subtitle/shield polos/tanpa ring sama region; war 350 generatif inset TACTICAL; micro 20 km generatif inset WAR, blok pasukan skala 0,70 (terkunci 2026-12-23 10:33/10:34, menggantikan 10 km). Config `style.lima_level_terkunci`, gate `lima_level` ERROR ep2+, acuan contact-sheet-lima-level-terkunci-20261222.png. Integrasi renderer produksi generatif/dot-block/border/inset asli belum selesai — jangan klaim beres.

## Regrading warna map acuan war/micro (Skipper 2026-12-22 23:19)

Skipper membalas contact sheet lima level terkunci: "Regrading warna mapnya. Acuannya adalah war map dan micro map". War 350 + micro adalah ACUAN warna (saat itu micro 10 km; zoom micro kini 20 km 2026-12-23 10:33, acuan warna tidak berubah) dan tidak digrade ulang. World/region/tactical digrade ke keluarga tan-sepia hangat war/micro: kanal B turun kuat, G turun sedang, saturasi + kontras naik lembut (parameter terkunci gain R 0,985 G 0,94 B 0,855, biru-dominan B 0,93, sat boost 0,18, kontras 1,06 pivot 0,65). Hue pembeda wash politik dipertahankan di dalam keluarga sepia (teal Abbasid tetap hijau-dominan, pink Zengid tetap merah-dominan, olive world tetap terbedakan); sungai/teal biru-dominan dilindungi sebagian; tinta label + titik merah kota tetap terbaca; plakat subtitle/legend/border+tab inset dilindungi tidak ikut digrade kasar; luar plat putih tetap. Isi inset parent ikut digrade (inset world di region, region di tactical, tactical di war; inset war di micro sudah acuan). Hanya dimensi WARNA MAP yang berubah — zoom, inset parent, legend, subtitle, shield polos terverifikasi, river curve, kota penting tanpa ring, sea presisi, border sobekan plat buku semua tetap terkunci seperti sebelumnya. Renderer `mapstyle/regrading_war_micro.py` (`grade_map_image`/`grade_frame`), config `style.regrading_war_micro_terkunci` model `regrading-acuan-war-micro-tan-sepia` acuan [war, micro] level_digrade [world, region, tactical] di 24 blok + episode yaml, gate `regrading_war_micro` ERROR ep2+ menolak deklarasi tanpa regrading/model lama. Acuan contact-sheet-lima-level-regrading-20261222.png + contact-sheet-sebelum-sesudah-regrading-20261222.png. Integrasi render produksi block_engine masih layout ep1 — fungsi grade + gate tersedia, jangan klaim jalur render produksi sudah memakai grade ini. Label ZENGID di Mosul masih salah entitas 1257 (Lu'lu'), tercatat produksi, bukan beres oleh regrading ini.
## Sea region = warna sungai war (Skipper 2026-12-22 23:24)

Skipper membalas contact sheet lima level regrading: "Bagian sea di region samakan warnanya dengan sungai di war map". Sea di region (Mediterania, Persian Gulf, strip Dead Sea) = (212,197,164) abu-tan pucat, median ribbon sungai Tigris frame war350 terkunci regrading (band x765-815 y120-380), menggantikan krem terang lama ~(240,220,178). Recolor diskalakan rasio luminansi piksel terhadap median sea supaya tekstur/kontur sea tetap; label sea biru (PERSIAN GULF), garis pantai/kontur gelap, wash pink pesisir, furniture/border/subtitle/legend/inset tidak berubah; inset world tidak diubah (perintah hanya sea region). Mask dari pemanggil: produksi land mask asli dataset, frame contoh polygon pantai kira-kira + kriteria terang sea (bukan mask produksi, jangan diklaim presisi pantai). Renderer `mapstyle/sea_region.py` (`recolor_sea_region`), config `style.sea_region_terkunci` model `sea-region-warna-sungai-war` warna [212,197,164] di 24 blok + episode yaml, gate `sea_region` ERROR ep2+ menolak model/warna sea menyimpang. Acuan region2000-sea-sungai-war-20261222.png + contact-sheet-sea-region-sungai-war-20261222.png (median sea inti (246,224,182)->(213,198,165), diff di luar polygon sea 0). Hanya dimensi warna sea region yang berubah; kunci lain tetap.

## Judul skala 90% di bawah border + sea kebiruan region/tactical (Skipper 2026-12-22 23:26 + 23:29-23:30)

Skipper: "Di tactical juga. Kunci." (23:26) lalu judul scale lebih kecil 10% dan letakkan judul mengikuti border agar tidak bertumbukan dengan border peta + "Sea kebiruan." (23:29-23:30). **Judul:** skala 0,90 menyeluruh dari judul divider sebelumnya — font AlegreyaSC-Bold 34->31 px, tinggi rect 102->92 px, padding 90->81 px, ornamen 48->43 px, pusat teks/garis diskala (63/86,4 px dari tepi rect) — dan digeser dari y8 (ornamen bertumbukan border floral atas di frame region2000-sea-sungai-war) ke **y62/1080p, di bawah tepi dalam border floral atas (~y56 terukur)**: ornamen y62-105, pusat teks y~126, garis bawah y~148, rect contoh Act 2 terukur x585-1335 y62-154, center tetap x960, tepi kanan maks x1528 sebelum inset x1560. Ornamen+teks+garis utuh di dalam area peta, tidak menyentuh border. Format tetap `Act {babak}. {arc}: {blok} ({tahun})`; prolog/epilog tanpa Act/arc: `Prologue: {blok} ({tahun})` / `Epilogue: {blok} ({tahun})`. Zona judul keep-out label: label kota/sungai di rect judul digeser ke bawah garis (contoh Maragheh region + Kirkuk tactical ke y172), bukan ditimpa judul. Renderer `mapstyle/frame_furniture.py` (`draw_judul_atas_region`/`draw_judul_atas_prolog_epilog`, konstanta `JUDUL_ATAS_REGION_SKALA/Y/TINGGI/FONT_PX/PADDING_X`), config `style.judul_atas_region_terkunci` model `act-arc-blok-tahun-divider-acanthus-atas-garis-bawah-center-skala90-bawah-border` skala 0.9 y_1080p 62 di 24 blok + episode yaml, gate `judul_atas_region` ERROR ep2+ menolak model skala lama y8 dan deklarasi teks menyimpang (Act maupun Prologue/Epilogue diterima persis format).
**Sea kebiruan:** menggantikan sea region = warna sungai war (212,197,164) 23:24. Sea **region DAN tactical** = **(172,196,201) pale blue-grey** sekeluarga parchment (B>R jelas), label sea biru (PERSIAN GULF) tetap terbaca, tekstur/kontur sea dipertahankan lewat recolor skala luminansi; label sea, garis pantai/kontur gelap, wash pink pesisir, furniture/border/subtitle/legend tidak berubah. **Inset parent ikut kebiruan bila sea-nya tampak** (inset adalah peta parent asli: inset world di region, inset region di tactical; tab inset utuh). Frame contoh tactical Baghdad map utama daratan semua — sea tidak tampak di map utama, sea-nya hanya di inset region, dicatat jujur bukan diklaim ada sea tactical utama. World/war/micro frame tidak diubah perintah ini. Mask dari pemanggil: produksi land mask asli, frame contoh polygon pantai kira-kira + kriteria terang sea (inset: mask laut sumber world / polygon region diskala ke inset), bukan mask produksi. Renderer `mapstyle/sea_region.py` (`recolor_sea_kebiruan`, bobot mode region/inset), config `style.sea_region_terkunci` model `sea-kebiruan-pale-blue-grey-region-tactical` warna [172,196,201] level [region, tactical] di 24 blok + episode yaml, gate `sea_region` ERROR ep2+ menolak model sungai-war lama/krem lama dan deklarasi sea_region_style/sea_style/sea_tactical_style menyimpang. Acuan region2000-judul-skala90-sea-kebiruan-20261222.png + tactical1000-judul-skala90-sea-kebiruan-20261222.png + contact-sheet-judul-skala90-sea-kebiruan-20261222.png (median sea inti region (246,224,182)->(175,197,201), inset world (243,214,159)->(173,197,200), inset region di tactical (232,228,209)->(184,203,203); frame 1920x1080 sudut luar putih). Hanya dimensi skala/posisi judul + warna sea yang berubah; kunci lain tetap. Label ZENGID Mosul masih salah entitas 1257 (Lu'lu'), tetap catatan terbuka, tidak beres oleh perubahan ini.
**Update sea lembut penuh + world parchment (Skipper 2026-12-22 23:40-23:43):** bercak keputihan tidak rata dekat subtitle/legend adalah patch clone persegi rantai frame contoh lama -- cacat, wajib bersih; produksi redraw dari data, patch persegi tidak boleh terbaca. Sea fill dilembutkan dikit (172,196,201)->**(188,206,209)** dan dibuat **penuh** di dalam mask (lubang krem/putih tekstur ikut terisi, hanya tinta gelap label sea + garis pantai/kontur dipertahankan, tekstur dikompresi rata), model `sea-kebiruan-lembut-penuh-region-tactical`, level **[world, region, tactical]** -- world parchment B olive sea-nya ikut kebiruan lembut penuh konsisten inset world di region. Median sea region (246,224,181)->(188,206,209), lubang krem dalam mask 113260->3693 dari 128799; world (245,216,160)->(188,206,209); inset world (188,206,209), inset tactical (192,208,209). Acuan region2000-sea-lembut-penuh-20261222.png + tactical1000-sea-lembut-penuh-20261222.png + world-parchment-sea-lembut-penuh-20261222.png + contact-sheet-sea-lembut-penuh-20261222.png. Gate `sea_region` menolak model/warna lama.

**Update sea wash opacity (Skipper 2026-12-22 23:50-23:52):** "Iya lembut tapi opacitynya kurangin dikit dan dibuat wash fill bukan solid fill" + cek fill laut. Sea world+region+tactical kini **wash cat air, bukan solid**: pigmen (172,199,217), opacity rata-rata **0,75** (variasi frekuensi rendah deterministik +-0,10 + pooling pigmen dekat pantai), tekstur parchment tembus (std luminansi inti sea region 6,15 solid -> 11,57 wash), hasil median region **(189,205,209)** B>R, inset world (190,203,202), inset tactical (190,207,215), world (191,204,203). Cek fill: cakupan tetap penuh di dalam mask -- 93,8% piksel terang sea B>=R, sisa krem 4,46% adalah highlight tekstur/tepi pantai (Dead Sea polygon contoh memuat tepi darat 15,9%, produksi land mask asli), label PERSIAN GULF terbaca. Model `sea-kebiruan-lembut-wash-opacity-region-tactical`, gate `sea_region` menolak model solid penuh lama. Acuan region2000-sea-wash-opacity-20261222.png + tactical1000-sea-wash-opacity-20261222.png + world-parchment-sea-wash-opacity-20261222.png + contact-sheet-sea-wash-opacity-20261222.png.

## Micro denah castle — bentuk TERKUNCI (Skipper 2026-12-22 23:33)

Skipper: "Micro denah castle", meneruskan 20:38 "20km. Tapi castle jangan berbentuk seperti itu. Building ada seperti denah". Castle/building di micro = **denah datar tampak atas**: footprint dinding keliling + menara persegi + gerbang + blok atap/footprint bangunan + jalan + jembatan datar. Bukan kastel piktorial 3D, bukan menara berdiri, bukan atap oranye berdiri seperti frame micro10 lama. Yang dikunci **bentuk denah** untuk micro di zoom berapa pun; **kunci zoom micro kini 20 km** (Skipper 2026-12-23 10:33 WIB "Micro ganti 20 km" + 10:34 "ukuran blok pasukannya kecilkan 30%", menggantikan 10 km e49cefa). Config `style.castle_micro_terkunci` model `denah-datar-tampak-atas-footprint-dinding-menara-persegi-gerbang-blok-atap-jalan` zoom_micro_km 20 + `war_micro_terkunci.blok_pasukan_micro_skala: 0.7` di 24 blok + episode yaml, deklarasi data-shot `castle_style` model yang sama (Blok 4 B4-09/B4-10, cam 20 km), gate `castle_micro`/`zoom_micro`/`lima_level` ERROR ep2+ menolak castle piktorial/deklarasi menyimpang/zoom micro 10 lama/skala blok bukan 0,70. Scale bar micro 0-2-4 km, inset micro = WAR. Komposisi micro 20 km: scene digeser supaya plain tidak separuh frame kosong (Blok4: base+denah geser barat 220px, Baiju rapat tepi barat Tigris, Hulagu timur, Kitbuqa selatan/tenggara; schematic BELUM VERIFIED). Acuan blok4-micro-20km-final-20261223.png. Acuan micro-baghdad-denah-castle-20261222.png + contact-sheet-micro-denah-castle-20261222.png (sebelum piktorial vs sesudah denah, furniture judul skala 90% di bawah border + inset WAR 272 + legend Alegreya + subtitle A). Posisi pasukan schematic BELUM VERIFIED. QA: frame micro dengan kastel berdiri = FAIL, denah datar terbaca dinding-menara persegi-gerbang-atap = lolos dimensi ini.

**Koreksi cara sea wash — masking selection land mask base (Skipper 2026-12-22 23:52-23:56, konsul Sonnet):** cara fill paksa di atas frame contoh jadi (polygon pantai kira-kira + heuristik warna piksel terang + recolor) SALAH dan dilarang sebagai jalur produksi; fungsi recolor dihapus. Sea wash world+region+tactical adalah layer dasar code map: masking selection persis `~land` dari land mask asli base map (DEM + carve selat), digambar di `mapstyle/kit.py:render_base(sea_wash=...)` sebelum garis pantai, `paper_texture`, label, dan furniture; builder base world ep2+ memakai `mapstyle/sea_region.py:sea_wash_layer(land_mask)` dari raster land mask asli sebelum label. Pigmen (172,199,217), opacity laut terbuka rata-rata 0,75, variasi frekuensi rendah, pooling dari jarak ke pantai asli, alpha darat wajib 0. Model `sea-wash-masking-selection-land-mask-base`; gate `sea_region` menolak model fill paksa lama. Frame contoh sea-wash-opacity hanya acuan target visual, bukan metode produksi.

### Empat perbaikan Opus (Skipper 2026-12-23 00:01, konsul Opus)

Skipper: world laut tidak kebiruan tapi berwarna+grading seperti micro; cara fill sea region/tactical salah; warna berbeda dekat box subtitle/legend salah masking lagi; border judul atas ditinggikan karena seperti di-scale ke bawah. Konsul Opus (brief+jawaban `produksi-1258/loop-micro-war/brief-opus-empat-perbaikan-20261223.md` + `opus-empat-perbaikan-20261223.md`): (1) World sea grading micro — inti sungai micro terukur Kowalski (212,195,163), pigmen wash world (201,185,157) opacity 0,75, `sea_wash_cfg(level='world')`, level kebiruan hanya region+tactical, inset WORLD ikut parent world asli. (2) Sea region/tactical jalur Sonnet benar: masking selection ~land land-mask asli di `render_base` sebelum pantai/tekstur/label/furniture; fill paksa frame jadi/polygon kira-kira/heuristik warna dilarang. (3) Bercak dekat subtitle/legend = tambalan clone + `harmoniskan_patch` di frame final (selection warna mengenai plakat krem); produksi wajib render dari base/data, builder tidak boleh membuka PNG frame contoh, tidak ada patch/harmonisasi sesudah furniture; bukti diff dengan/tanpa furniture = 0 di luar rect furniture+12px. Frame contoh rantai lama yang bercaknya terbakar tidak diklaim bersih — dibersihkan hanya dengan render ulang dari data (integrasi render produksi masih terbuka). (4) Judul atas ditinggikan: ornamen 43->58px aspek aset 1200x137 dijaga (resize non-uniform lama penyebab gepeng), rect tinggi 92->108 y62-170, pusat teks dy79, garis dy102,4, font31/padding81/skala horizontal 0,90/y62 tetap, keep-out label y62-182. Config 24 blok + episode yaml, gate `sea_region` menolak world kebiruan lama, gate `judul_atas_region` menolak model/tinggi gepeng lama.


## Perbaikan repo sesudah review skill editor (2026-12-23)

Skipper: "Oke perbaiki repo punya kita" sesudah review atlas dengan skill
editor (skor dokumen+frame ±7,5/10; polish sebelum assembly adalah pilihan
produksi Skipper karena assembly langsung membuat proses lama — kunci visual
di depan supaya produksi cepat, bukan kesalahan urutan).

- **Gate QC piksel:** `mapstyle/pixel_qc.py` memeriksa frame hasil render,
  bukan hanya deklarasi config: diff dengan/tanpa furniture di luar rect
  furniture+12px wajib 0 (patch/harmonisasi sesudah furniture tertangkap),
  rect label tidak beririsan inset/legend/judul/subtitle dan tidak keluar
  area aman border, sisa ring merah di annulus castle disc tertangkap,
  bercak patch persegi keputihan dekat subtitle/legend dilaporkan dengan
  bbox, sudut luar putih. Tes `tools/test_pixel_qc.py` sintetis bersih +
  negatif tiap cacat. Heuristik patch adalah temuan untuk mata, bukan vonis
  mutlak; QC menonton tetap wajib.
- **Gate elemen wajib anti lulus palsu (Lane C, vonis Opus 2026-12-23):**
  gate piksel juga mengecek elemen wajib yang HILANG per level, bukan hanya
  cacat: label wajib (region MONGOL EMPIRE/ABBASID/MOSUL/Baghdad, tactical
  MOSUL/ABBASID/Baghdad, war/micro Baghdad; timpa per shot lewat config
  `label_wajib_gate`), judul, inset tidak hitam/kosong, legend, kompas +
  scale bar war/micro; banner hanya region+tactical (Skipper 2026-12-23),
  world tanpa inset/legend/banner. Mode ketat default: elemen/label/banner/
  polyline sungai yang tidak dinyatakan renderer = ERROR
  `*_TIDAK_TERPERIKSA`, bukan PASS; mode longgar hanya diagnosis dan lognya
  ditolak preflight `--final`. Metadata renderer = dict `qc_frame(...,
  elemen=, label_nama=, label_rects=, banner_rects=, sungai=)` atau sidecar
  JSON `<frame>.qc.json` (skema di docstring `pixel_qc.py`); rect label
  wajib termasuk label sungai/sea supaya overlap Najaf/Kufa dan label di
  bawah plakat (Gharraf) tercek, polyline sungai + jenis ujung supaya
  sungai putus sebelum border tercek. Renderer yang belum menyediakan
  metadata itu membuat gate FAIL apa adanya sampai lane renderer mengisi.
- **Beat map terukur Blok 4:** `tools/beat_map.py` menghitung per shot kata
  VO, estimasi durasi rate repo, info baru, kepadatan label, cue BGM/SFX,
  peringatan pacing; hasil `data-shot/beat-map-blok04.json`. Alat
  ukur/diagnosis pra-VO, BUKAN gerbang dan BUKAN aturan Skipper; editing
  taste tetap [usulan uji, BUKAN aturan] sampai klip Blok 4 bersuara divonis.
- **Anti-basi:** `skills/map-timeline/ATURAN-AKTIF.md` indeks aturan aktif +
  daftar yang sudah digantikan/dibatalkan; bila konflik, kunci Skipper >
  ATURAN-AKTIF + config + gate > lapisan riwayat SKILL.md. String basi
  config dibersihkan (judul tinggi108, laut dasar ditandai digantikan sea
  wash); nama model subtitle lama tetap string gate, jangan ditafsirkan
  sebagai timeline hidup.
- **Data ZENGID/Mosul 1257 dikoreksi:** deny-list `not_after` 1233 + polity-override label MOSUL 1251-1259 shield polos wash; snapshot Cliopatria eksternal masih bernama Zengid Dynasty, koreksi lapisan repo.
- **Tes gate jalan dari mana saja:** `tools/test_gate_ep2.py` mengunci cwd
  ke engine-block (path font relatif tidak lagi gagal dari root repo).
- Belum beres, jangan diklaim: integrasi render produksi dari base/data
  kita (jalur fix terpisah), klip Blok 4 utuh ber-VO/BGM/SFX untuk vonis
  mata/telinga, retensi ep1.
