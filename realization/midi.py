"""Standard MIDI File type 0 export, with validation at the adapter boundary."""
from __future__ import annotations

import io
import json
from pathlib import Path

import mido
from jsonschema import Draft202012Validator

from .core import PPQ, canonical_json, effective_options, musical_hash

SCHEMA = Path(__file__).resolve().parents[1] / "schemas" / "realization.schema.json"


def validate_realization(result: dict) -> None:
    canonical_json(result)  # Reject NaN/Infinity, including non-musical suggestions.
    Draft202012Validator(json.loads(SCHEMA.read_text(encoding="utf-8"))).validate(result)
    if effective_options(result["options"]) != result["options"]:
        raise ValueError("Options must be normalized")
    total = result["duration_ticks"]
    if total != result["options"]["bars"] * 4 * PPQ or result["duration_beats"] != total / PPQ:
        raise ValueError("Clip length does not match options")
    if result["musical_sha256"] != musical_hash(result):
        raise ValueError("Musical checksum mismatch")
    if not result["events"] and not result["options"]["silence"]:
        raise ValueError("Empty clip requires intentional silence")
    if result["options"]["silence"] and result["events"]:
        raise ValueError("Intentional silence must contain no notes")
    gate = result["anti_recycling"]
    if (gate["requires_explicit_reprise"] or gate["detected_reference_motifs"]) and not gate["decision"]:
        raise ValueError("Quarantine requires explicit decision")
    if gate["decision"] != result["options"]["reprise"]:
        raise ValueError("Reprise decision does not match options")
    tempo = result["embedded_tempo_bpm"]
    expected = (round(96 * (1 - result["options"]["influence"]) + result["suggested_tempo_bpm"] * result["options"]["influence"], 3)
                if result["options"]["tempo_policy"] == "suggested" else None)
    if tempo != expected:
        raise ValueError("Tempo does not match policy")
    end = 0
    o = result["options"]
    for event in result["events"]:
        if event["start_tick"] < end or event["start_tick"] + event["duration_ticks"] > total:
            raise ValueError("Unsorted, overlapping or out-of-clip event")
        end = event["start_tick"] + event["duration_ticks"]
        if event["start_beat"] != event["start_tick"] / PPQ or event["duration_beats"] != event["duration_ticks"] / PPQ:
            raise ValueError("Beat values must match authoritative ticks")
        if event["channel"] != o["channel"] or not o["velocity_range"][0] <= event["velocity"] <= o["velocity_range"][1]:
            raise ValueError("Event channel/velocity does not match options")
        if o["mode"] == "rhythm":
            if event["pitch"] != o["root_midi"]:
                raise ValueError("Rhythm must use selected percussion note")
        elif not (o["root_midi"] <= event["pitch"] <= min(127, o["root_midi"] + o["register_span"]) and
                  (event["pitch"] - o["root_midi"]) % 12 in o["scale"]):
            raise ValueError("Pitch outside selected scale/register")


def midi_bytes(result: dict) -> bytes:
    """No session identifiers/coordinates or arbitrary text embedded in the MIDI."""
    validate_realization(result)
    midi = mido.MidiFile(type=0, ticks_per_beat=PPQ)
    track = mido.MidiTrack()
    midi.tracks.append(track)
    track.append(mido.MetaMessage("track_name", name="Kairophonographe 0.1.0"))
    track.append(mido.MetaMessage("time_signature", numerator=4, denominator=4))
    if result["embedded_tempo_bpm"] is not None:
        track.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(result["embedded_tempo_bpm"])))
    messages = []
    for e in result["events"]:
        channel = e["channel"] - 1  # public contract 1..16 -> MIDI wire 0..15
        messages.extend([
            (e["start_tick"], 1, e["pitch"], mido.Message("note_on", channel=channel, note=e["pitch"], velocity=e["velocity"])),
            (e["start_tick"] + e["duration_ticks"], 0, e["pitch"], mido.Message("note_off", channel=channel, note=e["pitch"], velocity=0)),
        ])
    previous = 0
    for tick, _, _, message in sorted(messages, key=lambda x: x[:3]):
        track.append(message.copy(time=tick - previous))
        previous = tick
    track.append(mido.MetaMessage("end_of_track", time=result["duration_ticks"] - previous))
    output = io.BytesIO()
    midi.save(file=output)
    return output.getvalue()
