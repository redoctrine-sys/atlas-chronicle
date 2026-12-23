# ATURAN AKTIF — map-timeline (indeks, bukan sumber aturan baru)

Dibuat 2026-12-23 untuk mencegah agent menghidupkan lapisan basi di
`SKILL.md` (aturan terbaru menumpuk kronologis di aturan terbaru menumpuk kronologis di
ekor file, lapisan lama tetap terbaca di depan). Berkas ini hanya
**indeks ringkas aturan aktif episode 2+** dengan penunjuk ke seksi
`SKILL.md`, config, dan gate. Ia tidak membuat aturan baru dan tidak
mengubah kunci Skipper. Episode 1 apa adanya, tidak dirender ulang.

## Urutan kebenaran bila konflik

1. **Kunci/vonis Skipper** menang atas semuanya.
2. **Berkas ini + config episode + gate** menang atas lapisan riwayat
   di badan `SKILL.md` (seksi lama yang sudah digantikan seksi lebih
   baru, komentar kronik, dan `references/riwayat.md`).
3. `references/riwayat.md` adalah arsip, bukan aturan berlaku.
4. Nomor baris di bawah adalah posisi per 2026-12-23 dan akan
   bergeser; **nama seksi adalah penunjuk utama**.

Config acuan episode 2: `engines/atlas-chronicle-1258/episode-1258.yaml`
(blok `style.*_terkunci`, juga 24 config blok). Gate preflight ep2+
menolak deklarasi yang menyimpang dari config itu (ERROR, bukan warn).

## Aturan aktif per topik (episode 2+)

