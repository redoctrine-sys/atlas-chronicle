"""Round 3 mockups: anchor pin (Constantinople), phase bar, family tag, synchronic slice 1204.
Builds on mockup.py (camera, geo, markers) and collage.py (pieces). Output: out/mockup3_{g1..g4}.png"""
import math, os, zlib
import paths
from PIL import Image, ImageDraw
from collage import *
from mockup import BASE, LABELS, geo, setup, world_cam, memory_marker, label

# ---- families (screen names in English; colours kept off TERRA, which is the UI accent)
import rail2
FAM = {k: (v[1], v[2]) for k, v in rail2.FAM.items()}   # harmonised palette lives in rail2
CONST = (41.01, 28.98)


def fc(k): return FAM[k][1]


def km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (*a, *b))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))


# ---------------------------------------------------------------- phase bar (RIWAYAT v6.4/R3)
# TIDAK dipakai rel v6.5 — sumber fase tunggal = rail2.FASE (nama, keterangan, tahun, batas,
# lebar px, warna). SEG/phase_bar hanya untuk lembar riwayat rail_sheet_keluarga.py (rel 224 px).
SEG = [('BEFORE', 1198.0, 1204.25, 16, 94), ('1204', 1204.25, 1205.0, 98, 140), ('AFTER', 1205.0, 1211.0, 144, 208)]


def phase_bar(c, t):
    d = ImageDraw.Draw(c)
    d.rectangle([RAIL_X, 0, W, 54], fill=RAIL)
    d.text((RAIL_X + 16, 6), 'THE WORLD · 1198–1210', font=font('sans_b', 12), fill=TXT)
    y0, y1 = 25, 35
    for name, a, b, x0, x1 in SEG:
        on = a <= t < b
        X0, X1 = RAIL_X + x0, RAIL_X + x1
        if on:
            d.rectangle([X0, y0, X1, y1], fill=TERRA)
        else:
            d.rectangle([X0, y0, X1, y1], outline=(200, 184, 158), width=1)
        f = font('sans_b' if on else 'sans', 10)
        tw = d.textlength(name, font=f)
        d.text(((X0 + X1 - tw) / 2, y1 + 3), name, font=f, fill=TXT if on else (200, 184, 158))
        if on:
            cx = X0 + (X1 - X0) * (t - a) / (b - a)
            d.polygon([(cx - 5, y0 - 7), (cx + 5, y0 - 7), (cx, y0 - 1)], fill=(252, 242, 222))
    d.line([(RAIL_X + 16, 52), (W - 16, 52)], fill=(168, 152, 128))


# ---------------------------------------------------------------- family tag under the narration card
def card_with_family(date, lines, fam, seed=3):
    card = title_card(date, lines, seed=seed)
    # Yatim ('-', K13e) tidak punya nama keluarga: kartu TANPA strip keluarga (dulu strip abu
    # kosong tanpa nama, uji 30 dtk V004 2026-12-10). Teks pengganti tidak dikarang (S9).
    if fam not in ('*',) and not FAM.get(fam, ('', None))[0]:
        return card
    f = font('sans_m', 11)
    if fam == '*':
        name = 'ALL SEVEN STORIES'
        w = 7 * 12 + int(ImageDraw.Draw(card).textlength(name, font=f)) + 16
        strip = Image.new('RGBA', (w, 20), PAPER + (255,)); sd = ImageDraw.Draw(strip)
        for i, k in enumerate('ABCDEFG'): sd.rectangle([i * 12, 0, i * 12 + 9, 20], fill=fc(k))
        tag_text(sd, (7 * 12 + 8, 3), name, f, INK, stroke=0)
    else:
        name, col = FAM[fam]
        w = int(ImageDraw.Draw(card).textlength(name, font=f)) + 38   # +4: stroke R1
        strip = Image.new('RGBA', (w, 20), PAPER + (255,))
        sd = ImageDraw.Draw(strip)
        sd.rectangle([0, 0, 14, 20], fill=col)
        tag_text(sd, (22, 3), name, f, col, stroke=0)
    strip = paper_piece(strip, seed + 7, edge=0, jag=1.0, angle=-0.8, edge_col=PAPER)
    out = Image.new('RGBA', (max(card.width, strip.width + 18), card.height + strip.height - 4), (0, 0, 0, 0))
    out.alpha_composite(card, (0, 0)); out.alpha_composite(strip, (18, card.height - 8))
    return out


