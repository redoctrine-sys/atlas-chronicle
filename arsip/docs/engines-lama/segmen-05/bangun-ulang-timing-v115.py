#!/usr/bin/env python3
"""Bangun ulang timing plan S5 v3.6 dari VO nyata V115 (tanpa render).

V115 direkam+disetujui Skipper 2026-12-12 (vo-v3.6/V115.wav, manifest
vo-v3.6/manifest-4-wajib.json). Plan lama memakai taksiran 14,4 dtk dan
WAV sengaja tidak ada di vo-v36/. Skrip ini: pasang symlink vo-v36/V115.wav
(konvensi V098a/V134), ukur durasi+onset (silencedetect -45dB, konvensi
bangun-plan-v36-s4s5.py), geser SH013 (durasi/subtitle/panel) dan semua
waktu absolut SH014-SH024 sebesar delta, perbarui manifest/onset/timeline/
env/label-detail-sha. Urutan V118->V119->V118a->V130 tidak disentuh.
Backup *.bak-pre-vo-nyata sekali. Idempoten: berhenti bila V115 sudah nyata.
"""
import hashlib, importlib.util, json, os, re, shutil, subprocess, sys, wave
from pathlib import Path

sys.dont_write_bytecode = True
WS = Path.home() / "workspace"
PROD = WS / "produksi-1204"
D = PROD / "segmen-05"
SRC = PROD / "vo-v3.6/V115.wav"

spec = importlib.util.spec_from_file_location(
    "bangun_rencana_segmen",
    WS / "redoctrine-video-skills/skills/story-and-shots/scripts/bangun_rencana_segmen.py")
B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)

plan_path = D / "shot-plan-segmen-05.json"
plan = json.loads(plan_path.read_text(encoding="utf-8"))
shots = plan["shots"]
i115 = next(i for i, s in enumerate(shots) if s["baris"] == ["V115"])
s115 = shots[i115]
if s115.get("onset_metode") != "taksiran-menunggu-rekam":
    print("V115 sudah VO nyata (onset_metode=%s); tidak ada yang diubah."
          % s115.get("onset_metode")); sys.exit(0)

# ukur WAV nyata
with wave.open(str(SRC), "rb") as w:
    dur_baru = round(w.getnframes() / w.getframerate(), 3)
out = subprocess.run(["ffmpeg", "-i", str(SRC), "-af",
                      "silencedetect=noise=-45dB:d=0.05", "-f", "null", "-"],
                     capture_output=True, text=True).stderr
m = re.search(r"silence_end: ([\d.]+)", out)
onset_baru = round(float(m.group(1)), 3) if m else 0.0
dur_lama, onset_lama = s115["durasi_wav_dtk"], s115["onset_s"]
delta = round(dur_baru - dur_lama, 3)
total_lama = plan["target_durasi"]
print("V115: taksiran %.3f/onset %.3f -> nyata %.3f/onset %.3f (delta %+.3f)"
      % (dur_lama, onset_lama, dur_baru, onset_baru, delta))

# backup sekali
for nama in ("shot-plan-segmen-05.json", "data-event-segmen-05.json",
             "env-segmen-05.sh", "label-dinamais-detail-segmen-05.json",
             "vo-v36/vo-manifest.json", "vo-v36/onset-terukur.json",
             "vo-v36/timeline-segmen-05.json"):
    src, bak = D / nama, D / (nama + ".bak-pre-vo-nyata")
    if src.exists() and not bak.exists():
        shutil.copy2(src, bak); print("backup", bak.relative_to(D))

# pasang WAV (symlink konvensi vo-v36/)
link = D / "vo-v36/V115.wav"
if link.is_symlink() or link.exists():
    link.unlink()
link.symlink_to(os.path.relpath(SRC, link.parent))
print("symlink vo-v36/V115.wav ->", os.readlink(link))

def geser(x):
    return round(x + delta, 3)

# SH013 V115: durasi/onset/subtitle/panel masuk (rumus builder plan)
s115["durasi_wav_dtk"] = dur_baru
s115["onset_s"] = onset_baru
s115["onset_metode"] = "silencedetect-terukur"
s115.pop("vo_status", None)
s115["durasi"] = geser(s115["durasi"])
s115["t_selesai_s"] = geser(s115["t_selesai_s"])
s115["subtitle"] = {"cues": B.build_cues(
    s115["teks"], dur_baru, s115["t_mulai_s"] + s115["jeda_pra_vo_dtk"],
    onset_baru, rentang_suara=True)}
pan115 = s115["event"]["panel"]
masuk_baru = round(s115["t_mulai_s"] + s115["jeda_pra_vo_dtk"] + onset_baru - 0.20, 3)
pan115["masuk_s"] = pan115["masuk_s_aktual"] = masuk_baru

# SH014-SH024: semua waktu absolut +delta
for s in shots[i115 + 1:]:
    s["t_mulai_s"] = geser(s["t_mulai_s"])
    s["t_selesai_s"] = geser(s["t_selesai_s"])
    s["mt"]["kamera"]["mulai_s"] = geser(s["mt"]["kamera"]["mulai_s"])
    if s["mt"].get("wash"):
        s["mt"]["wash"]["mulai_s"] = geser(s["mt"]["wash"]["mulai_s"])
    for pud in s["mt"].get("pudar") or []:
        pud["mulai_s"] = geser(pud["mulai_s"])
    for cue in s["subtitle"]["cues"]:
        cue["mulai_s"] = geser(cue["mulai_s"])
        cue["selesai_s"] = geser(cue["selesai_s"])
    if s.get("event"):
        p = s["event"]["panel"]
        p["masuk_s"] = geser(p["masuk_s"])
        p["masuk_s_aktual"] = geser(p["masuk_s_aktual"])

