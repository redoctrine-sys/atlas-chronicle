#!/usr/bin/env python3
"""Bangun ulang file uji dengar G3 dari plan + VO baru (speed 92).

Prosedur SAMA seperti uji-dengar-g3.wav lama (dibangun 2026-12-09 dari plan
speed 82): 8 shot ber-offset (SH018/SH046/SH119/SH213/SH281/SH289/SH313/
SH321) dengan beep 880 Hz di detik panel masuk (onset+offset-0,20), jeda
1,0 dtk antar-segmen; + 2 transisi antarbagian (SH132->SH133, SH209->SH210)
dengan jeda ekor dari rencana (durasi shot - durasi WAV baris pertama).

Offset dibaca dari shot_plan.json BARU. Pengecualian: SH119/SH281 (offset
Opus B7, 3,8/3,2 di speed 82) — builder menghitung offset 0,0 untuk
keduanya (heuristik kata kunci paling awal vs kata kunci semantik Opus);
bila plan baru tetap 0,0, pakai nilai Opus DISKALAKAN rasio durasi
(durasi92/durasi82 baris itu) dan catat di keluaran. Perbaikan Opus TIDAK
diterapkan ke plan di sini — ini hanya file uji.

Keluaran: uji-dengar-g3-speed92.wav (file lama TIDAK ditimpa).

Pakai: python3 bangun_uji_dengar_g3_speed92.py [--dry-run]
"""
import argparse, json, math, struct, wave
from pathlib import Path

BASE = Path.home() / "workspace" / "produksi-1204"
UJI = ["SH018", "SH046", "SH119", "SH213", "SH281", "SH289", "SH313", "SH321"]
OPUS_B7_82 = {"SH119": 3.8, "SH281": 3.2}  # offset Opus B7 di speed 82
TRANSISI = [("SH132", "SH133"), ("SH209", "SH210")]


def read_wav(path):
    w = wave.open(str(path), "rb")
    assert w.getnchannels() == 1 and w.getsampwidth() == 2 and w.getframerate() == 24000
    n = w.getnframes()
    d = list(struct.unpack(f"<{n}h", w.readframes(n)))
    w.close()
    return d


def beep(s, t, freq=880.0, dur=0.12, amp=0.35):
    sr = 24000
    st, n = int(t * sr), int(dur * sr)
    for i in range(n):
        idx = st + i
        if 0 <= idx < len(s):
            env = math.sin(math.pi * i / n)
            s[idx] = max(-32767, min(32767, int(
                s[idx] + amp * 32767 * env * math.sin(2 * math.pi * freq * i / sr))))
    return s


def sil(sec):
    return [0] * int(sec * 24000)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    plan = json.loads((BASE / "shot_plan.json").read_text(encoding="utf-8"))
    shots = {s["id"]: s for s in plan["shots"]}
    old = json.loads((BASE / "assets.json.v3.3-speed82-bak").read_text(encoding="utf-8"))
    out = []
    for sid in UJI:
        s = shots[sid]
        lid = s["baris"][0]
        ev = s.get("event") or {}
        off = ev.get("offset_s", 0.0)
        sumber = "plan"
        if off == 0.0 and sid in OPUS_B7_82:
            rasio = s["durasi_wav_dtk"] / old["durasi_wav_dtk"][lid]
            off = round(OPUS_B7_82[sid] * rasio, 1)
            sumber = f"Opus B7 diskalakan x{rasio:.3f} (plan 0,0)"
        t_panel = max(0.0, s["onset_s"] + off - 0.20)  # panel masuk onset+offset-0,20;
        # bila hasilnya negatif (offset 0, panel masuk di awal baris), beep
        # dijepit ke 0,0 agar terdengar penuh di awal klip, bukan terpotong.
        print(f"{sid} {lid}: onset {s['onset_s']} + offset {off} ({sumber}) "
              f"-> beep panel {t_panel:.2f} dtk — \"{s['teks'][:60]}\"")
        if a.dry_run:
            continue
        wav = read_wav(BASE / s["wav"])
        out += sil(1.0) + beep(wav, t_panel)
    for x, y in TRANSISI:
        sa, sb = shots[x], shots[y]
        gap = sa["durasi"] - sa["durasi_wav_dtk"]
        print(f"transisi {x}->{y}: jeda ekor {gap:.2f} dtk — {sa['baris'][0]} -> {sb['baris'][0]}")
        if a.dry_run:
            continue
        out += (sil(1.0) + read_wav(BASE / sa["wav"]) + sil(max(0.0, gap))
                + read_wav(BASE / sb["wav"]))
    if a.dry_run:
        return
    op = BASE / "uji-dengar-g3-speed92.wav"
    w = wave.open(str(op), "wb")
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000)
    w.writeframes(struct.pack(f"<{len(out)}h", *out))
    w.close()
    print(f"tertulis: {op} {len(out)/24000:.1f} dtk, "
          f"{op.stat().st_size/1e6:.1f} MB")


if __name__ == "__main__":
    main()
