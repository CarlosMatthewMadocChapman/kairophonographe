# Kairophonographe MIDI — première réalisation

Carlos Chapman / Radio du Futur · adaptateur expérimental 0.1.0 · moteur public 0.6.0.

Vous obtenez une phrase de notes éditables à confier à votre instrument. Le résultat est une proposition artistique reproductible : les règles ne décrivent pas une causalité physique. Aucun compte, serveur, service musical ou accès Internet n'est requis après installation. Les deux exemples sont des situations entièrement simulées, sans audio ni voix enregistrée.

## Installer

Depuis la racine du dépôt public, avec Python 3.11 ou plus récent :

Windows PowerShell (aucune activation ni modification de politique nécessaire) :

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe scripts/realization_demo.py --output-dir output/midi
```

macOS / Linux (commandes fournies, validation locale Windows uniquement ; voir QA) :

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/realization_demo.py --output-dir output/midi
```

Les sorties sont `wind-night.mid` + `.json` (mélodie, seed 410, racine MIDI 48, échelle choisie 0,2,3,5,7,9,10) et `morning-courtyard.mid` + `.json` (rythme, seed 411, note 36). Quatre mesures de 4/4 chacune. Les exemples livrés dans `examples/realization/generated/` sont déjà prêts à importer. Le JSON conserve options, provenance, régime, limites et empreinte musicale ; conserver la session originale à côté pour reproduire les entrées.

## Composer une variation

Exemple PowerShell ; sur macOS remplacer le préfixe par `.venv/bin/python` :

```powershell
.venv\Scripts\python.exe -m realization examples/realization/wind-night/session.json --seed 412 --bars 4 --mode melody --root-midi 48 --scale 0,2,3,5,7,9,10 --influence 0.6 --tempo-policy host --output output/midi/variation.mid
.venv\Scripts\python.exe -m realization --help
```

La seed est obligatoire. Une même session, version et configuration redonne les mêmes notes et octets MIDI. Une autre seed propose une variation. `--influence 0` produit la base indépendante de la situation (densité cible 0,30, sélection uniforme, sans microtiming ; 96 BPM si tempo exporté). À 1, les règles expérimentales s'appliquent pleinement ; les valeurs intermédiaires mélangent les influences. Le rapport affiche toujours la suggestion canonique séparément.

`--mode rhythm --root-midi 36` répète la note choisie : choisissez vous-même sa percussion. `melody` utilise l'échelle explicite, chromatique par défaut, sans tonalité géographique. `--register-span 24` borne le registre au-dessus de la racine, tronqué à 127. `--channel 1` utilise la convention humaine 1..16. Les vélocités sont bornées par `--velocity-min 48 --velocity-max 108`. `--silence` demande explicitement un clip vide. Seul 4/4 est disponible ; de 1 à 64 mesures. Les sorties existantes sont protégées ; `--force` autorise leur remplacement. Le fichier d'entrée ne peut pas être remplacé par le JSON compagnon.

Une session quarantinée échoue avec son motif. Pour une comparaison décidée par vous : ajouter `--reprise comparison` (autres décisions dans `--help`). L'influence zéro et le silence ne contournent pas la garde. Cette décision est enregistrée, sans modifier la session ni effacer les motifs.

## Importer, jouer, écouter

1. Dans votre DAW, créez deux pistes MIDI et importez les deux `.mid` sur des pistes distinctes. Dans Live 12, essayez le glisser-déposer sur une piste MIDI. Vérifiez une longueur de quatre mesures, puis fixez manuellement la boucle si l'hôte ignore les silences de fin de piste.
2. Affectez un synthétiseur à `wind-night` et un Drum Rack ou instrument de batterie à `morning-courtyard`. Vérifiez que la note 36 déclenche le pad voulu ; les noms d'octaves diffèrent selon les logiciels.
3. Les démos utilisent `suggested` et embarquent un tempo ; certains hôtes proposent de l'importer. Pour conserver le tempo de votre Set, utilisez `host` : aucun événement de tempo n'est émis. Un lecteur MIDI autonome peut alors utiliser son défaut de 120 BPM. L'adaptateur ne contrôle jamais le transport de Live.
4. Écoutez, transformez les notes, comparez une autre seed puis enregistrez votre résultat dans le DAW. Les effets et étiquettes du JSON ne sont pas appliqués automatiquement.
5. Conservez session, JSON, seed, versions, intention, instrument, réglages et retour d'écoute selon `evaluation/PROTOCOL.md`. Ces écoutes restent à effectuer : les tests logiciels ne constituent pas une validation artistique ou Live.

Les phrases sont monophoniques ; aucune synthèse, audio, analyse WAV, automation ou voix n'est générée. Les familles sonores décrites ne donnent pas accès au contour réel d'un oiseau ou aux attaques d'une voix. Les limites figurent dans chaque rapport. Pour partager, ne mettez pas d'informations privées dans les identifiants ou champs textuels : les coordonnées structurées sont exclues, les textes autorisés ne sont pas anonymisés.

## Vérifier et aller plus loin

```powershell
.venv\Scripts\python.exe scripts/validate_repo.py
.venv\Scripts\python.exe -m pytest -q
.venv\Scripts\python.exe scripts/benchmark_realization.py
```

Voir le [contrat et les décisions bilingues](REALIZATION_CONTRACT.md), la [matrice de validation](QA.md), la [note Max for Live](MAX_FOR_LIVE_NEXT.md) et la [feuille de route](DAW_ROADMAP.md). Code MIT, documentation CC BY 4.0 ; aucun droit sur des médias tiers. Aucun `.amxd` ni plugin n'est livré à cette étape.