# panel ev_052 tampil/fase: sampai masuk panel berikutnya (rumus builder,
# tampil dibulatkan 0,1; tahan tetap 12)
nxt = next(s["event"]["panel"]["masuk_s_aktual"]
           for s in shots[i115 + 1:] if s.get("event"))
pan115["tampil_dtk"] = round(nxt - masuk_baru, 1)
pan115["fase_peta_dtk"] = round(pan115["tampil_dtk"] - pan115["tahan_dtk"], 1)
s115["mt"]["panel"]["fase_peta_dtk"] = pan115["fase_peta_dtk"]

plan["target_durasi"] = geser(plan["target_durasi"])
plan["durasi_bicara_dtk"] = geser(plan["durasi_bicara_dtk"])
catatan = ("2026-12-12 malam: V115 VO NYATA terpasang (vo-v3.6/V115.wav, "
           "disetujui Skipper; %.3f dtk, onset %.3f silencedetect) menggantikan "
           "taksiran %.1f dtk; timing SH013-SH024 dibangun ulang "
           "(bangun-ulang-timing-v115.py), total %.3f -> %.3f dtk. "
           "Urutan V118->V119->V118a->V130 tetap."
           % (dur_baru, onset_baru, dur_lama, total_lama, plan["target_durasi"]))
plan["skema_catatan"].append(catatan)

# cek konsistensi sebelum tulis
assert [s["baris"][0] for s in shots[15:19]] == ["V118", "V119", "V118a", "V130"]
for a, b in zip(shots, shots[1:]):
    assert a["t_selesai_s"] == b["t_mulai_s"], (a["id"], b["id"])
assert shots[-1]["t_selesai_s"] == plan["target_durasi"]
assert all((D / s["wav"]).exists() for s in shots), "WAV hilang"
plan_path.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
plan_sha = hashlib.sha256(plan_path.read_bytes()).hexdigest()

# manifest VO + onset + timeline
man_path = D / "vo-v36/vo-manifest.json"
man = json.loads(man_path.read_text(encoding="utf-8"))
man["naskah"] = "v3.6 (V115 VO nyata 2026-12-12)"
for u in man["unit"]:
    if u["id_baris"] == "V115":
        u.update(berkas="V115.wav", durasi_dtk=dur_baru, onset_s=onset_baru,
                 sumber="vo-v3.6")
        u.pop("status", None)
man_path.write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8")

ons_path = D / "vo-v36/onset-terukur.json"
ons = json.loads(ons_path.read_text(encoding="utf-8"))
for u in ons["unit"]:
    if u["id_baris"] == "V115":
        u["onset_s"] = onset_baru
ons_path.write_text(json.dumps(ons, ensure_ascii=False, indent=2), encoding="utf-8")

tl_path = D / "vo-v36/timeline-segmen-05.json"
tl = json.loads(tl_path.read_text(encoding="utf-8"))
for lid, v in tl["timeline"].items():
    if v["mulai_file"] > s115["t_mulai_s"]:
        v["mulai_file"] = geser(v["mulai_file"])
tl["total_segmen_dtk"] = geser(tl["total_segmen_dtk"])
tl_path.write_text(json.dumps(tl, ensure_ascii=False, indent=2), encoding="utf-8")

# env + label detail sha + catatan data-event
env_path = D / "env-segmen-05.sh"
env = env_path.read_text(encoding="utf-8")
env = re.sub(r"MC_T_END=[\d.]+", "MC_T_END=%.3f" % plan["target_durasi"], env)
env = ("# Env gerbang/render segmen 5 plan v3.6 (2026-12-12): total %.3f dtk, "
       "24 shot. V115 VO nyata terpasang.\n" % plan["target_durasi"]) + \
      "\n".join(l for l in env.splitlines() if not l.startswith("#")) + "\n"
env_path.write_text(env, encoding="utf-8")

det_path = D / "label-dinamais-detail-segmen-05.json"
det = json.loads(det_path.read_text(encoding="utf-8"))
det["shot_plan_sha256"] = plan_sha
det_path.write_text(json.dumps(det, ensure_ascii=False, indent=1), encoding="utf-8")

data_path = D / "data-event-segmen-05.json"
data = json.loads(data_path.read_text(encoding="utf-8"))
data["catatan"].append(catatan)
data_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

print("total %.3f -> %.3f dtk; bicara %.3f; plan sha256 %s"
      % (total_lama, plan["target_durasi"], plan["durasi_bicara_dtk"], plan_sha))
print("SH013 %.3f-%.3f durasi %.3f; panel ev_052 masuk %.3f tampil %.1f fase %.1f"
      % (s115["t_mulai_s"], s115["t_selesai_s"], s115["durasi"],
         masuk_baru, pan115["tampil_dtk"], pan115["fase_peta_dtk"]))
print("subtitle V115 cues:", json.dumps(s115["subtitle"]["cues"], ensure_ascii=False))
