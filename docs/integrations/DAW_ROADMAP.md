# Kairophonographe — DAW Integration & Musical Realization

**Radio du Futur · Carlos Chapman**  
**Document de conception et mission de développement / Design & implementation brief**  
Revision 0.2 · 3 December 2026 · lot A implemented on feature branch; host/listening validation pending

Reference baseline: public Kairophonographe 0.6.0 (manifest release 2026-10-04)

## Implementation record / Réalisations effectives — 2026-12-03

Mission 1, **lot A**, implemented in the public repository on `feature/ableton-integration`, from baseline `bb963ec9bc55995ab1aced57f246477850c6b9be`. Adapter alpha **0.1.0** is separate from unchanged engine **0.6.0**. This branch is a review candidate, not a new public release or artistic approval. The proposal below remains the long-term brief; this record states what actually exists.

La mission porte uniquement sur le dépôt public : aucun matériau du Lab privé n'a été importé. Le moteur, `canon/`, les schémas publics préexistants, l'API et les anciennes fixtures restent identiques. La branche est destinée à la revue, sans fusion, tag ni publication de release.

Delivered / livré :

- `realization/`: pure `realize(spec_result, options)`, explicit 32-bit seed, rhythm/melody, scale/register, influence, intentional silence, quarantine/reprise guard; validated type-0 MIDI export at 960 PPQ, positive paired notes, full clip End-of-Track, host/suggested tempo policies.
- `schemas/realization.schema.json`: separately versioned event/report contract, integer ticks plus derived beats, musical SHA-256, effective options, provenance, source summary, warnings and unmapped effect suggestions. Structured coordinates are excluded; arbitrary allowed text is not anonymized.
- `python -m realization ... --seed N --output clip.mid`: offline CLI, validated session input, MIDI + JSON, actionable errors and overwrite protection. No HTTP route or real-time processing introduced.
- Two new explicitly simulated situations (`wind-night`, `morning-courtyard`), two committed reproducible MIDI/JSON pairs, checksums and `scripts/realization_demo.py`.
- [French quickstart](QUICKSTART.fr.md), [English quickstart](QUICKSTART.en.md), [bilingual experimental rules and decisions](REALIZATION_CONTRACT.md), [QA evidence and listening matrix](QA.md), [benchmark](benchmark-windows.json), [dependency notices](THIRD_PARTY.md) and [lot B design note](MAX_FOR_LIVE_NEXT.md).
- Before: repository validation and 8 existing tests PASS. After: repository validation and **134 tests PASS** on Windows/Python 3.12.10, including independent SMF decoding, canonical output parity, clean/offline install and socket-blocked CLI. Existing Starlette/httpx deprecation warning remains. CI expanded to Windows/Linux, Python 3.11/3.12/3.13; remote results must be checked separately.

Observed differences / écarts constatés :

- Canon declares **eight** regimes, including `organic_dance`; engine 0.6.0 actually emits seven. Adapter covers all eight with a warning for the declared-only regime. No canonical change made.
- Current engine returns no captured onsets or contours, nor explicit Music ADN gesture fields. MIDI models density, weighted temporal behavior and register; labels/roles/instrumentation remain suggestions. No recorded contour, voice, source attack or acoustic trace is claimed preserved.
- Canonical quarantine is substring-based; it is not an automatic proof of six renewed dimensions. Explicit reprise is required when flagged, and recorded without erasing motifs.

Limits / limites : monophonic experimental phrases, 4/4 only, 1..64 bars, no synthesis, WAV analysis, automatic effects, transport scheduler, `.amxd` or plug-in. Host import, synth/Drum Rack listening, macOS and artistic evaluation are **NOT RUN**. CLI benchmark medians ~6–9 ms for four bars on the recorded Windows environment; no real-time guarantee. Filesystem writes are validated first but the pair is not an atomic transaction.

Next / suite : test the two MIDI clips and seed variations with a musician in Live 12, record exact OS/edition/build/instruments and existing listening-protocol feedback, then approve/revise the realization contract. Only after that, start lot B from the official Max MIDI Generator template with offline JSON import, explicit Apply and Undo/selection/loop/save tests. Lot C remains the separate transport/automation-capable track MIDI Effect. No fake `.amxd` and no premature multi-host claim.