| Topik | Aturan aktif | Penunjuk |
|---|---|---|
| Lima level | world / region **2000 km** / tactical **1000 km** / war **350 km** / micro **20 km** (Skipper 2026-12-23 10:33, menggantikan 10 km), blok pasukan micro skala **0,70** (10:34), semua terkunci; tactical menerapkan paket region; satu bahasa furniture semua level | SKILL §"Lima level map terkunci" (~1758); config `lima_level_terkunci`, gate `lima_level` |
| Micro denah | Bentuk **denah datar tampak atas** terkunci (footprint dinding + menara persegi + gerbang + blok atap + jalan + jembatan datar) di zoom berapa pun; **zoom micro 20 km terkunci** (2026-12-23 10:33 menggantikan 10 km); blok pasukan micro skala 0,70, logo 0,85; scale bar 0-2-4 km, inset WAR; **label nama kota micro dekat kota** (Skipper 2026-12-23 11:00): anchor_frac tepi denah wajib, rect label ke anchor maks 72px/1920, gate preflight `label_kota_micro` + pixel_qc `LABEL_KOTA_TERLALU_JAUH`; **blok garnisun micro rapat dinding, bukan tengah kota** (Skipper 2026-12-23 11:19): sektor dalam kota >=0,09 frame dari site, warna biru terbaca (72,102,140) bukan nyaris hitam (38,48,72), pengepung di luar dinding, bangunan denah parchment datar; gate preflight `blok_tengah_kota_micro` | SKILL §"Micro denah castle" (~1777); config `castle_micro_terkunci`, gate `castle_micro` |
| Border | Sobekan plat buku: border ikut tersobek, luar sobekan **putih murni**, outline edge **gradasi lembut** (8 px dalam + 5 px luar, peak alpha 0,52, tinta 116,84,50); tanpa line/wash tepi terpisah | SKILL §"Frame furniture" (~1596); config `frame_furniture_terkunci`, gate `frame_furniture` |
| Timeline | **Tidak ada timeline bar/scroll** di frame ep2+ | SKILL §"Frame furniture"; config `frame_furniture_terkunci.timeline_bar`, gate `frame_furniture` menolak deklarasi `timeline_bar` |
| Judul atas | Center, format **`Act {babak}. {Arc}: {Blok} ({tahun})`**; prolog/epilog **`Prologue: {Blok} ({tahun})`** / **`Epilogue: {Blok} ({tahun})`** (tanpa Act/arc). Divider acanthus: ornamen di **atas** teks, bawah **garis saja**, tanpa border samping/panel persegi. Skala **90%**, **y62**/1080p di bawah border, ornamen **ditinggikan (58 px, aspek dijaga, tidak gepeng)**, rect tinggi 108, font AlegreyaSC-Bold 31 px, zona judul keep-out label | SKILL §"Judul atas region" (~1735) + §"Tiga perubahan judul atas" (~1747) + §"Judul skala 90%…" (~1769) + §"Empat perbaikan Opus" butir 4 (~1783); config `judul_atas_region_terkunci`, gate `judul_atas_region` |
| Subtitle | Plakat perkamen A, **Alegreya 24 px**/1080p, box acuan 2 baris **515×71**, lebar mengikuti cue ×1,30, maks 2 baris × 42 karakter, dasar **y1029**, bawah-tengah; disembunyikan hanya selama kartu kutipan (L27) | SKILL §"Subtitle A plakat perkamen font 24" (~1560); config `subtitle_terkunci`, gate `subtitle_plakat` |
| Inset | Parent map **asli** (region=world, tactical=region, war=tactical asli, micro=war), **272×154**/1080p, kanan atas, jarak **32 px** dari tepi dalam border; border sama plakat subtitle (radius 8, garis ganda sepia); tab font Alegreya Bold 15 px | SKILL §"Frame furniture" + §"Shield negara…" (~1703, inset region=world 22:24); config `frame_furniture_terkunci` + `region_inset_world_terkunci`, gate `frame_furniture`/`region_inset_world` |
| Legend | B ringkas kontekstual (hanya simbol yang dipakai shot itu), **lebar 272** persis inset, di bawah inset jarak **20 px**, border sama plakat subtitle, font **Alegreya** (judul Bold 19, label Medium 18), **tanpa entri Shield**; region **272×112**; **world tanpa legend** | SKILL §"Frame furniture" + §"Shield negara…" + §"Tiga perubahan judul atas + font legend/inset"; config `frame_furniture_terkunci` + `font_legend_inset_terkunci`, gate `frame_furniture`/`font_legend_inset` |
| World | **B parchment olive** (daratan olive-sage), **tanpa legend**; laut world **tonality persis LAND micro kandidat D, TIDAK kebiruan** (Skipper 2026-12-23 07:04 "D"; koreksi 06:58 acuan land micro bukan sungai micro; acuan land micro 245,217,169, hasil sea 242,215,167, pigmen wash 248,219,170 opacity 0,75); **tanpa border oval globe Robinson, warna laut menyatu satu sampai tepi frame** (selection sea wash `~land` seluruh frame, bukan `OCEAN_ONLY` terpotong globe; meridian tepi lon ±180 tidak digambar; Skipper 2026-12-23 06:02); **touchup land-sea opsi D dosis naik 1,25 terkunci** (Skipper 07:17 "D. Tapi dosisnya dinaikan sedikit": renderer `render(touchup_land_sea=1.25)` land olive diperdalam gain kanal 0,925/0,950/0,925 di selection LAND_MASK + garis pantai sepia 84,64,42 alpha 219 lebar UW+1, sea D tidak disentuh tetap dalam range coklat; terukur sea 243,215,168 land interior 217,201,146; inset WORLD region ikut world final ini) | SKILL §"World B parchment olive tanpa legend" (~1649) + §"Empat perbaikan Opus" butir 1; config `world_parchment_terkunci` + `sea_region_terkunci.level_world`, gate `world_parchment`/`sea_region` |
| Region/tactical coloring | Region **A parchment penuh, wash dosis +1 gradasi** (tepi 16 px fill tengah 0,15, **bukan HARD H3** — koreksi Skipper 2026-12-23 11:09: gradasi dikembalikan ke config ep2 sebagai `style.border_gradasi`); tactical menerapkan paket region. Laut region+tactical **kebiruan lembut wash** (pigmen 172,199,217, **opacity rata-rata 0,75**, bukan solid), digambar sebagai layer dasar lewat **masking selection `~land` dari land mask asli base** di `render_base` sebelum pantai/tekstur/label/furniture | SKILL §"Region A parchment penuh wash dosis +1" (~1674) + §"Judul skala 90% + sea kebiruan" update wash + koreksi masking (~1770–1782); config `region_parchment_terkunci` + `sea_region_terkunci`, gate `region_parchment`/`sea_region` |
| Regrading | War/micro **acuan warna**, tidak digrade ulang; world/region/tactical `grade_base` SEKALI di layer base (paper+terrain) sebelum sea wash/wash dosis +1/label/furniture, target bersama dosis per level resep Opus 2026-12-23; **land region/tactical DOSIS +1 terkunci** (Skipper 07:10, gain region 1,190/0,980/0,820 tactical 1,190/0,975/0,800 sat 1,18 kontras 1,05 knee 0,97; region land 243,218,170 dE1,2 tactical 242,219,171 dE2,1 ke land micro 245,217,169; coklat1/2/3 + kandidat land micro tidak dipilih); **range coklat RGB terkunci** target median sea world 242,215,167 / land region 241,220,163 / land tactical 241,221,162 / land war 242,215,167 / land micro 245,218,170, median diizinkan ±(8,8,10), p25–p75 di `RANGE_COKLAT` modul+config, gate menolak deklarasi di luar range; **median land diukur dari parchment daratan NON-WASH** (crop body, tan R>G>B R-G 8–45 G-B 30–85 rerata>175, `pixel_qc.median_land_parchment`/`cek_coklat_land`) — median seluruh frame sesudah wash mengukur wash, bukan land (produksi Blok 4 sat<0,45: 231,213,157/224,216,163 vs non-wash 243,213,155/247,216,160 dalam range); inset parent dari output final level asal tergrade; sidecar `.grade.json` wajib; `grade_frame` lama diagnostik saja | SKILL §"Regrading warna map acuan war/micro" (~1762); config `regrading_war_micro_terkunci`, gate `regrading_war_micro` |
| Shield negara | Charge hanya bila **terverifikasi entitas+tanggal**, sumber di registry `SHIELD_NEGARA`; ragu = **shield polos** warna dinasti terdokumentasi/wash. **Salib bukan default**; **crescent generik dilarang** (bukan penanda Muslim generik abad 12–13); elang Saladin/Zengid tidak digambar. Ukuran lama dipertahankan (contoh region 2000: **50×61**/1080p); **shield field terang wajib kontras** (Skipper 2026-12-23 "Aku ingin kontras": Mongol putih polos isi 252,248,238 lebih terang dari krem panel + outline sepia gelap 92,64,32 tebal 0,14w di `draw_shield_kecil`, tanpa emblem/garis dalam baru; shield krem lama 246,239,222 outline emas tipis tertangkap gate `BLOK_KREM_PANEL`) | SKILL §"Shield negara, river curve…" (~1703); config `shield_river_plakat_terkunci`, gate `shield_river_plakat` |
| Panel data sheet | **Variasi 3 terkunci** (Skipper 2026-12-23 11:01 "Nice. Kunci ini"): **T3 tokoh** portrait generatif outline court-card krem scale proporsional kepala utuh, atas portrait rata tulisan nama, judul nama **merah peristiwa**, shield 50×61 sejajar judul+subjudul; **P3 peristiwa+akibat**; **A3 angka hedge-first** klaim berdampingan redup bukan coret; **chip C3c** pita tanggal merah. Renderer produksi `ep2_frame.compose_ep2` dari `shot.panel_data`, gate `cek_peletakan_t3` | `PANEL-DATA-SHEET.md`; config `panel-data-sheet.json`, engine `mapstyle/panel_datasheet.py` |
| Sungai | **River curve** mulus (Chaikin pada centerline sumber) semua level, jalur tidak dipindah; label format **"Nama R."**, anchor tengah busur cara lama (presisi dua sisi sudah di-revert); label tanpa garis terlihat tidak ditampilkan | SKILL §"Shield negara…" + §"Revert river, sea presisi disimpan" (~1726); config `label_sea_presisi_terkunci`, gate `label_sea_presisi` |
| Label laut | Presisi disimpan: footprint teks+ombak wajib di air bila mask ada, jarak pantai dimaksimalkan, area aman, bebas tabrakan | SKILL §"Font river/sea presisi" bagian laut (~1717) + §"Revert river…"; config `label_sea_presisi_terkunci`, gate `label_sea_presisi` |
| Kota penting | Logo kastel **cakram (disc) saja, tanpa ring** | SKILL §"Shield negara…"; config `shield_river_plakat_terkunci.kota_penting`, gate `shield_river_plakat` |
| Banner/pasukan | **Banner hanya di region dan tactical** (vonis Skipper 2026-12-23 09:26-09:28, menggantikan tactical/war); war/micro/world tanpa banner. Banner tampil bila shot mendeklarasikan pasukan beraksi (`banner_pasukan` data-shot), bukan wajib tiap shot region/tactical. Unit war/micro: **blok bulat kecil warna wash** bergerak code, **logo unit outline** (infanteri tanpa), **leader shield solid** menggantikan logo unit di posisinya | SKILL §"Ikon pasukan banner TERKUNCI" (~973) + §"War/micro, editing taste, Three.js" (~1303); config `region_tactical_terkunci.banner_hanya` + `war_micro_terkunci.unit_micro_terkunci` |
| Panah | **Gradasi A** (alpha ekor transparan → kepala pekat), **lima tipe**: serang gradasi padat, flank gradasi melengkung tipis, mundur putus-putus+gradasi, rout berongga gradasi terbalik, tembakan titik membesar+pekat | SKILL §"War/micro, editing taste, Three.js"; config `war_micro_terkunci.panah_micro_terkunci`, gate `panah_micro` |
| Base war/micro | **Generatif hanya terrain/landscape** base kosong beracuan base map kita/map lain/source lain di titik+saat kejadian (representatif, terrain penentu event dijaga; rumput hatch, pohon massa wash lembut); **moving object/pasukan tetap code** | SKILL §"War/micro, editing taste, Three.js"; config `war_micro_terkunci.base_war_terkunci`/`base_micro_terkunci`, gate `base_war`/`base_micro` |
| Jeda napas | Selingan fullscreen antar-blok/antar-babak: quote terverifikasi + judul babak di layar, ringkasan blok/babak diucapkan VO; hening **3 detik** terkunci | SKILL §"Aturan still episode 2+ — penunjuk" (~417) → `story-and-shots` §"Aturan still episode 2+" (`jeda_napas_dtk` = 3) |
| Transisi | Region→tactical dalam arc: **zoom saja 0,8 detik** (tanpa blend/pan, jangkar titik layar sama); war→micro cut bersih | SKILL §"Inset keymap…" / config `region_tactical_terkunci.transisi_region_tactical_dtk: 0.8`, `war_micro_terkunci.transisi_war_micro` |
| Editing taste | **[usulan uji, BUKAN aturan]** — jangan jadikan gate/aturan sebelum lolos uji dan divonis Skipper | SKILL §"War/micro, editing taste, Three.js" butir editing taste (~1522) |
| Konsep/fakta/label | Konsep berdaulat, seleksi event, doktrin fakta, label per frame, hierarki label: tetap §0 (L1–L33) + §"Hierarki label TERKUNCI" (~1014), kecuali butir yang digantikan tabel di bawah (mis. rel timeline L13 hanya episode 1) | SKILL §0 (~19), §4 (~297), §"Hierarki label TERKUNCI" |

