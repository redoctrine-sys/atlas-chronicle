#!/usr/bin/env python3
"""Mockup tirai fase THE FALL v2 — Atlas Chronicle (pilot 1204).

Revisi dari vonis Skipper 2026-12-11 22:36 ("Kurang Grand") + keputusan 22:42
(GENERATE 1 gambar baru yang grand sebagai foreground).
Skrip MANDIRI: tidak menyentuh anim_3menit.py, naskah, VO, still, file v1, atau git.
Memakai ulang paper_piece + font dari map-collage/collage.py (baca-saja).

Perubahan vs v1 (struktur sama, hanya foreground):
  - 6 still kecil lapis depan v1 DIHAPUS.
  - Foreground BARU: SATU gambar generate (Dandolo dari belakang di geladak,
    12 Apr 1204), 720x540 (75% tinggi frame), ditempel 0,30 dtk, 1 slap.
  - Lapis belakang TETAP: 20 still THE FALL (Delacroix V093 tetap sebagai ubin).
  - Pita + label kolektif + gerak + audio (musik + slap) sama seperti v1.

Keluaran:
  tirai-the-fall-v2-statis.png   (frame tahan t=2,0 dtk, 1280x720)
  tirai-the-fall-v2-4dtk.mp4     (4,000 dtk, 1280x720, 30 fps, musik + 1 slap)
  tirai-the-fall-v2.json         (manifest v2)
"""
import json, math, os, subprocess, sys, tempfile

os.environ.setdefault('MC_WORK', '../external/map-collage')  # paths.FONTS butuh ini
sys.path.insert(0, '../external/map-collage')
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageOps
from collage import paper_piece, font as cfont

WS = '../../..'
OUT = os.path.join(WS, 'produksi-1204/tirai-fase')
W, H, FPS, DUR = 1280, 720, 30, 4.0
NFR = int(FPS * DUR)  # 120

FONT_ALEGREYA_B = os.path.join(WS, 'produksi-1204/peta/fonts/AlegreyaSans-Bold.ttf')
DELACROIX = os.path.join(WS, 'produksi-1204/peta/delacroix_flat.jpg')
MUSIK = os.path.join(WS, 'produksi-1204/peta/mix_v4_16lufs.wav')
SFX = {'slap': os.path.join(WS, 'map-collage/sfx/slap.wav'),
       'slap2': os.path.join(WS, 'map-collage/sfx/slap2.wav'),
       'slap3': os.path.join(WS, 'map-collage/sfx/slap3.wav')}

# ---------------------------------------------------------------- data still
# Lapis belakang: semua still THE FALL menurut tanggal cerita [1204.25, 1205.0).
# Urut kronologis. s01/s02/s03/s13 juga diklaim tirai Prolog (V001-V012) -> tumpang
# tindih dicatat sebagai pertanyaan terbuka di laporan (bukan diputuskan diam-diam).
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
# Lapis depan v2: SATU gambar grand hasil generate (bukan still lama).
# Dandolo dari belakang di geladak kapal Venesia, menghadap tembok laut
# Konstantinopel saat fajar, 12 Apr 1204. 720x540 = 75% tinggi frame (target
# 70-80%): mendominasi seperti figur di referensi "ABSOLUTE CINEMA" Skipper.
# 6 still kecil v1 DIHAPUS. Pita tetap di y575-695: foreground (y30-570)
# tidak menabrak pita; label kolektif pojok kanan bawah tetap bebas
# (foreground berakhir x=1000).
DEPAN = [
    # id, path, w, h, cx, cy, rot, seed, slap_t, slap_sfx, keluarga, keterangan
    ('foreground', 'tirai-fase/tirai-the-fall-foreground.png', 720, 540, 640, 300, -2, 16, 0.30, 'slap', 'A', 'GRAND: Dandolo dari belakang di geladak, 12 Apr 1204 (generate baru)'),
]
PITA = dict(x0=400, y0=575, w=480, h=120, judul='THE FALL', tahun='1204',
            masuk_s=1.50,  # 0,6 dtk sesudah pahlawan ditempel (0,90)
            keluar_s0=3.2, keluar_s1=3.9)
