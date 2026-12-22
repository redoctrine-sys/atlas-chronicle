"""Gate QC piksel frame hasil render 1920x1080 (review 2026-12-23).

Gate lama hanya memeriksa deklarasi config; cacat piksel nyata lolos
(cross di banner, sisa ring merah di castle disc, label tertutup
inset/legend, label terpotong border, bercak patch keputihan dekat
subtitle/legend). Modul ini memeriksa piksel frame jadi + rect yang
dinyatakan renderer. Fungsi murni: tanpa globals engine, tanpa I/O,
tanpa menggambar. numpy dipakai bila tersedia, fallback Pillow murni
(param pakai_numpy=False memaksa fallback, untuk tes).

Konvensi rect: (x0, y0, x1, y1) eksklusif di x1/y1 (seperti PIL).
Setiap temuan: dict {kode, pesan, bbox}. Daftar kosong = PASS.
"""
from PIL import Image, ImageChops, ImageDraw

try:
    import numpy as _np
except Exception:  # pragma: no cover - lingkungan tanpa numpy
    _np = None

UKURAN_FRAME = (1920, 1080)
MARGIN_FURNITURE = 12          # ekor bayangan panel dipotong di rect+12
# Rect furniture terkunci 1080p (frame_furniture.py): inset 272x154
# kanan atas, legend selebar inset 20px di bawahnya (region tinggi
# acuan 112), judul center skala 0,90 y62 tinggi 108 (lebar maks
# sampai x1528, 32px sebelum inset), plakat subtitle dasar y1029
# box ~515x71 di tengah. Renderer boleh menyatakan rect persisnya
# sendiri lewat param furniture=; default ini keep-out konservatif.
FURNITURE_DEFAULT = {
    'judul': (392, 62, 1528, 170),
    'inset': (1560, 80, 1832, 234),
    'legend': (1560, 254, 1832, 366),
    'subtitle': (702, 958, 1218, 1029),
}
# Area aman label: di dalam tepi dalam border (kiri/kanan 56px dari
# tepi frame, atas y56; bawah 1024 di atas plakat subtitle).
AMAN_DEFAULT = (56, 56, 1864, 1024)


def _temuan(kode, pesan, bbox):
    return dict(kode=kode, pesan=pesan,
                bbox=tuple(int(round(v)) for v in bbox) if bbox else None)


def _rect(r):
    if isinstance(r, dict):
        r = r.get('rect') or r.get('bbox')
    return tuple(float(v) for v in r)


def _irisan(a, b):
    x0, y0 = max(a[0], b[0]), max(a[1], b[1])
    x1, y1 = min(a[2], b[2]), min(a[3], b[3])
    return (x0, y0, x1, y1) if x1 > x0 and y1 > y0 else None


def furniture_rects(furniture=None, level='region'):
    """Rect furniture efektif: default terkunci ditimpa deklarasi
    renderer per nama. level selain region: legend tinggi 173."""
    out = dict(FURNITURE_DEFAULT)
    if level != 'region':
        x0, y0, x1, _ = out['legend']
        out['legend'] = (x0, y0, x1, y0 + 173)
    for nama, r in (furniture or {}).items():
        if r is not None:
            out[nama] = _rect(r)
    return out


