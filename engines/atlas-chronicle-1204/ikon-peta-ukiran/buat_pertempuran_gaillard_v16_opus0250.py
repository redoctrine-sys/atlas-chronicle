#!/usr/bin/env python3
"""Pertempuran Gaillard v16 — perbaikan review Opus 02:50 §2 butir 1-4,6 + §5.

- Garnisun Roger de Lacy DI DALAM kastel: 2 blok diam di dalam cincin,
  perisai+nama Roger menempel cincin timur; hanya blok Prancis bergerak.
  (v15: 24 blok merah berbaris di barat Seine seolah bala bantuan.)
- Sungai Seine = centerline Natural Earth 10m + telusur lembah DEM
  (sungai_seine_ne_dem.py; gate 68,1%->0,0% panjang >15 m di atas dasar
  lembah). Kastel (1.403E 49.238N), jembatan + benteng pulau diletakkan
  ulang terhadap alur baru.
- Tanggal sesuai VO: V078 "Late summer 1203" tanpa X (kepungan mulai);
  X baru masuk V106 "Mar 1204". Satu tanggal per frame.
- Info perang dibersihkan: rawa DEM-only dicabut, pohon Lyons dicabut,
  label kastel/Andelys/jembatan menempel tanpa garis penunjuk, label
  NORMANDY satu (yang bawah dekat Evreux dicabut), jalan+jembatan tetap,
  kompas dicabut (§5), legenda maks 3 entri dan hanya kemunculan pertama
  (V078; V106 tanpa legenda). Hierarki kastel > pasukan > sungai >
  jalan > label wilayah.
- Zona aman: legenda/skala/label penting y 24-607 (band subtitle bebas).
"""
import json, math, os, subprocess
import numpy as np
from PIL import Image, ImageDraw

IKON = "../ikon-peta-ukiran"
_src = open(os.path.join(IKON, "buat_panah_paris_gaillard.py")).read().splitlines(True)
exec("".join(_src[:517]))          # helper + palet
exec("".join(_src[646:679]))       # W,H,xy2,elev,dem,shade,slope,elev_n,arr
_lo = np.array([186,192,154], float); _mid = np.array([232,220,188], float)
_hi = np.array([168,138,98], float)
_t = np.clip(elev_n, 0, 1)[..., None]
arr = np.where(_t < 0.5, _lo*(1-_t*2)+_mid*(_t*2),
               _mid*(1-(_t-0.5)*2)+_hi*((_t-0.5)*2)).astype(np.float32)
factor = np.clip(1+0.95*(shade/math.sin(math.radians(45))-1), 0.55, 1.32)
arr = arr*factor[:, :, None]
ink_slope = (np.clip((slope-.03)/.20, 0, 1)**.8*.42).astype(np.float32)
arr = arr*(1-ink_slope[:, :, None]) + np.array([110,84,54], float)*ink_slope[:, :, None]
_band = np.floor(np.clip(dem, 0, None)/30.0)
_edge = np.zeros_like(_band, bool)
_edge[:, 1:] |= _band[:, 1:] != _band[:, :-1]
_edge[1:, :] |= _band[1:, :] != _band[:-1, :]
_edge = ndimage.binary_dilation(_edge, iterations=1)
_c = np.where(_edge, 0.30, 0.0).astype(np.float32)
arr = arr*(1-_c[:, :, None]) + np.array([122,96,62], float)*_c[:, :, None]
arr = paper_grade(arr, seed=1205)
img2 = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA").resize((1280, 720), Image.LANCZOS)

def XY(lon, lat):
    x, y = xy2(lon, lat); return x/2, y/2

RIVER = json.load(open(os.path.join(IKON, "seine-river-gaillard.json")))["polilini_px"]
gx, gy = XY(1.403, 49.238)          # kastel (koordinat produksi)
gx += 17                            # simbol digeser timur tepi sungai
ax, ay = XY(1.402, 49.247)          # Les Andelys

BORDER_LINE = [(1.66,49.442),(1.63,49.38),(1.58,49.32),(1.50,49.26),
               (1.48,49.20),(1.50,49.13),(1.55,49.07),(1.66,49.034)]
