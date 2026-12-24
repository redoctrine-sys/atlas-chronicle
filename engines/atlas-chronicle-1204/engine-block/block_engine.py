#!/usr/bin/env python3
"""block_engine — config-driven block renderer (Atlas Chronicle 1204), refactored from perakitan-akhir/render_blok01_v5_20261215.py.
One config per block (configs/blokNN.json) + per-shot data (data-shot/blokNN.json). Logic only here; episode data in config/data.

    python block_engine.py configs/blok01.json --assets <asset_root> --out <dir> [--frames N,..] [--times s,..] [--stride N] [--sheet-frames]
                           [--legacy-compat] [--no-video]
--legacy-compat = every fix off (reproduces render_blok01_v5 frames)."""
# ===== SPESIFIKASI URUTAN ep2 (lane A, dari skrip sampel terkunci) =====
# Sumber kebenaran urutan: produksi-1258/loop-micro-war/
# buat_region_tactical_base_kita_fix.py (render_map/frame_final),
# buat_world_touchup_d_naik.py, buat_grading_tactical_war_micro_20261223.py.
# Region/tactical: render_region(grade_base_level=level) -> di kit.render_base:
#   grade_base (paper+terrain saja) -> sea wash masking selection ~land dari
#   land mask asli (pigmen region (172,199,217) opacity 0,75) -> wash wilayah
#   wash dosis +1 gradasi/recolor_region_a -> label wilayah/kota/sungai/laut -> finish ->
#   landscape -> names -> banner pasukan (region/tactical saja,
#   vonis Skipper 2026-12-23 09:26-09:28; war/micro/world tanpa banner).
#   Wash dosis +1 (koreksi Skipper 2026-12-23 11:09, bukan HARD H3):
#   gradasi border 16px fill tengah 0,15 di atas land dosis +1.
# World: wash+relief renderer -> recolor_world_b (parchment olive) ->
#   grade_base('world') -> sea wash layer ~land SELURUH frame (tanpa border
#   oval, laut satu nada sampai tepi) -> render(): graticule/pantai/kompas/
#   label/paper grade touchup 1,25 -> furniture (tanpa inset/legend).
# War/micro: base generatif aset (acuan, TIDAK digrade ulang) -> moving
#   objects code: panah gradasi A di bawah blok titik wash -> label.
# Furniture semua level (mapstyle/ep2_frame.compose_ep2, urutan frame_final):
#   fit_cover 1920x1080 -> border sobekan plat buku varian A -> inset parent
#   asli 272x154 (region=WORLD, tactical=REGION, war=TACTICAL, micro=WAR)
#   -> legend B 272 bawah inset (world tanpa) -> subtitle plakat Alegreya 24
#   dasar y1029 -> judul atas divider Act/arc/blok/tahun center skala 0,90.
# Inset parent berantai dari render level asal TANPA furniture (cache blok
# sama / PNG world), urutan build world->region->tactical->war->micro.
# grade_base_level hanya world/region/tactical bila regrading terkunci on.
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import json, math, re, os, subprocess, sys, hashlib, textwrap, argparse
import numpy as np
# deterministic text layout across machines: Pillow wheels with libraqm default to RAQM (other kerning/shaping), wheels without it to BASIC. Lock BASIC everywhere.
from PIL import ImageFont as _IF
_truetype = _IF.truetype
def _truetype_basic(*a, **k): k.setdefault('layout_engine', _IF.Layout.BASIC); return _truetype(*a, **k)
_IF.truetype = _truetype_basic
ap = argparse.ArgumentParser()
ap.add_argument('config'); ap.add_argument('--assets', default=''); ap.add_argument('--out', default='out')
ap.add_argument('--frames', default=''); ap.add_argument('--times', default=''); ap.add_argument('--stride', type=int, default=0)
ap.add_argument('--sheet-frames', action='store_true'); ap.add_argument('--gate', action='store_true', help='probe one settled frame per shot, run the QA gates, exit 2 on failure (full render refuses to start if this fails)'); ap.add_argument('--legacy-compat', action='store_true'); ap.add_argument('--no-video', action='store_true'); ap.add_argument('--cache', default='', help='dir for per-shot region map cache (speeds up re-renders)')
ap.add_argument('--set', action='append', default=[], help='config override a.b.c=<json>')
args = ap.parse_args()
CFG = json.load(open(args.config, encoding='utf8'))
if os.environ.get('LANDSCAPE')=='sketch': CFG.setdefault('style',{})['landscape']={'on':True,'glyphs':'sketch'}   # sketch glyphs (mountains + tree clumps) for contact sheets
elif os.environ.get('LANDSCAPE')=='1': CFG.setdefault('style',{})['landscape']={'on':True}   # contact-sheet test switch: landscape ON without editing the config (the config flag style.landscape stays default OFF)
for kv in args.set:
    k_, v_ = kv.split('=', 1); d_ = CFG
    for part in k_.split('.')[:-1]: d_ = d_[part]
    d_[k_.split('.')[-1]] = json.loads(v_)
if args.legacy_compat: CFG['fixes'] = {k: False for k in CFG.get('fixes', {})}
# route_style belum ada di config episode baru (ep2 Blok 4 crash KeyError di
# frame rute/legend): default = _default ep1, config episode menimpa bila ada.
CFG.setdefault('route_style', {'_default': {'color': [150, 60, 50], 'width': 6, 'timing': [0.4, 2.6]}})
# Config bukan 1204 WAJIB --assets (pohon aset episodenya sendiri, lane C):
# tanpa itu BASE jatuh ke folder ep1 dan bahan ep1 (collage/world/cliopatria)
# diam-diam terpakai untuk episode lain. 1204 dikenali dari path config /
# field episode / style khas ep1 (spec+venice).
IS_1204 = ('atlas-chronicle-1204' in os.path.abspath(args.config)
           or CFG.get('episode') == 1204
           or bool(CFG.get('rail') and CFG.get('style', {}).get('venice_xy')
                   and not (CFG.get('style', {}).get('frame_furniture_terkunci') or {}).get('on')))
EP2 = bool((CFG.get('style', {}).get('frame_furniture_terkunci') or {}).get('on')) and not IS_1204
if not IS_1204 and not args.assets:
    sys.exit('ERROR: config bukan 1204 (%s) wajib --assets <root aset episode> '
             '(pohon aset ep2 lane C); menolak memakai aset ep1 diam-diam' % args.config)
FIX = CFG.get('fixes', {})
BASE = args.assets or os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
OUT = args.out; os.makedirs(OUT, exist_ok=True); ASET = OUT
IN = CFG['inputs']
FORMAT = json.load(open(f"{BASE}/{IN['format']}"))
print('format:', FORMAT['format'][:60], '| rel lebar', FORMAT['rel']['geometri']['lebar_rel_px'])
FD = f"{BASE}/{IN['fonts_dir']}"
for fn in ('AlegreyaSans-Regular.ttf', 'AlegreyaSans-Bold.ttf', 'AlegreyaSans-Medium.ttf', 'Alegreya.ttf'): assert os.path.exists(f'{FD}/{fn}'), fn
plan = json.load(open(f"{BASE}/{IN['shot_plan']}", encoding='utf8'))
BLK = CFG['block']['number']
blok = [b for b in plan['blok'] if b['blok_nomor'] == BLK][0]
rows = blok['shots']
def _tup(x):
    if isinstance(x, list) and x and all(isinstance(i, (int, float)) for i in x) and len(x) in (2, 3) and False: return tuple(x)
    return x
def _fix_shot(s):
    """JSON lists -> tuples where the renderer needs hashable/concatenable colours."""
    s = dict(s)
    if isinstance(s.get('cam'), dict) or (s.get('pins') and isinstance(s['pins'][0], dict)):
        raise ValueError('data-shot %s masih format rencana (cam/pins objek); '
                         'konversi ke format engine dulu (lane C), tidak ditebak di sini'
                         % s.get('kode', '?'))
    s['cam'] = tuple(s['cam'])
    s['pins'] = [(n, lo, la, tuple(c), sd) for n, lo, la, c, sd in s.get('pins', [])]
    if CFG.get('style', {}).get('label_hierarki') == 'terkunci-ep2':
        # Peristiwa kota penting yang sama tidak titik kedua (Skipper 20:09-20:11 Baghdad):
        # pin ditempel ke koordinat kastil kota, digambar cincin peristiwa + label di bawahnya.
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mapstyle'))
        from mapstyle.label_hierarki import peristiwa_kota_penting as _pkp, event_kota_label as _ekl, EVENT_KOTA_PENTING as _EKP
        _cp = CFG.get('style', {}).get('city_priority', {})
        _penting = _cp.get('penting', _cp.get('rank', []))
        _pins = []; _pin_kota = set(); _pin_kota_info = {}
        for n, lo, la, c, sd in s['pins']:
            _hit = _pkp(n, lo, la, CFG.get('style', {}).get('cities', []), _penting)
            if _hit:
                lo, la = _hit['lon'], _hit['lat']; _pin_kota.add(n)
                if CFG.get('style', {}).get('label_event_kota') == _EKP:
                    _pin_kota_info[n] = _ekl(n, _hit, c)   # nomor 3 TERKUNCI 20:20: satu label nama kota warna event + tahun kecil sejajar
            _pins.append((n, lo, la, c, sd))
        s['pins'] = _pins; s['pin_kota'] = _pin_kota; s['pin_kota_info'] = _pin_kota_info
    if 'shields' in s: s['shields'] = [(n, lo, la, (tuple(c[0]), tuple(c[1])), e) for n, lo, la, c, e in s['shields']]
    _rt = CFG.get('style', {}).get('region_tactical_terkunci') or {}
    if isinstance(_rt, dict) and _rt.get('banner_hanya') and s.get('shields'):
        _wkm = s['cam'][2] * 111.32 * math.cos(math.radians(s['cam'][1]))
        _lvl0 = s.get('level') or ('region' if _wkm >= 1500 else ('war' if _wkm < 150 else 'tactical'))
        if _lvl0 not in _rt['banner_hanya']:   # banner pasukan hanya region/tactical (vonis Skipper 2026-12-23 09:26-09:28, menggantikan tactical/war); shield pasukan di level lain di-strip, shield negara tetap
            try: _negara = set(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'shield-kinds.json'), encoding='utf-8'))['negara'])
            except Exception: _negara = set()
            s['shields'] = [x for x in s['shields'] if x[0] in _negara]
    if s.get('banner_pasukan'):
        _rt2 = CFG.get('style', {}).get('region_tactical_terkunci') or {}
        _bh = _rt2.get('banner_hanya') if isinstance(_rt2, dict) else None
        _lvlb = s.get('level') or 'region'
        if _bh and _lvlb not in _bh: s['banner_pasukan'] = []   # banner hanya region/tactical (Skipper 2026-12-23); deklarasi di war/micro/world tidak digambar
    if s.get('shields'):   # rule 25.16: a shield belongs to the pin of the same name -> sits on the pin's coordinates, shifted up SHIELD_DY px, no caption
        import unicodedata as _ud
        _nz=lambda t:''.join(c for c in _ud.normalize('NFD',t) if _ud.category(c)!='Mn').casefold()
        _pm={_nz(p_[0]):p_ for p_ in s['pins']}; _at=set(); _sh=[]
        for n,lo,la,c,e in s['shields']:
            _kk=_nz(n)
            if _kk not in _pm:   # state shield named after the state (Byzantium) attaches to the pin of its capital (Constantinople): data/shield-kinds.json
                try:
                    _cap=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'data','shield-kinds.json'),encoding='utf-8'))['negara'].get(n)
                    if _cap and _nz(_cap[2]) in _pm: _kk=_nz(_cap[2])
                except Exception: pass
            if _kk in _pm: lo,la=_pm[_kk][1],_pm[_kk][2]; _at.add(n)
            _sh.append((n,lo,la,c,e))
        s['shields']=_sh; s['shield_attach']=_at
    for key in ('route',):
        if key in s: s[key] = (s[key][0], [tuple(p) for p in s[key][1]])
    if 'routes' in s: s['routes'] = [(k, [tuple(p) for p in w]) for k, w in s['routes']]
    if 'gather' in s: s['gather'] = [tuple(p) for p in s['gather']]
    return s
_dp = f"{BASE}/{IN['data_shot']}"
_ds = json.load(open(_dp, encoding='utf8'))
if _ds.get('judul_atas') and not CFG.get('judul_atas'): CFG['judul_atas'] = _ds['judul_atas']   # judul atas ep2 di kepala data-shot
SHOTS = [_fix_shot(s) for s in _ds['shots']]
assert len(SHOTS) == len(rows) == CFG['block']['expected_shots'], (len(SHOTS), len(rows))
for _s, _r in zip(SHOTS, rows): assert _s['kode'] == _r['kode'], (_s['kode'], _r['kode'])
DUR = rows[-1]['offset_lokal_dtk'] + rows[-1]['vo']['durasi_dtk'] + CFG['block'].get('tail_s', 1.2)
print('durasi blok', DUR)
LVL_RULE = {**dict(region_min_km=1500, war_max_km=150), **CFG.get('style', {}).get('level_rule', {})}   # Ridho 2026-12-16: region = wide Mediterranean-class shots only; France/Normandy zoom = tactical; battle = war
SHIELD_DY=-36   # px (1280 frame) shield centre above its pin
def draw_leader(frame,p0,p1,width,col,alpha=255):
    S4=4; pad=int(width)+4; x0=int(min(p0[0],p1[0]))-pad; y0=int(min(p0[1],p1[1]))-pad; x1=int(max(p0[0],p1[0]))+pad; y1=int(max(p0[1],p1[1]))+pad
    lay=Image.new('RGBA',((x1-x0)*S4,(y1-y0)*S4),(0,0,0,0)); ImageDraw.Draw(lay).line([((p0[0]-x0)*S4,(p0[1]-y0)*S4),((p1[0]-x0)*S4,(p1[1]-y0)*S4)],fill=tuple(col)+(alpha,),width=max(1,int(round(width*S4))))
    lay=lay.resize((x1-x0,y1-y0),Image.LANCZOS); frame.paste(lay.convert('RGB'),(x0,y0),lay.split()[-1])
def shot_level(s):
    if s.get('level'): return s['level']
    c = s['cam']; wkm = c[2] * 111.32 * math.cos(math.radians(c[1]))
    return 'region' if wkm >= LVL_RULE['region_min_km'] else ('war' if wkm < LVL_RULE['war_max_km'] else 'tactical')
def _pasukan_cfg(s):
    # Banner hanya region/tactical (vonis Skipper 2026-12-23 09:26-09:28,
    # menggantikan tactical/war): war/micro/world tanpa banner pasukan.
    _rt = CFG.get('style', {}).get('region_tactical_terkunci') or {}
    _bh = _rt.get('banner_hanya') if isinstance(_rt, dict) else None
    if _bh and shot_level(s) not in _bh: return None
    return None if shot_level(s) == 'micro' else CFG.get('style', {}).get('pasukan')
def _cut_bersih(prev, cur):
    # transisi war<->micro ep2+ cut bersih (Skipper 2026-12-22 rekomendasi A):
    # tanpa crossfade 1,6 dtk, tanpa interpolasi kamera/pin. Sambungan lain
    # (termasuk region->tactical zoom terkunci L18) tidak diubah. Micro hanya
    # ada bila level eksplisit, jadi ep1 tidak tersentuh.
    return {shot_level(prev), shot_level(cur)} == {'war', 'micro'}
def _inset_parent(s):
    # inset keymap (Skipper 2026-12-21 15:20 + 21:44 kanan atas; micro inset=war
    # 2026-12-22): hanya shot tactical/war/micro ber-deklarasi inset_keymap.
    # Return (label induk, lebar induk km) atau None.
    if s.get('world') or not s.get('inset_keymap'): return None
    _lvl = shot_level(s); _st = CFG.get('style', {})
    if _lvl == 'micro':
        return ('WAR', float((_st.get('war_micro_terkunci') or {}).get('zoom_war_km', 350)))
    if _lvl in ('tactical', 'war'):
        return ('REGION', float((_st.get('region_tactical_terkunci') or {}).get('zoom_region_km', 2000)))
    return None

def _ep2_parent(si, level):
    """Inset parent berantai ep2: region<-PNG world (inputs.world_map),
    tactical<-region, war<-tactical, micro<-war dari render shot parent
    terdekat sebelumnya di blok yang sama (variants/cache, tanpa
    furniture). Belum ada shot parent = (None, None), inset dilewati
    dan dilaporkan, tidak dikarang. Kembalikan (img, box_frac)."""
    from mapstyle.frame_furniture import INSET_PARENT as _IP
    _pl = _IP.get(level)
    if not _pl: return None, None
    _cam = SHOTS[si]['cam']
    _km = _cam[2] * 111.32 * math.cos(math.radians(_cam[1]))
    if _pl == 'world':
        _cx, _cy = (_cam[0] + 180) / 360, (90 - _cam[1]) / 180
        _fw = min(0.45, _km / 40075.0 * 2)  # kotak wilayah schematic di inset world
        # inset WORLD = base world 1258 final TANPA furniture bila ada di
        # pohon aset (sampel terkunci: world-base-sebelum-furniture),
        # bukan frame world berjudul/berplakat yang mengecil.
        _wb = IN.get('world_map_base')
        _wimg = world
        if _wb and os.path.exists(f"{BASE}/{_wb}"):
            _wimg = Image.open(f"{BASE}/{_wb}").convert('RGB')
        return _wimg, (_cx - _fw / 2, _cy - _fw / 2, _cx + _fw / 2, _cy + _fw / 2)
    for _j in range(si - 1, -1, -1):
        if shot_level(SHOTS[_j]) != _pl or SHOTS[_j].get('world'): continue
        _v = variants[_j]
        _img = Image.open(_v).convert('RGB') if isinstance(_v, str) else _v.convert('RGB')
        if float(np.asarray(_img.resize((32, 18))).mean()) < 5:
            # placeholder hitam ONLY_SHOTS: parent belum dirender.
            # Inset hitam artefak tidak boleh tampil; lewati + laporkan.
            print('ep2 inset: parent', _pl, SHOTS[_j]['kode'],
                  'placeholder hitam (ONLY_SHOTS), inset dilewati', flush=True)
            return None, None
        # placeholder ONLY_SHOTS = hitam polos, bukan parent asli:
        # jangan jadi inset artefak hitam (Blok 4 2026-12-23)
        if sum(_img.resize((8, 8)).convert('L').getdata()) < 8 * 64 * 8:
            continue
        _pc = SHOTS[_j]['cam']
        _pkm = _pc[2] * 111.32 * math.cos(math.radians(_pc[1]))
        _fw = min(0.9, max(0.16, _km / max(_pkm, 1e-9))); _fh = _fw  # min 0,16: micro di inset war tidak jadi titik
        _cx = 0.5 + (_cam[0] - _pc[0]) / max(_pc[2], 1e-9)
        _cy = 0.5 - (_cam[1] - _pc[1]) / max(_pc[2] * math.cos(math.radians(40)) * 1080 / 1920, 1e-9)
        return _img, (_cx - _fw / 2, _cy - _fh / 2, _cx + _fw / 2, _cy + _fh / 2)
    print('ep2 inset: parent', _pl, 'belum ada shot sebelumnya di blok; inset dilewati', flush=True)
    return None, None

PAPER = (238, 229, 208); LAND = (168, 184, 128); INK = (52, 40, 28); CREAM = (252, 242, 222)
ST = CFG['style']
SPEC = {k: tuple(v) for k, v in ST.get('spec', {}).items()}   # ep2 tanpa spec/venice/zara ep1: netral, bukan crash (lane C mengisi warna ep2)
VE = tuple(ST.get('venice', (150, 110, 50))); ZARA = tuple(ST.get('zara', (0, 0))); VENICE = tuple(ST.get('venice_xy', (0, 0)))
world = Image.open(f"{BASE}/{IN['world_map']}").convert('RGB')

# ---------- font & label sobek ----------
def font(sz,bold=False,med=False):  # UI: Alegreya Sans
    fn='AlegreyaSans-Bold.ttf' if bold else 'AlegreyaSans-Medium.ttf' if med else 'AlegreyaSans-Regular.ttf'
    return ImageFont.truetype(f'{FD}/{fn}',int(round(sz)))
from PIL import features as _pf
SMCP = {}   # text layout is locked to BASIC (cross-OS parity); BASIC rejects font features even when libraqm exists (Linux). Labels are upper-case, so smcp is a no-op anyway
def map_font(sz,bold=True):  # peta: Alegreya SC (smcp)
    f=ImageFont.truetype(f'{FD}/Alegreya.ttf',int(round(sz)))
    try: f.set_variation_by_axes([700 if bold else 400])
    except Exception: pass
    return f
_paper_piece = [None]
def paper_piece(*a, **k):
    # collage = bahan ep1 (segmen-01): import lazy, hanya saat label sobek
    # ep1 benar-benar digambar; jalur ep2 (label hierarki) tidak menyentuhnya.
    if _paper_piece[0] is None:
        sys.path.insert(0, f'{BASE}/segmen-01/final-v36/builder-beku')
        from collage import paper_piece as _pp
        _paper_piece[0] = _pp
    return _paper_piece[0](*a, **k)
LABEL_PX=14.625
def buat_label(nama,col):
    f=map_font(LABEL_PX,True); tmp=ImageDraw.Draw(Image.new('RGBA',(10,10)))
    tw=int(tmp.textlength(nama,font=f))
    isi=Image.new('RGBA',(tw+20,23),(252,250,244,255)); dd=ImageDraw.Draw(isi)
    dd.rectangle([0,0,4,23],fill=col+(255,)); dd.text((9,3),nama,font=f,fill=col+(255,),**SMCP)
    return paper_piece(isi,seed=1204,edge=4,jag=2.6,angle=0)  # border sobek seragam
LABELS={}
def label(nama,col):
    if (nama,col) not in LABELS: LABELS[(nama,col)]=buat_label(nama,col)
    return LABELS[(nama,col)]
def _label_hierarki_on():
    # Hierarki label ep2+ TERKUNCI (Skipper 2026-12-21 18:04-18:11):
    # tag sobek pensiun, peristiwa label langsung di titik keep-out keras.
    # Tanpa style.label_hierarki jalur ep1 persis; world tidak diubah.
    from mapstyle.label_hierarki import enabled as _lh_enabled
    return _lh_enabled(CFG.get('style',{}).get('label_hierarki'))
def _base_feel_cfg():
    # Base feel Aquilan tingkat 2 ep2+ (koreksi Skipper 2026-12-21 18:22
    # "Base mapnua sekarang berwarna. Sedangkan tadi tidak"): parchment
    # ivory pucat panel uji, region saja; tanpa style.base_feel ep1
    # persis, tactical/war/world tidak diubah.
    from mapstyle.kit import feel_cfg as _feel_cfg
    return _feel_cfg(CFG.get('style',{}).get('base_feel'))
def _sea_wash_cfg(level):
    # Sea wash ep2+ masking selection land mask asli di render_base
    # (Skipper 2026-12-22 23:56 cara fill paksa salah; konsul Sonnet).
    # Hanya level terkunci world/region/tactical; war/micro acuan dan
    # ep1 tanpa config tidak berubah. World dibangun dari base mask
    # yang sama saat aset ep2 dibuat, bukan recolor frame jadi.
    _cfg=CFG.get('style',{}).get('sea_region_terkunci')
    if level not in ('world','region','tactical'): return None
    from mapstyle.kit import sea_wash_cfg as _sw_cfg
    return _sw_cfg(_cfg)
def _grade_base_level(level):
    # Regrading terkunci (dosis1): grade_base di layer base sebelum sea
    # wash dosis +1/label/furniture, hanya world/region/tactical; war/micro
    # acuan tidak digrade ulang. Mati/tanpa config = None = jalur lama persis.
    _rg = CFG.get('style', {}).get('regrading_war_micro_terkunci') or {}
    if not _rg.get('on'): return None
    return level if level in (_rg.get('level_digrade') or ['world', 'region', 'tactical']) else None

def _generatif_style(s):
    """Base war/micro generatif terkunci: style.base_war_style/
    base_micro_style diawali 'generatif-' atau shot war.base_asset.
    Tanpa itu jalur war_v18 DEM lama persis (ep1 tidak berubah)."""
    _lvl = shot_level(s)
    if _lvl not in ('war', 'micro'): return None
    _wm = CFG.get('style', {}).get('war_micro_terkunci') or {}
    _st = ((s.get('war') or {}).get('base_style')
           or _wm.get('base_war_style' if _lvl == 'war' else 'base_micro_style') or '')
    _asset = (s.get('war') or {}).get('base_asset') or _wm.get(
        'base_war_asset' if _lvl == 'war' else 'base_micro_asset')
    if str(_st).startswith('generatif-') or _asset:
        return _asset  # bisa None: error jelas di renderer, bukan fallback diam-diam
    return None

