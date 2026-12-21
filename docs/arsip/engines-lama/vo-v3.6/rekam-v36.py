#!/usr/bin/env python3
"""Rekam 15 baris baru naskah v3.6 + 1 pengumum THE FALL penegas dunia
pilot 1204. Review Opus (B) 5 teks sudah diterapkan di naskah v3.6;
rekam boleh jalan tanpa review ulang (jawaban-opus-review-v36-20261212.md).
Skipper setuju v3.6 2026-12-12 15:26. Render TETAP DITAHAN.
Helio avocado_v2:MAI_03 speed 92, peak -1,0 dBFS, WAV 24kHz mono 16-bit.
Pola = vo-jembatan/rekam-jembatan.py. Retry 1x bila TTS gagal.
Sampel dengar gabungan jeda hening 1,5 dtk antar-baris.
Uji dengar konteks: tiap baris baru disambung baris sebelum+sesudahnya
(VO lama/jembatan/pengumum yang ada) -> konteks/<ID>-konteks.wav."""
import hashlib, json, re, subprocess, wave
from pathlib import Path

BASE = Path.home() / "workspace" / "produksi-1204" / "vo-v3.6"
PROD = BASE.parent
TTS = "/opt/hatch/bin/tts"
VOICE = "avocado_v2:MAI_03"
SPEED = 92
TARGET_PEAK_DBFS = -1.0
JEDA_SAMPEL_DTK = 1.5
JEDA_KONTEKS_DTK = 0.64

