#!/usr/bin/env python3
"""Rekam ulang penuh VO pilot 1204 di satu speed (Helio, sekali jalan).

Dipakai 2026-12-09: re-record 368 unit (vo-v3.2 350 + vo-v3.3 18) di speed 92
(keputusan Skipper: +10% vs speed 82). Teks diambil dari teks_tts manifest
yang ada — JANGAN ketik ulang dari naskah (12 baris EDIT v3.3 punya teks
berbeda dari v3.2; keduanya direkam: versi lama ke vo-v3.2/, versi baru ke
vo-v3.3/).

Alur per unit: TTS CLI -> berkas mentah -> normalisasi peak -1,0 dBFS
(ffmpeg volumedetect/volume, prosedur produksi v3.2/v3.3) -> berkas final.
Berkas final ditulis lewat ffmpeg langsung ke nama akhir; unit baru ditandai
OK di log kemajuan SETELAH verifikasi format + sha256. Bila proses
terputus, jalankan lagi script yang sama: unit yang sudah OK di log
dilewati (berkas diverifikasi ulang dari sha log).

Retry: 1x per unit bila TTS gagal (overload pernah terjadi di v1/v3.2).

Pakai:
  python3 rekam_speed92.py --speed 92 [--log rekam-speed92.log] [--dry-run]
"""
import argparse, hashlib, json, os, subprocess, sys, wave
from pathlib import Path

BASE = Path.home() / "workspace" / "produksi-1204"
TTS = "/opt/hatch/bin/tts"
VOICE = "avocado_v2:MAI_03"
TARGET_PEAK_DBFS = -1.0


def load_units():
    """[(id_baris, teks_tts, folder, berkas)] — 350 dari v3.2 + 18 dari v3.3."""
    units = []
    for folder in ("vo-v3.2", "vo-v3.3"):
        m = json.loads((BASE / folder / "vo-manifest.json").read_text(encoding="utf-8"))
        for u in m["unit"]:
            units.append((u["id_baris"], u["teks_tts"], folder, u["berkas"]))
    assert len(units) == 368, f"unit: {len(units)} (harapkan 368)"
    assert len({(f, b) for _, _, f, b in units}) == 368, "duplikat (folder, berkas)"
    return units


def tts_one(text, speed, out_raw):
    """Satu panggilan TTS CLI. Return True bila ok."""
    cmd = [TTS, "speak", "--text-stdin", "--voice", VOICE, "--language", "en",
           "--format", "wav", "--speed", str(speed), "--output", str(out_raw)]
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
    """Peak -> TARGET_PEAK_DBFS. Return (gain_db, durasi_dtk) atau None bila gagal."""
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
    ap = argparse.ArgumentParser()
    ap.add_argument("--speed", type=int, required=True)
    ap.add_argument("--log", default=str(BASE / "rekam-speed92.log"))
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    assert 1 <= a.speed <= 200

    units = load_units()
    done = {}
    if os.path.exists(a.log):
        for line in open(a.log, encoding="utf-8"):
            try:
                e = json.loads(line)
            except Exception:
                continue
            if e.get("status") == "ok":
                done[(e["folder"], e["berkas"])] = e
    print(f"unit total {len(units)}; sudah OK di log: {len(done)}")
    if a.dry_run:
        for u in units[:5]:
            print("  contoh:", u)
        return

    ok_n = fail_n = retry_n = 0
    for id_baris, teks, folder, berkas in units:
        key = (folder, berkas)
        final = BASE / folder / berkas
        if key in done:
            # verifikasi ulang: berkas ada + sha cocok dengan log
            if final.exists() and sha256(final) == done[key]["sha256"]:
                ok_n += 1
                continue
            print(f"{id_baris}: log OK tapi berkas beda/hilang — rekam ulang")
        raw = BASE / folder / f".tmp-{berkas}"
        sukses = False
        for attempt in (1, 2):
            if raw.exists():
                raw.unlink()
            if tts_one(teks, a.speed, raw):
                res = normalisasi(raw, final)
                if res is not None:
                    gain, dur = res
                    sukses = True
                    if attempt == 2:
                        retry_n += 1
                    break
            print(f"{id_baris} ({folder}): percobaan {attempt} gagal, "
                  f"{'coba lagi' if attempt == 1 else 'MENYERAH'}")
        if raw.exists():
            raw.unlink()
        if sukses:
            rec = {"id_baris": id_baris, "folder": folder, "berkas": berkas,
                   "status": "ok", "speed": a.speed, "gain_db": gain,
                   "durasi_dtk": dur, "sha256": sha256(final)}
            ok_n += 1
        else:
            rec = {"id_baris": id_baris, "folder": folder, "berkas": berkas,
                   "status": "GAGAL", "speed": a.speed}
            fail_n += 1
        with open(a.log, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        if (ok_n + fail_n) % 50 == 0:
            print(f"  ... {ok_n + fail_n}/368 (ok {ok_n}, gagal {fail_n}, retry-sukses {retry_n})",
                  flush=True)
    print(f"SELESAI: ok {ok_n}, GAGAL {fail_n}, retry-sukses {retry_n}")
    if fail_n:
        print("GAGAL:", [json.loads(l)["id_baris"] for l in open(a.log, encoding="utf-8")
                         if json.loads(l).get("status") == "GAGAL"])


if __name__ == "__main__":
    main()
