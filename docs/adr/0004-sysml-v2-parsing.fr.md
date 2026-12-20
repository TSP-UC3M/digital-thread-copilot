---
status: accepted
date: 2026-11-15
decision-makers: Ferdinand Lacroix
consulted: Séléné Colle Conte, Elio Bonnenfant
---

# Analyse de SysML v2 : analyseur Python existant, version figée

## Contexte et problème

Le modèle logique de la pompe à perfusion est écrit par l'équipe dans la notation textuelle SysML v2 (étape D3). L'ingestion a besoin de ses parts, de ses ports, de ses usages d'exigences et de ses relations satisfy ; les extraits générés doivent être vérifiés par un analyseur.

## Facteurs de décision

- Le fichier du modèle est la source de vérité.
- Le packaging doit rester léger (une commande, machine propre).
- Un sous-ensemble du langage suffit pour le cas d'étude.

## Options envisagées

- Pilot Implementation officielle (Java)
- Analyseur Python existant pour le sous-ensemble utilisé, version figée
- Export structuré du modèle écrit à la main

## Décision

Option retenue : « Analyseur Python existant pour le sous-ensemble utilisé, version figée », parce que des analyseurs Python maintenus existent et que le cas d'étude utilise un petit sous-ensemble ; un essai de 30 minutes au début de l'étape D3 décide lequel (`sysmlpy`, puis `tree-sitter-sysml`) : il réussit si l'outil lit notre modèle et renvoie les parts, les ports, les exigences et les relations satisfy.

### Conséquences

- Bien, parce que l'ingestion et la validation des extraits générés utilisent le même analyseur, en Python.
- Mauvais, parce que seul le sous-ensemble que nous utilisons est pris en charge ; la page de l'architecture l'indique.

### Confirmation

Le modèle de l'étape D3 s'analyse avec 0 erreur en CI. Si l'essai échoue pour les deux analyseurs : repli sur la troisième option, avec un test qui compare le fichier du modèle et son export. Ce registre est accepté quand la pull request qui l'ajoute est approuvée par les décideurs.

### Mise à jour du 2026-11-29 : résultat de l'essai

L'essai a été fait le 2026-11-29 par Ferdinand Lacroix (Windows, Python 3.12) sur le brouillon du modèle, avec un
script écrit par un assistant d'IA (décision T5-TRIAL du journal de travail). sysmlpy 0.106.1 a lu le
modèle sans erreur de syntaxe, et son texte régénéré contient les mêmes nombres (14 définitions de part, 4 de port et 12
d'exigence, 23 satisfy, 16 dépendances) : l'essai réussit, et sysmlpy est figé (#101).
tree-sitter-sysml 0.1.0 n'a pas été essayé plus loin : il n'a pas de paquet pour Windows et demande les Microsoft C++
Build Tools. Le modèle fusionné à l'étape D3 (#111) contient 24 relations satisfy et 17 dépendances,
après la relecture des liens de référence.

Limite trouvée (décision D3-SAT) : l'analyseur sémantique de sysmlpy (`analyze()`) ne résout pas une
relation satisfy dont la cible est une chaîne de features comme `pump.modeController`, ce qui est du
SysML v2 valide. Le modèle garde sa hiérarchie ; `tests/unit/test_gpca_model.py` utilise l'analyseur pour la
syntaxe seulement (le modèle s'analyse, un modèle cassé est refusé) et lit les relations satisfy et les
dépendances dans le texte du modèle. Pour l'ingestion (étape G2), les définitions d'exigences, les usages
et les relations satisfy sont lus avec `model.find_all(sysmlpy.Requirement)`.

## Avantages et inconvénients des options

### Pilot Implementation officielle (Java)

- Bien, parce que : outil de référence, langage complet.
- Mauvais, parce que : lourd à empaqueter et à automatiser ; une demi-journée à risque.

### Analyseur Python existant pour le sous-ensemble utilisé, version figée

- Bien, parce que : léger ; même langage que le reste.
- Mauvais, parce que : sous-ensemble seulement, à indiquer comme limite.

### Export structuré du modèle écrit à la main

- Bien, parce que : le plus rapide.
- Mauvais, parce que : le modèle n'est plus la seule source ; demande un test de cohérence.

## Plus d'informations

- Identifiant de la décision dans le plan du projet : T5. Décidée par Ferdinand Lacroix le 2026-11-15 à partir des options ci-dessus, qui ont été préparées avec un assistant d'IA (voir [Usage de l'IA](../ai-usage.md)).
- Exigences concernées : FR-ING-02, FR-GEN-02, FR-GEN-04. Les identifiants sont ceux des exigences du projet v3 de la Practica 1 ; ils sont mis à jour à l'étape C1.
- L'hypothèse que de tels analyseurs lisent notre sous-ensemble n'est pas vérifiée avant l'essai de l'étape D3.
