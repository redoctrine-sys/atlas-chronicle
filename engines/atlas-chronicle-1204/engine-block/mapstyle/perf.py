"""Bekal performa map generation (Skipper 2026-12-21: "Benar" + "Gausah diukur.
ini akan menjadi bekal"). Empat tahap, tanpa klaim angka kecepatan:

1. BaseCache      -- cache base map per snapshot+zoom (parchment, relief,
                     gunung, pohon, pantai): render sekali, pakai berkali-kali.
2. VectorMask     -- mask wilayah dari poligon vektor; wash/outline digambar
                     dari mask, ganti gaya border/wash murah.
3. LayerStack     -- lapisan terpisah base/wilayah/glyph/label/pasukan/efek,
                     dikomposit per shot.
4. SpriteStamp    -- glyph gunung/pohon sebagai sprite, di-stamp berulang.

Status sambungan (Skipper 2026-12-21 17:12 WIB "Oke lakukan"):
tahap 1-3 tersambung di titik komposit V17 ``block_engine`` di belakang
flag opt-in ``style.perf_layers``, default mati; flag mati = jalur lama
persis. Flag menyala: BaseCache meng-cache lapisan base selesai
(``RR['finish']``: parchment+wash+border, sebelum glyph) dengan kunci
sidik isi img+land+wash+konfig+kode + s['war']+avoid+pin (finish
war membakar pasukan/simbol, review Sonnet), jadi base tidak dibagi
antar shot yang war/pin-nya beda; LayerStack mengomposit base/glyph/label urut engine lama;
VectorMask menggantikan ``poly_mask`` untuk cakupan darat gate
(terklip daratan, wash tidak tumpah ke laut). Wash sendiri tetap
dibakar ``render_base`` (edge pooling + shade sesudah wash tidak bisa
dipisah tanpa mengubah piksel); VectorMask tidak menggambar ulang wash.
SpriteStamp tetap opt-in ``style.landscape.sprite_stamp`` default mati.
Modul ini tidak menentukan gaya; gaya mengikuti kunci yang berlaku.
"""
import hashlib
import json
import os
import tempfile
from collections import OrderedDict

from PIL import Image, ImageChops, ImageDraw


def _key(parts):
    return hashlib.md5(json.dumps(parts, sort_keys=True, default=str).encode()).hexdigest()[:20]


def _norm_pts(pts):
    """Normalisasi pin/avoid untuk kunci cache: urut + bulat, supaya urutan
    masukan tidak mengubah kunci tapi perubahan isi mengubahnya."""
    out = []
    for p in pts or ():
        out.append([round(float(v), 2) for v in p])
    return sorted(out)


