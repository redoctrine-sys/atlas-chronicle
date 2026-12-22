"""Inset keymap ep2+ (Skipper 2026-12-21 15:20 war/tactical wajib inset
region kecil di pojok; 21:44 tactical pojok kanan atas; micro resmi
2026-12-22 inset=war pojok kanan atas).

Renderer sederhana: kotak parchment di pojok kanan atas berisi kotak
merah area zoom saat ini relatif terhadap lebar peta induk (region
2000 km untuk tactical/war, war 350 km kandidat untuk micro), titik
pusat, dan label level induk. BUKAN peta wilayah sungguhan: geometri
poligon induk belum digambar di inset (belum ada renderer-nya);
penanda area zoom adalah isi wajib aturannya. Digambar engine per
frame hanya untuk shot tactical/war/micro yang mendeklarasikan
inset_keymap di data-shot; tanpa deklarasi tidak digambar (ep1 persis).
"""
from PIL import ImageDraw

INK = (52, 40, 28)
PAPER = (246, 239, 222)
RED = (178, 44, 32)
W_BOX, H_BOX, MARGIN = 220, 140, 14


def inset_box(mw, mh, y0=MARGIN):
    """Kotak inset pojok kanan atas area peta (mw x mh px)."""
    x1 = mw - MARGIN
    return (x1 - W_BOX, y0, x1, y0 + H_BOX)


def zoom_rect(box, cam_km, parent_km):
    """Kotak area zoom di tengah inset: fraksi lebar = cam/induk,
    fraksi tinggi sama (aspek frame sama), minimum 6 px agar terbaca
    (micro 30/350 = 0,086; war 350/2000 = 0,175; tactical 1000/2000 = 0,5)."""
    frac = min(max(float(cam_km) / float(parent_km), 0.0), 1.0) if parent_km else 1.0
    bw, bh = box[2] - box[0], box[3] - box[1]
    w = max(6.0, bw * frac)
    h = max(6.0, bh * frac)
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    return (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)


def draw_inset(d, mw, mh, cam_km, parent_km, parent_label, y0=MARGIN, font=None):
    """Gambar inset pada ImageDraw frame (mode RGBA). Return kotak inset."""
    box = inset_box(mw, mh, y0)
    d.rectangle(box, fill=PAPER + (235,), outline=INK + (255,), width=2)
    zr = zoom_rect(box, cam_km, parent_km)
    d.rectangle(zr, outline=RED + (255,), width=2)
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=RED + (255,))
    if parent_label:
        d.text((box[0] + 8, box[1] + 6), str(parent_label),
               font=font, fill=INK + (255,))
    return box
