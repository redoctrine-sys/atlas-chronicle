# Arsip §7 tahap terkunci pencipta-bgm-sfx (generik/terkunci)

Dipindah dari badan SKILL.md 2026-12-21. Jalur generate/sintesis/mixing
terkunci tidak aktif untuk Atlas; aktivasi butuh keputusan Skipper baru.

## 7. Tahap terkunci & syarat aktivasi

Tahap-tahap ini **ditulis supaya urutan dan syaratnya tidak hilang**, bukan untuk dijalankan. Menjalankannya sebelum syarat aktivasinya dipenuhi = pelanggaran skill (§9).

### 7.1 Jalur G — generate (ElevenLabs) — TERKUNCI, berbayar

- Isi tahapnya (belum aktif): bila Jalur P kosong setelah pencarian tercatat, SFX/bed di-generate dari deskripsi gaya, lalu loop generate → audit hasil (buang yang nyaris senyap) → retry → normalisasi.
- **Syarat aktivasi:** keputusan user **per pemakaian** — jalur ini berbayar (API key + kredit), bertabrakan dengan perintah user "utamakan free dan tidak kena copyright" (2026-11-23). Pemakaian kreditnya dicatat dan dilaporkan seperti kredit Flow. Tidak ada generate diam-diam; tidak ada aktivasi sekali untuk selamanya.
- Mekaniknya terinspirasi konsep skill `sound-design` (mrpaidsocial, tanpa lisensi) — konsep saja, tidak ada rumusan yang disalin; bedah isi penuh wajib dilakukan ulang sebelum aktivasi dirancang.

### 7.2 Jalur S — sintesis ffmpeg — TERKUNCI, belum teruji

- Isi tahapnya (belum aktif): SFX sintetis cadangan (whoosh = noise + bandpass sweep; pop = burst sinus pendek — resep dari `musik-sfx.md` §5).
- **Syarat aktivasi:** resepnya masih **[T] T-M3** — wajib uji dengar + ukur dulu dan dinyatakan lolos oleh user sebelum boleh jadi jalur. Aturan doktrin sumber tetap berlaku: jangan sintesis bunyi bila ada rekaman nyata di pustaka.
- **Bahan tercatat (belum aktif, disetujui Skipper 2026-12-15; gagasan
  Grow With Kaz, ditulis ulang — review `workspace/cek-skill-kaz/`):**
  (a) resep SFX sisipan VINTAGE-2D — bunyi proyektor ±24 ketukan/detik
  plus desis selama sisipan film bisu, SFX dunia dasar papan bukti
  dikecilkan separuh selama sisipan, bunyi lain (whoosh, ketikan,
  dentuman) dipicu dari berkas cue JSON berjangkar onset terukur;
  (b) pola kelas `Track` sintesis numpy — trek musik/SFX yang bisa
  diulang persis sama (deterministik, seed tercatat) dengan bunyi
  pop/thud pendek tepat di detik label/tanda muncul. Keduanya hanya
  bahan saat jalur S dibuka; tidak mengubah status TERKUNCI dan tidak
  boleh dijalankan sebelum syarat aktivasi di atas terpenuhi.

### 7.3 Tahap 4 — mixing — TERKUNCI sebagai rujukan

- Angka dan praktik mixing (ducking sidechain, gain bed, fade, mastering loudnorm) **hidup di doktrin sumber** `musik-sfx.md` §6 dan praktik kasus K2 — skill ini tidak menggandakannya sebagai prosedur.
- Yang mengikat dari tahap ini untuk skill ini hanyalah: loudness mengikuti `script-forge/references/standar-lintas-skill.md` §1 + keputusan proyek G-SCRIPT-IN (§prinsip 6; skill ini tidak menetapkan angka) dan hierarki pemilihan di §2.2 (perbaikan C4/A6, 2026-12-03).
- **Syarat aktivasi:** penahapan berikutnya dari rancangan yang disetujui — tahap ini diaktifkan sebagai prosedur sesudah ada uji terukur di satu produksi nyata dan keputusan user.

### 7.4 Catatan terbuka lain (dari doktrin sumber §10, memengaruhi skill ini)

- **T-M2** (uji dengar pertama tier 2) — gerbang §5.2; terbuka.
- **T-M5** (pustaka lokal Sonniss GDC Bundle, unduhan besar satu kali) — keputusan ruang disk user; bila diambil, ia menjadi tambahan sumber Jalur P lewat §2d doktrin sumber, bukan jalur baru.

