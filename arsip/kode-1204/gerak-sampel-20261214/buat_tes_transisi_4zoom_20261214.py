#!/usr/bin/env python3
"""Tes transisi antar peta 4 zoom: dunia v4 wash -> region (tanpa blok pasukan,
bendera/perisai) -> taktis Seine -> pertempuran Gaillard. Kamera menerus."""
import math, subprocess, os
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.expanduser("~/workspace/produksi-1204")
OUT = os.path.join(BASE, "gerak-sampel-20261214")
W, H, FPS, DUR = 1280, 720, 30, 16.0

def font(size, bold=False):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def shield(draw, cx, cy, w, h, fill, emblem):
    x0, y0, x1, y1 = cx-w/2, cy-h/2, cx+w/2, cy+h/2
    pts = [(x0, y0), (x1, y0), (x1, y0+h*0.45)]
    for i in range(1, 13):
        t = i/12
        pts.append((x1-(w/2)*(t**1.6), y0+h*0.45+(h*0.55)*t))
    for i in range(11, -1, -1):
        t = i/12
        pts.append((x0+(w/2)*(t**1.6), y0+h*0.45+(h*0.55)*t))
    draw.polygon(pts, fill=fill, outline=(40, 30, 20), width=3)
    if emblem == "fleur":  # fleur-de-lis emas sederhana
        g = (232, 190, 80)
        draw.ellipse([cx-6, cy-h*0.30, cx+6, cy-h*0.02], fill=g)
        draw.ellipse([cx-w*0.30, cy-h*0.18, cx-w*0.08, cy+h*0.06], fill=g)
        draw.ellipse([cx+w*0.08, cy-h*0.18, cx+w*0.30, cy+h*0.06], fill=g)
        draw.rectangle([cx-w*0.22, cy+h*0.08, cx+w*0.22, cy+h*0.16], fill=g)
        draw.polygon([(cx-6, cy+h*0.16), (cx+6, cy+h*0.16), (cx, cy+h*0.34)], fill=g)
    else:  # tiga singa emas = tiga pita emas
        g = (232, 190, 80)
        for k in range(3):
            yy = cy - h*0.24 + k*h*0.22
            draw.rounded_rectangle([cx-w*0.30, yy, cx+w*0.30, yy+h*0.12], 4, fill=g)

def plate(draw, x, y, text, size=21):
    f = font(size, True)
    tw = draw.textlength(text, font=f)
    draw.rounded_rectangle([x, y, x+tw+18, y+size+14], 7,
                           fill=(245, 238, 222), outline=(60, 48, 36), width=2)
    draw.text((x+9, y+6), text, font=f, fill=(45, 36, 26))

def buat_region_baru():
    im = Image.open(os.path.join(BASE, "peta/regional/r1-20261214/r1-frame-bukti-1500km-1203.png")).convert("RGB")
    d = ImageDraw.Draw(im)
    # hapus blok pasukan Philip + labelnya: timpa biru domain Prancis + hatch vasal di timur
    blue = im.getpixel((655, 530))
    pale = im.getpixel((820, 470))
    d.rectangle([668, 500, 845, 558], fill=pale)
    for i in range(14):
        x = 640 + i*14
        d.line([x, 558, x+40, 500], fill=(120, 145, 165), width=3)
    d.polygon([(668,500),(758,500),(772,532),(758,558),(668,558)], fill=blue)
    # perisai Philip (fleur-de-lis) di tempat blok lama + label menempel
    shield(d, 698, 530, 40, 48, (35, 70, 160), "fleur")
    plate(d, 728, 514, "Philip")
    # perisai John/Angevin di Normandia, barat Rouen
    shield(d, 520, 305, 40, 48, (150, 45, 45), "lions")
    plate(d, 546, 287, "John")
    # legenda tanpa Troops
    d.rounded_rectangle([14, 492, 232, 606], 8, fill=(245, 238, 222), outline=(60, 48, 36), width=2)
    for i in range(4):
        d.line([28+i*9, 540, 40+i*9, 518], fill=(70, 110, 180), width=3)
    d.text((74, 520), "Vassal / disputed", font=font(16), fill=(45, 36, 26))
    for i in range(3):
        d.line([28+i*18, 574, 40+i*18, 574], fill=(60, 48, 36), width=3)
    d.text((74, 564), "Province border", font=font(16), fill=(45, 36, 26))
    p = os.path.join(OUT, "region-r1-perisai-tanpa-blok-20261214.png")
    im.save(p)
    return im

# --- kamera ---
def smooth(t):
    t = max(0.0, min(1.0, t))
    return t*t*(3-2*t)

def lerp(a, b, t):
    return a + (b-a)*t

