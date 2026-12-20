# Répétition sur une machine propre (étape J5 du plan)

Journal des répétitions du parcours de l'évaluateur décrit dans le [guide d'exploitation](../operations.md) : extraire l'archive source d'une release sur une machine où le projet n'est pas installé, lancer la commande unique, et vérifier que chaque action réussit sans étape manuelle. Un échec donne une issue, fermée avant l'étape K2.

## Passage 1 : 2026-12-03, release v0.2.0-rc.1

| Élément | Valeur |
| --- | --- |
| Membre | Elio Bonnenfant (n'a pas écrit F4) |
| Machine | Ordinateur d'Elio Bonnenfant, Ubuntu 24.04.3 LTS, x86_64, 16 CPU logiques, 14 Go de mémoire |
| Docker | Docker Engine 29.1.3 et Docker Compose 2.40.3 (paquets Ubuntu `docker.io` et `docker-compose-v2`), installés pour ce passage ; aucune image et aucun cache de build avant le passage |
| Projet sur la machine | Un clone existe dans un autre dossier, avec son propre environnement Python ; il n'est pas utilisé : l'archive est extraite dans un nouveau dossier hors du clone, et le build tourne seulement dans le conteneur |
| Entrée | Archive source de la pré-release `v0.2.0-rc.1` (`digital-thread-copilot-0.2.0-rc.1.tar.gz`, téléchargée depuis la GitHub Release) |
| Commande | `docker compose up --build --wait`, depuis le dossier extrait |
| Début et fin | 17:10:20 à 17:12:30 (CET, UTC+1), code de sortie de la commande 0 |
| Durée totale | 2 min 10 s, du début de la commande au service en bonne santé, y compris le téléchargement de l'image de base `python:3.12-slim` |
| Étapes manuelles | 0 après la commande |

### Actions

| Action | Résultat | Preuve dans la sortie |
| --- | --- | --- |
| Build | Réussi | Dépendances installées dans l'image, `OK: install` |
| Test | Réussi | Lint et contrats d'import réussis ; 143 tests unitaires réussis et 16 ignorés (les tests provisoires de la décision PAR-2) ; 4 tests fonctionnels réussis ; `OK: check` |
| Documentation | Réussi | `mkdocs build --strict` a construit le site sans avertissement |
| Déploiement | Réussi | Image `digital-thread-copilot:local` construite ; conteneur `copilot` créé |
| Exécution | Réussi | Service démarré sur le port 8000 ; `http://localhost:8000/` a répondu HTTP 200 avec le site de documentation |
| Vérification | Réussi | Le contrôle de santé de `compose.yaml` est passé (`Healthy`) avant le retour de la commande ; `docker compose down` a arrêté et supprimé le service |

### Remarques

- Prérequis, pas une étape du projet : Docker n'était pas installé sur la machine. Elio Bonnenfant l'a installé avec `sudo apt install docker.io docker-compose-v2` et a ajouté son compte au groupe `docker` ; la commande a été lancée dans un shell qui avait ce groupe (`sg docker`) au lieu d'ouvrir une nouvelle session.
- Les commandes du passage ont été lancées par Claude Code dans la session d'Elio Bonnenfant, à sa demande (voir [Usage de l'IA](../ai-usage.md)).
- Aucun échec : aucune issue ouverte.
- `v0.2.0-rc.1` ne contient pas le copilote (étapes H1 et suivantes). Le service ne sert encore que la documentation, comme l'indique le guide d'exploitation. Le passage qui ferme J5 doit utiliser la release candidate de l'étape K1, avec le chat web de H8 et le mode rejeu de H7.

## Passage 2 : 2026-12-06, release v0.9.0-rc.1

