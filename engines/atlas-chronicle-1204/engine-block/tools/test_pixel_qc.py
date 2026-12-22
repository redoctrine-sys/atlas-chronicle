#!/usr/bin/env python3
"""test_pixel_qc.py - kontrol positif + uji negatif gate QC piksel.

Frame sintetis 1920x1080: bersih harus PASS (0 temuan); tiap cacat
nyata yang dulu lolos gate deklarasi harus tertangkap: patch sesudah
furniture (diff), label tertutup inset, label terpotong border,
sisa ring merah castle disc, cross di shield polos, bercak patch
keputihan dekat subtitle, sudut luar tidak putih. Jalur fallback
Pillow (pakai_numpy=False) diuji juga.

Jalankan: python tools/test_pixel_qc.py   (dari engine-block/)
"""
import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from PIL import Image, ImageDraw
from mapstyle.pixel_qc import qc_frame, FURNITURE_DEFAULT

PARCHMENT = (228, 214, 182)
CREAM = (246, 238, 218)
LABEL = [dict(nama='Baghdad', rect=(880, 500, 1010, 532))]
DISC = [dict(cx=600, cy=600, r=14)]
SHIELD = [dict(nama='Abbasid', rect=(300, 300, 356, 368))]


def frame_bersih():
    """(frame jadi, frame tanpa furniture) sintetis yang sah."""
    tanpa = Image.new('RGB', (1920, 1080), PARCHMENT)
    d = ImageDraw.Draw(tanpa)
    d.ellipse([586, 586, 614, 614], fill=(178, 40, 40))     # castle disc
    d.rectangle([300, 300, 355, 367], fill=(24, 22, 20))    # shield polos
    d.rectangle([880, 500, 1009, 531], fill=(90, 70, 50))   # label
    for box in [(0, 0, 40, 40), (1880, 0, 1919, 40),
                (0, 1040, 40, 1079), (1880, 1040, 1919, 1079)]:
        d.rectangle(box, fill=(255, 255, 255))              # sudut putih
    jadi = tanpa.copy()
    d = ImageDraw.Draw(jadi)
    for r in FURNITURE_DEFAULT.values():                    # furniture
        d.rectangle([r[0], r[1], r[2] - 1, r[3] - 1], fill=CREAM)
    return jadi, tanpa


def qc(jadi, tanpa, **kw):
    kw.setdefault('label_rects', LABEL)
    kw.setdefault('castle_discs', DISC)
    kw.setdefault('shields_polos', SHIELD)
    return qc_frame(jadi, tanpa, **kw)


