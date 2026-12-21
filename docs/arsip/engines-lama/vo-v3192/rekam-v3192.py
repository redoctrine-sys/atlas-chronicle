#!/usr/bin/env python3
"""VO Helio semua 251 baris naskah terkunci v3.19.2 (tugas B pipeline tahap2, 2026-12-13).
Speed 92 semua baris: shot-plan-v3192 hanya menyebut 'turun 88 hanya ±12 pukulan'
tanpa daftar ID baris pukulan, jadi tidak ada baris 88 terdaftar.
Teks tidak diubah; hanya penanda akhir [v3.19.1]/[v3.19.2] (tanda revisi, bukan VO)
yang tidak dikirim ke TTS. Resume-safe lewat .cache/<id>.json.
"""
import hashlib, json, re, statistics, subprocess, wave
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

BASE = Path.home() / "workspace" / "produksi-1204"
OUT = BASE / "vo-v3192"
NASKAH = BASE / "naskah/naskah-1204-v3.19.2-stage.md"
TTS = "/opt/hatch/bin/tts"; VOICE = "avocado_v2:MAI_03"; SPEED = 92
WORD = re.compile(r"[^\W_]+(?:['’-][^\W_]+)*")

BABAK_SLUG = [
    ("PROLOG", "00-prolog"),
    ("BABAK I", "01-babak-i-1198-1203"),
    ("BABAK II", "02-babak-ii-1204-1206"),
    ("BABAK III", "03-babak-iii-1207-1211"),
    ("BABAK IV", "04-babak-iv-1212-1215"),
]

def slug_babak(babak):
    for pref, slug in BABAK_SLUG:
        if babak.startswith(pref + " ") or babak == pref:
            return slug
    raise ValueError(babak)

# ---------- parse naskah ----------
rows, babak, blok = [], None, None
for line in NASKAH.read_text(encoding="utf-8").splitlines():
    if line.startswith("## Lampiran"):
        break
    if line.startswith("## "):
        babak, blok = line[3:].strip(), None
        continue
    if line.startswith("### "):
        blok = line[4:].strip()
        continue
    m = re.match(r"^- \*\*([^*]+)\*\* — (.+)$", line)
    if m and not m.group(1).startswith("["):
        teks = re.sub(r"\s*\[v3\.19\.\d\]\s*$", "", m.group(2).strip())
        rows.append({"id": m.group(1), "babak": babak,
                     "blok": blok if blok else "PROLOG", "teks": teks})
assert len(rows) == 251, len(rows)
assert len({r["id"] for r in rows}) == 251
for i, r in enumerate(rows):
    r["_idx"] = i
    r["slug"] = slug_babak(r["babak"])
    r["kata_kanon"] = len(WORD.findall(r["teks"]))

# ---------- alat ----------
def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

def peak_dbfs(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af",
                        "volumedetect", "-f", "null", "-"],
                       capture_output=True, text=True)
    for line in r.stderr.splitlines():
        if "max_volume" in line:
            return float(line.split("max_volume:")[1].split(" dB")[0])
    return None

def onset_akhir(path, durasi):
    """silencedetect -45 dB d=0,05 (produksi-vo §12). onset = akhir hening awal."""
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

def tts_one(text, out_raw, speed):
    cmd = [TTS, "speak", "--text-stdin", "--voice", VOICE, "--language", "en",
           "--format", "wav", "--speed", str(speed), "--output", str(out_raw)]
    try:
        r = subprocess.run(cmd, input=text.encode(), capture_output=True, timeout=240)
    except subprocess.TimeoutExpired:
        return False
    if r.returncode != 0:
        return False
    try:
        return json.loads(r.stdout.decode("utf-8", "replace")).get("ok") is True
    except Exception:
        return out_raw.exists() and out_raw.stat().st_size > 1000

CACHE = OUT / ".cache"

