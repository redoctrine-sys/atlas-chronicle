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

Bila produksi memakai skill `map-timeline`, angka tampilan, layout, gerak, kamera, rel, panel, dan aturan gambar **tidak diduplikasi di sini**. Sumbernya `map-timeline` §0/§4/§5 + aturan hidup ex-`map-collage-events` yang diangkat di akhir skill ini (K1–K18 arsip di `docs/arsip/map-collage-events/`, tidak berlaku sebagai pemilik) + `format/v<versi>.json` episode (urutan kebenaran map-timeline §2). Still 560×315 posisi dinamis per shot (keputusan Skipper); teks panel = kartu fakta, bukan baris narasi; rel 160 px; `rel.warna_wilayah W1–W7`; "kilasan/panel berpindah belum diputuskan"; "isi teks panel menunggu Skipper"; larangan wajah untuk semua tokoh nyata. Yang tetap milik skill ini:

- **Urutan masuk.** Shot plan map-timeline dibangun SESUDAH G-VO. Durasi dan `onset_s` per baris dibaca dari `vo-manifest.json` (produksi-vo §12), bukan dari `Est. dtk` naskah. Masukan wajib: naskah TERKUNCI, manifest lolos G-VO, direktori event G0, `peta-keluarga.json`, `teks-panel.json`, dan format episode.
- **Pembangun plan.** Plan ditulis skrip pembangun dari data, tidak diketik tangan, dan tidak dikoreksi di builder render (map-timeline §2 "Builder hanya membaca plan", S9). Pilot: `build_shot_plan_v3.3.py` + `terapkan-v3.4.3.py` di folder proyek. BELUM masuk skill (redoctrine-video §11).
- **Kontrak plan (skema 2; pilot plan v3.3).**
  - **Tingkat atas:** `format: "map-timeline"` (WAJIB; tanpa kunci ini `rencana_cek.py` tidak menerapkan cek map-timeline), `versi_rencana`, `versi_skema`, `naskah {berkas, sha256, baris[]}`, `fps`, `target_durasi`, `durasi_bicara_dtk`, `faktor_jeda`, `rentang_bab`, `perangkat`, `tag_tanpa_vo`, `shots[]`.
  - **Per shot:** `id`, `baris[]`, `bab`, `t_mulai_s`, `t_selesai_s`, `durasi`, `wav`, `durasi_wav_dtk`, `onset_s`, `onset_metode`, `jeda_pra_vo_dtk`, `jeda_alasan` (WAJIB bila `jeda_pra_vo_dtk` > 0; ∈ {`sapuan_bab`, `transit_z`, `lompat_narasi`}, map-timeline §4 S7), `kelas`, `metode`, `pengeksekusi`, `rute`, `aset_ref`, `klaim_narasi`, `bukti_visual`, `benda_bergerak_utama`, `gerak`, `peran_ritme`, `subtitle`, `event`, `mt`.
  - **`event`:** `id`, `direktori`, `keluarga`, `mode` (panel|kolase), `baris`, `sumber_baris` (WAJIB), `tanggal_sumber`, `tanggal_presisi`, `ticker`, `offset_s`, `offset_sumber`, `pendamping_dari`, `polity_pihak`, `rel` (`{tanggal, teks, keluarga, kilas_balik, lompat_maju, tahun_cerita?}` — `tahun_cerita` opsional, desimal tahun, v6.5 `rel.kini`; atau `null` untuk kartu pendamping), dan `panel {mode, judul, teks, status_teks, kredit, asal, label_ai, aset, masuk_s, masuk_s_aktual, s7_geser_dtk, tahan_dtk, tampil_dtk, fase_peta_dtk, tunggu_dtk, gerak, reframe, digabung_ke, sinkron_keputusan, sumber_baris}`.
  - **`mt`:** `ketuk`, `polity_aktif`, `border_tampak`, `k`, `wash`, `m1_m2`, `marker[]`, `marker_lampau`, `rel {aktif, keluarga, tampil[]}`, `kamera {zoom, zoom_dari, mulai_s, gerak_durasi_s, easing, transit_z, transit_durasi_s, sapuan_bab, sapuan_tahan_dtk, drift_pct_per_dtk}`, `ticker`, `panel`, `transisi`, `sfx_popup`, **plus wajib per shot peta: `tingkat_zoom` (dunia|region|zoom-state-taktis|perang), `kanvas {id, frame_km, kanvas_km, status, sumber}`, `alasan_detail` (kenapa level itu), dan `frame_km` yang WAJIB sama dengan `kanvas.frame_km`** (gate ggg). Plan tanpa medan itu = belum lengkap; lint wajib menolak: level/kanvas/alasan kosong, `frame_km` ≠ `kanvas.frame_km`, wash/opacity wash di level perang, perisai leader di regional/taktis, simbol pertempuran `nama: null`, tempat-aktif tidak sama dengan tempat yang disebut VO.
  - Medan baru yang diputuskan skill lain (mis. `jeda_alasan` S7, tahun cerita rel, mode rel v6.5) ditambahkan ke daftar ini dalam perubahan yang sama. `rel.warna_wilayah` DILARANG (L15).
