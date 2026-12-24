#!/usr/bin/env python3
"""movement — model gerak pasukan war 350 km / micro 20 km ep2+.

Perintah Skipper 2026-12-23 21:35-21:36: pindahkan MOVEMENT DAN ANIMASI
SAJA dari loop Ain Jalut acuan Cannae (opus_regenerate_ain_jalut_v3.py,
"Motion v3 Ain Jalut = acuan emas arah gerak") ke engine produksi.
Aset terkunci tidak diganti: modul ini TIDAK menggambar unit, shield,
panah, atau peta sendiri. Blok dan logo dirender fungsi terkunci
micro_dot.wash_dot_block/badge lalu dipindahkan sebagai sprite; panah
digambar resep terkunci war_anim._draw_arrow_gradasi.

Yang diambil dari v3:
- jalur Catmull-Rom berparameter panjang busur (Jalur = Path v3);
- pose murni fungsi waktu, seek(t), tanpa state antar frame;
- kolom: tiap blok mengikuti jalur grup dengan jarak ekor (back), lalu
  menempati slot formasinya; keluaran kaku, morph hanya saat kontak;
- panah digambar dulu, baru blok berjalan, panah pudar saat tiba;
- kontak: grid rapi -> titik organik; rout: titik menyebar sepanjang
  jalur rout dan memudar, panah rout berongga; hasil akhir ditahan.
Yang sengaja TIDAK diambil: rotasi blok mengikuti arah jalan (unit
terkunci tegak lurus kamera 0 derajat, Skipper 2026-12-22 13:45).

DATA (shot war.gerak; semua rute dari data, tidak ada hardcode):
  {"grup": [{"pihak": "<sama dengan encirclement.sektor[].pihak>",
             "rute_frac": [[x,y],...],   # frac frame; tanpa titik akhir,
                                         # ujung = pusat formasi grup
             "mulai": W, "tiba": W, "panah_tipe": "serang"}],
   "panah_sektor": {"mulai": W, "selesai": W},   # opsional
   "kontak": {"titik_frac": [x,y], "mulai": W, "selesai": W,
              "pihak": ["..."]},                 # opsional
   "pecah": [{"pihak": "...", "rute_frac": [[x,y],...],
              "mulai": W, "selesai": W}],        # opsional
   "banjir": {"bentuk": "wash-tak-beraturan",
              "sumber_frac": [x,y],      # tanggul/kanal jebol
              "kamp_frac": [x,y],        # kamp yang dibanjiri
              "poligon_frac": [[x,y],...],  # >=8 titik tak beraturan
              "mulai": W, "selesai": W}} # opsional: air kontak
Kontak banjir (B4-09, Skipper 2026-12-24 07:23; visual diperbaiki
08:02): air wash kebiruan TIDAK beraturan mengikuti terrain/kanal,
mengalir dari sumber tanggul jebol menutupi kamp, tepi gradasi
seperti sea wash; lingkaran/oval geometris DILARANG (terbaca
lingkaran biru, bukan air). Blok pihak yang dibanjiri morph organik
(kontak) lalu rout (pecah). Blok pasukan hanya tampil
bila beraksi di shot itu; garnisun diam dan tidak melakukan
kontak tidak digambar (Skipper 2026-12-24 07:39).
RIG (Skipper 2026-12-23 21:38, "agar move tidak kaku"; UJI, belum
divonis; semua opsional, default mati = gerak lama persis):
  "rig": {"easing": "halus|barisan|kavaleri|berat",
          "ancang_px", "ancang": mundur sedikit sebelum jalan (px, dtk),
          "lepas_px", "lepas": lewat slot sedikit lalu mapan (px, dtk),
          "tunda": jeda berangkat antar blok (dtk),
          "rentang": kolom meregang saat laju, rapat saat berhenti,
          "busur": lengkung menuju slot (frac jarak)}
  grup[].rig menimpa rig shot; grup[].pisah = {"mulai","gabung" (0..1
  bagian perjalanan), "lebar_frac"}: kolom pecah dua lajur, regroup.
  kontak: "desak_px" + "desak_pihak" (ancang, dorong, pantul ke titik),
  "gelombang" (dtk; blok terdekat titik lebih dulu morph), "regroup"
  {"pihak", "mulai", "selesai"} (titik organik kembali ke grid).
  pecah[]: "tunda" (dtk antar blok), "gentar" (goyah sebelum pecah).
  px = pada lebar 1920. Blok selalu kaku dan tegak sebelum kontak:
  "squash" hanya pada JARAK antar blok, tidak pernah pada bentuknya.
W (waktu, detik sejak awal shot) = angka, atau {"kata": "surrounded",
"geser": 0.0}. Kata dicari di teks VO shot: memakai kata_ts bila ada,
selain itu PERKIRAAN proporsi huruf (sama prinsip cues_for).

Blok berkoordinat (war.blocks[] dengan path lon/lat) memakai mesin yang
sama: rute = path, waktu bawaan ketukan war_anim, breaks = pecah,
war.contact = kontak.
"""
import math
import random
import re

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

try:
    from mapstyle import micro_dot as MD
    from mapstyle.war_anim import _chaikin, _draw_arrow_gradasi
except ImportError:  # dipanggil dari dalam mapstyle/
    import micro_dot as MD
    from war_anim import _chaikin, _draw_arrow_gradasi

KOLOM, BARIS = 5, 13          # grid blok terkunci micro_dot
SELA_KOLOM = 1.18             # jarak antarblok dalam kolom, x ukuran blok
TUMBUH_PANAH = 0.8            # detik panah rute tumbuh sebelum blok jalan
PUDAR_PANAH = 0.5             # detik panah rute memudar sesudah tiba
MULAI_SLOT = 0.55             # bagian perjalanan saat blok mulai ke slot
TEPI = (0.035, 0.055)         # ornamen border frame ep2 (frac x, y): blok tak berdiri di atasnya
RIG_BATAS = {"ancang_px": (0, 20), "ancang": (0, 1.0), "lepas_px": (0, 16),
             "lepas": (0, 1.0), "tunda": (0, 0.6), "rentang": (0, 0.6),
             "busur": (0, 0.5)}
# (bagian waktu berakselerasi, bagian mengerem); None = halus() lama
EASING = {"halus": None, "barisan": (.25, .35), "kavaleri": (.15, .30),
          "berat": (.40, .40)}
DESAK_ANCANG, DESAK_PANTUL = 0.55, 0.40   # dtk sebelum/sesudah benturan
TIPE_PANAH = ("serang", "flank", "mundur", "rout", "tembakan")


