---
status: superseded by ADR-0019
date: 2026-11-15
decision-makers: Ferdinand Lacroix
consulted: Séléné Colle Conte, Elio Bonnenfant
---

# Traductions : accueil et énoncé du problème seulement

## Contexte et problème

Le site existe en anglais, en français et en espagnol pour les premières pages. Chaque modification d'une page traduite coûte trois modifications, et environ 11 pages sont prévues.

## Facteurs de décision

- L'anglais est la langue de référence du dépôt.
- Les traductions terminées ne doivent pas être jetées.

## Options envisagées

- Chaque page en 3 langues
- Accueil et énoncé du problème seulement, figés au tag `v0.1-planteamiento`
- Supprimer les traductions

## Décision

Option retenue : « Accueil et énoncé du problème seulement, figés au tag `v0.1-planteamiento` », parce qu'elle garde les traductions existantes sans tripler le coût des pages à venir.

### Conséquences

- Bien, parce que la vérification de fraîcheur des traductions garde un sens sur deux pages.
- Mauvais, parce que les lecteurs des sites français et espagnol retombent sur l'anglais pour les autres pages.

### Confirmation

`python scripts/check_translations.py --strict` se termine avec le code 0 ; aucun fichier traduit n'existe pour les pages suivantes. Ce registre est accepté quand la pull request qui l'ajoute est approuvée par les décideurs.

## Avantages et inconvénients des options

### Chaque page en 3 langues

- Bien, parce que : site cohérent.
- Mauvais, parce que : trois fois le coût de chaque modification.

### Accueil et énoncé du problème seulement, figés au tag `v0.1-planteamiento`

- Bien, parce que : garde ce qui existe sans coût supplémentaire.
- Mauvais, parce que : les pages suivantes sont en anglais seulement.

### Supprimer les traductions

- Bien, parce que : le plus simple.
- Mauvais, parce que : jette un travail terminé.

## Plus d'informations

- Identifiant de la décision dans le plan du projet : T10. Décidée par Ferdinand Lacroix le 2026-11-15 à partir des options ci-dessus, qui ont été préparées avec un assistant d'IA (voir [Usage de l'IA](../ai-usage.md)).
- Exigences concernées : aucune (règle de documentation de l'équipe). Les identifiants sont ceux des exigences du projet v3 de la Practica 1 ; ils sont mis à jour à l'étape C1.
- <span class="v2">Remplacé par l'[ADR-0019](0019-translations-every-hand-written-page.md) le 2026-12-20 : chaque page écrite à la main est traduite.</span>
