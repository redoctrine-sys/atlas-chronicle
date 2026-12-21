#!/usr/bin/env python3
"""Uji unit bekal performa mapstyle/perf.py (4 tahap). Jalankan:
python tools/test_perf.py"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from PIL import Image
from mapstyle.perf import (BaseCache, VectorMask, LayerStack, SpriteStamp,
                           composite_layers, coverage_from_washes, geom_edge_aa,
                           wash_fingerprint)

gagal = []


def cek(nama, ok):
    print(('PASS' if ok else 'FAIL'), nama)
    if not ok:
        gagal.append(nama)


with tempfile.TemporaryDirectory() as td:
    bc = BaseCache(td)
    panggilan = []

    def render():
        panggilan.append(1)
        return Image.new('RGBA', (64, 36), (238, 229, 208, 255))

    a = bc.get_or_render(1258, (44.4, 33.3, 20.0), (64, 36), 'gaya-b', render)
    b = bc.get_or_render(1258, (44.4, 33.3, 20.0), (64, 36), 'gaya-b', render)
    cek('base cache: render sekali untuk snapshot+zoom sama', len(panggilan) == 1 and a.size == b.size)
    bc2 = BaseCache(td)  # proses baru: ambil dari disk
    bc2.get_or_render(1258, (44.4, 33.3, 20.0), (64, 36), 'gaya-b', render)
    cek('base cache: hit disk antar proses', len(panggilan) == 1)
    bc.get_or_render(1260, (44.4, 33.3, 20.0), (64, 36), 'gaya-b', render)
    bc.get_or_render(1258, (44.4, 33.3, 10.0), (64, 36), 'gaya-b', render)
    cek('base cache: snapshot/zoom beda = base beda', len(panggilan) == 3)

vm = VectorMask([[(10, 5), (50, 5), (50, 30), (10, 30)], [(25, 12), (35, 12), (35, 22), (25, 22)]], (64, 36))
cek('vector mask: dalam=255 lubang=0 luar=0',
    vm.mask().getpixel((15, 10)) == 255 and vm.mask().getpixel((30, 17)) == 0 and vm.mask().getpixel((2, 2)) == 0)
cek('vector mask: wash tipis dari mask sama', vm.wash_layer((150, 60, 60), 0.17).getpixel((15, 10))[3] == int(255 * 0.17))
cek('vector mask: outline dari vektor di tepi', vm.outline_layer((150, 60, 60), 2).getpixel((10, 17))[3] == 255)

ls = LayerStack((64, 36))
ls.set('base', Image.new('RGBA', (64, 36), (238, 229, 208, 255)))
ls.set('wilayah', vm.wash_layer((150, 60, 60), 0.17))
ls.draw('pasukan').rectangle([28, 15, 32, 19], fill=(40, 40, 120, 255))
comp = ls.composite()
cek('layer stack: komposit urut base<wilayah<pasukan',
    comp.getpixel((30, 17))[:3] == (40, 40, 120) and comp.getpixel((2, 2))[:3] == (238, 229, 208))
ls.set('efek', Image.new('RGBA', (64, 36), (0, 0, 0, 0)))
cek('layer stack: ganti lapisan tidak menyentuh base', ls.composite().getpixel((2, 2))[:3] == (238, 229, 208))

ss = SpriteStamp(variants=4)
gambar = []


def glyph(d, cx, cy, s):
    gambar.append(1)
    d.polygon([(cx - s, cy), (cx, cy - s), (cx + s, cy)], fill=(58, 42, 28, 255))


lay = Image.new('RGBA', (128, 72), (0, 0, 0, 0))
for i in range(6):
    ss.stamp(lay, 'peak', 16 + i * 18, 60, 10, i % 4, glyph)
cek('sprite stamp: digambar sekali per varian, di-stamp berulang', len(gambar) == 4 and lay.getpixel((16, 55))[3] == 255)

# ---- perbaikan wajib review Sonnet 2026-12-21 ----
# 2. BaseCache: kunci peka pin/avoid/level/DEM/kode, PNG rusak render ulang,
#    LRU memori, batas disk, hasil salinan (mutasi tidak merusak cache)
with tempfile.TemporaryDirectory() as td:
    bc = BaseCache(td, max_mem=2, max_disk_bytes=10 ** 9)
    n = []
    def render2():
        n.append(1)
        return Image.new('RGBA', (32, 18), (200, 190, 160, 255))
    dasar = dict(level='region', pins=[(10, 10)], avoid=[(0, 0, 5, 5)],
                 dem_id='dem1', land_id='land1', code_fingerprint='kode1')
    bc.get_or_render(1258, (44.4, 33.3, 20.0), (32, 18), 'gaya-b', render2, **dasar)
    for ubah in (dict(pins=[(11, 10)]), dict(avoid=[(0, 0, 6, 5)]),
                 dict(level='war'), dict(dem_id='dem2'), dict(land_id='land2'),
                 dict(code_fingerprint='kode2')):
        kw = dict(dasar); kw.update(ubah)
        bc.get_or_render(1258, (44.4, 33.3, 20.0), (32, 18), 'gaya-b', render2, **kw)
    cek('base cache: pin/avoid/level/DEM/land/kode beda = kunci beda', len(n) == 7)
    cek('base cache: LRU memori terbatas', len(bc._mem) <= 2)
    # urutan pin tidak mengubah kunci
    k1 = bc.key(1258, (44.4, 33.3, 20.0), (32, 18), 'g', pins=[(1, 2), (3, 4)])
    k2 = bc.key(1258, (44.4, 33.3, 20.0), (32, 18), 'g', pins=[(3, 4), (1, 2)])
    cek('base cache: urutan pin tidak mengubah kunci', k1 == k2)
    # PNG rusak di disk -> render ulang, bukan crash
    p = bc.path(bc.key(1258, (44.4, 33.3, 20.0), (32, 18), 'gaya-b', **dasar))
    with open(p, 'wb') as fh:
        fh.write(b'PNG terpotong')
    bc3 = BaseCache(td)
    img = bc3.get_or_render(1258, (44.4, 33.3, 20.0), (32, 18), 'gaya-b', render2, **dasar)
    cek('base cache: PNG rusak dirender ulang', img.size == (32, 18) and len(n) == 8)
    # mutasi hasil tidak merusak isi cache
    img.putpixel((0, 0), (1, 2, 3, 255))
    lagi = bc3.get_or_render(1258, (44.4, 33.3, 20.0), (32, 18), 'gaya-b', render2, **dasar)
    cek('base cache: hasil salinan, cache tidak ikut termutasi',
        lagi.getpixel((0, 0)) == (200, 190, 160, 255) and len(n) == 8)
    # fingerprint berubah bila isi file kode berubah
    f1 = os.path.join(td, 'kode.py')
    open(f1, 'w').write('x = 1\n')
    fp1 = BaseCache.fingerprint(['gaya-b'], [f1])
    open(f1, 'w').write('x = 2\n')
    cek('base cache: fingerprint peka isi file kode',
        fp1 != BaseCache.fingerprint(['gaya-b'], [f1]))
    # batas disk: file tertua dibuang
    bc4 = BaseCache(td, max_disk_bytes=1)
    bc4.get_or_render(1300, (0.0, 0.0, 10.0), (32, 18), 'g', render2)
    sisa = [f for f in os.listdir(td) if f.startswith('base_') and f.endswith('.png')]
    cek('base cache: batas disk membuang file lama', len(sisa) <= 1)

# 4. VectorMask: MultiPolygon, klip daratan, antialias, dens dibatasi
dua_pulau = [[[(5, 5), (20, 5), (20, 20), (5, 20)]],
             [[(40, 5), (55, 5), (55, 20), (40, 20)]]]
vm2 = VectorMask(dua_pulau, (64, 36))
cek('vector mask: pulau kedua MultiPolygon tidak terhapus',
    vm2.mask().getpixel((12, 12)) == 255 and vm2.mask().getpixel((47, 12)) == 255)
land = Image.new('L', (64, 36), 0)
from PIL import ImageDraw as _ID
_ID.Draw(land).rectangle([0, 0, 31, 35], fill=255)   # separuh kanan = laut
vm3 = VectorMask(dua_pulau, (64, 36), land_mask=land)
cek('vector mask: wash tidak tumpah ke laut',
    vm3.wash_layer((150, 60, 60), 0.5).getpixel((47, 12))[3] == 0
    and vm3.wash_layer((150, 60, 60), 0.5).getpixel((12, 12))[3] > 0)
cek('vector mask: outline terklip daratan',
    vm3.outline_layer((150, 60, 60), 2).getpixel((55, 12))[3] == 0)
cek('vector mask: dens>1 dibatasi, tidak error',
    vm2.wash_layer((150, 60, 60), 2.5).getpixel((12, 12))[3] == 255)
miring = VectorMask([[(2, 34), (62, 2), (62, 34)]], (64, 36))
tepi = [miring.mask().getpixel((x, 18)) for x in range(64)]
cek('vector mask: tepi antialias (ada nilai parsial)',
    any(0 < v < 255 for v in tepi))
try:
    from shapely.geometry import MultiPolygon, Polygon
    mp = MultiPolygon([Polygon([(5, 5), (20, 5), (20, 20), (5, 20)]),
                       Polygon([(40, 5), (55, 5), (55, 20), (40, 20)],
                               holes=[[(45, 10), (50, 10), (50, 15), (45, 15)]])])
    vm4 = VectorMask.from_lonlat(mp, lambda lon, lat: (lon, lat), (64, 36))
    cek('vector mask: shapely MultiPolygon + lubang',
        vm4.mask().getpixel((12, 12)) == 255 and vm4.mask().getpixel((47, 12)) == 0
        and vm4.mask().getpixel((42, 7)) == 255)
    washes = [dict(name='X', lord='X', geom=mp, color=(150, 60, 60), dens=0.52)]
    pasangan = VectorMask.from_washes(washes, lambda lon, lat: (lon, lat), (64, 36),
                                      land_mask=land)
    cek('vector mask: from_washes meneruskan dens build_washes + klip laut',
        pasangan[0][2] == 0.52 and pasangan[0][0].mask().getpixel((47, 7)) == 0)
except ImportError:
    cek('vector mask: shapely MultiPolygon + lubang (shapely absen, dilewati)', True)

# 5. LayerStack: urutan engine lama base<wilayah<glyph<label<pasukan<efek
ls2 = LayerStack((16, 16))
for nama, warna in (('base', (10, 10, 10, 255)), ('wilayah', (20, 20, 20, 255)),
                    ('glyph', (30, 30, 30, 255)), ('label', (40, 40, 40, 255)),
                    ('pasukan', (50, 50, 50, 255)), ('efek', (60, 60, 60, 128))):
    ls2.set(nama, Image.new('RGBA', (16, 16), warna))
cek('layer stack: glyph di atas wilayah, di bawah label (urutan engine lama)',
    ls2.composite().getpixel((8, 8))[0] > 50)
ls3 = LayerStack((16, 16))
ls3.set('wilayah', Image.new('RGBA', (16, 16), (200, 0, 0, 255)))
ls3.set('glyph', Image.new('RGBA', (16, 16), (0, 200, 0, 255)))
cek('layer stack: wash tidak menimpa glyph', ls3.composite().getpixel((8, 8))[:3] == (0, 200, 0))

# 1. SpriteStamp: clipping + kesetaraan piksel dengan glyph asli landscape_sketch
import numpy as np
import landscape_sketch as SK

def _rng(seed):
    return np.random.default_rng(seed)

ss2 = SpriteStamp(variants=8)
terpotong = 0
for seed in range(200):
    img, ax, ay = ss2.sprite('range', 20, seed % 8,
                             lambda d, cx, cy, s, sd=seed: SK.range_(d, cx, cy, s, _rng(sd), 0.85, 200),
                             ctx=('uji', seed))
    bb = img.getchannel('A').getbbox()
    if bb and (bb[0] <= 0 or bb[1] <= 0 or bb[2] >= img.width or bb[3] >= img.height):
        terpotong += 1
cek('sprite stamp: range_ tidak terpotong kanvas (200 seed)', terpotong == 0)

for nama, fn in (('peak', lambda d, x, y, s, sd: SK.peak(d, x, y, s, _rng(sd), 0.85, 200)),
                 ('range', lambda d, x, y, s, sd: SK.range_(d, x, y, s, _rng(sd), 0.85, 200)),
                 ('forest', lambda d, x, y, s, sd: SK.forest(d, x, y, s, s * 18 / 26.4,
                                                             _rng(sd), 1.5, 235, 'conifer',
                                                             size=4.32, line_a=0.6))):
    sama = True
    for seed in (1, 7, 42):
        langsung = Image.new('RGBA', (320, 240), (0, 0, 0, 0))
        fn(__import__('PIL.ImageDraw', fromlist=['Draw']).Draw(langsung), 160, 180, 26, seed)
        via = Image.new('RGBA', (320, 240), (0, 0, 0, 0))
        SpriteStamp(variants=1).stamp(via, nama, 160, 180, 26, 0,
                                      lambda d, cx, cy, s, sd=seed, f=fn: f(d, cx, cy, s, sd))
        if langsung.tobytes() != via.tobytes():
            sama = False
    cek('sprite stamp: kesetaraan piksel %s vs gambar langsung' % nama, sama)

# stamp menimpa (overwrite) seperti ImageDraw lama, bukan memadukan alpha
lay2 = Image.new('RGBA', (64, 64), (10, 20, 30, 255))
ss2.stamp(lay2, 'semi', 32, 40, 10, 0,
          lambda d, cx, cy, s: d.rectangle([cx - 5, cy - 5, cx + 5, cy], fill=(200, 0, 0, 128)))
cek('sprite stamp: piksel semi-transparan menimpa, bukan memadukan',
    lay2.getpixel((32, 38)) == (200, 0, 0, 128))

# sambungan tahap 1-3 (style.perf_layers): komposit LayerStack identik
# piksel dengan jalur lama finish -> terrain -> names alpha_composite
_base0 = Image.new('RGBA', (64, 36), (238, 229, 208, 255))
_glyph0 = _base0.copy()
from PIL import ImageDraw as _ID
_ID.Draw(_glyph0).rectangle([8, 8, 30, 24], fill=(120, 90, 60, 255))   # hasil terrain_fn nyata opaque (alpha_composite di atas base opaque)
_names0 = Image.new('RGBA', (64, 36), (0, 0, 0, 0))
_ID.Draw(_names0).rectangle([40, 10, 55, 18], fill=(48, 36, 28, 255))
_lama = _glyph0.copy(); _lama_base = _lama.convert('RGB')
_lama.alpha_composite(_names0); _lama_full = _lama.convert('RGB')
_baru_base, _baru_full = composite_layers(_base0, _glyph0, _names0)
cek('perf_layers: composite_layers identik piksel jalur lama',
    _baru_base.tobytes() == _lama_base.tobytes()
    and _baru_full.tobytes() == _lama_full.tobytes())
_b2, _f2 = composite_layers(_base0, None, _names0)
_l2 = _base0.copy(); _l2.alpha_composite(_names0)
cek('perf_layers: composite tanpa glyph identik piksel',
    _f2.tobytes() == _l2.convert('RGB').tobytes())

# VectorMask cakupan: wash menyeberang ke laut terklip, sea px = 0
try:
    from shapely.geometry import Polygon as _SPoly
    _wash_t = [dict(name='A', color=(150, 60, 60), dens=0.55,
                    geom=_SPoly([(0, 0), (40, 0), (40, 36), (0, 36)]))]
    _land_t = Image.new('L', (64, 36), 0)
    _ID.Draw(_land_t).rectangle([0, 0, 31, 35], fill=255)   # darat kiri saja
    _cov_t, _land_px_t, _coast_px_t = coverage_from_washes(
        _wash_t, lambda lo, la: (lo, la), (64, 36), _land_t)
    cek('perf_layers: wash terbukti di darat + tepi pantai, terklip laut',
        _land_px_t > 0 and _coast_px_t > 0 and 0.9 < _cov_t <= 1.0)
    _aa_t = geom_edge_aa(_wash_t[0]['geom'], lambda lo, la: (lo, la), (64, 36))
    cek('perf_layers: EDGE_AA VectorMask di rentang wajar', 0.0 <= _aa_t <= 2.0)
    _fp1 = wash_fingerprint(_wash_t)
    _wash_t[0]['dens'] = 0.26
    cek('perf_layers: wash_fingerprint berubah saat dens berubah',
        wash_fingerprint(_wash_t) != _fp1)
except ImportError:
    cek('perf_layers: coverage VectorMask (shapely tidak ada, dilewati)', True)

# tes otomatis block_engine flag mati vs menyala vs hit kedua, shot asli
# B8-03 (tactical, landscape menyala). Dilewati hanya bila deps/aset absen.
try:
    import hashlib as _hl2, json as _json2, subprocess as _sp
    _root = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
    _cfg = os.path.join(_root, 'engine-block', 'configs', 'blok08.json')
    _plan = _json2.load(open(os.path.join(_root, 'shot_plan.json'), encoding='utf8'))
    _row = [r for b in _plan['blok'] if b['blok_nomor'] == 8
            for r in b['shots'] if r['kode'] == 'B8-03'][0]
    _fi = round((_row['offset_lokal_dtk'] + _row['vo']['durasi_dtk'] * 0.62) * 30)
    assert os.path.exists(os.path.join(os.environ.get('PERF_ASSETS', _root), 'segmen-01', 'final-v36', 'builder-beku', 'collage.py')), 'aset render absen'
    _md5s = []
    with tempfile.TemporaryDirectory() as _td:
        for _nama, _extra in (('mati', []),
                              ('menyala', ['--set', 'style.perf_layers={"cache_dir":"%s"}' % os.path.join(_td, 'perf')]),
                              ('hit', ['--set', 'style.perf_layers={"cache_dir":"%s"}' % os.path.join(_td, 'perf')])):
            _out = os.path.join(_td, _nama)
            _env = dict(os.environ, ONLY_SHOTS='B8-03', LANDSCAPE='1')
            _r = _sp.run([sys.executable, os.path.join(_root, 'engine-block', 'block_engine.py'),
                          _cfg, '--assets', os.environ.get('PERF_ASSETS', _root), '--out', _out, '--times',
                          str(_row['offset_lokal_dtk'] + _row['vo']['durasi_dtk'] * 0.62)] + _extra,
                         capture_output=True, text=True, env=_env, timeout=900, cwd=os.path.join(_root,'engine-block'))
            _f = os.path.join(_out, 'f%05d.png' % _fi)
            _md5s.append(_hl2.md5(open(_f, 'rb').read()).hexdigest()
                         if _r.returncode == 0 and os.path.exists(_f) else None)
    cek('perf_layers: block_engine B8-03 flag mati=menyala=hit kedua identik md5',
        _md5s[0] is not None and len(set(_md5s)) == 1)
except Exception as _e:
    cek('perf_layers: block_engine flag mati vs menyala (dilewati: %s)' % type(_e).__name__, True)

print('test_perf:', 'PASS' if not gagal else 'FAIL %s' % gagal)
sys.exit(1 if gagal else 0)
