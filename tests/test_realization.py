"""Musical invariants, canonical regression, offline CLI and independent SMF decoding."""
import copy
import hashlib
import json
import struct
import subprocess
import sys
from pathlib import Path

import pytest
from jsonschema import ValidationError

from api.engine import translate
from realization import realize
from realization.core import PPQ, PROFILES, musical_hash
from realization.midi import midi_bytes, validate_realization
from realization.__main__ import load_session, main

ROOT = Path(__file__).resolve().parents[1]


def session(name="wind-night"):
    return load_session(ROOT / "examples/realization" / name / "session.json")


def spec():
    return translate(session())


def read_smf(data):
    """Independent stdlib decoder for exported SMF subset (not Mido's reader)."""
    assert data[:4] == b"MThd"
    assert struct.unpack(">IHHH", data[4:14]) == (6, 0, 1, PPQ)
    assert data[14:18] == b"MTrk"
    length = struct.unpack(">I", data[18:22])[0]
    assert length == len(data) - 22
    pos, tick, running = 22, 0, None
    decoded, metas = [], []

    def vlq():
        nonlocal pos
        value = 0
        for _ in range(4):
            byte = data[pos]
            pos += 1
            value = (value << 7) | (byte & 127)
            if byte < 128:
                return value
        raise AssertionError("Invalid variable-length quantity")

    while pos < len(data):
        tick += vlq()
        status = data[pos]
        if status >= 128:
            pos += 1
        else:
            status = running
        if status == 255:
            kind = data[pos]
            pos += 1
            size = vlq()
            metas.append((tick, kind, data[pos:pos + size]))
            pos += size
            running = None
        else:
            assert status is not None and status >> 4 in (8, 9)
            running = status
            pitch, velocity = data[pos:pos + 2]
            pos += 2
            assert pitch < 128 and velocity < 128
            decoded.append((tick, status >> 4, status & 15, pitch, velocity))
    assert metas[-1] == (tick, 47, b"")
    return decoded, metas


def test_pure_deterministic_and_seed_variation():
    s, o = spec(), {"seed": 410}
    saved = copy.deepcopy((s, o))
    a, b = realize(s, o), realize(s, o)
    assert a == b and midi_bytes(a) == midi_bytes(b)
    assert a["events"] != realize(s, {"seed": 411})["events"]
    assert (s, o) == saved


@pytest.mark.parametrize("regime", PROFILES)
@pytest.mark.parametrize("influence", [0, 0.4, 1])
@pytest.mark.parametrize("mode", ["rhythm", "melody"])
def test_regimes_invariants(regime, influence, mode):
    s = spec()
    s["music_spec"]["kinetic_regime"] = regime
    r = realize(s, {"seed": 17, "mode": mode, "influence": influence, "scale": [0, 3, 7], "channel": 16})
    validate_realization(r)
    assert r["events"]
    for event in r["events"]:
        assert 0 <= event["start_tick"] < event["start_tick"] + event["duration_ticks"] <= r["duration_ticks"]
        assert event["pitch"] == 60 if mode == "rhythm" else (event["pitch"] - 60) % 12 in [0, 3, 7]


def test_regime_patterns_are_contrasted_and_canon_parity():
    canonical = json.loads((ROOT / "canon/music_mapping.json").read_text())
    assert set(PROFILES) == set(canonical["kinetic_regimes"])
    patterns = set()
    for regime in PROFILES:
        s = spec()
        s["music_spec"]["kinetic_regime"] = regime
        r = realize(s, {"seed": 12})
        patterns.add(tuple(e["start_tick"] for e in r["events"]))
    assert len(patterns) == len(PROFILES)


@pytest.mark.parametrize("regime,families,density,periodicity,variability,wind", [
    ("active_weather", ["wind"], 0.4, 0.1, 0.3, 25),
    ("living_mechanical", ["machines"], 0.4, 0.5, 0.3, 0),
    ("walking_ostinato", ["human_steps"], 0.4, 0.2, 0.3, 0),
    ("montage_rupture", ["voices"], 0.4, 0.2, 0.9, 0),
    ("contemplative_breathed", ["silence"], 0.1, 0.1, 0.2, 0),
    ("place_song", ["birds"], 0.8, 0.2, 0.3, 0),
    ("social_polyrhythmic", ["voices"], 0.5, 0.2, 0.3, 0),
])
def test_actual_engine_regimes(regime, families, density, periodicity, variability, wind):
    source = session()
    source["input"]["weather"] = {"wind_speed_kmh": wind}
    source["input"]["vocality_allowed"] = True
    source["input"]["sound"] = dict(families=families, event_density=density,
                                    periodicity=periodicity, dynamic_variability=variability)
    result = translate(source)
    assert result["music_spec"]["kinetic_regime"] == regime
    validate_realization(realize(result, {"seed": 2}))


