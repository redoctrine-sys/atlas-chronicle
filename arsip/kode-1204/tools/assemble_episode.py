"""Episode assembler: prolog + Block 1 -> ONE video (seamless cut, VO + BGM + SFX mixed once, two-pass loudnorm) + QA report.
    python tools/assemble_episode.py --assets <ASSETS built with --with-prolog> --prolog-video <prolog-silent.mp4> --block-video <blok01-silent.mp4>
           --prolog-sfx <prolog out>/sfx_events.json --block-report <block out>/engine_report.json --out <dir> [--config configs/episode_audio_1204.json]
The silent videos come from the two engines (same codec settings, so the cut is a stream copy):
    prolog_engine.py configs/prolog-1204.json --assets <ASSETS> --out <prolog out> --audio   (writes prolog-silent.mp4, sfx_events.json)
    block_engine.py  configs/blok01.json      --assets <ASSETS> --out <block out>            (writes blok01-silent.mp4, engine_report.json with audio_events)
Exit 0 = QA passed: integrated loudness within target +- tol, true peak <= tp_max, audio/video durations equal, no black frames at the junction."""
import argparse, json, os, re, subprocess, sys
ap = argparse.ArgumentParser()
ap.add_argument('--assets', required=True); ap.add_argument('--prolog-video', required=True); ap.add_argument('--block-video', required=True)
ap.add_argument('--prolog-sfx', required=True); ap.add_argument('--block-report', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--config', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'configs', 'episode_audio_1204.json'))
ap.add_argument('--credits-video', help='silent credits card video (credits.py card --video) appended after the block video; the closing BGM keeps playing under it and fades out; final video is then re-encoded once (crf 17) instead of stream-copied')
ap.add_argument('--credits-description', help='description_credits.txt from credits.py description (required with --credits-manifest)')
ap.add_argument('--credits-manifest', help='credits-manifest.json: run the source gate (tools/credits.py gate --final) before mixing; exit 2 if any used asset lacks a clear source/attribution')
a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
if a.credits_manifest:
    _g = subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'credits.py'), 'gate', '--manifest', a.credits_manifest, '--audio', a.config, '--final'] + (['--description', a.credits_description] if a.credits_description else []), capture_output=True, text=True); print(_g.stdout)
    if _g.returncode: sys.exit('credits gate FAILED: final render held (preview renders are unaffected)')
C = json.load(open(a.config, encoding='utf8')); FPS = C['fps']; T = C['targets']
def run(cmd, **kw): return subprocess.run(cmd, capture_output=True, text=True, **kw)
def frames(v):
    r = run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', v]); return int(r.stdout.strip())
nf0, nf1 = frames(a.prolog_video), frames(a.block_video); d0 = nf0 / FPS; d1 = nf1 / FPS; nf2 = frames(a.credits_video) if a.credits_video else 0; d2 = nf2 / FPS; DUR = d0 + d1 + d2
plan = json.load(open(os.path.join(a.assets, 'shot_plan.json'), encoding='utf8'))
rows = []   # (kode, start_global_s, wav)
for b in plan['blok']:
    if b['blok_nomor'] not in C['blocks']: continue
    base = 0.0 if b['blok_nomor'] == 0 else d0     # block 1 starts where the prolog video ends (frame exact; shot_plan offset_global differs by < 1 frame)
    for s in b['shots']:
        w = os.path.join(a.assets, 'vo', s['kode'] + '.wav')
        if not os.path.exists(w): w = os.path.join(a.assets, s['vo']['file'])
        if not os.path.exists(w): sys.exit('VO missing: ' + s['kode'])
        rows.append((s['kode'], base + s['offset_lokal_dtk'], w))
inputs, filt, labels = [], [], []
def add(path, chain, lab, pre=()):
    i = sum(1 for x in inputs if x == '-i')   # inputs so far; ffmpeg input 0 is the video (`vin`), audio inputs start at 1
    inputs.extend(list(pre) + ['-i', path]); filt.append('[%d:a]%s[%s]' % (i + 1, chain, lab)); labels.append('[%s]' % lab)   # input 0 = video
for k, (kode, t, w) in enumerate(rows): add(w, 'aresample=48000,pan=stereo|c0=c0|c1=c0,adelay=%d:all=1' % int(t * 1000), 'vo%d' % k)
# SFX: prolog cues from the prolog engine, block cues from the block engine events
SF = C['sfx']; sfx = [(e['t'], e['asset'], e['gain_db']) for e in json.load(open(a.prolog_sfx))]
rules = {r['event']: r for r in SF['block_rules']}
for e in json.load(open(a.block_report)).get('audio_events', []):
    r = rules.get(e['event'])
    if r: sfx.append((d0 + e['t'], r['asset'], r['gain_db']))
sfx = sorted(x for x in sfx if x[0] < DUR - 0.2)
for k, (t, asset, g) in enumerate(sfx): add(os.path.join(a.assets, SF['dir'], SF['prefix'] + asset + '.wav'), 'aresample=48000,pan=stereo|c0=c0|c1=c0,volume=%sdB,adelay=%d:all=1' % (g, int(t * 1000)), 'sx%d' % k)
# BGM placements
def at(spec, default):
    """number, or 'block_start' / 'end' optionally followed by +-seconds"""
    if spec is None: return default
    if isinstance(spec, (int, float)): return float(spec)
    m = re.fullmatch(r'(block_start|end)\s*([+-]\s*[\d.]+)?', spec.strip())
    if not m: sys.exit('bad time spec: ' + spec)
    return (d0 if m.group(1) == 'block_start' else DUR) + (float(m.group(2).replace(' ', '')) if m.group(2) else 0.0)
