---
name: script-forge
description: Menulis naskah narasi YouTube (voice-over / TTS, kanal faceless) dalam Bahasa Indonesia atau Inggris, dari riset sampai naskah bersih siap TTS. Memutuskan tiga sumbu di depan — JENIS (fakta, fiksi murni, fiksi berbasis nyata), MODE TUTUR untuk fakta (dokumenter vs dramatis, berbeda secara struktur, bukan cuma gaya bahasa), dan REGISTER (formal, semi-santai, santai) — lalu membangun lembar fakta atau story bible, menulis hook, bab, dan baris, dan mengunci lewat gerbang terukur. Mengkonsumsi clip-on style seri Video Creator Clip-On Style bila terpasang (§1.5): target struktur dan angka clip-on menjadi target penulisan, dengan aturan konflik yang tegas. Gunakan saat diminta menulis script YouTube, narasi, voice over, dokumenter, storytelling, kisah nyata, cerita horor/fiksi, naskah Shorts, episode Atlas Chronicles / "The World When", atau memperbaiki/mengubah gaya naskah yang sudah ada.
---

# Script Forge (v3.0.0)

> Rumah kanonik: repo atlas-chronicle `skills/script-forge` (gabungan custom v2.9.0 + repo v2.4.0, 2026-12-21). Keputusan & pertimbangan: `docs/KEPUTUSAN-DAN-PERTIMBANGAN.md`.



Skill ini membentuk **naskah**: dokumen terkunci berisi header keputusan, peta beat, tabel baris, dan **naskah bersih untuk TTS**. Ia tidak memproduksi suara, gambar, atau video — keluarannya menjadi masukan skill produksi (§9). Jalur **non-Atlas mandiri**: tidak membutuhkan skill atau berkas lain untuk dijalankan; rujukan ke skill lain di §9 bersifat opsional. Jalur **Atlas tidak mandiri**: wajib membaca `references/atlas-chronicles.md` utuh + templat/rak sumbernya, skill `story-and-shots` (audit kelengkapan arc + diagnosis), dan `docs/KEPUTUSAN-DAN-PERTIMBANGAN.md` di repo.

**Pilih jalur dulu:**

| Naskah | Yang dibaca | Format | Alat cek |
|---|---|---|---|
| **Atlas Chronicles / map-timeline bergaya blok** | `references/atlas-chronicles.md` **utuh**, lalu `atlas-templat.md`, `atlas-contoh-emas.md`, `atlas-rak-sumber.md`, `map-timeline-kontrak.md` | stage (§10.2) | `scripts/naskah_stage.py` |
| Video panjang, mid-form, fiksi, map-timeline bentuk tabel | SKILL ini + `references/hook-dan-premis.md` + berkas mode/jenisnya | tabel (§10.1) | `scripts/naskah_cek.py` |
| Shorts dan segmen | §3.3 | tabel ringkas (§10.1) | `scripts/naskah_cek.py` |

Riwayat versi: `references/riwayat.md` (tidak perlu dibaca untuk menulis).

Empat prinsip yang mengikat seluruh skill:

1. **Bahan menentukan gerbang.** FAKTA hanya memakai isi lembar fakta; FIKSI hanya memakai isi story bible; tidak ada bahan dari ingatan, karangan yang menyamar fakta, atau "kebenaran puitis".
2. **Keputusan diambil di depan.** Jenis, mode tutur, register, bahasa, dan diksi diputuskan dan dicatat sebelum satu baris pun ditulis.
3. **Naskah dikunci lewat gerbang.** Belum jadi sebelum lolos §7, termasuk uji kontras mode bila ada dua versi atas fakta yang sama.
4. **Verdict user adalah kunci terakhir.** Naskah yang lolos semua cek internal tetap belum terkunci sebelum ditunjukkan ke user dan disetujui (§7.4); penilaian user mengalahkan metrik.

## 0. Alur kerja (ringkas)

1. **Intake** — tanya/catat: topik, kanal, bahasa, durasi, jenis, mode, register, tersedia/tidaknya riset (§1).
2. **Riset → lembar fakta** (FAKTA) atau **story bible** (FIKSI) — §2, `references/lembar-fakta.md`, `references/fiksi.md`.
3. **Etika & kebijakan** dicek dari bahan (§8, `references/etika-kebijakan.md`).
4. **Cek panjang vs fakta** (§3.2), lalu **header keputusan** (§1.4).
5. **Peta beat** → **hook** → **tabel baris** → **naskah bersih TTS** (§4–§6, §10).
6. **Gerbang** (§7): `python3 scripts/naskah_cek.py lint|ukur|kontras <berkas>`; uji baca-keras; persetujuan user.

**Atlas Chronicles memakai delapan stasiun:** kerangka disetujui → kartu fakta → satu draf penuh → cek mesin GAGAL 0 → satu review penuh → tambal + review diff → baca keras dan kunci Skipper → sinkron satu kali. Paling banyak tiga versi naskah. Rincian: `references/atlas-chronicles.md` bagian B.

Untuk Shorts ≤60 dtk dan segmen kecil, pakai jalur ringan §3.3 (lembar fakta 3 kolom, tanpa peta beat bertabel).

## 1. Tiga sumbu keputusan (dicatat di header sebelum menulis)

Tiga sumbu **independen**: jenis tidak menentukan register; mode tidak menentukan register. Kombinasi apa pun sah selama gerbang jenisnya dipenuhi. Tambahan sumbu pencatat: **bahasa** (ID atau EN).

### 1.1 Sumbu JENIS — menentukan gerbang bahan

| Jenis | Bahan | Gerbang bahan | Yang boleh | Label wajib |
|---|---|---|---|---|
| **FAKTA** | Peristiwa/tokoh nyata | Lembar fakta ≥2 sumber independen per fakta (§2) | Susun ulang urutan, ritme, sensorik umum bertanda | Sumber di deskripsi; "rekonstruksi" bila DRAMATIS |
| **FIKSI-MURNI** | Karangan penuh | Story bible: aturan dunia, tokoh, kronologi, konsistensi (`references/fiksi.md`) | Dialog, isi batin, narator orang pertama, kejadian rekaan | "Cerita fiksi" di 15 dtk pertama atau deskripsi |
| **FIKSI-BERBASIS-NYATA** | Karangan yang terinspirasi kejadian nyata ("inspired by") | Story bible + catatan **anonimisasi** (nama, tempat, waktu, ciri diubah) | Seperti fiksi murni, **dengan** pagar pencemaran nama baik | **Disclaimer wajib** di naskah (baris awal) dan di deskripsi; tidak pernah disajikan sebagai benar |

Aturan fakta penuh (lembar fakta, dua sumber, tak ada isi batin karangan sebagai fakta, kutipan terdokumentasi saja) berlaku **penuh hanya untuk FAKTA**. FIKSI-BERBASIS-NYATA bukan jalan pintas untuk menyajikan klaim tentang orang nyata tanpa bukti: konten tidak boleh mencemarkan atau dapat dikenali sebagai tuduhan terhadap orang/korban nyata (`references/fiksi.md` §3). Bila yang dimaui adalah cerita tentang orang nyata yang bisa dikenali, itu FAKTA, bukan fiksi.

### 1.2 Sumbu MODE TUTUR — hanya untuk FAKTA

Dua mode yang **berbeda struktur**, bukan sekadar register. Detail, tabel kontras, dan checklist terukur: `references/mode-tutur.md`.

| | **DOKUMENTER** | **DRAMATIS** |
|---|---|---|
| Hook | Pertanyaan / taruhan (pernyataan fakta tajam) | **Cold open**: adegan puncak in medias res, lalu putar balik |
| Urutan | Kronologis **dengan konteks**; bab per tema/waktu | Adegan demi adegan; sesudah cold open → mundur → maju |
| Kala | Lampau (kini hanya untuk bingkai) | Kini untuk adegan rekonstruksi |
| Eksposisi | Berhenti dan menjelaskan mekanisme/sebab | Minimal, dijahit ke dalam adegan |
| Sumber | **Atribusi dalam kalimat** (padat) | Di label layar + deskripsi; dalam kalimat hanya untuk isi batin/klaim rawan |
| Kutipan | Dibaca narator dengan atribusi | Dirender sebagai **dialog** bertanda penutur (kutipan terdokumentasi saja) |
| Pov | Narator analis, jarak | Orang ketiga dekat pada tokoh (kamera di bahunya) |
| Akhir bab | Jembatan: taruhan/pertanyaan bab berikut | **Cliffhanger** tiap bab |
| Sensorik | Secukupnya | Inti penulisan adegan |

**Dramatisasi bertanda (DRAMATIS saja, tokoh nyata).** Hanya tiga lapis yang boleh, semuanya diberi tag `rekon` di kolom catatan dan dihitung — lapis 1–2 (tak bersumber) **maks 15% baris**; lapis 3 bersumber, tiap barisnya menunjuk ID fakta dan memakai frasa kepemilikan:
1. **Lingkungan plausibel** — cuaca, cahaya, bunyi, tekstur yang konsisten dengan sumber (musim hujan → hujan di dedaunan). Bukan fakta baru tentang orang.
2. **Tindakan kecil konsisten sumber** — gerak yang mengikuti keadaan terdokumentasi (terikat di kursi → "tangannya meraba sabuk"). Tidak menambah keputusan, kata, atau akibat.
3. **Keadaan batin hanya dari catatan tokoh itu sendiri** (memoar/wawancara), dirumuskan sebagai miliknya: "Ia kelak menulis bahwa…", "Menurut penuturannya, …". Tidak dikarang, tidak diraba.

**Dilarang:** dialog karangan; isi batin sebagai fakta; motif/niat yang tak tercatat; tokoh sampingan bernama baru; waktu, warna, merek, nomor kursi yang tak ada di lembar fakta; adegan yang bisa dituduh menyalahkan pihak nyata. Label wajib: kartu layar **"Rekonstruksi dramatis berdasarkan kesaksian dan sumber yang tercantum"** di awal setelah cold open + kalimat yang sama di deskripsi.

### 1.3 Sumbu REGISTER — tingkat bahasa

ID: **formal · semi-santai · santai**. EN: **formal · conversational · casual**. Tiap register membawa kata ganti, kepadatan slang, target panjang kalimat, pola hook, dan contoh baris — profil lengkap di `references/profil-register.md` (angka tak terukur ditandai **[T]**). Register mengikat **seluruh** naskah; register break yang disengaja tepat satu (puncak) atau nol. "Begundalan" (ceplas-ceplos) dipindah ke lampiran profil-register: **tidak** dipakai untuk tragedi nyata atau korban.

Register diputuskan **sebelum** diksi, dan tidak menentukan jenis atau mode: DOKUMENTER santai dan DRAMATIS formal sama-sama sah.

### 1.4 Header keputusan (wajib; dicatat sebelum menulis)

Untuk format stage, keputusan ini dicatat di kepala `kerangka-<slug>.md` (`references/atlas-templat.md` §1), bukan diulang di naskah.

