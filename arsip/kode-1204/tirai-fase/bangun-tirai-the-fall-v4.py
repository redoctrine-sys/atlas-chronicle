#!/usr/bin/env python3
"""Mockup tirai fase THE FALL v4 — Atlas Chronicle (pilot 1204).

Revisi TOTAL dari v1-v3 (vonis Skipper 22:56 "Jelek" atas v3; usulan
Skipper 22:58 + pilihan quote 23:08):
  Format KARTU JUDUL — latar hitam gelap (kolase v3 TETAP, sepia 35%,
  JANGAN diubah warnanya), figur Dandolo DIHAPUS (tidak ada foreground,
  tidak ada cutout, tidak ada border), judul "THE FALL" BESAR (90 px) +
  "1204" (32 px) font saja warna kontras TANPA kotak, di tengah frame
  (sedikit di atas tengah), quote Latin kecil 2 baris di bawah tahun.
  Quote THE FALL (pilihan 23:08, kriteria Skipper: tidak terlalu sedikit
  di layar): "Non nobis, Domine, non nobis, / sed nomini tuo da gloriam"
  (Mazmur 115:1; V082 — penjarahan atas nama Tuhan; 57 karakter, 2 baris).
  Quote keempat fase tercatat di inventaris-quote-fase.md § Pilihan dan
  di format/v6.5.json blok tirai_fase.quote_per_fase — tirai Prolog /
  PRE FALL / POST FALL BELUM dibangun (menunggu v4 ini disetujui Skipper).

Gerak v4: judul + tahun masuk HALUS (fade + naik 18 px, BUKAN slap);
quote memudar masuk sesudah judul (1,0 dtk); tahan Ken Burns 1,00->1,03;
keluar mengecil + memudar 700 ms, judul terbang ke kepala rel (seperti v3).
Audio v4: musik + 1 bunyi LEMBUT (whoosh) saat judul masuk — TANPA slap
kertas (tidak ada lagi tempelan); TANPA VO, TANPA subtitle.
Durasi 4,0 dtk, 1280x720, 30 fps. Skrip MANDIRI: tidak menyentuh
anim_3menit.py, naskah, VO, still, file v1-v3, atau git.
Frame render ke /tmp lalu DIHAPUS sesudah mux (pelajaran v1/v2).
"""
import json, math, os, shutil, subprocess, sys, tempfile

os.environ.setdefault('MC_WORK', '../external/map-collage')
sys.path.insert(0, '../external/map-collage')
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageOps, ImageFilter
from collage import font as cfont

WS = '../../..'
OUT = os.path.join(WS, 'produksi-1204/tirai-fase')
W, H, FPS, DUR = 1280, 720, 30, 4.0
NFR = int(FPS * DUR)  # 120

FONT_ALEGREYA_B = os.path.join(WS, 'produksi-1204/peta/fonts/AlegreyaSans-Bold.ttf')
MUSIK = os.path.join(WS, 'produksi-1204/peta/mix_v4_16lufs.wav')
WHOOSH = os.path.join(WS, 'map-collage/sfx/whoosh.wav')

# ---------------------------------------------------------------- data still
# Lapis belakang: PERSIS v3 (dan v2) — semua still THE FALL [1204.25, 1205.0),
# ubin 5x4, sepia palet perkamen, kecerahan 35%. TIDAK diubah (koreksi
# Skipper 22:48: warna latar sudah benar; usulan v4 22:58: latar hitam
# gelap yang ini = kolase ini, tetap).
BELAKANG = [
    ('s44', 'segmen-04/still/s44-v091-serangan-sembilan-april-gagal.png', '9 Apr 1204', 'A'),
    ('s45', 'segmen-04/still/s45-v092-pendeta-berkhotbah.png', '10-11 Apr 1204', 'A'),
    ('s01', 'segmen-01/still/s01-v001-kapal-di-tembok.png', '12 Apr 1204', 'A'),
    ('s02', 'segmen-01/still/s02-v002-dandolo-dari-belakang.png', '12 Apr 1204', 'A'),
    ('s03', 'segmen-01/still/s03-v003-pasukan-salib-menyerbu-kota.png', '12 Apr 1204', 'A'),
    ('delacroix', 'peta/delacroix_flat.jpg', '12 Apr 1204', 'A'),
    ('s46', 'segmen-04/still/s46-v094-tujuh-puluh-di-dalam-blachernae.png', '12 Apr 1204', 'A'),
    ('s47', 'segmen-04/still/s47-v095-jalan-saat-penjarahan.png', '13 Apr 1204', 'A'),
    ('s48', 'segmen-04/still/s48-v097-aftermath-konstantinopel.png', '13-14 Apr 1204', 'A'),
    ('s54', 'segmen-05/still/s54-v101-trebizond-berdiri.png', 'Apr 1204', 'B'),
    ('s53', 'segmen-05/still/s53-v099-baldwin-dipilih.png', '9 Mei 1204', 'B'),
    ('s55', 'segmen-05/still/s55-v107-rouen-menyerah.png', 'Jun 1204', 'C'),
    ('s56', 'segmen-05/still/s56-v111-chakirmaut.png', '1204', 'E'),
    ('s57', 'segmen-05/still/s57-v115-andkhud.png', '1204', 'D'),
    ('s58', 'segmen-05/still/s58-v120-nadia-delapan-belas.png', '1204', 'D'),
    ('s69', 'segmen-06/still/s69-v124-bakhtiyar-nadia.png', '±1204', 'D'),
    ('s13', 'segmen-01/still/s13-v010-sarjana-fustat.png', 'Des 1204', 'G'),
    ('s30', 'segmen-03/still/s30-v053-maimonides-fustat.png', 'Des 1204', 'G'),
    ('s70', 'segmen-06/still/s70-v133-maimonides-tiberias.png', 'Des 1204', 'G'),
    ('s71', 'segmen-06/still/s71-v137a-latin-ke-utara.png', 'akhir 1204', 'B'),
]
# v4: TIDAK ADA lapis depan — figur Dandolo DIHAPUS (Skipper 22:58).
JUDUL = dict(judul='THE FALL', tahun='1204',
             cx=640, cy=250,        # pusat blok judul (tengah, sedikit di atas tengah)
             masuk_s=0.0, masuk_dur=0.7, naik_px=18)
