# data episode 2

Data episode dibuat baru untuk ep2; jangan menyalin data ep1.
Tidak ada kata VO di folder ini.

## `api-prolog.json`

11 api terkumpul prolog, urut menurut kemunculan pertama di
`../data-shot/prolog.json` (`id`, `urutan`, `beat_pertama`, `ukuran`
sama semua; Baghdad tidak dibesarkan). Status mati/redup/nyala **tidak
ditulis di sini**, melainkan dihitung dari urutan beat. Sicily hanya
label, bukan api. Api ke-12 ditolak validasi.

`lonlat_status: repo` = ada sumber repo. `kandidat` = titik dari
`peta/api_world.py` TEMPAT (pengetahuan umum pelaksana, belum diverifikasi
ke sumber): stepa barat (wakil Sarai), Persia (Alamut), Tunis, Castile
(Toledo), India selatan (Madurai), Novgorod, Diaoyu. Tidak ada lagi
`lonlat: null`. Posisi di layar harus dihitung dengan proyeksi renderer.

## `buku-janji.json`

Hanya satu janji: Salé, ditanam di B7-17, dibayar di B18-11
(`tanam`, `bayar`, `benda`, `berubah`). Janji lain belum ditambahkan.

## Tes

    python3 engines/atlas-chronicle-1204/engine-block/tools/test_beat.py
    python3 engines/atlas-chronicle-1258/engine-block/tools/test_siapkan_prolog.py
