# leadchart.infer

Inference for scores without an explicit lead sheet, each result with a confidence.

* [`find_key()`](#leadchart.infer.find_key) and [`local_keys()`](#leadchart.infer.local_keys): Krumhansl-Schmuckler key finding, from
  chordsym (the correlation of a duration-weighted pitch-class profile with rotated key profiles),
  global or windowed; the confidence is the margin between the best and the second
  best correlation. Profiles are a parameter (Krumhansl-Kessler by default;
  Temperley’s and Albrecht-Shanahan’s are included).
* [`skyline()`](#leadchart.infer.skyline): the top voice of a polyphonic part (Uitdenbogerd and Zobel’s
  skyline), the classic baseline for melody extraction.
* [`melody_track()`](#leadchart.infer.melody_track): pick the melody among several tracks by name, then by a
  score of register, monophony and note density.

Harmonic reduction (`chordify` plus automatic Roman numerals) needs music21, see
[`leadchart.readers.music21_reader.read()`](leadchart.readers.music21_reader.html.md#leadchart.readers.music21_reader.read).

```pycon
>>> notes = [Note(i, i + 1, p) for i, p in enumerate([60, 62, 64, 65, 67, 69, 71, 72])]
>>> key = find_key(notes)
>>> (key.tonic_pc, key.scale.name)
(0, 'ionian')
```

### Module Attributes

| [`PROFILES`](#leadchart.infer.PROFILES)   | (major, minor) weights for scale degrees 0..11 above the tonic.   |
|-------------------------------------------------------------|-------------------------------------------------------------------|

### Functions

| [`find_key`](#leadchart.infer.find_key)(notes, \*[, profile, onset])         | The best key for `notes`.                                                            |
|------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------|
| [`key_scores`](#leadchart.infer.key_scores)(hist, \*[, profile])               | All 24 `(correlation, tonic_pc, mode)` scores, best first (`chordsym.key_scores()`). |
| [`local_keys`](#leadchart.infer.local_keys)(notes, \*[, window, hop, profile]) | Windowed key finding: one region per run of windows that agree on the key.           |
| [`melody_track`](#leadchart.infer.melody_track)(tracks)                          | `(name, confidence)` of the track most likely to carry the melody.                   |
| [`named_like_a_melody`](#leadchart.infer.named_like_a_melody)(name)                     | Whether a track's name says that it carries the melody.                              |
| [`pc_histogram`](#leadchart.infer.pc_histogram)(notes)                           | Duration-weighted pitch-class histogram.                                             |
| [`skyline`](#leadchart.infer.skyline)(notes)                                | The top voice: at every onset keep the highest note, cut when a higher one enters.   |

### leadchart.infer.PROFILES *: [Dict](https://docs.python.org/3/library/typing.html#typing.Dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Tuple](https://docs.python.org/3/library/typing.html#typing.Tuple)[[Tuple](https://docs.python.org/3/library/typing.html#typing.Tuple)[[float](https://docs.python.org/3/builtins/functions.html#float), ...], [Tuple](https://docs.python.org/3/library/typing.html#typing.Tuple)[[float](https://docs.python.org/3/builtins/functions.html#float), ...]]]* *= {'albrecht_shanahan': ((0.238, 0.006, 0.111, 0.006, 0.137, 0.094, 0.016, 0.214, 0.009, 0.08, 0.008, 0.081), (0.22, 0.006, 0.104, 0.123, 0.019, 0.103, 0.012, 0.214, 0.062, 0.022, 0.061, 0.052)), 'krumhansl_kessler': ((6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88), (6.33, 2.68, 3.52, 5.38, 2.6, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17)), 'temperley': ((5.0, 2.0, 3.5, 2.0, 4.5, 4.0, 2.0, 4.5, 2.0, 3.5, 1.5, 4.0), (5.0, 2.0, 3.5, 4.5, 2.0, 4.0, 2.0, 4.5, 3.5, 2.0, 1.5, 4.0))}*

(major, minor) weights for scale degrees 0..11 above the tonic.
Add or replace one here to use it by name: 12 finite weights each, none negative
(adding a constant to all of them changes no score).

* **Type:**
  Key profiles, from chordsym

### leadchart.infer.find_key(notes, `*`, profile='krumhansl_kessler', onset=0.0)

The best key for `notes`.

The confidence is the best correlation scaled by its margin over the runner-up
(a margin of 0.2 or more counts fully): a clear, well-fitting key scores near 1,
a near-tie between two keys (often relative major and minor) near 0. It ranks
results; it is not a calibrated probability (on Hooktheory melodies alone, keys
scored 0.8-1.0 are right about 70% of the time).

* **Return type:**
  [`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`KeyRegion`](leadchart.model.html.md#leadchart.model.KeyRegion)]

### leadchart.infer.key_scores(hist, `*`, profile='krumhansl_kessler')

All 24 `(correlation, tonic_pc, mode)` scores, best first (`chordsym.key_scores()`).

### leadchart.infer.local_keys(notes, `*`, window=16.0, hop=8.0, profile='krumhansl_kessler')

Windowed key finding: one region per run of windows that agree on the key.

* **Return type:**
  [`Tuple`](https://docs.python.org/3/library/typing.html#typing.Tuple)[[`KeyRegion`](leadchart.model.html.md#leadchart.model.KeyRegion), [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]

### leadchart.infer.melody_track(tracks)

`(name, confidence)` of the track most likely to carry the melody.

A track named like a melody (`MELODY`, `Vocal`, `Lead`) wins with confidence
0.9. Otherwise each track is scored on register (mean pitch near the vocal range),
monophony (few overlapping notes) and density; confidence is the score’s margin.
Of tracks with equal scores the first wins.

* **Return type:**
  [`Tuple`](https://docs.python.org/3/library/typing.html#typing.Tuple)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`float`](https://docs.python.org/3/builtins/functions.html#float)]

### leadchart.infer.named_like_a_melody(name)

Whether a track’s name says that it carries the melody.

```pycon
>>> named_like_a_melody("Lead Vocal"), named_like_a_melody("Piano")
(True, False)
```

* **Return type:**
  [`bool`](https://docs.python.org/3/builtins/functions.html#bool)

### leadchart.infer.pc_histogram(notes)

Duration-weighted pitch-class histogram.

* **Return type:**
  [`List`](https://docs.python.org/3/library/typing.html#typing.List)[[`float`](https://docs.python.org/3/builtins/functions.html#float)]

### leadchart.infer.skyline(notes)

The top voice: at every onset keep the highest note, cut when a higher one enters.

A note that enters under a higher one is not the top voice while that one sounds; if it
lasts longer, it is from there on.

```pycon
>>> held, under, longer = Note(0, 2, 72), Note(0.5, 1, 60), Note(1, 3, 64)
>>> [(n.onset, n.offset, n.pitch) for n in skyline([held, under, longer])]
[(0, 2, 72), (2, 3, 64)]
```

* **Return type:**
  [`Tuple`](https://docs.python.org/3/library/typing.html#typing.Tuple)[[`Note`](leadchart.model.html.md#leadchart.model.Note), [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]
