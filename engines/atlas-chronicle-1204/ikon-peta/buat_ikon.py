#!/usr/bin/env python3
"""Set ikon PNG transparan satu keluarga tinta-heraldik untuk peta pilot 1204.
Vektor bersih digambar PIL supersample 4x -> PNG 512x512 transparan.
Gaya: garis tinta cokelat gelap, isi krem, aksen emas/terakota/biru pihak.
Terbaca 24-64px: bentuk siluet sederhana, garis tebal."""
import math, os
from PIL import Image, ImageDraw

OUT = os.path.dirname(os.path.abspath(__file__))
S = 512          # ukuran akhir
SS = 4           # supersample
W = S * SS
INK = (59, 42, 28, 255)        # tinta cokelat gelap
CREAM = (243, 231, 205, 255)
GOLD = (201, 150, 58, 255)
TERRA = (176, 84, 52, 255)
BLUE = (43, 84, 150, 255)
WINE = (122, 42, 52, 255)
GREEN = (74, 102, 62, 255)
SLATE = (84, 104, 116, 255)
LW = 26 * SS // 4 * 2  # ~52 di kanvas supersample -> ~13px @512, ~1.6px @64... tebalkan
LW = 64

def canvas():
    im = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)

def save(im, name):
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, name))
    print(name)

def P(x, y):  # koordinat 0-512 -> supersample
    return (x * SS, y * SS)

def poly(d, pts, fill=CREAM, outline=INK, width=LW):
    d.polygon([P(x, y) for x, y in pts], fill=fill)
    d.line([P(x, y) for x, y in pts] + [P(*pts[0])], fill=outline, width=width, joint="curve")

def line(d, pts, fill=INK, width=LW):
    d.line([P(x, y) for x, y in pts], fill=fill, width=width, joint="curve")
    for x, y in (pts[0], pts[-1]):  # ujung bulat
        r = width / 2
        d.ellipse([x*SS-r, y*SS-r, x*SS+r, y*SS+r], fill=fill)

def circ(d, cx, cy, r, fill=CREAM, outline=INK, width=LW):
    d.ellipse([P(cx-r, cy-r), P(cx+r, cy+r)], fill=fill, outline=outline, width=width)

def rect(d, x0, y0, x1, y1, fill=CREAM, outline=INK, width=LW):
    d.rectangle([P(x0, y0), P(x1, y1)], fill=fill, outline=outline, width=width)

def battlements(d, x0, x1, y, n=3, h=34):
    """Gigi benteng di atas dinding dari x0..x1 pada garis y (ke atas)."""
    w = (x1 - x0) / (n * 2 - 1)
    for i in range(n):
        bx = x0 + i * 2 * w
        rect(d, bx, y - h, bx + w, y + 6)

# ---------- 1. Kastel: menara kembar + gerbang ----------
def kastel():
    im, d = canvas()
    # dinding tengah
    rect(d, 150, 250, 362, 440)
    battlements(d, 150, 362, 250, n=4)
    # menara kiri-kanan
    for x0 in (78, 356):
        rect(d, x0, 170, x0 + 78, 440)
        battlements(d, x0 - 6, x0 + 84, 170, n=3)
        # celah panah
        line(d, [(x0 + 39, 240), (x0 + 39, 300)], width=30)
    # gerbang lengkung
    d.pieslice([P(206, 300), P(306, 400)], 180, 360, fill=INK)
    rect(d, 206, 350, 306, 440, fill=INK, outline=INK)
    # panji emas tengah
    line(d, [(256, 250), (256, 120)], width=26)
    poly(d, [(256, 120), (336, 142), (256, 168)], fill=GOLD)
    save(im, "kastel.png")

