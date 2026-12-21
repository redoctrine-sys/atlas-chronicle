#!/usr/bin/env python3
"""Rekam V007a sisipan prolog Song/Jin, izin Skipper 2026-12-12 23:56.
Metode persis vo-v3.6/rekam-v36.py: Helio avocado_v2:MAI_03 speed 92,
peak -1,0 dBFS, WAV 24kHz mono 16-bit, retry 1x."""
import hashlib, json, re, subprocess, wave
from pathlib import Path
BASE = Path.home()/"workspace"/"produksi-1204"/"vo-v3.6"
TEKS = "And farther east, Song China was choosing war against the Jin."
def peak_dbfs(p):
    r=subprocess.run(["ffmpeg","-hide_banner","-i",str(p),"-af","volumedetect","-f","null","-"],capture_output=True,text=True)
    for line in r.stderr.splitlines():
        if "max_volume" in line: return float(line.split("max_volume:")[1].split(" dB")[0].strip())
final=BASE/"V007a.wav"; raw=BASE/".tmp-V007a.wav"
ok=False
for attempt in (1,2):
    if raw.exists(): raw.unlink()
    r=subprocess.run(["/opt/hatch/bin/tts","speak","--text-stdin","--voice","avocado_v2:MAI_03","--language","en","--format","wav","--speed","92","--output",str(raw)],input=TEKS.encode(),capture_output=True,timeout=180)
    good=False
    if r.returncode==0:
        try: good=json.loads(r.stdout.decode("utf-8","replace")).get("ok") is True
        except Exception: good=raw.exists() and raw.stat().st_size>1000
    print("attempt",attempt,"tts ok",good, r.stdout[:200], r.stderr[:200],flush=True)
    if not good: continue
    mx=peak_dbfs(raw); gain=round(-1.0-mx,2)
    r2=subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-i",str(raw),"-af",f"volume={gain}dB","-ar","24000","-ac","1","-sample_fmt","s16",str(final)],capture_output=True,text=True)
    if r2.returncode==0: ok=True; break
if raw.exists(): raw.unlink()
assert ok, "TTS gagal 2x"
with wave.open(str(final),"rb") as w:
    assert w.getframerate()==24000 and w.getnchannels()==1 and w.getsampwidth()==2
    dur=round(w.getnframes()/w.getframerate(),3)
r=subprocess.run(["ffmpeg","-hide_banner","-i",str(final),"-af","silencedetect=noise=-45dB:d=0.05","-f","null","-"],capture_output=True,text=True)
mulai=[float(x) for x in re.findall(r"silence_start: ([\d.]+)",r.stderr)]
akhir=[float(x) for x in re.findall(r"silence_end: ([\d.]+)",r.stderr)]
onset=round(akhir[0],3) if (mulai and mulai[0]<0.05 and akhir) else 0.0
akhir_bicara=round(mulai[-1],3) if (mulai and mulai[-1]>onset and dur-mulai[-1]<1.0) else dur
rec={"berkas":"V007a.wav","teks":TEKS,"sesudah":"V007","sebelum":"V008","segmen":"S1","status":"ok","percobaan":attempt,"speed":92,"gain_db":gain,"durasi_dtk":dur,"onset_dtk":onset,"akhir_bicara_dtk":akhir_bicara,"peak_dbfs":peak_dbfs(final),"sha256":hashlib.sha256(final.read_bytes()).hexdigest(),"catatan":"sisipan prolog Song/Jin izin Skipper 2026-12-12 23:56, render final S1"}
print(json.dumps(rec,ensure_ascii=False))
# manifest-v36.json: tambah entri bila belum ada
mp=BASE/"manifest-v36.json"; man=json.loads(mp.read_text())
man["baris"]=[b for b in man["baris"] if b["berkas"]!="V007a.wav"]+[rec]
mp.write_text(json.dumps(man,ensure_ascii=False,indent=2)+"\n")
with open(BASE/"rekam-v36.log","a") as f: f.write(json.dumps(rec,ensure_ascii=False)+"\n")
(Path.home()/"workspace/produksi-1204/segmen-01/final-v36/v007a.json").write_text(json.dumps(rec,ensure_ascii=False,indent=1))