def _render_generatif(s, si, _v, _avoid):
    """War/micro base generatif dari aset + moving objects code.

    Base = gambar generate terkunci (terrain/landscape representatif
    Cannae sepia) dari pohon aset; kode menggambar di atasnya:
    panah gradasi A (di bawah blok), blok titik wash micro_dot
    (tegak lurus kamera, logo unit pojok, leader shield solid,
    TANPA banner war/micro (Skipper 2026-12-23 09:26 banner
    hanya region+tactical), label peta war.map_labels. Posisi pasukan dari data shot
    [BELUM VERIFIED schematic lane C/F]; arah Hulagu timur /
    Baiju barat / Kitbuqa selatan dijaga micro_dot.cek_arah_pasukan.
    Bentuk RR sama war_v18 supaya hilir (finish/names/boxes) utuh."""
    import numpy as _np
    from mapstyle import micro_dot as _MD, rigging as _RG
    from mapstyle.ep2_frame import fit_cover as _fit
    _lvl = shot_level(s); _war = dict(s.get('war') or {})
    _asset = _generatif_style(s)
    if not _asset:
        raise FileNotFoundError(
            'base %s generatif terkunci tapi aset belum dinyatakan: isi '
            'shot war.base_asset atau style.war_micro_terkunci.base_%s_asset '
            '(pohon aset ep2 lane C); tidak jatuh ke DEM diam-diam' % (_lvl, _lvl))
    _path = _asset if os.path.isabs(_asset) else os.path.join(BASE, _asset)
    if not os.path.exists(_path):
        raise FileNotFoundError('base %s generatif tidak ditemukan: %s '
                                '(menunggu lane C)' % (_lvl, _path))
    _site = _war.get('site') or {}
    _site_ll = ((_site['lon'], _site['lat']) if 'lon' in _site
                else (s['cam'][0], s['cam'][1]))
    _blocks = [b for b in _war.get('blocks', []) if 'lon' in b and 'lat' in b]
    _MD.cek_arah_pasukan(_blocks, _site_ll)
    _img = _fit(Image.open(_path).convert('RGB'),
                int(TW * KS), int(TH * KS)).convert('RGBA')
    _sk = _img.width / 1920.0
    # Movement (Skipper 2026-12-23 21:35): bila shot punya data gerak,
    # base tanpa pasukan + daftar unit/panah disimpan untuk digambar per
    # frame oleh mapstyle/movement.py. Frame statis di sini tetap apa
    # adanya = keadaan akhir gerak; aset/unit terkunci tidak berubah.
    _gerak = _RG.ada_gerak(_war)
    _base_gerak = _img.convert('RGB') if _gerak else None
    _denah_gerak = None
    _g_unit, _g_panah = [], []
    # panah dulu (di bawah blok): war.arrows eksplisit, atau block path+arrow
    _arrows = list(_war.get('arrows', []))
    for _b in _blocks:
        if _b.get('arrow') and _b.get('path'):
            _arrows.append(dict(path=list(_b['path']) + [[_b['lon'], _b['lat']]],
                                color=_b.get('color', (168, 52, 42)),
                                tipe=_b.get('arrow_tipe') or _b.get('panah_tipe') or 'serang',
                                nama=_b.get('nama') or _b.get('label')))
    for _a in _arrows:
        _MD.cek_arah_pasukan(
            [dict(nama=_a.get('nama'), lon=_a['path'][0][0], lat=_a['path'][0][1])]
            if _a.get('nama') and _a.get('path') else [], _site_ll)
        _pts = [_v.proj(float(lo), float(la)) for lo, la in _a.get('path', [])]
        if len(_pts) >= 2:
            _MD.draw_arrow_gradasi_a(_img, _pts, tuple(_a.get('color', (168, 52, 42))),
                                     tipe=_a.get('tipe') or _a.get('type') or 'serang')
            _g_panah.append(dict(pts=_pts, warna=tuple(_a.get('color', (168, 52, 42))),
                                 tipe=_a.get('tipe') or _a.get('type') or 'serang', lebar=1.0))
    # denah castle micro: code datar tampak atas di atas base
    # generatif (bukan piktorial); crop/skala dari data-shot
    if _lvl == 'micro' and _war.get('denah_crop'):
        _dc = _war['denah_crop']
        _MD.denah_castle(_img, crop=tuple(_dc.get('crop', (0, 0))),
                         skala=float(_dc.get('skala', 1.0)))
        if _gerak:
            _denah_gerak = _MD.denah_castle(
                Image.new('RGBA', _img.size, (0, 0, 0, 0)),
                crop=tuple(_dc.get('crop', (0, 0))),
                skala=float(_dc.get('skala', 1.0)))
    # Banjir kontak statis = keadaan akhir gerak.banjir (air penuh di
    # kamp yang dibanjiri, B4-09; Skipper 2026-12-24 07:23 kontak
    # wajib ada di shot kontak). Per frame air tumbuh di movement.py.
    _bj = (_war.get('gerak') or {}).get('banjir')
    if _bj:
        # wash tak beraturan dari tanggul jebol ke kamp, BUKAN
        # lingkaran/oval geometris (Skipper 2026-12-24 08:02)
        from mapstyle.movement import gambar_banjir_wash as _gbw
        _gbw(_img,
             [(float(a) * _img.width, float(b) * _img.height)
              for a, b in _bj['poligon_frac']],
             (float(_bj['sumber_frac'][0]) * _img.width,
              float(_bj['sumber_frac'][1]) * _img.height),
             1.0, skala=_sk)
    _boxes = []
    # ukuran blok frame terkunci: war 36x88; micro 54x132 dikecilkan
    # 30% (Skipper 2026-12-23 10:34, bersama micro 20 km 10:33):
    # skala dari config war_micro_terkunci.blok_pasukan_micro_skala
    # (wajib 0,70, gate unit_micro), default konstanta micro_dot.
    _skala_blok = float((CFG.get('style', {}).get('war_micro_terkunci')
                         or {}).get('blok_pasukan_micro_skala')
                        or _MD.SKALA_BLOK_MICRO) if _lvl == 'micro' else 1.0
    _bw0, _bh0 = ((36, 88) if _lvl == 'war'
                  else (54 * _skala_blok, 132 * _skala_blok))
    if not _blocks and (_war.get('encirclement') or {}).get('sektor'):
        # Blok titik sektor arah terverifikasi: Hulagu timur (utama,
        # depan Menara Ajami), Baiju barat, Kitbuqa selatan/tenggara,
        # Abbasid dalam kota timur. Titik persis penyeberangan/kemah/
        # katapel [BELUM VERIFIED] schematic: posisi px dari
        # sektor.pos_frac data-shot (relatif frame base generatif
        # yang tidak tergeoreferensi), bukan klaim koordinat.
        # TANPA banner war/micro (Skipper 2026-12-23 09:26 banner
        # hanya region+tactical); leader shield solid per pihak.
        _site_px = _war.get('site_px_frac') or (0.5, 0.5)
        _sx, _sy = _site_px[0] * _img.width, _site_px[1] * _img.height
        _seed = 0
        _leader_pihak = set()
        for _sek in _war['encirclement']['sektor']:
            if _sek.get('tanpa_aksi'):
                continue  # garnisun diam dan tidak melakukan kontak tidak digambar (Skipper 2026-12-24 07:39)
            _arah = str(_sek.get('arah', '')).lower()
            _kunci = ('dalam' if 'dalam' in _arah else
                      'timur' if _arah.startswith('timur') else
                      'barat' if _arah.startswith('barat') else
                      'selatan' if 'selatan' in _arah else
                      'utara' if _arah.startswith('utara') else None)
            if not _kunci or not _sek.get('pos_frac'): continue
            _pihak = str(_sek.get('pihak', ''))
            _pl = _pihak.lower()
            if 'abbasid' in _pl:
                _col = _MD.BIRU_ABBASID  # (45,105,185): biru lama (72,102,140) masih terbaca titik hitam di war (Skipper 2026-12-24 07:07)
            elif 'mongol' in _pl or 'hulagu' in _pl or 'baiju' in _pl or 'kitbuqa' in _pl:
                _col = _MD.MERAH_MONGOL
            else:
                _col = tuple(_sek.get('warna') or _MD.MERAH_MONGOL)  # HANYA pihak di luar Mongol/Abbasid: warna wash dari data (tetap dijaga warna_titik_terbaca, hitam ditolak)
            _pos = [(float(a) * _img.width, float(b) * _img.height)
                    for a, b in _sek['pos_frac']]
            if _kunci != 'dalam' and _sek.get('panah', True):  # panah gradasi A sektor -> site, di bawah blok
                _mx = sum(q[0] for q in _pos) / len(_pos)
                _my = sum(q[1] for q in _pos) / len(_pos)
                _ujung = 0.45 if _lvl == 'war' else 0.72
                _MD.draw_arrow_gradasi_a(
                    _img, [(_mx, _my),
                           (_sx + (_mx - _sx) * _ujung,
                            _sy + (_my - _sy) * _ujung)],
                    _col, tipe='serang',
                    lebar=(1.6 if _lvl == 'war' else 2.1))
                _g_panah.append(dict(
                    pts=[(_mx, _my), (_sx + (_mx - _sx) * _ujung,
                                      _sy + (_my - _sy) * _ujung)],
                    warna=_col, tipe='serang',
                    lebar=(1.6 if _lvl == 'war' else 2.1)))
            for _i2, (_cx, _cy) in enumerate(_pos):
                _seed += 1
                if _sek.get('kapal'):   # ship v4 terkunci, tanpa logo/shield
                    _wk = _RG.UKURAN_KAPAL[_lvl] * _sk; _hd = _sek.get('hadap') or 'kanan'
                    _g_unit.append(dict(cx=_cx, cy=_cy, warna=_col, unit=None, leader=False, bw=_wk, bh=_wk, seed=_seed, pihak=_pihak,
                                        lebar_panah=1.6, skala_logo=1.0, kapal=_sek['kapal'], hadap=_hd))
                    _boxes.append(_RG.gambar_kapal(_img, _cx, _cy, _sek['kapal'], _wk, _hd)); continue
                _grup = _sek.get('grup') or ('abbasid' if _kunci == 'dalam' else 'mongol')
                _leader = _grup not in _leader_pihak
                _leader_pihak.add(_grup)
                _unit = (None if _leader else
                         ('cav' if _i2 % 3 == 1 else
                          'arch' if _i2 % 3 == 2 else None))
                _g_unit.append(dict(
                    cx=_cx, cy=_cy, warna=_col, unit=_unit, leader=_leader,
                    bw=_bw0 * _sk, bh=_bh0 * _sk, seed=_seed, pihak=_pihak,
                    lebar_panah=(1.6 if _lvl == 'war' else 2.1),
                    skala_logo=(_MD.SKALA_LOGO_MICRO
                                if _lvl == 'micro' else 1.0)))
                _boxes.append(_MD.wash_dot_block(
                    _img, _cx, _cy, _col, unit=_unit, leader=_leader,
                    bw=_bw0 * _sk, bh=_bh0 * _sk, seed=_seed,
                    skala_logo=(_MD.SKALA_LOGO_MICRO
                                if _lvl == 'micro' else 1.0)))
    for _i, _b in enumerate(_blocks):
        _cx, _cy = [float(x) for x in _v.proj(float(_b['lon']), float(_b['lat']))]
        _bw = float(_b.get('bw_px') or _bw0) * _sk
        _bh = float(_b.get('bh_px') or _bh0) * _sk
        _g_unit.append(dict(
            cx=_cx, cy=_cy, warna=tuple(_b.get('color', (168, 52, 42))),
            unit=_b.get('unit') or _b.get('tipe_unit'),
            leader=bool(_b.get('leader')), bw=_bw, bh=_bh, seed=_i + 1,
            pihak=_b.get('side') or _b.get('nama'), blok=_b,
            skala_logo=(_MD.SKALA_LOGO_MICRO if _lvl == 'micro' else 1.0)))
        _boxes.append(_MD.wash_dot_block(
            _img, _cx, _cy, tuple(_b.get('color', (168, 52, 42))),
            unit=_b.get('unit') or _b.get('tipe_unit'),
            leader=bool(_b.get('leader')),
            bw=_bw, bh=_bh, seed=_i + 1,  # bw_px eksplisit = ukuran final; default _bw0 sudah skala 0,70 micro
            skala_logo=(_MD.SKALA_LOGO_MICRO if _lvl == 'micro' else 1.0)))
    # label peta war/micro dari data-shot war.map_labels (grammar
    # region terkunci): event = nama Alegreya Bold + tahun kecil
    # sejajar, kota = titik merah + Alegreya Italic, sungai =
    # Alegreya Italic miring 'Nama R.', wilayah = AlegreyaSC tracking
    _names = Image.new('RGBA', _img.size, (0, 0, 0, 0))
    _nd = ImageDraw.Draw(_names)
    _label_rects = []   # deklarasi QC: rect label war/micro + anchor kota micro (Skipper 2026-12-23 11:00 label kota tidak boleh jauh)
    def _italic_font(sz):
        _fp = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           'mapstyle', 'fonts', 'Alegreya-Italic-VF.ttf')
        _f = ImageFont.truetype(_fp, max(1, int(round(sz))))
        try: _f.set_variation_by_axes([500])
        except Exception: pass
        return _f
    for _l in _war.get('map_labels', []):
        _x = float(_l['x_frac']) * _img.width
        _y = float(_l['y_frac']) * _img.height
        _kind = _l.get('kind', 'kota')
        _halo = dict(stroke_width=max(2, round(3 * _sk)),
                     stroke_fill=(246, 239, 222, 220))
        if _kind == 'event':
            _sz = float(_l.get('size', 42)) * _sk
            _fn = map_font(_sz, True); _fy = map_font(_sz * 0.62, True)
            _nama = str(_l['text']); _tahun = str(_l.get('year', ''))
            _wn = _nd.textlength(_nama, font=_fn)
            _wy = _nd.textlength(_tahun, font=_fy) if _tahun else 0
            _gap = _sz * 0.22 if _tahun else 0
            _x0 = _x - (_wn + _gap + _wy) / 2
            _base = _y + _sz * 0.36
            _nd.text((_x0, _base), _nama, font=_fn,
                     fill=(62, 44, 28, 255), anchor='ls', **_halo)
            if _tahun:
                _nd.text((_x0 + _wn + _gap, _base), _tahun, font=_fy,
                         fill=(62, 44, 28, 255), anchor='ls', **_halo)
            _lr = dict(nama=_nama, rect=[_x0 / _sk, (_base - _sz) / _sk,
                                         (_x0 + _wn + _gap + _wy) / _sk,
                                         _base / _sk])
            _af = _l.get('anchor_frac')
            if _lvl == 'micro' and _af:
                _lr['anchor_kota'] = [float(_af[0]) * 1920.0,
                                      float(_af[1]) * 1080.0]
                _lr['maks_jarak_anchor_px'] = float(
                    _l.get('maks_jarak_anchor_px') or 72)
            _label_rects.append(_lr)
        elif _kind == 'sungai':
            _lab = Image.new('RGBA', (int(420 * _sk), int(70 * _sk)),
                             (0, 0, 0, 0))
            _ld = ImageDraw.Draw(_lab)
            _ld.text((_lab.width / 2, _lab.height / 2), str(_l['text']),
                     font=_italic_font(float(_l.get('size', 34)) * _sk),
                     fill=(52, 74, 86, 255), anchor='mm', **_halo)
            _rot = _lab.rotate(float(_l.get('angle', 0)), expand=True)
            _names.alpha_composite(
                _rot, (int(_x - _rot.width / 2), int(_y - _rot.height / 2)))
            _nd = ImageDraw.Draw(_names)
            _label_rects.append(dict(
                nama=str(_l['text']),
                rect=[(_x - _rot.width / 2) / _sk,
                      (_y - _rot.height / 2) / _sk,
                      (_x + _rot.width / 2) / _sk,
                      (_y + _rot.height / 2) / _sk]))
        elif _kind == 'wilayah':
            _f = map_font(float(_l.get('size', 25)) * _sk, True)
            _teks = str(_l['text']); _track = 3 * _sk
            _ws = [_nd.textlength(c, font=_f) for c in _teks]
            _cx0 = _x - (sum(_ws) + _track * (len(_teks) - 1)) / 2
            for _c, _cw in zip(_teks, _ws):
                _nd.text((_cx0, _y), _c, font=_f,
                         fill=(96, 72, 44, 255), anchor='lm', **_halo)
                _cx0 += _cw + _track
        elif _kind == 'air':
            # Label kanal/tanggul banjir (B4-09): italic biru air,
            # tanpa shield; posisi schematic [BELUM VERIFIED].
            _f = _italic_font(float(_l.get('size', 25)) * _sk)
            _anc = _l.get('anchor', 'lm')
            _nd.text((_x, _y), str(_l['text']), font=_f,
                     fill=(38, 84, 128, 255), anchor=_anc, **_halo)
            _tw = _nd.textlength(str(_l['text']), font=_f)
            _x0 = _x if _anc == 'lm' else _x - _tw
            _label_rects.append(dict(
                nama=str(_l['text']),
                rect=[_x0 / _sk, (_y - 16 * _sk) / _sk,
                      (_x0 + _tw) / _sk, (_y + 16 * _sk) / _sk]))
        elif _kind == 'pasukan':
            # Label asal kontingen vassal (Skipper 2026-12-24 07:23:
            # kontingen yang disebut VO tampil blok beda warna +
            # label asal). Shield token polos warna pihak di kiri
            # teks (registry shield_negara: tak terdaftar = polos
            # wash, emblem tidak dikarang).
            _f = map_font(float(_l.get('size', 27)) * _sk, True)
            _col_l = tuple(_l.get('warna') or (62, 44, 28))
            _anc = _l.get('anchor', 'lm')
            _sw, _sh = 20 * _sk, 24 * _sk
            _tw = _nd.textlength(str(_l['text']), font=_f)
            _x0 = _x if _anc == 'lm' else _x - _sw - 8 * _sk - _tw
            _pts = [(_x0, _y - _sh / 2), (_x0 + _sw, _y - _sh / 2),
                    (_x0 + _sw, _y + _sh * 0.18),
                    (_x0 + _sw / 2, _y + _sh / 2),
                    (_x0, _y + _sh * 0.18)]
            _nd.polygon(_pts, fill=_col_l + (255,),
                        outline=(246, 239, 222, 255), width=max(1, int(2 * _sk)))
            _nd.text((_x0 + _sw + 8 * _sk, _y), str(_l['text']), font=_f,
                     fill=(62, 44, 28, 255), anchor='lm', **_halo)
            _label_rects.append(dict(
                nama=str(_l['text']),
                rect=[_x0 / _sk, (_y - _sh / 2) / _sk,
                      (_x0 + _sw + 8 * _sk + _tw) / _sk,
                      (_y + _sh / 2) / _sk]))
        else:  # kota cerita
            _r = 7 * _sk
            _nd.ellipse([_x - _r, _y - _r, _x + _r, _y + _r],
                        fill=(150, 44, 36, 255),
                        outline=(246, 239, 222, 255), width=2)
            _anc = _l.get('anchor', 'lm')
            _dx = (14 if _anc == 'lm' else -14) * _sk
            _nd.text((_x + _dx, _y), str(_l['text']),
                     font=_italic_font(float(_l.get('size', 28)) * _sk),
                     fill=(62, 44, 28, 255), anchor=_anc, **_halo)
    for _l in _war.get('labels', []):
        if 'lon' not in _l or 'lat' not in _l: continue
        _x, _y = _l.get('_px') or [float(v) for v in _v.proj(float(_l['lon']), float(_l['lat']))]
        _f = map_font(30 * _sk, True)
        _nd.text((_x, _y), str(_l.get('text', '')), font=_f,
                 fill=(62, 44, 28, 255), anchor='mm',
                 stroke_width=3, stroke_fill=(246, 239, 222, 220))
    print('generatif', _lvl, rows[si]['kode'], 'base', _asset,
          'blok', len(_blocks), 'panah', len(_arrows), flush=True)
    return dict(img=_img, land=_np.ones((_img.height, _img.width), bool),
                wash=[], finish=lambda L: L.convert('RGBA'), names=_names,
                boxes=[], overlaps=[], dropped=[], block_boxes=_boxes,
                label_rects=_label_rects,
                gerak=(dict(base=_base_gerak, atas_panah=_denah_gerak,
                            units=_g_unit, arrows=_g_panah)
                       if _gerak else None))

def _shot_gerak(s):
    from mapstyle import rigging as _RG
    return _generatif_style(s) is not None and _RG.ada_gerak(s.get('war'))
GERAK_FILE = {}    # si -> awalan berkas lapis gerak (cache/spill, bukan RAM)
def _simpan_gerak(si, RR, awalan):
    """Lapis gerak shot ke disk: base tanpa pasukan, denah, label, unit."""
    _g = RR.get('gerak')
    if not _g: return
    _g['base'].save(awalan + '.gerak-base.png', compress_level=1)
    if _g['atas_panah'] is not None:
        _g['atas_panah'].save(awalan + '.gerak-denah.png', compress_level=1)
    RR['names'].save(awalan + '.gerak-names.png', compress_level=1)
    json.dump(dict(units=_g['units'], arrows=_g['arrows']),
              open(awalan + '.gerak.json', 'w'))   # terakhir: penanda lengkap
    GERAK_FILE[si] = awalan

def _label_skala(s):
    # Skala label/ikon per level terkunci (Skipper 2026-12-21 18:18
    # "Region map dulu. War map nanti. Region map opsi A"): region
    # 0,75x; tactical/war 1,0x (war ditunda); world tidak diubah.
    if not _label_hierarki_on() or s.get('world'): return 1.0
    from mapstyle.label_hierarki import skala_level
    return skala_level(shot_level(s))
def _event_skala(s):
    # Skala simbol region nomor 3 TERKUNCI (Skipper 2026-12-21 19:06
    # logo kota event lebih besar; 19:11 "Ini nomor 3"): event region
    # 1,80x; tactical/war/world 1,0x.
    if not _label_hierarki_on() or s.get('world') or shot_level(s)!='region': return 1.0
    from mapstyle.label_hierarki import skala_simbol
    return skala_simbol('region','event')
def _peristiwa_box(x,y,nama,sk=1.0,ev=1.0):
    from mapstyle.label_hierarki import label_peristiwa_box
    return label_peristiwa_box(x,y+27*sk*ev,nama,map_font(20*sk*(0.7+0.3*ev),True))   # label langsung di bawah titik peristiwa (opsi C iterasi2), region 0,75x, event nomor 3 1,80x (font ikut 1,24x seperti panel uji)
def _event_kota_map(s):
    # {nama kota penting lower: {kota,tahun,warna}} untuk renderer region/tactical nomor 3 20:20
    return {str(v.get('kota','')).lower(): v for v in (s.get('pin_kota_info') or {}).values() if v and v.get('kota')}
def _event_kota_box(x,y,info,sk=1.0):
    # keep-out label tunggal nama kota penting + tahun kecil di kanan kastil (perkiraan kotak nama kota region/tactical)
    from mapstyle.label_hierarki import label_peristiwa_box
    _teks = str(info.get('kota','')) + ((' ' + str(info.get('tahun'))) if info.get('tahun') else '')
    _b = label_peristiwa_box(x + 95*sk, y, _teks, map_font(24*sk,True))
    return (x - 34*sk, min(y - 34*sk, _b[1]), _b[2], max(y + 34*sk, _b[3]))
def _pasukan_font_skala(s):
    # Font opsi C TERKUNCI (Skipper 2026-12-21 19:16 nama pasukan
    # lebih besar sedikit; 19:19 "Opsi C"): nama pasukan/rute
    # region 1,30x; tactical/war/world 1,0x.
    if not _label_hierarki_on() or s.get('world') or shot_level(s)!='region': return 1.0
    from mapstyle.label_hierarki import skala_font
    return skala_font('region','pasukan')
def _route_label_box(x,y,teks,sk=1.0,pas=1.0):
    _d=ImageDraw.Draw(Image.new('RGBA',(10,10))); _tw=_d.textlength(teks,font=map_font(17*sk*pas,True))
    return (x,y,x+_tw+8*sk,y+26*sk*pas)
SHIELD_CACHE={}
def shield_img(c1,c2,emblem):
    if (c1,c2,emblem) in SHIELD_CACHE: return SHIELD_CACHE[(c1,c2,emblem)]
    S=3; w,h=34*S,42*S; im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    pts=[(2*S,2*S),(32*S,2*S),(32*S,20*S),(17*S,40*S),(2*S,20*S)]
    d.polygon(pts,fill=c1+(255,),outline=INK+(255,))
    d.polygon([(17*S,2*S),(32*S,2*S),(32*S,20*S),(17*S,40*S)],fill=c2+(255,))
    d.line(pts+[pts[0]],fill=INK+(255,),width=2*S)
    if emblem=='cross':
        d.rectangle([15*S,8*S,19*S,28*S],fill=(150,20,40,255)); d.rectangle([9*S,14*S,25*S,18*S],fill=(150,20,40,255))
    elif emblem=='crescent':
        d.ellipse([8*S,9*S,26*S,27*S],fill=(60,110,60,255)); d.ellipse([13*S,7*S,29*S,25*S],fill=c2+(255,))
    else: # lion disederhanakan: bintang emas (emblem generik, bukan klaim heraldik rinci)
        cx,cy=17*S,17*S
        star=[(cx+ (10*S if i%2==0 else 4*S)*math.cos(-math.pi/2+i*math.pi/5),
               cy+ (10*S if i%2==0 else 4*S)*math.sin(-math.pi/2+i*math.pi/5)) for i in range(10)]
        d.polygon(star,fill=(212,160,60,255),outline=INK+(255,))
    r=im.resize((34,42),Image.LANCZOS); SHIELD_CACHE[(c1,c2,emblem)]=r; return r

# subtitle cues <=42 kar, maks 2 baris
CUES_CACHE={}
def cues_for(text,dur):
    # Baris dibangun dulu (maks 42 kar), cue = pasangan maks 2 baris:
    # tidak ada kata terpotong wrap (cacat klip lama: part 78 kar
    # ter-wrap 3 baris lalu [:2] membuang baris ketiga).
    key=(text,round(dur,3))
    if key in CUES_CACHE: return CUES_CACHE[key]
    lines_all=[]; cur=''
    for w in text.split():
        if cur and len(cur)+1+len(w)>42: lines_all.append(cur); cur=w
        else: cur=(cur+' '+w).strip()
    if cur: lines_all.append(cur)
    cues=[lines_all[i:i+2] for i in range(0,len(lines_all),2)]
    out=[]; total=sum(len(l) for c in cues for l in c) or 1; t=0
    for lines in cues:
        d=dur*sum(len(l) for l in lines)/total
        out.append((t,t+d,lines)); t+=d
    CUES_CACHE[key]=out; return out

def draw_teks_selingan(frame, teks, alpha=1.0):
    """Tulisan singkat/quote selingan pembuka blok (ep2+, Skipper 2026-12-21):
    teks_selingan dari shot plan (atau data-shot) tampil selama selingan
    fullscreen, pita bawah area peta di atas caption still + band subtitle,
    terpusat, Alegreya (map_font) terbaca di 1280. Pita sempit di bawah
    supaya tidak menutupi subjek utama still. alpha mengikuti fade selingan.
    Mengembalikan frame (RGB) yang sama, sudah digambari."""
    teks = (teks or '').strip()
    if not teks or alpha <= 0.02:
        return frame
    from PIL import Image as _Im, ImageDraw as _Dr
    sc = QC_SCALE
    max_w = int(MW - 160 * sc)
    size = int(round(34 * sc))
    lay = _Im.new('RGBA', frame.size, (0, 0, 0, 0)); d = _Dr.Draw(lay)
    while size > int(round(20 * sc)):
        f = map_font(size, True)
        lines = []
        for para in teks.split('\n'):
            cur = ''
            for w in para.split():
                if cur and d.textlength(cur + ' ' + w, font=f) > max_w:
                    lines.append(cur); cur = w
                else:
                    cur = (cur + ' ' + w).strip()
            if cur: lines.append(cur)
        if len(lines) <= 3 and all(d.textlength(x, font=f) <= max_w for x in lines):
            break
        size -= 2
    f = map_font(size, True)
    lh = int(round(size * 1.25)); bh = lh * len(lines) + int(round(20 * sc))
    bw = int(max(d.textlength(x, font=f) for x in lines)) + int(round(48 * sc))
    x0 = (MW - bw) // 2; y1 = MH - int(round(52 * sc)); y0 = y1 - bh
    a = int(round(215 * min(max(alpha, 0.0), 1.0)))
    d.rectangle([x0, y0, x0 + bw, y1], fill=(38, 30, 22, a))
    y = y0 + int(round(10 * sc))
    for ln in lines:
        tw = d.textlength(ln, font=f)
        d.text(((MW - tw) / 2, y), ln, font=f, fill=(252, 242, 222, int(round(255 * min(max(alpha,0.0),1.0)))))
        y += lh
    frame.paste(_Im.alpha_composite(frame.convert('RGBA'), lay).convert('RGB'), (0, 0))
    return frame
QC_SCALE=float(os.environ.get('QC_SCALE','1'))  # mode QC resmi: 0.75 = frame 960x540 contact sheet
W,H,FPS=(int(1920*QC_SCALE),int(1080*QC_SCALE),30) if EP2 else (int(1280*QC_SCALE),int(720*QC_SCALE),30); MW,MH=(W,H) if EP2 else (int(1120*QC_SCALE),int(623*QC_SCALE))   # ep2: map fullscreen lima level, tanpa rail/band v6.5
def smoother(u): u=min(max(u,0),1); return u*u*u*(u*(u*6-15)+10)
def cam_at(i,t):
    """dua fase: pan dulu (0-40% transisi), lalu zoom berjangkar (40-100%)."""
    cur=SHOTS[i]['cam']
    if i==0:
        u=smoother(t/2.4); return (cur[0],cur[1],cur[2]*(1.25-0.25*u))
    prev=SHOTS[i-1]['cam']; lt=t-rows[i]['offset_lokal_dtk']
    if _cut_bersih(SHOTS[i-1], SHOTS[i]): return cur   # war<->micro cut bersih: kamera langsung shot baru
    if lt>=2.4: return cur
    pan=smoother(lt/0.96) if lt<0.96 else 1.0
    zoom=smoother((lt-0.96)/1.44) if lt>0.96 else 0.0
    lon=prev[0]+(cur[0]-prev[0])*pan; lat=prev[1]+(cur[1]-prev[1])*pan
    vw=math.exp(math.log(prev[2])+(math.log(cur[2])-math.log(prev[2]))*zoom)
    return (lon,lat,vw)
def shot_at(t):
    i=0
    for j,r in enumerate(rows):
        if t>=r['offset_lokal_dtk']: i=j
    return i
def to_screen(lon,lat,cam):
    clon,clat,vw=cam; vh=vw*MH/MW/math.cos(math.radians(40))*1.0
    # vw = lebar derajat lon; tinggi derajat lat = vw*(MH/MW)/cos40? px/deg lon=PPD*cos, lat=PPD
    vh=vw*math.cos(math.radians(40))*MH/MW
    x=(lon-(clon-vw/2))/vw*MW; y=((clat+vh/2)-lat)/vh*MH
    return x,y
def map_crop(variant_img,cam):
    clon,clat,vw=cam; vh=vw*math.cos(math.radians(40))*MH/MW
    x0,y0=XY(clon-vw/2,clat+vh/2); x1,y1=XY(clon+vw/2,clat-vh/2)
    # jepit ke kanvas dengan geser
    dx=min(max(0,-x0),max(0,CW-x1)) if x0<0 else -min(0,CW-x1)
    dy=min(max(0,-y0),max(0,CH-y1)) if y0<0 else -min(0,CH-y1)
    box=(x0+dx,y0+dy,x1+dx,y1+dy)
    return variant_img.crop([int(v) for v in box]).resize((MW,MH),Image.BILINEAR),(dx,dy,vw,vh)
def screen_xy(lon,lat,cam,shift):
    dx,dy,vw,vh=shift; clon,clat,_=cam
    x,y=XY(lon,lat); x0,y0=XY(clon-vw/2,clat+vh/2)
    return ((x-(x0+dx))/(vw*PPD*math.cos(math.radians(40)))*MW,
            (y-(y0+dy))/(vh*PPD)*MH)

def _jac(lon,lat,cam,shift,si):
    """screen px <-> view px affine at (lon,lat): returns (p0, v0, Jsv 2x2 screen->view, Jsl 2x2 lonlat->screen) or None"""
    S_=SHOT_SEA.get(si)
    if not S_: return None
    proj=S_[1]; e=0.2
    p0=np.array(screen_xy(lon,lat,cam,shift)); p1=np.array(screen_xy(lon+e,lat,cam,shift))-p0; p2=np.array(screen_xy(lon,lat+e,cam,shift))-p0
    v0=np.array(proj(lon,lat),float); v1=np.array(proj(lon+e,lat),float)-v0; v2=np.array(proj(lon,lat+e),float)-v0
    Psl=np.stack([p1,p2],1)/e; Vsl=np.stack([v1,v2],1)/e
    if abs(np.linalg.det(Psl))<1e-9: return None
    return p0,v0,Vsl@np.linalg.inv(Psl),Psl

def sea_frac(si,cx,cy,rad,jac):
    """share of LAND under a disc (screen px) around (cx,cy); 1.0 when unknown-outside"""
    S_=SHOT_SEA.get(si)
    if not S_ or jac is None: return 0.0
    land=S_[0]; p0,v0,Jsv,_=jac; n=0; bad=0
    for a_ in np.linspace(0,2*math.pi,12,endpoint=False).tolist()+[None]:
        for r_ in ((rad*0.5,rad) if a_ is not None else (0,)):
            qx,qy=(cx,cy) if a_ is None else (cx+r_*math.cos(a_),cy+r_*math.sin(a_))
            vx,vy=v0+Jsv@np.array([qx-p0[0],qy-p0[1]]); ix,iy=int(vx//4),int(vy//4)
            if 0<=ix<land.shape[1] and 0<=iy<land.shape[0]: n+=1; bad+=bool(land[iy,ix])
    return bad/max(1,n)

def draw_route(d,pts,cam,shift,prog,color,dashed=False,width=7):
    """Route arrow: progress by ARC LENGTH (not point count), dash phase anchored to the route start
    (never to time, so dashes cannot blink/march), and a head on every visible stub, scaled down
    when the grown route is still short. Head direction = tangent over the last ~26 px of arc."""
    sp=[screen_xy(lon,lat,cam,shift) for lon,lat in pts]
    if len(sp)<2 or prog<=0: return None
    ext=[sp[0]]+sp+[sp[-1]]; fine=[]
    for i in range(len(ext)-3):
        p0,p1,p2,p3=ext[i:i+4]
        for j in range(32):
            u=j/32; u2,u3=u*u,u*u*u
            fine.append(tuple(0.5*((2*p1[k])+(-p0[k]+p2[k])*u+(2*p0[k]-5*p1[k]+4*p2[k]-p3[k])*u2+(-p0[k]+3*p1[k]-3*p2[k]+p3[k])*u3) for k in (0,1)))
    fine.append(sp[-1])
    cum=[0.0]
    for a,b in zip(fine,fine[1:]): cum.append(cum[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
    total=cum[-1]
    if total<2: return None
    target=total*min(max(prog,0.0),1.0)
    seg=[]; 
    for pt,c in zip(fine,cum):
        if c<=target: seg.append(pt)
        else:
            prev=fine[len(seg)-1] if seg else fine[0]; c0=cum[len(seg)-1] if seg else 0.0
            f=(target-c0)/max(c-c0,1e-9); seg.append((prev[0]+(pt[0]-prev[0])*f,prev[1]+(pt[1]-prev[1])*f)); break
    if len(seg)<2: seg=[fine[0],fine[min(1,len(fine)-1)]]
    # dashes: fixed 14 on / 10 off from the route start, clipped per sub-segment (stable phase)
    acc=0.0
    for (x1,y1),(x2,y2) in zip(seg,seg[1:]):
        ln=math.hypot(x2-x1,y2-y1)
        if ln<=0: continue
        pos=0.0
        while pos<ln:
            phase=(acc+pos)%24.0
            step=min(ln-pos,(14.0-phase) if phase<14 else (24.0-phase))
            if phase<14:
                a=(x1+(x2-x1)*pos/ln,y1+(y2-y1)*pos/ln); b=(x1+(x2-x1)*(pos+step)/ln,y1+(y2-y1)*(pos+step)/ln)
                d.line([a,b],fill=(244,236,216,235),width=7)
                d.line([a,b],fill=color+(255,),width=4)
            pos+=step
        acc+=ln
    # head: always, once >=6 px of route is visible; sits ~20 px before the end on long routes
    # so a pin ring/shield at the destination never hides it, at the tip on short stubs.
    if acc>=6:
        ex,ey=seg[-1]; back_acc=0.0; px,py=seg[0]; hx,hy=ex,ey
        for q in range(len(seg)-1,0,-1):
            back_acc+=math.hypot(seg[q][0]-seg[q-1][0],seg[q][1]-seg[q-1][1]); px,py=seg[q-1]
            if back_acc>=20 and hx==ex and hy==ey: hx,hy=seg[q-1]
            if back_acc>=26: break
        ang=math.atan2(ey-py,ex-px)
        if acc>=46: ex,ey=hx,hy
        hsc=min(1.0,max(0.45,acc/46.0))
        for wd,col,sc in [(width+5,(244,236,216,235),1.18),(width+2,INK+(235,),1.08),(width,color+(255,),1.0)]:
            L=28*sc*hsc; Wd=14*sc*hsc
            tip=(ex+math.cos(ang)*L*0.55,ey+math.sin(ang)*L*0.55)
            lft=(ex+math.cos(ang+2.55)*Wd,ey+math.sin(ang+2.55)*Wd)
            rgt=(ex+math.cos(ang-2.55)*Wd,ey+math.sin(ang-2.55)*Wd)
            back=(ex-math.cos(ang)*L*0.30,ey-math.sin(ang)*L*0.30)
            d.polygon([tip,lft,back,rgt],fill=col)
    return seg[-1]

RAIL=CFG.get('rail') or {'title': '', 'subtitle': '', 'names': []}   # ep2 tanpa rail v6.5 (frame fullscreen lima level)
_auto_rel=[ (sh.get('caption') or (sh['pins'][0][0].title() if sh.get('pins') else rows[i]['tahun_layar'])) for i,sh in enumerate(SHOTS)]
REL_NAMES=(list(RAIL['names'])+_auto_rel[len(RAIL['names']):]) if RAIL.get('names') else _auto_rel   # configured rail names cover the first N shots; the rest fall back to caption/pin/year (no IndexError)
import re as _re_r
_yr_=lambda t:[int(x_) for x_ in _re_r.findall(r'\d{4}',str(t))]
_dated=[_yr_(r_['tahun_layar']) for r_ in rows if _yr_(r_['tahun_layar'])]
_fy_,_ly_=_dated[0],_dated[-1]   # first/last DATED shot: B13 ends on 'TODAY', which used to skip the override and leave config '1198-1203 / THE CRUSADE' on a Ghurid/Khwarezm block (G7)
if _fy_ and _ly_:   # rail header = the block's own year span (never a fixed '1198-1203' for the whole video: Skipper 2026-12-18); subtitle = BABAK name (data/babak-rail.json)
    RAIL=dict(RAIL); RAIL['title']=('%d\u2013%d'%(_fy_[0],_ly_[-1])) if _fy_[0]!=_ly_[-1] else str(_fy_[0])
    try:
        _bn_=int(CFG.get('block',{}).get('number',0))
        for _bb_ in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'data','babak-rail.json'),encoding='utf-8'))['babak']:
            if _bb_['blok'][0]<=_bn_<=_bb_['blok'][1]: RAIL['subtitle']=_bb_['subtitle']
    except Exception: pass
def wrap_rail(d,text,f,maxw,maxlines=2):
    """word-wrap rail text into at most maxlines lines of width maxw; the last line gets an ellipsis only if text is still left over (never a hard character cut)"""
    words=str(text).split(); lines=[]; cur=''
    for w_ in words:
        t_=(cur+' '+w_).strip()
        if d.textlength(t_,font=f)<=maxw or not cur: cur=t_
        else: lines.append(cur); cur=w_
    if cur: lines.append(cur)
    if len(lines)>maxlines:
        keep=lines[:maxlines]; last=' '.join(lines[maxlines-1:])
        while last and d.textlength(last+'\u2026',font=f)>maxw: last=last[:-1]
        keep[-1]=last.rstrip()+'\u2026'; lines=keep
    out=[]
    for ln in lines:   # a single over-long word: shrink by ellipsis
        while len(ln)>1 and d.textlength(ln,font=f)>maxw: ln=ln[:-2].rstrip()+'\u2026'
        out.append(ln)
    return out
stills={}; PANEL_CACHE={}; WAR_ANIM={}; MISSING_STILLS=[]   # panel/fullscreen still registered in data but no file resolved: gate FAIL (2026-12-19, empty cream panels on the contact sheet)
for i,r in enumerate(rows):
    if SHOTS[i].get('panel')=='still' and SHOTS[i].get('fullscreen_still') and os.path.exists(f"{BASE}/{SHOTS[i]['fullscreen_still']}"):   # selingan still chosen by Skipper (replaces the shot's own still); path relative to the asset root
        stills[i]=Image.open(f"{BASE}/{SHOTS[i]['fullscreen_still']}").convert('RGB'); continue
    if SHOTS[i].get('panel')=='still':   # always try still/<kode>.* + still-blokNN/<kode>.* even without a plan entry (B5-12 etc. were registered panel=still with no plan file and never loaded)
        import glob as _g
        _src=SHOTS[i].get('still_from') or r['kode']   # still_from: shot has no still of its own, it re-uses (a crop of) another shot's still, e.g. B20-20 = detail of the Magna Carta still B20-19
        _hit=sorted(_g.glob(f"{BASE}/{IN.get('still_dir','still')}/{_src}.*")) or sorted(_g.glob(f"{BASE}/still-blok*/{_src}.*")) or sorted(_g.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)),'still-blok*',_src+'.*'))) or ([f"{BASE}/{r['still']['file']}"] if r['still'].get('file') else [])   # repo still-blokNN/ counts: asset-root still/ sync lag must not empty a panel (11 shots, 2026-12-19)
        _hit=[_h for _h in _hit if os.path.exists(_h)]
        if not _hit:
            MISSING_STILLS.append((r['kode'],f"still file not found (still_from={_src}, plan={r['still'].get('file')})")); continue
        stills[i]=Image.open(_hit[0]).convert('RGB')
        _cr=SHOTS[i].get('still_crop')   # [x0,y0,x1,y1] as fractions of the source still (detail crop)
        if _cr:
            _w,_h=stills[i].size; stills[i]=stills[i].crop((int(_cr[0]*_w),int(_cr[1]*_h),int(_cr[2]*_w),int(_cr[3]*_h)))
for i,r in enumerate(rows):   # registered still, nothing resolved: never draw an empty box, gate fails instead
    if i in stills: continue
    if SHOTS[i].get('panel')=='still' and not any(k==r['kode'] for k,_ in MISSING_STILLS):
        MISSING_STILLS.append((r['kode'],'panel=still but no still file (no fullscreen_still, no plan file, no still_from)'))
    elif float(SHOTS[i].get('fullscreen_dur') or 0) and not any(k==r['kode'] for k,_ in MISSING_STILLS):
        MISSING_STILLS.append((r['kode'],'fullscreen selingan but no still file'))
