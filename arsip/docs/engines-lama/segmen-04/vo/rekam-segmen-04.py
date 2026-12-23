#!/usr/bin/env python3
"""Rekam VO baru segmen 04 pilot 1204 (naskah v3.4.3) — 12 unit.

Satu batch, satu suara, satu speed: Helio avocado_v2:MAI_03, speed 92.
Prosedur = rekam-segmen-03.py (salinan pola): TTS CLI -> normalisasi peak
-1,0 dBFS (ffmpeg volumedetect/volume) -> berkas final Vxxx.wav di segmen-04/vo/.
teks_tts: tahun dibaca berpasangan ("1203" -> "twelve oh three",
"1204" -> "twelve oh four") — konsisten seluruh episode, lihat laporan VO
segmen 01 §3, segmen 02 §3, segmen 03 §3. Angka bukan-tahun tetap digit
(pola S3 §3); di segmen ini tidak ada angka bukan-tahun pada unit baru.
Log: rekam-segmen-04.log (skema JSON yang sama dengan rekam-speed92.log).
Retry: 1x per unit bila TTS gagal.
"""
import hashlib, json, os, subprocess, wave
from pathlib import Path

BASE = Path.home() / "workspace" / "produksi-1204" / "segmen-04" / "vo"
TTS = "/opt/hatch/bin/tts"
VOICE = "avocado_v2:MAI_03"
SPEED = 92
TARGET_PEAK_DBFS = -1.0
LOG = BASE / "rekam-segmen-04.log"

UNITS = [
    ("V073", "On the steppe of Mongolia, in the autumn of twelve oh three, Temujin destroyed the Kereit, one of its great tribal confederations."),
    ("V074", "Tribe by tribe, the steppe was gathering under one Mongol chief."),
    ("V076", "In France, in twelve oh three, Philip was winning the war for Normandy — one siege at a time."),
    ("V077", "Richard had built Château Gaillard in two years — above the Seine, to guard Rouen, the capital of Normandy."),
    ("V078", "The siege began in the late summer."),
    ("V079", "Inside, the garrison drove out the townspeople it could not feed — the useless mouths."),
    ("V080", "They were left between the castle and the besiegers — to starve."),
    ("V082a", "Its ally Alexios was dead, its promised pay was gone, and its leaders had agreed to divide the empire."),
    ("V083", "At the head of the Venetians stood the blind doge — Enrico Dandolo."),
    ("V091", "On the ninth of April, twelve oh four, the fleet attacked — and was thrown back."),
    ("V092", "The army waited two days, and the priests preached to the soldiers."),
    ("V093", "On the twelfth of April, a strong north wind drove the Venetian ships against the walls."),
]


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
        return os.path.exists(out_raw) and os.path.getsize(out_raw) > 1000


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
    ok_n = fail_n = retry_n = 0
    for id_baris, teks in UNITS:
        final = BASE / f"{id_baris}.wav"
        raw = BASE / f".tmp-{id_baris}.wav"
        sukses = False
        gain = dur = None
        for attempt in (1, 2):
            if raw.exists():
                raw.unlink()
            if tts_one(teks, raw):
                res = normalisasi(raw, final)
                if res is not None:
                    gain, dur = res
                    sukses = True
                    if attempt == 2:
                        retry_n += 1
                    break
            print(f"{id_baris}: percobaan {attempt} gagal, "
                  f"{'coba lagi' if attempt == 1 else 'MENYERAH'}", flush=True)
        if raw.exists():
            raw.unlink()
        if sukses:
            rec = {"id_baris": id_baris, "folder": "segmen-04/vo",
                   "berkas": f"{id_baris}.wav", "status": "ok", "speed": SPEED,
                   "gain_db": gain, "durasi_dtk": dur, "sha256": sha256(final),
                   "teks_tts": teks}
            ok_n += 1
        else:
            rec = {"id_baris": id_baris, "folder": "segmen-04/vo",
                   "berkas": f"{id_baris}.wav", "status": "GAGAL", "speed": SPEED}
            fail_n += 1
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(f"{id_baris}: {'OK' if sukses else 'GAGAL'} "
              f"gain={gain} dur={dur}", flush=True)
    print(f"SELESAI: ok {ok_n}, GAGAL {fail_n}, retry-sukses {retry_n}")


if __name__ == "__main__":
    main()
