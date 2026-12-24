#!/usr/bin/env python3
"""Gate anti-aturan-bertentangan Atlas Chronicle (vonis Skipper 2026-12-23 11:23).

Satu sumber aturan aktif: skills/map-timeline/ATURAN-AKTIF.md + config
episode + gate. Pemeriksa ini menolak permukaan aktif (docs, skills,
config ep2, shot plan) yang masih menyatakan keputusan lama seolah
berlaku. Baris riwayat yang ditandai DIGANTIKAN/menggantikan/bukan/
tidak dipakai/riwayat/saat itu diizinkan. Arsip dan riwayat.md tidak
dipindai. Keluar 1 bila ada temuan.

Pola tambahan 2026-12-23 11:48 (vonis Skipper "Ikuti saran opus"
atas usulan cut/scene Blok 4): banner war (banner hanya
region+tactical), micro 10 tanpa satuan km (micro 20 terkunci),
HARD H3 telanjang (wash dosis +1), angka bergantian (A3
berdampingan terkunci), JN4 ringkasan-dulu (hening dulu lalu
ringkasan). Pola tambahan P0-2 2026-12-23 (review Opus bedah
repo): "warna sungai war" dan "inti sungai micro" (salinan kunci
sea lama di video-qa/engine/story-and-shots diganti penunjuk;
baris bertanda DIGANTIKAN/menggantikan tetap diizinkan).
Pola Rel Fullscreen 2026-12-23 sore (review Opus butir 7, perintah
Skipper 15:57): hard cut antarblok/ke Blok N (Rel Fullscreen di tiap
perpindahan blok, 13:57-14:18), angka tahun di rel (14:41-14:55: tahun
hanya caption bawah still), judul background digambar/patch code
(14:27-14:28, 15:13). Engine Rel Fullscreen ikut dipindai.
Pola vonis Skipper 2026-12-23 17:40 ("kenikmatan menonton", script
Baghdad): pola "jn4-ringkasan-dulu" DICABUT [DIGANTIKAN 2026-12-23
17:40] karena urutan baru justru JN (ringkasan) di atas gerak rel lalu
hening di batas babak/pukulan; diganti pola yang menolak asersi lama:
"hening dulu baru ringkasan", ringkasan JN di still blok asal diam
(still bookend), hening 3 dtk di tiap transisi/batas blok, tahan
napas 1,0 dtk tiap akhir blok.
Pola anti-revert 2026-12-24: nilai 8.0 peta diam (config dan kode),
inset muncul-hilang, V1 sebagai gerbang, 70%/2 detik ditulis
terkunci, hard cut menghapus Rel/zoom 0,8, motif koin, pin ke-12.
Pola aturan uji prolog 2026-12-24: ditulis sebagai kunci, inset 272x154
di data sheet, still tanpa zoom lokasi, status menunggu sheet v3/v4.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SURFACES = ["docs", "skills", "engines/atlas-chronicle-1258",
            "engines/rel-fullscreen-engine"]
SKIP_PARTS = {"arsip", "references"}
SKIP_FILES = {"riwayat.md"}
SUFFIXES = {".md", ".json", ".yaml", ".yml"}
# Kode di luar SURFACES yang memuat angka batas (dipindai utuh).
KODE = ["engines/atlas-chronicle-1204/engine-block/mapstyle/cut_scene_uji.py",
        "engines/atlas-chronicle-1204/engine-block/tools/preflight.py"]

# (nama, pola asersi lama yang dilarang aktif)
STALE = [
    ("wash-hard-h3", re.compile(r"wash HARD H3|wash H3|HARD H3 TERKUNCI", re.I)),
    ("hard-h3", re.compile(r"HARD H3", re.I)),
    ("micro-10km", re.compile(r"micro[^\n]{0,30}\b10 ?km\b|\b10 ?km\b[^\n]{0,30}micro|micro 10 generatif", re.I)),
    ("micro-10", re.compile(r"\bmicro[^\n]{0,12}?\b10(?![\d:.])\b|\b10 ?km\b[^\n]{0,20}\bmicro\b", re.I)),
    ("banner-tactical-war", re.compile(r"banner[^\n]{0,40}(hanya tactical\+war|hanya tactical/war|hanya tactical dan war)|banner war;", re.I)),
    ("banner-war", re.compile(
        r"banner[-\s]+war\b|banner\s+(?:di|hanya|untuk)\s+[^\n]{0,15}\bwar\b|"
        r'banner_hanya[^\n]*\bwar\b|\bwar\.banner"?\s*[:=]\s*true\b', re.I)),
    ("banner-hanya-salah", re.compile(r"banner_hanya:\s*\[tactical, war\]")),
    ("zoom-micro-salah", re.compile(r"micro:\s*10\b|zoom_micro_km:\s*10\b")),
    ("panel-belum-dikunci", re.compile(r"panel data[^\n]{0,40}(belum dikunci|eksplorasi dulu)", re.I)),
    ("sea-sungai-micro", re.compile(r"tonality[^\n]{0,30}sungai micro|acuannya sungai micro", re.I)),
    ("sea-warna-sungai-war", re.compile(r"warna sungai war", re.I)),
    ("sea-inti-sungai-micro", re.compile(r"inti sungai micro", re.I)),
    ("angka-bergantian", re.compile(r"\bbergantian\b", re.I)),
    # "jn4-ringkasan-dulu" [DIGANTIKAN 2026-12-23 17:40], lihat docstring.
    ("rel-hening-dulu-ringkasan", re.compile(
        r"hening[^\n]{0,30}\bdulu\b[^\n]{0,100}(?:baru|lalu|->|→)"
        r"[^\n]{0,60}ringkasan|\bhening dulu, baru ringkasan", re.I)),
    ("rel-ringkasan-still-diam", re.compile(
        r"ringkasan[^\n]{0,60}(?:di|pada) still (?:wakil|bookend|blok asal)"
        r"|still bookend", re.I)),
    ("rel-hening-tiap-transisi", re.compile(
        r"(?:tiap|setiap|semua) (?:transisi|batas blok|perpindahan blok)"
        r"[^\n]{0,40}hening[^\n]{0,10}3|hening[^\n]{0,15}3 ?(?:dtk|detik)"
        r"[^\n]{0,40}(?:tiap|setiap|semua) (?:transisi|batas blok|"
        r"perpindahan blok)|transisi biasa[^\n]{0,40}hening[^\n]{0,10}3",
        re.I)),
    ("rel-tahan-napas-tiap-blok", re.compile(
        r"tahan napas[^\n]{0,40}\b1,0 dtk", re.I)),
    ("rel-hard-cut-antarblok", re.compile(
        r"(?:antar-?blok|antarcerita|ke Blok \d+)[^\n]{0,40}hard[- ]cut|"
        r"hard[- ]cut[^\n]{0,25}(?:antar-?blok|antarcerita|ke Blok \d+)",
        re.I)),
    ("rel-tahun-di-rel", re.compile(
        r"(?:angka )?tahun[^\n]{0,25}\b(?:di|dalam|pada) (?:pita )?rel\b|"
        r"\brel\b[^\n]{0,15}(?:ber)?angka tahun", re.I)),
    ("sheet-lima-level-acuan", re.compile(
        r"contact-sheet-lima-level-final-dosis1", re.I)),
    # biru Abbasid lama terbaca titik hitam di war (Skipper
    # 2026-12-24 07:07); kanonik (45,105,185), lama hanya boleh
    # disebut sebagai DIGANTIKAN.
    ("biru-abbasid-lama", re.compile(r"72\s*,\s*102\s*,\s*140")),
    # aturan terkunci Skipper 2026-12-24 07:39: syarat gabungan
    # "garnisun diam dan tidak melakukan kontak"; redaksi longgar
    # "garnisun diam tidak digambar" saja = revert, ditolak.
    ("garnisun-diam-longgar", re.compile(
        r"garnisun diam(?!\s+dan tidak melakukan kontak)", re.I)),
    # banjir lingkaran/oval geometris dilarang (Skipper
    # 2026-12-24 08:02); wajib wash tak beraturan dari tanggul.
    ("banjir-lingkaran", re.compile(
        r"banjir[^\n]{0,40}(?:lingkaran|oval|ellipse|pusat_frac|radius_frac)"
        r"(?![^\n]{0,30}(?:dilarang|ditolak|bukan|tanpa))", re.I)),
    # peta diam maks 8 dtk dicabut 2026-12-24 (ditandai kulik Opus
    # kedua); batas Skipper >3 dtk peringatan, >6 dtk wajib alasan.
    ("peta-diam-8dtk", re.compile(
        r"peta diam maks 8 dtk(?!\s*DICABUT)", re.I)),
    ("rel-judul-code-background", re.compile(
        r"judul[^\n]{0,25}(?:digambar|ditulis|ditumpuk) code|"
        r"patch judul|judul code|font code[^\n]{0,20}judul", re.I)),
    # anti-revert 2026-12-24: batas 8 dtk kembali sebagai NILAI.
    ("peta-diam-nilai-8", re.compile(
        r"""alasan_peta_diam_maks_dtk["']?\s*[:=]|"""
        r"""peta_diam\w*_dtk["']?\s*[:=]\s*8(?:\.0*)?(?![\d.])""")),
    ("inset-muncul-hilang", re.compile(
        r"(?:keymap|inset)[^\n]{0,30}muncul[- ](?:lalu[- ])?hilang", re.I)),
    ("v1-gerbang", re.compile(
        r"\bV1\b[^\n]{0,30}\bgerbang\b[^\n]{0,40}"
        r"(?:peta|pohon|data sheet)", re.I)),
    ("angka-uji-terkunci", re.compile(
        r"(?:area aman[^\n]{0,15}70 ?%|70 ?%[^\n]{0,15}area aman|"
        r"uji 2 (?:dtk|detik)|\b2 (?:dtk|detik) tanpa teks)"
        r"[^\n]{0,40}\b(?:ter)?kunci\b", re.I)),
    ("hard-cut-hapus-rel-zoom", re.compile(
        r"hard[- ]cut[^\n]{0,40}(?:menggantikan|mengganti|menghapus)"
        r"[^\n]{0,30}(?:\brel\b|zoom)|"
        r"(?:\brel\b|zoom (?:saja )?0,8)[^\n]{0,30}(?:jadi|menjadi|diganti)"
        r"[^\n]{0,10}hard[- ]cut", re.I)),
    ("motif-koin", re.compile(
        r"motif[^\n]{0,15}\bkoin\b|\bkoin\b[^\n]{0,30}\bmotif\b", re.I)),
    ("pin-ke-12", re.compile(
        r"\b(?:pin|api) ke-?12\b|\b12 (?:pin|api)\b|"
        r"pin Baghdad[^\n]{0,30}lebih besar", re.I)),
    # inset di atas still kurang oke (Skipper 2026-12-24 12:04-12:05):
    # still bersih, penanda tempat = zoom-in lokasi sebelumnya,
    # inset hanya data sheet. Asersi still+inset aktif = revert.
    ("inset-di-still", re.compile(
        r"still\s*\+\s*inset|still dengan inset anchor|"
        r"inset anchor ditahan[^\n]{0,30}\bstill\b", re.I)),
    # aturan uji prolog 2026-12-24 ([UP-...]): tetap uji sampai klip
    # bersuara divonis; inset data sheet fullscreen bukan 272x154.
    ("uji-prolog-ditulis-kunci", re.compile(
        r"(?:aturan uji prolog|\[UP-[A-Z]+\])[^\n]{0,60}"
        r"\b(?:terkunci|kunci final|dikunci)\b", re.I)),
    ("inset-mini-data-sheet", re.compile(
        r"272\s*[×x]\s*154[^\n]{0,60}data sheet|"
        r"data sheet[^\n]{0,60}272\s*[×x]\s*154", re.I)),
    ("still-tanpa-zoom", re.compile(
        r"still[^\n]{0,50}\b(?:boleh|cukup)\b[^\n]{0,30}"
        r"tanpa (?:didahului )?zoom", re.I)),
    ("status-sheet-v3", re.compile(
        r"(?:sampai|menunggu|sesudah) sheet (?:prolog )?v[34]\b", re.I)),
]
NEGASI = r"\bbukan\b|\bjangan\b|\btidak\b|dilarang|ditolak|\btolak\b"
# Pola yang hanya dibatalkan negasinya sendiri, bukan kata ALLOWED umum
# ("menggantikan" justru bagian dari asersi yang ditolak).
PENGECUALIAN_SENDIRI = {
    "inset-muncul-hilang": re.compile(NEGASI, re.I),
    "v1-gerbang": re.compile(NEGASI, re.I),
    "angka-uji-terkunci": re.compile(
        NEGASI + r"|\bbelum\b|aturan uji|usulan uji", re.I),
    "hard-cut-hapus-rel-zoom": re.compile(NEGASI, re.I),
    "motif-koin": re.compile(
        NEGASI + r"|\bbelum\b|tunda|sesudah prolog", re.I),
    "pin-ke-12": re.compile(NEGASI, re.I),
    "inset-di-still": re.compile(
        NEGASI + r"|DIGANTIKAN|kurang oke|hanya data sheet", re.I),
    "uji-prolog-ditulis-kunci": re.compile(
        NEGASI + r"|\bbelum\b|tetap terkunci|naik kunci", re.I),
    "inset-mini-data-sheet": re.compile(NEGASI + r"|DIGANTIKAN", re.I),
    "still-tanpa-zoom": re.compile(NEGASI + r"|DIGANTIKAN", re.I),
    "status-sheet-v3": re.compile(r"DIGANTIKAN", re.I),
}
# Pola yang memakai panah sebagai urutan basi (panah bukan notasi
# lama->baru): JN4 dan hard cut antarblok ("... -> ...; hard cut ke
# Blok 5" lolos lewat pengecualian panah sebelum 2026-12-23 sore).
PANAH_BUKAN_PENGECUALIAN = {"rel-hard-cut-antarblok",
                            "rel-hening-dulu-ringkasan",
                            "peta-diam-nilai-8"}
