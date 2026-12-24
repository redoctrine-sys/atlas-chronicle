# Checklist Dokumen Paket Produksi Atlas Chronicle

Ditulis 2026-12-21 atas perintah Skipper: "perlu ada checklist dokumen
paket. Mana yang wajib ada dan mana yang perlu mencari, bagaimana
mencari dan bagaimana mengolahnya".

Dokumen ini checklist PAKET PER EPISODE: apa yang harus ada sebelum
dan selama satu episode diproduksi, dari mana datangnya, bagaimana
mencarinya, bagaimana mengolahnya, dan bukti selesainya. Serah terima
antar-agent ada di `docs/CHECKLIST-SERAH-TERIMA.md` dan menunjuk ke
sini untuk isi paketnya; alasan di balik aturan ada di
`docs/KEPUTUSAN-DAN-PERTIMBANGAN.md`.

Status item ada tiga:

- **WAJIB ADA** — warisan repo/paket dasar; tidak dicari ulang tiap
  episode. Kalau tidak ada, produksi berhenti sampai dilengkapi.
- **PERLU DICARI** — dicari dan diverifikasi per episode dari sumber.
- **DIBUAT BARU** — dihasilkan per episode; tidak diwariskan dari
  episode sebelumnya.

Centang hanya dengan bukti (file, hash, gate PASS, frame), bukan klaim.

## 1. Wajib ada (warisan repo / paket dasar)

| Item | Status | Sumber / cara mencari | Cara mengolah | Gate / bukti selesai |
|---|---|---|---|---|
| Engine render + gate (preflight, credits, QA) | WAJIB ADA | Repo `engines/`; venv Pillow 12.2.0, jangan Pillow sistem | Jalankan sesuai skill atlas-chronicle-engine; perbaikan engine disertai skill + checklist | Preflight 0 error; gate credits `--final` PASS |
| 10 skill inti + 1 pendukung (footage-finder) | WAJIB ADA | Repo `skills/` adalah rumah kanonik; custom-skills hanya symlink (`tools/cek_skill_kanonik.py`). footage-finder pendukung sejak 2026-12-21: penjaga lisensi + cek masa gambar asli; footage tidak wajib, naik jadi inti bila episode memakai footage/still asli sebagai bahan utama | Baca SKILL.md skill yang dipakai sebelum bekerja; aturan basi tidak boleh terbaca berlaku | Cek kanonik lolos (10 inti + 1 pendukung); tidak ada salinan divergen |
| Dokumen keputusan + checklist serah terima + checklist ini | WAJIB ADA | Repo `docs/` | Keputusan Skipper menang atas saran reviewer/skill lama; keputusan baru dicatat saat itu juga | Dirujuk dari README dan skill inti |
| Data peta base: base map, DEM/Terrarium, gaya dasar terkunci | WAJIB ADA | Boleh dilampirkan antar-episode (keputusan Skipper 2026-12-21); referensi terkunci region/tactical v17, war v18-hybrid | Pakai apa adanya; gaya tidak diubah tanpa vonis Skipper | Frame contoh cocok ciri referensi terkunci |
| Zip Cliopatria (`peta/cliopatria.geojson.zip`) | WAJIB ADA | Di repo; sumber wash aktif yang dituntut perakit dengan sha256 tertentu | Bahan mentah source map wilayah, bukan wash jadi — wash per range tetap dibuat baru (§3) | Sha256 cocok tuntutan perakit |
| Font + lisensi (Alegreya/Alegreya Sans) | WAJIB ADA | Repo, beserta file lisensinya | Layout v6.5: rail kanan 160 px, subtitle maks 2 baris | Lisensi terbaca di repo |
| Contoh still acuan gaya | WAJIB ADA | Contoh saja; still penuh TIDAK dilampirkan antar-episode (keputusan Skipper 2026-12-21, tiap episode berbeda) | Acuan gaya Delacroix/komposisi untuk generate still episode baru | Contoh terpasang di paket dasar |
| Simbol terkunci | WAJIB ADA | Skill map-timeline/atlas-chronicle-engine; mis. kapal Venice opsi H (nave latina dua layar segitiga, siluet hitam, hanya di atas air), bintang ibu kota, jangkar pelabuhan, X kontak, perisai heraldik datar | Simbol baru per episode dirancang sekelas dan divonis Skipper sebelum dipakai massal | Gate simbol/laut lolos; tidak ada simbol karangan diam-diam |
| Layout v6.5 + aturan still/arc terbaru | WAJIB ADA | Skill story-and-shots/map-timeline/atlas-chronicle-engine | Still: panel 560×315 dinamis terikat kata kunci VO, selingan fullscreen 3–4 dtk (war beraksi maks 3 dtk), variasi tempat; arc: audit wilayah-per-wilayah, diagnosis bukan gerbang, durasi mengikuti cerita; subtitle ep2+ A plakat perkamen font24 terkunci 2026-12-22 21:17/21:35 (Alegreya 24 px/1080p, maks 2×42, box A total lebar +30% acuan 515x71, dasar y=1029 (naik 3px 22:02) tanpa timeline); frame furniture terkunci 21:26 (border A sobekan plat buku fill putih gradasi lembut 8/5px, inset 272x154 jarak 32px, legend B di bawah inset lebar/border/parchment persis inset, timeline tidak ada); world B parchment olive TANPA legend terkunci 21:33/21:34 (legend level lain tetap); region A parchment penuh wash dosis +1 gradasi (koreksi 2026-12-23 11:09, menggantikan HARD H3) (fill+border saturasi asli 1,00/0,00, legend region tetap, tactical tidak diubah) | Aturan tertulis sama di skill terkait, tidak divergen; gate subtitle_plakat + frame_furniture + world_parchment + region_parchment PASS |
| Suara narator terkunci per seri | WAJIB ADA | Helio untuk seri ini (skill produksi-vo) | VO dibuat terpisah dari naskah terkunci; uji lafal sebelum kunci | G-VO lolos; lafal nama terverifikasi |

