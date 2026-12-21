"""Animation test with real VO (~76 s, 1280x720, 30 fps): v3.3 prolog roll-call (K13a)
+ synchronic slice 1204 with N05 (K13b).

Reuses mockup.py (camera/geo), mockup3.py (anchor pin, phase bar, slice tags, slice
card), mockup4.py (family pins/tags, roll-call places), rail2.py (R3 rail: phase bar
+ family tracker), collage.py (pieces, rail chrome, subtitles).

v4 (2026-12-09, revisi Opus review ulang + G2 penuh): label dinamis dibaca LANGSUNG per (shot, polity)
dari manifest v2 (font 44, geser <= 0,5x, pusat di poligon, leader line) — tidak lagi menghitung
tabrakan sendiri (algoritma lama 1,5x/3x menggeser label keluar polity); pin G digeser tampilannya
14 px (225 derajat) + titik benar bertangkai bila berdekatan dengan pin A (B3).
v3 (2026-12-09): + label dinamis B1/L16 rev. — dibaca dari
label_dinamis_detail.json (manifest, hanya baca): prolog Venice + Pisa (fade bersama
pin A/G; Angevin/Ayyubid sudah baked), irisan Ghurid (fade bersama tag OXUS).
Label dinamis duduk di lapis yang sama dengan label baked (DI ATAS pin, DI BAWAH tag).
Keluaran v3: anim_keluarga_speed92_v3.mp4 + qc_v92v3_f*.png (MC_TAG/MC_QCPREFIX).

Timeline (VO asli; jeda antarbaris 0,35 dtk — rakitan sementara, BUKAN rakitan resmi):
  Prolog S003-S012 (vo-v3.2) — pin keluarga masuk lewat slap mengikuti jadwal B4
  (onset baris, atau onset kata [ESTIMASI] proporsi karakter: S005 Normandy,
  S008 Egypt, S010 numbers; S009/S010/S012 denyut tanpa tag baru; pin F di S011);
  pelacak R3 menyala baris demi baris; kursor phase bar di BEFORE.
  Irisan 1204 dengan N05 (vo-v3.3) — anchor utuh -> pecah; tag lokasi masuk sesuai
  urutan yang diucapkan; kursor phase bar pindah ke segmen 1204. Tahan 2 dtk di akhir.

Catatan adaptasi (menyimpang dari spesifikasi, hanya untuk tes ini):
  - Drift kamera 0,08 %/dtk (bukan 0,5) + reset saat potong ke irisan, supaya ketujuh
    pin dunia tetap di layar dan tag tepi (Song China) tidak terpotong rel selama prolog.
    Offset tag diskalakan mengikuti zoom kamera agar posisi relatif terhadap peta tetap.
  - Anchor pin masuk bersama pin keluarga B di S004 (bukan sejak t=0): pin B dan
    anchor berbagi titik Konstantinopel, jadi anchor-lah yang di-slap sebagai pin B.
  - Kartu prolog konstan selama prolog (tanpa efek ketik); subtitle membawa kata-kata.

Usage (dari folder scripts skill ini):
  MC_WORK=~/workspace/map-collage python3 anim_keluarga.py [--frames 900,1851]
"""
import json, math, os, re, subprocess, sys, wave
from multiprocessing import Pool
from PIL import Image, ImageDraw
import paths
import mockup as M
import mockup3 as m3
import mockup4 as m4
import rail2
from collage import *

FPS = 30
GAP = 0.35          # jeda antarbaris (rakitan sementara)
TAIL = 2.0          # tahan akhir
DRIFT = 0.0008      # 0,08 %/dtk (lihat catatan adaptasi)
WORLD_Z = MAP_H / (M.BASE.height * MAP_W / M.BASE.width)
CONST = (41.01, 28.98)
TAG = os.environ.get('MC_TAG', 'speed92_v4')          # v4: nama keluaran (video/audio/seg)
SEG_PREFIX = os.environ.get('MC_SEGPREFIX', 'ak92v4')
QC_PREFIX = os.environ.get('MC_QCPREFIX', 'qc_v92v4')
# B1 (Opus review ulang, 2026-12-09) — MENUNGGU pilihan Skipper: bila MC_PROLOG_BASE diisi
# (path peta-dunia-1204-plain-v4.png), prolog memakai base POLOS (tanpa wash); bila kosong,
# prolog memakai base ber-wash (keadaan v2/v3, k=0,45). Irisan 1204 selalu base ber-wash.
PROLOG_BASE_PATH = os.environ.get('MC_PROLOG_BASE', '')

# ---------------------------------------------------------------- data: naskah + VO
PROJ = os.path.join(os.path.dirname(paths.WORK.rstrip(os.sep)), 'produksi-1204')
SCRIPT = os.path.join(PROJ, 'naskah', 'naskah-1204-v3.3-susun-ulang.md')
ASSETS = json.load(open(os.path.join(PROJ, 'assets.json'), encoding='utf-8'))
VO32 = os.path.join(PROJ, 'vo-v3.2')
VO33 = os.path.join(PROJ, 'vo-v3.3')

_pat = re.compile(r"^- \*\*(S\d{3}|N\d{2})\*\*\s*(?:★BARU|✎EDIT)?\s*—\s*(.*)$", re.M)
TEXT = {m.group(1): m.group(2).strip() for m in _pat.finditer(open(SCRIPT, encoding='utf-8').read())}

