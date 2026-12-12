"""Scales, scale degrees and the role of a note over a chord, for any scale.

Everything here is pure and pitch-class based. A scale is a tuple of semitone
offsets above its tonic (``MAJOR = (0, 2, 4, 5, 7, 9, 11)``), so major, the three
minors, the church modes, pentatonics and any other scale are the same kind of value.

**Scale degrees.** The counting key is ``sd_semi``, the semitones above the local
tonic (0-11). Its label is do-based and *major-referenced* by default: the tonic is
``1`` in every mode and accidentals are relative to the major scale, so ``b3`` names
the same sound in major and in minor (the convention of RS200, CoCoPops ``**harm`` and
Huron's *Sweet Anticipation*). Pass ``reference=`` the local scale for mode-relative
labels (Hooktheory's: ``#7`` is the leading tone in Aeolian).

**A note over a chord** (``note_over_chord``, rules version :data:`RULES_VERSION`):
a chord tone is ``R 3 5 7`` (or ``b3``, ``b5``, ``#5``, ``6`` for the chord's own
tones); otherwise the note is named as an upper structure (``b9 9 #9 11 #11 b13 13``)
and classed by the chord-scale rule: a tone a **half step above a chord tone is an
avoid note**, one a whole step above is an available **tension**, altered tensions
(``b9 #9 #11 b13``) are available on dominant sevenths only; an unstated seventh is a
tension.

>>> sd_label(10), sd_label(10, tonic=0, reference=AEOLIAN)
('b7', '7')
>>> [sd_label(p, reference=AEOLIAN) for p in (4, 9, 11)]
['#3', '#6', '#7']
>>> note_over_chord(5, root=0, chord=(0, 4, 7))  # F over C: the avoid 11
('11', 'avoid')
>>> note_over_chord(6, root=0, chord=(0, 4, 7))  # F# over C: the Lydian #11
('#11', 'tension')
>>> note_over_chord(9, root=5, chord=(0, 4, 7))  # A over F (3 over IV)
('3', 'chord_tone')
>>> note_over_chord(2, root=0, chord=(0, 4, 7)), note_over_chord(9, root=0, chord=(0, 4, 7))
(('9', 'tension'), ('13', 'tension'))
"""

from __future__ import annotations

from typing import Optional, Sequence, Tuple

RULES_VERSION = 1

MAJOR = IONIAN = (0, 2, 4, 5, 7, 9, 11)
DORIAN = (0, 2, 3, 5, 7, 9, 10)
PHRYGIAN = (0, 1, 3, 5, 7, 8, 10)
LYDIAN = (0, 2, 4, 6, 7, 9, 11)
MIXOLYDIAN = (0, 2, 4, 5, 7, 9, 10)
AEOLIAN = NATURAL_MINOR = (0, 2, 3, 5, 7, 8, 10)
LOCRIAN = (0, 1, 3, 5, 6, 8, 10)
HARMONIC_MINOR = (0, 2, 3, 5, 7, 8, 11)
MELODIC_MINOR = (0, 2, 3, 5, 7, 9, 11)
PHRYGIAN_DOMINANT = (0, 1, 4, 5, 7, 8, 10)
MAJOR_PENTATONIC = (0, 2, 4, 7, 9)
MINOR_PENTATONIC = (0, 3, 5, 7, 10)
BLUES = (0, 3, 5, 6, 7, 10)
#: Temperley's best-fitting rock "minor" set: 1 2 b3 3 4 5 6 b7.
PENTATONIC_UNION = (0, 2, 3, 4, 5, 7, 9, 10)

#: Canonical scale names -> semitone offsets above the tonic.
SCALES = {
    "ionian": MAJOR,
    "dorian": DORIAN,
    "phrygian": PHRYGIAN,
    "lydian": LYDIAN,
    "mixolydian": MIXOLYDIAN,
    "aeolian": AEOLIAN,
    "locrian": LOCRIAN,
    "harmonic_minor": HARMONIC_MINOR,
    "melodic_minor": MELODIC_MINOR,
    "phrygian_dominant": PHRYGIAN_DOMINANT,
    "major_pentatonic": MAJOR_PENTATONIC,
    "minor_pentatonic": MINOR_PENTATONIC,
    "blues": BLUES,
    "pentatonic_union": PENTATONIC_UNION,
}
_ALIASES = {"major": "ionian", "minor": "aeolian", "natural_minor": "aeolian"}


