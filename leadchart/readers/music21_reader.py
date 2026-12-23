"""Read any score music21 reads (MusicXML/MXL, ABC, MIDI, RomanText, kern) into a lead sheet.

Needs the ``music21`` extra (``pip install leadchart[music21]``).

* **Chords**: the score's chord symbols (MusicXML ``<harmony>``, ABC ``"Am"``) when it
  has them (confidence 1.0); a RomanText analysis's numerals (1.0); otherwise a
  harmonic reduction: ``chordify`` the score, keep one chord per bar-beat change, and
  label it (confidence 0.5).
* **Melody**: the skyline (:func:`leadchart.infer.skyline`) of the part named like a
  melody, else of the likeliest one (:func:`leadchart.infer.melody_track`): a part that a
  piano accompanies goes before the piano, and an upper staff before the lower ones.
* **Key**: the score's key signature or key, else Krumhansl-Schmuckler on the melody
  and chords (:func:`leadchart.infer.find_key`).

Times are music21 offsets (quarter notes).
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Union

from leadchart import infer
from leadchart.model import Chord, KeyRegion, LeadSheet, MeterRegion, Note, Scale

KIND = "music21_score"


def _m21():
    try:
        import music21  # noqa: F401
    except ImportError as e:  # pragma: no cover - depends on the environment
        raise ImportError(
            "Reading this format needs music21: pip install 'leadchart[music21]'"
        ) from e
    return music21


def parse(source: Union[str, Path], **kwargs):
    """Parse a file path (or music21-parsable text) into a music21 Score."""
    return _m21().converter.parse(str(source), **kwargs)


def _notes(part) -> List[Note]:
    out = []
    for n in part.flatten().notes:
        start = float(n.getOffsetInHierarchy(part))
        end = start + float(n.quarterLength)
        pitches = [n.pitch] if hasattr(n, "pitch") else list(n.pitches)
        if end > start and pitches:
            out.append(Note(start, end, max(p.midi for p in pitches)))
    return out


def _tracks(parts) -> Dict[str, List[Note]]:
    """The notes of each part under its name. The second part of a name (the lower staff
    of a piano) is ``"Piano (2)"``."""
    tracks: Dict[str, List[Note]] = {}
    for i, p in enumerate(parts):
        # a Score or Stream that is read as one part has no partName
        name = unique = str(getattr(p, "partName", None) or p.id or f"part{i}")
        n = 1
        while unique in tracks:
            n += 1
            unique = f"{name} ({n})"
        tracks[unique] = _notes(p)
    return tracks


def _melody_candidates(parts, tracks: Dict[str, List[Note]]) -> Dict[str, List[Note]]:
    """The tracks to look for the melody in; ``tracks`` are those of ``parts``, in order.

    A part named like a melody, else the parts that a piano or organ accompanies, else
    every part, but of the staves of one instrument only the upper one. A part that is
    not above the lowest staff (a bass) is not taken for an accompanied one.
    """
    played = [
        (p, name, notes) for p, (name, notes) in zip(parts, tracks.items()) if notes
    ]
    named = {k: v for _, k, v in played if infer.named_like_a_melody(k)}
    if named:
        return named

    def height(notes):
        return sum(n.pitch for n in notes) / len(notes)

    staff = _m21().stream.PartStaff
    lowest = min(
        (height(v) for p, _, v in played if isinstance(p, staff)), default=None
    )
    if lowest is not None:
        solo = {
            k: v
            for p, k, v in played
            if not isinstance(p, staff) and height(v) > lowest
        }
        if solo:
            return solo
    upper: Dict[str, tuple] = {}
    for p, k, v in played:  # the staves of part P1 are "P1-Staff1", "P1-Staff2"
        # two parts that are no staves are two instruments, also with one id
        key = str(p.id).rsplit("-Staff", 1)[0] if isinstance(p, staff) else k
        upper.setdefault(key, (k, v))
    return dict(upper.values())


def _chord(c, start, end, *, confidence, symbol="", source_rn="") -> Chord:
    root = c.root()
    pcs = tuple(sorted({(p.pitchClass - root.pitchClass) % 12 for p in c.pitches}))
    bass = c.bass().pitchClass if c.bass() is not None else None
    inversion = c.inversion() if c.inversion() is not None and len(pcs) >= 3 else 0
    return Chord(
        start,
        end,
        root_pc=root.pitchClass,
        pcs=pcs,
        inversion=inversion if inversion is not None else 0,
        bass_pc=bass,
        symbol=symbol,
        source_rn=source_rn,
        confidence=confidence,
    )


def _with_ends(starts_and_chords, end):
    items = sorted(starts_and_chords, key=lambda x: x[0])
    out = []
    for i, (start, make) in enumerate(items):
        stop = items[i + 1][0] if i + 1 < len(items) else end
        if stop > start:
            out.append(make(start, stop))
    return out


def from_score(score, *, meta: dict = None) -> LeadSheet:
    """A lead sheet from a music21 Score (or Stream)."""
    m21 = _m21()
    flat = score.flatten()
    end = float(score.highestTime)

    # chords: symbols, else RomanText numerals, else a harmonic reduction
    symbols = list(flat.getElementsByClass(m21.harmony.ChordSymbol))
    numerals = list(flat.getElementsByClass(m21.roman.RomanNumeral))
    if symbols:
        chords = _with_ends(
            [
                (
                    float(s.getOffsetInHierarchy(score)),
                    lambda a, b, s=s: _chord(s, a, b, confidence=1.0, symbol=s.figure),
                )
                for s in symbols
                if s.pitches
            ],
            end,
        )
    elif numerals:
        chords = _with_ends(
            [
                (
                    float(r.getOffsetInHierarchy(score)),
                    lambda a, b, r=r: _chord(
                        r, a, b, confidence=1.0, source_rn=r.figure
                    ),
                )
                for r in numerals
            ],
            end,
        )
    else:
        reduced = score.chordify().flatten().getElementsByClass(m21.chord.Chord)
        merged, last = [], None
        for c in reduced:
            key = tuple(sorted({p.pitchClass for p in c.pitches}))
            if key and key != last:
                merged.append(c)
                last = key
        chords = _with_ends(
            [
                (float(c.offset), lambda a, b, c=c: _chord(c, a, b, confidence=0.5))
                for c in merged
            ],
            end,
        )

    # melody
    parts = list(getattr(score, "parts", [])) or [score]
    all_tracks = _tracks(parts)
    tracks = {k: v for k, v in all_tracks.items() if v}
    if not tracks:
        notes: tuple = ()
        melody_conf = 0.0
    else:
        name, melody_conf = infer.melody_track(_melody_candidates(parts, all_tracks))
        notes = tuple(
            Note(n.onset, n.offset, n.pitch, confidence=melody_conf)
            for n in infer.skyline(tracks[name])
        )

    # key
    keys = []
    for k in flat.getElementsByClass(m21.key.Key):
        mode = "aeolian" if k.mode == "minor" else "ionian"
        keys.append(
            KeyRegion(
                float(k.getOffsetInHierarchy(score)),
                k.tonic.pitchClass,
                Scale.named(mode),
            )
        )
    everything = [n for v in tracks.values() for n in v]
    if not keys:
        found = infer.find_key(
            everything or [Note(c.onset, c.offset, 60 + c.root_pc) for c in chords]
        )
        for ks in flat.getElementsByClass(m21.key.KeySignature):
            major = ks.asKey("major").tonic.pitchClass
            if found is not None and found.tonic_pc in (major, (major + 9) % 12):
                keys.append(found)  # the signature's major or its relative minor
            else:
                keys.append(KeyRegion(0.0, major, Scale.named("major"), confidence=0.5))
            break
        else:
            if found is not None:
                keys.append(found)

    meters = tuple(
        MeterRegion(
            float(ts.getOffsetInHierarchy(score)), float(ts.barDuration.quarterLength)
        )
        for ts in flat.getElementsByClass(m21.meter.TimeSignature)
    ) or (MeterRegion(0.0, 4, 4),)
    return LeadSheet(
        notes=notes,
        chords=tuple(chords),
        keys=tuple(keys),
        meters=meters,
        meta={"source": "music21", **(meta or {})},
    )


def read(source: Union[str, Path], **kwargs) -> LeadSheet:
    """A lead sheet from a file music21 can parse (MusicXML, ABC, MIDI, RomanText, kern)."""
    return from_score(parse(source, **kwargs), meta={"id": Path(str(source)).name})
