"""The format cast graph: kinds and edges on an ``i2.castgraph.TransformationGraph``.

Every format is a *kind*; every reader or writer is an *edge*; :data:`LEADSHEET` is
the hub, so any reader reaches any writer through it. A kind also has a *detector*
(``obj -> bool``) and a priority, so :func:`kind_of` recognises an object without a
closed list: a new reader adds itself with :func:`register_kind` and an edge, and no
caller changes. Edges whose codec is an optional extra (music21, mido) are registered
when the extra is installed, and import it only when used.

Built-in kinds:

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

>>> sorted(k for k in kinds() if k.startswith("hook"))
['hooktheory_json', 'hooktheory_path']
>>> kind_of({"annotations": [{"namespace": "chord"}], "file_metadata": {}})  # a JAMS dict
Traceback (most recent call last):
...
TypeError: Unknown music format for dict: ...
"""

from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Callable, Dict, List, Tuple

from i2.castgraph import TransformationGraph

from leadchart.model import LeadSheet
from leadchart.readers import hooktheory, humdrum

LEADSHEET = "leadsheet"

#: kind -> (detector, priority); higher priorities are tried first.
_DETECTORS: Dict[str, Tuple[Callable[[object], bool], int]] = {}


def register_kind(kind: str, detect: Callable[[object], bool], *, priority: int = 0):
    """Make :func:`kind_of` recognise ``kind`` (and add it to graphs made afterwards)."""
    _DETECTORS[kind] = (detect, priority)


def kinds() -> List[str]:
    """The registered kinds."""
    return list(_DETECTORS)


def kind_of(obj) -> str:
    """The kind of ``obj``: the highest-priority detector that accepts it."""
    for kind, (detect, _) in sorted(_DETECTORS.items(), key=lambda kv: -kv[1][1]):
        try:
            if detect(obj):
                return kind
        except Exception:  # a detector never breaks detection
            continue
    raise TypeError(f"Unknown music format for {type(obj).__name__}: {str(obj)[:80]!r}")


def _suffix(*suffixes):
    def detect(obj):
        return isinstance(obj, (str, Path)) and str(obj).lower().endswith(suffixes)

    return detect


def _is_hooktheory_record(obj) -> bool:
    if not isinstance(obj, dict):
        return False
    ann, raw = obj.get("annotations"), obj.get("json")
    return (isinstance(ann, dict) and ("melody" in ann or "harmony" in ann)) or (
        isinstance(raw, dict) and ("chords" in raw or "notes" in raw)
    )


register_kind(LEADSHEET, lambda x: isinstance(x, LeadSheet), priority=100)
register_kind(
    "leadsheet_dict",
    lambda x: isinstance(x, dict) and "chords" in x and "notes" in x and "keys" in x,
    priority=50,
)
register_kind("hooktheory_json", _is_hooktheory_record, priority=50)
register_kind("hooktheory_path", _suffix(".hooktheory.json"), priority=20)
register_kind("humdrum_path", _suffix(".hum", ".krn", ".harm"), priority=10)
register_kind("musicxml_path", _suffix(".musicxml", ".xml", ".mxl"), priority=10)
register_kind("abc_path", _suffix(".abc"), priority=10)
register_kind("midi_path", _suffix(".mid", ".midi"), priority=10)
register_kind("romantext_path", _suffix(".rntxt"), priority=10)
register_kind(
    "midi_bytes", lambda x: isinstance(x, bytes) and x[:4] == b"MThd", priority=50
)
register_kind(
    "music21_score", lambda x: type(x).__module__.startswith("music21"), priority=5
)


def _only(ctx, *names) -> dict:
    """The part of a cast's context that one edge understands."""
    return {k: v for k, v in (ctx or {}).items() if k in names}


def _has(module: str) -> bool:
    return importlib.util.find_spec(module) is not None


def make_graph() -> TransformationGraph:
    """A fresh cast graph with every registered kind and every edge whose codec is installed."""
    g = TransformationGraph()
    for kind, (detect, _) in _DETECTORS.items():
        g.add_node(kind, isa=detect)

    g.add_edge(LEADSHEET, "leadsheet_dict", lambda s, ctx: s.to_dict())
    g.add_edge("leadsheet_dict", LEADSHEET, lambda d, ctx: LeadSheet.from_dict(d))
    g.add_edge("hooktheory_json", LEADSHEET, lambda r, ctx: hooktheory.read(r))
    g.add_edge("hooktheory_path", "hooktheory_json", lambda p, ctx: hooktheory._load(p))
    g.add_edge(
        "humdrum_path",
        LEADSHEET,
        lambda p, ctx: humdrum.read(
            p, **_only(ctx, "harm_spine", "mode", "note_cap_bars")
        ),
    )

    if _has("music21"):

        def from_score(s, ctx):
            from leadchart.readers import music21_reader

            return music21_reader.from_score(s)

        def parse(p, ctx):
            from leadchart.readers import music21_reader

            return music21_reader.parse(p)

        g.add_edge("music21_score", LEADSHEET, from_score)
        for kind in ("musicxml_path", "abc_path", "midi_path", "romantext_path"):
            g.add_edge(kind, "music21_score", parse, cost=2.0)

    if _has("mido"):

        def to_midi(s, ctx):
            from leadchart.writers.midi import to_midi

            return to_midi(s, **_only(ctx, "tempo", "ticks_per_beat"))

        g.add_node(
            "midi_bytes", isa=lambda x: isinstance(x, bytes) and x[:4] == b"MThd"
        )
        g.add_edge(LEADSHEET, "midi_bytes", to_midi)
    return g


#: The default graph (add edges to it, or make your own with :func:`make_graph`).
graph = make_graph()


def cast(
    obj, to_kind: str = LEADSHEET, *, from_kind: str = None, graph=None, **context
):
    """Cast ``obj`` to ``to_kind`` (default: a lead sheet) along the cheapest path.

    ``from_kind`` defaults to :func:`kind_of`; ``context`` is passed to every edge
    (e.g. ``cast(path, mode="case")`` for the Humdrum reader).
    """
    g = graph if graph is not None else globals()["graph"]
    return g.transform(
        obj, to_kind, from_kind=from_kind or kind_of(obj), context=context or None
    )