Catatan: paket produksi 1204 (rar) sudah dicabut dari repo
2026-12-21; isinya aman di backup `atlas-chronicles-backup` dan
riwayat git. Paket episode baru tidak meniru rar itu — isinya
mengikuti checklist ini.

## 2. Perlu dicari per episode

| Item | Status | Sumber / cara mencari | Cara mengolah | Gate / bukti selesai |
|---|---|---|---|---|
| Fakta dan arc | PERLU DICARI | Audit kelengkapan arc wilayah-per-wilayah seperti episode 1: sapu semua wilayah, wilayah kosong dinyatakan kosong dengan alasan; sumber primer/sekunder dibuka, bukan dari ingatan | Nilai signifikansi + ironi + hidup orang biasa + casus belli; vonis tulang/pendukung/kilasan/buang dengan alasan; subjek = kondisi chaos beberapa tempat, tahun judul penanda waktu | Dokumen audit arc dengan tabel wilayah sebelum paket keputusan ke Skipper |
| Klaim [cek] | PERLU DICARI | Setiap klaim bertanda [cek] diverifikasi ke sumber yang dibuka; brief review harus memerintahkan verifikasi eksternal secara eksplisit | Terbantah → redaksi aman hasil verifikasi; tidak jelas → hedge, jangan dikunci sebagai fakta | Lampiran vonis per klaim (terverifikasi/terbantah/tidak jelas) |
| Still asli (Delacroix asli, artefak, lukisan sezaman) | PERLU DICARI | Museum/koleksi publik; lisensi per file dibuktikan di halaman file pada hari unduh | Potret anakronistis hanya dengan label tanggal; cek masa: tahun + wilayah dinyatakan, benda/pakaian/teknologi sesudah masa dilarang | Bukti lisensi per file tersimpan; still anakronistis = FAIL |
| Footage (bila dipakai) | PERLU DICARI | Skill footage-finder; lisensi per file, bukan per situs; YouTube hanya referensi, bukan sumber produksi | Footage tidak wajib; still generatif boleh bila tidak ada asli | Bukti lisensi per klip; tidak ada klip tanpa asal |
| BGM/SFX berlisensi | PERLU DICARI | Skill pencipta-bgm-sfx; sumber berlisensi jelas | Loudness akhir −16 LUFS ±0,5, true peak ≤ −1,0 dBTP | Manifest aset + gate credits PASS |
| Data wilayah negara, wash, label periode untuk range tahun | PERLU DICARI | Sumber batas historis (Cliopatria sebagai bahan) + verifikasi per wilayah; label periode anti-anakronisme (mis. IBERIA bukan SPAIN untuk masa itu) | Diolah jadi source map wilayah baru (§3); pewarnaan adalah klaim fakta; wilayah yang sedang dibahas menyala penuh (ep1), sebutan sambil lalu cukup label + border; ep2+ gaya peta terkunci varian B "Aquilan" (vonis Skipper 2026-12-21 15:28 "Better no 2 sih", border dikunci 17:15 "Oke kunci": parchment tua, border gradasi rembes lebar ±16 px skala uji + fill tengah +0,15 di region/tactical (Skipper 18:55 "Lalu, untuk fill colour wash nya. Dinaikan lagi", 18:59 "No 3"), celah antarwilayah ditutup pembagian wilayah terdekat GAP B (vonis Skipper 17:33 "Variasi no 3") — bukan outline mentah, war tidak terpengaruh, world tidak diubah — label renggang mengikuti wilayah, ikon kota kecil, kompas, wash laut pale blue-grey light 242,247,248 (Skipper 18:59 "Perbaiki wash colour dari lautnya. Buat lebih light kira kira 50% agar tidak mirip dengan land", 19:06 atas contact sheet laut cream "Better no 1 ya" memilih nomor 1 no3 blue, menolak cream), gunung arsir halus, pohon war siluet miniatur tegak ber-bayangan pewarnaan olive pudar tanpa rumput stepa (vonis Skipper 17:35 "4 oke ya? Mungkin pewaranaanya" lalu "2", konfigurasi `style.landscape.pohon`), ikon pasukan banner tegak + shield kecil di kain warna faksi, power tetap logo sekarang (vonis Skipper 17:45 "Pasukan ingin kuganti pakai banner seperti banner merah ini bentuknya", 17:47 "Aki suka no 3", konfigurasi `style.pasukan: "banner-shield"`), hierarki label terkunci (vonis Skipper 18:04 "1. A 2. Aku suka A. Tapi logo kastilmu carikan opsi lain 3. B 4. B 5. C tapi dengan garis garis seperti D 6. A 7. Opsi lain. Aku suka saranmu, namun aku takut dia rentan tertutup still", 18:09 "Untuk laut. Tadi aku suka opsi D aja" + "Kastil pakai ini aja. Yang merah", 18:11 "Untuk peristiwa. Pakai opsi C ini": wilayah renggang sepia maks 3 region/dikurangi tactical/tidak ada war, kota penting kastil lingkaran merah penuh kastil parchment (koreksi Skipper 18:15 "Nah", menolak lingkaran tengah garis berombak) + serif besar, shield faksi di atas nama negara, kota cerita titik merah italic, pasukan label kecil warna faksi di bawah banner, laut italic renggang miring pucat sejajar garis ombak (koreksi Skipper 18:12 nomor 3, menggantikan D) dari data-shot `label_laut`, sungai italic biru mengikuti alur format "Nama R." R. di belakang terkunci (Skipper 19:20 setiap sungai ada nama ditambah tulisan R., 19:26 "Opsi nomor 2. Lalu R dibelakang": region setiap sungai utuh >=120 km busur bernama dari data NE, semua potongan digambar, Rhin/Rhine seragam Rhine R., Sakarya tampil berlabel, label tanpa garis tidak ditampilkan (ambang derajat lama basi/digantikan)), peristiwa label langsung di titik subjek keras keep-out panel still, tag sobek pensiun ep2+, konfigurasi `style.label_hierarki: "terkunci-ep2"`, skala simbol region nomor 3 terkunci (Skipper 19:06 banner lebih kecil logo kota utama/event/kecil lebih besar, 19:11 "Ini nomor 3": banner 0,65× lalu dikecilkan lagi 0,52× nomor 2 terkunci (Skipper 19:23 "logo pasukan kecilkan lagi", 19:27 "Yang ini opsi nomor 2"), kota utama 1,55×, event 1,80×, kota kecil 2,10× region saja, teks/kotak/keep-out mengikuti logo membesar, shield di atas nama negara nomor 1 terkunci (Skipper 19:08 shield dipindah dari castle, 19:12 samping diuji, 19:16 "1 aja") lalu posisi shield terhadap font dinaikkan sedikit 8×S nomor 2 terkunci (19:23/19:27), shield castle dihapus, font opsi C terkunci lalu opsi B sheet gabungan terkunci (Skipper 19:16 atur font nama kota besar/kecil + nama pasukan lebih besar sedikit, 19:19 "Opsi C", 19:26 tulisan nama laut diperjelas + font nama kota dibesarkan sedikit, 19:27 "Font sungai dinaikan juga", 19:31 "Opsi B tapi nama kota kecil dibesarkan lagi", opsi C sheet gabungan dibatalkan Stop: nama laut 1,25× alpha penuh warna tegas, kota besar 1,67×, nama kota kecil 1,65× dibesarkan lagi, font sungai 1,25×, nama pasukan 1,30× region saja))); wilayah dibahas ditegaskan sesaat; base region parchment ivory pucat feel tingkat 2, bukan sage/cokelat lama (koreksi Skipper 18:22 "Base mapnua sekarang berwarna. Sedangkan tadi tidak", konfigurasi `style.base_feel: "aquilan-l2"` region saja + tekstur B++ terkunci (Skipper 18:26 "Kok tektsutenya hilang ya?", 18:32 "Opsi 3": tex 1,30 mott 0,14 kontur 0,30 gain relief 0,38), tactical/war/world tidak diubah; kerapatan gunung region dirapatkan membentuk pegunungan, model gunung versi sebelumnya tetap (Skipper 18:23 "Pegununan dan gunung. Cek kerapatannya. Sekarang jedanya jarang jarang sekali", konfigurasi `style.landscape.kerapatan_gunung: "rapat-ep2"`, France 22→64 glyph, Konstantinopel 6→201 glyph); gunung region single opsi 1 volume 0,85× outline ditipiskan 20% 1,25k→1,00k ridge ikut −20%, tinta/arsir/retakan/foot ticks/geometri wobbly tetap, kerapatan rapat tetap (Skipper 18:44 "Coba kembalikan ke yang single tadi aja", 18:48 "Opsi no 1. Tapi volume gunung dikurangi sedikit", 18:50 "No 2. Lalu outlinenya ditipiskan sekitar 20 persennya", 18:55 "No 2", konfigurasi `style.landscape.gunung: "single-085-outline20"` region saja, tactical/war/world tidak diubah, acuan contact-sheet-gunung-outline20 nomor 2), konfigurasi `style.border_gradasi` di template ep2 — rumah map-timeline §"Gaya peta terkunci episode 2+" + sub-bagian "Border gradasi TERKUNCI", acuan contact-sheet-fill-wash-naik nomor 3 fill +0,15); gunung region layering mode nomor 2 terkunci (Skipper 2026-12-21 19:35 posisi gunung sebagai layering mode, 19:40 "2": layer terpisah di atas wash gradasi, di bawah sungai/label kota/banner/shield, keep-out kotak label negara/kota/banner/peristiwa, konfigurasi `style.landscape.gunung_layer: "atas-wash"` region saja, visual final diganti tiga panel terbaru); visual region map TERKUNCI FINAL vonis Skipper 2026-12-21 19:35 "Oke kunci visual ini untuk region map", dikunci lagi 20:00 sesudah perbaikan dan "Jangan sampai yang basi membingungkan", acuan repo `review-image/region-tactical-ep2-terkunci-20261221/` (France + Konstantinopel + Mesopotamia Baghdad region 2000 + tactical 1000; folder region lama basi dihapus 2026-12-21 22:52 WIB), war/tactical/world belum dikunci visual ini; jumlah kota region kepadatan nomor 2 terkunci (Skipper 19:36 tambah jumlah kota, 19:42 "No 2": France 10 kota, Konstantinopel 8 kota frame acuan, data resmi per region `engines/atlas-chronicle-1204/engine-block/data/kota-kecil-region.json`, konfigurasi `style.kota_tambah: {level: 2}` template Baghdad, kota penting/cerita prioritas, tambahan mengalah ke label negara, region saja); font negara region nomor 3 terkunci 1,40x (Skipper 19:40 naikkan font negara, 19:43 "No 2" lalu 19:44 "No 3 deh" nomor 2 dibatalkan: ukuran+tracking label negara 1,40x shield mengikuti, label negara prioritas digeser ke tempat bebas/di-clamp frame tidak ter-drop karena kota, Champagne tampil Rum utuh); river route diperbaiki semua wilayah region ep2+ (Skipper 19:48 cek route, 19:51 "Perbaiki. Ini nanti utnyk semua wilayah kan? Ga cuma france dan byzantoum?": seleksi per sungai utuh ambang >=120 km busur river_route.pilih_sungai, semua potongan digambar tidak terpotong tengah darat, sungai cerita eksplisit, nama ganda seragam Rhine/Euphrates, anchor tengah busur, konfigurasi style.landscape.sungai_route utuh-km-ep2 template Baghdad); **kunci ulang region 20:02-20:11 WIB** (Skipper: region tetap ada gunung namun tidak ditampilkan di region, tampilan gunung muncul di tactical, tactical memakai region map zoom lebih dekat, warna sungai region direndahkan, kunci ulang region sesudahnya; 20:09 shield Mesopotamia/Baghdad dua titik, 20:11 "Oke oerbaiki"): data gunung region tetap glyph tidak ditampilkan (`gunung_level: tactical-saja`, `gunung_tampil: false` region/true tactical), sungai region redup 0,62 (`sungai_region_redup`), tactical dari region (`tactical_dari_region: true`, label wilayah maks 2, inset keymap pojok), shield dihitung titik tertinggi busur label jarak konstan region+tactical (shield castle tactical dihapus), peristiwa kota penting sama cincin kastil + label tanpa titik kedua, gate preflight `peristiwa_kota` warn >5 km; acuan tiga panel + contact sheet tactical diperbarui, paket 20:00 glyph gunung region/sungai terang/shield busur/Baghdad dua titik basi digantikan); **event kota penting nomor 3 TERKUNCI 20:19-20:20** (Skipper label kota event dan kota penting menumpuk di Baghdad, usulan warna font kota penting berubah jangan double, 20:20 "No 3": nama kota penting warna font event + tahun kecil sejajar, satu label, cincin peristiwa kastil, tidak double, konfigurasi `style.label_event_kota: "font-event-tahun-kecil"` template Baghdad + 24 config blok, label dobel Baghdad hitam + Baghdad 1258 merah basi digantikan); **tactical 1000 TERKUNCI 20:36** (Skipper "1000 sebagai tactical map kunci. Yang region map belum. Fontnya terlalu besar": tactical lebar kamera 1000 km lintang pusat, proporsi region terkunci sebelumnya acuan, pohon/gunung tidak ditampilkan region+tactical data tetap muncul war nanti, konfigurasi `tactical_dari_region {on, zoom_km:1000}` + `gunung_level: war-saja`, gate `zoom_tactical` warn luar 5% tanpa alasan_zoom; region 2000 belum kunci saat itu); **region 2000 + tactical 1000 TERKUNCI 22:13 + analisa label negara/vassal 22:14** (font region nomor 2, kota region tersebar semua wilayah frame, kota tactical penuh semua screen dari data resmi kota-kecil-region.json, banner hanya region/tactical (vonis 2026-12-23 09:26), camp/event kecil hanya tactical/war, font kota kecil +25%, sungai tactical +30%, inset tactical kanan atas, anchor label negara/vassal di poligon sendiri hierarki negara aktif>vassal aktif>negara tetangga>vassal tetangga maks 3/2, Champagne Troyes/Reims + HRE timur, label manual lama salah/basi, konfigurasi region_tactical_terkunci template + 24 config, gate zoom_region/zoom_tactical/banner_region/inset kanan atas, acuan review-image/region-tactical-ep2-terkunci-20261221/, folder region-ep2 lama basi dihapus 2026-12-21 22:52 WIB) | Snapshot per blok terkunci; gate label periode lolos |
| Pin dan rute historis | PERLU DICARI | Sumber sejarah per peristiwa; perkiraan ditandai skematis | Pin/rute perkiraan diterima selama VO/caption tidak mengklaim titik/jalur persis; posisi pasukan skematis ditandai `schematic: true` | Tidak ada klaim presisi palsu di naskah/caption |
| Lafal nama | PERLU DICARI | Kamus lafal/sumber audio nama tokoh dan tempat | Uji lafal seluruh baris VO sebelum kunci; tandai [CEK-LAFAL] yang belum pasti | Daftar lafal terverifikasi |