# Kata pembatal khusus pola Rel Fullscreen (larangan/negasi sah).
ALLOWED_POLA = {
    "rel-hening-tiap-transisi": re.compile(
        r"\btanpa\b|\bTANPA\b|hanya (?:di )?batas babak", re.I),
    "rel-tahan-napas-tiap-blok": re.compile(r"\btanpa\b", re.I),
    "rel-tahun-di-rel": re.compile(
        r"\bTIDAK\b|\btanpa\b|\bbukan\b|hanya (?:di )?caption", re.I),
    "rel-judul-code-background": re.compile(
        r"DILARANG|dicabut|\btanpa\b|\bbukan\b|\btidak\b", re.I),
}
ALLOWED = re.compile(
    r"DIGANTIKAN|digantikan|\bdiganti\b|menggantikan|bukan HARD|"
    r"ga pakai hard|tidak pakai hard|tidak dipakai|"
    r"riwayat|saat itu|menolak|ditolak|jangan|dilarang|bukan sungai|"
    r"dibersihkan|wajib dibersihkan|sempat|pembersihan|"
    r"DITARIK|hanya region|tanpa banner|10 lama|kemudian diputuskan|"
    r'tidak\s+"bergantian"|kata\s+"bergantian"',
    re.I,
)


def temuan_dari_baris(nama_file, baris):
    """Temuan aturan basi dari daftar baris satu file (untuk tes)."""
    findings = []
    in_replaced_section = False
    markdown = str(nama_file).endswith(".md")
    for lineno, line in enumerate(baris, 1):
        if markdown and line.startswith("## "):
            in_replaced_section = "DIGANTIKAN" in line or "DIBATALKAN" in line
        if in_replaced_section:
            continue
        for name, pattern in STALE:
            # notasi perubahan lama -> baru diizinkan, kecuali pola
            # JN4 yang justru memakai panah sebagai urutan basi
            arrow_ok = name not in PANAH_BUKAN_PENGECUALIAN and (
                "->" in line or "→" in line)
            extra = ALLOWED_POLA.get(name)
            batal = PENGECUALIAN_SENDIRI.get(name, ALLOWED)
            if name == "peta-diam-nilai-8" and not markdown:
                batal = None  # nilai di config/kode: komentar tidak membebaskan
            if pattern.search(line) \
                    and not (batal and batal.search(line)) \
                    and not (extra and extra.search(line)) \
                    and not arrow_ok:
                findings.append(
                    f"{nama_file}:{lineno} [{name}] {line.strip()[:160]}"
                )
    return findings


def main() -> int:
    findings = []
    for nama in KODE:
        path = ROOT / nama
        findings += [f for f in temuan_dari_baris(
            nama, path.read_text(errors="ignore").splitlines())
            if "[peta-diam-nilai-8]" in f]
    for surface in SURFACES:
        for path in sorted((ROOT / surface).rglob("*")):
            if path.suffix not in SUFFIXES or path.name in SKIP_FILES:
                continue
            if SKIP_PARTS & set(path.parts):
                continue
            findings += temuan_dari_baris(
                str(path.relative_to(ROOT)),
                path.read_text(errors="ignore").splitlines())
    if findings:
        print("ATURAN BERTENTANGAN AKTIF DITEMUKAN:")
        print("\n".join(findings))
        return 1
    print("OK: tidak ada keputusan lama yang masih aktif di permukaan aktif.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
