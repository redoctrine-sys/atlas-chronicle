# Butir 1 — Background Rel Fullscreen TERKUNCI (Skipper 2026-12-23 14:28 "Oke. Kunci")

Perintah Skipper 2026-12-23 14:25 WIB: "Kita buat sebagai contoh.
Background, contoh image dan aturan membuat backgroundnya."

Contoh acuan TERKUNCI: `background-baghdad-judul-episode.png` di folder ini
(= `background-rel-fullscreen-judul-episode-baghdad-20261223.png` yang
divonis Skipper "Oke. Kunci" 14:28), hasil generate ulang utuh judul
episode di dalam generate, tanpa tumpuk/patch code. Image acuan awal:
`media-generation-edit-the-first-image-remove-al-0-…webp`.
Satu sumber aturan aktif tetap `skills/map-timeline/ATURAN-AKTIF.md`
baris "Rel Fullscreen"; berkas ini rincian butir 1 saja.

## Spesifikasi kertas

- **Satu lembar kertas parchment utuh**, tepi sobekan/deckled,
  tekstur tan-sepia hangat seperti halaman buku lama.
- **Bukan buku terbelah di tengah** — tidak ada spine/lipatan/
  bayangan belahan vertikal di tengah frame.
- **Bukan putih bersih** — latar off-white klinis dilarang; kertas
  sekeluarga parchment peta kita.
- Tengah frame bersih dan cukup kosong: rel, still, leader line, dan
  caption kecil bawah still (tahun + small description dari script)
  adalah lapisan lain yang digambar engine di atasnya (tahun tidak di
  pita garis sejak 14:41–14:55).

## Judul episode

**ATURAN resmi (Skipper 2026-12-23 14:25: "Background kita sepakati ini. Tapi judulnya diganti dengan judul eps. Namun style, penataan dll sama dengan image ini" + "Jadikan aturan"):** background acuan disepakati; yang berubah per episode HANYA teks judul = judul episode dari data; style, penataan, posisi kiri atas, hierarki tipografi sama persis image acuan — judul besar serif, subjudul italic di bawahnya, garis ornamen + kompas kecil, baris kecil caps (`kicker_background`). Checklist butir 1 memeriksa judul_episode + kicker_background ada dan penataan hierarki acuan di hasil generate. Judul code Alegreya/patch **[DIGANTIKAN 2026-12-23 14:27]**.

- Judul di **kiri atas**, disesuaikan **judul episode dari data**
  (config `judul_episode`; Baghdad: "The World When Baghdad Fell
  (1251–1264)"), **di dalam generate ulang utuh** (sistem Skipper 2026-12-23 14:27: "Sistemnya juga generate ulang. Jangan di kamu tumpuk diatasnya"). DILARANG menumpuk/patch judul code di atas image generatif; font code judul background dicabut.
- Tiap episode background di-generate ulang dengan judul episode itu masuk prompt acuan. Judul episode lain tidak boleh pernah tampil.
- Subjudul tahun italic di bawah judul besar, garis ornamen + kompas kecil, baris kecil caps — semua di dalam generate, hierarki/style font sama persis acuan. Config wajib `background_judul` = `judul_episode` + `background_prompt` tercatat; checklist butir 1 memeriksanya.

## Peta dan kompas samar

- Peta dunia antik + kompas (rose) **samar** tercetak di parchment
  sebagai dekorasi background — cukup terbaca sebagai tekstur,
  tidak bersaing dengan rel/still di atasnya.
- Dekorasi tidak membawa label/klaim fakta yang harus diverifikasi;
  jangan jadikan peta background sebagai peta data.

## Larangan (gagal butir 1)

- Buku terbelah/spine di tengah; putih bersih.
- **Garis rel, still, leader line, caption (tahun + small
  description) ikut terbakar** di aset background — semuanya lapisan
  engine.
- Judul episode lain tampil; judul hanya dari teks bakar generatif
  tanpa judul config.
- Aset tidak tercatat manifest / basi menurut gate aset
  (`tools/cek_aset_basi.py`); placeholder tidak terkecuali.

## Ukuran dan rasio

- **16:9 landscape** menyesuaikan layar YouTube; contoh 2048×1152.
  Engine me-resize ke halaman PAGE_W×PAGE_H; sumber di bawah
  1920×1080 jangan dipakai final (zoom akan lunak).

## Cara membuat (prompt acuan)

Generate/edit dari acuan yang disetujui, satu perubahan per putaran:

> Edit the image: remove ALL colored rails, year numbers, still
> cards, leader lines, and captions. Keep only the fullscreen
> background: one single sheet of aged parchment paper with torn
> deckled edges, warm tan-sepia texture, no book spine, no center
> split. Keep the title top left in elegant serif, the faint
> antique world map sketch and compass rose printed subtly on the
> parchment. Empty clean parchment center ready for overlay.
> 16:9 landscape, warm, elegant.

Catat tiap generate di `log-usage.md` proyek (attempt, model,
kredit, hasil). Simpan hasil terpilih ke `contoh/` (atau folder
aset episode) sebagai PNG, lalu catat manifest:

```bash
python3 tools/cek_aset_basi.py catat --level lainnya \
  --terverifikasi "<siapa/kapan/bukti visual>" <background.png>
python3 tools/cek_aset_basi.py cek <background.png>
```

## Verifikasi — checklist butir 1 yang diperiksa engine

`rel_fullscreen_engine.py checklist` butir 1 **Background** lolos
hanya bila: `judul_episode` config tidak kosong, aset background
ada, dan lolos gate aset basi (tercatat manifest, sha cocok, tidak
lebih tua dari kunci relevan). Pemeriksaan visual manusia sebelum
catat: satu lembar utuh, bukan putih bersih, tanpa rel/still/angka
tahun terbakar, judul di dalam generate = judul episode, tanpa tumpukan code. Satu saja gagal = render final menolak.

## Larangan patch hingga background terhapus (Skipper 2026-12-23 15:13 WIB)

**DILARANG menumpuk/patch elemen di atas background/image generatif hingga background asli terhapus/tertutup** (penegasan Skipper 2026-12-23 15:13 WIB: "Aturan jangan menumpuk (patch) hingga background terhapus juga dicatat ya"): background terkunci tidak boleh ditimpa patch judul/elemen code; bila judul/elemen harus menyatu, generate ulang utuh. Patch judul/elemen code di atas background terkunci = GAGAL checklist butir 1, walau patch-nya rapi; jalan satu-satunya generate ulang utuh dengan judul/elemen di dalam generate.
