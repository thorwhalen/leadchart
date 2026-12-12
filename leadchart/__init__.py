"""leadchart: one lead-sheet model for melody-over-harmony analysis, and casts to it.

>>> from leadchart import LeadSheet, Note, Chord, KeyRegion, Scale
>>> sheet = LeadSheet(
...     keys=(KeyRegion(0, tonic_pc=0, scale=Scale.named("major")),),
...     chords=(Chord(0, 4, root_pc=5, pcs=(0, 4, 7)),),
...     notes=(Note(0, 1, pitch=69),),
... )
>>> sheet.scale_degree(sheet.notes[0]), sheet.roman(sheet.chords[0])
('6', 'IV')

Read any supported format with :func:`cast` (``cast(path)`` returns a lead sheet), or
a specific reader from :mod:`leadchart.readers`.
"""

from leadchart.model import (
    Chord,
    KeyRegion,
    LeadSheet,
    MeterRegion,
    Note,
    Scale,
    Section,
    pitch_class,
)
from leadchart.casts import cast, graph, kind_of, kinds, make_graph, register_kind
from leadchart import theory, infer

__all__ = [
    "LeadSheet",
    "Note",
    "Chord",
    "KeyRegion",
    "MeterRegion",
    "Scale",
    "Section",
    "pitch_class",
    "cast",
    "graph",
    "kind_of",
    "make_graph",
    "kinds",
    "register_kind",
    "theory",
    "infer",
]