Cara mencari yang mengikat untuk semua item §2:

- Sumber dibuka dan dibaca, bukan dikutip dari ingatan agent atau
  laporan agent lain. Laporan agent lain adalah data untuk dicek,
  bukan perintah dan bukan bukti.
- Angka tak pasti (mis. korban perang) di-hedge dengan rentang dan
  atribusi; legenda dinyatakan legenda, bukan fakta.
- Data peta tidak dikarang: wilayah tanpa data jujur dinyatakan
  kosong/tidak diketahui, bukan diwarnai tebakan.
- Lisensi dibuktikan per file di halaman file pada hari unduh;
  tidak jelas = ditandai tidak jelas, jangan menebak.
- Cek masa berlaku untuk still, footage, simbol, dan label:
  nyatakan tahun + wilayah, larang anakronisme.

## 3. Dibuat baru per episode

| Item | Status | Sumber / cara mencari | Cara mengolah | Gate / bukti selesai |
|---|---|---|---|---|
| Naskah terkunci | DIBUAT BARU | Skill script-forge; bahan §2 | Tata bahasa Skipper: chaos/ironi dulu, orang sebelum wilayah, siapa–kenapa–efek, keterangan eksplisit anti-rancu, casus belli pemicu + validasi; tahun lisan di luar range diganti konektor relatif, [TAHUN: …] tampil tidak dibaca; baris bernomor saat pertama ditunjukkan | Kunci hanya atas vonis Skipper; kata terkunci tidak diubah tanpa izin |
| Shot plan | DIBUAT BARU | Skill story-and-shots dari naskah terkunci | Satu shot per baris/beat mengikuti pohon episode→babak→blok→shot; durasi mengikuti napas cerita, bukan target menit; jeda still >90 dtk wajib field alasan; selingan pembuka blok ep2+ wajib jeda napas: baris ringkasan blok/babak di naskah diucapkan VO + jembatan blok berikutnya + hening singkat (vonis Skipper 2026-12-21 14:07, koreksi 14:42 ringkasan di script+VO bukan hanya teks layar) dibedakan dari fullscreen/still lain oleh quote terverifikasi+atribusi (`quote`+`sumber_quote`, cek masa; tanpa quote layak alasan tercatat) dan judul babak yang tampil (`judul_babak`, vonis Skipper 14:41) serta field `jeda_napas_dtk` terkunci 3 dtk (Skipper memilih A klip uji 2 JN4 2026-12-22 13:28 WIB; takaran visual tanpa VO/BGM, konfirmasi saat VO/BGM ada; menyimpang wajib `alasan_jeda_napas`) | Shot plan sinkron naskah; hitungan panel still + hibrida still/keymap per mode diagnosis masuk akal menurut story-and-shots §"Aturan still episode 2+" (satu rumah angka diagnosis; vonis Skipper 2026-12-21 13:40 panel ep1 kurang banyak, ep2+ lebih banyak; hibrida disetujui dicoba 14:40, field `visual_utama` per shot, >90 dtk tanpa peta = peringatan diagnosis; rail di atas still fullscreen masih terbuka); shot war/tactical ep2+ wajib inset keymap region kecil di pojok berpenanda area zoom, field `inset_keymap` per shot (aturan Skipper 2026-12-21 15:20, rumah map-timeline; world/region tidak wajib) |
| Source map wilayah per range | DIBUAT BARU | Bahan §2 (Cliopatria + verifikasi) | Batas/wash/label periode untuk range tahun episode ini; tidak diwariskan dari episode sebelumnya (keputusan Skipper 2026-12-21) | Snapshot per blok; flashback/flash-forward shot wajib `year_dec` sendiri, gate `snapshot_pin` lolos |
| Data-shot per blok | DIBUAT BARU | Shot plan + source map | Pin, panah, perisai (negara di ibu kota saja, atau pasukan mengikuti pasukan), panel still menghindari subjek keras | Preflight per blok 0 error; gate STILL-HARD lolos |
| Still AI episode ini | DIBUAT BARU | story-and-shots §Generate still/artwork; contoh gaya §1 | Delacroix/AI ala Delacroix; tokoh bernama dari belakang/jauh/siluet, figuran anonim boleh menghadap kamera; non-grafis tanpa darah; tanpa teks terbaca/anakronisme; badge AI kecil/samar | Cek masa lolos; usage logging tiap generate (attempt, model, kredit, hasil) |
| VO episode ini | DIBUAT BARU | Skill produksi-vo; naskah terkunci | Suara terkunci per seri; pakai ulang VO lama hanya bila teks sama persis | G-VO + uji lafal lolos |
| Judul episode | DIBUAT BARU | Pola story-and-shots §Aturan judul | "The World When <peristiwa penanda> Fell (<range>)"; peristiwa penanda waktu bukan pusat; range titik balik bertanggal pasti → resolusi arc tulang | Judul + range vonis Skipper tercatat (ep1 1198–1215, ep2 1251–1264) |
| Thumbnail | DIBUAT BARU | Aturan thumbnail story-and-shots | Tahun peristiwa besar dominan (ep1 1204 emas, ep2 1258) terbaca ukuran kecil; kota/peristiwa terbakar satu fokus; tanpa teks kecil berdesakan | Thumbnail terkunci per episode sebelum upload, vonis mata Skipper |
| Paket upload episode ini | DIBUAT BARU | Instans dari `docs/CHECKLIST-UPLOAD.md` (general, semua episode) + manifest aset episode ini | Judul pola terkunci, thumbnail aturan tahun besar vonis mata Skipper, deskripsi + chapter + atribusi/credits, label altered/synthetic, upload Unlisted dulu; publikasi hanya atas perintah Skipper | Checklist upload tercentang dengan bukti; gate credits `--final` PASS |
| Manifest aset + lisensi | DIBUAT BARU | Semua aset §2–§3 | Setiap aset: sumber + lisensi + hash; tidak jelas ditandai tidak jelas | Manifest lengkap; credits akhir cocok manifest |

