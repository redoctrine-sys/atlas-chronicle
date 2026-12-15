"""Still mockups of the collage event transitions on the v4 watercolour map + v6.4 chrome (round 2)."""
import json, math, os, sys
import paths
from PIL import Image, ImageDraw
from collage import *

BASE = Image.open(paths.BASE).convert('RGB')
LABELS = json.load(open(paths.LABELS))          # burned-in polity labels (base px)
# B3 (Opus review Song v2, 2026-12-09): dasar tanpa label + lapisan label terpisah
# (RGBA, hanya label + halo; komposit dengan tanpa-label = event-v4, <= 2 LSB).
# Bila berkas tak ada (render lama), BASE_NL jatuh ke BASE dan LABEL_LAYER None —
# animasi tetap jalan dengan perilaku lama (label baked, di bawah pin).
BASE_NL = Image.open(paths.BASE_NL).convert('RGB') if os.path.exists(paths.BASE_NL) else BASE
LABEL_LAYER = Image.open(paths.LABELS_PNG).convert('RGBA') if os.path.exists(paths.LABELS_PNG) else None


def label_view(cam):
    """B3: potongan lapisan label untuk pandangan kamera cam (MAP_W x MAP_H, RGBA).
    Dikomposit DI ATAS pin/anchor/leader dan DI BAWAH tag/panel/rel.
    None bila lapisan label tidak tersedia."""
    if LABEL_LAYER is None:
        return None
    return Camera(LABEL_LAYER, cam.cx, cam.cy, cam.zoom).render()


_LABEL_KOMP = None


def label_components():
    """Label base = komponen tersambung lapisan label (alpha > 64, dilatasi 7x21), dihitung SEKALI.
    Kembalikan dict(boxes=[(x0, y0, x1, y1) px base, kotak komponen terdilatasi],
    glif=[(x0, y0, x1, y1) kotak ketat piksel alpha > 64], lab=array label (0 = bukan label)).
    SATU sumber untuk builder (sembunyi utuh S1, perbaikan tes 30 dtk 2026-12-10 butir 3) dan
    gerbang cek_terpotong (jejak glif) — keduanya wajib memakai daftar komponen yang sama."""
    global _LABEL_KOMP
    if _LABEL_KOMP is None:
        if LABEL_LAYER is None:
            _LABEL_KOMP = dict(boxes=[], glif=[], lab=None, alpha=None)
            return _LABEL_KOMP
        import numpy as np
        from scipy.ndimage import binary_dilation, find_objects, label
        al = np.asarray(LABEL_LAYER.getchannel('A'))
        mk = al > 64
        dil = binary_dilation(mk, structure=np.ones((7, 21), bool))
        lab, _n = label(dil)
        boxes, glif = [], []
        for i, sl in enumerate(find_objects(lab), 1):
            if not sl:
                continue
            boxes.append((sl[1].start, sl[0].start, sl[1].stop, sl[0].stop))
            sub = mk[sl] & (lab[sl] == i)
            ys, xs = np.nonzero(sub)
            glif.append((sl[1].start + int(xs.min()), sl[0].start + int(ys.min()),
                         sl[1].start + int(xs.max()) + 1, sl[0].start + int(ys.max()) + 1)
                        if xs.size else boxes[-1])
        _LABEL_KOMP = dict(boxes=boxes, glif=glif, lab=lab, alpha=al)
    return _LABEL_KOMP
PAINT = paths.PAINT
RAIL_STYLE = sys.argv[1] if len(sys.argv) > 1 else 'combo'

# ---------------- Robinson eksak (K14 Opus, 2026-12-09) ----------------
# SALINAN PERSIS proyeksi peta dasar — sumber kebenaran:
#   ~/workspace/produksi-1204/peta/render_peta_dunia_1204_v4.py :: proj()/proj1()
# (Snyder; SS=2; hasil akhir 3840x2160). JANGAN ubah angka di sini; bila proyeksi
# berubah, ubah di render script dan salin ulang ke sini.
# geo() lama memakai fit manual (K=630, CX=1919, CY=1117, jangkar Gibraltar +
# Venesia): skala horizontal 8% terlalu besar. Galat kecil di Eropa (Venesia
# +2,4 px layar) tapi membesar ke timur (Hangzhou +28,5 px, Jiangxi +27,2 px,
# Onon +23,6 px layar) — pin tergambar di laut. geo() WAJIB mengembalikan
# piksel base 3840x2160 (SS=1). Semua pemakaian geo() (mockup3/4, anim,
# anim_keluarga) ikut terkoreksi lewat fungsi ini.
_RX = [1.0000, 0.9986, 0.9954, 0.9900, 0.9822, 0.9730, 0.9600, 0.9427, 0.9216,
       0.8962, 0.8679, 0.8350, 0.7986, 0.7597, 0.7186, 0.6732, 0.6213, 0.5722, 0.5322]
