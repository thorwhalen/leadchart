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

| [`kern_pitch`](#leadchart.readers.humdrum.kern_pitch)(token)                         | The MIDI number of a `**kern` token (`c` = 60, `cc` = 72, `C` = 48), or None.   |
|--------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------|
| [`read`](#leadchart.readers.humdrum.read)(source, \*[, harm_spine, mode, ...]) | A lead sheet from a Humdrum file (path) or its text.                            |
| [`recip_duration`](#leadchart.readers.humdrum.recip_duration)(token)                     | The duration (in quarters) of a Humdrum `**recip` value, or None.               |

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
  [`LeadSheet`](leadchart.model.html.md#leadchart.model.LeadSheet)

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