def rekam(r):
    folder = OUT / r["slug"]; folder.mkdir(parents=True, exist_ok=True)
    CACHE.mkdir(parents=True, exist_ok=True)
    final = folder / f"{r['id']}.wav"
    cache_f = CACHE / f"{r['id']}.json"
    if final.exists() and cache_f.exists():
        rec = json.loads(cache_f.read_text(encoding="utf-8"))
        if rec.get("status") == "ok" and rec.get("sha256") == sha256(final) \
           and rec.get("teks") == r["teks"]:
            rec["_idx"] = r["_idx"]
            return rec
    raw = folder / f".tmp-{r['id']}.wav"
    for attempt in (1, 2, 3):
        if raw.exists():
            raw.unlink()
        if tts_one(r["teks"], raw, SPEED):
            mx = peak_dbfs(raw)
            if mx is not None:
                gain = round(-1.0 - mx, 2)
                p = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                                    "-i", str(raw), "-af", f"volume={gain}dB",
                                    "-ar", "24000", "-ac", "1", "-sample_fmt", "s16",
                                    str(final)], capture_output=True, text=True)
                if p.returncode == 0:
                    if raw.exists():
                        raw.unlink()
                    with wave.open(str(final), "rb") as w:
                        assert w.getframerate() == 24000 and w.getnchannels() == 1 \
                            and w.getsampwidth() == 2
                        dur = w.getnframes() / w.getframerate()
                    onset, akhir = onset_akhir(final, dur)
                    rec = {"id": r["id"], "babak": r["babak"], "blok": r["blok"],
                           "teks": r["teks"], "file": f"{r['slug']}/{r['id']}.wav",
                           "durasi_dtk": round(dur, 3), "onset_dtk": onset,
                           "akhir_bicara_dtk": akhir, "speed": SPEED,
                           "kata_kanon": r["kata_kanon"],
                           "laju_naskah_kata_per_dtk": round(r["kata_kanon"] / dur, 3),
                           "percobaan": attempt, "gain_db": gain,
                           "peak_dbfs_sesudah": round(peak_dbfs(final), 2),
                           "sha256": sha256(final), "status": "ok"}
                    cache_f.write_text(json.dumps(rec, ensure_ascii=False, indent=1),
                                       encoding="utf-8")
                    rec["_idx"] = r["_idx"]
                    return rec
    if raw.exists():
        raw.unlink()
    return {"id": r["id"], "babak": r["babak"], "blok": r["blok"], "teks": r["teks"],
            "file": None, "durasi_dtk": None, "onset_dtk": None, "speed": SPEED,
            "kata_kanon": r["kata_kanon"], "percobaan": 3, "sha256": None,
            "status": "GAGAL", "_idx": r["_idx"]}

hasil = []
with ThreadPoolExecutor(max_workers=3) as ex:
    futs = {ex.submit(rekam, r): r for r in rows}
    for n, f in enumerate(as_completed(futs), 1):
        rec = f.result(); hasil.append(rec)
        if n % 25 == 0 or rec["status"] != "ok":
            print(f"{n}/251 {rec['id']} {rec['status']}", flush=True)
hasil.sort(key=lambda r: r["_idx"])
for r in hasil:
    r.pop("_idx")

# ---------- gabungan per babak ----------
# Aturan jeda: 0,6 dtk antarbaris dalam blok sama; 1,2 dtk antarblok.
# Penanda [NAPAS]/[TIRAI]/[ADEGAN BESAR] tidak disisipkan (jeda visual tahap rakitan).
agregat = {}
for pref, slug in BABAK_SLUG:
    recs = [r for r in hasil if r["file"] and r["file"].startswith(slug + "/")]
    semua = [r for r in hasil if slug_babak(r["babak"]) == slug]
    jeda = [1.2 if a["blok"] != b["blok"] else 0.6
            for a, b in zip(semua, semua[1:])]
    gab_wav, gab_mp3 = OUT / f"{slug}.wav", OUT / f"{slug}.mp3"
    dur_gab = None
    if len(recs) == len(semua):
        # concat via daftar file + hening lavfi, dibatasi potongan agar argumen aman:
        # 83 baris babak II -> 165 input, masih aman untuk ffmpeg.
        cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
        for r in semua:
            cmd += ["-i", str(OUT / r["file"])]
        for j in jeda:
            cmd += ["-f", "lavfi", "-t", str(j), "-i", "anullsrc=r=24000:cl=mono"]
        n = len(semua); parts = []
        for i in range(n):
            parts.append(f"[{i}:a]")
            if i < n - 1:
                parts.append(f"[{n+i}:a]")
        cmd += ["-filter_complex",
                "".join(parts) + f"concat=n={2*n-1}:v=0:a=1[out]",
                "-map", "[out]", "-ar", "24000", "-ac", "1",
                "-sample_fmt", "s16", str(gab_wav)]
        p = subprocess.run(cmd, capture_output=True, text=True)
        assert p.returncode == 0, p.stderr[-800:]
        p = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                            "-i", str(gab_wav), "-codec:a", "libmp3lame",
                            "-b:a", "96k", str(gab_mp3)],
                           capture_output=True, text=True)
        assert p.returncode == 0, p.stderr[-800:]
        with wave.open(str(gab_wav), "rb") as w:
            dur_gab = round(w.getnframes() / w.getframerate(), 3)
    kata = sum(r["kata_kanon"] for r in semua)
    bicara = round(sum(r["durasi_dtk"] or 0 for r in semua), 3)
    nama = semua[0]["babak"]
    agregat[nama] = {
        "slug": slug, "jumlah_baris": len(semua),
        "sukses": sum(1 for r in semua if r["status"] == "ok"),
        "gagal": [r["id"] for r in semua if r["status"] != "ok"],
        "kata_kanon": kata, "durasi_bicara_dtk": bicara,
        "jeda_total_dtk": round(sum(jeda), 3),
        "durasi_gabungan_dtk": dur_gab,
        "laju_naskah_kata_per_dtk": round(kata / bicara, 3) if bicara else None,
        "kata_per_menit_bicara": round(kata / bicara * 60, 1) if bicara else None,
        "berkas_gabungan_wav": f"{slug}.wav",
        "berkas_gabungan_mp3": f"{slug}.mp3",
        "sha256_gabungan_wav": sha256(gab_wav) if dur_gab else None,
    }
    print(nama, agregat[nama], flush=True)

