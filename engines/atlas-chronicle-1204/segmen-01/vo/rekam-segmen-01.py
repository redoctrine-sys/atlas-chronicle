#!/usr/bin/env python3
"""Rekam VO baru segmen 01 pilot 1204 (naskah v3.4.3) — 11 unit.

Satu batch, satu suara, satu speed: Helio avocado_v2:MAI_03, speed 92.
Prosedur = rekam_speed92.py: TTS CLI -> normalisasi peak -1,0 dBFS
(ffmpeg volumedetect/volume) -> berkas final Vxxx.wav di segmen-01/vo/.
V001-V003 TIDAK direkam di sini (dipakai ulang dari tes 30 dtk, lihat laporan).
teks_tts: tahun dibaca berpasangan ("1204" -> "twelve oh four",
"1198" -> "eleven ninety-eight", "1210" -> "twelve ten",
"1200" -> "twelve hundred", "1199" -> "eleven ninety-nine",
"1201" -> "twelve oh one") — konsisten seluruh episode, lihat laporan.
Log: rekam-segmen-01.log (skema JSON yang sama dengan rekam-speed92.log).
Retry: 1x per unit bila TTS gagal.
"""
import hashlib, json, os, subprocess, wave
from pathlib import Path

BASE = Path.home() / "workspace" / "produksi-1204" / "segmen-01" / "vo"
TTS = "/opt/hatch/bin/tts"
VOICE = "avocado_v2:MAI_03"
SPEED = 92
TARGET_PEAK_DBFS = -1.0
LOG = BASE / "rekam-segmen-01.log"

UNITS = [
    ("V005", "Constantinople stood at its centre — capital of the Byzantine Empire, the richest city in Christendom."),
    ("V011", "A book brought new numbers to Europe — and far to the east, a chief named Temujin united the steppe."),
    ("V013", "To see how, go back six years — to eleven ninety-eight — and follow the world to twelve ten."),
    ("V014", "In eleven ninety-eight, a new pope, Innocent the Third, called for a new crusade — a holy war for Jerusalem."),
    ("V015", "The crusade's target was Egypt — and in Egypt, in twelve hundred, al-Adil took the throne."),
    ("V015a", "Egypt was the heart of the Ayyubid sultanate — the Muslim power that held Jerusalem."),
    ("V016", "On the seventeenth of February, he proclaimed himself sultan."),
    ("V017", "He deposed the young sultan, al-Mansur — a boy of twelve."),
    ("V024", "Back in November eleven ninety-nine, at a tournament at Écry, in France, two great lords had taken the cross — and the crusade's army began to gather."),
    ("V025", "But the crusade had no ships — and no money to pay for them."),
    ("V026", "In the spring of twelve oh one, Venice and its ruler, the blind doge Enrico Dandolo, signed a contract to carry the army east."),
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
            rec = {"id_baris": id_baris, "folder": "segmen-01/vo",
                   "berkas": f"{id_baris}.wav", "status": "ok", "speed": SPEED,
                   "gain_db": gain, "durasi_dtk": dur, "sha256": sha256(final),
                   "teks_tts": teks}
            ok_n += 1
        else:
            rec = {"id_baris": id_baris, "folder": "segmen-01/vo",
                   "berkas": f"{id_baris}.wav", "status": "GAGAL", "speed": SPEED}
            fail_n += 1
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(f"{id_baris}: {'OK' if sukses else 'GAGAL'} "
              f"gain={gain} dur={dur}", flush=True)
    print(f"SELESAI: ok {ok_n}, GAGAL {fail_n}, retry-sukses {retry_n}")


if __name__ == "__main__":
    main()
