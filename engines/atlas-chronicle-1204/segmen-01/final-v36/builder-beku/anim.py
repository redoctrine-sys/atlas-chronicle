"""Animation test (~27 s, 1280x720, 30 fps): collage event transitions on the v4 map + v6.4 chrome (rail V4).

Shots: A Zara (collage) -> D Gaillard (heraldry) -> B Constantinople (panel) -> C panel shrinks to pinned clipping
-> E long jump through the world view to the Onon (1206).
Usage: python3 anim.py [--frames 0,90,300]   (stills for QC)   |   python3 anim.py   (full render to out/anim_test.mp4)
"""
import json, math, os, subprocess, sys
from multiprocessing import Pool
from PIL import Image, ImageDraw
import paths
import mockup as M
from collage import *

FPS = 30
DUR = 27.0
RS = 'combo'                                   # rail style V4 (no spine)
BASE = M.BASE
WORLD_Z = MAP_H / (BASE.height * MAP_W / BASE.width)


def ease_io(p): return 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, p)))
def ease_out3(p): p = max(0.0, min(1.0, p)); return 1 - (1 - p) ** 3
def clamp01(p): return max(0.0, min(1.0, p))


def slap_env(t, t_in):
    """scale, alpha of a piece that slaps in at t_in (1.12 -> 0.97 -> 1.0 over 4 frames)."""
    f = (t - t_in) * FPS
    if f < 0: return 0.0, 0.0
    keys = [(0, 1.12), (2, 0.97), (4, 1.0)]
    if f >= 4: s = 1.0
    else:
        for (f0, s0), (f1, s1) in zip(keys, keys[1:]):
            if f0 <= f <= f1: s = s0 + (s1 - s0) * (f - f0) / (f1 - f0)
    a = min(1.0, 0.35 + f * 0.35)
    return s, a


def peel_env(t, t_out):
    f = (t - t_out) * FPS
    if f < 0: return 1.0, 1.0
    p = clamp01(f / 5)
    return 1.0 - 0.15 * p, 1.0 - p


def gpt(place):            # base px of a named place
    return M.geo(*M.PLACES[place]) if isinstance(place, str) else M.geo(*place)


# ---------------------------------------------------------------- camera track
ADR = (*M.geo(44.5, 17.0), 3.5)
NOR = (*M.geo(49.0, 0.0), 3.5)
CPB = (*M.geo(42.0, 14.0), 2.6)
CPC = (*M.geo(40.0, 25.0), 3.5)
WLD = (BASE.width / 2, BASE.height / 2, WORLD_Z)
MOVES = [(-1, 0, ADR), (5.0, 6.6, NOR), (10.0, 11.6, CPB), (15.4, 17.0, CPC), (19.4, 21.4, WLD)]   # (t0, t1, target)


def camera(t):
    prev = MOVES[0][2]; cur = prev; settle = 0.0
    for t0, t1, tgt in MOVES:
        if t < t0: break
        if t < t1:
            p = ease_io((t - t0) / (t1 - t0))
            cur = (prev[0] + (tgt[0] - prev[0]) * p, prev[1] + (tgt[1] - prev[1]) * p,
                   math.exp(math.log(prev[2]) + (math.log(tgt[2]) - math.log(prev[2])) * p))
            return Camera(BASE, *cur)
        prev = cur = tgt; settle = t1
    z = cur[2] * (1 + 0.005 * max(0.0, t - settle))          # drift 0.5 %/s, map never fully still
    return Camera(BASE, cur[0], cur[1], min(z, ZOOM_MAX))


def settled(tgt): return Camera(BASE, *tgt)


# ---------------------------------------------------------------- build all pieces once
class P:
    """A pre-rendered piece pinned to a place (+pixel offset) or to the screen."""
    def __init__(self, img, t_in, t_out, place=None, off=(0, 0), leader=False, sfx='slap'):
        self.img, self.t_in, self.t_out, self.place, self.off, self.leader, self.sfx = img, t_in, t_out, place, off, leader, sfx

    def anchor(self, cam):
        return cam.to_screen(*gpt(self.place)) if self.place else (0, 0)


PIECES, SFX = [], []
INKS = []        # (t0, reveal_dur, t_out, fn(cam) -> list of screen points, kwargs)