PROLOG_IDS = [f'S{n:03d}' for n in range(3, 13)]
# pin keluarga per baris prolog: (keluarga, (lat, lon) tempat cerita itu 'tinggal')
# F di (26.0, 115.0) Ganzhou, Jiangxi selatan — BUKAN Hangzhou (30.25, 120.17)
# dan BUKAN Jiangxi (28.0, 114.0): dengan geo() benar (K14) disc pin r=14 px
# layar hanya 0,9 px dari wash Jin untuk Hangzhou dan 1,9 px untuk Jiangxi —
# keduanya praktis menyentuh merah Jin. Ganzhou: 9,7 px ke wash Jin, masih
# Southern Song (PIP Cliopatria), di daratan hijau; ujung selatan disc
# menyentuh pantai (laut netral, tanpa label/warna asing — seperti pin
# pesisir Venesia/Pisa/Konstantinopel). JANGAN kembalikan ke Hangzhou/Jiangxi.
# B4 (Opus review Song v2, 2026-12-09) — jadwal pin/tag prolog:
#   keluarga -> (baris, kata-pemicu | None). t_in = onset baris bila kata None;
#   bila kata ada, t_in = onset baris + proporsi karakter kata dalam baris —
#   [ESTIMASI] (proporsi karakter, BUKAN onset kata terukur; K17 tetap GAGAL
#   sampai ada forced alignment).
#   S004 B onset (Constantinople kata pertama) · S005 C kata TERAKHIR 'Normandy'
#   S006 E onset · S008 A onset + D kata 'Egypt' (dua pin satu baris) ·
#   S009 tanpa pin baru (D berdenyut di kata 'city') · S010 G kata 'numbers'
#   (tag 'NUMBERS · PISA', lihat m4.PROLOG), E berdenyut di kata 'steppe' ·
#   S011 F (PINDAH dari S012; S011 tak menyebut tempat, Song kini berlabel) ·
#   S012 tanpa tag baru, ketujuh pin berdenyut.
PIN_T = {'B': ('S004', None), 'C': ('S005', 'Normandy'), 'E': ('S006', None),
         'A': ('S008', None), 'D': ('S008', 'Egypt'), 'G': ('S010', 'numbers'),
         'F': ('S011', None)}
# denyut tanpa tag baru: (keluarga, baris, kata-pemicu) — [ESTIMASI] sama seperti di atas
PULSE_T = [('D', 'S009', 'city'), ('E', 'S010', 'steppe')]
PIN_PLACE = {'A': 'Venice', 'B': 'Constantinople', 'C': 'Normandy', 'D': 'Egypt',
             'E': 'The steppe', 'F': 'Song China', 'G': 'Pisa'}


def ease_io(p): return 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, p)))
def ease_out3(p): p = max(0.0, min(1.0, p)); return 1 - (1 - p) ** 3
def clamp01(p): return max(0.0, min(1.0, p))


def slap_env(t, t_in):
    f = (t - t_in) * FPS
    if f < 0: return 0.0, 0.0
    keys = [(0, 1.12), (2, 0.97), (4, 1.0)]
    if f >= 4: s = 1.0
    else:
        for (f0, s0), (f1, s1) in zip(keys, keys[1:]):
            if f0 <= f <= f1: s = s0 + (s1 - s0) * (f - f0) / (f1 - f0)
    return s, min(1.0, 0.35 + f * 0.35)


def peel_env(t, t_out):
    f = (t - t_out) * FPS
    if f < 0: return 1.0, 1.0
    p = clamp01(f / 5)
    return 1.0 - 0.15 * p, 1.0 - p


def piece_env(t, t_in, t_out):
    s, a = slap_env(t, t_in)
    if t_out is not None and t >= t_out:
        s2, a2 = peel_env(t, t_out); s, a = s * s2, a * a2
    return s, a


def paste_env(c, img, x, y, s, a):
    if a <= 0: return
    if s != 1.0:
        w, h = img.size; img = img.resize((max(1, int(w * s)), max(1, int(h * s))), Image.BICUBIC)
        x, y = x + (w - img.width) / 2, y + (h - img.height) / 2
    if a < 1:
        img = img.copy(); img.putalpha(img.getchannel('A').point(lambda v: int(v * a)))
    c.alpha_composite(img, (int(x), int(y)))


def draw_dyn_label(c, cam, spec, alpha):
    """Satu label dinamis B1 di posisi base (spec['x'], spec['y']) -> layar.
    Alegreya miring, tinta INK + halo krem, anchor tengah (mm)."""
    if alpha <= 0 or not spec:
        return
    sx, sy = cam.to_screen(spec['x'], spec['y'])
    size = max(8, int(round(DYN_FONT_PX * cam.s)))
    f = font('serif_i', size)
    d0 = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
    tw = int(d0.textlength(spec['label'], font=f)) + 12
    th = size + 10
    tile = Image.new('RGBA', (tw, th), (0, 0, 0, 0))
    ImageDraw.Draw(tile).text((tw / 2, th / 2), spec['label'], font=f,
                              fill=DYN_INK + (255,), stroke_width=1,
                              stroke_fill=DYN_HALO + (255,), anchor='mm')
    if alpha < 1:
        tile.putalpha(tile.getchannel('A').point(lambda v: int(v * alpha)))
    if spec.get('leader_line') and alpha > 0.5:
        # leader tipis dari tepi kotak teks ke titik jangkar (di dalam poligon polity)
        ax_, ay_ = cam.to_screen(spec['x_ref'], spec['y_ref'])
        ex = min(max(ax_, sx - tw / 2), sx + tw / 2)
        ey = min(max(ay_, sy - th / 2), sy + th / 2)
        d_ = ImageDraw.Draw(c)
        d_.line([ex, ey, ax_, ay_], fill=DYN_INK + (255,), width=1)
        d_.ellipse([ax_ - 2, ay_ - 2, ax_ + 2, ay_ + 2], fill=DYN_INK + (255,))
    c.alpha_composite(tile, (int(sx - tw / 2), int(sy - th / 2)))


def dyn_leader_seg(cam, spec):
    """Segmen leader_line label dinamis ((ex, ey) -> (ax_, ay_)) seperti yang digambar
    draw_dyn_label, atau None bila spec tak punya leader_line. Dipakai S1 builder
    (anim_3menit._segmen_penutup): garis tipis 1 px ini menutupi label di bawahnya
    (kasus: leader 'France' melintasi label base 'Angevin Empire', 15 px, SH025).
    Geometri disalin dari draw_dyn_label supaya S1 dan render sepakat."""
    if not spec.get('leader_line'):
        return None
    sx, sy = cam.to_screen(spec['x'], spec['y'])
    size = max(8, int(round(DYN_FONT_PX * cam.s)))
    f = font('serif_i', size)
    d0 = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
    tw = int(d0.textlength(spec['label'], font=f)) + 12
    th = size + 10
    ax_, ay_ = cam.to_screen(spec['x_ref'], spec['y_ref'])
    ex = min(max(ax_, sx - tw / 2), sx + tw / 2)
    ey = min(max(ay_, sy - th / 2), sy + th / 2)
    return ((ex, ey), (ax_, ay_))


