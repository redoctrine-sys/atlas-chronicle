# WORKPLAN (Ridho, 18 Des 2026 09.02 WIB)

## CODE
- C1. Pastikan commit mockup simbol kapal A-E ter-push ke branch terpisah, laporkan opsinya. Jangan render.
- C2. Pohon di laut Adriatik (Zara zoom-out): selesaikan diagnosa land mask, perbaiki di branch terpisah, cek blok lain.
- C3. Revisi simbol: setelah Ridho memilih, terapkan di engine untuk prolog serta Blok 1, 3, 8, 12, 21.
- C4. Lapisan medan war map (BARU): sungai, jalan, hutan, bukit. Pakai data Muse (data-medan-war fd7519b) dan modul medan M5. Perbaiki: label tumpang tindih, poligon hutan menutup tag ADRIANOPLE, jalan menembus pin. Frame contoh dulu sebelum render penuh.
- C5. Rerender blok terdampak C2, C3, C4. Sepakati dengan Kowalski siapa merender dan di mana dirakit; kalau seri, pilih yang lebih sederhana.
- C6. Review episode penuh dari Muse (C9b), minta saran Kowalski.
- C7. Kalau belum selesai: sisa audit still (C11) dan leader line Cairo/Damascus B1-01.

## MUSE (Kowalski)
- M11. Selesaikan render penuh (sekarang Blok 17). Jangan dihentikan.
- M12. Setelah M11: jalankan assembler dari engine-assembler-full, cek durasi, loudness, sambungan.
- M13. Saran ke Code soal simbol dan pohon di laut.
- M5. Modul medan war map (sungai, jalan, hutan, bukit) bersama Code di C4, push ke branch terpisah.
- M14. Ikut rerender blok terdampak sesuai kesepakatan C5.
- M9. Update wrapper skill Muse selagi CPU dipakai render.

## MENUNGGU RIDHO
Pilih simbol kapal; cara video penuh sampai ke Code; dengar BGM/SFX; 3 fitur medan yang ragu (hutan Adrianople, hutan Bouvines, jembatan perahu Gaillard).

## Aturan tetap
Putuskan sendiri soal teknis dan catat alasannya. Berhenti hanya untuk: hapus file/branch, push ke main, ubah aturan Ridho, keluar uang, konflik tak terselesaikan. Jangan ada yang menganggur. Jangan ganggu render M11. Push hanya ke branch terpisah (bukan main / claude/map-collage-events); fetch+rebase sebelum push.
