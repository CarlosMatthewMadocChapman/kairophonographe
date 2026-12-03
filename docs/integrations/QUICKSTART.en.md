# Kairophonographe MIDI — first musical realization

Carlos Chapman / Radio du Futur · experimental adapter 0.1.0 · public engine 0.6.0.

Generate an editable phrase for your own instrument. These are reproducible artistic proposals, not physical causal laws. After installation, no account, server, music service or Internet access is needed. Both example situations are entirely simulated; they contain no recordings or identifiable speech.

## Install

From the public repository root, using Python 3.11 or newer:

Windows PowerShell (no activation or execution policy change needed):

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe scripts/realization_demo.py --output-dir output/midi
```

macOS / Linux (instructions supplied; local verification was on Windows, see QA):

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/realization_demo.py --output-dir output/midi
```

Outputs: `wind-night.mid` + `.json` (melody, seed 410, MIDI root 48, selected scale 0,2,3,5,7,9,10), and `morning-courtyard.mid` + `.json` (rhythm, seed 411, note 36). Each clip is four bars of 4/4. Committed files in `examples/realization/generated/` are ready to import. The JSON records options, provenance, regime, limitations and musical hash; keep the original session alongside it to reproduce the input.

## Make a variation

PowerShell example; on macOS use `.venv/bin/python` as the executable:

```powershell
.venv\Scripts\python.exe -m realization examples/realization/wind-night/session.json --seed 412 --bars 4 --mode melody --root-midi 48 --scale 0,2,3,5,7,9,10 --influence 0.6 --tempo-policy host --output output/midi/variation.mid
.venv\Scripts\python.exe -m realization --help
```

An explicit seed is required. The same session, versions and configuration reproduce the notes and MIDI bytes; a different seed proposes a variation. `--influence 0` creates a situation-independent baseline (density target 0.30, uniform selection, no microtiming; 96 BPM if exported). At 1, the experimental rules apply fully; intermediate values blend the influences. The report always displays the original canonical tempo suggestion separately.

`--mode rhythm --root-midi 36` repeats the selected note; choose its percussion yourself. `melody` uses an explicit scale, chromatic by default, with no geographic key assignment. `--register-span 24` bounds the register above the root, clipped at MIDI 127. `--channel 1` uses human numbering 1..16. Velocities are bounded by `--velocity-min 48 --velocity-max 108`. `--silence` explicitly requests an empty clip. Only 4/4 is supported, from 1 to 64 bars. Existing outputs are protected; `--force` permits replacement. The companion report cannot overwrite the selected input session.

A quarantined session fails with its detected motif. For a comparison you explicitly decide to make, add `--reprise comparison` (see `--help` for other decisions). Zero influence and silence do not bypass the guard. The decision is recorded without changing the session or removing the motifs.

## Import, play and listen

1. Create two MIDI tracks in your DAW and import the two `.mid` files separately. In Live 12, try dragging each file onto a MIDI track. Verify the four-bar length, and set the loop manually if the host ignores trailing End-of-Track silence.
2. Assign a synthesizer to `wind-night` and a Drum Rack or percussion instrument to `morning-courtyard`. Check that note 36 triggers the desired pad; octave names differ between hosts.
3. The demos use `suggested` and embed a tempo; hosts may offer to import it. To keep your Set's tempo, select `host`: no tempo event is written. A standalone MIDI player may then use its default of 120 BPM. The adapter never controls Live's transport.
4. Listen, edit notes, compare another seed and record your result inside the DAW. JSON effect suggestions and instrument labels are never applied automatically.
5. Keep the session, JSON, seed, versions, intention, instrument, settings and listening feedback according to `evaluation/PROTOCOL.md`. These listening tests are still pending; software tests do not establish artistic or Live compatibility approval.

Phrases are monophonic. There is no synthesis, audio, WAV analysis, automation or voice generation. Described sound families cannot supply a real bird contour or vocal attack sequence. Every report states these limitations. Before sharing, keep private information out of identifiers and text fields: structured coordinates are excluded, but allowed text is not anonymized.

## Verify and continue

```powershell
.venv\Scripts\python.exe scripts/validate_repo.py
.venv\Scripts\python.exe -m pytest -q
.venv\Scripts\python.exe scripts/benchmark_realization.py
```

See the [bilingual contract and decisions](REALIZATION_CONTRACT.md), [QA matrix](QA.md), [Max for Live next step](MAX_FOR_LIVE_NEXT.md) and [roadmap](DAW_ROADMAP.md). Code is MIT, documentation CC BY 4.0; no third-party media rights are granted. No `.amxd` or plug-in is delivered at this stage.
