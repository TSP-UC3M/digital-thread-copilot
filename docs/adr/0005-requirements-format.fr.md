---
status: accepted
date: 2026-11-21
decision-makers: Ferdinand Lacroix
consulted: Séléné Colle Conte, Elio Bonnenfant
---

# Format des exigences : YAML validé par JSON Schema, avec export ReqIF 1.2

## Contexte et problème

Les exigences du cas d'étude et du projet doivent être lisibles par une machine, relues dans des pull requests et définies en termes de standards (PROYECTO_FINAL.pdf, p. 8, cite ReqIF). L'énoncé laissait le format ouvert (« ReqIF/JSON ») ; la première version de ce registre, le 2026-11-15, disait encore « YAML ou JSON ». Le 2026-11-19, le professeur a demandé un format nommé pour chaque artefact.

## Facteurs de décision

- Des diffs lisibles dans les pull requests, et la place pour un commentaire qui donne la raison d'une exigence ou de sa modification.
- L'interopérabilité par un format d'échange standard.
- La validation par schéma en CI.
- Les brouillons des exigences du projet (C1), des exigences du cas d'étude (D2) et des cas de test (D4), ainsi que le script de la matrice de vérification, lisent déjà du YAML.

## Options envisagées

- ReqIF comme source
- YAML comme source, validé par JSON Schema, avec un export vers ReqIF 1.2
- JSON comme source, validé par JSON Schema, avec un export vers ReqIF 1.2
- JSON seulement

## Décision

Option retenue : « YAML comme source, validé par JSON Schema, avec un export vers ReqIF 1.2 », parce que la source reste relisible ligne par ligne avec des commentaires, que les brouillons n'ont besoin d'aucune conversion et que l'export garde le lien avec le standard. La même règle s'applique aux cas de test du cas d'étude (D4).

Fichiers : `requirements/requirements.yaml` (exigences du projet, étape C1) et `data/gpca/requirements.yaml` (cas d'étude, étape D2), chacun avec un JSON Schema (draft-07) à côté ; l'export ReqIF 1.2 est écrit par un adaptateur de sortie (ADR-0017, ajouté avec la page de l'architecture).

### Conséquences

- Bien, parce que chaque exigence est un enregistrement relisible, validé par un schéma.
- Bien, parce que le YAML est lu avec `yaml.safe_load` seulement (aucune construction d'objet à partir du fichier).
- Mauvais, parce que PyYAML suit YAML 1.1, qui transforme certains mots et nombres sans guillemets en booléens ou en flottants (`NO`, `1.10`) : chaque valeur texte est entre guillemets, et le schéma refuse un booléen ou un nombre là où une chaîne est attendue.
- Mauvais, parce que l'export doit être testé ; s'il prend plus d'1 h, le repli est la source YAML seule, avec la limite indiquée.

### Confirmation

Les fichiers d'exigences sont validés par leur schéma en CI (étapes C1 et D2) ; un test vérifie le ReqIF exporté avec le XSD de ReqIF 1.2. Ce registre est accepté quand la pull request qui l'ajoute est approuvée par les décideurs.

## Avantages et inconvénients des options

### ReqIF comme source

- Bien, parce que : standard pur.
- Mauvais, parce que : XML verbeux, difficile à relire.

### YAML comme source, validé par JSON Schema, avec un export vers ReqIF 1.2

- Bien, parce que : facile à modifier et à relire, commentaires permis ; reste interopérable ; brouillons déjà écrits dans ce format.
- Mauvais, parce que : un convertisseur à écrire et à tester ; le typage implicite de YAML 1.1 à surveiller.

### JSON comme source, validé par JSON Schema, avec un export vers ReqIF 1.2

- Bien, parce que : pas de typage implicite ; le mot employé par le professeur en cours.
- Mauvais, parce que : pas de commentaires ; tous les brouillons (C1, D2, D4) et le script de la matrice de vérification à convertir.

### JSON seulement

- Bien, parce que : le plus simple.
- Mauvais, parce que : affaiblit « défini en termes de standards ».

## Plus d'informations

- Identifiant de la décision dans le plan du projet : T6. Décidée par Ferdinand Lacroix le 2026-11-15 (« YAML ou JSON »), puis le 2026-11-21 (YAML), à partir des options ci-dessus, qui ont été préparées avec un assistant d'IA (voir [Usage de l'IA](../ai-usage.md)).
- Exigences concernées : FR-ING-01, FR-ING-03.
- ReqIF 1.2 : Object Management Group, Requirements Interchange Format, formal/16-07-01.