```
# Naskah: <judul>
JENIS: FAKTA | FIKSI-MURNI | FIKSI-BERBASIS-NYATA
MODE TUTUR: DOKUMENTER | DRAMATIS | — (fiksi)      REGISTER: formal | semi-santai | santai   BAHASA: ID | EN
Format target: shorts | segmen (1–5 mnt) | mid-form (5–10 mnt) | panjang (10–20 mnt) | episode (map-timeline — durasi mengikuti event, tanpa patokan menit; lihat §3.1a)
Durasi target: <mnt> · Anggaran kata: <n> (tempo <x> kata/dtk [asal tempo]; jeda +<y>%)   # non-Atlas saja; Atlas: estimasi awal + alasan napas/signifikansi bila naik (lihat bawah)
  # Non-Atlas: Durasi target diisi SEBELUM peta beat dan tidak dinaikkan untuk menampung draf; >+20% = padatkan (§3.4, S-5 — hanya jalur non-Atlas).
  # Tempo = pace terukur suara narator terkunci (dari vo-manifest produksi sebelumnya, ≥20 unit; skill produksi-vo). 2,3 hanya bila suara belum pernah diukur, dan gerbang §7.1 menandainya `tempo-asumsi`. (perbaikan C5/A7, 2026-12-03)
  # Atlas/map-timeline: durasi mengikuti cerita, bukan target menit dan bukan bobot event — `references/atlas-chronicles.md:95` (§5.3) menang atas S-5; estimasi awal boleh naik bila napasnya terasa, dicatat alasannya + persetujuan Skipper, tanpa FAIL >+20% dan tanpa padatkan demi menit; tempo = `laju_naskah_agregat` manifest terkunci produksi-vo §12 (Helio EN speed 92; pilot 2,24 kata/dtk) (§3.1a). Tulis DUA angka: `Durasi narasi: <dtk> (bicara <dtk> + jeda <y>%)` dan `Durasi episode: ditetapkan shot list (G3)`.
Diksi: kata ganti …; slang …; kalimat …; hindari …
POV/kala: <mis. orang ketiga jarak, lampau | orang ketiga dekat, kini | orang pertama, lampau>
Hook: <pertanyaan | cold open | pengakuan | …> (§4)
Tokoh pembawa: <1–3 nama dari lembar fakta> (§4.1 H-5)
Narator (antarmuka, dikunci per seri): <suara>   Penutur & penanda: <bila berdialog>
Clip-On: <nama clip-on + mode terpilih + kelas bukti (§1.5)> | —
Meteran / objek loop: <bila ada>
Bahan: lembar-fakta-<slug>.md (lolos §2 tgl …) | story-bible-<slug>.md
Referensi analisis: <berkas laporan video-analyzer / script-analyzer / audio-analyzer + temuan yang dipakai (§9)> | —
Etika/kebijakan: <ringkasan §8: label AI, label rekonstruksi/fiksi, pagar>
Status: BELUM | TERKUNCI
```

Mengubah keputusan di tengah penulisan hanya dengan mencatat alasannya di header.

### 1.5 Sumbu tempel: CLIP-ON STYLE (opsional)

Produksi boleh memasang **satu** clip-on (`video-creator-clip-on-<nama>`), dicatat di header. Tanpa clip-on, skill berjalan seperti biasa. Bila dipasang, baca `references/clip-on.md`. Yang mengikat: clip-on menyuplai mode, target struktur, dan target angka; hanya kelas **TERUKUR/CAMPURAN** yang boleh menjadi target angka, **KESAN** kualitatif saja; urutan menang = fakta → persetujuan user → JENIS/MODE/REGISTER → clip-on.

## 2. Gerbang masuk: lembar fakta (FAKTA) atau story bible (FIKSI)

Naskah **tidak mulai** sebelum bahan lolos gerbangnya. Prosedur riset lengkap, templat, definisi "independen", dan perlakuan konflik: **`references/lembar-fakta.md`**. Laporan analisis (§9) **bukan** bahan gerbang ini — ia tidak menggantikan lembar fakta dan tidak pernah menjadi sumber fakta. Ringkasan kunci:

- **Hierarki sumber:** (1) primer — memoar, wawancara langsung, laporan resmi/pengadilan/investigasi, arsip; (2) jurnalisme bereputasi dengan reportase sendiri; (3) sekunder — ringkasan, ensiklopedia, agregator. Fakta penting wajib bertumpu pada ≥1 sumber tingkat 1–2.
- **"Independen"** = dua sumber yang tidak saling menyalin dan tidak berasal dari satu rantai kutipan. Dua artikel yang sama-sama merujuk satu memoar = satu rantai (hitung satu); wikipedia + salinannya = satu. Memoar + laporan resmi = dua.
- **Konflik** (angka **dan peristiwa**: siapa, kapan, urutan, penyebab): jangan pilih diam-diam. Pilihan berurutan: kisaran/kualitatif → atribusi per sumber ("sumber A menyebut…, sumber B…") → buang dari naskah. Konflik dicatat di tabel konflik.
- **SATU SUMBER** hanya masuk dengan rumusan berjarak; kerapatan dibatasi (§6.3).
- **Presisi tanggal tidak sirkular (F-4, ditanam 2026-12-10 dari keputusan B3-b(4)).** Setiap tanggal berpresisi hari di naskah (angka hari + bulan + tahun, atau frasa yang menurunkan hari seperti "keesokan harinya") wajib menunjuk, lewat kolom Sumber, entri direktori (`direktori#N`) atau lembar fakta (`lf:<bagian>#N`) yang memuat hari-bulan-tahun yang SAMA. Naskah tidak pernah menjadi bukti presisi, baik bagi dirinya sendiri maupun bagi tahap hilir: rujukan `naskah:`/`warisan:` (baris naskah lain, versi naskah lama, atau tahun "dari konteks bab") bukan bukti hari maupun tahun — paling jauh menjadi catatan tambahan di samping rujukan entri. Presisi teks mengikuti presisi entri: entri yang hanya mencatat bulan → naskah menulis bulan saja. Tanggal tanpa entri ber-hari diturunkan presisinya atau dibuang. FAIL (kelas fakta). **Kasus kanonik:** ev_024 "1 Aug 1203 · Mirebeau" bersumber `naskah:S058 (tahun dari konteks bab)`, padahal lembar fakta dan direktori #15 mencatat 1 Agu 1202.
- **Siapa melakukan apa ke kronik asli (F-5, ditanam 2026-12-14 dari review Opus §11).** Untuk adegan tokoh/pertempuran/diplomasi, audit per baris wajib memecah klaim menjadi subjek–tindakan–objek–urutan dan mencocokkannya dengan kronik atau sumber asli/terdekat yang tersedia, bukan hanya ringkasan sekunder. Ringkasan boleh menunjuk jalan, tidak boleh menjadi satu-satunya bukti arah tindakan: siapa mengejar/menolak/menyembunyikan/menyerahkan apa kepada siapa, dan mana yang terjadi lebih dulu. Bila kronik dan ringkasan bertentangan, kronik menang atau klaim diturunkan jadi atribusi/berjarak/dibuang. Catat di lembar fakta nama kronik + bagian/halaman bila ada. FAIL (kelas fakta) bila subjek dan objek tertukar, sebab-akibat dibalik, atau tindakan kolektif dipersempit jadi satu tokoh tanpa dasar. **Kasus kanonik Adrianople 1205:** usulan lama membalik Louis/Baldwin — Villehardouin mencatat Louis yang terluka menolak meninggalkan kaisar, bukan Baldwin mengejar demi Louis; dan “John never came” ke Gaillard salah karena John mengirim serangan malam darat+sungai yang dikalahkan terpisah.
- **Palet sensorik & zona rekonstruksi** (untuk DRAMATIS): detail indra yang **dilaporkan tokoh sendiri** dicatat sebagai fakta bersumber; detail plausibel lain ditandai **BUKAN FAKTA** dan dipakai konsisten.
- **Fiksi:** story bible, bukan lembar fakta (`references/fiksi.md`): aturan dunia, tokoh, kronologi, aturan konsistensi, larangan.
- **Mode ringan** (naskah <10 mnt atau Shorts): tabel 3 kolom `# | Fakta | Sumber(×2) | Status` + tabel konflik; templat lengkap hanya untuk ≥10 mnt.

Gerbang masuk lolos bila: setiap fakta ≥2 sumber independen atau bertanda SATU SUMBER; konflik tertulis; data visual (bila tokoh nyata digambar) bertanda BUKAN FAKTA untuk yang tak disebut sumber; cek §8 selesai. Satu butir gagal → perbaiki bahan dulu. Menulis di atas bahan yang belum lolos = dilarang (§10).

**Produksi Atlas/map-timeline — gerbang G0, dua jalur.** Selain lembar fakta di atas: **jalur Atlas** — naskah tidak mulai sebelum **audit kelengkapan arc wilayah-per-wilayah** (skill `story-and-shots`, "Audit kelengkapan arc sebelum kunci") selesai dan kerangka arc/family disetujui Skipper; bukan direktori event berbobot D×I×V — bobot/skor tidak menentukan event yang dinarasikan, signifikansi + ironi terang + hidup orang biasa yang menentukan (`references/atlas-chronicles.md` §5.3), dan durasi mengikuti cerita. Naskah/VO tidak dieksekusi sebelum kerangka disetujui. **Jalur non-Atlas map-timeline** — tetap seperti semula: naskah tidak mulai sebelum **direktori event disetujui Skipper (gerbang G0 map-timeline §3.1)**, daftar event per negara beserta bobotnya ditunjukkan dan disetujui dulu; naskah hanya memakai event yang lolos seleksi dan bertanda arc atau KILASAN.

## 3. Format dan anggaran panjang

### 3.1 Anggaran kata

`kata = durasi_dtk × tempo × (1 − jeda)`; **Tempo = pace terukur suara narator terkunci** (dari vo-manifest produksi sebelumnya, ≥20 unit; skill `produksi-vo`); 2,3 hanya bila suara belum pernah diukur, dan gerbang §7.1 menandainya `tempo-asumsi` (perbaikan C5/A7, 2026-12-03). Tempo acuan **ID 2,3 kata/dtk** (terukur pada satu narator TTS di proyek sebelumnya: 0,431 dtk/kata) dan **EN (Helio `avocado_v2:MAI_03`): speed 100 terukur 2,503; speed 82 terukur 2,002; speed 92 terukur 2,241 kata/dtk (355 baris pilot 1204, teks_tts = teks_kanon)**. Untuk produksi map-timeline, tempo header = `laju_naskah_agregat` manifest speed 92 terbaru (lihat §3.1a); jeda dirancang +10–15% (`[HENING]`, napas antar bab). Suara lain: **ukur** dari rekaman jadi (Σ durasi bicara ÷ Σ kata, ≥20 baris) dan hitung ulang; sebelum rekaman, pakai acuan dan catat asalnya di header. Suara TTS yang dilambatkan (−5%) memotong kata ±5%.

| Format | Durasi | Kata ID / EN (jeda 12%) | Struktur | Fakta berumus minimum* |
|---|---|---|---|---|
| **Shorts** | ≤60 dtk | 110–125 / 120–135 | Hook ≤3 dtk → taruhan → 2–3 beat → payoff; tanpa bab; 1 gagasan | 5–7 |
| **Segmen** | 1–5 mnt | 280–560 / 300–600 | 1–2 bab; hook + 1–2 beat + penutup | 14–28 |
| **Mid-form** | 5–10 mnt | 600–1.200 / 650–1.300 | 3–5 bab ±1,5–2 mnt | 30–60 |
| **Panjang** | 10–20 mnt | 1.200–2.400 / 1.300–2.600 | 5–8 bab ±2–4 mnt (±300–550 kata) | 60–120 |
| **Episode (map-timeline)** | mengikuti event (§3.1a) | Atlas: kata = durasi NARASI (dari audit kelengkapan arc + signifikansi/ironi terang event yang dinarasikan, durasi mengikuti cerita) × tempo header × (1 − jeda). Jalur non-Atlas: bobot D×I×V event yang dinarasikan | arc terkait (S1, maks 5) + kilasan (S4) dari event yang G0 tetapkan untuk DINARASIKAN; event inventaris lain hanya entri daftar timeline (ditulis story-and-shots di shot_plan.json, bukan jadi baris narasi); tanpa patokan menit | semua event yang G0 tetapkan untuk dinarasikan |

\*Heuristik **[T]**: ±20 kata per fakta berumus (DOKUMENTER dengan segmen konteks: ±18). Perkiraan, bukan kuota.

### 3.1a Produksi map-timeline ("World When") — MENGIKAT

Teks penuh: **`references/map-timeline-kontrak.md`**, wajib dibaca sebelum naskah map-timeline ditulis. Ringkasnya:

- **Durasi mengikuti event**, bukan target menit. Atlas: seleksi event dari audit kelengkapan arc wilayah-per-wilayah + signifikansi/ironi terang, durasi mengikuti cerita. Jalur non-Atlas: bobot D×I×V dari G0.
- **Tempo** = `laju_naskah_agregat` vo-manifest terkunci; pace diubah lewat `speed` TTS, bukan jumlah kata.
- JENIS FAKTA, MODE DOKUMENTER; bahasa dan register diputuskan per episode. DRAMATIS dan `rekon=` tidak dipakai. What-if dicabut.
- **Format:** stage (§10.2) untuk Atlas Chronicles, tabel (§10.1) untuk yang lain. Alat yang membaca 0 baris = format salah, bukan lolos.
- Naskah menganggarkan narasi saja, tidak memilih gambar panel, dan tidak menulis teks layar rel/panel (milik story-and-shots).
- **Signifikansi (keputusan Skipper 2026-12-14):** S3(c) "mengubah hidup orang banyak" **tetap penting dan dipertahankan**, selaras §5.3: event lolos bila mengubah keputusan/takhta/nasib family lain **atau** mengubah hidup orang banyak dengan akibat yang menyambung ke family/kondisi dunia episode. Bencana/biografi setahun tanpa akibat/sambungan tetap buang — bukan karena hidup orang banyak tidak penting, tetapi karena tidak mengubah cerita.

