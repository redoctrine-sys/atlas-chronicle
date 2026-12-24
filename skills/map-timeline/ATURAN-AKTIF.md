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
| Acuan terkunci tunggal | **Satu manifest `tools/acuan-terkunci.json`** (file+sha256+ciri per level) adalah satu-satunya acuan terkunci (preventif Skipper 2026-12-23 19:25); sheet/frame/config tidak jadi acuan sendiri-sendiri. World = `world-olive-fill-kuat-20261223.png` (outline pantai sepia dosis 1,25 tetap + fill olive diperkuat 19:50 + sea D, label tidak diperbaiki), region = `region-wash-kuat-terkunci-20261223.png`, tactical = `tactical-wash-kuat-terkunci-20261223.png` (Skipper 20:55; `region-map-20261223.png` dan `tactical-target-war-20261223.png` DITARIK di manifest, jangan ditunjuk), semua file acuan ada di `~/workspace/your_files/`, acuan world dan micro dipakai terbatas ([G24-ACUAN]), target RGB region/tactical = war 242,215,167, war = grading-fix acuan warna, micro = 20 km garnisun dinding. Gate `cek_aset_basi.py acuan --verifikasi-manifest` + `acuan --level <level> <frame>` dan `pixel_qc.cek_coklat_land` semua level menolak frame ukuran/median tan/outline tidak cocok; file ditarik ditolak walau tercatat segar | `tools/acuan-terkunci.json`; gate `tools/cek_aset_basi.py`, `mapstyle/pixel_qc.py` |
| Lima level | world / region **2000 km** / tactical **1000 km** / war **350 km** / micro **20 km** (Skipper 2026-12-23 10:33, menggantikan 10 km), blok pasukan micro skala **0,70** (10:34), semua terkunci; tactical menerapkan paket region; satu bahasa furniture semua level | SKILL §"Lima level map terkunci" (~1758); config `lima_level_terkunci`, gate `lima_level` |
| Micro denah | Bentuk **denah datar tampak atas** terkunci (footprint dinding + menara persegi + gerbang + blok atap + jalan + jembatan datar) di zoom berapa pun; **zoom micro 20 km terkunci** (2026-12-23 10:33 menggantikan 10 km); blok pasukan micro skala 0,70, logo 0,85; scale bar 0-2-4 km, inset WAR; **label nama kota micro dekat kota** (Skipper 2026-12-23 11:00): anchor_frac tepi denah wajib, rect label ke anchor maks 72px/1920, gate preflight `label_kota_micro` + pixel_qc `LABEL_KOTA_TERLALU_JAUH`; **blok garnisun micro rapat dinding, bukan tengah kota** (Skipper 2026-12-23 11:19): sektor dalam kota >=0,09 frame dari site, warna biru terbaca **(45,105,185)** bukan nyaris hitam — biru (72,102,140) [DIGANTIKAN 2026-12-24] masih terbaca titik hitam di war (Skipper 2026-12-24 07:07); **titik pasukan war/micro wajib terbaca warna pihaknya, tidak ada titik hitam/nyaris hitam**: Mongol merah (168,52,42), Abbasid biru (45,105,185) kanonik `micro_dot.MERAH_MONGOL/BIRU_ABBASID`, warna data pihak lain diangkat `micro_dot.warna_titik_terbaca` (saturasi>=0,55, value>=175, hue tetap), warna akromatik gelap ditolak engine + gate preflight `warna_titik_pasukan`; pooling tepi titik 0,88/alpha55 (bukan 0,72/75 cincin gelap), pengepung di luar dinding, bangunan denah parchment datar; gate preflight `blok_tengah_kota_micro`; **ATURAN TERKUNCI pasukan beraksi (Skipper 2026-12-24 07:39 "Jadikan ini aturan"):** blok pasukan war/micro hanya digambar bila beraksi/bergerak di shot itu; Garnisun diam dan tidak melakukan kontak tidak digambar (Skipper 2026-12-24 07:39 "Garnisun diam dan tidak melakukan kontak"; syarat gabungan: kalau garnisun melakukan kontak — sortie, bertahan di tembok saat kontak, keluar menyerah — barulah tampil) di war map; legend hanya pihak yang bloknya tampil. Kontingen vassal yang disebut VO wajib blok warna sendiri + label asal + masuk bergerak bersama pengepung. Kontak wajib di shot kontak naskah (banjir: air gerak.banjir + morph + rout); frame pengepungan sebelum kontak bukan pertempuran tanpa kontak. Keluar castle hanya bila naskah menyebut keluar/menyerah; sortie tidak dikarang. Gate `pasukan_beraksi`. Banjir/air war/micro wajib wash kebiruan tak beraturan mengikuti terrain/kanal, mengalir dari sumber tanggul/kanal jebol menutupi kamp, tepi gradasi seperti sea wash; lingkaran/oval geometris DILARANG (Skipper 2026-12-24 08:02 lingkaran biru B4-09 terbaca geometri, bukan air membanjiri kamp). Data `gerak.banjir`: bentuk wash-tak-beraturan + sumber_frac + kamp_frac + poligon_frac >=8 titik simpangan radius >=0,12; pusat_frac/radius_frac ditolak gate preflight `banjir_bentuk` + movement.periksa. Kamp yang dibanjiri berada di dalam area air, label kanal/tanggul + kamp terbaca tidak menutupi subjek, legend Flood; titik kamp/tanggul schematic [BELUM VERIFIED]. | SKILL §"Micro denah castle" (~1777); config `castle_micro_terkunci`, gate `castle_micro` |
| Border | Sobekan plat buku: border ikut tersobek, luar sobekan **putih murni**, outline edge **gradasi lembut** (8 px dalam + 5 px luar, peak alpha 0,52, tinta 116,84,50); tanpa line/wash tepi terpisah | SKILL §"Frame furniture" (~1596); config `frame_furniture_terkunci`, gate `frame_furniture` |
| Timeline | **Tidak ada timeline bar/scroll** di frame ep2+ | SKILL §"Frame furniture"; config `frame_furniture_terkunci.timeline_bar`, gate `frame_furniture` menolak deklarasi `timeline_bar` |
| Judul atas | Center, format **`Act {babak}. {Arc}: {Blok} ({tahun})`**; prolog/epilog **`Prologue: {Blok} ({tahun})`** / **`Epilogue: {Blok} ({tahun})`** (tanpa Act/arc). Divider acanthus: ornamen di **atas** teks, bawah **garis saja**, tanpa border samping/panel persegi. Skala **90%**, **y62**/1080p di bawah border, ornamen **ditinggikan (58 px, aspek dijaga, tidak gepeng)**, rect tinggi 108, font AlegreyaSC-Bold 31 px, zona judul keep-out label. **Judul hanya muncul beberapa detik di awal blok lalu fade, menyisakan tahun di pojok kiri atas yang tetap tampil** (aturan Skipper 2026-12-23 21:06 atas klip Blok 4; war/micro tahun digeser kanan kompas). Angka tampil **3,0 dtk + fade 0,5 dtk = UJI belum kunci** (Skipper tidak menyebut angka; jangan dikutip sebagai vonis, menunggu vonis mata klip berikutnya) | SKILL §"Judul atas region" (~1735) + §"Tiga perubahan judul atas" (~1747) + §"Judul skala 90%…" (~1769) + §"Empat perbaikan Opus" butir 4 (~1783); config `judul_atas_region_terkunci` (`tampil_awal_dtk_uji`/`fade_dtk_uji`/`tahun_pojok`), gate `judul_atas_region`, engine `ep2_frame.judul_alpha`/`draw_tahun_pojok` + `block_engine t_blok=t` |
| Subtitle | Plakat perkamen A, **Alegreya 24 px**/1080p, box acuan 2 baris **515×71**, lebar mengikuti cue ×1,30, maks 2 baris × 42 karakter, dasar **y1029**, bawah-tengah; disembunyikan hanya selama kartu kutipan (L27) | SKILL §"Subtitle A plakat perkamen font 24" (~1560); config `subtitle_terkunci`, gate `subtitle_plakat` |
| Inset | Parent map **asli** (region=world, tactical=region, war=tactical asli, micro=war), **272×154**/1080p, kanan atas, jarak **32 px** dari tepi dalam border; border sama plakat subtitle (radius 8, garis ganda sepia); tab font Alegreya Bold 15 px | SKILL §"Frame furniture" + §"Shield negara…" (~1703, inset region=world 22:24); config `frame_furniture_terkunci` + `region_inset_world_terkunci`, gate `frame_furniture`/`region_inset_world` |
| Legend | B ringkas kontekstual (hanya simbol yang dipakai shot itu), **lebar 272** persis inset, di bawah inset jarak **20 px**, border sama plakat subtitle, font **Alegreya** (judul Bold 19, label Medium 18), **tanpa entri Shield**; region **272×112**; **world tanpa legend** | SKILL §"Frame furniture" + §"Shield negara…" + §"Tiga perubahan judul atas + font legend/inset"; config `frame_furniture_terkunci` + `font_legend_inset_terkunci`, gate `frame_furniture`/`font_legend_inset` |
| World | **B parchment olive** (daratan olive-sage), **tanpa legend**; laut world **tonality persis LAND micro kandidat D, TIDAK kebiruan** (Skipper 2026-12-23 07:04 "D"; koreksi 06:58 acuan land micro bukan sungai micro; acuan land micro 245,217,169, hasil sea 242,215,167, pigmen wash 248,219,170 opacity 0,75); **tanpa border oval globe Robinson, warna laut menyatu satu sampai tepi frame** (selection sea wash `~land` seluruh frame, bukan `OCEAN_ONLY` terpotong globe; meridian tepi lon ±180 tidak digambar; Skipper 2026-12-23 06:02); **touchup land-sea opsi D dosis naik 1,25 terkunci** (Skipper 07:17 "D. Tapi dosisnya dinaikan sedikit": renderer `render(touchup_land_sea=1.25)` land olive diperdalam gain kanal 0,925/0,950/0,925 di selection LAND_MASK + garis pantai sepia 84,64,42 alpha 219 lebar UW+1, sea D tidak disentuh tetap dalam range coklat; terukur sea 243,215,168 land interior 217,201,146; **fill olive diperkuat Skipper 19:50** `touchup_fill_olive=0,35` hanya gain land total 1,60, outline sepia/label tidak diubah, land interior 212,198,143, acuan `world-olive-fill-kuat-20261223.png`; inset WORLD region ikut world final ini) | SKILL §"World B parchment olive tanpa legend" (~1649) + §"Empat perbaikan Opus" butir 1; config `world_parchment_terkunci` + `sea_region_terkunci.level_world`, gate `world_parchment`/`sea_region` |
| Region/tactical coloring | Region **A parchment penuh, wash dosis +1 gradasi wash kuat TERKUNCI** (Skipper 2026-12-23 20:55 "Oke kunci" atas uji 20:15, model gradasi sama, render ulang base bukan patch): tepi 16 px, **peak act 0,80 bg 0,55 vas 0,65 grey 0,44, fill tengah 0,24, lebar gradasi 16 px**, bukan HARD H3 (koreksi 11:09). **ATURAN BARU 20:55: wash region+tactical JANGAN menyerupai parchment: wash tidak boleh sewarna/menyatu dengan parchment base, wajib terbaca beda dari parchment (Skipper 2026-12-23 20:55).** Pengaman terukur: gate preflight menolak config peak/fill menyimpang dari angka terkunci; beda wash-vs-parchment per frame belum ada ambang piksel terverifikasi sehingga cek mata wajib dan ambang tidak dikarang. Acuan manifest region `region-wash-kuat-terkunci-20261223.png` + tactical `tactical-wash-kuat-terkunci-20261223.png` (frame lama ditarik). Laut region+tactical **kebiruan lembut wash** (pigmen 172,199,217, opacity rata-rata 0,75), layer dasar masking selection `~land` land mask asli sebelum pantai/tekstur/label/furniture | SKILL §"Region A parchment penuh" + §"Border gradasi"; config `region_parchment_terkunci`+`border_gradasi` peak/fill, gate `region_parchment`, manifest acuan |
| Regrading | War/micro **acuan warna**, tidak digrade ulang; world/region/tactical `grade_base` SEKALI di layer base (paper+terrain) sebelum sea wash/wash dosis +1/label/furniture, target bersama dosis per level resep Opus 2026-12-23; **land region/tactical DOSIS +1 terkunci** (Skipper 07:10, gain region 1,180/0,950/0,835 tactical 1,170/0,935/0,810 sat 1,18 kontras 1,05 knee 0,97; **target region/tactical = war Skipper 19:48 kurang coklat**, terukur region map 243,216,170 tactical 247,216,168); **range coklat RGB terkunci** target median sea world 242,215,167 / land region 242,215,167 / land tactical 242,215,167 / land war 242,215,167 / land micro 245,218,170 (target lama region 241,220,163/tactical 241,221,162 **[DIGANTIKAN 2026-12-23 19:48]**), median diizinkan ±(8,8,10), p25–p75 di `RANGE_COKLAT` modul+config, gate menolak deklarasi di luar range; **median land diukur dari parchment daratan NON-WASH** (crop body, tan R>G>B R-G 8–45 G-B 30–85 rerata>175, `pixel_qc.median_land_parchment`/`cek_coklat_land`) — median seluruh frame sesudah wash mengukur wash, bukan land (produksi Blok 4 sat<0,45: 231,213,157/224,216,163 vs non-wash 243,213,155/247,216,160 dalam range); inset parent dari output final level asal tergrade; sidecar `.grade.json` wajib; `grade_frame` lama diagnostik saja | SKILL §"Regrading warna map acuan war/micro" (~1762); config `regrading_war_micro_terkunci`, gate `regrading_war_micro` |
| Shield negara | Charge hanya bila **terverifikasi entitas+tanggal**, sumber di registry `SHIELD_NEGARA`; ragu = **shield polos** warna dinasti terdokumentasi/wash. **Salib bukan default**; **crescent generik dilarang** (bukan penanda Muslim generik abad 12–13); elang Saladin/Zengid tidak digambar. Ukuran lama dipertahankan (contoh region 2000: **50×61**/1080p); **shield field terang wajib kontras** (Skipper 2026-12-23 "Aku ingin kontras": Mongol putih polos isi 252,248,238 lebih terang dari krem panel + outline sepia gelap 92,64,32 tebal 0,14w di `draw_shield_kecil`, tanpa emblem/garis dalam baru; shield krem lama 246,239,222 outline emas tipis tertangkap gate `BLOK_KREM_PANEL`) | SKILL §"Shield negara, river curve…" (~1703); config `shield_river_plakat_terkunci`, gate `shield_river_plakat` |
| Panel data sheet | **Variasi 3 terkunci** (Skipper 2026-12-23 11:01 "Nice. Kunci ini"): **T3 tokoh** portrait generatif outline court-card krem scale proporsional kepala utuh, atas portrait rata tulisan nama, judul nama **merah peristiwa**, shield 50×61 sejajar judul+subjudul; **P3 peristiwa+akibat**; **A3 angka hedge-first** klaim berdampingan redup bukan coret; **chip C3c** pita tanggal merah. Renderer produksi `ep2_frame.compose_ep2` dari `shot.panel_data`, gate `cek_peletakan_t3` | `PANEL-DATA-SHEET.md`; config `panel-data-sheet.json`, engine `mapstyle/panel_datasheet.py` |
| Data sheet model baru | **Vox style versi klasik Atlas** — uji terpilih Skipper 2026-12-24 16:02 ("Kita buat vox style tapi versi klasik"), **ATURAN UJI PROLOG, belum kunci final sampai klip bersuara divonis mata/telinga Skipper** ([UP-SHEET]). Teknik Vox (sorot satu frasa, wadah kosong→terisi, grafik mengikuti klaim, penghitung berjalan) dalam grammar klasik Atlas (parchment, wash, Alegreya, vignette Delacroix sepertiga panel, garis tipis sepia tanpa robek, sorot frasa merah, fullscreen menurut jumlah informasi, dua kolom untuk detail banyak). Untuk tipe baru dua klaim/garis waktu/rantai utang/sebelum→sesudah; T3/P3/A3/C3c terkunci tetap berlaku | `PANEL-DATA-SHEET.md` §"Model terpilih"; registry `data-sheet-vox-style-versi-klasik-atlas-uji-terpilih` |
| Sungai | **River curve** mulus (Chaikin pada centerline sumber) semua level, jalur tidak dipindah; label format **"Nama R."**, anchor tengah busur cara lama (presisi dua sisi sudah di-revert); label tanpa garis terlihat tidak ditampilkan | SKILL §"Shield negara…" + §"Revert river, sea presisi disimpan" (~1726); config `label_sea_presisi_terkunci`, gate `label_sea_presisi` |
| Label laut | Presisi disimpan: footprint teks+ombak wajib di air bila mask ada, jarak pantai dimaksimalkan, area aman, bebas tabrakan | SKILL §"Font river/sea presisi" bagian laut (~1717) + §"Revert river…"; config `label_sea_presisi_terkunci`, gate `label_sea_presisi` |
| Kota penting | Logo kastel **cakram (disc) saja, tanpa ring** | SKILL §"Shield negara…"; config `shield_river_plakat_terkunci.kota_penting`, gate `shield_river_plakat` |
| Banner/pasukan | **Banner hanya di region dan tactical** (vonis Skipper 2026-12-23 09:26-09:28, menggantikan tactical/war); war/micro/world tanpa banner. Banner tampil bila shot mendeklarasikan pasukan beraksi (`banner_pasukan` data-shot), bukan wajib tiap shot region/tactical. Unit war/micro: **blok bulat kecil warna wash** bergerak code, **logo unit outline** (infanteri tanpa), **leader shield solid** menggantikan logo unit di posisinya | SKILL §"Ikon pasukan banner TERKUNCI" (~973) + §"War/micro, editing taste, Three.js" (~1303); config `region_tactical_terkunci.banner_hanya` + `war_micro_terkunci.unit_micro_terkunci` |
| Panah | **Gradasi A** (alpha ekor transparan → kepala pekat), **lima tipe**: serang gradasi padat, flank gradasi melengkung tipis, mundur putus-putus+gradasi, rout berongga gradasi terbalik, tembakan titik membesar+pekat | SKILL §"War/micro, editing taste, Three.js"; config `war_micro_terkunci.panah_micro_terkunci`, gate `panah_micro` |
| Gerak pasukan war/micro | **Movement loop Ain Jalut acuan Cannae terintegrasi** (Skipper 2026-12-23 21:35–21:36: hanya movement dan animasi; **aset/unit/shield/panah/peta terkunci tidak berubah**). Panah rute tumbuh dulu → kolom blok bergerak kaku sepanjang rute → menempati slot `pos_frac` → panah rute memudar, panah sektor terkunci tumbuh; morph organik hanya saat kontak, rout menyebar+memudar. Rute dan waktu (kata VO) wajib dari data `war.gerak`, tanpa sumber = `[BELUM VERIFIED] schematic`; blok tetap tegak lurus kamera; akhir gerak = frame statis terkunci. Rute + ketukan Blok 4 = usulan uji, menunggu vonis mata | SKILL §"Movement pasukan war/micro"; `mapstyle/movement.py`; gate `gerak`; tes `tools/test_movement.py` |
| Rigging per model perang | **[UJI, BELUM KUNCI]** (perintah Skipper 2026-12-23 21:38–21:42; angka/nama usulan Opus menunggu vonis). Tiap shot perang bergerak memilih satu model: `open_plain`, `open_plain_terrain` A–D, `naval`, `castle`, `micro`; masing-masing punya skill sendiri. Pasukan dibagi jadi regu yang pecah dan regroup, tiap fase terikat kata VO. Aset terkunci tidak berubah; blok tegak lurus kamera, morph hanya saat kontak/rout, kapal tidak pernah jadi titik | SKILL §"Rigging per model perang"; `skills/rigging-*`; `mapstyle/rigging.py`; gate `gerak`; tes `tools/test_rigging.py` |
| Rig anti-kaku pasukan war/micro | **[UJI, BELUM KUNCI]** (perintah Skipper 2026-12-23 21:38): ancang-ancang, follow-through, berangkat bergiliran, kolom meregang, busur ke slot, pecah-regroup, desak kontak. Terpasang, **default mati**; jangan dipakai di data produksi sebelum vonis Skipper. Blok tetap kaku/tegak sebelum kontak, waktu tetap terikat kata VO, posisi akhir tetap `pos_frac` | SKILL §"Rig anti-kaku"; `mapstyle/movement.py`; gate `gerak`; tes `tools/test_movement.py` |
| Base war/micro | **Generatif hanya terrain/landscape** base kosong beracuan base map kita/map lain/source lain di titik+saat kejadian (representatif, terrain penentu event dijaga; rumput hatch, pohon massa wash lembut); **moving object/pasukan tetap code** | SKILL §"War/micro, editing taste, Three.js"; config `war_micro_terkunci.base_war_terkunci`/`base_micro_terkunci`, gate `base_war`/`base_micro` |
| Jeda napas | **Vonis Skipper 2026-12-23 17:40 ("kenikmatan menonton", script Baghdad)**: ringkasan blok/babak (baris JN) diucapkan VO **di atas gerak Rel** (zoom out + geser menyusuri rel), **bukan** di still blok asal yang diam; gerak tidak berhenti lama. **Hening 3 detik hanya di batas babak + pukulan terberat** (Baghdad: B3-14, B4-17, B13-08, B17-16; hening di jeda level rel sesudah JN mendarat); transisi antarblok biasa **tanpa hening 3 dtk dan tanpa tahan napas tiap blok**; tahan napas akhir blok hanya sesudah pukulan terberat. **Quote terverifikasi hanya di batas babak**: hening dulu, lalu quote **ditahan 7 dtk** terpisah dari caption (Baghdad: T03 Juwayni). Judul babak hanya batas babak. Isi hening room tone/ambience divariasikan, sunyi digital dilarang. Urutan lama "hening dulu baru ringkasan" (uji Blok 4, 11:48) dan hening 3 dtk di tiap batas blok **[DIGANTIKAN 2026-12-23 17:40]** | SKILL §"Aturan still episode 2+ — penunjuk" (~417) → `story-and-shots` §"Aturan still episode 2+" (`jeda_napas_dtk` = 3); `docs/KEPUTUSAN-DAN-PERTIMBANGAN.md` §"Aturan CUT/SCENE — ATURAN UJI Blok 4" R21 |
| Transisi | Region→tactical dalam arc: **zoom saja 0,8 detik** terkunci (tanpa blend/pan, jangkar titik layar sama); war→micro cut bersih terkunci. Matriks lengkap sisanya **ATURAN UJI Blok 4** (belum kunci final): tactical→war cut bersih jangkar kota sama, war→tactical/micro→war cut bersih, war→region lewat panel penyangga, panel lintas cut bukan zoom; antarblok hard cut gambar + teks kartu fade 0,2–0,3 dtk **[DIGANTIKAN 2026-12-23 Rel Fullscreen]**. Bawaan sambungan shot ber-beats: [G24-HARDCUT] (aturan uji); zoom 0,8 dtk belum tergambar: [G24-ZOOM] | SKILL §"Inset keymap…" / config `region_tactical_terkunci.transisi_region_tactical_dtk: 0.8`, `war_micro_terkunci.transisi_war_micro`; matriks uji: `docs/KEPUTUSAN-DAN-PERTIMBANGAN.md` §"Aturan CUT/SCENE — ATURAN UJI Blok 4" |
| Rel Fullscreen | **Transisi tiap perpindahan blok/antarcerita** (vonis Skipper 2026-12-23 13:57–14:18): background parchment **satu lembar utuh** (bukan buku terbelah, bukan putih bersih) + peta/kompas samar; **Background TERKUNCI (Skipper 2026-12-23 14:28 "Oke. Kunci" atas `background-rel-fullscreen-judul-episode-baghdad-20261223.png`; aturan 14:25 "Jadikan aturan"): background acuan disepakati, sistemnya **generate ulang utuh per episode** (Skipper 2026-12-23 14:27 "Jangan di kamu tumpuk diatasnya"): judul episode masuk prompt, style font/penataan/posisi/hierarki sama persis image acuan, dilarang tumpuk/patch judul code; **DILARANG menumpuk/patch elemen di atas background/image generatif hingga background asli terhapus/tertutup** (penegasan Skipper 2026-12-23 15:13 WIB: "Aturan jangan menumpuk (patch) hingga background terhapus juga dicatat ya"): background terkunci tidak boleh ditimpa patch judul/elemen code; bila judul/elemen harus menyatu, generate ulang utuh — judul besar serif kiri atas, subjudul italic, garis ornamen + kompas kecil, baris kecil caps; checklist butir 1 memeriksa kepatuhannya**; **MODEL REL TERKUNCI (Skipper 2026-12-23 14:55 "Okelah. Kunci rel ini. Tapi backgroundnya bukan ini. Gausah generate dulu. Fokus ke model penataan still, tulisan, proporsi, posisi garis rel di tengah") atas `engines/rel-fullscreen-engine/contoh/rel-model-terkunci-20261223.webp` — yang dikunci modelnya, BUKAN background image itu (background terkunci 14:28 acuan terpisah): rel berwarna per arc (contoh 7 arc) **berhimpit rapat di tengah frame**, garis **tipis-sedang** (bukan band tebal, bukan hairline), jarak antar-rel rapat mengikuti **font arc sangat kecil di kiri** (sekitar setengah ukuran awal), **node/bulatan header leader line kecil**, **angka tahun TIDAK di dalam/di rel** (tahun hanya di caption bawah still; aturan lama angka tahun di rel sewarna arc **[DIGANTIKAN 2026-12-23 14:41–14:55]**), still **kecil** (contoh ±30, semua kelihatan satu fullscreen; proporsi seperti acuan 14:55, tanpa klaim persen persis generate), ukuran **beragam besar-kecil acak, tegak tidak dirotate**, tersebar **acak atas-bawah** sebaran vertikal sedang, jarak antar-still rapat-sedang, **leader line tipis** ke node kecil di rel arc-nya, **caption kecil bawah still = tahun + small description dari script**, rel tidak terpotong still; **rel image digambar code** dari data arc dengan parameter `MODEL_REL`/`model_rel` config; **rel tetap terlihat di atas fullscreen still**; **urutan transisi/penggunaan ditegaskan Skipper 2026-12-23 15:07 WIB ("Nice. Catat juga ini")**: 1 zoom out semua still+rel satu fullscreen → 2 geser menyusuri rel + zoom in, jeda level rel (quote terverifikasi + judul babak + hening napas 3 dtk) → 3 zoom ke satu still blok berikutnya sampai fullscreen, rel tetap terlihat di atasnya → 4 masuk peta blok itu; timeline hanya di transisi, frame peta lima level tetap tanpa timeline; engine wajib **checklist 5 masukan** (klarifikasi Skipper 2026-12-23 14:24): 1 Background, 2 Rel timeline, 3 Script (path+penanda VO/quote/ringkasan), 4 Gambar still asli (placeholder hanya --pratinjau, tidak lolos final), 5 Peta tujuan lolos gate basi — render final menolak bila satu saja gagal; **diperketat 2026-12-23 sore (review Opus, perintah Skipper 15:57)**: small description wajib dari script utuh/tidak terpotong, still unik milik bloknya, daftar blok config = heading naskah (+shot plan), quote per transisi cocok baris [QUOTE LAYAR] yang boleh tampil, pratinjau/mockup watermark di piksel + ditolak gate, gerak tanpa crossfade (masuk peta push-in + cut bersih, default belum divonis); **vonis Skipper 2026-12-23 17:40**: fase per transisi — JN di atas gerak rel, jeda diam + hening 3 dtk hanya batas babak + pukulan terberat (transisi biasa: kamera melayang pelan di node tujuan, tanpa jeda diam), quote hanya batas babak ditahan 7 dtk sesudah hening, **masuk peta ≤1,4 dtk sesudah still penuh** (config `transisi.jenis`/`durasi_jn_dtk`, engine `fase_transisi`); "Go back" berulang di JN tidak diubah, tunggu VO; kata VO naskah terkunci tidak diubah; **TERTUNDA vonis Skipper**: gaya masuk peta (push-in + cut bersih, batas waktunya sudah divonis), rel di atas still fullscreen, durasi fase non-vonis (zoom-out/tahan/zoom-in/layang/zoom-still) | `engines/rel-fullscreen-engine/` (README + contoh config Baghdad; contoh acuan TERKUNCI butir 1 Background `contoh/background-baghdad-judul-episode.png` + aturan membuat `contoh/ATURAN-BACKGROUND.md`; acuan model rel terkunci 14:55 `contoh/rel-model-terkunci-20261223.webp` + `contoh/ATURAN-REL.md`); kunci registry `rel-fullscreen-background-terkunci` + `rel-fullscreen-model-rel-terkunci` + `rel-fullscreen-tanpa-patch-background` |
| Editing taste | **[usulan uji, BUKAN aturan]** — jangan jadikan gate/aturan sebelum lolos uji dan divonis Skipper. Skill editor yang dirujuk atlas = **`beegnyc-editing-taste-baru`**; bagian repo lama `beegnyc-editing-taste` yang bertentangan (banner lama, micro lama, fade skala lama, panah v3, beat 3,5 dtk) **tidak berlaku ep2** | SKILL §"War/micro, editing taste, Three.js" butir editing taste (~1522); `docs/KEPUTUSAN-DAN-PERTIMBANGAN.md` §"Aturan CUT/SCENE" bagian skill editor |
| Cut/scene (beat, panel timing, pasukan timing, still-dominan, caption) | **ATURAN UJI Blok 4, BUKAN kunci final/gate** (vonis Skipper 2026-12-23 11:48 "Ikuti saran opus", 22+12 keputusan; kunci final menunggu klip Blok 4 bersuara sesudah ASR divonis): beat terikat kata VO onset 0–300 ms maks 1 dtk, jarak antarbeat still/panel maks 5 dtk, shot >9 dtk ≥3 beat, peta kosong/diam >3 dtk peringatan, >6 dtk wajib alasan tertulis/ganti visual (batas Skipper; aturan uji lama maks 8 dtk DICABUT 2026-12-24), jam diam hanya direset beat kata VO, panel minimal T3 3,5/P3 3/A3 4/chip 1,5/still 2,5 dtk, pasukan kata kerja→kata tempat leg ≤1,5 dtk ease-out, caption kilas balik wajib tanpa tahun belum verified, still-dominan keymap vs fullscreen selingan 3–4 dtk, panel T3/P3/A3 dihitung porsi still, target still war mengikuti enum `aksi_cerita`, hold kata aksen 0,8–1,2 dtk, judul/legend sembunyi saat fullscreen = uji, lem cut ambience bukan SFX, A3 tanpa counter, label tactical diucapkan dipin kontras, naik aturan ≥3 kontras + ≥2 segmen, uji satu tuas per pass | **Satu sumber:** `docs/KEPUTUSAN-DAN-PERTIMBANGAN.md` §"Aturan CUT/SCENE — ATURAN UJI Blok 4" (R1–R21 + matriks); skill hanya menunjuk |
| Audio BGM/SFX ep2 | **Pakai ulang BGM/SFX ep1** (vonis Skipper 2026-12-23 10:11 "Pakai ulang"); **The Pyre terpasang di klip uji Blok 4**; hening jeda napas 3 dtk hanya batas babak + pukulan terberat (baris Jeda napas, vonis 17:40); perlindungan VO tetap: bed 18–22 LU di bawah VO saat VO bicara, tanpa ducking otomatis A6. Aturan audio ep1 (lima hening 4 dtk, lonceng Innocent, slap panel pertama, jeda 1,2/[NAPAS] 2,5 dtk) **ep1 saja** | `skills/pencipta-bgm-sfx/SKILL.md` §12; `engines/atlas-chronicle-1258/engine-block/configs/episode_audio_1258.json` `_status` |
| Konsep/fakta/label | Konsep berdaulat, seleksi event, doktrin fakta, label per frame, hierarki label: tetap §0 (L1–L33) + §"Hierarki label TERKUNCI" (~1014), kecuali butir yang digantikan tabel di bawah (mis. rel timeline L13 hanya episode 1) | SKILL §0 (~19), §4 (~297), §"Hierarki label TERKUNCI" |

