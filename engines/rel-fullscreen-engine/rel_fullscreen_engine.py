#!/usr/bin/env python3
"""Rel Fullscreen Engine — transisi antarblok Atlas Chronicle.

Vonis Skipper 2026-12-23 13:57-14:18 WIB; MODEL REL TERKUNCI
2026-12-23 14:55 WIB ("Okelah. Kunci rel ini. Tapi backgroundnya
bukan ini") atas contoh/rel-model-terkunci-20261223.webp — yang
dikunci model penataan still/tulisan/proporsi/posisi rel tengah,
BUKAN background image acuan itu (background terkunci 14:28 tetap
acuan terpisah). Aturan terkunci:
- Dipakai di TIAP perpindahan blok/antarcerita.
- Rel berwarna per arc berhimpit rapat di tengah frame, garis
  tipis-sedang (bukan band tebal, bukan hairline), jarak antar-rel
  rapat mengikuti font arc sangat kecil di kiri, node/bulatan header
  leader line kecil.
- Angka tahun TIDAK di dalam/di rel (aturan lama angka tahun di rel
  sewarna arc DIGANTIKAN 14:41-14:55); tahun hanya di caption kecil
  bawah still bersama small description dari script.
- Still kecil (contoh +-30, semua kelihatan satu fullscreen), ukuran
  beragam besar-kecil acak, tegak tidak dirotate, tersebar acak
  atas-bawah rel sebaran vertikal sedang, jarak antar-still
  rapat-sedang, leader line tipis ke node kecil di rel arc-nya;
  tidak ada still terpotong/memotong rel.
- Rel tetap terlihat di atas fullscreen still.
- Background parchment satu lembar utuh (bukan buku terbelah, bukan
  putih bersih), judul episode + peta/kompas samar.
- Urutan transisi (ditegaskan Skipper 2026-12-23 15:07): 1 zoom out
  semua still+rel satu fullscreen -> 2 geser menyusuri rel + zoom in,
  jeda level rel (quote terverifikasi + judul babak + hening napas
  3 dtk) -> 3 zoom ke satu still blok berikutnya sampai fullscreen,
  rel tetap terlihat di atasnya -> 4 masuk peta blok itu.
- Timeline hanya di transisi; frame peta lima level tetap tanpa timeline.
- Fase per transisi (vonis Skipper 2026-12-23 17:40 "kenikmatan
  menonton"): ringkasan JN diucapkan DI ATAS gerak rel (zoom out +
  geser menyusuri rel), bukan di still blok asal yang diam; hening
  3 dtk hanya di batas babak + pukulan terberat (B3-14, B4-17, B13-08,
  B17-16), transisi biasa tanpa hening dan tanpa jeda diam; quote
  terverifikasi hanya di batas babak, hening dulu lalu quote ditahan
  7 dtk terpisah dari caption; masuk peta <=1,4 dtk sesudah still
  penuh. Hening 3 dtk di TIAP jeda rel [DIGANTIKAN 2026-12-23 17:40].

Engine wajib CHECKLIST 5 masukan (klarifikasi Skipper 2026-12-23
14:24), gagal keras bila satu saja tidak ada/tidak lolos (tidak
diam-diam mengganti/mengarang):
1. Background — aset parchment satu lembar utuh, judul disesuaikan
   judul episode dari data; lolos gate aset basi.
2. Rel timeline — rel image (RGBA) DIGAMBAR CODE dari data arc
   (warna arc, label arc sangat kecil, node kecil, leader line; tanpa angka tahun di rel); disimpan
   --rel-out, dicatat manifest asal-usul.
3. Script — naskah blok bersangkutan dirujuk config (path + penanda
   baris VO/quote/ringkasan wajib ditemukan di file); kata terkunci
   tidak diubah engine.
4. Gambar still — still asli tiap blok yang ditampilkan; placeholder
   TIDAK lolos checklist final. Mode --pratinjau eksplisit terpisah
   boleh placeholder tertandai, hasilnya bukan final.
5. Peta — frame peta tujuan renderer produksi terbaru, level wajib
   dinyatakan config (blok.peta_level), lolos gate aset basi DAN
   gate warna range coklat acuan terkunci lima level
   (tools/acuan-terkunci.json; perbaikan Skipper 2026-12-23 19:22
   sesudah frame region pucat 18:46 lolos gate asal-usul saja).

Sistem background (koreksi Skipper 2026-12-23 14:27: "Sistemnya
juga generate ulang. Jangan di kamu tumpuk diatasnya"): background
DI-GENERATE ULANG UTUH per episode dengan judul episode yang benar
langsung di dalam generate (prompt acuan, style font + penataan sama
image acuan). DILARANG menumpuk/patch judul code di atas image
generatif; font code untuk judul background dicabut dari aturan.
Engine memakai aset background apa adanya.

Still blok yang belum ada: checklist final GAGAL butir 4. Hanya render
--pratinjau yang boleh menggambar kartu PLACEHOLDER code tertandai;
pratinjau bukan hasil final dan tidak boleh diklaim siap. Aset
basi/tidak tercatat selalu ditolak gate.

Perbaikan review Opus 2026-12-23 sore (perintah Skipper 15:57 "Minta
opus yang memperbaiki aja") — celah "final palsu" ditutup:
- Butir 3: small description tiap blok wajib ada, bukan placeholder,
  ditemukan apa adanya di script (naskah) atau daftar deskripsi
  terkunci (config script.deskripsi_terkunci); caption yang terpotong
  (>2 baris) GAGAL, tidak dipotong diam-diam. Teks quote layar wajib
  ditemukan di baris [QUOTE LAYAR] naskah yang tidak bertanda
  JANGAN TAMPILKAN/BELUM; bendera config saja tidak cukup.
- Butir 4: daftar blok config wajib SAMA dengan daftar blok naskah
  (### Blok N) dan memuat semua blok shot plan (bila dirujuk); still
  wajib unik per blok (path dan sha256) dan milik blok itu (nama
  file/folder memuat B<N>- / blok<N>).
- Pratinjau/mockup: watermark "PRATINJAU — BUKAN FINAL" di piksel
  tiap frame + metadata; path keluaran wajib memuat "pratinjau"/
  "mockup"; mockup exit 3 bila checklist gagal; gate aset menolak
  keluaran itu sebagai input final.
- Gerak transisi urutan 15:07 tanpa crossfade dua gambar: zoom out
  dari still blok asal fullscreen menyusut ke kartunya -> zoom in ke
  node blok asal -> geser menyusuri rel ke node blok tujuan -> jeda
  rel -> kartu tujuan membesar sampai fullscreen (rel di atasnya) ->
  push-in lalu cut bersih ke peta (frame peta tanpa rel/timeline).
- Quote/judul babak per transisi (config "transisi" kunci
  "<dari>-><ke>"); quote/judul_babak global ditolak.
- Render final wajib audio transisi nyata (config audio_transisi);
  pink noise hanya pratinjau.
Urutan jeda + letak ringkasan VO dan quote tiap transisi vs batas
babak DIPUTUSKAN Skipper 2026-12-23 17:40 (lihat fase_transisi).
TERTUNDA vonis Skipper (tidak diputuskan engine; lihat README): gaya
masuk peta (default engine push-in + cut bersih; batas waktunya
<=1,4 dtk sudah divonis 17:40), tebal/jumlah rel di atas still
fullscreen, durasi fase non-vonis (zoom-out/tahan/zoom-in/zoom-still).

Pemakaian:
  rel_fullscreen_engine.py checklist --config <episode.json> \
      --dari <blok> --ke <blok>
  rel_fullscreen_engine.py render --config <episode.json> \
      --dari <blok> --ke <blok> --out <klip.mp4> \
      [--contact-sheet <png>] [--rel-out <png>] [--lebar 960] \
      [--pratinjau]   # placeholder boleh, bukan final, path memuat
                      # "pratinjau", watermark di piksel
  rel_fullscreen_engine.py mockup --config <episode.json> \
      --dari <blok> --ke <blok> --out <...mockup...png>
"""
import argparse
import hashlib
import importlib.util
import json
import math
import pathlib
import re
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont, PngImagePlugin

# Teks placeholder/contoh yang tidak boleh lolos sebagai small
# description/label final (review Opus 2026-12-23 P0-1).
POLA_PLACEHOLDER = re.compile(
    r"\bcontoh\b|placeholder|small description|lorem|\bTODO\b|\bTBD\b|"
    r"\bxxx\b|belum ada|\?\?\?|\bdummy\b|\bsample\b", re.I)
