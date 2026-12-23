# leadchart.readers.music21_reader

Read any score music21 reads (MusicXML/MXL, ABC, MIDI, RomanText, kern) into a lead sheet.

Needs the `music21` extra (`pip install leadchart[music21]`).

* **Chords**: the score’s chord symbols (MusicXML `<harmony>`, ABC `"Am"`) when it
  has them (confidence 1.0); a RomanText analysis’s numerals (1.0); otherwise a
  harmonic reduction: `chordify` the score, keep one chord per bar-beat change, and
  label it (confidence 0.5).
* **Melody**: the skyline ([`leadchart.infer.skyline()`](leadchart.infer.html.md#leadchart.infer.skyline)) of the part named like a
  melody, else of the likeliest one ([`leadchart.infer.melody_track()`](leadchart.infer.html.md#leadchart.infer.melody_track)): a part that a
  piano accompanies goes before the piano, and an upper staff before the lower ones.
* **Key**: the score’s key signature or key, else Krumhansl-Schmuckler on the melody
  and chords ([`leadchart.infer.find_key()`](leadchart.infer.html.md#leadchart.infer.find_key)).

Everything is read at sounding pitch: a part for a transposing instrument, its chord
symbols and its key are those that are heard. A “no chord” mark ends the chord before it.

Times are music21 offsets (quarter notes). A first measure that is shorter than its
meter is a pickup, bar 0.

### Functions

| [`from_score`](#leadchart.readers.music21_reader.from_score)(score, \*[, meta])   | A lead sheet from a music21 Score (or Stream).                                     |
|----------------------------------------------------------------------------------|------------------------------------------------------------------------------------|
| [`parse`](#leadchart.readers.music21_reader.parse)(source, \*\*kwargs)       | Parse a file path (or music21-parsable text) into a music21 Score.                 |
| [`read`](#leadchart.readers.music21_reader.read)(source, \*\*kwargs)        | A lead sheet from a file music21 can parse (MusicXML, ABC, MIDI, RomanText, kern). |

### leadchart.readers.music21_reader.from_score(score, `*`, meta=None)

A lead sheet from a music21 Score (or Stream).

* **Return type:**
  [`LeadSheet`](leadchart.model.html.md#leadchart.model.LeadSheet)

### leadchart.readers.music21_reader.parse(source, \*\*kwargs)

Parse a file path (or music21-parsable text) into a music21 Score.

### leadchart.readers.music21_reader.read(source, \*\*kwargs)

A lead sheet from a file music21 can parse (MusicXML, ABC, MIDI, RomanText, kern).

* **Return type:**
  [`LeadSheet`](leadchart.model.html.md#leadchart.model.LeadSheet)