def dyn_screen_rect(cam, spec, pad=2):
    """Kotak layar label dinamis (untuk diblokir di Layout supaya tag tidak menutupinya)."""
    sx, sy = cam.to_screen(spec['x'], spec['y'])
    hw = len(spec['label']) * DYN_CHAR_W * cam.s / 2
    hh = DYN_FONT_PX * cam.s / 2
    return (sx - hw - pad, sy - hh - pad, sx + hw + pad, sy + hh + pad)


def dyn_core_rect(cam, spec):
    """Kotak INTI tinta label dinamis (Fase B 2026-12-11, Opus review v7 Temuan 4
    butir 1): kotak glif TERUKUR (textlength x tinggi font, geometri sama dengan
    tile draw_dyn_label tanpa margin +12/+10), BUKAN kotak estimasi dyn_screen_rect
    (len x DYN_CHAR_W). Leader hanya menyembunyikan label bila melintasi kotak ini
    — garis yang hanya menyentuh tepi kotak estimasi / halo tidak menyembunyikan.
    Dipakai _label_vis (anim_3menit) untuk uji lintasan-inti."""
    sx, sy = cam.to_screen(spec['x'], spec['y'])
    size = max(8, int(round(DYN_FONT_PX * cam.s)))
    f = font('serif_i', size)
    d0 = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
    tw = d0.textlength(spec['label'], font=f)
    return (sx - tw / 2, sy - size / 2, sx + tw / 2, sy + size / 2)


# ---------------------------------------------------------------- timeline
SEGS = []
_t = 0.0
for lid in PROLOG_IDS:
    SEGS.append(dict(id=lid, text=TEXT[lid], start=_t, dur=ASSETS['durasi_wav_dtk'][lid],
                     onset=ASSETS['onset_s'][lid], wav=os.path.join(VO32, lid + '.wav')))
    _t += ASSETS['durasi_wav_dtk'][lid] + GAP
SLICE_START = _t
N05 = dict(id='N05', text=TEXT['N05'], start=SLICE_START, dur=ASSETS['durasi_wav_dtk']['N05'],
           onset=ASSETS['onset_s']['N05'], wav=os.path.join(VO33, 'N05.wav'))
TOTAL = SLICE_START + N05['dur'] + TAIL
NFRAMES = int(round(TOTAL * FPS))
ANCHOR_IN = next(s['start'] + s['onset'] for s in SEGS if s['id'] == 'S004')

# ---- jadwal B4 terhitung (butuh SEGS): t_in pin per keluarga + denyut tanpa tag
SEG_BY_ID = {s['id']: s for s in SEGS}


def _word_t(seg, word):
    """[ESTIMASI] onset kata = onset baris + proporsi karakter kata dalam baris
    (K17: proporsi karakter hanya untuk animatic; onset kata terukur butuh
    forced alignment). word None -> onset baris."""
    if word is None:
        return seg['start'] + seg['onset']
    return seg['start'] + seg['onset'] + (seg['text'].index(word) / len(seg['text'])) * seg['dur']


PIN_IN = {fam: _word_t(SEG_BY_ID[lid], w) for fam, (lid, w) in PIN_T.items()}
PIN_LINE = {fam: lid for fam, (lid, _w) in PIN_T.items()}
PIN_POS = {fam: ll for fam, ll, _ in m4.PROLOG}   # keluarga -> (lat, lon) pin
PULSES = [(fam, _word_t(SEG_BY_ID[lid], w)) for fam, lid, w in PULSE_T]
PULSES += [(fam, SEG_BY_ID['S012']['start'] + SEG_BY_ID['S012']['onset']) for fam in 'ABCDEFG']  # S012: ketujuh pin berdenyut


# ---------------------------------------------------------------- label dinamis B1/L16 rev (v3)
# Dibaca dari manifest label_dinamis_detail.json (HANYA BACA — jangan ubah manifest).
# Aturan tabrakan + konstanta SAMA PERSIS dengan bangun_manifest_label.py
# (FONT_PX 38, CHAR_W 19,8, geser 8 arah 1,5x/3x tinggi huruf, leader bila mentok).
# Yang tampil di tes ini:
#   prolog: Venice + Pisa (fade bersama pin A/G; Angevin/Ayyubid SUDAH baked).
#   irisan N05: Ghurid saja (fade bersama tag OXUS · ANDKHUD) — label M1
#     (Latin/Nicaea/Trebizond/Epirus) TIDAK tampil: L16 menempelkannya pada
#     overlay M1, dan tes ini tidak merender M1; keempatnya di Z1 menumpuk
#     di sekitar anchor Konstantinopel tanpa garis partisi.
# Gaya B1: Alegreya miring (serif_i), tinta INK + halo krem (sama dgn label baked);
# em 38 px base -> round(38*cam.s) px layar (~11 px @720p Z1, cap ~7,7 px).
_DYN_OK = True
try:
    DYN_MANIFEST = json.load(open(os.environ.get(
        'MC_LABEL_DINAMIS_DETAIL',
        os.path.join(paths.WORK, 'img', 'label_dinamis_detail.json')), encoding='utf-8'))
    DYN_FONT_PX = DYN_MANIFEST.get('font_px_base', 44)
    DYN_CHAR_W = DYN_MANIFEST.get('char_w_px_base', 22.9)
    DYN_STEP = 0.5 * DYN_FONT_PX
    DYN_DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
    DYN_INK = (52, 40, 28)       # = INK render script (label baked)
    DYN_HALO = (244, 236, 216)   # = HALO render script
    BAKED_BOXES = json.load(open(paths.LABELS, encoding='utf-8'))  # label_boxes.json