### 3.2 Aturan panjang vs fakta (tidak ada padding)

Bila lembar fakta tidak mampu menopang durasi target, urutan tindakan **wajib**:

1. **Riset tambahan** — cari fakta baru bersumber (§2) yang memang relevan.
2. **Segmen konteks / penjelas** (DOKUMENTER) — latar, mekanisme, "mengapa begitu", perbandingan; **setiap segmen konteks wajib bersumber** dan dicatat di lembar fakta sebagai fakta konteks.
3. **Pendekkan target** — turunkan durasi/format, dan catat di header.

**Dilarang:** pengulangan, ringkasan berulang, sensorik karangan, rekayasa adegan, atau klaim baru demi mengisi waktu. DRAMATIS tidak boleh memanjang lewat adegan rekaan; ia hanya bisa memanjang lewat palet sensorik terdokumentasi (tidak lewat langkah 2 dokumenter, kecuali konteks ringkas di bab awal).

### 3.3 Jalur ringan (Shorts dan segmen)

Lembar fakta 3 kolom; header ringkas (jenis, mode, register, bahasa, durasi, hook); tanpa peta beat bertabel — cukup baris satu `Hook → Taruhan → Beat1..3 → Payoff` dengan fakta ID tiap beat; tabel baris + naskah bersih TTS tetap wajib. Hook Shorts mengikuti §4.4. Shorts tanpa kilas balik visual.

### 3.4 Disiplin durasi (S-5, ditanam 2026-12-10 dari vonis "menarik?" pilot 1204) — **hanya jalur non-Atlas**

**Jalur Atlas dikecualikan dari seluruh §3.4 ini:** durasi mengikuti cerita; `references/atlas-chronicles.md:95` (§5.3, "boleh naik bila napasnya terasa") **menang** atas target menit, ambang >+20% FAIL, dan kewajiban memadatkan di bawah. Di jalur Atlas estimasi awal dicatat dan kenaikan dicatat alasannya (napas/signifikansi) + persetujuan Skipper; yang dilarang hanya padding/story tambahan demi menit atau skor. Butir 1–5 di bawah berlaku penuh hanya untuk naskah non-Atlas.

1. **Target ditulis di depan (non-Atlas).** `Durasi target` (map-timeline non-Atlas: `Durasi narasi`) diisi di header SEBELUM peta beat, dari §3.1 atau dari bobot G0 jalur non-Atlas (§3.1a). Target yang diisi atau dinaikkan sesudah draf supaya cocok dengan draf tidak sah; menaikkan target hanya dengan persetujuan user/Skipper yang tercatat di header (tanggal + alasan).
2. **Ambang (non-Atlas).** Total `Est. dtk` + jeda tertulis dibandingkan dengan target: ≤+10% lolos (butir Ritme §7.1); +10% s.d. +20% hanya dengan deviasi beralasan di `## Hasil gerbang` (praktik §10 butir 8, tidak berubah); **>+20% = FAIL — naskah WAJIB dipadatkan; alasan tidak menggantikan pemadatan.** Draf di bawah target diatur §3.2 (tanpa padding).
3. **Urutan pemotongan** (berhenti begitu masuk ≤+10%): (1) baris prosedural (§4.5 butir 2) yang tidak dibayar di bab lain; (2) nama/tokoh tanpa tindakan atau tanpa payoff, dan perkenalan yang payoff-nya >10 mnt jauhnya tanpa penambat; (3) latar dan segmen konteks yang tidak ditunjuk satu pun baris payoff klimaks/poros di tabel setup → payoff; (4) sub-cerita ke-4 dan seterusnya dalam satu bab (bab dengan >3 sub-cerita dipecah atau dipangkas); (5) pengulangan bentuk kalimat yang sama berderet (mis. konstruksi "X — and Y"). **Tidak dipotong:** payoff di tabel setup → payoff, kalimat poros S-1, faktor pembeda H-1, baris tokoh pembawa H-5, label/disclaimer.
4. **Map-timeline non-Atlas.** Prinsip §3.1a (durasi mengikuti event, tanpa patokan menit) tetap berlaku; ambang butir 2 diukur terhadap target narasi hasil G0, bukan terhadap patokan menit. **Atlas: butir ini tidak berlaku** — tidak ada target narasi G0 berbobot dan tidak ada FAIL >+20% (pengecualian di kepala §3.4). Bila target G0 sendiri melampaui pita yang teramati untuk dokumenter peta bernarasi (11–25 mnt; kelas KESAN/hipotesis — modul niche §3B, pendalaman C.2), tandai `durasi-di-atas-pita` di G0 dan tanyakan Skipper sebelum menulis — jangan memotong diam-diam, dan jangan menulis menuju menit tertentu. **[TERTUNDA — keputusan Skipper]:** apakah map-timeline non-Atlas diberi plafon atensi (mis. ±25 mnt). Plafon itu akan membalik keputusan 2026-12-07 "durasi mengikuti event", jadi tidak ditanam di sini; selama belum diputuskan Skipper, plafon apa pun tidak berlaku untuk jalur Atlas.

5. **Pengecualian kejelasan (S-5e, non-Atlas; jalur Atlas kenaikan napas/kejelasan dicatat alasannya, bukan pita +20%, ditanam 2026-12-10 dari konsultasi kejelasan naskah v3.4.2 pilot 1204; keputusan Skipper 12:39).** Pita +10…+20% boleh dibenarkan oleh kejelasan saja bila: (a) tambahan lahir dari review kejelasan per keluarga yang tercatat (kekurangan bernomor dengan ID baris); (b) tiap tambahan termasuk tepat satu jenis: **K1** penjelas istilah/lembaga pada penyebutan pertama (≤1 kalimat); **K2** state of play saat keluarga kembali sesudah >3 mnt (≤1 baris, ≤25 kata); **K3** orientasi tokoh/polity; **K4** arti arc bagi tulang punggung; **K5** perbaikan rujukan ambigu; (c) bersumber LF (fakta konteks dicatat dulu, ≥2 sumber), tanpa fakta peristiwa baru; K2 dalam batas (b) bukan "ringkasan berulang"; (d) tabel tambahan (ID, K, kata, sumber) dicatat di `## Hasil gerbang`; (e) H-5/H-6/H-7 diukur ulang, dan batas 180 dtk pertama tidak dilonggarkan; (f) plafon tetap ≤+20% (>+20% = FAIL). Bila terlampaui, potong menurut butir 3 di luar baris K1–K5. Baris K1–K5 yang sah masuk daftar "Tidak dipotong". Plafon di atas +20% hanya lewat butir 1.

**Kasus kanonik:** naskah 1204 v3.3 — durasi dihitung sesudah draf (bicara ±31,3 mnt; episode ±35 mnt), tanpa target narasi di header sebelum peta beat; vonis penonton menyarankan ±25 mnt.

## 4. Doktrin hook (satu doktrin untuk semua mode)

Teks penuh, pengecualian, dan kasus kanonik: **`references/hook-dan-premis.md`** (nomor §4.x sama). Baca saat menulis pembuka dan saat menilai FAIL yang diperdebatkan. Batasnya:

### 4.1 Prinsip
- **Hook = 15 dtk pertama:** subjek + taruhan yang belum terjawab; janji menyusul ≤30 dtk. Tanpa sapaan panjang, "di video ini", ajakan subscribe, atau biografi datar. Tidak ada baris di 30 dtk pertama yang lebih datar daripada baris pertama.
- **H-4 kepadatan:** tiap baris di 30 dtk pertama menambah dimensi baru (WARN); nol baris meta di 3 baris pertama (FAIL); angka taruhan tidak di ekor kalimat (WARN; dua WARN = FAIL).
- **H-5 tokoh pembawa:** disebut namanya sambil bertindak, berkeinginan, atau menanggung harga ≤60 dtk (Shorts ≤15 dtk); semua tokoh pembawa ≤180 dtk. FAIL. **Pengecualian prolog "kamu" Atlas (keputusan Skipper 2026-12-14):** prolog orang kedua yang menempatkan penonton di zaman itu boleh melewati batas tokoh bernama 60 dtk; tokoh bernama pertama wajib muncul sesudah prolog tanpa jeda katalog, dan pengecualian dicatat di kerangka.

### 4.2 Hook per mode
- **DOKUMENTER:** pertanyaan/taruhan atau hasil-dulu berkala lampau. **H-3:** apa–di mana–kapan lengkap ≤30 dtk; hanya satu unsur boleh ditahan, dan ditandai (FAIL). **H-2:** ≥1 pertanyaan terucap di pembuka, dan tiap bab punya pertanyaan atau ketegangan bernama.
- **H-7 lompat-maju:** lampau dan bersumber; penanda waktu dua kali; ≤20 dtk / ≤3 baris; tidak membuka sebab; dibayar di klimaks; hanya untuk event berbobot tertinggi.
- **DRAMATIS:** cold open 2–5 baris kala kini → putar balik. **FIKSI:** pengakuan + anomali, atau cold open; disclaimer FIKSI-BERBASIS-NYATA ≤15 dtk. "Bayangkan/Imagine" maksimal sekali per video.

### 4.3 Tiga pembuka
Tulis 3 pembuka berbeda, pilih lewat uji taruhan. **H-1 uji pembeda:** faktor pembeda ada di 15 dtk pertama; pembuka yang bisa dipindah ke peristiwa sekelas = FAIL. **S-4:** tiap unsur janji dibayar ≤50% durasi, dalam jumlah yang dijanjikan (WARN; tidak dibayar = FAIL). Clickbait dilarang.

### 4.4 Konsistensi dengan skill lain (K2 vs K9)
Doktrin ini rujukan hook video panjang. Shorts ≤60 dtk: kalimat pertama = subjek + taruhan, tanpa sapaan.

### 4.5 Tiga menit pertama: taruhan per segmen (H-6)
180 dtk pertama dibagi segmen 60–90 dtk; tiap segmen ≥1 baris taruhan. Batas: ≤2 baris prosedural berurutan; celah tanpa taruhan ≤20 dtk; ≤1 tanggal berpresisi hari dan ≤3 nama orang baru per segmen (FAIL). Nama yang baru berperan >10 mnt kemudian diberi penambat (WARN).

### 4.6 Premis di setiap pergantian keluarga dan adegan (H-8)
Baris **pertama** adegan baru memuat **P1** tempat bernama, **P2** waktu, **P3** subjek bernama yang memegang kata kerja utama, **P4** pengantar bila berpindah tempat/waktu. Lompatan mundur memakai penanda mundur terucap dan `kilas_balik=true` di rel; "Meanwhile" hanya bila waktunya tumpang-tindih; sesudah sisipan kilas balik, sebut lagi tahun masa kini. FAIL, kecuali pengecualian E1 (diwarisi ≤60 dtk), E2 (benang yang sama), E3 (bingkai), atau E4 (penahanan ≤3 baris, tidak pernah P3), yang dicatat di peta beat/kerangka.

## 5. Struktur

### 5.1 Peta beat (wajib sebelum menulis, kecuali jalur ringan)

Satu baris per bab/segmen:
`Tekanan masuk | Peristiwa (satu) | Harga | Tekanan keluar (harus berubah) | Detail sensorik | Benda subteks | Kait keluar`. Biografi/fakta tambah: `Meteran | Taruhan bab`. Tiap bab mengubah tekanan, **dan** meteran atau taruhan; bab yang tidak mengubah apa pun dipotong atau digabung. Peta beat DOKUMENTER dan DRAMATIS atas fakta yang sama **harus berbeda** dalam unit bab (tema/waktu vs adegan), kait keluar (jembatan vs cliff), dan urutan (§1.2, `references/mode-tutur.md`). Untuk produksi map-timeline, peta beat hanya memuat event yang lolos seleksi L5 (lihat §3.1a).