# segmen: (mulai, selesai, gambar, [(t_rel, w, cx, cy), ...]) w=fraksi lebar tampil
def seg_state(keys, t):
    if t <= keys[0][0]:
        return keys[0][1:]
    for a, b in zip(keys, keys[1:]):
        if a[0] <= t <= b[0]:
            u = smooth((t-a[0])/(b[0]-a[0])) if b[0] > a[0] else 1
            # zoom logaritmik agar kecepatan kamera terasa tetap
            w = math.exp(lerp(math.log(a[1]), math.log(b[1]), u))
            return w, lerp(a[2], b[2], u), lerp(a[3], b[3], u)
    return keys[-1][1:]

def render_frame(im, w, cx, cy):
    iw, ih = im.size
    cw = iw*w
    ch = cw*H/W
    if ch > ih:
        ch = ih; cw = ch*W/H
    x0 = min(max(cx*iw-cw/2, 0), iw-cw)
    y0 = min(max(cy*ih-ch/2, 0), ih-ch)
    return im.crop((int(x0), int(y0), int(x0+cw), int(y0+ch))).resize((W, H), Image.LANCZOS)

def main():
    region = buat_region_baru()
    dunia = Image.open(os.path.join(BASE, "peta/peta-dunia-1204-plain-v4.png")).convert("RGB")
    seine = Image.open(os.path.join(BASE, "ikon-peta-ukiran/lembar-seine-v25-opus0250.png")).convert("RGB")
    gaillard = Image.open(os.path.join(BASE, "ikon-peta-ukiran/frame-pertempuran-gaillard-v16-v106-kontak.png")).convert("RGB")
    # upscale sumber 1280 agar crop zoom tidak pecah
    region2 = region.resize((2560, 1440), Image.LANCZOS)
    seine2 = seine.resize((2560, 1440), Image.LANCZOS)
    gaillard2 = gaillard.resize((2560, 1440), Image.LANCZOS)

    segs = [
        (0.0, 4.6, dunia, [(0, 1.0, .5, .5), (1.2, 1.0, .5, .5), (4.6, 0.12, .505, .275)]),
        (3.8, 8.2, region2, [(3.8, 0.96, .5, .5), (5.6, 0.92, .49, .52), (8.2, 0.44, .475, .57)]),
        (7.4, 11.6, seine2, [(7.4, 0.96, .5, .5), (9.4, 0.92, .52, .51), (11.6, 0.47, .545, .51)]),
        (10.8, 16.0, gaillard2, [(10.8, 0.96, .5, .5), (12.6, 0.92, .49, .58), (14.6, 0.60, .475, .68), (16.0, 0.60, .475, .68)]),
    ]
    clip = os.path.join(OUT, "tes-transisi-4zoom-20261214.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                           "-movflags", "+faststart", clip],
                          stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    n = int(DUR*FPS)
    for i in range(n):
        t = i/FPS
        active = [(s, e, im, k) for s, e, im, k in segs if s <= t <= e]
        frame = None
        for s, e, im, k in active:
            w, cx, cy = seg_state(k, t)
            f = render_frame(im, w, cx, cy)
            if frame is None:
                frame = f
            else:
                alpha = smooth((t-s)/0.8)  # crossfade 0,8 dtk sambil kamera jalan
                frame = Image.blend(frame, f, alpha)
        ff.stdin.write(frame.tobytes())
    ff.stdin.close(); ff.wait()

    # lembar frame tiap 1 detik dari klip jadi
    times = [0, 2, 4, 4.4, 6, 7.8, 9, 11.2, 13, 15.5]
    thumbs = []
    for tt in times:
        tmp = f"/tmp/transisi-{tt}.png"
        subprocess.run(["ffmpeg", "-y", "-ss", str(tt), "-i", clip, "-frames:v", "1", tmp],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        thumbs.append(Image.open(tmp).convert("RGB").resize((480, 270)))
    sheet = Image.new("RGB", (480*2, 270*5), (30, 26, 20))
    d = ImageDraw.Draw(sheet)
    for i, (tt, th) in enumerate(zip(times, thumbs)):
        x, y = (i % 2)*480, (i//2)*270
        sheet.paste(th, (x, y))
        d.rectangle([x+6, y+6, x+76, y+32], fill=(0, 0, 0))
        d.text((x+12, y+10), f"{tt:.1f}s", font=font(18, True), fill=(255, 240, 200))
    sp = os.path.join(OUT, "lembar-frame-tes-transisi-4zoom-20261214.jpg")
    sheet.save(sp, quality=88)
    print(clip); print(sp)

if __name__ == "__main__":
    main()
