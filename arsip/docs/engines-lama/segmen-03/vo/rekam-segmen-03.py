#!/usr/bin/env python3
"""Rekam VO baru segmen 03 pilot 1204 (naskah v3.4.3) — 21 unit.

Satu batch, satu suara, satu speed: Helio avocado_v2:MAI_03, speed 92.
Prosedur = rekam-segmen-02.py (salinan pola): TTS CLI -> normalisasi peak
-1,0 dBFS (ffmpeg volumedetect/volume) -> berkas final Vxxx.wav di segmen-03/vo/.
teks_tts: tahun dibaca berpasangan ("1203" -> "twelve oh three",
"1202" -> "twelve oh two", "1180" -> "eleven eighty") — konsisten
seluruh episode, lihat laporan VO segmen 01 §3 dan segmen 02 §3.
Angka Fibonacci V060 (1, 2, 3, 5, 8, 13) TETAP digit di teks_tts, cermin
v3.2 S169 (bukan dieja) — dicatat di laporan segmen 03.
Log: rekam-segmen-03.log (skema JSON yang sama dengan rekam-speed92.log).
Retry: 1x per unit bila TTS gagal.
"""
import hashlib, json, os, subprocess, wave
from pathlib import Path

BASE = Path.home() / "workspace" / "produksi-1204" / "segmen-03" / "vo"
TTS = "/opt/hatch/bin/tts"
VOICE = "avocado_v2:MAI_03"
SPEED = 92
TARGET_PEAK_DBFS = -1.0
LOG = BASE / "rekam-segmen-03.log"

UNITS = [
    ("V052", "In April twelve oh three, Arthur vanished. One chronicle says John killed him with his own hand, at Rouen — but how he died is not known for certain."),
    ("V053", "Back in twelve oh two, in Fustat, in the Egypt of al-Adil, lived Moses Maimonides — scholar and physician."),
    ("V054", "He was born in Córdoba, in the south of Spain — and his family fled."),
    ("V055", "By way of Fez and Acre, he came to Fustat — and became physician to the wazir of the sultan Saladin."),
    ("V056", "There he wrote the Mishneh Torah, his code of Jewish law — fourteen books, completed in eleven eighty."),
    ("V056a", "A Jew, born in Muslim Spain, he served a Muslim court — in the very land the crusade meant to strike."),
    ("V057", "In twelve oh two, Leonardo of Pisa wrote a book that would change how Europe counted."),
    ("V058", "He had learned the numerals of the Arabs as a young man — at Bugia, in North Africa."),
    ("V058a", "Until then, Europe wrote its numbers in Roman numerals — and did its sums on counting boards."),
    ("V059", "He called it Liber Abaci, the Book of Calculation — and it taught Europe to count with nine figures, and zero."),
    ("V060", "In it, he posed a puzzle about breeding rabbits — and the numbers, 1, 2, 3, 5, 8, 13, still carry his name, Fibonacci — son of Bonacci."),
    ("V062", "Tyre, Acre, and Nablus were ruined — and some thirty thousand people died."),
    ("V064", "Europe learned to count. Syria counted its dead."),
    ("V065", "In the east, in twelve oh three, another empire was breaking — the empire of the Ghurids."),
    ("V066", "From what is now Afghanistan, it joined Persia to India."),
    ("V067", "Its two sultans were brothers — and in March twelve oh three, the elder, Ghiyath al-Din, died at Herat."),
    ("V068", "The younger, Muhammad, ruled alone — and turned his armies north, to Khurasan."),
    ("V068a", "There, his rival was Khwarezm — an empire of Central Asia, ruled by a shah."),
    ("V069", "Far to the east, in twelve oh three, a kingdom was vanishing — Champa."),
    ("V070", "It lay on the coast of what is now Vietnam — beside the Khmer Empire of Cambodia, under Jayavarman the Seventh."),
    ("V071", "That year, the Khmer swallowed it whole — and Champa became a province."),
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
            rec = {"id_baris": id_baris, "folder": "segmen-03/vo",
                   "berkas": f"{id_baris}.wav", "status": "ok", "speed": SPEED,
                   "gain_db": gain, "durasi_dtk": dur, "sha256": sha256(final),
                   "teks_tts": teks}
            ok_n += 1
        else:
            rec = {"id_baris": id_baris, "folder": "segmen-03/vo",
                   "berkas": f"{id_baris}.wav", "status": "GAGAL", "speed": SPEED}
            fail_n += 1
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(f"{id_baris}: {'OK' if sukses else 'GAGAL'} "
              f"gain={gain} dur={dur}", flush=True)
    print(f"SELESAI: ok {ok_n}, GAGAL {fail_n}, retry-sukses {retry_n}")


if __name__ == "__main__":
    main()