**Kalimat poros (S-1, ditanam 2026-12-05 dari review pola Peraliya).** Peta beat menuliskan satu kalimat POROS — klaim sebab-akibat pusat film ("X gagal dijangkau, sehingga Y"). Kalimat poros, atau padanannya yang setia, wajib muncul sebagai TEKS TERUCAP; rangkaian baris yang hanya menyiratkannya tidak cukup. Detail pembanding yang membuat poros terlihat (yang lolos vs yang tidak, yang terhubung vs yang tidak) tidak boleh dibuang bila tersedia di lembar fakta. FAIL di §7.1. Kasus kanonik: naskah Peraliya lama tidak pernah mengucapkan bahwa kereta itu *gagal dijangkau* — dan detail tertajamnya (telepon tak terangkat sampai kereta berangkat; empat kereta lain yang terhubung lolos) ikut terbuang.

### 5.2 Kaidah umum

- **Meteran**: satu ukuran yang berubah (hari, uang, jarak, umur) dari lembar fakta; disebut ≥3 kali, tiap kemunculan punya insert visual; frekuensi: ±30 dtk di segmen pendek, minimal sekali per bab di mid/panjang.
- **Objek loop**: objek/angka pembuka kembali di penutup; setup di tengah; **kalimat penutup bisa dikutip**; bukan ringkasan moral.
- **Tabel setup → payoff** wajib: tiap payoff menunjuk baris setup.
- **Kurva tekanan**: ≥1 lembah tensi dan ≥1 beat bantal sesudah puncak; skala 1–5 buatan sendiri dicatat.
- **Fakta yatim**: pindahkan ke adegannya atau buang. Rantai = penempatan, bukan perataan bahasa.
- **Penempatan baris penjelas terhadap adegan puncak (S-2, ditanam 2026-12-05 dari review pola Peraliya)**: baris penjelas (`jelaskan=ya`) tidak membuka bab bertekanan 5 dan tidak menyela di antara baris kedatangan ancaman dan baris hantamannya. Tempatnya: akhir bab sebelumnya (sebelum adegan mulai) atau sesudah hantaman pertama. Kuota penjelas (K6) berlaku untuk naskah utuh, bukan per bab — bab puncak justru bab dengan kerapatan penjelas terendah. Di dalam bab puncak, urutan baris mengikuti kronologi akibat; penjelasan mekanisme yang bergerak mundur ditulis sebelum titik baliknya (ayat panduan). FAIL bila penjelas membuka bab bertekanan 5; WARN untuk sisipan di antara kedatangan dan hantaman. Kasus kanonik: di Peraliya lama, 3 dari 6 baris penjelas berada di bab puncak — satu membuka babnya, satu menyela di antara gelombang datang dan hantamannya.
- **Narasi tidak mengulang gambar**: narasi memasok yang tak bisa ditunjukkan (tanggal, sebab, angka, taruhan). Kilas balik visual hanya bila narasi tak sanggup; default Shorts dan ≤5 mnt tanpa kilas balik.
- **Teknik suasana** (pilih, catat): ironi dramatis · beat bantal · lembah tensi · teror→horor→jijik · subteks · suara dulu · klimaks di luar panggung · engsel waktu · jejak lingkungan · callback · memadatkan lalu melompat · masuk telat/keluar cepat · fakta kunci diisolasi · kalimat putaran · penutup paralel. **Audit generik:** bila suasana bisa diganti "kabut + cahaya lembut + ruangan sunyi" tanpa kehilangan, belum spesifik. Fabrikasi demi "kebenaran puitis" ditolak untuk FAKTA.
- **Mesin survival untuk biografi** (diangkat dari v1): pinjam meteran, engsel waktu, keputusan nyata, harga terukur, penutup paralel **hanya** dengan bahan lembar fakta; orang kedua tak boleh menyatakan isi batin tokoh nyata.

### 5.3 Konsep Atlas Chronicles / map-timeline: keadaan dunia circa range tahun

Teks penuh yang mengikat: **`references/atlas-chronicles.md` bagian C**. Perubahan konsep hanya dari Skipper. Intinya:

1. Episode = **keadaan dunia pada satu potongan waktu** (sintesis Skipper 2026-12-24 21:29–21:44 WIB); kebanyakan isinya kekacauan, tetapi kekacauan bukan premis tunggalnya. Penonton dibantu tahu keadaan dunia itu, bukan dibuat merasakan menjadi penduduknya. Peristiwa judul adalah penanda waktu, bukan pusat. Dilarang menempel satu premis/pertanyaan tunggal yang memaksa semua blok menjawabnya (kasus "who pays for it?" episode Baghdad: dangkal, tidak semua blok menjawabnya, rangka tagihan akhirnya dibuang); benang yang dipertahankan melayani keadaan dunia, bukan mengubah episode jadi satu cerita tunggal.
2. **Family utuh** pre–event–post: siapa, kenapa penting, apa efeknya, dan **ironi yang bisa diucapkan satu kalimat**. Tidak bisa → belum layak masuk.
3. **Signifikansi:** yang mengubah keputusan, takhta, atau nasib family lain, **atau mengubah hidup orang banyak (S3(c), dipertahankan keputusan Skipper 2026-12-14)** dengan akibat yang menyambung ke family/kondisi dunia. Bencana atau biografi sekadar setahun tanpa akibat/sambungan = buang.
4. Pendalaman mencakup perang, perjalanan, pernikahan, dan diplomasi, sesuai penggerak family.
5. **Blok per babak**, maks 3 kunjungan per family (tulang babak 4, dinyatakan). Baris pertama blok = jembatan kontras. Kronologi boleh longgar bila dijaga label tahun dan penanda mundur.
6. **Prolog** subjek, objek, dan kejadian tragisnya jelas sejak pukulan pembuka, lalu keadaan dunia di sekitarnya dengan satu ironi terang untuk tiap family, ringkas, tanpa membocorkan hasil (`references/atlas-chronicles.md` §A). Prolog bukan daftar api/katalog wilayah tanpa siapa melakukan apa kepada siapa, dan bukan ajakan merasakan hidup sebagai penduduk ("Imagine living…" dicabut 2026-12-24). **Recall dikurangi:** prolog dan badan naskah maju; mundur hanya bila sebabnya memang harus diceritakan, dengan penanda mundur terucap, bukan perintah "go back" berulang sebagai jembatan. **Penutup** keras, tanpa baris VO sesudah pukulan terakhir.
7. Adegan orang biasa: satu orang/tempat, satu tindakan, satu benda, lalu berhenti.
8. **Pace 110–120 kata/menit termasuk jeda**; napas 2,5 dtk, jeda pindah blok 1,2 dtk, lima hening besar 4 dtk. Durasi boleh naik karena napas/isi, tercatat; tidak pernah karena padding.
9. **Tidak ada skor tanpa rubrik (2026-12-24).** Penilai naskah adalah gerbang script-forge ini (cek mesin GAGAL 0, audit fakta/kejelasan per baris, WAJIB reviewer 0) dan mata/telinga Skipper, bukan angka. Angka rasa reviewer (mis. 6/10, 8,6/10) tanpa rubrik yang dikunci Skipper, tanpa pembanding, dan tanpa penonton bukan ukuran dan tidak boleh jadi target penulisan, alasan memotong/menambah blok, atau bukti naskah membaik; perbandingan versi lawan versi hanya diagnosis. Look-ahead hanya penutup family.
10. **Pola bahasa Skipper mengikat:** prolog subjek–objek–tragedi jelas + satu wilayah satu ironi, jembatan lewat hal yang sudah dikenal, nama bersama peran/asal/hubungan, keterangan eksplisit (armada/pasukan disebut asal + muatannya + pemimpinnya), niat → tindakan → akibat, casus belli berurutan (pemicu + validasi; "peace" hanya sesudah perang sebelumnya diceritakan), kata sehari-hari 1–2 kalimat per baris, detail tapi jangan bertele-tele. **Kalimat eksplisit:** subjek dan objek dinamai; kata ganti hanya bila calon pemiliknya tepat satu dan sudah disebut — kata ganti dramatis tanpa antecedent dilarang (kasus "refusing the Great Khan himself" padahal Möngke belum disebut di prolog). Teks penuh: `references/atlas-chronicles.md` §F butir 1–18.
11. **Baris ringkasan jeda napas (aturan Skipper 2026-12-21 14:07 + koreksi 14:42 WIB, ep2+):** di tiap batas blok/babak naskah memuat baris tersendiri yang diucapkan VO: ringkasan blok/babak yang baru selesai + jembatan ke blok berikutnya. **Vonis Skipper 2026-12-23 17:40 ("kenikmatan menonton"):** baris ringkasan (JN) diucapkan di atas gerak Rel Fullscreen (zoom out + geser menyusuri rel), bukan di still blok asal yang diam; hening 3 dtk hanya di batas babak + sesudah pukulan terberat, transisi biasa tanpa hening dan tanpa tahan napas per blok; quote terverifikasi hanya di batas babak, hening dulu lalu quote ditahan 7 dtk (rumah aturan visual: story-and-shots §"Aturan still episode 2+" + map-timeline ATURAN-AKTIF baris Jeda napas). Urutan lama uji Blok 4 (11:48) "hening singkat 3 dtk dulu, baru baris ringkasan VO" [DIGANTIKAN 2026-12-23 17:40]. Ringkasan bukan hanya teks layar. Blok pertama cukup jembatan masuk. Episode 1 apa adanya.
12. **Saran rasa Opus episode 2+ (dicatat 2026-12-21 atas perintah Skipper; saran Opus, bukan aturan Skipper):** disiplin nama (satu pemeran utama + maks dua pendukung per blok, tokoh sekali lewat jadi peran), larangan cerita ulang (callback satu kalimat), pembuka blok hook adegan bukan formula "Now we move to…", hook/akhir berbentuk adegan (60 detik pertama Blok 1 langsung taruhan; epilog maks 5–6 ekor kronologis/per wilayah, ditutup rekap dunia + jembatan episode berikutnya). Teks penuh + provenance: `references/atlas-chronicles.md` §G; arsitektur napas/bloknya di story-and-shots. Episode 1 apa adanya.
13. **Penyebutan tahun di VO dibolehkan (izin Skipper 2026-12-21 15:36 WIB: "Dan juga boleh penyebutan tahun di script"):** tahun boleh disebut eksplisit di teks VO untuk orientasi penonton, terutama di pembuka blok dan baris jeda napas saat pindah tahun/arc, dan saat lompat mundur/maju agar lompatan terjembatani kata, bukan hanya label tahun layar. Ini izin, bukan kewajiban tiap baris: sebut tahun saat orientasi membutuhkannya, jangan mengulang tahun yang sama beruntun tanpa alasan. Penanda `[TAHUN: …]` tetap label layar terpisah, bukan pengganti penyebutan tahun terucap bila orientasi membutuhkannya.
14. **Sintesis struktur (Skipper 2026-12-24 21:39–21:44 WIB).** Dipertahankan dari perbaikan struktural reviewer: benang dibuka lalu dibayar di blok lain, momen berbalik di tiap babak/klimaks (rencana → gagal → pembalikan oleh tindakan manusia), orang biasa yang memutuskan peristiwa (bukan hiasan, dan hanya yang bersumber — orang biasa karangan tempelan dilarang), blok lemah dipotong — **blok yang isinya penjelasan tanpa adegan dan tanpa tragedi/momen berbalik dipotong atau dijadikan adegan** (pelajaran Blok 7 Tunis/Castile dan Blok 9 India Selatan, dihapus Skipper 2026-12-24: dua gelar cuma surat dan penolong yang menagih, tidak ada yang berbalik), janji ditanam lalu ditepati, sebab perang dan asal pasukan dilengkapi. Dibuang: kerapian paksa — premis tunggal, penutup ironis yang sama jenisnya berulang, kata ganti dramatis, skor tanpa rubrik. Benang melayani keadaan dunia; blok yang tidak menyambung ke benang tidak dipaksa menjawabnya. **Fakta sekunder** (termasuk yang hanya dari ensiklopedia/ringkasan) wajib di-hedge dengan atribusi yang tidak melebihi tingkat sumbernya (§6.3) atau diverifikasi ke sumber yang dibuka sebelum kunci; yang belum terverifikasi ditandai [BELUM VERIFIED] dan tidak jadi fakta persis VO/label.

Rincian struktur per mode (bab, contoh peta beat, rewind, cliff): `references/mode-tutur.md`.