def add(img, t_in, t_out, place=None, cam=None, L=None, cands=None, xy=None, leader=True, center=False, max_dist=200, sfx='slap'):
    if xy is not None:
        off = xy; place = None
    else:
        a = cam.to_screen(*gpt(place))
        dummy = Image.new('RGBA', (W, H))
        x, y, w, h = L.place(dummy, img, a, cands, center=center, leader=0, max_dist=max_dist)
        off = (x - a[0], y - a[1])
    p = P(img, t_in, t_out, place, off, leader and place is not None, sfx)
    PIECES.append(p)
    if sfx: SFX.append({'t': round(t_in, 3), 'sfx': sfx})
    return p


def ink(t0, dur, t_out, fn, sfx=True, **kw):
    INKS.append((t0, dur, t_out, fn, kw))
    if sfx: SFX.append({'t': round(t0, 3), 'sfx': 'marker'})


CARDS = []       # (t_in, t_out, date, lines, seed)
PANEL = {}
RANSOM = {}


def build():
    # ---- A Zara 0.0-5.2
    cam = settled(ADR); L = Layout(cam, M.LABELS)
    for pl in ('venice', 'zara'):
        a = cam.to_screen(*gpt(pl)); L.block(a[0] - 14, a[1] - 14, a[0] + 14, a[1] + 14)
    v, z = cam.to_screen(*gpt('venice')), cam.to_screen(*gpt('zara'))
    L.block(min(v[0], z[0]) - 4, min(v[1], z[1]) - 8, max(v[0], z[0]) + 4, max(v[1], z[1]) + 8)
    CARDS.append((0.2, 4.9, 'NOV 1202', ['Zara:', 'taken for Venice.'], 40))
    ink(0.9, 0.5, 4.9, lambda c: bezier(add_px(c.to_screen(*gpt('venice')), 3, 3), add_px(c.to_screen(*gpt('zara')), -3, -2), bend=-0.35),
        width=3, dash=(6, 5), arrow=True)
    add(prop('cog', 62, seed=12, angle=4), 2.2, 4.9, 'venice', cam, L, [(-6, 86), (14, 100), (-30, 96)], center=True, max_dist=120)
    add(tag('VENICE', 31, 12, bg=PAPER, fg=INK, angle=-2), 1.8, 4.9, 'venice', cam, L, [(-92, 16), (-100, 24), (-96, 34), (-60, 30)], max_dist=90)
    add(tag('ZARA · 24 NOV 1202', 32, 12, angle=2), 1.6, 4.9, 'zara', cam, L, [(4, 24), (10, 34), (20, 44), (-20, 40)], max_dist=110)
    mid = ((v[0] + z[0]) / 2, (v[1] + z[1]) / 2)
    m = M.mtext('270 KM'); dummy = Image.new('RGBA', (W, H))
    x, y, w, h = L.place(dummy, m, mid, [(-40, -60), (10, -64), (-50, 24)], leader=0)
    add(m, 2.0, 4.9, xy=(x, y), sfx='marker')
    full = ransom('85,000 MARKS', seed=7, size=34)
    x, y, w, h = L.place(dummy, full, (280, 480), [(-220, -40), (-240, -10), (-200, 20)], leader=0)
    RANSOM.update(dict(text='85,000 MARKS', xy=(x, y), w=w, h=h, t0=2.8, t_out=4.9))
    add(tag('PROMISED TO VENICE · 1201', 33, 11, bg=PAPER, fg=INK, angle=-1.5), 2.6, 4.9, xy=(x + 20, y - 18))
    for i in range(len('85,000 MARKS')):
        if '85,000 MARKS'[i] != ' ': SFX.append({'t': round(2.8 + i * 0.1, 3), 'sfx': 'slap', 'gain_db': -6})

    # ---- D Gaillard 5.2-10.4
    cam = settled(NOR); L = Layout(cam, M.LABELS)
    g = cam.to_screen(*gpt('gaillard'))
    L.block(g[0] - 54, g[1] - 34, g[0] + 42, g[1] + 26)
    CARDS.append((6.3, 10.0, 'MARCH 1204', ['Château Gaillard', 'falls.'], 55))
    ink(6.9, 0.45, 10.0, lambda c: circle_pts(add_px(c.to_screen(*gpt('gaillard')), -6, -4), 44, 26, 6), width=4)
    sp = add(prop('lions', 112, seed=52, angle=-5), 7.5, 10.0, 'gaillard', cam, L, [(-250, -150), (-280, -120), (-300, -20), (-280, 40)], max_dist=260)
    sx, sy = g[0] + sp.off[0], g[1] + sp.off[1]
    add(M.mtext('NORMANDY'), 7.2, 10.0, 'gaillard', cam, L, [(40, -78), (50, 30), (-200, -80)], leader=False, sfx='marker')
    add(tag('CHÂTEAU GAILLARD · 6 MAR 1204', 51, 12, angle=1.5), 8.0, 10.0, 'gaillard', cam, L, [(30, 34), (-130, 36), (40, 60)])

    add(tag('ARMS OF RICHARD I · SEAL OF 1198', 53, 10, bg=PAPER, fg=INK, angle=-2), 7.8, 10.0, 'gaillard', cam, L,
        [(sx - g[0] + sp.img.width / 2 - 120, sy - g[1] + sp.img.height - 4)], max_dist=140, leader=False)

    # ---- B Constantinople panel 10.4-15.4 / C shrink 15.4-19.2
    CARDS.append((11.4, 19.1, 'APRIL 1204', ['The walls fall:', 'Constantinople.'], 44))
    pnt = painting_cut(M.PAINT, (40, 40, 1060, 900), (360, 302), seed=21, angle=-1.6)
    info = Image.new('RGBA', (250, 300), PAPER + (255,)); d = ImageDraw.Draw(info)
    d.text((30, 46), 'The Sack of', font=font('serif', 25, 700), fill=INK)
    d.text((30, 76), 'Constantinople', font=font('serif', 25, 700), fill=INK)
    for i, ln in enumerate(['Crusaders and Venetians', 'breach the sea walls on', '12 April; the city is', 'looted for three days.']):
        d.text((30, 124 + i * 22), ln, font=font('serif', 16, 450), fill=INK)
    d.text((30, 272), 'Delacroix, 1840 · Public domain', font=font('sans', 11), fill=(110, 96, 80))
    PANEL.update(paint=pnt, info=paper_piece(info, 24, edge=0, jag=2.2, angle=1.2),
                 date=tag('12–13 APRIL 1204', 25, 13, angle=1.2), xy=(24, 150), t_p=11.8, t_i=12.0, t_d=12.2,
                 t_shrink=15.4, t_end=19.1)
    SFX.extend([{'t': 11.8, 'sfx': 'slap'}, {'t': 12.0, 'sfx': 'slap'}, {'t': 12.2, 'sfx': 'slap', 'gain_db': -4}])
    cam = settled(CPC); L = Layout(cam, M.LABELS)
    k = cam.to_screen(*gpt('const')); L.block(k[0] - 18, k[1] - 18, k[0] + 18, k[1] + 18)
    clip_w = 360 * 0.42
    dummy = Image.new('RGBA', (W, H))
    ghost = Image.new('RGBA', (int(clip_w) + 20, int(302 * 0.42) + 20))
    x, y, w, h = L.place(dummy, ghost, k, [(-260, 60), (-280, 90), (60, 80), (-250, -200)], leader=0)
    PANEL['clip_off'] = (x - k[0], y - k[1])
    add(tag('CONSTANTINOPLE · 13 APR 1204', 35, 12, angle=-1.5), 17.0, 19.1, 'const', cam, L, around(250, 24))
    add(M.mtext('LOOTED: 3 DAYS'), 17.4, 19.1, 'const', cam, L, [(40, 30), (40, 50), (-60, 60)], leader=False, sfx='marker')
    SFX.append({'t': 15.4, 'sfx': 'peel'})

    # ---- E world 19.4-27
    cam = settled(WLD); L = Layout(cam, M.LABELS)
    for ev in M.EVENTS:
        p = cam.to_screen(*M.geo(ev[0], ev[1])); L.block(p[0] - 9, p[1] - 9, p[0] + 9, p[1] + 9)
    k, o = cam.to_screen(*gpt('const')), cam.to_screen(*M.geo(48.8, 109.5))
    arc = bezier((k[0] + 6, k[1] - 4), (o[0] - 8, o[1] + 2), bend=-0.28, n=60)
    L.block(min(a[0] for a in arc), min(a[1] for a in arc) - 4, max(a[0] for a in arc), min(a[1] for a in arc) + 26)
    CARDS.append((21.6, 99, '1206', ['Temujin becomes', 'Genghis Khan.'], 63))
    ink(21.5, 0.9, 99, lambda c: bezier(add_px(c.to_screen(*gpt('const')), 6, -4), add_px(c.to_screen(*M.geo(48.8, 109.5)), -8, 2), bend=-0.28, n=60),
        width=3, dash=(7, 6), arrow=True)
    add(tag('ONON RIVER · 1206', 61, 12, angle=-1.5), 22.7, 99, (48.8, 109.5), cam, L, [(14, 14), (-80, 18), (14, -40)], max_dist=90)
    mid = arc[len(arc) // 2]
    m = M.mtext('ABOUT 6,000 KM', 18, -4)
    x, y, w, h = L.place(dummy, m, mid, [(-80, -46), (-70, -60), (-80, 14)], leader=0)
    add(m, 23.0, 99, xy=(x, y), sfx='marker')
    add(tag('CONSTANTINOPLE · 1204', 62, 10, bg=PAPER, fg=INK, angle=1.5), 23.3, 99, 'const', cam, L, [(-60, 14), (-150, 10), (10, 12)], max_dist=90)

    for t0, t1, _ in MOVES[1:]: SFX.append({'t': t0, 'sfx': 'whoosh'})
    for t_in, t_out, date, lines, seed in CARDS:
        SFX.append({'t': t_in, 'sfx': 'slap'})
        n = len('\n'.join(lines))
        for i in range(0, n, 2): SFX.append({'t': round(t_in + 0.13 + i / FPS, 3), 'sfx': 'type'})
        if t_out < DUR: SFX.append({'t': t_out, 'sfx': 'peel', 'gain_db': -6})
    for t, n in RAIL_STEPS: SFX.append({'t': t, 'sfx': 'tick'})


def add_px(p, dx, dy): return (p[0] + dx, p[1] + dy)


def circle_pts(c, rx, ry, seed):
    import random
    rnd = random.Random(seed); pts = []
    for i in range(0, 400, 6):
        a = math.radians(i - 20); r = 1 + 0.04 * math.sin(i / 37) + rnd.uniform(-0.01, 0.01)
        pts.append((c[0] + rx * r * math.cos(a) * (1 + i / 4000), c[1] + ry * r * math.sin(a)))
    return pts


# ---------------------------------------------------------------- map events (markers), rail, subtitles
MAP_EVENTS = [('zara', 1.4, 'battle'), ('gaillard', 6.6, 'battle'), ('const', 12.8, 'battle'), ((48.8, 109.5), 22.4, 'other')]
CONTEXT = [ev for ev in M.EVENTS if ev[3].split()[0] in ('ROME', 'LE', 'RIGA', 'SYRIA', 'PISA')]   # earlier chapter: dots
ROWS0 = M.ROWS_1202[:-1]
RAIL_STEPS = [(1.4, 1), (6.6, 2), (12.8, 1), (22.4, 1)]
RAIL_ADD = [M.ROWS_1202[-1], M.ROWS_1204[-2], M.ROWS_1204[-1], M.ROWS_1204b[-1], M.ROWS_1206[-1]]
SUBS = [(0.3, 2.8, 'The crusaders had promised Venice 85,000 marks,', 'and they could not pay.'),
        (2.8, 5.0, 'So in November 1202, they took Zara for Venice.', ''),
        (5.6, 10.0, 'In March 1204, Château Gaillard fell', 'after a six-month siege.'),
        (10.6, 15.3, 'On the twelfth of April, the walls were taken.', 'The city was looted for three days.'),
        (15.6, 19.2, 'Its treasures were carried west,', 'many of them to Venice.'),
        (19.6, 27.0, 'Far to the east, in 1206, Temujin was proclaimed Genghis Khan', 'at a great assembly by the Onon River.')]


def draw_markers(c, cam, t):
    for ev in CONTEXT:
        M.memory_marker(c, cam.to_screen(*M.geo(ev[0], ev[1])), ev[2], 6)
    done = [e for e in MAP_EVENTS if e[1] <= t]
    for i, (pl, te, kind) in enumerate(done):
        p = cam.to_screen(*gpt(pl))
        age = len(done) - 1 - i
        if age == 0:
            s, a = slap_env(t, te)
            x, y = p
            if kind == 'battle': mk_x(c, x, y, max(2, int(10 * s)))
            else:
                r = 7 * s; ImageDraw.Draw(c).ellipse([x - r, y - r, x + r, y + r], fill=(245, 238, 220), outline=(52, 40, 28), width=2)
            f = clamp01((t - te) / 0.8)
            if f < 1: pulse_ring(c, x, y, 10 + 26 * ease_out3(f), 0.9 * (1 - f))
        else:
            M.memory_marker(c, p, kind, age)


def draw_rail(c, t):
    rows = list(ROWS0); k = 0
    yoff, slap = 0.0, 1.0
    for ts, n in RAIL_STEPS:
        if t >= ts:
            rows += RAIL_ADD[k:k + n]; k += n
            dur = 0.4 if n == 1 else 0.5
            p = (t - ts) / dur
            yoff = 44 * n * (1 - ease_out3(p)) if p < 1 else 0.0
            s, a = slap_env(t, ts + 3 / FPS)
            slap = s if s > 0 else 0.0
    rail(c, rows, style=RS, yoff=yoff, slap=slap)


def draw_subs(c, t):
    for t0, t1, l1, l2 in SUBS:
        if t0 <= t < t1:
            bottom(c, l1, l2); return
    bottom(c, '', '')


# ---------------------------------------------------------------- frame
_card_cache, _ransom_cache = {}, {}


def paste_env(c, img, x, y, s, a):
    if a <= 0: return
    if s != 1.0:
        w, h = img.size; img = img.resize((max(1, int(w * s)), max(1, int(h * s))), Image.BICUBIC)
        x, y = x + (w - img.width) / 2, y + (h - img.height) / 2
    if a < 1:
        img = img.copy(); img.putalpha(img.getchannel('A').point(lambda v: int(v * a)))
    c.alpha_composite(img, (int(x), int(y)))


def piece_env(t, t_in, t_out):
    s, a = slap_env(t, t_in)
    if t >= t_out:
        s2, a2 = peel_env(t, t_out); s, a = s * s2, a * a2
    return s, a


def frame(fi):
    t = fi / FPS
    cam = camera(t)
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255)); c.paste(cam.render(), (0, 0))
    draw_markers(c, cam, t)
    # inks
    for t0, dur, t_out, fn, kw in INKS:
        if t < t0: continue
        _, a = piece_env(t, t0, t_out)
        if a <= 0.05: continue
        pts = fn(cam)
        ink_path(c, pts, width=kw.get('width', 3), dash=kw.get('dash'), reveal=clamp01((t - t0) / dur), seed=int(t0 * 10))
        if kw.get('arrow') and t - t0 >= dur: arrowhead(c, pts, size=10, width=3)
    # pinned + screen pieces
    for p in PIECES:
        if t < p.t_in or (t >= p.t_out and t - p.t_out > 0.2): continue
        s, a = piece_env(t, p.t_in, p.t_out)
        ax, ay = p.anchor(cam)
        x, y = ax + p.off[0], ay + p.off[1]
        if p.leader and a > 0.5:
            w, h = p.img.size
            nx, ny = min(max(ax, x + 8), x + w - 10), min(max(ay, y + 8), y + h - 10)
            if math.hypot(nx - ax, ny - ay) > 40:
                ink_path(c, [(nx, ny), (ax, ay)], width=2, dash=(3, 4), seed=int(p.t_in * 10))
        paste_env(c, p.img, x, y, s, a)
    # ransom (letter by letter, every 3 frames)
    if RANSOM and RANSOM['t0'] <= t < RANSOM['t_out'] + 0.2:
        n = min(len(RANSOM['text']), int((t - RANSOM['t0']) * 10) + 1)
        key = n
        if key not in _ransom_cache: _ransom_cache[key] = ransom(RANSOM['text'][:n], seed=7, size=34)
        _, a = piece_env(t, RANSOM['t0'], RANSOM['t_out'])
        x, y = RANSOM['xy']
        if t >= 4.0 and t < RANSOM['t_out']:
            w = (RANSOM['w'] - 38) * ease_out3((t - 4.0) / 0.4)
            highlight(c, x + 16, y + RANSOM['h'] - 14, x + 16 + w, h=7, alpha=0.55 * a)
        paste_env(c, _ransom_cache[key], x, y, 1.0, a)
    # panel / clipping
    P_ = PANEL
    if P_ and P_['t_p'] <= t < P_['t_end'] + 0.2:
        px, py = P_['xy']
        k = cam.to_screen(*gpt('const'))
        if t < P_['t_shrink']:
            ink_t = 12.4
            if t >= ink_t:
                ink_path(c, bezier((px + 628, py + 170), (k[0] - 14, k[1] + 2), bend=0.12), width=3, dash=(4, 6),
                         reveal=clamp01((t - ink_t) / 0.35), seed=5)
            paste_env(c, P_['info'], px + 360, py + 14, *slap_env(t, P_['t_i']))
            paste_env(c, P_['paint'], px, py, *slap_env(t, P_['t_p']))
            paste_env(c, P_['date'], px + 400, py + 24, *slap_env(t, P_['t_d']))
        else:
            p = ease_io((t - P_['t_shrink']) / 1.0)
            fa = 1 - clamp01((t - P_['t_shrink']) / 0.35)
            if fa > 0:
                paste_env(c, P_['info'], px + 360, py + 14, 1.0, fa); paste_env(c, P_['date'], px + 400, py + 24, 1.0, fa)
            tx, ty = k[0] + P_['clip_off'][0], k[1] + P_['clip_off'][1]
            sc = 1 - 0.58 * p
            x, y = px + (tx - px) * p, py + (ty - py) * p
            img = P_['paint']
            _, a = piece_env(t, 0, P_['t_end'])
            if p >= 1 and a > 0.5:
                cw, ch = img.width * sc, img.height * sc
                ink_path(c, bezier((x + cw * 0.8, y + ch * 0.3), (k[0] - 8, k[1] + 8), bend=-0.2), width=3, dash=(4, 6),
                         reveal=clamp01((t - P_['t_shrink'] - 1.0) / 0.4), seed=6)
            im2 = img.resize((max(1, int(img.width * sc)), max(1, int(img.height * sc))), Image.BICUBIC)
            paste_env(c, im2, x, y, 1.0, a)
    # title card (merged ticker + narration), typed 1 char/frame
    for t_in, t_out, date, lines, seed in CARDS:
        if t_in <= t < t_out + 0.2:
            n = len('\n'.join(lines))
            typed = min(n, max(0, int((t - t_in - 0.13) * FPS)))
            key = (seed, typed if typed < n else None)
            if key not in _card_cache: _card_cache[key] = title_card(date, lines, seed=seed, typed=key[1])
            s, a = piece_env(t, t_in, t_out)
            paste_env(c, _card_cache[key], 14, 10, s, a)
    draw_rail(c, t)
    draw_subs(c, t)
    return c.convert('RGB')


