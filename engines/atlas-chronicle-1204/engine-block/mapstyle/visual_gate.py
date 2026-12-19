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
