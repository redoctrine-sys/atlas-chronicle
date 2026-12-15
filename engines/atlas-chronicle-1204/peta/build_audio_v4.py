#!/usr/bin/env python3
"""Rakit audio tes 90 detik v4 — episode pilot 1204 (J1 Dandolo).
- VO Helio S19-S30 (12 baris, 71,32 dtk bicara) diletakkan pada waktu mulai
  yang sama dgn subtitle/ticker di render_90s_v4.py (VO_LINES).
  S19 membuka (dunia), S30 menutup (ke Mesir); S20-S29 = isi J1 SH09-SH11.
- SFX pop-up pelan (sintesis: bloop sinus 700->450 Hz, decay eksponensial,
  puncak ~0,18) pada tiap panel muncul: P0 6.42, P1 35.66, P2 39.82,
  P3 44.17, P4 54.42. Tidak menutupi narasi (VO puncak ~0,89).
- Output: mix.wav (24 kHz mono 16-bit, 90,0 dtk). Normalisasi ke -16 LUFS
  dilakukan terpisah dgn ffmpeg loudnorm (diukur + diterapkan), lalu
  di-mux ke tes-90-detik-v4.mp4. vo/ TIDAK disentuh (hanya dibaca).
"""
import os, wave
import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
VO_DIR = os.path.join(os.path.dirname(BASE), "vo")
SR = 24000
DUR = 90.0
OUT = os.path.join(BASE, "mix_v4.wav")

# (id, mulai) — akhir diambil dari panjang file WAV; mulai = VO_LINES renderer.
VO_START = [
    ("S19", 0.50), ("S20", 6.42), ("S21", 13.98), ("S22", 20.90),
    ("S23", 28.34), ("S24", 35.66), ("S25", 39.82), ("S26", 47.62),
    ("S27", 54.42), ("S28", 61.06), ("S29", 70.14), ("S30", 77.74),
]
# cue SFX pop-up (panel muncul) — sama dgn PANELS di render_90s_v4.py
SFX_TIMES = [6.42, 35.66, 39.82, 44.17, 54.42]

def read_wav(path):
    with wave.open(path, "rb") as w:
        assert w.getframerate() == SR, f"{path}: {w.getframerate()} != {SR}"
        assert w.getnchannels() == 1, f"{path}: bukan mono"
        assert w.getsampwidth() == 2, f"{path}: bukan 16-bit"
        n = w.getnframes()
        data = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32)
    return data / 32768.0

def make_pop(sr=SR, dur=0.15, peak=0.18):
    """Bloop lembut: sapuan sinus 700->450 Hz + decay eksponensial + klik
    awal yang sangat pelan. Puncak 0,18 (~-15 dB di bawah VO)."""
    t = np.arange(0, dur, 1.0 / sr)
    f = 700 - 250 * (t / dur)
    phase = 2 * np.pi * np.cumsum(f) / sr
    env = np.exp(-t * 28)
    sfx = peak * np.sin(phase) * env
    rng = np.random.default_rng(1204)
    sfx[:120] += 0.05 * rng.standard_normal(120) * np.exp(-np.arange(120) / 40)
    m = np.max(np.abs(sfx))
    if m > 0:
        sfx = sfx * (peak / m)
    return sfx

def main():
    n_total = int(DUR * SR)
    mix = np.zeros(n_total, dtype=np.float32)
    print("VO (S19-S30):")
    total_speech = 0.0
    for vid, start in VO_START:
        path = os.path.join(VO_DIR, f"{vid}.wav")
        wav = read_wav(path)
        s0 = int(start * SR)
        s1 = min(s0 + len(wav), n_total)
        mix[s0:s1] += wav[:s1 - s0]
        total_speech += len(wav) / SR
        print(f"  {vid}: {start:6.2f} dtk, {len(wav)/SR:5.2f} dtk, "
              f"puncak {np.max(np.abs(wav)):.3f}")
    print(f"  total bicara: {total_speech:.2f} dtk")
    print("SFX pop-up (5 cue):")
    pop = make_pop()
    for t in SFX_TIMES:
        s0 = int(t * SR)
        mix[s0:s0 + len(pop)] += pop
        print(f"  t={t:6.2f} dtk")
    peak = np.max(np.abs(mix))
    print(f"puncak campuran (sebelum loudnorm): {peak:.3f}")
    assert peak < 1.0, "clipping!"
    out = np.clip(mix, -1.0, 1.0)
    pcm = (out * 32767).astype(np.int16)
    with wave.open(OUT, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print(f"ditulis {OUT} ({os.path.getsize(OUT)/1e6:.1f} MB, {DUR} dtk)")

if __name__ == "__main__":
    main()
