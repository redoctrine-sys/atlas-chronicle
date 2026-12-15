# Set image review peta 1204 v8 — 2026-12-15

Untuk review Skipper + Duet. Hapus/ganti sesudah direview. Menggantikan v7.

Keputusan Skipper: world berbeda tidak apa; utama region, taktis, war.
1. Region/taktis/war: satu DEM asli AWS Terrain Tiles (Terrarium/Mapzen) — elevasi, bukan gambar peta jadi, jadi TANPA label secara konstruksi. Tile zoom menyesuaikan skala: region z6, taktis z9, war z11 (panah Venesia–Zara z8). Hillshade multi-arah + tint hypsometric + tinta lereng dihitung sendiri; wash wilayah DI BAWAH bayangan relief supaya topo/topo terrain tetap tajam terbaca di semua level (v7 gagal: SR_50M pra-render pucat, wash di atas relief, topo tenggelam).
2. World beda: Natural Earth SR_50M relief polos seperti v7.
3. Border vektor Cliopatria 1204, supersample + Chaikin, di-clip ke kanvas. Peta dasar berlabel baked dilarang; hapus manual/patch = gagal.
4. Map datar bukan 3D; relief bertingkat hanya beda exaggeration, arah cahaya + palet sama.
5. Still bawah kiri 560x315, kertas sobek semua UI tanpa garis, panah hanya perjalanan, legenda satu maks 3 baris, logo pohon pinus vektor.

Atribusi DEM (wajib kartu kredit): Mapzen; Europe terrain data produced using Copernicus data and information funded by the European Union — EU-DEM layers; United States 3DEP and global GMTED2010 and SRTM terrain data courtesy of the U.S. Geological Survey; Global ETOPO1 terrain data U.S. National Oceanic and Atmospheric Administration.

Catatan jujur: tag Rouen/Venice masih rapat dengan panah titik; warna wash region masih pucat di dataran rendah; border Cliopatria kasar di zoom war.
