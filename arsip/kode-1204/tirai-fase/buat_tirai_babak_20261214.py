#!/usr/bin/env python3
"""Tirai babak 4 dtk dari daftar-still-sah.json (satu-satunya sumber ubin).

Review Opus 02.50 §2.9, §6, §13.7-8: ubin gagal diganti (I: still lama
panji bulan sabit -> #03; II: #09 babak I + #12v1 -> #13 + #17v2, BUKAN
#11 anakronis; III: #18v1->v2, #16v1->v2; IV: #23v1/#26v1 -> v2).
Durasi klip 4,0 dtk; sisa 1 dtk jeda rencana jadi jeda di rakit
(saran Opus §17.1, keputusan Skipper belum final, dipakai sampel).
Label AI terbaca di pelat gelap. Manifest xywh tiap ubin ditulis.
"""
import json, os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
BASE = os.path.expanduser('~/workspace/produksi-1204')
OUT = os.path.join(BASE, 'tirai-fase'); W, H = 1280, 720
PAPER = (238, 229, 208); INK = (52, 40, 28); HALO = (244, 236, 216); GOLD = (212, 160, 60)
DAFTAR = json.load(open(os.path.join(OUT, 'daftar-still-sah.json')))
DUR = DAFTAR['durasi_tirai_dtk']

def cover(im, w, h):
    s = max(w/im.width, h/im.height)
    im = im.resize((round(im.width*s), round(im.height*s)), Image.LANCZOS)
    x = (im.width-w)//2; y = (im.height-h)//2
    return im.crop((x, y, x+w, y+h))

def font(name, size):
    f = ImageFont.truetype(os.path.join(BASE, 'peta/fonts', name), size)
    try: f.set_variation_by_axes([700])
    except Exception: pass
    return f

def spaced(d, cx, y, text, f, fill, sp=6):
    ws = [d.textlength(c, font=f) for c in text]
    tw = sum(ws) + sp*(len(text)-1); x = cx - tw/2
    for c, w in zip(text, ws):
        d.text((x, y), c, font=f, fill=fill); x += w + sp
    return tw

manifest = {'durasi_dtk': DUR, 'jeda_sesudah_dtk': DAFTAR['jeda_sesudah_tirai_dtk'],
            'catatan_durasi': DAFTAR['catatan_durasi'], 'tirai': {}}
