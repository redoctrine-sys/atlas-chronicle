# Keputusan: Panel Data Sheet Variasi 3 Terkunci

Vonis Skipper 2026-12-23: condong variasi 3 keempat model, C3 segel
tidak disukai → chip **C3c** dipilih; judul nama tokoh merah;
portrait tokoh generatif outline court-card (code-drawn ditolak
"jelek"), B1 profil+tongkat dipilih, garis hitam diganti krem senada
O2; 10:55 portrait B1 dan shield kurang turun → diturunkan pas
sejajar keterangan samping, sesudah itu panel dikunci.

Terkunci: T3 tokoh (portrait B1 krem, judul merah), P3 peristiwa,
A3 angka hedge-first, C3c chip tanggal. Detail aturan di
`skills/map-timeline/PANEL-DATA-SHEET.md`; engine
`mapstyle/panel_datasheet.py`; config `panel-data-sheet.json`.
Belum commit/push saat dokumen ini ditulis (menunggu vonis paket).
Indeks ATURAN-AKTIF/SKILL/KEPUTUSAN masuk 2026-12-23 sesudah lane klip uji selesai.

Koreksi Skipper 10:57: tepi atas kotak portrait rata persis dengan
atas tulisan nama tokoh (AL-MUSTA'SIM, cap height judul y=237 pada
contoh 1080p; kotak portrait [80,237,265,530]), bawah tetap sejajar
baris data terakhir. Gate `cek_peletakan_t3` menolak atas portrait
yang tidak rata tulisan nama.

Koreksi Skipper 10:59: "Bukan dipotong kepalanya. Di scale. Atau
potong bagian bawahnya" — portrait B1 di-scale proporsional,
kepala/sorban utuh dengan headroom, potong hanya bagian bawah
figur. Acuan: `panel-t3-b1-krem-scale-kepala-utuh-blok4-20261223.png`.

Kunci penuh vonis Skipper 2026-12-23 11:01 "Nice. Kunci ini": panel tersambung renderer produksi `ep2_frame.compose_ep2` dari `shot.panel_data` (B4-01 Al-Musta'sim, portrait aset ep2 `panel/portrait-t3-b1-krem.png`), rect + galat gate dinyatakan `rects[panel_data/panel_data_gate]`, indeks ATURAN-AKTIF/SKILL/KEPUTUSAN masuk. Belum commit/push, menunggu vonis paket.
