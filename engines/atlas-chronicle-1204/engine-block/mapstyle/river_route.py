"""River route ep2+ (Skipper 2026-12-21 19:48 cek river route,
19:51 "Perbaiki. Ini nanti utnyk semua wilayah kan? Ga cuma
france dan byzantoum?"): seleksi sungai PER SUNGAI UTUH
(nama terseragam) untuk SEMUA wilayah region episode 2+, bukan
per potongan segmen dan bukan hanya France/Byzantium.

Aturan terkunci:
- Ambang panjang busur km (haversine) total potongan satu nama
  terseragam di dalam frame, bukan derajat Euclidean lon/lat:
  region >= 120 km. Sungai utara-selatan tidak lagi dirugikan
  dibanding timur-barat (Sakarya 208 km, Schelde 231 km,
  Yonne 219 km, Simav 147 km tampil lagi).
- Lolos ambang = SEMUA potongan nama itu di frame digambar,
  jadi sungai tidak terpotong di tengah darat karena potongan
  kelanjutannya gugur sendiri (Loire, Maas, Rhine menyambung).
- Sungai cerita (disebut VO / data-shot sungai_cerita /
  label_sungai) digambar eksplisit walau di bawah ambang.
- Nama ganda sungai yang sama diseragamkan satu nama dan satu
  label "Nama R." (Rhin/Rhein -> Rhine, Al Furat -> Euphrates).
- Anchor label di tengah PANJANG BUSUR potongan terpanjang,
  sudut dari jendela busur di sekitarnya (draw_label_sungai).
Garis (landscape.py) dan label (label_hierarki.sungai_tergambar)
memakai seleksi yang sama dari modul ini, jadi label tidak
pernah melayang tanpa garis dan garis tidak pernah tanpa nama.
Geometri Natural Earth ne_10m_rivers_lake_centerlines, nama
dari properti name data itu sendiri, tidak dikarang.
"""
import json
import math
import os

# Ambang km busur per level (region terkunci 120 km; tactical/war
# setara kasar ambang derajat lama, ikut satuan km supaya adil
# arah mata angin, visual tactical/war belum dikunci terpisah).
# Micro level resmi ep2+ (Skipper 2026-12-22 16:05 memilih B zoom 30 km +
# sungai Cannae khusus micro, menggantikan 60 km): ambang 8 km supaya
# sungai mekanisme (busur Tigris di frame micro 30 km Baghdad) tidak
# gugur jatuh ke ambang region 120 km.
AMBANG_KM = {'region': 120.0, 'tactical': 60.0, 'war': 25.0, 'micro': 8.0}
# Nama ganda satu sungai -> satu nama tampil.
NAMA_SERAGAM = {'Rhin': 'Rhine', 'Rhein': 'Rhine',
                'Al Furat': 'Euphrates'}
_NE = {}


def nama_seragam(nama):
    n = str(nama or '').strip()
    if n.startswith('R. '):
        n = n[3:].strip()
    if n.endswith(' R.'):
        n = n[:-3].strip()
    return NAMA_SERAGAM.get(n, n)


def _kunci(nama):
    return nama_seragam(nama).casefold()


def _hav_km(a, b):
    p1, p2 = math.radians(a[1]), math.radians(b[1])
    dp, dl = p2 - p1, math.radians(b[0] - a[0])
    h = (math.sin(dp / 2) ** 2
         + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2)
    return 2 * 6371.0 * math.asin(min(1.0, math.sqrt(h)))


def panjang_km(coords):
    """Panjang busur km satu potongan lon/lat."""
    cs = list(coords)
    return sum(_hav_km(cs[i], cs[i + 1]) for i in range(len(cs) - 1))


def _muat(data_dir):
    if data_dir not in _NE:
        from shapely.geometry import shape
        path = os.path.join(
            data_dir, 'ne_10m_rivers_lake_centerlines.geojson')
        d = json.load(open(path, encoding='utf8'))
        _NE[data_dir] = [(f['properties'].get('name'),
                          shape(f['geometry']))
                         for f in d['features']]
    return _NE[data_dir]


def pilih_sungai(bbox, data_dir, level='region', min_km=None,
                 sungai_cerita=()):
    """Sungai yang digambar di frame bbox (lon0,lat0,lon1,lat1).

    Mengembalikan daftar dict per nama terseragam:
    {nama, teks 'Nama R.', total_km, potongan [coords lon/lat],
     terpanjang coords, cerita bool}, urut total_km menurun.
    Lolos bila total busur di frame >= ambang km level, atau
    nama ada di sungai_cerita (eksplisit walau di bawah ambang).
    Semua potongan nama yang lolos ikut, sekecil apa pun
    (>= 1 km; serpihan < 1 km dibuang), supaya rute menyambung.
    """
    from shapely.geometry import box as _box
    ambang = AMBANG_KM.get(level, 120.0) if min_km is None else min_km
    cerita = {_kunci(x.get('text') or x.get('name') or x)
              if isinstance(x, dict) else _kunci(x)
              for x in (sungai_cerita or ())}
    cerita.discard('')
    bb = _box(*bbox)
    grup = {}
    for nama, geom in _muat(data_dir):
        if not nama:
            continue
        gi = geom.intersection(bb)
        for ls in (gi.geoms if hasattr(gi, 'geoms') else [gi]):
            if ls.is_empty or ls.geom_type != 'LineString':
                continue
            cs = [[float(x), float(y)] for x, y in ls.coords]
            km = panjang_km(cs)
            if km < 1.0:
                continue
            g = grup.setdefault(
                _kunci(nama),
                dict(nama=nama_seragam(nama), total_km=0.0,
                     potongan=[]))
            g['total_km'] += km
            g['potongan'].append((km, cs))
    out = []
    for kunci, g in grup.items():
        is_cerita = kunci in cerita
        if g['total_km'] < ambang and not is_cerita:
            continue
        pot = sorted(g['potongan'], key=lambda p: -p[0])
        out.append(dict(
            nama=g['nama'], teks=f"{g['nama']} R.",
            total_km=g['total_km'], cerita=is_cerita,
            potongan=[cs for _km, cs in pot],
            terpanjang=pot[0][1]))
    out.sort(key=lambda r: -r['total_km'])
    return out
