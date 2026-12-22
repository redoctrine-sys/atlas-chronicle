# Checklist Upload Atlas Chronicle (general, semua episode)

Ditulis 2026-12-21 atas perintah Skipper: checklist upload bersifat
**general** — berlaku untuk setiap episode Atlas Chronicle, bukan
khusus satu episode. Tiap episode membuat **paket upload**-nya sendiri
sebagai instans checklist ini (judul, thumbnail, deskripsi, chapter,
tag episode itu); isi paket per episode tidak disalin ke dokumen ini.

Aturan yang dirujuk, tidak diduplikasi di sini:

- Judul + thumbnail + pohon produksi: skill `story-and-shots`
  §"Pohon produksi, judul, thumbnail".
- Isi paket per episode: `docs/CHECKLIST-DOKUMEN-PAKET.md`.
- Alasan keputusan: `docs/KEPUTUSAN-DAN-PERTIMBANGAN.md`.
- Perakitan/delivery sebelum upload: skill `assembly-and-delivery`.

Centang hanya dengan bukti (file, hash, gate PASS, tangkapan layar
pengaturan), bukan klaim. **Publikasi hanya atas perintah Skipper** —
checklist ini tidak memberi izin upload/publik dengan sendirinya.

## 1. Sebelum upload — bahan terkunci

- [ ] File final lolos QA: durasi vs shot plan, ep2+ 1920×1080
      30 fps (ep1 1280×720 historis, apa adanya),
      loudness terukur −16 LUFS ±0,5, true peak ≤ −1,0 dBTP, frame
      hitam di sambungan tidak ada, sha256 + byte tercatat.
- [ ] Vonis mata/telinga Skipper atas file final sudah keluar
      (terbitkan / perbaiki dulu / tahan). Tanpa vonis ini berhenti.
- [ ] Kredit akhir ada di dalam render; gate credits `--final` PASS;
      manifest aset episode ini lengkap (sumber + lisensi + hash).
- [ ] Badge AI kecil/samar di video; ukuran akhir vonis mata Skipper.
- [ ] Uji lafal VO episode ini selesai; baris [CEK-LAFAL] bersih.
- [ ] Video belum rilis tidak ada di repo publik.

## 2. Judul

- [ ] Pola terkunci: **"The World When <peristiwa penanda> Fell
      (<range tahun>)"** — peristiwa penanda waktu, bukan pusat;
      range dari titik balik bertanggal pasti sampai resolusi arc
      tulang (story-and-shots §Aturan judul).
- [ ] Judul + range vonis Skipper tercatat sebelum upload.
- [ ] Judul terbaca utuh di ponsel; tidak ada tambahan pembeda yang
      sudah dijelaskan judul sendiri.

## 3. Thumbnail

Acuan aturan: story-and-shots §Aturan thumbnail. Ringkasnya:

- [ ] **Tahun peristiwa besar dan dominan**, terbaca di ukuran kecil
      (uji perkecil sampai ukuran daftar putar ponsel).
- [ ] Kota/peristiwa terbakar sebagai fokus tunggal; satu fokus,
      tanpa teks kecil berdesakan.
- [ ] Identitas thumbnail terkunci diverifikasi dari gambarnya,
      bukan dari nama file.
- [ ] Thumbnail dikunci per episode sebelum upload; vonis mata
      Skipper tercatat.

## 4. Deskripsi

- [ ] Hook 2 baris pertama: ironi/chaos episode, bukan definisi.
- [ ] Ringkasan kondisi dunia pada range tahun episode — subjeknya
      chaos beberapa tempat, peristiwa judul penanda waktu.
- [ ] Chapter/timestamp per babak (dan blok bila perlu), dihitung
      dari durasi blok shot plan dan **diverifikasi terhadap file
      final**; chapter pertama 00:00. Judul chapter puitis mengikuti
      judul babak di rail + range tahun (keputusan Skipper
      2026-12-21, instans ep1).
- [ ] Atribusi + credits lengkap dari manifest aset (sebagian lisensi
      mensyaratkan atribusi di deskripsi, bukan hanya kredit layar).
- [ ] Catatan peta skematis: pin/rute perkiraan historis, posisi
      pasukan skematis bila ada — tidak mengklaim titik/jalur persis.
- [ ] Disclosure konten sintetis/AI tertulis di deskripsi (still
      generatif), sejalan label platform di §6.

## 5. Tag dan metadata

- [ ] Tag/kata kunci episode ini: peristiwa penanda + tahun, arc
      utama, tokoh/tempat besar yang benar-benar diceritakan.
      Usulan tag menunggu vonis Skipper bila belum pernah divonis.
- [ ] Kategori: Education. Bahasa video: Inggris. Bahasa judul/
      deskripsi mengikuti bahasa episode.
- [ ] Subtitle: burn-in adalah bawaan render; sidecar SRT/VTT
      menyertai bila dibuat, tidak menggantikan burn-in.
- [ ] End screen/cards: usulan dicatat di paket upload episode;
      dipasang sesudah publik bila menunjuk video yang belum publik.

## 6. Upload

- [ ] **Upload Unlisted dulu**, tidak langsung publik.
- [ ] **Label Altered/synthetic content dicentang** (still generatif).
- [ ] Thumbnail custom = thumbnail terkunci §3.
- [ ] Judul, deskripsi, chapter, tag, kategori, bahasa sesuai §2–§5.
- [ ] Cek tonton versi Unlisted utuh dengan suara: sambungan blok,
      subtitle, loudness, kredit akhir, chapter melompat benar.
- [ ] Cacat fakta / terlihat saat menonton normal yang ditemukan di
      cek Unlisted diperbaiki dulu (engine/data + skill + checklist),
      bukan ditambal sesudah publik.

## 7. Publik dan sesudahnya

- [ ] Ubah ke publik **hanya atas perintah Skipper**.
- [ ] Catat tanggal/jam publik, URL, dan hash file yang di-upload.
- [ ] Pantau retensi + views; catat terhadap ambang pilot
      **20.833 views/video** (Metode v2) dan proyeksi jam tayang.
      Retensi adalah **data pemantauan saja, bukan gerbang**:
      gerbang lama "jangan kunci naskah episode berikut sebelum
      data retensi terbaca" sudah digantikan — Baghdad dibuat
      tanpa menunggu retensi atas perintah Skipper 2026-12-21
      ("Gausah. Kita buat aja baghdad"). Kunci naskah episode
      berikutnya tetap vonis Skipper, tidak ditahan retensi.
- [ ] Komentar/klaim fakta yang masuk dicatat; koreksi fakta berarti
      diputuskan Skipper (pin komentar koreksi / revisi), bukan
      diabaikan diam-diam.
- [ ] Paket upload episode ini diarsipkan bersama manifest dan
      laporan QA episode itu.

## Instans yang sudah dibuat

- Episode 1 (1204): paket upload disiapkan 2026-12-21 di luar repo
  (`paket-upload-1204-20261221.md` di workspace Muse) — judul
  terkunci "The World When Constantinople First Fell (1198–1215)",
  thumbnail v3 tanpa "First" (menggantikan E v7), logo channel
  modern, chapter puitis + range tahun terverifikasi ke file final.
  **PUBLIK 2026-12-21 14:37 WIB** atas perintah Skipper:
  https://youtu.be/WeT3wTQCRa0 (channel @AtlasChronicle1), sesudah
  Unlisted, cek hak cipta tuntas tanpa klaim. Itu instans pertama
  checklist general ini; isinya tidak diduplikasi ke repo.
