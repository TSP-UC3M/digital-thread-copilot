---
status: summary
---

# Résumé

Ce que le projet voulait faire, ce qui a été fait et ce qui a été mesuré, avec une page par version.

| | [Version 1](v1.md) | [Version 2](v2.md) | [Version 3](v3.md) |
| --- | --- | --- | --- |
| But | Montrer qu'un copilote limité à des outils sur un graphe répond mieux que le même modèle seul | Corriger les questions où la version 1 échouait, et tester un cas d'étude plus grand | Vérifier le résultat dans un autre domaine, et trouver quand un graphe vaut la peine |
| État | Livrée (`v1.0.0`) et soutenue le 2026-12-10 | Publiée (`v2.0.0`) le 2026-12-20 | Exécutions en cours, pas encore de résultat |
| Cas d'étude | Pompe à perfusion, 12 exigences | Le même, puis agrandi à 60 exigences | La pompe agrandie, des feux automobiles (environ 50 exigences) et un fil généré de 1 008 exigences |
| Questions | 20 gelées | Les mêmes 20, 10 held-out, 20 sur le cas agrandi | 40 nouvelles par cas d'étude |
| Rappel du copilote | 0,900 | 1,000 gelées, 0,833 held-out, 0,907 cas agrandi | Non mesuré |
| Précision du copilote | 0,768 | 0,976 gelées, 0,906 held-out, 0,927 cas agrandi | Non mesurée |
| Hypothèse | Rejetée | Acceptée sur les questions gelées et sur le cas agrandi, pas sur les questions held-out | Ouverte |

## Comment lire les chiffres

Les mêmes questions sont posées à trois configurations du même modèle de langage :

| Configuration | Ce que reçoit le modèle |
| --- | --- |
| C, le copilote | La question et les outils sur le graphe |
| R1 | La question seule |
| R2 | La question et le texte de tous les artefacts, sans outils |

- **Rappel** : part des artefacts attendus que la réponse cite.
- **Précision** : part des artefacts cités qui sont corrects.
- **Hallucination** : part des identifiants cités qui n'existent pas.

L'hypothèse est acceptée quand quatre seuils sont atteints ensemble : un rappel d'au moins 0,90, une précision d'au
moins 0,90, une hallucination d'au plus 5 %, et un rappel significativement plus élevé que celui de R2 (p < 0,05). Les
détails sont dans le [protocole d'évaluation](../evaluation-protocol.md). Les questions held-out sont des questions
gardées à part, jamais utilisées pour régler l'agent.

<span class="v3">La version 3 utilise cinq seuils, sur deux tailles de fil et deux modèles de langage : voir [sa page](v3.md).</span>
