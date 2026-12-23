"""Regenerates the data-sheet-perang example frames (rev. Ridho 16 Des 2026). 1280x720, engine geometry:
map 1120x623 at (0,0), rail 160 px right, subtitle band 97 px, year chip top-left.
Usage: python make_examples.py <fonts_dir> <out_dir>   (fonts_dir = engines/atlas-chronicle-1204/peta/fonts)"""
import sys, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD, OUT = sys.argv[1], sys.argv[2]
W, H, MW, MH = 1280, 720, 1120, 623
INK = (44, 34, 24); CREAM = (246, 239, 222); RED = (150, 36, 32); GREEN = (46, 98, 62); BLUE = (46, 82, 150)
def font(px, bold=False, sans=False, italic=False):
    f = ImageFont.truetype(f"{FD}/AlegreyaSans-{'Bold' if bold else 'Regular'}.ttf" if sans else f"{FD}/Alegreya.ttf", px)
    if not sans:
        try: f.set_variation_by_name('Bold' if bold else ('Italic' if italic else 'Regular'))
        except Exception: pass
    return f
def torn(d_img, x0, y0, x1, y1, fill=(242, 231, 197), seed=1):
    rnd = random.Random(seed); pts = []
    for x in range(x0, x1, 9): pts.append((x, y0 + rnd.uniform(-2.2, 2.2)))
    for y in range(y0, y1, 9): pts.append((x1 + rnd.uniform(-2.2, 2.2), y))
    for x in range(x1, x0, -9): pts.append((x, y1 + rnd.uniform(-2.2, 2.2)))
    for y in range(y1, y0, -9): pts.append((x0 + rnd.uniform(-2.2, 2.2), y))
    sh = Image.new('RGBA', d_img.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).polygon([(x + 4, y + 5) for x, y in pts], fill=(30, 22, 14, 110))
    d_img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
    ImageDraw.Draw(d_img).polygon(pts, fill=fill + (255,))
def base_map():
    img = Image.new('RGBA', (W, H), (43, 36, 29, 255)); rnd = random.Random(7)
    m = Image.new('RGBA', (MW, MH), (238, 229, 208, 255)); wash = Image.new('RGBA', (MW, MH), (0, 0, 0, 0)); wd = ImageDraw.Draw(wash)
    for cx, cy, rx, ry, col in ((560, 300, 620, 330, (150, 172, 120, 170)), (900, 200, 260, 190, (166, 184, 130, 150)), (250, 480, 300, 170, (160, 176, 126, 140))):
        wd.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=col)
    m.alpha_composite(wash.filter(ImageFilter.GaussianBlur(60))); d = ImageDraw.Draw(m)
    for _ in range(70):   # hills (faint symbols, tactical/war style)
        x, y = rnd.uniform(40, MW - 40), rnd.uniform(40, MH - 40); w = rnd.uniform(26, 46)
        d.arc([x, y, x + w, y + w * .7], 200, 340, fill=(120, 108, 84, 120), width=2)
    pts = [(646, 5), (682, 120), (640, 230), (590, 330), (570, 430), (605, 520), (666, 620)]
    d.line(pts, fill=(112, 140, 170, 255), width=7, joint='curve'); d.line(pts, fill=(150, 176, 200, 255), width=3, joint='curve')
    img.alpha_composite(m, (0, 0)); return img
def rail(img, active, legend_rows):
    d = ImageDraw.Draw(img); d.rectangle([MW, 0, W, MH], fill=(84, 74, 62, 255)); d.rectangle([MW, 0, W, 54], fill=(178, 74, 32, 255))
    d.text((MW + 12, 7), 'THE WORLD', font=font(14, True, True), fill=CREAM); d.text((MW + 12, 28), '1198-1210', font=font(13, True, True), fill=CREAM)
    ys = [1198, 1200, 1202, 1204, 1205, 1207]
    if active not in ys: ys[-1] = active
    for k, yv in enumerate(ys):
        yy = 78 + k * 40; on = yv == active
        if on: d.rectangle([MW + 4, yy - 4, W - 4, yy + 30], fill=CREAM)
        d.ellipse([MW + 12, yy + 4, MW + 22, yy + 14], outline=INK if on else CREAM, width=2)
        d.text((MW + 28, yy), str(yv), font=font(13, True, True), fill=INK if on else CREAM)
    ly0 = 78 + len(ys) * 40 + 4; d.rectangle([MW + 4, ly0, W - 4, ly0 + 10 + 17 * len(legend_rows)], fill=CREAM)   # legend: rail, under the timeline list
    for k, (kind, txt) in enumerate(legend_rows):
        x, y = MW + 12, ly0 + 7 + k * 17
        if kind == 'block': d.rectangle([x, y + 3, x + 9, y + 12], fill=(90, 80, 70))
        elif kind == 'contact': d.line([x, y + 3, x + 10, y + 13], fill=(200, 30, 36), width=3); d.line([x, y + 13, x + 10, y + 3], fill=(200, 30, 36), width=3)
        else: d.line([x, y + 8, x + 11, y + 8], fill=BLUE, width=3)
        d.text((x + 18, y), txt, font=font(11, False, True), fill=INK)
    d.rectangle([MW + 4, 543, W - 4, 589], fill=CREAM); d.text((MW + 14, 550), str(active), font=font(14, True, True), fill=INK); d.text((MW + 14, 569), 'The Fall' if active < 1210 else '', font=font(12, False, True), fill=INK)
