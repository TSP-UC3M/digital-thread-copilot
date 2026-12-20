---
status: accepted
date: 2026-11-15
decision-makers: Ferdinand Lacroix
consulted: Séléné Colle Conte, Elio Bonnenfant
---

# Métriques de qualité du code : outils locaux avec une page générée

## Contexte et problème

L'énoncé demande des métriques de qualité du code source et refuse la documentation en dehors du dépôt (PROYECTO_FINAL.pdf, p. 9).

## Facteurs de décision

- Tout ce dont l'évaluateur a besoin est dans le dépôt.
- Les métriques sont régénérées par la CI.

## Options envisagées

- SonarCloud
- Outils locaux (linter, couverture, complexité, duplication) avec une page générée

## Décision

Option retenue : « Outils locaux (linter, couverture, complexité, duplication) avec une page générée », parce que les métriques sont alors versionnées et livrées avec l'archive.

### Conséquences

- Bien, parce que la page de qualité est régénérée à chaque fusion dans main (étape F3).
- Mauvais, parce qu'il n'y a pas d'historique hébergé des métriques.

### Confirmation

La page générée montre la couverture, les remarques du linter, la complexité et la duplication, et sa date correspond au dernier commit de main (étape F3). Le linter et la couverture sont déjà configurés dans `pyproject.toml`. Ce registre est accepté quand la pull request qui l'ajoute est approuvée par les décideurs.

## Avantages et inconvénients des options

### SonarCloud

- Bien, parce que : tableau de bord reconnu, gratuit pour les dépôts publics.
- Mauvais, parce que : les résultats vivent en dehors du dépôt.

### Outils locaux (linter, couverture, complexité, duplication) avec une page générée

- Bien, parce que : tout reste dans le dépôt.
- Mauvais, parce que : moins soigné.

## Plus d'informations

- Identifiant de la décision dans le plan du projet : T14. Décidée par Ferdinand Lacroix le 2026-11-15 à partir des options ci-dessus, qui ont été préparées avec un assistant d'IA (voir [Usage de l'IA](../ai-usage.md)).
- Exigences concernées : exigence de PROYECTO_FINAL.pdf, p. 9 ; NFR-SEC-01 pour l'analyse optionnelle des secrets. Les identifiants sont ceux des exigences du projet v3 de la Practica 1 ; ils sont mis à jour à l'étape C1.
