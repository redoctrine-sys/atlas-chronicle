#!/usr/bin/env python3
import hashlib, json, re, subprocess, wave, statistics
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
BASE=Path.home()/"workspace/produksi-1204"; OUT=BASE/"vo-blok11-21-20261215"
NASKAH=BASE/"naskah/naskah-1204-v3.19.11-stage.md"
TTS="/opt/hatch/bin/tts"; VOICE="avocado_v2:MAI_03"; SPEED=92
WORD=re.compile(r"[^\W_]+(?:['’-][^\W_]+)*")
CHANGED={"P07","P11","B3-02","B4-03","B4-08","B4-09","B4-11","B4-12","B5-02","B5-12","B9-09"}
rows=[]; blok=None
for line in NASKAH.read_text(encoding="utf-8").splitlines():
    if line.startswith("## Lampiran"): break
    if line.startswith("### "): blok=line[4:].strip(); continue
    m=re.match(r"^- \*\*([A-Z]\d+(?:-\d+)?)\*\* \[TAHUN: [^\]]+\] — (.+)$",line)
    if not m: continue
    code,teks=m.group(1),m.group(2).strip()
    teks=re.sub(r"\s*\[(?:NAPAS|TIRAI)[^\]]*\]\s*"," ",teks).strip()
    if code in CHANGED or re.match(r"B(1[1-9]|2[01])-\d+$",code):
        rows.append({"id":code,"blok":blok,"teks":teks,"kata_kanon":len(WORD.findall(teks))})
assert len(rows)==201, len(rows)
assert len({r["id"] for r in rows})==201
for i,r in enumerate(rows): r["_idx"]=i
def sha(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for c in iter(lambda:f.read(1<<20),b""): h.update(c)
    return h.hexdigest()
def peak(p):
    r=subprocess.run(["ffmpeg","-hide_banner","-i",str(p),"-af","volumedetect","-f","null","-"],capture_output=True,text=True)
    for l in r.stderr.splitlines():
        if "max_volume" in l: return float(l.split("max_volume:")[1].split(" dB")[0])
def onset(p,dur):
    r=subprocess.run(["ffmpeg","-hide_banner","-i",str(p),"-af","silencedetect=noise=-45dB:d=0.05","-f","null","-"],capture_output=True,text=True)
    s=[float(x) for x in re.findall(r"silence_start: ([\d.]+)",r.stderr)]
    e=[float(x) for x in re.findall(r"silence_end: ([\d.]+)",r.stderr)]
    on=e[0] if e and s and s[0]<0.05 else 0.0
    akhir=s[-1] if s and s[-1]>on and (not e or e[-1]<=s[-1]) else dur
    return round(on,3),round(akhir,3)
CACHE=OUT/".cache"; CACHE.mkdir(exist_ok=True)
def rekam(r):
    final=OUT/f"{r['id']}.wav"; cf=CACHE/f"{r['id']}.json"
    if final.exists() and cf.exists():
        rec=json.loads(cf.read_text())
        if rec.get("status")=="ok" and rec.get("sha256")==sha(final) and rec.get("teks")==r["teks"]:
            rec["_idx"]=r["_idx"]; return rec
    raw=OUT/f".tmp-{r['id']}.wav"
    for attempt in (1,2,3):
        if raw.exists(): raw.unlink()
        try:
            p=subprocess.run([TTS,"speak","--text-stdin","--voice",VOICE,"--language","en","--format","wav","--speed",str(SPEED),"--output",str(raw)],input=r["teks"].encode(),capture_output=True,timeout=240)
            ok=p.returncode==0 and raw.exists() and raw.stat().st_size>1000
        except subprocess.TimeoutExpired: ok=False
        if ok:
            mx=peak(raw); gain=round(-1.0-mx,2) if mx is not None else 0.0
            q=subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-i",str(raw),"-af",f"volume={gain}dB","-ar","24000","-ac","1","-sample_fmt","s16",str(final)],capture_output=True,text=True)
            if q.returncode==0:
                raw.unlink()
                with wave.open(str(final),"rb") as w:
                    assert w.getframerate()==24000 and w.getnchannels()==1 and w.getsampwidth()==2
                    dur=w.getnframes()/w.getframerate()
                on,ak=onset(final,dur)
                rec={"id":r["id"],"blok":r["blok"],"teks":r["teks"],"file":f"{r['id']}.wav","durasi_dtk":round(dur,3),"onset_dtk":on,"akhir_bicara_dtk":ak,"speed":SPEED,"kata_kanon":r["kata_kanon"],"laju_naskah_kata_per_dtk":round(r["kata_kanon"]/dur,3),"percobaan":attempt,"gain_db":gain,"sha256":sha(final),"status":"ok"}
                cf.write_text(json.dumps(rec,ensure_ascii=False,indent=1))
                rec["_idx"]=r["_idx"]; return rec
    if raw.exists(): raw.unlink()
    return {"id":r["id"],"blok":r["blok"],"teks":r["teks"],"file":None,"durasi_dtk":None,"speed":SPEED,"kata_kanon":r["kata_kanon"],"percobaan":3,"status":"GAGAL","_idx":r["_idx"]}
hasil=[]
with ThreadPoolExecutor(max_workers=3) as ex:
    futs={ex.submit(rekam,r):r for r in rows}
    for n,f in enumerate(as_completed(futs),1):
        rec=f.result(); hasil.append(rec)
        if n%25==0 or rec["status"]!="ok": print(f"{n}/201 {rec['id']} {rec['status']}",flush=True)
hasil.sort(key=lambda r:r["_idx"])
for r in hasil: r.pop("_idx")
ok=[r for r in hasil if r["status"]=="ok"]
kata=sum(r["kata_kanon"] for r in hasil); bicara=round(sum(r["durasi_dtk"] or 0 for r in ok),3)
manifest={"tanggal":"2026-12-15","tugas":"VO Helio Blok 11-21 + 11 baris berubah prolog-Blok10, naskah terkunci v3.19.11","naskah":"naskah/naskah-1204-v3.19.11-stage.md","suara":"Helio avocado_v2:MAI_03","bahasa":"en","speed":92,"format":"WAV 24 kHz mono 16-bit, peak -1,0 dBFS","catatan_teks":"Teks verbatim; [TAHUN]/[NAPAS] tidak dikirim ke TTS; angka tahun verbatim digit (konvensi vo-v3197-baru)","agregat":{"jumlah_baris":len(hasil),"sukses":len(ok),"gagal":[r["id"] for r in hasil if r["status"]!="ok"],"kata_kanon":kata,"durasi_bicara_dtk":bicara,"laju_naskah_kata_per_dtk":round(kata/bicara,3) if bicara else None,"median_laju_per_baris":round(statistics.median([r["laju_naskah_kata_per_dtk"] for r in ok]),3) if ok else None},"baris":hasil}
(OUT/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=1))
print(json.dumps(manifest["agregat"],ensure_ascii=False))