def compass(img, cx=1066, cy=520, r=28):   # war level: bottom-right, above the scale (top-right is reserved for the war date card)
    d = ImageDraw.Draw(img, 'RGBA'); d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK + (200,), width=2, fill=(246, 239, 222, 170))
    d.polygon([(cx, cy - r + 3), (cx - 7, cy), (cx + 7, cy)], fill=INK); d.polygon([(cx, cy + r - 3), (cx - 7, cy), (cx + 7, cy)], fill=CREAM, outline=INK)
    f = font(14, True, True); d.text((cx - d.textlength('N', font=f) / 2, cy - r - 19), 'N', font=f, fill=INK)
    d.line([980, 600, 1086, 600], fill=INK, width=2); [d.line([x, 595, x, 605], fill=INK, width=2) for x in (980, 1033, 1086)]
    d.text((978, 578), '0     5    10 km', font=font(11, False, True), fill=INK)
def shield(d, x, y, c1, c2):
    d.polygon([(x, y), (x + 36, y), (x + 36, y + 28), (x + 18, y + 46), (x, y + 28)], fill=c1, outline=INK); d.polygon([(x + 18, y), (x + 36, y), (x + 36, y + 28), (x + 18, y + 46)], fill=c2)
def blocks(d, x, y, n, col):
    for k in range(n): bx, by = x + (k % 3) * 34, y + (k // 3) * 26; d.rectangle([bx, by, bx + 28, by + 20], fill=col, outline=INK)
def contact(d, x, y): d.line([x - 17, y - 17, x + 17, y + 17], fill=(200, 25, 35), width=8); d.line([x - 17, y + 17, x + 17, y - 17], fill=(200, 25, 35), width=8)
def arrow(d, a, b, col):
    d.line([a, b], fill=col, width=5); ang = math.atan2(b[1] - a[1], b[0] - a[0])
    for s in (-0.5, 0.5): d.line([b, (b[0] - 18 * math.cos(ang + s), b[1] - 18 * math.sin(ang + s))], fill=col, width=5)
def label(img, x, y, text, size=14):
    f = font(size, True); d = ImageDraw.Draw(img); tw = d.textlength(text, font=f); torn(img, int(x - 6), int(y - 3), int(x + tw + 6), int(y + size + 8), fill=CREAM, seed=len(text)); ImageDraw.Draw(img).text((x, y), text, font=f, fill=INK)
def still(img, x, y, w, h, cap):
    torn(img, x - 10, y - 10, x + w + 10, y + h + 10, fill=(246, 239, 222), seed=3); d = ImageDraw.Draw(img)
    d.rectangle([x, y, x + w, y + h], fill=(92, 80, 66)); d.text((x + 12, y + h - 30), cap, font=font(15, True, True), fill=CREAM)
    d.text((x + 12, y + 8), 'AI generated', font=font(18, True), fill=(255, 246, 220))
def chip_sub(img, year, sub):
    d = ImageDraw.Draw(img); torn(img, 16, 14, 16 + int(d.textlength(year, font=font(20, True)) + 28), 52, fill=(74, 63, 50), seed=5); ImageDraw.Draw(img).text((30, 21), year, font=font(20, True), fill=CREAM)
    d.rectangle([0, MH, W, H], fill=(38, 30, 22, 255)); f = font(23, False, True); tw = d.textlength(sub, font=f); d.text(((MW - tw) / 2, MH + 34), sub, font=f, fill=(255, 250, 235))
def sheet(img, title, date, left, right, rows):
    x0, y0, x1 = 24, 72, 464; h = 54 + 58 + 50 * len(rows) + 28; y1 = y0 + h; torn(img, x0, y0, x1, y1, seed=2); d = ImageDraw.Draw(img)
    d.ellipse([x0 + 198, y0 - 6, x0 + 214, y0 + 10], fill=(140, 30, 30)); tf = font(22, True); d.text(((x0 + x1) / 2 - d.textlength(title, font=tf) / 2, y0 + 14), title, font=tf, fill=INK)
    df = font(15, italic=True); d.text(((x0 + x1) / 2 - d.textlength(date, font=df) / 2, y0 + 42), date, font=df, fill=(90, 76, 58)); d.line([x0 + 22, y0 + 66, x1 - 22, y0 + 66], fill=(160, 140, 110), width=2)
    for (name, cmd, col, c1, c2), cx in ((left, x0 + 26), (right, x0 + 232)):
        shield(d, cx, y0 + 76, c1, c2); d.text((cx + 44, y0 + 76), name, font=font(18, True), fill=col); d.text((cx + 44, y0 + 99), cmd, font=font(14, italic=True), fill=INK)
    d.line([x0 + 220, y0 + 76, x0 + 220, y1 - 40], fill=(160, 140, 110), width=1); yy = y0 + 132
    for lab, a, b in rows:
        lf = font(12, False, True); d.text(((x0 + x1) / 2 - d.textlength(lab, font=lf) / 2, yy), lab.upper(), font=lf, fill=(110, 96, 74))
        vf = font(24, True); d.text((x0 + 120 - d.textlength(a, font=vf) / 2, yy + 14), a, font=vf, fill=INK); d.text((x0 + 330 - d.textlength(b, font=vf) / 2, yy + 14), b, font=vf, fill=INK); yy += 50
    return y1
LEG = [('block', 'block = company'), ('contact', '= contact')]
# 01 / 03: pre-contact, sheet SKIPPED (both strengths '-'), no still before contact (Ridho 16 Des)
def pre(name, year, yr_label, sub, west, east, arrows):
    img = base_map(); d = ImageDraw.Draw(img, 'RGBA'); rail(img, year, LEG + ([('arrow', '= march')] if arrows else [])); compass(img); d = ImageDraw.Draw(img)
    (wn, wx, wy, wc, wcol, wsh), (en, ex, ey, ec, ecol, esh) = west, east
    shield(d, wx, wy - 52, *wsh); d.text((wx + 44, wy - 44), wn, font=font(17, True), fill=INK); blocks(d, wx, wy, wc, wcol)
    shield(d, ex, ey - 52, *esh); d.text((ex + 44, ey - 44), en, font=font(17, True), fill=INK); blocks(d, ex, ey, ec, ecol)
    for a, b, c in arrows: arrow(d, a, b, c)
    place, px, py = name; d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=(150, 20, 40), outline=CREAM, width=2); label(img, px + 14, py - 12, place)
    chip_sub(img, yr_label, sub); return img
