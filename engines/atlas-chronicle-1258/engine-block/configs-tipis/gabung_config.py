#!/usr/bin/env python3
"""Gabung config tipis Atlas Chronicle 1258 menjadi config bentuk lama.

Urutan lapisan: gaya-terkunci.json -> episode.json -> blokNN.json

Semantik:
  * dict + dict  : digabung rekursif, lapisan lebih spesifik menang;
  * list, skalar : diganti utuh (list tidak pernah digabung per elemen);
  * null         : nilai biasa, BUKAN penanda hapus;
  * _hapus       : hanya di blokNN.json -> pengecualian._hapus, daftar path
                   bertitik yang dibuang dari hasil. Path yang tidak ada =
                   galat. Dict induk yang jadi kosong AKIBAT hapus ikut
                   dibuang (mis. fixes.terrarium membuang "fixes").
  * {NN}         : hanya di string episode.json, diganti nomor blok 2 digit.

Kunci blokNN.json: nomor, tahun, kota, warna, base, judul, pengecualian.
Pemetaan ke skema lama:
  nomor -> block.number          tahun -> block.snapshot_year
  kota  -> style.cities          warna.realm_palette -> style.realm_palette
                                 warna.spec -> style.spec
  base.war   -> style.war_micro_terkunci.base_war_asset
  base.micro -> style.war_micro_terkunci.base_micro_asset
  judul -> metadata tipis saja; skema lama tidak punya field judul.

Pakai:
  gabung_config.py 4                      # satu blok ke stdout
  gabung_config.py 4 --keluar /tmp/a.json # ke file
  gabung_config.py --semua --keluar DIR   # blok00..24 ke folder
"""
import argparse
import copy
import json
import re
import sys
from pathlib import Path

DI_SINI = Path(__file__).resolve().parent
CONFIG_LAMA = DI_SINI.parent / 'configs'

KUNCI_BLOK = {'nomor', 'tahun', 'kota', 'warna', 'base', 'judul', 'pengecualian'}
PETA = {
    'nomor': 'block.number',
    'tahun': 'block.snapshot_year',
    'kota': 'style.cities',
}
PETA_SUB = {
    'warna': {'realm_palette': 'style.realm_palette', 'spec': 'style.spec'},
    'base': {'war': 'style.war_micro_terkunci.base_war_asset',
             'micro': 'style.war_micro_terkunci.base_micro_asset'},
}


class GalatConfig(ValueError):
    pass