## Gelombang 1 ep2 — keputusan 24 Des dari enam file checklist (redaksi kanonik)

Satu-satunya redaksi penuh. Skill/dokumen lain menunjuk ke anchor
`[G24-…]` di sini dan tidak menyalinnya. Sumber, semuanya di
`~/workspace/your_files/`: F1 `kulik-opus-tiga-repo-beegnyc-anti-bosan-20261224.md`,
F2 `sintesis-dua-opus-revisi-frame-by-frame-20261224.md`, F3
`perdalam-opus-vox-style-20261224.md`, F4
`perubahan-engine-repo-skill-sintesis-20261224.md`, F5
`saran-opus-perbaikan-engine-ganti-episode-blok-20261224.md`, F6
`flow-contact-sheet-aset-terkunci-opus-20261224.md`.

**Status jujur:** yang berlabel **aturan uji** bukan kunci dan bukan
gerbang keras; bila dicek mesin, levelnya **WARN**, tidak FAIL/ERROR.
Butir X1–X3, hard cut bawaan, dan flow sheet **belum divonis resmi
Skipper**: dipasang sebagai aturan uji atas perintah menjadikan enam
file checklist kerja. Kunci lama Skipper tetap menang.

- **[G24-PETA] Peran peta mengikuti beat (aturan uji).** Kemunculan
  peta mengikuti beat informasi VO. Peta adalah informasi yang sejajar
  dengan still, data sheet, pop-up, dan pohon keluarga; boleh
  fullscreen atau menjadi latar still/aksi (F2: latar hanya
  pop-up/aksi; tugas "di mana" pada still = zoom-in lokasi beat sebelumnya (still bersih tanpa inset), pada data sheet ke inset). Peta
  tidak dominan secara bawaan. Boleh sering muncul saat cerita pindah
  tempat; yang dilarang tinggal lama tanpa kabar baru. Tidak ada kuota
  persen atau gerbang angka baru. Unit, empat peran, dan uji empat
  pertanyaan: butir "Beat informasi + peran peta" di atas.