def render_chunk(args):
    i0, i1, path = args
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', path],
                         stdin=subprocess.PIPE)
    for fi in range(i0, i1):
        p.stdin.write(frame(fi).tobytes())
    p.stdin.close(); p.wait()
    return path


build()

if __name__ == '__main__':
    os.makedirs(paths.out('seg'), exist_ok=True)
    if len(sys.argv) > 2 and sys.argv[1] == '--frames':
        for f in map(int, sys.argv[2].split(',')):
            q = paths.out(f'qc_{f:04d}.png'); frame(f).save(q); print(q)
        sys.exit()
    json.dump(sorted(SFX, key=lambda e: e['t']), open(paths.out('events.json'), 'w'), indent=0)
    n = int(DUR * FPS); k = 4
    chunks = [(n * i // k, n * (i + 1) // k, paths.out('seg', f's{i}.mp4')) for i in range(k)]
    with Pool(k) as pool:
        segs = pool.map(render_chunk, chunks)
    open(paths.out('seg', 'list.txt'), 'w').write(''.join(f"file '{os.path.abspath(s)}'\n" for s in segs))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', paths.out('seg', 'list.txt'), '-c', 'copy', paths.out('anim_silent.mp4')], check=True)
    print(paths.out('anim_silent.mp4'), 'events:', len(SFX))
