#!/usr/bin/env python3
"""Tes gate aset basi: frame war 09:23 berbanner harus tertangkap,
aset segar lolos, aset tidak tercatat ditolak."""
import datetime
import json
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
GATE = [sys.executable, str(ROOT / "tools" / "cek_aset_basi.py")]
# Waktu aset "segar" selalu sesudah kunci terakhir di registry, supaya
# kunci baru tidak membuat fixture basi.
SEGAR = max(
    datetime.datetime.fromisoformat(k["waktu"]) for k in json.loads(
        (ROOT / "tools" / "kunci-aturan.json").read_text(encoding="utf-8")
    )["kunci"]) + datetime.timedelta(minutes=1)


def run(*args):
    return subprocess.run(GATE + list(args), capture_output=True, text=True)


def main():
    gagal = []
    with tempfile.TemporaryDirectory() as td:
        td = pathlib.Path(td)
        lama = td / "war-lama.png"
        lama.write_bytes(b"frame war lama")
        # tidak tercatat -> ditolak
        r = run("cek", str(lama))
        if r.returncode == 0 or "TIDAK TERCATAT" not in r.stdout:
            gagal.append("aset tidak tercatat tidak ditolak")
        # tercatat render 09:23, sebelum kunci banner 09:26 -> basi
        run("catat", "--level", "war", "--waktu",
            "2026-12-23T09:23:29+07:00", str(lama))
        r = run("cek", str(lama))
        if r.returncode == 0 or "banner-region-tactical" not in r.stdout:
            gagal.append("frame war 09:23 tidak tertangkap basi banner")
        # aset segar sesudah semua kunci war -> lolos
        segar = td / "war-segar.png"
        from PIL import Image
        Image.new("RGB", (1920, 1080), (242, 215, 167)).save(segar)
        run("catat", "--level", "war", "--waktu",
            SEGAR.isoformat(), str(segar))
        r = run("cek", str(segar))
        if r.returncode != 0:
            gagal.append(f"aset segar ditolak: {r.stdout}")
        # sha berubah tanpa catat ulang -> ditolak
        Image.new("RGB", (1920, 1080), (240, 213, 165)).save(segar)
        r = run("cek", str(segar))
        if r.returncode == 0 or "sha256 berubah" not in r.stdout:
            gagal.append("sha berubah tidak tertangkap")
        # --- perketat review Opus 2026-12-23 sore (butir 12) ---
        tanpa_waktu = td / "region-tanpa-waktu.png"
        tanpa_waktu.write_bytes(b"region disalin cp")
        r = run("catat", "--level", "region", str(tanpa_waktu))
        if r.returncode == 0:
            gagal.append("catat tanpa --waktu (mtime) masih diterima")
        # atestasi bukan Skipper tidak membebaskan dari kunci
        attest = td / "region-attest.png"
        Image.new("RGB", (1920, 1080), (242, 215, 167)).save(attest)
        r = run("catat", "--level", "region", "--waktu",
                "2026-12-23T10:20:08+07:00", "--terverifikasi",
                "Diverifikasi visual Kowalski 2026-12-23", str(attest))
        if r.returncode == 0:
            gagal.append("atestasi tanpa vonis Skipper diterima catat")
        run("catat", "--level", "region", "--waktu",
            "2026-12-23T10:20:08+07:00", str(attest))
        r = run("cek", str(attest))
        if r.returncode == 0 or "wash-dosis1" not in r.stdout:
            gagal.append("region 10:20 tidak basi terhadap wash 11:09")
        # atestasi Skipper 11:00 tidak menutup kunci wash 11:09
        run("catat", "--level", "region", "--waktu",
            "2026-12-23T10:20:08+07:00", "--terverifikasi",
            "Skipper 2026-12-23 11:00 lolos visual", str(attest))
        r = run("cek", str(attest))
        if r.returncode == 0 or "wash-dosis1" not in r.stdout:
            gagal.append("atestasi Skipper 11:00 membebaskan kunci 11:09")
        # atestasi Skipper sesudah kunci terakhir menutup kunci <=
        # waktu atestasi (vonis sintetis, hanya fixture)
        run("catat", "--level", "region", "--waktu",
            "2026-12-23T10:20:08+07:00", "--terverifikasi",
            f"Skipper {SEGAR:%Y-%m-%d %H:%M} lolos visual", str(attest))
        r = run("cek", str(attest))
        if r.returncode != 0:
            gagal.append(f"atestasi Skipper terbaru tidak berlaku: {r.stdout}")
        # keluaran pratinjau/mockup ditolak sebagai input final
        prat = td / "rel-pratinjau-blok3-blok4.png"
        prat.write_bytes(b"pratinjau")
        r = run("catat", "--level", "transisi", "--waktu",
                "2026-12-23T16:00:00+07:00", str(prat))
        if r.returncode == 0:
            gagal.append("keluaran pratinjau bisa dicatat")
        r = run("cek", str(prat))
        if r.returncode == 0 or "PRATINJAU" not in r.stdout:
            gagal.append("keluaran pratinjau tidak ditolak gate")
        # --- preventif acuan tunggal 19:25 ---
        r = run("acuan", "--verifikasi-manifest")
        if r.returncode != 0:
            gagal.append(f"manifest acuan tidak utuh: {r.stdout}")
        sheet = td / "contact-sheet-lima-level-final-dosis1-20261223.png"
        Image.new("RGB", (2680, 1108), (242, 215, 167)).save(sheet)
        r = run("acuan", "--level", "world", str(sheet))
        if r.returncode == 0 or "DITARIK" not in r.stdout:
            gagal.append("sheet ditarik tidak ditolak gate acuan")
        pucat = td / "region-pucat.png"
        Image.new("RGB", (1920, 1080), (210, 210, 190)).save(pucat)
        r = run("acuan", "--level", "region", str(pucat))
        if r.returncode == 0 or "median tan" not in r.stdout:
            gagal.append("frame region di luar range acuan lolos")
    if gagal:
        print("GAGAL:", "; ".join(gagal))
        return 1
    print("OK: 13/13 tes gate aset basi lolos "
          "(tidak tercatat, basi banner 09:23, segar, sha berubah, "
          "catat tanpa --waktu ditolak, atestasi non-Skipper ditolak, "
          "basi tanpa atestasi, atestasi Skipper lebih tua dari kunci "
          "tidak membebaskan, atestasi Skipper sesudah kunci berlaku, "
          "pratinjau ditolak, manifest acuan utuh, sheet ditarik "
          "ditolak, frame di luar range acuan ditolak).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
