# Credits manifest — format untuk Code (adegan credit + gate)

Manifest episode: `credits-manifest.json` di folder ini (skema `credits-manifest/1`).
Dipilih JSON, bukan YAML, supaya gate bisa membacanya mesin tanpa parser YAML —
sejalan dengan `audio-final/bgm-penempatan-episode.json`. `episode-1204.yaml`
tetap kontrak config manusia; manifest ini kontrak kredit mesin.

## Skema

```json
{
  "skema": "credits-manifest/1",
  "episode": "<judul episode>",
  "dibuat": "YYYY-MM-DD",
  "aset": [
    {
      "id": "musik-bgm02",
      "jenis": "data peta | DEM/elevasi | musik | font | still | aset lain",
      "nama": "nama aset + pencipta",
      "sumber": "URL/penerbit asal aset",
      "lisensi": "nama lisensi persis",
      "lisensi_url": "URL teks lisensi, atau null",
      "atribusi": "teks atribusi WAJIB persis seperti harus tampil, atau null bila tidak wajib",
      "dipakai_di": "di mana aset tampil di episode",
      "status": "jelas | belum-jelas",
      "catatan": "bukti/keraguan; wajib diisi bila status belum-jelas"
    }
  ]
}
```

Field wajib per aset: `id`, `jenis`, `nama`, `sumber`, `lisensi`, `atribusi`
(boleh `null` hanya bila lisensi memang tidak mewajibkan atribusi), `dipakai_di`,
`status`. `id` unik, stabil, huruf kecil tanda hubung.

## Usulan cek gate (Code memasang di engine)

Render final GAGAL (exit nonzero, sebut id asetnya) bila salah satu:

1. Aset yang terpakai render (data peta, DEM, trek BGM di config audio, font,
   still, SFX, VO) tidak punya entri di manifest.
2. Entri aset terpakai berstatus `belum-jelas`.
3. Entri berlisensi atribusi-wajib (mis. CC BY) tapi `atribusi` kosong/null.
4. Teks `atribusi` entri terpakai tidak muncul di kartu kredit penutup yang
   dirender adegan credit (cek string persis, boleh beda baris/whitespace).

Render pratinjau/gate blok boleh jalan dengan peringatan; yang ditahan hanya
render final episode dan publikasi.

## Adegan credit

- Kartu kredit penutup menampilkan `atribusi` semua entri terpakai yang tidak
  null, dikelompokkan per `jenis` (Musik, Data peta, Elevasi, Font, Gambar).
- Teks yang sama masuk deskripsi video saat upload (blok atribusi), ditambah
  pengungkapan "Altered or synthetic content".
- Entri `atribusi: null` (milik produksi, OFL tanpa kewajiban tampil) boleh
  ditampilkan sebagai kredit sukarela, tidak wajib.
