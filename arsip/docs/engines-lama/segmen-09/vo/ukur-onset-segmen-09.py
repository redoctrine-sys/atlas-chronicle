#!/usr/bin/env python3
"""Ukur onset tiap unit segmen 09 (ffmpeg silencedetect noise=-45dB:d=0.05).

PENTING (pelajaran S2): regex HARUS memakai re.S (DOTALL) — tanpa itu pasangan
hening-awal terlewat dan onset dilaporkan 0,000. onset = akhir hening awal
(silence_end pertama yang pasangannya bermula di silence_start 0); 0.0 bila
berkas bermula langsung dengan bicara. Keluaran: onset-terukur.json +
timeline-segmen-09.json (jeda antar-baris 0,637 dtk).
"""
import json, re, subprocess, wave
from pathlib import Path

BASE = Path(__file__).resolve().parent
ORDER = ["V202", "V203", "V204", "V205", "V206", "V207", "V208", "V209",
         "V210", "V211", "V212", "V213", "V214", "V215", "V216", "V217",
         "V218", "V219", "V220", "V221", "V222", "V223", "V224", "V225",
         "V226", "V227", "V228", "V229"]
JEDA = 0.637

PAIR = re.compile(r"silence_start:\s*([\d.]+).*?silence_end:\s*([\d.]+)",
                  re.S)


def onset_dan_durasi(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af",
                        "silencedetect=noise=-45dB:d=0.05", "-f", "null", "-"],
                       capture_output=True, text=True)
    onset = 0.0
    for m in PAIR.finditer(r.stderr):
        start, end = float(m.group(1)), float(m.group(2))
        if start == 0.0:
            onset = end
            break
    with wave.open(str(path), "rb") as w:
        dur = w.getnframes() / w.getframerate()
    return round(onset, 3), round(dur, 3)


def main():
    units = []
    for id_baris in ORDER:
        onset, dur = onset_dan_durasi(BASE / f"{id_baris}.wav")
        units.append({"id_baris": id_baris, "berkas": f"{id_baris}.wav",
                      "durasi_dtk": dur, "onset_s": onset})
        print(f"{id_baris}: onset {onset} dur {dur}", flush=True)
    out = {
        "metode": "ffmpeg silencedetect noise=-45dB:d=0.05; onset_s = akhir hening awal "
                  "(silence_start 0); 0.0 bila berkas bermula langsung dengan bicara "
                  "(produksi-vo SKILL.md §12)",
        "unit": units,
    }
    with open(BASE / "onset-terukur.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)

    timeline, t = {}, 0.0
    for u in units:
        timeline[u["id_baris"]] = {
            "mulai_file": round(t, 3),
            "mulai_bicara": round(t + u["onset_s"], 3),
            "akhir_file": round(t + u["durasi_dtk"], 3),
        }
        t += u["durasi_dtk"] + JEDA
    total = round(t - JEDA, 3)
    with open(BASE / "timeline-segmen-09.json", "w", encoding="utf-8") as f:
        json.dump({"jeda_antar_baris_dtk": JEDA, "total_segmen_dtk": total,
                   "timeline": timeline}, f, ensure_ascii=False, indent=1)
    print(f"total segmen: {total} dtk (bicara "
          f"{round(sum(u['durasi_dtk'] for u in units), 3)} + "
          f"{len(units) - 1} jeda x {JEDA})")
    print("onset min/maks:",
          min(u["onset_s"] for u in units), max(u["onset_s"] for u in units))


if __name__ == "__main__":
    main()
