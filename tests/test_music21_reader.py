"""What the music21 reader says of small invented scores: pitch, no chord, meter, bars."""

import pytest

from leadchart import Note, infer

m21 = pytest.importorskip("music21")

from leadchart.readers.music21_reader import from_score  # noqa: E402

B_FLAT = "<transpose><diatonic>-1</diatonic><chromatic>-2</chromatic></transpose>"
NO_CHORD = "<harmony><root><root-step>C</root-step></root><kind>none</kind></harmony>"


def _note(name, eighths):
    step, octave = name[0], name[-1]
    pitch = f"<pitch><step>{step}</step><octave>{octave}</octave></pitch>"
    return f"<note>{pitch}<duration>{eighths}</duration></note>"


def _symbol(root, kind="major"):
    return f"<harmony><root><root-step>{root}</root-step></root><kind>{kind}</kind></harmony>"


def _part(id_, measures, *, time="4/4", fifths=0, transpose="", first=1):
    beats, unit = time.split("/")
    attributes = (
        f"<attributes><divisions>2</divisions><key><fifths>{fifths}</fifths><mode>major</mode></key>"
        f"<time><beats>{beats}</beats><beat-type>{unit}</beat-type></time>{transpose}</attributes>"
    )
    bars = "".join(
        f'<measure number="{first + i}">{"" if i else attributes}{body}</measure>'
        for i, body in enumerate(measures)
    )
    return f'<part id="{id_}">{bars}</part>'


def _read(*parts):
    names = "".join(
        f'<score-part id="P{i}"><part-name>Part {i}</part-name></score-part>'
        for i, _ in enumerate(parts, 1)
    )
    xml = f'<score-partwise version="3.1"><part-list>{names}</part-list>{"".join(parts)}</score-partwise>'
    return from_score(m21.converter.parse(xml, format="musicxml"))


def _spans(sheet):
    return [(c.onset, c.offset, c.symbol) for c in sheet.chords]


# ------------------------------------------------------------------ sounding pitch


def test_a_transposing_part_is_read_as_it_sounds():
    written = [_symbol("D") + _note("D5", 4) + _note("A4", 4)]
    clarinet = _part("P1", written, fifths=2, transpose=B_FLAT)
    sheet = _read(clarinet)
    assert [n.pitch for n in sheet.notes] == [72, 67]
    assert [(c.root_pc, c.symbol) for c in sheet.chords] == [(0, "C")]
    assert [k.tonic_pc for k in sheet.keys] == [0]
    assert [sheet.scale_degree(n) for n in sheet.notes] == ["1", "5"]


def test_a_transposing_part_agrees_with_its_reduction_and_the_other_parts():
    clarinet = _part("P1", [_note("D5", 8)], fifths=2, transpose=B_FLAT)
    piano = _part("P2", [_note("C3", 8)])
    for parts in ((clarinet, piano), (piano, clarinet)):
        sheet = _read(*parts)
        assert {k.tonic_pc for k in sheet.keys} == {0}
        assert [c.pcs for c in sheet.chords] == [(0,)]
        assert {n.pitch % 12 for n in sheet.notes} == {0}


def test_the_score_that_is_read_is_left_as_it_was():
    part = m21.stream.Part([m21.instrument.Clarinet(), m21.note.Note("D5")])
    part.atSoundingPitch = False
    score = m21.stream.Score([part])
    score.atSoundingPitch = False
    assert [n.pitch for n in from_score(score).notes] == [72]
    assert [n.nameWithOctave for n in score.flatten().notes] == ["D5"]


# ------------------------------------------------------------------ no chord


def test_no_chord_ends_the_chord_before_it():
    bars = [
        _symbol("C") + _note("C5", 4) + NO_CHORD + _note("E5", 4),
        _note("C5", 8),
        _symbol("G") + _note("D5", 8),
    ]
    sheet = _read(_part("P1", bars))
    assert _spans(sheet) == [(0, 2, "C"), (8, 12, "G")]
    assert sheet.chord_at(3) is None and sheet.chord_at(5) is None


def test_a_score_that_begins_and_ends_with_no_chord():
    bars = [
        NO_CHORD + _note("C5", 8),
        _symbol("C") + _note("C5", 8),
        NO_CHORD + _note("C5", 8),
    ]
    assert _spans(_read(_part("P1", bars))) == [(4, 8, "C")]


@pytest.mark.parametrize("chord_first", [True, False])
def test_a_chord_goes_before_no_chord_at_the_same_time(chord_first):
    marks = (
        [_symbol("C"), NO_CHORD] if chord_first else [NO_CHORD, _symbol("C")]
    )  # one in each part
    parts = [_part(f"P{i}", [m + _note("C5", 8)]) for i, m in enumerate(marks, 1)]
    assert _spans(_read(*parts)) == [(0, 4, "C")]


# ------------------------------------------------------------------ pulse and bars


