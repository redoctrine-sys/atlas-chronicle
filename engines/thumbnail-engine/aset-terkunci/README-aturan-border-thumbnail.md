# Border Thumbnail Terkunci — Reference & Aset Wajib (Skipper, 2026-12-22)

Kata Skipper 2026-12-22 07:55 WIB: "Simpan contoh border ini. Nanti
ketika regenerate thumbnail eps baru. Jadikan ini reference dan aset
wajib."

## Aset wajib
- `border-thumbnail-terkunci-20261222.png` — PNG RGBA 1280×720, tengah
  transparan (alpha tengah 0 terverifikasi), sha256
  `0349a7fc110bc6b4c9d724d0459e48716abea4673db32b64005379b54d5fb6cf`.
- `border-thumbnail-terkunci-preview-cream-20261222.jpg` — preview di
  atas cream, untuk vonis mata.
- `border-thumbnail-terkunci-preview-checker-20261222.jpg` — bukti
  transparansi tengah.
- Asal: `thumbnail-border-orang-kecil-transparan-20261222.png` di
  `~/workspace/your_files/` (border floral offset −30, castle atas
  kecil, orang kiri bawah kecil, border atas ramping, shield power
  negara di bawah dipepetkan kiri tanpa shield kompas, font kiri
  bawah). Digenerate baru dari awal mengikuti scale/model yang dipilih
  Skipper — bukan image lama yang dihapus fill tengahnya, bukan border
  digambar ulang kode (versi kode dibatalkan Skipper: "Kok bordernya
  beda??").

## Flow engine thumbnail: 2 source terkunci (kata Skipper)
Engine menerima 2 source yang telah dikunci:
1. **Border + font = LAYER ATAS** — aset wajib di atas, apa adanya.
   Tidak digambar ulang, tidak diskala gepeng, desain/proporsi tidak
   diubah. Untuk episode baru, teks tahun/kota pada font diganti
   mengikuti episode; model, posisi, dan ukuran border tetap.
2. **Still/map = LAYER BAWAH** — full-bleed memenuhi frame 1280×720,
   crop tengah bila rasio beda, tidak diskala gepeng. Edge still/map
   dibatasi/ditutup border di atasnya.
- Tidak ada masking kotak: still/map tidak ditempel sebagai kotak di
  dalam border, dan tidak di-brush/mask di atas gambar jadi.
- Map thumbnail dirender dari engine map khusus thumbnail (base map
  tanpa wash border colour, titik kota lain gold, kota peristiwa bulat merah kecil, cream
  grading) — bukan hasil brush di atas thumbnail lama.
- Shield power di bawah harus shield negara yang dibahas episode itu,
  dicek kebenarannya, bukan shield generik.
- Cek akhir 320×180: tahun dan nama kota terbaca.
- Thumbnail dikunci per episode sebelum upload; vonis mata Skipper.
  Tidak upload tanpa perintah eksplisit Skipper.

## Engine
- Script: `~/workspace/produksi-1258/thumbnail-engine/thumbnail_engine.py`
- Compose: `python3 thumbnail_engine.py --bottom <still/map> --out <jpg/png>`
- Aturan ini juga dicatat di skill `story-and-shots` §Aturan thumbnail.

Map source 2 juga syarat terkunci tersendiri: lihat `README-aturan-map-thumbnail.md` + `config-map-thumbnail-terkunci-20261222.json` di folder ini.