QUOTE = dict(baris=['Non nobis, Domine, non nobis,',
                    'sed nomini tuo da gloriam'],
             cx=640, cy=395,        # pusat blok quote (di bawah tahun)
             masuk_s=1.0, masuk_dur=0.5)
LABEL_KOLEKTIF = 'AI generated images · Delacroix, 1840'
BACK_BRIGHTNESS = 0.35   # TETAP v2/v3 (Skipper 22:48)
TILE = (256, 180)
DARK = (24, 19, 13)
KREM = (252, 242, 222, 255)        # judul + tahun
KREM_REDUP = (228, 218, 198, 255)  # quote (sedikit redup dari judul)
KELUAR_S0, KELUAR_S1 = 3.2, 3.9


def path(rel):
    return os.path.join(WS, 'produksi-1204', rel)


def sepia_tile(im, size, brightness=BACK_BRIGHTNESS):
    im = ImageOps.fit(im, size, Image.LANCZOS)
    g = im.convert('L')
    sep = ImageOps.colorize(g, black=(24, 16, 8), white=(235, 220, 185))
    sep = ImageEnhance.Brightness(sep).enhance(brightness)
    return sep.convert('RGB')


def build_belakang():
    back = Image.new('RGB', (W, H), (0, 0, 0))
    for i, (sid, rel, tgl, kel) in enumerate(BELAKANG):
        im = Image.open(path(rel)).convert('RGB')
        tile = sepia_tile(im, TILE)
        x, y = (i % 5) * TILE[0], (i // 5) * TILE[1]
        back.paste(tile, (x, y))
    return back


def _teks_berbayang(w, h, baris):
    """Layer transparan berisi baris-baris teks (font, y, fill) + bayangan
    halus gelap (blur 2 px, geser 2,2) untuk keterbacaan di atas kolase.
    baris = [(teks, font, y, fill), ...]; teks rata tengah (anchor 'ma')."""
    lay = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    sh = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh)
    for (teks, font, y, fill) in baris:
        ds.text((w / 2, y), teks, font=font, fill=(24, 19, 13, 255), anchor='ma')
    sh = sh.filter(ImageFilter.GaussianBlur(2))
    lay.alpha_composite(sh, (2, 2))
    d = ImageDraw.Draw(lay)
    for (teks, font, y, fill) in baris:
        d.text((w / 2, y), teks, font=font, fill=fill, anchor='ma')
    return lay


def build_teks():
    """v4: blok judul (THE FALL 90 px + 1204 32 px) + blok quote (2 baris
    20 px). Ukuran terukur: THE FALL 90 px = 338 px; quote baris 1 = 241 px."""
    f_judul = ImageFont.truetype(FONT_ALEGREYA_B, 90)
    f_tahun = ImageFont.truetype(FONT_ALEGREYA_B, 32)
    f_quote = ImageFont.truetype(FONT_ALEGREYA_B, 20)
    judul = _teks_berbayang(700, 170, [
        (JUDUL['judul'], f_judul, 0, KREM),
        (JUDUL['tahun'], f_tahun, 112, KREM),
    ])
    quote = _teks_berbayang(600, 56, [
        (QUOTE['baris'][0], f_quote, 0, KREM_REDUP),
        (QUOTE['baris'][1], f_quote, 28, KREM_REDUP),
    ])
    return judul, quote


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