# ---------------------------------------------------------------- anchor pin
def anchor(c, L, cam, state='intact', label_on=True):
    """state: intact (before 12 Apr 1204) | fallen (after). Off-screen: edge pointer with distance."""
    x, y = cam.to_screen(*geo(*CONST))
    inside = 30 < x < MAP_W - 30 and 30 < y < MAP_H - 30
    d = ImageDraw.Draw(c)
    if inside:
        r = 13
        d.ellipse([x - r - 4, y - r - 4, x + r + 4, y + r + 4], fill=(252, 246, 232, 255))
        if state == 'intact':
            d.ellipse([x - r, y - r, x + r, y + r], outline=fc('A'), width=4)
            mk_star(c, x, y, 8)
        else:
            for a0 in (20, 140, 260):                       # broken ring = three arcs with gaps
                d.arc([x - r, y - r, x + r, y + r], a0, a0 + 95, fill=fc('A'), width=4)
            d.line([(x - 6, y - 6), (x + 6, y + 6)], fill=INK, width=3); d.line([(x - 6, y + 6), (x + 6, y - 6)], fill=INK, width=3)
        L.block(x - 20, y - 20, x + 20, y + 20)
        if label_on:
            t = 'CONSTANTINOPLE' if state == 'intact' else 'CONSTANTINOPLE · FALLEN APR 1204'
            L.place(c, tag(t, 91, 12, bg=PAPER, fg=fc('A'), angle=-1), (x, y), [(18, -10), (18, 12), (-160, 14), (-150, -34)], max_dist=80)
        return
    # off-screen: pointer on the map edge, toward Constantinople
    cx, cy = MAP_W / 2, MAP_H / 2
    dx, dy = x - cx, y - cy
    k = min((MAP_W / 2 - 46) / abs(dx) if dx else 1e9, (MAP_H / 2 - 40) / abs(dy) if dy else 1e9)
    px, py = cx + dx * k, cy + dy * k
    if px < 440 and py < 210:                 # would sit under the narration card: slide down the left edge
        py = 230; px = 46
        ang = math.atan2(y - py, x - px)
    ang = math.atan2(dy, dx)
    tip = (px + 22 * math.cos(ang), py + 22 * math.sin(ang))
    l = (px + 10 * math.cos(ang + 2.5), py + 10 * math.sin(ang + 2.5))
    r_ = (px + 10 * math.cos(ang - 2.5), py + 10 * math.sin(ang - 2.5))
    d.ellipse([px - 13, py - 13, px + 13, py + 13], fill=(252, 246, 232), outline=fc('A'), width=3)
    d.polygon([tip, l, r_], fill=fc('A'))
    mk_star(c, px, py, 6)
    lat, lon = L.center_geo if hasattr(L, 'center_geo') else (0, 0)
    dist = km(CONST, (lat, lon))
    t = tag(f'CONSTANTINOPLE · {round(dist, -2):,.0f} KM', 92, 12, bg=PAPER, fg=fc('A'), angle=1)
    side = 1 if math.cos(ang) < 0 else -1
    c.alpha_composite(t, (int(px + (26 if side > 0 else -26 - t.width)), int(py - t.height / 2)))
    L.block(px - 30, py - 30, px + 30 + t.width, py + 30)


def rows(spec):
    return [(dt, lab, fc(f), kind) for dt, lab, f, kind in spec]


ROWS_A = [('1198', 'Innocent III elected pope', 'A', 'other'), ('28 Nov 1199', 'Tournament at Écry', 'A', 'other'),
          ('17 Feb 1200', 'al-Adil sultan of Egypt', 'D', 'other'), ('22 May 1200', 'Treaty of Le Goulet', 'C', 'other'),
          ('1202', 'Liber Abaci written', 'G', 'other'), ('Nov 1202', 'Zara falls to the crusade', 'A', 'battle')]
