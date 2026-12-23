#!/usr/bin/env python3
"""Bangun 3 tirai fase sisanya (PROLOG, PRE FALL, POST FALL) v1 — Atlas Chronicle.

Format = v5 THE FALL persis (bangun-tirai-the-fall-v5.py) + jawaban Opus
konsultasi semalam (laporan-diskusi-opus-tirai-fase-semalam.md Bagian 1).
Skrip MANDIRI: tidak menyentuh anim_3menit.py, naskah, VO, still, file
v1-v5 THE FALL, atau git. Frame render ke /tmp lalu DIHAPUS sesudah mux.

KEPUTUSAN YANG DITERAPKAN (semalam, bisa Skipper ubah pagi hari):
  * Judul Prolog 2 baris "THE WORLD WHEN / CONSTANTINOPLE FELL", ukuran
    auto-fit terbesar agar baris terlebar <=1088 px (85% lebar aman) —
    Opus G2. Varian (judul baris 1 kecil 54 px) TIDAK dirender — [PAGI].
  * Baris tahun Prolog "12 APRIL 1204" (keputusan 22:19, kartu judul
    episode). Default Opus H1 "1198-1210" TIDAK dipakai — baris tahun
    sudah ditetapkan 22:19; bila Skipper pilih rentang, ganti 1 baris.
  * Atribusi PRE FALL "Juvenal, Satires VI" (Opus G5.2 — samakan dengan
    "Ovid, Metamorphoses XV"; "Psalm 115:1" tetap penomoran modern).
  * Keluar Prolog: judul MEMUDAR di tempat (terbang=False) — Opus H3
    default; label "PROLOG" di kepala rel adalah urusan integrasi plan,
    bukan mockup. PRE/POST FALL keluar seperti v5 (terbang ke kepala rel).
  * Hierarki quote Opus G1 (terjemahan 75%, atribusi kapital + spasi)
    TIDAK diterapkan — butuh persetujuan Skipper; ikut desain blok v5.
  * G5.1 (keluar: hanya nama fase yang terbang) TIDAK diterapkan —
    usulan Opus, butuh keputusan Skipper; 3 tirai ini konsisten dengan v5.
  * Durasi ikut spesifikasi: Prolog 3,0 dtk (varian 4,0 dtk dirender
    terpisah — Opus H4), PRE/POST FALL 4,0 dtk. Waktu quote terlihat
    penuh dicatat di manifest (Opus G1 minta dilaporkan).

ATURAN PEMILIHAN STILL (20 ubin, grid 5x4):
  * Kandidat = still dengan tanggal cerita di rentang fase (PRE FALL
    1198-1204.25; POST FALL 1205.0-1210), kilas balik ikut tanggal
    kilas-baliknya, dijepit ke rentang episode (s33 1165 + s42 1174
    -> PRE FALL; s89 1228, s122 1241, s123 1258, s120 1261, s121
    akhir abad 13 -> POST FALL). Still what-if S10 DIKECUALIKAN
    (skenario hipotetis, bukan peristiwa fase).
  * Dari kandidat diambil 20 secara SISTEMATIS (urut kronologis,
    indeks round(i*N/20), i=0..19) — objektif, dapat direproduksi,
    sebaran kronologis + semua keluarga yang memang ada di fase itu.
  * Penyesuaian terdokumentasi: POST FALL s120 (1261, penaklukan
    kembali — penutup utas B, V155) MASUK menggantikan s121 (stepa
    generik akhir abad 13); s89 (juru tulis ~1228) tetap terbuang.
  * Aturan G4 (Opus): still beat PERTAMA sesudah tirai tidak boleh di
    ubin paling menonjol — diterapkan sebagai pertukaran posisi:
    PRE FALL s07 (#2 -> #16 sudut bawah-kiri); POST FALL s72
    (#1 -> #20); Prolog s01 (baris 1 -> baris 3).
  * Aturan B (Opus): ubin yang sama tidak boleh di posisi grid yang
    sama di dua tirai — Prolog: s02 dipindah (baris 1 -> baris 2)
    karena di THE FALL ia di (baris 1, kolom 4).
  * Aturan F (Opus): dua gambar subjek+tempat sama tidak bersebelahan
    — di PRE FALL s13/s30 tidak ada (keduanya THE FALL); di POST FALL
    s92/s101 tidak bersebelahan karena s101 tidak terpilih.
  * s40/s41 = PRE FALL (Opus C/D); s43 DIKECUALIKAN (Opus D);
    s05/s12 masuk latar Prolog (Opus E).
"""
import glob, json, math, os, re, shutil, subprocess, sys, tempfile

os.environ.setdefault('MC_WORK', '../external/map-collage')
sys.path.insert(0, '../external/map-collage')
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageOps, ImageFilter
from collage import font as cfont

WS = '../../..'
OUT = os.path.join(WS, 'produksi-1204/tirai-fase')
W, H, FPS = 1280, 720, 30

