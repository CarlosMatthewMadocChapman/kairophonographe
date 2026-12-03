# Realization 0.1.0 — contrat / contract

Carlos Chapman / Radio du Futur. Experimental downstream artistic rules, not canonical rules / règles artistiques expérimentales en aval, séparées du canon.

## Boundary / Frontière

`validated session -> api.engine.translate(session) -> realize(spec_result, options) -> realization -> midi_bytes(realization)`

`realize` is pure: no disk, network, global randomness or mutation of its arguments. `midi_bytes` reads the new schema, validates relational invariants, then serializes with Mido. The CLI validates the existing session schema including date-time formats before calling the unchanged engine. No new HTTP route, server or DAW dependency. Supported engine contract: 0.6.0; reject other versions pending parity review.

`realize` est pure : aucun accès disque ou réseau, aucun état aléatoire global, aucune mutation des arguments. L'export lit le nouveau schéma puis vérifie aussi les relations entre événements et options. La CLI valide la session existante, y compris les dates. Le moteur, le canon et les schémas publics préexistants restent intacts. Aucun endpoint ajouté.

```python
from api.engine import translate
from realization import realize
from realization.midi import midi_bytes, validate_realization

result = realize(translate(validated_session), {"seed": 410, "bars": 4})
validate_realization(result)
data = midi_bytes(result)
```

## Options

Unknown option names are errors; booleans are not accepted as integers. / Les options inconnues sont refusées ; les booléens ne sont pas des entiers.

| Field / champ | Type, bounds / bornes | Default / défaut |
|---|---|---|
| seed | explicit integer / entier explicite, 0..4294967295 | required / obligatoire |
| bars | integer / entier 1..64 | 4 |
| meter | string / chaîne | `4/4` only / uniquement |
| mode | enum | `melody` or / ou `rhythm` |
| root_midi | integer / entier 0..127 | 60 |
| scale | unique integer semitone intervals 0..11, includes 0; normalized sorted / intervalles uniques, incluant 0, triés | chromatic / chromatique |
| register_span | integer semitones above root / demi-tons au-dessus de la racine 0..48, clipped at / tronqué à 127 | 24 |
| influence | finite number / nombre fini 0..1 | 1.0 |
| channel | integer / entier 1..16; MIDI wire / encodage 0..15 | 1 |
| tempo_policy | enum `host`, `suggested` | `host` |
| velocity_range | two integers 1..127, ordered / deux entiers ordonnés | [48,108] |
| silence | boolean / booléen | false |
| reprise | null or explicit decision / décision explicite : explicit_reprise, correction, comparison, requested_variation, regression_test | null |

## Input and unknown values / Entrée et valeurs inconnues

The engine result must supply nonempty `session_id`, supported `engine_version`, `music_spec` with finite `tempo_bpm` (20..300), `density` (0..1), supported regime, string structural/register labels, valid provenance and an explicit anti-recycling gate. Optional numeric controls may be absent or null: harmonic gravity then uses unbiased note selection; absent effect suggestions are omitted. Optional label lists default to empty behavior; supplied lists must contain strings. Unknown result fields are ignored with a warning and are never copied. Unknown structural/register labels use neutral behavior. Invalid known numeric fields are rejected even at zero influence. Unknown engine versions/regimes are errors, to avoid silently misinterpreting a changed contract.

Il faut un identifiant non vide, la version supportée, tempo et densité finis, un régime reconnu, les étiquettes structurelles, la provenance et la garde anti-recyclage. Les contrôles numériques facultatifs absents ou nuls restent inconnus : sélection harmonique neutre, suggestions d'effets absentes. Les champs inconnus du résultat sont ignorés avec avertissement, jamais copiés. Une étiquette structurelle inconnue reste neutre. Les champs connus invalides sont refusés, même à influence zéro. Une nouvelle version de moteur ou un régime inconnu exige une revue explicite.

If the gate is flagged OR motifs are present, generation (including silence) requires a `reprise` decision. Retain the motifs and decision; never clear quarantine. The canonical gate currently performs substring detection, not a complete novelty analysis. It does not prove that six dimensions have been renewed. That remains an artistic review task.