# ---------- QC anomali durasi (tanpa whisper: tidak tersedia di VM) ----------
ok = [r for r in hasil if r["status"] == "ok"]
laju = [r["laju_naskah_kata_per_dtk"] for r in ok]
med = statistics.median(laju)
mad = statistics.median([abs(x - med) for x in laju]) or 0.01
anomali = []
for r in ok:
    z = 0.6745 * (r["laju_naskah_kata_per_dtk"] - med) / mad
    r["qc_z_laju"] = round(z, 2)
    # baris sangat pendek wajar menyimpang; tandai hanya |z|>3,5 dan kata>=5,
    # atau onset >0,5 dtk / ekor hening >1,5 dtk
    alasan = []
    if abs(z) > 3.5 and r["kata_kanon"] >= 5:
        alasan.append(f"laju {r['laju_naskah_kata_per_dtk']} kata/dtk (z={z:.2f}, median {med:.3f})")
    if r["onset_dtk"] > 0.5:
        alasan.append(f"onset lambat {r['onset_dtk']} dtk")
    if r["durasi_dtk"] - r["akhir_bicara_dtk"] > 1.5:
        alasan.append(f"ekor hening {round(r['durasi_dtk']-r['akhir_bicara_dtk'],3)} dtk")
    if alasan:
        anomali.append({"id": r["id"], "babak": r["babak"], "blok": r["blok"],
                        "alasan": alasan, "teks": r["teks"]})

total_kata = sum(r["kata_kanon"] for r in hasil)
total_bicara = round(sum(r["durasi_dtk"] or 0 for r in hasil), 3)
manifest = {
    "tanggal": "2026-12-13",
    "tugas": "B pipeline pilot 1204 tahap2: VO Helio semua 251 baris naskah terkunci v3.19.2",
    "naskah": "naskah/naskah-1204-v3.19.2-stage.md",
    "suara": "Helio avocado_v2:MAI_03", "bahasa": "en",
    "format": "WAV 24 kHz mono 16-bit, peak -1,0 dBFS (ffmpeg volumedetect + volume)",
    "speed": SPEED,
    "catatan_speed_88": "shot-plan-v3192-20261213.md hanya menyebut 'turun 88 hanya ±12 pukulan' "
                        "tanpa daftar ID baris pukulan; tidak ada baris 88 terdaftar, "
                        "semua 251 baris direkam speed 92.",
    "aturan_jeda_gabungan": "0,6 dtk antarbaris dalam blok sama; 1,2 dtk antarblok "
                            "(perubahan blok teridentifikasi dari heading ### Blok). "
                            "Penanda [NAPAS]/[TIRAI]/[ADEGAN BESAR] tidak disisipkan ke gabungan; "
                            "itu jeda visual tahap rakitan.",
    "onset": "ffmpeg silencedetect noise=-45dB:d=0.05; onset_dtk = akhir hening awal",
    "basis_kata": "kata_kanon tokenizer produksi-vo [^\\W_]+(?:['’-][^\\W_]+)*; "
                  "total 4707 (naskah menyebut 4.704, beda basis hitung angka/tanda hubung). "
                  "laju_naskah = kata_kanon/durasi berkas.",
    "catatan_teks": "Teks tidak diubah; hanya penanda akhir [v3.19.1]/[v3.19.2] "
                    "(tanda revisi di 19 baris) tidak dikirim ke TTS.",
    "qc_lafal": "whisper/faster-whisper tidak tersedia di VM (ModuleNotFoundError), "
                "jadi tidak ada transkripsi ASR. QC = anomali laju/onset/ekor hening saja; "
                "lafal nama asing belum terverifikasi, perlu telinga Skipper/ASR. "
                "Agen tidak mengklaim mendengar.",
    "agregat": {
        "jumlah_baris": len(hasil),
        "sukses": len(ok),
        "gagal": [r["id"] for r in hasil if r["status"] != "ok"],
        "kata_kanon": total_kata,
        "durasi_bicara_dtk": total_bicara,
        "laju_naskah_kata_per_dtk": round(total_kata / total_bicara, 3),
        "kata_per_menit_bicara": round(total_kata / total_bicara * 60, 1),
        "median_laju_per_baris": round(med, 3),
    },
    "agregat_per_babak": agregat,
    "baris_bermasalah_qc": anomali,
    "baris": hasil,
}
(OUT / "manifest.json").write_text(
    json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
print("SELESAI sukses", len(ok), "gagal",
      [r["id"] for r in hasil if r["status"] != "ok"],
      "total_bicara", total_bicara, "laju", manifest["agregat"]["laju_naskah_kata_per_dtk"],
      "anomali", [a["id"] for a in anomali])