def main():
    gagal = []

    def cek(nama, kond, info=''):
        print(('PASS' if kond else 'FAIL'), nama, info if not kond else '')
        if not kond:
            gagal.append(nama)

    def kode(temuan):
        return {t['kode'] for t in temuan}

    # 0. KONTROL POSITIF: frame bersih = 0 temuan (numpy + fallback)
    jadi, tanpa = frame_bersih()
    t = qc(jadi, tanpa)
    cek('POSITIF frame bersih PASS', t == [], str(t))
    t = qc(jadi, tanpa, pakai_numpy=False)
    cek('POSITIF frame bersih PASS fallback Pillow', t == [], str(t))

    # 1. patch dilukis sesudah furniture di area peta -> diff
    jadi, tanpa = frame_bersih()
    ImageDraw.Draw(jadi).rectangle([1200, 600, 1339, 679],
                                   fill=(240, 232, 210))
    t = qc(jadi, tanpa)
    cek('patch sesudah furniture = DIFF_DI_LUAR_FURNITURE + bbox',
        'DIFF_DI_LUAR_FURNITURE' in kode(t)
        and any(x['bbox'] == (1200, 600, 1340, 680) for x in t), str(t))
    t = qc(jadi, tanpa, pakai_numpy=False)
    cek('patch sesudah furniture tertangkap fallback Pillow',
        'DIFF_DI_LUAR_FURNITURE' in kode(t), str(t))
    # perubahan di dalam margin 12px furniture saja = sah (bayangan)
    jadi, tanpa = frame_bersih()
    ImageDraw.Draw(jadi).rectangle([1549, 100, 1559, 200], fill=(200, 190, 170))
    t = qc(jadi, tanpa)
    cek('POSITIF perubahan dalam margin furniture PASS', t == [], str(t))

    # 2a. label tertutup inset
    jadi, tanpa = frame_bersih()
    t = qc(jadi, tanpa,
           label_rects=[dict(nama='Mosul', rect=(1600, 120, 1720, 150))])
    cek('label di bawah inset = LABEL_TERTUTUP_FURNITURE',
        'LABEL_TERTUTUP_FURNITURE' in kode(t), str(t))
    # 2b. label terpotong border (keluar area aman kiri)
    t = qc(jadi, tanpa,
           label_rects=[dict(nama='Antioch', rect=(20, 500, 180, 532))])
    cek('label keluar area aman = LABEL_KELUAR_AREA_AMAN',
        'LABEL_KELUAR_AREA_AMAN' in kode(t), str(t))

    # 3. sisa ring merah mengelilingi castle disc
    jadi, tanpa = frame_bersih()
    for img in (jadi, tanpa):
        ImageDraw.Draw(img).ellipse([600 - 21, 600 - 21, 600 + 21, 600 + 21],
                                    outline=(200, 30, 30), width=3)
    t = qc(jadi, tanpa)
    cek('ring merah di luar disc = SISA_RING_MERAH_CASTLE',
        'SISA_RING_MERAH_CASTLE' in kode(t), str(t))
    t = qc(jadi, tanpa, pakai_numpy=False)
    cek('ring merah tertangkap fallback Pillow',
        'SISA_RING_MERAH_CASTLE' in kode(t), str(t))

    # 4. cross menyusup di shield yang dinyatakan polos
    jadi, tanpa = frame_bersih()
    for img in (jadi, tanpa):
        d = ImageDraw.Draw(img)
        d.rectangle([322, 306, 333, 361], fill=(246, 239, 222))
        d.rectangle([306, 328, 349, 339], fill=(246, 239, 222))
    t = qc(jadi, tanpa)
    cek('cross di shield polos = SHIELD_POLOS_BERPATTERN',
        'SHIELD_POLOS_BERPATTERN' in kode(t), str(t))

    # 5. bercak patch persegi keputihan dekat subtitle (di luar plakat)
    jadi, tanpa = frame_bersih()
    for img in (jadi, tanpa):
        ImageDraw.Draw(img).rectangle([1260, 960, 1419, 1009],
                                      fill=(252, 250, 246))
    t = qc(jadi, tanpa)
    cek('patch keputihan dekat subtitle = PATCH_KEPUTIHAN + bbox',
        any(x['kode'] == 'PATCH_KEPUTIHAN'
            and x['bbox'] == (1260, 960, 1420, 1010) for x in t), str(t))
    t = qc(jadi, tanpa, pakai_numpy=False)
    cek('patch keputihan tertangkap fallback Pillow',
        'PATCH_KEPUTIHAN' in kode(t), str(t))

    # 6. sudut luar tidak putih
    jadi, tanpa = frame_bersih()
    for img in (jadi, tanpa):
        ImageDraw.Draw(img).rectangle([0, 0, 40, 40], fill=(120, 100, 80))
    t = qc(jadi, tanpa)
    cek('sudut kiri-atas cokelat = SUDUT_TIDAK_PUTIH',
        'SUDUT_TIDAK_PUTIH' in kode(t), str(t))

    print()
    if gagal:
        print('GAGAL %d: %s' % (len(gagal), gagal))
        return 1
    print('SEMUA PASS')
    return 0


if __name__ == '__main__':
    sys.exit(main())
