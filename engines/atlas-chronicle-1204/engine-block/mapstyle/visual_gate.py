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
    if level == 'war':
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


# ---- legend gate (2026-12-19, jalur sisa-engine) ----
# Raw data-shot legend rows are sanitised by legend_rows() before drawing:
# rows naming a symbol the shot does not draw (incl. every row on a world
# shot) never reach the viewer. Measured over all 21 blocks 2026-12-19:
# 87 raw rows, 14 such stale rows, 0 data-sheet words, 0 duplicates,
# 0 over the row cap. So the hard (fail) categories are the ones with zero
# false positives -- data-sheet text, duplicate kind, too many rows --
# while a stale not-drawn row stays a warning: it is data hygiene, not a
# viewer-facing defect, and forcing it would fail 14 good shots.
LEG_KIND = [('other', 'other_wash'), ('vassal', 'vassal'), ('pale', 'vassal'),
            ('strong', 'event_wash'), ('shield', 'shield'), ('hatch', 'hatch'),
            ('block', 'block'), ('route', 'route'), ('dashed', 'route'),
            ('arrow', 'route'), ('ring', 'pin'), ('pin', 'pin'),
            ('wash', 'wash'), ('colour', 'wash'), ('territory', 'wash')]
LEG_DATA_WORDS = ('debt', 'utang', 'hutang', 'owed', 'owing', 'price', 'paid',
                  'marks', 'party shield', 'data sheet', 'datasheet')


def leg_kind(text):
    t = str(text).lower()
    for k, v in LEG_KIND:
        if k in t:
            return v
    return 'wash'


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
    return not shot.get('world')   # wash kinds


def legend_violations(shot, max_rows, level):
    """[(severity, message)] for one shot's raw legend rows.
    severity 'fail' = hard gate, 'warn' = stale row the sanitiser drops."""
    out = []
    rows = shot.get('legend') or []
    if len(rows) > max_rows + 1:
        out.append(('fail', 'legend has %d rows (max %d)' % (len(rows), max_rows)))
    seen = set()
    for row in rows:
        kind = leg_kind(row)
        if legend_data_word(row, LEG_DATA_WORDS):
            out.append(('fail', "legend row carries data-sheet/party text: '%s'" % row))
        elif kind in seen:
            out.append(('fail', "legend row duplicates kind %s: '%s'" % (kind, row)))
        elif not leg_drawn(shot, kind, level):
            out.append(('warn', "legend row names %s but the shot draws none "
                        "(dropped before drawing): '%s'" % (kind, row)))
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
    return kind.replace('-', ' ').replace('_', ' ').strip().title(), ''