FONT_ALEGREYA_B = os.path.join(WS, 'produksi-1204/peta/fonts/AlegreyaSans-Bold.ttf')
FONT_ALEGREYA_I = os.path.join(WS, 'map-collage/fonts/alegreya_i.ttf')
FONT_ALEGREYA_SANS_R = os.path.join(WS, 'produksi-1204/peta/fonts/AlegreyaSans-Regular.ttf')
MUSIK = os.path.join(WS, 'produksi-1204/peta/mix_v4_16lufs.wav')
WHOOSH = os.path.join(WS, 'map-collage/sfx/whoosh.wav')

LABEL_KOLEKTIF = 'AI generated images'
LABEL_OPASITAS = 0.5
BLOK_CY = 360
BACK_BRIGHTNESS = 0.35
DARK = (24, 19, 13)
KREM = (252, 242, 222, 255)
KREM_REDUP = (228, 218, 198, 255)
KREM_TERJ = (208, 198, 178, 255)
KREM_ATR = (190, 180, 160, 255)
GAP_JUDUL_BARIS = 10   # antar baris judul (Prolog 2 baris)
GAP_JUDUL_TAHUN = 16   # judul -> tahun (v5)
GAP_BLOK_QUOTE = 32    # blok judul -> blok quote (v5)
GAP_QUOTE_BARIS = 10   # baris Latin 1 -> 2 / terjemahan 1 -> 2 (v5)
GAP_LATIN_TERJ = 18    # Latin -> terjemahan (v5)
GAP_TERJ_ATR = 12      # terjemahan -> atribusi (v5)


def path(rel):
    return os.path.join(WS, 'produksi-1204', rel)


def sepia_tile(im, size, brightness=BACK_BRIGHTNESS):
    im = ImageOps.fit(im, size, Image.LANCZOS)
    g = im.convert('L')
    sep = ImageOps.colorize(g, black=(24, 16, 8), white=(235, 220, 185))
    sep = ImageEnhance.Brightness(sep).enhance(brightness)
    return sep.convert('RGB')


def build_belakang(placements):
    """placements = [(sid, rel, x, y, w, h)] — ubin rapat sepia 35% (v5)."""
    back = Image.new('RGB', (W, H), (0, 0, 0))
    for (sid, rel, x, y, w, h) in placements:
        im = Image.open(path(rel)).convert('RGB')
        back.paste(sepia_tile(im, (w, h)), (x, y))
    return back


