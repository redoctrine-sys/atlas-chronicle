#!/usr/bin/env python3
"""Siapkan aset + JSON PLACEHOLDER untuk uji mix S1+S2 (2026-12-12).

Semua BGM di sini sintetis (pad sinus) dan DITANDAI placeholder pada nama
berkas + field JSON. BUKAN aset berlisensi, BUKAN untuk rilis.
SFX memakai kit sintetis map-collage/sfx (hash placeholder dikenal alat).
"""
import json, os
import numpy as np
from scipy.io import wavfile

BASE = os.path.expanduser("~/workspace/produksi-1204/uji-mix-s1s2-20261212")
ASET = os.path.join(BASE, "aset-placeholder")
SR = 48000
rng = np.random.default_rng(1204)

# 7 trek placeholder: pad akor sinus + tremolo lambat, stereo sedikit beda fase.
CHORDS = [
    ("bgm01", [110.0, 164.81, 220.0, 261.63], 40),
    ("bgm02", [98.0, 146.83, 196.0, 246.94], 32),
    ("bgm03", [87.31, 130.81, 174.61, 220.0], 45),
    ("bgm04", [130.81, 196.0, 261.63, 329.63], 28),
    ("bgm05", [73.42, 110.0, 146.83, 220.0], 38),
    ("bgm06", [103.83, 155.56, 207.65, 311.13], 30),
    ("bgm07", [82.41, 123.47, 164.81, 246.94], 42),
]
trek = []
for tid, freqs, dur in CHORDS:
    t = np.arange(dur * SR) / SR
    trem = 0.75 + 0.25 * np.sin(2 * np.pi * 0.07 * t + rng.uniform(0, 6))
    chans = []
    for ch in range(2):
        x = np.zeros_like(t)
        for i, f in enumerate(freqs):
            x += (0.22 / (i + 1)) * np.sin(2 * np.pi * f * t + ch * 0.7 + i)
        # serangan/ekor halus supaya loop tidak klik kasar
        env = np.minimum(1.0, np.minimum(t / 2.0, (dur - t) / 2.0))
        chans.append(x * trem * env)
    x = np.stack(chans, axis=1)
    x = x / np.max(np.abs(x)) * 0.5
    name = f"PLACEHOLDER-{tid}-pad-sintetis-BUKAN-LISENSI.wav"
    path = os.path.join(ASET, name)
    wavfile.write(path, SR, (x * 32767).astype(np.int16))
    trek.append({"id": tid, "berkas": path,
                 "placeholder": True,
                 "catatan": "PLACEHOLDER sintetis uji mix; bukan aset berlisensi"})

# Manifest VO episode dari shot plan S1+S2 (offset frame S2 = 5394/30 = 179,8)
baris = []
for seg, off in ((1, 0.0), (2, 5394 / 30)):
    plan = json.load(open(os.path.expanduser(
        f"~/workspace/produksi-1204/segmen-0{seg}/shot-plan-segmen-0{seg}.json")))
    shots = plan["shots"]
    for i, s in enumerate(shots):
        t0 = off + s["t_mulai_s"]
        t1 = off + (shots[i + 1]["t_mulai_s"] if i + 1 < len(shots)
                    else s["t_mulai_s"] + 6.0)
        for b in s["baris"]:
            baris.append({"baris": b, "t_mulai_s": round(t0, 3),
                          "durasi_s": round(t1 - t0, 3)})
json.dump({"baris": baris}, open(os.path.join(BASE, "vo-manifest-episode-s1s2.json"), "w"),
          indent=1, ensure_ascii=False)