a = pre(('Adrianople', 905, 265), 1205, 'APRIL 1205', 'Near Adrianople, Baldwin met the Bulgarian army.', ('Baldwin', 520, 330, 4, (150, 40, 40), ((196, 160, 70), (150, 40, 40))), ('Kaloyan', 930, 150, 6, (46, 98, 62), ((196, 160, 70), (46, 98, 62))), [((690, 350), (860, 290), (150, 40, 40))])
a.convert('RGB').save(f'{OUT}/01-adrianople-1205-pra-kontak-sheet-dilewati.png')
b = pre(('Bouvines', 905, 265), 1214, 'JULY 1214', 'In the north, the allies met Philip\'s army at Bouvines, near Lille.', ('Philip', 520, 330, 6, (46, 82, 150), ((196, 160, 70), (46, 82, 150))), ('Otto', 930, 150, 7, (150, 40, 40), ((240, 236, 224), (150, 40, 40))), [((690, 350), (860, 290), BLUE), ((955, 230), (905, 275), (150, 40, 40))])
b.convert('RGB').save(f'{OUT}/03-bouvines-1214-pra-kontak-sheet-dilewati.png')
# 02: post-contact, state B sheet (result row only: script names the result), still allowed after contact; sheet with 1 data row = 190 px high, still 560x315 fits below it
img = base_map(); rail(img, 1205, LEG); compass(img); d = ImageDraw.Draw(img)
shield(d, 930, 98, (196, 160, 70), (46, 98, 62)); d.text((974, 106), 'Kaloyan', font=font(17, True), fill=INK); blocks(d, 930, 150, 6, (46, 98, 62)); blocks(d, 700, 320, 4, (150, 40, 40)); contact(d, 905, 285)
d.ellipse([899, 252, 911, 264], fill=(150, 20, 40), outline=CREAM, width=2); label(img, 919, 243, 'Adrianople')
ybot = sheet(img, 'BATTLE OF ADRIANOPLE', '14 April 1205 - after the battle', ('LATIN EMPIRE', 'Baldwin of Flanders', RED, (196, 160, 70), RED), ('BULGARIA', 'Kaloyan', GREEN, (196, 160, 70), GREEN), [('Captured / killed', 'Baldwin taken alive', 'Louis killed')])
still(img, 24, 290, 560, 315, 'Adrianople, April 1205 - still 560x315 (left-bottom, 28 px below the sheet)'); chip_sub(img, 'APRIL 1205', 'Baldwin was taken alive. The emperor was now Kaloyan\'s prisoner.')
img.convert('RGB').save(f'{OUT}/02-adrianople-1205-pasca-kontak.png'); print('sheet bottom y', ybot)
