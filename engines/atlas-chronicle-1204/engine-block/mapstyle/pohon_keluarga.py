"""Pohon keluarga (gaya varian bawah, vonis Skipper 2026-12-24 08:13).

Isi dan keadaan per tahun/shot dari data JSON. Keadaan yang memuat kartu
atau relasi dari masa depan ditolak (ValueError), bukan diam-diam dibuang.
render_pohon() mengembalikan (gambar 1920x1080, galat_tata_letak).
"""
import json
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

W, H, TINGGI_KARTU = 1920, 1080, 118
PARCH, SEPIA, INK = (246, 236, 212), (122, 90, 52), (62, 44, 26)
RED, MUT, KREM = (154, 44, 36), (110, 88, 60), (252, 247, 232)
BINGKAI = (76, 76, W - 76, H - 76)  # garis dalam; semua isi di dalamnya
_DI_SINI = os.path.dirname(os.path.abspath(__file__))
DATA_BAWAAN = os.path.normpath(os.path.join(
    _DI_SINI, "..", "..", "..", "atlas-chronicle-1258", "data",
    "pohon-mongol.json"))


def _f(ukuran):
    return ImageFont.truetype(os.path.join(_DI_SINI, "fonts",
                                           "Alegreya-VF.ttf"), ukuran)


def muat(berkas=None):
    with open(berkas or DATA_BAWAAN, encoding="utf-8") as fh:
        return json.load(fh)


def _varian(kartu, tahun):
    cocok = [v for v in kartu["tampil"] if v["dari"] <= tahun]
    return dict(kartu, **max(cocok, key=lambda v: v["dari"])) if cocok else None


def susun(data, nama):
    """Kartu+relasi efektif sebuah keadaan; tolak isi dari masa depan."""
    k = data["keadaan"][nama]
    tahun = k["tahun"]
    kartu, relasi = {}, {}
    for i in k["kartu"]:
        v = _varian(data["kartu"][i], tahun)
        if v is None:
            raise ValueError("%s: kartu %r belum ada pada %d" % (nama, i, tahun))
        kartu[i] = v
    for i in k["relasi"]:
        r = data["relasi"][i]
        if r["dari"] > tahun:
            raise ValueError("%s: relasi masa depan %r (%d > %d)"
                             % (nama, i, r["dari"], tahun))
        if r.get("sampai", 9999) < tahun:
            raise ValueError("%s: relasi %r sudah berakhir" % (nama, i))
        kurang = [a for a in r["kartu"] + r.get("kartu_lain", []) if a not in kartu]
        if kurang:
            raise ValueError("%s: relasi %r tanpa kartu %s" % (nama, i, kurang))
        relasi[i] = r
    asing = [i for i in k["sorot"] if i not in kartu and i not in relasi]
    if asing:
        raise ValueError("%s: sorot tidak tampil %s" % (nama, asing))
    return k, kartu, relasi


def _dasar(benih):
    acak = random.Random(benih)
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img, "RGBA")
    m, pts = 34, []
    pts += [(x, m + acak.randint(-9, 9)) for x in range(m, W - m, 60)]
    pts += [(W - m + acak.randint(-9, 9), y) for y in range(m, H - m, 60)]
    pts += [(x, H - m + acak.randint(-9, 9)) for x in range(W - m, m, -60)]
    pts += [(m + acak.randint(-9, 9), y) for y in range(H - m, m, -60)]
    d.polygon(pts, fill=PARCH)
    for _ in range(9000):
        xy = (acak.randint(m, W - m), acak.randint(m, H - m))
        d.point(xy, fill=acak.choice([(232, 218, 188), (238, 226, 198),
                                      (225, 208, 172)]))
    d.rectangle([64, 64, W - 64, H - 64], outline=SEPIA, width=3)
    d.rectangle(list(BINGKAI), outline=(170, 138, 92), width=1)
    return img, d, acak


