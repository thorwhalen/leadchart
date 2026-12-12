"""The lead-sheet model: key regions, meter, sections, chords and melody, beat-timed.

A :class:`LeadSheet` is the hub every format is cast to and from. Times are in
**beats** of the source's beat unit (``MeterRegion.beat_unit``: quarters for Humdrum
and music21, the counted beat for Hooktheory), from 0 at the start of the excerpt; :meth:`LeadSheet.bar_beat` gives the bar/beat view and
:meth:`LeadSheet.seconds` the audio time when the source carries an alignment.

Pitch content is absolute (pitch classes and MIDI numbers); functional labels
(scale degree, Roman numeral, chord-tone role) are *views* computed from the local
key with :mod:`leadchart.theory`, so a source's own labels are kept beside them
(``Chord.source_rn``) rather than trusted as the truth. Every event carries a
``confidence`` (1.0 for an annotated value, lower for an inferred one).

>>> sheet = LeadSheet(
...     keys=(KeyRegion(0, tonic_pc=0, scale=Scale.named("major")),),
...     chords=(Chord(0, 4, root_pc=5, pcs=(0, 4, 7)),),
...     notes=(Note(0, 1, pitch=69),),
... )
>>> sheet.scale_degree(sheet.notes[0]), sheet.roman(sheet.chords[0])
('6', 'IV')
>>> LeadSheet.from_dict(sheet.to_dict()) == sheet
True
"""

from __future__ import annotations

import bisect
import math
from dataclasses import asdict, dataclass, field, fields
from typing import Optional, Sequence, Tuple

from leadchart import theory

PITCH_NAMES = ("C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B")
_NAME_TO_PC = {
    **{n: i for i, n in enumerate(PITCH_NAMES)},
    **{
        "Db": 1,
        "D#": 3,
        "E#": 5,
        "Fb": 4,
        "Gb": 6,
        "G#": 8,
        "A#": 10,
        "B#": 0,
        "Cb": 11,
    },
}


def pitch_class(name: str) -> int:
    """``"F#"`` -> 6 (also ``Gb``, ``E#``, ``Cb``...)."""
    try:
        return _NAME_TO_PC[name.strip()[:1].upper() + name.strip()[1:]]
    except KeyError:
        raise ValueError(f"Not a pitch name: {name!r}") from None


@dataclass(frozen=True)
class Scale:
    """A scale: its semitone offsets above the tonic, and a name when it is a known one."""

    pcs: Tuple[int, ...]
    name: str = ""

    @classmethod
    def named(cls, name: str) -> "Scale":
        """A registry scale by name (``"major"``, ``"dorian"``, ``"harmonicMinor"``...)."""
        canonical = theory.canonical_scale_name(name)
        return cls(theory.SCALES[canonical], canonical)

    @classmethod
    def from_steps(cls, steps: Sequence[int]) -> "Scale":
        """From successive intervals (``[2, 2, 1, 2, 2, 2]`` is major)."""
        pcs, acc = [0], 0
        for step in steps:
            acc += step
            pcs.append(acc % 12)
        pcs_t = tuple(pcs)
        return cls(pcs_t, theory.scale_name_of(pcs_t))


@dataclass(frozen=True)
class KeyRegion:
    """From ``onset`` on, the tonic is ``tonic_pc`` and the scale is ``scale``.

    ``mode_source`` says where the scale came from: ``"annotated"`` (the source states
    it), ``"inferred"`` (the source names only the tonic; the scale was inferred, with
    ``confidence``) or ``"default"`` (assumed major).
    """

    onset: float
    tonic_pc: int
    scale: Scale
    confidence: float = 1.0
    mode_source: str = "annotated"


@dataclass(frozen=True)
class MeterRegion:
    """From ``onset`` on, bars have ``beats_per_bar`` beats of ``beat_unit`` (4 = quarter).

    ``pulse`` is the felt beat in beats: 1 in simple meters, 3 in 6/8 counted in
    eighths, 1.5 in 6/8 counted in quarters. Metric position is measured in pulses.
    """

    onset: float
    beats_per_bar: float
    beat_unit: int = 4
    pulse: float = 1.0


@dataclass(frozen=True)
class Section:
    """A labelled span: ``Verse``, ``Chorus``... as the source names it."""

    onset: float
    offset: float
    label: str


