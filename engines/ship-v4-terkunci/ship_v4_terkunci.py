#!/usr/bin/env python3
"""Variasi kapal per faksi + dayung emas (Sonnet, 2026-12-22).

Geometri = venice_symbol existing (_HULL/_SAILS/_SPARS/_PENNANT, halo krem, supersample), impor
read-only. HANYA kapal; benteng/castle TIDAK disentuh (salah kata Skipper). Repo tidak diubah.
Perubahan terhadap kapal_revisi() Opus:
  - dayung: inti emas kusam #CE9E3A, tepi cokelat tua #603E1A, tebal total ~0,085r, sama semua faksi
  - warna faksi: garis layar + panji + pita lambung (bukan hanya garis layar)
Warna faksi = kode warna produksi, BUKAN bendera asli. Belum dikunci.

Pakai: ~/workspace/tes-engine-blok1-20261216/venv/bin/python sonnet_ship_variasi.py
"""
import os, sys, math
from functools import lru_cache
from PIL import Image, ImageDraw, ImageChops, ImageFilter

ENG = os.path.expanduser("~/workspace/engine-lanjut-20261218/engines/atlas-chronicle-1204/engine-block")
OUT = os.path.expanduser("~/workspace/your_files")
sys.path[:0] = [ENG + "/mapstyle", ENG]
os.environ.setdefault("MAP_DATA", ENG + "/mapstyle/fonts")
import venice_symbol as VS                      # read-only
from engine import font as efont

SAIL_CREAM = (246, 239, 222)
HULL_WOOD = (0x7A, 0x4F, 0x2B)   # cokelat kayu, bukan hitam (Skipper 2026-12-22)
HULL_DARK = (0x4E, 0x31, 0x1B)   # garis papan/tepi kayu
SPAR_WOOD = (0x5D, 0x3D, 0x22)
SAIL_TALL = 1.35                  # layar ditinggikan 35% dari pangkal y=-0.26
OAR_CORE = (0xCE, 0x9E, 0x3A); OAR_EDGE = (0x60, 0x3E, 0x1A)
OAR_W = 0.085            # tebal total dayung (x r)
PARCH = (232, 220, 190); INKC = (30, 24, 20)

FACTIONS = [  # kunci, nama, hex, catatan kartu
    ("venesia",   "Venesia",           "#285496", "Galai/nave Venesia; basis geometri existing."),
    ("bizantium", "Bizantium",         "#693A8C", "Dromon/galai Bizantium disederhanakan."),
    ("latin",     "Latin / Crusader",  "#BE5228", "Nave layar dipakai untuk galai (dayung)."),
    ("mongol",    "Mongol",            "#B63224", "Anakronis: kapal laut Mongol 1258 nyaris tak ada."),
    ("mamluk",    "Mamluk",            "#186860", "Galai Mamluk disederhanakan."),
    ("genoa",     "Genoa",             "#961E46", "Galai Genoa; siluet sama Venesia."),
]


