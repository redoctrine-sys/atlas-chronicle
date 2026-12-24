#!/usr/bin/env python3
"""Frame diam per beat (lane L8, tahap 2 plan Opus 2026-12-24).

Shot ber-`beats` dialihkan block_engine ke sini: visual beat dipilih dari
data (world/still/data-sheet/pohon), digambar DIAM (hard cut di batas
beat; kamera world/X2/X4 ditunda gerbang render), dan di-cache menurut
sidik keadaan (beat + aset + config + kode). Shot tanpa beats tidak
menyentuh modul ini sama sekali (import lazy di block_engine).

Aset/data yang belum ada = AsetBeatBelumAda eksplisit; tidak pernah ada
gambar karangan/placeholder diam-diam. Kata VO tidak masuk modul ini:
beat hanya membawa nomor kata [awal, akhir].

Konteks (dict, semua opsional kecuali yang dibutuhkan jenis visual):
  assets_root  root aset episode (aset.berkas relatif ke sini)
  config       config blok (masuk sidik keadaan)
  base_world   path/PIL base world polos 1920x1080 (bawaan: OUT_POLOS
               renderer world ep2 lewat api_world)
  render_world/render_still/render_data_sheet/render_pohon
               provider suntikan (beat, konteks) -> PIL, untuk tes mock
  inset        fungsi (lat, lon, nama, base) -> RGBA 272x154 suntikan
  berkas_kode  daftar file kode tambahan yang masuk sidik
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PETA_EP2 = os.path.normpath(os.path.join(
    HERE, '..', '..', 'atlas-chronicle-1258', 'peta'))
W, H = 1920, 1080
INSET_W, INSET_H = 272, 154
# id pin di data beat -> id api_world.TEMPAT (hanya yang beda nama)
ALIAS_PIN = {'stepa-barat': 'stepa', 'india-selatan': 'india'}
JENIS = ('world', 'still', 'data_sheet', 'pohon')


class AsetBeatBelumAda(RuntimeError):
    """Visual beat belum bisa digambar dari aset/data yang ada."""


def ada_beats(shot):
    return bool((shot or {}).get('beats'))


def nama_log_qc(blok):
    return 'qc-pixel-blok%02d.json' % int(blok)


def pilih_visual(beat):
    """Jenis visual ternormalisasi dari beat; tak dikenal = galat."""
    if beat.get('pohon'):
        return 'pohon'
    jenis = ((beat.get('visual') or {}).get('jenis') or '').replace('-', '_')
    if jenis == 'data_sheet' or beat.get('panel') or beat.get('data_sheet'):
        return 'data_sheet'
    if jenis in JENIS:
        return jenis
    raise AsetBeatBelumAda('beat %s: visual.jenis tak dikenal %r'
                           % (beat.get('id', '?'), jenis or None))


def beat_aktif(beats, fraksi):
    """Beat pada fraksi durasi shot (proporsi kata, PERKIRAAN).

    Hard cut: posisi kata = fraksi * total kata; beat pertama yang
    rentang katanya memuat posisi itu yang tampil.
    """
    if not beats:
        raise AsetBeatBelumAda('shot ber-beats tapi daftar beats kosong')
    total = max(int(t['kata'][1]) for t in beats) + 1
    pos = min(max(float(fraksi), 0.0), 1.0) * total
    for t in beats:
        if pos < int(t['kata'][1]) + 1:
            return t
    return beats[-1]


def _impor_peta_ep2():
    if PETA_EP2 not in sys.path:
        sys.path.insert(0, PETA_EP2)
    import api_world
    import inset_anchor
    return api_world, inset_anchor


def _tempat(pin):
    """(id, nama, lat, lon) api_world untuk pin data beat."""
    api_world, _ = _impor_peta_ep2()
    pid = ALIAS_PIN.get(pin, pin)
    for t in api_world.TEMPAT:
        if t[0] == pid:
            return t
    raise AsetBeatBelumAda('pin inset tak dikenal: %r (id api_world: %s)'
                           % (pin, ', '.join(api_world.IDS)))


def _fit_cover(im, fokus=(0.5, 0.5)):
    skala = max(W / im.width, H / im.height)
    nw, nh = round(im.width * skala), round(im.height * skala)
    im = im.resize((nw, nh))
    x = round((nw - W) * min(max(fokus[0], 0.0), 1.0))
    y = round((nh - H) * min(max(fokus[1], 0.0), 1.0))
    return im.crop((x, y, x + W, y + H))


def _tempel_inset_beat(frame, beat, konteks):
    inset = beat.get('inset')
    if not inset:
        return frame
    pin = inset.get('pin')
    if not pin:
        raise AsetBeatBelumAda('beat %s: inset tanpa pin' % beat.get('id'))
    _, nama, lat, lon = _tempat(pin)
    buat = konteks.get('inset')
    if buat is None:
        _, modul = _impor_peta_ep2()
        buat = lambda la, lo, nm, base=None: modul.inset_anchor(la, lo, nm, base)
        tempel = modul.tempel_inset
    else:
        tempel = lambda fr, im: fr.paste(im, (1560, 80), im)
    im = buat(lat, lon, nama, konteks.get('base_inset'))
    if im.size != (INSET_W, INSET_H):
        raise AsetBeatBelumAda('inset beat %s ukuran %s, wajib %dx%d'
                               % (beat.get('id'), im.size, INSET_W, INSET_H))
    tempel(frame, im)
    return frame


def _prolog_ep2(konteks):
    """(data beat, {id: entri api}); bawaan data prolog episode 2."""
    if 'data_prolog' not in konteks:
        ep = os.path.dirname(PETA_EP2)
        baca = lambda *p: json.load(open(os.path.join(ep, *p),
                                         encoding='utf-8'))
        konteks['data_prolog'] = baca('data-shot', 'prolog.json')
        konteks['api_prolog'] = {
            a['id']: a for a in baca('data', 'api-prolog.json')['api']}
    return konteks['data_prolog'], konteks['api_prolog']


def _status_api(beat, konteks):
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    from mapstyle.beat import status_api
    return status_api(_prolog_ep2(konteks)[0])[beat['id']]


def _ber_kamera(beat):
    return bool((beat.get('kamera') or {}).get('bingkai_ke'))


def _lembar_klaim(beat):
    return (beat.get('data_sheet') or {}).get('model') == 'vox-klasik-dua-klaim'


def _render_world(beat, konteks):
    from PIL import Image
    api_world, _ = _impor_peta_ep2()
    if _ber_kamera(beat):       # aturan uji prolog: kamera dari data beat
        import kamera_world
        base = konteks.get('base_zoom') or kamera_world.BASE_ZOOM
        if not os.path.exists(base):
            raise AsetBeatBelumAda('beat %s: base zoom belum ada: %s '
                                   '(base_zoom_1258.py dulu)'
                                   % (beat.get('id'), base))
        return kamera_world.frame_beat_world(
            beat, _status_api(beat, konteks), _prolog_ep2(konteks)[1],
            Image.open(base))
    base = konteks.get('base_world')
    if base is None:
        base = api_world.world.OUT_POLOS
    if isinstance(base, (str, os.PathLike)):
        if not os.path.exists(base):
            raise AsetBeatBelumAda(
                'beat %s: base world polos belum ada: %s '
                '(render_peta_dunia_1258.py --polos dulu)'
                % (beat.get('id'), base))
        base = Image.open(base)
    frame = api_world.gambar_api(base, beat['id'])
    kam = beat.get('kamera') or {}
    if kam.get('target') and str(kam.get('gerak','')).startswith(('zoom-in','zoom-out')):
        # frame diam = keadaan akhir gerak lambat (aturan uji 12:01)
        skala = 2.2 if kam['gerak'].startswith('zoom-in') else (1.6 if beat['id']=='P11a' else 1.25)
        tid, nama, lat, lon = _tempat(kam['target'])
        cx, cy = api_world.posisi(tid)
        w, h = W/skala, H/skala
        x0 = min(max(cx-w/2, 0), W-w); y0 = min(max(cy-h/2, 0), H-h)
        frame = frame.crop((round(x0), round(y0), round(x0+w), round(y0+h))).resize((W,H))
    return frame


def _render_still(beat, konteks):
    from PIL import Image
    aset = beat.get('aset') or {}
    berkas = aset.get('berkas')
    if not berkas:
        raise AsetBeatBelumAda(
            'beat %s: still status %r tanpa berkas; tidak dikarang'
            % (beat.get('id'), aset.get('status', 'belum-ada')))
    path = berkas if os.path.isabs(berkas) else os.path.join(
        konteks.get('assets_root') or '', berkas)
    if not os.path.exists(path):
        raise AsetBeatBelumAda('beat %s: berkas still tidak ada: %s'
                               % (beat.get('id'), path))
    fokus = tuple(beat.get('still_focus') or aset.get('focus') or (0.5, 0.5))
    frame = _fit_cover(Image.open(path).convert('RGB'), fokus)
    return _tempel_inset_beat(frame, beat, konteks)


def _render_data_sheet(beat, konteks):
    from PIL import Image
    if _lembar_klaim(beat):
        _impor_peta_ep2()
        import kamera_world
        from mapstyle import lembar_klaim
        akar = konteks.get('assets_root') or ''
        path = os.path.join(akar, beat['data_sheet']['berkas'])
        if not os.path.exists(path):
            raise AsetBeatBelumAda('beat %s: isi data sheet tidak ada: %s'
                                   % (beat.get('id'), path))
        with open(path, encoding='utf-8') as f:
            isi = json.load(f)
        inset = kamera_world.inset_wilayah(
            beat['inset'], _status_api(beat, konteks),
            _prolog_ep2(konteks)[1]) if beat.get('inset') else None
        return lembar_klaim.gambar(isi, beat['kolom'], akar, inset)
    data = beat.get('panel') or beat.get('data_sheet')
    if not data:
        raise AsetBeatBelumAda(
            'beat %s: data-sheet tanpa data panel (isi klaim belum ada); '
            'wadah/kolom saja tidak cukup untuk digambar' % beat.get('id'))
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    from mapstyle.panel_datasheet import draw_panel_data_sheet
    frame = Image.new('RGB', (W, H), (246, 236, 212))
    _, galat = draw_panel_data_sheet(
        frame, data, konteks.get('assets_root') or '')
    if galat:
        raise AsetBeatBelumAda('beat %s: panel data-sheet galat: %s'
                               % (beat.get('id'), '; '.join(galat)))
    return _tempel_inset_beat(frame, beat, konteks)


def _render_pohon(beat, konteks):
    pohon = beat.get('pohon') or {}
    keadaan = pohon.get('keadaan') or (beat.get('visual') or {}).get('keadaan')
    if not keadaan:
        raise AsetBeatBelumAda('beat %s: pohon tanpa nama keadaan'
                               % beat.get('id'))
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    from mapstyle.pohon_keluarga import render_pohon
    gambar, galat = render_pohon(keadaan, pohon.get('berkas'))
    if galat:
        raise AsetBeatBelumAda('beat %s: pohon galat tata letak: %s'
                               % (beat.get('id'), '; '.join(galat)))
    return gambar.convert('RGB')


_BAWAAN = {'world': _render_world, 'still': _render_still,
           'data_sheet': _render_data_sheet, 'pohon': _render_pohon}


def render_beat_diam(beat, konteks=None):
    """Gambar diam 1920x1080 untuk satu beat (tanpa cache)."""
    konteks = konteks or {}
    jenis = pilih_visual(beat)
    provider = konteks.get('render_' + jenis) or _BAWAAN[jenis]
    frame = provider(beat, konteks)
    if frame.size != (W, H):
        raise AsetBeatBelumAda('beat %s: frame %s ukuran %s, wajib %dx%d'
                               % (beat.get('id'), jenis, frame.size, W, H))
    return frame.convert('RGB')


# --- sidik keadaan -------------------------------------------------------
_hash_berkas = {}
_hash_config = {}


def _hash_file(path):
    st = os.stat(path)
    kunci = (os.path.abspath(path), st.st_mtime_ns, st.st_size)
    if kunci not in _hash_berkas:
        h = hashlib.sha256()
        with open(path, 'rb') as f:
            for potong in iter(lambda: f.read(1 << 20), b''):
                h.update(potong)
        _hash_berkas[kunci] = h.hexdigest()
    return _hash_berkas[kunci]


def _hash_objek(obj):
    return hashlib.sha256(json.dumps(
        obj, sort_keys=True, ensure_ascii=False, default=str
    ).encode('utf-8')).hexdigest()


def sidik_keadaan(beat, konteks=None):
    """Hash beat + aset + config + kode; berubah bila salah satu berubah."""
    konteks = konteks or {}
    aset = beat.get('aset') or {}
    aset_hash = konteks.get('aset_hash')
    if aset_hash is None and aset.get('berkas'):
        path = aset['berkas']
        if not os.path.isabs(path):
            path = os.path.join(konteks.get('assets_root') or '', path)
        aset_hash = _hash_file(path) if os.path.exists(path) else 'hilang'
    config = konteks.get('config')
    if config is None:
        config_hash = None
    elif id(config) in _hash_config:
        config_hash = _hash_config[id(config)]
    else:
        config_hash = _hash_objek(config)
        _hash_config.clear()
        _hash_config[id(config)] = config_hash
    kode = [os.path.join(HERE, 'frame_beat.py')]
    jenis = pilih_visual(beat)
    kode += {'world': [os.path.join(PETA_EP2, 'api_world.py')],
             'still': [os.path.join(PETA_EP2, 'inset_anchor.py')],
             'data_sheet': [os.path.join(HERE, 'mapstyle',
                                         'panel_datasheet.py')],
             'pohon': [os.path.join(HERE, 'mapstyle',
                                    'pohon_keluarga.py')]}[jenis]
    status = None
    if (jenis == 'world' and _ber_kamera(beat)) or (
            jenis == 'data_sheet' and _lembar_klaim(beat)):
        # base zoom, titik api, dan status api ikut menentukan gambar
        status = _status_api(beat, konteks)
        peta = os.path.join(os.path.expanduser('~'), 'workspace',
                            'produksi-1258', 'assets-ep2-20261223', 'peta')
        kode += [os.path.join(PETA_EP2, 'kamera_world.py'),
                 os.path.join(PETA_EP2, '..', 'data', 'api-prolog.json')]
        if jenis == 'world':
            kode.append(konteks.get('base_zoom') or os.path.join(
                peta, 'world-1258-polos-3840.png'))
        else:
            kode += [os.path.join(HERE, 'mapstyle', 'lembar_klaim.py'),
                     os.path.join(peta, 'world-1258-polos-dasar-3840.png')]
    kode += list(konteks.get('berkas_kode') or [])
    kode_hash = {os.path.basename(p): (_hash_file(p)
                                       if os.path.exists(p) else 'hilang')
                 for p in kode}
    return _hash_objek({'beat': beat, 'aset_hash': aset_hash,
                        'config_hash': config_hash, 'kode': kode_hash,
                        **({'status_api': status} if status else {})})


_CACHE_DIAM = {}


def ambil_diam(beat, konteks=None):
    """(frame, sidik, cache_hit): frame diam beat, render sekali per sidik."""
    sidik = sidik_keadaan(beat, konteks)
    if sidik in _CACHE_DIAM:
        return _CACHE_DIAM[sidik], sidik, True
    frame = render_beat_diam(beat, konteks)
    _CACHE_DIAM[sidik] = frame
    return frame, sidik, False
