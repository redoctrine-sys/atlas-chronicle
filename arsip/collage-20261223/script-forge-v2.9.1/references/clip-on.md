# Clip-On Style (SKILL §1.5) — teks penuh

Dibaca hanya bila produksi memasang clip-on. Dipindah utuh dari SKILL v2.8.0 pada v2.9.0.

### 1.5 Sumbu tempel: CLIP-ON STYLE (opsional)

Selain tiga sumbu, sebuah produksi boleh memasang **satu clip-on style** dari seri Video Creator Clip-On Style (skill `video-creator-clip-on-style` + satu folder `video-creator-clip-on-<nama>` per gaya; tersedia: fern, johnny-harris, kurzgesagt, vox). Clip-on dipilih oleh user/produksi dan dicatat di header (§1.4, baris `Clip-On:`). Tanpa clip-on, skill ini berjalan persis seperti sebelumnya — clip-on adalah tempelan, bukan syarat.

**Yang dikonsumsi skill ini dari clip-on** (sisi naskah saja; sisi visual/pacing/thumbnail adalah urusan video-creator):

- **Mode terpilih + target angka** dari spektrum mode clip-on: WPM sasaran menjadi masukan tempo di header (dicatat asalnya: "tempo dari clip-on <nama>"); CPM/porsi beat menjadi sasaran kepadatan adegan dan pembagian bab di peta beat (§5).
- **Target struktur**: urutan beat, pola hook, dan aturan tutup clip-on menjadi batasan peta beat dan varian hook — dipilih **di antara pola yang sah menurut §4**; doktrin hook §4 tetap berlaku penuh, clip-on tidak menciptakan pengecualian.
- **Rumus judul** clip-on (bila ada) dipakai di §10 butir 7 (Label dan deskripsi).

**Kelas bukti mengatur apa yang boleh menjadi target** (kelas dinyatakan di tiap clip-on): **TERUKUR / CAMPURAN** — angka boleh menjadi target penulisan dan dibandingkan di `## Hasil gerbang` (deviasi dicatat dengan alasan). **KESAN** — hanya pola kualitatif (struktur, teknik, tells) yang boleh dipakai; **angka kanal KESAN dilarang menjadi target**, dan slot `[BELUM TERUKUR]` pada clip-on tetap kosong di naskah ini — jangan diisi dari kesan.

**Aturan konflik (urutan menang):** aturan fakta (§1.1, §2) → gerbang persetujuan user (§7.4) → keputusan JENIS/MODE TUTUR/REGISTER skill ini (§1.1–1.3) → clip-on. Clip-on **tidak pernah** mengubah fakta, menambah bahan, atau memutuskan mode/register menggantikan §1; bila sebuah clip-on menyiratkan mode atau register tertentu, catat sebagai **usulan** di header — keputusan tetap lewat proses §1. Bila clip-on menuntut WPM yang berbeda dari pace suara, keputusannya adalah mengubah `speed` TTS di `produksi-vo`, bukan menambah/mengurangi kata (perbaikan C5/A7, 2026-12-03). Target clip-on berstatus **[T]** sampai sebuah produksi yang memakainya lolos gerbang dan angkanya dibandingkan.