except Exception as _e:  # manifest tak ada -> animasi jalan tanpa label dinamis
    print('label dinamis NONAKTIF (%s)' % _e, flush=True)
    _DYN_OK = False
    DYN_MANIFEST, DYN_FONT_PX, DYN_CHAR_W, DYN_STEP = {}, 44, 22.9, 22.0
    DYN_DIRS, DYN_INK, DYN_HALO, BAKED_BOXES = [], (52, 40, 28), (244, 236, 216), []
DYN_SHORT = {'Republic of Venice': 'Venice', 'Republic of Pisa': 'Pisa',
             'Ghurid Dynasty': 'Ghurid'}


def _dyn_box(x, y, label):
    w = len(label) * DYN_CHAR_W
    return [x - w / 2, y - DYN_FONT_PX / 2, x + w / 2, y + DYN_FONT_PX / 2]


def _dyn_overlap(a, b):
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])


def _shot_with(names):
    """Shot PERTAMA di manifest yang memuat SEMUA `names` (tampil). Catatan: shot prolog
    SH003-SH012 TIDAK punya entri Venice/Pisa/Ghurid di manifest (plan menaruh nama tempat pin
    di mt.pin_keluarga tanpa teks, jadi gerbang per-shot tidak mewajibkannya) — animatic tetap
    memperlihatkan Venice + Pisa (keputusan B1 v3), posisinya diambil dari entri manifest."""
    per = {}
    for e in DYN_MANIFEST['entri']:
        if e.get('tampil', True):
            per.setdefault(e['shot'], set()).add(e['polity'])
    return next(sh for sh in sorted(per) if set(names) <= per[sh])


def resolve_dyn(names, shot_id):
    """v4: ambil entri manifest PER (shot, polity) — posisi/geser/leader sudah diputuskan
    builder manifest (geser <= 0,5x tinggi huruf, pusat di poligon). Entri leader_line:
    (x, y) = titik jangkar DI DALAM poligon (ujung leader); teks digambar di kotak bebas
    terdekat (heuristik animatic: 8 arah, 2x-6x tinggi huruf, tanpa menimpa label baked /
    label lain) dengan leader tipis ke jangkar. Engine 2 yang memutuskan tepi laut sebenarnya."""
    if not _DYN_OK:
        return {}
    # shot_id None -> tiap polity memakai shot PERTAMA yang memuatnya (Venice dan Pisa tak pernah
    # satu shot di manifest); kotak antar-label tetap dicek bersama (placed).
    ent = {}
    for nama in names:
        # Jalur plan non-pilot (perbaikan tes 30 dtk 2026-12-10 butir 1): manifest episode lain
        # boleh tidak memuat Venice/Pisa/Ghurid. Polity yang tidak ada di manifest dilewati
        # (label itu tidak digambar — bukan dikarang); dulu StopIteration saat impor, sehingga
        # adapter uji 30 dtk harus menyuntik entri Pisa/Ghurid palsu.
        try:
            sh = shot_id or _shot_with([nama])
            ent[nama] = next(e for e in DYN_MANIFEST['entri'] if e['shot'] == sh and e['polity'] == nama)
        except StopIteration:
            continue
    names = [n for n in names if n in ent]
    placed, out = [], {}
    for nama in sorted(names, key=lambda k: (ent[k]['x'], ent[k]['y'])):
        e = ent[nama]
        assert e.get('tampil', True), f'{nama} tersembunyi di {e["shot"]}'
        label = DYN_SHORT[nama]
        x, y = e['x'], e['y']
        lx, ly = x, y
        if e['leader_line']:
            ok = None
            for mult in (2, 3, 4, 5, 6):
                for dx, dy in DYN_DIRS:
                    n_ = math.hypot(dx, dy)
                    cx, cy = x + dx / n_ * mult * DYN_FONT_PX * 1.5, y + dy / n_ * mult * DYN_FONT_PX
                    nb = _dyn_box(cx, cy, label)
                    if not any(_dyn_overlap(nb, bb) for bb in BAKED_BOXES) and not any(_dyn_overlap(nb, pb) for pb in placed):
                        ok = (cx, cy); break
                if ok: break
            if ok: lx, ly = ok
        placed.append(_dyn_box(lx, ly, label))
        out[nama] = dict(label=label, x=lx, y=ly, x_ref=x, y_ref=y,
                         digeser_px=e.get('digeser_px'), leader_line=bool(e['leader_line']), shot=e['shot'])
    return out


DYN_PROLOG = resolve_dyn(['Republic of Venice', 'Republic of Pisa'], None) if _DYN_OK else {}
DYN_SLICE = resolve_dyn(['Ghurid Dynasty'], None) if _DYN_OK else {}


def wrap(text, width=42):
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if len(t) <= width: cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines


def cues_for(seg):
    lines = wrap(seg['text'])
    total = sum(len(l) for l in lines)
    cues, t, i = [], seg['start'], 0
    while i < len(lines):
        grp = lines[i:i + 2]; i += len(grp)
        d = seg['dur'] * sum(len(l) for l in grp) / total
        cues.append([t, t + d, grp]); t += d
    cues[-1][1] = seg['start'] + seg['dur']
    return cues


CUES = [c for s in SEGS + [N05] for c in cues_for(s)]


def sub_at(t):
    for t0, t1, grp in CUES:
        if t0 <= t < t1:
            return (grp + ['', ''])[:2]
    return ('', '')


def t_year(t):
    if t < SLICE_START:
        return 1198.0 + 6.0 * min(t / SLICE_START, 1.0)
    return 1204.6


# ---------------------------------------------------------------- build pieces once
def pin_tile(col, size=40, r=7):
    # B3 (Opus review Song v2, 2026-12-09): zoom <= 1,2 -> inti 7 + cincin 3
    # (jejak r=10 px @1280); zoom > 1,2 -> inti 11 + cincin 3 (r=14).
    # build() memilih r dari zoom kamera dunia; slap maks 1,12 (slap_env).
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im); c = size // 2
    d.ellipse([c - r - 3, c - r - 3, c + r + 3, c + r + 3], fill=(252, 246, 232, 255))
    d.ellipse([c - r, c - r, c + r, c + r], fill=col + (255,))
    return im


