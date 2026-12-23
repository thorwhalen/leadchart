"""Readers and casts on small synthetic inputs (no corpus downloads)."""

import pytest

import leadchart as lc
from leadchart.readers import humdrum, hooktheory

# A Hooktheory segment record in the shape scoreseek's HooktheorySource writes.
HOOK = {
    "id": "abc",
    "meta": {"artist": "The Beatles", "song": "Let It Be", "section": "Verse"},
    "youtube": {"id": "yt"},
    "json": {
        "keys": [{"beat": 1, "scale": "major", "tonic": "C"}],
        "notes": [
            {"sd": "5", "octave": 0, "beat": 1, "duration": 1, "isRest": False},
            {"sd": "6", "octave": 0, "beat": 2, "duration": 1, "isRest": False},
            {"sd": "3", "octave": 0, "beat": 5, "duration": 2, "isRest": False},
        ],
        "chords": [
            {"root": 1, "beat": 1, "duration": 4, "type": 5, "inversion": 0},
            {
                "root": 5,
                "beat": 5,
                "duration": 4,
                "type": 5,
                "inversion": 0,
                "applied": 5,
            },
        ],
        "meters": [{"beat": 1, "numBeats": 4, "beatUnit": 1}],
    },
    "annotations": {
        "keys": [
            {
                "beat": 0,
                "tonic_pitch_class": 0,
                "scale_degree_intervals": [2, 2, 1, 2, 2, 2],
            }
        ],
        "meters": [{"beat": 0, "beats_per_bar": 4, "beat_unit": 4}],
        "melody": [
            {"onset": 0, "offset": 1, "octave": 0, "pitch_class": 7},
            {"onset": 1, "offset": 2, "octave": 0, "pitch_class": 9},
            {"onset": 4, "offset": 6, "octave": 0, "pitch_class": 4},
        ],
        "harmony": [
            {
                "onset": 0,
                "offset": 4,
                "root_pitch_class": 0,
                "root_position_intervals": [4, 3],
                "inversion": 0,
            },
            {
                "onset": 4,
                "offset": 8,
                "root_pitch_class": 2,
                "root_position_intervals": [4, 3],
                "inversion": 0,
            },
        ],
    },
    "alignment": {"refined": {"beats": [0, 8], "times": [10.0, 14.0]}},
}


def test_hooktheory_simplified_with_functional_extras():
    s = hooktheory.read(HOOK)
    assert [s.scale_degree(n) for n in s.notes] == ["5", "6", "3"]
    assert [s.roman(c) for c in s.chords] == ["I", "V/V"]
    assert s.sections[0].label == "Verse" and s.meta["title"] == "Let It Be"
    assert s.seconds(4) == 12.0


def test_hooktheory_raw_alone_builds_applied_chords_and_octaves():
    raw = {k: v for k, v in HOOK.items() if k != "annotations"}
    s = hooktheory.read(raw)
    assert [s.scale_degree(n) for n in s.notes] == ["5", "6", "3"]
    assert [s.roman(c) for c in s.chords] == ["I", "V/V"] and s.meta[
        "skipped_chords"
    ] == 0
    assert s.chords[1].root_pc == 2  # D, the dominant of G


def test_hooktheory_raw_octaves_suspensions_and_compound_meter():
    rec = {
        "json": {
            "keys": [{"beat": 1, "scale": "major", "tonic": "F#"}],
            "notes": [
                {"sd": "5", "octave": -1, "beat": 1, "duration": 1},
                {"sd": "1", "octave": 0, "beat": 2, "duration": 1},
                {"sd": "5", "octave": 0, "beat": 3, "duration": 1},
                {"sd": "1", "octave": 0, "beat": None, "duration": 1},
            ],
            "chords": [
                {"root": 5, "beat": 1, "duration": 3, "type": 7, "suspensions": [4]},
                {
                    "root": 1,
                    "beat": 4,
                    "duration": 3,
                    "type": 5,
                    "inversion": 1,
                    "adds": [9],
                },
            ],
            "meters": [{"beat": 1, "numBeats": 6, "beatUnit": 1}],
        }
    }
    s = hooktheory.read(rec)
    assert [n.pitch for n in s.notes] == [61, 66, 73]  # C#4 F#4 C#5: no octave wrap
    assert [s.roman(c) for c in s.chords] == ["V7sus4", "I6"]
    assert s.chords[1].bass == 10  # first inversion: the third (A#), not the ninth
    assert (s.meters[0].beat_unit, s.meters[0].pulse) == (4, 1.0)  # as stated