Une garde active OU des motifs détectés exigent une décision de reprise, même pour du silence. La détection canonique par sous-chaînes ne mesure pas toute la nouveauté et ne prouve pas le renouvellement de six dimensions ; cela reste une vérification artistique.

## Experimental musical rules / Règles musicales expérimentales

Sixteen candidate positions per bar (quarter-beat spacing), seeded weighted ranking without replacement. Selected count: `max(1, min(slots - bars, round(slots * effective_density * 0.85)))`. Effective density interpolates from 0.30 to canonical density. Zero density therefore retains one proposal unless intentional silence is selected. This bounded density and the 4/4 container are interface choices, not a genre assignment. No automatic four-on-the-floor, chords, program changes or drum-kit allocation.

Seize positions candidates par mesure, classées par priorité pondérée issue de la seed. La formule ci-dessus conserve des places sans attaque et garantit une proposition non vide. La densité zéro conserve une note ; `silence` est la demande explicite de silence. La mesure 4/4 est un conteneur, sans imposer de genre, d'accord, de preset ou de batterie.

| Regime / régime | Experimental attack vocabulary / vocabulaire d'attaques |
|---|---|
| active_weather | distributed uneven clusters / groupes inégaux répartis |
| living_mechanical | recurring quarter/half-beat weighting / poids récurrents à la noire et croche |
| walking_ostinato | alternating off-grid-step emphasis / appuis alternés décalés |
| montage_rupture | two concentrated windows per bar / deux fenêtres concentrées par mesure |
| contemplative_breathed | rare weighted entries, longer melodic holds / entrées rares et tenues mélodiques plus longues |
| place_song | phrase openings and response positions / départs et réponses de phrases |
| social_polyrhythmic | interleaved three- and four-slot emphasis / appuis entrelacés de trois et quatre positions |
| organic_dance | asymmetric body-led accents; declared but not emitted by engine / appuis corporels asymétriques ; déclaré sans être émis |

Profiles alter selection probability, not measured source rhythm or fixed genre presets. Microtiming is at most ±48 ticks (0.05 beat), scaled by influence, clipped at zero. Phrase emergence increases later weights; rarity/night favors early half-bars; transition decreases later weights; circulation alternates bar emphasis. Other structural modes retain neutral weights. Register labels bias selection low, upward, downward or mid/high; broad/balanced labels use the whole chosen range. Gravity biases to octave pivots within the selected scale; null is neutral. Rhythm always uses the selected note. Velocity is seeded within the selected range. Melodic duration is 0.25..1.75 beats before contemplative scaling and clipping; rhythm duration is 0.125 beat. Notes end by the next onset or clip end, with positive durations: monophonic output and safe retriggers.

Les profils changent une probabilité de sélection, sans reconstruire le rythme d'une prise de son. Le microtiming est limité à ±48 ticks et pondéré par l'influence. Émergence, rareté, transition et circulation pondèrent les phrases ; les autres structures sont neutres. Les étiquettes de registre orientent la sélection dans la plage choisie ; la gravité attire vers les pivots à l'octave. Le rythme conserve une seule note. Durées et vélocités sont déterministes ; les durées sont tronquées à la note suivante ou à la fin du clip. Aucune superposition ni note bloquée.

Influence zero uses the same musical baseline regardless of situation, including 96 BPM when embedding tempo. Source annotations and displayed suggestions still describe the input. Intermediate influence blends density, selection weights, register, gravity and microtiming. Effects are suggestions only, never automatic MIDI CC. Palettes/timbres/orchestration/sound roles/vocality remain annotated choices for the musician; no source contour is fabricated, no voice synthesized. No geo-cultural rules.

À influence zéro, les notes et le MIDI sont indépendants de la situation, y compris le tempo exporté de 96 BPM. Les annotations décrivent toujours la situation d'origine. Les effets restent des suggestions sans CC envoyé. Les palettes, rôles sonores et indications vocales sont des choix proposés au musicien ; aucun contour, voix ou déterminisme culturel n'est inventé.

