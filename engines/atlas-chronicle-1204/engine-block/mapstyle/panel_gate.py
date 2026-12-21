"""Pure helpers for the F1/T1 fixes (review Code separuh-1, 2026-12-20).

Kept in its own module, NOT visual_gate.py: the map-variant cache key hashes
visual_gate.py, so editing it would invalidate every cached map. This module
is imported only after the CUR={} marker in block_engine.py, so edits here
never invalidate the map cache either.

F1: sidebar/rail names derived from an ALL-CAPS pin name must not go through
str.title() -- it turned "ALEXIOS III'S CAMP" into "Alexios Iii'S Camp" and
"EMPIRE OF TREBIZOND" into "Empire Of Trebizond". rail_name() title-cases
with Roman numerals kept all-caps, possessive 's kept lower-case, and
function words (of, the, de, aux, ...) kept lower-case unless first.

T1: the still panel must never cover the hard subject -- event pin, contact
point (siege arc/X, contact X, forbid ring), route arrow incl. its head,
shields/troops, war platoons/arrows/contact, and the ep2+ event label
(label_peristiwa, Skipper 2026-12-21 18:11 opsi C: label langsung di
titik peristiwa, keep-out subjek keras). Those boxes are HARD obstacles
in choose_slot; pin labels, baked realm/city names and camera-transition
positions are SOFT (labels relocate/fade under the panel, and the panel is
not on screen during the 1.6 s camera transition -- it fades in at
still_in >= 2.4 s). A shot that finds no slot clearing every obstacle falls
back to a hard-only pass, shrinking below the ordinary 440 px floor to the
war floor 320 px if that is what clearing the hard subject takes: the
no-cover rule outranks the panel-size floor.
"""
import re

# Function words stay lower-case inside a rail name (never when first).
FUNCTION_WORDS = frozenset(
    'of the and de des du la le les aux au von van der den ten di da do '
    'al el in on at to for with by a an'.split())

# Roman numerals stay all-caps. 'di' is a function word first (checked
# before this set), so Italian "di" never becomes the numeral DI.
ROMAN = frozenset(
    'I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII '
    'XIX XX'.split())

# event_boxes kinds that the still panel must never cover (T1).
HARD_KINDS = frozenset(
    'pin shield route route_head gather siege contact forbid '
    'war_static war_anim label_peristiwa'.split())


def _word(w, first):
    """One hyphen-free token of an ALL-CAPS pin name -> rail casing."""
    poss = ''
    if w.endswith("'S") or w.endswith('’S'):
        w, poss = w[:-2], "'s"
    if not w:
        return poss
    if w in ROMAN and w.lower() not in FUNCTION_WORDS:
        return w + poss
    if not first and w.lower() in FUNCTION_WORDS:
        return w.lower() + poss
    # Title-case the token, keeping a trailing apostrophe (RUS' -> Rus')
    # and internal apostrophes lower-case after the first letter.
    return w[:1].upper() + w[1:].lower() + poss


def rail_name(pin_name):
    """ALL-CAPS pin name -> sidebar/rail name.

    >>> rail_name("ALEXIOS III'S CAMP")
    "Alexios III's Camp"
    >>> rail_name('EMPIRE OF TREBIZOND')
    'Empire of Trebizond'
    >>> rail_name('LA ROCHE-AUX-MOINES')
    'La Roche-aux-Moines'
    >>> rail_name('LAS NAVAS DE TOLOSA')
    'Las Navas de Tolosa'
    >>> rail_name('LE GOULET')
    'Le Goulet'
    >>> rail_name("RUS'")
    "Rus'"
    >>> rail_name('CHÂTEAU GAILLARD')
    'Château Gaillard'
    >>> rail_name("DANDOLO'S FLEET")
    "Dandolo's Fleet"
    """
    words = str(pin_name).split()
    out = []
    for i, w in enumerate(words):
        parts = w.split('-')
        out.append('-'.join(_word(p, first=(i == 0 and j == 0))
                            for j, p in enumerate(parts)))
    return ' '.join(out)


def overlap_area(rect, boxes):
    """Total px^2 of rect covered by boxes (boxes may overlap each other;
    this is a score, not a union area -- same semantics as _ov in engine)."""
    return sum(max(0, min(rect[2], b[2]) - max(rect[0], b[0])) *
               max(0, min(rect[3], b[3]) - max(rect[1], b[1]))
               for b in boxes)


def hard_boxes(tagged):
    """[(kind, box)] -> [box] for HARD_KINDS only."""
    return [b for k, b in tagged if k in HARD_KINDS]


def soft_boxes(tagged):
    """[(kind, box)] -> [box] for everything that is not hard."""
    return [b for k, b in tagged if k not in HARD_KINDS]
