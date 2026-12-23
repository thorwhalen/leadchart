"""Read a Humdrum lead sheet (``**kern`` melody + ``**harm``/``**harte`` harmony).

Written for the CoCoPops corpus (RS200 and McGill Billboard subsets), whose files
align a melody (``**kern``), expert Roman numerals (``**harm``), Harte chord symbols
(``**harte``), form labels (``*>Verse``) and audio timestamps (``**timestamp``) on one
grid. General Humdrum readers (music21's) misplace the melody in these files: the
RS200 subset gives rhythm by **timebase** (``*tb4``: every row lasts a quarter note)
rather than by note durations, so the grid is read here directly:

* a row's duration is the timebase under ``*tbN`` (dotted and rational timebases
  included); otherwise it is the time to the earliest end among the events sounding
  (durations from ``**kern``/``**harm`` tokens, after any tie or slur opener);
  a row holding only grace notes takes no time;
* a melody note lasts its own duration, or, when the melody gives onsets only
  (RS200), until the next note and at most a bar (confidence 0.8); ties extend it;
* a chord lasts until the next harmony token; the ``**harte`` spine paired with the
  chosen ``**harm`` spine gives its pitches, and the numeral is kept as
  ``Chord.source_rn``;
* key and meter come from the melody's spine; section labels prefer Billboard's
  ``*>Label>Verse`` over its ``*>Letter>A``.

An applied numeral (``V7/V``) is read in the key of its target, which is kept as
``Chord.applied``, also when a ``**harte`` spine gives the pitches.

Times are in quarter notes; bars are counted from the barline of bar 1 (a pickup before
it is bar 0). When no barline is numbered 1 up to a bar after the first one, the whole
bars before the first are counted too, so that a file that opens without ``=1`` starts
with bar 1. Spine splits (``*^``/``*v``) are not supported (CoCoPops has none).
"""

from __future__ import annotations

import re
from fractions import Fraction
from pathlib import Path
from typing import List, Optional, Tuple, Union

from chordsym import parse_chord, slash_bass
from chordsym.parse import chord_tones

from leadchart import theory
from leadchart.model import (
    Chord,
    KeyRegion,
    LeadSheet,
    MeterRegion,
    Note,
    Scale,
    Section,
    pitch_class,
)

KIND = "humdrum"
#: A **recip duration, after any tie/slur/phrase/beam openers: ``8``, ``4.``, ``3%2``.
_RECIP = re.compile(r"^[\[\(\{&<>_]*(\d+)(?:%(\d+))?(\.*)")
_KEY = re.compile(r"^\*([A-Ga-g])([#-]*):([a-z]*)((?:[#-]\d)*)$")  # *a:#6#7 too
_METER = re.compile(r"^\*M(\d+)/(\d+)$")
_TB = re.compile(r"^\*tb(.+)$")
_MODES = {
    "dor": "dorian",
    "phr": "phrygian",
    "lyd": "lydian",
    "mix": "mixolydian",
    "aeo": "aeolian",
    "ion": "ionian",
    "loc": "locrian",
}
#: Section-label tokens, most specific first (Billboard writes both ``Letter`` and ``Label``).
_SECTION_PRIORITY = ("Label>", "", "Letter>")


def recip_duration(token: str) -> Optional[Fraction]:
    """The duration (in quarters) of a Humdrum ``**recip`` value, or None.

    Openers before the number (``[`` tie, ``(`` slur, ``{`` phrase) are skipped;
    ``N%M`` is a rational duration (``M`` whole notes in ``N`` parts).

    >>> recip_duration("8cc#"), recip_duration("4.r"), recip_duration("[8B"), recip_duration("(16f")
    (Fraction(1, 2), Fraction(3, 2), Fraction(1, 2), Fraction(1, 4))
    >>> recip_duration("3%2"), recip_duration("0"), recip_duration("-VII"), recip_duration("b")
    (Fraction(8, 3), Fraction(8, 1), None, None)
    """
    m = _RECIP.match(token)
    if not m:
        return None
    n, num = int(m.group(1)), int(m.group(2) or 1)
    base = Fraction(8 * num) if n == 0 else Fraction(4 * num, n)
    total = base
    for i in range(len(m.group(3))):
        total += base / (2 ** (i + 1))
    return total


