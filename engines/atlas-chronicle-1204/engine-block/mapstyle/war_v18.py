"""War-level map drawer = the agreed v18-hybrid war reference (build_war18.py, bf57070) turned into a callable function, driven by per-shot data.
Same pipeline and constants as the reference: beige DEM base with weakened relief (calib_war.json), no wash, dashed sepia borders,
valley-snapped river, ink hills/mountains first, hachure, stipple, meadow tufts, tree groups, houses/church, platoon blocks (grid of small squares),
siege lines, halo labels. Nothing about Chateau Gaillard is hardcoded: site, rivers, towns, bridge, blocks, arcs and labels come from shot['war'].
NOT drawn here (engine adds them per shot): date card, legend, scale, frame, compass, pins/tags, shields, movement arrows.
NOT in this version: the reference's Node/resvg vector layer (trees/hills as SVG) and the 6 s platoon animation; symbols are rastered at the 2x render size.
Returns the same dict shape as tactical_v17.render_tactical: img, land, rel, wash, finish, names, boxes, overlaps, dropped, trees.

shot['war'] schema (lengths in km, angles in degrees, 0 = east, clockwise on screen):
  site:   {lon, lat}                                   centre; castle icon
  rivers: [Natural Earth river names]
  towns:  [{lon, lat, houses, church}]
  bridge: {lon, lat, fort}
  sides:  {id: {fill:[r,g,b], edge:[r,g,b]}}
  blocks: [{side, ring_km, deg, len_km, thick_km, cols, rows}]   placed on a ring around the site, front tangent to the ring
  arcs:   [{r_km, from, to, side, dash, gap, w, label}]          siege lines
  labels: [{text, dx_km, dy_km, size, italic, bold, track, side}] relative to the site
"""
import math, json, os
from info import *
from sym16 import *
from symbols import house, church, hachure, tuft, rot_rect, draw_block, draw_banner, banner_size
from kit import castle_icon, tower_icon, render_base, to_rgba, shadow_pass, mean_lab

_CAL = None
def _calib():
    global _CAL
    if _CAL is None: _CAL = json.load(open(os.path.join(HERE, 'calib_war.json')))
    return _CAL