# ---- 1. diff dengan vs tanpa furniture -----------------------------
def cek_diff_furniture(frame, frame_tanpa, furniture=None,
                       margin=MARGIN_FURNITURE, toleransi=0,
                       pakai_numpy=None):
    """Piksel berubah di luar rect furniture+margin harus 0.

    Menangkap patch/harmonisasi yang dilukis SESUDAH furniture
    (mis. bercak penutup label) di area peta. Di dalam rect+margin
    perubahan bebas (panel, bayangan blur yang dipotong di +12)."""
    if frame.size != frame_tanpa.size:
        return [_temuan('DIFF_UKURAN_BEDA',
                        'frame %s vs tanpa-furniture %s'
                        % (frame.size, frame_tanpa.size), None)]
    rects = furniture_rects(furniture)
    if pakai_numpy is None:
        pakai_numpy = _np is not None
    if pakai_numpy and _np is not None:
        a = _np.asarray(frame.convert('RGB'))
        b = _np.asarray(frame_tanpa.convert('RGB'))
        if toleransi:
            berubah = (_np.abs(a.astype(_np.int16)
                               - b.astype(_np.int16)).max(axis=2) > toleransi)
        else:
            berubah = (a != b).any(axis=2)
        for r in rects.values():
            x0 = max(0, int(r[0]) - margin); y0 = max(0, int(r[1]) - margin)
            x1 = min(frame.width, int(r[2]) + margin)
            y1 = min(frame.height, int(r[3]) + margin)
            berubah[y0:y1, x0:x1] = False
        n = int(berubah.sum())
        if not n:
            return []
        ys, xs = _np.where(berubah)
        bbox = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    else:
        diff = ImageChops.difference(frame.convert('RGB'),
                                     frame_tanpa.convert('RGB'))
        mask = diff.convert('L').point(
            lambda v: 255 if v > toleransi else 0)
        d = ImageDraw.Draw(mask)
        for r in rects.values():
            d.rectangle([r[0] - margin, r[1] - margin,
                         r[2] + margin - 1, r[3] + margin - 1], fill=0)
        bbox = mask.getbbox()
        if bbox is None:
            return []
        n = mask.histogram()[255]
    return [_temuan('DIFF_DI_LUAR_FURNITURE',
                    '%d piksel berubah di luar rect furniture+margin '
                    '%dpx (patch/harmonisasi sesudah furniture?)'
                    % (n, margin), bbox)]


# ---- 2. rect label vs furniture + area aman border -----------------
def cek_label_rects(label_rects, furniture=None, aman=AMAN_DEFAULT):
    """Rect label yang dinyatakan renderer tidak boleh beririsan
    inset/legend/judul/subtitle (label tertutup) dan tidak boleh
    keluar area aman border (label terpotong).

    label_rects: iterable dict {nama|text, rect|bbox} atau tuple rect."""
    rects = furniture_rects(furniture)
    out = []
    for lab in label_rects or []:
        nama = ''
        if isinstance(lab, dict):
            nama = lab.get('nama') or lab.get('text') or lab.get('name') or ''
        r = _rect(lab)
        for fnama, fr in rects.items():
            hit = _irisan(r, fr)
            if hit:
                out.append(_temuan(
                    'LABEL_TERTUTUP_FURNITURE',
                    'label %r beririsan %s %s seluas %dx%dpx'
                    % (nama, fnama, tuple(int(v) for v in fr),
                       hit[2] - hit[0], hit[3] - hit[1]), hit))
        if (r[0] < aman[0] or r[1] < aman[1]
                or r[2] > aman[2] or r[3] > aman[3]):
            out.append(_temuan(
                'LABEL_KELUAR_AREA_AMAN',
                'label %r rect %s keluar area aman border %s '
                '(terpotong border?)'
                % (nama, tuple(int(v) for v in r), aman), r))
    return out


# ---- 3. sisa ring merah di castle disc -----------------------------
def _merah_kuat(px):
    r, g, b = px[:3]
    return r > 150 and r - g > 60 and r - b > 60


