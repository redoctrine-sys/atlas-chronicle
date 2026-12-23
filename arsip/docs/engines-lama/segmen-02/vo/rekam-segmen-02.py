#!/usr/bin/env python3
"""Rekam VO baru segmen 02 pilot 1204 (naskah v3.4.3) — 12 unit.

Satu batch, satu suara, satu speed: Helio avocado_v2:MAI_03, speed 92.
Prosedur = rekam-segmen-01.py (salinan pola): TTS CLI -> normalisasi peak
-1,0 dBFS (ffmpeg volumedetect/volume) -> berkas final Vxxx.wav di segmen-02/vo/.
teks_tts: tahun dibaca berpasangan ("1204" -> "twelve oh four",
"1202" -> "twelve oh two", "1203" -> "twelve oh three",
"1200" -> "twelve hundred", "1199" -> "eleven ninety-nine") — konsisten
seluruh episode, lihat laporan VO segmen 01 §3.
Log: rekam-segmen-02.log (skema JSON yang sama dengan rekam-speed92.log).
Retry: 1x per unit bila TTS gagal.
"""
import hashlib, json, os, subprocess, wave
from pathlib import Path

BASE = Path.home() / "workspace" / "produksi-1204" / "segmen-02" / "vo"
TTS = "/opt/hatch/bin/tts"
VOICE = "avocado_v2:MAI_03"
SPEED = 92
TARGET_PEAK_DBFS = -1.0
LOG = BASE / "rekam-segmen-02.log"

UNITS = [
    ("V031", "On the eighth of September, twelve oh two, Dandolo took the cross himself."),
    ("V032", "The crusade turned on Zara, a Christian city across the Adriatic — to pay its debt to Venice."),
    ("V033", "In November twelve oh two, Zara fell."),
    ("V035", "It came from Alexios Angelos — son of Isaac, the deposed emperor of Constantinople, blinded by his own brother."),
    ("V040", "In June twelve oh three, the fleet reached Constantinople. The usurper fled — and in August, Alexios was crowned beside his freed father."),
    ("V044", "By March twelve oh four, the leaders had drawn up a treaty — to conquer the empire, and divide it between them."),
    ("V045", "Step back to eleven ninety-nine: in France, Richard of England was dying at Châlus."),
    ("V045a", "Richard was king of England — but in France he held Normandy and Anjou as a vassal of the French king, Philip."),
    ("V046", "He died in April — and his lands began to break apart."),
    ("V048", "In May twelve hundred, at Le Goulet, Philip of France recognised John as Richard's heir — for border lands, and twenty thousand marks."),
    ("V050", "In twelve oh two, Philip summoned John to his court. John refused — and Philip declared him a rebel, and took his lands in France."),
    ("V051", "At Mirebeau, in August twelve oh two, John's men captured his nephew Arthur — his rival for Richard's lands."),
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
            rec = {"id_baris": id_baris, "folder": "segmen-02/vo",
                   "berkas": f"{id_baris}.wav", "status": "ok", "speed": SPEED,
                   "gain_db": gain, "durasi_dtk": dur, "sha256": sha256(final),
                   "teks_tts": teks}
            ok_n += 1
        else:
            rec = {"id_baris": id_baris, "folder": "segmen-02/vo",
                   "berkas": f"{id_baris}.wav", "status": "GAGAL", "speed": SPEED}
            fail_n += 1
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(f"{id_baris}: {'OK' if sukses else 'GAGAL'} "
              f"gain={gain} dur={dur}", flush=True)
    print(f"SELESAI: ok {ok_n}, GAGAL {fail_n}, retry-sukses {retry_n}")


if __name__ == "__main__":
    main()