if MISSING_STILLS: print('MISSING STILLS',MISSING_STILLS,flush=True)

BORDER_PAPER=(110,92,72); PAPER_FILL=(246,239,222)
def torn_rect(frame,x,y,w,h,fill=PAPER_FILL,width=2):  # border kertas satu gaya 2px sudut~6
    """Border kertas sobek satu gaya: warna/ketebalan/amplitudo sama di semua elemen."""
    ov=Image.new('RGBA',frame.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
    pts=[]; step=14
    import random as _r; rng=_r.Random(1204)
    for xx in range(x,x+w,step): pts.append((xx,y+rng.uniform(-2,2)))
    for yy in range(y,y+h,step): pts.append((x+w+rng.uniform(-2,2),yy))
    for xx in range(x+w,x,-step): pts.append((xx,y+h+rng.uniform(-2,2)))
    for yy in range(y+h,y,-step): pts.append((x+rng.uniform(-2,2),yy))
    d.polygon([(px+3,py+4) for px,py in pts],fill=(60,45,30,90))  # bayangan kertas sobek, TANPA garis border (Skipper 2026-12-15)
    if fill: d.polygon(pts,fill=fill+(245,))
    frame.paste(Image.alpha_composite(frame.convert('RGBA'),ov).convert('RGB'),(0,0))
    return ImageDraw.Draw(frame,'RGBA')
def paste_fade(frame,img,x,y,alpha,scale=1.0):
    if alpha<=0: return
    im=img.convert('RGBA')
    if abs(scale-1)>0.01:
        im=im.resize((max(1,int(im.width*scale)),max(1,int(im.height*scale))),Image.LANCZOS)
        x-= (im.width-img.width)//2; y-=(im.height-img.height)//2
    if alpha<1:
        a=im.getchannel('A').point(lambda v:int(v*alpha)); im.putalpha(a)
    frame.paste(im,(int(x),int(y)),im)
def ease_in(lt,delay=0.0,dur=0.6):
    return smoother(min(max((lt-delay)/dur,0),1))   # alpha(delay)=0 exactly, alpha(delay+dur)=1
FADE_PANEL=0.10   # panel still + fact card (review sheet v3 N1, 2026-12-19): 0.3 s left a 30-60% ghost on sampled frames (B19-08/B15-19 lt=still_in+0.10, B20-10/B6-09 card lt~0.2); 0.10 s = 3 frames, still a fade, rarely caught half-done. Selingan fullscreen keeps its locked 0.3 s.
FADE_TAG=0.07     # pin tag + shield + fleet badge: alpha 0 at lt=0, full by 0.07 s, and NO fade-out at VO end -- the shot runs on to the next offset/tail, so fading out at dur-0.15 left bare maps (B8-22 t3:30, B20-23 t4:48) and half-gone tags (B9-04, B7-19 CHATEAU GAILLARD). The cut is the exit.
CARD_KINDS=('noships','contract','arrived','debt')   # hand-drawn fact cards; every other card value is a text card (2026-12-19: unknown kinds drew an EMPTY cream panel on ~40 contact-sheet frames)
CARD_XY={}
def card_xy(si):
    """Fact-card corner that covers no event subject (pins/tags/shields/routes):
    the fixed left-top card hid shield Uthman B13-07 and tag CONSTANTINOPLE
    B6-10/15 (review v2 G3B). Original corner wins when it is free."""
    if si in CARD_XY: return CARD_XY[si]
    s_=SHOTS[si]; w=470
    if s_.get('card') in CARD_KINDS: h=300
    else:
        _d=ImageDraw.Draw(Image.new('RGBA',(10,10))); _head,_sub=_vg_card_lines(s_.get('card',''),s_.get('caption',''))
        h=44+38*len(wrap_rail(_d,_head,font(27,True),w-52,4))+(10+28*len(wrap_rail(_d,_sub,font(19),w-52,3)) if _sub else 0)
    boxes=event_boxes(si)+baked_boxes(si)+[(8,6,215,60)]+([tuple(COMPASS['box'])] if FIX.get('compass') else [])
    cands=[(28,118),(MW-w-24,118),(28,MH-h-18),(MW-w-24,MH-h-18)]
    for x,y in cands:
        if _ov((x-10,y-10,x+w+10,y+h+10),boxes)==0: CARD_XY[si]=(x,y); return x,y
    CARD_XY[si]=min(cands,key=lambda c:_ov((c[0]-10,c[1]-10,c[0]+w+10,c[1]+h+10),boxes)); return CARD_XY[si]
def draw_card(frame,kind,prog,caption='',xy=(28,118)):
    d=ImageDraw.Draw(frame,'RGBA')
    x,y=xy; w,h=470,300
    tx=x+26; ty=y+22
    def T(s,sz,bold=False,col=INK,dy=34):
        nonlocal ty; d.text((tx,ty),s,font=font(sz,bold),fill=col+(255,)); ty+=dy
    if kind not in CARD_KINDS:   # text card: wrapped headline + optional subline, never an empty box; height fits the text (a one-line card must not cover half the map)
        head,sub=_vg_card_lines(kind,caption)
        _hl=wrap_rail(d,head,font(27,True),w-52,4); _sl=wrap_rail(d,sub,font(19),w-52,3) if sub else []
        _h=44+38*len(_hl)+(10+28*len(_sl) if _sl else 0)
        d=torn_rect(frame,x,y,w,_h); ty=y+22
        for ln in _hl: T(ln,27,True,INK,38)
        if _sl:
            ty+=10
            for ln in _sl: T(ln,19,False,INK,28)
        return
    d=torn_rect(frame,x,y,w,h); ty=y+22
    if kind=='noships':
        T('The crusade, 1200–1201',20,True); T('Ships:  none',30,True,(150,20,40),44); T('Money to hire them:  none',24,False,INK,40)
        T('An army with a target —',19); T('and no way to reach it.',19)
    elif kind=='contract':
        T('The Venice contract, 1201',20,True)
        T('33,500 men',32,True,VE,46); T('4,500 horses',32,True,VE,46)
        T('Price: 85,000 silver marks',25,True,INK,40); T('Fixed — however many came.',19)
    elif kind=='arrived':
        T('Venice, summer 1202',20,True)
        T('Promised: 33,500',21,False,INK,34)
        d.rectangle([tx,ty,tx+400,ty+26],fill=(200,190,170,255))
        d.rectangle([tx,ty,tx+400*prog,ty+26],fill=(150,145,135,255)); ty+=40
        T('Arrived: 12,000',26,True,(150,20,40),40)
        d.rectangle([tx,ty,tx+400*12000/33500*prog,ty+26],fill=VE+(255,)); ty+=44
        T('The ships were ready. The men were not there.',17)
    elif kind=='debt':
        T('85,000 silver marks',24,True)
        d.rectangle([tx,ty+6,tx+400,ty+40],outline=INK+(255,),width=2)
        d.rectangle([tx,ty+6,tx+400*0.52*prog,ty+40],fill=(90,140,90,255))
        d.rectangle([tx+400*0.52*prog,ty+6,tx+400*prog,ty+40],fill=(150,20,40,255)); ty+=58
        T('Paid: little more than half',20,False,(60,110,60),34)
        T('The rest: DEBT',26,True,(150,20,40),40)


# ===== v3: REGION MAP TERKUNCI basis-v5 per shot (vonis Skipper) =====
# Bukan basis dunia dizoom: pipeline render_region_basis_v5_20261214 /
# render_peta_regional_uji90 (wash cat-air persis v5, relief RUG, paper_grade),
# densitas region event .38 / latar .16 / vasal .08, semua area berwarna,
# arsir vasal/sengketa, label wilayah, kota penting. Dunia hanya shot penutup.
sys.path.insert(0,f'{BASE}/peta/regional')
import render_peta_regional_uji90 as R
from scipy import ndimage as _ndi
R.W,R.H=int(1680*QC_SCALE),int(945*QC_SCALE)
SHORT=dict(ST.get('short') or {})   # None = no label (polity not labelled on the map)
def short_name(n):
    if n in SHORT: return SHORT[n]
    for pre in ("Giudicato of ","Kingdom of ","County of ","Duchy of ","Empire of ","Sultanate of ","Republic of ","Principality of "):
        if n.startswith(pre): n=n[len(pre):]
    return n.upper()
# Cliopatria snapshot per shot year (config block.snapshot_year pins one year for every shot, e.g. 1200 for Block 1)
def _load_cliopatria(path):
    # Lane E OOM 2026-12-23: file ep2 170MB -> json.load utuh menahan +-1GB
    # (11.504 fitur) padahal blok hanya memakai tahun shot-nya (+-near tol).
    # Parse fitur satu-satu (raw_decode), simpan hanya POLITY yang rentang
    # tahunnya menyentuh jendela blok; properti dipangkas ke yang dipakai
    # clio_for/clio_dicts_for. Hasil seleksi per tahun identik: kedua fungsi
    # itu sendiri menyaring FromYear<=tahun<=ToYear (near: +-tol).
    _tol = CFG.get('style', {}).get('near_year_tol', 5)
    _yrs = [int(_m) for _r in rows for _m in re.findall(r'\d{4}', _r.get('tahun_layar') or '')]
    if CFG['block'].get('snapshot_year'): _yrs.append(int(CFG['block']['snapshot_year']))
    _yrs += [int(float(_s['year_dec'])) for _s in SHOTS if _s.get('year_dec')]
    _y0, _y1 = (min(_yrs) - _tol - 1, max(_yrs) + _tol + 1) if _yrs else (None, None)
    _txt = open(path, encoding='utf8').read()
    _dec = json.JSONDecoder(); _out = []
    try:
        _i = _txt.index('[', _txt.index('"features"')) + 1
        while True:
            while _i < len(_txt) and _txt[_i] in ' \t\r\n,': _i += 1
            if _i >= len(_txt) or _txt[_i] == ']': break
            _ft, _i = _dec.raw_decode(_txt, _i)
            _p = _ft['properties']
            if _p.get('Type') != 'POLITY' or _p['Name'].startswith('('): continue
            if _y0 is not None and not (_p['FromYear'] <= _y1 and _p['ToYear'] >= _y0): continue
            _out.append(({k: _p.get(k) for k in ('Name', 'Type', 'FromYear', 'ToYear', 'MemberOf')}, _ft['geometry']))
    except Exception:
        _out = [(_ft['properties'], _ft['geometry']) for _ft in json.loads(_txt)['features']
                if _ft['properties'].get('Type') == 'POLITY' and not _ft['properties']['Name'].startswith('(')]
    print('cliopatria dimuat', len(_out), 'fitur jendela', (_y0, _y1), flush=True)
    return _out
_CLIO_RAW = _load_cliopatria(f"{BASE}/{IN['cliopatria']}")
_CLIO_CACHE = {}; _CLIO_GEO = {}
def clio_for(year):
    if year in _CLIO_CACHE: return _CLIO_CACHE[year]
    out = []
    for _p, _g in _CLIO_RAW:
        if not (_p['FromYear'] <= year <= _p['ToYear']): continue
        if SHORT.get(_p['Name'], 'x') is None: continue
        key = id(_g)
        if key not in _CLIO_GEO:
            _polys = _g['coordinates'] if _g['type'] == 'MultiPolygon' else [_g['coordinates']]
            _polys = [[np.asarray(r, float) for r in poly] for poly in _polys]; _pts = np.vstack([poly[0] for poly in _polys])
            _CLIO_GEO[key] = (_polys, (_pts[:, 0].min(), _pts[:, 1].min(), _pts[:, 0].max(), _pts[:, 1].max()))
        out.append((_p['Name'],) + _CLIO_GEO[key])
    _CLIO_CACHE[year] = out
    while len(_CLIO_CACHE) > 2: _CLIO_CACHE.pop(next(iter(_CLIO_CACHE)))   # Lane E: cache per tahun terbatas, shot berurutan tahun
    if len(_CLIO_GEO) > 512: _CLIO_GEO.clear()
    print('cliopatria', year, 'polity', len(out), flush=True); return out
def _yd_in(yd,lo,hi):
    """decimal-year window test (P0 2026-12-18, Skipper: desimal tahun): integer bounds stay inclusive whole years (to=1205 includes all of 1205), float bounds are exact (1204.35 = 9 May 1204)"""
    return (yd>=lo) and (yd<=hi if isinstance(hi,float) else int(yd)<=hi)
def clio_dicts_for(year,yd=None):
    yd=year+0.5 if yd is None else yd
    if (year,round(yd,3)) in _CLIO_DICTS: return _CLIO_DICTS[(year,round(yd,3))]
    from shapely.geometry import shape as _shape
    out=[]
    _tol=CFG.get('style',{}).get('near_year_tol',5); _have={_p['Name'] for _p,_g in _CLIO_RAW if _p['FromYear']<=year<=_p['ToYear']}
    _near=_NEAR_ONLY.setdefault(year,set())   # polities drawn ONLY through the +-tol rule (not in force in `year`): their label is suppressed (style.near_year_tol_label, default 0)
    for _p,_g in _CLIO_RAW:
        if SHORT.get(_p['Name'],'x') is None: continue
        _ex=_p['FromYear']<=year<=_p['ToYear']
        if not _ex and not (_p['Name'] not in _have and not _p['Name'].startswith('(') and _p['FromYear']-_tol<=year<=_p['ToYear']+_tol): continue
        if not _ex and yd<_NYNB.get(_p['Name'],-9999): continue   # successor states of the 1204 conquest etc.: the +-tol rule never draws them before their founding year (data/near-year-not-before.json)
        if not _ex: _near.add(_p['Name'])   # rule 25.17: a realm that starts/ends within +-tol years of the snapshot is still drawn (HRE starts 1202 in Cliopatria)
        out.append(dict(name=_p['Name'],member=(_p.get('MemberOf') or ''),geom=_shape(_g)))
    for _o in POLITY_OVERRIDE:   # swappable corrections on top of Cliopatria (duchy outlines etc.): {name, op: replace|union|subtract|intersect, geometry: GeoJSON geometry | file, member, from, to}
        if not _yd_in(yd,_o.get('from',-9999),_o.get('to',9999)): continue
        _og=_shape(_o['geometry'] if 'geometry' in _o else json.load(open(next(q for q in (os.path.join(BASE,_o['file']),os.path.join(os.path.dirname(os.path.abspath(__file__)),_o['file'])) if os.path.exists(q)),encoding='utf8')))
        _hit=[d_ for d_ in out if d_['name']==_o['name']]
        if _o['op']=='replace' or (not _hit and _o['op']!='intersect'):
            if _hit: _hit[0].update(geom=_og)
            else: out.append(dict(name=_o['name'],member=_o.get('member',''),geom=_og))
        elif not _hit: continue
        elif _o['op']=='union': _hit[0]['geom']=_hit[0]['geom'].union(_og)
        elif _o['op']=='subtract': _hit[0]['geom']=_hit[0]['geom'].difference(_og)
        elif _o['op']=='intersect': _hit[0]['geom']=_hit[0]['geom'].intersection(_og)
    if os.environ.get('CLIO_DEBUG'): print('CLIO_DEBUG',year,round(yd,2),[(d_['name'],round(d_['geom'].area,1),[round(x) for x in d_['geom'].bounds]) for d_ in out if d_['geom'].bounds[0]<130 and d_['geom'].bounds[2]>85 and d_['geom'].bounds[1]<56 and d_['geom'].bounds[3]>38],flush=True)
    _CLIO_DICTS[(year,round(yd,3))]=out
    while len(_CLIO_DICTS) > 2: _CLIO_DICTS.pop(next(iter(_CLIO_DICTS)))   # Lane E: shapely geom per tahun tidak menumpuk antar shot
    return out
_CLIO_DICTS={}
_NEAR_ONLY={}
_DENY_LBL={}; _DENY_BOX={}; _DENY_ENTRIES=[]; RENDERED_LABELS={}   # si -> labels actually drawn on the finished map (post-render deny gate); None = old cache, unproven
_dlp=os.path.join(os.path.dirname(os.path.abspath(__file__)),'data','label-deny-list.json')
if os.path.exists(_dlp):
    _DENY_ENTRIES=json.load(open(_dlp,encoding='utf-8')).get('entries',[])
    for _e in _DENY_ENTRIES:
        if _e.get('kind')=='polity' and _e.get('status')=='terverifikasi': _DENY_LBL[_e['match']]=(_e.get('not_before',-9999),_e.get('not_after',9999))
        if _e.get('kind')=='polity' and _e.get('label_box') and _e.get('status') in ('terverifikasi','kode-geometri'): _DENY_BOX[_e['match']]=tuple(_e['label_box'])   # label only inside this lon/lat box (wrong-owner label, e.g. ZENGID drawn in Armenia/Azerbaijan); wash untouched
_NYNB=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'data','near-year-not-before.json'),encoding='utf-8')) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)),'data','near-year-not-before.json')) else {}
POLITY_OVERRIDE=list(CFG.get('style',{}).get('polity_override',[]))
_pof=CFG.get('style',{}).get('polity_override_file')
if _pof: POLITY_OVERRIDE+=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),_pof),encoding='utf8'))
_NOLBL={_o_['name'] for _o_ in POLITY_OVERRIDE if _o_.get('nolabel')}   # override polities that are washes only (tribes): their pin tag already names them
_MON={'jan':1,'feb':2,'mar':3,'apr':4,'may':5,'jun':6,'jul':7,'aug':8,'sep':9,'oct':10,'nov':11,'dec':12}
_SEAS={'spring':4.0,'summer':7.0,'autumn':10.0,'fall':10.0,'winter':1.5}
def shot_year_dec(si):
    """decimal year of a shot from its rail text ('Aug 1203', 'spring 1205'); no month -> mid-year. Only when it agrees with shot_year(si) (a pinned snapshot keeps mid-year)."""
    import re as _r
    if SHOTS[si].get('year_dec'): return float(SHOTS[si]['year_dec'])   # explicit month-level date in the shot data wins (e.g. B10-05 1204.2 = Mar 1204)
    _y=shot_year(si); _t=(rows[si].get('teks_rel_panel') or '')+' '+(rows[si].get('tahun_layar') or '')
    _m=_r.search(r'\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|spring|summer|autumn|fall|winter)[a-z]*\.?\s+(\d{4})',_t,_r.I)
    if _m and int(_m.group(2))==_y and not CFG['block'].get('snapshot_year'):
        _k=_m.group(1).lower(); _mo=_MON.get(_k) or _SEAS.get(_k)
        return _y+(_mo-0.5)/12.0
    return _y+0.5
def shot_year(si):
    import re as _re
    if SHOTS[si].get('year_dec'): return int(float(SHOTS[si]['year_dec']))   # explicit month-level date beats the block's pinned snapshot_year (B14: pinned 1206 made the Mongol Empire swallow the tribes in 1204)
    if CFG['block'].get('snapshot_year'): return CFG['block']['snapshot_year']
    for j in range(si, -1, -1):   # tahun_layar without a 4-digit year ('TODAY', '12th c.'): use the nearest earlier shot's year, else the next dated shot, else 1200
        m_ = _re.search(r'\d{4}', rows[j]['tahun_layar'])
        if m_: return int(m_.group(0))
    for j in range(si + 1, len(rows)):
        m_ = _re.search(r'\d{4}', rows[j]['tahun_layar'])
        if m_: return int(m_.group(0))
    return 1200
PALETTE=[tuple(c) for c in ST.get('hash_palette') or [(150, 130, 100)]]
def polity_col(name):
    if name in SPEC: return SPEC[name]
    if name=='Holy Roman Empire': return (176,138,72)
    h=int(hashlib.md5(name.encode()).hexdigest()[:6],16); return PALETTE[h%len(PALETTE)]
VASAL=set(ST.get('vasal') or [])
VASAL_TUAN={k:tuple(v) for k,v in (ST.get('vasal_tuan') or {}).items()}  # same colour as the lord, low opacity, not hatched
CITIES=[tuple(c) for c in ST.get('cities') or []]
def fast_land(fr,bbox):
    im=Image.new('L',(R.W,R.H),0); d=ImageDraw.Draw(im)
    for ring in R.LAND_RINGS:
        if ring[:,0].max()<bbox[0] or ring[:,0].min()>bbox[2] or ring[:,1].max()<bbox[1] or ring[:,1].min()>bbox[3]: continue
        pts=fr.proj(ring[:,0],ring[:,1])
        if len(pts)>=3: d.polygon(pts.ravel().tolist(),fill=255)
    return np.asarray(im)>0
def fast_mask(fr,polys):
    im=Image.new('L',(R.W,R.H),0); d=ImageDraw.Draw(im)
    for poly in polys:
        pts=fr.proj(poly[0][:,0],poly[0][:,1])
        if len(pts)>=3: d.polygon(pts.ravel().tolist(),fill=255)
        for hole in poly[1:]:
            hp=fr.proj(hole[:,0],hole[:,1])
            if len(hp)>=3: d.polygon(hp.ravel().tolist(),fill=0)
    return np.asarray(im)>0
TERR=bool(FIX.get('terrarium')) and not args.legacy_compat
TERR_WASH={**dict(active=0.55,inactive=0.20),**CFG.get('style',{}).get('terrarium_wash',{})}; TERR_GAIN={**dict(region=0.34,tactical=0.30,war=0.30,micro=0.30),**CFG.get('style',{}).get('terrarium_gain',{})}
if TERR:
    sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import mapstyle.terrarium as TM
    TW,TH=int(R.W*(1+2*CFG.get('panel',{}).get('pan_margin',0.2))),int(R.H*(1+2*CFG.get('panel',{}).get('pan_margin',0.2)))
    V17=CFG.get('style',{}).get('terrarium_style','v17')=='v17'; KS=(MW*2)/R.W if V17 else 1.0   # v17 drawer renders at the mockup's 2x supersample; engine works at R.W (1.5x)
    TM.setup(int(TW*KS),int(TH*KS),os.path.join(args.cache or BASE,'terrarium'),os.path.join(os.path.dirname(os.path.abspath(__file__)),'mapstyle','fonts') if V17 else f'{BASE}/peta/fonts',2 if V17 else 1)
if TERR:   # narrow straits the DEM closes. config style.carve_straits = list of preset names from mapstyle/straits.json (or inline {pts [lon,lat], width_km})
    _SP=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'mapstyle','straits.json'),encoding='utf8'))
    TM.E.CARVE_DEFAULT[:]=[(c['pts'],c['width_km']) for c in (_SP[x] if isinstance(x,str) else x for x in CFG.get('style',{}).get('carve_straits',[]))]
SYM_LOG={}; SHIELD_BLANK={}; REGION_WASH_BAD={}; EDGE_AA=[None]; LABEL_LOG={}; PIN_LOG={}
if not TERR: V17=False
CHARGES={**dict(france='lis',angevin='lions',england='lions',papal='cross',venice='cross',byzantine='bars',jerusalem='cross'),**CFG.get('style',{}).get('shield',{}).get('charge_by_polity',{})}
VSYM={**dict(enabled=True,names=['VENICE'],width_px=44),**CFG.get('style',{}).get('venice_symbol',{})}   # Venice fleet symbol = variant H (nave latina), Ridho 2026-12-18; set style.venice_symbol.enabled=false to get the old 3 brown cogs back
if VSYM['enabled']:
    sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import mapstyle.venice_symbol as VS
TERR_STYLE=CFG.get('style',{}).get('terrarium_style','v17')   # v17 = locked mockup (Ridho 2026-12-16); v3 = Blok 1 v3 compositing on Terrarium land/relief
TERR_SEEDS=[(18,34),(34,43),(-9,40),(34,27),(37,46),(5,38),(25,35),(-12,45),(0,60)]
def terr_relief(v,land):
    """signed shading S (-2.5..2.5) and ruggedness RUG (0..1) from the Terrarium DEM, same ranges as R.relief (SR_50M)"""
    import cv2 as _cv
    es=_cv.GaussianBlur(v.elev.astype(np.float32),(0,0),1.4)
    # fixed gain (2026-12-18): relief contrast must not be renormalised from this frame's
    # gradient percentile/std, or the same terrain changes texture between shots at one zoom.
    hs=TM.E.hillshade(es/220.0,1.0,1.0,0.01); dv=hs-0.5
    _g={'region':0.22,'tactical':0.18,'war':0.14,'micro':0.14}.get(globals().get('_LVL','region'),0.22)  # gain tetap per level
    S_=np.clip(dv/_g,-2.5,2.5).astype(np.float32)
    RUG=np.clip((R.fblur(np.abs(S_),4*R.K)-0.4)/1.0,0,1).astype(np.float32)
    return S_,RUG
STILL_EMPTY={}; SHOT_WASHCOL={}; LANDSCAPE_LOG={}; TERRAIN_LOG={}; SEA_LOG={}; SHOT_SEA={}; SYM_POS={}; PERF_LOG={}; _PERF_BASE_CACHE=[None]   # gate logs: terrain layer px in tag/pin zones, deep sea read as land (per shot index); PERF_LOG = perf_layers base cache hit/miss + wash sea px
FRAMES=[]; variants=[]; gate_region=[]; variants_nl=[]   # variants_nl: same map WITHOUT baked names (names fade under the still)
import hashlib as _hl
PAN_P = CFG.get('panel', {}).get('pan_margin', 0.2)
def _cache_extra():   # engine.py (land mask / sea fix), terrain layer module + its block data + on/off flag now invalidate cached shots (2026-12-18: engine fixes used to reuse stale renders)
    _d=os.path.dirname(os.path.abspath(__file__)); from mapstyle import visual_gate as _VG; b_=_VG.cache_source_bytes(open(os.path.abspath(__file__),'rb').read())+b''.join(open(os.path.join(_d,'mapstyle',_m),'rb').read() for _m in ('visual_gate.py','engine.py','info.py','kit.py','partition.py','sym16.py','terrarium.py','river_route.py','label_hierarki.py','war_anim.py','inset_keymap.py'))+open(os.path.join(_d,'landscape.py'),'rb').read()+b'WARMICRO1'+json.dumps(CFG.get('style',{}).get('war_micro_terkunci'),sort_keys=True,default=str).encode()   # audit 2026-12-22: terrarium/landscape/river_route/label_hierarki/visual_gate + renderer micro (war_anim/inset) + config war_micro_terkunci selalu masuk hash, bukan hanya bila flag gaya menyala   # only the map-building slice of block_engine.py (before CUR={) + map-building modules: panel/gate/transition edits must not hangus semua cache, label/wash module edits must (2026-12-19)
    if CFG.get('style',{}).get('terrain_layer'):
        b_+=b'TL1'+open(os.path.join(_d,'mapstyle','terrain_layer.py'),'rb').read()
        _g=os.path.join(_d,'..','data-medan-war','blok%02d.geojson'%BLK)
        if os.path.exists(_g): b_+=open(_g,'rb').read()
    if CFG.get('style',{}).get('landscape'):   # landscape layer: module + flag + options invalidate only blocks that turn it on
        b_+=b'LS1'+open(os.path.join(_d,'landscape.py'),'rb').read()+open(os.path.join(_d,'landscape_sketch.py'),'rb').read()+json.dumps(CFG['style']['landscape'],sort_keys=True,default=str).encode()
        if isinstance(CFG['style']['landscape'],dict) and CFG['style']['landscape'].get('sungai_route'):   # river route utuh-km ep2+ semua wilayah region (Skipper 19:51): modul seleksi sungai masuk hash
            b_+=b'RIVER1'+open(os.path.join(_d,'mapstyle','river_route.py'),'rb').read()
        if isinstance(CFG['style']['landscape'],dict) and CFG['style']['landscape'].get('sprite_stamp'):   # perf.py menentukan piksel stamp: edit perf.py membatalkan cache shot ber-stamp (review Sonnet 2026-12-21)
            b_+=b'PERF1'+open(os.path.join(_d,'mapstyle','perf.py'),'rb').read()
    if CFG.get('style',{}).get('perf_layers'):   # perf tahap 1-3 opt-in (Skipper 2026-12-21): flag + perf.py masuk hash, cache shot lama tidak dipakai untuk jalur baru
        b_+=b'PERFL1'+open(os.path.join(_d,'mapstyle','perf.py'),'rb').read()+json.dumps(CFG['style']['perf_layers'],sort_keys=True,default=str).encode()
    if CFG.get('style',{}).get('pasukan'):   # ikon pasukan banner ep2+ terkunci (Skipper 2026-12-21 17:47 "Aki suka no 3"): glyph + konfigurasi masuk hash, cache ep1 tidak dipakai
        b_+=b'BANNER1'+open(os.path.join(_d,'mapstyle','symbols.py'),'rb').read()+open(os.path.join(_d,'mapstyle','war_anim.py'),'rb').read()+json.dumps(CFG['style']['pasukan'],sort_keys=True,default=str).encode()
    if CFG.get('style',{}).get('border_gradasi'):   # border gradasi ep2+ terkunci (Skipper 2026-12-21 "Oke kunci"): konfigurasi gaya masuk hash, cache ep1 tidak dipakai
        b_+=b'GRADASI1'+json.dumps(CFG['style']['border_gradasi'],sort_keys=True,default=str).encode()
    if CFG.get('style',{}).get('label_hierarki'):   # hierarki label ep2+ terkunci (Skipper 2026-12-21 18:04-18:11): modul + konfigurasi masuk hash, cache ep1 tidak dipakai
        b_+=b'LABELH1'+open(os.path.join(_d,'mapstyle','label_hierarki.py'),'rb').read()+open(os.path.join(_d,'mapstyle','river_route.py'),'rb').read()+json.dumps(CFG['style']['label_hierarki'],sort_keys=True,default=str).encode()
    if CFG.get('style',{}).get('base_feel'):   # base feel L2 ep2+ (koreksi Skipper 2026-12-21 18:22): konfigurasi masuk hash, cache base berwarna lama tidak dipakai
        b_+=b'FEEL1'+json.dumps(CFG['style']['base_feel'],sort_keys=True,default=str).encode()
    if CFG.get('style',{}).get('sea_region_terkunci'):   # sea wash masking selection land mask (Skipper 23:56): konfigurasi masuk hash, cache sea krem/fill paksa lama tidak dipakai
        b_+=b'SEAWASHMASK1'+json.dumps(CFG['style']['sea_region_terkunci'],sort_keys=True,default=str).encode()
    if CFG.get('style',{}).get('kota_tambah'):   # kota tambahan region nomor 2 TERKUNCI 19:42: modul + data resmi + konfigurasi masuk hash
        b_+=b'KOTA2'+open(os.path.join(_d,'mapstyle','kota_region.py'),'rb').read()+open(os.path.join(_d,'data','kota-kecil-region.json'),'rb').read()+json.dumps(CFG['style']['kota_tambah'],sort_keys=True,default=str).encode()
    if CFG.get('style',{}).get('tactical_dari_region'):   # tactical = region map zoom lebih dekat (Skipper 20:02): konfigurasi masuk hash
        b_+=b'TACTREG1'+json.dumps(CFG['style']['tactical_dari_region'],sort_keys=True,default=str).encode()
    if CFG.get('style',{}).get('label_event_kota'):   # event kota penting nomor 3 TERKUNCI 20:20: konfigurasi masuk hash, cache label dobel lama tidak dipakai
        b_+=b'EVENTKOTA3'+json.dumps(CFG['style']['label_event_kota'],sort_keys=True,default=str).encode()
    if CFG.get('style',{}).get('region_tactical_terkunci'):   # region 2000 + tactical 1000 TERKUNCI 22:13: konfigurasi masuk hash
        b_+=b'REGTACT2000'+json.dumps(CFG['style']['region_tactical_terkunci'],sort_keys=True,default=str).encode()
    if EP2:   # ep2_frame/micro_dot + config furniture/regrading masuk hash: edit furniture tidak memakai cache lama
        b_+=b'EP2FRAME1'+b''.join(open(os.path.join(_d,'mapstyle',_m),'rb').read() for _m in ('ep2_frame.py','micro_dot.py','movement.py','rigging.py','frame_furniture.py','subtitle_plakat.py'))+json.dumps({k:CFG.get('style',{}).get(k) for k in ('frame_furniture_terkunci','regrading_war_micro_terkunci','war_micro_terkunci','subtitle_terkunci','judul_atas_region_terkunci')},sort_keys=True,default=str).encode()
    return b_
def _cache_key(si):   # palette/short/deny-box in key: config colour/label edits must invalidate cached maps (G4/G7)
    src = open(os.path.join(BASE, IN['regional_module'] if IN.get('regional_module') else 'peta/regional/render_peta_regional_uji90.py'), 'rb').read() if True else b''
    return _hl.md5(json.dumps([SHOTS[si], shot_year(si), round(shot_year_dec(si),2), R.W, R.H, 'v3', PAN_P if (FIX.get('still_pan') and si in stills) else 0, bool(FIX.get('terrarium')) and not args.legacy_compat, 'terr5', 'v17draw24', LVL_RULE, CFG.get('style',{}).get('label_visibility_rule',{}), CFG.get('style',{}).get('carve_straits',[]),_hl.md5(json.dumps(POLITY_OVERRIDE,sort_keys=True).encode()).hexdigest(), 'lblnear', json.dumps(_NYNB,sort_keys=True), json.dumps(_DENY_LBL,sort_keys=True), _hl.md5(json.dumps(CITIES,default=str).encode()).hexdigest(), CFG.get('style',{}).get('near_year_tol_label',0), CFG.get('style',{}).get('near_year_tol',5), json.dumps(CFG.get('style',{}).get('realm_palette',{}),sort_keys=True), json.dumps(CFG.get('style',{}).get('short',{}),sort_keys=True,default=str), json.dumps(_DENY_BOX,sort_keys=True,default=str)], sort_keys=True, default=str).encode() + src + open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'mapstyle','region_v17.py'),'rb').read()+open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'mapstyle','tactical_v17.py'),'rb').read()+(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'mapstyle','war_v18.py'),'rb').read() if (SHOTS[si].get('war') or shot_level(SHOTS[si]) in ('war','micro')) else b'')+_cache_extra()).hexdigest()[:16]
