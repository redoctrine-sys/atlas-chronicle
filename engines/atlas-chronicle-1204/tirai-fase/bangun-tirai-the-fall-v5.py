#!/usr/bin/env python3
"""Mockup tirai fase THE FALL v5 — Atlas Chronicle (pilot 1204).

Koreksi Skipper 23:18 atas v4 (v4 BELUM disetujui) + koreksi tambahan
23:19 + 23:21 — tiga + dua + satu perubahan, sisanya TETAP v4:
  1. Quote ITALIC — Alegreya Italic (alegreya_i.ttf, font label dinamis
     pilot), 24 px (v4: Alegreya Sans Bold 20 px). Ukuran/posisi/warna
     lain quote tetap (krem sedikit redup (228,218,198), 2 baris).
  2. Label AI SAMAR — label kolektif pojok kanan bawah opasitas ±50%
     (v4: 100%), ukuran + posisi tetap (sans 22).
  3. Hapus "Delacroix, 1840" — teks label menjadi "AI generated images"
     SAJA (v4: "AI generated images · Delacroix, 1840").
  4. Font +20% SEMUA teks — judul "THE FALL" 90 -> 108 px, "1204"
     32 -> 38 px, quote 20 -> 24 px (tetap italic). Naik masuk judul
     18 -> 22 px (proporsional).
  5. Blok teks DI-CENTER vertikal — pusat blok (judul+tahun+quote)
     di (640,360) tengah frame (v4: pusat blok judul (640,250), quote
     (640,395) — blok miring ke atas).
  6. Blok quote TIGA unsur (Skipper 23:21) — (1) Latin tetap italic
     2 baris 24 px, (2) TERJEMAHAN Inggris di bawahnya, (3) ATRIBUTSI
     "Psalm 115:1". Desain blok (tanda baca, ukuran, warna, italic)
     diserahkan ke pembangun — lihat laporan v5 §2.

TETAP seperti v4: latar kolase gelap (20 still THE FALL, sepia 35%,
JANGAN diubah — Skipper 22:48); judul font saja tanpa kotak; gerak
(fade + naik halus, quote masuk 1,0-1,5 dtk, keluar mengecil +
memudar 700 ms, teks terbang ke kepala rel); audio musik + whoosh
lembut, tanpa VO/subtitle; durasi 4,0 dtk, 1280x720, 30 fps.
Skrip MANDIRI: tidak menyentuh anim_3menit.py, naskah, VO, still,
file v1-v4, atau git. Frame render ke /tmp lalu DIHAPUS sesudah mux.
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
FONT_ALEGREYA_I = os.path.join(WS, 'map-collage/fonts/alegreya_i.ttf')  # v5: quote italic
FONT_ALEGREYA_SANS_R = os.path.join(WS, 'produksi-1204/peta/fonts/AlegreyaSans-Regular.ttf')  # v5: terjemahan + atribusi
MUSIK = os.path.join(WS, 'produksi-1204/peta/mix_v4_16lufs.wav')
WHOOSH = os.path.join(WS, 'map-collage/sfx/whoosh.wav')

# ---------------------------------------------------------------- data still
# Lapis belakang: PERSIS v3/v4 — semua still THE FALL [1204.25, 1205.0),
# ubin 5x4, sepia palet perkamen, kecerahan 35%. TIDAK diubah (koreksi
# Skipper 22:48: warna latar sudah benar).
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
# v5: TIDAK ADA lapis depan (format kartu judul v4, figur Dandolo DIHAPUS).
JUDUL = dict(judul='THE FALL', tahun='1204',
             masuk_s=0.0, masuk_dur=0.7, naik_px=22)  # v5: naik 18 -> 22 px (+20%)
QUOTE = dict(baris=['Non nobis, Domine, non nobis,',
                    'sed nomini tuo da gloriam'],
             terjemahan=['"Not to us, O Lord, not to us,',
                         'but to Your name give glory."'],
             atribusi='— Psalm 115:1',
             masuk_s=1.0, masuk_dur=0.5)
LABEL_KOLEKTIF = 'AI generated images'  # v5: tanpa " · Delacroix, 1840" (Skipper 23:18)
LABEL_OPASITAS = 0.5                     # v5: label samar ±50% (Skipper 23:18)
BLOK_CY = 360                            # v5: pusat blok teks di tengah frame (v4: 250/395)
BACK_BRIGHTNESS = 0.35   # TETAP v2/v3/v4 (Skipper 22:48)
TILE = (256, 180)
DARK = (24, 19, 13)
KREM = (252, 242, 222, 255)        # judul + tahun
KREM_REDUP = (228, 218, 198, 255)  # quote Latin (sedikit redup dari judul)
KREM_TERJ = (208, 198, 178, 255)   # terjemahan (sedikit lebih redup dari Latin)
KREM_ATR = (190, 180, 160, 255)    # atribusi (paling redup, tetap terbaca)
KELUAR_S0, KELUAR_S1 = 3.2, 3.9
GAP_JUDUL_TAHUN = 16   # antar baris judul -> tahun
GAP_BLOK_QUOTE = 32    # blok judul -> blok quote (sama seperti v4)
GAP_QUOTE_BARIS = 10   # baris quote 1 -> 2 (dan baris terjemahan 1 -> 2)
GAP_LATIN_TERJ = 18    # Latin -> terjemahan
GAP_TERJ_ATR = 12      # terjemahan -> atribusi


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


def _ink_box(teks, font):
    """Kotak tinta (x0, y0, x1, y1) satu baris teks digambar di y=0 anchor 'ma'."""
    tmp = Image.new('RGBA', (1400, 300), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    d.text((700, 0), teks, font=font, fill=(255, 255, 255, 255), anchor='ma')
    return tmp.getbbox()


def _teks_berbayang(w, h, baris):
    """Layer transparan berisi baris-baris teks (teks, font, y, fill) + bayangan
    halus gelap (blur 2 px, geser 2,2) untuk keterbacaan di atas kolase.
    y = posisi ATAS TINTA baris itu (bukan ascender) — pemanggil sudah
    mengoreksi offset y0 kotak tinta; teks rata tengah (anchor 'ma')."""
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


def build_teks():
    """v5: judul 108 px + tahun 38 px (Alegreya Sans Bold); quote ITALIC
    24 px (Alegreya Italic = font label dinamis pilot) + TERJEMAHAN
    Inggris 20 px (Alegreya Sans Regular, tanda kutip) + ATRIBUTSI 16 px
    ("— Psalm 115:1") — blok quote 5 baris (koreksi Skipper 23:21;
    desain blok diserahkan ke pembangun, lihat laporan v5 §2). Blok
    (judul+tahun+quote) dipusatkan vertikal di BLOK_CY=360.
    Mengembalikan (judul_layer, quote_layer, cy_judul, cy_quote, ukuran_terukur)."""
    f_judul = ImageFont.truetype(FONT_ALEGREYA_B, 108)
    f_tahun = ImageFont.truetype(FONT_ALEGREYA_B, 38)
    f_quote = ImageFont.truetype(FONT_ALEGREYA_I, 24)
    f_terj = ImageFont.truetype(FONT_ALEGREYA_SANS_R, 20)
    f_atr = ImageFont.truetype(FONT_ALEGREYA_SANS_R, 16)
    b_j = _ink_box(JUDUL['judul'], f_judul)
    b_t = _ink_box(JUDUL['tahun'], f_tahun)
    b_q1 = _ink_box(QUOTE['baris'][0], f_quote)
    b_q2 = _ink_box(QUOTE['baris'][1], f_quote)
    b_e1 = _ink_box(QUOTE['terjemahan'][0], f_terj)
    b_e2 = _ink_box(QUOTE['terjemahan'][1], f_terj)
    b_a = _ink_box(QUOTE['atribusi'], f_atr)
    h_j, h_t = b_j[3] - b_j[1], b_t[3] - b_t[1]
    h_q1, h_q2 = b_q1[3] - b_q1[1], b_q2[3] - b_q2[1]
    h_e1, h_e2 = b_e1[3] - b_e1[1], b_e2[3] - b_e2[1]
    h_a = b_a[3] - b_a[1]
    w_j = b_j[2] - b_j[0]
    w_q1, w_q2 = b_q1[2] - b_q1[0], b_q2[2] - b_q2[0]
    w_e1, w_e2, w_a = b_e1[2] - b_e1[0], b_e2[2] - b_e2[0], b_a[2] - b_a[0]
    judul_ink_h = h_j + GAP_JUDUL_TAHUN + h_t
    quote_ink_h = (h_q1 + GAP_QUOTE_BARIS + h_q2 + GAP_LATIN_TERJ
                   + h_e1 + GAP_QUOTE_BARIS + h_e2 + GAP_TERJ_ATR + h_a)
    total_ink_h = judul_ink_h + GAP_BLOK_QUOTE + quote_ink_h
    top_ink = BLOK_CY - total_ink_h / 2
    PAD = 10  # padding keliling layer untuk bayangan (blur 2 px, geser 2,2)
    judul = _teks_berbayang(800, judul_ink_h + 2 * PAD, [
        (JUDUL['judul'], f_judul, PAD, KREM, b_j[1]),
        (JUDUL['tahun'], f_tahun, PAD + h_j + GAP_JUDUL_TAHUN, KREM, b_t[1]),
    ])
    y_q2 = h_q1 + GAP_QUOTE_BARIS
    y_e1 = y_q2 + h_q2 + GAP_LATIN_TERJ
    y_e2 = y_e1 + h_e1 + GAP_QUOTE_BARIS
    y_a = y_e2 + h_e2 + GAP_TERJ_ATR
    quote = _teks_berbayang(700, quote_ink_h + 2 * PAD, [
        (QUOTE['baris'][0], f_quote, PAD, KREM_REDUP, b_q1[1]),
        (QUOTE['baris'][1], f_quote, PAD + y_q2, KREM_REDUP, b_q2[1]),
        (QUOTE['terjemahan'][0], f_terj, PAD + y_e1, KREM_TERJ, b_e1[1]),
        (QUOTE['terjemahan'][1], f_terj, PAD + y_e2, KREM_TERJ, b_e2[1]),
        (QUOTE['atribusi'], f_atr, PAD + y_a, KREM_ATR, b_a[1]),
    ])
    cy_j = top_ink + judul_ink_h / 2
    cy_q = top_ink + judul_ink_h + GAP_BLOK_QUOTE + quote_ink_h / 2
    ukuran = dict(judul_lebar_px=w_j, judul_tinta_h_px=h_j,
                  tahun_tinta_h_px=h_t, quote_baris1_px=w_q1, quote_baris2_px=w_q2,
                  terjemahan_baris1_px=w_e1, terjemahan_baris2_px=w_e2,
                  atribusi_px=w_a,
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


def render_frame(t, back, judul, quote, cy_j, cy_q):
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
    cx_out = lerp(640, 1200, k_out)
    cy_out_j = lerp(cy_j, 30, k_out)
    cy_out_q = lerp(cy_q, 30, k_out)
    scale_out = lerp(1.0, 0.22, k_out)
    alpha_out = 1.0 - k_out
    # --- judul: masuk HALUS 0,0-0,7 dtk (fade + naik 22 px, BUKAN slap) ---
    if t < JUDUL['masuk_s']:
        a_j, dy_j, s_j = 0.0, JUDUL['naik_px'], 1.03
    elif t < JUDUL['masuk_s'] + JUDUL['masuk_dur']:
        k = ease_out((t - JUDUL['masuk_s']) / JUDUL['masuk_dur'])
        a_j, dy_j, s_j = k, lerp(JUDUL['naik_px'], 0, k), lerp(1.03, 1.0, k)
    else:
        a_j, dy_j, s_j = 1.0, 0.0, 1.0
    paste_layer(frame, judul, cx_out, cy_out_j,
                scale=s_j * scale_out, alpha=a_j * alpha_out, dy=dy_j * (1 - k_out))
    # --- quote: memudar masuk 1,0-1,5 dtk, sesudah judul ---
    if t < QUOTE['masuk_s']:
        a_q = 0.0
    elif t < QUOTE['masuk_s'] + QUOTE['masuk_dur']:
        a_q = (t - QUOTE['masuk_s']) / QUOTE['masuk_dur']
    else:
        a_q = 1.0
    paste_layer(frame, quote, cx_out, cy_out_q,
                scale=scale_out, alpha=a_q * alpha_out)
    # --- label kolektif SAMAR (masuk 1,0 dtk bersama quote, keluar bersama
    #     mosaik); v5: opasitas maks 50% + teks "AI generated images" saja ---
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
            a = lay.getchannel('A').point(lambda v: int(v * a_l * LABEL_OPASITAS))
            lay.putalpha(a)
            frame.alpha_composite(lay)
    return frame.convert('RGB')


def main():
    os.makedirs(OUT, exist_ok=True)
    for (sid, rel, *_) in BELAKANG:
        if not os.path.exists(path(rel)):
            raise SystemExit('BERKAS HILANG (belakang %s): %s' % (sid, path(rel)))
    back = build_belakang()
    judul, quote, cy_j, cy_q, ukuran = build_teks()
    print('ukuran terukur v5:', json.dumps(ukuran, ensure_ascii=False))
    statis = render_frame(2.0, back, judul, quote, cy_j, cy_q)
    statis.save(os.path.join(OUT, 'tirai-the-fall-v5-statis.png'))
    print('PNG statis OK')
    tmp = tempfile.mkdtemp(prefix='tirai-the-fall-v5-')
    try:
        for i in range(NFR):
            t = i / FPS
            render_frame(t, back, judul, quote, cy_j, cy_q).save(os.path.join(tmp, 'f%03d.png' % i))
        print('120 frame OK ->', tmp)
        audio = os.path.join(tmp, 'audio.wav')
        filt = ('[0:a]atrim=0:4,asetpts=PTS-STARTPTS,volume=0.8[mus];'
                '[1:a]atrim=0:4,asetpts=PTS-STARTPTS,volume=0.25,adelay=0|0[who];'
                '[mus][who]amix=inputs=2:duration=first:normalize=0[aout]')
        cmd = ['ffmpeg', '-y', '-v', 'error', '-i', MUSIK, '-i', WHOOSH,
               '-filter_complex', filt, '-map', '[aout]', '-t', '4', audio]
        subprocess.run(cmd, check=True)
        print('audio OK (musik 0.8 + whoosh 0.25 di 0,0 dtk)')
        mp4 = os.path.join(OUT, 'tirai-the-fall-v5-4dtk.mp4')
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS),
                        '-i', os.path.join(tmp, 'f%03d.png'), '-i', audio,
                        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18',
                        '-c:a', 'aac', '-b:a', '160k', '-t', '4', mp4], check=True)
        print('MP4 OK ->', mp4)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        print('tmp dibersihkan')
    man = {
        'tirai': 'THE FALL', 'versi': 'v5', 'durasi_s': DUR, 'fps': FPS, 'ukuran': [W, H],
        'perubahan_dari_v4': 'Koreksi Skipper 23:18 (quote italic; label AI samar; hapus "Delacroix, 1840") + 23:19 (font +20% semua teks; blok teks di-center vertikal) + 23:21 (blok quote TIGA unsur: Latin italic + terjemahan Inggris 2 baris + atribusi "Psalm 115:1"; desain blok diserahkan ke pembangun). Quote ITALIC Alegreya Italic 24 px (v4: Alegreya Sans Bold 20 px); label kolektif "AI generated images" SAJA (v4: "AI generated images · Delacroix, 1840") + opasitas ±50% (v4: 100%); judul 108 px + tahun 38 px (v4: 90/32 px); blok (judul+tahun+quote) dipusatkan vertikal di (640,360) (v4: pusat blok judul (640,250), quote (640,395)).',
        'latar': 'kolase v3/v4 TETAP (20 still THE FALL, sepia 35%, ubin 5x4) — JANGAN diubah (Skipper 22:48)',
        'foreground': None,
        'belakang_jumlah': len(BELAKANG), 'belakang_brightness': BACK_BRIGHTNESS,
        'belakang': [{'id': s, 'file': r, 'tanggal_cerita': t, 'keluarga': k}
                     for (s, r, t, k) in BELAKANG],
        'judul': {'bentuk': 'kartu judul, font saja tanpa kotak',
                  'font': 'Alegreya Sans Bold',
                  'baris1': 'THE FALL 108 px krem (252,242,222) + bayangan halus gelap blur 2 px geser (2,2)',
                  'baris2': '1204 38 px krem + bayangan sama',
                  'posisi': 'tengah frame, BLOK (judul+tahun+quote) dipusatkan vertikal di (640,360); v4 (pusat blok judul (640,250)) DIGANTI',
                  'masuk': 'fade + naik 22 px ease-out, 0,0-0,7 dtk (BUKAN slap); v4 18 px DIGANTI',
                  'keluar': 'mengecil + terbang ke kepala rel (1200,30) 700 ms'},
        'quote': {'teks': QUOTE['baris'], 'sumber': 'Mazmur 115:1 (Vulgata)',
                  'alasan': 'V082 — penjarahan atas nama Tuhan; 57 karakter, 2 baris seimbang',
                  'font': 'Alegreya Italic 24 px krem redup (228,218,198) + bayangan sama (v4: Alegreya Sans Bold 20 px DIGANTI)',
                  'terjemahan': QUOTE['terjemahan'],
                  'terjemahan_font': 'Alegreya Sans Regular 20 px krem (208,198,178) + bayangan sama, tanda kutip ganda (kutip = penanda terjemahan)',
                  'atribusi': QUOTE['atribusi'],
                  'atribusi_font': 'Alegreya Sans Regular 16 px krem (190,180,160) + bayangan sama, diawali em-dash',
                  'desain_blok': 'pilihan pembangun (diserahkan Skipper 23:21): Latin italic 24 px 2 baris; terjemahan upright 20 px 2 baris (tanda kutip = penanda terjemahan); atribusi 16 px "— Psalm 115:1"; jeda Latin->terjemahan 18 px, terjemahan->atribusi 12 px; blok quote 5 baris tetap terpusat di (640,360)',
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
        'label_opasitas': LABEL_OPASITAS,
        'musik': 'peta/mix_v4_16lufs.wav (4 dtk pertama, volume 0.8)',
        'sfx': 'whoosh.wav volume 0.25 di 0,0 dtk (bunyi lembut saat judul masuk); TANPA slap',
        'asumsi_penempatan': 'di awal segmen 4, sebelum V082',
        'tirai_lain_belum_dibangun': 'Prolog / PRE FALL / POST FALL menunggu v5 ini disetujui Skipper',
        'ukuran_terukur': ukuran,
    }
    with open(os.path.join(OUT, 'tirai-the-fall-v5.json'), 'w') as f:
        json.dump(man, f, indent=2, ensure_ascii=False)
    print('manifest OK')


if __name__ == '__main__':
    main()