def scale_named(name: str) -> Tuple[int, ...]:
    """The semitone offsets of a scale by name (case, spaces, ``-``, camelCase ignored).

    >>> scale_named("harmonicMinor") == HARMONIC_MINOR, scale_named("Major") == MAJOR
    (True, True)
    """
    return SCALES[canonical_scale_name(name)]


def canonical_scale_name(name: str) -> str:
    """The registry name of a scale (``"harmonicMinor"`` -> ``"harmonic_minor"``)."""
    snake = "".join("_" + c.lower() if c.isupper() else c for c in name.strip())
    key = snake.lower().replace(" ", "_").replace("-", "_").strip("_")
    key = _ALIASES.get(key, key)
    if key in SCALES:
        return key
    squashed = {k.replace("_", ""): k for k in SCALES}
    if key.replace("_", "") in squashed:
        return squashed[key.replace("_", "")]
    raise KeyError(f"Unknown scale {name!r}; known: {sorted(SCALES)}")


def scale_name_of(pcs: Sequence[int]) -> str:
    """The registry name of a set of offsets, or ``""`` when it is not a known scale."""
    target = tuple(sorted({p % 12 for p in pcs}))
    for name, offsets in SCALES.items():
        if tuple(sorted(offsets)) == target:
            return name
    return ""


#: The degree number a pitch class takes in the usual chromatic spelling around major.
_DEGREE_NUMBER = {
    0: 1,
    1: 2,
    2: 2,
    3: 3,
    4: 3,
    5: 4,
    6: 4,
    7: 5,
    8: 6,
    9: 6,
    10: 7,
    11: 7,
}


def sd_label(sd_semi: int, *, tonic: int = 0, reference: Sequence[int] = MAJOR) -> str:
    """The scale-degree label of a pitch (or semitones above ``tonic``).

    The label keeps the degree number of the usual chromatic spelling (``b2 b3 #4 b6
    b7`` around major), altered from the ``reference`` scale's step of that number.
    """
    ref = tuple(reference)
    pc = (sd_semi - tonic) % 12
    if pc in ref and len(ref) == 7:
        return str(ref.index(pc) + 1)
    number = _DEGREE_NUMBER[pc]
    if len(ref) != 7:  # pentatonics etc.: label against major
        ref = MAJOR
        if pc in ref:
            return str(ref.index(pc) + 1)
    diff = (pc - ref[number - 1]) % 12
    if diff in (1, 2):
        return "#" * diff + str(number)
    return "b" * (12 - diff) + str(number)


#: Semitones above a chord root -> upper-structure name when the note is not a chord tone.
_UPPER_NAMES = {
    1: "b9",
    2: "9",
    3: "#9",
    4: "3",
    5: "11",
    6: "#11",
    7: "5",
    8: "b13",
    9: "13",
    10: "b7",
    11: "7",
}
_ALTERED = {"b9", "#9", "#11", "b13"}


def chord_tone_name(iv: int, chord: Sequence[int]) -> str:
    """The name of a chord's tone ``iv`` semitones above its root, in that chord.

    >>> [chord_tone_name(i, (0, 4, 7, 10, 3)) for i in (0, 4, 7, 10, 3)]
    ['R', '3', '5', 'b7', '#9']
    >>> chord_tone_name(9, (0, 3, 6, 9)), chord_tone_name(5, (0, 5, 7)), chord_tone_name(11, (0, 4, 7, 11))
    ('bb7', '4', '7')
    """
    t = {c % 12 for c in chord}
    has_third = bool(t & {3, 4})
    seventh = bool(t & {10, 11})
    return {
        0: "R",
        1: "b9",
        2: "9" if has_third else "2",
        3: "#9" if 4 in t else "b3",
        4: "3",
        5: "11" if has_third else "4",
        6: "#11" if 7 in t else "b5",
        7: "5",
        8: "b13" if 7 in t else "#5",
        9: "bb7" if {3, 6} <= t and not seventh else "13" if seventh else "6",
        10: "b7",
        11: "7",
    }[iv % 12]


