"""Offline CLI benchmark; includes realization, schema validation and MIDI serialization."""
from __future__ import annotations

import argparse
import json
import platform
import statistics
import sys
import time
from importlib.metadata import version
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from api.engine import translate
from realization import VERSION, realize
from realization.__main__ import load_session
from realization.midi import midi_bytes


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--iterations", type=int, default=30)
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    if not 1 <= args.iterations <= 1000:
        p.error("--iterations must be 1..1000")
    results = []
    for name in ("wind-night", "morning-courtyard"):
        source = load_session(ROOT / "examples/realization" / name / "session.json")
        # Include canonical translation file reads in the full pipeline measurement.
        for bars in (4, 64):
            elapsed = []
            for _ in range(args.iterations):
                start = time.perf_counter()
                report = realize(translate(source), {"seed": 410, "bars": bars})
                data = midi_bytes(report)
                elapsed.append((time.perf_counter() - start) * 1000)
            results.append(dict(session=name, bars=bars, notes=len(report["events"]), bytes=len(data),
                                median_ms=round(statistics.median(elapsed), 3), max_ms=round(max(elapsed), 3)))
    result = dict(realization_version=VERSION, python=platform.python_version(),
                  platform=platform.platform(), machine=platform.machine(), processor=platform.processor(),
                  mido=version("mido"), jsonschema=version("jsonschema"), iterations=args.iterations,
                  scope="canonical translate + realize + validate + MIDI bytes; excludes installation, startup, disk output and DAW playback",
                  results=results)
    text = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text, encoding="utf-8", newline="\n")
    print(text)


if __name__ == "__main__":
    main()