### 5.4 Kedalaman sejak kerangka (menggantikan pendalaman belakangan v2.8.0)

Teks penuh: **`references/atlas-chronicles.md` bagian D**. Gerbangnya tidak berubah; tempatnya pindah dari naskah jadi ke kerangka dan kartu.

1. Prolog dan **tiap blok** diaudit; blok kuat dibiarkan beralasan, blok tipis diperdalam.
2. Kartu *utama* dan *cadangan* (dulu Paket A/B) dipisah sebelum prosa.
3. Tiga syarat sekaligus: signifikansi (keputusan/takhta/nasib family lain atau hidup orang banyak S3(c) yang menyambung), ironi satu kalimat, menyambung.
4. **F-5** ke kronik yang dibuka + dua sumber independen; situs turunan Wikipedia bukan sumber. **Tidak ada kartu LOLOS, tidak ada baris.**
5. Tiap baris baru, dipindah, dipecah, atau dibuang dibaca bersama **dua baris sebelum dan sesudahnya**; cek juga posisi terakhir tokoh.
6. **Napas:** tidak ada rentang VO >140 dtk tanpa [NAPAS]; tiap 5 baris sisipan menambah ≥1 [NAPAS].
7. Urutan blok, prolog terkunci, dan penutup tidak dibuka tanpa keputusan Skipper.

## 6. Penulisan baris

### 6.1 Granularitas baris (kontrak dengan TTS dan clipper)

**Satu ID = 1–2 kalimat, ≤ ~25 kata** (ID dan EN), satu napas bicara; tidak melintasi bab; dialog = satu ucapan. Nama/angka dalam ejaan benar di teks; ejaan-ucap hanya di daftar pelafalan. Baris >25 kata dipecah (kecuali kutipan terdokumentasi yang tak boleh dipotong — beri alasan di catatan).

### 6.2 Mesin kalimat

1. Satu ide per kalimat, rantai sebab-akibat; tulis untuk telinga, hindari klausa bersarang >2.
2. **Ritme mengatur tekanan**: kalimat memendek saat tekanan naik; penerapan penuh menambah ±20–35% kata — hitung di anggaran. Fragmen pendek sebagai pukulan (≤±1/3 kalimat per segmen, di puncak).
3. Satu detail sensorik konkret per adegan. DOKUMENTER: secukupnya; DRAMATIS: inti. Biografi: sensorik tidak boleh menciptakan fakta biografis.
4. Subteks benda: emosi dibawa benda, tidak diumumkan.
5. **Larangan kata penilaian sebagai kesimpulan emosi** ("mahal", "berharga", "menyakitkan"; EN: "heartbreaking", "incredible", "priceless") — ganti dengan akibat terukur/terlihat.
6. Dilema dua pilihan buruk **hanya** bila keduanya tercatat di sumber.
7. Hening tertulis: reveal/payoff ditandai di kolom catatan `jeda=1` (bukan di teks baris).
8. Target panjang kalimat dan kepadatan slang per register: `references/profil-register.md`. Angka v1 (7–11 kata/kalimat) hanya cek kewajaran untuk register santai/narasi pendek, bukan kuota global.
9. **Angka yang sama, rujukan berbeda (S-3, ditanam 2026-12-05 dari review pola Peraliya)**: bila satu angka muncul dengan ≥2 rujukan berbeda (orang, jarak, jumlah korban), kemunculan kedua dan seterusnya membawa penanda rujukannya di kalimat yang sama. Bila dua angka berujukan berbeda dapat dibaca penonton sebagai bertentangan (korban melebihi isi kendaraan), naskah menjelaskan celahnya di tempat angka kedua muncul — satu kalimat cukup — bukan membiarkannya menggantung sampai bab perdebatan, dan bukan menghapus salah satunya. WARN; FAIL bila pasangan angkanya dapat dibaca sebagai kontradiksi faktual. Kasus kanonik: "1.700" di Peraliya lama = orang di atas kereta, kilometer, dan korban meninggal — tanpa satu pun penanda rujukan.

### 6.3 Atribusi dan klaim satu sumber

SATU SUMBER masuk hanya dengan rumusan berjarak. **Variasikan** frasa atribusi (ID: "menurut penuturannya", "tercatat dalam…", "ia sendiri kelak menulis", "sumber lain menyebut"; EN: "by her own account", "records show", "she later wrote") dan **batasi kerapatan**: untuk DOKUMENTER, atribusi dalam kalimat adalah **PITA, bukan lantai (A-1, ditanam 2026-12-05 dari review pola Peraliya)**: 4,0–7,0 per 100 kata [T] DAN baris yang memuat penanda atribusi ≤ 1/3 jumlah baris [T]. K4 di bawah lantai menandakan klaim rawan kurang berjarak; di atas plafon menandakan narator membaca catatan kaki — keduanya penyimpangan; baris ber-atribusi >50% = FAIL. Posisi: atribusi MENGIKUTI klaimnya (klaim dulu, sumber sesudahnya atau pindah ke kartu layar/deskripsi); baris yang DIBUKA formula atribusi maksimal 1 dari 5 baris [T], dan tidak pernah di dalam jendela hook, kecuali atribusinya sendiri adalah beritanya. DRAMATIS memindahkan sumber ke label layar dan deskripsi, dan memakai atribusi dalam kalimat hanya untuk isi batin dan klaim rawan (≤2,5/100 kata). Bedakan SATU SUMBER yang tak kontroversial (jabatan, gelar) dari yang rawan; yang rawan wajib berjarak.

**Kekuatan atribusi tidak melebihi tingkat sumber (F-1, ditanam 2026-12-05 dari review pola Peraliya).** Rumusan atribusi tidak boleh menyatakan otoritas lebih tinggi daripada status sumber di lembar fakta: sumber tingkat 3/ensiklopedia/satu rantai tidak menjadi "catatan resmi"; reportase yang mengutip sebuah dokumen tidak menjadi dokumennya ("laporan penyelidikan" hanya bila laporan itu sendiri tercantum sebagai sumber); satu rantai tidak menjadi jamak ("para sejarawan" untuk satu penulis). Atribusi yang menaikkan sumber adalah penyimpangan fakta, sejajar fakta di luar lembar. FAIL (kelas fakta) di §7.1. Kasus kanonik: Peraliya lama menyebut "catatan resmi" untuk fakta bersumber satu rantai ensiklopedia, dan "laporan penyelidikan" untuk reportase koran yang mengutip bukti penyelidikan.

**Atribusi harus menunjuk sumber yang bisa diperiksa (A-2, ditanam 2026-12-05 dari review pola Peraliya).** Frasa atribusi wajib menamai sumber yang terdaftar di lembar fakta — lembaga, orang, atau dokumen yang benar-benar ada di daftar sumber. Frasa berbentuk "catatan <peristiwa> itu", "catatan resmi" tanpa nama, dan sejenisnya adalah atribusi hampa dan dilarang: ia berbunyi hati-hati tanpa bisa diperiksa. Bila sumbernya satu rantai ensiklopedia, tuliskan apa adanya atau pindahkan ke deskripsi. WARN; menjadi FAIL bila frasa hampa menopang klaim SATU SUMBER atau klaim rawan. Kasus kanonik: enam frasa "catatan … itu" berbeda di Peraliya lama, tak satu pun menunjuk sumber yang bisa diperiksa.

### 6.4 Kutipan

Kutipan lisan terdokumentasi berbahasa asing **diterjemahkan** tanpa menambah nada, motif, atau penekanan; teks asli dan sumber dicatat di audit. **Batas: satu kutipan <15 kata per sumber**; tidak membacakan artikel/transkrip pihak lain; sisanya parafrase dengan kata sendiri. Mengarang kutipan dilarang. DOKUMENTER: kutipan dibaca narator dengan atribusi. DRAMATIS: kutipan terdokumentasi menjadi baris dialog `D<nn>` bertanda penutur — bukan dialog baru.

### 6.5 Nuansa per baris dan dialog (ringkas)

Baris membawa catatan sutradara dengan kosakata tetap: `emosi-batin · suasana · emosi · tempo · tekanan · jeda · volume · token-suara`; **emosi campuran = dominan + bocor** (`dominan: pasrah-sedih · bocor: takut (lewat getar suara)`). Untuk tokoh nyata, emosi batin hanya sebagai *tafsir akting* di kolom catatan dan konsisten dengan fakta; tak pernah di teks narasi/subtitle sebagai fakta. Tabel momen dialog, token suara, penanda penutur subtitle, dan kartu teks tanpa-suara: `references/dialog-subtitle-kartu.md`.

### 6.6 Tag baris (mesin-bacaan, di awal kolom catatan)

Format: `[jenis=…; kala=…; kait=…; putar=ya; rekon=…; jelaskan=ya; jeda=…]`.
`jenis`: ADEGAN · EKSPOSISI · ATRIBUSI · KUTIPAN · JEMBATAN · DISCLAIMER; `kala`: PRESEN · LAMPAU · NETRAL; `kait`: CLIFF · PERTANYAAN · — (DOKUMENTER: kait ulang `PERTANYAAN` minimal tiap ±90 dtk waktu ucap [T], boleh di tengah bab (perbaikan C2/A1-A3, 2026-12-03)). **Cakupan jalur Atlas (dicek 2026-12-22):** Atlas bermode DOKUMENTER (§3.1a) dan aturan kait ulang ini tidak menulis pengecualian Atlas (beda §3.4/S-5 yang eksplisit non-Atlas), tetapi `references/atlas-chronicles.md` tidak menyebut kait ulang/rehook sama sekali dan angkanya berstatus [T] (target rancangan, belum diukur). Kesimpulan jujur: secara harfiah ia target [T] DOKUMENTER yang ikut terbaca untuk Atlas, **bukan gerbang FAIL Atlas dan bukan aturan terkunci Skipper** — pakai sebagai diagnosis `jarak_loop_maks` saja; menjadikannya gerbang Atlas atau mengecualikan Atlas secara resmi menunggu vonis Skipper; `putar`: ya pada baris yang memutar balik sesudah cold open atau sesudah pembuka lompat-maju H-7; `rekon`: LINGKUNGAN · TINDAKAN (lapis 1–2, tak bersumber) · BATIN-SENDIRI (lapis 3, bersumber) — hanya DRAMATIS, dan hanya untuk detail yang **bukan** fakta bersumber (fakta bersumber tidak diberi `rekon`); `jelaskan`: ya (baris yang menjelaskan mekanisme/sebab); `jeda`: detik sesudah baris. Tag dihitung `scripts/naskah_cek.py ukur`. Tag adalah penilaian penulis dan bisa ditinjau user; metrik bebas-tag (atribusi, sensorik, tumpang-tindih 5-gram, jumlah baris D) dilaporkan berdampingan agar tag tidak menjadi satu-satunya bukti. **Ukur pertanyaan dari teks, bukan dari tag (H-2, ditanam 2026-12-05 dari review pola Peraliya):** tag `kait=PERTANYAAN` hanya sah bila baris itu sendiri memuat kalimat tanya, atau baris sisipan yang menempel padanya memuatnya; tag PERTANYAAN tanpa teks tanya dalam baris yang sama = temuan lint. `jarak_loop_maks` dilaporkan dalam dua angka — berbasis tag dan berbasis teks terucap; angka yang dipakai §7.1 adalah yang berbasis teks — khusus Atlas statusnya diagnosis saja, bukan gerbang FAIL (lihat cakupan Atlas di atas).

### 6.7 Baris baru wajib dibaca bersama baris sesudahnya (ditanam 2026-12-12, review Opus naskah v3.6)

Setiap baris yang **baru, dipindah, atau dipotong** wajib dibaca bersama baris sebelum **dan sesudahnya** sebelum rekam — jangan menilai baris sendiri-sendiri. Periksa rujukan yang menggantung ke baris tetangga: kata ganti ("he", "it"), penunjuk waktu ("that year", "in June", "one year"), "still", dan "another" — tahun/nama terakhir yang disebut baris baru adalah yang akan ditangkap rujukan baris sesudahnya. Pola ini berulang empat kali di v3.6 (V045a→V046 "He died" terdengar Philip; V070→V071 "That year" terdengar 1177; V134a→V135 "One year" kabur; V186→V186a "In June" tanpa tahun). Uji dengar konteks (baris sebelum + baru + sesudah disambung) adalah bukti gerbangnya sebelum baris baru dinyatakan lolos.

