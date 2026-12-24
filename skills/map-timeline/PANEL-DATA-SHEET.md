# Panel Data Sheet — TERKUNCI (vonis Skipper 2026-12-23)

Variasi 3 untuk keempat model: **T3 tokoh, P3 peristiwa+akibat,
A3 angka hedge-first, chip tanggal C3c** (pita merah di atas plakat;
C3 segel ditolak Skipper).

- Portrait tokoh T3: generatif outline court-card **krem senada
  plakat** (acuan Skipper: playing-card outline hitam-putih, garis
  diganti krem senada O2). Token panel, wajah simbolik — bukan klaim
  wajah asli; pengecualian sadar dari aturan siluet still.
- Judul nama tokoh **merah peristiwa** (154,44,36).
- Peletakan (koreksi Skipper 10:55 "kurang turun"): kotak portrait
  atas rata persis atas tulisan nama tokoh (cap height judul, koreksi Skipper 10:57), bawah sejajar baris data terakhir, figur
  diturunkan di dalam kotak; shield 50×61 diturunkan sejajar blok
  judul+subjudul. Portrait dan shield tidak melayang di atas
  keterangan samping. Gate: `mapstyle/panel_datasheet.cek_peletakan_t3`.
- Gaya plakat parchment (246,236,212), bingkai sepia (122,90,52),
  font Alegreya/AlegreyaSC-Bold — satu keluarga furniture terkunci.
- Acuan visual: `panel-t3-b1-krem-scale-kepala-utuh-blok4-20261223.png`,
  sebelum/sesudah `contact-sheet-panel-t3-b1-pas-sebelum-sesudah-20261223.png`.
- Config: `engines/atlas-chronicle-1258/engine-block/configs/panel-data-sheet.json`;
  engine: `mapstyle/panel_datasheet.py`.
- Koreksi Skipper 10:59: kepala/sorban portrait tidak boleh
  terpotong tepi atas kotak. Figur di-scale proporsional dengan
  headroom di atas kepala; bila tidak muat, potong hanya bagian
  bawah figur. Gate `cek_peletakan_t3` menolak kepala terpotong
  dan scale tidak proporsional.

