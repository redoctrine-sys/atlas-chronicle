#!/usr/bin/env python3
"""Rakit video 30 detik pertama (Dandolo) — sisi KOWALSKI, tes Kowalski vs Opus.

Bahan bersama (read-only): 4 still + 4 VO + format v6.5 + naskah v3.4.3 V001–V004.
Shot plan: shot-plan-30s-kowalski.json (folder yang sama).
Level: animatic — VO + peta + rel + panel + subtitle burn-in, TANPA BGM/SFX.
Modul dipakai ulang dari map-collage-events (mockup, mockup3, rail2, collage,
anim_keluarga); TIDAK mengadaptasi anim_3menit.py (terikat plan 355 shot).

Pakai:  python3 rakit_30s.py --test     (9 frame uji -> PNG)
        python3 rakit_30s.py --full     (900 frame -> mp4 bisu + WAV + mux)
"""
import os, sys, json, math, zlib, subprocess, wave
from multiprocessing import Pool

os.environ.setdefault('MC_WORK', os.path.expanduser('~/workspace/map-collage'))
sys.path.insert(0, os.path.expanduser(
    '~/workspace/redoctrine-video-skills/skills/map-collage-events/scripts'))

import mockup as M
import mockup3 as m3
import rail2
import collage as C
import anim_keluarga as AK
from PIL import Image, ImageDraw

HOME = os.path.expanduser('~')
OUT = os.path.join(HOME, 'workspace/produksi-1204/uji-30s-kowalski')
STILL_DIR = os.path.join(HOME, 'workspace/produksi-1204/still/uji-30s-kowalski')
VO_DIR = os.path.join(HOME, 'workspace/produksi-1204/vo/uji-30s-kowalski')
PLAN = json.load(open(os.path.join(OUT, 'shot-plan-30s-kowalski.json')))
# Dasar POLOS (tanpa wash, tanpa label) — prolog-polos L16. M.BASE_NL
# (img/base4k-tanpa-label.png) MASIH mengandung wash event (18 ribu px teal,
# 24 ribu px oranye) sehingga melanggar L16; yang polos adalah plain-v4.png
# (0 px wash) — sama dengan yang dipakai animatic 3 menit.
BASE_PLAIN = Image.open(os.path.join(
    HOME, 'workspace/produksi-1204/peta/peta-dunia-1204-plain-v4.png')).convert('RGB')

W, H = 1280, 720
FPS = 30
MAP_W, MAP_H = 1120, 623
RAIL_X = 1120
NFRAMES = 900
CONST_LL = (41.01, 28.98)          # Konstantinopel
MARKER_SCREEN = (800, 311)         # posisi marker saat panel penuh (v6.5)
PAINT_XY, PAINT_WH, PAINT_ANG = (24, 150), (360, 302), -1.6
FACT_XY, FACT_WH, FACT_ANG = (384, 164), (250, 300), 1.2
DATETAG_XY = (424, 174)
PANEL_BOX = (24, 150, 640, 470)
CARD_BOX = (14, 10, 450, 160)
LABEL_AI_SIZE, LABEL_AI_INSET = 22, 27
MODE_SWITCH_S, XFADE_S = 21.287, 0.4
ROWS = [tuple(r) for r in PLAN['rel']['baris']]
KINI = PLAN['event']['tahun']
HIST = [('ev_029', '12–13 Apr 1204', 'Constantinople Falls', 'A', 'capital', False, 1204.25)]
AKTIF = 'ev_029'
SHOTS = PLAN['shots']

# ------------------------------------------------------------------ potongan panel
def _wrap(d, text, f, width):
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def _fact_sheet(judul, ticker, teks, ev):
    w, h = FACT_WH
    img = Image.new('RGBA', (w, h), (246, 239, 222, 204))
    d = ImageDraw.Draw(img)
    y = 16
    tf = C.font('serif', 25, 700)
    for ln in _wrap(d, judul, tf, w - 32):
        d.text((16, y), ln, font=tf, fill=C.INK)
        y += 30
    y += 8
    d.text((16, y), ticker.upper(), font=C.font('sans_m', 13), fill=C.TERRA)
    y += 26
    df = C.font('serif', 16, 400)
    for ln in _wrap(d, teks, df, w - 32):
        d.text((16, y), ln, font=df, fill=C.INK)
        y += 21
    return C.paper_piece(img, 31 + zlib.crc32(ev.encode()) % 50, edge=5, angle=FACT_ANG)

def _date_tag(ticker, ev):
    return C.tag(ticker.upper(), 41 + zlib.crc32(ev.encode()) % 50, 11, bg=C.TERRA)