def _release_view(fr):
    v=getattr(fr,'v',None)
    if v is not None: v.mos=None; v.elev=None  # proj/p1 need only z/x0/y0/cx/cy/k; mosaic+elev are the RAM hogs
# Lane E OOM 2026-12-23 (build 17 shot Blok 4 mati di B4-14, sel 6GB):
# variant peta tiap shot ditahan sebagai Image di RAM + siklus referensi
# RR<->terrain_fn (img float 3840x2160 + names + land) tidak bebas sampai
# gc kebetulan jalan, jadi RSS naik tiap shot region. Perbaikan umum:
# variant selalu tumpah ke disk (PNG lossless, piksel identik; --cache
# sudah begitu, tanpa --cache pakai temp dir per proses), buffer besar
# per shot dilepas + gc + malloc_trim di akhir shot.
_SPILL_DIR = [None]
def _spill_variant(si):
    if args.cache: return   # jalur --cache sudah menulis variant ke disk
    import tempfile, atexit, shutil
    if _SPILL_DIR[0] is None:
        _SPILL_DIR[0] = tempfile.mkdtemp(prefix='atlas-variant-')
        atexit.register(shutil.rmtree, _SPILL_DIR[0], ignore_errors=True)
    for _lst, _suf in ((variants, ''), (variants_nl, '.nl')):
        _e = _lst[-1]
        if _e is not None and not isinstance(_e, str):
            _p = os.path.join(_SPILL_DIR[0], 'blok%02d_%02d%s.png' % (BLK, si, _suf))
            _e.save(_p); _e.close(); _lst[-1] = _p
def _release_shot():
    for _n in ('RR', '_img', '_land', '_wash', '_w0', '_auto', '_auto_w', '_auto_src',
               '_finished', '_glyph', '_base', '_full', 'NOLAB', '_fullr', '_cov',
               'masks', 'arr', 'img', 'land', 'CLIO_S', '_land_fn', '_terrain_fn'):
        globals().pop(_n, None)
    import gc; gc.collect()
    try:
        import ctypes; ctypes.CDLL('libc.so.6').malloc_trim(0)
    except Exception: pass
_ONLY=set(filter(None,os.environ.get('ONLY_SHOTS','').split(',')))   # debug: build variants only for these shot codes (others = blank placeholders)
if _ONLY and EP2:
    # Inset parent berantai: shot terpilih butuh render parent level
    # sebelumnya (tactical<-region dst). Tanpa ini parent = placeholder
    # hitam dan inset artefak hitam (vonis Opus Blok 4). Parent ikut
    # dibangun; frame yang disimpan tetap hanya --frames terpilih.
    from mapstyle.frame_furniture import INSET_PARENT as _IP_ONLY
    for _si_o, _s_o in enumerate(SHOTS):
        if rows[_si_o]['kode'] not in _ONLY: continue
        _pl_o = _IP_ONLY.get(shot_level(_s_o))
        if not _pl_o or _pl_o == 'world': continue
        for _j_o in range(_si_o - 1, -1, -1):
            if shot_level(SHOTS[_j_o]) == _pl_o and not SHOTS[_j_o].get('world'):
                if rows[_j_o]['kode'] not in _ONLY:
                    print('ONLY_SHOTS: parent inset', rows[_j_o]['kode'],
                          'ikut dibangun untuk', rows[_si_o]['kode'], flush=True)
                _ONLY.add(rows[_j_o]['kode']); break