def grid_5x4(ids):
    """20 still -> ubin 256x180, urut baris (v5)."""
    assert len(ids) == 20, 'grid 5x4 butuh 20 still, dapat %d' % len(ids)
    return [(sid, rel, (i % 5) * 256, (i // 5) * 180, 256, 180)
            for i, (sid, rel) in enumerate(ids)]


def _ink_box(teks, font):
    tmp = Image.new('RGBA', (1400, 300), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    d.text((700, 0), teks, font=font, fill=(255, 255, 255, 255), anchor='ma')
    return tmp.getbbox()


def _teks_berbayang(w, h, baris):
    lay = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    sh = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh)
    for (teks, font, y, fill, y0) in baris:
        ds.text((w / 2, y - y0), teks, font=font, fill=(24, 19, 13, 255), anchor='ma')
    sh = sh.filter(ImageFilter.GaussianBlur(2))
    lay.alpha_composite(sh, (2, 2))
    d = ImageDraw.Draw(lay)
    for (teks, font, y, fill, y0) in baris:
        d.text((w / 2, y - y0), teks, font=font, fill=fill, anchor='ma')
    return lay


def ukuran_judul_auto(baris_judul, maks_lebar=1088):
    """Opus G2: ukuran judul terbesar agar baris terlebar <=1088 px."""
    for px in range(108, 59, -2):
        f = ImageFont.truetype(FONT_ALEGREYA_B, px)
        lebar = max(_ink_box(b, f)[2] - _ink_box(b, f)[0] for b in baris_judul)
        if lebar <= maks_lebar:
            return px, lebar
    return 60, max(_ink_box(b, ImageFont.truetype(FONT_ALEGREYA_B, 60))[2]
                   - _ink_box(b, ImageFont.truetype(FONT_ALEGREYA_B, 60))[0]
                   for b in baris_judul)


def build_teks(cfg):
    """Judul 1-2 baris + tahun; quote Latin 1-2 baris + terjemahan 1-2
    baris + atribusi — desain blok v5 (ukuran/warna/jeda sama). Blok
    (judul+tahun+quote) dipusatkan vertikal di BLOK_CY=360.
    Mengembalikan (judul_layer, quote_layer, cy_judul, cy_quote, ukuran)."""
    j_px = cfg['judul_px']
    t_px = round(38 * j_px / 108)  # tahun skala proporsional v5 (108:38)
    f_judul = ImageFont.truetype(FONT_ALEGREYA_B, j_px)
    f_tahun = ImageFont.truetype(FONT_ALEGREYA_B, t_px)
    f_quote = ImageFont.truetype(FONT_ALEGREYA_I, 24)
    f_terj = ImageFont.truetype(FONT_ALEGREYA_SANS_R, 20)
    f_atr = ImageFont.truetype(FONT_ALEGREYA_SANS_R, 16)
    b_j = [_ink_box(b, f_judul) for b in cfg['judul_baris']]
    b_t = _ink_box(cfg['tahun'], f_tahun)
    b_q = [_ink_box(b, f_quote) for b in cfg['latin']]
    b_e = [_ink_box(b, f_terj) for b in cfg['terjemahan']]
    b_a = _ink_box(cfg['atribusi'], f_atr)
    h_j = [b[3] - b[1] for b in b_j]
    h_t = b_t[3] - b_t[1]
    h_q = [b[3] - b[1] for b in b_q]
    h_e = [b[3] - b[1] for b in b_e]
    h_a = b_a[3] - b_a[1]
    judul_ink_h = (sum(h_j) + GAP_JUDUL_BARIS * (len(h_j) - 1)
                   + GAP_JUDUL_TAHUN + h_t)
    quote_ink_h = (sum(h_q) + GAP_QUOTE_BARIS * (len(h_q) - 1) + GAP_LATIN_TERJ
                   + sum(h_e) + GAP_QUOTE_BARIS * (len(h_e) - 1)
                   + GAP_TERJ_ATR + h_a)
    total_ink_h = judul_ink_h + GAP_BLOK_QUOTE + quote_ink_h
    top_ink = BLOK_CY - total_ink_h / 2
    PAD = 10
    lebar_judul = max(b[2] - b[0] for b in b_j)
    lebar_quote = max([b[2] - b[0] for b in b_q]
                      + [b[2] - b[0] for b in b_e] + [b_a[2] - b_a[0]])
    w_judul_lay = max(800, lebar_judul + 2 * PAD + 20)
    w_quote_lay = 700
    baris_j = []
    y = PAD
    for i, b in enumerate(b_j):
        baris_j.append((cfg['judul_baris'][i], f_judul, y, KREM, b[1]))
        y += h_j[i] + (GAP_JUDUL_BARIS if i < len(b_j) - 1 else GAP_JUDUL_TAHUN)
    baris_j.append((cfg['tahun'], f_tahun, y, KREM, b_t[1]))
    judul = _teks_berbayang(w_judul_lay, judul_ink_h + 2 * PAD, baris_j)
    baris_q = []
    y = PAD
    for i, b in enumerate(b_q):
        baris_q.append((cfg['latin'][i], f_quote, y, KREM_REDUP, b[1]))
        y += h_q[i] + (GAP_QUOTE_BARIS if i < len(b_q) - 1 else GAP_LATIN_TERJ)
    for i, b in enumerate(b_e):
        baris_q.append((cfg['terjemahan'][i], f_terj, y, KREM_TERJ, b[1]))
        y += h_e[i] + (GAP_QUOTE_BARIS if i < len(b_e) - 1 else GAP_TERJ_ATR)
    baris_q.append((cfg['atribusi'], f_atr, y, KREM_ATR, b_a[1]))
    quote = _teks_berbayang(w_quote_lay, quote_ink_h + 2 * PAD, baris_q)
    cy_j = top_ink + judul_ink_h / 2
    cy_q = top_ink + judul_ink_h + GAP_BLOK_QUOTE + quote_ink_h / 2
    ukuran = dict(judul_px=j_px, tahun_px=t_px, judul_lebar_px=lebar_judul,
                  judul_tinta_h_px=sum(h_j), tahun_tinta_h_px=h_t,
                  quote_lebar_px=lebar_quote,
                  blok_total_h_px=total_ink_h, blok_atas_px=top_ink,
                  blok_bawah_px=top_ink + total_ink_h,
                  cy_judul=cy_j, cy_quote=cy_q)
    return judul, quote, cy_j, cy_q, ukuran


def clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def lerp(a, b, k):
    return a + (b - a) * k


def ease_out(k):
    return 1.0 - (1.0 - k) ** 3


def paste_layer(canvas, layer, cx, cy, scale=1.0, alpha=1.0, dx=0.0, dy=0.0):
    if alpha <= 0:
        return
    w, h = layer.size
    nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
    s = layer.resize((nw, nh), Image.LANCZOS)
    if alpha < 1.0:
        a = s.getchannel('A').point(lambda v: int(v * alpha))
        s = s.copy(); s.putalpha(a)
    canvas.alpha_composite(s, (int(cx - nw / 2 + dx), int(cy - nh / 2 + dy)))

def render_frame(t, back, judul, quote, cy_j, cy_q, cfg):
    """Sama seperti v5, diparametri durasi + flag terbang.
    hold = DUR-0,8 (mulai keluar), keluar_s1 = DUR-0,1 (v5: 3,2/3,9
    pada 4,0 dtk). Prolog (terbang=False): keluar memudar + mengecil
    DI TEMPAT (Opus H3); fase lain: terbang ke kepala rel (1200,30)."""
    dur = cfg['durasi_s']
    hold, keluar_s1 = dur - 0.8, dur - 0.1
    frame = Image.new('RGBA', (W, H), DARK + (255,))
    mos = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    a_back = clamp(t / 0.3)
    if a_back > 0:
        b = back.convert('RGBA')
        if a_back < 1:
            b.putalpha(int(a_back * 255))
        mos.alpha_composite(b, (0, 0))
    if t < 1.0:
        scale_m, alpha_m = 1.0, 1.0
    elif t < hold:
        scale_m = 1.0 + 0.03 * ((t - 1.0) / (hold - 1.0))
        alpha_m = 1.0
    elif t < keluar_s1:
        k = (t - hold) / 0.7
        scale_m, alpha_m = lerp(1.03, 0.90, k), 1.0 - k
    else:
        scale_m, alpha_m = 0.90, 0.0
    if alpha_m > 0:
        nw, nh = int(W * scale_m), int(H * scale_m)
        m = mos.resize((nw, nh), Image.LANCZOS)
        if alpha_m < 1.0:
            a = m.getchannel('A').point(lambda v: int(v * alpha_m))
            m = m.copy(); m.putalpha(a)
        frame.alpha_composite(m, ((W - nw) // 2, (H - nh) // 2))
    if t < hold:
        k_out = 0.0
    elif t < keluar_s1:
        k_out = (t - hold) / 0.7
    else:
        k_out = 1.0
    if cfg.get('terbang', True):
        cx_out = lerp(640, 1200, k_out)
        cy_out_j = lerp(cy_j, 30, k_out)
        cy_out_q = lerp(cy_q, 30, k_out)
        scale_out = lerp(1.0, 0.22, k_out)
    else:
        cx_out, cy_out_j, cy_out_q = 640, cy_j, cy_q
        scale_out = lerp(1.0, 0.94, k_out)
    alpha_out = 1.0 - k_out
    jm, jd, jn = cfg['judul_masuk']
    if t < jm:
        a_j, dy_j, s_j = 0.0, jn, 1.03
    elif t < jm + jd:
        k = ease_out((t - jm) / jd)
        a_j, dy_j, s_j = k, lerp(jn, 0, k), lerp(1.03, 1.0, k)
    else:
        a_j, dy_j, s_j = 1.0, 0.0, 1.0
    paste_layer(frame, judul, cx_out, cy_out_j,
                scale=s_j * scale_out, alpha=a_j * alpha_out, dy=dy_j * (1 - k_out))
    qm, qd = cfg['quote_masuk']
    if t < qm:
        a_q = 0.0
    elif t < qm + qd:
        a_q = (t - qm) / qd
    else:
        a_q = 1.0
    paste_layer(frame, quote, cx_out, cy_out_q,
                scale=scale_out, alpha=a_q * alpha_out)
    if t >= qm:
        if t < hold:
            a_l = clamp((t - qm) / 0.3)
        elif t < keluar_s1:
            a_l = 1.0 - (t - hold) / 0.7
        else:
            a_l = 0.0
        if a_l > 0:
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(lay)
            f = cfont('sans', 22)
            tw = d.textlength(LABEL_KOLEKTIF, font=f)
            d.text((W - 24 - tw, H - 24 - 22), LABEL_KOLEKTIF, font=f,
                   fill=(52, 40, 28), stroke_width=1, stroke_fill=(252, 246, 232))
            a = lay.getchannel('A').point(lambda v: int(v * a_l * LABEL_OPASITAS))
            lay.putalpha(a)
            frame.alpha_composite(lay)
    return frame.convert('RGB')


def render_curtain(cfg):
    """Render 1 tirai: statis PNG + klip MP4 + manifest JSON. Mengembalikan
    ukuran terukur + waktu quote terlihat penuh (detik)."""
    dur = cfg['durasi_s']
    nfr = int(FPS * dur)
    hold = dur - 0.8
    for (sid, rel, *_r) in cfg['placements']:
        if not os.path.exists(path(rel)):
            raise SystemExit('BERKAS HILANG (belakang %s): %s' % (sid, path(rel)))
    back = build_belakang(cfg['placements'])
    judul, quote, cy_j, cy_q, ukuran = build_teks(cfg)
    print('%-10s ukuran:' % cfg['nama'], json.dumps(ukuran, ensure_ascii=False))
    statis = render_frame(2.0, back, judul, quote, cy_j, cy_q, cfg)
    statis.save(os.path.join(OUT, cfg['file_statis']))
    print('  PNG statis OK ->', cfg['file_statis'])
    tmp = tempfile.mkdtemp(prefix='tirai-3fase-')
    try:
        for i in range(nfr):
            t = i / FPS
            render_frame(t, back, judul, quote, cy_j, cy_q, cfg).save(
                os.path.join(tmp, 'f%03d.png' % i))
        print('  %d frame OK' % nfr)
        audio = os.path.join(tmp, 'audio.wav')
        filt = ('[0:a]atrim=0:%g,asetpts=PTS-STARTPTS,volume=0.8[mus];'
                '[1:a]atrim=0:%g,asetpts=PTS-STARTPTS,volume=0.25,adelay=0|0[who];'
                '[mus][who]amix=inputs=2:duration=first:normalize=0[aout]' % (dur, dur))
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', MUSIK, '-i', WHOOSH,
                        '-filter_complex', filt, '-map', '[aout]', '-t', str(dur), audio],
                       check=True)
        mp4 = os.path.join(OUT, cfg['file_mp4'])
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS),
                        '-i', os.path.join(tmp, 'f%03d.png'), '-i', audio,
                        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18',
                        '-c:a', 'aac', '-b:a', '160k', '-t', str(dur), mp4], check=True)
        print('  MP4 OK ->', cfg['file_mp4'])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    quote_terlihat_s = round(hold - (cfg['quote_masuk'][0] + cfg['quote_masuk'][1]), 2)
    man = {
        'tirai': cfg['nama'], 'versi': cfg['versi'], 'durasi_s': dur, 'fps': FPS,
        'ukuran': [W, H],
        'format': 'kartu judul v5 persis (bangun-tirai-the-fall-v5.py) + jawaban '
                  'Opus semalam (laporan-diskusi-opus-tirai-fase-semalam.md Bag. 1)',
        'judul': {'baris': cfg['judul_baris'], 'px': cfg['judul_px'],
                  'tahun': cfg['tahun'],
                  'font': 'Alegreya Sans Bold, krem (252,242,222), font saja tanpa kotak',
                  'masuk': 'fade + naik %d px ease-out, %.1f-%.1f dtk (BUKAN slap)'
                           % (cfg['judul_masuk'][2], cfg['judul_masuk'][0],
                              cfg['judul_masuk'][0] + cfg['judul_masuk'][1]),
                  'keluar': ('mengecil + terbang ke kepala rel (1200,30) 700 ms'
                             if cfg.get('terbang', True) else
                             'memudar + mengecil DI TEMPAT 700 ms (Opus H3 — judul '
                             'episode bukan nama fase)')},
        'quote': {'latin': cfg['latin'], 'terjemahan': cfg['terjemahan'],
                  'atribusi': cfg['atribusi'],
                  'font': 'Latin Alegreya Italic 24 px krem redup (228,218,198); '
                          'terjemahan Alegreya Sans Regular 20 px (208,198,178); '
                          'atribusi Alegreya Sans Regular 16 px (190,180,160), em-dash',
                  'masuk_s': cfg['quote_masuk'][0],
                  'masuk_dur': cfg['quote_masuk'][1],
                  'terlihat_penuh_s': quote_terlihat_s,
                  'catatan_waktu_baca': ('quote utuh terlihat %.1f dtk (masuk penuh '
                    '%.1f dtk, mulai keluar %.1f dtk); terjemahan 12 kata butuh '
                    '~3 dtk (Opus G1) — pilihan durasi [PAGI]'
                    % (quote_terlihat_s, cfg['quote_masuk'][0] + cfg['quote_masuk'][1], hold))},
        'latar': cfg['latar_catatan'],
        'belakang_jumlah': len(cfg['placements']),
        'belakang_brightness': BACK_BRIGHTNESS,
        'belakang': [{'id': s, 'file': r} for (s, r, *_x) in cfg['placements']],
        'label_kolektif': LABEL_KOLEKTIF,
        'label_opasitas': LABEL_OPASITAS,
        'musik': 'peta/mix_v4_16lufs.wav (%.1f dtk pertama, volume 0.8)' % dur,
        'sfx': 'whoosh.wav volume 0.25 di 0,0 dtk; TANPA slap; TANPA VO/subtitle',
        'aturan_pemilihan_still': cfg['aturan'],
        'ukuran_terukur': ukuran,
    }
    with open(os.path.join(OUT, cfg['file_json']), 'w') as f:
        json.dump(man, f, indent=2, ensure_ascii=False)
    print('  manifest OK ->', cfg['file_json'],
          '| quote terlihat penuh %.1f dtk' % quote_terlihat_s)
    return ukuran, quote_terlihat_s