def kern_pitch(token: str) -> Optional[int]:
    """The MIDI number of a ``**kern`` token (``c`` = 60, ``cc`` = 72, ``C`` = 48), or None.

    >>> kern_pitch("8cc#"), kern_pitch("B-"), kern_pitch("4r"), kern_pitch("[8e")
    (73, 58, None, 64)
    """
    if _is_rest(token):
        return None
    m = re.search(r"([a-gA-G])\1*", token)
    if not m:
        return None
    letters = m.group(0)
    pc = pitch_class(letters[0].upper())
    octave = 4 + (len(letters) - 1) if letters[0].islower() else 3 - (len(letters) - 1)
    rest = token[m.end() :]
    shift = rest.count("#") - rest.count("-")
    return 12 * (octave + 1) + pc + shift


def _is_rest(token: str) -> bool:
    return "r" in re.sub(r"[a-gA-G#\-]", "", token)


def _key(match):
    """``(tonic, scale)`` of ``*a:``, ``*E-:mix``, or ``*a:#6#7`` (degrees altered).

    >>> import re
    >>> _key(_KEY.match("*a:#6#7"))[1].pcs, _key(_KEY.match("*E-:mix"))[1].name
    ((0, 2, 3, 5, 7, 9, 11), 'mixolydian')
    """
    letter, acc, mode, alterations = match.groups()
    tonic = (pitch_class(letter.upper()) + acc.count("#") - acc.count("-")) % 12
    name = _MODES.get(mode[:3].lower()) if mode else None
    scale = Scale.named(name or ("ionian" if letter.isupper() else "aeolian"))
    if alterations:
        pcs = list(scale.pcs)
        for sign, degree in re.findall(r"([#-])(\d)", alterations):
            i = int(degree) - 1
            pcs[i] = (pcs[i] + (1 if sign == "#" else -1)) % 12
        pcs = tuple(sorted(pcs))
        scale = Scale(pcs, theory.scale_name_of(pcs) or f"{scale.name}{alterations}")
    return tonic, scale


def _harte_chord(token: str):
    """``(root_pc, pcs above root, bass_pc)`` from a Harte label, or None for ``N``."""
    parsed = parse_chord(token, dialect="harte")
    if parsed is None:
        return None
    root = parsed[0]
    tones = chord_tones(token, dialect="harte", bass_first=False) or ()
    pcs = tuple(sorted({(t - root) % 12 for t in tones}))
    return root, pcs, slash_bass(token, dialect="harte")


def _roman_chord(token: str, tonic: int):
    """``(root_pc, pcs, bass_pc)`` from a ``**harm`` numeral (``-VII``, ``ii7``), or None.

    An applied one (``V7/V``) is read in the key of what follows the slash.

    >>> _roman_chord("V7/V", 0), _roman_chord("V/x", 0)
    ((2, (0, 4, 7, 10), 2), None)
    """
    from chordseq.roman import parse_roman
    from chordseq.tokens import SEVENTHS, TRIADS

    core = re.sub(r"^[\d.%]+", "", token).replace("-", "b").rstrip(";")
    core, _, target = core.partition("/")
    if target:
        applied_to = _roman_chord(target, tonic)
        if applied_to is None:
            return None
        tonic = applied_to[0]
    core_letter = core[-1:] if core[-1:] in _INVERSION else ""
    core = re.sub(r"[abcd]$", "", core)  # inversion letters
    parts = parse_roman(core)
    if parts is None:
        return None
    degree, triad, seventh = parts
    third = {
        "major": (0, 4, 7),
        "minor": (0, 3, 7),
        "diminished": (0, 3, 6),
        "augmented": (0, 4, 8),
        "open": (0, 7),
    }[TRIADS[triad]]
    sev = {"": (), "7": (10,), "maj7": (11,), "dim7": (9,)}[SEVENTHS[seventh]]
    stack = third + sev  # in stacking order: root, third, fifth, seventh
    inversion = _INVERSION.get(core_letter, 0)
    root = (tonic + degree) % 12
    return root, stack, (root + stack[inversion % len(stack)]) % 12


