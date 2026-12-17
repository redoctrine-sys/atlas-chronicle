"""Credit scene + source gate (C10).
    python tools/credits.py gate  --manifest <credits-manifest.json> [--audio configs/episode_audio_1204_full.json] [--no-prolog] [--final]
    python tools/credits.py card  --manifest <credits-manifest.json> --out <dir> [--audio ...] [--w 1920 --h 1080] [--seconds 14] [--video]
Used assets = what the render uses: always map data (Cliopatria), DEM, font, shield icons, stills, VO, SFX; Natural Earth + world map when the prolog is included;
BGM = every bgmNN file named in the audio config. python tools/credits.py description --manifest <m> --audio <cfg> --out description_credits.txt   (YouTube description block, same attributions; YouTube wants CC music credit in the description too)
Rules (credits-manifest.README.md):
  1 used asset without a manifest entry   2 used entry status belum-jelas   3 attribution-required licence with empty attribution
  4 attribution text missing from the closing card (checked on the card's own text lines; whitespace-insensitive)
  5 (--final) --description file missing, or any attribution / the synthetic-content disclosure missing from it
Preview / block renders: problems are warnings (exit 0). --final: any problem exits 2 and names the asset id."""
import argparse, json, os, re, sys
ap = argparse.ArgumentParser(); ap.add_argument('cmd', choices=['gate', 'card', 'description'])
ap.add_argument('--manifest', required=True); ap.add_argument('--audio'); ap.add_argument('--no-prolog', action='store_true'); ap.add_argument('--final', action='store_true')
ap.add_argument('--out'); ap.add_argument('--description', help='YouTube description credits file: gate checks it exists and holds every attribution (required with --final)'); ap.add_argument('--w', type=int, default=1920); ap.add_argument('--h', type=int, default=1080); ap.add_argument('--seconds', type=float, default=40.0); ap.add_argument('--video', action='store_true')
a = ap.parse_args()
M = json.load(open(a.manifest, encoding='utf8')); E = {x['id']: x for x in M['aset']}
ALWAYS = ['data-cliopatria', 'dem-terrarium', 'font-alegreya', 'ikon-shield', 'still-ai', 'vo-helio', 'sfx', 'tirai-babak']
PROLOG = ['data-natural-earth', 'peta-dunia-v4']
GROUP = [('musik', 'Music'), ('data peta', 'Map data'), ('DEM/elevasi', 'Elevation'), ('font', 'Fonts'), ('still', 'Images'), ('aset lain', 'Other')]
def used_ids():
    u = list(ALWAYS) + ([] if a.no_prolog else PROLOG)
    if a.audio:
        C = json.load(open(a.audio, encoding='utf8'))
        for b in C.get('bgm', []):
            m = re.search(r'1204_(bgm\d\d)_', b['file'])
            u.append('musik-' + m.group(1) if m else 'MISSING-ID:' + b['file'])
        if 21 in C.get('blocks', []): u.append('musik-bgm07')   # closing what-if segment after Block 21
    return list(dict.fromkeys(u))
def card_lines(ids):
    """[(heading, [attribution paragraphs])] in GROUP order; identical texts shown once."""
    out = []; seen = set()   # one text appears once on the whole card
    for j, h in GROUP:
        paras = []
        for i in ids:
            e = E.get(i)
            if e and e['jenis'] == j and e.get('atribusi') and e['atribusi'] not in seen: seen.add(e['atribusi']); paras.append(e['atribusi'])
        if paras: out.append((h, paras))
    return out
def norm(s): return re.sub(r'\s+', ' ', s).strip()
def description_text(ids):
    out = ['Credits', '']
    for h, paras in lines: out += [h.upper()] + [p for p in paras] + ['']
    if any(i in ids for i in ('still-ai', 'vo-helio')): out += ['Altered or synthetic content: some images and the narration voice in this video were generated or synthesized with AI.', '']
    return '\n'.join(out).rstrip() + '\n'
def check(ids, card_text):
    bad = []
    for i in ids:
        e = E.get(i)
        if not e: bad.append(f'{i}: used but has no entry in the manifest'); continue
        if e.get('status') != 'jelas': bad.append(f"{i}: status {e.get('status')} ({(e.get('catatan') or '')[:90]})")
        lic = e.get('lisensi', '')
        if re.search(r'CC BY|Creative Commons|By Attribution|atribusi wajib|OFL|Open Font', lic, re.I) and not re.search(r'tanpa atribusi|no attribution', lic, re.I) and not e.get('atribusi') and 'tanpa kewajiban' not in (e.get('catatan') or ''): bad.append(f'{i}: licence needs attribution but atribusi is empty')
        if e.get('atribusi') and norm(e['atribusi']) not in card_text: bad.append(f'{i}: attribution text not on the closing card')
    if a.final:
        if not a.description or not os.path.exists(a.description): bad.append('description: --description file missing (run: credits.py description --out ...)')
        else:
            dt = norm(open(a.description, encoding='utf8').read())
            for i in ids:
                e = E.get(i)
                if e and e.get('atribusi') and norm(e['atribusi']) not in dt: bad.append(f'{i}: attribution missing from the description file')
            if any(i in ids for i in ('still-ai', 'vo-helio')) and 'altered or synthetic content' not in dt.lower(): bad.append('description: synthetic-content disclosure missing')
    return bad
ids = used_ids(); lines = card_lines(ids)
card_text = norm(' '.join(h + ' ' + ' '.join(p) for h, p in lines))
if a.cmd == 'gate':
    bad = check(ids, card_text)
    print('used assets %d: %s' % (len(ids), ', '.join(ids)))
    for b in bad: print(('FAIL ' if a.final else 'WARN ') + b)
    print('CREDITS', 'PASS' if not bad else ('FAIL' if a.final else 'WARN (preview ok, final blocked)')); sys.exit(2 if (bad and a.final) else 0)
