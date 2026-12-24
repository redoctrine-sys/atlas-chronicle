#!/usr/bin/env python3
"""Tes Rel Fullscreen Engine: checklist, gate, model rel terkunci 14:55."""
import copy
import datetime
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import rel_fullscreen_engine as rf

CFG = rf.urai_path(json.loads((pathlib.Path(__file__).parent /
                               "contoh-baghdad-blok3-blok4.json").read_text()))
WAR_BASI = str(pathlib.Path(
    "~/workspace/your_files/blok4-produksi-war-20261223.png").expanduser())
# Waktu fixture "segar" selalu sesudah kunci terakhir di registry.
SEGAR = (max(
    datetime.datetime.fromisoformat(k["waktu"]) for k in json.loads(
        (rf.ROOT / "tools" / "kunci-aturan.json").read_text(encoding="utf-8")
    )["kunci"]) + datetime.timedelta(minutes=1)).isoformat()


def cek(nama, fn):
    try:
        fn()
    except SystemExit as e:
        print(f"LOLOS {nama}: gagal keras -> {e}")
        return
    raise AssertionError(f"GAGAL {nama}: seharusnya gagal keras")


# 1. Background tidak ada = gagal (tidak mengarang pengganti).
c = copy.deepcopy(CFG)
c["background"] = "/tmp/tidak-ada-background.png"
p = pathlib.Path("/tmp/rel-test-config.json")
p.write_text(json.dumps(c))
cek("background-hilang", lambda: rf.muat_config(p))

# 2. Data arc kosong = rel image tidak bisa digambar = gagal.
c = copy.deepcopy(CFG)
c["arc"] = []
p.write_text(json.dumps(c))
cek("arc-kosong", lambda: rf.muat_config(p))

# 3. Arc tanpa warna = gagal.
c = copy.deepcopy(CFG)
del c["arc"][0]["warna"]
p.write_text(json.dumps(c))
cek("arc-tanpa-warna", lambda: rf.muat_config(p))

# 4. Aset basi (frame war berbanner 09:23) ditolak gate.
gate = rf._gate()
masalah = gate.periksa(WAR_BASI)
assert masalah, "frame war basi seharusnya ditolak"
print("LOLOS gate-aset-basi:", masalah[0][:110])

# 5. Model rel terkunci 14:55: rel rapat tengah, font arc sangat
#    kecil, node kecil, TANPA angka tahun di rel, still kecil beragam
#    tegak acak atas-bawah, caption tahun+deskripsi bawah still.
m = rf.model_rel(CFG)
assert m["jarak_rel"] <= 44 and m["font_arc"] <= 32, m
assert m["radius_node"] <= 10 and 5 <= m["tebal_rel"] <= 9, m
rel, xs, y_arc = rf.gambar_rel_image(CFG)
ys = sorted(y_arc.values())
assert ys[-1] - ys[0] == (len(CFG["arc"]) - 1) * m["jarak_rel"]
assert abs((ys[0] + ys[-1]) / 2 - rf.RAIL_Y) < 1, "klaster rel di tengah"
px = rel.load(); merah = tuple(CFG["arc"][1]["warna"])
assert px[xs[3], round(y_arc["baghdad"])][:3] == merah, "node kecil di rel arc"
# Tidak ada teks tahun di pita rel: piksel berwarna arc di pita hanya
# garis/node/leader (cek tidak ada halo caption tahun lama).
halo = (243, 226, 188)
assert not any(px[x, y][:3] == halo and px[x, y][3] == 215
               for x in range(xs[3] - 140, xs[3] + 140)
               for y in range(rf.RAIL_Y - 220, rf.RAIL_Y - 60)), \
    "halo angka tahun lama masih di rel"
