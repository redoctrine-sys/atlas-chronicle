# Aturan Model Rel — Rel Fullscreen (TERKUNCI 2026-12-23 14:55 WIB)

Vonis Skipper: "Okelah. Kunci rel ini. Tapi backgroundnya bukan ini.
Gausah generate dulu. Fokus ke model penataan still, tulisan,
proporsi, posisi garis rel di tengah. Dll"

Acuan model: `rel-model-terkunci-20261223.webp` (salinan image yang
divonis). Yang dikunci **model penataan still, tulisan, proporsi, dan
posisi garis rel di tengah** — **bukan background image acuan ini**.
Background tetap acuan terkunci terpisah 2026-12-23 14:28
(`ATURAN-BACKGROUND.md`).

- Rel berwarna per arc (contoh 7 arc), **berhimpit rapat di tengah
  frame**.
- Garis rel **tipis-sedang**: bukan band tebal, bukan hairline.
- Jarak antar-rel rapat, mengikuti **font arc sangat kecil** di kiri
  (sekitar setengah ukuran awal).
- **Node/bulatan header leader line kecil** di rel arc-nya.
- **Angka tahun TIDAK di dalam/di rel.** Tahun hanya di caption
  bawah still. Aturan lama "angka tahun di rel sewarna arc" **[DIGANTIKAN
  2026-12-23 14:41–14:55]**.
- Still **kecil** (contoh ±30 still, semua kelihatan satu fullscreen),
  proporsi kecil terhadap frame seperti acuan 14:55 (tanpa klaim
  persen persis dari generate).
- Ukuran still **beragam besar-kecil acak**, **tegak, tidak dirotate**
  (yang ditiru ukuran + pengacakan, bukan rotasi).
- Still tersebar **acak atas-bawah rel**, sebaran vertikal **sedang**
  (tidak terlalu jauh, tidak satu baris lurus).
- Jarak antar-still **rapat-sedang**.
- **Leader line tipis** dari still ke node kecil di rel arc-nya.
- **Caption kecil di bawah still**: tahun + small description dari
  script (`blok.deskripsi` di config).
- Rel **tidak terpotong still**; tidak ada still tengah terpotong/
  memotong rel; rel tetap terlihat di atas fullscreen still.

## Urutan transisi/penggunaan (ditegaskan Skipper 2026-12-23 15:07 WIB "Nice. Catat juga ini")

1. **Zoom out** — semua still + rel terlihat satu fullscreen.
2. **Geser menyusuri rel + zoom in**, lalu **jeda di level rel**:
   quote terverifikasi + judul babak + hening napas 3 dtk — **dipersempit
   vonis Skipper 2026-12-23 17:40**: ringkasan JN diucapkan di atas
   gerak rel (bukan di still diam), jeda diam + hening 3 dtk hanya di
   batas babak + pukulan terberat (B3-14, B4-17, B13-08, B17-16), quote
   hanya di batas babak ditahan 7 dtk sesudah hening terpisah dari
   caption, transisi biasa tanpa hening; masuk peta ≤1,4 dtk sesudah
   still penuh. Rincian fase: `README.md` §"Fase per transisi".
3. **Zoom ke satu still blok berikutnya sampai fullscreen**, dengan
   **rel tetap terlihat di atasnya**.
4. **Masuk peta blok itu.**

Implementasi: parameter default `MODEL_REL` di
`rel_fullscreen_engine.py`, ditimpa config `model_rel`
(jarak_rel, tebal_rel, font_arc, radius_node(_tujuan), tebal_leader,
kartu_w/h, skala_min/maks, gap_min/maks, font_caption/deskripsi).
Variasi ukuran/offset deterministik dari kode blok (stabil
antar-render). Satu sumber aturan: `skills/map-timeline/ATURAN-AKTIF.md`
baris "Rel Fullscreen"; registry `rel-fullscreen-model-rel-terkunci`.

## Koreksi Skipper 2026-12-23 15:11 (mockup salah)

Mockup pertama gagal: rel terlalu menyebar, font arc bertumpuk, kartu
still terlalu besar saling menimpa, caption bertabrakan, leader line
tidak bertemu rel. Engine kini punya gate geometri
`validasi_tata_letak` (dipakai checklist butir 2 + susun halaman):
rel berhimpit rapat tengah, font arc < jarak rel, rect kartu+caption
tidak boleh tumpang, kartu tidak memotong klaster rel, dan ujung
leader line wajib persis node di rel arc blok itu (leader/node
digambar terakhir, tidak tertutup kartu/caption). Mockup image saja:
`rel_fullscreen_engine.py mockup --config contoh/mockup-baghdad-30.json
--dari contoh14 --ke blok4 --out <png>` — placeholder tertandai,
checklist final tetap gagal butir 4 sampai still asli lengkap.

## Background tidak boleh terhapus patch (Skipper 2026-12-23 15:13 WIB)

**DILARANG menumpuk/patch elemen di atas background/image generatif hingga background asli terhapus/tertutup** (penegasan Skipper 2026-12-23 15:13 WIB: "Aturan jangan menumpuk (patch) hingga background terhapus juga dicatat ya"): background terkunci tidak boleh ditimpa patch judul/elemen code; bila judul/elemen harus menyatu, generate ulang utuh. Rel/still/caption digambar sebagai lapisan transisi di atas background terkunci tanpa menimpa/menghapus background aslinya; judul/elemen yang harus menyatu dengan background wajib generate ulang utuh, bukan patch.