_RY = [0.0000, 0.0620, 0.1240, 0.1860, 0.2480, 0.3100, 0.3720, 0.4340, 0.4958,
       0.5571, 0.6176, 0.6769, 0.7346, 0.7903, 0.8435, 0.8936, 0.9394, 0.9761, 1.0000]
_PROJ_W, _PROJ_H, _PROJ_SS = 3840, 2160, 2
_PROJ_K = _PROJ_W / 2560.0
_PROJ_SCALE = (2440.0 * _PROJ_K) / (2 * 0.8487 * math.pi) * _PROJ_SS


def rob(lat):
    """(rx, ry) Robinson per render script — ry TANPA tanda (tanda diterapkan geo())."""
    a = min(abs(lat), 90.0)
    i = min(int(a // 5), 17)
    f = (a - i * 5) / 5.0
    return (_RX[i] * (1 - f) + _RX[i + 1] * f,
            _RY[i] * (1 - f) + _RY[i + 1] * f)


def geo(lat, lon):
    """lon/lat -> piksel base 3840x2160, SAMA PERSIS dengan proj1() render script / SS."""
    rx, ry = rob(lat)
    x = 0.8487 * math.radians(lon) * rx
    y = 1.3523 * ry * (1 if lat >= 0 else -1)
    return (_PROJ_W / 2 + x * _PROJ_SCALE / _PROJ_SS,
            _PROJ_H / 2 - y * _PROJ_SCALE / _PROJ_SS)


PLACES = {'venice': (45.44, 12.33), 'zara': (44.12, 15.23), 'const': (41.01, 28.98), 'gaillard': (49.24, 1.40)}
NEUTRAL = (150, 138, 118); BYZ = (122, 52, 132); ANG = (46, 92, 168); AYY = (214, 152, 32)

ROWS_1202 = [('1198', 'Innocent III elected Pope', NEUTRAL, 'other'), ('1200', 'Treaty of Le Goulet', ANG, 'other'),
             ('1201', 'Riga founded', NEUTRAL, 'city'), ('1202', 'Syria earthquake', AYY, 'other'),
             ('1202', 'Liber Abaci published', NEUTRAL, 'other'), ('24 Nov 1202', 'Zara taken for Venice', NEUTRAL, 'battle')]
ROWS_1204 = ROWS_1202[1:] + [('1203', 'Temujin defeats the Kerait', NEUTRAL, 'battle'),
                             ('6 Mar 1204', 'Château Gaillard falls', ANG, 'battle')]
ROWS_1204b = ROWS_1204 + [('12–13 Apr 1204', 'Constantinople sacked', BYZ, 'battle')]


def setup(lat, lon, zoom):
    cam = Camera(BASE, *geo(lat, lon), zoom=zoom)
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255)); c.paste(cam.render(), (0, 0))
    return cam, c, Layout(cam, LABELS)


def sc(cam, place):
    return cam.to_screen(*geo(*PLACES[place]))


def point(lay, p, r=14):
    lay.block(p[0] - r, p[1] - r, p[0] + r, p[1] + r)


def label(c, txt):            # mockup annotation strip (not part of the design)
    d = ImageDraw.Draw(c); f = font('sans_b', 13)
    tw = d.textlength(txt, font=f)
    d.rectangle([MAP_W - tw - 24, 8, MAP_W - 6, 30], fill=(20, 20, 20, 255))
    d.text((MAP_W - tw - 15, 11), txt, font=f, fill=(255, 220, 120))


def mtext(text, size=20, angle=-5):
    return text_img(text, font('marker', size), INK, angle)


