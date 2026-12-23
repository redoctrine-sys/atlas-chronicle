"""War-level army animation, Pillow only (no Node/resvg): Windows and Linux render the same pixels.
Drawn per frame by block_engine on top of the baked war map. All geometry is in lon/lat + km, so camera pan / crossfade is handled by the engine's screen_xy.

Data (shot['war']), all optional; a war shot without these stays fully static (baked by war_v18):
  blocks[i].path    [[lon,lat],...]  where the block starts and how it gets to its final position (block lon/lat). Sourced routes only.
  blocks[i].breaks  true             this block scatters and fades after contact (the side that breaks / retreats)
  blocks[i].arrow   true             a war arrow grows along this block's path before it moves (max 2 per side)
  blocks[i].arrow_tipe / arrow_style micro arrow type + style (TERKUNCI Skipper 2026-12-22 13:50
                                     "Kunci" gradient A): arrow_style="gradasi-alpha-A" (tail
                                     transparent -> head opaque; rout reversed), arrow_tipe in
                                     serang|flank|mundur|rout|tembakan. Aliases panah_tipe /
                                     panah_gaya accepted. Undeclared = legacy solid war arrow.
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

def spec(war, pasukan=None):   # pasukan='banner-shield' ep2+ terkunci (Skipper 2026-12-21 17:47 "Aki suka no 3")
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
            _ar = b.get('arrow')
            _tipe = b.get('arrow_tipe') or b.get('panah_tipe')
            _gaya = b.get('arrow_style') or b.get('panah_gaya')
            if isinstance(_ar, dict):
                _tipe = _tipe or _ar.get('tipe') or _ar.get('type')
                _gaya = _gaya or _ar.get('gaya') or _ar.get('style')
            elif isinstance(_ar, str):
                _tipe = _tipe or _ar
            arrows[len(arrows)] = dict(side=b['side'], path=smooth, fill=fill, edge=edge,
                                       tipe=_tipe, gaya=_gaya)
    c = war.get('contact')
    return dict(units=units, arrows=list(arrows.values()), contact=(c['lon'], c['lat']) if c else None, pasukan=pasukan)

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

def _draw_arrow_gradasi(d, P, frac, fill, edge, fade_a, tipe, S, lebar=1.0):
    """Panah micro gradasi A TERKUNCI Skipper 2026-12-22 13:50: alpha ekor
    transparan -> kepala pekat per segmen (rout satu-satunya terbalik,
    makin hilang; mundur putus-putus; tembakan titik membesar+pekat;
    flank lebih tipis). P sudah px supersampled."""
    n = max(2, int(len(P) * frac))
    if n < 3: return
    Q = P[:n]
    cum = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; tot = cum[-1] + 1e-9
    u = cum / tot
    if tipe == 'tembakan':
        # titik diinterpolasi sepanjang jalur (path data bisa jarang titiknya)
        _tgt = np.r_[np.arange(0, tot, 18 * S), tot]
        _qx = np.interp(_tgt, cum, Q[:, 0]); _qy = np.interp(_tgt, cum, Q[:, 1])
        for _d_along, _x, _y in zip(_tgt, _qx, _qy):
            _u = _d_along / tot
            f = 0.08 + 0.92 * _u; r = (2 + 7 * _u) * S
            al = int(255 * 0.85 * fade_a * f)
            d.ellipse([_x-r, _y-r, _x+r, _y+r], fill=fill + (al,))
        return
    w0, w1 = ((3 * S, 8 * S) if tipe == 'flank' else (5 * S, 14 * S))
    w0, w1 = w0 * lebar, w1 * lebar
    w = w0 + (w1 - w0) * u
    dv = np.gradient(Q, axis=0); dv /= np.hypot(dv[:, 0], dv[:, 1])[:, None] + 1e-9
    nrm = np.stack([-dv[:, 1], dv[:, 0]], 1)
    left = Q + nrm * (w / 2)[:, None]; right = Q - nrm * (w / 2)[:, None]
    for i in range(len(Q) - 1):
        um = 0.5 * (u[i] + u[i + 1])
        if tipe == 'mundur' and int(um * 8) % 2 == 1: continue   # putus-putus, blok utuh
        f = (1.0 - um) if tipe == 'rout' else um                  # rout gradasi terbalik
        al = int(255 * 0.85 * fade_a * (0.08 + 0.92 * f))
        quad = [tuple(left[i]), tuple(left[i+1]), tuple(right[i+1]), tuple(right[i])]
        if tipe == 'rout':   # berongga: isi sangat tipis, tepi yang terbaca
            d.polygon(quad, fill=fill + (int(al * 0.35),), outline=edge + (al,))
        else:
            d.polygon(quad, fill=fill + (al,))
    tip = Q[-1] + dv[-1] * 26 * S; hw = w1 * 1.1
    f_head = 0.25 if tipe == 'rout' else 1.0
    al = int(255 * 0.85 * fade_a * f_head)
    d.polygon([tuple(Q[-1] + nrm[-1] * hw), tuple(tip), tuple(Q[-1] - nrm[-1] * hw)],
              fill=fill + (al,))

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
        if str(ar.get('gaya') or '').startswith('gradasi-alpha'):
            _draw_arrow_gradasi(d, P, frac, ar['fill'], ar['edge'], fade_a, ar.get('tipe'), S)
            continue
        poly = _arrow_poly(P, frac, 5 * S, 14 * S, 26 * S)
        if poly:
            al = int(255 * 0.85 * fade_a); d.polygon(poly, fill=ar['fill'] + (al,), outline=ar['edge'] + (al,))
    # formasi grid->organik saat kontak (micro resmi ep2+ 2026-12-22 rekomendasi A;
    # berlaku juga war ber-contact): sel grid rapi sebelum kontak, menyebar organik
    # deterministik sesudah X kontak muncul (3.0-3.8). Pihak breaks tetap scatter+fade.
    morph = _ease((t - 3.0) / 0.8) if sp['contact'] else 0.0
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
        if sp.get('pasukan') == 'banner-shield':   # satu banner per unit bergerak; pecah = banner bergeser + memudar
            try:
                from symbols import draw_banner, banner_size
            except ImportError:
                from mapstyle.symbols import draw_banner, banner_size
            bx, by, al = pos[0], pos[1] + T / 2, 255
            if brk > 0 and cx_:
                off = dv * rng.uniform(34, 96) * S / 2 + rng.normal(0, 16 * S / 2, 2)
                bx += off[0] * brk; by += off[1] * brk; al = int(255 * (1 - 0.45 * brk))
            w_, h_ = banner_size(L, S); draw_banner(d, bx, by, u['fill'], w_, h_, alpha=al)
            continue
        rng_m = np.random.default_rng(7700 + u['k'] + 31 * len(u['side']))   # rng terpisah: urutan rng breaks lama tidak berubah
        org = [(rng_m.normal(0, 0.38), rng_m.normal(0, 0.38), rng_m.normal(0, 0.20))
               for _ in range(u['cols'] * u['rows'])]
        for i in range(u['cols']):
            for j in range(u['rows']):
                uu = -L / 2 + cw * (i + .5); vv = -T / 2 + ch * (j + .5)
                px, py = pos[0] + uu * c - vv * s, pos[1] + uu * s + vv * c; rot = ang; al = 255
                if morph > 0:
                    ox, oy, orot = org[i * u['rows'] + j]
                    px += ox * cw * morph; py += oy * ch * morph; rot = ang + orot * morph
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


def _ppk(sp, to_px):
    ref = sp['units'][0]['path'][-1]; a = to_px(ref[0], ref[1]); b = to_px(ref[0] + 0.02, ref[1])
    return math.hypot(b[0] - a[0], b[1] - a[1]) / (0.02 * 111.32 * math.cos(math.radians(ref[1])))

def footprint(sp, to_px, t_from=None, t_to=None):
    """Screen rects (x0,y0,x1,y1) the army layer can cover, for still-slot choice and the overlap gate.
    t_from/t_to None = whole animation (every platoon along its whole path, arrows, contact X).
    Given (lt seconds since shot start): only what is on screen in that window: platoons at their moving position, arrows while visible, X once it appears."""
    out = []; ppk = _ppk(sp, to_px)
    win = None if t_from is None else (t_from - T0, (t_to if t_to is not None else t_from) - T0)
    ts = None if win is None else [win[0] + (win[1] - win[0]) * k / 8 for k in range(9)]
    def _rect(u, P, prog, extra):
        pos, _ = _sample(P, prog); ang = _tangent(P, min(max(prog, 0.0), 0.999)) + math.pi / 2
        w = _ease((prog - 0.8) / 0.2); dA = ((u['rot'] - ang + math.pi / 2) % math.pi) - math.pi / 2
        ang = ang + dA * w if prog > 0 else u['rot']
        if sp.get('pasukan') == 'banner-shield':   # tapak banner menjulang ke atas dari alas tiang
            w_ = max(18.0, min(30.0, u['len_km'] * ppk * 0.35)); h_ = w_ * 104.0 / 38.0; base_ = pos[1] + u['thick_km'] * ppk / 2
            return (pos[0] - 7 * w_ / 38 - 4 - extra, base_ - h_ - 11 * h_ / 104 - 4 - extra,
                    pos[0] + 3 * w_ / 38 + w_ + 5 * w_ / 38 + 4 + extra, base_ + 5 * h_ / 104 + 4 + extra)
        if sp['contact']: extra += 12   # morph grid->organik: sel menyebar +-0,4 sel sesudah kontak
        pts = _poly_sq(pos[0], pos[1], u['len_km'] * ppk, u['thick_km'] * ppk, ang)
        return (min(p[0] for p in pts) - 4 - extra, min(p[1] for p in pts) - 4 - extra, max(p[0] for p in pts) + 4 + extra, max(p[1] for p in pts) + 4 + extra)
    for u in sp['units']:
        P = np.array([to_px(lo, la) for lo, la in u['path']], float)
        t0 = 1.0 + 0.07 * u['k']
        if ts is None:
            n = max(4, int(np.hypot(*np.diff(P, axis=0).T).sum() / 12))
            for k in range(n + 1): out.append(_rect(u, P, k / n, 60 if (u['breaks'] and k == n) else 0))
        else:
            for t in ts:
                tt = min(max(t, 0.0), DUR); prog = _ease((tt - t0) / (3.0 - t0))
                out.append(_rect(u, P, prog, 60 if (u['breaks'] and tt >= 3.8) else 0))
    for ar in sp['arrows']:
        P = np.array([to_px(lo, la) for lo, la in ar['path']], float)
        if ts is not None and not any(min(max(t, 0.0), DUR) < 3.7 for t in ts): continue
        n = max(2, int(np.hypot(*np.diff(P, axis=0).T).sum() / 12))
        for k in range(n + 1):
            pos, _ = _sample(P, k / n); out.append((pos[0] - 20, pos[1] - 20, pos[0] + 20, pos[1] + 20))
    if sp['contact'] and (ts is None or any(min(max(t, 0.0), DUR) >= 3.0 for t in ts)):
        x, y = to_px(*sp['contact']); out.append((x - 24, y - 24, x + 24, y + 24))
    return out


def static_boxes(war, to_px, pad=6, pasukan=None):
    """Screen rects of the BAKED platoon blocks (those without 'path', drawn by war_v18 into the map) so a still avoids them too.
    Same geometry as war_v18: absolute schema = lon/lat centre + angle_deg (ring_km > 0: on a ring around the site), old schema = deg on a ring around the site."""
    blocks = [b for b in (war or {}).get('blocks', []) if not b.get('path')]
    if not blocks: return []
    site = war.get('site'); sp_ = to_px(site['lon'], site['lat']) if site else None
    out = []
    for b in blocks:
        if 'lon' in b:
            ref = (b['lon'], b['lat'])
        elif site: ref = (site['lon'], site['lat'])
        else: continue
        a0 = to_px(ref[0], ref[1]); a1 = to_px(ref[0] + 0.02, ref[1])
        ppk = math.hypot(a1[0] - a0[0], a1[1] - a0[1]) / (0.02 * 111.32 * math.cos(math.radians(ref[1])))
        L, T = b['len_km'] * ppk, b['thick_km'] * ppk
        if 'lon' in b and not b.get('ring_km', 0) > 0:
            cx, cy = a0; rot = math.radians(b.get('angle_deg', 0))
        elif sp_:
            a = math.radians(b.get('angle_deg', b.get('deg', 0))); r = max(b['ring_km'] * ppk, 36 + T / 2)
            cx, cy = sp_[0] + r * math.cos(a), sp_[1] + r * math.sin(a); rot = a + math.pi / 2
        else: continue
        if pasukan == 'banner-shield':
            w_ = max(18.0, min(30.0, L * 0.35)); h_ = w_ * 104.0 / 38.0; base_ = cy + T / 2
            out.append((cx - 7 * w_ / 38 - pad, base_ - h_ - 11 * h_ / 104 - pad,
                        cx + 3 * w_ / 38 + w_ + 5 * w_ / 38 + pad, base_ + 5 * h_ / 104 + pad)); continue
        pts = _poly_sq(cx, cy, L, T, rot)
        out.append((min(p[0] for p in pts) - pad, min(p[1] for p in pts) - pad, max(p[0] for p in pts) + pad, max(p[1] for p in pts) + pad))
    return out