if a.cmd == 'description':
    if not a.out: sys.exit('--out required')
    open(a.out, 'w', encoding='utf8', newline='\n').write(description_text(ids)); print('description', a.out, len(description_text(ids)), 'chars'); sys.exit(0)
# ---- card
if not a.out: sys.exit('--out required')
from PIL import Image, ImageDraw, ImageFont
os.makedirs(a.out, exist_ok=True)
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'mapstyle', 'fonts')
def font(sz, bold=False):
    f = ImageFont.truetype(os.path.join(FD, 'Alegreya-VF.ttf'), sz)
    try: f.set_variation_by_axes([700 if bold else 400])
    except Exception: pass
    return f
W, H = a.w, a.h; PAPER = (236, 224, 196); INK = (46, 36, 26); RED = (122, 52, 32)
def wrap(d, text, f, maxw):
    out = []
    for para in text.split('\n'):
        cur = ''
        for w in para.split(' '):
            t = (cur + ' ' + w).strip()
            if d.textlength(t, font=f) <= maxw: cur = t
            else:
                if cur: out.append(cur)
                cur = w
        out.append(cur)
    return out
PAGES = []   # each page = list of (heading, [paragraphs]); fixed readable size, groups flow onto the next page
sz = int(H * 0.029)   # ~31 px at 1080p
def measure(d, fb, fh, h, paras, mx):
    cw = W - 2 * mx; n = 0
    for p in paras: n += len(wrap(d, p, fb, cw))
    return int(sz * 1.9) + int(n * sz * 1.25) + int(len(paras) * sz * 0.45) + int(sz * 0.6)
_im = Image.new('RGB', (W, H)); _d = ImageDraw.Draw(_im); _fb, _fh = font(sz), font(int(sz * 1.2), True); _mx = int(W * 0.08); _top = int(H * 0.07) + int(sz * 3.2); _limit = H * 0.93
def paginate(limit):
    pages = []; cur, y = [], _top
    for h, paras in lines:
        chunk = []
        for p in paras:   # a group may be split between pages at paragraph borders, heading repeated with "(cont.)"
            need = measure(_d, _fb, _fh, h, [p], _mx) - (int(sz * 1.9) if chunk else 0)   # the heading counts once per page chunk
            if y + need > limit and (chunk or cur):
                if chunk: cur.append((h, chunk)); chunk = []
                pages.append(cur); cur, y = [], _top
            chunk.append(p); y += need
        if chunk: cur.append((h, chunk))
    if cur: pages.append(cur)
    return pages
PAGES = paginate(_limit)
# balance: keep the page count, lower the limit until just before it would grow, so the last page is not nearly empty
_n = len(PAGES); _lim = _limit
while _lim > H * 0.45:
    _t = paginate(_lim - H * 0.01)
    if len(_t) != _n: break
    _lim -= H * 0.01; PAGES = _t
def render(page, k, n):
    im = Image.new('RGB', (W, H), PAPER); d = ImageDraw.Draw(im); fb, fh, ft = font(sz), font(int(sz * 1.2), True), font(int(sz * 2.1), True)
    mx = int(W * 0.08); cw = W - 2 * mx; y = int(H * 0.07)
    d.text((W // 2, y), 'Credits' + (' (%d/%d)' % (k + 1, n) if n > 1 else ''), font=ft, fill=RED, anchor='mt'); y += int(sz * 3.2)
    for h, paras in page:
        d.text((mx, y), h, font=fh, fill=RED); y += int(sz * 1.9)
        for p in paras:
            for ln in wrap(d, p, fb, cw): d.text((mx, y), ln, font=fb, fill=INK); y += int(sz * 1.25)
            y += int(sz * 0.45)
        y += int(sz * 0.6)
    return im, y
paths = []; heights = []
for k, pg in enumerate(PAGES):
    im, y = render(pg, k, len(PAGES)); heights.append(y); pth = os.path.join(a.out, 'credits-%02d.png' % (k + 1)); im.save(pth); paths.append(pth)
    if y > H: sys.exit('page %d overflows (%d > %d)' % (k + 1, y, H))
print('cards', len(paths), 'font', sz, 'px:', ', '.join(os.path.basename(x) for x in paths))
if a.video:
    import subprocess
    fps = 30; fade = 1.0; segs = []
    _w = [max(h_ - int(H * 0.07), 1) for h_ in heights]; _min = 6.0   # reading time follows the amount of text (min 6 s per page), total stays a.seconds
    _rest = max(a.seconds - _min * len(paths), 0); durs = [_min + _rest * w_ / sum(_w) for w_ in _w]
    for k, pth in enumerate(paths):
        per = durs[k]; o = os.path.join(a.out, 'seg%02d.mp4' % k); segs.append(o)
        r = subprocess.run(['ffmpeg', '-y', '-loop', '1', '-framerate', str(fps), '-i', pth, '-t', '%.3f' % per, '-vf', 'fade=t=in:st=0:d=%s,fade=t=out:st=%.2f:d=%s,format=yuv420p' % (fade, per - fade, fade),
                            '-c:v', 'libx264', '-crf', '18', '-r', str(fps), o], capture_output=True, text=True)
        if r.returncode: sys.exit(r.stderr[-800:])
    lst = os.path.join(a.out, 'seg.txt'); open(lst, 'w').write(''.join("file '%s'\n" % os.path.abspath(x).replace('\\', '/') for x in segs))
    r = subprocess.run(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', os.path.join(a.out, 'credits-silent.mp4')], capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr[-800:])
    print('video', os.path.join(a.out, 'credits-silent.mp4'), a.seconds, 's')
