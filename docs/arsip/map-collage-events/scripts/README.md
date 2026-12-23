# map-collage-events: skrip

Animasi kolase peta untuk event sejarah (1280x720, 30 fps, ~27 s). Tidak ada aset biner di repo; semua diunduh atau disediakan di folder kerja.

## Isi

Catatan 2026-12-23: salinan `paths.py`, `collage.py`, `mockup.py`,
`rail2.py`, `../archive/anim.py`, `../archive/anim_keluarga.py`,
`../archive/mockup3.py`, `../archive/mockup4.py` yang identik dengan
`docs/arsip/engines-lama/segmen-01/final-v36/builder-beku/` dihapus
atas perintah Skipper (duplikat); rumah kanoniknya builder-beku itu,
daftar di bawah adalah riwayat isi skill arsip ini.
- `paths.py`: satu-satunya tempat path aset (dibaca dari environment variable).
- `collage.py`: pustaka gambar (kertas, spidol, panel, rail, dll).
- `mockup.py`: geo Robinson + mockup still; memuat base map saat di-import.
- `../archive/anim.py` (diarsipkan 2026-12-15, audit Duet): animasi tes 27 detik; render lewat ffmpeg di 4 proses.
- `../archive/anim_keluarga.py` (diarsipkan 2026-12-15, audit Duet): tes animasi ~76 detik dengan VO asli v3.3 (prolog S003–S012 + irisan 1204 dengan N05); pin keluarga muncul mengikuti onset baris, pelacak R3, phase bar, anchor utuh → pecah, tag irisan sesuai urutan ucap. Audio rakitan sementara (jeda 0,35 dtk), BUKAN rakitan resmi. Render lewat ffmpeg di 4 proses → `out/anim_keluarga.mp4` (+ `out/anim_keluarga_audio.wav`, `out/anim_keluarga_silent.mp4`).
- `rail2.py`: rel keluarga — phase bar + pelacak keluarga (R3, terkunci K12); varian R1/R2/R4 ada untuk perbandingan saja. Palet keluarga ada di sini.
- `../archive/mockup3.py` (diarsipkan 2026-12-15, audit Duet): still anchor pin (utuh/pecah/panah tepi), irisan sinkron 1204, relasi akibat → `out/mockup3_g1..g4.png`.
- `../archive/mockup4.py` (diarsipkan 2026-12-15, audit Duet): prolog perkenalan tujuh keluarga + peta ingatan berwarna keluarga → `out/mockup4_p1..p2.png`.
- `../archive/rail_sheet_keluarga.py` (diarsipkan 2026-12-15, audit Duet): lembar perbandingan R0–R4 → `out/rail_family_variants.png`.
- `../archive/deteksi_label.py` (diarsipkan 2026-12-15, audit Duet): membuat `label_boxes.json` dari base map (deteksi teks label gelap).
- `cek_proyeksi.py`: gerbang K14 — bandingkan `geo()` mockup.py dengan proyeksi referensi sidecar `img/base4k.proj.json` (15 titik graticule + 7 jangkar label base) + cocokkan md5 base; deviasi > 1 px base atau md5 beda = GAGAL, exit 1. `--mode lama` = uji negatif terhadap geo() lama (fit manual K=630 — harus GAGAL). Jalankan dari `$MC_WORK`.
- `cek_label_polity.py`: gerbang K16/L16 tahap naskah — daftar polity yang disebut di layar (naskah/tag/kartu/rel) tapi belum berlabel di peta dasar; bila ada = GAGAL, exit 1. Polity yang hanya muncul di data mesin (peta k / border) dilaporkan terpisah, bukan GAGAL.
- `cek_leader.py`: gerbang leader — tiap leader tag keluarga harus menyentuh dot dan tag, diukur dari piksel frame (frame dengan/tanpa leader, per keluarga; jarak ≤ 2 px). Env render sama dengan `../archive/anim_keluarga.py`. `--frames 1650,900 --simpan DIR` menyimpan mask. Exit 1 bila gagal.
- `ambil_aset.sh`: unduh font (google/fonts) dan lukisan Delacroix (Wikimedia, lebar 1600).
- `sfx/make_sfx.py`: membuat SFX prosedural (.wav) di folder `sfx/` itu sendiri.
- `../archive/sfx/mix.py` (diarsipkan 2026-12-15, audit Duet): mixer SFX dari `events.json`; mencari .wav relatif terhadap dirinya sendiri.

## Environment variable
| Variabel | Default |
|---|---|
| `MC_WORK` | direktori kerja saat ini |
| (fonts) | `$MC_WORK/fonts` |
| `MC_BASE` | `$MC_WORK/img/base4k.png` (3840x2160, disediakan pengguna) |
| `MC_PAINT` | `$MC_WORK/img/delacroix.jpg` |
| `MC_LABELS` | `$MC_WORK/img/label_boxes.json` |
| `MC_FAMILIES` | `$MC_WORK/keluarga/peta-keluarga.json` (opsional; tanpa file, pelacak tanpa detak) |
| `MC_OUT` | `$MC_WORK/out` |

## Setup (sekali per folder kerja)
```bash
export MC_WORK=/path/kerja && mkdir -p $MC_WORK && cd $MC_WORK
S=/path/ke/skills/map-collage-events/scripts
bash $S/ambil_aset.sh                 # font + lukisan (idempotent)
cp /path/base4k.png img/              # base map: sediakan sendiri
python3 $S/../archive/deteksi_label.py img/base4k.png img/label_boxes.json   # harus menghasilkan 8 kotak untuk base bawaan
```

## Pakai (jalankan dari $MC_WORK)
```bash
python3 $S/cek_proyeksi.py                    # gerbang K14 — harus LULUS sebelum render/mockup
python3 $S/cek_proyeksi.py --mode lama        # uji negatif — harus GAGAL (bug geo lama)
python3 $S/cek_label_polity.py                # gerbang K16/L16 tahap naskah — GAGAL bila ada polity disebut belum berlabel
python3 $S/mockup.py                    # still mockup -> out/mockup2_*.png, out/rail_variants.png
python3 $S/../archive/anim.py --frames 262,520     # frame QC -> out/qc_XXXX.png
python3 $S/../archive/anim.py                      # render penuh -> out/anim_silent.mp4 + out/events.json
python3 $S/../archive/anim_keluarga.py --frames 900,1851,2061,2264   # frame QC tes VO -> out/qc_fXXXX.png
python3 $S/../archive/anim_keluarga.py             # render penuh -> out/anim_keluarga.mp4
python3 $S/sfx/make_sfx.py              # sekali saja: buat .wav di folder sfx/
python3 $S/../archive/sfx/mix.py out/events.json 27 out/sfx_mix.wav
ffmpeg -i out/anim_silent.mp4 -i out/sfx_mix.wav -c:v copy -c:a aac -b:a 192k -shortest out/anim_test.mp4
```

## Catatan
- File `.wav` hasil `make_sfx.py` ditulis di samping skripnya (`sfx/`) dan JANGAN di-commit; `.gitignore` di folder ini mengabaikan `*.wav`, `*.mp4`, `*.png`, `out/`, `__pycache__/`. Jika skill terpasang di lokasi read-only, salin folder `sfx/` ke tempat yang bisa ditulis.
- Jangan commit font, base map, lukisan, atau video.
