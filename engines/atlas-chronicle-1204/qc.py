#!/usr/bin/env python3
"""qc.py — runner gate satu pintu Atlas Chronicle (audit Duet 2026-12-15).

Menjalankan cek yang bisa jalan atas data produksi sekarang dan melaporkan
yang gagal dengan jujur. Exit nonzero bila ada GAGAL. Tidak ada false pass:
0 baris terbaca = GAGAL.

Pakai:
  python3 qc.py semua [--shot-plan shot_plan.json] [--naskah naskah.md]
                      [--manifest vo-manifest.json --vo-dir vo/]
"""
import argparse, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(ROOT, "..", ".."))
GAGAL = []


def lapor(status, teks):
    print(f"[{status}] {teks}")
    if status == "GAGAL":
        GAGAL.append(teks)


def cek_shot_plan(path):
    d = json.load(open(path, encoding="utf-8"))
    blok, baris = d.get("blok", []), d.get("baris", [])
    shots = [s for b in blok for s in b.get("shots", [])]
    if len(shots) == len(baris) and shots:
        lapor("LOLOS", f"shot_plan: {len(shots)} shot = {len(baris)} baris, {len(blok)} blok")
    else:
        lapor("GAGAL", f"shot_plan: shot {len(shots)} != baris {len(baris)}")
    offs = [s.get("offset_global_dtk") for s in shots]
    if all(isinstance(o, (int, float)) for o in offs) and offs == sorted(offs):
        total = d.get("total_durasi_dtk")
        lapor("LOLOS", f"offset monoton naik; total_durasi_dtk={total}")
    else:
        lapor("GAGAL", "offset_global_dtk tidak monoton / hilang")
    tanpa_vo = [s["kode"] for s in shots if not (s.get("vo") or {}).get("file")]
    lapor("LOLOS" if not tanpa_vo else "GAGAL",
          f"VO terpasang {len(shots) - len(tanpa_vo)}/{len(shots)}" +
          (f"; tanpa VO: {tanpa_vo[:8]}" if tanpa_vo else ""))


def cek_format():
    p = os.path.join(ROOT, "format", "v6.5.json")
    d = json.load(open(p, encoding="utf-8"))
    panel = d.get("panel_still", {})
    if panel.get("ukuran_px") == [560, 315] and panel.get("posisi") == "bawah-kiri":
        lapor("LOLOS", "format/v6.5.json panel_still 560x315 bawah-kiri (terkunci Skipper)")
    else:
        lapor("GAGAL", f"format/v6.5.json panel_still={panel} != 560x315 bawah-kiri")


def jalankan(nama, cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    ekor = (r.stdout + r.stderr).strip().splitlines()
    lapor("LOLOS" if r.returncode == 0 else "GAGAL",
          f"{nama}: exit {r.returncode}" + (f" — {ekor[-1][:160]}" if ekor else ""))
    return r.returncode


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("perintah", choices=["semua"], nargs="?", default="semua")
    ap.add_argument("--shot-plan", default=os.path.join(ROOT, "shot_plan.json"))
    ap.add_argument("--naskah")
    ap.add_argument("--manifest")
    ap.add_argument("--vo-dir")
    a = ap.parse_args()

    cek_format()
    cek_shot_plan(a.shot_plan)
    jalankan("rencana_cek (adapter blok/baris)",
             [sys.executable, os.path.join(REPO, "skills/story-and-shots/scripts/rencana_cek.py"),
              "lint", a.shot_plan])
    if a.naskah:
        jalankan("naskah_cek lint",
                 [sys.executable, os.path.join(REPO, "skills/script-forge/scripts/naskah_cek.py"),
                  "lint", a.naskah])
    else:
        lapor("MENUNGGU", "naskah_cek: beri --naskah <berkas> (naskah terkunci tidak ada di repo ini)")
    if a.manifest and a.vo_dir:
        jalankan("gvo_cek",
                 [sys.executable, os.path.join(REPO, "skills/produksi-vo/scripts/gvo_cek.py"),
                  "--manifest", a.manifest, "--vo-dir", a.vo_dir])
    else:
        lapor("MENUNGGU", "gvo_cek: beri --manifest + --vo-dir (VO fisik tidak ada di repo ini)")

    print(f"\nQC: {'GAGAL ' + str(len(GAGAL)) + ' butir' if GAGAL else 'LOLOS'}")
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
