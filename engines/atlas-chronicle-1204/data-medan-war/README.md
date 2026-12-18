# Data medan peta perang 1204 (jalan, hutan, bukit, jembatan)

Aturan Skipper 2026-12-17: hanya fitur yang berperan dalam cerita/gerak pasukan,
setiap fitur bersumber sejarah, hutan bukan dari tutupan lahan modern, bukit cukup
label di atas DEM Terrarium engine (tidak ada data ketinggian baru). Sedikit tapi
bersumber, bukan katalog. Lapisan gambarnya ditambah Code sesudah render final
prolog + Blok 1; folder ini hanya data, engine/config/data-shot tidak diubah.

Format: GeoJSON FeatureCollection per blok. Properties per fitur: `id`, `nama`,
`jenis` (jalan/hutan/bukit/jembatan), `peran_cerita`, `sumber`, `certainty`,
`catatan`, `shots`. Koordinat garis/poligon skematis mengikuti rute/kawasan yang
disebut sumber; yang tidak pasti ditandai di `certainty`.

## Blok 8 — Konstantinopel (B8-05–10) — 1 fitur
- Bukit Blachernae–Petrion (label DEM): tenda kaisar di bukit luar Petrion,
  serangan kapal ke tembok Golden Horn di bawahnya. Sumber: Villehardouin,
  Clari, Choniates; Pears (1885).
- Sengaja kosong: jalan (serangan dari kapal), hutan (tidak ada sumber),
  jembatan kepala Golden Horn (peristiwa Juli 1203, di luar shot ini).

## Blok 10 — Château Gaillard (B10-02–05) — 3 fitur
- Punggung kapur Gaillard (label DEM, ±90 m di atas Seine; plateau tenggara
  lebih tinggi = tempat mesin Prancis). Sumber: William the Breton, *Philippide*.
- Jembatan pulau Petit-Andely / jembatan perahu Philip (garis skematis):
  bantuan perahu John gagal memutusnya karena pasang. Sumber: *Philippide*.
- Jalan Seine ke Rouen (skematis): bantuan darat John; jalan terbuka sesudah
  kastel jatuh (B10-05).
- Sengaja kosong: hutan (tidak disebut berperan).

## Blok 11 — Adrianople (B11-07–13) — 3 fitur
- Via Militaris (jalan Romawi Belgrade–Adrianople–Konstantinopel; **bukan**
  Via Egnatia). Sumber rute: Itinerarium Antonini/Tabula Peutingeriana;
  mundur ke Rodosto: Villehardouin.
- Hutan teduh & jurang ambush Kaloyan (poligon skematis, **tidak pasti**):
  Choniates menyebut jurang, dataran tinggi, "hutan teduh"; lokasi ambush
  diperdebatkan (utara Adrianople dekat Vukelon / meander Tundzha), pengejaran
  Cuman 2 league ≈ 7–9 km menurut Villehardouin.
- Dataran tinggi ambush (label DEM, mengikuti poligon di atas, tidak pasti).

## Blok 19 — Muret (B19-12–14) — 3 fitur
- Jembatan Louge: serangan gerbang utara lewat jembatan sempit dipukul mundur.
  Sumber: Peter of les Vaux-de-Cernay; *Song of the Albigensian Crusade*;
  Delpech (1878).
- Jembatan Garonne: Simon masuk malam 11 Sep; piagam pendirian 1203 dikutip
  Delpech (1878).
- Jalan Muret–Toulouse tepi Garonne (skematis): datang/kaburnya sekutu.
- Sengaja kosong: hutan (tidak ada sumber); label bukit (kastel di pertemuan
  Louge–Garonne, DEM cukup). Rawa Pesquies di utara disebut sumber — itu rawa,
  bukan hutan; tampilkan lewat lapisan sungai/rawa engine bila ada.

