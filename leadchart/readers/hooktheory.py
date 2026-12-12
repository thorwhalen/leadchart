"""Read a Hooktheory TheoryTab segment (Sheet Sage release) into a :class:`LeadSheet`.

The input is one segment record as ``scoreseek``'s ``HooktheorySource.fetch`` writes
it (a dict, or the path of its ``.hooktheory.json``): the raw functional annotation
(``json``, ``meta``) and the simplified one (``annotations``, ``alignment``).

* Pitches come from the simplified annotation, where the dataset's authors resolved
  every scale degree and chord function to pitch classes (key = tonic + scale steps,
  chord = root + stacked intervals + inversion). Its octaves are relative, so MIDI
  numbers are nominal (``meta["pitch_octave"] = "nominal"``, octave 0 = C4).
* The raw annotation adds what the simplified one drops: the section label, applied
  (secondary) chords, borrowed chords, stated extensions; chords are matched in order.
* With the raw annotation alone, melody and chords are derived from its scale
  degrees (octaves counted from the tonic, as the format does), applied chords built in
  the major scale of their target, suspensions, added and omitted tones applied.

Times are beats from 0 (the raw format counts from 1). Meters are as the source states
them (the raw ``beatUnit`` 1 is a quarter note).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Optional, Sequence, Tuple, Union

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
    stacking_order,
)

KIND = "hooktheory_json"
_BASE_PITCH = 60  # octave 0 -> C4


def _load(record: Union[dict, str, Path]) -> dict:
    if isinstance(record, dict):
        return record
    return json.loads(Path(record).read_text(encoding="utf-8"))


def _stack(intervals: Sequence[int]) -> Tuple[int, ...]:
    """``[4, 3]`` -> ``(0, 4, 7)``: stacked intervals to semitones above the root."""
    out, acc = [0], 0
    for step in intervals:
        acc += step
        out.append(acc)
    return tuple(p % 12 for p in out)


def _diatonic(
    scale: Sequence[int], degree: int, size: int
) -> Tuple[int, Tuple[int, ...]]:
    """Root offset and tones of the diatonic chord of ``size`` notes on ``degree`` (1-7)."""
    n = len(scale)
    root = scale[(degree - 1) % n]
    tones = tuple(
        (scale[(degree - 1 + 2 * i) % n] - root) % 12 for i in range(max(size, 3))
    )
    return root, tones


_CHORD_SIZE = {5: 3, 7: 4, 9: 5, 11: 6, 13: 7}


def _raw_scale(name_or_list, default: Sequence[int]) -> Optional[Tuple[int, ...]]:
    """A raw ``borrowed`` value (mode name, or seven semitone offsets) as a scale."""
    if not name_or_list:
        return None
    if isinstance(name_or_list, list):
        return tuple(p % 12 for p in name_or_list)
    try:
        return theory.scale_named(name_or_list)
    except KeyError:
        return None


def _functional(raw_chord: dict, scale: Sequence[int]) -> dict:
    """The functional extras of a raw chord: applied target, borrowed scale, extensions."""
    extras = {}
    applied = raw_chord.get("applied") or 0
    if applied:
        own = _raw_scale(raw_chord.get("borrowed"), scale)
        own = own if own and len(own) == 7 else scale
        t_root, t_tones = _diatonic(own, raw_chord.get("root", 1), 3)
        extras["applied"] = theory.roman_numeral(t_root, t_tones)
    borrowed = raw_chord.get("borrowed")
    if borrowed:
        extras["borrowed"] = (
            theory.canonical_scale_name(borrowed)
            if isinstance(borrowed, str) and _raw_scale(borrowed, ())
            else json.dumps(borrowed)
        )
    ext = [str(a) for a in raw_chord.get("adds") or ()]
    ext += [str(a) for a in raw_chord.get("alterations") or ()]
    ext += [f"sus{s}" for s in raw_chord.get("suspensions") or ()]
    if ext:
        extras["extensions"] = tuple(ext)
    return extras


def _meter(onset: float, beats: float, beat_unit: int = 4) -> MeterRegion:
    """The source's meter as stated; compound (pulse 3) only when it says eighths."""
    if beat_unit == 8 and beats in (6, 9, 12):
        return MeterRegion(onset, beats, 8, pulse=3)
    return MeterRegion(onset, beats, beat_unit)