## SUDAH DIGANTIKAN / DIBATALKAN — jangan dihidupkan lagi

| Hal basi | Digantikan oleh |
|---|---|
| Timeline bar / scroll paper di bawah frame ep2+ (termasuk subtitle "14 px di atas timeline scroll") | Tanpa timeline; dasar subtitle y1029 (21:19/21:26) |
| Rel timeline kanan 160 px + area peta 1120×623 (L13) untuk ep2+ | Hanya episode 1 apa adanya; ep2+ fullscreen + furniture di atas |
| Border legend/inset **floral** | Dibatalkan 22:07; border legend+inset = plakat subtitle radius 8 garis ganda sepia |
| Legend polos persegi tajam / border legend = border inset persegi | Plakat perkamen sama box subtitle (22:08/22:10) |
| Legend lebar **304** (region) | Lebar tetap **272** persis inset; yang ditambah tinggi region ke 112 ke bawah (koreksi 22:34 "bukan sampingnya") |
| Inset 340×192; legend lebar tidak sama inset; legend menempel border | Inset 272×154 jarak 32; legend 272 di bawah inset jarak 20 |
| Ring/cincin kota penting & cincin peristiwa kastil | Cakram kastel saja, ring dihapus seluruhnya |
| Subtitle **40 px**; subtitle B klasik / C halo tanpa plakat; band cokelat-hitam ep1 untuk ep2+ | Plakat A Alegreya 24 px, box acuan 515×71 |
| Micro **60/30/10 km** sebagai zoom terkunci | Zoom micro **20 km** (2026-12-23 10:33) + blok pasukan skala 0,70 (10:34); sungai Cannae khusus micro tetap |
| Micro 10 km / blok pasukan ukuran lama (54x132) | Micro 20 km + blok skala 0,70 (37,8x92,4), logo skala 0,85 (2026-12-23 10:33/10:34) |
| Castle/building micro piktorial 3D, menara berdiri, atap oranye berdiri | Denah datar tampak atas |
| Sea **solid fill penuh** (188,206,209 solid) | Wash opacity 0,75, tekstur parchment tembus |
| Sea **fill paksa di atas frame jadi** (polygon pantai kira-kira + heuristik warna piksel + recolor; fungsi recolor dihapus) | Masking selection `~land` land mask asli base di `render_base` sebelum pantai/tekstur/label/furniture |
| Patch clone persegi + `harmoniskan_patch` sesudah furniture; builder membuka PNG frame contoh | Render dari base/data; tidak ada patch/harmonisasi sesudah furniture; diff dengan/tanpa furniture = 0 di luar rect furniture+12 px |
| Border oval globe Robinson di world (laut dua nada: wash di dalam oval, kertas terang di luarnya) | Tanpa border oval; laut menyatu satu sampai tepi frame (06:02) |
| **World kebiruan** (sea world ikut wash kebiruan 23:40–23:52) | Sea world D tonality land micro (bukan sungai micro) (00:01); kebiruan hanya region+tactical |
| Sea region = warna sungai war (212,197,164, 23:24); sea krem terang lama | Wash kebiruan lembut region+tactical (pigmen 172,199,217, opacity 0,75) |
| Judul atas-kiri plakat polos tanpa tahun (22:41) | Center divider acanthus + tahun (22:49–23:02) |
| Panel ornamental/persegi/pita untuk judul; ornamen cermin di bawah teks | Ornamen atas saja, bawah garis saja, tanpa border samping/panel |
| Judul skala penuh di y8 menumbuk border; judul **gepeng** (ornamen ter-scale ke bawah, tinggi 43/rect 92) | Skala 90% y62; ornamen ditinggikan 58 px aspek dijaga, rect 108 |
| Font legend/inset Alegreya Sans; font legend/inset 24 px semua | Alegreya sama subtitle, size disesuaikan (19/18/15) |
| Legend world; world A parchment penuh; region B olive | World B olive tanpa legend; region A parchment wash dosis +1 |
| Shield salib default; crescent penanda Muslim generik; elang Saladin/Zengid; shield diperbesar dari ukuran lama | Shield polos terverifikasi, ukuran lama 50×61 contoh region |
| River poligon/garis patah tajam; label sungai presisi dua sisi/segmen lurus (22:12) | River curve; label sungai revert anchor tengah busur (22:24), sea presisi tetap |
| Banner di war/micro/world | Banner hanya region/tactical (2026-12-23); war/micro unit blok + logo outline + leader shield solid |
| Wash **HARD H3** pekat fill+border saturasi asli; gradasi dibersihkan dari config | Wash **dosis +1 gradasi** tepi 16 px fill tengah 0,15 (koreksi Skipper 2026-12-23 11:09 "Dibilang ga pakai hard h3. Pakai dosis +1") |
| Card tokoh renderer lama (font 44, shield menabrak judul, kepala menyentuh tepi); panel siluet/segel C3/eksplorasi belum dikunci | Panel variasi 3 terkunci 11:01: T3 B1 krem scale kepala utuh atas rata nama merah, P3, A3, chip C3c |
| Label nama kota micro jauh dari kota | Label dekat anchor kota maks 72px/1920 (11:00), gate label_kota_micro |
| Editing taste dibaca sebagai aturan/gate | [usulan uji, BUKAN aturan] sampai divonis Skipper |

