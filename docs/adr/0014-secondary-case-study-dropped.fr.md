---
status: accepted
date: 2026-11-15
decision-makers: Ferdinand Lacroix
consulted: Séléné Colle Conte, Elio Bonnenfant
---

# Cas d'étude secondaire abandonné

## Contexte et problème

L'énoncé du problème gardait le Simple Vehicle Model de la spécification SysML v2 comme second cas d'étude optionnel, pour vérifier la portabilité.

## Facteurs de décision

- Le périmètre réduit n'a pas d'heures de réserve.
- Le cas d'étude principal ne doit pas dépendre du secondaire.

## Options envisagées

- Le garder comme optionnel
- L'abandonner maintenant

## Décision

Option retenue : « L'abandonner maintenant », parce que les 4 h ne sont pas disponibles dans le périmètre réduit, et que le modèle de la pompe est écrit par l'équipe dans tous les cas : les artefacts GPCA publiés sont des modèles AADL, Simulink/Stateflow et UPPAAL, et nous n'y avons trouvé aucun modèle SysML v2.

### Conséquences

- Bien, parce que l'effort va à un seul fil numérique complet.
- Mauvais, parce que la portabilité vers un second système n'est pas montrée ; c'est indiqué comme une menace à la validité.

### Confirmation

L'énoncé du problème ne mentionne plus le cas d'étude secondaire une fois finalisé (étape A6). Ce registre est accepté quand la pull request qui l'ajoute est approuvée par les décideurs.

## Avantages et inconvénients des options

### Le garder comme optionnel

- Bien, parce que : montre la portabilité s'il reste du temps.
- Mauvais, parce que : 4 h peu susceptibles d'être disponibles.

### L'abandonner maintenant

- Bien, parce que : supprime une distraction ; une phrase à changer dans l'énoncé du problème.
- Mauvais, parce que : pas de vérification de la portabilité.

## Plus d'informations

- Identifiant de la décision dans le plan du projet : T15. Décidée par Ferdinand Lacroix le 2026-11-15 à partir des options ci-dessus, qui ont été préparées avec un assistant d'IA (voir [Usage de l'IA](../ai-usage.md)).
- Exigences concernées : aucune (décision de périmètre, objectif OE5). Les identifiants sont ceux des exigences du projet v3 de la Practica 1 ; ils sont mis à jour à l'étape C1.
- L'absence de modèle SysML v2 dans les artefacts GPCA est enregistrée, avec les pages visitées, dans le fichier de provenance (étape D1).
