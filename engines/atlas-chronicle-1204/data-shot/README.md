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