## 7. Gerbang kualitas

### 7.1 Daftar cek (semua lolos, hasil dicatat di akhir dokumen)

- [ ] **Header lengkap** (§1.4): jenis, mode, register, bahasa, format, diksi, hook, narator.
- [ ] **Audit fakta per baris**: tiap baris FAKTA menunjuk ID lembar fakta; 0 fakta di luar lembar; SATU SUMBER berjarak (dihitung sebagai n dari m baris berjarak, dari cek script-analyzer lapis (6) — F-3, ditanam 2026-12-05); tak ada klaim totalitas/negasi di luar lembar. **Kesetiaan parafrase (F-2, ditanam 2026-12-05 dari review pola Peraliya)** — audit per baris memeriksa empat hal: (a) cakupan ID; (b) RUJUKAN — kata ganti dan frasa penunjuk menunjuk objek yang sama dengan fakta sumbernya; (c) CAKUPAN — tempat, kuantifier, dan syarat di baris tidak lebih luas dari fakta sumbernya; (d) PENANDA — penanda perkiraan/turunan pada fakta ("±", "sekitar", "perkiraan", turunan aritmetika) tidak gugur di baris, dan angka turunan tidak ditulis sebagai angka terukur. **Kekuatan atribusi (F-1)**: label atribusi di teks tidak melebihi tingkat/status sumbernya di lembar fakta (§6.3). **Siapa-melakukan-apa (F-5)**: adegan tokoh/pertempuran/diplomasi dicocokkan subjek–tindakan–objek–urutan ke kronik/sumber asli; 0 arah tindakan hanya dari ringkasan, 0 subjek-objek tertukar, 0 tindakan kolektif dipersempit tanpa dasar. **Presisi tanggal (F-4)**: tiap tanggal berpresisi hari menunjuk entri `direktori#`/`lf:` dengan hari yang sama; 0 tanggal bersumber `naskah:`/`warisan:`. FIKSI: tiap baris konsisten dengan story bible; FIKSI-BERBASIS-NYATA: cek anonimisasi + disclaimer ada.
- [ ] **Hook** memenuhi §4 untuk modenya; 3 pembuka ditulis; janji hook dibayar di akhir; **uji pembeda H-1** lolos (faktor pembeda hadir di 15 dtk pertama); **apa–di mana–kapan H-3** lengkap di 30 dtk pertama (atau penahanan satu unsur tertanda di peta beat); DOKUMENTER: ≥1 **pertanyaan terucap H-2** di pembuka; `jarak_loop_maks` berbasis teks ≤ ±90 dtk [T] dicatat sebagai **diagnosis saja — untuk Atlas bukan gerbang FAIL §7.1 dan bukan aturan terkunci Skipper** (cakupan Atlas §6.6); **nol baris meta H-4** di 3 baris pertama.
- [ ] **Pembuka (H-5/H-6/H-7)**: tokoh pembawa dinamai ≤60 dtk (panjang/episode: semua ≤180 dtk) sambil memegang tindakan; tiap segmen 60–90 dtk dalam 180 dtk pertama punya baris taruhan (kolom `Taruhan segmen` terisi) dan batas prosedural §4.5 dipenuhi; bila lompat-maju dipakai, syarat (a)–(e) dan uji klimaks H-7 lolos.
- [ ] **Premis adegan (H-8)**: peta struktur memuat kolom `Premis` (ID baris pertama tiap pergantian + P1/P2/P3/P4 + pengecualian E1–E4 yang dipakai). Tiap baris pertama adegan memuat tempat + waktu + subjek bernama; 0 nama yang menunggu baris kedua.
- [ ] **Arah waktu (H-8 P4/c)**: tiap lompatan mundur punya penanda mundur terucap DAN `kilas_balik=true` di plan rel. 0 "Meanwhile" tanpa tumpang-tindih waktu. Tiap lompat-maju keluar rentang punya penanda maju terucap.
- [ ] **Kembali dari sisipan (H-8 c)**: sesudah sisipan kilas balik atau prolepsis, baris kembali menyebut ulang tahun masa kini.
- [ ] **Durasi (S-5, non-Atlas)**: target tercatat sebelum peta beat; total ≤+20% dari target (>+10% beralasan); bila dipadatkan, urutan pemotongan §3.4 dicatat di `## Hasil gerbang`. **Atlas: butir S-5 ini tidak berlaku** — cek estimasi awal + alasan napas/signifikansi tercatat bila durasi naik (`references/atlas-chronicles.md:95` menang); tidak ada FAIL >+20% dan tidak ada padatkan demi menit.
- [ ] **Kejelasan (S-5e, non-Atlas)**: tiap tambahan kejelasan termasuk tepat satu jenis K1–K5 (§3.4 butir 5); fakta konteksnya tercatat di LF dengan ≥2 sumber; tabel tambahan (ID, K, kata, sumber) ada di `## Hasil gerbang`; H-5/H-6/H-7 diukur ulang; total tetap ≤+20%. **Atlas:** tambahan kejelasan/napas dicatat alasannya + persetujuan Skipper, tanpa plafon +20%.
- [ ] **Judul (J-1)**: judul utama lolos uji pindah dan tidak berpola terlarang. **Kartu vs gambar (V-1)**: bila gambar sudah dipilih, tiap kartu dicek mata per klausa di samping `audit_teks_layar`.
- [ ] **Register konsisten**; register break 0 atau 1 di puncak.
- [ ] **Mode terpenuhi** (§7.3): metrik mode di dalam pita masing-masing.
- [ ] **Humanize** (§7.2) lulus uji baca-keras (dilakukan manusia/ASR; agen menandai TIDAK TERUKUR bila tak bisa).
- [ ] **Ritme**: total kata cocok durasi target ±10% (non-Atlas; Atlas: cocok estimasi awal + kenaikan napas/signifikansi yang tercatat, bukan target menit) pada tempo §3.1; panjang kalimat dalam pita register; ≥1 fragmen per segmen di pukulan/penutup (FORMAL: ≥1 fragmen penekan per bab di titik puncak, 8–18% kalimat [T], plafon ≤1/3 kalimat per segmen (perbaikan C2/A1-A3, 2026-12-03)).
- [ ] **Tempo tertambat**: tempo header = pace terukur suara narator terkunci (vo-manifest, ≥20 unit; skill `produksi-vo`). Bila belum pernah diukur dan 2,3 dipakai, butir ini ditandai **`tempo-asumsi`** di `## Hasil gerbang` — lolos bersyarat, dan G-SCRIPT-IN/produksi-vo wajib mengukur ulang sebelum timing dikunci (perbaikan C5/A7, 2026-12-03).
- [ ] **Granularitas**: semua baris ≤ ~25 kata dan ≤2 kalimat (lint menandai keduanya).
- [ ] **Peta beat, setup→payoff, kurva tekanan** lengkap (kecuali jalur ringan); **kalimat poros S-1** tertulis di peta beat dan padanannya muncul sebagai teks terucap.
- [ ] **Nuansa terisi** untuk baris puncak; 0 kalimat menamai emosi sebagai kesimpulan.
- [ ] **Etika/kebijakan** (§8): label AI/rekonstruksi/fiksi/disclaimer ada; 0 detail grafis; 0 pembacaan verbatim.
- [ ] **Naskah bersih TTS** ada, identik dengan kolom narasi, tanpa arahan panggung; daftar pelafalan terpisah.
- [ ] **Atlas Chronicles / map-timeline (§5.3)**: tabel kerangka terisi penuh dan disetujui; 0 family yatim; tiap event lolos signifikansi §5.3 butir 3 (termasuk S3(c) yang menyambung); maks 3 kunjungan (tulang babak 4, dinyatakan); tiap blok dibuka jembatan kontras; prolog tidak membocorkan hasil dan janjinya dibayar; tidak ada baris sesudah pukulan terakhir; pace 110–120 termasuk jeda, lima hening besar; 0 what-if; kenaikan durasi beralasan dan tercatat.
- [ ] **Kedalaman dan mesin (§5.4, §10.2)**: `naskah_stage.py sumber` GAGAL 0; `cek` GAGAL 0 (revisi: dengan `--lama`) dan tiap BACA dijawab; baris berubah dibaca bersama dua tetangga di tiap sisi.
- [ ] **Review (§7.5)**: satu review penuh + review diff dengan 0 WAJIB tersisa; sesudah kunci, `sinkron` GAGAL 0 sebelum rakit.
- [ ] **Clip-On** (bila terpasang, §1.5): nama + mode + kelas bukti tercatat di header; target angka kelas TERUKUR/CAMPURAN dibandingkan di `## Hasil gerbang` dengan deviasi beralasan; 0 target angka berasal dari clip-on kelas KESAN; 0 fakta/mode/register diubah oleh clip-on.

### 7.2 Humanize dan lint

Uji baca-keras; bersihkan kata sambung baku/AI, kalimat seragam, pembuka eksposisi datar. Lint **ditandai untuk keputusan manusia, bukan auto-gagal**, dan dijalankan oleh skrip dengan **batas kata** dan hanya pada kolom narasi + bagian naskah bersih (header dan tabel tidak dilint):

```
python3 scripts/naskah_cek.py lint naskah-<slug>.md --bahasa id|en
python3 scripts/naskah_cek.py ukur naskah-<slug>.md --bahasa id|en --tempo <tempo header>   # map-timeline: --tempo 2.24 (laju_naskah manifest speed 92); bawaan skrip 2.3 hanya untuk suara ID yang belum diukur
python3 scripts/naskah_cek.py kontras naskah-A.md naskah-B.md --bahasa id
```

**Lint pembuka klise (disetujui Skipper 2026-12-15; gagasan daftar
Grow With Kaz, ditulis ulang).** Baris pembuka yang memakai formula
klise ditandai lint untuk keputusan manusia: EN "In today's video",
"Have you ever wondered", "What if I told you", "Welcome back to the
channel", "Before we begin"; ID "Di video kali ini", "Pernahkah kamu
bertanya-tanya", "Bagaimana jika kukatakan", "Selamat datang kembali",
"Sebelum kita mulai". Pembuka wajib memenuhi doktrin hook §4 (taruhan/
pertanyaan spesifik peristiwa), bukan formula kanal. Kategori ini
dicatat sebagai aturan lint; penegakan di `naskah_cek.py` menyusul saat
skrip diperluas — sampai itu ada, diperiksa manual di gerbang §7.1.

Daftar kata ID dan EN ada di skrip (`--tampilkan-daftar`) dan dirangkum di `references/profil-register.md`. Kata penilaian, klaim totalitas ("selalu", "semua", "satu-satunya", "pertama kali"; EN: "always", "never", "everyone", "first ever") wajib cocok dengan lembar fakta; "rumah sakit" tidak lagi ditandai "sakit".

### 7.3 Uji kontras mode (bila ada dua versi atas fakta yang sama, atau untuk memeriksa satu naskah)

Metrik terukur, pita, dan ambang kontras ada di `references/mode-tutur.md` §4 (K1 kala-kini %, K2 % adegan, K3 cold open ya/tidak, K4 atribusi per 100 kata, K5 cliffhanger, K6 baris penjelas, K7 baris dialog, K8 tumpang-tindih 5-gram). **Dua versi dinyatakan berbeda** hanya bila ≥5 dari 7 selisih memenuhi ambang **dan** tumpang-tindih 5-gram ≤20%; bila tidak, tulis ulang versi yang menyimpang — bukan dengan mengganti kosakata, tetapi dengan mengubah **struktur** (unit bab, urutan, kala, kait).

### 7.4 Gerbang persetujuan user (kunci terakhir)

Tunjukkan: naskah + header + tabel setup→payoff + audit fakta + hasil lint + hasil ukur/kontras + label etika. Status **TERKUNCI** hanya dengan persetujuan yang jelas. Verdict user mengalahkan metrik. **Maks 2 ronde revisi** per gerbang; sesudahnya beri pilihan (sederhanakan, potong, ubah rute), bukan ronde ketiga diam-diam. Sesi tanpa user: berhenti sebelum gerbang ini, status **BELUM**, laporkan butir yang menggantung.

### 7.5 Review, kunci, sinkron

Berlaku untuk naskah stage; rincian di `references/atlas-chronicles.md` bagian E, brief siap salin di `references/atlas-templat.md` §4–§5.

