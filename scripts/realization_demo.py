"""Regenerate two public, explicitly simulated MIDI/JSON pairs without networking."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from realization.__main__ import main as generate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "examples/realization/generated")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    for name, seed, mode, root, scale in (
        ("wind-night", 410, "melody", 48, "0,2,3,5,7,9,10"),
        ("morning-courtyard", 411, "rhythm", 36, "0"),
    ):
        command = [str(ROOT / "examples/realization" / name / "session.json"),
                   "--seed", str(seed), "--bars", "4", "--mode", mode,
                   "--root-midi", str(root), "--scale", scale, "--tempo-policy", "suggested",
                   "--output", str(args.output_dir / f"{name}.mid")]
        if args.force:
            command.append("--force")
        code = generate(command)
        if code:
            return code
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