- **Teks rel, panel, ticker, dan tag dimiliki skill ini** (Opus 2026-12-08). Isi panel = kartu fakta (map-timeline §4; Opus 5–9 #1). Batas panjang dibaca dari `format/v<versi>.json` (blok `teks`/`rel`); jangan disalin ke sini dan jangan dikarang. `klaim_narasi` tetap klaim shot untuk uji klaim, bukan teks panel.
- **Kartu basi dikosongkan di shot montase/putar (aturan kartu basi; DIPUTUSKAN Skipper 2026-12-11 08:33; aturan hidupnya di akhir skill ini; asal arsip `docs/arsip/map-collage-events/` §7).** Berlaku segmen 2 ke atas; segmen 1 v4 tidak diubah retroaktif (residu 5 pelanggaran `cek_rel` tetap sebagai cacat yang diketahui). Plan segmen 2 sudah dicek — aturan tidak terpicu (tidak ada shot montase/putar; 12/12 kartu terisi).
- **Gerbang plan.** `rencana_cek.py lint` (termasuk cek polity/mask map-timeline) + `audit_teks_layar.py` (alat arsip: `docs/arsip/map-collage-events/scripts/audit_teks_layar.py` — bukan skill aktif; kelengkapan + hash; pencocokan klaim oleh agen/manusia) + cek mata objek `mt` di G3. Cakupan wash-yatim plan segmen = opsi (b) (hanya polity ber-wash yang `polity_pihak` event di plan itu; sisanya `[wash-yatim-luar-cakupan]`) + fallback peta/direktori ke `<plan>/..` dengan pelanggaran bila tak ditemukan di bawah `produksi-1204` (akar T3, butir 13, 2026-12-11; aturan lengkap di `map-creator/references/data-peta.md`). Cek lint map-timeline yang BELUM ADA (S9 `label_ai`, `kilas_balik`, `pendamping_dari`, wash pertama/S7, `tanggal_sumber`, pointer wilayah) dilaporkan TIDAK TERUKUR, bukan LOLOS. Wash pertama di TENGAH event (shot lanjutan tanpa panel sendiri, `event` null + `rel.aktif` event berpanel sebelumnya; vonis Opus 2026-12-12 V035/V068a/V070): lint `s7-panel` tidak menuntut panel — diperiksa hanya durasi sapuan 0,8–1,0 dtk + `mulai_s >= t_mulai_s` (`[s7-tengah-event]`); shot pembawa event yang panelnya hilang tetap GAGAL `s7-panel`.
- **Brief still:** tiap slot generate mendaftar tokoh BERNAMA di adegan (untuk `qc_wajah_bernama`, map-timeline §5) dan membawa negatif glif (bagian Generate still/artwork di bawah). **Wajah tokoh bernama disembunyikan** (dari belakang, jauh, atau siluet — bukan wajah terlihat); figuran anonim boleh menghadap kamera.
- **Metode peta:** semua shot PETA memakai `metode: PETA-V4`, `pengeksekusi: skrip-renderer`. `PETA-VEKTOR`/`PETA-GERAK`/`PETA-SATELIT` tidak dipakai.
- **Anggaran waktu tanpa narasi milik shot plan:** `durasi_episode` = bicara + jeda pra-VO + sapuan/napas/transisi, dicatat di tingkat atas.
- **Aturan wash colour (Skipper 2026-12-12 11:50, kanonik).** "Jika ada perubahan wilayah, maka wash colour-nya mengikuti. Kalau cuma event maka titik saja gapapa. Jadi fungsi colour wash itu jelas." + "Kuncinya ada pada keyword wilayah. Jika menyebutkan wilayah, wash colour itu digunakan." Satu aturan utuh: wash menandai **wilayah** — pemicu operasional di perencanaan shot adalah **kata kunci wilayah dalam baris narasi**: baris menyebut wilayah (terutama wilayah yang berubah: penaklukan, aneksasi, pergeseran batas) → wash wilayah itu mengikuti wilayah hasil perubahan (warna subjek/pelaku, wajib mask+warna+label); baris menyebut event di titik tanpa wilayah → titik/marker + panel saja, **tanpa wash**. Wash bukan sorotan subjek. Plan wajib menandai per shot kata kunci wilayahnya; beat wilayah tanpa wash/mask/label = plan belum lengkap. Snapshot lintas-waktu (payoff/fast-forward di luar tahun snapshot dasar) dibangun dari poligon Cliopatria tahun itu, bukan digambar tangan.
- **Prolog bingkai dunia.** Episode dibuka bingkai dunia sebelum putar balik ke awal rentang: keadaan dunia (barat/tengah/timur relatif terhadap peristiwa jangkar) + jembatan singkat ke tiap jendela utama, lalu putar balik terucap ke tahun awal. Prolog wash arc + pin + label + panel still, tanpa bendera/perisai/panah (map-timeline v0.3.47).
- **Simbol/token/tanggal per shot (L29 final map-timeline, review Opus HistoryMarche 2026-12-14).** Shot plan map-timeline wajib menandai per shot: tempat disebut VO + kata pemicu simbolnya (cincin+pelat+ikon ≥40 px, satu tempat aktif, skala kanvas cukup dekat), agen token + jalur px-nya (≥180 px atau kepungan), urutan token tiba → cincin → pin → warna menyebar, **shield dua opsi di region/taktis — negara di ibu kota saja atau pasukan mengikuti pasukan beraksi; shield tokoh tanpa aksi perang/pasukan tidak sah (tanpa blok pasukan; blok hanya battle)** + sumber lokasi-tanggalnya, dan tanggal tunggal kanan atas yang tidak mundur. Angka rinci/gate (a)–(j) milik map-timeline L29, tidak disalin ke sini; plan tanpa tanda ini = belum lengkap, dan render MP4 menunggu frame kunci + cek tabrakan simbol lolos.
- **Audit kelengkapan arc sebelum seleksi.** Plan hanya memakai event/arc dari hasil audit kelengkapan arc wilayah-per-wilayah (bagian "Audit kelengkapan arc" di bawah; vonis tulang/kilasan/beat/buang berdasar signifikansi+ironi terang+hidup orang biasa, diagnosis bukan skor bobot lama/kuota) yang disetujui di gerbang G0 (map-timeline §3.2); event di luar audit tidak masuk plan tanpa audit ulang + persetujuan.

**Aturan transisi + wash dipersempit (Skipper setuju 2026-12-12 14:48; audit + konsultasi Opus `jawaban-opus-transisi-wash-20261212.md`).** Pemicu: catatan Skipper sesudah nonton S1–S3 bersuara — "scriptnya belum menjelaskan suatu pembahasan mulai dan selesai, misal we moved to where, and why" + "pewarnaan areal wilayah itu juga belum dilakukan".

- **Penanda transisi — narasi menjawab kenapa, visual menjawab ke mana.** Klausa jembatan narasi hanya untuk lompat jauh, waktu mundur, atau ganti tulang cerita; maksimum satu kalimat pendek ±12 kata (pengecualian dua kalimat bila perlu). Bentuk terbaik **kontras** yang menutup topik lama sekaligus membuka yang baru (menjawab "mulai dan selesai"). Pertanyaan sebagai jembatan cukup dua kali per episode; angka jangan dipakai sebagai jembatan. Penanda visual di **setiap** pergantian jendela: wash lama padam, kamera menyapu, wash tujuan menyala, baru panel masuk; jeda napas 1,2 dtk hanya untuk lompatan besar. Klausa ditempel di awal baris pembuka yang sudah ada (rekam ulang baris itu), bukan baris jembatan terpisah.
- **Wash dipersempit (persetujuan Skipper 2026-12-12 14:48 atas aturan 11:50) — cakupan per level (matriks L33(0)):** aturan keyword/k=1 di bawah ini berlaku **kanvas dunia**; regional/taktis semua wilayah frame terwarnai 0,20 latar / 0,55 event — hanya wilayah yang sedang dibahas menyala penuh 0,55 sampai jendelanya selesai, sebutan sambil lalu cukup label+border — + arsir hanya sengketa, vasal sewarna tuan redup tanpa arsir; **pertempuran tanpa wash sama sekali** (opacity dicabut, border putus-putus + label). Ikuti keyword wilayah, tetapi hanya wilayah yang **sedang dibahas** (subjek jendela atau wilayah yang berubah) menyala k=1 saat disebut dan **tetap k=1 sampai jendelanya selesai** — anti-kedip: wash subjek tidak naik-turun 1↔0,45 di tengah jendelanya. Wilayah yang hanya disebut sambil lalu cukup label + border; kota/pertempuran/tokoh cukup titik. Saat wilayah berpindah tangan, pihak kalah memudar dan pemenang menyala — momen perubahan wilayah adalah momen wash yang utama.
- **Wash lampau (kanvas dunia):** k=0,45 tetap (jangan naik ke 0,55 — wilayah tak dibahas ikut bersaing). Batas bersamaan **2 aktif + 2 lampau**; pengecualian beat negara penerus majemuk (mis. V100 empat negara) dan saat itu semua wash lampau dipadamkan. Wash lampau **padam di pergantian jendela**, bukan di potongan segmen — jangan meneruskan semua warna sepanjang episode, dan jangan menghilangkan wash di batas segmen tanpa alasan narasi.
- **Mask dipilih menurut perubahan wilayah**, bukan kelengkapan katalog: wilayah yang berubah/subjek jendela wajib mask+warna+label (poligon Cliopatria snapshot tahun itu); wilayah latar cukup label+border. Wilayah aktif wajib terlihat kamera — panel tidak boleh menutupi sebagian besar wash aktif.

**Atlas Chronicles — shot plan per baris, zoom, simbol regional (catatan Skipper pilot 1204, 2026-12-14).** Plan melayani konsep script-forge §5.3: kondisi dunia pada potongan linimasa, family utuh siapa–kenapa–efek dengan ironi terang, tersusun blok per babak tahun (pilot: 21 blok, 4 babak) — peristiwa judul penanda waktu, bukan pusat yang semua shot mengorbit padanya. Struktur babak/blok dari peta beat naskah dicatat apa adanya di plan (`rentang_bab` per babak, blok per family); plan tidak menyusun ulang family menjadi potongan pendek.

- **Shot plan per baris.** Tiap baris narasi terkunci punya entri shot-nya sendiri di plan; penggabungan beberapa baris dalam satu shot hanya bila dinyatakan eksplisit di `baris[]` shot itu. Tidak ada baris yatim tanpa shot dan tidak ada shot narasi tanpa baris sumber. Onset/durasi per baris tetap dibaca dari `vo-manifest.json` (urutan masuk di atas).
- **4 level zoom per event.** Tiap event ditetapkan level zoom-nya dari empat level — (1) dunia/konteks luas, (2) regional, (3) **zoom-state/taktis** (tempat event + sekitarnya terbaca), (4) **pertempuran ±60–100 km** (blok volume, terrain DEM lokal, jalan/penyeberangan) — dan level itu dicatat per shot event tersebut beserta kanvas + alasan (kontrak `mt` di atas). Level dipilih menurut skala yang harus terbaca pada event itu; berpindah level mengikuti aturan zoom hemat (hanya saat pindah arc/area jauh), bukan naik-turun level tiap baris.
- **Simbol regional/taktis: tanpa blok pasukan (v1.1.3).** Gerak ditunjukkan panah jalur asli + cincin kota aktif/X kontak; blok pasukan hanya di battle.
- **Pertempuran tanpa wash, panah boleh (keputusan Skipper 2026-12-15).** Panah perang tumbuh sebelum blok bergerak, maks 2/pihak, berhenti garis kontak, memudar saat X muncul. Blok volume datar (1 blok = 1 kompi relatif) bergerak langsung, perisai leader datar + nama menempel, border wilayah putus-putus, terrain ditonjolkan. X merah tanpa border/halo putih hanya muncul saat kontak, blok kontak menempel dekat X.
- **Panah regional: kepala menyambung.** Panah gerak/rute di skala regional wajib **kepalanya menyambung** ke badan panah dan berhenti di tujuannya — kepala panah tidak terpisah, melayang, atau berhenti sebelum tujuan.
- **Panah jalur asli + wash arc lengkap (Skipper 2026-12-15).** Panah mengikuti jalur aslinya: rute laut menyusuri laut/selat sebenarnya (Venesia–Adriatik–Ionia–Aegea–Dardanella–Konstantinopel), rute darat mengikuti jalan/lembah/koridor historis — bukan garis lengkung skematik. Shot plan mencatat waypoint rute; gate piksel rute laut 0 sampel darat kecuali ujung pelabuhan/pengecualian eksplisit; kepala panah satu siluet. Wash arc: semua area yang berkaitan dengan arc menyala bersama (arc Konstantinopel = Venesia, Zara, Bulgaria, Trebizond, Georgia, Byzantium, Nicaea, + Latin Empire sesudah 1204); daftar wilayah terkait tiap arc wajib ada di shot plan (`arc_wilayah_terkait`, per shot `spesifikasi_visual.wilayah_terkait_arc`). Plan tanpa daftar arc / dengan panah skematik = belum lengkap.
- **Label tanpa garis penunjuk (regional/taktis/pertempuran).** Label diletakkan menempel/dekat objeknya **tanpa leader line**. Bila label bertabrakan, geser labelnya, ubah level zoom, atau tunda label itu — jangan menyelesaikan tabrakan dengan menambah garis penunjuk. **Satu-satunya pengecualian: label polity di kanvas dunia** boleh leader line (L16, matriks L33(0)); label tokoh/kota tidak pernah.
- **Babak tanpa tulisan di layar (ditegaskan Skipper 2026-12-21).** Babak adalah struktur naskah/pengelompokan rentang tahun, BUKAN kartu/tulisan babak di layar — episode 1 tidak punya tulisan/kartu babak. Jangan buat shot/kartu babak tersendiri. Penanda yang dirasakan penonton = selingan fullscreen pembuka blok + header rail berisi judul babak dan rentang tahun blok (penanda sah di rail, bukan kartu babak). **Koreksi ep2+ (Skipper 2026-12-21 14:41 WIB):** judul babak **tampil** di selingan fullscreen jeda napas antar-babak/antar-blok bersama quote — itulah pembedanya dari fullscreen/still lain (rincian di §Aturan still episode 2+); tetap bukan kartu babak tersendiri, judul menempel di selingan jeda napas.
- **Still: hanya tokoh bernama wajahnya disembunyikan** (belakang/jauh/siluet). Figuran anonim boleh menghadap kamera/berwajah; still tokoh bernama berwajah terlihat tidak lolos plan.
- **Kelengkapan plan.** Plan belum lengkap bila: ada baris tanpa shot, event tanpa level zoom/kanvas/alasan, `frame_km` ≠ `kanvas.frame_km`, blok pasukan di region/taktis atau shield di luar dua opsi (bukan negara di ibu kota / bukan pasukan mengikuti, termasuk shield tokoh tanpa aksi) atau tanpa pelat nama, **pertempuran memakai wash (border putus-putus justru WAJIB, bukan cacat)**, panah regional berkepala lepas, label regional/taktis/pertempuran bergaris penunjuk, simbol pertempuran tanpa nama tempat, kartu babak tersendiri (judul babak hanya menempel di selingan jeda napas ep2+, lihat §Aturan still), atau still tokoh tak bernama / berwajah terlihat.

Documentary mode also plans **rhythm and motion** (§3a of
`references/arsip/mode-dokumenter.md`): each shot carries `gerak` (diam / kamera /
isi / bangun / parallax) and `peran_ritme` (biasa / hold / montase); maps and
schemas default to being built in step with narration (`bangun`), and static
is legal only with a written reason. PETA-GERAK / SKEMA-GERAK are [T]
(hypotheses, not yet proven in a production that passed G-HUMAN); classes,
devices and lint are proven on St. Helens. (perbaikan C2/A1-A3-A4, 2026-12-03)

Documentary mode also plans **reconstructions** (Rute REKONSTRUKSI in
`references/arsip/mode-dokumenter.md`): beats whose event, mechanism, or space
must be rebuilt because no footage of it exists or can be reached are
planned as named reconstruction shots with one of two engines —
PARALLAX-2.5D for flat material (photos/illustrations) or THREEJS-3D for
scenes in space (orbiting camera, acting objects) — with a locked honesty
label and a per-shot `rekonstruksi` spec field. The route is [T]:
capability-proven on short test clips, not yet in a production that
passed G-HUMAN. (rekonstruksi v1, 2026-12-03)

Documentary planning is **tool-aware** (Sadar-alat in
`references/arsip/mode-dokumenter.md`): every shot names its concrete execution
method from the chain's real capability inventory (`metode`: FOOTAGE-CARI,
PETA-VEKTOR / PETA-GERAK / PETA-SATELIT, SKEMA-GERAK, PARALLAX-2.5D,
THREEJS-3D, GEMINI-GENERATE, …) and who actually executes it
(`pengeksekusi`) — GEMINI-GENERATE is always executed by Kowalski's
browser hand, never assumed to be runnable by a production agent. A plan
with an unnamed method on any shot is incomplete (lint `tanpa-metode`).
(Owner order, 2026-12-03 21:51)

