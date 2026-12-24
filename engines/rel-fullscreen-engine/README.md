# Rel Fullscreen Engine

Transisi antarblok Atlas Chronicle (vonis Skipper 2026-12-23 13:57–14:18).
Satu sumber aturan: `skills/map-timeline/ATURAN-AKTIF.md` baris
"Rel Fullscreen". Antarblok hard cut aturan uji DIGANTIKAN engine ini.

## Checklist wajib 5 masukan (Skipper 2026-12-23 14:24)

Render final menolak jalan bila satu saja gagal:

1. **Background TERKUNCI (Skipper 2026-12-23 14:28 "Oke. Kunci")** — aset parchment satu lembar utuh, **di-generate ulang utuh per episode**, judul episode di dalam generate; dilarang tumpuk/patch judul code (judul code Alegreya/patch DIGANTIKAN 14:27); **DILARANG menumpuk/patch elemen di atas background/image generatif hingga background asli terhapus/tertutup** (penegasan Skipper 2026-12-23 15:13 WIB: "Aturan jangan menumpuk (patch) hingga background terhapus juga dicatat ya"): background terkunci tidak boleh ditimpa patch judul/elemen code; bila judul/elemen harus menyatu, generate ulang utuh. Background acuan disepakati, hanya teks judul diganti judul episode; style font/penataan/posisi/hierarki (judul besar serif kiri atas, subjudul italic, ornamen kompas, baris kecil caps `kicker_background`) sama persis acuan. Contoh acuan terkunci + aturan membuat:
   `contoh/background-baghdad-judul-episode.png` + `contoh/ATURAN-BACKGROUND.md`.
2. **Rel timeline — MODEL REL TERKUNCI (Skipper 2026-12-23 14:55
   "Okelah. Kunci rel ini. Tapi backgroundnya bukan ini")** — rel image
   RGBA digambar code dari data arc: rel berwarna per arc (contoh
   7 arc) berhimpit rapat di tengah frame, garis tipis-sedang,
   font arc sangat kecil di kiri, node/bulatan leader line kecil,
   **tanpa angka tahun di dalam/di rel** (tahun hanya di caption
   bawah still; aturan lama tahun di rel DIGANTIKAN 14:41–14:55),
   still kecil (±30 contoh, semua kelihatan satu fullscreen) beragam
   besar-kecil acak, tegak tidak dirotate, acak atas-bawah sebaran
   vertikal sedang, jarak rapat-sedang, leader line tipis, caption
   kecil bawah still = tahun + small description dari script
   (`blok.deskripsi`), rel tidak terpotong still. Acuan model (bukan
   background): `contoh/rel-model-terkunci-20261223.webp` +
   `contoh/ATURAN-REL.md`. Parameter default `MODEL_REL` di engine,
   ditimpa config `model_rel`; disimpan `--rel-out`, dicatat manifest.
3. **Script** — naskah blok dirujuk config (`script.path` +
   `script.penanda` baris VO/quote/ringkasan wajib ditemukan di file);
   quote layar wajib terverifikasi; kata terkunci tidak diubah engine.
4. **Gambar still** — still asli tiap blok yang ditampilkan.
   Placeholder TIDAK lolos final; hanya `--pratinjau` eksplisit yang
   boleh kartu PLACEHOLDER code tertandai, hasilnya bukan final.
5. **Peta** — frame peta tujuan renderer produksi terbaru, level
   wajib dinyatakan config (`blok.peta_level`), lolos gate
   `tools/cek_aset_basi.py` **dan gate warna range coklat acuan
   terkunci lima level** (`tools/acuan-terkunci.json`; perbaikan
   Skipper 2026-12-23 19:22 sesudah frame region pucat render 18:46
   lolos gate asal-usul saja — tercatat segar tidak cukup).

Semua aset gambar nyata wajib lolos gate aset basi; frame lama tidak
pernah dipakai sebagai placeholder.

## Pakai

```bash
python3 rel_fullscreen_engine.py checklist --config contoh-baghdad-blok3-blok4.json --dari blok3 --ke blok4
python3 rel_fullscreen_engine.py render \
  --config contoh-baghdad-blok3-blok4.json --dari blok3 --ke blok4 \
  --out klip.mp4 --contact-sheet sheet.png --rel-out rel-image.png
python3 test_rel_fullscreen_engine.py
```

