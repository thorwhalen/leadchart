# leadchart.writers.midi

Write a lead sheet as a two-track MIDI file (melody, chords), with `mido`.

Needs the `midi` extra (`pip install leadchart[midi]`). Chords are voiced as
close position above C3 with the bass an octave below; the beat is a quarter note
at `tempo` BPM unless the lead sheet has an audio alignment, whose mean tempo is used.

### Functions

| [`to_midi`](#leadchart.writers.midi.to_midi)(sheet, \*[, tempo, ticks_per_beat])   | The lead sheet as Standard MIDI File bytes (track 1 melody, track 2 chords).   |
|------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------|

### leadchart.writers.midi.to_midi(sheet, `*`, tempo=None, ticks_per_beat=480)

The lead sheet as Standard MIDI File bytes (track 1 melody, track 2 chords).

* **Return type:**
  [`bytes`](https://docs.python.org/3/builtins/stdtypes.html#bytes)
