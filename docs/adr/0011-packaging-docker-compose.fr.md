---
status: accepted
date: 2026-11-15
decision-makers: Ferdinand Lacroix
consulted: Séléné Colle Conte, Elio Bonnenfant
---

# Packaging : Docker Compose, environnement virtuel pour le développement

## Contexte et problème

L'énoncé demande qu'une nouvelle machine construise, teste, documente, déploie et lance le système avec une commande et sans étape manuelle (PROYECTO_FINAL.pdf, p. 9).

## Facteurs de décision

- Le même résultat sur la machine de l'évaluateur que sur les nôtres.
- Les développeurs sous Windows gardent un chemin léger.

## Options envisagées

- Docker Compose
- Environnement virtuel et lanceur de tâches seulement
- Dev container en plus

## Décision

Option retenue : « Docker Compose », parce qu'un conteneur est le seul moyen de garantir le résultat sur une machine que nous ne contrôlons pas ; l'environnement virtuel avec `python scripts/dev.py` reste le chemin des développeurs.

### Conséquences

- Bien, parce qu'un job de CI peut répéter le parcours de l'évaluateur à partir d'une archive du dépôt (étape F4).
- Mauvais, parce que le runtime de la Copilot CLI est téléchargé à la première utilisation et doit être récupéré à la construction de l'image (constat du spike).

### Confirmation

Le job clean-room de l'étape F4 est vert ; un membre qui ne l'a pas écrit refait le parcours (étape J5). Docker Desktop fonctionne sur la machine de Ferdinand ; la vérification sur les deux autres machines est en attente. Ce registre est accepté quand la pull request qui l'ajoute est approuvée par les décideurs.

## Avantages et inconvénients des options

### Docker Compose

- Bien, parce que : garantie de machine propre ; livraison simple.
- Mauvais, parce que : l'évaluateur a besoin de Docker.

### Environnement virtuel et lanceur de tâches seulement

- Bien, parce que : plus léger.
- Mauvais, parce que : « propre » dépend de la machine de l'évaluateur.

### Dev container en plus

- Bien, parce que : automatise aussi la configuration des outils.
- Mauvais, parce que : une chose de plus à maintenir.

## Plus d'informations

- Identifiant de la décision dans le plan du projet : T12. Décidée par Ferdinand Lacroix le 2026-11-15 à partir des options ci-dessus, qui ont été préparées avec un assistant d'IA (voir [Usage de l'IA](../ai-usage.md)).
- Exigences concernées : exigence de PROYECTO_FINAL.pdf, p. 9 ; identifiant d'exigence du projet à ajouter à l'étape C1. Les identifiants sont ceux des exigences du projet v3 de la Practica 1 ; ils sont mis à jour à l'étape C1.