Documentary mode also binds five **map and schema execution standards**
(Owner decisions, 2026-12-04, from the Peraliya v2 G-HUMAN review; they
continue the same rule set whose items 1–3 are stated here (same wording in video-creator §3, a custom-skills Muse skill, not this repo — not the owner of this stage),
"Uji klaim & disiplin catatan QC"):

4. **SKEMA radius/zona — titik pusat wajib.** Any graphic that shows a
   radius or a zone must mark and label its **centre point** — the anchor
   the geometry refers to. Geometry without a marked centre anchor does
   not pass.
5. **PETA-GERAK / PETA-V4 — zoom order checked on every map shot.** The
   wide → close zoom sequence (region first, then descend to the site)
   is verified on **every** map shot, not only the first map shot of a
   production. A map shot that opens on an in-between framing — regional
   context unreadable, subject not yet readable — is a deviation.
6. **SKEMA — uji baca (the read test).** A procedural schema must pass
   the **read test**: a viewer who sees only the diagram, without the
   narration, can state what it depicts. Every drawn element corresponds
   to a named part of the mechanism; empty or decorative elements = fail.
7. **SKEMA range/comparison charts — staggered labels.** Labels of
   neighbouring values on a range or comparison graphic must be
   staggered (two heights and/or leader lines); colliding labels = not
   deliverable. Honest note: the automated `tabrakan-zona` gate
   currently has a blind spot (OCR merges stacked text into a single
   box), so an **eye check on every data graphic remains mandatory**
   until that gate is fixed.