def hx(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _oar_lines(r, cx, cy, n=8):
    xs = [-0.62 + i * (1.22 / (n - 1)) for i in range(n)]
    return [((cx + x * r, cy + 0.26 * r), (cx + (x - 0.20) * r, cy + 0.80 * r)) for x in xs]


def _blade(a, b, r, scale=1.0):
    """Ujung dayung lonjong/oval searah gagang: panjang 0,30r, lebar 0,13r."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy); ux, uy = dx / L, dy / L; px, py = -uy, ux
    # pusat oval sedikit sebelum ujung agar gagang menyambung ke bilah
    cx, cy = b[0] - ux * 0.07 * r, b[1] - uy * 0.07 * r
    hl, hw = 0.15 * r * scale, 0.065 * r * scale
    return [(cx + ux * hl * math.cos(t) + px * hw * math.sin(t),
             cy + uy * hl * math.cos(t) + py * hw * math.sin(t))
            for t in [i * math.tau / 28 for i in range(28)]]


def _tall_pts(pts, tall=True):
    if not tall: return pts
    return [(x, -0.26 + (y + 0.26) * SAIL_TALL) for x, y in pts]

def _tall_spars(tall=True):
    if not tall: return VS._SPARS
    return [(x0, -0.26 + (y0 + 0.26) * SAIL_TALL, x1, y1, ww) for x0, y0, x1, y1, ww in VS._SPARS]

@lru_cache(maxsize=128)
def kapal(w, faksi_hex, oars="emas"):
    """oars: 'emas' (inti emas + tepi cokelat) | 'tinta' (versi sebelum) | 'none'. Mengembalikan RGBA."""
    fc = hx(faksi_hex); w = int(w)
    K = VS.K if w <= 100 else max(2, int(800 / w))
    r = w * K / 2.25
    n_w, n_h = int(w * K * 1.12), int(w * K * 1.38)
    cx, cy = n_w * 0.47, w * K * 0.78
    tall = (oars != "v3")
    sails = [_tall_pts(p, tall) for p in VS._SAILS]
    spars = _tall_spars(tall)
    pennant = _tall_pts(VS._PENNANT, tall)

    def silhouette(d, col):
        d.polygon(VS._tf(VS._HULL, cx, cy, r), fill=col)
        for p_ in sails: d.polygon(VS._tf(p_, cx, cy, r), fill=col)
        for x0, y0, x1, y1, ww in spars:
            d.line([(cx + x0 * r, cy + y0 * r), (cx + x1 * r, cy + y1 * r)], fill=col, width=max(2, int(ww * r)))
        d.polygon(VS._tf(pennant, cx, cy, r), fill=col)
        if oars != "none":
            for a, b in _oar_lines(r, cx, cy):
                d.line([a, b], fill=col, width=max(2, int(OAR_W * r)))
                d.polygon(_blade(a, b, r), fill=col)

    im = Image.new("RGBA", (n_w, n_h), (0, 0, 0, 0))
    halo = Image.new("RGBA", (n_w, n_h), (0, 0, 0, 0)); silhouette(ImageDraw.Draw(halo), VS.CREAM + (255,))
    halo = halo.filter(ImageFilter.MaxFilter(2 * max(3, int(K * 0.9)) + 1)).filter(ImageFilter.GaussianBlur(K * 0.35))
    im.alpha_composite(halo)
    d = ImageDraw.Draw(im)

    def draw_oars():
        ew = max(3, int(OAR_W * r)); cw = max(1, int(OAR_W * r * 0.56))
        lines = _oar_lines(r, cx, cy)
        for a, b in lines:
            d.line([a, b], fill=OAR_EDGE + (255,), width=ew)
            d.polygon(_blade(a, b, r, 1.0), fill=OAR_EDGE + (255,))
        for a, b in lines:
            d.line([a, b], fill=OAR_CORE + (255,), width=cw)
            d.polygon(_blade(a, b, r, 0.72), fill=OAR_CORE + (255,))

    # versi sebelum hanya untuk panel perbandingan
    if oars == "emas_bawah":
        draw_oars()
    elif oars == "tinta":
        for a, b in _oar_lines(r, cx, cy): d.line([a, b], fill=VS.INK + (255,), width=max(2, int(0.055 * r)))
    # bodi perahu dulu
    hull_col = VS.INK if oars == "v3" else HULL_WOOD
    d.polygon(VS._tf(VS._HULL, cx, cy, r), fill=hull_col + (255,))
    if oars != "v3":
        # garis papan kayu + tepi gelap cokelat (bukan hitam)
        for yy in (0.10, 0.22):
            pts=[(cx+x*r, cy+(yy+0.05*math.sin((x+1)*2.2))*r) for x in [ -0.95+i*0.1 for i in range(20)]]
            # potong garis ke lambung via mask di bawah setelah band; gambar tipis saja
            d.line(pts, fill=HULL_DARK+(160,), width=max(1,int(0.018*r)))
    for p in sails: d.polygon(VS._tf(p, cx, cy, r), fill=(VS.INK if oars=="v3" else HULL_DARK) + (255,))
    # pita faksi di lambung (aksen), dipotong ke bentuk lambung
    hm = Image.new("L", (n_w, n_h), 0); ImageDraw.Draw(hm).polygon(VS._tf(VS._HULL, cx, cy, r), fill=255)
    hm = hm.filter(ImageFilter.MinFilter(2 * max(1, int(0.04 * r)) + 1))
    band = Image.new("L", (n_w, n_h), 0)
    ImageDraw.Draw(band).rectangle([0, cy - 0.17 * r, n_w, cy + 0.02 * r], fill=255)
    im.paste(Image.new("RGBA", (n_w, n_h), fc + (255,)), (0, 0), ImageChops.multiply(band, hm))
    d = ImageDraw.Draw(im)  # refresh sesudah paste
    # dayung layer DI ATAS bodi perahu (Skipper 2026-12-22)
    if oars in ("emas", "v3"):
        draw_oars()
    # layar krem + garis faksi
    for p, (x0, x1) in zip(sails, ((-0.10, 0.03), (0.70, 0.80))):
        m = Image.new("L", (n_w, n_h), 0); ImageDraw.Draw(m).polygon(VS._tf(p, cx, cy, r), fill=255)
        inner = m.filter(ImageFilter.MinFilter(2 * max(1, int(0.035 * r)) + 1))
        im.paste(Image.new("RGBA", (n_w, n_h), SAIL_CREAM + (255,)), (0, 0), inner)
        b2 = Image.new("L", (n_w, n_h), 0)
        ImageDraw.Draw(b2).rectangle([cx + x0 * r, 0, cx + x1 * r, n_h], fill=255)
        im.paste(Image.new("RGBA", (n_w, n_h), fc + (255,)), (0, 0), ImageChops.multiply(b2, inner))
    for x0, y0, x1, y1, ww in spars:
        d.line([(cx + x0 * r, cy + y0 * r), (cx + x1 * r, cy + y1 * r)], fill=(VS.INK if oars=="v3" else SPAR_WOOD) + (255,), width=max(2, int(ww * r)))
    d.polygon(VS._tf(pennant, cx, cy, r), fill=fc + (255,))   # panji faksi
    im = im.crop(im.getbbox())
    return im.resize((max(1, im.width // K), max(1, im.height // K)), Image.LANCZOS)


def F(sz, b=False): return efont(sz, bold=b)


class Sheet:
    def __init__(self, W, H):
        self.im = Image.new("RGB", (W, H), PARCH); self.d = ImageDraw.Draw(self.im); self.boxes = []

    def text(self, xy, s, sz, col=INKC, b=False, name=None):
        f = F(sz, b); bb = self.d.textbbox(xy, s, font=f)
        self.boxes.append((name or s, bb)); self.d.text(xy, s, font=f, fill=col); return bb

    def ship(self, w, fhex, oars, x, y, name):
        s = kapal(w, fhex, oars); self.im.paste(s, (int(x), int(y)), s)
        self.boxes.append((name, (x, y, x + s.width, y + s.height))); return s

    def overlaps(self):
        out = []
        for i, (na, a) in enumerate(self.boxes):
            for nb, b in self.boxes[i + 1:]:
                if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]: out.append((na, nb))
        return out


CW, CH, M = 700, 900, 20


def card(S, ox, oy, key, nama, fhex, note):
    d = S.d
    d.rectangle([ox, oy, ox + CW, oy + CH], fill=(240, 231, 206), outline=INKC, width=2)
    d.rectangle([ox, oy, ox + CW, oy + 10], fill=hx(fhex))
    S.text((ox + M, oy + 24), nama, 34, b=True, name=key + ":judul")
    S.text((ox + M, oy + 66), f"bodi kayu #7A4F2B · layar +35% · faksi {fhex} · dayung #CE9E3A", 17, name=key + ":hex")
    # kapal besar
    S.ship(300, fhex, "emas", ox + 40, oy + 110, key + ":besar")
    # swatch
    sx = ox + 470
    for i, (c, lab) in enumerate((("#7A4F2B", "bodi kayu #7A4F2B"), (fhex, "layar " + fhex), ("#CE9E3A", "dayung #CE9E3A"))):
        yy = oy + 130 + i * 52
        d.rectangle([sx, yy, sx + 36, yy + 36], fill=hx(c), outline=INKC, width=1)
        S.text((sx + 46, yy + 8), lab, 16, name=f"{key}:sw{i}")
    # ukuran produksi
    yb = oy + 440
    S.text((ox + M, yb), "war 48px", 17, b=True, name=key + ":t48")
    s48 = S.ship(48, fhex, "emas", ox + M + 10, yb + 34, key + ":s48")
    S.text((ox + 190, yb), "micro 86px", 17, b=True, name=key + ":t86")
    S.ship(86, fhex, "emas", ox + 200, yb + 34, key + ":s86")
    S.text((ox + 400, yb), "pembesaran war 48px ×3", 17, b=True, name=key + ":tz")
    z = s48.resize((s48.width * 3, s48.height * 3), Image.NEAREST)
    S.im.paste(z, (ox + 410, yb + 34), z); S.boxes.append((key + ":zoom", (ox + 410, yb + 34, ox + 410 + z.width, yb + 34 + z.height)))
    # sebelum / sesudah
    yp = oy + 660
    d.line([(ox + M, yp - 12), (ox + CW - M, yp - 12)], fill=(150, 135, 100), width=1)
    S.text((ox + M, yp), "SEBELUM v3: bodi hitam, layar rendah", 17, b=True, name=key + ":tb")
    S.text((ox + 360, yp), "SESUDAH v4: kayu, layar tinggi", 17, b=True, name=key + ":ta")
    for j, (mode, x0) in enumerate(((("v3"), ox + M), (("emas"), ox + 360))):
        S.ship(120, fhex, mode, x0 + 10, yp + 34, f"{key}:pc{j}120")
        S.ship(48, fhex, mode, x0 + 190, yp + 34, f"{key}:pc{j}48")
        S.ship(30, fhex, mode, x0 + 260, yp + 34, f"{key}:pc{j}30")
    S.text((ox + M, oy + CH - 52), note, 16, name=key + ":note")
    S.text((ox + M, oy + CH - 30), "warna kode produksi, bukan bendera asli · belum dikunci", 14, col=(110, 90, 60), name=key + ":disc")


def main():
    W = 3 * CW + 4 * M; H = 2 * CH + 3 * M + 70
    S = Sheet(W, H)
    S.text((M, 14), "Kapal v4: bodi cokelat kayu, layar ditinggikan, dayung emas oval di atas bodi — 2026-12-22 (belum dikunci)", 28, b=True, name="sheet:judul")
    for i, (k, n, h, note) in enumerate(FACTIONS):
        card(S, M + (i % 3) * (CW + M), 70 + M + (i // 3) * (CH + M), k, n, h, note)
    ov = [o for o in S.overlaps() if o[0].split(":")[0] == o[1].split(":")[0]]
    print("tumpang tindih kotak:", ov or "tidak ada")
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, "asset-ship-sonnet-variasi-v4-20261222.png"); S.im.save(p); print(p, S.im.size)


if __name__ == "__main__":
    main()