def _loc_tag(name, fam, ev):
    return C.tag(name, 61 + zlib.crc32(ev.encode()) % 50, 13, bg=rail2.fcol(fam))

def _kb_crop(still, gerak, prog):
    lo, hi = gerak['skala']
    jenis = gerak['jenis']
    e = 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, prog)))
    if jenis == 'push_in':
        s = lo + (hi - lo) * e; fx, fy = 0.5, 0.5
    elif jenis == 'pull_out':
        s = hi - (hi - lo) * e; fx, fy = 0.5, 0.5
    elif jenis == 'pan_kiri':
        s = lo + (hi - lo) * e; fx, fy = 0.5 - 0.05 * e, 0.5
    elif jenis == 'pan_kanan':
        s = lo + (hi - lo) * e; fx, fy = 0.5 + 0.05 * e, 0.5
    elif jenis == 'pan_atas':
        s = lo + (hi - lo) * e; fx, fy = 0.5, 0.5 - 0.05 * e
    else:
        s = lo + (hi - lo) * e; fx, fy = 0.5, 0.5 + 0.05 * e
    W0, H0 = still.size
    ar = PAINT_WH[0] / PAINT_WH[1]
    cw, ch = H0 * ar / s, H0 / s
    cx, cy = fx * W0, fy * H0
    x0 = min(max(cx - cw / 2, 0.0), W0 - cw)
    y0 = min(max(cy - ch / 2, 0.0), H0 - ch)
    return still.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize(PAINT_WH, Image.LANCZOS)

def _cap_label_ai(piece):
    f = C.font('sans', LABEL_AI_SIZE)
    tile = Image.new('RGBA', (piece.width, piece.height), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    tw = int(d.textlength('AI generated', font=f))
    th = LABEL_AI_SIZE + 2
    x = LABEL_AI_INSET
    y = piece.height - LABEL_AI_INSET - th
    assert x + tw <= piece.width and y >= 0, 'label AI tidak muat di potongan'
    d.text((x, y), 'AI generated', font=f, fill=(52, 40, 28),
           stroke_width=1, stroke_fill=(252, 246, 232))
    piece.alpha_composite(tile)

def _paint_full(still, gerak, prog, ev):
    crop = _kb_crop(still, gerak, prog)
    piece = C.paper_piece(crop, 31 + zlib.crc32(ev.encode()) % 50, edge=5, angle=PAINT_ANG)
    _cap_label_ai(piece)
    return piece

def card_typed(date, lines, fam, typed, seed=3):
    """Kartu kiri atas K5: slap + ketik 1 huruf/frame (animatic hanya slap)."""
    card = C.title_card(date, lines, seed=seed, typed=typed)
    f = C.font('sans_b', 11)
    name, col = m3.FAM[fam]
    w = int(ImageDraw.Draw(card).textlength(name, font=f)) + 38
    strip = Image.new('RGBA', (w, 20), C.PAPER + (255,))
    sd = ImageDraw.Draw(strip)
    sd.rectangle([0, 0, 14, 20], fill=col)
    C.tag_text(sd, (22, 3), name, f, col)
    strip = C.paper_piece(strip, seed + 7, edge=0, jag=1.0, angle=-0.8, edge_col=C.PAPER)
    out = Image.new('RGBA', (max(card.width, strip.width + 18), card.height + strip.height - 4), (0, 0, 0, 0))
    out.alpha_composite(card, (0, 0))
    out.alpha_composite(strip, (18, card.height - 8))
    return out

# ------------------------------------------------------------------ bangun potongan
STILLS, PIECES = {}, {}
for sh in SHOTS:
    ev = sh['id']
    STILLS[ev] = Image.open(os.path.join(STILL_DIR, sh['still'])).convert('RGB')
    p = sh['panel']
    PIECES[ev] = dict(
        fact=_fact_sheet(p['judul'], p['ticker'], p['kartu'], ev),
        datetag=_date_tag(p['ticker'], ev),
        loctag=_loc_tag(p['tag_lokasi'], 'A', ev) if p['tag_lokasi'] else None)
CARD_FULL = 'Constantinople Falls'   # teks kartu (diketik)
CARD_DATE = 'APRIL 1204'

# tag lokasi: offset BEKU (B1-c), kandidat animatic, rintangan panel/kartu/rel/band
# + cakram anchor + LABEL BAKED peta (label_boxes.json) pada DUA kamera tenang
# (Z3 SH01–SH02 dan Z2 SH03) — tanpa cek label, tag menutupi "Byzantine Empire".
_LOCTAG_CANDS = [('R', 24, -46), ('R', 24, 8), ('L', -24, -46), ('L', -24, 8),
                  ('R', 24, -70), ('L', -24, -70), ('R', 24, 30), ('L', -24, 30),
                  ('A', 0, -70), ('A', 0, 24), ('R', 48, -46), ('L', -48, -46)]
def _label_boxes_screen(cx, cy, zoom):
    s = zoom * MAP_W / 3840.0
    return [((x0 - cx) * s + MAP_W / 2, (y0 - cy) * s + MAP_H / 2,
             (x1 - cx) * s + MAP_W / 2, (y1 - cy) * s + MAP_H / 2)
            for (x0, y0, x1, y1) in M.LABELS]
_LABEL_OBS = (_label_boxes_screen(1932.9, 608.9, 3.2) +
              _label_boxes_screen(1816.0, 609.1, 2.2))
def _ov(a, b, pad=4):
    return not (a[2] + pad <= b[0] or b[2] + pad <= a[0] or
                a[3] + pad <= b[1] or b[3] + pad <= a[1])
def _resolve_loctag(xy, tag_img):
    tw, th = tag_img.size
    for side, dx, dy in _LOCTAG_CANDS:
        if side == 'R':
            x0 = xy[0] + dx
        elif side == 'L':
            x0 = xy[0] + dx - tw
        else:
            x0 = xy[0] + dx - tw / 2
        y0 = xy[1] + dy
        box = (x0, y0, x0 + tw, y0 + th)
        if box[0] < 4 or box[1] < 4 or box[2] > MAP_W - 4 or box[3] > MAP_H - 4:
            continue
        obs = [PANEL_BOX, CARD_BOX, (RAIL_X - 16, 0, W, H), (0, 623, W, H),
               (xy[0] - 20, xy[1] - 20, xy[0] + 20, xy[1] + 20)] + _LABEL_OBS
        if any(_ov(box, o) for o in obs):
            continue
        return (x0 - xy[0], y0 - xy[1])
    return None
LOCTAG_OFF = _resolve_loctag(MARKER_SCREEN, PIECES['SH01']['loctag'])
print('loctag offset beku:', LOCTAG_OFF, flush=True)

# ------------------------------------------------------------------ kamera
KEYS = [(k['t'], k['zoom'], k['cx'], k['cy']) for k in PLAN['kamera']['kunci']]
def _ease_io(p):
    return 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, p)))

