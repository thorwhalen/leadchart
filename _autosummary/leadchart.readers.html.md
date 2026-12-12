# leadchart.readers

Readers from source formats to a [`LeadSheet`](leadchart.model.html.md#leadchart.model.LeadSheet).

Built in: [`hooktheory`](leadchart.readers.hooktheory.html.md#module-leadchart.readers.hooktheory) (TheoryTab JSON),
[`humdrum`](leadchart.readers.humdrum.html.md#module-leadchart.readers.humdrum) (`**kern` + `**harm`/`**harte`). With the
`music21` extra: [`music21_reader`](leadchart.readers.music21_reader.html.md#module-leadchart.readers.music21_reader) (MusicXML, ABC, MIDI,
RomanText, kern).

### Modules

| [`hooktheory`](leadchart.readers.hooktheory.html.md#module-leadchart.readers.hooktheory)         | Read a Hooktheory TheoryTab segment (Sheet Sage release) into a `LeadSheet`.               |
|---------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------|
| [`humdrum`](leadchart.readers.humdrum.html.md#module-leadchart.readers.humdrum)               | Read a Humdrum lead sheet (`**kern` melody + `**harm`/`**harte` harmony).                  |
| [`music21_reader`](leadchart.readers.music21_reader.html.md#module-leadchart.readers.music21_reader) | Read any score music21 reads (MusicXML/MXL, ABC, MIDI, RomanText, kern) into a lead sheet. |
