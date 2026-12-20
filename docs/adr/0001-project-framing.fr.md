---
status: proposed
date: 2026-11-16
decision-makers: Ferdinand Lacroix, Elio Bonnenfant, Séléné Colle Conte
---

# Cadrage du projet : périmètre, critères de l'hypothèse, rôles et replis

## Contexte et problème

L'énoncé du problème du 2026-10-22 ([Énoncé du problème](../00-planteamiento.md)) promet un cas d'étude d'environ 20 exigences, 30 questions de référence et un cas d'étude secondaire. Une estimation du travail faite le 2026-11-15 a donné 148,5 h de travail obligatoire pour une capacité de 105 h (3 membres, 10 h par semaine, 3,5 semaines jusqu'à la semaine 14). L'énoncé du cours exige un système vérifié et validé pour réussir et pondère la vérification finale à 10 %, le vote du jury à 30 %, le processus, la qualité et l'impact à 50 % et le rôle de chaque membre à 10 % (PROYECTO_FINAL.pdf, p. 1). L'activité 0 indique qu'aucun groupe ne commence le développement sans objectifs validés (Actividad0_Enunciado_Planteamiento.pdf, p. 2).

Les chiffres d'effort sont des estimations de l'équipe, pas des mesures. Ils sont comparés aux heures passées à chaque revue de sprint.

## Facteurs de décision

- Livrer un système qui fonctionne et qui est vérifié pour la semaine 14 plutôt qu'un système plus large inachevé.
- Garder une hypothèse qui peut être acceptée ou rejetée avec les données que nous pouvons réellement collecter.
- Garder chaque critère de notation couvert.

## Options envisagées

| Option | Travail obligatoire | Heures par membre et par semaine | Effet sur l'hypothèse |
| --- | --- | --- | --- |
| S1 : périmètre complet | 148,5 h | 14,1 | Inchangée |
| S2 : profondeur réduite | 125,5 h | 12,0 | La formulation change ; chiffres d'acceptation réduits |
| S3 : ajusté à 105 h | 105 h | 10,0 | Comparaison manuelle supprimée |

## Décision

Option retenue : « S2 : profondeur réduite », parce qu'elle garde l'hypothèse testable et la comparaison manuelle avec une charge à laquelle l'équipe peut s'engager, à 12 h par membre et par semaine (126 h de capacité). Avec le temps de coordination du chef d'équipe et les petites étapes ajoutées pendant le cadrage, le travail obligatoire prévu est de 130,75 h : le plan dépasse la capacité de 4,75 h, ce que l'équipe accepte et maîtrise avec les replis datés listés dans Plus d'informations.

La décision fixe quatre choses, détaillées dans Plus d'informations : le périmètre, les critères qui décident de l'hypothèse, les rôles et les replis.

### Conséquences

- Bien, parce que le travail obligatoire est proche de la capacité et que chaque critère de notation garde au moins une étape.
- Mauvais, parce que moins de questions et d'exigences donnent des intervalles de confiance plus larges et une démonstration plus faible, et que le plan n'a pas de marge.
- L'énoncé du problème, le README et la page d'accueil montrent encore les chiffres et l'hypothèse du 2026-10-22. Ils sont mis à jour une fois que le professeur a répondu.

### Confirmation

Ce registre est accepté quand Elio Bonnenfant et Séléné Colle Conte ont approuvé la pull request qui l'ajoute, ce qui est la confirmation écrite de l'équipe, et quand le professeur a validé les objectifs (demandé par courriel le 2026-11-15). Aucun développement de l'ingestion ou du copilote ne commence avant cette validation. La conformité est ensuite vérifiée à chaque revue de sprint avec le tableau des replis.

## Avantages et inconvénients des options

### S1 : périmètre complet

- Bien, parce que l'énoncé du problème du 2026-10-22 reste inchangé.
- Mauvais, parce qu'il demande 14,1 h par membre et par semaine, et que le dépassement retomberait sur l'évaluation, le packaging et la soutenance.

### S2 : profondeur réduite

- Bien, parce que chaque critère de notation reste couvert et que la comparaison manuelle est gardée.
- Mauvais, parce que les chiffres d'acceptation de l'énoncé du problème sont réduits et doivent être validés à nouveau par le professeur.

### S3 : ajusté à 105 h

- Bien, parce qu'il tient dans 10 h par membre et par semaine.
- Mauvais, parce que la comparaison manuelle est supprimée et que l'exécution des tests devient une lecture de résultats enregistrés.

## Plus d'informations

### Périmètre

| Élément | Énoncé du problème du 2026-10-22 | Cette décision |
| --- | --- | --- |
| Exigences du cas d'étude (pompe à perfusion GPCA) | Environ 20 | 12 |
| Cas de test | Un jeu pour les 20 exigences | 12 |
| Modèle SysML v2 | Écrit par l'équipe à partir de l'architecture publiée | Inchangé, limité aux 12 exigences |
| Questions de référence | 30 | 20 |
| État de l'art | Au moins 6 travaux, 2 bases de données | 8 travaux, recherches dans IEEE Xplore et Scopus ; les travaux trouvés par d'autres moyens sont comptés à part |
| Comparaison manuelle | Au moins 3 participants, 30 questions | 3 participants extérieurs au groupe, 10 questions chacun |
| Cas d'étude secondaire (Simple Vehicle Model) | Facultatif | Abandonné |
| Extraits SysML v2 et rapports de traçabilité générés, vue du sous-graphe, réingestion à chaque modification | Dans l'objectif OE4 et dans la proposition | Extensions, faites seulement si le temps le permet |

### Critères de l'hypothèse

- **Critère principal (automatisé).** Sur les questions de référence, le copilote atteint un rappel et une précision des artefacts cités d'au moins 0,90 et un taux d'hallucination d'au plus 5 %, et diffère significativement (test apparié sur les mêmes questions, p < 0,05, taille d'effet rapportée) de la configuration de référence (ii) ci-dessous.
- **Configurations de référence**, toutes deux mesurées avec le même modèle, la même version et les mêmes paramètres que le copilote, et sans outils : (i) le modèle reçoit la question seule, rapportée comme borne inférieure ; (ii) le modèle reçoit la question et le texte de tous les artefacts dans son contexte.
- **Critère secondaire (indicatif).** Temps de réponse réduit d'au moins 50 % par rapport à une recherche manuelle. Avec 3 participants, c'est une observation, pas un résultat statistique.
- Les seuils 0,90, 5 % et 50 % sont des choix de l'équipe ; aucune référence n'est revendiquée pour eux.
- Le test, la métrique testée, l'unité du taux d'hallucination, le calcul des moyennes et l'agrégation des exécutions répétées sont fixés dans le protocole d'évaluation, commité avant toute mesure. Toutes les mesures viennent d'exécutions réelles.

