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

| [`from_raw`](#leadchart.readers.hooktheory.from_raw)(rec)        | A lead sheet from the raw functional annotation alone.                           |
|-----------------------------------------------------------------------|----------------------------------------------------------------------------------|
| [`from_simplified`](#leadchart.readers.hooktheory.from_simplified)(rec) | A lead sheet from a record that has the simplified `annotations`.                |
| [`read`](#leadchart.readers.hooktheory.read)(record)         | A lead sheet from a Hooktheory segment record (dict or `.hooktheory.json` path). |

### leadchart.readers.hooktheory.from_raw(rec)

A lead sheet from the raw functional annotation alone.

* **Return type:**
  [`LeadSheet`](leadchart.model.html.md#leadchart.model.LeadSheet)

### leadchart.readers.hooktheory.from_simplified(rec)

A lead sheet from a record that has the simplified `annotations`.

* **Return type:**
  [`LeadSheet`](leadchart.model.html.md#leadchart.model.LeadSheet)

### leadchart.readers.hooktheory.read(record)

A lead sheet from a Hooktheory segment record (dict or `.hooktheory.json` path).

* **Return type:**
  [`LeadSheet`](leadchart.model.html.md#leadchart.model.LeadSheet)
