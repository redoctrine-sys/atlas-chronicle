"""Assemble full episode: prolog + blocks 1-21 silent videos + credits card -> ONE video.
Generalizes assemble_episode.py (prolog + Block 1 only) to all blocks.
Audio is mixed per segment (VO + SFX + BGM clipped to the segment) to keep the
ffmpeg filter graph small, then concatenated and loudnormed once (two-pass).
    python tools/assemble_full_episode.py --assets <assets-00 tree, has shot_plan/vo/bgm-sfx>
        --render-dir <dir with prolog/ blokNN/ silent mp4s + reports>
        --credits-video <credits-silent.mp4> --credits-manifest <credits-manifest.json>
        --credits-description <description_credits.txt>
        --config configs/episode_audio_1204_full.json --out <dir>
Exit 0 = QA passed (loudness, true peak, A/V duration, no black at junctions)."""
import argparse, json, os, re, subprocess, sys
ap = argparse.ArgumentParser()
ap.add_argument('--assets', required=True); ap.add_argument('--render-dir', required=True)
ap.add_argument('--out', required=True)
ap.add_argument('--config', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'configs', 'episode_audio_1204_full.json'))
ap.add_argument('--credits-video'); ap.add_argument('--credits-description'); ap.add_argument('--credits-manifest')
a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
if a.credits_manifest:
    _g = subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'credits.py'),
                         'gate', '--manifest', a.credits_manifest, '--audio', a.config, '--final'] +
                        (['--description', a.credits_description] if a.credits_description else []),
                        capture_output=True, text=True); print(_g.stdout)
    if _g.returncode: sys.exit('credits gate FAILED: final render held')
C = json.load(open(a.config, encoding='utf8')); FPS = C['fps']; T = C['targets']
def run(cmd, **kw): return subprocess.run(cmd, capture_output=True, text=True, **kw)
def frames(v):
    r = run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0',
             '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', v]); return int(r.stdout.strip())
# segments: (block_no or 'credits', video path)
segs = [(0, os.path.join(a.render_dir, 'prolog', 'prolog-silent.mp4'))]
for n in range(1, 22):
    segs.append((n, os.path.join(a.render_dir, 'blok%02d' % n, 'blok%02d-silent.mp4' % n)))
if a.credits_video: segs.append(('credits', a.credits_video))
for n, v in segs:
    if not os.path.exists(v): sys.exit('missing segment video: %s' % v)
starts, durs = {}, {}
t = 0.0
for n, v in segs:
    d = frames(v) / FPS; starts[n] = t; durs[n] = d; t += d
DUR = t
plan = json.load(open(os.path.join(a.assets, 'shot_plan.json'), encoding='utf8'))
blk = {b['blok_nomor']: b for b in plan['blok']}
shot_local = {s['kode']: (b['blok_nomor'], s['offset_lokal_dtk'], s) for b in plan['blok'] for s in b['shots']}
def resolve(spec):
    m = re.fullmatch(r'(start|end|block|block_end|shot|shot_end)(?::([A-Za-z0-9-]+?))?(?:@([+-]\d+(?:\.\d+)?))?', spec.strip())
    if not m: sys.exit('bad anchor: ' + spec)
    kind, arg, off = m.group(1), m.group(2), float(m.group(3) or 0)
    if kind == 'start': x = 0.0
    elif kind == 'end': x = DUR
    elif kind == 'block': x = starts[int(arg)]
    elif kind == 'block_end': x = starts[int(arg)] + durs[int(arg)]
    else:
        n, loc, s = shot_local[arg]; x = starts[n] + loc
        if kind == 'shot_end': x += s['vo']['durasi_dtk'] + (s.get('jeda_sesudah_dtk') or 0)
    return x + off
# global event lists
vo = []  # (t, wav)
for b in plan['blok']:
    n = b['blok_nomor']
    if n not in C['blocks']: continue
    for s in b['shots']:
        w = os.path.join(a.assets, 'vo', s['kode'] + '.wav')
        if not os.path.exists(w): w = os.path.join(a.assets, s['vo']['file'])
        if not os.path.exists(w): sys.exit('VO missing: ' + s['kode'])
        vo.append((starts[n] + s['offset_lokal_dtk'], w))
