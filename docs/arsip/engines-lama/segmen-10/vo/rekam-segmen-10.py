#!/usr/bin/env python3
"""Salin VO pakai-ulang segmen 10 pilot 1204 (naskah v3.4.3) — 9 unit, 0 rekam baru.

Segmen penutup pendek, blok WHAT-IF (V230-V238 = S342-S350). Semua 9 unit
pakai-ulang dari vo-v3.2/ (speed 92, suara Helio avocado_v2:MAI_03):
teks_kanon manifest v3.2 sama kata-per-kata dengan naskah v3.4.3 (banding
tanpa diakritik, huruf kecil); tidak satu pun dari 9 S-line itu ada di
manifest vo-v3.3/ (20 unit: N01-N06, S063, S079, S082, S132, S138, S140,
S149, S154, S189, S190, S194, S210, S234, S254) — tidak ada yang digantikan
revisi v3.3. Set lama produksi-1204/vo/ (speed 100) TIDAK dipakai.

Prosedur per unit: salin Sxxx.wav -> Vxxx.wav; verifikasi sha256 salinan =
sha256 manifest v3.2; cek peak via ffmpeg volumedetect — bila peak belum
-1,0 dBFS, normalisasi via ffmpeg volume (catat gain); verifikasi format
24 kHz mono 16-bit. Log: rekam-segmen-10.log (skema JSON yang sama dengan
rekam-segmen-03.log; status "salin" untuk pakai-ulang).
"""
import hashlib, json, shutil, subprocess, wave
from pathlib import Path

BASE = Path.home() / "workspace" / "produksi-1204" / "segmen-10" / "vo"
SRC = Path.home() / "workspace" / "produksi-1204" / "vo-v3.2"
MANIFEST_V32 = Path.home() / "workspace" / "produksi-1204" / "vo-v3.2" / "vo-manifest.json"
TARGET_PEAK_DBFS = -1.0
LOG = BASE / "rekam-segmen-10.log"

# (id_baris v3.4.3, id_baris v3.2)
UNITS = [
    ("V230", "S342"),
    ("V231", "S343"),
    ("V232", "S344"),
    ("V233", "S345"),
    ("V234", "S346"),
    ("V235", "S347"),
    ("V236", "S348"),
    ("V237", "S349"),
    ("V238", "S350"),
]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def peak_dbfs(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af",
                        "volumedetect", "-f", "null", "-"],
                       capture_output=True, text=True)
    for line in r.stderr.splitlines():
        if "max_volume" in line:
            return float(line.split("max_volume:")[1].split(" dB")[0].strip())
    return None


def ukur_wav(path):
    with wave.open(str(path), "rb") as w:
        assert w.getframerate() == 24000 and w.getnchannels() == 1 \
            and w.getsampwidth() == 2, f"format bukan 24kHz mono 16-bit: {path}"
        return round(w.getnframes() / w.getframerate(), 3)


def main():
    man = json.load(open(MANIFEST_V32, encoding="utf-8"))
    sumber = {u["id_baris"]: u for u in man["unit"]}
    ok_n = fail_n = 0
    for id_baris, id_sumber in UNITS:
        src = SRC / f"{id_sumber}.wav"
        final = BASE / f"{id_baris}.wav"
        u = sumber[id_sumber]
        shutil.copyfile(src, final)
        sha_ok = sha256(final) == u["sha256"]
        mx = peak_dbfs(final)
        gain = 0.0
        if mx is None:
            status = "GAGAL"
            rec = {"id_baris": id_baris, "sumber": f"vo-v3.2/{id_sumber}.wav",
                   "folder": "segmen-10/vo", "berkas": f"{id_baris}.wav",
                   "status": "GAGAL", "alasan": "peak tidak terukur"}
            fail_n += 1
        elif abs(mx - TARGET_PEAK_DBFS) > 0.05:
            gain = round(TARGET_PEAK_DBFS - mx, 2)
            tmp = BASE / f".tmp-{id_baris}.wav"
            r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error",
                                "-y", "-i", str(final), "-af",
                                f"volume={gain}dB", str(tmp)],
                               capture_output=True, text=True)
            if r.returncode != 0:
                status = "GAGAL"
                rec = {"id_baris": id_baris, "sumber": f"vo-v3.2/{id_sumber}.wav",
                       "folder": "segmen-10/vo", "berkas": f"{id_baris}.wav",
                       "status": "GAGAL", "alasan": "normalisasi gagal"}
                fail_n += 1
            else:
                tmp.replace(final)
                # normalisasi mengubah sha (salinan tidak lagi identik bit);
                # sha akhir dicatat apa adanya, sha sumber tetap di catatan
                dur = ukur_wav(final)
                status = "salin+normalisasi"
                rec = {"id_baris": id_baris, "sumber": f"vo-v3.2/{id_sumber}.wav",
                       "folder": "segmen-10/vo", "berkas": f"{id_baris}.wav",
                       "status": status, "speed": 92, "gain_db": gain,
                       "peak_awal_dbfs": mx, "durasi_dtk": dur,
                       "sha256": sha256(final), "sha256_sumber_v32": u["sha256"],
                       "sha_cocok_sumber": sha_ok, "teks_tts": u["teks_tts"]}
                ok_n += 1
            if tmp.exists():
                tmp.unlink()
        else:
            dur = ukur_wav(final)
            status = "salin"
            rec = {"id_baris": id_baris, "sumber": f"vo-v3.2/{id_sumber}.wav",
                   "folder": "segmen-10/vo", "berkas": f"{id_baris}.wav",
                   "status": status, "speed": 92, "gain_db": 0.0,
                   "peak_awal_dbfs": mx, "durasi_dtk": dur,
                   "sha256": sha256(final), "sha_cocok_sumber": sha_ok,
                   "teks_tts": u["teks_tts"]}
            ok_n += 1
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(f"{id_baris} <- {id_sumber}: {status} sha_cocok={sha_ok} "
              f"peak={mx} gain={gain} dur={rec.get('durasi_dtk')}", flush=True)
    print(f"SELESAI: ok {ok_n}, GAGAL {fail_n}")


if __name__ == "__main__":
    main()
