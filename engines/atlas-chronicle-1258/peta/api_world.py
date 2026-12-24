#!/usr/bin/env python3
"""Api prolog ep2: 11 tempat di world 1258 (L7).

Daftar tempat + urutan beat: your_files/tabel-beat-prolog-final-20261224.md.
Koordinat: Sarai, Dali, Delhi, Baghdad sama dengan titik di renderer
render_peta_dunia_1258.py; tujuh lainnya pengetahuan umum pelaksana
(belum diverifikasi ke sumber).

Posisi = proj1 renderer world (diambil dari source renderer yang sudah
dipatch ke 1258, tanpa menjalankan render penuh). Darat = mask darat
yang disimpan render --polos.

Keadaan api: "nyala" (diucapkan), "redup" (sudah pernah disebut),
"mati" (belum disebut, tidak digambar). Ukuran pin sama di semua
tempat dan keadaan; yang berubah hanya warna.

Pakai:  python api_world.py P12 keluaran.png   (butuh render --polos dulu)
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
import render_peta_dunia_1258 as world  # noqa: E402

# (id, nama, lat, lon)
TEMPAT = [
    ("stepa", "Sarai", 47.20, 47.50),          # P02 western steppe
    ("dali", "Dali", 25.69, 100.27),           # P03
    ("persia", "Alamut", 36.44, 50.59),        # P04
    ("oxford", "Oxford", 51.75, -1.26),        # P05
    ("tunis", "Tunis", 36.81, 10.18),          # P06a
    ("castile", "Toledo", 39.86, -4.02),       # P06b Castile
    ("india", "Madurai", 9.93, 78.12),         # P07 southern India
    ("delhi", "Delhi", 28.61, 77.21),          # P08a
    ("novgorod", "Novgorod", 58.52, 31.27),    # P08b
    ("diaoyu", "Diaoyu", 30.00, 106.31),       # P09
    ("baghdad", "Baghdad", 33.31, 44.37),      # P10
]
IDS = [t[0] for t in TEMPAT]

ALIAS = {"stepa-barat": "stepa", "india-selatan": "india"}


def _beat_dari_data():
    """[(id beat, tempat nyala)] dari data-shot/prolog.json (satu sumber)."""
    with open(os.path.join(SCRIPT_DIR, "..", "data-shot", "prolog.json"),
              encoding="utf-8") as f:
        baris = json.load(f)["baris"]
    return [(t["id"], IDS if t["api_nyala"] == "semua"
             else [ALIAS.get(a, a) for a in t["api_nyala"]])
            for b in baris for t in b["beats"]]


# urutan beat -> tempat yang nyala. P01b tidak menampilkan world.
BEAT = _beat_dari_data()
BEAT_IDS = [b for b, _ in BEAT]

R_PIN = 7                       # radius pin redup
R_NYALA = 16                    # vonis Skipper 2026-12-24 12:01: api beat dibesarkan + label
R_REDUP = 6
WARNA = {                       # (isi, garis, inti) — usulan, vonis mata
    "nyala": ((255, 184, 40, 255), (60, 30, 12, 255), (255, 246, 200, 255)),
    "redup": ((150, 112, 84, 255), (92, 70, 54, 255), (176, 142, 112, 255)),
}


def _proyeksi():
    """proj1 + SS dari source renderer yang dipatch ke 1258."""
    with open(f"{world.PETA_REPO}/render_peta_dunia_1204_v4.py") as f:
        src = world.patch_renderer(f.read())

    def potong(awal, akhir):
        a = src.index(awal)
        return src[a:src.index(akhir, a)]

    ns = {"np": np, "math": math}
    exec(potong("W, H = ", "# ---------------- palet"), ns)
    exec(potong("# ---------------- Robinson (Snyder)",
                "# ---------------- geometri"), ns)
    return ns["proj1"], ns["SS"]


_PROJ1, _SS = _proyeksi()


def posisi_ll(lat, lon):
    """(x, y) piksel di frame world 1920x1080."""
    x, y = _PROJ1(lon, lat)
    return x / _SS, y / _SS


def posisi(id_tempat):
    _, _, lat, lon = TEMPAT[IDS.index(id_tempat)]
    return posisi_ll(lat, lon)


def status(beat, belum_disebut="mati"):
    """{id: keadaan} untuk beat (id "P03b" atau indeks langkah)."""
    i = beat if isinstance(beat, int) else BEAT_IDS.index(beat)
    nama, nyala = BEAT[i]
    if nama == "P01a":          # pembuka: 11 titik redup belum bernama
        return dict.fromkeys(IDS, "redup")
    disebut = {t for _, n in BEAT[:i] if len(n) < len(IDS) for t in n}
    if i >= BEAT_IDS.index("P12"):
        disebut = set(IDS)
    return {t: "nyala" if t in nyala
            else "redup" if t in disebut else belum_disebut
            for t in IDS}


def pin(keadaan, r=R_PIN):
    """Sprite RGBA satu pin; footprint sama untuk semua keadaan."""
    isi, garis, inti = WARNA[keadaan]
    k, n = 4, 2 * r + 3
    im = Image.new("RGBA", (n * k, n * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = n * k / 2
    for rad, fill in ((r + 1, (244, 236, 216, 255)), (r, garis),
                      (r - 2, isi), (r * 0.36, inti)):
        d.ellipse([c - rad * k, c - rad * k, c + rad * k, c + rad * k],
                  fill=fill)
    return im.resize((n, n), Image.LANCZOS)


def tempel_pin(frame, xy, sprite):
    half = sprite.width // 2
    frame.paste(sprite, (round(xy[0]) - half, round(xy[1]) - half), sprite)


def gambar_api(base, beat, belum_disebut="mati"):
    """Salinan base world 1920x1080 dengan api menurut beat."""
    if not isinstance(beat, int) and beat == "P01b":
        raise ValueError("P01b tidak menampilkan world")
    assert base.size == (1920, 1080), base.size
    out = base.convert("RGB")
    st = status(beat, belum_disebut)
    nyala = [t for t, k in st.items() if k == "nyala"]
    for t, keadaan in st.items():
        if keadaan != "mati":
            r = R_NYALA if keadaan == "nyala" and len(nyala) <= 2 else R_REDUP if keadaan == "redup" else 10
            tempel_pin(out, posisi(t), pin(keadaan, r))
    if 1 <= len(nyala) <= 2:  # label nama tempat api beat saja
        from PIL import ImageFont
        fp = os.path.join(SCRIPT_DIR, "..", "..", "atlas-chronicle-1204",
                          "engine-block", "mapstyle", "fonts", "AlegreyaSC-Bold.ttf")
        font = ImageFont.truetype(fp, 34) if os.path.exists(fp) else ImageFont.load_default()
        d = ImageDraw.Draw(out)
        for t in nyala:
            nama = TEMPAT[IDS.index(t)][1]; x, y = posisi(t)
            bb = d.textbbox((0, 0), nama, font=font); w, h = bb[2]-bb[0], bb[3]-bb[1]
            lx = min(max(x - w/2, 8), 1920 - w - 24); ly = y - R_NYALA - h - 22
            if ly < 8: ly = y + R_NYALA + 12
            d.rounded_rectangle([lx-10, ly-5, lx+w+10, ly+h+9], 8,
                                fill=(244, 236, 216), outline=(60, 30, 12), width=2)
            d.text((lx-bb[0], ly-bb[1]), nama, font=font, fill=(60, 30, 12))
    return out


def cek_darat(mask_path=None):
    """{id: (darat di pusat, porsi darat di bawah pin)}."""
    m = np.asarray(Image.open(mask_path or world.OUT_POLOS_DARAT)) > 127
    assert m.shape == (1080, 1920), m.shape
    hasil = {}
    for t in IDS:
        x, y = (round(v) for v in posisi(t))
        yy, xx = np.mgrid[y - R_PIN:y + R_PIN + 1, x - R_PIN:x + R_PIN + 1]
        bulat = (xx - x) ** 2 + (yy - y) ** 2 <= R_PIN ** 2
        hasil[t] = (bool(m[y, x]), float(m[yy[bulat], xx[bulat]].mean()))
    return hasil


if __name__ == "__main__":
    beat, keluaran = sys.argv[1], sys.argv[2]
    with Image.open(world.OUT_POLOS) as dasar:
        gambar_api(dasar, beat).save(keluaran)
    print("tersimpan:", keluaran, status(beat))
