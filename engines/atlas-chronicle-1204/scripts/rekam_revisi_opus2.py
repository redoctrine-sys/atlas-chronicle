#!/usr/bin/env python3
"""Rekam ulang 4 baris VO hasil review G2 penuh Opus (2026-12-09), Helio speed 92.

Baris: S138 (saudara tiri), S140 (Moses Maimonides), S189 (Temujin turned on
the Naiman), N04 (Chateau Gaillard). Teks diambil dari naskah v3.3 (sumber
kebenaran). Berkas final -> vo-v3.3/ (S189 + N04 menimpa take speed-92 lama,
yang dicadangkan dulu ke vo-v3.3-pra-revisi-opus2-bak/; S138 + S140 BARU di
vo-v3.3/ — versi lama di vo-v3.2/ tidak disentuh). Backup speed-82
(vo-v3.2-speed82-bak/, vo-v3.3-speed82-bak/) TIDAK disentuh.
Prosedur sama seperti rekam_speed92.py (TTS CLI -> normalisasi peak -1,0 dBFS).
Sesudahnya: regen_manifest_speed92.py --folder vo-v3.3 (skrip ini hanya
menyiapkan entri manifest dengan kata_kanon/kata_tts yang benar).
"""
import json, re, shutil, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path.home() / "workspace" / "custom-skills" / "produksi-vo" / "scripts"))
from rekam_speed92 import tts_one, normalisasi, sha256, BASE  # noqa: E402
from vo_manifest import hitung_kata  # noqa: E402

IDS = ["S138", "S140", "S189", "N04"]
SPEED = 92
NASKAH = BASE / "naskah" / "naskah-1204-v3.3-susun-ulang.md"
FOLDER = BASE / "vo-v3.3"
BAK = BASE / "vo-v3.3-pra-revisi-opus2-bak"
LOG = BASE / "rekam-revisi-opus2.log"


def teks_naskah():
    out = {}
    for l in NASKAH.read_text(encoding="utf-8").splitlines():
        m = re.match(r"- \*\*([SN]\d+)\*\*(?: ✎EDIT| ★BARU)? — (.*)", l)
        if m and m.group(1) in IDS:
            out[m.group(1)] = m.group(2).strip()
    assert set(out) == set(IDS), out.keys()
    return out


def main():
    teks = teks_naskah()
    BAK.mkdir(exist_ok=True)
    for f in ("S189.wav", "N04.wav", "vo-manifest.json"):
        dst = BAK / f
        if not dst.exists():  # jangan timpa cadangan pertama
            shutil.copy2(FOLDER / f, dst)
    mpath = FOLDER / "vo-manifest.json"
    m = json.loads(mpath.read_text(encoding="utf-8"))
    ada = {u["id_baris"]: u for u in m["unit"]}
    for lid in IDS:
        t = teks[lid]
        raw = FOLDER / f".tmp-{lid}.wav"
        final = FOLDER / f"{lid}.wav"
        res = None
        for attempt in (1, 2):
            if raw.exists():
                raw.unlink()
            if tts_one(t, SPEED, raw):
                res = normalisasi(raw, final)
                if res:
                    break
            print(f"{lid}: percobaan {attempt} gagal")
        if raw.exists():
            raw.unlink()
        assert res, f"{lid}: TTS gagal"
        gain, dur = res
        kk = hitung_kata(t)
        if lid in ada:
            u = ada[lid]
        else:
            nomor = max(int(x["id_unit"][1:]) for x in m["unit"]) + 1
            u = {"id_unit": f"u{nomor:03d}", "id_baris": lid,
                 "suara": m["unit"][0]["suara"], "param": {"speed": SPEED, "pitch": None, "gaya": None},
                 "take": 1, "berkas": f"{lid}.wav", "jeda_sesudah_rancang": 0.0,
                 "jeda_sesudah_terukur": 0.0, "kata_ts": None}
            m["unit"].append(u)
        u.update({"teks_kanon": t, "teks_tts": t, "kata_kanon": kk, "kata_tts": kk,
                  "sha256": sha256(final), "durasi_dtk": dur,
                  "pace": round(kk / dur, 3), "laju_naskah": round(kk / dur, 3)})
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps({"id_baris": lid, "speed": SPEED, "gain_db": gain, "durasi_dtk": dur,
                                "sha256": u["sha256"], "teks": t}, ensure_ascii=False) + "\n")
        print(f"{lid}: {dur} dtk, gain {gain} dB, {kk} kata — {t}")
    m.setdefault("catatan", []).append(
        "Revisi review G2 penuh Opus 2026-12-09: S138 (half-brother), S140 (+Moses Maimonides), "
        "S189 (Temujin), N04 (Chateau Gaillard) direkam ulang speed 92 (take 1). S189/N04 lama "
        "dicadangkan di vo-v3.3-pra-revisi-opus2-bak/; S138/S140 versi lama tetap di vo-v3.2/.")
    mpath.write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