def _modified(tones: Sequence[int], c: dict) -> Tuple[int, ...]:
    """Apply a raw chord's suspensions, added and omitted tones (semitones above root)."""
    t = list(tones)
    sus = c.get("suspensions") or ()
    if sus:
        t = [x for x in t if x not in (3, 4)] + [
            {2: 2, 4: 5}[s] for s in sus if s in (2, 4)
        ]
    for a in c.get("adds") or ():
        step = {2: 2, 4: 5, 6: 9, 9: 2, 11: 5, 13: 9}.get(int(a))
        if step is not None:
            t.append(step)
    for alt in c.get("alterations") or ():
        alt = str(alt)
        moves = {"b5": (7, 6), "#5": (7, 8)}
        if alt in moves:
            t = [moves[alt][1] if x == moves[alt][0] else x for x in t]
        elif alt in ("b9", "#9", "#11", "b13"):
            t.append({"b9": 1, "#9": 3, "#11": 6, "b13": 8}[alt])
    for o in c.get("omits") or ():
        t = [x for x in t if x not in {3: (3, 4), 5: (6, 7, 8)}.get(int(o), ())]
    out = []
    for x in t:
        if x % 12 not in out:
            out.append(x % 12)
    return tuple(out)


def _sections(rec: dict, end: float) -> Tuple[Section, ...]:
    raw = (rec.get("json") or {}).get("sections") or []
    label = (rec.get("meta") or {}).get("section") or ""
    if raw:
        starts = [
            (max(float(s.get("beat", 1)) - 1, 0.0), s.get("name", "")) for s in raw
        ]
        bounds = [b for b, _ in starts[1:]] + [end]
        return tuple(Section(b, e, n) for (b, n), e in zip(starts, bounds))
    return (Section(0.0, end, label),) if label else ()


def _alignment(rec: dict) -> Tuple[Tuple[float, float], ...]:
    al = rec.get("alignment") or {}
    best = al.get("refined") or al.get("user") or {}
    return tuple(
        zip(map(float, best.get("beats", ())), map(float, best.get("times", ())))
    )


def _meta(rec: dict) -> dict:
    meta = rec.get("meta") or {}
    return {
        "source": "hooktheory",
        "id": rec.get("id", ""),
        "title": meta.get("song", ""),
        "artist": meta.get("artist", ""),
        "section": meta.get("section", ""),
        "youtube_id": (rec.get("youtube") or {}).get("id", ""),
        "license": "CC BY-NC-SA 3.0",
        "pitch_octave": "nominal",
    }


def from_simplified(rec: dict) -> LeadSheet:
    """A lead sheet from a record that has the simplified ``annotations``."""
    ann = rec["annotations"]
    keys = tuple(
        KeyRegion(
            float(k["beat"]),
            k["tonic_pitch_class"] % 12,
            Scale.from_steps(k["scale_degree_intervals"]),
        )
        for k in ann.get("keys") or ()
    )
    meters = tuple(
        _meter(float(m["beat"]), m["beats_per_bar"], m.get("beat_unit", 4))
        for m in ann.get("meters") or ()
    ) or (MeterRegion(0.0, 4, 4),)
    notes = tuple(
        Note(
            float(n["onset"]),
            float(n["offset"]),
            _BASE_PITCH + 12 * n["octave"] + n["pitch_class"],
        )
        for n in ann.get("melody") or ()
    )
    raw_chords = [
        c for c in (rec.get("json") or {}).get("chords") or () if not c.get("isRest")
    ]
    harmony = ann.get("harmony") or ()
    matched = len(raw_chords) == len(harmony)
    chords = []
    for i, h in enumerate(harmony):
        onset = float(h["onset"])
        key = next(
            (k for k in reversed(keys) if k.onset <= onset), keys[0] if keys else None
        )
        extras = (
            _functional(raw_chords[i], key.scale.pcs)
            if matched and key is not None
            else {}
        )
        stack = _stack(h["root_position_intervals"])
        inv = h.get("inversion", 0)
        root = h["root_pitch_class"] % 12
        chords.append(
            Chord(
                onset,
                float(h["offset"]),
                root_pc=root,
                pcs=stack,
                inversion=inv,
                bass_pc=(root + stack[inv % len(stack)]) % 12,
                **extras,
            )
        )
    end = max([n.offset for n in notes] + [c.offset for c in chords] + [0.0])
    meta = _meta(rec)
    meta["chords_matched_to_raw"] = matched
    return LeadSheet(
        notes=notes,
        chords=tuple(chords),
        keys=keys,
        meters=meters,
        sections=_sections(rec, end),
        beat_times=_alignment(rec),
        meta=meta,
    )


