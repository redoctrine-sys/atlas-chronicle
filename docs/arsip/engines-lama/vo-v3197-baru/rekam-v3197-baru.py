#!/usr/bin/env python3
"""VO Helio 63 baris baru/berubah naskah v3.19.7 vs v3.19.2 (62 baru + ZH1 berubah;
KW9a-c termasuk baris baru). Speed 92, suara avocado_v2:MAI_03, sama set v3192.
Teks verbatim; hanya penanda akhir [..] (tanda revisi) tidak dikirim ke TTS.
Resume-safe lewat .cache/<id>.json. Tidak merakit final."""
import hashlib, json, re, statistics, subprocess, wave
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

BASE = Path.home() / "workspace" / "produksi-1204"
OUT = BASE / "vo-v3197-baru"
TTS = "/opt/hatch/bin/tts"; VOICE = "avocado_v2:MAI_03"; SPEED = 92
WORD = re.compile(r"[^\W_]+(?:['’-][^\W_]+)*")

def parse(name):
    rows, babak, blok = [], None, None
    for line in (BASE / "naskah" / name).read_text(encoding="utf-8").splitlines():
        if line.startswith("## Lampiran"): break
        if line.startswith("## "): babak, blok = line[3:].strip(), None; continue
        if line.startswith("### "): blok = line[4:].strip(); continue
        m = re.match(r"^- \*\*([^*]+)\*\* — (.+)$", line)
        if m and not m.group(1).startswith("["):
            teks = m.group(2).strip()
            while re.search(r"\s*\[[^\]]*\]\s*$", teks):
                teks = re.sub(r"\s*\[[^\]]*\]\s*$", "", teks)
            rows.append({"id": m.group(1), "babak": babak,
                         "blok": blok if blok else "PROLOG", "teks": teks})
    return rows

old = {r["id"]: r["teks"] for r in parse("naskah-1204-v3.19.2-stage.md")}
new = parse("naskah-1204-v3.19.7-stage.md")
assert len(new) == 311 and len({r["id"] for r in new}) == 311
rows = []
for i, r in enumerate(new):
    if r["id"] not in old: r["jenis"] = "baru"
    elif old[r["id"]] != r["teks"]: r["jenis"] = "berubah"; r["teks_lama"] = old[r["id"]]
    else: continue
    r["_idx"] = i; r["kata_kanon"] = len(WORD.findall(r["teks"])); rows.append(r)
assert len(rows) == 63, len(rows)
assert {r["id"] for r in rows if r["jenis"] == "berubah"} == {"ZH1"}
assert {"KW9a", "KW9b", "KW9c"} <= {r["id"] for r in rows}

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""): h.update(c)
    return h.hexdigest()

def peak_dbfs(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af",
                        "volumedetect", "-f", "null", "-"], capture_output=True, text=True)
    for line in r.stderr.splitlines():
        if "max_volume" in line: return float(line.split("max_volume:")[1].split(" dB")[0])

def onset_akhir(path, durasi):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af",
                        "silencedetect=noise=-45dB:d=0.05", "-f", "null", "-"],
                       capture_output=True, text=True)
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    onset = ends[0] if ends and starts and starts[0] < 0.05 else 0.0
    akhir = durasi
    if starts and starts[-1] > onset and (not ends or ends[-1] <= starts[-1]):
        akhir = starts[-1]
    return round(onset, 3), round(akhir, 3)

def tts_one(text, out_raw):
    cmd = [TTS, "speak", "--text-stdin", "--voice", VOICE, "--language", "en",
           "--format", "wav", "--speed", str(SPEED), "--output", str(out_raw)]
    try:
        r = subprocess.run(cmd, input=text.encode(), capture_output=True, timeout=240)
    except subprocess.TimeoutExpired:
        return False
    if r.returncode != 0: return False
    try: return json.loads(r.stdout.decode("utf-8", "replace")).get("ok") is True
    except Exception: return out_raw.exists() and out_raw.stat().st_size > 1000

CACHE = OUT / ".cache"
def rekam(r):
    OUT.mkdir(parents=True, exist_ok=True); CACHE.mkdir(parents=True, exist_ok=True)
    final = OUT / f"{r['id']}.wav"; cache_f = CACHE / f"{r['id']}.json"
    if final.exists() and cache_f.exists():
        rec = json.loads(cache_f.read_text(encoding="utf-8"))
        if rec.get("status") == "ok" and rec.get("sha256") == sha256(final) and rec.get("teks") == r["teks"]:
            rec["_idx"] = r["_idx"]; rec["dari_cache"] = True; return rec
    raw = OUT / f".tmp-{r['id']}.wav"
    for attempt in (1, 2, 3):
        if raw.exists(): raw.unlink()
        if tts_one(r["teks"], raw):
            mx = peak_dbfs(raw)
            if mx is not None:
                gain = round(-1.0 - mx, 2)
                p = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                                    "-i", str(raw), "-af", f"volume={gain}dB",
                                    "-ar", "24000", "-ac", "1", "-sample_fmt", "s16",
                                    str(final)], capture_output=True, text=True)
                if p.returncode == 0:
                    raw.unlink(missing_ok=True)
                    with wave.open(str(final), "rb") as w:
                        assert w.getframerate() == 24000 and w.getnchannels() == 1 and w.getsampwidth() == 2
                        dur = w.getnframes() / w.getframerate()
                    onset, akhir = onset_akhir(final, dur)
                    rec = {"id": r["id"], "jenis": r["jenis"], "babak": r["babak"], "blok": r["blok"],
                           "teks": r["teks"], "file": f"{r['id']}.wav",
                           "durasi_dtk": round(dur, 3), "onset_dtk": onset,
                           "akhir_bicara_dtk": akhir, "speed": SPEED,
                           "kata_kanon": r["kata_kanon"],
                           "laju_naskah_kata_per_dtk": round(r["kata_kanon"] / dur, 3),
                           "percobaan": attempt, "gain_db": gain,
                           "peak_dbfs_sesudah": round(peak_dbfs(final), 2),
                           "sha256": sha256(final), "status": "ok"}
                    if "teks_lama" in r: rec["teks_lama_v3192"] = r["teks_lama"]
                    cache_f.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
                    rec["_idx"] = r["_idx"]; return rec
    raw.unlink(missing_ok=True)
    return {"id": r["id"], "jenis": r["jenis"], "babak": r["babak"], "blok": r["blok"],
            "teks": r["teks"], "file": None, "durasi_dtk": None, "onset_dtk": None,
            "speed": SPEED, "kata_kanon": r["kata_kanon"], "percobaan": 3,
            "sha256": None, "status": "GAGAL", "_idx": r["_idx"]}