_INVERSION = {"b": 1, "c": 2, "d": 3}


def _applied_to(numeral: str, tonic: int) -> str:
    """The major-referenced numeral of the triad that ``numeral`` is applied to, or ``""``.

    >>> _applied_to("V7/V", 0), _applied_to("V/-VI", 0), _applied_to("V/V/V", 0), _applied_to("V7", 0)
    ('V', 'bVI', 'II', '')
    """
    target = _roman_chord(numeral.partition("/")[2], tonic)
    if target is None:
        return ""
    root, pcs, _ = target
    return theory.roman_numeral((root - tonic) % 12, theory.triad_pcs(pcs))


def _infer_mode(tonic: int, notes, chords, onset: float, offset: float):
    """Major or minor at a known tonic, for ``[onset, offset)``.

    The tonic chord decides when there is one (``I`` or ``i``, weighted by duration; not
    ``V7/iv``, whose root is the tonic too);
    otherwise the pitch content's fit to the major and minor key profiles.
    """
    from leadchart.infer import key_scores

    major_t = minor_t = 0.0
    for o, e, root, pcs, *_, applied in chords:
        if root == tonic and not applied and o < offset and e > onset:
            span = float(min(e, offset) - max(o, onset))
            if 4 in pcs:
                major_t += span
            elif 3 in pcs:
                minor_t += span
    if major_t + minor_t > 0:
        name = "ionian" if major_t >= minor_t else "aeolian"
        return Scale.named(name), round(max(major_t, minor_t) / (major_t + minor_t), 3)

    hist = [0.0] * 12
    for o, e, p, *_ in notes:
        if o < offset and e > onset:
            hist[(p - tonic) % 12] += float(min(e, offset) - max(o, onset))
    for o, e, root, pcs, *_ in chords:
        if o < offset and e > onset:
            for pc in pcs:
                hist[(root + pc - tonic) % 12] += 0.5 * float(
                    min(e, offset) - max(o, onset)
                )
    if not any(hist):
        return Scale.named("ionian"), 0.0
    at_tonic = {mode: fit for fit, pc, mode in key_scores(hist) if pc == 0}
    r_major, r_minor = at_tonic["ionian"], at_tonic["aeolian"]
    name = "ionian" if r_major >= r_minor else "aeolian"
    return Scale.named(name), round(min(1.0, abs(r_major - r_minor) / 0.2), 3)


def _bar_one(barlines, meters) -> Fraction:
    """Where bar 1 starts, from ``(onset, is numbered 1)`` barlines and ``(onset, n, d)`` meters.

    >>> _bar_one([(Fraction(4), False)], []), _bar_one([(Fraction(5), False)], [])
    (Fraction(0, 1), Fraction(1, 1))
    >>> _bar_one([(Fraction(4), True)], []), _bar_one([(Fraction(0), False), (Fraction(1), True)], [])
    (Fraction(4, 1), Fraction(1, 1))
    """
    if not barlines:
        return Fraction(0)
    first = barlines[0][0]
    bars = [(o, Fraction(4 * n, d)) for o, n, d in meters if o < first] or [
        (Fraction(0), Fraction(4 * n, d)) for _, n, d in meters[:1] or [(0, 4, 4)]
    ]
    bars[0] = (Fraction(0), bars[0][1])  # the first meter holds from the start
    for t, is_one in barlines:
        if is_one and t - first <= bars[-1][1]:
            return t
    for onset, length in reversed(bars):  # back over the whole bars before it
        first = onset + (first - onset) % length
        if first != onset:
            break
    return first


