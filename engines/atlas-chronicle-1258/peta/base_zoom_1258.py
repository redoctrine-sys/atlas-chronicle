#!/usr/bin/env python3
"""Base world 1258 polos 3840x2160 untuk kamera zoom prolog.

render_peta_dunia_1258.py TIDAK diubah. Renderer itu sudah menggambar di
kanvas 3840x2160 lalu mengecilkannya ke 1920; modul ini menyimpan kanvas
tersebut sebelum dikecilkan. Garis, warna, dan geometri jadi sama persis
dengan world polos 1920; yang baru hanya butir kertas halus di 3840.

Dua tahap, dua proses, supaya hemat memori:
  python base_zoom_1258.py kanvas <folder>   # renderer --polos + kanvas
  python base_zoom_1258.py susun  <folder>   # -> world-1258-polos*-3840.png

Semua keluaran masuk <folder>; tidak ada aset lama yang ditimpa. Tahap
kanvas juga menghasilkan world polos 1920 di <folder> sebagai pembanding.
Cliopatria disaring per baris ke tahun peta (syarat yang sama dengan
renderer), jadi 177 MB tidak dimuat sekaligus.
"""
import os
import re
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
NAMA = {"OUT_WORLD_POLOS": "world-1258-polos.png",
        "OUT_WORLD_POLOS_DASAR": "world-1258-polos-dasar.png",
        "OUT_WORLD_POLOS_DARAT": "world-1258-polos-darat.png"}
KANVAS = "kanvas-3840.png"


def siapkan(folder):
    """Arahkan keluaran renderer ke folder, lalu impor modulnya."""
    folder = os.path.abspath(folder)
    os.makedirs(os.path.join(folder, "kerja"), exist_ok=True)
    os.environ["TMPDIR"] = os.path.join(folder, "kerja")
    for kunci, nama in NAMA.items():
        os.environ[kunci] = os.path.join(folder, nama)
    sys.path.insert(0, SCRIPT_DIR)
    import render_peta_dunia_1258 as world
    return folder, world


def irisan(sumber, tujuan, tahun):
    """Salin POLITY yang hidup di `tahun`; satu fitur per baris."""
    pola = re.compile(r'"FromYear": (-?\d+), "ToYear": (-?\d+)')
    n = 0
    with open(sumber, encoding="utf-8") as f, \
            open(tujuan, "w", encoding="utf-8") as g:
        g.write('{"type": "FeatureCollection", "features": [\n')
        for baris in f:
            kepala = baris[:2000]
            m = pola.search(kepala)
            if (m and '"Type": "POLITY"' in kepala
                    and int(m[1]) <= tahun <= int(m[2])):
                g.write((",\n" if n else "") + baris.strip().rstrip(","))
                n += 1
        g.write("\n]}")
    assert n > 50, "irisan Cliopatria terlalu kecil: %d" % n
    return n


def tahap_kanvas(folder):
    folder, world = siapkan(folder)
    data = os.path.join(folder, "kerja", "data")
    os.makedirs(data, exist_ok=True)
    asal = world.PETA_PROD
    print("irisan polity:", irisan(os.path.join(asal, "cliopatria.geojson"),
                                   os.path.join(data, "cliopatria.geojson"),
                                   world.YEAR))
    if not os.path.exists(os.path.join(data, "SR_50M")):
        os.symlink(os.path.join(asal, "SR_50M"), os.path.join(data, "SR_50M"))
    world.PETA_PROD = data
    patch_asli = world.patch_renderer
    lama = '    out = img.convert("RGB").resize((W, H), Image.LANCZOS)\n'
    baru = ('    _kanvas = img.convert("RGB")\n'
            '    _kanvas.save(%r, compress_level=1)\n'
            '    out = _kanvas.resize((W, H), Image.LANCZOS)\n'
            '    del _kanvas\n' % os.path.join(folder, KANVAS))

    # hemat memori, angka tidak berubah: gain darat per kanal di tempat, dan
    # mask yang sudah selesai dipakai dilepas sebelum render()
    ganti = [(lama, baru), (
        "        _arr = _arr * (1 - _land[..., None] * "
        "(1 - _gain[None, None, :]))\n",
        "        for _c in range(3):\n"
        "            _arr[..., _c] *= 1 - _land * (1 - _gain[_c])\n"
        "        del _land\n"), (
        "\ndef render(base1, mode,",
        "\npolity_masks.clear(); wash_alpha.clear()\n"
        "del plain1, S, RUG, HATCH; gc.collect()\n"
        "\ndef render(base1, mode,")]

    def patch(src):
        src = patch_asli(src)
        for a, b in ganti:
            assert src.count(a) == 1, "renderer berubah: %r" % a[:60]
            src = src.replace(a, b)
        return src

    world.patch_renderer = patch
    world.main(polos=True)


def tahap_susun(folder):
    import importlib.util

    import numpy as np
    from PIL import Image
    from scipy import ndimage
    folder, world = siapkan(folder)
    spec = importlib.util.spec_from_file_location("bp", world.BORDER_SCRIPT)
    border = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(border)
    # border linear terhadap lembar: ukur dari lembar hitam dan putih
    ukur = []
    for nama, v in (("hitam", 0), ("putih", 255)):
        p = os.path.join(folder, "kerja", "border-%s.png" % nama)
        Image.new("RGB", (1920, 1080), (v, v, v)).save(p)
        ukur.append(np.asarray(border.varian_a(p), np.float32))
    tetap, kali = ukur[0], (ukur[1] - ukur[0]) / 255.0
    del ukur, border
    kanvas = Image.open(os.path.join(folder, KANVAS)).convert("RGB")
    dasar = Image.open(os.environ["OUT_WORLD_POLOS_DASAR"]).convert("RGB")
    beda = (np.asarray(dasar, np.float32)
            - np.asarray(kanvas.resize(dasar.size, Image.LANCZOS), np.float32))
    beda = ndimage.gaussian_filter(beda, (3, 3, 0))   # grading kertas halus
    w, h = kanvas.size
    rng = np.random.default_rng(w)
    butir = rng.normal(0, 3.2, (h, w)).astype(np.float32)
    polos = np.empty((h, w, 3), np.uint8)
    bingkai = np.empty((h, w, 3), np.uint8)
    for c in range(3):                                # per kanal: memori kecil
        def naik(a):
            return np.asarray(Image.fromarray(a[..., c]).resize(
                (w, h), Image.BICUBIC))
        k = np.asarray(kanvas.getchannel(c), np.float32) + naik(beda) + butir
        k = np.clip(k, 0, 255)
        polos[..., c] = k
        bingkai[..., c] = np.clip(k * naik(kali) + naik(tetap), 0, 255)
    for nama, a in (("world-1258-polos-dasar-3840.png", polos),
                    ("world-1258-polos-3840.png", bingkai)):
        Image.fromarray(a).save(os.path.join(folder, nama))
        print("tersimpan:", os.path.join(folder, nama), (w, h))


if __name__ == "__main__":
    {"kanvas": tahap_kanvas, "susun": tahap_susun}[sys.argv[1]](sys.argv[2])
