#!/usr/bin/env python3
"""cek_proyeksi.py — gerbang K14 (Opus, konsultasi pin Song China 2026-12-09).

Membandingkan geo() (mockup.py) dengan proyeksi referensi dari sidecar
`<base>.proj.json` (parameter render script yang menghasilkan base itu),
pada 15 titik kontrol graticule + 7 titik jangkar label base; lalu
mencocokkan md5 base dengan sidecar.

GAGAL bila: deviasi maks > 1 px base, atau md5 base != md5 sidecar.
Jalankan dari $MC_WORK (atau set MC_WORK):  python3 <path>/cek_proyeksi.py
Uji negatif (bug lama harus tertangkap):     python3 <path>/cek_proyeksi.py --mode lama
"""
import hashlib
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

# mockup.py membaca sys.argv[1] sebagai RAIL_STYLE — bersihkan dulu.
_ARGV = sys.argv[:]
sys.argv = [sys.argv[0]]

import paths  # noqa: E402  (path aset: MC_BASE default $MC_WORK/img/base4k.png)

# 15 titik kontrol graticule (lon -150..150, lat -40..60) — K14 Opus.
GRATICULE = [(lon, lat) for lat in (-40, 0, 60)
             for lon in (-150, -75, 0, 75, 150)]
# 7 titik jangkar label base — render_peta_dunia_1204_v4.py EVENTS (baris 361-368):
# (lon, lat) posisi label tiap wilayah event.
LABEL_ANCHORS = {
    "Byzantine": (31.5, 44.2),
    "Champa": (114.5, 12.0),
    "Great Jin": (116.0, 41.5),
    "Khwarezmid": (61.0, 38.0),
    "Sena": (90.0, 19.2),
    "Angevin": (-1.0, 46.3),
    "Ayyubid": (30.5, 26.5),
}
TOL_PX = 1.0  # deviasi > 1 px base = GAGAL (K14)

# --- geo() lama (fit manual, SEBELUM perbaikan K14) — hanya untuk --mode lama ---
_ROB_LAMA = [(0, 1, 0), (5, .9986, .062), (10, .9954, .124), (15, .99, .186),
             (20, .9822, .248), (25, .973, .31), (30, .96, .372), (35, .9427, .434),
             (40, .9216, .4958), (45, .8962, .5571), (50, .8679, .6176),
             (55, .835, .6769), (60, .7986, .7346), (65, .7597, .7903),
             (70, .7186, .8435)]
_K_LAMA, _CX_LAMA, _CY_LAMA = 630.0, 1919.0, 1117.0


def geo_lama(lat, lon):
    """geo() lama mockup.py: fit manual jangkar Gibraltar + Venesia (SALAH)."""
    a = abs(lat)
    for (l0, x0, y0), (l1, x1, y1) in zip(_ROB_LAMA, _ROB_LAMA[1:]):
        if l0 <= a <= l1:
            t = (a - l0) / (l1 - l0)
            X = x0 + (x1 - x0) * t
            Y = math.copysign(y0 + (y1 - y0) * t, lat)
            return (_CX_LAMA + _K_LAMA * X * math.radians(lon),
                    _CY_LAMA - _K_LAMA * (1.3523 / 0.8487) * Y)
    raise ValueError(f"lat di luar tabel ROB lama: {lat}")


def ref_proj(sidecar, lon, lat):
    """Proyeksi referensi dari parameter sidecar (rumus render script)."""
    RX, RY = sidecar["RX"], sidecar["RY"]
    a = min(abs(lat), 90.0)
    i = min(int(a // 5), 17)
    f = (a - i * 5) / 5.0
    rx = RX[i] * (1 - f) + RX[i + 1] * f
    ry = RY[i] * (1 - f) + RY[i + 1] * f
    s = sidecar["SCALE_base"]
    x = sidecar["cx"] + 0.8487 * math.radians(lon) * rx * s
    y = sidecar["cy"] - 1.3523 * ry * s * (1 if lat >= 0 else -1)
    return x, y


def main():
    mode = "lama" if "--mode" in _ARGV and "lama" in _ARGV else "baru"
    base = paths.BASE
    sidecar_path = os.path.splitext(base)[0] + ".proj.json"
    if not os.path.exists(sidecar_path):
        print(f"GAGAL: sidecar tidak ada: {sidecar_path}")
        print("Buat dari render script (W,H,SS,SCALE,RX,RY,md5 base) — lihat K14.")
        return 1
    sidecar = json.load(open(sidecar_path))

    if mode == "lama":
        geo = geo_lama
        print("Mode: LAMA (geo fit manual K=630 — uji negatif, harus GAGAL)")
    else:
        import mockup  # noqa: E402  (membuka base + label saat import)
        geo = mockup.geo
        print("Mode: BARU (geo() mockup.py — harus LULUS)")

    print(f"Base : {base}")
    print(f"Sidecar: {sidecar_path}")
    rows = []
    worst = (0.0, None)
    for lon, lat in GRATICULE:
        gx, gy = geo(lat, lon)
        rx, ry = ref_proj(sidecar, lon, lat)
        d = math.hypot(gx - rx, gy - ry)
        rows.append((f"grat {lon:+.0f}/{lat:+.0f}", gx, gy, rx, ry, d))
        if d > worst[0]:
            worst = (d, f"graticule {lon}/{lat}")
    for nama, (lon, lat) in LABEL_ANCHORS.items():
        gx, gy = geo(lat, lon)
        rx, ry = ref_proj(sidecar, lon, lat)
        d = math.hypot(gx - rx, gy - ry)
        rows.append((f"label {nama}", gx, gy, rx, ry, d))
        if d > worst[0]:
            worst = (d, f"label {nama}")

    print(f"{'titik':>16} {'geo_x':>9} {'geo_y':>9} {'ref_x':>9} {'ref_y':>9} {'dev_px':>8}")
    for nama, gx, gy, rx, ry, d in rows:
        print(f"{nama:>16} {gx:9.2f} {gy:9.2f} {rx:9.2f} {ry:9.2f} {d:8.4f}")

    md5_now = hashlib.md5(open(base, "rb").read()).hexdigest()
    md5_ok = md5_now == sidecar["md5_base"]
    print(f"md5 base : {md5_now}  sidecar: {sidecar['md5_base']}  -> {'COCOK' if md5_ok else 'BEDA'}")
    print(f"Deviasi maks: {worst[0]:.4f} px base ({worst[1]}) — ambang {TOL_PX} px")

    gagal = []
    if worst[0] > TOL_PX:
        gagal.append(f"deviasi {worst[0]:.2f} px > {TOL_PX} px")
    if not md5_ok:
        gagal.append("md5 base != md5 sidecar")
    if gagal:
        print("CEK_PROYEKSI: GAGAL — " + "; ".join(gagal))
        return 1
    print("CEK_PROYEKSI: LULUS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
