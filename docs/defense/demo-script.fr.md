# Script de démonstration

Script de la démonstration de la soutenance, tiré du scénario de bout en bout de l'étape J4 du plan (`tests/functional/test_copilot_scenario.py`), qui exécute ses 7 étapes en intégration continue. Dans le PechaKucha, il est montré par quatre extraits enregistrés de 20 secondes au plus (diapositives 9 à 12 du [plan de la soutenance](slide-plan.md)) ; la vidéo de secours d'au plus 3 minutes montre chaque question suggérée par le chat.

Les extraits couvrent les trois exemples de l'énoncé du sujet 10 : les exigences d'un composant, les tests touchés par un changement, et une proposition d'architecture à partir des exigences.

## Avant l'enregistrement

- Démarrer le chat web sur le cas d'étude GPCA depuis `main`, en mode rejeu, sans identifiant : `docker compose up --build --wait`, puis ouvrir <http://localhost:8000/>. Seules les questions suggérées par le chat sont utilisées : leurs réponses sont enregistrées, donc chaque prise donne la même réponse.
- Le chat travaille sur une copie du cas d'étude : une écriture confirmée ne change jamais `data/gpca`. Redémarrer le service avant chaque prise d'une écriture (`docker compose down`, puis la commande ci-dessus) pour que le premier brouillon soit de nouveau `GPCA-T13`.
- Pour montrer que tout le scénario passe, pour les deux jeux d'enregistrements (qwen3:8b et GitHub Copilot `auto`) : `python -m pytest -m functional tests/functional/test_copilot_scenario.py -v`.

## Étapes du scénario

| Étape | Résultat attendu du sujet 10 | Ce qui est tapé ou lancé | Ce que voit le jury |
| --- | --- | --- | --- |
| 1 | Connecté au dépôt | `docker compose up --build --wait` ; le chat s'ouvre sur le cas d'étude GPCA | Le graphe contient les 12 exigences, 14 définitions de parties et 12 cas de test des fichiers ; les 12 cas de test sont exécutés sur le modèle de référence exécutable et tous réussissent (décision T7-A) |
| 2 | Requêtes sur les exigences, le modèle et les tests | Questions suggérées « Component GPCA-ME09: which requirements is it responsible for? » puis « If component GPCA-ME04 changes, which test cases are affected? » | GPCA-R03, GPCA-R06, GPCA-R07 ; puis GPCA-T05, GPCA-T06, GPCA-T07 ; chaque identifiant est un lien, avec le sous-graphe de la réponse |
| 3 | Génération d'artefacts | Commande suggérée `/draft GPCA-R12` | Un brouillon de cas de test GPCA-T13 (given, when, then) qui passe le schéma du fichier des cas de test, montré avec **Confirm** et **Cancel** avant toute écriture |
| 4 | Action par un outil | **Confirm**, puis la question suggérée « Is requirement GPCA-R12 verified by any test case? » | GPCA-T13 écrit dans la copie de travail et journalisé ; la copie est réingérée ; l'étape dépliée `test_results GPCA-R12` liste GPCA-T13 (décision H8-W2) |
| 5 | Proposition d'architecture à partir des exigences | Commande suggérée `/architecture Propose an architecture for GPCA-R01, GPCA-R02 and GPCA-R03.` | Trois parties GPCA-ME19 à GPCA-ME21 qui satisfont les trois exigences, en extrait SysML v2 qui se parse avec 0 erreur, montré avec **Confirm** et **Cancel** (étape H5 du plan ; réponse enregistrée avec GitHub Copilot `auto`, décision H5-REC) |
| 6 | Réponse ancrée | N'importe laquelle des questions ci-dessus | Chaque identifiant cité existe dans le graphe et vient d'un résultat d'outil de la même réponse ; une question qu'aucun artefact ne soutient reçoit « No supporting artifact found. » |
| 7 | Chaîne de traçabilité | Question suggérée « Which test case verifies GPCA-R05, and what is its last recorded result? » | GPCA-R05, satisfaite par GPCA-ME04, vérifiée par GPCA-T06, dernier résultat GPCA-T06-RES réussi (exécuté sur le modèle de référence) |

## Extraits des diapositives

| Diapositive | Extrait (20 s au plus) | Étapes | Ce que dit l'orateur, en bref |
| --- | --- | --- | --- |
| 9 | La question sur GPCA-ME09 : trois exigences, chacune un lien | 1, 2 | Une question donne les exigences d'un composant, depuis le graphe |
| 10 | La question sur un changement de GPCA-ME04 : trois cas de test et le sous-graphe | 2, 6 | Avant un changement, l'ingénieur voit quels tests il touche |
| 11 | `/draft GPCA-R12`, le brouillon GPCA-T13, **Confirm**, puis le sous-graphe de la question suggérée sur GPCA-R12 : GPCA-T13 la vérifie | 3, 4 | Le copilote rédige le test manquant ; rien n'est écrit tant que l'ingénieur ne confirme pas ; le graphe le connaît ensuite |
| 12 | `/architecture` avec la demande suggérée : les trois parties et l'extrait SysML v2, avec **Confirm** | 5 | À partir des exigences, une proposition d'architecture vérifiée par le parseur SysML v2 avant d'être montrée |

Les extraits sont dans les diapositives, [defense.pptx](defense.pptx). Ils ont été enregistrés en mode rejeu sur `main` le 2026-12-06, recadrés sur le chat, sans son. En mode rejeu, le texte d'une réponse enregistrée ne change pas après une écriture confirmée : les étapes d'outil et le sous-graphe sont calculés sur le nouveau graphe, donc l'extrait 11 se termine sur le sous-graphe, pas sur le texte enregistré.

La vidéo de secours, [backup-video.mp4](backup-video.mp4) (104 s), montre les sept questions suggérées dans l'ordre du chat, en une prise, avec les deux confirmations ; une coupe retire 24 s de résultats d'outils dépliés de la proposition d'architecture.

## Reste à décider

- Démonstration en direct après les 6 minutes 40 secondes : seulement si le professeur accorde du temps supplémentaire ; les extraits restent la solution de secours.