letak = rf.tata_letak_blok(CFG)
assert len({round(x["skala"], 3) for x in letak}) > 1, "ukuran still beragam"
assert all(x["w"] > x["h"] and x["w"] <= 520 for x in letak), "still kecil tegak"
assert {x["atas"] for x in letak} == {True, False}, "acak atas-bawah"
b1, b2 = rf.teks_caption(CFG["blok"][3])
assert CFG["blok"][3]["tahun"] in b1 and b2 == CFG["blok"][3]["deskripsi"]
print("LOLOS model-rel-terkunci-1455: rapat tengah, node kecil, "
      "tanpa tahun di rel, still kecil beragam, caption bawah still")

# 6. Rel di atas fullscreen: garis rel melintas frame still.
from PIL import Image
fr = rf.rel_di_atas_fullscreen(Image.new("RGB", (960, 540), (0, 0, 0)),
                               CFG, CFG["blok"][3])
y = int(540 * 0.62)
assert fr.getpixel((100, y)) == merah, "rel tidak di atas fullscreen"
print("LOLOS rel-di-atas-fullscreen")

# 7. Background dipakai apa adanya (generate ulang utuh, tanpa patch
#    judul code — Skipper 14:27/15:13).
bg = rf.siapkan_background(CFG)
assert bg.size == (rf.PAGE_W, rf.PAGE_H)
print("LOLOS background-apa-adanya:", CFG["judul_episode"])

# 8. Checklist 5 masukan: tiap butir hilang satu-satu = butir itu gagal.
def butir_gagal(cfg, no):
    h = rf.checklist(cfg, "blok3", "blok4")
    assert len(h) == 5 and not h[no - 1]["lolos"], (no, h)
    print(f"LOLOS checklist-butir{no}-hilang-gagal:", h[no - 1]["bukti"][:90])

c = copy.deepcopy(CFG); c["background"] = "/tmp/tidak-ada.png"; butir_gagal(c, 1)
c = copy.deepcopy(CFG); c["arc"] = []; butir_gagal(c, 2)
c = copy.deepcopy(CFG); del c["script"]; butir_gagal(c, 3)
c = copy.deepcopy(CFG); c["script"]["penanda"] = ["PENANDA-TIDAK-ADA"]; butir_gagal(c, 3)
butir_gagal(copy.deepcopy(CFG), 4)  # still blok1/2/3/5 placeholder
c = copy.deepcopy(CFG); c["blok"][3]["peta"] = "/tmp/tidak-ada-peta.png"; butir_gagal(c, 5)
c = copy.deepcopy(CFG)
c["blok"][3]["peta"] = WAR_BASI
butir_gagal(c, 5)  # peta basi berbanner ditolak gate

# 10. Render final menolak bila checklist gagal (tanpa --pratinjau).
cek("render-final-checklist-gagal",
     lambda: rf.render(copy.deepcopy(CFG), "blok3", "blok4", "/tmp/x.mp4"))

# 11. Koreksi Skipper 15:11: mockup 30 still tanpa tumpang kartu/
#     caption, rel rapat, leader line bertemu node rel arc-nya.
MOCK = rf.urai_path(json.loads((pathlib.Path(__file__).parent / "contoh" /
                                "mockup-baghdad-30.json").read_text()))
assert rf.validasi_tata_letak(MOCK) == [], rf.validasi_tata_letak(MOCK)
rel_m, xs_m, y_m = rf.gambar_rel_image(MOCK)
px_m = rel_m.load()
for letak in rf.tata_letak_blok(MOCK):
    awal, node = rf.ujung_leader(MOCK, letak)
    warna = tuple(next(a["warna"] for a in MOCK["arc"]
                       if a["nama"] == letak["blok"]["arc"]))
    assert node[1] == y_m[letak["blok"]["arc"]]
    assert px_m[node[0], round(node[1])][:3] == warna, "node di rel"
    tengah = round((awal[1] + node[1]) / 2)
    assert px_m[node[0], tengah][:3] == warna, "leader tidak kontinu ke rel"
print("LOLOS koreksi-1511: 30 still tanpa tumpang, leader bertemu node rel")

