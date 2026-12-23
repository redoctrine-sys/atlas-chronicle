#!/usr/bin/env python3
"""Verifikasi uji mix S1+S2: korelasi VO, kontinuitas batas, stem, cue."""
import json, os, subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import correlate

BASE = os.path.expanduser("~/workspace/produksi-1204/uji-mix-s1s2-20261212")
SR = 48000
hasil = {}

def baca(path):
    sr, x = wavfile.read(path)
    assert sr == SR, (path, sr)
    if x.dtype == np.int16:
        x = x.astype(np.float64) / 32768
    else:
        x = x.astype(np.float64)
    return x[:, 0] if x.ndim == 2 else x

def lag_korelasi(ref, uji, t0, dur=10.0, cari=0.5):
    """Lag (sampel) uji terhadap ref pada jendela t0; positif = uji telat."""
    a = ref[int(t0 * SR):int((t0 + dur) * SR)]
    b = uji[int((t0 - cari) * SR):int((t0 + dur + cari) * SR)]
    a = a - a.mean(); b = b - b.mean()
    c = correlate(b, a, mode="valid")
    k = int(np.argmax(c))
    r = c[k] / (np.linalg.norm(a) * np.linalg.norm(b[k:k + len(a)]) + 1e-12)
    return k - int(cari * SR), float(r)

for seg, vo_src in ((1, "segmen-01/render/segmen-01-v10_vo.wav"),
                    (2, "segmen-02/render/segmen-02-v5_vo.wav")):
    ref = baca(os.path.expanduser("~/workspace/produksi-1204/" + vo_src))
    stem = baca(f"{BASE}/keluaran/stems-segmen-0{seg}/vo.wav")
    lags = [lag_korelasi(ref, stem, t) for t in (20.0, 80.0, 140.0)]
    hasil[f"korelasi_stem_vo_s{seg}"] = [
        {"t_s": t, "lag_sampel": int(l), "lag_ms": round(l / SR * 1000, 3),
         "r": round(r, 5)} for t, (l, r) in zip((20, 80, 140), lags)]
    # audio mp4 akhir (decode AAC ke wav sementara)
    tmp = f"{BASE}/diagnosis/audio-akhir-s{seg}.wav"
    subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-y", "-v", "error",
                    "-i", f"{BASE}/keluaran/uji-mix-segmen-0{seg}-PLACEHOLDER_ANIMATIC.mp4",
                    "-map", "0:a:0", "-c:a", "pcm_f32le", tmp], check=True)
    akhir = baca(tmp)
    lags = [lag_korelasi(ref, akhir, t) for t in (20.0, 80.0, 140.0)]
    hasil[f"korelasi_mp4_vo_s{seg}"] = [
        {"t_s": t, "lag_sampel": int(l), "lag_ms": round(l / SR * 1000, 3),
         "r": round(r, 5)} for t, (l, r) in zip((20, 80, 140), lags)]
    os.remove(tmp)

# Stem: puncak + RMS; BGM per penempatan (RMS jendela tengah)
for seg in (1, 2):
    hasil[f"stem_s{seg}"] = {}
    for nama in ("vo", "bgm", "sfx", "room"):
        sr, x = wavfile.read(f"{BASE}/keluaran/stems-segmen-0{seg}/{nama}.wav")
        x = x.astype(np.float64)
        hasil[f"stem_s{seg}"][nama] = {
            "sampel": int(len(x)), "durasi_s": round(len(x) / SR, 3),
            "puncak_dBFS": round(float(20 * np.log10(np.max(np.abs(x)) + 1e-12)), 2),
            "rms_dBFS": round(float(20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)), 2)}

# Kontinuitas BGM melintasi batas: ekor stem S1 vs kepala stem S2
_, b1 = wavfile.read(f"{BASE}/keluaran/stems-segmen-01/bgm.wav")
_, b2 = wavfile.read(f"{BASE}/keluaran/stems-segmen-02/bgm.wav")
b1 = b1.astype(np.float64); b2 = b2.astype(np.float64)
ekor = b1[-SR // 2:]; kepala = b2[:SR // 2]
lompat_batas = float(np.max(np.abs(kepala[0] - ekor[-1])))
lompat_internal = float(np.max(np.abs(np.diff(np.concatenate([ekor, kepala]), axis=0))))
hasil["kontinuitas_bgm_batas"] = {
    "rms_ekor_s1_0.5s_dBFS": round(float(20 * np.log10(np.sqrt(np.mean(ekor ** 2)))), 2),
    "rms_kepala_s2_0.5s_dBFS": round(float(20 * np.log10(np.sqrt(np.mean(kepala ** 2)))), 2),
    "lompat_sampel_di_batas": lompat_batas,
    "lompat_internal_maks_1s": lompat_internal,
    "celah_sunyi": bool(np.sqrt(np.mean(ekor ** 2)) < 1e-5 or np.sqrt(np.mean(kepala ** 2)) < 1e-5)}

# Cue SFX: energi stem pada frame cue vs sebelum cue
for seg in (1, 2):
    doc = json.load(open(f"{BASE}/sfx-cues-PLACEHOLDER-segmen-0{seg}-v2.json"))
    _, s = wavfile.read(f"{BASE}/keluaran/stems-segmen-0{seg}/sfx.wav")
    s = np.max(np.abs(s.astype(np.float64)), axis=1)
    baris = []
    for c in doc["cues"]:
        a = int(c["frame"] / 30 * SR)
        baris.append({"frame": c["frame"], "aset": c["aset"],
                      "puncak_0.2s_sesudah": round(float(s[a:a + SR // 5].max()), 4),
                      "puncak_0.2s_sebelum": round(float(s[max(0, a - SR // 5):a].max()) if a else 0.0, 4)})
    hasil[f"cue_sfx_s{seg}"] = baris

print(json.dumps(hasil, indent=1, ensure_ascii=False))
json.dump(hasil, open(f"{BASE}/log/verifikasi.json", "w"), indent=1, ensure_ascii=False)
