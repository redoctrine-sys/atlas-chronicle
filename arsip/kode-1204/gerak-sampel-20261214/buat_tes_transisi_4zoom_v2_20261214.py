#!/usr/bin/env python3
"""Tes transisi 4 zoom v2 (Skipper: kurang smooth).
Perbaikan: kamera SATU lintasan log-zoom Catmull-Rom (kecepatan kontinu,
tanpa hentakan antar segmen), label level lama fade out DULU baru label
level baru fade in (lapisan overlay terpisah, tanpa dobel), region
dirender ulang dari data Cliopatria (perisai, tanpa blok, bukan edit
manual), taktis Seine tanpa blok Philip + legenda tanpa Troops."""
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.expanduser("~/workspace/produksi-1204")
OUT = os.path.join(BASE, "gerak-sampel-20261214")
W, H, FPS, DUR = 1280, 720, 30, 18.0

def font(size, bold=False):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if bold else "")
    return ImageFont.truetype(p, size) if os.path.exists(p) else ImageFont.load_default()

# ---------- 1. region dari data (renderer R1, perisai bukan blok) ----------
def shield(d, cx, cy, w, h, fill, emblem):
    x0, y0, x1, y1 = cx-w/2, cy-h/2, cx+w/2, cy+h/2
    pts = [(x0, y0), (x1, y0), (x1, y0+h*0.45)]
    for i in range(1, 13):
        t = i/12; pts.append((x1-(w/2)*(t**1.6), y0+h*0.45+(h*0.55)*t))
    for i in range(11, -1, -1):
        t = i/12; pts.append((x0+(w/2)*(t**1.6), y0+h*0.45+(h*0.55)*t))
    d.polygon(pts, fill=fill+(255,), outline=(40, 30, 20, 255), width=3)
    g = (232, 190, 80, 255)
    if emblem == "fleur":
        d.ellipse([cx-6, cy-h*0.30, cx+6, cy-h*0.02], fill=g)
        d.ellipse([cx-w*0.30, cy-h*0.18, cx-w*0.08, cy+h*0.06], fill=g)
        d.ellipse([cx+w*0.08, cy-h*0.18, cx+w*0.30, cy+h*0.06], fill=g)
        d.rectangle([cx-w*0.22, cy+h*0.08, cx+w*0.22, cy+h*0.16], fill=g)
        d.polygon([(cx-6, cy+h*0.16), (cx+6, cy+h*0.16), (cx, cy+h*0.34)], fill=g)
    else:
        for k in range(3):
            yy = cy - h*0.24 + k*h*0.22
            d.rounded_rectangle([cx-w*0.30, yy, cx+w*0.30, yy+h*0.12], 4, fill=g)
    return (x0, y0, x1, y1)

def buat_region():
    sys.path.insert(0, os.path.join(BASE, "peta/regional"))
    import render_r1_layak_20261214 as R1
    img, fr, land, masks = R1.render_base(1.6, 49.9, 1500, Wpx=1280)
    base = img.copy()  # geografi tanpa label/simbol
    d = ImageDraw.Draw(img, "RGBA")
    R1.river_line(d, fr, R1.SEINE_RIVER, width=4)
    d.text(fr.p1(-1.6, 50.15), "English Channel",
           font=R1.font(19, "serif-italic"), fill=R1.R.OCEAN_LBL+(255,), anchor="mm")
    placed = [b for _, b in R1.chrome(
        img, "1203", "England–France", R1.FRANCE, 250, 1500,
        [("hatch", "Vassal / disputed", R1.FRANCE),
         ("dashed", "Province border", R1.FRANCE)])]
    gx, gy = fr.p1(1.42, 49.24); px_, py_ = fr.p1(2.35, 48.86)
    ctrl = [(px_-26, py_+6), fr.p1(1.88, 48.96), fr.p1(1.60, 49.10), (gx+32, gy+20)]
    R1.arrow_silhouette(img, ctrl, R1.FRANCE, 1.0)
    d = ImageDraw.Draw(img, "RGBA")
    # perisai berlogo, TANPA blok pasukan (keputusan Skipper skala region)
    bx, by = px_+14, py_+62
    placed.append(shield(d, bx, by, 40, 48, R1.FRANCE, "fleur"))
    placed.append(R1.plate(d, bx+24, by, "Philip", 19, "right"))
    jx, jy = fr.p1(-0.55, 49.55)  # John/Angevin di Normandia barat Rouen
    placed.append(shield(d, jx, jy, 40, 48, R1.ANGEVIN, "lions"))
    placed.append(R1.plate(d, jx+24, jy, "John", 19, "right"))
    for name, lon, lat, kind, col, active, side in sorted(R1.CITIES_R1, key=lambda c: not c[5]):
        x, y = fr.p1(lon, lat)
        placed.append(R1.city_disc(d, x, y, col, kind,
                                   scale=1.0 if active else 0.82, ring=active))
        off = 38 if active else 26
        placed.append(R1.plate(d, x+off if side == "right" else x-off, y, name,
                               20 if active else 18, side))
    R1.region_labels(img, fr, masks, placed, [
        ("ANGEVIN", -1.7, 52.6, 30, 8), ("NORMANDY", -0.85, 48.82, 20, 4),
        ("FRANCE", 2.55, 47.72, 26, 6), ("HRE", 6.8, 50.6, 22, 5),
        ("FLANDERS", 3.15, 51.08, 17, 3), ("CHAMPAGNE", 4.75, 48.35, 17, 2),
        ("BRITTANY", -2.9, 48.25, 18, 4), ("ALBA", -3.2, 57.3, 20, 5),
        ("VERMANDOIS", 2.95, 49.9, 16, 2), ("IRELAND", -8.0, 53.4, 18, 4)])
    full = img.convert("RGB"); geo = base.convert("RGB")
    full.save(os.path.join(OUT, "region-r1-perisai-render-data-v2.png"))
    geo.save(os.path.join(OUT, "region-r1-basis-v2.png"))
    return geo, full