ROWS_F = ROWS_A[1:] + [('13 Mar 1203', 'Ghiyath dies at Herat', 'D', 'other'), ('1203', 'Khmer annex Champa', 'F', 'other')]
ROWS_S = [('6 Mar 1204', 'Château Gaillard falls', 'C', 'battle'), ('12–13 Apr 1204', 'Constantinople falls', 'A', 'battle'),
          ('Apr 1204', 'Empire of Trebizond', 'B', 'capital'), ('Jun 1204', 'Rouen surrenders', 'C', 'city'),
          ('1204', 'Naiman destroyed', 'E', 'battle'), ('1204', 'Battle of Andkhud', 'D', 'battle'),
          ('1204', 'Nadia taken', 'D', 'city'), ('Dec 1204', 'Maimonides dies', 'G', 'other')]
ROWS_P = ROWS_S[4:] + [('8 Nov 1204', 'Kaloyan crowned', 'B', 'other'), ('14 Apr 1205', 'Battle of Adrianople', 'B', 'battle'), ('1205', 'Laskaris emperor at Nicaea', 'B', 'capital'), ('1205', 'Michael seizes Arta', 'B', 'capital')]


def frame(cam, c, L, t, card, rws, sub, lab):
    paste_tl(c, card, 14, 10)
    rail2.rail_fam(c, rws, t, 'R3')
    bottom(c, *sub)
    label(c, lab)
    return c


def g1():
    """Part I · family A · anchor on screen, intact."""
    cam, c, L = setup(44.0, 20.0, 3.5)
    L.block(0, 0, 420, 150)
    v, z = cam.to_screen(*geo(45.44, 12.33)), cam.to_screen(*geo(44.12, 15.23))
    arc = bezier((v[0] + 4, v[1] + 6), (z[0] - 6, z[1] - 4), bend=0.3, n=30)
    ink_path(c, arc, width=3, dash=(7, 6)); arrowhead(c, arc, size=10, width=3)
    mk_square(c, *v, 6); mk_x(c, *z, 10); pulse_ring(c, *z, 22, 0.7)
    for p in (v, z): L.block(p[0] - 12, p[1] - 12, p[0] + 12, p[1] + 12)
    anchor(c, L, cam, 'intact')
    L.place(c, tag('ZARA · NOV 1202', 93, 12, bg=fc('A'), angle=1.5), z, [(16, 8), (16, -34), (-130, 10)], max_dist=90)
    L.place(c, tag('VENICE', 94, 11, bg=PAPER, fg=INK, angle=-1), v, [(-70, -30), (12, -30), (-70, 10)], max_dist=90)
    return frame(cam, c, L, 1202.9, card_with_family('NOV 1202', ['Zara falls', 'to the crusade.'], 'A', 31), ROWS_A,
                 ('In November 1202, the Christian city of Zara', 'fell to the crusade.'), 'G1 · PART I · FAMILY A · ANCHOR ON SCREEN')


def g2():
    """Part I · family F · anchor off screen -> edge pointer with distance."""
    cam, c, L = setup(14.0, 104.0, 3.2)
    L.center_geo = (14.0, 104.0)
    L.block(0, 0, 420, 160)
    p = cam.to_screen(*geo(13.9, 109.0))
    memory_marker(c, p, 'other', 0); pulse_ring(c, *p, 22, 0.7); L.block(p[0] - 12, p[1] - 12, p[0] + 12, p[1] + 12)
    L.place(c, tag('CHAMPA · 1203', 95, 12, bg=fc('F'), angle=-1.5), p, [(16, 8), (-120, 10), (16, -34)], max_dist=90)
    anchor(c, L, cam)
    return frame(cam, c, L, 1203.5, card_with_family('1203', ['The Khmer', 'swallow Champa.'], 'F', 33), ROWS_F,
                 ('In 1203, the Khmer swallowed it whole —', 'and Champa became a province.'), 'G2 · PART I · FAMILY F · ANCHOR OFF SCREEN')