def test_density_monotonic_and_microtiming_bound():
    counts = []
    for density in [0, 0.2, 0.5, 0.8, 1]:
        s = spec()
        s["music_spec"]["density"] = density
        r = realize(s, {"seed": 4})
        counts.append(len(r["events"]))
    assert counts == sorted(set(counts)) and counts[0] == 1 and counts[-1] < 64
    for influence in [0, 0.4, 1]:
        r = realize(spec(), {"seed": 4, "influence": influence})
        assert all(abs(e["start_tick"] - round(e["start_tick"] / 240) * 240) <= round(48 * influence)
                   for e in r["events"])


def test_seed_upper_boundary_and_chromatic_scale():
    r = realize(spec(), {"seed": 2**32 - 1, "bars": 64, "influence": 0})
    assert {e["pitch"] % 12 for e in r["events"]} == set(range(12))
    with pytest.raises(ValueError):
        realize(spec(), {"seed": 2**32})


def test_zero_influence_is_situation_independent():
    results = []
    for regime in PROFILES:
        s = translate(session("morning-courtyard"))
        s["music_spec"].update(kinetic_regime=regime, density=0.95, tempo_bpm=135,
                               register_bias="descending_warm", structural_mode="emergence", harmonic_gravity=None)
        results.append(realize(s, {"seed": 10, "influence": 0, "tempo_policy": "suggested"}))
    baseline = realize(spec(), {"seed": 10, "influence": 0, "tempo_policy": "suggested"})
    assert all(r["events"] == baseline["events"] for r in results)
    assert all(midi_bytes(r) == midi_bytes(baseline) for r in results)
    assert all(r["musical_sha256"] == baseline["musical_sha256"] for r in results)


@pytest.mark.parametrize("bars", [1, 2, 4, 8, 16, 64])
@pytest.mark.parametrize("root", [0, 60, 127])
def test_lengths_register_limits_and_smf_pairing(bars, root):
    r = realize(spec(), {"seed": 4, "bars": bars, "root_midi": root, "scale": [0, 2, 7]})
    notes, metas = read_smf(midi_bytes(r))
    active, reconstructed = {}, []
    for tick, kind, channel, pitch, velocity in notes:
        key = (channel, pitch)
        if kind == 9:
            assert key not in active and 1 <= velocity <= 127
            active[key] = (tick, velocity)
        else:
            start, vel = active.pop(key)
            assert tick > start
            reconstructed.append((start, tick - start, pitch, vel, channel + 1))
    assert not active
    assert sorted(reconstructed) == [(e["start_tick"], e["duration_ticks"], e["pitch"], e["velocity"], e["channel"]) for e in r["events"]]
    assert metas[-1][0] == bars * 4 * PPQ
    assert not any(kind == 81 for _, kind, _ in metas)  # host policy


def test_tempo_silence_and_no_hidden_cc():
    r = realize(spec(), {"seed": 1, "tempo_policy": "suggested", "silence": True})
    notes, metas = read_smf(midi_bytes(r))
    assert not notes
    tempo = next(payload for _, kind, payload in metas if kind == 81)
    assert int.from_bytes(tempo, "big") == round(60_000_000 / r["embedded_tempo_bpm"])
    assert metas[-1][0] == r["duration_ticks"]


@pytest.mark.parametrize("options", [
    {}, {"seed": True}, {"seed": -1}, {"seed": 2**64}, {"seed": 1, "bars": 0},
    {"seed": 1, "bars": 65}, {"seed": 1, "meter": "3/4"}, {"seed": 1, "mode": "audio"},
    {"seed": 1, "root_midi": 128}, {"seed": 1, "channel": 0}, {"seed": 1, "channel": 17},
    {"seed": 1, "influence": float("nan")}, {"seed": 1, "influence": float("inf")},
    {"seed": 1, "influence": 1.1}, {"seed": 1, "scale": []}, {"seed": 1, "scale": [0, 0]},
    {"seed": 1, "scale": [0, 12]}, {"seed": 1, "scale": [2]}, {"seed": 1, "scale": [False]},
    {"seed": 1, "velocity_range": [0, 127]}, {"seed": 1, "velocity_range": [100, 50]},
    {"seed": 1, "velocity_range": [1]}, {"seed": 1, "silence": 1}, {"seed": 1, "unknown": 7},
    {"seed": 1, "tempo_policy": "automatic"}, {"seed": 1, "reprise": "yes"},
])
def test_invalid_options(options):
    with pytest.raises(ValueError):
        realize(spec(), options)


def test_null_missing_and_unknown_fields_privacy():
    s = spec()
    s["location"] = {"latitude": 45.123456, "longitude": 1.654321}
    s["provenance"]["private"] = s["location"]
    s["music_spec"]["private"] = s["location"]
    for field in ("harmonic_gravity", "space_decay_s", "stereo_motion", "spectral_brightness"):
        s["music_spec"][field] = None
    a = realize(s, {"seed": 1})
    for field in ("harmonic_gravity", "space_decay_s", "stereo_motion", "spectral_brightness"):
        del s["music_spec"][field]
    b = realize(s, {"seed": 1})
    assert a["events"] == b["events"] and a["modulation_suggestions"] == []
    text = json.dumps(a)
    assert "latitude" not in text and "45.123456" not in text and "longitude" not in text
    validate_realization(a)


