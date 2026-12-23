"""Pure helpers for the visual-sisa fixes (review Code 2026-12-19).

Kept import-free of engine globals so tools/test_visual_sisa.py can test them
without rendering a block: panel slot floor/names, post-render deny-list check,
and the map-cache source slice.
"""
import re
import unicodedata


def panel_floor(level, pnl):
    """Smallest panel width allowed. Skipper's panel is 560x315, dynamic position;
    shrinking stops at min_w (440) on ordinary shots. Only war shots may go to
    war_min_w (320) rather than cover troops/contact. A config asking for a
    smaller floor than the locked one does not lower it."""
    if level in ('war', 'micro'):   # micro 20 km terkunci (2026-12-23 10:33): panel tidak menutup mekanisme, lantai sama war
        return max(320, min(int(pnl.get('war_min_w', 320)), int(pnl.get('min_w', 440))))
    return max(440, int(pnl.get('min_w', 440)))


def slot_names(pnl):
    """Candidate slots in order: configured slots, then edge-centre fallbacks.
    Centre slots are never offered: a centred panel covers the middle of the map."""
    out = []
    for nm in list(pnl.get('slots') or ['left-bottom', 'right-bottom', 'left-top', 'right-top']):
        if nm.startswith('centre') or nm.startswith('center'):
            continue
        if nm not in out:
            out.append(nm)
    for nm in ('left-middle', 'right-middle'):
        if nm not in out:
            out.append(nm)
    return out


def _norm(t):
    t = unicodedata.normalize('NFD', str(t))
    t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]+', ' ', t.casefold()).strip()


def _yd_in(yd, lo, hi):
    """Same window semantics as block_engine._yd_in: integer bounds are whole
    years inclusive, float bounds are exact (1204.35 = 9 May 1204)."""
    return yd >= lo and (yd <= hi if isinstance(hi, float) else int(yd) <= hi)


def deny_violations(rendered, entries, year_dec):
    """Post-render deny-list gate.

    rendered: labels actually drawn on the finished map, as dicts with
    'name' (polity/city name) and/or 'text' (drawn text), or plain strings.
    entries: data/label-deny-list.json entries. Only status 'terverifikasi'
    entries fail; others are preflight warnings, never a render failure.
    Returns a list of human-readable violation strings (empty = pass).
    """
    out = []
    for r in rendered or []:
        if isinstance(r, dict):
            names = [r.get('name'), r.get('text')]
        else:
            names = [r]
        names = [n for n in names if n]
        for e in entries or []:
            if e.get('status') != 'terverifikasi':
                continue
            match = e.get('match')
            if not match:
                continue
            if not any(_norm(n) == _norm(match) for n in names):
                continue
            lo = e.get('not_before', -9999)
            hi = e.get('not_after', 9999)
            if not _yd_in(float(year_dec), lo, hi):
                out.append('%s rendered at %.2f, outside verified years [%s, %s]'
                           % (match, float(year_dec), lo, hi))
    return out


def cache_source_bytes(src):
    """The part of block_engine.py that can change a cached map variant.

    Variants are built before the frame-compositing loop (marker CUR={...});
    edits after it (panel slots, gates, transitions, subtitles) must not
    invalidate every cached map. If the marker disappears, fall back to the
    whole file rather than risk a stale cache."""
    marker = b'\nCUR={'
    i = src.find(marker)
    return src[:i] if i > 0 else src


def legend_data_word(text, words):
    """True when a legend row carries a data-sheet word as a whole word.
    Word boundaries matter (review Code 2026-12-19): 'owed' must not match
    'flowed', 'marks' must not match 'landmarks'."""
    low = str(text).lower()
    return any(re.search(r'\b' + re.escape(w) + r'\b', low) for w in words)


def _box_hit(a, boxes, gap=4):
    return any(not (a[2] + gap <= b[0] or b[2] + gap <= a[0] or
                    a[3] + gap <= b[1] or b[3] + gap <= a[1]) for b in boxes)


