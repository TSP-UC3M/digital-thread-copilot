# Processus

Comment l'équipe planifie, construit et relit le projet. Les objets de planification vivent sur GitHub (issues, milestones, tableau du projet) ; les preuves qui doivent rester avec le code sont gardées dans ce dépôt, sous `docs/process/`.

## Scrum tel qu'appliqué ici

| Élément | Dans ce projet |
| --- | --- |
| Équipe | Trois membres ; rôles et responsables par bloc sur la page [Équipe](../team.md) |
| Sprints | Quatre, d'une semaine, le dernier raccourci par la date de livraison |
| Backlog | Une issue GitHub par étape du plan, avec un milestone (objectif OE1 à OE5, ou processus et livraison), un label de sprint, une personne assignée et un label de priorité |
| Planification du sprint | Au début de chaque sprint : objectif du sprint, issues engagées, heures prévues par membre |
| Suivi | Asynchrone, sur les issues et les pull requests ; une courte réunion d'équipe quand une décision est nécessaire |
| Revue et rétrospective du sprint | À la fin de chaque sprint : issues terminées, heures passées par rapport aux heures prévues, vérification des règles de repli datées du périmètre, au moins une action d'amélioration avec un responsable |
| Incrément | `main` après chaque pull request fusionnée ; le site de documentation est reconstruit et publié à chaque fusion |

## Sprints

| Sprint | Dates | Priorité | Compte rendu |
| --- | --- | --- | --- |
| 1 | 2026-11-16 au 2026-11-22 | Énoncé du problème et état de l'art, mise en place du processus, squelette du code et intégration continue, registres de décision | [Sprint 1](sprint-1.md) |
| 2 | 2026-11-23 au 2026-11-29 | Données du cas d'étude, ontologie et formes, ingestion, outils déterministes, questions de référence | [Sprint 2](sprint-2.md) |
| 3 | 2026-11-30 au 2026-12-06 | Copilote, garde-fous, chat web, packaging, exécutions de l'évaluation ; gel des fonctionnalités le 2026-12-06 | [Sprint 3](sprint-3.md) |
| 4 | 2026-12-07 au 2026-12-10 | Verdict de l'évaluation, rapport de vérification, répétition sur une machine vierge, livraison et soutenance | <span class="v3">pas de compte rendu séparé : voir le [rapport de vérification](../verification-report.md) et la [présentation](../defense/v1-presentation.md)</span> |

Chaque compte rendu de sprint (`docs/process/sprint-<n>.md`) donne l'objectif, les issues engagées et terminées, les heures prévues et passées, et la rétrospective.

## D'une idée à `main`

Une tâche, une issue, une branche, une pull request.

1. Une issue décrit la tâche et nomme l'étape du plan.
2. Le responsable travaille sur une branche créée à partir d'un `main` à jour.
3. Vérifications locales avant le push : construction de la documentation en mode strict, vérification des traductions, lint et tests.
4. Une pull request est ouverte ; son titre suit les Conventional Commits et devient le message de commit sur `main` (squash merge).
5. L'intégration continue lance les mêmes vérifications. Un coéquipier qui n'en est pas l'auteur relit et approuve, avec une note qui indique ce qui a été vérifié. <span class="v3">Depuis le 2026-12-16, le projet a une seule personne pour le maintenir : une relecture est bienvenue mais n'est plus obligatoire, et les vérifications doivent réussir.</span>
6. Après la fusion, le site est publié et l'issue est fermée.

Les règles et commandes détaillées sont dans `CONTRIBUTING.md` à la racine du dépôt.

## Définition de « terminé »

Une étape du plan est terminée quand son critère mesurable est atteint et montré (commit, fichier ou lien), que sa pull request est approuvée par un coéquipier et fusionnée, que la documentation qu'elle modifie est mise à jour dans la même pull request, et que tout usage d'IA générative est déclaré sur la page [Usage de l'IA](../ai-usage.md). <span class="v3">Depuis le 2026-12-16, le projet a une seule personne pour le maintenir : une relecture est bienvenue mais n'est plus obligatoire, et les vérifications doivent réussir.</span>

## Décisions et preuves

| Quoi | Où |
| --- | --- |
| Décisions techniques et de cadrage | [Décisions](../adr/index.md) |
| Usage de l'IA générative | [Usage de l'IA](../ai-usage.md) |
| Rôles et responsabilités | [Équipe](../team.md) |
| Contributions de chaque membre | [Contributions](contributions.md) |
| Export des issues, milestones et sprints | `docs/process/`, exporté par script avant la livraison |
| Plan de la soutenance | [Plan de soutenance](../defense/slide-plan.md) |
| Améliorations laissées pour une version 2 | [Améliorations après la soutenance](v2-after-defense.md) |
