# Set review peta 1204 — regenerasi region / taktis / war (v15)

Tiga frame 1280×720 (peta 1120×622 + rel tahun + band subtitle): `region_1204.jpg`,
`tactical_1204.jpg`, `war_1204.jpg`; `sheet-1204.jpg` = ketiganya ditumpuk.
Peta dunia v4 tidak disentuh. Set lama `referensi-terkunci` DITOLAK Skipper 2026-12-16, diarsip di `docs/arsip/review-image/referensi-v12-ditolak/`; v15 diarsip di `docs/arsip/review-image/map-regen-1204-v15/`.

## Satu pipeline, gain per level

Catatan 2026-12-23: salinan `scripts/calib.json`, `calib_war.json`,
`views.py`, `engine.py`, `symbols.py` yang identik dengan rumah
kanoniknya (`engines/atlas-chronicle-1204/engine-block/mapstyle/` dan
set terkunci `review-image/map-regen-1204-v17/`) dihapus atas perintah
Skipper (duplikat); rujukan `scripts/...` di bawah adalah riwayat v15.

Satu builder (`scripts/engine.py`, `kit.py`): DEM Terrarium saja, hillshade
multi-arah, laut = kertas, wash cat-air di bawah bayangan relief, font Alegreya
(satu keluarga untuk semua level), satu aturan wash + satu palet polity.
Yang beda per level: zoom, **gain relief**, palet tanah, dan lapisan informasi.

| Level | Tile | Gain | Palet darat | Relief (metrik v14*) | Target |
|---|---|---|---|---|---|
| Region | z6 | 0,34 | sage (hijau, ikut world v4) | **3,22** | 3–6 ✔ |
| Taktis | z9 | 0,79 | beige-abu, L* 79 / C* 12 | **15,99** | 14–18 ✔ |
| War | z11 | 0,78 | beige-abu, L* 79,0 / C* 12,0 | **12,0** | 18–22 ✘ (lihat catatan) |

\* Metrik review v14 tidak ada di repo; definisi yang dipakai di sini:
hillshade 8-bit = `clip(128 × faktor_bayangan, 0, 255)`, dibagi patch 32×32 px
(frame akhir), hanya patch ≥ 90 % darat, nilai = **median std per patch**
(`kit.measure_relief`). L*/C* = rerata CIELAB piksel darat basis (tanpa wash/simbol).

**Catatan war:** relief war sengaja diturunkan ke ±12 (di bawah gate 18–22) atas
instruksi revisi terakhir ("relief dilemahkan, simbol medan yang membawa topo").
Kalau gate 18–22 tetap berlaku, ubah `gain` di `scripts/calib_war.json` (≈1,3) dan
build ulang; simbol medan tetap jalan.

## Isi per peta

- **Region** (acuan: region + Blok1): wash semua polity Cliopatria 1204, label
  spasi renggang, chip tahun, perisai pihak, rute armada Venesia–Zara–
  Konstantinopel **0 sampel darat** (selat Dardanella dibuka 4 px sebagai
  generalisasi kartografis; titik rute digeser ke tengah perairan), legenda 3 baris.
- **Taktis** (acuan: Tannenberg + Athel + Seine): tanpa kompas dan tanpa starburst;
  judul teks polos; legenda kecil 2 baris; panah melengkung berlabel satuan +
  tanggal ("French royal army · 1203"); arsir tanah sengketa (Normandia).
- **War** (acuan: Meadow + Quebec + Gaillard): Seine dicocokkan ke lantai lembah
  DEM (jalur biaya-minimum, garis Natural Earth hanya pemandu); lapisan simbol
  medan ilustratif (hachure lereng, gugus pohon, batu tebing, tekstur padang
  banjir, riak tepi sungai); logo kastil bulat (sama dengan war sebelumnya);
  formasi pletonnya = kotak-kotak kecil terpisah berjeda, grid tiap blok
  berorientasi sepanjang garis depan (Prancis 6 blok, garnisun 4 blok); dua panah
  gerak tebal berlabel (pasukan Philip II 1203; upaya bantuan Sep 1203); legenda
  ringkas + kompas. Tanpa wash bangsa (kunci Gaillard).

## Catatan jujur / batas data

- **Batas Normandia = perkiraan.** Poligon Normandia diambil dari lima
  departemen modern (Manche, Calvados, Orne, Eure, Seine-Maritime; Natural
  Earth admin-1), bukan batas 1204. Cliopatria 1204 menaruh seluruh Normandia di
  bawah Angevin Empire dan tidak punya poligon Normandia sendiri. Arsir
  sengketa dan garis putus-putus perbatasan Normandia–Vexin di war memakai
  batas modern ini. Polity Cliopatria berawalan "(" (payung komposit) dilewati.
- Simbol medan war (pohon, batu, hachure, padang) **prosedural dari kemiringan
  dan tinggi-di-atas-lantai DEM, bukan data tutupan lahan**; posisi pohon/hutan
  ilustratif. Jalan "from Paris", garis kepungan, garis pertahanan, dan posisi
  blok pasukan **skematik, belum bersumber** (jumlah blok 6/4 mengikuti aturan
  3–8 per pihak, bukan angka pasukan bersumber).
- Panah war hanya untuk gerak yang disebut sumber umum (Philip II tiba di
  Les Andelys 1203; upaya bantuan Sep 1203). Rute panah mengikuti koridor
  lembah, bukan jalur terdokumentasi.
- Pelabuhan (jangkar), Caen/Rouen dan lokasi kota adalah penanda umum.

## Atribusi (wajib)

- **Elevasi (Terrarium):** Mapzen; Europe terrain data produced using Copernicus
  data and information funded by the European Union — EU-DEM layers; United
  States 3DEP and global GMTED2010 and SRTM terrain data courtesy of the U.S.
  Geological Survey; Global ETOPO1 terrain data U.S. National Oceanic and
  Atmospheric Administration. Tile: AWS Terrain Tiles (Terrarium).
- **Batas historis:** Cliopatria, Seshat Global History Databank, CC BY 4.0.
- **Sungai dan batas admin modern:** Natural Earth (public domain).
- **Font:** Alegreya / Alegreya SC (SIL OFL 1.1), diunduh dari google/fonts;
  tidak disertakan di repo.

## Menjalankan ulang

`scripts/` butuh: tile Terrarium (`terrarium/{z}/{x}/{y}.png`; z6 x29–40 y21–27,
z9 x253–262 y171–178, z11 x1027–1036 y698–704), `clio1204.json` (Cliopatria
disaring FromYear ≤ 1204 ≤ ToYear), `ne_10m_rivers_lake_centerlines.geojson`,
`ne_10m_admin_1_states_provinces.geojson`, dan font Alegreya (`Alegreya-VF.ttf`,
`Alegreya-Italic-VF.ttf`, `AlegreyaSC-Bold.ttf`). Atur lewat env var `MAP_DATA`
(geojson + font), `MAP_TILES`, `MAP_OUT`, lalu:

```
python -I build_region.py ; python -I build_tactical.py ; python -I build_war.py
```

`calib.py` menghitung ulang gain/palet taktis (`calib.json`); war memakai
`calib_war.json` (dihapus = dihitung ulang otomatis ke relief ±12, L* 79, C* 12).
Dependensi: numpy, scipy, opencv-python, Pillow, shapely.