def camera(t):
    if t <= KEYS[0][0]:
        zoom, cx, cy = KEYS[0][1], KEYS[0][2], KEYS[0][3]
    elif t >= KEYS[-1][0]:
        zoom, cx, cy = KEYS[-1][1], KEYS[-1][2], KEYS[-1][3]
    else:
        for (t0, z0, x0, y0), (t1, z1, x1, y1) in zip(KEYS, KEYS[1:]):
            if t0 <= t <= t1:
                e = _ease_io((t - t0) / (t1 - t0)) if t1 > t0 else 1.0
                zoom, cx, cy = z0 + (z1 - z0) * e, x0 + (x1 - x0) * e, y0 + (y1 - y0) * e
                break
    sh = panel_at(t)
    if sh is not None:
        # Drift 0,5%/dtk, acuan = masuk panel aktif (potongan visual) — reset
        # berbarengan dengan tamparan panel sehingga lompatan reset tertutup
        # perubahan panel; acuan t_mulai_s VO akan melompat 0,094 dtk SETELAH
        # panel baru menampar (terlihat). Nilai sama dengan acuan shot (selisih
        # 0,094 dtk), hanya waktunya digeser ke potongan visual.
        zoom *= 1.0 + 0.005 * (t - sh['panel_masuk_s'])
    return C.Camera(BASE_PLAIN, cx, cy, zoom)

def shot_at(t):
    for sh in SHOTS:
        if sh['t_mulai_s'] <= t < (sh['t_mulai_s'] + sh['wav_dur_s'] + 0.637):
            return sh
    return SHOTS[-1] if t >= SHOTS[-1]['t_mulai_s'] else SHOTS[0]

def panel_at(t):
    """Panel aktif pada t (atau None)."""
    for sh in SHOTS:
        if sh['panel_masuk_s'] <= t < sh['panel_tampil_s']:
            return sh
    return None

def panel_env(t, masuk, tampil_end, is_last):
    s, a = AK.slap_env(t, masuk)
    if not is_last and t >= tampil_end - 0.4:
        p = (t - (tampil_end - 0.4)) / 0.4
        a *= max(0.0, 1.0 - p)
        s *= 1.0 - 0.02 * p
    return s, a

