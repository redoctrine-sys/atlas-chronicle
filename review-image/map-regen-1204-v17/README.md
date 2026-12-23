# Set review peta 1204 — v17 (revisi atas v16)

Isi sama dengan v16 (lihat `../../arsip/review-image-v16/README.md` untuk metode, batas data, atribusi dan cara menjalankan ulang).
v16, v15, Set lama `referensi-terkunci` DITOLAK Skipper 2026-12-16, diarsip di `arsip/docs/review-image/referensi-v12-ditolak/`; peta dunia v4 tidak disentuh.

## Perubahan v17
- Region: semua simbol medan (pohon, bukit, gunung) dihapus. Border setengah lebar v16; opacity 0,7 (aktif) dan 0,35 (non-aktif). Wash tetap 0,20/0,55.
- Taktis: hijau pohon ~40 % kurang jenuh (ke zaitun keabuan), outline cokelat-abu tipis opacity 0,4, pohon dikelompokkan jadi gugus hutan rapat.
- War: warna/outline pohon sama dengan taktis; tumpukan batu dihapus; ikon bukit dan gugus gunung tinta samar (opacity 0,5) di tanah tinggi/tebing dari DEM, ditempatkan lebih dulu sehingga hachure/pohon menghindarinya.
- Metrik: `metrics_v17.json` (war: 10 gugus gunung, 45 bukit, 256 hachure, 55 gugus pohon, 0 batu; 0 piksel simbol menimpa label/unit; 0 sampel jalur peleton di sungai; MP4 deterministik).

> Salinan di branch aktif sejak 2026-12-21 (dari `claude/map-collage-events`) atas keputusan Skipper; file mp4 uji tidak ikut disalin (repo publik tanpa mp4 belum rilis).
