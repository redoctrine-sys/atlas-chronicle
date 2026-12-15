#!/usr/bin/env python3
"""Ukur onset tiap unit segmen 03 (ffmpeg silencedetect noise=-45dB:d=0.05).

PENTING (pelajaran S2): regex HARUS memakai re.S (DOTALL) — tanpa itu pasangan
hening-awal terlewat dan onset dilaporkan 0,000. onset = akhir hening awal
(silence_end pertama yang pasangannya bermula di silence_start 0); 0.0 bila
berkas bermula langsung dengan bicara. Keluaran: onset-terukur.json +
timeline-segmen-03.json (jeda antar-baris 0,637 dtk).
"""
import json, re, subprocess, wave
from pathlib import Path

BASE = Path(__file__).resolve().parent
ORDER = ["V052", "V053", "V054", "V055", "V056", "V056a", "V057", "V058",
         "V058a", "V059", "V060", "V061", "V062", "V063", "V064", "V065",
         "V066", "V067", "V068", "V068a", "V069", "V070", "V071", "V072"]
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
    with open(BASE / "timeline-segmen-03.json", "w", encoding="utf-8") as f:
        json.dump({"jeda_antar_baris_dtk": JEDA, "total_segmen_dtk": total,
                   "timeline": timeline}, f, ensure_ascii=False, indent=1)
    print(f"total segmen: {total} dtk (bicara "
          f"{round(sum(u['durasi_dtk'] for u in units), 3)} + "
          f"{len(units) - 1} jeda x {JEDA})")
    print("onset min/maks:",
          min(u["onset_s"] for u in units), max(u["onset_s"] for u in units))


if __name__ == "__main__":
    main()