hasil = []
with ThreadPoolExecutor(max_workers=3) as ex:
    futs = {ex.submit(rekam, r): r for r in rows}
    for n, f in enumerate(as_completed(futs), 1):
        rec = f.result(); hasil.append(rec)
        print(f"{n}/63 {rec['id']} {rec['status']}", flush=True)
hasil.sort(key=lambda r: r["_idx"])
for r in hasil: r.pop("_idx")

ok = [r for r in hasil if r["status"] == "ok"]
laju = [r["laju_naskah_kata_per_dtk"] for r in ok]
med = statistics.median(laju); mad = statistics.median([abs(x - med) for x in laju]) or 0.01
anomali = []
for r in ok:
    z = 0.6745 * (r["laju_naskah_kata_per_dtk"] - med) / mad
    r["qc_z_laju"] = round(z, 2); alasan = []
    if abs(z) > 3.5 and r["kata_kanon"] >= 5:
        alasan.append(f"laju {r['laju_naskah_kata_per_dtk']} kata/dtk (z={z:.2f}, median {med:.3f})")
    if r["onset_dtk"] > 0.5: alasan.append(f"onset lambat {r['onset_dtk']} dtk")
    if r["durasi_dtk"] - r["akhir_bicara_dtk"] > 1.5:
        alasan.append(f"ekor hening {round(r['durasi_dtk']-r['akhir_bicara_dtk'],3)} dtk")
    if alasan: anomali.append({"id": r["id"], "alasan": alasan, "teks": r["teks"]})

total_kata = sum(r["kata_kanon"] for r in hasil)
total_bicara = round(sum(r["durasi_dtk"] or 0 for r in hasil), 3)
manifest = {
    "tanggal": "2026-12-14",
    "tugas": "VO Helio 63 baris baru/berubah naskah v3.19.7 (62 baru + ZH1 berubah; KW9a-c termasuk) vs set v3.19.2; tanpa rakit final",
    "naskah": "naskah/naskah-1204-v3.19.7-stage.md",
    "basis_banding": "naskah/naskah-1204-v3.19.2-stage.md (251 baris, vo-v3192/)",
    "catatan_status_naskah": "Kepala berkas v3.19.7 menyebut BELUM TERKUNCI, kunci menunggu telinga Skipper/uji Helio; rekaman ini adalah uji Helio itu atas perintah tugas.",
    "suara": "Helio avocado_v2:MAI_03", "bahasa": "en", "speed": SPEED,
    "format": "WAV 24 kHz mono 16-bit, peak -1,0 dBFS (ffmpeg volumedetect + volume)",
    "onset": "ffmpeg silencedetect noise=-45dB:d=0.05; onset_dtk = akhir hening awal",
    "basis_kata": "kata_kanon tokenizer produksi-vo [^\\W_]+(?:['’-][^\\W_]+)*; laju_naskah = kata_kanon/durasi berkas",
    "catatan_teks": "Teks verbatim; hanya penanda akhir [Paket A/B ..; v3.19.5] dsb (tanda revisi) tidak dikirim ke TTS.",
    "baris_hilang_dari_v3192": ["T3 (diganti PA03a-c)", "KW9 (dipecah KW9a-c)"],
    "agregat": {"jumlah_baris": len(hasil), "sukses": len(ok),
                "gagal": [r["id"] for r in hasil if r["status"] != "ok"],
                "kata_kanon": total_kata, "durasi_bicara_dtk": total_bicara,
                "laju_naskah_kata_per_dtk": round(total_kata / total_bicara, 3) if total_bicara else None,
                "kata_per_menit_bicara": round(total_kata / total_bicara * 60, 1) if total_bicara else None,
                "median_laju_per_baris": round(med, 3)},
    "baris_bermasalah_qc": anomali,
    "baris": hasil,
}
(OUT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
print("SELESAI sukses", len(ok), "gagal", manifest["agregat"]["gagal"],
      "total_bicara", total_bicara, "laju", manifest["agregat"]["laju_naskah_kata_per_dtk"],
      "anomali", [a["id"] for a in anomali])
