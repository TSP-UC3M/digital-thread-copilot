# Résultats par question

Rappel moyen de chaque configuration sur chacune des 20 questions de référence, à partir des exécutions mesurées de `eval/runs/measurement.json` (180 exécutions : 20 questions, 3 configurations, 3 répétitions). Chaque valeur est la moyenne des 3 répétitions d'une question ; les valeurs de C et de R2 sont les valeurs appariées du [test de Wilcoxon](../05-evaluation.md#paired-test-of-recall-c-against-r2) (protocole, section 6). Cette page n'ajoute aucune mesure et ne change pas le verdict de la [page des résultats](../05-evaluation.md).

Configurations ([protocole d'évaluation](../evaluation-protocol.md), section 3) : C, le copilote avec ses outils sur le graphe ; R1, la question seule ; R2, la question et le texte de tous les artefacts du cas d'étude. Les valeurs ont été calculées une fois à partir du fichier des exécutions et écrites à la main sur cette page ; les exécutions mesurées sont gelées, donc elles ne changent pas. Le texte des questions reste en anglais, tel qu'il a été gelé.

## Rappel par question

| Question | Type | Texte | C | R1 | R2 | C - R2 |
| --- | --- | --- | --- | --- | --- | --- |
| Q01 | traçabilité | List every test case that checks requirement GPCA-R01. | 1.000 | 0.000 | 1.000 | 0.000 |
| Q02 | traçabilité | Which requirements does GPCA-ME02 satisfy? | 1.000 | 0.111 | 1.000 | 0.000 |
| Q03 | traçabilité | Which requirement does GPCA-T07 verify? | 1.000 | 0.000 | 1.000 | 0.000 |
| Q04 | traçabilité | Which model elements satisfy GPCA-R09? | 1.000 | 0.000 | 1.000 | 0.000 |
| Q05 | traçabilité | Which requirements does GPCA-ME06 satisfy? | 1.000 | 0.000 | 1.000 | 0.000 |
| Q06 | traçabilité | Which test cases check requirement GPCA-R07? | 1.000 | 0.000 | 1.000 | 0.000 |
| Q07 | traçabilité | Which model elements satisfy GPCA-R11? | 1.000 | 0.000 | 0.333 | +0.667 |
| Q08 | impact | Which model elements are affected, directly or indirectly, when GPCA-ME07 changes? | 1.000 | 0.000 | 0.333 | +0.667 |
| Q09 | impact | Which model elements must be reviewed, directly or indirectly, if GPCA-R09 changes? | 1.000 | 0.444 | 1.000 | 0.000 |
| Q10 | impact | Which test cases must be re-run, directly or indirectly, if GPCA-ME13 changes? | 1.000 | 0.667 | 0.667 | +0.333 |
| Q11 | impact | Which requirements depend, directly or indirectly, on GPCA-R08? | 1.000 | 0.000 | 0.333 | +0.667 |
| Q12 | impact | Which model elements are affected, directly or indirectly, if GPCA-ME12 changes? | 1.000 | 0.083 | 0.083 | +0.917 |
| Q13 | impact | Which test cases are impacted, directly or indirectly, if GPCA-ME02 changes? | 1.000 | 0.857 | 1.000 | 0.000 |
| Q14 | impact | Which requirements are impacted, directly or indirectly, if GPCA-ME02 changes? | 1.000 | 0.952 | 0.476 | +0.524 |
| Q15 | couverture | Which requirements have no test? | 1.000 | 0.000 | 1.000 | 0.000 |
| Q16 | couverture | Which requirements are verified by more than one test? | 0.000 | 0.000 | 1.000 | -1.000 |
| Q17 | couverture | Which requirements satisfied by GPCA-ME05 have no test? | 1.000 | 0.000 | 1.000 | 0.000 |
| Q18 | couverture | Which requirements satisfied by GPCA-ME03 are not verified by any test? | 1.000 | 0.000 | 1.000 | 0.000 |
| Q19 | couverture | Which untested requirements depend on at least one other requirement? | 1.000 | 0.000 | 1.000 | 0.000 |
| Q20 | couverture | Which requirements are verified by exactly one test? | 0.000 | 0.000 | 1.000 | -1.000 |
| Moyenne | | | 0.900 | 0.156 | 0.811 | +0.089 |

## Rappel par type de question

| Type | Questions | C | R1 | R2 |
| --- | --- | --- | --- | --- |
| traçabilité | Q01 à Q07 | 1.000 | 0.016 | 0.905 |
| impact | Q08 à Q14 | 1.000 | 0.429 | 0.556 |
| couverture | Q15 à Q20 | 0.667 | 0.000 | 1.000 |

## Lecture

- Sur 12 questions, C et R2 ont tous les deux un rappel de 1. Le test apparié écarte ces différences nulles et porte sur les 8 autres questions.
- C est au-dessus de R2 sur 6 questions : Q07 (traçabilité) et Q08, Q10, Q11, Q12, Q14 (impact). C a un rappel de 1 sur chaque question de traçabilité et d'impact ; R2 manque des identifiants sur les questions d'impact (moyenne 0.556) et varie entre les répétitions sur Q07 et Q11 (rappel 1 dans une exécution sur trois, 0 dans les deux autres).
- C est en dessous de R2 sur 2 questions, Q16 et Q20, qui demandent un comptage de tests par exigence (plus d'un test, exactement un test) : C a un rappel de 0 dans ses 3 exécutions de chacune. Dans ces 6 exécutions, l'agent a fait un appel, à l'outil `coverage_gaps`, qui liste les exigences sans test ; aucun outil ne renvoie le nombre de tests de chaque exigence. C a répondu « No supporting artifact found. » dans 4 exécutions et a listé les exigences sans test dans les 2 autres (Q20).
- L'agent a fait exactement un appel d'outil dans chacune des 60 exécutions de C. Deux pistes sur la page des [améliorations après la soutenance](../process/v2-after-defense.md) : un outil qui compte les tests de chaque exigence, et un agent qui peut prévoir plusieurs appels d'outils.
- Avec 2 différences de -1 contre 6 positives, la différence des moyennes est de +0.089 et le test n'est pas significatif (p = 0.7109) : le résultat est non concluant, et non la preuve d'une absence de différence (protocole, section 6).