def anchor_tile(state):
    im = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(im); c, r = 32, 13
    d.ellipse([c - r - 4, c - r - 4, c + r + 4, c + r + 4], fill=(252, 246, 232, 255))
    col = rail2.fcol('A')
    if state == 'intact':
        d.ellipse([c - r, c - r, c + r, c + r], outline=col, width=4)
        mk_star(im, c, c, 8)
    else:
        for a0 in (20, 140, 260):
            d.arc([c - r, c - r, c + r, c + r], a0, a0 + 95, fill=col, width=4)
        d.line([(c - 6, c - 6), (c + 6, c + 6)], fill=INK, width=3)
        d.line([(c - 6, c + 6), (c + 6, c - 6)], fill=INK, width=3)
    return im


TILES = {}
ANCHOR = {}
CARDS = {}
PIN_R = 7
CAM0_S = None       # zoom kamera settled (untuk skala offset tag mengikuti drift)


def build():
    global CAM0_S, PIN_R
    cam0, _, L0 = M.world_cam()
    CAM0_S = cam0.s
    # B3: jejak pin mengikuti zoom kamera dunia (<= 1,2 -> inti 7; > 1,2 -> inti 11).
    # Tes ini di Z1 (zoom ~1,049, drift 0,08 %/dtk) jadi seluruhnya memakai inti 7.
    pin_r = PIN_R = 7 if cam0.zoom <= 1.2 else 11
    dummy = Image.new('RGBA', (W, H))
    # family pins + tags (prolog roll-call): block ALL pin points first, then place
    # tags in PROLOG order (A..G) — same as mockup4 p1, so the designed OFFS win.
    pts = {}
    for fam, ll, _place in m4.PROLOG:
        pts[fam] = cam0.to_screen(*M.geo(*ll))
        L0.block(pts[fam][0] - 16, pts[fam][1] - 16, pts[fam][0] + 16, pts[fam][1] + 16)
    # B1/L16 rev (v3): blokir kotak label dinamis di layout supaya tag tidak menutupinya.
    for _spec in DYN_PROLOG.values():
        L0.block(*dyn_screen_rect(cam0, _spec))
    for fam, ll, place in m4.PROLOG:
        tag_img = m4.ftag(fam, place, 40 + 'ABCDEFG'.index(fam))
        x, y, w, h = L0.place(dummy, tag_img, pts[fam], m4.OFFS[fam] + [(16, 16), (-120, 16)], max_dist=200)
        TILES[fam] = dict(kind='pin', img=pin_tile(rail2.fcol(fam), r=pin_r), place=ll,
                          t_in=PIN_IN[fam], t_out=SLICE_START,
                          tag=tag_img, tag_off=(x - pts[fam][0], y - pts[fam][1]))
    # anchor tiles (intact = pin B at S004; fallen = slice)
    ANCHOR['intact'] = anchor_tile('intact')
    ANCHOR['fallen'] = anchor_tile('fallen')
    # slice tags on a FRESH layout (new scene: prolog pieces are gone by the cut,
    # so the slice gets its own layout pass — same as mockup3 g3)
    _, _, L1 = M.world_cam()
    dummy1 = Image.new('RGBA', (W, H))
    # B1/L16 rev (v3): blokir kotak label dinamis irisan (Ghurid) supaya tag OXUS tidak menutupinya.
    for _spec in DYN_SLICE.values():
        L1.block(*dyn_screen_rect(cam0, _spec))
    _slice = {e[4]: e for e in m3.SLICE}
    # B4 (Opus review Song v2, 2026-12-09): tag irisan N05 — 'NORMANDY · ROUEN · JUN',
    # 'OXUS · ANDKHUD 1204', 'BENGAL · NADIA 1204' (teks kunci = m3.SLICE);
    # CONSTANTINOPLE dan STEPPE tetap. t_in = proporsi karakter kata [ESTIMASI]
    # (K17: bukan onset kata terukur; butuh forced alignment).
    for _i, (name, txt) in enumerate((('Constantinople', 'CONSTANTINOPLE · 12–13 APR'),
                      ('Normandy', 'NORMANDY · ROUEN · JUN'), ('steppe', 'STEPPE · 1204'),
                      ('Oxus', 'OXUS · ANDKHUD 1204'), ('Bengal', 'BENGAL · NADIA 1204'))):
        if name == 'Constantinople':
            la, lo, offs = CONST[0], CONST[1], [(-120, 22), (-200, 18), (-60, 30)]
            fam = 'A'
        else:
            la, lo, _k, fam, _t, offs = _slice[txt]
        t_in = N05['start'] + N05['onset'] + (N05['text'].index(name) / len(N05['text'])) * N05['dur']
        p = cam0.to_screen(*M.geo(la, lo))
        L1.block(p[0] - 10, p[1] - 10, p[0] + 10, p[1] + 10)
        tag_img = tag(txt, 50 + _i, 11, bg=rail2.fcol(fam), angle=(_i % 5 - 2) * 0.8)
        x, y, w, h = L1.place(dummy1, tag_img, p, offs, max_dist=110)
        TILES['slice_' + name] = dict(kind='slice', img=tag_img, place=(la, lo),
                                      t_in=t_in, t_out=None, off=(x - p[0], y - p[1]))
    CARDS['prolog'] = m3.card_with_family('1198–1210', ['Three continents.', 'One fall.'], '*', 41)
    CARDS['slice'] = m3.card_with_family('1204', ['One year.'], '*', 35)


_PROLOG_BASE = None


def camera(t):
    global _PROLOG_BASE
    if t < SLICE_START:
        z = WORLD_Z * (1 + DRIFT * t)
    else:
        z = WORLD_Z * (1 + DRIFT * (t - SLICE_START))
    base = M.BASE_NL
    if PROLOG_BASE_PATH and t < SLICE_START:      # B1 opsi (b): prolog tanpa wash (menunggu Skipper)
        if _PROLOG_BASE is None:
            _PROLOG_BASE = Image.open(PROLOG_BASE_PATH).convert('RGB')
            assert _PROLOG_BASE.size == M.BASE_NL.size, (_PROLOG_BASE.size, M.BASE_NL.size)
        base = _PROLOG_BASE
    # B3: dasar TANPA label (M.BASE_NL); lapisan label dikomposit di frame() di atas pin.
    return M.Camera(base, base.width / 2, base.height / 2, min(z, ZOOM_MAX))


