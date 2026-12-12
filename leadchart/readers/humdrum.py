"""Read a Humdrum lead sheet (``**kern`` melody + ``**harm``/``**harte`` harmony).

Written for the CoCoPops corpus (RS200 and McGill Billboard subsets), whose files
align a melody (``**kern``), expert Roman numerals (``**harm``), Harte chord symbols
(``**harte``), form labels (``*>Verse``) and audio timestamps (``**timestamp``) on one
grid. General Humdrum readers (music21's) misplace the melody in these files: the
RS200 subset gives rhythm by **timebase** (``*tb4``: every row lasts a quarter note)
rather than by note durations, so the grid is read here directly:

* a row's duration is ``4/N`` quarters under ``*tbN``; otherwise it is the time to
  the earliest end among the events sounding (from ``**kern``/``**harm`` durations);
* a melody note lasts until the next ``**kern`` token (or its own duration);
  ties (``[``, ``_``, ``]``) extend it; grace notes (``q``) are dropped;
* a chord lasts until the next harmony token; ``**harte`` gives its pitches, and
  ``**harm`` (the first analyst's spine) is kept as ``Chord.source_rn``.

Times are in quarter notes from the start of the file; meters are in quarters per
bar. Spine splits (``*^``/``*v``) are not supported (CoCoPops has none).
"""

from __future__ import annotations

import re
from fractions import Fraction
from pathlib import Path
from typing import List, Optional, Tuple, Union

from chordsym import parse_chord, slash_bass
from chordsym.parse import chord_tones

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
_RECIP = re.compile(r"^(\d+)(\.*)")
_KEY = re.compile(r"^\*([A-Ga-g])([#-]*):(\w*)$")
_METER = re.compile(r"^\*M(\d+)/(\d+)$")
_TB = re.compile(r"^\*tb(\d+)$")
_MODES = {
    "dor": "dorian",
    "phr": "phrygian",
    "lyd": "lydian",
    "mix": "mixolydian",
    "aeo": "aeolian",
    "ion": "ionian",
    "loc": "locrian",
}


def recip_duration(token: str) -> Optional[Fraction]:
    """The duration (in quarters) of a Humdrum ``**recip`` prefix, or None.

    >>> recip_duration("8cc#"), recip_duration("4.r"), recip_duration("1I"), recip_duration("b")
    (Fraction(1, 2), Fraction(3, 2), Fraction(4, 1), None)
    """
    m = _RECIP.match(token)
    if not m:
        return None
    n = int(m.group(1))
    base = Fraction(8) if n == 0 else Fraction(4, n)
    dots, total = len(m.group(2)), base
    for i in range(dots):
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


def _key(match) -> KeyRegion:
    letter, acc, mode = match.groups()
    tonic = (pitch_class(letter.upper()) + acc.count("#") - acc.count("-")) % 12
    name = _MODES.get(mode[:3].lower()) if mode else None
    name = name or ("ionian" if letter.isupper() else "aeolian")
    return tonic, Scale.named(name)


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
    """``(root_pc, pcs, None)`` from a ``**harm`` numeral (``-VII``, ``ii7``), or None."""
    from chordseq.roman import parse_roman
    from chordseq.tokens import SEVENTHS, TRIADS

    core = re.sub(r"^[\d.]+", "", token).replace("-", "b").rstrip(";")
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
    return (tonic + degree) % 12, third + sev, None


_INVERSION = {"b": 1, "c": 2, "d": 3}


