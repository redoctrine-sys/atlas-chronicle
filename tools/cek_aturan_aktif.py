#!/usr/bin/env python3
"""Gate anti-aturan-bertentangan Atlas Chronicle (vonis Skipper 2026-12-23 11:23).

Satu sumber aturan aktif: skills/map-timeline/ATURAN-AKTIF.md + config
episode + gate. Pemeriksa ini menolak permukaan aktif (docs, skills,
config ep2, shot plan) yang masih menyatakan keputusan lama seolah
berlaku. Baris riwayat yang ditandai DIGANTIKAN/menggantikan/bukan/
tidak dipakai/riwayat/saat itu diizinkan. Arsip dan riwayat.md tidak
dipindai. Keluar 1 bila ada temuan.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SURFACES = ["docs", "skills", "engines/atlas-chronicle-1258"]
SKIP_PARTS = {"arsip", "references"}
SKIP_FILES = {"riwayat.md"}
SUFFIXES = {".md", ".json", ".yaml", ".yml"}

# (nama, pola asersi lama yang dilarang aktif)
STALE = [
    ("wash-hard-h3", re.compile(r"wash HARD H3|wash H3|HARD H3 TERKUNCI", re.I)),
    ("micro-10km", re.compile(r"micro[^\n]{0,30}\b10 ?km\b|\b10 ?km\b[^\n]{0,30}micro|micro 10 generatif", re.I)),
    ("banner-tactical-war", re.compile(r"banner[^\n]{0,40}(hanya tactical\+war|hanya tactical/war|hanya tactical dan war)|banner war;", re.I)),
    ("banner-hanya-salah", re.compile(r"banner_hanya:\s*\[tactical, war\]")),
    ("zoom-micro-salah", re.compile(r"micro:\s*10\b|zoom_micro_km:\s*10\b")),
    ("panel-belum-dikunci", re.compile(r"panel data[^\n]{0,40}(belum dikunci|eksplorasi dulu)", re.I)),
    ("sea-sungai-micro", re.compile(r"tonality[^\n]{0,30}sungai micro|acuannya sungai micro", re.I)),
]
ALLOWED = re.compile(
    r"DIGANTIKAN|digantikan|menggantikan|bukan HARD|tidak dipakai|"
    r"riwayat|saat itu|menolak|ditolak|jangan|dilarang|bukan sungai|"
    r"dibersihkan|sempat|pembersihan|->",
    re.I,
)


def main() -> int:
    findings = []
    for surface in SURFACES:
        for path in sorted((ROOT / surface).rglob("*")):
            if path.suffix not in SUFFIXES or path.name in SKIP_FILES:
                continue
            if SKIP_PARTS & set(path.parts):
                continue
            in_replaced_section = False
            for lineno, line in enumerate(
                path.read_text(errors="ignore").splitlines(), 1
            ):
                if line.startswith("## "):
                    in_replaced_section = "DIGANTIKAN" in line or "DIBATALKAN" in line
                if in_replaced_section:
                    continue
                for name, pattern in STALE:
                    if pattern.search(line) and not ALLOWED.search(line):
                        findings.append(
                            f"{path.relative_to(ROOT)}:{lineno} [{name}] "
                            f"{line.strip()[:160]}"
                        )
    if findings:
        print("ATURAN BERTENTANGAN AKTIF DITEMUKAN:")
        print("\n".join(findings))
        return 1
    print("OK: tidak ada keputusan lama yang masih aktif di permukaan aktif.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
