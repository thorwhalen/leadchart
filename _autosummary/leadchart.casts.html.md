# leadchart.casts

The format cast graph: kinds and edges on an `i2.castgraph.TransformationGraph`.

Every format is a *kind*; every reader or writer is an *edge*; `LEADSHEET` is
the hub, so any reader reaches any writer through it. A kind also has a *detector*
(`obj -> bool`) and a priority, so [`kind_of()`](#leadchart.casts.kind_of) recognises an object without a
closed list: a new reader adds itself with [`register_kind()`](#leadchart.casts.register_kind) and an edge, and no
caller changes. Edges whose codec is an optional extra (music21, mido) are registered
when the extra is installed, and import it only when used.

Built-in kinds:

kind | what the object is |
<br/>

```
|---|
```

—|
| `leadsheet` | a [`LeadSheet`](leadchart.model.html.md#leadchart.model.LeadSheet) |
| `leadsheet_dict` | its JSON-ready dict ([`to_dict()`](leadchart.model.html.md#leadchart.model.LeadSheet.to_dict)) |
| `hooktheory_json` | a Hooktheory segment record (dict) |
| `hooktheory_path` | a `.hooktheory.json` file path |
| `humdrum_path` | a `.hum`/`.krn`/`.harm` file path |
| `music21_score` | a music21 Stream (extra) |
| `musicxml_path`, `abc_path`, `midi_path`, `romantext_path` | file paths (extra) |
| `midi_bytes` | Standard MIDI File bytes (writer, extra) |

```pycon
>>> sorted(k for k in kinds() if k.startswith("hook"))
['hooktheory_json', 'hooktheory_path']
>>> kind_of({"annotations": [{"namespace": "chord"}], "file_metadata": {}})  # a JAMS dict
Traceback (most recent call last):
...
TypeError: Unknown music format for dict: ...
```

### Module Attributes

| [`graph`](#leadchart.casts.graph)   | The default graph (add edges to it, or make your own with [`make_graph()`](#leadchart.casts.make_graph)).   |
|----------------------------------------------------------|-----------------------------------------------------------------------------------------------------------------------------|

### Functions

| [`cast`](#leadchart.casts.cast)(obj[, to_kind, from_kind, graph])      | Cast `obj` to `to_kind` (default: a lead sheet) along the cheapest path.                                                 |
|----------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------|
| [`kind_of`](#leadchart.casts.kind_of)(obj)                                | The kind of `obj`: the highest-priority detector that accepts it.                                                        |
| [`kinds`](#leadchart.casts.kinds)()                                     | The registered kinds.                                                                                                    |
| [`make_graph`](#leadchart.casts.make_graph)()                                | A fresh cast graph with every registered kind and every edge whose codec is installed.                                   |
| [`register_kind`](#leadchart.casts.register_kind)(kind, detect, \*[, priority]) | Make [`kind_of()`](#leadchart.casts.kind_of) recognise `kind` (and add it to graphs made afterwards). |

### leadchart.casts.cast(obj, to_kind='leadsheet', `*`, from_kind=None, graph=None, \*\*context)

Cast `obj` to `to_kind` (default: a lead sheet) along the cheapest path.

`from_kind` defaults to [`kind_of()`](#leadchart.casts.kind_of); `context` is passed to every edge
(e.g. `cast(path, mode="case")` for the Humdrum reader).

### leadchart.casts.graph *= <i2.castgraph.TransformationGraph object>*

The default graph (add edges to it, or make your own with [`make_graph()`](#leadchart.casts.make_graph)).

### leadchart.casts.kind_of(obj)

The kind of `obj`: the highest-priority detector that accepts it.

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### leadchart.casts.kinds()

The registered kinds.

* **Return type:**
  [`List`](https://docs.python.org/3/library/typing.html#typing.List)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]

### leadchart.casts.make_graph()

A fresh cast graph with every registered kind and every edge whose codec is installed.

* **Return type:**
  `TransformationGraph`

### leadchart.casts.register_kind(kind, detect, `*`, priority=0)

Make [`kind_of()`](#leadchart.casts.kind_of) recognise `kind` (and add it to graphs made afterwards).