_VIS_BBOX = {}


def vis_bbox(img):
    """Kotak bagian TAMPAK tag (alpha >= 200). Gambar tag membawa bantalan transparan
    (bayangan/kertas robek ~14-22 px); leader lama menjepit ke batas GAMBAR (x+8..x+w-10) sehingga
    ujungnya jatuh di bantalan — di luar kertas — dan tampak melayang (cacat Skipper f1650)."""
    k = id(img)
    if k not in _VIS_BBOX:
        bb = img.getchannel('A').point(lambda v: 255 if v >= 200 else 0).getbbox()
        _VIS_BBOX[k] = bb or (0, 0, img.width, img.height)
    return _VIS_BBOX[k]


def leader_geom(dot, r_dot, tag_xy, img, s=1.0):
    """Ujung leader: (n, e) = titik pada tepi kotak TAMPAK tag terdekat ke `dot` (titik TAMPIL
    cakram, bukan titik benar yang digeser aturan B3) dan titik pada tepi cakram (jari-jari r_dot
    dari pusat dot) ke arah n. None bila tag sudah menempel di cakram (jarak < 3 px)."""
    x0, y0, x1, y1 = vis_bbox(img)
    cx_, cy_ = img.width / 2, img.height / 2
    bx0, by0 = tag_xy[0] + cx_ + (x0 - cx_) * s, tag_xy[1] + cy_ + (y0 - cy_) * s
    bx1, by1 = tag_xy[0] + cx_ + (x1 - cx_) * s, tag_xy[1] + cy_ + (y1 - cy_) * s
    n = (min(max(dot[0], bx0 + 1), bx1 - 1), min(max(dot[1], by0 + 1), by1 - 1))
    d = math.hypot(n[0] - dot[0], n[1] - dot[1])
    if d - r_dot < 3: return None
    u = ((n[0] - dot[0]) / d, (n[1] - dot[1]) / d)
    return n, (dot[0] + u[0] * (r_dot - 1), dot[1] + u[1] * (r_dot - 1))


def leader(c, dot, r_dot, tag_xy, img, s, a, seed):
    if a <= 0.5: return None
    g = leader_geom(dot, r_dot, tag_xy, img, s)
    if g is None: return None
    n, e = g
    ink_path(c, [n, e], width=2, dash=(3, 4), seed=seed)
    d = ImageDraw.Draw(c)       # tutup bulat tinta di kedua ujung: pasti menyentuh tag dan cakram
    for q in (n, e): d.ellipse([q[0] - 1.5, q[1] - 1.5, q[0] + 1.5, q[1] + 1.5], fill=INK)
    # B1 (animatic 3 mnt): segmen padat di ujung pin. Ujung garis putus-putus
    # (e) tersembunyi di bawah cakram pin/anchor, dan fase putus-putus bisa
    # menyisakan celah 4–9 px di bawah tepi cakram (cek_leader ambang 2 px).
    # Segmen padat 8 px dari e ke arah tag menjamin tinta tampak menyentuh
    # cakram — ia mulai di dalam cakram lalu keluar menembus tepinya.
    # Rev. 2026-12-10 (rakit segmen-01): e dihitung di r_dot-1 dari pusat, yaitu
    # di tepi LUAR bintang (ujung bintang 11 px, lembah ~8 px) — bila arah ke tag
    # jatuh di dekat lembah, tinta mulai 2–3 px di luar glif bintang dan
    # cek_leader mengukur celah 2,83 px (ambang 2 px; SH014 ev_011 ROME).
    # Segmen padat kini mulai 4 px SEBELUM e (ke arah pusat) supaya tinta pasti
    # menumpang glif cakram/bintang — jaminan 'menyentuh' yang dijanjikan komentar.
    _dx, _dy = e[0] - dot[0], e[1] - dot[1]
    _L = math.hypot(_dx, _dy)
    if _L > 0:
        _ux, _uy = _dx / _L, _dy / _L
        d.line([(e[0] - _ux * 4, e[1] - _uy * 4), (e[0] + _ux * 8, e[1] + _uy * 8)], fill=INK, width=2)
    # (Fase B 2026-12-11, T2 review Opus v6 segmen-01 v6): tambat ujung leader ke
    # tepi tag. leader_geom menjepit n ke tepi kotak TAMPAK tag +1 px, tapi bila
    # sudut kotak itu transparan (tepi sobek chip tag — kasus nyata tag FUSTAT
    # ev_012: n=(840,379) di dalam kotak, jejak tag terdekat (839,385), celah
    # 6,08 px > ambang 2 px; 18 frame GAGAL), tinta putus-putus berhenti di
    # piksel transparan dan cek_leader mengukur celah. Segmen padat 12 px dari n
    # ke arah pusat tag menjembatani sudut transparan itu: bagian yang jatuh di
    # atas chip buram tersembunyi di bawah tempelan tag (tag digambar sesudah
    # leader), bagian yang jatuh di atas sudut transparan tampak dan menyentuh
    # jejak. Panjang dibatasi jarak n->pusat tag supaya tidak menembus sisi jauh
    # kotak (segmen dari titik tepi menuju pusat selalu di dalam kotak).
    _vx, _vy = n[0] - dot[0], n[1] - dot[1]
    _Ln = math.hypot(_vx, _vy)
    if _Ln > 0:
        _ux, _uy = _vx / _Ln, _vy / _Ln
        _x0, _y0, _x1, _y1 = vis_bbox(img)
        _cx_ = img.width / 2
        _cy_ = img.height / 2
        _ccx = tag_xy[0] + _cx_ + ((_x0 + _x1) / 2 - _cx_) * s
        _ccy = tag_xy[1] + _cy_ + ((_y0 + _y1) / 2 - _cy_) * s
        _dc = math.hypot(_ccx - n[0], _ccy - n[1])
        _ext = min(12.0, _dc)
        if _ext > 0:
            d.line([(n[0], n[1]), (n[0] + _ux * _ext, n[1] + _uy * _ext)], fill=INK, width=2)
    return g


