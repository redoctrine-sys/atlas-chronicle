"""War-level army animation, Pillow only (no Node/resvg): Windows and Linux render the same pixels.
Drawn per frame by block_engine on top of the baked war map. All geometry is in lon/lat + km, so camera pan / crossfade is handled by the engine's screen_xy.

Data (shot['war']), all optional; a war shot without these stays fully static (baked by war_v18):
  blocks[i].path    [[lon,lat],...]  where the block starts and how it gets to its final position (block lon/lat). Sourced routes only.
  blocks[i].breaks  true             this block scatters and fades after contact (the side that breaks / retreats)
  blocks[i].arrow   true             a war arrow grows along this block's path before it moves (max 2 per side)
  contact           {lon,lat}        where the X appears (required when any block breaks)
Beats (seconds after the animation start T0): arrow grows 0-1, blocks approach 1-3, contact X 3.0-3.4, arrows fade 3.2-3.7, break 3.8-5.4, hold to 6.
Rules (docs 3.4): no path = no arrow; blocks move straight along their path, flat to the front, settling into the sourced orientation at the end."""
import math
import numpy as np
from PIL import Image, ImageDraw

T0 = 1.0          # seconds after shot start (camera crossfade is 1.6 s)
DUR = 6.0
SS = 2            # supersample for the unit layer

def _ease(x):
    q = min(max(x, 0.0), 1.0); return q * q * (3 - 2 * q)

def _chaikin(P, n=2):
    P = np.asarray(P, float)
    for _ in range(n):
        Q = [P[0]]
        for a, b in zip(P[:-1], P[1:]): Q += [0.75 * a + 0.25 * b, 0.25 * a + 0.75 * b]
        Q.append(P[-1]); P = np.array(Q)
    return P

def has_anim(shot):
    w = shot.get('war') or {}
    return any(b.get('path') for b in w.get('blocks', []))

def spec(war):
    """Platoon list from shot['war'] (absolute lon/lat schema)."""
    side_k = {}; units = []; arrows = {}
    for b in war.get('blocks', []):
        if not b.get('path') or 'lon' not in b: continue
        k = side_k.get(b['side'], 0); side_k[b['side']] = k + 1
        fill = tuple(b['color']); edge = tuple(int(c * 0.5) for c in fill)
        path = [list(p) for p in b['path']] + [[b['lon'], b['lat']]]
        smooth = _chaikin(path, 2)
        units.append(dict(side=b['side'], k=k, fill=fill, edge=edge, len_km=b['len_km'], thick_km=b['thick_km'],
                          cols=max(3, int(round(b['len_km'] / 0.35))), rows=max(1, int(round(b['thick_km'] / 0.35))),
                          rot=math.radians(b.get('angle_deg', 0)), path=smooth, breaks=bool(b.get('breaks')), label=b.get('label')))
        if b.get('arrow') and len([a for a in arrows.values() if a['side'] == b['side']]) < 2:
            arrows[len(arrows)] = dict(side=b['side'], path=smooth, fill=fill, edge=edge)
    c = war.get('contact')
    return dict(units=units, arrows=list(arrows.values()), contact=(c['lon'], c['lat']) if c else None)

def _sample(P, u):
    seg = np.hypot(*np.diff(P, axis=0).T); c = np.r_[0, np.cumsum(seg)]; d = u * c[-1]
    return np.array([np.interp(d, c, P[:, 0]), np.interp(d, c, P[:, 1])]), c

def _tangent(P, u):
    seg = np.hypot(*np.diff(P, axis=0).T); L = seg.sum() + 1e-9; e = 0.02
    a, _ = _sample(P, max(u - e, 0)); b, _ = _sample(P, min(u + e, 1)); return math.atan2(b[1] - a[1], b[0] - a[0])

def _poly_sq(x, y, w, h, ang):
    c, s = math.cos(ang), math.sin(ang)
    return [(x + u * c - v * s, y + u * s + v * c) for u, v in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]

def _arrow_poly(P, frac, w0, w1, head):
    n = max(2, int(len(P) * frac))
    if n < 3: return None
    Q = P[:n]; d = np.gradient(Q, axis=0); d /= np.hypot(d[:, 0], d[:, 1])[:, None] + 1e-9; nrm = np.stack([-d[:, 1], d[:, 0]], 1)
    cum = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; tot = cum[-1] + 1e-9
    w = w0 + (w1 - w0) * (cum / tot); body_end = max(1, n - 1)
    left = Q + nrm * (w / 2)[:, None]; right = Q - nrm * (w / 2)[:, None]
    tip = Q[-1] + d[-1] * head; hw = w1 * 1.1
    return [tuple(p) for p in left] + [tuple(Q[-1] + nrm[-1] * hw), tuple(tip), tuple(Q[-1] - nrm[-1] * hw)] + [tuple(p) for p in right[::-1]]