## String basi di config — jangan ditafsirkan sebagai aturan hidup

String basi config dibersihkan 2026-12-23 (rereview Opus): model subtitle `A-plakat-perkamen-bawah-tengah`, key `shield_river_plakat_terkunci`, `rail` ep1 dan `panel_still.rel_timeline_px`/`area_peta_px` dihapus dari ep2, judul `tinggi_px_1080p: 108`, inset kebiruan dipecah `inset_world_kebiruan: false` + `inset_region_kebiruan: true`, acuan visual lima level = frame final 20261223. Alias nama lama hanya diterima gate masa transisi, bukan aturan.

## Batas jujur indeks ini

- Indeks ini merangkum kunci yang sudah ada; ia bukan bukti integrasi
  renderer produksi selesai. `SKILL.md` sendiri mencatat integrasi
  border sobekan/subtitle plakat/regrading/base generatif ke render
  produksi final belum selesai — jangan klaim frame final sudah
  memakainya sebelum dirender dan dicek mata Skipper.
- Posisi pasukan/denah pada frame contoh schematic **BELUM VERIFIED**.
- Label ZENGID Mosul 1257 sudah dikoreksi 2026-12-23: deny-list
  `not_after` 1233 + polity-override MOSUL 1251-1259 (shield polos wash);
  snapshot Cliopatria eksternal masih bernama Zengid Dynasty, koreksi
  hanya lapisan repo, batas polygon schematic snapshot. Vonis Skipper
  2026-12-23 06:02 WIB: "MOSUL oke, warna wash lama dipertahankan" —
  warna wash lama dipertahankan sesuai vonis itu, bukan kunci warna
  baru terpisah; override tersambung di 24 config episode 2
  (`polity_override_file: data/polity-override.json`).