Repository: https://github.com/CarlosMatthewMadocChapman/kairophonographe  
Proposed repository location: `docs/integrations/DAW_ROADMAP.md`  
Proposed implementation branch: `feature/ableton-integration`

This brief is a proposal for a downstream musical realization layer. It does not amend the project's canonical artistic rules or authorize a new public release. The product name, UI controls and numerical examples are proposals to validate with the author and musicians. The public engine is the reference; the private Lab and unpublished materials are outside the scope unless explicitly authorized.

## 1. Intention artistique et ambition

Le Kairophonographe traduit les forces d'une situation vécue, observée, décrite ou simulée en décisions musicales explicites. Une pluie, une marche, un paysage acoustique, un lieu, un état de lumière, une matière ou un moment de la journée peuvent devenir des partenaires de composition. Les décisions musicales restent des propositions artistiques et la personne qui compose conserve sa liberté.

La nouvelle couche donne une existence musicale concrète aux spécifications de ce moteur, à l'intérieur des logiciels que les musiciens utilisent déjà. Une personne peut choisir ses synthétiseurs, ses samples, ses voix, ses effets et ses structures, et explorer la contribution d'une situation à son œuvre. L'outil doit accueillir la techno psychédélique, les musiques expérimentales, la composition acoustique, les installations, l'ambient, la danse et d'autres pratiques sans imposer un genre musical par défaut.

Le premier produit distribué doit être simple, local, reproductible et utile avec un instrument existant. La trajectoire internationale vise des interfaces en anglais et en français, des fichiers MIDI standards, puis des intégrations natives dans les DAW. Le projet reste inscrit dans Radio du Futur, avec une attribution claire et un accès possible au moteur de recherche public.

## 2. État de départ vérifié

Sources du dépôt public consultées le 3 décembre 2026 :

