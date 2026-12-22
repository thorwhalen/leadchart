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