SLICE = [  # (lat, lon, kind, family, tag text, offsets)  month only where the directory has one (K5)
    # B4 (Opus review Song v2, 2026-12-09): tag irisan N05 — 'NORMANDY · ROUEN · JUN'
    # (dulu 'ROUEN · JUN'), 'OXUS · ANDKHUD 1204' (dulu 'ANDKHUD · 1204'),
    # 'BENGAL · NADIA 1204' (dulu 'NADIA · 1204'); CONSTANTINOPLE dan STEPPE tetap.
    (41.00, 39.72, 'capital', 'B', 'TREBIZOND · APR', [(16, 6), (16, -30), (10, 22)]),
    (49.44, 1.10, 'city', 'C', 'NORMANDY · ROUEN · JUN', [(-110, -12), (-100, 12), (14, -30)]),
    (47.5, 97.0, 'battle', 'E', 'STEPPE · 1204', [(14, -30), (-110, -30), (14, 8)]),
    (36.95, 65.12, 'battle', 'D', 'OXUS · ANDKHUD 1204', [(14, 6), (14, -30), (-130, 6)]),
    (23.40, 88.37, 'city', 'D', 'BENGAL · NADIA 1204', [(14, 4), (-110, 6), (14, -30)]),
    (30.03, 31.23, 'other', 'G', 'FUSTAT · DEC', [(-100, 8), (14, 10), (-100, -26)]),
    (30.25, 120.17, 'other', 'F', "LIN'AN · SPRING", [(14, 4), (14, -30), (-130, 4)]),
]


def g3():
    """Part II · synchronic slice '1204' (world view). Parallel = no threads, only the shared year."""
    cam, c, L = world_cam()
    L.block(0, 0, 400, 140)
    anchor(c, L, cam, 'fallen', label_on=False)
    a = cam.to_screen(*geo(*CONST))
    for la, lo, kind, fam, txt, offs in SLICE:
        p = cam.to_screen(*geo(la, lo))
        memory_marker(c, p, kind, 1); L.block(p[0] - 8, p[1] - 8, p[0] + 8, p[1] + 8)
    L.place(c, tag('CONSTANTINOPLE · 12–13 APR', 96, 12, bg=fc('A'), angle=-1), a, [(-120, 22), (-200, 18), (-60, 30)], max_dist=90)
    for la, lo, kind, fam, txt, offs in SLICE:
        p = cam.to_screen(*geo(la, lo))
        _seed = zlib.crc32(txt.encode())   # R4: crc32, bukan hash() Python
        L.place(c, tag(txt, _seed % 97, 11, bg=fc(fam), angle=(_seed % 5 - 2) * 0.8), p, offs, max_dist=110)
    st = ransom('1204', 7, 46)
    L.place(c, st, (MAP_W * 0.42, MAP_H * 0.80), [(0, 0), (-60, -20), (80, -30)], center=True, max_dist=160)
    return frame(cam, c, L, 1204.6, card_with_family('1204', ['One year.'], '*', 35), ROWS_S,
                 ('One year — and the world had changed at Constantinople, in Normandy, on the steppe,', 'near the Oxus, and — by the coins — in Bengal.'),
                 'G3 · PART II · SYNCHRONIC SLICE 1204')


def g4():
    """Part III · family B · anchor on screen, fallen state."""
    cam, c, L = setup(40.5, 25.0, 3.5)
    L.block(0, 0, 440, 160)
    adr = cam.to_screen(*geo(39.16, 20.98))
    anchor(c, L, cam, 'fallen')
    k = cam.to_screen(*geo(*CONST))
    arc = bezier((k[0] - 16, k[1] + 8), (adr[0] + 14, adr[1] - 6), bend=0.3, n=30)   # akibat: arrow OUT of the anchor
    ink_path(c, arc, width=3, dash=(7, 6)); arrowhead(c, arc, size=10, width=3)
    mk_star(c, *adr, 11); pulse_ring(c, *adr, 24, 0.7); L.block(adr[0] - 14, adr[1] - 14, adr[0] + 14, adr[1] + 14)
    L.block(min(p[0] for p in arc), min(p[1] for p in arc) - 6, max(p[0] for p in arc), max(p[1] for p in arc) + 6)
    L.place(c, tag('ARTA · 1205', 97, 12, bg=fc('B'), angle=1.2), adr, [(-110, 12), (16, 12), (-90, -36)], max_dist=110)
    return frame(cam, c, L, 1205.3, card_with_family('1205', ['The third exile state', 'rises at Arta.'], 'B', 37), ROWS_P,
                 ('The third exile state rose in the west — at Arta.', 'Michael had seized Arta in 1205 — a year after the fall.'), 'G4 · PART III · FAMILY B · ANCHOR FALLEN · AKIBAT ARROW')


if __name__ == '__main__':
    for n, fn in (('g1', g1), ('g2', g2), ('g3', g3), ('g4', g4)):
        os.makedirs(paths.OUT, exist_ok=True); p = paths.out(f'mockup3_{n}.png'); fn().convert('RGB').save(p); print(p)