def _garis(d, a, b, warna, tebal, putus):
    if not putus:
        d.line([a, b], fill=warna, width=tebal)
        return
    n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) // 18))
    n += 1 - n % 2  # ganjil: ruas pertama dan terakhir selalu menyentuh ujung
    for i in range(0, n, 2):
        t0, t1 = i / n, 1.0 if i == n - 1 else (i + 0.62) / n
        d.line([(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                for t in (t0, t1)], fill=warna, width=tebal)


def _perisai(d, cx, cy, warna):
    w, h = 41, 50
    d.polygon([(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2),
               (cx + w / 2, cy + h * 0.08), (cx, cy + h / 2),
               (cx - w / 2, cy + h * 0.08)], fill=warna, outline=SEPIA, width=3)


def _potong(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def _kena(p, q, kotak):
    """Segmen p-q melintasi bagian dalam kotak (Liang-Barsky)."""
    t0, t1 = 0.0, 1.0
    for s, awal, lo, hi in ((q[0] - p[0], p[0], kotak[0], kotak[2]),
                            (q[1] - p[1], p[1], kotak[1], kotak[3])):
        if s == 0:
            if not lo < awal < hi:
                return False
            continue
        u, v = sorted(((lo - awal) / s, (hi - awal) / s))
        t0, t1 = max(t0, u), min(t1, v)
    return t0 < t1


def periksa_tata_letak(tata):
    """tata: {"kartu": {id: kotak}, "teks": [(nama, kotak, induk)],
    "garis": [(id, p, q)]}. induk = id kartu pemilik teks atau None."""
    galat = []
    kartu, teks, garis = tata["kartu"], tata["teks"], tata["garis"]
    semua = list(kartu.items()) + [(n, k) for n, k, _ in teks]
    for n, k in semua:
        if (k[0] < BINGKAI[0] or k[1] < BINGKAI[1]
                or k[2] > BINGKAI[2] or k[3] > BINGKAI[3]):
            galat.append("keluar bingkai: %s" % n)
    ids = list(kartu)
    for i, a in enumerate(ids):
        galat += ["kartu tumpang: %s/%s" % (a, b) for b in ids[i + 1:]
                  if _potong(kartu[a], kartu[b])]
    for i, (n, k, induk) in enumerate(teks):
        galat += ["teks tumpang: %s/%s" % (n, m) for m, l, _ in teks[i + 1:]
                  if _potong(k, l)]
        if induk:
            c = kartu[induk]
            if k[2] > c[2] - 4 or k[3] > c[3] - 1:
                galat.append("teks keluar kartu: %s" % n)
        else:
            galat += ["teks tertutup kartu: %s/%s" % (n, c)
                      for c, kk in kartu.items() if _potong(k, kk)]
            galat += ["teks dilintasi garis: %s/%s" % (n, g)
                      for g, p, q in garis if _kena(p, q, k)]
    for g, p, q in garis:
        for c, kk in kartu.items():
            if _kena(p, q, (kk[0] + 3, kk[1] + 3, kk[2] - 3, kk[3] - 3)):
                galat.append("garis menembus kartu: %s/%s" % (g, c))
    return sorted(set(galat))


def render_pohon(nama, berkas=None, kembalikan_tata=False):
    data = muat(berkas)
    k, kartu, relasi = susun(data, nama)
    img, d, acak = _dasar(1258 if k["warna_rumah"] else 1264)
    tata = {"kartu": {}, "teks": [], "garis": []}
    sorot = set(k["sorot"])

    def teks(label, xy, s, ukuran, warna, jangkar="mm", induk=None, halo=False):
        huruf = _f(ukuran)
        if halo:
            for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
                d.text((xy[0] + dx, xy[1] + dy), s, font=huruf, fill=PARCH,
                       anchor=jangkar)
        d.text(xy, s, font=huruf, fill=warna, anchor=jangkar)
        tata["teks"].append((label, d.textbbox(xy, s, font=huruf,
                                               anchor=jangkar), induk))

    teks("judul", (W // 2, 122), k["judul"], 58, RED)
    teks("subjudul", (W // 2, 168), k["subjudul"], 28, MUT)
    for i, h in data["header"].items():
        if h["dari"] <= k["tahun"]:
            teks("header:" + i, (h["x"], h["y"]), h["teks"], 26,
                 tuple(h["warna"]) if k["warna_rumah"] else SEPIA)
    label_tunda = []
    for i, r in relasi.items():
        warna = tuple(r["warna"])
        if not k["warna_rumah"] and not r.get("konflik"):
            warna = SEPIA
        tebal = r["tebal"] + (3 if i in sorot else 0)
        for jalur in r["jalur"]:
            for p, q in zip(jalur, jalur[1:]):
                _garis(d, tuple(p), tuple(q), warna, tebal, r["putus"])
                tata["garis"].append((i, tuple(p), tuple(q)))
        if r.get("retak"):
            x, y0, y1 = r["retak"]
            pts = [(x + acak.randint(-12, 12), y)
                   for y in range(y0, y1, 14)] + [(x, y1)]
            d.line(pts, fill=RED, width=7, joint="curve")
        lab = r.get("label")
        if lab and k["tahun"] <= lab.get("sampai", 9999):
            lw = tuple(lab["warna"]) if lab["warna"] else (
                warna if k["warna_rumah"] else MUT)
            label_tunda.append(("label:" + i, (lab["x"], lab["y"]),
                                lab["teks"], lab["ukuran"], lw))
    for i, c in kartu.items():
        w, redup = c["w"], c.get("redup", False)
        x0, y0 = c["x"] - w / 2, c["y"] - TINGGI_KARTU / 2
        kotak = (x0, y0, x0 + w, y0 + TINGGI_KARTU)
        warna = tuple(c["warna"])
        if i in sorot:
            d.rounded_rectangle([x0 - 7, y0 - 7, kotak[2] + 7, kotak[3] + 7],
                                19, outline=warna, width=5)
        d.rounded_rectangle([x0 + 4, y0 + 5, kotak[2] + 4, kotak[3] + 5], 14,
                            fill=(210, 192, 155))
        d.rounded_rectangle(list(kotak), 14, outline=SEPIA, width=3,
                            fill=(233, 224, 203) if redup else KREM)
        tata["kartu"][i] = kotak
        _perisai(d, x0 + 42, c["y"], (190, 178, 155) if redup else warna)
        warna_sub = MUT if redup else tuple(
            c.get("warna_sub") or (warna if k["warna_rumah"] else INK))
        teks("nama:" + i, (x0 + 78, c["y"] - 24), c["nama"], 34,
             MUT if redup else RED, "lm", i)
        for n, baris in enumerate(c["sub"]):
            teks("sub:%s:%d" % (i, n), (x0 + 78, c["y"] + 16 + n * 26), baris,
                 21, warna_sub, "lm", i)
    for label, xy, s, ukuran, warna in label_tunda:
        teks(label, xy, s, ukuran, warna, halo=True)
    if k.get("plakat"):
        d.rounded_rectangle([320, H - 138, 1600, H - 76], 10, fill=KREM,
                            outline=SEPIA, width=3)
        teks("plakat", (W // 2, H - 107), k["plakat"], 27, INK)
    galat = periksa_tata_letak(tata)
    return (img, galat, tata) if kembalikan_tata else (img, galat)
