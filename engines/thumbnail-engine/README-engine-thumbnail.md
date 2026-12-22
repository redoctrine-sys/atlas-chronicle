# Engine Thumbnail Atlas Chronicle — Flow Border + Map (TERKUNCI)

Kata Skipper 2026-12-22 08:22 WIB, sesudah border dan map ditumpuk:
"Oke. Simpan flow ini sebagai engine."

## Flow wajib: 2 source terkunci

Engine menerima 2 source yang telah dikunci:

1. **Source 1 — border + font = LAYER ATAS.**
   Aset wajib `aset-terkunci/border-thumbnail-terkunci-20261222.png`
   (RGBA 1280×720, tengah transparan, sha256 `0349a7fc…`). Apa adanya:
   tidak digambar ulang kode ("Kok bordernya beda??"), bukan image lama
   yang dihapus fill tengahnya, tidak diskala gepeng — engine menolak
   source 1 yang ukurannya bukan tepat 1280×720. Untuk episode baru,
   border diregenerate mengikuti reference/scale/model ini, teks
   tahun/kota diganti per episode, shield power di bawah = shield
   negara yang dibahas episode itu dan dicek kebenarannya (bukan
   generik, tanpa shield kompas).
2. **Source 2 — still/map = LAYER BAWAH.**
   Full-bleed memenuhi frame 1280×720; rasio beda di-crop tengah,
   tidak gepeng. Edge still/map dibatasi/ditutup border di atasnya.
   Map adalah salah satu syarat terkunci tersendiri (config lengkap
   skala/colouring/font/simbol di
   `aset-terkunci/config-map-thumbnail-terkunci-20261222.json`,
   aturan di `aset-terkunci/README-aturan-map-thumbnail.md`):
   base region map engine zoom out ±1,4× view region 2000 km,
   tanpa wash/border colour wilayah, tanpa shield di map, cream
   grading, tekstur dikeraskan, font hanya kota peristiwa tegas dan
   font lain samar tengah, titik kota lain gold, kota peristiwa
   bulat merah kecil diameter 46px. Map dinilai **tanpa border dulu**.

**Compose** = `alpha_composite(source2, source1)`, JPEG quality 95.
Tidak ada masking kotak (still/map tidak ditempel sebagai kotak di
dalam border) dan tidak brush/mask di atas gambar jadi.

## Pakai

```bash
cd ~/workspace/produksi-1258/thumbnail-engine

# Reproduksi contoh terkunci ep1 (identik byte-per-byte):
python3 thumbnail_engine.py --contoh-terkunci \
  --out final.jpg --cek320 cek.jpg --verifikasi

# Episode baru: border WAJIB diregenerate (teks tahun/kota + shield
# menempel di PNG, engine tidak bisa menggantinya) dan divonis Skipper:
python3 thumbnail_engine.py --top <border-baru-1280x720.png> \
  --bottom <still/map-baru> --out final.jpg --cek320 cek.jpg
# Border ep1 + bottom lain ditolak engine kecuali --izinkan-border-ep1.
```

## File

- `thumbnail_engine.py` — script compose 2 source.
- `aset-terkunci/config-engine-thumbnail-terkunci-20261222.json` —
  config engine: source 1, source 2, compose, hasil contoh, cek wajib.
- `aset-terkunci/border-thumbnail-terkunci-20261222.png` + preview
  cream/checker + `README-aturan-border-thumbnail.md`.
- `aset-terkunci/map-thumbnail-syarat-zoom-out-bulat-kecil20-20261222.jpg`
  + cek320 + `config-map-thumbnail-terkunci-20261222.json` +
  `render_map_thumbnail_terkunci.py` + `README-aturan-map-thumbnail.md`.
- **Result contoh ep1 tersimpan di aset terkunci** (Skipper 2026-12-22
  08:28 WIB: "Kalau udah ini juga disimpan sebagai result"):
  `aset-terkunci/result-thumbnail-border-map-terkunci-final-20261222.jpg`
  (1280×720, sha256
  `4cdeddff4151975ec240bf051d2728e7ca0fc871ca8fe981c197bb3978e11d23`) +
  `aset-terkunci/result-thumbnail-border-map-terkunci-cek320-20261222.jpg`
  (320×180, sha256
  `552c6d9d05119e45dbf36fe40bd255a718c3e551f9442cbe8357e9438c173ec2`).
  Hash juga tercatat di config engine. `cmp` result vs asal di
  `~/workspace/your_files/` identik byte-per-byte, dan reproduksi
  engine `--contoh-terkunci` vs result identik byte-per-byte untuk
  final dan cek320 (terverifikasi ulang 2026-12-22).

## Cek wajib

- Source 1 tepat 1280×720 RGBA, alpha tengah 0.
- Source 2 full-bleed, edge tertutup border, tanpa masking kotak.
- Cek 320×180: tahun, nama kota thumbnail, label kota peristiwa,
  dan bulat merah terbaca.
- Vonis mata Skipper sebelum upload; tidak upload tanpa perintah
  eksplisit Skipper.

Aturan yang sama dicatat di skill `story-and-shots` §Aturan thumbnail.
Review Sonnet 2026-12-22: layak ep1, gap episode baru = teks/shield menempel di PNG border dan script render map hardcoded ep1 (pusat/label/kota); guard border ep1 ditambahkan sesudah review.

**Batal (Skipper 2026-12-22 08:27 WIB):** edit border gold jadi outline + fill cream dibatalkan — "Gajadi. Pakai ini aja udah cukup bagus." Kandidat cream tidak masuk engine/aset terkunci; border terkunci di atas yang dipakai.
