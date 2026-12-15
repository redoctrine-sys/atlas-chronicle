import json
from pathlib import Path
D=Path('../../segmen-01/final-v36')
plan=json.loads((D/'shot-plan-segmen-01-final-v36.json').read_text())
def ts(s): return f"{int(s//3600):02d}:{int(s%3600//60):02d}:{s%60:06.3f}".replace('.',',')
cues=[]
for sh in plan['shots']:
 for c in sh['subtitle']['cues']: cues.append((c['mulai_s'],c['selesai_s'],c['teks']))
cues.sort()
(D/'segmen-01-final-v36.srt').write_text("\n".join(f"{i}\n{ts(a)} --> {ts(b)}\n"+"\n".join(t)+"\n" for i,(a,b,t) in enumerate(cues,1)))
print('srt cues',len(cues))
