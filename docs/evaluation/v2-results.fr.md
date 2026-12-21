---
status: v2
---

# Résultats de la version 2

Exécutions mesurées de la version 2 (scénario A, qualité de l'agent sur les questions agrégées), comparées avec la
version livrée `v1.0.0`. Même [protocole d'évaluation](../evaluation-protocol.md), même modèle et mêmes réglages, mêmes 20 questions
de référence gelées, plus 10 questions held-out écrites et gelées avant toute exécution de la version 2. Chaque nombre de
cette page vient de l'un des fichiers d'exécution ci-dessous ; les valeurs ont été calculées une fois avec les fonctions de
`eval/analysis.py` et écrites ici à la main. Les exécutions sont gelées, donc les valeurs ne changent pas.

La version 2 a été mesurée en deux tours. Le tour 1 (commit `4bf8858`) est décrit d'abord ; le tour 2 (commit `98c3c16`)
ajoute deux outils de lecture et un seul agent qui choisit ses outils, et il est décrit dans la section
[Tour 2](#tour-2-un-seul-agent-qui-choisit-ses-outils).

## Ce qui a changé dans l'agent

| Changement | Où |
| --- | --- |
| Chaque description d'outil dit quand appeler l'outil plusieurs fois (la phrase « couverture d'abord » de `test_results` reste en premier) | `core/tools/*.py`, étape A1 du plan |
| Nouvel outil `coverage_matrix` : les cas de test de chaque exigence, comptés, avec leurs résultats enregistrés | `core/tools/coverage_matrix.py`, étape A2 du plan |
| Le message système garde le texte de `v1.0.0`, puis une règle sur les appels multiples et 3 exemples travaillés avec des identifiants fictifs ; `coverage_matrix` est le sixième outil par défaut | `copilot/agent.py`, étape A3 du plan |
| `impact` prend une entrée optionnelle `kinds` et ne renvoie que les listes touchées de ces types | `core/tools/impact.py`, étape X1 du plan |

Inchangés : le modèle et ses réglages, le garde-fou, le graphe et le cas d'étude, les métriques et les
seuils. `tool_choice` à `required` n'est pas utilisé : le spike de l'étape A0 du plan a montré que le GitHub Copilot
SDK 1.0.34 ne le transmet pas.

## Dispositif

| Élément | `v1.0.0` | Version 2 |
| --- | --- | --- |
| Fichier d'exécution, 20 questions gelées | `eval/runs/measurement.json` | `eval/runs/v2-measurement.json` |
| Fichier d'exécution, 10 questions held-out | `eval/runs/v1.0.0-heldout-C.json` (C seulement) | `eval/runs/v2-heldout.json` |
| Commit du code | `7639a12` | `4bf8858` |
| Modèle | qwen3-8b-ctx24k (qwen3:8b `500a1f067a9f`, contexte de 24,576 tokens), raisonnement `none` | identique |
| Fournisseur | Ollama 0.40.18 | Ollama 0.40.21 |
| Exécutions des questions gelées | 2026-12-03 au 2026-12-04, 180 exécutions | 2026-12-17, 180 exécutions |
| Exécutions des questions held-out | 2026-12-17, 30 exécutions | 2026-12-17, 90 exécutions |

R1 et R2 ne dépendent pas de l'agent ; ils ont été mesurés à nouveau pour que chaque fichier d'exécution contienne les trois
configurations et que les deux côtés utilisent le même serveur. Aucune exécution n'a été exclue et aucun écart n'a été enregistré dans les fichiers
d'exécution.

## 20 questions de référence gelées

Moyenne sur les questions de la moyenne des 3 répétitions ; taux d'hallucination cumulé sur les identifiants cités
(protocole, section 4).

| Configuration | Rappel `v1.0.0` | Rappel v2 | Précision, brute, `v1.0.0` | Précision, brute, v2 | Hallucination, brute, `v1.0.0` | Hallucination, brute, v2 | Temps moyen `v1.0.0` (s) | Temps moyen v2 (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C | 0.900 | 0.896 | 0.768 | 0.898 | 0.0 % | 0.0 % | 30.1 | 51.5 |
| R1 | 0.156 | 0.164 | 0.079 | 0.089 | 81.2 % | 74.3 % | 16.8 | 26.3 |
| R2 | 0.811 | 0.787 | 0.582 | 0.588 | 1.0 % | 0.0 % | 88.7 | 93.4 |

Après le garde-fou, la précision de C est de 0.914 dans la version 2 (0.768 à `v1.0.0`).

Critère principal du protocole (section 5), version 2, configuration C :

| # | Seuil | `v1.0.0` | Version 2 |
| --- | --- | --- | --- |
| 1 | Rappel moyen de C d'au moins 0.90 | 0.900, atteint | 0.896, non atteint |
| 2 | Précision moyenne de C, réponse brute, d'au moins 0.90 | 0.768, non atteint | 0.898, non atteint |
| 3 | Taux d'hallucination cumulé de C, réponse brute, d'au plus 5 % | 0.0 %, atteint | 0.0 %, atteint |
| 4 | Rappel de C plus élevé que R2, Wilcoxon p < 0.05 | +0.089, p = 0.7109, non atteint | +0.108, p = 0.4082, non atteint |

La décision sur l'hypothèse reste **rejetée** au tour 1 de la version 2 : le seuil 3 est atteint, les seuils 1, 2 et 4 ne le sont pas.
Au tour 2, elle est acceptée (section [Tour 2](#tour-2-un-seul-agent-qui-choisit-ses-outils)).

Par type de question, configuration C :

| Type | Questions | Rappel `v1.0.0` | Rappel v2 | Précision, brute, `v1.0.0` | Précision, brute, v2 |
| --- | --- | --- | --- | --- | --- |
| Traçabilité | 7 | 1.000 | 1.000 | 1.000 | 1.000 |
| Impact | 7 | 1.000 | 1.000 | 0.694 | 1.000 |
| Couverture | 6 | 0.667 | 0.653 | 0.583 | 0.659 |

Questions dont le rappel moyen ou la précision moyenne de C a changé :

| Question | Type | Rappel `v1.0.0` | Rappel v2 | Précision `v1.0.0` | Précision v2 |
| --- | --- | --- | --- | --- | --- |
| Q08 | impact | 1.000 | 1.000 | 0.143 | 1.000 |
| Q09 | impact | 1.000 | 1.000 | 0.800 | 1.000 |
| Q11 | impact | 1.000 | 1.000 | 0.733 | 1.000 |
| Q12 | impact | 1.000 | 1.000 | 0.182 | 1.000 |
| Q19 | couverture | 1.000 | 0.667 | 0.500 | 0.288 |
| Q20 | couverture | 0.000 | 0.250 | 0.000 | 0.667 |

Comparaison appariée de C, version 2 contre `v1.0.0`, par question (exploratoire, pas un critère du protocole) :
le rappel diffère sur 2 des 20 questions (rangs signés de Wilcoxon, p exacte = 1.0000) ; la précision brute diffère sur 6
(différence moyenne +0.130, p exacte = 0.0938).

## 10 questions held-out

Écrites et gelées par SHA-256 (`049382ce...8a3c`) avant toute exécution de la version 2, jamais utilisées pour ajuster l'agent.
Aucune exécution de `v1.0.0` n'existait sur elles : sa configuration C a été exécutée le 2026-12-17 avec le code du tag et le
harnais de la version 2, c'est pourquoi le champ commit de ce fichier d'exécution indique `7f023a4 (uncommitted changes)`.

| Configuration | Rappel | Précision, brute | Hallucination, brute | Temps moyen (s) |
| --- | --- | --- | --- | --- |
| C de `v1.0.0` | 0.533 | 0.613 | 0.0 % | 42.0 |
| C de la version 2 | 0.633 | 0.682 | 0.0 % | 56.5 |
| R1 | 0.111 | 0.032 | 79.7 % | 15.0 |
| R2 | 0.576 | 0.749 | 2.3 % | 94.4 |

| Type | Questions | Rappel de C, `v1.0.0` | Rappel de C, v2 | Précision de C, `v1.0.0` | Précision de C, v2 |
| --- | --- | --- | --- | --- | --- |
| Traçabilité | 4 | 0.583 | 0.583 | 0.583 | 0.583 |
| Impact | 3 | 1.000 | 1.000 | 0.933 | 1.000 |
| Couverture | 3 | 0.000 | 0.333 | 0.333 | 0.496 |

Tout le gain de rappel vient d'une question, H10 (exigences satisfaites par GPCA-ME09 et vérifiées par
exactement un test) : 0.000 à `v1.0.0`, 1.000 dans la version 2. Rappel de C contre R2 dans la version 2 : +0.057,
p exacte de Wilcoxon = 0.5781, non significatif.

## Ce que montrent les fichiers d'exécution

- **Plusieurs appels d'outils.** À `v1.0.0`, chacune des 60 exécutions de C sur les questions gelées a fait exactement un appel
  d'outil. Dans la version 2, 13 sur 60 en ont fait plus d'un (jusqu'à 12), et 14 des 30 exécutions sur les questions held-out.
  Le nouvel outil a été appelé 48 fois sur les questions gelées, dont 17 refusées par la vérification des entrées de l'outil.
- **Questions d'impact.** Chaque appel de `impact` dans la version 2 a passé `kinds` (18 sur 18 sur les questions gelées).
  Les réponses ne citent plus chaque liste de l'impact, et la précision des questions d'impact est passée de 0.694
  à 1.000 avec le même rappel.
- **Les questions de comptage restent le point faible.** Q16 (exigences vérifiées par plus d'un test) garde un
  rappel de 0.000 : dans 2 de ses 3 exécutions, la sortie de `coverage_matrix` listait GPCA-R04 et GPCA-R06 avec deux cas
  de test chacune, et la réponse disait quand même qu'aucune exigence n'en a plus d'un. Le modèle n'a jamais appelé l'outil
  sans `ids` (toutes les exigences) ; il a demandé 1 à 3 exigences à la fois (5 une fois), parfois avec `"all"`,
  une liste vide ou des identifiants qui n'existent pas, ce que l'outil refuse. Q19 a perdu du rappel dans une de ses 3 exécutions, où la réponse était « No supporting
  artifact found ».
- **Temps.** Le temps moyen de C est passé de 30.1 s à 51.5 s par question sur les questions gelées (médiane de 26.3 s à
  33.3 s), à cause du message système plus long et des appels supplémentaires.

## Tour 2 : un seul agent qui choisit ses outils { .v2 }

Deuxième mesure de la version 2, sur les mêmes 20 questions gelées et 10 questions held-out, avec le même protocole, le
même modèle et les mêmes réglages. Les sections ci-dessus sont le tour 1. Le cas d'étude agrandi (scénario B) est mesuré à
part : [résultats sur le cas d'étude agrandi](v2-scale-results.md).

### Ce qui a changé depuis le tour 1

| Changement | Où |
| --- | --- |
| Deux nouveaux outils de lecture : `list_artifacts` (les artefacts d'un type, filtrés) et `query_graph` (requête en lecture seule sur le graphe) | `core/tools/list_artifacts.py`, `core/tools/query_graph.py`, étapes X2 et X3 du plan |
| Un seul agent avec un seul message système : le texte du tour 1, puis les nouveaux outils, puis quand répondre, rédiger un cas de test ou proposer une architecture | `copilot/agent.py`, étape X7 du plan, pull request #207 |
| L'agent de l'évaluation a 9 outils : les 8 outils de lecture et `traceability_report`. L'agent du chat web reçoit aussi `draft_test_case` et `propose_architecture` (11 outils) ; il n'est pas mesuré | `core/tools/__init__.py` (`agent_tools`) |

### Dispositif

| Élément | Tour 2 |
| --- | --- |
| Fichiers d'exécution | `eval/runs/v2r2-measurement.json` (20 questions gelées), `eval/runs/v2r2-heldout.json` (10 questions held-out) |
| Commit du code | `98c3c16` (fusionné sous `9a94eea`, pull request #207) |
| Modèle et fournisseur | qwen3-8b-ctx24k, raisonnement `none`, Ollama 0.40.21 : comme au tour 1 |
| Exécutions | du 2026-12-18 au 2026-12-19, 180 exécutions sur les questions gelées et 90 sur les questions held-out |
| Texte de R2 | le cas d'étude entier (27 390 caractères), non coupé |

Aucune exécution n'a été exclue. Un écart est noté : l'exécution 3 de H03 en configuration C a été relancée après un délai
dépassé de 1 200 s.

### 20 questions de référence gelées

| Configuration | Rappel `v1.0.0` | Rappel tour 1 | Rappel tour 2 | Précision, brute, tour 1 | Précision, brute, tour 2 | Hallucination, brute, tour 2 | Temps moyen tour 2 (s) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C | 0.900 | 0.896 | 1.000 | 0.898 | 0.976 | 0.0 % | 47.7 |
| R1 | 0.156 | 0.164 | 0.139 | 0.089 | 0.053 | 83.0 % | 26.5 |
| R2 | 0.811 | 0.787 | 0.837 | 0.588 | 0.581 | 0.0 % | 102.5 |

Après le garde-fou, la précision de C est de 0.976 au tour 2, la même que celle de la réponse brute.

Critère principal du protocole (section 5), configuration C :

| # | Seuil | `v1.0.0` | Tour 1 | Tour 2 |
| --- | --- | --- | --- | --- |
| 1 | Rappel moyen de C d'au moins 0.90 | 0.900, atteint | 0.896, non atteint | 1.000, atteint |
| 2 | Précision moyenne de C, réponse brute, d'au moins 0.90 | 0.768, non atteint | 0.898, non atteint | 0.976, atteint |
| 3 | Taux d'hallucination cumulé de C, réponse brute, d'au plus 5 % | 0.0 %, atteint | 0.0 %, atteint | 0.0 %, atteint |
| 4 | Rappel de C plus élevé que R2, Wilcoxon p < 0.05 | +0.089, p = 0.7109, non atteint | +0.108, p = 0.4082, non atteint | +0.163, p = 0.0156, atteint |

Sur les 20 questions gelées, la décision sur l'hypothèse est **acceptée** au tour 2 : les quatre seuils sont atteints.

Par type de question, configuration C, tour 2 : la traçabilité (7 questions) et l'impact (7) ont un rappel et une
précision de 1.000 ; la couverture (6) a un rappel de 1.000 et une précision de 0.921.

Questions dont le rappel moyen ou la précision moyenne de C a changé depuis le tour 1 :

| Question | Type | Rappel tour 1 | Rappel tour 2 | Précision tour 1 | Précision tour 2 |
| --- | --- | --- | --- | --- | --- |
| Q16 | couverture | 0.000 | 1.000 | 0.000 | 1.000 |
| Q19 | couverture | 0.667 | 1.000 | 0.288 | 0.524 |
| Q20 | couverture | 0.250 | 1.000 | 0.667 | 1.000 |

Comparaison appariée de C, tour 2 contre tour 1, question par question (exploratoire, pas un critère du protocole) : le
rappel diffère sur 3 des 20 questions (différence moyenne +0.104, Wilcoxon exact p = 0.2500) ; la précision brute diffère
sur 3 (différence moyenne +0.078, p exact = 0.2500). Avec 3 questions qui diffèrent, le test ne peut pas descendre sous
p < 0.05.

### 10 questions held-out

| Configuration | Rappel tour 1 | Rappel tour 2 | Précision, brute, tour 1 | Précision, brute, tour 2 | Hallucination, brute, tour 2 | Temps moyen tour 2 (s) |
| --- | --- | --- | --- | --- | --- | --- |
| C | 0.633 | 0.833 | 0.682 | 0.906 | 0.0 % | 66.5 |
| R1 | 0.111 | 0.122 | 0.032 | 0.050 | 79.0 % | 12.4 |
| R2 | 0.576 | 0.516 | 0.749 | 0.721 | 0.0 % | 84.3 |

Rappel de C par type, tour 2 : traçabilité 0.917 (4 questions), impact 1.000 (3), couverture 0.556 (3).

Sur les questions held-out, les quatre seuils ne sont pas tous atteints : rappel 0.833 (seuil 1 non atteint), précision
0.906 (atteint), hallucination 0.0 % (atteint), rappel de C contre R2 +0.318 avec Wilcoxon exact p = 0.0742 (seuil 4 non
atteint). Le protocole prend sa décision sur les 20 questions gelées ; les questions held-out montrent jusqu'où le gain
tient sur des questions jamais utilisées pour régler l'agent.

| Question | Type | Rappel tour 1 | Rappel tour 2 | Précision tour 1 | Précision tour 2 |
| --- | --- | --- | --- | --- | --- |
| H03 | traçabilité | 0.333 | 1.000 | 0.333 | 1.000 |
| H04 | traçabilité | 0.000 | 0.667 | 0.000 | 0.667 |
| H08 | couverture | 0.000 | 0.833 | 0.000 | 1.000 |
| H09 | couverture | 0.000 | 0.000 | 0.556 | 0.685 |
| H10 | couverture | 1.000 | 0.833 | 0.933 | 0.711 |

### Ce que montrent les fichiers d'exécution du tour 2

- **Moins d'appels, le bon outil.** 10 des 60 exécutions de C sur les questions gelées ont fait plus d'un appel d'outil
  (jusqu'à 3), contre 13 au tour 1 (jusqu'à 12). `coverage_matrix` a été appelé 15 fois, dont 6 refusées par la
  vérification des entrées de l'outil, et `list_artifacts` 12 fois (3 refusées).
- **H09 est l'échec qui reste.** « How many test cases verify the requirements satisfied by GPCA-ME05? List them. » Dans
  ses 3 exécutions, l'agent a d'abord appelé `trace` sur GPCA-ME05 et nommé les bonnes exigences (GPCA-R06, R07, R08, R09
  et R12), puis il a appelé `coverage_matrix` sur GPCA-R01 et GPCA-R02 (et GPCA-R03 une fois), pas sur ces exigences, et
  il a répondu qu'aucun résultat de test n'était disponible. Son rappel reste à 0.000 ; à elle seule, elle retire 0.100 au
  rappel moyen de C sur les questions held-out.
- **Temps.** Le temps moyen de C est de 47.7 s par question sur les questions gelées (médiane 33.0 s), contre 51.5 s au
  tour 1.

## Non mesuré

- L'agent du chat web (11 outils, tour 2) : non mesuré ; l'évaluation mesure l'agent à 9 outils.
- L'agent avec le raisonnement activé, et avec GitHub Copilot `auto` : aucune exécution mesurée dans la version 2.
- Le critère secondaire (référence manuelle) : non mesuré, comme à `v1.0.0`.
- Si le passage d'Ollama 0.40.18 à 0.40.21 change les résultats : non mesuré ; R1 et R2, qui ne
  dépendent pas de l'agent, ont bougé d'au plus 0.024 en rappel.
