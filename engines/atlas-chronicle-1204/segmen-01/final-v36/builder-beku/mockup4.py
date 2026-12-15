"""Round 4: prolog roll-call of the seven families + end-of-part memory map in family colours (rail R3)."""
import os
import paths
from PIL import Image, ImageDraw
from collage import *
from mockup import geo, world_cam, label
import mockup3 as m3
import rail2

PROLOG = [  # family, place, screen name — the place where each story 'lives' on the map
    # F = (26.0, 115.0) Ganzhou, Jiangxi selatan, BUKAN Hangzhou (0,9 px ke wash
    # Jin) dan BUKAN Jiangxi (28.0, 114.0) (1,9 px) — keduanya praktis menyentuh
    # merah Jin dengan geo() benar (K14). Ganzhou: 9,7 px ke wash Jin, Southern Song.
    ('A', (45.44, 12.33), 'Venice'), ('B', (41.01, 28.98), 'Constantinople'), ('C', (49.44, 1.10), 'Normandy'),
    ('D', (30.03, 31.23), 'Egypt'), ('E', (48.8, 109.5), 'The steppe'), ('F', (26.0, 115.0), 'Song China'),
    # B4 (Opus review Song v2, 2026-12-09): tag G = 'Numbers · Pisa' (dulu 'Pisa') —
    # masuk di kata *numbers* S010. Tempat lain tetap.
    ('G', (43.72, 10.40), 'Numbers · Pisa')]
OFFS = {'A': [(-150, -40), (-170, -60)], 'B': [(20, 4), (20, 22)], 'C': [(-200, -26), (-190, -50)], 'D': [(-60, 26), (-150, 24)],
        'E': [(16, -30), (16, 8)], 'F': [(16, 6), (-170, 20)], 'G': [(-190, 20), (-200, 40)]}


PIN_SEP_PX = 14        # Opus B3 (2026-12-09): geser TAMPILAN pin sekunder 14 px layar
PIN_SEP_DEG = 225      # arah barat daya (x negatif, y layar positif), mendekati tag 'NUMBERS · PISA'
PIN_SEP_ZOOM = 1.2     # aturan berlaku di zoom <= 1,2 (di atas itu pin terpisah sendiri)


def pin_separation(pts, r_outer, zoom, order):
    """Opus B3: pasangan pin yang jarak pusatnya < 1,5 r_outer -> pin yang LEBIH BELAKANG
    di `order` (mis. G terhadap A di Venesia/Pisa) digeser TAMPILANNYA 14 px layar ke arah
    225 derajat; koordinat peta TIDAK berubah. pts = {kunci: (x, y)} layar. Return
    {kunci: (dx, dy)} hanya untuk pin yang digeser; kosong bila zoom > 1,2."""
    import math as _m
    if zoom > PIN_SEP_ZOOM:
        return {}
    ang = _m.radians(PIN_SEP_DEG)
    off = (PIN_SEP_PX * _m.cos(ang), -PIN_SEP_PX * _m.sin(ang))   # sumbu y layar ke bawah
    keys = [k for k in order if k in pts]
    out = {}
    for i, k in enumerate(keys):
        for k0 in keys[:i]:
            if k0 in out:
                continue
            if _m.hypot(pts[k][0] - pts[k0][0], pts[k][1] - pts[k0][1]) < 1.5 * r_outer:
                out[k] = off
                break
    return out


def pin_stem(c, true_p, disc_p):
    """Titik benar (inti tinta r=2) + tangkai 1 px ke cakram yang digeser."""
    d = ImageDraw.Draw(c)
    d.line([true_p[0], true_p[1], disc_p[0], disc_p[1]], fill=INK + (255,) if len(INK) == 3 else INK, width=1)
    d.ellipse([true_p[0] - 2, true_p[1] - 2, true_p[0] + 2, true_p[1] + 2], fill=INK)


def pin(c, p, col, big=True, true_p=None):
    # B3 (Opus review Song v2, 2026-12-09): zoom <= 1,2 -> inti 7 + cincin 3 (jejak r=10
    # px @1280); di atas 1,2 tetap inti 11 + cincin 3 (r=14). p1/p2 di world cam Z1
    # (zoom 1,049) jadi memakai inti 7. Pin kecil (memory map) tetap r=5.
    # Revisi Opus 2026-12-09 (B3 pin G): bila `true_p` diberikan, p = posisi cakram yang
    # digeser; titik benar digambar sebagai titik tinta r=2 + tangkai 1 px.
    d = ImageDraw.Draw(c); r = 7 if big else 5
    if true_p is not None:
        pin_stem(c, true_p, p)
    d.ellipse([p[0] - r - 3, p[1] - r - 3, p[0] + r + 3, p[1] + r + 3], fill=(252, 246, 232))
    d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=col)


