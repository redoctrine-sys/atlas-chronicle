#!/usr/bin/env python3
"""Frame+klip pertempuran Gaillard v11 — zoom perang TANPA panah.

Keputusan Skipper 2026-12-14 02:03 zoom perang tanpa panah, objek
bergerak, logo tempur saat bertemu. Koreksi 02:07: logo X TANPA border
putih/halo, dan simbol pasukan akhir kontak menempel dekat titik X
(sebelumnya formasi terdekat berhenti ~74 px dari pusat X).

- Skala pertempuran (±80 km): TIDAK ada panah/garis arah. Blok pasukan
  kotak-kotak kecil (volume, 1 blok = 1 kompi relatif) bergerak langsung
  menyusuri peta menuju titik kontak di tenggara cincin Gaillard.
- Saat blok pihak bertemu/menyentuh sasaran: logo tempur X merah muncul
  (pop + denyut cincin) di titik kontak, bukan sebelumnya.
- Regional/jarak jauh TIDAK diubah: tetap panah berwarna smooth ukuran
  Dandolo (L33(3)) — aturan ini hanya zoom perang.

Base peta sama persis frame v9 (hillshade DEM, wash palet tunggal,
simbol cakram geometrik, perisai wilayah, legenda/sakala/tanggal),
diambil dari buat_panah_paris_gaillard.py tanpa menggambar panahnya.
"""
import os, math, subprocess
import numpy as np
from PIL import Image, ImageDraw

IKON = "../ikon-peta-ukiran"
_src = open(os.path.join(IKON, "buat_panah_paris_gaillard.py")).read().splitlines(True)
# helper + palet (baris 1..517), lalu base pertempuran s.d. img2+XY (647..709)
exec("".join(_src[:517]))
exec("".join(_src[646:709]))

gx, gy = XY(1.417, 49.238)
ax, ay = XY(1.402, 49.247)
seine2 = [(1.66,49.03),(1.52,49.07),(1.47,49.13),(1.43,49.20),(1.40,49.25),
          (1.33,49.28),(1.20,49.30),(1.10,49.37),(1.04,49.44)]

# ---- lapisan statis (tanpa panah, tanpa blok, tanpa X) ----
base = img2.copy()
d = ImageDraw.Draw(base, "RGBA")
river(d, [XY(a, b) for a, b in seine2], 14)
text_halo(d, (238, 142), "Seine", font(24, "serif-italic"), fill=OCEAN_LBL, sw=3)
compass(d, 86, 92, 32)
shield(d, 150, 300, 54, 68, NORM_WINE, "macan")
shield(d, 1136, 300, 54, 68, BLUE, "lili")
spaced(d, 398, 632, "NORMANDY", 27, 8)
spaced(d, 282, 218, "NORMANDY", 22, 7, alpha=165)
spaced(d, 1010, 180, "FRENCH VEXIN", 24, 6, alpha=190)
spaced(d, 1105, 500, "ILE-DE-FRANCE", 20, 4, alpha=190)  # digeser agar tak tertutup blok berangkat
city_disc(d, gx, gy, RED_PIN, "kastel", scale=1.25, ring=True)
shield(d, gx, gy-92, 40, 50, NORM_WINE, "macan")
ribbon_label(d, gx+205, gy-92, "Château Gaillard", size=26)
d.line([(gx+42, gy-66), (gx+88, gy-88)], fill=INK + (220,), width=2)
d.ellipse([ax-5, ay-5, ax+5, ay+5], fill=INK + (255,), outline=HALO + (255,), width=2)
ribbon_label(d, ax-132, ay-78, "Les Andelys", size=22)
d.line([(ax-58, ay-64), (ax-8, ay-18)], fill=INK + (200,), width=2)
date_cartouche(d, 1280, "Mar 1204", "England–France", BLUE)
legend_paper(d, 26, 720-26-176)
scale_bar(d, 1040, 672, 10/80*1280, 10)
frame_border(d, 1280, 720)

# ---- formasi: (mulai, akhir, sudut hadap, warna, emblem) ----
# akhir kontak: tepi depan formasi biru terdekat ~18 px dari pusat X
# (pusat formasi 50 px dari X, kedalaman formasi 64 px -> depan 32 px)
BLUE_FORMS = [((gx+272, gy+192), (gx+104, gy+94)),
              ((gx+332, gy+238), (gx+190, gy+140)),
              ((gx+215, gy+258), (gx+120, gy+175))]