# ------------------------------------------------------------------
# Perbaikan review Opus 2026-12-23 sore (perintah Skipper 15:57).
# Fixture sintetis lolos-penuh di folder sementara: naskah 3 blok,
# still unik per blok tercatat manifest, peta segar tercatat. Bukan
# bahan produksi; hanya membuktikan jalur lolos + tiap celah ditolak.
import subprocess
import tempfile

GATE = [sys.executable, str(rf.ROOT / "tools" / "cek_aset_basi.py")]
TD = pathlib.Path(tempfile.mkdtemp(prefix="rel-fixture-"))
NASKAH = TD / "naskah-fixture.md"
NASKAH.write_text("""# NASKAH FIXTURE
### Blok 1 — satu
- **B1-01** [TAHUN: 1251] — Berke rules the west. Family cracks open.
- **JN1** [TAHUN: 1257] — [JEDA NAPAS] Next, two directions.
### Blok 2 — dua
- **B2-01** [TAHUN: 1256] — Dali loses its king.
- **[QUOTE LAYAR]** "They came and departed." — sumber uji, label tahun.
- **[QUOTE LAYAR]** "Sky weeps blood." — JANGAN TAMPILKAN sebelum terverifikasi.
### Blok 3 — tiga
- **B3-01** [TAHUN: 1256] — Maymun-Diz surrenders.
- **B3-02** [TAHUN: 1256] — The fortress surrendered on its imam's order, and surrender saved no one in the valley.
""", encoding="utf-8")
WARNA = [(150, 60, 40), (60, 110, 150), (90, 140, 60)]
STILL = []
for n, w in zip((1, 2, 3), WARNA):
    d = TD / f"still-blok0{n}"
    d.mkdir()
    f = d / f"B{n}-01-uji.png"
    im = Image.new("RGB", (1280, 720), w)
    ImageDraw = __import__("PIL.ImageDraw", fromlist=["Draw"])
    ImageDraw.Draw(im).rectangle([500, 250, 780, 470], fill=(250, 250, 250))
    im.save(f)
    STILL.append(f)