def subtitle_at(t):
    for sh in SHOTS:
        for cue in sh['subtitle']:
            if cue['mulai_s'] <= t < cue['selesai_s']:
                return cue['baris']
    return []

# ------------------------------------------------------------------ rel
def rail_layer(c, t):
    mode = 'in' if t < MODE_SWITCH_S else 'out'
    a = c.copy()
    rail2.rail_fam(a, ROWS, KINI, 'v6.5', mode=mode, hist=HIST, aktif=AKTIF,
                   pins=None, t_waktu=t)
    if MODE_SWITCH_S - XFADE_S <= t < MODE_SWITCH_S:
        p = (t - (MODE_SWITCH_S - XFADE_S)) / XFADE_S
        b = c.copy()
        rail2.rail_fam(b, ROWS, KINI, 'v6.5', mode='out', hist=HIST, aktif=AKTIF,
                       pins=None, t_waktu=t)
        box = (RAIL_X, 0, W, MAP_H)
        a.paste(Image.blend(a.crop(box), b.crop(box), p), box[:2])
    return a

# ------------------------------------------------------------------ frame
def _pin_tampak(xy):
    """Pin tampak bila cakramnya (r=20) tidak bersinggungan dengan panel (B1-c)."""
    x, y = xy
    bx = (x - 20, y - 20, x + 20, y + 20)
    px0, py0, px1, py1 = PANEL_BOX
    return bx[2] <= px0 or px1 <= bx[0] or bx[3] <= py0 or py1 <= bx[1]

def frame(fi):
    t = fi / FPS
    cam = camera(t)
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    c.paste(cam.render(), (0, 0))
    sh = panel_at(t)
    marker_xy = cam.to_screen(*M.geo(*CONST_LL))
    # Marker/anchor tampak bila cakramnya tidak di balik panel (B1-c) — SEMATA
    # itu yang menentukan, termasuk saat SH04 menarik mundur (marker meluncur
    # ke balik panel secara alami, bukan hilang mendadak di 21,287).
    marker_ok = _pin_tampak(marker_xy) and sh is not None
    # ---- marker aktif + denyut (sekali per event, di masuk panel pertama) ----
    if marker_ok:
        M.memory_marker(c, marker_xy, 'capital', 0)
    if sh is not None and sh['id'] == 'SH01' and 0.0 <= t < 0.8:
        C.pulse_ring(c, marker_xy[0], marker_xy[1],
                     10 + 26 * AK.ease_out3(t / 0.8), 0.7 * (1 - t / 0.8))
    # ---- anchor Konstantinopel (intact; label mati — tag lokasi milik panel) ----
    if marker_ok:
        L = M.Layout(cam)
        L.center_geo = (0.0, 0.0)
        L.block(14, 10, 430, 130)
        L.block(24, 150, 640, 470)
        L.block(RAIL_X - 16, 0, W, H)
        L.block(0, 623, 1280, 720)
        m3.anchor(c, L, cam, 'intact', label_on=False)
    # ---- lapisan label baked ----
    lab = M.label_view(cam)
    if lab is not None:
        c.alpha_composite(lab, (0, 0))
    # ---- leader (S2: di atas pin/label, di bawah panel/tag/kartu) ----
    # Leader panel hanya bila panel punya lokasi (SH01–SH03); V004 (SH04)
    # panel dunia tanpa lokasi -> tidak ada leader meski marker masih tampak
    # selama tarikan mundur.
    if sh is not None and marker_ok and PIECES[sh['id']]['loctag'] is not None:
        s, a = panel_env(t, sh['panel_masuk_s'], sh['panel_tampil_s'],
                         sh['id'] == 'SH04')
        AK.leader(c, marker_xy, 11, FACT_XY, PIECES[sh['id']]['fact'], 1.0, a, 71)
        if LOCTAG_OFF is not None:
            s2, a2 = AK.piece_env(t, sh['panel_masuk_s'] + 0.2, sh['panel_tampil_s'])
            if a2 > 0.5:
                AK.leader(c, marker_xy, 12,
                          (marker_xy[0] + LOCTAG_OFF[0], marker_xy[1] + LOCTAG_OFF[1]),
                          PIECES[sh['id']]['loctag'], 1.0, a2, 73)
    # ---- tag lokasi + panel ----
    if sh is not None:
        pc = PIECES[sh['id']]
        s, a = panel_env(t, sh['panel_masuk_s'], sh['panel_tampil_s'],
                         sh['id'] == 'SH04')
        prog = (t - sh['panel_masuk_s']) / max(sh['panel_tampil_s'] - sh['panel_masuk_s'], 0.01)
        AK.paste_env(c, _paint_full(STILLS[sh['id']], sh['panel']['gerak'], prog, sh['id']),
                     PAINT_XY[0], PAINT_XY[1], s, a)
        AK.paste_env(c, pc['fact'], FACT_XY[0], FACT_XY[1], s, a)
        AK.paste_env(c, pc['datetag'], DATETAG_XY[0], DATETAG_XY[1], s, a)
        if pc['loctag'] is not None and marker_ok and LOCTAG_OFF is not None:
            s2, a2 = AK.piece_env(t, sh['panel_masuk_s'] + 0.2, sh['panel_tampil_s'])
            AK.paste_env(c, pc['loctag'], marker_xy[0] + LOCTAG_OFF[0],
                         marker_xy[1] + LOCTAG_OFF[1], s2, a2)
    # ---- kartu kiri atas (K5: slap + ketik 1 huruf/frame sejak t+0,2) ----
    typed = max(0, min(len(CARD_FULL), int((t - 0.2) * FPS)))
    card = card_typed(CARD_DATE, [CARD_FULL], 'A', typed)
    s, a = AK.piece_env(t, 0.0, None)
    AK.paste_env(c, card, 14, 10, s, a)
    # ---- rel + subtitle ----
    c = rail_layer(c, t)
    C.bottom(c, *subtitle_at(t))
    return c.convert('RGB')

