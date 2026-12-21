"""Assemble full episode: prolog + blocks (config "blocks"; ep1 1-21, ep2 scaffold 1-24) silent videos + credits card -> ONE video.
Generalizes assemble_episode.py (prolog + Block 1 only) to all blocks.
Audio is mixed per segment (VO + SFX + BGM) to keep the ffmpeg filter graph small, then concatenated and loudnormed once (two-pass).
Segments = config "blocks" (0 = prolog, 1..21 = blokNN) + optional credits card. Review fixes (Code, 2026-12-18):
  - each BGM span is rendered ONCE to its own wav (seek, loop, volume, fades, exact length) and the segment mixes cut slices of it, so loops and
    track positions stay continuous across blocks (a per-segment `-ss` + aloop restarted the loop at the seek point);
  - VO/SFX whose tail crosses a segment boundary spill into the next segment's mix (nothing is cut);
  - segment audio is trimmed to an exact sample count (frames x 1600), so audio and video do not drift;
  - the credits card (1920x1080 from credits.py) is normalised to the engine's 1280x720 encode; BGM keeps playing under it (config last span `to: end`);
  - video: stream copy when every segment has identical stream parameters + SPS (--video auto), else one re-encode (crf 17, medium).
    python tools/assemble_full_episode.py --assets <assets-00 tree, has shot_plan/vo/bgm-sfx>
        --render-dir <dir with prolog/ blokNN/ silent mp4s + reports>
        --credits-video <credits-silent.mp4> --credits-manifest <credits-manifest.json>
        --credits-description <description_credits.txt>
        --config configs/episode_audio_1204_full.json --out <dir>
Episode: default ep1 (config + nama keluaran ep1, reproduksi tidak berubah).
--episode 2 memilih scaffold engines/atlas-chronicle-1258/engine-block/configs/
episode_audio_1258.json + nama keluaran atlas-1258-episode-penuh.mp4;
--config eksplisit selalu menang; episode lain wajib --config.
Exit 0 = QA passed (loudness, true peak, A/V duration, no black at junctions)."""
import argparse, json, os, re, subprocess, sys, wave
ap = argparse.ArgumentParser()
ap.add_argument('--assets', required=True); ap.add_argument('--render-dir', required=True)
ap.add_argument('--out', required=True)
ap.add_argument('--episode', type=int, default=1, help='1 = ep1 (default, reproduksi lama); 2 = scaffold 1258; lain wajib --config')
ap.add_argument('--config', default='', help='config audio episode; kosong = menurut --episode')
ap.add_argument('--credits-video'); ap.add_argument('--credits-description'); ap.add_argument('--credits-manifest')
ap.add_argument('--video', choices=['auto', 'reencode'], default='auto', help='auto: stream copy when all segments are compatible; reencode: always crf 17 medium')
a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
_HERE = os.path.dirname(os.path.abspath(__file__))
if not a.config:
    if a.episode == 1:
        a.config = os.path.join(_HERE, '..', 'configs', 'episode_audio_1204_full.json')
    elif a.episode == 2:
        a.config = os.path.normpath(os.path.join(_HERE, '..', '..', '..', 'atlas-chronicle-1258', 'engine-block', 'configs', 'episode_audio_1258.json'))
    else:
        sys.exit('episode %d: wajib --config eksplisit (tidak ada default diam-diam)' % a.episode)
print('assemble: episode', a.episode, 'config', a.config)
if a.credits_manifest:
    _g = subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'credits.py'),
                         'gate', '--manifest', a.credits_manifest, '--audio', a.config, '--final'] +
                        (['--description', a.credits_description] if a.credits_description else []),
                        capture_output=True, text=True); print(_g.stdout)
    if _g.returncode: sys.exit('credits gate FAILED: final render held')
C = json.load(open(a.config, encoding='utf8')); FPS = C['fps']; T = C['targets']
# subtitle gate rakit final (2026-12-21): cue maks 2 baris x 42 kar, replikasi
# cues_for engine (chunk 78 kar). targets.subtitle_gate='fail' (ep2+) menolak
# rakit; default 'warn' untuk ep1 legacy. Loudness -16+-0.5 sudah FAIL di QA bawah.
import textwrap as _tw
_plan_p = os.path.join(a.assets, 'shot_plan.json')
if os.path.exists(_plan_p):
    _bad_sub = []
    for _r in json.load(open(_plan_p, encoding='utf8')).get('baris', []):
        _parts, _cur = [], ''
        for _w in (_r.get('teks') or '').split():
            if len(_cur) + len(_w) + 1 > 78 and _cur: _parts.append(_cur); _cur = _w
            else: _cur = (_cur + ' ' + _w).strip()
        if _cur: _parts.append(_cur)
        if any(len(_tw.wrap(_p, 42)) > 2 for _p in _parts): _bad_sub.append(_r.get('kode', '?'))
    if _bad_sub:
        _msg = 'subtitle cue >2 baris/42 kar di %s' % ', '.join(_bad_sub)
        if T.get('subtitle_gate') == 'fail': sys.exit('subtitle gate FAILED: ' + _msg)
        print('SUBTITLE WARNING', _msg)