PETA = TD / "peta-blok2-region.png"
# Warna wajib masuk range coklat acuan region (241,220,163);
# fixture hijau lama (20,200,30) sekarang ditolak gate warna
# (perbaikan Skipper 2026-12-23 19:22).
Image.new("RGB", (1920, 1080), (241, 220, 163)).save(PETA)
for f, lv in [(STILL[0], "still"), (STILL[1], "still"), (STILL[2], "still"),
              (PETA, "region")]:
    r = subprocess.run(GATE + ["catat", "--level", lv, "--waktu",
                               SEGAR, str(f)],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr

FIX = copy.deepcopy(CFG)
FIX["script"] = {"path": str(NASKAH), "penanda": ["JN1", "QUOTE LAYAR",
                                                  "B2-01"]}
FIX["blok"] = [
    {"kode": "blok1", "arc": "mongol-world", "tahun": "1251",
     "label": "Berke", "posisi": "atas", "still": str(STILL[0]),
     "deskripsi": "Berke rules the west."},
    {"kode": "blok2", "arc": "baghdad", "tahun": "1256", "label": "Dali",
     "posisi": "bawah", "still": str(STILL[1]), "peta": str(PETA),
     "peta_level": "region",
     "deskripsi": "Dali loses its king."},
    {"kode": "blok3", "arc": "aftermath", "tahun": "1256",
     "label": "Maymun-Diz", "posisi": "atas", "still": str(STILL[2]),
     "deskripsi": "Maymun-Diz surrenders."},
]
FIX["transisi"] = {"blok1->blok2": {
    "jenis": "batas_babak",
    "judul_babak": "ACT I", "quote": {"teks": "They came and departed.",
                                      "atribusi": "uji",
                                      "terverifikasi": True}}}


def lolos_semua(cfg, dari="blok1", ke="blok2"):
    return rf.checklist(cfg, dari, ke)


h = lolos_semua(FIX)
assert all(x["lolos"] for x in h), [x for x in h if not x["lolos"]]
print("LOLOS fixture-lolos-penuh: 5 butir lolos dengan bahan unik tercatat")

# 11b. Gate warna acuan (Skipper 2026-12-23 19:22): peta pucat
# tercatat segar tetap GAGAL butir 5; tanpa peta_level juga gagal.
PETA_PUCAT = TD / "peta-blok2-region-pucat.png"
Image.new("RGB", (1920, 1080), (210, 210, 190)).save(PETA_PUCAT)
r = subprocess.run(GATE + ["catat", "--level", "region", "--waktu",
                           SEGAR, str(PETA_PUCAT)],
                   capture_output=True, text=True)
assert r.returncode == 0, r.stdout + r.stderr
c = copy.deepcopy(FIX); c["blok"][1]["peta"] = str(PETA_PUCAT)
h = lolos_semua(c)
assert not h[4]["lolos"] and "median tan" in h[4]["bukti"], h[4]
print("LOLOS peta-pucat-ditolak-gate-warna:", h[4]["bukti"][:100])
c = copy.deepcopy(FIX); del c["blok"][1]["peta_level"]
h = lolos_semua(c)
assert not h[4]["lolos"] and "peta_level" in h[4]["bukti"], h[4]
print("LOLOS peta-tanpa-level-ditolak:", h[4]["bukti"][:100])


def gagal_butir(cfg, no, kata, nama):
    h = lolos_semua(cfg)
    assert not h[no - 1]["lolos"] and kata in h[no - 1]["bukti"], \
        (nama, h[no - 1])
    print(f"LOLOS {nama}: butir {no} gagal -> {h[no - 1]['bukti'][:100]}")


# 12. P0-1 small description kosong / placeholder / bukan dari script /
#     caption terpotong / label placeholder = butir 3 gagal.
c = copy.deepcopy(FIX); c["blok"][0]["deskripsi"] = ""
gagal_butir(c, 3, "kosong", "deskripsi-kosong")
c = copy.deepcopy(FIX); del c["blok"][1]["deskripsi"]
gagal_butir(c, 3, "kosong", "deskripsi-hilang")
c = copy.deepcopy(FIX); c["blok"][0]["deskripsi"] = "small description contoh"
gagal_butir(c, 3, "placeholder", "deskripsi-placeholder")
c = copy.deepcopy(FIX); c["blok"][2]["label"] = "Contoh blok 3"
gagal_butir(c, 3, "label placeholder", "label-placeholder")
c = copy.deepcopy(FIX); c["blok"][0]["deskripsi"] = "Keluarga Mongol mulai retak."
gagal_butir(c, 3, "tidak ditemukan di script", "deskripsi-bukan-script")
c = copy.deepcopy(FIX)
c["blok"][2]["deskripsi"] = ("The fortress surrendered on its imam's order, "
                             "and surrender saved no one in the valley.")
gagal_butir(c, 3, "terpotong", "caption-terpotong")
assert rf._bungkus("satu dua tiga empat lima enam tujuh delapan sembilan "
                   "sepuluh sebelas dua belas", rf.font(22), 120).__len__() > 2
# Daftar deskripsi terkunci sebagai sumber alternatif.
dk = TD / "deskripsi-terkunci.json"
dk.write_text(json.dumps({"deskripsi": {"blok1": "Berke takes the west."}}))
c = copy.deepcopy(FIX); c["blok"][0]["deskripsi"] = "Berke takes the west."
c["script"]["deskripsi_terkunci"] = str(dk)
assert all(x["lolos"] for x in lolos_semua(c)), lolos_semua(c)
print("LOLOS deskripsi-dari-daftar-terkunci")

# 13. Quote: teks wajib di baris [QUOTE LAYAR] naskah yang tidak bertanda
#     JANGAN TAMPILKAN; bendera terverifikasi config saja tidak cukup.
c = copy.deepcopy(FIX)
c["transisi"]["blok1->blok2"]["quote"]["teks"] = "Sky weeps blood."
gagal_butir(c, 3, "JANGAN TAMPILKAN", "quote-jangan-tampilkan")
c = copy.deepcopy(FIX)
c["transisi"]["blok1->blok2"]["quote"]["teks"] = "Quote karangan."
gagal_butir(c, 3, "tidak ditemukan", "quote-bukan-naskah")
c = copy.deepcopy(FIX); c["quote"] = FIX["transisi"]["blok1->blok2"]["quote"]
p.write_text(json.dumps(c))
cek("quote-global-ditolak", lambda: rf.muat_config(p))

# 14. P0-2 still duplikat (path sama / salinan sha sama) = butir 4 gagal
#     (menggantikan tes lama #9 yang membuktikan duplikat lolos).
c = copy.deepcopy(FIX)
for b in c["blok"]:
    b["still"] = str(STILL[1])
gagal_butir(c, 4, "duplikat", "still-duplikat-path")
salinan = TD / "still-blok03" / "B3-02-salinan.png"
salinan.write_bytes(STILL[1].read_bytes())
subprocess.run(GATE + ["catat", "--level", "still", "--waktu",
                       SEGAR, str(salinan)],
               check=True, capture_output=True)
c = copy.deepcopy(FIX); c["blok"][2]["still"] = str(salinan)
gagal_butir(c, 4, "duplikat", "still-duplikat-salinan")
c = copy.deepcopy(FIX); c["blok"][2]["still"] = str(STILL[0])
gagal_butir(c, 4, "duplikat", "still-blok-lain")

# 15. P0-3 config dipangkas / urutan beda / shot plan tidak tercakup =
#     butir 4 gagal walau semua still yang tersisa lolos.
c = copy.deepcopy(FIX); c["blok"] = c["blok"][:2]
gagal_butir(c, 4, "!= naskah", "config-dipangkas")
c = copy.deepcopy(FIX); c["blok"] = [c["blok"][1], c["blok"][0], c["blok"][2]]
gagal_butir(c, 4, "urutan beda", "config-urutan-beda")
sp = TD / "shot_plan.json"
sp.write_text(json.dumps({"blok": [{"blok_nomor": 4}]}))
c = copy.deepcopy(FIX); c["shot_plan"] = str(sp)
gagal_butir(c, 4, "shot plan", "shot-plan-tidak-tercakup")
h = rf.checklist(copy.deepcopy(CFG), "blok3", "blok4")
assert not h[3]["lolos"] and "!= naskah" in h[3]["bukti"], h[3]
print("LOLOS config-baghdad-5-blok-vs-naskah-25:", h[3]["bukti"][:80])

# 16. Render final: tanpa audio transisi nyata ditolak walau checklist
#     lolos; path final bernama pratinjau ditolak; pratinjau tanpa nama
#     pratinjau ditolak.
cek("render-final-tanpa-audio",
    lambda: rf.render(copy.deepcopy(FIX), "blok1", "blok2",
                      str(TD / "klip.mp4")))
cek("render-final-nama-pratinjau",
    lambda: rf.render(copy.deepcopy(FIX), "blok1", "blok2",
                      str(TD / "klip-pratinjau.mp4")))
cek("render-pratinjau-nama-bebas",
    lambda: rf.render(copy.deepcopy(FIX), "blok1", "blok2",
                      str(TD / "klip.mp4"), pratinjau=True))

# 17. P1-6 mockup/pratinjau bertanda di piksel + metadata, exit 3 bila
#     checklist gagal, gate menolak keluarannya sebagai input final.
out_m = TD / "rel-mockup-uji.png"
kode = rf.mockup(copy.deepcopy(CFG), "blok3", "blok4", str(out_m), 960)
assert kode == 3, kode
im_m = Image.open(out_m)
assert rf.ada_cap_pratinjau(im_m), "watermark pratinjau tidak ada di piksel"
assert "PRATINJAU" in im_m.info.get("atlas_status", "")
assert gate.periksa(out_m), "gate tidak menolak keluaran mockup"
cek("mockup-nama-bebas",
    lambda: rf.mockup(copy.deepcopy(CFG), "blok3", "blok4",
                      str(TD / "halaman.png"), 960))
print("LOLOS mockup-bertanda: watermark piksel + metadata, exit 3, "
      "gate menolak")

# 18. P1-10 gerak urutan 15:07 tanpa crossfade: fase berurutan, frame
#     awal = still blok asal fullscreen, still tujuan membesar dari
#     kartunya (kontinu), masuk peta = cut bersih (satu loncatan, bukan
#     blend), frame peta tanpa rel.
import numpy as np
src = (pathlib.Path(__file__).parent / "rel_fullscreen_engine.py").read_text()
assert "Image.blend" not in src, "crossfade Image.blend masih dipakai"
# Vonis Skipper 2026-12-23 17:40: fase per jenis transisi.
assert [n for n, _ in rf.FASE] == [
    "zoom-out", "tahan-penuh", "zoom-in-rel", "geser-rel", "layang-node",
    "zoom-still", "still-fullscreen", "ke-peta"], rf.FASE
assert "jeda-rel" not in dict(rf.FASE), "transisi biasa tanpa hening"
f_bb = dict(rf.fase_transisi(FIX["transisi"]["blok1->blok2"]))
assert [n for n, _ in rf.fase_transisi(FIX["transisi"]["blok1->blok2"])][4:6] \
    == ["jeda-rel", "quote-rel"], "batas babak: hening dulu lalu quote"
assert f_bb["jeda-rel"] == 3.0 and f_bb["quote-rel"] == 7.0
f_pk = dict(rf.fase_transisi({"jenis": "pukulan"}))
assert f_pk["jeda-rel"] == 3.0 and "quote-rel" not in f_pk
f_tj = dict(rf.fase_transisi({"jenis": "batas_babak", "judul_babak": "A"}))
assert f_tj["jeda-rel"] == 3.0 and f_tj["tahan-judul"] == 1.5
for jenis in ("biasa", "pukulan", "batas_babak"):
    f = dict(rf.fase_transisi({"jenis": jenis}))
    assert f["still-fullscreen"] + f["ke-peta"] / 2 <= 1.4 + 1e-9, \
        "masuk peta <=1,4 dtk sesudah still penuh"
# JN di atas gerak rel: gerak (sampai mendarat/layang) = durasi JN.
for jenis, dj in (("biasa", 17.4), ("pukulan", 11.1), ("biasa", 2.0)):
    f = rf.fase_transisi({"jenis": jenis, "durasi_jn_dtk": dj})
    nama = [n for n, _ in f]
    akhir = nama.index("layang-node" if jenis == "biasa" else "jeda-rel")
    if jenis != "biasa":
        akhir -= 1
    gerak = sum(d for _, d in f[:akhir + 1])
    assert abs(gerak - max(dj, 6.3 if jenis == "biasa" else 4.8)) < 1e-6, \
        (jenis, dj, gerak)
for buruk, pesan in (({"jenis": "biasa", "quote": {"teks": "x"}},
                      "quote hanya di batas babak"),
                     ({"jenis": "pukulan", "judul_babak": "A"},
                      "judul babak hanya"),
                     ({"fase_dtk": {"jeda-rel": 1.0}}, "terkunci vonis"),
                     ({"fase_dtk": {"still-fullscreen": 2.0}},
                      "terkunci vonis"),
                     ({"jenis": "jeda"}, "tidak dikenal")):
    m = rf.masalah_transisi(buruk)
    assert any(pesan in x for x in m), (buruk, m)
c = copy.deepcopy(FIX); c["transisi"]["blok1->blok2"]["jenis"] = "biasa"
p = TD / "cfg-quote-biasa.json"; p.write_text(json.dumps(c))
cek("quote-transisi-biasa-ditolak", lambda: rf.muat_config(p))
print("LOLOS fase-vonis-1740: JN di gerak rel, hening hanya batas babak/"
      "pukulan, quote 7 dtk sesudah hening, masuk peta <=1,4 dtk")
c = copy.deepcopy(FIX)
c["blok"][1]["tujuan"] = True
c["_pratinjau"] = False
halaman, rel_l, _ = rf.susun_halaman(c)
OW, OH = 320, 180
fp, batas, total = rf.buat_frame_pada(c, "blok1", "blok2", OW, OH,
                                      halaman, rel_l,
                                      Image.open(PETA).convert("RGB"))
arr = lambda im: np.asarray(im, dtype=np.float32)  # noqa: E731
awal = arr(fp(0.0))
assert np.abs(awal - arr(rf.isi_cover(Image.open(STILL[0]), OW, OH))).mean() < 6, \
    "frame awal bukan still blok asal fullscreen"
fps = 30
fr = [arr(fp(i / fps)) for i in range(int(total * fps))]
loncat = [float(np.abs(fr[i + 1] - fr[i]).mean()) for i in range(len(fr) - 1)]
a_peta = next(a for n, a, b in batas if n == "ke-peta")
i_cut = max(range(len(loncat)), key=lambda i: loncat[i])
assert abs(i_cut / fps - (a_peta + 0.6)) < 0.1, (i_cut / fps, a_peta)
besar = [i for i, v in enumerate(loncat) if v > 25]
assert besar == [i_cut], ("ada loncatan/cut lain selain masuk peta",
                          [(i / fps, loncat[i]) for i in besar])
akhir = arr(fp(total - 1e-3))
hijau = arr(rf.isi_cover(Image.open(PETA).convert("RGB"), OW, OH))
assert np.abs(akhir - hijau).mean() < 2, "frame peta tidak bersih (rel?)"
i_mid = int((a_peta + 0.3) * fps)
assert fr[i_mid][..., 1].mean() < 150, "still masih terlihat? (cek fase)"
assert all(fr[i][..., 1].mean() > 150
           for i in range(i_cut + 1, len(fr))), "campuran still+peta"
print(f"LOLOS gerak-1507-tanpa-crossfade: {len(batas)} fase, "
      f"loncatan terbesar hanya cut masuk peta {i_cut / fps:.2f} dtk "
      f"({loncat[i_cut]:.0f}), lainnya maks "
      f"{max(v for i, v in enumerate(loncat) if i != i_cut):.1f}")

# 19. Vonis 17:40 transisi biasa: tanpa jeda diam, JN di atas gerak,
#     layang-node bergerak (bukan frame beku), satu-satunya cut = peta.
c = copy.deepcopy(FIX)
c["transisi"] = {"blok1->blok2": {"jenis": "biasa", "durasi_jn_dtk": 9.0}}
c["blok"][1]["tujuan"] = True
c["_pratinjau"] = False
fp, batas, total = rf.buat_frame_pada(c, "blok1", "blok2", OW, OH,
                                      halaman, rel_l,
                                      Image.open(PETA).convert("RGB"))
assert "jeda-rel" not in [n for n, _, _ in batas]
fr = [arr(fp(i / fps)) for i in range(int(total * fps))]
loncat = [float(np.abs(fr[i + 1] - fr[i]).mean()) for i in range(len(fr) - 1)]
besar = [i for i, v in enumerate(loncat) if v > 25]
a_peta = next(a for n, a, b in batas if n == "ke-peta")
assert len(besar) == 1 and abs(besar[0] / fps - (a_peta + 0.6)) < 0.1, besar
a_l, b_l = next((a, b) for n, a, b in batas if n == "layang-node")
geser_layang = float(np.abs(fr[int(b_l * fps) - 1]
                            - fr[int(a_l * fps) + 1]).mean())
assert geser_layang > 0.5, f"layang-node beku (beda {geser_layang:.2f})"
gerak = next(b for n, a, b in batas if n == "layang-node")
assert abs(gerak - 9.0) < 1e-6, gerak
print(f"LOLOS transisi-biasa-1740: tanpa hening, gerak {gerak:.1f} dtk = JN, "
      f"total {total:.1f} dtk, satu cut masuk peta")

print("SEMUA TES LOLOS")
