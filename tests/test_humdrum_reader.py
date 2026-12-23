"""Applied numerals and the place of bar 1 in Humdrum files, on small invented ones."""

import pytest

import leadchart as lc
from leadchart.readers import humdrum


def _rows(*rows):
    return "\n".join("\t".join(row.split()) for row in rows) + "\n"


def _chords(*numerals, key="*C:", harte=None):
    """The sheet of whole-note ``numerals``, with a ``**harte`` column when it is given."""
    spines = ["**harm", *(["**harte"] if harte else []), "**kern"]
    n = len(spines)
    body = [
        " ".join([f"1{rn}", *([harte[i]] if harte else []), "1c"])
        for i, rn in enumerate(numerals)
    ]
    text = _rows(" ".join(spines), " ".join([key] * n), *body, " ".join(["*-"] * n))
    return humdrum.read(text)


# ------------------------------------------------------------------ applied chords


@pytest.mark.parametrize(
    "numeral, root, pcs, applied, roman",
    [
        ("V/V", 2, (0, 4, 7), "V", "V/V"),
        ("V7/V", 2, (0, 4, 7, 10), "V", "V7/V"),
        ("V7/ii", 9, (0, 4, 7, 10), "ii", "V7/ii"),
        ("viio7/V", 6, (0, 3, 6, 9), "V", "vii°7/V"),
        ("V/-VI", 3, (0, 4, 7), "bVI", "V/bVI"),
        ("IV/IV", 10, (0, 4, 7), "IV", "IV/IV"),
        ("V/V/V", 9, (0, 4, 7), "II", "V/II"),
    ],
)
def test_an_applied_numeral_is_read(numeral, root, pcs, applied, roman):
    sheet = _chords("I", numeral)
    chord = sheet.chords[1]
    assert (chord.root_pc, chord.pcs, chord.applied) == (root, pcs, applied)
    assert chord.source_rn == numeral and sheet.roman(chord) == roman


def test_an_applied_numeral_is_read_in_its_key():
    sheet = _chords("V7/V", key="*E-:")
    assert sheet.chords[0].root_pc == 5 and sheet.roman(sheet.chords[0]) == "V7/V"


def test_the_inversion_is_that_of_the_applied_chord():
    sheet = _chords("V7b/V", harte=None)
    chord = sheet.chords[0]
    assert (chord.root_pc, chord.inversion, chord.bass) == (2, 1, 6)
    assert sheet.roman(chord) == "V65/V"
    beside = _chords("V7b/V", harte=["D:7/3"]).chords[0]
    assert (beside.inversion, beside.bass, beside.applied) == (1, 6, "V")


def test_a_chord_with_a_symbol_keeps_what_it_is_applied_to():
    sheet = _chords("V7/V", "V7", harte=["D:7", "G:7"])
    assert [c.applied for c in sheet.chords] == ["V", ""]
    assert [sheet.roman(c) for c in sheet.chords] == ["V7/V", "V7"]


def test_a_target_that_is_no_numeral_is_not_guessed():
    assert [c.source_rn for c in _chords("I", "V/x").chords] == ["I"]
    chord = _chords("V/x", harte=["D:7"]).chords[0]
    assert (chord.root_pc, chord.applied) == (2, "")


def test_an_applied_chord_survives_a_round_trip():
    sheet = _chords("V7/V")
    assert lc.cast(lc.cast(sheet, "leadsheet_dict")) == sheet


# ------------------------------------------------------------------ where bar 1 is


def _bars(*rows, meter="*M4/4"):
    sheet = humdrum.read(_rows("**kern", meter, *rows, "*-"))
    return [sheet.bar_beat(n.onset) for n in sheet.notes]


def test_a_whole_bar_before_the_barline_of_bar_two_is_bar_one():
    assert _bars("1c", "=2", "2d", "2e", "=3", "1f") == [(1, 1), (2, 1), (2, 3), (3, 1)]


def test_a_whole_bar_before_the_barline_of_bar_one_is_a_pickup():
    assert _bars("1c", "=1", "1d", "=2", "1e") == [(0, 1), (1, 1), (2, 1)]


def test_less_than_a_bar_before_the_first_barline_is_a_pickup():
    assert _bars("4c", "=1", "1d") == [(0, 4), (1, 1)]
    assert _bars("4c", "=2", "1d") == [(0, 4), (1, 1)]
    assert _bars("4c", "=", "1d") == [(0, 4), (1, 1)]


def test_a_pickup_and_a_bar_before_the_first_barline():
    assert _bars("4c", "1d", "=2", "1e") == [(0, 4), (1, 1), (2, 1)]


def test_an_excerpt_begins_with_bar_one():
    assert _bars("2.c", "=17", "2.d", meter="*M3/4") == [(1, 1), (2, 1)]
    assert _bars("=17", "1c", "=18", "1d") == [(1, 1), (2, 1)]


def test_a_meter_that_changes_at_the_first_barline_keeps_its_place():
    assert _bars("1c", "=2", "*M3/4", "2.d", "=3", "2.e") == [(1, 1), (2, 1), (3, 1)]


def test_a_pickup_after_an_opening_barline_is_a_pickup():
    for opening in ("=0", "=-"):
        assert _bars(opening, "4c", "=1", "1d", "=2", "1e") == [(0, 4), (1, 1), (2, 1)]


def test_a_second_barline_one_far_on_does_not_count():
    assert _bars("1c", "=2", "1d", "=3", "1e", "=1", "1f") == [
        (n, 1) for n in (1, 2, 3, 4)
    ]


def test_a_meter_that_changes_before_the_first_barline_is_followed():
    assert _bars("1c", "*M3/4", "2.d", "2.e", "=4", "2.f") == [
        (n, 1) for n in (1, 2, 3, 4)
    ]


def test_a_meter_that_is_first_stated_at_the_first_barline_holds_before_it():
    assert _bars("2.c", "=2", "*M3/4", "2.d", "=3", "2.e", meter="*") == [
        (1, 1),
        (2, 1),
        (3, 1),
    ]


@pytest.mark.parametrize(
    "harte", [None, ["C:min", "C:7", "C:7", "F:min", "G:7", "C:min"]]
)
def test_a_chord_applied_to_the_fourth_degree_does_not_make_a_minor_tune_major(harte):
    sheet = _chords("i", "V7/iv", "V7/iv", "iv", "V7", "i", harte=harte)
    assert (sheet.keys[0].scale.name, sheet.keys[0].confidence) == ("aeolian", 1.0)


def test_a_meter_that_is_first_stated_after_some_bars_starts_where_it_is():
    after = ["*M3/4", "2.f", "=5", "2.g"]
    assert _bars("=1", "1c", "=2", "1d", "=3", *after, meter="*") == [
        (n, 1) for n in (1, 2, 3, 4)
    ]
    assert _bars("1c", "=2", "1d", "=3", "1e", "=4", *after, meter="*") == [
        (n, 1) for n in (1, 2, 3, 4, 5)
    ]


@pytest.mark.parametrize(
    "meter, bar", [("*M3/4", "2."), ("*M2/4", "2"), ("*M6/8", "2.")]
)
def test_a_meter_that_the_bars_before_it_show_holds_for_them_too(meter, bar):
    rows = ["=2", f"{bar}d", "=3", meter, f"{bar}e", "=4", f"{bar}f"]
    for opening in (["=1"], []):
        assert _bars(*opening, f"{bar}c", *rows, meter="*") == [
            (n, 1) for n in (1, 2, 3, 4)
        ]
