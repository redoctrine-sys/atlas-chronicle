#!/usr/bin/env python3
"""Pipeline rakit pilot 1204 (v3.19.2) — perbaikan review Opus 2026-12-14
Jalur D (§2 butir 10, §8, §13, §16 loudness).

Sumber kebenaran: shot_plan.json (offset/onset/jeda/subtitle cue/suara) + vo-v3192.
Visual per baris dicari di --visual/<kode>.mp4|.png.

Perbaikan yang diterapkan:
- --mulai/--selesai <kode baris> merakit rentang baris (mis. sampel
  V076..V080·3) + pembuka tanpa VO (--pembuka-dtk, default 5,5 dtk pada
  mode rentang, 0 pada mode babak; sampel mulai V076 default 6 dtk).
  Visual pembuka TIDAK pernah bawaan visual baris pertama (mengulang
  baris itu, review Opus putaran 2 §3.6): mulai V076 memakai
  gerak-sampel-20261214/pembuka-dunia-r1.mp4, rentang lain wajib
  --pembuka-visual eksplisit; visual pembuka = visual/kode baris
  pertama ditolak.
- Klip gerak yang lebih pendek dari durasi baris diperpanjang
  tpad=stop_mode=clone (bukan menggeser gambar dari suara); durasi tiap
  segmen dicek terhadap plan (toleransi 0,06 dtk, gagal = berhenti).
- Cache segmen dibatalkan bila visual berubah: kunci cache = hash isi
  berkas sumber + parameter render (sidecar .json per segmen).
- Tirai mengikuti urutan rincian_jeda persis (pukulan -> hening -> tirai
  -> transisi), memakai klip animasi 4 dtk tirai-babak<N>-...-4dtk.mp4
  (durasi plan 5 dtk: klip dipotong sebelum fade-out-nya, frame terang
  terakhir ditahan clone melewati 1 dtk jeda, fade-out 0,5 dtk hanya
  paling akhir — tidak ada layar hitam ±1 dtk sesudah tirai, review
  Opus putaran 2 §4; timing VO tidak bergeser), bukan PNG diam. Regex roman IV|I{1,3}
  (TIRAI IV tidak lagi terbaca I).
- Label AI dijamin pada mode ketat (default mode rentang/sampel):
  baris ber-panel (still) wajib tercatat di visual-baris/label-ai.json
  dengan hash berkas yang sama; placeholder, visual hilang, dan gambar
  rusak DITOLAK (berhenti), bukan hanya dilaporkan. Mode babak longgar
  tetap memakai kartu placeholder perkamen supaya pipeline bisa jalan
  sebelum peta+still masuk, tetapi gambar rusak tetap ditolak.
- Band subtitle 97 px seperti uji 2c: visual 1280x623 + band
  y623-720 warna (38,30,22) garis sepia; subtitle burn-in (ASS
  PlayRes 1280x720) duduk di dalam band, tidak melayang di atas gambar.
  Tirai dan kartu kredit fullscreen tanpa band (label AI tirai di
  pojok bawah tidak terpotong).
- SRT: cue bertumpuk dipotong akhir-akhirnya ke awal cue berikutnya
  (atau digabung bila sisa <0,4 dtk).
- Musik fade-out 0,8 dtk SEBELUM pukulan yang mendahului hening besar,
  mati selama pukulan+hening, fade-in 1,0 dtk sesudahnya (tirai);
  hening-penutup ikut dimatikan.
- Loudness: SATU gain untuk seluruh episode (rakit-v3192/
  gain-episode.json; --hitung-gain-episode mengukurnya dari mix audio
  episode penuh) + limiter; hasil encode diukur ulang, target
  -16 LUFS +-0,5 dan TP <= -1,0 dBTP (gain lokal disesuaikan dan
  encode diulang bila di luar spec; berkas gain episode hanya
  diperbarui pada rakitan babak/penuh, bukan sampel rentang).
- SFX per kemunculan dari mt.suara.sfx bila asetnya ada di audio/masuk
  (slap, panel-ganti, wash-sapu, pin, kertas, zoom) + whoosh tirai
  masuk/keluar + zoom-peta pada pembuka dan transisi sesudah tirai.
  Token tanpa aset dilaporkan di laporan JSON, tidak diganti bunyi lain.
"""
import argparse, hashlib, json, os, re, subprocess, sys