def render_war(v, clio, war, seeds=None, avoid=(), grey=(), inside=None, pasukan=None, label_hierarki=False, level='war'):   # pasukan='banner-shield' + label_hierarki ep2+ terkunci (Skipper 2026-12-21 17:47/18:04-18:11); level='micro' resmi ep2+ 30 km (Skipper 2026-12-22 16:05 memilih B zoom 30 + sungai Cannae KHUSUS micro, menggantikan 60 km): blok/label sama, sungai micro lebar pale blue-grey tepi arsir, pohon+gunung ditahan sampai vonis terbuka, banner ditahan pemanggil
    CAL = _calib(); F = lambda t: t * S
    P = lambda lo, la: tuple(float(a) for a in v.proj(lo, la))
    kmpx = 1000.0 / v.mpp                                   # working px per km
    site = war.get('site'); gx, gy = P(site['lon'], site['lat']) if site else (W / 2.0, H / 2.0)   # no site = terrain-only war shot (pins/shields come from the engine)
    RB = dict(gain=CAL['gain'], palette='beige', dL=CAL['dL'], cs=CAL['cs'], tint=0.4, sea=(241, 236, 225), coast_alpha=1.0, contour=25, contour_alpha=0.22)   # flat coastal war shots (B8-05..10 Constantinople) read almost blank cream: full-strength coast line + faint 25 m contours give the land texture without changing the locked palette/glyphs (review v2 G8)
    seeds = seeds or [(-1.5, 50.2), (0.0, 50.2), (-3.0, 49.0), (-2, 48.6)]
    img, land, rel, fac = render_base(v, seeds, None, **RB)   # pass 1: land mask for symbol placement
    # ---- rivers (named, valley-snapped)
    river = []   # [(nama, pts)] nama untuk label sungai cerita hierarki ep2+
    bb = box(*v.bbox)
    from tactical_v17 import load_rivers_all
    _riv = load_rivers(tuple(war['rivers'])) if war.get('rivers') else load_rivers_all()   # no list in the data = every Natural Earth river crossing the view
    for n_, g in _riv:
        gi = g.intersection(bb)
        for ls in (gi.geoms if hasattr(gi, 'geoms') else [gi]):
            if ls.is_empty or ls.geom_type != 'LineString' or ls.length < (0.01 if war.get('rivers') else 0.06): continue
            c = np.array(ls.coords); x, y = v.proj(c[:, 0], c[:, 1]); river.append((n_, valley_path(v, np.stack([x, y], 1))))
    rmask = Image.new('L', (W, H), 0); rd = ImageDraw.Draw(rmask)
    for _rn, vp in river: rd.line([tuple(p) for p in vp], fill=255, width=int(F(10)))
    rmask = np.asarray(rmask) > 0
    es = cv2.GaussianBlur(v.elev.astype(np.float32), (0, 0), 2 * S)
    gy_, gx_ = np.gradient(es, v.mpp); tan = np.hypot(gx_, gy_)
    hab = es - ndi.minimum_filter(es, size=int(70 * S))
    rdist = cv2.distanceTransform((~rmask).astype(np.uint8), cv2.DIST_L2, 5)
    mead = ((hab < 5) & (tan < 0.05) & (rdist < F(55)) & land).astype(np.float32); mead = cv2.GaussianBlur(mead, (0, 0), F(5))
    def apply_mead(im): return im * (1 - 0.5 * mead[..., None]) + np.array([168, 186, 122], np.float32) * 0.5 * mead[..., None]   # meadow a touch deeper (G8 pale war)
    # ---- layout from data
    dark = lambda c: tuple(int(x * 0.5) for x in c)
    sides = {k: (tuple(s['fill']), tuple(s['edge'])) for k, s in war.get('sides', {}).items()}
    blocks = []
    for b in war.get('blocks', []):
        if 'lon' in b:   # absolute schema (Muse): lon/lat centre, angle_deg = block axis, ring_km > 0 = garrison ring around the site, colour per block
            fill = tuple(b['color']); edge = dark(fill); sides.setdefault(b['side'], (fill, edge))
            cols = max(3, int(round(b['len_km'] / 0.35))); rows = max(1, int(round(b['thick_km'] / 0.35)))
            if b.get('ring_km', 0) > 0:
                a = math.radians(b.get('angle_deg', 0)); r = max(b['ring_km'] * kmpx, F(36) + b['thick_km'] * kmpx / 2); bx_, by_ = gx + r * math.cos(a), gy + r * math.sin(a); rot = a + math.pi / 2
            else:
                bx_, by_ = P(b['lon'], b['lat']); rot = math.radians(b.get('angle_deg', 0))
            blocks.append((bx_, by_, b['len_km'] * kmpx, b['thick_km'] * kmpx, rot, fill, edge, cols, rows, b['side'], bool(b.get('path'))))   # [10] animated by war_anim (not baked)
        else:
            a = math.radians(b['deg']); r = b['ring_km'] * kmpx
            fill, edge = sides[b['side']]
            blocks.append((gx + r * math.cos(a), gy + r * math.sin(a), b['len_km'] * kmpx, b['thick_km'] * kmpx, a + math.pi / 2, fill, edge, b.get('cols', 6), b.get('rows', 2), b['side'], False))
    keep = np.zeros((H, W), np.uint8)
    def keep_poly(pts): cv2.fillPoly(keep, [np.array(pts, np.int32)], 1)
    def keep_rect(b, m=0): keep_poly([(b[0] - m, b[1] - m), (b[2] + m, b[1] - m), (b[2] + m, b[3] + m), (b[0] - m, b[3] + m)])
    def banner_box(b):   # kotak banner varian 3: alas tiang di tepi bawah tapak blok, kain menjulang ke atas
        w_, h_ = banner_size(b[2], S); base_ = b[1] + b[3] / 2
        return (b[0] - 7 * w_ / 38, base_ - h_ - 11 * h_ / 104, b[0] + 3 * w_ / 38 + w_ + 5 * w_ / 38, base_ + 5 * h_ / 104)
    for b in blocks:
        if pasukan == 'banner-shield' and not b[10]: keep_rect(banner_box(b), F(5))
        else: keep_poly(rot_rect(b[0], b[1], b[2] + F(10), b[3] + F(10), b[4]))
    if site: keep_poly([(gx + F(74) * math.cos(t), gy + F(74) * math.sin(t) - F(8)) for t in np.linspace(0, 6.283, 24)])
    for z in avoid: keep_rect(z, F(4))
    labels = []
    def lbl_box(x, y, t, sz, tr, bold=True):
        f = font(sz * S, bold=bold); lines = t.split('\n'); w_ = max(text_w(f, l, tr * S) for l in lines); h_ = sz * S * 1.12 * len(lines)
        return (x - w_ / 2, y - h_ / 2, x + w_ / 2, y + h_ / 2)
    dropped = []; placed_b = []; leaders = []
    block_boxes = [banner_box(b) if pasukan == 'banner-shield' and not b[10] else
                   (min(p[0] for p in rot_rect(b[0], b[1], b[2], b[3], b[4])), min(p[1] for p in rot_rect(b[0], b[1], b[2], b[3], b[4])), max(p[0] for p in rot_rect(b[0], b[1], b[2], b[3], b[4])), max(p[1] for p in rot_rect(b[0], b[1], b[2], b[3], b[4]))) for b in blocks]
    if site: block_boxes.append((gx - F(36), gy - F(36), gx + F(36), gy + F(36)))
    for lb in war.get('labels', []):
        x, y = (P(lb['lon'], lb['lat']) if 'lon' in lb else (gx, gy)); x += lb.get('dx_km', 0) * kmpx; y += lb.get('dy_km', 0) * kmpx
        if label_hierarki and lb.get('side') in sides:   # pasukan B: label kecil warna faksi di bawah klaster banner sisinya
            _bb = [banner_box(b) for b in blocks if b[9] == lb['side'] and not b[10]]
            if _bb:
                x = sum((b[0] + b[2]) / 2 for b in _bb) / len(_bb)
                y = max(b[3] for b in _bb) + lb.get('size', 14) * S * 0.9
                lb = dict(lb, size=min(lb.get('size', 14), 14), italic=False, bold=True)
        if 'italic' not in lb: lb = dict(lb, italic=not lb['text'].isupper())
        sz, tr, bold = lb.get('size', 17), lb.get('track', 0), lb.get('bold', not lb.get('italic', False))
        bx_ = lbl_box(x, y, lb['text'], sz, tr, bold)
        if site and not (bx_[2] < gx - F(36) or bx_[0] > gx + F(36) or bx_[3] < gy - F(36) or bx_[1] > gy + F(36)):   # label must not sit under the castle icon: slide it clear of the icon (below, or above if it was above)
            hh = bx_[3] - bx_[1]; y = gy + F(38) + hh / 2 if y >= gy else gy - F(38) - hh / 2; bx_ = lbl_box(x, y, lb['text'], sz, tr, bold)
        _vis = inside if inside else (0, 0, W, H)   # label box fully in the visible window, never cut by the frame edge (2026-12-19)
        _in = lambda bb: bb[0] >= _vis[0] + 4 * S and bb[1] >= _vis[1] + 4 * S and bb[2] <= _vis[2] - 4 * S and bb[3] <= _vis[3] - 4 * S
        if not _in(bx_):
            x = min(max(x, _vis[0] + (bx_[2] - bx_[0]) / 2 + 4 * S), _vis[2] - (bx_[2] - bx_[0]) / 2 - 4 * S)
            y = min(max(y, _vis[1] + (bx_[3] - bx_[1]) / 2 + 4 * S), _vis[3] - (bx_[3] - bx_[1]) / 2 - 4 * S)
            bx_ = lbl_box(x, y, lb['text'], sz, tr, bold)
            if not _in(bx_): dropped.append((lb['text'], 'outside frame')); continue
        hit = lambda bb: any(not (bb[2] + 4 * S <= q[0] or q[2] + 4 * S <= bb[0] or bb[3] + 3 * S <= q[1] or q[3] + 3 * S <= bb[1]) for q in list(avoid) + placed_b + block_boxes)
        ax0, ay0 = x, y
        if hit(bx_):   # collision: slide the label outward (8 directions, growing radius) and tie it to its anchor with a leader line
            found = None
            for rr in (F(34), F(58), F(86), F(120)):
                for ang in range(0, 360, 45):
                    cx_, cy_ = ax0 + rr * math.cos(math.radians(ang)), ay0 + rr * math.sin(math.radians(ang)); bb = lbl_box(cx_, cy_, lb['text'], sz, tr, bold)
                    if _in(bb) and not hit(bb): found = (cx_, cy_, bb); break
                if found: break
            if not found: dropped.append((lb['text'], 'avoid zone / overlaps label')); continue
            x, y, bx_ = found; leaders.append((ax0, ay0, x, y, bx_))
        placed_b.append(bx_); labels.append((lb, x, y, sz, tr, bold)); keep_rect(bx_, F(10))
    for t in war.get('towns', []):
        x, y = P(t['lon'], t['lat']); keep_rect((x - F(40), y - F(30), x + F(40), y + F(30)), 0)
    if war.get('bridge'):
        x, y = P(war['bridge']['lon'], war['bridge']['lat']); keep_rect((x - F(40), y - F(18), x + F(40), y + F(18)), 0)
    keep = cv2.dilate(keep, np.ones((int(F(4)), int(F(4))), np.uint8)) > 0
    keep_h = cv2.dilate(keep.astype(np.uint8), np.ones((int(F(32)), int(F(32))), np.uint8)) > 0
    keep_t = cv2.dilate(keep.astype(np.uint8), np.ones((int(F(30)), int(F(30))), np.uint8)) > 0
    keep |= rmask; keep_h |= rmask; keep_t |= rmask
    # ---- terrain symbols (same order/constants as the reference)
    ter = Image.new('RGBA', (W, H), (0, 0, 0, 0)); td = ImageDraw.Draw(ter)
    sym = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sym); rng = np.random.default_rng(11)
    for _rn, vp in river:
        if level == 'micro':   # sungai Cannae TERKUNCI khusus micro (Skipper 2026-12-22 16:05 B): lebar +-44/1920 lebar frame, pale blue-grey berlapis; war tidak berubah
            _rw = W * 44.0 / 1920.0
            river_ribbon(td, vp, _rw, fill=(158, 176, 172), edge=(92, 78, 58), under=(196, 178, 140))
            _off1, _off2, _tick0, _tick1 = _rw * 0.62, _rw * 0.85, _rw * 0.58, _rw * 0.82
        else:
            river_ribbon(td, vp, F(8)); _off1, _off2, _tick0, _tick1 = F(10), F(15), F(12), F(17)
        t_ = np.gradient(vp, axis=0); t_ /= np.hypot(t_[:, 0], t_[:, 1])[:, None] + 1e-9; nr = np.stack([-t_[:, 1], t_[:, 0]], 1)
        seg = np.hypot(*np.diff(vp, axis=0).T); cum = np.r_[0, np.cumsum(seg)]
        for off in (_off1, _off2, -_off1, -_off2):
            wv = off + np.sign(off) * F(1.6) * np.sin(cum / F(7) * 1.0)
            td.line([tuple(p) for p in vp + nr * wv[:, None]], fill=(96, 120, 132, 150 if abs(off) < _off2 else 90), width=max(1, S), joint='curve')
        for i in range(0, len(vp), int(F(11)) // 3 + 1):
            for sgn in (1, -1):
                p = vp[i] + nr[i] * sgn * _tick0; q = vp[i] + nr[i] * sgn * _tick1; td.line([tuple(p), tuple(q)], fill=(110, 92, 66, 220) if level == 'micro' else (104, 84, 60, 120), width=max(1, S))
        for i in range(0, len(vp), int(F(16)) // 3 + 1):
            p = vp[i]; td.line([(p[0] - F(4), p[1]), (p[0] + F(4), p[1])], fill=(226, 238, 242, 200), width=max(1, S))
    keep_m = cv2.dilate(keep.astype(np.uint8), np.ones((int(F(34)), int(F(34))), np.uint8)) > 0
    PLH = Placer((keep_m | rmask).astype(np.uint8), seed=17); hmL = Image.new('RGBA', (W, H), (0, 0, 0, 0)); hd = ImageDraw.Draw(hmL); rng_h = np.random.default_rng(17)
    if level == 'micro':   # gunung/bukit micro terbuka belum vonis: jangan putuskan diam-diam
        n_mtn = n_hill = 0
    else:
        n_mtn = PLH.scatter('mountain', land & (tan > 0.18) & (hab > 10), lambda x, y: F(95), F(14), lambda x, y, r: mountain_cluster(hd, x, y, float(rng_h.uniform(4.5, 6.5)) * S, rng_h), n_try=60000)
        n_hill = PLH.scatter('hill', land & (hab > 6) & (tan > 0.05) & (tan <= 0.18), lambda x, y: F(62), F(9), lambda x, y, r: hill_ink(hd, x, y, float(r.uniform(5, 7)) * S, r), n_try=80000)
    hm_occ = cv2.dilate((np.asarray(hmL.getchannel('A')) > 0).astype(np.uint8), np.ones((int(F(16)), int(F(16))), np.uint8)) > 0
    keep_h |= hm_occ; keep_t |= hm_occ
    step = int(F(9))
    for y in range(step, H - step, step):
        for x in range(step, W - step, step):
            xx = int(x + rng.uniform(-step / 2, step / 2)); yy = int(y + rng.uniform(-step / 2, step / 2))
            if not (0 <= xx < W and 0 <= yy < H) or not land[yy, xx] or keep_h[yy, xx]: continue
            t = tan[yy, xx]
            if t > 0.10 and hab[yy, xx] > 10 and rng.random() < 0.75:
                gxx, gyy = -gx_[yy, xx], -gy_[yy, xx]; n = math.hypot(gxx, gyy) + 1e-9
                hachure(sd, xx, yy, gxx / n, gyy / n, F(4 + 11 * min(t / 0.45, 1)), S)
    for _ in range(int(9000 * W * H / (2240 * 1244))):
        xx, yy = int(rng.integers(0, W)), int(rng.integers(0, H))
        if land[yy, xx] and not keep_h[yy, xx] and tan[yy, xx] < 0.05 and mead[yy, xx] < 0.2: sd.ellipse([xx, yy, xx + S, yy + S], fill=(120, 104, 80, 90))
    for _ in range(int(700 * W * H / (2240 * 1244))):
        xx, yy = int(rng.integers(0, W)), int(rng.integers(0, H))
        if mead[yy, xx] > 0.5 and not keep_h[yy, xx]: tuft(sd, xx, yy, S)
    wood = noise(F(60) / 2 * 2, 23); wood = cv2.GaussianBlur(wood, (0, 0), F(20)); wood = (wood - wood.mean()) / (wood.std() + 1e-6)
    symT = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sdT = ImageDraw.Draw(symT)
    tstep = int(F(24)); trees = []
    for y in range(tstep, H - tstep, tstep):
        for x in range(tstep, W - tstep, tstep):
            xx = int(x + rng.uniform(-tstep / 2, tstep / 2)); yy = int(y + rng.uniform(-tstep / 2, tstep / 2))
            if level == 'micro': continue   # pohon micro terbuka belum vonis Skipper
            if not land[yy, xx] or keep_t[yy, xx] or rdist[yy, xx] < F(14): continue
            t = tan[yy, xx]; ok = (0.08 < t < 0.6 and hab[yy, xx] > 6 and rng.random() < 0.55) or (wood[yy, xx] > 1.15 and t < 0.25 and rng.random() < 0.7)
            if ok: trees.append((yy, xx))
    for yy, xx in sorted(trees): tree_group(sdT, xx, yy, rng, S, r=float(rng.uniform(4.0, 6.0)))
    # ---- borders: every Cliopatria edge once, dashed sepia (war = no wash)
    from partition import tidy_washes, edge_lines
    wash = build_washes(v, clio); wash = tidy_washes(wash, smooth=0.15)
    for w in wash: w['dens'] = 0.0
    _, ina = edge_lines(v, wash, set())
    bl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(bl)
    for w, ring in ina: dashed(bd, ring, 9 * S, 6 * S, (112, 72, 58, 255), max(1, int(1.4 * S)))
    lm = cv2.dilate(land.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32)
    a_in = np.asarray(bl.getchannel('A'), np.float32) / 255 * 0.65 * lm
    for a_ in (a_in,): a_[:3 * S, :] = 0; a_[-3 * S:, :] = 0; a_[:, :3 * S] = 0; a_[:, -3 * S:] = 0
    # ---- pass 2: hillshade off under icon footprints, base re-rendered
    sa = ((np.asarray(sym.getchannel('A')) > 0) | (np.asarray(symT.getchannel('A')) > 0)).astype(np.uint8)
    flat = cv2.GaussianBlur(cv2.dilate(sa, np.ones((int(F(5)), int(F(5))), np.uint8)).astype(np.float32), (0, 0), F(3)); flat = np.clip(flat * 1.25, 0, 1)
    img, land, rel, fac = render_base(v, seeds, None, flat=flat, **RB); img = apply_mead(img)
    img = apply_alpha(img, a_in, (112, 72, 58))
    ter.alpha_composite(sym)
    ter = shadow_pass(ter, blur=2, off=(2, 2), alpha=40)
    # ---- foreground baked into the map (no names): towns, bridge, site, siege lines, platoon blocks
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); rngh = np.random.default_rng(5)
    for t in war.get('towns', []):
        tx, ty = P(t['lon'], t['lat'])
        for k in range(t.get('houses', 12)):
            px = tx + rngh.uniform(-F(26), F(26)); py = ty + rngh.uniform(-F(14), F(18))
            if rmask[min(max(int(py), 0), H - 1), min(max(int(px), 0), W - 1)] or math.hypot(px - gx, py - gy) < F(62): continue
            house(d, px, py, F(12), S)
        if t.get('church', True) and math.hypot(tx - F(20) - gx, ty + F(8) - gy) >= F(62): church(d, tx - F(20), ty + F(8), F(12), S)
    BL, BE = (40, 76, 156), (20, 40, 96)
    if war.get('bridge'):
        bx, by = P(war['bridge']['lon'], war['bridge']['lat'])
        d.rectangle([bx - F(30), by - F(3), bx + F(30), by + F(3)], fill=(150, 112, 70, 255), outline=INK + (255,))
        if war['bridge'].get('fort', True): tower_icon(d, bx, by, F(10), tuple(next(iter(sides.values()))[0]) if sides else MAROON)
    for a in war.get('arcs', []):
        fill, edge = sides[a['side']]; ang = np.radians(np.linspace(a.get('from', a.get('from_deg')), a.get('to', a.get('to_deg')), 60)); r = a['r_km'] * kmpx
        ax_, ay_ = P(a['lon'], a['lat']) if 'lon' in a else (gx, gy)
        if 'color' in a: edge = dark(tuple(a['color']))
        dashed(d, np.stack([ax_ + r * np.cos(ang), ay_ + r * np.sin(ang)], 1), a.get('dash', 12) * S, a.get('gap', 7) * S, edge + (255,), int(a.get('w', 3) * S))
    for ax_, ay_, lx_, ly_, bb in leaders:   # leader: anchor dot + thin line to the nearest edge of the moved label
        ex_, ey_ = min(max(ax_, bb[0]), bb[2]), min(max(ay_, bb[1]), bb[3]); d.line([(ax_, ay_), (ex_, ey_)], fill=(70, 60, 50, 230), width=max(1, int(1.3 * S))); d.ellipse([ax_ - F(2.5), ay_ - F(2.5), ax_ + F(2.5), ay_ + F(2.5)], fill=(70, 60, 50, 255))
    if pasukan == 'banner-shield':   # ep2+: satu banner per blok pasukan, belakang dulu; logo power digambar engine seperti biasa
        for b in sorted((b for b in blocks if not b[10]), key=lambda b: b[1] + b[3] / 2):
            w_, h_ = banner_size(b[2], S); draw_banner(d, b[0], b[1] + b[3] / 2, b[5], w_, h_)
    else:
        for b in blocks:
            if not b[10]: draw_block(d, b[0], b[1], b[2], b[3], b[4], b[5] + (255,), b[6] + (255,), b[7], b[8], S)
    if site: castle_icon(d, gx, gy, F(30), MAROON, big=True)
    lay = shadow_pass(lay, blur=3, off=(3, 4), alpha=70)
    ter.alpha_composite(lay)
    # ---- names (halo text; italic = descriptive, bold tracked caps = regions)
    nm = Image.new('RGBA', (W, H), (0, 0, 0, 0)); nd = ImageDraw.Draw(nm)
    _river_boxes = []
    if label_hierarki and war.get('rivers'):   # sungai A: nama sungai cerita war.rivers italic biru mengikuti alur
        from label_hierarki import draw_label_sungai, format_nama_sungai
        _vis_label = inside if inside else (0, 0, W, H)
        _aman_label = (_vis_label[0] + 52 * S, _vis_label[1] + 52 * S, _vis_label[2] - 52 * S, _vis_label[3] - 52 * S)   # font river presisi (Skipper 2026-12-22 22:12)
        _done = set()
        for rn, vp in river:
            if not rn or rn in _done or rn not in war['rivers']: continue
            _b = draw_label_sungai(nm, [tuple(q) for q in vp], format_nama_sungai(rn), font(14 * S, italic=True), track=S, hindari=list(avoid) + placed_b + block_boxes + _river_boxes, aman=_aman_label)
            if _b: _river_boxes.append(_b); _done.add(rn)
        nd = ImageDraw.Draw(nm)
    for lb, x, y, sz, tr, bold in labels:
        col = sides[lb['side']][1] if lb.get('side') in sides else (70, 60, 50) if lb.get('italic') else INK
        f = font(sz * S, bold=bold, italic=bool(lb.get('italic')))
        for i, ln in enumerate(lb['text'].split('\n')):
            yy = y + (i - (len(lb['text'].split('\n')) - 1) / 2) * sz * S * 1.12
            text_tracked(nd, (x, yy), ln, f, col, tr * S, 'mm', stroke=int((1 if lb.get('italic') else 2.5) * S), stroke_fill=PAPERC + (235,))
    names = shadow_pass(nm, blur=4, off=(3, 4), alpha=55)
    def finish(img_rgb):
        L = to_rgba(img_rgb); L.alpha_composite(ter); return L
    allb = placed_b + _river_boxes; ov = lambda a, b: not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])
    pairs = [(i, j) for i in range(len(allb)) for j in range(i + 1, len(allb)) if ov(allb[i], allb[j])]
    return dict(img=img, land=land, rel=rel, wash=wash, finish=finish, names=names, boxes=allb, overlaps=pairs, trees=len(trees), dropped=dropped, hills=(n_mtn, n_hill), block_boxes=list(block_boxes))
