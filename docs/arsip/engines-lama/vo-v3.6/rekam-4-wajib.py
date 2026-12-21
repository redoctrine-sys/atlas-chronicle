#!/usr/bin/env python3
"""Rekam 4 baris wajib v3.6 (V053, V065, V115, V186) — teks pengganti persis
jawaban-opus-review-ulang-v36-20261212.md §4. Izin Skipper 2026-12-12 19:04
("Boleh 1-3"). Helio avocado_v2:MAI_03 speed 92, peak -1,0 dBFS, 24kHz mono.
Pola = rekam-v36.py. V186.wav lama (teks salah "Song chose war" 1206)
disimpan sebagai V186-lama-salah.wav sebelum ditimpa."""
import hashlib, json, re, shutil, subprocess, wave
from pathlib import Path

BASE = Path.home() / "workspace" / "produksi-1204" / "vo-v3.6"
PROD = BASE.parent
TTS = "/opt/hatch/bin/tts"; VOICE = "avocado_v2:MAI_03"; SPEED = 92
TARGET_PEAK_DBFS = -1.0; JEDA_SAMPEL = 1.5; JEDA_KONTEKS = 0.64

BARIS = [
    ("V053", "While kings fought over France, the crusade's original target lay untouched by it: the Egypt of al-Adil. There, back in 1202, in Fustat, lived Moses Maimonides — scholar and physician.", "V052", "V054", "S3"),
    ("V065", "While Europe gained new numbers, the east was about to lose an empire. In 1203, the empire of the Ghurids began to break.", "V060", "V066", "S3"),
    ("V115", "Not every conqueror was rising. Far to the south-west, that same year, 1204, the Ghurid sultan Muhammad had pushed north to Andkhud, near the Oxus river — and there, his army was destroyed.", "V114", "V116", "S5"),
    ("V186", "Far to the east, China was divided. The Jin had taken the north in 1127, and left the Song the south. In the spring of 1204 — the same season Constantinople fell — the Song court resolved on war. Now, in 1206, the war came.", "V179", "V186a", "S7"),
]

def tts_one(text, out):
    try:
        r = subprocess.run([TTS, "speak", "--text-stdin", "--voice", VOICE,
                            "--language", "en", "--format", "wav", "--speed",
                            str(SPEED), "--output", str(out)],
                           input=text.encode(), capture_output=True, timeout=180)
    except subprocess.TimeoutExpired:
        return False
    if r.returncode != 0:
        return False
    try:
        return json.loads(r.stdout.decode("utf-8", "replace")).get("ok") is True
    except Exception:
        return out.exists() and out.stat().st_size > 1000

def peak_dbfs(p):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(p), "-af",
                        "volumedetect", "-f", "null", "-"],
                       capture_output=True, text=True)
    for line in r.stderr.splitlines():
        if "max_volume" in line:
            return float(line.split("max_volume:")[1].split(" dB")[0])
    return None

def normalisasi(raw, final):
    mx = peak_dbfs(raw)
    if mx is None: return None
    gain = round(TARGET_PEAK_DBFS - mx, 2)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                        "-i", str(raw), "-af", f"volume={gain}dB", "-ar",
                        "24000", "-ac", "1", "-sample_fmt", "s16", str(final)],
                       capture_output=True, text=True)
    if r.returncode != 0: return None
    with wave.open(str(final), "rb") as w:
        assert w.getframerate() == 24000 and w.getnchannels() == 1
        dur = round(w.getnframes() / w.getframerate(), 3)
    return gain, dur

def onset_akhir(p, dur):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(p), "-af",
                        "silencedetect=noise=-45dB:d=0.05", "-f", "null", "-"],
                       capture_output=True, text=True)
    mulai = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    akhir = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    onset = akhir[0] if (mulai and mulai[0] < 0.05 and akhir) else 0.0
    ak = mulai[-1] if (mulai and mulai[-1] > onset and dur - mulai[-1] < 1.0) else dur
    return round(onset, 3), round(ak, 3)

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""): h.update(c)
    return h.hexdigest()

def durasi(p):
    with wave.open(str(p), "rb") as w:
        return round(w.getnframes() / w.getframerate(), 3)

def cari_vo(vid):
    for cand in [BASE / f"{vid}.wav", PROD / "vo-jembatan" / f"{vid}.wav",
                 PROD / "vo-v3.5" / f"{vid}.wav"]:
        if cand.exists(): return cand
    for pat in (f"segmen-*/vo-v36/{vid}.wav", f"segmen-*/vo/{vid}.wav",
                f"segmen-*/vo-v35/{vid}.wav"):
        for cand in sorted(PROD.glob(pat)): return cand
    return None

def concat(files, jeda, out):
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
    for b in files: cmd += ["-i", str(b)]
    cmd += ["-f", "lavfi", "-t", str(jeda), "-i", "anullsrc=r=24000:cl=mono"]
    n = len(files); parts = []
    for i in range(n):
        parts.append(f"[{i}:a]")
        if i < n - 1: parts.append(f"[{n}:a]")
    cmd += ["-filter_complex", "".join(parts) + f"concat=n={len(parts)}:v=0:a=1[out]",
            "-map", "[out]", "-ar", "24000", "-ac", "1", "-sample_fmt", "s16", str(out)]
    return subprocess.run(cmd, capture_output=True).returncode == 0