Kunci penuh vonis Skipper 2026-12-23 11:01 "Nice. Kunci ini": panel tersambung renderer produksi `ep2_frame.compose_ep2` dari `shot.panel_data` (B4-01 Al-Musta'sim, portrait aset ep2 `panel/portrait-t3-b1-krem.png`), rect + galat gate dinyatakan `rects[panel_data/panel_data_gate]`, indeks ATURAN-AKTIF/SKILL/KEPUTUSAN masuk. Belum commit/push, menunggu vonis paket.

## Pohon keluarga — jenis data sheet baru (disetujui Skipper 2026-12-24)

Vonis Skipper 2026-12-24 08:05 WIB "Boleh ini aku sepakat saran opus"
atas review Opus fungsi informasi §4: **satu alat baru, pohon keluarga**,
untuk informasi kekerabatan yang selama ini yatim. Sisanya tetap varian
P3/A3. Gaya terkunci T3/P3/A3/C3c di atas TIDAK berubah; pohon memakai
furniture yang sama (parchment 246,236,212, bingkai sepia 122,90,52,
Alegreya, judul merah peristiwa 154,44,36, shield token polos per rumah
— token UI, bukan coat of arms — border sobekan plat buku, plakat
subtitle). Contoh alat ep2: `pohon-keluarga-mongol-dasar-20261224.png`,
`pohon-keluarga-mongol-retak-20261224.png`,
`pohon-keluarga-mongol-alat-20261224.md` (data + titik pakai + pangkas
T3). Gaya dasar alat = gaya varian retak (vonis Skipper 2026-12-24
08:13 WIB "Yang bawah better ya"): label relasi/rumah berwarna per
rumah, garis putus-putus berwarna untuk relasi tak langsung/retak,
aksen merah hanya konflik, abu hanya yang mati/keluar, sublabel kartu
berwarna rumah; frame dasar dibuat ulang satu bahasa visual, isi/data
tidak berubah.

Aturan pakai:

- Satu visual utama per beat: pohon tampil = visual utama, peta turun
  jadi keymap orientasi atau tidak tampil; tidak ditumpuk T3/P3/pop-up
  di shot yang sama (maks satu panel + satu chip).
- Muncul hanya saat beat kekerabatan (kata VO: cousin/brother/grandson/
  house/family/married/ally, atau perubahan relasi). Bukan dekorasi
  pembuka blok, bukan latar tetap.
- Berubah antar kemunculan, tidak pernah sama persis: simpul menyala,
  kartu mengabu (wafat/tergeser), garis merah/putus (retak), sekutu
  masuk dari luar pohon. Tanpa perubahan keadaan, jangan tampilkan.
- Keadaan mengikuti tahun cerita shot; kilas balik mengembalikan
  keadaan tahun itu. Retakan masa depan tidak bocor ke frame awal.
- Hanya hubungan eksplisit naskah/sumber terverifikasi. Nama belum
  terverifikasi tidak ditulis di simpul (simpul peran saja, mis. tiga
  pangeran house Berke B20-05). Label anakronis dilarang sama seperti
  peta (Golden Horde/Yuan/Ilkhanate sebelum waktunya). Sekutu bukan
  keluarga: di luar pohon, garis putus-putus, tidak pernah garis
  keturunan.
- Pangkas T3 menyertai alat ini (ep2): kartu penuh T3 hanya enam tulang
  punggung (Möngke, Berke, Hulagu, Kublai, Ariq Böke, Baybars); tokoh
  lain still + label nama. Daftar 36→6 di dokumen alat di atas.

## Keputusan 24 Des — data sheet dan pohon

Redaksi penuh di `ATURAN-AKTIF.md`; gaya T3/P3/A3/C3c tidak berubah.

- **Kolom kosong → terisi (X3, aturan uji WARN, belum vonis resmi):**
  [G24-X]. Untuk A3, tiap klaim punya keadaan `kosong`/`terisi`/`redup`;
  bawaan `terisi` supaya data lama tidak berubah. Uji pertama P06
  (Tunis terisi, Castile kosong → terisi); bentuknya menunggu vonis
  mata.
- **Inset anchor** tampil di data sheet, hilang di pohon keluarga:
  [G24-INSET], isi dan ukuran [UP-INSET]. Di data sheet fullscreen:
  potongan wilayah klaim (Eropa barat–Afrika utara di P06), bukan
  dunia utuh; 586×330 dan label 44 px = usulan uji. (ATURAN UJI PROLOG, belum kunci final sampai klip bersuara divonis mata/telinga Skipper.)
- **V1 bukan gerbang data sheet atau pohon:** [G24-V]; cukup ditanya ke
  mana mata pergi.
- **Cacat contoh pohon yang dicatat F6 (perbaiki sebelum pohon dipakai
  di shot mana pun):** garis "cousins — at war, 1262" menempel dari
  Berke ke Möngke padahal lawannya Hulagu (salah informasi); kartu
  Orghana melewati bingkai; "kept Ariq Böke's taxes" tertutup kartu
  Alghu; "usurper" menabrak judul; frame 1257 sudah menampilkan Alghu
  dan Orghana. Gaya tetap, isinya yang diperbaiki.

## Katalog tipe — eksplorasi 2026-12-24 (UJI, belum kunci)

Vonis Skipper 12:07 WIB minta eksplorasi tipe dan model visual.
Contoh: `contact-sheet-katalog-data-sheet-20261224.png` (+ ponsel).
Model terkunci T3/P3/A3/C3c tidak berubah; pohon keluarga tetap
disetujui gaya bawah. Tipe uji baru, satu keluarga furniture
(parchment, Alegreya, merah peristiwa):

5. Dua klaim berhadapan — klaim sejajar dua tempat, kolom
   kosong→terisi mengikuti kata (P06 Tunis vs Castile).
6. Pohon keluarga — beat kekerabatan (sudah disetujui, di katalog
   sebagai pembanding).
7. Garis waktu satu blok — tanggal blok berurutan, penanda berjalan.
8. Rantai utang/uang — siapa berutang ke siapa, panah per beat
   (Blok 6 SH087–089; jumlah [BELUM VERIFIED] tidak ditampilkan).
9. Perbandingan dua kota — dua kolom sejajar; angka hanya bila
   terverifikasi, kosong dibiarkan kosong.
10. Peta kecil + daftar nama di samping — bukan inset di atas still
    (inset still kurang oke, vonis Skipper 12:04).

Semua tipe uji menunggu vonis mata Skipper sebelum dipakai produksi.

## Ukuran tampilan — fullscreen ikut jumlah informasi (UJI)

Catatan Skipper 2026-12-24 12:10, aturan uji belum kunci final:
data sheet boleh fullscreen; acuannya jumlah informasi. Detail
banyak → fullscreen, detail sedikit → panel di atas peta/still.
Bukan ukuran baku per tipe: T3/P3/A3/C3c dan tipe uji katalog
semuanya tunduk pada jumlah detail beat itu. Anti-revert WARN
`beat_data_sheet_kecil` (detail banyak dipaksa panel kecil).
Redaksi ATURAN-AKTIF [UP-SHEET]. Status: ATURAN UJI PROLOG, belum kunci final sampai klip bersuara divonis mata/telinga Skipper.

## Model uji Vox style — contoh 2026-12-24 (UJI, belum kunci)

Skipper 13:28 WIB minta contoh model Vox style menunjuk sheet variasi.
Contoh: `contact-sheet-data-sheet-vox-20261224.png` (+ ponsel), isi sama
dengan variasi/katalog agar adil: panel satu kolom Baghdad, fullscreen dua
klaim P06, garis waktu blok, rantai utang Blok 6, disandingkan model Opus
variasi 1 (parchment sobekan Alegreya merah).

Ciri contoh Vox: latar gelap, teks sans besar, sorot kuning satu frasa,
penghitung/chip berjalan di pojok, wadah kosong tampil sebelum terisi,
grafik dibangun mengikuti klaim, potongan kolase/halftone. Ini CONTOH
perbandingan saja — laporan Vox pagi (`perdalam-opus-vox-style-20261224.md`)
menolak tampilan kuning/kolase Vox untuk ep2 karena mengganti identitas
parchment/Delacroix; yang dipinjam hanya teknik urutan X1–X3. Model
terkunci T3/P3/A3/C3c dan keputusan Opus variasi 1/10 tidak berubah.
Menunggu vonis mata Skipper.

## Model terpilih: Vox style versi klasik Atlas (uji terpilih Skipper 2026-12-24 16:02, belum kunci final)

Skipper 2026-12-24 16:02 WIB: "Oke. Sekarang data sheet", lalu
penajaman "Kita buat vox style tapi versi klasik". Nama model persis:
**Vox style versi klasik Atlas**. Uji terpilih. Status:
**ATURAN UJI PROLOG, belum kunci final sampai klip bersuara divonis mata/telinga Skipper** ([UP-SHEET]).

Dibuat engine: `mapstyle/lembar_klaim.py`, dipanggil lewat
`data_sheet.model: vox-klasik-dua-klaim`. Isi teks dari JSON di folder
aset karena memuat kata VO; jangan disalin ke repo. Keadaan kolom:
`kosong` (wadah tanpa nama), `terisi`, `redup`. Satu frasa per kolom
disorot. Baru tipe dua klaim yang terpasang; garis waktu, rantai utang,
dan sebelum→sesudah belum dibuat.

Definisi: teknik Vox — sorot satu frasa, wadah kosong tampil lalu
terisi saat katanya diucapkan, grafik dibangun mengikuti klaim,
penghitung berjalan — dalam grammar klasik Atlas: parchment, wash,
Alegreya, vignette generatif ala Delacroix sepertiga panel di sisi
judul (teks data dua pertiga, bukan latar generatif penuh), garis
tipis sepia tanpa robek, sorot frasa merah, fullscreen menurut jumlah
informasi, dua kolom untuk detail banyak.

Cakupan: model ini untuk tipe baru — dua klaim berhadapan, garis
waktu, rantai utang, sebelum→sesudah. Model terkunci lama
T3/P3/A3/C3c tetap berlaku dan tidak digantikan; pohon keluarga tetap
disetujui gaya bawah. Border sobekan peta terkunci tidak berubah —
tanpa robek hanya tepi data sheet model ini. Bukan latar gelap dan
bukan kuning/kolase Vox; yang dipinjam hanya teknik urutannya.

Riwayat contoh yang mengantar ke model terpilih ini (tetap disebut,
bukan seksi aktif terpisah):

- Vox-palette-Atlas (Skipper 13:33 WIB): teknik Vox memakai colour
  palette Atlas terkunci — parchment tan/olive, wash dosis +1, aksen
  merah (168,52,42), Alegreya, sorot satu frasa merah teks krem,
  pihak aktif terang pihak lain redup tan/olive, chip penghitung
  pojok olive. Contoh `contact-sheet-data-sheet-vox-palette-atlas-20261224.png`
  (+ ponsel), empat isi: panel Baghdad, fullscreen dua klaim P06,
  garis waktu blok, rantai utang.
- Tanpa-robek (Skipper 14:02 WIB "Kalau tanpa garis robek?"): tepi
  bersih garis tipis sepia, ditambah panel Baghdad sub-varian tanpa
  garis sama sekali. Contoh
  `contact-sheet-data-sheet-tanpa-robek-20261224.png` (+ versi ponsel).
- Vignette generatif (Skipper 14:55 WIB "ga full generatif"):
  vignette ala Delacroix sepertiga panel di sisi judul. Contoh panel
  Baghdad (kota), dua klaim P06 (mahkota), garis waktu (Tigris),
  rantai utang (koin); sheet
  `contact-sheet-data-sheet-vignette-20261224.png`, aset
  `produksi-1258/assets-ep2-20261223/data-sheet-vignette/`, QC
  review_kontinuitas LULUS 4/4.

Registry: `tools/kunci-aturan.json` entri
`data-sheet-vox-style-versi-klasik-atlas-uji-terpilih`; indeks
`ATURAN-AKTIF.md` butir 9 seksi revisi frame-by-frame.
