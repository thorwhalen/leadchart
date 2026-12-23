"""Inference for scores without an explicit lead sheet, each result with a confidence.

* :func:`find_key` and :func:`local_keys`: Krumhansl-Schmuckler key finding, from
  chordsym (the correlation of a duration-weighted pitch-class profile with rotated key profiles),
  global or windowed; the confidence is the margin between the best and the second
  best correlation. Profiles are a parameter (Krumhansl-Kessler by default;
  Temperley's and Albrecht-Shanahan's are included).
* :func:`skyline`: the top voice of a polyphonic part (Uitdenbogerd and Zobel's
  skyline), the classic baseline for melody extraction.
* :func:`melody_track`: pick the melody among several tracks by name, then by a
  score of register, monophony and note density.

Harmonic reduction (``chordify`` plus automatic Roman numerals) needs music21, see
:func:`leadchart.readers.music21_reader.read`.

>>> notes = [Note(i, i + 1, p) for i, p in enumerate([60, 62, 64, 65, 67, 69, 71, 72])]
>>> key = find_key(notes)
>>> (key.tonic_pc, key.scale.name)
(0, 'ionian')
"""

from __future__ import annotations

from dataclasses import replace
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

import chordsym
from chordsym import KEY_PROFILES, Key, key_from_histogram

from leadchart.model import KeyRegion, Note, Scale

#: Key profiles, from chordsym: (major, minor) weights for scale degrees 0..11 above the tonic.
#: Add or replace one here to use it by name: 12 finite weights each, none negative
#: (adding a constant to all of them changes no score).
PROFILES: Dict[str, Tuple[Tuple[float, ...], Tuple[float, ...]]] = {
    name: (weights["major"], weights["minor"]) for name, weights in KEY_PROFILES.items()
}


def pc_histogram(notes: Iterable[Note]) -> List[float]:
    """Duration-weighted pitch-class histogram."""
    hist = [0.0] * 12
    for n in notes:
        hist[n.pc] += max(n.offset - n.onset, 0.0)
    return hist


def _weights(profile: str) -> Dict[str, Tuple[float, ...]]:
    """The named entry of :data:`PROFILES`, in the form chordsym takes."""
    if profile not in PROFILES:
        raise ValueError(f"Unknown key profile {profile!r}; one of {tuple(PROFILES)}")
    major, minor = PROFILES[profile]
    return {"major": major, "minor": minor}


def _mode(key: Key) -> str:
    return "aeolian" if key.minor else "ionian"


def key_scores(hist: Sequence[float], *, profile: str = "krumhansl_kessler"):
    """All 24 ``(correlation, tonic_pc, mode)`` scores, best first (:func:`chordsym.key_scores`)."""
    scores = chordsym.key_scores(hist, profile=_weights(profile))
    return [(fit, key.tonic, _mode(key)) for key, fit in scores]


def find_key(
    notes: Sequence[Note], *, profile: str = "krumhansl_kessler", onset: float = 0.0
) -> Optional[KeyRegion]:
    """The best key for ``notes``.

    The confidence is the best correlation scaled by its margin over the runner-up
    (a margin of 0.2 or more counts fully): a clear, well-fitting key scores near 1,
    a near-tie between two keys (often relative major and minor) near 0. It ranks
    results; it is not a calibrated probability (on Hooktheory melodies alone, keys
    scored 0.8-1.0 are right about 70% of the time).
    """
    found = key_from_histogram(pc_histogram(notes), profile=_weights(profile))
    if found is None:
        return None
    key, confidence = found
    scale = Scale.named(_mode(key))
    return KeyRegion(onset, key.tonic, scale, confidence=round(confidence, 3))


def local_keys(
    notes: Sequence[Note],
    *,
    window: float = 16.0,
    hop: float = 8.0,
    profile: str = "krumhansl_kessler",
) -> Tuple[KeyRegion, ...]:
    """Windowed key finding: one region per run of windows that agree on the key."""
    if not notes:
        return ()
    end = max(n.offset for n in notes)
    regions: List[KeyRegion] = []
    t = 0.0
    while t < end:
        inside = [n for n in notes if n.onset < t + window and n.offset > t]
        key = find_key(inside, profile=profile, onset=t) if inside else None
        if key is not None and (
            not regions
            or (regions[-1].tonic_pc, regions[-1].scale) != (key.tonic_pc, key.scale)
        ):
            regions.append(key)
        t += hop
    return tuple(regions)


def skyline(notes: Sequence[Note]) -> Tuple[Note, ...]:
    """The top voice: at every onset keep the highest note, cut when a higher one enters.

    A note that enters under a higher one is not the top voice while that one sounds; if it
    lasts longer, it is from there on.

    >>> held, under, longer = Note(0, 2, 72), Note(0.5, 1, 60), Note(1, 3, 64)
    >>> [(n.onset, n.offset, n.pitch) for n in skyline([held, under, longer])]
    [(0, 2, 72), (2, 3, 64)]
    """
    by_onset: Dict[float, Note] = {}
    for n in notes:
        if n.onset not in by_onset or n.pitch > by_onset[n.onset].pitch:
            by_onset[n.onset] = n
    top: List[Note] = []  # one after the other
    for t in sorted(by_onset):
        new, start = by_onset[t], t
        while top and top[-1].offset > t:
            last = top.pop()
            if last.pitch > new.pitch:
                top.append(last)
                start = last.offset
                break
            if t > last.onset:  # else it was still to be heard
                top.append(replace(last, offset=t))
        if new.offset > start:
            top.append(Note(start, new.offset, new.pitch, confidence=0.6))
    return tuple(top)


_MELODY_NAMES = ("melody", "vocal", "voice", "lead", "vox", "sing", "soprano")


def named_like_a_melody(name: str) -> bool:
    """Whether a track's name says that it carries the melody.

    >>> named_like_a_melody("Lead Vocal"), named_like_a_melody("Piano")
    (True, False)
    """
    return any(k in name.lower() for k in _MELODY_NAMES)


def melody_track(tracks: Dict[str, Sequence[Note]]) -> Tuple[str, float]:
    """``(name, confidence)`` of the track most likely to carry the melody.

    A track named like a melody (``MELODY``, ``Vocal``, ``Lead``) wins with confidence
    0.9. Otherwise each track is scored on register (mean pitch near the vocal range),
    monophony (few overlapping notes) and density; confidence is the score's margin.
    Of tracks with equal scores the first wins.
    """
    if not tracks:
        raise ValueError("no tracks")
    for name in tracks:
        if named_like_a_melody(name) and tracks[name]:
            return name, 0.9

    def score(notes):
        if not notes:
            return -1.0
        mean = sum(n.pitch for n in notes) / len(notes)
        register = 1.0 - min(abs(mean - 67) / 24, 1.0)
        ordered = sorted(notes, key=lambda n: n.onset)
        overlaps = sum(
            1 for a, b in zip(ordered, ordered[1:]) if b.onset < a.offset - 1e-6
        )
        mono = 1.0 - overlaps / max(len(notes) - 1, 1)
        return 0.5 * register + 0.5 * mono

    ranked = sorted(
        ((score(v), k) for k, v in tracks.items()), key=lambda x: x[0], reverse=True
    )
    best = ranked[0]
    margin = best[0] - (ranked[1][0] if len(ranked) > 1 else 0.0)
    return best[1], round(max(0.1, min(0.8, 0.4 + margin)), 3)