LABEL_KOLEKTIF = 'AI generated images · Delacroix, 1840'
BACK_BRIGHTNESS = 0.35   # kecerahan lapis belakang (Opus: ±35%)
TILE = (256, 180)        # ubin belakang: 5 kolom x 4 baris = 1280x720
DARK = (24, 19, 13)      # latar saat tirai memudar keluar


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
    sprites = {}
    for (sid, rel, w, h, cx, cy, rot, seed, slap_t, sfx, kel, ket) in DEPAN:
        im = Image.open(path(rel)).convert('RGB')
        im = ImageOps.fit(im, (w, h), Image.LANCZOS).convert('RGBA')
        sprites[sid] = paper_piece(im, seed, edge=5, angle=rot)
    return sprites


def build_pita():
    w, h = PITA['w'], PITA['h']
    content = Image.new('RGBA', (w, h), (178, 74, 32, 255))
    d = ImageDraw.Draw(content)
    f1 = ImageFont.truetype(FONT_ALEGREYA_B, 56)
    f2 = ImageFont.truetype(FONT_ALEGREYA_B, 24)
    t1, t2 = PITA['judul'], PITA['tahun']
    d.text((w / 2, 12), t1, font=f1, fill=(252, 242, 222), anchor='ma')
    d.text((w / 2, 76), t2, font=f2, fill=(252, 242, 222), anchor='ma')
    return paper_piece(content, 21, edge=5, angle=0)


def clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def lerp(a, b, k):
    return a + (b - a) * k


def slap_state(t, slap_t):
    """K6: skala 1,12 -> 0,97 -> 1,0 dalam 4 frame, alpha 0,35 -> 1. -> (scale, alpha) atau None."""
    dt = t - slap_t
    if dt < 0:
        return None
    f = dt * FPS
    if f < 4:
        k = f / 4.0
        scale = lerp(1.12, 1.0, k) - 0.03 * math.sin(k * math.pi)  # celup 0,97 di tengah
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


