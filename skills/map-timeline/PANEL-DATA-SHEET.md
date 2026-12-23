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