@dataclass(frozen=True)
class Chord:
    """A chord: absolute root, tones as semitones above the root, bass, and provenance.

    Attributes:
        root_pc: The root's pitch class.
        pcs: Chord tones as semitones above the root, root position (``(0, 4, 7, 10)``).
        inversion: 0 root position, 1 first inversion...
        bass_pc: The sounding bass (``None``: implied by ``inversion``).
        symbol: The source's chord symbol, if any (``"G7/B"``).
        source_rn: The source's own Roman numeral, if any.
        applied: For an applied (secondary) chord, the numeral it tonicises (``"V"``).
        borrowed: The scale the chord is borrowed from, if the source says.
        extensions: Stated extensions and alterations (``("9",)``, ``("b13",)``).
    """

    onset: float
    offset: float
    root_pc: int
    pcs: Tuple[int, ...]
    inversion: int = 0
    bass_pc: Optional[int] = None
    symbol: str = ""
    source_rn: str = ""
    applied: str = ""
    borrowed: str = ""
    extensions: Tuple[str, ...] = ()
    confidence: float = 1.0

    @property
    def bass(self) -> int:
        """The bass pitch class (from ``bass_pc`` or the inversion)."""
        if self.bass_pc is not None:
            return self.bass_pc
        ordered = stacking_order(self.pcs)
        return (self.root_pc + ordered[self.inversion % len(ordered)]) % 12


def stacking_order(pcs: Sequence[int]) -> Tuple[int, ...]:
    """Chord tones in thirds order (root, third, fifth, seventh, then the rest).

    The inversion counts along this order, so an add9 in first inversion has its
    third in the bass, not its ninth.

    >>> stacking_order((0, 2, 4, 7)), stacking_order((0, 5, 7, 10)), stacking_order((0, 7, 10))
    ((0, 4, 7, 2), (0, 5, 7, 10), (0, 7, 10))
    """
    t = {p % 12 for p in pcs}
    has_third = bool(t & {3, 4})
    rank = {0: 0, 3: 1, 4: 1, 6: 2, 7: 2, 8: 2, 10: 3, 11: 3}
    if not has_third:
        rank.update({2: 1, 5: 1})  # sus2/sus4: the suspended tone stands for the third
    if 9 in t and 10 not in t and 11 not in t:
        rank[9] = 3  # a sixth or a diminished seventh
    return tuple(sorted(t, key=lambda p: (rank.get(p, 4), p)))


@dataclass(frozen=True)
class Note:
    """A melody note. ``pitch`` is a MIDI number (its octave may be nominal, see meta)."""

    onset: float
    offset: float
    pitch: int
    confidence: float = 1.0

    @property
    def pc(self) -> int:
        """The note's pitch class."""
        return self.pitch % 12


def _starts(events) -> list:
    return [e.onset for e in events]