TANDA_PRATINJAU = "PRATINJAU — BUKAN FINAL"
POLA_PATH_PRATINJAU = re.compile(r"pratinjau|mockup", re.I)
TERTUNDA_VONIS = [
    "gaya masuk peta: default engine push-in + cut bersih (bukan "
    "crossfade) belum divonis visual",
    "rel di atas still fullscreen: satu rel arc vs seluruh klaster, "
    "tebal garis",
    "durasi fase non-vonis (zoom-out 1,6 / tahan-penuh 0,6 / zoom-in-rel "
    "1,2 / layang-node 1,5 / zoom-still 2,2) belum divonis",
]

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
FONT = ROOT / "engines/atlas-chronicle-1204/peta/fonts/Alegreya.ttf"
FONT_ITALIC = (ROOT / "engines/atlas-chronicle-1204/engine-block/"
               "mapstyle/fonts/Alegreya-Italic-VF.ttf")
INK = (74, 52, 32)
PAGE_W, PAGE_H = 3840, 2160          # kanvas halaman (2x output 1080p)
RAIL_Y = int(PAGE_H * 0.575)         # klaster rel rapat di tengah frame
# MODEL REL TERKUNCI 2026-12-23 14:55 (kanvas halaman 3840x2160;
# nilai = default engine, boleh ditimpa config "model_rel").
MODEL_REL = {
    "jarak_rel": 34,                 # berhimpit rapat (acuan 14:55)
    "tebal_rel": 5,                  # tipis-sedang, bukan band/hairline
    "font_arc": 24,                  # sangat kecil, tidak bertumpuk
    "radius_node": 7,                # bulatan header leader line kecil
    "radius_node_tujuan": 10,
    "tebal_leader": 3,
    "kartu_w": 300,                  # batas atas; kepadatan menyusutkan
    "kartu_h": 170,
    "skala_min": 0.62,               # ukuran beragam besar-kecil acak
    "skala_maks": 1.38,
    "gap_min": 55,                   # sebaran vertikal sedang dari klaster
    "gap_maks": 300,
    "font_caption": 26,
    "font_deskripsi": 22,
}
CARD_W, CARD_H = MODEL_REL["kartu_w"], MODEL_REL["kartu_h"]
CARD_GAP = MODEL_REL["gap_min"]


def model_rel(cfg):
    m = dict(MODEL_REL)
    m.update(cfg.get("model_rel") or {})
    return m


def _acak(kode, garam):
    """Pseudo-acak deterministik 0..1 dari kode blok (stabil antar-render)."""
    h = hashlib.md5(f"{kode}:{garam}".encode()).hexdigest()
    return int(h[:8], 16) / 0xFFFFFFFF


