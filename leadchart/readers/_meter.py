"""What the readers that count in quarter notes share about meters."""


def pulse_in_quarters(beats: int, unit: int) -> float:
    """The felt beat of a ``beats``/``unit`` meter: a dotted note in compound meters.

    >>> pulse_in_quarters(6, 8), pulse_in_quarters(3, 8), pulse_in_quarters(4, 4)
    (1.5, 1.5, 1.0)
    """
    is_compound = beats in (6, 9, 12) and unit in (4, 8, 16) or (beats, unit) == (3, 8)
    return 3 * 4 / unit if is_compound else 1.0
