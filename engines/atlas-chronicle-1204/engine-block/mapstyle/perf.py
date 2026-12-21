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
