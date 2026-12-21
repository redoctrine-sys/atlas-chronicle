#!/usr/bin/env python3
"""Procedural SFX kit: 48 kHz mono 16-bit WAVs, deterministic."""
import os
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))


def t_(d):
    return np.arange(int(round(d * SR))) / SR


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], btype="band", fs=SR, output="sos"), x)


def lp(x, f, order=2):
    return sosfilt(butter(order, f, btype="low", fs=SR, output="sos"), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, btype="high", fs=SR, output="sos"), x)


def fade(x, ms=3.0):
    n = int(SR * ms / 1000)
    x = x.copy()
    r = np.linspace(0, 1, n)
    x[:n] *= r
    x[-n:] *= r[::-1]
    return x


def norm_peak(x, db=-3.0):
    return x / np.max(np.abs(x)) * 10 ** (db / 20)


def save(name, x):
    y = np.clip(x, -1, 1)
    wavfile.write(os.path.join(HERE, name), SR, (y * 32767).round().astype(np.int16))


def slap(seed, pitch=1.0, dur=0.18):
    rng = np.random.default_rng(seed)
    t = t_(dur)
    n = rng.standard_normal(len(t))
    body = bp(n, 300 * pitch, 4000 * pitch)
    env = (1 - np.exp(-t / 0.0008)) * np.exp(-t / 0.018)
    thump = np.sin(2 * np.pi * 105 * pitch * t) * np.exp(-t / 0.040) * 0.9
    # papery rustle tail: crackly modulated noise
    r = bp(rng.standard_normal(len(t)), 2000, 7000)
    crack = np.abs(lp(rng.standard_normal(len(t)), 90)) ** 2
    crack /= crack.max()
    renv = np.exp(-t / 0.05) * 0.25 * (t > 0.01)
    x = body * env * 1.6 + thump + r * crack * renv * 1.5
    return norm_peak(fade(x))


def key(seed, f=1800, dur=0.05):
    rng = np.random.default_rng(seed)
    t = t_(dur)
    click = hp(rng.standard_normal(len(t)), 1500) * np.exp(-t / 0.0012)
    ring = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.010) * (1 - np.exp(-t / 0.0003))
    low = np.sin(2 * np.pi * 400 * t) * np.exp(-t / 0.008) * 0.3
    x = click * 0.8 + ring * 0.6 + low
    return norm_peak(fade(x, 2))


def marker():
    rng = np.random.default_rng(7)
    dur = 0.6
    t = t_(dur)
    n = bp(rng.standard_normal(len(t)), 1500, 6000)
    env = np.zeros(len(t))
    k = 5
    edges = np.sort(rng.uniform(0.04, 0.56, k - 1))
    bounds = np.concatenate([[0.03], edges, [0.57]])
    for i in range(k):
        a, b = bounds[i], bounds[i + 1]
        m = (t >= a) & (t < b - 0.012)
        if m.sum() < 10:
            continue
        u = (t[m] - a) / (b - 0.012 - a)
        env[m] = (0.55 + 0.45 * rng.random()) * np.sin(np.pi * u) ** 0.6
    env = lp(env, 60, 1)
    env *= 1 + 0.25 * lp(rng.standard_normal(len(t)), 40, 1) / 0.1 * 0.1
    env = np.clip(env, 0, None)
    x = n * env
    x *= np.minimum(1, t / 0.06) * np.minimum(1, (dur - t) / 0.08)
    return norm_peak(fade(x, 5))


def whoosh():
    rng = np.random.default_rng(11)
    dur = 1.6
    t = t_(dur)
    n = rng.standard_normal(len(t))
    # time-varying band-pass via block-wise filtering with crossfade (STFT-free)
    u = t / dur
    fc = np.where(u < 0.5, 300 * (1800 / 300) ** (u / 0.5), 1800 * (500 / 1800) ** ((u - 0.5) / 0.5))
    out = np.zeros(len(t))
    blk = 1024
    hop = blk // 2
    w = np.hanning(blk)
    pos = 0
    while pos + blk <= len(t):
        c = fc[pos + hop]
        seg = bp(n[pos:pos + blk], c * 0.7, c * 1.4)
        out[pos:pos + blk] += seg * w
        pos += hop
    # simple approach: use state-free per-block filtering; transient errors smoothed by hann overlap
    x = out * np.sin(np.pi * u) ** 2
    return norm_peak(fade(x, 5))


def tick():
    dur = 0.12
    t = t_(dur)
    rng = np.random.default_rng(3)
    x = (np.sin(2 * np.pi * 700 * t) + 0.5 * np.sin(2 * np.pi * 1400 * t)) * np.exp(-t / 0.020)
    x *= (1 - np.exp(-t / 0.0004))
    x += hp(rng.standard_normal(len(t)), 1000) * np.exp(-t / 0.002) * 0.15
    return norm_peak(fade(x, 3))


def peel():
    rng = np.random.default_rng(5)
    dur = 0.3
    t = t_(dur)
    u = t / dur
    n = rng.standard_normal(len(t))
    out = np.zeros(len(t))
    blk, hop = 512, 256
    w = np.hanning(blk)
    for pos in range(0, len(t) - blk, hop):
        c = 1200 + 3500 * u[pos + hop]
        out[pos:pos + blk] += bp(n[pos:pos + blk], c * 0.6, min(c * 1.5, 20000)) * w
    crack = np.abs(lp(rng.standard_normal(len(t)), 150)) ** 1.5
    crack /= crack.max()
    env = (u ** 1.3) * np.minimum(1, (1 - u) / 0.12)
    x = out * env * (0.5 + 0.5 * crack)
    return norm_peak(fade(x, 5))


def room():
    rng = np.random.default_rng(1)
    dur = 10.0
    n = int(dur * SR)
    w = rng.standard_normal(n)
    # pink-ish via FFT shaping (circular => loopable)
    F = np.fft.rfft(w)
    f = np.fft.rfftfreq(n, 1 / SR)
    f[0] = 1
    F /= np.sqrt(f)
    F[np.fft.rfftfreq(n, 1 / SR) > 2000] *= 0  # brick low-pass ~2 kHz, circular
    F[0] = 0
    x = np.fft.irfft(F, n)
    x *= 10 ** (-50 / 20) / np.sqrt(np.mean(x ** 2))
    return x


if __name__ == "__main__":
    for nm, s, p in [("slap", 101, 1.0), ("slap2", 202, 0.9), ("slap3", 303, 1.12)]:
        save(nm + ".wav", slap(s, p, dur=0.18 + (0.01 if nm == "slap2" else 0)))
    for nm, s, f in [("type", 11, 1800), ("type2", 22, 1950), ("type3", 33, 1700)]:
        save(nm + ".wav", key(s, f))
    save("marker.wav", marker())
    save("whoosh.wav", whoosh())
    save("tick.wav", tick())
    save("peel.wav", peel())
    save("room.wav", room())
    print("done")