8. **PETA — satellite base by default (dokumenter masa kini/kontemporer saja).** The satellite base
   (Sentinel-2 cloudless by EOX, CC BY 4.0, its credit line always
   on screen) is the **default base** for location beats and map
   shots. A diagram-vector base is used only when (a) the satellite
   view at the needed zoom is too noisy or unreadable, or (b) the
   shot's content is itself schematic (radius, cross-section,
   diagram) — a schematic overlay may still sit on top of the
   satellite base when it stays readable. Google Maps/Earth tiles
   are **never** used (licence).
   **Sub-rule — satellite contrast for routes.** On a satellite
   base, route lines and motion markers along a route use a
   **striking colour that contrasts against the ground** (bright
   red-orange, with a dark edge/halo where needed) — the route
   must read instantly. Thin white or muted lines over satellite
   texture do not pass.

   **Pengecualian map-timeline:** **DIBALIK untuk episode map-timeline ("World When"):** alas peta adalah peta vektor data Cliopatria v4 yang terkunci (map-timeline L12) — citra satelit modern adalah anakronisme untuk peta 1204 dan **PETA-SATELIT dilarang** di sana (lihat "Documentary mode for map-timeline" di atas).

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

## Audit monetisasi 1204 (2026-12-17) — still

**WAJIB sebelum render final:**
- Cek frame kosong/abu-abu untuk SEMUA still sebelum ekspor (kasus: slot still
  kosong abu-abu war_contact_b10.png). Hitungan episode 1204 terverifikasi:
  133 still (74 png, 57 webp, 2 jpg) — semuanya lolos cek ini, bukan sampel.