# 10 penempatan, cakupan dinyatakan episode (uji lint 7/10).
# Penempatan p05 melintasi batas S1->S2 (170 -> 195) untuk uji kontinuitas.
# p01 memakai jangkar baris, sisanya t_s langsung.
penempatan = [
    {"id": "p01", "trek": "bgm01", "mulai": {"baris": "V001", "tepi": "awal", "offset_s": 0.0},
     "selesai": {"t_s": 42.0}, "lu_di_bawah_vo": 20, "fade_masuk_s": 3.0, "fade_keluar_s": 3.0, "loop": True},
    {"id": "p02", "trek": "bgm02", "mulai": {"t_s": 42.0}, "selesai": {"t_s": 84.0},
     "lu_di_bawah_vo": 21, "fade_masuk_s": 2.0, "fade_keluar_s": 2.0, "loop": True},
    {"id": "p03", "trek": "bgm03", "mulai": {"t_s": 84.0}, "selesai": {"t_s": 126.0},
     "lu_di_bawah_vo": 19, "fade_masuk_s": 2.0, "fade_keluar_s": 2.0, "loop": False},
    {"id": "p04", "trek": "bgm04", "mulai": {"t_s": 126.0}, "selesai": {"t_s": 170.0},
     "lu_di_bawah_vo": 22, "fade_masuk_s": 2.0, "fade_keluar_s": 1.0, "loop": True},
    {"id": "p05-lintas-batas", "trek": "bgm05", "mulai": {"t_s": 170.0}, "selesai": {"t_s": 195.0},
     "lu_di_bawah_vo": 18, "fade_masuk_s": 1.0, "fade_keluar_s": 2.0, "loop": False},
    {"id": "p06", "trek": "bgm06", "mulai": {"t_s": 195.0}, "selesai": {"t_s": 237.0},
     "lu_di_bawah_vo": 20, "fade_masuk_s": 2.0, "fade_keluar_s": 2.0, "loop": True},
    {"id": "p07", "trek": "bgm07", "mulai": {"t_s": 237.0}, "selesai": {"t_s": 270.0},
     "lu_di_bawah_vo": 21, "fade_masuk_s": 2.0, "fade_keluar_s": 2.0, "loop": False},
    {"id": "p08", "trek": "bgm01", "mulai": {"t_s": 270.0}, "selesai": {"t_s": 300.0},
     "lu_di_bawah_vo": 20, "fade_masuk_s": 2.0, "fade_keluar_s": 2.0, "loop": True},
    {"id": "p09", "trek": "bgm03", "mulai": {"t_s": 300.0}, "selesai": {"t_s": 335.0},
     "lu_di_bawah_vo": 19, "fade_masuk_s": 2.0, "fade_keluar_s": 2.0, "loop": True},
    {"id": "p10", "trek": "bgm02", "mulai": {"t_s": 335.0}, "selesai": {"baris": "V051", "tepi": "akhir", "offset_s": 0.0},
     "lu_di_bawah_vo": 22, "fade_masuk_s": 2.0, "fade_keluar_s": 3.0, "loop": True},
]
doc = {"skema": "bgm-penempatan/1",
       "episode": "UJI S1+S2 PLACEHOLDER — bukan penempatan episode sungguhan",
       "placeholder": True, "trek": trek, "penempatan": penempatan}
json.dump(doc, open(os.path.join(BASE, "bgm-penempatan-PLACEHOLDER-s1s2.json"), "w"),
          indent=1, ensure_ascii=False)

SFXDIR = os.path.expanduser("~/workspace/map-collage/sfx")
def sfx_doc(cues):
    aset = {}
    for nama in sorted({c[1] for c in cues}):
        aset[nama] = {"berkas": os.path.join(SFXDIR, nama + ".wav"),
                      "placeholder": True}
    return {"skema": "sfx-cues/1", "fps": 30, "aset": aset,
            "cues": [{"id": f"c{i+1}", "frame": f, "aset": a, "gain_db": g}
                     for i, (f, a, g) in enumerate(cues)]}

# Cue frame = lokal segmen (alat menambah offset segmen).
json.dump(sfx_doc([(30, "slap", -6), (900, "whoosh", -8), (2700, "tick", -6),
                   (4200, "marker", -8), (5350, "whoosh", -10)]),
          open(os.path.join(BASE, "sfx-cues-PLACEHOLDER-segmen-01.json"), "w"), indent=1)
json.dump(sfx_doc([(30, "whoosh", -10), (1500, "peel", -8), (3000, "type", -6),
                   (4500, "slap", -6)]),
          open(os.path.join(BASE, "sfx-cues-PLACEHOLDER-segmen-02.json"), "w"), indent=1)
print("aset + JSON placeholder siap di", BASE)
print("baris manifest:", len(baris), "V001", baris[0], "V027", [b for b in baris if b['baris']=='V027'], "V051", [b for b in baris if b['baris']=='V051'])
