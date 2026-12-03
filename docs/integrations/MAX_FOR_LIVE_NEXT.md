# Next lot B / Prochain lot B — design note, not a device

The implemented boundary is `schemas/realization.schema.json` + `validate_realization()`, version 0.1.0. First review the notes, imports and listening results from A and approve the event contract with the author/musician. Only then start a Max MIDI Generator from Live's official template. No `.maxpat` or `.amxd` has been built or validated in this mission.

La frontière disponible est le schéma 0.1.0 et sa validation relationnelle. Première étape : écouter les exports A et valider ce contrat avec l'auteur et un musicien. Ensuite seulement, créer un Max MIDI Generator depuis le modèle officiel de Live. Aucun fichier Max ni `.amxd` n'est présenté comme réalisé.

## Local JSON first / JSON local d'abord

1. Import an already generated realization JSON outside the audio thread. Validate exact version, PPQ, schema and relational invariants before touching a clip; reject unknown versions. Offline import needs no Python server. / Importer le JSON pré-calculé hors thread audio et le valider avant toute écriture.
2. Read `start_beat`, `duration_beats`, pitch and velocity; ticks remain authoritative. JSON channel 1..16 must be translated explicitly wherever a destination uses 0..15. Verify scale/key against the chosen clip; never silently repitch. / Vérifier unités, canal, échelle et clip destinataire sans transposition silencieuse.
3. Show seed, original suggested tempo, mode, duration, influence, regime, warnings and reprise decision. In offline-import mode, seed/scale/influence are read-only source settings; editing them requires regeneration through the Python CLI. Show this limitation clearly. / En import hors ligne, ces paramètres sont informatifs : les modifier exige une régénération Python.
4. Preview in an empty/new clip or make replacement explicit. Generator behavior can replace notes in its target region: disable automatic application during initial review, offer an explicit Apply gesture, and test Undo, selection boundaries and loop length using the actual host conventions. / Prévisualiser dans un nouveau clip, expliciter le remplacement, vérifier Undo et la boucle.
5. Keep slow JSON/disk/validation and any future async local HTTP outside scheduling/audio. No request per note and no duplicated Python canonical mappings in Max. / Aucun accès réseau par note, aucun mapping canonique recopié.

Later, an optional local regeneration service may expose the same pure adapter, bound to 127.0.0.1 with bounded requests. It is not needed for the first offline importer. A separate track MIDI Effect (lot C) owns transport, automation, note-off recovery and multi-instance safety; those are not promises of a clip Generator.

Un service local asynchrone de régénération pourra réutiliser l'adaptateur sans dupliquer le canon ; il n'est pas nécessaire au premier importeur. Le périphérique MIDI de piste, son transport et son automation restent le lot C.

## Host verification / Vérification de l'hôte

Record OS, exact Live 12 build/edition, Max build and Max for Live entitlement. The manual describes Suite and Standard plus the Max for Live add-on; test the actual configuration rather than inferring compatibility from a file extension. Save the device from Max, reopen it in Live, then test import/Apply, Undo/Redo, selection, loop, clip scale, save/reopen, malformed/version-mismatched JSON and quarantine messages. Use both a synth and Drum Rack, two instances, and record a listening evaluation. Windows/macOS each need evidence before a cross-platform claim.

Consigner OS, versions exactes, édition et accès Max for Live. Sauvegarder réellement depuis Max, rouvrir dans Live et tester import, Apply, Undo, sélection, échelle, boucle, rappel, erreurs et écoute avec synthé et batterie. Chaque plateforme nécessite sa preuve.

Official references rechecked 2026-12-03: [Max for Live manual](https://www.ableton.com/en/live-manual/12/max-for-live/), [MIDI Tools manual](https://www.ableton.com/en/manual/midi-tools/), [third-party MIDI Tools installation](https://help.ableton.com/hc/en-us/articles/14462716734876-Using-third-party-MIDI-Tools), [automation/Undo FAQ](https://help.ableton.com/hc/en-us/articles/11535349458588-MIDI-Tools-and-Device-Updates-in-Live-12-FAQ). Consult Cycling '74 Help > Reference for the installed Max version before choosing object APIs. MIDI Tools do not offer track-device automation; the Generator and track MIDI Effect are distinct products.