- Still baris bertema kekerasan: gaya lukisan non-grafis, tanpa darah, mayat,
  atau kepala terpenggal eksplisit. Baris 1204 yang kena aturan ini: B4-11,
  B7-19, B8-13, B8-20/21, B11-18, B15-14, B16-11/12, B17-19, B21-05.
  Tunjukkan akibatnya (kota kosong, gerbang tertutup, asap jauh), bukan lukanya.
- Badge "AI generated" wajib ada di tiap still AI (transparansi), tapi kecil
  dan halus di pojok — bukan besar/kontras sampai mengganggu gambar. Ukuran
  persisnya vonis mata Skipper; belum dites di render final.
- Cek masa / anti-anakronisme untuk SEMUA still (panel, selingan fullscreen,
  peta perang): tahun + wilayah eksplisit di brief/prompt, isi dari profil
  zaman, still anakronistik = GAGAL dibuat ulang. Rinciannya di subbagian
  "Cek masa / anti-anakronisme still" di bawah.

**Boleh nanti (catatan untuk Code, bukan skill ini):** typo rail kanan
"1204 Chateau Gaillard," koma menggantung — teks engine/config.

### Langkah umum semua episode: terima daftar baris kekerasan

Still tidak dibuat sebelum daftar ID baris kekerasan episode itu ada (hasil
pindai naskah di script-forge: pembunuhan, eksekusi, mutilasi, kelaparan
ekstrem, kekerasan seksual, pembantaian, dan sejenisnya). Setiap still untuk
ID di daftar itu: gaya lukisan non-grafis, tanpa darah/mayat/kepala eksplisit,
tunjukkan akibatnya bukan lukanya. Contoh 1204: B4-11, B7-19, B8-13,
B8-20/21, B11-18, B15-14, B16-11/12, B17-19, B21-05 — contoh, bukan daftar
tetap; episode baru memindai naskahnya sendiri.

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