- **[G24-INSET] Inset anchor (aturan uji, belum kunci).** Butir 1
  seksi "Revisi frame-by-frame" (disetujui untuk diuji 08:52),
  **dipersempit 2026-12-24 12:05 (butir 8 gabungan): inset hanya di data
  sheet; still fullscreen bersih, penanda tempat = zoom-in lokasi
  pada beat sebelumnya.** Isi dan ukurannya: [UP-INSET].
- **[G24-X] X1–X3 (aturan uji, level WARN, belum vonis resmi).**
  - **X1 alasan transisi:** tiap transisi di dalam blok dijelaskan satu
    kalimat; tanpa alasan, pakai hard cut. Tidak menyentuh Rel
    Fullscreen.
  - **X2 cut masuk ke gerak:** peta muncul ketika gerak yang membawa
    informasi baru dimulai. Di frame diam hanya teruji sebagian (awal
    dan akhir); gerak belum terbukti sebelum render.
  - **X3 wadah kosong:** ruang jawaban terlihat dulu, lalu terisi saat
    katanya diucapkan; kolom kosong tidak membocorkan isinya. Bila tidak
    muat dalam gaya T3/P3/A3/C3c, gaya terkunci menang dan X3 gugur di
    shot itu.
  - **X4 satu kurva kamera TERTUNDA** sampai render dibuka.
