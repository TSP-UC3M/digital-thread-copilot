# Réponses aux questions du cours

Le cours pose trois questions, auxquelles répondre dans la présentation du 2026-12-10 avec un paragraphe d'au plus cinq lignes chacune, en justifiant la position prise. Les réponses ci-dessous reposent sur ce que le projet a mesuré et fait.

!!! warning "Brouillons, à décider par l'équipe"
    Ces paragraphes sont des brouillons. La position exprimée dans chaque réponse est à choisir par l'équipe ; chaque membre les lit, les corrige ou les réécrit avant qu'ils aillent sur les diapositives 17 à 19.

## 1. Le rôle des agents dans le cycle de vie de l'ingénierie logicielle et système

Les agents assisteront chaque phase du cycle de vie plutôt que de la remplacer : ils retrouvent, tracent, vérifient et rédigent, tandis que l'ingénieur décide et confirme chaque écriture. Ils ne sont fiables que lorsqu'ils agissent via des outils déterministes sur les artefacts versionnés : notre copilote cite 0,0 % d'identifiants qui n'existent pas, contre 81,2 % pour le même modèle sans ses outils.

Preuves : [Résultats de l'évaluation](../05-evaluation.md), [ADR-0016](../adr/0016-guardrail-against-ungrounded-identifiers.md).

## 2. Pourquoi, et pour quoi, une méthode de type Scrum une fois le code résolu

Parce que le goulot d'étranglement passe de l'écriture du code à la décision de ce qu'il faut construire et à la vérification que c'est juste. Scrum garde un backlog priorisé, des sprints courts qui se terminent par une revue face aux besoins, et une définition de terminé avec des tests et l'approbation d'une deuxième personne. L'estimation se déplace vers l'effort de revue et de vérification : dans notre projet, l'IA a accéléré la préparation, jamais les fusions.

Preuves : [Processus](../process/index.md), [Backlog produit](../process/backlog.md), [Usage de l'IA](../ai-usage.md).

## 3. Les trois éléments les plus pertinents d'un processus d'ingénierie fondé sur l'IA et les agents, et comment les mesurer

L'ancrage : les agents n'agissent que via des outils sur la source unique de vérité, mesuré par la précision, le rappel et le taux d'hallucination face à des réponses de référence figées. Le contrôle humain : écritures confirmées et changements relus, mesuré par la part de la production des agents relue et les défauts trouvés après la fusion. L'évaluation reproductible : questions figées, exécutions répétées et configurations de référence, jugées face à des seuils avec un test statistique.

Preuves : [Protocole d'évaluation](../evaluation-protocol.md), [Résultats de l'évaluation](../05-evaluation.md), [Traçabilité](../traceability.md).
