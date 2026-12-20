---
status: accepted
date: 2026-11-15
decision-makers: Ferdinand Lacroix
consulted: Séléné Colle Conte, Elio Bonnenfant
---

# Pile de l'agent : GitHub Copilot SDK dans le système

## Contexte et problème

L'énoncé rend l'IA générative obligatoire et cite OpenSpec et le GitHub Copilot SDK comme outils de référence, « pas seulement des prompts » (PROYECTO_FINAL.pdf, p. 4). Le copilote a besoin d'une boucle d'agent qui choisit et appelle nos outils déterministes. L'évaluateur doit pouvoir lancer le système sans nos identifiants (p. 9).

## Facteurs de décision

- Utiliser l'un des deux outils de référence de l'énoncé, pour qu'aucune approbation ne soit nécessaire.
- L'agent doit être limité à nos propres outils.
- Le modèle, son fournisseur et sa clé sont fixés par configuration, pas par le code.
- Le coût des exécutions de l'évaluation reste sous 2 EUR.

## Options envisagées

- GitHub Copilot SDK dans le système
- OpenSpec dans le processus de développement seulement
- Les deux

## Décision

Option retenue : « GitHub Copilot SDK dans le système », parce que c'est un outil de référence de l'énoncé et que le spike de faisabilité du 2026-11-16 a passé ses trois conditions d'échec : un outil personnalisé est appelé avec bring-your-own-key et sans compte GitHub, l'agent peut être limité à nos outils avec une liste blanche (`available_tools`, outils personnalisés sous la forme `custom:<name>`), et le même SDK tourne sans outils comme configuration de comparaison.

### Conséquences

- Bien, parce que la pile de l'agent ne demande aucune approbation et qu'un seul SDK sert au copilote et aux configurations de référence.
- Mauvais, parce que le SDK fixe des parties du prompt et expose peu de paramètres de génération, donc la variabilité d'une exécution à l'autre doit être mesurée par des répétitions ; un outil disponible n'est pas toujours appelé, ce que le garde-fou de l'ADR-0016 doit rattraper.

### Confirmation

Les tests fonctionnels de l'étape H2 appellent l'agent via le SDK avec des outils enregistrés sous la forme `custom:<name>` ; un test vérifie que la configuration de comparaison enregistre 0 outil (étape H6). Version figée : `github-copilot-sdk` 1.0.34. Ce registre est accepté quand la pull request qui l'ajoute est approuvée par les décideurs.

## Avantages et inconvénients des options

### GitHub Copilot SDK dans le système

- Bien, parce que : correspond à l'énoncé du problème ; outil de référence de l'énoncé ; bring-your-own-key fonctionne sans compte GitHub (spike H0).
- Mauvais, parce que : les instructions propres de l'agent décrivent un agent de programmation et coûtent environ 1550 tokens par requête ; pas de paramètre de température ni de graine.

### OpenSpec dans le processus de développement seulement

- Bien, parce que : réutilise l'expérience de la Practica 1.
- Mauvais, parce que : le copilote lui-même aurait besoin d'un autre framework d'agent, à faire approuver par le professeur.

### Les deux

- Bien, parce que : couvre entièrement « processus et/ou système ».
- Mauvais, parce que : environ 3 h de plus (étape C3), non disponibles dans le périmètre réduit.

## Plus d'informations

- Identifiant de la décision dans le plan du projet : T2. Décidée par Ferdinand Lacroix le 2026-11-15 à partir des options ci-dessus, qui ont été préparées avec un assistant d'IA (voir [Usage de l'IA](../ai-usage.md)).
- Exigences concernées : FR-TOOL-01 à FR-TOOL-04, FR-GRD-01. Les identifiants sont ceux des exigences du projet v3 de la Practica 1 ; ils sont mis à jour à l'étape C1.
- Repli annoncé au professeur le 2026-11-15 : un autre framework d'agent avec OpenSpec dans le processus, sous réserve de son approbation (l'étape C3 devient alors obligatoire). Confirmé après le spike le 2026-11-16.
