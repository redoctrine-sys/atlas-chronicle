from PIL import Image, ImageDraw
from collage import *
import mockup3 as m3
import rail2

ROWS = [('28 Nov 1199', 'Tournament at Écry', 'A', 'other'), ('17 Feb 1200', 'al-Adil sultan of Egypt', 'D', 'other'),
        ('22 May 1200', 'Treaty of Le Goulet', 'C', 'other'), ('Spring 1201', 'Venice contract signed', 'A', 'city'),
        ('1202', 'Liber Abaci written', 'G', 'other'), ('Nov 1202', 'Zara falls to the crusade', 'A', 'battle'),
        ('13 Mar 1203', 'Ghiyath dies at Herat', 'D', 'other'), ('1203', 'Khmer annex Champa', 'F', 'other'),
        ('Autumn 1203', 'Temujin destroys the Kereit', 'E', 'battle')]
T = 1203.8


def base():
    cam, c, L = m3.setup(45.0, 100.0, 2.4)
    return c


cols = []
names = [('R0', 'R0 · sekarang: garis warna'), ('R1', 'R1 · nama keluarga di strip aktif'), ('R2', 'R2 · lajur keluarga (tanpa benang)'),
         ('R3', 'R3 · pelacak keluarga + R1'), ('R4', 'R4 · R3 + pointer bercabang')]
for v, name in names:
    c = base()
    if v == 'R0':
        rail(c, [(d, l, rail2.fcol(f), k) for d, l, f, k in ROWS], style='combo'); m3.phase_bar(c, T)
    else:
        rail2.rail_fam(c, ROWS, T, v)
    crop = c.crop((RAIL_X - 40, 0, W, MAP_H)).convert('RGB')
    lab = Image.new('RGB', (crop.width, 40), (30, 26, 22)); ImageDraw.Draw(lab).text((10, 10), name, font=font('sans_b', 13), fill=(255, 220, 120))
    col = Image.new('RGB', (crop.width, crop.height + 40)); col.paste(lab, (0, 0)); col.paste(crop, (0, 40)); cols.append(col)
sheet = Image.new('RGB', (sum(c.width for c in cols) + 12 * (len(cols) + 1), cols[0].height + 24), (20, 18, 16))
x = 12
for col in cols: sheet.paste(col, (x, 12)); x += col.width + 12
sheet = sheet.resize((sheet.width * 2, sheet.height * 2), Image.LANCZOS)
import os, paths; os.makedirs(paths.OUT, exist_ok=True); sheet.save(paths.out('rail_family_variants.png')); print(paths.out('rail_family_variants.png'))
