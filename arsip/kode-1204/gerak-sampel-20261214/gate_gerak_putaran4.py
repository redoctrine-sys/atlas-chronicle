#!/usr/bin/env python3
"""Gate gerak putaran 4 (review Opus putaran 3 §5.6): uji tiap 0,1 dtk
blok vs sungai, blok vs label Roger, blok vs tepi frame, antargugus."""
import importlib.util, json, math, os
spec = importlib.util.spec_from_file_location(
    'g', os.path.expanduser(
        '~/workspace/produksi-1204/peta/regional/buat_gerak_sampel_20261214.py'))
g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
W, H = g.W, g.H

def dist_pt_seg(p, a, b):
    ax, ay = a; bx, by = b; px, py = p
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    t = 0 if L2 == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L2))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))

def dist_rect_polyline(rect, pts):
    # jarak min sudut rect & titik polyline ke rect (aproksimasi rapat)
    x0, y0, x1, y1 = rect
    best = 1e9
    for (x, y) in pts:
        if x < -80 or x > W + 80 or y < -80 or y > H + 80:
            continue
        dx = max(x0 - x, 0, x - x1); dy = max(y0 - y, 0, y - y1)
        best = min(best, math.hypot(dx, dy))
    corners = [(x0, y0), (x1, y0), (x0, y1), (x1, y1),
               ((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1),
               (x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2)]
    segs = [(a, b) for a, b in zip(pts, pts[1:])
            if -80 < a[0] < W + 80 and -80 < a[1] < H + 80]
    for c in corners:
        for a, b in segs:
            best = min(best, dist_pt_seg(c, a, b))
    return best

def overlap(a, b):
    return (min(a[2], b[2]) - max(a[0], b[0]),
            min(a[3], b[3]) - max(a[1], b[1]))

hasil = {'sampel_tiap_dtk': 0.1, 'klip': {}}
for name in ('V076', 'V077', 'V078'):
    dur, keys, battle_fn, _ = g.CLIPS[name]
    min_sungai = (1e9, None); min_tepi = (1e9, None)
    min_antargugus = (1e9, None); tabrak_label = []
    t = 0.0
    while t <= dur + 1e-9:
        clon, clat, w = g.cam(keys, t)
        bp = battle_fn(t, w)
        ox, oy = g.proj(clon, clat, w, *g.G_CENTER)
        ox, oy = ox - W / 2, oy - H / 2
        def bpf(px_, py_):
            return (W / 2 + (px_ - 640) * 80 / w + ox,
                    H / 2 + (py_ - 360) * 80 / w + oy)
        rects = {}
        a_reg = g.alpha_below(w, 540, 500) * g.alpha_above(w, 280, 250)
        if a_reg > 0.01:
            bx, by = g.proj(clon, clat, w, *g.PHILIP_REG)
            rects['philip_regional'] = (bx - 24, by - 12, bx + 24, by + 12)
        a_form = g.alpha_below(w, 240, 200)
        if a_form > 0.01:
            s_form = min(1.0, max(0.55, 80 / w))
            fw = (4 * 13 + 3 * 4) * s_form; fh = (3 * 13 + 2 * 4) * s_form
            for i in range(3):
                cx, cy = bpf(*g.formation_pos(i, bp))
                rects[f'formasi{i}'] = (cx - fw / 2, cy - fh / 2,
                                        cx + fw / 2, cy + fh / 2)
        # sungai yang digambar pada lebar ini
        a_gail = g.alpha_below(w, 320, 260)
        sungai = g.RIVER_GAIL if a_gail > 0.5 else g.RIVER_REG
        pts = [g.proj(clon, clat, w, lon, lat) for lon, lat in sungai]
        half_river = g.river_width_px(w) / 2 + 2.5
        for nm, r in rects.items():
            d = dist_rect_polyline(r, pts) - half_river
            if d < min_sungai[0]:
                min_sungai = (d, (round(t, 1), nm, round(w)))
            tepi = min(r[0], r[1], W - r[2], H - r[3])
            if tepi < min_tepi[0]:
                min_tepi = (tepi, (round(t, 1), nm, round(w)))
        forms = [r for nm, r in rects.items() if nm.startswith('formasi')]
        for i in range(len(forms)):
            for j in range(i + 1, len(forms)):
                ox_, oy_ = overlap(forms[i], forms[j])
                if ox_ > 0 and oy_ > 0:
                    gap = min(ox_, oy_)          # positif = bertumpuk
                else:
                    gap = -math.hypot(max(-ox_, 0), max(-oy_, 0))
                if min_antargugus[1] is None or gap > min_antargugus[0]:
                    min_antargugus = (gap, (round(t, 1), i, j, round(w)))
        # label Roger
        a_roger = g.alpha_below(w, 190, 140)
        if a_roger > 0.01 and forms:
            gx, gy = g.proj(clon, clat, w, *g.CASTLE)
            gx += 17 * g.alpha_below(w, 300, 120)
            sx, sy = gx + 68 * 80 / w, gy + 2 * 80 / w
            roger = (sx - 23, sy - 29, sx + 138, sy + 29)
            for i, r in enumerate(forms):
                ox_, oy_ = overlap(r, roger)
                if ox_ > 0 and oy_ > 0:
                    tabrak_label.append((round(t, 1), i, round(ox_), round(oy_)))
        t += 0.1
    hasil['klip'][name] = {
        'jarak_min_blok_ke_tepi_sungai_px': [round(min_sungai[0], 1), min_sungai[1]],
        'jarak_min_blok_ke_tepi_frame_px': [round(min_tepi[0], 1), min_tepi[1]],
        'tumpang_maks_antargugus_px': [round(min_antargugus[0], 1), min_antargugus[1]],
        'tabrakan_blok_label_roger': tabrak_label,
    }
    print(name, hasil['klip'][name])
json.dump(hasil, open(os.path.join(g.OUT, 'gate-gerak-putaran4.json'), 'w'),
          indent=1, ensure_ascii=False)
print('gate tertulis')