# ---------------------------------------------------------------- A: sub-event, collage mode
def fa():
    cam, c, L = setup(44.5, 17.0, 3.5)
    v, z = sc(cam, 'venice'), sc(cam, 'zara')
    path = bezier((v[0] + 3, v[1] + 3), (z[0] - 3, z[1] - 2), bend=-0.35)
    ink_path(c, path, width=3, dash=(6, 5)); arrowhead(c, path, size=9, width=3)
    mk_star(c, *v, r=9); mk_x(c, *z, r=9); pulse_ring(c, *z, 20, 0.7)
    point(L, v); point(L, z)
    L.block(min(v[0], z[0]) - 4, min(v[1], z[1]) - 8, max(v[0], z[0]) + 4, max(v[1], z[1]) + 8)   # the route
    L.place(c, prop('cog', 62, seed=12, angle=4), v, [(-6, 86), (14, 100), (-30, 96)], center=True, max_dist=120)
    L.place(c, tag('VENICE', 31, 12, bg=PAPER, fg=INK, angle=-2), v, [(-92, 16), (-100, 24), (-96, 34), (-60, 30)], max_dist=90)
    L.place(c, tag('ZARA · 24 NOV 1202', 32, 12, angle=2), z, [(4, 24), (10, 34), (20, 44), (-20, 40)], max_dist=110)
    L.place(c, mtext('270 KM'), ((v[0] + z[0]) / 2, (v[1] + z[1]) / 2), [(-40, -60), (10, -64), (-50, 24)])
    r = ransom('85,000 MARKS', seed=7, size=34)
    t = tag('PROMISED TO VENICE · 1201', 33, 11, bg=PAPER, fg=INK, angle=-1.5)
    pos = L.place(c, r, (280, 480), [(-220, -40), (-240, -10), (-200, 20)])
    highlight(c, pos[0] + 16, pos[1] + pos[3] - 14, pos[0] + pos[2] - 22, h=7)
    paste_tl(c, t, pos[0] + 20, pos[1] - 18)
    paste_tl(c, title_card('NOV 1202', ['Zara:', 'taken for Venice.'], seed=40), 14, 10)
    rail(c, ROWS_1202, style=RAIL_STYLE)
    bottom(c, 'The crusaders had promised Venice 85,000 marks, and could not pay.',
           'So in November 1202, they took Zara for Venice instead.')
    label(c, 'A · SUB-EVENT · COLLAGE MODE')
    return c


# ---------------------------------------------------------------- B: main window, panel mode
def fb():
    cam, c, L = setup(42.0, 14.0, 2.6)
    k = sc(cam, 'const')
    pnt = painting_cut(PAINT, (40, 40, 1060, 900), (360, 302), seed=21, angle=-1.6)
    info = Image.new('RGBA', (250, 300), PAPER + (255,)); d = ImageDraw.Draw(info)
    d.text((30, 46), 'The Sack of', font=font('serif', 25, 700), fill=INK)
    d.text((30, 76), 'Constantinople', font=font('serif', 25, 700), fill=INK)
    for i, ln in enumerate(['Crusaders and Venetians', 'breach the sea walls on', '12 April; the city is', 'looted for three days.']):
        d.text((30, 124 + i * 22), ln, font=font('serif', 16, 450), fill=INK)
    d.text((30, 272), 'Delacroix, 1840 · Public domain', font=font('sans', 11), fill=(110, 96, 80))
    infop = paper_piece(info, 24, edge=0, jag=2.2, angle=1.2)
    px, py = 24, 150
    paste_tl(c, infop, px + 360, py + 14); paste_tl(c, pnt, px, py)
    paste_tl(c, tag('12–13 APRIL 1204', 25, 13, angle=1.2), px + 400, py + 24)
    a = (px + 628, py + 170)
    ink_path(c, bezier(a, (k[0] - 14, k[1] + 2), bend=0.12), width=3, dash=(4, 6))
    mk_x(c, *k, r=10); pulse_ring(c, *k, 26, 0.75)
    paste_tl(c, title_card('APRIL 1204', ['The walls fall:', 'Constantinople.'], seed=44, typed=24), 14, 10)
    rail(c, ROWS_1204b, style=RAIL_STYLE)
    bottom(c, 'On the twelfth of April, the walls were taken.', 'Three days later, the crusaders entered the city.')
    label(c, 'B · MAIN WINDOW · PANEL MODE (title still typing)')
    return c, k


# ---------------------------------------------------------------- C: panel -> pinned clipping
def fc():
    cam, c, L = setup(40.0, 25.0, 3.5)
    k = sc(cam, 'const')
    mk_x(c, *k, r=11); pulse_ring(c, *k, 28, 0.35); point(L, k, 18)
    clip = painting_cut(PAINT, (300, 120, 900, 640), (150, 130), seed=21, angle=-4)
    cp = L.place(c, clip, k, [(-260, 60), (-280, 90), (60, 80), (-250, -200)])
    ccx, ccy = cp[0] + cp[2] / 2, cp[1] + cp[3] / 2
    ink_path(c, bezier((ccx + 40, ccy - 40), (k[0] - 8, k[1] + 8), bend=-0.2), width=3, dash=(4, 6))
    tape = Image.new('RGBA', (60, 18), (235, 225, 190, 190)).rotate(-12, expand=True)
    paste_c(c, tape, ccx - 10, cp[1] + 12)
    L.place(c, tag('CONSTANTINOPLE · 13 APR 1204', 35, 12, angle=-1.5), k, around(250, 24))
    L.place(c, mtext('LOOTED: 3 DAYS'), k, [(40, 30), (40, 50), (-60, 60)])
    paste_tl(c, title_card('APRIL 1204', ['The walls fall:', 'Constantinople.'], seed=44), 14, 10)
    rail(c, ROWS_1204b, style=RAIL_STYLE)
    bottom(c, 'For three days the city was looted.', 'Its treasures were carried west, many to Venice.')
    label(c, 'C · PANEL SHRUNK → PINNED CLIPPING')
    return c


