#!/usr/bin/env python3
"""Update blok `vo` project.json sesudah rebuild shot plan speed 92.

Dipakai 2026-12-09. Membaca angka dari shot_plan.json baru (durasi_bicara_dtk
+ target_durasi) dan assets.json (vo.speed). Bidang lain project.json
(terbuka, skema_catatan, naskah, keputusan_diterapkan) TIDAK disentuh —
rebuild ini hanya ganti speed.

Pakai: python3 update_project_speed92.py [--dry-run]
"""
import argparse, json
from pathlib import Path

BASE = Path.home() / "workspace" / "produksi-1204"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    plan = json.loads((BASE / "shot_plan.json").read_text(encoding="utf-8"))
    assets = json.loads((BASE / "assets.json").read_text(encoding="utf-8"))
    p = json.loads((BASE / "project.json").read_text(encoding="utf-8"))
    assert assets["vo"]["speed"] == 92, "assets.json belum speed 92"
    assert plan["versi_rencana"] == "v3.3", "shot plan bukan v3.3"
    lama = dict(p["vo"])
    p["vo"]["speed"] = 92
    p["vo"]["durasi_bicara_dtk"] = plan["durasi_bicara_dtk"]
    p["vo"]["durasi_dengan_jeda_dtk"] = plan["target_durasi"]
    p["vo"]["catatan"] = (
        "Rekam ulang PENUH speed 92 (2026-12-09, keputusan Skipper +10%): "
        "368 unit (350 vo-v3.2/ + 18 vo-v3.3/), satu speed satu suara satu sesi. "
        "Nilai speed 82 tersimpan di vo-v3.2-speed82-bak/ + vo-v3.3-speed82-bak/ "
        "dan assets.json durasi_wav_dtk_speed82 / onset_s_speed82. "
        "Shot plan dibangun ulang dari assets speed 92 (hanya ganti speed; "
        "perbaikan review Opus TIDAK diterapkan di rebuild ini).")
    print(f"vo lama: speed {lama['speed']}, bicara {lama['durasi_bicara_dtk']} dtk, "
          f"dgn jeda {lama['durasi_dengan_jeda_dtk']} dtk")
    print(f"vo baru: speed {p['vo']['speed']}, bicara {p['vo']['durasi_bicara_dtk']} dtk, "
          f"dgn jeda {p['vo']['durasi_dengan_jeda_dtk']} dtk "
          f"({p['vo']['durasi_dengan_jeda_dtk']/60:.1f} mnt)")
    if a.dry_run:
        return
    (BASE / "project.json").write_text(json.dumps(p, ensure_ascii=False, indent=1),
                                       encoding="utf-8")
    print("project.json ditulis.")


if __name__ == "__main__":
    main()
