"""Pure, seeded musical proposals. Units: quarter-note beats, integer 960 PPQ ticks."""
from __future__ import annotations

import copy
import hashlib
import json
import math
from typing import Any

VERSION = "0.1.0"
PPQ = 960
# Independent experimental rhythmic vocabularies, NOT canonical mapping copies.
# Sixteen candidate attacks per bar; weights express accents and negative space.
PROFILES = {
    "active_weather": (1, 4, 2, 1, 5, 1, 3, 2, 1, 4, 1, 5, 2, 1, 3, 2),
    "living_mechanical": (8, 1, 3, 1, 6, 1, 3, 1, 8, 1, 3, 1, 6, 1, 3, 1),
    "walking_ostinato": (8, 1, 1, 2, 1, 7, 1, 1, 8, 1, 2, 1, 1, 7, 1, 1),
    "montage_rupture": (8, 6, 4, 1, 1, 1, 1, 1, 7, 5, 3, 1, 1, 1, 1, 1),
    "contemplative_breathed": (5, 1, 1, 1, 1, 1, 2, 1, 1, 1, 1, 3, 1, 1, 1, 1),
    "place_song": (6, 1, 3, 1, 1, 4, 1, 2, 5, 1, 3, 1, 1, 1, 1, 1),
    "social_polyrhythmic": (6, 1, 1, 5, 1, 4, 5, 1, 4, 5, 1, 1, 6, 1, 1, 5),
    # Declared in canon but not emitted by translate() 0.6.0; accepted for future use.
    "organic_dance": (6, 1, 4, 1, 2, 5, 1, 3, 6, 1, 2, 5, 1, 4, 1, 3),
}
REPRISES = ("explicit_reprise", "correction", "comparison", "requested_variation", "regression_test")
DEFAULTS = dict(bars=4, meter="4/4", mode="melody", root_midi=60,
                scale=[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11], register_span=24,
                influence=1.0, channel=1, tempo_policy="host", velocity_range=[48, 108],
                silence=False, reprise=None)
SPEC_FIELDS = {
    "tempo_bpm", "density", "kinetic_regime", "structural_mode", "register_bias",
    "seasonal_orchestration", "space_decay_s", "stereo_motion", "harmonic_gravity",
    "spectral_brightness", "palettes", "timbres", "sound_roles", "vocality",
    "source_preservation_rule",
}


def canonical_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _integer(value, name, low, high):
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"{name}: expected integer {low}..{high}")


def _number(value, name, low, high):
    if type(value) not in (int, float) or not math.isfinite(value) or not low <= value <= high:
        raise ValueError(f"{name}: expected finite number {low}..{high}")


def effective_options(options: dict) -> dict:
    if not isinstance(options, dict) or "seed" not in options:
        raise ValueError("options.seed: explicit integer required")
    if set(options) - (set(DEFAULTS) | {"seed"}):
        raise ValueError("Unknown realization option")
    o = copy.deepcopy(DEFAULTS | options)
    _integer(o["seed"], "seed", 0, 2**32 - 1)
    _integer(o["bars"], "bars", 1, 64)
    _integer(o["root_midi"], "root_midi", 0, 127)
    _integer(o["register_span"], "register_span", 0, 48)
    _integer(o["channel"], "channel", 1, 16)
    _number(o["influence"], "influence", 0, 1)
    for key, allowed in (("meter", ("4/4",)), ("mode", ("rhythm", "melody")),
                         ("tempo_policy", ("host", "suggested")), ("reprise", (None, *REPRISES))):
        if o[key] not in allowed:
            raise ValueError(f"{key}: expected one of {allowed}")
    if type(o["silence"]) is not bool:
        raise ValueError("silence: expected boolean")
    scale = o["scale"]
    if not isinstance(scale, list) or not scale or len(scale) > 12:
        raise ValueError("scale: nonempty list of unique semitone intervals 0..11, including 0")
    for item in scale:
        _integer(item, "scale interval", 0, 11)
    if 0 not in scale or len(set(scale)) != len(scale):
        raise ValueError("scale: unique intervals must include 0")
    o["scale"] = sorted(scale)
    vr = o["velocity_range"]
    if not isinstance(vr, list) or len(vr) != 2:
        raise ValueError("velocity_range: expected [minimum, maximum]")
    for value in vr:
        _integer(value, "velocity", 1, 127)
    if vr[0] > vr[1]:
        raise ValueError("velocity_range: minimum exceeds maximum")
    return o