for si,s in enumerate(SHOTS):
    if _ONLY and rows[si]['kode'] not in _ONLY:
        FRAMES.append(None); variants.append(Image.new('RGB',(MW,MH))); variants_nl.append(None); gate_region.append({}); _spill_variant(si); continue
    if args.cache and not s.get('world'):
        _cp = os.path.join(args.cache, 'blok%02d_%02d_%s' % (BLK, si, _cache_key(si)))
        if os.path.exists(_cp + '.gerak.json'): GERAK_FILE[si] = _cp
        if os.path.exists(_cp + '.png') and (si in GERAK_FILE or not _shot_gerak(s)):   # shot bergerak tanpa lapis gerak = bangun ulang
            variants.append(_cp + '.png'); variants_nl.append(_cp + '.nl.png' if os.path.exists(_cp + '.nl.png') else None); gate_region.append(json.load(open(_cp + '.json'))); SHOT_WASHCOL[si]=[(n_,tuple(c_),tuple(p_)) for n_,c_,p_ in (gate_region[-1].get('washcol') or [])]; FRAMES.append(None); RENDERED_LABELS[si]=gate_region[-1].get('rendered_labels'); print('cache hit', rows[si]['kode'], flush=True)  # path only: map loaded lazily in map_crop (RAM flat per block)
            clon, clat, vwdeg = s['cam']; _g = gate_region[-1]; _wd = _g.get('wide'); _W0, _H0 = R.W, R.H
            if TERR:
                R.W, R.H = TW, TH; FRAMES[-1] = TM.TFrame(TM.make_view(s['cam'], PAN_P, shot_level(s)), (TW, TH, PAN_P), 1.0 / KS)
            else:
                if _wd: R.W, R.H = _wd[0], _wd[1]
                FRAMES[-1] = R.Frame(clon, clat, vwdeg * 111.32 * math.cos(math.radians(clat)) * (1 + 2 * (_wd[2] if _wd else 0))); FRAMES[-1].wide = tuple(_wd) if _wd else None
            R.W, R.H = _W0, _H0; _release_view(FRAMES[-1]); continue
    CLIO_S=clio_for(shot_year(si))
    clon,clat,vwdeg=s['cam']
    width_km=vwdeg*111.32*math.cos(math.radians(clat))
    _p=PAN_P if (FIX.get('still_pan') and si in stills and not s.get('world')) else 0.0
    _W0,_H0=R.W,R.H
    if _p: R.W,R.H=int(_W0*(1+2*_p)),int(_H0*(1+2*_p))
    if TERR and not s.get('world'):   # Terrarium base map (v17/v18 pipeline): all non-world shots render wide so the map can pan; mercator view, DEM tiles fetched/cached
        _p=PAN_P; _lvl=shot_level(s); R.W,R.H=TW,TH
        _v=TM.make_view(s['cam'],_p,_lvl); fr=TM.TFrame(_v,(TW,TH,_p),1.0/KS); FRAMES.append(fr)
        print('terrarium',rows[si]['kode'],_lvl,'tile zoom z%d'%_v.tile_zoom,'DEM/frame density x%.2f'%_v.density_ratio,flush=True)
    else:
        fr=R.Frame(clon,clat,width_km*(1+2*_p)); fr.wide=(R.W,R.H,_p) if _p else None; FRAMES.append(fr)
    if s.get('world'):
        variants.append(world.resize((MW,MH),Image.LANCZOS)); variants_nl.append(None); _spill_variant(si); _release_shot(); continue
    EDGE_AA[0]=None
    if V17:   # locked v17 mockup drawer (mapstyle/region_v17.render_region = build_region16.py as a function); rendered 2x supersampled, then reduced to engine working size
        import info as _info, mapstyle.region_v17 as RV
        RV.BG_DENS=CFG.get('style',{}).get('background_realms',{}).get('region_wash_dens',RV.BG_DENS)   # Ridho 2026-12-16: region map, realms without event = no wash, borders+labels stay
        _rr=CFG.get('style',{}).get('realm_rules',{}); _info.LORD_MERGE_PREFIX.clear(); _info.LORD_MERGE_PREFIX.update(_rr.get('lord_merge_prefix',{})); _info.NOT_VASSAL_PREFIX[:]=[x.lower() for x in _rr.get('not_vassal_prefix',[])]; _info.PAL.clear(); _info.PAL.update(CFG.get('style',{}).get('realm_palette',{}))   # realm names live in the episode config, not in the code
        RV.VIS[:]=[MW/float(W),MH/float(H)]
        _cp2=CFG.get('style',{}).get('city_priority',{}); RV.CITY_PENTING[:]=_cp2.get('penting',[]); RV.CITY_CERITA[:]=_cp2.get('cerita',_cp2.get('story_lite',[])); RV.CITY_LITE[:]=_cp2.get('story_lite',RV.CITY_CERITA); RV.CITY_RANK[:]=_cp2.get('rank',list(dict.fromkeys(RV.CITY_PENTING+RV.CITY_CERITA)));   # city_priority.cerita ep2 wajib tersambung: tanpa ini kota cerita (Mosul/Damascus/Basra/Isfahan) gugur 'bukan kota penting/cerita' dan label kota hilang dari frame produksi RV.CITY_TAMBAHAN[:]=[];   # hierarki ep2+: penting=kastil merah, cerita=titik merah; kota tambahan nomor 2 diisi _cityfn region saja _lvr=CFG.get('style',{}).get('label_visibility_rule',{}); RV.LEADER_CITIES[:]=(_lvr.get('story_labels',[]) if _lvr.get('enabled') and 'leader_line_to_free_spot' in _lvr.get('order',[]) else [])
        from shapely.geometry import Point as _Pt, box as _bx
        _v=fr.v; _pins={p[0] for p in s.get('pins',[])}
        _alias=lambda ns: set(ns)|({'Kingdom of England','Angevin Empire'} if {'Kingdom of England','Angevin Empire'} & set(ns) else set())   # Cliopatria geometry flips Angevin Empire (-1209) -> Kingdom of England (1210-): act either name lights the wash that exists (B10-12..17 green/tan, B21-02 green, G4)
        _act=_alias(s.get('act',[])); _grey=_alias(s.get('grey',()))
        _kz=1.0/fr.k; _fx=_W0/1280.0   # render px per working px; engine px per 1280-frame px
        _cxw,_cyw=TW*KS/2,TH*KS/2; _hw,_hh=_W0*KS/2*0.9,_H0*KS/2*0.88; _inside=(_cxw-_hw,_cyw-_hh,_cxw+_hw,_cyw+_hh)   # centre window: baked labels fully in view at the centre camera
        _avoid=[]
        for _n_,_lo_,_la_,_c_,_sd_ in s.get('pins',[]):   # event tag zone: tag width from name, on its side + 36 px the other side; baked labels keep out
            _px,_py=fr.p1(_lo_,_la_); _tw=(len(_n_)*10+48)*_fx
            if _label_hierarki_on():   # peristiwa opsi C: zona titik + label langsung di bawahnya, baked label menjauh
                _ev=_event_skala(s)
                if _n_ in (s.get('pin_kota_info') or {}):   # nomor 3 20:20: zona cincin kastil + label tunggal nama kota/tahun, bukan label kedua di bawah
                    _pb=_event_kota_box(_px,_py,s['pin_kota_info'][_n_],_label_skala(s)); _avoid.append((_pb[0]*_fx*_kz,_pb[1]*_fx*_kz,_pb[2]*_fx*_kz,_pb[3]*_fx*_kz)); continue
                _pb=_peristiwa_box(_px,_py,_n_,_label_skala(s),_ev); _avoid.append((min(_px-18*_ev*_fx,_pb[0]*_fx)*_kz,(_py-18*_ev*_fx)*_kz,max(_px+18*_ev*_fx,_pb[2]*_fx)*_kz,(_pb[3]*_fx)*_kz)); continue   # zona event mengikuti logo 1,80x nomor 3
            _x0,_x1=(_px-36*_fx,_px+_tw) if _sd_=='r' else (_px-_tw,_px+36*_fx)
            _avoid.append((_x0*_kz,(_py-34*_fx)*_kz,_x1*_kz,(_py+30*_fx)*_kz))
        for _n_,_lo_,_la_,_c_,_e_ in s.get('shields',[]):   # shield + its caption
            _px,_py=fr.p1(_lo_,_la_); _tw=max(len(_n_)*8+12,40)*_fx/2
            if _n_ in s.get('shield_attach',()): _py+=SHIELD_DY*_fx; _tw=22*_fx; _bt=24*_fx
            else: _bt=44*_fx
            _avoid.append(((_px-_tw)*_kz,(_py-26*_fx)*_kz,(_px+_tw)*_kz,(_py+_bt)*_kz))
        if FIX.get('compass') and not s.get('card'):   # compass zone (frame px -> render px: centre + (px-frame centre)*_W0/MW*_kz): no label/city under it
            _cb=globals().get('COMPASS',{}).get('box',[MW-92,8,MW-10,90]); _sc=(_W0/float(MW))*_kz
            _avoid.append((_cxw+(_cb[0]-14-MW/2.0)*_sc,_cyw+(0-MH/2.0)*_sc,_cxw+(_cb[2]+14-MW/2.0)*_sc,_cyw+(_cb[3]+8-MH/2.0)*_sc))
        _w0=_info.build_washes(_v,clio_dicts_for(shot_year(si),shot_year_dec(si)))
        _auto=[]; _auto_src=[]; _auto_w=[]
        _noauto=s.get('no_auto_labels')
        for _w in ([] if _noauto is True else sorted(_w0,key=lambda w:((__import__('mapstyle.label_hierarki',fromlist=['peringkat_label_negara']).peringkat_label_negara(w['name'] in _act,w.get('lord'),w['name']) if _label_hierarki_on() else 0),-w['geom'].area))):   # hierarki label negara/vassal 22:14: negara aktif > vassal aktif > negara tetangga > vassal tetangga, lalu luas; cap 3 region/2 tactical   # shot 'today'/modern (B13-15): no medieval polity labels on a present-day frame; a list drops only those names
            if len(_auto)>=10: break
            _t=short_name(_w['name'])
            if isinstance(_noauto,(list,tuple)) and _t in _noauto: continue
            _t=(s.get('label_rename') or {}).get(_t,_t)   # composite realm whose visible land is one constituent kingdom (ANGEVIN geometry, label falls on England B10-13): name the land under the label
            if _t in _pins or _t in [a[0] for a in _auto] or SHORT.get(_w['name'],'x') is None or _w['name'] in _NOLBL: continue   # dedup (G5): two washes mapping to one short name get one label (largest wash first)
            if any(len(_p_)>=4 and (_p_ in _t.upper() or _t.upper() in _p_) for _p_ in {str(x_).upper() for x_ in _pins}): continue   # doubled label (Muse: KHWAREZMID EMPIRE beside the KHWAREZM tag): a realm whose name contains / is contained in a pin tag of the shot is named by that tag only
            if _w['name'] in _DENY_LBL and not (_DENY_LBL[_w['name']][0]<=shot_year_dec(si) and _yd_in(shot_year_dec(si),_DENY_LBL[_w['name']][0],_DENY_LBL[_w['name']][1])): continue   # verified deny-list (data/label-deny-list.json, status terverifikasi): no label outside the polity's verified years
            if _w['name'] in _NEAR_ONLY.get(shot_year(si),()) and not CFG.get('style',{}).get('near_year_tol_label',0): continue   # P0 2026-12-18: no label for a realm that is not in force in the shot year (wash stays, rule 25.17)
            _lg_=_w['geom']
            if _w['name'] in _DENY_BOX:
                from shapely.geometry import box as _bx_
                _lg_=_w['geom'].intersection(_bx_(*_DENY_BOX[_w['name']]))
                if _lg_.is_empty or _lg_.area<1e-3: continue
            _two=(_t.rsplit(' ',1)[0]+chr(10)+_t.rsplit(' ',1)[1]) if ' ' in _t else None
            _auto.append((_t,_lg_,_two)); _auto_src.append(_w['name']); _auto_w.append(_w)
        # composite realm label (ANGEVIN over England, B10-13): when member
        # polities of a composite get their own labels and cover most of its
        # geometry, the composite label only lands on a member's land and
        # misleads -- drop it, the member labels name the realm's parts.
        _drop=set()
        for _i,_w in enumerate(_auto_w):
            _mem=[_j for _j,_o in enumerate(_auto_w) if _j!=_i and (_w['name'] in str(_o.get('member','')) or _o.get('lord')==_w['name'])]
            if _mem and _w['geom'].area>0:
                from shapely.ops import unary_union as _uu2
                _cov=_w['geom'].intersection(_uu2([_auto_w[_j]['geom'] for _j in _mem])).area/_w['geom'].area
                if _cov>0.5: _drop.add(_i); print('composite label dropped',rows[si]['kode'],_auto[_i][0],'covered %.2f by members'%_cov,flush=True)
        if _drop:
            _auto=[a for _i,a in enumerate(_auto) if _i not in _drop]; _auto_src=[a for _i,a in enumerate(_auto_src) if _i not in _drop]; _auto_w=[a for _i,a in enumerate(_auto_w) if _i not in _drop]
        _label_eksplisit=[(str(_l[0]),float(_l[1]),float(_l[2]),float(_l[3]) if len(_l)>3 else 20,float(_l[4]) if len(_l)>4 else 9) for _l in s.get('label_wilayah',[])]   # anchor label wilayah eksplisit data-shot (sampel terkunci: MOSUL/ABBASID/MONGOL EMPIRE di poligon sendiri); auto label nama sama dibuang supaya tidak dobel
        if _label_eksplisit:
            _eks={_l[0].replace('|',' ').upper() for _l in _label_eksplisit}
            _keep_auto=[_i for _i,_a in enumerate(_auto) if _a[0].replace(chr(10),' ').upper() not in _eks]
            _auto=[_auto[_i] for _i in _keep_auto]; _auto_src=[_auto_src[_i] for _i in _keep_auto]; _auto_w=[_auto_w[_i] for _i in _keep_auto]
        for _b in s.get('banner_pasukan',[]):   # zona banner region/tactical: label/kota menjauh
            _bx,_by=fr.p1(float(_b['lon']),float(_b['lat']))
            _avoid.append(((_bx-70*_fx)*_kz,(_by-70*_fx)*_kz,(_bx+70*_fx)*_kz,(_by+40*_fx)*_kz))
        def _cityfn(wash):
            out=[]; col={}
            _kota=list(CITIES)
            _kt=CFG.get('style',{}).get('kota_tambah') or {}
            if _label_hierarki_on() and (shot_level(s)=='region' or (shot_level(s)=='tactical' and CFG.get('style',{}).get('tactical_dari_region'))) and _kt.get('level'):
                from mapstyle.kota_region import kota_tambahan as _kota_tambahan
                _extra_all=_kota_tambahan(_kt.get('level'),_v.bbox,level_peta=shot_level(s))
                if _extra_all:
                    # Data resmi kota per level = otoritas (skrip sampel
                    # terkunci): region hanya kota region mesopotamia,
                    # tactical kota tactical. Config cities huruf besar
                    # semua level membuat kota tactical (KIRKUK/TIKRIT/
                    # SAMARRA) bocor ke region dan kota cerita gugur.
                    _kota=[list(c[:3]) for c in _extra_all]
                    RV.CITY_PENTING[:]=[c[0] for c in _extra_all if c[3]=='penting']
                    RV.CITY_CERITA[:]=[c[0] for c in _extra_all if c[3] in ('cerita','tambahan')]
                    RV.CITY_TAMBAHAN[:]=[c[0] for c in _extra_all if c[3]=='tambahan']
                    RV.CITY_RANK[:]=[c[0] for c in _extra_all]
            _event_kota_nama={str(_v_.get('kota','')).lower() for _v_ in (s.get('pin_kota_info') or {}).values()}
            for nama,lon,lat in _kota:
                if nama.upper() in {str(_p_).upper() for _p_ in _pins} and nama.lower() not in _event_kota_nama: continue   # kota penting event (Baghdad) tetap digambar kastil+nama walau pin peristiwa di titik sama (sampel terkunci)
                _cx,_cy=_v.proj(lon,lat)   # city under a tag/shield zone: not drawn (rule 25.13 priority)
                if nama.lower() not in _event_kota_nama and any(not (_cx+90*_fx*_kz<_a[0] or _a[2]<_cx-8*_kz or _cy+14*_kz<_a[1] or _a[3]<_cy-14*_kz) for _a in _avoid): continue   # kota penting event nomor 3 tetap digambar: namanya label event tunggal
                pt=_Pt(lon,lat); own=[w for w in wash if w['geom'].contains(pt)]; own=min(own,key=lambda w:w['geom'].area) if own else None
                key=(own['lord'] if own else '').lower()
                _ch=next((c for k,c in CHARGES.items() if k in key),None) or CFG.get('style',{}).get('shield',{}).get('fallback_charge'); SHIELD_BLANK.setdefault(globals().get('CUR',{}).get('si'),[]).extend([nama] if _ch is None else []); out.append((nama,lon,lat,_ch)); col[nama]=own['color'] if own else (150,130,100)
            return out,col
        if _generatif_style(s) is not None or (shot_level(s) in ('war','micro') and str((CFG.get('style',{}).get('war_micro_terkunci') or {}).get('base_war_style' if shot_level(s)=='war' else 'base_micro_style') or '').startswith('generatif-')):   # base generatif terkunci ep2+ (aset + blok titik micro_dot + panah gradasi A); tanpa style itu war_v18 lama
            RR=_render_generatif(s,si,_v,_avoid)
        elif shot_level(s)=='war' or (shot_level(s)=='micro' and s.get('war')):   # v18-hybrid war reference (mapstyle/war_v18.py) driven by shot['war']; micro resmi ep2+ 60 km (Skipper 2026-12-22 13:29 zoom cukup) memakai renderer war bila spec war ada, tanpa banner unit terkunci 13:45, pohon/gunung micro ditahan (terbuka)
            import mapstyle.war_v18 as WV
            _war=dict(s.get('war') or {}); _pn_={str(p_[0]).strip().lower() for p_ in s.get('pins',[])}; _lb0=list(_war.get('labels',[]))
            _terr_lbl=set(); import re as _re2; _tok=lambda x: frozenset(_re2.findall(r'[a-z]+',str(x).lower()))-{'to','the','of'}
            _tg=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','data-medan-war','blok%02d.geojson'%BLK)
            if os.path.exists(_tg):
                _terr_lbl={_tok(f_['properties'].get('label_en','')) for f_ in json.load(open(_tg,encoding='utf8'))['features'] if s['kode'] in f_['properties'].get('shots',[])}
            _war['labels']=[l_ for l_ in _lb0 if str(l_.get('text','')).strip().lower() not in _pn_ and _tok(l_.get('text','')) not in _terr_lbl]   # war label repeating a pin tag (SEINE) or the terrain layer's own label ('Toulouse road' under 'Road to Toulouse' B19-12, G5) is redundant
            if len(_war['labels'])!=len(_lb0): print('war label duplicates pin tag, dropped:',[l_.get('text') for l_ in _lb0 if l_ not in _war['labels']],flush=True)
            RR=WV.render_war(_v,clio_dicts_for(shot_year(si),shot_year_dec(si)),_war,seeds=TERR_SEEDS,avoid=_avoid,grey=_grey,inside=_inside,pasukan=_pasukan_cfg(s),label_hierarki=_label_hierarki_on(),level=shot_level(s))   # banner pasukan + hierarki label ep2+ dari konfigurasi gaya; tanpa itu blok ep1 persis, logo power tidak diganti
            if CFG.get('style',{}).get('terrain_layer'):   # M5 terrain layer (roads, bridges, hill/forest labels), applied AFTER RR['finish'] so rivers/relief never paint over its labels; default OFF (style.terrain_layer)
                def _terrain_fn(L_,_v=_v,_avoid=list(_avoid)+[tuple(b_) for b_ in RR.get('block_boxes',[])],_RR=RR,_s=s,_si=si,_fx=_fx,_kz=_kz):
                    import mapstyle.terrain_layer as _TL
                    _a0=np.asarray(L_.convert('RGB')).copy(); _pn=[_v.proj(_lo_,_la_) for _n_,_lo_,_la_,_c_,_sd_ in _s.get('pins',[])]
                    _o=_TL.draw(_a0,_v.proj,_TL.load_features(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','data-medan-war','blok%02d.geojson'%BLK)),fonts_dir=os.path.join(os.path.dirname(os.path.abspath(__file__)),'mapstyle','fonts'),scale=2.0,**{k_:v_ for k_,v_ in dict(avoid=_avoid,pins=_pn,land=_RR.get('land'),elev=getattr(_v,'elev',None)).items() if k_ in __import__('inspect').signature(_TL.draw).parameters})   # avoid = event tag/shield/compass boxes (render px), pins = pin centres
                    _df=np.abs(np.asarray(_o,np.int16)-_a0.astype(np.int16)).sum(2)>0; _in=np.zeros(_df.shape,bool)   # gate: terrain-layer pixels must not touch tag/shield/compass boxes or pin rings
                    for _b_ in _avoid: _in[max(0,int(_b_[1])):max(0,int(_b_[3])),max(0,int(_b_[0])):max(0,int(_b_[2]))]=True
                    _yy,_xx=np.ogrid[:_df.shape[0],:_df.shape[1]]
                    for _px_,_py_ in _pn: _in|=((_xx-_px_)**2+(_yy-_py_)**2)<=(13*_fx*_kz)**2
                    TERRAIN_LOG[_si]=dict(layer_px=int(_df.sum()),in_avoid_px=int((_df&_in).sum()),sea_px=int((_df&~_RR['land']).sum()) if _RR.get('land') is not None else 0)
                    return Image.fromarray(np.asarray(_o)).convert('RGBA')
                RR['terrain_fn']=_terrain_fn
        elif shot_level(s)=='tactical' and _label_hierarki_on() and CFG.get('style',{}).get('tactical_dari_region'):   # tactical ep2+ = region map zoom lebih dekat (Skipper 20:02), paket visual region sama, label wilayah dikurangi maks 2, gunung muncul di landscape tactical
            from mapstyle.kit import gradasi_cfg as _gradasi_cfg
            RR=RV.render_region(_v,clio_dicts_for(shot_year(si),shot_year_dec(si)),_act,TERR_SEEDS+[(28.0,40.75)],_label_eksplisit,[],{},strait=None,grey=_grey,auto_labels=_auto,city_fn=_cityfn,avoid=_avoid,inside=_inside,gradasi=_gradasi_cfg(CFG.get('style',{}).get('border_gradasi')),label_hierarki=True,label_laut=s.get('label_laut',()),label_sungai=s.get('label_sungai',()),base_feel=_base_feel_cfg(),sea_wash=_sea_wash_cfg('tactical'),maks_label_wilayah=2,level_sungai='tactical',event_kota=_event_kota_map(s),level='tactical',grade_base_level=_grade_base_level('tactical'))
        elif shot_level(s)=='tactical':   # locked v17 tactical mockup (build_tactical16.py as a function): beige DEM base, trees, rivers, straight halo labels, dot/star cities
            import mapstyle.tactical_v17 as TV
            _event_kota_nama={str(_v_.get('kota','')).lower() for _v_ in (s.get('pin_kota_info') or {}).values()}
            _cits=[(n_,lo_,la_,'star' if (n_ in RV.CITY_PENTING if _label_hierarki_on() else n_=='Paris') else 'dot') for n_,lo_,la_ in CITIES if n_ not in _pins and (n_.lower() in _event_kota_nama or not any(not (_v.proj(lo_,la_)[0]+90*_fx*_kz<_a[0] or _a[2]<_v.proj(lo_,la_)[0]-8*_kz or _v.proj(lo_,la_)[1]+14*_kz<_a[1] or _a[3]<_v.proj(lo_,la_)[1]-14*_kz) for _a in _avoid))]
            from mapstyle.kit import gradasi_cfg as _gradasi_cfg
            RR=TV.render_tactical(_v,clio_dicts_for(shot_year(si),shot_year_dec(si)),_act,auto_labels=_auto,cities=_cits,grey=_grey,seeds=TERR_SEEDS,avoid=_avoid,inside=_inside,trees_on=False,gradasi=_gradasi_cfg(CFG.get('style',{}).get('border_gradasi')),label_hierarki=_label_hierarki_on(),label_laut=s.get('label_laut',()),sungai_cerita=s.get('sungai_cerita',()),event_kota=_event_kota_map(s),sea_wash=_sea_wash_cfg('tactical'))   # Skipper 2026-12-19: tactical TANPA pohon; gradasi + hierarki label ep2+ dari konfigurasi gaya, tanpa itu jalur ep1
        else:
            from mapstyle.kit import gradasi_cfg as _gradasi_cfg
            _lvl_else=shot_level(s) if shot_level(s) in ('region','micro') else 'region'
            RR=RV.render_region(_v,clio_dicts_for(shot_year(si),shot_year_dec(si)),_act,TERR_SEEDS+[(28.0,40.75)],_label_eksplisit,[],{},strait=(RV.STRAIT_1204 if shot_level(s)=='region' else None),grey=_grey,auto_labels=_auto,city_fn=_cityfn,avoid=_avoid,inside=_inside,gradasi=_gradasi_cfg(CFG.get('style',{}).get('border_gradasi')),label_hierarki=_label_hierarki_on(),label_laut=s.get('label_laut',()),label_sungai=s.get('label_sungai',()),base_feel=_base_feel_cfg(),sea_wash=_sea_wash_cfg(_lvl_else),maks_label_wilayah=(1 if _lvl_else=='micro' else 3),level_sungai=_lvl_else,event_kota=_event_kota_map(s),level=_lvl_else,grade_base_level=_grade_base_level(_lvl_else))   # micro tanpa spec war: level micro resmi (sungai ambang micro, label maks 1), bukan jatuh region; gradasi+hierarki ep2+ dari konfigurasi
        if s.get('banner_pasukan') and shot_level(s) in ('region','tactical'):
            # Banner pasukan region/tactical (vonis Skipper 2026-12-23):
            # glyph symbols.draw_banner polos + nama di bawah, urutan
            # sampel terkunci (sesudah landscape+names; di sini di layer
            # names supaya ikut composite sesudah landscape).
            from mapstyle.symbols import draw_banner as _draw_banner
            _names=RR['names']; _S=_names.width/1120.0; _SK=0.75
            _bw,_bh=30*_SK*_S*0.52,30*_SK*_S*0.52*104/38
            _bd=ImageDraw.Draw(_names,'RGBA')
            for _b in s['banner_pasukan']:
                _bx,_by=[float(_a) for _a in _v.proj(float(_b['lon']),float(_b['lat']))]
                _col=tuple(_b.get('warna',(168,52,38)))
                draw_banner_ok=_draw_banner(_bd,_bx,_by,_col,_bw,_bh,charge=None)
                _lay=Image.new('RGBA',(int(400*_S/2),int(60*_S/2)),(0,0,0,0))
                ImageDraw.Draw(_lay).text((_lay.width/2,_lay.height/2),str(_b.get('nama','')),font=ImageFont.truetype(f'{FD}/AlegreyaSans-Bold.ttf',int(15*_SK*_S*1.30)),fill=_col+(255,),anchor='mm',stroke_width=max(1,int(_S)),stroke_fill=(246,239,222,220))
                _names.alpha_composite(_lay,(int(_bx-_lay.width/2),int(_by+4*_S)))
        _lsc=CFG.get('style',{}).get('landscape')
        if _lsc and _generatif_style(s) is None and not (isinstance(_lsc,dict) and _lsc.get('off')) and not s.get('no_landscape'):   # base generatif war/micro sudah landscape terkunci; glyph code tidak ditumpuk di atasnya   # Skipper 2026-12-18: landscape on every map level, separate layer, default OFF (style.landscape)
            _prev_fn=RR.get('terrain_fn')
            def _land_fn(L_,_v=_v,_RR=RR,_s=s,_si=si,_prev=_prev_fn,_lvl=shot_level(s),_av=list(_avoid)+[tuple(b_) for b_ in RR.get('block_boxes',[])]):
                if _prev: L_=_prev(L_)
                import landscape as _LS
                _pn=[_v.proj(_lo_,_la_) for _n_,_lo_,_la_,_c_,_sd_ in _s.get('pins',[])]
                _sx=L_.width/_v.elev.shape[1]; _pn=[(float(_a_)*_sx,float(_b_)*_sx) for _a_,_b_ in _pn]
                _keep=[tuple(float(_c) for _c in _b) for _b in _RR.get('boxes',[])] if (_lvl in ('region','tactical') and isinstance(_lsc,dict) and _lsc.get('gunung_layer')=='atas-wash') else []   # gunung layering nomor 2 TERKUNCI 19:40: keep-out kotak label negara/kota (RR boxes); banner/peristiwa/shield/kompas sudah di _av
                _lso=dict(_lsc) if isinstance(_lsc,dict) else {}
                if _lso.get('sungai_route')=='utuh-km-ep2': _lso['sungai_cerita']=list(_s.get('sungai_cerita',()) or ()) + list(_s.get('label_sungai',()) or ())   # sungai cerita data-shot digambar eksplisit walau di bawah ambang km (river route 19:51)
                _o,_lg=_LS.draw(L_,_v,_lvl,_s.get('kode',str(_si)),_av,_pn,_RR.get('land'),_lso,os.path.join(os.path.dirname(os.path.abspath(__file__)),'mapstyle','data') if False else TM.E.DATA,keepout=_keep)
                LANDSCAPE_LOG[_si]=_lg; return _o
            RR['terrain_fn']=_land_fn
        try:   # gate "sea read as land" (C2, 2026-12-18): deep water that the land mask calls land gets trees / land wash
            from scipy import ndimage as _ndi
            SEA_LOG[si]=round(float(TM.E.sea_as_land(RR['land'],_v.elev,TM.E.S).mean()),6) if RR.get('land') is not None else None
        except Exception as _e_: SEA_LOG[si]=None
        try: SHOT_SEA[si]=(np.asarray(RR['land'])[::4,::4].copy(),_v.proj)   # fleet symbol must sit on water: land mask (1/4 res) + lon/lat -> view px
        except Exception: SHOT_SEA[si]=None
        REGION_WASH_BAD[si]=[w_['name'] for w_ in RR['wash'] if w_['name'] not in _act and not w_.get('vassal_event') and w_.get('dens',0)>0.001]
        _img=RR['img']; _land=RR['land']; _wash=RR['wash']; SHOT_WASHCOL[si]=[(w_['name'],tuple(int(c_) for c_ in w_['color']),tuple(round(v_,3) for v_ in w_['geom'].representative_point().coords[0])) for w_ in _wash if 'color' in w_ and w_['name'] in _act]   # active realms: painted colour + an inside point; the legend swatch samples the map there (recolor/vassal opacity make w['color'] differ from what is seen)
        _dg=lambda geom:_info.hatch(_v,geom,_land,spacing=5,width=1.6)
        if s.get('hatch')=='syria':
            _ay=[w for w in _wash if w['name']=='Ayyubid Sultanate']
            if _ay:
                _g=_ay[0]['geom'].intersection(_bx(-180,31.8,180,38.0))
                if not _g.is_empty: _hm,_=_dg(_g); _img=_info.apply_alpha(_img,_hm,(120,70,20))
        if s.get('zara'):
            _zg=_Pt(*ZARA).buffer(0.30)
            _hm,_=_dg(_zg); _img=_info.apply_alpha(_img,_hm*1.3,(158,44,52) if s['zara']=='hungary' else (190,84,44))
        _perf=CFG.get('style',{}).get('perf_layers') and _generatif_style(s) is None   # perf_layers mengharap _img numpy renderer DEM; base generatif PIL lewat jalur lama (finish+names)
        if _perf:   # perf tahap 1-3 opt-in, default mati (Skipper 2026-12-21 "Oke lakukan"): BaseCache base selesai + LayerStack base/glyph/label; operasi+urutan sama jalur lama, piksel identik
            from mapstyle.perf import BaseCache as _BC, composite_layers as _comp_layers, wash_fingerprint as _wash_fp
            _d=os.path.dirname(os.path.abspath(__file__))
            if _PERF_BASE_CACHE[0] is None:
                _cd=(_perf.get('cache_dir') if isinstance(_perf,dict) else None) or os.path.join(args.cache or BASE,'perf-base')
                _PERF_BASE_CACHE[0]=_BC(_cd, max_mem=2)   # Lane E: 8 entri RGBA 3840x2160 = +-265MB ditahan; disk cache tetap
            _land_id=_hl.md5(np.asarray(_land).tobytes()).hexdigest()[:20]
            _img_id=_hl.md5(np.clip(_img,0,255).astype(np.uint8).tobytes()).hexdigest()[:20]
            _style_fp=_BC.fingerprint(parts=[_img_id,_land_id,_wash_fp(_wash),shot_level(s),sorted(_act),sorted(_grey),RV.BG_DENS,CFG.get('style',{}).get('background_realms',{}),
                                             s.get('war'),[[round(float(_x),2) for _x in _b] for _b in _avoid],[[_p[0],round(float(_p[1]),4),round(float(_p[2]),4)] for _p in s.get('pins',[])]],
                                      files=[os.path.join(_d,'mapstyle',_m) for _m in ('perf.py','kit.py','info.py','partition.py','sym16.py','engine.py','region_v17.py','tactical_v17.py','war_v18.py')])   # war finish membakar pasukan/simbol dari s['war']+avoid (review Sonnet): ketiganya masuk kunci, base tidak dibagi antar shot beda war/pin
            _miss=[False]
            def _render_base_layer(_img=_img,_RR=RR):
                _miss[0]=True; return _RR['finish'](_img)
            _finished=_PERF_BASE_CACHE[0].get_or_render(shot_year(si),s['cam'],(_img.shape[1],_img.shape[0]),_style_fp,_render_base_layer,
                                                         level=shot_level(s),land_id=_land_id,code_fingerprint=_style_fp)
            _glyph=RR['terrain_fn'](_finished.copy()) if RR.get('terrain_fn') else None
            _base,_full=_comp_layers(_finished,_glyph,RR['names'])
            PERF_LOG[si]=dict(base_cache='miss' if _miss[0] else 'hit')
            print('perf_layers',rows[si]['kode'],'base cache',PERF_LOG[si]['base_cache'],'fp',_style_fp[:12],'img',_img_id[:8],'land',_land_id[:8],'wash',_wash_fp(_wash)[:8],'avoid',_hl.md5(json.dumps([[round(float(_x),2) for _x in _b] for _b in _avoid]).encode()).hexdigest()[:8],flush=True)
        else:
            _L=RR['finish'](_img)
            if RR.get('terrain_fn'): _L=RR['terrain_fn'](_L)
            _base=_L.convert('RGB'); _L.alpha_composite(RR['names']); _full=_L.convert('RGB')
        NOLAB=_base.resize((TW,TH),Image.LANCZOS); _fullr=_full.resize((TW,TH),Image.LANCZOS)
        _big=max(_wash,key=lambda w:w['geom'].area) if _wash else None
        if _big is not None and _perf:   # EDGE_AA dari VectorMask, poly_mask tidak dipakai di jalur perf (review Sonnet)
            from mapstyle.perf import geom_edge_aa as _edge_aa
            EDGE_AA[0]=_edge_aa(_big['geom'],_v.proj,(np.asarray(_land).shape[1],np.asarray(_land).shape[0]))
        elif _big is not None:
            _mm=TM.E.poly_mask(_v,_big['geom']); _bb=_mm>0.5; _eg=_bb^_ndi.binary_erosion(_bb,border_value=1); _eg[:3,:]=_eg[-3:,:]=False; _eg[:,:3]=_eg[:,-3:]=False
            EDGE_AA[0]=round(float(((_mm>0.02)&(_mm<0.98)&_ndi.binary_dilation(_eg)).sum()/max(_eg.sum(),1)),2)
        if _perf:   # VectorMask terklip daratan menggantikan poly_mask untuk cakupan gate; bukti wash = piksel di darat + tepi pantai (bukan wash laut 0 yang pasti 0)
            from mapstyle.perf import coverage_from_washes as _cov_washes
            _land_img=Image.fromarray((np.asarray(_land)>0).astype(np.uint8)*255,'L')
            _covf,_land_px,_coast_px=_cov_washes(_wash,_v.proj,_land_img.size,_land_img)
            cov=float(_covf*100); PERF_LOG.setdefault(si,{})['wash_land_px']=_land_px; PERF_LOG[si]['wash_coast_px']=_coast_px
            print('perf_layers',rows[si]['kode'],'wash land px',_land_px,'coast px',_coast_px,flush=True)
        else:
            _cov=np.zeros(_land.shape,bool)
            for _w in _wash: _cov|=TM.E.poly_mask(_v,_w['geom'])>0.5
            cov=float((_land&_cov).sum()/max(_land.sum(),1)*100)
        _kk=fr.k; BAKED_NOW=[[round(x*_kk,1) for x in b] for b in RR['boxes']]
        variants.append(_fullr); variants_nl.append(NOLAB); R.W,R.H=_W0,_H0
        gate_region.append({'terrarium':{'zoom':_v.tile_zoom,'density_ratio':round(_v.density_ratio,2),'edge_aa':EDGE_AA[0]},'shot':rows[si]['kode'],'lebar_km':round(width_km),'polity':len(_wash),
                            'cakupan_darat_pct':round(cov,1),'sisa_netral_pct':round(100-cov,1),'label_wilayah':len(_auto),'arsir':[],'baked':BAKED_NOW,'label_rects_qc':RR.get('label_rects') or [],'wide':list(fr.wide) if fr.wide else None,'overlaps':RR['overlaps']})
        if args.cache:
            gate_region[-1]['dropped']=[list(x) for x in RR.get('dropped',[])]; gate_region[-1]['shield_blank']=SHIELD_BLANK.get(si,[]); gate_region[-1]['wash_bad']=REGION_WASH_BAD.get(si,[])
            os.makedirs(args.cache, exist_ok=True); variants[-1].save(_cp + '.png'); NOLAB.save(_cp + '.nl.png'); gate_region[-1]['washcol']=SHOT_WASHCOL.get(si); json.dump(gate_region[-1], open(_cp + '.json', 'w')); variants[-1]=_cp + '.png'; variants_nl[-1]=_cp + '.nl.png'  # release map from RAM; map_crop reloads from cache
        _drp={str(d_[0]).upper().replace('|',' ') for d_ in RR.get('dropped',[])}
        RENDERED_LABELS[si]=[{'name':_l[0].replace('|',' '),'text':_l[0].replace('|',' ')} for _l in _label_eksplisit if _l[0].upper().replace('|',' ') not in _drp]+[{'name':_nm,'text':_a[0]} for _a,_nm in zip(_auto,_auto_src) if _a[0].upper().replace(chr(10),' ') not in _drp]+[{'name':_cn,'text':_cn} for _cn,_clo,_cla in CITIES if _cn.upper() not in _drp and _v.bbox[0]<=_clo<=_v.bbox[2] and _v.bbox[1]<=_cla<=_v.bbox[3]]
        gate_region[-1]['rendered_labels']=RENDERED_LABELS[si]
        if args.cache: json.dump(gate_region[-1], open(_cp + '.json', 'w'))   # rendered labels into the cache meta too (post-render deny gate on cache hits)
        print('auto labels',[a[0] for a in _auto],flush=True)
        print('labels dropped',rows[si]['kode'],RR.get('dropped'),flush=True)
        print('region v17',rows[si]['kode'],'lebar_km',round(width_km),'polity',len(_wash),'labels',len(_auto),'overlap',len(RR['overlaps']),'cakupan',round(cov,1),flush=True)
        _spill_variant(si)
        if RR.get('gerak'):   # lapis gerak war/micro generatif: di sebelah varian peta
            _simpan_gerak(si,RR,_cp if args.cache else os.path.join(_SPILL_DIR[0],'blok%02d_%02d'%(BLK,si)))
        _release_view(fr); _release_shot(); continue
    if TERR:   # locked v3 region styling, but land mask + relief from the Terrarium DEM (SR_50M not used)
        land=fr.v.land_mask(TERR_SEEDS); Srel,RUG=terr_relief(fr.v,land); _vb=fr.v.bbox; bbox=(_vb[0]-1,_vb[1]-1,_vb[2]+1,_vb[3]+1)
    else:
        bbox=R.frame_bbox(fr,pad_deg=1.0); land=fast_land(fr,bbox)
    masks={}
    for name,polys,bb in CLIO_S:
        if bb[2]<bbox[0] or bb[0]>bbox[2] or bb[3]<bbox[1] or bb[1]>bbox[3]: continue
        m=fast_mask(fr,polys)&land
        if m.sum()>=30: masks[name]=m
    V17=bool(TERR and TERR_STYLE=='v17')
    if V17:   # locked v17/v18 mockup pipeline (build_region16): Terrarium DEM + soft relief, wash .20 inactive / .55 active, no terrain symbols
        act=set(s.get('act',[])); grey=set(s.get('grey',()))
        from shapely.geometry import Polygon as _Pg
        from shapely.ops import unary_union as _uu
        _wash=[]
        for name,polys,bb in CLIO_S:
            if name not in masks: continue
            _g=_uu([_Pg(p[0],p[1:]).buffer(0) for p in polys])
            if name=='Holy Roman Empire': col=(176,138,72)
            elif name in grey: col=(120,118,112)
            elif name in VASAL: col=VASAL_TUAN[name]
            else: col=polity_col(name)
            _wash.append(dict(name=name,geom=_g,color=col,dens=(TERR_WASH['active'] if name in act else TERR_WASH['inactive'])))
        arr,land,_rel,_fac=TM.K.render_base(fr.v,TERR_SEEDS,_wash,gain=TERR_GAIN.get(shot_level(s),0.34),palette='sage',tint=0.4,sea=(241,236,225),contour=500,contour_alpha=0.3,coast_alpha=0.6)
        arr=arr.astype(np.float32); print('terrarium v17 relief',round(_rel,2),flush=True)
        _big=max(_wash,key=lambda w:w['geom'].area) if _wash else None
        if _big is not None and _perf:   # EDGE_AA dari VectorMask, poly_mask tidak dipakai di jalur perf (review Sonnet)
            from mapstyle.perf import geom_edge_aa as _edge_aa
            EDGE_AA[0]=_edge_aa(_big['geom'],_v.proj,(np.asarray(_land).shape[1],np.asarray(_land).shape[0]))
        elif _big is not None:
            _mm=TM.E.poly_mask(fr.v,_big['geom']); _bb=_mm>0.5; _eg=_bb^_ndi.binary_erosion(_bb,border_value=1); _eg[:3,:]=_eg[-3:,:]=False; _eg[:,:3]=_eg[:,-3:]=False
            EDGE_AA[0]=round(float(((_mm>0.02)&(_mm<0.98)&_ndi.binary_dilation(_eg)).sum()/max(_eg.sum(),1)),2)
        cov=float(np.mean([land[m].mean() for m in masks.values()])*100) if masks else 0.0
        hatch_names=[]; ev_any=None
        yy,xx=np.mgrid[0:R.H,0:R.W]; diag=((xx+yy)%21)<4
        if s.get('hatch')=='syria' and 'Ayyubid Sultanate' in masks:
            m=masks['Ayyubid Sultanate'].copy(); m[:max(0,int(fr.p1(0,38)[1])),:]=False; m[max(0,int(fr.p1(0,31.8)[1])):,:]=False
            mm=m&diag; col=np.asarray((120,70,20),np.float32); arr[mm]=arr[mm]*0.45+col*0.55
        if s.get('zara'):
            zx,zy=fr.p1(*ZARA); zm=Image.new('L',(R.W,R.H),0); ImageDraw.Draw(zm).ellipse([zx-16,zy-16,zx+16,zy+16],fill=255)
            m=(np.asarray(zm)>0)&land; col=np.asarray((158,44,52) if s['zara']=='hungary' else (190,84,44),np.float32); arr[m]=arr[m]*0.45+col*0.55
    else:
        a_land,e_land=R.wash(land.astype(np.float32),1204,R.LAND_DENS)
        if not TERR: Srel,RUG=R.relief(fr,a_land)
        k=(0.55*RUG)[...,None]
        land_col=np.asarray(R.LAND_WASH,np.float32)*(1-k)+np.asarray(R.MOUNT_COL,np.float32)*k
        arr=np.empty((R.H,R.W,3),np.float32); arr[:]=R.PAPER
        arr=R.lay(arr,a_land,e_land,land_col,R.EDGE_DARK_LAND)
        ev_any=np.zeros((R.H,R.W),np.float32); covered=np.zeros((R.H,R.W),bool)
        act=set(s.get('act',[])); grey=set(s.get('grey',()))
        for name,m in sorted(masks.items(),key=lambda kv:-kv[1].sum()):
            if name=='Holy Roman Empire': dens,col=0.34,(176,138,72)
            elif name in grey: dens,col=0.30,(120,118,112)
            elif name in VASAL: dens,col=(0.20 if name in act else 0.10),VASAL_TUAN[name]
            elif name in act: dens,col=(TERR_WASH['active'] if TERR else 0.38),polity_col(name)
            else: dens,col=(TERR_WASH['inactive'] if TERR else 0.16),polity_col(name)
            a,e=R.wash(m.astype(np.float32),2000+(sum(name.encode())%500),dens)
            a=np.where(m,a,0).astype(np.float32); e=np.where(m,e,0).astype(np.float32)
            if TERR and EDGE_AA[0] is None and m.sum()>20000:   # edge roughness of the wash alpha: share of boundary pixels with an intermediate value
                _bb=m; _eg=_bb^_ndi.binary_erosion(_bb); EDGE_AA[0]=round(float(((a>0.02)&(a<0.98)&_ndi.binary_dilation(_eg,iterations=2)).sum()/max(_eg.sum(),1)),2)
            arr=R.lay(arr,a,e,col,R.EDGE_DARK_EVENT)
            ev_any=np.clip(ev_any+a,0,1); covered|=m
        sisa=land&~covered
        cov=float((land&covered).sum()/max(land.sum(),1)*100)
        if sisa.sum()>0:
            a,e=R.wash(sisa.astype(np.float32),2900,0.20)
            a=np.where(sisa,a,0).astype(np.float32); e=np.where(sisa,e,0).astype(np.float32)
            arr=R.lay(arr,a,e,(150,140,110),R.EDGE_DARK_EVENT)
        # arsir vasal + sengketa
        yy,xx=np.mgrid[0:R.H,0:R.W]; diag=((xx+yy)%21)<4
        hatch_names=[]  # vasal bukan otomatis arsir; arsir hanya tanah sengketa (Syria/Zara di bawah)
        for name in hatch_names:
            col=np.asarray(polity_col(name),np.float32); m=masks[name]&diag
            arr[m]=arr[m]*0.55+col*0.45
        if s.get('hatch')=='syria' and 'Ayyubid Sultanate' in masks:
            m=masks['Ayyubid Sultanate'].copy()
            m[:int(fr.p1(0,38)[1]),:]=False; m[int(fr.p1(0,31.8)[1]):,:]=False
            mm=m&diag; col=np.asarray((120,70,20),np.float32)
            arr[mm]=arr[mm]*0.45+col*0.55
        if s.get('zara'):
            zx,zy=fr.p1(*ZARA); zm=Image.new('L',(R.W,R.H),0)
            ImageDraw.Draw(zm).ellipse([zx-16,zy-16,zx+16,zy+16],fill=255)
            m=(np.asarray(zm)>0)&land
            col=np.asarray((158,44,52) if s['zara']=='hungary' else (190,84,44),np.float32)
            arr[m]=arr[m]*0.45+col*0.55
            if s['zara']=='hungary':
                mm=m&diag; arr[mm]=arr[mm]*0.5+np.asarray(CREAM,np.float32)*0.5
        RELIEF_REGION=12  # bertingkat Skipper: region 10-14, taktis 14-18, war 18-22 (satu relief ala war)
        arr=arr*(1+(RELIEF_REGION/150)*Srel*(a_land*(1-0.5*ev_any)))[...,None]
        dist=_ndi.distance_transform_edt(~land)
        for d0,alpha in ((8,0.30),(17,0.16)):
            line=np.clip(1-np.abs(dist-d0)/2.5,0,1)*alpha
            arr=R.lay(arr,line.astype(np.float32),np.zeros_like(line,np.float32),R.WATER_COL,0.0)
        arr=R.paper_grade(arr,1204)
    img=Image.fromarray(np.clip(arr,0,255).astype(np.uint8)).convert('RGBA')
    d=ImageDraw.Draw(img,'RGBA')
    # border polity tipis + pantai
    if TERR:   # vector borders, anti-aliased: drawn 3x then area-downsampled; Chaikin-smoothed polylines (no raster stair-steps)
        _SS=3; _bl=Image.new('RGBA',(img.width*_SS,img.height*_SS),(0,0,0,0)); _bd=ImageDraw.Draw(_bl)
        for name,polys,bb in CLIO_S:
            if name not in masks: continue
            for poly in polys:
                pts=fr.proj(poly[0][:,0],poly[0][:,1])
                if len(pts)>=4:
                    pts=TM.E.chaikin(pts,2); _bd.line([(x*_SS,y*_SS) for x,y in pts]+[(pts[0][0]*_SS,pts[0][1]*_SS)],fill=R.BORDER+(150,),width=int(1.4*_SS),joint='curve')
        _bl=_bl.resize(img.size,Image.LANCZOS); img=Image.alpha_composite(img,_bl); d=ImageDraw.Draw(img,'RGBA')
    else:
      for name,polys,bb in CLIO_S:
        if name not in masks: continue
        for poly in polys:
            pts=fr.proj(poly[0][:,0],poly[0][:,1])
            if len(pts)>=3: d.line([tuple(p) for p in pts]+[tuple(pts[0])],fill=R.BORDER+(105,),width=1,joint='curve')
    for ring in ([] if TERR else R.LAND_RINGS):
        if ring[:,0].max()<bbox[0] or ring[:,0].min()>bbox[2] or ring[:,1].max()<bbox[1] or ring[:,1].min()>bbox[3]: continue
        pts=fr.proj(ring[:,0],ring[:,1])
        if len(pts)>=3: d.line([tuple(p) for p in pts]+[tuple(pts[0])],fill=R.COAST+(215,),width=2,joint='curve')
    # label wilayah (terbesar dulu, maks 10) serif renggang halo
    NOLAB=img.convert('RGB')
    placed=[]; BAKED_NOW=[]; _placed_names=[]
    for name,m in sorted(masks.items(),key=lambda kv:-kv[1].sum())[:14]:
        if len(placed)>=10: break
        ys,xs=np.nonzero(m)
        if len(xs)<2500: continue
        cx,cy=float(np.median(xs)),float(np.median(ys))
        if not (60<cx<R.W-60 and 40<cy<R.H-40): continue
        if any(abs(cx-px)<170 and abs(cy-py)<52 for px,py in placed): continue
        txt=short_name(name)
        if txt in {p[0] for p in s.get('pins',[])}: continue  # label dasar sembunyi saat tag muncul
        px=30  # =20px layar, seragam
        f=R.font(px,'serif-bold')
        R.spaced_text(d,cx,cy,txt,f,(52,40,28,205),2)
        placed.append((cx,cy)); _placed_names.append({'name':name,'text':txt}); _tw=f.getlength(txt)+2*len(txt); BAKED_NOW.append((cx-_tw/2-4,cy-px*0.6,cx+_tw/2+4,cy+px*0.6))
    # kota penting dalam frame
    for nama,lon,lat in CITIES:
        if nama in {p[0] for p in s.get('pins',[])}: continue  # label dasar sembunyi saat tag muncul
        x,y=fr.p1(lon,lat)
        if 30<x<R.W-120 and 30<y<R.H-30:
            d.ellipse([x-6,y-6,x+6,y+6],fill=(246,238,218,255),outline=(52,40,28,255),width=2)
            f=R.font(22,'serif-bold')  # 14,625px layar
            d.text((x+11,y-13),nama,font=f,fill=(52,40,28,225),stroke_width=3,stroke_fill=(244,236,216,220)); BAKED_NOW.append((x-8,y-14,x+11+f.getlength(nama)+4,y+14)); _placed_names.append({'name':nama,'text':nama})
    RENDERED_LABELS[si]=_placed_names
    variants.append(img.convert('RGB')); variants_nl.append(NOLAB)
    R.W,R.H=_W0,_H0
    gate_region.append({'terrarium':({'zoom':fr.v.tile_zoom,'density_ratio':round(fr.v.density_ratio,2),'edge_aa':EDGE_AA[0]} if TERR else None),'shot':rows[si]['kode'],'lebar_km':round(width_km),'polity':len(masks),
                        'cakupan_darat_pct':round(cov,1),'sisa_netral_pct':round(100-cov,1),
                        'label_wilayah':len(placed),'rendered_labels':_placed_names,'arsir':hatch_names,'baked':[[round(v,1) for v in b] for b in BAKED_NOW],'wide':list(fr.wide) if fr.wide else None})
    if args.cache:
        os.makedirs(args.cache, exist_ok=True); variants[-1].save(_cp + '.png'); NOLAB.save(_cp + '.nl.png'); gate_region[-1]['washcol']=SHOT_WASHCOL.get(si); json.dump(gate_region[-1], open(_cp + '.json', 'w')); variants[-1]=_cp + '.png'; variants_nl[-1]=_cp + '.nl.png'  # release map from RAM; map_crop reloads from cache
    print('region terkunci',rows[si]['kode'],'lebar_km',round(width_km),'polity',len(masks),'cakupan',round(cov,1),flush=True)
    _spill_variant(si); _release_view(fr); _release_shot()
json.dump(gate_region,open(f'{ASET}/gate-region-terkunci-blok%02d.json'%BLK,'w'),indent=1)
CUR={'si':0,'lt':99}
PAN_LT = {}   # si -> (dx_final, dy_final) set by choose_slot; PAN_ON toggles the pan while deciding
PAN_ON = [True]
def pan_off(si, lt):
    """map pan in screen px: starts when the camera has settled, sine ease, peak speed <= pan_max_frac_mw*MW per second."""
    d = PAN_LT.get(si)
    if not d or not PAN_ON[0]: return 0.0, 0.0
    t0 = PNL['pan_start_s']; T = d['T']; u = min(max((lt - t0) / T, 0.0), 1.0); e = 0.5 - 0.5 * math.cos(math.pi * u)
    return d['dx'] * e, 0.0
_VAR_LRU={}
def _var(si, nl=False):
    e = (variants_nl[si] if si < len(variants_nl) else None) if nl else variants[si]
    if e is None or not isinstance(e, str): return e
    k=(si,nl)
    if k not in _VAR_LRU:
        if len(_VAR_LRU)>=2: _VAR_LRU.pop(next(iter(_VAR_LRU))).close()
        _VAR_LRU[k]=Image.open(e).convert('RGB')
    else:
        _VAR_LRU[k]=_VAR_LRU.pop(k)   # Lane E: sentuh = terbaru, eviksi yang paling lama tak dipakai
    return _VAR_LRU[k]
_GERAK = [None, None, None]   # [si, movement.Gerak, (t, peta, peta tanpa label)]: satu shot di RAM
def gerak_shot(si):
    """movement.Gerak shot ini (None bila tanpa data gerak)."""
    if si not in GERAK_FILE: return None
    if _GERAK[0] != si:
        from mapstyle import rigging as _RG   # model_perang = rig per model; tanpa itu movement.Gerak apa adanya
        _aw = GERAK_FILE[si]; _g = json.load(open(_aw + '.gerak.json'))
        def _buka(n):
            return Image.open(_aw + n).copy() if os.path.exists(_aw + n) else None
        _pr = None
        if FRAMES[si] is not None: _pr = FRAMES[si].v.proj
        _GERAK[:] = [si, _RG.buat(
            dict(base=_buka('.gerak-base.png'), atas_panah=_buka('.gerak-denah.png'), names=_buka('.gerak-names.png')),
            _g['units'], _g['arrows'], SHOTS[si]['war'], rows[si]['teks'], rows[si]['vo']['durasi_dtk'],
            kata_ts=rows[si]['vo'].get('kata_ts'), proj=_pr), None]
        print('gerak', rows[si]['kode'], json.dumps(_GERAK[1].waktu_log, ensure_ascii=False), flush=True)
    return _GERAK[1]
_GERAK_LUAR = [None, None]   # [si, (peta, peta tanpa label) detik terakhir]: shot yang sedang di-crossfade keluar
def _akhir_gerak(si, nl=False):
    """Shot keluar yang berakhir kontak/rout: tahan keadaan akhirnya.
    Tanpa ini crossfade memakai peta statis dan pasukan yang sudah
    pecah muncul lagi. Gerak yang berakhir di slot = None (statis)."""
    if _GERAK_LUAR[0] != si:
        _lama = list(_GERAK); _G = gerak_shot(si); _GERAK[:] = _lama
        _GERAK_LUAR[:] = [si, None if _G.berakhir_statis else tuple(
            im.resize((TW, TH), Image.LANCZOS) for im in _G.bingkai(rows[si]['vo']['durasi_dtk']))]
    return _GERAK_LUAR[1] and _GERAK_LUAR[1][1 if nl else 0]
def _var_gerak(si, nl=False):
    """Varian peta shot aktif pada CUR['lt']; None = pakai varian statis
    terkunci (shot lain, tanpa gerak, atau gerak sudah selesai)."""
    if si not in GERAK_FILE: return None
    if si == CUR['si'] - 1: return _akhir_gerak(si, nl)
    if si != CUR['si']: return None
    _G, lt = gerak_shot(si), CUR['lt']
    if _G.selesai(lt): return None
    if _GERAK[2] is None or _GERAK[2][0] != lt:
        _GERAK[2] = (lt,) + tuple(im.resize((TW, TH), Image.LANCZOS) for im in _G.bingkai(lt))
    return _GERAK[2][2 if nl else 1]
def map_crop(si, nl_only=False):
    v = _var_gerak(si, nl_only) or ((_var(si, nl=True) or _var(si)) if nl_only else _var(si)); fr = FRAMES[si]   # nl_only: map without baked names (transition duplicate-label fix)
    if not getattr(fr, 'wide', None): return v.resize((MW, MH), Image.LANCZOS), si
    WW, HH, p = fr.wide; sc = v.width / (MW * (1 + 2 * p))
    lt_ = 1e9 if si != CUR['si'] else CUR['lt']; dx, dy = pan_off(si, lt_)
    box = ((p * MW - dx) * sc, (p * MH - dy) * sc, (p * MW - dx + MW) * sc, (p * MH - dy + MH) * sc)
    out = v.crop([int(round(b)) for b in box]).resize((MW, MH), Image.LANCZOS)
    nl = _var_gerak(si, True) or _var(si, nl=True)
    if nl is not None and si == CUR['si'] and si in SLOT_REPORT and si in stills and FIX.get('panel_slots'):
        S = SLOT_REPORT[si]; a = ease_in(CUR['lt'], still_in(si), FADE_PANEL)   # names fade under the still in step with the panel fade (G1/N1)
        if a > 0:
            m_ = PNL['mat'] + 8; R_ = (S['x'] - m_, S['y'] - m_, S['x'] + S['w'] + m_, S['y'] + S['h'] + m_)
            hit = [b for b in baked_boxes(si) if b[2] + dx > R_[0] and b[0] + dx < R_[2] and b[3] + dy > R_[1] and b[1] + dy < R_[3]]
            if hit:
                nlc = nl.crop([int(round(b)) for b in box]).resize((MW, MH), Image.LANCZOS)
                msk = Image.new('L', (MW, MH), 0); dm = ImageDraw.Draw(msk)
                for b in hit: dm.rectangle([b[0] + dx - 6, b[1] + dy - 6, b[2] + dx + 6, b[3] + dy + 6], fill=int(255 * a))
                msk = msk.filter(ImageFilter.GaussianBlur(6))   # feathered edge: a hard rectangle of no-name map read as a ghost patch beside the still
                out = Image.composite(nlc, out, msk)
    return out, si
def _xy(fr,lon,lat):
    if fr is None: return -1e6,-1e6   # ONLY_SHOTS debug build: shot not built, its pins/shields fall outside any frame
    x,y=fr.p1(lon,lat); w=getattr(fr,'wide',None)
    if w: WW,HH,p=w; return x/WW*MW*(1+2*p)-p*MW, y/HH*MH*(1+2*p)-p*MH
    return x/R.W*MW,y/R.H*MH
def screen_xy(lon,lat,cam,shift,settled=False):
    si=shift; x,y=_xy(FRAMES[si],lon,lat)
    if settled: return x,y   # layout/gate geometry: no pan, no transition interpolation (those depend on CUR and made event boxes wrong)
    dx,dy=pan_off(si,CUR['lt'] if si==CUR['si'] else 1e9); x+=dx; y+=dy
    if si>0 and si==CUR['si'] and CUR['lt']<1.6 and not SHOTS[si].get('world') and not _cut_bersih(SHOTS[si-1], SHOTS[si]):
        px,py=_xy(FRAMES[si-1],lon,lat); pdx,pdy=pan_off(si-1,1e9); px+=pdx; py+=pdy; u=smoother(CUR['lt']/1.6)
        return px+(x-px)*u,py+(y-py)*u
    return x,y

N=int(round(DUR*FPS)); _sf=[float(x) for x in os.environ.get('SHEET_FRACS','0.62').split(',')]; sheet_idx={int((r['offset_lokal_dtk']+r['vo']['durasi_dtk']*_f)*FPS):r['kode'] for r in rows for _f in _sf}   # SHEET_FRACS=0.1,0.5,0.9 samples several moments per shot (selingan checks)
sheet=[]
QC_PIXEL_SAMPEL={}   # kode -> dict(frame,level,furniture,label_rects) frame sampel ep2 untuk gate piksel lane B
sel=set()
if args.frames: sel|={int(x) for x in args.frames.split(',') if x}
if args.times: sel|={int(round(float(x)*FPS)) for x in args.times.split(',') if x}
if args.stride: sel|=set(range(0,N,args.stride))
if args.sheet_frames: sel|=set(sheet_idx)
proc=None; silent=os.path.join(OUT,'blok%02d-silent.mp4'%BLK)
if not sel and not args.no_video:
    proc=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
     '-an','-c:v','libx264','-pix_fmt','yuv420p','-crf','17','-preset','veryfast',silent],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
if args.gate:
    sel|={int(round((rows[k]['offset_lokal_dtk']+rows[k]['vo']['durasi_dtk']*0.85)*FPS)) for k in range(len(rows)) if not SHOTS[k].get('world')}
_times=sorted(sel) if sel else range(N)
# ---- still panel slots (fix panel_slots): deterministic, size 560x315 default, shrink stepwise, never over events
PNL = dict(CFG.get('panel', {}))
PNL = {**dict(w=560, h=315, x=24, margin_bottom=18, min_w=440, step_w=40, war_min_w=320, war_margin_px=12, slot_margin_px=24, top_y=58, right_margin=24, mat=10,
              slots=['left-bottom', 'right-bottom', 'left-top', 'right-top'], pan_start_s=2.4, pan_max_frac_mw=0.10, pan_max_shift_px=220, pan_min_T_s=1.0, still_in_pan_frac=0.5, still_in_s=2.4), **PNL}
SLOT_REPORT = {}
# F1 (review Code separuh-1 2026-12-20): rail names derived from a pin name went
# through str.title() above (line ~275), turning "ALEXIOS III'S CAMP" into
# "Alexios Iii'S Camp" and "EMPIRE OF TREBIZOND" into "Empire Of Trebizond".
# Recompute pin-derived entries with panel_gate.rail_name (Roman numerals
# all-caps, possessive 's and function words lower-case). Caption/config rail
# names are authored text and stay verbatim. Done here, after the CUR={}
# marker, so the map-variant cache key (source slice before CUR) is unchanged.
from mapstyle.panel_gate import rail_name as _rail_name
_cfg_names = len(CFG.get('rail', {}).get('names') or [])
for _i, _sh in enumerate(SHOTS):
    if _i >= _cfg_names and not _sh.get('caption') and _sh.get('pins'):
        REL_NAMES[_i] = _rail_name(_sh['pins'][0][0])
COMPASS = {**dict(box=[MW - 92, 8, MW - 10, 90], r=30, margin_top=0), **CFG.get('compass', {})}
from mapstyle.visual_gate import LEG_KIND, LEG_DATA_WORDS, leg_kind as _vg_leg_kind, leg_drawn as _vg_leg_drawn, legend_violations as _vg_legend_violations, cover_crop_box as _vg_cover_crop_box, card_lines as _vg_card_lines
_SHK=None
def shield_leg_label(shields):
    """legend text per shield kind (Skipper 2026-12-18): state shield sits on a capital, army shield follows an army; data/shield-kinds.json"""
    global _SHK
    if _SHK is None:
        _p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'data','shield-kinds.json')
        _SHK=set(json.load(open(_p,encoding='utf-8'))['negara']) if os.path.exists(_p) else set()
    _k={('state' if x[0] in _SHK else 'army') for x in shields}
    return 'State shield (capital)' if _k=={'state'} else 'Army shield' if _k=={'army'} else 'State / army shield'