# ------------------------------------------------------------------ render
def render_chunk(args):
    i0, i1, out, tag = args
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo',
                          '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', 'pipe:0', '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
                          '-crf', '18', '-preset', 'veryfast', out],
                         stdin=subprocess.PIPE)
    for fi in range(i0, i1):
        p.stdin.write(frame(fi).tobytes())
    p.stdin.close()
    p.wait()
    print('chunk done', tag, flush=True)

def render_all():
    os.makedirs(os.path.join(OUT, 'seg'), exist_ok=True)
    args = []
    for k in range(3):
        i0, i1 = (NFRAMES * k) // 3, (NFRAMES * (k + 1)) // 3
        args.append((i0, i1, os.path.join(OUT, 'seg', f'uji30s_{k}.mp4'), k))
    with Pool(3) as pool:
        pool.map(render_chunk, args)
    lst = os.path.join(OUT, 'seg', 'uji30s-list.txt')
    open(lst, 'w').write(''.join(
        f"file '{os.path.join(OUT, 'seg', f'uji30s_{k}.mp4')}'\n" for k in range(3)))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0',
                    '-i', lst, '-c', 'copy',
                    os.path.join(OUT, 'video-30s-kowalski-silent.mp4')], check=True)
    print('silent video done', flush=True)

def build_audio():
    import numpy as np
    sr = 24000
    total = int(30.0 * sr)
    mix = np.zeros(total, dtype=np.int32)
    for sh in SHOTS:
        fn = os.path.join(VO_DIR, sh['vo'] + '.wav')
        w = wave.open(fn)
        assert w.getframerate() == sr and w.getnchannels() == 1
        n = w.getnframes()
        a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.int32)
        i0 = int(round(sh['t_mulai_s'] * sr))
        mix[i0:i0 + n] += a
    mix = np.clip(mix, -32768, 32767).astype(np.int16)
    out = os.path.join(OUT, 'vo-30s-kowalski.wav')
    w = wave.open(out, 'wb')
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes(mix.tobytes()); w.close()
    print('audio done', out, flush=True)

def mux():
    subprocess.run(['ffmpeg', '-y', '-v', 'error',
                    '-i', os.path.join(OUT, 'video-30s-kowalski-silent.mp4'),
                    '-i', os.path.join(OUT, 'vo-30s-kowalski.wav'),
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', '30',
                    os.path.join(OUT, 'video-30s-kowalski.mp4')], check=True)
    print('mux done', flush=True)

def test_frames():
    os.makedirs(os.path.join(OUT, 'uji-frame'), exist_ok=True)
    for fi in [0, 45, 250, 300, 470, 500, 640, 700, 880]:
        frame(fi).save(os.path.join(OUT, 'uji-frame', f'f{fi:04d}.png'))
        print('frame', fi, flush=True)

if __name__ == '__main__':
    if '--test' in sys.argv:
        test_frames()
    elif '--full' in sys.argv:
        render_all()
        build_audio()
        mux()
    else:
        print('pakai --test atau --full')
