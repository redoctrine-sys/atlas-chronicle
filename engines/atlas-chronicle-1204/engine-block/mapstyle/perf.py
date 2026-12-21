"""Bekal performa map generation (Skipper 2026-12-21: "Benar" + "Gausah diukur.
ini akan menjadi bekal"). Empat tahap, tanpa klaim angka kecepatan:

1. BaseCache      -- cache base map per snapshot+zoom (parchment, relief,
                     gunung, pohon, pantai): render sekali, pakai berkali-kali.
2. VectorMask     -- mask wilayah dari poligon vektor; wash/outline digambar
                     dari mask, ganti gaya border/wash murah.
3. LayerStack     -- lapisan terpisah base/wilayah/label/pasukan/efek,
                     dikomposit per shot.
4. SpriteStamp    -- glyph gunung/pohon sebagai sprite, di-stamp berulang.

Semua opt-in: jalur render lama (episode 1) tidak berubah kecuali pemanggil
memilih memakai modul ini. Gaya visual mengikuti kunci yang berlaku
(ep2+ varian B Aquilan di skill map-timeline); modul ini tidak menentukan gaya.
"""
import hashlib
import json
import os

from PIL import Image, ImageDraw


def _key(parts):
    return hashlib.md5(json.dumps(parts, sort_keys=True, default=str).encode()).hexdigest()[:20]


class BaseCache:
    """Cache base map di disk, kunci = snapshot + zoom + sidik gaya.

    Base = parchment + relief + gunung + pohon + pantai untuk satu
    snapshot tahun dan satu kamera/zoom. Shot-shot dalam snapshot dan
    zoom yang sama memakai base yang sama; yang berubah per shot
    (wilayah aktif, label, pasukan, efek) digambar di lapisan atasnya
    (lihat LayerStack), bukan dengan render ulang base.
    """

    def __init__(self, cache_dir):
        self.dir = cache_dir
        os.makedirs(self.dir, exist_ok=True)
        self._mem = {}

    def key(self, snapshot_year, cam, size, style_fingerprint):
        """cam = (lon, lat, lebar_derajat); dibulatkan supaya shot yang
        kameranya sama persis berbagi base, shot beda kamera tidak."""
        lon, lat, vw = cam
        return _key(['base', snapshot_year, round(float(lon), 4), round(float(lat), 4),
                     round(float(vw), 4), list(size), style_fingerprint])

    def path(self, key):
        return os.path.join(self.dir, 'base_%s.png' % key)

    def get_or_render(self, snapshot_year, cam, size, style_fingerprint, render_fn):
        """Kembalikan PIL Image base; render_fn() hanya dipanggil saat miss.
        Hasil di memori per proses + di disk antar proses/render."""
        k = self.key(snapshot_year, cam, size, style_fingerprint)
        if k in self._mem:
            return self._mem[k].copy()
        p = self.path(k)
        if os.path.exists(p):
            img = Image.open(p).convert('RGBA')
        else:
            img = render_fn().convert('RGBA')
            img.save(p)
        self._mem[k] = img
        return img.copy()


class VectorMask:
    """Mask wilayah dari poligon vektor (ring lon/lat -> px lewat proj).

    Wash dan outline digambar DARI mask ini, jadi mengganti gaya
    (wash penuh <-> outline lembut + wash sangat tipis gaya B ep2+,
    ketebalan/tegas wilayah dibahas) tidak perlu render ulang base:
    cukup gambar ulang lapisan wilayah dari mask yang sama.
    Mask diraster sekali per (poligon, ukuran, proj) lalu disimpan.
    """

    def __init__(self, rings_px, size):
        """rings_px: [ [(x,y),...] ring luar, [(x,y),...] lubang, ... ]
        (ring pertama luar, sisanya lubang), size=(lebar, tinggi) px."""
        self.rings = rings_px
        self.size = size
        self._mask = None

    @classmethod
    def from_lonlat(cls, rings_lonlat, proj, size):
        return cls([[(float(x), float(y)) for x, y in (proj(lon, lat) for lon, lat in ring)]
                    for ring in rings_lonlat], size)

    def mask(self):
        """Raster mask 'L' (255 di dalam wilayah), dibuat sekali."""
        if self._mask is None:
            m = Image.new('L', self.size, 0)
            d = ImageDraw.Draw(m)
            for i, ring in enumerate(self.rings):
                if len(ring) >= 3:
                    d.polygon(ring, fill=255 if i == 0 else 0)
            self._mask = m
        return self._mask

    def wash_layer(self, color, dens):
        """Lapisan RGBA wash: warna wilayah dengan alpha = dens di dalam mask."""
        lay = Image.new('RGBA', self.size, tuple(color) + (0,))
        lay.putalpha(self.mask().point(lambda v: int(v * dens)))
        return lay

    def outline_layer(self, color, width=2, alpha=255):
        """Lapisan RGBA outline: garis tepi poligon vektor (bukan tepi raster),
        jadi ketebalan/warna outline bisa diganti tanpa menyentuh base/wash."""
        lay = Image.new('RGBA', self.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        for ring in self.rings:
            if len(ring) >= 2:
                d.line(list(ring) + [ring[0]], fill=tuple(color) + (alpha,),
                       width=max(1, int(width)), joint='curve')
        return lay


LAYER_ORDER = ('base', 'wilayah', 'label', 'pasukan', 'efek')


class LayerStack:
    """Lapisan terpisah per shot, dikomposit urut LAYER_ORDER.

    base (dari BaseCache) dan wilayah (dari VectorMask) bisa dipakai
    ulang antar shot; label/pasukan/efek digambar per shot. Mengganti
    satu lapisan tidak menyentuh lapisan lain.
    """

    def __init__(self, size):
        self.size = size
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
    (jenis, ukuran terkuantisasi, varian), lalu di-stamp berulang.

    draw_fn(draw, cx, cy, size) menggambar glyph berpusat alas di (cx, cy)
    pada kanvas sprite; varian dibatasi (pool kecil) supaya glyph tidak
    seragam persis tapi tetap bisa dipakai ulang. Sprite disimpan dengan
    jangkar alas-tengah, stamp menempelkannya di (x, y) alas glyph.
    """

    def __init__(self, variants=8):
        self.variants = max(1, int(variants))
        self._sprites = {}

    def sprite(self, kind, size, variant, draw_fn):
        s = max(2, int(round(size)))
        key = (kind, s, int(variant) % self.variants)
        if key not in self._sprites:
            pad = s
            img = Image.new('RGBA', (4 * s, 3 * s), (0, 0, 0, 0))
            draw_fn(ImageDraw.Draw(img), 2 * s, 3 * s - pad // 2, s)
            self._sprites[key] = (img, 2 * s, 3 * s - pad // 2)
        return self._sprites[key]

    def stamp(self, layer, kind, x, y, size, variant, draw_fn):
        img, ax, ay = self.sprite(kind, size, variant, draw_fn)
        layer.alpha_composite(img, (int(round(x - ax)), int(round(y - ay))))