- **[G24-HARDCUT] Hard cut bawaan shot ber-beats (aturan uji).**
  Sambungan di dalam blok memakai hard cut, kecuali dua pengecualian
  terkunci: **Rel Fullscreen** di tiap perpindahan blok/antarcerita dan
  **zoom 0,8 dtk** region→tactical. Jenis lain (cut-ke-gerak,
  crossfade) wajib punya alasan X1. Shot tanpa beats berjalan seperti
  sebelumnya. Hard cut bukan alasan menambah SFX.
- **[G24-V] V1, V2, V3 (aturan uji).** Redaksi: butir 6 seksi "Revisi
  frame-by-frame". V1 (angka **2 dtk, aturan uji**) khusus still;
  **dilarang** menjadi gerbang peta, pohon keluarga, atau data sheet.
  V2 gambar hanya cocok momen ini; V3 satu titik menyala. V1/V2 dinilai
  mata, tidak dijadikan gate otomatis (begitu juga B1/S1). Ambang area
  aman **70% (aturan uji)**: butir 3.
- **[G24-S1] Still rel membawa masalah blok (aturan uji).** Still di rel
  bukan hiasan tempat: ia memuat masalah/pertanyaan blok, terbaca tanpa
  judul sampai memancing "kenapa begitu?". VO tetap menyebut tahun;
  orientasi peta 2–3 dtk sesudahnya tetap.