ROOT = os.environ.get('ATLAS_ROOT', os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
OUT = os.path.join(ROOT, 'perakitan-akhir/rakit-v3192')
VERSI_RENDER = 'jalurD-20261214-2'   # ikut kunci cache; naikkan bila filter berubah
# Pembuka bawaan per kode baris awal rentang: (visual, durasi dtk). Sampel
# V076 memakai pembuka dunia->R1 yang benar (review Opus putaran 2 §3.6),
# BUKAN visual baris pertama (itu mengulang V076). Rentang lain tanpa
# --pembuka-visual eksplisit DITOLAK, tidak diam-diam mengulang baris pertama.
PEMBUKA_BAWAAN = {'V076': ('gerak-sampel-20261214/pembuka-dunia-r1.mp4', 6.0)}
BAND_H = 97                          # band subtitle uji 2c: visual 623 + band 97 = 720
MUSIK = {  # babak -> (berkas, gain bed) trek Kevin MacLeod CC BY 4.0 yg sudah ada
 'PROLOG': ('1204_bgm01_crusade.mp3', 0.10),
 'BABAK I': ('1204_bgm02_the-pyre.mp3', 0.10),
 'BABAK II': ('1204_bgm05_death-of-kings.mp3', 0.10),
 'BABAK III': ('1204_bgm04_constance.mp3', 0.10),
 'BABAK IV': ('1204_bgm07_meditation-impromptu-02.mp3', 0.10)}
BELL = os.path.join(ROOT, 'audio/masuk/1204_sfx_pin-konstantinopel.wav')
# token sfx di shot plan -> (berkas aset, volume); token tanpa aset = dilaporkan
SFX = {
 'slap-panel': ('1204_sfx_slap-panel.wav', 0.35),
 'slap-besar': ('1204_sfx_slap-panel.wav', 0.50),
 'panel-ganti-pelan': ('1204_sfx_panel-ganti.wav', 0.22),
 'wash-sapu': ('1204_sfx_wash-sapu.wav', 0.30),
 'wash-sapu-pelan': ('1204_sfx_wash-sapu.wav', 0.18),
 'pin-denyut': ('1204_sfx_marker-titik.wav', 0.35),
 'pin-titik': ('1204_sfx_marker-titik.wav', 0.35),
 'pin-padam': ('1204_sfx_marker-titik.wav', 0.20),
 'gesekan-kertas': ('1204_sfx_spidol.wav', 0.22),
 'gesekan-kertas-pelan': ('1204_sfx_spidol.wav', 0.15),
 'kertas': ('1204_sfx_spidol.wav', 0.22),
 'kertas-kartu': ('1204_sfx_spidol.wav', 0.22),
 'kertas-robek': ('1204_sfx_peel-keluar.wav', 0.30),
 'whoosh-zoom': ('1204_sfx_zoom-peta.wav', 0.35),
 'zoom-inset': ('1204_sfx_zoom-peta.wav', 0.35),
 'ketik-tag': ('1204_sfx_ketik-tag.wav', 0.30),
 'rel-tick': ('1204_sfx_rel-tick.wav', 0.25),
}
SFX_DILEWATI = {'hening'}  # hening = ketiadaan bunyi, bukan aset


def run(cmd): subprocess.run(cmd, check=True)


def ts(s):
    h, r = divmod(s, 3600); m, r = divmod(r, 60); sec, ms = divmod(r, 1)
    return f"{int(h):02d}:{int(m):02d}:{int(sec):02d},{int(round(ms*1000)):03d}"


def babak_key(b): return b['babak'].split(' —')[0]


def hash_berkas(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for blok in iter(lambda: f.read(1 << 20), b''):
            h.update(blok)
    return h.hexdigest()


def probe_durasi(path):
    p = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                        '-of', 'csv=p=0', path], capture_output=True, text=True)
    try:
        return float(p.stdout.strip())
    except ValueError:
        return None


def gambar_rusak(path):
    """None bila sehat; pesan bila rusak (PNG terpotong / MP4 tanpa stream)."""
    if path.lower().endswith('.png'):
        try:
            from PIL import Image
            im = Image.open(path); im.verify()
            return None
        except Exception as e:
            return f'PNG rusak: {e}'
    p = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0',
                        '-show_entries', 'stream=codec_name', '-of', 'csv=p=0', path],
                       capture_output=True, text=True)
    if not p.stdout.strip() or not probe_durasi(path):
        return 'MP4 rusak/tanpa stream video (moov?)'
    return None


# ---------------------------------------------------------------- subtitle
def kumpulkan_cue(baris, t0, geser=0.0):
    """Cue dari plan, tumpuk dipotong ke awal cue berikut / digabung."""
    cue = []
    for b in baris:
        for c in b['mt']['subtitle']['cue']:
            st = b['offset_dtk'] - t0 + geser + c['mulai_relatif_dtk']
            cue.append({'mulai': st, 'selesai': st + c['durasi_dtk'],
                        'baris': list(c['baris'])})
    cue.sort(key=lambda c: c['mulai'])
    diperbaiki = 0
    i = 0
    while i < len(cue) - 1:
        a, b = cue[i], cue[i + 1]
        if a['selesai'] > b['mulai']:
            diperbaiki += 1
            if b['mulai'] - a['mulai'] < 0.4:      # terlalu pendek: gabung
                a['baris'] = a['baris'] + b['baris']
                a['selesai'] = max(a['selesai'], b['selesai'])
                del cue[i + 1]
                continue
            a['selesai'] = b['mulai']               # potong akhir ke awal berikut
        i += 1
    return cue, diperbaiki


def tulis_srt(baris, path, t0, geser=0.0):
    cue, diperbaiki = kumpulkan_cue(baris, t0, geser)
    with open(path, 'w', encoding='utf-8') as f:
        for n, c in enumerate(cue, 1):
            f.write(f"{n}\n{ts(c['mulai'])} --> {ts(c['selesai'])}\n"
                    + "\n".join(c['baris']) + "\n\n")
    return len(cue), diperbaiki


def tulis_ass(cue, path):
    """ASS burn-in di dalam band 97 px (y623-720), tidak melayang."""
    def ats(s):
        h, r = divmod(s, 3600); m, r = divmod(r, 60)
        return f"{int(h)}:{int(m):02d}:{r:05.2f}"
    with open(path, 'w', encoding='utf-8') as f:
        f.write("[Script Info]\nScriptType: v4.00+\nPlayResX: 1280\nPlayResY: 720\n\n"
                "[V4+ Styles]\n"
                "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, "
                "OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, "
                "ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
                "Alignment, MarginL, MarginR, MarginV, Encoding\n"
                # krem (246,239,222) di atas band gelap; MarginV 24 -> blok 2 baris
                # font 27 duduk y~632-696, di dalam band 623-720
                "Style: Band,DejaVu Sans,27,&H00DEEFF6,&H00DEEFF6,&H00000000,"
                "&H00000000,-1,0,0,0,100,100,0,0,1,1,0,2,80,80,24,1\n\n"
                "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, "
                "MarginR, MarginV, Effect, Text\n")
        for c in cue:
            teks = r'\N'.join(c['baris'])
            f.write(f"Dialogue: 0,{ats(c['mulai'])},{ats(c['selesai'])},Band,,0,0,0,,{teks}\n")


# ---------------------------------------------------------------- kartu
def kartu_placeholder(b, path):
    from PIL import Image, ImageDraw, ImageFont
    img = Image.new('RGB', (1280, 720), (238, 229, 208)); d = ImageDraw.Draw(img)
    d.rectangle([24, 24, 1256, 696], outline=(52, 40, 28), width=3)
    d.rectangle([36, 36, 1244, 684], outline=(52, 40, 28), width=1)

    def font(sz):
        for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf',
                  '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'):
            if os.path.exists(p): return ImageFont.truetype(p, sz)
        return ImageFont.load_default()
    d.text((640, 200), b['babak'], font=font(30), fill=(52, 40, 28), anchor='mm')
    d.text((640, 300), f"{b['blok']} · {b['kode']}", font=font(44),
           fill=(52, 40, 28), anchor='mm')
    d.text((640, 380), b['mt']['peta_baru']['kanvas']['nama']
           if b['mt'].get('peta_baru') else '',
           font=font(26), fill=(110, 92, 72), anchor='mm')
    d.text((640, 660), 'AI generated', font=font(22), fill=(110, 92, 72), anchor='mm')
    img.save(path)


