#!/usr/bin/env python3
"""Rekam VO baru segmen 06 pilot 1204 (naskah v3.4.3) — 9 unit.

Satu batch, satu suara, satu speed: Helio avocado_v2:MAI_03, speed 92.
Prosedur = rekam-segmen-03.py: TTS CLI -> normalisasi peak -1,0 dBFS
(ffmpeg volumedetect/volume) -> berkas final Vxxx.wav di segmen-06/vo/.
teks_tts: tahun dibaca berpasangan ("1204" -> "twelve oh four",
"1205" -> "twelve oh five") — konsisten seluruh episode.
Angka bukan-tahun tetap kata/digit apa adanya (V139: "three hundred",
"fifty-four thousand" sudah berupa kata di naskah — pola S3 §3).
Log: rekam-segmen-06.log (skema JSON yang sama dengan rekam-speed92.log).
Retry: 1x per unit bila TTS gagal.

CATATAN VERIFIKASI (2026-12-11): daftar rekam ulang peta segmen S6
menyebut 10 unit termasuk V135, tetapi verifikasi kata-per-kata terhadap
manifest vo-v3.2 (350 unit) + vo-v3.3 (20 unit) menunjukkan teks_kanon
V135 SAMA PERSIS dengan vo-v3.3/N05.wav (speed 92, Helio sama, sha
3319c1e6...) — jadi V135 PAKAI ULANG dari vo-v3.3/N05, bukan rekam ulang.
Demikian pula V131: v3.2/S149 berbeda ("the book"), tetapi vo-v3.3/S149
sama persis ("the Mishneh Torah") — V131 PAKAI ULANG dari vo-v3.3/S149.
Rekam ulang segmen ini = 9 unit; pakai ulang = 18 unit.
"""
import hashlib, json, os, subprocess, wave
from pathlib import Path

BASE = Path.home() / "workspace" / "produksi-1204" / "segmen-06" / "vo"
TTS = "/opt/hatch/bin/tts"
VOICE = "avocado_v2:MAI_03"
SPEED = 92
TARGET_PEAK_DBFS = -1.0
LOG = BASE / "rekam-segmen-06.log"

UNITS = [
    ("V127", "A silver coin, struck in May twelve oh four, celebrates the conquest."),
    ("V130", "At the end of twelve oh four, Moses Maimonides died in Egypt — in the city the crusade never reached."),
    ("V136", "But for Baldwin and Dandolo, the victory of twelve oh four at Constantinople did not last a year."),
    ("V137a", "The new empire had pushed north — toward the lands of Kaloyan, king of the Bulgarians."),
    ("V138", "On the fourteenth of April, twelve oh five, at Adrianople, the Bulgarians broke the new emperor's army."),
    ("V139", "The Latins counted some three hundred knights. Villehardouin put the enemy at fifty-four thousand."),
    ("V141", "Baldwin was taken prisoner — by Kaloyan himself."),
    ("V143", "He was held in a tower at Tarnovo, the Bulgarian capital."),
    ("V144", "He died in captivity, about twelve oh five. How he died is not known — one account says his skull was made into a drinking cup."),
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
            rec = {"id_baris": id_baris, "folder": "segmen-06/vo",
                   "berkas": f"{id_baris}.wav", "status": "ok", "speed": SPEED,
                   "gain_db": gain, "durasi_dtk": dur, "sha256": sha256(final),
                   "teks_tts": teks}
            ok_n += 1
        else:
            rec = {"id_baris": id_baris, "folder": "segmen-06/vo",
                   "berkas": f"{id_baris}.wav", "status": "GAGAL", "speed": SPEED}
            fail_n += 1
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(f"{id_baris}: {'OK' if sukses else 'GAGAL'} "
              f"gain={gain} dur={dur}", flush=True)
    print(f"SELESAI: ok {ok_n}, GAGAL {fail_n}, retry-sukses {retry_n}")


if __name__ == "__main__":
    main()