- **[G24-S2] Buku janji (aturan uji).** Janji yang dibuka dicatat dan
  dibayar di blok lain dengan benda atau komposisi yang sama dalam
  keadaan berubah. Isi tiap entri: ID janji, shot tanam, shot bayar,
  benda, perubahan (usulan bentuk `{id, tanam, bayar, benda, berubah}`
  di `engines/atlas-chronicle-1258/data/buku-janji.json`). Mulai dari Salé
  B7-17 → B18-11 saja; maks 3 benang = usulan uji. Kedua shot wajib ada
  (cek WARN). Hubungan yang tidak ada di naskah tidak dikarang.
- **[G24-SHEET] Flow contact sheet (aturan uji, belum vonis).**
  Alur: **sheet → klip pendek bersuara → blok utuh**, tiga vonis mata
  Skipper. Tabel beat (kata VO cocok naskah terkunci) → cek aset →
  buat yang kurang + QC `review_kontinuitas` → frame kunci digambar
  **engine produksi** (bukan skrip tata letak terpisah), 1080p, di nomor
  frame final → preflight + QC piksel → sheet per blok (±12 beat per
  halaman, usulan) → **vonis 1** → klip beat bergerak + satu sambungan
  Rel → **vonis 2** → render blok dari beat yang lolos → tonton utuh →
  **vonis 3**. Klip dan render menunggu Skipper membuka render.
  - Isi wajib per beat: frame kunci (dua bila keadaan berubah); label di
    luar gambar, tidak menimpa frame: kode beat, kata VO pemicu, detik
    (PERKIRAAN sebelum ASR), peran peta, level; B1 (boleh kosong); V3
    titik yang harus menyala; X1 jenis transisi + alasan; X3 pasangan
    kosong → terisi; inset ukuran asli bila ada ([UP-INSET]) + versi
    sheet selebar ponsel; status aset.
  - Sheet cukup untuk komposisi, warna, label, level, inset, still,
    data sheet, pohon, urutan beat. Perlu klip untuk gerak/kontak/
    banjir, zoom, panel tiba di kata VO, Rel/hening/audio, denyut.
  - Frame kunci disimpan PNG utuh + **sidik keadaan** (hash data beat,
    aset, config, kode, nomor frame); final memakainya hanya bila sidik
    sama, dan dibandingkan dengan yang divonis.
  - **Tabel penolakan:**

    | Alasan ditolak | Diulang | Tetap |
    |---|---|---|
    | Still salah | still itu | peta, panel, beat lain |
    | Label/panel/inset | lapisan itu | base dan still |
    | Level atau peran peta | beat itu + cek dua tetangga | beat lain |
    | Gaya terkunci berubah | semua frame level itu | level lain |
    | Urutan cerita | kembali ke tabel beat untuk beat terkait | aset yang sudah lolos |

    Skipper menerima sheet kecil sebelum/sesudah + dua tetangga. Beat
    lolos tidak divonis ulang kecuali sidiknya berubah.
- **[G24-ASET] Pakai ulang aset lewat ID + hash (aturan uji)**, bukan
  nama file atau salinan. Empat status: **TERKUNCI**, **UJI**,
  **KANDIDAT**, **DITARIK**. Render final hanya menerima TERKUNCI, atau
  UJI yang sudah divonis di sheet. Still dipakai ulang hanya bila
  tempat, tahun, tokoh, dan tindakan cocok; pengulangan disengaja.
  Pop-up tetap bukan fullscreen (21:09); pemakaian sebagai still penuh
  perlu vonis per kasus. Jangan generate still massal sebelum gaya
  prolog lolos mata Skipper.
- **[G24-ACUAN] Batas acuan.** Acuan world
  (`world-olive-fill-kuat-20261223.png`) berisi negara gaya 1204 dan
  subtitle Blok 4: acuan **warna** saja, bukan base/label. Acuan micro
  bergarnisun diam dan tidak melakukan kontak serta biru lama: acuan
  **denah dan grading** saja; aturan pasukan beraksi dan warna titik
  menang.
- **[G24-ZOOM] Zoom 0,8 dtk BELUM TERGAMBAR.** Aturannya tetap
  terkunci, tetapi jalur render ep2 yang dibaca tidak menggambarnya:
  sambungan selain war↔micro crossfade 1,6 dtk; preflight hanya
  memeriksa deklarasi. Belum terverifikasi visual — jangan diklaim ada
  di frame.
- **[G24-GATE] Gate wajib tiap kali, sebelum sheet/blok ditunjukkan
  atau dipakai, tidak di-cache:** `tools/cek_aturan_aktif.py`,
  `tools/cek_aset_basi.py cek <aset…>`, manifest acuan
  (`tools/cek_aset_basi.py acuan --verifikasi-manifest`), dan
  kelengkapan `--assets`. Final: hash penuh semua aset dan QC piksel
  tiap shot. Peta dari cache tidak otomatis segar. Gate lolos bukan
  berarti frame bagus; vonis tetap mata Skipper.

Pertentangan antar-file dan yang tertunda:
`docs/KEPUTUSAN-DAN-PERTIMBANGAN.md` §"Keputusan 24 Des 2026 — enam
file checklist".

## Aturan uji prolog — Vox versi klasik (2026-12-24)