for roman, spec in DAFTAR['tirai'].items():
    slug, years, title = spec['slug'], spec['tahun'], spec['judul']
    canvas = Image.new('RGB', (W, H), (24, 18, 12)); ubin = []
    for i, sid in enumerate(spec['ubin']):
        ent = DAFTAR['still'][sid]
        assert ent['berkas_sah'] and ent['tirai_boleh'], f"ubin tidak sah: {sid}"
        path = os.path.join(BASE, ent['berkas_sah'])
        assert os.path.exists(path), path
        x, y = (i % 2)*(W//2), (i//2)*(H//2)
        tile = cover(Image.open(path).convert('RGB'), W//2, H//2)
        tile = ImageEnhance.Brightness(tile).enhance(0.78)
        canvas.paste(tile, (x, y))
        ubin.append({'still': sid, 'berkas': ent['berkas_sah'],
                     'xywh': [x, y, W//2, H//2]})
    canvas = canvas.filter(ImageFilter.GaussianBlur(0.6))
    d = ImageDraw.Draw(canvas, 'RGBA')
    d.rectangle([0, H//2-2, W, H//2+2], fill=INK+(220,))
    d.rectangle([W//2-2, 0, W//2+2, H], fill=INK+(220,))
    pw, ph = 760, 190; x0, y0 = (W-pw)//2, (H-ph)//2
    d.rectangle([x0, y0, x0+pw, y0+ph], fill=PAPER+(242,), outline=INK, width=3)
    d.rectangle([x0+10, y0+10, x0+pw-10, y0+ph-10], outline=GOLD, width=2)
    spaced(d, W//2, y0+28, years, font('Alegreya.ttf', 64), INK, 4)
    d.line([W//2-150, y0+112, W//2+150, y0+112], fill=GOLD, width=2)
    spaced(d, W//2, y0+126, title, font('Alegreya.ttf', 34), INK, 5)
    # Label AI TIDAK digambar di kanvas: ditempel sesudah zoom per frame
    # supaya tidak ikut membesar/terpotong (review Opus putaran 3 penahan 2)
    fa = font('AlegreyaSans-Bold.ttf', 20)
    txt = 'AI generated imagery'; tw = d.textlength(txt, font=fa)
    lx1, ly1 = W-58, 607; lx0, ly0 = lx1-tw-28, ly1-38
    label = Image.new('RGBA', (int(lx1-lx0)+2, int(ly1-ly0)+2), (0, 0, 0, 0))
    ld = ImageDraw.Draw(label, 'RGBA')
    ld.rounded_rectangle([0, 0, label.width-1, label.height-1], 6,
                         fill=(24, 18, 12, 215), outline=HALO+(200,), width=1)
    ld.text((label.width/2, label.height/2), txt, font=fa,
            fill=HALO+(255,), anchor='mm')
    png = os.path.join(OUT, f'tirai-{slug}-20261214.png')
    statis = canvas.convert('RGBA'); statis.alpha_composite(label, (int(lx0), int(ly0)))
    statis.convert('RGB').save(png)
    statis.convert('RGB').resize((960, 540)).save(
        os.path.join(OUT, f'tirai-{slug}-20261214.jpg'), quality=88)
    mp4 = os.path.join(OUT, f'tirai-{slug}-20261214-4dtk.mp4')
    # render per frame: zoom 1->1,04 pada kanvas, label AI ditempel
    # tetap sesudah zoom, fade in/out 0,5 dtk pada gambar (label utuh)
    n = int(DUR * 30)
    proc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo',
      '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
      '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-t', str(DUR),
      '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-r', '30',
      '-c:a', 'aac', '-shortest', mp4], stdin=subprocess.PIPE)
    for i in range(n):
        z = 1 + 0.04 * i / n
        cw, ch = W / z, H / z
        fr = canvas.crop((int((W-cw)/2), int((H-ch)/2),
                          int((W+cw)/2), int((H+ch)/2))).resize((W, H), Image.LANCZOS)
        t = i / 30
        a = min(1.0, t / 0.5, max(0.0, (DUR - t) / 0.5))
        if a < 1.0:
            fr = Image.blend(Image.new('RGB', (W, H), (0, 0, 0)), fr, a)
        fr = fr.convert('RGBA')
        fr.alpha_composite(label, (int(lx0), int(ly0)))
        proc.stdin.write(fr.convert('RGB').tobytes())
    proc.stdin.close(); proc.wait()
    assert proc.returncode == 0, slug
    manifest['tirai'][roman] = {'slug': slug, 'png': os.path.relpath(png, BASE),
        'mp4': os.path.relpath(mp4, BASE), 'ubin': ubin,
        'label_ai': {'teks': txt, 'xywh': [int(lx0), int(ly0), int(lx1-lx0), int(ly1-ly0)],
                     'masuk_dtk': 0.0}}
    print(slug, 'ok', [u['still'] for u in ubin])
json.dump(manifest, open(os.path.join(OUT, 'manifest-tirai-20261214.json'), 'w'),
          ensure_ascii=False, indent=1)
sheet = Image.new('RGB', (1280, 720), (24, 18, 12))
for i, spec in enumerate(DAFTAR['tirai'].values()):
    im = Image.open(os.path.join(OUT, f"tirai-{spec['slug']}-20261214.png")).resize((640, 360))
    sheet.paste(im, ((i % 2)*640, (i//2)*360))
sheet.save(os.path.join(OUT, 'kontak-tirai-babak-20261214.jpg'), quality=88)
print('kontak ok')