RED_FORMS = [((gx-335, gy-12), (gx-150, gy+2)),
             ((gx-288, gy+152), (gx-140, gy+104))]
CONTACT = (gx+64, gy+60)   # titik temu di tepi tenggara cincin kastel

def ease(t):
    return t*t*(3-2*t)  # smoothstep

def draw_battle_x(d, cx, cy, scale, pulse=0.0):
    """Logo tempur X merah TANPA border putih/halo (Skipper 02:07)."""
    if pulse > 0:
        r = 26 + 30*pulse
        a = int(200*(1-pulse))
        d.ellipse([cx-r, cy-r, cx+r, cy+r], outline=LEG_BATTLE + (a,), width=4)
    s = 17*scale
    for sg in (-1, 1):
        d.line([cx-s, cy-s*sg, cx+s, cy+s*sg], fill=LEG_BATTLE + (255,), width=int(8*scale))

def render(t):
    """t detik 0..6. Gerak 0,6-4,2 dtk; kontak+X mulai 4,2 dtk."""
    img = base.copy()
    d = ImageDraw.Draw(img, "RGBA")
    p = ease(min(max((t-0.6)/3.6, 0.0), 1.0))
    for (x0, y0), (x1, y1) in BLUE_FORMS:
        troop_squares(d, x0+(x1-x0)*p, y0+(y1-y0)*p, -140, BLUE, "lili",
                      cols=4, rows=3, sq=13, gap=4)
    for (x0, y0), (x1, y1) in RED_FORMS:
        troop_squares(d, x0+(x1-x0)*p, y0+(y1-y0)*p, 8, WINE, "macan",
                      cols=4, rows=3, sq=13, gap=4)
    if t >= 4.2:
        pop = min((t-4.2)/0.25, 1.0)
        scale = 0.4 + 0.6*ease(pop)
        pulse = ((t-4.2) % 1.2)/1.2 if t > 4.45 else 0.0
        draw_battle_x(d, CONTACT[0], CONTACT[1], scale, pulse)
    return img.convert("RGB")

# frame kunci + frame final v11 (sesudah kontak, X tampil penuh)
keys = [(0.0, "frame-pertempuran-gaillard-v11-awal.png"),
        (2.4, "frame-pertempuran-gaillard-v11-bergerak.png"),
        (5.0, "frame-pertempuran-gaillard-v11-kontak.png")]
for t, name in keys:
    render(t).save(os.path.join(IKON, name))
    print(name, "t=", t)
render(5.0).save(os.path.join(IKON, "frame-pertempuran-gaillard-v11-tanpa-panah.jpg"), quality=92)
print("frame-pertempuran-gaillard-v11-tanpa-panah.jpg")

# lembar kontak 3 tahap
sheet = Image.new("RGB", (1280, 720*3//2 + 3*34), (244, 236, 216))
sd = ImageDraw.Draw(sheet)
caps = ["1 — BLOK BERANGKAT (tanpa panah)", "2 — OBJEK BLOK BERGERAK LANGSUNG",
        "3 — BERTEMU: LOGO TEMPUR X MUNCUL DI TITIK KONTAK"]
for i, (t, _) in enumerate(keys):
    fr = render(t).resize((1280, 720//2), Image.LANCZOS)
    y = i*(720//2 + 34)
    sd.text((12, y+6), caps[i], font=font(21, "sans-bold"), fill=INK)
    sheet.paste(fr, (0, y+34))
sheet.save(os.path.join(IKON, "kontak-pertempuran-gaillard-v11-tanpa-panah.jpg"), quality=92)
print("kontak-pertempuran-gaillard-v11-tanpa-panah.jpg", sheet.size)

# klip senyap 6 dtk 30 fps
out = os.path.join(IKON, "klip-pertempuran-gaillard-v11-tanpa-panah.mp4")
ff = subprocess.Popen(["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                       "-s", "1280x720", "-r", "30", "-i", "-",
                       "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                       "-movflags", "+faststart", out],
                      stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                      stderr=subprocess.DEVNULL)
for i in range(180):
    ff.stdin.write(np.asarray(render(i/30)).tobytes())
ff.stdin.close(); ff.wait()
print("klip-pertempuran-gaillard-v11-tanpa-panah.mp4 rc", ff.returncode,
      os.path.getsize(out), "bytes")