def leg_kind(txt): return _vg_leg_kind(txt)
def leg_symbol(d,frame_,x,y,kind,col):
    """small legend symbol at (x,y)=left/centre of the row; real colour and opacity of what the map draws"""
    cream=(246,239,222); mix=lambda c,a:tuple(int(cream[i]*(1-a)+c[i]*a) for i in range(3))
    if kind in('event_wash','wash'): d.rectangle([x,y-5,x+16,y+5],fill=mix(col,0.55)+(255,),outline=tuple(int(v*0.45) for v in col)+(255,))
    elif kind=='vassal': d.rectangle([x,y-5,x+16,y+5],fill=mix(col,0.35)+(255,),outline=tuple(int(v*0.45) for v in col)+(255,))
    elif kind=='other_wash':
        d.rectangle([x,y-5,x+7,y+5],fill=mix((110,140,70),0.26)+(255,),outline=(150,130,100,255)); d.rectangle([x+9,y-5,x+16,y+5],fill=mix((160,100,140),0.26)+(255,),outline=(150,130,100,255))
    elif kind=='shield':
        sh=shield_img(tuple(col),(252,242,222),'cross').resize((12,15),Image.LANCZOS); frame_.paste(sh,(x+2,y-8),sh)
    elif kind=='hatch':
        hc=tuple(int(v*0.7) for v in col); _t=Image.new('RGBA',(17,11),cream+(255,)); _td=ImageDraw.Draw(_t)
        for k in range(-10,24,4): _td.line([(k,10),(k+10,0)],fill=hc+(255,),width=1)
        _td.rectangle([0,0,16,10],outline=hc+(255,)); frame_.paste(_t,(x,y-5))
    elif kind=='block': d.rectangle([x+1,y-4,x+15,y+4],fill=col+(255,),outline=INK+(255,))
    elif kind=='cog':   # nave latina silhouette, same shape language as the map fleet symbol
        d.polygon([(x+1,y+5),(x+15,y+5),(x+12,y+1),(x+4,y+1)],fill=INK+(255,)); d.line([x+8,y+1,x+8,y-6],fill=INK+(255,),width=1); d.polygon([(x+8,y-6),(x+14,y-1),(x+8,y-1)],fill=INK+(255,))
    elif kind=='siege':   # siege arc + contact X, as drawn on the map
        d.arc([x+1,y-6,x+15,y+6],start=95,end=265,fill=(150,20,40,255),width=2); d.line([x+9,y-3,x+15,y+3],fill=(200,25,35,255),width=2); d.line([x+15,y-3,x+9,y+3],fill=(200,25,35,255),width=2)
    elif kind=='route':
        rc=tuple(CFG['route_style']['_default']['color'])
        for k in(0,7): d.line([(x+k,y),(x+k+4,y)],fill=rc+(255,),width=2)
        d.polygon([(x+17,y),(x+12,y-4),(x+12,y+4)],fill=rc+(255,))
    else:   # pin: ring + dot
        d.ellipse([x+3,y-6,x+15,y+6],outline=col+(255,),width=2); d.ellipse([x+7,y-2,x+11,y+2],fill=col+(255,))
LEG_LABELS={'event_wash':'Event realm','vassal':'Its vassals','other_wash':'Other realms','wash':'Realm colour','hatch':'Disputed land','route':'Route','pin':'Event place','block':'Army block','shield':'City shield','cog':'Venetian fleet','siege':'Siege marker'}
def leg_drawn(s_,kind): return _vg_leg_drawn(s_,kind,shot_level(s_))
def legend_rows(si):
    """Sanitised legend [(kind,label)]: no data-sheet text (debt/price/party...), only symbols drawn,
    no duplicate kinds, shield = state (capital) / army. War maps draw NO realm wash
    (war_v18 dens=0), so a war legend never carries a wash row (review v2 G8)."""
    s_=SHOTS[si]
    if s_.get('world'): return []
    out=[]; seen=set()
    for txt in (s_.get('legend') or []):
        low=str(txt).lower()
        from mapstyle import visual_gate as _VG3
        if _VG3.legend_data_word(txt,LEG_DATA_WORDS): continue
        kind=leg_kind(txt)
        if kind is None or kind in seen or not leg_drawn(s_,kind): continue
        seen.add(kind)
        out.append((kind, shield_leg_label(s_['shields']) if (kind=='shield' and s_.get('shields')) else LEG_LABELS.get(kind,txt)))
    if not out and FIX.get('auto_legend') and not s_.get('world'):
        if TERR and leg_drawn(s_,'wash') and s_.get('act'): out+=[('event_wash',LEG_LABELS['event_wash']),('vassal',LEG_LABELS['vassal'])]+([] if (shot_level(s_)=='region' and CFG.get('legend',{}).get('symbols',{}).get('region_drops_other_wash')) else [('other_wash',LEG_LABELS['other_wash'])])   # no act = no event wash drawn (B13-15 TODAY: legend explained a teal wash that is not on the map)
        if s_.get('shields'): out.append(('shield',shield_leg_label(s_['shields'])))
        elif s_.get('hatch') or s_.get('zara'): out.append(('hatch',LEG_LABELS['hatch']))
        elif s_.get('routes') or s_.get('route'): out.append(('route',LEG_LABELS['route']))
        elif s_.get('war'): out.append(('block',LEG_LABELS['block']))   # war auto legend explains the army blocks, not a wash that is not drawn
        elif s_.get('pins'): out.append(('pin',LEG_LABELS['pin']))
        elif leg_drawn(s_,'wash'): out.append(('wash',LEG_LABELS['wash']))
    maxr=CFG.get('legend',{}).get('max_rows',3)
    if len(out)>maxr:
        keep=out[:maxr]
        sh=[r for r in out if r[0]=='shield']
        if sh and not any(r[0]=='shield' for r in keep): keep[-1]=sh[0]   # shield row never pushed out
        out=keep
    return out
def draw_compass(d):
    cx, cy = (COMPASS['box'][0] + COMPASS['box'][2]) // 2, (COMPASS['box'][1] + COMPASS['box'][3]) // 2 + 6; r = COMPASS['r']
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK + (200,), width=2, fill=(246, 239, 222, 150))
    d.polygon([(cx, cy - r + 3), (cx - 7, cy), (cx + 7, cy)], fill=INK + (235,))          # north arrow
    d.polygon([(cx, cy + r - 3), (cx - 7, cy), (cx + 7, cy)], fill=(246, 239, 222, 235), outline=INK + (235,))
    d.line([cx - r + 4, cy, cx + r - 4, cy], fill=INK + (160,), width=1)
    f = font(14, True); tw = d.textlength('N', font=f); d.text((cx - tw / 2, cy - r - 20), 'N', font=f, fill=INK + (255,))
def _seg_pts(pts, step=8):
    out = []
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) // step))
        out += [(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n) for k in range(n + 1)]
    return out
def war_spec(si):
    """army-animation spec of a shot (None when the shot has no animated platoons)"""
    s_=SHOTS[si]
    if shot_level(s_) not in ('war','micro') or not s_.get('war'): return None   # animasi pasukan micro ber-spec war (2026-12-22), micro tanpa banner unit terkunci 13:45
    import mapstyle.war_anim as _WA
    if not _WA.has_anim(s_): return None
    if si not in WAR_ANIM: WAR_ANIM[si]=_WA.spec(s_['war'],pasukan=_pasukan_cfg(s_))
    return WAR_ANIM[si]
