"""Lembar dua klaim fullscreen — Vox style versi klasik Atlas (ATURAN UJI).

Teknik Vox (satu frasa disorot, wadah kosong lalu terisi, garis kemajuan
mengikuti klaim, penghitung) dalam grammar klasik: parchment, Alegreya,
vignette Delacroix di sisi judul, garis tipis sepia tanpa robek.

Isi (kata) TIDAK ada di repo: dibaca dari berkas data di aset episode.
  {chip, judul: [2 baris], vignette, klaim: [{tempat, kalimat, sorot,
   baris: [[label, nilai], ...]}, {...}]}
Kolom sesudah klaim aktif digambar kosong tanpa nama (tidak membocorkan).
"""
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts')
PARCH, CREAM = (239, 227, 194), (248, 240, 216)
WASH, REDUP = (216, 198, 158), (224, 208, 172)
INK, MUTED = (52, 38, 24), (128, 108, 80)
RED, OLIVE, SEPIA = (168, 44, 38), (108, 116, 78), (122, 96, 64)
KOTAK = ((90, 495, 915, 1000), (1005, 495, 1830, 1000))
VIGNETTE = (1230, 152, 1830, 482)
INSET_XY = (614, 152)       # antara judul dan vignette, setinggi vignette


def font(ukuran, sc=False):
    f = ImageFont.truetype(os.path.join(
        FONTS, 'AlegreyaSC-Bold.ttf' if sc else 'Alegreya-VF.ttf'), ukuran)
    if not sc:
        f.set_variation_by_axes([470])
    return f


def _chip(d, x, y, teks, isi, rata_kanan=False):
    f = font(34, sc=True)
    w = d.textlength(teks, font=f) + 36
    x = x - w if rata_kanan else x
    d.rectangle([x, y, x + w, y + 54], fill=isi)
    d.text((x + 18, y + 7), teks, font=f, fill=CREAM)


def _bungkus(d, teks, f, maks):
    baris = ['']
    for kata in teks.split():
        coba = (baris[-1] + ' ' + kata).strip()
        if d.textlength(coba, font=f) <= maks:
            baris[-1] = coba
        else:
            baris.append(kata)
    return baris


def _kolom(d, kotak, klaim, keadaan):
    x0, y0, x1, y1 = kotak
    if keadaan == 'kosong':
        d.rectangle(kotak, fill=WASH, outline=SEPIA, width=2)
        return
    aktif = keadaan == 'terisi'
    d.rectangle(kotak, fill=CREAM if aktif else REDUP,
                outline=RED if aktif else SEPIA, width=3 if aktif else 2)
    cx, kanan = x0 + 44, x1 - 44
    ft, fk = font(66, sc=True), font(52)
    if aktif:
        d.rectangle([cx - 6, y0 + 36, cx + 18 + d.textlength(
            klaim['tempat'], font=ft), y0 + 122], fill=RED)
    d.text((cx + 6 * aktif, y0 + 44), klaim['tempat'], font=ft,
           fill=CREAM if aktif else MUTED)
    y, sorot = y0 + 142, klaim['sorot']
    baris = _bungkus(d, klaim['kalimat'], fk, kanan - cx)
    if not any(sorot in b for b in baris):
        raise ValueError('frasa sorot terpotong baris: %r' % sorot)
    for b in baris:
        warna = INK if aktif else MUTED
        if aktif and sorot in b:
            pra, pasca = b.split(sorot, 1)
            hx = cx + d.textlength(pra, font=fk)
            hw = d.textlength(sorot, font=fk)
            d.rectangle([hx - 4, y + 4, hx + hw + 8, y + 66], fill=RED)
            d.text((cx, y), pra, font=fk, fill=warna)
            d.text((hx + 2, y), sorot, font=fk, fill=CREAM)
            d.text((hx + hw + 8, y), pasca, font=fk, fill=warna)
        else:
            d.text((cx, y), b, font=fk, fill=warna)
        y += 66
    d.line([cx, y + 12, kanan, y + 12], fill=SEPIA, width=1)
    y += 34
    fl, fv = font(32, sc=True), font(44)
    for label, nilai in klaim['baris']:
        d.text((cx, y + 8), label, font=fl, fill=RED if aktif else MUTED)
        d.text((cx + 190, y), nilai, font=fv, fill=INK if aktif else MUTED)
        y += 56
    if y > y1:
        raise ValueError('%s: isi melewati kolom' % klaim['tempat'])


def gambar(isi, kolom, akar_aset, inset=None):
    """PIL 1920x1080. kolom = keadaan tiap kolom: terisi/redup/kosong."""
    im = Image.new('RGB', (W, H), PARCH)
    d = ImageDraw.Draw(im)
    aktif = kolom.index('terisi')
    d.rectangle([26, 26, W - 26, H - 26], outline=SEPIA, width=2)
    _chip(d, 90, 70, isi['chip'], RED)
    _chip(d, W - 90, 70, '%d / %d' % (aktif + 1, len(kolom)), OLIVE, True)
    for y, t in zip((152, 258), isi['judul']):
        d.text((90, y), t, font=font(92), fill=INK)
    for i in range(len(kolom)):
        x = 94 + i * 210
        d.rectangle([x, 392, x + 186, 408], outline=SEPIA, width=2,
                    fill=RED if i == aktif else MUTED if i < aktif else None)
    vig = Image.open(os.path.join(akar_aset, isi['vignette'])).convert('RGB')
    x0, y0, x1, y1 = VIGNETTE
    s = max((x1 - x0) / vig.width, (y1 - y0) / vig.height)
    vig = vig.resize((round(vig.width * s), round(vig.height * s)),
                     Image.LANCZOS)
    a, b = (vig.width - x1 + x0) // 2, (vig.height - y1 + y0) // 2
    im.paste(vig.crop((a, b, a + x1 - x0, b + y1 - y0)), (x0, y0))
    d.rectangle(VIGNETTE, outline=SEPIA, width=2)
    if inset is not None:
        im.paste(inset, INSET_XY, inset)
    for kotak, klaim, keadaan in zip(KOTAK, isi['klaim'], kolom):
        _kolom(d, kotak, klaim, keadaan)
    return im
