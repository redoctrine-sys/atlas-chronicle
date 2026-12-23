#!/usr/bin/env python3
"""Config-driven frame engine for the Atlas Chronicle prolog (world map, wash arcs, pins, torn-paper labels,
still panels, timeline rail, subtitles).  Refactor of perakitan-akhir/render_prolog_v3_20261215.py: every episode-specific
value (arcs, masks, colours, opacities, pins, labels, panels, timing, rail) lives in ONE config json; this file only holds logic.

One command renders an episode:
    python prolog_engine.py configs/prolog-1204.json --out out/            # silent video (+ audio if VO files exist and --audio)
    python prolog_engine.py configs/prolog-1204.json --frames 119,544 --out out/     # selected frames as PNG
    python prolog_engine.py configs/prolog-1204.json --legacy-compat --frames ...    # reproduces the v3 script (no defect fixes)

Paths: --assets <dir> (default: the engine root = parent of engine-prolog/).  No absolute/local paths inside the config.
Defect fixes are switchable in config["fixes"] (all ON by default):
  ocean_labels_edge_guard  baked ocean labels (ATLANTIC/PACIFIC/INDIAN/SOUTHERN) fade out before the frame edge / a panel can cut them (K19)
  label_leader             a leader line joins pin and label when the label sits off its node
  label_pin_collision      pins are drawn under ALL labels, and a label whose box would touch another pin/label is moved (side/dy) per row
"""
import argparse, json, math, os, subprocess, sys, zlib, re
import numpy as np
# deterministic text layout across machines: Pillow wheels with libraqm default to RAQM (other kerning/shaping), wheels without it to BASIC. Lock BASIC everywhere.
from PIL import ImageFont as _IF
_truetype = _IF.truetype
def _truetype_basic(*a, **k): k.setdefault('layout_engine', _IF.Layout.BASIC); return _truetype(*a, **k)
_IF.truetype = _truetype_basic
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument('config'); ap.add_argument('--assets', default=os.path.dirname(HERE)); ap.add_argument('--out', default='out')
ap.add_argument('--frames', default=''); ap.add_argument('--stride', type=int, default=0, help='also render every Nth frame (QA sampling)')
ap.add_argument('--times', default='', help='seconds, comma separated (frames at these times)')
ap.add_argument('--sheet-frames', action='store_true', help='also render the 12 contact-sheet frames')
ap.add_argument('--audio', action='store_true'); ap.add_argument('--legacy-compat', action='store_true')
ap.add_argument('--fix-set', default='', help='comma list: only these fixes ON (QA per-fix isolation)')
ap.add_argument('--seed-mode', default='', help='override label seed: crc32 | python_hash (QA equivalence only)')
ap.add_argument('--panel-size', default='', help='WxH override of config panel size (QA: 440x248 reproduces v3)')
ap.add_argument('--set', action='append', default=[], help='config override a.b.c=<json> (QA, e.g. before/after styles)')
ap.add_argument('--no-video', action='store_true'); ap.add_argument('--remix', action='store_true', help='audio only: reuse <out>/prolog-silent.mp4, do not render frames'); ap.add_argument('--report', default='')
args = ap.parse_args()
CFG = json.load(open(args.config, encoding='utf8'))
for kv in args.set:
    k_, v_ = kv.split('=', 1); d_ = CFG
    for part in k_.split('.')[:-1]: d_ = d_[part]
    d_[k_.split('.')[-1]] = json.loads(v_)
if args.legacy_compat:
    CFG['fixes'] = {k: False for k in CFG['fixes']}; CFG.setdefault('legacy', {})['marker_shift'] = True; CFG['label_style']['pop_s'] = 0.35; CFG['panel']['fixed_y'] = 78
if args.fix_set:
    on = set(args.fix_set.split(',')); CFG['fixes'] = {k: (k in on) for k in CFG['fixes']}
if args.seed_mode: CFG['label_style']['seed_mode'] = args.seed_mode
if args.legacy_compat and not args.panel_size: args.panel_size = '640x360'
if args.panel_size: CFG['panel']['w'], CFG['panel']['h'] = (int(v) for v in args.panel_size.lower().split('x'))
A = args.assets; OUT = args.out; os.makedirs(OUT, exist_ok=True)
IN = CFG['inputs']; FR = CFG['frame']; FIX = CFG['fixes']; FP = CFG['fix_params']
def P(rel): return os.path.join(A, rel)

FORMAT = json.load(open(P(IN['format']), encoding='utf8')); print('format', FORMAT.get('format'))
LEG = FORMAT.get('legenda', {}); LEG_OK = LEG.get('posisi') == CFG['legend']['expected']
if not LEG_OK: print('WARNING: format legenda.posisi =', LEG.get('posisi'), '!=', CFG['legend']['expected'])
plan = json.load(open(P(IN['shot_plan']), encoding='utf8')); rows = plan['blok'][IN['block_index']]['shots']
assert len(rows) == IN['expect_rows'] and rows[0]['kode'] == IN['expect_first_code']
NR = len(rows)
DUR = rows[-1]['offset_lokal_dtk'] + rows[-1]['vo']['durasi_dtk'] + FR['tail_sec']
W, H, FPS, MW, MH = FR['W'], FR['H'], FR['FPS'], FR['MW'], FR['MH']; N = int(FPS * DUR); BG = tuple(FR['bg'])
BW, BH = FR['base_size']
src = Image.open(P(IN['base_map'])).convert('RGB').resize((BW, BH), Image.LANCZOS)

