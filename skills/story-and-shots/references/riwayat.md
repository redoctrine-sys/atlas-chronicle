# Riwayat versi story-and-shots (arsip, bukan aturan berlaku)

Dipindah dari kepala SKILL.md 2026-12-21 (review Code Sonnet repo,
perintah Skipper): changelog DIGANTIKAN tidak lagi di badan skill.
Aturan hidup dirumuskan di badan SKILL.md; bila berbeda, badan menang.

v1.1.5 (2026-12-15, sisa review Duet 132362e): panel still kanonik **560×315 posisi dinamis per shot** (keputusan Skipper 2026-12-20, menggantikan bawah-kiri/830×467 lama); catatan ukuran lama di bawah bertanda digantikan.

v1.1.4 (2026-12-15, review Duet e5d2897 + aturan v4): prioritas keputusan Skipper 15 Des > matriks map-timeline L33(0) > teks lama. Region/taktis tanpa blok pasukan, shield dua opsi negara-ibu-kota/pasukan-mengikuti (tokoh tanpa aksi tidak sah); blok hanya battle; panah boleh region/taktis/pertempuran maks 2/pihak di battle, dilarang world/prolog; rel penuh; arsir hanya sengketa, vasal sewarna tuan redup; panel kanonik 830×467 [DIGANTIKAN v1.1.5: 560×315 posisi dinamis per shot]; label pin 14,625 px, label AI minimal 14 px tampak; detik = kata ÷ 2,4 sebelum VO ada; trigger taktis/perang ≥2 baris berurutan; gerakan level termasuk pan. Ambang [T] ikut map-timeline v0.3.47.

v1.1.3 [DIGANTIKAN v1.1.4] (2026-12-15, aturan visual per blok Duet v3 disaring keputusan Skipper): **KEPUTUSAN SKIPPER MENANG (2026-12-15):** atas semua saran Duet/Opus/skill lama. Panah serangan/rute jalur asli **boleh region, taktis, pertempuran; dilarang world map/prolog**. Prolog tanpa bendera/perisai/panah. Rel timeline **penuh** selama arc (tidak menyusut jadi tahun pojok). Label tempat **14,625 px @1280** di samping pin (vonis mata Skipper mengalahkan standar ponsel ±20 px). Arsir **hanya tanah sengketa** (Normandia ya, Khwarezm tidak); vasal wash warna sama tuan opacity rendah; warna label = wash wilayah (THE CATHARS kuning). Blok region/taktis wajib **region map terkunci basis-v4**, semua wilayah berwarna. **Blok pasukan hanya di battle** (3–8 blok/pihak sebanding angka bersumber, 1 blok=1 kompi); region/taktis tanpa blok peleton, gerak ditunjukkan panah + cincin/X. Satu label aktif, tetangga redup; satu perubahan yang bisa disebut namanya per shot peta.
Tiap baris VO ditandai MANUSIA/MASSAL/WILAYAH/TITIK/GERAK/TEMPUR/GLOBAL/ANGKA/KEMBALI/NAPAS, lalu diputuskan berurutan level peta → still/fullscreen → animasi → legenda → keterangan, dengan trigger map-timeline kini (panel 560×315 dinamis terikat kata kunci VO ep2+, fullscreen hanya selingan 3–4 dtk antarblok/shot statis ≥12 dtk + war beraksi maks 3 dtk ep2+, taktis ≥2 baris berurutan, battle ≥2 baris berurutan+kontak+manuver bersumber). Ledger anti-template tetap.

v1.1.2 (2026-12-15, diadaptasi dari GeoStory Studio Pack v2.2, ditulis ulang; paket tanpa lisensi, tidak ada kode/teks/aset yang disalin; berlaku episode berikutnya, pilot 1204 tidak diubah): **ledger anti-template per beat** — tiap shot dicatat dalam ledger berisi waktu | kata pemicu VO | kejadian fisik di layar | kamera | highlight | sfx. Dua shot bertetangga tidak boleh sama persis dalam tiga hal sekaligus: kamera, transisi, dan komposisi. **Gate gagal:** pasangan shot tetangga identik kamera + transisi + komposisi = shot plan gagal, ubah salah satu sebelum render. Tempo "kejadian visual baru tiap ±2 detik" dari sumbernya sengaja TIDAK diambil karena bertabrakan aturan zoom tenang kita.

