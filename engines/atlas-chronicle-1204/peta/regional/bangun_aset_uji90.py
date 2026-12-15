#!/usr/bin/env python3
"""Aset + frame kunci uji 90 detik sesudah enam perbaikan Opus tahap 1
(2026-12-13). BUKAN render MP4, tanpa VO.

Perbaikan yang dibuktikan di sini:
1. Urutan Normandia Gaillard (6 Mar 1204) -> Falaise/Caen (Mei 1204)
   -> Rouen (24 Jun 1204); sumber di rencana-uji90.md.
2. Waktu rambatan sinkron VO: Gaillard V106, Falaise/Caen senyap
   sebelum V107, Rouen V107, biru penuh V108.
3. Regang tegak isotropik tiap region (di render_peta_regional_uji90).
4. Kanvas R1 2.100 km; frame 1.500x730 km; kamera geser Normandia ke
   kanan saat panel 600x450 kiri tampil (V106).
5. Wash dipotong ke mask pihak + garis tinta tipis (bukan manik).
6. Panel s39 Gaillard di V106; armada 2.100 km = R3 utara untuk V042;
   E1/E1.2 dilewati di uji (tertulis di shot plan + rencana uji).

Frame kunci susunan asli: peta 1280x623 + pita subtitle 97px +
tahun kanan atas 44px. Urutan: Gaillard 1203 -> tirai Babak II ->
armada V042, plus empat langkah rambatan V106-V108.
"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_peta_regional_uji90 as R

BASE = os.path.dirname(os.path.abspath(__file__))
PROD = os.path.dirname(os.path.dirname(BASE))
OUT = os.path.join(PROD, "uji90-aset-20261213")
CROP = os.path.join(OUT, "peta-crop-1280x623")
os.makedirs(CROP, exist_ok=True)

INK = R.INK; HALO = R.HALO
SUB_BG = (38, 30, 22); CREAM = (246, 239, 222); GOLD = (212, 160, 60)
SEPIA = (110, 78, 48)

CITIES = {"London": (-0.128, 51.507), "Rouen": (1.099, 49.443),
          "Gaillard": (1.403, 49.238), "Paris": (2.352, 48.857),
          "Caen": (-0.370, 49.183), "Falaise": (-0.195, 48.893),
          "Cherbourg": (-1.617, 49.678)}

# ---------- komposit frame 1280x720 (peta 1280x623 + subtitle) ----------
def wrap(d, text, f, max_w):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= max_w:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines

def composite(map1280, tahun, family, strip_col, subtitle=None,
              panel_img=None, panel_caption=None, ring_xy=None):
    img = Image.new("RGB", (1280, 720), SUB_BG)
    img.paste(map1280, (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    # tahun kanan atas 44px rata kanan x1256 + family 16px + strip
    d.text((1256, 12), str(tahun), font=R.font(44), fill=INK + (255,),
           anchor="ra", stroke_width=2, stroke_fill=HALO + (235,))
    d.text((1256, 62), family, font=R.font(17, "sans-bold"),
           fill=INK + (255,), anchor="ra", stroke_width=2,
           stroke_fill=HALO + (235,))
    fw = d.textlength(family, font=R.font(17, "sans-bold"))
    d.rectangle([1256 - fw, 86, 1256, 90], fill=strip_col + (255,))
    if ring_xy:
        x, y = ring_xy
        d.ellipse([x - 20, y - 20, x + 20, y + 20],
                  outline=(20, 44, 110, 255), width=3)
        d.ellipse([x - 27, y - 27, x + 27, y + 27],
                  outline=HALO + (220,), width=2)
    if panel_img is not None:
        px, py, pw, ph = 24, 72, 600, 450
        shadow = Image.new("RGBA", (1280, 720), (0, 0, 0, 0))
        ImageDraw.Draw(shadow).rectangle(
            [px + 7, py + 9, px + pw + 7, py + ph + 9], fill=(30, 22, 14, 150))
        img.paste(Image.alpha_composite(img.convert("RGBA"),
                                        shadow.filter(ImageFilter.GaussianBlur(6))).convert("RGB"), (0, 0))
        d = ImageDraw.Draw(img, "RGBA")
        p = panel_img.resize((pw, ph), Image.LANCZOS)
        img.paste(p, (px, py))
        d.rectangle([px, py, px + pw - 1, py + ph - 1], outline=SEPIA + (255,), width=3)
        if panel_caption:
            d.rectangle([px, py + ph - 46, px + pw, py + ph], fill=(30, 22, 14, 205))
            d.text((px + 18, py + ph - 23), panel_caption, font=R.font(25),
                   fill=CREAM + (255,), anchor="lm")
    # pita subtitle 623..720
    d.rectangle([0, 623, 1280, 720], fill=SUB_BG + (255,))
    d.line([0, 623, 1280, 623], fill=SEPIA + (255,), width=2)
    if subtitle:
        f = R.font(27, "sans-bold")
        lines = wrap(d, subtitle, f, 1120)[:2]
        y0 = 671 - (len(lines) - 1) * 17
        for i, ln in enumerate(lines):
            d.text((640, y0 + i * 34), ln, font=f, fill=CREAM + (255,),
                   anchor="mm")
    return img

def crop_frame(canvas_img, fr, center_lonlat, frame_km):
    """Crop frame frame_km x (frame_km*623/1280) km dari kanvas -> 1280x623."""
    cx, cy = fr.p1(*center_lonlat)
    cw = frame_km / fr.width_km * R.W
    ch = cw * 623 / 1280
    box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    assert box[0] >= 0 and box[1] >= 0 and box[2] <= R.W and box[3] <= R.H, box
    crop = canvas_img.crop([round(v) for v in box]).resize((1280, 623), Image.LANCZOS)
    return crop, box

def frame_xy(fr, box, lon, lat):
    x, y = fr.p1(lon, lat)
    return ((x - box[0]) * 1280 / (box[2] - box[0]),
            (y - box[1]) * 623 / (box[3] - box[1]))

def largest(m):
    lab, n = ndimage.label(m)
    if n <= 1:
        return m
    sizes = ndimage.sum(m, lab, range(1, n + 1))
    return lab == (int(np.argmax(sizes)) + 1)

# ---------- R1 kanvas 2.100 km ----------
def build_r1_steps(cepat=False, fr=None, ringan=False):
    if fr is None:
        fr = R.Frame(-1.7, 49.9, 2100)      # kanvas 2.100 km (Opus #4)
    bbox = R.frame_bbox(fr)
    angevin04 = R.mask_of_polys(fr, R.CLIO[("Angevin Empire", 1204)], bbox)
    angevin06 = R.mask_of_polys(fr, R.CLIO[("Angevin Empire", 1206)], bbox)
    france04 = R.mask_of_polys(fr, R.CLIO[("Kingdom of France", 1204)], bbox)
    france06 = R.mask_of_polys(fr, R.CLIO[("Kingdom of France", 1206)], bbox)
    duchy66 = R.mask_of_polys(fr, R.CLIO[("Duchy of Normandy", 1066)], bbox)
    land = R.mask_of_rings(fr, R.LAND_RINGS, bbox)
    lon, lat = fr.lonlat_grid()
    diff = angevin04 & ~angevin06 & france06 & ~france04
    utara = diff & (lon >= -2.2) & (lon <= 1.95) & (lat >= 48.85)
    normandy = ((duchy66 & diff) | utara) & land
    normandy = ndimage.binary_fill_holes(largest(normandy)) & land
    # fragmen demesne Prancis lepas (utara Flanders, tenggara) dibuang:
    # mencurigakan kata Opus, tanpa sumber tampil; sisakan komponen utama
    france_main = largest(france04 & land)
    angevin_excl = angevin04 & ~normandy
    # --- GATE WARNA (L28): sub-wilayah agregat Angevin beda status ---
    # Brittany 1203-04 BUKAN milik langsung: Alix duchess, Guy of Thouars
    # regent 1203-06, diakui Philip; overlordship John sengketa sesudah
    # Arthur hilang 1203. Cliopatria tidak punya poligon Brittany 1204,
    # jadi mask skematis kadipaten (Couesnon-Fougeres-Vitre-
    # Chateaubriant-Ancenis-Nantes) ∩ agregat Angevin ∩ darat.
    brit_poly = [(-1.51, 48.64), (-1.20, 48.35), (-1.21, 48.12),
                 (-1.37, 47.72), (-1.18, 47.37), (-1.55, 47.12),
                 (-5.2, 47.4), (-5.2, 49.0), (-1.8, 48.9)]
    brit_im = Image.new("L", (R.W, R.H), 0)
    ImageDraw.Draw(brit_im).polygon(
        [fr.p1(a, b) for a, b in brit_poly], fill=255)
    brittany = (np.asarray(brit_im) > 0) & angevin04 & land & ~normandy
    # Poitou/Aquitaine utara (tepi bawah frame): gelar Eleanor s.d. Apr
    # 1204 lalu John, kontrol baron longgar + mulai meluncur -> opacity
    # sedang, bukan solid penuh. Selatan Loire, timur Brittany.
    poitou = angevin_excl & ~brittany & (lat < 47.35) & (lon > -1.2)
    angevin_direct = angevin_excl & ~brittany & ~poitou
    # GATE L28: tumpang tindih antar pihak wajib 0 px — serpihan border
    # Cliopatria Angevin/Prancis (162+124 px kanvas) dimenangkan demesne.
    angevin_direct = angevin_direct & ~france_main
    poitou = poitou & ~france_main
    # Channel Islands tetap John sesudah 1204: pulau darat NE10m di kotak
    # itu yang bukan mask Normandia/Brittany = milik langsung anggur,
    # tidak ikut biru dan tidak netral hijau.
    channel_islands = (land & (lon > -2.75) & (lon < -1.85) &
                       (lat > 49.0) & (lat < 49.75) & ~normandy & ~brittany)
    angevin_direct = angevin_direct | channel_islands

    # Muka rambatan RADIAL dari pin kota jatuh (review Opus tahap 2:
    # strip tegak Gaillard + pita merah antar-biru ditolak; kantong NE
    # Arques/Dieppe dulu biru langkah 1-2 lalu merah lagi langkah 3
    # karena ne_pocket dibuang — bug monoton). Kini tiap langkah =
    # gabungan cakram berpusat pin kota yang sudah jatuh, terpotong
    # mask Normandia, dan langkah berikutnya MENAMBAH cakram/radius
    # saja, jadi biru monoton membesar menurut konstruksi + dicek gate
    # di bawah (seluruh mask, bukan titik kota). Radius skematis:
    # Gaillard 27 km (Rouen 31 km tetap merah), Falaise 95 + Caen
    # 105 km (Rouen +-108 km dari Caen tetap merah), Rouen 65 km
    # (Dieppe/Arques ikut biru, sudut NE jauh menyusul langkah 4).
    RADII = [{}, {"Gaillard": 27.0},
             {"Gaillard": 27.0, "Falaise": 95.0, "Caen": 105.0},
             {"Gaillard": 27.0, "Falaise": 95.0, "Caen": 105.0,
              "Rouen": 65.0},
             {"Gaillard": 9999.0, "Falaise": 9999.0, "Caen": 9999.0,
              "Rouen": 9999.0}]
    def dist_km(city):
        lo0, la0 = CITIES[city]
        return np.hypot((lon - lo0) * 111.32 * math.cos(math.radians(la0)),
                        (lat - la0) * 110.57)
    dists = {c: dist_km(c) for c in ("Gaillard", "Falaise", "Caen", "Rouen")}
    def blue_of(radii):
        m = np.zeros_like(normandy)
        for c, r in radii.items():
            m |= dists[c] <= r
        return normandy & m
    steps = [("1203-merah", blue_of(RADII[0])),
             ("langkah1-gaillard-v106", blue_of(RADII[1])),
             ("langkah2-falaise-caen-senyap", blue_of(RADII[2])),
             ("langkah3-rouen-v107", blue_of(RADII[3])),
             ("langkah4-biru-penuh-v108", blue_of(RADII[4]))]
    # GATE L28 monoton antar-langkah (seluruh mask): tiap langkah
    # wajib memuat seluruh biru langkah sebelumnya; px hilang = 0.
    monoton = []
    for (n0, b0), (n1, b1) in zip(steps, steps[1:]):
        hilang = int((b0 & ~b1).sum())
        monoton.append({"dari": n0, "ke": n1, "biru_px_dari": int(b0.sum()),
                        "biru_px_ke": int(b1.sum()), "px_hilang": hilang})
        assert hilang == 0, (n0, n1, hilang)
    def inside(m, city):
        x, y = fr.p1(*CITIES[city]); return bool(m[int(y), int(x)])
    checks = {name: {c: inside(blue, c) for c in
                     ("Gaillard", "Falaise", "Caen", "Rouen")}
              for name, blue in steps}
    assert checks["langkah1-gaillard-v106"] == {
        "Gaillard": True, "Falaise": False, "Caen": False, "Rouen": False}
    assert checks["langkah2-falaise-caen-senyap"] == {
        "Gaillard": True, "Falaise": True, "Caen": True, "Rouen": False}
    assert all(checks["langkah3-rouen-v107"].values())
    assert all(checks["langkah4-biru-penuh-v108"].values())
    if not ringan:
        for name, blue in steps[1:]:
            Image.fromarray((blue * 255).astype(np.uint8)).save(
                os.path.join(OUT, f"mask-biru-{name}.png"))
        Image.fromarray((normandy * 255).astype(np.uint8)).save(
            os.path.join(BASE, "mask-normandia-r1-kanvas2100km.png"))

    def overlay(step_idx):
        def draw(d, fr_, land_, ov=None):
            blue = steps[step_idx][1]
            if ov is not None:
                # arsir Brittany (vasal/sengketa, L28): garis diagonal
                yy, xx = np.mgrid[0:R.H, 0:R.W]
                hatch = brittany & (((xx + yy) % 30) < 4)
                harr = np.zeros((R.H, R.W, 4), np.uint8)
                harr[hatch] = (90, 24, 34, 110)
                ov.alpha_composite(Image.fromarray(harr, "RGBA").resize(
                    (R.W * R.SS, R.H * R.SS), Image.LANCZOS))
                R.ink_contour(ov, normandy, width_px=5, alpha=210)
                if blue.any() and not blue.all():
                    R.ink_contour(ov, blue, width_px=4, alpha=165,
                                  clip=ndimage.binary_erosion(normandy, iterations=6))
            dekat = fr.width_km < 1500   # kanvas Seine-Normandia
            x, y = fr.p1(-1.9, 52.55)
            R.spaced_text(d, x * R.SS, y * R.SS, "ANGEVIN", R.font(84 * R.SS),
                          HALO + (255,), 30 * R.SS, stroke=(80, 14, 28, 235))
            x, y = fr.p1(2.75, 48.55) if dekat else fr.p1(2.9, 47.9)
            R.spaced_text(d, x * R.SS, y * R.SS, "FRANCE",
                          R.font((52 if dekat else 78) * R.SS),
                          HALO + (255,), (16 if dekat else 24) * R.SS,
                          stroke=(20, 44, 110, 235))
            x, y = fr.p1(-2.7, 48.22)
            R.spaced_text(d, x * R.SS, y * R.SS, "BRITTANY", R.font(46 * R.SS),
                          HALO + (255,), 12 * R.SS, stroke=(90, 24, 34, 235))
            x, y = fr.p1(-0.55, 47.42)
            R.spaced_text(d, x * R.SS, y * R.SS, "ANJOU", R.font(54 * R.SS),
                          HALO + (255,), 16 * R.SS, stroke=(80, 14, 28, 235))
            if True:   # NORMANDY di semua langkah; digeser selatan
                # (review tahap 2: pin Falaise menimpa huruf di 48.92)
                dekat = fr.width_km < 1500
                x, y = fr.p1(-0.55, 48.80) if dekat else fr.p1(-0.45, 48.68)
                R.spaced_text(d, x * R.SS, y * R.SS, "NORMANDY",
                              R.font((46 if dekat else 60) * R.SS),
                              HALO + (255,), (14 if dekat else 20) * R.SS,
                              stroke=(70, 20, 30, 235))
            if step_idx != 1:        # label laut tidak di frame panel
                R.sea_label(d, fr, -3.4, 50.2, "ENGLISH CHANNEL", px=46, spacing=20)
            # pin 4 kota di semua langkah; pin kota jatuh berubah
            # warna pihak Prancis biru (review tahap 2), belum jatuh
            # merah Angevin. Label hanya kota langkah itu, dekat pin
            # (label Caen lama jauh di Cotentin).
            jatuh = {0: set(), 1: {"Gaillard"},
                     2: {"Gaillard", "Falaise", "Caen"},
                     3: {"Gaillard", "Falaise", "Caen", "Rouen"},
                     4: {"Gaillard", "Falaise", "Caen", "Rouen"}}[step_idx]
            labels = {0: {}, 1: {},
                      2: {"Caen": ("lm", 42, -46), "Falaise": ("rm", -42, 14)},
                      3: {"Rouen": ("rm", -42, -46)}, 4: {}}[step_idx]
            for city in ("Gaillard", "Rouen", "Caen", "Falaise"):
                x, y = fr.p1(*CITIES[city])
                R.pin(d, x, y, col=R.FRANCE_BLUE if city in jatuh
                      else (150, 20, 40))
                if city in labels:
                    a, dx, dy = labels[city]
                    R.city_label(d, x, y, city, a, dx=dx, dy=dy)
        return draw

    canvases = [None] * len(steps)
    for i, (name, blue) in enumerate(steps):
        if ringan and i not in (0, 4):
            continue
        if cepat and i in (2, 3):
            continue  # dikomposit dari langkah 0/4 + mask biru di bawah
        washes = [(angevin_direct, R.ANGEVIN_WINE, R.EVENT_DENS),
                  (brittany, R.NORMANDY_WINE, 0.42),      # vasal: redup+arsir
                  (poitou, R.ANGEVIN_WINE, 0.60),         # gelar langsung, kontrol longgar
                  (normandy & ~blue, R.NORMANDY_WINE, R.EVENT_DENS)]
        if blue.any():
            washes.append((blue, R.FRANCE_BLUE, R.EVENT_DENS))
        washes.append((france_main, R.FRANCE_BLUE, R.EVENT_DENS))
        img, _ = R.render(fr, washes, seed=12041, draw_overlay=overlay(i))
        canvases[i] = img
        print("kanvas R1", name, "biru px", int(blue.sum()), flush=True)
    if cepat and not ringan:
        # langkah 2/3: piksel biru dari kanvas biru penuh, sisanya kanvas
        # merah; garis muka tinta + label kota digambar di overlay 2x.
        a0 = np.asarray(canvases[0]); a4 = np.asarray(canvases[4])
        for i in (2, 3):
            blue = steps[i][1]
            comp = np.where(blue[..., None], a4, a0).astype(np.uint8)
            img = Image.fromarray(comp).convert("RGBA")
            ov = Image.new("RGBA", (R.W * R.SS, R.H * R.SS), (0, 0, 0, 0))
            R.ink_contour(ov, blue, width_px=4, alpha=165,
                          clip=ndimage.binary_erosion(normandy, iterations=6))
            d = ImageDraw.Draw(ov)
            # pin tidak digambar ulang: komposit mask sudah membalik
            # pin merah kanvas 0 -> biru kanvas 4 saat cakram menutup
            # pin. Di sini hanya label kota langkah itu, dekat pin.
            labels = {2: {"Caen": ("lm", 42, -46), "Falaise": ("rm", -42, 14)},
                      3: {"Rouen": ("rm", -42, -46)}}[i]
            for city, (a, dx, dy) in labels.items():
                x, y = fr.p1(*CITIES[city])
                R.city_label(d, x, y, city, a, dx=dx, dy=dy)
            canvases[i] = Image.alpha_composite(
                img, ov.resize((R.W, R.H), Image.LANCZOS)).convert("RGB")
            print("kanvas R1 komposit", steps[i][0], flush=True)
    if not ringan:
        canvases[0].save(os.path.join(BASE, "r1-kanvas2100km-1203-merah.png"))
        canvases[4].save(os.path.join(BASE, "r1-kanvas2100km-1204-normandia-biru.png"))
    else:
        canvases[0].save(os.path.join(BASE, "seine-kanvas1100km-merah.png"))
        canvases[4].save(os.path.join(BASE, "seine-kanvas1100km-biru.png"))
        Image.fromarray((normandy * 255).astype(np.uint8)).save(
            os.path.join(BASE, "mask-normandia-seine.png"))
    # --- GATE WARNA L28: cek piksel ---
    samples = {  # titik sampel -> mask yang diklaim
        "Rennes-Brittany": ((-1.68, 48.11), brittany),
        "Angers-Anjou": ((-0.55, 47.47), angevin_direct),
        "LeMans-Maine": ((0.20, 48.01), angevin_direct),
        "Tours-Touraine": ((0.68, 47.39), angevin_direct),
        "Poitiers-Poitou": ((0.34, 46.58), poitou),
        "Paris-France": (CITIES["Paris"], france_main),
        "London-England": (CITIES["London"], angevin_direct)}
    sample_ok = {}
    for nm, ((lo, la), m) in samples.items():
        x, y = fr.p1(lo, la); sample_ok[nm] = bool(m[int(y), int(x)])
    neutral = {  # bukan pihak: tidak di mask Angevin/Prancis/Normandia
        "Bruges-Flanders": (3.22, 51.21), "Reims-Champagne": (4.03, 49.26),
        "Cardiff-Wales": (-3.18, 51.48)}
    neutral_ok = {}
    for nm, (lo, la) in neutral.items():
        x, y = fr.p1(lo, la)
        neutral_ok[nm] = not bool(angevin04[int(y), int(x)] or
                                  france_main[int(y), int(x)] or
                                  normandy[int(y), int(x)])
    chan = {}
    for nm, (lo, la) in {"Jersey": (-2.13, 49.21),
                         "Guernsey": (-2.58, 49.46)}.items():
        x, y = fr.p1(lo, la)
        chan[nm] = {"di_mask_normandia": bool(normandy[int(y), int(x)]),
                    "di_angevin_langsung": bool(angevin_direct[int(y), int(x)]),
                    "darat_NE10m": bool(land[int(y), int(x)])}
    gate = {
        "tumpang_tindih_px": {
            "angevin_direct_x_france": int((angevin_direct & france_main).sum()),
            "brittany_x_france": int((brittany & france_main).sum()),
            "brittany_x_normandia": int((brittany & normandy).sum()),
            "normandia_x_france": int((normandy & france_main).sum()),
            "poitou_x_france": int((poitou & france_main).sum())},
        "mask_di_laut_px_sebelum_clip_pantai": {
            "angevin04": int((angevin04 & ~land).sum()),
            "france_main": int((france_main & ~land).sum()),
            "normandia": int((normandy & ~land).sum()),
            "brittany": int((brittany & ~land).sum())},
        "wash_di_luar_mask_darat_px": 0,  # dipotong di render(): clip=mask&land
        "titik_sampel_sesuai_mask": sample_ok,
        "titik_netral_bukan_pihak": neutral_ok,
        "channel_islands": chan,
        "luas_km2": {"brittany_arsir": round(R.mask_area_km2(fr, brittany)),
                     "poitou_opacity_sedang": round(R.mask_area_km2(fr, poitou)),
                     "angevin_langsung": round(R.mask_area_km2(fr, angevin_direct))}}
    info = {"kanvas": fr.measure(), "cek_kota_biru_per_langkah": checks,
            "rambatan": "radial dari pin kota jatuh, cakram terpotong mask",
            "radius_cakram_km_per_langkah": RADII,
            "gate_monoton_antar_langkah_L28": monoton,
            "normandia_luas_km2": round(R.mask_area_km2(fr, normandy)),
            "cek_titik_mask": {c: inside(normandy, c) for c in CITIES},
            "gate_warna_L28": gate}
    return fr, canvases, normandy, info, steps, dists

# ---------- armada 2.100 km = R3 utara ----------
def build_armada(arrow=True):
    fr = R.Frame(22.0, 40.6, 2100)
    bbox = R.frame_bbox(fr)
    byz = R.mask_of_polys(fr, R.CLIO[("Byzantine Empire", 1204)], bbox)
    lon, lat = fr.lonlat_grid()
    byz = byz & ~((lon > 32.0) & (lat < 36.0))     # Siprus bukan Bizantium
    # GATE L28: interior Anatolia = Kesultanan Rum, bukan Bizantium;
    # poligon Cliopatria mewarnainya ungu -> potong timur 30,8E di
    # selatan 39,8N (skematis), sisakan Anatolia barat laut Bizantium.
    byz = byz & ~((lon > 30.8) & (lat < 39.8))
    ven = R.mask_of_polys(fr, R.CLIO[("Republic of Venice", 1204)], bbox)
    # Rute laut Zara->Konstantinopel hasil pathfinding di mask darat
    # NE10m (penalti dekat pantai) + garis tengah Dardanelles dari
    # mask; vonis mata Skipper 2026-12-14: rute lama bocor 32 sampel
    # darat. Gate piksel di bawah wajib 0 (kecuali ujung pelabuhan).
    route_ll = [(15.229, 44.116), (14.949, 44.235), (14.663, 44.136),
                (14.622, 43.644), (15.913, 42.612), (16.330, 42.582),
                (18.767, 40.595), (18.714, 40.084), (18.603, 40.005),
                (19.550, 39.550), (20.050, 38.550), (20.350, 37.600),
                (21.305, 36.200),
                (21.597, 36.200), (21.866, 35.975), (23.096, 35.975),
                (24.016, 36.629), (24.108, 36.775), (24.727, 37.185),
                (24.944, 37.185), (25.108, 37.283), (25.440, 37.292),
                (25.659, 37.419), (25.670, 37.839), (25.182, 38.268),
                (25.280, 39.127), (25.406, 39.322), (25.953, 39.702),
                (25.807, 39.780), (25.821, 39.898), (26.050, 39.950),
                (26.280, 40.050), (26.320, 40.100), (26.380, 40.150),
                (26.370, 40.180), (26.460, 40.220), (26.520, 40.260),
                (26.580, 40.300), (26.620, 40.340), (26.670, 40.380),
                (26.790, 40.448), (27.301, 40.575), (27.495, 40.743),
                (27.596, 40.723), (27.683, 40.782), (28.796, 40.772),
                (28.942, 40.870), (28.977, 41.008)]
    route_px = [fr.p1(a, b) for a, b in route_ll]
    def chaikin(pts, iters=2):
        pts = [np.asarray(p, float) for p in pts]
        for _ in range(iters):
            out = [pts[0]]
            for a_, b_ in zip(pts, pts[1:]):
                out += [a_ * 0.75 + b_ * 0.25, a_ * 0.25 + b_ * 0.75]
            out.append(pts[-1]); pts = out
        return [tuple(p) for p in pts]
    route_px = chaikin(route_px)
    # GATE RUTE LAUT (L28): sampel poliline akhir tiap 3 px kanvas
    # vs mask darat NE10m; di darat wajib 0 kecuali 70 px kanvas
    # dari titik pelabuhan ujung (Zara/Konstantinopel).
    land_arm = R.mask_of_rings(fr, R.LAND_RINGS, bbox)
    _rp = np.asarray(route_px)
    _seg = np.hypot(np.diff(_rp[:, 0]), np.diff(_rp[:, 1]))
    _cum = np.concatenate([[0], np.cumsum(_seg)])
    _s = np.arange(0, _cum[-1], 3)
    _x = np.interp(_s, _cum, _rp[:, 0]); _y = np.interp(_s, _cum, _rp[:, 1])
    _keep = ((np.hypot(_x - _rp[0, 0], _y - _rp[0, 1]) > 70) &
             (np.hypot(_x - _rp[-1, 0], _y - _rp[-1, 1]) > 70))
    _darat = int((land_arm[np.clip(_y.astype(int), 0, R.H - 1),
                           np.clip(_x.astype(int), 0, R.W - 1)] & _keep).sum())
    gate_rute = {"sampel_jalur": int(_keep.sum()),
                 "sampel_di_darat": _darat,
                 "pengecualian_ujung_px_kanvas": 70,
                 "panjang_px_kanvas": round(float(_cum[-1])),
                 "panjang_px_frame1280": round(float(_cum[-1]) / 3, 1)}
    assert _darat == 0, gate_rute
    holder = {}
    def draw(d, fr_, land_, ov=None):
        R.sea_label(d, fr, 15.55, 42.30, "ADRIATIC", px=48, spacing=22)
        R.sea_label(d, fr, 26.1, 36.95, "AEGEAN", px=48, spacing=22)
        x, y = fr.p1(26.5, 42.35)
        R.spaced_text(d, x * R.SS, y * R.SS, "BYZANTINE EMPIRE",
                      R.font(64 * R.SS), (80, 32, 92, 255), 14 * R.SS)
        holder["px"] = (R.dashed_arrow(d, route_px, R.VENICE_TERRA)
                        if arrow else 0)
        zx, zy = fr.p1(15.231, 44.119); R.pin(d, zx, zy, col=(150, 20, 40))
        R.city_label(d, zx, zy, "Zara", "lm", dx=38, dy=-24)
        vx, vy = fr.p1(12.338, 45.440); R.pin(d, vx, vy, col=R.VENICE_TERRA, r=12)
        R.city_label(d, vx, vy, "Venice", "lm", dx=34, dy=-10, px=58)
        cx, cy = fr.p1(28.978, 41.008); R.pin(d, cx, cy, col=(150, 20, 40))
        R.city_label(d, cx, cy, "Constantinople", "rm", dx=-52, dy=58)
    img, _ = R.render(fr, [(byz, R.BYZ_PURPLE, 0.85),
                           (ven, R.VENICE_TERRA, R.EVENT_DENS)],
                      seed=12042, draw_overlay=draw)
    suffix = "" if arrow else "-tanpa-panah"
    img.save(os.path.join(BASE,
             f"rute-armada-zara-konstantinopel-2100km{suffix}.png"))
    if arrow:
        img.resize((1280, 720), Image.LANCZOS).save(
            os.path.join(BASE, "rute-armada-zara-konstantinopel-2100km-720p.jpg"),
            quality=90)
    def _in(m, lo, la):
        x, y = fr.p1(lo, la)
        return bool(0 <= int(y) < R.H and 0 <= int(x) < R.W and m[int(y), int(x)])
    info = {"kanvas": fr.measure(),
            "gate_warna_L28": {
                "thrace_konstantinopel_di_byz": _in(byz, 28.7, 41.1),
                "konya_rum_di_byz": _in(byz, 32.48, 37.87),
                "siprus_di_byz": _in(byz, 33.0, 35.6),
                "zara_di_venesia": _in(ven, 15.231, 44.119),
                "tumpang_tindih_byz_venesia_px": int((byz & ven).sum())},
            "panah_rute_laut_px_frame1280": round(holder["px"] / 3, 1),
            "gate_rute_laut_L28": gate_rute,
            "route_px_kanvas": [[round(a, 1), round(b, 1)] for a, b in route_px],
            "route_lonlat": route_ll,
            "catatan": "frame armada 2.100 km dipakai sebagai R3 utara "
                       "untuk V042 (Opus tahap 1 #6); Zara sudah jatuh "
                       "(blok 1) saat armada berangkat 1203"}
    return fr, img, info, route_px

def main():
    cepat = "--cepat" in sys.argv
    ukur = {}
    lama = {}
    if cepat and os.path.exists(os.path.join(OUT, "ukur-uji90-v2.json")):
        lama = json.load(open(os.path.join(OUT, "ukur-uji90-v2.json")))
    fr1, canvases, normandy, info1, steps_r1, dists_r1 = build_r1_steps(cepat=cepat)
    ukur["r1_kanvas2100"] = info1
    # frame A: kamera geser, Normandia kanan (panel kiri V106)
    # frame B: kamera tengah Normandia
    cropA, boxA = crop_frame(canvases[1], fr1, (-4.2, 49.9), 1500)
    cropsB = [crop_frame(c, fr1, (0.8, 49.9), 1500) for c in canvases]
    gaillard_xy_A = frame_xy(fr1, boxA, *CITIES["Gaillard"])
    norm_west_A = frame_xy(fr1, boxA, -1.95, 49.4)[0]
    frame_h_km = (boxA[3] - boxA[1]) / fr1.px_per_km()[1]
    ukur["r1_frame1500"] = {
        "frame_km": [1500, round(frame_h_km, 1)],
        "px_per_km_frame_mendatar": round(1280 / 1500, 4),
        "px_per_km_frame_tegak": round(623 / frame_h_km, 4),
        "kamera_panel_pusat_lonlat": [-4.2, 49.9],
        "kamera_tengah_pusat_lonlat": [0.8, 49.9],
        "panel_kiri_px": [24, 72, 624, 522],
        "normandia_tepi_barat_x_frame_panel": round(norm_west_A),
        "gaillard_xy_frame_panel": [round(v) for v in gaillard_xy_A],
        "panel_menutup_normandia": bool(norm_west_A < 624),
        "paris_rouen_px_frame": round(math.hypot(
            cropsB[0][1][0] - cropsB[0][1][0], 0) + math.hypot(
            *(np.array(frame_xy(fr1, cropsB[0][1], *CITIES["Paris"])) -
              np.array(frame_xy(fr1, cropsB[0][1], *CITIES["Rouen"])))), 1),
        "rouen_gaillard_px_frame": round(math.hypot(
            *(np.array(frame_xy(fr1, cropsB[0][1], *CITIES["Rouen"])) -
              np.array(frame_xy(fr1, cropsB[0][1], *CITIES["Gaillard"])))), 1)}
    s39 = Image.open(os.path.join(
        PROD, "segmen-04/still/s39-v081-gaillard-jatuh-1204.png")).convert("RGB")
    ukur["panel_s39"] = {"file": "segmen-04/still/s39-v081-gaillard-jatuh-1204.png",
                         "ukuran_asli": list(s39.size), "panel_px": [600, 450]}
    fam = "England–France"
    frames = {}
    frames["00-v077-gaillard-1203"] = composite(
        cropsB[0][0], 1203, fam, R.ANGEVIN_WINE,
        "Richard had built Château Gaillard in two years, above the Seine, "
        "to guard Rouen, the capital of Normandy.")
    frames["01-v106-gaillard-panel-s39"] = composite(
        cropA, 1204, fam, R.FRANCE_BLUE,
        "Château Gaillard had fallen in March.",
        panel_img=s39, panel_caption=None,  # caption dihapus: dobel subtitle (review tahap 2 #5)
        ring_xy=gaillard_xy_A)
    frames["02-senyap-falaise-caen"] = composite(
        cropsB[2][0], 1204, fam, R.FRANCE_BLUE, None)   # senyap: tanpa subtitle
    frames["03-v107-rouen"] = composite(
        cropsB[3][0], 1204, fam, R.FRANCE_BLUE,
        "In June 1204, Rouen surrendered too.")
    frames["04-v108-normandia-biru"] = composite(
        cropsB[4][0], 1204, fam, R.FRANCE_BLUE,
        "Normandy was French again. The lands that had straddled the "
        "Channel were broken in two.")
    for name, img in frames.items():
        img.save(os.path.join(OUT, name + ".png"))
    cropA.save(os.path.join(CROP, "01-v106-peta.png"))
    for i, nm in ((0, "00-v077"), (2, "02-senyap"), (3, "03-v107"), (4, "04-v108")):
        cropsB[i][0].save(os.path.join(CROP, nm + "-peta.png"))

    # tirai Babak II (komposisi judul; rel/mosaik final tahap C)
    if cepat and "--armada" not in sys.argv and "armada_r3_utara_2100" in lama:
        fra = R.Frame(22.0, 40.6, 2100)
        armada_img = Image.open(os.path.join(
            BASE, "rute-armada-zara-konstantinopel-2100km.png")).convert("RGB")
        infoa = lama["armada_r3_utara_2100"]
    else:
        fra, armada_img, infoa, _route = build_armada()
    ukur["armada_r3_utara_2100"] = infoa
    crop_arm, box_arm = crop_frame(armada_img, fra, (22.0, 40.6), 2100)
    crop_arm.save(os.path.join(CROP, "06-v042-armada-peta.png"))
    frames["06-v042-armada-r3-utara"] = composite(
        crop_arm, 1203, "Crusade", R.VENICE_TERRA,  # armada tiba Jun 1203 (V040), bukan 1204
        "At Constantinople, young Alexios could not pay what he had promised.")
    frames["06-v042-armada-r3-utara"].save(
        os.path.join(OUT, "06-v042-armada-r3-utara.png"))
    # tirai di atas peta armada TANPA panah (review tahap 2 #4: panah
    # utuh di tirai = bocor, lalu tumbuh lagi dari nol)
    _base_path = os.path.join(BASE, "rute-armada-zara-konstantinopel-2100km-tanpa-panah.png")
    if cepat and os.path.exists(_base_path):
        armada_base = Image.open(_base_path).convert("RGB")
    else:
        _fra2, armada_base, _info_base, _r2 = build_armada(arrow=False)
    crop_base, _box_base = crop_frame(armada_base, fra, (22.0, 40.6), 2100)
    tirai = crop_base.resize((1280, 720), Image.LANCZOS).convert("RGBA")
    tirai = Image.alpha_composite(
        tirai, Image.new("RGBA", (1280, 720), (24, 18, 12, 165)))
    d = ImageDraw.Draw(tirai)
    d.text((640, 300), "1204–1206", font=R.font(66), fill=CREAM + (255,),
           anchor="mm")
    d.line([490, 352, 790, 352], fill=GOLD + (255,), width=3)
    # judul babak renggang
    txt = "THE MAP BREAKS"; f = R.font(36)
    widths = [d.textlength(c, font=f) for c in txt]
    x = 640 - (sum(widths) + 10 * (len(txt) - 1)) / 2
    for c, w in zip(txt, widths):
        d.text((x, 392), c, font=f, fill=CREAM + (255,), anchor="lm")
        x += w + 10
    tirai.convert("RGB").save(os.path.join(OUT, "05-tirai-babak2.png"))
    frames["05-tirai-babak2"] = tirai.convert("RGB")

    # zoom bukti warna tidak bocor + bilah skala dua arah
    x0, y0 = fr1.p1(-2.6, 50.1); x1, y1 = fr1.p1(2.6, 48.2)
    zoom = canvases[4].crop([round(x0), round(y0), round(x1), round(y1)])
    scale = 1280 / zoom.width
    zoom = zoom.resize((1280, round(zoom.height * scale)), Image.LANCZOS)
    d = ImageDraw.Draw(zoom, "RGBA")
    bar = 100 * fr1.px_per_km()[0] * scale      # 100 km mendatar
    bary = 100 * fr1.px_per_km()[1] * scale     # 100 km tegak (sama panjang)
    bx, by = 70, zoom.height - 44
    d.rectangle([bx - 58, by - bary - 44, bx + bar + 96, by + 34], fill=(246, 239, 222, 200))
    d.line([bx, by, bx + bar, by], fill=INK + (255,), width=5)
    d.line([bx, by, bx, by - bary], fill=INK + (255,), width=5)
    d.text((bx + bar + 12, by), "100 km", font=R.font(26, "sans-bold"),
           fill=INK + (255,), anchor="lm")
    d.text((bx + 8, by - bary - 6), "100 km", font=R.font(26, "sans-bold"),
           fill=INK + (255,), anchor="lb")
    zoom.save(os.path.join(OUT, "07-zoom-bukti-warna-tidak-bocor.png"))
    ukur["zoom_bukti"] = {"bilah_100km_mendatar_px": round(bar, 1),
                          "bilah_100km_tegak_px": round(bary, 1)}

    # Selat-Thrace: regang region ketiga (tidak dipakai di uji)
    ukur["selat_thrace"] = lama.get("selat_thrace") if cepat else R.build_selat()

    # lembar kontak urutan uji: Gaillard -> tirai -> armada + rambatan
    order = ["00-v077-gaillard-1203", "05-tirai-babak2",
             "06-v042-armada-r3-utara", "01-v106-gaillard-panel-s39",
             "02-senyap-falaise-caen", "03-v107-rouen",
             "04-v108-normandia-biru"]
    thumbs = [frames[n].resize((640, 360), Image.LANCZOS) for n in order]
    sheet = Image.new("RGB", (640 * 3, 360 * 3), (20, 16, 12))
    for i, t in enumerate(thumbs):
        sheet.paste(t, ((i % 3) * 640, (i // 3) * 360))
    sheet.save(os.path.join(OUT, "kontak-uji90.jpg"), quality=88)

    with open(os.path.join(OUT, "ukur-uji90-v2.json"), "w") as fh:
        json.dump(ukur, fh, indent=2, ensure_ascii=False)
    print(json.dumps(ukur, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
