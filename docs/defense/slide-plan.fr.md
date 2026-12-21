# Plan de la soutenance

Plan des diapositives de la présentation finale du jeudi 2026-12-10 : un message par diapositive, la source de chaque chiffre, et un orateur proposé par diapositive. Les diapositives elles-mêmes, les extraits de démonstration et la feuille de questions sont rangés dans ce dossier.

!!! warning "À décider par l'équipe"
    Les orateurs ci-dessous sont une proposition qui suit les rôles de la page [Équipe](../team.md) (7, 7 et 6 diapositives). Les diapositives et l'exposé sont en anglais (décidé le 2026-12-05) ; les messages sont traduits ici pour la lecture.

## Format

Donné par le cours le 2026-12-05 :

- PechaKucha : 20 diapositives de 20 secondes chacune, qui avancent seules ; 6 minutes 40 secondes au total.
- Besoins métier et architecture : le problème, les besoins du métier, l'architecture et la solution technique, brièvement.
- Démonstration : comment la solution fonctionne et comment elle couvre les besoins.
- Les réponses aux trois questions du cours (un paragraphe d'au plus cinq lignes chacune) font partie de la présentation : voir [Réponses aux questions du cours](course-questions.md).

Vingt secondes contiennent environ 50 mots parlés : chaque diapositive porte une phrase de titre et au plus un chiffre, un tableau ou un extrait.

## Diapositives

| # | Temps | Message (titre de la diapositive) | Contenu | Source des chiffres | Orateur (proposition) |
| --- | --- | --- | --- | --- | --- |
| 1 | 0:00 | Changer une exigence d'une pompe à perfusion, c'est retrouver tout ce qu'elle touche | Une question d'impact résolue à la main sur le cas d'étude | [Énoncé du problème](../00-planteamiento.md) | Ferdinand Lacroix |
| 2 | 0:20 | Les ingénieurs ont besoin de réponses de trace, d'impact et de couverture fiables | Besoins du métier : traçabilité, analyse d'impact, trous de couverture, tests rédigés ; contexte réglementé (IEC 62304) | [Énoncé du problème](../00-planteamiento.md) | Ferdinand Lacroix |
| 3 | 0:40 | Notre hypothèse : un copilote limité à des outils sur un graphe cite les bons artefacts | Phrase de l'hypothèse et ses quatre seuils | [Énoncé du problème](../00-planteamiento.md), [Protocole d'évaluation](../evaluation-protocol.md) | Ferdinand Lacroix |
| 4 | 1:00 | Le fil numérique de la pompe GPCA : 50 artefacts | 12 exigences, 14 éléments de modèle, 12 cas de test, 12 résultats de test calculés sur le modèle de référence exécutable (tous réussis) | [Artefacts du cas d'étude](../case-study.md) | Elio Bonnenfant |
| 5 | 1:20 | Une ontologie relie exigences, modèle SysML v2 et tests | Ontologie OWL alignée sur OSLC RM et QM ; des shapes SHACL valident le graphe | [Ontologie](../04-ontology.md) | Elio Bonnenfant |
| 6 | 1:40 | Architecture : le modèle n'atteint le graphe que par des outils | Vue des conteneurs (C4 niveau 2), style hexagonal | [Architecture](../02-architecture.md) | Ferdinand Lacroix |
| 7 | 2:00 | Huit outils déterministes et un garde-fou sur chaque réponse | 5 outils de lecture (recherche, trace, impact, résultats de test, trous de couverture) et 3 outils de génération (brouillon de cas de test, proposition d'architecture, rapport de traçabilité) ; les identifiants absents des résultats d'outils sont rejetés | [Architecture](../02-architecture.md), ADR-0016 | Séléné Colle Conte |
| 8 | 2:20 | La solution technique tourne avec une seule commande | GitHub Copilot SDK, modèle local via Ollama, chat web Chainlit, Docker Compose ; mode rejeu sans clé | [Guide d'exploitation](../operations.md), ADR-0010, ADR-0011 | Séléné Colle Conte |
| 9 | 2:40 | Démonstration : les exigences d'un composant | Extrait : GPCA-ME09 satisfait GPCA-R03, GPCA-R06, GPCA-R07 (étapes 1 et 2) | [Script de démonstration](demo-script.md) | Ferdinand Lacroix |
| 10 | 3:00 | Démonstration : les tests touchés par un changement | Extrait : un changement de GPCA-ME04 touche GPCA-T05, GPCA-T06, GPCA-T07, avec le sous-graphe (étapes 2 et 6) | [Script de démonstration](demo-script.md) | Ferdinand Lacroix |
| 11 | 3:20 | Démonstration : un brouillon de cas de test, écrit seulement une fois confirmé | Extrait : `/draft GPCA-R12`, brouillon GPCA-T13, Confirm, GPCA-T13 dans la trace (étapes 3 et 4) | [Script de démonstration](demo-script.md) | Ferdinand Lacroix |
| 12 | 3:40 | Démonstration : une proposition d'architecture à partir des exigences | Extrait : `/architecture` pour GPCA-R01 à GPCA-R03, trois parties en extrait SysML v2 qui se parse, avec Confirm (étape 5) | [Script de démonstration](demo-script.md) | Séléné Colle Conte |
| 13 | 4:00 | Évaluation : 20 questions figées, 3 configurations, 180 exécutions | C (copilote), R1 (question seule), R2 (fil entier dans le prompt) ; 3 répétitions | [Résultats de l'évaluation](../05-evaluation.md), Setup | Elio Bonnenfant |
| 14 | 4:20 | Le copilote ne cite aucun artefact qui n'existe pas | Rappel, précision, hallucination de C, R1 et R2 | [Résultats de l'évaluation](../05-evaluation.md), Results per configuration | Elio Bonnenfant |
| 15 | 4:40 | Hypothèse rejetée : la précision et le test contre R2 manquent leurs seuils | Tableau seuil, mesure, verdict ; réplication montrée à part ; principales menaces à la validité | [Résultats de l'évaluation](../05-evaluation.md), Primary criterion | Elio Bonnenfant |
| 16 | 5:00 | Scrum sur GitHub, chaque changement relu et vérifié | Sprints, backlog, pull requests approuvées avec une note, contrôles obligatoires, matrice de traçabilité, journal d'usage de l'IA | [Backlog produit](../process/backlog.md), [Traçabilité](../traceability.md), [Usage de l'IA](../ai-usage.md) | Séléné Colle Conte |
| 17 | 5:20 | Question 1 : le rôle des agents dans le cycle de vie de l'ingénierie | Réponse 1 | [Réponses aux questions du cours](course-questions.md) | Séléné Colle Conte |
| 18 | 5:40 | Question 2 : pourquoi Scrum quand le code est résolu | Réponse 2 | [Réponses aux questions du cours](course-questions.md) | Séléné Colle Conte |
| 19 | 6:00 | Question 3 : trois éléments d'un processus d'ingénierie avec des agents, et comment les mesurer | Réponse 3 | [Réponses aux questions du cours](course-questions.md) | Elio Bonnenfant |
| 20 | 6:20 | Qui a fait quoi, et ce que nous ferions ensuite | Rôle de chaque membre ; principales limites ; améliorations après la soutenance | [Équipe](../team.md), [Améliorations après la soutenance](../process/v2-after-defense.md) | Séléné Colle Conte, une phrase chacun |

## Règles pour les diapositives

- Un message par diapositive, énoncé dans son titre.
- Chaque nombre sur une diapositive est copié d'une page de ce site et la nomme ; aucun chiffre n'est tapé de mémoire.
- Les diapositives avancent toutes les 20 secondes ; la démonstration est montrée par des extraits enregistrés des questions suggérées du chat, qui forment aussi la vidéo de secours ; ensemble ils couvrent les trois exemples de l'énoncé (exigences d'un composant, tests touchés par un changement, proposition d'architecture).
- Une démonstration en direct après les 6 minutes 40 secondes n'est ajoutée que si le professeur accorde du temps supplémentaire.
- Les diapositives, les extraits et la feuille de questions sont rangés dans ce dossier : [Diapositives avec les extraits](defense.pptx), [Vidéo de secours](backup-video.mp4), [Script de démonstration](demo-script.md), [Questions attendues](question-sheet.md).

## État après la soutenance { .v2 }

Le tableau « Reste à produire » du 2026-12-05 est remplacé par l'état de chaque élément après la soutenance du 2026-12-10.
{ .v2 }

| Élément | Étape du plan | État |
| --- | --- | --- |
| <span class="v2">Version finale des diapositives (`defense.pptx`)</span> | <span class="v2">K3</span> | <span class="v2">Fait : le deck de la soutenance a remplacé le fichier précédent le 2026-12-16 (#169), avec les extraits inchangés ; voir [Présentation de la version 1](v1-presentation.md)</span> |
| <span class="v2">Orateurs, décidés par l'équipe</span> | <span class="v2">K3</span> | <span class="v2">Fait : l'orateur de chaque diapositive est dans le [texte de la présentation](talk-script.md)</span> |
| <span class="v2">Une répétition chronométrée, enregistrée</span> | <span class="v2">K3</span> | <span class="v2">Aucune trace dans le dépôt</span> |
