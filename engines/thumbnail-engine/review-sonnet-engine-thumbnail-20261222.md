Saya baru memeriksa hash dan membaca file serta gambar hasil. Pengecekan alpha border dan reproduksi engine ditolak izin eksekusi Python, jadi tidak saya jalankan ulang.

## Vonis
**Layak dipakai untuk ep1, tapi belum aman untuk episode baru.** Kesesuaian flow dan config bagus. Engine hanya menumpuk dua layer, dan ini sesuai flow Skipper. Celahnya ada di episode baru: teks tahun/kota dan shield di border tidak bisa diganti oleh engine, dan skrip map terkunci ke ep1.

## Yang terverifikasi
- Semua sha256 di README dan config cocok dengan file: border `0349a7fc…`, map `0f1ebc0a…`, result final `4cdeddff…`, cek320 `552c6d9d…`, cek320 map `bfacab87…`.
- Ukuran result final 556147 byte dan cek320 43791 byte, sesuai config.
- Kode engine sesuai flow Skipper:
  - source 1 yang bukan 1280×720 ditolak, tidak diskala;
  - source 2 di-crop tengah (tidak gepeng);
  - compose memakai `alpha_composite(bottom, top)`, JPEG q95;
  - tidak ada masking kotak atau brush.
- Parameter map di JSON sama dengan `render_map_thumbnail_terkunci.py`. Itu mencakup zoom 33,3° (1,4 × 23,77°), tanpa wash, tanpa shield, cream, tekstur keras, font samar alpha 168, titik gold, dan bulat merah r=46 di 2560 (46px di 1280).
- Edit border gold→outline cream dicatat BATAL di README engine dan skill. Tidak ada aset kandidatnya, hanya preview-cream (latar preview biasa).
- Dari gambar final dan cek320: tahun 1204, "Constantinople", dan bulat merah terbaca di 320px.

## Temuan wajib diperbaiki (fakta)
1. **Tahun, judul, dan shield menempel di PNG border.** Teks "1204 / THE WORLD WHEN CONSTANTINOPLE FELL" dan enam shield sudah menjadi bagian aset. Dokumen bilang "teks diganti per episode", tapi engine tidak punya mekanisme itu. Perintah "episode baru" di README (`--bottom` saja) akan menghasilkan thumbnail ep2 bertuliskan 1204 dan shield ep1.
2. **Shield tidak sesuai klaim.** Dokumen menyebut "shield power negara yang dibahas". Gambar menunjukkan enam shield (Bizantium, Bulgaria, Venesia, dan lain-lain), plus perisai singa biru di tangan tokoh kiri. Rumusan dokumen dan isi aset belum sinkron, dan belum ada keputusan Skipper tentang aturan untuk ep2.
3. **Skrip map terkunci ke ep1.**
   - Pusat, label, daftar kota, dan "Constantinople" ditulis langsung di kode.
   - Jalur absolut `/home/hatch/...` dan path output aset terkunci tertulis di kode.
   - Tidak ada argumen CLI.
   - Skrip memakai `SystemExit` kecuali `THUMBNAIL_MAP_FORCE=1`. Dengan FORCE, skrip menimpa aset terkunci ep1 (path output hardcoded). Guard-nya juga baru muncul setelah render selesai.
4. **Skill tidak konsisten.** Bagian Aturan thumbnail masih memuat aturan lama: "gambar kota terbakar fokus tunggal" dan "font sans modern". Di bawahnya ada kalimat "digantikan flow border+map", tapi bullet lama tidak dihapus. Akibatnya ada dua aturan yang bertentangan. Rujukan skill ke file lain memakai path absolut.
5. **Teks menutupi label map.** "1204" menimpa label "Thessalonica", dan blok judul menempel di "BYZANTINE EMPIRE". Ini kelemahan visual ep1 yang ikut terkunci.

## Gap hardcoded untuk episode baru
- Tahun, judul, shield, dan kota ada di PNG, bukan parameter.
- Skrip map: pusat, zoom, label, kota, dan kota peristiwa ada di kode.
- Engine hanya memeriksa `alpha` di satu piksel tengah (lihat bagian cek di bawah).
- Hash border tidak diverifikasi saat compose. `--top` apa pun yang lolos 1280×720 diterima, termasuk border yang belum divonis.
- `--contoh-terkunci` memakai map ep1. Tidak ada peringatan jika `--bottom` dipakai bersama border ep1.
- Dependensi ke engine map, cache terrarium, dan font memakai path absolut. Tidak ada pengecekan bila path hilang.

## Risiko
- Upload thumbnail dengan tahun atau shield salah (risiko tertinggi).
- Map terkunci tertimpa tidak sengaja lewat FORCE.
- Aturan thumbnail lama dan baru saling bertabrakan, jadi sesi berikutnya bisa mengikuti yang salah.
- Label "BYZANTINE EMPIRE" di peta 1204 patut dicek ulang secara historis, karena itu tahun jatuhnya kota. Ini bukan bagian dari cek kesesuaian, hanya catatan.
- Cek "edge tertutup border" hanya ada di dokumen, bukan di kode. Saya juga belum mengecek apakah semua tepi alpha border opak.

## Saran
1. Beri engine mode `--episode <config>` atau pisahkan teks tahun/judul sebagai layer sendiri, agar border bersih bisa dipakai ulang. Atau, minimal, buat `--top` wajib untuk episode selain ep1, dan tolak border ep1 bila `--bottom` bukan contoh ep1.
2. Cek sha256 border terhadap config, dan bila beda minta flag eksplisit.
3. Ubah skrip map menjadi parameter (config per episode, `--out`). Hapus guard FORCE dan tulis ke folder episode, bukan ke aset terkunci.
4. Putuskan dengan Skipper aturan shield: satu negara atau deretan beberapa. Lalu perbarui README border dan skill dengan aturan yang sama.
5. Rapikan skill: hapus atau tandai usang bullet lama, dan ubah path absolut menjadi relatif.
6. Tambahkan cek otomatis: alpha tepi border opak, dan teks tidak menimpa label peristiwa.

Tidak ada file yang saya ubah.