def note_over_chord(pitch: int, *, root: int, chord: Sequence[int]) -> Tuple[str, str]:
    """``(role, class)`` of a note over a chord (rules version :data:`RULES_VERSION`).

    ``chord`` is the chord's tones as semitones above its root (``(0, 4, 7, 10)`` for a
    dominant seventh). ``class`` is ``chord_tone``, ``tension``, ``avoid`` or
    ``outside``, by the chord-scale rules:

    * avoid: a half step above a chord tone (``11`` over major, ``b13`` over minor,
      ``b9`` over anything but a dominant), and the third over a sus4 chord;
    * altered tensions (``b9 #9 #11 b13``) are tensions over a dominant (``3`` or
      ``sus4`` with ``b7``), and outside elsewhere, except the Lydian ``#11`` over a
      major chord and ``b13`` over a half-diminished chord;
    * an unstated seventh (``b7`` or ``7`` over a triad) is a tension.

    Whether an ``outside`` note is a blue note of the key is a key-level question.

    >>> note_over_chord(65, root=60, chord=(0, 4, 7)), note_over_chord(70, root=60, chord=(0, 3, 6, 9))
    (('11', 'avoid'), ('b7', 'avoid'))
    >>> note_over_chord(64, root=60, chord=(0, 5, 7)), note_over_chord(61, root=60, chord=(0, 5, 7, 10))
    (('3', 'avoid'), ('b9', 'tension'))
    """
    tones = {c % 12 for c in chord}
    iv = (pitch - root) % 12
    if iv in tones:
        return chord_tone_name(iv, tones), "chord_tone"
    role = _UPPER_NAMES[iv]
    has_major_third = 4 in tones
    sus4 = 5 in tones and not tones & {3, 4}
    is_dominant = 10 in tones and (has_major_third or sus4)
    if iv == 3 and not has_major_third:
        role = "b3"  # a minor third over a third-less (sus, power) chord
    if iv == 4 and sus4:
        return role, "avoid"  # the third against a suspended fourth
    if (iv - 1) % 12 in tones and not (is_dominant and role in _ALTERED):
        return role, "avoid"  # a half step above a chord tone
    if iv in (10, 11) and not tones & {9, 10, 11}:
        return role, "tension"  # an unstated seventh
    if role in _ALTERED and not is_dominant:
        if role == "#11" and has_major_third:
            return role, "tension"  # Lydian #11 over a major chord
        if role == "b13" and {3, 6} <= tones:
            return role, "tension"  # Locrian b13 over a half-diminished chord
        return role, "outside"
    return role, "tension"


def chord_quality(chord: Sequence[int]) -> str:
    """The triad family of a chord: ``maj min dim aug sus2 sus4 5`` or ``none``.

    >>> chord_quality((0, 4, 7, 10)), chord_quality((0, 3, 6)), chord_quality((0, 5, 7))
    ('maj', 'dim', 'sus4')
    """
    t = {c % 12 for c in chord}
    if 4 in t:
        return "aug" if 8 in t and 7 not in t else "maj"
    if 3 in t:
        return "dim" if 6 in t and 7 not in t else "min"
    if 7 in t:
        return "sus4" if 5 in t else "sus2" if 2 in t else "5"
    return "none"


def chord_seventh(chord: Sequence[int]) -> str:
    """The seventh a chord states: ``none b7 maj7 bb7`` (``6`` for a sixth chord)."""
    t = {c % 12 for c in chord}
    if 10 in t:
        return "b7"
    if 11 in t:
        return "maj7"
    if 9 in t:
        return "bb7" if chord_quality(chord) == "dim" else "6"
    return "none"