# ------------------------------------------------------------------ data still
# (id, path relatif thd produksi-1204)
STILL = {
 's01': 'segmen-01/still/s01-v001-kapal-di-tembok.png',
 's02': 'segmen-01/still/s02-v002-dandolo-dari-belakang.png',
 's03': 'segmen-01/still/s03-v003-pasukan-salib-menyerbu-kota.png',
 's04': 'segmen-01/still/s04-v004-raja-dan-peta-dunia.png',
 's05': 'segmen-01/still/s05-v005-konstantinopel-kota-terkaya.png',
 's06': 'segmen-01/still/s06-v011-fibonacci-pisa.png',
 's07': 'segmen-01/still/s07-v014-paus-menyerukan-salib.png',
 's08': 'segmen-01/still/s08-v015-al-adil-fustat.png',
 's09': 'segmen-01/still/s09-v024-ecry-mengambil-salib.png',
 's10': 'segmen-01/still/s10-v006-raja-inggris-normandia.png',
 's11': 'segmen-01/still/s11-v007-stepa-tanpa-kekaisaran.png',
 's12': 'segmen-01/still/s12-v009-pasukan-salib-menuju-mesir.png',
 's13': 'segmen-01/still/s13-v010-sarjana-fustat.png',
 's14': 'segmen-01/still/s14-v011-temujin-menyatukan-stepa.png',
 's15': 'segmen-01/still/s15-v025-arsenal-venzia-tanpa-kapal.png',
 's16': 'segmen-01/still/s16-v026-kontrak-venzia-dandolo.png',
 's18': 'segmen-02/still/s18-v031-dandolo-mengangkat-salib.png',
 's19': 'segmen-02/still/s19-v032-zara-jatuh.png',
 's21': 'segmen-02/still/s21-v040-armada-tiba.png',
 's22': 'segmen-02/still/s22-v041-alexios-jatuh.png',
 's25': 'segmen-02/still/s25-v047-john-dinobatkan.png',
 's27': 'segmen-02/still/s27-v050-john-dipanggil.png',
 's28': 'segmen-02/still/s28-v051-mirebeau.png',
 's29': 'segmen-03/still/s29-v052-arthur-hilang-rouen.png',
 's31': 'segmen-03/still/s31-v057-fibonacci-bugia.png',
 's33': 'segmen-03/still/s33-v063-pelabuhan-acre-1165.png',
 's34': 'segmen-03/still/s34-v067-ghiyath-wafat-herat.png',
 's36': 'segmen-03/still/s36-v069-champa-hilang.png',
 's37': 'segmen-04/still/s37-v073-kereit-hancur-stepa.png',
 's39': 'segmen-04/still/s39-v081-gaillard-jatuh-1204.png',
 's41': 'segmen-04/still/s41-v083-dandolo-di-depan-venesia.png',
 's72': 'segmen-06/still/s72-v138-adrianopel-1205.png',
 's73': 'segmen-06/still/s73-v143-baldwin-tarnovo.png',
 's85': 'segmen-07/still/s85-v150-laskaris-dinobatkan-nicaea.png',
 's86': 'segmen-07/still/s86-v153-nicaea-kota-tembok.png',
 's87': 'segmen-07/still/s87-v156-michael-rebut-arta.png',
 's90': 'segmen-07/still/s90-v166-kurultai-onon-1206.png',
 's91': 'segmen-07/still/s91-v174-damyak-indus-senja.png',
 's92': 'segmen-07/still/s92-v177-aibak-dinobatkan-lahore.png',
 's102': 'segmen-08/still/s102-v182-qutb-minar-delhi.png',
 's103': 'segmen-08/still/s103-v186-kaixi-pasukan-song.png',
 's105': 'segmen-08/still/s105-v189-jiading-upeti-song.png',
 's106': 'segmen-08/still/s106-v193-castelnau-rhone.png',
 's108': 'segmen-08/still/s108-v196-paus-ekskomunikasi-raymond.png',
 's109': 'segmen-08/still/s109-v199-mongol-invasi-xia.png',
 's117': 'segmen-09/still/s117-v202-bendungan-xia.png',
 's118': 'segmen-09/still/s118-v206-beziers-1209.png',
 's119': 'segmen-09/still/s119-v214-waterford-1210.png',
 's120': 'segmen-09/still/s120-v220-konstantinopel-1261.png',
 's122': 'segmen-09/still/s122-v227-legnica-mohi-1241.png',
 's123': 'segmen-09/still/s123-v228-baghdad-1258.png',
 'delacroix': 'peta/delacroix_flat.jpg',
}
# Prolog: 11 still V001-V012, grid 4x3 (320x240) + s05 lebar ganda
# (640x240, panorama Konstantinopel) di baris 1. Posisi s01/s02 diubah
# dari urutan kronologis: s01 (beat pertama sesudah tirai, G4) ke
# sudut bawah-kanan; s02 ke baris 2 (aturan B — di THE FALL s02 di
# baris 1 kolom 4; di sini baris 2 kolom 4).
PROLOG_PLACEMENTS = [
 ('s05', STILL['s05'], 0, 0, 640, 240),
 ('s11', STILL['s11'], 640, 0, 320, 240),
 ('s10', STILL['s10'], 960, 0, 320, 240),
 ('s03', STILL['s03'], 0, 240, 320, 240),
 ('s04', STILL['s04'], 320, 240, 320, 240),
 ('s06', STILL['s06'], 640, 240, 320, 240),
 ('s02', STILL['s02'], 960, 240, 320, 240),
 ('s12', STILL['s12'], 0, 480, 320, 240),
 ('s13', STILL['s13'], 320, 480, 320, 240),
 ('s14', STILL['s14'], 640, 480, 320, 240),
 ('s01', STILL['s01'], 960, 480, 320, 240),
]
# PRE FALL: 20 dari 31 kandidat, urut kronologis menurut tanggal cerita,
# ambil sistematis (indeks round(i*31/20)). Pertukaran G4: s07 #2 -> #16.
PRE_FALL_IDS = ['s33', 's37', 's09', 's25', 's08', 's15', 's16', 's18',
                's19', 's31', 's27', 's28', 's29', 's34', 's36', 's07',
                's21', 's22', 's39', 's41']