| Élément | Valeur |
| --- | --- |
| Membre | Ferdinand Lacroix (n'a pas écrit F4) |
| Machine | Ordinateur de Séléné (hôte `meraxes-IdeaPad-3-15ALC6`), noyau Linux `7.0.0-43-generic` (build Ubuntu 24.04), x86_64, 16 CPU logiques, 13 Gio de mémoire (4,2 Gio disponibles avant le passage), 4 Gio de swap |
| Docker | Docker Desktop : Docker 29.10.0 et Docker Compose v5.7.0. Avant le passage : images `hello-world:latest` et `neshkeev/hadoop:latest`, conteneurs `hadoop` et `epic_newton` (tous deux arrêtés) ; aucune image et aucun conteneur `digital-thread-copilot`. Cache de build : non observé |
| Projet sur la machine | Aucun conteneur et aucune image du projet avant le passage ; autres copies du projet sur la machine : non observé. L'archive est extraite dans un nouveau dossier (`~/j5-pass-2/src/`) et le build tourne seulement dans le conteneur |
| Entrée | Archive source de la pré-release `v0.9.0-rc.1`, téléchargée avec `gh release download v0.9.0-rc.1 --repo TSP-UC3M/digital-thread-copilot --archive tar.gz` (nom du fichier : non observé) |
| Commande | `docker compose up --build --wait`, depuis le dossier extrait |
| Début et fin | 17:24:23 à 17:28:43 (CET, UTC+1), code de sortie de la commande 0 |
| Durée totale | 4 min 20 s, du début de la commande au service en bonne santé |
| Étapes manuelles | 0 après la commande |

### Actions

| Action | Résultat | Preuve dans la sortie (`j5-pass-2-output.txt`, numéros de ligne) |
| --- | --- | --- |
| Build | Réussi | Dépendances installées dans l'image (ligne 636, `Successfully installed`), `OK: install` (ligne 825) |
| Test | Réussi | `All checks passed!` (ligne 827) ; 445 tests réussis et 2 ignorés (`tests/unit/planned/test_planned_block_h.py`, raison `planned: step H3`) (lignes 954 à 956) ; une seconde suite : 25 réussis (ligne 972) ; `OK: check` (ligne 973) |
| Documentation | Réussi | `python -m mkdocs build --strict` (ligne 643) a construit le site en `en`, `fr` et `es` ; `Documentation built in 5.92 seconds` (ligne 999) |
| Déploiement | Réussi | Image `digital-thread-copilot:local` construite ; réseau `digital-thread-copilot_default` et conteneur `digital-thread-copilot-copilot-1` créés |
| Exécution | Réussi | Conteneur démarré ; `http://localhost:8000/` a répondu HTTP 200 et servi la page « Digital thread copilot » avec le chat (capture d'écran de 17:38) |
| Vérification | Réussi | `Container digital-thread-copilot-copilot-1 Healthy` (ligne 1030) avant le retour de la commande ; `docker compose down` a arrêté et supprimé le conteneur et le réseau (code de sortie 0) ; `docker ps -a --filter name=digital-thread-copilot` n'a ensuite listé aucun conteneur |

### Vérification du chat

| Question posée dans le navigateur | Résultat | Réponse et identifiants cités |
| --- | --- | --- |
| « Which test cases verify GPCA-R05? » (question de la procédure, tapée à la main) | Échec : pas de réponse | « There is no recorded answer for this question. In replay mode only the recorded questions have an answer: pick one of the suggested questions. » Aucun identifiant cité |
| « Which test case verifies GPCA-R05, and what is its last recorded result? » (question suggérée, cliquée ; observation supplémentaire, pas un remplacement de la question de la procédure) | Répondue | Appel d'outil affiché : `Used test_results GPCA-R05: 1 test case (1 not-run)`. Réponse : GPCA-R05 est vérifiée par GPCA-T06 ; dernier résultat enregistré GPCA-T06-RES, statut « not-run », raison « Skipped in JUnit XML: not run: no executable model of the pump (fallback of trigger D, decision T1-FD) ». Trace : GPCA-R05 -verified by-> GPCA-T06 -result-> GPCA-T06-RES (not-run), avec un diagramme. Artefacts cités : `GPCA-R05`, `GPCA-T06`, `GPCA-T06-RES` (capture d'écran de 17:39) |

Questions suggérées affichées sous la barre du chat (capture d'écran de 17:38) :

- Component GPCA-ME09: which requirements is it responsible for?
- If component GPCA-ME04 changes, which test cases are affected?
- Which test case verifies GPCA-R05, and what is its last recorded result?
- What does a change of requirement GPCA-R03 affect? List the model... (fin du texte : non observée)
- Is requirement GPCA-R12 verified by any test case?

### Remarques

- Prérequis, pas une étape du projet : Docker Desktop était installé mais pas lancé. Une première tentative s'est arrêtée avant tout build avec `Cannot connect to the Docker daemon at unix:///home/meraxes/.docker/desktop/docker.sock`. Docker Desktop a été démarré, `docker info` a réussi, et le passage a été relancé depuis le début dans un nouveau dossier.
- Les commandes du passage ont été préparées par Claude (chat) et lancées à la main par Ferdinand Lacroix dans un terminal de la machine ; Claude n'avait pas accès à la machine et a écrit ce rapport à partir d'un résumé de la sortie (`summary.txt`).
- La sortie contient des avertissements qui n'ont pas arrêté le passage : `Running pip as the 'root' user` (lignes 637, 805, 824) et un avis de l'équipe de Material for MkDocs sur MkDocs 2.0 (lignes 975 à 988).
- Les 6 actions ont réussi. La vérification du chat de la procédure n'a donné aucune réponse parce que la question de la procédure était mauvaise, pas le système : en mode rejeu (sans identifiant, comme un évaluateur le lance) seules les questions enregistrées ont une réponse, et la question écrite par le groupe 01 n'en faisait pas partie ; le chat l'a dit et a proposé les questions enregistrées. La question suggérée sur GPCA-R05 a obtenu une réponse avec son appel d'outil, ses artefacts cités et sa trace. Décision du groupe 01 (2026-12-06) : la vérification du chat des passages suivants utilise une question suggérée. Aucune issue ouverte : aucun défaut du système.
- Une recherche en lecture seule de `GPCA-R05` dans l'archive extraite (`grep -rIn`, 40 premières lignes seulement) l'a trouvé dans `eval/questions.yaml` (lignes 83 et 154) et `eval/runs/measurement.json` ; le fichier qui contient les questions enregistrées du mode rejeu : non observé.

## Passage final : 2026-12-06, release v1.0.0-rc.1

| Élément | Valeur |
| --- | --- |
| Membre | Ferdinand Lacroix (n'a pas écrit F4) |
| Machine | Ordinateur de Séléné (hôte `meraxes-IdeaPad-3-15ALC6`), noyau Linux `7.0.0-43-generic` (build Ubuntu 24.04), x86_64, 16 CPU logiques, 13 Gio de mémoire |
| Docker | Docker Desktop : Docker 29.10.0 et Docker Compose v5.7.0, démarré avant le passage. Images et cache de build avant le passage : non observés |
| Projet sur la machine | L'archive est extraite dans un nouveau dossier (`~/j5-final/src`) ; le label `com.docker.compose.project.working_dir` du conteneur indique `/home/meraxes/j5-final/src`. Le build tourne seulement dans le conteneur |
| Entrée | Archive source de la pré-release `v1.0.0-rc.1` (`digital-thread-copilot-1.0.0-rc.1.tar.gz`, 8 251 223 octets), téléchargée avec `gh release download v1.0.0-rc.1 --repo TSP-UC3M/digital-thread-copilot --archive tar.gz` |
| Commande | `docker compose up --build --wait`, depuis le dossier extrait |
| Début et fin | 22:38:49 à 22:43:40 (CET, UTC+1), code de sortie de la commande 0 (code de sortie de `docker compose`, pas de `tee`) |
| Durée totale | 4 min 51 s, du début de la commande au service en bonne santé |
| Étapes manuelles | 0 après la commande |

### Actions

| Action | Résultat | Preuve dans la sortie (`output.txt`, numéros de ligne) |
| --- | --- | --- |
| Build | Réussi | `OK: install` (ligne 818) |
| Test | Réussi | `All checks passed!` (ligne 820) ; 498 tests réussis et 2 ignorés (ligne 958) ; une seconde suite : 27 réussis (ligne 975) ; `OK: check` (ligne 976) |
| Documentation | Réussi | `Documentation built in 5.25 seconds` (ligne 1002) |
| Déploiement | Réussi | `Image digital-thread-copilot:local Built` (ligne 1022) ; conteneur `digital-thread-copilot-copilot-1` créé |
| Exécution | Réussi | Conteneur démarré ; le chat servi sur `http://localhost:8000/` |
| Vérification | Réussi | `Container digital-thread-copilot-copilot-1 Healthy` (ligne 1032) avant le retour de la commande ; `docker compose down` a supprimé le conteneur et le réseau (code de sortie 0) |

### Vérification du chat (mode rejeu)

| Étape | Ce qui a été envoyé | Résultat |
| --- | --- | --- |
| Question suggérée | « If component GPCA-ME04 changes, which test cases are affected? » (cliquée) | Étape d'outil `impact GPCA-ME04: 0 model elements, 2 requirements, 3 test cases affected` ; cas de test GPCA-T05, GPCA-T06 et GPCA-T07, via GPCA-R04 et GPCA-R05 ; cités : GPCA-ME04, GPCA-T05, GPCA-T06, GPCA-T07, GPCA-R04, GPCA-R05 |
| `/draft GPCA-R12` | Tapée | Proposition du cas de test GPCA-T13 « Emit an audible sound at the configured audio level », qui vérifie GPCA-R12, avec ses étapes ; « Nothing is written until you confirm » |
| Confirmer | Cliqué | GPCA-T13 écrit dans la copie de travail et le graphe réingéré ; le chat indique qu'en mode rejeu le texte d'une réponse enregistrée ne change pas et que les étapes d'outil montrent le nouveau graphe |
| `/architecture` | Tapée seule | Pas de réponse enregistrée ; le chat le dit et renvoie aux questions suggérées |
| `/architecture Propose an architecture for GPCA-R01, GPCA-R02 and...` | Commande suggérée, cliquée (fin de son texte : non observée) | Étapes d'outil `trace` sur GPCA-R01, GPCA-R02 et GPCA-R03, puis `propose_architecture` (deux fois) ; proposition de GPCA-ME19 PumpModeSelector (satisfait R01, R02, R03), GPCA-ME20 DrugFlowRegulator (R01, R02, R03) et GPCA-ME21 OutputFlowMonitor (R03) en SysML v2 pour `gpca.sysml` ; cités : GPCA-ME19, GPCA-ME20, GPCA-ME21, GPCA-R01, GPCA-R02, GPCA-R03 |
| Confirmer | Cliqué | GPCA-ME19, GPCA-ME20 et GPCA-ME21 écrits dans la copie de travail et le graphe réingéré |

### Remarques

- Les 6 actions ont réussi avec 0 étape manuelle, et le chat a répondu à la question suggérée, au brouillon et à la proposition d'architecture, chacun confirmé et écrit dans la copie de travail. Ce passage ferme l'étape J5.
- `/architecture` tapée sans demande n'a pas de réponse enregistrée : en mode rejeu seules les questions enregistrées répondent, et le chat l'a dit. L'étape de la procédure nommait la commande sans sa demande ; la commande suggérée, qui la porte, a fonctionné. Aucun défaut du système : aucune issue ouverte.
- Une tentative antérieure le même soir n'est pas comptée : son conteneur avait été démarré depuis l'archive de `v0.9.0-rc.1` (label `working_dir` dans un autre dossier), parce que le téléchargement de `v1.0.0-rc.1` n'avait pas tourné. Il a été arrêté, et le passage ci-dessus a été relancé depuis un nouveau dossier.
- Deux téléchargements ont échoué avec `HTTP 502: Server Error` de l'API GitHub pendant la soirée ; la même commande relancée a réussi.
- Les commandes du passage ont été préparées par Claude dans la session de coordination et lancées à la main par Ferdinand Lacroix dans un terminal de la machine ; Claude n'avait pas accès à la machine et a écrit ce rapport à partir des notes du passage (voir [Usage de l'IA](../ai-usage.md)).
