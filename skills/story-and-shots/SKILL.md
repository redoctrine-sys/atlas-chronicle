---
name: story-and-shots
description: "Plan video like a production: beats, shot lists, storyboards, review gates, and a fast-track for simple jobs. Two modes: AI-generation planning, and a documentary mode that locks each shot's visual source class (archive still, data artifact, map, schema, generated illustration) from a locked script before footage search begins. Use when a video needs more than one shot, or when generations keep drifting off-story."
---

# Story and Shots (v1.2.0)

> Rumah kanonik: repo atlas-chronicle `skills/story-and-shots` (gabungan dua arah repo+custom, 2026-12-21: kredit/monetisasi/cek-masa repo + audit arc/durasi/diagnosis custom + aturan still ep2).

> Keputusan & pertimbangan produksi (alasan di balik aturan, vonis Skipper, reproduksi render): `docs/KEPUTUSAN-DAN-PERTIMBANGAN.md`. Serah terima: `docs/CHECKLIST-SERAH-TERIMA.md`. Paket per episode (wajib ada/perlu dicari/dibuat baru): `docs/CHECKLIST-DOKUMEN-PAKET.md`.

Tiap baris VO ditandai MANUSIA/MASSAL/WILAYAH/TITIK/GERAK/TEMPUR/GLOBAL/ANGKA/KEMBALI/NAPAS, lalu diputuskan berurutan level peta → still/fullscreen → animasi → legenda → keterangan, dengan trigger map-timeline kini (panel 560×315 dinamis terikat kata kunci VO ep2+, fullscreen hanya selingan 3–4 dtk antarblok/shot statis ≥12 dtk + war beraksi maks 3 dtk ep2+, taktis ≥2 baris berurutan, battle ≥2 baris berurutan+kontak+manuver bersumber). Ledger anti-template tetap.

Riwayat versi: `references/riwayat.md` (arsip, bukan aturan).

A single good prompt makes a good clip. A good video needs something else:
structure. AI generators make shots; they don't make sequences. The sequence
is your job, and it gets planned before anyone touches a prompt.

## The workflow

1. **Beat it out.** Break the story into beats: one line each, each a change
   in the story (`references/beats-and-shot-lists.md`). If you can't list the
   beats, you don't have a story yet.
2. **Shot-list every beat.** One beat is usually one to three shots. Each shot
   gets a shot-brief (skill video-prompt-craft, kini di custom-skills Muse, bukan repo ini). No shot exists without a
   brief; no brief exists without a beat.
3. **Board it (for anything complex).** Sketch the sequence visually
   (`references/storyboard.md`). Storyboards catch screen-direction flips and
   pacing problems that text hides.
4. **Gate it.** Run the quality gates (`references/quality-gates.md`): style
   proof first, asset lock before generation, beat cards that each carry one
   clear visual change. Max two revision rounds per gate, then move on.
5. **Fast-track the simple stuff.** One product shot, one establishing clip?
   Skip the ceremony (`quality-gates.md` has the short path). Process should
   scale down, not just up.

## Documentary mode

When the video's visuals are **sourced and assembled** rather than generated
shot by shot — archive/data documentaries in the script-forge →
footage-finder → assembly-and-delivery chain (video-creator hanya custom-skills Muse, bukan repo ini) — plan with
`references/arsip/mode-dokumenter.md` (arsip generik non-Atlas; untuk Atlas bagian Documentary mode for map-timeline di bawah yang mengikat) instead of the generation workflow above.
The difference is one decision, made earlier: every shot's **visual source
class is locked in the plan**, from the narration line's content type
(location, data, event sequence, scene, person, document), before any
footage search starts. Data artifacts are always the original file, never
redrawn; location beats default to maps; recurring diagrams (timelines)
are registered devices that return with progress at every new event.

Output is a single `shot_plan.json` contract, gated by
`scripts/rencana_cek.py` (`lint` must pass before footage-finder sees it).
Worked example: `references/contoh-st-helens.md`.

### Documentary mode for map-timeline ("World When") — MENGIKAT (rev. 2026-12-10)

Bila produksi memakai skill `map-timeline`, angka tampilan, layout, gerak, kamera, rel, panel, dan aturan gambar **tidak diduplikasi di sini**. Sumbernya `map-timeline` §0/§4/§5 + aturan hidup ex-`map-collage-events` yang diangkat di akhir skill ini (K1–K18 arsip di `arsip/docs/map-collage-events/`, tidak berlaku sebagai pemilik) + `format/v<versi>.json` episode (urutan kebenaran map-timeline §2). Still 560×315 posisi dinamis per shot (keputusan Skipper); teks panel = kartu fakta, bukan baris narasi; rel 160 px. Yang tetap milik skill ini:

- **Urutan masuk.** Shot plan map-timeline dibangun SESUDAH G-VO. Durasi dan `onset_s` per baris dibaca dari `vo-manifest.json` (produksi-vo §12), bukan dari `Est. dtk` naskah. Masukan wajib: naskah TERKUNCI, manifest lolos G-VO, direktori event G0, `peta-keluarga.json`, `teks-panel.json`, dan format episode.
- **Pembangun plan.** Plan ditulis skrip pembangun dari data, tidak diketik tangan, dan tidak dikoreksi di builder render (map-timeline §2 "Builder hanya membaca plan", S9). Pilot: `build_shot_plan_v3.3.py` + `terapkan-v3.4.3.py` di folder proyek. BELUM masuk skill (redoctrine-video §11).
- **Kontrak plan (skema 2; pilot plan v3.3).**
  - **Tingkat atas:** `format: "map-timeline"` (WAJIB; tanpa kunci ini `rencana_cek.py` tidak menerapkan cek map-timeline), `versi_rencana`, `versi_skema`, `naskah {berkas, sha256, baris[]}`, `fps`, `target_durasi`, `durasi_bicara_dtk`, `faktor_jeda`, `rentang_bab`, `perangkat`, `tag_tanpa_vo`, `shots[]`.
  - **Per shot:** `id`, `baris[]`, `bab`, `t_mulai_s`, `t_selesai_s`, `durasi`, `wav`, `durasi_wav_dtk`, `onset_s`, `onset_metode`, `jeda_pra_vo_dtk`, `jeda_alasan` (WAJIB bila `jeda_pra_vo_dtk` > 0; ∈ {`sapuan_bab`, `transit_z`, `lompat_narasi`}, map-timeline §4 S7), `kelas`, `metode`, `pengeksekusi`, `rute`, `aset_ref`, `klaim_narasi`, `bukti_visual`, `benda_bergerak_utama`, `gerak`, `peran_ritme`, `subtitle`, `event`, `mt`.
  - **`event`:** `id`, `direktori`, `keluarga`, `mode` (panel|kolase), `baris`, `sumber_baris` (WAJIB), `tanggal_sumber`, `tanggal_presisi`, `ticker`, `offset_s`, `offset_sumber`, `pendamping_dari`, `polity_pihak`, `rel` (`{tanggal, teks, keluarga, kilas_balik, lompat_maju, tahun_cerita?}` — `tahun_cerita` opsional, desimal tahun, v6.5 `rel.kini`; atau `null` untuk kartu pendamping), dan `panel {mode, judul, teks, status_teks, kredit, asal, label_ai, aset, masuk_s, masuk_s_aktual, s7_geser_dtk, tahan_dtk, tampil_dtk, fase_peta_dtk, tunggu_dtk, gerak, reframe, digabung_ke, sinkron_keputusan, sumber_baris}`.
  - **`mt`:** `ketuk`, `polity_aktif`, `border_tampak`, `k`, `wash`, `m1_m2`, `marker[]`, `marker_lampau`, `rel {aktif, keluarga, tampil[]}`, `kamera {zoom, zoom_dari, mulai_s, gerak_durasi_s, easing, transit_z, transit_durasi_s, sapuan_bab, sapuan_tahan_dtk, drift_pct_per_dtk}`, `ticker`, `panel`, `transisi`, `sfx_popup`, **plus wajib per shot peta: `tingkat_zoom` (dunia|region|zoom-state-taktis|perang|micro), `kanvas {id, frame_km, kanvas_km, status, sumber}`, `alasan_detail` (kenapa level itu), dan `frame_km` yang WAJIB sama dengan `kanvas.frame_km`** (gate ggg). Plan tanpa medan itu = belum lengkap; lint wajib menolak: level/kanvas/alasan kosong, `frame_km` ≠ `kanvas.frame_km`, wash/opacity wash di level perang, perisai leader di regional/taktis, simbol pertempuran `nama: null`, tempat-aktif tidak sama dengan tempat yang disebut VO.
  - Medan baru yang diputuskan skill lain (mis. `jeda_alasan` S7, tahun cerita rel, mode rel v6.5) ditambahkan ke daftar ini dalam perubahan yang sama. `rel.warna_wilayah` DILARANG (L15).
