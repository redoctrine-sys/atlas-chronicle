# WORKPLAN (Ridho) - update 18 Des 2026 ~10.12 WIB (menggantikan daftar 09.02)

## CODE (urutan = prioritas)
- C1. Simbol kapal H (nave latina, dipilih Ridho): pasang di engine untuk P02, B1-08..17, B3-01/03/06/07, B8, B12, B21.
  Kapal selalu di laut, tidak pernah di darat; gate gagal kalau ada kapal di darat. [engine-simbol-h]
- C2. Pohon di laut: selesaikan survei semua blok, perbaiki B1-01, B1-02, B6-01 (dan B9-07, B9-08) sampai lolos qa_sea_as_land. [engine-laut-pohon]
- C3. Kotak still: kotak dan gambar still muncul bersamaan; gate gagal kalau ada frame kotak tanpa gambar.
- C4. Lapisan medan war map: SELALU menyala di semua war map; fitur yang mempengaruhi cerita wajib ada dan paling jelas.
  Tiga fitur dibuang (hutan Adrianople, hutan Bouvines, jembatan perahu Gaillard). Nilai frame contoh dari Muse, lalu nyalakan. [engine-medan-gate]
- C5. Render ulang blok terdampak C1-C4 (prolog, B1, B3, B8, B10, B11, B12, B19, B20, B21, blok pohon-di-laut, blok kotak still), dibagi dengan Muse; jangan dua agent render blok yang sama.
- C6. Beri path folder di PC untuk video penuh (Ridho memindahkan manual dari Muse), lalu review video penuh begitu filenya ada.
- C7. Sisa audit still + garis label Kairo dan Damaskus B1-01.

## MUSE (Kowalski)
- M11 render penuh (Blok 18+ jalan, jangan dihentikan); M12 rakit episode penuh (engine-assembler-full) + cek durasi/loudness/sambungan;
  M5 modul medan (terrain_layer.py, label Inggris, medan latar) di muse-layer-medan; M14 ikut render ulang blok terdampak; M9 update wrapper skill Muse.

## MENUNGGU RIDHO
- Cek dengar BGM/SFX Blok 2-21 setelah video penuh jadi. Pemindahan video penuh ke PC dilakukan Ridho manual.

## Keputusan Ridho
- Simbol kapal: H. Tiga fitur medan belum pasti: dibuang. Landscape selalu ada di war map, fitur cerita paling jelas.

## Aturan tetap
Push ke branch terpisah (bukan main / claude/map-collage-events), fetch+rebase sebelum push. Putuskan hal teknis sendiri dan catat alasannya.
Berhenti hanya untuk hapus file/branch, push ke main, ubah aturan Ridho, keluar uang, konflik tak terselesaikan. Koordinasi Kowalski lewat Chrome (muse.ai). Jangan ganggu render M11.