def kartu_kredit(path):
    from PIL import Image, ImageDraw, ImageFont
    img = Image.new('RGB', (1280, 720), (38, 30, 22)); d = ImageDraw.Draw(img)

    def font(sz):
        p = '/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'
        return ImageFont.truetype(p, sz) if os.path.exists(p) else ImageFont.load_default()
    lines = ['ATLAS CHRONICLE', 'The World When Constantinople Fell (1198–1215)', '',
             'Narration: Helio (synthetic voice)',
             'Illustrated panels are AI generated images in the style of Eugène Delacroix,',
             'except historical artworks credited in the description.',
             'Painting: Eugène Delacroix (1840), Musée du Louvre — public domain',
             'Historical borders: Cliopatria (Seshat), CC BY 4.0 · Relief: Natural Earth / Copernicus DEM',
             'Sound effects: Mixkit', '',
             'Music: Crusade · The Pyre · Long Note Two · Constance · Death of Kings ·',
             'Achilles · Meditation Impromptu 02 — Kevin MacLeod (incompetech.com), CC BY 4.0']
    y = 90
    for i, ln in enumerate(lines):
        d.text((640, y), ln, font=font(34 if i < 2 else 24),
               fill=(244, 236, 216), anchor='mm')
        y += 52 if i < 2 else 40
    img.save(path)


# ---------------------------------------------------------------- segmen visual
def vf_band(dur):
    """Visual 1280x623 + band subtitle 97px; klip pendek di-tpad clone."""
    return ('scale=1280:720:force_original_aspect_ratio=increase,crop=1280:623:0:0,'
            'pad=1280:720:0:0:color=0x261E16,'
            'drawbox=x=0:y=623:w=1280:h=2:color=0x6E4E30:t=fill,'
            f'fps=30,tpad=stop_mode=clone:stop_duration={dur:.3f},'
            f'trim=duration={dur:.3f},setpts=PTS-STARTPTS,format=yuv420p')


def vf_penuh(dur):
    """Fullscreen 1280x720 tanpa band (tirai/kredit); tpad clone bila pendek."""
    return ('scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,'
            f'fps=30,tpad=stop_mode=clone:stop_duration={dur:.3f},'
            f'trim=duration={dur:.3f},setpts=PTS-STARTPTS,format=yuv420p')


def vf_tirai(dur, dur_klip=None):
    """Tirai fullscreen tanpa band; layar hitam sesudah tirai dihilangkan.

    Klip tirai 4 dtk memudar ke hitam pada 3,5-4,0 dtk; jeda plan 5 dtk
    dulu menahan frame hitam itu ±1 dtk (tpad clone). Sekarang: sumber
    dipotong di awal fade-out klip (dur_klip-0,5), frame terang terakhir
    ditahan clone sampai dur-0,5, fade-out 0,5 dtk hanya paling akhir.
    PNG diam (dur_klip None): tahan gambar, fade akhir yang sama."""
    fade = 0.5
    dasar = ('scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,fps=30,')
    if dur_klip and dur > dur_klip:
        terang = max(dur_klip - fade, 0.1)
        return (dasar + f'trim=duration={terang:.3f},setpts=PTS-STARTPTS,'
                f'tpad=stop_mode=clone:stop_duration={dur:.3f},'
                f'trim=duration={dur:.3f},setpts=PTS-STARTPTS,'
                f'fade=t=out:st={max(dur-fade,0):.3f}:d={fade},format=yuv420p')
    return (dasar + f'tpad=stop_mode=clone:stop_duration={dur:.3f},'
            f'trim=duration={dur:.3f},setpts=PTS-STARTPTS,'
            f'fade=t=out:st={max(dur-fade,0):.3f}:d={fade},format=yuv420p')


def selesaikan_pembuka(kode_pertama, pembuka, visual_arg, sumber_pertama):
    """Visual pembuka yang sah, atau SystemExit. Tidak pernah mengulang
    visual baris pertama (review Opus putaran 2 §3.6)."""
    if pembuka <= 0:
        return None
    if visual_arg:
        path = visual_arg
        if not os.path.exists(path) and os.path.exists(os.path.join(ROOT, path)):
            path = os.path.join(ROOT, path)
        stem = os.path.splitext(os.path.basename(path))[0]
        if stem == kode_pertama or (sumber_pertama and os.path.exists(path)
                                    and os.path.realpath(path) == os.path.realpath(sumber_pertama)):
            raise SystemExit(
                f'pembuka: {path} mengulang visual baris pertama {kode_pertama}; '
                f'beri --pembuka-visual yang berbeda (sampel V076: '
                f'gerak-sampel-20261214/pembuka-dunia-r1.mp4)')
        sumber = path
    elif kode_pertama in PEMBUKA_BAWAAN:
        sumber = os.path.join(ROOT, PEMBUKA_BAWAAN[kode_pertama][0])
        if not os.path.exists(sumber):
            raise SystemExit(f'pembuka bawaan {kode_pertama} hilang: {sumber}; '
                             f'beri --pembuka-visual eksplisit')
    else:
        raise SystemExit(
            f'pembuka {pembuka:g} dtk untuk rentang mulai {kode_pertama} wajib '
            f'--pembuka-visual eksplisit (bawaan visual baris pertama dilarang: '
            f'mengulang {kode_pertama}); atau --pembuka-dtk 0')
    rusak = gambar_rusak(sumber)
    if rusak:
        raise SystemExit(f'pembuka: {rusak} ({sumber})')
    return sumber


