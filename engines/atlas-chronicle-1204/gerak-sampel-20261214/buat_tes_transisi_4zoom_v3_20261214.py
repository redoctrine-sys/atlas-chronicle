#!/usr/bin/env python3
"""Tes transisi 4 zoom v3 (Skipper: movement menuju titik tengah event
selanjutnya kurang pas).
Perbaikan: tiap transisi DUA fase berurutan — (1) PAN dulu: kamera
bergerak menuju titik tengah event berikutnya (Chateau Gaillard) sampai
event tepat di tengah frame, zoom nyaris tetap; (2) ZOOM masuk berjangkar
titik event itu (cx,cy tetap = titik event, event tidak bergeser dari
tengah frame). Crossfade antarlevel terjadi saat event di tengah frame
di KEDUA level, jadi tidak ada melayang ke tengah frame kosong dan event
tidak melompat posisi. Sesudah masuk level baru, kamera pan/zoom-out
mengungkap level itu, lalu pan lagi ke event untuk transisi berikut."""
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from buat_tes_transisi_4zoom_v2_20261214 import buat_region, buat_seine, overlay, font

BASE = os.path.expanduser("~/workspace/produksi-1204")
OUT = os.path.join(BASE, "gerak-sampel-20261214")
W, H, FPS, DUR = 1280, 720, 30, 22.4
PAD = 0.30  # bantalan kanvas agar crop bisa berpusat di titik event mana pun

def pad(im, fill):
    iw, ih = im.size; px, py = int(iw*PAD), int(ih*PAD)
    c = Image.new(im.mode, (iw+2*px, ih+2*py), fill)
    c.paste(im, (px, py)); return c

def tr(p):  # koordinat kanvas asli -> kanvas berbantalan
    return tuple((v + PAD) / (1 + 2*PAD) for v in p)

def crop(im, w, cx, cy):
    iw, ih = im.size
    cw = iw * w / (1 + 2*PAD); ch = cw * H / W
    x0 = min(max(cx*iw - cw/2, 0), iw - cw)
    y0 = min(max(cy*ih - ch/2, 0), ih - ch)
    return im.crop((int(x0), int(y0), int(x0+cw), int(y0+ch))).resize((W, H), Image.LANCZOS)

# titik tengah event (Chateau Gaillard) di tiap kanvas level
EVENT = [tr((.505, .270)),   # dunia v4
         tr((.440, .578)),   # region R1
         tr((.670, .582)),   # taktis Seine
         tr((.498, .497))]   # pertempuran Gaillard
CTR = tr((.5, .5))

# kunci kamera per level: (t, w, cx, cy). Fase PAN = w nyaris tetap,
# pusat bergerak ke EVENT; fase ZOOM = pusat tetap EVENT, w mengecil.
KEYS = {
 0: [(0.0, 1.00, *CTR), (1.4, 1.00, *CTR),
     (3.2, 0.84, *EVENT[0]),
     (5.2, 0.17, *EVENT[0])],
 1: [(4.4, 0.68, *EVENT[1]), (5.6, 0.68, *EVENT[1]),
     (7.4, 0.98, *CTR), (8.4, 0.98, *CTR),
     (10.0, 0.82, *EVENT[1]),
     (12.0, 0.40, *EVENT[1])],
 2: [(11.4, 0.66, *EVENT[2]), (12.6, 0.66, *EVENT[2]),
     (14.4, 0.98, *CTR), (15.2, 0.98, *CTR),
     (16.8, 0.80, *EVENT[2]),
     (18.8, 0.38, *EVENT[2])],
 3: [(18.2, 0.64, *EVENT[3]), (19.4, 0.64, *EVENT[3]),
     (21.2, 0.94, *tr((.47, .55))),
     (22.4, 0.80, *EVENT[3])],
}
TRANS = [(4.4, 5.4, 0, 1), (11.4, 12.4, 1, 2), (18.2, 19.2, 2, 3)]

def smoother(u):
    u = max(0.0, min(1.0, u)); return u*u*u*(u*(u*6-15)+10)