def place_tag(px, py, w, h, side, mw, mh, obstacles=(), placed=(), r=11):
    """Place a pin tag (w x h) beside its pin at (px, py), inside mw x mh.

    The data-shot `side` ('l'/'r') is honoured first -- the world-map
    drawer used to ignore it and always draw right, piling tags up where
    pins cluster (B7-01 CHALUS/ROME/JERUSALEM, B5-12 MONGOLS/DELHI).
    Candidates: preferred side, other side, each with vertical offsets;
    the first that is fully inside the frame and hits no obstacle/placed
    tag wins. Returns (x, y, moved); moved=True when the tag had to leave
    its preferred spot (caller draws a leader line). If nothing is free,
    the least-overlapping in-frame candidate is used -- a tag is never
    drawn cut by the frame edge."""
    obs = list(obstacles) + list(placed)
    cands = []
    for sd in (side, 'l' if side == 'r' else 'r'):
        for dx in (0, 48, 96, 144):
            for dy in (0, -28, 28, -56, 56, -84, 84, -112, 112):
                x = px + r + 12 + dx if sd == 'r' else px - r - 12 - dx - w
                y = py - h / 2 + dy
                # nearest first: a sideways step beats a long vertical jump,
                # the other side costs extra so the data side wins ties
                cost = abs(dy) + dx * 0.6 + (0 if sd == side else 30)
                cands.append((cost, sd, dy, dx, x, y))
    cands.sort(key=lambda c: c[0])
    cands = [(sd, dy, dx, x, y) for _cost, sd, dy, dx, x, y in cands]
    best = None
    for sd, dy, dx, x, y in cands:
        cx = min(max(x, 4), mw - w - 4)
        cy = min(max(y, 4), mh - h - 4)
        box = (cx - 4, cy - 3, cx + w + 4, cy + h + 3)
        moved = not (sd == side and dy == 0 and dx == 0 and cx == x and cy == y)
        if not _box_hit(box, obs):
            return int(round(cx)), int(round(cy)), moved
        ov = sum(max(0, min(box[2], b[2]) - max(box[0], b[0])) *
                 max(0, min(box[3], b[3]) - max(box[1], b[1])) for b in obs)
        if best is None or ov < best[0]:
            best = (ov, int(round(cx)), int(round(cy)), True)
    return best[1], best[2], best[3]


# ---- legend gate (2026-12-19, jalur sisa-engine + sisa-tag) ----
# Raw data-shot legend rows are sanitised by legend_rows() before drawing:
# rows naming a symbol the shot does not draw (incl. every row on a world
# shot) never reach the viewer. Measured over all 21 blocks 2026-12-19:
# 87 raw rows, 14 such stale rows, 0 data-sheet words, 0 duplicates,
# 0 over the row cap. The 14 stale rows were removed from data-shot the
# same day (jalur sisa-tag), so a stale row is now a hard FAIL too:
# preflight over all 21 blocks must stay clean or the data regressed.
LEG_KIND = [('other', 'other_wash'), ('vassal', 'vassal'), ('pale', 'vassal'),
            ('strong', 'event_wash'), ('shield', 'shield'), ('hatch', 'hatch'),
            ('block', 'block'), ('cog', 'cog'), ('fleet', 'cog'),
            ('ship', 'cog'), ('siege', 'siege'), ('route', 'route'),
            ('dashed', 'route'), ('arrow', 'route'), ('ring', 'pin'),
            ('pin', 'pin'), ('wash', 'wash'), ('colour', 'wash'),
            ('territory', 'wash')]
LEG_DATA_WORDS = ('debt', 'utang', 'hutang', 'owed', 'owing', 'price', 'paid',
                  'marks', 'party shield', 'data sheet', 'datasheet')


def leg_kind(text):
    """Legend kind for a data row, or None when the row names no known
    symbol. Unknown text must never fall back to 'wash': B8-05 "Cog =
    Venetian fleet" and B16-10 "Siege marker" both rendered as a purple
    "Realm colour" swatch for a wash the war map does not draw (G8)."""
    t = str(text).lower()
    for k, v in LEG_KIND:
        if k in t:
            return v
    return None


