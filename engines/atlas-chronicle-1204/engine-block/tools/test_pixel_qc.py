#!/usr/bin/env python3
"""test_pixel_qc.py - kontrol positif + uji negatif gate QC piksel.

Frame sintetis 1920x1080: bersih harus PASS (0 temuan); tiap cacat
nyata yang dulu lolos gate deklarasi harus tertangkap: patch sesudah
furniture (diff), label tertutup inset, label terpotong border,
label bertumpuk antar-label (Najaf/Kufa), sungai putus sebelum
border / celah garis / ujung interior tanpa deklarasi, sisa ring
merah castle disc, cross di shield polos, bercak patch keputihan
dan blok krem panel nyasar dekat subtitle/legend (shield krem bawah
legend region final), sudut luar tidak putih. Elemen wajib per
level (anti lulus palsu Opus 2026-12-23): inset hitam/kosong,
label wajib hilang (MONGOL EMPIRE), kompas/scale bar war hilang,
banner terlarang di war (Skipper: hanya region+tactical), inset/
legend terlarang di world, dan yang tidak dinyatakan = ERROR
ketat. Metadata sidecar JSON diuji juga. Log qc-pixel-blok04.json
+ pembacanya (cek_qc_log --qc-pixel --final) diuji juga. Jalur
fallback Pillow (pakai_numpy=False) diuji juga.

Jalankan: python tools/test_pixel_qc.py   (dari engine-block/)
"""
import json, os, subprocess, sys, tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from PIL import Image, ImageDraw
from mapstyle.pixel_qc import (qc_frame, baca_metadata, FURNITURE_DEFAULT,
                               nama_log_qc, pisah_furniture)

PARCHMENT = (241, 220, 163)  # land region dosis+1 terkunci (range coklat gate); lama (228,214,182) di luar range
CREAM = (246, 238, 218)
LABEL = [dict(nama='Baghdad', rect=(880, 500, 1010, 532))]
DISC = [dict(cx=600, cy=600, r=14)]
SHIELD = [dict(nama='Abbasid', rect=(300, 300, 356, 368))]
ELEMEN = dict(FURNITURE_DEFAULT, kompas=(70, 830, 170, 930),
              scale_bar=(1560, 990, 1832, 1030))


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
    for img in (tanpa,):                                   # kompas+scale
        d = ImageDraw.Draw(img)
        d.ellipse([80, 840, 160, 920], outline=(62, 44, 28), width=3)
        d.line([(120, 845), (120, 915)], fill=(62, 44, 28), width=3)
        d.line([(85, 880), (155, 880)], fill=(62, 44, 28), width=3)
        d.rectangle([1570, 1005, 1822, 1018], outline=(62, 44, 28), width=2)
        d.rectangle([1570, 1005, 1696, 1018], fill=(62, 44, 28))
    jadi = tanpa.copy()
    d = ImageDraw.Draw(jadi)
    for r in FURNITURE_DEFAULT.values():                    # furniture
        d.rectangle([r[0], r[1], r[2] - 1, r[3] - 1], fill=CREAM)
    ix, iy = FURNITURE_DEFAULT['inset'][:2]                # isi inset peta
    d.rectangle([ix + 20, iy + 20, ix + 130, iy + 90], fill=(150, 160, 110))
    d.rectangle([ix + 150, iy + 40, ix + 250, iy + 120], fill=(172, 199, 217))
    d.rectangle([ix + 60, iy + 60, ix + 90, iy + 80], fill=(168, 52, 42))
    for nama in ('judul', 'legend', 'subtitle'):           # tinta teks panel
        x0, y0, x1, y1 = FURNITURE_DEFAULT[nama]
        for k in range(3):
            yy = y0 + 18 + k * 26
            if yy + 8 < y1:
                d.rectangle([x0 + 30, yy, x1 - 30, yy + 8],
                            fill=(62, 44, 28))
    return jadi, tanpa


