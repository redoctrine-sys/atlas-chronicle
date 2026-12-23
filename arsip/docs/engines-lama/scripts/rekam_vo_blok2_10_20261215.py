#!/usr/bin/env python3
"""Rekam 77 baris VO Blok 2-10 yang belum sesuai teks terkunci v3.19.11.
Helio avocado_v2:MAI_03 speed 92, satu file per kode baris.
[Tahun]/[NAPAS] tidak dikirim ke TTS (teks baris saja)."""
import json, re, os, subprocess, wave, hashlib, statistics
BASE=os.path.expanduser('~/workspace/produksi-1204')
OUT=os.path.join(BASE,'vo-blok2-10-20261215'); os.makedirs(OUT,exist_ok=True)
plan=json.load(open(os.path.join(BASE,'shot_plan.json')))
codes=[c for c,_ in plan['vo_belum_ada']]
assert len(codes)==77, len(codes)
script=open(os.path.join(BASE,'naskah/naskah-1204-v3.19.11-stage.md')).read().split('## Lampiran A')[0]
texts={}; blok=None
for line in script.splitlines():
    m=re.match(r'^### Blok (\d+) — (.*)$',line)
    if m: blok=f"Blok {m.group(1)} — {m.group(2)}"
    m=re.match(r'^- \*\*([A-Z0-9\-]+)\*\* \[TAHUN: [^\]]+\] — (.*)$',line)
    if m: texts[m.group(1)]=(blok,m.group(2).strip())
missing=[c for c in codes if c not in texts]; assert not missing, missing

def peak(p):
    r=subprocess.run(['ffmpeg','-hide_banner','-i',p,'-af','volumedetect','-f','null','-'],capture_output=True,text=True)
    for l in r.stderr.splitlines():
        if 'max_volume' in l: return float(l.split('max_volume:')[1].split(' dB')[0])
def onset(p):
    r=subprocess.run(['ffmpeg','-hide_banner','-i',p,'-af','silencedetect=noise=-45dB:d=0.05','-f','null','-'],capture_output=True,text=True)
    m=re.search(r'silence_end: ([0-9.]+)',r.stderr)
    return round(float(m.group(1)),3) if m else 0.0
def sha(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()
WORD=re.compile(r"[^\W_]+(?:['’-][^\W_]+)*",re.UNICODE)

rows=[]; gagal=[]
for i,code in enumerate(codes,1):
    blok,teks=texts[code]; final=os.path.join(OUT,code+'.wav'); raw=os.path.join(OUT,'.tmp-'+code+'.wav')
    ok=False; gain=dur=None; attempt=0
    for attempt in (1,2):
        if os.path.exists(raw): os.unlink(raw)
        r=subprocess.run(['/opt/hatch/bin/tts','speak','--text-stdin','--voice','avocado_v2:MAI_03','--language','en','--format','wav','--speed','92','--output',raw],input=teks.encode(),capture_output=True,timeout=180)
        good=False
        if r.returncode==0:
            try: good=json.loads(r.stdout.decode('utf-8','replace')).get('ok') is True
            except Exception: good=os.path.exists(raw) and os.path.getsize(raw)>1000
        if good:
            mx=peak(raw)
            if mx is not None:
                gain=round(-1.0-mx,2)
                rr=subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',raw,'-af',f'volume={gain}dB',final],capture_output=True)
                if rr.returncode==0:
                    with wave.open(final) as w:
                        assert w.getframerate()==24000 and w.getnchannels()==1 and w.getsampwidth()==2
                        dur=round(w.getnframes()/w.getframerate(),3)
                    ok=True; break
        print(code,'percobaan',attempt,'gagal',flush=True)
    if os.path.exists(raw): os.unlink(raw)
    kata=len(WORD.findall(teks))
    if ok:
        rows.append(dict(id=code,blok=blok,teks=teks,file=code+'.wav',durasi_dtk=dur,onset_dtk=onset(final),akhir_bicara_dtk=dur,speed=92,kata_kanon=kata,laju_naskah_kata_per_dtk=round(kata/dur,3),percobaan=attempt,gain_db=gain,sha256=sha(final),status='ok'))
    else:
        gagal.append(code)
    if i%10==0 or i==len(codes): print(f'{i}/{len(codes)} ok={len(rows)} gagal={gagal}',flush=True)

tot=round(sum(r['durasi_dtk'] for r in rows),3); kata=sum(r['kata_kanon'] for r in rows)
man=dict(tanggal='2026-12-15',tugas='VO Helio 77 baris Blok 2-10 belum sesuai teks terkunci v3.19.11',naskah='naskah/naskah-1204-v3.19.11-stage.md',suara='Helio avocado_v2:MAI_03',bahasa='en',speed=92,format='WAV 24 kHz mono 16-bit, peak -1,0 dBFS',catatan_teks='Teks verbatim; [TAHUN]/[NAPAS] tidak dikirim ke TTS; angka tahun verbatim digit',agregat=dict(jumlah_baris=len(codes),sukses=len(rows),gagal=gagal,kata_kanon=kata,durasi_bicara_dtk=tot,laju_naskah_kata_per_dtk=round(kata/tot,3) if tot else None,median_laju_per_baris=round(statistics.median([r['laju_naskah_kata_per_dtk'] for r in rows]),3) if rows else None),baris=rows)
json.dump(man,open(os.path.join(OUT,'manifest.json'),'w'),ensure_ascii=False,indent=1)
print(json.dumps(man['agregat'],ensure_ascii=False))