def leg_drawn(shot, kind, level):
    """Is this legend symbol actually drawn on the shot? (region city
    shields count as shields; level = engine shot_level result.)"""
    if kind == 'shield':
        return bool(shot.get('shields')) or level == 'region'
    if kind == 'hatch':
        return bool(shot.get('hatch') or shot.get('zara'))
    if kind == 'route':
        return bool(shot.get('route') or shot.get('routes') or shot.get('war'))
    if kind == 'pin':
        return bool(shot.get('pins'))
    if kind == 'block':
        return bool(shot.get('war') or shot.get('gather'))
    if kind == 'cog':
        return bool(shot.get('cogs'))
    if kind == 'siege':
        return bool(shot.get('siege') or shot.get('contact_x'))
    # wash kinds: only region/tactical draw a realm wash. War maps are
    # beige terrain with NO wash (war_v18 dens=0) and world shots draw
    # none either -- a wash row there explained a colour that is not on
    # the map (B8-05..10 "Realm colour" purple swatch, review v2 G8).
    return ((level in ('region', 'tactical') or (level == 'micro' and not shot.get('war'))) and not shot.get('world')
            and bool(shot.get('act')))


def legend_violations(shot, max_rows, level):
    """[(severity, message)] for one shot's raw legend rows.
    Every category is 'fail' since the 14 stale rows were cleaned out of
    data-shot (2026-12-19); a stale row now means the data regressed."""
    out = []
    rows = shot.get('legend') or []
    if len(rows) > max_rows + 1:
        out.append(('fail', 'legend has %d rows (max %d)' % (len(rows), max_rows)))
    seen = set()
    for row in rows:
        kind = leg_kind(row)
        if kind is None:
            out.append(('fail', "legend row names no known symbol: '%s'" % row))
        elif legend_data_word(row, LEG_DATA_WORDS):
            out.append(('fail', "legend row carries data-sheet/party text: '%s'" % row))
        elif kind in seen:
            out.append(('fail', "legend row duplicates kind %s: '%s'" % (kind, row)))
        elif not leg_drawn(shot, kind, level):
            out.append(('fail', "legend row names %s but the shot draws none "
                        "(stale data row): '%s'" % (kind, row)))
        seen.add(kind)
    return out


def cover_crop_box(src_w, src_h, dst_w, dst_h, focus=(0.5, 0.5), zoom=1.0):
    """Largest box of dst aspect inside the source, centred on focus
    (fractions of the source), shrunk by zoom>=1 for the slow push-in.
    Replaces the old centre-crop-then-resize, which squashed any still
    whose aspect differed from the panel/fullscreen box (B19-15:
    1680x1408 into 1120x623 = 34% vertical squash)."""
    scale = max(dst_w / float(src_w), dst_h / float(src_h)) * zoom
    cw = min(src_w, int(round(dst_w / scale)))
    ch = min(src_h, int(round(dst_h / scale)))
    fx, fy = focus
    x0 = int(round(fx * src_w - cw / 2.0))
    y0 = int(round(fy * src_h - ch / 2.0))
    x0 = max(0, min(src_w - cw, x0))
    y0 = max(0, min(src_h - ch, y0))
    return (x0, y0, x0 + cw, y0 + ch)


def card_lines(kind, caption):
    """(headline, subline) for a fact card, from existing data only.
    Sentence-like card values are the headline; slug kinds use the caption
    as headline, or the humanised slug when there is no caption. Unknown
    card kinds must never draw an empty cream panel (2026-12-19)."""
    kind = str(kind or '').strip()
    caption = str(caption or '').strip()
    if ' ' in kind:
        return kind, (caption if caption and caption.lower() not in kind.lower() else '')
    if caption:
        return caption, ''
    s = kind.replace('-', ' ').replace('_', ' ').strip()
    return (s[:1].upper() + s[1:].lower()) if s else '', ''   # sentence case, not Title Case (G6: 'Price Of Peace'); explicit caption in data wins and carries proper names/apostrophes