def baca(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def gabung(bawah, atas):
    """Deep merge tanpa mengubah masukan."""
    hasil = copy.deepcopy(bawah)
    for k, v in atas.items():
        if isinstance(v, dict) and isinstance(hasil.get(k), dict):
            hasil[k] = gabung(hasil[k], v)
        else:
            hasil[k] = copy.deepcopy(v)
    return hasil


def hapus(data, path):
    """Buang path bertitik; pangkas dict induk yang jadi kosong."""
    jejak, simpul = [], data
    bagian = path.split('.')
    for k in bagian:
        if not isinstance(simpul, dict) or k not in simpul:
            raise GalatConfig('_hapus: path tidak ada: %s' % path)
        jejak.append((simpul, k))
        simpul = simpul[k]
    induk, k = jejak.pop()
    del induk[k]
    while jejak and not induk:
        induk, k = jejak.pop()
        del induk[k]


def _ada(data, path):
    for k in path.split('.'):
        if not isinstance(data, dict) or k not in data:
            return False
        data = data[k]
    return True


def _bungkus(path, nilai):
    for k in reversed(path.split('.')):
        nilai = {k: nilai}
    return nilai


def _isi_nn(x, nn):
    if isinstance(x, dict):
        return {k: _isi_nn(v, nn) for k, v in x.items()}
    if isinstance(x, list):
        return [_isi_nn(v, nn) for v in x]
    if isinstance(x, str):
        return x.replace('{NN}', nn)
    return x


def susun(gaya, episode, blok):
    """Gabungkan tiga lapisan (dict) menjadi config bentuk lama."""
    asing = set(blok) - KUNCI_BLOK
    if asing:
        raise GalatConfig('kunci blok tidak diizinkan: %s' % sorted(asing))
    nomor = blok.get('nomor')
    if type(nomor) is not int or nomor < 0:
        raise GalatConfig('nomor blok wajib bilangan bulat >= 0: %r' % nomor)

    hasil = gabung(gaya, _isi_nn(episode, '%02d' % nomor))
    pengecualian = copy.deepcopy(blok.get('pengecualian', {}))
    daftar_hapus = pengecualian.pop('_hapus', [])

    semantik = [(path, blok[k]) for k, path in PETA.items() if k in blok]
    for k, sub in PETA_SUB.items():
        if k not in blok:
            continue
        asing = set(blok[k]) - set(sub)
        if asing:
            raise GalatConfig('subkunci %s tidak dikenal: %s' % (k, sorted(asing)))
        semantik += [(sub[s], v) for s, v in blok[k].items()]

    for path, nilai in semantik:
        if _ada(pengecualian, path):
            raise GalatConfig('%s diisi ganda (kunci semantik dan pengecualian)' % path)
        hasil = gabung(hasil, _bungkus(path, nilai))
    hasil = gabung(hasil, pengecualian)
    for path in daftar_hapus:
        hapus(hasil, path)
    return hasil


def gabung_blok(nomor, folder=DI_SINI):
    folder = Path(folder)
    blok = baca(folder / ('blok%02d.json' % nomor))
    if blok.get('nomor') != nomor:
        raise GalatConfig('blok%02d.json berisi nomor %r' % (nomor, blok.get('nomor')))
    return susun(baca(folder / 'gaya-terkunci.json'), baca(folder / 'episode.json'), blok)


def teks_json(cfg):
    return json.dumps(cfg, ensure_ascii=False, indent=1) + '\n'


def main(argv=None):
    ap = argparse.ArgumentParser(description='Gabung config tipis ke bentuk lama.')
    ap.add_argument('blok', nargs='*', type=int, help='nomor blok (0..24)')
    ap.add_argument('--semua', action='store_true', help='semua blokNN.json di folder ini')
    ap.add_argument('--keluar', help='file .json (satu blok) atau folder; tanpa ini ke stdout')
    a = ap.parse_args(argv)
    if a.semua == bool(a.blok):
        ap.error('beri nomor blok ATAU --semua')
    nomor = sorted(int(p.stem[4:]) for p in DI_SINI.glob('blok*.json')
                   if re.fullmatch(r'blok\d\d', p.stem)) if a.semua else a.blok
    if not a.keluar:
        if len(nomor) != 1:
            ap.error('lebih dari satu blok wajib --keluar <folder>')
    try:
        hasil = [(n, gabung_blok(n)) for n in nomor]
    except (GalatConfig, OSError, json.JSONDecodeError) as e:
        print('GALAT: %s' % e, file=sys.stderr)
        return 1
    if not a.keluar:
        sys.stdout.write(teks_json(hasil[0][1]))
        return 0
    keluar = Path(a.keluar).resolve()
    satu_file = len(hasil) == 1 and keluar.suffix == '.json'
    tujuan = keluar.parent if satu_file else keluar
    for terlarang in (CONFIG_LAMA, DI_SINI):
        if tujuan == terlarang:
            ap.error('--keluar tidak boleh ke folder config sumber: %s' % terlarang)
    tujuan.mkdir(parents=True, exist_ok=True)
    for n, cfg in hasil:
        p = keluar if satu_file else tujuan / ('blok%02d.json' % n)
        p.write_text(teks_json(cfg), encoding='utf-8')
        print(p)
    return 0


if __name__ == '__main__':
    sys.exit(main())
