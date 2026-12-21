#!/usr/bin/env python3
"""Rekam ulang VO V082 segmen 04 (naskah v3.4.3, baris 199 diganti 2026-12-12).

Perintah Skipper 12 Des 07:04. Teks baru (12 kata kanon):
  "By March 1204, the crusade had resolved to take Constantinople by force."
Teks TTS (aturan terkunci: "1204" -> "twelve oh four"):
  "By March twelve oh four, the crusade had resolved to take Constantinople by force."
Suara Helio avocado_v2:MAI_03, speed 92, peak -1,0 dBFS, WAV 24 kHz mono 16-bit.
Pola = rekam-segmen-04.py (TTS CLI -> normalisasi). Take lama (pakai-ulang vo-v3.2
S089, sha c3207e00...) sudah dibackup ke backup-v082-v32/ sebelum rekam.
Log: append ke rekam-segmen-04.log (skema JSON yang sama). Retry: 1x bila TTS gagal.
"""
import hashlib, json, subprocess, wave
from pathlib import Path

BASE = Path.home() / "workspace" / "produksi-1204" / "segmen-04" / "vo"
TTS = "/opt/hatch/bin/tts"
VOICE = "avocado_v2:MAI_03"
SPEED = 92
TARGET_PEAK_DBFS = -1.0
LOG = BASE / "rekam-segmen-04.log"

ID_BARIS = "V082"
TEKS_TTS = ("By March twelve oh four, the crusade had resolved "
            "to take Constantinople by force.")


def tts_one(text, out_raw):
    cmd = [TTS, "speak", "--text-stdin", "--voice", VOICE, "--language", "en",
           "--format", "wav", "--speed", str(SPEED), "--output", str(out_raw)]
    try:
        r = subprocess.run(cmd, input=text.encode("utf-8"),
                           capture_output=True, timeout=180)
    except subprocess.TimeoutExpired:
        return False
    if r.returncode != 0:
        return False
    try:
        return json.loads(r.stdout.decode("utf-8", "replace")).get("ok") is True
    except Exception:
        return out_raw.exists() and out_raw.stat().st_size > 1000


def peak_dbfs(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af",
                        "volumedetect", "-f", "null", "-"],
                       capture_output=True, text=True)
    for line in r.stderr.splitlines():
        if "max_volume" in line:
            return float(line.split("max_volume:")[1].split(" dB")[0].strip())
    return None


def normalisasi(raw, final):
    mx = peak_dbfs(raw)
    if mx is None:
        return None
    gain = round(TARGET_PEAK_DBFS - mx, 2)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                        "-i", str(raw), "-af", f"volume={gain}dB", str(final)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        return None
    with wave.open(str(final), "rb") as w:
        assert w.getframerate() == 24000 and w.getnchannels() == 1 \
            and w.getsampwidth() == 2, f"format bukan 24kHz mono 16-bit: {final}"
        dur = w.getnframes() / w.getframerate()
    return gain, round(dur, 3)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    final = BASE / f"{ID_BARIS}.wav"
    raw = BASE / f".tmp-{ID_BARIS}.wav"
    sukses = False
    gain = dur = None
    for attempt in (1, 2):
        if raw.exists():
            raw.unlink()
        if tts_one(TEKS_TTS, raw):
            res = normalisasi(raw, final)
            if res is not None:
                gain, dur = res
                sukses = True
                if attempt == 2:
                    print(f"{ID_BARIS}: retry percobaan 2 sukses", flush=True)
                break
        print(f"{ID_BARIS}: percobaan {attempt} gagal, "
              f"{'coba lagi' if attempt == 1 else 'MENYERAH'}", flush=True)
    if raw.exists():
        raw.unlink()
    if sukses:
        rec = {"id_baris": ID_BARIS, "folder": "segmen-04/vo",
               "berkas": f"{ID_BARIS}.wav", "status": "ok", "speed": SPEED,
               "gain_db": gain, "durasi_dtk": dur, "sha256": sha256(final),
               "teks_tts": TEKS_TTS}
        print(f"{ID_BARIS}: OK gain={gain} dur={dur} sha={rec['sha256'][:8]}",
              flush=True)
    else:
        rec = {"id_baris": ID_BARIS, "folder": "segmen-04/vo",
               "berkas": f"{ID_BARIS}.wav", "status": "GAGAL", "speed": SPEED}
        print(f"{ID_BARIS}: GAGAL", flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return 0 if sukses else 1


if __name__ == "__main__":
    raise SystemExit(main())
