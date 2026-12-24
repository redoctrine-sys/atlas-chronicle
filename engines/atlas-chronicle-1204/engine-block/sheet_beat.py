#!/usr/bin/env python3
"""Alat susun sheet beat (lane L8): thumbnail + label DI LUAR gambar.

Label per beat (di bawah thumbnail, tidak menimpa frame): kode beat,
kata pemicu NOMOR saja, peran/level, B1 (rantai pertanyaan buka/jawab),
V3 (api nyala), X1 (alasan transisi masuk), X3 (wadah kosong/terisi),
inset 272x154, status aset. Kata VO tidak pernah masuk sheet.

Ini ALAT saja: menyusun sheet frame produksi prolog menunggu gerbang
vonis mata (plan Opus gelombang 1 bagian D), jangan dijalankan untuk itu
di lane ini. Tes memakai frame sintetis.
"""
import os
import textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
INSET_W, INSET_H = 272, 154
BG, INK, MUT = (43, 36, 29), (244, 236, 216), (196, 178, 150)


def _font(ukuran, bold=False):
    from PIL import ImageFont
    nama = 'AlegreyaSans-%s.ttf' % ('Bold' if bold else 'Regular')
    path = os.path.join(HERE, 'mapstyle', 'fonts', nama)
    if os.path.exists(path):
        return ImageFont.truetype(path, ukuran)
    return ImageFont.load_default()


def baris_label(beat, pertanyaan=()):
    """Baris label sheet satu beat (tanpa kata VO, nomor kata saja)."""
    visual = beat.get('visual') or {}
    jenis = visual.get('jenis') or ('pohon' if beat.get('pohon') else '?')
    peran = beat.get('peran_peta') or beat.get('level') or '-'
    kata = beat.get('kata') or ['?', '?']
    b1 = []
    for q in pertanyaan or ():
        if q.get('dibuka_di') == beat.get('id'):
            b1.append('%s buka' % q.get('id'))
        if q.get('dijawab_di') == beat.get('id'):
            b1.append('%s jawab' % q.get('id'))
    api = beat.get('api_nyala') or []
    v3 = 'semua' if api == 'semua' else (','.join(api) if api else '-')
    if beat.get('api_redup_semua'):
        v3 += ' (semua redup)'
    transisi = beat.get('transisi_masuk') or {}
    x1 = transisi.get('jenis') or '-'
    if transisi.get('alasan'):
        x1 += ': ' + transisi['alasan']
    wadah = beat.get('wadah') or {}
    x3 = ('%s %s' % (wadah.get('id'), wadah.get('fase'))
          if wadah else '-')
    inset = beat.get('inset') or {}
    ukuran = inset.get('ukuran') or (INSET_W, INSET_H)
    inset_teks = ('%dx%d pin %s' % (*ukuran, inset.get('pin'))
                  if inset else '-')
    aset = beat.get('aset') or {}
    status = aset.get('status') or '-'
    if aset.get('berkas'):
        status += ' ' + os.path.basename(aset['berkas'])
    return [
        '%s  kata %s-%s' % (beat.get('id', '?'), kata[0], kata[1]),
        'visual %s  peran/level %s' % (jenis, peran),
        'isi bergantian %s' % (beat.get('isi_bergantian') or '-'),
        'kamera %s' % ((beat.get('kamera') or {}).get('gerak') or '-'),
        'B1 %s' % (', '.join(b1) if b1 else '-'),
        'V3 api nyala %s' % v3,
        'X1 %s' % x1,
        'X3 wadah %s' % x3,
        'inset %s' % inset_teks,
        'aset %s' % status,
    ]


def susun_sheet(entri, kolom=4, lebar_thumb=480, pertanyaan=()):
    """Sheet PIL dari entri [{beat, frame|None, pertanyaan?}].

    Frame None = kotak kosong berlabel status aset (bukan gambar
    karangan). Label selalu di luar (di bawah) thumbnail.
    """
    from PIL import Image, ImageDraw
    if not entri:
        raise ValueError('susun_sheet: entri kosong')
    kolom = max(1, int(kolom))
    th = round(lebar_thumb * 9 / 16)
    pad, lh = 12, 19
    labels = []
    for e in entri:
        baris = []
        for teks in baris_label(e['beat'],
                                e.get('pertanyaan', pertanyaan)):
            baris += textwrap.wrap(teks, width=max(24, lebar_thumb // 9)) \
                or ['']
        labels.append(baris)
    tinggi_label = max(len(b) for b in labels) * lh + 8
    baris_n = (len(entri) + kolom - 1) // kolom
    sheet = Image.new('RGB', (kolom * (lebar_thumb + pad) + pad,
                              baris_n * (th + tinggi_label + pad) + pad), BG)
    d = ImageDraw.Draw(sheet)
    for k, e in enumerate(entri):
        x = pad + (k % kolom) * (lebar_thumb + pad)
        y = pad + (k // kolom) * (th + tinggi_label + pad)
        frame = e.get('frame')
        if frame is not None:
            sheet.paste(frame.convert('RGB').resize((lebar_thumb, th)),
                        (x, y))
        else:
            d.rectangle([x, y, x + lebar_thumb, y + th],
                        fill=(84, 74, 62), outline=MUT, width=2)
            status = (e['beat'].get('aset') or {}).get('status',
                                                       'belum-ada')
            d.text((x + 12, y + th // 2 - 10),
                   'frame belum ada: %s' % status,
                   font=_font(17, bold=True), fill=INK)
        for j, teks in enumerate(labels[k]):
            d.text((x + 2, y + th + 6 + j * lh), teks,
                   font=_font(15, bold=(j == 0)),
                   fill=INK if j == 0 else MUT)
    return sheet