def ftag(k, place, seed):
    # Vonis Skipper 2026-12-11 08:42, varian (a) TIPIS: nama keluarga sans Medium
    # 12 px, stroke 0 (dulu sans Bold 12 + stroke 1 — terlalu gemuk dan dempet).
    # Baris PLACE (Elite 11) dan lebar tag tetap; strip kartu (mockup3) tidak berubah.
    name, full, col = rail2.FAM[k]
    f1, f2 = font('sans_m', 12), font('elite', 11)
    w = int(max(ImageDraw.Draw(Image.new('RGB', (1, 1))).textlength(full, font=f1), ImageDraw.Draw(Image.new('RGB', (1, 1))).textlength(place.upper(), font=f2))) + 24
    im = Image.new('RGBA', (w, 38), PAPER + (255,)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 5, 38], fill=col)
    tag_text(d, (12, 3), full, f1, col, stroke=0); d.text((12, 20), place.upper(), font=f2, fill=INK)
    return paper_piece(im, seed, edge=0, jag=1.2, angle=(seed % 5 - 2) * 0.7, edge_col=PAPER)


def p1():
    cam, c, L = world_cam(); L.block(0, 0, 400, 140)
    pts = {k: cam.to_screen(*geo(*ll)) for k, ll, _ in PROLOG}
    sep = pin_separation(pts, 10, cam.zoom, [k for k, _, _ in PROLOG])   # Opus B3
    for k, p in pts.items():
        dp = (p[0] + sep[k][0], p[1] + sep[k][1]) if k in sep else p
        pin(c, dp, rail2.fcol(k), true_p=p if k in sep else None); L.block(dp[0] - 14, dp[1] - 14, dp[0] + 14, dp[1] + 14)
    for i, (k, ll, place) in enumerate(PROLOG):
        L.place(c, ftag(k, place, 40 + i), pts[k], OFFS[k] + [(16, 16), (-120, 16)], max_dist=200)
    paste_tl(c, m3.card_with_family('1198–1210', ['Three continents.', 'One fall.'], '*', 41), 14, 10)
    rows = [('1198', 'Innocent III elected pope', 'A', 'other')]
    rail2.rail_fam(c, rows, 1198.05, 'R3')
    bottom(c, 'Three continents. One fall.', 'And a map remade.')
    label(c, 'P1 · PROLOG · ROLL-CALL OF THE SEVEN STORIES')
    return c


MEM = [('A', 41.90, 12.50), ('A', 49.40, 3.80), ('A', 45.44, 12.33), ('A', 44.12, 15.23), ('D', 30.05, 31.25), ('C', 45.78, 1.06),
       ('C', 49.10, 1.45), ('C', 48.85, 2.35), ('C', 46.79, 0.19), ('G', 43.72, 10.40), ('G', 30.03, 31.23), ('D', 33.27, 35.20),
       ('D', 34.35, 62.20), ('F', 13.90, 109.0), ('E', 47.5, 105.0), ('C', 49.24, 1.40)]


def p2():
    cam, c, L = world_cam(); L.block(0, 0, 400, 140)
    _pm = [(i, k, cam.to_screen(*geo(la, lo))) for i, (k, la, lo) in enumerate(MEM)]
    # Opus B3: aturan pin berdekatan sama di peta ingatan Z1 (r=5 + cincin 3 -> r_outer 8; < 1,5 r = 12 px)
    _sep = pin_separation({i: p for i, _k, p in _pm}, 8, cam.zoom, [i for i, _k, _p in _pm])
    for i, k, p in _pm:
        dp = (p[0] + _sep[i][0], p[1] + _sep[i][1]) if i in _sep else p
        pin(c, dp, rail2.fcol(k), big=False, true_p=p if i in _sep else None)
    a = cam.to_screen(*geo(41.01, 28.98)); m3.anchor(c, L, cam, 'intact', label_on=False)
    # cluster captions: one per family, placed at the family's centre of mass
    for k in 'ACDEFG':
        ps = [cam.to_screen(*geo(la, lo)) for kk, la, lo in MEM if kk == k]
        cx, cy = sum(p[0] for p in ps) / len(ps), sum(p[1] for p in ps) / len(ps)
        name, full, col = rail2.FAM[k]
        L.place(c, tag(f'{name}', 50 + ord(k), 11, bg=col, angle=-1), (cx, cy), [(-40, 18), (16, -30), (-120, -30), (16, 14)], max_dist=150)
    paste_tl(c, m3.card_with_family('1198 – MAR 1204', ['Before the fall:', 'six stories already moving.'], '*', 43), 14, 10)
    rows = [('13 Mar 1203', 'Ghiyath dies at Herat', 'D', 'other'), ('1203', 'Khmer annex Champa', 'F', 'other'),
            ('Autumn 1203', 'Temujin destroys the Kereit', 'E', 'battle'), ('6 Mar 1204', 'Château Gaillard falls', 'C', 'battle')]
    rail2.rail_fam(c, rows, 1204.2, 'R3')
    bottom(c, 'By March 1204, the bargain was dead —', 'and the city had still not fallen.')
    label(c, 'P2 · END OF PART I · MEMORY MAP IN FAMILY COLOURS')
    return c


if __name__ == '__main__':
    for n, fn in (('p1', p1), ('p2', p2)):
        os.makedirs(paths.OUT, exist_ok=True); pth = paths.out(f'mockup4_{n}.png'); fn().convert('RGB').save(pth); print(pth)
