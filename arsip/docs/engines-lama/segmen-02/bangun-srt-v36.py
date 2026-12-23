import json,sys
seg=sys.argv[1]; out=sys.argv[2]
p=json.load(open(f'../segmen-{seg}/shot-plan-segmen-{seg}.json'))
cues=[c for sh in p['shots'] for c in sh['subtitle']['cues']]
cues.sort(key=lambda c:c['mulai_s'])
def fmt(t):
 ms=int(round(t*1000)); h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); s,ms=divmod(ms,1000)
 return f'{h:02d}:{m:02d}:{s:02d},{ms:03d}'
with open(out,'w') as f:
 for i,c in enumerate(cues,1):
  f.write(f'{i}\n{fmt(c["mulai_s"])} --> {fmt(c["selesai_s"])}\n'+'\n'.join(c['teks'])+'\n\n')
print(len(cues),'cue ->',out)
