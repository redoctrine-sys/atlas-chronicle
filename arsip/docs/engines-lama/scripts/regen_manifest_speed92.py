#!/usr/bin/env python3
"""Regenerasi vo-manifest.json sesudah re-record satu speed (fungsi skill produksi-vo).

Dipakai 2026-12-09: manifest speed 92. Memakai fungsi skill
(vo_manifest.hitung_kata / ukur_wav) — BUKAN CLI, karena CLI tidak membaca
format daftar naskah v3.3 maupun ID N (alasan yang sama seperti manifest
v3.3 dulu). Struktur manifest lama dipertahankan (teks, id_unit, berkas,
jeda_sesudah_rancang, catatan lama); yang diperbarui per unit: sha256,
durasi_dtk, pace, laju_naskah, jeda_sesudah_terukur, param.speed, take.
Take = 1 (sesi re-record baru, satu take); riwayat take lama dicatat di
catatan + tersimpan di manifest backup (vo-*-speed82-bak/).

Pakai:
  python3 regen_manifest_speed92.py --folder vo-v3.2 --speed 92 --target-pace 2.20
  python3 regen_manifest_speed92.py --folder vo-v3.3 --speed 92 --target-pace 2.20
Menulis manifest baru ke folder yang sama (manifest lama sudah ada di backup).
"""
import argparse, hashlib, json, sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "workspace" / "custom-skills" / "produksi-vo" / "scripts"))
from vo_manifest import hitung_kata, ukur_wav  # noqa: E402

BASE = Path.home() / "workspace" / "produksi-1204"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--folder", required=True, choices=["vo-v3.2", "vo-v3.3"])
    ap.add_argument("--speed", type=int, required=True)
    ap.add_argument("--target-pace", type=float, required=True)
    a = ap.parse_args()

    path = BASE / a.folder / "vo-manifest.json"
    m = json.loads(path.read_text(encoding="utf-8"))
    units, hilang, format_set = [], [], set()
    tot_kanon = tot_tts = 0
    tot_dur = 0.0
    for u in m["unit"]:
        p = BASE / a.folder / u["berkas"]
        if not p.exists():
            hilang.append(u["berkas"])
            continue
        durasi, hening, fmt = ukur_wav(str(p))
        format_set.add(fmt)
        sha = hashlib.sha256(p.read_bytes()).hexdigest()
        kk = hitung_kata(u["teks_kanon"])
        kt = hitung_kata(u["teks_tts"])
        assert kk == u["kata_kanon"], f"{u['id_baris']}: kata_kanon {kk} != manifest {u['kata_kanon']}"
        assert kt == u["kata_tts"], f"{u['id_baris']}: kata_tts {kt} != manifest {u['kata_tts']}"
        tot_kanon += kk
        tot_tts += kt
        tot_dur += durasi
        units.append({
            "id_unit": u["id_unit"], "id_baris": u["id_baris"],
            "teks_kanon": u["teks_kanon"], "teks_tts": u["teks_tts"],
            "suara": u["suara"],
            "param": {"speed": a.speed, "pitch": None, "gaya": None},
            "take": 1, "berkas": u["berkas"], "sha256": sha,
            "durasi_dtk": durasi, "kata_kanon": kk, "kata_tts": kt,
            "pace": round(kt / durasi, 3) if durasi else None,
            "laju_naskah": round(kk / durasi, 3) if durasi else None,
            "jeda_sesudah_rancang": u["jeda_sesudah_rancang"],
            "jeda_sesudah_terukur": hening,
            "kata_ts": None,
        })
    if hilang:
        sys.exit(f"berkas VO hilang: {hilang}")
    tot_dur = round(tot_dur, 3)
    m["target_pace"] = {
        "nilai": a.target_pace,
        "asal": ("keputusan Skipper 2026-12-09: +10% vs pace agregat speed 82 "
                 "(2,002 kata/dtk); speed 92 dipilih dari uji pace 3 baris "
                 "(N01/S190/S254): 92 terukur +10,8%"),
        "pita": 0.05, "satuan": "kata/dtk, basis teks_tts",
    }
    m["agregat"] = {
        "n_unit": len(units),
        "total_kata_kanon": tot_kanon, "total_kata_tts": tot_tts,
        "total_durasi_dtk": tot_dur,
        "pace_agregat": round(tot_tts / tot_dur, 3) if tot_dur else None,
        "laju_naskah_agregat": round(tot_kanon / tot_dur, 3) if tot_dur else None,
        "total_jeda_rancang_dtk": round(sum(u["jeda_sesudah_rancang"] for u in units), 3),
        "estimasi_durasi_film_minimum_dtk": tot_dur,
        "estimasi_wpm_film_batas_atas": round(tot_kanon / (tot_dur / 60.0), 1) if tot_dur else None,
        "format_wav": [list(f) for f in sorted(format_set)],
    }
    m["unit"] = units
    m.setdefault("catatan", []).append(
        "Rekam ulang PENUH speed 92 (2026-12-09, keputusan Skipper +10%): "
        "semua unit sesi baru take 1. Take lama (speed 82): S001-S020 take 2, "
        "what-if S342-S350 take 5, sisanya take 1 — tersimpan di "
        "vo-v3.2-speed82-bak/vo-manifest.json dan vo-v3.3-speed82-bak/vo-manifest.json.")
    path.write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    ag = m["agregat"]
    print(f"manifest tertulis: {path}")
    print(f"unit {ag['n_unit']} · kata {ag['total_kata_tts']} · durasi {ag['total_durasi_dtk']} dtk · "
          f"pace {ag['pace_agregat']} kata/dtk")


if __name__ == "__main__":
    main()