# ---------------------------------------------------------------- waktu
def jepit(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def halus(u):
    u = jepit(u)
    return u * u * (3 - 2 * u)


def laju(t, t0, t1):
    """0..1 linear antara t0 dan t1; t1<=t0 = langkah."""
    if t1 <= t0:
        return 1.0 if t >= t1 else 0.0
    return jepit((t - t0) / (t1 - t0))


def kurva(nama, u):
    """Progres 0..1. Selain halus: akselerasi - laju tetap - rem, dengan
    kecepatan kontinu dan nol di kedua ujung (barisan punya massa)."""
    ab = EASING[nama]
    if ab is None:
        return halus(u)
    a, b = ab
    u = jepit(u)

    def luas(x):   # integral smoothstep 0..x
        return x ** 3 - x ** 4 / 2
    n = 1 - (a + b) / 2
    s = a * luas(min(u, a) / a) + max(0.0, min(u, 1 - b) - a)
    if u > 1 - b:
        s += b * (0.5 - luas((1 - u) / b))
    return s / n


def ancang_ancang(t, t0, dur):
    """0..1..0: mundur memuncak sebelum t0, lepas sesaat sesudahnya."""
    if dur <= 0:
        return 0.0
    u = (t - (t0 - dur)) / (dur * 1.6)
    return math.sin(math.pi * u) ** 2 if 0 < u < 1 else 0.0


def lepasan(t, t1, dur):
    """-1..0..+1..0: tertinggal sebelum t1, lewat slot sesudahnya, nol
    tepat di t1 +- dur. Ganjil terhadap t1, jadi kecepatan kontinu dan
    blok melintasi slot saat bergerak, bukan berhenti lalu melompat."""
    if dur <= 0:
        return 0.0
    u = (t - t1) / dur
    if abs(u) >= 1:
        return 0.0
    return math.sin(math.pi * u) * math.cos(math.pi * u / 2) ** 2 / 0.6495


def waktu_kata(teks, durasi, kata, kata_ts=None):
    """(detik kata mulai diucapkan, sumber). kata boleh frasa.

    kata_ts: [{"kata"/"word": ..., "t"/"start"/"mulai": detik}, ...]."""
    def norm(s):
        return re.findall(r"[a-z0-9]+", str(s).lower().replace("'", "")
                          .replace("\u2019", ""))
    cari = norm(kata)
    if not cari:
        raise ValueError("waktu gerak: kata kosong")

    def posisi(token):
        for i in range(len(token) - len(cari) + 1):
            if token[i:i + len(cari)] == cari:
                return i
        return None
    if kata_ts:
        token, waktu = [], []
        for k in kata_ts:
            ts = next((k[n] for n in ("t", "start", "mulai") if n in k), None)
            for w in norm(k.get("kata", k.get("word", ""))):
                token.append(w)
                waktu.append(ts)
        i = posisi(token)
        if i is not None and waktu[i] is not None:
            return float(waktu[i]), "kata_ts"
    kata_vo = str(teks).split()
    token, awal, n = [], [], 0
    for w in kata_vo:
        for x in norm(w):
            token.append(x)
            awal.append(n)
        n += len(w) + 1
    i = posisi(token)
    if i is None:
        raise ValueError("waktu gerak: kata %r tidak ada di VO %r"
                         % (kata, teks))
    return float(durasi) * awal[i] / max(1, n - 1), "PERKIRAAN"


# ---------------------------------------------------------------- jalur
class Jalur:
    """Catmull-Rom berparameter panjang busur (Path v3)."""

    def __init__(self, titik, n=18):
        P = [tuple(map(float, p)) for p in titik]
        if len(P) < 2:
            raise ValueError("rute gerak butuh minimal 2 titik")
        out = []
        for i in range(len(P) - 1):
            p0, p1 = P[max(0, i - 1)], P[i]
            p2, p3 = P[i + 1], P[min(len(P) - 1, i + 2)]
            for j in range(n):
                t = j / n
                out.append(tuple(
                    0.5 * (2 * p1[k] + (p2[k] - p0[k]) * t
                           + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t * t
                           + (3 * p1[k] - p0[k] - 3 * p2[k] + p3[k]) * t ** 3)
                    for k in (0, 1)))
        out.append(P[-1])
        self.titik = np.asarray(out, float)
        self.cum = np.r_[0, np.cumsum(np.hypot(*np.diff(self.titik, axis=0).T))]
        self.panjang = float(self.cum[-1])
        if self.panjang <= 0:
            raise ValueError("rute gerak panjangnya nol")

    def di(self, s):
        """(x, y, arah) pada busur s; ekstrapolasi lurus di luar ujung."""
        T, c = self.titik, self.cum
        i = int(np.clip(np.searchsorted(c, s, side="right") - 1, 0, len(c) - 2))
        d = c[i + 1] - c[i]
        a, b = T[i], T[i + 1]
        f = (s - c[i]) / d if d > 0 else 0.0
        q = a + (b - a) * f
        return float(q[0]), float(q[1]), math.atan2(b[1] - a[1], b[0] - a[0])


def potong(P, frac):
    """Verteks polyline P sampai frac panjang busur + titik ujungnya.
    frac 1 = P apa adanya, jadi panah penuh identik panah terkunci."""
    P = np.asarray(P, float)
    if frac >= 1:
        return P
    c = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    s = max(0.0, frac) * c[-1]
    ujung = np.array([np.interp(s, c, P[:, 0]), np.interp(s, c, P[:, 1])])
    Q = np.vstack([P[c < s], ujung])
    if len(Q) < 3 and s > 0:
        Q = P[0] + (ujung - P[0]) * np.linspace(0, 1, 4)[:, None]
    return Q


# ---------------------------------------------------------------- sprite
def _angkat(gambar, ukuran, kotak):
    """Sprite RGBA dari fungsi gambar terkunci, tanpa mengubahnya:
    gambar di atas hitam dan putih, alfa = 1 - selisihnya."""
    out = []
    for latar in (0, 255):
        im = Image.new("RGBA", ukuran, (latar,) * 3 + (255,))
        gambar(im)
        out.append(np.asarray(im.crop(kotak).convert("RGB"), np.float32))
    hitam, putih = out
    a = np.clip(1 - (putih - hitam).mean(2) / 255.0, 0, 1)
    rgb = np.where(a[..., None] > 0, hitam / np.maximum(a, 1e-3)[..., None], 0)
    arr = np.dstack([np.clip(rgb, 0, 255), a * 255]).round().astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


class Blok:
    """Sprite satu blok terkunci pada slot akhirnya + keping per titik."""

    def __init__(self, u, ukuran):
        self.u = u
        m = 40 + int(u["bw"])  # ruang badge/shield di pojok
        cx, cy = int(round(u["cx"])), int(round(u["cy"]))
        bw, bh = int(round(u["bw"])), int(round(u["bh"]))
        # kanvas digeser kelipatan utuh supaya kecil; seed titik memakai
        # cx,cy asli, jadi wash_dot_block dipanggil di koordinat asli.
        self.kotak = (max(0, cx - bw // 2 - m), max(0, cy - bh // 2 - m),
                      min(ukuran[0], cx + bw // 2 + m),
                      min(ukuran[1], cy + bh // 2 + m))
        kw = dict(bw=u["bw"], bh=u["bh"], seed=u["seed"],
                  skala_logo=u["skala_logo"])
        self.utuh = _angkat(
            lambda im: MD.wash_dot_block(im, u["cx"], u["cy"], u["warna"],
                                         unit=u["unit"], leader=u["leader"],
                                         **kw), ukuran, self.kotak)
        self._keping = None
        self._ukuran, self._kw = ukuran, kw
        self._bbox = (cx, cy, bw, bh)

    def keping(self):
        """Sprite tanpa logo dipotong per sel grid 5x13 + sprite logo.
        Titik tetap piksel blok terkunci; hanya posisinya yang bergeser."""
        if self._keping is None:
            u, (cx, cy, bw, bh) = self.u, self._bbox
            polos = _angkat(
                lambda im: MD.wash_dot_block(im, u["cx"], u["cy"], u["warna"],
                                             unit=None, leader=False,
                                             **self._kw),
                self._ukuran, self.kotak)
            logo = _angkat(
                lambda im: MD.badge(ImageDraw.Draw(im), cx - bw // 2,
                                    cy - bh // 2, bw, tuple(u["warna"]),
                                    u["unit"], u["leader"],
                                    skala=u["skala_logo"]),
                self._ukuran, self.kotak)
            ox, oy = self.kotak[:2]
            kiri, atas = cx - bw // 2 - ox, cy - bh // 2 - oy
            xs = [kiri + 5 + c * (bw - 10) / (KOLOM - 1) for c in range(KOLOM)]
            ys = [atas + 6 + r * (bh - 12) / (BARIS - 1) for r in range(BARIS)]

            def batas(v, maks):
                t = [(a + b) / 2 for a, b in zip(v, v[1:])]
                return [0] + [int(round(q)) for q in t] + [maks]
            bx, by = batas(xs, polos.width), batas(ys, polos.height)
            rng = random.Random(u["seed"] * 7919 + 13)
            titik = []
            for r in range(BARIS):
                for c in range(KOLOM):
                    kot = (bx[c], by[r], bx[c + 1], by[r + 1])
                    im = polos.crop(kot)
                    isi = im.getbbox()
                    if not isi:
                        continue
                    titik.append(dict(
                        im=im.crop(isi), x=kot[0] + isi[0], y=kot[1] + isi[1],
                        du=c / (KOLOM - 1) - .5, dv=r / (BARIS - 1) - .5,
                        jx=rng.gauss(0, .5), jy=rng.gauss(0, .5),
                        fase=rng.uniform(0, math.tau),
                        cepat=rng.uniform(.75, 1.25),
                        lat=rng.uniform(-1, 1), tunda=rng.uniform(0, .22)))
            self._keping = (titik, logo)
        return self._keping


def _tempel(kanvas, im, x, y, alpha=1.0):
    """alpha_composite yang aman di tepi kanvas."""
    if alpha <= 0.01:
        return
    x, y = int(round(x)), int(round(y))
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(kanvas.width, x + im.width), min(kanvas.height, y + im.height)
    if x1 <= x0 or y1 <= y0:
        return
    if (x0, y0, x1, y1) != (x, y, x + im.width, y + im.height):
        im = im.crop((x0 - x, y0 - y, x1 - x, y1 - y))
    if alpha < 1:
        im = im.copy()
        im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    kanvas.alpha_composite(im, (x0, y0))


def gambar_panah(kanvas, P, warna, tipe, frac, lebar=1.0, pudar=1.0):
    """Panah gradasi A terkunci (micro_dot.draw_arrow_gradasi_a) yang
    tumbuh: verteks sama, kanvas dipotong ke sekitar panah saja."""
    if frac <= 0.02 or pudar <= 0.01:
        return
    S = 2
    Q = potong(P, frac)
    if len(Q) < 3:
        return
    m = int(48 * lebar) + 8
    x0 = max(0, int(Q[:, 0].min()) - m)
    y0 = max(0, int(Q[:, 1].min()) - m)
    x1 = min(kanvas.width, int(Q[:, 0].max()) + m)
    y1 = min(kanvas.height, int(Q[:, 1].max()) + m)
    if x1 <= x0 or y1 <= y0:
        return
    lay = Image.new("RGBA", ((x1 - x0) * S, (y1 - y0) * S), (0, 0, 0, 0))
    fill = tuple(warna)
    _draw_arrow_gradasi(ImageDraw.Draw(lay), (Q - [x0, y0]) * S, 1.0, fill,
                        tuple(int(c * 0.5) for c in fill), pudar, tipe, S,
                        lebar=lebar)
    kanvas.alpha_composite(lay.resize((x1 - x0, y1 - y0), Image.LANCZOS),
                           (x0, y0))


# ---------------------------------------------------------------- spec
def ada_gerak(war):
    """Shot generatif ini punya data gerak?"""
    war = war or {}
    return bool((war.get("gerak") or {}).get("grup")) or any(
        b.get("path") and "lon" in b for b in war.get("blocks") or [])


def _periksa_rig(r, nama):
    if r is None:
        return []
    if not isinstance(r, dict):
        return [nama + ": harus objek"]
    galat = []
    for k, v in r.items():
        if k == "easing":
            if v not in EASING:
                galat.append("%s.easing %r bukan %s"
                             % (nama, v, "|".join(EASING)))
        elif k in RIG_BATAS:
            galat += _angka(v, *RIG_BATAS[k], "%s.%s" % (nama, k))
        elif k not in ("catatan", "status"):
            galat.append("%s.%s tidak dikenal" % (nama, k))
    for px, dtk in (("ancang_px", "ancang"), ("lepas_px", "lepas")):
        if not galat and bool(r.get(px)) != bool(r.get(dtk)):
            galat.append("%s: %s dan %s harus diisi berpasangan"
                         % (nama, px, dtk))
    return galat


def _angka(v, a, b, nama):
    if isinstance(v, bool) or not isinstance(v, (int, float)) \
            or not a <= v <= b:
        return ["%s %r di luar %g-%g" % (nama, v, a, b)]
    return []


def periksa(war, teks, durasi, kata_ts=None):
    """Daftar galat data war.gerak (kosong = sah). Dipakai preflight."""
    g = (war or {}).get("gerak")
    if not g:
        return []
    galat = []
    sektor = {str(s.get("pihak")): s for s in
              ((war.get("encirclement") or {}).get("sektor") or [])}
    site = war.get("site_px_frac") or (0.5, 0.5)

    def w(nilai, nama):
        try:
            return _waktu(nilai, teks, durasi, kata_ts)[0]
        except (ValueError, TypeError, KeyError) as e:
            galat.append("%s: %s" % (nama, e))
            return None

    def rentang(d, a, b, nama):
        t0, t1 = w(d.get(a), nama + "." + a), w(d.get(b), nama + "." + b)
        if t0 is not None and t1 is not None:
            if t1 <= t0:
                galat.append("%s: %s (%.2f) harus sesudah %s (%.2f)"
                             % (nama, b, t1, a, t0))
            if durasi and (t0 < 0 or t1 > float(durasi) + 0.01):
                galat.append("%s: %.2f-%.2f di luar durasi shot %.2f"
                             % (nama, t0, t1, float(durasi)))

    def rute(d, nama):
        r = d.get("rute_frac") or []
        if not r or not all(len(p) == 2 and all(-.1 <= float(v) <= 1.1
                                                for v in p) for p in r):
            galat.append(nama + ": rute_frac wajib [[x,y],...] frac frame")
            return None
        return r
    if not g.get("grup"):
        galat.append("gerak tanpa grup")
    galat += _periksa_rig(g.get("rig"), "gerak.rig")
    rig0 = g["rig"] if isinstance(g.get("rig"), dict) else {}
    tiba = {}   # pihak -> detik blok benar-benar mapan (tiba + lepas)
    for d in g.get("grup") or []:
        p = str(d.get("pihak"))
        nama = "gerak.grup[%s]" % p
        s = sektor.get(p)
        if not s or not s.get("pos_frac"):
            galat.append(nama + ": pihak tidak ada di encirclement.sektor "
                         "ber-pos_frac")
        if "schematic" not in str(d.get("catatan", "")).lower() \
                and not d.get("sumber"):
            galat.append(nama + ": wajib sumber rute, atau catatan "
                         "'[BELUM VERIFIED] schematic'")
        if d.get("panah_tipe", "serang") not in TIPE_PANAH:
            galat.append("%s: panah_tipe %r bukan %s"
                         % (nama, d.get("panah_tipe"), "|".join(TIPE_PANAH)))
        r = rute(d, nama)
        for kunci, (sumbu, tanda, wajib) in MD.ARAH_PASUKAN.items():
            if r and kunci in p.lower():
                k = 0 if sumbu == "lon" else 1
                selisih = (float(r[0][k]) - float(site[k])) * (
                    tanda if k == 0 else -tanda)
                if selisih <= 0:
                    galat.append("%s: rute mulai dari sisi yang salah; "
                                 "wajib %s" % (nama, wajib))
        rentang(d, "mulai", "tiba", nama)
        gr = _periksa_rig(d.get("rig"), nama + ".rig")
        rig = dict(rig0, **(d.get("rig") or {})) if not gr else {}
        if not gr and d.get("rig"):   # gabungan juga harus berpasangan
            gr = _periksa_rig(rig, nama + ".rig gabungan")
        galat += gr
        try:
            tiba[p] = _waktu(d.get("tiba"), teks, durasi, kata_ts)[0]
        except (ValueError, TypeError, KeyError):
            pass    # sudah dilaporkan rentang()
        if not gr and p in tiba and not _periksa_rig(rig, ""):
            tiba[p] += rig.get("lepas", 0)
            if durasi and tiba[p] > float(durasi) + 0.01:
                galat.append("%s: tiba + lepas %.2f di luar durasi shot %.2f"
                             % (nama, tiba[p], float(durasi)))
        ps = d.get("pisah")
        if ps is not None:
            e = [] if isinstance(ps, dict) else [nama + ".pisah: harus objek"]
            for k, a, b in () if e else (("mulai", 0, 1), ("gabung", 0, 1),
                            ("lebar_frac", 0.01, 0.2)):
                e += _angka(ps.get(k), a, b, "%s.pisah.%s" % (nama, k))
            if not e and ps["gabung"] - ps["mulai"] < 0.3:
                e.append(nama + ".pisah: gabung minimal 0.3 sesudah mulai")
            if not e and s and len(s.get("pos_frac") or []) < 2:
                e.append(nama + ".pisah: butuh minimal 2 blok")
            galat += e
    if g.get("panah_sektor"):
        rentang(g["panah_sektor"], "mulai", "selesai", "gerak.panah_sektor")
    if g.get("kontak"):
        rentang(g["kontak"], "mulai", "selesai", "gerak.kontak")
        if not g["kontak"].get("titik_frac"):
            galat.append("gerak.kontak: titik_frac wajib")
        kk = g["kontak"]
        rg = kk.get("regroup")
        for p in (list(kk.get("pihak") or []) + list(kk.get("desak_pihak") or [])
                  + list((rg or {}).get("pihak") or [])):
            if p not in sektor:
                galat.append("gerak.kontak: pihak %r tidak dikenal" % p)
        galat += _angka(kk.get("desak_px", 0), 0, 120, "gerak.kontak.desak_px")
        galat += _angka(kk.get("gelombang", 0), 0, 1.5, "gerak.kontak.gelombang")
        k0 = k1 = None
        try:
            k0 = _waktu(kk.get("mulai"), teks, durasi, kata_ts)[0]
            k1 = _waktu(kk.get("selesai"), teks, durasi, kata_ts)[0]
        except (ValueError, TypeError, KeyError):
            pass
        if kk.get("desak_px") and k0 is not None:
            for p in kk.get("desak_pihak") or kk.get("pihak") or sektor:
                if tiba.get(p, 0) > k0 - DESAK_ANCANG + 0.01:
                    galat.append("gerak.kontak: %s belum mapan (%.2f) saat "
                                 "ancang desak (%.2f)"
                                 % (p, tiba[p], k0 - DESAK_ANCANG))
        if rg:
            rentang(rg, "mulai", "selesai", "gerak.kontak.regroup")
            if not rg.get("pihak"):
                galat.append("gerak.kontak.regroup: pihak wajib")
            pecah = {d.get("pihak") for d in g.get("pecah") or []}
            for p in rg.get("pihak") or []:
                if p in pecah:
                    galat.append("gerak.kontak.regroup: %s pecah, tidak bisa "
                                 "regroup" % p)
            r0 = w(rg.get("mulai"), "gerak.kontak.regroup.mulai")
            if None not in (r0, k1) and r0 < k1 + (kk.get("gelombang") or 0):
                galat.append("gerak.kontak.regroup: mulai sebelum kontak selesai")
    if g.get("banjir"):
        bj = g["banjir"]
        rentang(bj, "mulai", "selesai", "gerak.banjir")
        if bj.get("pusat_frac") or bj.get("radius_frac"):
            galat.append("gerak.banjir: pusat_frac/radius_frac = "
                         "lingkaran/oval geometris, DILARANG; banjir "
                         "wajib wash tak beraturan dari sumber_frac "
                         "ke kamp_frac dengan poligon_frac "
                         "(Skipper 2026-12-24 08:02)")
        _pol = bj.get("poligon_frac") or []
        if bj.get("bentuk") != "wash-tak-beraturan" \
                or not bj.get("sumber_frac") or not bj.get("kamp_frac") \
                or len(_pol) < 8:
            galat.append("gerak.banjir: wajib bentuk "
                         "'wash-tak-beraturan' + sumber_frac "
                         "(tanggul/kanal jebol) + kamp_frac + "
                         "poligon_frac >=8 titik")
        else:
            _cx = sum(float(q[0]) for q in _pol) / len(_pol)
            _cy = sum(float(q[1]) for q in _pol) / len(_pol)
            _r = [math.hypot(float(q[0]) - _cx,
                             (float(q[1]) - _cy) * 1080 / 1920)
                  for q in _pol]
            _mr = sum(_r) / len(_r)
            _sd = (sum((v - _mr) ** 2 for v in _r) / len(_r)) ** .5
            if _mr <= 0 or _sd / _mr < 0.12:
                galat.append("gerak.banjir: poligon terlalu teratur "
                             "(simpangan radius %.2f < 0,12): terbaca "
                             "lingkaran/oval, bukan air mengikuti "
                             "terrain" % (_sd / _mr if _mr else 0))
        if not g.get("kontak"):
            galat.append("gerak.banjir: banjir adalah kontak, wajib "
                         "gerak.kontak (air tanpa kontak = karangan)")
    for d in g.get("pecah") or []:
        nama = "gerak.pecah[%s]" % d.get("pihak")
        if d.get("pihak") not in sektor:
            galat.append(nama + ": pihak tidak dikenal")
        if not g.get("kontak"):
            galat.append(nama + ": pecah hanya sesudah kontak")
        rute(d, nama)
        rentang(d, "mulai", "selesai", nama)
        galat += _angka(d.get("tunda", 0), 0, 0.6, nama + ".tunda")
        galat += _angka(d.get("gentar", 0), 0, 1, nama + ".gentar")
    return galat


def gambar_banjir_wash(im, poligon, sumber, u, skala=1.0, seed=1258):
    """Air banjir war/micro: wash kebiruan tak beraturan mengikuti
    terrain/kanal, mengalir dari sumber (tanggul jebol) menutupi
    poligon kamp; tepi gradasi + pooling seperti sea wash terkunci.
    Lingkaran/oval geometris dilarang (Skipper 2026-12-24 08:02:
    lingkaran biru B4-09 terbaca geometri, bukan air membanjiri
    kamp). u 0..1 = muka air maju dari sumber ke ujung poligon."""
    if u <= 0 or len(poligon) < 3:
        return
    sx, sy = sumber
    f = 0.12 + 0.88 * u
    pts = [(sx + (x - sx) * f, sy + (y - sy) * f) for x, y in poligon]
    mask = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(mask)
    d.polygon(pts, fill=255)
    # lidah air dari sumber ke lekuk poligon (aliran kanal -> dataran)
    for i in range(0, len(pts), 2):
        x, y = pts[i]
        for k in range(9):
            a, b = k / 9, (k + 1) / 9
            d.line([sx + (x - sx) * a, sy + (y - sy) * a,
                    sx + (x - sx) * b, sy + (y - sy) * b],
                   fill=200, width=max(2, int((26 - 18 * a) * skala)))
    # pooling tepi: scallop tak beraturan sepanjang keliling
    rng = random.Random(seed)
    for i in range(len(pts)):
        x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % len(pts)]
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) / (34 * skala)))
        for k in range(n):
            q = (k + rng.uniform(.15, .85)) / n
            cx, cy = x0 + (x1 - x0) * q, y0 + (y1 - y0) * q
            r = rng.uniform(14, 44) * skala
            d.ellipse([cx - r, cy - r * rng.uniform(.45, .8),
                       cx + r, cy + r * rng.uniform(.45, .8)], fill=255)
    blur = max(2.0, 10 * skala)
    mask = mask.filter(ImageFilter.GaussianBlur(blur))
    lay = Image.new("RGBA", im.size, (86, 140, 190, 0))
    lay.putalpha(mask.point(lambda v: int(v * 0.62 * u)))
    im.alpha_composite(lay)
    inti = mask.point(lambda v: 255 if v > 185 else 0).filter(
        ImageFilter.GaussianBlur(blur * 1.4))
    lay2 = Image.new("RGBA", im.size, (52, 108, 172, 0))
    lay2.putalpha(inti.point(lambda v: int(v * 0.34 * u)))
    im.alpha_composite(lay2)
    # buih tepi terang tipis mengikuti muka air, bukan garis oval
    tepi = ImageChops.subtract(
        mask.filter(ImageFilter.MaxFilter(max(3, int(9 * skala)) | 1)),
        mask.filter(ImageFilter.MinFilter(max(3, int(9 * skala)) | 1)))
    lay3 = Image.new("RGBA", im.size, (228, 242, 248, 0))
    lay3.putalpha(tepi.point(lambda v: int(v * 0.38 * u)))
    im.alpha_composite(lay3)


def _waktu(nilai, teks, durasi, kata_ts=None):
    if isinstance(nilai, bool) or nilai is None:
        raise ValueError("waktu belum diisi (detik atau {kata})")
    if isinstance(nilai, (int, float)):
        return float(nilai), "detik"
    t, sumber = waktu_kata(teks, durasi, nilai["kata"], kata_ts)
    return t + float(nilai.get("geser", 0.0)), sumber


class Gerak:
    """Adegan gerak satu shot. bingkai(t) murni fungsi t (seek).

    lapis: dict(base RGB, atas_panah RGBA|None, names RGBA) resolusi
    kanvas peta; units/arrows: daftar terkunci dari _render_generatif
    (posisi akhir px kanvas); war: data shot; teks/durasi: VO shot."""

    def __init__(self, lapis, units, arrows, war, teks, durasi,
                 kata_ts=None, proj=None):
        self.lapis = lapis
        self.base = lapis["base"].convert("RGBA")
        self.W, self.H = self.base.size
        self.skala = self.W / 1920.0
        self.blok = [Blok(u, self.base.size) for u in units]
        self.waktu_log = {}
        g = dict((war or {}).get("gerak") or {})

        def w(nilai, nama):
            t, sumber = _waktu(nilai, teks, durasi, kata_ts)
            self.waktu_log[nama] = (round(t, 3), sumber)
            return t

        def px(rute):
            return [(float(x) * self.W, float(y) * self.H) for x, y in rute]
        self.jalan = [None] * len(units)
        self.panah_rute = []
        self.panah_akhir = [dict(a, P=_chaikin([list(p) for p in a["pts"]], 2),
                                 t0=None, t1=None) for a in arrows]
        self.kontak, self.pecah = None, {}
        for d in g.get("grup") or []:
            anggota = [i for i, u in enumerate(units)
                       if u.get("pihak") == d["pihak"]]
            if not anggota:
                raise ValueError("gerak: pihak %r tidak punya blok"
                                 % d["pihak"])
            t0 = w(d["mulai"], "%s mulai" % d["pihak"])
            t1 = w(d["tiba"], "%s tiba" % d["pihak"])
            pusat = np.mean([(units[i]["cx"], units[i]["cy"])
                             for i in anggota], axis=0)
            J = Jalur(px(d["rute_frac"]) + [tuple(pusat)])
            self._kolom(J, anggota, units, t0, t1,
                        dict(g.get("rig") or {}, **(d.get("rig") or {})),
                        d.get("pisah"))
            u0 = units[anggota[0]]
            self.panah_rute.append(dict(
                P=J.titik, warna=u0["warna"], tipe=d.get("panah_tipe", "serang"),
                lebar=float(d.get("panah_lebar") or u0.get("lebar_panah", 1.6)),
                t0=t0 - TUMBUH_PANAH, t1=t0, p0=t1 - PUDAR_PANAH, p1=t1))
        if self.panah_rute:
            ps = g.get("panah_sektor")
            tiba = max(a["p1"] for a in self.panah_rute)
            a0 = w(ps["mulai"], "panah_sektor mulai") if ps else tiba
            a1 = w(ps["selesai"], "panah_sektor selesai") if ps else tiba + 0.7
            for a in self.panah_akhir:
                a["t0"], a["t1"] = a0, a1
        if g.get("kontak"):
            k = g["kontak"]
            self.kontak = dict(
                titik=px([k["titik_frac"]])[0],
                t0=w(k["mulai"], "kontak mulai"),
                t1=w(k["selesai"], "kontak selesai"),
                pihak=set(k.get("pihak") or [u.get("pihak") for u in units]))
            self._rig_kontak(k, units, w)
            for x in self.panah_akhir:   # kunci panah: memudar saat kontak
                x.update(p0=self.kontak["t0"], p1=self.kontak["t0"] + PUDAR_PANAH)
        for d in g.get("pecah") or []:
            self._pecah([i for i, u in enumerate(units)
                         if u.get("pihak") == d["pihak"]], units,
                        px(d["rute_frac"]),
                        w(d["mulai"], "%s pecah" % d["pihak"]),
                        w(d["selesai"], "%s pecah selesai" % d["pihak"]),
                        tunda=float(d.get("tunda") or 0),
                        gentar=float(d.get("gentar") or 0))
        self.banjir = None
        if g.get("banjir"):
            bj = g["banjir"]
            self.banjir = dict(
                sumber=px([bj["sumber_frac"]])[0],
                kamp=px([bj["kamp_frac"]])[0],
                poligon=px(bj["poligon_frac"]),
                t0=w(bj["mulai"], "banjir mulai"),
                t1=w(bj["selesai"], "banjir selesai"))
        self._dari_blocks(units, war or {}, proj)
        akhir = [j["t1"] + j.get("lepas", 0) for j in self.jalan if j]
        akhir += [a["p1"] for a in self.panah_rute]
        akhir += [a["t1"] for a in self.panah_akhir if a["t1"] is not None]
        # tanpa kontak/pecah, akhir gerak = frame statis terkunci
        self.t_akhir = max(akhir) if akhir else 0.0
        self.berakhir_statis = (not self.kontak and not self.pecah and not any(
            a.get("p0") is not None for a in self.panah_akhir))

    # -- penyusunan
    def _kolom(self, J, anggota, units, t0, t1, rig=None, pisah=None):
        """Kolom barisan di jalur grup: urutan depan-belakang mengikuti
        jarak slot ke arah datang, jarak antarblok mengikuti ukurannya."""
        _, _, h = J.di(J.panjang)
        c, s = math.cos(h), math.sin(h)
        urut = sorted(anggota, key=lambda i: -(units[i]["cx"] * c
                                               + units[i]["cy"] * s))
        _, _, h0 = J.di(0)
        jarak = SELA_KOLOM * max(
            min(units[i]["bw"] / max(abs(math.cos(h0)), 1e-6),
                units[i]["bh"] / max(abs(math.sin(h0)), 1e-6))
            for i in anggota)
        for k, i in enumerate(urut):
            self.jalan[i] = dict(J=J, ekor=k * jarak, t0=t0, t1=t1)
        if rig or pisah:
            self._rig_kolom(J, urut, units, t0, t1, rig or {}, pisah)

    def _rig_kolom(self, J, urut, units, t0, t1, rig, pisah):
        """Parameter rig per blok. Waktu grup tidak bergeser: kepala
        berangkat di t0 dan blok terakhir tiba di t1 (terikat kata VO)."""
        n = len(urut)
        tunda = min(float(rig.get("tunda") or 0), .35 * (t1 - t0) / max(1, n - 1))
        hx, hy = J.di(0)[2], J.di(J.panjang)[2]
        for k, i in enumerate(urut):
            u, j = units[i], self.jalan[i]
            slot = np.array([u["cx"], u["cy"]], float)
            j.update(t0=t0 + k * tunda, t1=t1 - (n - 1 - k) * tunda,
                     easing=rig.get("easing", "halus"),
                     rentang=float(rig.get("rentang") or 0))
            # sisi busur/lajur: ke arah slot terhadap poros datang
            ujung = np.array(J.di(J.panjang)[:2])
            kanan = np.array([-math.sin(hy), math.cos(hy)])
            sisi = 1.0 if float((slot - ujung) @ kanan) >= 0 else -1.0
            j["busur"] = float(rig.get("busur") or 0) * sisi
            if pisah:
                j["pisah"] = (float(pisah["mulai"]), float(pisah["gabung"]),
                              float(pisah["lebar_frac"]) * self.W
                              * (1 if k % 2 == 0 else -1))
            if rig.get("ancang_px"):
                j["ancang"] = float(rig["ancang"])
                j["v_ancang"] = -float(rig["ancang_px"]) * self.skala * np.array(
                    [math.cos(hx), math.sin(hx)])
            if rig.get("lepas_px"):
                a = np.array(self._dasar(i, j["t1"] - .15 * (j["t1"] - j["t0"])))
                v = slot - a
                j["lepas"] = float(rig["lepas"])
                j["v_lepas"] = v / (np.hypot(*v) + 1e-9) * float(
                    rig["lepas_px"]) * self.skala

    def _rig_kontak(self, k, units, w):
        """Desak, gelombang morph, dan regroup sesudah kontak."""
        K = self.kontak
        titik = np.array(K["titik"], float)
        ikut = [i for i, u in enumerate(units) if u.get("pihak") in K["pihak"]]
        jauh = {i: float(np.hypot(units[i]["cx"] - titik[0],
                                  units[i]["cy"] - titik[1])) for i in ikut}
        a, b = (min(jauh.values()), max(jauh.values())) if jauh else (0, 0)
        g = float(k.get("gelombang") or 0)
        K["tunda"] = {i: g * (d - a) / (b - a) if b > a else 0.0
                      for i, d in jauh.items()}
        K["desak"] = {}
        px = float(k.get("desak_px") or 0) * self.skala
        for i in ikut if px else []:
            if units[i].get("pihak") in set(k.get("desak_pihak") or K["pihak"]):
                v = titik - [units[i]["cx"], units[i]["cy"]]
                # paling jauh 45% jarak: dua pihak tidak saling menembus
                K["desak"][i] = v / (jauh[i] + 1e-9) * min(px, .45 * jauh[i])
        K["regroup"] = None
        if k.get("regroup"):
            r = k["regroup"]
            K["regroup"] = (set(r["pihak"]), w(r["mulai"], "regroup mulai"),
                            w(r["selesai"], "regroup selesai"))

    def _pecah(self, anggota, units, rute, t0, t1, panah=True, tunda=0.0,
               gentar=0.0):
        if tunda and self.kontak:   # blok terdekat titik kontak pecah dulu
            tx, ty = self.kontak["titik"]
            anggota = sorted(anggota, key=lambda i: math.hypot(
                units[i]["cx"] - tx, units[i]["cy"] - ty))
            tunda = min(tunda, .35 * (t1 - t0) / max(1, len(anggota) - 1))
        for k, i in enumerate(anggota):
            u = units[i]
            self.pecah[i] = dict(J=Jalur([(u["cx"], u["cy"])] + list(rute)),
                                 t0=t0 + k * tunda, t1=t1, gentar=gentar)
        if anggota and panah:
            u = units[anggota[0]]
            pusat = np.mean([(units[i]["cx"], units[i]["cy"])
                             for i in anggota], axis=0)
            self.panah_rute.append(dict(
                P=Jalur([tuple(pusat)] + list(rute)).titik, warna=u["warna"],
                tipe="rout", lebar=u.get("lebar_panah", 1.6),
                t0=t0 - 0.4, t1=t0 + 0.2, p0=t1 - PUDAR_PANAH, p1=t1))

    def _dari_blocks(self, units, war, proj):
        """war.blocks[].path lon/lat: ketukan bawaan war_anim (T0=1)."""
        ada = [(i, u["blok"]) for i, u in enumerate(units)
               if (u.get("blok") or {}).get("path")]
        if not ada:
            return
        if proj is None:
            raise ValueError("gerak blocks.path butuh proj lon/lat")
        for k, (i, b) in enumerate(ada):
            J = Jalur([proj(float(a), float(o)) for a, o in b["path"]]
                      + [(units[i]["cx"], units[i]["cy"])])
            self.jalan[i] = dict(J=J, ekor=0.0, t0=2.0 + 0.07 * k, t1=4.0)
        for a in self.panah_akhir:   # panah blok: tumbuh, pudar saat X
            a.update(t0=1.0, t1=2.0, p0=4.2, p1=4.7)
        c = war.get("contact")
        if c:
            titik = proj(float(c["lon"]), float(c["lat"]))
            self.kontak = dict(titik=titik, t0=4.0, t1=4.8,
                               pihak={u.get("pihak") for u in units})
            for i, b in ada:
                if not b.get("breaks"):
                    continue
                u = units[i]
                v = np.array([u["cx"] - titik[0], u["cy"] - titik[1]])
                v = v / (np.hypot(*v) + 1e-9) * 3 * u["bh"]
                self._pecah([i], units, [(u["cx"] + v[0], u["cy"] + v[1])],
                            4.8, 6.4, panah=False)  # tanpa rute = tanpa panah

    # -- seek
    def pose(self, i, t):
        """Pusat blok i pada t (px kanvas): jalan + ancang-ancang +
        follow-through + desak kontak."""
        x, y = self._dasar(i, t)
        j = self.jalan[i] or {}
        if "v_ancang" in j:
            f = ancang_ancang(t, j["t0"], j["ancang"])
            x, y = x + f * j["v_ancang"][0], y + f * j["v_ancang"][1]
        if "v_lepas" in j:
            f = lepasan(t, j["t1"], j["lepas"])
            x, y = x + f * j["v_lepas"][0], y + f * j["v_lepas"][1]
        v = ((self.kontak or {}).get("desak") or {}).get(i)
        if v is not None:
            f = self._desak(i, t)
            x, y = x + f * v[0], y + f * v[1]
        return float(x), float(y)

    def _desak(self, i, t):
        """Ancang -> dorong (makin cepat, membentur di t0) -> pantul ->
        tahan; kembali ke slot hanya bila regroup."""
        t0 = self.kontak["t0"]
        a, b = t0 - DESAK_ANCANG, t0 - .5 * DESAK_ANCANG
        if t <= a:
            return 0.0
        if t < b:
            return -.25 * halus(laju(t, a, b))
        if t < t0:
            return -.25 + 1.25 * laju(t, b, t0) ** 2
        f = 1 - .3 * halus(laju(t, t0, t0 + DESAK_PANTUL))
        return f * (1 - self._regroup(i, t))

    def _regroup(self, i, t):
        r = self.kontak.get("regroup")
        if not r or self.blok[i].u.get("pihak") not in r[0]:
            return 0.0
        return halus(laju(t, r[1], r[2]))

    def _dasar(self, i, t):
        """Posisi sepanjang rute tanpa gerak sekunder."""
        u, j = self.blok[i].u, self.jalan[i]
        if j is None or t >= j["t1"]:
            return float(u["cx"]), float(u["cy"])
        p = kurva(j.get("easing", "halus"), laju(t, j["t0"], j["t1"]))
        # kolom berdiri di awal jalur (kepala di titik mulai, ekor di
        # belakangnya), maju sepanjang busur, lalu masing-masing ke slot
        ekor = j["ekor"] * (1 + j.get("rentang", 0) * 4 * p * (1 - p))
        x, y, h = j["J"].di(p * j["J"].panjang - ekor)
        if j.get("pisah"):   # dua lajur, regroup sebelum/di slot
            a, b, lebar = j["pisah"]
            r = (b - a) * .4
            f = lebar * halus((p - a) / r) * (1 - halus((p - (b - r)) / r))
            x, y = x - math.sin(h) * f, y + math.cos(h) * f
        w = halus((p - MULAI_SLOT) / (1 - MULAI_SLOT))
        dx, dy = u["cx"] - x, u["cy"] - y
        x, y = x + dx * w, y + dy * w
        if j.get("busur"):
            f = j["busur"] * math.sin(math.pi * w)
            c, s = j["J"].di(j["J"].panjang)[2], math.hypot(dx, dy)
            x, y = x - math.sin(c) * f * s, y + math.cos(c) * f * s
        return x, y

    def tampak(self, i, t):
        """Alfa blok: 0 di ornamen border, penuh setelah masuk 40 px/1920."""
        j, u = self.jalan[i], self.blok[i].u
        if j is None or t >= j["t1"]:
            return 1.0
        x, y = self.pose(i, t)
        dalam = min(x - u["bw"] / 2 - TEPI[0] * self.W,
                    (1 - TEPI[0]) * self.W - x - u["bw"] / 2,
                    y - u["bh"] / 2 - TEPI[1] * self.H,
                    (1 - TEPI[1]) * self.H - y - u["bh"] / 2)
        return halus(dalam / (40 * self.skala))

    def organik(self, i, t):
        k = self.kontak
        if not k or self.blok[i].u.get("pihak") not in k["pihak"]:
            return 0.0
        tunda = (k.get("tunda") or {}).get(i, 0.0)
        return halus(laju(t, k["t0"] + tunda, k["t1"] + tunda)) * (
            1 - self._regroup(i, t))

    def selesai(self, t):
        """True = frame statis terkunci berlaku apa adanya."""
        return self.berakhir_statis and t >= self.t_akhir

    def _gambar_blok(self, kanvas, i, t):
        b, (x, y) = self.blok[i], self.pose(i, t)
        dx = x - b.u["cx"] + b.kotak[0]
        dy = y - b.u["cy"] + b.kotak[1]
        org = self.organik(i, t)
        pec = self.pecah.get(i)
        T = laju(t, pec["t0"], pec["t1"]) if pec else 0.0
        if org <= 0 and T <= 0:
            _tempel(kanvas, b.utuh, dx, dy, self.tampak(i, t))   # kaku, sprite terkunci utuh
            return
        titik, logo = b.keping()
        bw, bh = b.u["bw"], b.u["bh"]
        goyah = 1.6 * self.skala
        if pec and pec.get("gentar"):   # barisan goyah lebih dulu, baru pecah
            goyah *= 1 + 2 * pec["gentar"] * halus(
                laju(t, pec["t0"] - .6, pec["t0"]))
        for q in titik:
            ox = org * (q["du"] * bw * .45 + q["jx"] * bw * .22)
            oy = org * (q["dv"] * bh * .12 + q["jy"] * bh * .10)
            ox += org * goyah * math.sin(t * 7.3 + q["fase"])
            oy += org * goyah * math.cos(t * 6.1 + q["fase"] * 1.7)
            a = 1.0
            if T > 0:
                J = pec["J"]
                uu = 1 - (1 - jepit(T * q["cepat"] * 1.05 - q["tunda"])) ** 2
                px, py, h = J.di(uu * J.panjang)
                lat = q["lat"] * (0.25 + 0.75 * uu) * bw * 1.4 * jepit(uu * 6)
                ox += px - J.titik[0][0] - math.sin(h) * lat
                oy += py - J.titik[0][1] + math.cos(h) * lat
                a = 1 - 0.85 * jepit((uu - .5) / .5)
            _tempel(kanvas, q["im"], dx + q["x"] + ox, dy + q["y"] + oy, a)
        _tempel(kanvas, logo, dx, dy, 1 - T * 3 if T > 0 else 1.0)

    def _gambar_panah(self, kanvas, a, t):
        frac = 1.0 if a["t0"] is None else halus(laju(t, a["t0"], a["t1"]))
        pudar = 1.0 if a.get("p0") is None else 1 - halus(
            laju(t, a["p0"], a["p1"]))
        gambar_panah(kanvas, a["P"], a["warna"], a["tipe"], frac,
                     a["lebar"], pudar)

    def bingkai(self, t):
        """Peta shot pada t: base -> panah -> denah -> blok -> label,
        urutan sama persis _render_generatif. RGB ukuran kanvas."""
        im = self.base.copy()
        for a in self.panah_akhir + self.panah_rute:
            self._gambar_panah(im, a, t)
        if getattr(self, "banjir", None):
            self._gambar_banjir(im, t)
        if self.lapis.get("atas_panah") is not None:
            im.alpha_composite(self.lapis["atas_panah"])
        for i in range(len(self.blok)):
            self._gambar_blok(im, i, t)
        polos = im.convert("RGB")
        if self.kontak and t >= self.kontak["t0"]:
            self._tanda_kontak(im, t)
        im.alpha_composite(self.lapis["names"])
        return im.convert("RGB"), polos

    def _gambar_banjir(self, im, t):
        """Air banjir kontak: wash tak beraturan dari tanggul jebol
        menutupi kamp; di bawah blok, di atas terrain/panah."""
        bj = self.banjir
        gambar_banjir_wash(im, bj["poligon"], bj["sumber"],
                           halus(laju(t, bj["t0"], bj["t1"])),
                           skala=self.skala)

    def _tanda_kontak(self, im, t):
        """X merah kontak war_anim (warna/tebal sama, tanpa halo)."""
        r = 17 * self.skala * halus((t - self.kontak["t0"]) / 0.4)
        x, y = self.kontak["titik"]
        d = ImageDraw.Draw(im)
        for s in (1, -1):
            d.line([x - r, y - s * r, x + r, y + s * r],
                   fill=(200, 25, 35, 255), width=max(1, int(7 * self.skala)))