v1.1.1 (2026-12-14, review Opus 02:50 §9): level 3–4 = taktis/pertempuran ±60–100 km; pertempuran border putus-putus wajib, hanya wash dilarang; kontrak `mt` mewajibkan level zoom + kanvas + alasan + lint; token panji lama diganti shield dua opsi region/taktis dan blok battle; wash dibatasi cakupannya per level; leader line hanya label polity dunia. Versi mulai dicatat di judul pada v1.1.0 (2026-12-14, catatan Skipper pilot 1204): ditambah aturan shot plan Atlas Chronicles — shot plan per baris, 4 level zoom per event, simbol regional shield dua opsi (blok hanya battle), pertempuran tanpa wash (blok volume datar, perisai leader, X kontak tanpa border putih), panah regional berkepala menyambung, label tanpa garis penunjuk, tirai babak, dan still hanya tokoh bernama wajahnya disembunyikan, figuran anonim boleh berwajah. Sebelumnya skill ini belum bernomor versi.

## Pindahan peringkasan aman 2026-12-21 (arsip, bukan aturan)

Dipindah dari badan SKILL.md supaya badan hanya memuat aturan hidup;
aturan/target/status usulan tetap di badan dengan labelnya.

- **Audit monetisasi pilot 1204 (2026-12-17):** slot still kosong
  abu-abu `war_contact_b10.png`; hitungan terverifikasi 133 still
  (74 png, 57 webp, 2 jpg), semuanya lolos cek frame kosong, bukan
  sampel. Baris kekerasan 1204: B4-11, B7-19, B8-13, B8-20/21,
  B11-18, B15-14, B16-11/12, B17-19, B21-05 — contoh, bukan daftar
  tetap. Catatan lama untuk Code (bukan skill ini): typo rail kanan
  "1204 Chateau Gaillard," koma menggantung — teks engine/config.
- **Kasus pemicu audit kelengkapan arc:** persiapan 1258 Baghdad
  2026-12-21 — verifikasi 66 event lama selesai, tetapi Skipper
  menangkap bahwa penelusuran arc belum setelusur episode 1 dan
  mungkin ada yang terlewat.
- **Keadaan skema per 2026-12-21 (sesudah lane A):** plan pilot
  bersarang `blok[].shots[]` dengan `babak` di tingkat blok dan
  `proyek` di tingkat atas; `year_dec` hidup di data-shot per blok.
  Field pohon `episode`/`babak`/`blok` per shot, `still.jenis` enum
  panel/selingan/tidak-ada, `teks_selingan` pembuka blok, dan field
  gate lainnya ditegakkan preflight (ERROR ep2+, ep1 legacy warn;
  uji `tools/test_gate_ep2.py` 33/33). Nama kode field gate ep2+:
  `alasan_jeda_still`, `quote`, `sumber_quote` (alias
  `teks_selingan_sumber`), `judul_babak`, `kontak_selesai_dtk`,
  `panel_kata_kunci`, `panel_start_dtk`, `panel_kata_kunci_dtk`,
  `aksi_cerita`. Scaffold ep2: `engines/atlas-chronicle-1258/`
  (24 blok, gate fail, belum terkunci).
- **Riwayat thumbnail/logo ep1:** vonis Skipper 2026-12-21 atas
  thumbnail v1 dan logo perkamen (cheesy/kuno); thumbnail v3 tanpa
  "First" menggantikan thumbnail lama E v7 (judul tetap "First
  Fell"); logo channel modern flat disetujui Skipper 2026-12-21
  ("logo okedeh").
- **Angka audit panel ep1 (audit Code, patokan vonis 13:40 WIB):**
  155 shot berpanel dari **335 shot Blok 1–21** (denominator audit
  panel; total episode **347 shot** termasuk 12 shot prolog — jangan
  menulis 155/347 untuk patokan ini), panel saja ±30% waktu layar,
  2,59 kemunculan/menit, median jeda antar-panel 12 dtk; fullscreen
  37 selingan (21 antarblok + 16 shot ≥12 dtk, ±136 dtk) = 3,8%
  waktu layar, jadi panel+selingan ep1 ±34% waktu layar.
- **Kasus Blok 20 ep1:** Blok 20 terpanjang (289 dtk) diletakkan
  paling akhir sebelum epilog, dan kluster rencana dua front +
  silsilah Ferrand–Joan–Baldwin jatuh di menit 52:41–53:53,
  berimpitan jeda antar-panel terpanjang — titik rawan skip
  tertinggi.
