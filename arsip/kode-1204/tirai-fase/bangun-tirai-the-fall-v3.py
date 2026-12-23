#!/usr/bin/env python3
"""Mockup tirai fase THE FALL v3 — Atlas Chronicle (pilot 1204).

Revisi dari dua koreksi Skipper 2026-12-11 22:47 atas v2:
  (1) Foreground TANPA border geometris: cutout mengikuti outline Dandolo
      (rembg u2net_human_seg, komponen terbesar, feather 1,2 px) — tanpa
      bingkai persegi, tanpa tepi sobek; kolase tampak di sekeliling figur.
  (2) Judul "THE FALL / 1204" FONT SAJA, tanpa kotak/pita terakota — krem
      dengan bayangan halus gelap untuk keterbacaan.
Koreksi tambahan Skipper 22:48: latar kolase TETAP PERSIS seperti v2
(sepia, kecerahan 35%) — jangan digelapkan, jangan diubah tonenya.

Struktur lain TETAP seperti v2: 20 still belakang, 1 slap 0,30 dtk, musik,
tanpa VO/subtitle, 4,0 dtk, 1280x720, 30 fps. Skrip MANDIRI: tidak menyentuh
anim_3menit.py, naskah, VO, still, file v1/v2, atau git.
Frame render ke /tmp lalu DIHAPUS sesudah mux (pelajaran v1/v2: sisa frame
memenuhi /tmp sampai pip gagal "No space left").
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
SFX = {'slap': os.path.join(WS, 'map-collage/sfx/slap.wav')}

# ---------------------------------------------------------------- data still
# Lapis belakang: PERSIS v2 — semua still THE FALL [1204.25, 1205.0), ubin 5x4,
# sepia palet perkamen, kecerahan 35%. TIDAK diubah (koreksi Skipper 22:48).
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
# Lapis depan v3: cutout Dandolo (767x1093, RGBA transparan) — tampil 379x540
# = 75% tinggi frame (target 70-80%), pusat (640,300), TANPA rotasi (figur
# tegak), TANPA paper_piece (tanpa tepi sobek/border). y 30-570; judul
# font-only y 575-695 — tidak bersentuhan. Kolase terlihat ±450 px kiri-kanan.
DEPAN = [
    # id, path, w, h, cx, cy, slap_t, sfx, keluarga, keterangan
    ('foreground-cutout', 'tirai-fase/tirai-the-fall-foreground-cutout.png',
     379, 540, 640, 300, 0.30, 'slap', 'A',
     'v3: cutout outline Dandolo (rembg u2net_human_seg), tanpa border'),
]
JUDUL = dict(judul='THE FALL', tahun='1204', cx=640, cy=635,
             masuk_s=1.50,  # 1,2 dtk sesudah foreground (0,30)
             keluar_s0=3.2, keluar_s1=3.9)
LABEL_KOLEKTIF = 'AI generated images · Delacroix, 1840'
BACK_BRIGHTNESS = 0.35   # TETAP v2 (Skipper 22:48)
TILE = (256, 180)
DARK = (24, 19, 13)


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


def build_depan_sprites():
    # v3: cutout RGBA langsung — resize biasa (bukan fit/crop), tanpa paper_piece.
    sprites = {}
    for (sid, rel, w, h, cx, cy, slap_t, sfx, kel, ket) in DEPAN:
        im = Image.open(path(rel)).convert('RGBA')
        sprites[sid] = im.resize((w, h), Image.LANCZOS)
    return sprites


def build_judul():
    """Judul FONT SAJA (v3): teks krem + bayangan halus gelap, tanpa kotak.
    Layer transparan 700x120, pusat (640,635) -> y 575-695 seperti pita v2."""
    w, h = 700, 120
    lay = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    f1 = ImageFont.truetype(FONT_ALEGREYA_B, 56)
    f2 = ImageFont.truetype(FONT_ALEGREYA_B, 24)
    # bayangan halus: teks gelap di layer terpisah, blur, geser (2,2)
    sh = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh)
    ds.text((w / 2, 12), JUDUL['judul'], font=f1, fill=(24, 19, 13, 255), anchor='ma')
    ds.text((w / 2, 76), JUDUL['tahun'], font=f2, fill=(24, 19, 13, 255), anchor='ma')
    sh = sh.filter(ImageFilter.GaussianBlur(2))
    lay.alpha_composite(sh, (2, 2))
    d = ImageDraw.Draw(lay)
    d.text((w / 2, 12), JUDUL['judul'], font=f1, fill=(252, 242, 222, 255), anchor='ma')
    d.text((w / 2, 76), JUDUL['tahun'], font=f2, fill=(252, 242, 222, 255), anchor='ma')
    return lay


def clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def lerp(a, b, k):
    return a + (b - a) * k


def slap_state(t, slap_t):
    dt = t - slap_t
    if dt < 0:
        return None
    f = dt * FPS
    if f < 4:
        k = f / 4.0
        scale = lerp(1.12, 1.0, k) - 0.03 * math.sin(k * math.pi)
        alpha = lerp(0.35, 1.0, k)
        return scale, alpha
    return 1.0, 1.0


def paste_scaled(canvas, sprite, cx, cy, scale, alpha):
    w, h = sprite.size
    nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
    s = sprite.resize((nw, nh), Image.LANCZOS)
    if alpha < 1.0:
        a = s.getchannel('A').point(lambda v: int(v * alpha))
        s = s.copy(); s.putalpha(a)
    canvas.alpha_composite(s, (int(cx - nw / 2), int(cy - nh / 2)))


def render_frame(t, back, sprites, judul):
    frame = Image.new('RGBA', (W, H), DARK + (255,))
    mos = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    a_back = clamp(t / 0.3)
    if a_back > 0:
        b = back.copy()
        if a_back < 1:
            a = b.convert('RGBA'); a.putalpha(int(a_back * 255)); b = a
        else:
            b = b.convert('RGBA')
        mos.alpha_composite(b, (0, 0))
    for (sid, rel, w, h, cx, cy, slap_t, sfx, kel, ket) in DEPAN:
        st = slap_state(t, slap_t)
        if st is None:
            continue
        paste_scaled(mos, sprites[sid], cx, cy, st[0], st[1])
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
    # --- judul font-only (masuk 1,50 dtk, keluar terbang ke kepala rel) ---
    cx0, cy0 = JUDUL['cx'], JUDUL['cy']
    if t < JUDUL['masuk_s']:
        pass
    elif t < JUDUL['masuk_s'] + 0.3:
        k = (t - JUDUL['masuk_s']) / 0.3
        paste_scaled(frame, judul, cx0, cy0, lerp(1.08, 1.0, k), k)
    elif t < 3.2:
        paste_scaled(frame, judul, cx0, cy0, 1.0, 1.0)
    elif t < 3.9:
        k = (t - 3.2) / 0.7
        paste_scaled(frame, judul, lerp(cx0, 1200, k), lerp(cy0, 30, k),
                     lerp(1.0, 0.22, k), 1.0 - k)
    # --- label kolektif (masuk 1,5 dtk, keluar bersama mosaik) ---
    if t >= JUDUL['masuk_s']:
        if t < 3.2:
            a_l = clamp((t - JUDUL['masuk_s']) / 0.3)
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
    for (sid, rel, *_) in DEPAN:
        if not os.path.exists(path(rel)):
            raise SystemExit('BERKAS HILANG (depan %s): %s' % (sid, path(rel)))
    back = build_belakang()
    sprites = build_depan_sprites()
    judul = build_judul()
    statis = render_frame(2.0, back, sprites, judul)
    statis.save(os.path.join(OUT, 'tirai-the-fall-v3-statis.png'))
    print('PNG statis OK')
    tmp = tempfile.mkdtemp(prefix='tirai-the-fall-v3-')
    try:
        for i in range(NFR):
            t = i / FPS
            render_frame(t, back, sprites, judul).save(os.path.join(tmp, 'f%03d.png' % i))
        print('120 frame OK ->', tmp)
        audio = os.path.join(tmp, 'audio.wav')
        filt = ['[0:a]atrim=0:4,asetpts=PTS-STARTPTS,volume=0.8[mus]']
        amix_in = ['[mus]']
        for j, (sid, rel, w, h, cx, cy, slap_t, sfx, kel, ket) in enumerate(DEPAN):
            ms = int(slap_t * 1000)
            filt.append('[%d:a]volume=0.35,adelay=%d|%d[s%d]' % (j + 1, ms, ms, j))
            amix_in.append('[s%d]' % j)
        filt.append(''.join(amix_in) + 'amix=inputs=2:duration=first:normalize=0[aout]')
        cmd = ['ffmpeg', '-y', '-v', 'error', '-i', MUSIK]
        for (sid, rel, w, h, cx, cy, slap_t, sfx, kel, ket) in DEPAN:
            cmd += ['-i', SFX[sfx]]
        cmd += ['-filter_complex', ';'.join(filt), '-map', '[aout]', '-t', '4', audio]
        subprocess.run(cmd, check=True)
        print('audio OK')
        mp4 = os.path.join(OUT, 'tirai-the-fall-v3-4dtk.mp4')
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS),
                        '-i', os.path.join(tmp, 'f%03d.png'), '-i', audio,
                        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18',
                        '-c:a', 'aac', '-b:a', '160k', '-t', '4', mp4], check=True)
        print('MP4 OK ->', mp4)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        print('tmp dibersihkan')
    man = {
        'tirai': 'THE FALL', 'versi': 'v3', 'durasi_s': DUR, 'fps': FPS, 'ukuran': [W, H],
        'perubahan_dari_v2': 'Koreksi Skipper 22:47: (1) foreground cutout mengikuti outline Dandolo (rembg u2net_human_seg, komponen terbesar, feather 1,2 px), TANPA border geometris/tepi sobek; (2) judul font saja (krem + bayangan halus), pita terakota DIHAPUS. Koreksi 22:48: latar kolase TETAP PERSIS v2 (sepia 35%).',
        'foreground': {'file': 'tirai-fase/tirai-the-fall-foreground-cutout.png',
                       'sumber': 'tirai-the-fall-foreground.png (generate v2, snapshot e17ab8c4-efa6-41d3-9fb9-cf3b73698c6d:hex0j3)',
                       'metode_cutout': 'rembg u2net_human_seg; mask 1 komponen (461.679 px); isi lubang; closing 3x3 x2; feather gaussian 1,2 px; crop bbox 767x1093 + padding 8',
                       'ukuran_cutout': [767, 1093], 'tampil': [379, 540],
                       'qc_mata': 'siluet Dandolo utuh (rambut, jubah berkibar, 2 kaki); tepi rambut sedikit membulat (helai halus hilang); bintik gelap kecil di tepi bawah kanan jubah'},
        'belakang_jumlah': len(BELAKANG), 'belakang_brightness': BACK_BRIGHTNESS,
        'belakang': [{'id': s, 'file': r, 'tanggal_cerita': t, 'keluarga': k}
                     for (s, r, t, k) in BELAKANG],
        'depan': [{'id': s, 'file': r, 'w': w, 'h': h, 'cx': cx, 'cy': cy,
                   'slap_s': st, 'sfx': sf, 'keluarga': k, 'keterangan': kt}
                  for (s, r, w, h, cx, cy, st, sf, k, kt) in DEPAN],
        'judul': {'bentuk': 'font-only (tanpa kotak/pita)', 'font': 'Alegreya Sans Bold',
                  'baris1': 'THE FALL 56 px krem (252,242,222) + bayangan halus gelap blur 2 px geser (2,2)',
                  'baris2': '1204 24 px krem + bayangan sama', 'cx': JUDUL['cx'], 'cy': JUDUL['cy'],
                  'masuk_s': JUDUL['masuk_s'], 'keluar': 'mengecil + terbang ke kepala rel (1200,30) 700 ms'},
        'label_kolektif': LABEL_KOLEKTIF,
        'musik': 'peta/mix_v4_16lufs.wav (4 dtk pertama)',
        'asumsi_penempatan': 'di awal segmen 4, sebelum V082',
    }
    with open(os.path.join(OUT, 'tirai-the-fall-v3.json'), 'w') as f:
        json.dump(man, f, indent=2, ensure_ascii=False)
    print('manifest OK')


if __name__ == '__main__':
    main()