# ---------------------------------------------------------------- D: sub-event with attested heraldry
def fd():
    cam, c, L = setup(49.0, 0.0, 3.5)
    g = sc(cam, 'gaillard')
    ink_circle(c, g[0] - 6, g[1] - 4, 44, 26, seed=6)
    L.block(g[0] - 54, g[1] - 34, g[0] + 42, g[1] + 26)
    mk_x(c, *g, r=9); pulse_ring(c, *g, 20, 0.7)
    sp = L.place(c, prop('lions', 112, seed=52, angle=-5), g, [(-250, -150), (-280, -120), (-300, -20), (-280, 40)], max_dist=260)
    L.place(c, tag('ARMS OF RICHARD I · SEAL OF 1198', 53, 10, bg=PAPER, fg=INK, angle=-2),
            (sp[0] + sp[2] / 2, sp[1] + sp[3]), [(-120, -4), (-120, 8), (-150, -sp[3] - 30)])
    L.place(c, mtext('NORMANDY'), g, [(40, -78), (50, 30), (-200, -80)])
    L.place(c, tag('CHÂTEAU GAILLARD · 6 MAR 1204', 51, 12, angle=1.5), g, [(30, 34), (-130, 36), (40, 60)])
    paste_tl(c, title_card('MARCH 1204', ['Château Gaillard', 'falls.'], seed=55), 14, 10)
    rail(c, ROWS_1204, style=RAIL_STYLE)
    bottom(c, 'In March, Château Gaillard fell after a six-month siege.', 'By June, Rouen had opened its gates to Philip.')
    label(c, 'D · SUB-EVENT · ATTESTED HERALDRY')
    return c


# ---------------------------------------------------------------- world zoom-out (Z1)
EVENTS = [  # chronological; (lat, lon, kind, short label) - only events with a known place get a marker
    (41.90, 12.50, 'other', 'ROME 1198'), (49.10, 1.45, 'other', 'LE GOULET 1200'), (56.95, 24.10, 'city', 'RIGA 1201'),
    (33.90, 35.90, 'other', 'SYRIA 1202'), (43.72, 10.40, 'other', 'PISA 1202'), (44.12, 15.23, 'battle', 'ZARA 1202'),
    (49.24, 1.40, 'battle', 'GAILLARD 1204'), (41.01, 28.98, 'battle', 'CONSTANTINOPLE 1204'),
    (48.80, 109.50, 'other', 'ONON RIVER 1206')]
ROWS_1206 = ROWS_1204b + [('1206', 'Temujin is Genghis Khan', NEUTRAL, 'other')]


def memory_marker(c, p, kind, age):
    """age 0 = active (22 px), 1..5 = past (14 px), >=6 = old: 5 px ink dot (v6.4 marker rule)."""
    x, y = p
    if age >= 6:
        ImageDraw.Draw(c).ellipse([x - 2.5, y - 2.5, x + 2.5, y + 2.5], fill=(52, 40, 28)); return
    if kind == 'battle': mk_x(c, x, y, 10 if age == 0 else 6)
    elif kind == 'city': mk_square(c, x, y, 8 if age == 0 else 5)
    elif kind == 'capital': mk_star(c, x, y, 11 if age == 0 else 7)
    else:
        r = 7 if age == 0 else 4
        ImageDraw.Draw(c).ellipse([x - r, y - r, x + r, y + r], fill=(245, 238, 220), outline=(52, 40, 28), width=2)


def world_cam():
    cam = Camera(BASE, BASE.width / 2, BASE.height / 2, MAP_H / (BASE.height * MAP_W / BASE.width))   # Z1 = fill map height (1.049)
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255)); c.paste(cam.render(), (0, 0))
    return cam, c, Layout(cam, LABELS)