def render_frame(t, back, judul, quote):
    frame = Image.new('RGBA', (W, H), DARK + (255,))
    # --- mosaik latar: masuk 0-0,3 dtk; Ken Burns 1,00->1,03 (1,0-3,2);
    #     keluar mengecil 0,90 + memudar (3,2-3,9) ---
    mos = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    a_back = clamp(t / 0.3)
    if a_back > 0:
        b = back.convert('RGBA')
        if a_back < 1:
            b.putalpha(int(a_back * 255))
        mos.alpha_composite(b, (0, 0))
    if t < 1.0:
        scale_m, alpha_m = 1.0, 1.0
    elif t < 3.2:
        scale_m = 1.0 + 0.03 * ((t - 1.0) / 2.2)
        alpha_m = 1.0
    elif t < 3.9:
        k = (t - 3.2) / 0.7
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
    # --- transform keluar bersama (judul + quote): mengecil + terbang ke
    #     kepala rel (1200,30), memudar, 3,2-3,9 dtk ---
    if t < KELUAR_S0:
        k_out = 0.0
    elif t < KELUAR_S1:
        k_out = (t - KELUAR_S0) / 0.7
    else:
        k_out = 1.0
    cx_out = lerp(JUDUL['cx'], 1200, k_out)
    cy_out = lerp(JUDUL['cy'], 30, k_out)
    scale_out = lerp(1.0, 0.22, k_out)
    alpha_out = 1.0 - k_out
    # --- judul: masuk HALUS 0,0-0,7 dtk (fade + naik 18 px, BUKAN slap) ---
    if t < JUDUL['masuk_s']:
        a_j, dy_j, s_j = 0.0, JUDUL['naik_px'], 1.03
    elif t < JUDUL['masuk_s'] + JUDUL['masuk_dur']:
        k = ease_out((t - JUDUL['masuk_s']) / JUDUL['masuk_dur'])
        a_j, dy_j, s_j = k, lerp(JUDUL['naik_px'], 0, k), lerp(1.03, 1.0, k)
    else:
        a_j, dy_j, s_j = 1.0, 0.0, 1.0
    paste_layer(frame, judul, cx_out, cy_out,
                scale=s_j * scale_out, alpha=a_j * alpha_out, dy=dy_j * (1 - k_out))
    # --- quote: memudar masuk 1,0-1,5 dtk, sesudah judul ---
    if t < QUOTE['masuk_s']:
        a_q = 0.0
    elif t < QUOTE['masuk_s'] + QUOTE['masuk_dur']:
        a_q = (t - QUOTE['masuk_s']) / QUOTE['masuk_dur']
    else:
        a_q = 1.0
    q_cx = lerp(QUOTE['cx'], 1200, k_out)
    q_cy = lerp(QUOTE['cy'], 30, k_out)
    paste_layer(frame, quote, q_cx, q_cy,
                scale=scale_out, alpha=a_q * alpha_out)
    # --- label kolektif (masuk 1,0 dtk bersama quote, keluar bersama mosaik) ---
    if t >= QUOTE['masuk_s']:
        if t < 3.2:
            a_l = clamp((t - QUOTE['masuk_s']) / 0.3)
        elif t < 3.9:
            a_l = 1.0 - (t - 3.2) / 0.7
        else:
            a_l = 0.0
        if a_l > 0:
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(lay)
            f = cfont('sans', 22)
            tw = d.textlength(LABEL_KOLEKTIF, font=f)
            d.text((W - 24 - tw, H - 24 - 22), LABEL_KOLEKTIF, font=f,
                   fill=(52, 40, 28), stroke_width=1, stroke_fill=(252, 246, 232))
            a = lay.getchannel('A').point(lambda v: int(v * a_l))
            lay.putalpha(a)
            frame.alpha_composite(lay)
    return frame.convert('RGB')