- [README.md](https://github.com/CarlosMatthewMadocChapman/kairophonographe/blob/main/README.md) : périmètre, reproductibilité, principes, licences.
- [api/engine.py](https://github.com/CarlosMatthewMadocChapman/kairophonographe/blob/main/api/engine.py), blob `c51c27820bb413ed709ac5ab0ab00a94a6152625` : traduction déterministe.
- [api/app.py](https://github.com/CarlosMatthewMadocChapman/kairophonographe/blob/main/api/app.py), blob `ba2591ae8ce4d4797a330d64b57fd1d8c1af7b8f` : API FastAPI et validation JSON Schema.
- [schemas/session.schema.json](https://github.com/CarlosMatthewMadocChapman/kairophonographe/blob/main/schemas/session.schema.json), blob `d1f688a4759000e553ce1beaac116947f7cffe97` : contrat de session 0.6.0.
- [canon/manifest.json](https://github.com/CarlosMatthewMadocChapman/kairophonographe/blob/main/canon/manifest.json), blob `778d799ef0c4937c9ab83ae6987984fafd9dadef` : principes et fichiers canoniques.
- [examples/new-terrain/session.json](https://github.com/CarlosMatthewMadocChapman/kairophonographe/blob/main/examples/new-terrain/session.json) : exemple de régression existant (ne pas en faire un preset artistique).

Le moteur `api.engine.translate(session)` renvoie un objet comprenant `session_id`, `engine_version`, `music_spec`, `anti_recycling` et `provenance`. Le schéma exige `weather`, `place`, `sound`, `time`, `season` et la provenance correspondante. L'entrée sonore est descriptive : familles de sons, densité d'événements, périodicité et variabilité dynamique. Le code consulté n'analyse pas un WAV brut et ne synthétise pas une piste audio. Les coordonnées sont facultatives et peuvent être masquées. Plusieurs données météo peuvent être absentes ou nulles.

L'API publique actuelle comprend `GET /health`, `GET /v1/manifest`, `GET /v1/mappings/{name}` et `POST /v1/translate`. Le README recommande Python 3.11+ et indique les commandes `python scripts/validate_repo.py`, `pytest -q` et `uvicorn api.app:app --reload`.

Points à respecter : influences pondérées, absence de déterminisme culturel géographique, distinction entre mesure et simulation, anti-recyclage, conservation de traces reconnaissables de la source, reproductibilité et évaluation à l'écoute. Toute nouvelle règle de réalisation est identifiée comme expérimentale et versionnée séparément. Ne pas traiter les règles comme des causalités scientifiques.

## 3. Décision d'architecture

```text
Captured / described / simulated situation
  -> validated canonical session (existing schema)
  -> canonical translate() / POST /v1/translate (unchanged)
  -> music_spec + provenance + anti_recycling
  -> realization adapter (new, versioned)
  -> timed events + optional modulation suggestions + realization metadata
  -> Standard MIDI File / Ableton Max for Live / future DAW adapters
  -> musician's instruments, effects, recording and listening evaluation
```

Les étapes lentes (analyse audio éventuelle, requêtes API, accès disque, calcul Python) doivent rester en dehors du thread audio et du chemin de scheduling temps réel. Préparer les événements avant leur lecture. Le moteur de référence demeure indépendant des DAW. Le format d'échange et les algorithmes de réalisation sont communs aux interfaces. Ne pas dupliquer les mappings canoniques dans Max, JavaScript ou C++ sans tests de parité et décision explicite.

Ne pas modifier `canon/`, les schémas publics existants ou la réponse de `/v1/translate` pour faciliter la nouvelle interface. Si une anomalie est identifiée, la documenter séparément avec un test et une proposition de correction. La nouvelle réalisation peut utiliser un module Python importable et une interface CLI; une route API additionnelle versionnée n'est à introduire que si elle est réellement nécessaire et non cassante.

## 4. Produits et ordre de développement

| Étape | Produit | Fonction | Critère de passage |
|---|---|---|---|
| A | Kairophonographe MIDI | Session JSON -> spécification -> clip `.mid` + rapport JSON | Export déterministe, validation automatique et documentation |
| B | Kairophonographe for Ableton — Generator | Outil MIDI Max for Live, création de notes dans un clip | Fichier `.amxd` effectivement sauvegardé depuis Max et vérifié dans Live 12 |
| C | Kairophonographe for Ableton — Live | Effet MIDI de piste, contrôles et variations synchronisées au transport | Stop, loop, changement de tempo, automation et rappel de session validés dans Live |
| D | Audio source / Live Earth | Analyse de WAV/micro/flux et éventuelles modulations, routage audio | Mesures documentées, permissions, robustesse et validation d'écoute |
| E | Kairophonographe VST3 | Étude puis réalisation d'un plugin multi-DAW | Compatibilité par hôte, formats et architecture vérifiés |

Le premier MVP couvre A. B est le lot suivant ; ne démarrer son intégration qu'après validation du contrat de réalisation. C, D et E restent des lots distincts. Un générateur de clip et un effet MIDI de piste sont deux types de périphériques différents. Les outils MIDI de clip n'offrent pas la même automation que les périphériques de piste. Le format VST3 est accepté par Live et plusieurs autres DAW, mais le routage MIDI sortant et les catégories de plugins varient selon les hôtes : ne pas promettre un effet MIDI universel avant tests. Un plugin instrument VST3 avec son propre rendu audio est une autre architecture possible.

## 5. Contrat de réalisation (proposé)

Créer un module indépendant, par exemple `realization/`, avec un schéma de sortie et une version propre telle que `0.1.0`. Définir une fonction pure `realize(spec_result, options) -> realization` et conserver les résultats d'origine intacts. Documenter les types, unités, valeurs limites, valeurs absentes, champs inconnus et choix de sérialisation.

Options minimales : `seed` explicite (entier), `bars` (1, 2, 4, 8, 16 par exemple), `meter` (4/4 au MVP), `mode` (rhythm ou melody), `root_midi` (0..127, plage musicale bornée), `scale` (liste d'intervalles validée), `influence` (0..1), `channel` (convention documentée), `tempo_policy` (host ou suggested), et plage de vélocité. Les valeurs sont des décisions d'interface, pas des mesures environnementales. Le mode chromatique doit être possible ; aucune tonalité n'est déduite d'un lieu.

Le résultat doit contenir au minimum les versions, l'identifiant de session, une empreinte stable du contenu musical, les options effectives, la suggestion de tempo, la durée en beats et des événements triés avec `start_beat`, `duration_beats`, `pitch`, `velocity`, `channel`. Définir une précision fixe ou des ticks entiers et un ordre de tri stable. Prévoir des suggestions de modulation distinctes des événements de notes. Conserver la provenance et les avertissements anti-recyclage. Prévoir des métadonnées de réalisation dépourvues de coordonnées privées par défaut. Ne pas intégrer les dates de génération dans le contenu déterministe haché. Si la session est quarantinée, afficher le motif et exiger une décision explicite de reprise avant de générer ; cette garde appartient à l'adaptateur.

### Traductions musicales à expérimenter

| Champ canonique | Proposition de réalisation |
|---|---|
| `tempo_bpm` | Suggestion affichée ; tempo embarqué dans export hors DAW selon politique ; jamais de changement automatique du tempo global de Live |
| `density` | Nombre d'attaques, répartition de silences ; quantification et influence bornées |
| `kinetic_regime` | Famille de comportements rythmiques, variations, accents et organisation du temps |
| `structural_mode`, `register_bias` | Évolution des phrases, répartition des registres, continuité et ruptures |
| `harmonic_gravity` | Attraction expérimentale vers des notes pivots dans l'échelle choisie ; si null, comportement neutre |
| `space_decay_s`, `stereo_motion`, `spectral_brightness` | Suggestions d'effets ou valeurs de modulation explicites ; aucun changement de paramètre non mappé |
| `palettes`, `timbres`, `seasonal_orchestration` | Étiquettes et suggestions d'instrumentation choisies par le musicien |
| `sound_roles` | Attribution de rôles rythmiques ou mélodiques lorsque les données disponibles le permettent |
| `vocality` | Indication de comportement vocal ; synthèse et clonage vocal hors MVP |
| `source_preservation_rule` | Préserver le contour, le rythme, l'attaque ou la densité réellement présents dans les entrées ; signaler les informations non disponibles |

Le moteur renvoie sept régimes observés dans le code : `active_weather`, `living_mechanical`, `walking_ostinato`, `montage_rupture`, `contemplative_breathed`, `place_song` et également `social_polyrhythmic`. Vérifier la liste dans `canon/music_mapping.json` avant implémentation. Proposer des comportements contrastés et continus sans imposer systématiquement une grille quatre temps techno. L'exemple industrial/drydock existant reste un fixture. Composer au moins deux nouvelles situations pour les écoutes (par exemple une nuit venteuse en forêt et une cour habitée au petit matin), en renouvelant les variables et en les marquant `simulated`.

Le microtiming doit être borné, sans événements négatifs, hors clip ou notes bloquées. Le niveau d'influence zéro doit produire une base documentée indépendante des forces du lieu ; le niveau un applique pleinement les règles de réalisation proposées. Garder seed et intention explicites. Aucun aléatoire global non contrôlé. Si aucune donnée ne permet de reconstruire un contour d'oiseau ou une mélodie réelle, ne pas annoncer qu'ils ont été préservés.

## 6. MVP A : export MIDI portable

- Fournir une CLI avec entrée session JSON validée, choix des options, sortie `.mid` et `.json`, messages d'erreur compréhensibles, et commande de démonstration Windows/macOS. Les chemins et noms de commandes exacts sont à confirmer après inspection du dépôt.
- Choisir une bibliothèque MIDI maintenue, compatible avec la licence et les versions Python supportées ; justifier et fixer la dépendance. Préférer un format MIDI standard lisible par les DAW, avec unité PPQ documentée, méta-événements de tempo selon politique, note-on et note-off appariés, fin de piste.
- Créer un mode `rhythm` et un mode `melody`. Le premier peut jouer une note de percussion configurable ; le second utilise une échelle et un registre explicites. Tester un synthé et un instrument de batterie lors de la validation humaine.
- Conserver les silences et les variations de densité ; éviter les clips vides involontaires et autoriser un silence intentionnel documenté. Les modulations non portables demeurent dans le JSON compagnon.
- Démonstration : charger une session, choisir quatre mesures et une seed, générer deux clips distincts, les importer dans Live, associer un synthétiseur ou Drum Rack, écouter, ajuster et enregistrer les résultats.

Livrables A : code, schéma, tests, deux nouveaux exemples de session, deux exports MIDI reproductibles avec métadonnées, guide de démarrage anglais + français, note sur les règles expérimentales. Les fichiers d'exemple ne deviennent pas des règles canoniques.

## 7. MVP B : générateur de clip Max for Live

Ableton Live 12 dispose d'outils MIDI tiers `.amxd` dans les panneaux Generate et Transform. Les utilisateurs de Suite et de Standard avec l'extension Max for Live peuvent créer/éditer et utiliser des outils tiers selon le manuel. Vérifier la version exacte de Live et Max du testeur. Un export `.mid` reste le chemin de repli pour une édition sans Max for Live.

Partir du modèle officiel Max MIDI Generator dans Live, et utiliser les objets dédiés à ce type de périphérique. L'interface devra pouvoir charger un résultat de réalisation JSON local (hors ligne) avant d'ajouter éventuellement une communication HTTP locale asynchrone. Ne pas exiger que chaque utilisateur configure un serveur pour sa première écoute. Éviter les accès réseau pour chaque note. Dans un premier prototype, un fichier JSON généré en amont suffit pour valider la communication entre le moteur et l'interface. Prévoir une détection claire des versions incompatibles et des données invalides.

Interface de départ : import session/resultat, bouton Generate/Apply (selon les conventions de Live), seed, longueur, mode, tonalité/échelle, influence, état de la connexion si utilisée, tempo suggéré, densité et régime. Afficher les paramètres réellement modifiables ; un paramètre nécessitant le moteur doit signaler ce besoin. Respecter les notes existantes, le clip sélectionné, la longueur, l'échelle et Undo ; aucune écriture destructive silencieuse. Prévoir un moyen d'essayer plusieurs variations sans modifier la session canonique. Les contrôles visibles doivent être fonctionnels et accessibles, avec infobulles courtes.

Fournir source Max éditable (`.maxpat`, scripts et ressources si pertinents), instructions de création/sauvegarde du `.amxd` dans l'éditeur Max, dépendances et version minimale. Si l'environnement de développement ne contient pas Max/Live, livrer les sources et une procédure de construction ; ne pas renommer un JSON en `.amxd`, inventer un binaire ou annoncer sa validation. Un testeur équipé doit ouvrir, sauvegarder, charger puis tester le fichier. Une fois testé, distribuer via GitHub Releases et éventuellement Maxforlive.com, sous réserve des conditions de chaque plateforme.

## 8. Lot C : périphérique de piste et jeu en temps réel

Créer ultérieurement un Max MIDI Effect placé avant un instrument Ableton. Il peut générer des notes, adapter des notes entrantes ou déclencher des phrases pré-calculées. Prévoir explicitement les modes pass-through/generate/transform et le traitement des note-off. Synchronisation avec le transport hôte, signature, boucle, position, tempo et lecture/arrêt. Le mode génératif doit rester stable lors des changements de tempo, bypass, repositionnement, fermeture de Set et plusieurs instances.

Prévoir All Notes Off / arrêt propre des notes détenues par l'instance, sans couper les notes d'autres instruments. Paramètres automatisables via les mécanismes Max for Live documentés, valeurs bornées, lissage des modulations et mapping explicite des destinations. Les notes envoyées peuvent être enregistrées sur une piste MIDI selon le routage pris en charge par Live. Séparer les commandes asynchrones et la file de lecture. En cas de panne du service local, conserver la dernière séquence valide ou passer en mode sûr selon une option explicite.

## 9. Lots D/E : source audio, environnement et distribution multi-DAW

À terme, permettre de partir d'un WAV, d'une voix improvisée, d'une percussion corporelle, d'un micro ou d'un flux de paysage sonore. La première analyse pourra estimer attaques, densité, périodicité et variabilité dynamique et produire un objet conforme au schéma existant. Les familles sonores et les mesures incertaines doivent être confirmables par l'utilisateur. Conserver si possible les événements source et leur horodatage dans un format annexe. Un traitement granular, spectral ou vocal est un module artistique supplémentaire à spécifier indépendamment ; le moteur actuel ne le réalise pas.

Le Kairophonolocus et les flux de Locus Sonus peuvent devenir des sources optionnelles : vérifier droits d'enregistrement, réutilisation et attribution pour chaque source, qualité de service, format et autorisations. Pas de capture, d'envoi de voix, de géolocalisation ou de collecte automatique sans action et consentement appropriés. Préférer un traitement local et une provenance explicite. Les données météo en ligne restent optionnelles ; documenter les unités, la date et les limites de chaque fournisseur. L'instrument doit rester utile sans Internet et sans Suno. Les services de rendu génératif externes, dont Suno Studio, demeurent des workflows facultatifs avec export/import de fichiers et leurs propres conditions.

VST3 : étudier une couche C++ avec un framework compatible (par exemple JUCE ou SDK VST3), licences actuelles, packaging Windows/macOS, compatibilité architectures, signature/notarisation et tests par hôte. Déterminer si la première version est un instrument à rendu audio, un effet audio/modulateur ou une solution MIDI avec routage spécifique. Conserver le format d'événements commun. Aucun VST3, AU ou autre binaire annoncé sans compilation, scan et validation dans les logiciels ciblés. Ne pas lancer ce lot pendant A/B.

## 10. Tests et critères d'acceptation

Automatisables dès A :

1. Exécuter et conserver les résultats des validations et tests existants avant et après les changements. Aucun écart canonique involontaire.
2. Deux appels avec mêmes entrées, options, versions et seed donnent des événements identiques et des fichiers MIDI identiques à environnement fixé. Une variation de seed affecte une situation non dégénérée.
3. Vérifier la correspondance entre les sept régimes et leurs comportements expérimentaux, les valeurs nulles, les bornes, options incorrectes, données absentes, quarantaine et absence de fuite de coordonnées.
4. Notes MIDI 0..127, vélocités de note-on 1..127, canaux valides, durées positives, timestamps finis, notes dans le clip, note-off appariés, ordre stable. Parser le fichier généré avec un lecteur indépendant si possible.
5. Vérifier une influence nulle, maximale et intermédiaire, plusieurs longueurs, le respect de l'échelle, le tempo hôte, les microtimings et la stabilité des résultats pour des situations variées. Évaluer les invariants musicaux plutôt qu'une simple égalité de snapshots.
6. Tester une installation propre et l'exécution sans accès Internet après installation des dépendances ; documenter les plateformes réellement testées et les dépendances initiales.
7. Mesurer les temps de génération sur des fixtures, avec environnement et limites déclarés. Aucun objectif de latence temps réel revendiqué à partir d'un test CLI.

Validation humaine B/C : Windows et macOS selon disponibilité, Live 12 avec version exacte et édition; installation du périphérique, chargement, génération/import, Undo, sauvegarde/réouverture, erreurs, écoute de plusieurs instruments. C ajoute automation, transport, changements de tempo et de boucle, stop/bypass, notes bloquées, instances multiples et pertes de connexion. Enregistrer résultats et échecs dans un tableau avec statut PASS/FAIL/NOT RUN. Une seule plateforme testée autorise une alpha ciblée, jamais une revendication multi-plateforme complète.

Évaluation artistique : conserver pour chaque écoute la session, les versions, la seed, l'intention, les instruments, les réglages et le retour du musicien. Questions : entend-on des différences pertinentes entre situations ? Le résultat laisse-t-il de l'espace au musicien ? Les variations sont-elles utiles ? Est-ce que l'instrument évite la répétition de clichés ? Reprendre le protocole public d'évaluation existant sans le modifier silencieusement. Réunir les candidats aux nouvelles règles séparément pour discussion.

## 11. Publication, licence, documentation et bêta

Le README annonce le code MIT et les contenus canoniques/documentaires CC BY 4.0. Vérifier les fichiers de licence et les obligations des dépendances avant toute release. Ces licences ne couvrent pas les sons ou médias tiers. Prévoir le crédit Radio du Futur / Carlos Chapman, les notices des bibliothèques, le manifeste de release, les checksums et un changelog. Ne pas incorporer d'enregistrements privés, de prompts inédits, de coordonnées fines, de secrets ou de fichiers du Lab privé. Ne pas envoyer de télémétrie par défaut. Si un service local est introduit, le lier à `127.0.0.1`, borner les requêtes et éviter toute exposition inutile.

Proposition : alpha `0.1.0` de l'adaptateur distincte de la version 0.6.0 du moteur ; d'abord retour privé volontaire d'un musicien utilisant Live 12. Demander son OS, l'édition de Live, l'accès à Max for Live et son expérience musicale. Lui proposer une session simple, une deuxième variation, un clip qu'il peut transformer, et recueillir ce qui l'inspire ou freine son jeu. Aucun transfert de sa musique hors de ce qu'il accepte. Lancer les publications GitHub Releases et la page Radio du Futur après validation par le responsable du projet. Les décisions de gratuité, tarification et support restent ouvertes.

## 12. Organisation proposée du dépôt

Adapter ces chemins à l'architecture réelle, sans restructurer inutilement le dépôt :

```text
realization/                  # pure realization engine and MIDI export
schemas/realization.schema.json
integrations/ableton/         # Max source, scripts, setup notes (phase B)
examples/realization/         # new simulations + generated fixtures
tests/                       # new regression tests, existing tests retained
docs/integrations/           # this roadmap + bilingual quickstart + QA matrix
```

Ne pas engager de gros fichiers audio ou binaires non testés. Garder commits atomiques, branche dédiée et PR lisible. Dans la PR : expliquer les choix, écarts, résultats de tests, limitations, mode d'installation et prochain lot. Ne pas fusionner dans `main`, taguer ou publier sans décision du mainteneur.

## 13. Première mission Codex — exécution attendue

1. Lire ce document, le README, les fichiers de licence, le manifeste, les schémas, le moteur, les fixtures et les tests. Identifier tout écart entre cette feuille de route et le dépôt au commit de départ. Exécuter les tests existants.
2. Implémenter uniquement A (réalisation déterministe, CLI, export MIDI, schéma, documentation et exemples). Prendre en charge le garde-fou anti-recyclage et les valeurs nulles. Ne pas modifier le moteur canonique.
3. Ajouter tests et exemples, vérifier les exports par parsing et rédiger le guide de prise en main. Si un outil manque, consigner le blocage, continuer les travaux indépendants et ne pas simuler un succès.
4. Préparer une note courte de conception de B fondée sur le contrat réellement implémenté, sans créer un faux `.amxd`. Préparer une PR sur la branche dédiée et laisser les résultats prêts à vérifier.
5. Rendre un bilan explicite : fichiers modifiés, commandes réellement exécutées et résultats, liens de la PR si créée, limites, risques, et action suivante pour le testeur. Ne pas se contenter d'une proposition théorique lorsque le code A peut être réalisé.

## 14. Official technical references / documentation

- Ableton Live 12, [Max for Live](https://www.ableton.com/en/live-manual/12/max-for-live/) — types de périphériques, modèles de générateur, éditions et sauvegarde.
- Ableton Live 12, [MIDI Tools](https://www.ableton.com/en/manual/midi-tools/) — panneaux de clip, outils tiers, échelles et undo.
- Ableton, [Using third-party MIDI Tools](https://help.ableton.com/hc/en-us/articles/14462716734876-Using-third-party-MIDI-Tools) — installation `.amxd` ; vérifier chemins et version de Live avec le testeur.
- Ableton, [MIDI Tools and Device Updates FAQ](https://help.ableton.com/hc/en-us/articles/11535349458588-MIDI-Tools-and-Device-Updates-in-Live-12-FAQ) — limites de l'automation et validation des notes dans les outils de clip.
- Ableton, [Supported Plug-in Formats](https://help.ableton.com/hc/en-us/articles/5937501570460-Supported-Plug-in-Formats) — formats de plugins et plateformes.
- Cycling '74: consulter la documentation Max for Live MIDI Tools correspondant à la version installée de Max avant B, via Help > Reference > Max for Live > Guides.

References consulted 3 December 2026. Re-check version-sensitive host details at implementation time.

---

**Definition of success:** a musician can transform a documented situated moment into a playable, editable and reproducible musical phrase, using their own instrument and retaining control of the creative process. The common engine remains inspectable, and claims of compatibility match demonstrated tests.