class BaseCache:
    """Cache base map di disk + memori (LRU terbatas).

    Kunci memuat semua yang menentukan isi base: snapshot tahun, kamera,
    ukuran, sidik gaya, level, pin, avoid, identitas DEM, identitas land
    mask, dan sidik kode/data (lihat ``fingerprint``). Dua shot yang pin
    atau avoid-nya beda TIDAK berbagi base, karena glyph gunung/pohon
    bergantung padanya (gate in_avoid_px harus 0).

    Tulis disk atomik (file sementara + os.replace); PNG rusak/terpotong
    di disk dianggap miss dan dirender ulang. Memori dibatasi LRU
    ``max_mem`` entri, disk dibatasi ``max_disk_bytes`` (file tertua
    dibuang lebih dulu). Hasil yang dikembalikan selalu salinan.
    """

    def __init__(self, cache_dir, max_mem=8, max_disk_bytes=512 * 1024 * 1024):
        self.dir = cache_dir
        os.makedirs(self.dir, exist_ok=True)
        self.max_mem = max(1, int(max_mem))
        self.max_disk_bytes = int(max_disk_bytes) if max_disk_bytes else None
        self._mem = OrderedDict()

    @staticmethod
    def fingerprint(parts=(), files=()):
        """Pembuat sidik resmi: hash isi ``parts`` (JSON-able) + byte file
        kode/data di ``files``. Edit kode/data mengubah sidik, jadi cache
        lama tidak dipakai lagi."""
        h = hashlib.md5()
        h.update(json.dumps(list(parts), sort_keys=True, default=str).encode())
        for f in files:
            h.update(b'\0' + os.path.basename(str(f)).encode() + b'\0')
            with open(f, 'rb') as fh:
                for chunk in iter(lambda: fh.read(1 << 20), b''):
                    h.update(chunk)
        return h.hexdigest()[:20]

    def key(self, snapshot_year, cam, size, style_fingerprint, level=None,
            pins=(), avoid=(), dem_id=None, land_id=None, code_fingerprint=None):
        """cam = (lon, lat, lebar_derajat); dibulatkan supaya shot yang
        kameranya sama persis berbagi base, shot beda kamera tidak."""
        lon, lat, vw = cam
        return _key(['base', snapshot_year, round(float(lon), 4), round(float(lat), 4),
                     round(float(vw), 4), list(size), style_fingerprint, level,
                     _norm_pts(pins), _norm_pts(avoid), dem_id, land_id,
                     code_fingerprint])

    def path(self, key):
        return os.path.join(self.dir, 'base_%s.png' % key)

    def _mem_put(self, k, img):
        self._mem[k] = img
        self._mem.move_to_end(k)
        while len(self._mem) > self.max_mem:
            self._mem.popitem(last=False)

    def _prune_disk(self):
        if not self.max_disk_bytes:
            return
        files = []
        total = 0
        for name in os.listdir(self.dir):
            if name.startswith('base_') and name.endswith('.png'):
                p = os.path.join(self.dir, name)
                try:
                    st = os.stat(p)
                except OSError:
                    continue
                files.append((st.st_mtime, st.st_size, p))
                total += st.st_size
        for _mt, sz, p in sorted(files):
            if total <= self.max_disk_bytes:
                break
            try:
                os.remove(p)
                total -= sz
            except OSError:
                pass

    def get_or_render(self, snapshot_year, cam, size, style_fingerprint, render_fn, **key_parts):
        """Kembalikan PIL Image base; render_fn() hanya dipanggil saat miss.
        key_parts diteruskan ke key(): level, pins, avoid, dem_id, land_id,
        code_fingerprint."""
        k = self.key(snapshot_year, cam, size, style_fingerprint, **key_parts)
        if k in self._mem:
            self._mem.move_to_end(k)
            return self._mem[k].copy()
        p = self.path(k)
        img = None
        if os.path.exists(p):
            try:
                with Image.open(p) as im:
                    img = im.convert('RGBA')
                    img.load()
                if img.size != tuple(size):
                    img = None
            except Exception:
                img = None          # PNG rusak/terpotong: render ulang di bawah
        if img is None:
            img = render_fn().convert('RGBA')
            fd, tmp = tempfile.mkstemp(dir=self.dir, prefix='base_tmp_', suffix='.png')
            os.close(fd)
            try:
                img.save(tmp)
                os.replace(tmp, p)  # atomik: pembaca tidak pernah melihat PNG separuh
            finally:
                if os.path.exists(tmp):
                    os.remove(tmp)
            self._prune_disk()
        self._mem_put(k, img)
        return img.copy()


def _rings_of_polygon(poly):
    """Satu poligon -> [ring luar, lubang, ...]. Menerima shapely Polygon
    (exterior/interiors) atau daftar ring koordinat."""
    if hasattr(poly, 'exterior'):
        rings = [list(poly.exterior.coords)]
        rings += [list(r.coords) for r in poly.interiors]
        return rings
    return [list(r) for r in poly]


def _polygons_of(geom):
    """Geometri -> daftar poligon (tiap poligon = daftar ring).
    Menerima shapely Polygon/MultiPolygon, satu poligon (daftar ring),
    atau daftar poligon. Pulau kedua MultiPolygon tidak terhapus."""
    if hasattr(geom, 'geom_type'):
        if geom.geom_type == 'MultiPolygon':
            return [_rings_of_polygon(g) for g in geom.geoms]
        if geom.geom_type == 'Polygon':
            return [_rings_of_polygon(geom)]
        if hasattr(geom, 'geoms'):
            out = []
            for g in geom.geoms:
                out += _polygons_of(g)
            return out
        return []
    seq = list(geom)
    if not seq:
        return []
    # daftar ring: ring = daftar titik, titik = pasangan angka
    first = seq[0]
    if first and isinstance(first[0], (int, float)):
        return [[seq]]                      # satu ring tunggal
    if first and first[0] and isinstance(first[0][0], (int, float)):
        return [seq]                        # satu poligon (daftar ring)
    return [list(p) for p in seq]           # daftar poligon