def draw(frame, sp, lt, to_px):
    """frame: RGBA/RGB PIL image (map area at its origin); lt: seconds since shot start; to_px(lon, lat) -> frame px."""
    t = lt - T0
    if t < 0: t = 0.0
    t = min(t, DUR)
    W, H = frame.size
    # px per km at the contact / first unit
    ref = sp['units'][0]['path'][-1]; a = to_px(ref[0], ref[1]); b = to_px(ref[0] + 0.02, ref[1])
    ppk = math.hypot(b[0] - a[0], b[1] - a[1]) / (0.02 * 111.32 * math.cos(math.radians(ref[1])))
    lay = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    S = SS
    cx_ = to_px(*sp['contact']) if sp['contact'] else None
    # war arrows: grow first, fade as the X appears
    fade_a = 1.0 - _ease((t - 3.2) / 0.5)   # arrows under the blocks, already thin when the X appears (3.0-3.4)
    for ar in sp['arrows']:
        frac = _ease(t / 1.0)
        if frac <= 0 or fade_a <= 0: continue
        P = np.array([to_px(lo, la) for lo, la in ar['path']]) * S
        poly = _arrow_poly(P, frac, 5 * S, 14 * S, 26 * S)
        if poly:
            al = int(255 * 0.85 * fade_a); d.polygon(poly, fill=ar['fill'] + (al,), outline=ar['edge'] + (al,))
    # platoons
    for u in sp['units']:
        P = np.array([to_px(lo, la) for lo, la in u['path']]) * S
        t0 = 1.0 + 0.07 * u['k']; prog = _ease((t - t0) / (3.0 - t0))
        pos, _c = _sample(P, prog)
        ang = _tangent(P, min(max(prog, 0.0), 0.999)) + math.pi / 2
        w = _ease((prog - 0.8) / 0.2); dA = ((u['rot'] - ang + math.pi / 2) % math.pi) - math.pi / 2
        ang = ang + dA * w if prog > 0 else u['rot']
        L, T = u['len_km'] * ppk * S, u['thick_km'] * ppk * S
        cw, ch = L / u['cols'], T / u['rows']; gap = 3.2 * S / 2 * 1.0
        brk = _ease((t - 3.8) / 1.6) if u['breaks'] else 0.0
        rng = np.random.default_rng(1204 + u['k'] + 31 * len(u['side']))
        if brk > 0 and cx_:
            dv = np.array([pos[0] / S - cx_[0], pos[1] / S - cx_[1]]); dv /= np.hypot(*dv) + 1e-9
        c, s = math.cos(ang), math.sin(ang)
        for i in range(u['cols']):
            for j in range(u['rows']):
                uu = -L / 2 + cw * (i + .5); vv = -T / 2 + ch * (j + .5)
                px, py = pos[0] + uu * c - vv * s, pos[1] + uu * s + vv * c; rot = ang; al = 255
                if brk > 0 and cx_:
                    off = dv * rng.uniform(34, 96) * S / 2 + rng.normal(0, 16 * S / 2, 2); r_ = float(rng.uniform(-1.2, 1.2))
                    px += off[0] * brk; py += off[1] * brk; rot = ang + r_ * brk; al = int(255 * (1 - 0.45 * brk))
                d.polygon(_poly_sq(px, py, cw - gap, ch - gap, rot), fill=u['fill'] + (al,), outline=u['edge'] + (al,))
    # contact X (red, no halo)
    if cx_ and t >= 3.0:
        g = _ease((t - 3.0) / 0.4); r = 17 * g * S / 2 * 1.0
        x, y = cx_[0] * S, cx_[1] * S
        d.line([x - r, y - r, x + r, y + r], fill=(200, 25, 35, 255), width=int(7 * S / 2)); d.line([x - r, y + r, x + r, y - r], fill=(200, 25, 35, 255), width=int(7 * S / 2))
    lay = lay.resize((W, H), Image.LANCZOS)
    base = frame.convert('RGBA'); base.alpha_composite(lay)
    return base.convert(frame.mode)