1. **Cek mesin dulu.** Naskah dengan GAGAL >0 tidak dikirim ke reviewer.
2. **Review penuh satu kali.** Temuan per aspek §5.3 sebagai WAJIB dan SARAN terpisah, tanpa skor angka (§5.3 butir 9). Reviewer membuka sumber baris berisiko dan tidak mengubah naskah.
3. **Tambal semua WAJIB dalam satu versi baru**; versi lama tidak ditimpa. Rumusan reviewer adalah draf: cek kartunya dan dua baris tetangganya.
4. **Putaran berikutnya hanya paket diff** (`naskah_stage.py paket`). Ulangi sampai **0 WAJIB**: nol fakta salah, nol urutan rusak, napas lolos. SARAN tidak memicu putaran; gerbang juga tidak lolos hanya karena putarannya habis.
5. **Uji baca keras teks**, lalu **kunci oleh Skipper** (§7.4). Uji teks bukan pengganti telinga Skipper atau uji lafal suara.
6. **Sinkron shot plan dan subtitle satu kali, dari teks terkunci**, lalu cue dibuat ulang dari VO terukur sebelum rakit. Gerbang: `naskah_stage.py sinkron` GAGAL 0. VO direkam hanya dari teks terkunci.

## 8. Etika dan kebijakan (ringkas; rincian di `references/etika-kebijakan.md`)

- **Tragedi nyata:** hormati korban; tanpa sensasionalisasi penderitaan; tanpa detail grafis kematian/cedera (iklan terbatas); tidak menyebut identitas korban privat tanpa dasar publik; keluarga korban dipertimbangkan.
- **Penyintas hidup & yang masih anak/remaja saat kejadian:** gunakan sumber yang ia sendiri bagikan; tanpa isi batin karangan; visual tanpa wajah hasil AI untuk orang nyata; hindari detail yang membuka privasi (alamat, anak, kesehatan di luar yang ia publikasikan).
- **Tuduhan** terhadap perusahaan/orang nyata: hanya yang ada di putusan/laporan resmi, dengan atribusi ("penyelidik menyimpulkan…"); bukan opini tersembunyi.
- **Pengungkapan AI:** visual fotorealistis yang mengubah atau merekonstruksi peristiwa/orang nyata → aktifkan label "AI use" di Studio dan sebut di deskripsi; lebih aman: ilustrasi non-realistis, siluet, grafik. TTS dan bantuan naskah tidak wajib diungkap.
- **Konten tak autentik:** tiap video wajib punya sudut dan riset sendiri; jangan templat massal (variasikan hook, urutan beat, panjang, sudut); jangan membacakan artikel/transkrip orang (sintesis ≥3 sumber + sudut sendiri; satu kutipan <15 kata per sumber).
- **Label wajib:** FAKTA-DRAMATIS → kartu + deskripsi rekonstruksi; FIKSI → "cerita fiksi"; FIKSI-BERBASIS-NYATA → disclaimer (naskah + deskripsi).
- Ringkasan kebijakan platform bertanggal 2026-11-30 (dapat berubah — verifikasi ulang sebelum rilis).

## 9. Antarmuka

Masukan opsional: **clip-on style** (§1.5) — seri `video-creator-clip-on-style`; pada gerbang G-SCRIPT-IN produksi video-creator, clip-on menyuplai mode terpilih + target struktur + target WPM, dan skill ini menulis naskah terhadap target itu.
Masukan opsional: **laporan analisis** — playbook dari **video-analyzer**, temuan dari **script-analyzer**, dan resep dari **audio-analyzer** boleh masuk sebagai **bahan penulisan** (pola struktur, target angka terukur, resep suara) dan dicatat di header baris `Referensi analisis:`. Kedudukannya tegas: bahan analisis **tunduk pada lembar fakta / story bible** — ia menyuplai *cara menyajikan*, tidak pernah menjadi sumber fakta baru, tidak menambah klaim, dan tidak mengubah keputusan §1. Angka dari laporan analisis hanya boleh menjadi target bila kelas buktinya mengizinkan (prinsip yang sama dengan §1.5: TERUKUR/CAMPURAN boleh, KESAN kualitatif saja).
Standar bersama lintas skill (peta loudness, dua arti "42 karakter", peta gerbang naskah-terkunci, glosarium istilah yang bertabrakan): **`references/standar-lintas-skill.md`** — peta rujukan lintas skill; angka loudness sendiri satu pemilik di `assembly-and-delivery`, bukan di peta ini.
Keluaran (§10) menjadi masukan: **clipper-ultimate** (jalur K9 video panjang mendelegasikan doktrin hook video panjang ke skill ini; konverter `scripts/naskah_to_clipper.py` membaca kolom tabel `ID | Bab | Narasi / Dialog | Catatan sutradara | Niat visual | Sumber | Kata | Est. dtk` dan bagian `## Naskah bersih untuk TTS` — **nama kolom dan judul bagian tidak boleh diubah**); skill produksi stickman/dokumenter/faceless mana pun (opsional). Bukan urusan skill ini: casting dan produksi suara (satu sumber suara per tokoh, kunci per seri), pelafalan final, produksi visual, timing subtitle, perakitan, dan QC. Perubahan sesudah terkunci hanya lewat pengulangan §7.

## 10. Format keluaran: `naskah-<slug>.md`

Dua bentuk sah. Jangan dicampur.

### 10.1 Format tabel (semua naskah lain)

Susunan berkas (urutan dan judul bagian). Contoh lengkap yang lolos gerbang dan terbaca konverter clipper: **`examples/naskah-lentera-terakhir.md`** (fiksi murni, 13 baris, jeda tertulis 4,0 dtk).

1. **Header** (§1.4) + status.
2. `## Peta beat` — tabel §5.1 (jalur ringan: satu baris alur).
3. `## Tabel baris` — **kolom persis**: 

| ID | Bab | Narasi / Dialog | Catatan sutradara | Niat visual | Sumber | Kata | Est. dtk |
|---|---|---|---|---|---|---|---|
| S01 | 1 | "Dua puluh jam sesudah langit…" | [jenis=ADEGAN; kala=PRESEN; kait=—; jeda=1] dominan: tenang-berat | foto arsip dermaga, zoom pelan | F1 | 9 | 3,9 |

   ID narasi `S<nnn>`, dialog `D<nnn>`. Versi naskah berikutnya boleh memakai awalan versi `V<nnn>` (urutan baru) atau `N<nn>` (baris tambahan), dengan sufiks huruf untuk sisipan (`V015a`). Pola tunggal: `^[SDNV]\d{2,3}[a-z]?$`. Skema ID dicatat di header (baris `Skema ID:`), dan tabel padanan ID lama → baru dicatat di `## Hasil gerbang`. Satu ID tidak pernah dipakai untuk dua baris berbeda dalam satu versi; ID dipakai semua tahap hilir. **Bentuk tetap tabel §10:** naskah berbentuk daftar (`- **V001** …`) tanpa `## Tabel baris` dan `## Naskah bersih untuk TTS` = format salah untuk bentuk tabel (alat membacanya 0 baris, §3.1a); naskah blok memakai §10.2. **Alat sudah mengikuti (2026-12-10):** `ID_RE` + regex naskah bersih `naskah_cek.py:22/:130`, `BOCOR_KODE` `:68` (+ N/V/sufiks), dan `ID_BARIS` `produksi-vo/scripts/vo_manifest.py:34` memakai pola di atas. `Est. dtk = kata ÷ tempo` (tempo dalam kata/dtk; contoh: 9 ÷ 2,3 = 3,9) (jeda tertulis dan napas antar bab ±1,5 dtk dihitung terpisah di kaki tabel: total kata, total dtk, +jeda, deviasi dari target). Niat visual wajib untuk dokumenter/faceless; untuk FIKSI boleh ringkas. **Tag opsional di awal sel Niat visual** (perbaikan C4/A6, 2026-12-03; usulan SF-6): `[beat=LOKASI|PERJALANAN|DATA|RANGKAIAN|ADEGAN|TOKOH|DOKUMEN; bunyi=<peristiwa bunyi konkret atau —>] <deskripsi>`. `bunyi=` dibaca pencipta-bgm-sfx sebagai kandidat cue, sehingga peristiwa bunyi naskah tidak hilang. `beat=` adalah usulan jenis beat untuk story-and-shots, sedangkan planner tetap yang memutuskan. Nama kolom tidak berubah, jadi konverter tidak terdampak.
4. `## Tabel setup → payoff`; `## Tabel momen dialog` (bila berdialog; `references/dialog-subtitle-kartu.md`).
5. **`## Naskah bersih untuk TTS`** — **wajib**, satu baris per ID, format `S01 | teks persis kolom narasi`. Tanpa arahan panggung, tanpa `[HENING]`, tanpa tanda kurung penonton; judul bab sebagai baris `### Bab n` (diabaikan pembaca ID). Jeda hidup di tag `jeda=` pada tabel. Teks **identik** dengan kolom narasi.
6. `## Daftar pelafalan` — terpisah: nama, angka, istilah asing, singkatan → ejaan-ucap + bahasa asal (hanya untuk input TTS; naskah dan subtitle tetap ejaan benar).
7. `## Label dan deskripsi` — kartu layar (rekonstruksi/fiksi/disclaimer), teks deskripsi (sumber, label AI, disclaimer), daftar bab dengan penanda waktu, judul alternatif. **Semua isinya teks tampil: bebas ID internal dan istilah kerja (§11 butir 14; dicek lint `bocor-internal`)** (perbaikan C1/A2, 2026-12-03).

**Pola judul (J-1, ditanam 2026-12-10 dari vonis "menarik?" pilot 1204).** Judul utama dan judul alternatif tidak memakai pola berikut (EN/ID, termasuk variasi kata kerjanya): (1) "The Year That Changed/Remade/Shaped [the World/History/Everything]", bentuk "<tahun>: The Year That…", "Tahun yang Mengubah Dunia"; (2) "How One [Year/Day/Man/Battle] Changed [History/the World]" / "Bagaimana Satu … Mengubah Sejarah"; (3) "… That Changed History / the World Forever" / "… yang Mengubah Sejarah Selamanya"; (4) "The Untold/Hidden/Forgotten Story of …" / "Kisah yang Tak Pernah Diceritakan" / "Sejarah yang Disembunyikan"; (5) "Everything You Need to Know About …", "You Won't Believe …"; (6) superlatif tanpa rumusan berjarak dari lembar fakta (H-1). Hook terucap yang memakai tata bahasa pola (1)–(3) ikut gagal (kasus S001). **Uji pindah:** ganti tahun/tokoh/tempat di judul dengan peristiwa sekelas lain; bila judul masih berlaku tanpa mengubah kata lain, judul gagal. **Pola yang disarankan** (diisi dari fakta, bukan karangan): (a) **ironi konkret** — hasil yang berlawanan dengan niat ("A Crusade Meant for Egypt Took Constantinople Instead", dari S008); (b) **tokoh + tindakan tak terduga** — nama atau ciri terdokumentasi tokoh pembawa (H-5) + apa yang ia lakukan; (c) **sebelum/sesudah konkret** — dua keadaan bernama yang bisa diperiksa di peta atau lembar fakta. Judul wajib dibayar isi (larangan clickbait §4.3). FAIL bila judul utama memakai pola terlarang; WARN bila judul alternatif. Bila rumus judul clip-on (§1.5) menghasilkan pola terlarang, J-1 menang. Dasar bukti: Tes C modul niche — pola "year that changed…" 0/3 di kanal kecil (sampel kecil, [T]).