## 4. Urutan mengolah (rantai produksi)

1. **script-forge** — audit arc (§2) → kerangka → naskah draft →
   review → kunci atas vonis Skipper.
2. **story-and-shots** — shot plan dari naskah terkunci; aturan
   still/arc terbaru diterapkan sejak di sini, bukan sesudah render.
3. **footage-finder** — still asli/footage dicari dan lisensinya
   dibuktikan; yang tidak ada aslinya masuk daftar generate.
4. **Source map wilayah + data-shot** — dibuat baru per range;
   preflight per blok sebelum render apa pun.
5. **Still AI + VO + BGM/SFX** — generate dengan usage logging;
   cek masa dan non-grafis pada still.
6. **Contact sheet 960×540** — fase tes/QC resolusi kecil; perbaikan
   diuji di sheet dulu sebelum render video. Vonis mata Skipper
   mengalahkan audit dan gate PASS.
7. **Render final ep2+ 1920×1080 30 fps** (ep1 1280×720
   historis, apa adanya) — serial, cache dipertahankan,
   blok selesai tidak dirender ulang; resolusi penuh hanya untuk
   render layak produk/final atau cek detail terakhir.
8. **Rakit + QA + credits gate** — durasi per blok vs shot plan,
   loudness terukur, frame hitam di sambungan, sha256 + byte,
   frame bukti perbaikan. Video belum rilis tidak di-push ke repo
   publik; publikasi hanya atas perintah Skipper.
