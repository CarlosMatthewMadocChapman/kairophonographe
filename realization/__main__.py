"""Offline CLI: python -m realization SESSION --seed N --output CLIP.mid."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker, ValidationError

from api.engine import translate
from .core import REPRISES, canonical_json, realize
from .midi import midi_bytes

ROOT = Path(__file__).resolve().parents[1]


def _reject_constant(value):
    raise ValueError(f"Non-finite JSON value: {value}")


def load_session(path: Path) -> dict:
    # utf-8-sig accepts JSON written by common Windows editors.
    session = json.loads(path.read_text(encoding="utf-8-sig"), parse_constant=_reject_constant)
    canonical_json(session)  # Also reject overflow such as 1e309 decoded as Infinity.
    schema = json.loads((ROOT / "schemas/session.schema.json").read_text(encoding="utf-8"))
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(session)
    return session


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Kairophonographe MIDI — local experimental realization / réalisation locale")
    p.add_argument("session", type=Path, help="Validated canonical session JSON / session canonique")
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--output", type=Path, required=True, help="Output .mid; companion .json is automatic")
    p.add_argument("--bars", type=int, default=4)
    p.add_argument("--meter", default="4/4")
    p.add_argument("--mode", choices=("rhythm", "melody"), default="melody")
    p.add_argument("--root-midi", type=int, default=60)
    p.add_argument("--register-span", type=int, default=24)
    p.add_argument("--scale", default="0,1,2,3,4,5,6,7,8,9,10,11", help="Semitone intervals / intervalles, e.g. 0,2,3,5,7,9,10")
    p.add_argument("--influence", type=float, default=1.0)
    p.add_argument("--channel", type=int, default=1, help="1..16 (wire 0..15)")
    p.add_argument("--tempo-policy", choices=("host", "suggested"), default="host")
    p.add_argument("--velocity-min", type=int, default=48)
    p.add_argument("--velocity-max", type=int, default=108)
    p.add_argument("--silence", action="store_true", help="Intentional empty clip / silence intentionnel")
    p.add_argument("--reprise", choices=REPRISES, help="Explicit quarantine decision / décision de reprise")
    p.add_argument("--force", action="store_true", help="Replace existing output pair / remplacer les sorties")
    args = p.parse_args(argv)
    try:
        output = args.output.resolve()
        if output.suffix.lower() != ".mid":
            raise ValueError("--output must end in .mid")
        report_path = output.with_suffix(".json")
        if args.session.resolve() in (output, report_path.resolve()):
            raise ValueError("Output must not overwrite input session")
        if not args.force and (output.exists() or report_path.exists()):
            raise ValueError("Output exists / sortie existante: choose another path or --force")
        session = load_session(args.session)
        result = realize(translate(session), dict(
            seed=args.seed, bars=args.bars, meter=args.meter, mode=args.mode,
            root_midi=args.root_midi, scale=[int(x) for x in args.scale.split(",")],
            register_span=args.register_span, influence=args.influence, channel=args.channel,
            tempo_policy=args.tempo_policy, velocity_range=[args.velocity_min, args.velocity_max],
            silence=args.silence, reprise=args.reprise))
        data = midi_bytes(result)
        # All validation and serialization finish before touching output files.
        report_text = json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n"
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(data)
        report_path.write_text(report_text, encoding="utf-8", newline="\n")
        for warning in result["warnings"]:
            print("Warning / avertissement: " + warning, file=sys.stderr)
        print(f"MIDI: {output}\nJSON: {report_path}\nNotes: {len(result['events'])}\nSHA256 MIDI: {hashlib.sha256(data).hexdigest()}")
        return 0
    except (OSError, ValueError, ValidationError) as exc:
        message = exc.message if isinstance(exc, ValidationError) else str(exc)
        print("Error / erreur: " + message, file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
