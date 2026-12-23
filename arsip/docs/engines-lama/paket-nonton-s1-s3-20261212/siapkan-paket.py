#!/usr/bin/env python3
"""Siapkan JSON paket nonton S1-S3 bersuara (ANIMATIC, tanpa tirai/pengumum).

BGM: penempatan p01-p03 dari audio-final/bgm-penempatan-episode.json,
offset tirai -4,0 dtk dicabut karena tirai belum terintegrasi.
SFX: cue momen kunci sfx_cues.json dikunci ulang ke shot plan (pin, rewind,
marker awal S3) + slap panel tiap sfx_popup + wash-sapu tiap wash pertama,
gain aman -18..-14 dB, variasi pitch per cue. Cue tirai tidak dipakai.
"""
import copy, json, os

BASE = os.path.expanduser("~/workspace/produksi-1204")
OUT = os.path.join(BASE, "paket-nonton-s1-s3-20261212")
FPS = 30
# Offset frame terukur: S1 5394 frame, S2 5320 frame (manifest uji mix).
OFFSETS = {1: 0, 2: 5394, 3: 5394 + 5320}

plans = {}
baris = []
for seg in (1, 2, 3):
    plan = json.load(open(os.path.join(
        BASE, f"segmen-0{seg}/shot-plan-segmen-0{seg}.json")))
    plans[seg] = plan
    off = OFFSETS[seg] / FPS
    for s in plan["shots"]:
        for b in s["baris"]:
            baris.append({"baris": b,
                          "t_mulai_s": round(off + s["t_mulai_s"], 3),
                          "durasi_s": round(s["t_selesai_s"] - s["t_mulai_s"], 3)})
json.dump({"baris": baris, "catatan": "offset frame S1=0 S2=5394 S3=10714 @30fps; tanpa tirai/pengumum fase"},
          open(os.path.join(OUT, "vo-manifest-episode-s1s3.json"), "w"),
          indent=1, ensure_ascii=False)

bgm = json.load(open(os.path.join(BASE, "audio-final/bgm-penempatan-episode.json")))
penempatan = []
for p in bgm["penempatan"][:3]:
    q = copy.deepcopy(p)
    if q["mulai"].get("offset_s", 0) < 0:
        q["mulai"]["offset_s"] = 0.0
        q["catatan"] = (q.get("catatan", "") +
                        " | PAKET NONTON: offset tirai -4,0 dicabut, tirai belum terintegrasi").strip(" |")
    penempatan.append(q)
doc = {"skema": "bgm-penempatan/1",
       "cakupan": "paket nonton S1-S3 ANIMATIC (parsial, p01-p03 dari penempatan episode)",
       "placeholder": False, "trek": bgm["trek"], "penempatan": penempatan}
json.dump(doc, open(os.path.join(OUT, "bgm-penempatan-s1s3.json"), "w"),
          indent=1, ensure_ascii=False)

sfx_src = json.load(open(os.path.join(BASE, "audio-final/sfx_cues.json")))
PITCH = [-0.35, 0.0, 0.30, -0.20, 0.45, -0.50, 0.15]
GAIN_SLAP = [-15, -16, -14, -16, -15, -17, -16]
ringkasan = {}
for seg in (1, 2, 3):
    cues = []
    n_slap = 0
    for s in plans[seg]["shots"]:
        mt = s["mt"]
        if mt.get("sfx_popup"):
            t = max(0.0, s["t_mulai_s"] + s.get("onset_s", 0.1) - 0.20)
            cues.append({"id": f"s{seg}-{s['id']}-slap",
                         "frame": int(round(t * FPS)), "aset": "slap-panel",
                         "gain_db": GAIN_SLAP[n_slap % len(GAIN_SLAP)],
                         "pitch_semitones": PITCH[n_slap % len(PITCH)],
                         "jangkar": f"panel {s['baris'][0]} masuk (onset-0,20)"})
            n_slap += 1
        wash = mt.get("wash")
        if wash:
            cues.append({"id": f"s{seg}-{s['id']}-wash",
                         "frame": int(round(wash["mulai_s"] * FPS)),
                         "aset": "wash-sapu", "gain_db": -18,
                         "pitch_semitones": 0.0,
                         "jangkar": f"wash pertama {s['baris'][0]} menyapu"})
    if seg == 1:
        cues.append({"id": "k03-pin", "frame": 150, "aset": "pin-konstantinopel",
                     "gain_db": -16, "pitch_semitones": 0.0,
                     "jangkar": "pin jangkar Konstantinopel pertama (k03 sfx_cues.json)"})
        v013 = [s for s in plans[1]["shots"] if s["baris"] == ["V013"]][0]
        cues.append({"id": "k05-rewind", "frame": int(round(v013["t_mulai_s"] * FPS)),
                     "aset": "rewind-1198", "gain_db": -14,
                     "pitch_semitones": 0.0,
                     "jangkar": "V013 putar balik ke 1198 (k05, dikunci ulang dari shot plan)"})
        for sid in ("SH004", "SH012"):
            s = [x for x in plans[1]["shots"] if x["id"] == sid][0]
            cues.append({"id": f"s1-{sid}-zoom",
                         "frame": int(round(s["t_mulai_s"] * FPS)),
                         "aset": "zoom-peta", "gain_db": -18,
                         "pitch_semitones": 0.0,
                         "jangkar": f"zoom keluar ke dunia {s['baris'][0]}"})
    if seg == 3:
        cues.append({"id": "k07-marker-s3", "frame": 0, "aset": "marker-titik",
                     "gain_db": -16, "pitch_semitones": 0.0,
                     "jangkar": "awal S3 jendela dunia (k07, frame lokal 0)"})
    cues.sort(key=lambda c: c["frame"])
    aset = {nama: sfx_src["aset"][nama]
            for nama in sorted({c["aset"] for c in cues})}
    out = {"skema": "sfx-cues/1", "fps": FPS, "placeholder": False,
           "catatan": "Paket nonton S1-S3 ANIMATIC: cue dikunci dari shot plan; cue tirai sfx_cues.json tidak dipakai (tirai belum terintegrasi); gain -18..-14 dB; pitch bervariasi per slap.",
           "aset": aset, "cues": cues}
    json.dump(out, open(os.path.join(OUT, f"sfx-cues-segmen-0{seg}.json"), "w"),
              indent=1, ensure_ascii=False)
    ringkasan[seg] = {"cues": len(cues), "slap": n_slap,
                      "aset": sorted(aset)}
print(json.dumps({"baris": len(baris), "penempatan": [p["id"] for p in penempatan],
                  "sfx": ringkasan}, indent=1, ensure_ascii=False))