def render_frame(t, back, sprites, pita):
    """Satu frame tirai pada detik t (0..4)."""
    frame = Image.new('RGBA', (W, H), DARK + (255,))
    # --- lapis mosaik (belakang + depan), tanpa pita/label ---
    mos = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    a_back = clamp(t / 0.3)
    if a_back > 0:
        b = back.copy()
        if a_back < 1:
            a = b.convert('RGBA'); a.putalpha(int(a_back * 255)); b = a
        else:
            b = b.convert('RGBA')
        mos.alpha_composite(b, (0, 0))
    for (sid, rel, w, h, cx, cy, rot, seed, slap_t, sfx, kel, ket) in DEPAN:
        st = slap_state(t, slap_t)
        if st is None:
            continue
        paste_scaled(mos, sprites[sid], cx, cy, st[0], st[1])
    # --- skala + alpha mosaik (Ken Burns tahan, mengecil+memudar keluar) ---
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
    # --- pita judul ---
    cx0, cy0 = PITA['x0'] + PITA['w'] / 2, PITA['y0'] + PITA['h'] / 2
    if t < PITA['masuk_s']:
        pass
    elif t < PITA['masuk_s'] + 0.3:
        k = (t - PITA['masuk_s']) / 0.3
        paste_scaled(frame, pita, cx0, cy0, lerp(1.08, 1.0, k), k)
    elif t < 3.2:
        paste_scaled(frame, pita, cx0, cy0, 1.0, 1.0)
    elif t < 3.9:
        k = (t - 3.2) / 0.7
        # terbang + mengecil ke kepala rel (kanan atas)
        paste_scaled(frame, pita, lerp(cx0, 1200, k), lerp(cy0, 30, k),
                     lerp(1.0, 0.22, k), 1.0 - k)
    # --- label kolektif (ikut pita: masuk 1,5 dtk, keluar bersama mosaik) ---
    if t >= PITA['masuk_s']:
        if t < 3.2:
            a_l = clamp((t - PITA['masuk_s']) / 0.3)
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
    # cek berkas ada
    for (sid, rel, *_) in BELAKANG:
        if not os.path.exists(path(rel)):
            raise SystemExit('BERKAS HILANG (belakang %s): %s' % (sid, path(rel)))
    for (sid, rel, *_) in DEPAN:
        if not os.path.exists(path(rel)):
            raise SystemExit('BERKAS HILANG (depan %s): %s' % (sid, path(rel)))
    back = build_belakang()
    sprites = build_depan_sprites()
    pita = build_pita()
    # PNG statis: frame tahan t=2,0
    statis = render_frame(2.0, back, sprites, pita)
    statis.save(os.path.join(OUT, 'tirai-the-fall-v2-statis.png'))
    print('PNG statis OK')
    # frame video ke /tmp
    tmp = tempfile.mkdtemp(prefix='tirai-the-fall-')
    for i in range(NFR):
        t = i / FPS
        render_frame(t, back, sprites, pita).save(os.path.join(tmp, 'f%03d.png' % i))
    print('120 frame OK ->', tmp)
    # audio: 4 dtk pertama mix -16 LUFS + 6 slap pelan
    audio = os.path.join(tmp, 'audio.wav')
    filt = ['[0:a]atrim=0:4,asetpts=PTS-STARTPTS,volume=0.8[mus]']
    amix_in = ['[mus]']
    for j, (sid, rel, w, h, cx, cy, rot, seed, slap_t, sfx, kel, ket) in enumerate(DEPAN):
        ms = int(slap_t * 1000)
        filt.append('[%d:a]volume=0.35,adelay=%d|%d[s%d]' % (j + 1, ms, ms, j))
        amix_in.append('[s%d]' % j)
    filt.append(''.join(amix_in) + 'amix=inputs=2:duration=first:normalize=0[aout]')
    cmd = ['ffmpeg', '-y', '-v', 'error', '-i', MUSIK]
    for (sid, rel, w, h, cx, cy, rot, seed, slap_t, sfx, kel, ket) in DEPAN:
        cmd += ['-i', SFX[sfx]]
    cmd += ['-filter_complex', ';'.join(filt), '-map', '[aout]', '-t', '4', audio]
    subprocess.run(cmd, check=True)
    print('audio OK')
    # mux
    mp4 = os.path.join(OUT, 'tirai-the-fall-v2-4dtk.mp4')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS),
                    '-i', os.path.join(tmp, 'f%03d.png'), '-i', audio,
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18',
                    '-c:a', 'aac', '-b:a', '160k', '-t', '4', mp4], check=True)
    print('MP4 OK ->', mp4)
    # manifest
    man = {
        'tirai': 'THE FALL', 'versi': 'v2', 'durasi_s': DUR, 'fps': FPS, 'ukuran': [W, H],
        'perubahan_dari_v1': '6 still kecil lapis depan DIHAPUS; foreground BARU satu gambar generate (Dandolo dari belakang di geladak, 12 Apr 1204), 720x540, slap 0,30 dtk; lapis belakang/pita/label/gerak/audio sama seperti v1',
        'foreground': {'file': 'tirai-fase/tirai-the-fall-foreground.png',
                       'snapshot_id': 'e17ab8c4-efa6-41d3-9fb9-cf3b73698c6d:hex0j3',
                       'ukuran_asli': [1792, 1344], 'tampil': [720, 540],
                       'qc_mata': 'LOLOS percobaan pertama (dari belakang, wajah tak terlihat, tanpa teks/anakronisme)'},
        'belakang_jumlah': len(BELAKANG), 'belakang_brightness': BACK_BRIGHTNESS,
        'belakang': [{'id': s, 'file': r, 'tanggal_cerita': t, 'keluarga': k}
                     for (s, r, t, k) in BELAKANG],
        'depan': [{'id': s, 'file': r, 'w': w, 'h': h, 'cx': cx, 'cy': cy, 'rot': rot,
                   'slap_s': st, 'sfx': sf, 'keluarga': k, 'keterangan': kt}
                  for (s, r, w, h, cx, cy, rot, seed, st, sf, k, kt) in DEPAN],
        'pita': PITA, 'label_kolektif': LABEL_KOLEKTIF,
        'musik': 'peta/mix_v4_16lufs.wav (4 dtk pertama)',
        'asumsi_penempatan': 'di awal segmen 4, sebelum V082',
    }
    with open(os.path.join(OUT, 'tirai-the-fall-v2.json'), 'w') as f:
        json.dump(man, f, indent=2, ensure_ascii=False)
    print('manifest OK')


if __name__ == '__main__':
    main()
