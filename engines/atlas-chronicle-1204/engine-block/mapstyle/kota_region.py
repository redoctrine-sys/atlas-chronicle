"""Kota kecil tambahan region kepadatan nomor 2 TERKUNCI.

Vonis Skipper 2026-12-21 19:36 menambah jumlah kota region,
19:42 atas contact-sheet-tambah-kota-region memilih "No 2"
(France 10 kota, Konstantinopel 8 kota pada frame acuan).
Daftar kota kecil bersejarah adalah data resmi engine per
region di ../data/kota-kecil-region.json, bukan daftar harness.
Aktif hanya lewat style.kota_tambah {"level": 2} pada shot
region hierarki label episode 2+; tanpa konfigurasi jalur lama
persis. Kota penting/cerita tetap prioritas, kota tambahan
prioritas terendah dan mengalah ke label negara.
"""
import json
import os

_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                     '..', 'data', 'kota-kecil-region.json')
_CACHE = None


def _data():
    global _CACHE
    if _CACHE is None:
        with open(_PATH, encoding='utf-8') as f:
            _CACHE = json.load(f)
    return _CACHE


def kota_tambahan(level, bbox=None, level_peta="region"):
    """[(nama, lon, lat, peran)] kota resmi level terkunci.

    bbox=(lon0, lat0, lon1, lat1) membatasi ke region yang
    kotaknya beririsan frame; tanpa bbox semua region level itu.
    Level selain level terkunci di data tidak mengarang kota.
    """
    data = _data()
    if int(level or 0) != int(data.get('level_terkunci', 0)):
        return []
    out = []
    for reg in data.get(level_peta, data.get('region', {})).values():
        rb = reg.get('bbox')
        if bbox and rb and (rb[2] < bbox[0] or rb[0] > bbox[2]
                            or rb[3] < bbox[1] or rb[1] > bbox[3]):
            continue
        for kota in reg.get('kota', []):
            nama, lon, lat = kota[:3]
            peran = kota[3] if len(kota) > 3 else 'tambahan'
            if bbox and not (bbox[0] <= lon <= bbox[2]
                             and bbox[1] <= lat <= bbox[3]):
                continue
            out.append((nama, float(lon), float(lat), peran))
    return out
