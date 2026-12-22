"""Theory views and inference."""

import pytest

from leadchart import infer, theory
from leadchart.model import Note


def test_note_over_chord_rules_v2():
    maj, dom7, minor = (0, 4, 7), (0, 4, 7, 10), (0, 3, 7)
    role = lambda p, ch: theory.note_over_chord(p, root=0, chord=ch)  # noqa: E731
    assert role(5, maj) == ("11", "avoid")
    assert role(5, dom7) == ("11", "avoid")
    assert role(1, dom7) == ("b9", "tension") and role(1, maj) == ("b9", "avoid")
    assert role(3, maj) == ("#9", "outside") and role(3, dom7) == ("#9", "tension")
    assert role(8, minor) == ("b13", "avoid") and role(5, minor) == ("11", "tension")
    assert role(11, dom7) == ("7", "avoid")  # natural 7 against a stated b7
    assert role(10, maj) == ("b7", "tension")  # an unstated seventh
    assert role(10, (0, 4, 7, 11)) == (
        "b7",
        "outside",
    )  # against a stated major seventh
    assert role(2, (0, 5, 7, 10, 2)) == ("9", "chord_tone")  # the 9 of C9sus4
    assert theory.RULES_VERSION == 2


def test_sd_labels_major_and_mode_relative():
    assert [theory.sd_label(p) for p in range(12)] == [
        "1",
        "b2",
        "2",
        "b3",
        "3",
        "4",
        "#4",
        "5",
        "b6",
        "6",
        "b7",
        "7",
    ]
    assert theory.sd_label(11, reference=theory.AEOLIAN) == "#7"
    assert theory.sd_label(3, reference=theory.MINOR_PENTATONIC) == "b3"


def test_find_key_and_skyline():
    a_minor = [
        Note(i, i + 1, p) for i, p in enumerate([57, 60, 64, 57, 59, 60, 62, 64, 57])
    ]
    key = infer.find_key(a_minor)
    assert (key.tonic_pc, key.scale.name) == (9, "aeolian")
    assert infer.find_key([]) is None
    assert infer.key_scores([1.0] * 12)[0] == (
        0.0,
        0,
        "ionian",
    )  # a tie: the lower tonic
    assert infer.PROFILES["temperley"][0][0] == 5.0  # (major, minor), tonic first
    poly = [Note(0, 2, 60), Note(0, 2, 67), Note(1, 3, 72)]
    assert [(n.onset, n.offset, n.pitch) for n in infer.skyline(poly)] == [
        (0, 1, 67),
        (1, 3, 72),
    ]


def test_melody_track_by_name_then_by_score():
    tracks = {"Piano": [Note(0, 1, 48), Note(0, 1, 52)], "MELODY": [Note(0, 1, 67)]}
    assert infer.melody_track(tracks) == ("MELODY", 0.9)
    name, conf = infer.melody_track(
        {"a": [Note(0, 1, 40), Note(0, 1, 44)], "b": [Note(0, 1, 67), Note(1, 2, 69)]}
    )
    assert name == "b" and 0 < conf < 0.9


def test_a_profile_added_to_PROFILES_is_used_by_name(monkeypatch):
    only_b = tuple(float(pc == 11) for pc in range(12))
    monkeypatch.setitem(infer.PROFILES, "mine", (only_b, only_b))
    one_c = [Note(0, 1, 60)]
    assert infer.find_key(one_c, profile="mine").tonic_pc == 1  # C is C sharp's seventh
    assert infer.key_scores(infer.pc_histogram(one_c), profile="mine")[0][1] == 1
    with pytest.raises(ValueError, match="mine"):
        infer.find_key(one_c, profile="nope")


def test_names_that_come_from_chordsym_keep_their_arguments():
    assert theory.chord_tone_name(iv=9, chord=(0, 3, 6, 9)) == "bb7"
    assert set(theory.__all__) >= {"chord_tone_name", "note_over_chord", "sd_label"}
