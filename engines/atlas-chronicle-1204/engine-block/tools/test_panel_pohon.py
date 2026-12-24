#!/usr/bin/env python3
"""Tes panel A3 (X3) dan pohon keluarga. Jalankan: python3 test_panel_pohon.py
[--keluar DIR] untuk menyimpan frame uji PNG."""
import copy
import hashlib
import json
import os
import sys
import tempfile

from PIL import Image, ImageDraw

SINI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(SINI, "..", "mapstyle"))
import panel_datasheet as pd  # noqa: E402
import pohon_keluarga as pk  # noqa: E402

KELUAR = sys.argv[sys.argv.index("--keluar") + 1] if "--keluar" in sys.argv else None
GAGAL = []


def cek(nama, ok, detail=""):
    print(("LOLOS " if ok else "GAGAL ") + nama + ("" if ok else " :: %s" % detail))
    if not ok:
        GAGAL.append(nama)


def panel(data, nama=None):
    frame = Image.new("RGB", (1920, 1080), (90, 110, 130))
    teks, asli = [], ImageDraw.ImageDraw.text

    def intip(self, xy, s, *a, **kw):
        teks.append(s)
        return asli(self, xy, s, *a, **kw)
    ImageDraw.ImageDraw.text = intip
    try:
        _, galat = pd.draw_panel_data_sheet(frame, data)
    finally:
        ImageDraw.ImageDraw.text = asli
    if KELUAR and nama:
        frame.save(os.path.join(KELUAR, nama + ".png"))
    return hashlib.md5(frame.tobytes()).hexdigest(), galat, teks, frame


def p06(k1, k2, castile=("Castile", "claims a German crown")):
    return {"model": "A3", "hedge": "TWO CLAIMS, FAR AWAY", "klaim": [
        {"angka": "Tunis", "sumber": "claims the caliph's title", "keadaan": k1},
        {"angka": castile[0], "sumber": castile[1], "keadaan": k2}]}


lama = {"model": "A3", "hedge": "HOW MANY DIED?",
        "klaim": [["200,000", "a claim"], ["over 800,000", "another"]]}
eksplisit = dict(lama, klaim=[{"angka": a, "sumber": s, "keadaan": "terisi"}
                              for a, s in lama["klaim"]])
cek("A3 lama = keadaan terisi", panel(lama)[0] == panel(eksplisit)[0])
a = panel(p06("terisi", "kosong"), "P06a")
cek("P06a tanpa galat", a[1] == [], a[1])
cek("P06a Castile tak digambar",
    not any("Castile" in t or "German" in t for t in a[2]), a[2])
cek("P06a piksel tak bergantung isi kolom kosong",
    a[0] == panel(p06("terisi", "kosong", ("XXXXXXX", "YYYY")))[0])
cek("P06a kolom Tunis digambar", "Tunis" in a[2])
b = panel(p06("redup", "terisi"), "P06b")
cek("P06b tanpa galat, Castile digambar", b[1] == [] and "Castile" in b[2], b[1])
cek("P06 dua keadaan berbeda", a[0] != b[0])
# piksel di luar panel+bayangan tidak berubah antar keadaan
lf = a[3].copy()
lf.paste(b[3].crop((56, 198, 701, 501)), (56, 198))
cek("beda P06a/b hanya di dalam panel", lf.tobytes() == b[3].tobytes())
g = panel(p06("terisi", "terisi", ("Castile", "a German crown he never visits")))[1]
cek("teks > 308 px dilaporkan", len(g) == 1 and "kolom 308" in g[0], g)
g = panel(p06("terisi", "samar"))
cek("keadaan tak dikenal = galat, tidak digambar",
    len(g[1]) == 1 and "Castile" not in g[2], g[1])

data = pk.muat()
for nama in data["keadaan"]:
    img, galat, tata = pk.render_pohon(nama, kembalikan_tata=True)
    cek("pohon %s tata letak bersih" % nama, galat == [], galat)
    if KELUAR:
        img.save(os.path.join(KELUAR, "pohon-%s.png" % nama))
for nama in ("dasar-1257", "SH015", "SH022", "SH026"):
    _, kartu, relasi = pk.susun(data, nama)
    cek("%s tanpa Alghu/Orghana" % nama,
        not {"alghu", "orghana"} & set(kartu), sorted(kartu))
_, _, r = pk.susun(data, "retak-1264")
cek("perang 1262 = Berke-Hulagu",
    r["perang-berke-hulagu"]["kartu"] == ["berke", "hulagu"]
    and r["perang-berke-hulagu"]["jalur"][0][-1][0] == data["kartu"]["hulagu"]["x"] - 45
    and "sepupu-mongke" not in r)


def ditolak(ubah, pesan):
    d = copy.deepcopy(data)
    ubah(d["keadaan"]["dasar-1257"])
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
        json.dump(d, fh)
    try:
        pk.render_pohon("dasar-1257", fh.name)
    except ValueError as e:
        return pesan in str(e)
    finally:
        os.unlink(fh.name)
    return False


for rel in ("perang-berke-hulagu", "usurper", "pajak", "alghu-orghana", "sekutu-baybars"):
    cek("1257 menolak relasi masa depan " + rel,
        ditolak(lambda k: k["relasi"].append(rel), "relasi masa depan"))
for kartu in ("alghu", "orghana", "baybars"):
    cek("1257 menolak kartu masa depan " + kartu,
        ditolak(lambda k: k["kartu"].append(kartu), "belum ada"))
# pemeriksa tata letak sendiri harus bisa gagal
_, _, tata = pk.render_pohon("dasar-1257", kembalikan_tata=True)
x = copy.deepcopy(tata)
x["kartu"]["berke"] = (1700, 500, 1950, 620)
x["teks"].append(("uji", x["kartu"]["kublai"], None))
h = pk.periksa_tata_letak(x)
cek("pemeriksa menangkap keluar bingkai & teks tertutup",
    any("keluar bingkai" in s for s in h) and any("tertutup kartu" in s for s in h), h)
h = panel({"model": "POHON", "keadaan": "SH015"})
cek("panel_data model POHON jalan", h[1] == [], h[1])
print("\n%d gagal" % len(GAGAL))
sys.exit(1 if GAGAL else 0)