def cek_ring_castle(frame, castle_discs, pakai_numpy=None):
    """Castle disc terkunci TANPA ring (EVENT_KOTA_RING=None).

    castle_discs: iterable dict {cx|x, cy|y, r} atau tuple (cx,cy,r)
    yang dinyatakan renderer. Annulus r+2 .. r+max(6, 0,6r) di luar
    disc tidak boleh berisi piksel merah kuat berarti (>8% annulus):
    sisa ring event lama. Disc merahnya sendiri di dalam r bebas."""
    out = []
    img = frame.convert('RGB')
    for disc in castle_discs or []:
        if isinstance(disc, dict):
            cx = disc.get('cx', disc.get('x')); cy = disc.get('cy', disc.get('y'))
            r = disc['r']
        else:
            cx, cy, r = disc
        r_luar = r + max(6.0, 0.6 * r)
        x0 = max(0, int(cx - r_luar)); y0 = max(0, int(cy - r_luar))
        x1 = min(img.width, int(cx + r_luar) + 1)
        y1 = min(img.height, int(cy + r_luar) + 1)
        crop = img.crop((x0, y0, x1, y1))
        merah = total = 0
        if (pakai_numpy or pakai_numpy is None) and _np is not None \
                and pakai_numpy is not False:
            a = _np.asarray(crop).astype(int)
            yy, xx = _np.mgrid[y0:y1, x0:x1]
            d2 = (xx - cx) ** 2 + (yy - cy) ** 2
            ann = (d2 > (r + 2) ** 2) & (d2 <= r_luar ** 2)
            kuat = (a[:, :, 0] > 150) & (a[:, :, 0] - a[:, :, 1] > 60) \
                & (a[:, :, 0] - a[:, :, 2] > 60)
            total = int(ann.sum()); merah = int((ann & kuat).sum())
        else:
            px = crop.load()
            for yy in range(y0, y1):
                for xx in range(x0, x1):
                    d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                    if (r + 2) ** 2 < d2 <= r_luar ** 2:
                        total += 1
                        if _merah_kuat(px[xx - x0, yy - y0]):
                            merah += 1
        if total and merah > 0.08 * total:
            out.append(_temuan(
                'SISA_RING_MERAH_CASTLE',
                '%d/%d piksel annulus di luar castle disc (%.0f,%.0f,r=%.0f) '
                'merah kuat; disc terkunci tanpa ring'
                % (merah, total, cx, cy, r),
                (cx - r_luar, cy - r_luar, cx + r_luar, cy + r_luar)))
    return out


