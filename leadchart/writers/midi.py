"""Write a lead sheet as a two-track MIDI file (melody, chords), with ``mido``.

Needs the ``midi`` extra (``pip install leadchart[midi]``). Chords are voiced as
close position above C3 with the bass an octave below; the beat is a quarter note
at ``tempo`` BPM unless the lead sheet has an audio alignment, whose mean tempo is used.
"""

from __future__ import annotations

from typing import Optional

from leadchart.model import LeadSheet

KIND = "midi_bytes"


def _mido():
    try:
        import mido
    except ImportError as e:  # pragma: no cover - depends on the environment
        raise ImportError(
            "Writing MIDI needs mido: pip install 'leadchart[midi]'"
        ) from e
    return mido


def _tempo(sheet: LeadSheet, default: float) -> float:
    bt = sheet.beat_times
    if len(bt) >= 2 and bt[-1][0] > bt[0][0] and bt[-1][1] > bt[0][1]:
        return 60.0 * (bt[-1][0] - bt[0][0]) / (bt[-1][1] - bt[0][1])
    return default


def to_midi(
    sheet: LeadSheet, *, tempo: Optional[float] = None, ticks_per_beat: int = 480
) -> bytes:
    """The lead sheet as Standard MIDI File bytes (track 1 melody, track 2 chords)."""
    import io

    mido = _mido()
    bpm = tempo or _tempo(sheet, 100.0)
    f = mido.MidiFile(ticks_per_beat=ticks_per_beat)

    def track(name, events, channel, program):
        tr = mido.MidiTrack()
        tr.append(mido.MetaMessage("track_name", name=name, time=0))
        if name == "melody":
            tr.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm), time=0))
        tr.append(
            mido.Message("program_change", program=program, channel=channel, time=0)
        )
        msgs = []
        for start, end, pitches in events:
            for p in pitches:
                msgs.append((round(start * ticks_per_beat), 1, p))
                msgs.append((round(end * ticks_per_beat), 0, p))
        msgs.sort(key=lambda m: (m[0], m[1]))
        now = 0
        for tick, on, p in msgs:
            kind = "note_on" if on else "note_off"
            tr.append(
                mido.Message(
                    kind,
                    note=p,
                    velocity=80 if on else 0,
                    channel=channel,
                    time=tick - now,
                )
            )
            now = tick
        f.tracks.append(tr)

    track("melody", [(n.onset, n.offset, (n.pitch,)) for n in sheet.notes], 0, 0)
    chord_events = []
    for c in sheet.chords:
        root = 48 + c.root_pc
        voicing = tuple(root + i for i in sorted(c.pcs)) + (36 + c.bass,)
        chord_events.append((c.onset, c.offset, voicing))
    track("chords", chord_events, 1, 0)
    buf = io.BytesIO()
    f.save(file=buf)
    return buf.getvalue()
