# Sprint 3 : 2026-11-30 au 2026-12-06

## Objectif

Copilote, garde-fous, chat web, empaquetage et campagnes d'évaluation, avant le gel des fonctionnalités du 2026-12-06.

Capacité : la replanification du 2026-11-29 (décision RP3-A, scénario A) supposait 54 heures pour l'équipe jusqu'au 2026-12-10, environ 18 heures par membre au sprint 3, pour plus de 75 heures de travail must restant ; les réductions des règles de repli C, D, E, G et I, puis H, J et K, ont été appliquées pour y tenir (voir plus bas).

Ce compte rendu est écrit le 2026-12-05 au soir, la veille de la revue du 2026-12-06.

## Issues engagées

Les issues engagées sont celles qui portent l'étiquette `sprint:3`. Le responsable est la personne assignée sur GitHub. Les heures prévues sont celles du plan du groupe (scénario S2, 2026-11-15), les mêmes heures que dans les comptes rendus précédents pour une issue reportée. L'« État » est lu le 2026-12-05 à 23 h 45.

| Issue | Étape | Responsable | Prévu (h) | État |
| --- | --- | --- | --- | --- |
| #15 | A2 Objectifs validés par le professeur | Ferdinand | 1.5 | Fermée le 2026-11-29 (A2-O), avant le sprint |
| #16 | A3 Références vérifiées | Ferdinand | 3 | Fermée par #98 le 2026-11-29, avant le sprint |
| #19 | A6 Énoncé du problème finalisé | Ferdinand | 2 | Fermée par #98 le 2026-11-29, avant le sprint |
| #20 | A7 Tag `v0.1-planteamiento` | Ferdinand | 0.5 | Fermée le 2026-11-29, avant le sprint |
| #24 | B3 Chef d'équipe et rôles | Séléné | 1 | Fermée par #99 le 2026-11-29, avant le sprint |
| #27 | B6 Preuves Scrum pour chaque sprint | Séléné | 2 | Ouverte : continue au sprint 4 (ce compte rendu) |
| #29 | C1 Exigences du projet dans le dépôt | Elio | 2 | Fermée par #104 le 2026-11-29, avant le sprint |
| #34 | D2 Exigences du cas d'étude | Elio | 1.5 | Terminée (#109) |
| #35 | D3 Modèle SysML v2 | Elio | 3.5 | Terminée (#111) |
| #36 | D4 Cas de test | Elio | 2.5 | Terminée (#113) |
| #37 | D5 Jeu de traces de référence | Elio | 1 | Terminée (#114) |
| #38 | E1 Ontologie | Elio | 3.5 | Fermée par #102 le 2026-11-29, avant le sprint |
| #39 | E2 Shapes | Elio | 2 | Fermée par #103 le 2026-11-29, avant le sprint |
| #42 | F3 Métriques de qualité du code | Séléné | 1.5 | Terminée au sprint 1 |
| #43 | F4 Construire et exécuter sur une machine propre | Séléné | 3.5 | Terminée (#127) |
| #44 | F5 Empaqueter et distribuer à la release | Séléné | 2 | Terminée (#127, fusionnée dans F4 par RP3-A) |
| #45 | F6 Recherche de secrets et de dépendances vulnérables (should) | Séléné | should | Terminée au sprint 1 |
| #46 | F7 Matrice de traçabilité | Séléné | 2.5 | Terminée (#121) |
| #47 | G1 Ingestion des exigences | Séléné | 2 | Terminée (#105, #116) |
| #48 | G2 Ingestion du modèle SysML v2 | Elio | 4 | Terminée (#120), limitée aux parties et aux relations satisfy (T1-FG) |
| #49 | G3 Ingestion des cas de test et des résultats | Séléné | 2 | Terminée (#125) |
| #50 | G4 Réingestion quand un artefact change (should) | Elio | should | Fermée, non faite : sur la page des améliorations après la soutenance |
| #52 | H1 Outils déterministes | Ferdinand | 5 | Terminée (#128) |
| #53 | H2 Agent qui choisit les outils et cite les artefacts | Ferdinand | 5.5 | Terminée (#129, #130) |
| #54 | H3 Garde-fous | Séléné | 3.5 | Terminée (#136), 3 des 5 tests (H3-T) |
| #55 | H4 Brouillon de cas de test pour une exigence non couverte | Elio | 3 | Terminée (#132, #148) |
| #56 | H5 Extraits SysML v2 et rapports de traçabilité (should) | Elio | should | Fermée, non faite : sur la page des améliorations après la soutenance |
| #57 | H6 Configuration de référence, même LLM sans le graphe | Ferdinand | 1 | Terminée (#131) |
| #58 | H7 Exécutable sans identifiants, second modèle | Séléné | 3 | Terminée (#137, #142 ; #144) |
| #59 | H8 Chat web | Ferdinand | 3 | Terminée (#138, #140 ; finitions #147) |
| #60 | H9 Sous-graphe interrogé et trace de bout en bout (should) | Elio | should | Terminée (#150) |
| #61 | I1 Questions de référence | Elio | 3 | Terminée (#126, tag `eval-questions-v1`) |
| #62 | I2 Métriques pour le copilote et le LLM sans le graphe | Séléné | 4.5 | Terminée (#139 ; campagnes #141, réplication #145, #146) |
| #63 | I3 Référence manuelle avec des participants hors du groupe | Elio | 4 | Fermée, non faite : déclenchement du bloc I (T1-FI) ; sur la page des améliorations après la soutenance |
| #66 | J2 Journal d'usage de l'IA | Séléné | 1 | Ouverte : continue au sprint 4 |
| #72 | K3 Soutenance et vote du jury | tous | 5 | Ouverte : sprint 4 |
| #73 | K4 Compétition finale | Elio | 1.5 | Terminée (#155, décision K4-SCOPE) |
| #76 | L0 Coordination | Ferdinand | 3.5 | Ouverte : continue au sprint 4 |

