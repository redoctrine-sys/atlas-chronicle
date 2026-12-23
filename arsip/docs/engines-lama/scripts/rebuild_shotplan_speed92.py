#!/usr/bin/env python3
"""Bangun ulang shot plan v3.3 dengan VO speed 92 (hanya ganti speed).

JEBAKAN (didokumentasikan di tugas): build_shot_plan_v3.3.py::load_events32
membaca subjects dari assets.json["panel"] — yang SUDAH dinomori ulang
untuk v3.3. Jalan as-is akan mengambil subject yang salah (mis. pnl_042
v3.3 = "tawaran", padahal v3.2 = "penjarahan"). Karena itu:
  1. Gabung assets: panel dari assets.json.v3.2-bak (penomoran v3.2) +
     durasi/onset dari assets.json BARU (speed 92) -> /tmp/assets-build-speed92.json
  2. Salin builder ke /tmp/build_shot_plan_speed92.py dengan ASSETS menunjuk
     berkas gabungan itu + tambalan kecil: skema_catatan baru hanya ditambah
     bila belum ada (mencegah duplikasi catatan v3.3 yang sudah ada di plan).
  3. Jalankan salinan itu (builder asli TIDAK diubah; ia hanya menulis
     shot_plan.json).

Prasyarat: rekaman speed 92 selesai + assets.json sudah diupdate
(update_assets_speed92.py) + backup .v3.3-speed82-bak sudah ada.

Pakai: python3 rebuild_shotplan_speed92.py [--dry-run]
"""
import argparse, json, re, subprocess, sys
from pathlib import Path

BASE = Path.home() / "workspace" / "produksi-1204"
BUILDER = BASE / "scripts" / "build_shot_plan_v3.3.py"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    bak = json.loads((BASE / "assets.json.v3.2-bak").read_text(encoding="utf-8"))
    new = json.loads((BASE / "assets.json").read_text(encoding="utf-8"))
    assert new["vo"]["speed"] == 92, f"assets.json speed {new['vo'].get('speed')} (harapkan 92)"
    merged = dict(new)
    merged["panel"] = bak["panel"]
    # verifikasi jebakan: subjek v3.2 yang dipakai load_events32
    assert merged["panel"]["pnl_042"]["subject"] == "penjarahan", \
        f"panel gabungan salah: {merged['panel']['pnl_042']['subject']}"
    assert new["panel"]["pnl_042"]["subject"] == "tawaran", "panel baru bukan v3.3?"
    merged_path = Path("/tmp/assets-build-speed92.json")
    merged_path.write_text(json.dumps(merged, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"assets gabungan: {merged_path} (panel v3.2: {len(merged['panel'])} entri, "
          f"durasi/onset speed 92: {len(merged['durasi_wav_dtk'])} baris)")

    src = BUILDER.read_text(encoding="utf-8")
    src = src.replace(
        'ASSETS = BASE / "assets.json"',
        'ASSETS = Path("/tmp/assets-build-speed92.json")')
    assert 'ASSETS = Path("/tmp/assets-build-speed92.json")' in src
    # cegah duplikasi catatan v3.3 di skema_catatan (plan lama sudah memuatnya)
    old = ('    plan = {\n        "proyek": "The World When Constantinople Fell (1198–1210)",')
    assert old in src
    src = src.replace(
        '        "skema_catatan": project_lama["skema_catatan"] + catatan_baru,',
        '        "skema_catatan": project_lama["skema_catatan"] + [c for c in catatan_baru\n'
        '                                               if c not in project_lama["skema_catatan"]],')
    assert 'if c not in project_lama["skema_catatan"]' in src
    copy = Path("/tmp/build_shot_plan_speed92.py")
    copy.write_text(src, encoding="utf-8")
    print(f"builder salinan: {copy}")
    if a.dry_run:
        print("dry-run: berhenti sebelum menjalankan builder.")
        return
    r = subprocess.run([sys.executable, str(copy)], capture_output=True, text=True)
    print(r.stdout[-6000:])
    if r.stderr:
        print("STDERR:", r.stderr[-2000:])
    print(f"builder exit: {r.returncode}")
    if r.returncode != 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