# ---- 4. shield polos yang dinyatakan (cross di banner) -------------
def cek_shield_polos(frame, shields_polos):
    """Shield yang dinyatakan renderer POLOS (mis. Abbasid hitam,
    Mongol putih) harus nyaris seragam di interiornya. Cross/gambar
    lain yang menyusup = piksel kontras jauh dari warna dominan
    >12% interior. Hanya untuk shield berdeklarasi polos; shield
    heraldik terverifikasi memang berpola dan tidak diperiksa."""
    out = []
    img = frame.convert('RGB')
    for sh in shields_polos or []:
        nama = sh.get('nama', '') if isinstance(sh, dict) else ''
        r = _rect(sh)
        w, h = r[2] - r[0], r[3] - r[1]
        inset = max(2.0, 0.2 * min(w, h))
        box = (int(r[0] + inset), int(r[1] + inset),
               int(r[2] - inset), int(r[3] - inset))
        if box[2] <= box[0] or box[3] <= box[1]:
            continue
        px = list(img.crop(box).getdata())
        med = tuple(sorted(p[c] for p in px)[len(px) // 2] for c in range(3))
        kontras = sum(1 for p in px
                      if max(abs(p[c] - med[c]) for c in range(3)) > 60)
        if kontras > 0.12 * len(px):
            out.append(_temuan(
                'SHIELD_POLOS_BERPATTERN',
                'shield polos %r: %d/%d piksel interior kontras dari '
                'warna dominan %s (cross/gambar menyusup?)'
                % (nama, kontras, len(px), med), r))
    return out


# ---- 5. bercak patch persegi keputihan dekat subtitle/legend -------
def _zona_patch(furniture):
    rects = furniture_rects(furniture)
    zona = []
    for nama, (dx, dy0, dy1) in (('subtitle', (280, 100, 40)),
                                  ('legend', (110, 60, 110))):
        x0, y0, x1, y1 = rects[nama]
        zona.append((nama, (max(0, x0 - dx), max(0, y0 - dy0),
                            min(UKURAN_FRAME[0], x1 + dx),
                            min(UKURAN_FRAME[1], y1 + dy1))))
    return zona, rects


def _komponen_pucat(mask, w, h):
    """Komponen terhubung (4-arah) dari mask set {(x,y)}; hasil
    daftar (bbox, jumlah_piksel)."""
    sisa = set(mask)
    out = []
    while sisa:
        awal = sisa.pop()
        tumpuk, sel = [awal], [awal]
        while tumpuk:
            x, y = tumpuk.pop()
            for nb in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if nb in sisa:
                    sisa.discard(nb); tumpuk.append(nb); sel.append(nb)
        xs = [c[0] for c in sel]; ys = [c[1] for c in sel]
        out.append(((min(xs), min(ys), max(xs) + 1, max(ys) + 1), len(sel)))
    return out


def cek_patch_keputihan(frame, furniture=None, pakai_numpy=None):
    """Heuristik konservatif bercak patch persegi keputihan di zona
    dekat subtitle/legend: komponen piksel nyaris putih tak jenuh
    (min kanal >=238, rentang kanal <=16) berbentuk persegi panjang
    tepi lurus (isi bbox >=85%, >=40x24px) yang jauh lebih pucat
    (luminansi +>=20) dari cincin sekelilingnya di luar furniture.

    Temuan, bukan vonis mutlak: salju/awan/garam terang sah yang
    persegi bisa ikut tertangkap; mata manusia yang memvonis.
    Patch yang hanya memucatkan parchment tanpa mendekati putih
    TIDAK tertangkap heuristik ini (cek diff yang menangkapnya)."""
    img = frame.convert('RGB')
    zona, rects = _zona_patch(furniture)
    out, terlihat = [], set()
    for nama, z in zona:
        zx0, zy0, zx1, zy1 = (int(v) for v in z)
        crop = img.crop((zx0, zy0, zx1, zy1))
        w, h = crop.size
        if pakai_numpy is not False and _np is not None:
            a = _np.asarray(crop).astype(int)
            pucat = (a.min(axis=2) >= 238) & \
                (a.max(axis=2) - a.min(axis=2) <= 16)
            for fnama, fr in rects.items():   # furniture sendiri bebas
                x0 = max(0, int(fr[0]) - zx0); y0 = max(0, int(fr[1]) - zy0)
                x1 = min(w, int(fr[2]) - zx0); y1 = min(h, int(fr[3]) - zy0)
                if x1 > x0 and y1 > y0:
                    pucat[y0:y1, x0:x1] = False
            ys, xs = _np.where(pucat)
            mask = set(zip(xs.tolist(), ys.tolist()))
        else:
            px = crop.load()
            mask = set()
            for yy in range(h):
                for xx in range(w):
                    p = px[xx, yy]
                    if min(p) >= 238 and max(p) - min(p) <= 16 and not any(
                            fr[0] <= zx0 + xx < fr[2]
                            and fr[1] <= zy0 + yy < fr[3]
                            for fr in rects.values()):
                        mask.add((xx, yy))
        if len(mask) > 0.6 * w * h:
            continue      # zona memang latar putih, bukan bercak
        for (bx0, by0, bx1, by1), n in _komponen_pucat(mask, w, h):
            bw, bh = bx1 - bx0, by1 - by0
            if bw < 40 or bh < 24 or n < 0.85 * bw * bh:
                continue
            bbox = (zx0 + bx0, zy0 + by0, zx0 + bx1, zy0 + by1)
            if bbox in terlihat:
                continue
            # luminansi cincin sekeliling (lebar 10px, luar furniture)
            cincin = []
            px = img.load()
            for yy in range(max(0, bbox[1] - 10), min(img.height, bbox[3] + 10)):
                for xx in range(max(0, bbox[0] - 10), min(img.width, bbox[2] + 10)):
                    if bbox[0] <= xx < bbox[2] and bbox[1] <= yy < bbox[3]:
                        continue
                    if any(fr[0] <= xx < fr[2] and fr[1] <= yy < fr[3]
                           for fr in rects.values()):
                        continue
                    cincin.append(sum(px[xx, yy]) / 3.0)
            if not cincin:
                continue
            lum_patch = 245.0     # lantai mask pucat, konservatif
            lum_cincin = sum(cincin) / len(cincin)
            if lum_patch - lum_cincin < 20:
                continue
            terlihat.add(bbox)
            out.append(_temuan(
                'PATCH_KEPUTIHAN',
                'blok persegi keputihan %dx%dpx dekat %s, luminansi '
                'cincin sekitar %.0f (patch penutup?)'
                % (bw, bh, nama, lum_cincin), bbox))
    return out


# ---- 6. sudut luar frame putih -------------------------------------
def cek_sudut_putih(frame, ukuran=6, ambang=240):
    """Empat sudut luar frame harus putih (BORDER_FILL_LUAR).
    Blok ukuran x ukuran di tiap sudut: semua piksel min kanal
    >= ambang."""
    img = frame.convert('RGB')
    W, H = img.size
    out = []
    for nama, box in (('kiri-atas', (0, 0, ukuran, ukuran)),
                      ('kanan-atas', (W - ukuran, 0, W, ukuran)),
                      ('kiri-bawah', (0, H - ukuran, ukuran, H)),
                      ('kanan-bawah', (W - ukuran, H - ukuran, W, H))):
        px = list(img.crop(box).getdata())
        terburuk = min(min(p) for p in px)
        if terburuk < ambang:
            out.append(_temuan(
                'SUDUT_TIDAK_PUTIH',
                'sudut %s tidak putih: min kanal terburuk %d < %d'
                % (nama, terburuk, ambang), box))
    return out


# ---- fungsi utama ---------------------------------------------------
def qc_frame(frame, frame_tanpa_furniture=None, furniture=None,
             label_rects=(), castle_discs=(), shields_polos=(),
             aman=AMAN_DEFAULT, level='region',
             margin=MARGIN_FURNITURE, toleransi_diff=0,
             ukuran_harap=UKURAN_FRAME, pakai_numpy=None):
    """QC piksel satu frame jadi. Mengembalikan daftar temuan
    {kode, pesan, bbox}; kosong = PASS.

    frame: PIL Image hasil render (1920x1080).
    frame_tanpa_furniture: render sama sebelum furniture dilukis;
        bila diberikan, diff di luar rect furniture+margin wajib 0.
    furniture: dict nama->rect deklarasi renderer (judul/inset/
        legend/subtitle); yang tidak dinyatakan memakai default
        terkunci. label_rects/castle_discs/shields_polos: deklarasi
        renderer atas yang benar-benar digambar."""
    if isinstance(frame, (str, bytes)):
        frame = Image.open(frame)
    if isinstance(frame_tanpa_furniture, (str, bytes)):
        frame_tanpa_furniture = Image.open(frame_tanpa_furniture)
    furn = furniture_rects(furniture, level=level)
    out = []
    if ukuran_harap and frame.size != tuple(ukuran_harap):
        out.append(_temuan('UKURAN_FRAME',
                           'frame %s, harap %s'
                           % (frame.size, tuple(ukuran_harap)), None))
    if frame_tanpa_furniture is not None:
        out += cek_diff_furniture(frame, frame_tanpa_furniture, furn,
                                  margin=margin, toleransi=toleransi_diff,
                                  pakai_numpy=pakai_numpy)
    out += cek_label_rects(label_rects, furn, aman=aman)
    out += cek_ring_castle(frame, castle_discs, pakai_numpy=pakai_numpy)
    out += cek_shield_polos(frame, shields_polos)
    out += cek_patch_keputihan(frame, furn, pakai_numpy=pakai_numpy)
    out += cek_sudut_putih(frame)
    return out