def dashed(d, pts, col=(146,44,44), w=3, dash=13, gap=9):
    sp = smooth(pts, 10); acc = 0.0
    for a, b in zip(sp, sp[1:]):
        seg = math.hypot(b[0]-a[0], b[1]-a[1]); t0 = 0.0
        while t0 < seg:
            phase = (acc+t0) % (dash+gap)
            step = min(seg-t0, (dash-phase) if phase < dash else (dash+gap-phase))
            if phase < dash:
                p1 = (a[0]+(b[0]-a[0])*t0/seg, a[1]+(b[1]-a[1])*t0/seg)
                p2 = (a[0]+(b[0]-a[0])*(t0+step)/seg, a[1]+(b[1]-a[1])*(t0+step)/seg)
                d.line([p1, p2], fill=HALO+(190,), width=w+3)
                d.line([p1, p2], fill=col+(235,), width=w)
            t0 += step
        acc += seg

def troop_squares(d, cx, cy, color, cols=4, rows=3, sq=13, gap=4, line_w=4):
    w = cols*sq+(cols-1)*gap; h = rows*sq+(rows-1)*gap
    x0, y0 = cx-w/2, cy-h/2
    for i in range(cols):
        for j in range(rows):
            bx, by = x0+i*(sq+gap), y0+j*(sq+gap)
            d.rectangle([bx, by, bx+sq, by+sq], fill=color+(255,),
                        outline=INK+(255,), width=1)
    fx = x0-4 if color == BLUE else x0+w+4
    d.line([(fx, y0), (fx, y0+h)], fill=HALO+(255,), width=line_w)

def road_line(d, pts, w=5):
    sp = smooth(pts, 12) if len(pts) < 40 else pts
    d.line(sp, fill=HALO+(220,), width=w+3, joint="curve")
    d.line(sp, fill=(150,116,78,255), width=w, joint="curve")
    d.line(sp, fill=(196,164,112,255), width=2, joint="curve")
    return sp

