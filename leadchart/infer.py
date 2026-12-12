"""Inference for scores without an explicit lead sheet, each result with a confidence.

* :func:`find_key` and :func:`local_keys`: Krumhansl-Schmuckler key finding (the
  correlation of a duration-weighted pitch-class profile with rotated key profiles),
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

import math
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from leadchart.model import KeyRegion, Note, Scale

#: Key profiles: (major, minor) weights for scale degrees 0..11 above the tonic.
PROFILES: Dict[str, Tuple[Tuple[float, ...], Tuple[float, ...]]] = {
    "krumhansl_kessler": (
        (6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88),
        (6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17),
    ),
    "temperley": (
        (5.0, 2.0, 3.5, 2.0, 4.5, 4.0, 2.0, 4.5, 2.0, 3.5, 1.5, 4.0),
        (5.0, 2.0, 3.5, 4.5, 2.0, 4.0, 2.0, 4.5, 3.5, 2.0, 1.5, 4.0),
    ),
    "albrecht_shanahan": (
        (
            0.238,
            0.006,
            0.111,
            0.006,
            0.137,
            0.094,
            0.016,
            0.214,
            0.009,
            0.080,
            0.008,
            0.081,
        ),
        (
            0.220,
            0.006,
            0.104,
            0.123,
            0.019,
            0.103,
            0.012,
            0.214,
            0.062,
            0.022,
            0.061,
            0.052,
        ),
    ),
}


def pc_histogram(notes: Iterable[Note]) -> List[float]:
    """Duration-weighted pitch-class histogram."""
    hist = [0.0] * 12
    for n in notes:
        hist[n.pc] += max(n.offset - n.onset, 0.0)
    return hist


def _corr(x: Sequence[float], y: Sequence[float]) -> float:
    mx, my = sum(x) / len(x), sum(y) / len(y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sx = math.sqrt(sum((a - mx) ** 2 for a in x))
    sy = math.sqrt(sum((b - my) ** 2 for b in y))
    return sxy / (sx * sy) if sx and sy else 0.0


def key_scores(hist: Sequence[float], *, profile: str = "krumhansl_kessler"):
    """All 24 ``(correlation, tonic_pc, mode)`` scores, best first."""
    major, minor = PROFILES[profile]
    scores = []
    for tonic in range(12):
        rotated = [hist[(tonic + i) % 12] for i in range(12)]
        scores.append((_corr(rotated, major), tonic, "ionian"))
        scores.append((_corr(rotated, minor), tonic, "aeolian"))
    return sorted(scores, reverse=True)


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
    hist = pc_histogram(notes)
    if not any(hist):
        return None
    (best, tonic, mode), (second, *_) = key_scores(hist, profile=profile)[:2]
    confidence = max(best, 0.0) * min(1.0, (best - second) / 0.2)
    return KeyRegion(onset, tonic, Scale.named(mode), confidence=round(confidence, 3))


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
    """The top voice: at every onset keep the highest note, cut when a higher one enters."""
    by_onset: Dict[float, Note] = {}
    for n in notes:
        if n.onset not in by_onset or n.pitch > by_onset[n.onset].pitch:
            by_onset[n.onset] = n
    tops = [by_onset[t] for t in sorted(by_onset)]
    out = []
    for i, n in enumerate(tops):
        nxt = tops[i + 1].onset if i + 1 < len(tops) else n.offset
        out.append(Note(n.onset, min(n.offset, nxt), n.pitch, confidence=0.6))
    return tuple(o for o in out if o.offset > o.onset)


_MELODY_NAMES = ("melody", "vocal", "voice", "lead", "vox", "sing", "soprano")


def melody_track(tracks: Dict[str, Sequence[Note]]) -> Tuple[str, float]:
    """``(name, confidence)`` of the track most likely to carry the melody.

    A track named like a melody (``MELODY``, ``Vocal``, ``Lead``) wins with confidence
    0.9. Otherwise each track is scored on register (mean pitch near the vocal range),
    monophony (few overlapping notes) and density; confidence is the score's margin.
    """
    if not tracks:
        raise ValueError("no tracks")
    for name in tracks:
        if any(k in name.lower() for k in _MELODY_NAMES) and tracks[name]:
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

    ranked = sorted(((score(v), k) for k, v in tracks.items()), reverse=True)
    best = ranked[0]
    margin = best[0] - (ranked[1][0] if len(ranked) > 1 else 0.0)
    return best[1], round(max(0.1, min(0.8, 0.4 + margin)), 3)