def vf_pembuka_zoom(dur):
    """Pembuka tanpa VO: zoom pelan masuk (kerangka transisi zoom) + band."""
    frames = max(1, round(dur * 30))
    return ('scale=1280:720:force_original_aspect_ratio=increase,crop=1280:623:0:0,'
            f"zoompan=z='min(1+0.0011*on,1.18)':x='iw/2-(iw/zoom/2)':"
            f"y='ih/2-(ih/zoom/2)':d={frames}:s=1280x623:fps=30,"
            'pad=1280:720:0:0:color=0x261E16,'
            'drawbox=x=0:y=623:w=1280:h=2:color=0x6E4E30:t=fill,'
            f'trim=duration={dur:.3f},setpts=PTS-STARTPTS,format=yuv420p')


def render_segmen(seg_path, sumber, dur, vf, label):
    """Render/cache satu segmen; cache batal bila hash sumber/parameter berubah.
    Mengembalikan dict laporan (durasi plan vs terukur)."""
    kunci = hashlib.sha256(json.dumps(
        {'versi': VERSI_RENDER, 'sumber_sha256': hash_berkas(sumber),
         'dur': round(dur, 3), 'vf': vf}, sort_keys=True).encode()).hexdigest()
    sidecar = seg_path + '.json'
    if os.path.exists(seg_path) and os.path.exists(sidecar):
        try:
            lama = json.load(open(sidecar))
        except Exception:
            lama = {}
        if lama.get('kunci') == kunci:
            ukur = probe_durasi(seg_path)
            if ukur and abs(ukur - dur) <= 0.06:
                return {'label': label, 'durasi_plan': round(dur, 3),
                        'durasi_terukur': round(ukur, 3), 'cache': 'pakai-ulang',
                        'sumber': os.path.basename(sumber)}
    if sumber.lower().endswith('.png'):
        cmd = ['ffmpeg', '-y', '-v', 'error', '-loop', '1', '-i', sumber]
    else:
        cmd = ['ffmpeg', '-y', '-v', 'error', '-i', sumber]
    run(cmd + ['-vf', vf, '-an', '-c:v', 'libx264', '-preset', 'veryfast',
               '-crf', '20', '-pix_fmt', 'yuv420p', '-r', '30', seg_path])
    ukur = probe_durasi(seg_path)
    if not ukur or abs(ukur - dur) > 0.06:
        raise SystemExit(f'GAGAL durasi segmen {label}: plan {dur:.3f} dtk, '
                         f'terukur {ukur} dtk (sumber {sumber})')
    json.dump({'kunci': kunci, 'durasi_plan': dur, 'durasi_terukur': ukur,
               'sumber': sumber}, open(sidecar, 'w'), ensure_ascii=False, indent=1)
    return {'label': label, 'durasi_plan': round(dur, 3),
            'durasi_terukur': round(ukur, 3), 'cache': 'render-baru',
            'sumber': os.path.basename(sumber)}


def tirai_klip(keterangan):
    """Roman dari keterangan tirai; IV didahulukan dari I{1,3}."""
    m = re.search(r'TIRAI (IV|I{1,3})', keterangan or '')
    roman = {'I': 1, 'II': 2, 'III': 3, 'IV': 4}.get(m.group(1), 1) if m else 1
    # sumber tunggal ubin+slug: tirai-fase/daftar-still-sah.json
    roman_str = {1: 'I', 2: 'II', 3: 'III', 4: 'IV'}[roman]
    try:
        daftar = json.load(open(os.path.join(ROOT, 'tirai-fase/daftar-still-sah.json')))
        slug = daftar['tirai'][roman_str]['slug']
    except Exception:
        rentang = {1: '1198-1203', 2: '1204-1206', 3: '1207-1211', 4: '1212-1215'}[roman]
        slug = f'babak{roman}-{rentang}'
    klip = os.path.join(ROOT, f'tirai-fase/tirai-{slug}-20261214-4dtk.mp4')
    png = os.path.join(ROOT, f'tirai-fase/tirai-{slug}-20261214.png')
    return roman, klip, png


# ---------------------------------------------------------------- audio
def jendela_hening(baris, t0, geser=0.0):
    """Jendela musik mati: mulai di pukulan sebelum hening besar (fade
    sebelum pukulan), hening-penutup ikut mati. [(mulai, selesai, kode)]"""
    jendela = []
    for b in baris:
        t = geser + b['offset_dtk'] - t0 + b['vo']['durasi_dtk']
        prev = None
        for j in b['rincian_jeda']:
            if j['jenis'].startswith('hening-besar') or j['jenis'] == 'hening-penutup':
                mulai = t - (prev['durasi_dtk'] if prev and prev['jenis'] == 'pukulan' else 0.0)
                jendela.append((mulai, t + j['durasi_dtk'], b['kode'] + ':' + j['jenis']))
            t += j['durasi_dtk']
            prev = j
    return jendela


def ekspresi_volume_musik(gain, jendela, fade_keluar=0.8, fade_masuk=1.0):
    """Volume musik: fade-out selesai tepat sebelum pukulan/hening,
    0 selama jendela, fade-in sesudahnya."""
    faktor = []
    for s, e, _ in jendela:
        fo = max(0.0, s - fade_keluar)
        faktor.append(
            f"if(lt(t,{fo:.3f}),1,if(lt(t,{s:.3f}),({s:.3f}-t)/{max(s-fo,0.001):.3f},"
            f"if(lt(t,{e:.3f}),0,if(lt(t,{e+fade_masuk:.3f}),(t-{e:.3f})/{fade_masuk:.3f},1))))")
    return str(gain) + (('*' + '*'.join(faktor)) if faktor else '')


def ukur_loudnorm(path_atau_cmd, dari_cmd=False):
    cmd = path_atau_cmd if dari_cmd else ['ffmpeg', '-i', path_atau_cmd]
    p = subprocess.run(cmd + ['-af', 'loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json',
                              '-f', 'null', '-'], capture_output=True, text=True)
    return json.loads(p.stderr[p.stderr.rindex('{'):p.stderr.rindex('}') + 1])