Still BOLEH tampil selama war map dan berganti mengikuti aksi, tetapi hanya
untuk aksi yang membuat cerita tergambarkan: tembok jebol, kota jatuh,
pemimpin tewas atau tertangkap, pasukan kabur/pecah, perjanjian, menyerah.
Gerak rutin (berbaris, mendekat, pindah posisi, mengejar) tanpa still —
cukup panah dan blok pasukan di peta. Still tidak boleh menutupi pasukan,
panah, dan titik kontak; slot still menghindari ketiganya. Aturan lama
"tidak ada still di war map sebelum kontak" DIHAPUS.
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
  Kasus pemicu aturan ini: persiapan 1258 Baghdad 2026-12-21 — verifikasi
  66 event lama selesai, tetapi Skipper menangkap bahwa penelusuran arc
  belum setelusur episode 1 dan mungkin ada yang terlewat.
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
| `mode_peta` | Mode/level peta shot: world / region / tactical / war (+ kanvas + alasan level) |
| `still` | `panel` / `selingan` (fullscreen) / `tidak ada`; still war wajib `aksi_cerita` (tembok-jebol, kota-jatuh, pemimpin-tewas-tertangkap, pasukan-kabur, perjanjian-menyerah) — gerak rutin tanpa still |
| `visual_utama` | Ep2+ hibrida still/keymap: `peta` / `still` — visual dominan shot itu (panel besar/fullscreen still = `still`; peta bekerja/keymap orientasi = `peta`); dipakai diagnosis %layar per mode + peringatan >90 dtk tanpa peta (aturan hibrida di §Aturan still episode 2+) |
| `aksi_peta` + `alasan_peta_diam` | Ep2+ prinsip inti Skipper 14:45 WIB (peta kosong tanpa action tidak boleh lama): `aksi_peta` mencatat action shot itu menurut definisi Skipper 14:49 WIB ("tidak ada pindah lokasi, tidak ada aktivitas map animation dll"): pindah lokasi (pan/zoom/pindah arc bermakna) atau aktivitas animasi peta (pasukan/rute/panah bergerak, wilayah berubah warna, pin/tag muncul, kontak); kosong = jam peta diam berjalan; rentang `visual_utama=peta` tanpa `aksi_cerita`/`aksi_peta` dan tanpa still >3 dtk = warn `peta_diam`, >6 dtk wajib `alasan_peta_diam` tertulis atau ganti visual (vonis Skipper 14:47 WIB "Jangan 8s lebih singkat", condong 3 detik, disetujui Kowalski; §Aturan still episode 2+) |
| `tahun_chip` | Tahun yang tampil di layar/rail shot itu ([TAHUN: …], tidak dibaca VO) |
| `teks_selingan` + `quote` + `sumber_quote` + `judul_babak` | Wajib ep2+ untuk selingan fullscreen pembuka blok (jeda napas antar-babak/antar-blok, termasuk blok pertama tiap babak): `teks_selingan` = penanda singkat ringkasan+transisi (ringkasan penuhnya baris naskah yang diucapkan VO di batas blok/babak, koreksi Skipper 14:42 WIB; tidak wajib teks layar penuh); `judul_babak` = judul babak yang tampil di selingan itu; `quote` = quote terverifikasi yang tampil, `sumber_quote` = sumber/atribusinya (wajib bila quote ada; alias lama `teks_selingan_sumber` tetap diterima gate). Tanpa quote layak: `quote` kosong + alasan tercatat di shot plan. Quote+judul babak inilah pembeda selingan jeda napas dari fullscreen/still lain (Skipper 2026-12-21 14:41 WIB; aturan jeda napas di §Aturan still episode 2+) |
| `jeda_napas_dtk` | Ep2+ di baris pembuka blok: durasi hening singkat sesudah baris ringkasan VO jeda napas (urutan usulan Kowalski, belum dikunci); kosong/nol = peringatan preflight (aturan di §Aturan still episode 2+) |
| `year_dec` | Wajib bila shot flashback/flash-forward atau tahun petanya menyimpang dari snapshot blok: tahun desimal peta shot itu sendiri, tanpa mengarang presisi (titik tengah range bila range); gate `snapshot_pin` |

Keadaan skema kini (2026-12-21, sesudah lane A): plan pilot bersarang
`blok[].shots[]` dengan `babak` di tingkat blok dan `proyek` di tingkat
atas; `year_dec` hidup di data-shot per blok. Untuk ep2+ field pohon
`episode`/`babak`/`blok` per shot, `still.jenis` enum
panel/selingan/tidak-ada, `teks_selingan` pembuka blok, dan field gate
lainnya **sudah ditegakkan preflight** (ERROR ep2+, ep1 legacy warn;
uji `tools/test_gate_ep2.py` 33/33) — bukan antrean lagi. Nama kode
field gate ep2+ — `alasan_jeda_still`, `quote`, `sumber_quote` (alias `teks_selingan_sumber`), `judul_babak`,
`kontak_selesai_dtk`, `panel_kata_kunci`, `panel_start_dtk`,
`panel_kata_kunci_dtk`, `aksi_cerita` — definisi dan letaknya
(shot_plan vs data-shot; `panel_*` sumber tunggal data-shot) satu
rumah di skill `atlas-chronicle-engine` §"Field gate episode 2+";
skill ini tidak mendefinisikannya ulang. Scaffold ep2:
`engines/atlas-chronicle-1258/` (24 blok, gate fail, belum terkunci).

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
- Gambar kota/peristiwa terbakar sebagai fokus tunggal; satu fokus,
  tanpa teks kecil berdesakan.
- Selera Skipper 2026-12-21: font sans modern, proporsi teks tidak
  terlalu besar, tidak cheesy/kuno (vonis atas thumbnail v1 dan logo
  perkamen). Judul video boleh lebih lengkap dari thumbnail: ep1 judul
  tetap "First Fell", thumbnail v3 tanpa "First" (keputusan Skipper
  2026-12-21, menggantikan thumbnail lama E v7). Logo channel modern
  flat disetujui Skipper 2026-12-21 ("logo okedeh").
