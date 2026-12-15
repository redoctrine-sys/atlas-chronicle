#!/usr/bin/env python3
"""Rekam 10 baris jembatan transisi pilot 1204 (audit + vonis Opus
2026-12-12; Skipper setuju 14:48). Klausa kontras ditempel di awal baris
pembuka yang sudah ada -> berkas ini MENGGANTIKAN baris VO lama dengan ID
sama saat plan/perakitan diperbarui. Naskah v3.5 tidak diubah.
Helio avocado_v2:MAI_03 speed 92, peak -1,0 dBFS, WAV 24kHz mono 16-bit.
Pola = vo-pengumum-fase/rekam-pengumum-fase.py. Retry 1x bila TTS gagal.
Sampel dengar gabungan jeda hening 1,5 dtk antar-baris."""
import hashlib, json, re, subprocess, wave
from pathlib import Path

BASE = Path.home() / "workspace" / "produksi-1204" / "vo-jembatan"
TTS = "/opt/hatch/bin/tts"
VOICE = "avocado_v2:MAI_03"
SPEED = 92
TARGET_PEAK_DBFS = -1.0
JEDA_SAMPEL_DTK = 1.5

# (id, teks penuh pengganti, sesudah, sebelum, segmen)
BARIS = [
    ("V024", "Why did the crusade never reach it? Go back to its beginning. In November 1199, at a tournament at Écry, in France, two great lords had taken the cross — and the crusade's army began to gather.", "V023", "V025", "S1"),
    ("V045", "No king led this crusade. The kings of the west were busy with each other. Step back to 1199: in France, Richard of England was dying at Châlus.", "V044", "V045a", "S2"),
    ("V057", "In the west, another book was about to conquer Europe — without an army. In 1202, Leonardo of Pisa wrote a book that would change how Europe counted.", "V056a", "V058", "S3"),
    ("V061", "That same year, the Holy Land itself shook. On the twentieth of May, 1202, a great earthquake struck Syria.", "V060", "V062", "S3"),
    ("V073", "One name had left the map. Another was about to claim it. On the steppe of Mongolia, in the autumn of 1203, Temujin destroyed the Kereit, one of its great tribal confederations.", "V072", "V074", "S4"),
    ("V076", "Europe had a conqueror of its own. In France, in 1203, Philip was winning the war for Normandy — one siege at a time.", "V075", "V077", "S4"),
    ("V106", "While the crusaders divided one empire, Philip of France was dismantling another. Château Gaillard had fallen in March.", "V100", "V107", "S5"),
    ("V111", "And who was coming next? On the steppe, in 1204, Temujin turned on the Naiman — and destroyed them at Chakirmaut.", "V110", "V112", "S5"),
    ("V174", "The same year that made a khan killed a sultan. In India, on the fifteenth of March, 1206, the Ghurid sultan Muhammad was murdered at Damyak, on the Indus.", "V173", "V175", "S7"),
    ("V223", "Constantinople had its emperor back. But the age belonged to another empire. By the end of the thirteenth century, the empire Temujin founded had grown beyond anything he saw.", "V222", "V224", "S8"),
]

def tts_one(text, out_raw):
    cmd = [TTS, "speak", "--text-stdin", "--voice", VOICE, "--language", "en",
           "--format", "wav", "--speed", str(SPEED), "--output", str(out_raw)]
    try:
        r = subprocess.run(cmd, input=text.encode("utf-8"), capture_output=True, timeout=180)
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
                        "volumedetect", "-f", "null", "-"], capture_output=True, text=True)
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
                        "-ar", "24000", "-ac", "1", "-sample_fmt", "s16", str(final)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        return None
    with wave.open(str(final), "rb") as w:
        assert w.getframerate() == 24000 and w.getnchannels() == 1 and w.getsampwidth() == 2
        dur = w.getnframes() / w.getframerate()
    return gain, round(dur, 3)