@dataclass(frozen=True)
class LeadSheet:
    """A lead sheet: everything beat-timed, sorted by onset.

    Attributes:
        notes: The melody.
        chords: The harmony.
        keys: Key regions (local keys); the first applies from the start.
        meters: Meter regions.
        sections: Labelled spans.
        beat_times: ``(beat, seconds)`` anchors of an audio alignment, if any.
        meta: Provenance and anything else: ``title``, ``artist``, ``source``, ``id``,
            ``license``, ``section``, ``youtube_id``, ``pitch_octave`` (``"nominal"``
            when the source only has relative octaves)...
    """

    notes: Tuple[Note, ...] = ()
    chords: Tuple[Chord, ...] = ()
    keys: Tuple[KeyRegion, ...] = ()
    meters: Tuple[MeterRegion, ...] = (MeterRegion(0, 4, 4),)
    sections: Tuple[Section, ...] = ()
    beat_times: Tuple[Tuple[float, float], ...] = ()
    meta: dict = field(default_factory=dict, compare=False, hash=False)

    # ------------------------------------------------------------ lookups

    def _at(self, events, t):
        i = bisect.bisect_right(_starts(events), t) - 1
        return events[i] if i >= 0 else None

    def key_at(self, t: float) -> Optional[KeyRegion]:
        """The key region in force at beat ``t``."""
        return self._at(self.keys, t) or (self.keys[0] if self.keys else None)

    def chord_at(self, t: float) -> Optional[Chord]:
        """The chord sounding at beat ``t`` (``None`` between chords)."""
        c = self._at(self.chords, t)
        return c if c is not None and t < c.offset else None

    def section_at(self, t: float) -> Optional[Section]:
        """The section containing beat ``t``."""
        s = self._at(self.sections, t)
        return s if s is not None and t < s.offset else None

    def meter_at(self, t: float) -> MeterRegion:
        """The meter in force at beat ``t``."""
        return self._at(self.meters, t) or self.meters[0]

    def bar_beat(self, t: float) -> Tuple[int, float]:
        """``(bar, beat in bar)``, both counted from 1, at beat ``t``."""
        bar, last = 1, None
        for m in self.meters:
            if m.onset > t:
                break
            if last is not None:  # a change mid-bar starts a new bar
                bar += math.ceil((m.onset - last.onset) / last.beats_per_bar - 1e-9)
            last = m
        if last is None:  # before the first barline: a pickup
            m = self.meters[0]
            return 0, (t - m.onset) % m.beats_per_bar + 1
        offset = t - last.onset
        return bar + int(offset // last.beats_per_bar), offset % last.beats_per_bar + 1

    def seconds(self, t: float) -> Optional[float]:
        """Audio time of beat ``t`` by linear interpolation of ``beat_times`` (or None)."""
        anchors = self.beat_times
        if len(anchors) < 2:
            return None
        beats = [b for b, _ in anchors]
        i = min(max(bisect.bisect_right(beats, t) - 1, 0), len(anchors) - 2)
        (b0, s0), (b1, s1) = anchors[i], anchors[i + 1]
        return s0 + (t - b0) * (s1 - s0) / (b1 - b0) if b1 != b0 else s0

    # ------------------------------------------------------------ functional views

    def scale_degree(
        self, note: Note, *, reference: Optional[Sequence[int]] = None
    ) -> str:
        """The note's scale-degree label in its local key (major-referenced by default)."""
        key = self.key_at(note.onset)
        if key is None:
            raise ValueError("this lead sheet has no key")
        ref = theory.MAJOR if reference is None else reference
        return theory.sd_label(note.pitch, tonic=key.tonic_pc, reference=ref)

    def roman(self, chord: Chord) -> str:
        """The chord's major-referenced Roman numeral in its local key."""
        key = self.key_at(chord.onset)
        if key is None:
            raise ValueError("this lead sheet has no key")
        root_semi = (chord.root_pc - key.tonic_pc) % 12
        if chord.applied:  # V7/V: the root counted from the target's root
            root_semi = (root_semi - theory.numeral_root(chord.applied)) % 12
        return theory.roman_numeral(
            root_semi,
            chord.pcs,
            inversion=chord.inversion,
            target=chord.applied or None,
        )

    # ------------------------------------------------------------ serialisation

    def to_dict(self) -> dict:
        """A JSON-ready dict (lists, numbers, strings)."""
        return {
            "notes": [asdict(n) for n in self.notes],
            "chords": [asdict(c) for c in self.chords],
            "keys": [asdict(k) for k in self.keys],
            "meters": [asdict(m) for m in self.meters],
            "sections": [asdict(s) for s in self.sections],
            "beat_times": [list(bt) for bt in self.beat_times],
            "meta": dict(self.meta),
        }

    @classmethod
    def from_dict(cls, d: dict) -> "LeadSheet":
        """Inverse of :meth:`to_dict`."""

        def build(kind, row):
            names = {f.name for f in fields(kind)}
            row = {k: v for k, v in row.items() if k in names}
            for k, v in row.items():
                if isinstance(v, list):
                    row[k] = tuple(v)
            if kind is KeyRegion:
                row["scale"] = Scale(tuple(row["scale"]["pcs"]), row["scale"]["name"])
            return kind(**row)

        return cls(
            notes=tuple(build(Note, r) for r in d.get("notes", ())),
            chords=tuple(build(Chord, r) for r in d.get("chords", ())),
            keys=tuple(build(KeyRegion, r) for r in d.get("keys", ())),
            meters=tuple(build(MeterRegion, r) for r in d.get("meters", ()))
            or (MeterRegion(0, 4, 4),),
            sections=tuple(build(Section, r) for r in d.get("sections", ())),
            beat_times=tuple(tuple(bt) for bt in d.get("beat_times", ())),
            meta=dict(d.get("meta", {})),
        )