@pytest.mark.parametrize(
    "time, pulse", [("6/8", 1.5), ("3/8", 1.5), ("6/4", 3), ("3/4", 1), ("2/2", 1)]
)
def test_compound_meters_have_their_pulse(time, pulse):
    beats, unit = map(int, time.split("/"))
    sheet = _read(_part("P1", [_note("C5", beats * 8 // unit)] * 2, time=time))
    meter = sheet.meters[0]
    assert (meter.beats_per_bar, meter.pulse) == (beats * 4 / unit, pulse)


def test_bars_are_counted_from_after_a_pickup():
    bars = [_note("G4", 1), _note("C5", 6), _note("D5", 6)]
    sheet = _read(_part("P1", bars, time="6/8", first=0))
    assert [n.onset for n in sheet.notes] == [0, 0.5, 3.5]
    assert [sheet.bar_beat(n.onset) for n in sheet.notes] == [(0, 3.5), (1, 1), (2, 1)]


def test_a_full_first_bar_is_bar_one():
    sheet = _read(_part("P1", [_note("C5", 8), _note("D5", 8)]))
    assert [sheet.bar_beat(n.onset) for n in sheet.notes] == [(1, 1), (2, 1)]


def test_a_change_of_meter_after_a_pickup_keeps_its_place():
    m = m21.stream.Measure, m21.meter.TimeSignature, m21.note.Note
    bars = [
        m[0]([m[1]("4/4"), m[2]("G4")], number=0),
        m[0]([m[2]("C5", quarterLength=4)], number=1),
        m[0]([m[1]("3/4"), m[2]("D5", quarterLength=3)], number=2),
        m[0]([m[2]("E5", quarterLength=3)], number=3),
    ]
    part = m21.stream.Part()
    for bar in bars:
        part.append(bar)
    sheet = from_score(m21.stream.Score([part]))
    assert [(x.onset, x.beats_per_bar) for x in sheet.meters] == [(1, 4), (5, 3)]
    assert [sheet.bar_beat(t)[0] for t in (0, 1, 5, 8)] == [0, 1, 2, 3]


# ------------------------------------------------------------------ the top voice


def _top(*notes):
    return [
        (n.onset, n.offset, n.pitch) for n in infer.skyline([Note(*n) for n in notes])
    ]


def test_a_voice_that_moves_under_a_held_note_is_not_the_top_one():
    assert _top((0, 4, 72), (0, 1, 60), (1, 2, 62), (2, 4, 64)) == [(0, 4, 72)]


def test_a_note_is_cut_when_a_higher_one_enters():
    assert _top((0, 4, 60), (1, 2, 72), (2, 3, 71)) == [
        (0, 1, 60),
        (1, 2, 72),
        (2, 3, 71),
    ]


def test_a_lower_note_that_lasts_longer_is_heard_when_the_higher_one_ends():
    assert _top((0, 1.25, 72), (1, 2, 71)) == [(0, 1.25, 72), (1.25, 2, 71)]
    # but a higher one that enters first cuts it, as any other
    assert _top((0, 2, 72), (1, 4, 60), (2, 3, 74)) == [(0, 2, 72), (2, 3, 74)]
    assert _top((0, 2, 72), (1, 4, 60), (1.5, 3, 74)) == [(0, 1.5, 72), (1.5, 3, 74)]
    assert _top((0, 2, 72), (1, 4, 60), (1.5, 3, 62)) == [(0, 2, 72), (2, 3, 62)]


def test_a_note_struck_again_while_it_sounds_is_two_notes():
    assert _top((0, 2, 72), (1, 2, 72)) == [(0, 1, 72), (1, 2, 72)]


def test_a_note_that_is_never_heard_cuts_nothing():
    assert _top((0, 4, 72), (1, 6, 60), (2, 3, 62)) == [(0, 4, 72), (4, 6, 60)]


def _measures(*lengths, name="C5"):
    part = m21.stream.Part()
    for i, length in enumerate(lengths):
        notes = [m21.note.Note(name, quarterLength=length)] if length else []
        part.append(m21.stream.Measure(notes, number=i))
    part.getElementsByClass(m21.stream.Measure)[0].insert(
        0, m21.meter.TimeSignature("4/4")
    )
    return part


def test_an_empty_measure_before_a_pickup_is_passed_over():
    sheet = from_score(m21.stream.Score([_measures(0, 1, 4, 4)]))
    assert [sheet.bar_beat(n.onset)[0] for n in sheet.notes] == [0, 1, 2]


def test_a_first_measure_that_is_full_in_another_part_is_no_pickup():
    parts = [_measures(3, 4), _measures(4, 4, name="C3")]
    sheet = from_score(m21.stream.Score(parts))
    assert sheet.meters[0].onset == 0


def test_a_part_that_says_nothing_in_a_pickup_does_not_cancel_it():
    melody, bass = _measures(1, 4, 4), _measures(0, 4, 4, name="C3")
    for m, at in zip(bass.getElementsByClass(m21.stream.Measure), (0, 4, 8)):
        bass.setElementOffset(m, at)  # as when the first one is padded to a whole bar
    sheet = from_score(m21.stream.Score([melody, bass]))
    assert sheet.meters[0].onset == 1


def test_a_part_of_a_single_full_measure_shows_that_the_first_one_is_no_pickup():
    sheet = from_score(m21.stream.Score([_measures(3, 4), _measures(4, name="C3")]))
    assert sheet.meters[0].onset == 0