# ---------- 2. taktis Seine tanpa blok (varian renderer v25) ----------
def buat_seine():
    src = open(os.path.join(BASE, "ikon-peta-ukiran/buat_seine_v25_opus0250.py")).read()
    src = src.replace('rows = ["Troops", "French vassal", "HRE"]',
                      'rows = ["French vassal", "HRE"]')
    i = src.index("    # SATU blok peleton datar Philip")
    j = src.index("\n    return ", i) + 1
    src = src[:i] + src[j:]  # buang blok Philip + labelnya
    i = src.index('if __name__ == "__main__":')
    src = src[:i] + (
        'render(1.0).save(os.path.join(IKON, "seine-taktis-tanpa-blok-v2.png"))\n'
        'PAL.lembutkan_ke_wash_v4(_base.copy()).convert("RGB").save(os.path.join(IKON, "seine-taktis-basis-v2.png"))\n'
        'print("seine v2 ok")\n')
    p = os.path.join(OUT, "buat_seine_taktis_v2.py")
    open(p, "w").write(src)
    subprocess.run([sys.executable, p], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
    ikon = os.path.join(BASE, "ikon-peta-ukiran")
    return (Image.open(os.path.join(ikon, "seine-taktis-basis-v2.png")).convert("RGB"),
            Image.open(os.path.join(ikon, "seine-taktis-tanpa-blok-v2.png")).convert("RGB"))

# ---------- lapisan overlay dari selisih full vs geografi ----------
def overlay(geo, full):
    a = np.asarray(full).astype(int) - np.asarray(geo).astype(int)
    alpha = np.clip(np.abs(a).max(axis=2) * 3, 0, 255).astype(np.uint8)
    ov = np.dstack([np.asarray(full), alpha])
    return Image.fromarray(ov, "RGBA")

def crop(im, w, cx, cy):
    iw, ih = im.size
    cw = iw * w; ch = cw * H / W
    if ch > ih: ch = ih; cw = ch * W / H
    x0 = min(max(cx*iw - cw/2, 0), iw - cw)
    y0 = min(max(cy*ih - ch/2, 0), ih - ch)
    return im.crop((int(x0), int(y0), int(x0+cw), int(y0+ch))).resize((W, H), Image.LANCZOS)

# ---------- kamera satu lintasan: Catmull-Rom di (log w, cx, cy) ----------
# kunci global: (t, level, w, cx, cy) — w fraksi lebar tampil di kanvas level itu
KEYS = [
    (0.0, 0, 1.00, .500, .500),
    (2.0, 0, 0.55, .502, .400),
    (4.0, 0, 0.16, .505, .290),   # dunia -> region (transisi 3.2-4.8)
    (4.0, 1, 0.98, .500, .500),
    (6.5, 1, 0.80, .490, .530),
    (8.5, 1, 0.46, .475, .565),   # region -> taktis (7.7-9.3)
    (8.5, 2, 0.98, .500, .500),
    (11.0, 2, 0.82, .520, .505),
    (13.0, 2, 0.50, .540, .505),  # taktis -> perang (12.2-13.8)
    (13.0, 3, 0.98, .500, .500),
    (15.5, 3, 0.72, .490, .580),
    (18.0, 3, 0.60, .475, .660),
]
TRANS = [(3.2, 4.8, 0, 1), (7.7, 9.3, 1, 2), (12.2, 13.8, 2, 3)]

def cam_keys(level):
    return [(t, math.log(w), cx, cy) for t, lv, w, cx, cy in KEYS if lv == level]

def catmull(keys, t):
    """Interpolasi Catmull-Rom: kecepatan kontinu di tiap kunci."""
    if t <= keys[0][0]: return keys[0][1:]
    if t >= keys[-1][0]: return keys[-1][1:]
    i = max(k for k in range(len(keys)-1) if keys[k][0] <= t)
    p1, p2 = keys[i], keys[i+1]
    p0 = keys[i-1] if i > 0 else (2*p1[0]-p2[0],) + tuple(2*a-b for a, b in zip(p1[1:], p2[1:]))
    p3 = keys[i+2] if i+2 < len(keys) else (2*p2[0]-p1[0],) + tuple(2*a-b for a, b in zip(p2[1:], p1[1:]))
    u = (t - p1[0]) / (p2[0] - p1[0])
    out = []
    for a, b, c, dd in zip(p0[1:], p1[1:], p2[1:], p3[1:]):
        out.append(0.5*((2*b) + (-a+c)*u + (2*a-5*b+4*c-dd)*u*u +
                        (-a+3*b-3*c+dd)*u*u*u))
    return tuple(out)

def smoother(u):
    u = max(0.0, min(1.0, u)); return u*u*u*(u*(u*6-15)+10)

def level_frame(levels, lv, t):
    geo, ov = levels[lv]
    lw, cx, cy = catmull(cam_keys(lv), t)
    w = min(1.0, math.exp(lw))
    return crop(geo, w, cx, cy), (crop(ov, w, cx, cy) if ov else None)

def main():
    r_geo, r_full = buat_region()
    s_geo, s_full = buat_seine()
    dunia = Image.open(os.path.join(BASE, "peta/peta-dunia-1204-plain-v4.png")).convert("RGB")
    gaillard = Image.open(os.path.join(
        BASE, "ikon-peta-ukiran/frame-pertempuran-gaillard-v16-v106-kontak.png")).convert("RGB")
    up = lambda im: im.resize((2560, 1440), Image.LANCZOS)
    levels = [  # (geografi, overlay label) — dunia & perang label menyatu di geografi
        (dunia, None),
        (up(r_geo), up(overlay(r_geo, r_full))),
        (up(s_geo), up(overlay(s_geo, s_full))),
        (up(gaillard), None),
    ]
    clip = os.path.join(OUT, "tes-transisi-4zoom-v2-20261214.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                           "-movflags", "+faststart", clip],
                          stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                          stderr=subprocess.DEVNULL)
    for i in range(int(DUR*FPS)):
        t = i / FPS
        tr = next(((a, b, x, y) for a, b, x, y in TRANS if a <= t <= b), None)
        if tr is None:
            lv = 0 if t < TRANS[0][0] else 1 if t < TRANS[1][0] else 2 if t < TRANS[2][0] else 3
            geo, ov = level_frame(levels, lv, t)
            frame = geo.convert("RGBA")
            if ov: frame.alpha_composite(ov)
        else:
            a, b, x, y = tr; u = (t - a) / (b - a)
            g_old, ov_old = level_frame(levels, x, t)
            g_new, ov_new = level_frame(levels, y, t)
            # geografi blend mulus sepanjang jendela
            frame = Image.blend(g_old, g_new, smoother(u)).convert("RGBA")
            # label lama keluar dulu (u 0-0.45), jeda, label baru masuk (u 0.55-1)
            if ov_old:
                al = ov_old.split()[3].point(lambda v: int(v * (1 - smoother(u/0.45))))
                ov_old.putalpha(al); frame.alpha_composite(ov_old)
            if ov_new:
                al = ov_new.split()[3].point(lambda v: int(v * smoother((u-0.55)/0.45)))
                ov_new.putalpha(al); frame.alpha_composite(ov_new)
        ff.stdin.write(frame.convert("RGB").tobytes())
    ff.stdin.close(); ff.wait()

    # lembar frame rapat: tiap 0,5 dtk di jendela transisi + kunci level
    times = [0, 2, 3.2, 3.6, 4.0, 4.4, 4.8, 6.5, 7.7, 8.1, 8.5, 8.9, 9.3,
             11, 12.2, 12.6, 13.0, 13.4, 13.8, 15.5, 17.9]
    thumbs = []
    for tt in times:
        tmp = f"/tmp/transisi-v2-{tt}.png"
        subprocess.run(["ffmpeg", "-y", "-ss", str(tt), "-i", clip,
                        "-frames:v", "1", tmp],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        thumbs.append(Image.open(tmp).convert("RGB").resize((426, 240)))
    cols = 3; rows = math.ceil(len(times)/cols)
    sheet = Image.new("RGB", (426*cols, 240*rows), (30, 26, 20))
    d = ImageDraw.Draw(sheet)
    for i, (tt, th) in enumerate(zip(times, thumbs)):
        x, y = (i % cols)*426, (i//cols)*240
        sheet.paste(th, (x, y))
        d.rectangle([x+6, y+6, x+82, y+34], fill=(0, 0, 0))
        d.text((x+12, y+10), f"{tt:.1f}s", font=font(18, True), fill=(255, 240, 200))
    sp = os.path.join(OUT, "lembar-frame-rapat-transisi-v2-20261214.jpg")
    sheet.save(sp, quality=88)
    print(clip); print(sp)

if __name__ == "__main__":
    main()