def main():
    lama = BASE / "V186.wav"; cad = BASE / "V186-lama-salah.wav"
    if lama.exists() and not cad.exists():
        shutil.copy2(lama, cad); print("cadangan V186 lama disimpan", flush=True)
    hasil = []
    for nama, teks, pre, post, seg in BARIS:
        final, raw = BASE / f"{nama}.wav", BASE / f".tmp-{nama}.wav"
        ok = False
        for attempt in (1, 2):
            if raw.exists(): raw.unlink()
            if tts_one(teks, raw):
                res = normalisasi(raw, final)
                if res: gain, dur = res; ok = True; break
            print(f"{nama} percobaan {attempt} gagal", flush=True)
        if raw.exists(): raw.unlink()
        if not ok: print(f"{nama} GAGAL"); return 1
        onset, ak = onset_akhir(final, dur)
        rec = {"berkas": f"{nama}.wav", "teks": teks, "sebelum": pre,
               "sesudah": post, "segmen": seg, "status": "ok",
               "percobaan": attempt, "speed": SPEED, "gain_db": gain,
               "durasi_dtk": dur, "onset_dtk": onset, "akhir_bicara_dtk": ak,
               "peak_dbfs": peak_dbfs(final), "sha256": sha(final)}
        hasil.append(rec)
        print(f"{nama}: OK dur={dur} onset={onset} akhir={ak} peak={rec['peak_dbfs']} sha={rec['sha256'][:8]}", flush=True)

    sampel = BASE / "sampel-dengar-4-wajib.wav"
    assert concat([BASE / f"{n}.wav" for n, *_ in BARIS], JEDA_SAMPEL, sampel)
    print(f"sampel: dur={durasi(sampel)} sha={sha(sampel)[:8]}", flush=True)

    kdir = BASE / "konteks"; kdir.mkdir(exist_ok=True); konteks = []
    for nama, teks, pre_id, post_id, seg in BARIS:
        pre, post = cari_vo(pre_id), cari_vo(post_id)
        out = kdir / f"{nama}-konteks.wav"
        ok = concat([p for p in [pre, BASE / f"{nama}.wav", post] if p],
                    JEDA_KONTEKS, out)
        konteks.append({"id": nama, "sebelum": pre_id,
                        "berkas_sebelum": str(pre.relative_to(PROD)) if pre else None,
                        "sesudah": post_id,
                        "berkas_sesudah": str(post.relative_to(PROD)) if post else None,
                        "konteks": f"konteks/{out.name}" if ok else None,
                        "durasi_konteks_dtk": durasi(out) if ok else None})
        print(f"konteks {nama}: {pre_id} -> {nama} -> {post_id} dur={konteks[-1]['durasi_konteks_dtk']}", flush=True)
    # segarkan konteks V054 (baris sebelum kini V053 baru)
    pre, post = BASE / "V053.wav", cari_vo("V055")
    out = kdir / "V054-konteks.wav"
    if concat([pre, BASE / "V054.wav", post], JEDA_KONTEKS, out):
        print(f"konteks V054 disegarkan dur={durasi(out)}", flush=True)

    total = round(sum(r["durasi_dtk"] for r in hasil), 3)
    manifest = {"sumber_teks": "jawaban-opus-review-ulang-v36-20261212.md §4",
                "izin": "Skipper 2026-12-12 19:04", "suara": "Helio avocado_v2:MAI_03",
                "speed": SPEED, "peak_dbfs": TARGET_PEAK_DBFS,
                "format": "WAV 24kHz mono 16-bit", "baris": hasil,
                "konteks": konteks,
                "sampel": {"berkas": sampel.name, "durasi_dtk": durasi(sampel),
                           "jeda_antar_dtk": JEDA_SAMPEL, "sha256": sha(sampel)},
                "total_durasi_dtk": total}
    (BASE / "manifest-4-wajib.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    with open(BASE / "baris-4-wajib.md", "w") as f:
        f.write("# 4 baris wajib v3.6 (rekam 2026-12-12, izin Skipper 19:04)\n\n"
                "Teks persis `jawaban-opus-review-ulang-v36-20261212.md` §4. "
                "Helio speed 92, peak −1,0 dBFS, 24 kHz mono. "
                f"Total {total} dtk. Sampel: `sampel-dengar-4-wajib.wav` "
                f"({durasi(sampel)} dtk). Konteks: `konteks/<ID>-konteks.wav`. "
                "V186 lama (teks salah) disimpan `V186-lama-salah.wav`.\n\n"
                "| ID | Segmen | Durasi | Onset | Akhir | Teks |\n|---|---|---|---|---|---|\n")
        for r in hasil:
            f.write(f"| {r['berkas'][:-4]} | {r['segmen']} | {r['durasi_dtk']} | {r['onset_dtk']} | {r['akhir_bicara_dtk']} | {r['teks']} |\n")
    print("total", total, flush=True)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