def _looks_like_path(text: str) -> bool:
    return "\n" not in text and "\t" not in text  # Humdrum text has tabs or newlines


def read(
    source: Union[str, Path],
    *,
    harm_spine: int = 0,
    mode: str = "auto",
    note_cap_bars: float = 1.0,
) -> LeadSheet:
    """A lead sheet from a Humdrum file (path) or its text.

    Args:
        source: A path, or the Humdrum text itself.
        harm_spine: Which ``**harm`` spine gives the numerals when there are several
            (RS200 has two analysts; 0 is the first). The ``**harte`` spine paired with
            it gives the chord tones.
        mode: How a key's mode is read. ``"case"``: the Humdrum convention (``*C:``
            major, ``*c:`` minor). ``"infer"``: the tonic from the file, major or
            minor from the pitch content (``KeyRegion.mode_source == "inferred"``).
            ``"auto"`` (default): ``"case"`` when the file writes any lowercase key or
            mode, else ``"infer"`` (an all-uppercase file, such as the RS200 subset,
            may only be naming tonics).
        note_cap_bars: When the melody has no durations (RS200 writes onsets only), a
            note lasts until the next one but at most this many bars, with confidence
            0.8 (``meta["note_offsets"] == "next_onset"``).

    Times are quarter notes from the start of the file; bar 1 starts at its barline, or,
    when that is not there, whole bars before the first one (anything before bar 1 is a
    pickup, bar 0).
    """
    text = str(source)
    meta = {"source": "humdrum"}
    if isinstance(source, Path) or _looks_like_path(text):
        path = Path(text).expanduser()
        if not path.exists():
            raise FileNotFoundError(path)
        text = path.read_text(encoding="utf-8", errors="replace")
        meta["id"] = path.name
    refs = dict(re.findall(r"^!!!\s*([^:]+):\s*(.*)$", text, flags=re.M))
    meta.update(title=refs.get("OTL", ""), artist=refs.get("COC", refs.get("COA", "")))

    spines: List[str] = []
    kern = harm = harte = stamp = []
    key_spine = (
        0  # the spine whose key counts: the chosen **harm (numerals are read in it)
    )
    t = Fraction(0)
    tb: Optional[Fraction] = None
    barlines: List[tuple] = []  # (onset, whether it is numbered 1)
    ends: dict = {}  # spine index -> end time of its current event
    key_tracks: dict = {}  # spine -> [(onset, tonic, scale, explicit)]
    meters, beat_times = [], []
    sections: dict = {}  # onset -> (priority, label)
    notes: List[list] = []  # [onset, offset or None, pitch, has_duration]
    # [onset, offset or None, root, pcs, bass, rn, inversion, applied]
    chords: List[list] = []

    for line in text.splitlines():
        if not line or line.startswith("!"):
            continue
        fields = line.split("\t")
        if line.startswith("**"):
            spines = fields
            kern = [i for i, s in enumerate(spines) if s == "**kern"]
            harm = [i for i, s in enumerate(spines) if s == "**harm"]
            harte = [i for i, s in enumerate(spines) if s == "**harte"]
            stamp = [i for i, s in enumerate(spines) if s == "**timestamp"]
            key_spine = (harm[harm_spine : harm_spine + 1] or harm or kern or [0])[0]
            continue
        if line.startswith("*"):
            for i, tok in enumerate(fields):
                if m := _TB.match(tok):
                    tb = recip_duration(m.group(1))
                elif tok.startswith("*>") and "[" not in tok:
                    label = tok[2:]
                    rank = next(
                        r
                        for r, p in enumerate(_SECTION_PRIORITY)
                        if label.startswith(p)
                    )
                    label = (label.split(">", 1)[1] if ">" in label else label).lstrip(
                        ">"
                    )
                    if t not in sections or rank < sections[t][0]:
                        sections[t] = (rank, label)
                elif m := _KEY.match(tok):
                    tonic, scale = _key(m)
                    explicit = m.group(1).islower() or bool(m.group(3) or m.group(4))
                    track = [k for k in key_tracks.get(i, []) if k[0] != t]
                    key_tracks[i] = track + [(t, tonic, scale, explicit)]
                elif m := _METER.match(
                    tok
                ):  # any spine (Billboard writes some on harm only)
                    num, den = int(m.group(1)), int(m.group(2))
                    if not any(x[0] == t for x in meters):
                        meters.append((t, num, den))
            continue
        if line.startswith("="):
            barlines.append((t, bool(re.match(r"=+1(?!\d)", line))))
            continue
        if not spines:
            continue
        get = lambda idx, j=0: (
            fields[idx[j]] if len(idx) > j and idx[j] < len(fields) else "."
        )  # noqa: E731

        grace = any(  # a row holding a grace note takes no time
            spines[i] == "**kern" and ("q" in tok or "Q" in tok)
            for i, tok in enumerate(fields)
            if i < len(spines)
        )
        started = False
        for i, tok in enumerate(fields):  # every spine's durations shape the grid
            if (
                tok not in (".", "")
                and not (spines[i] == "**kern" and ("q" in tok or "Q" in tok))
                and i < len(spines)
                and spines[i] in ("**kern", "**harm", "**recip")
            ):
                d = recip_duration(tok)
                if d is not None:
                    ends[i] = t + d
                    started = True

        k_tok = get(kern)
        if k_tok not in (".", "") and not grace:
            d = recip_duration(k_tok)
            if notes and notes[-1][1] is None:
                notes[-1][1] = t
            if k_tok.startswith(("_", "]")) or (
                notes and k_tok.endswith(("]", "_")) and not k_tok.startswith("[")
            ):
                if notes:  # a tie continues the previous note
                    notes[-1][1] = None if d is None else t + d
            elif not _is_rest(k_tok):
                pitch = kern_pitch(k_tok)
                if pitch is not None:
                    notes.append(
                        [t, None if d is None else t + d, pitch, d is not None]
                    )

        h_j = harm_spine if len(harm) > harm_spine else 0
        h_tok = get(harm, h_j)
        x_tok = get(harte, h_j if len(harte) == len(harm) else 0)
        if h_tok not in (".", "") or x_tok not in (".", ""):
            d = recip_duration(h_tok) if h_tok not in (".", "") else None
            if chords and chords[-1][1] is None:
                chords[-1][1] = t
            track = key_tracks.get(key_spine) or next(iter(key_tracks.values()), [])
            tonic = track[-1][1] if track else 0
            parsed = _harte_chord(x_tok) if x_tok not in (".", "") else None
            rn = re.sub(r"^[\d.%]+", "", h_tok).rstrip(";") if h_tok != "." else ""
            if parsed is None and rn and not _is_rest(h_tok):
                parsed = _roman_chord(h_tok, tonic)
            if parsed is not None:
                inv = _INVERSION.get(rn.partition("/")[0][-1:], 0)
                stop = None if d is None else t + d
                chords.append([t, stop, *parsed, rn, inv, _applied_to(rn, tonic)])

        s_tok = get(stamp)
        if s_tok not in (".", ""):
            try:
                beat_times.append((float(t), float(s_tok)))
            except ValueError:
                pass

        if tb:
            t += tb
        elif started and not grace:
            pending = [e for e in ends.values() if e > t]
            t = min(pending) if pending else t
        # a row that starts nothing with a duration (grace notes only) takes no time

    end = t
    if meters and barlines and meters[0][0] > barlines[0][0]:  # bars have gone by
        stated, n, d = meters[0]
        at = sorted({stated, *(o for o, _ in barlines if o < stated)})
        if any(b - a != Fraction(4 * n, d) for a, b in zip(at, at[1:])):
            meters.insert(0, (Fraction(0), 4, 4))  # of another length than it says
    first_bar = _bar_one(barlines, meters)
    meters = [  # one that is stated at the first barline holds before it too
        (max(o, first_bar) if i else first_bar, n, d)
        for i, (o, n, d) in enumerate(meters)
    ]
    meters = [
        m
        for i, m in enumerate(meters)
        if i + 1 == len(meters) or meters[i + 1][0] != m[0]
    ]
    meter_t = tuple(
        MeterRegion(
            float(o),
            float(Fraction(4 * n, d))
            if Fraction(4 * n, d).denominator != 1
            else int(Fraction(4 * n, d)),
            4,
            pulse=3 * 4 / d
            if (n in (6, 9, 12) and d in (4, 8, 16)) or (n, d) == (3, 8)
            else 1.0,
        )
        for o, n, d in meters
    ) or (MeterRegion(float(first_bar), 4, 4),)

    capped = False
    for i, ev in enumerate(notes):
        if ev[1] is None:
            ev[1] = notes[i + 1][0] if i + 1 < len(notes) else end
        if not ev[3]:
            bar = next(
                (m.beats_per_bar for m in reversed(meter_t) if m.onset <= ev[0]), 4
            )
            ev[1] = min(ev[1], ev[0] + Fraction(bar) * Fraction(note_cap_bars))
            capped = True
    for i, ev in enumerate(chords):
        if ev[1] is None:
            ev[1] = chords[i + 1][0] if i + 1 < len(chords) else end
    if capped:
        meta["note_offsets"] = "next_onset"

    # one spine's key track (the numerals'), so analysts' key changes never mix; a
    # tonic-only key takes the mode another spine names for the same tonic and time
    keys = key_tracks.get(key_spine) or next(
        (key_tracks[i] for i in sorted(key_tracks) if key_tracks[i]), []
    )
    others = [k for i, tr in key_tracks.items() if tr is not keys for k in tr]
    enriched = []
    for o, tonic, scale, explicit in keys:
        if not explicit:
            named = next(
                (k for k in others if k[0] == o and k[1] == tonic and k[3]), None
            )
            if named is not None:
                scale, explicit = named[2], True
        enriched.append((o, tonic, scale, explicit))
    keys = enriched
    explicit_mode = any(k[3] for k in keys)
    use_case = mode == "case" or (mode == "auto" and explicit_mode)
    bounds = [o for o, *_ in keys[1:]] + [end]
    keys_t = []
    for (o, tonic, scale, explicit), e in zip(keys, bounds):
        if use_case or explicit:
            keys_t.append(KeyRegion(float(o), tonic, scale))
        else:
            scale, conf = _infer_mode(tonic, notes, chords, o, e)
            keys_t.append(
                KeyRegion(
                    float(o), tonic, scale, confidence=conf, mode_source="inferred"
                )
            )
    starts = sorted(sections.items())
    s_bounds = [o for o, _ in starts[1:]] + [end]
    return LeadSheet(
        notes=tuple(
            Note(float(o), float(e), p, confidence=1.0 if has_d else 0.8)
            for o, e, p, has_d in notes
            if e > o
        ),
        chords=tuple(
            Chord(
                float(o),
                float(e),
                root_pc=r,
                pcs=pcs,
                bass_pc=b,
                source_rn=rn,
                inversion=inv,
                applied=applied,
            )
            for o, e, r, pcs, b, rn, inv, applied in chords
            if e > o
        ),
        keys=tuple(keys_t),
        meters=meter_t,
        sections=tuple(
            Section(float(o), float(e), label)
            for (o, (_, label)), e in zip(starts, s_bounds)
        ),
        beat_times=tuple(beat_times),
        meta=meta,
    )