# POST FALL: 20 dari 28 kandidat, urut kronologis, ambil sistematis +
# s120 masuk menggantikan s121. Pertukaran G4: s72 #1 -> #20.
POST_FALL_IDS = ['s120', 's73', 's86', 's87', 's90', 's91', 's92', 's102',
                 's103', 's105', 's85', 's106', 's108', 's109', 's117',
                 's118', 's119', 's122', 's123', 's72']

ATURAN_PRE = ('Kandidat 31 still tanggal cerita 1198-1204.25 (kilas balik '
  'ikut tanggal kilas-baliknya, dijepit ke rentang episode: s33 1165 + '
  's42 1174 -> PRE FALL; s40/s41 PRE FALL, s43 DIKECUALIKAN — Opus C/D). '
  'Diambil 20 sistematis urut kronologis (indeks round(i*31/20)); '
  'terbuang: s42, s24, s26, s17, s30, s32, s20, s35, s38, s23, s40. '
  'Keluarga terwakili: A, B, C, D, E, F, G. G4: s07 (beat pertama sesudah '
  'tirai, V014) #2 -> #16 sudut bawah-kiri.')
ATURAN_POST = ('Kandidat 28 still tanggal cerita 1205.0-1210 (kilas maju '
  'dijepit ke fase terakhir: s89 1228, s122 1241, s123 1258, s120 1261, '
  's121 akhir abad 13 -> POST FALL; still what-if S10 DIKECUALIKAN). '
  'Diambil 20 sistematis urut kronologis + penyesuaian: s120 (1261, '
  'penaklukan kembali — penutup utas B, V155) MASUK menggantikan s121; '
  's89 tetap terbuang. Terbuang: s74, s101, s104, s107, s110, s89, s121. '
  'Keluarga terwakili: B, C, D, E, F (A/G tidak punya still POST FALL). '
  'G4: s72 (beat pertama sesudah tirai, V138) #1 -> #20.')


