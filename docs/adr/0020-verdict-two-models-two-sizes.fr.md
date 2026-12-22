---
status: accepted
date: 2026-12-22
decision-makers: Ferdinand Lacroix
---

<div class="v3" markdown>

# Verdict de la version 3 : deux modèles de langage, deux tailles de fil

## Contexte et problème

L'[ADR-0015](0015-evaluation-model.md) confie le verdict à un seul modèle local, `qwen3:8b` ; les exécutions avec un
modèle GitHub Copilot sont une réplication qui ne décide jamais. La version 3 demande quand un copilote sur un graphe
vaut la peine, et un petit modèle sur un petit fil ne peut pas y répondre. Dans la réplication de la version 1, sur 12
exigences, le copilote (C) et le même modèle avec tout le texte (R2) avaient tous deux un rappel de 0,983 : un modèle
plus grand lit un petit fil sans perte, donc le critère « C meilleur que R2 » n'y apprend rien.

## Facteurs de décision

- Des modèles proches de ceux d'aujourd'hui, et un résultat qu'un lecteur peut refaire sans compte.
- La même règle pour chaque modèle, écrite avant les exécutions.
- Un fil qui ne tient plus dans un prompt, comme dans un projet industriel.
- Aucun coût.

## Options envisagées

- Deux modèles, deux tailles de fil, cinq seuils
- Deux modèles avec les quatre seuils de la version 1 sur les petits fils
- Un modèle pour le verdict, l'autre en réplication, comme dans l'ADR-0015

## Décision

Option choisie : « Deux modèles, deux tailles de fil, cinq seuils », décidée par Ferdinand Lacroix le 2026-12-22, parce
qu'elle teste chaque affirmation là où elle peut être vraie ou fausse.

Chaque modèle reçoit son propre verdict, avec les mêmes seuils :

| # | Seuil | Lu sur |
| --- | --- | --- |
| 1 | Rappel moyen de C d'au moins 0,90 | Chaque petit cas d'étude : la pompe (60 exigences) et la voiture |
| 2 | Précision moyenne de C, réponse brute, d'au moins 0,90 | Chaque petit cas d'étude |
| 3 | Identifiants hallucinés par C, réponse brute, au plus 5 % | Chaque petit cas d'étude |
| 4 | Rappel de C supérieur à R2, Wilcoxon, p < 0,05 après la correction de Holm sur les deux modèles | Le grand fil généré (1 008 exigences) |
| 5 | Rappel de C pas inférieur à R2 de 0,10 ou plus (intervalle à 95 %), avec moins de tokens d'entrée | Les deux petits cas d'étude ensemble |

Un modèle est accepté quand ses cinq seuils sont atteints, et rejeté quand le seuil 1 ou 4 échoue ; sinon, l'hypothèse
est partiellement soutenue pour lui. La conclusion est « acceptée pour les deux modèles », « acceptée pour un seul
modèle », qui est nommé, ou « rejetée ».

Les modèles sont `qwen3:8b`, réglé comme dans l'ADR-0015, et GitHub Copilot avec le modèle `auto`, seul choix de l'offre
gratuite. GitHub choisit le modèle à chaque appel : le verdict porte donc sur « Copilot auto » aux dates des exécutions,
et les modèles qui ont répondu sont notés pour chaque exécution.

### Conséquences

- Positif : la conclusion peut dire pour quelle taille de modèle et de fil le graphe est utile, et à quel coût en tokens.
- Positif : le verdict avec `qwen3:8b` peut toujours être refait par n'importe quel lecteur.
- Négatif : le verdict avec Copilot ne peut pas être refait à l'identique, car le fournisseur change les modèles servis.
- Négatif : le grand fil est généré par un script (`scripts/generate_plant.py`), donc plus régulier qu'un vrai.
- Négatif : les seuils 4 et 5 ont été choisis après lecture des résultats des versions 1 et 2. Les questions sont
  nouvelles et aucune exécution mesurée de la version 3 n'existait au moment de la décision.

### Confirmation

`eval/analysis_v3.py` calcule les cinq seuils et la conclusion. Le protocole de la version 3 les reprend et il est gelé
par un tag avant la première exécution mesurée.

## Avantages et inconvénients des options

### Deux modèles, deux tailles de fil, cinq seuils

- Positif : chaque affirmation est testée là où elle peut échouer.
- Négatif : plus d'exécutions, et un cas d'étude généré à expliquer.

### Deux modèles avec les quatre seuils de la version 1 sur les petits fils

- Positif : le même critère qu'avant.
- Négatif : avec un modèle plus grand, on attend une égalité entre C et R2, quelle que soit la qualité du copilote.

### Un modèle pour le verdict, l'autre en réplication

- Positif : rien ne change.
- Négatif : le résultat ne dit rien des modèles utilisés aujourd'hui.

## Plus d'informations

- Remplace, pour la version 3 seulement, la règle de l'[ADR-0015](0015-evaluation-model.md) selon laquelle une
  réplication ne décide jamais. Les verdicts des versions 1 et 2 ne changent pas.

</div>