# ---------- 2. Kota: menara tunggal beratap + rumah ----------
def kota():
    im, d = canvas()
    # rumah kiri-kanan
    poly(d, [(70, 440), (70, 340), (140, 290), (210, 340), (210, 440)])
    poly(d, [(302, 440), (302, 340), (372, 290), (442, 340), (442, 440)])
    # menara tengah
    rect(d, 196, 210, 316, 440)
    poly(d, [(176, 214), (256, 104), (336, 214)], fill=TERRA)  # atap
    circ(d, 256, 290, 34, fill=GOLD)                            # jendela bundar
    d.pieslice([P(222, 356), P(290, 424)], 180, 360, fill=INK)
    rect(d, 222, 390, 290, 440, fill=INK, outline=INK)
    save(im, "kota.png")

# ---------- 3. Ibu kota: lingkaran ganda + mahkota emas ----------
def ibukota():
    im, d = canvas()
    circ(d, 256, 256, 196, fill=CREAM)
    circ(d, 256, 256, 150, fill=None, width=34)
    # mahkota
    poly(d, [(156, 330), (146, 200), (206, 268), (256, 176), (306, 268), (366, 200), (356, 330)], fill=GOLD)
    rect(d, 156, 330, 356, 372, fill=GOLD)
    for cx in (146, 256, 366):
        circ(d, cx, 182 if cx == 256 else 188, 24, fill=TERRA, width=26)
    save(im, "ibu-kota.png")

# ---------- 4. Pelabuhan: jangkar ----------
def pelabuhan():
    im, d = canvas()
    circ(d, 256, 108, 46, fill=None, width=52)
    line(d, [(256, 154), (256, 420)], width=64)
    line(d, [(150, 216), (362, 216)], width=56)          # palang
    # lengan lengkung
    d.arc([P(96, 220), P(416, 500)], 20, 160, fill=INK, width=64)
    # mata panah ujung lengan
    poly(d, [(96, 330), (62, 232), (168, 268)], fill=INK)
    poly(d, [(416, 330), (450, 232), (344, 268)], fill=INK)
    save(im, "pelabuhan.png")

# ---------- 5. Bintang pertempuran emas 8 sudut ----------
def bintang():
    im, d = canvas()
    pts = []
    for i in range(16):
        ang = math.pi / 2 + i * math.pi / 8
        r = 205 if i % 2 == 0 else 82
        pts.append((256 + r * math.cos(ang), 256 - r * math.sin(ang)))
    poly(d, pts, fill=GOLD)
    circ(d, 256, 256, 44, fill=TERRA, width=30)
    save(im, "bintang-pertempuran.png")

# ---------- 6. Kepungan: setengah lingkar tombak menghadap kanan (ke kota) ----------
def kepungan():
    im, d = canvas()
    # tombak-tombak di busur kiri, mata menghadap pusat kanan
    cx, cy = 300, 256
    for deg in (-72, -48, -24, 0, 24, 48, 72):
        a = math.radians(180 + deg)
        x0, y0 = cx + 205 * math.cos(a), cy + 205 * math.sin(a)
        x1, y1 = cx + 95 * math.cos(a), cy + 95 * math.sin(a)
        line(d, [(x0, y0), (x1, y1)], width=40)
        # mata tombak segitiga di ujung dalam
        px, py = -math.sin(a), math.cos(a)
        tip = (cx + 52 * math.cos(a), cy + 52 * math.sin(a))
        poly(d, [tip, (x1 + 30 * px, y1 + 30 * py), (x1 - 30 * px, y1 - 30 * py)], fill=TERRA, width=26)
    # perisai kecil di tengah busur
    poly(d, [(86, 196), (150, 196), (150, 280), (118, 330), (86, 280)], fill=BLUE)
    save(im, "kepungan.png")