Status semua butir `[UP-…]`: **ATURAN UJI PROLOG, belum kunci final sampai klip bersuara divonis mata/telinga Skipper**.
Ini satu-satunya redaksi penuh; permukaan lain hanya menunjuk ke sini.
Berlaku untuk prolog dan menjadi pola kerja blok lain, dengan status
yang sama. Butir 1, 2, 5, 8, 9 seksi "Revisi frame-by-frame" dibaca
bersama seksi ini; bila beda, seksi ini yang dipakai. Tidak ada angka
di sini yang berasal dari vonis Skipper kecuali disebut; yang lain
berlabel **usulan uji**. Aturan terkunci (inset peta, border, wash, tiga
model panel lama, Rel Fullscreen, zoom 0,8 dtk) tidak berubah.

- **[UP-URUT] Tempat dulu, kejadian kemudian.** Kamera peta sudah
  berjalan ketika VO menyebut tempatnya; still masuk tepat pada kata
  yang menyebut kejadian atau orangnya. Batas beat = kata itu, bukan
  tengah kalimat yang rapi. Still penanda tempat tanpa zoom ke api yang
  sama pada beat sebelumnya = WARN `beat_still_tanpa_zoom_lokasi`.
- **[UP-STILL] Still bersih.** Tidak ada inset, pin, atau peta kecil di
  atas still (WARN `beat_inset`). Bukti tempat sudah diberikan zoom
  sebelumnya.
- **[UP-INSET] Inset hanya di data sheet, dan harus terbaca.** Isinya
  potongan wilayah yang dibicarakan, bukan seluruh dunia dikecilkan;
  satu pin, satu nama. Data beat wajib menyebut `inset.bingkai` dan
  `inset.ukuran`; tanpa bingkai pada data sheet fullscreen = WARN
  `beat_inset_kecil`. Ukuran 586×330 dan label 44 px di P06 = usulan
  uji. Inset 272×154 yang terkunci hanya untuk peta level region,
  tactical, war, micro.
- **[UP-API] Api berlabel nama yang diucapkan.** Api yang sedang
  disebut besar, terang, dan berlabel nama persis seperti di VO; api
  yang sudah lewat tetap ada tetapi redup tanpa label. Bila VO tidak
  menyebut nama kota, pakai nama yang disebut (Persia, England), atau
  catat `label_alasan`. Api menyala tanpa label = WARN
  `beat_api_label`; label yang tidak ada di baris VO = WARN dari
  `siapkan_prolog.py --cek`. Saat semua api menyala bersama (P12),
  label tidak dipasang.
- **[UP-GANTI] Isi bergiliran.** Api, still, zoom-in, zoom-out, dan
  data sheet dipilih bergiliran menurut isi kalimat. Peta tidak boleh
  tampil sama dua beat berurutan (WARN `beat_peta_sama`): bila tetap
  peta, bingkai, api, atau isinya harus berubah.
- **[UP-GERAK] Kamera pelan, satu gerak.** Satu transisi memuat satu
  gerak kamera; zoom-in dan zoom-out tidak digabung dalam satu beat
  (WARN `beat_kamera_ganda`). Bila beat peta menyambung beat peta tanpa
  transisi, bingkai awal = bingkai akhir sebelumnya (WARN
  `beat_kamera_lompat`). Sesudah gerak, kamera diam supaya nama
  terbaca. Durasi ±2–3 dtk = usulan uji. "Tidak memusingkan" dinilai
  mata pada klip; tidak ada ambang angka.
- **[UP-TAJAM] Zoom memakai base 3840.** Beat world yang di-zoom
  menyebut `kamera.base` (WARN `beat_base_zoom`). Zoom terdekat 3,0×
  di prolog = usulan uji, bukan batas.
- **[UP-SHEET] Data sheet menurut jumlah informasi.** Detail banyak
  fullscreen, detail sedikit panel (WARN `beat_data_sheet_kecil`).
  Model tipe baru = Vox style versi klasik Atlas: satu frasa disorot
  merah, wadah kosong lalu terisi saat katanya diucapkan, grafik
  tumbuh mengikuti klaim, penghitung; parchment, wash, Alegreya,
  vignette Delacroix sepertiga, garis tipis sepia tanpa robek. Model
  T3/P3/A3/C3c tetap terkunci. Rinci: `PANEL-DATA-SHEET.md`.
- **[UP-PETA] Peta sejajar still dan data sheet.** Peta tampil karena
  beat VO-nya berisi informasi ruang, bukan sebagai latar bawaan.
  Perannya fullscreen, orientasi singkat, latar sementara, atau tidak
  tampil, sesuai [G24-PETA] dan uji empat pertanyaan.

Cara memakai di blok lain: tandai di naskah kata tempat dan kata
kejadian, pecah beat di kata itu, pilih alat dari isinya, lalu jalankan
preflight dengan data beat. WARN dijawab dengan perbaikan atau alasan
tertulis. Contoh terisi: `engines/atlas-chronicle-1258/data-shot/prolog.json`
(22 beat, v5). Registry: `aturan-uji-prolog-vox-klasik-20261224`.
Naik kunci hanya lewat vonis Skipper atas klip bersuara; sheet diam
tidak cukup karena gerak dan ketepatan kata belum terlihat.

## SUDAH DIGANTIKAN / DIBATALKAN — jangan dihidupkan lagi