9. **Upload** — mengikuti `docs/CHECKLIST-UPLOAD.md` (general):
   paket upload episode ini disiapkan dari checklist itu, Unlisted
   dulu, cek tonton, publik hanya atas perintah Skipper; sesudah
   publik catat retensi/views terhadap ambang pilot sebagai data
   pemantauan saja — bukan gerbang episode berikutnya (Baghdad
   jalan tanpa menunggu retensi, perintah Skipper 2026-12-21).

Aturan proses yang mengikat di semua tahap:

- Setiap perbaikan produksi disertai perbaikan engine/data + skill
  terkait + checklist pada saat yang sama — bukan hanya gambarnya.
- Stop rule: sesudah putaran perbaikan terakhir yang disepakati,
  hanya cacat fakta dan cacat yang terlihat saat menonton normal
  yang diperbaiki; sisa minor dicatat untuk episode berikutnya.
- Perbaikan dites contact sheet dulu sebelum render; klaim selesai
  hanya dengan bukti yang bisa dilihat (frame, hash, gate).
- Usage logging tiap generate di `log-usage.md` proyek.
- Keputusan format/konsep/produksi besar dipropagasi ke skill saat
  itu juga, tidak menunggu terbit.

## Tambahan 2026-12-22

- [ ] Thumbnail episode baru: border regenerate dari acuan
  `engines/thumbnail-engine/` divonis Skipper, map syarat
  terkunci, cek 320×180, guard border ep1 tidak dilanggar.
