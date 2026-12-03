# Lot A — validation evidence / preuves de validation

2026-12-03. Public repository baseline: `bb963ec9bc55995ab1aced57f246477850c6b9be`. Engine 0.6.0; realization 0.1.0, unreleased. Windows 11 build 26300; CPython 3.12.10 AMD64 running on a Qualcomm ARM64 Windows machine. No claim of native ARM64 Python, macOS or physical MIDI hardware validation. Dependencies: `qa-dependencies-windows.txt` (environment snapshot, not a portable lockfile).

Dépôt public uniquement. Aucun fichier privé du Lab incorporé. Les tests de compatibilité physique et artistiques restent distincts des tests logiciels. La version d'adaptateur est indépendante du moteur ; aucune release publiée.

## Executed commands / Commandes exécutées

Commands below use the repository root. Full-path virtualenv executables were used on Windows; equivalent activated-venv form shown for readability. / Commandes exécutées avec les Python des environnements virtuels Windows.

| Check / vérification | Command / commande | Result / résultat |
|---|---|---|
| Baseline validation | `python scripts/validate_repo.py` | PASS, before and after / avant et après |
| Baseline tests | `python -m pytest -q tests/test_repo.py tests/test_api.py` | PASS, 8 tests, 0.48 s |
| Final full suite, clean environment | `.qa/clean-venv/Scripts/python.exe -m pytest -q` | PASS, 134 tests; 8 existing + 126 new cases |
| Repo validation with nested examples and new schema | `.qa/clean-venv/Scripts/python.exe scripts/validate_repo.py` | PASS |
| Dependency integrity | `python -m pip check` | PASS, no broken requirements |
| Clean offline installation | `python -m pip download -r requirements.txt --dest .qa/wheelhouse`, new venv, then `python -m pip install --no-index --find-links .qa/wheelhouse -r requirements.txt` | PASS; download required Internet, second installation used only local wheels |
| Two demos from clean environment | `python scripts/realization_demo.py --output-dir .qa/reproduced` | PASS, 15 melodic notes + 32 rhythmic notes; hashes match committed fixtures |
| No runtime network | `test_cli_offline` blocks Python socket creation during complete CLI execution | PASS |
| Independent MIDI decoding | stdlib SMF decoder in `tests/test_realization.py` | PASS; exact header, notes, timing, note-off pairing and EOT checked independently of Mido's reader |
| Byte reproducibility | regenerated reports and MIDI compared with committed examples | PASS; also same-input repeat and different-seed tests |
| Canonical preservation | `git diff --exit-code origin/main -- api canon schemas/session.schema.json schemas/evaluation.schema.json schemas/promotion.schema.json examples/new-terrain examples/karsaka examples/la-rousselie evaluation` | PASS, no differences; all three old expected outputs compared in tests |
| Whitespace | `git diff --check` | PASS |

The initial Python installation lacked pytest/jsonschema; installed dependencies into a local venv before baseline tests. FastAPI TestClient stalled inside the restricted execution sandbox; tests completed when rerun with the execution permission needed for that environment. No TestClient workaround or change to the API was introduced. One warning remains in both baseline/final runs: Starlette deprecates its current httpx TestClient integration. This is pre-existing dependency drift, not a realization failure; update API test dependencies separately.

L'environnement initial n'avait pas les dépendances de tests. Après installation, les tests de référence passent. Le TestClient bloquait dans le bac à sable restreint et fonctionne avec l'autorisation d'exécution adaptée. Aucun contournement dans l'API. Une dépréciation Starlette/httpx reste à traiter séparément.

## Musical contract / Contrat musical

PASS: seven regimes actually emitted by the engine, eight declared regimes covered by the adapter; distinct rhythmic profiles; null/absent controls; invalid/unknown options; NaN/Infinity; seed changes and 32-bit boundary; 1/2/4/8/16/64 bars; MIDI root 0/60/127; chromatic and selected scales; rhythm/melody; influence 0/0.4/1; situation-independent zero-influence notes/MIDI/hash; monotonic density; bounded microtiming; positive note lengths; no overlaps/out-of-clip notes; velocity/channel ranges; explicit silence; host/suggested tempo; unknown field exclusion; coordinate absence; quarantine/reprise; CLI overwrite/input preservation; malformed report rejection.

Ces contrôles vérifient des invariants et la reproductibilité, sans conclure à la qualité artistique. La présence d'un régime déclaré non émis (`organic_dance`) est couverte explicitement, sans modification du canon.

## Benchmark / Mesures

`python scripts/benchmark_realization.py --output docs/integrations/benchmark-windows.json`, 30 iterations per situation/length. Includes canonical translation (mapping file reads), realization, schema/semantic validation and MIDI serialization; excludes Python startup, installation, output disk writes and DAW playback. Warm OS cache; no real-time scheduling claim.

| Situation | Bars / mesures | Notes | Median / médiane ms | Maximum ms |
|---|---:|---:|---:|---:|
| wind-night | 4 | 15 | 6.484 | 8.120 |
| morning-courtyard | 4 | 32 | 8.994 | 9.890 |
| wind-night | 64 | 235 | 45.701 | 47.283 |
| morning-courtyard | 64 | 514 | 90.211 | 340.826 |

Le benchmark utilise les options mélodiques par défaut pour les deux situations ; le fichier de démonstration courtyard utilise le mode rythme. Le temps maximum de 340 ms rappelle qu'une mesure CLI ne démontre aucune garantie temps réel.

## Human host validation / Validation humaine dans les hôtes

| Test | Status / statut | Evidence still needed / preuve attendue |
|---|---|---|
| Live 12 Windows import, synth and Drum Rack listening | NOT RUN | Exact Live build/edition, instrument/pad settings, clip length, tempo behavior, listening notes |
| Live 12 macOS import and listening | NOT RUN | Same details plus OS/version |
| Other DAW import | NOT RUN | Host/version, MIDI parsing/import, end silence and tempo behavior |
| Native Max Generator `.amxd` | NOT RUN | Lot B, contract approval first; build/save/reopen in Max/Live |
| Undo/Redo, clip selection, save/reopen | NOT RUN | Empty/new clip and explicit replacement, exact host versions |
| Track Effect transport/loop/automation/stop/bypass/multiple instances | NOT RUN | Lot C, separate implementation |
| Artistic evaluation | NOT RUN | Existing `evaluation/PROTOCOL.md`; session, versions, seed, intention, instruments, settings, comments |
| Python 3.11/3.13 and Linux/macOS locally | NOT RUN | CI adds Windows/Linux 3.11/3.12/3.13; check actual run before claiming success |

Next useful gesture: import the two committed MIDI files into separate Live tracks, assign a synth and Drum Rack, verify four-bar duration and tempo behavior, compare a new seed, then record feedback. This validates the artistic usefulness and the JSON contract before B. No merge, tag, release, site publication or broadcast is part of this mission.

Prochain geste : importer les deux clips dans Live, choisir un synthé et une batterie, vérifier durée/tempo, comparer une nouvelle seed et consigner le retour. Cette écoute précède B. Fusion, tag, release, publication web et diffusion restent hors de cette mission.