- Bila vonis Skipper baru mengubah kunci, perbarui berkas ini, config,
  gate, dan seksi `SKILL.md` terkait pada saat yang sama; jangan
  biarkan indeks ini jadi lapisan basi berikutnya.

## Aturan proses anti-revert (vonis Skipper 2026-12-23 11:22-11:23)

Skipper: "Bersihkan keputusan-keputusan lama juga" + "Sehingga hal ini
tidak terjadi lagi" (sesudah card tokoh lama dan wash HARD H3 sempat
tampil lagi padahal sudah digantikan). Pengaman wajib:

1. **Satu sumber aturan aktif**: berkas ini + config episode + gate.
   Skill/dokumen lain menunjuk ke sini, tidak menyalin aturan yang
   bisa basi sendiri; salinan yang terpaksa ada wajib ikut diperbarui
   pada vonis yang sama.
2. **Keputusan digantikan wajib ditandai saat keputusan baru dikunci**:
   pada saat yang sama, seksi lama di `docs/KEPUTUSAN-DAN-PERTIMBANGAN.md`
   diberi tag `[DIGANTIKAN <tanggal> <keputusan baru> — riwayat]`,
   baris ditambah ke tabel "SUDAH DIGANTIKAN" di berkas ini, dan
   config/gate/skill diperbarui. Riwayat arsip tidak dihapus.
3. **Gate menolak dua aturan bertentangan aktif**:
   `python3 tools/cek_aturan_aktif.py` wajib lolos sebelum hasil
   ditunjukkan/commit; ia memindai docs/skills/config ep2/shot plan
   dan menolak asersi lama (HARD H3, micro 10 km, banner
   tactical/war, panel belum dikunci, sea sungai micro) yang tidak
   ditandai digantikan. Pola keputusan baru yang menggantikan lama
   wajib ditambah ke pemeriksa itu pada vonis yang sama.
4. **Diff terhadap acuan terkunci sebelum ditunjukkan ke Skipper**:
   hasil produksi dibandingkan dengan frame/card acuan terkunci
   (portrait, posisi, shield, judul, wash, label) — hanya dimensi
   yang diperintahkan boleh berubah; perbedaan lain = perbaiki dulu,
   jangan ditunjukkan sebagai hasil.