def main():
    os.makedirs(OUT, exist_ok=True)
    for (sid, rel, *_) in BELAKANG:
        if not os.path.exists(path(rel)):
            raise SystemExit('BERKAS HILANG (belakang %s): %s' % (sid, path(rel)))
    back = build_belakang()
    judul, quote = build_teks()
    statis = render_frame(2.0, back, judul, quote)
    statis.save(os.path.join(OUT, 'tirai-the-fall-v4-statis.png'))
    print('PNG statis OK')
    tmp = tempfile.mkdtemp(prefix='tirai-the-fall-v4-')
    try:
        for i in range(NFR):
            t = i / FPS
            render_frame(t, back, judul, quote).save(os.path.join(tmp, 'f%03d.png' % i))
        print('120 frame OK ->', tmp)
        audio = os.path.join(tmp, 'audio.wav')
        filt = ('[0:a]atrim=0:4,asetpts=PTS-STARTPTS,volume=0.8[mus];'
                '[1:a]atrim=0:4,asetpts=PTS-STARTPTS,volume=0.25,adelay=0|0[who];'
                '[mus][who]amix=inputs=2:duration=first:normalize=0[aout]')
        cmd = ['ffmpeg', '-y', '-v', 'error', '-i', MUSIK, '-i', WHOOSH,
               '-filter_complex', filt, '-map', '[aout]', '-t', '4', audio]
        subprocess.run(cmd, check=True)
        print('audio OK (musik 0.8 + whoosh 0.25 di 0,0 dtk)')
        mp4 = os.path.join(OUT, 'tirai-the-fall-v4-4dtk.mp4')
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS),
                        '-i', os.path.join(tmp, 'f%03d.png'), '-i', audio,
                        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18',
                        '-c:a', 'aac', '-b:a', '160k', '-t', '4', mp4], check=True)
        print('MP4 OK ->', mp4)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        print('tmp dibersihkan')
    man = {
        'tirai': 'THE FALL', 'versi': 'v4', 'durasi_s': DUR, 'fps': FPS, 'ukuran': [W, H],
        'perubahan_dari_v3': 'Revisi TOTAL (vonis Skipper 22:56 "Jelek" atas v3; usulan Skipper 22:58 + pilihan quote 23:08): format KARTU JUDUL. Figur Dandolo DIHAPUS (tidak ada foreground/cutout/border); latar kolase TETAP v3 (sepia 35%); judul BESAR + tahun font saja di tengah frame; quote Latin kecil 2 baris di bawah tahun.',
        'latar': 'kolase v3 TETAP (20 still THE FALL, sepia 35%, ubin 5x4) — JANGAN diubah (Skipper 22:48)',
        'foreground': None,
        'belakang_jumlah': len(BELAKANG), 'belakang_brightness': BACK_BRIGHTNESS,
        'belakang': [{'id': s, 'file': r, 'tanggal_cerita': t, 'keluarga': k}
                     for (s, r, t, k) in BELAKANG],
        'judul': {'bentuk': 'kartu judul, font saja tanpa kotak',
                  'font': 'Alegreya Sans Bold',
                  'baris1': 'THE FALL 90 px krem (252,242,222) + bayangan halus gelap blur 2 px geser (2,2)',
                  'baris2': '1204 32 px krem + bayangan sama',
                  'posisi': 'tengah frame, pusat blok judul (640,250); blok quote pusat (640,395)',
                  'masuk': 'fade + naik 18 px ease-out, 0,0-0,7 dtk (BUKAN slap)',
                  'keluar': 'mengecil + terbang ke kepala rel (1200,30) 700 ms'},
        'quote': {'teks': QUOTE['baris'], 'sumber': 'Mazmur 115:1 (Vulgata)',
                  'alasan': 'V082 — penjarahan atas nama Tuhan; 57 karakter, 2 baris seimbang',
                  'font': 'Alegreya Sans Bold 20 px krem redup (228,218,198) + bayangan sama',
                  'masuk_s': QUOTE['masuk_s'], 'masuk_dur': QUOTE['masuk_dur']},
        'quote_per_fase': {
            'PROLOG': {'teks': 'Beati qui non viderunt et crediderunt', 'karakter': 37,
                       'sumber': 'Yohanes 20:29 (Vulgata)', 'nyambung': 'V002 Dandolo buta'},
            'PRE FALL': {'teks': 'Quis custodiet ipsos custodes?', 'karakter': 30,
                         'sumber': 'Juvenal, Satire VI', 'nyambung': 'V032 Zara'},
            'THE FALL': {'teks': 'Non nobis, Domine, non nobis, sed nomini tuo da gloriam',
                         'karakter': 57, 'sumber': 'Mazmur 115:1 (Vulgata)',
                         'nyambung': 'V082 penjarahan atas nama Tuhan'},
            'POST FALL': {'teks': 'Omnia mutantur, nihil interit', 'karakter': 28,
                          'sumber': 'Ovidius, Metamorfosis XV.165',
                          'nyambung': 'V012 "a map remade"'},
        },
        'label_kolektif': LABEL_KOLEKTIF,
        'musik': 'peta/mix_v4_16lufs.wav (4 dtk pertama, volume 0.8)',
        'sfx': 'whoosh.wav volume 0.25 di 0,0 dtk (bunyi lembut saat judul masuk); TANPA slap',
        'asumsi_penempatan': 'di awal segmen 4, sebelum V082',
        'tirai_lain_belum_dibangun': 'Prolog / PRE FALL / POST FALL menunggu v4 ini disetujui Skipper',
    }
    with open(os.path.join(OUT, 'tirai-the-fall-v4.json'), 'w') as f:
        json.dump(man, f, indent=2, ensure_ascii=False)
    print('manifest OK')


if __name__ == '__main__':
    main()
