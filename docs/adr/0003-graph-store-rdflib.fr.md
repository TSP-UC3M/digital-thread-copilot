---
status: accepted
date: 2026-11-15
decision-makers: Ferdinand Lacroix
consulted: Séléné Colle Conte, Elio Bonnenfant
---

# Stockage du graphe : rdflib en mémoire

## Contexte et problème

Le fil numérique (exigences, éléments de modèle, cas de test, résultats et leurs liens) est stocké comme un graphe RDF interrogé avec SPARQL et vérifié avec SHACL (énoncé du problème, tableau des normes). Le cas d'étude a environ 12 exigences, 12 cas de test et un petit modèle.

## Facteurs de décision

- Normes citées dans l'énoncé : RDF, OWL, SPARQL, SHACL (PROYECTO_FINAL.pdf, p. 8).
- Aucun service à déployer pour l'évaluateur (une commande sur une machine propre, p. 9).
- Même langage que le reste du système (Python).

## Options envisagées

- rdflib, en mémoire, chargé à partir de fichiers
- Oxigraph, embarqué
- Serveur Apache Jena Fuseki
- Graphe de propriétés Neo4j

## Décision

Option retenue : « rdflib, en mémoire, chargé à partir de fichiers », parce qu'il ne demande aucun service et couvre SPARQL et, avec pySHACL, SHACL ; la taille du cas d'étude rend sa vitesse sans importance.

### Conséquences

- Bien, parce que le graphe est reconstruit à partir des fichiers versionnés à chaque démarrage, donc le dépôt reste la source de vérité.
- Mauvais, parce que des affirmations de passage à l'échelle ne peuvent pas être mesurées sur ce stockage ; cela va dans les menaces pour la validité de l'évaluation.

### Confirmation

Les tests d'ingestion du bloc G chargent le graphe avec rdflib et vérifient le nombre de nœuds et d'arêtes ; les shapes de l'étape E2 sont vérifiées en CI. Ce registre est accepté quand la pull request qui l'ajoute est approuvée par les décideurs.

## Avantages et inconvénients des options

### rdflib, en mémoire, chargé à partir de fichiers

- Bien, parce que : aucun service ; SPARQL natif ; SHACL via pySHACL.
- Mauvais, parce que : lent sur les grands graphes, ce que n'est pas le cas d'étude.

### Oxigraph, embarqué

- Bien, parce que : plus rapide.
- Mauvais, parce que : une dépendance de plus sans gain visible à cette taille.

### Serveur Apache Jena Fuseki

- Bien, parce que : point d'accès SPARQL standard.
- Mauvais, parce que : un conteneur de plus à construire, démarrer et vérifier.

### Graphe de propriétés Neo4j

- Bien, parce que : bons outils visuels.
- Mauvais, parce que : pas du RDF ; contredit les normes de l'énoncé du problème.

## Plus d'informations

- Identifiant de la décision dans le plan du projet : T4. Décidée par Ferdinand Lacroix le 2026-11-15 à partir des options ci-dessus, qui ont été préparées avec un assistant d'IA (voir [Usage de l'IA](../ai-usage.md)).
- Exigences concernées : FR-ING-01 à FR-ING-03. Les identifiants sont ceux des exigences du projet v3 de la Practica 1 ; ils sont mis à jour à l'étape C1.