def cam(lv, t):
    ks = KEYS[lv]
    if t <= ks[0][0]: return ks[0][1:]
    if t >= ks[-1][0]: return ks[-1][1:]
    i = max(k for k in range(len(ks)-1) if ks[k][0] <= t)
    a, b = ks[i], ks[i+1]
    u = smoother((t - a[0]) / (b[0] - a[0]))
    w = math.exp(math.log(a[1]) + (math.log(b[1]) - math.log(a[1])) * u)
    return w, a[2] + (b[2]-a[2])*u, a[3] + (b[3]-a[3])*u

def level_frame(levels, lv, t):
    geo, ov = levels[lv]
    w, cx, cy = cam(lv, t)
    return crop(geo, w, cx, cy), (crop(ov, w, cx, cy) if ov else None)

def main():
    ikon = os.path.join(BASE, "ikon-peta-ukiran")
    r_geo = Image.open(os.path.join(OUT, "region-r1-basis-v2.png")).convert("RGB")
    r_full = Image.open(os.path.join(OUT, "region-r1-perisai-render-data-v2.png")).convert("RGB")
    s_geo = Image.open(os.path.join(ikon, "seine-taktis-basis-v2.png")).convert("RGB")
    s_full = Image.open(os.path.join(ikon, "seine-taktis-tanpa-blok-v2.png")).convert("RGB")
    dunia = Image.open(os.path.join(BASE, "peta/peta-dunia-1204-plain-v4.png")).convert("RGB")
    gaillard = Image.open(os.path.join(
        BASE, "ikon-peta-ukiran/frame-pertempuran-gaillard-v16-v106-kontak.png")).convert("RGB")
    up = lambda im: im.resize((2560, 1440), Image.LANCZOS)
    paper = (238, 230, 210)
    levels = [
        (pad(dunia, paper), None),
        (pad(up(r_geo), paper), pad(up(overlay(r_geo, r_full)), (0, 0, 0, 0))),
        (pad(up(s_geo), paper), pad(up(overlay(s_geo, s_full)), (0, 0, 0, 0))),
        (pad(up(gaillard), paper), None),
    ]
    clip = os.path.join(OUT, "tes-transisi-4zoom-v3-20261214.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                           "-movflags", "+faststart", clip],
                          stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                          stderr=subprocess.DEVNULL)
    for i in range(int(DUR*FPS)):
        t = i / FPS
        trn = next(((a, b, x, y) for a, b, x, y in TRANS if a <= t <= b), None)
        if trn is None:
            lv = 0 if t < TRANS[0][0] else 1 if t < TRANS[1][0] else 2 if t < TRANS[2][0] else 3
            geo, ov = level_frame(levels, lv, t)
            frame = geo.convert("RGBA")
            if ov: frame.alpha_composite(ov)
        else:
            a, b, x, y = trn; u = (t - a) / (b - a)
            g_old, ov_old = level_frame(levels, x, t)
            g_new, ov_new = level_frame(levels, y, t)
            frame = Image.blend(g_old, g_new, smoother(u)).convert("RGBA")
            if ov_old:
                al = ov_old.split()[3].point(lambda v: int(v * (1 - smoother(u/0.45))))
                ov_old.putalpha(al); frame.alpha_composite(ov_old)
            if ov_new:
                al = ov_new.split()[3].point(lambda v: int(v * smoother((u-0.55)/0.45)))
                ov_new.putalpha(al); frame.alpha_composite(ov_new)
        ff.stdin.write(frame.convert("RGB").tobytes())
    ff.stdin.close(); ff.wait()

    times = [0, 1.4, 2.3, 3.2, 4.2, 4.9, 5.4, 6.5, 7.4, 8.4, 9.2, 10.0,
             11.0, 11.9, 12.4, 13.5, 14.4, 15.2, 16.0, 16.8, 17.8, 18.7, 19.2, 20.3, 22.3]
    thumbs = []
    for tt in times:
        tmp = f"/tmp/transisi-v3-{tt}.png"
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
        d.ellipse([x+208, y+115, x+218, y+125], outline=(255, 60, 40), width=2)
    sp = os.path.join(OUT, "lembar-frame-transisi-v3-20261214.jpg")
    sheet.save(sp, quality=88)
    print(clip); print(sp)

if __name__ == "__main__":
    main()
