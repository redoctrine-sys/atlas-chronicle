#!/usr/bin/env python3
"""Bangun segmen-01.srt verbatim dari subtitle.cues plan segmen (39 cue).

Satu cue SRT per cue plan, nomor urut global, waktu mulai/selesai apa adanya,
teks per baris apa adanya (tanpa normalisasi). Dipakai cek_subtitle mode --srt.
"""
import json

PLAN = '../segmen-01/shot-plan-segmen-01.json'
OUT = '../segmen-01/segmen-01.srt'


def fmt(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f'{h:02d}:{m:02d}:{s:02d},{ms:03d}'


p = json.load(open(PLAN))
cues = []
for sh in p['shots']:
    for c in (sh.get('subtitle') or {}).get('cues', []):
        cues.append(c)
cues.sort(key=lambda c: c['mulai_s'])
assert len(cues) == 39, len(cues)
with open(OUT, 'w') as f:
    for i, c in enumerate(cues, 1):
        f.write(f'{i}\n{fmt(c["mulai_s"])} --> {fmt(c["selesai_s"])}\n')
        f.write('\n'.join(c['teks']) + '\n\n')
print(f'{len(cues)} cue -> {OUT}')
