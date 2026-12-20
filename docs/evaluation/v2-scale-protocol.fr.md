---
status: v2
---

# Protocole d'évaluation du cas d'étude agrandi

Additif de la version 2 au [protocole d'évaluation](../evaluation-protocol.md), étape B5 du plan (scénario B,
passage à l'échelle). Question : le copilote (configuration C) garde-t-il son rappel et sa précision quand le fil numérique
ne tient plus dans le contexte du modèle de la configuration R2 ? Tout ce que cette page ne change pas est le
protocole de la version 1.0.0 : mêmes métriques, seuils, test apparié, répétitions et modèle. Aucune exécution n'a été faite sur
le cas d'étude agrandi ; cette page est écrite et gelée avant toute exécution.

## 1. Ce qui change

| Élément | Version 1.0.0 | Cas d'étude agrandi (cette page) |
| --- | --- | --- |
| Cas d'étude | `data/gpca` : 12 exigences, 18 éléments du modèle, 12 cas de test | `data/gpca-xl` : 60 exigences, 31 éléments du modèle, 57 cas de test ; les 12, 18 et 12 premiers sont ceux de `data/gpca`, inchangés |
| Liens de référence | `data/gpca/gold-links.csv` | `data/gpca-xl/gold-links.csv`, 282 liens (141 satisfies, 58 verifies, 83 depends-on) |
| Exigences non testées | 2 | 11 (`untested_on_purpose` de `data/gpca-xl/tests/test-cases.yaml`) |
| Résultats de test | `results-2026-11-29.xml` | `results-computed.xml`, calculé par le modèle de référence de `data/gpca-xl/reference_model/` |
| Questions | `eval/questions.yaml`, Q01 à Q20 | `eval/questions-xl.yaml`, X01 à X20 (section 3) |
| R2 | La question et le texte de tous les artefacts | La question et autant du texte des artefacts que le contexte peut en contenir (section 4) |

`data/gpca` n'est pas modifié, donc l'évaluation gelée de la version 1.0.0 reste reproductible.

## 2. Taille du fil

| Élément | Valeur | Source |
| --- | --- | --- |
| Contexte du modèle de R2 | 24 576 tokens | [protocole d'évaluation](../evaluation-protocol.md), section 3 |
| Caractères des 4 fichiers donnés à R2, `data/gpca-xl` | 106 435 | comptés sur les fichiers de `data/gpca-xl` (exigences, modèle, cas de test, résultats) |
| Tokens du prompt de R2 sur `data/gpca-xl` | non mesuré | mesuré avec le serveur Ollama par le compteur de taille de l'étape B1 du plan, avant les exécutions |

L'agrandissement s'est arrêté parce que le document d'exigences du cas d'étude n'avait plus d'exigence encodable,
avant les 1,5 fois le contexte prévus : l'estimation de l'étape B4c du plan, à environ 3,5 caractères par token, est
d'environ 1,2 fois le contexte. C'est une estimation ; la taille mesurée est présentée avec les résultats.

## 3. Questions

20 questions, comme dans la version 1 : 7 de traçabilité, 7 d'impact, 6 de couverture. 8 sont agrégées (un comptage, une liste sur un
ensemble, ou un filtre sur toutes les exigences), et 12 ont besoin d'artefacts à la fois de la partie de la version 1 et de la partie agrandie.
Les règles des questions sont celles de la section 2 du protocole, avec trois différences :

- Les questions ont été écrites par un assistant d'IA (code d'auteur `AI`) à partir des liens de référence seulement, après le
  dernier lot de données et avant toute exécution sur le cas d'étude agrandi, et à l'écart du travail sur l'agent de la
  version 2 (étapes A1 à A3 du plan). Ferdinand Lacroix les relit après le gel (relecteur `pending FL`).
- Les réponses de référence sont dérivées par script de `data/gpca-xl/gold-links.csv` avec les règles de
  `eval/questions.yaml` ; `tests/unit/test_eval_questions_xl.py` les recalcule et échoue à la moindre différence.
- Le gel est le SHA-256 de `eval/questions-xl.yaml`, enregistré dans la pull request de l'étape B5 du plan, puis le
  tag `eval-questions-xl` sur son commit de fusion. Une modification après la relecture donne un nouveau SHA-256, enregistré avant
  toute exécution.

Les identifiants X01 à X20 n'entrent jamais en conflit avec Q01 à Q20 (version 1) ou H01 à H10 (questions held-out de la
version 2).

## 4. Configuration R2 au-delà de son contexte

Décision DP-B2 (a) de Ferdinand Lacroix, 2026-12-16 : le harnais coupe lui-même le texte des artefacts à ce qui
tient dans le contexte moins une place fixe pour la réponse, de la même façon à chaque exécution, et enregistre dans le fichier d'exécution
quelle part du texte a été gardée. R2 est alors « le même modèle à qui l'on donne autant du fil que possible », toujours une vraie
référence pour le test apparié de la section 6 du protocole. La place pour la réponse et l'ordre dans lequel les
fichiers sont coupés sont fixés par l'étape B1 du plan et enregistrés dans le fichier d'exécution. C et R1 sont inchangées.

## 5. Exécutions et analyse

Comme dans la version 1 (sections 3 à 6 du protocole) : modèle `qwen3-8b-ctx24k`, 3 configurations, 20 questions,
3 répétitions, 180 exécutions dans un ordre aléatoire avec une graine enregistrée ; le rappel comme métrique principale ; seuils 0,90,
0,90 et 5 % ; test des rangs signés de Wilcoxon de C contre R2 sur le rappel. Le fichier d'exécution est `eval/runs/v2-scale.json`
(étape B6 du plan) ; la page des résultats est écrite par `eval/analysis.py` (étape B7 du plan). Le verdict de la version 1.0.0 n'est
pas modifié par ces exécutions.

## 6. Menaces à la validité ajoutées par le cas d'étude agrandi

| Type | Menace | Traitement |
| --- | --- | --- |
| Interne | Les nouvelles exigences, les éléments du modèle, les cas de test, les liens de référence et les questions sont tous écrits par un assistant d'IA | Chaque nouveau texte d'exigence est vérifié par rapport au document source par Ferdinand Lacroix (`checked_by`) ; les questions sont relues par lui ; les réponses de référence sont dérivées par script |
| Interne | Les questions pourraient favoriser les outils du copilote | Écrites à partir des liens de référence seulement, sans lire le travail sur l'agent (A1 à A3) |
| Construit | Les liens de dépendance entre éléments du modèle n'ont pas de cycle, mais certains éléments sont des pivots : une modification de GPCA-ME12 (interface du clinicien) touche les 60 exigences et une modification de GPCA-ME05 (gestionnaire d'alarmes) ou d'un capteur en touche 57, comme dans la v1 où les mêmes éléments touchent 9 ou 10 des 12 exigences | Indiqué ; les questions d'impact utilisent des éléments pour lesquels la réponse discrimine |
| Construit | R2 ne voit qu'une partie du fil, donc ses manques peuvent venir de la coupe et non du modèle | La part du texte gardée est enregistrée par exécution (section 4) |
| Externe | Le fil agrandi fait environ 1,2 fois le contexte de R2 (estimation), pas plus | Indiqué ; un fil plus grand demanderait un autre document source |
