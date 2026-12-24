#!/usr/bin/env python3
"""Tes L7: mode lama identik, 11 api di darat, pin sama besar, inset 272x154.

    L7_BASELINE=<folder berisi world.png + asset.png dari renderer SEBELUM
    diubah> TMPDIR=<folder kerja> python test_api_inset.py

Render dijalankan berurutan (satu proses), mode lama lalu --polos.
Butuh venv engine dan data produksi, sama seperti renderer.
"""
import hashlib
import os
import subprocess
import sys

import numpy as np

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASELINE = os.environ.get(
    "L7_BASELINE", os.path.expanduser("~/.cache/l7-world/base"))
KERJA = os.path.join(os.path.dirname(BASELINE), "sesudah")
os.environ.setdefault("TMPDIR", os.path.join(os.path.dirname(BASELINE), "tmp"))
os.makedirs(KERJA, exist_ok=True)
os.environ["OUT_WORLD"] = f"{KERJA}/world.png"
os.environ["OUT_WORLD_ASSET"] = f"{KERJA}/asset.png"
# polos tes ke folder kerja; bawaan produksi = aset ep2 peta/ (tahan restart)
os.environ["OUT_WORLD_POLOS"] = f"{KERJA}/world-1258-polos.png"
os.environ["OUT_WORLD_POLOS_DASAR"] = f"{KERJA}/world-1258-polos-dasar.png"
os.environ["OUT_WORLD_POLOS_DARAT"] = f"{KERJA}/world-1258-polos-darat.png"

sys.dont_write_bytecode = True
sys.path.insert(0, SCRIPT_DIR)
import api_world  # noqa: E402
import inset_anchor  # noqa: E402


def md5(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def render(*args):
    r = subprocess.run(
        [sys.executable, "-B", f"{SCRIPT_DIR}/render_peta_dunia_1258.py",
         *args], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]


def tes_a_mode_lama_identik():
    render()
    for nama in ("world.png", "asset.png", "world.png.grade.json"):
        lama, baru = md5(f"{BASELINE}/{nama}"), md5(f"{KERJA}/{nama}")
        print(f"  {nama}: baseline {lama} sesudah {baru}")
        assert lama == baru, nama


def tes_b_api_di_darat():
    hasil = api_world.cek_darat()
    for t, (darat, porsi) in hasil.items():
        x, y = api_world.posisi(t)
        print(f"  {t:9s} x={x:7.1f} y={y:6.1f} darat={darat} "
              f"porsi_darat_pin={porsi:.2f}")
    lolos = sum(d for d, _ in hasil.values())
    print(f"  darat {lolos}/{len(hasil)}")
    assert len(hasil) == 11 and lolos == 11


def tes_c_pin_sama_besar():
    """Pin sekeadaan sama besar (Baghdad tidak lebih besar); api yang
    menyala lebih besar daripada yang redup ([UP-API], aturan uji prolog)."""
    from PIL import Image
    dasar = Image.open(api_world.world.OUT_POLOS).convert("RGB")
    a = np.asarray(dasar).astype(int)
    sisi = {}
    for beat in ("P01a", "P12"):
        b = np.asarray(api_world.gambar_api(dasar, beat)).astype(int)
        beda = np.abs(a - b).sum(axis=2) > 0
        ukuran = {}
        for t in api_world.IDS:
            x, y = (round(v) for v in api_world.posisi(t))
            ys, xs = np.nonzero(beda[y - 12:y + 13, x - 12:x + 13])
            ukuran[t] = (int(np.ptp(xs)) + 1, int(np.ptp(ys)) + 1)
        print(f"  {beat}: {sorted(set(ukuran.values()))} "
              f"baghdad={ukuran['baghdad']}")
        assert len(set(ukuran.values())) == 1, ukuran
        sisi[beat] = ukuran["baghdad"][0]
    # P01a semua redup, P12 semua menyala
    assert sisi["P12"] > sisi["P01a"], sisi


def tes_d_inset_272x154():
    for t, nama, lat, lon in api_world.TEMPAT:
        im = inset_anchor.inset_anchor(lat, lon, nama)
        assert im.size == (272, 154), (t, im.size)
        im.save(f"{KERJA}/inset-{t}.png")
    print(f"  {len(api_world.TEMPAT)} inset, semua 272x154")


def tes_e_urutan_beat():
    s = api_world.status
    assert set(s("P01a").values()) == {"redup"}
    assert set(s("P12").values()) == {"nyala"}
    for beat in api_world.BEAT_IDS:
        if beat != "P12":
            assert list(s(beat).values()).count("nyala") <= 1, beat
    assert s("P08b")["delhi"] == "redup" and s("P08b")["novgorod"] == "nyala"
    assert s("P02")["dali"] == "mati" and s("P11")["dali"] == "redup"
    print(f"  {len(api_world.BEAT_IDS)} beat cocok")


if __name__ == "__main__":
    gagal = []
    tes_lain = [tes_b_api_di_darat, tes_c_pin_sama_besar,
                tes_d_inset_272x154, tes_e_urutan_beat]
    for tes in [tes_a_mode_lama_identik, lambda: render("--polos"), *tes_lain]:
        nama = getattr(tes, "__name__", "")
        nama = "render_polos" if nama == "<lambda>" else nama
        print(nama, flush=True)
        try:
            tes()
            print(f"LOLOS {nama}", flush=True)
        except Exception as e:
            gagal.append(nama)
            print(f"GAGAL {nama}: {e!r}", flush=True)
    print("gagal:", gagal or "tidak ada")
    sys.exit(bool(gagal))
