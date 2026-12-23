> built 2026-12-23 18:50 UTC from 16ecca2 (main) · leadchart 0.0.5. Details: build_info.json

# index.html.md

# leadchart

One **lead-sheet model** for melody-over-harmony analysis, and **format casts** to it.

```python
import leadchart as lc

sheet = lc.cast("TheBeatles_LetItBe_1970.hum")  # any supported format -> LeadSheet
n = sheet.notes[0]
sheet.scale_degree(n), sheet.roman(sheet.chord_at(n.onset)), sheet.bar_beat(n.onset)
# ('5', 'I', (4, 4.5))
```

A `LeadSheet` holds key regions (tonic + **any scale**), meter, sections, chords (root, tones, inversion, bass, applied/borrowed, extensions) and melody notes, all timed in beats, with a bar/beat view and an optional beat-to-seconds map for audio alignment. Functional labels (scale degree, Roman numeral, a note’s role over its chord) are views computed from the local key; a source’s own labels are kept beside them. Every event carries a `confidence`: 1.0 when annotated, lower when inferred.

## Install

```bash
pip install leadchart            # core: i2, chordsym, chordseq
pip install "leadchart[all]"     # + music21 (MusicXML, ABC, MIDI, RomanText, inference) and mido (MIDI writing)
```

## Formats