def bangun_mix(baris, t0, dur_total, pembuka, work, pakai_sfx=True,
               musik_tunggal=True, slug='mix'):
    """Mix VO (concat berurutan, sinkron offset plan) + musik bed
    (hening dimatikan dengan fade) + lonceng + SFX per kemunculan.
    Mengembalikan (path_mix, laporan_dict)."""
    inputs, filt, labels = [], [], []
    # VO berurutan: tiap baris di-pad ke durasi offset berikutnya
    vo_labels = []
    if pembuka > 0:
        inputs += ['-f', 'lavfi', '-t', f'{pembuka:.3f}',
                   '-i', 'anullsrc=channel_layout=stereo:sample_rate=48000']
        filt.append(f'[0:a]atrim=0:{pembuka:.3f},asetpts=PTS-STARTPTS[vo-pembuka]')
        vo_labels.append('[vo-pembuka]')
    for i, b in enumerate(baris):
        idx = len(vo_labels)  # indeks input berikutnya (pembuka menggeser)
        inputs += ['-i', os.path.join(ROOT, b['vo']['file'])]
        if i + 1 < len(baris):
            dur_baris = baris[i + 1]['offset_dtk'] - b['offset_dtk']
        else:
            dur_baris = b['vo']['durasi_dtk'] + b['jeda_sesudah_dtk']
        filt.append(f'[{idx}:a]aresample=48000,atrim=0:{b["vo"]["durasi_dtk"]:.3f},'
                    f'apad,atrim=0:{dur_baris:.3f},asetpts=PTS-STARTPTS[vo{i}]')
        vo_labels.append(f'[vo{i}]')
    n_vo = len(vo_labels)
    filt.append(''.join(vo_labels) + f'concat=n={n_vo}:v=0:a=1[vo]')
    labels.append('[vo]')
    berikut = n_vo  # indeks input bebas berikutnya

    # musik bed
    jendela = jendela_hening(baris, t0, pembuka)
    babak_musik = [babak_key(baris[0])]
    if musik_tunggal:
        musik, gain = MUSIK[babak_musik[0]]
        # pembuka tanpa VO: lewati intro trek yang nyaris senyap
        # (bgm02 detik 0-4 mean -81..-50 dB; review Opus sampel
        # putaran 4 §2 peringatan pembuka) supaya pembuka terdengar
        geser_dtk = {'1204_bgm02_the-pyre.mp3': 4,
                     '1204_bgm05_death-of-kings.mp3': 2}.get(musik, 0)
        geser = ['-ss', str(geser_dtk)] if pembuka > 0 and geser_dtk else []
        inputs += geser + ['-stream_loop', '-1', '-i',
                           os.path.join(ROOT, 'audio/masuk', musik)]
        vol = ekspresi_volume_musik(gain, jendela)
        fade_in = 1.2 if pembuka > 0 else 2
        filt.append(f"[{berikut}:a]aresample=48000,atrim=0:{dur_total:.3f},"
                    f"volume='{vol}':eval=frame,afade=t=in:d={fade_in},"
                    f"afade=t=out:st={max(dur_total-3,0):.3f}:d=3[musik]")
        labels.append('[musik]')
        berikut += 1
    else:
        # mix episode penuh: satu bed per babak, ditempatkan pada rentangnya
        for k, (musik, gain) in MUSIK.items():
            bb = [b for b in baris if babak_key(b) == k]
            if not bb:
                continue
            mulai = pembuka + bb[0]['offset_dtk'] - t0
            selesai = pembuka + bb[-1]['offset_dtk'] - t0 \
                + bb[-1]['vo']['durasi_dtk'] + bb[-1]['jeda_sesudah_dtk']
            jen = [(s - mulai, e - mulai, kd) for s, e, kd in jendela
                   if mulai <= s < selesai]
            vol = ekspresi_volume_musik(gain, jen)
            inputs += ['-stream_loop', '-1', '-i',
                       os.path.join(ROOT, 'audio/masuk', musik)]
            filt.append(f"[{berikut}:a]aresample=48000,atrim=0:{selesai-mulai:.3f},"
                        f"volume='{vol}':eval=frame,afade=t=in:d=2,"
                        f"adelay={int(mulai*1000)}|{int(mulai*1000)}[musik{berikut}]")
            labels.append(f'[musik{berikut}]')
            berikut += 1

    # lonceng Innocent
    for b in baris:
        lon = b['mt']['suara'].get('lonceng_innocent')
        if lon:
            inputs += ['-i', BELL]
            st = pembuka + b['offset_dtk'] - t0
            cut = ',atrim=0:0.6,afade=t=out:st=0.4:d=0.2' if lon == 'terpotong' else ''
            filt.append(f'[{berikut}:a]aresample=48000{cut},volume=0.5,'
                        f'adelay={int(st*1000)}|{int(st*1000)}[bell{berikut}]')
            labels.append(f'[bell{berikut}]')
            berikut += 1

    # SFX per kemunculan + whoosh tirai + zoom transisi/pembuka
    sfx_dipasang, sfx_tanpa_aset = [], []
    if pakai_sfx:
        kejadian = []  # (waktu, token)
        if pembuka > 0:
            kejadian.append((0.2, 'whoosh-zoom'))
        for i, b in enumerate(baris):
            st = pembuka + b['offset_dtk'] - t0
            for tok in b['mt']['suara'].get('sfx') or []:
                if tok in SFX_DILEWATI or tok.startswith('lonceng'):
                    continue
                kejadian.append((st, tok))
            t = st + b['vo']['durasi_dtk']
            for j in b['rincian_jeda']:
                if j['jenis'] == 'tirai':
                    kejadian.append((t, '__tirai-masuk'))
                    kejadian.append((max(t, t + j['durasi_dtk'] - 0.5), '__tirai-keluar'))
                if j['jenis'].startswith('vo-masuk-transisi'):
                    kejadian.append((t, 'whoosh-zoom'))
                t += j['durasi_dtk']
        khusus = {'__tirai-masuk': ('1204_sfx_whoosh-tirai-masuk.wav', 0.35),
                  '__tirai-keluar': ('1204_sfx_whoosh-tirai-keluar.wav', 0.30)}
        for st, tok in kejadian:
            aset = khusus.get(tok) or SFX.get(tok)
            if not aset or not os.path.exists(os.path.join(ROOT, 'audio/masuk', aset[0])):
                sfx_tanpa_aset.append(tok)
                continue
            berkas, vol = aset
            inputs += ['-i', os.path.join(ROOT, 'audio/masuk', berkas)]
            filt.append(f'[{berikut}:a]aresample=48000,atrim=0:1.6,'
                        f'afade=t=out:st=1.3:d=0.3,volume={vol},'
                        f'adelay={int(st*1000)}|{int(st*1000)}[sfx{berikut}]')
            labels.append(f'[sfx{berikut}]')
            sfx_dipasang.append({'token': tok, 'waktu_dtk': round(st, 2),
                                 'aset': berkas, 'volume': vol})
            berikut += 1

    filt.append(''.join(labels) +
                f'amix=inputs={len(labels)}:normalize=0,atrim=0:{dur_total:.3f}[mix]')
    mix = os.path.join(work, f'{slug}.wav')
    run(['ffmpeg', '-y', '-v', 'error'] + inputs +
        ['-filter_complex', ';'.join(filt), '-map', '[mix]',
         '-c:a', 'pcm_s16le', mix])
    return mix, {'hening_jendela': [(round(s, 2), round(e, 2), k) for s, e, k in jendela],
                 'sfx_dipasang': sfx_dipasang,
                 'sfx_tanpa_aset': sorted(set(sfx_tanpa_aset)),
                 'babak_musik': babak_musik}