def test_session_coordinates_do_not_affect_outputs():
    a = session()
    b = copy.deepcopy(a)
    b["location"].update(latitude=45.123456, longitude=1.654321)
    assert realize(translate(a), {"seed": 4}) == realize(translate(b), {"seed": 4})


@pytest.mark.parametrize("field,value", [("density", None), ("density", float("nan")),
    ("tempo_bpm", -2), ("kinetic_regime", "unknown"), ("harmonic_gravity", 2)])
def test_bad_specs(field, value):
    s = spec()
    s["music_spec"][field] = value
    with pytest.raises(ValueError):
        realize(s, {"seed": 1})


def test_missing_gate_and_inconsistent_quarantine_are_blocked():
    s = spec()
    del s["anti_recycling"]
    with pytest.raises(ValueError, match="gate"):
        realize(s, {"seed": 1})
    s = spec()
    s["anti_recycling"]["detected_reference_motifs"] = ["Karsaka"]
    with pytest.raises(ValueError, match="Karsaka"):
        realize(s, {"seed": 1, "influence": 0, "silence": True})


def test_quarantine_explicit_reprise():
    s = translate(load_session(ROOT / "examples/karsaka/session.json"))
    with pytest.raises(ValueError, match="Quarantine"):
        realize(s, {"seed": 2})
    r = realize(s, {"seed": 2, "reprise": "comparison"})
    assert r["anti_recycling"]["decision"] == "comparison"
    validate_realization(r)


@pytest.mark.parametrize("change", ["negative", "end", "overlap", "hash", "beats", "nan"])
def test_export_rejects_malformed_contract(change):
    r = realize(spec(), {"seed": 1})
    if change == "negative":
        r["events"][0]["start_tick"] = -1
    elif change == "end":
        r["events"][-1]["duration_ticks"] = r["duration_ticks"]
    elif change == "overlap":
        r["events"][1]["start_tick"] = 0
    elif change == "beats":
        r["events"][0]["start_beat"] += 1
    elif change == "nan":
        r["modulation_suggestions"][0]["value"] = float("nan")
    if change != "hash":
        r["musical_sha256"] = musical_hash(r)
    else:
        r["musical_sha256"] = "0" * 64
    with pytest.raises((ValueError, ValidationError)):
        midi_bytes(r)


def test_cli_errors_and_success(tmp_path, capsys):
    src = ROOT / "examples/realization/wind-night/session.json"
    output = tmp_path / "clip.mid"
    args = [str(src), "--seed", "4", "--output", str(output)]
    assert main(args) == 0
    assert main(args) == 2  # no accidental replacement
    assert main(args + ["--force"]) == 0
    original = src.read_bytes()
    assert main([str(src), "--seed", "4", "--output", str(src.with_suffix('.mid')), "--force"]) == 2
    assert src.read_bytes() == original
    invalid = tmp_path / "invalid.json"
    invalid.write_text('{"input": {}}')
    assert main([str(invalid), "--seed", "4", "--output", str(tmp_path / "invalid.mid")]) == 2
    assert not (tmp_path / "invalid.mid").exists()
    assert "Error / erreur" in capsys.readouterr().err


def test_session_overflow_rejected(tmp_path):
    path = tmp_path / "overflow.json"
    path.write_text('{"input": {"weather": {"temperature_c": 1e309}}}')
    with pytest.raises(ValueError):
        load_session(path)


def test_cli_offline(tmp_path):
    # Block Python networking in-process, then exercise the complete CLI pipeline.
    script = """
import socket, sys
def blocked(*a, **k): raise AssertionError('Network accessed')
socket.socket = socket.create_connection = blocked
from realization.__main__ import main
raise SystemExit(main(sys.argv[1:]))
"""
    result = subprocess.run([sys.executable, "-c", script,
        str(ROOT / "examples/realization/morning-courtyard/session.json"), "--seed", "411",
        "--output", str(tmp_path / "offline.mid")], cwd=ROOT, capture_output=True, timeout=30)
    assert result.returncode == 0, result.stderr


def test_committed_demos_reproduce():
    for name in ("wind-night", "morning-courtyard"):
        folder = ROOT / "examples/realization/generated"
        report = json.loads((folder / f"{name}.json").read_text(encoding="utf-8"))
        actual = realize(translate(session(name)), report["options"])
        assert report == actual
        data = (folder / f"{name}.mid").read_bytes()
        assert midi_bytes(actual) == data
        read_smf(data)
        assert hashlib.sha256(data).hexdigest() in (folder / "SHA256SUMS").read_text()


def test_all_demo_file_checksums():
    folder = ROOT / "examples/realization/generated"
    for line in (folder / "SHA256SUMS").read_text().splitlines():
        expected, filename = line.split()
        assert hashlib.sha256((folder / filename).read_bytes()).hexdigest() == expected


def test_existing_reference_outputs_unchanged():
    for folder in (ROOT / "examples").iterdir():
        if (folder / "expected_output.json").exists():
            assert translate(load_session(folder / "session.json")) == json.loads((folder / "expected_output.json").read_text(encoding="utf-8"))