def _gate():
    """Muat gate aset basi repo; engine menolak jalan tanpa gate."""
    path = ROOT / "tools" / "cek_aset_basi.py"
    if not path.exists():
        raise SystemExit(f"GAGAL: gate aset {path} tidak ada — engine "
                         "menolak render tanpa pengaman aset basi")
    spec = importlib.util.spec_from_file_location("cek_aset_basi", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def font(sz, italic=False):
    return ImageFont.truetype(str(FONT_ITALIC if italic else FONT), sz)




def gagal(pesan):
    raise SystemExit(f"GAGAL Rel Fullscreen Engine: {pesan}")


# ---------------------------------------------------------------- config
def _urai(nilai):
    """'~/...' = folder pengguna; 'engines/...' = relatif akar repo."""
    if not isinstance(nilai, str):
        return nilai
    if nilai.startswith("~"):
        return str(pathlib.Path(nilai).expanduser())
    if nilai.startswith("engines/"):
        return str(ROOT / nilai)
    return nilai


def urai_path(cfg):
    """Uraikan semua field path config (di tempat) supaya file config
    tidak perlu memuat path pribadi. Return cfg yang sama."""
    wadah = [(cfg, ("background", "audio_transisi", "shot_plan")),
             (cfg.get("script"), ("path", "deskripsi_terkunci"))]
    wadah += [(b, ("still", "peta")) for b in cfg.get("blok") or []]
    for d, kunci in wadah:
        if isinstance(d, dict):
            for k in kunci:
                if d.get(k):
                    d[k] = _urai(d[k])
    return cfg


def muat_config(path):
    cfg = urai_path(json.loads(pathlib.Path(path).read_text(encoding="utf-8")))
    for kunci in ("judul_episode", "background", "arc", "blok"):
        if not cfg.get(kunci):
            gagal(f"config tanpa '{kunci}' — wajib ada")
    if not pathlib.Path(cfg["background"]).exists():
        gagal(f"aset background tidak ada: {cfg['background']} — engine "
              "mengharuskan aset background, tidak mengarang pengganti")
    if not cfg["arc"]:
        gagal("data arc kosong — rel image tidak bisa digambar")
    nama_arc = {a["nama"] for a in cfg["arc"]}
    for a in cfg["arc"]:
        if not a.get("warna"):
            gagal(f"arc '{a.get('nama')}' tanpa warna — rel per arc wajib "
                  "berwarna pembeda")
    for b in cfg["blok"]:
        if b.get("arc") not in nama_arc:
            gagal(f"blok '{b.get('kode')}' arc '{b.get('arc')}' tidak ada "
                  "di data arc")
        if not b.get("tahun"):
            gagal(f"blok '{b.get('kode')}' tanpa tahun")
    for kunci in ("quote", "judul_babak"):
        if kunci in cfg:
            gagal(f"'{kunci}' global di config: model lama satu quote/"
                  "judul untuk semua transisi ditolak — tulis per "
                  "transisi di config 'transisi' {\"<dari>-><ke>\": "
                  "{judul_babak, quote}}")
    for kunci_t, t in (cfg.get("transisi") or {}).items():
        masalah = masalah_transisi(t)
        if masalah:
            gagal(f"transisi {kunci_t}: " + "; ".join(masalah))
    return cfg


def data_transisi(cfg, dari, ke):
    """Quote/judul babak milik SATU transisi dari->ke (bukan global)."""
    return (cfg.get("transisi") or {}).get(f"{dari}->{ke}") or {}


# ---------------------------------------------------- daftar blok/script
def _norm(teks):
    return " ".join(str(teks).replace("’", "'").split())


def daftar_blok_naskah(path_scr):
    """Kode blok wajib dari heading naskah '### Blok N'."""
    isi = pathlib.Path(path_scr).read_text(encoding="utf-8")
    kode = []
    for n in re.findall(r"^###\s+Blok\s+(\d+)\b", isi, re.M):
        k = f"blok{int(n)}"
        if k not in kode:
            kode.append(k)
    return kode


def daftar_blok_shot_plan(path_sp):
    sp = json.loads(pathlib.Path(path_sp).read_text(encoding="utf-8"))
    return [f"blok{int(b['blok_nomor'])}" for b in sp.get("blok", [])]


def nomor_blok(kode):
    m = re.fullmatch(r"blok0*(\d+)", str(kode))
    return int(m.group(1)) if m else None


def still_milik_blok(kode, path):
    """Nama file/folder still memuat penanda blok itu (B4-, blok04)."""
    n = nomor_blok(kode)
    if n is None:
        return False
    p = pathlib.Path(path)
    teks = f"{p.parent.name}/{p.name}"
    return bool(re.search(rf"(?<![0-9A-Za-z])B{n}-|blok0*{n}(?!\d)",
                          teks, re.I))


def baris_quote_layar(isi):
    return [ln for ln in isi.splitlines() if "QUOTE LAYAR" in ln]


def cek_quote(isi_naskah, quote):
    """Masalah quote layar: teks wajib ada di baris [QUOTE LAYAR] yang
    tidak bertanda JANGAN TAMPILKAN/BELUM ditemukan/terverifikasi."""
    teks = _norm(quote.get("teks", "")).strip('"“” ')
    if not teks:
        return ["quote tanpa teks"]
    cocok = [ln for ln in baris_quote_layar(isi_naskah)
             if teks in _norm(ln)]
    if not cocok:
        return [f"teks quote tidak ditemukan di baris [QUOTE LAYAR] "
                f"naskah: {teks[:60]!r}"]
    if all(re.search(r"JANGAN TAMPILKAN|BELUM (ditemukan|terverifikasi)",
                     ln, re.I) for ln in cocok):
        return ["quote layar bertanda JANGAN TAMPILKAN/BELUM "
                "terverifikasi di naskah — bendera config tidak cukup"]
    if not quote.get("terverifikasi"):
        return ["quote layar belum terverifikasi"]
    return []


LEVEL_PETA = ("world", "region", "tactical", "war", "micro")


def masalah_peta(gate, blok_tujuan):
    """Gate peta tujuan: asal-usul/basi + WARNA acuan terkunci.

    Perbaikan Skipper 2026-12-23 19:22: frame region pucat render
    18:46 lolos checklist karena butir 5 hanya memeriksa gate
    asal-usul. Sekarang level peta wajib dinyatakan config
    (blok.peta_level) dan frame wajib cocok range coklat acuan
    terkunci lima level (tools/acuan-terkunci.json, preventif
    19:25) lewat gate.masalah_acuan — bukan hanya tercatat segar.
    """
    peta = blok_tujuan.get("peta", "")
    level = blok_tujuan.get("peta_level", "")
    if level not in LEVEL_PETA:
        return [f"peta_level {level!r} tidak dinyatakan/tidak dikenal "
                f"di config blok tujuan (wajib satu dari {LEVEL_PETA}); "
                "gate warna acuan terkunci tidak bisa jalan"]
    masalah = gate.periksa(peta)
    masalah += gate.masalah_acuan(pathlib.Path(peta), level)
    # periksa() sudah memuat masalah_acuan dari level manifest;
    # dedup jaga bukti checklist tetap terbaca.
    return list(dict.fromkeys(masalah))


def gate_aset(cfg, blok_tujuan):
    """Semua aset gambar nyata wajib lolos gate basi. Return daftar cek."""
    gate = _gate()
    aset = [cfg["background"]]
    for b in cfg["blok"]:
        if b.get("still"):
            aset.append(b["still"])
    if blok_tujuan.get("peta"):
        aset.append(blok_tujuan["peta"])
    masalah = []
    for a in aset:
        masalah += gate.periksa(a)
    if blok_tujuan.get("peta"):
        masalah += masalah_peta(gate, blok_tujuan)
    masalah = list(dict.fromkeys(masalah))
    if masalah:
        gagal("gate aset basi/warna acuan menolak:\n- "
              + "\n- ".join(masalah))
    return aset



# ------------------------------------------------------------- checklist
def checklist(cfg, dari, ke):
    """Checklist wajib 5 masukan (Skipper 2026-12-23 14:24).

    Return list dict {no, nama, lolos, bukti}. Tidak raise: pemanggil
    memutuskan gagal keras. Render final menolak bila ada yang gagal.
    """
    gate = _gate()
    blok = {b["kode"]: b for b in cfg.get("blok", [])}
    tujuan = blok.get(ke, {})
    hasil = []

    def butir(no, nama, lolos, bukti):
        hasil.append({"no": no, "nama": nama, "lolos": bool(lolos),
                      "bukti": bukti})

    # 1. Background
    bg = cfg.get("background", "")
    if not cfg.get("judul_episode"):
        butir(1, "Background", False, "judul_episode kosong di config")
    elif not cfg.get("kicker_background"):
        butir(1, "Background", False,
              "kicker_background kosong: hierarki judul acuan wajib "
              "judul besar + subjudul italic + ornamen kompas + "
              "baris kecil caps (aturan Skipper 2026-12-23 14:25)")
    elif not bg or not pathlib.Path(bg).exists():
        butir(1, "Background", False, f"aset background tidak ada: {bg}")
    elif cfg.get("background_judul") != cfg.get("judul_episode"):
        butir(1, "Background", False,
              "background bukan hasil generate ulang dengan judul "
              f"episode ini: background_judul={cfg.get('background_judul')!r} "
              f"!= judul_episode={cfg.get('judul_episode')!r} (sistem "
              "generate ulang, bukan tumpuk/patch judul code — Skipper "
              "2026-12-23 14:27)")
    elif not cfg.get("background_prompt"):
        butir(1, "Background", False,
              "config tanpa background_prompt: prompt acuan generate "
              "ulang wajib tercatat")
    else:
        masalah = gate.periksa(bg)
        butir(1, "Background", not masalah,
              masalah[0] if masalah else
              f"{bg} hasil generate ulang utuh, judul di dalam "
              f"generate: {cfg['judul_episode']}")

    # 2. Rel timeline
    arc = cfg.get("arc") or []
    nama_arc = {a.get("nama") for a in arc}
    masalah_rel = []
    if not arc:
        masalah_rel.append("data arc kosong, rel image tidak bisa digambar")
    for a in arc:
        if not a.get("warna"):
            masalah_rel.append(f"arc {a.get('nama')} tanpa warna")
    for b in cfg.get("blok", []):
        if b.get("arc") not in nama_arc:
            masalah_rel.append(f"blok {b.get('kode')} arc tidak dikenal")
        if not b.get("tahun"):
            masalah_rel.append(f"blok {b.get('kode')} tanpa tahun")
    if not masalah_rel:
        masalah_rel += validasi_tata_letak(cfg)
    if not masalah_rel:
        try:
            gambar_rel_image(cfg)
        except Exception as e:  # rel gagal digambar = butir gagal
            masalah_rel.append(f"rel image gagal digambar: {e}")
    butir(2, "Rel timeline", not masalah_rel,
          "; ".join(masalah_rel) if masalah_rel else
          f"rel image code model terkunci 14:55 dari {len(arc)} arc "
          "berwarna berhimpit tengah, tanpa angka tahun di rel")

    # 3. Script
    scr = cfg.get("script") or {}
    path_scr = scr.get("path", "")
    penanda = scr.get("penanda") or []
    if not path_scr or not pathlib.Path(path_scr).exists():
        butir(3, "Script", False, f"script tidak ada/dirujuk: {path_scr}")
    elif not penanda:
        butir(3, "Script", False,
              "config script tanpa penanda baris VO/quote/ringkasan")
    else:
        isi = pathlib.Path(path_scr).read_text(encoding="utf-8")
        isi_n = _norm(isi)
        masalah_scr = [f"penanda tidak ditemukan di script: {x}"
                       for x in penanda if x not in isi]
        # Small description: wajib, bukan placeholder, dari script
        # (naskah) atau daftar deskripsi terkunci; tidak terpotong.
        terkunci = {}
        if scr.get("deskripsi_terkunci"):
            p_dk = pathlib.Path(scr["deskripsi_terkunci"])
            if not p_dk.exists():
                masalah_scr.append(f"daftar deskripsi terkunci tidak ada: "
                                   f"{p_dk}")
            else:
                terkunci = json.loads(p_dk.read_text(encoding="utf-8"))
                terkunci = terkunci.get("deskripsi", terkunci)
        for b in cfg.get("blok", []):
            kode, des = b.get("kode"), _norm(b.get("deskripsi") or "")
            if not des:
                masalah_scr.append(f"{kode} small description kosong")
                continue
            if POLA_PLACEHOLDER.search(des):
                masalah_scr.append(f"{kode} small description placeholder: "
                                   f"{des[:50]!r}")
                continue
            if POLA_PLACEHOLDER.search(str(b.get("label", ""))):
                masalah_scr.append(f"{kode} label placeholder: "
                                   f"{b.get('label')!r}")
            if des not in isi_n and _norm(terkunci.get(kode, "")) != des:
                masalah_scr.append(f"{kode} small description tidak "
                                   f"ditemukan di script/daftar terkunci: "
                                   f"{des[:50]!r}")
        if not masalah_scr and arc and cfg.get("blok"):
            try:
                semua_letak = tata_letak_blok(cfg)
            except SystemExit as e:
                semua_letak = []
                masalah_scr.append(f"caption tidak bisa ditata: {e}")
            for letak in semua_letak:
                if letak["terpotong"]:
                    masalah_scr.append(
                        f"{letak['blok']['kode']} caption terpotong "
                        f"(>2 baris) — teks script tidak boleh dipotong "
                        f"diam-diam")
        quote = data_transisi(cfg, dari, ke).get("quote")
        if quote:
            masalah_scr += cek_quote(isi, quote)
        butir(3, "Script", not masalah_scr,
              "; ".join(masalah_scr) if masalah_scr else
              f"{path_scr} penanda {penanda} ditemukan, small description "
              f"semua blok dari script utuh"
              + (", quote layar cocok naskah" if quote else ""))

    # 4. Gambar still — asli tiap blok tampil; placeholder tidak lolos.
    masalah_still = []
    kode_cfg = [b.get("kode") for b in cfg.get("blok", [])]
    if path_scr and pathlib.Path(path_scr).exists():
        wajib = daftar_blok_naskah(path_scr)
        if not wajib:
            masalah_still.append("naskah tanpa heading '### Blok N' — "
                                 "daftar blok wajib tidak bisa dicek")
        elif kode_cfg != wajib:
            kurang = [k for k in wajib if k not in kode_cfg]
            lebih = [k for k in kode_cfg if k not in wajib]
            masalah_still.append(
                f"daftar blok config != naskah ({len(kode_cfg)} vs "
                f"{len(wajib)}): kurang {kurang[:8]}"
                f"{'…' if len(kurang) > 8 else ''}, lebih {lebih[:8]}"
                + ("" if kurang or lebih else ", urutan beda"))
    else:
        masalah_still.append("script tidak ada — daftar blok wajib tidak "
                             "bisa dicocokkan")
    if cfg.get("shot_plan"):
        if not pathlib.Path(cfg["shot_plan"]).exists():
            masalah_still.append(f"shot plan tidak ada: {cfg['shot_plan']}")
        else:
            kurang = [k for k in daftar_blok_shot_plan(cfg["shot_plan"])
                      if k not in kode_cfg]
            if kurang:
                masalah_still.append(f"blok shot plan tidak ada di config: "
                                     f"{kurang}")
    sha_dipakai = {}
    for b in cfg.get("blok", []):
        if not b.get("still"):
            masalah_still.append(f"{b['kode']} still belum ada (placeholder)")
        elif not pathlib.Path(b["still"]).exists():
            masalah_still.append(f"{b['kode']} still tidak ada: {b['still']}")
        else:
            masalah_still += [f"{b['kode']}: {m}"
                              for m in gate.periksa(b["still"])]
            sha = gate.sha256(b["still"])
            if sha in sha_dipakai:
                masalah_still.append(
                    f"{b['kode']} still duplikat dengan "
                    f"{sha_dipakai[sha]} — still wajib unik per blok")
            else:
                sha_dipakai[sha] = b["kode"]
            if not still_milik_blok(b["kode"], b["still"]):
                masalah_still.append(
                    f"{b['kode']} still bukan milik blok ini (nama file/"
                    f"folder tanpa B{nomor_blok(b['kode'])}-/blok"
                    f"{nomor_blok(b['kode'])}): {pathlib.Path(b['still']).name}")
    butir(4, "Gambar still", not masalah_still,
          "; ".join(masalah_still) if masalah_still else
          f"still asli unik {len(kode_cfg)} blok = daftar blok naskah, "
          "lolos gate")

    # 5. Peta tujuan
    peta = tujuan.get("peta", "")
    if ke not in blok:
        butir(5, "Peta", False, f"blok tujuan {ke} tidak ada di config")
    elif not peta or not pathlib.Path(peta).exists():
        butir(5, "Peta", False, f"frame peta tujuan tidak ada: {peta}")
    else:
        masalah = masalah_peta(gate, tujuan)
        butir(5, "Peta", not masalah,
              masalah[0] if masalah else
              f"{peta} level {tujuan.get('peta_level')} lolos gate "
              "aset basi + warna acuan terkunci "
              "(tools/acuan-terkunci.json)")
    return hasil


def cetak_checklist(hasil):
    for h in hasil:
        print(f"[{'LOLOS' if h['lolos'] else 'GAGAL'}] {h['no']}. "
              f"{h['nama']} — {h['bukti']}")
    lolos = all(h["lolos"] for h in hasil)
    print("CHECKLIST:", "SEMUA LOLOS" if lolos else
          "GAGAL — render final ditolak")
    return lolos

# ------------------------------------------------------------- background
def siapkan_background(cfg):
    """Background hasil generate ulang utuh, dipakai apa adanya.

    Sistem generate ulang (Skipper 2026-12-23 14:27): judul episode
    sudah benar di dalam generate; engine DILARANG menumpuk/patch
    judul code di atasnya.
    """
    bg = Image.open(cfg["background"]).convert("RGB")
    return bg.resize((PAGE_W, PAGE_H), Image.LANCZOS)


# -------------------------------------------------------------- rel image
def _label_arc(cfg):
    return {a["nama"]: a.get("label", a["nama"].upper()) for a in cfg["arc"]}


def _x_rel_mulai(cfg):
    """X awal garis rel: sesudah label arc terpanjang + napas."""
    m = model_rel(cfg)
    d = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    f = font(m["font_arc"])
    return int(120 + max(d.textlength(t, font=f)
                         for t in _label_arc(cfg).values()) + 34)


def posisi_blok(cfg):
    """X node tiap blok: urut config, sesudah label arc, merata."""
    n = len(cfg["blok"])
    x0 = max(620, _x_rel_mulai(cfg) + 70)
    x1 = PAGE_W - 220
    if n == 1:
        return [(x0 + x1) // 2]
    langkah = (x1 - x0) / (n - 1)
    return [int(x0 + i * langkah) for i in range(n)]


def _tumpang(a, b, pad=10):
    return not (a[2] + pad <= b[0] or b[2] + pad <= a[0]
                or a[3] + pad <= b[1] or b[3] + pad <= a[1])


def _bungkus(teks, f, lebar_maks):
    """Bungkus teks caption per lebar piksel. Mengembalikan SEMUA baris
    (tidak memotong diam-diam); pemanggil yang menandai terpotong."""
    if not teks:
        return []
    d = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    kata, baris, kini = teks.split(), [], ""
    for k in kata:
        calon = f"{kini} {k}".strip()
        if d.textlength(calon, font=f) <= lebar_maks or not kini:
            kini = calon
        else:
            baris.append(kini)
            kini = k
    if kini:
        baris.append(kini)
    return baris


def _dua_baris(baris):
    """Maks 2 baris tampil; sisa ditandai elipsis (terpotong = gagal
    checklist butir 3, hanya tampil begini di pratinjau/mockup)."""
    if len(baris) <= 2:
        return baris, False
    return baris[:1] + [baris[1] + " …"], True


def tata_letak_blok(cfg):
    """Tata letak model terkunci 14:55 + koreksi Skipper 15:11.

    Still jauh lebih kecil, beragam, tegak, acak atas-bawah; rect
    kartu+caption TIDAK boleh saling menimpa (dicari posisi vertikal
    bebas tabrakan), tidak memotong klaster rel, caption terbungkus
    selebar slotnya. Leader line berakhir persis di node rel arc-nya
    (lihat validasi_tata_letak).
    """
    m = model_rel(cfg)
    xs = posisi_blok(cfg)
    n = len(cfg["blok"])
    setengah = (len(cfg["arc"]) - 1) / 2 * m["jarak_rel"]
    rel_atas, rel_bawah = RAIL_Y - setengah, RAIL_Y + setengah
    # Slot sesisi: blok sesisi berjarak 2 langkah; kartu+caption wajib
    # muat di slot itu supaya tidak menimpa tetangga sesisi.
    langkah = (xs[1] - xs[0]) if n > 1 else 900
    slot = max(170, min(560, langkah * 2 - 18))
    w_dasar = min(m["kartu_w"], max(slot * 1.18, langkah * 2.1))
    f_cap_sz = int(max(19, min(m["font_caption"], slot / 8.2)))
    f_des_sz = int(max(17, min(m["font_deskripsi"], slot / 9.4)))
    hasil, rects = [], []
    for i, (b, x) in enumerate(zip(cfg["blok"], xs)):
        skala = m["skala_min"] + _acak(b["kode"], "skala") * (
            m["skala_maks"] - m["skala_min"])
        w = int(min(w_dasar * skala, slot * 1.22))
        aspek = 0.52 + _acak(b["kode"], "aspek") * 0.46
        h = int(w * aspek)
        atas = b.get("posisi", "atas" if i % 2 == 0 else "bawah") == "atas"
        baris1, baris2 = teks_caption(b)
        cap1, pot1 = _dua_baris(_bungkus(baris1, font(f_cap_sz),
                                         min(slot, 190)))
        cap2, pot2 = _dua_baris(_bungkus(baris2, font(f_des_sz, italic=True),
                                         min(slot, 190)))
        cap_h = 12 + len(cap1) * (f_cap_sz + 5) + len(cap2) * (f_des_sz + 5)
        # Cari (skala, jarak) bebas tabrakan: kandidat jarak rapat
        # diurutkan dari yang terdekat gap acak; bila kartu besar tidak
        # muat di mana pun, kartu menyusut bertahap — bukan menimpa.
        # Dua tingkat sesisi (dekat/jauh rel bergantian) seperti acuan:
        # tetangga sesisi beda tingkat sehingga kartu lebar tidak menimpa.
        tingkat = (i // 2) % 2
        gap0 = (60 + _acak(b["kode"], "gap") * 80 if tingkat == 0
                else 240 + _acak(b["kode"], "gap") * 110)
        gaps = sorted(range(35, 441, 24), key=lambda g: abs(g - gap0))
        y_kartu = None
        x_kartu = x
        geser0 = int((_acak(b["kode"], "geser") - 0.5) * 56)
        for faktor in (1.0, 0.88, 0.76, 0.64, 0.56):
            w_c = int(w * faktor)
            h_c = int(h * faktor)
            for geser in (geser0, 0, -55, 55, -90, 90):
             for gap in gaps:
                if atas:
                    y = int(rel_atas - gap - cap_h - h_c)
                    if y < (685 if x + geser < 1550 else 420):
                        continue
                else:
                    y = int(rel_bawah + gap)
                    if y + h_c + cap_h > PAGE_H - 130:
                        continue
                rw = max(w_c, min(slot, 175))
                rect = (x + geser - rw / 2, y, x + geser + rw / 2,
                        y + h_c + cap_h)
                if any(_tumpang(rect, r) for r in rects):
                    continue
                w, h, y_kartu, x_kartu = w_c, h_c, y, x + geser
                break
             if y_kartu is not None:
                break
            if y_kartu is not None:
                break
        if y_kartu is None:
            gagal(f"tata letak {b['kode']} tidak muat tanpa tumpang")
        rw = max(w, min(slot, 175))
        rect = (x_kartu - rw / 2, y_kartu, x_kartu + rw / 2, y_kartu + h + cap_h)
        rects.append(rect)
        hasil.append({"blok": b, "x": x, "x_kartu": x_kartu, "y_kartu": y_kartu, "w": w,
                      "h": h, "atas": atas, "skala": skala,
                      "slot": slot, "cap_h": cap_h, "cap1": cap1,
                      "cap2": cap2, "f_cap": f_cap_sz,
                      "terpotong": pot1 or pot2,
                      "f_des": f_des_sz, "rect": rect})
    return hasil


def y_rel_arc(cfg):
    m = model_rel(cfg)
    return {a["nama"]: RAIL_Y + (i - (len(cfg["arc"]) - 1) / 2)
            * m["jarak_rel"] for i, a in enumerate(cfg["arc"])}


def ujung_leader(cfg, letak):
    """(awal, node): leader dari bawah caption / atas kartu ke node
    persis di rel arc blok itu — wajib bertemu rel."""
    b = letak["blok"]
    y_node = y_rel_arc(cfg)[b["arc"]]
    if letak["atas"]:
        awal = (letak["x"], letak["y_kartu"] + letak["h"] + letak["cap_h"])
    else:
        awal = (letak["x"], letak["y_kartu"])
    return awal, (letak["x"], y_node)


def validasi_tata_letak(cfg):
    """Gate geometri koreksi Skipper 15:11. Return daftar masalah."""
    m = model_rel(cfg)
    masalah = []
    if m["font_arc"] >= m["jarak_rel"]:
        masalah.append("font arc >= jarak rel: label arc bertumpuk")
    setengah = (len(cfg["arc"]) - 1) / 2 * m["jarak_rel"]
    if setengah > 130:
        masalah.append(f"klaster rel terlalu menyebar: setengah {setengah}")
    letak = tata_letak_blok(cfg)
    for i, a in enumerate(letak):
        for b in letak[i + 1:]:
            if _tumpang(a["rect"], b["rect"], pad=4):
                masalah.append(
                    f"kartu/caption tumpang: {a['blok']['kode']} x "
                    f"{b['blok']['kode']}")
        awal, node = ujung_leader(cfg, a)
        if node[1] != y_rel_arc(cfg)[a["blok"]["arc"]]:
            masalah.append(f"leader {a['blok']['kode']} tidak bertemu rel")
        if a["atas"] and a["rect"][3] >= RAIL_Y - setengah:
            masalah.append(f"kartu atas {a['blok']['kode']} memotong rel")
        if not a["atas"] and a["rect"][1] <= RAIL_Y + setengah:
            masalah.append(f"kartu bawah {a['blok']['kode']} memotong rel")
    return masalah


def teks_caption(b):
    """Caption bawah still: tahun + label; deskripsi = small
    description dari script (config blok.deskripsi)."""
    baris1 = f"{b['tahun']}"
    return baris1, (b.get("deskripsi") or "")


def gambar_rel_image(cfg):
    """Rel image model terkunci 14:55: rel per arc berhimpit rapat di
    tengah, label arc sangat kecil di kiri, node kecil, leader line
    tipis berakhir PERSIS di node rel arc-nya. TANPA tahun di rel."""
    m = model_rel(cfg)
    rel = Image.new("RGBA", (PAGE_W, PAGE_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(rel)
    xs = posisi_blok(cfg)
    y_arc = y_rel_arc(cfg)
    f_arc = font(m["font_arc"])
    label_arc = _label_arc(cfg)
    x_rel = _x_rel_mulai(cfg)
    for a in cfg["arc"]:
        warna = tuple(a["warna"]) + (255,)
        y = y_arc[a["nama"]]
        d.text((120, y), label_arc[a["nama"]], font=f_arc, fill=warna,
               anchor="lm")
        d.line([(x_rel, y), (PAGE_W - 170, y)], fill=warna,
               width=m["tebal_rel"])
    for letak in tata_letak_blok(cfg):
        b = letak["blok"]
        warna = tuple(next(a["warna"] for a in cfg["arc"]
                           if a["nama"] == b["arc"])) + (255,)
        awal, node = ujung_leader(cfg, letak)
        d.line([awal, node], fill=warna, width=m["tebal_leader"])
        r = m["radius_node_tujuan"] if b.get("tujuan") else m["radius_node"]
        d.ellipse([node[0] - r, node[1] - r, node[0] + r, node[1] + r],
                  fill=warna, outline=(243, 226, 188, 255), width=3)
    return rel, xs, y_arc


# ------------------------------------------------------------------ kartu
def kartu_blok(cfg, b, w=None, h=None):
    """Kartu still kecil tegak; placeholder code bertanda bila belum ada."""
    w, h = w or CARD_W, h or CARD_H
    if b.get("still"):
        im = Image.open(b["still"]).convert("RGB")
        s = max(w / im.width, h / im.height)
        im = im.resize((round(im.width * s), round(im.height * s)),
                       Image.LANCZOS)
        x = (im.width - w) // 2
        y = (im.height - h) // 2
        im = im.crop((x, y, x + w, y + h))
    else:
        if not cfg.get("_pratinjau"):
            gagal(f"still blok {b['kode']} belum ada — placeholder hanya "
                  "boleh di mode --pratinjau")
        im = Image.new("RGB", (w, h), (226, 205, 165))
        d = ImageDraw.Draw(im)
        d.rectangle([6, 6, w - 6, h - 6], outline=INK, width=3)
        d.text((w // 2, h // 2 - min(26, h // 4)), "PLACEHOLDER",
               font=font(min(38, max(14, w // 9))), fill=INK, anchor="mm")
        d.text((w // 2, h // 2 + min(30, h // 3)), "still belum ada",
               font=font(min(30, max(13, w // 9)), italic=True),
               fill=INK, anchor="mm")
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w - 1, h - 1], outline=(90, 66, 40),
                width=4)
    return im


def susun_halaman(cfg):
    """Halaman penuh: background + kartu + caption terbungkus bawah
    still, lalu rel/leader/node digambar TERAKHIR supaya leader line
    terlihat bertemu node rel (tidak tertutup kartu/caption)."""
    masalah = validasi_tata_letak(cfg)
    if masalah:
        gagal("tata letak rel gagal gate 15:11: " + "; ".join(masalah[:6]))
    halaman = siapkan_background(cfg).convert("RGBA")
    rel, xs, _ = gambar_rel_image(cfg)
    d = ImageDraw.Draw(halaman)
    for letak in tata_letak_blok(cfg):
        b, x = letak["blok"], letak["x"]
        halaman.paste(kartu_blok(cfg, b, letak["w"], letak["h"]),
                      (letak["x_kartu"] - letak["w"] // 2, letak["y_kartu"]))
        d = ImageDraw.Draw(halaman)
        y_cap = letak["y_kartu"] + letak["h"] + 10
        x_cap = letak["x_kartu"] - min(letak["slot"], 190) / 2 + 4
        for baris in letak["cap1"]:
            d.text((x_cap, y_cap), baris, font=font(letak["f_cap"]),
                   fill=INK, anchor="la")
            y_cap += letak["f_cap"] + 5
        for baris in letak["cap2"]:
            d.text((x_cap, y_cap), baris,
                   font=font(letak["f_des"], italic=True),
                   fill=INK, anchor="la")
            y_cap += letak["f_des"] + 5
    halaman.alpha_composite(rel)
    return halaman.convert("RGB"), rel, xs


# ------------------------------------------------------------------ gerak
def ease(t):
    return t * t * (3 - 2 * t)


def rel_di_atas_fullscreen(frame, cfg, blok, alpha=1.0):
    """Rel arc tujuan melintas di depan still fullscreen (tidak tertutup).

    Tebal/jumlah rel di sini TERTUNDA vonis visual Skipper (review
    Opus 2026-12-23 butir 11); alpha hanya memudarkan garis overlay,
    bukan crossfade dua gambar."""
    if alpha <= 0:
        return frame
    warna = tuple(next(a["warna"] for a in cfg["arc"]
                       if a["nama"] == blok["arc"]))
    a8 = int(255 * min(1.0, alpha))
    lay = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    y = int(frame.height * 0.62)
    d.line([(0, y), (frame.width, y)], fill=warna + (a8,),
           width=max(4, frame.height // 90))
    cx = frame.width // 2
    r = max(5, frame.height // 64)  # node kecil, tanpa angka tahun di rel
    d.ellipse([cx - r, y - r, cx + r, y + r], fill=warna + (a8,),
              outline=(243, 226, 188, a8), width=3)
    return Image.alpha_composite(frame.convert("RGBA"), lay).convert("RGB")


def overlay_jeda(frame, data, alpha, alpha_quote=0.0):
    """Judul babak (dan quote terverifikasi bila alpha_quote > 0) MILIK
    transisi ini di level rel. Vonis Skipper 2026-12-23 17:40: hening
    dulu (judul babak saja, caption node terbaca sendiri), lalu quote
    ditahan 7 dtk di fase quote-rel terpisah dari caption. Engine hanya
    menggambar yang ada di config transisi, tidak menambah/mengarang."""
    if alpha <= 0 or not data:
        return frame
    if not data.get("judul_babak") and not (alpha_quote > 0
                                            and data.get("quote")):
        return frame
    lay = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    h = frame.height
    d.rectangle([0, int(h * 0.70), frame.width, h],
                fill=(40, 28, 16, int(150 * alpha)))
    y = int(h * 0.735)
    if data.get("judul_babak"):
        teks = data["judul_babak"]
        f = font(max(18, h // 22))
        w = d.textlength(teks, font=f)
        d.text(((frame.width - w) / 2, y), teks, font=f,
               fill=(243, 226, 188, int(255 * alpha)))
        y += int(h * 0.075)
    if alpha_quote > 0 and data.get("quote"):
        alpha = alpha_quote
        teks = data["quote"]["teks"]
        f = font(max(16, h // 26), italic=True)
        w = d.textlength(teks, font=f)
        d.text(((frame.width - w) / 2, y), teks, font=f,
               fill=(243, 226, 188, int(255 * alpha)))
        y += int(h * 0.062)
        atribusi = data["quote"].get("atribusi", "")
        f2 = font(max(13, h // 34))
        w2 = d.textlength(atribusi, font=f2)
        d.text(((frame.width - w2) / 2, y), atribusi, font=f2,
               fill=(220, 200, 160, int(255 * alpha)))
    return Image.alpha_composite(frame.convert("RGBA"), lay).convert("RGB")


def cap_pratinjau(frame):
    """Watermark piksel wajib di tiap frame/image pratinjau & mockup."""
    fr = frame.convert("RGBA")
    lay = Image.new("RGBA", fr.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    w, h = fr.size
    f = font(max(14, h // 24))
    for y in (int(h * 0.02), int(h * 0.90)):
        tw = d.textlength(TANDA_PRATINJAU, font=f)
        x = (w - tw) / 2
        d.rectangle([x - 14, y - 4, x + tw + 14, y + max(14, h // 24) + 10],
                    fill=WARNA_PRATINJAU + (235,))
        d.text((x, y), TANDA_PRATINJAU, font=f, fill=(255, 255, 255, 255))
    return Image.alpha_composite(fr, lay).convert("RGB")


WARNA_PRATINJAU = (190, 20, 20)


def ada_cap_pratinjau(im):
    """True bila image bertanda pratinjau (piksel kotak watermark)."""
    im = im.convert("RGB")
    w, h = im.size
    y = int(h * 0.02) + 2
    return any(all(abs(c - t) < 12 for c, t in
                   zip(im.getpixel((x, y)), WARNA_PRATINJAU))
               for x in range(w // 2 - 20, w // 2 + 20))


def wajib_path(out, pratinjau):
    nama = pathlib.Path(out).name
    if pratinjau and not POLA_PATH_PRATINJAU.search(nama):
        gagal(f"keluaran pratinjau/mockup wajib bernama memuat "
              f"'pratinjau' atau 'mockup': {nama}")
    if not pratinjau and POLA_PATH_PRATINJAU.search(nama):
        gagal(f"keluaran final tidak boleh bernama pratinjau/mockup: {nama}")


def simpan_png(im, out, pratinjau):
    info = PngImagePlugin.PngInfo()
    if pratinjau:
        info.add_text("atlas_status", TANDA_PRATINJAU)
    im.save(out, pnginfo=info)


# ------------------------------------------------------------------ gerak
# Urutan 15:07 (Skipper): 1 zoom out semua still+rel satu fullscreen ->
# 2 geser menyusuri rel + zoom in, jeda level rel -> 3 zoom ke still
# blok berikutnya sampai fullscreen, rel tetap di atasnya -> 4 masuk
# peta. Tanpa crossfade dua gambar bertumpuk (vonis 2026-12-21 14:48):
# still membesar/menyusut sebagai satu kartu di posisinya; masuk peta
# = push-in still lalu cut bersih ke peta yang mengendap.
# Fase per transisi — vonis Skipper 2026-12-23 17:40 ("kenikmatan
# menonton"), menggantikan fase tetap 12,8 dtk dengan jeda-rel 3 dtk di
# tiap transisi [DIGANTIKAN 2026-12-23 17:40]:
# - Ringkasan JN diucapkan di atas GERAK rel (zoom-out dari still asal
#   -> tahan singkat -> zoom-in ke node asal -> geser menyusuri rel ke
#   node tujuan); lama gerak ikut durasi_jn_dtk (vo-manifest), gerak
#   tidak berhenti lama.
# - Hening 3 dtk HANYA di batas babak + pukulan terberat (jenis
#   "batas_babak"/"pukulan"); transisi "biasa" tanpa hening/jeda diam:
#   kamera melayang pelan di node tujuan (layang-node) selama kata
#   terakhir JN, caption terbaca tanpa berhenti.
# - Batas babak: hening 3 dtk lalu quote terverifikasi ditahan 7 dtk
#   (terpisah dari caption) bila ada, atau tahan judul 1,5 dtk.
# - Masuk peta paling lambat 1,4 dtk sesudah still penuh.
HENING_DTK = 3.0            # vonis 2026-12-22 13:28 + 17:40 (hanya batas
#                             babak + pukulan terberat)
QUOTE_TAHAN_DTK = 7.0       # vonis 17:40, khusus batas babak
TAHAN_JUDUL_DTK = 1.5       # batas babak tanpa quote (usulan uji)
MASUK_PETA_MAKS_DTK = 1.4   # vonis 17:40: cut ke peta <=1,4 dtk sesudah
#                             still penuh
JENIS_TRANSISI = ("biasa", "pukulan", "batas_babak")
FASE_DTK = {"zoom-out": 1.6, "tahan-penuh": 0.6, "zoom-in-rel": 1.2,
            "geser-rel": 1.4, "layang-node": 1.5, "zoom-still": 2.2,
            "still-fullscreen": 0.8, "ke-peta": 1.2}
# Fase non-vonis yang boleh ditimpa config transisi "fase_dtk" (usulan
# uji); hening/quote/masuk-peta terkunci vonis dan tidak boleh ditimpa.
FASE_BOLEH_DITIMPA = {"zoom-out", "tahan-penuh", "zoom-in-rel",
                      "layang-node", "zoom-still"}


def masalah_transisi(t):
    """Validasi data satu transisi terhadap vonis 17:40."""
    m = []
    jenis = t.get("jenis", "biasa")
    if jenis not in JENIS_TRANSISI:
        m.append(f"jenis '{jenis}' tidak dikenal {JENIS_TRANSISI}")
    if t.get("quote") and jenis != "batas_babak":
        m.append("quote hanya di batas babak (vonis Skipper 2026-12-23 "
                 "17:40) — jenis wajib 'batas_babak'")
    if t.get("judul_babak") and jenis != "batas_babak":
        m.append("judul babak hanya di transisi jenis 'batas_babak'")
    for k in (t.get("fase_dtk") or {}):
        if k not in FASE_BOLEH_DITIMPA:
            m.append(f"fase_dtk '{k}' terkunci vonis/tidak boleh ditimpa "
                     f"(boleh: {sorted(FASE_BOLEH_DITIMPA)})")
    dj = t.get("durasi_jn_dtk")
    if dj is not None and (not isinstance(dj, (int, float)) or dj < 0):
        m.append(f"durasi_jn_dtk tidak sah: {dj!r}")
    return m


def fase_transisi(data):
    """Daftar (nama, dtk) fase satu transisi dari data config-nya."""
    jenis = data.get("jenis", "biasa")
    d = dict(FASE_DTK)
    d.update({k: float(v) for k, v in (data.get("fase_dtk") or {}).items()
              if k in FASE_BOLEH_DITIMPA})
    awal = d["zoom-out"] + d["tahan-penuh"] + d["zoom-in-rel"]
    layang = d["layang-node"] if jenis == "biasa" else 0.0
    dj = float(data.get("durasi_jn_dtk") or 0.0)
    geser = max(FASE_DTK["geser-rel"], dj - awal - layang)
    fase = [("zoom-out", d["zoom-out"]), ("tahan-penuh", d["tahan-penuh"]),
            ("zoom-in-rel", d["zoom-in-rel"]), ("geser-rel", geser)]
    if jenis == "biasa":
        fase.append(("layang-node", layang))
    else:
        fase.append(("jeda-rel", HENING_DTK))
        if jenis == "batas_babak":
            fase.append(("quote-rel", QUOTE_TAHAN_DTK) if data.get("quote")
                        else ("tahan-judul", TAHAN_JUDUL_DTK))
    fase += [("zoom-still", d["zoom-still"]),
             ("still-fullscreen", d["still-fullscreen"]),
             ("ke-peta", d["ke-peta"])]
    masuk = d["still-fullscreen"] + d["ke-peta"] / 2
    if masuk > MASUK_PETA_MAKS_DTK + 1e-9:
        gagal(f"masuk peta {masuk:.2f} dtk sesudah still penuh > "
              f"{MASUK_PETA_MAKS_DTK} (vonis Skipper 2026-12-23 17:40)")
    return fase


# Kompatibilitas: fase transisi biasa tanpa durasi JN.
FASE = fase_transisi({})
LEBAR_REL = 0.52          # lebar jendela kamera level rel (x PAGE_W)
PUSH = 0.06               # push-in still / settle peta saat cut


def kamera(cx, cy, lebar, out_w, out_h):
    tinggi = lebar * out_h / out_w
    x0 = min(max(cx - lebar / 2, 0), PAGE_W - lebar)
    y0 = min(max(cy - tinggi / 2, 0), PAGE_H - tinggi)
    return x0, y0, lebar, tinggi


def lihat(lapis, cam, out_w, out_h):
    x0, y0, lebar, tinggi = cam
    return lapis.crop((round(x0), round(y0), round(x0 + lebar),
                       round(y0 + tinggi))).resize((out_w, out_h),
                                                   Image.LANCZOS)


def lerp(a, b, u):
    return a + (b - a) * u


def isi_cover(im, w, h):
    """im di-crop tengah ke aspek w:h lalu diskalakan (cover)."""
    w, h = max(1, round(w)), max(1, round(h))
    s = max(w / im.width, h / im.height)
    r = im.resize((max(w, round(im.width * s)), max(h, round(im.height * s))),
                  Image.LANCZOS)
    x, y = (r.width - w) // 2, (r.height - h) // 2
    return r.crop((x, y, x + w, y + h))


def bingkai_kartu(halaman, rel, letak, isi, u, out_w, out_h, cam_rel):
    """Satu kartu still dari posisinya di halaman membesar sampai
    fullscreen (u 0->1), tanpa blend: kamera mendekat ke kartu, rect
    kartu terproyeksi lalu diinterpolasi ke rect frame penuh dan diisi
    still (cover). Rel halaman terproyeksi digambar di atas kartu."""
    kx = letak["x_kartu"] - letak["w"] // 2
    ky = letak["y_kartu"]
    kw, kh = letak["w"], letak["h"]
    cam_kartu = kamera(kx + kw / 2, ky + kh / 2, kw * 1.6, out_w, out_h)
    cam = tuple(lerp(a, b, ease(u)) for a, b in zip(cam_rel, cam_kartu))
    fr = lihat(halaman, cam, out_w, out_h).convert("RGBA")
    s = out_w / cam[2]
    rp = ((kx - cam[0]) * s, (ky - cam[1]) * s,
          (kx + kw - cam[0]) * s, (ky + kh - cam[1]) * s)
    k = ease(min(max((u - 0.5) / 0.5, 0), 1))
    r = [lerp(a, b, k) for a, b in zip(rp, (0, 0, out_w, out_h))]
    kartu = isi_cover(isi, r[2] - r[0], r[3] - r[1]).convert("RGBA")
    tebal = round(4 * s * (1 - k))      # bingkai kartu halaman ikut
    if tebal >= 1:                      # membesar lalu hilang di penuh
        ImageDraw.Draw(kartu).rectangle(
            [0, 0, kartu.width - 1, kartu.height - 1],
            outline=(90, 66, 40, 255), width=tebal)
    fr.paste(kartu, (round(r[0]), round(r[1])))
    fr.alpha_composite(lihat(rel, cam, out_w, out_h))
    return fr.convert("RGB"), k


def isi_blok(cfg, b):
    """Gambar isi kartu resolusi penuh: still asli, atau placeholder
    bertanda hanya di pratinjau."""
    if b.get("still"):
        return Image.open(b["still"]).convert("RGB")
    return kartu_blok(cfg, b, 1280, 720)


def buat_frame_pada(cfg, dari, ke, out_w, out_h, halaman, rel, peta):
    letak = tata_letak_blok(cfg)
    kode = [b["kode"] for b in cfg["blok"]]
    i_dari, i_ke = kode.index(dari), kode.index(ke)
    l_dari, l_ke = letak[i_dari], letak[i_ke]
    isi_dari = isi_blok(cfg, l_dari["blok"])
    isi_ke = isi_blok(cfg, l_ke["blok"])
    tujuan = l_ke["blok"]
    jeda = data_transisi(cfg, dari, ke)
    fase = fase_transisi(jeda)
    still_penuh = isi_cover(isi_ke, out_w, out_h)
    peta_penuh = isi_cover(peta, out_w, out_h)
    cam_penuh = kamera(PAGE_W / 2, PAGE_H / 2, PAGE_W, out_w, out_h)
    lebar_rel = PAGE_W * LEBAR_REL
    cam_rel_dari = kamera(l_dari["x"], RAIL_Y, lebar_rel, out_w, out_h)
    cam_rel_ke = kamera(l_ke["x"], RAIL_Y, lebar_rel, out_w, out_h)
    total = sum(d for _, d in fase)
    batas, t = [], 0.0
    for nama, dur in fase:
        batas.append((nama, t, t + dur))
        t += dur

    def dorong(im, skala):
        """Push-in/settle: crop tengah 1/skala lalu skala ke frame."""
        w, h = im.width / skala, im.height / skala
        x0, y0 = (im.width - w) / 2, (im.height - h) / 2
        return im.crop((round(x0), round(y0), round(x0 + w),
                        round(y0 + h))).resize((out_w, out_h), Image.LANCZOS)

    def frame_pada(tt):
        tt = min(max(tt, 0.0), total - 1e-6)
        nama, a, b = next(x for x in batas if x[1] <= tt < x[2])
        u = min(max((tt - a) / (b - a), 0), 1)
        if nama == "zoom-out":
            # still blok asal fullscreen menyusut ke kartunya, kamera
            # mundur ke halaman penuh (kebalikan zoom-still).
            fr, _ = bingkai_kartu(halaman, rel, l_dari, isi_dari, 1 - u,
                                  out_w, out_h, cam_penuh)
            return fr
        if nama == "tahan-penuh":
            return lihat(halaman, cam_penuh, out_w, out_h)
        if nama == "zoom-in-rel":
            cam = tuple(lerp(p, q, ease(u))
                        for p, q in zip(cam_penuh, cam_rel_dari))
            return lihat(halaman, cam, out_w, out_h)
        if nama == "geser-rel":
            cam = tuple(lerp(p, q, ease(u))
                        for p, q in zip(cam_rel_dari, cam_rel_ke))
            return lihat(halaman, cam, out_w, out_h)
        if nama == "layang-node":
            # transisi biasa: tanpa jeda diam, kamera melayang pelan
            # (push-in 3%) di node tujuan selama kata terakhir JN.
            x0, y0, lw, lh = cam_rel_ke
            k = 1 - 0.03 * ease(u)
            cam = kamera(x0 + lw / 2, y0 + lh / 2, lw * k, out_w, out_h)
            return lihat(halaman, cam, out_w, out_h)
        if nama in ("jeda-rel", "tahan-judul", "quote-rel"):
            fr = lihat(halaman, cam_rel_ke, out_w, out_h)
            if nama == "quote-rel":
                # judul + band tetap penuh dari hening; quote masuk
                # terpisah (fade 0,4) dan keluar bersama judul.
                keluar = min(1, (b - tt) / 0.4)
                aq = min(1, (tt - a) / 0.4, keluar)
                return overlay_jeda(fr, jeda, max(keluar, 0), max(aq, 0))
            mulai = float(jeda.get("judul_masuk_dtk", 0.0))
            a_jeda = next(x[1] for x in batas if x[0] == "jeda-rel")
            alpha = min(1, max(0.0, (tt - a_jeda - mulai) / 0.4))
            if nama == "tahan-judul":
                alpha = min(alpha, (b - tt) / 0.4)
            return overlay_jeda(fr, jeda, max(alpha, 0))
        if nama == "zoom-still":
            fr, k = bingkai_kartu(halaman, rel, l_ke, isi_ke, u,
                                  out_w, out_h, cam_rel_ke)
            return rel_di_atas_fullscreen(fr, cfg, tujuan, k)
        if nama == "still-fullscreen":
            return rel_di_atas_fullscreen(still_penuh.copy(), cfg, tujuan)
        # ke-peta: push-in still (rel di atasnya) lalu CUT BERSIH ke
        # peta yang mengendap; frame peta tanpa rel/timeline.
        if u < 0.5:
            fr = dorong(isi_cover(isi_ke, out_w * 2, out_h * 2),
                        1 + PUSH * ease(u / 0.5))
            return rel_di_atas_fullscreen(fr, cfg, tujuan)
        return dorong(isi_cover(peta, out_w * 2, out_h * 2),
                      1 + PUSH * (1 - ease((u - 0.5) / 0.5)))

    return frame_pada, batas, total


def render(cfg, dari, ke, out, contact_sheet=None, rel_out=None,
           lebar=960, fps=30, pratinjau=False):
    blok = {b["kode"]: b for b in cfg["blok"]}
    if dari not in blok or ke not in blok:
        gagal(f"blok dari/ke tidak ada di config: {dari} -> {ke}")
    wajib_path(out, pratinjau)
    for p in (contact_sheet, rel_out):
        if p:
            wajib_path(p, pratinjau)
    tujuan = dict(blok[ke])
    tujuan["tujuan"] = True
    cfg = dict(cfg)
    cfg["blok"] = [tujuan if b["kode"] == ke else b for b in cfg["blok"]]
    hasil = checklist(cfg, dari, ke)
    cetak_checklist(hasil)
    if not all(h["lolos"] for h in hasil) and not pratinjau:
        gagal("checklist 5 masukan belum semua lolos — render final "
              "ditolak (pakai --pratinjau hanya untuk pratinjau "
              "placeholder, bukan final)")
    audio = cfg.get("audio_transisi")
    if not pratinjau and not (audio and pathlib.Path(audio).exists()):
        gagal("audio transisi nyata (config audio_transisi) belum ada — "
              "pink noise hanya boleh di pratinjau")
    if pratinjau:
        print(f"MODE PRATINJAU: placeholder boleh, watermark "
              f"'{TANDA_PRATINJAU}' di tiap frame, hasil BUKAN final")
    aset = gate_aset(cfg, tujuan)
    if not tujuan.get("still") and not pratinjau:
        gagal(f"still blok tujuan {ke} belum ada")
    if not tujuan.get("peta"):
        gagal(f"frame peta blok tujuan {ke} tidak dinyatakan di config")
    cfg["_pratinjau"] = pratinjau
    halaman, rel, xs = susun_halaman(cfg)
    if rel_out:
        simpan_png(cap_pratinjau(rel) if pratinjau else rel, rel_out,
                   pratinjau)
        print(f"rel image digambar code -> {rel_out}")
    peta = Image.open(tujuan["peta"]).convert("RGB")
    out_w, out_h = lebar, lebar * 9 // 16
    frame_pada, batas, total = buat_frame_pada(
        cfg, dari, ke, out_w, out_h, halaman.convert("RGB"), rel, peta)
    if pratinjau:
        dasar = frame_pada
        frame_pada = lambda tt: cap_pratinjau(dasar(tt))  # noqa: E731
    if pratinjau:
        masuk_audio = ["-f", "lavfi", "-i",
                       "anoisesrc=color=pink:amplitude=0.012:sample_rate=48000",
                       "-af", "lowpass=f=400,volume=0.5"]
    else:
        masuk_audio = ["-i", str(audio)]
    meta = (["-metadata", f"comment={TANDA_PRATINJAU}"] if pratinjau
            else [])
    cmd = (["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", f"{out_w}x{out_h}", "-r", str(fps), "-i", "-"]
           + masuk_audio + meta +
           ["-t", f"{total:.2f}", "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-crf", "18", "-c:a", "aac", "-shortest", str(out)])
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                            stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL)
    n = int(total * fps)
    for i in range(n):
        proc.stdin.write(frame_pada(i / fps).tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        gagal("ffmpeg gagal render")
    print(f"render {dari}->{ke}: {out} {total:.1f} dtk {out_w}x{out_h} "
          f"aset lolos gate: {len(aset)}")
    for nama, a, b in batas:
        print(f"  fase {nama}: {a:.1f}-{b:.1f} dtk")
    print("TERTUNDA vonis Skipper:\n- " + "\n- ".join(TERTUNDA_VONIS))
    if contact_sheet:
        tengah = {n: (a + b) / 2 for n, a, b in batas}
        kunci_rel = next((k for k in ("quote-rel", "jeda-rel",
                                      "layang-node") if k in tengah))
        contoh = [("1 zoom-out", tengah["zoom-out"]),
                  (f"2 {kunci_rel}", tengah[kunci_rel]),
                  ("3 still fullscreen + rel", tengah["still-fullscreen"]),
                  ("4 peta", total - 0.05)]
        sheet = Image.new("RGB", (out_w * 2, (out_h + 34) * 2),
                          (243, 226, 188))
        d = ImageDraw.Draw(sheet)
        for i, (label, tt) in enumerate(contoh):
            fr = frame_pada(tt)
            x = (i % 2) * out_w
            y = (i // 2) * (out_h + 34)
            sheet.paste(fr, (x, y))
            d.text((x + 12, y + out_h + 5), f"{label} ({tt:.1f} dtk)",
                   font=font(24), fill=INK)
        simpan_png(sheet, contact_sheet, pratinjau)
        print(f"contact sheet -> {contact_sheet}")
    return total


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    for nama in ("cek", "checklist", "render", "mockup"):
        s = sub.add_parser(nama)
        s.add_argument("--config", required=True)
        if nama in ("checklist", "render", "mockup"):
            s.add_argument("--dari", required=True)
            s.add_argument("--ke", required=True)
        if nama == "mockup":
            s.add_argument("--out", required=True)
            s.add_argument("--lebar", type=int, default=1920)
        if nama == "render":
            s.add_argument("--out", required=True)
            s.add_argument("--contact-sheet")
            s.add_argument("--rel-out")
            s.add_argument("--lebar", type=int, default=960)
            s.add_argument("--pratinjau", action="store_true")
    args = p.parse_args()
    cfg = muat_config(args.config)
    if args.cmd == "checklist":
        return 0 if cetak_checklist(checklist(cfg, args.dari, args.ke)) else 1
    if args.cmd == "cek":
        aset = gate_aset(cfg, {})
        rel, _, _ = gambar_rel_image(cfg)
        print(f"OK: background ada + lolos gate ({len(aset)} aset), "
              f"rel image bisa digambar dari {len(cfg['arc'])} arc / "
              f"{len(cfg['blok'])} blok, judul episode: "
              f"{cfg['judul_episode']}")
        return 0
    if args.cmd == "mockup":
        return mockup(cfg, args.dari, args.ke, args.out, args.lebar)
    render(cfg, args.dari, args.ke, args.out, args.contact_sheet,
           args.rel_out, args.lebar, pratinjau=args.pratinjau)
    return 0


def mockup(cfg, dari, ke, out, lebar=1920):
    """Contoh image saja (izin Skipper 15:09): placeholder tertandai,
    watermark pratinjau di piksel + metadata, checklist dicetak jujur;
    exit 3 bila checklist gagal (bukan final)."""
    wajib_path(out, True)
    hasil = checklist(cfg, dari, ke)
    lolos = cetak_checklist(hasil)
    cfg = dict(cfg)
    cfg["_pratinjau"] = True
    halaman, _, _ = susun_halaman(cfg)
    im = cap_pratinjau(halaman.resize((lebar, lebar * 9 // 16),
                                      Image.LANCZOS))
    simpan_png(im, out, True)
    print(f"MOCKUP image saja -> {out} (bertanda pratinjau, bukan final)")
    return 0 if lolos else 3


if __name__ == "__main__":
    sys.exit(main())