Menace connue pour la validité : le cas d'étude est petit (12 exigences, 12 tests). Tous les artefacts tiennent dans le contexte de la référence (ii), donc la différence avec le copilote peut être faible. La question de savoir si l'approche compte davantage sur des fils numériques plus grands relève de la discussion des résultats, pas du critère.

### Rôles

| Membre | Rôle |
| --- | --- |
| Ferdinand Lacroix | Chef d'équipe ; cœur du copilote |
| Séléné Colle Conte | Processus et CI/CD ; garde-fous du copilote |
| Elio Bonnenfant | Données et ontologie ; analyse statistique de l'évaluation |

Chaque pull request sur le copilote est relue par un membre qui n'en est pas l'auteur. Le responsable de chaque étape est indiqué dans son ticket.

### Replis

Chaque repli est vérifié à la revue de sprint la plus proche de sa date. Si sa condition est vraie, la réduction s'applique et est consignée.

| Date | Condition | Réduction |
| --- | --- | --- |
| 2026-11-19 | Outil de planification ou backlog pas en place | Notes de sprint plus courtes |
| 2026-11-22 | État de l'art ou énoncé du problème pas fusionné | Fiches de lecture à la longueur minimale |
| 2026-11-25 | Exigences ou architecture pas fusionnées | 2 vues d'architecture au lieu de 3 |
| 2026-11-27 | Cas de test pas exécutables par une seule commande | Résultats de test enregistrés au lieu de l'exécution |
| 2026-11-27 | Ontologie pas fusionnée | 5 questions de compétence au lieu de 10 |
| 2026-11-27 | Moins de 3 participants extérieurs confirmés | Comparaison manuelle abandonnée ; critère secondaire rapporté comme non mesuré |
| 2026-11-29 | Ingestion pas fusionnée | Ingestion SysML v2 limitée aux parts et aux relations satisfy |
| 2026-12-01 | Outils pas fusionnés ou pas de réponse de bout en bout | Tests des garde-fous, rejeu et chat allégés |
| 2026-12-03 | Construction sur machine propre pas verte | Version fusionnée dans l'étape de construction |
| 2026-12-06 | Scénario de validation qui ne passe pas, ou gel des fonctionnalités pas atteint | Documentation allégée et une seule répétition |

Le 2026-12-01, l'équipe décide si des heures libres permettent des extensions, dans cet ordre : une deuxième répétition, 30 questions de référence (les questions ajoutées écrites par un membre qui n'a pas vu de réponses du copilote et figées avant toute exécution), des pages de qualité et de traçabilité plus complètes.

### Usage de l'IA générative

L'usage de l'IA générative dans ce cadrage est déclaré dans la section « AI usage statement » de l'[énoncé du problème](../00-planteamiento.md). Le format de ce registre est défini dans l'[ADR-0000](0000-use-madr.md).