# ---------- 7. Pasukan: pita kurva meruncing + panji ----------
def pasukan():
    im, d = canvas()
    # pita kurva: pangkal lebar kiri-bawah, kepala runcing kanan-atas
    top = [(70, 400), (180, 330), (300, 250), (420, 150)]
    bot = [(420, 150), (330, 300), (220, 400), (130, 452)]
    poly(d, top + bot[1:], fill=WINE)
    # kepala panah
    poly(d, [(452, 96), (352, 128), (404, 210)], fill=WINE)
    # panji kecil di pangkal
    line(d, [(96, 420), (96, 300)], width=26)
    poly(d, [(96, 300), (176, 322), (96, 348)], fill=GOLD)
    save(im, "pasukan.png")

# ---------- 8. Kapal layar ukiran ----------
def kapal():
    im, d = canvas()
    # lambung
    poly(d, [(86, 340), (426, 340), (372, 436), (150, 436)], fill=CREAM)
    line(d, [(86, 340), (426, 340)], width=44)
    # tiang + layar besar
    line(d, [(256, 340), (256, 84)], width=36)
    poly(d, [(256, 100), (256, 316), (392, 316)], fill=CREAM)   # layar kanan
    poly(d, [(256, 130), (256, 316), (140, 316)], fill=GOLD)    # layar kiri
    # panji
    poly(d, [(256, 84), (330, 102), (256, 124)], fill=TERRA, width=26)
    # gelombang
    for cx in (140, 256, 372):
        d.arc([P(cx - 56, 420), P(cx + 56, 492)], 180, 360, fill=SLATE, width=36)
    save(im, "kapal.png")

# ---------- 9. Utusan: busur putus-putus + segel surat ----------
def utusan():
    im, d = canvas()
    # busur terakota putus-putus dari kiri-bawah ke kanan-atas
    for t in range(0, 100, 4):
        a0 = math.radians(200 - t * 1.9)
        a1 = math.radians(200 - (t + 2.2) * 1.9)
        cx, cy, r = 256, 330, 215
        line(d, [(cx + r * math.cos(a0), cy + r * math.sin(a0)),
                 (cx + r * math.cos(a1), cy + r * math.sin(a1))], fill=TERRA, width=40)
    # amplop bersegel di ujung kanan-atas
    rect(d, 300, 96, 452, 212)
    line(d, [(300, 96), (376, 168), (452, 96)], width=36)
    circ(d, 376, 176, 30, fill=TERRA, width=26)
    # titik asal
    circ(d, 74, 404, 30, fill=GOLD, width=30)
    save(im, "utusan.png")

# ---------- 10. Gunung: chevron ganda ----------
def gunung():
    im, d = canvas()
    poly(d, [(36, 430), (196, 150), (356, 430)], fill=CREAM)
    poly(d, [(236, 430), (356, 220), (476, 430)], fill=CREAM)
    # salju/aksen puncak
    poly(d, [(196, 150), (158, 222), (196, 204), (234, 222)], fill=SLATE, width=26)
    # sisi bayangan
    line(d, [(196, 150), (300, 430)], fill=SLATE, width=36)
    save(im, "gunung.png")

# ---------- 11. Pohon hutan ----------
def pohon():
    im, d = canvas()
    for cx, cy, r in ((150, 300, 92), (362, 300, 92), (256, 196, 118)):
        circ(d, cx, cy, r, fill=GREEN)
    for cx in (150, 256, 362):
        line(d, [(cx, 360), (cx, 452)], width=44)
    save(im, "pohon.png")

# ---------- 12. Rawa: gelombang bertumpuk + alang-alang ----------
def rawa():
    im, d = canvas()
    for row, y in enumerate((210, 300, 390)):
        pts = []
        for x in range(56, 457, 8):
            pts.append((x, y + 26 * math.sin((x - 56) / 400 * math.pi * 4 + row)))
        line(d, pts, fill=SLATE, width=44)
    # alang-alang
    for cx in (140, 372):
        line(d, [(cx, 210), (cx - 18, 96)], fill=GREEN, width=32)
        line(d, [(cx, 210), (cx + 22, 110)], fill=GREEN, width=32)
        circ(d, cx - 20, 88, 20, fill=TERRA, width=22)
    save(im, "rawa.png")