HUM = """!!!OTL: Test Song
!!!COC: Nobody
**harm\t**harte\t**kern\t**timestamp
*>Verse\t*>Verse\t*>Verse\t*>Verse
*M4/4\t*M4/4\t*M4/4\t*
*C:\t*C:\t*C:\t*
*tb4\t*tb4\t*tb4\t*
I\tC:maj\t.\t0.0
.\t.\tg\t.
.\t.\ta\t.
.\t.\t.\t.
=2\t=2\t=2\t=2
V7\tG:7\t[b\t2.0
.\t.\tb]\t.
*>Chorus\t*>Chorus\t*>Chorus\t*>Chorus
-VII\tBb:maj\tcc\t3.0
.\t.\tr\t.
*-\t*-\t*-\t*-
"""


def test_humdrum_timebase_grid():
    s = humdrum.read(HUM)
    assert [(n.onset, n.offset, n.pitch) for n in s.notes] == [
        (1.0, 2.0, 67),
        (2.0, 4.0, 69),  # sustains over the null row
        (4.0, 6.0, 71),  # the tie extends it
        (6.0, 7.0, 72),  # ended by the rest
    ]
    assert [(c.source_rn, s.roman(c)) for c in s.chords] == [
        ("I", "I"),
        ("V7", "V7"),
        ("-VII", "bVII"),
    ]
    assert [x.label for x in s.sections] == ["Verse", "Chorus"]
    assert s.meta["title"] == "Test Song" and s.seconds(6.0) == 3.0


def test_humdrum_durations_without_timebase():
    text = "**harm\t**kern\n*C:\t*C:\n2I\t4c\n.\t4e\n2V\t2d\n*-\t*-\n"
    s = humdrum.read(text)
    assert [(n.onset, n.pitch) for n in s.notes] == [(0.0, 60), (1.0, 64), (2.0, 62)]
    assert [(c.onset, c.offset) for c in s.chords] == [(0.0, 2.0), (2.0, 4.0)]


def test_cast_round_trips_and_kinds(tmp_path):
    s = lc.cast(HOOK)
    assert lc.cast(lc.cast(s, "leadsheet_dict")) == s
    p = tmp_path / "x.hum"
    p.write_text(HUM)
    assert lc.kind_of(p) == "humdrum_path" and lc.cast(p).meta["title"] == "Test Song"
    with pytest.raises(TypeError):
        lc.kind_of(object())


def test_midi_write_then_read_back(tmp_path):
    pytest.importorskip("mido")
    pytest.importorskip("music21")
    s = lc.cast(HOOK)
    path = tmp_path / "x.mid"
    path.write_bytes(lc.cast(s, "midi_bytes"))
    back = lc.cast(path)
    assert [n.pitch for n in back.notes] == [n.pitch for n in s.notes]
    assert all(c.confidence == 0.5 for c in back.chords)  # inferred by reduction


def _score(*parts):
    """A score of ``(name, id, pitches)``; an id like "P1-Staff1" makes a staff of P1."""
    m21 = pytest.importorskip("music21")
    score = m21.stream.Score()
    for name, id_, pitches in parts:
        part = m21.stream.PartStaff() if "-Staff" in id_ else m21.stream.Part()
        part.partName, part.id = name, id_
        for pitch in pitches:
            part.append(m21.note.Note(pitch, quarterLength=1))
        score.insert(0, part)
    return score


def _melody(*parts):
    from leadchart.readers.music21_reader import from_score

    return [n.pitch for n in from_score(_score(*parts)).notes]


RIGHT, LEFT = ("Piano", "P1-Staff1"), ("Piano", "P1-Staff2")


@pytest.mark.parametrize(
    "right, left",
    [([72, 74, 76, 77], [36, 43, 36, 43]), ([79, 81, 79, 81], [60, 55, 60, 55])],
)
def test_the_melody_of_a_piano_is_in_its_upper_staff(right, left):
    assert _melody((*RIGHT, right), (*LEFT, left)) == right


