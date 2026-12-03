# Simulated listening proposals / Propositions d'écoute simulées

Both sessions are new simulations, not recordings, canonical rules or genre presets. / Deux simulations nouvelles, sans enregistrement, règle canonique ou preset de genre.

| Example / exemple | Renewed situation / situation renouvelée | Output / sortie |
|---|---|---|
| wind-night | cold windy forest, wood/granite, sparse wind/silence, winter night, active_weather, selective low register / forêt froide venteuse, bois/granite, nuit d'hiver | melody, seed 410, MIDI 48, chosen scale 0,2,3,5,7,9,10, 4 bars |
| morning-courtyard | mild calm domestic courtyard, clay/wood, voices/birds described, spring dawn, social_polyrhythmic, upward emergence / cour habitée calme, argile/bois, voix et oiseaux décrits, aube printanière | rhythm, seed 411, note 36, 4 bars |

Compared with the industrial drydock fixture, these renew place, climate, sound, time, regime, palette/material and structure; the realization proposes breathing/interleaving gestures, not a claim that the engine extracts new Music ADN gesture fields. Neither triggers canonical quarantine. No actual birdsong contour or human speech is available or synthesized. Coordinates are withheld.

Ces exemples renouvellent lieu, climat, son, heure, régime, palette/matière et structure par rapport au drydock ; les gestes de respiration et d'entrelacement appartiennent à l'adaptateur, sans inventer de champ Music ADN dans le moteur. Aucun contour réel d'oiseau ou parole humaine n'est disponible. Les coordonnées sont absentes.

Regenerate from the repository root / régénérer depuis la racine :

```bash
python scripts/realization_demo.py --output-dir output/midi
```

Use the activated venv or the Python executable from the bilingual quickstart. `--force` explicitly replaces existing outputs. The committed pairs are in `generated/`; `SHA256SUMS` covers the four complete files. Tests regenerate both from recorded options, compare exact reports/MIDI bytes, and decode the SMF independently. Fixture values are evidence, not governing rules.

Les tests régénèrent les paires et comparent octets, rapports et décodage MIDI indépendant. `SHA256SUMS` couvre les quatre fichiers complets. Voir les [guides FR](../../docs/integrations/QUICKSTART.fr.md) / [EN](../../docs/integrations/QUICKSTART.en.md), [QA](../../docs/integrations/QA.md), et le protocole public `evaluation/PROTOCOL.md` pour l'écoute à réaliser.

License / licence: CC BY 4.0 — Kairophonographe, Carlos Chapman / Radio du Futur, adapter 0.1.0, engine 0.6.0. No third-party recordings or samples / aucun enregistrement ou sample tiers.