def ukur_onset_akhir(path, dur):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af",
                        "silencedetect=noise=-45dB:d=0.05", "-f", "null", "-"],
                       capture_output=True, text=True)
    mulai = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    akhir = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    onset = akhir[0] if (mulai and mulai[0] < 0.05 and akhir) else 0.0
    akhir_bicara = mulai[-1] if (mulai and mulai[-1] > onset and dur - mulai[-1] < 1.0) else dur
    return round(onset, 3), round(akhir_bicara, 3)

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def main():
    hasil = []
    for nama, teks, sesudah, sebelum, segmen in BARIS:
        final = BASE / f"{nama}.wav"
        raw = BASE / f".tmp-{nama}.wav"
        sukses = False; gain = dur = None; percobaan = 0
        for attempt in (1, 2):
            percobaan = attempt
            if raw.exists(): raw.unlink()
            if tts_one(teks, raw):
                res = normalisasi(raw, final)
                if res is not None:
                    gain, dur = res; sukses = True; break
            print(f"{nama}: percobaan {attempt} gagal", flush=True)
        if raw.exists(): raw.unlink()
        if not sukses:
            print(f"{nama}: GAGAL", flush=True); return 1
        onset, akhir_bicara = ukur_onset_akhir(final, dur)
        rec = {"berkas": f"{nama}.wav", "teks": teks, "sesudah": sesudah,
               "sebelum": sebelum, "segmen": segmen, "status": "ok",
               "percobaan": percobaan, "speed": SPEED, "gain_db": gain,
               "durasi_dtk": dur, "onset_dtk": onset,
               "akhir_bicara_dtk": akhir_bicara,
               "peak_dbfs": peak_dbfs(final), "sha256": sha256(final)}
        hasil.append(rec)
        print(f"{nama}: OK dur={dur} onset={onset} akhir={akhir_bicara} peak={rec['peak_dbfs']} sha={rec['sha256'][:8]}", flush=True)

    sampel = BASE / "sampel-dengar-jembatan.wav"
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
    for nama, *_ in BARIS:
        cmd += ["-i", str(BASE / f"{nama}.wav")]
    cmd += ["-f", "lavfi", "-t", str(JEDA_SAMPEL_DTK), "-i", "anullsrc=r=24000:cl=mono"]
    n = len(BARIS)
    parts = []
    for i in range(n):
        parts.append(f"[{i}:a]")
        if i < n - 1: parts.append(f"[{n}:a]")
    fc = "".join(parts) + f"concat=n={len(parts)}:v=0:a=1[out]"
    cmd += ["-filter_complex", fc, "-map", "[out]", "-ar", "24000", "-ac", "1",
            "-sample_fmt", "s16", str(sampel)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print("sampel GAGAL:", r.stderr[-500:], flush=True); return 1
    with wave.open(str(sampel), "rb") as w:
        dur_sampel = round(w.getnframes() / w.getframerate(), 3)
    print(f"sampel: OK dur={dur_sampel} peak={peak_dbfs(sampel)} sha={sha256(sampel)[:8]}", flush=True)

    with open(BASE / "rekam-jembatan.log", "a", encoding="utf-8") as f:
        for rec in hasil:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        f.write(json.dumps({"berkas": sampel.name, "status": "ok",
                            "durasi_dtk": dur_sampel,
                            "jeda_antar_dtk": JEDA_SAMPEL_DTK,
                            "sha256": sha256(sampel)}, ensure_ascii=False) + "\n")
    # dokumen penempatan
    total = round(sum(r["durasi_dtk"] for r in hasil), 3)
    md = ["# Baris jembatan transisi pilot 1204 (rekam 2026-12-12)",
          "",
          "Klausa kontras Opus ditempel di awal baris pembuka lama; berkas di folder ini",
          "**menggantikan** baris VO lama ber-ID sama saat plan/perakitan diperbarui.",
          "Naskah v3.5 tidak diubah. Helio speed 92, peak −1,0 dBFS, 24 kHz mono.",
          "V082 keluar dari daftar, V106 masuk (vonis Opus). Cek fakta V045: perang salib",
          "keempat dipimpin bangsawan (Boniface, Baldwin, Dandolo), bukan raja — klaim aman.",
          "",
          f"Total durasi 10 baris: {total} dtk. Sampel dengar: `sampel-dengar-jembatan.wav`",
          f"({dur_sampel} dtk, jeda sisipan {JEDA_SAMPEL_DTK} dtk antar-baris).",
          "",
          "| ID | Segmen | Sesudah | Sebelum | Durasi (dtk) | Onset | Akhir bicara | Teks |",
          "|---|---|---|---|---|---|---|---|"]
    for r in hasil:
        md.append(f"| {r['berkas'][:-4]} | {r['segmen']} | {r['sesudah']} | {r['sebelum']} | {r['durasi_dtk']} | {r['onset_dtk']} | {r['akhir_bicara_dtk']} | {r['teks']} |")
    (BASE / "baris-jembatan.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("dokumen: baris-jembatan.md total", total, flush=True)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
