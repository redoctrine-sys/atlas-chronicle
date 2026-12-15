#!/usr/bin/env python3
"""Rekam baris pengumum fase pilot 1204 (PRE FALL / THE FALL / POST FALL).

Keputusan terkunci: tirai fase TANPA VO; sesudah tirai selesai narator
mengumumkan fase, lalu jeda dramatis, lalu baris VO berikutnya.
Prolog tidak perlu pengumum (pembuka V001-V003).
Suara Helio avocado_v2:MAI_03, speed 92, peak -1,0 dBFS,
WAV 24 kHz mono 16-bit. Pola = segmen-04/vo/rekam-v082.py
(TTS CLI -> normalisasi peak). Retry 1x bila TTS gagal.
Juga membangun sampel dengar gabungan (jeda hening 1,5 dtk antar-baris)
dan mengukur durasi + onset + akhir bicara tiap baris (silencedetect -45 dB).
"""
import hashlib, json, re, subprocess, wave
from pathlib import Path

BASE = Path.home() / "workspace" / "produksi-1204" / "vo-pengumum-fase"
TTS = "/opt/hatch/bin/tts"
VOICE = "avocado_v2:MAI_03"
SPEED = 92
TARGET_PEAK_DBFS = -1.0
JEDA_SAMPEL_DTK = 1.5

BARIS = [
    ("PRE-FALL", "Before the fall, the old world still held its breath."),
    ("THE-FALL", "Now the fall itself — and Constantinople would not stand."),
    ("POST-FALL", "After the fall, victory itself began to exact its price."),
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
                        "-i", str(raw), "-af", f"volume={gain}dB",
                        "-ar", "24000", "-ac", "1", "-sample_fmt", "s16",
                        str(final)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        return None
    with wave.open(str(final), "rb") as w:
        assert w.getframerate() == 24000 and w.getnchannels() == 1 \
            and w.getsampwidth() == 2, f"format bukan 24kHz mono 16-bit: {final}"
        dur = w.getnframes() / w.getframerate()
    return gain, round(dur, 3)


def ukur_onset_akhir(path, dur):
    """Onset = akhir hening pertama; akhir bicara = awal hening terakhir
    yang berlanjut sampai ujung berkas (silencedetect -45 dB, d=0.05)."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af",
                        "silencedetect=noise=-45dB:d=0.05", "-f", "null", "-"],
                       capture_output=True, text=True)
    mulai = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    akhir = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    onset = 0.0
    if mulai and mulai[0] < 0.05 and akhir:
        onset = akhir[0]
    akhir_bicara = dur
    if mulai and mulai[-1] > onset and dur - mulai[-1] < 1.0:
        akhir_bicara = mulai[-1]
    return round(onset, 3), round(akhir_bicara, 3)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    hasil = []
    for nama, teks in BARIS:
        final = BASE / f"{nama}.wav"
        raw = BASE / f".tmp-{nama}.wav"
        sukses = False
        gain = dur = None
        percobaan = 0
        for attempt in (1, 2):
            percobaan = attempt
            if raw.exists():
                raw.unlink()
            if tts_one(teks, raw):
                res = normalisasi(raw, final)
                if res is not None:
                    gain, dur = res
                    sukses = True
                    break
            print(f"{nama}: percobaan {attempt} gagal, "
                  f"{'coba lagi' if attempt == 1 else 'MENYERAH'}", flush=True)
        if raw.exists():
            raw.unlink()
        if not sukses:
            print(f"{nama}: GAGAL", flush=True)
            return 1
        onset, akhir_bicara = ukur_onset_akhir(final, dur)
        rec = {"berkas": f"{nama}.wav", "teks": teks, "status": "ok",
               "percobaan": percobaan, "speed": SPEED, "gain_db": gain,
               "durasi_dtk": dur, "onset_dtk": onset,
               "akhir_bicara_dtk": akhir_bicara,
               "peak_dbfs": peak_dbfs(final), "sha256": sha256(final)}
        hasil.append(rec)
        print(f"{nama}: OK gain={gain} dur={dur} onset={onset} "
              f"akhir_bicara={akhir_bicara} peak={rec['peak_dbfs']} "
              f"sha={rec['sha256'][:8]}", flush=True)

    # Sampel dengar gabungan: ketiga baris berurutan, jeda hening jelas.
    sampel = BASE / "sampel-dengar-pengumum-fase.wav"
    masukan, filter_ = [], []
    for i, (nama, _) in enumerate(BARIS):
        masukan += ["-i", str(BASE / f"{nama}.wav")]
        filter_.append(f"[{i}:a]")
    # sisipkan hening antar-baris lewat concat dengan sumber anullsrc
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
    for nama, _ in BARIS:
        cmd += ["-i", str(BASE / f"{nama}.wav")]
    cmd += ["-f", "lavfi", "-t", str(JEDA_SAMPEL_DTK),
            "-i", "anullsrc=r=24000:cl=mono"]
    fc = ("[0:a][3:a][1:a][3:a][2:a]concat=n=5:v=0:a=1[out]")
    cmd += ["-filter_complex", fc, "-map", "[out]",
            "-ar", "24000", "-ac", "1", "-sample_fmt", "s16", str(sampel)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print("sampel dengar GAGAL:", r.stderr[-500:], flush=True)
        return 1
    with wave.open(str(sampel), "rb") as w:
        assert w.getframerate() == 24000 and w.getnchannels() == 1 \
            and w.getsampwidth() == 2
        dur_sampel = round(w.getnframes() / w.getframerate(), 3)
    print(f"sampel: OK dur={dur_sampel} jeda_antar={JEDA_SAMPEL_DTK} "
          f"peak={peak_dbfs(sampel)} sha={sha256(sampel)[:8]}", flush=True)

    with open(BASE / "rekam-pengumum-fase.log", "a", encoding="utf-8") as f:
        for rec in hasil:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        f.write(json.dumps({"berkas": sampel.name, "status": "ok",
                            "durasi_dtk": dur_sampel,
                            "jeda_antar_dtk": JEDA_SAMPEL_DTK,
                            "sha256": sha256(sampel)},
                           ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