- Thumbnail dikunci per episode sebelum upload; vonis mata Skipper.
  Identitas thumbnail terkunci diverifikasi dari gambarnya, bukan
  dari nama file.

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
  Keterlambatan 2,4 dtk adalah penyumbang besar rasa "still jarang"
  walau total waktu layar episode 1 ±30%.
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
  selingan singkat di dalam shot, lalu kembali ke peta — bukan fase
  gambar penuh yang lama. Hitungan ep1: 3–4 dtk, hanya perpindahan
  antarblok (21) + shot ≥12 dtk tanpa perpindahan pasukan/lokasi (16)
  = **37 selingan** (±136 dtk, 3,8% waktu layar).
- **Panel still tampil di semua mode** (world/region/tactical/war);
  syarat aksi cerita hanya berlaku di shot war (di bawah), di mode
  lain still mengikuti yang sedang diceritakan.
- **Selingan fullscreen** 3–4 dtk di dalam shot: perpindahan antarblok,
  shot statis ≥12 dtk tanpa perpindahan pasukan/lokasi, **dan sebagian
  shot war beraksi cerita sesudah kontak selesai, maks 3 dtk** (tembok
  jebol, kota jatuh, pemimpin tewas/tertangkap, pasukan kabur,
  perjanjian/menyerah). Ini melonggarkan aturan terkunci 2026-12-18 atas
  vonis eksplisit Skipper 2026-12-21. Selingan tidak menutupi kontak
  yang sedang berlangsung, pasukan, atau panah.
- **Tulisan singkat/quote pada selingan pembuka (aturan baru Skipper
  2026-12-21 11:07 WIB, berlaku ep2+):** selingan fullscreen pembuka
  blok — termasuk blok pertama tiap babak — disertai tulisan singkat
  di layar: nama peristiwa + tahun, atau quote singkat mengenai
  peristiwa itu bila ada quote terverifikasi sumbernya. Quote tidak
  dikarang; atribusi penulis/sumber wajib; cek masa berlaku untuk
  quote maupun tulisannya. Tulisan tidak menutupi subjek utama still,
  terbaca di 1280×720, huruf Alegreya selaras layout v6.5, durasi
  tampil mengikuti selingan (3–4 dtk; war beraksi maks 3 dtk). Babak
  tetap tanpa kartu babak tersendiri — tulisan ini menempel pada
  selingan pembuka blok pertama babak, bukan shot baru. Episode 1 apa
  adanya tanpa tulisan ini, tidak render ulang. Field shot plan
  `teks_selingan` (isi + sumber bila quote) wajib untuk selingan
  pembuka blok ep2+; gate + renderer engine sudah ada (2026-12-21):
  preflight ERROR bila selingan pembuka/teks_selingan/sumber quote
  hilang, engine menggambar teksnya selama selingan. Nama field gate
  ep2+ satu rumah di skill `atlas-chronicle-engine`
  §"Field gate episode 2+".
- **Jeda napas antarblok (aturan baru Skipper 2026-12-21 14:07 WIB,
  berlaku ep2+):** kata Skipper persis: "aku ingin ada aturan jeda
  napas. Jadi ketika full screen muncul. Kita ingin ada summary dari
  tiap block dan transisi ke blok selanjutnya. Jadi ada hening
  begitu". **Koreksi Skipper 2026-12-21 14:42 WIB:** "Ringkasan
  blok atau babak ini nanti di script dan boice overnya loh" —
  ringkasan blok/babak itu **ditulis di naskah dan diucapkan VO**,
  bukan hanya teks selingan di layar. Penjabaran Kowalski: selingan
  fullscreen di batas blok berfungsi **jeda napas** — baris naskah
  tersendiri di batas blok/babak yang diucapkan VO memuat ringkasan
  singkat blok/babak yang baru selesai + jembatan ke blok
  berikutnya, lalu **hening** singkat: narasi tidak menempel terus
  melintasi batas blok. Urutan usulan Kowalski, **belum dikunci
  Skipper**: ringkasan VO → hening singkat dengan quote+judul babak
  tampil → blok berikutnya (alternatif hening dulu baru ringkasan;
  vonis Skipper di tes Baghdad). Teks selingan tetap quote
  terverifikasi + judul babak (bullet pembeda di bawah); ringkasan
  tidak wajib jadi teks layar penuh, `teks_selingan` cukup penanda
  singkat summary+transisi bila perlu. Blok pertama episode/babak tidak punya blok
  sebelumnya: isinya jembatan masuk saja. BGM boleh mereda selama
  hening, tidak berhenti total kecuali memang dirancang begitu.
  **Durasi usulan Kowalski, bukan aturan Skipper:** total jeda napas
  ±3–5 dtk di batas blok, di luar durasi shot narasi — menunggu
  vonis mata/telinga Skipper di contact sheet/render tes Baghdad
  sebelum dianggap pas. Shot plan: field `jeda_napas_dtk` di baris
  pembuka blok mencatat durasi heningnya; preflight ep2+
  memperingatkan batas blok tanpa jeda napas (field kosong/nol).
  Tetap selingan fullscreen yang sudah ada — **bukan kartu babak
  tersendiri**; judul babak yang tampil di selingan ini diatur
  bullet pembeda di bawah (koreksi 14:41 WIB atas kalimat lama
  "tanpa judul babak di layar"). Episode 1 apa adanya, tidak
  render ulang untuk aturan ini.