## Blok 20 — Bouvines (B20-16–17) — 3 fitur
- Jalan Romawi Tournai–Bouvines–Lille (Chaussée Brunehaut, aslinya
  Seclin–Tournai): poros mundur Philip. Sumber: William the Breton, *Gesta
  Philippi Augusti*/*Philippide* (saksi mata); Barthélemy (2018).
- Jembatan Bouvines di atas Marque: jalan mundur satu-satunya, dijaga 150
  sersan; rawa Marque di belakang Prancis. Sumber: William the Breton;
  *Relatio Marchianensis*.
- Hutan di timur medan (poligon skematis, **tidak pasti**): rekonstruksi
  Barthélemy (2018) — sekutu muncul/memanjat lewat hutan. Boleh dihapus bila
  vonis mata menolak; jalan + jembatan sudah cukup.
- Sengaja kosong: label bukit (plateau Mélantois rendah, DEM cukup).

## Yang tidak pasti (ringkas)
Lokasi ambush Adrianople + hutan/jurangnya; hutan timur Bouvines; garis persis
jembatan perahu Gaillard dan semua garis jalan (rute pasti, garis skematis);
titik label bukit Blachernae–Petrion dan jembatan Muret (kawasan pasti).

## Keputusan M5 (2026-12-17): 3 fitur tidak pasti DIPERTAHANKAN semua
- Hutan/jurang Adrianople: Choniates (primer) menyebut jurang + hutan teduh
  sebagai tempat sembunyi; lokasi persis diperdebatkan (Vukelon/meander
  Tundzha, tanpa bukti konklusif) — poligon skematis berlabel tidak pasti.
- Hutan timur Bouvines: rekonstruksi Barthélemy (2018) via resensi
  Francia-Recensio 2018-3 — koalisi muncul dari hutan dan terentang di
  dalamnya; dipertahankan berlabel rekonstruksi, boleh dikeluarkan bila
  vonis mata menolak.
- Jembatan perahu Gaillard: William the Breton (saksi mata) — jembatan
  perahu pasti, garis skematis di Pulau Andely; bantuan perahu John gagal
  karena terlambat (arus/pasang + muatan), bukan pasang saja.

## Tinjauan aturan cerita (Skipper, 2026-12-18)

Aturan: "Untuk landscape. Aturan harus ada adalah ketika itu mempengaruhi cerita" — sungai/jalan/hutan/bukit hanya digambar kalau berperan dalam cerita. Tiga fitur belum pasti DIBUANG (nonaktif `aktif:false`, file tidak dihapus): hutan Adrianople (+ label dataran tinggi ambush yang mengikutinya), hutan Bouvines, garis jembatan perahu Gaillard. Tanpa tanda (?) di layar.

Tersisa 9 fitur aktif, semua berperan: bukit Blachernae–Petrion (B8), punggung kapur Gaillard + jalan Rouen (B10), Via Militaris (B11), jembatan Louge + jembatan Garonne + jalan Toulouse (B19), jalan Romawi Lille + jembatan Bouvines (B20). Alasan per fitur ada di `alasan_keputusan` tiap geojson; label layar Inggris di `label_en`.

## Koreksi aturan landscape (Skipper, 2026-12-18 10.11 WIB)

"Kamu salah tentang aturan landscape. Maksudnya ga gitu. Landscape tetap harus ada. Apapun yang terjadi. Apalagi ketika itu mempengaruhi cerita."

Lapisan medan SELALU ada di war map. Fitur yang mempengaruhi cerita wajib ada dan paling jelas (`tingkat_tampilan: utama`); fitur lain tetap digambar sebagai latar lebih tenang (`latar`). Yang dibuang hanya tiga fitur belum pasti: hutan Adrianople, hutan Bouvines, garis jembatan perahu Gaillard. Label dataran tinggi ambush Adrianople dinyalakan lagi sebagai utama. Kini 10 fitur utama aktif.

### Usulan medan latar (untuk disepakati dengan Code)

Data sekarang hanya fitur cerita, jadi latar ditambah prosedural dari data yang sudah ada di engine, tanpa mengklaim tutupan lahan historis persis:
1. Sungai: Natural Earth yang sudah dipakai tactical/war, alpha rendah, tanpa label kecuali sungai cerita.
2. Bukit/pegunungan: DEM Terrarium yang sudah jadi relief + glyph bukit/gunung sym16 di lereng curam, alpha latar, menjauhi tag/pin/pasukan (avoid/pins).
3. Hutan latar: scatter pohon ilustratif war_v18 yang sudah ada, dibatasi mask darat (gate laut-jadi-darat Code), kepadatan rendah, tanpa poligon bernama — bukan klaim hutan historis.
4. Jalan utama: hanya jalan bersumber (Via Militaris, Chaussée Brunehaut, dsb) sebagai utama; jalan latar lain tidak digambar supaya tidak mengarang rute.
Gate: latar tidak menimpa tag/pin/pasukan/kontak, 0 px di laut, alpha latar < utama.