def run(cmd, **kw): return subprocess.run(cmd, capture_output=True, text=True, **kw)
def frames(v):
    r = run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0',
             '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', v]); return int(r.stdout.strip())
# segments: (block_no or 'credits', video path)
BLOCKS = sorted(C['blocks'])
segs = []
for n in BLOCKS:
    segs.append((n, os.path.join(a.render_dir, 'prolog', 'prolog-silent.mp4') if n == 0 else os.path.join(a.render_dir, 'blok%02d' % n, 'blok%02d-silent.mp4' % n)))
if a.credits_video:
    if not os.path.exists(a.credits_video): sys.exit('missing credits video: ' + a.credits_video)
    cn = os.path.join(a.out, 'credits-720.mp4')   # same encode as the block engine, so the SPS matches and the concat can be a stream copy
    r = run(['ffmpeg', '-y', '-i', a.credits_video, '-vf', 'scale=1280:720:flags=lanczos,setsar=1', '-r', str(FPS), '-an', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '17', '-preset', 'veryfast', cn])
    if r.returncode: sys.exit('credits normalise failed:\n' + r.stderr[-1500:])
    segs.append(('credits', cn))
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
    elif kind in ('block', 'block_end'):
        if int(arg) not in starts: sys.exit('anchor refers to a block that is not a segment of this run: ' + spec)
        x = starts[int(arg)] + (durs[int(arg)] if kind == 'block_end' else 0.0)
    else:
        n, loc, s = shot_local[arg]
        if n not in starts: sys.exit('anchor refers to a block that is not a segment of this run: ' + spec)
        x = starts[n] + loc
        if kind == 'shot_end': x += s['vo']['durasi_dtk'] + (s.get('jeda_sesudah_dtk') or 0)
    return x + off
# global event lists
vo = []  # (t, wav)
for b in plan['blok']:
    n = b['blok_nomor']
    if n not in C['blocks']: continue   # (blocks of the config only)
    for s in b['shots']:
        w = os.path.join(a.assets, 'vo', s['kode'] + '.wav')
        if not os.path.exists(w): w = os.path.join(a.assets, s['vo']['file'])
        if not os.path.exists(w): sys.exit('VO missing: ' + s['kode'])
        vo.append((starts[n] + s['offset_lokal_dtk'], w))
SF = C['sfx']; sfx = []
pj = os.path.join(a.render_dir, 'prolog', 'sfx_events.json')
if os.path.exists(pj): sfx += [(e['t'], e['asset'], e['gain_db']) for e in json.load(open(pj))]
rules = {r['event']: r for r in SF['block_rules']}
for n in [x for x in BLOCKS if x]:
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
# ---- BGM: render every span ONCE (seek, loop of the whole track from ss, volume, fades, exact length) -> wav; segment mixes only slice these
def wav_len(path):
    try:
        with wave.open(path) as w: return w.getnframes() / w.getframerate()
    except Exception:
        r = run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path]); return float(r.stdout.strip())
_len_cache = {}
def dur_of(path):
    if path not in _len_cache: _len_cache[path] = wav_len(path)
    return _len_cache[path]
