#!/usr/bin/env python3
"""rigging — rig gerak PER MODEL PERANG di atas mapstyle/movement.py.

Perintah Skipper 2026-12-23 21:38-21:42. Status: UJI, BELUM KUNCI.
Aktif hanya bila war.gerak punya "model_perang"; tanpa itu buat() dan
periksa() meneruskan ke movement apa adanya.

Aset terkunci tidak diganti: blok/logo/shield = sprite movement.Blok,
panah = movement.gambar_panah (gradasi A), kapal = PNG ship v4. Yang
berbeda hanya posisi, waktu, dan alfa.

Rig: satu "regu" = beberapa blok utuh dari satu pihak (sub-unit).
Bone-nya pusat regu yang menyusuri jalur; tiap blok menggantung di
pusat itu lewat formasi (slot/garis/kolom/baji). Split = dua regu dari
satu pihak punya fase berbeda; regroup = fase terakhir mengembalikan
tiap blok ke slot data (pos_frac). Blok selalu tegak lurus kamera.

DATA (shot war.gerak):
  {"model_perang": "naval|open_plain|open_plain_terrain|castle|micro",
   "terrain": "A|B|C|D",                  # wajib open_plain_terrain
   "catatan": "[BELUM VERIFIED] schematic: ..." | "sumber": "...",
   "medan": [{"jenis": JENIS_MEDAN, "frac": [x0,y0,x1,y1]}],
   "angin": {"arah": [dx,dy], "catatan"|"sumber": ...},      # naval
   "regu": [{"id": "umpan", "pihak": "<encirclement.sektor[].pihak>",
             "blok": [0,1],               # urutan pos_frac; kosong = semua
             "asal_frac": [x,y],          # kosong = mulai di slot
             "muncul": W}],               # opsional: keluar dari sembunyi
   "fase": [{"regu": "umpan", "aksi": AKSI, "rute_frac": [[x,y],...],
             "mulai": W, "selesai": W, "panah": true,
             "formasi": ..., "hadap": "kanan|kiri",
             "target": "<id regu>",       # boarding
             "sasaran_frac": [x,y]}],     # tembak
   "kontak": [{"titik_frac": [x,y], "regu": [...], "mulai": W,
               "selesai": W,              # kosong = bertahan
               "terdesak": ["id"]}],
   "panah_sektor": {"mulai": W, "selesai": W}}               # opsional
W = detik sejak awal shot atau {"kata": "...", "geser": 0.0}.
rute_frac = titik antara + tujuan, disambung dari akhir fase sebelumnya.
Fase gerak TERAKHIR satu regu (selain rout/boarding) selalu berakhir di
slot pos_frac, jadi rute_frac-nya hanya titik antara.
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw

try:
    from mapstyle import movement as M
except ImportError:  # dipanggil dari dalam mapstyle/
    import movement as M

jepit, halus, laju, Jalur = M.jepit, M.halus, M.laju, M.Jalur
_KAPAL_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                          "..", "..", "..", "ship-v4-terkunci", "png")
FAKSI_KAPAL = ("venesia", "bizantium", "latin", "mongol", "mamluk", "genoa")
UKURAN_KAPAL = {"war": 48, "micro": 86}     # ukuran acuan sheet terkunci

# ------------------------------------------------------------- preset
# aksi: (laju, tipe panah, formasi jalan, ancang px, lepas px, stagger dtk)
# px pada lebar 1920. Laju: nama kurva movement, atau trapesium
# (porsi akselerasi, porsi rem, sisa kecepatan saat tiba).
_DASAR = {
    "maju":     ("barisan", "serang", "garis", 4, 3, .10),
    "serbu":    ((.42, .06, .55), "serang", "garis", 9, 8, .06),
    "flank":    ((.22, .22, .25), "flank", "kolom", 7, 5, .10),
    "mundur":   ((.16, .42, 0), "mundur", "garis", 5, 4, .08),
    "kejar":    ((.35, .30, 0), "serang", "garis", 5, 4, .16),
    "regroup":  ("halus", None, "slot", 0, 2, .12),
    "tembak":   (None, "tembakan", None, 0, 0, .09),
    "tahan":    (None, None, None, 0, 0, 0),
    "rout":     (None, "rout", None, 0, 0, .14),
}


def _model(ganti, buang=(), **kw):
    a = {k: v for k, v in _DASAR.items() if k not in buang}
    a.update(ganti)
    return dict(dict(desak=7, denyut=.9, morph=.5, lebar_rout=1.4,
                     batas_langkah=28, level=("war",)), aksi=a, **kw)


MODEL = {
    # acuan: dua klip Ain Jalut Skipper + Cannae
    "open_plain": _model({}),
    "open_plain_terrain": _model({}),
    # kapal bermassa: akselerasi dan rem panjang, desakan pelan, tak ada morph
    "naval": _model({
        "maju":     ((.42, .42, 0), "serang", "garis", 0, 4, .22),
        "flank":    ((.38, .38, 0), "flank", "kolom", 0, 4, .26),
        "mundur":   ((.40, .40, 0), "mundur", "garis", 0, 3, .22),
        "kejar":    ((.45, .35, 0), "serang", "garis", 0, 4, .26),
        "boarding": ((.45, .20, .15), "serang", "garis", 0, 5, .20),
        "regroup":  ((.42, .45, 0), None, "slot", 0, 3, .26),
        "rout":     ((.40, .10, .8), "rout", "kolom", 0, 0, .34),
    }, buang=("serbu",), desak=4, denyut=.45, batas_langkah=16,
        level=("war", "micro")),
    # pengepung berat dan rapat; sortie cepat; semua lewat gerbang/breach
    "castle": _model({
        "kepung":   ("berat", "serang", "kolom", 3, 2, .16),
        "sortie":   ((.20, .20, .2), "serang", "kolom", 6, 5, .10),
        "breach":   ((.40, .10, .4), "serang", "kolom", 8, 6, .14),
    }, buang=("serbu", "flank"), desak=5, lebar_rout=1.0,
        batas_langkah=24, level=("war", "micro")),
    # 20 km, blok 0,70: jarak pendek, stagger lebih terasa, desakan besar
    "micro": _model({
        "maju":     ("berat", "serang", "garis", 5, 4, .18),
        "serbu":    ((.48, .06, .5), "serang", "garis", 11, 10, .12),
        "flank":    ((.26, .24, .2), "flank", "kolom", 8, 6, .18),
        "mundur":   ((.18, .42, 0), "mundur", "garis", 6, 5, .14),
    }, desak=10, denyut=1.1, morph=.7, lebar_rout=1.2, batas_langkah=30,
        level=("micro",)),
}
# nama ABCD = USULAN Opus 2026-12-23, menunggu vonis Skipper
TERRAIN = {
    "A": dict(nama="dataran kering", wajib=(), stagger=1.0),
    "B": dict(nama="sungai/jembatan", wajib=("jembatan", "arungan"),
              stagger=1.3),
    "C": dict(nama="bukit/lereng", wajib=("lereng_naik", "lereng_turun"),
              stagger=2.6),
    "D": dict(nama="hutan/rawa", wajib=("hutan", "rawa"), stagger=4.5),
}
# faktor laju di dalam zona; sempit = regu memanjang jadi kolom
JENIS_MEDAN = {
    "jembatan": (.55, True), "arungan": (.45, True),
    "gerbang": (.70, True), "breach": (.50, True),
    "lereng_naik": (.60, False), "lereng_turun": (1.35, False),
    "hutan": (.60, False), "rawa": (.45, False),
}
FORMASI = ("slot", "garis", "kolom", "baji")
AKSI_LEWAT_GERBANG = ("sortie", "breach")
JEDA_LEPAS = .5          # detik follow-through sesudah tiba
JEDA_ANCANG = .35        # detik ancang-ancang sebelum jalan
MAKS_PANAH_PIHAK = 2     # panah perang bersamaan per pihak (Skipper 2026-12-15)


def _trapesium(u, a, d, ve):
    """Posisi 0..1 dari kecepatan 0 -> 1 -> ve (linear, kontinu)."""
    u = jepit(u)

    def luas(x):
        s = min(x, a) ** 2 / (2 * a) + max(0.0, min(x, 1 - d) - a)
        if x > 1 - d:
            y = x - (1 - d)
            s += y - (1 - ve) * y * y / (2 * d)
        return s
    return luas(u) / luas(1.0)


def progres(profil, u):
    return M.kurva(profil, u) if isinstance(profil, str) \
        else _trapesium(u, *profil)


def ada_model(war):
    return bool(((war or {}).get("gerak") or {}).get("model_perang"))


def ada_gerak(war):
    return ada_model(war) or M.ada_gerak(war)


def buat(lapis, units, arrows, war, teks, durasi, kata_ts=None, proj=None):
    """Pintu engine: GerakModel bila data menyebut model perang."""
    kelas = GerakModel if ada_model(war) else M.Gerak
    return kelas(lapis, units, arrows, war, teks, durasi,
                 kata_ts=kata_ts, proj=proj)


# -------------------------------------------------------------- kapal
def sprite_kapal(faksi, lebar, hadap="kanan"):
    """PNG ship v4 terkunci pada lebar px; hadap kiri = cermin (sama
    dengan pemakaian v4 di war_map_ship_v4_existing.py)."""
    if faksi not in FAKSI_KAPAL:
        raise ValueError("faksi kapal %r bukan %s"
                         % (faksi, "|".join(FAKSI_KAPAL)))
    nama = next((n for n, w in (("war48", 51), ("micro86", 89))
                 if lebar <= w), "besar300")
    im = Image.open(os.path.join(_KAPAL_DIR, "ship-%s-%s.png"
                                 % (faksi, nama))).convert("RGBA")
    k = float(lebar) / im.width
    if abs(k - 1) > 1e-3:
        im = im.resize((max(1, round(im.width * k)),
                        max(1, round(im.height * k))), Image.LANCZOS)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if hadap == "kiri" else im


def gambar_kapal(img, cx, cy, faksi, lebar, hadap="kanan"):
    """Kapal pada frame statis (dipanggil block_engine). Kotaknya."""
    im = sprite_kapal(faksi, lebar, hadap)
    x, y = int(round(cx - im.width / 2)), int(round(cy - im.height / 2))
    M._tempel(img, im, x, y)
    return (x, y, x + im.width, y + im.height)


class _Kapal:
    """Pengganti movement.Blok untuk unit kapal: sprite kanan + kiri."""

    def __init__(self, u):
        self.u = u
        self.sisi = {h: sprite_kapal(u["kapal"], u["bw"], h)
                     for h in ("kanan", "kiri")}


# ---------------------------------------------------------------- rig
class _Fase:
    """Satu fase gerak satu regu di sepanjang jalur pusat regunya."""

    def __init__(self, J, t0, t1, profil, medan, ukuran, ekor):
        self.J, self.t0, self.t1, self.profil = J, t0, t1, profil
        self.tunda = [0.0] * len(ekor)
        self.ekor = ekor
        P, c = J.titik, J.cum
        s = np.linspace(0, J.panjang, 400)
        x, y = np.interp(s, c, P[:, 0]), np.interp(s, c, P[:, 1])
        f = np.ones_like(s)
        sempit = np.zeros_like(s, bool)
        for z in medan:
            x0, y0, x1, y1 = z["kotak"]
            m = (x >= x0) & (x <= x1) & (y >= y0) & (y <= y1)
            f[m] *= z["laju"]
            sempit |= m & z["sempit"]
        if ukuran.get("angin") is not None:
            d = np.stack([np.gradient(x), np.gradient(y)], 1)
            d /= np.maximum(np.hypot(*d.T), 1e-9)[:, None]
            f *= 1 + .3 * d @ ukuran["angin"]
        k = np.hanning(41)
        f = np.convolve(np.pad(f, 20, mode="edge"), k / k.sum(), "valid")
        w = np.r_[0, np.cumsum((1 / f[1:] + 1 / f[:-1]) / 2)]
        self.s, self.tau = s, w / w[-1]
        self.zona = None
        if sempit.any():
            self.zona = (float(s[sempit].min()), float(s[sempit].max()))
        self.R = max(ekor) + ukuran["bw"]      # jarak menyempit jadi kolom

    def busur(self, k, t):
        d, m = self.tunda[k], max(self.tunda)
        u = laju(t, self.t0 + d, self.t1 - (m - d) * .5)
        return float(np.interp(progres(self.profil, u), self.tau, self.s))

    def posisi(self, k, t, F0, F, F1):
        """Pusat blok k. F0/F/F1 = formasi awal/jalan/akhir (offset)."""
        s, L = self.busur(k, t), self.J.panjang
        x, y, _ = self.J.di(s)
        a = halus(s / (.3 * L))

        def kolom():
            q = self.J.di(s - self.ekor[k])
            return q[0], q[1]
        if F is None:               # kolom sepanjang jalan
            g = kolom()
        else:
            g = (x + F[k][0], y + F[k][1])
        lepas = .5 * L
        if self.zona:
            z0, z1 = self.zona
            n = halus((s - (z0 - self.R)) / self.R)
            q = kolom()
            g = (g[0] + (q[0] - g[0]) * n, g[1] + (q[1] - g[1]) * n)
            lepas = min(max(lepas, z1 + self.ekor[k]), .92 * L)
            a = max(a, n)
        g = (x + F0[k][0] + (g[0] - x - F0[k][0]) * a,
             y + F0[k][1] + (g[1] - y - F0[k][1]) * a)
        b = halus((s - lepas) / (L - lepas))
        return (g[0] + (x + F1[k][0] - g[0]) * b,
                g[1] + (y + F1[k][1] - g[1]) * b)

    def dorongan(self, k, t, ancang, lepas):
        """Ancang-ancang (mundur dulu) + follow-through (lewat lalu
        kembali), px searah jalur."""
        t0 = self.t0 + self.tunda[k]
        u = laju(t, t0 - JEDA_ANCANG, t0 + JEDA_ANCANG)
        _, _, h = self.J.di(0)
        p = -ancang * math.sin(math.pi * u) ** 2
        ox, oy = p * math.cos(h), p * math.sin(h)
        t1 = self.t1 - (max(self.tunda) - self.tunda[k]) * .5
        u = laju(t, t1, t1 + JEDA_LEPAS)
        _, _, h = self.J.di(self.J.panjang)
        p = lepas * math.sin(math.pi * u) * (1 - u) * (
            1 if not isinstance(self.profil, str) and self.profil[2]
            else math.sin(math.pi * u))
        return ox + p * math.cos(h), oy + p * math.sin(h)


def _jarak(h, bw, bh):
    """Jarak pusat dua kotak tegak bw x bh yang bersisian ke arah h."""
    return M.SELA_KOLOM * min(bw / max(abs(math.cos(h)), 1e-6),
                              bh / max(abs(math.sin(h)), 1e-6))


def _formasi(nama, J, slot, bw, bh):
    """Offset tiap blok dari pusat regu; None = kolom (ikut jalur)."""
    if nama == "slot":
        return slot
    if nama == "kolom":
        return None
    a, b = J.di(0), J.di(J.panjang)
    h = math.atan2(b[1] - a[1], b[0] - a[0])
    n = (-math.sin(h), math.cos(h))
    m = len(slot)
    # urutan lateral mengikuti slot supaya blok tidak saling menyilang
    urut = sorted(range(m), key=lambda k: slot[k][0] * n[0] + slot[k][1] * n[1])
    d = _jarak(h + math.pi / 2, bw, bh)
    out = [None] * m
    for r, k in enumerate(urut):
        q = r - (m - 1) / 2
        mundur = abs(q) * .8 * _jarak(h, bw, bh) if nama == "baji" else 0
        out[k] = (n[0] * q * d - math.cos(h) * mundur,
                  n[1] * q * d - math.sin(h) * mundur)
    return out


class GerakModel(M.Gerak):
    """Adegan per model perang. bingkai(t) murni fungsi t (seek)."""

    def __init__(self, lapis, units, arrows, war, teks, durasi,
                 kata_ts=None, proj=None):
        g = war["gerak"]
        polos = [{k: v for k, v in u.items() if k != "blok"} for u in units]
        super().__init__(lapis, polos, arrows, {}, teks, durasi,
                         kata_ts=kata_ts, proj=proj)
        self.blok = [_Kapal(b.u) if b.u.get("kapal") else b
                     for b in self.blok]
        self.model = g["model_perang"]
        self.preset = MODEL[self.model]
        self.durasi = float(durasi)
        ter = TERRAIN.get(g.get("terrain")) or TERRAIN["A"]

        def w(nilai, nama):
            t, sumber = M._waktu(nilai, teks, durasi, kata_ts)
            self.waktu_log[nama] = (round(t, 3), sumber)
            return t

        def px(p):
            return float(p[0]) * self.W, float(p[1]) * self.H
        medan = []
        for z in g.get("medan") or []:
            f, s = JENIS_MEDAN[z["jenis"]]
            (x0, y0), (x1, y1) = px(z["frac"][:2]), px(z["frac"][2:])
            medan.append(dict(kotak=(x0, y0, x1, y1), laju=f, sempit=s))
        angin = None
        if g.get("angin"):
            angin = np.asarray(g["angin"]["arah"], float)
            angin = angin / (np.hypot(*angin) or 1.0)
        self.regu, self.dorong = {}, []
        self.rout, self.tembak = {}, []
        self.regu_blok = [None] * len(units)
        for r in g["regu"]:
            milik = [i for i, u in enumerate(units)
                     if u.get("pihak") == r["pihak"]]
            pilih = r.get("blok")
            ang = milik if pilih is None else [milik[k] for k in pilih]
            slot = np.array([(units[i]["cx"], units[i]["cy"]) for i in ang])
            pusat = slot.mean(0)
            R = dict(id=r["id"], ang=ang, pusat=tuple(pusat), fase=[],
                     slot=[tuple(q) for q in slot - pusat],
                     bw=max(units[i]["bw"] for i in ang),
                     bh=max(units[i]["bh"] for i in ang),
                     warna=units[ang[0]]["warna"],
                     lebar=units[ang[0]].get("lebar_panah", 1.6),
                     muncul=(w(r["muncul"], r["id"] + " muncul")
                             if r.get("muncul") is not None else None),
                     asal=px(r["asal_frac"]) if r.get("asal_frac") else None)
            self.regu[r["id"]] = R
            for k, i in enumerate(ang):
                self.regu_blok[i] = (R, k)
            self._susun(R, [f for f in g["fase"] if f["regu"] == r["id"]],
                        medan, angin, ter["stagger"], w, px)
        self.temu = []
        for n, k in enumerate(g.get("kontak") or []):
            self.temu.append(dict(
                titik=px(k["titik_frac"]),
                t0=w(k["mulai"], "kontak%d mulai" % n),
                t1=(w(k["selesai"], "kontak%d selesai" % n)
                    if k.get("selesai") is not None else math.inf),
                regu=set(k["regu"]), terdesak=set(k.get("terdesak") or [])))
        akhir = [f["f"].t1 + JEDA_LEPAS for R in self.regu.values()
                 for f in R["fase"]]
        akhir += [a["p1"] for a in self.panah_rute]
        akhir += [k["t1"] + .6 for k in self.temu if k["t1"] < math.inf]
        self.berakhir_statis = not (
            self.rout or any(k["t1"] == math.inf for k in self.temu)
            or any(R["fase"] and not R["ke_slot"] for R in self.regu.values()))
        ps = g.get("panah_sektor")
        tiba = max(akhir, default=0.0)
        a0 = w(ps["mulai"], "panah_sektor mulai") if ps else tiba
        a1 = w(ps["selesai"], "panah_sektor selesai") if ps else tiba + .7
        for a in self.panah_akhir:
            a["t0"], a["t1"] = a0, a1
        if not self.berakhir_statis:    # akhir bukan formasi sektor
            self.panah_akhir = []
        self.t_akhir = max([tiba] + [a["t1"] for a in self.panah_akhir])

    # -- penyusunan
    def _susun(self, R, fase, medan, angin, stagger, w, px):
        n = len(R["ang"])
        fase = sorted(((w(f["mulai"], "%s %s mulai" % (R["id"], f["aksi"])),
                        w(f["selesai"], "%s %s selesai" % (R["id"], f["aksi"])),
                        f) for f in fase), key=lambda q: q[0])
        gerak = [q for q in fase if self.preset["aksi"][q[2]["aksi"]][0]
                 is not None or q[2]["aksi"] == "rout"]
        pos = R["asal"] or R["pusat"]
        F0 = R["slot"]
        R["ke_slot"], R["awal"], hadap = True, pos, None
        for t0, t1, f in fase:
            aksi = f["aksi"]
            profil, tipe, form, ancang, lepas, tunda = \
                self.preset["aksi"][aksi]
            tunda *= stagger
            if aksi == "tahan":
                continue
            if aksi == "tembak":
                tuju = px(f["sasaran_frac"])
                self.tembak.append((R, t0, t1, tunda, math.atan2(
                    tuju[1] - pos[1], tuju[0] - pos[0])))
                if f.get("panah", True):
                    self._panah(R, Jalur([pos, tuju]).titik, tipe, t0, t1,
                                tumbuh=min(.4, (t1 - t0) / 2), sesudah=True)
                continue
            akhir = f is gerak[-1][2]
            rute = [px(p) for p in f.get("rute_frac") or []]
            F1 = None
            if aksi == "boarding":
                F1, tuju = self._sandar(R, self.regu[f["target"]], t1, pos)
                rute.append(tuju)
                R["ke_slot"] = False
            elif aksi == "rout":
                R["ke_slot"] = False
            elif akhir:
                rute.append(R["pusat"])
                F1 = R["slot"]
            J = Jalur([pos] + rute)
            _, _, h = J.di(J.panjang * .1)
            c, s = math.cos(h), math.sin(h)
            jarak = _jarak(h, R["bw"], R["bh"])
            depan = sorted(range(n), key=lambda k: -(F0[k][0] * c
                                                     + F0[k][1] * s))
            ekor = [0.0] * n
            for r, k in enumerate(depan):
                ekor[k] = r * jarak
            kapal = bool(self.blok[R["ang"][0]].u.get("kapal"))
            fs = _Fase(J, t0, t1, profil or "halus", medan,
                       dict(bw=R["bw"], angin=angin if kapal else None), ekor)
            for r, k in enumerate(depan):   # yang terdepan jalan dulu
                fs.tunda[k] = min(r * tunda, .35 * (t1 - t0))
            hadap = f.get("hadap") or (
                hadap if abs(J.titik[-1][0] - J.titik[0][0])
                < .25 * J.panjang else
                "kanan" if J.titik[-1][0] > J.titik[0][0] else "kiri")
            if aksi == "rout" and not kapal:
                self._rout(R, fs, F0)
            else:
                F = _formasi(f.get("formasi") or form, J, R["slot"],
                             R["bw"], R["bh"])
                if F1 is None:
                    F1 = F or [(J.di(J.panjang - e)[0] - J.titik[-1][0],
                                J.di(J.panjang - e)[1] - J.titik[-1][1])
                               for e in ekor]
                R["fase"].append(dict(
                    f=fs, F0=F0, F=F, F1=F1, hadap=hadap,
                    ancang=ancang * self.skala, lepas=lepas * self.skala))
                F0 = F1
                pos = tuple(J.titik[-1])
            if tipe and f.get("panah", True):
                self._panah(R, J.titik, tipe, t0, t1)

    def _panah(self, R, P, tipe, t0, t1, tumbuh=M.TUMBUH_PANAH, sesudah=False):
        """Panah tumbuh dulu baru unit jalan; pudar saat tiba. Tembakan
        dan rout tumbuh bersamaan dengan aksinya."""
        a = t0 if sesudah or tipe == "rout" else max(0.0, t0 - tumbuh)
        self.panah_rute.append(dict(
            P=P, warna=R["warna"], tipe=tipe, lebar=R["lebar"], t0=a,
            t1=a + min(tumbuh, max(.25, t1 - a)),
            p0=t1 - M.PUDAR_PANAH, p1=t1))

    def _sandar(self, R, T, t1, pos):
        """Boarding: tiap kapal ke sisi lambung kapal lawan terdekat."""
        lawan = [self.pose(i, t1) for i in T["ang"]]
        sisi = -1 if pos[0] < np.mean([q[0] for q in lawan]) else 1
        urut = sorted(range(len(R["ang"])), key=lambda k: R["slot"][k][1])
        lawan = sorted(lawan, key=lambda q: q[1])
        tuju = [None] * len(urut)
        for r, k in enumerate(urut):
            q = lawan[r % len(lawan)]
            lapis = r // len(lawan)     # lebih banyak kapal = lapis kedua
            tuju[k] = (q[0] + sisi * R["bw"] * (.78 + .8 * lapis), q[1])
        pusat = tuple(np.mean(tuju, axis=0))
        return [(a - pusat[0], b - pusat[1]) for a, b in tuju], pusat

    def _rout(self, R, fs, F0):
        for k, i in enumerate(R["ang"]):
            self.rout[i] = (fs, F0[k], fs.t0 + fs.tunda[k])

    # -- seek
    def _pose_regu(self, R, k, t):
        fase = R["fase"]
        if not fase:
            x, y = R["awal"]
            x, y = x + R["slot"][k][0], y + R["slot"][k][1]
        else:
            j = max([n for n, q in enumerate(fase) if t >= q["f"].t0],
                    default=0)
            q = fase[j]
            x, y = q["f"].posisi(k, t, q["F0"], q["F"], q["F1"])
            for q in fase:
                d = q["f"].dorongan(k, t, q["ancang"], q["lepas"])
                x, y = x + d[0], y + d[1]
        for S, t0, t1, tunda, h in self.tembak:   # hentakan tiap salvo
            if S is R and t0 < t < t1:
                v = ((t - t0 - k * tunda) / .55) % 1.0
                p = 3 * self.skala * math.sin(math.pi * v) ** 2 * (1 - v)
                p *= halus((t1 - t) / .3) * (t > t0 + k * tunda)
                x, y = x - p * math.cos(h), y - p * math.sin(h)
        return x, y

    def _amplop(self, K, i, t):
        """0..1: blok terdekat titik kontak bereaksi dulu dan lebih kuat;
        kembali 0 sesudah kontak selesai (regroup)."""
        R = self.regu_blok[i]
        if R is None or R[0]["id"] not in K["regu"] or t <= K["t0"]:
            return 0.0
        x, y = self._pose_regu(R[0], R[1], K["t0"])
        d = math.hypot(x - K["titik"][0], y - K["titik"][1])
        dekat = jepit(1.15 - d / (.22 * self.W), .35, 1)
        t0 = K["t0"] + .45 * (1 - dekat)
        return dekat * halus((t - t0) / .5) * (
            1 - halus((t - K["t1"]) / .6) if t > K["t1"] else 1)

    def pose(self, i, t):
        u, R = self.blok[i].u, self.regu_blok[i]
        if R is None:
            return float(u["cx"]), float(u["cy"])
        x, y = self._pose_regu(R[0], R[1], t)
        for K in getattr(self, "temu", ()):
            e = self._amplop(K, i, t)
            if e <= 0:
                continue
            bx, by = K["titik"][0] - x, K["titik"][1] - y
            n = math.hypot(bx, by) or 1.0
            v = (t - K["t0"]) * math.tau * self.preset["denyut"] + i * 1.7
            p = self.preset["desak"] * self.skala * e
            if R[0]["id"] in K["terdesak"]:
                p *= -1.8 * halus((t - K["t0"]) / 1.5) + .5 * math.sin(v)
            else:
                p *= .6 + .5 * math.sin(v)
            p = min(p, max(0.0, n - u["bw"] / 2))  # tak menembus titik kontak
            x, y = x + bx / n * p, y + by / n * p
        return x, y

    def organik(self, i, t):
        return self.preset["morph"] * 2 * max(
            [self._amplop(K, i, t) for K in self.temu], default=0.0)

    def tampak(self, i, t):
        """Alfa: sembunyi sampai 'muncul'; pudar di ornamen border."""
        R, u = self.regu_blok[i], self.blok[i].u
        if R is None:
            return 1.0
        a = 1.0
        if R[0]["muncul"] is not None:
            a = halus((t - R[0]["muncul"]) / .5)
        if self.berakhir_statis and t >= self.t_akhir:
            return a
        x, y = self.pose(i, t)
        # slot data boleh dekat tepi; hanya bagian di luar slot yang pudar
        tepi = min(x - u["bw"] / 2 - M.TEPI[0] * self.W,
                   (1 - M.TEPI[0]) * self.W - x - u["bw"] / 2,
                   y - u["bh"] / 2 - M.TEPI[1] * self.H,
                   (1 - M.TEPI[1]) * self.H - y - u["bh"] / 2)
        dekat = 1 - halus(math.hypot(x - u["cx"], y - u["cy"])
                          / (40 * self.skala))
        return a * max(dekat, halus(tepi / (40 * self.skala)))

    # -- gambar
    def _hadap(self, i, t):
        R = self.regu_blok[i]
        dasar = self.blok[i].u.get("hadap") or "kanan"
        if R is None or not R[0]["fase"]:
            return dasar, dasar, 1.0
        kini = lama = R[0]["fase"][0]["hadap"] or dasar
        c = 1.0
        for q in R[0]["fase"][1:]:
            if t >= q["f"].t0:
                lama, kini = kini, q["hadap"] or kini
                c = halus((t - q["f"].t0) / .35)
        return lama, kini, c

    def _gambar_kapal(self, kanvas, i, t):
        b, (x, y) = self.blok[i], self.pose(i, t)
        lama, kini, c = self._hadap(i, t)
        a = self.tampak(i, t)
        for h, al in ((lama, 1 - c), (kini, c)) if lama != kini else (
                (kini, 1.0),):
            im = b.sisi[h]
            M._tempel(kanvas, im, x - im.width / 2, y - im.height / 2, a * al)

    def _gambar_olak(self, d, i, t):
        """Olak (wake) di belakang kapal: dua garis krem, panjang dan
        alfanya mengikuti laju. USULAN: elemen baru, belum divonis."""
        e = 1 / 30.0
        (x0, y0), (x, y) = self.pose(i, t - e), self.pose(i, t)
        v = math.hypot(x - x0, y - y0) / e / self.skala      # px1920/dtk
        a = self.tampak(i, t) * jepit((v - 12) / 90)
        if a <= .02:
            return
        h = math.atan2(y - y0, x - x0)
        c, s = math.cos(h), math.sin(h)
        u = self.blok[i].u
        y = y + u["bw"] * .28                                 # garis air
        for q in (-1, 1):
            P = []
            for r in range(5):
                m = u["bw"] * (.42 + .85 * jepit(v / 160, .3, 1) * r / 4)
                n = q * u["bw"] * (.05 + .10 * r / 4)
                P.append((x - c * m - s * n, y - s * m + c * n))
            for r in range(4):
                d.line([P[r], P[r + 1]], width=max(1, int(2 * self.skala)),
                       fill=(246, 239, 222, int(190 * a * (1 - r / 4.5))))

    def _gambar_rout(self, kanvas, i, t):
        """Titik terkunci menyusuri jalur rout; menguncup lewat gerbang/
        jembatan, lalu menyebar dan memudar."""
        fs, F0, t0 = self.rout[i]
        b, J, L = self.blok[i], fs.J, fs.J.panjang
        T = laju(t, t0, fs.t1)
        titik, logo = b.keping()
        bw, bh = b.u["bw"], b.u["bh"]
        x, y = self.pose(i, t0)
        org = self.organik(i, t0)
        ax, ay = b.kotak[0] - b.u["cx"], b.kotak[1] - b.u["cy"]
        z0, z1 = fs.zona or (None, None)
        for q in titik:
            uu = 1 - (1 - jepit(T * q["cepat"] * 1.05 - q["tunda"])) ** 1.8
            s = float(np.interp(uu, fs.tau, fs.s))
            px, py, h = J.di(s)
            qx = x + ax + q["x"] + org * (
                (q["du"] * .45 + q["jx"] * .22) * bw
                + 1.6 * self.skala * math.sin(t * 7.3 + q["fase"]))
            qy = y + ay + q["y"] + org * (
                (q["dv"] * .12 + q["jy"] * .10) * bh
                + 1.6 * self.skala * math.cos(t * 6.1 + q["fase"] * 1.7))
            awal, sebar = 1.0, (.25 + .75 * uu) * jepit(uu * 6)
            if z0 is not None:
                awal = 1 - halus((s - (z0 - fs.R)) / fs.R)
                sebar = .18 * jepit(uu * 6) + .82 * halus((s - z1) / fs.R)
            lat = q["lat"] * sebar * bw * self.preset["lebar_rout"]
            gx = px + (qx - J.titik[0][0]) * awal - math.sin(h) * lat
            gy = py + (qy - J.titik[0][1]) * awal + math.cos(h) * lat
            M._tempel(kanvas, q["im"], gx, gy,
                      1 - .85 * jepit((uu - .55) / .45))
        M._tempel(kanvas, logo, x + ax, y + ay, 1 - T * 3)

    def _gambar_blok(self, kanvas, i, t):
        if self.blok[i].u.get("kapal"):
            return self._gambar_kapal(kanvas, i, t)
        if i in self.rout and t > self.rout[i][2]:
            return self._gambar_rout(kanvas, i, t)
        org = self.organik(i, t)
        b, (x, y) = self.blok[i], self.pose(i, t)
        dx, dy = x - b.u["cx"] + b.kotak[0], y - b.u["cy"] + b.kotak[1]
        if org <= .01:      # di luar kontak = sprite terkunci utuh, kaku
            return M._tempel(kanvas, b.utuh, dx, dy, self.tampak(i, t))
        titik, logo = b.keping()
        bw, bh, g = b.u["bw"], b.u["bh"], 1.6 * self.skala
        for q in titik:
            ox = org * ((q["du"] * .45 + q["jx"] * .22) * bw
                        + g * math.sin(t * 7.3 + q["fase"]))
            oy = org * ((q["dv"] * .12 + q["jy"] * .10) * bh
                        + g * math.cos(t * 6.1 + q["fase"] * 1.7))
            M._tempel(kanvas, q["im"], dx + q["x"] + ox, dy + q["y"] + oy)
        M._tempel(kanvas, logo, dx, dy)

    def bingkai(self, t):
        """Urutan lapis sama dengan movement: base, panah, denah, unit, X,
        label."""
        im = self.base.copy()
        for a in self.panah_akhir + self.panah_rute:
            self._gambar_panah(im, a, t)
        if self.lapis.get("atas_panah") is not None:
            im.alpha_composite(self.lapis["atas_panah"])
        kapal = [i for i, b in enumerate(self.blok) if b.u.get("kapal")]
        if kapal:
            lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
            d = ImageDraw.Draw(lay)
            for i in kapal:
                self._gambar_olak(d, i, t)
            im.alpha_composite(lay)
        for i in range(len(self.blok)):
            self._gambar_blok(im, i, t)
        polos = im.convert("RGB")
        for K in self.temu:
            r = halus((t - K["t0"]) / .4)
            if t > K["t1"]:
                r *= 1 - halus((t - K["t1"]) / .4)
            if r > .02:
                self._silang(im, K["titik"], r)
        im.alpha_composite(self.lapis["names"])
        return im.convert("RGB"), polos

    def _silang(self, im, titik, k):
        """X merah kontak, resep sama movement/war_anim."""
        r, (x, y), d = 17 * self.skala * k, titik, ImageDraw.Draw(im)
        for s in (1, -1):
            d.line([x - r, y - s * r, x + r, y + s * r],
                   fill=(200, 25, 35, 255), width=max(1, int(7 * self.skala)))


# ------------------------------------------------------------ validasi
def periksa(war, teks, durasi, kata_ts=None, level=None):
    """Daftar galat data (kosong = sah). Tanpa model_perang = movement."""
    if not ada_model(war):
        return M.periksa(war, teks, durasi, kata_ts)
    g, galat = war["gerak"], []
    model = g["model_perang"]
    if model not in MODEL:
        return ["model_perang %r bukan %s" % (model, "|".join(MODEL))]
    P = MODEL[model]
    if level and level not in P["level"]:
        galat.append("model %s hanya untuk level %s, shot ini %s"
                     % (model, "/".join(P["level"]), level))
    if g.get("grup") or g.get("pecah"):
        galat.append("model_perang memakai regu+fase, bukan grup/pecah")

    def bersumber(d, nama):
        if not d.get("sumber") and "schematic" not in str(
                d.get("catatan", "")).lower():
            galat.append(nama + ": wajib sumber, atau catatan "
                         "'[BELUM VERIFIED] schematic'")

    def titik(p, nama):
        try:
            if len(p) == 2 and all(-.1 <= float(v) <= 1.1 for v in p):
                return True
        except (TypeError, ValueError):
            pass
        galat.append(nama + ": wajib [x,y] frac frame")
        return False

    def waktu(d, k, nama):
        try:
            return M._waktu(d.get(k), teks, durasi, kata_ts)[0]
        except (ValueError, TypeError, KeyError) as e:
            galat.append("%s.%s: %s" % (nama, k, e))

    def rentang(d, nama, terbuka=False):
        t0 = waktu(d, "mulai", nama)
        t1 = (float(durasi) if terbuka and d.get("selesai") is None
              else waktu(d, "selesai", nama))
        if t0 is None or t1 is None:
            return None
        if t1 <= t0:
            galat.append("%s: selesai (%.2f) harus sesudah mulai (%.2f)"
                         % (nama, t1, t0))
        if t0 < 0 or durasi and t1 > float(durasi) + .01:
            galat.append("%s: %.2f-%.2f di luar durasi shot %.2f"
                         % (nama, t0, t1, float(durasi)))
        return t0, t1
    bersumber(g, "gerak")
    jenis = set()
    for z in g.get("medan") or []:
        if z.get("jenis") not in JENIS_MEDAN:
            galat.append("medan %r bukan %s"
                         % (z.get("jenis"), "|".join(JENIS_MEDAN)))
            continue
        jenis.add(z["jenis"])
        f = z.get("frac") or []
        if len(f) != 4 or not (f[0] < f[2] and f[1] < f[3]):
            galat.append("medan %s: frac wajib [x0,y0,x1,y1]" % z["jenis"])
    if model == "open_plain_terrain":
        ter = TERRAIN.get(g.get("terrain"))
        if not ter:
            galat.append("open_plain_terrain wajib terrain A|B|C|D")
        elif ter["wajib"] and not jenis & set(ter["wajib"]):
            galat.append("terrain %s (%s) wajib medan %s" % (
                g["terrain"], ter["nama"], " atau ".join(ter["wajib"])))
    if g.get("angin"):
        bersumber(g["angin"], "angin")
        if model != "naval":
            galat.append("angin hanya untuk model naval")
    sektor = {str(s.get("pihak")): s for s in
              ((war.get("encirclement") or {}).get("sektor") or [])}
    regu, dipakai = {}, {}
    for r in g.get("regu") or []:
        nama = "regu[%s]" % r.get("id")
        s = sektor.get(str(r.get("pihak")))
        if not r.get("id") or r["id"] in regu:
            galat.append(nama + ": id wajib dan unik")
        if not s or not s.get("pos_frac"):
            galat.append(nama + ": pihak tidak ada di encirclement.sektor "
                         "ber-pos_frac")
            continue
        n = len(s["pos_frac"])
        idx = list(range(n)) if r.get("blok") is None else r["blok"]
        if not idx or any(not isinstance(k, int) or not 0 <= k < n
                          for k in idx):
            galat.append("%s: blok wajib indeks 0..%d" % (nama, n - 1))
            idx = []
        for k in idx:
            if dipakai.setdefault((r["pihak"], k), r["id"]) != r["id"]:
                galat.append("%s: blok %d sudah dipakai regu %s"
                             % (nama, k, dipakai[r["pihak"], k]))
        if model == "naval" and s.get("kapal") not in FAKSI_KAPAL:
            galat.append(nama + ": naval wajib sektor.kapal = "
                         + "|".join(FAKSI_KAPAL))
        if model != "naval" and s.get("kapal"):
            galat.append(nama + ": kapal hanya untuk model naval")
        if r.get("asal_frac") is not None and titik(r["asal_frac"],
                                                    nama + ".asal_frac"):
            site = war.get("site_px_frac") or (0.5, 0.5)
            for kunci, (sumbu, tanda, wajib) in M.MD.ARAH_PASUKAN.items():
                if kunci in str(r["pihak"]).lower():
                    k = 0 if sumbu == "lon" else 1
                    beda = float(r["asal_frac"][k]) - float(site[k])
                    if beda * (tanda if k == 0 else -tanda) <= 0:
                        galat.append("%s: masuk dari sisi yang salah; wajib "
                                     "%s" % (nama, wajib))
        if r.get("muncul") is not None:
            waktu(r, "muncul", nama)
        idx = idx or [0]
        regu[r["id"]] = dict(
            r=r, s=s, fase=[], pusat=tuple(
                sum(float(s["pos_frac"][k][a]) for k in idx) / len(idx)
                for a in (0, 1)))
    if not regu:
        galat.append("gerak tanpa regu")
    if not g.get("fase"):
        galat.append("gerak tanpa fase")
    for f in g.get("fase") or []:
        nama = "fase[%s %s]" % (f.get("regu"), f.get("aksi"))
        R = regu.get(f.get("regu"))
        if not R:
            galat.append(nama + ": regu tidak dikenal")
            continue
        if f.get("aksi") not in P["aksi"]:
            galat.append("%s: aksi model %s = %s"
                         % (nama, model, "|".join(P["aksi"])))
            continue
        for p in f.get("rute_frac") or []:
            titik(p, nama + ".rute_frac")
        if f.get("formasi") and f["formasi"] not in FORMASI:
            galat.append("%s: formasi bukan %s" % (nama, "|".join(FORMASI)))
        if f["aksi"] == "tembak":
            titik(f.get("sasaran_frac"), nama + ".sasaran_frac")
        if f["aksi"] == "rout" and not f.get("rute_frac"):
            galat.append(nama + ": rout wajib rute_frac")
        if f["aksi"] == "boarding":
            urut = list(regu)
            if f.get("target") not in regu or urut.index(f["target"]) >= \
                    urut.index(f["regu"]):
                galat.append(nama + ": target wajib id regu yang ditulis "
                             "lebih dulu")
        q = rentang(f, nama)
        if q:
            R["fase"].append((q[0], q[1], f))
    if galat:            # geometri hanya diperiksa bila datanya utuh
        return galat
    panah = []
    for nama, R in regu.items():
        R["fase"].sort(key=lambda q: q[0])
        for a, b in zip(R["fase"], R["fase"][1:]):
            if b[0] < a[1] - 1e-6:
                galat.append("regu[%s]: fase %s mulai %.2f sebelum %s selesai "
                             "%.2f" % (nama, b[2]["aksi"], b[0],
                                       a[2]["aksi"], a[1]))
        gerak = [q for q in R["fase"] if q[2]["aksi"] not in
                 ("tahan", "tembak")]
        if R["r"].get("asal_frac") and not gerak:
            galat.append("regu[%s]: asal_frac tanpa fase gerak" % nama)
        if any(q[2]["aksi"] in ("rout", "boarding") for q in gerak[:-1]):
            galat.append("regu[%s]: rout/boarding wajib fase terakhir" % nama)
        pos = R["r"].get("asal_frac") or R["pusat"]
        lewat = False
        for t0, t1, f in gerak:
            rute = [pos] + list(f.get("rute_frac") or [])
            if f is gerak[-1][2] and f["aksi"] not in ("rout", "boarding"):
                rute.append(R["pusat"])
            pos = rute[-1]
            q = [(float(x) * 1920, float(y) * 1080) for x, y in rute]
            L = sum(math.dist(a, b) for a, b in zip(q, q[1:]))
            if f["aksi"] != "boarding":
                if L < 8:
                    galat.append("regu[%s] %s: rute kosong (awal = akhir)"
                                 % (nama, f["aksi"]))
                elif L / (t1 - t0) / 30 * 1.6 > P["batas_langkah"]:
                    galat.append(
                        "regu[%s] %s: %.0f px dalam %.2f dtk terlalu cepat "
                        "untuk %s; panjangkan waktu atau pendekkan rute"
                        % (nama, f["aksi"], L, t1 - t0, model))
                if L >= 8:
                    J = Jalur(q)
                    lewat = lewat or any(
                        z["jenis"] in ("gerbang", "breach") and any(
                            z["frac"][0] * 1920 <= x <= z["frac"][2] * 1920
                            and z["frac"][1] * 1080 <= y
                            <= z["frac"][3] * 1080 for x, y in J.titik)
                        for z in g.get("medan") or [])
                    n = len(R["r"].get("blok") or R["s"]["pos_frac"])
                    _, _, h = J.di(J.panjang * .1)
                    ekor = (n - 1) * _jarak(h, 38, 92)
                    akhir = max([c for c, (x, y) in zip(J.cum, J.titik)
                                 if any(JENIS_MEDAN[z["jenis"]][1]
                                        and z["frac"][0] * 1920 <= x
                                        <= z["frac"][2] * 1920
                                        and z["frac"][1] * 1080 <= y
                                        <= z["frac"][3] * 1080
                                        for z in g.get("medan") or [])],
                                default=0)
                    if f["aksi"] != "rout" and akhir and \
                            akhir + ekor > .92 * J.panjang:
                        galat.append(
                            "regu[%s] %s: rute sesudah jembatan/gerbang "
                            "terlalu pendek; ekor kolom butuh %.0f px"
                            % (nama, f["aksi"], ekor))
            if f.get("panah", True) and P["aksi"][f["aksi"]][1]:
                panah.append((R["r"]["pihak"], t0 - (
                    0 if f["aksi"] in ("rout", "tembak")
                    else M.TUMBUH_PANAH), t1))
        aksi = {q[2]["aksi"] for q in gerak}
        dalam = "dalam" in str(R["s"].get("arah", "")).lower()
        if model == "castle" and gerak and not lewat and (
                dalam or aksi & set(AKSI_LEWAT_GERBANG)):
            galat.append("regu[%s]: garnisun/sortie/breach wajib melewati "
                         "medan gerbang atau breach, bukan menembus dinding"
                         % nama)
        if model == "naval" and gerak:
            hadap = [q[2].get("hadap") for q in gerak]
            x0 = (R["r"].get("asal_frac") or R["pusat"])[0]
            akhir = hadap[-1] or ("kanan" if pos[0] >= x0 else "kiri")
            if gerak[-1][2]["aksi"] not in ("rout", "boarding") and \
                    len(gerak) == 1 and akhir != (R["s"].get("hadap")
                                                  or "kanan"):
                galat.append("regu[%s]: tiba menghadap %s tetapi sektor.hadap "
                             "%s; samakan" % (nama, akhir,
                                              R["s"].get("hadap") or "kanan"))
    for a in panah:
        n = sum(1 for b in panah if b[0] == a[0] and b[1] <= a[1] < b[2])
        if n > MAKS_PANAH_PIHAK:
            galat.append("%s: %d panah bersamaan, maks %d; beri panah:false"
                         % (a[0], n, MAKS_PANAH_PIHAK))
            break
    for k in g.get("kontak") or []:
        titik(k.get("titik_frac"), "kontak.titik_frac")
        rentang(k, "kontak", terbuka=True)
        for r in list(k.get("regu") or []) + list(k.get("terdesak") or []):
            if r not in regu:
                galat.append("kontak: regu %r tidak dikenal" % r)
        if len({regu[r]["r"]["pihak"] for r in k.get("regu") or []
                if r in regu}) < 2:
            galat.append("kontak: wajib regu dari dua pihak")
        if set(k.get("terdesak") or []) - set(k.get("regu") or []):
            galat.append("kontak: terdesak harus bagian dari regu kontak")
    if any(q[2]["aksi"] == "rout" for R in regu.values() for q in R["fase"]) \
            and not g.get("kontak"):
        galat.append("rout hanya sesudah kontak")
    if g.get("panah_sektor"):
        rentang(g["panah_sektor"], "panah_sektor")
    return galat


if __name__ == "__main__":       # daftar preset, untuk penulis data-shot
    for nama, m in MODEL.items():
        print(nama, "level", "/".join(m["level"]), "| aksi:",
              ", ".join(m["aksi"]))
