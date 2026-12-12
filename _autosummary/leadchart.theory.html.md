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

**A note over a chord** (`note_over_chord`, rules version `RULES_VERSION`):
a chord tone is `R 3 5 7` (or `b3`, `b5`, `#5`, `6` for the chord’s own
tones); otherwise the note is named as an upper structure (`b9 9 #9 11 #11 b13 13`)
and classed by the chord-scale rule: a tone a \*\*half step above a chord tone is an
avoid note\*\*, one a whole step above is an available **tension**, altered tensions
(`b9 #9 #11 b13`) are available on dominant sevenths only; an unstated seventh is a
tension.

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

| [`PENTATONIC_UNION`](#leadchart.theory.PENTATONIC_UNION)   | 1 2 b3 3 4 5 6 b7.                                         |
|---------------------------------------------------------------------|------------------------------------------------------------|
| [`SCALES`](#leadchart.theory.SCALES)             | Canonical scale names -> semitone offsets above the tonic. |

### Functions

| [`canonical_scale_name`](#leadchart.theory.canonical_scale_name)(name)                 | The registry name of a scale (`"harmonicMinor"` -> `"harmonic_minor"`).         |
|---------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------|
| [`chord_quality`](#leadchart.theory.chord_quality)(chord)                       | The triad family of a chord: `maj min dim aug sus2 sus4 5` or `none`.           |
| [`chord_seventh`](#leadchart.theory.chord_seventh)(chord)                       | The seventh a chord states: `none b7 maj7 bb7` (`6` for a sixth chord).         |
| [`chord_tone_name`](#leadchart.theory.chord_tone_name)(iv, chord)                 | The name of a chord's tone `iv` semitones above its root, in that chord.        |
| [`note_over_chord`](#leadchart.theory.note_over_chord)(pitch, \*, root, chord)    | `(role, class)` of a note over a chord (rules version `RULES_VERSION`).         |
| [`numeral_root`](#leadchart.theory.numeral_root)(numeral)                      | Semitones above the tonic of a numeral's root (major-referenced).               |
| [`roman_numeral`](#leadchart.theory.roman_numeral)(root_semi, chord, \*[, ...]) | A major-referenced Roman numeral: `<root><case><suffix><inversion>[/<target>]`. |
| [`scale_name_of`](#leadchart.theory.scale_name_of)(pcs)                         | The registry name of a set of offsets, or `""` when it is not a known scale.    |
| [`scale_named`](#leadchart.theory.scale_named)(name)                          | The semitone offsets of a scale by name (case, spaces, `-`, camelCase ignored). |
| [`sd_label`](#leadchart.theory.sd_label)(sd_semi, \*[, tonic, reference])  | The scale-degree label of a pitch (or semitones above `tonic`).                 |
| [`triad_pcs`](#leadchart.theory.triad_pcs)(chord)                           | The bare triad of a chord (root, third, fifth), as semitones above the root.    |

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
>>> chord_tone_name(9, (0, 3, 6, 9)), chord_tone_name(5, (0, 5, 7)), chord_tone_name(11, (0, 4, 7, 11))
('bb7', '4', '7')
```

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### leadchart.theory.note_over_chord(pitch, , root, chord)

`(role, class)` of a note over a chord (rules version `RULES_VERSION`).

`chord` is the chord’s tones as semitones above its root (`(0, 4, 7, 10)` for a
dominant seventh). `class` is `chord_tone`, `tension`, `avoid` or
`outside`, by the chord-scale rules:

* avoid: a half step above a chord tone (`11` over major, `b13` over minor,
  `b9` over anything but a dominant), and the third over a sus4 chord;
* altered tensions (`b9 #9 #11 b13`) are tensions over a dominant (`3` or
  `sus4` with `b7`), and outside elsewhere, except the Lydian `#11` over a
  major chord and `b13` over a half-diminished chord;
* an unstated seventh (`b7` or `7` over a triad) is a tension.

Whether an `outside` note is a blue note of the key is a key-level question.

```pycon
>>> note_over_chord(65, root=60, chord=(0, 4, 7)), note_over_chord(70, root=60, chord=(0, 3, 6, 9))
(('11', 'avoid'), ('b7', 'avoid'))
>>> note_over_chord(64, root=60, chord=(0, 5, 7)), note_over_chord(61, root=60, chord=(0, 5, 7, 10))
(('3', 'avoid'), ('b9', 'tension'))
```

* **Return type:**
  [`Tuple`](https://docs.python.org/3/library/typing.html#typing.Tuple)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]

### leadchart.theory.numeral_root(numeral)

Semitones above the tonic of a numeral’s root (major-referenced).

```pycon
>>> numeral_root("V"), numeral_root("ii"), numeral_root("bVII7"), numeral_root("#iv°7")
(7, 2, 10, 6)
```

* **Return type:**
  [`int`](https://docs.python.org/3/builtins/functions.html#int)

### leadchart.theory.roman_numeral(root_semi, chord, , inversion=0, target=None)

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

### leadchart.theory.sd_label(sd_semi, , tonic=0, reference=(0, 2, 4, 5, 7, 9, 11))

The scale-degree label of a pitch (or semitones above `tonic`).

The label keeps the degree number of the usual chromatic spelling (`b2 b3 #4 b6
b7` around major), altered from the `reference` scale’s step of that number.

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### leadchart.theory.triad_pcs(chord)

The bare triad of a chord (root, third, fifth), as semitones above the root.

* **Return type:**
  [`Tuple`](https://docs.python.org/3/library/typing.html#typing.Tuple)[[`int`](https://docs.python.org/3/builtins/functions.html#int), [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]