class VectorMask:
    """Mask wilayah dari poligon vektor, diraster antialias + klip daratan.

    - MultiPolygon didukung: tiap poligon digambar luar=255, lubang=0,
      jadi pulau kedua tidak terhapus.
    - Antialias: raster di supersample ``ss`` kali lalu diturunkan dengan
      BOX (cakupan piksel), tepi tidak bergerigi biner.
    - Klip daratan: ``land_mask`` (PIL 'L' seukuran mask, atau array
      bool/0..1) memotong mask/wash/outline supaya wash tidak tumpah ke
      laut (gate sea-as-land engine lama).
    - dens dibatasi 0..1.
    - Partisi/vasal/dens: logika itu tetap milik ``info.build_washes``
      (lord/vassal -> dens 0.52/0.30); VectorMask menerima poligon dan
      dens yang sudah diputuskan di sana. ``from_washes`` menjembatani
      keluaran build_washes apa adanya.

    Mask diraster sekali per instance lalu disimpan di instance.
    """

    def __init__(self, polygons_px, size, land_mask=None, ss=3):
        """polygons_px: satu poligon (daftar ring px, ring pertama luar)
        atau daftar poligon. size=(lebar, tinggi) px."""
        self.polygons = _polygons_of(polygons_px)
        self.size = tuple(size)
        self.ss = max(1, int(ss))
        self.land_mask = self._coerce_land(land_mask)
        self._mask = None

    def _coerce_land(self, land_mask):
        if land_mask is None:
            return None
        if isinstance(land_mask, Image.Image):
            lm = land_mask.convert('L')
        else:                                # array bool / 0..1 / 0..255
            import numpy as np
            a = np.asarray(land_mask)
            if a.dtype == bool:
                a = a.astype('uint8') * 255
            elif a.max(initial=0) <= 1.0:
                a = (a.astype('float32') * 255).astype('uint8')
            else:
                a = a.astype('uint8')
            lm = Image.fromarray(a, 'L')
        if lm.size != self.size:
            lm = lm.resize(self.size, Image.NEAREST)
        return lm

    @classmethod
    def from_lonlat(cls, geom_lonlat, proj, size, land_mask=None, ss=3):
        """geom_lonlat: shapely Polygon/MultiPolygon lon/lat, atau daftar
        ring/poligon lon/lat; proj(lon, lat) -> (x, y) px."""
        polys = []
        for poly in _polygons_of(geom_lonlat):
            polys.append([[(float(x), float(y)) for x, y in (proj(lon, lat) for lon, lat in ring)]
                          for ring in poly])
        return cls(polys, size, land_mask=land_mask, ss=ss)

    @classmethod
    def from_washes(cls, washes, proj, size, land_mask=None, ss=3):
        """Keluaran info.build_washes -> [(VectorMask, color, dens), ...].
        Partisi/vasal/dens sudah diputuskan build_washes; di sini hanya
        diraster + diklip daratan."""
        return [(cls.from_lonlat(w['geom'], proj, size, land_mask=land_mask, ss=ss),
                 tuple(w['color']), min(1.0, max(0.0, float(w['dens']))))
                for w in washes]

    def mask(self):
        """Raster mask 'L' antialias (255 di dalam wilayah, tepi parsial),
        terklip daratan bila land_mask diberikan. Dibuat sekali."""
        if self._mask is None:
            ss = self.ss
            big = Image.new('L', (self.size[0] * ss, self.size[1] * ss), 0)
            d = ImageDraw.Draw(big)
            for poly in self.polygons:
                for i, ring in enumerate(poly):
                    if len(ring) >= 3:
                        d.polygon([(x * ss, y * ss) for x, y in ring],
                                  fill=255 if i == 0 else 0)
            m = big.resize(self.size, Image.BOX) if ss > 1 else big
            if self.land_mask is not None:
                m = ImageChops.darker(m, self.land_mask)
            self._mask = m
        return self._mask

    def wash_layer(self, color, dens):
        """Lapisan RGBA wash: warna wilayah, alpha = mask * dens (0..1)."""
        dens = min(1.0, max(0.0, float(dens)))
        lay = Image.new('RGBA', self.size, tuple(color) + (0,))
        lay.putalpha(self.mask().point(lambda v: int(v * dens)))
        return lay

    def outline_layer(self, color, width=2, alpha=255, feather=0):
        """Lapisan RGBA outline dari garis vektor poligon, terklip daratan.
        feather>0 melembutkan tepi (blur) untuk outline lembut gaya B."""
        lay = Image.new('RGBA', self.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        for poly in self.polygons:
            for ring in poly:
                if len(ring) >= 2:
                    d.line(list(ring) + [ring[0]], fill=tuple(color) + (int(alpha),),
                           width=max(1, int(width)), joint='curve')
        if feather:
            from PIL import ImageFilter
            lay = lay.filter(ImageFilter.GaussianBlur(float(feather)))
        if self.land_mask is not None:
            a = ImageChops.darker(lay.getchannel('A'), self.land_mask)
            lay.putalpha(a)
        return lay


# Urutan disamakan dengan engine lama (block_engine): base+wash selesai di
# RR['finish'], lalu glyph landscape lewat terrain_fn di atas wash, lalu
# nama/label di-alpha_composite, pasukan/pin sesudahnya, efek paling atas.
# Glyph TIDAK di bawah wash: wash tidak menimpa gunung/pohon.
LAYER_ORDER = ('base', 'wilayah', 'glyph', 'label', 'pasukan', 'efek')


class LayerStack:
    """Lapisan terpisah per shot, dikomposit urut LAYER_ORDER (urutan
    engine lama, termasuk slot glyph di atas wilayah, di bawah label).

    base (dari BaseCache) dan wilayah (dari VectorMask) bisa dipakai
    ulang antar shot; glyph/label/pasukan/efek digambar per shot.
    Mengganti satu lapisan tidak menyentuh lapisan lain.
    """

    def __init__(self, size):
        self.size = tuple(size)
        self.layers = {}

    def set(self, name, img):
        assert name in LAYER_ORDER, name
        assert img.size == self.size, (name, img.size, self.size)
        self.layers[name] = img.convert('RGBA')
        return self

    def draw(self, name):
        """ImageDraw untuk lapisan name (dibuat transparan bila belum ada)."""
        if name not in self.layers:
            self.set(name, Image.new('RGBA', self.size, (0, 0, 0, 0)))
        return ImageDraw.Draw(self.layers[name])

    def composite(self):
        out = Image.new('RGBA', self.size, (0, 0, 0, 0))
        for name in LAYER_ORDER:
            if name in self.layers:
                out.alpha_composite(self.layers[name])
        return out


class SpriteStamp:
    """Glyph gunung/pohon sebagai sprite: digambar sekali per
    (jenis, ukuran terkuantisasi, varian, konteks), lalu di-stamp berulang.

    Kanvas sprite 8s x 5s berjangkar alas-tengah (4s, 4s): rantai gunung
    SK.range_ melebar sampai ±2.7s dan puncak sampai 1.35s di atas alas,
    petak hutan SK.forest ±1s; tidak ada yang terpotong tepi kanvas
    (diuji di test_perf untuk banyak seed).

    Stamp MENIMPA piksel (overwrite) di tempat alpha sprite > 0, sama
    seperti ImageDraw jalur lama yang menimpa, bukan alpha_composite yang
    memadukan. Dengan draw_fn dan rng yang sama pada posisi integer,
    hasil stamp identik piksel dengan gambar langsung (diuji).

    ``ctx`` membedakan konteks gambar yang tidak tertangkap ukuran
    (mis. (k, alpha) landscape) supaya sprite tidak tertukar antar level.
    Pool bertahan selama instance hidup; pemanggil yang ingin memakai
    ulang antar shot menyimpan instance-nya (landscape.py: pool modul).
    """

    def __init__(self, variants=8):
        self.variants = max(1, int(variants))
        self._sprites = {}

    def sprite(self, kind, size, variant, draw_fn, ctx=None):
        s = max(2, int(round(size)))
        key = (kind, s, int(variant) % self.variants, ctx)
        if key not in self._sprites:
            img = Image.new('RGBA', (8 * s, 5 * s), (0, 0, 0, 0))
            draw_fn(ImageDraw.Draw(img), 4 * s, 4 * s, s)
            self._sprites[key] = (img, 4 * s, 4 * s)
        return self._sprites[key]

    def stamp(self, layer, kind, x, y, size, variant, draw_fn, ctx=None):
        img, ax, ay = self.sprite(kind, size, variant, draw_fn, ctx=ctx)
        ox, oy = int(round(x - ax)), int(round(y - ay))
        # potong ke batas layer, lalu timpa hanya piksel beralpha > 0
        x0, y0 = max(0, ox), max(0, oy)
        x1, y1 = min(layer.width, ox + img.width), min(layer.height, oy + img.height)
        if x1 <= x0 or y1 <= y0:
            return
        crop = img.crop((x0 - ox, y0 - oy, x1 - ox, y1 - oy))
        dst = layer.crop((x0, y0, x1, y1))
        solid = crop.getchannel('A').point(lambda v: 255 if v > 0 else 0)
        layer.paste(Image.composite(crop, dst, solid), (x0, y0))


def wash_fingerprint(washes):
    """Sidik isi daftar wash build_washes: nama/warna/dens/geometri (wkb).
    Perubahan warna, dens, atau geometri wilayah mengubah sidik, jadi
    base cache lama tidak dipakai untuk wash yang sudah berubah."""
    h = hashlib.md5()
    for w in washes or ():
        h.update(json.dumps([w.get('name'), list(w.get('color', ())),
                             round(float(w.get('dens', 0)), 6)],
                            sort_keys=True, default=str).encode())
        geom = w.get('geom')
        h.update(getattr(geom, 'wkb', b'') or b'')
    return h.hexdigest()[:20]


def composite_layers(base, glyph, names):
    """Komposit shot V17 lewat LayerStack urut engine lama
    base -> glyph -> label. ``base`` = lapisan base selesai (finish),
    ``glyph`` = hasil terrain_fn di atas base (opaque karena
    terrain_fn meng-alpha_composite di atas base opaque, boleh None),
    ``names`` = lapisan label. Mengembalikan (base_rgb, full_rgb):
    base_rgb tanpa label, full_rgb dengan label. Operasi dan urutannya
    sama persis jalur lama (terrain di atas finish, names
    alpha_composite terakhir), jadi pikselnya identik."""
    stack = LayerStack(base.size)
    stack.set('base', base)
    if glyph is not None:
        stack.set('glyph', glyph)
    without_names = stack.composite().convert('RGB')
    if names is not None:
        stack.set('label', names)
    return without_names, stack.composite().convert('RGB')


def coverage_from_washes(washes, proj, size, land_mask):
    """Cakupan darat wash lewat VectorMask terklip daratan.
    Mengembalikan (fraksi_darat_tertutup, piksel_wash_di_darat,
    piksel_wash_di_tepi_pantai). Bukti wash visual yang sah adalah
    piksel wash di darat + di tepi pantai (wash mencapai pantai tapi
    terklip), bukan "wash di laut 0" yang pasti 0 karena mask diklip.
    land_mask: PIL 'L' seukuran size (255 = darat)."""
    land = land_mask.convert('L')
    union = Image.new('L', tuple(size), 0)
    for vm, _color, _dens in VectorMask.from_washes(washes, proj, size,
                                                    land_mask=land):
        union = ImageChops.lighter(union, vm.mask())
    import numpy as np
    u = np.asarray(union) > 127
    lnd = np.asarray(land) > 0
    cov = float((u & lnd).sum() / max(int(lnd.sum()), 1))
    sea = ~lnd
    coast = np.zeros_like(lnd)          # darat yang berbatasan laut
    coast[1:, :] |= sea[:-1, :]; coast[:-1, :] |= sea[1:, :]
    coast[:, 1:] |= sea[:, :-1]; coast[:, :-1] |= sea[:, 1:]
    coast &= lnd
    return cov, int((u & lnd).sum()), int((u & coast).sum())


def geom_edge_aa(geom, proj, size):
    """EDGE_AA dari VectorMask: pangsa piksel batas poligon terbesar
    yang bernilai antara (antialias), rumus sama jalur poly_mask lama.
    Menggantikan poly_mask di jalur perf_layers."""
    import numpy as np
    vm = VectorMask.from_lonlat(geom, proj, size)
    mm = np.asarray(vm.mask()).astype(np.float32) / 255.0
    bb = mm > 0.5
    er = bb.copy()                      # erosi 4-arah tanpa scipy
    er[1:, :] &= bb[:-1, :]; er[:-1, :] &= bb[1:, :]
    er[:, 1:] &= bb[:, :-1]; er[:, :-1] &= bb[:, 1:]
    eg = bb ^ er
    eg[:3, :] = eg[-3:, :] = False; eg[:, :3] = eg[:, -3:] = False
    dil = eg.copy()                     # dilasi 4-arah
    dil[1:, :] |= eg[:-1, :]; dil[:-1, :] |= eg[1:, :]
    dil[:, 1:] |= eg[:, :-1]; dil[:, :-1] |= eg[:, 1:]
    return round(float(((mm > 0.02) & (mm < 0.98) & dil).sum()
                       / max(int(eg.sum()), 1)), 2)