def test_the_key_is_found_with_both_staves():
    from leadchart.readers.music21_reader import from_score

    right = [74, 69, 74, 69]  # D and A: the third is in the left hand
    minor, major = (
        from_score(_score((*RIGHT, right), (*LEFT, left))).keys
        for left in ([50, 53, 57, 53], [50, 54, 57, 54])
    )
    assert minor != major


def test_two_parts_with_one_name_and_id_are_two_instruments():
    guitar = "Guitar", "Guitar"  # music21 gives a named part of MusicXML its name as id
    tune = [64, 67, 69, 67]
    assert _melody((*guitar, [52, 52, 52, 52]), (*guitar, tune)) == tune


def test_an_accompanied_part_goes_before_the_piano():
    flute, right, left = [76, 79, 76, 74], [67, 64, 67, 64], [48, 55, 48, 55]
    piano = (*RIGHT, right), (*LEFT, left)
    assert _melody(("Flute", "P2", flute), *piano) == flute
    assert _melody(*piano, ("Tenor", "P2", [60, 62, 60, 59])) == [60, 62, 60, 59]
    assert _melody(("Bass", "P2", [36, 43, 36, 43]), *piano) == right
    assert (
        _melody(("Flute", "P2", flute), *piano, ("Vocal", "P3", [60, 60, 60, 60]))
        == [60] * 4
    )


@pytest.mark.parametrize("name", ["Voice", "Violin"])
def test_the_first_of_two_equal_parts_is_the_melody(name):
    upper, lower = (
        [77, 77, 77, 77],
        [57, 57, 57, 57],
    )  # equally far from the vocal range
    assert _melody((name, "P1", upper), (name, "P2", lower)) == upper


def test_a_stream_without_parts_is_read():
    m21 = pytest.importorskip("music21")
    from leadchart.readers.music21_reader import from_score

    stream = m21.stream.Stream(
        [m21.note.Note(p, quarterLength=1) for p in (60, 62, 64)]
    )
    assert [n.pitch for n in from_score(stream).notes] == [60, 62, 64]


def test_a_part_named_like_the_second_of_another_is_kept():
    from leadchart.readers.music21_reader import _tracks

    parts = _score(("A", "1", [60]), ("A (2)", "2", [61]), ("A", "3", [62])).parts
    assert [n[0].pitch for n in _tracks(parts).values()] == [60, 61, 62]


def test_humdrum_ties_graces_pickup_and_labels():
    text = "\n".join(
        [
            "**harm\t**kern",
            "*M4/4\t*M4/4",
            "*c:\t*c:",
            "1r\t1r",  # a pickup bar before =1
            "=1\t=1",
            "*>Letter>A\t*>Letter>A",
            "*>Label>Verse\t*>Label>Verse",
            "2i\t[2c",  # a tie start carries its duration
            ".\t8qd",  # a grace note takes no time
            "2V\t2c]",
            "=2\t=2",
            "1i\t1e-",
            "=3\t=3",
            "*-\t*-",
        ]
    )
    s = humdrum.read(text)
    assert [(n.onset, n.offset, n.pitch) for n in s.notes] == [
        (4.0, 8.0, 60),
        (8.0, 12.0, 63),
    ]
    assert [(c.onset, c.source_rn) for c in s.chords] == [
        (4.0, "i"),
        (6.0, "V"),
        (8.0, "i"),
    ]
    assert (
        s.bar_beat(4.0) == (1, 1.0)
        and s.bar_beat(8.0) == (2, 1.0)
        and s.bar_beat(0)[0] == 0
    )
    assert [x.label for x in s.sections] == ["Verse"]
    assert s.keys[0].scale.name == "aeolian" and s.keys[0].mode_source == "annotated"


def test_humdrum_dotted_timebase_and_missing_path():
    s = humdrum.read("**kern\n*tb4.\n4c\n4d\n*-\n")
    assert [n.onset for n in s.notes] == [0.0, 1.5]
    with pytest.raises(FileNotFoundError):
        humdrum.read("no/such/file.hum")