def event_boxes(si, war=True, lt=None, tagged=False):
    """screen-space rects (x0,y0,x1,y1) of everything the shot draws on the map, with the same
    edge clamps the drawing code applies (so still-slot avoidance matches the frame).
    lt=None: settled camera. lt=<seconds>: camera at that moment of the shot, transition
    interpolation included (review Code 2026-12-19: settled-only boxes let the panel cover
    the subject while the camera was still moving in the opening seconds).
    tagged=True: [(kind, rect)] for the T1 hard/soft split (mapstyle/panel_gate.py):
    pin/shield/route/route_head/gather/siege/contact/forbid/war_* are HARD (the still
    panel must never cover them); pin_label/route_label/compass/data_sheet are SOFT.
    Untagged output is byte-identical to before the split, so the existing slot
    passes choose exactly as they did; only the siege box is precise when tagged
    (arc polyline + contact X instead of the +-62 square, whose empty corners
    forced needless panel shrink)."""
    s_ = SHOTS[si]; boxes = []
    if s_.get('world'):   # world pin dots + tags are subject too: the still panel must not cover them (B5-12 MONGOLS under the panel)
        from mapstyle.visual_gate import place_tag as _pt
        _pts=[]
        for nama, lon, lat, col, side in s_.get('pins', []):
            RX=[1,.9986,.9954,.99,.9822,.973,.96,.9427,.9216,.8962,.8679,.835,.7986,.7597,.7186,.6732,.6213,.5722,.5322]
            RY=[0,.062,.124,.186,.248,.31,.372,.434,.4958,.5571,.6176,.6769,.7346,.7903,.8435,.8936,.9394,.9761,1]
            a=abs(lat); ii=min(int(a//5),17); f=(a-ii*5)/5
            rx=RX[ii]*(1-f)+RX[ii+1]*f; ry=RY[ii]*(1-f)+RY[ii+1]*f
            px=MW/2+0.8487*math.radians(lon)*rx*(MW/(2*0.8487*math.pi))*1.02
            py=MH/2-1.3523*ry*(MH/(2*1.3523))*0.92
            _pts.append((nama,px,py,col,side))
        _obs=[(px-11,py-11,px+11,py+11) for _n,px,py,_c,_s in _pts]+[(8,6,215,60)]; _pl=[]
        for nama,px,py,col,side in _pts:
            lab=label(nama,col); lx,ly,_mv=_pt(px,py,lab.width,lab.height,side,MW,MH,obstacles=_obs,placed=_pl,r=7)
            boxes.append(('pin',(px-11,py-11,px+11,py+11))); boxes.append(('pin_label',(lx,ly,lx+lab.width,ly+lab.height)))
            _pl.append((lx-4,ly-3,lx+lab.width+4,ly+lab.height+3))
        return boxes if tagged else [b for _k,b in boxes]
    if lt is None:
        def XY(lo, la): return screen_xy(lo, la, s_['cam'], si, settled=True)
    else:
        def XY(lo, la, _lt=lt):
            _c=(CUR['si'],CUR['lt']); CUR['si']=si; CUR['lt']=_lt
            try: return screen_xy(lo, la, s_['cam'], si)
            finally: CUR['si'],CUR['lt']=_c
    for nama, lon, lat, col, side in s_.get('pins', []):
        x, y = XY(lon, lat); x = min(max(x, 18), MW - 18); y = min(max(y, 18), MH - 18)
        r = 16
        _rk = 30 if nama in s_.get('pin_kota', ()) else r   # cincin peristiwa mengelilingi kastil kota penting, bukan titik kedua
        boxes.append(('pin',(x - _rk, y - _rk, x + _rk, y + _rk)))
        if _label_hierarki_on():   # peristiwa opsi C: label langsung di titik = subjek keras keep-out panel still
            if nama in (s_.get('pin_kota_info') or {}):
                boxes.append(('label_peristiwa',_event_kota_box(x,y,s_['pin_kota_info'][nama],_label_skala(s_)))); continue   # nomor 3: keep-out label tunggal nama kota + tahun
            boxes.append(('label_peristiwa',_peristiwa_box(x,y,nama,_label_skala(s_),_event_skala(s_)))); continue
        lab = label(nama, col)
        lx = int(x + r + 12) if side == 'r' else int(x - r - 12 - lab.width)
        lx = min(max(lx, 4), MW - lab.width - 4); ly = int(min(max(y - lab.height / 2, 4), MH - lab.height - 4))
        boxes.append(('pin_label',(lx, ly, lx + lab.width, ly + lab.height)))
    for nama, lon, lat, (c1, c2), emb in s_.get('shields', []):
        x, y = XY(lon, lat)
        if nama in s_.get('shield_attach', ()):
            y += SHIELD_DY; x = min(max(x, 21), MW - 21); y = min(max(y, 25), MH - 25)
            boxes.append(('shield',(x - 17, y - 21, x + 17, y + 21))); continue
        tw = len(nama) * 8 + 10
        x = min(max(x, max(17, tw / 2) + 4), MW - max(17, tw / 2) - 4); y = min(max(y, 25), MH - 46)
        boxes.append(('shield',(x - max(17, tw / 2), y - 21, x + max(17, tw / 2), y + 40)))
    for kind, pts in ([s_['route']] if s_.get('route') else []) + list(s_.get('routes', [])):
        sp = [XY(lo, la) for lo, la in pts]; _seg=_seg_pts(sp)
        for _i,(x, y) in enumerate(_seg): boxes.append((('route_head' if _i==len(_seg)-1 else 'route'),(x - 16, y - 16, x + 16, y + 16)))   # 16 px: covers the arrow head, not just the dashed line; head tagged apart so the gate can name it
    for lo, la in s_.get('gather', []):
        x, y = XY(lo, la); boxes.append(('gather',(x - 10, y - 10, x + 10, y + 10)))
    if s_.get('siege'):
        x, y = XY(*s_.get('siege_at', ZARA))
        if tagged:   # precise: west arc (r=58, 95..265 deg, as drawn) + contact X (r=17); the +-62 square's corners are empty map
            for _a in range(95,266,10):
                _x,_y=x+58*math.cos(math.radians(_a)),y+58*math.sin(math.radians(_a)); boxes.append(('siege',(_x-10,_y-10,_x+10,_y+10)))
            boxes.append(('contact',(x-24,y-24,x+24,y+24)))
        else:
            boxes.append(('siege',(x - 62, y - 62, x + 62, y + 62)))
    if s_.get('contact_x'):
        x, y = XY(*s_['contact_x']); boxes.append(('contact',(x - 24, y - 24, x + 24, y + 24)))
    if s_.get('forbid'):
        x, y = XY(*s_.get('forbid_at', (12.49, 41.89))); boxes.append(('forbid',(x - 24, y - 24, x + 24, y + 24)))
    if s_.get('route_label'):
        x, y = XY(s_['route_label']['lon'], s_['route_label']['lat'])
        if _label_hierarki_on():
            _sk=_label_skala(s_); _pas=_pasukan_font_skala(s_); _rb=_route_label_box(x,y,s_['route_label']['text'],_sk,_pas); _rb=(min(max(_rb[0],4),MW-(_rb[2]-_rb[0])-4),min(max(_rb[1],4),MH-(_rb[3]-_rb[1])-4),0,0); _rb=(_rb[0],_rb[1],_rb[0]+(_route_label_box(0,0,s_['route_label']['text'],_sk,_pas)[2]),_rb[1]+26*_sk*_pas)
            boxes.append(('route_label',_rb))
        else:
            lab = label(s_['route_label']['text'], tuple(s_['route_label']['color']))
            x = min(max(x, 4), MW - lab.width - 4); y = min(max(y, 4), MH - lab.height - 4)
            boxes.append(('route_label',(x, y, x + lab.width, y + lab.height)))
    if war and shot_level(s_) in ('war','micro') and s_.get('war'):
        import mapstyle.war_anim as _WA
        boxes += [('war_static',b) for b in _WA.static_boxes(s_['war'], lambda lo, la: XY(lo, la), pasukan=_pasukan_cfg(s_))]
    _sp = war_spec(si) if war else None
    if _sp:   # platoons (whole path), war arrows and contact X: a still never covers the troops/contact
        import mapstyle.war_anim as _WA
        boxes += [('war_anim',b) for b in _WA.footprint(_sp, lambda lo, la: XY(lo, la))]
    if FIX.get('compass'): boxes.append(('compass',tuple(COMPASS['box'])))
    if s_.get('data_sheet'): boxes.append(('data_sheet',tuple(CFG.get('data_sheet', {}).get('box', [24, 72, 464, 332]))))
    boxes=[(k,b) for k,b in boxes if b[2] > 0 and b[0] < MW and b[3] > 0 and b[1] < MH]
    return boxes if tagged else [b for _k,b in boxes]
def slot_rect(name, w, h):
    if name.startswith('left'): x = PNL['x']
    elif name.startswith('right'): x = MW - PNL['right_margin'] - w
    else: x = (MW - w) // 2
    if name.endswith('bottom'): y = MH - PNL['margin_bottom'] - h
    elif name.endswith('middle'): y = (MH - h) // 2
    else: y = PNL['top_y']
    return int(x), int(y)
def baked_boxes(si):
    g = next((g_ for g_ in gate_region if g_.get('shot') == rows[si]['kode']), None); out = []
    if not g or not g.get('baked'): return out
    w = g.get('wide'); WW, HH, p = (w if w else (R.W, R.H, 0.0))
    for x0, y0, x1, y1 in g['baked']:
        f = lambda x, y: (x / WW * MW * (1 + 2 * p) - p * MW, y / HH * MH * (1 + 2 * p) - p * MH)
        a_, b_ = f(x0, y0); c_, d_ = f(x1, y1); out.append((a_, b_, c_, d_))
    return out
def _ov(R_, boxes):
    return sum(max(0, min(R_[2], b[2]) - max(R_[0], b[0])) * max(0, min(R_[3], b[3]) - max(R_[1], b[1])) for b in boxes)
def choose_slot(si):
    if si in SLOT_REPORT: return SLOT_REPORT[si]
    from mapstyle import visual_gate as _VG
    PAN_ON[0] = False
    try: ev = event_boxes(si) + [b for _lt in (0.0, 0.8, 1.6) for b in event_boxes(si, lt=_lt)]   # subject while the camera still moves, not only settled
    finally: PAN_ON[0] = True
    fixed = ([tuple(COMPASS['box'])] if FIX.get('compass') else []) + [(12, 10, 230, 56)]   # year plate top-left is drawn over the map too
    if SHOTS[si].get('data_sheet'): fixed.append(tuple(CFG.get('data_sheet', {}).get('box', [24, 72, 464, 332])))
    ev = [b for b in ev if b not in fixed]
    PAN_ON[0] = False
    try: evnw = [b for b in event_boxes(si, war=False) + [b for _lt in (0.0, 0.8, 1.6) for b in event_boxes(si, war=False, lt=_lt)] if b not in fixed]
    finally: PAN_ON[0] = True
    warb = [b for b in ev if b not in evnw]   # platoons / arrows / contact X: the still box is on screen from t=0, so it must clear them over the whole pan sweep
    baked = baked_boxes(si) if FIX.get('still_pan') else []
    moving = evnw + [b for b in baked if b[2] > 0 and b[0] < MW]
    m = PNL['slot_margin_px']; mat = PNL['mat']; best = None; w = PNL['w']
    can_pan = FIX.get('still_pan') and getattr(FRAMES[si], 'wide', None)
    maxdx = min(PNL['pan_max_shift_px'], (FRAMES[si].wide[2] * MW) if can_pan else 0)
    ev = evnw
    _passes = [(moving, False, ev, False, warb), (ev, True, ev, False, warb)]
    if warb: _passes += [(evnw + [b for b in baked if b[2] > 0 and b[0] < MW], False, evnw, True, []), (evnw, True, evnw, True, [])]   # no free slot: the whole still panel enters after the contact X (war_delay), last resort only
    for moving, relaxed, ev, delay, wb in _passes:   # strict over every size first (names must stay readable), only then relaxed at full size
     w = PNL['w']
     while w >= _VG.panel_floor(shot_level(SHOTS[si]), PNL):   # 560 default, shrink stepwise; floor 440 ordinary / 320 war only (review Code 2026-12-19)
        h = int(round(w * 9 / 16)); cands = []
        for k, nm in enumerate(_VG.slot_names(PNL)):   # edge fallbacks before shrinking; centre slots never (panel would cover the map centre)
            x, y = slot_rect(nm, w, h); Rr = (x - mat - m, y - mat - m, x + w + mat + m, y + h + mat + m)
            if _ov(Rr, fixed): continue
            _wm = PNL['war_margin_px'] - m; Rw = (Rr[0] - _wm, Rr[1] - _wm, Rr[2] + _wm, Rr[3] + _wm)   # troops get their own (smaller) safety margin
            if _ov(Rw, wb) > 0: continue   # troops at their unshifted position (box is on screen from t=0)
            if _ov(Rr, moving) == 0: cands.append((0, k, nm, x, y, 0.0)); continue
            if not can_pan: continue
            band = [b for b in moving if b[3] > Rr[1] and b[1] < Rr[3] and b[2] > 0 and b[0] < MW]
            if nm.startswith('left'): dx = max(0.0, Rr[2] - min(b[0] for b in band)) if band else 0.0
            else: dx = min(0.0, Rr[0] - max(b[2] for b in band)) if band else 0.0
            if abs(dx) > maxdx: continue
            if _ov(Rw, [(b[0] + min(0.0, dx), b[1], b[2] + max(0.0, dx), b[3]) for b in wb]) > 0: continue   # troops must stay clear for every map shift 0..dx (box shows from t=0)
            sh = [(b[0] + dx, b[1], b[2] + dx, b[3]) for b in ev]
            if any(b[0] < 4 or b[2] > MW - 4 for b in sh): continue
            if any(0 <= b[0] and b[2] <= MW and (b[0] + dx < 0 or b[2] + dx > MW) for b in baked): continue   # pan must not push a baked name off the map edge (MARSEILLE cut to MARSEIL, B16-15 review v3 N6)
            if _ov(Rr, [(b[0] + dx, b[1], b[2] + dx, b[3]) for b in moving]) > 0 or _ov(tuple(fixed[0]) if fixed else (0, 0, 0, 0), sh) > 0: continue
            cands.append((abs(dx), k, nm, x, y, dx))
        if cands:
            _, _, nm, x, y, dx = min(cands, key=lambda c: (c[0] > 0, c[0] if c[0] > 0 else 0, c[1]))
            _Rr = (x - mat - m, y - mat - m, x + w + mat + m, y + h + mat + m)
            _fade = [b for b in baked if b[2] + dx > _Rr[0] and b[0] + dx < _Rr[2] and b[3] > _Rr[1] and b[1] < _Rr[3] and b[2] > 0 and b[0] < MW]
            best = dict(slot=nm, w=w, h=h, x=x, y=y, overlap_px=0, pan_dx=round(dx, 1), names_faded=len(_fade), war_delay=delay); break
        if best: break
        w -= PNL['step_w']
     if best: break
    # T1 (review Code separuh-1 2026-12-20, B7-13 Mirebeau): no slot cleared EVERY
    # obstacle, so the old last resort minimised TOTAL overlap and parked the panel
    # on the pin/siege contact/arrow head. Hard subject (pin, contact, arrow+head,
    # shields/troops -- mapstyle/panel_gate.HARD_KINDS, settled camera: the panel
    # fades in at still_in>=2.4 s, after the 1.6 s transition) must clear first;
    # soft boxes (pin label, baked names) may be covered -- labels relocate and
    # baked names fade under the panel. Margin shrinks to mat+8. The panel
    # shrinks below the ordinary floor (to the war floor 320) ONLY when every
    # floor-size slot would cover hard subject -- covering soft labels/names
    # at 440 (they relocate/fade) beats a needlessly small panel. When hard
    # cover at the floor is unavoidable, Skipper's no-cover rule outranks
    # the panel-size floor.
    from mapstyle import panel_gate as _PG
    PAN_ON[0] = False
    try: _tagged = event_boxes(si, tagged=True)
    finally: PAN_ON[0] = True
    _hard = _PG.hard_boxes(_tagged); _soft = _PG.soft_boxes(_tagged) + [b for b in baked if b[2] > 0 and b[0] < MW]
    _floor = _VG.panel_floor(shot_level(SHOTS[si]), PNL)
    if not best:
        for _w_from, _w_to, _pass in ((PNL['w'], _floor, 'hard'), (_floor - PNL['step_w'], 320, 'hard_shrink')):
            if _pass == 'hard_shrink' and not best:
                # floor-size slot that already clears hard (panel+mat, no extra
                # margin): keep the 440 panel, soft cover only -- do not shrink
                _h = int(round(_floor * 9 / 16)); _cand = []
                for _k, _nm in enumerate(_VG.slot_names(PNL)):
                    _x, _y = slot_rect(_nm, _floor, _h); _Rr = (_x - mat, _y - mat, _x + _floor + mat, _y + _h + mat)
                    if _ov(_Rr, fixed) or _ov(_Rr, _hard): continue
                    _cand.append((_ov(_Rr, _soft), _k, _nm, _x, _y))
                if _cand:
                    _sov, _k, _nm, _x, _y = min(_cand)
                    best = dict(slot=_nm, w=_floor, h=_h, x=_x, y=_y, overlap_px=0, pan_dx=0.0, names_faded=0, war_delay=False, slot_pass='hard_floor')
                    break
            w = _w_from
            while w >= _w_to and not best:
                h = int(round(w * 9 / 16)); cands = []
                for k, nm in enumerate(_VG.slot_names(PNL)):
                    x, y = slot_rect(nm, w, h); Rr = (x - mat - 8, y - mat - 8, x + w + mat + 8, y + h + mat + 8)
                    if _ov(Rr, fixed): continue
                    if _ov(Rr, _hard) == 0:
                        cands.append((0, _ov(Rr, _soft), 0.0, k, nm, x, y, 0.0)); continue
                    if not can_pan: continue
                    band = [b for b in _hard if b[3] > Rr[1] and b[1] < Rr[3] and b[2] > 0 and b[0] < MW]
                    if not band: continue
                    dx = max(0.0, Rr[2] - min(b[0] for b in band)) if nm.startswith('left') else min(0.0, Rr[0] - max(b[2] for b in band))
                    if not dx or abs(dx) > maxdx: continue
                    # hard must clear at full pan AND at half pan (panel fades in mid-pan, still_in_pan_frac=0.5)
                    if _ov(Rr, [(b[0] + dx, b[1], b[2] + dx, b[3]) for b in _hard]) > 0: continue
                    if _ov(Rr, [(b[0] + dx / 2, b[1], b[2] + dx / 2, b[3]) for b in _hard]) > 0: continue
                    sh = [(b[0] + dx, b[1], b[2] + dx, b[3]) for b in _hard]
                    if any(b[0] < 4 or b[2] > MW - 4 for b in sh): continue
                    if any(0 <= b[0] and b[2] <= MW and (b[0] + dx < 0 or b[2] + dx > MW) for b in baked): continue   # pan must not push a baked name off the map edge (MARSEILLE)
                    if _ov(tuple(fixed[0]) if fixed else (0, 0, 0, 0), sh) > 0: continue
                    cands.append((1, _ov(Rr, [(b[0] + dx, b[1], b[2] + dx, b[3]) for b in _soft]), abs(dx), k, nm, x, y, dx))
                if cands:
                    _pan, _sov, _adx, _k, nm, x, y, dx = min(cands)
                    _Rr = (x - mat - 8, y - mat - 8, x + w + mat + 8, y + h + mat + 8)
                    _fade = [b for b in baked if b[2] + dx > _Rr[0] and b[0] + dx < _Rr[2] and b[3] > _Rr[1] and b[1] < _Rr[3] and b[2] > 0 and b[0] < MW]
                    best = dict(slot=nm, w=w, h=h, x=x, y=y, overlap_px=0, pan_dx=round(dx, 1), names_faded=len(_fade), war_delay=False, slot_pass=_pass)
                w -= PNL['step_w']
            if best: break
    if not best:
        # last resort: smallest panel, HARD overlap minimised first (never trade a
        # covered contact/pin/arrow-head for a smaller total), then soft.
        w = 320; h = int(round(w * 9 / 16)); cand = []
        for k, nm in enumerate(_VG.slot_names(PNL)):
            x, y = slot_rect(nm, w, h); Rr = (x - mat, y - mat, x + w + mat, y + h + mat)
            cand.append((_ov(Rr, _hard) + _ov(Rr, fixed) * 10, _ov(Rr, _soft), k, nm, x, y))
        _hov, _sov, _k, nm, x, y = min(cand)
        best = dict(slot=nm, w=w, h=h, x=x, y=y, overlap_px=int(_hov), pan_dx=0.0, war_delay=False, slot_pass='last_resort')
    if 'slot_pass' not in best: best['slot_pass'] = 'war_delay' if best.get('war_delay') else 'strict'
    _dx = best.get('pan_dx', 0.0); _Rp = (best['x'] - mat, best['y'] - mat, best['x'] + best['w'] + mat, best['y'] + best['h'] + mat)
    _hk = [b for _kind, b in _tagged if _kind in _PG.HARD_KINDS and not (best.get('war_delay') and _kind in ('war_anim', 'war_static', 'contact'))]
    best['hard_overlap_px'] = int(_ov(_Rp, [(b[0] + _dx, b[1], b[2] + _dx, b[3]) for b in _hk]))
    best['soft_overlap_px'] = int(_ov(_Rp, [(b[0] + _dx, b[1], b[2] + _dx, b[3]) for b in _soft]))
    if best['slot_pass'] in ('hard', 'hard_floor', 'hard_shrink', 'last_resort'):
        print('STILL-SLOT', rows[si]['kode'], best['slot_pass'], best['slot'], best['w'], 'pan', _dx, 'hard_ov', best['hard_overlap_px'], 'soft_ov', best['soft_overlap_px'], flush=True)
    if best['hard_overlap_px'] > 0 and not best.get('war_delay') and not SHOTS[si].get('fullscreen_dur') and not SHOTS[si].get('fullscreen'):   # selingan/fullscreen shots never draw the slot panel
        print('STILL-HARD FAIL', rows[si]['kode'], 'panel covers hard subject by', best['hard_overlap_px'], 'px (slot', best['slot'], best['w'], ')', flush=True)
    if best['pan_dx']:
        T = max(PNL['pan_min_T_s'], (math.pi / 2) * abs(best['pan_dx']) / (PNL['pan_max_frac_mw'] * MW))
        PAN_LT[si] = dict(dx=best['pan_dx'], T=T); best['pan_T_s'] = round(T, 2); best['pan_peak_px_s'] = round((math.pi / 2) * abs(best['pan_dx']) / T, 1)
    SLOT_REPORT[si] = best; return best
def still_in(si):
    # panel terikat kata kunci VO (ep2+, 2026-12-21): panel_start_dtk di data-shot
    # = detik kata kunci disebut; panel tiba di situ, bukan tunggu tetap 2.4 dtk.
    if SHOTS[si].get('panel_start_dtk') is not None:
        t_ = float(SHOTS[si]['panel_start_dtk'])
        if SLOT_REPORT.get(si, {}).get('war_delay'):
            import mapstyle.war_anim as _WA
            t_ = max(t_, _WA.T0 + 3.4)
        return t_
    d = PAN_LT.get(si)
    t_ = (PNL['pan_start_s'] + PNL['still_in_pan_frac'] * d['T']) if d else PNL['still_in_s']
    if SLOT_REPORT.get(si, {}).get('war_delay'):
        import mapstyle.war_anim as _WA
        t_ = max(t_, _WA.T0 + 3.4)   # contact X is fully drawn at T0+3.4
    return t_
for i in _times:
    _qc_furn=None; _qc_lvl=None   # rect furniture frame ini saja (gate piksel)
    t=i/FPS; si=shot_at(t); s=SHOTS[si]; lt=t-rows[si]['offset_lokal_dtk']; CUR['si']=si; CUR['lt']=lt
    if s.get('beats'):   # L8: shot ber-beats -> frame diam per beat (frame_beat); tanpa beats jalur lama identik, modul tidak diimpor
        import frame_beat as _fb
        _vd=max(rows[si]['vo']['durasi_dtk'],1e-6)
        _beat=_fb.beat_aktif(s['beats'],lt/_vd)
        _fr,_sidik,_hit=_fb.ambil_diam(_beat,{'assets_root':BASE,'config':CFG})
        frame=_fr.copy() if _fr.size==(W,H) else _fr.resize((W,H))
        if EP2 and lt<=_vd:   # subtitle ep2 tetap, sama seperti ekor loop lama
            for a,b,lines in cues_for(rows[si]['teks'],_vd):
                if a<=lt<b and lines:
                    from mapstyle.subtitle_plakat import draw_subtitle_plakat as _dsp
                    frame,_qc_sub=_dsp(frame,lines,f'{FD}/Alegreya.ttf')
        if sel: frame.save(os.path.join(OUT,'f%05d.png'%i))
        elif proc: proc.stdin.write(frame.tobytes())
        if i in sheet_idx: sheet.append((sheet_idx[i],frame.resize((512,288))))
        continue
    if FIX.get('panel_slots') and si in stills and s.get('pins'): choose_slot(si)
    cam=cam_at(si,t)
    frame=Image.new('RGB',(W,H),(43,36,29))
    if s.get('world'):
        mp=world.resize((MW,MH),Image.LANCZOS); shift=(0,0,1,1)
        # blend dari taktis Zara ke dunia 2,4 dtk (si=0: no previous shot -- map_crop(-1) would blend in the LAST shot)
        if si>0 and lt<1.6:
            prev,_=map_crop(si-1)
            mp=Image.blend(prev,mp,smoother(lt/1.6))
        _wu=min(max(lt/max(rows[si]['vo']['durasi_dtk'],1),0),1); _wsc=1.035-0.035*_wu   # world shots sat dead still 12-18 s (review v3 N5): a 3.5% settle-zoom over the whole shot, no pan/arc zoom (Skipper zoom economy); pins below follow the same scale
        if _wsc>1.001:
            _ww,_wh=int(MW*_wsc),int(MH*_wsc); mp=mp.resize((_ww,_wh),Image.BILINEAR).crop(((_ww-MW)//2,(_wh-MH)//2,(_ww+MW)//2,(_wh+MH)//2))
        frame.paste(mp,(0,0)); d=ImageDraw.Draw(frame,'RGBA')
        # Zara berwarna, Mesir gelap: titik + label di posisi Robinson kasar
        from mapstyle.visual_gate import place_tag as _place_tag
        _wpts=[]
        for nama,lon,lat,col,side in s['pins']:
            # aproksimasi Robinson dari prolog proj diskala MW/MH
            RX=[1,.9986,.9954,.99,.9822,.973,.96,.9427,.9216,.8962,.8679,.835,.7986,.7597,.7186,.6732,.6213,.5722,.5322]
            RY=[0,.062,.124,.186,.248,.31,.372,.434,.4958,.5571,.6176,.6769,.7346,.7903,.8435,.8936,.9394,.9761,1]
            a=abs(lat); ii=min(int(a//5),17); f=(a-ii*5)/5
            rx=RX[ii]*(1-f)+RX[ii+1]*f; ry=RY[ii]*(1-f)+RY[ii+1]*f
            px=MW/2+0.8487*math.radians(lon)*rx*(MW/(2*0.8487*math.pi))*1.02
            py=MH/2-1.3523*ry*(MH/(2*1.3523))*0.92
            px=MW/2+(px-MW/2)*_wsc; py=MH/2+(py-MH/2)*_wsc   # follow the settle-zoom
            _wpts.append((nama,px,py,col,side))
        _wobs=[(px-11,py-11,px+11,py+11) for _n,px,py,_c,_s in _wpts]+[(8,6,215,60)]; _wplaced=[]   # year badge top-left is an obstacle: no tag under it
        if si in SLOT_REPORT and si in stills and not s.get('fullscreen'):
            _S=SLOT_REPORT[si]; _wobs.append((_S['x']-12,_S['y']-12,_S['x']+_S['w']+12,_S['y']+_S['h']+12))
        for nama,px,py,col,side in _wpts:
            d.ellipse([px-7,py-7,px+7,py+7],fill=col+(255,),outline=CREAM+(255,),width=2)
            lab=label(nama,col)
            # side from data + deconflict vs other tags/pin dots, fully in frame
            # (was: always right of the pin, tags piled up B7-01/B5-12, 2026-12-19)
            lx,ly,_mv=_place_tag(px,py,lab.width,lab.height,side,MW,MH,obstacles=_wobs,placed=_wplaced,r=7)
            if _mv: draw_leader(frame,(px,py),(lx+lab.width/2,ly+lab.height/2),1.6,col,255)
            frame.paste(lab,(lx,ly),lab); _wplaced.append((lx-4,ly-3,lx+lab.width+4,ly+lab.height+3))
            d=ImageDraw.Draw(frame,'RGBA'); d.ellipse([px-7,py-7,px+7,py+7],fill=col+(255,),outline=CREAM+(255,),width=2)
        d=ImageDraw.Draw(frame,'RGBA')
    else:
        mp,shift=map_crop(si)
        # drift sangat pelan dalam shot (<=1,5%, tidak dihitung gerakan)
        _du=min(lt/max(rows[si]['vo']['durasi_dtk'],1),1); _sc=1.015-0.015*_du
        _cw,_ch=int(MW/_sc),int(MH/_sc)
        mp=mp.crop(((MW-_cw)//2,(MH-_ch)//2,(MW+_cw)//2,(MH+_ch)//2)).resize((MW,MH),Image.BILINEAR)
        if si>0 and lt<1.6 and not SHOTS[si-1].get('world') and not _cut_bersih(SHOTS[si-1], s):   # war<->micro cut bersih tanpa blend; sambungan lain crossfade 1,6 dtk apa adanya
            _cur_names={str(_p_[0]).upper() for _p_ in s.get('pins',[])}|{str(_p_[0]).upper() for _p_ in s.get('shields',[])}
            _prev_pins={str(_p_[0]).upper() for _p_ in SHOTS[si-1].get('pins',[])}
            _city_names={str(_c_[0]).upper() for _c_ in CITIES}
            _dup_names=(_cur_names & _city_names) - _prev_pins   # e.g. CAIRO: baked city label on the previous map + pin tag on this shot = doubled during the blend
            prev,_=map_crop(si-1); u=smoother(lt/1.6)
            _bb=baked_boxes(si-1)
            if _bb or _dup_names:   # G5 (2026-12-19): during the 1.6 s camera blend BOTH maps' baked realm/city labels show at different places/sizes (ENGLAND ENGLAND, HRE HRE, GREAT JIN GREAT JIN at lt~1.1). Fade every baked label of the previous map out fast (gone by lt 0.9); the current map's labels arrive with the crossfade. Supersedes the dup-city-only mask (CAIRO case included).
                _nl,_=map_crop(si-1, nl_only=True); _msk=Image.new('L',(MW,MH),0); _dm=ImageDraw.Draw(_msk)
                _pdx,_pdy=pan_off(si-1,1e9)   # prev crop is taken at end-of-shot pan; settled coords alone missed the label by the pan offset
                _fill=int(255*smoother(min(lt/0.5,1)))   # prev baked names gone by lt 0.5 (was 0.9: GEORGIA ghost under the TBILISI tag at lt 0.35, B9-08 review v3 N6)
                for b in _bb: _dm.rectangle([b[0]+_pdx-8,b[1]+_pdy-8,b[2]+_pdx+8,b[3]+_pdy+8],fill=_fill)
                if not _bb:
                    for _cn,_clo,_cla in CITIES:
                        if str(_cn).upper() not in _dup_names: continue
                        _bx,_by=screen_xy(_clo,_cla,SHOTS[si-1]['cam'],si-1,settled=True); _bx+=_pdx; _by+=_pdy
                        _dm.rectangle([_bx-170,_by-20,_bx+170,_by+20],fill=_fill)
                prev=Image.composite(_nl,prev,_msk.filter(ImageFilter.GaussianBlur(6)))
            pc,cc=SHOTS[si-1]['cam'],s['cam']
            # skala prev relatif cur + geser pusat (derajat -> px layar cur)
            k=(pc[2]/cc[2])**u  # >1 bila zoom masuk: prev membesar menuju cur
            dx=(pc[0]-cc[0])/cc[2]*MW*u; dy=-(pc[1]-cc[1])/(cc[2]*math.cos(math.radians(40))*MH/MW)*MH*u
            # affine inverse: layar -> prev
            a=1/k; cx0,cy0=MW/2,MH/2
            _aff=(a,0,cx0-a*(cx0+dx),0,a,cy0-a*(cy0+dy))
            warped=prev.transform((MW,MH),Image.AFFINE,_aff,resample=Image.BILINEAR,fillcolor=(238,229,208))
            # camera jump far enough that the previous map leaves the screen: where it is gone, show the new map (soft edge), never an empty paper frame (Kowalski M8: blank ~0.5 s at the 1199->1200 jump)
            _cov=Image.new('L',(MW,MH),255).transform((MW,MH),Image.AFFINE,_aff,resample=Image.BILINEAR,fillcolor=0).filter(ImageFilter.GaussianBlur(max(24,int(54*QC_SCALE)))).point(lambda v:max(0,v-90)*255//165)   # erode: prev map fades out before its own edge, no coverage seam
            warped=Image.composite(warped,mp,_cov)
            mp=Image.blend(warped,mp,smoother(min(max(lt/1.6,0),1)))   # crossfade from lt=0 through the whole move (review v3: a delayed start left the prev map owning the frame at lt 0.55 -- vertical coverage seam B21-12, baked label at ghost strength B18-08); holding the warped prev map left its coverage rectangle visible as a bright ghost patch (B3-04 etc., 2026-12-19)
        frame.paste(mp,(0,0)); d=ImageDraw.Draw(frame,'RGBA')
        # rute (one or several arrows; style/timing per kind from config route_style, per-shot override route_timing)
        for _ri,(kind,pts) in enumerate(([s['route']] if s.get('route') else [])+list(s.get('routes',[]))):
            RS=CFG['route_style'].get(kind,CFG['route_style']['_default']); rt=(s.get('route_timing') or RS['timing']) if _ri==0 else RS['timing']
            prog=smoother(min(max((lt-rt[0])/rt[1],0),1))
            col=tuple(RS['color'])
            draw_route(d,pts,cam,shift,prog,col,dashed=bool(RS.get('dashed')),width=RS['width'])   # route_style kind 'flow' (money, goods, tribute): dashed, not a troop arrow
        if shot_level(s) in ('war','micro') and s.get('war'):   # army animation (Pillow, per frame): blocks with 'path' move, arrows grow, contact X, one side breaks; static war/micro shots skip this
            import mapstyle.war_anim as _WA
            if _WA.has_anim(s) and si not in GERAK_FILE:   # generatif: blok titik terkunci digerakkan mapstyle/movement.py di map_crop, bukan kotak ep1
                if si not in WAR_ANIM: WAR_ANIM[si]=_WA.spec(s['war'],pasukan=_pasukan_cfg(s))
                _reg=frame.crop((0,0,MW,MH)); frame.paste(_WA.draw(_reg,WAR_ANIM[si],lt,lambda lo,la: ((lambda p:(MW/2+(p[0]-MW/2)*_sc, MH/2+(p[1]-MH/2)*_sc))(screen_xy(lo,la,cam,si)))),(0,0))   # units follow the same slow drift/zoom (_sc) as the map crop; d=ImageDraw.Draw(frame,'RGBA')
        if s.get('route_label'):
            RL=s['route_label']; ex,ey=screen_xy(RL['lon'],RL['lat'],cam,shift)
            if _label_hierarki_on():   # label rute/pasukan ep2+: teks kecil warna faksi, tanpa tag sobek
                _sk=_label_skala(s); _pas=_pasukan_font_skala(s); _rb=_route_label_box(ex,ey,RL['text'],_sk,_pas); ex=min(max(ex,4),MW-(_rb[2]-_rb[0])-4); ey=min(max(ey,4),MH-30*_sk*_pas)
                d.text((ex+4*_sk,ey+13*_sk*_pas),RL['text'],font=map_font(17*_sk*_pas,True),fill=tuple(RL['color'])+(255,),anchor='lm',stroke_width=max(1,round(3*_sk)),stroke_fill=PAPER+(235,))   # label rute/pasukan region 0,75x font opsi C 1,30x terkunci 19:19, tactical/war 1,0x
            else:
                lab=label(RL['text'],tuple(RL['color']))
                ex=min(max(ex,4),MW-lab.width-4); ey=min(max(ey,4),MH-lab.height-4)   # clamp: route label never cut by the frame edge
                frame.paste(lab,(int(ex),int(ey)),lab)
            d=ImageDraw.Draw(frame,'RGBA')
        if s.get('gather'):
            cx,cy=screen_xy(*s.get('gather_to',(4.3,48.7)),cam,shift)
            for k,(lon,lat) in enumerate(s['gather']):
                gx,gy=screen_xy(lon,lat,cam,shift); u=smoother(min(max((lt-0.4-k*0.35)/1.4,0),1))
                x=gx+(cx-gx)*u*0.75; y=gy+(cy-gy)*u*0.75
                d.ellipse([x-6,y-6,x+6,y+6],fill=(150,20,40,255),outline=CREAM+(255,),width=2)
        _cg=s.get('cogs_at',[(12.05,45.28),(12.55,45.30),(12.30,45.18)])
        if s.get('cogs') and VSYM['enabled']:   # one symbol for the fleet, at the centroid of the old cogs; shots with a VENICE pin get it beside the pin instead (below)
            if not any(str(p_[0]).upper() in VSYM['names'] for p_ in s.get('pins',[])):
                _clo=sum(c_[0] for c_ in _cg)/len(_cg); _cla=sum(c_[1] for c_ in _cg)/len(_cg); _b=VS.badge(VSYM['width_px']); _jc=_jac(_clo,_cla,cam,shift,si)
                if (si,'_cogs') not in SYM_POS:   # pick the water spot once per shot (lon/lat offset from the cogs centroid)
                    _g0=np.array(screen_xy(_clo,_cla,cam,shift)); _pick=None
                    for _rr_ in (0,25,50,80,120,170):
                        for _ang in ([0] if _rr_==0 else range(0,360,20)):
                            _ox,_oy=_rr_*math.cos(math.radians(_ang)),_rr_*math.sin(math.radians(_ang))
                            if sea_frac(si,_g0[0]+_ox,_g0[1]+_oy,_b.width*0.55,_jc)==0.0: _pick=(_ox,_oy); break
                        if _pick: break
                    SYM_POS[(si,'_cogs')]=np.linalg.solve(_jc[3],np.array(_pick,float)) if (_pick and _jc is not None) else (np.zeros(2) if _jc is None else None)
                    SYM_LOG.setdefault(si,{})['(fleet)']='ok' if SYM_POS[(si,'_cogs')] is not None else 'no_water_spot'
                _o=SYM_POS[(si,'_cogs')]
                if _o is not None:
                    _gx,_gy=screen_xy(_clo+_o[0],_cla+_o[1],cam,shift)
                    if -40<_gx<MW+40 and -40<_gy<MH+20:
                        paste_fade(frame,_b,int(_gx-_b.width/2),int(_gy-_b.height/2),ease_in(lt,0,FADE_TAG),1.0); d=ImageDraw.Draw(frame,'RGBA')
        if s.get('cogs') and not VSYM['enabled']:
            for k,(lon,lat) in enumerate(_cg):
                x,y=screen_xy(lon,lat,cam,shift)
                d.polygon([(x-16,y+8),(x+16,y+8),(x+10,y+16),(x-10,y+16)],fill=(110,80,50,255),outline=INK+(255,))
                d.line([x,y+8,x,y-20],fill=INK+(255,),width=3)
                d.polygon([(x,y-20),(x+15,y-8),(x,y-2)],fill=CREAM+(255,),outline=INK+(255,))
        def _marker_line(p0,p1,fill,width):   # siege/contact marker never strikes through a baked city/realm name (ROUEN crossed by the arc, B7-17..19 review v3 N2): segments inside a baked label box are skipped, the name stays readable, the marker reads around it
            _bb=[(b[0]+pan_off(si,lt)[0]-6,b[1]-6,b[2]+pan_off(si,lt)[0]+6,b[3]+6) for b in baked_boxes(si)]
            _n=max(2,int(math.hypot(p1[0]-p0[0],p1[1]-p0[1])//4))
            for _k in range(_n):
                _a=(p0[0]+(p1[0]-p0[0])*_k/_n,p0[1]+(p1[1]-p0[1])*_k/_n); _b=(p0[0]+(p1[0]-p0[0])*(_k+1)/_n,p0[1]+(p1[1]-p0[1])*(_k+1)/_n)
                _m=((_a[0]+_b[0])/2,(_a[1]+_b[1])/2)
                if any(q[0]<=_m[0]<=q[2] and q[1]<=_m[1]<=q[3] for q in _bb): continue
                d.line([_a,_b],fill=fill,width=width)
        if s.get('siege'):
            zx,zy=screen_xy(*s.get('siege_at',ZARA),cam,shift)
            if lt>1.8:  # kepungan setengah lingkar dari laut (barat), segmented so it can gap over baked names
                _pts=[(zx+58*math.cos(math.radians(a)),zy+58*math.sin(math.radians(a))) for a in range(95,266,3)]
                for _a,_b in zip(_pts,_pts[1:]): _marker_line(_a,_b,(150,20,40,255),7)
            if lt>3.4:  # X kontak saat fell
                r=17; _marker_line((zx-r,zy-r),(zx+r,zy+r),(200,25,35,255),8); _marker_line((zx-r,zy+r),(zx+r,zy-r),(200,25,35,255),8)
        if s.get('contact_x') and lt>3.4:   # same X as the siege contact: tactical battle shot with no animated army (shot plan simbol_x)
            cx_,cy_=screen_xy(*s['contact_x'],cam,shift); r=17
            _marker_line((cx_-r,cy_-r),(cx_+r,cy_+r),(200,25,35,255),8); _marker_line((cx_-r,cy_+r),(cx_+r,cy_-r),(200,25,35,255),8)
        if s.get('forbid'):
            rx,ry=screen_xy(*s.get('forbid_at',(12.49,41.89)),cam,shift)
            if lt>5.5:
                d.ellipse([rx-20,ry-20,rx+20,ry+20],outline=(200,25,35,255),width=6)
                d.line([rx-14,ry+14,rx+14,ry-14],fill=(200,25,35,255),width=6)
        # perisai + nama menempel (caption drawn AFTER pins/tags below: a pin
        # ring used to cover the caption -- "Otto IV" B20-13, review v2 G3B)
        _shield_caps=[]
        for _k,(nama,lon,lat,(c1,c2),emb) in enumerate(s.get('shields',[])):
            x,y=screen_xy(lon,lat,cam,shift); _att=nama in s.get('shield_attach',())
            if _att: y+=SHIELD_DY
            if -80<x<MW+80 and -60<y<MH+40:
                d=ImageDraw.Draw(frame,'RGBA'); f=(map_font(14,True) if FIX.get('font_unify') else font(12,True)); tw=d.textlength(nama,font=f)
                _hw=17 if _att else max(17,tw/2+3)   # measured caption width (len*7 underestimated wide names): shield+caption clamped inside the frame
                x=min(max(x,_hw+4),MW-_hw-4); y=min(max(y,25),MH-(25 if _att else 46))
                u=ease_in(lt,0.05*_k,FADE_TAG); sh=shield_img(c1,c2,emb)   # no fade-out: hold to the cut (N1/N5)
                paste_fade(frame,sh,x-17,y-21,u,0.7+0.3*u)
                d=ImageDraw.Draw(frame,'RGBA')
                if u>0 and not _att:
                    _shield_caps.append((x-tw/2,y+24,nama,f,u))   # rule 25.13: shield caption = plain text + paper halo, no torn plate (plates only for event tags)
        # pin + label sobek di samping pin (tidak menutupi lokasi)
        _obst=[]; _placed=[]
        if FIX.get('label_collision'):
            for _nm,_lo,_la,_cc,_em in s.get('shields',[]):
                _sx,_sy=screen_xy(_lo,_la,cam,shift)
                if _nm in s.get('shield_attach',()): _sy+=SHIELD_DY; _obst.append((_sx-21,_sy-25,_sx+21,_sy+21)); continue
                _tw=len(_nm)*9+18; _obst.append((_sx-max(17,_tw/2)-4,_sy-21-4,_sx+max(17,_tw/2)+4,_sy+46+4))   # caption measured wide: tag must not cover it (Otto IV B20-13)
            for _nm,_lo,_la,_cc,_sd in s.get('pins',[]):
                _px,_py=screen_xy(_lo,_la,cam,shift); _obst.append((_px-17,_py-17,_px+17,_py+17))
            _pdx,_pdy=pan_off(si,CUR['lt'] if si==CUR['si'] else 1e9)
            _obst += [(b[0]+_pdx,b[1]+_pdy,b[2]+_pdx,b[3]+_pdy) for b in baked_boxes(si)]   # baked polity/city names are obstacles too: a tag must not sit on them (2026-12-19)
            _obst.append((8,6,215,60))   # year badge top-left (B12-03 VENICE tag hid under it)
            if FIX.get('compass'): _obst.append(tuple(COMPASS['box']))
            if s.get('card'):
                _cxy=card_xy(si); _obst.append((_cxy[0]-12,_cxy[1]-12,_cxy[0]+482,_cxy[1]+(312 if s['card'] in CARD_KINDS else 230)))   # fact card drawn after tags: tag must not hide under it (B6-10/15, B13-07, review v2 G3B)
            if s.get('route_label'):
                _rlx,_rly=screen_xy(s['route_label']['lon'],s['route_label']['lat'],cam,shift)
                if _label_hierarki_on(): _obst.append(_route_label_box(_rlx-4,_rly-3,s['route_label']['text'],_label_skala(s),_pasukan_font_skala(s)))
                else: _rll=label(s['route_label']['text'],tuple(s['route_label']['color'])); _obst.append((_rlx-4,_rly-3,_rlx+_rll.width+4,_rly+_rll.height+3))
            if si in SLOT_REPORT and si in stills and not s.get('fullscreen'):
                _S=SLOT_REPORT[si]; _obst.append((_S['x']-12,_S['y']-12,_S['x']+_S['w']+12,_S['y']+_S['h']+12))   # still panel drawn after tags: tag must not hide under it (B21-09 NICAEA)
        for nama,lon,lat,col,side in s.get('pins',[]):
            if _generatif_style(s) is not None: continue  # war/micro generatif: label kota di map layer (Baghdad 1258), tanpa cincin pin cyan
            x,y=screen_xy(lon,lat,cam,shift)
            if not (-60<x<MW+60 and -40<y<MH+40): continue
            x=min(max(x,18),MW-18); y=min(max(y,18),MH-18)   # clamp ring+dot inside the frame (tag clamp below follows this centre)
            u=ease_in(lt,0,FADE_TAG); r=(11+5*math.sin(min(lt*2.6,math.pi)) if lt<1.4 else 11)*(0.7+0.3*u)
            if nama not in s.get('pin_kota', ()):   # kota penting event: kastil + cincin saja, tanpa titik di tengah kastil
                d.ellipse([x-r,y-r,x+r,y+r],outline=(255,240,200,int(255*u)),width=3)
                d.ellipse([x-5,y-5,x+5,y+5],fill=col+(int(255*u),),outline=CREAM+(int(255*u),),width=2)
            if _label_hierarki_on():   # peristiwa opsi C: label langsung di titik, keep-out keras; tag sobek pensiun ep2+
                from mapstyle.label_hierarki import draw_label_peristiwa
                _sk=_label_skala(s); _ev=_event_skala(s)
                if nama in (s.get('pin_kota_info') or {}):
                    _pb=_event_kota_box(x,y,s['pin_kota_info'][nama],_sk)   # nomor 3 TERKUNCI 20:20: TIDAK label kedua; nama kota penting di names layer berubah warna event + tahun kecil sejajar
                else:
                    _pb=_peristiwa_box(x,y,nama,_sk,_ev)
                    if u>0: draw_label_peristiwa(frame,x,y+27*_sk*_ev,nama,map_font(20*_sk*(0.7+0.3*_ev),True),col,alpha=int(255*u)); d=ImageDraw.Draw(frame,'RGBA')   # peristiwa region 0,75x event 1,80x nomor 3, tactical/war 1,0x
                if nama in s.get('pin_kota', ()):   # cincin peristiwa mengelilingi kastil, TANPA titik kedua (Baghdad 20:11)
                    _rk=24*_sk*_ev; d.ellipse([x-_rk,y-_rk,x+_rk,y+_rk],outline=col+(int(255*u),),width=3)
                    d.ellipse([x-_rk-4,y-_rk-4,x+_rk+4,y+_rk+4],outline=(255,240,200,int(160*u)),width=2)
                else:
                    d.ellipse([x-r,y-r,x+r,y+r],outline=(255,240,200,int(255*u)),width=3)
                    _rd=5*_ev; d.ellipse([x-_rd,y-_rd,x+_rd,y+_rd],fill=col+(int(255*u),),outline=CREAM+(int(255*u),),width=2)   # titik event membesar 1,80x region
                lab=Image.new('RGBA',(max(1,int(_pb[2]-_pb[0])),max(1,int(_pb[3]-_pb[1])))); lx,ly=int(_pb[0]),int(_pb[1]); _moved=False
                if u>0.9: LABEL_LOG.setdefault(si,{})[nama]=dict(dist_px=0.0,moved=False,leader=False)
            else:
                lab=label(nama,col)
            if not _label_hierarki_on():
                lx=int(x+r+12) if side=='r' else int(x-r-12-lab.width)
                lx=min(max(lx,8),MW-lab.width-8); ly=int(min(max(y-lab.height/2,12),MH-lab.height-12))   # 8 px margin: torn edge must not clip at the frame top (RUS' B4-04)
                _moved=False
            if FIX.get('label_collision') and not _label_hierarki_on():
                def _hit(lx_,ly_):
                    bx=(lx_-4,ly_-3,lx_+lab.width+4,ly_+lab.height+3)
                    return _ov(bx,_obst)>0 or _ov(bx,_placed)>0
                if _hit(lx,ly):
                    _best=None; _least=None
                    _cands=[]
                    for _sd in (side,'l' if side=='r' else 'r'):
                        for _dy in (0,-26,26,-52,52,-78,78,-104,104,-130,130,-156,156,-182,182,-208,208,-234,234):   # wider search before least-overlap: TBILISI tag still covered GEORGIA at +-182 (B9-08 review v3 N6); a moved tag gets a leader, a covered name is unreadable
                            for _dx in (0,36,-36,72,-72,108,-108,144,-144,180,-180,216,-216):
                                _cands.append((abs(_dy)+abs(_dx)+(0 if _sd==side else 30),_sd,_dy,_dx))   # nearest displacement first: a far sideways jump must not beat a small vertical shift (BOULOGNE/HRE tags swapped sides B20-13)
                    for _cost,_sd,_dy,_dx in sorted(_cands):
                        _lx=int(x+r+12) if _sd=='r' else int(x-r-12-lab.width); _lx=min(max(_lx+_dx,8),MW-lab.width-8); _ly=int(min(max(y-lab.height/2+_dy,12),MH-lab.height-12))
                        _bx=(_lx-4,_ly-3,_lx+lab.width+4,_ly+lab.height+3); _ovv=_ov(_bx,_obst)+_ov(_bx,_placed)
                        if _least is None or _ovv<_least[0]: _least=(_ovv,_lx,_ly)
                        if not _hit(_lx,_ly): _best=(_lx,_ly); break
                    if _best: lx,ly=_best; _moved=True
                    elif _least: lx,ly=_least[1],_least[2]; _moved=True   # no free spot: least overlap wins, never the original spot under the panel (BOUVINES B20-16)
                _placed.append((lx-4,ly-3,lx+lab.width+4,ly+lab.height+3))
            if u>0.9 and not _label_hierarki_on():
                _cx_=min(max(x,lx),lx+lab.width); _cy_=min(max(y,ly),ly+lab.height)
                LABEL_LOG.setdefault(si,{})[nama]=dict(dist_px=round(math.hypot(x-_cx_,y-_cy_),1),moved=bool(_moved),leader=bool(_moved))
                if si in SLOT_REPORT and si in stills and FIX.get('panel_slots') and lt>=still_in(si)+0.6:
                    S_=SLOT_REPORT[si]; _dx_=max(S_['x']-x,0,x-(S_['x']+S_['w'])); _dy_=max(S_['y']-y,0,y-(S_['y']+S_['h']))
                    PIN_LOG.setdefault(si,{})[nama]=round(math.hypot(_dx_,_dy_),1)
            if _moved and u>0:   # leader line only for a label that had to move away (Ridho 16 Des); rule 25.18: ring CENTRE -> label (ends inside the paper), one anti-aliased segment, drawn under the ring
                _LD=CFG.get('leader',{}); _ex=lx+lab.width/2; _ey=ly+lab.height/2   # ends at the label centre, under the paper: no gap whatever the torn edge does
                draw_leader(frame,(x,y),(_ex,_ey),_LD.get('width_px',1.6),col,int(255*u))
                d.ellipse([x-r,y-r,x+r,y+r],outline=(255,240,200,int(255*u)),width=3)
                d.ellipse([x-5,y-5,x+5,y+5],fill=col+(int(255*u),),outline=CREAM+(int(255*u),),width=2)
            if VSYM['enabled'] and str(nama).upper() in VSYM['names'] and u>0:   # fleet symbol on the side opposite the tag; tries both sides and a few vertical offsets, keeps clear of tags/shields
                _b=VS.badge(VSYM['width_px']); _tag_right=(lx+lab.width/2)>x; _bx=None; _jc=_jac(lon,lat,cam,shift,si); _rad=_b.width*0.55
                if (si,nama) in SYM_POS and _jc is not None:   # same lon/lat offset every frame of the shot: no jumping while the camera pans
                    _o=SYM_POS[(si,nama)]
                    if _o is not None: _c=np.array([lon,lat])+_o; _q=screen_xy(_c[0],_c[1],cam,shift); _bx=(int(_q[0]-_b.width/2),int(_q[1]-_b.height/2))
                else:
                    _cands=[]
                    for _sd in (('l','r') if _tag_right else ('r','l')):
                        for _dy in (-4,-30,22,-56):
                            _cands.append(((-1 if _sd=='l' else 1)*(r+10+_b.width/2),_dy))
                    for _rr_ in (r+10+_b.width/2,r+30+_b.width/2,r+55+_b.width/2,r+85+_b.width/2,r+120+_b.width/2):   # fallback ring: nearest free water spot
                        for _ang in range(0,360,20): _cands.append((_rr_*math.cos(math.radians(_ang)),_rr_*math.sin(math.radians(_ang))))
                    _best=None
                    for _ox,_oy in _cands:
                        _cx=x+_ox; _bx0=int(_cx-_b.width/2); _by0=int(y+_oy-_b.height/2)
                        _bb=(_bx0-3,_by0-3,_bx0+_b.width+3,_by0+_b.height+3)
                        if _bx0<4 or _bx0+_b.width>MW-4 or _by0<4 or _by0+_b.height>MH-4: continue
                        if any(not (_bb[2]<=q[0] or q[2]<=_bb[0] or _bb[3]<=q[1] or q[3]<=_bb[1]) for q in _obst+_placed): continue
                        if sea_frac(si,_cx,y+_oy,_rad,_jc)>0.0: continue   # any land under the symbol: reject
                        _best=(_bx0,_by0,_ox,_oy); break
                    if _best:
                        _bx=(_best[0],_best[1])
                        if _jc is not None: SYM_POS[(si,nama)]=np.linalg.solve(_jc[3],np.array([_best[2],_best[3]],float))   # screen offset -> lon/lat offset
                    elif _jc is not None: SYM_POS[(si,nama)]=None
                if _bx: paste_fade(frame,_b,_bx[0],_bx[1],u,0.85+0.15*u); _placed.append((_bx[0]-3,_bx[1]-3,_bx[0]+_b.width+3,_bx[1]+_b.height+3))
                SYM_LOG.setdefault(si,{})[nama]=('ok' if _bx else 'no_water_spot')
            if not _label_hierarki_on(): paste_fade(frame,lab,lx,ly,u,0.85+0.15*u)
            d=ImageDraw.Draw(frame,'RGBA')
        for _cx,_cy,_nm,_f,_u in _shield_caps:   # captions on top of pin rings/tags, halo keeps them readable (Otto IV)
            d.text((_cx,_cy),_nm,font=_f,fill=INK+(int(255*_u),),stroke_width=3,stroke_fill=PAPER+(int(235*_u),))
    # panel still / kartu fakta
    _fsd=float(s.get('fullscreen_dur') or 0); _fs0=float(s.get('fullscreen_start') or 0); _shd=rows[si]['vo']['durasi_dtk']   # selingan (Skipper 2026-12-18): still fullscreen replaces the map only in [start, start+dur] of the shot
    _fs_on=bool(_fsd) and _fs0<=lt<=_fs0+_fsd
    if si in stills and s.get('pins') and not FIX.get('panel_slots') and not _fsd:
        # marker aktif ke (979,311): geser area peta (pin ikut), panel kiri 830x467
        _n,_lon,_lat,_c,_side=s['pins'][0]
        _x,_y=screen_xy(_lon,_lat,cam,shift) if not s.get('world') else (979,311)
        _dx,_dy=int(round(979-_x)),int(round(311-_y))
        _dx=max(-420,min(420,_dx)); _dy=max(-220,min(220,_dy))
        _u=ease_in(lt,0,1.2)
        _dx=int(round(_dx*_u)); _dy=int(round(_dy*_u))
        _map=np.asarray(frame.crop((0,0,MW,MH)))
        _pad=np.pad(_map,((1250,1250),(1250,1250),(0,0)),mode='constant',constant_values=((238,238),(229,229),(208,208)))
        _bg=Image.fromarray(_pad[1250-_dy:1250-_dy+MH,1250-_dx:1250-_dx+MW])
        frame.paste(_bg,(0,0)); d=ImageDraw.Draw(frame,'RGBA')
    if si in stills and (_fs_on if _fsd else True) and not (SLOT_REPORT.get(si,{}).get('war_delay') and lt<still_in(si) and not _fsd):   # war_delay: whole panel waits for the contact X
        im=stills[si]; pw,ph,px,py=((MW,MH,0,0) if (s.get('fullscreen') or _fsd) else (lambda S:(S['w'],S['h'],S['x'],S['y']))(choose_slot(si)) if FIX.get('panel_slots') else (640,360,24,78))   # fullscreen still (Skipper 2026-12-18): fills the whole map area; rail, subtitle band and 'AI generated' badge stay
        u=min(((lt-_fs0)/_fsd) if _fsd else lt/rows[si]['vo']['durasi_dtk'],1); u=max(u,0); sc=1.03+0.03*u
        key=(si,int(u*20),pw,ph)   # size in the key: panel and fullscreen crops of one shot must not reuse each other
        if key not in PANEL_CACHE:
            _foc=tuple(s.get('still_focus') or (0.5,0.5))   # cover crop (2026-12-19): aspect kept, focus picks the window (B19-15 portrait-ish still was squashed 34%)
            PANEL_CACHE[key]=im.crop(_vg_cover_crop_box(im.width,im.height,pw,ph,_foc,sc)).resize((pw,ph),Image.BILINEAR)
        crop=PANEL_CACHE[key].copy()
        fade=ease_in(lt,0.3 if s.get('fullscreen') else (still_in(si) if FIX.get('panel_slots') else 1.2),FADE_PANEL)   # 0.10 s (N1): 0.3 s still left a translucent ghost rectangle on sampled frames (B19-08/B15-19); selingan fullscreen below keeps the locked 0.3 s
        if _fsd:   # selingan: 0.3 s fade in (not for a transition at 0.0: the still is already up), 0.3 s fade out unless it ends with the shot (punch at the end: next shot opens on its map)
            fade=1.0 if _fs0<0.05 and lt<0.3 else ease_in(lt,_fs0,0.3)
            if _fs0+_fsd<_shd-0.05: fade=min(fade,1-ease_in(lt,_fs0+_fsd-0.3,0.3))
        _base=frame.copy() if fade<1 else None   # box (paper mat), image, caption and 'AI generated' fade in together as ONE layer (Ridho 2026-12-18: the box used to appear first, the picture later)
        if not (s.get('fullscreen') or _fsd): d=torn_rect(frame,px-10,py-10,pw+20,ph+20,fill=(246,239,222))  # mat kertas sobek di belakang still (not for fullscreen)
        frame.paste(crop,(px,py)); d=ImageDraw.Draw(frame,'RGBA')
        if (s.get('fullscreen') or _fsd) and s.get('inset_anchor'):   # L8: inset anchor 272x154 di still penuh, hanya bila dideklarasikan; ikut blend fade di bawah
            import sys as _sys
            _peta_ep2=os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','atlas-chronicle-1258','peta'))
            if _peta_ep2 not in _sys.path: _sys.path.insert(0,_peta_ep2)
            import inset_anchor as _ia, api_world as _aw
            _spec=s['inset_anchor']
            if _spec.get('pin'):
                _pid={'stepa-barat':'stepa','india-selatan':'india'}.get(_spec['pin'],_spec['pin'])
                _t=[x for x in _aw.TEMPAT if x[0]==_pid][0]; _lat,_lon,_nama=_t[2],_t[3],_t[1]
            else:
                _lat,_lon,_nama=_spec['lat'],_spec['lon'],_spec['nama']
            _ins=_ia.inset_anchor(_lat,_lon,_nama)
            if W!=1920: _ins=_ins.resize((round(272*W/1920),round(154*W/1920)))
            frame.paste(_ins,(W-_ins.width-88,80),_ins); d=ImageDraw.Draw(frame,'RGBA')
        cap=s.get('caption','')
        d.rectangle([px,py+ph-38,px+pw,py+ph],fill=(38,30,22,215))
        _cs=17
        while _cs>11 and d.textlength(cap,font=font(_cs,True))>pw-28: _cs-=1   # caption always fits the (possibly small) still
        while len(cap)>1 and d.textlength(cap,font=font(_cs,True))>pw-28: cap=cap[:-2].rstrip()+'…'   # still too long at the 11 px floor: ellipsis, never overflow the still
        d.text((px+14,py+ph-38+(38-_cs)//2-2),cap,font=font(_cs,True),fill=CREAM+(255,))   # _cs=17: y = py+ph-30, identical to the old fixed position
        d.text((px+12,py+10+(52 if (s.get('fullscreen') or _fsd) else 0)),'AI generated',font=font(22,True),fill=(255,246,220,255),
               stroke_width=2,stroke_fill=(40,30,20,255))
        if _base is not None:
            frame=Image.blend(_base,frame,max(0.0,min(1.0,fade))); d=ImageDraw.Draw(frame,'RGBA')
        if _fs_on:   # teks_selingan pembuka blok (ep2+): plan menang, data-shot cadangan
            _ts=rows[si].get('teks_selingan') or s.get('teks_selingan')
            # pembeda jeda napas ep2+ (Skipper 2026-12-21 14:41): judul babak + quote tampil bersama summary/transisi
            _jb=rows[si].get('judul_babak') or s.get('judul_babak')
            _q=rows[si].get('quote') or s.get('quote')
            _ts='\n'.join(x for x in (_jb,_ts,_q) if x)
            if _ts: frame=draw_teks_selingan(frame,_ts,fade); d=ImageDraw.Draw(frame,'RGBA')
        if fade>0.02:   # gate: a visible mat must carry a visible picture (never an empty box)
            _cx_,_cy_=px+pw//2,py+ph//2-20; _bs=_base if _base is not None else None
            _vis_img=True if _bs is None else (sum(abs(a_-b_) for a_,b_ in zip(frame.getpixel((_cx_,_cy_)),_bs.getpixel((_cx_,_cy_))))>2 or fade<0.1)
            if not _vis_img: STILL_EMPTY[si]=STILL_EMPTY.get(si,0)+1
    if s.get('card') and not (si in stills and (_fs_on or not _fsd)):   # fact card never stacks on a still panel/fullscreen (caption already carries the text); a shot whose still file is missing still gets its card
        _cf=frame.copy(); draw_card(_cf,s['card'],smoother(min(max((lt-0.5)/2.2,0),1)),s.get('caption',''),card_xy(si))
        frame.paste(Image.blend(frame,_cf,ease_in(lt,0,FADE_PANEL)),(0,0))   # card fade 0.10 s, same ghost reason (N1 B20-10/B6-09/B5-02); d=ImageDraw.Draw(frame,'RGBA')
    # legenda maks 3, hanya shot kemunculan simbol (ep2: legend B di compose_ep2)
    _leg_rows=[] if EP2 else legend_rows(si) if ((s.get('legend') or (FIX.get('auto_legend') and 1.0<=lt<=6.4)) and not _fs_on and not s.get('fullscreen')) else []   # no legend while a fullscreen still covers the map: it would explain symbols nobody can see (B13-01 selingan, swatch sampled from the still)
    if _leg_rows and not FIX.get('legend_in_rail'):
        lx,ly=(700 if (si in stills and not _fsd) else 18),MH-24-26*len(_leg_rows)
        d=torn_rect(frame,lx-6,ly-6,306,MH-14-(ly-6))
        for k,(_kd,txt) in enumerate(_leg_rows):
            leg_symbol(d,frame,lx+6,ly+k*26+8,_kd,tuple(s['pins'][0][3]) if s.get('pins') else (150,110,50))
            d.text((lx+30,ly+k*26),txt,font=font(15),fill=INK+(255,))
    if EP2 and not s.get('card') and not _fs_on:
        # Frame lima level ep2: border sobekan plat + inset parent berantai
        # + legend B (world tanpa) + judul atas; subtitle plakat di bawah.
        # Menggantikan kompas/inset_keymap/tahun/rail ep1 hanya di config ep2.
        from mapstyle.ep2_frame import compose_ep2 as _compose_ep2
        _lvl2='world' if s.get('world') else shot_level(s)
        _par,_box=_ep2_parent(si,_lvl2)
        frame,_rects2=_compose_ep2(frame,_lvl2,s,CFG,parent_img=_par,assets_root=BASE,box_frac=_box,t_blok=t)   # judul fade sesudah awal blok, tahun pojok tetap (Skipper 2026-12-23 21:06; angka detik uji di ep2_frame/config)
        _qc_furn=dict(_rects2); _qc_lvl=_lvl2   # None dipertahankan: elemen tidak digambar harus dinyatakan gate, bukan hilang diam-diam (anti lulus palsu Opus 2026-12-23)
        d=ImageDraw.Draw(frame,'RGBA')
    if not EP2 and FIX.get('compass') and not s.get('card'): draw_compass(d)
    _ip=None if EP2 else _inset_parent(s)
    if _ip and not s.get('card') and not _fs_on:   # inset keymap kanan atas ep1 (di bawah kompas bila ada)
        from mapstyle.inset_keymap import draw_inset as _draw_inset
        _draw_inset(d,MW,MH,s['cam'][2]*111.32*math.cos(math.radians(s['cam'][1])),_ip[1],_ip[0],y0=(98 if FIX.get('compass') else 14),font=font(11,True))
    if not EP2:
        # tahun layar kiri atas
        yr=rows[si]['tahun_layar']; f=font(20,True); tw=d.textlength(yr,font=f)
        d=torn_rect(frame,16,14,int(tw+28),38,fill=(74,63,50))
        d.text((30,21),yr,font=f,fill=CREAM+(255,))
    if MW<W:   # rel kanan hanya bila ada rel (ep2 MW=W fullscreen tanpa rel; rectangle degenerat crash Pillow 12)
        # rel kanan 160 (v6.5); ep2 MW=W jadi rel nol lebar di luar frame
        d.rectangle([MW,0,W,MH],fill=(84,74,62,255))
        d.rectangle([MW,0,W,54],fill=(178,74,32,255))
        d.text((MW+12,7),RAIL['title'],font=font(14,True),fill=CREAM+(255,))
        _sf=13
        while _sf>8 and d.textlength(RAIL['subtitle'],font=font(_sf,True))>W-MW-20: _sf-=1   # long Babak subtitle must fit the 160 px rail
        d.text((MW+12,28+(13-_sf)//2),RAIL['subtitle'],font=font(_sf,True),fill=CREAM+(255,))
        _leg=_leg_rows
        _hist=(CFG.get('legend',{}).get('rail_history_max',6) if (FIX.get('legend_in_rail') and _leg) else 8)
        for j in range(max(0,si-_hist),si+1):
            yy=78+(j-max(0,si-_hist))*52
            if j==si: d.rectangle([MW+4,yy-4,W-4,yy+42],fill=(246,239,222,255))
            col=INK if j==si else CREAM
            d.ellipse([MW+12,yy+4,MW+22,yy+14],outline=col+(255,),width=2)
            d.text((MW+28,yy),rows[j]['tahun_layar'],font=font(12,True),fill=col+(255,))
            for _k,_ln in enumerate(wrap_rail(d,REL_NAMES[j],font(11),W-4-(MW+28)-2)): d.text((MW+28,yy+16+_k*13),_ln,font=font(11),fill=col+(235,))
        if FIX.get('legend_in_rail') and _leg:   # legend under the rail timeline entries, above the active slot, never over the still
            LG=CFG.get('legend',{}); ly0=78+(_hist+1)*52+LG.get('gap_px',4); n_=len(_leg)
            d.rectangle([MW+4,ly0,W-4,ly0+10+n_*LG.get('row_px',17)],fill=(246,239,222,255))
            _sy=LG.get('symbols',{}); _ecol=tuple(s['pins'][0][3]) if s.get('pins') else (150,110,50)
            for k,(_kd,txt) in enumerate(_leg):
                if _sy.get('enabled'):
                    _wc=None
                    if _kd in('wash','event_wash'):
                        for _n_,_c_,_pp_ in SHOT_WASHCOL.get(si,[]):
                            if _n_ in set(s.get('grey',())) or _n_ in VASAL: continue
                            _sx_,_sy_=screen_xy(_pp_[0],_pp_[1],cam,shift)
                            if _wc is None: _wc=tuple(_c_)   # stored wash colour as fallback: never the pin colour (B8-05 purple swatch)
                            if 6<_sx_<MW-6 and 6<_sy_<MH-6:
                                _px_=np.asarray(frame.convert('RGB').crop((int(_sx_)-3,int(_sy_)-3,int(_sx_)+4,int(_sy_)+4))).reshape(-1,3); _med=np.median(_px_,0)
                                if min(_med)<232: _wc=tuple(int(min(255,max(0,(v_-246*0.45 if i_==0 else v_-239*0.45 if i_==1 else v_-222*0.45)/0.55))) for i_,v_ in enumerate(_med))   # leg_symbol re-mixes with paper at 0.55: undo it so the swatch equals the seen colour; a paper/sea sample (B15-03 white swatch) keeps the stored wash colour
                                break
                    leg_symbol(d,frame,MW+10,ly0+6+k*LG.get('row_px',17)+7,_kd,_wc or _ecol);   # wash swatch = colour of the first active realm drawn (B11-01: the swatch was the first pin's red while the wash was green)
                    _tx=MW+10+_sy.get('sym_w_px',22)   # label already canonical from legend_rows (never 'Party shield' / data-sheet text)
                else: _tx=MW+10
                _lf=LG.get('font_px',11)
                while _lf>8 and d.textlength(txt,font=font(_lf))>W-6-_tx: _lf-=1   # legend label never cut by the rail edge
                d.text((_tx,ly0+6+k*LG.get('row_px',17)),txt,font=font(_lf),fill=INK+(255,))
        d.rectangle([MW+4,543,W-4,589],fill=(246,239,222,255))
        d.text((MW+14,546),rows[si]['tahun_layar'],font=font(14,True),fill=INK+(255,))
        for _k,_ln in enumerate(wrap_rail(d,REL_NAMES[si],font(11,med=True),W-4-(MW+14)-4)): d.text((MW+14,564+_k*12),_ln,font=font(11,med=True),fill=INK+(255,))
    vo_dur=rows[si]['vo']['durasi_dtk']
    if EP2:
        # subtitle A plakat perkamen Alegreya 24 dasar y1029 (terkunci ep2+)
        if lt<=vo_dur:
            for a,b,lines in cues_for(rows[si]['teks'],vo_dur):
                if a<=lt<b and lines:
                    from mapstyle.subtitle_plakat import draw_subtitle_plakat as _dsp
                    frame,_qc_sub=_dsp(frame,lines,f'{FD}/Alegreya.ttf'); d=ImageDraw.Draw(frame,'RGBA')
                    if _qc_furn is not None: _qc_furn['subtitle']=_qc_sub
    else:
        # subtitle band 97px ep1
        d.rectangle([0,MH,W,H],fill=(38,30,22,255))
        if lt<=vo_dur:
            for a,b,lines in cues_for(rows[si]['teks'],vo_dur):
                if a<=lt<b:
                    f3=font(23); y=MH+16 if len(lines)>1 else MH+34
                    for ln in lines:
                        tw=d.textlength(ln,font=f3); d.text(((MW-tw)/2,y),ln,font=f3,fill=(255,250,235,255)); y+=30
    if EP2 and (i in sel or i in sheet_idx) and _qc_furn is not None:
        _rend_qc=RENDERED_LABELS.get(si)
        _nama_qc=None if _rend_qc is None else [(_r.get('text') or _r.get('name')) for _r in _rend_qc]+[str(_l.get('text','')) for _l in ((s.get('war') or {}).get('labels') or [])]+([s['route_label']['text']] if s.get('route_label') else [])
        _furn_qc=dict(_qc_furn); _banner_qc=_furn_qc.pop('banner_rects',None)
        _g_qc=next((g_ for g_ in gate_region if g_.get('shot')==rows[si]['kode']),{})
        QC_PIXEL_SAMPEL[rows[si]['kode']]=dict(frame=frame.copy(),level=_qc_lvl,
            furniture=_furn_qc,label_rects=(_g_qc.get('label_rects_qc') or [tuple(b) for b in baked_boxes(si)]),
            label_nama=_nama_qc,label_wajib=s.get('label_wajib_gate'),
            elemen=({k:_furn_qc.get(k) for k in ('kompas','scale_bar')} if _qc_lvl in ('war','micro') else {}),   # kompas+scale bar war/micro digambar compose_ep2 (lane B 2026-12-23), rect dinyatakan apa adanya
            banner_rects=_banner_qc,sungai=None)   # banner war/micro/world [] dinyatakan compose_ep2; polyline sungai base generatif belum dinyatakan: gate FAIL SUNGAI_TIDAK_TERPERIKSA, bukan PASS palsu
    if sel: frame.save(os.path.join(OUT,'f%05d.png'%i))
    elif proc: proc.stdin.write(frame.tobytes())
    if i in sheet_idx: sheet.append((sheet_idx[i],frame.resize((512,288))))   # Lane E: contact sheet memakai 512x288; frame penuh per shot tidak ditahan
if proc: proc.stdin.close(); proc.wait()
def audio_events():
    """moments the episode assembler hangs SFX on (tools/assemble_episode.py): still panel appearing, camera move into a new view; times local to the block (s)"""
    ev=[]
    for si,r in enumerate(rows):
        st=r['offset_lokal_dtk']; s_=SHOTS[si]
        if si in stills and s_.get('pins') and not s_.get('fullscreen_dur'): ev.append({'t':round(st+still_in(si),3),'event':'panel_in','shot':r['kode']})
        if si>0 and not s_.get('world') and s_['cam']!=SHOTS[si-1]['cam']: ev.append({'t':round(st+0.3,3),'event':'camera_move','shot':r['kode']})
    return ev
json.dump({'audio_events': audio_events(), 'panel_slots': {rows[k]['kode']: v for k, v in sorted(SLOT_REPORT.items())}}, open(os.path.join(OUT, 'engine_report.json'), 'w'), indent=1)
# contact sheet of the sample frames
if sheet:
    cols=5; rows_n=(len(sheet)+cols-1)//cols; tw,th=512,288
    sh=Image.new('RGB',(cols*tw,rows_n*(th+24)),(30,25,20)); dd=ImageDraw.Draw(sh)
    for k,(kode,fr) in enumerate(sheet):
        x,y=(k%cols)*tw,(k//cols)*(th+24)
        sh.paste(fr.resize((tw,th)),(x,y+24)); dd.text((x+8,y+4),kode,font=font(16,True),fill=CREAM)
    sh.save(os.path.join(OUT,'lembar.jpg'),quality=90)
GT={**dict(label_pin_max_px=60,label_moved_max_px=130,pin_still_min_px=60,edge_aa_min=0.8,density_ratio_min=1.5),**CFG.get('gates_qa',{})}
def run_gates():
    from mapstyle import visual_gate as _VG2
    fails=[]; table={}
    for k,v in sorted(SLOT_REPORT.items()):
        kode=rows[k]['kode']; t=table.setdefault(kode,{})
        if v['overlap_px']>0: fails.append(f"{kode}: still overlaps event/pin by {v['overlap_px']} px")
        for nm,d_ in PIN_LOG.get(k,{}).items():
            t.setdefault('pin_to_still_px',{})[nm]=d_
            if d_<GT['pin_still_min_px']: fails.append(f"{kode}: pin {nm} only {d_} px from the still (min {GT['pin_still_min_px']})")
    for k,v in sorted(SLOT_REPORT.items()):   # still must not cover platoons / arrows / contact X while it is on screen (Ridho 2026-12-17)
        _sp=war_spec(k)
        if shot_level(SHOTS[k]) not in ('war','micro') or not SHOTS[k].get('war'): continue
        import mapstyle.war_anim as _WA
        _t0=still_in(k) if v.get('war_delay') else 0.0; _t1=max(_t0, _WA.T0+_WA.DUR); _c=cam_at(k,rows[k]['offset_lokal_dtk']+_t0); _dx=v.get('pan_dx',0.0); _mt=PNL['mat']
        PAN_ON[0]=False
        try: _fp=(_WA.footprint(_sp,lambda lo,la: screen_xy(lo,la,_c,k,settled=True),_t0,_t1) if _sp else [])+_WA.static_boxes(SHOTS[k]['war'],lambda lo,la: screen_xy(lo,la,_c,k,settled=True),pasukan=_pasukan_cfg(SHOTS[k]))
        finally: PAN_ON[0]=True
        _fp+= [b for _lt in (0.0,0.8,1.6) for b in event_boxes(k,lt=_lt)]   # troops/contact while the camera still moves into the shot, not only settled
        _R=(v['x']-_mt,v['y']-_mt,v['x']+v['w']+_mt,v['y']+v['h']+_mt)
        _o=int(_ov(_R,[(b[0]+min(0.0,_dx),b[1],b[2]+max(0.0,_dx),b[3]) for b in _fp]))
        table.setdefault(rows[k]['kode'],{})['still_war_overlap_px']=_o
        if _o>0: fails.append(f"{rows[k]['kode']}: still covers troops/contact by {_o} px")
    for _kode,_why in MISSING_STILLS: fails.append(f"{_kode}: {_why}")
    for k,n_ in sorted(STILL_EMPTY.items()):   # still box visible without its picture
        table.setdefault(rows[k]['kode'],{})['still_box_without_image_frames']=n_; fails.append(f"{rows[k]['kode']}: still box shown without picture in {n_} frame(s)")
    for k,v in sorted(SYM_LOG.items()):   # fleet symbol: every VENICE pin must get a symbol and it must stand on water (never land)
        for nm_,st_ in v.items():
            table.setdefault(rows[k]['kode'],{}).setdefault('fleet_symbol',{})[nm_]=st_
            if st_!='ok': fails.append(f"{rows[k]['kode']}: fleet symbol beside {nm_} has no free water spot ({st_})")
    for k,v in sorted(TERRAIN_LOG.items()):   # terrain layer (roads/forest/hill labels) must stay off tags, shields, compass and pin rings
        table.setdefault(rows[k]['kode'],{})['terrain_layer']=v
        if v['in_avoid_px']>0: fails.append(f"{rows[k]['kode']}: terrain layer covers tag/pin zone by {v['in_avoid_px']} px")
        if v.get('sea_px',0)>0: fails.append(f"{rows[k]['kode']}: terrain layer drawn on water by {v['sea_px']} px")
    _lg_mode=CFG.get('gates_qa',{}).get('landscape_gate','fail')   # landscape layer: glyphs must stay off tags/pins/blocks (in_avoid_px 0); FAIL keras sejak 2026-12-21 (overlap pin/blok), config lama bisa set 'warn' eksplisit untuk ep1
    for k,v in sorted(LANDSCAPE_LOG.items()):
        table.setdefault(rows[k]['kode'],{})['landscape']=v
        if v['in_avoid_px']>0:
            _m_=f"{rows[k]['kode']}: landscape covers tag/pin/block zone by {v['in_avoid_px']} px"
            if _lg_mode=='fail': fails.append(_m_)
            else: print('LANDSCAPE WARNING',_m_,flush=True)
    for k,v in sorted(SEA_LOG.items()):   # deep sea read as land (trees in the Adriatic, B1-16): tolerance 0.02 % of the frame
        if v is None: continue
        table.setdefault(rows[k]['kode'],{})['sea_as_land_frac']=v
        if v>2e-4: fails.append(f"{rows[k]['kode']}: deep sea read as land ({100*v:.3f} % of the frame) - trees/land wash on water")
    for _s in SHOTS:   # the siege marker defaults to Zara: any other besieged city needs siege_at (B11-19 drew it at Zara, 2026-12-17). War-data shots use the army animation instead.
        if _s.get('siege') and not _s.get('siege_at') and not _s.get('war') and not any(str(p[0]).upper()=='ZARA' for p in _s.get('pins',[])):
            fails.append(f"{_s.get('kode','?')}: siege without siege_at (the marker would be drawn at Zara)")
    if CFG.get('style',{}).get('arrow_rule',{}).get('only_movement'):   # Ridho 2026-12-16: arrow only when the shot is a journey/movement
        for _s in SHOTS:
            _rt=([_s['route']] if _s.get('route') else [])+list(_s.get('routes',[])); _FLOW=set(CFG['style']['arrow_rule'].get('non_movement_kinds',['flow']))
            _mv=[r_ for r_ in _rt if r_[0] not in _FLOW]
            if _mv and not _s.get('movement'): fails.append(f"{_s['kode']}: arrow drawn but shot is not a movement (set movement:true or remove the route)")
            if any(r_[0] in _FLOW for r_ in _rt) and not _s.get('route_label'): fails.append(f"{_s['kode']}: flow route (money/goods) needs a route_label")
    if CFG.get('style',{}).get('background_realms',{}).get('region_wash_dens')==0:   # Ridho 2026-12-16: region = no wash outside the event
        _lvl={_s['kode']:shot_level(_s) for _s in SHOTS}   # tactical keeps its own background wash (0.26): this rule is for region maps only
        for g in gate_region:   # recorded at render time (cache json); older cache entries without the key are covered by the config invariant above
            if g.get('shot') and _lvl.get(g['shot'])=='region' and g.get('wash_bad'): fails.append(f"{g['shot']}: wash on non-event realms {sorted(g['wash_bad'])[:5]}")
    LVR=CFG.get('style',{}).get('label_visibility_rule',{})   # Ridho 2026-12-16: label cut/covered -> 1) move the camera, 2) leader line to a free spot
    if LVR.get('enabled'):
        for g in gate_region:
            lost=sorted({d[0] for d in g.get('dropped',[]) if len(d)>1 and str(d[1]).startswith(('city','label')) and d[0] in LVR.get('story_labels',[])})
            if lost:
                msg=f"{g['shot']}: story label(s) lost {lost}: {' -> '.join(LVR.get('order',[]))}"
                if LVR.get('gate')=='fail': fails.append(msg)
                else: print('LABEL-RULE WARNING',msg,flush=True)
    if not CFG.get('style',{}).get('shield',{}).get('fallback_charge'): fails.append('shield: no fallback_charge, blank city shields possible')
    for g in gate_region:
        if g.get('shield_blank'): fails.append(f"{g['shot']}: blank shield (no emblem) on {sorted(set(g['shield_blank']))}")
    if FIX.get('legend_in_rail') and not CFG.get('legend',{}).get('symbols',{}).get('enabled'): fails.append('legend: rows must carry a symbol (legend.symbols.enabled)')   # Ridho 2026-12-16
    _fsm=CFG.get('gates_qa',{}).get('fullscreen_gate','warn')   # selingan fullscreen (Skipper 2026-12-18 18.14): only block transitions (start 0) or static shots >= 12 s; 3-4 s long; needs a still; max 37 per episode (counted in preflight)
    for _si_,_s_ in enumerate(SHOTS):
        _d_=float(_s_.get('fullscreen_dur') or 0)
        if not _d_ and not _s_.get('fullscreen'): continue
        _why_=None; _sh_=rows[_si_]['vo']['durasi_dtk']; _st_=float(_s_.get('fullscreen_start') or 0)
        if _si_ not in stills: _why_='selingan fullscreen has no still yet'
        elif _d_ and (_s_.get('level')=='war' or _s_.get('war')) and _s_.get('aksi_cerita') in ('tembok-jebol','kota-jatuh','pemimpin-tewas-tertangkap','pasukan-kabur','perjanjian-menyerah'):
            if _d_>3.0+1e-6: _why_=f'selingan war aksi cerita {_d_:g} s > maks 3 s'
            elif _s_.get('kontak_selesai_dtk') is not None and _st_<float(_s_['kontak_selesai_dtk'])-1e-6: _why_=f"selingan war mulai {_st_:g} sebelum kontak selesai {_s_['kontak_selesai_dtk']:g}"
        elif _d_ and not (3.0-1e-6<=_d_<=4.0+1e-6): _why_=f'selingan {_d_:g} s outside 3-4 s'
        elif _d_ and _st_+_d_>_sh_+0.05: _why_=f'selingan {_st_:g}+{_d_:g} s runs past the shot ({_sh_:.1f} s)'
        elif _d_ and _st_>0.05 and _sh_<12.0 and not ((_s_.get('level')=='war' or _s_.get('war')) and _s_.get('aksi_cerita')): _why_=f'static selingan in a shot shorter than 12 s ({_sh_:.1f} s)'
        elif _st_>0.05 and (_s_.get('war') or _s_.get('route') or _s_.get('routes')) and not ((_s_.get('level')=='war' or _s_.get('war')) and _s_.get('aksi_cerita')): _why_='static selingan in a shot with army/route movement'
        if _why_:
            _msg_=f"{_s_.get('kode')}: {_why_}"
            if _fsm=='fail' and 'no still yet' not in _why_: fails.append(_msg_)
            else: print('FULLSCREEN WARNING',_msg_,flush=True)
    _stm=CFG.get('gates_qa',{}).get('still_subject_gate','warn')   # P0 2026-12-18 + T1 2026-12-20: panel covering HARD subject (pin/contact/arrow+head/shields/troops, panel_gate.HARD_KINDS) is a hard FAIL -- choose_slot's hard pass + shrink-to-320 exists so this should never fire; soft overlap (pin label/baked names, relocated/faded) stays warn unless config says fail. war_delay panels enter after the contact X, so war/contact overlap there is not a failure.
    for _k_,_sr_ in sorted(SLOT_REPORT.items()):
        if _sr_.get('hard_overlap_px',0)>0 and not _sr_.get('war_delay') and not SHOTS[_k_].get('fullscreen_dur') and not SHOTS[_k_].get('fullscreen'):
            fails.append(f"{rows[_k_]['kode']}: still panel covers hard subject (pin/contact/arrow/troops) by {_sr_['hard_overlap_px']} px (slot {_sr_.get('slot')} w={_sr_.get('w')} pass={_sr_.get('slot_pass')})")
        elif _sr_.get('soft_overlap_px',0)>0 and _sr_.get('slot_pass') in ('hard','hard_floor','hard_shrink','last_resort'):
            _msg_=f"{rows[_k_]['kode']}: still panel covers soft labels/names by {_sr_['soft_overlap_px']} px (slot {_sr_.get('slot')} w={_sr_.get('w')} pass={_sr_.get('slot_pass')}); hard subject clear"
            if _stm=='fail': fails.append(_msg_)
            else: print('STILL-SUBJECT WARNING',_msg_,flush=True)
    _lgm=CFG.get('gates_qa',{}).get('legend_gate','fail')  # legend gate keras 2026-12-19: data-sheet/duplikat/baris berlebih = FAIL (terbukti 0 false-positive, 87 baris 21 blok); baris basi simbol tak digambar = FAIL juga sejak 14 baris basi dibersihkan dari data-shot (jalur sisa-tag). Config 'warn' melonggarkan semua.
    for _si_,_s_ in enumerate(SHOTS):
        _rows=_s_.get('legend') or []
        for _sev_,_why_ in _vg_legend_violations(_s_,CFG.get('legend',{}).get('max_rows',3),shot_level(_s_)):
            _msg_=f"{_s_.get('kode')}: {_why_}"
            if _sev_=='fail' and _lgm=='fail': fails.append(_msg_)
            else: print('LEGEND WARNING',_msg_,flush=True)
        if shot_level(_s_)=='war' and _rows and not any(leg_kind(_r) in('wash','event_wash') for _r in _rows):
            print('LEGEND NOTE',f"{_s_.get('kode')}: war legend lacks a wash row in data; engine adds one at draw time",flush=True)
    for _k_,_s_ in enumerate(SHOTS):   # deny-list post-render (review Code 2026-12-19): a verified forbidden label that actually got drawn fails, whatever preflight said
        _rend=RENDERED_LABELS.get(_k_)
        _frame_labels=[{'name':_p[0],'text':_p[0]} for _p in _s_.get('pins',[])]+[{'name':_p[0],'text':_p[0]} for _p in _s_.get('shields',[])]+([{'name':_s_['route_label']['text'],'text':_s_['route_label']['text']}] if _s_.get('route_label') else [])+[{'name':_l.get('text',''),'text':_l.get('text','')} for _l in (_s_.get('war') or {}).get('labels',[])]
        if _rend is None and not _s_.get('world'):
            print('DENY NOTE',f"{rows[_k_]['kode']}: rendered labels unknown (old cache); post-render deny check unproven for this shot",flush=True)
        for _v_ in _VG2.deny_violations((_rend or [])+_frame_labels,_DENY_ENTRIES,shot_year_dec(_k_)):
            fails.append(f"{rows[_k_]['kode']}: deny-list label drawn: {_v_}")
    for k,lg in sorted(LABEL_LOG.items()):
        kode=rows[k]['kode']; t=table.setdefault(kode,{})
        for nm,d_ in lg.items():
            t.setdefault('label_to_pin_px',{})[nm]=d_['dist_px']
            lim=GT['label_moved_max_px'] if d_['moved'] else GT['label_pin_max_px']
            if d_['dist_px']>lim: fails.append(f"{kode}: label {nm} {d_['dist_px']} px from its pin (max {lim})")
            if d_['moved'] and not d_['leader']: fails.append(f"{kode}: label {nm} moved without leader line")
    for g in gate_region:
        if g.get('shot') is None: continue
        te=g.get('terrarium')
        if TERR and not te: fails.append(f"{g['shot']}: base map is not Terrarium")
        if te:
            table.setdefault(g['shot'],{})['terrarium']=te
            if te['density_ratio']<GT['density_ratio_min']: fails.append(f"{g['shot']}: DEM density x{te['density_ratio']} < {GT['density_ratio_min']}")
            if te['edge_aa'] is not None and te['edge_aa']<GT['edge_aa_min']: fails.append(f"{g['shot']}: edge anti-alias {te['edge_aa']} < {GT['edge_aa_min']} (stair-steps)")
    for _kode,_qc in sorted(QC_PIXEL_SAMPEL.items()):   # gate piksel lane B atas frame sampel ep2
        from mapstyle.pixel_qc import qc_frame as _qc_frame
        _temuan=_qc_frame(_qc['frame'],furniture=_qc['furniture'],
            label_rects=_qc['label_rects'],sungai=_qc.get('sungai'),level=_qc['level'],
            elemen=_qc.get('elemen'),label_nama=_qc.get('label_nama'),
            label_wajib=_qc.get('label_wajib'),banner_rects=_qc.get('banner_rects'),
            frame_id=_kode,log_path=os.path.join(OUT,'qc-pixel-blok%02d.json'%BLK))
        table.setdefault(_kode,{})['qc_pixel']=[dict(t,bbox=list(t['bbox']) if t['bbox'] else None) for t in _temuan]
        for _t in _temuan:
            if _t['tingkat']=='error': fails.append(f"{_kode}: qc-pixel {_t['kode']}: {_t['pesan']}")
            else: print('QC-PIXEL WARNING',_kode,_t['kode'],_t['pesan'],flush=True)
    return fails,table
if args.gate or FIX.get('qa_gates'):
    _f,_t=run_gates(); json.dump({'audio_events':audio_events(),'panel_slots':{rows[k]['kode']:v for k,v in sorted(SLOT_REPORT.items())},'gates':{'thresholds':GT,'per_shot':_t,'failures':_f}},open(os.path.join(OUT,'engine_report.json'),'w'),indent=1)
    print('GATES', 'PASS' if not _f else 'FAIL (%d)'%len(_f)); [print('  FAIL',x) for x in _f]
    if _f and args.gate: sys.exit(2)
elif QC_PIXEL_SAMPEL:
    from mapstyle.pixel_qc import qc_frame as _qc_frame2
    for _kode,_qc in sorted(QC_PIXEL_SAMPEL.items()):
        _temuan=_qc_frame2(_qc['frame'],furniture=_qc['furniture'],
            label_rects=_qc['label_rects'],sungai=_qc.get('sungai'),level=_qc['level'],
            elemen=_qc.get('elemen'),label_nama=_qc.get('label_nama'),
            label_wajib=_qc.get('label_wajib'),banner_rects=_qc.get('banner_rects'),
            frame_id=_kode,log_path=os.path.join(OUT,'qc-pixel-blok%02d.json'%BLK))
        _err=[t for t in _temuan if t['tingkat']=='error']
        print('QC-PIXEL',_kode,_qc['level'],'FAIL' if _err else 'PASS',
              '(%d error, %d warn, label_rects %d, sungai %s)'
              %(len(_err),len(_temuan)-len(_err),len(_qc['label_rects']),
                'belum dinyatakan renderer' if _qc.get('sungai') is None else len(_qc['sungai'])),flush=True)
        for _t in _temuan: print('  [%s] %s %s'%(_t['tingkat'],_t['kode'],_t['pesan']),flush=True)
print('done', 'frames' if sel else silent)
