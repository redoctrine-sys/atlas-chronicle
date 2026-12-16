# Data per shot terstruktur — pilot 1204 (prolog + Blok 2–21)

Diisi Muse atas keputusan Skipper 2026-12-16 ("Muse isi lalu code review"),
untuk di-review Claude Code. Blok 1 acuan: `SHOTS` di
`perakitan-akhir/render_blok01_v5_20261215.py`; struktur kunci sama persis
(cam/panel/caption/act/grey/hatch/pins/shields/route/legend/card/world),
ditambah `kode` per shot dan `catatan` hanya bila data belum pasti
(berawalan "belum pasti:").

- 21 file: `prolog.json` (12) + `blok02.json`–`blok21.json` (316) = 328 shot.
  (Blok 2–21 sendiri 316; prolog ikut diisi supaya genap 328 non-Blok 1.)
- `palet-polity.json`: warna wash kanonik se-episode (SPEC Blok 1 +
  harmonisasi; Southern Song hijau gelap 34,110,60 dan umber Ghurid
  150,98,58 terkunci). Warna pin = warna wash wilayahnya.
- Nama `act` memakai nama Cliopatria persis bila ada padanan; suku stepa
  dan beberapa lordship tidak ada di Cliopatria — nama jelas dipakai dan
  shot-nya ber-`catatan` belum pasti (mask perlu dibuat/dicek).
- Hatch hanya tanah sengketa. Rute hanya perjalanan nyata; shot dengan
  >1 panah memakai kunci tambahan `routes` (daftar [jenis, waypoint]).
- `panel='still'` mengikuti still yang terpasang/shotplan per blok;
  beberapa still stok/opsional belum terpasang di shot plan — lihat catatan.

- Shot war sebenarnya (Skipper, 2026-12-16): 22 shot `battle-penuh` di
  rencana shot kini `level: "war"` dengan lebar pandang 18–51 km (<150 km),
  berpusat di medan tempurnya — Konstantinopel 1204 B8-05–B8-10,
  Gaillard B10-02–B10-05, Adrianople B11-07–B11-13, Muret B19-12–B19-14,
  Bouvines B20-16–B20-17. Pin/shield digeser masuk bingkai war; pin di luar
  medan (NORMANDY di B10-05, CONSTANTINOPLE di B11-12, PARIS di B20-17)
  dicopot, rute tawanan B20-17 dipotong ke tepi bingkai arah Paris.
  Posisi shield/blok tetap skematis, bukan formasi historis persis.

- Blok `war` per shot war (2026-12-16, untuk drawer `war_v18.py` Claude Code):
  `site` {name, lon, lat} lokasi utama (kastil/kota; tidak ada shot medan
  saja di 22 shot ini, jadi semua terisi); `blocks` daftar blok
  pasukan/garnisun/armada/kamp, tiap blok {side, label, kind
  (army|garrison|fleet|camp), lon, lat, len_km, thick_km, ring_km
  (radius cincin garnisun, 0 bila bukan cincin), angle_deg (arah sumbu
  blok), color [r,g,b], schematic, source}; `arcs` garis kepung {side,
  lon, lat, r_km, from_deg, to_deg, color}; `labels` {text, lon, lat,
  dx_km, dy_km}; `contact` {lon, lat} titik kontak atau null;
  `schematic: true` + `source_note` per shot. Disposisi mengikuti sumber
  (Villehardouin/Clari untuk Konstantinopel/Adrianople; Gaillard di
  tikungan Seine Les Andelys; Simon di dalam Muret; Prancis di barat
  jembatan Marque menghadap timur di Bouvines, Ferrand utara, Otto
  tengah, Renaud selatan), posisi blok persisnya skematis. Ukuran blok
  1–5 km, muat di lebar pandang shot 18–51 km. Field di luar yang disebut
  Code (kind/angle_deg/color/schematic/source/contact/source_note) memakai
  nama jelas; Code menyesuaikan drawer-nya.
- Flag `movement: true` ditambah ke shot berute panah yang memang gerak:
  B10-05 dan B10-13 (permintaan Code), sekalian shot war berute
  B8-05/B8-07/B8-09/B20-17 supaya gate panah tidak gagal di sana.
