# peta/

Data batas untuk engine-block lewat `ASSET_ROOT/peta/` (renderer Blok 1
lama `render_blok01_v5` sudah riwayat, diarsip di `docs/arsip/engines-lama/`):

- `ne_110m_land.geojson` — salinan kanonik di `engines/atlas-chronicle-1204/peta/ne_110m_land.geojson` (duplikat identik di sini dihapus 2026-12-21); salin ke ASSET_ROOT/peta/ saat membangun pohon aset.
- `cliopatria.geojson.zip` (45 MB) — unzip dulu menjadi `peta/cliopatria.geojson` (170 MB). File mentahnya melebihi batas 100 MB per file GitHub, jadi yang di-push versi zip-nya; isinya file yang sama persis.

```
cd peta && unzip cliopatria.geojson.zip
```