def bridge_glyph(d, x0, x1, y):
    d.rectangle([x0, y-6, x1, y+6], fill=(168,132,88,255),
                outline=INK+(255,), width=2)
    n = max(3, int((x1-x0)//9))
    for i in range(1, n):
        x = x0+(x1-x0)*i/n
        d.line([(x, y-6), (x, y+6)], fill=INK+(220,), width=2)

def legend3(d, x, y):
    """Legenda kemunculan pertama: maks 3 entri (§5)."""
    entries = [("block", "1 block = 1 company"), ("road", "Road"),
               ("bridge", "Bridge")]
    rh, w = 30, 232
    h = rh*len(entries)+44
    d.rectangle([x, y, x+w, y+h], fill=PAPER+(246,), outline=INK+(255,), width=2)
    d.rectangle([x+4, y+4, x+w-4, y+h-4], outline=BORDER+(255,), width=1)
    text_halo(d, (x+w/2, y+20), "Legend", font(21), sw=2)
    d.line([(x+14, y+34), (x+w-14, y+34)], fill=BORDER+(255,), width=1)
    for i, (kind, name) in enumerate(entries):
        cy = y+44+rh*i+rh/2
        if kind == "block":
            for j in range(3):
                bx = x+14+j*15
                d.rectangle([bx, cy-6, bx+12, cy+6], fill=BLUE+(255,),
                            outline=INK+(255,), width=1)
        elif kind == "road":
            road_line(d, [(x+14, cy+4), (x+30, cy-3), (x+46, cy+3)])
        else:
            bridge_glyph(d, x+14, x+46, cy)
        d.text((x+58, cy), name, font=font(17, "sans-medium"),
               fill=INK+(255,), anchor="lm", stroke_width=2,
               stroke_fill=HALO+(255,))
    return (x, y, x+w, y+h)

# ---- perisai leader opsi C datar + pelat nama (dari v15) ----
def _bez(p0, p1, p2, p3, n=36):
    t = np.linspace(0, 1, n)[:, None]
    p = ((1-t)**3*np.array(p0) + 3*(1-t)**2*t*np.array(p1)
         + 3*(1-t)*t**2*np.array(p2) + t**3*np.array(p3))
    return [tuple(v) for v in p]

def _shield_path(cx, top, w, h):
    hw = w/2
    pts = _bez((cx-hw, top+0.10*h), (cx-hw*0.55, top-0.02*h),
               (cx+hw*0.55, top-0.02*h), (cx+hw, top+0.10*h))
    pts += _bez((cx+hw, top+0.10*h), (cx+hw*1.02, top+0.48*h),
                (cx+hw*0.62, top+0.82*h), (cx, top+h))
    pts += _bez((cx, top+h), (cx-hw*0.62, top+0.82*h),
                (cx-hw*1.02, top+0.48*h), (cx-hw, top+0.10*h))
    return pts

def leader_sprite(name, color, emblem, plate_side=1):
    SS = 3
    f = font(18*SS, "sans-bold")
    probe = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    tw = probe.textlength(name, font=f)
    pw, ph = int(tw+22*SS), 30*SS
    w, h = 42*SS, 54*SS
    W = w+pw-4*SS+4*SS; H = h+4*SS
    spr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(spr, "RGBA")
    cx = (2*SS+w/2) if plate_side > 0 else (W-2*SS-w/2)
    top = 2*SS
    pts = _shield_path(cx, top, w, h)
    d.polygon(pts, fill=color+(255,))
    mask = Image.new("L", spr.size, 0)
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    hatch = Image.new("RGBA", spr.size, (0, 0, 0, 0))
    hd = ImageDraw.Draw(hatch)
    for i in range(-4, 12):
        x = cx-w/2+i*6*SS
        hd.line([x, top+h*0.55, x-12*SS, top+h], fill=INK+(42,), width=SS)
    hatch.putalpha(Image.fromarray(
        np.minimum(np.array(hatch.split()[3]), np.array(mask))))
    spr.alpha_composite(hatch)
    d = ImageDraw.Draw(spr, "RGBA")
    d.line(pts+[pts[0]], fill=INK+(255,), width=2*SS, joint="curve")
    inner = _shield_path(cx, top+5*SS, w-10*SS, h-11*SS)
    d.line(inner+[inner[0]], fill=HALO+(220,), width=SS, joint="curve")
    fx, fy, s = cx, top+h*0.44, SS
    if emblem == "lili":
        for dx, dy, rx, ry in [(0,-8,4.5,8),(-8,0,4,6.5),(8,0,4,6.5)]:
            d.ellipse([fx+(dx-rx)*s, fy+(dy-ry)*s, fx+(dx+rx)*s, fy+(dy+ry)*s],
                      fill=GOLD+(255,), outline=INK+(255,), width=max(1, SS//2))
        d.rectangle([fx-10*s, fy+7*s, fx+10*s, fy+10.5*s],
                    fill=GOLD+(255,), outline=INK+(255,), width=max(1, SS//2))
        d.polygon([(fx-4.5*s, fy+10.5*s), (fx+4.5*s, fy+10.5*s), (fx, fy+17*s)],
                  fill=GOLD+(255,), outline=INK+(255,))
    else:
        for dy in (-12, 0, 12):
            d.ellipse([fx-13*s, fy+(dy-3.6)*s, fx+6*s, fy+(dy+3.6)*s],
                      fill=GOLD+(255,), outline=INK+(255,), width=max(1, SS//2))
            d.ellipse([fx+5*s, fy+(dy-4.6)*s, fx+14*s, fy+(dy+2.6)*s],
                      fill=GOLD+(255,), outline=INK+(255,), width=max(1, SS//2))
            d.line(_bez((fx-13*s, fy+dy*s), (fx-17*s, fy+(dy-6)*s),
                        (fx-15*s, fy+(dy-9)*s), (fx-11*s, fy+(dy-8)*s), 14),
                   fill=GOLD+(255,), width=int(2.2*s))
    px = cx+w/2-4*SS if plate_side > 0 else cx-w/2+4*SS-pw
    py = top+7*SS
    d.rounded_rectangle([px, py, px+pw, py+ph], 5*SS,
                        fill=HALO+(255,), outline=INK+(255,), width=2*SS)
    d.text((px+pw/2, py+ph/2), name, font=f, fill=INK+(255,), anchor="mm")
    spr = spr.resize((W//SS, H//SS), Image.LANCZOS)
    return spr, (cx/SS, (top+h/2)/SS)

PHILIP_SPR, PHILIP_ANCHOR = leader_sprite("Philip", BLUE, "lili", plate_side=1)
ROGER_SPR, ROGER_ANCHOR = leader_sprite("Roger de Lacy", WINE, "macan", plate_side=1)

def paste_leader(img, spr, anchor, cx, cy):
    img.alpha_composite(spr, (int(cx-anchor[0]), int(cy-anchor[1])))

def river_draw(d, w=12):
    for pts in RIVER:
        p = [tuple(q) for q in pts]
        d.line(p, fill=INK+(170,), width=w+5, joint="curve")
        d.line(p, fill=WATER+(255,), width=w, joint="curve")
        d.line(p, fill=(168,190,196,200), width=max(2, w//3), joint="curve")

def road_rouen_pts():
    """Jalan tepi barat Seine ke Rouen: offset polilini sungai ke sisi
    barat/utara sesudah Andelys, bukan garis lurus memotong meander."""
    pts = [tuple(p) for p in RIVER[0]]
    i0 = min(range(len(pts)), key=lambda i: math.hypot(pts[i][0]-ax, pts[i][1]-ay))
    out = []
    for i in range(i0, len(pts), 3):
        a = pts[max(0, i-3)]; b = pts[min(len(pts)-1, i+3)]
        dx, dy = b[0]-a[0], b[1]-a[1]
        L = math.hypot(dx, dy) or 1
        # normal sisi kiri arah hilir (barat/utara bank)
        nx, ny = dy/L, -dx/L
        out.append((pts[i][0]+nx*17, pts[i][1]+ny*17))
    return out

def date_cartouche26(d, date_text):
    """Plakat tanggal sama seperti helper, digeser ke y>=26 (zona aman)."""
    x1, y0 = 1258, 26
    f = font(40)
    fw = max(d.textlength(date_text, font=f),
             d.textlength("England–France", font=font(17, "sans-bold"))) + 36
    x0, y1 = x1-fw, y0+92
    d.rectangle([x0, y0, x1, y1], fill=PAPER+(242,), outline=INK+(255,), width=2)
    d.rectangle([x0+4, y0+4, x1-4, y1-4], outline=BORDER+(255,), width=1)
    text_halo(d, (x1-18, y0+8), date_text, f, anchor="ra", sw=2)
    text_halo(d, (x1-18, y0+58), "England–France",
              font(17, "sans-bold"), anchor="ra", sw=2)
    d.rectangle([x0+14, y1-12, x1-14, y1-8], fill=BLUE+(255,))
    return (x0, y0, x1, y1)

BOXES = {}
_BASE_CACHE = {}
def base_frame(mode):
    if mode in _BASE_CACHE:
        return _BASE_CACHE[mode].copy()
    img = img2.copy()
    d = ImageDraw.Draw(img, "RGBA")
    dashed(d, [XY(a, b) for a, b in BORDER_LINE])
    # jalan di bawah sungai/pasukan (hierarki: sungai > jalan)
    road_line(d, [XY(a, b) for a, b in
                  [(1.90,49.045),(1.78,49.085),(1.68,49.105),(1.60,49.145),
                   (1.545,49.175),(1.50,49.20),(1.462,49.218)]])
    road_line(d, road_rouen_pts())
    river_draw(d, 12)
    text_halo(d, (318, 148), "Seine", font(24, "serif-italic"),
              fill=OCEAN_LBL, sw=3)
    text_halo(d, (1018, 518), "Road from Paris", font(19, "serif-italic"), sw=3)
    text_halo(d, (238, 96), "Road to Rouen", font(19, "serif-italic"), sw=3)
    # label wilayah: NORMANDY satu saja; alpha di bawah label peristiwa
    spaced(d, 282, 278, "NORMANDY", 26, 8, alpha=200)
    spaced(d, 1010, 180, "FRENCH VEXIN", 24, 6, alpha=185)
    spaced(d, 1105, 462, "ILE-DE-FRANCE", 20, 4, alpha=185)
    # perisai wilayah diperkecil (keputusan §10.2 belum diambil Skipper:
    # tidak dicabut, hanya diturunkan hierarkinya)
    shield(d, 150, 320, 44, 55, NORM_WINE, "macan")
    shield(d, 1150, 300, 44, 55, BLUE, "lili")
    # jembatan + benteng pulau terhadap alur baru (sungai x~608 di y350)
    bridge_glyph(d, 538, 612, 350)
    city_disc(d, 570, 350, RED_PIN, "kastel", scale=0.55)
    text_halo(d, (492, 382), "bridge + island fort",
              font(17, "serif-italic"), sw=3)
    # Les Andelys: titik + label menempel, tanpa garis penunjuk
    d.ellipse([ax-28, ay-19, ax-18, ay-9], fill=INK+(255,),
              outline=HALO+(255,), width=2)
    BOXES["andelys_label"] = ribbon_label(d, ax-128, ay-30, "Les Andelys", size=22)
    # kastel: cakram terbesar + cincin; label menempel NE tanpa garis
    city_disc(d, gx, gy, RED_PIN, "kastel", scale=1.25, ring=True)
    BOXES["castle_label"] = ribbon_label(d, gx+168, gy-118, "Château Gaillard", size=26)
    # garnisun DI DALAM cincin kastel: 2 blok diam (100-300 orang)
    for i, dx in enumerate((-21, -2)):
        bx, by = gx+dx, gy+23
        d.rectangle([bx, by, bx+16, by+16], fill=WINE+(255,),
                    outline=HALO+(255,), width=2)
    # Roger menempel cincin timur kastel
    paste_leader(img, ROGER_SPR, ROGER_ANCHOR, gx+68, gy+2)
    d = ImageDraw.Draw(img, "RGBA")
    date = "Late summer 1203" if mode == "v078" else "Mar 1204"
    BOXES["date"] = date_cartouche26(d, date)
    if mode == "v078":   # legenda hanya kemunculan pertama
        BOXES["legend"] = legend3(d, 26, 462)
    BOXES["scale"] = (1030, 541, 1030+160+44, 595)
    scale_bar(d, 1040, 575, 10/80*1280, 10)
    frame_border(d, 1280, 720)
    _BASE_CACHE[mode] = img
    return img.copy()

# formasi Prancis: berangkat koridor tenggara, mengepung sisi darat
BLUE_FORMS = [((960, 545), (768, 438)),
              ((1045, 580), (845, 512)),
              ((905, 600), (838, 302))]
CONTACT = (gx+72, gy+48)

def ease(t):
    return t*t*(3-2*t)

def draw_battle_x(d, cx, cy, scale, pulse=0.0):
    if pulse > 0:
        r = 26+30*pulse
        d.ellipse([cx-r, cy-r, cx+r, cy+r],
                  outline=LEG_BATTLE+(int(200*(1-pulse)),), width=4)
    s = 17*scale
    for sg in (-1, 1):
        d.line([cx-s, cy-s*sg, cx+s, cy+s*sg],
               fill=LEG_BATTLE+(255,), width=int(8*scale))

def render(t, mode):
    img = base_frame(mode)
    d = ImageDraw.Draw(img, "RGBA")
    if mode == "v078":
        p = ease(min(max((t-0.6)/4.0, 0.0), 1.0))
    else:  # v106: sudah mengepung, maju sedikit, X masuk t>=3.0
        p = 1.0
    lead = None
    for i, ((x0, y0), (x1, y1)) in enumerate(BLUE_FORMS):
        if mode == "v106":
            adv = ease(min(max((t-0.6)/2.4, 0.0), 1.0))
            x1, y1 = x1+(gx-x1)*0.05*adv, y1+(gy-y1)*0.05*adv
            cx, cy = x1, y1
        else:
            cx, cy = x0+(x1-x0)*p, y0+(y1-y0)*p
        if i == 0:
            lead = (cx, cy)
        troop_squares(d, cx, cy, BLUE)
    paste_leader(img, PHILIP_SPR, PHILIP_ANCHOR, lead[0]+118, lead[1]-6)
    d = ImageDraw.Draw(img, "RGBA")
    if mode == "v106" and t >= 3.0:
        pop = min((t-3.0)/0.25, 1.0)
        pulse = ((t-3.0) % 1.2)/1.2 if t > 3.25 else 0.0
        draw_battle_x(d, CONTACT[0], CONTACT[1], 0.4+0.6*ease(pop), pulse)
    return PAL.lembutkan_ke_wash_v4(img)  # grading akhir ke wash v4

if __name__ == "__main__":
    keys = [(0.0, "v078", "frame-pertempuran-gaillard-v16-v078-awal.png"),
            (5.0, "v078", "frame-pertempuran-gaillard-v16-v078-kepungan.png"),
            (5.0, "v106", "frame-pertempuran-gaillard-v16-v106-kontak.png")]
    for t, mode, name in keys:
        render(t, mode).save(os.path.join(IKON, name))
        print(name, mode, t)
    render(5.0, "v078").save(os.path.join(
        IKON, "frame-pertempuran-gaillard-v16-v078-kepungan.jpg"), quality=92)
    render(5.0, "v106").save(os.path.join(
        IKON, "frame-pertempuran-gaillard-v16-v106-kontak.jpg"), quality=92)
    sheet = Image.new("RGB", (1280, 720*3//2+3*34), (244, 236, 216))
    sd = ImageDraw.Draw(sheet)
    caps = ["V078 AWAL — LATE SUMMER 1203, TANPA X, GARNISUN DI DALAM KASTEL",
            "V078 KEPUNGAN — PRANCIS MENGEPUNG, BELUM ADA X",
            "V106 MAR 1204 — X MASUK SAAT KONTAK/JATUH, TANPA LEGENDA ULANG"]
    for i, (t, mode, _) in enumerate(keys):
        y = i*(720//2+34)
        sd.text((12, y+6), caps[i], font=font(20, "sans-bold"), fill=INK)
        sheet.paste(render(t, mode).resize((1280, 360), Image.LANCZOS), (0, y+34))
    sheet.save(os.path.join(IKON, "kontak-pertempuran-gaillard-v16-opus0250.jpg"),
               quality=92)
    print("kontak-pertempuran-gaillard-v16-opus0250.jpg")
    for mode in ("v078", "v106"):
        out = os.path.join(IKON, f"klip-pertempuran-gaillard-v16-{mode}.mp4")
        ff = subprocess.Popen(
            ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
             "-s", "1280x720", "-r", "30", "-i", "-",
             "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
             "-movflags", "+faststart", out],
            stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL)
        for i in range(180):
            ff.stdin.write(np.asarray(render(i/30, mode)).tobytes())
        ff.stdin.close(); ff.wait()
        print(out, "rc", ff.returncode, os.path.getsize(out))
    # gate tabrakan + zona aman (kotak elemen penting)
    _BASE_CACHE.clear()
    render(5.0, "v078")  # isi BOXES mode v078
    boxes = dict(BOXES)
    boxes["castle_disc"] = (gx-45, gy-45, gx+45, gy+45)
    boxes["roger_sprite"] = (gx+68-21, gy+2-27, gx+68+150, gy+2+27)
    for i, (_, (x1, y1)) in enumerate(BLUE_FORMS):
        boxes[f"blue_form{i}"] = (x1-38, y1-30, x1+38, y1+30)
    boxes["philip_sprite"] = (768+118-21, 438-6-27, 768+118+95, 438-6+27)
    names = list(boxes)
    collisions = []
    for i in range(len(names)):
        for j in range(i+1, len(names)):
            a, b = boxes[names[i]], boxes[names[j]]
            ox = min(a[2], b[2])-max(a[0], b[0])
            oy = min(a[3], b[3])-max(a[1], b[1])
            if ox > 0 and oy > 0:
                collisions.append({"a": names[i], "b": names[j],
                                   "tumpang_px": [round(ox), round(oy)]})
    gate = {"frame": "gaillard v16", "kotak": {k: [round(v) for v in b]
                                               for k, b in boxes.items()},
            "tabrakan": collisions,
            "zona_aman_y24_607": all(24 <= b[1] and b[3] <= 607
                                     for b in boxes.values()),
            "blok_garnisun_di_dalam_kastel": 2,
            "blok_prancis": 36, "blok_merah_bergerak": 0,
            "x_v078": False, "x_v106": True,
            "tanggal_v078": "Late summer 1203", "tanggal_v106": "Mar 1204",
            "legenda_entri_v078": 3, "legenda_v106": 0}
    json.dump(gate, open(os.path.join(IKON, "gate-gaillard-v16.json"), "w"),
              indent=1, ensure_ascii=False)
    print(json.dumps(gate, indent=1, ensure_ascii=False))
