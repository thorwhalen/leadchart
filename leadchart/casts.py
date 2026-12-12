"""The format cast graph: kinds and edges on an ``i2.castgraph.TransformationGraph``.

Every format is a *kind*; every reader or writer is an *edge*; :data:`LEADSHEET` is
the hub, so any reader reaches any writer through it. Edges whose codec is an
optional extra (music21, mido) are registered only when the import succeeds.

Kinds:

| kind | what the object is |
|---|---|
| ``leadsheet`` | a :class:`~leadchart.model.LeadSheet` |
| ``leadsheet_dict`` | its JSON-ready dict (:meth:`~leadchart.model.LeadSheet.to_dict`) |
| ``hooktheory_json`` | a Hooktheory segment record (dict) |
| ``hooktheory_path`` | a ``.hooktheory.json`` file path |
| ``humdrum_path`` | a ``.hum``/``.krn``/``.harm`` file path |
| ``music21_score`` | a music21 Stream (extra) |
| ``musicxml_path``, ``abc_path``, ``midi_path``, ``romantext_path`` | file paths (extra) |
| ``midi_bytes`` | Standard MIDI File bytes (writer, extra) |

>>> sorted(k for k in KINDS if k.startswith("hook"))
['hooktheory_json', 'hooktheory_path']
"""

from __future__ import annotations

from pathlib import Path

from i2.castgraph import TransformationGraph

from leadchart.model import LeadSheet
from leadchart.readers import hooktheory, humdrum

LEADSHEET = "leadsheet"

#: Path kinds by file extension.
EXTENSIONS = {
    ".hooktheory.json": "hooktheory_path",
    ".hum": "humdrum_path",
    ".krn": "humdrum_path",
    ".harm": "humdrum_path",
    ".musicxml": "musicxml_path",
    ".xml": "musicxml_path",
    ".mxl": "musicxml_path",
    ".abc": "abc_path",
    ".mid": "midi_path",
    ".midi": "midi_path",
    ".rntxt": "romantext_path",
}


def _has_suffix(*suffixes):
    def isa(obj):
        return isinstance(obj, (str, Path)) and str(obj).lower().endswith(suffixes)

    return isa


def kind_of(obj) -> str:
    """The kind of ``obj`` (a lead sheet, a record, or a path by its extension)."""
    if isinstance(obj, LeadSheet):
        return LEADSHEET
    if isinstance(obj, dict):
        if "annotations" in obj or "json" in obj:
            return "hooktheory_json"
        if "notes" in obj and "chords" in obj:
            return "leadsheet_dict"
    if isinstance(obj, (str, Path)):
        name = str(obj).lower()
        for ext, kind in EXTENSIONS.items():
            if name.endswith(ext):
                return kind
    if type(obj).__module__.startswith("music21"):
        return "music21_score"
    raise TypeError(f"Unknown music format for {type(obj).__name__}: {str(obj)[:80]!r}")


def make_graph() -> TransformationGraph:
    """A fresh cast graph with every edge whose codec is importable."""
    g = TransformationGraph()
    g.add_node(LEADSHEET, isa=lambda x: isinstance(x, LeadSheet))
    g.add_node("leadsheet_dict", isa=lambda x: isinstance(x, dict) and "chords" in x)
    g.add_node(
        "hooktheory_json", isa=lambda x: isinstance(x, dict) and "annotations" in x
    )
    for ext, kind in EXTENSIONS.items():
        g.add_node(
            kind, isa=_has_suffix(*[e for e, k in EXTENSIONS.items() if k == kind])
        )

    g.add_edge(LEADSHEET, "leadsheet_dict", lambda s, ctx: s.to_dict())
    g.add_edge("leadsheet_dict", LEADSHEET, lambda d, ctx: LeadSheet.from_dict(d))
    g.add_edge("hooktheory_json", LEADSHEET, lambda r, ctx: hooktheory.read(r))
    g.add_edge("hooktheory_path", "hooktheory_json", lambda p, ctx: hooktheory._load(p))
    g.add_edge("humdrum_path", LEADSHEET, lambda p, ctx: humdrum.read(p))

    try:  # music21 extra
        import music21  # noqa: F401

        from leadchart.readers import music21_reader as m21r

        g.add_edge("music21_score", LEADSHEET, lambda s, ctx: m21r.from_score(s))
        for kind in ("musicxml_path", "abc_path", "midi_path", "romantext_path"):
            g.add_edge(kind, "music21_score", lambda p, ctx: m21r.parse(p), cost=2.0)
    except ImportError:
        pass

    try:  # midi extra
        import mido  # noqa: F401

        from leadchart.writers.midi import to_midi

        g.add_edge(LEADSHEET, "midi_bytes", lambda s, ctx: to_midi(s, **(ctx or {})))
    except ImportError:
        pass
    return g


#: The default graph (built on import; add edges to it, or make your own).
graph = make_graph()
KINDS = frozenset(graph._kinds)


def cast(
    obj, to_kind: str = LEADSHEET, *, from_kind: str = None, graph=None, **context
):
    """Cast ``obj`` to ``to_kind`` (default: a lead sheet) along the cheapest path.

    ``from_kind`` defaults to :func:`kind_of`; ``context`` is passed to every edge.
    """
    g = graph if graph is not None else globals()["graph"]
    return g.transform(
        obj, to_kind, from_kind=from_kind or kind_of(obj), context=context or None
    )
