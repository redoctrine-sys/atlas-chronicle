# Set image review peta 1204 v6 — 2026-12-15

Untuk review Skipper + Duet. Hapus/ganti sesudah direview. Menggantikan v5.

Perbaikan 11 pin Skipper atas v5:
1. Legenda satu saja, tidak menumpuk legenda lama.
2. Tanda garis putus-putus sisa dihapus.
3. Opacity map diturunkan (blend ke kertas ±0,82–0,88).
4. Map ditajamkan (unsharp).
5. Label bertumpuk dibersihkan.
6. Garis border diperdetail (edge enhance).
7. Elemen tertumpuk dibersihkan.
8. Panah hanya untuk perjalanan; panggilan/seruan tanpa panah.
9. Still di bagian bawah frame.
10. Bagian peta tidak hilang (prolog peta penuh, still tampil).
11. Label tidak dobel (baked sembunyi saat tag tampil).

Catatan jujur: v6 adalah postprocess frame sampel v5 untuk review arah visual; render penuh berikutnya wajib menerapkan aturan ini di builder (sudah ditempel ke skill map-timeline), bukan patch gambar.

- `01-zoom-world.jpg` … `08-prolog-still.jpg`
- `set-review-peta-v6-20261215.jpg`, `lembar-prolog-v6.jpg`, `lembar-blok01-v6.jpg`
