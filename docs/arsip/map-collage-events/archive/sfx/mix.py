#!/usr/bin/env python3
"""Usage: python3 sfx/mix.py events.json DURATION_SECONDS out.wav"""
import json, os, sys
import numpy as np
from scipy.io import wavfile

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
LEVELS = {"slap": -10, "type": -20, "marker": -14, "whoosh": -16, "tick": -14, "peel": -14}
VARIANTS = {"slap": ["slap", "slap2", "slap3"], "type": ["type", "type2", "type3"]}
CEIL = 10 ** (-1.5 / 20)  # limiter ceiling, leaves margin under -1 dBFS


def load(name):
    sr, x = wavfile.read(os.path.join(HERE, name + ".wav"))
    assert sr == SR, name
    return x.astype(np.float64) / 32768


def limit(x, ceil=CEIL, look=int(0.005 * SR), rel=int(0.080 * SR)):
    """Lookahead peak limiter with smooth gain; final hard guarantee on ceiling."""
    need = np.minimum(1.0, ceil / np.maximum(np.abs(x), 1e-9))
    if need.min() >= 1.0:
        return x
    # min-filter over lookahead window, then smooth
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    g = minimum_filter1d(need, size=2 * look + 1, mode="nearest")
    g = uniform_filter1d(g, size=look * 2 + 1, mode="nearest")
    # release smoothing: gain can only recover slowly
    g = np.minimum(g, minimum_filter1d(g, size=1))
    y = x * np.minimum(g, 1.0)
    # soft safety: tanh-like only for any residual overs
    over = np.abs(y) > ceil
    y[over] = np.sign(y[over]) * ceil
    return y


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    ev = json.load(open(sys.argv[1]))
    dur = float(sys.argv[2])
    n = int(round(dur * SR))
    mix = np.zeros(n)
    room = load("room")
    mix += np.tile(room, n // len(room) + 1)[:n]
    counters = {}
    cache = {}
    for e in sorted(ev, key=lambda e: e["t"]):
        s = e["sfx"]
        if s not in LEVELS:
            sys.exit(f"unknown sfx {s}")
        names = VARIANTS.get(s, [s])
        i = counters.get(s, 0)
        counters[s] = i + 1
        nm = names[i % len(names)]
        if nm not in cache:
            cache[nm] = load(nm)
        g = 10 ** ((LEVELS[s] + float(e.get("gain_db", 0))) / 20)
        a = int(round(e["t"] * SR))
        if a >= n or a < 0:
            continue
        d = cache[nm][: n - a]
        mix[a:a + len(d)] += d * g
    mix = limit(mix)
    wavfile.write(sys.argv[3], SR, (np.clip(mix, -1, 1) * 32767).round().astype(np.int16))


if __name__ == "__main__":
    main()