for b in bgm:
    L = b['t1'] - b['t0']
    if L <= 0.05: sys.exit('empty BGM span ' + b['id'])
    tl = float(run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', b['file']]).stdout.strip()) - b['ss']
    if tl <= 1: sys.exit('BGM %s: ss %s is past the end of the track' % (b['id'], b['ss']))
    b['loops'] = round(L / tl, 2)
    if L > tl and not C.get('loop_short_tracks'): sys.exit('BGM %s: span %.1f s longer than the track (%.1f s) and loop_short_tracks is off' % (b['id'], L, tl))
    ch = 'aresample=48000,' + ('aloop=loop=-1:size=2147483647,' if C.get('loop_short_tracks') else '') + 'volume=%s,atrim=0:%.3f,afade=t=in:st=0:d=%s,afade=t=out:st=%.3f:d=%s' % (b['vol'], L, b['fi'], max(0.0, L - b['fo']), b['fo'])
    b['wav'] = os.path.join(a.out, 'bgm-%s.wav' % b['id'])
    r = run(['ffmpeg', '-y', '-ss', '%.3f' % b['ss'], '-i', b['file'], '-af', ch, '-ar', '48000', '-ac', '2', '-t', '%.3f' % L, b['wav']])
    if r.returncode: sys.exit('BGM %s render failed:\n%s' % (b['id'], r.stderr[-1500:]))
    print('bgm %-22s %8.1f - %8.1f s  loops %.2fx' % (b['id'], b['t0'], b['t1'], b['loops']))
# ---- per-segment mix -> wav (VO/SFX that start before the segment but ring into it are included, trimmed at the boundary)
SPILL_MAX = 60.0
seg_wavs = []; spilled = 0
for n, v in segs:
    s0, sd = starts[n], durs[n]; s1 = s0 + sd
    NS = int(round(sd * FPS)) * (48000 // FPS)   # exact samples: frames x 1600
    inputs, filt, labels = [], [], []
    def add(path, chain, pre=(), post=()):
        i = sum(1 for x in inputs if x == '-i')
        inputs.extend(list(pre) + ['-i', path] + list(post))
        filt.append('[%d:a]%s[a%d]' % (i, chain, i)); labels.append('[a%d]' % i)
    def place(path, tt, pre_chain, lvl=''):
        """event of file `path` starting at global tt: into this segment if it starts here, or if it started earlier and is still sounding at s0"""
        global spilled
        if s0 - 0.01 <= tt < s1: add(path, 'aresample=48000,pan=stereo|c0=c0|c1=c0,%sadelay=%d:all=1' % (lvl, int(round(max(0.0, tt - s0) * 1000))))
        elif s0 - SPILL_MAX <= tt < s0 and tt + dur_of(path) > s0 + 0.005:
            add(path, 'aresample=48000,pan=stereo|c0=c0|c1=c0,atrim=start=%.4f,asetpts=PTS-STARTPTS,%s' % (s0 - tt, lvl.rstrip(',') or 'anull')); spilled += 1
    for tt, w in vo: place(w, tt, '')
    for tt, asset, g in sfx: place(os.path.join(a.assets, SF['dir'], SF['prefix'] + asset + '.wav'), tt, '', 'volume=%sdB,' % g)
    for b in bgm:
        lo, hi = max(b['t0'], s0), min(b['t1'], s1)
        if hi - lo < 0.05: continue
        add(b['wav'], 'atrim=0:%.3f,asetpts=PTS-STARTPTS,adelay=%d:all=1' % (hi - lo, int(round((lo - s0) * 1000))), pre=['-ss', '%.4f' % (lo - b['t0'])])
    wav = os.path.join(a.out, 'seg-%s.wav' % n)
    if labels:
        mix = ''.join(labels) + 'amix=inputs=%d:duration=longest:normalize=0,apad=whole_len=%d,atrim=end_sample=%d[a]' % (len(labels), NS, NS)
        r = run(['ffmpeg', '-y'] + inputs + ['-filter_complex', ';'.join(filt + [mix]), '-map', '[a]', '-ar', '48000', '-ac', '2', wav])
    else:
        r = run(['ffmpeg', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-af', 'atrim=end_sample=%d' % NS, wav])
    if r.returncode: sys.exit('segment %s mix failed:\n%s' % (n, r.stderr[-1500:]))
    seg_wavs.append(wav); print('seg %s %.3f s inputs %d' % (n, sd, len(labels)))
print('events spilled across a segment boundary:', spilled)
alist = os.path.join(a.out, 'audio-concat.txt')
open(alist, 'w').write(''.join("file '%s'\n" % os.path.abspath(w).replace('\\', '/') for w in seg_wavs))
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
def vsig(v):
    r = run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=codec_name,profile,level,pix_fmt,width,height,r_frame_rate,time_base,extradata', '-show_data', '-of', 'json', v])
    return json.loads(r.stdout)['streams'][0]
sigs = {n: vsig(v) for n, v in segs}; ref = sigs[segs[0][0]]
bad = [str(n) for n, g in sigs.items() if g != ref]
copy = (a.video == 'auto' and not bad)
print('video: stream copy' if copy else ('video: re-encode (segments with different stream params/SPS: %s)' % (bad or 'forced')))
vcodec = ['-c:v', 'copy'] if copy else ['-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-r', str(FPS)]
final = os.path.join(a.out, C.get('output_name') or ('atlas-1204-episode-penuh.mp4' if a.episode == 1 else 'atlas-%s-episode-penuh.mp4' % (1258 if a.episode == 2 else a.episode)))
p2 = run(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', vlist, '-i', mixwav,
          '-filter_complex', '[1:a]%s[a]' % ln, '-map', '0:v', '-map', '[a]'] + vcodec +
         ['-c:a', 'aac', '-b:a', '192k', '-t', '%.3f' % DUR, final])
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
    if n == 'credits': continue   # the card fades in on purpose
    bd = run(['ffmpeg', '-ss', '%.3f' % (starts[n] - 0.5), '-t', '1.0', '-i', final,
              '-vf', 'blackdetect=d=0.04:pix_th=0.10', '-an', '-f', 'null', '-']).stderr
    if 'black_start' in bd: blacks.append(str(n))
rep = dict(video=final, duration_s=round(DUR, 3), video_dur_s=dv, audio_dur_s=da,
           integrated_lufs=I, lra=LRA, true_peak_dbtp=TP, junction_black=blacks, video_mode='copy' if copy else 'reencode', bgm_loops={b['id']: b['loops'] for b in bgm}, events_spilled=spilled,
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