class _Sequence:
    """Versioned SHA-256 counter stream; no global or Python-version RNG state."""
    def __init__(self, seed):
        self.seed, self.counter = seed, 0

    def draw(self):
        data = f"kairophonographe/{VERSION}/{self.seed}/{self.counter}".encode("ascii")
        self.counter += 1
        return int.from_bytes(hashlib.sha256(data).digest()[:8], "big") / 2**64


def musical_content(result: dict) -> dict:
    return {key: result[key] for key in (
        "realization_version", "ppq", "meter", "duration_ticks", "events", "embedded_tempo_bpm")}


def musical_hash(result: dict) -> str:
    return hashlib.sha256(canonical_json(musical_content(result)).encode("utf-8")).hexdigest()


def realize(spec_result: dict, options: dict) -> dict:
    """Return a new realization; never mutate spec_result or options. No I/O."""
    o = effective_options(options)
    if not isinstance(spec_result, dict) or spec_result.get("engine_version") != "0.6.0":
        raise ValueError("Expected canonical engine result version 0.6.0")
    if not isinstance(spec_result.get("session_id"), str) or not spec_result["session_id"]:
        raise ValueError("session_id: nonempty string required")
    s = spec_result.get("music_spec")
    if not isinstance(s, dict):
        raise ValueError("music_spec: object required")
    for key, lo, hi in (("density", 0, 1), ("tempo_bpm", 20, 300)):
        _number(s.get(key), key, lo, hi)
    regime = s.get("kinetic_regime")
    if not isinstance(regime, str) or regime not in PROFILES:
        raise ValueError("Unsupported kinetic_regime")
    for key in ("structural_mode", "register_bias"):
        if not isinstance(s.get(key), str):
            raise ValueError(f"{key}: string required")
    for key, high in (("harmonic_gravity", 1), ("space_decay_s", 60), ("stereo_motion", 1), ("spectral_brightness", 1)):
        if s.get(key) is not None:
            _number(s[key], key, 0, high)
    for key in ("palettes", "timbres", "sound_roles", "seasonal_orchestration"):
        value = s.get(key, [])
        if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
            raise ValueError(f"{key}: list of strings required")
    for key in ("vocality", "source_preservation_rule"):
        if key in s and not isinstance(s[key], str):
            raise ValueError(f"{key}: string required")
    gate = spec_result.get("anti_recycling")
    if not isinstance(gate, dict) or type(gate.get("requires_explicit_reprise")) is not bool:
        raise ValueError("anti_recycling: explicit gate required")
    motifs = gate.get("detected_reference_motifs")
    if not isinstance(motifs, list) or any(not isinstance(m, str) for m in motifs):
        raise ValueError("anti_recycling: detected_reference_motifs required")
    if (gate["requires_explicit_reprise"] or motifs) and o["reprise"] is None:
        raise ValueError("Quarantine / quarantaine: " + ", ".join(motifs or ["flagged session"]) +
                         "; choose an explicit --reprise decision")
    provenance = spec_result.get("provenance")
    if not isinstance(provenance, dict):
        raise ValueError("provenance: object required")
    allowed_provenance = {
        "weather": ("measured", "api", "observed", "estimated", "simulated", "user_provided"),
        "sound": ("recording", "live_stream", "observed", "described", "simulated"),
        "place": ("observed", "image", "map", "described", "simulated"),
    }
    for key, values in allowed_provenance.items():
        if provenance.get(key) not in values:
            raise ValueError(f"provenance.{key}: unsupported or missing source")
    warnings = ["Experimental artistic realization, not a physical causal model.",
                "Descriptive input only: no recorded contour, onset times or attacks available; none reconstructed."]
    if set(spec_result) - {"session_id", "engine_version", "music_spec", "anti_recycling", "provenance"} or set(s) - SPEC_FIELDS or set(provenance) - set(allowed_provenance):
        warnings.append("Unknown result fields ignored; not copied to the report.")
    if motifs or gate["requires_explicit_reprise"]:
        warnings.append("Quarantined session resumed by explicit decision: " + o["reprise"])
    if any(s.get(k) is None for k in ("harmonic_gravity", "space_decay_s", "stereo_motion", "spectral_brightness")):
        warnings.append("Missing/null controls remain unknown; harmonic gravity uses neutral selection.")
    if regime == "organic_dance":
        warnings.append("organic_dance is declared in canon but not emitted by engine 0.6.0.")

    influence = o["influence"]
    density = (1 - influence) * 0.30 + influence * s["density"]
    rng = _Sequence(o["seed"])
    slots = o["bars"] * 16
    # Rank candidate slots with weighted seeded priorities, then keep a bounded count.
    # Phrase thinning leaves unselected attack slots even at density 1.
    count = max(1, min(slots - o["bars"], round(slots * density * 0.85)))
    ranked = []
    for slot in range(slots):
        position = slot / max(1, slots - 1)
        weight = PROFILES[regime][slot % 16]
        structural = s["structural_mode"]
        if structural == "emergence":
            weight *= 0.4 + position
        elif structural in ("rarity_and_preparation", "depth_and_selectivity"):
            weight *= 0.5 if slot % 16 > 7 else 1
        elif structural == "transition":
            weight *= 1.4 - position
        elif structural == "circulation":
            weight *= 1.3 if (slot // 16) % 2 else 0.8
        # Blend toward a uniform, situation-independent baseline.
        weight = (1 - influence) + influence * weight
        ranked.append((rng.draw() / weight, slot))
    chosen = sorted(slot for _, slot in sorted(ranked)[:count])
    total = o["bars"] * 4 * PPQ
    pitches = [p for p in range(o["root_midi"], min(127, o["root_midi"] + o["register_span"]) + 1)
               if (p - o["root_midi"]) % 12 in o["scale"]]
    events = []
    for slot in chosen:
        jitter = round((rng.draw() * 2 - 1) * 48 * influence)  # <= 1/20 beat
        start = max(0, min(total - 1, slot * (PPQ // 4) + jitter))
        selector = rng.draw()
        bias = s["register_bias"]
        if bias in ("low_sparse", "low_with_rare_highs"):
            selector = selector * (1 - 0.6 * influence)
        elif bias == "opening_upward":
            selector = (1 - influence) * selector + influence * (slot / max(1, slots - 1))
        elif bias == "descending_warm":
            selector = (1 - influence) * selector + influence * (1 - slot / max(1, slots - 1))
        elif bias == "clear_mid_high":
            selector = 0.35 * influence + selector * (1 - 0.35 * influence)
        pitch = pitches[min(len(pitches) - 1, int(selector * len(pitches)))]
        gravity = s.get("harmonic_gravity")
        pivot = rng.draw()
        if gravity is not None and pivot < gravity * influence * 0.65:
            pitch = min(pitches, key=lambda p: (abs(p - pitch) if (p - o["root_midi"]) % 12 == 0 else 1000, p))
        if o["mode"] == "rhythm":
            pitch = o["root_midi"]
        vmin, vmax = o["velocity_range"]
        velocity = vmin + round((vmax - vmin) * (0.25 + 0.75 * rng.draw()))
        duration = PPQ // 8 if o["mode"] == "rhythm" else round(PPQ * (0.25 + rng.draw() * 1.5))
        if o["mode"] == "melody" and regime == "contemplative_breathed":
            duration = round(duration * (1 + influence))
        events.append(dict(start_tick=start, duration_ticks=duration, pitch=pitch,
                           velocity=velocity, channel=o["channel"]))
    # Monophonic phrases permit safe retriggers on all instruments. No hanging overlaps.
    events.sort(key=lambda e: (e["start_tick"], e["pitch"], e["channel"]))
    for i, event in enumerate(events):
        end = events[i + 1]["start_tick"] if i + 1 < len(events) else total
        event["duration_ticks"] = max(1, min(event["duration_ticks"], end - event["start_tick"]))
        event["start_beat"] = event["start_tick"] / PPQ
        event["duration_beats"] = event["duration_ticks"] / PPQ
    if o["silence"]:
        events = []
        warnings.append("Intentional silence selected by musician.")
    suggested_tempo = s["tempo_bpm"]
    applied_tempo = round(float(96 * (1 - influence) + suggested_tempo * influence), 3)
    result = dict(
        realization_version=VERSION, engine_version=spec_result["engine_version"],
        session_id=spec_result["session_id"], ppq=PPQ, meter=o["meter"], options=o,
        suggested_tempo_bpm=suggested_tempo,
        embedded_tempo_bpm=applied_tempo if o["tempo_policy"] == "suggested" else None,
        duration_ticks=total, duration_beats=total / PPQ, events=events,
        modulation_suggestions=[dict(target=k, value=s[k], unit=unit, mapped=False)
                                for k, unit in (("space_decay_s", "seconds"), ("stereo_motion", "normalized"),
                                                ("spectral_brightness", "normalized")) if s.get(k) is not None],
        provenance={key: provenance[key] for key in allowed_provenance},
        anti_recycling=dict(detected_reference_motifs=copy.deepcopy(motifs),
                            requires_explicit_reprise=gate["requires_explicit_reprise"], decision=o["reprise"]),
        source_summary={key: copy.deepcopy(s[key]) for key in sorted(SPEC_FIELDS) if key in s},
        warnings=warnings,
        attribution="Kairophonographe — Carlos Chapman / Radio du Futur",
    )
    result["musical_sha256"] = musical_hash(result)
    return result
