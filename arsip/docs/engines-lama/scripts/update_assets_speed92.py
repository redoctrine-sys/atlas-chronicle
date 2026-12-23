#!/usr/bin/env python3
"""Update assets.json sesudah re-record satu speed: ukur ulang durasi + onset
SEMUA 355 baris dari WAV baru, tulis ke assets.json.

Dipakai 2026-12-09: speed 92. Metode onset SAMA seperti v3.2/v3.3
(ffmpeg silencedetect -45dB d=0.05; onset = silence_end hening awal; 0.0
bila suara mulai di awal berkas — fungsi disalin dari
scripts/build_shot_plan_v3.3.py::onset_ukur, termasuk koreksi pasangan
start/end yang tidak bersebelahan di stderr ffmpeg).

Nilai speed 82 (355 baris) disimpan dulu sebagai kunci baru
durasi_wav_dtk_speed82 / onset_s_speed82 (pola yang sama seperti kunci
durasi_wav_dtk_v3.2/onset_s_v3.2 yang hanya menyimpan 13 baris superseded).
Kunci panel/peta/musik_sfx/kata_ts TIDAK disentuh.

Sumber WAV: 18 baris NEW20 dari vo-v3.3/, 337 baris lain dari vo-v3.2/.

Pakai: python3 update_assets_speed92.py [--dry-run]
"""
import argparse, json, re, subprocess, wave
from pathlib import Path

BASE = Path.home() / "workspace" / "produksi-1204"
VO_DIR = BASE / "vo-v3.2"
VO33_DIR = BASE / "vo-v3.3"
NEW20 = {"N01", "N02", "N03", "N04", "N05", "N06", "S063", "S079", "S082",
         "S132", "S149", "S154", "S189", "S190", "S194", "S210", "S234", "S254",
         "S138", "S140"}  # +S138 +S140: revisi G2 penuh Opus 2026-12-09
GAP = 1.12


def wav_durasi(path):
    with wave.open(str(path), "rb") as w:
        return round(w.getnframes() / w.getframerate(), 3)


def onset_ukur(path):
    """onset via ffmpeg silencedetect -45dB (metode yang sama dengan assets.json)."""
    r = subprocess.run(["ffmpeg", "-i", str(path), "-af",
                        "silencedetect=noise=-45dB:d=0.05", "-f", "null", "-"],
                       capture_output=True, text=True)
    starts = re.findall(r"silence_start: ([\d.]+)", r.stderr)
    ends = re.findall(r"silence_end: ([\d.]+)", r.stderr)
    pairs = list(zip(starts, ends))
    if pairs and float(pairs[0][0]) <= 0.01:
        return round(float(pairs[0][1]), 3)
    return 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    assets = json.loads((BASE / "assets.json").read_text(encoding="utf-8"))
    lids = sorted(assets["durasi_wav_dtk"].keys())
    assert len(lids) == 355, f"baris: {len(lids)}"
    dur, ons = {}, {}
    for lid in lids:
        folder = VO33_DIR if lid in NEW20 else VO_DIR
        p = folder / f"{lid}.wav"
        assert p.exists(), f"hilang: {p}"
        dur[lid] = wav_durasi(p)
        ons[lid] = onset_ukur(p)
    total = round(sum(dur.values()), 3)
    onvals = list(ons.values())
    print(f"baris: {len(lids)} · bicara total: {total} dtk "
          f"(speed 82: {assets['vo']['durasi_bicara_dtk']} dtk, "
          f"rasio {total / assets['vo']['durasi_bicara_dtk']:.3f})")
    print(f"onset: rata {sum(onvals)/len(onvals):.3f} · maks {max(onvals)} · "
          f"min {min(onvals)} · nol {sum(1 for v in onvals if v == 0.0)}")
    # bandingkan dgn manifest baru (cek silang independen)
    for folder in ("vo-v3.2", "vo-v3.3"):
        m = json.loads((BASE / folder / "vo-manifest.json").read_text(encoding="utf-8"))
        bad = [(u["id_baris"], u["durasi_dtk"], dur[u["id_baris"]])
               for u in m["unit"] if u["id_baris"] in dur
               and abs(u["durasi_dtk"] - dur[u["id_baris"]]) > 0.001]
        # S188 hanya ada di manifest v3.2 (duplikat yang dihapus di v3.3):
        # tidak masuk 355 baris produksi, jadi tidak dicek di sini.
        print(f"cek silang manifest {folder}: {'COCOK' if not bad else f'BEDA {bad[:5]}'}")
    if a.dry_run:
        return
    if "durasi_wav_dtk_speed82" not in assets:
        assets["durasi_wav_dtk_speed82"] = dict(assets["durasi_wav_dtk"])
        assets["onset_s_speed82"] = dict(assets["onset_s"])
    assets["durasi_wav_dtk"] = dur
    assets["onset_s"] = ons
    assets["vo"]["speed"] = 92
    assets["vo"]["durasi_bicara_dtk"] = total
    assets["vo"]["durasi_dengan_jeda_dtk"] = round(total * GAP, 3)
    assets["onset_statistik"] = {
        "total_bicara_dtk": total,
        "rata_onset_dtk": round(sum(onvals) / len(onvals), 3),
        "maks_onset_dtk": max(onvals),
        "min_onset_dtk": min(onvals),
        "nol_onset": sum(1 for v in onvals if v == 0.0),
    }
    if "v3.3-speed92 2026-12-09" not in assets.get("onset_sumber", ""):
      assets["onset_sumber"] = (assets.get("onset_sumber", "")
        + " | v3.3-speed92 2026-12-09: 355 baris diukur ulang dari WAV speed 92 "
          "(silencedetect -45dB, metode sama); nilai speed 82 tersimpan di "
          "durasi_wav_dtk_speed82 / onset_s_speed82.")
    (BASE / "assets.json").write_text(json.dumps(assets, ensure_ascii=False, indent=1),
                                      encoding="utf-8")
    print("assets.json ditulis.")


if __name__ == "__main__":
    main()