Casts are edges on an [`i2.castgraph`](https://github.com/i2mint/i2) `TransformationGraph`, with the lead sheet as the hub; `lc.cast(obj, to_kind)` takes the cheapest path. Each kind has a detector, so `lc.cast(obj)` recognises what it is given, and a new format is one `lc.register_kind(...)` plus an edge. Edges whose codec is an optional extra appear only when it is installed, and `import leadchart` never imports it.

| Kind                                                                                       | Read   | Write   | Codec                              |
|--------------------------------------------------------------------------------------------|--------|---------|------------------------------------|
| Hooktheory TheoryTab JSON (Sheet Sage release; e.g. from `scoreseek`’s `HooktheorySource`) | yes    |         | built in                           |
| Humdrum `**kern` + `**harm`/`**harte` (CoCoPops, RS200)                                    | yes    |         | built in (timebase grids included) |
| MusicXML/MXL, ABC, MIDI, RomanText                                                         | yes    |         | music21 extra                      |
| MIDI                                                                                       |        | yes     | mido extra                         |
| `leadsheet_dict` (JSON-ready)                                                              | yes    | yes     | built in                           |

## Inference

For scores without an explicit lead sheet (`leadchart.infer`):

- **key finding**: Krumhansl–Schmuckler (Krumhansl–Kessler, Temperley or Albrecht–Shanahan profiles), global or windowed for local keys, with a confidence from the margin over the runner-up key (a ranking, not a calibrated probability); when a source names only the tonic, its mode is inferred the same way (`KeyRegion.mode_source == "inferred"`);
- **melody extraction**: melody-track identification (track name, then register and monophony), skyline (top voice);
- **harmonic reduction**: music21 `chordify`, one chord per change, labelled as Roman numerals (confidence 0.5).

## Theory views (`leadchart.theory`)

- `sd_label`: scale degrees, do-based and major-referenced by default (`b3` is the same sound in major and minor, the RS200/CoCoPops/Huron convention), or relative to any reference scale (`#7` in Aeolian).
- `note_over_chord`: a note’s role over a chord (`R 3 5 7`, `9 11 13` and alterations) and its class (`chord_tone`, `tension`, `avoid`, `outside`) by the chord-scale rule; `RULES_VERSION` versions the rules.
- `roman_numeral`: major-referenced numerals with figured-bass inversions and applied targets (`V7`, `bVII`, `ii65`, `II/V`).
- A registry of scales (church modes, harmonic and melodic minor, pentatonics, blues, Temperley’s pentatonic union), and any other scale as semitone offsets.


# api.html.md

# API reference

| [`leadchart`](_autosummary/leadchart.html.md#module-leadchart)   | leadchart: one lead-sheet model for melody-over-harmony analysis, and casts to it.   |
|-------------------------------------------------------------------------------|--------------------------------------------------------------------------------------|


# _autosummary/leadchart.html.md

# leadchart

leadchart: one lead-sheet model for melody-over-harmony analysis, and casts to it.

```pycon
>>> from leadchart import LeadSheet, Note, Chord, KeyRegion, Scale
>>> sheet = LeadSheet(
...     keys=(KeyRegion(0, tonic_pc=0, scale=Scale.named("major")),),
...     chords=(Chord(0, 4, root_pc=5, pcs=(0, 4, 7)),),
...     notes=(Note(0, 1, pitch=69),),
... )
>>> sheet.scale_degree(sheet.notes[0]), sheet.roman(sheet.chords[0])
('6', 'IV')
```

Read any supported format with [`cast()`](_autosummary/leadchart.html.md#leadchart.cast) (`cast(path)` returns a lead sheet), or
a specific reader from [`leadchart.readers`](_autosummary/leadchart.readers.html.md#module-leadchart.readers).

### Functions

| [`pitch_class`](_autosummary/leadchart.html.md#leadchart.pitch_class)(name)                           | `"F#"` -> 6 (also `Gb`, `E#`, `Cb`...).                                                                                  |
|----------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------|
| [`cast`](_autosummary/leadchart.html.md#leadchart.cast)(obj[, to_kind, from_kind, graph])      | Cast `obj` to `to_kind` (default: a lead sheet) along the cheapest path.                                                 |
| [`kind_of`](_autosummary/leadchart.html.md#leadchart.kind_of)(obj)                                | The kind of `obj`: the highest-priority detector that accepts it.                                                        |
| [`make_graph`](_autosummary/leadchart.html.md#leadchart.make_graph)()                                | A fresh cast graph with every registered kind and every edge whose codec is installed.                                   |
| [`kinds`](_autosummary/leadchart.html.md#leadchart.kinds)()                                     | The registered kinds.                                                                                                    |
| [`register_kind`](_autosummary/leadchart.html.md#leadchart.register_kind)(kind, detect, \*[, priority]) | Make [`kind_of()`](_autosummary/leadchart.html.md#leadchart.kind_of) recognise `kind` (and add it to graphs made afterwards). |

### Classes

| [`LeadSheet`](_autosummary/leadchart.html.md#leadchart.LeadSheet)([notes, chords, keys, meters, ...])   | A lead sheet: everything beat-timed, sorted by onset.                             |
|--------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------|
| [`Note`](_autosummary/leadchart.html.md#leadchart.Note)(onset, offset, pitch[, confidence])        | A melody note.                                                                    |
| [`Chord`](_autosummary/leadchart.html.md#leadchart.Chord)(onset, offset, root_pc, pcs[, ...])       | A chord: absolute root, tones as semitones above the root, bass, and provenance.  |
| [`KeyRegion`](_autosummary/leadchart.html.md#leadchart.KeyRegion)(onset, tonic_pc, scale[, ...])        | From `onset` on, the tonic is `tonic_pc` and the scale is `scale`.                |
| [`MeterRegion`](_autosummary/leadchart.html.md#leadchart.MeterRegion)(onset, beats_per_bar[, ...])        | From `onset` on, bars have `beats_per_bar` beats of `beat_unit` (4 = quarter).    |
| [`Scale`](_autosummary/leadchart.html.md#leadchart.Scale)(pcs[, name])                              | A scale: its semitone offsets above the tonic, and a name when it is a known one. |
| [`Section`](_autosummary/leadchart.html.md#leadchart.Section)(onset, offset, label)                   | A labelled span: `Verse`, `Chorus`.                                               |

### *class* leadchart.Chord(onset, offset, root_pc, pcs, inversion=0, bass_pc=None, symbol='', source_rn='', applied='', borrowed='', extensions=(), confidence=1.0)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A chord: absolute root, tones as semitones above the root, bass, and provenance.

#### root_pc

The root’s pitch class.

* **Type:**
  [`int`](https://docs.python.org/3/builtins/functions.html#int)

#### pcs

Chord tones as semitones above the root, root position (`(0, 4, 7, 10)`).

* **Type:**
  [`Tuple`](https://docs.python.org/3/library/typing.html#typing.Tuple)[[`int`](https://docs.python.org/3/builtins/functions.html#int), [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]

#### inversion

0 root position, 1 first inversion…

* **Type:**
  [`int`](https://docs.python.org/3/builtins/functions.html#int)

#### bass_pc

The sounding bass (`None`: implied by `inversion`).

* **Type:**
  [`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`int`](https://docs.python.org/3/builtins/functions.html#int)]

#### symbol

The source’s chord symbol, if any (`"G7/B"`).

* **Type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

#### source_rn

The source’s own Roman numeral, if any.

* **Type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

#### applied

For an applied (secondary) chord, the numeral it tonicises (`"V"`).

* **Type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

#### borrowed

The scale the chord is borrowed from, if the source says.

* **Type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

#### extensions

Stated extensions and alterations (`("9",)`, `("b13",)`).

* **Type:**
  [`Tuple`](https://docs.python.org/3/library/typing.html#typing.Tuple)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]

#### *property* bass *: [int](https://docs.python.org/3/builtins/functions.html#int)*

The bass pitch class (from `bass_pc` or the inversion).

### *class* leadchart.KeyRegion(onset, tonic_pc, scale, confidence=1.0, mode_source='annotated')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

From `onset` on, the tonic is `tonic_pc` and the scale is `scale`.

`mode_source` says where the scale came from: `"annotated"` (the source states
it), `"inferred"` (the source names only the tonic; the scale was inferred, with
`confidence`) or `"default"` (assumed major).

### *class* leadchart.LeadSheet(notes=(), chords=(), keys=(), meters=(MeterRegion(onset=0, beats_per_bar=4, beat_unit=4, pulse=1.0),), sections=(), beat_times=(), meta=dict())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A lead sheet: everything beat-timed, sorted by onset.

#### notes

The melody.

* **Type:**
  [`Tuple`](https://docs.python.org/3/library/typing.html#typing.Tuple)[[`Note`](_autosummary/leadchart.model.html.md#leadchart.model.Note), [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]

#### chords

The harmony.

* **Type:**
  [`Tuple`](https://docs.python.org/3/library/typing.html#typing.Tuple)[[`Chord`](_autosummary/leadchart.model.html.md#leadchart.model.Chord), [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]

#### keys

Key regions (local keys); the first applies from the start.

* **Type:**
  [`Tuple`](https://docs.python.org/3/library/typing.html#typing.Tuple)[[`KeyRegion`](_autosummary/leadchart.model.html.md#leadchart.model.KeyRegion), [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]

#### meters

Meter regions.

* **Type:**
  [`Tuple`](https://docs.python.org/3/library/typing.html#typing.Tuple)[[`MeterRegion`](_autosummary/leadchart.model.html.md#leadchart.model.MeterRegion), [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]

#### sections

Labelled spans.

* **Type:**
  [`Tuple`](https://docs.python.org/3/library/typing.html#typing.Tuple)[[`Section`](_autosummary/leadchart.model.html.md#leadchart.model.Section), [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]

#### beat_times

`(beat, seconds)` anchors of an audio alignment, if any.

* **Type:**
  [`Tuple`](https://docs.python.org/3/library/typing.html#typing.Tuple)[[`Tuple`](https://docs.python.org/3/library/typing.html#typing.Tuple)[[`float`](https://docs.python.org/3/builtins/functions.html#float), [`float`](https://docs.python.org/3/builtins/functions.html#float)], [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]

#### meta

Provenance and anything else: `title`, `artist`, `source`, `id`,
`license`, `section`, `youtube_id`, `pitch_octave` (`"nominal"`
when the source only has relative octaves)…

* **Type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

#### bar_beat(t)

`(bar, beat in bar)`, both counted from 1, at beat `t`.

* **Return type:**
  [`Tuple`](https://docs.python.org/3/library/typing.html#typing.Tuple)[[`int`](https://docs.python.org/3/builtins/functions.html#int), [`float`](https://docs.python.org/3/builtins/functions.html#float)]

#### chord_at(t)

The chord sounding at beat `t` (`None` between chords).

* **Return type:**
  [`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`Chord`](_autosummary/leadchart.model.html.md#leadchart.model.Chord)]

#### *classmethod* from_dict(d)

Inverse of [`to_dict()`](_autosummary/leadchart.html.md#leadchart.LeadSheet.to_dict).

* **Return type:**
  [`LeadSheet`](_autosummary/leadchart.model.html.md#leadchart.model.LeadSheet)

#### key_at(t)

The key region in force at beat `t`.

* **Return type:**
  [`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`KeyRegion`](_autosummary/leadchart.model.html.md#leadchart.model.KeyRegion)]

#### meter_at(t)

The meter in force at beat `t`.

* **Return type:**
  [`MeterRegion`](_autosummary/leadchart.model.html.md#leadchart.model.MeterRegion)

#### roman(chord)

The chord’s major-referenced Roman numeral in its local key.

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

#### scale_degree(note, `*`, reference=None)

The note’s scale-degree label in its local key (major-referenced by default).

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

#### seconds(t)

Audio time of beat `t` by linear interpolation of `beat_times` (or None).

* **Return type:**
  [`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`float`](https://docs.python.org/3/builtins/functions.html#float)]

#### section_at(t)

The section containing beat `t`.

* **Return type:**
  [`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`Section`](_autosummary/leadchart.model.html.md#leadchart.model.Section)]

#### to_dict()

A JSON-ready dict (lists, numbers, strings).

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### *class* leadchart.MeterRegion(onset, beats_per_bar, beat_unit=4, pulse=1.0)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

From `onset` on, bars have `beats_per_bar` beats of `beat_unit` (4 = quarter).

`pulse` is the felt beat in beats: 1 in simple meters, 3 in 6/8 counted in
eighths, 1.5 in 6/8 counted in quarters. Metric position is measured in pulses.

### *class* leadchart.Note(onset, offset, pitch, confidence=1.0)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A melody note. `pitch` is a MIDI number (its octave may be nominal, see meta).

#### *property* pc *: [int](https://docs.python.org/3/builtins/functions.html#int)*

The note’s pitch class.

### *class* leadchart.Scale(pcs, name='')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A scale: its semitone offsets above the tonic, and a name when it is a known one.

#### *classmethod* from_steps(steps)

From successive intervals (`[2, 2, 1, 2, 2, 2]` is major).

* **Return type:**
  [`Scale`](_autosummary/leadchart.model.html.md#leadchart.model.Scale)

#### *classmethod* named(name)

A registry scale by name (`"major"`, `"dorian"`, `"harmonicMinor"`…).

* **Return type:**
  [`Scale`](_autosummary/leadchart.model.html.md#leadchart.model.Scale)

### *class* leadchart.Section(onset, offset, label)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A labelled span: `Verse`, `Chorus`… as the source names it.

### leadchart.cast(obj, to_kind='leadsheet', `*`, from_kind=None, graph=None, \*\*context)

Cast `obj` to `to_kind` (default: a lead sheet) along the cheapest path.

`from_kind` defaults to [`kind_of()`](_autosummary/leadchart.html.md#leadchart.kind_of); `context` is passed to every edge
(e.g. `cast(path, mode="case")` for the Humdrum reader).

### leadchart.kind_of(obj)

The kind of `obj`: the highest-priority detector that accepts it.

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### leadchart.kinds()

The registered kinds.

* **Return type:**
  [`List`](https://docs.python.org/3/library/typing.html#typing.List)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]

### leadchart.make_graph()

A fresh cast graph with every registered kind and every edge whose codec is installed.

* **Return type:**
  `TransformationGraph`

### leadchart.pitch_class(name)

`"F#"` -> 6 (also `Gb`, `E#`, `Cb`…).

* **Return type:**
  [`int`](https://docs.python.org/3/builtins/functions.html#int)

### leadchart.register_kind(kind, detect, `*`, priority=0)

Make [`kind_of()`](_autosummary/leadchart.html.md#leadchart.kind_of) recognise `kind` (and add it to graphs made afterwards).

### Modules

| [`theory`](_autosummary/leadchart.theory.html.md#module-leadchart.theory)   | Scales, scale degrees and the role of a note over a chord, for any scale.                                              |
|-----------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------|
| [`infer`](_autosummary/leadchart.infer.html.md#module-leadchart.infer)     | Inference for scores without an explicit lead sheet, each result with a confidence.                                    |
| [`casts`](_autosummary/leadchart.casts.html.md#module-leadchart.casts)     | The format cast graph: kinds and edges on an `i2.castgraph.TransformationGraph`.                                       |
| [`model`](_autosummary/leadchart.model.html.md#module-leadchart.model)     | The lead-sheet model: key regions, meter, sections, chords and melody, beat-timed.                                     |
| [`readers`](_autosummary/leadchart.readers.html.md#module-leadchart.readers) | Readers from source formats to a [`LeadSheet`](_autosummary/leadchart.model.html.md#leadchart.model.LeadSheet). |
| [`writers`](_autosummary/leadchart.writers.html.md#module-leadchart.writers) | Writers from a [`LeadSheet`](_autosummary/leadchart.model.html.md#leadchart.model.LeadSheet) to other formats.  |


# _autosummary/leadchart.theory.html.md

# leadchart.theory

Scales, scale degrees and the role of a note over a chord, for any scale.

Everything here is pure and pitch-class based. A scale is a tuple of semitone
offsets above its tonic (`MAJOR = (0, 2, 4, 5, 7, 9, 11)`), so major, the three
minors, the church modes, pentatonics and any other scale are the same kind of value.

**Scale degrees.** The counting key is `sd_semi`, the semitones above the local
tonic (0-11). Its label is do-based and *major-referenced* by default: the tonic is
`1` in every mode and accidentals are relative to the major scale, so `b3` names
the same sound in major and in minor (the convention of RS200, CoCoPops `**harm` and
Huron’s *Sweet Anticipation*). Pass `reference=` the local scale for mode-relative
labels (Hooktheory’s: `#7` is the leading tone in Aeolian).

**A note over a chord** (`note_over_chord`, from chordsym, rules version `RULES_VERSION`):
a chord tone is `R 3 5 7` (or `b3`, `b5`, `#5`, `6` for the chord’s own
tones); otherwise the note is named as an upper structure (`b9 9 #9 11 #11 b13 13`)
and classed by the chord-scale rule: a tone a **half step above a chord tone is an
avoid note**, one a whole step above is an available **tension**, altered tensions
(`b9 #9 #11 b13`) are available on dominant sevenths only; an unstated seventh is a
tension. Every rule is in `chordsym.over_chord`.

```pycon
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
```

### Module Attributes

| [`PENTATONIC_UNION`](_autosummary/leadchart.theory.html.md#leadchart.theory.PENTATONIC_UNION)   | 1 2 b3 3 4 5 6 b7.                                         |
|---------------------------------------------------------------------|------------------------------------------------------------|
| [`SCALES`](_autosummary/leadchart.theory.html.md#leadchart.theory.SCALES)             | Canonical scale names -> semitone offsets above the tonic. |

### Functions

| [`canonical_scale_name`](_autosummary/leadchart.theory.html.md#leadchart.theory.canonical_scale_name)(name)                 | The registry name of a scale (`"harmonicMinor"` -> `"harmonic_minor"`).         |
|---------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------|
| [`chord_quality`](_autosummary/leadchart.theory.html.md#leadchart.theory.chord_quality)(chord)                       | The triad family of a chord: `maj min dim aug sus2 sus4 5` or `none`.           |
| [`chord_seventh`](_autosummary/leadchart.theory.html.md#leadchart.theory.chord_seventh)(chord)                       | The seventh a chord states: `none b7 maj7 bb7` (`6` for a sixth chord).         |
| [`chord_tone_name`](_autosummary/leadchart.theory.html.md#leadchart.theory.chord_tone_name)(iv, chord)                 | The name of a chord's tone `iv` semitones above its root, in that chord.        |
| [`note_over_chord`](_autosummary/leadchart.theory.html.md#leadchart.theory.note_over_chord)(pitch, \*, root, chord)    | `(role, class)` of `pitch` over a chord: see the module's rules.                |
| [`numeral_root`](_autosummary/leadchart.theory.html.md#leadchart.theory.numeral_root)(numeral)                      | Semitones above the tonic of a numeral's root (major-referenced).               |
| [`roman_numeral`](_autosummary/leadchart.theory.html.md#leadchart.theory.roman_numeral)(root_semi, chord, \*[, ...]) | A major-referenced Roman numeral: `<root><case><suffix><inversion>[/<target>]`. |
| [`scale_name_of`](_autosummary/leadchart.theory.html.md#leadchart.theory.scale_name_of)(pcs)                         | The registry name of a set of offsets, or `""` when it is not a known scale.    |
| [`scale_named`](_autosummary/leadchart.theory.html.md#leadchart.theory.scale_named)(name)                          | The semitone offsets of a scale by name (case, spaces, `-`, camelCase ignored). |
| [`sd_label`](_autosummary/leadchart.theory.html.md#leadchart.theory.sd_label)(sd_semi, \*[, tonic, reference])  | The scale-degree label of a pitch (or semitones above `tonic`).                 |
| [`triad_pcs`](_autosummary/leadchart.theory.html.md#leadchart.theory.triad_pcs)(chord)                           | The bare triad of a chord (root, third, fifth), as semitones above the root.    |

### leadchart.theory.PENTATONIC_UNION *= (0, 2, 3, 4, 5, 7, 9, 10)*

1 2 b3 3 4 5 6 b7.

* **Type:**
  Temperley’s best-fitting rock “minor” set

### leadchart.theory.SCALES *= {'aeolian': (0, 2, 3, 5, 7, 8, 10), 'blues': (0, 3, 5, 6, 7, 10), 'dorian': (0, 2, 3, 5, 7, 9, 10), 'harmonic_minor': (0, 2, 3, 5, 7, 8, 11), 'ionian': (0, 2, 4, 5, 7, 9, 11), 'locrian': (0, 1, 3, 5, 6, 8, 10), 'lydian': (0, 2, 4, 6, 7, 9, 11), 'major_pentatonic': (0, 2, 4, 7, 9), 'melodic_minor': (0, 2, 3, 5, 7, 9, 11), 'minor_pentatonic': (0, 3, 5, 7, 10), 'mixolydian': (0, 2, 4, 5, 7, 9, 10), 'pentatonic_union': (0, 2, 3, 4, 5, 7, 9, 10), 'phrygian': (0, 1, 3, 5, 7, 8, 10), 'phrygian_dominant': (0, 1, 4, 5, 7, 8, 10)}*

Canonical scale names -> semitone offsets above the tonic.

### leadchart.theory.canonical_scale_name(name)

The registry name of a scale (`"harmonicMinor"` -> `"harmonic_minor"`).

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### leadchart.theory.chord_quality(chord)

The triad family of a chord: `maj min dim aug sus2 sus4 5` or `none`.

```pycon
>>> chord_quality((0, 4, 7, 10)), chord_quality((0, 3, 6)), chord_quality((0, 5, 7))
('maj', 'dim', 'sus4')
```

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### leadchart.theory.chord_seventh(chord)

The seventh a chord states: `none b7 maj7 bb7` (`6` for a sixth chord).

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### leadchart.theory.chord_tone_name(iv, chord)

The name of a chord’s tone `iv` semitones above its root, in that chord.

```pycon
>>> [chord_tone_name(i, (0, 4, 7, 10, 3)) for i in (0, 4, 7, 10, 3)]
['R', '3', '5', 'b7', '#9']
```

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### leadchart.theory.note_over_chord(pitch, `*`, root, chord)

`(role, class)` of `pitch` over a chord: see the module’s rules.

`pitch` and `root` are pitch classes or MIDI notes (only their difference counts);
`chord` is the chord’s tones as semitones above its root, `(0, 4, 7, 10)` for a
dominant seventh. `class` is `chord_tone`, `tension`, `avoid` or `outside`.
All are whole numbers (a float raises TypeError).

```pycon
>>> note_over_chord(65, root=60, chord=(0, 4, 7)), note_over_chord(70, root=60, chord=(0, 3, 6, 9))
(('11', 'avoid'), ('b7', 'avoid'))
>>> note_over_chord(64, root=60, chord=(0, 5, 7)), note_over_chord(61, root=60, chord=(0, 5, 7, 10))
(('3', 'avoid'), ('b9', 'tension'))
```

* **Return type:**
  [`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]

### leadchart.theory.numeral_root(numeral)

Semitones above the tonic of a numeral’s root (major-referenced).

```pycon
>>> numeral_root("V"), numeral_root("ii"), numeral_root("bVII7"), numeral_root("#iv°7")
(7, 2, 10, 6)
```

* **Return type:**
  [`int`](https://docs.python.org/3/builtins/functions.html#int)

### leadchart.theory.roman_numeral(root_semi, chord, `*`, inversion=0, target=None)

A major-referenced Roman numeral: `<root><case><suffix><inversion>[/<target>]`.

`root_semi` is the chord root’s semitones above the tonic, or above the target’s
root when `target` is given (`V7/V`). Case shows the quality of the third;
`°` diminished, `ø7` half-diminished, `+` augmented; `7`/`maj7` the stated
seventh; `sus4`/`sus2`/`5`/`add6` after it; inversion as figured bass
(`6`, `64`, `65`, `43`, `42`; none on sus and power chords).

```pycon
>>> roman_numeral(7, (0, 4, 7, 10)), roman_numeral(10, (0, 4, 7)), roman_numeral(5, (0, 3, 7))
('V7', 'bVII', 'iv')
>>> roman_numeral(7, (0, 4, 7, 10), target="V"), roman_numeral(0, (0, 4, 7), inversion=2)
('V7/V', 'I64')
>>> roman_numeral(7, (0, 5, 7, 10)), roman_numeral(0, (0, 4, 7, 9)), roman_numeral(11, (0, 3, 6, 10), inversion=1)
('V7sus4', 'Iadd6', 'viiø65')
```

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### leadchart.theory.scale_name_of(pcs)

The registry name of a set of offsets, or `""` when it is not a known scale.

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### leadchart.theory.scale_named(name)

The semitone offsets of a scale by name (case, spaces, `-`, camelCase ignored).

```pycon
>>> scale_named("harmonicMinor") == HARMONIC_MINOR, scale_named("Major") == MAJOR
(True, True)
```

* **Return type:**
  [`Tuple`](https://docs.python.org/3/library/typing.html#typing.Tuple)[[`int`](https://docs.python.org/3/builtins/functions.html#int), [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]

### leadchart.theory.sd_label(sd_semi, `*`, tonic=0, reference=(0, 2, 4, 5, 7, 9, 11))

The scale-degree label of a pitch (or semitones above `tonic`).

The label keeps the degree number of the usual chromatic spelling (`b2 b3 #4 b6
b7` around major), altered from the `reference` scale’s step of that number.

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### leadchart.theory.triad_pcs(chord)

The bare triad of a chord (root, third, fifth), as semitones above the root.

* **Return type:**
  [`Tuple`](https://docs.python.org/3/library/typing.html#typing.Tuple)[[`int`](https://docs.python.org/3/builtins/functions.html#int), [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]


# _autosummary/leadchart.infer.html.md

# leadchart.infer

Inference for scores without an explicit lead sheet, each result with a confidence.

* [`find_key()`](_autosummary/leadchart.infer.html.md#leadchart.infer.find_key) and [`local_keys()`](_autosummary/leadchart.infer.html.md#leadchart.infer.local_keys): Krumhansl-Schmuckler key finding, from
  chordsym (the correlation of a duration-weighted pitch-class profile with rotated key profiles),
  global or windowed; the confidence is the margin between the best and the second
  best correlation. Profiles are a parameter (Krumhansl-Kessler by default;
  Temperley’s and Albrecht-Shanahan’s are included).
* [`skyline()`](_autosummary/leadchart.infer.html.md#leadchart.infer.skyline): the top voice of a polyphonic part (Uitdenbogerd and Zobel’s
  skyline), the classic baseline for melody extraction.
* [`melody_track()`](_autosummary/leadchart.infer.html.md#leadchart.infer.melody_track): pick the melody among several tracks by name, then by a
  score of register, monophony and note density.

Harmonic reduction (`chordify` plus automatic Roman numerals) needs music21, see
[`leadchart.readers.music21_reader.read()`](_autosummary/leadchart.readers.music21_reader.html.md#leadchart.readers.music21_reader.read).

```pycon
>>> notes = [Note(i, i + 1, p) for i, p in enumerate([60, 62, 64, 65, 67, 69, 71, 72])]
>>> key = find_key(notes)
>>> (key.tonic_pc, key.scale.name)
(0, 'ionian')
```

### Module Attributes

| [`PROFILES`](_autosummary/leadchart.infer.html.md#leadchart.infer.PROFILES)   | (major, minor) weights for scale degrees 0..11 above the tonic.   |
|-------------------------------------------------------------|-------------------------------------------------------------------|

### Functions

| [`find_key`](_autosummary/leadchart.infer.html.md#leadchart.infer.find_key)(notes, \*[, profile, onset])         | The best key for `notes`.                                                            |
|------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------|
| [`key_scores`](_autosummary/leadchart.infer.html.md#leadchart.infer.key_scores)(hist, \*[, profile])               | All 24 `(correlation, tonic_pc, mode)` scores, best first (`chordsym.key_scores()`). |
| [`local_keys`](_autosummary/leadchart.infer.html.md#leadchart.infer.local_keys)(notes, \*[, window, hop, profile]) | Windowed key finding: one region per run of windows that agree on the key.           |
| [`melody_track`](_autosummary/leadchart.infer.html.md#leadchart.infer.melody_track)(tracks)                          | `(name, confidence)` of the track most likely to carry the melody.                   |
| [`named_like_a_melody`](_autosummary/leadchart.infer.html.md#leadchart.infer.named_like_a_melody)(name)                     | Whether a track's name says that it carries the melody.                              |
| [`pc_histogram`](_autosummary/leadchart.infer.html.md#leadchart.infer.pc_histogram)(notes)                           | Duration-weighted pitch-class histogram.                                             |
| [`skyline`](_autosummary/leadchart.infer.html.md#leadchart.infer.skyline)(notes)                                | The top voice: at every onset keep the highest note, cut when a higher one enters.   |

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
  [`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`KeyRegion`](_autosummary/leadchart.model.html.md#leadchart.model.KeyRegion)]

### leadchart.infer.key_scores(hist, `*`, profile='krumhansl_kessler')

All 24 `(correlation, tonic_pc, mode)` scores, best first (`chordsym.key_scores()`).

### leadchart.infer.local_keys(notes, `*`, window=16.0, hop=8.0, profile='krumhansl_kessler')

Windowed key finding: one region per run of windows that agree on the key.

* **Return type:**
  [`Tuple`](https://docs.python.org/3/library/typing.html#typing.Tuple)[[`KeyRegion`](_autosummary/leadchart.model.html.md#leadchart.model.KeyRegion), [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]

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
  [`Tuple`](https://docs.python.org/3/library/typing.html#typing.Tuple)[[`Note`](_autosummary/leadchart.model.html.md#leadchart.model.Note), [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]


# _autosummary/leadchart.casts.html.md

# leadchart.casts

The format cast graph: kinds and edges on an `i2.castgraph.TransformationGraph`.

Every format is a *kind*; every reader or writer is an *edge*; `LEADSHEET` is
the hub, so any reader reaches any writer through it. A kind also has a *detector*
(`obj -> bool`) and a priority, so [`kind_of()`](_autosummary/leadchart.casts.html.md#leadchart.casts.kind_of) recognises an object without a
closed list: a new reader adds itself with [`register_kind()`](_autosummary/leadchart.casts.html.md#leadchart.casts.register_kind) and an edge, and no
caller changes. Edges whose codec is an optional extra (music21, mido) are registered
when the extra is installed, and import it only when used.

Built-in kinds:

kind | what the object is |
<br/>

```
|---|
```

—|
| `leadsheet` | a [`LeadSheet`](_autosummary/leadchart.model.html.md#leadchart.model.LeadSheet) |
| `leadsheet_dict` | its JSON-ready dict ([`to_dict()`](_autosummary/leadchart.model.html.md#leadchart.model.LeadSheet.to_dict)) |
| `hooktheory_json` | a Hooktheory segment record (dict) |
| `hooktheory_path` | a `.hooktheory.json` file path |
| `humdrum_path` | a `.hum`/`.krn`/`.harm` file path |
| `music21_score` | a music21 Stream (extra) |
| `musicxml_path`, `abc_path`, `midi_path`, `romantext_path` | file paths (extra) |
| `midi_bytes` | Standard MIDI File bytes (writer, extra) |

```pycon
>>> sorted(k for k in kinds() if k.startswith("hook"))
['hooktheory_json', 'hooktheory_path']
>>> kind_of({"annotations": [{"namespace": "chord"}], "file_metadata": {}})  # a JAMS dict
Traceback (most recent call last):
...
TypeError: Unknown music format for dict: ...
```

### Module Attributes

| [`graph`](_autosummary/leadchart.casts.html.md#leadchart.casts.graph)   | The default graph (add edges to it, or make your own with [`make_graph()`](_autosummary/leadchart.casts.html.md#leadchart.casts.make_graph)).   |
|----------------------------------------------------------|-----------------------------------------------------------------------------------------------------------------------------|

### Functions

| [`cast`](_autosummary/leadchart.casts.html.md#leadchart.casts.cast)(obj[, to_kind, from_kind, graph])      | Cast `obj` to `to_kind` (default: a lead sheet) along the cheapest path.                                                 |
|----------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------|
| [`kind_of`](_autosummary/leadchart.casts.html.md#leadchart.casts.kind_of)(obj)                                | The kind of `obj`: the highest-priority detector that accepts it.                                                        |
| [`kinds`](_autosummary/leadchart.casts.html.md#leadchart.casts.kinds)()                                     | The registered kinds.                                                                                                    |
| [`make_graph`](_autosummary/leadchart.casts.html.md#leadchart.casts.make_graph)()                                | A fresh cast graph with every registered kind and every edge whose codec is installed.                                   |
| [`register_kind`](_autosummary/leadchart.casts.html.md#leadchart.casts.register_kind)(kind, detect, \*[, priority]) | Make [`kind_of()`](_autosummary/leadchart.casts.html.md#leadchart.casts.kind_of) recognise `kind` (and add it to graphs made afterwards). |

### leadchart.casts.cast(obj, to_kind='leadsheet', `*`, from_kind=None, graph=None, \*\*context)

Cast `obj` to `to_kind` (default: a lead sheet) along the cheapest path.

`from_kind` defaults to [`kind_of()`](_autosummary/leadchart.casts.html.md#leadchart.casts.kind_of); `context` is passed to every edge
(e.g. `cast(path, mode="case")` for the Humdrum reader).

### leadchart.casts.graph *= <i2.castgraph.TransformationGraph object>*

The default graph (add edges to it, or make your own with [`make_graph()`](_autosummary/leadchart.casts.html.md#leadchart.casts.make_graph)).

### leadchart.casts.kind_of(obj)

The kind of `obj`: the highest-priority detector that accepts it.

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### leadchart.casts.kinds()

The registered kinds.

* **Return type:**
  [`List`](https://docs.python.org/3/library/typing.html#typing.List)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]

### leadchart.casts.make_graph()

A fresh cast graph with every registered kind and every edge whose codec is installed.

* **Return type:**
  `TransformationGraph`

### leadchart.casts.register_kind(kind, detect, `*`, priority=0)

Make [`kind_of()`](_autosummary/leadchart.casts.html.md#leadchart.casts.kind_of) recognise `kind` (and add it to graphs made afterwards).


# _autosummary/leadchart.model.html.md

# leadchart.model

The lead-sheet model: key regions, meter, sections, chords and melody, beat-timed.

A [`LeadSheet`](_autosummary/leadchart.model.html.md#leadchart.model.LeadSheet) is the hub every format is cast to and from. Times are in
**beats** of the source’s beat unit (`MeterRegion.beat_unit`: quarters for Humdrum
and music21, the counted beat for Hooktheory), from 0 at the start of the excerpt; [`LeadSheet.bar_beat()`](_autosummary/leadchart.model.html.md#leadchart.model.LeadSheet.bar_beat) gives the bar/beat view and
[`LeadSheet.seconds()`](_autosummary/leadchart.model.html.md#leadchart.model.LeadSheet.seconds) the audio time when the source carries an alignment.

Pitch content is absolute (pitch classes and MIDI numbers); functional labels
(scale degree, Roman numeral, chord-tone role) are *views* computed from the local
key with [`leadchart.theory`](_autosummary/leadchart.theory.html.md#module-leadchart.theory), so a source’s own labels are kept beside them
(`Chord.source_rn`) rather than trusted as the truth. Every event carries a
`confidence` (1.0 for an annotated value, lower for an inferred one).

```pycon
>>> sheet = LeadSheet(
...     keys=(KeyRegion(0, tonic_pc=0, scale=Scale.named("major")),),
...     chords=(Chord(0, 4, root_pc=5, pcs=(0, 4, 7)),),
...     notes=(Note(0, 1, pitch=69),),
... )
>>> sheet.scale_degree(sheet.notes[0]), sheet.roman(sheet.chords[0])
('6', 'IV')
>>> LeadSheet.from_dict(sheet.to_dict()) == sheet
True
```

### Functions

| [`pitch_class`](_autosummary/leadchart.model.html.md#leadchart.model.pitch_class)(name)   | `"F#"` -> 6 (also `Gb`, `E#`, `Cb`...).                                   |
|----------------------------------------------------------------------|---------------------------------------------------------------------------|
| [`stacking_order`](_autosummary/leadchart.model.html.md#leadchart.model.stacking_order)(pcs) | Chord tones in thirds order (root, third, fifth, seventh, then the rest). |

### Classes

| [`Chord`](_autosummary/leadchart.model.html.md#leadchart.model.Chord)(onset, offset, root_pc, pcs[, ...])     | A chord: absolute root, tones as semitones above the root, bass, and provenance.   |
|------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------|
| [`KeyRegion`](_autosummary/leadchart.model.html.md#leadchart.model.KeyRegion)(onset, tonic_pc, scale[, ...])      | From `onset` on, the tonic is `tonic_pc` and the scale is `scale`.                 |
| [`LeadSheet`](_autosummary/leadchart.model.html.md#leadchart.model.LeadSheet)([notes, chords, keys, meters, ...]) | A lead sheet: everything beat-timed, sorted by onset.                              |
| [`MeterRegion`](_autosummary/leadchart.model.html.md#leadchart.model.MeterRegion)(onset, beats_per_bar[, ...])      | From `onset` on, bars have `beats_per_bar` beats of `beat_unit` (4 = quarter).     |
| [`Note`](_autosummary/leadchart.model.html.md#leadchart.model.Note)(onset, offset, pitch[, confidence])      | A melody note.                                                                     |
| [`Scale`](_autosummary/leadchart.model.html.md#leadchart.model.Scale)(pcs[, name])                            | A scale: its semitone offsets above the tonic, and a name when it is a known one.  |
| [`Section`](_autosummary/leadchart.model.html.md#leadchart.model.Section)(onset, offset, label)                 | A labelled span: `Verse`, `Chorus`.                                                |

### *class* leadchart.model.Chord(onset, offset, root_pc, pcs, inversion=0, bass_pc=None, symbol='', source_rn='', applied='', borrowed='', extensions=(), confidence=1.0)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A chord: absolute root, tones as semitones above the root, bass, and provenance.

#### root_pc

The root’s pitch class.

* **Type:**
  [`int`](https://docs.python.org/3/builtins/functions.html#int)

#### pcs

Chord tones as semitones above the root, root position (`(0, 4, 7, 10)`).

* **Type:**
  [`Tuple`](https://docs.python.org/3/library/typing.html#typing.Tuple)[[`int`](https://docs.python.org/3/builtins/functions.html#int), [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]

#### inversion

0 root position, 1 first inversion…

* **Type:**
  [`int`](https://docs.python.org/3/builtins/functions.html#int)

#### bass_pc

The sounding bass (`None`: implied by `inversion`).

* **Type:**
  [`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`int`](https://docs.python.org/3/builtins/functions.html#int)]

#### symbol

The source’s chord symbol, if any (`"G7/B"`).

* **Type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

#### source_rn

The source’s own Roman numeral, if any.

* **Type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

#### applied

For an applied (secondary) chord, the numeral it tonicises (`"V"`).

* **Type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

#### borrowed

The scale the chord is borrowed from, if the source says.

* **Type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

#### extensions

Stated extensions and alterations (`("9",)`, `("b13",)`).

* **Type:**
  [`Tuple`](https://docs.python.org/3/library/typing.html#typing.Tuple)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]

#### *property* bass *: [int](https://docs.python.org/3/builtins/functions.html#int)*

The bass pitch class (from `bass_pc` or the inversion).

### *class* leadchart.model.KeyRegion(onset, tonic_pc, scale, confidence=1.0, mode_source='annotated')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

From `onset` on, the tonic is `tonic_pc` and the scale is `scale`.

`mode_source` says where the scale came from: `"annotated"` (the source states
it), `"inferred"` (the source names only the tonic; the scale was inferred, with
`confidence`) or `"default"` (assumed major).

### *class* leadchart.model.LeadSheet(notes=(), chords=(), keys=(), meters=(MeterRegion(onset=0, beats_per_bar=4, beat_unit=4, pulse=1.0),), sections=(), beat_times=(), meta=dict())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A lead sheet: everything beat-timed, sorted by onset.

#### notes

The melody.

* **Type:**
  [`Tuple`](https://docs.python.org/3/library/typing.html#typing.Tuple)[[`Note`](_autosummary/leadchart.model.html.md#leadchart.model.Note), [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]

#### chords

The harmony.

* **Type:**
  [`Tuple`](https://docs.python.org/3/library/typing.html#typing.Tuple)[[`Chord`](_autosummary/leadchart.model.html.md#leadchart.model.Chord), [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]

#### keys

Key regions (local keys); the first applies from the start.

* **Type:**
  [`Tuple`](https://docs.python.org/3/library/typing.html#typing.Tuple)[[`KeyRegion`](_autosummary/leadchart.model.html.md#leadchart.model.KeyRegion), [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]

#### meters

Meter regions.

* **Type:**
  [`Tuple`](https://docs.python.org/3/library/typing.html#typing.Tuple)[[`MeterRegion`](_autosummary/leadchart.model.html.md#leadchart.model.MeterRegion), [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]

#### sections

Labelled spans.

* **Type:**
  [`Tuple`](https://docs.python.org/3/library/typing.html#typing.Tuple)[[`Section`](_autosummary/leadchart.model.html.md#leadchart.model.Section), [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]

#### beat_times

`(beat, seconds)` anchors of an audio alignment, if any.

* **Type:**
  [`Tuple`](https://docs.python.org/3/library/typing.html#typing.Tuple)[[`Tuple`](https://docs.python.org/3/library/typing.html#typing.Tuple)[[`float`](https://docs.python.org/3/builtins/functions.html#float), [`float`](https://docs.python.org/3/builtins/functions.html#float)], [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]

#### meta

Provenance and anything else: `title`, `artist`, `source`, `id`,
`license`, `section`, `youtube_id`, `pitch_octave` (`"nominal"`
when the source only has relative octaves)…

* **Type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

#### bar_beat(t)

`(bar, beat in bar)`, both counted from 1, at beat `t`.

* **Return type:**
  [`Tuple`](https://docs.python.org/3/library/typing.html#typing.Tuple)[[`int`](https://docs.python.org/3/builtins/functions.html#int), [`float`](https://docs.python.org/3/builtins/functions.html#float)]

#### chord_at(t)

The chord sounding at beat `t` (`None` between chords).

* **Return type:**
  [`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`Chord`](_autosummary/leadchart.model.html.md#leadchart.model.Chord)]

#### *classmethod* from_dict(d)

Inverse of [`to_dict()`](_autosummary/leadchart.model.html.md#leadchart.model.LeadSheet.to_dict).

* **Return type:**
  [`LeadSheet`](_autosummary/leadchart.model.html.md#leadchart.model.LeadSheet)

#### key_at(t)

The key region in force at beat `t`.

* **Return type:**
  [`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`KeyRegion`](_autosummary/leadchart.model.html.md#leadchart.model.KeyRegion)]

#### meter_at(t)

The meter in force at beat `t`.

* **Return type:**
  [`MeterRegion`](_autosummary/leadchart.model.html.md#leadchart.model.MeterRegion)

#### roman(chord)

The chord’s major-referenced Roman numeral in its local key.

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

#### scale_degree(note, `*`, reference=None)

The note’s scale-degree label in its local key (major-referenced by default).

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

#### seconds(t)

Audio time of beat `t` by linear interpolation of `beat_times` (or None).

* **Return type:**
  [`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`float`](https://docs.python.org/3/builtins/functions.html#float)]

#### section_at(t)

The section containing beat `t`.

* **Return type:**
  [`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`Section`](_autosummary/leadchart.model.html.md#leadchart.model.Section)]

#### to_dict()

A JSON-ready dict (lists, numbers, strings).

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### *class* leadchart.model.MeterRegion(onset, beats_per_bar, beat_unit=4, pulse=1.0)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

From `onset` on, bars have `beats_per_bar` beats of `beat_unit` (4 = quarter).

`pulse` is the felt beat in beats: 1 in simple meters, 3 in 6/8 counted in
eighths, 1.5 in 6/8 counted in quarters. Metric position is measured in pulses.

### *class* leadchart.model.Note(onset, offset, pitch, confidence=1.0)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A melody note. `pitch` is a MIDI number (its octave may be nominal, see meta).

#### *property* pc *: [int](https://docs.python.org/3/builtins/functions.html#int)*

The note’s pitch class.

### *class* leadchart.model.Scale(pcs, name='')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A scale: its semitone offsets above the tonic, and a name when it is a known one.

#### *classmethod* from_steps(steps)

From successive intervals (`[2, 2, 1, 2, 2, 2]` is major).

* **Return type:**
  [`Scale`](_autosummary/leadchart.model.html.md#leadchart.model.Scale)

#### *classmethod* named(name)

A registry scale by name (`"major"`, `"dorian"`, `"harmonicMinor"`…).

* **Return type:**
  [`Scale`](_autosummary/leadchart.model.html.md#leadchart.model.Scale)

### *class* leadchart.model.Section(onset, offset, label)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A labelled span: `Verse`, `Chorus`… as the source names it.

### leadchart.model.pitch_class(name)

`"F#"` -> 6 (also `Gb`, `E#`, `Cb`…).

* **Return type:**
  [`int`](https://docs.python.org/3/builtins/functions.html#int)

### leadchart.model.stacking_order(pcs)

Chord tones in thirds order (root, third, fifth, seventh, then the rest).

The inversion counts along this order, so an add9 in first inversion has its
third in the bass, not its ninth.

```pycon
>>> stacking_order((0, 2, 4, 7)), stacking_order((0, 5, 7, 10)), stacking_order((0, 7, 10))
((0, 4, 7, 2), (0, 5, 7, 10), (0, 7, 10))
```

* **Return type:**
  [`Tuple`](https://docs.python.org/3/library/typing.html#typing.Tuple)[[`int`](https://docs.python.org/3/builtins/functions.html#int), [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]


# _autosummary/leadchart.readers.html.md

# leadchart.readers

Readers from source formats to a [`LeadSheet`](_autosummary/leadchart.model.html.md#leadchart.model.LeadSheet).

Built in: [`hooktheory`](_autosummary/leadchart.readers.hooktheory.html.md#module-leadchart.readers.hooktheory) (TheoryTab JSON),
[`humdrum`](_autosummary/leadchart.readers.humdrum.html.md#module-leadchart.readers.humdrum) (`**kern` + `**harm`/`**harte`). With the
`music21` extra: [`music21_reader`](_autosummary/leadchart.readers.music21_reader.html.md#module-leadchart.readers.music21_reader) (MusicXML, ABC, MIDI,
RomanText, kern).

### Modules

| [`hooktheory`](_autosummary/leadchart.readers.hooktheory.html.md#module-leadchart.readers.hooktheory)         | Read a Hooktheory TheoryTab segment (Sheet Sage release) into a `LeadSheet`.               |
|---------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------|
| [`humdrum`](_autosummary/leadchart.readers.humdrum.html.md#module-leadchart.readers.humdrum)               | Read a Humdrum lead sheet (`**kern` melody + `**harm`/`**harte` harmony).                  |
| [`music21_reader`](_autosummary/leadchart.readers.music21_reader.html.md#module-leadchart.readers.music21_reader) | Read any score music21 reads (MusicXML/MXL, ABC, MIDI, RomanText, kern) into a lead sheet. |


# _autosummary/leadchart.readers.hooktheory.html.md

# leadchart.readers.hooktheory

Read a Hooktheory TheoryTab segment (Sheet Sage release) into a `LeadSheet`.

The input is one segment record as `scoreseek`’s `HooktheorySource.fetch` writes
it (a dict, or the path of its `.hooktheory.json`): the raw functional annotation
(`json`, `meta`) and the simplified one (`annotations`, `alignment`).

* Pitches come from the simplified annotation, where the dataset’s authors resolved
  every scale degree and chord function to pitch classes (key = tonic + scale steps,
  chord = root + stacked intervals + inversion). Its octaves are relative, so MIDI
  numbers are nominal (`meta["pitch_octave"] = "nominal"`, octave 0 = C4).
* The raw annotation adds what the simplified one drops: the section label, applied
  (secondary) chords, borrowed chords, stated extensions; chords are matched in order.
* With the raw annotation alone, melody and chords are derived from its scale
  degrees (octaves counted from the tonic, as the format does), applied chords built in
  the major scale of their target, suspensions, added and omitted tones applied.

Times are beats from 0 (the raw format counts from 1). Meters are as the source states
them (the raw `beatUnit` 1 is a quarter note).

### Functions

| [`from_raw`](_autosummary/leadchart.readers.hooktheory.html.md#leadchart.readers.hooktheory.from_raw)(rec)        | A lead sheet from the raw functional annotation alone.                           |
|-----------------------------------------------------------------------|----------------------------------------------------------------------------------|
| [`from_simplified`](_autosummary/leadchart.readers.hooktheory.html.md#leadchart.readers.hooktheory.from_simplified)(rec) | A lead sheet from a record that has the simplified `annotations`.                |
| [`read`](_autosummary/leadchart.readers.hooktheory.html.md#leadchart.readers.hooktheory.read)(record)         | A lead sheet from a Hooktheory segment record (dict or `.hooktheory.json` path). |

### leadchart.readers.hooktheory.from_raw(rec)

A lead sheet from the raw functional annotation alone.

* **Return type:**
  [`LeadSheet`](_autosummary/leadchart.model.html.md#leadchart.model.LeadSheet)

### leadchart.readers.hooktheory.from_simplified(rec)

A lead sheet from a record that has the simplified `annotations`.

* **Return type:**
  [`LeadSheet`](_autosummary/leadchart.model.html.md#leadchart.model.LeadSheet)

### leadchart.readers.hooktheory.read(record)

A lead sheet from a Hooktheory segment record (dict or `.hooktheory.json` path).

* **Return type:**
  [`LeadSheet`](_autosummary/leadchart.model.html.md#leadchart.model.LeadSheet)


# _autosummary/leadchart.readers.humdrum.html.md

# leadchart.readers.humdrum

Read a Humdrum lead sheet (`**kern` melody + `**harm`/`**harte` harmony).

Written for the CoCoPops corpus (RS200 and McGill Billboard subsets), whose files
align a melody (`**kern`), expert Roman numerals (`**harm`), Harte chord symbols
(`**harte`), form labels (`*>Verse`) and audio timestamps (`**timestamp`) on one
grid. General Humdrum readers (music21’s) misplace the melody in these files: the
RS200 subset gives rhythm by **timebase** (`*tb4`: every row lasts a quarter note)
rather than by note durations, so the grid is read here directly:

* a row’s duration is the timebase under `*tbN` (dotted and rational timebases
  included); otherwise it is the time to the earliest end among the events sounding
  (durations from `**kern`/`**harm` tokens, after any tie or slur opener);
  a row holding only grace notes takes no time;
* a melody note lasts its own duration, or, when the melody gives onsets only
  (RS200), until the next note and at most a bar (confidence 0.8); ties extend it;
* a chord lasts until the next harmony token; the `**harte` spine paired with the
  chosen `**harm` spine gives its pitches, and the numeral is kept as
  `Chord.source_rn`;
* key and meter come from the melody’s spine; section labels prefer Billboard’s
  `*>Label>Verse` over its `*>Letter>A`.

An applied numeral (`V7/V`) is read in the key of its target, which is kept as
`Chord.applied`, also when a `**harte` spine gives the pitches.

Times are in quarter notes; bars are counted from the barline of bar 1 (a pickup before
it is bar 0). When no barline is numbered 1 up to a bar after the first one, the whole
bars before the first are counted too, so that a file that opens without `=1` starts
with bar 1. Spine splits (`*^`/`*v`) are not supported (CoCoPops has none).

### Functions

| [`kern_pitch`](_autosummary/leadchart.readers.humdrum.html.md#leadchart.readers.humdrum.kern_pitch)(token)                         | The MIDI number of a `**kern` token (`c` = 60, `cc` = 72, `C` = 48), or None.   |
|--------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------|
| [`read`](_autosummary/leadchart.readers.humdrum.html.md#leadchart.readers.humdrum.read)(source, \*[, harm_spine, mode, ...]) | A lead sheet from a Humdrum file (path) or its text.                            |
| [`recip_duration`](_autosummary/leadchart.readers.humdrum.html.md#leadchart.readers.humdrum.recip_duration)(token)                     | The duration (in quarters) of a Humdrum `**recip` value, or None.               |

### leadchart.readers.humdrum.kern_pitch(token)

The MIDI number of a `**kern` token (`c` = 60, `cc` = 72, `C` = 48), or None.

```pycon
>>> kern_pitch("8cc#"), kern_pitch("B-"), kern_pitch("4r"), kern_pitch("[8e")
(73, 58, None, 64)
```

* **Return type:**
  [`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`int`](https://docs.python.org/3/builtins/functions.html#int)]

### leadchart.readers.humdrum.read(source, `*`, harm_spine=0, mode='auto', note_cap_bars=1.0)

A lead sheet from a Humdrum file (path) or its text.

* **Parameters:**
  * **source** ([`Union`](https://docs.python.org/3/library/typing.html#typing.Union)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`Path`](https://docs.python.org/3/library/pathlib.html#pathlib.Path)]) – A path, or the Humdrum text itself.
  * **harm_spine** ([`int`](https://docs.python.org/3/builtins/functions.html#int)) – Which `**harm` spine gives the numerals when there are several
    (RS200 has two analysts; 0 is the first). The `**harte` spine paired with
    it gives the chord tones.
  * **mode** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – How a key’s mode is read. `"case"`: the Humdrum convention (`*C:`
    major, `*c:` minor). `"infer"`: the tonic from the file, major or
    minor from the pitch content (`KeyRegion.mode_source == "inferred"`).
    `"auto"` (default): `"case"` when the file writes any lowercase key or
    mode, else `"infer"` (an all-uppercase file, such as the RS200 subset,
    may only be naming tonics).
  * **note_cap_bars** ([`float`](https://docs.python.org/3/builtins/functions.html#float)) – When the melody has no durations (RS200 writes onsets only), a
    note lasts until the next one but at most this many bars, with confidence
    0.8 (`meta["note_offsets"] == "next_onset"`).
* **Return type:**
  [`LeadSheet`](_autosummary/leadchart.model.html.md#leadchart.model.LeadSheet)

Times are quarter notes from the start of the file; bar 1 starts at its barline, or,
when that is not there, whole bars before the first one (anything before bar 1 is a
pickup, bar 0).

### leadchart.readers.humdrum.recip_duration(token)

The duration (in quarters) of a Humdrum `**recip` value, or None.

Openers before the number (`[` tie, `(` slur, `{` phrase) are skipped;
`N%M` is a rational duration (`M` whole notes in `N` parts).

```pycon
>>> recip_duration("8cc#"), recip_duration("4.r"), recip_duration("[8B"), recip_duration("(16f")
(Fraction(1, 2), Fraction(3, 2), Fraction(1, 2), Fraction(1, 4))
>>> recip_duration("3%2"), recip_duration("0"), recip_duration("-VII"), recip_duration("b")
(Fraction(8, 3), Fraction(8, 1), None, None)
```

* **Return type:**
  [`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`Fraction`](https://docs.python.org/3/library/fractions.html#fractions.Fraction)]


# _autosummary/leadchart.readers.music21_reader.html.md

# leadchart.readers.music21_reader

Read any score music21 reads (MusicXML/MXL, ABC, MIDI, RomanText, kern) into a lead sheet.

Needs the `music21` extra (`pip install leadchart[music21]`).

* **Chords**: the score’s chord symbols (MusicXML `<harmony>`, ABC `"Am"`) when it
  has them (confidence 1.0); a RomanText analysis’s numerals (1.0); otherwise a
  harmonic reduction: `chordify` the score, keep one chord per bar-beat change, and
  label it (confidence 0.5).
* **Melody**: the skyline ([`leadchart.infer.skyline()`](_autosummary/leadchart.infer.html.md#leadchart.infer.skyline)) of the part named like a
  melody, else of the likeliest one ([`leadchart.infer.melody_track()`](_autosummary/leadchart.infer.html.md#leadchart.infer.melody_track)): a part that a
  piano accompanies goes before the piano, and an upper staff before the lower ones.
* **Key**: the score’s key signature or key, else Krumhansl-Schmuckler on the melody
  and chords ([`leadchart.infer.find_key()`](_autosummary/leadchart.infer.html.md#leadchart.infer.find_key)).

Everything is read at sounding pitch: a part for a transposing instrument, its chord
symbols and its key are those that are heard. A “no chord” mark ends the chord before it.

Times are music21 offsets (quarter notes). A first measure that is shorter than its
meter is a pickup, bar 0.

### Functions

| [`from_score`](_autosummary/leadchart.readers.music21_reader.html.md#leadchart.readers.music21_reader.from_score)(score, \*[, meta])   | A lead sheet from a music21 Score (or Stream).                                     |
|----------------------------------------------------------------------------------|------------------------------------------------------------------------------------|
| [`parse`](_autosummary/leadchart.readers.music21_reader.html.md#leadchart.readers.music21_reader.parse)(source, \*\*kwargs)       | Parse a file path (or music21-parsable text) into a music21 Score.                 |
| [`read`](_autosummary/leadchart.readers.music21_reader.html.md#leadchart.readers.music21_reader.read)(source, \*\*kwargs)        | A lead sheet from a file music21 can parse (MusicXML, ABC, MIDI, RomanText, kern). |

### leadchart.readers.music21_reader.from_score(score, `*`, meta=None)

A lead sheet from a music21 Score (or Stream).

* **Return type:**
  [`LeadSheet`](_autosummary/leadchart.model.html.md#leadchart.model.LeadSheet)

### leadchart.readers.music21_reader.parse(source, \*\*kwargs)

Parse a file path (or music21-parsable text) into a music21 Score.

### leadchart.readers.music21_reader.read(source, \*\*kwargs)

A lead sheet from a file music21 can parse (MusicXML, ABC, MIDI, RomanText, kern).

* **Return type:**
  [`LeadSheet`](_autosummary/leadchart.model.html.md#leadchart.model.LeadSheet)


# _autosummary/leadchart.writers.html.md

# leadchart.writers

Writers from a [`LeadSheet`](_autosummary/leadchart.model.html.md#leadchart.model.LeadSheet) to other formats.

### Modules

| [`midi`](_autosummary/leadchart.writers.midi.html.md#module-leadchart.writers.midi)   | Write a lead sheet as a two-track MIDI file (melody, chords), with `mido`.   |
|---------------------------------------------------------------------------------------|------------------------------------------------------------------------------|


# _autosummary/leadchart.writers.midi.html.md

# leadchart.writers.midi

Write a lead sheet as a two-track MIDI file (melody, chords), with `mido`.

Needs the `midi` extra (`pip install leadchart[midi]`). Chords are voiced as
close position above C3 with the bass an octave below; the beat is a quarter note
at `tempo` BPM unless the lead sheet has an audio alignment, whose mean tempo is used.

### Functions

| [`to_midi`](_autosummary/leadchart.writers.midi.html.md#leadchart.writers.midi.to_midi)(sheet, \*[, tempo, ticks_per_beat])   | The lead sheet as Standard MIDI File bytes (track 1 melody, track 2 chords).   |
|------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------|

### leadchart.writers.midi.to_midi(sheet, `*`, tempo=None, ticks_per_beat=480)

The lead sheet as Standard MIDI File bytes (track 1 melody, track 2 chords).

* **Return type:**
  [`bytes`](https://docs.python.org/3/builtins/stdtypes.html#bytes)


# about-this-build.html.md

# About this build

This documentation was built on **2026-12-23 18:50 UTC** from commit 16ecca2 on branch main, for **leadchart 0.0.5** (from pyproject.toml).

#### NOTE
Nothing suggests a mismatch: the tree was clean at the commit above, and the documented version is the one on PyPI.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | 16ecca241d15c1ff4642bb2c2683bfa6a6a3d09f |
| Branch              | main                                     |
| Tags at this commit | none                                     |
| Working tree        | clean                                    |
| Remote              | https://github.com/thorwhalen/leadchart  |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | thorwhalen/leadchart                                                          |
| Run          | 51411060145                                                                   |
| Ref          | refs/heads/main                                                               |
| Event commit | 16ecca241d15c1ff4642bb2c2683bfa6a6a3d09f (in the history of the built commit) |

## Tools

|          |         |
|----------|---------|
| epythet  | 0.2.32  |
| Sphinx   | 9.1.1   |
| docutils | 0.22.4  |
| Python   | 3.12.16 |

## Configuration as resolved

|               |                           |
|---------------|---------------------------|
| theme         | auto (Sphinx theme furo)  |
| accent        | #7b3a7f                   |
| api_generator | autosummary               |
| ignore        | tests/, scrap/, examples/ |
| agent_outputs | true                      |
| aggregates    | md                        |
| ai_artifacts  | true                      |

## Package on PyPI

Latest release: 0.0.5, the same as the documented version.

## Reproduce

```bash
git clone https://github.com/thorwhalen/leadchart && cd leadchart
git checkout 16ecca241d15c1ff4642bb2c2683bfa6a6a3d09f
pip install "epythet==0.2.32"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).