Résultat : sur les 38 issues étiquetées `sprint:3`, 8 avaient déjà été fermées le 2026-11-29 (après la revue du sprint 2) et 2 au sprint 1 ; 21 sont terminées pendant le sprint ; 3 étapes should ou must sont fermées sans être faites et listées dans les [améliorations après la soutenance](v2-after-defense.md) (G4, H5, I3) ; 4 continuent au sprint 4 (B6, J2, K3, L0). Heures must prévues des issues engagées : 90.

## Fait après l'objectif du sprint

Étapes du sprint 4 faites en avance, le 2026-12-05 : I4 (#134, #149, #152, issue #64 fermée à la main), J1 (#91, #154, issue #65 fermée à la main), J3 (#156, ferme #67) et J4 (#155, ferme #68). La page des améliorations après la soutenance a été mise à jour dans #153.

## Heures prévues et passées

| Membre | Passé (h) |
| --- | --- |
| Ferdinand Lacroix | 32 |
| Séléné Colle Conte | 28.5 |
| Elio Bonnenfant | 17 |
| Équipe | 77.5 |

Les heures passées sont déclarées : comptées par Ferdinand Lacroix pour lui-même et demandées par lui à Séléné Colle Conte et Elio Bonnenfant (2026-12-05). Elles incluent les étapes du sprint 4 faites en avance. Le temps de l'assistant IA n'est pas compté comme temps d'un membre ; son usage est détaillé dans [Usage de l'IA](../ai-usage.md).

## Vérification des règles de repli datées

| Règle | Date de vérification | Condition | Résultat |
| --- | --- | --- | --- |
| Bloc H | 2026-12-01 | H1 non fusionnée | Déclenchée (T1-FH) : H2 sans raffinements, H3 avec 3 de ses 5 tests, rejeu H7 limité au scénario de démonstration, H8 en chat minimal (ses finitions ont été ajoutées plus tard par #147) ; chaque réduction figure sur la page des améliorations après la soutenance |
| Bloc J | 2026-12-06 | Scénario J4 qui ne passe pas en CI | Appliquée en avance par RP3-A : J1 sans référence d'API générée, J3 et J5 dans un seul rapport. J4 passe en CI depuis #155 |
| Bloc K | 2026-12-06 | Gel des fonctionnalités non atteint | Appliquée en avance par RP3-A : K3 avec une seule répétition chronométrée et une feuille de questions plus courte |

## Revue

Fait : toute la chaîne du projet, des données du cas d'étude au graphe, aux outils déterministes, au copilote avec ses garde-fous, à la configuration sans le graphe, au chat web avec la vue du sous-graphe, à la construction sur une machine propre, à l'évaluation de 180 exécutions mesurées et à sa réplication, à l'interprétation des résultats, au rapport de vérification et au scénario de bout en bout. Verdict de l'évaluation : l'hypothèse est rejetée sur le seuil 2 (précision), voir [Résultats](../05-evaluation.md).

Non fait : G4, H5 et I3 (page des améliorations après la soutenance) ; l'écriture confirmée d'un brouillon de cas de test est testée (FR-GRD-02, #148) mais n'est pas proposée dans le chat web (décision H8-W) ; FR-GRD-04 et NFR-SEC-02 gardent leurs tests provisoires (T1-FH) ; trois exigences must attendent une analyse ou une inspection par un membre ([Rapport de vérification](../verification-report.md)).

Objectif du sprint : atteint, selon l'équipe (2026-12-05).

Passent au sprint 4 : B6, J2, K3 et L0, avec les étapes du sprint 4 : J5, K1, K2, K5 et K6.

Action de la rétrospective du sprint 2 (une limite de temps par étape, puis couper ou déplacer vers la page des améliorations après la soutenance) : appliquée par la décision V2-RULE (2026-12-01) ; chaque réduction du sprint est listée sur cette page.

## Rétrospective

La ligne est la même pour Ferdinand Lacroix et Séléné Colle Conte (2026-12-05) ; la ligne d'Elio Bonnenfant est à venir.

| Ce qui a bien marché | Ce qu'il faut changer | Action | Responsable | Échéance |
| --- | --- | --- | --- | --- |
| Mieux que les sprints 1 et 2, plus concret | Les résultats sont peu concluants ; peu de choses à voir à l'écran ; les parties les plus intéressantes ont été laissées à la page des améliorations après la soutenance | Pas d'action proposée : il aurait fallu plus de temps | aucun | aucune |

Faits du sprint dont l'équipe voudra peut-être discuter (pas des conclusions) :

- 45 pull requests ont été fusionnées du 2026-11-30 au 2026-12-05, toutes préparées avec des sessions parallèles de l'assistant IA, une par groupe d'étapes.
- La pull request #151 a été ouverte depuis le mauvais compte et avec un commit qui enfreignait les règles sur l'attribution à l'IA ; elle a été fermée, remplacée par #152, et chaque pull request passe désormais par un script de vérification (décision PR-SCRIPT).
- Toutes les fonctionnalités gardées pour la livraison ont été fusionnées au 2026-12-05, la veille du gel des fonctionnalités.