# ---- projection (custom Robinson, constants from config)
PJ = CFG['projection']; RX = np.array(PJ['RX']); RY = np.array(PJ['RY'])
SS = PJ['ss']; CW, CH = PJ['cw'] * SS, PJ['ch'] * SS; K = PJ['cw'] / float(BW); SCALE = (PJ['width_ref'] * K) / (2 * PJ['wx'] * math.pi) * SS
def proj(lon, lat):
    a = abs(lat); i = min(int(a // 5), 17); f = (a - i * 5) / 5.0
    rx = RX[i] * (1 - f) + RX[i + 1] * f; ry = RY[i] * (1 - f) + RY[i + 1] * f
    x = PJ['wx'] * math.radians(lon) * rx; y = PJ['wy'] * ry * (1 if lat >= 0 else -1)
    return (CW / 2 + x * SCALE) / SS * 2 / 3, (CH / 2 - y * SCALE) / SS * 2 / 3

COL = {k: tuple(v) for k, v in CFG['colors'].items()}
def colour(c): return COL[c] if isinstance(c, str) else tuple(c)

# ---- masks
MASKDIR = {'@world/': P(IN['masks']['world']), '@prolog/': P(IN['masks']['prolog'])}
def mask_path(ref):
    for k, v in MASKDIR.items():
        if ref.startswith(k): return os.path.join(v, ref[len(k):])
    return P(ref)
_mask_cache = {}
def loadmask(ref, clip_lat_min=None, split_lat=None, part=None):
    key = (ref, clip_lat_min, split_lat, part)
    if key in _mask_cache: return _mask_cache[key]
    im = Image.open(mask_path(ref)).convert('L')
    if im.size != (BW, BH): im = im.resize((BW, BH), Image.LANCZOS)
    m = np.asarray(im, dtype=np.float32) / 255.0
    if clip_lat_min is not None: m[int(proj(0, clip_lat_min)[1]):, :] = 0
    if split_lat is not None:
        m = m.copy(); ys = int(proj(0, split_lat)[1])
        if part == 'south': m[:ys, :] = 0
        else: m[ys:, :] = 0
    _mask_cache[key] = m; return m
def point_mask(lon, lat, radius):
    x, y = proj(lon, lat); im = Image.new('L', (BW, BH), 0)
    ImageDraw.Draw(im).ellipse([x - radius, y - radius, x + radius, y + radius], fill=255)
    return np.asarray(im, dtype=np.float32) / 255.0
def build_arc(e):
    if e.get('point'): m = point_mask(e['point'][0], e['point'][1], e['radius'])
    else: m = loadmask(e['mask'], e.get('clip_lat_min'), e.get('split_lat'), e.get('part'))
    return (m, colour(e['color']), e['alpha'], bool(e.get('hatch')))
ARCS = {name: [build_arc(e) for e in lst] for name, lst in CFG['arcs'].items()}
base = np.asarray(src, dtype=np.float32)
WR = CFG['wash_render']
_yy, _xx = np.mgrid[0:BH, 0:BW]; _hatch_band = (((_xx + _yy) % WR['hatch_period']) < WR['hatch_width']).astype(np.float32)
def washed(specs):
    img = base.copy()
    for m, c, a, h in specs:
        aa = (m * a)[..., None]; img = img * (1 - aa) + np.array(c, dtype=np.float32) * aa
        if h:
            ha = (m * _hatch_band * WR['hatch_alpha'])[..., None]; img = img * (1 - ha) + np.array(WR['hatch_color'], dtype=np.float32) * ha
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
def state_specs(ws):
    specs = [s for n in ws['arcs'] for s in ARCS[n]]
    cap = ws.get('alpha_cap')
    return [(m, c, min(a, cap), h) for m, c, a, h in specs] if cap is not None else specs
states = [washed(state_specs(ws)) for ws in CFG['wash_states']]
VARIANTS = {}
for vn, lst in CFG['variants'].items():
    sp = []
    for e in lst:
        g, i = e['ref'].split(':'); m, c, a, h = ARCS[g][int(i)]
        sp.append((m, colour(e['color']) if 'color' in e else c, e.get('alpha', a), e.get('hatch', h)))
    VARIANTS[vn] = washed(sp)

# ---- fonts, labels, shields
FD = P(IN['fonts_dir'])
def font(sz, bold=False): return ImageFont.truetype(os.path.join(FD, 'AlegreyaSans-Bold.ttf' if bold else 'AlegreyaSans-Regular.ttf'), int(sz))
sys.path.insert(0, P(IN['collage_dir'])); os.environ.setdefault('MC_WORK', A)
from collage import paper_piece
LS = CFG['label_style']
def label_seed(text):
    m = LS['seed_mode']
    return LS.get('seed_const', 1204) if m == 'const' else abs(hash(text)) % 997 if m == 'python_hash' else zlib.crc32(text.encode('utf8')) % 997
from PIL import features as _pf
SMCP = {}   # text layout is locked to BASIC (cross-OS parity); BASIC rejects font features even when libraqm exists (Linux). Labels are upper-case, so smcp is a no-op anyway
def map_font(sz, bold=True):   # map type: Alegreya (small caps via 'smcp'), variable weight 700
    f = ImageFont.truetype(os.path.join(FD, 'Alegreya.ttf'), int(round(sz)))
    try: f.set_variation_by_axes([700 if bold else 400])
    except Exception: pass
    return f
def make_label(text, col):
    f = map_font(LS['font_px'], True)
    tmp = ImageDraw.Draw(Image.new('RGBA', (10, 10))); tw = int(tmp.textlength(text, font=f))
    isi = Image.new('RGBA', (tw + LS['pad'][0], LS['pad'][1]), (252, 250, 244, 255)); dd = ImageDraw.Draw(isi)
    dd.rectangle([0, 0, LS['strip_w'], LS['pad'][1]], fill=col + (255,)); dd.text((9, 3), text, font=f, fill=col + (255,), **SMCP)
    pp = LS['paper']; return paper_piece(isi, seed=label_seed(text), edge=pp['edge'], jag=pp['jag'], angle=pp['angle'])
def torn_rect(frame, x, y, w, h, fill=None):
    """Torn-paper plate: soft shadow offset (3,4), no outline, one style for every element (Skipper 2026-12-15)."""
    ov = Image.new('RGBA', frame.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov); pts = []; step = 14
    import random as _r; rng = _r.Random(1204)
    for xx in range(x, x + w, step): pts.append((xx, y + rng.uniform(-2, 2)))
    for yy in range(y, y + h, step): pts.append((x + w + rng.uniform(-2, 2), yy))
    for xx in range(x + w, x, -step): pts.append((xx, y + h + rng.uniform(-2, 2)))
    for yy in range(y + h, y, -step): pts.append((x + rng.uniform(-2, 2), yy))
    d.polygon([(px + 3, py + 4) for px, py in pts], fill=(60, 45, 30, 90))
    if fill: d.polygon(pts, fill=fill + (245,))
    frame.paste(Image.alpha_composite(frame.convert('RGBA'), ov).convert('RGB'), (0, 0)); return ImageDraw.Draw(frame, 'RGBA')
label_cache = {}
def get_label(text, col):
    if text not in label_cache: label_cache[text] = make_label(text, col)
    return label_cache[text]

LABEL_DELAY = CFG['timing']['label_delay']
if FIX.get('label_after_camera_still'): LABEL_DELAY = max(LABEL_DELAY, CFG['camera']['phase2'] + CFG['timing'].get('label_after_camera_gap_s', 0.1))

def smoother(t): return t * t * t * (t * (t * 6 - 15) + 10)
def clamp01(x): return min(max(x, 0), 1)
starts = [r['offset_lokal_dtk'] for r in rows]
def line_at(t):
    i = 0
    for j, s in enumerate(starts):
        if t >= s: i = j
    return i
CAMC = CFG['camera']; CAM = CAMC['rows']
def _cam(t):
    li = line_at(t); lt = t - starts[li]; it = CAMC['intro']
    if li == it['row']:
        f, to = it['from_'], it['to']; u = smoother(clamp01(lt / it['dur'])); return f[0] + (to[0] - f[0]) * u, f[1] + (to[1] - f[1]) * u, math.exp(math.log(f[2]) * (1 - u) + math.log(to[2]) * u)
    prev, cur = CAM[li - 1], CAM[li]; p1, p2 = CAMC['phase1'], CAMC['phase2']; far = abs(cur[0] - prev[0]) > CAMC['far_lon']; cap = CAMC['far_zoom_cap']
    if lt < p1:
        u = smoother(lt / p1); ztarget = min(prev[2], cap) if far else prev[2]
        return prev[0] + (cur[0] - prev[0]) * u, prev[1] + (cur[1] - prev[1]) * u, math.exp(math.log(prev[2]) * (1 - u) + math.log(ztarget) * u)
    if lt < p2:
        u = smoother((lt - p1) / (p2 - p1)); z0 = min(prev[2], cap) if far else prev[2]
        return cur[0], cur[1], math.exp(math.log(z0) * (1 - u) + math.log(cur[2]) * u)
    return cur

# ---- stations camera (fix 'stations_camera'): a few wide stations, move durations derived from the rate limits, sine ease
CNL = CFG['cinematography']
def _ease(u): return 0.5 - 0.5 * math.cos(math.pi * clamp01(u))
def _move_metrics(a, b):
    """(zoom_dlog, pan_pct_of_frame) between two cameras (lon, lat, zoom)."""
    (ax_, ay_), (bx_, by_) = proj(a[0], a[1]), proj(b[0], b[1]); wmid = (BW / a[2] + BW / b[2]) / 2
    return abs(math.log(b[2]) - math.log(a[2])), math.hypot(bx_ - ax_, by_ - ay_) / wmid * 100
def _move_T(a, b):
    dz, dp = _move_metrics(a, b); SC_ = CAMC['stations_cfg']
    return max(SC_['min_move_s'], (math.pi / 2) * dz / CNL['zoom_log_max_per_s'], (math.pi / 2) * dp / CNL['pan_max_pct_per_s'])   # sine ease peaks at pi/2 x mean rate
MV = {}; INTRO_T = None; LD_ROW = {}
if FIX.get('stations_camera'):
    SC_ = CAMC['stations_cfg']; ST = {k: tuple(v) for k, v in CAMC['stations'].items()}; CAM = [ST[n] for n in CAMC['row_station']]
    f_, to_ = tuple(CAMC['intro']['from_']), CAM[CAMC['intro']['row']]; INTRO_T = _move_T(f_, to_)
    for li_ in range(1, NR):
        if CAM[li_] != CAM[li_ - 1]: MV[li_] = dict(delay=SC_['move_delay_s'], T=_move_T(CAM[li_ - 1], CAM[li_]), a=CAM[li_ - 1], b=CAM[li_])
    for li_, mv_ in MV.items():
        assert mv_['delay'] + mv_['T'] + SC_['label_gap_s'] < rows[li_]['vo']['durasi_dtk'], f'row {li_}: move {mv_["T"]:.1f}s does not fit row duration; change row_station'
    for li_ in range(NR):
        mv_ = MV.get(li_); LD_ROW[li_] = (mv_['delay'] + mv_['T'] + SC_['label_gap_s']) if mv_ else SC_['label_hold_s']
    print('stations camera: moves', {k: round(v['T'], 2) for k, v in MV.items()}, 'intro', round(INTRO_T, 2), 'label delays', {k: round(v, 2) for k, v in LD_ROW.items()})
def _cam_st(t):
    li = line_at(t); lt = t - starts[li]; it = CAMC['intro']
    if li == it['row']:
        f, to = it['from_'], CAM[li]; u = _ease(lt / INTRO_T); return f[0] + (to[0] - f[0]) * u, f[1] + (to[1] - f[1]) * u, math.exp(math.log(f[2]) * (1 - u) + math.log(to[2]) * u)
    mv = MV.get(li)
    if mv is None: return CAM[li]
    u = _ease((lt - mv['delay']) / mv['T']); a, b = mv['a'], mv['b']
    return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, math.exp(math.log(a[2]) * (1 - u) + math.log(b[2]) * u)
if FIX.get('stations_camera'): _cam = _cam_st
def label_delay_row(li): return LD_ROW[li] if FIX.get('stations_camera') else LABEL_DELAY

def row_ax(li): return CAMC.get('panel_anchor_x', 0.5) if (FIX.get('panel_aware_camera') and rows[li]['still'].get('file')) else 0.5
def cam(t):
    """(lon, lat, zoom, ax): ax = screen fraction (0..1 of map width) where the camera centre lands; 0.5 = centred.
    With panel_aware_camera, rows that show a still panel anchor the event right of the panel."""
    li = line_at(t); lt = t - starts[li]; lon, lat, z = _cam(t)
    if FIX.get('stations_camera') or li == CAMC['intro']['row'] or lt >= CAMC['phase1']: return lon, lat, z, row_ax(li)
    u = smoother(clamp01(lt / CAMC['phase1'])); a0, a1 = row_ax(li - 1), row_ax(li); return lon, lat, z, a0 + (a1 - a0) * u

# ---- subtitles
SUB = CFG['subtitles']; cues = []
for r in rows:
    words = r['teks'].split(); chunks = []; cur = ''
    for w in words:
        if len(cur) + len(w) + 1 > SUB['max_chars'] and cur: chunks.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    if cur: chunks.append(cur)
    pairs = [chunks[i:i + SUB['max_lines']] for i in range(0, len(chunks), SUB['max_lines'])]
    total = sum(len(' '.join(p)) for p in pairs); t = r['offset_lokal_dtk']
    for p in pairs:
        d = r['vo']['durasi_dtk'] * len(' '.join(p)) / total; cues.append((t, min(t + d, DUR), p)); t += d

# ---- panels
TP = CFG['timing']['panel']; panels = {}
import glob
def find_asset(kind_dir, code, ext_glob, fallback):
    if kind_dir:
        hit = sorted(glob.glob(P(os.path.join(kind_dir, code + ext_glob))))
        if hit: return hit[0]
    return P(fallback) if fallback else None
for i, r in enumerate(rows):
    f = r['still'].get('file')
    if f: panels[i] = Image.open(find_asset(IN.get('still_dir'), r['kode'], '.*', f)).convert('RGB')
PN = CFG['panel']; PW, PH = PN['w'], PN['h']; PX0, PY0 = PN['x'], PN.get('fixed_y', MH - PH - PN['margin_bottom'])
PANEL_RECT = (PX0, PY0, PX0 + PW, PY0 + PH)
def panel_img(i, u, PW=PW, PH=PH):
    im = panels[i]; scale = TP['kenburns'][0] + TP['kenburns'][1] * u
    w, h = int(im.width / scale), int(im.height / scale)
    if FIX['panel_cover_crop']:  # keep the still's aspect: crop to the panel aspect, no stretching
        ta = PW / PH
        if w / h > ta: w = int(round(h * ta))
        else: h = int(round(w / ta))
    x = (im.width - w) // 2; y = (im.height - h) // 2
    return im.crop((x, y, x + w, y + h)).resize((PW, PH), Image.LANCZOS)
def panel_times(li):
    pin_t = TP['in_overrides'].get(str(li), TP['default_in']); pout_t = min(rows[li]['vo']['durasi_dtk'] - TP['out_pad'], TP['out_max'])
    if str(li) in TP['out_overrides']: pout_t = TP['out_overrides'][str(li)]
    return pin_t, pout_t

# ---- baked ocean labels (detected from the base map by ink colour) + cleaned copies of every state
OCEAN = []; OCEAN_ALL = []; states_clean = {}; variants_clean = {}
if True:
    oi = FP['ocean_ink']; a = base.astype(int); R, G, B = a[..., 0], a[..., 1], a[..., 2]
    txt = (B - R > oi['b_minus_r']) & (B >= G) & (a.max(2) < oi['max_channel'])
    seed = (ndi.uniform_filter(txt.astype(np.float32), 9) > oi['density']) & txt
    lab, _n = ndi.label(ndi.binary_dilation(seed, np.ones(tuple(oi['dilate']))))
    for sl in ndi.find_objects(lab):
        y0, y1, x0, x1 = sl[0].start - 4, sl[0].stop + 4, sl[1].start - 4, sl[1].stop + 4
        if 12 < (y1 - y0) < 90 and (x1 - x0) > 60: OCEAN_ALL.append((max(x0, 0), max(y0, 0), min(x1, BW), min(y1, BH)))
    print('ocean labels detected:', len(OCEAN_ALL), OCEAN_ALL)
    if FIX['ocean_labels_edge_guard']: OCEAN = list(OCEAN_ALL)
    def clean_img(S):
        arr = np.asarray(S).astype(np.float32).copy()
        for x0, y0, x1, y1 in OCEAN:
            gb = base[y0:y1, x0:x1].mean(2); bg = ndi.median_filter(gb, size=FP.get('ink_bg_size', 21))
            t_ = ndi.binary_dilation((gb < bg - FP.get('ink_delta', 14)) | txt[y0:y1, x0:x1], iterations=FP.get('ink_dilate', 3)); nm = (~t_).astype(np.float32)[..., None]; reg = arr[y0:y1, x0:x1]
            num = np.stack([ndi.uniform_filter(reg[..., c] * nm[..., 0], 17) for c in range(3)], -1); den = ndi.uniform_filter(nm[..., 0], 17)[..., None] + 1e-6
            fill = num / den; arr[y0:y1, x0:x1] = np.where(t_[..., None], fill, reg)
        return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    if OCEAN: states_clean = {i: clean_img(s) for i, s in enumerate(states)}; variants_clean = {k: clean_img(v) for k, v in VARIANTS.items()}

# ---- label layout (collision resolution per row, at the row's final camera)
def screen_for(lon, lat, camv, ax=0.5):
    cx, cy = proj(camv[0], camv[1]); vw = BW / camv[2]; vh = vw * MH / MW
    x0 = min(max(cx - vw * ax, 0), BW - vw); y0 = min(max(cy - vh / 2, 0), BH - vh)
    px, py = proj(lon, lat); return (px - x0) / vw * MW, (py - y0) / vh * MH
LAYOUT = {}; LAYOUT_NOTES = []; MOVED = set()
def label_rect(sx, sy, lab, side, dy, r=10):
    lx = int(sx + r + 14) if side == 'R' else int(sx - r - 14 - lab.width); lx = min(max(lx, 4), MW - lab.width - 4)
    ly = int(min(max(sy - lab.height / 2 + dy, 4), MH - lab.height - 4)); return (lx, ly, lx + lab.width, ly + lab.height)
def rect_circle(rc, cx, cy, rad):
    nx = min(max(cx, rc[0]), rc[2]); ny = min(max(cy, rc[1]), rc[3]); return (nx - cx) ** 2 + (ny - cy) ** 2 < rad * rad
def rect_rect(a, b, m=0): return not (a[2] + m <= b[0] or b[2] + m <= a[0] or a[3] + m <= b[1] or b[3] + m <= a[1])
# ---- still panel slots (fix 'panel_slots'): deterministic slot order, shrink stepwise to a minimum; never overlaps the event box
SLOT = {}; SLOT_NOTES = []
def slot_rect(name, w, h):
    m = PN.get('slot_margin_px', 24); top = PN.get('top_y', 58)
    x = m if name.startswith('left') else MW - w - m; y = (MH - h - PN['margin_bottom']) if name.endswith('bottom') else top
    return (x, y, x + w, y + h)
def event_box(li):
    """bounding boxes of everything the viewer must see in row li at its final camera: pin ring + reserved label zone."""
    res = PN.get('event_reserve', dict(lr=190, v=30)); boxes = []
    for l in CFG['labels'][li]:
        sx, sy = screen_for(l['lon'], l['lat'], CAM[li], row_ax(li))
        if -40 < sx < MW + 40 and -20 < sy < MH + 20: boxes.append((sx - res['lr'], sy - res['v'], sx + res['lr'], sy + res['v']))
    return boxes
for li in panels:
    if not FIX.get('panel_slots'): SLOT[li] = dict(rect=PANEL_RECT, w=PW, h=PH, name='left-bottom', shrunk=False, overlap_px=0); continue
    boxes = event_box(li); gap = PN.get('slot_gap_px', 12); pick = None; w = PW
    while pick is None and w >= PN.get('min_w', 440):
        h = int(round(w * PH / PW))
        for name in PN.get('slots', ['left-bottom', 'right-bottom', 'left-top', 'right-top']):
            rc = slot_rect(name, w, h)
            if not any(rect_rect(rc, b, gap) for b in boxes): pick = (name, w, h, rc); break
        w -= PN.get('step_w', 40)
    if pick is None:   # nothing free: smallest size in the slot with least overlap, reported (QA fails it)
        h = int(round(PN.get('min_w', 440) * PH / PW)); best = min(((sum(max(0, min(rc[2], b[2]) - max(rc[0], b[0])) * max(0, min(rc[3], b[3]) - max(rc[1], b[1])) for b in boxes), n, rc) for n in PN.get('slots', []) for rc in [slot_rect(n, PN.get('min_w', 440), h)]))
        pick = (best[1], PN.get('min_w', 440), h, best[2])
    SLOT[li] = dict(rect=pick[3], w=pick[1], h=pick[2], name=pick[0], shrunk=pick[1] < PW)
    SLOT_NOTES.append(dict(row=li, slot=pick[0], size=[pick[1], pick[2]], rect=list(pick[3])))
print('panel slots:', SLOT_NOTES)
for li in range(NR):
    LAYOUT[li] = [(l['side'], l['dy']) for l in CFG['labels'][li]]
    if not (FIX['label_pin_collision'] and CFG['labels'][li]): continue
    camv = CAM[li]; pins = []; labs = CFG['labels'][li]; vis = []
    for l in labs:
        sx, sy = screen_for(l['lon'], l['lat'], camv, row_ax(li)); vis.append((sx, sy) if (-40 < sx < MW + 40 and -20 < sy < MH + 20) else None)
    chosen = []
    for k, l in enumerate(labs):
        if vis[k] is None: continue
        sx, sy = vis[k]; lab = get_label(l['text'], colour(l['color'])); h = lab.height; flip = 'L' if l['side'] == 'R' else 'R'
        step = FP.get('dy_step_px', 6); span = FP.get('dy_max_px', 60)
        cands = [(l['side'], l['dy'])] + sorted(((s, l['dy'] + sg * m * step) for m in range(0, span // step + 1) for sg in (-1, 1) for s in (l['side'], flip) if not (m == 0 and s == l['side'])),
                                                  key=lambda c: abs(c[1] - l['dy']) + (24 if c[0] != l['side'] else 0))
        pick = None
        for side, dy in cands:
            rc = label_rect(sx, sy, lab, side, dy)
            bad = any(rect_circle(rc, vis[j][0], vis[j][1], FP['pin_ring_max_r']) for j in range(len(labs)) if vis[j] is not None and j != k)
            bad = bad or any(rect_rect(rc, o, FP['label_margin_px']) for o in chosen)
            if li in panels: bad = bad or rect_rect(rc, SLOT[li]['rect'], FP['label_margin_px'] + 2)
            if not bad: pick = (side, dy, rc); break
        if pick is None: pick = (l['side'], l['dy'], label_rect(sx, sy, lab, l['side'], l['dy'])); LAYOUT_NOTES.append(dict(row=li, label=l['text'], unresolved=True))
        if (pick[0], pick[1]) != (l['side'], l['dy']): MOVED.add((li, k)); LAYOUT_NOTES.append(dict(row=li, label=l['text'], from_=[l['side'], l['dy']], to=[pick[0], pick[1]]))
        LAYOUT[li][k] = (pick[0], pick[1]); chosen.append(pick[2])
print('label layout changes:', LAYOUT_NOTES)

def draw_leader(frame, p0, p1, LW, col=(74, 63, 50)):
    """One straight anti-aliased segment (4x supersampled), width/colour from config 'leader'."""
    S4 = 4; pad = int(LW['width_px'] + LW.get('casing_px', 0)) + 4
    x0 = int(min(p0[0], p1[0])) - pad; y0 = int(min(p0[1], p1[1])) - pad; x1 = int(max(p0[0], p1[0])) + pad; y1 = int(max(p0[1], p1[1])) + pad
    lay = Image.new('RGBA', ((x1 - x0) * S4, (y1 - y0) * S4), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    q0 = ((p0[0] - x0) * S4, (p0[1] - y0) * S4); q1 = ((p1[0] - x0) * S4, (p1[1] - y0) * S4)
    if LW.get('casing_px', 0): dl.line([q0, q1], fill=(252, 242, 222, 235), width=int(round((LW['width_px'] + LW['casing_px']) * S4)))
    dl.line([q0, q1], fill=(tuple(col) if LW['color'] == 'label' else tuple(LW['color'])) + (LW['alpha'],), width=max(1, int(round(LW['width_px'] * S4))))
    lay = lay.resize((x1 - x0, y1 - y0), Image.LANCZOS); frame.paste(lay.convert('RGB'), (x0, y0), lay.split()[-1])

# ---- camera metrics vs config 'cinematography' limits (always computed; written to engine_report.json)
def camera_metrics():
    CN = CFG['cinematography']; n = int(DUR * FPS); prev = None; mx = dict(pan=0.0, zoom=0.0); per_row = {}; vel = []
    for i in range(n):
        lon, lat, z, ax = cam(i / FPS); cx, cy = proj(lon, lat); vw = BW / z
        if prev is not None:
            pan = math.hypot(cx - prev[0], cy - prev[1]) / ((vw + prev[2]) / 2) * 100 * FPS      # % of frame width per second
            zr = abs(math.log(z) - math.log(prev[3])) * FPS                                      # log-zoom per second
            vel.append((pan, zr)); mx['pan'] = max(mx['pan'], pan); mx['zoom'] = max(mx['zoom'], zr)
        prev = (cx, cy, vw, z)
    out = dict(max_pan_pct_per_s=round(mx['pan'], 2), max_zoom_log_per_s=round(mx['zoom'], 3), limits=CN)
    fails = []
    if mx['pan'] > CN['pan_max_pct_per_s']: fails.append(f"pan {mx['pan']:.1f} > {CN['pan_max_pct_per_s']} %/s")
    if mx['zoom'] > CN['zoom_log_max_per_s']: fails.append(f"zoom {mx['zoom']:.3f} > {CN['zoom_log_max_per_s']} log/s")
    still = []
    for li in range(NR):
        if not CFG['labels'][li]: continue
        t_lab = starts[li] + label_delay_row(li); t_end = starts[li] + rows[li]['vo']['durasi_dtk']; lo = int(t_lab * FPS); hi = min(int((t_lab + CN['label_still_s']) * FPS), int(t_end * FPS))
        moving = [j for j in range(lo, hi) if j < len(vel) and (vel[j][0] > 0.05 or vel[j][1] > 0.002)]
        still.append(dict(row=li, label_at=round(t_lab, 2), moving_frames_in_still_window=len(moving), window_s=round((hi - lo) / FPS, 2)))
        if moving: fails.append(f"row {li}: camera moves {len(moving)} frames inside the {CN['label_still_s']}s still window after labels appear")
    bigs = (len(MV) + (1 if INTRO_T else 0)) if FIX.get('stations_camera') else sum(1 for li in range(1, NR) if line_at(starts[li]) is not None)   # real pan+zoom moves (legacy: every row change)
    out.update(label_still=still, big_moves=bigs, big_moves_per_min=round(bigs / (DUR / 60), 2), fails=fails)
    if bigs / (DUR / 60) > CN['big_moves_per_min_max']: out['fails'].append(f"big moves {bigs/(DUR/60):.1f}/min > {CN['big_moves_per_min_max']}")
    return out
CAM_METRICS = camera_metrics(); print('camera metrics:', json.dumps({k: v for k, v in CAM_METRICS.items() if k != 'limits'}))

# ---- frame loop
sheet_times = [starts[i] + rows[i]['vo']['durasi_dtk'] * 0.65 for i in range(NR)]
sel = set()
if args.frames: sel |= {int(x) for x in args.frames.split(',') if x}
if args.times: sel |= {int(round(float(x) * FPS)) for x in args.times.split(',') if x}
if args.stride: sel |= set(range(0, N, args.stride))
if args.sheet_frames: sel |= {int(round(s * FPS)) for s in sheet_times}
EV = CFG['timing']['events']; RB = CFG['timing']['row_blend']
RAIL = CFG['rail']; CAPT = CFG['captions']
proc = None
if not sel and not args.no_video and not args.remix:
    silent = os.path.join(OUT, 'prolog-silent.mp4')
    proc = subprocess.Popen(['ffmpeg', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-an', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '17', '-preset', 'veryfast', silent],
                            stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
frames = {}; crop_cache = {}; ocean_report = {}; FRAME_REP = {}
def render_frame(i):
    t = i / FPS; li = line_at(t); lt = t - starts[li]
    lon, lat, zoom, ax = cam(t); cx, cy = proj(lon, lat); vw = BW / zoom; vh = vw * MH / MW
    x0 = min(max(cx - vw * ax, 0), BW - vw); y0 = min(max(cy - vh / 2, 0), BH - vh)
    def crop(im): return im.transform((MW, MH), Image.AFFINE, (vw / MW, 0, x0, 0, vh / MH, y0), resample=Image.BICUBIC)
    # state selection (events generalise the P04 'lost Normandy' variant)
    cur_key = ('s', li); blends = []
    for e in EV:
        if e['row'] == li and e['type'] == 'variant_blend':
            if lt > e['start']: cur_key = ('v', e['variant'])
    if li > 0 and lt < RB: blends.append((('s', li - 1), cur_key, smoother(lt / RB), ('in', li, round(lt / RB, 2))))
    for e in EV:
        if e['row'] == li and e['type'] == 'variant_blend' and e['start'] <= lt < e['start'] + e['dur']:
            u = (lt - e['start']) / e['dur']; blends = [(('s', li), ('v', e['variant']), u, ('lost', round(u, 2)))]
    def img_of(key, clean):
        if key[0] == 's': return (states_clean[key[1]] if clean else states[key[1]])
        return (variants_clean[key[1]] if clean else VARIANTS[key[1]])
    blend_key = blends[0][3] if blends else None
    cache_key = (li, cur_key, round(x0, 1), round(y0, 1), round(vw, 1), blend_key)
    if cache_key in crop_cache:
        cc = [m.copy() for m in crop_cache[cache_key]]; mp_o = cc[0]; mp_c = cc[1] if OCEAN else None
    else:
        outs = []
        for clean in ((False, True) if OCEAN else (False,)):
            if blends:
                ka, kb, u, _ = blends[0]; m_ = Image.blend(crop(img_of(ka, clean)), crop(img_of(kb, clean)), u)
            else: m_ = crop(img_of(cur_key, clean))
            outs.append(m_)
        if len(crop_cache) > 400: crop_cache.clear()
        crop_cache[cache_key] = tuple(x.copy() for x in outs); mp_o = outs[0]; mp_c = outs[1] if OCEAN else None
    # ocean-label edge guard: per label alpha by distance to the frame edge (and to a visible still panel)
    pin_t, pout_t = panel_times(li) if li in panels else (None, None)
    pu = 0
    if li in panels:
        if pin_t <= lt < pout_t: pu = smoother(clamp01((lt - pin_t) / TP['fade']))
        elif pout_t <= lt < pout_t + TP['fade']: pu = 1 - smoother(clamp01((lt - pout_t) / TP['fade']))
    mp = mp_o
    if OCEAN:
        mp = mp_c; fade = 24.0; margin = FP['edge_margin_px']
        for (bx0, by0, bx1, by1) in OCEAN:
            sx0, sx1 = (bx0 - x0) / vw * MW, (bx1 - x0) / vw * MW; sy0, sy1 = (by0 - y0) / vh * MH, (by1 - y0) / vh * MH
            if sx1 < 0 or sx0 > MW or sy1 < 0 or sy0 > MH: continue
            dist = min(sx0, sy0, MW - sx1, MH - sy1); a_ = clamp01((dist - margin) / fade)
            if li in panels and pu > 0 and rect_rect((sx0, sy0, sx1, sy1), SLOT[li]['rect']): a_ = min(a_, 1 - pu)
            rc = (max(int(math.floor(sx0)), 0), max(int(math.floor(sy0)), 0), min(int(math.ceil(sx1)), MW), min(int(math.ceil(sy1)), MH))
            if rc[2] <= rc[0] or rc[3] <= rc[1]: continue
            mp.paste(Image.blend(mp_c.crop(rc), mp_o.crop(rc), a_), rc[:2]); ocean_report[(i, bx0)] = round(a_, 3)
            FRAME_REP.setdefault(i, dict(labels=[], pins=[], ocean=[], panel=None))['ocean'].append(dict(rect=[round(sx0, 1), round(sy0, 1), round(sx1, 1), round(sy1, 1)], alpha=round(a_, 3)))
    FRAME_REP.setdefault(i, dict(labels=[], pins=[], ocean=[], panel=None))
    if not OCEAN and OCEAN_ALL:
        for (bx0, by0, bx1, by1) in OCEAN_ALL:
            sx0, sx1 = (bx0 - x0) / vw * MW, (bx1 - x0) / vw * MW; sy0, sy1 = (by0 - y0) / vh * MH, (by1 - y0) / vh * MH
            if not (sx1 < 0 or sx0 > MW or sy1 < 0 or sy0 > MH): FRAME_REP[i]['ocean'].append(dict(rect=[round(sx0, 1), round(sy0, 1), round(sx1, 1), round(sy1, 1)], alpha=1.0))
    if li in panels and pu > 0: SR_ = SLOT[li]['rect']; FRAME_REP[i]['panel'] = [SR_[0], SR_[1] + (1 - pu) * TP.get('slide_px', 0), SR_[2], SR_[3] + (1 - pu) * TP.get('slide_px', 0)]; FRAME_REP[i]['panel_alpha'] = round(pu, 3); FRAME_REP[i]['panel_slot'] = SLOT[li]['name']
    frame = Image.new('RGB', (W, H), BG); frame.paste(mp, (0, 0)); d = ImageDraw.Draw(frame, 'RGBA')
    def screen(lon_, lat_):
        px, py = proj(lon_, lat_); return (px - x0) / vw * MW, (py - y0) / vh * MH
    # pins + labels (appear after the camera arrives)
    LD = label_delay_row(li)
    if lt > LD or li == 0:
        d = ImageDraw.Draw(frame, 'RGBA'); labs = CFG['labels'][li]; two_pass = FIX['label_pin_collision']; items = []
        for k, l in enumerate(labs):
            sx, sy = screen(l['lon'], l['lat'])
            if not (-40 < sx < MW + 40 and -20 < sy < MH + 20): continue
            age = lt - LD; r = 10 + 6 * math.sin(min(max(age, 0) * 3, math.pi)); col = colour(l['color'])
            FRAME_REP[i]['pins'].append(dict(text=l['text'], x=round(sx, 1), y=round(sy, 1), r=16))
            def pin(sx=sx, sy=sy, r=r, col=col):
                d.ellipse([sx - r, sy - r, sx + r, sy + r], outline=(255, 240, 200, 255), width=3)
                d.ellipse([sx - 5, sy - 5, sx + 5, sy + 5], fill=col + (255,), outline=(255, 240, 200, 255), width=2)
            def label(k=k, l=l, sx=sx, sy=sy, r=r, col=col, age=age):
                lab = get_label(l['text'], col); pop = smoother(clamp01(age / LS.get('pop_s', 0.35))) if li else 1.0; sc = 0.85 + 0.15 * pop
                side, dy = LAYOUT[li][k]
                r_l = 10 if FIX.get('label_fixed_gap') else r   # fix: label stays at its laid-out position while the pin ring pulses (v5 shifted it by up to 6 px)
                lx = int(sx + r_l + 14) if side == 'R' else int(sx - r_l - 14 - lab.width); lx = min(max(lx, 4), MW - lab.width - 4)
                ly = int(min(max(sy - lab.height / 2 + dy, 4), MH - lab.height - 4))
                if FIX['label_leader']:
                    ab = lab.split()[-1].point(lambda v: 255 if v > 100 else 0).getbbox() or (0, 0, lab.width, lab.height)   # visible (torn-edge) box of the label
                    vx0, vy0, vx1, vy1 = lx + ab[0], ly + ab[1], lx + ab[2], ly + ab[3]
                    nx = min(max(sx, vx0), vx1); ny = min(max(sy, vy0), vy1); dd_ = math.hypot(nx - sx, ny - sy)
                    off = (li, k) in MOVED or dd_ > r + FP['leader_min_gap_px']   # moved by the layout search, or visibly detached
                    if off and dd_ > 4:
                        ux, uy = (nx - sx) / dd_, (ny - sy) / dd_
                        LW = CFG['leader']
                        p0 = (sx + ux * (r - LW['into_ring_px']), sy + uy * (r - LW['into_ring_px']))      # starts inside the ring stroke: no gap
                        p1 = (nx + ux * LW['into_label_px'], ny + uy * LW['into_label_px'])                # ends under the label (label is pasted after): no gap
                        draw_leader(frame, p0, p1, LW, col)
                        FRAME_REP[i].setdefault('leaders', []).append(dict(text=l['text'], p0=[round(p0[0], 1), round(p0[1], 1)], p1=[round(p1[0], 1), round(p1[1], 1)]))
                lab_d = lab.convert('RGBA'); px_, py_ = lx, ly
                if abs(sc - 1) > 0.01:   # scale about the label centre while it pops in
                    lab_d = lab_d.resize((max(1, int(lab.width * sc)), max(1, int(lab.height * sc))), Image.LANCZOS); px_ -= (lab_d.width - lab.width) // 2; py_ -= (lab_d.height - lab.height) // 2
                if pop < 1: lab_d.putalpha(lab_d.getchannel('A').point(lambda v: int(v * pop)))
                if pop > 0: frame.paste(lab_d, (int(px_), int(py_)), lab_d)
                FRAME_REP[i]['labels'].append(dict(text=l['text'], rect=[lx, ly, lx + lab.width, ly + lab.height]))
            items.append((pin, label))
        if two_pass:
            for pin, _ in items: pin()
            for _, label in items: label()
        else:
            for pin, label in items: pin(); label()
        d = ImageDraw.Draw(frame, 'RGBA')
    # legacy v5 behaviour: shift the whole map so the first pin lands right of the still (pads with paper colour). Off in production (panel_slots replaces it).
    if CFG.get('legacy', {}).get('marker_shift') and li in panels and CFG['labels'][li]:
        pin_t_, pout_t_ = panel_times(li); lt_ = lt
        if lt_ > pin_t_ - 1.2:
            _t, _lon, _lat = CFG['labels'][li][0]['text'], CFG['labels'][li][0]['lon'], CFG['labels'][li][0]['lat']; _x, _y = screen(_lon, _lat)
            _u = smoother(clamp01((lt_ - (pin_t_ - 1.2)) / 1.2)); _dx = max(-420, min(420, int(round((979 - _x) * _u)))); _dy = max(-220, min(220, int(round((311 - _y) * _u))))
            _map = np.asarray(frame.crop((0, 0, MW, MH))); _pad = np.pad(_map, ((1250, 1250), (1250, 1250), (0, 0)), mode='constant', constant_values=((238, 238), (229, 229), (208, 208)))
            frame.paste(Image.fromarray(_pad[1250 - _dy:1250 - _dy + MH, 1250 - _dx:1250 - _dx + MW]), (0, 0)); d = ImageDraw.Draw(frame, 'RGBA')
    # panel still: mat, picture, caption and 'AI generated' fade as ONE layer
    # (the mat used to be drawn opaque while only the picture faded, so the
    # fade-out left an empty cream panel with caption -- prolog t1:42
    # Khwarezm, review v2 G2; block_engine already blended one layer)
    if li in panels and pu > 0:
        PX0_, PY0_, PW_, PH_ = SLOT[li]['rect'][0], SLOT[li]['rect'][1], SLOT[li]['w'], SLOT[li]['h']; pxx, pyy = PX0_, int(PY0_ + (1 - pu) * TP.get('slide_px', 0))
        fr = panel_img(li, clamp01((lt - pin_t) / max(pout_t - pin_t, 1)), PW_, PH_).convert('RGBA')
        _base = frame.copy() if pu < 1 else None
        d = torn_rect(frame, pxx - 10, pyy - 10, PW_ + 20, PH_ + 20, fill=(246, 239, 222))
        frame.paste(fr, (pxx, pyy), fr); d = ImageDraw.Draw(frame, 'RGBA')
        d.rectangle([pxx, pyy + PH_ - PN['caption_h'], pxx + PW_, pyy + PH_], fill=(43, 36, 29, 210))
        d.text((pxx + 14, pyy + PH_ - PN['caption_h'] + 8), CAPT[li], font=font(17, True), fill=(252, 242, 222, 255))
        tw = d.textlength('AI generated', font=font(22, True))
        d.text((pxx + PW_ - tw - 14, pyy + 10), 'AI generated', font=font(22, True), fill=(255, 246, 220, 255), stroke_width=2, stroke_fill=(40, 30, 20, 255))
        if _base is not None:
            frame = Image.blend(_base, frame, max(0.0, min(1.0, pu))); d = ImageDraw.Draw(frame, 'RGBA')
    # year chip
    year = rows[li]['tahun_layar']; bw_ = max(100, int(d.textlength(year, font=font(17, True))) + 28)
    d = torn_rect(frame, 18, 14, bw_, 32, fill=(74, 63, 50)); tw = d.textlength(year, font=font(17, True))
    d.text((18 + (bw_ - tw) / 2, 20), year, font=font(17, True), fill=(252, 242, 222, 255))
    # right rail (v6.5, 160 px)
    d.rectangle([MW, 0, W, MH], fill=(84, 74, 62, 255)); d.text((MW + 12, 10), RAIL['title'], font=font(13, True), fill=(252, 242, 222, 255))
    d.text((MW + 12, 28), RAIL['subtitle'], font=font(11), fill=(252, 242, 222, 220)); d.line([MW + 18, 58, MW + 18, 520], fill=(210, 195, 170, 180), width=1)
    for j in range(li + 1):
        yy = 500 - (li - j) * 45
        if yy < 60: continue
        if j == li: d.rectangle([MW, yy - 4, W, yy + 40], fill=(178, 74, 32, 255))
        d.ellipse([MW + 13, yy + 4, MW + 23, yy + 14], outline=(252, 242, 222, 255), width=1)
        d.text((MW + 30, yy), rows[j]['tahun_layar'], font=font(11, True), fill=(252, 242, 222, 255)); d.text((MW + 30, yy + 16), RAIL['names'][j], font=font(10), fill=(252, 242, 222, 220))
    # subtitles
    d.rectangle([0, MH, W, H], fill=(43, 36, 29, 255))
    for a, b, ls in cues:
        if a <= t < b:
            f3 = font(SUB['font_px']); y = MH + 18 if len(ls) > 1 else MH + 34
            for ln in ls:
                tw = d.textlength(ln, font=f3); d.text(((MW - tw) / 2, y), ln, font=f3, fill=(255, 250, 235, 255)); y += 28
    return frame

todo = [] if args.remix else sorted(sel) if sel else range(N)
for i in todo:
    fr = render_frame(i)
    if sel: fr.save(os.path.join(OUT, 'f%05d.png' % i))
    elif proc: proc.stdin.write(fr.tobytes())
    for si, st in enumerate(sheet_times):
        if abs(i / FPS - st) < 0.5 / FPS: frames[si] = fr.copy()
if proc:
    proc.stdin.close(); proc.wait()
if frames and len(frames) == NR:
    sh = Image.new('RGB', (W // 2 * 4, H // 2 * 3), BG)
    for j in range(NR): sh.paste(frames[j].resize((W // 2, H // 2)), ((j % 4) * W // 2, (j // 4) * H // 2))
    sh.save(os.path.join(OUT, 'lembar.jpg'), quality=90)
json.dump(dict(panel_slots=SLOT_NOTES, legend=dict(position=LEG.get('posisi'), expected=CFG['legend']['expected'], ok=LEG_OK, max_rows=LEG.get('maks_baris')), camera=CAM_METRICS, label_layout_changes=LAYOUT_NOTES, ocean_boxes=OCEAN_ALL, frames={str(k): v for k, v in FRAME_REP.items()}, map_size=[MW, MH]), open(os.path.join(OUT, 'engine_report.json'), 'w'), indent=1)

# ---- audio (optional): VO verbatim per offset + BGM, two-pass loudnorm — needs the VO wavs (kept outside the repo)
if args.audio and not sel:
    AU = CFG['audio']; VOF = [find_asset(IN.get('vo_dir'), r['kode'], '.wav', r['vo']['file']) for r in rows]; miss = [v for v in VOF if not os.path.exists(v)]
    if miss: sys.exit('VO files missing (not in repo): ' + ', '.join(miss[:3]) + ' ...')
    inputs, filters, labels = [], [], []
    for idx, r in enumerate(rows):
        inputs += ['-i', VOF[idx]]; ms = int(r['offset_lokal_dtk'] * 1000)
        filters.append(f"[{idx + 1}:a]aresample=48000,pan=stereo|c0=c0|c1=c0,adelay={ms}:all=1[vo{idx}]"); labels.append(f"[vo{idx}]")
    inputs += ['-ss', str(AU['bgm_ss']), '-i', P(AU['bgm'])]
    # SFX cues derived from engine events (config audio.sfx.rules); gains in dB relative to the file
    SF = AU.get('sfx', {}); sfx_ev = []
    if SF:
        for rule in SF['rules']:
            ev = rule['event']; ts = []
            if ev == 'camera_move': ts = ([rule.get('intro_t', 0.3)] if INTRO_T else []) + [starts[k] + m['delay'] for k, m in MV.items()]
            elif ev == 'panel_in': ts = [starts[k] + panel_times(k)[0] for k in panels]
            elif ev == 'labels_in': ts = [starts[k] + label_delay_row(k) for k in range(NR) if CFG['labels'][k] and k not in rule.get('skip_rows', [])]
            elif ev == 'label_in_row': ts = [starts[rule['row']] + label_delay_row(rule['row'])]
            elif ev == 'row_change': ts = [starts[k] for k in range(1, NR)]
            for t_ in ts: sfx_ev.append((t_ + rule.get('offset_s', 0), rule['asset'], rule['gain_db']))
        sfx_ev = [e for e in sfx_ev if e[0] < DUR - 0.2]
        for k_, (t_, a_, g_) in enumerate(sfx_ev):
            inputs += ['-i', P(os.path.join(SF['dir'], SF['prefix'] + a_ + '.wav'))]
            filters.append(f"[{NR + 2 + k_}:a]aresample=48000,pan=stereo|c0=c0|c1=c0,volume={g_}dB,adelay={int(t_ * 1000)}:all=1[sx{k_}]"); labels.append(f"[sx{k_}]")
        json.dump([{'t': round(t_, 3), 'asset': a_, 'gain_db': g_} for t_, a_, g_ in sfx_ev], open(os.path.join(OUT, 'sfx_events.json'), 'w'))   # for tools/assemble_episode.py
        print('sfx cues:', len(sfx_ev), [(round(t_, 1), a_) for t_, a_, _ in sfx_ev][:12])
    filters.append(f"[{NR + 1}:a]aresample=48000,volume={AU['bgm_volume']},afade=t=in:st=0:d={AU['bgm_fade']},afade=t=out:st={DUR - AU['bgm_fade']:.2f}:d={AU['bgm_fade']}[bgm]"); labels.append('[bgm]')
    mix = ''.join(labels) + f"amix=inputs={len(labels)}:duration=longest:normalize=0,apad,atrim=0:{DUR:.3f}"; ln0 = AU['loudnorm']
    silent = os.path.join(OUT, 'prolog-silent.mp4'); p1 = os.path.join(OUT, 'pass1.mp4')
    res = subprocess.run(['ffmpeg', '-y', '-i', silent] + inputs + ['-filter_complex', ';'.join(filters + [mix + f",loudnorm=I={ln0['I']}:TP={ln0['TP']}:LRA={ln0['LRA']}:print_format=json[a]"]), '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', f'{DUR:.3f}', p1], capture_output=True, text=True)
    m = re.search(r'\{\s*"input_i".*?\}', res.stderr, re.S); meas = json.loads(m.group(0)) if m else {}
    ln = (f"loudnorm=I={ln0['I']}:TP={ln0['TP']}:LRA={ln0['LRA']}:measured_I={meas.get('input_i', '-16')}:measured_TP={meas.get('input_tp', '-2')}:measured_LRA={meas.get('input_lra', '11')}"
          f":measured_thresh={meas.get('input_thresh', '-26')}:offset={meas.get('target_offset', '0')}:linear=true,aresample=48000,alimiter=limit={AU['limiter']}:level=false")
    final = os.path.join(OUT, 'prolog-final.mp4')
    subprocess.run(['ffmpeg', '-y', '-i', silent] + inputs + ['-filter_complex', ';'.join(filters + [mix + ',' + ln + '[a]']), '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', f'{DUR:.3f}', final], check=True)
    print(final, DUR)
elif not sel: print('silent video:', os.path.join(OUT, 'prolog-silent.mp4'), round(DUR, 2), 's (no audio; pass --audio with VO files)')
