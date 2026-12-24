# Atlas Chronicle 1204 — Catatan Keputusan & Pertimbangan

Dokumen ini ditulis 2026-12-20 atas perintah Skipper ("Kenapa tidak dilengkapi
sedetail detailnya tentang pertimbangan dll?") supaya agent Muse lain yang
menerima repo ini bisa mengambil **pertimbangan yang sama**, bukan hanya
menjalankan engine. Engine deterministik: render yang sama dari commit yang
sama menghasilkan frame yang sama. Yang tidak deterministik adalah penilaian —
mana cacat yang wajib diperbaiki, mana yang dibiarkan, kapan berhenti, dan
aturan mana milik Skipper vs usulan agent. Itu isi dokumen ini.

Cara membaca: tiap keputusan ditulis sebagai **Keputusan — Alasan/pertimbangan
— Tanggal — Status** (terkunci / terbuka / dibiarkan). Bila alasan tidak
tercatat di sumber, ditulis "alasan tidak tercatat" — jangan mengarang alasan
baru dan jangan memperlakukan tafsir agent sebagai aturan Skipper.

Skipper = pemilik proyek, pemegang vonis akhir. Kowalski = agent utama
(koordinasi, data, verifikasi). Claude Code = pembangun engine awal, kini
review-only. Opus = reviewer naskah/plan. Duet = reviewer peta/skill/repo.

---

## 1. Prinsip vonis Skipper

### 1.1 Mata dan telinga Skipper mengalahkan gate
- Keputusan: vonis mata/telinga Skipper adalah standar akhir; gate PASS,
  audit, dan laporan "OK" agent tidak menutup temuan yang terlihat salah oleh
  Skipper. Sebaliknya, sesuatu yang divonis Skipper oke tidak dibuka lagi oleh
  audit.
- Alasan: terbukti berulang gate lolos tapi mata gagal (lihat §5.1). Skipper
  menilai produk sebagai penonton, gate hanya memeriksa yang sempat diencode.
- Contoh: frame medan B10-03/B20-16 dilaporkan OK, divonis Skipper
  2026-12-18: "Keduanya kosong anjir cuma ada sungai" — vonis itu yang berlaku,
  bukan laporan OK. Prolog divonis "Nice"/"sudah oke secara keseluruhan"
  (2026-12-16/18) — prolog tidak diutak-atik lagi sesudah itu.
- Status: terkunci.

### 1.2 Standar kualitas tunggal
- Keputusan: standar Skipper adalah "aku cukup dengan video yang
  menggairahkan untuk ditonton". Bukan skor checklist, bukan jumlah temuan
  tertutup, bukan durasi.
- Pertimbangan praktisnya: story boleh ditambah asal signifikan + ironi
  terang, bukan demi skor daftar-periksa; durasi bukan target dan boleh naik
  bila napas terasa; perbaikan visual dinilai dari apakah penonton normal
  terganggu, bukan apakah frame beku sempurna.
- Status: terkunci.

### 1.3 Kapan berhenti memperbaiki — stop rule
- Keputusan (Skipper, 2026-12-19 19:21 WIB, "Oke boleh" atas usulan Kowalski
  soal over-engineering): contact sheet v4 adalah putaran perbaikan terakhir
  sebelum render final. Sesudah v4 + review Code, hanya dua kelas yang
  diperbaiki: (a) cacat fakta, (b) cacat yang terlihat saat menonton normal.
  Sisa minor dicatat untuk episode 2, tidak membuka putaran baru.
- Alasan: putaran sheet v1→v4 tiap kali lebih bersih tapi tiap perbaikan
  melahirkan efek samping dan mengejar cacat yang tak terlihat saat menonton;
  yardstick Skipper adalah episode 2 berjalan dalam hitungan hari, bukan
  minggu per video.
- Pengecualian yang Skipper sendiri setujui sesudah stop rule (pola
  pengecualiannya penting): F1+T1 (2026-12-20, terlihat jelas + berulang di
  banyak blok) dan B11-03 (cacat fakta). Label Tibet (N4) secara eksplisit
  **tidak** dikecualikan — dibiarkan (lihat §1.4).
- Status: terkunci untuk pilot; pola pikirnya (berhenti saat cacat tersisa
  tak terlihat penonton normal) berlaku umum.

### 1.4 Tiga kelas temuan, dengan contoh nyata
Klasifikasikan setiap temuan sebelum memutuskan; kelas menentukan tindakan.

1. **Cacat fakta — wajib diperbaiki, kapan pun ditemukan.**
   Contoh: B11-03 (ditemukan Opus 2026-12-20): layar bertanggal c.1187–1189
   "Kaloyan, hostage in Constantinople", tetapi peta memakai snapshot 1205
   sehingga Thrace berwarna Kekaisaran Latin dan Nicaea terpisah, padahal
   saat itu masih Bizantium. Diperbaiki hari yang sama (commit `285d65e`)
   meski render final sedang jalan, karena peta mengklaim hal yang salah.
   Contoh lain: label anakronis (SPAIN→IBERIA, PAPAL STATES→PATRIMONY OF ST
   PETER, MAMLUK DYNASTY→DELHI SULTANATE), wash wilayah salah pemilik.
   Aturan turunannya: pewarnaan peta adalah klaim fakta; label periode yang
   salah zaman adalah cacat fakta, bukan selera.
2. **Terlihat saat menonton normal — diperbaiki bila Skipper menyetujui /
   jelas mengganggu.**
   Contoh: F1 kapitalisasi rail "Alexios Iii'S Camp" (terlihat, berulang
   ±1293–1335 dtk dan akan terulang di blok berikutnya) dan T1 panel still
   B7-13 menutupi titik kontak Mirebeau (subjek cerita tertutup ±8 dtk).
   Keduanya diperbaiki 2026-12-20 (`facc109`) atas pilihan Skipper, dan
   karena panel terdampak di semua Blok 1–11, lingkup render ulang membesar
   — konsekuensi itu diterima, bukan dihindari dengan perbaikan tambal.
3. **Minor — dicatat untuk episode 2, tidak membuka putaran perbaikan.**
   Contoh: ghost transisi kamera ±0,7–0,9 dtk di awal shot (terukur, bukan
   satu frame, tapi dinilai sisa minor); kartu teks B6-15 tanpa panel dan
   mendahului VO ±6,5 dtk; label "TIBET (FRAGMENTED)" bertumpuk tak terbaca
   di Blok 5 — Opus menyebutnya bukan blocker publikasi, Skipper memutuskan
   2026-12-20 19:15 WIB "Biarkan label Tibet apa adanya", tidak render ulang
   Blok 5. Rum belum seragam teal vs abu-biru; frame statis pilihan produksi;
   tag jauh dari pin; tumpukan kecil tag/pasukan.
   Pertimbangan di balik kelas ini: biaya render ulang satu blok ±30 menit
   dan risiko efek samping lebih besar daripada gangguan penontonnya.
- Status: terkunci sebagai kerangka keputusan.

### 1.5 Vonis kualitatif tidak diubah jadi angka
- Keputusan: kata-kata Skipper diteruskan apa adanya ke agent lain; agent
  tidak mengubahnya menjadi angka/gate tanpa diminta. Contoh: BGM/SFX prolog
  "naik sedikit" — Skipper memilih Claude Code menafsirkan sendiri
  (2026-12-16), bukan angka +3 dB usulan Kowalski. Hasilnya divonis "Nice".
- Alasan: angka karangan agent mengeras jadi "aturan" palsu dan kemudian
  diaudit Skipper ("Aturan 16 LUFS itu darimana" — jawabannya: kunci skill
  sendiri, bukan aturan YouTube; −16 LUFS ±0,5 adalah standar internal).
- Status: terkunci.

### 1.6 Angka usulan agent bukan aturan Skipper
- Keputusan: setiap angka/ambang yang diusulkan agent diberi label usulan
  beserta alasan dan distribusi terukurnya; persetujuan dalam paket kompilasi
  tidak mengubahnya jadi aturan Skipper.
- Contoh: ambang fullscreen 6 detik adalah usulan Kowalski; Skipper
  mengauditnya ("Ambangnya 6 detik ini darimana?", "Karena?") dan aturan
  finalnya berubah total menjadi selingan 3–4 dtk (lihat §3.5). Angka
  drift/pan/zoom sinematografi juga usulan Kowalski, dinilai Claude Code,
  bukan Skipper.
- Status: terkunci.

### 1.7 Otonomi dan kapan bertanya
- Keputusan: di dalam tugas terbatas, agent bekerja sampai ada hasil baru
  lalu melapor. Fakta yang sudah ada diterapkan langsung ("Jangan tanya
  terus. Sesuaikan rekomendasi"). Pertimbangan teknis diputuskan sendiri dan
  pertanyaan vonis dikompilasi jadi satu daftar untuk Skipper. Yang naik ke
  Skipper hanya: uang, publikasi, mata/telinga Skipper, hapus file/branch,
  push main, ubah aturan Skipper, konflik tak terselesaikan.
- Satu versi final lebih disukai daripada tahapan ("langsung final version
  aja gausah tahapan tahapan"), kecuali checkpoint yang Skipper sendiri
  tetapkan (render separuh dulu, contact sheet sebelum render, dsb).
- Status: terkunci.

---

## 2. Keputusan format dan konsep

### 2.1 Subjek adalah kondisi dunia, bukan Konstantinopel
- Keputusan (koreksi Skipper 2026-12-13): subjek episode adalah kondisi/
  kekacauan dunia pada potongan linimasa 1198–1215; penonton membayangkan
  hidup se-chaos itu (inspirasi CK3/EU4). Konstantinopel hanya penanda
  waktu, bukan pusat dan bukan klimaks. Penekanan dunia wajib tampil di
  narasi, bukan hanya kemasan/judul.
- Alasan: format seri adalah "dunia pada tahun X", satu kota hanya jangkar
  tahun; menjadikan Konstantinopel pusat mengubah seri jadi dokumenter
  peristiwa tunggal.
- Judul terkunci: "The World When Constantinople First Fell (1198–1215)";
  angka 1204 wajib besar di thumbnail (thumbnail ep1 v3 tanpa "First" (menggantikan E v7, 2026-12-21)).
- Status: terkunci.

### 2.2 Struktur arc
- Keputusan: 12 family utuh siapa–kenapa–efek; arc terkait adalah tulang,
  kilasan tak terkait dosis kecil; hidup orang biasa wajib ada; mekanisme
  "berita menyebar" ditolak sebagai penghubung. Empat babak tahun:
  1198–1203 / 1204–1206 / 1207–1211 / 1212–1215 (Blok 1–7 / 8–14 / 15–18 /
  19–21); di dalam babak, family sekali jalan utuh, label tahun peta menjaga
  orientasi. Range tahun per arc boleh melebar/menyempit (prinsip arc
  Skipper 2026-12-12); tiap arc dilihat utuh, ada problem dan
  penyelesaiannya.
- Signifikansi: story masuk bila mengubah keputusan, takhta, family lain,
  atau hidup orang banyak ("mengubah hidup orang banyak itu tetep penting"),
  plus ironi yang terang. Warna lokal saja tidak cukup.
- Ayyubid–Mesir tidak boleh dicopot; Kaloyan/Albigensian/Khwarezm/Georgia
  masuk/diperdalam (keputusan 2026-12-13 malam).
- Status: terkunci.

### 2.3 Naskah terkunci dan tata bahasanya
- Keputusan: naskah prolog + Blok 1–21 terkunci di v3.19.11 (347 baris VO).
  Kata terkunci tidak diubah tanpa izin Skipper; izin 2026-12-15 untuk
  perbaikan Opus prolog–Blok 10 sudah diterapkan dan tidak menggeneralisasi
  ke perubahan berikutnya. Memperbaiki satu baris tidak membuka baris
  tetangga yang sudah disetujui.
- Pola bahasa Skipper (dianalisa Opus, tertulis di script-forge): jembatan
  arc lama → siapa → taruhan → pemicu manusiawi → keputusan → peristiwa →
  akibat → ironi. Mulai dari kekacauan/ironi, bukan tanggal/definisi; orang
  sebelum wilayah; baris pendek tanpa hiasan; nama/julukan sebagai pukulan
  penutup.
- Anti-ambiguitas (Skipper menolak keras): setiap aktor/armada/pasukan
  disebut eksplisit — armada apa, dari mana, membawa siapa; casus belli wajib
  pemicu + validasi; kata "peace" hanya sesudah perang sebelumnya
  diceritakan; alasan pasca-damai tidak boleh jadi alasan perang pra-damai;
  akhir blok cukup detail, bukan satu kalimat ringkasan.
- Tahun lisan di luar range judul dibuang diganti konektor relatif; penanda
  [TAHUN: …] tampil di subtitle/timeline, tidak dibaca VO.
- Hedge fakta tidak boleh dilonggarkan, mis. B11-03 "somehow he got free"
  (lepasnya Kaloyan = tradisi), sebab mati Kaloyan "it was said" wajib
  (pembunuhan = tradisi, Akropolites: pleurisy), B8-16 utang kapal lama
  sudah lunas 1203 (Clari) sehingga kalimatnya "a new bill".
- G0: naskah/VO tidak dieksekusi sebelum Skipper menyetujui daftar event.
- Status: terkunci. Uji lafal VO 347 baris belum dilakukan (terbuka, §6).

### 2.4 Durasi dan urutan seri
- Keputusan: durasi mengikuti napas/detail (±59,2 mnt hasil akhir), bukan
  target. Target terbit awal 22 Des 2026 bisa mundur demi konsistensi
  (Skipper 2026-12-18: "Bisa mundur", konsistensi peta P2 versi minimal).
- Video ke-2 = 1258 Baghdad; urutan 1258→1212→1241→1368, cadangan
  1291/1066, buang 1236/1300, 1215 perlu keputusan Skipper, usulan pengganti
  1219. Naskah 1258 dikunci sesudah retensi pilot terbaca. **[DIGANTIKAN 2026-12-21 14:39 WIB: Skipper memerintahkan buat Baghdad sekarang tanpa menunggu retensi pilot; kunci naskah tetap vonis Skipper, lihat §10.]** Engine dibangun
  penuh sesudah video ke-1; fitur dibekukan selama episode pertama.
- Status: terkunci (urutan), terbuka (1215 vs 1219).

### 2.5 Pohon produksi, judul, thumbnail (definisi Skipper 2026-12-21)
- Keputusan: struktur episode = **Episode → Babak → Blok → Shot →
  Baris VO**. Babak = pengelompokan rentang tahun (ep1 4 babak
  1198–1203/1204–1206/1207–1211/1212–1215; ep2 4 babak
  1251–57/1258–59/1260–61/1262–64), struktur naskah **tanpa
  tulisan/kartu babak di layar** — catatan lama tirai babak digantikan
  definisi ini; penanda penonton = selingan fullscreen pembuka blok +
  rail timeline tahun. Blok = satu arc ±1–5 mnt (ep1 21, ep2 24);
  shot = satu tampilan ±10 dtk (ep1 347); satu baris VO per shot.
- Judul berpola "The World When <peristiwa penanda> Fell (<range>)";
  peristiwa penanda waktu bukan pusat; range titik balik bertanggal
  pasti → resolusi arc tulang. Terkunci: ep1 "The World When
  Constantinople First Fell (1198–1215)", ep2 "The World When Baghdad
  Fell (1251–1264)".
- Thumbnail: tahun peristiwa besar dominan terbaca ukuran kecil (ep1
  1204 besar emas, ep2 1258 besar), kota/peristiwa terbakar satu fokus,
  tanpa teks kecil berdesakan; dikunci per episode sebelum upload,
  vonis mata Skipper.
- Fullscreen = selingan singkat di dalam shot, bukan fase (ep1: 37
  selingan 3–4 dtk = 21 antarblok + 16 shot ≥12 dtk statis; ep2+
  war beraksi maks 3 dtk, §3.5). Panel still semua mode, syarat aksi
  cerita hanya war.
- Tulisan singkat/quote selingan pembuka (aturan baru Skipper
  2026-12-21 11:07 WIB, ep2+): selingan fullscreen pembuka blok —
  termasuk blok pertama tiap babak — disertai tulisan singkat nama
  peristiwa + tahun, atau quote singkat mengenai peristiwa itu bila
  terverifikasi sumbernya (quote tidak dikarang, atribusi wajib, cek
  masa berlaku); tidak menutupi subjek utama still, terbaca
  1280×720, Alegreya layout v6.5, tampil mengikuti selingan 3–4 dtk
  (war beraksi maks 3 dtk). Babak tetap tanpa kartu tersendiri —
  tulisan menempel pada selingan pembuka, bukan shot baru. Ep1 apa
  adanya tanpa tulisan ini, tidak render ulang. Field `teks_selingan`
  wajib ep2+; gate + renderer `teks_selingan` sudah ada 2026-12-21
  (lane A, uji 33/33).
- Jeda napas antarblok (aturan baru Skipper 2026-12-21 14:07 WIB,
  ep2+): "aku ingin ada aturan jeda napas. Jadi ketika full screen
  muncul. Kita ingin ada summary dari tiap block dan transisi ke blok
  selanjutnya. Jadi ada hening begitu". Selingan fullscreen batas
  blok = jeda napas: `teks_selingan` diarahkan summary blok
  sebelumnya + transisi ke blok berikutnya, VO hening sejenak, BGM
  boleh mereda. Durasi TERKUNCI 2026-12-22: hening 3 dtk
  (Skipper 13:28 WIB memilih A klip uji 2 JN4 Blok 4→5, B 5 dtk
  ditolak; klip tanpa VO/BGM = vonis takaran visual, dikonfirmasi
  lagi saat VO/BGM ada; urutan pass B belum divonis; menyimpang
  wajib `alasan_jeda_napas`). Field
  `jeda_napas_dtk`; preflight ep2+ memperingatkan batas blok tanpa
  jeda napas. Bukan kartu babak tersendiri. Ep1 apa adanya.
  Koreksi Skipper 14:42 WIB: "Ringkasan blok atau babak ini nanti
  di script dan boice overnya loh" — ringkasan ditulis di naskah
  dan diucapkan VO sebagai baris tersendiri di batas blok/babak,
  bukan hanya teks selingan; teks layar tetap quote+judul babak.
  Urutan klip uji 2 pass A saat itu (ringkasan VO sebelum hening
  3 dtk) DIGANTIKAN 2026-12-23 11:48 WIB (vonis Skipper "Ikuti
  saran opus", aturan uji Blok 4): hening 3 dtk dulu, baru kartu
  judul + ringkasan VO — kemudian [DIGANTIKAN 2026-12-23 17:40]
  (seksi "Vonis kenikmatan menonton" di bawah). Rinci
  satu rumah: story-and-shots §"Aturan still episode 2+".
- Pembeda selingan jeda napas (aturan baru Skipper 2026-12-21
  14:41 WIB, ep2+): "Beda full screen antar babak, antar blok
  dibandingkan dengan full screen atau still lain adalah adanya
  quote dan judul babak". Selingan fullscreen antar-babak/
  antar-blok (jeda napas) tampil dengan quote terverifikasi +
  judul babak menempel di selingan yang sama bersama
  summary+transisi — mengoreksi "tanpa judul babak di layar"
  khusus selingan jeda napas ep2+, tetap bukan kartu babak
  terpisah. Fullscreen lain (war aksi, statis panjang) tanpa
  quote+judul babak. Tanpa quote layak: summary+transisi saja +
  alasan tercatat. Field `quote`/`sumber_quote`/`judul_babak`;
  preflight ep2+ memperingatkan jeda napas tanpa quote/judul
  babak, quote tanpa sumber ERROR. Ep1 apa adanya.
- Satu kebenaran rinci: story-and-shots §"Pohon produksi, judul,
  thumbnail" + §"Aturan still episode 2+"; map-timeline merujuk.
- Status: terkunci.


---

## 3. Keputusan visual dan pertimbangannya

### 3.1 Layout v6.5
- Keputusan: timeline kanan penuh, rel 160 px, border sepia radius 10, font
  Alegreya/Alegreya Sans, latar gelap teks krem, subtitle hitam tepi-ke-tepi
  2 baris, legenda di rail kanan di bawah daftar timeline, kompas dipakai.
  Panel still 560×315 posisi dinamis per shot. Font label nama tempat
  terkunci 14,625 px @1280.
- Alasan sebagian tidak tercatat; yang tercatat: legenda dipindah Skipper
  dari kanan atas ke bawah timeline lalu ke rail kanan (2026-12-15/16);
  still yang menutupi sebagian besar peta dinilai buruk oleh Skipper
  (2026-12-15) — panel adalah pendamping peta, bukan penggantinya.
- Status: terkunci. Satu gaya, empat skala zoom: world, region ≥1500 km,
  tactical 150–1499 km, war <150 km.

### 3.2 Peta terkunci — identitasnya, bukan namanya
- Keputusan: referensi terkunci adalah region + tactical
  `review-image/map-regen-1204-v17/`, war
  `review-image/map-regen-1204-v18-hybrid/`, world v4 tanpa DEM (di branch
  aktif sejak 2026-12-21, disalin dari `claude/map-collage-events`). Set lama
  bernama "referensi-terkunci" kini diarsip di
  `arsip/docs/review-image/referensi-v12-ditolak/`
  (region Blok 1 v3 / Seine / Gaillard) **bukan** yang terkunci — Skipper
  menolaknya 2026-12-16 ("Bukan ini").
- Pertimbangan: folder bernama terkunci bukan bukti kunci. Agent wajib
  membuka kandidat gambar dan mencocokkan ciri yang Skipper sebut sebelum
  mengklaim itu referensi yang benar (lihat §5.4).
- Base DEM region/tactical/war hanya Terrarium; world v4 tidak diotak-atik
  (Skipper: world biarkan; region disukai pewarnaannya tapi terrain kurang
  tajam; tactical awal tidak disukai sama sekali; war disukai teksturnya —
  vonis 2026-12-15 yang mengarahkan v17/v18).
- Status: terkunci.

### 3.3 Wash dan warna
- Keputusan: wash region 0,20/0,55; hanya wilayah yang sedang dibahas
  menyala penuh sampai jendelanya selesai; sebutan sambil lalu cukup label +
  border. Warna adalah penjelas border, bukan legenda — penonton membaca
  "wilayah ini milik siapa" dari warna+batas, bukan menghafal legenda warna.
  Wash abu hanya untuk realm yang sudah jatuh, plus kartu penanda "Grey =
  fallen realms". Warna tetap per entitas di semua blok (konsistensi antar
  blok adalah klaim fakta: Rum yang berubah teal↔abu-biru antar blok adalah
  cacat, dicatat minor karena sebagian besar sudah beres). Hatch hanya untuk
  wilayah sengketa; vassal warna sama opacity lebih rendah. Wash Prancis =
  tanah raja Philip; wash Inggris = tanah John (bukan negara modern).
  Subjek ber-wash wajib mask + warna + label; tanpa mask = gagal.
- Border peta dasar hilang, muncul hanya untuk polity event aktif + tetangga
  langsungnya. Label dinamis tidak menutupi lokasi; warna label = wash
  wilayah yang disebut. Legenda hanya simbol yang sedang dipakai, maks
  3 baris, muncul saat simbol pertama kali dipakai; legenda tanpa simbol
  tampil dilarang; teks legenda tanpa istilah data sheet (mis. "debt").
- Status: terkunci. Penanda wash abu dan keseragaman Rum: vonis mata
  terbuka/minor (§6).

### 3.4 Zoom ekonomis
- Keputusan: zoom hanya saat pindah arc/area jauh; Skipper terganggu zoom
  in/out terlalu sering. Transisi antar-level: pan ke titik tengah event
  berikut, baru zoom berjangkar di situ. Peta dunia borderless dengan
  settle-zoom 3,5% (frame statis total terasa mati; settle-zoom vonis mata
  masih terbuka).
- Angka target konsultasi Opus (tujuan ≥0,30 lebar frame, 1,0–1,5
  zoom/mnt) adalah usulan, bukan aturan Skipper (§1.6).
- Status: terkunci (prinsip), terbuka (angka).

### 3.5 Still: panel vs selingan fullscreen
- Keputusan final (koreksi Skipper 2026-12-18 malam): fullscreen still adalah
  **selingan singkat 3–4 detik di dalam shot**, lalu kembali ke peta — bukan
  fase fullscreen 6–10 dtk. Skipper mengoreksi klasifikasi agent: "Lah? Kan
  aku bilangnya selingan". Syarat selingan episode 1 hanya dua:
  (1) perpindahan antarblok (21 shot pembuka blok), (2) shot ≥12 dtk
  tanpa perpindahan pasukan/lokasi (16 shot). Total 37 selingan —
  angka itu hitungan episode 1 (21+16), bukan plafon episode 2.
  Subtitle + rail tetap tampil.
- Alasan: peta adalah subjek visual seri ini; still memberi napas/wajah
  manusia tanpa mencuri cerita dari peta. Ambang 12 dtk diturunkan dari
  distribusi terukur durasi shot (mean 9,7, median 9,5, kuartil atas 11,5
  dtk) — dicatat sebagai penurunan agent yang disetujui, bukan angka sakral.
- Panel still selama war map: boleh tampil dan berganti mengikuti aksi,
  hanya untuk aksi yang membuat cerita tergambarkan (tembok jebol, kota
  jatuh, pemimpin tewas/tertangkap, pasukan kabur, perjanjian/menyerah);
  gerak rutin tanpa still; pertempuran yang sedang berlangsung tidak
  di-fullscreen, hanya akibat sesudah kontak (episode 1: tidak ada
  selingan war sama sekali; pelonggaran episode 2 di bawah). Panel tidak boleh menutupi pasukan/panah/titik kontak —
  diperkeras 2026-12-20 (T1): panel menghindari subjek keras (pin, titik
  kontak, panah), ditegakkan gate STILL-HARD. Panel menyusut bila perlu,
  tidak pernah ke tengah menutupi subjek.
- Pelonggaran episode 2 (vonis eksplisit Skipper 2026-12-21,
  melonggarkan aturan terkunci 2026-12-18): sebagian shot war beraksi
  cerita boleh selingan fullscreen **maks 3 dtk sesudah kontak
  selesai** (tembok jebol, kota jatuh, pemimpin tewas/tertangkap,
  pasukan kabur, perjanjian/menyerah); selingan tidak menutupi kontak
  yang sedang berlangsung, pasukan, atau panah. Selingan war episode 2
  **menambah** di atas pola antarblok + shot statis, jadi totalnya
  bukan 37 dan bukan kuota baru — jumlahnya mengikuti aksi cerita
  yang memang ada. Episode 1 apa adanya, tidak ada render ulang still
  episode 1 (Skipper 2026-12-21 10:35 WIB).
- Panel terikat kata kunci VO (episode 2): panel tiba saat
  benda/tempat/tokohnya disebut, jeda ≤1 dtk dari kata kunci VO,
  peringatan bila lewat — bukan angka tetap menunggu ±2,4 dtk sesudah
  shot mulai. Implementasi engine sudah ada 2026-12-21 (lane A):
  `panel_kata_kunci`/`panel_start_dtk`/`panel_kata_kunci_dtk` di
  data-shot, lag kata kunci >1 dtk ERROR ep2+, belum terikat
  peringatan; nama field satu rumah di skill atlas-chronicle-engine.
- Vonis Skipper 2026-12-21 13:40 WIB: "untuk still, ketika bukan
  full screen still, menurutku masih kurang banyak stillnya" — panel
  still episode 1 terasa kurang banyak; episode 2+ panel harus lebih
  banyak dari episode 1. Episode 1 apa adanya, tidak render ulang.
- Patokan ep1 dan ambang diagnosis ep2+ (frekuensi panel, %layar
  panel+selingan, jeda antar-panel, per blok, variasi tempat) **satu
  rumah di story-and-shots §"Aturan still episode 2+"** — dokumen ini
  tidak mencetak ulang angka targetnya. Di sana denominator patokan
  dijelaskan (155 panel dari 335 shot Blok 1–21; total episode 347
  termasuk 12 prolog) dan %layar dibedakan panel saja vs
  panel+selingan. Angka diagnosis adalah usulan Kowalski menunggu
  vonis mata contact sheet ep2, bukan aturan Skipper dan bukan
  gerbang angka/kuota; lint jeda antar-panel sudah ditegakkan gate
  ep2+ (lane A).
- Hibrida still/keymap per mode (Skipper 2026-12-21 14:40 WIB,
  "Oke. Bisa dicoba dimasukan ke aturan baru", sesudah konsultasi
  Opus): bukan balik penuh — peta tampil saat peta bekerja, still
  saat cerita tentang manusia; region still-dominan/peta keymap,
  world peta-dominan, tactical seimbang, war jangan dibalik;
  panel diperbesar diuji 960×540/1152×648 di 1080p. Angka %layar
  per mode satu rumah di story-and-shots §"Aturan still episode
  2+" sebagai target uji contact sheet Baghdad (usulan
  Opus/Kowalski disetujui dicoba, bukan gerbang FAIL); batas
  identitas still >±60%/episode atau >90 dtk tanpa peta =
  peringatan diagnosis. Rail di atas still fullscreen **belum
  diputuskan Skipper — terbuka**.
- Status: terkunci; pelonggaran + diagnosis episode 2 di atas vonis
  Skipper 2026-12-21.

### 3.6 Shield: negara atau pasukan, tidak ada opsi ketiga
- Keputusan (Skipper 2026-12-18): shield sah hanya dua — **negara** (di ibu
  kota saja) atau **pasukan** (mengikuti posisi pasukan; boleh bila kalimat
  menunjukkan serangan/perang, kata "pasukan" harfiah tidak wajib). Shield
  tokoh bernama tanpa aksi perang, tanpa pasukan, dan tidak melambangkan
  negara adalah tidak sah dan dicabut. Tidak ada pemetaan tokoh→negara untuk
  menyelamatkan shield.
- Hasil penerapan: 378 shield → 297 dicabut, 18 negara di ibu kota, 63
  pasukan. Shield Innocent III dicabut (tokoh, bukan negara/pasukan dalam
  konteksnya).
- Alasan: shield di peta dibaca penonton sebagai "kekuatan ini ada di sini";
  shield tokoh yang melayang mengklaim kehadiran yang tidak diceritakan.
- Status: terkunci, ditegakkan gate.

### 3.7 Landscape selalu ada; pohon per skala
- Keputusan (Skipper 2026-12-18, mengoreksi relay yang terbalik): "Landscape
  tetap harus ada. Apapun yang terjadi. Apalagi ketika itu mempengaruhi
  cerita." Semua war map punya landscape; fitur cerita paling jelas, fitur
  lain latar tenang; hutan tidak boleh dari tutupan lahan modern; fitur yang
  belum pasti dibuang, bukan ditandai "(?)" — hutan Adrianople, hutan
  Bouvines, garis jembatan Gaillard dibuang karena belum pasti.
- Pohon (Skipper 2026-12-19): tactical pohon dihapus, gunung tetap; war ada
  pohon + gunung; region gunung saja.
- Pelajaran vonis: frame B10-03/B20-16 gagal karena hanya sungai yang
  terlihat. Sebelum menunjukkan frame medan, cek fitur ceritanya benar-benar
  terlihat (hutan, rawa, tebing, jalan, jembatan), bukan hanya sungai.
  War B8 yang pucat masih menunggu vonis mata Skipper.
- Status: terkunci; vonis frame hasil perbaikan terbuka (§6).

### 3.8 Still: gaya, tokoh, non-grafis, cek masa
- Keputusan: gaya Delacroix asli + AI ala Delacroix; gambar generatif boleh
  bila tidak ada asli; footage tidak wajib. Tokoh bernama dari
  belakang/jauh/siluet, wajah tidak terlihat; figurant anonim boleh
  menghadap kamera (koreksi Skipper 2026-12-11). Ketidakkonsistenan karakter
  antar still diterima **hanya untuk pilot ini** — jangan digeneralisasi.
  Generate tanpa API (Nano Banana + Muse); bila tidak yakin, generate ulang
  (perintah Skipper 2026-12-18), bukan dipertahankan.
- Non-grafis: tanpa darah, mayat eksplisit, kepala terpenggal; tunjukkan
  akibat, bukan luka (audit monetisasi 2026-12-17). Still B7-01 melanggar
  (darah terlihat), diganti varian mayat tertutup; vonis Skipper atas
  penggantinya masih terbuka. B8-15 v2 (menara tipis mirip minaret)
  diterima Skipper apa adanya 2026-12-15 — jangan generate ulang.
- Cek masa/anti-anakronisme (aturan Skipper 2026-12-08): tiap brief/prompt
  menyebut tahun + wilayah, melarang benda/pakaian/material/teknologi yang
  lebih muda; still anakronis = FAIL. Potret asli yang anakronis hanya boleh
  dengan label tanggal. Aturan tertulis di story-and-shots,
  review-kontinuitas, video-qa.
- Badge AI kecil/samar; ukuran akhir vonis mata Skipper (belum tercatat atas
  render final). Saat upload: label Altered/synthetic + atribusi + Unlisted
  dulu. Lisensi credit diputuskan Skipper aman; manifest 18 aset jelas,
  gate credits --final PASS.
- Status: terkunci; badge + B7-01 terbuka.

### 3.9 Simbol dan pin
- Keputusan: simbol kapal Venice opsi H pilihan Skipper (2026-12-18): nave
  latina dua layar segitiga, siluet hitam, hanya di atas air dengan gate.
  Simbol geometris datar, bintang emas ibu kota, jangkar pelabuhan, ✕ titik
  kontak, shield heraldik datar, label kertas sobek. Data sheet perang model
  kertas sobek, maks satu per pertempuran, korban hanya sesudah kontak bila
  naskah menyebut, hilang saat ✕ kontak; Adrianople/Bouvines tanpa angka
  pasukan di naskah ditampilkan "—", bukan angka karangan. Claude Code yang
  menilai data sheet, bukan Skipper.
- Pin/rute perkiraan historis diterima Skipper (2026-12-16) selama VO/caption
  tidak mengklaim titik/jalur persis; posisi pasukan skematis ditandai
  `schematic: true`. 22 shot perang ditetapkan ulang ke skala war sebenarnya
  (18–51 km) — shot "perang" di skala ratusan km adalah cacat, bukan gaya.
- Status: terkunci.

### 3.10 Kapitalisasi rail (F1) dan tahun kilas balik (B11-03)
- F1: nama di rail tidak boleh di-title-case membabi buta — angka Romawi dan
  possessive dijaga ("Alexios III's Camp", bukan "Alexios Iii'S Camp").
  Diperbaiki di engine (`facc109`), bukan ditambal per blok.
- B11-03: shot kilas balik/flash-forward wajib `year_dec` sendiri; snapshot
  blok tidak boleh dipakai untuk tahun lain. Gate `snapshot_pin` diperkeras:
  caption/VO kilas balik eksplisit ("years before") tanpa `year_dec` =
  ERROR. Shot yang tahunnya menyimpang dari snapshot karena aproksimasi
  snapshot yang disengaja (mis. Georgia 1184–1199 vs snapshot 1202) adalah
  warn, bukan diam-diam lolos. Tahun yang dipakai titik tengah rentang
  (1188.0 untuk c.1187–1189) — jangan mengarang presisi.
- Status: terkunci, ditegakkan gate.

### 3.11 Audio
- Keputusan: −16 LUFS ±0,5, true peak ≤−1,0 — kunci skill sendiri (total
  narator+BGM+SFX), **bukan** aturan YouTube; sebutkan sumber angka ini
  setiap kali ditanya. Subtitle wajib, maks 2 baris. VO terpisah dari
  gambar; pakai-ulang VO stok lama hanya bila teks sama persis.
- Status: terkunci; vonis telinga BGM/SFX dan lafal terbuka (§6).


---

## 4. Keputusan produksi dan proses

### 4.1 Resolusi: tes 960×540, final ep1 1280×720, final ep2+ 1920×1080
- Keputusan (Skipper 2026-12-19): fase tes/QC sebelum layak produk memakai
  960×540; 640×360 ditolak karena label tak terbaca. Resolusi penuh
  1280×720 hanya untuk render layak produk/final atau cek detail terakhir
  (label kecil, badge AI). Klarifikasi Skipper 2026-12-20: render separuh
  960×540 itu "buat test", bukan final — render 960 yang sedang jalan
  dihentikan dan diganti 1280×720 dengan semua perbaikan.
- Alasan: render engine menggambar tiap frame dari nol (±10× durasi video);
  resolusi tes menghemat jam tanpa kehilangan keterbacaan label.
- Audit monetisasi tidak membahas resolusi — jangan mengutipnya untuk itu.
- Episode 2+ (Skipper 2026-12-21 14:18 WIB): vonis atas episode 1
  "720p kurang tajam"; atas usulan render final 1080p episode 2 ia
  menjawab "Oke boleh kunci". Jadi final/produk episode 2+ =
  1920×1080, tes/QC awal tetap 960×540, episode 1 tetap 1280×720
  apa adanya tanpa render ulang. Antrean engine sebelum render ep2:
  skala layout 1280×720→1920×1080 (rail, panel, font, subtitle),
  uji contact sheet 1080 sebelum render penuh, perkiraan waktu
  render diukur dari satu blok tes. Rumah aturan: assembly-and-delivery.
- Status: terkunci.

### 4.2 Contact sheet sebelum render
- Keputusan: perbaikan yang menuju video dites dengan contact sheet dulu
  sebelum render video (Skipper 2026-12-18: "Kerjakan contact sheet dulu").
  Frame QC = satu frame tiap 6 detik untuk seluruh episode, bukan grid per
  blok (Skipper menilai dari frame per 6 detik, 599–603 frame). Sel sheet
  ukuran penuh 960×540 dua kolom supaya label kecil terbaca (v4 diperbesar
  atas perintah Skipper).
- Sheet harus benar-benar sampai ke Skipper sebagai file, berlabel apa itu
  dan vonis apa yang diminta — sheet yang hanya ada di mesin agent atau
  laporan "siap direview" tanpa file adalah kegagalan pengiriman (§5.2).
- Keterbatasan yang diakui: sampling 6 detik menyembunyikan durasi cacat
  (ghost ternyata ±0,8 dtk, bukan 1 frame) — klaim durasi harus diukur dari
  video/frame berurutan, bukan dari sheet.
- Status: terkunci.

### 4.3 Perbaikan masuk engine + skill + checklist, bukan hanya gambar
- Keputusan (Skipper, ditegaskan berulang, terakhir diaudit 2026-12-19
  18:07: "Beberapa perbaikan ini kamu ga cuma produknya kan?"): setiap
  revisi produksi disertai perbaikan engine/data terkait + skill terkait +
  checklist pada saat yang sama. Keputusan format/konsep/produksi besar
  dipropagasi ke skill saat itu juga, tidak menunggu terbit. Pelonggaran
  sementara (2026-12-12): aturan kecil per revisi cukup dicatat dulu sampai
  pilot terbit, ditempel ke skill bila berulang di ≥2 segmen — pelonggaran
  ini tidak berlaku untuk keputusan besar.
- Bukti yang dilaporkan ke Skipper: skill dan checklist mana yang berubah,
  bukan hanya jaminan. Aturan yang berulang dari review (fade-in mulai
  alpha 0; nama subjek event tidak boleh dihapus dedup tabrakan; semantik
  wash abu) ditempel permanen ke skill.
- Checklist dicentang hanya dengan bukti frame bila buktinya adalah gambar.
  Daftar temuan lengkap adalah checklist-nya; ringkasan yang memampatkan
  ratusan temuan jadi belasan baris pernah ditolak Skipper.
- Status: terkunci.

### 4.4 Siapa mengerjakan apa
- Opus: menulis/me-review naskah dalam tata bahasa Skipper; apa pun yang
  Kowalski tulis sendiri juga minta review Opus. **Perbaikan dikerjakan
  Sonnet saja, bukan Opus** (Skipper 2026-12-18: "Jangan opus") — Opus
  hanya acuan/review, kecuali Skipper sendiri memerintahkan review Opus
  (seperti review video separuh 2026-12-20).
- Claude Code: membangun engine sampai serah terima 2026-12-18 22:03 WIB;
  sesudahnya Kowalski/Muse mengerjakan engine sendiri dan Code hanya
  me-review atas permintaan Skipper ("Bukan minta lanjut / Tapi minta
  review"). Jangan diam-diam menghidupkan Code sebagai pembangun lagi.
- Duet: review peta/skill/repo; aturan Skipper menang atas saran reviewer,
  sisanya diterapkan ke skill.
- Kowalski: koordinasi, mengisi data, relay brief/hash, verifikasi sendiri
  (QA, piksel, loudness) — laporkan gagal sebagai gagal.
- Koordinasi Muse–Code langsung (bukan lewat Duet): serah terima berisi hash
  + apa yang harus dilakukan penerima; satu file satu pemilik; masalah
  teknis diputuskan berdua, opsi setara pilih yang lebih sederhana; yang
  naik ke Skipper hanya hapus file/branch, push main, ubah aturan Skipper,
  keluarkan uang, konflik tak terselesaikan. Tiap langkah branch terpisah,
  fetch+rebase sebelum push, tandai yang belum dites.
- Status: terkunci.

### 4.5 Repo, branch, dan publikasi
- Repo `atlas-chronicle` (bekas `redoctrine-video-skills`) **publik**: mp4 episode yang belum rilis
  tidak boleh di-push ke sana (itu sama dengan publikasi). Skipper mengunduh
  video sendiri dari Muse ke PC-nya. Agent menulis nama file/ukuran/
  sha256/durasi/jalur unduh di chat.
- Repo tepat 3 branch di remote (main, muse-engine-lanjut-20261218,
  claude/map-collage-events) [DIGANTIKAN 2026-12-23: tepat 1 branch
  `main`, vonis Skipper]; 22 tag total (21 arsip + engine-prolog-v1)
  dipertahankan sampai pilot
  terbit; Skipper: "pertahankan yang masih dibutuhkan". Branch = garis kerja
  bergerak, tag = penanda pemulihan tetap. Merge ke main adalah keputusan
  Skipper. Penghapusan branch/file hanya atas persetujuan eksplisit per
  kelas sesudah audit — backup saja tidak mengizinkan menghapus aslinya.
  Keadaan kini (2026-12-21): paket produksi/rar sudah keluar dari
  repo (salinan aman terverifikasi di backup; riwayat git masih
  memuatnya, tulis ulang riwayat hanya sesudah pilot terbit atas
  perintah Skipper); zip Cliopatria tetap di repo sebagai sumber
  wash aktif.
- Publikasi hanya atas perintah eksplisit Skipper. Paket upload ditunda
  ("Nanti saja, fokus engine dan vonis Blok 1 dulu") — jangan ditawarkan lagi
  sampai Skipper membukanya.
- Status: terkunci.

### 4.6 Render: paralelisme dan kegagalan
- Render 2 blok paralel terbukti jalan di 960×540 atas pilihan Skipper;
  di 1280×720 dua lane OOM (RAM 8 GB, exit 137) dan bahkan serial satu blok
  bisa OOM — praktik kini serial dengan cache dipertahankan dan retry.
  Blok yang sudah selesai terverifikasi tidak dirender ulang sesudah restart
  mesin; blok parsial dibuang dan dirender ulang.
- Progres dilaporkan per blok dari status live (file status + proses), bukan
  dari keberadaan koordinator/spawn. Estimasi waktu disebut perkiraan kasar
  dari laju terukur, bukan janji.
- Perakit episode penuh milik Code (`4b1a6b5`); perakit Muse (`cf938d0`)
  tidak dipakai. QA rakit: durasi per blok vs shot plan, ffprobe, loudness
  terukur, cek frame hitam di semua sambungan, sha256.
- Status: terkunci sebagai praktik; angka laju berubah per mesin.

### 4.7 Verifikasi sebelum klaim
- Klaim "sudah jalan/selesai/terkirim" wajib bukti yang bisa dicek: file ada
  di disk dengan ukuran, proses hidup, hash di remote, lampiran benar-benar
  menempel. Spawn id sesi bukan bukti sesi berjalan (§5.2).
- Temuan reviewer diverifikasi di frame penuh sebelum diperbaiki; yang
  ternyata bukan cacat dicatat dengan buktinya, tidak diubah.
- Status: terkunci.

---

## 5. Kesalahan yang pernah terjadi — peringatan untuk agent baru

### 5.1 Gate PASS, mata gagal
Berulang: label gate 48/48 dengan fade dan label hilang; tag FUSTAT di
Tiberias 6,9 dtk; frame medan "OK" yang kosong; sheet v2 "bersih" menurut
scan tapi review menemukan panel kosong prolog + ghost; v4 diklaim ghost
beres tapi ghost transisi kamera masih ada. Pelajaran: PASS hanya berarti
yang diencode lolos. Sebelum menyatakan bersih, lakukan uji klaim terhadap
yang akan dilihat mata Skipper: buka frame penuh, cek fitur cerita terlihat,
cek subjek tidak tertutup, cek label terbaca. Scan otomatis punya batas
yang harus disebut (mis. scan panel kosong hanya menangkap panel krem besar
datar pada frame tersampling).

### 5.2 Klaim siap sebelum file di tangan Skipper
Contact sheet disebut siap padahal hanya ada di PC Code ("Ya mana
filemya??"); review Code diklaim "sudah saya jalankan" dari spawn id padahal
sesinya tidak ada — harus dikoreksi jujur dan minta maaf. Pelajaran:
tunjukkan artefaknya di pesan yang sama, berlabel, dengan manifest
(ukuran/jumlah/sha256); bila lampiran gagal, pimpin laporan dengan kegagalan
dan path cadangan persisnya, bukan kata "terkirim". Verifikasi sesi agent
lain lewat daftar sesi + log + file laporan di disk.

### 5.3 Aturan terbalik saat relay
Aturan landscape pernah diteruskan terbalik (landscape hanya bila
mempengaruhi cerita); Skipper mengoreksi: landscape selalu ada, apapun yang
terjadi. Pelajaran: cek aturan relay terhadap kata-kata Skipper sendiri,
terutama bila tafsirnya mempersempit sesuatu yang ia buat mutlak. Hal yang
sama untuk vonis kualitatif: teruskan kata-katanya, jangan dipin jadi angka
(§1.5).

### 5.4 Referensi terkunci ditebak dari nama file
2026-12-15/16 agent berulang menunjukkan kandidat peta/thumbnail yang salah
karena menebak dari nama folder ("referensi-terkunci") tanpa membuka gambar.
Pelajaran: buka gambarnya, cocokkan ciri yang Skipper namai, cek keadaan repo
terkini, baru klaim. Identitas terkunci yang benar ada di §3.2.

### 5.5 Ringkasan memampatkan temuan
Checklist hasil distilasi ratusan temuan jadi belasan baris ditolak
("Dikir banget checklistnya?? Padahal ada ratusan temuan?"). Pelajaran:
daftar temuan lengkap adalah checklist; hitung langsung dari file, jangan
dari ingatan. Status progres juga pernah salah baca ("baru Blok 3+6") —
jawab dari keadaan live: selesai berapa, jalan apa, sisa apa, kenapa lama.

### 5.6 Janji semalaman melampaui mesin
Sheet pagi yang dijanjikan gagal karena kuota disk workspace dan Skipper tahu
dari bertanya. Pelajaran: cek kuota/RAM/izin sebelum menjanjikan deliverable
terjadwal; laporkan kegagalan sebelum ditanya. Penghapusan untuk membebaskan
ruang hanya kelas yang disetujui Skipper sesudah audit.

### 5.7 Ambiguitas naskah lolos ke Skipper
Draf pernah sampai dengan anteseden rancu (Alexios terdengar yang buta),
kronologi terbalik, "peace" sebelum perang diceritakan, armada tak bernama.
Pelajaran: sebelum menunjukkan blok, cek anteseden, kronologi, casus belli,
dan kelengkapan keterangan eksplisit (§2.3). Set peta baru dicek terhadap
semua kunci yang berlaku sebelum Skipper melihatnya (tahun/label pernah
hilang, peta dunia pernah di-restyle sesudah dibilang biarkan).

---

## 6. Terbuka: menunggu vonis Skipper dan catatan episode 2

Menunggu mata/telinga Skipper (jangan diputuskan agent):
- Episode penuh 1280×720 hasil render final: terbit, perbaiki dulu, atau
  tahan. Publikasi belum diizinkan.
- War B8 pucat; label periode IBERIA/LANGUEDOC/PATRIMONY OF ST PETER/DELHI
  SULTANATE; penanda wash abu; settle-zoom peta dunia; frame landscape hasil
  perbaikan medan termasuk tampilan tactical tanpa pohon; still pengganti
  B7-01; ukuran badge AI di render final; B17-20 (kubah/minaret agak
  Timurid); B10-08 pantai Normandia.
- BGM/SFX keseluruhan dan uji lafal VO 347 baris (G-HUMAN); pengucapan nama
  sulit dibantu subtitle dinilai aman, tapi uji dengar penuh belum.
- Merge ke main; tulis ulang riwayat git (rar/mp4 lama di riwayat) sesudah pilot terbit; 1215 vs 1219
  untuk urutan seri; penyempitan aturan sapuan batas bab.

Saran rasa Opus untuk episode 2 (dicatat 2026-12-21 atas perintah
Skipper 14:32 WIB; **saran Opus, bukan aturan Skipper** — panel still
dan jeda napas antarblok tetap aturan Skipper sendiri): tiga
perbaikan terbesar review rasa episode 1 — (1) disiplin nama +
larangan cerita ulang, (2) arsitektur napas menempel babak + blok
terberat jangan menit 50+, (3) hook/akhir berbentuk adegan, epilog
dibatasi 5–6 ekor, ditutup rekap dunia + jembatan episode berikutnya.
Rumah: script-forge `references/atlas-chronicles.md` §G (butir 1+3),
story-and-shots §"Arsitektur napas dan blok episode 2+" (butir 2),
checklist perbaikan pilot 1204 bagian terakhir (sudah selesai, dihapus
2026-12-23 atas perintah Skipper). Episode 1
apa adanya.

Sengaja dibiarkan untuk episode 2 (stop rule §1.3, jangan dibuka tanpa
perintah Skipper atau cacat fakta baru):
- Ghost transisi kamera ±0,7–0,9 dtk; kartu B6-15 tanpa panel + sinkron VO;
  label TIBET (FRAGMENTED) bertumpuk (keputusan eksplisit Skipper
  2026-12-20); batas Georgia statis 1184–1207 sementara VO menceritakan
  ekspansi (fakta ringan, dicatat); Rum belum seragam; frame statis pilihan
  produksi; tag jauh dari pin; tumpukan tag/pasukan kecil; seam B21-12
  (perbedaan pendapat koordinator vs Code belum terselesaikan).

---

## 7. Cara memakai dokumen ini

- Agent baru: baca dokumen ini sebelum menyentuh naskah, peta, still, atau
  render episode ini. Untuk aturan teknis yang ditegakkan mesin, baca skill
  `atlas-chronicle-engine` (checklist perbaikan pilot 1204 sudah
  selesai dan dihapus 2026-12-23 atas perintah Skipper); dokumen ini
  adalah lapisan pertimbangannya — kenapa aturan itu ada, seberapa keras
  mengikatnya, dan apa yang terjadi bila dilanggar.
- Bila dokumen ini bertentangan dengan kata Skipper terbaru, kata Skipper
  menang dan dokumen ini diperbarui pada saat yang sama (§4.3). Bila
  bertentangan dengan skill, perlakukan sebagai temuan: perbaiki yang salah,
  jangan diam-diam memilih.
- Setiap keputusan baru Skipper yang mengubah pertimbangan ditambahkan ke
  dokumen ini dengan tanggal dan statusnya, pada revisi yang sama dengan
  perubahan engine/skill-nya.
- Penempatan di repo **sudah dilakukan** (2026-12-21): dokumen ini di
  `docs/KEPUTUSAN-DAN-PERTIMBANGAN.md` branch kerja
  `muse-engine-lanjut-20261218`, dirujuk dari skill
  atlas-chronicle-engine, story-and-shots, script-forge, dan
  checklist. Merge ke main tetap keputusan Skipper.

Sumber dokumen ini: MEMORY.md, memory/topics/pilot-1204-detail.md,
memory/topics/pilot-1204-history-20261208-19.md, memory/2026-12-20.md,
skills/atlas-chronicle-engine/SKILL.md, checklist perbaikan pilot 1204
(sudah dihapus 2026-12-23), dan
sintesis alignment Skipper–Kowalski. Ditulis 2026-12-20.

---

## 8. Reproduksi render persis (agent lain merender identik)

Ditulis 2026-12-20 atas perintah Skipper. Sumber: STATUS.txt render final,
skrip lane render, skill atlas-chronicle-engine, catatan produksi. Render
final yang jadi acuan masih berjalan saat bab ini ditulis (Blok 11);
angka hasil akhir episode penuh belum ada — jangan kutip angka yang belum
terukur.

### 8.1 Basis persis

- Repo branch kerja `muse-engine-lanjut-20261218`. Render final 1280x720
  mulai 2026-12-20 15:37 WIB basis commit `facc109` (perbaikan F1
  kapitalisasi rail + T1 panel hindari subjek keras).
- Blok 1-10 dirender basis `facc109`. Blok 11-21 basis `285d65e`
  (perbaikan fakta B11-03: `year_dec: 1188.0` + gate `snapshot_pin`).
  Campuran basis ini sah karena `285d65e` hanya menyentuh data Blok 11,
  preflight, skill, dan checklist — bukan engine gambar Blok 1-10.
  Agent yang merender ulang dari nol cukup memakai `285d65e` untuk semua
  blok; hasilnya untuk Blok 1-10 harus identik. **Belum terverifikasi**
  dengan render ulang penuh dari satu basis.
- Prolog tidak dirender ulang: dipakai ulang dari render prolog 1280x720
  separuh pertama (basis `11e290e`). Sah karena F1/T1/B11-03 tidak
  menyentuh prolog. Engine prolog tidak mengenal QC_SCALE; pada tes
  960x540 prolog dirender 1280 lalu diturunkan lanczos — untuk final
  1280 file aslinya yang dipakai, bukan hasil turun-naik.
- Jangan render dari main, jangan dari `claude/map-collage-events`
  (itu referensi peta terkunci v17/v18-hybrid, bukan basis produksi).

### 8.2 Lingkungan

- Python dari venv `~/workspace/tes-engine-blok1-20261216/venv`
  (Pillow 12.2.0). **Jangan Pillow sistem 10.2.0** — hasil bisa beda.
  Skill menyebut Python 3.11/3.12 dan `pip install -r
  engines/atlas-chronicle-1204/engine-block/requirements.txt`.
- Env render final (dari skrip lane, terverifikasi di proses berjalan):
  `MAP_OUT=<folder>/mapoutA`, `LANDSCAPE=1`, `PYTHONUTF8=1`,
  `QC_SCALE` TIDAK diset, dan render acuan jalan tanpa
  `PYTHONHASHSEED`. Keadaan kini (2026-12-21): uji Blok 10
  war+region dengan 4 seed berbeda terbukti piksel-identik, skill
  engine dikoreksi, gate FAIL PYTHONHASHSEED dicabut — render tanpa
  seed sah dan tidak diulang; seed hanya wajib untuk QA legacy
  `--seed-mode python_hash`. (Dulu skill mewajibkan
  `PYTHONHASHSEED=0` dan ketidaksesuaian skill-vs-praktik itu dicatat
  sebagai temuan; temuan itu sudah tertutup uji di atas.)
- Resolusi final 1280x720 30fps tanpa QC_SCALE. Tes/QC 960x540 memakai
  `QC_SCALE=0.75`. Jangan campur: blok final yang terlanjur QC_SCALE
  harus dirender ulang.
- Cache wajib: `--cache <folder cache lane>`. Kunci cache peta = hash
  irisan sumber pembangun peta + modul mapstyle terkait + palet; edit
  panel/gate/transisi tidak menghanguskan cache peta, edit pembangun
  peta menghanguskan. Tile DEM Terrarium diunduh sekali ke
  `<cache>/terrarium` (AWS terrain tiles publik tanpa kunci; cache
  terrarium lokal saat ini ±1,7 GB, di-symlink ke cache lane). Tile
  tidak tersedia tidak di-cache dan tidak menggagalkan blok.
- RAM mesin 8 GB. Dua lane 1280 bersamaan OOM (exit 137) — terbukti
  Blok 20, 21, 17 mati 15:45-15:56 WIB. **Render final serial satu
  lane.** Bahkan serial bisa OOM (Blok 7 di B7-18). Jangan jalankan
  kerja berat lain bersamaan dengan render.

### 8.3 Perintah dan urutan kerja

Perintah per blok (persis skrip lane render final):

```
cd engines/atlas-chronicle-1204/engine-block
MAP_OUT=<OUT>/mapoutA LANDSCAPE=1 PYTHONUTF8=1 \
  <venv>/bin/python block_engine.py configs/blokNN.json \
  --assets <ASSETS> --out <OUT>/blokNN --cache <OUT>/cacheA
```

`<ASSETS>` pada render acuan = `~/workspace/contact-sheet-1204/assets`
(pohon aset terakit, ±206 MB: still, bgm-sfx, data-shot, format, peta,
shot_plan.json). Output per blok: `blokNN/blokNN-silent.mp4` +
`engine_report.json` + lembar bukti; log per blok di `logs/blokNN.log`;
kemajuan dicatat baris-per-blok di `STATUS.txt`.

Urutan:

1. Preflight 21 blok dulu, tanpa render:
   `python engine-block/tools/preflight.py --assets <ep_assets>`.
   Exit 0 wajib; ERROR (exit 2) menghentikan render. Temuan info/warn
   dicatat, bukan didiamkan. Gate yang keras antara lain: shield
   negara/pasukan, legend, still terdaftar wajib ada filenya,
   `snapshot_pin` kilas balik wajib `year_dec`, STILL-HARD panel.
2. Render blok serial 1-21. Blok yang sudah utuh (file ada, ffprobe
   durasi terbaca, lebar 1280) di-SKIP, tidak dirender ulang — inilah
   yang membuat render resumable sesudah VM restart. Blok parsial
   (file tidak lolos cek itu) dirender ulang.
3. Sesudah blok sukses, cache blok itu dibersihkan skrip lane
   (`rm cacheA/blok*`); bila blok gagal/OOM cache DIPERTAHANKAN untuk
   retry (lane-retry) supaya peta tidak dibangun ulang dari nol.
4. Verifikasi durasi tiap blok melawan shot plan (347 shot, ±3.551 dtk;
   prolog+Blok 1-11 = 1.737,0 dtk). Selisih durasi = temuan, bukan
   dibiarkan.
5. Rakit prolog + Blok 1-21 + kredit akhir dengan assembler Code
   `4b1a6b5`. **Jangan pakai assembler Muse `cf938d0`.** Kredit akhir
   dari manifest; gate `credits --final` wajib PASS.
6. Audio: loudness terukur -16 LUFS ±0,5, true peak <= -1,0 dBTP,
   LRA dicatat. -16 LUFS adalah kunci skill sendiri, bukan aturan
   YouTube — sebutkan sumbernya bila ditanya.
7. QA akhir: ffprobe 1280x720/30fps, cek frame hitam di semua
   sambungan antarblok, sha256 + ukuran byte file akhir, frame bukti
   F1 (kapitalisasi rail, mis. "Alexios III's Camp") dan T1 (panel
   tidak menutupi kontak) pada 1280, plus cek titik yang ditunjuk
   review Opus: B7-13, B8-16, B10-11, B10-12, B11-19, dan B11-03
   (Thrace/Nicaea harus Byzantium pada tahun c.1187-1189).
8. Laporkan per blok selama render berjalan; jangan klaim selesai dari
   keberadaan proses/koordinator — buktikan dari STATUS.txt + file.

### 8.4 Yang membuat identik, yang tidak boleh diubah

Identik karena: engine Pillow menggambar tiap frame dari data yang sama
(deterministik; parity piksel Linux vs Windows terbukti pada blok uji),
data shot + config + still + VO terkunci, snapshot tahun per blok
terkunci, aset terakit sama. Yang bisa membuat beda: versi Pillow,
QC_SCALE tertinggal, LANDSCAPE mati, cache peta basi dari kode lama,
aset still/VO versi lain. (PYTHONHASHSEED terbukti tidak mengubah piksel, lihat 8.2.)

Agent baru TIDAK boleh mengubah tanpa perintah Skipper: naskah terkunci
v3.19.11, snapshot per blok, `year_dec` shot kilas balik, aturan panel
hindari subjek keras (pin/kontak/panah), kapitalisasi rail (angka
Romawi + posesif), wash/label terkunci, dan keputusan "dibiarkan"
Bagian 6 (ghost, B6-15, Tibet). Perbaikan apa pun masuk engine/data +
skill + checklist pada revisi yang sama.

### 8.5 Kegagalan render yang pernah terjadi dan pemulihannya

- **OOM dua lane 1280** (exit 137, Blok 20/21/17): gejala blok mati
  tanpa output utuh. Tindakan: turun serial satu lane Blok 1-21,
  blok OOM di-retry serial dengan cache dipertahankan.
- **OOM serial** (Blok 7 di B7-18, exit 137): retry blok yang sama
  sesudahnya dengan cache utuh; jangan paksa dua proses. Bukti frame
  tunggal B11-03 juga pernah OOM karena berbagi RAM dengan render
  serial — jangan render bukti bersamaan dengan render utama.
- **VM restart** (tiga kali 2026-12-20: ±17:12, ±19:19, ±21:11 WIB):
  blok selesai utuh, blok berjalan jadi parsial. Tindakan: cek
  STATUS.txt + ffprobe tiap blok, skip yang utuh, render ulang yang
  parsial, lanjut serial. Jangan percaya ingatan proses lama.
- **Disk quota workspace** (±119 GB, 2026-12-19): gejala tulis gagal
  "disk quota exceeded" padahal disk fisik longgar. Tindakan: audit
  kandidat bersih-bersih, hapus hanya kelas yang disetujui Skipper.
  Cek kuota/RAM/izin sebelum menjanjikan hasil pagi.
- **Klaim sesi review jalan padahal tidak** (2026-12-20): spawn id
  bukan bukti. Verifikasi proses + file laporan di disk.

### 8.6 Serah terima hasil

Yang diserahkan ke Skipper: file episode penuh itu sendiri sebagai item
tersendiri (bukan hanya laporan), disertai manifest: nama file, ukuran
byte, durasi, resolusi/fps, LUFS/LRA/TP terukur, hasil QA (preflight,
durasi vs shot plan, frame hitam sambungan, credits gate), sha256,
basis commit per blok, dan catatan jujur penyimpangan (mis. prolog
pakai ulang). Larangan: mp4 belum rilis tidak di-push ke repo publik
(= publikasi), tidak diunggah/dipublikasikan tanpa perintah eksplisit
Skipper; Skipper mengunduh sendiri ke PC-nya. Vonis mata/telinga
Skipper atas hasil akhir tetap penentu terbit atau perbaiki.

---

## 9. Audit kelengkapan serah terima (repo saja cukup atau tidak)

Ditulis 2026-12-20 atas tantangan Skipper "Yakin cuma itu saja?".
Jawaban: tidak — repo saja belum cukup untuk agent lain merender ulang
identik DAN melanjutkan episode berikutnya dengan pertimbangan sama.
Rinciannya di bawah; yang belum diperiksa ditandai.

### 9.1 Aset: di repo vs di luar repo

Sudah di repo (branch kerja, terverifikasi daftar file):
- Engine + config 21 blok + data-shot + shot_plan.json +
  `naskah-1204-v3.19.11.md` + config audio episode
  (`episode_audio_1204.json`, `episode_audio_1204_full.json`).
- Font Alegreya + lisensinya (`engine-block/mapstyle/fonts/`,
  `peta/fonts/`).
- `peta/cliopatria.geojson.zip` (data batas wilayah; sha256 yang
  dituntut perakit tercatat di skill engine).
- Paket produksi/rar **sudah keluar dari repo** 2026-12-21 (salinan
  aman terverifikasi di backup `atlas-chronicles-backup`; riwayat
  git masih memuatnya). Jangan mengandalkan rar di repo sebagai
  jalur serah terima.
- Manifest kredit (`credits-manifest.json`) + `tools/credits.py`;
  checklist, skill 10 inti + 1 pendukung (keadaan sesudah perapian 2026-12-21),
  dokumen review frame, serah terima engine.
- 259 file gambar/audio/font ter-track di repo (still sebagian,
  referensi peta terkunci v17/v18-hybrid di branch
  `claude/map-collage-events`).

Di luar repo (workspace Muse, harus diserahkan terpisah):
- Pohon aset terakit yang benar-benar dipakai render:
  `~/workspace/contact-sheet-1204/assets` (±206 MB; still per blok,
  bgm-sfx, data-shot, format, peta, shot_plan). Ini input `--assets`
  render acuan. Tanpa pohon aset ini agent lain tidak bisa
  merender identik (paket produksi di backup adalah sumbernya).
- VO final per baris/blok dan BGM/SFX final beserta lisensinya:
  tersebar di `~/workspace/produksi-1204/` (vo*, audio, audio-final)
  dan pohon aset. Manifest 18 aset jelas + gate credits PASS tercatat,
  tetapi file lisensi per aset di luar repo: **belum terverifikasi**
  satu per satu dalam audit ini.
- Cache tile DEM Terrarium ±1,7 GB
  (`~/workspace/contact-sheet-1204/cache/terrarium`): bisa diunduh
  ulang dari AWS terrain tiles publik, jadi bukan penghalang, hanya
  waktu render dingin (puluhan menit sampai ±1 jam per blok dingin
  menurut skill).
- Thumbnail ep1 v3 tanpa "First" (menggantikan E v7, 2026-12-21):
  `~/workspace/produksi-1204/thumbnail/thumbnail-e-v7-1204-besar-20261215.jpg`
  — di luar repo. Agent penerima repo saja tidak punya thumbnail.
- Naskah terkunci versi stage + riwayat revisinya:
  `~/workspace/produksi-1204/naskah/` (repo punya salinan
  v3.19.11 di engines/, kesamaan byte dengan stage: **belum
  terverifikasi**).
- Deskripsi + kredit upload: `~/workspace/your_files/description_credits.txt`
  — di luar repo; paket upload sendiri masih diparkir Skipper.
- Hasil render antara: blok-blok silent, prolog 1280, contact sheet
  v1-v4, frame QC — semua di workspace, tidak di repo (dan mp4 memang
  tidak boleh masuk repo publik).

Kesimpulan aset: yang terbukti dipakai render acuan adalah pohon aset
di workspace; rar/paket produksi sudah keluar dari repo (backup).
Paket serah terima yang aman = repo + pohon aset terakit
+ thumbnail + deskripsi/kredit — dengan penajaman keputusan Skipper
2026-12-21 di §9.6: still penuh tidak ikut, data peta base boleh
ikut, source map wilayah dibuat baru per episode.

### 9.2 Pengetahuan di luar repo

- Dokumen keputusan & pertimbangan ini sendiri: **sudah di repo**
  (`docs/KEPUTUSAN-DAN-PERTIMBANGAN.md`, 2026-12-21).
- Ingatan percakapan: `~/MEMORY.md`, `~/memory/topics/pilot-1204-*.md`,
  catatan harian `~/memory/2026-12-*.md`, sintesis alignment. Ini
  memuat vonis, koreksi, dan konteks yang belum semua masuk skill.
  Menyerahkannya = menyerahkan ingatan pribadi Skipper; keputusan
  Skipper, bukan otomatis. Minimal yang harus ikut: dokumen ini +
  checklist + skill; ingatan penuh hanya bila Skipper mengizinkan.
- Laporan review Code/Opus di `your_files/` (sheet v2-v4, video
  separuh, Opus separuh): bukti temuan dan vonis; sebagian sudah
  diringkas ke checklist/dokumen ini, aslinya di luar repo.
- Salinan custom-skills Muse: 15 dari 19 nama skill repo juga ada di
  `~/workspace/custom-skills/` dan isinya tidak selalu sama (audit
  2026-12-20). Mana kanonik harus dinyatakan per skill; untuk 5 skill
  yang diputuskan pindah, custom-skills adalah rumahnya sesudah
  sinkronisasi 2026-12-20.
- Riwayat produksi mentah `~/workspace/produksi-1204/` (ratusan file
  review/brief/audit Desember): berguna menelusuri asal keputusan,
  terlalu besar dan berantakan untuk diserahkan apa adanya; dokumen
  ini + checklist adalah saringannya.

### 9.3 Akses dan alat

Esensial untuk merender ulang: clone repo + pohon aset, Python venv
sesuai 8.2, ffmpeg/ffprobe, jaringan untuk tile DEM (atau cache-nya),
RAM cukup untuk serial 1280. GitHub hanya untuk push hasil perbaikan —
merender tidak butuh akun GitHub.

Untuk melanjutkan episode berikutnya:
- Penulis/review naskah: Opus (tata bahasa Skipper) — lewat Claude
  Code CLI `--print --model opus` atau jalur lain yang Skipper
  setujui; perbaikan kode Sonnet saja, Opus review. Limit mingguan
  nyata dan pernah habis (reset Senin 04:00 WIB) — rencanakan kuota.
- Still: generate tanpa API (Nano Banana + Muse image), cek masa
  wajib, usage dicatat di `log-usage.md` proyek. Generate video Muse
  ditolak wilayah tiga kali 2026-12-20 — jangan jadikan tumpuan.
- Flow/Gemini: akun dan kredit milik Skipper; harvest multi-akun
  terbukti rusak 2026-12-06 (hanya satu akun masuk). Opsional, bukan
  syarat engine.
- PC portgas (RTX 4060): opsional untuk render/generate lokal;
  folder lokalnya tidak bisa diakses agent cloud, SSH dibatalkan
  Skipper. Render acuan ini jalan di VM Muse.
- Kredensial tidak pernah ikut paket serah terima: Secure Vault saja,
  tidak di chat/file/repo. Agent penerima memakai aksesnya sendiri
  yang disetujui Skipper.

### 9.4 Episode berikutnya

- Urutan terkunci: video 2 = 1258 Baghdad, lalu 1212, 1241, 1368;
  cadangan 1291/1066; 1236/1300 dibuang; 1215 perlu keputusan
  Skipper, usulan pengganti 1219. **[DIGANTIKAN 2026-12-21:
  gerbang "naskah 1258 dikunci sesudah retensi pilot terbaca"
  batal — Skipper memerintahkan Baghdad dibuat sekarang tanpa
  menunggu retensi; retensi ep1 = data pemantauan saja, bukan
  gerbang episode berikutnya. Lihat §10.]**
- Tata bahasa naskah Skipper hidup di skill script-forge + Bagian 2
  dokumen ini (kondisi dunia, arc tulang+kilasan, signifikansi,
  anti-ambiguitas, casus belli + validasi, "peace" hanya sesudah
  perang diceritakan). Naskah yang ditulis Kowalski sendiri tetap
  minta review Opus.
- Still episode berikut: gaya Delacroix, tokoh bernama
  belakang/jauh/siluet, non-grafis, cek masa/anti-anakronisme, badge
  AI kecil; tiap generate dicatat usage-nya. Konsistensi karakter
  antar-still pilot diterima longgar — pengecualian pilot saja, jangan
  digeneralisasi tanpa keputusan Skipper.
- Ekonomi/metode: target $1.000/bln, maks 10 video sebelum bukti
  monetisasi, ambang berhenti pilot 20.833 views/video — detail di
  ingatan metode, ringkasnya di dokumen ini §1/§4; angka lengkap
  **belum** disalin ke repo.

### 9.5 Daftar celah eksplisit

Belum ada di repo, harus diserahkan terpisah (atau dimasukkan atas
keputusan Skipper):
1. Pohon aset terakit render acuan (dari paket produksi di backup),
   tanpa still penuh — cukup contoh still acuan gaya (§9.6).
2. Thumbnail ep1 v3 tanpa "First" (menggantikan E v7, 2026-12-21).
3. Deskripsi + kredit upload final.
4. (Selesai 2026-12-21: dokumen keputusan & pertimbangan sudah di
   repo `docs/KEPUTUSAN-DAN-PERTIMBANGAN.md`.)
5. Laporan review Code/Opus asli + contact sheet v4 (bukti vonis).
6. VO/BGM/SFX final + bukti lisensi per aset di luar manifest.
7. Ingatan percakapan terpilih (hanya atas izin Skipper).
8. Angka ekonomi/metode lengkap dan tata bahasa naskah versi penuh
   bila script-forge repo terbukti lebih tua dari custom-skills
   (**belum terverifikasi** perbandingan versinya dalam audit ini).

Sudah cukup di repo: engine + data + config, font + lisensi,
Cliopatria zip, manifest kredit + gate, checklist, skill inti,
referensi peta terkunci (branch terpisah), riwayat commit/tag untuk
memulihkan yang terhapus.

Belum terverifikasi dalam audit ini: kesamaan naskah repo vs stage, lisensi per aset VO/BGM/SFX, versi
script-forge repo vs custom-skills, dan render ulang satu basis
`285d65e` untuk semua blok. Jangan klaim paket serah terima lengkap
sebelum hal-hal itu diperiksa.


### 9.6 Keputusan paket serah terima (Skipper, 2026-12-21 10:46 WIB)

- **Still tidak dilampirkan** ke paket serah terima agent lain: still
  tiap episode berbeda, mewariskan still episode 1204 tidak membantu
  episode berikutnya. Yang boleh dilampirkan hanya **contoh still**
  sebagai acuan gaya (Delacroix, panel vs selingan, non-grafis,
  cek masa).
- **Data peta base boleh dilampirkan**: base map, DEM/Terrarium, dan
  gaya dasar peta adalah fondasi bersama antar-episode.
- **Source map data wilayah negara dan sejenisnya perlu dibuat baru**
  per episode/range tahun — batas, wash, dan label periode tidak
  diwariskan dari episode 1204; agent penerima menyusunnya dari
  sumber acuan (mis. Cliopatria) untuk tahun episodenya sendiri,
  sesuai map-creator §3.

## 10. Status 2026-12-21 siang — episode 1 publik, Baghdad jalan

- **Episode 1 PUBLIK 2026-12-21 14:37 WIB** atas perintah Skipper
  ("Publikkan sekarang"), sesudah upload Unlisted, metadata lengkap
  (judul tetap "First Fell", thumbnail v3 tanpa "First", logo modern,
  chapter puitis + range tahun), cek hak cipta tuntas tanpa klaim:
  https://youtu.be/WeT3wTQCRa0 — channel Atlas Chronicle
  (@AtlasChronicle1). File final 1280×720 apa adanya; pelajaran rasa
  episode 1 diterapkan ke episode 2, bukan produce ulang episode 1
  (pendapat Kowalski, Skipper melanjutkan ke Baghdad).
- **Baghdad dibuat sekarang tanpa menunggu retensi pilot** (Skipper
  2026-12-21 14:39 WIB: "Gausah. Kita buat aja baghdad"). Ini
  menggantikan gerbang lama "kunci naskah 1258 sesudah retensi pilot
  terbaca" di §-§ sebelumnya. Retensi/views episode 1 tetap dipantau
  terhadap ambang pilot 20.833 views/video sebagai data, bukan gerbang.
- **Naskah Baghdad TERKUNCI v1.0 pada 2026-12-21 15:47 WIB** atas
  vonis Skipper ("Itu kunci tidak apa"), sesudah perbaikan naskah,
  konsultasi Code Sonnet, dan tiga putaran review Opus (cek singkat
  terakhir menilai siap kunci). File:
  `naskah-draft-revisi-1258-baghdad-20261221.md` di your_files,
  423 baris VO termasuk prolog, epilog, dan baris jeda napas
  (±7.566 kata, perkiraan ±63–68 menit VO). Kata terkunci tidak
  diubah tanpa izin Skipper. Quote layar yang belum terverifikasi
  (Sa'di, Alan Qo'a, Ibn al-Athir) tetap JANGAN TAMPILKAN sampai
  terjemahan/edisi terverifikasi dibuka; hanya quote Juwayni yang
  sudah terverifikasi kata per kata. Tahap berikutnya shot plan +
  VO; render belum dimulai.
- Keputusan episode 2+ hari ini, rumahnya di skill masing-masing:
  panel still lebih banyak + panel war boleh <440; jeda napas
  summary+transisi+hening; ring encircled pengepungan; onset VO
  20–40 ms + panel ≤300 ms; saran rasa Opus (ditandai saran);
  final 1920×1080, tes 960×540; hibrida still/keymap per mode
  (angka target uji contact sheet, rail di atas still fullscreen
  masih terbuka).
- **Terbuka, hanya atas perintah Skipper terpisah:** tag version-1
  sesudah pilot terbit, shrink/tulis-ulang riwayat git (mp4 lama di
  riwayat), merge ke main. Publikasi episode 1 tidak otomatis
  mengizinkan ketiganya.

- **Visual region map TERKUNCI FINAL 2026-12-21 19:35 WIB,
  dikunci lagi 20:00 WIB, dikunci ulang 20:02-20:11 WIB** atas vonis Skipper ("Oke kunci
  visual ini untuk region map", lalu sesudah perbaikan
  gunung layering/tambah kota/font negara/river route:
  "Oke berarti region udah aku kunci lagi" dan "Jangan
  sampai yang basi membingungkan") atas visual tiga panel
  France B1-03 + Konstantinopel B8-03 + Mesopotamia Baghdad
  1258: gradasi lebar + fill +0,15 + celah varian 3,
  tekstur B++, gunung single 0,85x outline -20% rapat
  layering nomor 2 atas wash, laut blue light, hierarki
  label skala 0,75x, banner 0,52x, kota utama 1,55x,
  event 1,80x, kota kecil 2,10x, shield atas nama negara
  naik, font negara 1,40x, font kota besar 1,67x/kota
  kecil 1,65x/pasukan 1,30x/laut 1,25x/sungai 1,25x,
  tambah kota kepadatan nomor 2, sungai utuh >=120 km
  busur semua wilayah format "Nama R.". Acuan gambar +
  daftar basi digantikan di repo
  `review-image/region-tactical-ep2-terkunci-20261221/README.md`
  (folder region lama basi dihapus 2026-12-21 22:52 WIB);
  rumah aturan map-timeline §"Visual region map TERKUNCI
  FINAL". Acuan dua panel dan angka riwayat yang
  bertentangan basi, jangan tampilkan sebagai terkunci.
  War/tactical/world belum dikunci visual ini.

- **Kunci ulang region + tactical dari region 2026-12-21
  20:02-20:11 WIB** atas perintah Skipper ("Aku ingin region
  itu itu tetap ada gunung. Namun tidak ditampilkan di region
  itu sendiri", "Tampilan gunung muncul di tactical",
  "Tacrical map menggunakan region map namun zoom lebih
  dekat", "Warna sungai di region map di rendahkan dikit ahar
  tidak terlalu menghighlight", "Kunci ulang region map nya
  setelah ini"; 20:09 shield Mesopotamia terlalu dekat font
  dan Baghdad dua titik; 20:11 "Oke oerbaiki"): data gunung
  region tetap dihitung glyph tidak ditampilkan di region,
  glyph muncul di tactical layer atas wash; sungai region
  redup 0,62 tactical normal; tactical paket region zoom
  lebih dekat label wilayah maks 2 + inset keymap pojok;
  shield dihitung dari titik tertinggi busur label jarak
  konstan region+tactical; peristiwa kota penting sama
  cincin mengelilingi kastil + label tanpa titik kedua,
  gate preflight `peristiwa_kota` warn >5 km. Acuan tiga
  panel region + contact sheet tactical di
  folder region lama (basi, dihapus 2026-12-21 22:52 WIB);
  paket 20:00
  (glyph gunung region, sungai terang, shield anchor datar,
  Baghdad dua titik) basi digantikan. Vonis visual final
  tactical tersendiri belum diberikan; war/world belum
  dikunci visual ini.

- **Tactical 1000 TERKUNCI, region 2000 belum — 2026-12-21
  20:27-20:36 WIB** atas perintah Skipper ("Gini region buat
  2000. Lalu tactical buat 1000"; proporsi font/logo region
  dan tactical acuan region terkunci sebelumnya; pohon/gunung
  tidak ditampilkan region+tactical namun tetap ada, muncul
  war acuan lokasi region/tactical, war jangan dibuat dulu;
  20:36 "1000 sebagai tactical map kunci. Yang region map
  belum. Fontnya terlalu besar"): tactical lebar kamera
  1000 km lintang pusat, konfigurasi
  `style.tactical_dari_region: {on: true, zoom_km: 1000}` +
  `style.landscape.gunung_level: "war-saja"` template Baghdad
  + 24 config, gate `zoom_tactical` warn di luar 5% tanpa
  `alasan_zoom`. Region 2000 + proporsi sheet hanya uji;
  font dikecilkan contact sheet region2000-font-kecil
  (sekarang / 0,85x / 0,70x), menunggu vonis. Gunung muncul
  tactical (20:02) basi/digantikan.

- **Region 2000 + tactical 1000 TERKUNCI + analisa label
  negara/vassal — 2026-12-21 20:57-22:14 WIB** atas vonis
  Skipper (font region nomor 2; kota region dikurangi dan
  tersebar semua wilayah frame; banner hanya region/tactical [tactical/war digantikan 2026-12-23 09:26];
  camp/event kecil hanya tactical/war; font kota naik,
  kota besar region turun 20%, kota kecil naik, font kota
  kecil +25%, sungai tactical +30%; kota tactical penuh
  semua screen; inset tactical kanan atas; 22:13 "Kunci.
  Tapi itu kok champagne ya? Bukan HRE?"; 22:14 analisa
  peletakan negara/vassal): Champagne anchor benar
  4,23/48,70 Troyes/Reims dan HRE dilabeli di timur;
  label manual lama FRANCE di Angevin, BULGARIA di
  Byzantine, MESOPOTAMIA/PERSIA label geografis bukan
  negara — semua basi. Anchor label wajib di poligon
  sendiri, geseran tidak boleh keluar poligon, vassal
  sempit fallback polylabel tidak hilang diam-diam,
  hierarki negara aktif > vassal aktif > negara tetangga
  > vassal tetangga, maks 3 region / 2 tactical. Data
  kota resmi tersebar/penuh, konfigurasi
  `region_tactical_terkunci` template + 24 config, gate
  zoom region/tactical + banner region + inset kanan
  atas. Acuan `review-image/region-tactical-ep2-terkunci-20261221/`;
  folder region-ep2 lama basi/digantikan. War belum
  dibuat, world tidak diubah, episode 1 apa adanya.


## Twist narasi Baghdad sesudah kunci style (Skipper 2026-12-21 16:52 WIB)

- Naskah Baghdad terkunci v1.0, tetapi sesudah style video yang lebih baik terkunci narasi boleh di-twist/di-tweak mengikuti visual, termasuk detail war dramatis. Batas: perubahan kata spesifik tetap vonis Skipper; fakta wajib koreksi tetap berlaku; quote Sa'di/Alan Qo'a/Ibn al-Athir jangan tampil sebelum terjemahan terverifikasi ke edisi, hanya Juwayni terverifikasi kata per kata.

## 2026-12-22 — thumbnail live, ship v4, war/micro, editing taste, Three.js

- **Thumbnail ep1 border+map TERKUNCI + LIVE:** Skipper
  "Gajadi. Pakai ini aja udah cukup bagus" membatalkan edit border
  gold-outline/cream. Engine 2 source + aset/config/result di
  `engines/thumbnail-engine/` (commit 5f12923), thumbnail YouTube
  diganti dan terverifikasi live 2026-12-22. Episode baru wajib
  border regenerate divonis Skipper; guard engine menolak border
  ep1 untuk bottom lain tanpa flag eksplisit.
- **Ship v4 TERKUNCI** (Skipper "Kunci" 07:57): bodi cokelat kayu
  #7A4F2B bukan hitam, layar +35%, dayung emas oval layer di atas
  bodi, warna faksi di layar/panji/pita lambung. Aset di
  `engines/ship-v4-terkunci/`. Benteng war/micro salah, jangan
  regenerate tanpa perintah baru.
- **War belum terkunci; micro tiga dimensi TERKUNCI
  2026-12-22 12:41 WIB:** Skipper setuju rekomendasi A Case 5
  atas klip tes Ain Jalut A–D — micro **60 km**, formasi
  **grid → organik saat kontak**, transisi war→micro **cut
  bersih**. Motion v3 Ain Jalut acuan emas ("Kalau motionnya
  udah bagus"), blok formasi kecil bukan slab, rout hollow,
  micro hanya bila detail ada. Konfigurasi
  `war_micro_terkunci` template + 24 config, gate `zoom_micro`
  + inset micro=war. Tetap terbuka: war 350, laut Petrion,
  banner/pohon micro, detail fase schematic/[BELUM VERIFIED].
- **Micro level resmi kelima + zoom cukup 2026-12-22 13:29
  WIB:** Skipper atas panel micro Baghdad v2: micro zoom 60 km
  cukup. Level `micro` masuk engine (sungai ambang 8 km —
  busur Tigris ±45 km tidak lagi gugur ambang region 120 km —
  landscape/terrarium micro, dispatch renderer war bila spec
  war, tanpa spec label maks 1; dinyatakan eksplisit di
  data-shot) + skill map-timeline/story-and-shots/
  atlas-chronicle-engine + config template/24 blok
  `level_resmi: micro`. Banner/pohon/gunung micro tetap
  terbuka, engine menahannya; war 350 tetap kandidat.
- **Unit micro TERKUNCI 2026-12-22 13:45 WIB:** Skipper
  "Oke nice. Lock unit" atas sheet leader shield posisi logo
  unit (rangkaian vonis 13:30–13:44: blok bulat kecil
  tertata kotak seperti Cannae, logo jenis unit kerapatan
  sama, logo di pojok atas bukan tengah, blok tegak lurus
  kamera tidak miring, leader banner tactical diperkecil
  lalu diganti shield, view kanan–kiri selalu map dirotasi
  utara menyesuaikan, blok memanjang atas-bawah, satu logo
  per blok). Kunci final: blok titik kecil memanjang
  atas-bawah tegak 0°, kerapatan sama, satu logo jenis unit OUTLINE
  pojok kanan atas (infanteri tanpa logo), leader TANPA
  banner — shield emblem power SOLID bukan outline di posisi logo unit (revisi 13:47)
  menggantikan logo unit, satu leader per pihak; kiri vs
  kanan, map rotate, utara menyesuaikan. Propagasi: config
  `unit_micro_terkunci` template + 24 blok, gate preflight
  `unit_micro` + tes, skill map-timeline/story-and-shots/
  atlas-chronicle-engine, checklist. Renderer blok titik
  micro di engine belum selesai (jangan klaim render
  produksi); pohon/gunung micro tetap terbuka. Koreksi
  Skipper 13:49: "Oke kunci" atas sheet logo outline adalah
  kunci logo outline, bukan panah.
- **Micro 30 + sungai Cannae KHUSUS micro TERKUNCI
  2026-12-22 16:05 WIB:** Skipper memilih **B** atas sheet
  peta asli zoom sungai Cannae (A micro 60 vs B zoom 30),
  lalu menegaskan khusus micro map. Zoom micro **30 km**
  menggantikan 60 km (kunci 12:41/13:29 jadi riwayat);
  sungai micro gaya Cannae: lebar berlapis pale blue-grey +
  arsir tepi cokelat, jalur data geojson engine.
  **Region/tactical/war/world zoom dan sungai tidak
  berubah.** Propagasi: config `zoom_micro_km: 30` +
  `sungai_micro_terkunci`/`landscape.sungai_micro` cannae-*
  template + 24 blok, data-shot Blok 4 B4-09/B4-10 cam 30 km,
  gate preflight `zoom_micro` (30 km) + `sungai_micro` baru
  + tes, engine `landscape._sungai_cannae_micro` (micro
  tanpa spec war) + `war_v18` ribbon lebar `level=='micro'`
  saja (micro ber-spec war), skill map-timeline/
  story-and-shots/atlas-chronicle-engine, checklist.
  Pohon/gunung micro tetap terbuka; war 350 tetap kandidat;
  renderer blok titik micro tetap belum selesai.
- **Base micro TERKUNCI map generatif 2026-12-22 20:25 WIB:**
  Skipper atas frame Baghdad bulat kecil warna wash: "Oke
  kunci. Sekarang aturan untuk micro map adalah map generatif
  dengan style begitu." Rangkaian arahnya: 16:36 terrain/
  landscape generatif seperti referensi, moving object code;
  16:38 flow cek base map kita/map lain/source lain di titik
  kejadian pada saat kejadian sebagai acuan generatif; 16:39
  gunung/kontur umumnya sama, hutan/sungai bisa bergeser,
  tidak harus presisi asal representatif apalagi bila event
  dipengaruhi terrain itu; 16:44 rumput jadi hatch, pohon
  seperti referensi; 20:11 area pepohonan terlalu arsir
  ditolak; 20:22 blok bukan massa wash — bulat-bulat kecil
  tetap, warnanya wash. Kunci final khusus micro: generatif
  hanya terrain/landscape base kosong gaya Cannae sepia
  (parchment, gunung/kontur, sungai Cannae, rumput hatch
  halus jarang berkelompok, pohon massa wash tan-olive
  lembut interior hampir kosong outline scalloped tipis
  bukan arsir/stipple padat, marsh/ladang/jalan/jembatan/
  jejak kota), massa di tepi arena tengah bersih, satu tinta
  sepia; moving object semua code (bulat kecil warna wash
  cat air tembus nada bervariasi tepi lembut pooling, logo
  unit outline, leader shield solid, panah gradasi A,
  label/inset/kompas). Propagasi: config
  `base_micro_terkunci`/`landscape.base_micro: generatif-*`
  template + 24 blok, data-shot Blok 4 B4-09/B4-10 deklarasi
  `base_micro_style` + `moving_objects`, gate preflight
  `base_micro` ERROR ep2+ + tes, skill map-timeline/
  story-and-shots/atlas-chronicle-engine, checklist.
  Pohon/gunung/kontur micro status terbuka lama digantikan
  base generatif ini; war 350 tetap kandidat; renderer blok
  titik micro + integrasi base generatif ke render produksi
  belum selesai.
- **Panah micro TERKUNCI gradasi A alpha 2026-12-22 13:50
  WIB:** Skipper "Kunci" atas sheet panah gradasi
  (rekomendasi A alpha; B warna dan C taper+alpha tidak
  dipilih). Ekor transparan → kepala pekat. Lima tipe
  memakai gradasi A: serang gradasi padat, flank gradasi
  melengkung lebih tipis, mundur teratur putus-putus +
  gradasi (blok utuh), rout berongga + gradasi terbalik
  makin hilang (satu-satunya terbalik, blok pecah organik),
  tembakan lengkung titik makin besar+pekat ke sasaran;
  serangan balik/kepung/mundur palsu/pengejaran =
  komposisi, bukan tipe baru. Animasi: gradasi ikut tumbuh
  ekor dulu kepala pekat terakhir, blok bergerak sepanjang
  panah, panah memudar saat kontak. Propagasi: config
  `panah_micro_terkunci` template + 24 blok, gate preflight
  `panah_micro` ERROR ep2+ (panah micro wajib deklarasi
  `arrow_tipe` lima tipe + `arrow_style=gradasi-alpha-A`)
  + tes, renderer `war_anim` gradasi alpha per segmen bila
  gaya dideklarasikan (tanpa deklarasi jalur lama war/ep1
  tidak berubah), skill map-timeline/story-and-shots/
  atlas-chronicle-engine, checklist. Renderer blok titik
  micro tetap belum selesai; pohon/gunung micro dan war 350
  tetap terbuka/kandidat.
- **Transisi region→tactical TERKUNCI zoom saja
  2026-12-22 13:07 WIB:** klip uji 1 satu variabel Blok 4
  (B4-02 region 2000 → B4-03 tactical 1000; A cut bersih,
  B fade 0,15 dtk, C zoom saja 0,8 dtk tanpa blend/pan,
  Baghdad jangkar titik layar sama) — Skipper: "Paling
  terakhir" = C. Scope hanya sambungan region→tactical dalam
  arc yang sama; war→micro tetap cut bersih Case 5, L18
  family/blok tidak dibuka, sambungan lain belum divonis.
  Propagasi: `transisi_region_tactical: "zoom-saja"` +
  durasi 0,8 config template + 24 blok, gate preflight
  `transisi_region_tactical`, skill map-timeline/
  story-and-shots, checklist, data-shot Blok 4 B4-03.
  Pop label di akhir zoom klip uji = keterbatasan render
  frame terkunci, bukan bagian kunci; engine final
  menggambar ulang label skala tactical.
- **Editing taste [usulan uji, BUKAN aturan]:** repo terpisah
  `beegnyc-editing-taste` (metode 22 tutorial, bukan Three.js),
  skill production grade + gate draft→assembly→render→signoff,
  contoh baru draft. Tidak dimerge ke atlas. **Vonis Skipper
  2026-12-22: "Jangan jadi aturan dulu"** — integrasi editing
  taste ke atlas hanya rencana uji; angka taste (hold ≥1 dtk,
  fade ≤0,15 dtk, kontak/cue ±2 frame, gate bertahap) berstatus
  [usulan uji], bukan gerbang, sampai klip uji divonis
  mata/telinga Skipper. Yang tetap terkunci terpisah tidak ikut
  longgar: peta kosong >3/>6 dtk, banner hanya region/tactical [tactical/war digantikan 2026-12-23 09:26],
  region 2000/tactical 1000. Catatan status ini dipropagasi ke
  map-timeline/story-and-shots/pencipta-bgm-sfx/video-qa.
- **Three.js:** repo terpisah `threejs-skill-lab`, kategori
  case-by-case di map-timeline; base parchment/label tetap
  Pillow, Three.js layer aksi selektif, seek deterministik
  terverifikasi software-render, GPU PC belum terverifikasi.
  Tidak dimerge ke atlas.

- **2026-12-22 20:32 WIB — War map TERKUNCI generatif gaya micro.** Skipper 20:28 "Coba deh", 20:30 suka war map ini, kompas/inset jangan putih base colour-nya, 20:32 inset pakai tactical map yang benar, "Oke kunci untuk war map ini" atas frame war Baghdad 350 km generatif style micro kompas/inset parchment. War 350 bukan kandidat lagi (skala laut war tetap terbuka). Generatif hanya terrain/landscape base kosong beracuan base map kita/map lain/source lain di titik+saat kejadian, representatif, terrain penentu event dijaga, rumput hatch, pohon wash lembut bukan arsir; moving object code bulat kecil warna wash; kompas+inset parchment sepia bukan putih, inset war = tactical asli. Propagasi config `base_war_terkunci`/`landscape.base_war: generatif-*` 24 blok, data-shot Blok 4 B4-05/B4-06/B4-11 deklarasi, gate `base_war` + tes, skill map-timeline/story-and-shots/atlas-chronicle-engine, checklist, episode yaml. Integrasi render produksi belum selesai.

- **[DIGANTIKAN 2026-12-23 10:33 micro 20 km + blok skala 0,70 — riwayat, tidak berlaku] 2026-12-22 20:32 WIB — Micro zoom TERKUNCI 10 km.** Skipper: "Micro war perlu zoom in lagi deh" lalu memilih "10" (dari opsi 10/5 km). Micro 10 km menggantikan 30 km (B 16:05, sebelumnya 60 km); style base generatif terkunci 20:25, sungai Cannae khusus micro, unit/panah terkunci tidak berubah; region/tactical/war/world tidak berubah. Frame contoh Baghdad 10 km: tembok/atap kota terbaca besar (relevan castle war), kompas/inset parchment, inset micro = war, scale bar 2 km. Propagasi config `zoom_micro_km: 10` 24 blok + episode yaml, data-shot Blok 4 B4-09/B4-10 cam 10 km, gate `zoom_micro` (10 km; micro 30 lama = ERROR) + tes, skill map-timeline/story-and-shots/atlas-chronicle-engine, checklist. Posisi pasukan schematic [BELUM VERIFIED]; renderer blok titik micro + integrasi base generatif render produksi belum selesai.

- **2026-12-22 21:17 WIB — Subtitle A TERKUNCI plakat perkamen.** Skipper atas contact sheet subtitle A/B/C: "a ini bagus". A = plakat parchment semi-opaque gradasi krem alpha 238, garis ganda sepia, teks tinta Alegreya 40 px/1080p rata tengah, maks 2 baris × 42 karakter, bawah-tengah dengan tepi bawah 14 px di atas timeline scroll (1080p y_bawah=934, scroll_top=948); lebar mengikuti cue terpanjang + padding persis frame A, lebar tetap belum divonis. B klasik krem outline dan C tinta halo tidak dipilih; band cokelat ep1 hanya episode 1 apa adanya. Scope ep2+ semua level map + still, pengecualian kartu kutipan L27 tetap. Propagasi config `style.subtitle_terkunci` 24 blok + episode yaml, renderer `mapstyle/subtitle_plakat.py`, gate `subtitle_plakat` ERROR ep2+ + tes, skill map-timeline/story-and-shots/atlas-chronicle-engine/video-qa, checklist. Border sobekan plat buku + timeline scroll pada frame acuan belum dikunci oleh vonis ini; integrasi plakat ke frame final menunggu vonis border/timeline.

- **2026-12-22 21:26 WIB — Frame furniture TERKUNCI: border sobekan plat buku A, inset 272, legend sama inset, tanpa timeline.** Skipper "Oke lock" atas inset 272 (rekomendasi Kowalski dosis 300/272/240). Rangkaian: border A plat ikut tersobek fill luar putih murni (YouTube tanpa alpha) outline edge gradasi lembut 8px dalam/5px luar peak alpha 0.52 tinta (116,84,50) tanpa line/wash tepi, semua level map ep2+; timeline bar dihapus 21:19 "Pertama. Timeline bar hapus dulu" (scroll paper tidak dipakai, subtitle A dasar y=1032 menggantikan 14px di atas scroll); inset pojok kanan atas 272x154px/1080p (80% 340x192 satu faktor skala) jarak 32px tepi dalam border, parent asli, parchment bukan putih; legend B ringkas kontekstual hanya simbol dipakai shot, di bawah inset 20px, lebar persis inset, border persis inset (62,44,28) 3px tajam, parchment persis inset (237,208,159). Propagasi config style.frame_furniture_terkunci 24 blok + episode yaml, renderer mapstyle/frame_furniture.py, gate frame_furniture ERROR ep2+ + tes, skill map-timeline/story-and-shots/atlas-chronicle-engine/video-qa, checklist. Zoom micro saat itu 10 km [DIGANTIKAN 2026-12-23 10:33: micro 20 km terkunci]; integrasi border render produksi belum selesai; ep1 apa adanya.

- **2026-12-22 21:35 WIB — Subtitle A font 24 + world B parchment olive tanpa legend TERKUNCI.** Rangkaian: world parchment ditanya 21:30, A penuh vs B olive ditampilkan, Skipper 21:33 "B. Tapi tanpa legend", 21:34 "Oke", lalu "font subtitle dan ukuran box subtitlenya kecilkan sekitar 30%", 21:35 "Font buat 24" + "24 px". Subtitle A ep2+ semua level+still: Alegreya **24 px/1080p** menggantikan 40 px, box proporsional padding 26x9 line gap 5 radius 8 garis dalam inset 4, acuan cue 2 baris 396x71 px, dasar y=1032 tanpa timeline. World ep2+: **B parchment olive** (daratan olive-sage hue 58 land_sat_keep 0,62, laut krem hangat hue 42, wash watercolor muted wash_sat_keep 0,60 campur parchment 0,18) **tanpa legend**; A parchment penuh tidak dipilih, legend level lain tetap, region/tactical coloring tidak diubah. Propagasi config subtitle_terkunci + world_parchment_terkunci 24 blok + episode yaml, renderer subtitle_plakat.py + world_parchment.py + frame_furniture.py, gate subtitle_plakat (24px) + world_parchment ERROR ep2+ + tes, skill map-timeline/story-and-shots/atlas-chronicle-engine/video-qa, checklist. Label/wash world acuan masih ep1 1204-an, produksi ep2 digambar ulang data 1258; integrasi render final belum selesai; ep1 apa adanya.

- **[WASH DIGANTIKAN 2026-12-23 11:09 dosis +1, bukan HARD H3 — riwayat] 2026-12-22 21:38 WIB — Region 2000 A parchment penuh TERKUNCI.** Skipper 21:36 "Jika coloring dibuat parchment style juga gimana?" atas region; A penuh vs B olive ditampilkan, 21:38 Skipper memilih "A". Region ep2+: terrain tan/sepia (hue 36 shift 0,65 terrain_sat_keep 0,82), laut krem hangat hue 42, wash HARD H3 fill+border saturasi asli dipertahankan penuh (wash_sat_keep 1,00 campur parchment 0,00) hue dipertahankan, tekstur + grain halus; B olive tidak dipilih region, legend region tetap B ringkas 272, tactical coloring tidak diubah (belum dijawab), shield salib Abbasid/Mongol/Mosul data emblem lama tetap wajib diganti sebelum produksi. Propagasi config region_parchment_terkunci 24 blok + episode yaml, renderer region_parchment.py, gate region_parchment ERROR ep2+ + tes, skill map-timeline/story-and-shots/atlas-chronicle-engine/video-qa, checklist. Skipper 21:39 "Wash area dibuat lebih hard. Baik fill atau bordernya", dosis A lembut 0,45/0,28 vs H1 0,70/0,15 vs H2 0,85/0,08 vs H3 1,00/0,00 ditampilkan, 21:40 Skipper memilih "H3" — wash HARD H3 fill+border saturasi asli dipertahankan penuh, model gate A-parchment-penuh-wash-hard-H3 (wash lembut lama = ERROR). Acuan region2000-a-wash-hard-h3-20261222.png; integrasi render final belum selesai; ep1 apa adanya.

- **2026-12-22 21:43 WIB — Box subtitle A total lebar +30% TERKUNCI; world B tetap terkunci.** Skipper 21:42 atas world B subtitle font24: "Box subtitle besarkan kanan kiri masing masing 30%". Dua tafsir ditampilkan: A total lebar +30% box 396→515 px (tiap sisi +59 px), B tiap sisi +30% box 396→634 px (total +60%); 21:43 Skipper memilih "A". Subtitle A ep2+ semua level+still: font Alegreya tetap 24 px/1080p, tinggi box acuan tetap 71 px, dasar y=1032 tanpa timeline; lebar dasar mengikuti cue terpanjang + padding dasar lalu total lebar box ×1,30 simetris kanan-kiri (`lebar_box_faktor: 1.3`), bukan lebar tetap 515 px untuk semua cue. World B parchment olive tanpa legend tidak berubah dan tetap terkunci (21:33/21:34, ter-push 15b70fa). Propagasi config subtitle_terkunci 24 blok + episode yaml, renderer subtitle_plakat.py, gate subtitle_plakat ERROR ep2+ (faktor lama 1,0 = ERROR) + tes, skill map-timeline/story-and-shots/atlas-chronicle-engine/video-qa, checklist. Acuan world-b-subtitle-box-lebar-a-total30-20261222.png; integrasi render final belum selesai; ep1 apa adanya.

## Shield negara, river curve, border legend plakat subtitle, kota tanpa ring — TERKUNCI 2026-12-22 21:52 WIB, floral DIBATALKAN 22:07, legend sama box subtitle 22:08/22:10 WIB

Skipper: "Buat aturan shield negara juga. Riset dengan sungguh sungguh. Jangan sampai salah" + Abbasid shield "+" padahal Muslim + keterangan shield tidak perlu di legend + river bukan poligon tajam tapi curve + border legend dan inset floral (DIBATALKAN 22:07; legend kemudian sama seperti box subtitle 22:08/22:10, inset tetap polos) + ring kota penting dihapus.

- Bentuk shield = token UI peta, bukan klaim coat of arms historis. Charge/emblem hanya bila terverifikasi untuk entitas+tanggal itu, sumber tercatat di registry `SHIELD_NEGARA` (label_hierarki); ragu/tidak ada bukti = shield polos warna dinasti terdokumentasi atau warna wash pihak.
- Salib bukan default (bug lama draw_shield_kecil selalu salib); salib hanya kekuasaan Kristen yang salibnya teratestasi spesifik. Bulan sabit bukan penanda Muslim generik abad 12–13. Elang Saladin/Zengid tidak terkonfirmasi sumber sejarah, jangan digambar. Teks syahadat bukan glyph shield kecil.
- Contoh terkunci: Abbasid hitam polos (warna dinasti/banner), Mongol putih polos (tamga Hulagu teratestasi koin tetapi bentuk belum diverifikasi dari gambar koin — jangan dikarang), Mosul polos warna wash (1257 di bawah Badr al-Din Lu'lu' 1234–1259 bukan Zengid; emblem tidak terverifikasi). Entitas+tanggal dicek sebelum emblem.
- Ukuran shield TIDAK berubah oleh aturan emblem ini (koreksi Skipper 2026-12-22 21:59 sesudah frame contoh sempat membesarkannya): w/h caller lama dipertahankan (frame region 2000 contoh 50×61 px/1080p), tanpa garis dalam baru; yang berubah hanya field/charge terverifikasi.
- Legend tanpa entri Shield; ikon event city cakram kastel tanpa ring; ikon river kurva mulus.
- River semua level curve mulus (Chaikin pada centerline sumber di landscape), bukan poligon/garis patah tajam; jalur tidak dipindah dari data sumber.
- Border legend: SAMA SEPERTI BOX SUBTITLE (Skipper 2026-12-22 22:08 "Buat bordernya mirip subtitle border", 22:10 "sama seperti box subtitle?") — plakat perkamen sudut membulat radius 8, garis luar sepia (116,84,50) 2px, garis dalam inset 4px radius 6 alpha 140, gradasi krem (250,242,222)->(232,214,178), bayangan lembut; bukan floral (dibatalkan 22:07), bukan polos persegi tajam. Lebar legend tetap persis inset 272. Inset tidak diubah: polos persegi tajam 3px (62,44,28) parchment (237,208,159).
- Kota penting logo kastel cakram merah saja; ring dihapus seluruhnya.
- Gate `shield_river_floral` ERROR ep2+; config `style.shield_river_plakat_terkunci` 24 blok + episode yaml.

## Floral legend mirip border map tanpa sobek + subtitle naik 3 px — 2026-12-22 22:02 WIB

Skipper: "Floral pattern legend itu mirip border map kita. Tapi tanpa efek sobek" + "Posisi box subtitle naikan sedikit kira kira 3 px".

- Pattern border legend dan inset = rantai medali simpul teranyam berseling daun + sulur acanthus sudut + garis ganda sepia/emas, sekeluarga border map plat buku; persegi legend/inset tetap utuh, TANPA siluet/efek/gradasi sobekan. Sobekan hanya border frame map. Motif titik sederhana sebelumnya digantikan.
- Box subtitle A dinaikkan tepat 3 px/1080p: dasar plakat y=1032 -> **y=1029**; font 24, box A 515x71, posisi bawah-tengah, dan tanpa timeline tidak berubah.
- Propagasi renderer frame_furniture/subtitle_plakat, config 24 blok + episode yaml, gate subtitle_plakat (dasar_y_1080p=1029) + shield_river_floral (border_pattern) ERROR ep2+, skill map-timeline/story-and-shots/atlas-chronicle-engine/video-qa, checklist.

## Legend semula tanpa floral border — 2026-12-22 22:07 WIB

Skipper: "Tidak jadi. Legend seperti semula. Tanpa floral border" (menjawab frame floral legend + subtitle naik 3 px).

- Floral border legend/inset (21:52, pattern ditegaskan 22:02) DIBATALKAN. Border legend dan inset kembali semula: polos persegi tajam 3 px (62,44,28), parchment solid (237,208,159), lebar legend persis inset 272; tanpa pattern/floral/sobek.
- Yang TIDAK dibatalkan: subtitle naik 3 px dasar y=1029, shield negara terverifikasi/polos, legend tanpa entri Shield, river curve, ring kota penting dihapus.
- Propagasi renderer frame_furniture (draw_plain_border), config 24 blok + episode yaml (model border-polos, border_pattern polos-persegi-tajam-3px), gate shield_river_floral ERROR ep2+ menolak deklarasi floral, skill map-timeline/story-and-shots/atlas-chronicle-engine/video-qa, checklist.

## Legend border sama seperti box subtitle — 2026-12-22 22:08/22:10 WIB

Skipper: "Buat bordernya mirip subtitle border", ditegaskan "Tidak. sama seperti box subtitle?" (menjawab legend semula polos).

- Border legend = plakat box subtitle persis: sudut membulat radius 8, garis luar sepia (116,84,50) 2px, garis dalam inset 4px radius 6 alpha 140, gradasi krem (250,242,222)->(232,214,178), bayangan lembut offset 4 blur 4. Bukan floral, bukan polos persegi tajam. Lebar legend tetap persis inset 272, isi/posisi tidak berubah.
- Inset TIDAK diubah perintah ini: tetap polos persegi tajam 3px (62,44,28) parchment (237,208,159).
- Propagasi renderer frame_furniture (draw_subtitle_style_panel/draw_legend_panel), config 24 blok + episode yaml (border_pattern plakat-subtitle-radius8-garis-ganda-sepia, inset_border_pattern polos-persegi-tajam-3px), gate shield_river_floral ERROR ep2+ menolak legend floral/polos lama, skill map-timeline/story-and-shots/atlas-chronicle-engine/video-qa.

## Font river/sea presisi — TERKUNCI 2026-12-22 22:12 WIB

Skipper: "Sekarang letak font river dan font sea tolong dibuat lebih presisi". Ukuran font river/sea TIDAK berubah; yang dipresisikan hanya letaknya.

- Sungai: label dicari di banyak kandidat sepanjang busur centerline dan di DUA sisi garis, bukan hanya tengah busur. Sudut mengikuti rentang teks (fit lokal/PCA), segmen paling lurus dipilih, garis sungai tidak boleh memotong footprint glyph, jarak glyph ke centerline konstan (sekitar 6 px di 1080p), tabrakan dihitung pada poligon miring terhadap label kota/negara, shield, legend, inset, subtitle, dan label river/sea lain, dan seluruh label wajib di area aman di dalam border. Format "Nama R." wajib; label tanpa garis terlihat tidak ditampilkan.
- Laut: footprint teks + dua garis ombak adalah satu kesatuan. Bila mask darat tersedia, footprint wajib di air dan jarak ke pantai dimaksimalkan; anchor/sumbu dari data-shot adalah titik awal dan digeser secukupnya bila menyentuh darat. Seluruh footprint di area aman dan bebas tabrakan. Ombak digambar sejajar sumbu teks dengan offset tegak lurus yang benar pada sudut miring.
- Renderer: `mapstyle/label_hierarki.py` `tempat_label_sungai`/`tempat_label_laut` (+ konstanta `LABEL_RIVER_SEA_PRESISI`); region/tactical memasok land mask + kotak hindari + area aman, war memasok kotak hindari + area aman. Config `style.label_river_sea_presisi_terkunci` model `presisi-segmen-lurus-dua-sisi-footprint-air` di 24 blok + episode yaml; gate `label_river_sea_presisi` ERROR ep2+ menolak config/deklarasi `river_label_style`/`sea_label_style` yang menyimpang.
- Acuan visual: `~/workspace/your_files/region2000-label-river-sea-presisi-20261222.png` + contact sheet sebelum/sesudahnya. Pada acuan itu Dicle R. dipindah ke garisnya menuju Mosul, Tigris dilengkapi "R.", Gharraf Canal R. tidak lagi menabrak ABBASID, Talkeh R. tidak terpotong border, dan PERSIAN GULF pindah dari darat ke air teluk. Episode 1 apa adanya.

## Revert river, sea presisi disimpan — TERKUNCI 2026-12-22 22:24 WIB

Skipper atas acuan font river/sea presisi: "Revert untuk river. Untuk sea simpan". Bagian sungai pada seksi 22:12 di atas DIBATALKAN; bagian laut tetap berlaku penuh.

- Sungai kembali cara lama: anchor tengah panjang busur, sudut dari jendela busur ±70 px, offset tegak lurus 0,55× tinggi layer, kandidat fraksi 0,5/0,42/0,58/0,35/0,65/0,28/0,72 dipilih bebas tabrakan kota/label. Tidak ada lagi kandidat dua sisi/segmen lurus/jarak glyph konstan/poligon miring/area aman untuk label sungai. Format "Nama R." dan river curve tetap.
- Laut tetap presisi: footprint teks+ombak wajib di air bila mask ada, jarak pantai dimaksimalkan, anchor data-shot digeser secukupnya, area aman, bebas tabrakan.
- Renderer `tempat_label_sungai` dihapus, `draw_label_sungai` lama dipulihkan; `tempat_label_laut`/`LABEL_SEA_PRESISI` dipertahankan. Config `style.label_sea_presisi_terkunci` model `presisi-footprint-di-air-river-anchor-tengah-busur` 24 blok + episode yaml; gate `label_sea_presisi` ERROR ep2+ menolak deklarasi river presisi maupun sea tidak presisi.
- Acuan visual: `~/workspace/your_files/region2000-river-revert-sea-presisi-20261222.png` (label river piksel lama utuh, PERSIAN GULF di air). Episode 1 apa adanya.

## Region inset world, border inset sama legend/subtitle — TERKUNCI 2026-12-22 22:24 WIB

Skipper: "Di map region berikan inset map world. Bordernya sama dengan border legend dan subtitle".

- Region sekarang punya inset parent **world** pojok kanan atas 272x154 px/1080p, jarak 32 px dari tepi dalam border (x1560..1832 y80..234), isi world coloring terkunci B parchment olive + kotak merah wilayah region + titik pusat + tab WORLD. Sebelumnya region tanpa inset, slot kanan atas hanya legend.
- Border inset SAMA seperti legend/subtitle: plakat perkamen sudut membulat radius 8, garis luar sepia (116,84,50) 2px, garis dalam inset 4 radius 6 alpha 140, gradasi krem, bayangan lembut. Bukan polos persegi tajam lagi (keadaan 22:10 digantikan), bukan floral. Border inset tactical/war/micro disamakan plakat subtitle juga supaya satu bahasa furniture; parent tactical=region, war=tactical asli, micro=war.
- Legend region pindah tepat di bawah inset (jarak 20 px, lebar persis inset 272, border sama); tingginya dipadatkan acuan 100 px (dari 144) supaya stack inset+legend y80..354 tidak menutup shield Mongol di bawahnya. Isi/font legend tidak berubah.
- Propagasi renderer `frame_furniture` (`draw_inset_panel`/`draw_inset_border`/`INSET_PARENT`), config `style.region_inset_world_terkunci` + `inset_border_pattern` plakat di 24 blok + episode yaml, gate `region_inset_world` ERROR ep2+ (config/deklarasi region_inset menyimpang) + gate `shield_river_floral` menolak inset polos lama, skill map-timeline/story-and-shots/atlas-chronicle-engine/video-qa, checklist.
- Acuan visual: `~/workspace/your_files/region2000-inset-world-20261222.png` (base river-revert + sea-presisi) + contact sheet sebelum/sesudah + zoom. Label/wash world acuan masih ep1; produksi ep2 digambar ulang data 1258. Episode 1 apa adanya.

## Legend region dilebarkan 304 — 2026-12-22 22:31 WIB

Skipper atas acuan region inset world: "Untuk lebar dari legend map di region ini. Lebarkan sedikit. Agar bagian bawah tidak terlalu nempel dengan logo logo".

- Legend region saja: lebar 272 -> **304 px/1080p**, melebar ke kiri, tepi kanan tetap sejajar inset world (x1528..1832, y254..354). Level lain lebar legend tetap persis inset 272; inset tidak berubah.
- Isi legend digeser naik (title 32, baris 27) dan padding bawah diperlega supaya logo baris bawah (Event city/River) tidak terlalu nempel border bawah; tinggi tetap 100 px sehingga stack inset+legend tetap y80..354 dan tidak menutup shield Mongol di bawahnya. Isi/font/border plakat subtitle tidak berubah.
- Propagasi renderer `frame_furniture` (`REGION_LEGEND_W=304`, `legend_rect/draw_legend_panel(level='region')`), config `region_inset_world_terkunci.legend_lebar_px_1080p=304` 24 blok + episode yaml, gate `region_inset_world` ERROR ep2+ menolak config/deklarasi legend region 272 lama, skill map-timeline/story-and-shots/atlas-chronicle-engine/video-qa, checklist.
- Acuan visual: `~/workspace/your_files/region2000-inset-world-legend-tinggi112-20261222.png` + contact sheet sebelum/sesudah + zoom. Episode 1 apa adanya.

## Koreksi legend region ke bawah, bukan samping — 2026-12-22 22:34 WIB

- Skipper mengoreksi entri 22:31 di atas: "Lah? Ke bawahnya. Bukan sampingnya". Lebar legend region **tetap 272 px/1080p persis inset** kedua tepi sejajar (304 px samping dibatalkan); yang ditambah **tinggi 100 -> 112 px ke bawah** (x1560..1832, y254..366), baris 27 -> 30 px, supaya logo baris bawah tidak terlalu nempel border bawah. Shield Mongol di bawahnya (atas y372) tidak tertutup.
- Propagasi renderer `frame_furniture` (`REGION_LEGEND_W=272`, `REGION_LEGEND_TINGGI_ACUAN=112`, `legend_rect(level='region')` tinggi acuan 112), config `region_inset_world_terkunci.legend_lebar_px_1080p=272` + `legend_tinggi_px_1080p=112` 24 blok + episode yaml, gate `region_inset_world` ERROR ep2+ menolak lebar 304/tinggi 100 lama, skill map-timeline/story-and-shots/atlas-chronicle-engine/video-qa, checklist. Acuan region2000-inset-world-legend-tinggi112-20261222.png.

## Judul atas region babak + arc + nama blok — TERKUNCI 2026-12-22 22:41 WIB

Skipper: "di bagian atas region map ada babak, arc dan block name... judul atasnya Act 2. Baghdad: the fall of baghdad... Aturan namanya di lock gitu ya".

- Aturan nama persis `Act {babak}. {Arc}: {Nama blok}`, contoh terkunci Act 2. Baghdad: The Fall of Baghdad. Babak angka Arab; arc benang cerita; nama blok gerakan/peristiwa spesifik; tanpa nomor blok/rentang tahun/judul babak puitis di judul atas (judul babak tetap selingan jeda napas); kapitalisasi data apa adanya, tanpa title-case otomatis.
- Plakat atas-kiri x88 y36 tinggi64/1080p, lebar teks+padding32, kanan maks x1528 sebelum inset world, AlegreyaSC-Bold 34px menyusut min24px, plakat sama box subtitle/legend/inset, zona judul keep-out label. Scope region ep2+ saja, episode 1 apa adanya; menggantikan aturan lama nama babak tidak tampil di frame biasa khusus judul atas region.
- Propagasi renderer frame_furniture judul_atas_region/draw_judul_atas_region, config 24 blok + episode yaml, data-shot blok04 judul_atas, gate judul_atas_region ERROR ep2+ + tes positif/negatif, skill map-timeline/story-and-shots/atlas-chronicle-engine/video-qa, checklist. Acuan region2000-judul-atas-act2-baghdad-20261222.png.

## Tiga perubahan judul atas + font legend/inset — TERKUNCI 2026-12-22 22:49–22:53 WIB

Skipper: "Tambahkan tahun fall of baghdad (1293)" (22:49) + border judul style referensi plat buku ornamental lalu letakkan di center (22:51) + "font dari legend dan inset samakan dengan font subtitle. Tapi sizenya sesuaikan. Jadi 3 perubahan ini lakukan" (22:53). Menggantikan posisi/bentuk judul atas 22:41 (atas-kiri plakat polos tanpa tahun); aturan babak+arc+blok tetap.

- **Format nama baru: `Act {babak}. {Arc}: {Nama blok} ({tahun})`.** Contoh: **Act 2. Baghdad: The Fall of Baghdad (1258)**. Tahun = tahun peristiwa blok itu dari data, tanggal ditulis jujur — perintah menyebut 1293, tetapi Baghdad jatuh 1258, jadi contoh/data Baghdad memakai 1258; tahun tinggal diganti dari data untuk blok lain. Tanpa nomor blok/rentang tahun/judul babak puitis; kapitalisasi apa adanya.
- **Border judul divider acanthus referensi Skipper 23:02 ("Pakai ini saja"), di CENTER atas:** ornamen simetris sepia-emas di **atas teks seperti semula**, bagian **bawah hanya garis lurus divider** (ornamen/cermin bawah dihapus, perintah Skipper 23:06 "Bagian bawah sisakan garis aja. Bagian atas seperti itu"), **tanpa border samping dan tanpa panel persegi** (panel scroll sudut 22:51 dan opsi pita tidak dipakai). Aset ornamen digenerate **sekali** sebagai karya original (`mapstyle/assets/divider-acanthus-sepia.png`, bukan salinan gambar referensi), teks + posisi dirakit **code di engine** (`draw_divider_title_panel`) supaya berulang persis tiap blok. Pusat x960/1080p, y8, tinggi 102 px, lebar teks + padding 90 px tiap sisi, tepi kanan maks x1528 sebelum inset world, font AlegreyaSC-Bold 34 px menyusut min 24 px, halo krem lembut hanya di belakang baris teks. Zona judul center adalah keep-out label peta produksi (label digeser, bukan judul digeser dari center). Acuan judul saja: `border-judul-divider-atas-garis-bawah-20261222.png`.
- **Font legend + inset SAMA Alegreya seperti subtitle, size disesuaikan:** subtitle Alegreya Regular 24 px (tidak berubah), legend judul Alegreya Bold 19 px, legend label Alegreya Medium 18 px, tab inset Alegreya Bold 15 px. Bukan Alegreya Sans lagi, bukan 24 px semua. Renderer `frame_furniture.furniture_font()` + konstanta `LEGEND_TITLE_FONT_PX=19`/`LEGEND_LABEL_FONT_PX=18`/`INSET_TAB_FONT_PX=15`.
- Scope region ep2+ untuk judul; font legend/inset berlaku furniture ep2+. Episode 1 apa adanya.
- Renderer `mapstyle/frame_furniture.py` `judul_atas_region(babak, arc, blok, tahun)`/`draw_judul_atas_region()`; config `style.judul_atas_region_terkunci` model `act-arc-blok-tahun-divider-acanthus-atas-garis-bawah-center` + `style.font_legend_inset_terkunci` model `alegreya-sama-subtitle-size-disesuaikan` di 24 blok + episode yaml; deklarasi data-shot `judul_atas {babak, arc, blok, tahun, teks}`; gate `judul_atas_region` + `font_legend_inset` ERROR ep2+.
- Acuan visual: `~/workspace/your_files/region2000-judul-center-ornamental-tahun-font-alegreya-20261222.png` + contact sheet sebelum–sesudah/zoom-nya.

## Lima level map terkunci, tactical apply region — TERKUNCI 2026-12-22 23:09 WIB

Skipper: "Setelah ini kunci region map. Tactical map apply ini semua juga. Setelah itu update semua repo berkaitan dengan world map terkunci, region map terkunci, tactical map terkunci, war map, dan micro map".

- **Satu paket furniture semua level:** border sobekan plat buku A fill luar putih, judul atas divider acanthus (ornamen atas, bawah garis saja) center `Act {babak}. {arc}: {blok} ({tahun})`, subtitle A plakat Alegreya 24 dasar y1029, inset parent asli 272x154 kanan atas border plakat subtitle, legend B ringkas 272 di bawah inset font Alegreya tanpa entri Shield, tanpa timeline bar.
- **World:** B parchment olive, tanpa legend/inset. **Region 2000:** A parchment penuh wash dosis +1 gradasi [HARD H3 digantikan 2026-12-23 11:09], inset WORLD, legend 272x112, shield polos terverifikasi, river anchor tengah, sea presisi, tanpa ring. **Tactical 1000:** apply semua paket region (parchment/wash, border, judul, inset REGION, legend, font, subtitle, shield polos, tanpa ring); banner hanya region+tactical [digantikan 2026-12-23 09:26]; camp/event kecil hanya tactical+war. **War 350:** base generatif gaya micro + moving code, inset TACTICAL. **Micro 20 km:** base generatif Cannae + moving code blok skala 0,70, inset WAR kanan atas [menggantikan micro 10, 2026-12-23 10:33/10:34].
- Acuan: contact-sheet-lima-level-terkunci-20261222.png + frame final per level (world/region/tactical/war/micro10-terkunci-final-20261222.png, tactical1000-apply-region-terkunci-20261222.png).
- Propagasi: config `style.lima_level_terkunci` model `lima-level-terkunci-region-final-tactical-apply-region` 24 blok + episode yaml, gate `lima_level` ERROR ep2+ (menolak micro 10 lama), renderer `frame_furniture.LIMA_LEVEL_TERKUNCI` + alias judul_atas, skill map-timeline/story-and-shots/video-qa/atlas-chronicle-engine, checklist.
- Belum selesai, jangan diklaim: integrasi renderer produksi base generatif war/micro, dot-block micro, border sobekan, inset parent geografi asli; posisi pasukan/jalan schematic BELUM VERIFIED; kompas/scale bar belum seragam final; timing legend belum divonis.

## Regrading warna map acuan war/micro — TERKUNCI 2026-12-22 23:19 WIB

Skipper membalas contact sheet lima level terkunci: "Regrading warna mapnya. Acuannya adalah war map dan micro map".

- **Acuan:** war 350 + micro 10 saat itu [DIGANTIKAN: zoom micro 20 km, Skipper 2026-12-23 10:33], tidak digrade ulang. **Digarde:** world/region/tactical ke tan-sepia hangat war/micro — B turun kuat, G turun sedang, saturasi + kontras naik lembut. Parameter terkunci: gain R 0,985 G 0,94 B 0,855 (biru-dominan 0,93, skala biru 0,18), sat boost 0,18 berkurang pada piksel jenuh, kontras 1,06 pivot 0,65, luar plat putih dilindungi.
- **Pembeda dipertahankan:** teal Abbasid tetap hijau-dominan, pink Zengid tetap merah-dominan, olive world tetap terbedakan dari laut krem; sungai/teal biru-dominan dilindungi sebagian; tinta label + titik merah kota tetap terbaca; plakat subtitle/legend/border+tab inset dilindungi; isi inset parent ikut digrade (world di region, region di tactical, tactical di war; war di micro sudah acuan).
- **Median terukur** (eksklusi putih + teks gelap, metode sama sebelum/sesudah): world (237,222,187)->(239,211,157), region (228,217,189)->(230,206,160), tactical (230,220,194)->(232,210,165), acuan war (235,206,157), micro (236,210,163). Frame 1920x1080, sudut luar putih.
- **Hanya warna map berubah:** zoom world/region2000/tactical1000/war350/micro10 (micro kini 20 km, Skipper 2026-12-23 10:33 — lihat seksi vonis micro 20 di akhir), inset parent, legend 272, subtitle Alegreya 24 y1029, judul divider, shield polos terverifikasi, river curve, kota tanpa ring, sea presisi, border sobekan plat buku tetap.
- Propagasi: renderer `mapstyle/regrading_war_micro.py`, config `style.regrading_war_micro_terkunci` model `regrading-acuan-war-micro-tan-sepia` 24 blok + episode yaml, gate `regrading_war_micro` ERROR ep2+ (menolak tanpa regrading/model lama), skill map-timeline/story-and-shots/video-qa/atlas-chronicle-engine, checklist. Acuan: contact-sheet-lima-level-regrading-20261222.png + contact-sheet-sebelum-sesudah-regrading-20261222.png.
- Belum selesai, jangan diklaim: integrasi render produksi block_engine masih layout ep1 (fungsi grade + gate tersedia, jalur render produksi belum memakai grade ini); label ZENGID Mosul masih salah entitas 1257 (Lu'lu').

## Sea region lama — DIGANTIKAN (riwayat kunci 2026-12-22 23:24 WIB, bukan aturan aktif)

> DIGANTIKAN: sea aktif episode 2+ = wash kebiruan lembut region+tactical dan sea world D tonality land micro; satu sumber `skills/map-timeline/ATURAN-AKTIF.md` baris World + Region/tactical coloring. Seksi ini riwayat.

Skipper membalas contact sheet lima level regrading: "Bagian sea di region samakan warnanya dengan sungai di war map".

- **Warna:** sea region (Mediterania/Persian Gulf/Dead Sea) = (212,197,164), median ribbon sungai Tigris war350 terkunci regrading; krem terang lama ~(240,220,178) diganti. Recolor skala luminansi, tekstur/kontur sea tetap.
- **Tidak berubah:** label sea, garis pantai/kontur, wash pink pesisir, furniture/border/subtitle/legend, inset world (perintah hanya sea region); kunci lain tetap.
- **Mask jujur:** produksi land mask asli; frame contoh polygon pantai kira-kira + terang sea, bukan mask produksi.
- Propagasi: renderer `mapstyle/sea_region.py`, config `style.sea_region_terkunci` model `sea-region-warna-sungai-war` 24 blok + episode yaml, gate `sea_region` ERROR ep2+, skill map-timeline/story-and-shots/video-qa/atlas-chronicle-engine, checklist. Bukti frame: median sea inti (246,224,182)->(213,198,165), diff luar polygon sea 0; acuan contact-sheet-sea-region-sungai-war-20261222.png.

## Judul skala 90% di bawah border + sea kebiruan region/tactical (Skipper 2026-12-22 23:26 + 23:29-23:30)

Skipper: "Di tactical juga. Kunci." (23:26) lalu judul scale lebih kecil 10% dan letakkan judul mengikuti border agar tidak bertumbukan dengan border peta + "Sea kebiruan." (23:29-23:30). **Judul:** skala 0,90 menyeluruh dari judul divider sebelumnya — font AlegreyaSC-Bold 34->31 px, tinggi rect 102->92 px, padding 90->81 px, ornamen 48->43 px, pusat teks/garis diskala (63/86,4 px dari tepi rect) — dan digeser dari y8 (ornamen bertumbukan border floral atas di frame region2000-sea-sungai-war) ke **y62/1080p, di bawah tepi dalam border floral atas (~y56 terukur)**: ornamen y62-105, pusat teks y~126, garis bawah y~148, rect contoh Act 2 terukur x585-1335 y62-154, center tetap x960, tepi kanan maks x1528 sebelum inset x1560. Ornamen+teks+garis utuh di dalam area peta, tidak menyentuh border. Format tetap `Act {babak}. {arc}: {blok} ({tahun})`; prolog/epilog tanpa Act/arc: `Prologue: {blok} ({tahun})` / `Epilogue: {blok} ({tahun})`. Zona judul keep-out label: label kota/sungai di rect judul digeser ke bawah garis (contoh Maragheh region + Kirkuk tactical ke y172), bukan ditimpa judul. Renderer `mapstyle/frame_furniture.py` (`draw_judul_atas_region`/`draw_judul_atas_prolog_epilog`, konstanta `JUDUL_ATAS_REGION_SKALA/Y/TINGGI/FONT_PX/PADDING_X`), config `style.judul_atas_region_terkunci` model `act-arc-blok-tahun-divider-acanthus-atas-garis-bawah-center-skala90-bawah-border` skala 0.9 y_1080p 62 di 24 blok + episode yaml, gate `judul_atas_region` ERROR ep2+ menolak model skala lama y8 dan deklarasi teks menyimpang (Act maupun Prologue/Epilogue diterima persis format).
**Sea kebiruan:** menggantikan sea region = warna sungai war (212,197,164) 23:24. Sea **region DAN tactical** = **(172,196,201) pale blue-grey** sekeluarga parchment (B>R jelas), label sea biru (PERSIAN GULF) tetap terbaca, tekstur/kontur sea dipertahankan lewat recolor skala luminansi; label sea, garis pantai/kontur gelap, wash pink pesisir, furniture/border/subtitle/legend tidak berubah. **Inset parent ikut kebiruan bila sea-nya tampak** (inset adalah peta parent asli: inset world di region, inset region di tactical; tab inset utuh). Frame contoh tactical Baghdad map utama daratan semua — sea tidak tampak di map utama, sea-nya hanya di inset region, dicatat jujur bukan diklaim ada sea tactical utama. World/war/micro frame tidak diubah perintah ini. Mask dari pemanggil: produksi land mask asli, frame contoh polygon pantai kira-kira + kriteria terang sea (inset: mask laut sumber world / polygon region diskala ke inset), bukan mask produksi. Renderer `mapstyle/sea_region.py` (`recolor_sea_kebiruan`, bobot mode region/inset), config `style.sea_region_terkunci` model `sea-kebiruan-pale-blue-grey-region-tactical` warna [172,196,201] level [region, tactical] di 24 blok + episode yaml, gate `sea_region` ERROR ep2+ menolak model sungai-war lama/krem lama dan deklarasi sea_region_style/sea_style/sea_tactical_style menyimpang. Acuan region2000-judul-skala90-sea-kebiruan-20261222.png + tactical1000-judul-skala90-sea-kebiruan-20261222.png + contact-sheet-judul-skala90-sea-kebiruan-20261222.png (median sea inti region (246,224,182)->(175,197,201), inset world (243,214,159)->(173,197,200), inset region di tactical (232,228,209)->(184,203,203); frame 1920x1080 sudut luar putih). Hanya dimensi skala/posisi judul + warna sea yang berubah; kunci lain tetap. Label ZENGID Mosul masih salah entitas 1257 (Lu'lu'), tetap catatan terbuka, tidak beres oleh perubahan ini.
**Update sea lembut penuh + world parchment (Skipper 2026-12-22 23:40-23:43):** bercak keputihan tidak rata dekat subtitle/legend adalah patch clone persegi rantai frame contoh lama -- cacat, wajib bersih; produksi redraw dari data, patch persegi tidak boleh terbaca. Sea fill dilembutkan dikit (172,196,201)->**(188,206,209)** dan dibuat **penuh** di dalam mask (lubang krem/putih tekstur ikut terisi, hanya tinta gelap label sea + garis pantai/kontur dipertahankan, tekstur dikompresi rata), model `sea-kebiruan-lembut-penuh-region-tactical`, level **[world, region, tactical]** -- world parchment B olive sea-nya ikut kebiruan lembut penuh konsisten inset world di region. Median sea region (246,224,181)->(188,206,209), lubang krem dalam mask 113260->3693 dari 128799; world (245,216,160)->(188,206,209); inset world (188,206,209), inset tactical (192,208,209). Acuan region2000-sea-lembut-penuh-20261222.png + tactical1000-sea-lembut-penuh-20261222.png + world-parchment-sea-lembut-penuh-20261222.png + contact-sheet-sea-lembut-penuh-20261222.png. Gate `sea_region` menolak model/warna lama.

**Update sea wash opacity (Skipper 2026-12-22 23:50-23:52):** "Iya lembut tapi opacitynya kurangin dikit dan dibuat wash fill bukan solid fill" + cek fill laut. Sea world+region+tactical kini **wash cat air, bukan solid**: pigmen (172,199,217), opacity rata-rata **0,75** (variasi frekuensi rendah deterministik +-0,10 + pooling pigmen dekat pantai), tekstur parchment tembus (std luminansi inti sea region 6,15 solid -> 11,57 wash), hasil median region **(189,205,209)** B>R, inset world (190,203,202), inset tactical (190,207,215), world (191,204,203). Cek fill: cakupan tetap penuh di dalam mask -- 93,8% piksel terang sea B>=R, sisa krem 4,46% adalah highlight tekstur/tepi pantai (Dead Sea polygon contoh memuat tepi darat 15,9%, produksi land mask asli), label PERSIAN GULF terbaca. Model `sea-kebiruan-lembut-wash-opacity-region-tactical`, gate `sea_region` menolak model solid penuh lama. Acuan region2000-sea-wash-opacity-20261222.png + tactical1000-sea-wash-opacity-20261222.png + world-parchment-sea-wash-opacity-20261222.png + contact-sheet-sea-wash-opacity-20261222.png.

## Micro denah castle — bentuk TERKUNCI 2026-12-22 23:33 WIB

Skipper: "Micro denah castle", meneruskan kandidat 20:38 "20km. Tapi castle jangan berbentuk seperti itu. Building ada seperti denah".

- **Yang dikunci: bentuk.** Castle/building micro = denah datar tampak atas (footprint dinding keliling, menara persegi, gerbang, blok atap/footprint bangunan, jalan, jembatan datar), bukan kastel piktorial 3D/menara berdiri frame micro10 lama. Berlaku di zoom micro berapa pun.
- **Zoom micro:** [DIGANTIKAN 2026-12-23 10:33: micro 20 km terkunci + blok skala 0,70] saat itu kunci 10 km (e49cefa), frame contoh denah 20 km dilabeli di contact sheet, bukan vonis zoom baru dan tidak mengubah config/gate zoom.
- **Frame:** micro-baghdad-denah-castle-20261222.png 1920x1080 sudut luar putih, furniture terbaru (judul divider center skala 90% di bawah border, inset WAR 272x154 kanan atas, legend Alegreya tanpa Shield, subtitle A Alegreya 24 y1029, border sobekan plat buku), blok wash titik kecil + panah gradasi A. Contact sheet sebelum/sesudah: contact-sheet-micro-denah-castle-20261222.png.
- Propagasi: config `style.castle_micro_terkunci` model `denah-datar-tampak-atas-footprint-dinding-menara-persegi-gerbang-blok-atap-jalan` 24 blok + episode yaml, data-shot Blok4 B4-09/B4-10 `castle_style`, gate `castle_micro` ERROR ep2+ (piktorial/deklarasi menyimpang/zoom bukan 10 ditolak) + tes, skill map-timeline/story-and-shots/video-qa/atlas-chronicle-engine, checklist.
- Posisi pasukan schematic BELUM VERIFIED; integrasi renderer denah castle ke render produksi belum selesai (frame contoh code di atas base denah generatif).

## Koreksi sea wash: masking selection land mask base (Skipper 2026-12-22 23:52-23:56, konsul Sonnet)

- Skipper mempertanyakan fill laut yang dipaksa, bukan code map dasar yang diubah biru; lalu memerintahkan konsul Sonnet dan fix. Sonnet mengonfirmasi: sea wash harus layer `render_base()` memakai land mask asli, recolor frame jadi tidak boleh jalur produksi, gate string saja tidak cukup.
- Fix: `mapstyle/sea_region.py` kini konstanta + `sea_wash_cfg()` + `sea_wash_layer(land_mask)` (selection persis `~land`, alpha darat 0, opacity laut terbuka 0,75, pooling distance-transform pantai asli); `mapstyle/kit.py:render_base(sea_wash=..., diag=...)` menggambar wash sebelum garis pantai + paper_texture + label/furniture, halo krem mati saat wash aktif. Region/tactical di `block_engine.py` meneruskan config ep2+; war/micro acuan + ep1 tanpa config tidak berubah. Fungsi `recolor_sea_region`/`bobot_sea_terang` dihapus.
- World ep2 asetnya masih TODO: builder base world wajib memakai `sea_wash_layer()` dari raster land mask asli (Natural Earth/DEM) sebelum label, bukan recolor PNG jadi.
- Model config `sea-wash-masking-selection-land-mask-base` 24 blok + episode yaml; gate `sea_region` menolak model fill paksa lama; tes masking selection (alpha darat 0, laut terbuka 0,75, pooling, median B>R, recolor tidak ada).

### Empat perbaikan Opus (Skipper 2026-12-23 00:01, konsul Opus)

Skipper: world laut tidak kebiruan tapi berwarna+grading seperti micro; cara fill sea region/tactical salah; warna berbeda dekat box subtitle/legend salah masking lagi; border judul atas ditinggikan karena seperti di-scale ke bawah. Konsul Opus (brief+jawaban `produksi-1258/loop-micro-war/brief-opus-empat-perbaikan-20261223.md` + `opus-empat-perbaikan-20261223.md`): (1) [DIGANTIKAN sea world D tonality land micro 2026-12-23] World sea grading micro lama — inti sungai micro terukur Kowalski (212,195,163), pigmen wash world (201,185,157) opacity 0,75, `sea_wash_cfg(level='world')`, level kebiruan hanya region+tactical, inset WORLD ikut parent world asli. (2) Sea region/tactical jalur Sonnet benar: masking selection ~land land-mask asli di `render_base` sebelum pantai/tekstur/label/furniture; fill paksa frame jadi/polygon kira-kira/heuristik warna dilarang. (3) Bercak dekat subtitle/legend = tambalan clone + `harmoniskan_patch` di frame final (selection warna mengenai plakat krem); produksi wajib render dari base/data, builder tidak boleh membuka PNG frame contoh, tidak ada patch/harmonisasi sesudah furniture; bukti diff dengan/tanpa furniture = 0 di luar rect furniture+12px. Frame contoh rantai lama yang bercaknya terbakar tidak diklaim bersih — dibersihkan hanya dengan render ulang dari data (integrasi render produksi masih terbuka). (4) Judul atas ditinggikan: ornamen 43->58px aspek aset 1200x137 dijaga (resize non-uniform lama penyebab gepeng), rect tinggi 92->108 y62-170, pusat teks dy79, garis dy102,4, font31/padding81/skala horizontal 0,90/y62 tetap, keep-out label y62-182. Config 24 blok + episode yaml, gate `sea_region` menolak world kebiruan lama, gate `judul_atas_region` menolak model/tinggi gepeng lama.


## Perbaikan repo sesudah review skill editor — 2026-12-23

Skipper: "Oke perbaiki repo punya kita" sesudah review atlas dengan skill
editor (±7,5/10 dokumen+frame). Polish sebelum assembly adalah pilihan
produksi Skipper (assembly langsung membuat proses lama; kunci visual di
depan supaya produksi cepat), bukan kesalahan urutan.

- Gate QC piksel `mapstyle/pixel_qc.py`: frame hasil render diperiksa
  pikselnya (diff furniture, tabrakan label, sisa ring, patch keputihan,
  sudut putih, shield polos berpattern), bukan hanya deklarasi config.
- ZENGID/Mosul 1257 dikoreksi data: deny `not_after` 1233 + override
  MOSUL 1251-1259; snapshot eksternal tetap bernama lama, koreksi lapisan
  repo saja.
- `skills/map-timeline/ATURAN-AKTIF.md` indeks aturan aktif anti-basi.
- Beat map Blok 4 terukur (314 kata, estimasi 145,73 dtk, cue 0 = audio
  masih kertas) sebagai diagnosis pra-VO, bukan gerbang/aturan; editing
  taste tetap [usulan uji, BUKAN aturan].
- Belum beres: integrasi render produksi base/data kita dan klip Blok 4
  bersuara untuk vonis Skipper.

## Vonis MOSUL — 2026-12-23 06:02 WIB

Skipper: "MOSUL oke, warna wash lama dipertahankan. Commit perubahan
lokalnya." Label MOSUL menggantikan ZENGID yang salah entitas untuk
1257 (Mosul di bawah Badr al-Din Lu'lu' 1234-1259), shield polos.
Warna wash lama dipertahankan sesuai vonis ini — bukan kunci warna
baru yang terpisah dari vonis. Override Mosul disambungkan ke 24
config episode 2 (`polity_override_file: data/polity-override.json`).
Acuan: `~/workspace/proactivity/region2000-mosul-fix-20261223.png` +
`~/workspace/proactivity/crop-mosul-sebelum-sesudah-20261223.png`.
Commit atas perintah Skipper; push paket kunci atas perintah Skipper 2026-12-23 07:22 (HEAD 2fbdc84).

## Vonis world tanpa border oval — 2026-12-23 06:13 WIB

Skipper memvonis "Oke" atas frame
`~/workspace/your_files/world-tanpa-border-oval-20261223.png`
sesudah perintahnya 06:02 WIB: "Peta dunia ada border oval.
Hilangkan border ovalnya dan jadikan bkrder dian sisa warnanya
menajdi satu". Border oval (tepi globe Robinson) dihilangkan dan
warna laut menyatu satu sampai tepi frame: selection sea wash
world `~land` seluruh frame dari land mask asli renderer
(`mapstyle/sea_region.py`), meridian tepi lon ±180 tidak
digambar (`render(..., tanpa_border_oval=True)`), bukan masking/
fill paksa di atas PNG jadi. Kunci lama utuh: B parchment olive,
laut tan-abu grading micro tidak kebiruan, tanpa legend/inset.
Config 24 blok + episode yaml
`sea_region_terkunci.world_border_oval =
"tidak-ada-laut-menyatu-satu-sampai-tepi-frame"`; gate
`sea_region` menolak deklarasi border oval ep2+. Inset WORLD di
region tidak membawa border oval (equirect), tidak diubah.
Label/wash world masih data ep1 1204; produksi ep2 redraw 1258.
Commit atas vonis ini; push paket kunci atas perintah Skipper 2026-12-23 07:22 (HEAD 2fbdc84).

## Vonis sea world D — 2026-12-23 07:04 WIB

Skipper memilih "D": sea world persis tonality land micro.
Koreksinya 06:58 WIB: "Acuannya bykan sungai micro. Tapi land
micro." Acuan land micro terukur (245,217,169), hasil sea D
terukur (242,215,167), pigmen wash (248,219,170) opacity 0,75
di layer sea wash dari land mask asli, tetap tidak kebiruan,
menyatu satu sampai tepi frame, tanpa border oval. Inset WORLD
di region/tactical ikut parent world sea D. Acuan:
`~/workspace/your_files/world-sea-landmicro-d-20261223.png`.
Land region/tactical dosis coklat1 (region 240,208,145;
tactical 241,209,145) adalah rekomendasi terakhir dan BELUM
divonis eksplisit Skipper — ditolak vonis dosis +1 2026-12-23 07:10, bukan kandidat lagi, tidak dikunci atas namanya. Commit atas vonis D ini;
push paket kunci atas perintah Skipper 2026-12-23 07:22 (HEAD 2fbdc84).

## Vonis land region/tactical dosis +1 — 2026-12-23 07:10 WIB

Skipper memilih "Dosis + 1" untuk land region/tactical. Alasan
terukur: paling dekat ke land micro (245,217,169) — region land
(243,218,170) dE 1,2; tactical land (242,219,171) dE 2,1.
Parameter terkunci di layer base: gain region (1,190,0,980,0,820),
tactical (1,190,0,975,0,800), saturasi 1,18, kontras 1,05,
soft-knee 0,97. Coklat1/2/3 (dE 9,0-15,5, terlalu gelap-kuning)
dan kandidat land micro TIDAK dipilih. Sea region/tactical tetap
kebiruan lembut, wash dosis +1 [HARD H3 digantikan 11:09], sea world D utuh. Model:
grading-base-dosis1-land-region-tactical-land-micro-20261223.
Acuan: manifest tools/acuan-terkunci.json (sheet lima level DITARIK 2026-12-23 19:25).
Commit atas vonis ini; push paket kunci atas perintah Skipper 2026-12-23 07:22 (HEAD 2fbdc84).

### Range coklat RGB terkunci — 2026-12-23 07:10 WIB

Skipper: "Lalu simpan range coklat rgb code untuk world sea,
lalu land tactical, region, war, dan micro sebagai aturan".
Diukur dari frame final (median perkamen terang sat<0,45 B<=R
crop body; sea world seleksi coklat tan). Gate menolak deklarasi
coklat_rgb di luar median target +-(8,8,10).

| Bagian | Target median | p25–p75 | R−G | G−B | Lum | Median diizinkan |
|---|---|---|---|---|---|---|
| Sea world | 242,215,167 | 237,211,163 – 246,218,170 | 27 | 48 | 218 | target ±(8,8,10) |
| Land region | 241,220,163 | 230,210,154 – 250,227,169 | 23 | 59 | 219 | target ±(8,8,10) |
| Land tactical | 241,221,162 | 231,212,156 – 250,227,168 | 22 | 59 | 220 | target ±(8,8,10) |
| Land war | 242,215,167 | 233,203,154 – 247,223,176 | 26 | 48 | 218 | target ±(8,8,10) |
| Land micro | 245,218,170 | 239,210,162 – 250,224,176 | 27 | 48 | 221 | target ±(8,8,10) |

## Vonis touchup land-sea world D dosis naik — 2026-12-23 07:17 WIB

Skipper bertanya 07:14 bagaimana touchup world agar land dan sea
lebih berbeda, lalu memvonis "D. Tapi dosisnya dinaikan sedikit"
(opsi D = garis pantai sepia + land olive diperdalam ringan).
Implementasi di layer renderer world sebenarnya
(`render(touchup_land_sea=1.25)`), bukan mask frame final:
land olive gain kanal (0,925,0,950,0,925) di selection LAND_MASK
asli sebelum graticule/pantai/label; garis pantai sepia
(84,64,42) alpha 219 lebar UW+1. Sea tidak disentuh, tetap D
tonality land micro dalam range coklat terkunci. Terukur frame
final: sea (243,215,168), land interior (217,201,146), jarak
land-sea 36,8; metode subset pembanding land (209,193,139) jarak
49,8 (baseline 26,4; D kemarin 38,4; B penuh 53,7). Inset WORLD
di region dirender ulang ikut world final ini. Acuan:
world-touchup-d-naik-final-20261223.png +
crop-pantai-world-touchup-d-naik-20261223.png. Commit atas vonis
ini; push paket kunci atas perintah Skipper 2026-12-23 07:22 (HEAD 2fbdc84).

## Vonis push paket kunci grading/touchup — 2026-12-23 07:22 WIB

Skipper memvonis "Oke push ini kunci". Paket kunci yang di-push
di branch muse-engine-lanjut-20261218: eb5c186 MOSUL, 9150ea0
world tanpa border oval, aa60f88 sea world D tonality land
micro, 0513796 land region/tactical dosis +1 + range coklat RGB
terkunci, f3092d5 touchup land-sea world D dosis naik 1,25
(di bawahnya 4d32ae4 fix base kita). Hunk lama EDGE_AA di
block_engine.py tidak ikut, tetap perubahan lokal belum
ter-commit. Tidak ada merge dan tidak ada penghapusan branch.

## Vonis rapikan repo 1 branch — 2026-12-23 07:25/07:36 WIB

Skipper memvonis repo atlas-chronicle dirapikan menjadi 1 branch
saja, merge-nya dengan panduan Opus ("Nanyi minta opus juga yang
merge repo. Jadikan 1 branches aja"), dan "Lanjut" 07:36 untuk
mengeksekusi meski pemeriksaan risiko sistem gagal di langkah
verifikasi. Rencana Opus: fast-forward `main` ke branch aktif
`muse-engine-lanjut-20261218` (main ancestor, 438 commit di
belakang), branch `claude/map-collage-events` TIDAK di-merge —
isi perlu diselamatkan per path (script-forge v2.9.1 ke arsip
tanpa menimpa v3.0.0, `profil-zaman-1204.yaml`, data-sheet
perang, engine-compare-1204 ke arsip; mp4 uji collage tidak
dibawa), lalu kedua branch lain dihapus. Hasil akhir: remote
tinggal `main`. Cadangan bundle semua branch terverifikasi lokal
`~/workspace/cadangan/atlas-semua-20261223.bundle`. Hunk lama
EDGE_AA tidak ikut, tetap lokal.

## Vonis hapus yang selesai + duplikat — 2026-12-23 07:44 WIB

Skipper memvonis "Hapus aja yang udah selesai" dan "Duplikat file
hapus juga". `CHECKLIST-PERBAIKAN-1204.md` dan `BRANCHES.md` dihapus
(bukan dipindah ke arsip); ringkasan 1 branch `main` ada di README.
Salinan duplikat identik di arsip dihapus dan rumah kanoniknya
tetap: salinan script-forge v2.9.1 yang sama dengan skill aktif,
salinan skrip v15 yang sama dengan mapstyle/review-image terkunci,
salinan map-collage-events yang sama dengan builder-beku, serta mask
mongol generik dan mask-england yang isinya sama dengan mask
kanoniknya (rujukan disatukan). Duplikat yang path-nya memang
dirujuk masing-masing ditahan: font Alegreya dua nama/path aktif,
set review-image v16/v17/v18 dan salinan mapstyle-nya, label JSON
per tahap. Hunk lama EDGE_AA tidak ikut.

## Vonis banner region/tactical + wash HARD H3 — 2026-12-23 09:26-09:28 WIB [wash DIGANTIKAN 11:09 dosis +1; banner tetap berlaku]

Skipper memvonis: **banner hanya di region dan tactical**
(bukan war/micro/world; mengubah aturan lama tactical/war) dan
**wash HARD H3 dikunci, gradasi dibersihkan dari config** [DIGANTIKAN 2026-12-23 11:09: wash dosis +1, gradasi dikembalikan].
Propagasi Lane A: `region_tactical_terkunci.banner_hanya`
= [region, tactical] dan `style.border_gradasi` dihapus di
24 config ep2; engine men-strip shield/banner pasukan di level
di luar banner_hanya dan menggambar `banner_pasukan` data-shot
di region/tactical; skill map-timeline + ATURAN-AKTIF
diperbarui (bagian border gradasi lama = riwayat). Gradasi
lain yang terkunci (panah gradasi A war/micro, gradasi edge
sobekan border, plakat) tidak diubah vonis ini. Banner tampil
bila shot mendeklarasikan pasukan beraksi, bukan wajib tiap
shot region/tactical (B4-01 region 1257 tanpa banner seperti
frame terkunci; B4-03 tactical banner Mongols sampel).

## Vonis micro 20 km + blok pasukan kecil 30% — 2026-12-23 10:33-10:34 WIB

Skipper memvonis: **"Micro ganti 20 km"** (10:33) lalu **"Micro
ganti 20. Tapi ukuran blok pasukannya kecilkan 30%"** (10:34).
Kunci baru menggantikan kunci micro 10 km 2026-12-22 20:32
(seksi 20:32 di atas = riwayat digantikan, tidak ditulis ulang):
micro **20 km**, blok titik pasukan micro skala **0,70**
(54x132 -> 37,8x92,4 px/1920, grid 5x13 + kerapatan titik sama,
radius titik ikut lebar blok; logo unit + leader shield skala
**0,85** bukan 0,70 supaya outline cav/arch tetap terbaca di
1080p — penyesuaian proporsi dilaporkan ke Skipper). War 350,
region 2000, tactical 1000, world, banner hanya region+tactical,
wash dosis +1 [HARD H3 digantikan 11:09], inset micro = WAR, sungai Cannae khusus
micro, denah castle datar tidak berubah. Scale bar micro
0-2-4 km. Propagasi: config 24 blok ep2 + episode yaml
(`zoom_micro_km: 20`, `blok_pasukan_micro_skala: 0.7`,
`lima_level_terkunci.zoom_km.micro: 20`,
`castle_micro_terkunci.zoom_micro_km: 20`), data-shot Blok4
B4-09/B4-10 cam 20 km, engine (`micro_dot.SKALA_BLOK_MICRO/
SKALA_LOGO_MICRO`, ukuran blok micro dari config,
`ep2_frame` default micro 20 km segmen 2 km), gate preflight
`zoom_micro`/`lima_level`/`castle_micro` menolak deklarasi
micro 10 lama + skala blok bukan 0,70, skill map-timeline +
ATURAN-AKTIF + atlas-chronicle-engine/story-and-shots/video-qa,
checklist. Komposisi Blok4 micro 20 km: scene (base denah +
denah castle) digeser barat 220 px, Baiju dirapatkan ke tepi
barat Tigris, Hulagu sektor timur, Kitbuqa selatan/tenggara,
Abbasid dalam kota — plain barat tidak lagi separuh frame
kosong; posisi pasukan tetap schematic [BELUM VERIFIED].
Acuan: `blok4-micro-20km-final-20261223.png` (+ contact sheet
sebelum/sesudah). Frame perbandingan 20 km sebelumnya
(`blok4-micro-20km-perbandingan-bukan-kunci-20261223.png`) dan
micro 10 km terkunci = riwayat digantikan vonis ini.

## Panel data sheet variasi 3 — kunci penuh (2026-12-23 11:01)

Vonis Skipper atas panel T3 B1 krem scale kepala utuh: "Nice. Kunci ini". Terkunci: T3 tokoh (portrait generatif outline court-card krem, scale proporsional kepala utuh, atas portrait rata tulisan nama merah, shield sejajar), P3 peristiwa+akibat, A3 angka hedge-first, chip tanggal C3c. Tersambung renderer produksi `ep2_frame.compose_ep2` dari `shot.panel_data` (B4-01 Al-Musta'sim), gate `cek_peletakan_t3`, indeks ATURAN-AKTIF/SKILL. Detail: `docs/PANEL-DATA-SHEET-TERKUNCI.md`, `skills/map-timeline/PANEL-DATA-SHEET.md`. Belum commit/push saat dicatat, menunggu vonis paket.

## Koreksi wash dosis +1 + card tokoh terkunci — 2026-12-23 11:09-11:10 WIB

Skipper: "Dibilang ga pakai hard h3. Pakai dosis +1" lalu "Gunakan ini untuk tokohnya. Itu kamu card tokohnya pakai yang lama". Wash region/tactical BUKAN HARD H3 pekat: wash dosis +1 gradasi tepi 16 px fill tengah 0,15 (`style.border_gradasi` dikembalikan ke 24 config, model `A-parchment-penuh-wash-dosis1`, wash_sat_keep 0,45/campur parchment 0,28) di atas land dosis +1 (region 241,220,163, tactical 241,221,162). Menggantikan vonis HARD H3 2026-12-22 21:40 dan pembersihan gradasi 2026-12-23 09:28. Gate preflight menolak model HARD lama dan config tanpa border_gradasi. Card tokoh renderer disamakan persis acuan terkunci "Nice. Kunci ini" (`panel-t3-b1-krem-scale-kepala-utuh-blok4-20261223.png`): judul font 40 bbox atas 237 rata kotak portrait, subjudul 30, garis 322, baris 28 langkah 50, portrait headroom 9 px kepala utuh, shield 566,240. Card lama renderer (font 44/32/30, shield menabrak judul) dibuang.

## Pembersihan keputusan lama + aturan proses anti-revert — 2026-12-23 11:22-11:23 WIB

Skipper: "Lalu. Bersihkan keputusan-keputusan lama juga" dan
"Sehingga hal ini tidak terjadi lagi". Audit permukaan aktif
(docs/skill/config ep2/shot plan): sisa asersi lama dibersihkan —
episode yaml `banner_hanya` [tactical,war] -> [region,tactical],
`lima_level_terkunci.zoom_km.micro` 10 -> 20, komentar wash H3/micro
10/banner tactical-war; 24 config blok string tactical wash H3 ->
dosis +1 dan banner tactical+war -> region+tactical; shot plan +
data-shot Blok 4 "banner war" -> tanpa banner; skill
map-timeline/story-and-shots/atlas-chronicle-engine/video-qa +
checklist paragraf salinan lima level lama dibersihkan dan baris
banner/micro lama; seksi lama di dokumen ini ditandai
[DIGANTIKAN ...] (micro 10 km 20:32, wash HARD H3 21:38/21:40 dan
09:26-09:28, banner tactical/war, ringkasan lima level 22:xx),
riwayat tidak dihapus. Aturan proses anti-revert terkunci di
`skills/map-timeline/ATURAN-AKTIF.md`: satu sumber aturan aktif,
keputusan digantikan wajib ditandai saat keputusan baru dikunci,
gate `tools/cek_aturan_aktif.py` menolak dua aturan bertentangan
aktif (lolos sesudah pembersihan), hasil produksi wajib di-diff
terhadap acuan terkunci sebelum ditunjukkan ke Skipper. Belum
commit/push, menunggu vonis paket; hunk EDGE_AA tidak disentuh.

## Aturan CUT/SCENE — ATURAN UJI Blok 4, belum kunci final (vonis Skipper 2026-12-23 11:48 WIB)

Skipper: **"Ikuti saran opus"** atas
`~/workspace/your_files/usulan-aturan-cut-scene-opus-blok4-20261223.md`
(22 keputusan bagian 5 + 12 keputusan bagian 4 putaran kedua).
Artinya: seluruh rekomendasi Opus di bawah **diadopsi sebagai
ATURAN UJI untuk klip Blok 4 Baghdad bersuara**, bukan kunci
final. Sesuai saran Opus keputusan 22, aturan ini baru boleh
dikunci final sesudah klip Blok 4 bersuara (VO+BGM/SFX) divonis
mata/telinga Skipper. Sampai vonis itu: jangan jadikan gate
ERROR, jangan klaim terkunci, dan kunci lama Skipper yang
bertentangan tetap menang. Seksi ini **satu-satunya sumber**
aturan cut/scene uji; `skills/map-timeline/ATURAN-AKTIF.md`,
`skills/map-timeline/SKILL.md`, dan `skills/story-and-shots/SKILL.md`
hanya menunjuk ke sini (aturan anti-revert 11:22-11:23).

Label sumber Opus dipertahankan: **[K]** sudah terkunci Skipper,
**[B]** usulan baru Opus, **[T]** asal editing taste, status
usulan uji. Batas data: durasi shot/offset terukur dari manifest
VO Helio (Blok 4 total 149,99 dtk termasuk hening 3 dtk); detik
kata masih **PERKIRAAN** (proporsional, ASR/forced alignment
belum jalan) — semua angka "±" perkiraan, bukan fakta timing.

### Dasar waktu

- **R1 [B]** Semua timing diikat ke `kata_ts` hasil forced
  alignment. Selama belum ada, gate timing hanya peringatan dan
  semua detik kata berstatus PERKIRAAN.
- **R2 [K-turunan]** Satu shot = satu baris VO. Shot berakhir di
  akhir VO + `jeda_sesudah`. Visual tidak memperpanjang shot
  tanpa jeda yang divonis Skipper. Tiga jeda tambahan Blok 4
  disetujui sebagai uji (keputusan 9): sesudah "refused" 0,6 dtk
  (B4-04), NAPAS B4-08 1,2 dtk, hold B4-13 0,9 dtk — total
  +2,7 dtk, blok ±152,7 dtk. Batas umum uji: maks 3 jeda
  tambahan per blok, masing-masing ≤1,5 dtk (R19).

### Beat

- **R3 [B] Definisi beat.** Beat = perubahan visual terikat satu
  kata VO, onset **0–300 ms sesudah kata itu, maksimal 1 dtk**
  (sama batas lag panel [K]). Yang dihitung: cut/zoom, pin/label
  event pop, shield masuk/keluar, panah mulai/kepala tiba,
  pasukan mulai/berhenti, wash berubah, panel masuk/keluar,
  bingkai still berganti. Yang **tidak** dihitung: animasi idle,
  label pop tanpa kata VO.
- **R4 [B] Jarak antarbeat maksimum.** Peta mengikuti ambang
  terkunci Skipper: >3 dtk peringatan, >6 dtk wajib alasan/ganti
  visual [K]. **Still/panel: maksimal 5 dtk per bingkai**;
  hold intim orang biasa boleh sampai 7 dtk bila alasan tertulis.
  Hening selingan bebas. (Keputusan 10: disetujui sebagai uji.)
- **R5 [B]** Sesudah cut, beat isi pertama ≤1,5 dtk. **Shot
  >9 dtk wajib ≥3 beat.**
- **R6 [B] Batas kepadatan.** Jarak minimal antarbeat 0,4 dtk,
  maksimal 2 elemen baru per beat. Dua konsep disebut berbeda
  (mis. Georgia lalu Armenia) = dua beat terpisah.
- **R7 [B] Peta diam.** **Jam peta diam hanya direset beat yang
  memenuhi R3** (terikat kata VO; keputusan 11). Label pop tanpa
  kata VO tidak mereset jam. **`alasan_peta_diam` hanya sah
  sampai 8 dtk**; di atas itu wajib ganti visual (keputusan 10).
  **[DIGANTIKAN 2026-12-24]** batas 8 dtk dicabut: peta diam >3 dtk
  peringatan, >6 dtk wajib alasan tertulis/ganti visual (R4).
- Shot panjang tanpa cut sah selama beat di dalamnya berubah
  (skill editor 05, Kuat); shot ≥12 dtk tanpa info baru
  diselesaikan dengan selingan fullscreen yang sudah ada atau
  satu beat baru di dalam shot, **bukan cut tambahan** sebagai
  default uji (putaran kedua keputusan 3). Beat accent jatuh di
  kata aksen VO, bukan di titik cut (02); impact SFX tetap
  ≥0,15 dtk dari kata pukulan.

### Matriks transisi (lengkap, uji Blok 4)

| Dari→ke | Aturan uji | Catatan |
|---|---|---|
| region→tactical | [K] **zoom 0,8 dtk**, jangkar titik layar sama, tanpa blend/pan. [B] Zoom mulai tepat frame pertama shot; panel/chip shot sebelumnya keluar ≥0,3 dtk sebelum zoom | Panel diam di atas peta bergerak = dua gerak bertumpuk |
| tactical→war | **[B] cut bersih, kota jangkar di titik layar yang sama**, inset berganti di frame cut (keputusan 1 + putaran kedua 5) | Base war generatif ≠ render tactical; zoom kontinu memaksa blend = transisi bertumpuk yang tidak disukai Skipper [K] |
| war→tactical, micro→war | [B] cut bersih, jangkar sama (keputusan 2). Sebelum micro→war, hold hasil micro ≥1 dtk | Hasil kontak terbaca dulu |
| war→micro | [K] cut bersih. [B] **Sisi war wajib ada**; kalau tidak ada, sisipkan war ≥1 dtk. Kotak extent micro muncul di war ≥0,5 dtk sebelum cut sebagai aba-aba. Jangkar micro = extent event, bukan otomatis kota | Memperbaiki pola B4-08→09; extent box = jangkar QC (07, target QC saja) |
| war→region (lompat dua level) | [B] **lewat panel penyangga**: panel/still yang sudah tampil dibawa melewati cut, peta berganti di bawahnya (keputusan 3) | Lompatan skala tidak terlihat |
| peta→still | [B] cut bersih di kata pertama yang menamai isi still. Panel non-fullscreen fade 0,10 dtk (angka ep1) | — |
| still→peta | [B] cut bersih ke peta dalam state akhir terakhirnya; beat peta pertama ≤1,5 dtk | Kembali ke peta langsung terbaca "peta bekerja" |
| antarblok | [DIGANTIKAN 2026-12-23 Rel Fullscreen — riwayat] [K] **hard cut gambar; hanya teks kartu selingan yang fade 0,2–0,3 dtk** | Mendamaikan hard cut [K] vs fade selingan diagnosis ep1 |
| cut di dalam shot | [B] hanya di batas klausa VO (jeda ≥0,15 dtk), tidak pernah di tengah kata; segmen sesudah cut minimal 1,0 dtk | — |
| gerak kamera | [K-turunan] satu gerak per transisi, tanpa blend dua peta; **zoom hanya region→tactical**. [T] still boleh berganti bingkai (crop) di isyarat VO | Grammar transisi tetap tiga jenis (zoom 0,8 dalam arc, cut bersih, selingan fullscreen), tanpa grammar baru (06) |

### Panel

- **R8 [K+B]** Lag masuk ≤1 dtk [K], target ≤300 ms [B, target
  bukan gate]. `panel_kata_kunci` **boleh diganti ke kata pertama
  yang menamai isi panel** (keputusan 5; mis. B4-08 "walls",
  B4-17 "emptied", T3 B4-01 "al-Musta'sim" keputusan 16) supaya
  still/panel hadir sejak detik 0. Ini kolom assembly, bukan
  kata naskah — naskah terkunci v1.0 tidak berubah.
- **R9 [B] Durasi minimal tampil panel:** **T3 3,5 dtk; P3 3,0
  dtk; A3 4,0 dtk; chip C3c 1,5 dtk; still panel 2,5 dtk**
  (keputusan 12).
- **R10 [B] Panel boleh melintasi cut bersih sebagai penyangga,
  tidak boleh melintasi zoom** (keputusan 12). Panel tidak keluar
  bersamaan beat peta lain (jarak minimal 0,4 dtk). Maksimal satu
  panel + satu chip sekaligus.
- **R11 [B]** Isi panel tidak mendahului cerita: baris
  "Surrendered/Executed" di T3 B4-01 **dibuang** (keputusan 16),
  cukup Reigned dan Dynasty; T3 dikaitkan ke kata
  "al-Musta'sim", bukan "Baghdad".
- **R12 [K]** STILL-HARD: panel tidak menutupi pasukan, panah,
  atau kontak. Still war hanya untuk enum `aksi_cerita`.
- **Panel data T3/P3/A3 dihitung dalam porsi still** (keputusan
  6). Chip tidak dihitung sebagai still.
- **A3 tanpa counter** (putaran kedua keputusan 6): angka yang
  di-hedge tidak dianimasikan counter (counter menyiratkan angka
  pasti); reveal statis hedge-first berdampingan [K] + hold
  1–2 dtk. A3 tidak "bergantian" — berdampingan terkunci.

### Still-dominan vs fullscreen selingan

- **R13 [B, uji]** Dua hal dibedakan (keputusan 4):
  **still-dominan** = still ≥80% layar dengan **keymap kecil
  tetap ada**, boleh sepanjang shot (≤12 dtk) asal bingkai
  berganti mengikuti R4 (maks 5 dtk/bingkai); **fullscreen tanpa
  keymap** = selingan **3–4 dtk saja** [K], bukan fase.
- **R14 [K]** Tokoh bernama dari belakang/jauh/siluet; T3
  pengecualian token. Pertempuran tidak tampil fullscreen.
- **Target still war diturunkan mengikuti enum `aksi_cerita`**
  (keputusan 7): enum menang, target 20–30% tidak dipaksakan
  bila shot war ber-`aksi_cerita` tidak cukup (Blok 4 perkiraan
  ±12%). Enum tidak diperluas lewat aturan ini.
- **Judul atas + legend saat still fullscreen: dicatat sebagai
  uji** (keputusan 20; Opus tidak memberi rekomendasi eksplisit,
  hanya menandai belum tertulis). Yang diuji di Blok 4:
  judul/legend **disembunyikan saat fullscreen tanpa keymap**,
  tetap tampil pada still-dominan ber-keymap; vonis final
  menunggu klip bersuara. Ini bukan kunci.

### Pergerakan pasukan

- **R15 [B]** Pasukan **mulai bergerak di kata kerja gerak**
  (marched, surrounded, broke, came out), selisih ±0,3 dtk;
  **berhenti di kata tempat/objek**, atau di koma (keputusan 13).
- **R16 [B]** **Satu leg ≤1,5 dtk**; gerak rutin maksimal 3 dtk;
  **ease-out** supaya berhenti terbaca. Sesudah berhenti diam
  ≥0,6 dtk sebelum bergerak lagi. Maksimal dua kelompok bergerak
  bersamaan; sektor menyala berurutan jarak ≥0,4 dtk.
- **R17 [K+B]** Formasi grid→organik hanya saat kontak [K];
  sesudah kontak formasi membeku ≥1 dtk. Panah digambar ekor→
  kepala 0,6–1,5 dtk, kepala tiba di kata tujuan. Posisi pasukan
  schematic [BELUM VERIFIED] tidak dianimasikan sebagai fakta
  (25 kongruensi gerak-data); wash wilayah hanya bergerak bila
  datanya berubah.
- Simbol **tuntutan diplomatik + asal kontingen di tactical**
  (keputusan 14): **garis tipis + P3**, bukan panah lima tipe
  war/micro (panah "serang" terbaca serangan). Garis asal
  kontingen yang titik asalnya di luar bingkai tactical masuk
  dari tepi bingkai dengan label di tepi (kasus B4-07
  Tbilisi/Ani di luar frame tactical 1000 km).

### Label, banner, legend, inset, shield

- **R18 [B]** Label geografi statis hadir sejak frame 1, tidak
  dihitung beat. Label event pop di kata VO. Satu label event
  merah per frame [K "tidak double"]; tahun tidak digandakan
  chip. Banner [K region/tactical saja] masuk bersama gerak
  pertama pasukan, hilang di cut. Legend ditetapkan per shot
  sejak frame 1, tidak dianimasikan di tengah shot. Inset +
  penanda areanya berganti di frame cut yang sama. Shield masuk
  di kata nama negara/penguasa, hilang di kata akhir kekuasaan.
- **Label tactical yang diucapkan VO dipin + diberi kontras**
  (putaran kedua keputusan 4): label lain **tidak disembunyikan**
  (hierarki/kepadatan label tactical ±16 kota adalah kunci
  Skipper, mengalahkan saran "label tak diucapkan disembunyikan"
  32/Case 05); kota yang diucapkan jadi paling kontras/terpin,
  kamera diam N/3+1 dtk saat nama itu disebut.

### Napas, hold, caption kilas balik

- **R19 [T→B] Hold sesudah kata aksen** (kata penutup pembawa
  hasil): **0,8–1,2 dtk tanpa beat baru** (keputusan 21: jadi
  aturan uji, bukan kunci final). Hold beat besar (kota jatuh,
  khalifah menyerah) 2–4 dtk (Case 04), tidak melampaui jeda
  napas 3 dtk sebagai napas terpisah. Kalau VO tidak menyisakan
  waktu, hold hanya lewat jeda yang divonis (maks 3/blok,
  ≤1,5 dtk, lihat R2).
- **R20 [T→B] Caption kilas balik wajib** di kata penanda mundur
  waktu ("years earlier", "Before the siege") (keputusan 15).
  Warna dibedakan dari chip merah peristiwa (usulan sepia
  redup). **Tanpa tahun bila tahunnya belum terverifikasi** —
  caption memakai teks VO saja. Caption hilang saat cerita
  kembali ke "kini".
- **R21 [K+B] Hening dulu, baru ringkasan** [DIGANTIKAN 2026-12-23 17:40 vonis Skipper "kenikmatan menonton": JN di atas gerak Rel, hening 3 dtk hanya batas babak + pukulan terberat — riwayat] (keputusan 8 +
  putaran kedua 8): hening antarblok **3 dtk terkunci** [K]
  dengan room tone (sunyi digital dilarang), **sebelum** kartu
  judul babak + ringkasan VO — urutan manifest VO, bukan shot
  plan lama. Isi hening divariasikan per blok (room
  tone/ambience berbeda), durasi tetap 3 dtk (34; putaran kedua
  keputusan 7). Quote selingan hanya yang terverifikasi [K];
  tanpa quote bila belum terverifikasi.
- **Lem cut = ambience/BGM bed yang tidak putus, bukan SFX**
  (02 diubah; putaran kedua keputusan 2): label pop dan cut
  skala tanpa SFX. Denyut padat↔napas dirancang; shot 0-info
  sah hanya sebagai napas yang dirancang.

### Keputusan per shot Blok 4 yang ikut diadopsi sebagai uji

Perbaikan per shot bagian 3 usulan Opus berlaku sebagai rencana
uji assembly Blok 4 (detik kata PERKIRAAN sampai ASR jalan),
termasuk: **B4-09 dipecah war–micro–war** (keputusan 17: war
0–1,2 caption + kotak extent, micro di "Mongol troops", kembali
war di "The siege itself"); **B4-13 yang memudar titik/label
kota, bukan wash** (keputusan 18; A3 redup bukan dicoret, wash
tetap supaya makna tidak bentrok B4-15); **B4-14+B4-15 satu
dasar region** (keputusan 19: chip + panel siluet dibawa
melewati cut, tanpa bolak-balik still→peta→still); panel jarah
B4-11 dibawa melewati cut ke B4-12; A3 B4-12 dibawa ke B4-13;
urutan shield B4-10 diperbaiki (garnisun memudar di
"surrendered", leader shield keluar gerbang di "came out",
pudar di "gave up his city"). Data-shot/shot plan sendiri
diperbarui lane data, bukan seksi ini; temuan basi yang wajib
dibersihkan di sana: `shot_plan.json` durasi estimasi beat-map
(145,73 dtk) diganti durasi VO terukur, `war.banner: true`
B4-05, `alasan_peta_diam` basi B4-11, kata "bergantian" B4-12,
urutan JN4 shot plan (ringkasan dulu) diganti hening dulu.

### Skill editor yang dirujuk + repo lama tidak berlaku ep2

- **"Skill editor kita" untuk atlas = `beegnyc-editing-taste-baru`**
  (22 skill tutorial + 17 skill akar 23–39 + `tree-case-model-video`
  19 case) (putaran kedua keputusan 1). **Tingkat bukti per skill
  tidak disalin ke berkas ini** (salinan basi = status ganda,
  P0-5 2026-12-23): satu sumbernya registry `status-sumber.md`
  di repo `beegnyc-editing-taste-baru` — cek di sana sebelum
  memakai skill mana pun. Kebijakan atlasnya tetap: hanya skill
  bertingkat **Kuat** menurut registry itu yang boleh jadi
  aturan; di bawah itu hanya target QC/alat review. Yang dirujuk
  aturan uji ini: 05 beats-not-cuts, 02 only-5-secrets, 01
  simple-editing; 24 signaling, 25 kongruensi, 32 map grammar,
  34 silence, 35 counter, 37 taste model; 04/06/07 (alat
  review/target QC); Case 04/05. Skill 08, 17–22 tidak boleh
  jadi dasar aturan; 09 bukan dasar aturan; 12/14 audio di luar
  cut/scene kecuali lem cut. (Status tiap nomor di atas: registry.)
- **Bagian repo lama `beegnyc-editing-taste` yang bertentangan
  ditandai TIDAK BERLAKU untuk ep2, jangan diimpor:** §2.3 banner
  tactical/war (kunci: region+tactical); §2.2 micro 60 (kunci:
  20 km); §2.2 transisi skala default cut bersih/fade ≤0,15
  (kunci: region→tactical zoom 0,8); §2.3 semantik panah v3
  chevron umpan/kepung segitiga (kunci: panah gradasi A lima
  tipe); §2.1 beat baru maks 3,5 dtk target 2–3 (angka agent;
  berlaku ambang peta diam 3/6 dtk + R4/R7 uji). Angka 2–3
  dtk/beat, fade ≤0,15 semua skala, dan semantik panah/banner
  repo lama gugur untuk ep2.
- **Tetap target QC, tidak naik jadi aturan** (putaran kedua
  keputusan 10): 04 empat faktor (alat review cut besar, tanpa
  skor), 07 angka jangkar ≤2%/5% + terbaca ≥0,4 dtk (hanya
  war→micro), 01 durasi fase seragam (target war/micro, bukan
  memotong naskah), 35 durasi counter (tidak untuk A3 hedge).
- **Kandidat naik jadi aturan atlas sesudah uji Blok 4**, hanya
  bila lolos mata/telinga Skipper (putaran kedua keputusan 9):
  (a) 05 shot tanpa cut sah bila beat berubah; (b) 02 beat
  accent bukan beat cut; (c) 02 denyut padat↔napas; (d) 24
  temporal contiguity (gate ≤1 dtk sudah kunci, hanya target
  ≤300 ms yang naik); (e) 06 grammar transisi tetap tiga jenis;
  (f) Case 04 hold 2–4 dtk sesudah beat besar.

### Prosedur naik aturan + cara uji

- **Prosedur naik aturan (37 + AGENTS.md)** (putaran kedua
  keputusan 11): aturan uji hanya naik jadi aturan/kunci sesudah
  **≥3 pasangan kontras** (versi ditolak vs diterima) di Blok 4
  **dan** aturan muncul berulang di **≥2 segmen**; sesudah itu
  ditempel serentak ke ATURAN-AKTIF, config, gate, dan skill
  (anti-revert). Satu pasangan kontras atau satu segmen tidak
  cukup, seberapa bagus kelihatannya.
- **Uji satu tuas per pass** (37) (putaran kedua keputusan 12):
  pass pertama hanya ritme beat/hold, pass kedua lem audio
  (ambience), pass ketiga label/pin. Jangan mengubah tiga tuas
  sekaligus lalu mengklaim tahu tuas mana yang bekerja.
- Uji "apa yang rusak bila cut dibuang" [T] dijawab di shot
  plan tiap cut besar (batas blok, war→micro, masuk/keluar
  selingan); empat faktor 04 hanya alat review cut besar,
  tanpa skor/jumlah gerbang.
- Status akhir seksi ini: **ATURAN UJI Blok 4 atas vonis Skipper
  2026-12-23 11:48 "Ikuti saran opus"** — bukan kunci final,
  bukan gate, tidak mengubah naskah v1.0, tidak mengubah kunci
  visual lima level/banner/panel variasi 3. Kunci final menunggu
  klip Blok 4 bersuara sesudah ASR jalan divonis Skipper
  (keputusan 22).

## Vonis "kenikmatan menonton" — transisi Rel + jeda napas (Skipper 2026-12-23 17:40 WIB)

Skipper: sepakat mengejar **kenikmatan menonton**, perbaiki script
Baghdad (`~/workspace/your_files/script-baghdad-rel-fullscreen-opus-20261223.md`).
Campuran yang disepakati (vonis, bukan tertunda):

1. Quote Juwayni ditahan cukup terbaca **7 dtk**, khusus batas babak
   (T03); hening dulu, lalu quote terpisah dari caption.
2. Caption penanam taruhan (23 blok, revisi sore) dipertahankan.
3. Ringkasan JN **tetap di gerak Rel** (zoom out + geser menyusuri
   rel), **bukan** di still blok asal yang diam — membalikkan usulan
   revisi sore. Gerak tidak berhenti lama; penonton merasa dibawa jalan.
4. **Hening hanya di batas babak + pukulan terberat** (B3-14, B4-17,
   B13-08, B17-16). Transisi antarblok biasa tanpa hening 3 dtk dan
   tanpa tahan napas tiap blok; napas hanya pukulan terberat.
5. Masuk peta cepat **≤1,4 dtk** sesudah still penuh.
6. "Go back" tidak diubah, tunggu VO; kata VO naskah terkunci v1.0
   tidak diubah satu kata pun.

Yang [DIGANTIKAN 2026-12-23 17:40]: R21 / urutan 11:48 "hening dulu baru ringkasan" untuk transisi Rel.
Yang [DIGANTIKAN 2026-12-23 17:40]: hening 3 dtk di tiap batas blok dan fase tetap engine 12,8 dtk ber-jeda 3 dtk.
Yang [DIGANTIKAN 2026-12-23 17:40]: usulan sore "ringkasan di still bookend" + "tahan napas 1,0 dtk tiap blok".
Durasi `jeda_napas_dtk` = 3 tetap berlaku di tempat hening masih ada.
Propagasi: `skills/map-timeline/ATURAN-AKTIF.md` (Jeda napas, Rel
Fullscreen, Audio, tabel digantikan), `tools/kunci-aturan.json`
(`rel-fullscreen-fase-1740`), `tools/cek_aturan_aktif.py` (pola
`jn4-ringkasan-dulu` dicabut, pola rel-* baru),
`engines/rel-fullscreen-engine` (`fase_transisi`, README, ATURAN-REL,
test), `skills/story-and-shots`, `skills/pencipta-bgm-sfx`. Data
Blok 4 (`data-shot/blok04*.json`, `shot_plan.json`, konverter
`konversi_data_shot_ep2.py` yang menaruh hening 3 dtk sebelum JN4)
hanya ditandai, **belum dikonversi ulang** — wajib disesuaikan saat
Blok 4 dirender ulang.

## Region map target war + world fill olive (2026-12-23 19:48–19:50)

Skipper: "Panel variasi ganti jadi region map namanya. Lalu warna
region map ini dan tactical kurang coklat. Coba cek aturan rgbnya"
lalu "Terpakan". Target RGB land region/tactical disamakan ke war
242,215,167 (menggantikan region 241,220,163 / tactical
241,221,162), gain layer base region 1,180/0,950/0,835 tactical
1,170/0,935/0,810, render ulang dari layer base bukan patch.
Acuan `region-map-20261223.png` terukur 243,216,170,
`tactical-target-war-20261223.png` 247,216,168.

Skipper 19:50: world label tidak usah diperbaiki, outline pantai
sepia sudah benar, feel olive fill diperkuat.
`touchup_fill_olive=0,35` hanya gain land (total fill 1,60),
outline/label/sea D tidak diubah, land interior 212,198,143.
Acuan `world-olive-fill-kuat-20261223.png`. Manifest, config 24
blok, gate preflight/pixel_qc, registry, ATURAN-AKTIF, skill, dan
checklist diperbarui bersamaan. Belum commit/push.

## Wash kuat region+tactical terkunci + anti-parchment (2026-12-23 20:55)

Skipper atas sheet wash kuat uji 20:15: "Oke kunci. Lalu juga bikin
aturan wash region, wash tactical, itu jangan menyerupai parch[ment]".
Wash kuat TERKUNCI: model gradasi sama lebar 16 px, peak act
0,80/bg 0,55/vas 0,65/grey 0,44, fill tengah 0,24 (menggantikan
fill 0,15/peak 0,62/0,42/0,50/0,34), render ulang base bukan patch.
Aturan baru: wash region dan wash tactical jangan menyerupai
parchment — tidak sewarna/menyatu dengan parchment base, wajib
terbaca beda dari parchment. Pengaman terukur = parameter
peak/fill terkunci di config/engine, gate preflight menolak
menyimpang; beda wash-vs-parchment per frame cek mata wajib,
ambang piksel belum terverifikasi dan tidak dikarang. Acuan
manifest `region-wash-kuat-terkunci-20261223.png` +
`tactical-wash-kuat-terkunci-20261223.png`; frame
region-map/tactical-target-war lama ditarik. Propagasi
ATURAN-AKTIF, skill map-timeline, config 24 blok + yaml, gate,
registry `wash-kuat-anti-parchment`, manifest. Belum commit/push.

## Keputusan 24 Des 2026 — enam file checklist

Catatan keputusan dan status. **Redaksi aturan penuh hanya di**
`skills/map-timeline/ATURAN-AKTIF.md` (seksi "Gelombang 1 ep2", "Revisi frame-by-frame", dan tabel
aturan aktif); di sini hanya penunjuk. Sumber F1–F6 disebut di seksi
"Gelombang 1 ep2". Konteks: gelombang 1 = prolog (awalnya 20 beat, sekarang 22) siap engine,
lalu gerbang vonis mata; render video ditahan.

| Keputusan | Status | Penunjuk di ATURAN-AKTIF |
|---|---|---|
| Pasukan beraksi, warna titik, banjir tak beraturan (07:07–08:02) | TERKUNCI | tabel "Micro denah" |
| Beat informasi + empat peran peta (08:05) | disetujui, uji | "Beat informasi + peran peta", [G24-PETA] |
| Pohon keluarga; gaya varian retak (08:05, 08:13) | disetujui | `PANEL-DATA-SHEET.md` |
| Inset anchor, manusia/ruang, level, world di-zoom, prolog api, enam ★, Salé (08:52) | aturan uji, belum kunci | "Revisi frame-by-frame", [G24-INSET] |
| Ambang area aman 70%; uji 2 dtk V1 | aturan uji (angka bukan kunci) | butir 3 dan 6 revisi, [G24-V] |
| Motif koin/tagihan (V4) | **DITUNDA** sampai prolog lolos; jangan dihidupkan tanpa vonis baru | butir 7 revisi |
| X1–X3; X4 ditunda | aturan uji WARN, **belum vonis resmi** | [G24-X] |
| Hard cut bawaan shot ber-beats, kecuali Rel dan zoom 0,8 dtk | aturan uji, belum vonis resmi (pengecualiannya terkunci) | [G24-HARDCUT] |
| S1, S2 | aturan uji | [G24-S1], [G24-S2] |
| Flow sheet → klip → blok; pakai ulang ID+hash, empat status | aturan uji, belum vonis resmi | [G24-SHEET], [G24-ASET] |
| Batas acuan world/micro; acuan region/tactical | dipakai; file ditarik tidak ditunjuk | [G24-ACUAN], tabel aturan aktif |
| Gate wajib tiap kali | kerja wajib | [G24-GATE] |

**Pertimbangan.** Aturan uji sengaja tidak dijadikan gerbang keras:
menggerbang selera membuat pertanyaan B1 dikarang demi mengisi kolom
dan V1 menghukum peta (F4). Rancangan engine (F5: config tipis, data
beat, cache peta/furniture, segmen inkremental) adalah usulan teknis;
yang dikerjakan gelombang 1 mengikuti lane pemiliknya, sisanya
tertunda. Vox hanya dipinjam logika urutannya; 12 fps, kuning, kolase,
dan frame teks raksasa ditolak (F3).

**Pertentangan antar-file, yang dipakai:**

1. Peta latar/keymap "tampil lalu hilang" (08:05) vs inset ditahan
   (F2, F4): inset ditahan [DIGANTIKAN 2026-12-24 12:05]: still bersih,
   inset hanya di data sheet ([UP-STILL], [UP-INSET]).
2. F4/F5 menempel X1–X3 sesudah vonis; brief gelombang 1 memerintahkan
   memasangnya sekarang sebagai uji WARN. Dipakai brief; vonis masih
   terbuka.
3. Pengecualian inset: F2 tiga (pukulan, pohon, quote); F3/F5 juga
   tanpa inset di P01b. Aturan tetap tiga; P01b dicatat sebagai isi
   data beat itu, menunggu vonis mata.
4. Still P10: F2/F3 belum cocok, F4/F6 menyatakan sudah ada. Dipakai
   F4/F6 (kandidat, asal-usul harus tercatat).
5. P09: F4 belum ada, F6 mengusulkan still Rel Blok 13. Kandidat,
   menunggu vonis dan gate aset.

**Tertunda / menunggu:**

- Vonis Skipper: X1–X3 resmi; hard cut bawaan; flow tiga vonis; frame
  diam prolog; kunci still Rel 25 blok; pop-up sebagai still penuh per
  kasus; P09 dari Blok 13; tahun/judul world prolog; kata VO di repo
  publik (kata VO prolog jangan masuk repo); paket commit.
- Menunggu render dibuka: gerak X2, X4, zoom 0,8 dtk (belum tergambar,
  [G24-ZOOM]), kamera world, T00, klip, video-qa.
- Registry `tools/kunci-aturan.json` (milik lane lain): entri
  `revisi-frame-by-frame-x1/x2/x3-*-uji` sudah ada; belum terlihat entri
  tersendiri untuk flow sheet/empat status; entri
  `region-map-target-war` masih menyebut file lama sebagai riwayat
  vonisnya.
- Ukur 3–5 video Vox asli dan catat dua pertentangan di clip-on Vox:
  sesudah prolog lolos (F3).

## Prolog v5 dan aturan uji prolog — 24 Des 2026

Status: **ATURAN UJI PROLOG, belum kunci final sampai klip bersuara divonis mata/telinga Skipper**.
Redaksi aturan: `skills/map-timeline/ATURAN-AKTIF.md` seksi "Aturan uji
prolog". Di sini hanya keputusan dan alasannya.

| Keputusan | Alasan | Harga |
|---|---|---|
| P04 dan P05 dipecah jadi zoom + still (20 → 22 beat) | dari P04 sampai P07a tidak ada still | garis hubungan Inggris–Sicily hilang dari prolog; dibawa Blok 6 |
| P02 tetap satu beat | isinya hubungan ruang; dipecah membuat pergantian terlalu rapat | P02 tanpa still |
| SH086, bukan SH091, untuk P05b | SH091 dibuat sebelum kunci still 23 Des 21:19 | SH086 juga dipakai Blok 6 |
| Potongan SH144, bukan SH136, untuk P07b | SH136 menunjukkan pelabuhan, kalimatnya tentang perang | gambar yang sama kembali di Blok 9 |
| Inset P06 = potongan wilayah 586×330 (usulan uji) | dunia utuh tak terbaca di ponsel | menyimpang dari ukuran inset peta, hanya di data sheet |
| Base world 3840, zoom terdekat 3,0× (usulan uji) | zoom 3,8× dari 1920 lunak | dua berkas ±12 MB; garis pantai tetap dari data 110m |
| Lima pertanyaan prolog sengaja terbuka | dijawab Blok 1, 2, 3, 4, 25 (`dijawab_rencana`) | harus benar-benar dibayar di blok itu |

Gate baru semuanya WARN karena aturannya masih uji. Tidak ada ambang
angka baru: "pelan" dan "tidak memusingkan" menunggu mata Skipper.
