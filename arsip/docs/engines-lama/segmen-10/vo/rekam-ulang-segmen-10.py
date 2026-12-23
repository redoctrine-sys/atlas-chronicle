#!/usr/bin/env python3
"""Rekam ulang VO segmen 10 pilot 1204 (naskah v3.4.3) — 9 unit, take 2.

Keputusan Skipper 2026-12-11 15:44 WIB: "Rekam ulang S10 saja (9 baris)" —
S4 DITERIMA apa adanya (2,322). Alasan: G-VO butir 3 GAGAL pada take lama
pakai-ulang vo-v3.2 (laju_naskah 2,660, +20,9%): laju cepat merata satu sesi
v3.2, bukan satu unit menyimpang.

Satu batch, satu suara, satu speed: Helio avocado_v2:MAI_03, speed 92.
Prosedur = rekam-segmen-03.py: TTS CLI -> normalisasi peak -1,0 dBFS
(ffmpeg volumedetect/volume) -> berkas final Vxxx.wav di segmen-10/vo/.
teks_tts = teks_kanon verbatim (tidak ada tahun/angka yang perlu dieja di
blok ini — sama seperti take lama). Take lama (vo-v3.2 S342-S350) SUDAH
dibackup ke backup-pakai-ulang-v32/ (sha terverifikasi cocok manifest lama)
SEBELUM skrip ini dijalankan; skrip ini menimpa V230-V238.wav dengan take 2.
Log: rekam-ulang-segmen-10.log (skema JSON yang sama dengan
rekam-segmen-03.log). Retry: 1x per unit bila TTS gagal.
"""
import hashlib, json, os, subprocess, wave
from pathlib import Path

BASE = Path.home() / "workspace" / "produksi-1204" / "segmen-10" / "vo"
TTS = "/opt/hatch/bin/tts"
VOICE = "avocado_v2:MAI_03"
SPEED = 92
TARGET_PEAK_DBFS = -1.0
LOG = BASE / "rekam-ulang-segmen-10.log"

UNITS = [
    ("V230", "A question, now — not a fact. What if the crusade had sailed to Egypt, as it meant to?"),
    ("V231", "Constantinople might have stood. The empire might have held its lands for another century."),
    ("V232", "Venice would have been paid — and the Latins would have had no empire to lose at Adrianople."),
    ("V233", "The treasures of the city would have stayed in the city — not in the churches of Venice."),
    ("V234", "And Maimonides — the physician of Fustat — might have lived to see the army arrive at his own city's gates."),
    ("V235", "But the Mongols would still have come. The steppe did not wait for the crusade's decision."),
    ("V236", "Temujin would still have united the tribes, and his grandsons would still have ridden west."),
    ("V237", "The map would have looked different. The storm would have been the same."),
    ("V238", "That is the question. The facts are what you have just heard."),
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
            rec = {"id_baris": id_baris, "folder": "segmen-10/vo",
                   "berkas": f"{id_baris}.wav", "status": "ok", "speed": SPEED,
                   "take": 2, "gain_db": gain, "durasi_dtk": dur,
                   "sha256": sha256(final), "teks_tts": teks,
                   "take_lama": "vo-v3.2 (backup-pakai-ulang-v32/)"}
            ok_n += 1
        else:
            rec = {"id_baris": id_baris, "folder": "segmen-10/vo",
                   "berkas": f"{id_baris}.wav", "status": "GAGAL", "speed": SPEED,
                   "take": 2}
            fail_n += 1
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(f"{id_baris}: {'OK' if sukses else 'GAGAL'} "
              f"gain={gain} dur={dur}", flush=True)
    print(f"SELESAI: ok {ok_n}, GAGAL {fail_n}, retry-sukses {retry_n}")


if __name__ == "__main__":
    main()
