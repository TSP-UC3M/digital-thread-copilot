---
status: accepted
date: 2026-11-15
decision-makers: Ferdinand Lacroix
consulted: Séléné Colle Conte, Elio Bonnenfant
---

# Chef d'équipe et rôles

## Contexte et problème

L'énoncé note le rôle de chaque membre et une évaluation 360, et demande un chef d'équipe (PROYECTO_FINAL.pdf, p. 1).

## Facteurs de décision

- Un responsable par étape, pour les issues et les preuves de contribution.
- Pas de point de défaillance unique sur le copilote.

## Options envisagées

- Un chef et trois rôles : processus et CI/CD, données et ontologie, copilote et évaluation partagés
- Pas de rôles fixes, attribution issue par issue

## Décision

Option retenue : « Un chef et trois rôles : processus et CI/CD, données et ontologie, copilote et évaluation partagés », parce qu'elle donne à chaque étape un responsable et un relecteur : chef Ferdinand Lacroix ; processus et CI/CD Séléné Colle Conte ; données et ontologie Elio Bonnenfant ; copilote et évaluation partagés, avec les garde-fous pour Séléné Colle Conte et l'analyse statistique pour Elio Bonnenfant.

### Conséquences

- Bien, parce que `docs/team.md`, `CODEOWNERS` et les personnes assignées aux issues suivent un seul tableau.
- Mauvais, parce que la répartition par sprint est inégale et est rééquilibrée par l'équipe (décision ouverte sur la charge par membre).

### Confirmation

Chaque pull request du bloc H est relue par un membre qui n'en est pas l'auteur ; la page des contributions de l'étape K5 est générée à partir des issues et des pull requests. Ce registre est accepté quand la pull request qui l'ajoute est approuvée par les décideurs.

## Avantages et inconvénients des options

### Un chef et trois rôles : processus et CI/CD, données et ontologie, copilote et évaluation partagés

- Bien, parce que : responsabilités claires ; profils des membres respectés.
- Mauvais, parce que : le chef porte la coordination en plus de ses étapes.

### Pas de rôles fixes, attribution issue par issue

- Bien, parce que : flexible.
- Mauvais, parce que : preuves faibles pour le critère individuel.

## Plus d'informations

- Identifiant de la décision dans le plan du projet : T13. Décidée par Ferdinand Lacroix le 2026-11-15 à partir des options ci-dessus, qui ont été préparées avec un assistant d'IA (voir [Usage de l'IA](../ai-usage.md)).
- Exigences concernées : aucune (décision de processus). Les identifiants sont ceux des exigences du projet v3 de la Practica 1 ; ils sont mis à jour à l'étape C1.
- Chef nommé le 2026-11-15 ; répartition par membre proposée le même jour et confirmée dans [Équipe](../team.md) le 2026-11-22 : approbation de la pull request par Séléné Colle Conte, accord d'Elio Bonnenfant rapporté par Ferdinand Lacroix (confirmation sur GitHub à venir).