Config: `judul_episode`, `kicker_background`, `background`, `arc[]` (nama+label+warna),
`blok[]` (kode, label, deskripsi, arc, tahun, posisi atas/bawah, still, peta),
`model_rel` (parameter model rel terkunci 14:55, opsional),
`transisi` {`"<dari>-><ke>"`: {`jenis` (biasa|pukulan|batas_babak,
vonis 17:40), `durasi_jn_dtk` (lama JN di atas gerak rel),
`judul_masuk_dtk`, `fase_dtk` (hanya fase non-vonis), `judul_babak`,
`quote` {teks, atribusi, terverifikasi}}} — quote/judul babak MILIK satu transisi (global
`quote`/`judul_babak` ditolak sejak 2026-12-23 sore), `script` (path +
penanda + opsional `deskripsi_terkunci` JSON {kode: teks}), opsional
`shot_plan` (blok shot plan wajib tercakup), `audio_transisi` (wajib
untuk render final; pink noise hanya pratinjau).

## Pengaman anti "final palsu" (review Opus 2026-12-23 sore, perintah Skipper 15:57)

- **Butir 3 Script**: small description tiap blok wajib ada, bukan
  placeholder (contoh/placeholder/small description/TODO…), ditemukan
  apa adanya di naskah atau `script.deskripsi_terkunci`; label
  placeholder ("Contoh blok N") gagal; caption >2 baris = GAGAL
  (tidak dipotong diam-diam; pratinjau menampilkan elipsis). Teks quote
  wajib ada di baris `[QUOTE LAYAR]` naskah yang tidak bertanda
  JANGAN TAMPILKAN/BELUM — bendera `terverifikasi` saja tidak cukup.
- **Butir 4 Still**: daftar `blok[]` wajib SAMA (isi + urutan) dengan
  heading `### Blok N` naskah, dan memuat semua blok `shot_plan` bila
  dirujuk — config dipangkas tidak lolos. Still wajib unik per blok
  (path dan sha256) dan milik blok itu (nama file/folder memuat
  `B<N>-` atau `blok<N>`).
- **Pratinjau/mockup**: watermark merah "PRATINJAU — BUKAN FINAL" di
  piksel tiap frame/image + metadata (`atlas_status` PNG, `comment`
  mp4); nama keluaran wajib memuat `pratinjau`/`mockup` (final
  dilarang memakainya); `mockup` exit 3 bila checklist gagal; gate
  `tools/cek_aset_basi.py` menolak keluaran itu sebagai input.
- **Gate aset**: atestasi `terverifikasi` hanya berlaku bila mengutip
  vonis Skipper bertanggal-jam dan hanya untuk kunci yang sudah ada
  saat vonis itu; `catat` wajib `--waktu` (mtime tidak dipakai).
  Akibat jujur hari ini: peta Blok 4 `blok4-dosis1-fix-region`
  (render 10:20, atestasi Kowalski) BASI terhadap wash 11:09 →
  butir 5 contoh Baghdad GAGAL sampai peta dirender ulang/divonis.

Keadaan contoh Baghdad sesudah perbaikan: butir 1–2 lolos; butir 3
gagal (deskripsi berbahasa Indonesia tidak ada di naskah v1.0);
butir 4 gagal (5 blok vs 25 heading naskah, still Blok 1/2/3/5
belum ada); butir 5 gagal (peta basi). Benar: bahan final belum ada.

## TERTUNDA vonis Skipper (tidak diputuskan engine)

1. ~~Urutan jeda / letak ringkasan VO~~ — **DIPUTUSKAN Skipper
   2026-12-23 17:40** (seksi "Fase per transisi" di bawah): JN di atas
   gerak rel, hening hanya batas babak + pukulan terberat. Urutan
   "hening 3 dtk dulu lalu ringkasan VO" (11:48) **[DIGANTIKAN
   2026-12-23 17:40]** untuk transisi Rel.
2. ~~Quote tiap transisi vs 4 batas naskah~~ — **DIPUTUSKAN 17:40**:
   quote hanya di batas babak (Baghdad: T03 Juwayni, satu-satunya
   yang terverifikasi).
3. Gaya masuk peta (batas waktu ≤1,4 dtk sudah divonis 17:40): default engine push-in still lalu cut bersih ke
   peta yang mengendap (bukan crossfade) — perlu vonis visual.
4. Rel di atas still fullscreen: satu rel arc tujuan (sekarang) vs
   seluruh klaster, dan tebal garis (sekarang ±5× rel halaman).

## Urutan transisi/penggunaan (ditegaskan Skipper 2026-12-23 15:07 WIB "Nice. Catat juga ini")

