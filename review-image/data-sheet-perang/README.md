# Contoh visual — data sheet perang (2026-12-16)

Model visual aturan data sheet perang: `map-timeline` SKILL.md §23 (isi,
waktu, gerbang) + `map-creator` SKILL.md §4.16 (styling/posisi). Frame
1280×720 gaya kertas v4 sederhana (Python/PIL), menunjukkan posisi relatif:
data sheet kiri atas area peta (x 24–464, y mulai 72), still 560×315 kiri
bawah, rel kanan 160 px, legenda di bawah timeline bar, skala kanan bawah,
band subtitle bawah. Formasi blok (3–8 per sisi, hanya war map) + perisai
pemimpin dibingkai di kanan sheet.

- `01-adrianople-1205-pra-kontak.png` — keadaan A: judul, tanggal
  14 April 1205, dua kolom pihak + komandan (Baldwin of Flanders / Louis of
  Blois vs Kaloyan with Cumans), baris Strength.
- `02-adrianople-1205-pasca-kontak.png` — keadaan B sesudah ✕ kontak:
  baris Casualties + Captured/killed ("Baldwin taken alive · Louis
  killed"). Sheet keadaan A hilang saat kontak; keadaan B masuk pada kata
  korban/hasil di VO.
- `03-bouvines-1214-pra-kontak.png` — keadaan A: 27 July 1214 near Lille,
  Philip vs Otto/Ferrand/Renaud.

**Angka tidak dikarang:** naskah terkunci pilot 1204 tidak menyebut angka
pasukan/korban untuk Adrianople maupun Bouvines ("many knights died" tanpa
angka), jadi Strength/Casualties ditulis "—" sesuai §23.3. Bila lembar
fakta kelak memberi angka bersumber yang disebut VO, "—" diganti angka itu
(estimasi "±…", sumber bertentangan = rentang).

Catatan model: latar peta skematis (bukan base DEM Terrarium), still berupa
placeholder berlabel ukuran, font serif/sans stand-in mockup — produksi
memakai Alegreya/Alegreya Sans dan label tempat 14,625 px @1280.

## Revisi 16 Des 2026 (Claude Code, atas keputusan Ridho)
- Contoh dibuat ulang oleh `scripts/make_examples.py` (geometri engine: peta 1120×623, rel 160 px, band subtitle 97 px; font Alegreya dari `engines/atlas-chronicle-1204/peta/fonts`).
- `01` dan `03` (pra-kontak): **sheet dilewati** karena kekuatan kedua pihak "—"; **tanpa still** sebelum kontak; legenda di rail kanan di bawah daftar timeline; kompas kanan bawah di atas skala. File lama `01-…-pra-kontak.png` / `03-…-pra-kontak.png` diganti nama `…-sheet-dilewati.png`.
- `02` (pasca-kontak, keadaan B): sheet 1 baris data (hasil) setinggi 190 px, still 560×315 kiri bawah dengan celah 28 px.
- SKILL.md map-timeline v0.3.60: §23.2(b), §23.4 (kompas), §23.5.4, gerbang §23.7.