def _sd_to_semis(sd: str, scale: Sequence[int]) -> Optional[int]:
    """A raw scale degree (``"5"``, ``"b7"``, ``"#4"``) to semitones above the tonic."""
    if not sd or not sd.lstrip("b#").isdigit():
        return None
    shift = sd.count("#") - sd.count("b")
    degree = int(sd.lstrip("b#")) - 1
    return scale[degree % len(scale)] + 12 * (degree // len(scale)) + shift


def from_raw(rec: dict) -> LeadSheet:
    """A lead sheet from the raw functional annotation alone."""
    music = rec.get("json") or {}
    raw_keys = music.get("keys") or [{"beat": 1, "scale": "major", "tonic": "C"}]
    keys = tuple(
        KeyRegion(
            float(k.get("beat") or 1) - 1,
            pitch_class(k.get("tonic", "C")),
            Scale.named(k.get("scale", "major")),
        )
        for k in raw_keys
    )

    def key_at(beat):
        return next((k for k in reversed(keys) if k.onset <= beat), keys[0])

    notes = []
    for n in music.get("notes") or ():
        if n.get("isRest") or n.get("beat") is None or not n.get("duration"):
            continue
        onset = float(n["beat"]) - 1
        k = key_at(onset)
        semis = _sd_to_semis(str(n.get("sd", "")), k.scale.pcs)
        if semis is None:
            continue
        pitch = _BASE_PITCH + 12 * (n.get("octave") or 0) + k.tonic_pc + semis
        notes.append(Note(onset, onset + float(n["duration"]), pitch))
    chords, skipped = [], 0
    for c in music.get("chords") or ():
        if c.get("isRest") or c.get("beat") is None or not c.get("duration"):
            continue
        onset = float(c["beat"]) - 1
        k = key_at(onset)
        scale = _raw_scale(c.get("borrowed"), k.scale.pcs) or k.scale.pcs
        if len(scale) != 7:
            skipped += 1
            continue
        size = _CHORD_SIZE.get(c.get("type", 5), 3)
        applied = c.get("applied") or 0
        if applied:  # built in the major scale of the target degree
            target, _ = _diatonic(scale, c.get("root", 1), 3)
            offset, tones = _diatonic(theory.MAJOR, applied, size)
            root = target + offset
        else:
            root, tones = _diatonic(scale, c.get("root", 1), size)
        tones = _modified(tones[:size], c)
        inv = c.get("inversion") or 0
        root_pc = (k.tonic_pc + root) % 12
        chords.append(
            Chord(
                onset,
                onset + float(c["duration"]),
                root_pc=root_pc,
                pcs=tones,
                inversion=inv,
                bass_pc=(root_pc + stacking_order(tones)[inv % len(tones)]) % 12,
                **_functional(c, k.scale.pcs),
            )
        )
    meters = tuple(
        _meter(float(m.get("beat") or 1) - 1, m.get("numBeats", 4))
        for m in music.get("meters") or ()
    ) or (MeterRegion(0.0, 4, 4),)
    end = max([n.offset for n in notes] + [c.offset for c in chords] + [0.0])
    meta = _meta(rec)
    meta["skipped_chords"] = skipped
    return LeadSheet(
        notes=tuple(notes),
        chords=tuple(chords),
        keys=keys,
        meters=meters,
        sections=_sections(rec, end),
        beat_times=_alignment(rec),
        meta=meta,
    )


def read(record: Union[dict, str, Path]) -> LeadSheet:
    """A lead sheet from a Hooktheory segment record (dict or ``.hooktheory.json`` path)."""
    rec = _load(record)
    if rec.get("annotations"):
        return from_simplified(rec)
    if rec.get("json"):
        return from_raw(rec)
    raise ValueError("not a Hooktheory segment record (no 'annotations' or 'json')")