- **Pembeda selingan jeda napas: quote + judul babak (aturan baru
  Skipper 2026-12-21 14:41 WIB, berlaku ep2+):** kata Skipper
  persis: "Beda full screen antar babak, antar blok dibandingkan
  dengan full screen atau still lain adalah adanya quote dan judul
  babak". Penjabaran Kowalski: selingan fullscreen antar-babak dan
  antar-blok (jeda napas di atas) dibedakan dari fullscreen/still
  lain oleh adanya **quote terverifikasi + judul babak yang
  tampil**, menempel di selingan yang sama bersama
  summary+transisi — bukan kartu babak terpisah. Ini mengoreksi
  aturan lama "tanpa judul babak di layar" khusus untuk selingan
  jeda napas ep2+: di antar-babak judul babak yang masuk wajib
  tampil; antar-blok dalam babak yang sama quote + penanda
  blok/babak sesuai konteks (judul babak tetap boleh tampil
  sebagai penanda struktur). Quote tetap wajib sumber terverifikasi
  + atribusi dan cek masa, tidak dikarang; bila tidak ada quote
  layak, tampil summary+transisi (+ judul babak) saja dan alasan
  tanpa quote dicatat di shot plan. Still fullscreen lain (war
  aksi cerita, shot statis panjang) **tidak** memakai
  quote+judul babak, supaya penonton membaca bedanya sebagai
  penanda struktur. Field shot plan: `quote`, `sumber_quote`
  (alias lama `teks_selingan_sumber` diterima), `judul_babak` di
  baris pembuka blok; preflight ep2+ memperingatkan selingan jeda
  napas tanpa quote (tanpa alasan tercatat) atau tanpa
  `judul_babak`, dan quote tanpa sumber tetap ERROR. Episode 1
  apa adanya.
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
  **Usulan Kowalski episode 2+, MENUNGGU vonis Skipper, belum
  dikunci:** hilangkan tumpukan — antarshot dalam arc yang sama
  **cut bersih** (0 dtk) atau fade ≤0,15 dtk (≤5 frame) tanpa dua
  peta terbaca bersamaan; kamera pan/zoom hanya untuk pindah
  arc/area jauh, satu gerak saja (pan ATAU zoom, bukan berurutan
  2,4 dtk), durasi usulan 0,8–1,2 dtk, dan selama gerak kamera
  peta yang tampil satu (crop kamera bergerak, bukan blend dua
  kanvas); selingan jeda napas tetap fade singkat usulan 0,2 dtk.
  Uji di contact sheet/klip tes Baghdad, vonis mata Skipper yang
  mengunci. Episode 1 apa adanya, tidak render ulang.
- **Vonis Skipper 2026-12-21 13:40 WIB — panel still kurang banyak:**
  "untuk still, ketika bukan full screen still, menurutku masih kurang
  banyak stillnya". Yang dinilai kurang adalah **panel still** (bukan
  selingan fullscreen): panel episode 1 terasa kurang banyak, jadi
  episode 2+ panel still harus **lebih banyak dari episode 1**.
  Patokan episode 1 (audit Code): 155 shot berpanel dari **335 shot
  Blok 1–21** (denominator audit panel; total episode **347 shot**
  termasuk 12 shot prolog — jangan menulis 155/347 untuk patokan
  ini), panel saja ±30% waktu layar, 2,59 kemunculan/menit, median
  jeda antar-panel 12 dtk; fullscreen 37 selingan = 3,8% waktu
  layar, jadi panel+selingan ep1 ±34% waktu layar. Episode 1 tetap apa adanya, tidak
  render ulang — vonis ini hanya menaikkan dosis panel episode 2+.
- **Ambang diagnosis, bukan gerbang angka (dinaikkan 2026-12-21
  sesudah vonis panel di atas):** angka berikut **usulan Kowalski,
  bukan aturan Skipper** — menunggu vonis mata Skipper di contact
  sheet episode 2 sebelum dianggap pas. Panel still muncul di
  mayoritas shot yang menyebut tempat/orang/benda konkret; target
  diagnosis **3,0–3,8 kemunculan panel/menit** per episode;
  **35–45% waktu layar panel+selingan** per episode (bukan panel
  saja — panel ep1 saja ±30%, panel+selingan ep1 ±34%, jadi batas
  bawah target hanya sedikit di atas total ep1; kenaikan rasa yang
  dituju terutama dari frekuensi panel dan lag kata kunci yang
  pendek, bukan dari %layar saja); per blok ≥20%
  kecuali blok ditandai `napas` dengan alasan (napas diletakkan
  sesudah puncak, bukan di puncaknya); jeda antar-panel **>45 dtk =
  peringatan** (usulan Kowalski), >90 dtk
  wajib field alasan di shot plan (`war-gerak-rutin`/`napas-sengaja`)
  — lint FAIL hanya bila alasan kosong; jarak antar-fullscreen
  ±45 dtk–5 menit. Diagnosis longgar: angka ini alat menilai rasa
  "panel jarang", bukan gerbang kaku dan bukan kuota yang memaksa
  panel ditambah demi angka.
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
- **Variasi tempat/peristiwa:** still dinilai dari variasi, bukan hanya
  jumlah. Jangan mengulang kota yang sama beruntun (pelajaran Blok 18:
  5 panel Samarkand terasa miskin still walau 10/19 shot berpanel).
  Ganti sebagian panel tempat berulang dengan tempat/peristiwa lain
  dalam arc yang sama.
- Still war tetap hanya aksi cerita dengan field `aksi_cerita` di shot
  plan (enum: tembok-jebol, kota-jatuh, pemimpin-tewas-tertangkap,
  pasukan-kabur, perjanjian-menyerah); gerak rutin tanpa still.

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
  sepertiga akhir episode. Kasus episode 1: Blok 20 terpanjang
  (289 dtk) diletakkan paling akhir sebelum epilog, dan kluster
  rencana dua front + silsilah Ferrand–Joan–Baldwin jatuh di menit
  52:41–53:53, berimpitan jeda antar-panel terpanjang — titik rawan
  skip tertinggi. Di kerangka, urutan blok diuji terhadap kurva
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