# (id, teks persis naskah v3.6, sesudah, sebelum, segmen)
BARIS = [
    ("V008", "Within twelve years, all of that would change.", "V007", "V009", "S1"),
    ("V013", "To see how, go back to 1198 — and watch the whole world, from England to China, as Constantinople falls.", "V012+tirai PRE FALL+pengumum", "V014", "S1"),
    ("V045a", "Richard was king of England — but in France he held Normandy and Anjou as a vassal of the French king, Philip. Philip wanted them for himself — and only Richard stood in the way.", "V045", "V046", "S2"),
    ("V054", "He was born in Córdoba, in Muslim Spain. Then new rulers, the Almohads, outlawed his faith — and his family fled.", "V053", "V055", "S3"),
    ("V069", "Far to the east, in 1203 — the year the crusade reached Constantinople — a kingdom was vanishing: Champa.", "V068a", "V070", "S3"),
    ("V070", "It lay on the coast of what is now Vietnam. In 1177, it had invaded its neighbour, the Khmer Empire of Cambodia. Under Jayavarman the Seventh, the Khmer struck back — and in 1203, the reckoning came.", "V069", "V071", "S3"),
    ("V072", "On the map, the name Champa fades — for seventeen years. In 1220, it would return.", "V071", "V073", "S3"),
    ("V074", "The steppe had many khans, and no master — and Temujin was removing them, one by one.", "V073", "V075", "S4"),
    ("V098", "Nine centuries of empire were broken in a week — but not ended. And Jerusalem was no closer.", "V097", "V098a", "S4"),
    ("V098a", "One city had fallen. The rest of the world had not stopped. Two questions remained: what would the victory cost its makers — and who was coming next?", "V098", "V099", "S5"),
    ("V134", "The exile from Spain was buried in Tiberias — on the shore of the Sea of Galilee.", "V132", "V134a", "S5"),
    ("V134a", "Fourteen years later, another crusade did land in Egypt — and by 1221, it too had failed. But as 1204 ended, no one could know that.", "V134", "V135", "S5"),
    ("V186", "Far to the east, China was divided. The Jin had taken the north in 1127, and left the Song the south. Now, in 1206, the Song chose war.", "V179", "V186a", "S7"),
    ("V212", "The pope's war had come home, to France itself — and it would last twenty years.", "V211", "V219", "S8"),
    ("V238", "That is the question. What happened is what you have just seen: the world when Constantinople fell.", "V237", "(akhir episode)", "S9"),
    ("THE-FALL", "Now the fall itself — and far beyond these walls, the world was already changing.", "V090+tirai THE FALL", "V091", "pengumum"),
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

def durasi(path):
    with wave.open(str(path), "rb") as w:
        return round(w.getnframes() / w.getframerate(), 3)

def cari_vo(vid):
    """Cari berkas VO lama untuk konteks: jembatan > v3.5 > segmen vo."""
    for cand in [PROD / "vo-jembatan" / f"{vid}.wav",
                 PROD / "vo-v3.5" / f"{vid}.wav",
                 BASE / f"{vid}.wav"]:
        if cand.exists():
            return cand
    for cand in sorted(PROD.glob(f"segmen-*/vo/{vid}.wav")):
        return cand
    for cand in sorted(PROD.glob(f"segmen-*/vo-v35/{vid}.wav")):
        return cand
    return None

def concat(berkas_list, jeda, out):
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
    for b in berkas_list:
        cmd += ["-i", str(b)]
    cmd += ["-f", "lavfi", "-t", str(jeda), "-i", "anullsrc=r=24000:cl=mono"]
    n = len(berkas_list)
    parts = []
    for i in range(n):
        parts.append(f"[{i}:a]")
        if i < n - 1:
            parts.append(f"[{n}:a]")
    fc = "".join(parts) + f"concat=n={len(parts)}:v=0:a=1[out]"
    cmd += ["-filter_complex", fc, "-map", "[out]", "-ar", "24000", "-ac", "1",
            "-sample_fmt", "s16", str(out)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode == 0

# konteks: id -> (id sebelum, id sesudah) untuk uji dengar sambungan
KONTEKS = {
    "V008": ("V007", "V009"), "V013": ("V012", "V014"),
    "V045a": ("V045", "V046"), "V054": ("V053", "V055"),
    "V069": ("V068a", "V070"), "V070": ("V069", "V071"),
    "V072": ("V071", "V073"), "V074": ("V073", "V075"),
    "V098": ("V097", "V098a"), "V098a": ("V098", "V099"),
    "V134": ("V132", "V134a"), "V134a": ("V134", "V135"),
    "V186": ("V179", "V186a"), "V212": ("V211", "V219"),
    "V238": ("V237", None), "THE-FALL": ("V090", "V091"),
}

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

    sampel = BASE / "sampel-dengar-v36.wav"
    if not concat([BASE / f"{n}.wav" for n, *_ in BARIS], JEDA_SAMPEL_DTK, sampel):
        print("sampel GAGAL", flush=True); return 1
    dur_sampel = durasi(sampel)
    print(f"sampel: OK dur={dur_sampel} peak={peak_dbfs(sampel)} sha={sha256(sampel)[:8]}", flush=True)

    # uji dengar konteks
    kdir = BASE / "konteks"; kdir.mkdir(exist_ok=True)
    konteks_hasil = []
    for nama, *_ in BARIS:
        pre_id, post_id = KONTEKS[nama]
        pre = cari_vo(pre_id) if pre_id else None
        post = cari_vo(post_id) if post_id else None
        # V179 dipulihkan dari v3.4.3: cari di vo/ bila belum ketemu
        if pre_id == "V179" and pre is None:
            for cand in [PROD / "vo" / "V179.wav"]:
                if cand.exists(): pre = cand
        urutan = [p for p in [pre, BASE / f"{nama}.wav", post] if p]
        out = kdir / f"{nama}-konteks.wav"
        ok = concat(urutan, JEDA_KONTEKS_DTK, out)
        rec = {"id": nama, "sebelum": pre_id,
               "berkas_sebelum": str(pre.relative_to(PROD)) if pre else None,
               "sesudah": post_id,
               "berkas_sesudah": str(post.relative_to(PROD)) if post else None,
               "konteks": f"konteks/{out.name}" if ok else None,
               "durasi_konteks_dtk": durasi(out) if ok else None}
        konteks_hasil.append(rec)
        print(f"konteks {nama}: pre={pre_id}({'ada' if pre else 'TIDAK ADA'}) post={post_id}({'ada' if post else 'TIDAK ADA'}) dur={rec['durasi_konteks_dtk']}", flush=True)

    manifest = {"naskah": "v3.6", "suara": "Helio avocado_v2:MAI_03",
                "speed": SPEED, "peak_dbfs": TARGET_PEAK_DBFS,
                "format": "WAV 24kHz mono 16-bit",
                "baris": hasil, "konteks": konteks_hasil,
                "sampel": {"berkas": sampel.name, "durasi_dtk": dur_sampel,
                           "jeda_antar_dtk": JEDA_SAMPEL_DTK,
                           "sha256": sha256(sampel)}}
    (BASE / "manifest-v36.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with open(BASE / "rekam-v36.log", "a", encoding="utf-8") as f:
        for rec in hasil:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        f.write(json.dumps(manifest["sampel"], ensure_ascii=False) + "\n")

    total = round(sum(r["durasi_dtk"] for r in hasil), 3)
    md = ["# Baris baru naskah v3.6 + pengumum THE FALL (rekam 2026-12-12)",
          "",
          "15 baris [REKAM BARU] naskah v3.6 + pengumum THE FALL versi penegas dunia.",
          "Review Opus (B) 5 teks sudah diterapkan; rekam tanpa review ulang",
          "(`jawaban-opus-review-v36-20261212.md`). Helio speed 92, peak −1,0 dBFS,",
          "24 kHz mono. Berkas menggantikan VO lama ber-ID sama saat plan diperbarui;",
          "THE-FALL.wav di sini menggantikan vo-pengumum-fase/THE-FALL.wav saat perakitan.",
          "Render TETAP DITAHAN perintah Skipper.",
          "",
          f"Total durasi 16 baris: {total} dtk. Sampel dengar: `sampel-dengar-v36.wav`",
          f"({dur_sampel} dtk, jeda sisipan {JEDA_SAMPEL_DTK} dtk antar-baris).",
          "Uji dengar konteks per baris: `konteks/<ID>-konteks.wav`",
          f"(baris sebelum + baru + sesudah, jeda {JEDA_KONTEKS_DTK} dtk).",
          "",
          "| ID | Segmen | Sesudah | Sebelum | Durasi (dtk) | Onset | Akhir bicara | Teks |",
          "|---|---|---|---|---|---|---|---|"]
    for r in hasil:
        md.append(f"| {r['berkas'][:-4]} | {r['segmen']} | {r['sesudah']} | {r['sebelum']} | {r['durasi_dtk']} | {r['onset_dtk']} | {r['akhir_bicara_dtk']} | {r['teks']} |")
    (BASE / "baris-v36.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("dokumen: baris-v36.md + manifest-v36.json total", total, flush=True)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
