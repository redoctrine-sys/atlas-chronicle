import re, wave, glob, os, json, textwrap
BASE='..'
script=open(f'{BASE}/naskah/naskah-1204-v3.6-padat.md').read()
lines=[]
for m in re.finditer(r'^- \*\*(V\d+[a-z]?)\*\* \[[^\]]*\] — (.+)$', script, re.M):
    lines.append([m.group(1), m.group(2).strip()])
# mandatory reorder V118 -> V119 -> V118a
ids=[l[0] for l in lines]
if 'V118a' in ids and 'V119' in ids:
    i118a=ids.index('V118a'); item=lines.pop(i118a)
    ids=[l[0] for l in lines]; lines.insert(ids.index('V119')+1, item)
# find wav durations
wav={}
for pat in ['vo-v3.6/*.wav','vo-jembatan/*.wav','vo-v3.5/*.wav','segmen-*/vo/*.wav','segmen-*/vo-v36/*.wav','vo/*.wav']:
    for f in glob.glob(f'{BASE}/{pat}'):
        name=os.path.basename(f)[:-4]
        if name not in wav:
            try:
                w=wave.open(f); wav[name]=(w.getnframes()/w.getframerate(), f)
            except Exception: pass
PENDING={'V053','V065','V115','V186'}
TAIL=0.637
# rate estimate from measured
rates=[len(t)/wav[i][0] for i,t in lines if i in wav]
rate=sorted(rates)[len(rates)//2]
print('lines',len(lines),'measured',sum(1 for i,_ in lines if i in wav),'median chars/s',round(rate,2))
missing=[i for i,_ in lines if i not in wav]
print('missing VO:',missing)

def chunks(text):
    # split into <=72 char chunks at clause boundaries
    parts=re.split(r'(?<=[.;:!?])\s+|(?<=—)\s+', text)
    out=[]; cur=''
    for p in parts:
        if len(cur)+len(p)+1<=72: cur=(cur+' '+p).strip()
        else:
            if cur: out.append(cur)
            while len(p)>72:
                cut=p.rfind(' ',0,72); out.append(p[:cut]); p=p[cut+1:]
            cur=p
    if cur: out.append(cur)
    # merge tiny tail
    if len(out)>1 and len(out[-1])<28 and len(out[-2])+len(out[-1])<=80 and any(len(' '.join((out[-2]+' '+out[-1]).split()[:i]))<=42 and len(' '.join((out[-2]+' '+out[-1]).split()[i:]))<=42 for i in range(1,len((out[-2]+' '+out[-1]).split()))):
        out[-2]=out[-2]+' '+out[-1]; out.pop()
    return out

def wrap2(text):
    if len(text)<=42: return text
    words=text.split(); best=None
    for i in range(1,len(words)):
        a=' '.join(words[:i]); b=' '.join(words[i:])
        if len(a)<=42 and len(b)<=42:
            d=max(len(a),len(b))
            if best is None or d<best[0]: best=(d,a,b)
    return best[1]+'\n'+best[2] if best else text

cues=[]; t=0.0; notes=[]
def add_cues(text, start, dur, tag):
    ch=chunks(text); total=sum(len(c) for c in ch); ct=start
    for c in ch:
        d=max(1.0, min(7.0, dur*len(c)/total))
        cues.append((ct, ct+d, wrap2(c), tag))
        ct+=d
    return ct

# PROLOG curtain 4.0 at start, no announcer
notes.append((0.0,'TIRAI PROLOG 4,0 dtk (tanpa VO)'))
t=4.0
ann={'V013':('PRE FALL','Before the fall, the old world still held its breath.',4.159,1.2),
     'V091':('THE FALL','Now the fall itself — and far beyond these walls, the world was already changing.',None,1.6),
     'V138':('POST FALL','After the fall, victory itself began to exact its price.',5.272,1.4)}
# THE FALL new recording duration
w=wave.open(f'{BASE}/vo-v3.6/THE-FALL.wav'); ann['V091']=(ann['V091'][0],ann['V091'][1],w.getnframes()/w.getframerate()-0.15,1.6)
chapter_marks={}
CH={'V001','V014','V045','V053','V065','V073','V082','V098a','V136','V166','V193','V219','V230'}
for vid,text in lines:
    if vid in ann:
        phase,atext,adur,pause=ann[vid]
        t-=TAIL  # sisipan menggantikan jeda ekor lama
        notes.append((t,f'TIRAI {phase} 4,0 dtk + napas 0,25 + pengumum + jeda dramatis {pause} dtk'))
        t+=4.0+0.25
        add_cues(atext,t,adur,'PENGUMUM '+phase)
        t+=adur+pause
    if vid in CH: chapter_marks[vid]=t
    dur=wav[vid][0] if vid in wav else len(text)/rate
    tag=vid+(' [MENUNGGU REKAM ULANG]' if vid in PENDING else '')+(' [durasi taksiran]' if vid not in wav else '')
    add_cues(text,t,dur,tag)
    t+=dur+TAIL
for i in range(len(cues)-1):
    if cues[i][1]>cues[i+1][0]: cues[i]=(cues[i][0],cues[i+1][0],cues[i][2],cues[i][3])
print('total s',round(t,1),'cues',len(cues))
print('chapters',{k:round(v,1) for k,v in chapter_marks.items()})
# validate
bad=[]
for s,e,txt,tag in cues:
    for ln in txt.split('\n'):
        if len(ln)>42: bad.append((tag,'line>42',ln))
    cps=len(txt.replace('\n',' '))/(e-s)
    if cps>20: bad.append((tag,'cps',round(cps,1)))
    if e-s<1.0 or e-s>7.0: bad.append((tag,'dur',round(e-s,2)))
ov=sum(1 for i in range(len(cues)-1) if cues[i][1]>cues[i+1][0]+1e-9)
print('overlaps',ov)
print('violations',len(bad),bad[:10])
def ts(x,srt=True):
    h=int(x//3600); m=int(x%3600//60); s=x%60
    return f"{h:02d}:{m:02d}:{s:06.3f}".replace('.',',' if srt else '.')
with open(f'{BASE}/perakitan-akhir/subtitle-1204-v36-kerangka.srt','w') as f:
    for i,(s,e,txt,tag) in enumerate(cues,1):
        f.write(f"{i}\n{ts(s)} --> {ts(e)}\n{txt}\n\n")
with open(f'{BASE}/perakitan-akhir/subtitle-1204-v36-kerangka.vtt','w') as f:
    f.write("WEBVTT\n\nNOTE Kerangka dari naskah v3.6 + durasi VO terukur; kunci ulang dari berkas final.\n\n")
    for s,e,txt,tag in cues:
        f.write(f"{ts(s,False)} --> {ts(e,False)}\n{txt}\n\n")
json.dump({'total_dtk':round(t,3),'cues':len(cues),'missing_vo':missing,'pending':sorted(PENDING),
 'chapter_marks_dtk':{k:round(v,3) for k,v in chapter_marks.items()},
 'notes':notes,'violations':bad}, open(f'{BASE}/perakitan-akhir/kerangka-srt-meta.json','w'), indent=1)