def qc(jadi, tanpa, **kw):
    kw.setdefault('label_rects', LABEL)
    kw.setdefault('castle_discs', DISC)
    kw.setdefault('shields_polos', SHIELD)
    kw.setdefault('elemen', ELEMEN)
    kw.setdefault('label_wajib', ['Baghdad'])
    kw.setdefault('banner_rects', [])
    kw.setdefault('sungai', [])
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

    # 7. overlap antar-label (Najaf/Kufa): rect bertumpuk berarti
    jadi, tanpa = frame_bersih()
    t = qc(jadi, tanpa, label_rects=[
        dict(nama='Najaf', rect=(800, 900, 905, 940)),
        dict(nama='Kufa', rect=(880, 905, 965, 945))])
    cek('label bertumpuk = LABEL_TUMPANG_TINDIH',
        'LABEL_TUMPANG_TINDIH' in kode(t), str(t))
    # sentuhan halo 2px sah; boleh_tumpuk dikecualikan
    t = qc(jadi, tanpa, label_nama=['Baghdad'], label_rects=[
        dict(nama='Najaf', rect=(800, 900, 905, 940)),
        dict(nama='Kufa', rect=(903, 900, 988, 940))])
    cek('POSITIF sentuhan halo 2px PASS', t == [], str(t))
    t = qc(jadi, tanpa, label_rects=[
        dict(nama='Baghdad', rect=(880, 500, 1010, 532)),
        dict(nama='1258', rect=(990, 505, 1040, 530), boleh_tumpuk=True)])
    cek('POSITIF boleh_tumpuk PASS', t == [], str(t))

    # 7b. label kota micro terlalu jauh dari anchor kota (Skipper
    # 2026-12-23 11:00 Baghdad micro 20 km melayang di atas kota)
    jadi, tanpa = frame_bersih()
    t = qc(jadi, tanpa, level='micro', label_nama=['Baghdad'],
           label_rects=[dict(nama='Baghdad', rect=(730, 180, 970, 230),
                             anchor_kota=(954, 502),
                             maks_jarak_anchor_px=72)])
    cek('label kota micro jauh = LABEL_KOTA_TERLALU_JAUH',
        'LABEL_KOTA_TERLALU_JAUH' in kode(t), str(t))
    t = qc(jadi, tanpa, level='micro', label_nama=['Baghdad'],
           label_rects=[dict(nama='Baghdad', rect=(840, 425, 1070, 475),
                             anchor_kota=(954, 502),
                             maks_jarak_anchor_px=72)])
    cek('POSITIF label kota micro dekat anchor PASS',
        'LABEL_KOTA_TERLALU_JAUH' not in kode(t), str(t))

    # 8. sungai: garis biru utuh border-ke-border PASS
    def frame_sungai(celah=None):
        jadi, tanpa = frame_bersih()
        for img in (jadi, tanpa):
            d = ImageDraw.Draw(img)
            d.line([(60, 800), (1850, 800)], fill=(90, 130, 165), width=3)
            if celah:
                d.rectangle([celah[0], 790, celah[1], 810], fill=PARCHMENT)
        return jadi, tanpa

    SUNGAI = [dict(nama='Tigris', titik=[(60, 800), (1850, 800)],
                   ujung_awal='border', ujung_akhir='border', lebar_px=3)]
    jadi, tanpa = frame_sungai()
    t = qc(jadi, tanpa, sungai=SUNGAI)
    cek('POSITIF sungai utuh border-ke-border PASS', t == [], str(t))
    # ujung border berhenti di interior
    t = qc(jadi, tanpa, sungai=[dict(
        nama='Tigris', titik=[(60, 800), (900, 800)],
        ujung_awal='border', ujung_akhir='border', lebar_px=3)])
    cek('sungai berhenti sebelum border = SUNGAI_PUTUS_SEBELUM_BORDER',
        'SUNGAI_PUTUS_SEBELUM_BORDER' in kode(t), str(t))
    # celah garis tertutup patch di tengah
    jadi, tanpa = frame_sungai(celah=(500, 570))
    t = qc(jadi, tanpa, sungai=SUNGAI)
    cek('celah garis sungai = SUNGAI_PUTUS_CELAH',
        'SUNGAI_PUTUS_CELAH' in kode(t), str(t))
    t = qc(jadi, tanpa, sungai=SUNGAI, pakai_numpy=False)
    cek('celah garis sungai tertangkap fallback Pillow',
        'SUNGAI_PUTUS_CELAH' in kode(t), str(t))
    # ujung interior tanpa deklarasi = warn, bukan error; sumber sah
    jadi, tanpa = frame_sungai()
    t = qc(jadi, tanpa, sungai=[dict(
        nama='Karkheh', titik=[(400, 800), (1850, 800)],
        ujung_akhir='border', lebar_px=3)])
    cek('ujung interior tanpa deklarasi = warn SUNGAI_UJUNG_INTERIOR',
        any(x['kode'] == 'SUNGAI_UJUNG_INTERIOR'
            and x['tingkat'] == 'warn' for x in t)
        and not any(x['tingkat'] == 'error' for x in t), str(t))
    t = qc(jadi, tanpa, sungai=[dict(
        nama='Karkheh', titik=[(400, 800), (1850, 800)],
        ujung_awal='sumber', ujung_akhir='border', lebar_px=3)])
    cek('POSITIF ujung sumber terdeklarasi PASS', t == [], str(t))

    # 9. blok krem panel nyasar di bawah legend (shield krem region final)
    jadi, tanpa = frame_bersih()
    for img in (jadi, tanpa):
        ImageDraw.Draw(img).rectangle([1660, 380, 1690, 411], fill=CREAM)
    t = qc(jadi, tanpa)
    cek('blok krem panel bawah legend = BLOK_KREM_PANEL + bbox',
        any(x['kode'] == 'BLOK_KREM_PANEL'
            and x['bbox'] == (1660, 380, 1691, 412) for x in t), str(t))
    t = qc(jadi, tanpa, pakai_numpy=False)
    cek('blok krem panel tertangkap fallback Pillow',
        'BLOK_KREM_PANEL' in kode(t), str(t))
    # logo unit krem 25x25 di zona yang sama sah (di bawah ambang)
    jadi, tanpa = frame_bersih()
    for img in (jadi, tanpa):
        ImageDraw.Draw(img).rectangle([1660, 380, 1684, 404], fill=CREAM)
    t = qc(jadi, tanpa)
    cek('POSITIF logo krem 25x25 PASS', t == [], str(t))

    # 10. log qc-pixel-blok04.json: tulis, upsert, cakupan jujur
    with tempfile.TemporaryDirectory() as td:
        log = os.path.join(td, 'qc-pixel-blok04.json')
        jadi, tanpa = frame_sungai()
        qc(jadi, tanpa, sungai=SUNGAI, log_path=log, frame_id='B4-01')
        ImageDraw.Draw(jadi).rectangle([1660, 380, 1690, 411], fill=CREAM)
        ImageDraw.Draw(tanpa).rectangle([1660, 380, 1690, 411], fill=CREAM)
        qc(jadi, tanpa, log_path=log, frame_id='B4-02')
        qc(jadi, tanpa, log_path=log, frame_id='B4-02')   # upsert, bukan dobel
        data = json.load(open(log, encoding='utf-8'))
        frames = {f['frame']: f for f in data['frames']}
        cek('log QC piksel: 2 frame, B4-01 lulus, B4-02 gagal krem panel',
            len(data['frames']) == 2 and frames['B4-01']['lulus'] is True
            and frames['B4-02']['lulus'] is False
            and frames['B4-02']['cakupan']['label_rects'] == 1
            and 'piksel saja' not in frames['B4-02']['cakupan']['catatan'],
            str(data)[:400])
        # 11. cek_qc_log --qc-pixel --final membaca log yang sama
        here = os.path.dirname(os.path.abspath(__file__))
        p = subprocess.run([sys.executable, os.path.join(here, 'cek_qc_log.py'),
                            '--qc-pixel', log, '--final'],
                           capture_output=True, text=True)
        cek('cek_qc_log --qc-pixel --final: temuan error = exit 2',
            p.returncode == 2 and 'BLOK_KREM_PANEL' in p.stdout,
            p.stdout + p.stderr)
        p = subprocess.run([sys.executable, os.path.join(here, 'cek_qc_log.py'),
                            '--qc-pixel', os.path.join(td, 'tidak-ada.json'),
                            '--final'], capture_output=True, text=True)
        cek('cek_qc_log --qc-pixel hilang --final = exit 2',
            p.returncode == 2, p.stdout + p.stderr)
        p = subprocess.run([sys.executable, os.path.join(here, 'cek_qc_log.py'),
                            '--qc-pixel', os.path.join(td, 'tidak-ada.json')],
                           capture_output=True, text=True)
        cek('POSITIF cek_qc_log --qc-pixel hilang tanpa --final = warn exit 0',
            p.returncode == 0 and 'WARN' in p.stdout, p.stdout + p.stderr)

    # 12. elemen wajib per level (anti lulus palsu Opus 2026-12-23)
    jadi, tanpa = frame_bersih()
    ix, iy, ix1, iy1 = FURNITURE_DEFAULT['inset']
    ImageDraw.Draw(jadi).rectangle([ix + 7, iy + 7, ix1 - 8, iy1 - 8],
                                   fill=(0, 0, 0))
    t = qc(jadi, tanpa)
    cek('inset hitam = INSET_HITAM', 'INSET_HITAM' in kode(t), str(t))
    jadi, tanpa = frame_bersih()
    t = qc(jadi, tanpa, elemen=dict(ELEMEN, inset=None))
    cek('inset dinyatakan tidak digambar = ELEMEN_WAJIB_HILANG',
        'ELEMEN_WAJIB_HILANG' in kode(t), str(t))
    t = qc(jadi, tanpa, elemen={k: v for k, v in ELEMEN.items()
                                if k != 'inset'})
    cek('inset tidak dinyatakan ketat = ELEMEN_WAJIB_TIDAK_TERPERIKSA error',
        any(x['kode'] == 'ELEMEN_WAJIB_TIDAK_TERPERIKSA'
            and x['tingkat'] == 'error' for x in t), str(t))
    # label wajib region hilang (kasus MONGOL EMPIRE produksi)
    t = qc(jadi, tanpa,
           label_wajib=['MONGOL EMPIRE', 'ABBASID', 'MOSUL', 'Baghdad'],
           label_nama=['ABBASID', 'MOSUL', 'Baghdad'])
    cek('MONGOL EMPIRE hilang = LABEL_WAJIB_HILANG',
        any(x['kode'] == 'LABEL_WAJIB_HILANG'
            and 'MONGOL EMPIRE' in x['pesan'] for x in t), str(t))
    t = qc(jadi, tanpa,
           label_wajib=['MONGOL EMPIRE', 'ABBASID', 'MOSUL', 'Baghdad'],
           label_nama=['Mongol Empire', 'Abbasid Caliphate', 'MOSUL',
                       'BAGHDAD'])
    cek('POSITIF label wajib lengkap (alias sah) PASS', t == [], str(t))
    # nama label tidak dinyatakan: ketat error, longgar warn saja
    t = qc(jadi, tanpa, label_rects=[(880, 500, 1010, 532)],
           label_nama=None)
    cek('label wajib tanpa nama ketat = LABEL_WAJIB_TIDAK_TERPERIKSA error',
        any(x['kode'] == 'LABEL_WAJIB_TIDAK_TERPERIKSA'
            and x['tingkat'] == 'error' for x in t), str(t))
    t = qc(jadi, tanpa, label_rects=[(880, 500, 1010, 532)],
           label_nama=None, ketat=False)
    cek('POSITIF longgar: tidak terperiksa = warn, bukan error',
        t and not any(x['tingkat'] == 'error' for x in t), str(t))
    # war: kompas + scale bar hilang (kasus produksi war/micro)
    t = qc(jadi, tanpa, level='war',
           elemen=dict(ELEMEN, kompas=None, scale_bar=None))
    cek('war tanpa kompas/scale bar = 2x ELEMEN_WAJIB_HILANG',
        sum(1 for x in t if x['kode'] == 'ELEMEN_WAJIB_HILANG') == 2,
        str(t))
    t = qc(jadi, tanpa, level='war',
           elemen=dict(ELEMEN, kompas=(300, 830, 400, 930)))
    cek('kompas rect kosong = ELEMEN_KOSONG',
        'ELEMEN_KOSONG' in kode(t), str(t))
    # banner hanya region+tactical (Skipper 2026-12-23)
    t = qc(jadi, tanpa, level='war', banner_rects=[(500, 400, 540, 480)])
    cek('banner di war = BANNER_TERLARANG_LEVEL',
        'BANNER_TERLARANG_LEVEL' in kode(t), str(t))
    t = qc(jadi, tanpa, banner_rects=[(500, 400, 540, 480)])
    cek('POSITIF banner di region boleh PASS', t == [], str(t))
    t = qc(jadi, tanpa, level='micro', banner_rects=None)
    cek('banner micro tidak dinyatakan ketat = BANNER_TIDAK_TERPERIKSA',
        'BANNER_TIDAK_TERPERIKSA' in kode(t), str(t))
    # world tanpa inset/legend
    t = qc(jadi, tanpa, level='world', label_wajib=[])
    cek('inset+legend di world = ELEMEN_TERLARANG',
        sum(1 for x in t if x['kode'] == 'ELEMEN_TERLARANG') == 2, str(t))
    # metadata rect label/polyline sungai tidak dinyatakan = ketat error
    t = qc(jadi, tanpa, label_rects=None, label_nama=['Baghdad'])
    cek('rect label tidak dinyatakan = LABEL_TIDAK_TERPERIKSA',
        'LABEL_TIDAK_TERPERIKSA' in kode(t), str(t))
    t = qc(jadi, tanpa, sungai=None)
    cek('polyline sungai tidak dinyatakan = SUNGAI_TIDAK_TERPERIKSA',
        'SUNGAI_TIDAK_TERPERIKSA' in kode(t), str(t))
    # metadata dict + sidecar JSON (antarmuka lane renderer)
    meta = dict(level='region', label_rects=LABEL, label_wajib=['Baghdad'],
                elemen={k: list(v) for k, v in ELEMEN.items()},
                banner_rects=[], sungai=[])
    t = qc_frame(jadi, tanpa, metadata=meta)
    cek('POSITIF metadata dict lengkap PASS', t == [], str(t))
    with tempfile.TemporaryDirectory() as td:
        png = os.path.join(td, 'frame-region.png')
        jadi.save(png)
        with open(png + '.qc.json', 'w', encoding='utf-8') as f:
            json.dump(meta, f)
        cek('sidecar metadata terbaca utuh',
            baca_metadata(png + '.qc.json')['label_wajib'] == ['Baghdad'])
        here = os.path.dirname(os.path.abspath(__file__))
        cli = [sys.executable, os.path.join(here, '..', 'mapstyle',
                                            'pixel_qc.py')]
        p = subprocess.run(cli + [png, '--log', os.path.join(td, 'log.json')],
                           capture_output=True, text=True)
        cek('POSITIF CLI + sidecar metadata PASS exit 0',
            p.returncode == 0 and 'PASS' in p.stdout, p.stdout + p.stderr)
        os.remove(png + '.qc.json')
        p = subprocess.run(cli + [png, '--log', ''],
                           capture_output=True, text=True)
        cek('CLI tanpa metadata ketat FAIL exit 2 (bukan PASS palsu)',
            p.returncode == 2 and 'TIDAK_TERPERIKSA' in p.stdout,
            p.stdout + p.stderr)
        with open(png + '.qc.json', 'w', encoding='utf-8') as f:
            f.write('{rusak')
        try:
            baca_metadata(png + '.qc.json')
            cek('sidecar rusak = ValueError', False)
        except ValueError:
            cek('sidecar rusak = ValueError', True)

    # 11. judul_alpha (angka float dari ep2_frame.frame_rects) bukan
    # kotak: tidak crash, tidak temuan palsu; nilai rusak = temuan
    jadi, tanpa = frame_bersih()
    t = qc(jadi, tanpa, elemen=dict(ELEMEN, judul_alpha=0.5))
    cek('judul_alpha float di elemen tidak crash/temuan palsu',
        'FURNITURE_RECT_RUSAK' not in kode(t), str(t))
    rect, lain, temuan = pisah_furniture(
        dict(FURNITURE_DEFAULT, judul_alpha=1.0))
    cek('pisah_furniture: judul_alpha masuk lain, bukan rect',
        lain.get('judul_alpha') == 1.0 and 'judul_alpha' not in rect
        and temuan == [], str((rect, lain, temuan)))
    t = qc(jadi, tanpa, elemen=dict(ELEMEN, judul_alpha=7))
    cek('judul_alpha di luar 0..1 = FURNITURE_RECT_RUSAK',
        'FURNITURE_RECT_RUSAK' in kode(t), str(t))

    # 12. nama log QC per blok, bukan tertanam blok04
    cek('nama_log_qc per blok/prolog/fallback lama',
        nama_log_qc(4) == 'qc-pixel-blok04.json'
        and nama_log_qc(7) == 'qc-pixel-blok07.json'
        and nama_log_qc(12) == 'qc-pixel-blok12.json'
        and nama_log_qc(0) == 'qc-pixel-prolog.json'
        and nama_log_qc('prolog') == 'qc-pixel-prolog.json'
        and nama_log_qc(None) == 'qc-pixel-blok04.json')

    print()
    if gagal:
        print('GAGAL %d: %s' % (len(gagal), gagal))
        return 1
    print('SEMUA PASS')
    return 0


if __name__ == '__main__':
    sys.exit(main())