**Kartu cocok dengan gambarnya (V-1, ditanam 2026-12-10 dari keputusan #9 SH010).** Teks kartu, panel, atau label layar wajib cocok dengan apa yang terlihat di gambar (still/panel) yang tampil bersamanya — fakta yang benar saja tidak cukup. Tiap tempat, tokoh, atau benda yang disebut kartu harus (a) terlihat di still itu, atau (b) terlihat di peta pada frame yang sama (marker, wash, jejak) DAN klausanya membawa penanda tempat eksplisit yang memindahkan mata penonton ("far to the east, …" — aturan "kartu dua tempat" map-timeline). Bila tidak cocok, ubah kartu ATAU still sebelum gerbang lolos; ketidakcocokan tidak diterima dengan catatan. **Pemeriksa:** gerbang otomatis `audit_teks_layar` (map-collage-events: fakta, sumber baris, hash) DITAMBAH **mata** — agen atau manusia membuka frame bukti tiap shot berkartu dan mencatat cocok/tidak per klausa. `audit_teks_layar` lolos tanpa cek mata = belum lolos. Untuk map-timeline, teks panel dimiliki story-and-shots (§3.1a); naskah ikut bertanggung jawab lewat Niat visual: baris yang menyebut dua tempat menulis tempat mana yang harus terlihat di gambar dan mana di peta. FAIL bila tidak cocok. **Kasus kanonik:** SH010 — kartu "Liber Abaci carried Arab numerals into Europe; one chief united the steppe." di atas still yang hanya menampilkan Pisa; fakta lolos audit, visual tidak cocok; diperbaiki menjadi "…; far to the east, one chief united the steppe."

8. `## Hasil gerbang` — tanggal, cek §7.1, metrik `ukur`, deviasi beralasan, 2 varian hook tak terpilih, status.

### 10.2 Format stage (Atlas Chronicles)

Templat persis: `references/atlas-templat.md` §3. `## PROLOG`, `## BABAK …`, `### Blok n — …`, lalu `- **KODE** [TAHUN: …] — teks VO` (**penanda tahun layar wajib tiap baris VO prolog + semua blok**, tampil subtitle/timeline, bukan VO/TTS/subtitle; rincian + gerbang hitung di `references/atlas-chronicles.md` §F butir 9) dan penanda `[NAPAS]`, `[NAPAS — hening besar …]`, `[ADEGAN BESAR n/12 — …]` (penanda naratif, bukan kuota fullscreen), `[Layar gelap …]`. Tidak ada penanda tirai/kartu babak ep2+ (`[TIRAI]` hanya legacy naskah ep1). Badan berhenti di `## Lampiran`. Sumber hidup di berkas kartu, riwayat di berkas catatan versi, dan Lampiran A dicetak skrip. Pola judul J-1 dan kecocokan kartu V-1 (§10.1 butir 7) tetap berlaku.

```
python3 -I scripts/naskah_stage.py cek naskah.md [--lama lama.md] [--bahasa en|id]   # GAGAL 0 sebelum review
python3 -I scripts/naskah_stage.py sumber naskah.md kartu.md                         # tiap baris punya kartu LOLOS
python3 -I scripts/naskah_stage.py tokoh | lampiran naskah.md
python3 -I scripts/naskah_stage.py paket baru.md lama.md                             # isi review diff
python3 -I scripts/naskah_stage.py sinkron naskah.md shot_plan.json                  # sesudah kunci
```

## 11. Yang dilarang

1. Mengubah fakta demi struktur, ketegangan, atau "kebenaran puitis" (FAKTA). Teknik hanya boleh mengubah ritme, pemenggalan, dan urutan penyajian.
2. Menulis FAKTA tanpa lembar fakta yang lolos §2; menulis FIKSI tanpa story bible.
3. Memulai diksi sebelum jenis, mode, register, bahasa diputuskan dan dicatat.
4. Mengarang kutipan atau dialog tokoh nyata; menerjemahkan kutipan dengan tambahan nada/motif.
5. Menyatakan isi batin tokoh nyata sebagai fakta; dramatisasi di luar tiga lapis §1.2.
6. Menyajikan FIKSI atau FIKSI-BERBASIS-NYATA sebagai benar ("kisah nyata"), atau melewatkan disclaimer/label.
7. Menyamakan DOKUMENTER dan DRAMATIS lewat penggantian kosakata saja; lolos tanpa uji kontras bila dua versi diminta.
8. Padding demi durasi (§3.2); membacakan artikel/transkrip pihak lain.
9. Detail grafis kematian/cedera; menjadikan penderitaan korban hiburan.
10. Narasi yang mendeskripsikan yang sudah terlihat di gambar; penutup ringkasan moral.
11. Mencampur register tanpa alasan cerita atau lebih dari satu break; arahan panggung, penanda penutur, atau ejaan fonetis di teks baris.
12. Meloloskan gerbang dengan butir menggantung tanpa mencatatnya di `## Hasil gerbang`.
13. Memakai angka clip-on kelas KESAN sebagai target penulisan, atau membiarkan clip-on mengubah fakta, menambah bahan, atau memutuskan JENIS/MODE TUTUR/REGISTER menggantikan §1 (§1.5).
14. Teks yang tampil ke penonton (kartu, label layar, keterangan, judul bab, deskripsi, thumbnail) tidak pernah memuat ID internal (`S/D/N/V/F/KF/SH/C-nn`, `K1–K9`) atau istilah kerja (frasa `konflik terbuka`/`tabel konflik`/`perlakuan konflik`, `celah terbuka`/`celah riset`, `lembar fakta`, `rakitan`, `rekon`, `[T]`; kata umum "konflik"/"celah" dalam narasi tetap sah). ID boleh hidup di metadata, bukan di teks tampil; `naskah_cek.py lint` kategori `bocor-internal` memindainya (perbaikan C1/A2, 2026-12-03).
15. Pembuka tanpa tokoh pembawa bernama dalam batas H-5, atau blok prosedural tanpa taruhan di 180 dtk pertama (§4.5); lompat-maju yang tidak memenuhi H-7 atau yang klimaksnya lemah.
16. Non-Atlas: mengisi atau menaikkan durasi target sesudah draf tanpa persetujuan tercatat; meloloskan draf >+20% di atas target (§3.4). Atlas: menaikkan durasi tanpa alasan napas/signifikansi + persetujuan Skipper tercatat, atau memadatkan napas demi menit/target — S-5 >+20% FAIL tidak berlaku di jalur Atlas (`references/atlas-chronicles.md:95` menang).
17. Judul berpola terlarang J-1; kartu yang tidak cocok dengan gambarnya (V-1); tanggal berpresisi hari yang bersumber `naskah:`/`warisan:` (F-4).
18. Pergantian keluarga atau adegan yang baris pertamanya tanpa tempat, waktu, atau subjek bernama (H-8); nama tokoh yang ditunda ke baris kedua; "Meanwhile" untuk peristiwa yang tidak bersamaan; lompatan mundur tanpa penanda mundur terucap.
19. Atlas/map-timeline: menambah family, jendela, orang biasa, atau bencana demi skor/durasi; family yatim; peristiwa judul menjadi pusat; what-if atau look-ahead selain penutup family (§5.3). Menempel premis/pertanyaan tunggal yang memaksa semua blok menjawabnya, atau membuat penonton merasakan menjadi penduduk alih-alih tahu keadaan dunia (§5.3 butir 1).
20. Memberi, mengejar, atau menaikkan skor angka tanpa rubrik yang dikunci Skipper; menilai naskah dengan angka rasa reviewer alih-alih gerbang + mata Skipper (§5.3 butir 9). Kerapian paksa: penutup ironis seragam di hampir semua blok, benang/premis yang mengikat terlalu rapi sampai mengorbankan konsep keadaan dunia dan kejelasan kalimat (§5.3 butir 14).
21. Kunjungan family ke-4 tanpa dinyatakan tulang babak; prolog yang membocorkan hasil; baris sesudah pukulan penutup; kronologi longgar tanpa label tahun/penanda mundur (§5.3).
22. Mereduksi family menjadi perang padahal penggeraknya perjalanan, pernikahan, atau diplomasi; memadatkan napas demi menit; menaikkan durasi tanpa alasan tercatat (§5.3).
23. Menulis adegan tokoh/pertempuran/diplomasi tanpa mencocokkan siapa melakukan apa, kepada siapa, dan urutannya ke kronik/sumber asli (F-5); mempersempit tindakan kolektif jadi satu tokoh tanpa dasar.
24. Menyisipkan atau mengubah baris tanpa membaca dua baris sebelum dan sesudahnya (§5.4 butir 5).
25. Menghitung situs turunan Wikipedia sebagai sumber kedua; sumber kedua wajib teks/buku lain yang dibuka, dengan URL/halaman.
26. Mengunci tanpa audit tiap blok, atau memperdalam blok yang sudah kuat demi keseragaman (§5.4 butir 1).
27. Menaikkan kartu cadangan yang signifikansinya rendah, sumbernya belum tertutup, atau ironinya tak bisa satu kalimat (§5.4 butir 2–3).
28. Menambah baris tanpa napas sebanding, atau memadatkan jeda demi menahan durasi (§5.4 butir 6).
29. Mengunci sebelum reviewer menyatakan 0 WAJIB, atau menimpa versi lama saat menambal (§7.5).
30. Merekam dari teks yang belum terkunci, atau merakit dengan shot plan/subtitle yang tidak identik dengan naskah terkunci (§7.5 butir 6).
31. Menulis prosa Atlas sebelum kerangka disetujui, atau menulis baris dulu dan mencari sumbernya belakangan (§5.4).

## Audit monetisasi 1204 (2026-12-17) — naskah

**WAJIB sebelum render final:**
- Baris kekerasan (daftar di story-and-shots: B4-11, B7-19, B8-13, B8-20/21,
  B11-18, B15-14, B16-11/12, B17-19, B21-05) aman iklan selama nada dokumenter:
  tidak sensasional, tidak detail grafis, akibat disebut tanpa mengumbar cara.
- Kata pemicu (massacre, beheaded, gore, dan sejenisnya) DILARANG di judul,
  thumbnail, dan 500 karakter pertama deskripsi. Di badan narasi boleh bila
  faktual dan dokumenter.
- G-HUMAN pelafalan: nama non-Inggris wajib uji dengar sebelum VO final.
  Daftar 1204 yang belum dicek: Mourtzouphlos, Choniates, Qutb al-Din Aibak,
  Zhongxingfu, Chakirmaut (tambah nama lain yang muncul saat menulis).
  Tandai di naskah dengan [CEK-LAFAL: nama] sampai Skipper mendengar dan
  meloloskan; tanda tidak boleh ikut terbaca VO.

**WAJIB saat upload (bukan render):** label pengungkapan "Altered or synthetic
content"; blok atribusi musik CC BY 4.0 (Kevin MacLeod, 7 trek) + Cliopatria,
Terrarium, Natural Earth, Alegreya di deskripsi dan kartu kredit penutup;
upload Unlisted dulu untuk cek Content ID sebelum publik.

**Catatan untuk Code (bukan skill ini):** episode_audio_1204.json menyebut
prolog memakai The Pyre (bgm02) sementara tabel penempatan memakai Crusade
(bgm01) — samakan sebelum render final.

### Langkah umum semua episode: pindai baris kekerasan dulu

Sebelum still dibuat dan sebelum VO final, setiap naskah baru WAJIB dipindai
untuk baris kekerasan/kekejaman: pembunuhan, eksekusi, mutilasi, pembutaan,
kelaparan ekstrem, kekerasan seksual atau ancaman seksual, pembantaian,
pengiriman kepala/bagian tubuh, pembakaran orang, dan sejenisnya. Hasilnya
dicatat sebagai daftar ID baris episode itu (bukan mengandalkan daftar episode
sebelumnya). Daftar itu dipakai: (1) skill naskah — nada dokumenter, tidak
sensasional, tidak detail grafis, kata pemicu dilarang di judul/thumbnail/
500 karakter pertama deskripsi; (2) skill still — gaya lukisan non-grafis.
Contoh hasil pindai episode 1204: B4-11, B7-19, B8-13, B8-20/21, B11-18,
B15-14, B16-11/12, B17-19, B21-05. Daftar contoh tidak menggantikan pindai.


## Twist Baghdad sesudah kunci style

Izin Skipper 2026-12-21 16:52 WIB: sesudah style visual terkunci, narasi Baghdad terkunci v1.0 boleh di-twist/di-tweak mengikuti visual. Perubahan kata spesifik tetap vonis Skipper; koreksi fakta wajib dan larangan quote belum terverifikasi (Sa'di/Alan Qo'a/Ibn al-Athir) tetap berlaku.


## Klimaks perang (2026-12-24, vonis Skipper Versi A Ain Jalut)

Klimaks perang wajib punya rencana, kegagalan rencana, dan pembalikan oleh satu tindakan manusia; bukan laporan hasil. Manuver yang belum terverifikasi ke kronik memakai atribusi di VO ("By most tellings", "Mamluk accounts say") dan ditandai [BELUM VERIFIED]; label tidak menampilkannya sebagai fakta persis.
