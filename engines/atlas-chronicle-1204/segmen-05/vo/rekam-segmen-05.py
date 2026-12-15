#!/usr/bin/env python3
"""Rekam VO baru segmen 05 pilot 1204 (naskah v3.4.3) — 18 unit.

Satu batch, satu suara, satu speed: Helio avocado_v2:MAI_03, speed 92.
Prosedur = rekam-segmen-03.py: TTS CLI -> normalisasi peak
-1,0 dBFS (ffmpeg volumedetect/volume) -> berkas final Vxxx.wav di segmen-05/vo/.
teks_tts: tahun dibaca berpasangan ("1204" -> "twelve oh four") — konsisten
seluruh episode, lihat laporan VO segmen 01 §3, segmen 02 §3, segmen 03 §3.
Angka bukan-tahun tetap digit/ejaan kanon apa adanya: V112 "sixty-six thousand"
(sudah dieja di kanon), V120/V123 "eighteen horsemen" (dieja), V123 "fifty-five
years" (dieja) — pola S3 §3 (Fibonacci tetap digit).
Log: rekam-segmen-05.log (skema JSON yang sama dengan rekam-speed92.log).
Retry: 1x per unit bila TTS gagal.

PENYIMPANGAN TERVERIFIKASI dari peta segmen (lihat laporan §2): V106 TIDAK
direkam ulang — teks kanon v3.4.3 cocok KATA-PER-KATA dengan vo-v3.3/N04.wav
(speed 92, suara sama, sha terverifikasi), jadi dipakai ulang dari sana.
Rekam baru = 18 unit, pakai ulang = 8 unit.
"""
import hashlib, json, os, subprocess, wave
from pathlib import Path

BASE = Path.home() / "workspace" / "produksi-1204" / "segmen-05" / "vo"
TTS = "/opt/hatch/bin/tts"
VOICE = "avocado_v2:MAI_03"
SPEED = 92
TARGET_PEAK_DBFS = -1.0
LOG = BASE / "rekam-segmen-05.log"

UNITS = [
    ("V099", "On the ninth of May, the crusade's leaders chose one of their own, Baldwin of Flanders, as emperor."),
    ("V099a", "Western Christians were called Latins — so his realm is known as the Latin Empire."),
    ("V100", "From the wreck, four states would rise — the Latin Empire, and three Greek states in exile: Nicaea, Trebizond, and Epirus."),
    ("V101", "In April twelve oh four, before the city fell, Alexios and David Komnenos seized Trebizond — and founded the first exile state."),
    ("V102", "They were grandsons of an emperor — and their army came from Georgia, sent by Queen Tamar."),
    ("V103", "Alexios proclaimed himself emperor at Trebizond, on the Black Sea."),
    ("V105", "The Byzantines called themselves Romans — and now two emperors claimed that name: Baldwin in the west, Alexios of Trebizond in the east."),
    ("V107", "Three months later, in June twelve oh four, Rouen surrendered too."),
    ("V110", "The English king's lands that had straddled the Channel were broken in two."),
    ("V111", "On the steppe, in twelve oh four, Temujin turned on the Naiman — and destroyed them at Chakirmaut."),
    ("V112", "Temujin commanded some sixty-six thousand men — and the coalition against him, led by the Naiman and joined by his old friend Jamukha, was larger still."),
    ("V115", "In the east, in twelve oh four, Muhammad of Ghor's push north ended at Andkhud, near the Oxus river — where the Ghurid army was destroyed."),
    ("V116", "Two enemies struck together — Khwarezm from the west, and from the east the Qara Khitai, an empire beyond the Oxus."),
    ("V119", "But Muhammad's generals still held northern India — among them Qutb al-Din Aibak, who would one day build a sultanate there."),
    ("V120", "In India, around twelve oh four, a Ghurid general named Bakhtiyar took a kingdom with eighteen horsemen."),
    ("V121", "The kingdom was Bengal, and its king was Lakshmana Sena, of the Sena dynasty."),
    ("V122", "Bakhtiyar was a protégé of Aibak."),
    ("V123", "A chronicle written some fifty-five years later, the Tabaqat-i-Nasiri, says eighteen horsemen rode into Nadia — and took the city."),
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
            rec = {"id_baris": id_baris, "folder": "segmen-05/vo",
                   "berkas": f"{id_baris}.wav", "status": "ok", "speed": SPEED,
                   "gain_db": gain, "durasi_dtk": dur, "sha256": sha256(final),
                   "teks_tts": teks}
            ok_n += 1
        else:
            rec = {"id_baris": id_baris, "folder": "segmen-05/vo",
                   "berkas": f"{id_baris}.wav", "status": "GAGAL", "speed": SPEED}
            fail_n += 1
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(f"{id_baris}: {'OK' if sukses else 'GAGAL'} "
              f"gain={gain} dur={dur}", flush=True)
    print(f"SELESAI: ok {ok_n}, GAGAL {fail_n}, retry-sukses {retry_n}")


if __name__ == "__main__":
    main()