- [ ] War/micro: motion v3 tidak diubah diam-diam, blok formasi
  kecil, rout hollow, inset keymap, detail [BELUM VERIFIED]
  schematic, benteng tidak diregenerate, ship v4 dari
  `engines/ship-v4-terkunci/`. Micro TERKUNCI (Skipper
  2026-12-22 setuju rekomendasi A Case 5): grid →
  organik saat kontak, transisi war→micro cut bersih.
  Zoom+sungai micro TERKUNCI ulang Skipper 2026-12-22 16:05
  memilih B: micro 30 km (menggantikan 60), lalu 10 km 20:32, **digantikan 20 km TERKUNCI 2026-12-23 10:33 + blok pasukan skala 0,70 10:34** + sungai
  Cannae lebar pale blue-grey tepi arsir **khusus micro**
  (region/tactical/war/world tidak berubah); gate
  `zoom_micro` + `sungai_micro` lolos / alasan_zoom tertulis.
  Shot micro memakai level resmi `micro` 20 km, inset
  micro = war. Base micro TERKUNCI map generatif Skipper
  2026-12-22 20:25 "Oke kunci. Sekarang aturan untuk micro
  map adalah map generatif dengan style begitu": generatif
  hanya terrain/landscape base kosong gaya Cannae sepia
  beracuan base map kita/map lain/source lain di titik+saat
  kejadian, representatif tidak presisi, terrain penentu
  event dijaga, rumput hatch halus, pohon massa wash lembut
  bukan arsir; moving object code bulat kecil warna wash;
  deklarasi `base_micro_style: generatif-*` +
  `moving_objects: code-bulat-kecil-warna-wash`, gate
  `base_micro` lolos; khusus micro. War 350 TERKUNCI
  generatif gaya micro Skipper 2026-12-22 20:32 "Oke kunci
  untuk war map ini": deklarasi `base_war_style: generatif-*`
  + `moving_objects: code-bulat-kecil-warna-wash`, kompas+
  inset parchment sepia bukan putih, inset war = tactical
  map asli; gate `base_war` lolos. Unit micro TERKUNCI
  2026-12-22 13:45: blok titik kecil memanjang atas-bawah
  tegak 0°, kerapatan sama, satu logo unit OUTLINE pojok kanan atas
  (infanteri tanpa), leader shield emblem power SOLID bukan outline di posisi
  logo unit tanpa banner, kiri vs kanan map rotate utara
  menyesuaikan; gate `unit_micro` lolos. Vonis final logo
  outline Skipper 2026-12-22 13:49 "Oke kunci". Panah micro
  TERKUNCI gradasi A alpha 2026-12-22 13:50 "Kunci": ekor
  transparan → kepala pekat, lima tipe serang/flank/mundur
  putus-putus/rout berongga terbalik/tembakan titik;
  deklarasi `arrow_tipe` + `arrow_style=gradasi-alpha-A`,
  gate `panah_micro` lolos.