# ---------------------------------------------------------------- frame
def frame(fi):
    t = fi / FPS
    cam = camera(t)
    sc = cam.s / CAM0_S          # offset tag ikut zoom kamera (posisi relatif terhadap peta tetap)
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    c.paste(cam.render(), (0, 0))
    ax, ay = cam.to_screen(*M.geo(*CONST))
    # anchor (pin B at S004; flips intact -> fallen at the slice cut)
    if t >= ANCHOR_IN:
        state = 'intact' if t < SLICE_START else 'fallen'
        if t < SLICE_START:
            s, a = slap_env(t, ANCHOR_IN)
        else:
            s, a = 1.0, 1.0
        paste_env(c, ANCHOR[state], ax - 32, ay - 32, s, a)
        if ANCHOR_IN <= t < ANCHOR_IN + 0.8:
            pulse_ring(c, ax, ay, 10 + 26 * ease_out3((t - ANCHOR_IN) / 0.8),
                       0.7 * (1 - (t - ANCHOR_IN) / 0.8))
        if SLICE_START <= t < SLICE_START + 0.8:
            pulse_ring(c, ax, ay, 10 + 26 * ease_out3((t - SLICE_START) / 0.8),
                       0.7 * (1 - (t - SLICE_START) / 0.8))
    # B3 urutan lapis: tanpa-label -> wash/border (di dasar) -> pin/anchor/leader
    # -> LABEL -> tag/panel/rel. Pin dulu, label di atas pin, tag sesudah label.
    # B3 (Opus review ulang, 2026-12-09): pin berdekatan (jarak pusat < 1,5 r) — TAMPILAN pin
    # yang lebih belakang digeser 14 px layar ke 225 derajat; titik benar = titik tinta r=2 +
    # tangkai 1 px; koordinat peta tidak berubah. Hanya zoom <= 1,2. Anchor B ikut dihitung.
    _act = {'B': (ax, ay)} if t >= ANCHOR_IN else {}
    for _f, _d in TILES.items():
        if _d.get('kind') == 'pin' and _f != 'B' and t >= _d['t_in']:
            _act[_f] = cam.to_screen(*M.geo(*_d['place']))
    PSEP = m4.pin_separation(_act, 10, cam.zoom, sorted(_act, key=lambda f: PIN_IN[f]))

    def disc_xy(fam, px, py):
        o = PSEP.get(fam)
        return (px + o[0], py + o[1]) if o else (px, py)
    # family pins (peel out at the slice cut; anchor replaces B)
    for fam, d in TILES.items():
        if d.get('kind') != 'pin' or fam == 'B': continue
        if t < d['t_in']: continue
        s, a = piece_env(t, d['t_in'], d['t_out'])
        px, py = cam.to_screen(*M.geo(*d['place']))
        dx_, dy_ = disc_xy(fam, px, py)
        if fam in PSEP and a > 0.5:
            m4.pin_stem(c, (px, py), (dx_, dy_))
        paste_env(c, d['img'], dx_ - 20, dy_ - 20, s, a)
        if d['t_in'] <= t < d['t_in'] + 0.8:
            pulse_ring(c, dx_, dy_, 10 + 26 * ease_out3((t - d['t_in']) / 0.8),
                       0.7 * (1 - (t - d['t_in']) / 0.8))
    # B4: denyut tanpa tag baru (S009 D, S010 E, S012 ketujuh pin)
    for fam, tp in PULSES:
        if tp <= t < tp + 0.8:
            px, py = cam.to_screen(*M.geo(*PIN_POS[fam]))
            dx_, dy_ = disc_xy(fam, px, py)
            pulse_ring(c, dx_, dy_, 10 + 26 * ease_out3((t - tp) / 0.8),
                       0.7 * (1 - (t - tp) / 0.8))
    # B3: lapisan label DI ATAS pin, DI BAWAH tag/panel/rel
    _lab = M.label_view(cam)
    if _lab is not None:
        c.alpha_composite(_lab, (0, 0))
    # B1/L16 rev (v3): label dinamis — lapis SAMA dengan label baked.
    # Prolog: Venice (fade dgn pin A) + Pisa (fade dgn pin G). Angevin/Ayyubid baked.
    # Irisan: Ghurid (fade dgn tag OXUS).
    if t < SLICE_START:
        for _fam, _nama in (('A', 'Republic of Venice'), ('G', 'Republic of Pisa')):
            if _nama in DYN_PROLOG and t >= PIN_IN[_fam]:
                _s, _a = piece_env(t, PIN_IN[_fam], SLICE_START)
                draw_dyn_label(c, cam, DYN_PROLOG[_nama], _a)
    else:
        _ox = TILES['slice_Oxus']['t_in']
        if 'Ghurid Dynasty' in DYN_SLICE and t >= _ox:
            _s, _a = slap_env(t, _ox)
            draw_dyn_label(c, cam, DYN_SLICE['Ghurid Dynasty'], _a)
    # family tags
    for fam, d in TILES.items():
        if d.get('kind') != 'pin' or fam == 'B': continue
        if t < d['t_in']: continue
        s, a = piece_env(t, d['t_in'], d['t_out'])
        px, py = cam.to_screen(*M.geo(*d['place']))
        tx, ty = px + d['tag_off'][0] * sc, py + d['tag_off'][1] * sc
        paste_env(c, d['tag'], tx, ty, s, a)
        leader(c, disc_xy(fam, px, py), (PIN_R + 3) * s, (tx, ty), d['tag'], s, a, 11 + 'ABCDEFG'.index(fam))
    # B tag rides with the anchor
    bd = TILES['B']
    if t >= bd['t_in']:
        s, a = piece_env(t, bd['t_in'], bd['t_out'])
        tx, ty = ax + bd['tag_off'][0] * sc, ay + bd['tag_off'][1] * sc
        paste_env(c, bd['tag'], tx, ty, s, a)
        leader(c, (ax, ay), 17 * s, (tx, ty), bd['tag'], s, a, 12)
    # slice tags
    for name, d in TILES.items():
        if d.get('kind') != 'slice': continue
        if t < d['t_in']: continue
        s, a = slap_env(t, d['t_in'])
        px, py = cam.to_screen(*M.geo(*d['place']))
        tx, ty = px + d['off'][0] * sc, py + d['off'][1] * sc
        paste_env(c, d['img'], tx, ty, s, a)
        leader(c, (px, py), (17 if name == 'slice_Constantinople' else 0) * s, (tx, ty), d['img'], s, a, 21)
    # cards
    if t < SLICE_START:
        s, a = slap_env(t, 0.2)
        paste_env(c, CARDS['prolog'], 14, 10, s, a)
    else:
        s, a = slap_env(t, SLICE_START + 0.1)
        paste_env(c, CARDS['slice'], 14, 10, s, a)
    # rail R3
    if t < SLICE_START:
        rows = [('1198–1210', 'PROLOG', '-', 'other')]   # B4: '1198' -> '1198–1210'
        for fam in sorted(PIN_LINE, key=lambda f: PIN_IN[f]):
            if PIN_IN[fam] <= t:
                # B3-b(5): pointer topik prolog TIDAK membawa tanggal (date '')
                rows.append(('', PIN_PLACE[fam].upper(), fam, 'other'))
    else:
        rows = m3.ROWS_S
    rail2.rail_fam(c, rows, t_year(t), 'R3')
    # subtitles
    l1, l2 = sub_at(t)
    bottom(c, l1, l2)
    return c.convert('RGB')