| Hal basi | Digantikan oleh |
|---|---|
| Sheet `contact-sheet-lima-level-final-dosis1-20261223.png` sebagai acuan terkunci; `world-sea-d-final` sebagai acuan world | **DITARIK 2026-12-23 19:25** (komposit pra-kunci: world sebelum touchup outline+fill D, war/micro sebelum banner/micro20/garnisun) — acuan hanya manifest `tools/acuan-terkunci.json` |
| Timeline bar / scroll paper di bawah frame ep2+ (termasuk subtitle "14 px di atas timeline scroll") | Tanpa timeline; dasar subtitle y1029 (21:19/21:26) |
| Antarblok hard cut gambar + teks kartu fade 0,2–0,3 dtk (aturan uji cut/scene) | Rel Fullscreen tiap perpindahan blok (vonis Skipper 2026-12-23 13:57–14:18) |
| Angka tahun di dalam/di rel sewarna arc | **[DIGANTIKAN 2026-12-23 14:41–14:55]** Tahun hanya di caption kecil bawah still (tahun + small description dari script); rel bersih tanpa angka tahun, node kecil |
| Judul background digambar code Alegreya / patch menutup judul bakar generatif | **[DIGANTIKAN 2026-12-23 14:27–14:28]** Background generate ulang utuh per episode, judul episode di dalam generate, style font/penataan sama acuan; dilarang tumpuk/patch judul code |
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
| Repo lama `beegnyc-editing-taste` §2.1–2.3 (beat maks 3,5 dtk, fade skala ≤0,15, panah v3, banner/micro lama) sebagai acuan ep2 | Tidak berlaku ep2 (vonis 2026-12-23 11:48); acuan editor = `beegnyc-editing-taste-baru`, aturan uji cut/scene satu sumber di dokumen keputusan |
| Urutan JN4 ringkasan dulu baru hening (shot plan lama) | Hening 3 dtk dulu, baru kartu judul + ringkasan VO (uji Blok 4, 2026-12-23 11:48) — kemudian **[DIGANTIKAN 2026-12-23 17:40]** oleh baris berikut |
| Hening 3 dtk dulu baru ringkasan JN (uji Blok 4, 11:48); hening 3 dtk di tiap batas blok/jeda rel tiap transisi; tahan napas 1,0 dtk tiap akhir blok; ringkasan JN di still blok asal yang diam ("still bookend", usulan revisi sore script Baghdad) | **[DIGANTIKAN 2026-12-23 17:40]** JN di atas gerak rel; hening 3 dtk + jeda diam hanya batas babak + pukulan terberat; tahan napas hanya sesudah pukulan terberat; quote hanya batas babak 7 dtk sesudah hening; masuk peta ≤1,4 dtk (baris Jeda napas + Rel Fullscreen) |
| Target still war 20–30% dipaksakan melawan enum `aksi_cerita`; fullscreen selingan dibaca melarang still-dominan ber-keymap | Target war mengikuti enum; still-dominan ≥80% + keymap boleh sepanjang shot ≤12 dtk, fullscreen tanpa keymap tetap selingan 3–4 dtk (uji Blok 4) |
| Keymap muncul lalu hilang selama still/data sheet (bagian butir beat informasi 08:05) | [DIGANTIKAN 2026-12-24 08:52, dipersempit 12:05] inset hanya di data sheet, still bersih didahului zoom lokasi, [G24-INSET] (aturan uji) |
| Crossfade sebagai bawaan sambungan shot ber-beats | [DIGANTIKAN 2026-12-24] [G24-HARDCUT] (aturan uji); Rel dan zoom 0,8 dtk tetap |
| Acuan region `region-map-20261223.png` / tactical `tactical-target-war-20261223.png` | DITARIK 2026-12-23 20:55; diganti `region-wash-kuat-terkunci-20261223.png` / `tactical-wash-kuat-terkunci-20261223.png` |
| `alasan_peta_diam` sah sampai 8 dtk (R7 uji Blok 4) | [DIGANTIKAN 2026-12-24] >3 dtk peringatan, >6 dtk wajib alasan |
| Inset dunia utuh 272×154 di data sheet fullscreen (prolog v4) | [DIGANTIKAN 2026-12-24] potongan wilayah yang terbaca, [UP-INSET] (aturan uji prolog); inset 272×154 di peta tetap terkunci |
| Sheet prolog v2/v3/v4 (20 beat) sebagai penentu naik kunci | [DIGANTIKAN 2026-12-24] v5 22 beat, lalu klip bersuara; `make-sheet-prolog-v3.py` dan v4 tidak dijalankan lagi |
| Motif koin/tagihan (V4) sebagai motif seri | DITUNDA, bukan dibatalkan (2026-12-24 08:52): jangan dipakai/dihidupkan tanpa vonis baru Skipper (butir 7 seksi revisi) |
| Jangan dihidupkan: V1 sebagai gerbang peta/pohon/data sheet; 70% atau 2 dtk ditulis sebagai kunci (keduanya aturan uji); pin api ke-12 atau pin Baghdad lebih besar | [G24-V], butir 5 seksi revisi |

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
5. **Pengaman aset basi (vonis Skipper 2026-12-23 13:56 "Pasang
   pengaman aset ini sekarang")**: sesudah frame war render 09:23
   yang masih berbanner dipakai lagi sebagai placeholder prototipe
   padahal banner hanya region+tactical dikunci 09:26 — pengaman
   teks/config tidak memeriksa aset gambar lama. Wajib:
   - tiap aset produksi dicatat asal-usulnya di
     `MANIFEST-ASAL-USUL.json` folder aset (path, sha256, waktu
     render, config hash, versi aturan, level) lewat
     `python3 tools/cek_aset_basi.py catat --level <level> <aset>`;
   - registry kunci bertanggal `tools/kunci-aturan.json` diperbarui
     pada vonis kunci yang sama dengan berkas ini/config/gate/skill;
   - `python3 tools/cek_aset_basi.py cek <aset...>` wajib lolos
     (exit 0) sebelum aset masuk render/prototipe/contact sheet —
     aset tidak tercatat, sha berubah, atau dirender sebelum kunci
     relevan terakhir DITOLAK, placeholder tidak terkecuali; aset
     lama hanya lolos sesudah render ulang atau verifikasi visual
     tercatat (`--terverifikasi`);
   - checklist diff pra-tampil dari
     `python3 tools/cek_aset_basi.py checklist` (dibangkitkan dari
     tabel aturan aktif di atas, kunci baru otomatis masuk) wajib
     dilampirkan tiap penyerahan visual ke Skipper; satu baris tidak
     terperiksa = tidak boleh diklaim siap.

6. **Acuan terkunci tunggal (preventif Skipper 2026-12-23 19:25)**:
   menunjuk acuan wajib membuka manifest `tools/acuan-terkunci.json`
   dan mencocokkan file+hash+ciri levelnya, bukan menebak dari nama
   file/sheet. `cek_aset_basi.py acuan --verifikasi-manifest` wajib
   lolos sebelum render/ditunjukkan; sheet yang ditarik di manifest
   tidak boleh ditunjuk lagi sebagai terkunci.

- **Pop-up still tokoh penting (Skipper 2026-12-23 21:09-21:10):** kalimat aktif tokoh penting (tokoh bernama bertindak/berbicara/memutuskan) yang shot-nya peta mendapat tambahan still sebagai POP-UP panel di atas peta, BUKAN fullscreen. Fullscreen tetap hanya Rel/selingan terkunci. Ukuran/posisi pop-up ikut aturan panel yang ada, tidak menutup subjek keras (pin/panah/pasukan/shield/kontak), beat terikat kata nama/kata kerja VO, panel still minimal 2,5 dtk (aturan uji cut/scene). Still Delacroix, tokoh bernama belakang/jauh/siluet, non-grafis, QC review_kontinuitas saat generate.

- **Beat informasi + peran peta (DISETUJUI Skipper 2026-12-24 08:05 "Boleh ini aku sepakat saran opus"; uji pertama Blok 4 + Blok 6):** peta adalah alat informasi, bukan latar bawaan. Unit keputusan visual = beat informasi kalimat VO, bukan shot. Empat peran peta: fullscreen (informasi spasial subjek beat), orientasi singkat ±2–3 dtk di pembuka blok lalu still/action mengambil alih, latar/keymap sementara (spasial hanya konteks tempat; tampil saat tempat berganti lalu hilang, bukan bawaan baru — bagian "lalu hilang" [DIGANTIKAN 2026-12-24 08:52, dipersempit 12:05] inset hanya di data sheet; still bersih didahului zoom lokasi, butir 8 gabungan seksi revisi di bawah), tidak tampil (beat tanpa informasi spasial). Uji empat pertanyaan Opus: relasi ruang apa, semua ujung terlihat di frame/level itu, apa yang baru dari peta terakhir, informasi apa hilang bila peta diganti still. Gagal terlihat = ganti level; gagal relasi/baru/hilang = turun peran; pengecualian orientasi pembuka + peta akhir ditahan. Satu visual utama per beat, maksimal satu panel + satu chip. Proporsi hasil audit BUKAN kuota persen. Uji dua blok: `~/workspace/your_files/uji-beat-informasi-blok4-blok6-20261224.md`. Pohon keluarga Mongol alat baru + 11 usulan buka kata terkunci juga disetujui vonis yang sama (detail belum verified tetap tidak masuk VO sebelum sumber).

## Revisi frame-by-frame — vonis gabungan sintesis dua Opus (Skipper 2026-12-24 08:52 "oke lakukan")

Seksi ini **menambah** butir "Beat informasi + peran peta" 08:05 di
atas, tidak menduplikasinya: unit beat informasi, empat peran peta,
dan uji empat pertanyaan tetap berlaku dari butir itu. Sumber:
`~/workspace/your_files/sintesis-dua-opus-revisi-frame-by-frame-20261224.md`
(vonis 1–6 dan 8 YA; vonis 7 TERTUNDA) + sampel prolog balasan Opus
§4 + enam ★ kulik Opus. Status umum: **aturan uji frame diam mulai
prolog**, bukan kunci final dan bukan gate, kecuali dinyatakan lain.
Angka **70%** dan **2 detik** tetap berlabel **aturan uji / usulan**,
bukan kunci dan bukan vonis angka Skipper. Kata terkunci tidak dibuka.

1. **Inset anchor (vonis 1 YA, dipersempit Skipper 2026-12-24
   12:04–12:05, butir 8 gabungan; isi dan ukuran [UP-INSET]).** Inset
   anchor hanya tampil di data sheet sebagai penjawab "kita di mana" (satu pin + satu nama;
   inset world bila baru lompat wilayah, inset region bila masih di
   wilayah yang sama; pin hanya bergerak saat cerita pindah tempat,
   terikat kata tempat VO). Still tampil bersih tanpa inset;
   penanda tempatnya zoom-in peta ke lokasi pada beat sebelumnya.
   Saat peta besar tampil,
   inset tetap parent terkunci (region=world, tactical=region,
   war=tactical, micro=war; world tanpa inset). Keterbacaan inset di
   ponsel wajib dibuktikan di contact sheet prolog sebelum dianggap
   lolos.
2. **Kejadian manusia vs kejadian ruang (vonis 2 YA).** Kejadian
   manusia (penobatan, eksekusi, keputusan, klaim) = still bersih
   didahului zoom-in lokasi (butir 8 gabungan, 2026-12-24 12:05); peta besar
   tidak dipanggil hanya untuk orientasi. Hanya
   kejadian **di ruang** (kepung, kontak, banjir, keluar gerbang)
   yang mengecilkan cakupan peta (zoom masuk ke level lebih dekat).
   Peta yang kembali wajib membawa perubahan; peta keluar saat
   informasi ruangnya selesai diucapkan. Laporan detik/rentetan/
   kemunculan peta per blok adalah alat baca, bukan kuota persen.
3. **Level = informasi + ambang area aman 70% ATURAN UJI (vonis 3 YA,
   berlabel usulan).** World = peristiwa serentak + jarak antarbenua;
   region 2000 km = siapa berhubungan/menguasai siapa; tactical
   1000 km = jalur mendekati sasaran; war 350 km = bentuk kepungan/
   arah datang-lari; micro 20 km = satu mekanisme penentu. Ambang
   uji: pakai level terkecil yang memuat semua ujung yang disebut VO
   di dalam **area aman 70% frame (USULAN UJI, bukan kunci)**; tinggi
   frame habis lebih dulu daripada lebar. Jarak hitungan tangan wajib
   dicek di renderer sebelum dipakai memutuskan level.
4. **Jarak region–world: world di-zoom (vonis 4 YA, aturan uji).**
   Jarak yang tidak muat region tetapi belum perlu world penuh memakai
   **world yang di-zoom**, bukan level keenam. Ketajaman world di-zoom
   wajib diuji di frame diam sebelum dipakai produksi.
5. **Prolog world api terkumpul (vonis 5 YA).** Prolog ep2 tetap di
   level world: tiap tempat menyalakan satu api, api terkumpul dan
   terlihat terkumpul di beat peta/data sheet (still bersih tanpa inset), semuanya menyala bersama
   di P12; pin Baghdad sama besar dengan pin lain (bukan pusat dunia).
   P01a/P08 hanya diganti bila gagal uji frame diam dan divonis baru;
   P08 diakui paling lemah. Tabel beat final:
   `~/workspace/your_files/tabel-beat-prolog-final-20261224.md`
   (20 beat, versi awal; pembagian sekarang 22 beat di
   `engines/atlas-chronicle-1258/data-shot/prolog.json`).
6. **Enam ★ aturan uji frame diam (vonis 6 YA): B1/S1/S2/V1/V2/V3.**
   - **B1 ★ Rantai pertanyaan:** tiap beat menjawab atau membuka satu
     pertanyaan penonton; dua beat berurutan yang tidak melakukan
     keduanya digabung visual. Kolom kosong boleh untuk napas;
     pertanyaan tidak dikarang demi mengisi kolom.
   - **S1 ★ Still rel membawa masalah blok**, bukan sekadar tempat;
     orientasi peta 2–3 dtk sesudahnya tetap dipakai. Still tanpa
     judul harus memancing "kenapa begitu?".
   - **S2 ★ Buku janji:** janji di satu blok dibayar benda/komposisi
     sama dalam keadaan berubah. Uji pertama pasangan **Salé
     B7-17 → B18-11** (vonis 8 YA, dua frame diam cukup). Batas maks
     3 benang = **USULAN UJI**, bukan kunci.
   - **V1 ★ Uji 2 detik tanpa teks (ATURAN UJI, angka 2 detik dari
     sumber explainer, bukan kunci):** frame still menjawab siapa/apa
     mengalami apa tanpa teks. **V1 BUKAN gerbang untuk peta, pohon
     keluarga, dan data sheet** — ketiganya alat baca; untuk ketiganya
     cukup ditanya ke mana mata pergi. V1 penuh hanya untuk still.
   - **V2 ★ Gambar hanya cocok momen ini:** still orang biasa wajib
     tempat + benda + tindakan khas blok itu; bila bisa dipindah ke
     blok lain tanpa terasa salah, idenya diganti. Detail tanpa sumber
     tetap [BELUM VERIFIED], tidak jadi fakta visual.
   - **V3 ★ Satu titik menyala:** yang sedang diucapkan paling terang,
     yang lama tetap ada tetapi redup (api lama redup, api baru terang,
     P12 semua menyala). Yang dimainkan hanya terang api/pin; wash dan
     grading terkunci tidak disentuh.
   Sisanya (B2/B3/B4/S3/S4/V4/V5/V6/hedge) antre, belum divonis jadi
   aturan uji aktif.
7. **Motif koin/tagihan (V4) TERTUNDA (vonis 7).** Motif koin/tagihan
   sebagai motif utama **jangan dikerjakan sekarang**; ditunda sampai
   prolog lolos mata Skipper. Sesudah itu pun hanya dipakai saat
   naskah menyentuh utang/bayaran/akibat, bukan tempelan tiap blok.
   Koin di still P01b sampel prolog adalah isi beat itu, bukan
   penetapan motif seri.

Registry: `tools/kunci-aturan.json` entri
`revisi-frame-by-frame-*-uji` + `revisi-frame-by-frame-motif-koin-tagihan-tertunda`,
bertanggal 2026-12-24T08:52:00+07:00, level kosong disengaja (aturan
uji frame diam, aset terkunci tidak jadi basi karenanya). Penunjuk:
SKILL map-timeline §"Revisi frame-by-frame", story-and-shots
§"Revisi frame-by-frame", `docs/CHECKLIST-SERAH-TERIMA.md` butir
revisi frame-by-frame.

8. **Aturan uji gabungan sejak contact sheet prolog (catatan Skipper
   2026-12-24 12:01–12:10, digabung 12:11 "Catat gabung sama ini";
   aturan uji, belum kunci final).** Satu daftar utuh:
   (satu) Isi bergiliran api–still–zoom in–zoom out antar-beat; peta
      tidak tampil sama dua beat berturut (preflight WARN
      `beat_peta_sama`).
   (dua) Transisi pelan, tidak memusingkan: zoom/geser pelan mengikuti
      beat VO, satu gerak kamera per transisi, hard cut hanya bila
      tanpa alasan (X1). Durasi zoom ±3 dtk = usulan uji, belum kunci.
   (tiga) Api titik kode boleh (bukan generatif), dibesarkan + label nama
      tempat saat beat-nya, titik lain redup.
   (empat) Inset di atas still kurang oke (12:04): still bersih tanpa
      inset tempelan; inset hanya di data sheet (aturan uji
      [G24-INSET]); inset di atas still = WARN `beat_inset`.
   (lima) Still fullscreen penanda tempat didahului zoom-in peta ke
      lokasinya pada beat sebelumnya (12:05 "perlu zoom dulu ke
      lokasinyaa"), baru masuk still; tanpa zoom lokasi sebelumnya =
      WARN `beat_still_tanpa_zoom_lokasi`. Menggantikan bagian
      inset-di-still pada butir 1, 2, dan 5 di atas; inset parent
      peta terkunci tidak berubah.
   (enam) Data sheet boleh fullscreen, acuan jumlah informasi (12:10):
      detail banyak fullscreen, detail sedikit panel di atas
      peta/still; informasi memilih gambar. Detail banyak dipaksa
      panel kecil = WARN `beat_data_sheet_kecil`; ambang 4 butir =
      usulan uji pengkodean, bukan angka Skipper.
   Sheet prolog v2:
   `~/workspace/your_files/contact-sheet-prolog-20beat-v2-20261224.png`.
   Status dan redaksi terpakai: seksi "Aturan uji prolog" ([UP-…]);
   sheet terakhir `contact-sheet-prolog-22beat-v5-20261224.png`.

9. **Data sheet model terpilih: Vox style versi klasik Atlas (uji
   terpilih Skipper 2026-12-24 16:02 WIB "Oke. Sekarang data sheet",
   penajaman "Kita buat vox style tapi versi klasik"; aturan uji,
   belum kunci final).** Teknik Vox — sorot satu frasa, wadah kosong
   tampil lalu terisi saat katanya diucapkan, grafik dibangun
   mengikuti klaim, penghitung berjalan — dalam grammar klasik Atlas:
   parchment, wash, Alegreya, vignette generatif ala Delacroix
   sepertiga panel di sisi judul (teks data dua pertiga, bukan latar
   generatif penuh), garis tipis sepia tanpa robek, sorot frasa
   merah, fullscreen menurut jumlah informasi (butir 8 gabungan
   poin enam), dua kolom untuk detail banyak. Cakupan tipe baru:
   dua klaim berhadapan, garis waktu, rantai utang, sebelum→sesudah.
   Model terkunci lama T3/P3/A3/C3c tetap berlaku; pohon keluarga
   tetap gaya bawah; border sobekan peta terkunci tidak berubah.
   Riwayat contoh: Vox-palette-Atlas 13:33, tanpa-robek 14:02,
   vignette 14:55 (detail + nama sheet di `PANEL-DATA-SHEET.md`
   §"Model terpilih"). Status: [UP-SHEET], naik kunci hanya sesudah
   klip bersuara divonis mata/telinga Skipper. Registry:
   `data-sheet-vox-style-versi-klasik-atlas-uji-terpilih`.

> Naskah ep2 **TERKUNCI ULANG v1.1 2026-12-24 20:23 WIB** (Ain Jalut Versi A + Blok 9 baru + 9 perbaikan). Atribusi Versi A [BELUM VERIFIED] ke kronik, hedge wajib.