for k, b in enumerate(C['bgm']):
    t0 = max(0.0, at(b.get('from'), b.get('from_s', 0.0))); t1 = min(DUR, at(b.get('to'), DUR)); L = t1 - t0
    ch = 'aresample=48000,' + ('aloop=loop=-1:size=2147483647,' if C.get('loop_short_tracks') else '') + 'volume=%s,atrim=0:%.3f,afade=t=in:st=0:d=%s,afade=t=out:st=%.3f:d=%s,adelay=%d:all=1' % (b['volume'], L, b['fade_in'], L - b['fade_out'], b['fade_out'], int(t0 * 1000))
    add(os.path.join(a.assets, b['file']), ch, 'bg%d' % k, pre=['-ss', str(b['ss'])])
print('rows %d  sfx cues %d  bgm %d  video %d+%d frames  %.3f s' % (len(rows), len(sfx), len(C['bgm']), nf0, nf1, DUR))
lst = os.path.join(a.out, 'concat.txt'); open(lst, 'w').write("file '%s'\nfile '%s'\n" % (os.path.abspath(a.prolog_video).replace('\\', '/'), os.path.abspath(a.block_video).replace('\\', '/')) + ("file '%s'\n" % os.path.abspath(a.credits_video).replace('\\', '/') if a.credits_video else ''))
ln0 = C['loudnorm']; mix = ''.join(labels) + 'amix=inputs=%d:duration=longest:normalize=0,apad,atrim=0:%.3f' % (len(labels), DUR)
vin = ['-f', 'concat', '-safe', '0', '-i', lst]
p1 = run(['ffmpeg', '-y'] + vin + inputs + ['-filter_complex', ';'.join(filt + [mix + ',loudnorm=I=%s:TP=%s:LRA=%s:print_format=json[a]' % (ln0['I'], ln0['TP'], ln0['LRA'])]), '-map', '[a]', '-f', 'null', '-'])
m = re.search(r'\{\s*"input_i".*?\}', p1.stderr, re.S)
if not m: sys.exit('loudnorm pass 1 failed:\n' + p1.stderr[-1500:])
meas = json.loads(m.group(0))
ln = ('loudnorm=I=%s:TP=%s:LRA=%s:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true,aresample=48000,alimiter=limit=%s:level=false'
      % (ln0['I'], ln0['TP'], ln0['LRA'], meas['input_i'], meas['input_tp'], meas['input_lra'], meas['input_thresh'], meas['target_offset'], C['limiter']))
final = os.path.join(a.out, 'prolog-blok01-final.mp4')
p2 = run(['ffmpeg', '-y'] + vin + inputs + ['-filter_complex', ';'.join(filt + [mix + ',' + ln + '[a]']), '-map', '0:v', '-map', '[a]'] + (['-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-r', str(FPS)] if a.credits_video else ['-c:v', 'copy']) + [ '-c:a', 'aac', '-b:a', '192k', '-t', '%.3f' % DUR, final])
if p2.returncode: sys.exit('mux failed:\n' + p2.stderr[-1500:])
# ---- QA
q = run(['ffmpeg', '-i', final, '-af', 'ebur128=peak=true', '-f', 'null', '-']).stderr
S = q[q.rindex('Summary:'):]; I = float(re.search(r'I:\s*(-?[\d.]+) LUFS', S).group(1)); LRA = float(re.search(r'LRA:\s*([\d.]+) LU', S).group(1)); TP = float(re.search(r'Peak:\s*(-?[\d.]+) dBFS', S).group(1))
dur = lambda s: float(run(['ffprobe', '-v', 'error', '-select_streams', s, '-show_entries', 'stream=duration', '-of', 'csv=p=0', final]).stdout.strip())
dv, da = dur('v:0'), dur('a:0')
bd = run(['ffmpeg', '-ss', '%.3f' % (d0 - 0.5), '-t', '1.0', '-i', final, '-vf', 'blackdetect=d=0.04:pix_th=0.10', '-an', '-f', 'null', '-']).stderr
black = 'black_start' in bd
rep = dict(video=final, frames=[nf0, nf1], duration_s=round(DUR, 3), video_dur_s=dv, audio_dur_s=da, integrated_lufs=I, lra=LRA, true_peak_dbtp=TP, junction_black=black, junction_s=round(d0, 3), rows=len(rows), sfx=len(sfx),
           loudnorm_measured=meas, targets=T)
fails = []
if abs(I - T['lufs']) > T['lufs_tol']: fails.append('integrated %.1f LUFS outside %s +- %s' % (I, T['lufs'], T['lufs_tol']))
if TP > T['tp_max']: fails.append('true peak %.1f dBTP > %s' % (TP, T['tp_max']))
if abs(dv - da) > T['av_tol_s']: fails.append('A/V duration differs %.3f s' % abs(dv - da))
if black: fails.append('black frames at the prolog/block junction')
rep['failures'] = fails; json.dump(rep, open(os.path.join(a.out, 'episode_report.json'), 'w'), indent=1)
print('I %.1f LUFS  LRA %.1f  TP %.1f dBTP  video %.3f s audio %.3f s  black@junction %s' % (I, LRA, TP, dv, da, black))
print('QA', 'PASS' if not fails else 'FAIL'); [print('  FAIL', f) for f in fails]; sys.exit(0 if not fails else 2)