1. **Zoom out** — semua still + rel terlihat satu fullscreen.
2. **Geser menyusuri rel + zoom in**, lalu **jeda di level rel**:
   quote terverifikasi + judul babak + hening napas 3 dtk — **dipersempit
   vonis 17:40**: jeda diam + hening hanya di batas babak + pukulan
   terberat, quote hanya batas babak (7 dtk sesudah hening); transisi
   biasa tanpa jeda diam.
3. **Zoom ke satu still blok berikutnya sampai fullscreen**, dengan
   **rel tetap terlihat di atasnya**.
4. **Masuk peta blok itu.**

## Fase per transisi (vonis Skipper 2026-12-23 17:40 WIB — "kenikmatan menonton")

Menyempitkan langkah 2 urutan 15:07 dan menggantikan fase tetap
12,8 dtk ber-hening 3 dtk di tiap transisi **[DIGANTIKAN 2026-12-23
17:40]**:

- **Ringkasan JN diucapkan di atas GERAK rel** (zoom out dari still
  blok asal + geser menyusuri rel), **bukan** di still blok asal yang
  diam (usulan revisi sore "ringkasan di still bookend" **[DIGANTIKAN
  2026-12-23 17:40]**). Gerak tidak berhenti lama; penonton merasa
  dibawa jalan. Lama gerak = durasi JN (`transisi.durasi_jn_dtk`,
  dari vo-manifest).
- **Hening 3 dtk hanya di batas babak + pukulan terberat** (B3-14,
  B4-17, B13-08, B17-16). `transisi.jenis`: `biasa` (default, tanpa
  hening dan tanpa jeda diam; kamera melayang pelan di node tujuan
  selama kata terakhir JN = `layang-node` 1,5 dtk, caption terbaca
  tanpa berhenti), `pukulan` (hening 3 dtk di level rel), `batas_babak`
  (hening 3 dtk lalu quote ditahan 7 dtk bila ada, atau tahan judul
  1,5 dtk).
- **Quote terverifikasi hanya di batas babak**, hening dulu lalu quote
  **ditahan 7 dtk** terpisah dari caption (fase `quote-rel`; judul
  babak tetap; `judul_masuk_dtk` opsional menunda judul agar caption
  node terbaca sendiri dulu). Quote/judul babak di transisi non
  `batas_babak` ditolak `muat_config`.
- **Masuk peta paling lambat 1,4 dtk sesudah still penuh**
  (still-fullscreen 0,8 + separuh ke-peta 0,6); config yang melewati
  batas ditolak.
- Tahan napas di shot terakhir blok (bukan engine rel, milik blok)
  hanya sesudah empat pukulan terberat; transisi biasa tanpa tahan
  napas per blok.

Fase: `zoom-out 1,6 → tahan-penuh 0,6 → zoom-in-rel 1,2 → geser-rel
(sisa durasi JN, min 1,4) → [biasa: layang-node 1,5 | pukulan:
jeda-rel 3,0 | batas babak: jeda-rel 3,0 + quote-rel 7,0 atau
tahan-judul 1,5] → zoom-still 2,2 → still-fullscreen 0,8 → ke-peta 1,2`.
Hening/quote/masuk-peta terkunci vonis (tidak bisa ditimpa
`fase_dtk`); zoom-out/tahan-penuh/zoom-in-rel/layang-node/zoom-still
default engine belum divonis, boleh ditimpa `transisi.fase_dtk`
(script Baghdad memakai zoom-still 1,2 sebagai usulan uji).

Riwayat **[DIGANTIKAN 2026-12-23 17:40]**: fase gerak engine (12,8 dtk, sejak 2026-12-23 sore) mengikuti urutan
itu TANPA crossfade dua gambar (vonis 2026-12-21 14:48): zoom-out 1,6
(still blok asal fullscreen menyusut ke kartunya, kamera mundur ke
halaman penuh) → tahan penuh 0,6 → zoom-in rel 1,2 (ke node blok asal)
→ geser menyusuri rel 1,4 (ke node blok tujuan) → jeda rel 3,0 (quote +
judul babak milik transisi, jendela hening) → zoom still 2,2 (kartu
tujuan membesar dari posisinya sampai fullscreen, rel halaman di
atasnya, rel fullscreen muncul) → still fullscreen ber-rel 1,6 →
ke peta 1,2 (push-in still lalu cut bersih ke peta; frame peta tanpa
rel). Durasi selain jeda 3 dtk = default engine, belum divonis. Audio:
render final wajib `audio_transisi` nyata; pink noise hanya pratinjau.