def episode_stills():
    """Semua still episode urut VO (glob segmen-*/still, tanpa 'gagal',
    tanpa what-if s133-s138) + Delacroix (V093) — untuk varian (c)
    Prolog. Mengembalikan 20 still (ambil sistematis) + daftar lengkap."""
    base = os.path.join(WS, 'produksi-1204')
    semua = []
    for p in glob.glob(os.path.join(base, 'segmen-*', 'still', 's*.png')):
        fn = os.path.basename(p)
        if 'gagal' in fn:
            continue
        m = re.match(r'^(s\d+)-v(\d+)-', fn)
        if not m:
            continue
        sid, vo = m.group(1), int(m.group(2))
        if sid in ('s133', 's134', 's135', 's136', 's137', 's138'):
            continue
        semua.append((vo, int(sid[1:]), sid, os.path.relpath(p, base)))
    semua.sort()
    semua.append((93, 0, 'delacroix', 'peta/delacroix_flat.jpg'))
    semua.sort(key=lambda x: (x[0], x[1]))
    n = len(semua)
    idx = [round(i * n / 20) for i in range(20)]
    idx = sorted(set(min(i, n - 1) for i in idx))
    while len(idx) < 20:  # jaga-jaga bila ada indeks kembar
        idx.append(idx[-1] + 1 if idx[-1] + 1 < n else idx[-1] - 1)
    pilih = [semua[i] for i in sorted(idx)[:20]]
    return pilih, semua


