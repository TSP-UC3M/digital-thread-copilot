# Équipe

Projet 10 du cours Digitalización de la Ingeniería de Sistemas Complejos (UC3M, 2026-2027) : copilote d'ingénierie fondé sur le fil numérique.

## Membres et rôles

| Membre | GitHub | Rôle |
| --- | --- | --- |
| Ferdinand Lacroix | `Froostiez` | Chef d'équipe ; copilote (agent, outils, interface) ; état de l'art |
| Séléné Colle Conte | `Selen-e` | Processus et CI/CD ; garde-fous du copilote |
| Elio Bonnenfant | `ebonnenfant` | Données, ontologie et ingestion ; évaluation et analyse statistique |

Le chef a été nommé le 2026-11-15. Le copilote et l'évaluation sont partagés entre les trois membres au niveau des étapes ; la personne assignée à chaque issue en est responsable.

## Responsabilité par bloc du plan

Chaque bloc a un responsable, qui répond de ses livrables, et un relecteur, qui approuve ses pull requests avec une note (voir [CONTRIBUTING](https://github.com/TSP-UC3M/digital-thread-copilot/blob/main/CONTRIBUTING.md), règle 10). Une pull request n'est jamais fusionnée sans l'approbation d'un coéquipier qui n'en est pas l'auteur. Les dossiers sont ceux de `.github/CODEOWNERS`, qui suit ce tableau : GitHub demande une relecture à leurs responsables. <span class="v3">Depuis le 2026-12-16, le projet a une seule personne pour le maintenir : une relecture est bienvenue mais n'est plus obligatoire, et les vérifications doivent réussir.</span>

| Bloc | Contenu | Responsable | Relecteur | Dossiers (code owners) |
| --- | --- | --- | --- | --- |
| A | Énoncé du problème et état de l'art | Ferdinand Lacroix | Elio Bonnenfant | `docs/00-planteamiento*`, `docs/01-state-of-the-art/`, `docs/reading-notes/`, `references/` |
| B | Processus Scrum sur GitHub | Séléné Colle Conte | Ferdinand Lacroix | `docs/process/`, `.github/` |
| C | Exigences, décisions, architecture | Ferdinand Lacroix | Elio Bonnenfant | `docs/adr/`, `docs/02-architecture.md` ; `requirements/` (C1) |
| D | Données du cas d'étude | Elio Bonnenfant | Ferdinand Lacroix | `data/`, `src/digital_thread_copilot/export/` |
| E | Ontologie et formes | Elio Bonnenfant | Ferdinand Lacroix | `ontology/`, `shapes/` |
| F | Squelette, CI/CD, qualité | Séléné Colle Conte | Ferdinand Lacroix | `scripts/`, `tests/`, `.github/workflows/`, `Dockerfile`, `compose.yaml` |
| G | Ingestion | Elio Bonnenfant | Ferdinand Lacroix | `src/digital_thread_copilot/ingest/` |
| H | Outils et copilote | Ferdinand Lacroix | Elio Bonnenfant | `src/` |
| I | Évaluation de l'hypothèse | Elio Bonnenfant | Ferdinand Lacroix | `eval/`, `docs/05-evaluation.md`, `docs/evaluation-protocol.md` |
| J | Documentation et vérification et validation finales | Séléné Colle Conte | Ferdinand Lacroix | `docs/` (partagé par les trois membres) |
| K | Livraison et soutenance | Séléné Colle Conte | Ferdinand Lacroix | `docs/defense/` |

Exceptions à l'intérieur d'un bloc, par étape : les exigences du projet (C1) sont sous la responsabilité d'Elio Bonnenfant ; l'ingestion des exigences (G1) et des cas de test et résultats (G3) sous celle de Séléné Colle Conte depuis la replanification du sprint 3 (2026-11-29) ; les garde-fous (H3) sous celle de Séléné Colle Conte ; la génération de brouillons de cas de test (H4) sous celle d'Elio Bonnenfant ; le harnais des métriques (I2) sous celle de Séléné Colle Conte ; la compétition finale (K4) sous celle d'Elio Bonnenfant ; la soutenance (K3) sous celle des trois membres. La personne assignée à chaque issue est responsable de son étape.

### Comment le travail est préparé

À partir du 2026-11-29, les étapes du plan sont préparées en parallèle, chacune par une session de travail d'un assistant d'IA générative (Claude, Anthropic) dédiée à un groupe d'étapes : données du cas d'étude, ontologie et formes, exigences et traçabilité, ingestion et outils, questions de référence, copilote, livraison, évaluation, documentation et soutenance. Chaque session travaille dans sa propre copie du dépôt (un git worktree) et n'écrit que les fichiers de ses étapes, pour que deux sessions ne modifient jamais le même fichier. Toutes les sessions suivent un seul ensemble de règles écrites : l'ordre entre les étapes, les vérifications à lancer avant un push, le format des commits et des pull requests, et la règle selon laquelle chaque usage de l'IA est déclaré sur la page [Usage de l'IA](ai-usage.md). Une session de coordination tient les décisions, le plan et l'état, et répond aux questions qui concernent plus d'un groupe. À partir du 2026-12-03, Elio Bonnenfant prépare aussi ses étapes dans sa propre session d'assistant sur son ordinateur, avec les mêmes règles.

Les membres gardent chaque décision et chaque vérification : ils choisissent entre les options qu'une session propose, lisent ce qu'elle a préparé, lancent les vérifications locales, commitent et poussent chaque pull request depuis leur propre compte, et approuvent les pull requests des autres avec une note qui indique ce qu'ils ont vérifié, comme pour toute autre pull request. Une session n'approuve jamais rien. Les décisions prises ainsi sont enregistrées avec le nom du membre qui les a prises.

## Objets de planification

Les labels, les milestones et le backlog sont définis dans des fichiers (`.github/labels.json`, `.github/backlog.json`) et appliqués par `scripts/github_setup.py` et par le workflow `labels`. Une issue existe par étape du plan, avec son sprint, sa priorité, son milestone et son responsable.

| Sprint | Dates | Objectif |
| --- | --- | --- |
| 1 | 2026-11-16 au 2026-11-22 | Énoncé du problème clos, processus en place, décisions prises, squelette avec CI |
| 2 | 2026-11-23 au 2026-11-29 | Fil numérique du cas d'étude dans le graphe, outils déterministes |
| 3 | 2026-11-30 au 2026-12-06 | Copilote, exécutions de l'évaluation, packaging ; gel des fonctionnalités le 2026-12-06 |
| 4 | 2026-12-07 au 2026-12-10 | Vérification et validation finales, documentation, livraison, soutenance |
