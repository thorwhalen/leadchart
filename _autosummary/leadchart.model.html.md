# leadchart.model

The lead-sheet model: key regions, meter, sections, chords and melody, beat-timed.

A [`LeadSheet`](#leadchart.model.LeadSheet) is the hub every format is cast to and from. Times are in
**beats** of the source’s beat unit (`MeterRegion.beat_unit`: quarters for Humdrum
and music21, the counted beat for Hooktheory), from 0 at the start of the excerpt; [`LeadSheet.bar_beat()`](#leadchart.model.LeadSheet.bar_beat) gives the bar/beat view and
[`LeadSheet.seconds()`](#leadchart.model.LeadSheet.seconds) the audio time when the source carries an alignment.

Pitch content is absolute (pitch classes and MIDI numbers); functional labels
(scale degree, Roman numeral, chord-tone role) are *views* computed from the local
key with [`leadchart.theory`](leadchart.theory.html.md#module-leadchart.theory), so a source’s own labels are kept beside them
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

| [`pitch_class`](#leadchart.model.pitch_class)(name)   | `"F#"` -> 6 (also `Gb`, `E#`, `Cb`...).                                   |
|----------------------------------------------------------------------|---------------------------------------------------------------------------|
| [`stacking_order`](#leadchart.model.stacking_order)(pcs) | Chord tones in thirds order (root, third, fifth, seventh, then the rest). |

### Classes

| [`Chord`](#leadchart.model.Chord)(onset, offset, root_pc, pcs[, ...])     | A chord: absolute root, tones as semitones above the root, bass, and provenance.   |
|------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------|
| [`KeyRegion`](#leadchart.model.KeyRegion)(onset, tonic_pc, scale[, ...])      | From `onset` on, the tonic is `tonic_pc` and the scale is `scale`.                 |
| [`LeadSheet`](#leadchart.model.LeadSheet)([notes, chords, keys, meters, ...]) | A lead sheet: everything beat-timed, sorted by onset.                              |
| [`MeterRegion`](#leadchart.model.MeterRegion)(onset, beats_per_bar[, ...])      | From `onset` on, bars have `beats_per_bar` beats of `beat_unit` (4 = quarter).     |
| [`Note`](#leadchart.model.Note)(onset, offset, pitch[, confidence])      | A melody note.                                                                     |
| [`Scale`](#leadchart.model.Scale)(pcs[, name])                            | A scale: its semitone offsets above the tonic, and a name when it is a known one.  |
| [`Section`](#leadchart.model.Section)(onset, offset, label)                 | A labelled span: `Verse`, `Chorus`.                                                |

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
  [`Tuple`](https://docs.python.org/3/library/typing.html#typing.Tuple)[[`Note`](#leadchart.model.Note), [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]

#### chords

The harmony.

* **Type:**
  [`Tuple`](https://docs.python.org/3/library/typing.html#typing.Tuple)[[`Chord`](#leadchart.model.Chord), [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]

#### keys

Key regions (local keys); the first applies from the start.

* **Type:**
  [`Tuple`](https://docs.python.org/3/library/typing.html#typing.Tuple)[[`KeyRegion`](#leadchart.model.KeyRegion), [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]

#### meters

Meter regions.

* **Type:**
  [`Tuple`](https://docs.python.org/3/library/typing.html#typing.Tuple)[[`MeterRegion`](#leadchart.model.MeterRegion), [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]

#### sections

Labelled spans.

* **Type:**
  [`Tuple`](https://docs.python.org/3/library/typing.html#typing.Tuple)[[`Section`](#leadchart.model.Section), [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]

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
  [`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`Chord`](#leadchart.model.Chord)]

#### *classmethod* from_dict(d)

Inverse of [`to_dict()`](#leadchart.model.LeadSheet.to_dict).

* **Return type:**
  [`LeadSheet`](#leadchart.model.LeadSheet)

#### key_at(t)

The key region in force at beat `t`.

* **Return type:**
  [`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`KeyRegion`](#leadchart.model.KeyRegion)]

#### meter_at(t)

The meter in force at beat `t`.

* **Return type:**
  [`MeterRegion`](#leadchart.model.MeterRegion)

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
  [`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`Section`](#leadchart.model.Section)]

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
  [`Scale`](#leadchart.model.Scale)

#### *classmethod* named(name)

A registry scale by name (`"major"`, `"dorian"`, `"harmonicMinor"`…).

* **Return type:**
  [`Scale`](#leadchart.model.Scale)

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