def fe():
    """Long jump between far places goes through the world view (camera rule: lompatan jauh lewat Z1,4)."""
    cam, c, L = world_cam()
    pts = [cam.to_screen(*geo(la, lo)) for la, lo, _, _ in EVENTS]
    n = len(EVENTS)
    for i, (p, ev) in enumerate(zip(pts[:-1], EVENTS[:-1])):
        memory_marker(c, p, ev[2], n - 1 - i)
    k, o = pts[7], pts[-1]
    arc = bezier((k[0] + 6, k[1] - 4), (o[0] - 8, o[1] + 2), bend=-0.28, n=60)
    ink_path(c, arc, width=3, dash=(7, 6)); arrowhead(c, arc, size=11, width=3)
    memory_marker(c, o, 'other', 0); pulse_ring(c, *o, 22, 0.8)
    for p in pts: L.block(p[0] - 9, p[1] - 9, p[0] + 9, p[1] + 9)
    L.block(min(a[0] for a in arc), min(a[1] for a in arc) - 4, max(a[0] for a in arc), min(a[1] for a in arc) + 26)
    L.place(c, tag('ONON RIVER · 1206', 61, 12, angle=-1.5), o, [(14, 14), (-80, 18), (14, -40)], max_dist=90)
    mid = arc[len(arc) // 2]
    L.place(c, mtext('ABOUT 6,000 KM', 18, -4), mid, [(-80, -46), (-70, -60), (-80, 14)], max_dist=120)
    L.place(c, tag('CONSTANTINOPLE · 1204', 62, 10, bg=PAPER, fg=INK, angle=1.5), k, [(-60, 14), (-150, 10), (10, 12)], max_dist=90)
    paste_tl(c, title_card('1206', ['Temujin becomes', 'Genghis Khan.'], seed=63), 14, 10)
    rail(c, ROWS_1206, style=RAIL_STYLE)
    bottom(c, 'Far to the east, in 1206, Temujin was proclaimed Genghis Khan', 'at a great assembly by the Onon River.')
    label(c, 'E · WORLD VIEW · LONG JUMP')
    return c


def ff():
    """End of chapter: camera pulls back to the whole world, past markers become the 'memory map'."""
    cam, c, L = world_cam()
    pts = [cam.to_screen(*geo(la, lo)) for la, lo, _, _ in EVENTS]
    for p, ev in zip(pts, EVENTS):
        memory_marker(c, p, ev[2], 6)
    paste_tl(c, title_card('1198–1206', ['Eight years,', 'nine places.'], seed=64), 14, 10)
    rail(c, ROWS_1206, style=RAIL_STYLE)
    bottom(c, 'Eight years, from Rome to the Onon River.', 'And the Mongols had only just begun.')
    label(c, 'F · WORLD VIEW · END OF CHAPTER (MEMORY MAP)')
    return c


def rail_sheet():
    """Five pointer styles side by side, each over the same map strip (frame B)."""
    styles = [('v64', 'V0 · v6.4 sekarang'), ('symbol', 'V1 · Simbol legenda'), ('torn', 'V2 · Sobekan kertas'),
              ('pin', 'V3 · Paku + benang'), ('combo', 'V4 · Simbol + sobekan')]
    global RAIL_STYLE
    cols = []
    for st, name in styles:
        RAIL_STYLE = st
        im, _ = fb()
        crop = im.crop((RAIL_X - 40, 210, W, MAP_H)).convert('RGB')
        lab = Image.new('RGB', (crop.width, 40), (30, 26, 22)); ImageDraw.Draw(lab).text((10, 10), name, font=font('sans_b', 15), fill=(255, 220, 120))
        col = Image.new('RGB', (crop.width, crop.height + 40)); col.paste(lab, (0, 0)); col.paste(crop, (0, 40)); cols.append(col)
    sheet = Image.new('RGB', (sum(c.width for c in cols) + 12 * (len(cols) + 1), cols[0].height + 24), (20, 18, 16))
    x = 12
    for col in cols: sheet.paste(col, (x, 12)); x += col.width + 12
    sheet = sheet.resize((sheet.width * 2, sheet.height * 2), Image.LANCZOS)
    p = paths.out('rail_variants.png'); sheet.save(p); print(p)


if __name__ == '__main__':
    os.makedirs(paths.OUT, exist_ok=True)
    for n, fn in (('a', fa), ('b', lambda: fb()[0]), ('c', fc), ('d', fd), ('e', fe), ('f', ff)):
        p = paths.out(f'mockup2_{n}.png'); fn().convert('RGB').save(p); print(p)
    rail_sheet()