# ---------------------------------------------------------------- utama
def main():
    ap = argparse.ArgumentParser(description='Rakit babak/rentang pilot 1204')
    ap.add_argument('--babak', default='BABAK IV')
    ap.add_argument('--mulai', help='kode baris awal rentang, mis. V076')
    ap.add_argument('--selesai', help='kode baris akhir rentang, mis. V080·3')
    ap.add_argument('--pembuka-dtk', type=float, default=None,
                    help='pembuka tanpa VO (default 5,5 mode rentang, 6 mulai V076, 0 mode babak)')
    ap.add_argument('--pembuka-visual', help='berkas visual pembuka eksplisit (bawaan hanya mulai V076: '
                         'gerak-sampel-20261214/pembuka-dunia-r1.mp4; visual baris pertama ditolak)')
    ap.add_argument('--visual', default=os.path.join(ROOT, 'perakitan-akhir/visual-baris'))
    ap.add_argument('--ketat', action='store_true',
                    help='tolak placeholder/visual hilang/still tanpa label AI')
    ap.add_argument('--longgar', action='store_true',
                    help='izinkan placeholder (default mode babak)')
    ap.add_argument('--kredit', action='store_true')
    ap.add_argument('--srt-saja', action='store_true')
    ap.add_argument('--tanpa-sfx', action='store_true')
    ap.add_argument('--gain-episode-db', type=float, default=None)
    ap.add_argument('--hitung-gain-episode', action='store_true',
                    help='ukur mix audio episode penuh, tulis gain-episode.json')
    ap.add_argument('--keluaran', help='path mp4 keluaran')
    a = ap.parse_args()

    sp = json.load(open(os.path.join(ROOT, 'shot_plan.json')))
    B = sp['baris']
    # Adapter format produksi sekarang (audit Duet 2026-12-15): baris produksi
    # tidak punya babak/offset_dtk/rincian_jeda/mt; turunkan dari blok shot_plan.
    # Label babak per nomor blok (keputusan struktur episode): I Blok 1-7,
    # II Blok 8-14, III Blok 15-18, IV Blok 19-21. Turunkan dari nomor blok
    # bila label di data kosong/salah (temuan Duet: Blok 16-21 sempat
    # berlabel BABAK II sehingga rakit_babak galat).
    # Pembagian babak SATU SUMBER: episode-1204.yaml (bukan hardcode).
    import yaml as _yaml
    _cfg = _yaml.safe_load(open(os.path.join(ROOT, 'episode-1204.yaml')))
    _babak_cfg = _cfg['babak']
    def _babak_dari_nomor(n):
        for _bb in _babak_cfg:
            if _bb['blok'][0] <= n <= _bb['blok'][1]:
                if _bb['nama'] == 'PROLOG': return 'PROLOG'
                return f"{_bb['nama']} — {_bb['tahun'][0]}–{_bb['tahun'][1]}"
        return ''
    _babak = {}
    for _b in sp.get('blok', []):
        _label = _babak_dari_nomor(_b.get('blok_nomor', -1)) or _b.get('babak') or ''
        for _s in _b.get('shots', []):
            _babak[_s.get('kode')] = _label
    for _r in B:
        if not _r.get('babak'):
            _r['babak'] = _babak.get(_r.get('kode'), '')
        _r.setdefault('blok', _r.get('kode', ''))
        _r.setdefault('offset_dtk', _r.get('offset_global_dtk', 0.0))
        _r.setdefault('jeda_sesudah_dtk', 0.4)
        _r.setdefault('rincian_jeda', [])
        _mt = _r.setdefault('mt', {})
        _mt.setdefault('subtitle', {'cue': [{'mulai_relatif_dtk': 0.0,
            'durasi_dtk': (_r.get('vo') or {}).get('durasi_dtk', 0.0),
            'baris': [_r.get('teks', '')]}]})
        _mt.setdefault('suara', {})
        _mt.setdefault('peta_baru', None)
    os.makedirs(OUT, exist_ok=True)

    # SRT semua babak + penuh (cue bertumpuk diperbaiki)
    for k in MUSIK:
        bb = [b for b in B if babak_key(b) == k]
        n, fix = tulis_srt(bb, os.path.join(
            OUT, f"subtitle-{k.lower().replace(' ', '-')}.srt"), bb[0]['offset_dtk'])
        print(k, 'cue', n, 'tumpuk-diperbaiki', fix)
    n, fix = tulis_srt(B, os.path.join(OUT, 'subtitle-penuh.srt'), 0.0)
    print('penuh cue', n, 'tumpuk-diperbaiki', fix)
    if a.srt_saja:
        return

    gain_path = os.path.join(OUT, 'gain-episode.json')
    if a.hitung_gain_episode:
        dur_ep = B[-1]['offset_dtk'] + B[-1]['vo']['durasi_dtk'] \
            + B[-1]['jeda_sesudah_dtk']
        work_ep = os.path.join(OUT, 'kerja-gain-episode')
        os.makedirs(work_ep, exist_ok=True)
        mix_ep, lap_ep = bangun_mix(B, 0.0, dur_ep, 0.0, work_ep,
                                    pakai_sfx=False, musik_tunggal=False,
                                    slug='mix-episode')
        meas = ukur_loudnorm(mix_ep)
        gain_db = -16.0 - float(meas['input_i'])
        json.dump({'gain_db': round(gain_db, 2), 'sumber': 'mix-episode-penuh',
                   'input_i': meas['input_i'], 'input_tp': meas['input_tp'],
                   'durasi_dtk': round(dur_ep, 1)},
                  open(gain_path, 'w'), ensure_ascii=False, indent=1)
        print(json.dumps({'gain_episode_db': round(gain_db, 2),
                          'mix_input_i': meas['input_i'],
                          'mix_input_tp': meas['input_tp'],
                          'hening': lap_ep['hening_jendela']},
                         ensure_ascii=False, indent=1))
        return

    # --- pilih baris ---
    if a.mulai or a.selesai:
        kode = [b['kode'] for b in B]
        if a.mulai not in kode or a.selesai not in kode:
            raise SystemExit(f'kode tidak ditemukan: mulai={a.mulai} selesai={a.selesai}')
        i0, i1 = kode.index(a.mulai), kode.index(a.selesai)
        if i1 < i0:
            raise SystemExit('--selesai sebelum --mulai')
        baris = B[i0:i1 + 1]
        slug = f"{a.mulai}-{a.selesai}".replace('·', '-')
        ketat = not a.longgar
        pembuka = (PEMBUKA_BAWAAN[a.mulai][1] if a.mulai in PEMBUKA_BAWAAN else 5.5) \
            if a.pembuka_dtk is None else a.pembuka_dtk
    else:
        baris = [b for b in B if babak_key(b) == a.babak]
        if not baris:
            raise SystemExit(f'babak tidak ditemukan: {a.babak}')
        slug = a.babak.lower().replace(' ', '-') + '-full'
        ketat = a.ketat
        pembuka = 0.0 if a.pembuka_dtk is None else a.pembuka_dtk
    t0 = baris[0]['offset_dtk']
    dur_total = pembuka + (baris[-1]['offset_dtk'] - t0
                           + baris[-1]['vo']['durasi_dtk']
                           + baris[-1]['jeda_sesudah_dtk'])
    if a.kredit:
        dur_total += 8
    work = os.path.join(OUT, 'kerja-' + slug)
    os.makedirs(work, exist_ok=True)

    # --- validasi visual + label AI (sebelum render apa pun) ---
    manifest_path = os.path.join(a.visual, 'label-ai.json')
    manifest = {}
    if os.path.exists(manifest_path):
        manifest = json.load(open(manifest_path)).get('terverifikasi', {})
    masalah, placeholder, tanpa_label = [], [], []
    sumber_baris = {}
    for b in baris:
        mp4 = os.path.join(a.visual, b['kode'] + '.mp4')
        png = os.path.join(a.visual, b['kode'] + '.png')
        sumber = mp4 if os.path.exists(mp4) else (png if os.path.exists(png) else None)
        sumber_baris[b['kode']] = sumber
        if sumber is None:
            placeholder.append(b['kode'])
            if ketat:
                masalah.append(f"{b['kode']}: visual hilang (placeholder ditolak mode ketat)")
            continue
        rusak = gambar_rusak(sumber)
        if rusak:
            masalah.append(f"{b['kode']}: {rusak} ({sumber})")
            continue
        if b['mt'].get('panel_aktif'):
            entri = manifest.get(b['kode'])
            if not entri or entri.get('sha256') != hash_berkas(sumber):
                tanpa_label.append(b['kode'])
                if ketat:
                    masalah.append(f"{b['kode']}: still/panel tanpa label AI terverifikasi "
                                   f"di label-ai.json (hash cocok wajib)")
    if masalah:
        raise SystemExit('DITOLAK (mode ketat/rusak):\n- ' + '\n- '.join(masalah))

    # --- segmen visual mengikuti urutan rincian_jeda ---
    seglist, laporan_seg = [], []

    def tambah_segmen(label, sumber, dur, vf):
        seg = os.path.join(work, label.replace('/', '_') + '.mp4')
        laporan_seg.append(render_segmen(seg, sumber, dur, vf, label))
        seglist.append(seg)

    sumber_pembuka = selesaikan_pembuka(baris[0]['kode'], pembuka,
                                        a.pembuka_visual,
                                        sumber_baris[baris[0]['kode']])
    if pembuka > 0:
        vf = vf_pembuka_zoom(pembuka) if sumber_pembuka.lower().endswith('.png') \
            else vf_band(pembuka)
        tambah_segmen('pembuka', sumber_pembuka, pembuka, vf)

    for i, b in enumerate(baris):
        sumber = sumber_baris[b['kode']]
        if sumber is None:  # placeholder hanya mode longgar
            sumber = os.path.join(work, b['kode'] + '.png')
            if not os.path.exists(sumber):
                kartu_placeholder(b, sumber)
        # potongan: VO lalu tiap jeda, urut; tirai = klip tirai,
        # transisi sesudah tirai = visual baris berikutnya (bila ada)
        potongan = [('vo', b['vo']['durasi_dtk'], sumber, 'band')]
        sesudah_tirai = False
        for j in b['rincian_jeda']:
            if j['jenis'] == 'tirai':
                roman, klip, png_tirai = tirai_klip(j['keterangan'])
                if os.path.exists(klip) and not gambar_rusak(klip):
                    entri = manifest.get(f'tirai-{roman}')
                    if ketat and (not entri or entri.get('sha256') != hash_berkas(klip)):
                        raise SystemExit(f"tirai {roman}: label AI klip belum terverifikasi "
                                         f"di label-ai.json")
                    potongan.append((f'tirai{roman}', j['durasi_dtk'], klip, 'tirai'))
                elif ketat:
                    raise SystemExit(f'tirai {roman}: klip animasi tidak ada/rusak: {klip}')
                else:
                    potongan.append((f'tirai{roman}', j['durasi_dtk'], png_tirai, 'tirai'))
                sesudah_tirai = True
            elif sesudah_tirai and j['jenis'].startswith('vo-masuk-transisi'):
                nxt = None
                idx_global = B.index(b)
                if idx_global + 1 < len(B):
                    nk = B[idx_global + 1]['kode']
                    for ext in ('.mp4', '.png'):
                        p = os.path.join(a.visual, nk + ext)
                        if os.path.exists(p) and not gambar_rusak(p):
                            nxt = p
                            break
                potongan.append(('transisi', j['durasi_dtk'], nxt or sumber, 'band'))
                sesudah_tirai = False
            else:
                potongan.append((j['jenis'], j['durasi_dtk'], sumber, 'band'))
        # gabung potongan berurutan bersumber+mode sama
        gabung = []
        for nama, dur, src, mode in potongan:
            if gabung and gabung[-1][2] == src and gabung[-1][3] == mode:
                gabung[-1] = (gabung[-1][0] + '+' + nama, gabung[-1][1] + dur, src, mode)
            else:
                gabung.append((nama, dur, src, mode))
        for nama, dur, src, mode in gabung:
            if mode == 'band':
                vf = vf_band(dur)
            elif mode == 'tirai':
                vf = vf_tirai(dur, None if src.lower().endswith('.png')
                               else probe_durasi(src))
            else:
                vf = vf_penuh(dur)
            tambah_segmen(f"{b['kode']}-{nama}", src, dur, vf)

    if a.kredit:
        kp = os.path.join(work, 'kredit.png')
        kartu_kredit(kp)
        tambah_segmen('kredit', kp, 8.0, vf_penuh(8.0))

    with open(os.path.join(work, 'segs.txt'), 'w') as f:
        for s in seglist:
            f.write(f"file '{s}'\n")
    video = os.path.join(work, 'video.mp4')
    run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0',
         '-i', os.path.join(work, 'segs.txt'), '-c', 'copy', video])
    dur_video = probe_durasi(video)

    # --- audio + subtitle rentang ini ---
    mix, laporan_audio = bangun_mix(baris, t0, dur_total, pembuka, work,
                                    pakai_sfx=not a.tanpa_sfx, slug='mix-' + slug)
    cue, cue_fix = kumpulkan_cue(baris, t0, pembuka)
    srt = os.path.join(OUT, f'subtitle-{slug}.srt')
    n_cue, _ = tulis_srt(baris, srt, t0, pembuka)
    ass = os.path.join(work, 'subtitle-band.ass')
    tulis_ass(cue, ass)

    # --- loudness: satu gain episode + limiter, ukur hasil encode ---
    meas_mix = ukur_loudnorm(mix)
    gain_sumber = 'dihitung-dari-mix-ini'
    if a.gain_episode_db is not None:
        gain_db, gain_sumber = a.gain_episode_db, 'argumen --gain-episode-db'
    elif os.path.exists(gain_path):
        gain_db = float(json.load(open(gain_path))['gain_db'])
        gain_sumber = 'gain-episode.json'
    else:
        gain_db = -16.0 - float(meas_mix['input_i'])
    out_mp4 = a.keluaran or os.path.join(OUT, f'rakit-{slug}.mp4')
    meas_out = None
    for percobaan in range(3):
        ln = (f'volume={gain_db:.2f}dB,aresample=192000,'
              f'alimiter=limit=0.84:level=false,aresample=48000')
        run(['ffmpeg', '-y', '-v', 'error', '-i', video, '-i', mix,
             '-vf', f'ass={ass}', '-af', ln,
             '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20',
             '-pix_fmt', 'yuv420p', '-r', '30',
             '-c:a', 'aac', '-b:a', '192k', '-t', f'{dur_total:.3f}',
             '-movflags', '+faststart', out_mp4])
        meas_out = ukur_loudnorm(out_mp4)
        i_out, tp_out = float(meas_out['input_i']), float(meas_out['input_tp'])
        if -16.5 <= i_out <= -15.5 and tp_out <= -1.0:
            break
        # sesuaikan gain lokal; berkas gain episode hanya diperbarui
        # pada rakitan babak/penuh supaya sampel tidak menggeser episode
        gain_db += (-16.0 - i_out) if tp_out <= -1.0 else min(-16.0 - i_out, -0.5)
        gain_sumber += f' +penyesuaian-encode-{percobaan+1}'
    if not (a.mulai or a.selesai) and a.gain_episode_db is None:
        json.dump({'gain_db': round(gain_db, 2), 'sumber': gain_sumber,
                   'input_i_encode': meas_out['input_i'],
                   'input_tp_encode': meas_out['input_tp']},
                  open(gain_path, 'w'), ensure_ascii=False, indent=1)

    laporan = {
        'slug': slug, 'ketat': ketat, 'pembuka_dtk': pembuka,
        'pembuka_visual': sumber_pembuka,
        'baris': [baris[0]['kode'], baris[-1]['kode']], 'jumlah_baris': len(baris),
        'durasi_plan_dtk': round(dur_total, 3),
        'durasi_video_terukur_dtk': round(dur_video, 3) if dur_video else None,
        'durasi_keluaran_dtk': round(probe_durasi(out_mp4), 3),
        'segmen': laporan_seg,
        'visual_placeholder': placeholder, 'still_tanpa_label': tanpa_label,
        'subtitle_cue': n_cue, 'cue_tumpuk_diperbaiki': cue_fix,
        'audio': laporan_audio,
        'loudness': {'mix_input_i': meas_mix['input_i'],
                     'gain_db_dipakai': round(gain_db, 2),
                     'gain_sumber': gain_sumber,
                     'encode_input_i': meas_out['input_i'],
                     'encode_input_tp': meas_out['input_tp'],
                     'target': '-16 LUFS +-0,5, TP <= -1,0'},
        'keluaran': out_mp4, 'srt': srt}
    lap_path = os.path.join(OUT, f'laporan-{slug}.json')
    json.dump(laporan, open(lap_path, 'w'), ensure_ascii=False, indent=1)
    print(json.dumps({k: laporan[k] for k in
                      ('slug', 'ketat', 'pembuka_dtk', 'baris', 'durasi_plan_dtk',
                       'durasi_keluaran_dtk', 'visual_placeholder',
                       'still_tanpa_label', 'subtitle_cue',
                       'cue_tumpuk_diperbaiki', 'loudness', 'keluaran')},
                     ensure_ascii=False, indent=1))
    print('laporan lengkap:', lap_path)


if __name__ == '__main__':
    main()