def triad_pcs(chord: Sequence[int]) -> Tuple[int, ...]:
    """The bare triad of a chord (root, third, fifth), as semitones above the root."""
    third = {"maj": 4, "aug": 4, "min": 3, "dim": 3, "sus2": 2, "sus4": 5}.get(
        chord_quality(chord)
    )
    fifth = {"dim": 6, "aug": 8}.get(chord_quality(chord), 7)
    return tuple(x for x in (0, third, fifth) if x is not None)


_NUMERALS = (
    "I",
    "bII",
    "II",
    "bIII",
    "III",
    "IV",
    "#IV",
    "V",
    "bVI",
    "VI",
    "bVII",
    "VII",
)


def numeral_root(numeral: str) -> int:
    """Semitones above the tonic of a numeral's root (major-referenced).

    >>> numeral_root("V"), numeral_root("ii"), numeral_root("bVII7"), numeral_root("#iv°7")
    (7, 2, 10, 6)
    """
    import re

    m = re.match(r"^([b#]*)(VII|VI|IV|V|III|II|I)", numeral.upper().replace("B", "b"))
    if not m:
        raise ValueError(f"not a Roman numeral: {numeral!r}")
    acc, roman = m.groups()
    base = {"I": 0, "II": 2, "III": 4, "IV": 5, "V": 7, "VI": 9, "VII": 11}[roman]
    return (base + acc.count("#") - acc.count("b")) % 12


def roman_numeral(
    root_semi: int,
    chord: Sequence[int],
    *,
    inversion: int = 0,
    target: Optional[str] = None,
) -> str:
    """A major-referenced Roman numeral: ``<root><case><suffix><inversion>[/<target>]``.

    ``root_semi`` is the chord root's semitones above the tonic, or above the target's
    root when ``target`` is given (``V7/V``). Case shows the quality of the third;
    ``°`` diminished, ``ø7`` half-diminished, ``+`` augmented; ``7``/``maj7`` the stated
    seventh; ``sus4``/``sus2``/``5``/``add6`` after it; inversion as figured bass
    (``6``, ``64``, ``65``, ``43``, ``42``; none on sus and power chords).

    >>> roman_numeral(7, (0, 4, 7, 10)), roman_numeral(10, (0, 4, 7)), roman_numeral(5, (0, 3, 7))
    ('V7', 'bVII', 'iv')
    >>> roman_numeral(7, (0, 4, 7, 10), target="V"), roman_numeral(0, (0, 4, 7), inversion=2)
    ('V7/V', 'I64')
    >>> roman_numeral(7, (0, 5, 7, 10)), roman_numeral(0, (0, 4, 7, 9)), roman_numeral(11, (0, 3, 6, 10), inversion=1)
    ('V7sus4', 'Iadd6', 'viiø65')
    """
    name = _NUMERALS[root_semi % 12]
    q, sev = chord_quality(chord), chord_seventh(chord)
    if q in ("min", "dim"):
        name = name.lower()
    seventh = {"b7": "7", "maj7": "maj7"}.get(sev, "")
    if q == "dim":
        suffix = "ø7" if sev == "b7" else "°7" if sev == "bb7" else "°" + seventh
    elif q == "aug":
        suffix = "+" + seventh
    elif q in ("sus2", "sus4", "5"):
        suffix = seventh + q
    else:
        suffix = seventh + ("add6" if sev == "6" else "")
    inv = ""
    if inversion and q not in ("sus2", "sus4", "5") and sev != "6":
        has_seventh = sev in ("b7", "maj7", "bb7")
        figures = ("", "65", "43", "42") if has_seventh else ("", "6", "64", "64")
        inv = figures[inversion] if 0 <= inversion < len(figures) else ""
        if has_seventh and inv and suffix.endswith("7"):
            suffix = suffix[:-1]  # V65, not V765
    return f"{name}{suffix}{inv}" + (f"/{target}" if target else "")