## Serialization, privacy and MIDI / Sérialisation, confidentialité et MIDI

- Authoritative ticks: 960 per quarter-note beat. `start_beat` and `duration_beats` are exactly Python tick/960 divisions, not independently rounded. Stable order: onset, pitch, channel. / Ticks de référence ; les beats sont leur division par 960. Ordre stable : début, hauteur, canal.
- JSON Schema validates types and ranges; `validate_realization` additionally verifies clip bounds, monophony, tick/beat consistency, effective options, scale, velocities, quarantine, tempo policy and musical hash. Consumers must implement these relational checks too. / Le schéma ne remplace pas les contrôles de cohérence entre champs.
- Hash: SHA-256 of compact UTF-8 JSON with sorted keys, `ensure_ascii=False`, `allow_nan=False`. Content: realization version, PPQ, meter, clip ticks, events and embedded tempo. No generation date, session ID, seed, provenance or effect labels in that musical hash. Seed remains in options; the same musical result may have the same hash across different source metadata. Companion file hashes in `SHA256SUMS` cover complete files. / L'empreinte musicale exclut les métadonnées ; les empreintes des fichiers complets sont séparées.
- Counter randomness: first 8 SHA-256 bytes of `kairophonographe/0.1.0/{seed}/{counter}`, unsigned big-endian / 2^64. Counter starts at zero; all operations are ordered. No OS randomness or clock. / Aucun hasard global ni horloge.
- SMF type 0, one track, 960 PPQ, 4/4, no program changes/CC/SysEx. Note-offs precede same-tick note-ons; End-of-Track preserves full clip duration. `host`: no tempo event; `suggested`: one tempo event interpolated from baseline 96 BPM to canonical tempo, converted to integer microseconds/quarter. A host may ignore tempo/EOT; import/listening needs testing. / Les hôtes peuvent interpréter différemment tempo et silence final.
- Structured location, input observations, arbitrary provenance extras and intent are not copied. Only canonical summary fields and enumerated provenance sources are retained. Session IDs and allowed text are not anonymized; keep them publishable. / Les coordonnées structurées sont exclues, mais les textes libres autorisés ne sont pas anonymisés.
- No pair-level filesystem transaction: validate/serialize before writes; an OS disk failure could leave a partial output pair. Rerun with `--force` after fixing storage. Existing files are protected by default. / Une panne disque peut laisser une paire incomplète ; aucune transaction entre les deux fichiers n'est revendiquée.

## Decisions and limits / Décisions et limites

Mido 1.3.3 is pinned: pure-Python SMF support without a native MIDI backend, Python 3.11+ compatibility and MIT license. Its file API documents integer delta ticks and End-of-Track behavior: [Mido SMF reference](https://mido.readthedocs.io/en/stable/files/midi.html), [versioned MIT license](https://github.com/mido/mido/blob/1.3.3/LICENSE). Installed distributions retain their licenses; see `THIRD_PARTY.md`. Existing dependencies retain their ranges; the QA dependency snapshot records the actual test environment rather than promising a universal lockfile.

Mido 1.3.3 est figé pour son export MIDI en Python sans backend natif et sa licence MIT. Les autres dépendances conservent leurs plages existantes ; l'environnement testé est archivé dans QA. Les mappings canoniques ne sont pas dupliqués : les profils ci-dessus forment une nouvelle règle artistique versionnée. La divergence de huit régimes déclarés contre sept émis est documentée, sans modifier le canon.

No real-time scheduler, WAV analysis, automatic novelty proof, Max device, synthesis, polyphony or artistic approval. See `QA.md` and `MAX_FOR_LIVE_NEXT.md`. Before promoting any rule, use the existing listening and promotion protocols; this alpha does not amend them.

Pas de scheduler temps réel, analyse WAV, preuve automatique de nouveauté, périphérique Max, synthèse, polyphonie ou validation artistique. La promotion d'une règle exige toujours les protocoles publics existants.