def read(source: Union[str, Path], *, harm_spine: int = 0) -> LeadSheet:
    """A lead sheet from a Humdrum file (path) or its text.

    ``harm_spine`` picks which ``**harm`` spine is the source numeral when there are
    several (RS200 has two analysts; 0 is the first).
    """
    text = str(source)
    if "\n" not in text and Path(text).exists():
        path = Path(text)
        text = path.read_text(encoding="utf-8", errors="replace")
        meta = {"source": "humdrum", "id": path.name}
    else:
        meta = {"source": "humdrum"}
    refs = dict(re.findall(r"^!!!\s*([^:]+):\s*(.*)$", text, flags=re.M))
    meta.update(title=refs.get("OTL", ""), artist=refs.get("COC", refs.get("COA", "")))

    spines: List[str] = []
    t = Fraction(0)
    tb: Optional[int] = None
    ends: dict = {}  # spine index -> end time of its current event (when known)
    keys, meters, section_starts, beat_times = [], [], [], []
    notes: List[list] = []  # [onset, offset or None, pitch]
    chords: List[list] = []  # [onset, offset or None, root, pcs, bass, rn, inversion]

    for line in text.splitlines():
        if not line or line.startswith("!"):
            continue
        fields = line.split("\t")
        if line.startswith("**"):
            spines = fields
            continue
        if line.startswith("*"):
            for tok in fields:
                if m := _TB.match(tok):
                    tb = int(m.group(1))
                elif (m := _KEY.match(tok)) and (not keys or keys[-1][0] != t):
                    tonic, scale = _key(m)
                    keys.append((t, tonic, scale))
                elif (m := _METER.match(tok)) and (not meters or meters[-1][0] != t):
                    meters.append((t, Fraction(4 * int(m.group(1)), int(m.group(2)))))
                elif (
                    tok.startswith("*>")
                    and "[" not in tok
                    and (not section_starts or section_starts[-1][0] != t)
                ):
                    section_starts.append((t, tok[2:]))
            continue
        if line.startswith("=") or not spines:
            continue
        kern = [i for i, s in enumerate(spines) if s == "**kern"]
        harm = [i for i, s in enumerate(spines) if s == "**harm"]
        harte = [i for i, s in enumerate(spines) if s == "**harte"]
        stamp = [i for i, s in enumerate(spines) if s == "**timestamp"]
        get = lambda idx: fields[idx[0]] if idx and idx[0] < len(fields) else "."  # noqa: E731

        k_tok = get(kern)
        if k_tok != "." and "q" not in k_tok:
            d = recip_duration(k_tok)
            if d is not None:
                ends[kern[0]] = t + d
            if notes and notes[-1][1] is None:
                notes[-1][1] = t
            if k_tok.startswith(("_", "]")) or (
                notes and k_tok.endswith(("]", "_")) and not k_tok.startswith("[")
            ):
                if notes:
                    notes[-1][1] = None if d is None else t + d  # tie: extend
            elif not _is_rest(k_tok):
                pitch = kern_pitch(k_tok)
                if pitch is not None:
                    notes.append([t, None if d is None else t + d, pitch])

        h_idx = harm[harm_spine : harm_spine + 1] if len(harm) > harm_spine else harm
        h_tok, x_tok = get(h_idx), get(harte)
        if h_tok != "." or x_tok != ".":
            d = recip_duration(h_tok) if h_tok != "." else None
            if d is not None:
                ends[h_idx[0]] = t + d
            if chords and chords[-1][1] is None:
                chords[-1][1] = t
            tonic = keys[-1][1] if keys else 0
            parsed = _harte_chord(x_tok) if x_tok not in (".", "") else None
            rn = re.sub(r"^[\d.]+", "", h_tok).rstrip(";") if h_tok != "." else ""
            if parsed is None and rn and not _is_rest(h_tok):
                parsed = _roman_chord(h_tok, tonic)
            if parsed is not None:
                inv = _INVERSION.get(rn[-1:], 0) if rn else 0
                chords.append([t, None if d is None else t + d, *parsed, rn, inv])

        s_tok = get(stamp)
        if s_tok not in (".", ""):
            try:
                beat_times.append((float(t), float(s_tok)))
            except ValueError:
                pass

        if tb:
            t += Fraction(4, tb)
        else:
            pending = [e for e in ends.values() if e > t]
            t = min(pending) if pending else t

    end = t
    for ev in notes + chords:
        if ev[1] is None:
            ev[1] = end
    keys_t = tuple(KeyRegion(float(o), tonic, scale) for o, tonic, scale in keys)
    meters_t = tuple(
        MeterRegion(float(o), float(q) if q.denominator != 1 else int(q), 4)
        for o, q in meters
    ) or (MeterRegion(0, 4, 4),)
    bounds = [o for o, _ in section_starts[1:]] + [end]
    sections = tuple(
        Section(float(o), float(e), label)
        for (o, label), e in zip(section_starts, bounds)
    )
    return LeadSheet(
        notes=tuple(Note(float(o), float(e), p) for o, e, p in notes if e > o),
        chords=tuple(
            Chord(
                float(o),
                float(e),
                root_pc=r,
                pcs=pcs,
                bass_pc=b,
                source_rn=rn,
                inversion=inv,
            )
            for o, e, r, pcs, b, rn, inv in chords
            if e > o
        ),
        keys=keys_t,
        meters=meters_t,
        sections=sections,
        beat_times=tuple(beat_times),
        meta=meta,
    )