def main():
    os.makedirs(OUT, exist_ok=True)
    j_px, lebar = ukuran_judul_auto(['THE WORLD WHEN', 'CONSTANTINOPLE FELL'])
    print('judul Prolog auto-fit: %d px, baris terlebar %d px (batas 1088)' % (j_px, lebar))
    umum = dict(judul_masuk=(0.0, 0.7, 22), quote_masuk=(1.0, 0.5))
    prolog = dict(nama='PROLOG', versi='v1', durasi_s=3.0, terbang=False,
        judul_baris=['THE WORLD WHEN', 'CONSTANTINOPLE FELL'],
        judul_px=j_px, tahun='12 APRIL 1204',
        latin=['Beati qui non viderunt et crediderunt'],
        terjemahan=['"Blessed are those who have not seen,',
                    'and yet have believed."'],
        atribusi='— John 20:29',
        placements=PROLOG_PLACEMENTS,
        latar_catatan=('kolase gelap sepia 35% (TETAP — Skipper 22:48): 11 still '
          'prolog V001-V012 (s01-s13), grid 4x3 ubin 320x240 + s05 lebar '
          'ganda 640x240 (panorama Konstantinopel). Tanpa pengulangan. '
          's01/s02/s03/s13 boleh juga di tirai THE FALL (Opus B — kilas '
          'maju prolog), posisi grid berbeda di kedua tirai.'),
        aturan=('11 still prolog V001-V012 (V008/V012/V013 hanya peta, '
          'tanpa still). Grid 4x3 + 1 ubin lebar ganda (s05) — bukan 5x4 '
          'karena hanya 11 still (Opus H2 default (a), tanpa pengulangan).'),
        file_statis='tirai-prolog-v1-statis.png',
        file_mp4='tirai-prolog-v1-3dtk.mp4',
        file_json='tirai-prolog-v1.json')
    prolog.update(umum)
    render_curtain(prolog)
    # Varian 4,0 dtk (Opus H4 — 3,0 dtk terlalu pendek untuk judul 2 baris
    # + blok quote 4 baris; Skipper pilih).
    prolog4 = dict(prolog, durasi_s=4.0,
        file_statis='tirai-prolog-v1-4dtk-statis.png',
        file_mp4='tirai-prolog-v1-4dtk.mp4',
        file_json='tirai-prolog-v1-4dtk.json')
    render_curtain(prolog4)
    # Varian (c) Opus H2: kolase dari still seluruh episode.
    pilih, semua = episode_stills()
    print('varian (c): %d still episode, 20 terpilih: %s'
          % (len(semua), [s for (_v, _n, s, _r) in pilih]))
    prolog_c = dict(prolog, durasi_s=3.0,
        placements=grid_5x4([(s, r) for (_v, _n, s, r) in pilih]),
        latar_catatan=('VARIAN (c) Opus H2: kolase dari still SELURUH episode '
          '(20 dari %d still, ambil sistematis urut VO, tanpa what-if; '
          'Delacroix V093 ikut) — wajar untuk kartu judul episode, '
          'tetapi mengubah definisi latar (bukan lagi hanya still prolog).'
          % len(semua)),
        aturan=('Varian (c): 20 dari %d still episode, ambil sistematis '
          'urut VO (indeks round(i*N/20)); what-if S10 dikecualikan.'
          % len(semua)),
        file_statis='tirai-prolog-v1-varian-kolase-episode-statis.png',
        file_mp4='tirai-prolog-v1-varian-kolase-episode-3dtk.mp4',
        file_json='tirai-prolog-v1-varian-kolase-episode.json')
    render_curtain(prolog_c)
    # PRE FALL
    pre = dict(nama='PRE FALL', versi='v1', durasi_s=4.0, terbang=True,
        judul_baris=['PRE FALL'], judul_px=108, tahun='1198–1204',
        latin=['Quis custodiet ipsos custodes?'],
        terjemahan=['"Who will guard the guards themselves?"'],
        atribusi='— Juvenal, Satires VI',
        placements=grid_5x4([(s, STILL[s]) for s in PRE_FALL_IDS]),
        latar_catatan=('kolase gelap sepia 35% (TETAP): 20 still PRE FALL, '
          'ubin 5x4 (256x180).'),
        aturan=ATURAN_PRE,
        file_statis='tirai-pre-fall-v1-statis.png',
        file_mp4='tirai-pre-fall-v1-4dtk.mp4',
        file_json='tirai-pre-fall-v1.json')
    pre.update(umum)
    render_curtain(pre)
    # POST FALL
    post = dict(nama='POST FALL', versi='v1', durasi_s=4.0, terbang=True,
        judul_baris=['POST FALL'], judul_px=108, tahun='1205–1210',
        latin=['Omnia mutantur, nihil interit'],
        terjemahan=['"Everything changes, nothing perishes."'],
        atribusi='— Ovid, Metamorphoses XV',
        placements=grid_5x4([(s, STILL[s]) for s in POST_FALL_IDS]),
        latar_catatan=('kolase gelap sepia 35% (TETAP): 20 still POST FALL, '
          'ubin 5x4 (256x180).'),
        aturan=ATURAN_POST,
        file_statis='tirai-post-fall-v1-statis.png',
        file_mp4='tirai-post-fall-v1-4dtk.mp4',
        file_json='tirai-post-fall-v1.json')
    post.update(umum)
    render_curtain(post)
    print('SELESAI — 5 tirai dirender (Prolog 3,0 dtk + varian 4,0 dtk + '
          'varian kolase episode; PRE FALL 4,0 dtk; POST FALL 4,0 dtk)')


if __name__ == '__main__':
    main()