SF = C['sfx']; sfx = []
pj = os.path.join(a.render_dir, 'prolog', 'sfx_events.json')
if os.path.exists(pj): sfx += [(e['t'], e['asset'], e['gain_db']) for e in json.load(open(pj))]
rules = {r['event']: r for r in SF['block_rules']}
for n in range(1, 22):
    rp = os.path.join(a.render_dir, 'blok%02d' % n, 'engine_report.json')
    for e in json.load(open(rp)).get('audio_events', []):
        r = rules.get(e['event'])
        if r: sfx.append((starts[n] + e['t'], r['asset'], r['gain_db']))
sfx = sorted(x for x in sfx if x[0] < DUR - 0.2)
bgm = []
for b in C['bgm']:
    bgm.append(dict(file=os.path.join(a.assets, b['file']), ss=b.get('ss', 0), vol=b['volume'],
                    t0=max(0.0, resolve(b['from'])), t1=min(DUR, resolve(b['to'])),
                    fi=b['fade_in'], fo=b['fade_out'], id=b['id']))
print('segments %d  VO %d  sfx %d  bgm %d  duration %.3f s' % (len(segs), len(vo), len(sfx), len(bgm), DUR))
# per-segment mix -> wav
seg_wavs = []
for n, v in segs:
    s0, sd = starts[n], durs[n]; s1 = s0 + sd
    inputs, filt, labels = [], [], []
    def add(path, chain, pre=()):
        i = sum(1 for x in inputs if x == '-i')
        inputs.extend(list(pre) + ['-i', path])
        filt.append('[%d:a]%s[a%d]' % (i, chain, i)); labels.append('[a%d]' % i)
    for tt, w in vo:
        if s0 - 0.01 <= tt < s1:
            add(w, 'aresample=48000,pan=stereo|c0=c0|c1=c0,adelay=%d:all=1' % int((tt - s0) * 1000))
    for tt, asset, g in sfx:
        if s0 - 0.01 <= tt < s1:
            add(os.path.join(a.assets, SF['dir'], SF['prefix'] + asset + '.wav'),
                'aresample=48000,pan=stereo|c0=c0|c1=c0,volume=%sdB,adelay=%d:all=1' % (g, int((tt - s0) * 1000)))
    for b in bgm:
        lo, hi = max(b['t0'], s0), min(b['t1'], s1)
        if hi - lo < 0.05: continue
        L = hi - lo; ss = b['ss'] + (lo - b['t0'])
        fi = b['fi'] if lo <= b['t0'] + 0.01 else 0.0
        fo = b['fo'] if hi >= b['t1'] - 0.01 else 0.0
        ch = 'aresample=48000,' + ('aloop=loop=-1:size=2147483647,' if C.get('loop_short_tracks') else '') + \
             'volume=%s,atrim=0:%.3f' % (b['vol'], L)
        if fi: ch += ',afade=t=in:st=0:d=%s' % fi
        if fo: ch += ',afade=t=out:st=%.3f:d=%s' % (max(0.0, L - fo), fo)
        ch += ',adelay=%d:all=1' % int((lo - s0) * 1000)
        add(b['file'], ch, pre=['-ss', '%.3f' % ss])
    wav = os.path.join(a.out, 'seg-%s.wav' % n)
    if labels:
        mix = ''.join(labels) + 'amix=inputs=%d:duration=longest:normalize=0,apad,atrim=0:%.3f[a]' % (len(labels), sd)
        r = run(['ffmpeg', '-y'] + inputs + ['-filter_complex', ';'.join(filt + [mix]), '-map', '[a]',
                                            '-ar', '48000', '-ac', '2', wav])
    else:
        r = run(['ffmpeg', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-t', '%.3f' % sd, wav])
    if r.returncode: sys.exit('segment %s mix failed:\n%s' % (n, r.stderr[-1500:]))
    seg_wavs.append(wav); print('seg %s %.3f s inputs %d' % (n, sd, len(labels)))
alist = os.path.join(a.out, 'audio-concat.txt')
open(alist, 'w').write(''.join("file '%s'\n" % os.path.abspath(w) for w in seg_wavs))
mixwav = os.path.join(a.out, 'mix.wav')
r = run(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', alist, '-c', 'copy', mixwav])
if r.returncode: sys.exit('audio concat failed:\n' + r.stderr[-1500:])
ln0 = C['loudnorm']
p1 = run(['ffmpeg', '-y', '-i', mixwav, '-af',
          'loudnorm=I=%s:TP=%s:LRA=%s:print_format=json' % (ln0['I'], ln0['TP'], ln0['LRA']), '-f', 'null', '-'])
m = re.search(r'\{\s*"input_i".*?\}', p1.stderr, re.S)
if not m: sys.exit('loudnorm pass 1 failed:\n' + p1.stderr[-1500:])
meas = json.loads(m.group(0)); print('measured', meas)
ln = ('loudnorm=I=%s:TP=%s:LRA=%s:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true,'
      'aresample=48000,alimiter=limit=%s:level=false'
      % (ln0['I'], ln0['TP'], ln0['LRA'], meas['input_i'], meas['input_tp'], meas['input_lra'],
         meas['input_thresh'], meas['target_offset'], C['limiter']))
vlist = os.path.join(a.out, 'concat.txt')
open(vlist, 'w').write(''.join("file '%s'\n" % os.path.abspath(v).replace('\\', '/') for _, v in segs))
final = os.path.join(a.out, 'atlas-1204-episode-penuh.mp4')
p2 = run(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', vlist, '-i', mixwav,
          '-filter_complex', '[1:a]%s[a]' % ln, '-map', '0:v', '-map', '[a]',
          '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-r', str(FPS),
          '-c:a', 'aac', '-b:a', '192k', '-t', '%.3f' % DUR, final])
if p2.returncode: sys.exit('mux failed:\n' + p2.stderr[-1500:])
q = run(['ffmpeg', '-i', final, '-af', 'ebur128=peak=true', '-f', 'null', '-']).stderr
S = q[q.rindex('Summary:'):]
I = float(re.search(r'I:\s*(-?[\d.]+) LUFS', S).group(1))
LRA = float(re.search(r'LRA:\s*([\d.]+) LU', S).group(1))
TP = float(re.search(r'Peak:\s*(-?[\d.]+) dBFS', S).group(1))
dur = lambda s: float(run(['ffprobe', '-v', 'error', '-select_streams', s, '-show_entries',
                           'stream=duration', '-of', 'csv=p=0', final]).stdout.strip())
dv, da = dur('v:0'), dur('a:0')
blacks = []
for n, v in segs[1:]:
    bd = run(['ffmpeg', '-ss', '%.3f' % (starts[n] - 0.5), '-t', '1.0', '-i', final,
              '-vf', 'blackdetect=d=0.04:pix_th=0.10', '-an', '-f', 'null', '-']).stderr
    if 'black_start' in bd: blacks.append(str(n))
rep = dict(video=final, duration_s=round(DUR, 3), video_dur_s=dv, audio_dur_s=da,
           integrated_lufs=I, lra=LRA, true_peak_dbtp=TP, junction_black=blacks,
           segment_starts={str(k): round(v, 3) for k, v in starts.items()},
           rows=len(vo), sfx=len(sfx), loudnorm_measured=meas, targets=T)
fails = []
if abs(I - T['lufs']) > T['lufs_tol']: fails.append('integrated %.1f LUFS outside %s +- %s' % (I, T['lufs'], T['lufs_tol']))
if TP > T['tp_max']: fails.append('true peak %.1f dBTP > %s' % (TP, T['tp_max']))
if abs(dv - da) > T['av_tol_s']: fails.append('A/V duration differs %.3f s' % abs(dv - da))
if blacks: fails.append('black frames at junctions: %s' % blacks)
rep['failures'] = fails
json.dump(rep, open(os.path.join(a.out, 'episode_report.json'), 'w'), indent=1)
print('I %.1f LUFS  LRA %.1f  TP %.1f dBTP  video %.3f s audio %.3f s  black@junction %s' % (I, LRA, TP, dv, da, blacks))
print('QA', 'PASS' if not fails else 'FAIL'); [print('  FAIL', f) for f in fails]
sys.exit(0 if not fails else 2)
