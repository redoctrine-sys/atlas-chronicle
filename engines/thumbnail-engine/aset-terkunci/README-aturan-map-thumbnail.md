# Map Syarat Thumbnail Terkunci (Skipper, 2026-12-22)

Kata Skipper 2026-12-22 08:20 WIB: "Oke. Simpan ini sebagai salah
satu syarat untuk thumbnail. Simpan confignya juga dari base region
map dari skala, colouring, font, simbol etc"

## Aset contoh terkunci
- `map-thumbnail-syarat-zoom-out-bulat-kecil20-20261222.jpg` —
  1280×720, sha256 `0f1ebc0abea8b0aad01dd27faf8eaeff27294925ac9e2e3b84fb9029b4e0f899`.
- `map-thumbnail-syarat-zoom-out-bulat-kecil20-cek320-20261222.jpg` —
  cek 320×180, sha256 `bfacab87d762441b77e3ddd621775c3ae172f4217f1986242db57f4fe3958856`.
- `config-map-thumbnail-terkunci-20261222.json` — config lengkap.
- `render_map_thumbnail_terkunci.py` — script render reproduksi.

## Syarat map thumbnail
- Base **region map engine**, zoom out ±1,4× dari view region
  2000 km (contoh ep1: `make_view((28.6, 40.71, 33.3), 0,
  level='region')`, Italia–Levant masuk frame), render 2560×1440
  turun LANCZOS ke 1280×720.
- **Tanpa wash/border colour wilayah** (`washes=[]`), **tanpa shield
  di map**. Cream grading: paper 247,239,221; laut 243,235,216;
  palette sage, tint 0,16, relief gain 0,46, contour 500 alpha 0,30,
  coast alpha 0,35, feel mottling 0,14 texture 1,30 sepia 140,122,98.
- **Tekstur dikeraskan**: contrast 1,08, saturation 1,10, unsharp
  radius 2,2 percent 85 threshold 1, sebelum label/simbol.
- **Font**: hanya kota peristiwa tegas (Alegreya Bold 84px render,
  25,20,16). Font lain **samar tengah** 122,104,80 alpha 168 —
  negara AlegreyaSC-Bold 54px tracking 14, laut 40px tracking 12,
  kota lain Alegreya Italic 42px. Lebih samar dari ini ditolak
  Skipper ("Terlalu samar").
- **Simbol**: titik kota lain **gold** 201,141,32 outline 96,62,26
  radius 11px render. Kota peristiwa **bulat merah kecil** 178,34,28
  outline 110,20,16, ring dalam krem, diameter **46px di 1280×720**
  (radius 46px render) — bukan logo castle, bukan bulat besar.
- Sungai Natural Earth samar 105,120,130 alpha 110 lebar 2px render,
  tanpa label sungai di contoh.
- Flow: map = source 2 layer bawah full-bleed, border+font terkunci
  layer atas, tanpa masking kotak/brush. Map dinilai **tanpa border
  dulu**. Cek 320×180 wajib. Vonis mata Skipper sebelum upload.

Episode baru: ganti pusat/zoom, label negara/kota, kota peristiwa dan
shield power di border; parameter style di atas tidak diubah tanpa
vonis Skipper. Aturan sama dicatat di skill `story-and-shots`
§Aturan thumbnail.