if __name__ == "__main__":
    for fn in (kastel, kota, ibukota, pelabuhan, bintang, kepungan,
               pasukan, kapal, utusan, gunung, pohon, rawa):
        fn()

# --- revisi QC mata: siluet lebih berani, terbaca di atas wash ---
def kastel2():
    im, d = canvas()
    rect(d, 116, 190, 396, 452)                 # keep tunggal lebar
    battlements(d, 104, 408, 190, n=4, h=52)
    d.pieslice([P(196, 300), P(316, 420)], 180, 360, fill=INK)
    rect(d, 196, 360, 316, 452, fill=INK, outline=INK)
    line(d, [(256, 190), (256, 66)], width=34)
    poly(d, [(256, 66), (356, 92), (256, 122)], fill=TERRA)
    save(im, "kastel.png")

def kepungan2():
    im, d = canvas()
    cx, cy = 330, 256
    for deg in (-60, -30, 0, 30, 60):
        a = math.radians(180 + deg)
        x0, y0 = cx + 235 * math.cos(a), cy + 235 * math.sin(a)
        x1, y1 = cx + 120 * math.cos(a), cy + 120 * math.sin(a)
        line(d, [(x0, y0), (x1, y1)], width=52)
        px, py = -math.sin(a), math.cos(a)
        tip = (cx + 62 * math.cos(a), cy + 62 * math.sin(a))
        poly(d, [tip, (x1 + 38 * px, y1 + 38 * py), (x1 - 38 * px, y1 - 38 * py)], fill=TERRA, width=30)
    save(im, "kepungan.png")

def pelabuhan2():
    im, d = canvas()
    circ(d, 256, 96, 42, fill=CREAM, width=56)
    line(d, [(256, 138), (256, 430)], width=72)
    line(d, [(146, 210), (366, 210)], width=60)
    d.arc([P(86, 210), P(426, 520)], 25, 155, fill=INK, width=72)
    poly(d, [(92, 338), (52, 224), (176, 272)], fill=INK)
    poly(d, [(420, 338), (460, 224), (336, 272)], fill=INK)
    save(im, "pelabuhan.png")

def utusan2():
    im, d = canvas()
    for t in range(0, 100, 5):
        a0 = math.radians(195 - t * 1.75); a1 = math.radians(195 - (t + 3) * 1.75)
        cx, cy, r = 250, 340, 205
        line(d, [(cx + r*math.cos(a0), cy + r*math.sin(a0)),
                 (cx + r*math.cos(a1), cy + r*math.sin(a1))], fill=TERRA, width=52)
    rect(d, 272, 70, 464, 222)
    line(d, [(272, 70), (368, 164), (464, 70)], width=44)
    circ(d, 368, 176, 36, fill=TERRA, width=30)
    circ(d, 66, 398, 36, fill=GOLD, width=34)
    save(im, "utusan.png")

if __name__ == "__main__":
    kastel2(); kepungan2(); pelabuhan2(); utusan2()

def kepungan3():
    # busur perisai + mata tombak pendek menghadap kanan (ke kota)
    im, d = canvas()
    d.arc([P(60, 60), P(452, 452)], 110, 250, fill=INK, width=56)
    cx, cy = 256, 256
    for deg in (-55, -28, 0, 28, 55):
        a = math.radians(180 + deg)
        x1, y1 = cx + 150 * math.cos(a), cy + 150 * math.sin(a)
        px, py = -math.sin(a), math.cos(a)
        tip = (cx + 78 * math.cos(a), cy + 78 * math.sin(a))
        poly(d, [tip, (x1 + 42 * px, y1 + 42 * py), (x1 - 42 * px, y1 - 42 * py)], fill=TERRA, width=30)
    save(im, "kepungan.png")

if __name__ == "__main__":
    kepungan3()