- **Teks rel, panel, ticker, dan tag dimiliki skill ini** (Opus 2026-12-08). Isi panel = kartu fakta (map-timeline §4; Opus 5–9 #1). Batas panjang dibaca dari `format/v<versi>.json` (blok `teks`/`rel`); jangan disalin ke sini dan jangan dikarang. `klaim_narasi` tetap klaim shot untuk uji klaim, bukan teks panel.
- **Kartu basi dikosongkan di shot montase/putar (aturan kartu basi; DIPUTUSKAN Skipper 2026-12-11 08:33; aturan hidupnya di akhir skill ini; asal arsip `arsip/docs/map-collage-events/` §7).** Berlaku segmen 2 ke atas; segmen 1 v4 tidak diubah retroaktif (residu 5 pelanggaran `cek_rel` tetap sebagai cacat yang diketahui). Plan segmen 2 sudah dicek — aturan tidak terpicu (tidak ada shot montase/putar; 12/12 kartu terisi).
- **Gerbang plan.** `rencana_cek.py lint` (termasuk cek polity/mask map-timeline) + `audit_teks_layar.py` (alat arsip: `arsip/docs/map-collage-events/scripts/audit_teks_layar.py` — bukan skill aktif; kelengkapan + hash; pencocokan klaim oleh agen/manusia) + cek mata objek `mt` di G3. Cakupan wash-yatim plan segmen = opsi (b) (hanya polity ber-wash yang `polity_pihak` event di plan itu; sisanya `[wash-yatim-luar-cakupan]`) + fallback peta/direktori ke `<plan>/..` dengan pelanggaran bila tak ditemukan di bawah `produksi-1204` (akar T3, butir 13, 2026-12-11; aturan lengkap di `map-creator/references/data-peta.md`). Cek lint map-timeline yang BELUM ADA (S9 `label_ai`, `kilas_balik`, `pendamping_dari`, wash pertama/S7, `tanggal_sumber`, pointer wilayah) dilaporkan TIDAK TERUKUR, bukan LOLOS. Wash pertama di TENGAH event (shot lanjutan tanpa panel sendiri, `event` null + `rel.aktif` event berpanel sebelumnya; vonis Opus 2026-12-12 V035/V068a/V070): lint `s7-panel` tidak menuntut panel — diperiksa hanya durasi sapuan 0,8–1,0 dtk + `mulai_s >= t_mulai_s` (`[s7-tengah-event]`); shot pembawa event yang panelnya hilang tetap GAGAL `s7-panel`.
- **Brief still:** tiap slot generate mendaftar tokoh BERNAMA di adegan (untuk `qc_wajah_bernama`, map-timeline §5) dan membawa negatif glif (bagian Generate still/artwork di bawah). **Wajah tokoh bernama disembunyikan** (dari belakang, jauh, atau siluet — bukan wajah terlihat); figuran anonim boleh menghadap kamera.
- **Metode peta:** semua shot PETA memakai `metode: PETA-V4`, `pengeksekusi: skrip-renderer`. `PETA-VEKTOR`/`PETA-GERAK`/`PETA-SATELIT` tidak dipakai.
- **Anggaran waktu tanpa narasi milik shot plan:** `durasi_episode` = bicara + jeda pra-VO + sapuan/napas/transisi, dicatat di tingkat atas.
- **Wash colour + transisi — penunjuk + tanda plan.** Aturan kanoniknya satu rumah di `map-timeline` §3.7 ("Aturan wash colour", Skipper 2026-12-12 11:50; "Aturan transisi + wash dipersempit", Skipper setuju 2026-12-12 14:48) — tidak disalin di sini. Kewajiban tanda plan skill ini: per shot tandai kata kunci wilayahnya, wilayah yang sedang dibahas/berubah vs sebutan sambil lalu, wash aktif/lampau beserta mask+warna+labelnya, dan penanda transisi tiap pergantian jendela (termasuk klausa jembatan narasi bila lompat jauh, waktu mundur, atau ganti tulang cerita); beat wilayah tanpa wash/mask/label atau pergantian jendela tanpa penanda = plan belum lengkap. Snapshot lintas-waktu (payoff/fast-forward di luar tahun snapshot dasar) dibangun dari poligon Cliopatria tahun itu, bukan digambar tangan.
- **Prolog bingkai dunia.** Episode dibuka bingkai dunia sebelum putar balik ke awal rentang: keadaan dunia (barat/tengah/timur relatif terhadap peristiwa jangkar) + jembatan singkat ke tiap jendela utama, lalu putar balik terucap ke tahun awal. Prolog wash arc + pin + label + panel still, tanpa bendera/perisai/panah (map-timeline v0.3.47).
- **Simbol/token/tanggal per shot (L29 final map-timeline, review Opus HistoryMarche 2026-12-14).** Shot plan map-timeline wajib menandai per shot: tempat disebut VO + kata pemicu simbolnya (cincin+pelat+ikon ≥40 px, satu tempat aktif, skala kanvas cukup dekat), agen token + jalur px-nya (≥180 px atau kepungan), urutan token tiba → cincin → pin → warna menyebar, **shield dua opsi di region/taktis — negara di ibu kota saja atau pasukan mengikuti pasukan beraksi; shield tokoh tanpa aksi perang/pasukan tidak sah (tanpa blok pasukan; blok hanya battle)** + sumber lokasi-tanggalnya, dan tanggal tunggal kanan atas yang tidak mundur. Angka rinci/gate (a)–(j) milik map-timeline L29, tidak disalin ke sini; plan tanpa tanda ini = belum lengkap, dan render MP4 menunggu frame kunci + cek tabrakan simbol lolos.
- **Audit kelengkapan arc sebelum seleksi.** Plan hanya memakai event/arc dari hasil audit kelengkapan arc wilayah-per-wilayah (bagian "Audit kelengkapan arc" di bawah; vonis tulang/kilasan/beat/buang berdasar signifikansi+ironi terang+hidup orang biasa, diagnosis bukan skor bobot lama/kuota) yang disetujui di gerbang G0 (map-timeline §3.2); event di luar audit tidak masuk plan tanpa audit ulang + persetujuan.

**Atlas Chronicles — shot plan per baris, zoom, simbol regional (catatan Skipper pilot 1204, 2026-12-14).** Plan melayani konsep script-forge §5.3: kondisi dunia pada potongan linimasa, family utuh siapa–kenapa–efek dengan ironi terang, tersusun blok per babak tahun (pilot: 21 blok, 4 babak) — peristiwa judul penanda waktu, bukan pusat yang semua shot mengorbit padanya. Struktur babak/blok dari peta beat naskah dicatat apa adanya di plan (`rentang_bab` per babak, blok per family); plan tidak menyusun ulang family menjadi potongan pendek.

- **Shot plan per baris.** Tiap baris narasi terkunci punya entri shot-nya sendiri di plan; penggabungan beberapa baris dalam satu shot hanya bila dinyatakan eksplisit di `baris[]` shot itu. Tidak ada baris yatim tanpa shot dan tidak ada shot narasi tanpa baris sumber. Onset/durasi per baris tetap dibaca dari `vo-manifest.json` (urutan masuk di atas).
- **5 level zoom per event ep2+** (4 level ep1/riwayat). Tiap event ditetapkan level zoom-nya — (1) dunia/konteks luas, (2) region 2000, (3) **tactical 1000**, (4) **war 350 terkunci**, (5) **micro 20 terkunci** (Skipper 2026-12-23 10:33 "Micro ganti 20 km" + 10:34 blok pasukan skala 0,70, menggantikan micro 10 km 2026-12-22; sungai Cannae khusus micro; hanya bila detail perang menentukan hasil, inset micro = war, unit micro terkunci 13:45 tanpa banner, base micro generatif terkunci 20:25 moving code bulat kecil warna wash) — dan level itu dicatat per shot event tersebut beserta kanvas + alasan (kontrak `mt` di atas). Level dipilih menurut skala yang harus terbaca pada event itu; berpindah level mengikuti aturan zoom hemat (hanya saat pindah arc/area jauh), bukan naik-turun level tiap baris.
- **Simbol regional/taktis: tanpa blok pasukan (v1.1.3).** Gerak ditunjukkan panah jalur asli + cincin kota aktif/X kontak; blok pasukan hanya di battle.
- **Pertempuran tanpa wash, panah boleh (keputusan Skipper 2026-12-15).** Panah perang tumbuh sebelum blok bergerak, maks 2/pihak, berhenti garis kontak, memudar saat X muncul. Blok volume datar (1 blok = 1 kompi relatif) bergerak langsung, perisai leader datar + nama menempel, border wilayah putus-putus, terrain ditonjolkan. X merah tanpa border/halo putih hanya muncul saat kontak, blok kontak menempel dekat X.
- **Panah regional: kepala menyambung.** Panah gerak/rute di skala regional wajib **kepalanya menyambung** ke badan panah dan berhenti di tujuannya — kepala panah tidak terpisah, melayang, atau berhenti sebelum tujuan.
- **Panah jalur asli + wash arc lengkap (Skipper 2026-12-15).** Panah mengikuti jalur aslinya: rute laut menyusuri laut/selat sebenarnya (Venesia–Adriatik–Ionia–Aegea–Dardanella–Konstantinopel), rute darat mengikuti jalan/lembah/koridor historis — bukan garis lengkung skematik. Shot plan mencatat waypoint rute; gate piksel rute laut 0 sampel darat kecuali ujung pelabuhan/pengecualian eksplisit; kepala panah satu siluet. Wash arc: semua area yang berkaitan dengan arc menyala bersama (arc Konstantinopel = Venesia, Zara, Bulgaria, Trebizond, Georgia, Byzantium, Nicaea, + Latin Empire sesudah 1204); daftar wilayah terkait tiap arc wajib ada di shot plan (`arc_wilayah_terkait`, per shot `spesifikasi_visual.wilayah_terkait_arc`). Plan tanpa daftar arc / dengan panah skematik = belum lengkap.
- **Label tanpa garis penunjuk (regional/taktis/pertempuran).** Label diletakkan menempel/dekat objeknya **tanpa leader line**. Bila label bertabrakan, geser labelnya, ubah level zoom, atau tunda label itu — jangan menyelesaikan tabrakan dengan menambah garis penunjuk. **Satu-satunya pengecualian: label polity di kanvas dunia** boleh leader line (L16, matriks L33(0)); label tokoh/kota tidak pernah.
- **Babak tanpa tulisan di layar (ditegaskan Skipper 2026-12-21).** Babak adalah struktur naskah/pengelompokan rentang tahun, BUKAN kartu/tulisan babak di layar — episode 1 tidak punya tulisan/kartu babak. Jangan buat shot/kartu babak tersendiri. Penanda yang dirasakan penonton = selingan fullscreen pembuka blok + header rail berisi judul babak dan rentang tahun blok (penanda sah di rail, bukan kartu babak). **Koreksi ep2+ (Skipper 2026-12-21 14:41 WIB):** judul babak **tampil** di selingan fullscreen jeda napas antar-babak/antar-blok bersama quote — itulah pembedanya dari fullscreen/still lain (rincian di §Aturan still episode 2+); tetap bukan kartu babak tersendiri, judul menempel di selingan jeda napas.
- **Still: hanya tokoh bernama wajahnya disembunyikan** (belakang/jauh/siluet). Figuran anonim boleh menghadap kamera/berwajah; still tokoh bernama berwajah terlihat tidak lolos plan.
- **Kelengkapan plan.** Plan belum lengkap bila: ada baris tanpa shot, event tanpa level zoom/kanvas/alasan, `frame_km` ≠ `kanvas.frame_km`, blok pasukan di region/taktis atau shield di luar dua opsi (bukan negara di ibu kota / bukan pasukan mengikuti, termasuk shield tokoh tanpa aksi) atau tanpa pelat nama, **pertempuran memakai wash (border putus-putus justru WAJIB, bukan cacat)**, panah regional berkepala lepas, label regional/taktis/pertempuran bergaris penunjuk, simbol pertempuran tanpa nama tempat, kartu babak tersendiri (judul babak hanya menempel di selingan jeda napas ep2+, lihat §Aturan still), atau still tokoh tak bernama / berwajah terlihat.

Ritme/gerak (§3a), rekonstruksi, sadar-alat, dan standar eksekusi SKEMA-PETA generik (termasuk butir 4–8: titik pusat radius/zona, urutan zoom tiap shot peta, uji baca, label staggered + cek mata, satelit default dokumenter kontemporer + kontras rute) satu rumah di `references/arsip/mode-dokumenter.md` — tidak diringkas ulang di sini.
**Pengecualian Atlas/map-timeline tetap:** alas peta adalah peta vektor data Cliopatria v4 yang terkunci (map-timeline L12) — citra satelit modern adalah anakronisme untuk peta 1204 dan **PETA-SATELIT dilarang** di sana (lihat "Documentary mode for map-timeline" di atas).

## Rules that don't bend

- **Story first, prompts second.** A shot list written before any generation
  beats ten brilliant prompts generated in random order.
- **Every shot earns its place.** If removing a shot changes nothing, remove
  it. AI video tempts you to keep generating; editing is the skill.
- **Plan the joins.** Shots don't just sit next to each other. They cut.
  Note the transition or match cut per join in the shot list, or the assembly
  stage inherits a mess.
- **Budget the seconds.** Total runtime divided by shot count is your
  per-shot budget. A 60-second video at 8 seconds a clip is eight shots max.
  Plan eight, not fifteen.
- **Baris baru wajib dibaca bersama baris sesudahnya** (ditanam 2026-12-12, review Opus naskah v3.6). Setiap baris VO yang baru, dipindah, atau dipotong dibaca/didengar bersama baris sebelum dan sesudahnya sebelum rekam dan sebelum plan dikunci; periksa rujukan menggantung "he", "that year", "in June", "one year", "still", "another" — tahun/nama terakhir baris baru ditangkap rujukan baris berikutnya (kasus V045a→V046, V070→V071, V134a→V135, V186→V186a). Uji dengar konteks tersambung adalah buktinya.
- **Lock assets before generating.** Characters, products, key props get
  registered (`../character-consistency/`) before the first generation, not
  after the third reshoot.
- **Momen manusia + callback (sesi referensi 2026-12-15, Epic History First Crusade):** anekdot pribadi tanpa foto arsip divisualkan panel still 560×315 dinamis + caption nama/tahun melayang di atas peta yang tetap hidup selama barisnya (diagnosis still ep2+, bukan durasi kaku), bukan peta saja dan bukan fullscreen lama (fullscreen hanya selingan 3–4 dtk antarblok/shot statis ≥12 dtk, war beraksi maks 3 dtk ep2+). Tokoh yang kembali sesudah absen ditandai kartu yang sama tampil lagi (shield hanya bila dua opsi negara/pasukan terpenuhi) + pin lama menyala; kata jembatan saja tidak cukup. Bukti: `produksi-1204/referensi-delivery-visual-20261215.md`.

## Credit dan manifest sumber (wajib tiap episode) — satu rumah skema manifest lisensi

Skema ini satu-satunya skema manifest lisensi Atlas: musik/SFX
(pencipta-bgm-sfx), gambar asli (footage-finder), still, dataset, dan
font semuanya entri `credits-manifest.json` yang sama; skill lain
menunjuk ke sini, tidak membuat skema manifest kedua.

- **Manifest kredit wajib ada sebelum render final.** Tiap episode punya
  `credits-manifest.json` (skema `credits-manifest/1`, format di
  `engines/atlas-chronicle-1204/credits-manifest.README.md`) di folder episode:
  per aset terpakai — id, jenis, nama, sumber, lisensi, teks atribusi wajib
  persis, dipakai di mana, status kejelasan lisensi.
- **Aset tanpa sumber = gate gagal.** Aset terpakai yang tidak ada di manifest,
  atau statusnya `belum-jelas`, menahan render final dan publikasi (cek gate
  dipasang Code di engine; render pratinjau cukup peringatan).
- **Lisensi tidak jelas ditandai `belum-jelas`, tidak ditebak.** Verifikasi dari
  sumber resmi lisensi (halaman ketentuan penyedia/dataset), catat buktinya di
  `catatan`, baru ubah status jadi `jelas`.
- **Atribusi tampil dua tempat:** kartu kredit penutup episode dan blok
  atribusi di deskripsi video, teks persis dari manifest. Musik CC BY per trek,
  data peta/DEM/font per entri. Pengungkapan "Altered or synthetic content"
  wajib saat upload bila ada still/VO AI; still AI juga berlabel badge kecil.
  Kartu dan deskripsi dibuat otomatis dari manifest yang sama (`engine-block/tools/credits.py card`
  dan `credits.py description --out description_credits.txt`); YouTube mewajibkan kredit musik
  Creative Commons di deskripsi, bukan hanya di video. Gate `--final` memeriksa file deskripsi ada dan
  memuat semua atribusi wajib plus pengungkapan konten sintetis.
- **Aset baru = entri baru saat itu juga.** Menambah trek, still dari sumber
  baru, dataset, font, atau SFX pustaka tanpa entri manifest membuat plan
  belum lengkap, sama seperti beat wilayah tanpa wash.

## Audit monetisasi still (aturan 2026-12-17, semua episode)

**WAJIB sebelum render final:**
- Cek frame kosong/abu-abu untuk SEMUA still sebelum ekspor, bukan sampel.
- Still tidak dibuat sebelum daftar ID baris kekerasan episode itu ada
  (hasil pindai naskah di script-forge: pembunuhan, eksekusi, mutilasi,
  kelaparan ekstrem, kekerasan seksual, pembantaian, dan sejenisnya).
  Setiap still untuk ID di daftar itu: gaya lukisan non-grafis, tanpa
  darah, mayat, atau kepala terpenggal eksplisit — tunjukkan akibatnya
  (kota kosong, gerbang tertutup, asap jauh), bukan lukanya. Episode baru
  memindai naskahnya sendiri; daftar pilot 1204 di `references/riwayat.md`
  adalah contoh, bukan daftar tetap.
- Badge "AI generated" wajib ada di tiap still AI (transparansi), tapi kecil
  dan halus di pojok — bukan besar/kontras sampai mengganggu gambar. Ukuran
  persisnya vonis mata Skipper.
- Cek masa / anti-anakronisme untuk SEMUA still (panel, selingan fullscreen,
  peta perang): tahun + wilayah eksplisit di brief/prompt, isi dari profil
  zaman, still anakronistik = GAGAL dibuat ulang. Rinciannya di subbagian
  "Cek masa / anti-anakronisme still" di bawah.

### Cek masa / anti-anakronisme still (aturan Skipper 2026-12-08; ditulis di bagian still ini 2026-12-18)

Aturan ini berlaku untuk **semua still** dalam proses ini — panel di peta,
selingan fullscreen, dan still di peta perang — baik still generate baru
maupun still pakai ulang. Ia bukan hanya aturan prompt: shot plan dan brief
per shot wajib membawanya sejak still direncanakan, bukan baru dicek sesudah
gambar jadi. Satu rumah aturan ini skill ini (§Rute gambar panel + §Generate still/artwork); `footage-finder` menunjuk ke sini,
bagian Generate still/artwork skill ini (prompt + profil zaman + checklist QC per still),
`video-prompt-craft` (brief per shot; skill custom-skills Muse, bukan repo ini — pemilik brief repo: skill ini), `review_kontinuitas` dan `video-qa`
(gerbang QC). Bila ada perbedaan redaksi, aturan Skipper yang menang.

- **Tahun + wilayah eksplisit.** Setiap brief/prompt still WAJIB menyebut
  periode (tahun event) dan wilayah secara eksplisit, dan membawa larangan
  anakronisme eksplisit: tidak ada benda, kendaraan, pakaian, material, atau
  teknologi dari sesudah tahun itu (tanpa listrik, mesin, kaca modern,
  plastik, teks tercetak — jangan sampai ada motor listrik di zaman
  Konstantinopel). Kalimat wajibnya ada di bagian Generate still/artwork skill ini dan `video-prompt-craft` (custom-skills, bukan repo); salin apa adanya, ganti tahun dan
  wilayahnya.
- **Fakta dari profil zaman, bukan tebakan model.** Isi still (pakaian sipil
  dan rohaniwan, zirah dan senjata, pasukan berkuda, armada/kapal,
  bangunan/kastil/kota, heraldik/lambang, benda sehari-hari) diambil dari
  **profil zaman episode** dan lembar acuan visual per still, tiap butir
  dengan sumbernya. Butir tanpa sumber tidak dimasukkan ke prompt; komposisi
  menghindarinya (jarak, siluet, potongan). Tiap pihak/budaya memakai budaya
  materialnya sendiri — jangan satu "gaya Eropa" atau satu "gaya Timur"
  untuk semua pihak. Heraldik mengikuti emblem yang dipakai di peta episode;
  polos bila ragu atau tidak tercatat dipakai pihak itu pada periodenya.
- **Gaya ≠ isi.** Anchor gaya (pilot: Delacroix) mengatur sapuan, cahaya, dan
  palet SAJA. Kostum, zirah, arsitektur, dan benda dari anchor tidak disalin;
  busana Orientalis abad ke-19 (sorban Utsmani, busana Maroko/Aljazair) adalah
  anakronisme untuk periode episode, walaupun gayanya sudah Delacroix.
- **Batas akhir periode.** Tidak ada benda, bangunan, kapal, senjata, atau
  gaya yang baru muncul sesudah akhir rentang episode — termasuk yang baru
  muncul sesudah tahun event tetapi masih di dalam rentang episode, bila
  shot-nya mengklaim tahun event itu.
- **Cek masa per still, sebelum dipakai.** Pemeriksa membuka still pada
  ukuran penuh dan memeriksa tiap kategori profil zaman untuk tiap pihak yang
  tampil, heraldik, tokoh bernama tanpa wajah, tanda khas AI (termasuk teks
  terbaca/palsu di dalam gambar), gaya konsisten, dan label "AI generated";
  hasil dicatat satu baris per still di log yang sama dengan log-usage
  (checklist QC per still bagian Generate still/artwork). **Still yang memuat benda
  anakronistik = GAGAL, dibuat ulang — bukan catatan**, sama seperti still
  kekerasan grafis dan frame kosong di atas.
- **Cek massal per batch.** Still yang digenerate atau dipasang dalam satu
  batch dicek semuanya, bukan sampel: contact sheet batch berlabel kode shot
  untuk vonis mata Skipper, ditambah cek masa ukuran penuh per still di atas
  untuk detail yang tidak terbaca di contact sheet. Batch belum serah terima
  sebelum tiap still-nya punya putusan tercatat (lolos / generate ulang).
- **Pengecualian hanya untuk gambar asli.** Lukisan/potret asli yang
  anakronistik boleh tampil hanya dengan label tanggal sebenarnya di layar
  (mis. Delacroix "1840", potret Temujin era Yuan dilabeli digambar ±70 tahun
  kemudian — map-timeline L6). Pengecualian ini tidak berlaku untuk still
  generate: anakronisme di still generate tidak bisa diselamatkan dengan
  label, tetap GAGAL.

### Generate still/artwork (gabungan nano-banana-artwork, Skipper 2026-12-21)

Skill `nano-banana-artwork` dilebur ke sini; nama vendor tidak lagi mengikat
aturan. Bagian poster/API skill lama (konsistensi karakter Pixar, logo, biaya
API) tidak berlaku untuk episode Atlas dan tidak dipindahkan — aslinya ada
di riwayat git. Aturan di bawah berlaku untuk alat generate apa pun.

- **Rute generate tanpa API (Skipper 2026-12-08).** Still episode digenerate
  lewat aplikasi/web Gemini (Nano Banana gratis, beberapa akun Skipper) +
  generate Muse sendiri, bukan API berbayar. **Konsistensi karakter antar
  still dilonggarkan** — tiap panel adegan berbeda, ketidakkonsistenan antar
  still bukan cacat (beda dari video yang mengunci kontinuitas karakter).
  Generate hanya langkah terakhir pencarian gambar: naskah asli dan foto
  lokasi yang gayanya cocok dicari dulu (footage-finder memutuskan rute dan
  menulis brief; pengeksekusi generate tidak memutuskan sendiri still mana
  yang digenerate).
- **Satu gaya per episode: lukisan minyak Romantis ala Delacroix** (palet
  oker/emas hangat). Anchor gaya = lukisan Delacroix asli (pilot: *Entry of
  the Crusaders in Constantinople*, 1840 — flat scan, BUKAN foto lukisan di
  dinding museum yang memuat dinding, bingkai, dan kepala pengunjung).
  Setiap prompt membawa blok gaya Delacroix + anchor itu. Gaya mengatur
  sapuan, cahaya, palet SAJA (lihat "Gaya ≠ isi" di atas); kalimat wajib
  tiap prompt (EN): "The Delacroix reference governs brushwork, light and
  palette ONLY. Do NOT copy its costumes, armour, architecture or
  composition. Do NOT add 19th-century Orientalist dress or ornament.
  Depict [wilayah] in [tahun] exactly as specified below. Do NOT include
  any object, vehicle, clothing, material, or technology from after
  [tahun] — no electricity, engines, modern glass, plastic, or printed
  text."
- **Tanpa glif — WAJIB.** Setiap prompt membawa negatif: "no text, no
  numerals, no writing, no signature, no letters, no inscriptions". Still
  berglif apa pun (huruf, angka, tulisan di buku/gulungan/spanduk, coretan
  tanda tangan/monogram) = GAGAL, bukan catatan; buku/gulungan/surat hanya
  tertutup, tergulung, atau terlalu jauh untuk memuat glif. Crop/inpaint
  hanya sah bila lolos QC ulang ukuran penuh. QC mata ukuran penuh dicatat
  satu baris per still di ledger: `qc_glif`, `qc_wajah_bernama`,
  `qc_anakronisme` (LOLOS|GAGAL, GAGAL disertai benda/area); still dirujuk
  plan tanpa ketiga field atau salah satunya GAGAL = belum serah terima.
- **Bukan poster karakter.** Foto orang nyata tidak dipakai sebagai anchor
  identitas tokoh sejarah (menghasilkan potret palsu); referensi hanya
  anchor gaya lukisan. Tokoh bernama dari belakang/jauh/siluet, wajah
  (termasuk profil sebagian/tiga perempat) tidak pernah terlihat; figuran
  anonim boleh berwajah asal bukan subjek utama/close-up, tidak dimodel
  dari foto orang nyata, dan tidak bisa dikira tokoh bernama. Brief wajib
  mendaftar tokoh bernama per still.
- **Batas artefak vs ilustrasi (Skipper 2026-12-09).** AI tidak memalsukan
  dokumen/benda artefak itu sendiri (manuskrip, koin, segel, tanda tangan).
  Lukisan adegan ala Delacroix atas event artefak, tokoh bernama dari
  belakang, adalah ilustrasi dan boleh digenerate berlabel "AI generated";
  bendanya hanya tertutup/tergulung/jauh tanpa glif dan tanpa desain
  segel/koin terbaca. Dramatisasi bentuk dicatat `dramatisasi:` di ledger.
- **Lembar acuan visual per still sebelum generate**: pakaian, zirah/senjata,
  arsitektur, benda, lanskap — tiap butir dengan sumbernya (objek museum,
  naskah bergambar sezaman/dekat, kajian budaya material); lembar fakta
  saja tidak cukup bila tidak memuat budaya material. Butir tanpa sumber
  tidak masuk prompt. **Satu adegan, satu tempat, satu waktu** — still
  tidak menggabungkan dua event/tempat/tahun, dan tidak menyiratkan tindakan
  terjadi pada tanggal shot bila sumber menempatkannya di waktu lain.
  Generate tidak lolos cek fakta = GAGAL; fakta visual tidak diketahui
  dicatat sebagai celah, jangan ditebak model.
- **Profil zaman episode wajib sebelum still dibuat** (isi per episode adalah
  data episode, bukan skill): rentang tahun + wilayah, lalu per budaya/pihak
  yang tampil — pakaian sipil, rohaniwan, zirah/senjata, pasukan berkuda,
  armada/kapal, bangunan/kastil/kota, heraldik, benda sehari-hari — daftar
  boleh dan dilarang (anakronisme) masing-masing bersumber. Tiap pihak
  memakai budaya materialnya sendiri; heraldik mengikuti emblem peta
  episode, polos bila ragu; bila ragu sederhanakan komposisi. Tanda khas AI
  ditolak: tangan/jari cacat, wajah rusak figuran, huruf palsu, simetri
  aneh, kilap render 3D. Checklist QC per still sebelum dipakai: kategori
  profil zaman tiap pihak, heraldik, tokoh bernama tanpa wajah, tanda AI,
  gaya konsisten, label "AI generated" — satu gagal = dibuat ulang.
- **Format panel, bukan poster.** Rasio mengikuti slot panel episode
  (v6.5 panel 560×315 dinamis); generate 5:4 atau 4:3 lalu crop di
  perakitan, catat dimensi keluaran nyata; jangan rasio poster 2:3.
  Resolusi akhir minimal 2K / lebar ≥1.280 px. Satu gambar per event,
  still berbeda tiap event; variasi tempat wajib (jangan kota yang sama
  beruntun). Ledger mencatat `jarak` (jauh/sedang/dekat), `ruang`
  (interior/eksterior), `waktu` (siang/senja/malam): dua still berurutan
  di tempat sama tidak boleh triple identik atau mengulang susunan figur
  utama yang sama.
- **Still dibuat untuk Ken Burns**: subjek utama jangan menempel tepi
  (margin aman ±15 %); engine zoom pelan 0,3–0,6 %/dtk, skala total
  1,04–1,10, pan maks 6 % lebar slot, easing sine in-out, dua panel
  berurutan beda jenis gerak, panel >24 dtk reframe crop detail dari still
  yang sama. Artefak asli tidak pernah diparallax.
- **Label AI + usage logging dijamin.** Setiap still — termasuk draf dan
  panggilan gagal — dicatat di `log-usage.md` proyek (attempt, alat, model
  persis, masukan, keluaran, dimensi, kredit Flow bila ada, gagal/ulang)
  dan ledger `ai_generated: true`, tool, tanggal, `prompt_ref`,
  `ai.label_layar: "AI generated"`. Still tanpa entri ledger AI = belum
  serah terima; label tidak hilang saat still dipakai ulang. Saat upload
  periksa pengungkapan konten sintetis platform pada hari upload.

### Rute gambar panel: asli / generate / kartu (merge footage-finder §14, Skipper 2026-12-21)

Keputusan rute per slot panel dicatat di shot plan/ledger; pengeksekusi
generate tidak memutuskan sendiri still mana yang digenerate. Urutan
pencarian gambar panel, tidak boleh dilompati:

1. **Gambar sejarah asli yang gayanya cocok** — domain publik, asal-usul
   terverifikasi, hanya yang cocok dengan satu gaya episode. Lukisan
   Delacroix asli hanya untuk event yang memang digambarkannya (pilot:
   *Entry of the Crusaders in Constantinople*, 1840, flat scan — bukan
   foto dinding museum). Lukisan bersubjek lain bukan "suasana" event:
   anakronisme tanpa label. Gambar asli beda gaya (miniatur, ukiran
   abad ke-19) bukan gambar panel: tampil sebagai artefak data
   (DATA-ARTIFACT) atau referensi visual still AI.
2. **Foto lokasi/artefak masa kini** — hanya bila tidak merusak satu
   gaya; untuk gaya Delacroix foto modern dianggap merusak kecuali
   Skipper menyatakan lain per berkas. Foto yang merusak gugur dengan
   kode penolakan `GAYA` (bukan `RES`/`ERA`), dicatat di laporan celah.
   Mengubah foto jadi "lukisan" lewat filter/style-transfer tidak
   meloloskannya: hasilnya still AI berlabel "AI generated".
3. **Generate** — hanya bila 1–2 tidak ada yang layak, mengikuti
   §Generate still/artwork di atas, dengan brief tertulis (event,
   periode, wilayah, fakta lembar acuan, tokoh bernama per still,
   negatif glif, larangan anakronisme eksplisit) masuk dokumen keluaran
   per shot. Pencarian gambar asli berjalan paralel dengan verifikasi
   tanggal, bukan sesudahnya.
4. **Fallback terakhir:** peta + kartu teks tanpa gambar — dicatat
   sebagai celah, bukan kegagalan produksi.

- **Satu gambar per event, tanpa pakai ulang** untuk dua event (lebih
  ketat dari anggaran tampil umum; crop/detail berbeda tidak cukup).
- **Lantai resolusi panel:** lebar file ≥1.280 px DAN area crop yang
  dipakai ≥ ukuran slot panel format episode dalam piksel asli;
  di bawah itu = `RES` dengan keputusan terlihat.
- **Label anakronisme gambar asli:** lukisan/potret asli anakronistik
  yang tampil wajib label tanggal sebenarnya di layar (mis. "1840").
- **Gerbang G0:** gambar panel tidak dieksekusi final sebelum daftar
  event/arc disetujui Skipper; pencarian boleh paralel, penetapan
  final menunggu persetujuan.
- Lisensi gambar asli diverifikasi footage-finder (penjaga lisensi);
  skema manifestnya satu rumah di §Credit dan manifest sumber skill ini.

### Still di peta perang (aturan Skipper 2026-12-17)

Rumah tunggal aturan ini kini bullet "Still war" di §Aturan still
episode 2+ di bawah — tidak diulang di sini.

## Audit kelengkapan arc sebelum kunci (Skipper, 2026-12-21)

Sebelum arc dan range tahun episode "World When" dikunci, wajib **sapuan
sistematis wilayah-per-wilayah** seperti pencarian cerita episode 1 (1204) —
bukan hanya memverifikasi daftar event/arc yang sudah ada. Material lama
(direktori event, kartu arc) adalah titik awal, bukan bukti kelengkapan;
arc yang tidak pernah masuk daftar lama tidak akan terlihat oleh verifikasi.

- Sapu semua wilayah dalam jendela range kandidat, termasuk wilayah di
  luar benang utama episode (jangan terikat benang Mongol/Konstantinopel
  atau benang episode sebelumnya — koreksi konsep Skipper 2026-12-20).
- Wilayah tanpa peristiwa signifikan dinyatakan **kosong dengan dasarnya**,
  bukan dilewati diam-diam.
- Peristiwa kandidat dinilai dengan ukuran yang sama: signifikansi
  (mengubah keputusan/takhta/keluarga lain/banyak hidup), ironi terang,
  hidup orang biasa yang bisa ditampilkan, casus belli pemicu+validasi.
  Vonis: tulang / kilasan dosis kecil / beat / buang + alasan. Story
  ditambah asal signifikan+ironi, bukan demi daftar-periksa benua —
  wilayah tanpa peristiwa tahun itu dibuang, bukan dipaksakan.
- **Range tahun diuji dari peristiwa tepi**: bandingkan range rekomendasi
  vs lebih sempit vs lebih lebar; range dipilih yang menampung arc tulang
  tanpa memaksa, dan peristiwa yang hilang/masuk di tiap pilihan disebut
  eksplisit. Awal range sebaiknya peristiwa yang menanam retakan/penyebab
  (mis. 1252 Berke masuk Islam untuk 1258), akhir range penyelesaian
  arc tulang (mis. 1264 Ariq Böke menyerah), bukan sekadar ±N tahun
  dari tahun judul.
- Hasil audit adalah dokumen tersendiri (tabel wilayah: peristiwa
  terkuat, vonis) sebelum paket keputusan arc/range diajukan ke Skipper.
- **Durasi mengikuti cerita, bukan episode sebelumnya (Skipper,
  2026-12-21):** bila semua arc yang lolos audit memang menarik dan
  signifikan, durasi episode boleh lebih panjang atau lebih pendek dari
  episode 1 — jangan memotong arc yang layak hanya demi menyamai durasi
  pilot, dan jangan memanjangkan demi terlihat setara. Jumlah arc dan
  kedalamannya ditentukan signifikansi+ironi+napas, bukan target menit.

## Kekuatan arc: diagnosis, bukan gerbang (Skipper, 2026-12-21)

Empat pertanyaan untuk menilai arc episode "World When":

1. Ada **titik balik yang bisa ditunjuk** — momen atau proses yang
   sesudahnya keadaan tidak sama lagi. Bukan wajib keputusan manusia:
   keputusan raja adalah bentuk yang paling gampang diceritakan, tetapi
   kecelakaan, wabah, banjir, kelaparan, kerumunan tanpa pemimpin, dan
   pembusukan pelan juga sah. Aturan "keputusan manusia" yang mutlak
   bias orang besar dan akan menggugurkan arc sekelas Wabah Hitam.
2. Sebabnya jelas dan akibatnya terbayar di dalam episode, tanpa
   lompatan yang membuat penonton rancu.
3. Ada ironi yang terasa tanpa perlu diceramahi.
4. Hidup orang biasa bisa ditampilkan, bukan hanya penguasa dan pasukan.

**Empat pertanyaan ini alat diagnosis, bukan gerbang dan bukan skor.**
Dipakai untuk melihat di mana arc kuat dan di mana tipisnya. Jangan
dibuat tiering bersyarat angka (tulang wajib 4/4, pendukung 3/4, dst) —
itu daftar-periksa berkedok rapi: agent mulai menghitung kotak, arc
dipaksa masuk kotak sebelum ceritanya utuh, dosis ditentukan kotak
bukan kekuatan cerita. Label tulang/pendukung/kilasan adalah nama yang
diberikan sesudah penilaian untuk memudahkan perencanaan, bukan kuota
yang diisi sebelumnya. Dosis dan durasi muncul dari cerita itu sendiri.

Dua hal di luar empat pertanyaan yang tetap ditimbang sebagai penilaian,
bukan syarat: pegangan penonton (nama/tempat/pertanyaan yang dikenal)
dan bisa-tidaknya ditampilkan jujur di peta/visual.

Yang mutlak hanya tiga larangan: (a) arc tidak masuk hanya demi
mewakili wilayah/benua; (b) sebab-akibat yang rancu tidak diceritakan;
(c) data peta tidak dikarang. Di luar itu penilaian cerita adalah
penilaian — standar Skipper: "video yang menggairahkan untuk ditonton".
- **Pertanyaan 2 bukan gerbang tersembunyi (review Code Sonnet kerangka
  1258, disepakati Skipper 2026-12-21):** akibat yang jatuh di luar range
  tahun bukan alasan menolak arc. Yang dinilai adalah cerita di dalam
  range; penutup kilasan/epilog satu kalimat untuk akibat di luar range
  itu sah. Standar ini berlaku seragam untuk semua kandidat — jangan
  menolak sebagian kandidat karena akibat luar range sambil menerima
  yang lain dengan keadaan sama.
- **Tokoh baru di sepertiga akhir (review Code Sonnet, disepakati
  Skipper 2026-12-21):** peringatan beban penonton, bukan larangan.
  Sesudah ±60% durasi, tokoh baru hanya yang mutlak, dan diperkenalkan
  lewat tokoh/tempat yang sudah dikenal penonton. Angka 60% adalah
  diagnosis, bukan gerbang.

## Pohon produksi, judul, thumbnail (definisi Skipper, 2026-12-21)

Satu kebenaran definisi struktur episode Atlas Chronicle; skill lain
(map-timeline dll) merujuk ke sini, jangan menulis versi sendiri.

### Pohon produksi: Episode → Babak → Blok → Shot → Baris VO

- **Episode** = satu video utuh.
- **Babak** = pengelompokan rentang tahun di dalam episode (ep1: 4 babak
  1198–1203 / 1204–1206 / 1207–1211 / 1212–1215; ep2: 4 babak
  1251–1257 / 1258–1259 / 1260–1261 / 1262–1264). Babak adalah struktur
  naskah — ep1 **tanpa tulisan/kartu babak di layar**; ep2+ judul
  babak tampil menempel di selingan fullscreen jeda napas
  antar-babak/antar-blok bersama quote (koreksi Skipper 2026-12-21
  14:41 WIB, §Aturan still episode 2+), tetap bukan kartu babak
  tersendiri. Penanda penonton lain = header rail berisi judul
  babak (penanda sah di rail).
- **Blok** = satu arc/gerakan cerita, ±1–5 menit (ep1: 21 blok; ep2:
  24 blok). Blok dibuka selingan fullscreen (aturan still di bawah).
- **Shot** = satu tampilan peta/still, rata-rata ±10 detik (ep1: 347
  shot).
- **Baris VO** = satu baris narasi per shot; penanda [TAHUN: …] tampil
  di layar/rail, tidak dibaca VO.

### Definisi shot plan (mengikuti pohon produksi)

Shot plan adalah dokumen kontrak yang mewujudkan pohon di atas —
bukan daftar shot lepas. Strukturnya bersarang mengikuti pohon:
episode memuat babak, babak memuat blok, blok memuat shot, shot
memuat baris VO-nya. Plan yang shot-nya tidak bisa ditelusur naik ke
blok dan babak-nya = plan belum lengkap.

Tiap shot wajib membawa field berikut (nama field boleh mengikuti
skema engine episode itu, isinya tidak boleh hilang):

| Field | Isi |
|---|---|
| `episode` | Judul/range episode pemilik shot (tingkat atas plan) |
| `babak` | Babak pemilik shot beserta rentang tahunnya (mis. "BABAK II — 1204–1206"); boleh diwarisi dari blok induknya selama telusur naiknya eksplisit |
| `blok` | Nomor + nama blok pemilik shot |
| `kode` | Kode shot unik dalam episode (mis. B8-05) |
| `baris_vo` | Baris VO shot itu: teks terkunci + berkas/durasi/onset dari vo-manifest |
| `mode_peta` | Mode/level peta shot: world / region / tactical / war / micro (+ kanvas + alasan level) |
| `still` | `panel` / `selingan` (fullscreen) / `tidak ada`; still war wajib `aksi_cerita` (§Aturan still episode 2+, bullet Still war) — gerak rutin tanpa still |
| `visual_utama` | Ep2+ hibrida still/keymap: `peta` / `still` — visual dominan shot itu (panel besar/fullscreen still = `still`; peta bekerja/keymap orientasi = `peta`); dipakai diagnosis %layar per mode + peringatan >90 dtk tanpa peta (aturan hibrida di §Aturan still episode 2+) |
| `aksi_peta` + `alasan_peta_diam` | Ep2+ prinsip inti Skipper 14:45 WIB (peta kosong tanpa action tidak boleh lama): `aksi_peta` mencatat action shot itu menurut definisi Skipper 14:49 WIB ("tidak ada pindah lokasi, tidak ada aktivitas map animation dll"): pindah lokasi (pan/zoom/pindah arc bermakna) atau aktivitas animasi peta (pasukan/rute/panah bergerak, wilayah berubah warna, pin/tag muncul, kontak); kosong = jam peta diam berjalan; rentang `visual_utama=peta` tanpa `aksi_cerita`/`aksi_peta` dan tanpa still >3 dtk = warn `peta_diam`, >6 dtk wajib `alasan_peta_diam` tertulis atau ganti visual (vonis Skipper 14:47 WIB "Jangan 8s lebih singkat", condong 3 detik, disetujui Kowalski; §Aturan still episode 2+) |
| `inset_keymap` | Ep2+ wajib shot war/tactical/micro, inset micro = war (aturan Skipper 2026-12-21 15:20 WIB): deklarasi inset keymap region kecil di pojok (pojok + area zoom yang ditandai kotak/titik) agar penonton tahu lokasi; world/region tidak wajib; kosong di war/tactical/micro = ERROR preflight ep2+ `inset_keymap` (rumah aturan: map-timeline §"Inset keymap region di war/tactical") |
| `tahun_chip` | Tahun yang tampil di layar/rail shot itu ([TAHUN: …], tidak dibaca VO) |
| `teks_selingan` + `quote` + `sumber_quote` + `judul_babak` | Wajib ep2+ untuk selingan fullscreen pembuka blok (jeda napas antar-babak/antar-blok, termasuk blok pertama tiap babak): `teks_selingan` = penanda singkat ringkasan+transisi (ringkasan penuhnya baris naskah yang diucapkan VO di batas blok/babak, koreksi Skipper 14:42 WIB; tidak wajib teks layar penuh); `judul_babak` = judul babak yang tampil di selingan itu; `quote` = quote terverifikasi yang tampil, `sumber_quote` = sumber/atribusinya (wajib bila quote ada; alias lama `teks_selingan_sumber` tetap diterima gate). Tanpa quote layak: `quote` kosong + alasan tercatat di shot plan. Quote+judul babak inilah pembeda selingan jeda napas dari fullscreen/still lain (Skipper 2026-12-21 14:41 WIB; aturan jeda napas di §Aturan still episode 2+) |
| `jeda_napas_dtk` | Ep2+ di baris pembuka blok: durasi hening jeda napas, **terkunci 3 dtk** (Skipper memilih A klip uji 2 JN4 2026-12-22 13:28 WIB; takaran visual tanpa VO/BGM, konfirmasi saat VO/BGM ada; urutan pass B belum divonis); kosong/nol = peringatan preflight, menyimpang dari 3 dtk tanpa `alasan_jeda_napas` = ERROR ep2+ (aturan di §Aturan still episode 2+) |
| `year_dec` | Wajib bila shot flashback/flash-forward atau tahun petanya menyimpang dari snapshot blok: tahun desimal peta shot itu sendiri, tanpa mengarang presisi (titik tengah range bila range); gate `snapshot_pin` |

Field pohon/gate ep2+ di atas **ditegakkan preflight** (ERROR ep2+,
ep1 legacy warn) — bukan antrean lagi. Nama kode, definisi, dan letak
field gate ep2+ (shot_plan vs data-shot; `panel_*` sumber tunggal
data-shot) satu rumah di skill `atlas-chronicle-engine` §"Field gate
episode 2+"; skill ini tidak mendefinisikannya ulang. Keadaan skema/
scaffold per 2026-12-21 di `references/riwayat.md`.

### Aturan judul

- Pola: **"The World When <peristiwa penanda> Fell (<range tahun>)"**.
- Subjek episode = kondisi chaos beberapa tempat pada potongan waktu
  itu; peristiwa di judul hanya **penanda waktu, bukan pusat** yang
  semua arc mengorbit padanya. Chaos tidak harus sekian benua — beberapa
  tempat bergejolak bersamaan sudah memenuhi konsep.
- Range tahun = dari titik balik bertanggal pasti yang menanam
  sebab/retakan sampai resolusi arc tulang — bukan ±N tahun simetris
  dari tahun peristiwa judul. Ujung range diuji dari peristiwa tepi
  (audit kelengkapan arc di atas).
- Contoh terkunci: ep1 **"The World When Constantinople First Fell
  (1198–1215)"**; ep2 **"The World When Baghdad Fell (1251–1264)"**
  (diputuskan Skipper 2026-12-21; jangkar 1251 = Möngke naik takhta,
  bertanggal pasti).

### Aturan thumbnail

- **Tahun peristiwa besar dan dominan** di thumbnail (ep1: 1204 besar;
  ep2: 1258 besar), terbaca di ukuran kecil.
- [DIGANTIKAN flow border+map 2026-12-22 untuk gaya ini] Gambar kota/peristiwa terbakar sebagai fokus tunggal; satu fokus, tanpa teks kecil berdesakan.
- [DIGANTIKAN flow border+map 2026-12-22 untuk gaya ini] Selera Skipper 2026-12-21: font sans modern, proporsi teks tidak
  terlalu besar, tidak cheesy/kuno; logo channel modern flat. Judul
  video boleh lebih lengkap dari thumbnail: ep1 judul tetap
  "First Fell", thumbnail tanpa "First".
- Thumbnail dikunci per episode sebelum upload; vonis mata Skipper.
  Identitas thumbnail terkunci diverifikasi dari gambarnya, bukan
  dari nama file.
- **Border thumbnail terkunci = reference dan aset wajib episode baru
  (Skipper, 2026-12-22):** "Simpan contoh border ini. Nanti ketika
  regenerate thumbnail eps baru. Jadikan ini reference dan aset
  wajib." Aset: `~/workspace/produksi-1258/thumbnail-engine/aset-terkunci/border-thumbnail-terkunci-20261222.png`
  (RGBA 1280×720, tengah transparan; preview cream + checker dan
  README aturan di folder yang sama). Border floral offset −30,
  castle atas kecil, orang kiri bawah kecil, border atas ramping,
  shield power negara di bawah dipepetkan kiri tanpa shield kompas,
  font kiri bawah. Border digenerate baru mengikuti scale/model ini
  bila perlu — bukan image lama yang dihapus fill tengahnya, bukan
  digambar ulang kode (versi kode dibatalkan: "Kok bordernya beda??"),
  tidak diskala gepeng.
- **Flow engine thumbnail 2 source terkunci (Skipper, 2026-12-22):**
  (1) border + font = **layer atas**, apa adanya, teks tahun/kota
  diganti per episode; (2) still/map = **layer bawah** full-bleed
  1280×720, edge-nya dibatasi/ditutup border. Tidak ada masking
  kotak dan tidak brush/mask di atas gambar jadi. Map thumbnail
  dirender dari engine map khusus thumbnail (base map tanpa wash
  border colour, titik kota lain gold, kota peristiwa bulat merah kecil, cream grading).
  Shield power bawah = deretan shield negara-negara yang dibahas episode itu (ep1 enam: Bizantium, Latin, Venesia, Bulgaria, Rum, Georgia), dicek kebenarannya, bukan generik. Cek akhir 320×180 terbaca.
  Engine: `~/workspace/produksi-1258/thumbnail-engine/thumbnail_engine.py`.
- **Map thumbnail = salah satu syarat terkunci (Skipper, 2026-12-22):**
  "Simpan ini sebagai salah satu syarat untuk thumbnail. Simpan
  confignya juga dari base region map dari skala, colouring, font,
  simbol etc." Contoh terkunci + config lengkap + script render:
  `~/workspace/produksi-1258/thumbnail-engine/aset-terkunci/`
  (`map-thumbnail-syarat-zoom-out-bulat-kecil20-20261222.jpg`,
  `config-map-thumbnail-terkunci-20261222.json`,
  `render_map_thumbnail_terkunci.py`, README aturan map).
  Syaratnya: base region map engine zoom out ±1,4× view region
  2000 km, render 2560×1440 → 1280×720; **tanpa wash/border colour
  wilayah, tanpa shield di map**; cream paper 247,239,221 laut
  243,235,216 palette sage tint 0,16 relief 0,46 contour 500;
  tekstur dikeraskan contrast 1,08 saturation 1,10 unsharp
  2,2/85/1; font hanya kota peristiwa tegas Alegreya Bold, font
  lain samar tengah 122,104,80 alpha 168 (negara AlegreyaSC-Bold,
  kota Alegreya Italic — lebih samar ditolak); titik kota lain
  gold 201,141,32, kota peristiwa bulat merah kecil 178,34,28
  diameter 46px di 1280×720, bukan logo castle. Map dinilai tanpa
  border dulu, cek 320×180, vonis mata Skipper sebelum upload.
  Episode baru ganti pusat/label/kota peristiwa; style tidak diubah
  tanpa vonis Skipper.
- **Flow border+map disimpan sebagai engine (Skipper, 2026-12-22
  08:22 WIB):** "Oke. Simpan flow ini sebagai engine." Engine di
  `~/workspace/produksi-1258/thumbnail-engine/`: `thumbnail_engine.py`
  compose 2 source (source 1 border+font layer atas aset terkunci,
  source 2 still/map layer bawah full-bleed, alpha_composite, JPEG
  quality 95, tanpa masking kotak/brush/gepeng; source 1 bukan
  1280×720 ditolak), `README-engine-thumbnail.md` flow lengkap,
  `aset-terkunci/config-engine-thumbnail-terkunci-20261222.json`
  config border+map. Reproduksi contoh ep1
  (`--contoh-terkunci`) terverifikasi identik byte-per-byte dengan
  final border+map terkunci dan cek320-nya. Episode baru wajib border regenerate divonis Skipper (teks/shield menempel di PNG): `--top <border-baru> --bottom <still/map-baru> --out final.jpg --cek320 cek.jpg`; border ep1+bottom lain ditolak engine kecuali `--izinkan-border-ep1` (review Sonnet 2026-12-22). Engine juga tersimpan di repo `engines/thumbnail-engine/` beserta aset/config/result terkunci.
  Edit border gold jadi outline + fill cream **batal** (Skipper
  2026-12-22: "Gajadi. Pakai ini aja udah cukup bagus") — kandidat
  cream tidak dipakai, border terkunci floral emas yang berlaku.
  Aturan lama thumbnail gambar terbakar/font sans modern di atas
  digantikan flow border+map ini untuk thumbnail bergaya ini.

## Aturan still episode 2+ (keputusan Skipper 2026-12-21, konsultasi Opus)

Berlaku mulai episode 2. **Episode 1 apa adanya** — Skipper membatalkan
penambahan panel Blok 8/9/20 pada 2026-12-21 10:35 WIB ("udah lah, itu
malah membuat merender ulang semua"); jangan buka lagi, tidak ada render
ulang still episode 1.

- **Panel muncul terikat kata kunci VO**, bukan angka tetap menunggu
  ±2,4 dtk sesudah shot mulai: panel tiba saat benda/tempat/tokohnya
  disebut (**lag kata kunci** ≤1 dtk dari kata kunci VO; ep2+ ERROR
  bila `panel_start_dtk` menyimpang >1 dtk dari
  `panel_kata_kunci_dtk`).
- **Istilah "jeda" dibedakan empat:** (1) **lag kata kunci** = selisih
  panel tiba vs kata kunci VO disebut (≤1 dtk, di atas); (2) **jeda
  antar-panel** = selang tanpa panel still (>45 dtk peringatan, >90
  dtk wajib `alasan_jeda_still`); (3) **jeda VO** = jeda pra-VO/antar
  baris narasi (`jeda_pra_vo_dtk`) — urusan timing VO, bukan dosis
  still; (4) **jeda napas** = hening tanpa VO pada selingan fullscreen
  antarblok (aturan di bawah, field `jeda_napas_dtk`). Jangan memakai
  kata "jeda" tanpa kualifikasi ini.
  Keterlambatan 2,4 dtk adalah penyumbang besar rasa "still jarang".
- **Sinkron VO–subtitle–visual (diukur di file final ep1
  2026-12-21, pertanyaan Skipper 14:04 WIB):** subtitle burn-in dan
  transisi visual berubah tepat di awal shot (median 0 ms, ±1 frame
  33 ms, sampel 39 shot tersebar), sedangkan ucapan VO baru mulai
  **median +105 ms sesudahnya** (346 baris, p10 +55, p90 +165 ms) —
  subtitle/visual mendahului suara ±0,1 dtk, bukan suara yang telat.
  Sebabnya file VO membawa hening awal ±76–111 ms. Tidak ada drift:
  median sepertiga awal/tengah/akhir 120/110/80 ms. Koreksi ep2+:
  **pangkas hening awal file VO sampai onset ucapan 20–40 ms**
  (tahap persiapan VO, sebelum shot plan/render; jeda antarbaris
  0,4 dtk tidak berubah), subtitle cue tetap di awal shot, transisi
  shot tidak digeser. QC ep2+: ukur onset ucapan per baris terhadap
  awal shot; median di luar 0–60 ms = perbaiki di persiapan VO,
  bukan menggeser subtitle/visual. Yang terasa telat di ep1 adalah
  panel ±2,4 dtk (aturan lama), ditangani lag kata kunci di atas —
  target panel tiba ≤300 ms sesudah kata kunci disebut (usulan
  Kowalski, di dalam batas gate ≤1 dtk).
- **Subtitle A plakat perkamen font 24 TERKUNCI ep2+ (Skipper
  2026-12-22 21:17 "a ini bagus", 21:34 kecilkan ~30%, 21:35
  "Font buat 24"):** burn-in bawah-tengah dasar y=1029 (naik 3px 22:02) tanpa
  timeline, plakat parchment semi-opaque garis ganda sepia, teks
  tinta Alegreya 24 px/1080p rata tengah, maks 2 baris × 42
  karakter, box A total lebar +30% acuan 515×71 px. B klasik krem
  outline dan C tinta halo tidak dipilih; 40 px lama digantikan.
  Shot plan/data-shot tidak perlu mendeklarasikan gaya per shot;
  bila `subtitle_style` ditulis wajib
  `A-plakat-perkamen-bawah-tengah` (gate
  `subtitle_plakat`). Border/inset/legend/timeline dikunci 21:26.
  Rinci: map-timeline §Subtitle A.
- **Gate selang panel ≥6,0 dtk hanya legacy ep1/pilot, tidak berlaku ep2+**:
  panel ep2 boleh rapat mengikuti kata kunci VO; `rencana_cek.py panel6`
  hanya menegakkannya untuk ep1.
- **Ukuran panel:** episode 1 tetap 560×315. Episode 2+ panel
  **diperbesar dan diuji di contact sheet Baghdad pada 1080p:
  960×540 atau 1152×648** (hibrida still/keymap di bawah; panel
  560×315 hanya 8,5% layar 1080p sehingga terasa jarang) — ukuran
  final menunggu vonis mata Skipper di contact sheet, bukan dikunci
  di sini. Panel menyusut bertahap untuk menghindari subjek keras
  (STILL-HARD): lantai biasa 440×248 pada skala ep1 (diskalakan
  proporsional di 1080p), tetapi **di war panel boleh lebih kecil
  dari lantai biasa, sampai lebar 320 pada skala ep1** (tinggi
  proporsional 16:9), bila itu yang dibutuhkan agar subjek keras
  (pasukan/kontak/panah) tidak tertutup — **vonis Skipper 2026-12-21
  14:00 WIB, "gapap lebih kecil"**; bukan lantai mutlak. Larangan
  lama "lebih besar dari 560×315 ditolak" berlaku ep1 saja dan
  digantikan uji panel besar ep2+ ini; STILL-HARD tetap berlaku
  pada ukuran berapa pun. Posisi dinamis per shot, bukan
  bawah-kiri terkunci.
- **Fullscreen = selingan, bukan fase:** still fullscreen adalah
  selingan singkat 3–4 dtk di dalam shot, lalu kembali ke peta — bukan
  fase gambar penuh yang lama; hanya perpindahan antarblok + shot
  ≥12 dtk tanpa perpindahan pasukan/lokasi (hitungan ep1 di
  `references/riwayat.md`).
- **Panel still tampil di semua mode** (world/region/tactical/war/micro);
  syarat aksi cerita hanya berlaku di shot war (di bawah), di mode
  lain still mengikuti yang sedang diceritakan.
- **Selingan fullscreen** 3–4 dtk di dalam shot: perpindahan antarblok,
  shot statis ≥12 dtk tanpa perpindahan pasukan/lokasi, **dan sebagian
  shot war beraksi cerita sesudah kontak selesai, maks 3 dtk** (aksi
  cerita: bullet Still war di bawah). Ini melonggarkan aturan terkunci
  2026-12-18 atas vonis eksplisit Skipper 2026-12-21. Selingan tidak
  menutupi kontak yang sedang berlangsung, pasukan, atau panah.
- **Selingan jeda napas ep2+: quote + judul babak + ringkasan VO +
  hening (aturan Skipper 2026-12-21 11:07, 14:07, dan 14:41 WIB;
  koreksi 14:42 WIB).** Kata Skipper persis: "aku ingin ada aturan jeda
  napas. Jadi ketika full screen muncul. Kita ingin ada summary dari
  tiap block dan transisi ke blok selanjutnya. Jadi ada hening
  begitu"; "Beda full screen antar babak, antar blok dibandingkan
  dengan full screen atau still lain adalah adanya quote dan judul
  babak"; koreksi: "Ringkasan blok atau babak ini nanti di script dan
  boice overnya loh". Penjabaran Kowalski, satu aturan utuh:
  - **Tampilan pembeda.** Selingan fullscreen pembuka blok — termasuk
    blok pertama tiap babak — disertai tulisan singkat di layar (nama
    peristiwa + tahun, atau quote singkat mengenai peristiwa itu) dan
    dibedakan dari fullscreen/still lain oleh **quote terverifikasi +
    judul babak yang tampil**, menempel di selingan yang sama bersama
    summary+transisi — **bukan kartu babak tersendiri**/shot baru. Ini
    mengoreksi aturan lama "tanpa judul babak di layar" khusus selingan
    jeda napas ep2+: antar-babak judul babak yang masuk wajib tampil;
    antar-blok dalam babak yang sama quote + penanda blok/babak sesuai
    konteks (judul babak tetap boleh tampil sebagai penanda struktur).
    Still fullscreen lain (war aksi cerita, shot statis panjang)
    **tidak** memakai quote+judul babak, supaya penonton membaca
    bedanya sebagai penanda struktur. Quote tidak dikarang: sumber
    terverifikasi + atribusi penulis/sumber wajib, cek masa berlaku
    untuk quote maupun tulisannya; bila tidak ada quote layak, tampil
    summary+transisi (+ judul babak) saja dan alasan tanpa quote
    dicatat di shot plan. Tulisan tidak menutupi subjek utama still,
    terbaca di 1280×720, huruf Alegreya selaras layout v6.5, durasi
    tampil mengikuti selingan (3–4 dtk; war beraksi maks 3 dtk).
  - **Ringkasan diucapkan + hening.** Ringkasan blok/babak **ditulis
    di naskah dan diucapkan VO** sebagai baris naskah tersendiri di
    batas blok/babak (ringkasan singkat blok/babak yang baru selesai +
    jembatan ke blok berikutnya), bukan hanya teks selingan di layar;
    lalu **hening** singkat — narasi tidak menempel terus melintasi
    batas blok. Teks selingan tetap quote terverifikasi + judul babak;
    ringkasan tidak wajib jadi teks layar penuh, `teks_selingan` cukup
    penanda singkat summary+transisi bila perlu. Blok pertama
    episode/babak tidak punya blok sebelumnya: isinya jembatan masuk
    saja. BGM boleh mereda selama hening, tidak berhenti total kecuali
    memang dirancang begitu. **Urutan usulan Kowalski, belum dikunci
    Skipper:** ringkasan VO → hening singkat dengan quote+judul babak
    tampil → blok berikutnya (alternatif hening dulu baru ringkasan;
    vonis Skipper di tes Baghdad).     **Durasi TERKUNCI 2026-12-22:** hening jeda napas **3 dtk**
    di batas blok, di luar durasi shot narasi (Skipper 13:28 WIB
    memilih varian A klip uji 2 JN4 Blok 4→5; B hening 5 dtk
    ditolak). Klip uji tanpa VO/BGM: ini vonis takaran visual,
    dikonfirmasi lagi saat VO/BGM ada; urutan pass B (hening dulu
    vs ringkasan dulu) belum divonis. Penyimpangan dari 3 dtk
    wajib `alasan_jeda_napas` tertulis.
  - **Field + gate.** Di baris pembuka blok: `teks_selingan`, `quote`,
    `sumber_quote` (alias lama `teks_selingan_sumber` diterima),
    `judul_babak`, dan `jeda_napas_dtk` (durasi heningnya). Preflight
    ep2+ ERROR bila selingan pembuka/`teks_selingan`/sumber quote
    hilang dan quote tanpa sumber tetap ERROR; memperingatkan selingan
    jeda napas tanpa quote (tanpa alasan tercatat), tanpa
    `judul_babak`, atau batas blok tanpa jeda napas (field
    kosong/nol). Gate + renderer engine sudah ada (2026-12-21): engine
    menggambar teksnya selama selingan. Nama field gate ep2+ satu
    rumah di skill `atlas-chronicle-engine` §"Field gate episode 2+".
  - Episode 1 apa adanya tanpa aturan ini, tidak render ulang.
- **Vonis Skipper 2026-12-21 14:48 WIB — transisi bertumpuk:**
  "Aku juga ga terlalu suka transisi modelnya", klarifikasi:
  "Iya seperti bertumpuk". Yang tidak disukai adalah **ghost
  cross-fade dua gambar bertumpuk** terbaca bersamaan. Diagnosis
  episode 1 (terukur 2026-12-21): tiap transisi antarshot peta
  menjalankan tiga gerak sekaligus — crossfade blend peta lama→baru
  **1,6 dtk** (`Image.blend` smoother lt/1,6), pan kamera
  0–0,96 dtk, lalu zoom berjangkar 0,96–2,4 dtk; dua peta terbaca
  bersamaan ±0,7–0,9 dtk (strip frame B1-03: ungu Bizantium
  menumpuk di atas Prancis ±0,8 dtk). Antarblok hard cut bersih;
  panel fade 0,10 dtk, tag 0,07 dtk, selingan fullscreen fade
  0,3 dtk masuk/keluar — ketiganya bukan sumber tumpukan.
  **Sebagian TERKUNCI 2026-12-22:** transisi war→micro **cut
  bersih** (Skipper setuju rekomendasi A Case 5; fade 0,15 dtk
  varian D ditolak untuk sambungan itu); transisi
  **region 2000 → tactical 1000 dalam arc yang sama = satu
  gerak kamera zoom saja** tanpa blend/pan, 0,8 dtk, kota
  jangkar di titik layar sama (Skipper 13:07 WIB memilih
  varian C "Paling terakhir" klip uji 1 Blok 4 B4-02→B4-03;
  cut bersih dan fade 0,15 dtk ditolak untuk sambungan itu).
  Shot plan/data-shot shot tactical sesudah region wajib
  mendeklarasikan `transisi_dari_sebelumnya: "zoom-saja"`
  (gate preflight `transisi_region_tactical` ERROR ep2+).
  Kunci ini tidak diperluas ke perpindahan family/blok (L18)
  atau sambungan lain yang belum diuji. Sisanya **usulan
  Kowalski episode 2+, menunggu vonis Skipper:** hilangkan
  tumpukan — antarshot lain dalam arc yang sama **cut bersih**
  (0 dtk) atau fade ≤0,15 dtk (≤5 frame) tanpa dua
  peta terbaca bersamaan; kamera pan/zoom untuk pindah
  arc/area jauh satu gerak saja (pan ATAU zoom, bukan berurutan
  2,4 dtk), durasi usulan 0,8–1,2 dtk, dan selama gerak kamera
  peta yang tampil satu (crop kamera bergerak, bukan blend dua
  kanvas); selingan jeda napas tetap fade singkat usulan 0,2 dtk.
  Uji di contact sheet/klip tes Baghdad, vonis mata Skipper yang
  mengunci. Episode 1 apa adanya, tidak render ulang.
- **Vonis Skipper 2026-12-21 13:40 WIB — panel still kurang banyak:**
  "untuk still, ketika bukan full screen still, menurutku masih kurang
  banyak stillnya". Yang dinilai kurang adalah **panel still** (bukan
  selingan fullscreen): panel episode 1 terasa kurang banyak, jadi
  episode 2+ panel still harus **lebih banyak dari episode 1**
  (patokan audit panel ep1 di `references/riwayat.md`). Episode 1
  tetap apa adanya, tidak render ulang — vonis ini hanya menaikkan
  dosis panel episode 2+.
- **Ambang diagnosis, bukan gerbang angka (dinaikkan 2026-12-21
  sesudah vonis panel di atas):** angka berikut **usulan Kowalski,
  bukan aturan Skipper** — menunggu vonis mata Skipper di contact
  sheet episode 2 sebelum dianggap pas. Panel still muncul di
  mayoritas shot yang menyebut tempat/orang/benda konkret; target
  diagnosis **3,0–3,8 kemunculan panel/menit** per episode;
  **35–45% waktu layar panel+selingan** per episode (bukan panel
  saja; kenaikan rasa yang dituju terutama dari frekuensi panel dan
  lag kata kunci yang pendek, bukan dari %layar saja); per blok ≥20%
  kecuali blok ditandai `napas` dengan alasan (napas diletakkan
  sesudah puncak, bukan di puncaknya); jeda antar-panel **>45 dtk =
  peringatan** (usulan Kowalski), >90 dtk
  wajib field alasan di shot plan (`war-gerak-rutin`/`napas-sengaja`)
  — lint FAIL hanya bila field alasan kosong: **yang gagal
  adalah disiplin dokumentasinya (field alasan kosong), bukan
  angka >90 dtk itu sendiri** (angka usulan Kowalski, bukan
  gerbang taste/aturan terkunci Skipper); jarak antar-fullscreen
  ±45 dtk–5 menit. Diagnosis longgar: angka ini alat menilai rasa
  "panel jarang", bukan gerbang kaku dan bukan kuota yang memaksa
  panel ditambah demi angka.
  **Dua angka still, scope beda (didamaikan 2026-12-22, tanpa
  angka baru):** 35–45% di atas = waktu layar **panel+selingan**
  per episode (panel still + selingan fullscreen, diagnosis
  panel ep2+); 45–55% di bullet hibrida di bawah = rata-rata
  **still total** per episode dari target per mode
  (region/world/tactical/war, dihitung dari `visual_utama`,
  termasuk still-dominan/keymap). Keduanya [usulan uji]/target
  diagnosis, bukan gerbang FAIL. **Kesimpulan audit B
  (2026-12-22): angka per episode/per mode jangan dijadikan
  kuota per blok** — per blok ≥20% di atas pun diagnosis longgar
  dengan pengecualian `napas`, bukan kuota yang memaksa
  panel/still ditambah demi angka. Bila dua scope ini diukur
  pada shot plan nyata dan hasilnya bertabrakan, konfliknya
  dicatat terbuka untuk vonis mata Skipper, bukan didamaikan
  dengan angka karangan.
- **Hibrida still/keymap per mode (aturan baru, disetujui Skipper
  untuk dicoba 2026-12-21 14:40 WIB: "Oke. Bisa dicoba dimasukan
  ke aturan baru"; sumber konsultasi Opus
  `konsultasi-opus-still-keymap-20261221.md`):** bukan balik penuh.
  Prinsipnya: **peta tampil saat peta sedang bekerja, still saat
  cerita tentang manusia.** Peta bekerja = ada yang berubah di peta
  (batas/wash/panah/pasukan/zoom) atau VO menjawab "di mana";
  di luar itu layar milik still dan peta turun jadi **keymap**
  orientasi. Per mode (target diagnosis % waktu layar still,
  dihitung dari field `visual_utama` shot plan):
  - **Region still-dominan 55–70%**, peta jadi keymap: peta penuh
    hanya saat batas berubah, perpindahan arc, atau ada gerakan;
    segmen **hidup orang biasa 80–95% still**.
  - **World tetap peta-dominan, still 25–35%** (kilasan tak terkait
    boleh pola keymap: peta menunjuk lokasi sebentar, still
    bercerita).
  - **Tactical seimbang, still 35–45%** (peta wajib menjelaskan
    tata letak/gerakan; jeda pengepungan/hidup di balik tembok
    peluang still; ring encircled tetap terkunci).
  - **War jangan dibalik, still 20–30%** (panel mengikuti aksi,
    tidak menutupi pasukan/panah/kontak; aturan war terkunci utuh).
  - **Rata-rata episode still 45–55%** layar; panel diperbesar
    (uji 960×540 / 1152×648 di 1080p, bullet ukuran panel di atas)
    dan masuk dekat kata kunci VO (lag ≤1 dtk, target ≤300 ms).
  **Status angka:** target uji contact sheet Baghdad — usulan
  Opus/Kowalski yang disetujui Skipper **untuk dicoba**, bukan
  gerbang FAIL dan bukan kuota; vonis akhir mata Skipper di
  contact sheet sebelum dianggap pas. **Batas identitas (peringatan
  diagnosis, bukan FAIL):** still >±60% satu episode, atau
  **>90 dtk tanpa peta** (preflight ep2+ memperingatkan
  `tanpa_peta` dari rentang `visual_utama=still` berurutan;
  segmen orang biasa yang sengaja intim boleh melampauinya dengan
  alasan tercatat di shot plan) — di atas itu seri mulai terasa
  video still yang kebetulan punya peta dan pembeda CK3/EU4 rusak.
  Yang tidak boleh dibalik: aturan war, orientasi world pembuka
  episode/ringkasan blok, perubahan wilayah selalu di peta, wash
  dan zoom ekonomis. **Rail timeline di atas still fullscreen:
  BELUM diputuskan Skipper — terbuka**, jangan dikunci sepihak;
  uji contact sheet menampilkan kedua varian untuk vonisnya.
  **Ukuran keymap saat still-dominan juga terbuka:** seberapa
  kecil peta keymap orientasi di mode still-dominan (region
  55–70%) belum diputuskan/dikunci — angka % di atas target
  diagnosis uji, ukuran keymapnya menunggu vonis mata Skipper
  di contact sheet Baghdad.
  Episode 1 apa adanya, tidak render ulang untuk aturan ini.
- **Prinsip inti: peta kosong tanpa action tidak boleh lama
  (Skipper 2026-12-21 14:45 WIB):** kata Skipper persis: "Intinya.
  Aku tidak ingin peta kosong tanpa action terlalu lama".
  Penjabaran Kowalski: ini prinsip di balik panel still lebih
  banyak (13:40 WIB), hibrida still/keymap (14:40 WIB), dan jeda
  napas (14:07 WIB) — ketiganya alat, prinsipnya satu: **peta yang
  diam/kosong tanpa aksi visual tidak boleh bertahan lama di
  layar**. **Definisi action (Skipper 2026-12-21 14:49 WIB):**
  kata Skipper persis: "Jika tidak ada action itu maksudnya tidak
  ada pindah lokasi, tidak ada aktivitas map animation dll" —
  peta tanpa action = tidak ada pindah lokasi (pan/zoom/pindah arc
  bermakna), tidak ada aktivitas animasi peta (pasukan/rute/panah
  bergerak, wilayah berubah warna, pin/tag muncul, kontak), dan
  sejenisnya. Selama tidak ada itu, jam peta diam berjalan. Bila
  peta tidak sedang bekerja menurut definisi itu, visual beralih ke
  still manusia/tempat, atau peta diberi aksi bermakna; bukan peta
  diam menemani VO panjang. Ini mempertegas prinsip hibrida di
  atas ("peta tampil saat peta sedang bekerja"), bukan aturan
  terpisah yang menggantikannya. **Ambang pilihan Skipper**
  (2026-12-21 14:47 WIB: "Jangan 8s lebih singkat", condong 3
  detik; Kowalski menyetujui 3 detik) — tetap diagnosis/warn,
  bukan FAIL mutlak, vonis akhir contact sheet Baghdad: rentang
  peta tanpa aksi visual **>3 dtk diperingatkan**, **>6 dtk wajib
  alasan tertulis**
  (`alasan_peta_diam` di shot plan) **atau ganti visual** (still
  manusia/tempat, atau aksi peta bermakna dicatat di field
  `aksi_peta`). Preflight ep2+ memperingatkan `peta_diam` dari
  rentang shot `visual_utama=peta` berurutan tanpa
  `aksi_cerita`/`aksi_peta` dan tanpa still panel/selingan;
  alasan tercatat menurunkannya jadi info. Episode 1 apa adanya.
- **Inset keymap region di war/tactical (aturan Skipper
  2026-12-21 15:20 WIB):** kata Skipper persis: "Di war map.
  Pastikan ada region map key map. Kecil di pojokan agar orang
  tau lokasi dimana. Begitupun tactical map" — shot war dan
  tactical ep2+ wajib inset keymap region kecil di pojok
  (tactical terkunci kanan atas) dengan
  penanda area zoom, dideklarasikan field `inset_keymap` shot
  plan; world/region tidak wajib. Rumah aturan dan penjabaran
  Kowalski (posisi konsisten, tidak menutupi subjek/pasukan/
  kontak, terbaca 1080p, ukuran uji contact sheet) di
  map-timeline §"Inset keymap region di war/tactical"; skill
  ini tidak menyalinnya. Episode 1 apa adanya.
- **Region 2000 + tactical 1000 terkunci** (Skipper
  2026-12-21 22:13 "Kunci", analisa label negara/vassal
  22:14): shot region ep2+ lebar kamera 2000 km, tactical
  1000 km lintang pusat; di luar toleransi 5% wajib
  `alasan_zoom` tertulis. Banner pasukan hanya region/tactical (vonis 2026-12-23 09:26, menggantikan tactical/war; war/micro/world tanpa banner), camp/event kecil hanya tactical/war, kota region
  tersebar semua wilayah frame, kota tactical penuh semua
  screen, inset tactical pojok kanan atas dideklarasikan
  di `inset_keymap`. Label negara/vassal anchor di
  poligon sendiri, hierarki negara aktif > vassal aktif >
  negara tetangga > vassal tetangga, maks 3 region / 2
  tactical; label geografis bukan label negara. Rumah
  aturan map-timeline §"Visual region map TERKUNCI
  FINAL"; skill ini tidak menyalinnya.
- **Gaya peta ep2+ terkunci varian B "Aquilan" (vonis Skipper
  2026-12-21 15:28 WIB, "Better no 2 sih"; border dikunci
  17:15 WIB "Oke kunci"):** parchment tua,
  border wilayah gradasi rembes lebar ±16 px skala uji + fill
  tengah +0,15 di region/tactical (Skipper 2026-12-21 18:55
  "Lalu, untuk fill colour wash nya. Dinaikan lagi", 18:59
  "No 3"), celah antarwilayah ditutup
  pembagian wilayah terdekat GAP B (vonis 17:33 WIB "Variasi
  no 3"; bukan wash penuh ep1, bukan
  outline tebal berpendar, bukan outline mentah; war tidak
  terpengaruh, world tidak diubah), label huruf
  renggang mengikuti wilayah, ikon kota kecil, kompas, laut
  pale blue-grey light 242,247,248 (bukan parchment/cream;
  catatan laut parchment dan pohon arsir sepia lama basi/
  digantikan), gunung single rapat volume 0,85x outline -20%
  layer atas wash, region tanpa pohon; wilayah yang
  sedang dibahas ditegaskan sesaat (syarat Kowalski) agar
  terbaca layar kecil. Rumah aturan, acuan contact sheet panel
  B, dan referensi Skipper di map-timeline §"Gaya peta terkunci
  episode 2+"; skill ini tidak menyalinnya. Episode 1 apa
  adanya.
- **Visual region map paket lama — DIGANTIKAN kunci region 2000 + tactical 1000 di atas** (vonis Skipper
  2026-12-21 19:35 WIB, "Oke kunci visual ini untuk region
  map", dikunci lagi 20:00 WIB, dikunci ulang 20:02-20:11
  WIB):** paket region ep2+ utuh (gradasi lebar + fill
  +0,15 + celah varian 3, tekstur B++, **data gunung tetap,
  glyph tidak ditampilkan di region maupun tactical, muncul di war**,
  **sungai region redup 0,62**, laut blue light,
  hierarki label 0,75x, banner 0,52x, kota utama 1,55x,
  event 1,80x, kota kecil 2,10x, shield atas nama negara
  naik **dihitung titik tertinggi busur label jarak
  konstan**, **peristiwa kota penting sama cincin kastil
  tanpa titik kedua + gate warn >5 km**, **event kota
  penting nomor 3 terkunci 20:20: nama kota warna font
  event + tahun kecil sejajar, satu label, tidak double**,
  font negara
  1,40x, font kota besar 1,67x/kota
  kecil 1,65x/pasukan 1,30x/laut 1,25x/sungai 1,25x,
  tambah kota kepadatan nomor 2, sungai utuh >=120 km
  busur semua wilayah format "Nama R.") adalah acuan
  final tiga panel France + Konstantinopel + Mesopotamia;
  rumah aturan dan acuan gambar + daftar basi digantikan
  `review-image/region-tactical-ep2-terkunci-20261221/README.md` di
  map-timeline §"Visual region map TERKUNCI FINAL"; skill
  ini tidak menyalinnya. Angka riwayat yang bertentangan
  (fill +0,06, banner 0,65x final, shield castle, laut
  parchment/cream, sungai ambang derajat, glyph gunung
  tampil di region + sungai region terang, shield tanpa
  kompensasi busur, Baghdad dua titik, label dobel
  Baghdad hitam + Baghdad 1258 merah) basi, jangan
  tampilkan sebagai terkunci. **Tactical lama = region map zoom lebih dekat + gunung muncul — DIGANTIKAN:** tactical 1000 terkunci, pohon+gunung tidak ditampilkan region/tactical (data tetap, muncul war; micro base generatif terkunci 20:25), banner hanya region/tactical (vonis 2026-12-23; war/micro tanpa banner, unit micro terkunci 13:45), inset kanan atas. War/world belum
  dikunci visual ini. Episode 1 apa adanya.
- **Variasi tempat/peristiwa:** still dinilai dari variasi, bukan hanya
  jumlah. Jangan mengulang kota yang sama beruntun (pelajaran Blok 18:
  5 panel Samarkand terasa miskin still walau 10/19 shot berpanel).
  Ganti sebagian panel tempat berulang dengan tempat/peristiwa lain
  dalam arc yang sama.
- **Still war (aturan Skipper 2026-12-17; rumah tunggal di sini):**
  still BOLEH tampil selama war map dan berganti mengikuti aksi,
  tetapi hanya untuk aksi cerita yang membuat cerita tergambarkan,
  dicatat field `aksi_cerita` di shot plan (enum: tembok-jebol,
  kota-jatuh, pemimpin-tewas-tertangkap, pasukan-kabur,
  perjanjian-menyerah). Gerak rutin (berbaris, mendekat, pindah
  posisi, mengejar) tanpa still — cukup panah dan blok pasukan di
  peta. Still tidak boleh menutupi pasukan, panah, dan titik kontak;
  slot still menghindari ketiganya. Aturan lama "tidak ada still di
  war map sebelum kontak" DIHAPUS.

## Arsitektur napas dan blok episode 2+ (saran Opus, dicatat 2026-12-21 atas perintah Skipper)

**Provenance dan status:** butir 2 dari tiga perbaikan rasa terbesar
review rasa Opus atas episode 1 (2026-12-21, §9 laporan
`review-rasa-opus-1204-20261221.md`). Dicatat **atas perintah Skipper
2026-12-21 14:32 WIB** supaya dipakai menyusun episode 2, tetapi ini
**saran Opus, bukan aturan Skipper** — patokan diagnosis arsitektur
blok, bukan gerbang kaku; penyimpangan beralasan cerita dicatat di
kerangka/shot plan. Yang **sudah aturan Skipper sendiri** di wilayah
ini dan tidak diubah bagian ini: panel still terikat kata kunci VO,
selingan fullscreen + tulisan singkat/quote, dan **jeda napas
antarblok** (hening + summary blok sebelumnya + jembatan blok
berikutnya, field `jeda_napas_dtk`) — semuanya satu rumah di
§"Aturan still episode 2+" di atas; bagian ini tidak mendefinisikannya
ulang, hanya menata **di mana** napas dan blok berat diletakkan.
Sisi naskahnya (disiplin nama, larangan cerita ulang, bunyi pembuka
blok, hook/akhir) satu rumah di script-forge
`references/atlas-chronicles.md` §G — skill ini hanya menunjuk ke
sana. **Episode 1 apa adanya**, tidak render ulang karena bagian ini.

- **Napas menempel ke babak:** jeda napas antarblok (aturan Skipper
  di atas) diprioritaskan dan dibuat paling terasa pada **tiap
  pergantian babak** — di episode 1 jeda antarblok ±0–3 dtk terasa
  berlari dan pergantian babak tidak terasa momen. Bentuk saran
  Opus: selingan fullscreen pembuka blok pertama babak baru memuat
  **summary keadaan peta dunia** (dunia sampai di mana sesudah babak
  sebelumnya) + hening, lalu jembatan masuk blok berikutnya. Ini
  tetap menempel pada selingan pembuka blok yang sudah ada —
  **bukan kartu babak tersendiri**; judul babak tampil di selingan
  jeda napas itu bersama quote (aturan pembeda Skipper 2026-12-21
  14:41 WIB, §Aturan still episode 2+); isinya masuk
  `teks_selingan` + `quote`/`sumber_quote` + `judul_babak` +
  `jeda_napas_dtk` blok pertama babak itu.
- **Blok terberat jangan di menit 50+:** blok terpanjang/terpadat
  (paling banyak nama, silsilah, atau rencana) tidak diletakkan di
  sepertiga akhir episode (kasus Blok 20 ep1 di
  `references/riwayat.md`). Di kerangka, urutan blok diuji terhadap kurva
  beban: beban nama/abstraksi menurun memasuki epilog, bukan
  memuncak. Bila kronologi memaksa blok berat di akhir, alasannya
  dicatat dan bebannya dipecah/diringankan (disiplin nama
  script-forge §G1), bukan dibiarkan.
- **Pembuka blok = hook adegan:** tiap blok dibuka selingan
  fullscreen jeda napas (aturan Skipper) dan kalimat pertama VO
  berbentuk adegan/taruhan, bukan formula "Now we move to…" —
  bunyi kalimatnya satu rumah di script-forge §G2; tugas shot plan
  di sini memastikan urutan visualnya: selingan + hening dulu
  (summary/jembatan), baru VO adegan blok baru, tidak menempel
  melintasi batas blok.

## Aturan hidup dari map-collage-events (diangkat 2026-12-21 sebelum arsip)

- **Kartu basi dikosongkan di shot montase/putar** (Skipper 2026-12-11): kartu fakta yang tetap tampil melintasi konteks baru terbaca sebagai fakta usang; kosongkan/sembunyikan selama shot montase/putar.
- **SFX cue identik digabung**: dua cue berkas sama dengan onset <3 frame (0,1 dtk @30fps) digabung satu cue onset paling awal, gain tidak dijumlah; pilihan SFX final lewat pencipta-bgm-sfx (lisensi+ledger).

## Editing taste [usulan uji] + war/micro (2026-12-22)

- **Status editing taste: [usulan uji], BUKAN aturan** (vonis
  Skipper 2026-12-22: "Jangan jadi aturan dulu"). Sebagai bahan
  uji, tiap beat/cut war/micro dijawab di shot plan: apa yang
  rusak bila cut ini dibuang, dua sisi cut, jangkar bentuk utama
  di titik layar yang sama antar-skala, arah flank menyambung.
  Tahapan draft→assembly→render→signoff di repo terpisah
  `beegnyc-editing-taste` adalah kerangka uji, bukan gerbang;
  contoh timeline baru draft, jangan klaim assembly/render
  sebelum file render + VO/BGM + QC ada.
- **Micro level resmi kelima ep2+** (**20 km**, Skipper 2026-12-23 10:33 "Micro ganti 20 km" + blok pasukan skala 0,70 10:34; menggantikan 10 km 2026-12-22 20:32 dan 60 km; **sungai gaya Cannae
  lebar pale blue-grey berlapis tepi arsir khusus micro map
  saja**, region/tactical/war/world tidak berubah; deklarasi
  config `sungai_micro_terkunci`/`landscape.sungai_micro`
  cannae-*, gate `zoom_micro` + `sungai_micro`; engine
  mengenal `level: micro`). **Base micro TERKUNCI map
  generatif 20:25 WIB** — Skipper: "Oke kunci. Sekarang
  aturan untuk micro map adalah map generatif dengan style
  begitu": generatif hanya terrain/landscape base kosong gaya
  Cannae sepia beracuan base map kita/map lain/source lain di
  titik+saat kejadian, representatif tidak presisi, terrain
  penentu event dijaga, rumput hatch halus, pohon massa wash
  lembut bukan arsir; moving object code bulat kecil warna
  wash (bukan massa wash/solid), logo outline, leader shield
  solid, panah gradasi A, label/inset/kompas code. Khusus
  micro. Shot plan micro wajib mendeklarasikan
  `base_micro_style: generatif-*` +
  `moving_objects: code-bulat-kecil-warna-wash`, gate
  `base_micro`.
  War 350 TERKUNCI generatif gaya micro Skipper 2026-12-22
  20:32 "Oke kunci untuk war map ini": shot war deklarasi
  `base_war_style: generatif-*` + `moving_objects:
  code-bulat-kecil-warna-wash` + furniture kompas/inset
  parchment sepia bukan putih, inset war = tactical map
  asli; gate `base_war`.
  **Unit micro TERKUNCI 13:45** ("Oke nice. Lock unit"):
  blok titik kecil memanjang atas-bawah tegak lurus kamera
  0°, kerapatan sama, satu logo jenis unit OUTLINE pojok kanan atas
  (infanteri tanpa logo; revisi 13:47), leader tanpa banner — shield
  emblem power SOLID bukan outline di posisi logo unit menggantikan logo unit,
  satu leader per pihak; view selalu kiri vs kanan, map
  dirotasi, utara menyesuaikan. Shot plan micro wajib
  mengikuti unit ini; gate `unit_micro`. Vonis final logo
  outline Skipper 2026-12-22 13:49 "Oke kunci". **Panah
  micro TERKUNCI gradasi A alpha 13:50** ("Kunci"): ekor
  transparan → kepala pekat, lima tipe serang/flank/mundur
  putus-putus/rout berongga terbalik/tembakan titik (detail
  map-timeline); shot plan micro yang memakai panah wajib
  mendeklarasikan `arrow_tipe` + `arrow_style:
  "gradasi-alpha-A"` di data-shot, gate `panah_micro`.
  Target
  still hibrida micro belum ada angkanya — jangan salin angka
  war diam-diam, tandai terbuka di shot plan.
- War detail menentukan still: bila micro war menjelaskan taktik,
  still pertempuran berkurang dan menunjukkan akibat/sisi manusia,
  bukan mengulang gerak pasukan. Shot plan war wajib menandai
  detail [BELUM VERIFIED]/schematic; narasi Baghdad boleh
  di-twist mengikuti visual hanya sesudah style terkunci dan
  perubahan kata spesifik tetap vonis Skipper.
- Thumbnail: engine repo `engines/thumbnail-engine/` adalah rumah
  kanonik (border+font layer atas, still/map layer bawah, guard
  border ep1, cek 320×180). Path lokal produksi-1258 di aturan
  thumbnail atas adalah asal aset, bukan acuan produksi baru.
  Thumbnail episode 1 border+map sudah live 2026-12-22, jangan
  ganti tanpa perintah Skipper.

- Frame furniture TERKUNCI ep2+ (Skipper 2026-12-22 21:26 "Oke lock" inset 272): border A sobekan plat buku ikut tersobek fill luar putih outline gradasi lembut 8/5px semua level, inset pojok kanan atas 272x154 jarak 32px tepi dalam border parent asli, legend B ringkas kontekstual di bawah inset 20px lebar/border/parchment persis inset, timeline bar TIDAK ADA (dihapus 21:19), subtitle A font24 box A 515x71 dasar y=1029 (naik 3px 22:02), world B parchment olive TANPA legend TERKUNCI 21:33/21:34 (legend level lain tetap, region A parchment penuh wash dosis +1 gradasi (koreksi 2026-12-23 11:09, menggantikan HARD H3) legend region tetap, tactical coloring tidak diubah); config style.frame_furniture_terkunci + style.world_parchment_terkunci + style.region_parchment_terkunci, renderer mapstyle/frame_furniture.py + mapstyle/world_parchment.py + mapstyle/region_parchment.py, gate frame_furniture + world_parchment + region_parchment ERROR ep2+; integrasi border/world render produksi belum selesai, label/wash world ep2 digambar ulang data 1258.

## Shield negara, river curve, border legend plakat subtitle, kota tanpa ring — TERKUNCI 2026-12-22 21:52 WIB, floral DIBATALKAN 22:07, legend sama box subtitle 22:08/22:10 WIB

Skipper: "Buat aturan shield negara juga. Riset dengan sungguh sungguh. Jangan sampai salah" + Abbasid shield "+" padahal Muslim + keterangan shield tidak perlu di legend + river bukan poligon tajam tapi curve + border legend dan inset floral (DIBATALKAN 22:07; legend kemudian sama seperti box subtitle 22:08/22:10, inset region=world border sama 22:24) + ring kota penting dihapus.

- Bentuk shield = token UI peta, bukan klaim coat of arms historis. Charge/emblem hanya bila terverifikasi untuk entitas+tanggal itu, sumber tercatat di registry `SHIELD_NEGARA` (label_hierarki); ragu/tidak ada bukti = shield polos warna dinasti terdokumentasi atau warna wash pihak.
- Salib bukan default (bug lama draw_shield_kecil selalu salib); salib hanya kekuasaan Kristen yang salibnya teratestasi spesifik. Bulan sabit bukan penanda Muslim generik abad 12–13. Elang Saladin/Zengid tidak terkonfirmasi sumber sejarah, jangan digambar. Teks syahadat bukan glyph shield kecil.
- Contoh terkunci: Abbasid hitam polos (warna dinasti/banner), Mongol putih polos (tamga Hulagu teratestasi koin tetapi bentuk belum diverifikasi dari gambar koin — jangan dikarang), Mosul polos warna wash (1257 di bawah Badr al-Din Lu'lu' 1234–1259 bukan Zengid; emblem tidak terverifikasi). Entitas+tanggal dicek sebelum emblem.
- Ukuran shield TIDAK berubah oleh aturan emblem ini (koreksi Skipper 2026-12-22 21:59 sesudah frame contoh sempat membesarkannya): w/h caller lama dipertahankan (frame region 2000 contoh 50×61 px/1080p), tanpa garis dalam baru; yang berubah hanya field/charge terverifikasi.
- Legend tanpa entri Shield; ikon event city cakram kastel tanpa ring; ikon river kurva mulus.
- River semua level curve mulus (Chaikin pada centerline sumber di landscape), bukan poligon/garis patah tajam; jalur tidak dipindah dari data sumber.
- Border legend: SAMA SEPERTI BOX SUBTITLE (Skipper 2026-12-22 22:08 "Buat bordernya mirip subtitle border", 22:10 "sama seperti box subtitle?") — plakat perkamen sudut membulat radius 8, garis luar sepia (116,84,50) 2px, garis dalam inset 4px radius 6 alpha 140, gradasi krem (250,242,222)->(232,214,178), bayangan lembut; bukan floral (dibatalkan 22:07), bukan polos persegi tajam. Lebar legend tetap persis inset 272 (pengecualian region 304, Skipper 22:31). Inset SAMA plakat subtitle juga (Skipper 2026-12-22 22:24 "Di map region berikan inset map world. Bordernya sama dengan border legend dan subtitle"): region inset parent=world pojok kanan atas 272x154 jarak 32px tepi dalam border, isi world B parchment olive + kotak merah wilayah region + tab WORLD, legend region tepat di bawah inset jarak 20px lebar tetap 272px persis inset kedua tepi sejajar, tinggi 100->112px ke bawah (Skipper 22:31 "lebarkan sedikit agar bagian bawah tidak terlalu nempel logo-logo", dikoreksi 22:34 "Ke bawahnya. Bukan sampingnya"; title32/baris30 padding bawah lebih lega; stack tidak menutup shield/label di bawahnya); border inset tactical/war/micro disamakan plakat subtitle (satu bahasa furniture legend/subtitle/inset), parent tactical=region, war=tactical asli, micro=war; config style.region_inset_world_terkunci + inset_border_pattern plakat-subtitle-radius8-garis-ganda-sepia, gate region_inset_world ERROR ep2+, renderer frame_furniture draw_inset_panel/INSET_PARENT; acuan region2000-inset-world-legend-tinggi112-20261222.png.
- Kota penting logo kastel cakram merah saja; ring dihapus seluruhnya.
- Gate `shield_river_floral` ERROR ep2+; config `style.shield_river_plakat_terkunci` 24 blok + episode yaml.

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

## Judul atas region: babak + arc + nama blok — TERKUNCI 2026-12-22 22:41 WIB

Skipper: "di bagian atas region map ada babak, arc dan block name. Jadi misal babak 2 arc baghdad block diserang. Jadi judul atasnya Act 2. Baghdad: the fall of baghdad. Misalnya gitu. Aturan namanya di lock gitu ya".

- **Aturan nama persis: `Act {babak}. {Arc}: {Nama blok}`.** Contoh terkunci: **Act 2. Baghdad: The Fall of Baghdad**.
- Babak = nomor babak **angka Arab** (bukan Romawi naskah). Arc = benang/keluarga cerita blok itu. Nama blok = gerakan/peristiwa spesifik blok itu.
- Di judul atas **tanpa nomor blok, tanpa rentang tahun, tanpa judul babak puitis**; judul babak + quote tetap milik selingan jeda napas. Kapitalisasi nama tampil apa adanya dari data — jangan title-case otomatis (nama orang/tempat bisa rusak).
- Posisi/bentuk: plakat atas-kiri region map x88 y36 tinggi 64 px/1080p, lebar mengikuti teks + padding 32 px tiap sisi, tepi kanan maks x1528 (sebelum inset world x1560), font AlegreyaSC-Bold 34 px/1080p menyusut hanya sampai 24 px; nama lebih panjang dipendekkan di data, bukan font dikecilkan lagi. Plakat sama bahasa box subtitle/legend/inset (perkamen radius 8, garis ganda sepia, gradasi krem, bayangan lembut). Zona judul adalah keep-out label kota/negara/sungai.
- Scope vonis ini **region map ep2+ saja**; world/tactical/war/micro/still tidak diubah tanpa vonis Skipper. Episode 1 apa adanya. Ini menggantikan aturan lama "nama babak tidak tampil di frame peta biasa" khusus judul atas region.
- Renderer `mapstyle/frame_furniture.py` `judul_atas_region()`/`draw_judul_atas_region()`; config `style.judul_atas_region_terkunci` model `act-arc-blok-plakat-atas-kiri` format `Act {babak}. {arc}: {blok}` di 24 blok + episode yaml; deklarasi data-shot `judul_atas {babak, arc, blok, teks}` dengan teks persis format; gate `judul_atas_region` ERROR ep2+.
- Acuan visual: `~/workspace/your_files/region2000-judul-atas-act2-baghdad-20261222.png` (inset world + legend 272×112 utuh, Edessa tidak tertutup).
- Di shot plan/data-shot tiap blok yang punya shot region, isi `judul_atas {babak, arc, blok, teks}` sekali per blok (contoh Blok 4: babak 2, arc Baghdad, blok The Fall of Baghdad). Nama arc/blok adalah nama tampil Inggris untuk penonton, bukan judul kerja naskah Indonesia dan bukan kata VO terkunci; mengganti nama tampil tidak mengubah naskah, tapi nama yang sudah ditunjukkan ke Skipper tidak diganti diam-diam.

## Tiga perubahan judul atas + font legend/inset — TERKUNCI 2026-12-22 22:49–22:53 WIB

Skipper: "Tambahkan tahun fall of baghdad (1293)" (22:49) + border judul style referensi plat buku ornamental lalu letakkan di center (22:51) + "font dari legend dan inset samakan dengan font subtitle. Tapi sizenya sesuaikan. Jadi 3 perubahan ini lakukan" (22:53). Menggantikan posisi/bentuk judul atas 22:41 (atas-kiri plakat polos tanpa tahun); aturan babak+arc+blok tetap.

- **Format nama baru: `Act {babak}. {Arc}: {Nama blok} ({tahun})`.** Contoh: **Act 2. Baghdad: The Fall of Baghdad (1258)**. Tahun = tahun peristiwa blok itu dari data, tanggal ditulis jujur — perintah menyebut 1293, tetapi Baghdad jatuh 1258, jadi contoh/data Baghdad memakai 1258; tahun tinggal diganti dari data untuk blok lain. Tanpa nomor blok/rentang tahun/judul babak puitis; kapitalisasi apa adanya.
- **Border judul divider acanthus referensi Skipper 23:02 ("Pakai ini saja"), di CENTER atas:** ornamen simetris sepia-emas di **atas teks seperti semula**, bagian **bawah hanya garis lurus divider** (ornamen/cermin bawah dihapus, perintah Skipper 23:06 "Bagian bawah sisakan garis aja. Bagian atas seperti itu"), **tanpa border samping dan tanpa panel persegi** (panel scroll sudut 22:51 dan opsi pita tidak dipakai). Aset ornamen digenerate **sekali** sebagai karya original (`mapstyle/assets/divider-acanthus-sepia.png`, bukan salinan gambar referensi), teks + posisi dirakit **code di engine** (`draw_divider_title_panel`) supaya berulang persis tiap blok. Pusat x960/1080p, y8, tinggi 102 px, lebar teks + padding 90 px tiap sisi, tepi kanan maks x1528 sebelum inset world, font AlegreyaSC-Bold 34 px menyusut min 24 px, halo krem lembut hanya di belakang baris teks. Zona judul center adalah keep-out label peta produksi (label digeser, bukan judul digeser dari center). Acuan judul saja: `border-judul-divider-atas-garis-bawah-20261222.png`.
- **Font legend + inset SAMA Alegreya seperti subtitle, size disesuaikan:** subtitle Alegreya Regular 24 px (tidak berubah), legend judul Alegreya Bold 19 px, legend label Alegreya Medium 18 px, tab inset Alegreya Bold 15 px. Bukan Alegreya Sans lagi, bukan 24 px semua. Renderer `frame_furniture.furniture_font()` + konstanta `LEGEND_TITLE_FONT_PX=19`/`LEGEND_LABEL_FONT_PX=18`/`INSET_TAB_FONT_PX=15`.
- Scope region ep2+ untuk judul; font legend/inset berlaku furniture ep2+. Episode 1 apa adanya.
- Renderer `mapstyle/frame_furniture.py` `judul_atas_region(babak, arc, blok, tahun)`/`draw_judul_atas_region()`; config `style.judul_atas_region_terkunci` model `act-arc-blok-tahun-divider-acanthus-atas-garis-bawah-center` + `style.font_legend_inset_terkunci` model `alegreya-sama-subtitle-size-disesuaikan` di 24 blok + episode yaml; deklarasi data-shot `judul_atas {babak, arc, blok, tahun, teks}`; gate `judul_atas_region` + `font_legend_inset` ERROR ep2+.
- Acuan visual: `~/workspace/your_files/region2000-judul-center-ornamental-tahun-font-alegreya-20261222.png` + contact sheet sebelum–sesudah/zoom-nya.

## Lima level map terkunci — tactical apply region (Skipper 2026-12-22 23:09)

Region map dikunci; tactical apply semua paket region; world/region/tactical/war/micro satu bahasa furniture: border sobekan plat buku A, judul divider center `Act {babak}. {arc}: {blok} ({tahun})`, subtitle A Alegreya 24 y1029, inset parent asli 272x154 kanan atas, legend 272 di bawah inset font Alegreya tanpa Shield, tanpa timeline. World B olive tanpa legend/inset; region 2000 A parchment wash dosis +1 gradasi inset WORLD legend 272x112; tactical 1000 parchment/wash/judul/inset REGION/legend/font/subtitle/shield polos/tanpa ring sama region; war 350 generatif inset TACTICAL; micro 20 km generatif inset WAR, blok pasukan skala 0,70 (terkunci 2026-12-23 10:33/10:34, menggantikan 10 km). Config `style.lima_level_terkunci`, gate `lima_level` ERROR ep2+, acuan contact-sheet-lima-level-terkunci-20261222.png. Integrasi renderer produksi generatif/dot-block/border/inset asli belum selesai — jangan klaim beres.

## Regrading warna map acuan war/micro (Skipper 2026-12-22 23:19)

Skipper membalas contact sheet lima level terkunci: "Regrading warna mapnya. Acuannya adalah war map dan micro map". War 350 + micro adalah ACUAN warna (saat itu micro 10 km; zoom micro kini 20 km 2026-12-23 10:33, acuan warna tidak berubah) dan tidak digrade ulang. World/region/tactical digrade ke keluarga tan-sepia hangat war/micro: kanal B turun kuat, G turun sedang, saturasi + kontras naik lembut (parameter terkunci gain R 0,985 G 0,94 B 0,855, biru-dominan B 0,93, sat boost 0,18, kontras 1,06 pivot 0,65). Hue pembeda wash politik dipertahankan di dalam keluarga sepia (teal Abbasid tetap hijau-dominan, pink Zengid tetap merah-dominan, olive world tetap terbedakan); sungai/teal biru-dominan dilindungi sebagian; tinta label + titik merah kota tetap terbaca; plakat subtitle/legend/border+tab inset dilindungi tidak ikut digrade kasar; luar plat putih tetap. Isi inset parent ikut digrade (inset world di region, region di tactical, tactical di war; inset war di micro sudah acuan). Hanya dimensi WARNA MAP yang berubah — zoom, inset parent, legend, subtitle, shield polos terverifikasi, river curve, kota penting tanpa ring, sea presisi, border sobekan plat buku semua tetap terkunci seperti sebelumnya. Renderer `mapstyle/regrading_war_micro.py` (`grade_map_image`/`grade_frame`), config `style.regrading_war_micro_terkunci` model `regrading-acuan-war-micro-tan-sepia` acuan [war, micro] level_digrade [world, region, tactical] di 24 blok + episode yaml, gate `regrading_war_micro` ERROR ep2+ menolak deklarasi tanpa regrading/model lama. Acuan contact-sheet-lima-level-regrading-20261222.png + contact-sheet-sebelum-sesudah-regrading-20261222.png. Integrasi render produksi block_engine masih layout ep1 — fungsi grade + gate tersedia, jangan klaim jalur render produksi sudah memakai grade ini. Label ZENGID di Mosul masih salah entitas 1257 (Lu'lu'), tercatat produksi, bukan beres oleh regrading ini.
## Sea region = warna sungai war (Skipper 2026-12-22 23:24)

Skipper membalas contact sheet lima level regrading: "Bagian sea di region samakan warnanya dengan sungai di war map". Sea di region (Mediterania, Persian Gulf, strip Dead Sea) = (212,197,164) abu-tan pucat, median ribbon sungai Tigris frame war350 terkunci regrading (band x765-815 y120-380), menggantikan krem terang lama ~(240,220,178). Recolor diskalakan rasio luminansi piksel terhadap median sea supaya tekstur/kontur sea tetap; label sea biru (PERSIAN GULF), garis pantai/kontur gelap, wash pink pesisir, furniture/border/subtitle/legend/inset tidak berubah; inset world tidak diubah (perintah hanya sea region). Mask dari pemanggil: produksi land mask asli dataset, frame contoh polygon pantai kira-kira + kriteria terang sea (bukan mask produksi, jangan diklaim presisi pantai). Renderer `mapstyle/sea_region.py` (`recolor_sea_region`), config `style.sea_region_terkunci` model `sea-region-warna-sungai-war` warna [212,197,164] di 24 blok + episode yaml, gate `sea_region` ERROR ep2+ menolak model/warna sea menyimpang. Acuan region2000-sea-sungai-war-20261222.png + contact-sheet-sea-region-sungai-war-20261222.png (median sea inti (246,224,182)->(213,198,165), diff di luar polygon sea 0). Hanya dimensi warna sea region yang berubah; kunci lain tetap.

## Judul skala 90% di bawah border + sea kebiruan region/tactical (Skipper 2026-12-22 23:26 + 23:29-23:30)

Skipper: "Di tactical juga. Kunci." (23:26) lalu judul scale lebih kecil 10% dan letakkan judul mengikuti border agar tidak bertumbukan dengan border peta + "Sea kebiruan." (23:29-23:30). **Judul:** skala 0,90 menyeluruh dari judul divider sebelumnya — font AlegreyaSC-Bold 34->31 px, tinggi rect 102->92 px, padding 90->81 px, ornamen 48->43 px, pusat teks/garis diskala (63/86,4 px dari tepi rect) — dan digeser dari y8 (ornamen bertumbukan border floral atas di frame region2000-sea-sungai-war) ke **y62/1080p, di bawah tepi dalam border floral atas (~y56 terukur)**: ornamen y62-105, pusat teks y~126, garis bawah y~148, rect contoh Act 2 terukur x585-1335 y62-154, center tetap x960, tepi kanan maks x1528 sebelum inset x1560. Ornamen+teks+garis utuh di dalam area peta, tidak menyentuh border. Format tetap `Act {babak}. {arc}: {blok} ({tahun})`; prolog/epilog tanpa Act/arc: `Prologue: {blok} ({tahun})` / `Epilogue: {blok} ({tahun})`. Zona judul keep-out label: label kota/sungai di rect judul digeser ke bawah garis (contoh Maragheh region + Kirkuk tactical ke y172), bukan ditimpa judul. Renderer `mapstyle/frame_furniture.py` (`draw_judul_atas_region`/`draw_judul_atas_prolog_epilog`, konstanta `JUDUL_ATAS_REGION_SKALA/Y/TINGGI/FONT_PX/PADDING_X`), config `style.judul_atas_region_terkunci` model `act-arc-blok-tahun-divider-acanthus-atas-garis-bawah-center-skala90-bawah-border` skala 0.9 y_1080p 62 di 24 blok + episode yaml, gate `judul_atas_region` ERROR ep2+ menolak model skala lama y8 dan deklarasi teks menyimpang (Act maupun Prologue/Epilogue diterima persis format).
**Sea kebiruan:** menggantikan sea region = warna sungai war (212,197,164) 23:24. Sea **region DAN tactical** = **(172,196,201) pale blue-grey** sekeluarga parchment (B>R jelas), label sea biru (PERSIAN GULF) tetap terbaca, tekstur/kontur sea dipertahankan lewat recolor skala luminansi; label sea, garis pantai/kontur gelap, wash pink pesisir, furniture/border/subtitle/legend tidak berubah. **Inset parent ikut kebiruan bila sea-nya tampak** (inset adalah peta parent asli: inset world di region, inset region di tactical; tab inset utuh). Frame contoh tactical Baghdad map utama daratan semua — sea tidak tampak di map utama, sea-nya hanya di inset region, dicatat jujur bukan diklaim ada sea tactical utama. World/war/micro frame tidak diubah perintah ini. Mask dari pemanggil: produksi land mask asli, frame contoh polygon pantai kira-kira + kriteria terang sea (inset: mask laut sumber world / polygon region diskala ke inset), bukan mask produksi. Renderer `mapstyle/sea_region.py` (`recolor_sea_kebiruan`, bobot mode region/inset), config `style.sea_region_terkunci` model `sea-kebiruan-pale-blue-grey-region-tactical` warna [172,196,201] level [region, tactical] di 24 blok + episode yaml, gate `sea_region` ERROR ep2+ menolak model sungai-war lama/krem lama dan deklarasi sea_region_style/sea_style/sea_tactical_style menyimpang. Acuan region2000-judul-skala90-sea-kebiruan-20261222.png + tactical1000-judul-skala90-sea-kebiruan-20261222.png + contact-sheet-judul-skala90-sea-kebiruan-20261222.png (median sea inti region (246,224,182)->(175,197,201), inset world (243,214,159)->(173,197,200), inset region di tactical (232,228,209)->(184,203,203); frame 1920x1080 sudut luar putih). Hanya dimensi skala/posisi judul + warna sea yang berubah; kunci lain tetap. Label ZENGID Mosul masih salah entitas 1257 (Lu'lu'), tetap catatan terbuka, tidak beres oleh perubahan ini.
**Update sea lembut penuh + world parchment (Skipper 2026-12-22 23:40-23:43):** bercak keputihan tidak rata dekat subtitle/legend adalah patch clone persegi rantai frame contoh lama -- cacat, wajib bersih; produksi redraw dari data, patch persegi tidak boleh terbaca. Sea fill dilembutkan dikit (172,196,201)->**(188,206,209)** dan dibuat **penuh** di dalam mask (lubang krem/putih tekstur ikut terisi, hanya tinta gelap label sea + garis pantai/kontur dipertahankan, tekstur dikompresi rata), model `sea-kebiruan-lembut-penuh-region-tactical`, level **[world, region, tactical]** -- world parchment B olive sea-nya ikut kebiruan lembut penuh konsisten inset world di region. Median sea region (246,224,181)->(188,206,209), lubang krem dalam mask 113260->3693 dari 128799; world (245,216,160)->(188,206,209); inset world (188,206,209), inset tactical (192,208,209). Acuan region2000-sea-lembut-penuh-20261222.png + tactical1000-sea-lembut-penuh-20261222.png + world-parchment-sea-lembut-penuh-20261222.png + contact-sheet-sea-lembut-penuh-20261222.png. Gate `sea_region` menolak model/warna lama.

**Update sea wash opacity (Skipper 2026-12-22 23:50-23:52):** "Iya lembut tapi opacitynya kurangin dikit dan dibuat wash fill bukan solid fill" + cek fill laut. Sea world+region+tactical kini **wash cat air, bukan solid**: pigmen (172,199,217), opacity rata-rata **0,75** (variasi frekuensi rendah deterministik +-0,10 + pooling pigmen dekat pantai), tekstur parchment tembus (std luminansi inti sea region 6,15 solid -> 11,57 wash), hasil median region **(189,205,209)** B>R, inset world (190,203,202), inset tactical (190,207,215), world (191,204,203). Cek fill: cakupan tetap penuh di dalam mask -- 93,8% piksel terang sea B>=R, sisa krem 4,46% adalah highlight tekstur/tepi pantai (Dead Sea polygon contoh memuat tepi darat 15,9%, produksi land mask asli), label PERSIAN GULF terbaca. Model `sea-kebiruan-lembut-wash-opacity-region-tactical`, gate `sea_region` menolak model solid penuh lama. Acuan region2000-sea-wash-opacity-20261222.png + tactical1000-sea-wash-opacity-20261222.png + world-parchment-sea-wash-opacity-20261222.png + contact-sheet-sea-wash-opacity-20261222.png.

## Micro denah castle — bentuk TERKUNCI (Skipper 2026-12-22 23:33)

Skipper: "Micro denah castle", meneruskan 20:38 "20km. Tapi castle jangan berbentuk seperti itu. Building ada seperti denah". Castle/building di micro = **denah datar tampak atas**: footprint dinding keliling + menara persegi + gerbang + blok atap/footprint bangunan + jalan + jembatan datar. Bukan kastel piktorial 3D, bukan menara berdiri, bukan atap oranye berdiri seperti frame micro10 lama. Yang dikunci **bentuk denah** untuk micro di zoom berapa pun; **kunci zoom micro kini 20 km** (Skipper 2026-12-23 10:33 WIB "Micro ganti 20 km" + 10:34 "ukuran blok pasukannya kecilkan 30%", menggantikan 10 km e49cefa). Config `style.castle_micro_terkunci` model `denah-datar-tampak-atas-footprint-dinding-menara-persegi-gerbang-blok-atap-jalan` zoom_micro_km 20 + `war_micro_terkunci.blok_pasukan_micro_skala: 0.7` di 24 blok + episode yaml, deklarasi data-shot `castle_style` model yang sama (Blok 4 B4-09/B4-10, cam 20 km), gate `castle_micro`/`zoom_micro`/`lima_level` ERROR ep2+ menolak castle piktorial/deklarasi menyimpang/zoom micro 10 lama/skala blok bukan 0,70. Scale bar micro 0-2-4 km, inset micro = WAR. Komposisi micro 20 km: scene digeser supaya plain tidak separuh frame kosong (Blok4: base+denah geser barat 220px, Baiju rapat tepi barat Tigris, Hulagu timur, Kitbuqa selatan/tenggara; schematic BELUM VERIFIED). Acuan blok4-micro-20km-final-20261223.png. Acuan micro-baghdad-denah-castle-20261222.png + contact-sheet-micro-denah-castle-20261222.png (sebelum piktorial vs sesudah denah, furniture judul skala 90% di bawah border + inset WAR 272 + legend Alegreya + subtitle A). Posisi pasukan schematic BELUM VERIFIED. QA: frame micro dengan kastel berdiri = FAIL, denah datar terbaca dinding-menara persegi-gerbang-atap = lolos dimensi ini.

**Koreksi cara sea wash — masking selection land mask base (Skipper 2026-12-22 23:52-23:56, konsul Sonnet):** cara fill paksa di atas frame contoh jadi (polygon pantai kira-kira + heuristik warna piksel terang + recolor) SALAH dan dilarang sebagai jalur produksi; fungsi recolor dihapus. Sea wash world+region+tactical adalah layer dasar code map: masking selection persis `~land` dari land mask asli base map (DEM + carve selat), digambar di `mapstyle/kit.py:render_base(sea_wash=...)` sebelum garis pantai, `paper_texture`, label, dan furniture; builder base world ep2+ memakai `mapstyle/sea_region.py:sea_wash_layer(land_mask)` dari raster land mask asli sebelum label. Pigmen (172,199,217), opacity laut terbuka rata-rata 0,75, variasi frekuensi rendah, pooling dari jarak ke pantai asli, alpha darat wajib 0. Model `sea-wash-masking-selection-land-mask-base`; gate `sea_region` menolak model fill paksa lama. Frame contoh sea-wash-opacity hanya acuan target visual, bukan metode produksi.

### Empat perbaikan Opus (Skipper 2026-12-23 00:01, konsul Opus)

Skipper: world laut tidak kebiruan tapi berwarna+grading seperti micro; cara fill sea region/tactical salah; warna berbeda dekat box subtitle/legend salah masking lagi; border judul atas ditinggikan karena seperti di-scale ke bawah. Konsul Opus (brief+jawaban `produksi-1258/loop-micro-war/brief-opus-empat-perbaikan-20261223.md` + `opus-empat-perbaikan-20261223.md`): (1) World sea grading micro — inti sungai micro terukur Kowalski (212,195,163), pigmen wash world (201,185,157) opacity 0,75, `sea_wash_cfg(level='world')`, level kebiruan hanya region+tactical, inset WORLD ikut parent world asli. (2) Sea region/tactical jalur Sonnet benar: masking selection ~land land-mask asli di `render_base` sebelum pantai/tekstur/label/furniture; fill paksa frame jadi/polygon kira-kira/heuristik warna dilarang. (3) Bercak dekat subtitle/legend = tambalan clone + `harmoniskan_patch` di frame final (selection warna mengenai plakat krem); produksi wajib render dari base/data, builder tidak boleh membuka PNG frame contoh, tidak ada patch/harmonisasi sesudah furniture; bukti diff dengan/tanpa furniture = 0 di luar rect furniture+12px. Frame contoh rantai lama yang bercaknya terbakar tidak diklaim bersih — dibersihkan hanya dengan render ulang dari data (integrasi render produksi masih terbuka). (4) Judul atas ditinggikan: ornamen 43->58px aspek aset 1200x137 dijaga (resize non-uniform lama penyebab gepeng), rect tinggi 92->108 y62-170, pusat teks dy79, garis dy102,4, font31/padding81/skala horizontal 0,90/y62 tetap, keep-out label y62-182. Config 24 blok + episode yaml, gate `sea_region` menolak world kebiruan lama, gate `judul_atas_region` menolak model/tinggi gepeng lama.


## Perbaikan repo sesudah review skill editor (2026-12-23)

Skipper: "Oke perbaiki repo punya kita" sesudah review atlas dengan skill
editor (skor dokumen+frame ±7,5/10; polish sebelum assembly adalah pilihan
produksi Skipper karena assembly langsung membuat proses lama — kunci visual
di depan supaya produksi cepat, bukan kesalahan urutan).

- **Gate QC piksel:** `mapstyle/pixel_qc.py` memeriksa frame hasil render,
  bukan hanya deklarasi config: diff dengan/tanpa furniture di luar rect
  furniture+12px wajib 0 (patch/harmonisasi sesudah furniture tertangkap),
  rect label tidak beririsan inset/legend/judul/subtitle dan tidak keluar
  area aman border, sisa ring merah di annulus castle disc tertangkap,
  bercak patch persegi keputihan dekat subtitle/legend dilaporkan dengan
  bbox, sudut luar putih. Tes `tools/test_pixel_qc.py` sintetis bersih +
  negatif tiap cacat. Heuristik patch adalah temuan untuk mata, bukan vonis
  mutlak; QC menonton tetap wajib.
- **Beat map terukur Blok 4:** `tools/beat_map.py` menghitung per shot kata
  VO, estimasi durasi rate repo, info baru, kepadatan label, cue BGM/SFX,
  peringatan pacing; hasil `data-shot/beat-map-blok04.json`. Alat
  ukur/diagnosis pra-VO, BUKAN gerbang dan BUKAN aturan Skipper; editing
  taste tetap [usulan uji, BUKAN aturan] sampai klip Blok 4 bersuara divonis.
- **Anti-basi:** `skills/map-timeline/ATURAN-AKTIF.md` indeks aturan aktif +
  daftar yang sudah digantikan/dibatalkan; bila konflik, kunci Skipper >
  ATURAN-AKTIF + config + gate > lapisan riwayat SKILL.md. String basi
  config dibersihkan (judul tinggi108, laut dasar ditandai digantikan sea
  wash); nama model subtitle lama tetap string gate, jangan ditafsirkan
  sebagai timeline hidup.
- **Data ZENGID/Mosul 1257 dikoreksi:** deny-list `not_after` 1233 + polity-override label MOSUL 1251-1259 shield polos wash; snapshot Cliopatria eksternal masih bernama Zengid Dynasty, koreksi lapisan repo.
- **Tes gate jalan dari mana saja:** `tools/test_gate_ep2.py` mengunci cwd
  ke engine-block (path font relatif tidak lagi gagal dari root repo).
- Belum beres, jangan diklaim: integrasi render produksi dari base/data
  kita (jalur fix terpisah), klip Blok 4 utuh ber-VO/BGM/SFX untuk vonis
  mata/telinga, retensi ep1.