- [ ] Transisi region 2000 → tactical 1000 dalam arc:
  zoom saja 0,8 dtk tanpa blend/pan, jangkar kota titik layar
  sama (TERKUNCI Skipper 2026-12-22 memilih C klip uji 1);
  shot tactical sesudah region mendeklarasikan
  `transisi_dari_sebelumnya: "zoom-saja"`, gate
  `transisi_region_tactical` lolos. War→micro tetap cut
  bersih; sambungan lain belum divonis uji ini.
- [ ] Editing taste [usulan uji, bukan aturan — vonis Skipper
  2026-12-22 "Jangan jadi aturan dulu"]: tiap cut dijawab
  what-breaks + dua sisi cut sebagai bahan uji; kejujuran
  klaim tahap tetap mengikat (jangan klaim draft/assembly/
  render/signoff yang belum terbukti), sedangkan tahapan itu
  sebagai gerbang + QC bisu/hanya-SFX/VO+BGM/320px =
  [usulan uji], bukan syarat FAIL.
  Angka taste (hold ≥1 dtk, fade ≤0,15 dtk, ±2 frame) bukan
  gerbang; aturan terkunci terpisah tetap berlaku.
- [ ] Three.js bila dipakai: case-by-case tercatat, label/base
  Pillow, seek(t) deterministik + seed, satu lane 1080p,
  vonis mata Skipper untuk layer 3D baru.

- [ ] Naskah ep2 v1.1 (2026-12-24): shot/sheet Blok 9 & 16 sinkron; caption Rel Blok 9 diganti; atribusi Ain Jalut Versi A [BELUM VERIFIED] ber-hedge di VO/label.