# ---------------------------------------------------------------- render (mirrors anim.py)
def render_chunk(args):
    i0, i1, out, tag = args
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                          '-s', f'{W}x{H}', '-r', str(FPS), '-i', 'pipe:0',
                          '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18',
                          '-preset', 'veryfast', out],
                         stdin=subprocess.PIPE)
    for fi in range(i0, i1):
        p.stdin.write(frame(fi).tobytes())
    p.stdin.close(); p.wait()
    print('chunk done', tag, flush=True)


def render_all(frames=None):
    os.makedirs(paths.out('seg'), exist_ok=True)
    if frames is None:
        args, n = [], NFRAMES
        for k in range(4):
            i0, i1 = (n * k) // 4, (n * (k + 1)) // 4
            args.append((i0, i1, paths.out('seg', f'{SEG_PREFIX}_{k}.mp4'), k))
        with Pool(4) as p: p.map(render_chunk, args)
        lst = paths.out('seg', f'{SEG_PREFIX}-list.txt')
        open(lst, 'w').write(''.join(f"file '{os.path.abspath(paths.out('seg', f'{SEG_PREFIX}_{k}.mp4'))}'\n" for k in range(4)))
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0',
                        '-i', lst, '-c', 'copy', paths.out(f'anim_keluarga_{TAG}_silent.mp4')],
                       check=True)
    else:
        for fi in frames:
            frame(fi).save(paths.out(f'{QC_PREFIX}_f{fi:04d}.png'))
            print('qc frame', fi, flush=True)


# ---------------------------------------------------------------- audio (temporary assembly)
def build_audio():
    out_path = paths.out(f'anim_keluarga_{TAG}_audio.wav')
    out = wave.open(out_path, 'wb')
    out.setnchannels(1); out.setsampwidth(2); out.setframerate(24000)
    gap = b'\x00\x00' * int(24000 * GAP)
    total = 0
    for seg in SEGS + [N05]:
        w = wave.open(seg['wav'], 'rb')
        data = w.readframes(w.getnframes()); w.close()
        out.writeframes(data); total += len(data) // 2
        out.writeframes(gap); total += len(gap) // 2
    # last gap was the 0.35 s after S012/N05 join; replace tail with 2.0 s
    tail = b'\x00\x00' * (int(24000 * TAIL) - int(24000 * GAP))
    out.writeframes(tail); total += len(tail) // 2
    need = NFRAMES * 800
    if total < need:
        out.writeframes(b'\x00\x00' * (need - total))
    out.close()
    return out_path


def mux():
    audio = build_audio()
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', paths.out(f'anim_keluarga_{TAG}_silent.mp4'),
                    '-i', audio, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                    '-shortest', paths.out(f'anim_keluarga_{TAG}.mp4')], check=True)


if __name__ == '__main__':
    build()
    print('timeline: prolog %.3f s (10 lines), slice_start %.3f, N05 %.3f, total %.3f s, frames %d'
          % (SLICE_START - 10 * GAP, SLICE_START, N05['dur'], TOTAL, NFRAMES))
    print('anchor_in %.3f; pins: %s' % (ANCHOR_IN, {f: round(TILES[f]['t_in'], 2)
          for f in 'ABCDEFG' if f in TILES}))
    print('slice tags: %s' % {k[6:]: round(v['t_in'], 2)
          for k, v in TILES.items() if v['kind'] == 'slice'})
    print('label dinamis prolog: %s' % {k: (v['label'], v['x'], v['y'], v['digeser_px'])
          for k, v in DYN_PROLOG.items()})
    print('label dinamis irisan: %s' % {k: (v['label'], v['x'], v['y'], v['digeser_px'])
          for k, v in DYN_SLICE.items()})
    print('qc frames: mid-prolog %d (t=%.1f) | end-prolog %d (t=%.1f) | slice %d (t=%.1f) | end %d (t=%.1f)'
          % (900, 900 / FPS, int(SLICE_START * FPS) - 30, SLICE_START - 1.0,
             int((SLICE_START + 6) * FPS), SLICE_START + 6, NFRAMES - 15, (NFRAMES - 15) / FPS))
    if '--frames' in sys.argv:
        frames = [int(x) for x in sys.argv[sys.argv.index('--frames') + 1].split(',')]
        render_all(frames)
    else:
        render_all()
        mux()
        print('done:', paths.out(f'anim_keluarga_{TAG}.mp4'))
