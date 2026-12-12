# leadchart: where it lives (pkg-gate record, 2026-12-12)

verdict: build-new, public, `$PP/t/leadchart`. A small lead-sheet model core; music21, partitura and symusic are optional extras behind the casts.

why: no fleet member or library models a bar/beat-timed lead sheet (key regions, sections, chord events with numeral and inversion, melody with scale degrees). The fleet's music members are a symbol layer (chordsym, chordseq), a text-anchored song (songleaf), or audio pipelines (accompy, audiate, denote); music21 and partitura are general score models.

fleet:
- chordseq: compose (do not extend): `roman.py` to_roman/parse_roman is the numeral view.
- chordsym: compose: chord parsing, pitch classes, Key.
- songleaf: not a home (lyric character offsets, heavy core); its ChordPro becomes a songleaf->leadchart cast registered by songleaf.
- accompy, audiate, tonal: not a home (generation/audio; heavy cores).
- scoreseek: the first consumer (sources return paths).
- denote: gap: `denote/keys.py` (Krumhansl/Temperley, audio-free) should move to chordsym (issue to file).
- lacing: compose (extra) for JAMS.
- i2.castgraph: the registry (TransformationGraph); no music code in i2.

candidates: music21 BSD-3 extra [music21] (ABC chords, RomanText, chordify+RN, KS key); partitura Apache-2.0 extra [partitura]; symusic MIT (native) extra [midi]; jams ISC via lacing[jams]; avoid muspy (stale), ms3 (GPL), musicir, chordparser.

core deps: i2, chordsym, chordseq. Built-in small parsers: Hooktheory JSON, POP909 chord txt, Humdrum **harm spine. Each extra adds its edges only when its import succeeds; inferred values carry a confidence.

names: leadchart (chosen; free on PyPI, npm, crates, GitHub), leadsheaf, tunesheet.
